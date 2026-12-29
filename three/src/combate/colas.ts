// Coletas, lazos y puntas de bufanda: hilos sujetos a la cabeza o a la espalda que caen, cogen aire y se apartan del cuerpo.
// Es la misma idea que el faldón (falda.ts), con una sola fila de nudos por hilo. `armadura.mjs` marca sus vértices con `_COLA`.
import * as THREE from 'three';
import { EsqueletoDePose } from './pose';

const NUDOS = 9, PASO = 1 / 120, GRAVEDAD = 11, AIRE = 1.9;
type V = THREE.Vector3; const v = () => new THREE.Vector3(), _a = v(), _b = v(), _c = v(), _d = v(), _s = v(), _m = new THREE.Matrix4(), _q = new THREE.Quaternion(), _q2 = new THREE.Quaternion();
interface Hilo { /** centro de cada nudo, en reposo */ reposo: V[]; /** de qué hueso cuelga */ de: string; /** número del primer hueso de sus nudos */ desde: number }
export interface Coletas { hilos: Hilo[]; huesos: number }

/** Mide cada hilo por alturas y reparte sus vértices entre los dos nudos vecinos. Se hace una vez, al cargar, y después de cortar el faldón. `antes`: huesos que ya hay, contando los de la tela. */
export function cortaColas(cuerpo: THREE.Object3D, antes: number): Coletas | undefined {
  const mallas: THREE.SkinnedMesh[] = []; cuerpo.traverse(o => { if (o instanceof THREE.SkinnedMesh && o.geometry.attributes._cola) mallas.push(o); }); if (!mallas.length) return;
  const p = v(), cada = (n: number, f: (p: V, g: THREE.BufferGeometry, k: number) => void) => { for (const m of mallas) { const g = m.geometry, c = g.attributes._cola; for (let k = 0; k < c.count; k++) if (Math.round(c.getX(k)) === n) f(p.fromBufferAttribute(g.attributes.position, k).applyMatrix4(m.bindMatrix), g, k); } };
  let cuantas = 0; for (const m of mallas) { const c = m.geometry.attributes._cola; for (let k = 0; k < c.count; k++) cuantas = Math.max(cuantas, Math.round(c.getX(k))); }
  const hilos: Hilo[] = [], nombres = mallas[0].skeleton.bones.map(b => b.name);
  for (let n = 1; n <= cuantas; n++) {
    let alto = -9, bajo = 9, zAlto = 0; const pesos = new Map<number, number>();
    cada(n, (q, g, k) => { if (q.y > alto) { alto = q.y; zAlto = q.z; } bajo = Math.min(bajo, q.y); const h = g.attributes.skinIndex.getX(k); pesos.set(h, (pesos.get(h) ?? 0) + 1); }); if (alto < bajo) continue;
    const tramo = (alto - bajo) / (NUDOS - 1), suma = Array.from({ length: NUDOS }, v), cuenta = new Float64Array(NUDOS);
    /** lo que queda por delante del punto más alto es el arranque, atado: va con la cabeza */ const atado = (q: V) => q.z > zAlto + .012 && alto - q.y < (alto - bajo) * .3;
    cada(n, q => { if (atado(q)) return; const j = Math.round((alto - q.y) / tramo); suma[j].add(q); cuenta[j]++; });
    const reposo = suma.map((s, j) => cuenta[j] ? s.divideScalar(cuenta[j]) : s); for (let j = 0; j < NUDOS; j++) { if (!cuenta[j]) reposo[j].copy(reposo[j - 1] ?? _a.set(0, alto, zAlto)); reposo[j].y = alto - tramo * j; }
    const desde = antes + hilos.length * NUDOS;
    cada(n, (q, g, k) => { if (atado(q)) { g.attributes.skinIndex.setXYZW(k, desde, desde, 0, 0); g.attributes.skinWeight.setXYZW(k, 1, 0, 0, 0); return; } const y = THREE.MathUtils.clamp((alto - q.y) / tramo, 0, NUDOS - 1.0001), j = Math.floor(y); g.attributes.skinIndex.setXYZW(k, desde + j, desde + j + 1, 0, 0); g.attributes.skinWeight.setXYZW(k, 1 - (y - j), y - j, 0, 0); });
    hilos.push({ reposo, desde, de: nombres[[...pesos].sort((a, b) => b[1] - a[1])[0][0]] });
  }
  for (const m of mallas) m.geometry.deleteAttribute('_cola');
  return { hilos, huesos: antes };
}

interface Vivo { hilo: Hilo; de: THREE.Object3D; inv: THREE.Matrix4; p: V[]; q: V[]; largo: number[]; nudos: THREE.Bone[]; fase: number }
export class Colas {
  readonly esqueleto: THREE.Skeleton; private vivos: Vivo[]; private topes: { a: THREE.Object3D; b: THREE.Object3D; r: number; A: V; B: V }[]; private listo = false; private t = Math.random() * 9; private talla: number;
  constructor(patron: Coletas, base: THREE.Skeleton) {
    const h = (n: string) => base.bones.findIndex(b => b.name === n), nudos: THREE.Bone[] = [], inv: THREE.Matrix4[] = [];
    this.vivos = patron.hilos.map((hilo, k) => { const suyos = hilo.reposo.map(x => { const b = new THREE.Bone(); b.matrixAutoUpdate = b.matrixWorldAutoUpdate = false; nudos.push(b); inv.push(new THREE.Matrix4().makeTranslation(-x.x, -x.y, -x.z)); return b; }); return { hilo, de: base.bones[h(hilo.de)], inv: base.boneInverses[h(hilo.de)], p: hilo.reposo.map(v), q: hilo.reposo.map(v), largo: hilo.reposo.map((x, j) => j ? x.distanceTo(hilo.reposo[j - 1]) : 0), nudos: suyos, fase: k * 2.1 }; });
    this.talla = new THREE.Vector3().setFromMatrixPosition(base.boneInverses[h('pelvis')].clone().invert()).y;
    // el tronco y la cabeza empujan: que no los atraviese al agacharse
    this.topes = ([['spine_01', 'spine_03', .128], ['spine_03', 'neck_01', .125], ['neck_01', 'head', .075], ['pelvis', 'spine_01', .145]] as const).map(([a, b, r]) => ({ a: base.bones[h(a)], b: base.bones[h(b)], r: r * this.talla, A: v(), B: v() }));
    this.esqueleto = new EsqueletoDePose([...base.bones, ...nudos], [...base.boneInverses, ...inv]);
  }
  paso(dt: number, suelo = 0) {
    for (const c of this.topes) { c.a.updateWorldMatrix(true, false); c.b.updateWorldMatrix(true, false); c.A.setFromMatrixPosition(c.a.matrixWorld); c.B.setFromMatrixPosition(c.b.matrixWorld); }
    const h = Math.min(dt, 1 / 20), pasos = h > 1e-5 ? Math.max(1, Math.ceil(h / PASO - .01)) : 0, sub = pasos ? h / pasos : 0;
    for (const w of this.vivos) {
      w.de.updateWorldMatrix(true, false); const marco = _m.multiplyMatrices(w.de.matrixWorld, w.inv), { reposo } = w.hilo; marco.decompose(_a, _q, _s);
      const ancla = _b.copy(reposo[0]).applyMatrix4(marco), salto = _c.subVectors(ancla, w.p[0]);
      if (!this.listo) reposo.forEach((x, j) => { w.p[j].copy(x).applyMatrix4(marco); w.q[j].copy(w.p[j]); }); else if (salto.lengthSq() > .36) for (let j = 0; j < NUDOS; j++) { w.p[j].add(salto); w.q[j].add(salto); }
      const x0 = w.p[0].x, y0 = w.p[0].y, z0 = w.p[0].z;
      for (let s = 1; s <= pasos; s++) {
        this.t += sub / this.vivos.length; const u = s / pasos; w.p[0].set(x0 + (ancla.x - x0) * u, y0 + (ancla.y - y0) * u, z0 + (ancla.z - z0) * u); w.q[0].copy(w.p[0]);
        for (let j = 1; j < NUDOS; j++) {
          const x = w.p[j], q = w.q[j], k = j / (NUDOS - 1); _d.subVectors(x, q); q.copy(x); const frena = Math.exp(-AIRE * sub); x.addScaledVector(_d, frena);
          // recuerda la forma con que se peinó, cada vez menos hacia la punta, y una brisa lo mece
          _c.subVectors(reposo[j], reposo[j - 1]).applyQuaternion(_q).add(w.p[j - 1]).sub(x); const forma = j === 1 ? 150 : 34 * (1 - k) + 5, t = this.t;
          const bx = .55 * Math.sin(t * 1.4 + w.fase + k * 2.4) + .3 * Math.sin(t * 3.3 + w.fase - k * 4), bz = .5 * Math.sin(t * 1.1 + w.fase * 1.7 + k * 2); x.x += (_c.x * forma + bx * k) * sub * sub; x.y += (_c.y * forma - GRAVEDAD) * sub * sub; x.z += (_c.z * forma + bz * k) * sub * sub;
        }
        for (let it = 0; it < 4; it++) {
          for (let j = 1; j < NUDOS; j++) { _d.subVectors(w.p[j], w.p[j - 1]); const l = _d.length() || 1e-6, f = (l - w.largo[j]) / l; if (j === 1) w.p[1].addScaledVector(_d, -f); else { w.p[j].addScaledVector(_d, -f * .6); w.p[j - 1].addScaledVector(_d, f * .4); if (j === 2) { _d.subVectors(w.p[1], w.p[0]); w.p[1].copy(w.p[0]).addScaledVector(_d, w.largo[1] / (_d.length() || 1)); } } }
          for (let j = 1; j < NUDOS; j++) { const x = w.p[j]; for (const c of this.topes) { _d.subVectors(c.B, c.A); const t = THREE.MathUtils.clamp(_c.subVectors(x, c.A).dot(_d) / _d.lengthSq(), 0, 1); _c.copy(c.A).addScaledVector(_d, t); _d.subVectors(x, _c); const l = _d.length(); if (l < c.r && l > 1e-5) x.addScaledVector(_d, (c.r - l) / l); } if (x.y < suelo + .03) x.y = suelo + .03; }
        }
        // ningún hilo se estira: de arriba abajo, cada nudo a su distancia
        for (let j = 1; j < NUDOS; j++) { _d.subVectors(w.p[j], w.p[j - 1]); const l = _d.length(); if (l > w.largo[j] * 1.04) w.p[j].copy(w.p[j - 1]).addScaledVector(_d, w.largo[j] * 1.04 / l); }
      }
      if (!pasos) w.p[0].copy(ancla);
      for (let j = 0; j < NUDOS; j++) { const a = Math.max(0, j - 1), b = Math.min(NUDOS - 1, j + 1); if (!j) _q2.copy(_q); else { _c.subVectors(reposo[b], reposo[a]).applyQuaternion(_q).normalize(); _d.subVectors(w.p[b], w.p[a]).normalize(); _q2.setFromUnitVectors(_c, _d).multiply(_q); } w.nudos[j].matrixWorld.compose(w.p[j], _q2, _s); }
    }
    this.listo = true;
  }
}
