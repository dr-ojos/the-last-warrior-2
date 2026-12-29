// La arena, la luz del atardecer y la cámara que sigue al guerrero.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import coliseoUrl from '../../../salida/web/ocaso.glb?url';
import { Losas } from './losas';
import { cielo, piedra, superficie, viste } from './ocaso';
import { giroCorto, RADIO } from './reglas';

import barrio from './barrio.json';
import { Ambiente } from './ambiente';
import type { EstadoMundo } from './mundo-escena';
import type { Terreno } from './mundo-datos';

export class Escenario {
  readonly ambiente: Ambiente;
  losas!: Losas;
  caliza!: THREE.Texture;
  cota = 0;
  private readonly sol: THREE.DirectionalLight;
  readonly escena = new THREE.Scene(); readonly camara = new THREE.PerspectiveCamera(46, 1, .1, 320); readonly pintor: THREE.WebGLRenderer;
  /** metros que el guerrero está en el aire: la cámara lo acompaña a medias */ sube = 0; giro = Math.PI; alto = .105; private lejos = 5.4; private mira = new THREE.Vector3(0, 1.3, 4); private temblor = 0; private empuje = new THREE.Vector3(); private torres: ReturnType<typeof viste> = [];
  private visual = new THREE.Ray();
  private cruce = new THREE.Vector3();
  private calma = matchMedia('(prefers-reduced-motion: reduce)').matches ? .2 : 1;
  constructor() {
    const p = this.pintor = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' }); p.setPixelRatio(Math.min(devicePixelRatio, 2)); p.shadowMap.enabled = true; p.toneMapping = THREE.ACESFilmicToneMapping; p.toneMappingExposure = 1.08; document.body.prepend(p.domElement);
    // Actualizamos una sola vez antes de las dos cámaras (principal y reflejada).
    this.escena.matrixWorldAutoUpdate = false;
    this.escena.fog = new THREE.Fog('#393752', 20, 85);
    const cieloFrio = new THREE.HemisphereLight('#98aaff', '#60445e', 1.18);
    this.escena.add(cieloFrio);
    // El encuadre de sombras abarca las tres plantas y no se desplaza con el jugador.
    const sol = new THREE.DirectionalLight('#ffac7d', 4.8);
    this.sol = sol;
    sol.target.position.set(0, 5, 0);
    sol.castShadow = true;
    sol.shadow.mapSize.set(4096, 4096);
    sol.shadow.bias = -.00014;
    sol.shadow.normalBias = .028;
    sol.shadow.radius = 2.3;
    Object.assign(sol.shadow.camera, { left: -37, right: 37, top: 30, bottom: -26, near: 1, far: 102 });
    sol.shadow.camera.updateProjectionMatrix();
    sol.shadow.camera.layers.enable(1);
    // PCF solo consulta la profundidad. WebGL conserva el anexo de color
    // mínimo (R8), ahorrando 48 MiB por mapa de 4096 sin tocar el filtrado.
    const lado = Math.min(sol.shadow.mapSize.x, p.capabilities.maxTextureSize);
    const profundidad = new THREE.DepthTexture(lado, lado, THREE.UnsignedIntType);
    profundidad.minFilter = profundidad.magFilter = THREE.LinearFilter;
    profundidad.compareFunction = THREE.LessEqualCompare;
    sol.shadow.map = new THREE.WebGLRenderTarget(lado, lado, {
      format: THREE.RedFormat, depthTexture: profundidad, generateMipmaps: false
    });
    const relleno = new THREE.DirectionalLight('#839fff', .85);
    relleno.position.set(8, 5, 3);
    this.escena.add(sol, sol.target, relleno);
    this.ambiente = new Ambiente(this.escena,sol,cieloFrio,relleno);
    this.ambiente.avanza(0,1);
    addEventListener('resize', () => this.mide()); this.mide();
  }
  private vistaAlta = 0;
  private campo() { return THREE.MathUtils.lerp(innerWidth < innerHeight ? 62 : 54, 32, this.vistaAlta); }
  mide() { this.pintor.setSize(innerWidth, innerHeight); this.camara.aspect = innerWidth / innerHeight; this.camara.fov = this.campo(); this.camara.updateProjectionMatrix(); }
  private noche?: (x:number,z:number)=>void;
  /** lo que se dibuja del mundo abierto, si es ese el modo */ mundo?: EstadoMundo;
  async abre(ciudad=false, terreno?: Terreno) {
    if (terreno?.indice.senda) {
      const { abreDragon } = await import('./dragon-escena');
      this.noche=await abreDragon(this,terreno,terreno.indice.senda.paisaje==='capital'?(await import('./capital-escena')).CAPITAL:undefined);
      return;
    }
    if (terreno) {
      const { abreMundo } = await import('./mundo-escena');
      this.noche=await abreMundo(this,terreno);
      return;
    }
    if (ciudad) {
      const { abreCiudad } = await import('./ciudad');
      this.noche=await abreCiudad(this);
      return;
    }
    const [g, panorama, caliza] = await Promise.all([new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).loadAsync(coliseoUrl), cielo(this.ambiente.u), piedra()]);
    this.caliza = caliza;
    this.torres = viste(g.scene, caliza, this.ambiente.u, this.sol.target.position);
    this.losas = new Losas(superficie(caliza, this.ambiente.u, 0));
    this.escena.add(g.scene, panorama, this.losas.malla);
  }
  // Luz rasante desde la orilla lejana. Recupera el ángulo de la plaza al llegar.
  // Ambiente.avanza restablece la posición solar antes de cada fotograma.
  desplazaSol(x: number, z: number, peso: number) {
    this.sol.target.position.set(x, 5, z);
    this.sol.position.x += x - 24*peso;
    this.sol.position.z += z + 14*peso;
    this.sol.position.y += 5*peso;
    this.sol.intensity *= 1 + .14*peso;
  }
  deshace(si: boolean) { for (const { m } of this.torres) { m.alphaHash = si; m.needsUpdate = true; } }
  sacude(fuerza: number, dir?: number) { this.temblor = Math.min(1, this.temblor + fuerza * this.calma); if (dir !== undefined) this.empuje.set(Math.sin(dir), 0, Math.cos(dir)).multiplyScalar(fuerza * .22 * this.calma); }
  /** `fijo`: rival al que se mantiene en cuadro */
  sigue(x: number, z: number, dt: number, fijo?: { x: number; z: number; alto: number }, alta?: { peso:number; radio:number }) {
    const peso = alta?.peso ?? 0;
    this.noche?.(x,z);
    if (peso !== this.vistaAlta) {
      this.vistaAlta = peso;
      this.camara.fov = this.campo();
      this.camara.updateProjectionMatrix();
    }
    if (fijo) { const dx = fijo.x - x, dz = fijo.z - z, d = Math.hypot(dx, dz); if (d > .8) this.giro += giroCorto(Math.atan2(dx, dz) - .16 - this.giro) * (1 - Math.exp(-5 * dt)); this.alto += (.16 - this.alto) * (1 - Math.exp(-2 * dt)); }
    this.alto = Math.max(-.04, Math.min(1.1, this.alto)); const q = fijo ? Math.min(.38, 1.4 / Math.max(1, Math.hypot(fijo.x - x, fijo.z - z))) : 0, k = 1 - Math.exp(-11 * dt);
    // Dar más aire al tejado del templo sin perder de vista al ronin al acercar la cámara.
    const patio = THREE.MathUtils.smoothstep(z, barrio.suburbio.comerciante.z-10, barrio.suburbio.templo.z-3) * THREE.MathUtils.smoothstep(alta?.radio ?? 0, 19, 33) * (this.mundo && !this.mundo.enViejo(x,z) ? 0 : 1);
    const otea = (this.mundo?.mirada ?? 0)*peso;
    this.mira.x += (x - (this.noche ? (2.35+2.75*patio)*peso : 0) + (fijo ? (fijo.x - x) * q : 0) - this.mira.x) * k; this.mira.z += (z - 1.36 * peso + (fijo ? (fijo.z - z) * q : 0) - this.mira.z) * k; this.mira.y += ((fijo ? 1.25 : 1.35 - .56 * peso) + this.cota + this.sube * .5 - this.mira.y) * k;
    this.lejos += ((fijo ? 5.0 + Math.min(2, Math.hypot(fijo.x - x, fijo.z - z) * .22) : 5.4) - this.lejos) * (1 - Math.exp(-4 * dt));
    const inclinacion = THREE.MathUtils.lerp(this.alto, THREE.MathUtils.lerp(this.noche ? 42 : 53, this.mundo?.horizonte ? 7 : 13, otea) * Math.PI / 180, peso);
    const distancia = THREE.MathUtils.lerp(this.lejos, alta?.radio ?? this.lejos, peso) * (1 + .5*otea);
    // Diagonal de la calle. D continúa siguiendo la calzada, aun en la curva.
    const rumbo = this.giro - (this.noche ? .31*peso : 0) + (this.mundo?.horizonte ?? 0) * otea * otea;
    const c = Math.cos(inclinacion), v = new THREE.Vector3(Math.sin(rumbo) * c, -Math.sin(inclinacion), Math.cos(rumbo) * c);
    this.camara.position.copy(this.mira).addScaledVector(v, -distancia); const minimo = this.mundo ? this.mundo.alto(this.camara.position.x,this.camara.position.z) + .25 + 1.6*peso : .25; if (this.camara.position.y < minimo) this.camara.position.y = minimo;
    this.temblor = Math.max(0, this.temblor - dt * 3.2); this.empuje.multiplyScalar(Math.exp(-12 * dt)); const t = this.temblor ** 2, r = () => (Math.random() - .5) * t * .28; this.camara.position.add(this.empuje); if (this.mundo?.horizonte && otea) { this.mira.y += 9 * otea; this.camara.lookAt(this.mira); this.mira.y -= 9 * otea; } else this.camara.lookAt(this.mira); this.camara.position.x += r(); this.camara.position.y += r(); this.camara.rotateZ((Math.random() - .5) * t * .035);
    // Los tambores caídos pueden cortar la vista a varios metros de su pivote.
    const visual = this.visual;
    visual.origin.copy(this.camara.position);
    visual.direction.set(x, 1.1 + this.cota, z).sub(visual.origin);
    const largo = visual.direction.length();
    visual.direction.normalize();
    for (const { o, m, caja } of this.torres) {
      const tapa = caja.containsPoint(visual.origin) ||
        (visual.intersectBox(caja, this.cruce) && this.cruce.distanceTo(visual.origin) < largo);
      m.opacity += ((tapa ? 0 : 1) - m.opacity) * (1 - Math.exp(-(tapa ? 20 : 8) * dt));
      o.visible = m.opacity > .03;
      const transicion = m.opacity < .98;
      if (transicion !== m.alphaHash) { m.alphaHash = transicion; m.needsUpdate = true; }
    }
  }
  private toma?: { x: number; z: number; dir: number; lado: number; t: number; sale: number };
  /** Plano del remate: baja, se acerca y se ladea. Entra de corte y vuelve sola. Va después de `sigue`. */
  remata(m: { x: number; z: number; dir: number } | undefined, dt: number) {
    const k = this.camara, base = innerWidth < innerHeight ? 62 : 54;
    if (m && (!this.toma || this.toma.sale)) { const cx = Math.cos(m.dir), cz = -Math.sin(m.dir); let lado = (k.position.x - m.x) * cx + (k.position.z - m.z) * cz < 0 ? -1 : 1; if (Math.hypot(m.x + cx * lado * 2.8, m.z + cz * lado * 2.8) > RADIO - .3) lado = -lado; this.toma = { ...m, lado, t: 0, sale: 0 }; }
    const a = this.toma; if (!a) return; if (m) { const s = 1 - Math.exp(-7 * dt); a.x += (m.x - a.x) * s; a.z += (m.z - a.z) * s; } else a.sale += dt / .45; if (a.sale >= 1) { this.toma = undefined; k.fov = base; k.updateProjectionMatrix(); return; }
    a.t += dt; const e = a.sale * a.sale * (3 - 2 * a.sale), s = Math.sin(a.dir), c = Math.cos(a.dir), ancho = Math.max(1, Math.min(1.75, 1.15 / k.aspect)), lejos = (2.95 - .35 * Math.min(1, a.t / 1.3)) * ancho, t = this.temblor ** 2, r = () => (Math.random() - .5) * t * .12, p = k.position.clone(), q = k.quaternion.clone();
    k.position.set(a.x + c * a.lado * lejos - s * .95 + r(), .5 + this.cota + r(), a.z - s * a.lado * lejos - c * .95); k.lookAt(a.x + s * .1, .92 + this.cota, a.z + c * .1); k.rotateZ(a.lado * .13 * this.calma);
    k.position.lerp(p, e); k.quaternion.slerp(q, e); k.fov = base - 13 * (1 - e); k.updateProjectionMatrix();
  }
  pinta() {
    this.ambiente.actualizaMarcas(this.pintor);
    this.escena.updateMatrixWorld();
    this.pintor.render(this.escena, this.camara);
  }
}
