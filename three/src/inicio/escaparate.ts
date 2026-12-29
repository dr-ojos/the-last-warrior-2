// El personaje elegido, en 3D, al lado del menú: el mismo cuerpo, tela, arma y movimiento que en el combate.
// Pelea en una partida sin rivales; así los golpes que enseña son los de verdad. El fondo lo pone el CSS.
import * as THREE from 'three';
import { equipa, Taller, type Figura } from '../combate/figura';
import { DT, RelojDeCombate } from '../combate/reloj';
import { Partida, type Orden } from '../combate/reglas';
import type { Presentado } from './datos';

class Solo extends Partida { protected override turno() { /* aquí no viene nadie */ } }
const GESTOS = ['ligero', 'ligero', 'fuerte', 'pie', 'arma', 'puno', 'tecnica'] as const;
interface Actor { p: Solo; f: Figura; alto: number }

export class Escaparate {
  private pintor: THREE.WebGLRenderer; private escena = new THREE.Scene(); private camara = new THREE.PerspectiveCamera(30, 1, .1, 30); private luces = new THREE.Group();
  private actores = new Map<string, Promise<Actor>>(); private actor?: Actor; private pide = ''; private reloj = new RelojDeCombate(); private antes = 0; private cuadro = 0;
  private gesto?: typeof GESTOS[number]; private turno = 0; /** hacia dónde se mira al personaje */ private vuelta = .38; private quiere = .38; private centro = new THREE.Vector3(); private meta = new THREE.Vector3();
  constructor(private lienzo: HTMLCanvasElement) {
    const r = this.pintor = new THREE.WebGLRenderer({ canvas: lienzo, antialias: true, alpha: true, preserveDrawingBuffer: false }); r.setPixelRatio(Math.min(devicePixelRatio, 2)); r.toneMapping = THREE.ACESFilmicToneMapping; r.toneMappingExposure = 1.08; r.shadowMap.enabled = true;
    // de cara, cálida, para que se lea el rostro; a contraluz, el ocaso del fondo
    const luz = (color: string, fuerza: number, x: number, y: number, z: number) => { const l = new THREE.DirectionalLight(color, fuerza); l.position.set(x, y, z); this.luces.add(l, l.target); return l; };
    const cara = luz('#ffd9b8', 3.6, -3.2, 4.6, 5); cara.castShadow = true; cara.shadow.mapSize.set(2048, 2048); cara.shadow.bias = -.0003; cara.shadow.normalBias = .02; Object.assign(cara.shadow.camera, { left: -2.4, right: 2.4, top: 2.6, bottom: -2.2, near: .5, far: 14 });
    luz('#ff9a62', 2.6, 3, 2.4, -5); luz('#7f9bff', .9, 5, 2, 2); this.luces.add(new THREE.HemisphereLight('#aab4ff', '#6a4a58', 1.25));
    const suelo = new THREE.Mesh(new THREE.CircleGeometry(4, 48).rotateX(-Math.PI / 2), new THREE.ShadowMaterial({ opacity: .55 })); suelo.receiveShadow = true;
    const pie = new THREE.Mesh(new THREE.CircleGeometry(.95, 40).rotateX(-Math.PI / 2), new THREE.ShaderMaterial({ transparent: true, depthWrite: false, vertexShader: 'varying vec2 v; void main(){ v = uv - .5; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }', fragmentShader: 'varying vec2 v; void main(){ gl_FragColor = vec4(.02, .015, .05, .72 * (1. - smoothstep(.08, .5, length(v)))); }' })); pie.position.y = .004;
    this.luces.add(suelo, pie); this.escena.add(this.luces);
    addEventListener('resize', this.mide); this.mide();
    let x = 0, y = 0, tira = false;
    lienzo.addEventListener('pointerdown', e => { x = e.clientX; y = e.clientY; tira = true; lienzo.setPointerCapture(e.pointerId); });
    lienzo.addEventListener('pointermove', e => { if (!tira) return; this.quiere -= e.movementX * .009; });
    lienzo.addEventListener('pointerup', e => { tira = false; if (Math.hypot(e.clientX - x, e.clientY - y) < 6) this.golpea(); });
    lienzo.addEventListener('pointercancel', () => { tira = false; });
    this.cuadro = requestAnimationFrame(this.dibuja);
  }
  private mide = () => {
    const w = innerWidth, h = innerHeight, estrecho = w <= 900; this.pintor.setSize(w, h, false); this.camara.aspect = w / h;
    // en pantalla ancha, a la derecha del menú; en una estrecha, arriba
    if (estrecho) this.camara.setViewOffset(w, h, 0, h * .245, w, h); else this.camara.setViewOffset(w, h, -.215 * w, 0, w, h);
    this.camara.updateProjectionMatrix();
  };
  /** Prepara un personaje. Se guarda, para que volver a él sea inmediato. */
  private trae(q: Presentado) {
    const n = `${q.clave}/${q.heroe}`; let a = this.actores.get(n);
    if (!a) {
      a = (async () => { if (q.vestido) equipa(q.vestido); const t = await Taller.escaparate(q.heroe), p = new Solo(1); p.encarna(q.heroe); Object.assign(p.yo, { x: 0, z: 0, giro: 0 }); const f = t.crea(q.heroe); f.sigue(p.yo, 0, false); f.raiz.updateMatrixWorld(true); return { p, f, alto: f.cabeza.getWorldPosition(new THREE.Vector3()).y }; })();
      a.catch(() => this.actores.delete(n)); this.actores.set(n, a);
    }
    return a;
  }
  async pon(q: Presentado) {
    const n = this.pide = `${q.clave}/${q.heroe}`, a = await this.trae(q); if (this.pide !== n) return;      // se eligió otro mientras cargaba
    if (this.actor) this.escena.remove(this.actor.f.raiz); const nuevo = this.actor !== a; this.actor = a; Object.assign(a.p.yo, { x: 0, z: 0, giro: 0 }); this.centro.set(0, 0, 0); this.escena.add(a.f.raiz); if (nuevo) { this.turno = 0; this.gesto = undefined; }
  }
  gira(paso: number) { this.quiere += paso; }
  /** Enseña un golpe; cada vez, el siguiente. */
  golpea() { if (this.actor?.p.yo.estado !== 'ataque') this.gesto = GESTOS[this.turno++ % GESTOS.length]; }
  private dibuja = (t: number) => {
    this.cuadro = requestAnimationFrame(this.dibuja); const dt = Math.min(.05, Math.max(0, (t - this.antes) / 1000)); this.antes = t; if (document.hidden) return;
    this.vuelta += (this.quiere - this.vuelta) * (1 - Math.exp(-9 * dt)); const a = this.actor;
    if (a) {
      const yo = a.p.yo, o: Orden = { mx: 0, mz: 0, correr: false, guardia: false }; if (this.gesto) { o[this.gesto] = true; this.gesto = undefined; }
      for (let i = this.reloj.pasos(dt); i > 0; i--) { a.p.paso(DT, o); o.ligero = o.fuerte = o.pie = o.arma = o.puno = o.tecnica = false; } a.p.recoge(); a.p.aguante = 100;
      if (yo.estado !== 'ataque') { const k = Math.exp(-2.5 * dt); yo.x *= k; yo.z *= k; if (Math.hypot(yo.x, yo.z) < .02) yo.x = yo.z = 0; yo.giro *= k; }      // vuelve a su sitio
      a.f.sigue(yo, dt, false); this.centro.lerp(this.meta.set(yo.x, 0, yo.z), 1 - Math.exp(-5 * dt));
    }
    this.encuadra(this.centro, innerWidth <= 900 ? 8.4 : 5.05, .84, 1.25, this.vuelta); this.pintor.render(this.escena, this.camara);
  };
  private encuadra(c: THREE.Vector3, d: number, mira: number, ojo: number, vuelta: number) { this.luces.position.copy(c); this.luces.rotation.y = vuelta; this.camara.position.set(c.x + Math.sin(vuelta) * d, ojo, c.z + Math.cos(vuelta) * d); this.camara.lookAt(c.x, mira, c.z); }
  /** Un retrato cuadrado de la cara, sobre los colores del personaje. Lo usa herramientas/retratos.mjs. */
  async retrata(q: Presentado, lado = 320) {
    cancelAnimationFrame(this.cuadro); await this.pon(q); const a = this.actor!, yo = a.p.yo; for (let i = 0; i < 90; i++) { yo.tClip += 1 / 60; a.f.sigue(yo, 1 / 60, false); } a.f.raiz.updateMatrixWorld(true);
    const c = a.f.cabeza.getWorldPosition(new THREE.Vector3()), k = this.camara, s = document.createElement('canvas'), x = s.getContext('2d')!; s.width = s.height = lado;
    k.clearViewOffset(); k.aspect = 1; k.fov = 20; k.updateProjectionMatrix(); this.pintor.setPixelRatio(1); this.pintor.setSize(lado * 2, lado * 2, false); this.luces.position.set(c.x, 0, c.z); this.luces.rotation.y = .3; k.position.set(c.x + .62, c.y + .10, c.z + 1.62); k.lookAt(c.x, c.y + .065, c.z); this.pintor.render(this.escena, k);
    const [tinta, cuerpo, luz] = q.tono, g = x.createRadialGradient(lado * .62, lado * .3, 0, lado * .5, lado * .5, lado * .8); g.addColorStop(0, luz); g.addColorStop(.28, cuerpo); g.addColorStop(1, tinta); x.fillStyle = tinta; x.fillRect(0, 0, lado, lado); x.globalAlpha = .85; x.fillStyle = g; x.fillRect(0, 0, lado, lado); x.globalAlpha = .35; x.fillStyle = tinta;
    for (let i = 0; i < 9; i++) { const u = (i * .137 + .05) * lado; x.beginPath(); x.moveTo(u, 0); x.lineTo(u + 5 + i % 3 * 5, 0); x.lineTo(u - lado * .42, lado); x.lineTo(u - lado * .42 - 3, lado); x.fill(); }      // rayado de manga
    x.globalAlpha = 1; x.imageSmoothingQuality = 'high'; x.drawImage(this.pintor.domElement, 0, 0, lado, lado); return s.toDataURL('image/jpeg', .9);
  }
  /** Deja libre la gráfica antes de cargar el juego. */
  cierra() { cancelAnimationFrame(this.cuadro); removeEventListener('resize', this.mide); for (const a of this.actores.values()) void a.then(({ f }) => f.suelta(), () => {}); this.pintor.dispose(); this.pintor.forceContextLoss(); this.lienzo.remove(); }
}
