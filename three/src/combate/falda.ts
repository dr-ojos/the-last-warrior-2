// El faldón del jugador es tela: una rejilla de partículas sujeta a la cintura que cae, coge aire y se aparta de las piernas.
// Cada partícula lleva un hueso y la malla cuelga de ellos, así que conserva su pintura, sus pliegues y sus láminas. No toca ni las animaciones ni las reglas.
// La idea (hilos sujetos arriba, memoria de la caída y piernas que empujan) viene de las túnicas de SoloWarriors; el código es propio de este proyecto.
import * as THREE from 'three';
import { EsqueletoDePose } from './pose';

const COLS = 20, FILAS = 6, N = COLS * (FILAS + 1), PASO = 1 / 120;
const ALTA = 1.05, GRAVEDAD = 13, FORMA = 26, FORMA_BAJO = 10, AIRE = 1.35, ONDA = 1.5, BRISA = .55, SUELTA = .42;
/** cápsulas de las piernas: de qué hueso a cuál, y radio en cada extremo */
const PIERNAS: [string, string, number, number][] = [['thigh_l', 'calf_l', .105, .140], ['calf_l', 'foot_l', .130, .075], ['thigh_r', 'calf_r', .105, .140], ['calf_r', 'foot_r', .130, .075]];
type V = THREE.Vector3; const v = () => new THREE.Vector3();
const _a = v(), _b = v(), _d = v(), _n = v(), _o = v(), _x = v(), _y = v(), _z = v(), _m = new THREE.Matrix4(), _q = new THREE.Quaternion(), _s = v(), ARRIBA = new THREE.Vector3(0, 1, 0);
const id = (i: number, j: number) => j * COLS + (i + COLS) % COLS;

/** las mismas con una hakama ancha debajo, como la de Xiake */
const ANCHAS: typeof PIERNAS = [['thigh_l', 'calf_l', .125, .182], ['calf_l', 'foot_l', .178, .105], ['thigh_r', 'calf_r', .125, .182], ['calf_r', 'foot_r', .178, .105]];
export interface Patron { reposo: THREE.Vector3[]; huesos: number; /** alto del cuerpo respecto al del guerrero, si es otro */ talla?: number; /** lleva una hakama ancha debajo */ ancha?: boolean }
/** Mide el faldón en las mallas marcadas con `_falda` y reparte sus vértices entre los cuatro nudos más cercanos de la rejilla. Se hace una vez, al cargar. */
export function cortaFalda(cuerpo: THREE.Object3D): Patron | undefined {
  const mallas: THREE.SkinnedMesh[] = []; cuerpo.traverse(o => { if (o instanceof THREE.SkinnedMesh && o.geometry.attributes._falda) mallas.push(o); }); if (!mallas.length) return;
  const huesos = mallas[0].skeleton.bones.length, p = v(), cadera = _a.setFromMatrixPosition(mallas[0].skeleton.boneInverses[mallas[0].skeleton.bones.findIndex(b => b.name === 'pelvis')].clone().invert()).y, talla = Math.abs(cadera - 1) < .01 ? 1 : cadera, CINTURA = ALTA * talla; let bajo = CINTURA, sx = 0, sz = 0, n = 0;
  const cada = (f: (p: THREE.Vector3, g: THREE.BufferGeometry, k: number) => void) => { for (const m of mallas) { const g = m.geometry, si = g.attributes._falda; for (let k = 0; k < si.count; k++) if (si.getX(k) > .5) f(p.fromBufferAttribute(g.attributes.position, k).applyMatrix4(m.bindMatrix), g, k); } };
  cada(q => { bajo = Math.min(bajo, q.y); if (q.y > CINTURA - .08) { sx += q.x; sz += q.z; n++; } }); const cx = sx / n, cz = sz / n, alto = (CINTURA - bajo) / FILAS;
  const giro = (q: THREE.Vector3) => (Math.atan2(q.x - cx, q.z - cz) / (2 * Math.PI) + 1) % 1 * COLS, fila = (q: THREE.Vector3) => THREE.MathUtils.clamp((CINTURA - q.y) / alto, 0, FILAS);
  // radio medio de la tela en cada nudo; donde no llega, sigue el de la fila de encima
  const suma = new Float64Array(N), peso = new Float64Array(N); cada(q => { const k = id(Math.round(giro(q)), Math.round(fila(q))); suma[k] += Math.hypot(q.x - cx, q.z - cz); peso[k]++; });
  let r = Array.from(suma, (s, k) => peso[k] > 3 ? s / peso[k] : NaN);
  for (let i = 0; i < COLS; i++) if (isNaN(r[i])) { let k = 1; while (k < COLS && isNaN(r[id(i + k, 0)]) && isNaN(r[id(i - k, 0)])) k++; const a = r[id(i + k, 0)]; r[i] = isNaN(a) ? r[id(i - k, 0)] : a; }
  for (let k = COLS; k < N; k++) if (isNaN(r[k])) r[k] = r[k - COLS] + .012;
  for (let w = 0; w < 2; w++) r = r.map((x, k) => { const j = Math.floor(k / COLS), i = k % COLS; return x * .5 + (r[id(i - 1, j)] + r[id(i + 1, j)]) * .25; });
  const reposo = r.map((x, k) => { const g = k % COLS / COLS * 2 * Math.PI; return new THREE.Vector3(cx + Math.sin(g) * x, CINTURA - Math.floor(k / COLS) * alto, cz + Math.cos(g) * x); });
  for (const m of mallas) {
    const g = m.geometry, si = g.attributes._falda, I = g.attributes.skinIndex, P = g.attributes.skinWeight, ni = new Uint8Array(si.count * 4), np = new Float32Array(si.count * 4);
    for (let k = 0; k < si.count; k++) for (let c = 0; c < 4; c++) { ni[k * 4 + c] = I.getComponent(k, c); np[k * 4 + c] = P.getComponent(k, c); }
    g.setAttribute('skinIndex', new THREE.BufferAttribute(ni, 4)); g.setAttribute('skinWeight', new THREE.BufferAttribute(np, 4));
  }
  cada((q, g, k) => { const a = giro(q), b = Math.min(fila(q), FILAS - 1e-4), i = Math.floor(a), j = Math.floor(b), x = a - i, y = b - j; g.attributes.skinIndex.setXYZW(k, huesos + id(i, j), huesos + id(i + 1, j), huesos + id(i, j + 1), huesos + id(i + 1, j + 1)); g.attributes.skinWeight.setXYZW(k, (1 - x) * (1 - y), x * (1 - y), (1 - x) * y, x * y); });
  for (const m of mallas) m.geometry.deleteAttribute('_falda');
  return { reposo, huesos, talla };
}

export class Falda {
  /** el del cuerpo, con los nudos de la tela detrás */ readonly esqueleto: THREE.Skeleton;
  private rep: V[]; private p: V[]; private q: V[]; private nudos = Array.from({ length: N }, () => { const b = new THREE.Bone(); b.matrixAutoUpdate = b.matrixWorldAutoUpdate = false; return b; });
  private vert: number[] = []; private hori: number[] = []; private fuera: V[]; private holgura: number[][]; private pelvis: THREE.Object3D; private invPelvis: THREE.Matrix4;
  private piernas: { a: THREE.Object3D; b: THREE.Object3D; ra: number; rb: number; A: V; B: V; A0: V; B0: V; A1: V; B1: V; caja: THREE.Box3 }[];
  private listo = false; private t = 0; private antes = PASO; private marco = new THREE.Matrix4(); private marco0 = new THREE.Matrix4(); private pose = new THREE.Matrix4(); private giro = new THREE.Quaternion(); private recto = new THREE.Quaternion(); private meta = v(); private vel = v();
  constructor(patron: Patron, base: THREE.Skeleton) {
    const T = patron.talla ?? 1, PATAS = (patron.ancha ? ANCHAS : PIERNAS).map(([a, b, ra, rb]) => [a, b, ra * T, rb * T] as const);
    this.rep = patron.reposo; this.p = this.rep.map(v); this.q = this.rep.map(v); const h = (n: string) => base.bones.findIndex(b => b.name === n), lugar = (n: string) => new THREE.Vector3().setFromMatrixPosition(base.boneInverses[h(n)].clone().invert());
    this.pelvis = base.bones[h('pelvis')]; this.invPelvis = base.boneInverses[h('pelvis')]; const cx = this.rep.slice(0, COLS).reduce((s, x) => s + x.x, 0) / COLS, cz = this.rep.slice(0, COLS).reduce((s, x) => s + x.z, 0) / COLS;
    this.fuera = this.rep.map(x => new THREE.Vector3(x.x - cx, 0, x.z - cz).normalize());
    for (let j = 0; j <= FILAS; j++) for (let i = 0; i < COLS; i++) { this.vert.push(j < FILAS ? this.rep[id(i, j)].distanceTo(this.rep[id(i, j + 1)]) : 0); this.hori.push(this.rep[id(i, j)].distanceTo(this.rep[id(i + 1, j)])); }
    this.piernas = PATAS.map(([a, b, ra, rb]) => ({ a: base.bones[h(a)], b: base.bones[h(b)], ra, rb, A: v(), B: v(), A0: v(), B0: v(), A1: v(), B1: v(), caja: new THREE.Box3() }));
    // de pie nada empuja: si la tela ya roza la pierna en reposo, ese roce se le perdona
    this.holgura = PATAS.map(([a, b, ra, rb]) => { const A = lugar(a), B = lugar(b), e = B.clone().sub(A), l = e.lengthSq(); return this.rep.map(x => { const t = THREE.MathUtils.clamp(_a.subVectors(x, A).dot(e) / l, 0, 1); return Math.min(0, x.distanceTo(_b.copy(A).addScaledVector(e, t)) - (ra + (rb - ra) * t)); }); });
    const inv = this.rep.map((_, k) => this.marca(this.rep, k, new THREE.Matrix4()).invert()); this.esqueleto = new EsqueletoDePose([...base.bones, ...this.nudos], [...base.boneInverses, ...inv]);
  }
  /** sitio y orientación de un nudo: a lo ancho de la tela, a lo largo del hilo y hacia fuera */
  private marca(p: V[], k: number, m: THREE.Matrix4) {
    const i = k % COLS, j = (k - i) / COLS; _x.subVectors(p[id(i + 1, j)], p[id(i - 1, j)]); _y.subVectors(p[id(i, Math.max(0, j - 1))], p[id(i, Math.min(FILAS, j + 1))]).normalize();
    _x.addScaledVector(_y, -_x.dot(_y)); if (_x.lengthSq() < 1e-8) _x.set(1, 0, 0); _x.normalize(); _z.crossVectors(_x, _y); return m.makeBasis(_x, _y, _z).setPosition(p[k]);
  }
  /** `rumbo`: hacia dónde mira el cuerpo. `suelo`: altura del piso. */
  paso(dt: number, rumbo: number, suelo = 0) {
    this.pelvis.updateWorldMatrix(true, false); this.marco.multiplyMatrices(this.pelvis.matrixWorld, this.invPelvis);
    for (const c of this.piernas) { c.b.updateWorldMatrix(true, false); c.A1.setFromMatrixPosition(c.a.matrixWorld); c.B1.setFromMatrixPosition(c.b.matrixWorld); }
    const salto = _d.copy(this.rep[0]).applyMatrix4(this.marco).sub(_a.copy(this.rep[0]).applyMatrix4(this.marco0));
    if (!this.listo) { this.listo = true; this.rep.forEach((x, k) => { this.p[k].copy(x).applyMatrix4(this.marco); this.q[k].copy(this.p[k]); }); this.marco0.copy(this.marco); for (const c of this.piernas) { c.A0.copy(c.A1); c.B0.copy(c.B1); } }
    else if (salto.lengthSq() > .36) { const s = salto.clone(); for (let k = 0; k < N; k++) { this.p[k].add(s); this.q[k].add(s); } this.marco0.copy(this.marco); for (const c of this.piernas) { c.A0.copy(c.A1); c.B0.copy(c.B1); } }   // lo han cambiado de sitio: la tela va con él
    const h = Math.min(dt, 1 / 20);
    if (h > 1e-5) {
      const pasos = Math.max(1, Math.ceil(h / PASO - .01)), sub = h / pasos; this.vel.setFromMatrixPosition(this.marco).sub(_a.setFromMatrixPosition(this.marco0)).divideScalar(h).setY(0); this.recto.setFromAxisAngle(ARRIBA, rumbo);
      for (let s = 1; s <= pasos; s++) this.empuja(sub, s / pasos, suelo);
      this.marco0.copy(this.marco); for (const c of this.piernas) { c.A0.copy(c.A1); c.B0.copy(c.B1); }
    }
    for (let k = 0; k < N; k++) { const m = this.nudos[k].matrixWorld; if (k < COLS) m.multiplyMatrices(this.marco, this.marca(this.rep, k, _m)); else this.marca(this.p, k, m); }
  }
  private empuja(sub: number, u: number, suelo: number) {
    const { p, q, rep, pose } = this; this.t += sub; const razon = Math.min(2, sub / this.antes); this.antes = sub;
    for (let e = 0; e < 16; e++) pose.elements[e] = this.marco0.elements[e] + (this.marco.elements[e] - this.marco0.elements[e]) * u;
    pose.decompose(_a, this.giro, _s); const pie = _y.set(0, 1, 0).applyQuaternion(this.giro).y, dePie = THREE.MathUtils.clamp(pie, 0, 1); _q.copy(this.giro).slerp(this.recto, .6 * dePie); this.giro.copy(_q);   // la tela cae a plomo aunque la cadera se incline
    const g = GRAVEDAD * (.2 + .8 * dePie), corre = Math.min(1, this.vel.length() / 6), t = this.t;
    for (const c of this.piernas) {
      c.A.lerpVectors(c.A0, c.A1, u);
      c.B.lerpVectors(c.B0, c.B1, u);
      // Las cinco iteraciones usan la misma cápsula. La holgura solo reduce
      // el radio, así que toda posible colisión queda dentro de esta caja.
      c.caja.set(c.A, c.A).expandByPoint(c.B).expandByScalar(Math.max(c.ra, c.rb) + 1e-6);
    }
    for (let k = 0; k < N; k++) {
      const i = k % COLS, j = (k - i) / COLS, x = p[k]; if (!j) { x.copy(rep[k]).applyMatrix4(pose); q[k].copy(x); continue; }
      const y = j / FILAS; _d.subVectors(x, q[k]).multiplyScalar(razon); q[k].copy(x);
      this.meta.subVectors(rep[k], rep[i]).applyQuaternion(this.giro).add(p[i]); _n.copy(this.fuera[k]).applyQuaternion(this.giro);
      const forma = THREE.MathUtils.lerp(FORMA, FORMA_BAJO, y) * (1 + 1.5 * (1 - dePie)); _o.subVectors(this.meta, x).multiplyScalar(forma).addScaledVector(_d, -AIRE / sub); _o.y -= g * (1 - forma / 60);
      // dos rachas lentas y, al correr, ondas que bajan por la tela
      const ang = i / COLS * Math.PI * 2, brisa = BRISA * y * (Math.sin(t * 1.3 + ang * 2 + y * 2) + .5 * Math.sin(t * 2.9 - ang * 3 + y * 3)), onda = ONDA * corre * y * (Math.sin(t * 12 - y * 6 + ang * 3) * 3 + Math.sin(t * 7.7 - y * 4 - ang * 2) * 2);
      _o.addScaledVector(_n, brisa + onda); x.add(_d).addScaledVector(_o, sub * sub);
      const lejos = _a.subVectors(x, this.meta).length(), tope = SUELTA * y + .02; if (lejos > tope) x.copy(this.meta).addScaledVector(_a, tope / lejos);
      if (dePie > .5) { const techo = p[i].y + .10;   // puede ir sobre un muslo levantado, no volar por encima de la faja
        if (x.y > techo) x.y = techo; }
    }
    for (let v = 0; v < 5; v++) {
      for (let j = 0; j < FILAS; j++) for (let i = 0; i < COLS; i++) { const a = id(i, j), b = id(i, j + 1); this.ata(a, b, this.vert[a], this.vert[a], j ? .5 : 0); }
      for (let j = 1; j <= FILAS; j++) for (let i = 0; i < COLS; i++) { const a = id(i, j); this.ata(a, id(i + 1, j), this.hori[a] * .82, this.hori[a] * 1.16, .5); }
      for (let j = 0; j + 2 <= FILAS; j++) for (let i = 0; i < COLS; i++) { const a = id(i, j), l = this.vert[a] + this.vert[id(i, j + 1)]; this.ata(a, id(i, j + 2), l * .93, l * 1.01, j ? .5 : 0); }
      // la tela no es goma: de arriba abajo, ningún hilo pasa de su largo
      for (let k = COLS; k < N; k++) { const l = this.vert[k - COLS] * 1.05; _a.subVectors(p[k], p[k - COLS]); const d = _a.length(); if (d > l) { const f = 1 - l / d; p[k].addScaledVector(_a, -f); q[k].addScaledVector(_a, -f * .8); } }
      for (let c = 0; c < this.piernas.length; c++) this.aparta(this.piernas[c], this.holgura[c]);
    }
    for (let k = COLS; k < N; k++) if (p[k].y < suelo + .025) { p[k].y = suelo + .025; q[k].lerp(p[k], .5); }
  }
  /** mantiene dos nudos entre dos distancias; `parte`: cuánto de la corrección se lleva el primero */
  private ata(a: number, b: number, min: number, max: number, parte: number) {
    const A = this.p[a], B = this.p[b]; _a.subVectors(B, A); const d = _a.length() || 1e-6, l = d < min ? min : d > max ? max : d; if (l === d) return;
    const k = (d - l) / d; A.addScaledVector(_a, k * parte); B.addScaledVector(_a, -k * (1 - parte));
  }
  /** Saca la tela de una pierna, siempre hacia el lado de fuera: si la pierna sube, queda por encima. */
  private aparta(c: { ra: number; rb: number; A: V; B: V; caja: THREE.Box3 }, perdona: number[]) {
    const e = _b.subVectors(c.B, c.A), l = Math.max(1e-6, e.lengthSq()), largo = Math.sqrt(l);
    for (let k = COLS; k < N; k++) {
      const x = this.p[k];
      if (!c.caja.containsPoint(x)) continue;
      const t = THREE.MathUtils.clamp(_d.subVectors(x, c.A).dot(e) / l, 0, 1), r = c.ra + (c.rb - c.ra) * t + perdona[k]; _d.addScaledVector(e, -t); const d2 = _d.lengthSq(); if (d2 >= r * r) continue;
      _n.copy(this.fuera[k]).applyQuaternion(this.giro).addScaledVector(ARRIBA, .5); _n.addScaledVector(e, -_n.dot(e) / l); const n = _n.length(), d = Math.sqrt(d2);
      if (n > .15 && _d.dot(_n) < 0) { _n.divideScalar(n); const s = _d.dot(_n); x.addScaledVector(_n, Math.min(.05, -s + Math.sqrt(Math.max(0, s * s - d2 + r * r)))); }
      else if (d > 1e-4) x.addScaledVector(_d, (r - d) / d); else x.addScaledVector(_n, r / (n || largo));
      this.q[k].lerp(x, .3);
    }
  }
  /** para las pruebas: cuánto se separa el bajo de su caída y cuánto entra la pierna en la tela, en centímetros */
  mide() { let vuelo = 0, dentro = 0, estira = 0; this.giro.normalize(); for (let k = COLS; k < N; k++) { vuelo = Math.max(vuelo, this.p[k].distanceTo(_a.copy(this.rep[k]).applyMatrix4(this.marco))); estira = Math.max(estira, this.p[k].distanceTo(this.p[k - COLS]) / this.vert[k - COLS] - 1); this.piernas.forEach((c, n) => { _b.subVectors(c.B1, c.A1); const t = THREE.MathUtils.clamp(_d.subVectors(this.p[k], c.A1).dot(_b) / _b.lengthSq(), 0, 1); dentro = Math.max(dentro, c.ra + (c.rb - c.ra) * t + this.holgura[n][k] - _d.addScaledVector(_b, -t).length()); }); } return { vuelo: vuelo * 100, dentro: dentro * 100, estira: estira * 100 }; }
}
