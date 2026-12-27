// La arena, la luz del atardecer y la cámara que sigue al guerrero.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import coliseoUrl from '../../../salida/web/ocaso.glb?url';
import { cielo, piedra, viste } from './ocaso';
import { giroCorto } from './reglas';

export class Escenario {
  readonly escena = new THREE.Scene(); readonly camara = new THREE.PerspectiveCamera(46, 1, .1, 320); readonly pintor: THREE.WebGLRenderer;
  giro = Math.PI; alto = .105; private lejos = 5.4; private mira = new THREE.Vector3(0, 1.3, 4); private temblor = 0; private empuje = new THREE.Vector3(); private torres: { o: THREE.Mesh; m: THREE.Material }[] = [];
  private calma = matchMedia('(prefers-reduced-motion: reduce)').matches ? .2 : 1;
  constructor() {
    const p = this.pintor = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' }); p.setPixelRatio(Math.min(devicePixelRatio, 2)); p.shadowMap.enabled = true; p.toneMapping = THREE.ACESFilmicToneMapping; p.toneMappingExposure = 1.08; document.body.prepend(p.domElement);
    this.escena.fog = new THREE.Fog('#af7bb4', 15, 76); this.escena.add(new THREE.HemisphereLight('#98aaff', '#b37fb4', 1.38));
    // El encuadre de sombras abarca las tres plantas y no se desplaza con el jugador.
    const sol = new THREE.DirectionalLight('#ffac7d', 4.8);
    sol.position.set(-8, 25, -46);
    sol.target.position.set(0, 5, 0);
    sol.castShadow = true;
    sol.shadow.mapSize.set(4096, 4096);
    sol.shadow.bias = -.00014;
    sol.shadow.normalBias = .028;
    sol.shadow.radius = 2.3;
    Object.assign(sol.shadow.camera, { left: -29, right: 29, top: 27, bottom: -24, near: 1, far: 86 });
    const relleno = new THREE.DirectionalLight('#839fff', .85);
    relleno.position.set(8, 5, 3);
    this.escena.add(sol, sol.target, relleno);
    addEventListener('resize', () => this.mide()); this.mide();
  }
  mide() { this.pintor.setSize(innerWidth, innerHeight); this.camara.aspect = innerWidth / innerHeight; this.camara.fov = innerWidth < innerHeight ? 62 : 54; this.camara.updateProjectionMatrix(); }
  async abre() {
    const [g, panorama, caliza] = await Promise.all([new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).loadAsync(coliseoUrl), cielo(), piedra()]);
    this.torres = viste(g.scene, caliza);
    this.escena.add(g.scene, panorama);
  }
  deshace(si: boolean) { for (const { m } of this.torres) { m.alphaHash = si; m.needsUpdate = true; } }
  sacude(fuerza: number, dir?: number) { this.temblor = Math.min(1, this.temblor + fuerza * this.calma); if (dir !== undefined) this.empuje.set(Math.sin(dir), 0, Math.cos(dir)).multiplyScalar(fuerza * .22 * this.calma); }
  /** `fijo`: rival al que se mantiene en cuadro */
  sigue(x: number, z: number, dt: number, fijo?: { x: number; z: number; alto: number }) {
    if (fijo) { const dx = fijo.x - x, dz = fijo.z - z, d = Math.hypot(dx, dz); if (d > .8) this.giro += giroCorto(Math.atan2(dx, dz) - .16 - this.giro) * (1 - Math.exp(-5 * dt)); this.alto += (.16 - this.alto) * (1 - Math.exp(-2 * dt)); }
    this.alto = Math.max(-.04, Math.min(1.1, this.alto)); const q = fijo ? Math.min(.38, 1.4 / Math.max(1, Math.hypot(fijo.x - x, fijo.z - z))) : 0, k = 1 - Math.exp(-11 * dt);
    this.mira.x += (x + (fijo ? (fijo.x - x) * q : 0) - this.mira.x) * k; this.mira.z += (z + (fijo ? (fijo.z - z) * q : 0) - this.mira.z) * k; this.mira.y += ((fijo ? 1.25 : 1.35) - this.mira.y) * k;
    this.lejos += ((fijo ? 5.0 + Math.min(2, Math.hypot(fijo.x - x, fijo.z - z) * .22) : 5.4) - this.lejos) * (1 - Math.exp(-4 * dt));
    const c = Math.cos(this.alto), v = new THREE.Vector3(Math.sin(this.giro) * c, -Math.sin(this.alto), Math.cos(this.giro) * c); this.camara.position.copy(this.mira).addScaledVector(v, -this.lejos); if (this.camara.position.y < .25) this.camara.position.y = .25;
    this.temblor = Math.max(0, this.temblor - dt * 3.2); this.empuje.multiplyScalar(Math.exp(-12 * dt)); const t = this.temblor ** 2, r = () => (Math.random() - .5) * t * .28; this.camara.position.add(this.empuje); this.camara.lookAt(this.mira); this.camara.position.x += r(); this.camara.position.y += r(); this.camara.rotateZ((Math.random() - .5) * t * .035);
    // las columnas que tapan al guerrero se deshacen
    const a = this.camara.position, bx = x - a.x, bz = z - a.z, l2 = bx * bx + bz * bz || 1;
    for (const { o, m } of this.torres) { const w = Math.max(0, Math.min(1, ((o.position.x - a.x) * bx + (o.position.z - a.z) * bz) / l2)), d = Math.hypot(a.x + bx * w - o.position.x, a.z + bz * w - o.position.z), meta = d < 1.15 ? .12 : 1; m.opacity += (meta - m.opacity) * (1 - Math.exp(-10 * dt)); const h = m.opacity < .98; if (h !== m.alphaHash) { m.alphaHash = h; m.needsUpdate = true; } }
  }
  pinta() { this.pintor.render(this.escena, this.camara); }
}
