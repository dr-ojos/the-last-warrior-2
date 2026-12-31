// Cómo se mueve un cuerpo. Parte de la animación que piden las reglas y le añade lo que la hace pesar:
//   1. transiciones con inercia: el cuerpo conserva la velocidad que llevaba, en lugar de fundir una postura con otra
//   2. carreras propias (zancada.ts, al cargar), con el paso ajustado a la velocidad, y cadera girada hacia donde camina mientras el pecho mira al rival
//   3. resortes para inclinarse al acelerar, cargar y soltar un tajo, y encajar los golpes
//   4. pies clavados en el mundo, que dan un paso cuando el cuerpo se les va
//   5. la cadera tira del pecho y el pecho del brazo, en vez de moverse todo a la vez, y lo que frena de golpe sigue un poco y se asienta
//   6. en reposo, respiración, peso que pasa de un pie a otro y hoja que no se está quieta, según el temple de cada uno (reposos.ts)
//   7. cabeza que busca al rival, y giro de muñecas, hombros y tobillos repartido en los huesos de torsión
// Trabaja en el espacio del personaje: Y arriba, frente a +Z, en metros y sin la escala de cada tipo.
import * as THREE from 'three';
import { resbala, type Asidero, type Asta } from './marcial.ts';
import { enCurva, giroCorto, type Luchador, type Tipo } from './reglas.ts';
import { espera, TEMPLES, type Temple } from './reposos.ts';
import { CARRERA, corre as rehace } from './zancada.ts';

const Q = THREE.Quaternion, V = THREE.Vector3, ARRIBA = new V(0, 1, 0), LADO = new V(1, 0, 0), FPS = 60;
const tope = (x: number, a: number, b: number) => Math.max(a, Math.min(b, x)), suave = (x: number, a: number, b: number) => { const t = tope((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
/** deja pasar hasta `libre` y a partir de ahí frena poco a poco, sin pasar nunca de `libre + resto` */
const blando = (x: number, libre: number, resto: number) => x < libre ? x : libre + resto * Math.tanh((x - libre) / resto);
const PATAS = ['l', 'r'] as const;
interface Clip { n: number; dura: number; q: Float32Array; c: Float32Array; /** cada pie, ¿carga peso en este fotograma? */ apoyo: [Uint8Array, Uint8Array]; /** en ciclos: cuándo pasa el pie izquierdo bajo la cadera */ fase: number; /** metros por segundo a los que el pie apoyado se va hacia atrás */ pisa: number }
/** Animaciones y esqueleto en reposo, comunes a todos los luchadores. */
export class Movimientos {
  readonly nombres: string[]; readonly padre: number[]; readonly pos: THREE.Vector3[]; readonly clips = new Map<string, Clip>(); readonly base = new Q(); readonly origen = new V(); readonly reposo: THREE.Quaternion[]; readonly reposoP: THREE.Vector3[]; readonly i: Record<string, number> = {}; /** huesos de la cintura para arriba */ readonly torso: boolean[];
  readonly activos: number[] = [];
  readonly ramas: number[][] = [];
  readonly torsion: { n: number; de: number; ref: number; parte: number; raiz: boolean; eje: THREE.Vector3; rel: THREE.Quaternion; local: THREE.Quaternion }[] = [];
  constructor(cuerpo: THREE.Object3D, clips: THREE.AnimationClip[]) {
    let piel: THREE.SkinnedMesh | undefined; cuerpo.traverse(o => { if (o instanceof THREE.SkinnedMesh) piel ??= o; }); const huesos: THREE.Bone[] = []; cuerpo.traverse(o => { if (o instanceof THREE.Bone) huesos.push(o); });
    this.nombres = huesos.map(b => b.name); huesos.forEach((b, i) => { this.i[b.name] = i; }); this.padre = huesos.map(b => b.parent instanceof THREE.Bone ? huesos.indexOf(b.parent) : -1);
    this.torso = []; huesos.forEach((b, i) => { this.torso[i] = b.name === 'spine_01' || !!this.torso[this.padre[i]]; });
    cuerpo.updateMatrixWorld(true); const s = new V(); huesos[0].parent!.matrixWorld.decompose(this.origen, this.base, s);
    const inv = new Map(piel!.skeleton.bones.map((b, k) => [b.name, piel!.skeleton.boneInverses[k]])); this.reposo = []; this.reposoP = [];
    for (const b of huesos) { const q = new Q(), p = new V(); inv.get(b.name)!.clone().invert().premultiply(piel!.bindMatrix).decompose(p, q, s); this.reposo.push(q); this.reposoP.push(p); }
    this.pos = huesos.map((b, i) => { const a = this.padre[i]; return a < 0 ? b.position.clone() : this.reposoP[i].clone().sub(this.reposoP[a]).applyQuaternion(this.reposo[a].clone().invert()); });
    const mez = new THREE.AnimationMixer(cuerpo), pel = huesos[this.i.pelvis], pie = PATAS.map(l => [huesos[this.i['foot_' + l]], huesos[this.i['ball_' + l]]]), a = new V(), b2 = new V();
    const alto = PATAS.map(l => [this.reposoP[this.i['foot_' + l]].y, this.reposoP[this.i['ball_' + l]].y]);
    for (const c of clips) {
      mez.stopAllAction(); mez.clipAction(c).reset().play(); let dura = c.duration, n = Math.round(dura * FPS) + 1, q = new Float32Array(n * huesos.length * 4), cad = new Float32Array(n * 3), alturas = [[], []] as number[][], sitio = [[], []] as THREE.Vector3[][];
      for (let f = 0; f < n; f++) { mez.setTime(Math.min(f / FPS, c.duration - 1e-4)); huesos.forEach((h, i) => h.quaternion.toArray(q, (f * huesos.length + i) * 4)); pel.position.toArray(cad, f * 3); cuerpo.updateMatrixWorld(true); PATAS.forEach((_, k) => { pie[k][0].getWorldPosition(a); pie[k][1].getWorldPosition(b2); alturas[k].push(Math.min(a.y - alto[k][0], b2.y - alto[k][1])); sitio[k].push(b2.clone()); }); }
      if (CARRERA[c.name]) ({ n, dura, q, cad, alturas, sitio } = rehace(this, CARRERA[c.name], huesos, q, n, alturas, sitio));
      const corre = c.name.startsWith('Jog') || c.name.startsWith('Sprint'), anda = c.name.startsWith('Walk'), apoyo = PATAS.map((_, k) => Uint8Array.from(alturas[k], (h, f) => { const v = sitio[k][Math.min(n - 1, f + 1)].distanceTo(sitio[k][Math.max(0, f - 1)]) * FPS / 2, z = sitio[k][Math.min(n - 1, f + 1)].z - sitio[k][Math.max(0, f - 1)].z; return corre ? +(h < .012 && z < 0) : anda ? +(h < .03 && z < 0) : +(h < .045 && v < 1.1); })) as [Uint8Array, Uint8Array];
      let fase = 0, mejor = 9; if (corre || anda) for (let f = 1; f < n; f++) if (sitio[0][f].z < sitio[0][f - 1].z && Math.abs(sitio[0][f].z) + alturas[0][f] < mejor) { mejor = Math.abs(sitio[0][f].z) + alturas[0][f]; fase = f / (n - 1); }
      let pisa = 0, m = 0; if (corre || anda) for (const k of [0, 1]) for (let f = 1; f < n - 1; f++) if (apoyo[k][f]) { pisa += (sitio[k][f - 1].z - sitio[k][f + 1].z) * FPS / 2; m++; }
      this.clips.set(c.name, { n, dura, q, c: cad, apoyo, fase, pisa: m ? pisa / m : 1 });
    }
    mez.stopAllAction(); mez.uncacheRoot(cuerpo);
    const parte: Record<string, [string, string, number, boolean, string]> = {};
    for (const l of PATAS) { parte['lowerarm_twist_02_' + l] = ['lowerarm_' + l, 'hand_' + l, .45, false, 'hand_' + l]; parte['lowerarm_twist_01_' + l] = ['lowerarm_' + l, 'hand_' + l, .9, false, 'hand_' + l]; parte['calf_twist_02_' + l] = ['calf_' + l, 'foot_' + l, .4, false, 'foot_' + l]; parte['calf_twist_01_' + l] = ['calf_' + l, 'foot_' + l, .85, false, 'foot_' + l]; parte['upperarm_twist_01_' + l] = ['upperarm_' + l, 'clavicle_' + l, .1, true, 'lowerarm_' + l]; parte['upperarm_twist_02_' + l] = ['upperarm_' + l, 'clavicle_' + l, .55, true, 'lowerarm_' + l]; parte['thigh_twist_01_' + l] = ['thigh_' + l, 'pelvis', .15, true, 'calf_' + l]; parte['thigh_twist_02_' + l] = ['thigh_' + l, 'pelvis', .6, true, 'calf_' + l]; }
    for (const [n, [de, ref, p, raiz, fin]] of Object.entries(parte)) { if (this.i[n] === undefined) continue; const d = this.i[de], r = this.i[ref], A = raiz ? r : d, B = raiz ? d : r, dir = this.reposoP[this.i[fin]].clone().sub(this.reposoP[d]).normalize(); this.torsion.push({ n: this.i[n], de: d, ref: r, parte: p, raiz, eje: dir.clone().applyQuaternion(this.reposo[B].clone().invert()), rel: this.reposo[A].clone().invert().multiply(this.reposo[B]).invert(), local: this.reposo[d].clone().invert().multiply(this.reposo[this.i[n]]) }); }

    // La pose final se escribe completa. Para las correcciones intermedias solo
    // se consultan cabeza, pies, torsión y sus antecesores, en orden de jerarquía.
    const necesarios = new Set([this.i.head, this.i.ball_l, this.i.ball_r]);
    for (const t of this.torsion) { necesarios.add(t.de); necesarios.add(t.ref); }
    for (const h of necesarios) if (this.padre[h] >= 0) necesarios.add(this.padre[h]);
    for (let h = 0; h < huesos.length; h++) {
      this.ramas.push([]);
      if (!necesarios.has(h)) continue;
      this.activos.push(h);
      for (let a = h; a >= 0; a = this.padre[a]) this.ramas[a].push(h);
    }
  }
}

/** muelle de una dimensión: `hz` rapidez, `z` cuánto se frena (menos de 1 rebota) */
class Muelle { x = 0; v = 0; private k: number; private c: number; constructor(hz: number, z: number) { const w = hz * 6.283; this.k = w * w; this.c = 2 * z * w; } paso(meta: number, dt: number) { const n = Math.ceil(dt * 120) || 1, h = dt / n; for (let i = 0; i < n; i++) { this.v += (this.k * (meta - this.x) - this.c * this.v) * h; this.x += this.v * h; } return this.x; } }
/** resto de una transición: cuánto falta para llegar a la nueva postura, y a qué ritmo (polinomio de quinto grado) */
class Resto {
  eje = new V(); x0 = 0; private v0 = 0; private a0 = 0; private A = 0; private B = 0; private C = 0; t1 = 0;
  pon(x0: number, v0: number, t1: number) { if (x0 < 0) { x0 = -x0; v0 = -v0; this.eje.negate(); } v0 = tope(v0, -40, 0); if (v0 < 0) t1 = Math.min(t1, -5 * x0 / v0); this.x0 = x0; this.v0 = v0; this.t1 = t1; if (x0 < 1e-4 || t1 < .01) { this.x0 = 0; return; } const a0 = this.a0 = Math.max(0, (-8 * v0 * t1 - 20 * x0) / (t1 * t1)), t2 = t1 * t1, t3 = t2 * t1; this.A = -(a0 * t2 + 6 * v0 * t1 + 12 * x0) / (2 * t3 * t2); this.B = (3 * a0 * t2 + 16 * v0 * t1 + 30 * x0) / (2 * t3 * t1); this.C = -(3 * a0 * t2 + 12 * v0 * t1 + 20 * x0) / (2 * t3); }
  en(t: number) { if (!this.x0 || t >= this.t1) return 0; return ((((this.A * t + this.B) * t + this.C) * t + this.a0 / 2) * t + this.v0) * t + this.x0; }
}
interface Pie { clavado: boolean; x: number; z: number; giro: number; ex: number; ez: number; eg: number; paso: number; dx: number; dz: number; dg: number; /** dónde quedó en el mundo */ wx?: number; wz: number }

/** segundos que se adelanta al brazo cada pieza del tronco durante un golpe, y lo que puede llegar a separarse (radianes) */
const TIRA: [string, number][] = [['pelvis', .060], ['spine_01', .048], ['spine_02', .036], ['spine_03', .022]], SEPARA = .5;
/** lo que sigue de largo al frenar: rapidez del muelle, cuánto se frena y qué parte del frenazo recoge */
const SIGUE: [string, number, number, number][] = [['spine_01', 4.6, .52, .45], ['spine_02', 4.6, .5, .5], ['spine_03', 4.8, .48, .5], ['clavicle_l', 5, .5, .6], ['upperarm_l', 5, .46, .85], ['lowerarm_l', 5.4, .42, .9], ['hand_l', 6, .4, .9], ['clavicle_r', 7, .6, .6], ['upperarm_r', 8, .6, .9], ['lowerarm_r', 8.5, .55, .95], ['hand_r', 9, .55, 1]];
const q1 = new Q(), q2 = new Q(), q3 = new Q(), v1 = new V(), v2 = new V(), v3 = new V(), v4 = new V(), v5 = new V(), v6 = new V(), qa = new Q(), qb = new Q(), q4 = new Q(), m1 = new THREE.Matrix4(), UNO = new V(1, 1, 1);
const PASO = .19;
export class Cuerpo {
  private m: Movimientos; private huesos: THREE.Object3D[]; private raiz: THREE.Object3D; private q: THREE.Quaternion[]; private meta: THREE.Quaternion[]; private antes: THREE.Quaternion[]; private antes2: THREE.Quaternion[]; /** la última postura dibujada, con todas las capas */ private vista: THREE.Quaternion[]; private cadVista = new V(); private pisaba = false; private wq: THREE.Quaternion[]; private wp: THREE.Vector3[];
  private cad = new V(); private cadMeta = new V(); private cadAntes = new V(); private cadAntes2 = new V(); private restos: Resto[]; private restoCad = [new Resto(), new Resto(), new Resto()]; private tResto = 9; private dtAntes = 1 / 60;
  private llave = ''; private ciclo = 0; private reposa = Math.random() * 9; private desvio = 0; private atras = false; private rapidez = 0; private pies: [Pie, Pie]; private vx = 0; private vz = 0; private lx?: number; private lz = 0; private ax = 0; private az = 0;
  // La corrección de cadera cambia la postura. Conservar los apoyos originales
  // en memoria propia de cada luchador para reutilizarlos en el siguiente paso.
  private readonly apoyos = {
    bola: PATAS.map(() => new V()), tob: PATAS.map(() => new V()),
    pieQ: PATAS.map(() => new Q()), bolaQ: PATAS.map(() => new Q()),
    metas: PATAS.map(() => new V())
  };
  private inclina = new Muelle(2.6, .72); private ladea = new Muelle(2.4, .7); private hunde = new Muelle(4.2, .62); private tira = new Muelle(4.6, .55); private empuja = new Muelle(4.4, .6); private cede = [new Muelle(3.1, .33), new Muelle(3.1, .33), new Muelle(2.8, .36)]; private latiga = [new Muelle(4.2, .3), new Muelle(4.2, .3)]; private cadX = new Muelle(2.9, .5); private cadZ = new Muelle(2.9, .5); private baja = 0; private zancada = 1; private cambia = false; private ojos = new V(); private largo: number; /** con la pierna más corta, más pasos */ private presto = 1;
  /** lo que las capas mueven el pecho respecto a la animación pura: sirve para llevar la estela con la hoja */
  readonly marco = new THREE.Matrix4(); private pechoPuro = new THREE.Matrix4();
  private readonly temple: Temple; private readonly espera: string; /** segundos del ciclo de reposo */ get tReposo() { return this.reposa; }
  private aliento = Math.random() * 6; /** de 0 a 1: cuánto se nota el reposo, y cuánto le falta el aire */ private calma = 1; private fatiga = 0; private sostiene: number;
  private readonly sigueA: { h: number; k: number; c: number; g: number; e: THREE.Vector3; v: THREE.Vector3; w: THREE.Vector3; q: THREE.Quaternion }[]; private frescos = true;
  private readonly tiran: { h: number; antes: number }[]; private readonly cuelgan: number[]; private readonly adelanto = new V(); private enrosca = new Muelle(4.4, .58); /** cuánto se le quita al encogerse de los tajos originales */ private yergue = 0; private torsiones = new Map<object, number>();
  constructor(m: Movimientos, raiz: THREE.Object3D, cuerpo: THREE.Object3D, tipo: Tipo = 'guerrero') {
    this.temple = TEMPLES[tipo]; this.espera = m.clips.has(espera(tipo)) ? espera(tipo) : 'Sword_Idle'; this.sostiene = tipo === 'rai' ? .3 : 1;      // el brazo del escudo va más sujeto
    const porte = m.clips.get('Porte') ?? m.clips.get('Porte_r'); if (porte) { const solo = m.clips.has('Porte') ? '[lr]' : 'r', brazo = new RegExp(`^(clavicle|upperarm|lowerarm|hand|index|middle|ring|pinky|thumb).*_${solo}$`); this.porte = { clip: porte, huesos: m.nombres.map(n => brazo.test(n)), peso: .94 }; }
    this.sigueA = SIGUE.map(([n, hz, z, g]) => ({ h: m.i[n], k: (hz * 6.283) ** 2, c: 2 * z * hz * 6.283, g: g * (/_l$/.test(n) ? this.sostiene : 1) * this.temple.peso, e: new V(), v: new V(), w: new V(), q: new Q() }));
    this.tiran = TIRA.map(([n, antes]) => ({ h: m.i[n], antes })); this.cuelgan = ['upperarm_l', 'upperarm_r', 'thigh_l', 'thigh_r'].map(n => m.i[n]);
    this.m = m; this.raiz = raiz; this.huesos = m.nombres.map(n => cuerpo.getObjectByName(n)!); const n = m.nombres.length, qs = () => Array.from({ length: n }, () => new Q()); this.q = qs(); this.meta = qs(); this.antes = qs(); this.antes2 = qs(); this.vista = qs(); this.wq = qs(); this.wp = Array.from({ length: n }, () => new V()); this.restos = Array.from({ length: n }, () => new Resto());
    const pie = (): Pie => ({ clavado: false, x: 0, z: 0, giro: 0, ex: 0, ez: 0, eg: 0, paso: -1, dx: 0, dz: 0, dg: 0, wz: 0 }); this.pies = [pie(), pie()]; const p = m.reposoP, i = m.i; this.largo = p[i.thigh_l].distanceTo(p[i.calf_l]) + p[i.calf_l].distanceTo(p[i.foot_l]); this.presto = Math.sqrt(.924 / this.largo);
  }

  /** empieza de cero en la postura que toque, sin transición */
  olvida() { this.llave = ''; this.tResto = 9; this.restos.forEach(r => { r.x0 = 0; }); this.restoCad.forEach(r => { r.x0 = 0; }); for (const p of this.pies) { p.clavado = false; p.paso = -1; p.ex = p.ez = p.eg = 0; p.wx = undefined; } for (const m of [this.inclina, this.ladea, this.hunde, this.tira, this.empuja, ...this.cede, ...this.latiga, this.cadX, this.cadZ, this.enrosca]) m.x = m.v = 0; this.frescos = true; this.yergue = 0; this.adelanto.set(0, 0, 0); this.vx = this.vz = this.ax = this.az = this.baja = 0; this.lx = undefined; this.ojos.set(0, 0, 0); }
  // ---------------------------------------------------------------- posturas
  private lee(clip: Clip, t: number, bucle: boolean, a: THREE.Quaternion[], cad: THREE.Vector3, peso: number, torso?: boolean[]) {
    const n = clip.n - 1; let f = t * FPS; f = bucle ? ((f % n) + n) % n : tope(f, 0, n); const i = Math.min(n - 1, Math.floor(f)), k = f - i, N = a.length;
    for (let h = 0; h < N; h++) { if (torso && !torso[h]) continue; q1.fromArray(clip.q, (i * N + h) * 4); q2.fromArray(clip.q, ((i + 1) * N + h) * 4); q1.slerp(q2, k); if (peso >= 1) a[h].copy(q1); else a[h].slerp(q1, peso); }
    if (torso) return i; v1.fromArray(clip.c, i * 3).lerp(v2.fromArray(clip.c, (i + 1) * 3), k); if (peso >= 1) cad.copy(v1); else cad.lerp(v1, peso); return i;
  }
  /** Un golpe nace en la cadera: el tronco se lee un poco por delante en el tiempo, y brazos y piernas conservan el rumbo que tenían. La hoja llega cuando dicen las reglas. */
  private adelanta(clip: Clip, l: Luchador) {
    const a = l.ataque!, S = a.suelo, B = a.brinco, libre = (S ? suave(Math.abs(l.tClip - S[0] - .04), .16, .42) : 1) * (B ? 1 - suave(l.tClip, B[0] - .12, B[0]) * (1 - suave(l.tClip, B[1], B[1] + .12)) : 1) /* en el aire no hay suelo del que tirar */, { padre, base } = this.m, N = this.meta.length, n = clip.n - 1; this.adelanto.set(0, 0, 0);
    const rumbo = (h: number, sale: THREE.Quaternion) => { sale.identity(); for (let x = h; x >= 0; x = padre[x]) sale.premultiply(this.meta[x]); return sale; };
    const puros = this.cuelgan.map((h, k) => rumbo(h, this.rumbos[k]));
    for (const { h, antes } of this.tiran) {
      const f = tope(Math.max(l.tClip, Math.min(a.fin, enCurva(a.curva, l.t + antes * libre))) * FPS, 0, n), i = Math.min(n - 1, Math.floor(f)); q1.fromArray(clip.q, (i * N + h) * 4).slerp(q2.fromArray(clip.q, ((i + 1) * N + h) * 4), f - i);
      const an = this.meta[h].angleTo(q1); if (an > 1e-4) this.meta[h].slerp(q1, Math.min(1, SEPARA * Math.tanh(an / SEPARA) / an));
      if (h === this.m.i.pelvis) { v1.fromArray(clip.c, i * 3).lerp(v2.fromArray(clip.c, (i + 1) * 3), f - i).sub(this.cadMeta).applyQuaternion(base); v1.y = 0; if (v1.length() > .10) v1.setLength(.10); this.adelanto.copy(v1); this.cadMeta.add(v1.applyQuaternion(q2.copy(base).invert())); }
    }
    this.cuelgan.forEach((h, k) => { this.meta[h].copy(rumbo(padre[h], q1).invert().multiply(puros[k])); });
  }
  private readonly rumbos = [new Q(), new Q(), new Q(), new Q()];
  /** Hacia dónde gira el tronco en un golpe, de -1 a 1. Se mira una vez por golpe. */
  private torsionDe(clip: Clip, g: { desde: number; hasta: number }) {
    let s = this.torsiones.get(g); if (s !== undefined) return s; const pecho = (t: number) => { const f = tope(Math.round(t * FPS), 0, clip.n - 1), N = this.meta.length; q1.identity(); for (let h = this.m.i.spine_03; h >= 0; h = this.m.padre[h]) q1.premultiply(q2.fromArray(clip.q, (f * N + h) * 4)); q1.premultiply(this.m.base).multiply(q2.copy(this.m.reposo[this.m.i.spine_03]).invert()); v1.set(0, 0, 1).applyQuaternion(q1); return Math.atan2(v1.x, v1.z); };
    s = 0; for (let t = g.desde - .10; t < g.hasta; t += .03) s += giroCorto(pecho(Math.min(g.hasta, t + .03)) - pecho(t)); s = Math.tanh(s * 1.6); this.torsiones.set(g, s); return s;
  }
  /** Lo que se detiene de golpe sigue un poco, vuelve y se asienta: cada hueso cuelga de un muelle que hereda la velocidad que pierde. */
  private asientaSe(dt: number, hinca: number, cuanto: number) {
    if (dt < 1e-4) { for (const s of this.sigueA) if (s.e.lengthSq() > 1e-8) { const a = s.e.length(); this.q[s.h].premultiply(q1.setFromAxisAngle(v1.copy(s.e).divideScalar(a), a)); } return; }
    for (const s of this.sigueA) {
      const x = this.q[s.h]; if (this.frescos) { s.q.copy(x); s.e.set(0, 0, 0); s.v.set(0, 0, 0); s.w.set(0, 0, 0); continue; }
      q1.copy(s.q).invert().premultiply(x); if (q1.w < 0) q1.set(-q1.x, -q1.y, -q1.z, -q1.w); const seno = Math.hypot(q1.x, q1.y, q1.z), an = 2 * Math.atan2(seno, q1.w); v1.set(q1.x, q1.y, q1.z).multiplyScalar(seno > 1e-7 ? an / seno / dt : 0); s.q.copy(x);
      v2.subVectors(s.w, v1); s.w.copy(v1); if (v2.length() > 50) v2.setLength(50); s.v.addScaledVector(v2, s.g * cuanto * (1 - .9 * hinca)); if (hinca > 0) { const f = Math.exp(-22 * hinca * dt); s.e.multiplyScalar(f); s.v.multiplyScalar(f); }
      const n = Math.ceil(dt * 240), h = dt / n; for (let i = 0; i < n; i++) { s.v.addScaledVector(s.e, -s.k * h).multiplyScalar(1 / (1 + s.c * h)); s.e.addScaledVector(s.v, h); }
      const a = s.e.length(); if (a > .42) s.e.setLength(.42); if (a > 1e-4) x.premultiply(q1.setFromAxisAngle(v1.copy(s.e).normalize(), Math.min(a, .42)));
    }
    this.frescos = false;
  }
  private fk(rama = this.m.activos) {
    const { padre, pos, base, origen, i } = this.m;
    for (const h of rama) {
      const a = padre[h], p = h === i.pelvis ? this.cad : pos[h];
      const rotacion = a < 0 ? base : this.wq[a];
      this.wq[h].multiplyQuaternions(rotacion, this.q[h]);
      this.wp[h].copy(p).applyQuaternion(rotacion).add(a < 0 ? origen : this.wp[a]);
    }
  }
  /** Un giro local solo cambia las posiciones de esa rama. */
  private gira(h: number, d: THREE.Quaternion) {
    const a = this.m.padre[h], P = a < 0 ? this.m.base : this.wq[a];
    q3.copy(P).invert().multiply(d).multiply(P);
    this.q[h].premultiply(q3);
    this.fk(this.m.ramas[h]);
  }
  /** varios huesos seguidos se reparten un giro (cabeceo, ladeo, guiñada) */
  private reparte(huesos: string[], partes: number[], cabeceo: number, ladeo: number, guinada: number) { huesos.forEach((n, k) => { const p = partes[k]; q1.setFromAxisAngle(ARRIBA, guinada * p); q1.multiply(q2.setFromAxisAngle(LADO, cabeceo * p)); q1.multiply(q2.setFromAxisAngle(v1.set(0, 0, 1), ladeo * p)); this.gira(this.m.i[n], q1); }); }

  /** empujón que recibe el cuerpo; `dir` en el mundo, `fuerza` 1 es un tajo normal */
  sacude(dir: number, fuerza: number, giro = 0) { const a = dir - this.raiz.rotation.y, s = Math.sin(a), c = Math.cos(a); this.cede[0].v += c * fuerza * 15; this.cede[1].v -= s * fuerza * 13; this.cede[2].v += (giro || (Math.random() < .5 ? -1 : 1)) * fuerza * 12; this.latiga[0].v -= c * fuerza * 15; this.latiga[1].v += s * fuerza * 13; this.cadX.v += s * fuerza * 3; this.cadZ.v += c * fuerza * 3; this.hunde.v += fuerza * 1.5; }

  // ---------------------------------------------------------------- un fotograma
  /** `mira`: punto del mundo al que atiende */
  paso(l: Luchador, dt: number, escala: number, mira?: THREE.Vector3) {
    const { i, clips } = this.m, suelto = l.estado === 'libre' && !l.vuelta, camina = suelto && /_Loop$|^Sword_Idle$/.test(l.clip), quietud = clips.get(this.espera)!; this.adelanto.set(0, 0, 0);
    if (this.lx !== undefined && Math.hypot(l.x - this.lx, l.z - this.lz) > .9) this.olvida(); if (this.lx === undefined) { this.lx = l.x; this.lz = l.z; } if (dt > 1e-4) { const vx = tope((l.x - this.lx) / dt, -14, 14), vz = tope((l.z - this.lz) / dt, -14, 14), k = 1 - Math.exp(-22 * dt); this.ax += ((vx - this.vx) / dt * .5 - this.ax) * k; this.az += ((vz - this.vz) / dt * .5 - this.az) * k; this.vx += (vx - this.vx) * k; this.vz += (vz - this.vz) * k; } this.lx = l.x; this.lz = l.z;
    // 1 · la animación que toca
    let apoyo: [number, number], llave = l.clip + l.serie; this.reposa += dt; this.fatiga = tope(this.fatiga + dt * (l.estado === 'ataque' || l.estado === 'esquiva' ? .30 : l.estado === 'herido' ? .5 : -.12), 0, 1); this.aliento += dt * 6.283 * this.temple.respira * (1 + this.fatiga * .8);
    if (camina) {
      llave = 'camina'; const v = this.rapidez += (l.v / escala - this.rapidez) * (1 - Math.exp(-14 * dt)); let d = l.rumbo === undefined || v < .1 ? 0 : giroCorto(l.rumbo - l.giro); if (Math.abs(d) > (this.atras ? 1.45 : 1.75)) { this.atras = true; d = giroCorto(d + Math.PI); } else if (v > .1) this.atras = false; this.desvio += giroCorto(d - this.desvio) * (1 - Math.exp(-9 * dt));
      const paso = v < 1.3 ? .8 + v * .12 : (v < 4.8 ? .956 + (v - 1.3) * .207 : 1.68 + (v - 4.8) * .132) * (1 + (this.presto - 1) * suave(v, 1.3, 3)); this.ciclo += dt * paso * (this.atras ? -1 : 1) * suave(v, 0, .3);
      this.lee(quietud, this.reposa, true, this.meta, this.cadMeta, 1); let c = 'Walk_Loop', pisa = 0; const pone = (n: string, w: number) => { if (w > .002) { const k = clips.get(n)!; pisa += (k.pisa * k.dura - pisa) * w; this.lee(k, (this.ciclo + k.fase) * k.dura, true, this.meta, this.cadMeta, w); if (w > .5) c = n; } }; pone('Walk_Loop', suave(v, .1, .9)); pone('Jog_Fwd_Loop', suave(v, 1.7, 3.6)); pone('Sprint_Loop', suave(v, 5.2, 7)); const alerta = .85 * (1 - suave(v, 2.2, 4.2)) * suave(v, .1, .5); if (alerta > .01) this.lee(quietud, this.reposa, true, this.meta, this.cadMeta, alerta, this.m.torso);     // despacio se anda en guardia, no de paseo
      if (this.porte) { const w = this.porte.peso * suave(v, 1.9, 3.8); if (w > .01) this.lee(this.porte.clip, this.ciclo * this.porte.clip.dura, true, this.meta, this.cadMeta, w, this.porte.huesos); }      // corriendo, los brazos llevan el arma como pesa
      this.zancada = tope(v / (pisa * paso || 1), .4, 1.35); if (v < .35) apoyo = [1, 1]; else { const k = clips.get(c)!, f = Math.floor((((this.ciclo + k.fase) % 1) + 1) % 1 * (k.n - 1)); apoyo = [k.apoyo[0][f], k.apoyo[1][f]]; }
    } else { const c = clips.get(l.clip)!, f = this.lee(c, l.tClip, /_Loop$|_Idle$/.test(l.clip), this.meta, this.cadMeta, 1); apoyo = [c.apoyo[0][f], c.apoyo[1][f]]; if (l.estado === 'herido') { this.lee(quietud, this.reposa, true, this.meta, this.cadMeta, .6); apoyo = [1, 1]; } if (l.estado === 'ataque' && l.ataque && l.y < .04) this.adelanta(c, l); this.rapidez = l.v / escala; this.desvio *= Math.exp(-9 * dt); }
    // 2 · inercia: al cambiar de animación se guarda lo que falta para llegar a ella y se va gastando
    const N = this.q.length, iP = i.pelvis, en = l.estado, quieta = en === 'libre' || en === 'ataque' || en === 'guardia' || en === 'herido' || en === 'aturdido', firme = quieta && l.y < .04;
    if (llave !== this.llave && this.pisaba && !firme) { for (let k = 0; k < N; k++) { this.antes[k].copy(this.vista[k]); this.antes2[k].copy(this.vista[k]); } this.cadAntes.copy(this.cadVista); this.cadAntes2.copy(this.cadVista); this.frescos = true; }     // al saltar o caer no se pierde de golpe lo que ponían las capas
    this.pisaba = firme;
    if (llave !== this.llave) {
      if (this.llave) { const dura = l.estado === 'ataque' ? .16 : l.estado === 'herido' || l.estado === 'aturdido' ? .11 : l.estado === 'caido' ? (l.clip === 'LayToIdle' ? .3 : .12) : l.estado === 'muerto' ? .16 : l.estado === 'esquiva' ? .14 : l.estado === 'rendido' ? .3 : l.estado === 'rebote' ? .12 : l.estado === 'guardia' ? .16 : l.vuelta ? .22 : .38, h = this.dtAntes;
        for (let k = 0; k < N; k++) { const r = this.restos[k]; q1.copy(this.meta[k]).invert(); q2.multiplyQuaternions(this.antes[k], q1); if (q2.w < 0) q2.set(-q2.x, -q2.y, -q2.z, -q2.w); const s = Math.hypot(q2.x, q2.y, q2.z), x0 = 2 * Math.atan2(s, q2.w); r.eje.set(q2.x, q2.y, q2.z); if (s > 1e-6) r.eje.divideScalar(s); q3.multiplyQuaternions(this.antes2[k], q1); const xa = giroCorto(2 * Math.atan2(q3.x * r.eje.x + q3.y * r.eje.y + q3.z * r.eje.z, q3.w)); r.pon(x0, (x0 - xa) / h, dura); }
        (['x', 'y', 'z'] as const).forEach((e, k) => { const r = this.restoCad[k], x0 = this.cadAntes[e] - this.cadMeta[e], xa = this.cadAntes2[e] - this.cadMeta[e]; r.eje.set(1, 0, 0); r.pon(x0, (x0 - xa) / h, dura); }); this.tResto = 0; }
      this.llave = llave; this.cambia = true;
    } else this.tResto += dt;
    for (let k = 0; k < N; k++) { const x = this.restos[k].en(this.tResto); this.q[k].copy(this.meta[k]); if (x) this.q[k].premultiply(q1.setFromAxisAngle(this.restos[k].eje, x)); }
    this.cad.copy(this.cadMeta); (['x', 'y', 'z'] as const).forEach((e, k) => { const r = this.restoCad[k]; this.cad[e] += r.en(this.tResto) * r.eje.x; });
    if (dt > 1e-4) { for (let k = 0; k < N; k++) { this.antes2[k].copy(this.antes[k]); this.antes[k].copy(this.q[k]); } this.cadAntes2.copy(this.cadAntes); this.cadAntes.copy(this.cad); this.dtAntes = dt; }
    const S = en === 'ataque' ? l.ataque?.suelo : undefined; let hinca = S ? 1 - suave(Math.abs(l.tClip - S[0] - .04), .16, .42) : 0; for (const x of S && l.ataque!.suelos || []) hinca = Math.max(hinca, 1 - suave(Math.abs(l.tClip - x[0] - .04), .16, .42));      // la hoja va al suelo: ahí ni se adelanta ni rebota
    this.asientaSe(dt, hinca, camina ? 1 - .55 * suave(this.rapidez, 1.7, 3.6) : firme ? 1 : .5);
    this.fk(); this.pechoPuro.compose(this.wp[i.spine_03], this.wq[i.spine_03], v5.set(1, 1, 1));
    // 3 · la cadera apunta hacia donde camina y la espalda deshace el giro
    if (Math.abs(this.desvio) > .01) { this.gira(iP, q1.setFromAxisAngle(ARRIBA, this.desvio)); this.reparte(['spine_01', 'spine_02', 'spine_03'], [.34, .33, .33], 0, 0, -this.desvio); }
    // pies de la animación, antes de que las capas muevan el cuerpo
    const G = this.raiz.rotation.y, sg = Math.sin(G), cg = Math.cos(G), corre = this.rapidez, k = camina ? this.zancada : 1, ds = Math.sin(this.desvio), dc = Math.cos(this.desvio), quieto = suave(corre, .1, .5);
    const { bola, tob, pieQ, bolaQ } = this.apoyos;
    if (firme) for (let n = 0; n < PATAS.length; n++) {
      const pie = i['foot_' + PATAS[n]], punta = i['ball_' + PATAS[n]];
      const b = bola[n].copy(this.wp[punta]).sub(this.adelanto), w = tob[n].copy(this.wp[pie]).sub(this.adelanto);
      pieQ[n].copy(this.wq[pie]);
      bolaQ[n].copy(this.wq[punta]);
      if (camina && quieto > 0) {
        const r = ((b.x - this.wp[iP].x) * ds + (b.z - this.wp[iP].z) * dc) * (k - 1) * quieto;
        w.x += ds * r; w.z += dc * r;
        b.x += ds * r; b.z += dc * r;
      }
    }
    // 4 · resortes del tronco
    const af = (this.ax * sg + this.az * cg) / escala, al = (this.ax * cg - this.az * sg) / escala, vf = this.vx * sg + this.vz * cg;
    let carga = 0, suelta = 0, tuerce = 0; if (l.ataque) { const g = l.ataque.golpes, s = g.find(x => l.tClip < x.hasta + .06), f = s?.fuerte ? 1.35 : 1; if (s) { suelta = suave(l.tClip, s.desde - .05, s.desde + .02) * f; carga = (1 - suelta / f) * suave(l.tClip, s.desde - .24, s.desde - .07) * f; tuerce = this.torsionDe(clips.get(l.clip)!, s) * (suelta * .15 - carga * .24) * (1 - hinca); } }
    const act = firme ? 1 : 0, in_ = this.inclina.paso(act * (tope(af * .010, -.20, .22) + tope(vf * .014, -.05, .10)), dt), la = this.ladea.paso(act * tope(-al * .010, -.20, .20), dt), hu = Math.max(-.02, this.hunde.paso(act * (carga * .045 + suelta * .075 + (en === 'guardia' ? .03 : 0) + (camina ? .075 * suave(corre, .2, .8) * (1 - suave(corre, 2.2, 4)) : 0)), dt)), ti = this.tira.paso(act * (suelta * .15 - carga * .10), dt), em = this.empuja.paso(act * (suelta * .085 - carga * .05), dt), en_ = this.enrosca.paso(act * tuerce, dt);
    const c0 = this.cede[0].paso(0, dt), c1 = this.cede[1].paso(0, dt), c2 = this.cede[2].paso(0, dt), h0 = this.latiga[0].paso(0, dt), h1 = this.latiga[1].paso(0, dt), cx = this.cadX.paso(0, dt), cz = this.cadZ.paso(0, dt);
    if (firme) {
      // los tajos originales se hacen una bola al cargar: aquí el pecho no se dobla tanto ni la cadera baja tanto, salvo cuando la hoja va al suelo
      this.yergue += ((l.clip.startsWith('Sword_') && (en === 'ataque' || l.vuelta) ? 1 - hinca : 0) - this.yergue) * (1 - Math.exp(-14 * dt));
      if (this.yergue > .01) { v6.set(0, 1, 0).applyQuaternion(q1.copy(this.m.reposo[i.spine_03]).invert()).applyQuaternion(this.wq[i.spine_03]); const an = Math.acos(tope(v6.y, -1, 1)), quita = Math.max(0, an - .40) * .55 * this.yergue, sube = Math.max(0, .84 - this.wp[iP].y) * .5 * this.yergue; if (sube) this.mueve(iP, 0, sube, 0); if (quita > .004) { v6.cross(ARRIBA).normalize(); this.gira(iP, q1.setFromAxisAngle(v6, quita * .3)); for (const h of [i.spine_01, i.spine_02, i.spine_03]) this.gira(h, q1.setFromAxisAngle(v6, quita * .234)); } else if (sube) this.fk(); }
      // respira, se mece y le baila la hoja; tras pelear jadea un rato
      const T = this.temple, R = this.reposa; this.calma += ((en === 'libre' && camina ? 1 - quieto : en === 'guardia' || en === 'aturdido' ? .45 : 0) - this.calma) * (1 - Math.exp(-(en === 'ataque' ? 16 : 3.5) * dt));
      const C = this.calma, jadea = 1 + this.fatiga * .9, ola = Math.sin(this.aliento) + .22 * Math.sin(2 * this.aliento - .6), aire = ola * T.hondo * jadea * (.35 + .65 * C), W = T.compas * 6.283, peso = (Math.sin(R * W) + .45 * Math.sin(R * W * 1.73 + 1.1)) * C, ronda = (Math.sin(R * W * .71 + 2) + .5 * Math.sin(R * W * 1.37 + .4)) * C, m = T.mece;
      this.mueve(iP, cx + peso * m, -hu - (1 + ola) * .004 * T.hondo * jadea - Math.abs(peso) * m * .30, cz + em + (in_ * .30) + ronda * m * .7);
      this.gira(iP, q1.setFromAxisAngle(ARRIBA, en_ * .45 + ronda * m * 1.5).multiply(q2.setFromAxisAngle(LADO, in_ * .55 + ti * .3)).multiply(q3.setFromAxisAngle(v1.set(0, 0, 1), la * .6 + peso * m * .8)));
      this.reparte(['spine_01', 'spine_02', 'spine_03'], [.28, .34, .38], in_ * .45 + ti * .7 + c0 * .88 - aire * .030, la * .4 + c1 * .88 - peso * m * 1.5, c2 * .8 + en_ - ronda * m * 1.1); this.reparte(['neck_01', 'head'], [.4, .6], h0 * .55 - in_ * .7 - ti * .6 + aire * .020, h1 * .55 - la * .8 + peso * m * .6, -en_ * .8);
      this.gira(i.clavicle_l, q1.setFromAxisAngle(v1.set(0, 0, 1), aire * .030)); this.gira(i.clavicle_r, q1.setFromAxisAngle(v1.set(0, 0, 1), -aire * .030));      // al coger aire suben los hombros
      if (C > .02) { const p = T.pulso / 57.3 * C, a = Math.sin(R * 2.3 + .5) * .6 + Math.sin(R * 3.71) * .4, b = Math.sin(R * 1.87 + 1.9) * .6 + Math.sin(R * 4.13 + 1) * .4; this.gira(i.lowerarm_r, q1.setFromAxisAngle(LADO, p * .5 * b - aire * .012)); this.gira(i.hand_r, q1.setFromAxisAngle(LADO, p * a).multiply(q2.setFromAxisAngle(ARRIBA, p * .8 * b))); this.gira(i.lowerarm_l, q1.setFromAxisAngle(LADO, (p * .7 * Math.sin(R * 1.61) - aire * .016) * this.sostiene)); }
    } else { this.calma = 0; const jadeo = en === 'rendido' ? Math.sin(this.aliento * 1.6) * .05 : 0; this.reparte(['spine_02', 'head'], [.5, .5], c0 * .2 - jadeo, c1 * .2, 0); }
    // 5 · la mirada
    { const cab = i.head, f = v1.set(0, 0, 1).applyQuaternion(q1.copy(this.m.reposo[cab]).invert()).applyQuaternion(this.wq[cab]).normalize(); let w = 0; v2.copy(f);
      if (mira && firme) { this.aCuerpo(mira, v2, escala).sub(this.wp[cab]).normalize(); const pecho = v3.set(0, 0, 1).applyQuaternion(q1.copy(this.m.reposo[i.spine_03]).invert()).applyQuaternion(this.wq[i.spine_03]).normalize(), ang = pecho.angleTo(v2); w = (en === 'aturdido' ? 0 : en === 'herido' ? .25 : .85) * (1 - suave(ang, 1.5, 2.3)); if (ang > 1.15) v2.lerp(pecho, 1 - 1.15 / ang).normalize(); }
      v3.crossVectors(f, v2); const s = v3.length(), an = Math.atan2(s, f.dot(v2)) * w; if (s > 1e-5) v3.multiplyScalar(an / s); else v3.set(0, 0, 0); this.ojos.lerp(v3, 1 - Math.exp(-11 * dt)); const g = this.ojos.length(); if (g > .002) { v4.copy(this.ojos).divideScalar(g); this.gira(i.neck_01, q1.setFromAxisAngle(v4, g * .4)); this.gira(cab, q1.setFromAxisAngle(v4, g * .6)); } }
    // 6 · los pies
    if (this.alPisar && !firme) this.enVuelo.fill(false);
    if (firme) this.planta(tob, bola, pieQ, bolaQ, apoyo, dt, escala, camina && corre > .35, camina && corre > 1.7); else {
      this.pies.forEach((p, k) => { const b = this.wp[i['ball_' + PATAS[k]]]; p.clavado = false; p.paso = -1; p.ex = p.ez = p.eg = 0; p.wx = l.x + (cg * b.x + sg * b.z) * escala; p.wz = l.z + (cg * b.z - sg * b.x) * escala; }); this.baja = 0; this.cambia = false;
      const hondo = Math.min(0, ...PATAS.map((p, k) => this.suela(k, this.wp[i['foot_' + p]], this.wq[i['foot_' + p]], this.wq[i['ball_' + p]]))); if (hondo < -.004) { this.mueve(iP, 0, -hondo, 0); this.fk(); }
    }
    this.marco.compose(this.wp[i.spine_03], this.wq[i.spine_03], v5.set(1, 1, 1)).multiply(this.pechoPuro.invert()); this.escribe();
  }
  private mueve(h: number, x: number, y: number, z: number) { const a = this.m.padre[h]; this.cad.add(v1.set(x, y, z).applyQuaternion(q1.copy(a < 0 ? this.m.base : this.wq[a]).invert())); }
  private aCuerpo(p: THREE.Vector3, sale: THREE.Vector3, escala: number) { return sale.copy(p).sub(this.raiz.position).applyAxisAngle(ARRIBA, -this.raiz.rotation.y).divideScalar(escala); }

  /** Inicio del apoyo del antepié, en coordenadas del mundo. */
  alPisar?: (pie:number, x:number, z:number)=>void;
  private enVuelo = [false, false];
  private planta(tob: THREE.Vector3[], bola: THREE.Vector3[], pieQ: THREE.Quaternion[], bolaQ: THREE.Quaternion[], apoyo: [number, number], dt: number, escala: number, andando: boolean, corriendo: boolean) {
    const { i } = this.m, G = this.raiz.rotation.y, s = Math.sin(G), c = Math.cos(G), R = this.raiz.position, metas = this.apoyos.metas;
    this.pies.forEach((p, k) => {
      const t = tob[k], b = bola[k], ax = R.x + (c * b.x + s * b.z) * escala, az = R.z + (c * b.z - s * b.x) * escala, aire = b.y - this.m.reposoP[i['ball_' + PATAS[k]]].y, otro = this.pies[1 - k]; let alza = 0;
      if (this.cambia && !p.clavado && p.paso < 0 && p.wx !== undefined) { p.ex = p.wx - ax; p.ez = p.wz - az; }
      if (p.paso >= 0) {                                   // un paso para volver a ponerse debajo del cuerpo
        p.paso += dt / PASO; const x = Math.min(1, p.paso), e = x * x * (3 - 2 * x); p.ex = p.dx * (1 - e); p.ez = p.dz * (1 - e); p.eg = p.dg * (1 - e); alza = Math.sin(Math.PI * x) * tope(Math.hypot(p.dx, p.dz) * .28 + Math.abs(p.dg) * .04, .02, .10); if (x >= 1) { p.paso = -1; p.clavado = false; }
      } else if (apoyo[k] && (p.clavado || aire < .05)) {
        if (!p.clavado) { p.clavado = true; p.x = ax + p.ex; p.z = az + p.ez; p.giro = G + p.eg; } p.ex = p.x - ax; p.ez = p.z - az; p.eg = giroCorto(p.giro - G); const lejos = Math.hypot(p.ex, p.ez) / escala;
        if (andando ? lejos > .26 : (lejos > .17 || Math.abs(p.eg) > .62) && (otro.paso < 0 || lejos > .5)) { if (andando) p.clavado = false; else { p.paso = 0; p.dx = p.ex; p.dz = p.ez; p.dg = p.eg; } }
        else if (!andando && lejos > .02 && lejos < .17) { const f = Math.exp(-1.2 * dt); p.x = ax + p.ex * f; p.z = az + p.ez * f; }
      } else { p.clavado = false; const f = Math.exp(-dt / .075); p.ex *= f; p.ez *= f; p.eg *= f; }
      // Al frenar el ajuste puede volver a fijar el pie sin levantarlo.
      if (this.alPisar) {
        if (!andando) this.enVuelo[k] = false;
        else if (!p.clavado && aire > .06) this.enVuelo[k] = true;
        else if (p.clavado && this.enVuelo[k]) {
          this.enVuelo[k] = false;
          this.alPisar(k, p.x, p.z);
        }
      }
      // lo que queda fijo es la bola del pie: el talón se levanta girando sobre ella
      const m = metas[k].subVectors(t, b).applyAxisAngle(ARRIBA, p.eg).add(b); m.x += (c * p.ex - s * p.ez) / escala; m.y += alza; m.z += (s * p.ex + c * p.ez) / escala; if (Math.abs(p.eg) > .001) { q1.setFromAxisAngle(ARRIBA, p.eg); pieQ[k].premultiply(q1); bolaQ[k].premultiply(q1); }
      m.y += Math.max(0, -this.suela(k, m, pieQ[k], bolaQ[k])); p.wx = ax + p.ex; p.wz = az + p.ez;
    });
    this.cambia = false;
    // la cadera baja lo justo para que ninguna pierna se estire del todo
    let falta = 0; const L = this.largo * .985; PATAS.forEach((p, k) => { if (corriendo && !this.pies[k].clavado) return; /* la pierna que vuela no tira de la cadera: eso daba saltitos */ const h = this.wp[i['thigh_' + p]], d = Math.hypot(h.x - metas[k].x, h.z - metas[k].z); falta = Math.max(falta, h.y - (metas[k].y + Math.sqrt(Math.max(.05, L * L - d * d)))); }); falta = Math.min(corriendo ? .012 : .32, falta); this.baja += (falta - this.baja) * (1 - Math.exp(-(falta > this.baja ? 26 : 9) * dt)); if (this.baja > .001) { this.mueve(i.pelvis, 0, -this.baja, 0); this.fk(); }
    PATAS.forEach((p, k) => {
      const a = i['thigh_' + p], b = i['calf_' + p], e = i['foot_' + p], bo = i['ball_' + p], A = this.wp[a], B = this.wp[b], C = this.wp[e], l1 = A.distanceTo(B), l2 = B.distanceTo(C), u = v1.subVectors(metas[k], A), d = tope(u.length(), Math.abs(l1 - l2) + .03, (l1 + l2) * .998); u.normalize();
      const g = q1.setFromUnitVectors(v2.subVectors(C, A).normalize(), u), rod = v3.subVectors(B, A).applyQuaternion(g); rod.addScaledVector(v5.set(0, 0, 1).applyQuaternion(q2.copy(this.m.reposo[a]).invert()).applyQuaternion(this.wq[a]).applyQuaternion(g), .06); rod.addScaledVector(u, -rod.dot(u)); /* con la pierna casi recta manda el frente del muslo */ rod.normalize(); const x = (l1 * l1 - l2 * l2 + d * d) / (2 * d), h = Math.sqrt(Math.max(0, l1 * l1 - x * x)), dir = v4.copy(u).multiplyScalar(x).addScaledVector(rod, h).normalize();
      const g1 = q2.setFromUnitVectors(v5.subVectors(B, A).applyQuaternion(g).normalize(), dir).multiply(g); this.gira(a, g1); const meta = v2.copy(A).addScaledVector(u, d); this.gira(b, q1.setFromUnitVectors(v3.subVectors(this.wp[e], this.wp[b]).normalize(), v4.subVectors(meta, this.wp[b]).normalize()));
      this.q[e].copy(q1.copy(this.wq[b]).invert().multiply(pieQ[k])); this.fk(this.m.ramas[e]); this.q[bo].copy(q1.copy(this.wq[e]).invert().multiply(bolaQ[k])); this.fk(this.m.ramas[bo]);
    });
  }
  /** altura del punto más bajo de un pie, con el tobillo en `t` */
  private suela(k: number, t: THREE.Vector3, pie: THREE.Quaternion, bola: THREE.Quaternion) {
    const { reposo, reposoP, i } = this.m, f = i['foot_' + PATAS[k]], b = i['ball_' + PATAS[k]], P = reposoP[f], giro = q1.copy(reposo[f]).invert().premultiply(pie), talon = v2.set(0, -P.y, -.045).applyQuaternion(giro).y, x = v3.subVectors(reposoP[b], P).applyQuaternion(giro).y; giro.copy(reposo[b]).invert().premultiply(bola); const h = reposoP[b].y;
    return t.y + Math.min(talon, x + v2.set(0, -h, 0).applyQuaternion(giro).y, x + v2.set(0, -h, .06).applyQuaternion(giro).y);
  }
  /** La izquierda respecto a la derecha cuando las dos empuñan la misma espada. Solo cierra la distancia que dejan las capas de arriba: si el gesto ha soltado esa mano, no la llama. */
  dosManos?: THREE.Matrix4; private ase = 0;
  /** Un arma larga: la izquierda resbala por el asta en vez de ir a un sitio fijo. */ asta?: Asta & { d: Asidero; i: Asidero };
  /** Cómo lleva el arma al correr: la animación `Porte`, que solo mueve los brazos, o `Porte_r`, solo el derecho. */ private readonly porte?: { clip: Clip; huesos: boolean[]; peso: number };
  private aferra(R?: THREE.Matrix4) {
    const { i } = this.m, a = i.upperarm_l, b = i.lowerarm_l, e = i.hand_l, meta = v6, giro = q4; if (R) { const m = m1.compose(this.wp[i.hand_r], this.wq[i.hand_r], UNO).multiply(R); meta.setFromMatrixPosition(m); giro.setFromRotationMatrix(m); } else { const s = this.asta!; resbala(s, s.d, s.i, this.wp[i.hand_r], this.wq[i.hand_r], this.wp[e], this.wq[e], this.wp[a], (this.wp[a].distanceTo(this.wp[b]) + this.wp[b].distanceTo(this.wp[e])) * .99, meta, giro); }
    const w = this.ase = 1 - suave(meta.distanceTo(this.wp[e]), .17, .34); if (w < .002) return;
    const A = this.wp[a], B = this.wp[b], C = this.wp[e]; meta.lerpVectors(C, meta, w); giro.copy(q3.copy(this.wq[e]).slerp(giro, w)); const l1 = A.distanceTo(B), l2 = B.distanceTo(C), u = v1.subVectors(meta, A), d = tope(u.length(), Math.abs(l1 - l2) + .03, (l1 + l2) * .999); u.normalize();
    const g = q1.setFromUnitVectors(v2.subVectors(C, A).normalize(), u), codo = v3.subVectors(B, A).applyQuaternion(g); codo.addScaledVector(u, -codo.dot(u)).normalize(); const x = (l1 * l1 - l2 * l2 + d * d) / (2 * d), h = Math.sqrt(Math.max(0, l1 * l1 - x * x)), dir = v4.copy(u).multiplyScalar(x).addScaledVector(codo, h).normalize(), llega = v5.copy(A).addScaledVector(u, d);
    const g1 = q2.setFromUnitVectors(v2.subVectors(B, A).applyQuaternion(g).normalize(), dir).multiply(g); this.gira(a, g1); this.gira(b, q1.setFromUnitVectors(v2.subVectors(this.wp[e], this.wp[b]).normalize(), v3.subVectors(llega, this.wp[b]).normalize()));
    this.q[e].copy(q1.copy(this.wq[b]).invert().multiply(giro)); this.fk(this.m.ramas[e]);
  }
  private escribe() {
    if (this.dosManos || this.asta) this.aferra(this.dosManos);
    for (const t of this.m.torsion) { const A = t.raiz ? t.ref : t.de, B = t.raiz ? t.de : t.ref; q1.copy(t.rel).multiply(q2.copy(this.wq[A]).invert()).multiply(this.wq[B]); const a = giroCorto(2 * Math.atan2(q1.x * t.eje.x + q1.y * t.eje.y + q1.z * t.eje.z, q1.w)); v1.copy(t.eje); if (!t.raiz) v1.applyQuaternion(this.m.reposo[B]).applyQuaternion(q2.copy(this.m.reposo[t.de]).invert()); this.q[t.n].setFromAxisAngle(v1, a * (t.raiz ? t.parte - 1 : t.parte)).multiply(t.local); }
    this.huesos.forEach((h, k) => { h.quaternion.copy(this.q[k]); this.vista[k].copy(this.q[k]); }); this.cadVista.copy(this.cad); this.huesos[this.m.i.pelvis].position.copy(this.cad);
  }
}
