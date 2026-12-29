// El escudo de Rai. No va pegado al antebrazo: en cada fotograma se coloca delante del puño, con la cara y la cabecera hacia donde
// pide el golpe (`cara` y `alza`, en rai-golpes.ts). Así se queda derecho, y ni el brazo ni la armadura lo atraviesan.
import * as THREE from 'three';

const V = THREE.Vector3, Q = THREE.Quaternion, FPS = 60;
/** dónde lo sujeta el brazo, del codo (0) a la muñeca (1) */ const SITIO = .78;
/** cuánto puede asomar el puño hacia el escudo antes de empujarlo, y lo que mide el puño por delante de los nudillos */ const HUECO = .03, NUDILLO = .045;

/** Marco del escudo: +Z la cara, +Y la cabecera. */
export function marcoDeEscudo(cara: THREE.Vector3, alza: THREE.Vector3, sale = new Q()) {
  const z = cara.clone().normalize(), x = new V().crossVectors(alza, z).normalize(); return sale.setFromRotationMatrix(new THREE.Matrix4().makeBasis(x, new V().crossVectors(z, x), z));
}
/** Giro del escudo respecto al pecho en cada fotograma de cada golpe. */
export type Giros = Map<string, Float32Array>;

/** Separa el escudo del traje y lo deja en su propio marco, con el origen en el punto del brazo que lo sujeta. */
export function sueltaEscudo(traje: THREE.Object3D) {
  traje.updateMatrixWorld(true); const piezas: THREE.Mesh[] = [], correas: THREE.Mesh[] = []; let piel: THREE.SkinnedMesh | undefined;
  traje.traverse(o => { if (o instanceof THREE.SkinnedMesh) piel ??= o; else if (o instanceof THREE.Mesh) { if (o.name.startsWith('escudo')) piezas.push(o); else if (o.name.startsWith('correas')) correas.push(o); } });
  if (!piel || !piezas.length) return; const reposo = (n: string) => new V().setFromMatrixPosition(piel!.skeleton.boneInverses[piel!.skeleton.bones.findIndex(b => b.name === n)].clone().invert());
  const codo = reposo('lowerarm_l'), mano = reposo('hand_l'), baja = mano.clone().sub(codo).normalize(), cara = new V(), v = new V(), g = new THREE.Group();
  // La cara queda del lado contrario al brazo; el escudo es simétrico, así que lo que sobra a los lados se anula.
  for (const o of piezas) if (o.name.includes('placa')) { const n = o.geometry.attributes.position; for (let i = 0; i < n.count; i++) cara.add(v.fromBufferAttribute(n, i).applyMatrix4(o.matrixWorld).sub(codo)); }
  cara.addScaledVector(baja, -cara.dot(baja)); const m = new THREE.Matrix4().makeRotationFromQuaternion(marcoDeEscudo(cara, baja.clone().negate())).setPosition(codo.clone().lerp(mano, SITIO)).invert();
  for (const o of piezas) { o.removeFromParent(); const p = new THREE.Mesh(o.geometry, o.material); p.name = o.name; p.matrixAutoUpdate = false; p.matrix.multiplyMatrices(m, o.matrixWorld); g.add(p); }
  // las correas sí van con el antebrazo
  const hueso = piel.skeleton.boneInverses[piel.skeleton.bones.findIndex(b => b.name === 'lowerarm_l')]; for (const o of correas) { const w = o.matrixWorld.clone(); o.removeFromParent(); traje.getObjectByName('lowerarm_l')!.add(o); o.matrixAutoUpdate = false; o.matrix.multiplyMatrices(hueso, w); }
  return g;
}

export class Escudo {
  private giros: Giros; private raiz: THREE.Object3D; private grupo: THREE.Object3D; private h: Record<'pecho' | 'codo' | 'muneca' | 'nudillo', THREE.Object3D>;
  private clip = ''; private serie = -1; private meta = new Q(); private antes = new Q(); private resto = new Q(); private falta = 0;
  private q = new Q(); private w = new Q(); private a = new V(); private b = new V(); private c = new V(); private p = new V(); private z = new V(); private m = new THREE.Matrix4(); private inv = new THREE.Matrix4(); private uno = new V(1, 1, 1);
  constructor(giros: Giros, raiz: THREE.Object3D, cuerpo: THREE.Object3D, grupo: THREE.Object3D) {
    this.giros = giros; this.raiz = raiz; this.grupo = grupo; const h = (n: string) => cuerpo.getObjectByName(n)!; this.h = { pecho: h('spine_03'), codo: h('lowerarm_l'), muneca: h('hand_l'), nudillo: h('middle_01_l') }; grupo.matrixAutoUpdate = false; raiz.add(grupo);
  }
  private lee(clip: string, t: number, sale: THREE.Quaternion) {
    const g = this.giros.get(clip) ?? this.giros.get('Sword_Idle')!, n = g.length / 4 - 1, f = clip === 'Sword_Idle' ? t * FPS % n : this.giros.has(clip) ? Math.max(0, Math.min(n, t * FPS)) : 0, i = Math.min(Math.max(0, n - 1), Math.floor(f)); sale.fromArray(g, i * 4); if (n > 0) sale.slerp(this.w.fromArray(g, (i + 1) * 4), f - i); return sale;
  }
  /** después de mover el cuerpo; `reposa`, segundos de su ciclo de reposo */
  paso(clip: string, serie: number, t: number, dt: number, reposa = 0) {
    if (clip === 'Sword_Idle') t = reposa;
    if (clip !== this.clip || serie !== this.serie) { const primera = !this.clip; this.lee(clip, t, this.meta); this.resto.copy(this.antes).multiply(this.w.copy(this.meta).invert()); if (primera) this.resto.identity(); this.falta = 1; this.clip = clip; this.serie = serie; }
    this.lee(clip, t, this.meta); this.falta = Math.max(0, this.falta - dt / .17); const k = this.falta * this.falta * (3 - 2 * this.falta); this.q.identity().slerp(this.resto, k).multiply(this.meta); this.antes.copy(this.q);
    const { pecho, codo, muneca, nudillo } = this.h; pecho.updateWorldMatrix(true, false); nudillo.updateWorldMatrix(true, false); this.raiz.updateWorldMatrix(true, false); this.inv.copy(this.raiz.matrixWorld).invert();
    const en = (o: THREE.Object3D, v: THREE.Vector3) => v.setFromMatrixPosition(o.matrixWorld).applyMatrix4(this.inv); en(codo, this.a); en(muneca, this.b); en(nudillo, this.c); this.c.add(this.z.subVectors(this.c, this.b).normalize().multiplyScalar(NUDILLO));
    this.m.multiplyMatrices(this.inv, pecho.matrixWorld).decompose(this.p, this.w, this.z); this.q.premultiply(this.w); this.p.copy(this.a).lerp(this.b, SITIO); this.z.set(0, 0, 1).applyQuaternion(this.q);
    const d = Math.max(this.a.sub(this.p).dot(this.z), this.b.sub(this.p).dot(this.z), this.c.sub(this.p).dot(this.z)) - HUECO; if (d > 0) this.p.addScaledVector(this.z, d);
    this.grupo.matrix.compose(this.p, this.q, this.uno); this.grupo.matrixWorldNeedsUpdate = true;
  }
}
