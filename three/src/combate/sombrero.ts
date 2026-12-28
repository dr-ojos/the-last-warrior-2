// La hoja no atraviesa el sombrero. Se trata como un cono macizo sujeto a la cabeza: si la animación mete la espada en él,
// la muñeca la aparta lo justo y la devuelve poco a poco. No cambia ni las animaciones ni las reglas.
import * as THREE from 'three';

const V = THREE.Vector3, Q = THREE.Quaternion, LARGO = .88, MUESTRAS = 23, HOLGURA = .022, VUELVE = 9;
/** Cono del sombrero en el espacio del hueso de la cabeza. */
export interface Cono { punta: THREE.Vector3; /** de la punta hacia el ala */ eje: THREE.Vector3; alto: number; radio: number }

/** Mide el cono en la malla de mimbre: tres puntos del ala dan su círculo, y el más alejado de ese plano es la punta. */
export function mideSombrero(cuerpo: THREE.Object3D): Cono | undefined {
  let malla: THREE.SkinnedMesh | undefined; cuerpo.traverse(o => { if (o instanceof THREE.SkinnedMesh && (o.material as THREE.Material).name === 'mimbre') malla = o; }); if (!malla) return;
  const p = malla.geometry.attributes.position, pts = Array.from({ length: p.count }, (_, i) => new V().fromBufferAttribute(p, i)), centro = pts.reduce((s, x) => s.add(x), new V()).divideScalar(pts.length);
  const mas = (f: (x: THREE.Vector3) => number) => pts.reduce((a, b) => f(b) > f(a) ? b : a), a = mas(x => x.distanceTo(centro)), b = mas(x => x.distanceTo(a)), recta = new THREE.Line3(a, b), c = mas(x => recta.closestPointToPoint(x, false, new V()).distanceTo(x));
  const ala = new THREE.Triangle(a, b, c), eje = ala.getNormal(new V()), punta = mas(x => Math.abs(x.clone().sub(a).dot(eje))).clone(); if (punta.clone().sub(a).dot(eje) > 0) eje.negate();
  const alto = a.clone().sub(punta).dot(eje), medio = punta.clone().addScaledVector(eje, alto), m = malla.skeleton.boneInverses[malla.skeleton.bones.findIndex(h => h.name === 'head')].clone().multiply(malla.bindMatrix);
  return { punta: punta.applyMatrix4(m), eje: eje.transformDirection(m), alto, radio: medio.distanceTo(a) };
}

export class Ala {
  private c: Cono; private cabeza: THREE.Object3D; private mano: THREE.Object3D; private base: THREE.Matrix4; private espada: THREE.Object3D;
  /** cuánto se aparta la hoja de su sitio, en el espacio del agarre */ private giro = new Q();
  private readonly radial = new V();
  private readonly agarre = new Q();
  private readonly eje = new V();
  private aCono = new THREE.Matrix4(); private m = new THREE.Matrix4(); private o = new V(); private d = new V(); private x = new V(); private n = new V(); private q = new Q();
  constructor(c: Cono, cabeza: THREE.Object3D, mano: THREE.Object3D, espada: THREE.Object3D, base: THREE.Matrix4) { this.c = c; this.cabeza = cabeza; this.mano = mano; this.espada = espada; this.base = base.clone(); }
  /** cambia el agarre del que parte la hoja */ empuna(m: THREE.Matrix4) { this.base.copy(m); }
  /** radianes que se aparta ahora la hoja */ get desvio() { return 2 * Math.acos(Math.min(1, Math.abs(this.giro.w))); }
  /** lo más hondo que llega la hoja dentro del cono; `n` queda apuntando a la salida más corta y devuelve además a qué altura de la hoja ocurre */
  private hondo(): [number, number] {
    const { punta, eje, alto, radio } = this.c, falda = Math.hypot(alto, radio), n = this.radial; let peor = 0, sitio = 0;
    for (let i = 0; i < MUESTRAS; i++) {
      const y = LARGO * (.06 + .94 * i / (MUESTRAS - 1)); this.x.copy(this.o).addScaledVector(this.d, y).sub(punta); const h = this.x.dot(eje); n.copy(this.x).addScaledVector(eje, -h); const r = n.length();
      const lado = (radio * h - alto * r) / falda + HOLGURA, bajo = alto - h + HOLGURA, dentro = Math.min(lado, bajo); if (dentro <= peor) continue;
      peor = dentro; sitio = y; if (bajo < lado) this.n.copy(eje); else this.n.copy(n.divideScalar(r || 1)).multiplyScalar(alto / falda).addScaledVector(eje, -radio / falda);
    }
    return [peor, sitio];
  }
  private coloca() { this.m.multiplyMatrices(this.aCono, this.mano.matrixWorld).multiply(this.base); this.o.setFromMatrixPosition(this.m); this.d.set(0, 1, 0).applyQuaternion(this.giro).transformDirection(this.m); }
  paso(dt: number) {
    this.giro.slerp(this.q.identity(), 1 - Math.exp(-VUELVE * dt)); this.cabeza.updateWorldMatrix(true, false); this.mano.updateWorldMatrix(true, false); this.aCono.copy(this.cabeza.matrixWorld).invert();
    const { agarre, eje } = this;
    for (let k = 0; k < 22; k++) {
      this.coloca(); const [h, y] = this.hondo(); if (h < .0015) break;
      // gira la hoja sobre el puño, del punto más hondo hacia la salida
      eje.crossVectors(this.d, this.n); const s = eje.length(); if (s < .02) eje.set(this.d.z, 0, -this.d.x); eje.normalize(); const a = Math.min(.35, h / (y * Math.max(.3, s)));
      agarre.setFromRotationMatrix(this.m); this.q.setFromAxisAngle(eje.applyQuaternion(agarre.invert()), a); this.giro.premultiply(this.q).normalize();
    }
    this.espada.matrix.copy(this.base).multiply(this.m.makeRotationFromQuaternion(this.giro)); this.espada.matrixWorldNeedsUpdate = true;
  }
  /** centímetros de hoja dentro del sombrero, con o sin apartarla: para las pruebas */
  mide(apartada = true) { const g = this.giro.clone(); if (!apartada) this.giro.identity(); this.cabeza.updateWorldMatrix(true, false); this.mano.updateWorldMatrix(true, false); this.aCono.copy(this.cabeza.matrixWorld).invert(); this.coloca(); const [h] = this.hondo(); this.giro.copy(g); return Math.max(0, h - HOLGURA) * 100; }
}
