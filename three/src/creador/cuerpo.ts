// El maniquí ajustable: mezcla las formas del cuerpo, coloca las articulaciones y lleva las piezas de armadura al cuerpo nuevo.
// Todo se calcula sobre la postura de reposo, así que las animaciones sirven igual para cualquier cuerpo.
import * as THREE from 'three';
import type { GLTF } from 'three/addons/loaders/GLTFLoader.js';
import { MeshBVH, type HitPointInfo } from 'three-mesh-bvh';
import { DEFECTO, mezcla } from './mezcla.ts';
import { BASE, type Cuerpo } from './ficha.ts';

type V3 = THREE.Vector3; const V = THREE.Vector3, Q = THREE.Quaternion, M4 = THREE.Matrix4;
const FIN: Record<string, string> = { upperarm: 'lowerarm', thigh: 'calf', lowerarm: 'hand', calf: 'foot' };

/** Junta los vértices que están en el mismo sitio: las costuras de color o de textura los repiten. */
export function costuras(p: ArrayLike<number>) {
  const n = p.length / 3, de = new Uint32Array(n), sitio = new Map<string, number>(); let m = 0;
  for (let i = 0; i < n; i++) { const k = `${Math.round(p[i * 3] * 2e4)},${Math.round(p[i * 3 + 1] * 2e4)},${Math.round(p[i * 3 + 2] * 2e4)}`; let c = sitio.get(k); if (c === undefined) sitio.set(k, c = m++); de[i] = c; }
  return { de, cuantos: m };
}

interface Trozo { piel: boolean; base: Float32Array; indices: Uint32Array; juntas: THREE.BufferAttribute; pesos: THREE.BufferAttribute; desde: number }
/** Lo que comparten todos los maniquíes: la malla de base, sus formas y sus animaciones. */
export class Molde {
  readonly trozos: Trozo[] = []; readonly formas = new Map<string, Float32Array>(); readonly huesos: Record<string, Record<string, V3>> = {}; readonly clips: THREE.AnimationClip[];
  readonly base: Float32Array; readonly indices: Uint32Array; readonly costura: ReturnType<typeof costuras>; readonly bvh: MeshBVH; readonly nombres: string[]; readonly padre: number[]; readonly reposoP: V3[] = []; readonly reposoQ: THREE.Quaternion[] = []; readonly escena: THREE.Group;
  /** hueso que manda en cada vértice */ readonly manda: Uint16Array; readonly normales: Float32Array;
  constructor(g: GLTF) {
    this.escena = g.scene; this.clips = g.animations; const mallas: THREE.SkinnedMesh[] = []; let datos = ''; g.scene.updateMatrixWorld(true);
    g.scene.traverse(o => { if (o instanceof THREE.SkinnedMesh) mallas.push(o); if (typeof o.userData.maniqui === 'string') datos = o.userData.maniqui; });
    const total = mallas.reduce((s, m) => s + m.geometry.attributes.position.count, 0), base = this.base = new Float32Array(total * 3), idx: number[] = []; this.manda = new Uint16Array(total); let v0 = 0;
    const nombres = Object.keys(mallas[0].morphTargetDictionary!); for (const n of nombres) this.formas.set(n, new Float32Array(total * 3));
    for (const m of mallas) {
      const G = m.geometry, p = G.attributes.position as THREE.BufferAttribute, n = p.count, ind = Uint32Array.from(G.index!.array), j = G.attributes.skinIndex as THREE.BufferAttribute, w = G.attributes.skinWeight as THREE.BufferAttribute;
      for (let i = 0; i < n; i++) { base.set([p.getX(i), p.getY(i), p.getZ(i)], (v0 + i) * 3); let mejor = 0; for (let k = 1; k < 4; k++) if (w.getComponent(i, k) > w.getComponent(i, mejor)) mejor = k; this.manda[v0 + i] = j.getComponent(i, mejor); }
      for (const f of nombres) { const a = G.morphAttributes.position![m.morphTargetDictionary![f]], sale = this.formas.get(f)!; for (let i = 0; i < n; i++) sale.set([a.getX(i), a.getY(i), a.getZ(i)], (v0 + i) * 3); }
      this.trozos.push({ piel: (m.material as THREE.Material).name.startsWith('piel'), base: base.slice(v0 * 3, (v0 + n) * 3), indices: ind, juntas: j, pesos: w, desde: v0 }); for (const i of ind) idx.push(i + v0); v0 += n;
    }
    this.indices = Uint32Array.from(idx); this.costura = costuras(base); this.normales = this.normal(base);
    const e = mallas[0].skeleton, r = new V(); this.nombres = e.bones.map(b => b.name); this.padre = e.bones.map(b => this.nombres.indexOf(b.parent?.name ?? ''));
    e.boneInverses.forEach(m => { const p = new V(), q = new Q(); m.clone().invert().decompose(p, q, r); this.reposoP.push(p); this.reposoQ.push(q); });
    for (const [f, h] of Object.entries((JSON.parse(datos) as { huesos: Record<string, Record<string, number[]>> }).huesos)) this.huesos[f] = Object.fromEntries(Object.entries(h).map(([n, x]) => [n, new V(x[0], x[2], -x[1])]));      // Blender tiene Z arriba
    const G = new THREE.BufferGeometry(); G.setAttribute('position', new THREE.BufferAttribute(base, 3)); G.setIndex(new THREE.BufferAttribute(this.indices.slice(), 1)); this.bvh = new MeshBVH(G, { indirect: true });
  }
  /** Normales suaves, sin marcar las costuras. */
  normal(p: Float32Array) {
    const { de, cuantos } = this.costura, s = new Float32Array(cuantos * 3), I = this.indices, n = new Float32Array(p.length);
    for (let t = 0; t < I.length; t += 3) {
      const a = I[t] * 3, b = I[t + 1] * 3, c = I[t + 2] * 3, ux = p[b] - p[a], uy = p[b + 1] - p[a + 1], uz = p[b + 2] - p[a + 2], vx = p[c] - p[a], vy = p[c + 1] - p[a + 1], vz = p[c + 2] - p[a + 2], x = uy * vz - uz * vy, y = uz * vx - ux * vz, z = ux * vy - uy * vx;
      for (let k = 0; k < 3; k++) { const j = de[I[t + k]] * 3; s[j] += x; s[j + 1] += y; s[j + 2] += z; }
    }
    for (let i = 0; i < de.length; i++) { const j = de[i] * 3, l = Math.hypot(s[j], s[j + 1], s[j + 2]) || 1; n[i * 3] = s[j] / l; n[i * 3 + 1] = s[j + 1] / l; n[i * 3 + 2] = s[j + 2] / l; }
    return n;
  }
  /** cuánto se mueve cada vértice, y cada articulación, respecto al guerrero */
  mueve(q: Cuerpo) {
    const w = mezcla(q), w0 = mezcla(DEFECTO), d = new Float32Array(this.base.length), h = this.nombres.map(() => new V());
    for (const n of new Set([...Object.keys(w), ...Object.keys(w0)])) {
      const k = (w[n] ?? 0) - (w0[n] ?? 0), f = this.formas.get(n); if (!k || !f) continue; for (let i = 0; i < d.length; i++) d[i] += f[i] * k;
      const H = this.huesos[n]; this.nombres.forEach((b, i) => { if (H[b]) h[i].addScaledVector(H[b], k); });
    }
    this.nombres.forEach((b, i) => {      // los huesos de torsión van a la misma parte del miembro que antes
      const m = /^(\w+)_twist_\d+_([lr])$/.exec(b); if (!m) return; const a = this.nombres.indexOf(`${m[1]}_${m[2]}`), c = this.nombres.indexOf(`${FIN[m[1]]}_${m[2]}`), t = this.reposoP[i].distanceTo(this.reposoP[a]) / this.reposoP[c].distanceTo(this.reposoP[a]); h[i].copy(h[a]).lerp(h[c], t);
    });
    return { d, h };
  }
}

/** Una pieza de armadura preparada para seguir al cuerpo. */
export interface Ajuste { base: Float32Array; tri: Uint32Array; bar: Float32Array; de: Uint32Array; cuantos: number; vecinos: Uint32Array; hasta: Uint32Array; /** el casco, la máscara y las armas no se deforman */ rigida?: 'cabeza' | 'casco' | 'suelta'; centro: V3; /** de qué x a qué x llega el casco entero, que aquí viene partido por materiales */ lados?: [number, number] }
export function ajusta(molde: Molde, base: Float32Array, indices: ArrayLike<number>, rigida?: Ajuste['rigida']): Ajuste {
  const { de, cuantos } = costuras(base), c = new Float32Array(cuantos * 3), tri = new Uint32Array(cuantos * 3), bar = new Float32Array(cuantos * 3), p = new V(), hit = {} as HitPointInfo, a = new V(), b = new V(), d = new V(), r = new V(), I = molde.indices, centro = new V();
  for (let i = 0; i < de.length; i++) c.set([base[i * 3], base[i * 3 + 1], base[i * 3 + 2]], de[i] * 3);
  for (let i = 0; i < cuantos; i++) {
    p.fromArray(c, i * 3); centro.addScaledVector(p, 1 / cuantos); if (rigida === 'cabeza' || rigida === 'casco') continue;
    const x = molde.bvh.closestPointToPoint(p, hit)!, t = x.faceIndex * 3; tri.set([I[t], I[t + 1], I[t + 2]], i * 3); a.fromArray(molde.base, I[t] * 3); b.fromArray(molde.base, I[t + 1] * 3); d.fromArray(molde.base, I[t + 2] * 3);
    (THREE.Triangle.getBarycoord(x.point, a, b, d, r) ?? r.set(1, 0, 0)).toArray(bar, i * 3);
  }
  const junto = Array.from({ length: cuantos }, () => new Set<number>()); for (let t = 0; t < indices.length; t += 3) for (let k = 0; k < 3; k++) { const x = de[indices[t + k]], y = de[indices[t + (k + 1) % 3]]; if (x !== y) { junto[x].add(y); junto[y].add(x); } }
  const hasta = new Uint32Array(cuantos + 1), lista: number[] = []; junto.forEach((s, i) => { lista.push(...s); hasta[i + 1] = lista.length; });
  return { base, tri, bar, de, cuantos, vecinos: Uint32Array.from(lista), hasta, rigida, centro };
}

/** De la cabeza de base a la nueva, ensanchando por ejes: así un casco crece sin torcerse. */
function cabeza(m: Molde, d: Float32Array) {
  const i = m.nombres.indexOf('head'), eje = (k: number) => { let n = 0, x = 0, y = 0, xx = 0, xy = 0; for (let v = 0; v < m.manda.length; v++) if (m.manda[v] === i) { const a = m.base[v * 3 + k], b = a + d[v * 3 + k]; n++; x += a; y += b; xx += a * a; xy += a * b; } const s = (n * xy - x * y) / (n * xx - x * x); return [s, (y - s * x) / n]; };
  return [0, 1, 2].map(eje);
}
/** Un cuerpo menudo tiene la cabeza casi igual y los hombros mucho más estrechos: lo que sobresale del cráneo sigue a los hombros. La misma cuenta está en creador.py. */
function ciñe(m: Molde, a: Ajuste, d: Float32Array, sale: Float32Array, talla: number) {
  const cab = m.nombres.indexOf('head'), pecho = ['spine_03', 'spine_04', 'spine_05'].map(n => m.nombres.indexOf(n)), min = [9, 9, 9], max = [-9, -9, -9], p0 = [9, -9], p1 = [9, -9];
  for (let v = 0; v < m.manda.length; v++) if (m.manda[v] === cab) for (let k = 0; k < 3; k++) { const x = m.base[v * 3 + k] + d[v * 3 + k]; min[k] = Math.min(min[k], x); max[k] = Math.max(max[k], x); } else if (pecho.includes(m.manda[v])) { const x = m.base[v * 3], y = x + d[v * 3]; p0[0] = Math.min(p0[0], x); p0[1] = Math.max(p0[1], x); p1[0] = Math.min(p1[0], y); p1[1] = Math.max(p1[1], y); }
  const [i0, i1] = a.lados!, c = min.map((x, k) => (x + max[k]) / 2), r = min.map((x, k) => (max[k] - x) / 2 + .012), techo = max[1] + .012, W = i1 - i0, W1 = W * cabeza(m, d)[0][0];
  const f = W1 > 2 * r[0] ? Math.max(.35, Math.min(1, (W * (p1[1] - p1[0]) / (p0[1] - p0[0]) * talla - 2 * r[0]) / Math.max(W1 - 2 * r[0], 1e-3))) : 1; if (f === 1) return;
  for (let i = 0; i < sale.length; i += 3) {
    const x = (sale[i] - c[0]) / r[0], z = (sale[i + 2] - c[2]) / r[2], q = Math.hypot(x, z); if (q > 1) { const s = (1 + (q - 1) * f) / q; sale[i] = c[0] + x * r[0] * s; sale[i + 2] = c[2] + z * r[2] * s; }
    if (sale[i + 1] > techo) sale[i + 1] = techo + (sale[i + 1] - techo) * f;
  }
}
/** Lleva una pieza al cuerpo que resulta de `d`. */
export function viste(m: Molde, a: Ajuste, d: Float32Array, sale: Float32Array, casco = 1) {
  if (a.rigida === 'cabeza' || a.rigida === 'casco') { const e = cabeza(m, d); for (let i = 0; i < sale.length; i++) sale[i] = a.base[i] * e[i % 3][0] + e[i % 3][1]; if (a.rigida === 'casco') ciñe(m, a, d, sale, casco); return; }
  let x = new Float32Array(a.cuantos * 3);
  for (let i = 0; i < a.cuantos * 3; i += 3) for (let k = 0; k < 3; k++) { const v = a.tri[i + k] * 3, w = a.bar[i + k]; x[i] += d[v] * w; x[i + 1] += d[v + 1] * w; x[i + 2] += d[v + 2] * w; }
  if (a.rigida === 'suelta') { const s = [0, 0, 0]; for (let i = 0; i < x.length; i++) s[i % 3] += x[i] / a.cuantos; for (let i = 0; i < sale.length; i++) sale[i] = a.base[i] + s[i % 3]; return; }
  for (let vez = 0; vez < 14; vez++) {      // se reparte entre vecinos: entre las dos piernas el punto más cercano salta de una a otra
    const y = new Float32Array(x.length);
    for (let i = 0; i < a.cuantos; i++) { const n = a.hasta[i + 1] - a.hasta[i]; let u = 0, v = 0, w = 0; for (let k = a.hasta[i]; k < a.hasta[i + 1]; k++) { const j = a.vecinos[k] * 3; u += x[j]; v += x[j + 1]; w += x[j + 2]; } const q = n ? .5 : 0; y[i * 3] = x[i * 3] * (1 - q) + (n ? u / n * q : 0); y[i * 3 + 1] = x[i * 3 + 1] * (1 - q) + (n ? v / n * q : 0); y[i * 3 + 2] = x[i * 3 + 2] * (1 - q) + (n ? w / n * q : 0); }
    x = y;
  }
  for (let i = 0; i < a.de.length; i++) { const j = a.de[i] * 3; sale[i * 3] = a.base[i * 3] + x[j]; sale[i * 3 + 1] = a.base[i * 3 + 1] + x[j + 1]; sale[i * 3 + 2] = a.base[i * 3 + 2] + x[j + 2]; }
}

/** Proporciones con el brazo colgando recto, en parte de la estatura desde la coronilla (docs/proporciones-humanas.md). */
export interface Medidas { alto: number; codo: number; muneca: number; rodilla: number }
export const LAMINA = { codo: .312, muneca: .468, rodilla: .695 };

/** Un maniquí en escena, con su esqueleto. */
export class Maniqui {
  readonly grupo = new THREE.Group(); readonly esqueleto: THREE.Skeleton; readonly mezclador: THREE.AnimationMixer; readonly hueso: Record<string, THREE.Bone> = {}; readonly molde: Molde; readonly mallas: THREE.SkinnedMesh[] = [];
  readonly piel = new THREE.MeshStandardMaterial({ color: BASE.piel, roughness: .62 }); readonly malla = new THREE.MeshStandardMaterial({ color: BASE.malla, roughness: .82 });
  desvio: Float32Array; medidas!: Medidas; /** largo de pierna frente al del guerrero */ zancada = 1; private p0 = new V(); private p1 = new V(); /** lo que escribió la animación, y lo que se dejó puesto */ private crudo = new V(); private puesto = new V(NaN);
  constructor(molde: Molde) {
    this.molde = molde; const e = molde.escena.clone(true); e.traverse(o => { if (o instanceof THREE.Bone) this.hueso[o.name] = o; }); const quita: THREE.Object3D[] = []; e.traverse(o => { if (o instanceof THREE.Mesh) quita.push(o); }); quita.forEach(o => o.removeFromParent());
    this.esqueleto = new THREE.Skeleton(molde.nombres.map(n => this.hueso[n]), molde.reposoP.map(() => new M4())); this.grupo.add(e); this.mezclador = new THREE.AnimationMixer(e); this.desvio = new Float32Array(molde.base.length);
    for (const t of molde.trozos) {
      const G = new THREE.BufferGeometry(); G.setAttribute('position', new THREE.BufferAttribute(t.base.slice(), 3)); G.setAttribute('normal', new THREE.BufferAttribute(new Float32Array(t.base.length), 3)); G.setAttribute('skinIndex', t.juntas); G.setAttribute('skinWeight', t.pesos); G.setIndex(new THREE.BufferAttribute(t.indices.slice(), 1));
      this.mallas.push(this.cuelga(new THREE.SkinnedMesh(G, t.piel ? this.piel : this.malla)));
    }
    this.pon(DEFECTO);
  }
  cuelga(m: THREE.SkinnedMesh) { m.bind(this.esqueleto, new M4()); m.castShadow = m.receiveShadow = true; m.frustumCulled = false; this.grupo.add(m); return m; }
  /** Cambia el cuerpo entero: malla, articulaciones y medidas. */
  pon(q: Cuerpo) {
    const m = this.molde, { d, h } = m.mueve(q), p = m.base.map((x, i) => x + d[i]), n = m.normal(p); this.desvio = d;
    m.trozos.forEach((t, k) => { const G = this.mallas[k].geometry, a = t.desde * 3, b = a + t.base.length; (G.attributes.position.array as Float32Array).set(p.subarray(a, b)); (G.attributes.normal.array as Float32Array).set(n.subarray(a, b)); G.attributes.position.needsUpdate = G.attributes.normal.needsUpdate = true; });
    const P = m.reposoP.map((x, i) => x.clone().add(h[i])), I = (x: string) => m.nombres.indexOf(x), inv = new Q(), uno = new V(1, 1, 1), pel = I('pelvis'), raiz = m.padre[pel];
    m.nombres.forEach((b, i) => { const a = m.padre[i]; this.esqueleto.boneInverses[i].compose(P[i], m.reposoQ[i], uno).invert(); if (a >= 0 && !(i === pel && this.puesto.x === this.puesto.x)) /* con una animación en marcha, la cadera la lleva `cadera` */ this.hueso[b].position.copy(P[i]).sub(P[a]).applyQuaternion(inv.copy(m.reposoQ[a]).invert()); });
    inv.copy(m.reposoQ[raiz]).invert(); this.p0.copy(m.reposoP[pel]).sub(m.reposoP[raiz]).applyQuaternion(inv); this.p1.copy(P[pel]).sub(P[raiz]).applyQuaternion(inv); this.zancada = P[I('thigh_l')].y / m.reposoP[I('thigh_l')].y;
    let alto = 0; for (let i = 1; i < p.length; i += 3) alto = Math.max(alto, p[i]); const L = (a: string, b: string) => P[I(a)].distanceTo(P[I(b)]), codo = P[I('upperarm_l')].y - L('upperarm_l', 'lowerarm_l'), muneca = codo - L('lowerarm_l', 'hand_l');
    this.medidas = { alto, codo: 1 - codo / alto, muneca: 1 - muneca / alto, rodilla: 1 - P[I('calf_l')].y / alto };
  }
  /** Quita los triángulos del cuerpo que tapa la ropa, para que no asomen al moverse. */
  tapa(cubierto?: Uint8Array) {
    this.molde.trozos.forEach((t, k) => { const I = t.indices, deja: number[] = []; for (let i = 0; i < I.length; i += 3) if (!cubierto || !(cubierto[t.desde + I[i]] && cubierto[t.desde + I[i + 1]] && cubierto[t.desde + I[i + 2]])) deja.push(I[i], I[i + 1], I[i + 2]); const G = this.mallas[k].geometry; G.index!.array.set(deja); G.index!.needsUpdate = true; G.setDrawRange(0, deja.length); });
  }
  /** Después de cada paso del mezclador: la cadera de la animación, a la medida de estas piernas. */
  cadera() { const p = this.hueso.pelvis.position; if (!p.equals(this.puesto)) this.crudo.copy(p); /* el mezclador solo escribe cuando algo cambia */ this.puesto.copy(p.copy(this.crudo).sub(this.p0).multiplyScalar(this.zancada).add(this.p1)); }
}
