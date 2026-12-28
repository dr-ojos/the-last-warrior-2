// Losas que saltan cuando un golpe pesado da en el suelo: cascotes de caliza que se levantan de golpe,
// se quedan clavados un par de segundos y se hunden. Es una sola llamada de dibujo, y ninguna si no hay golpes.
import * as THREE from 'three';
import { actualizaInstancias } from './instancias';

const TOPE = 72, DURA = 2.6, HUNDE = .8;
interface Losa { edad: number; retraso: number; x: number; z: number; rumbo: number; vuelco: number; giro: number; ancho: number; alto: number; largo: number; sube: number }

/** un trozo de losa: prisma de planta irregular, con el canto partido */
function trozo() {
  const planta = [[-.5, -.34], [-.12, -.5], [.44, -.38], [.5, .12], [.16, .5], [-.38, .37]], g = new THREE.BufferGeometry();
  const p: number[] = [], c: number[] = [], n = planta.length, cara = (tono: number, ...v: number[][]) => { for (const q of v) { p.push(...q); c.push(tono * .80, tono * .70, tono * .78); } };
  const arriba = planta.map(([x, z], i) => [x, .5 - (i % 3) * .06, z]), abajo = planta.map(([x, z], i) => [x * (.8 + (i % 2) * .16), -.5, z * .86]);
  for (let i = 0; i < n; i++) {
    const j = (i + 1) % n; cara(.95, [0, .5, 0], arriba[j], arriba[i]);
    cara(.62, arriba[i], arriba[j], abajo[i]); cara(.56, arriba[j], abajo[j], abajo[i]);
  }
  g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(c, 3)); g.computeVertexNormals(); return g;
}

export class Losas {
  readonly malla: THREE.InstancedMesh; private losas: Losa[] = []; private util = new THREE.Object3D(); private eje = new THREE.Vector3(); private vuelta = new THREE.Quaternion();
  constructor(piedra: THREE.Material) {
    this.malla = new THREE.InstancedMesh(trozo(), piedra, TOPE); this.malla.instanceMatrix.setUsage(THREE.DynamicDrawUsage); this.malla.castShadow = this.malla.receiveShadow = true; this.malla.frustumCulled = false; this.malla.count = 0;
  }
  limpia() { this.losas = []; this.malla.count = 0; }
  /** `dir`: hacia dónde iba el tajo. Las losas se abren en abanico delante y se alzan por el borde que mira al golpe. */
  rompe(x: number, z: number, dir: number, fuerza: number) {
    const n = Math.round(6 + fuerza * 10);
    for (let i = 0; i < n; i++) {
      const lado = i % 2 ? 1 : -1, abre = lado * (.35 + Math.random() * 1.25), a = dir + abre, d = (.28 + (i / n) * .85 + Math.random() * .16) * (.65 + fuerza * .4), t = (.22 + Math.random() * .26) * (.7 + fuerza * .3);
      this.losas.push({ edad: 0, retraso: d * .045, x: x + Math.sin(a) * d, z: z + Math.cos(a) * d, rumbo: a, vuelco: .28 + Math.random() * .5, giro: Math.random() * 6.28, ancho: t * (1.1 + Math.random() * .5), alto: .055 + Math.random() * .05, largo: t, sube: (.02 + Math.random() * .07) * (.6 + fuerza * .5) });
    }
    if (this.losas.length > TOPE) this.losas.splice(0, this.losas.length - TOPE);
  }
  avanza(dt: number) {
    if (!this.losas.length) return; const o = this.util; let n = 0;
    this.losas = this.losas.filter(l => (l.edad += dt) < DURA + l.retraso);
    for (const l of this.losas) {
      const t = l.edad - l.retraso; if (t <= 0) continue;
      // salta en unas centésimas, se pasa un poco y asienta; al final se hunde sin prisa
      const salta = 1 - Math.exp(-t * 34) * Math.cos(t * 26), h = Math.max(0, (t - (DURA - HUNDE)) / HUNDE), queda = 1 - h * h * (3 - 2 * h);
      this.eje.set(Math.cos(l.rumbo), 0, -Math.sin(l.rumbo)); o.quaternion.setFromAxisAngle(this.eje, -l.vuelco * salta * (.35 + .65 * queda)); this.vuelta.setFromAxisAngle(o.up, l.giro); o.quaternion.multiply(this.vuelta);
      o.position.set(l.x, l.sube * salta - (1 - queda) * (l.ancho * .55 + l.alto) - (1 - Math.min(1, salta)) * .2, l.z); o.scale.set(l.ancho, l.alto, l.largo); o.updateMatrix(); this.malla.setMatrixAt(n++, o.matrix);
    }
    this.malla.count = n;
    actualizaInstancias(this.malla.instanceMatrix, n);
  }
}
