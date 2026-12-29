// «Último Ocaso», el ataque especial (Ñ). Las reglas dicen dónde y cuándo (`dirige`, en reglas.ts); aquí está lo que se ve:
//   1. la penumbra: el mundo se apaga, menos los luchadores y lo que alumbra la llama del guerrero
//   2. la carga: lo envuelve una llama espectral, se le enciende la hoja y las brasas acuden a él
//   3. los cruces: lenguas de fuego donde pasó, su silueta detenida y el espacio que se quiebra
//   4. el estallido: el cristal salta en esquirlas y revienta una explosión con cuerpo
//   5. los planos de cámara
// El de Rai, «Carga del Águila», usa la misma penumbra y el mismo fuego en oro, pero ni se borra ni quiebra el espacio: le salen alas de luz, embiste con el
// escudo, cae sobre todos y las alas se le desprenden y salen volando hacia delante.
// El de Xiake, «Mil Espadas», no lo mueve del sitio: las espadas (espadas.ts) se abren a su espalda, salen una a una hacia los rivales y se clavan a su
// alrededor; la última, enorme, cae sobre todos y la imagen se queda un instante en blanco y negro, como una pintura de tinta.
// El de Ren, «Mutilación», deja su sombra violeta en cada corte, sube con las dos hojas ardiendo y cae sobre todos: el fuego sale en puntas hacia delante.
// El de Kira, «Luna Rota», los cruza girando entre llamas, se aparta y les lanza una luna de fuego que se parte en dos al llegar.
// El de Ronin, «Lluvia de Meteoros», no lo mueve del sitio: señala y caen rocas ardiendo (estrellas.ts); la última, enorme, sobre todos.
// Los estilos de los personajes creados tienen cada uno el suyo, en tecnicas/: aquí solo se les presta la penumbra, el fuego y la cámara.
// Los efectos con volumen están en cataclismo.ts. Al usuario le sobraban las líneas: no volver a los hilos ni a los cortes dibujados.
import * as THREE from 'three';
import { Cataclismo, Forma, ORO } from './cataclismo';
import { COLORES, type Efectos } from './efectos';
import { Espadas } from './espadas';
import { esEstilo } from './estilos';
import { Estrellas, type Roca } from './estrellas';
import type { Figura } from './figura';
import { Formacion } from './formacion';
import { CAPA_AIRE } from './impetu';
import { ESPECIAL, giroCorto, type Heroe, type Partida } from './reglas';
import { creaTecnica, type Tecnica } from './tecnicas';

const V = THREE.Vector3, ESPECTROS = 6, ARRIBA = new V(0, 1, 0), TURQUESA = new THREE.Vector3(.50, 1, .95), DORADO = new THREE.Vector3(1, .86, .58), PLATA = new THREE.Vector3(.80, .88, 1);
/** El tono del fuego (`ORO`) y el de la luz que deja en el suelo. */
const LUZ: Record<Heroe, [number, THREE.Vector3]> = { guerrero: [0, TURQUESA], rai: [1, DORADO], xiake: [2, PLATA], ren: [3, new V(.74, .66, 1)], kira: [4, new V(1, .62, .44)], errante: [5, new V(1, .74, .48)], capitana: [6, new V(1, .80, .50)],
  espada: [8, new V(.66, .80, 1)], lanza: [7, new V(.56, 1, .76)], hacha: [5, new V(1, .74, .48)], dobles: [3, new V(.74, .66, 1)], mandoble: [9, new V(1, .95, .82)], marcial: [6, new V(1, .80, .50)] };
const suave = (x: number) => { const t = Math.max(0, Math.min(1, x)); return t * t * (3 - 2 * t); };

export class Especial {
  readonly grupo = new THREE.Group(); private furia: Cataclismo; private espectros: Espectro[] = []; private penumbra: THREE.Mesh<THREE.BufferGeometry, THREE.ShaderMaterial>; private telon = new THREE.Group();
  private tiempo = { value: 0 }; private noche = 0; private golpe = 0; private fogonazo = 0; private rayos = 0; private impacto = 0; private brota = 0; private posado = -1; private turno = 0; private destacados: Figura[] = []; private efectos: Efectos; private punta = new V(); private d = new V(); private centro = new V();
  /** el especial propio de un estilo */ private propia?: Tecnica; private quien: Heroe = 'guerrero'; private rai = false; private xiake = false; private espadas: Espadas; private estrellas = new Estrellas(); /** los espectros de la Capitana */ readonly formacion = new Formacion(); /** hay fuego en la capa de detrás aunque no se esté cargando */ private luce = false; /** la luna de Kira, ya rota: cuánto lleva, dónde y hacia dónde */ private rota?: { t: number; x: number; y: number; z: number; dir: number }; /** una roca toca el suelo: quien lleva el juego pone la grieta y el ruido */ alImpactar?: (x: number, z: number, dir: number) => void; /** el águila que sale volando: cuánto lleva, desde dónde y hacia dónde */ private aguila?: { t: number; x: number; y: number; z: number; dir: number }; private abre = 0; private eje = new V(); private raizAla = new V();
  /** quien pide menos movimiento no ve el fotograma de impacto */ private calma = matchMedia('(prefers-reduced-motion: reduce)').matches;
  private toma?: { plano: number; t: number; sale: number; ojo: THREE.Vector3; mira: THREE.Vector3; lado: number; giro: number };
  constructor(efectos: Efectos) {
    this.efectos = efectos; this.furia = new Cataclismo(this.tiempo); this.grupo.add(this.furia.grupo); for (let i = 0; i < ESPECTROS; i++) this.espectros.push(new Espectro(this.tiempo));
    this.espadas = new Espadas(this.tiempo); this.furia.grupo.add(this.espadas.malla); this.espadas.alClavar = (i, p, d) => this.clava(i, p, d); this.furia.grupo.add(this.estrellas.malla); this.estrellas.alCaer = (i, r) => this.choca(i, r); this.furia.grupo.add(this.formacion.grupo); this.formacion.alPasar = (x, z, dir, n) => this.atraviesa(x, z, dir, n); this.formacion.alCaer = (x, z, dir) => this.hunde(x, z, dir);
    // Multiplica lo ya pintado. Va en la lista de opacos, detrás del escenario y delante de los luchadores, así que ellos no se oscurecen.
    // Alrededor de cada luz el suelo conserva su claridad, teñida: parece que la llama lo alumbra y no hace falta añadir focos a la escena.
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 3, -1, 0, -1, 3, 0], 3));
    this.penumbra = new THREE.Mesh(g, new THREE.ShaderMaterial({
      depthTest: false, depthWrite: false, toneMapped: false, blending: THREE.CustomBlending, blendSrc: THREE.ZeroFactor, blendDst: THREE.SrcColorFactor, uniforms: { noche: { value: 0 }, golpe: { value: 0 }, cota: { value: 0 }, luces: { value: [new THREE.Vector4(), new THREE.Vector4()] }, tono: { value: TURQUESA } },
      vertexShader: 'varying vec2 p; varying vec3 rayo; void main(){ p = position.xy; rayo = vec3(p.x/projectionMatrix[0][0],p.y/projectionMatrix[1][1],-1.)*mat3(viewMatrix); gl_Position = vec4(position.xy,0.,1.); }',
      fragmentShader: /* glsl */`uniform float noche,golpe,cota; uniform vec4 luces[2]; uniform vec3 tono; varying vec2 p; varying vec3 rayo;
        void main(){ float r = dot(p*vec2(.75,.95),p*vec2(.75,.95)); vec3 c = mix(vec3(.26,.32,.48),vec3(.05,.06,.13),smoothstep(.0,1.15,r)); c = mix(c,vec3(.012,.02,.03),golpe);
          vec3 q = cameraPosition+rayo*(rayo.y < -.001 ? min(60.,(cota-cameraPosition.y)/rayo.y) : 60.); float luz = 0.;      // la luz se mide en el punto del suelo que se ve en cada píxel
          for(int i = 0; i < 2; i++){ vec2 d = q.xz-luces[i].xy; luz += luces[i].z/(1.+dot(d,d)*luces[i].w); } c = mix(c,tono,min(1.,luz));
          gl_FragColor = vec4(mix(vec3(1.),c,noche),1.); }`
    })); this.penumbra.frustumCulled = false; this.penumbra.layers.set(CAPA_AIRE); this.penumbra.visible = false; this.telon.renderOrder = 6; this.telon.add(this.penumbra); this.grupo.add(this.telon);
  }
  get activo() { return this.noche > .01 || !!this.toma; }
  /** Reserva los espectros con la malla del jugador; se llama una vez al cargar, para que el primer especial no dé un tirón. */
  viste(f: Figura) { this.quien = f.tipo as Heroe; this.rai = f.tipo === 'rai'; this.xiake = f.tipo === 'xiake'; [ORO.value, this.penumbra.material.uniforms.tono.value] = LUZ[f.tipo as Heroe]; if (this.sombras) for (const e of this.espectros) { e.viste(f); this.grupo.add(e.grupo); }
    if (!esEstilo(f.tipo) || this.propia) return; this.furia.conEstilo(); this.furia.grupo.add((this.propia = creaTecnica(f.tipo, { furia: this.furia, efectos: this.efectos, rocas: this.estrellas, tiempo: this.tiempo, alumbra: (x, y, z, n) => { this.fogonazo = Math.max(this.fogonazo, n); this.centro.set(x, y, z); }, chispea: (...a) => this.chispea(...a), destella: n => { this.rayos = Math.max(this.rayos, n); } })).grupo); }
  /** se borra entre cruce y cruce y deja su silueta: el Último Guerrero y Ren */
  private get sombras() { return this.quien === 'guerrero' || this.quien === 'ren'; }
  /** todo visible, para compilar sus programas durante la carga */
  muestra(si: boolean) { this.penumbra.visible = si; this.furia.muestra(si); this.espadas.malla.visible = si && this.xiake; this.estrellas.malla.visible = si && this.quien === 'errante'; this.formacion.muestra(si); this.propia?.muestra(si); for (const e of this.espectros) e.grupo.visible = si; }
  limpia() { this.noche = this.golpe = this.fogonazo = this.rayos = this.impacto = 0; this.posado = -1; this.abre = 0; this.aguila = undefined; this.toma = undefined; this.penumbra.visible = false; this.rota = undefined; this.luce = false; this.furia.limpia(); this.espadas.limpia(); this.estrellas.limpia(); this.formacion.limpia(); this.propia?.limpia(); for (const e of this.espectros) e.grupo.visible = false; this.destaca([]); }
  /** Pinta a estos luchadores después de la penumbra. En Three.js manda el orden del grupo más interno. */
  private destaca(quienes: Figura[]) { for (const f of this.destacados) f.raiz.traverse(o => { if ((o as THREE.Group).isGroup) o.renderOrder = 0; }); this.destacados = quienes; for (const f of quienes) f.raiz.traverse(o => { if ((o as THREE.Group).isGroup) o.renderOrder = 7; }); }

  empieza(quienes: Figura[], p: Partida) { this.posado = -1; this.abre = 0; this.aguila = undefined; this.brota = 0; this.rota = undefined; this.luce = false; this.furia.limpia(); this.espadas.limpia(); this.estrellas.limpia(); this.formacion.limpia(); this.propia?.empieza(p, quienes[0]); this.destaca(quienes); }
  /** Un cruce: una lengua de fuego por donde pasó y brasas que quedan en el aire. Con cada uno el espacio se quiebra un poco más lejos. */
  cruce(p: Partida, n: number, cota: number, k: number) {
    const e = p.especial; if (!e) return; const c = e.cruces[n], q = p.buscar(c.a), ultimo = n === p.tecnica.cruces, x = ultimo ? e.x : q?.x ?? c.x1, z = ultimo ? e.z : q?.z ?? c.z1, { furia, punta, d } = this;
    if (this.propia) return this.propia.cruce(p, e, c, n, x, z, cota, k, ultimo);
    if (this.rai) return this.embiste(c.dir, x, z, cota, k, ultimo, p.yo);
    if (this.xiake) return this.manda(p, n, c.dir, x, z, cota, k, ultimo);
    if (this.quien === 'errante') return this.llueve(p, n, c.dir, x, z, cota, k, ultimo);
    if (this.quien === 'kira') return this.danza(n, c.dir, x, z, cota, k, ultimo);
    if (this.quien === 'capitana') return this.senala(c.dir, x, z, p.yo, cota, k, ultimo);
    if (this.quien === 'ren' && ultimo) return this.salta(c.dir, p.yo, cota, k);
    // el corte sube o baja al atravesar al rival; los que tocan el suelo caen en picado
    const cae = ultimo ? -.04 : c.suelo ? -.62 : (n % 2 ? 1 : -1) * (.22 + Math.random() * .30), largo = Math.min(4.6, Math.hypot(c.x1 - c.x0, c.z1 - c.z0) * .5 + .7) * (ultimo ? 1.15 : 1);
    d.set(Math.sin(c.dir), cae, Math.cos(c.dir)).normalize(); punta.set(x, cota + 1.12, z); furia.delante.energia.pon(Forma.Estela, punta, d, largo, (ultimo ? .85 : .62) * k, ultimo ? 1.25 : .85 + Math.random() * .25, cota); this.fogonazo = Math.max(this.fogonazo, ultimo ? 1 : .55);
    this.centro.set(e.x, cota + 1.15, e.z); if (this.quien === 'guerrero') furia.fractura.quiebra(ultimo ? 2.6 * k : .5 + n * .24);
    for (let i = 0; i < 16; i++) { const u = (Math.random() - .5) * 2 * largo * .8, a = Math.random() * 6.283, v = .2 + Math.random() * .7; punta.set(x + Math.sin(c.dir) * u, cota + .5 + Math.random() * 1.5, z + Math.cos(c.dir) * u); d.set(Math.sin(a) * v, Math.random() * .5 - .1, Math.cos(a) * v); furia.brasas.pon(punta, d, (.008 + .020 * Math.random() ** 2) * k, .9 + Math.random() * .9, false, cota); }
  }
  /** Las brasas que levanta un golpe de fuego: `abre` es el abanico y `v` lo deprisa que salen. */
  private chispea(x: number, y: number, z: number, dir: number, abre: number, v: number, cuantas: number, k: number, cota: number) { for (let i = 0; i < cuantas; i++) { const a = dir + (Math.random() - .5) * abre, w = v * (.3 + Math.random()); this.punta.set(x, y + (Math.random() - .5) * .9, z); this.d.set(Math.sin(a) * w, .3 + Math.random() * v * .55, Math.cos(a) * w); this.furia.brasas.pon(this.punta, this.d, (.008 + .020 * Math.random() ** 2) * k, .6 + Math.random() * .9, false, cota); } }
  /** Ren deja el suelo: dos llamas cortas hacia arriba, una por hoja. */
  private salta(dir: number, yo: { x: number; z: number }, cota: number, k: number) {
    const { furia, punta, d, efectos } = this, s = Math.sin(dir), c = Math.cos(dir); this.fogonazo = 1; this.centro.set(yo.x, cota + 1.2, yo.z); for (let i = 0; i < 3; i++) efectos.polvo(yo.x, yo.z, 5, cota);
    for (const l of [-1, 1]) { d.set(c * l * .30 + s * .2, 1, -s * l * .30 + c * .2).normalize(); punta.set(yo.x + c * l * .35, cota + 1.2, yo.z - s * l * .35); furia.delante.energia.pon(Forma.Estela, punta, d, 1.7 * k, .42 * k, .62, cota); } this.chispea(yo.x, cota + .6, yo.z, dir, 6.28, 2.4, 26, k, cota);
  }
  /** Kira atraviesa girando: una llamarada baja que se abre hacia donde va. La última vez solo se aparta. */
  private danza(n: number, dir: number, x: number, z: number, cota: number, k: number, ultimo: boolean) {
    const { furia, punta, d } = this, s = Math.sin(dir), c = Math.cos(dir), l = n % 2 ? 1 : -1; this.fogonazo = Math.max(this.fogonazo, ultimo ? .5 : .7); this.centro.set(x, cota + 1.1, z); if (ultimo) return;
    d.set(s + c * l * .35, l * .16, c - s * l * .35).normalize(); punta.set(x - s * .2, cota + 1.05, z - c * .2); furia.delante.energia.pon(Forma.Estela, punta, d, 1.75, .74 * k, .70, cota);
    d.set(s, .12, c).normalize(); punta.set(x + s * .35, cota + 1.15, z + c * .35); furia.delante.energia.pon(Forma.Estallido, punta, d, .85 * k, .62 * k, .52, cota); this.chispea(x, cota + 1.1, z, dir, 2.4, 3.6, 20, k, cota);
  }
  /** La Capitana señala: el aire sale de su hoja hacia ese rival y uno de los suyos echa a correr. La última vez recoge la hoja y espera. */
  private senala(dir: number, x: number, z: number, yo: { x: number; z: number }, cota: number, k: number, ultimo: boolean) {
    this.centro.set(x, cota + 1.1, z); if (ultimo) return; const s = Math.sin(dir), c = Math.cos(dir); this.punta.set(yo.x + s * .8, cota + 1.35, yo.z + c * .8); this.d.set(s, .02, c); this.efectos.impetu.lanza(this.punta, this.d, 1.1, this.efectos.lejos, .7); this.chispea(yo.x + s * .9, cota + 1.35, yo.z + c * .9, dir, .8, 3.2, 8, k, cota);
  }
  /** Uno de sus espectros atraviesa a un rival: el fuego revienta hacia donde iba y quedan brasas. */
  private atraviesa(x: number, z: number, dir: number, n: number) {
    const { furia, efectos } = this, cota = efectos.impetu.cota, k = Math.sqrt(efectos.lejos); this.fogonazo = Math.max(this.fogonazo, .7); this.centro.set(x, cota + 1.1, z); this.d.set(Math.sin(dir), n % 2 ? .28 : .02, Math.cos(dir)).normalize(); this.punta.set(x + Math.sin(dir) * .5, cota + (n % 2 ? 1.3 : 1.0), z + Math.cos(dir) * .5);
    furia.delante.energia.pon(Forma.Estallido, this.punta, this.d, 1.15 * k, .62 * k, .55, cota); this.chispea(x, cota + 1.1, z, dir, 1.8, 3.8, 20, k, cota);
  }
  /** La hoja de cada espectro llega a las losas. */
  private hunde(x: number, z: number, dir: number) { const { efectos } = this, cota = efectos.impetu.cota; efectos.polvo(x, z, 4, cota); this.chispea(x, cota + .25, z, dir + Math.PI, 2.6, 3.4, 10, Math.sqrt(efectos.lejos), cota); }
  /** Ronin señala y una roca cae junto a ese rival. La grande tarda lo que dura el silencio y viene por encima de su hombro. */
  private llueve(p: Partida, n: number, dir: number, x: number, z: number, cota: number, k: number, ultimo: boolean) {
    const { punta, d } = this, T = p.tecnica, s = Math.sin(dir), c = Math.cos(dir), alta = this.efectos.impetu.ojo.y - cota > 6; this.centro.set(x, cota + 1.1, z);
    if (ultimo) { d.set(s * .52, -1, c * .52).normalize(); punta.set(p.especial!.x + s * .3, cota, p.especial!.z + c * .3); this.estrellas.lanza(6, punta, d, alta ? 11 : 17, 1.15 * Math.sqrt(k), T.cruce + T.silencio); return; }
    const a = dir + (n * 2.4 % 3 - 1.5), cerca = .55 + (n % 3) * .24, l = n % 2 ? .35 : -.35; punta.set(x + Math.sin(a) * cerca, cota, z + Math.cos(a) * cerca); d.set((s + c * l) * .55, -1, (c - s * l) * .55).normalize(); this.estrellas.lanza(n % 6, punta, d, alta ? 7 : 10, (.27 + .05 * (n % 3)) * Math.sqrt(k), .30);
  }
  /** Una roca da en el suelo: se parte, y el fuego sale hacia donde caía. La grande la acompaña el estallido. */
  private choca(i: number, r: Roca) {
    const { furia, efectos, punta, d } = this, cota = efectos.impetu.cota, k = Math.sqrt(efectos.lejos), dir = Math.atan2(r.d.x, r.d.z), grande = i === 6; this.estrellas.parte(i, grande ? 24 : 4, cota); this.fogonazo = Math.max(this.fogonazo, grande ? 1.6 : .8); if (grande) return;
    d.set(Math.sin(dir) * .7, .7, Math.cos(dir) * .7).normalize(); punta.set(r.a.x, cota + .45, r.a.z); furia.delante.energia.pon(Forma.Estallido, punta, d, .95 * k, .80 * k, .62, cota); this.chispea(r.a.x, cota + .3, r.a.z, dir, 3.4, 3.4, 18, k, cota); this.alImpactar?.(r.a.x, r.a.z, dir);
  }
  /** Lo que arde en la capa de atrás mientras dura cada especial: la cola de las rocas, las hojas de Ren en el aire y la luna de Kira. */
  private acompana(p: Partida, yo: Figura, dt: number, dtJuego: number, k: number, cota: number) {
    const e = p.especial, T = p.tecnica, { furia, punta, d, eje } = this, atras = furia.detras, r = Math.sqrt(k); this.luce = false;
    if (this.quien === 'errante') {
      this.estrellas.paso(Math.max(dtJuego, dt * .35)); let mira = false; this.estrellas.rocas.forEach((q, i) => { if (!q.viva || !q.cae) return; const grande = i === 6, largo = q.talla * (grande ? 2.3 : 3.4); eje.copy(q.d).negate(); punta.copy(q.p).addScaledVector(eje, largo * .80); atras.energia.fija(3 + i, Forma.Hoja, punta, eje, largo, q.talla * 1.55, 1, cota, i * .13); this.luce = mira = true;
        if (Math.random() < dt * (grande ? 90 : 40)) { d.set((Math.random() - .5) * 1.4, .4 + Math.random(), (Math.random() - .5) * 1.4); furia.brasas.pon(q.p, d, (.010 + .018 * Math.random()) * k, .5 + Math.random() * .6, false, cota); } }); if (mira) { atras.centro.copy(this.centro); atras.acerca = 1.2; } return;
    }
    if (this.quien === 'ren') {
      if (!e || e.tandas || e.n <= T.cruces) return; const w = Math.min(1, (e.t - e.cruces[T.cruces].t0) / .22); this.luce = true; yo.pecho.getWorldPosition(atras.centro); atras.acerca = 0; furia.delante.centro.copy(atras.centro);
      for (const [i, hoja] of [yo.espada, yo.otra].entries()) { if (!hoja) continue; hoja.updateWorldMatrix(true, false); eje.set(0, 1, 0).transformDirection(hoja.matrixWorld); punta.set(0, .75, 0).applyMatrix4(hoja.matrixWorld); furia.delante.energia.fija(i, Forma.Hoja, punta, eje, .95 * r, .30 * r, w, cota, .2 + i * .4); } return;
    }
    if (this.quien === 'capitana') return this.formacion.paso(p, dt, dtJuego, cota);
    if (this.quien !== 'kira') return;
    if (e && !e.tandas && e.n > T.cruces) {      // nace delante de su hoja y sale hacia ellos cuando el tajo la suelta
      const c = e.cruces[T.cruces], t = e.t - c.t0, s = Math.sin(c.dir), h = Math.cos(c.dir), nace = suave((t - .06) / .34), va = Math.max(0, (t - .42) / (e.estalla - c.t0 - .42)), u = va ** 1.5, R = (.45 + .75 * nace + .45 * va) * r; if (nace < .02) return;
const x0 = c.x1 + s * 1.2, z0 = c.z1 + h * 1.2; punta.set(x0 + (e.x - s * .4 - x0) * u, cota + 1.42, z0 + (e.z - h * .4 - z0) * u); this.tiende(d, c.dir, .55 + .5 * va); atras.energia.fija(1, Forma.Luna, punta, d, R, R, nace, cota, .37, .30, this.alta(cota) ? .8 : .12); atras.centro.copy(punta); atras.acerca = 1.1; this.centro.copy(punta); this.fogonazo = Math.max(this.fogonazo, .55 * nace + .35 * va); this.luce = true;
      if (va > 0 && Math.random() < dt * 60) this.chispea(punta.x, punta.y, punta.z, c.dir + Math.PI, 1.4, 1.6, 2, k, cota); return;
    }
    const q = this.rota; if (!q) return; q.t += Math.max(dtJuego, dt * .45); const x = q.t / .85; if (x >= 1) { this.rota = undefined; return; }
    for (const m of [0, 1]) {      // cada mitad gira hacia fuera y sigue adelante
      const l = m ? -1 : 1, v = 2.6 * (1 - (1 - x) ** 2), an = 1.05 + l * .8 * x, abre = l * (.25 + 1.5 * x), lat = -Math.sin(an) * abre; this.tiende(d, q.dir, an); punta.set(q.x + Math.sin(q.dir) * v + Math.cos(q.dir) * lat, q.y + 1.42 + Math.cos(an) * abre + .25 * x, q.z + Math.cos(q.dir) * v - Math.sin(q.dir) * lat);
      atras.energia.fija(1 + m, Forma.Luna, punta, d, 1.65 * r, 1.65 * r, 1 - suave((x - .35) / .65), q.y, 2 + m + .37, .30, (this.alta(q.y) ? .8 : .12) + l * .5 * x);
    }
    atras.centro.set(q.x, q.y + 1.3, q.z); atras.acerca = 1.6; this.luce = true;
  }
  /** Hacia dónde mira el filo de la luna: de lado y hacia arriba, siempre de cara a donde va. */
  private tiende(d: THREE.Vector3, dir: number, an: number) { d.set(Math.cos(dir) * Math.cos(an), Math.sin(an), -Math.sin(dir) * Math.cos(an)); }
  private alta(cota: number) { return this.efectos.impetu.ojo.y - cota > 6; }
  /** Rai pasa por encima de un rival con el escudo: el aire que empuja, chispas y una lengua de luz a su espalda. El último es el salto. */
  private embiste(dir: number, x: number, z: number, cota: number, k: number, salta: boolean, yo: { x: number; z: number }) {
    const { furia, punta, d, efectos } = this, s = Math.sin(dir), c = Math.cos(dir); this.fogonazo = Math.max(this.fogonazo, .5); this.centro.set(x, cota + 1.15, z);
    if (salta) { for (let i = 0; i < 3; i++) efectos.polvo(yo.x, yo.z, 5, cota); d.set(s * .25, 1, c * .25).normalize(); punta.set(yo.x, cota + .9, yo.z); furia.delante.energia.pon(Forma.Estela, punta, d, 1.7 * k, .55 * k, .55, cota); return; }
    punta.set(x + s * .3, cota + 1.2, z + c * .3); d.set(s, .06, c).normalize(); efectos.impetu.lanza(punta, d, 2.7, efectos.lejos, 1.3); efectos.impactoEscudo(x, cota + 1.2, z, dir, true, COLORES.rai);
    punta.set(x - s * .9, cota + 1.1, z - c * .9); furia.delante.energia.pon(Forma.Estela, punta, d, 1.35, .80 * k, .42, cota);
    for (let i = 0; i < 22; i++) { const a = dir + (Math.random() - .5) * 2.2, v = 1 + Math.random() * 4; punta.set(x, cota + .5 + Math.random() * 1.3, z); d.set(Math.sin(a) * v, .4 + Math.random() * 1.6, Math.cos(a) * v); furia.brasas.pon(punta, d, (.009 + .02 * Math.random() ** 2) * k, .7 + Math.random() * .8, false, cota); }
  }
  /** Xiake señala y una espada sale hacia ese rival; se clava a su lado, cada una por un sitio. La última se forma en lo alto y cae en medio. */
  private manda(p: Partida, n: number, dir: number, x: number, z: number, cota: number, k: number, ultimo: boolean) {
    const { punta, d, espadas } = this, T = p.tecnica; this.centro.set(x, cota + 1.1, z);
    if (ultimo) { const s = Math.sin(dir), c = Math.cos(dir); d.set(s * .16, -1, c * .16).normalize(); punta.set(p.especial!.x, cota, p.especial!.z); espadas.suelta(punta.x, punta.y, punta.z, d, 3.9 * Math.sqrt(k), T.cruce + T.silencio - .20, .19); return; }
    const a = dir + (n * 2.4 % 2.2 - 1.1), cerca = .42 + (n % 3) * .22; punta.set(x + Math.sin(a) * cerca, cota, z + Math.cos(a) * cerca); d.set(Math.sin(dir + (n % 2 ? .5 : -.5)) * .62, -.80, Math.cos(dir + (n % 2 ? .5 : -.5)) * .62).normalize(); punta.addScaledVector(d, -.70); espadas.lanza(n % 8, punta, d, .15);
    const yo = p.yo; punta.set(yo.x - Math.sin(yo.giro) * .3, cota + 1.9, yo.z - Math.cos(yo.giro) * .3); for (let i = 0; i < 6; i++) { d.set(Math.sin(dir) * (2 + Math.random() * 3) + Math.random() - .5, Math.random() * .8 - .2, Math.cos(dir) * (2 + Math.random() * 3) + Math.random() - .5); this.furia.brasas.pon(punta, d, (.007 + .014 * Math.random()) * k, .4 + Math.random() * .4, false, cota); }
  }
  /** Una espada toca el suelo: chispas de plata, aire hacia donde iba y una llamarada corta si es la grande. */
  private clava(i: number, p: THREE.Vector3, d: THREE.Vector3) {
    const { furia, efectos } = this, grande = i === 8, cota = efectos.impetu.cota, k = Math.sqrt(efectos.lejos), dir = Math.atan2(d.x, d.z); this.fogonazo = Math.max(this.fogonazo, grande ? 1.4 : .5);
    efectos.impacto(p.x, cota + .12, p.z, dir, grande, true); if (!grande) { this.punta.set(p.x, cota + .7, p.z); this.d.set(Math.sin(dir), .12, Math.cos(dir)).normalize(); efectos.impetu.lanza(this.punta, this.d, 1.3, efectos.lejos, .8); }
    for (let j = 0; j < (grande ? 60 : 9); j++) { const a = Math.random() * 6.283, v = (grande ? 2 + Math.random() * 6 : .6 + Math.random() * 2.2) * k; this.punta.set(p.x, cota + .08 + Math.random() * .3, p.z); this.d.set(Math.sin(a) * v, .5 + Math.random() * (grande ? 4 : 1.8), Math.cos(a) * v); furia.brasas.pon(this.punta, this.d, (.008 + .018 * Math.random() ** 2) * k, .6 + Math.random() * .8, false, cota); }
  }
  /** Un par de alas. `en`: entre los omóplatos; `rumbo`: hacia dónde mira; `alza`: radianes que suben sobre la horizontal; `atras`: cuánto se echan hacia la espalda. */
  private alas(en: THREE.Vector3, rumbo: number, largo: number, alza: number, atras: number, fuerza: number, cota: number) {
    const s = Math.sin(rumbo), c = Math.cos(rumbo), e = this.furia.detras.energia, vuelco = this.efectos.impetu.ojo.y - cota > 6 ? 1.05 : .12;      // vistas desde arriba, colgando se verían de canto
    for (const k of [0, 1] as const) { const l = k ? -1 : 1, h = Math.cos(alza); this.eje.set(c * l * h - s * atras, Math.sin(alza), -s * l * h - c * atras).normalize(); this.raizAla.copy(en).addScaledVector(this.eje, largo * .94); this.raizAla.x += c * l * .10; this.raizAla.z -= s * l * .10; e.ala(k, this.raizAla, this.eje, largo, largo * 1.12, fuerza, cota, vuelco); }
  }
  /** Las alas de Rai mientras dura el especial, y el águila que se va cuando cae. */
  private vuela(p: Partida, yo: Figura, dt: number, dtJuego: number, k: number, cota: number) {
    const e = p.especial, { furia, punta, d } = this, t = this.tiempo.value, r = Math.sqrt(k); if (e && !e.tandas) {
      const T = p.tecnica, sube = e.n > T.cruces, cae = sube ? Math.min(1, (e.t - e.cruces[T.cruces].t0) / e.cruces[T.cruces].dura) : 0; this.abre += (suave((e.t - .22) / .62) - this.abre) * (1 - Math.exp(-14 * dt)); if (this.abre < .02) return;
      yo.pecho.getWorldPosition(punta); const g = yo.raiz.rotation.y; punta.x -= Math.sin(g) * .20; punta.z -= Math.cos(g) * .20; punta.y += .06; furia.detras.centro.copy(punta); furia.detras.acerca = 0;
      const bate = Math.sin(t * (sube ? 15 : 7)), alza = !e.n ? 1.25 - .80 * this.abre + bate * .05 : sube ? cae < .55 ? .45 + bate * .55 : .55 + (cae - .55) * 1.5 : .28 + bate * .10; this.alas(punta, g, (.35 + .75 * this.abre) * r * (sube ? 1.18 : 1), alza, e.n && !sube ? .55 : .28, .25 + .75 * this.abre, cota); return;
    }
    const a = this.aguila; if (!a) return; a.t += Math.max(dtJuego, dt * .5); const x = a.t / .95; if (x >= 1) { this.aguila = undefined; this.abre = 0; return; }
    const lejos = 1.2 + 9.5 * (1 - (1 - x) ** 1.7), q = 1 - suave((x - .5) / .5); d.set(Math.sin(a.dir), .10, Math.cos(a.dir)).normalize(); punta.set(a.x + d.x * lejos, a.y + 1.35 + 1.5 * x, a.z + d.z * lejos); furia.detras.centro.copy(punta); furia.detras.acerca = 1.2;
    this.alas(punta, a.dir, 1.55 * r, .38 + .5 * Math.sin(a.t * 13), .32, q, a.y); this.raizAla.copy(punta).addScaledVector(d, .35); furia.delante.energia.viva(Forma.Hoja, this.raizAla, d, .95 * r, .34 * r, q, a.y);
    for (let i = 0; i < 3; i++) if (Math.random() < dt * 60) { this.eje.set((Math.random() - .5) * 1.6, -.4 + Math.random() * .5, (Math.random() - .5) * 1.6); this.raizAla.set(punta.x + (Math.random() - .5) * 2, punta.y + (Math.random() - .5) * .8, punta.z + (Math.random() - .5) * 2); furia.brasas.pon(this.raizAla, this.eje, (.008 + .016 * Math.random()) * k, .6 + Math.random() * .8, false, a.y); }
  }
  /** Las tres tandas: salta el cristal, revienta la llama y el último golpe lo lanza todo hacia donde iba el corte. */
  estalla(n: number, x: number, y: number, z: number, dir: number, k: number) {
    if (this.propia) { this.golpe = 1; if (!n) this.impacto = this.calma ? 0 : 1; return this.propia.estalla(n, x, y, z, dir, k); }
    const { furia, punta, d } = this, fin = n === ESPECIAL.parte.length - 1, a = dir + [2.2, -1.5, 0][n], R = [1.5, 1.9, 2.75][n] * k * (this.rai ? .86 : this.xiake ? .92 : 1); if (this.rai) { x += Math.sin(dir) * .9; z += Math.cos(dir) * .9; } this.golpe = 1; if (!n) { if (this.rai) this.aguila = { t: 0, x, y, z, dir }; else { if (this.quien === 'guerrero') furia.fractura.rompe(); if (this.quien === 'kira') this.rota = { t: 0, x: x - Math.sin(dir) * .4, y, z: z - Math.cos(dir) * .4, dir }; this.impacto = this.calma ? 0 : 1; } }
    if (this.xiake) { if (n === 1) this.espadas.rompe(false, .55); if (fin) this.espadas.rompe(true, .85); }
    this.rayos = Math.max(this.rayos, fin ? 1 : .65); this.fogonazo = fin ? 1.6 : 1.1; this.centro.set(x, y + 1.15, z);
    punta.set(x + Math.sin(a) * (fin ? .3 : .8), y + (fin ? 1.45 : 1.1), z + Math.cos(a) * (fin ? .3 : .8)); d.set(Math.sin(dir), fin ? .10 : .30, Math.cos(dir)).normalize(); furia.delante.energia.pon(Forma.Estallido, punta, d, R * 1.18, R, fin ? 1.15 : .70, y);
    if (!n && this.quien !== 'guerrero' && !this.rai && !this.xiake) { this.d.set(Math.sin(dir), .06, Math.cos(dir)).normalize(); this.punta.set(x, y + 1, z); this.efectos.impetu.lanza(this.punta, this.d, 3.4, this.efectos.lejos, 1.4); }
    if (n === 1 && this.quien === 'ren') for (let i = 0; i < 7; i++) { const g = dir + (i - 3) * .40, alza = .45 + (i % 2) * .55; d.set(Math.sin(g), alza, Math.cos(g)).normalize(); punta.set(x, y + .35, z).addScaledVector(d, 1.15 * k); furia.delante.energia.pon(Forma.Hoja, punta, d, 1.35 * k, .40 * k, .62 + (i % 3) * .1, y); }      // el fuego sale en puntas gruesas, siempre hacia delante
    if (fin && this.quien !== 'kira') { d.set(Math.sin(dir) * .22, 1, Math.cos(dir) * .22).normalize(); punta.set(x, y + 2.2 * k, z); furia.delante.energia.pon(Forma.Estallido, punta, d, 3.0 * k, 1.35 * k, 1.05, y, .03); }      // y una columna que sube
    if (this.xiake) { if (n !== 1) { this.punta.set(x, y + 1.0, z); this.d.set(Math.sin(dir), .06, Math.cos(dir)).normalize(); this.efectos.impetu.lanza(this.punta, this.d, n ? 3.4 : 2.6, this.efectos.lejos, 1.4); } if (fin) this.efectos.impactoTinta(x, y + 1, z, dir, true, COLORES.xiake, .6); }
    else if (this.quien === 'guerrero') furia.esquirlas.revienta(this.centro, dir, [34, 14, 36][n], k, y); else if (this.rai && !n) { this.efectos.impactoEscudo(x, y + .5, z, dir, true, COLORES.rai, 1.2); this.punta.set(x, y + 1.1, z); this.d.set(Math.sin(dir), .05, Math.cos(dir)).normalize(); this.efectos.impetu.lanza(this.punta, this.d, 3.6, this.efectos.lejos, 1.4); }
    for (let i = 0; i < 40 + n * 22; i++) { const g = i * 2.4 + Math.random(), sube = Math.random() * 1.5 - .15, v = (1.5 + 8 * Math.random() ** 1.7) * k; d.set(Math.sin(g) * v + Math.sin(dir) * 1.5, sube * v * .7 + .6, Math.cos(g) * v + Math.cos(dir) * 1.5); punta.set(x + Math.sin(g) * .4, y + .6 + Math.random() * 1.1, z + Math.cos(g) * .4); furia.brasas.pon(punta, d, (.010 + .026 * Math.random() ** 2) * k, .8 + Math.random() * 1.3, false, y); }
  }

  /** El fuego se dibuja aparte, con la cámara ya colocada y antes que la escena. */
  prepara(r: THREE.WebGLRenderer, cam: THREE.PerspectiveCamera) { this.furia.prepara(r, cam); }
  /** Después de mover las figuras. `dtJuego` es 0 mientras el golpe detiene la imagen. */
  paso(p: Partida, yo: Figura, dt: number, dtJuego: number, k: number) {
    const e = p.especial, { furia } = this, cota = this.efectos.impetu.cota; this.tiempo.value += Math.max(dtJuego, dt * (e?.tandas ? .8 : .4));      // el fuego sigue ardiendo aunque el golpe detenga la imagen
    const quiere = e && !e.tandas ? 1 : 0; this.noche += (quiere - this.noche) * (1 - Math.exp(-(quiere ? 9 : 2.6) * dt)); this.golpe *= Math.exp(-9 * dt); if (!quiere && this.noche < .012) { this.noche = 0; if (this.destacados.length) this.destaca([]); }
    this.fogonazo *= Math.exp(-3.4 * dt); this.rayos *= Math.exp(-3.8 * dt); this.impacto = Math.max(0, this.impacto - dt / .075);
    const carga = e && !e.n ? suave(e.t / .55) : 0, tiembla = .88 + .12 * Math.sin(this.tiempo.value * 31) * Math.sin(this.tiempo.value * 17); if (carga) this.carga(p, yo, e!.t / p.tecnica.carga, dtJuego, k, cota);
    const u = this.penumbra.material.uniforms, luces = u.luces.value as THREE.Vector4[]; this.penumbra.visible = this.noche > 0; u.noche.value = this.noche; u.golpe.value = this.golpe * .6; u.cota.value = cota;
    luces[0].set(p.yo.x, p.yo.z, carga * tiembla * 1.15, .42 / k); luces[1].set(this.centro.x, this.centro.z, Math.min(1.5, this.fogonazo), .16 / k);
    if (this.rai) { if (e && !e.tandas && e.n) this.centro.set(p.yo.x, cota + 1.15, p.yo.z); } else if (this.xiake) { if (e && !e.tandas) this.espadas.abanico(p.yo.x, p.yo.z, cota, yo.raiz.rotation.y, suave((e.t - .20) / .70) , Math.sqrt(k), this.efectos.impetu.ojo.y - cota > 6, this.tiempo.value); this.espadas.paso(Math.max(dtJuego, dt * .35)); } else if (this.quien === 'kira') { if (e && !e.tandas && e.n && e.n <= p.tecnica.cruces) this.centro.set(p.yo.x, cota + 1.1, p.yo.z); } else if (this.sombras && e && e.n > 0 && !e.tandas) {
      const ultimo = p.tecnica.cruces, ren = this.quien === 'ren';
      const i = e.n - 1, v = (e.t - e.cruces[i].t0) / e.cruces[i].dura; yo.raiz.visible = i === ultimo;      // de un cruce a otro solo se le ve por lo que deja
      if (v > .45 && i > this.posado) { this.posado = i; if (i < ultimo) { yo.raiz.updateMatrixWorld(true); this.espectros[this.turno++ % ESPECTROS].posa(yo, ren ? .95 : .42 + i * .015); } }
      if (!ren) { const callado = Math.max(0, 1 - (e.estalla - e.t) / ESPECIAL.silencio); furia.fractura.alta = this.efectos.impetu.ojo.y - cota > 6; furia.fractura.sitio(this.centro, this.d.set(p.yo.x, cota + .9, p.yo.z), i === ultimo ? callado ** 3 : 0); }
    }
    const alta = this.efectos.impetu.ojo.y - cota > 6; furia.detras.cota = furia.delante.cota = cota; furia.detras.centro.set(p.yo.x, cota + .9, p.yo.z); furia.detras.acerca = -.45; if (carga) furia.delante.centro.copy(furia.detras.centro); else furia.delante.centro.copy(this.centro); furia.delante.acerca = carga ? .8 : alta ? 9 : 1.6;
    if (this.propia) this.luce = this.propia.paso(p, yo, dt, dtJuego, k, cota, alta); else if (this.rai) this.vuela(p, yo, dt, dtJuego, k, cota); else if (!this.xiake && this.quien !== 'guerrero') this.acompana(p, yo, dt, dtJuego, k, cota);
    const r = furia.resplandor; r.brillo = Math.min(1.5, carga * 1.0 + this.fogonazo * .38 + (e && e.n && !e.tandas ? .45 : 0)); r.rayos = this.rayos; r.golpe = this.impacto > 0 ? 1 : 0; r.carga = !!carga || this.abre > .02 || this.luce; if (carga) r.foco.set(p.yo.x, cota + 1, p.yo.z); else r.foco.copy(this.centro);
    for (const s of this.espectros) s.paso(); furia.actualiza();
  }
  /** La llama crece a su alrededor y la hoja se enciende; las brasas acuden en espiral, cada vez más. */
  private carga(p: Partida, yo: Figura, x: number, dt: number, k: number, cota: number) {
    const { furia, punta, d } = this, sube = suave(x * 1.7); punta.set(p.yo.x, cota + .95 + .35 * sube, p.yo.z); furia.detras.energia.viva(Forma.Aura, punta, ARRIBA, .95 + .55 * sube, (.85 + .35 * sube) * Math.sqrt(k), .25 + .75 * sube, cota);
    yo.espada.updateWorldMatrix(true, false); const m = yo.espada.matrixWorld; const daga = this.quien === 'ren'; punta.set(0, daga ? .30 : .52, 0).applyMatrix4(m); d.set(0, 1, 0).transformDirection(m); furia.delante.energia.viva(Forma.Hoja, punta, d, daga ? .42 : .62, .17 * Math.sqrt(k), sube, cota);
    if (yo.otra) { yo.otra.updateWorldMatrix(true, false); const o = yo.otra.matrixWorld; punta.set(0, .30, 0).applyMatrix4(o); d.set(0, 1, 0).transformDirection(o); furia.detras.energia.fija(1, Forma.Hoja, punta, d, .42, .17 * Math.sqrt(k), sube, cota, .71); }
    for (this.brota += dt * (50 + 190 * x * x); this.brota >= 1; this.brota--) { const a = Math.random() * 6.283, r = (1.1 + Math.random() * 2.2) * Math.sqrt(k); punta.set(p.yo.x, cota + .7 + Math.random() * .5, p.yo.z); d.set(Math.sin(a) * r, -.6 + Math.random() * 2, Math.cos(a) * r); furia.brasas.pon(punta, d, (.007 + .018 * Math.random() ** 2) * k, .42 + Math.random() * .35, true, cota); }
    if (Math.random() < dt * 9) this.efectos.polvo(p.yo.x + (Math.random() - .5) * 1.8, p.yo.z + (Math.random() - .5) * 1.8, 1, cota);
  }

  /** Los planos: de cerca mientras carga, abierto en los cruces, y a ras de suelo con el guerrero delante y los cortes detrás. Va después de `Escenario.sigue`. */
  encuadra(p: Partida, camara: THREE.PerspectiveCamera, cota: number, dt: number, mundo: { giro: number }) {
    const e = p.especial, T = p.tecnica, base = innerWidth < innerHeight ? 62 : 54, estrecha = Math.max(1, Math.min(1.8, 1.2 / camara.aspect)), yo = p.yo;
    const plano = !e || e.t > e.estalla + T.parte.length * T.tanda + (this.quien === 'guerrero' ? .12 : .34) ? -1 : !e.n ? 0 : e.n <= T.cruces ? 1 : 2;
    if (plano >= 0 && this.toma?.plano !== plano) this.toma = { plano, t: 0, sale: 0, ojo: this.toma?.ojo ?? new V(), mira: this.toma?.mira ?? new V(), lado: plano ? 1 : -1 /* desde cada lado se ve lo que importa: la hoja al cargar, el cuerpo de perfil y los rivales al final */, giro: yo.giro };
    const a = this.toma; if (!a) return; a.t += dt; const { ojo, mira } = a;
    if (this.propia && plano >= 0) { const c = e!.cruces[T.cruces]; this.propia.encuadra(p, e!, { ...a, estrecha, cota, tras: Math.max(0, e!.t - e!.estalla) }); if (plano) mundo.giro += giroCorto((c?.dir ?? yo.giro) - mundo.giro) * (1 - Math.exp(-9 * dt)); }
    else if ((this.xiake || this.quien === 'errante' || this.quien === 'capitana') && plano >= 0) {      // de cara mientras se abre el abanico; por encima de su hombro cuando las manda; y a ras de suelo, con sitio para la grande
      const c = e!.cruces[T.cruces], g = plano ? c.dir : a.giro, s = Math.sin(g), h = Math.cos(g), tras = Math.max(0, e!.t - e!.estalla);
      if (plano === 0) { const an = a.giro + a.lado * (1.10 - .28 * suave(a.t / .9)) * (this.quien === 'capitana' ? .62 : 1), r = (3.9 - .6 * suave(a.t / .9)) * (this.quien === 'capitana' ? 1.18 : 1) * estrecha; ojo.set(yo.x + Math.sin(an) * r, cota + .72, yo.z + Math.cos(an) * r); mira.set(yo.x, cota + 1.38, yo.z); }
      else if (plano === 1) { const r = (3.3 - .5 * a.t) * estrecha; ojo.set(yo.x - s * r - h * 1.25, cota + 2.0, yo.z - h * r + s * 1.25); mira.set(e!.x * .6 + yo.x * .4, cota + 1.05, e!.z * .6 + yo.z * .4); mundo.giro += giroCorto(g - mundo.giro) * (1 - Math.exp(-9 * dt)); }
      else { const r = (4.6 + .9 * suave(tras * 1.5)) * estrecha, an = g + .80 * a.lado; ojo.set(e!.x + Math.sin(an) * r, cota + .60, e!.z + Math.cos(an) * r); mira.set(e!.x * .72 + yo.x * .28, cota + (this.xiake ? 1.95 : 2.75) - (this.xiake ? .45 : 1.05) * suave(tras * 2), e!.z * .72 + yo.z * .28); mundo.giro += giroCorto(g - mundo.giro) * (1 - Math.exp(-9 * dt)); }
    }
    else if (plano === 0) { const an = a.giro + a.lado * (.95 - .30 * suave(a.t / .9)), r = (3.5 - 1.15 * suave(a.t / .85)) * estrecha; ojo.set(yo.x + Math.sin(an) * r, cota + .62 - .16 * suave(a.t), yo.z + Math.cos(an) * r); mira.set(yo.x, cota + .92, yo.z); }
    else if (plano === 1) { const c = e!.cruces[T.cruces], an = c.dir + a.lado * (.75 - .25 * a.t), r = 6.6 * estrecha; ojo.set(e!.x + Math.sin(an) * r, cota + 1.7, e!.z + Math.cos(an) * r); mira.set(e!.x, cota + 1.15, e!.z); }
    else if (plano === 2 && this.quien === 'kira') {      // por encima de su hombro: la luna se aleja y se parte contra ellos
      const c = e!.cruces[T.cruces], s = Math.sin(c.dir), h = Math.cos(c.dir), tras = Math.max(0, e!.t - e!.estalla), r = (3.0 + .7 * suave(a.t / .7) + .6 * suave(tras * 1.6)) * estrecha, x = c.x1, z = c.z1;
      ojo.set(x - s * r + h * 1.7, cota + .95 + .35 * suave(a.t), z - h * r - s * 1.7); mira.set(x + s * 2.6, cota + 1.20, z + h * 2.6); mundo.giro += giroCorto(c.dir - mundo.giro) * (1 - Math.exp(-9 * dt));
    } else if (plano === 2 && (this.rai || this.quien === 'ren')) {      // desde atrás: se le ven las dos alas al subir, cae delante y el águila se aleja al frente
      const c = e!.cruces[T.cruces], s = Math.sin(c.dir), h = Math.cos(c.dir), tras = Math.max(0, e!.t - e!.estalla), r = (6.6 - .5 * suave(a.t) + .5 * suave(tras * 1.4)) * estrecha, x = c.x1, z = c.z1;
      ojo.set(x - s * r + h * 1.9, cota + .85 + .5 * suave(tras * 1.4), z - h * r - s * 1.9); mira.set(x + s * 1.4, cota + 1.25 + yo.y * .52 + .5 * suave(tras * 1.8), z + h * 1.4);
      mundo.giro += giroCorto(c.dir - mundo.giro) * (1 - Math.exp(-9 * dt));
    } else if (plano === 2) {
      const c = e!.cruces[T.cruces], s = Math.sin(c.dir), h = Math.cos(c.dir), tras = e!.t - e!.estalla, r = (2.15 + .22 * a.t + (tras > 0 ? .9 * (1 - Math.exp(-7 * tras)) : 0)) * estrecha, l = a.lado * 1.9;
      ojo.set(c.x1 + s * r + h * l, cota + .52 + (tras > 0 ? .25 * (1 - Math.exp(-6 * tras)) : 0), c.z1 + h * r - s * l); mira.set(c.x1 + (e!.x - c.x1) * .55 - h * l * .12, cota + 1.08, c.z1 + (e!.z - c.z1) * .55 + s * l * .12);
      mundo.giro += giroCorto(Math.atan2(e!.x - yo.x, e!.z - yo.z) - mundo.giro) * (1 - Math.exp(-9 * dt));      // al volver, la cámara ya mira a los rivales
    } else if ((a.sale += dt / .5) >= 1) { this.toma = undefined; camara.fov = base; camara.updateProjectionMatrix(); return; }
    // el temblor de la cámara de juego se conserva: solo se cambian el sitio y el rumbo
    const x = suave(a.sale), p0 = this.punta.copy(camara.position), q0 = camara.quaternion.clone(); camara.position.copy(ojo); camara.lookAt(mira); if (a.plano === 2 && !this.propia && !this.xiake && this.quien !== 'errante' && this.quien !== 'capitana') camara.rotateZ(a.lado * .05); camara.position.lerp(p0, x); camara.quaternion.slerp(q0, x);
    camara.fov = base + ([-12, 2, -6][a.plano]) * (1 - x); camara.updateProjectionMatrix();
  }
}

/** Un esqueleto que guarda la postura del instante en que se copió. */
class Postura extends THREE.Skeleton { override update() {} toma(de: THREE.Skeleton) { de.update(); (this.boneMatrices as Float32Array).set(de.boneMatrices as Float32Array); if (this.boneTexture) this.boneTexture.needsUpdate = true; } }

/** La silueta del guerrero detenida en el aire. Reutiliza la geometría unida de su contorno: dos mallas y la hoja. */
class Espectro {
  readonly grupo = new THREE.Group(); private material: THREE.ShaderMaterial; private piezas: { malla: THREE.Mesh; de: THREE.Mesh; postura?: Postura }[] = []; private nace = -99; private vida = .4; private tiempo: { value: number };
  constructor(tiempo: { value: number }) {
    this.tiempo = tiempo; this.grupo.visible = false;
    this.material = new THREE.ShaderMaterial({
      transparent: true, toneMapped: false, uniforms: { x: { value: 0 }, frio: { value: new V(.02, .16, .17) }, vivo: { value: new V(.12, .90, .82) }, borde: { value: new V(.8, 1, .95) } },
      vertexShader: /* glsl */`varying vec3 n,ojo,sitio;
        #include <common>
        #include <skinning_pars_vertex>
        void main(){
          #include <beginnormal_vertex>
          #include <skinbase_vertex>
          #include <skinnormal_vertex>
          #include <begin_vertex>
          #include <skinning_vertex>
          vec4 v = modelViewMatrix*vec4(transformed,1.); sitio = (modelMatrix*vec4(transformed,1.)).xyz; n = normalize(mat3(modelViewMatrix)*objectNormal); ojo = normalize(-v.xyz); gl_Position = projectionMatrix*v; }`,
      fragmentShader: /* glsl */`uniform float x; uniform vec3 frio,vivo,borde; varying vec3 n,ojo,sitio;
        float azar(vec3 p){ return fract(sin(dot(p,vec3(127.1,311.7,74.7)))*43758.5453); }
        float ruido(vec3 p){ vec3 i = floor(p), f = fract(p); f = f*f*(3.-2.*f); return mix(mix(mix(azar(i),azar(i+vec3(1,0,0)),f.x),mix(azar(i+vec3(0,1,0)),azar(i+vec3(1,1,0)),f.x),f.y),mix(mix(azar(i+vec3(0,0,1)),azar(i+vec3(1,0,1)),f.x),mix(azar(i+vec3(0,1,1)),azar(i+vec3(1,1,1)),f.x),f.y),f.z); }
        void main(){ float canto = pow(1.-abs(dot(normalize(n),normalize(ojo))),1.6), r = ruido(sitio*vec3(15.,1.7,15.))*.62+ruido(sitio*vec3(46.,5.,46.))*.38;
          if(r < x*1.05-.05) discard; float filo = 1.-smoothstep(0.,.14,r-x*1.05+.05);      // se deshace de fuera adentro, en vetas verticales
          vec3 c = mix(frio,vivo,canto)+borde*filo*.7*step(.02,x); gl_FragColor = vec4(c,(.30+.62*canto+filo*.4)*(1.-x*x));
          #include <colorspace_fragment>
        }`
    });
  }
  viste(f: Figura) {
    if (f.tipo === 'ren') { const u = this.material.uniforms; u.frio.value.set(.055, .03, .20); u.vivo.value.set(.50, .24, 1); u.borde.value.set(.55, .92, 1); }
    f.raiz.traverse(o => {
      if (!(o instanceof THREE.Mesh)) return; const m = o.material as THREE.Material; if (m.side !== THREE.BackSide || !(m instanceof THREE.MeshBasicMaterial)) return;      // solo los contornos: ya llevan todas las piezas unidas
      let malla: THREE.Mesh, postura: Postura | undefined;
      if (o instanceof THREE.SkinnedMesh) { postura = new Postura(o.skeleton.bones, o.skeleton.boneInverses); postura.computeBoneTexture(); const s = new THREE.SkinnedMesh(o.geometry, this.material); s.bindMode = THREE.DetachedBindMode; s.bind(postura, o.bindMatrix); malla = s; } else malla = new THREE.Mesh(o.geometry, this.material);
      malla.matrixAutoUpdate = false; malla.frustumCulled = false; malla.renderOrder = 5; malla.layers.set(CAPA_AIRE); if (malla instanceof THREE.SkinnedMesh) malla.matrix.copy(malla.bindMatrix); this.piezas.push({ malla, de: o, postura }); this.grupo.add(malla);
    });
  }
  /** `f` puede ser otra figura del mismo traje: sus contornos van en el mismo orden */
  posa(f: Figura, vida: number) {
    let i = 0; f.raiz.traverse(o => { if (!(o instanceof THREE.Mesh) || (o.material as THREE.Material).side !== THREE.BackSide || !(o.material instanceof THREE.MeshBasicMaterial)) return; const p = this.piezas[i++]; if (!p) return; if (p.postura && o instanceof THREE.SkinnedMesh) p.postura.toma(o.skeleton); else p.malla.matrix.copy(o.matrixWorld); });
    this.nace = this.tiempo.value; this.vida = vida; this.grupo.visible = true;
  }
  paso() { if (!this.grupo.visible) return; const x = (this.tiempo.value - this.nace) / this.vida; if (x >= 1) { this.grupo.visible = false; return; } this.material.uniforms.x.value = Math.max(0, x); }
}
