// El aire que empujan puños y patadas. Cada golpe lanza, en el instante del contacto, unos frentes de onda: líneas curvas y finas que se
// abren hacia delante y deforman lo que hay detrás, como el aire comprimido de una onda de choque. Siguen corriendo aunque el golpe
// detenga la imagen. Se leen también desde la cámara alta de la calzada, porque crecen con la distancia.
// Ningún frente se cierra en anillo y los dos extremos se afilan hasta desaparecer: no hay trazos macizos ni cortes rectos.
import * as THREE from 'three';
import type { Color3 } from './efectos';
import type { Camino } from './figura';
import { actualizaInstancias } from './instancias';
import type { Ataque, Luchador } from './reglas';

/** la cámara principal ve esta capa y la del reflejo no: el agua no puede leer la pantalla */
export const CAPA_AIRE = 2;
const FRENTES = 56, AGUJAS = 260, V = THREE.Vector3;
const PINTA = /* glsl */`
  vec3 cuadro(vec2 p, float f){ return texture2D(mapa,vec2(p.x,(clamp(p.y,.01,.99)+f)/16.)).rgb; }
  vec3 flujo(vec2 p, float x){ float f = pow(x,.8)*15., i = floor(f); return mix(cuadro(p,i),cuadro(p,min(15.,i+1.)),f-i); }`;

/** Un frente, en metros y respecto a quien pega (z hacia delante). */
interface Onda {
  /** de dónde sale */ y: number; z: number;
  /** hacia dónde empuja: giro a un lado y subida, en radianes */ giro?: number; sube?: number;
  /** cuánto avanza el centro; 0 si se abre alrededor del cuerpo */ avanza: number;
  /** radio al nacer y al deshacerse */ r0: number; r1: number;
  /** medio ángulo que abarca. Nunca pasa de 1,6: el frente queda abierto */ arco: number;
  ancho: number; vida: number; tarde?: number; /** inclinación alrededor de su dirección */ ladeo?: number; /** pegado al suelo */ suelo?: boolean; fuerza?: number;
}
const abre = (o: Partial<Onda>): Onda => ({ y: 1.3, z: 0, avanza: 0, r0: .7, r1: 2.2, arco: 1.2, ancho: .55, vida: .4, ...o });
const recta = (o: Partial<Onda>): Onda => ({ y: 1.38, z: .75, avanza: 1.8, r0: .14, r1: .8, arco: 1.25, ancho: .42, vida: .32, ...o });
/** Qué ondas lanza cada golpe. */
const ONDAS: Record<string, Onda[]> = {
  puno1: [recta({}), recta({ tarde: .05, avanza: 1.2, r1: .55, ancho: .3, ladeo: .3, fuerza: .7 })],
  puno2: [recta({ avanza: 2.3, r1: .95 }), recta({ tarde: .045, avanza: 1.7, r1: .72, ancho: .34, ladeo: -.3, fuerza: .8 }), recta({ tarde: .09, avanza: 1.1, r1: .5, ancho: .26, fuerza: .55 })],
  puno3: [recta({ z: .6, y: 1.3, sube: .95, avanza: 1.9, r1: 1.0, vida: .36 }), recta({ z: .6, y: 1.3, sube: .8, tarde: .05, avanza: 1.3, r1: .7, ancho: .3, fuerza: .7 })],
  puno4: [abre({ r1: 2.6, arco: 1.25, ladeo: .12, vida: .42 }), abre({ tarde: .05, r1: 2.0, arco: 1.05, ancho: .4, ladeo: -.1, giro: .2, fuerza: .75 }), abre({ tarde: .10, r1: 1.5, arco: .8, ancho: .3, giro: .35, fuerza: .5 })],
  pie1: [recta({ y: 1.1, z: .95, avanza: 3.2, r0: .2, r1: 1.3, ancho: .6, vida: .44 }), recta({ y: 1.1, z: .95, tarde: .05, avanza: 2.4, r0: .16, r1: 1.0, ancho: .45, vida: .4, ladeo: .3, fuerza: .8 }), recta({ y: 1.1, z: .95, tarde: .10, avanza: 1.6, r1: .7, ancho: .32, ladeo: -.25, fuerza: .55 })],
  pie2: [abre({ y: 1.45, r0: .9, r1: 2.9, arco: 1.2, ladeo: .22, ancho: .62, vida: .44, giro: -.15 }), abre({ y: 1.4, tarde: .055, r0: .8, r1: 2.1, arco: .95, ladeo: .12, ancho: .42, giro: .15, fuerza: .7 })],
  pie3: [abre({ y: 1.45, r0: 1, r1: 3.6, arco: 1.4, ladeo: -.18, ancho: .8, vida: .52 }), abre({ y: 1.4, tarde: .055, r0: .9, r1: 2.8, arco: 1.15, ladeo: -.05, ancho: .56, vida: .48, giro: -.2, fuerza: .8 }), abre({ y: 1.35, tarde: .11, r0: .8, r1: 2.0, arco: .9, ladeo: .1, ancho: .4, giro: -.4, fuerza: .55 })],
  // el tornado reparte sus frentes en aspa, a distinta altura y a destiempo: gira sin llegar a cerrarse
  tornado: [abre({ y: 1.7, r0: 1, r1: 3.8, arco: 1.3, ladeo: .2, ancho: .8, vida: .54 }), abre({ y: 1.2, tarde: .07, r0: .9, r1: 2.6, arco: .55, giro: 2.1, ladeo: .2, ancho: .6, vida: .42, fuerza: .75 }), abre({ y: .7, tarde: .15, r0: .7, r1: 1.7, arco: .5, giro: 4.0, ladeo: -.2, ancho: .45, vida: .38, fuerza: .6 }), abre({ y: 1.6, tarde: .10, r0: .8, r1: 2.5, arco: .95, giro: -.25, ancho: .45, fuerza: .6 })],
  voladora: [recta({ y: 1.15, z: 1, avanza: 4.4, r0: .3, r1: 1.9, ancho: .85, vida: .54 }), recta({ y: 1.15, z: 1, tarde: .05, avanza: 3.5, r0: .25, r1: 1.5, ancho: .62, vida: .5, ladeo: .25, fuerza: .85 }), recta({ y: 1.15, z: .8, tarde: .10, avanza: 2.5, r0: .2, r1: 1.1, ancho: .46, vida: .46, ladeo: -.25, fuerza: .65 }), recta({ y: 1.15, z: .4, tarde: .15, avanza: 1.6, r1: .8, ancho: .34, vida: .4, fuerza: .45 })],
  dragon: [recta({ y: 1.0, z: .55, sube: 1.3, avanza: 3.8, r0: .35, r1: 1.9, ancho: .95, vida: .56 }), recta({ y: 1.0, z: .55, sube: 1.3, tarde: .06, avanza: 2.8, r0: .3, r1: 1.5, ancho: .7, vida: .52, ladeo: .12, fuerza: .85 }), recta({ y: 1.0, z: .55, sube: 1.3, tarde: .12, avanza: 1.8, r0: .2, r1: 1.05, ancho: .5, vida: .46, ladeo: -.12, fuerza: .65 }), abre({ y: .12, suelo: true, tarde: .03, r0: .6, r1: 2.2, arco: .85, ancho: .5, vida: .42, fuerza: .6 })],
  barrido: [abre({ y: .14, suelo: true, r0: .9, r1: 3.8, arco: 1.5, ancho: .85, vida: .54 }), abre({ y: .14, suelo: true, tarde: .06, r0: .8, r1: 2.9, arco: 1.25, giro: .3, ancho: .6, vida: .5, fuerza: .8 }), abre({ y: .14, suelo: true, tarde: .12, r0: .7, r1: 2.1, arco: .95, giro: .6, ancho: .42, fuerza: .55 })]
};
type Bruma = (x: number, y: number, z: number, vx: number, vy: number, vz: number, dura: number, talla: number, color: string, a: number) => void;

export class Impetu {
  readonly grupo = new THREE.Group(); /** dónde está la cámara: los frentes se inclinan hacia ella para no quedar de canto */ readonly ojo = new V(); /** altura del suelo */ cota = 0;
  private frentes: Frentes; private agujas: Agujas; private brota = 0; private espera: { l: Luchador; a: Ataque; ondas: Onda[]; k: number }[] = []; private bruma: Bruma;
  constructor(mapa: THREE.Texture, tiempo: { value: number }, bruma: Bruma) { this.bruma = bruma; this.frentes = new Frentes(tiempo); this.agujas = new Agujas(mapa, tiempo); this.grupo.add(this.agujas.malla, this.frentes.malla); }
  /** El golpe ha salido: sus ondas esperan al instante del contacto. `k`: cuánto crecen por la distancia de la cámara */
  corte(l: Luchador, k: number) { const ondas = ONDAS[l.nombreAtaque!]; if (ondas) this.espera.push({ l, a: l.ataque!, ondas, k }); }
  private lanza(l: Luchador, o: Onda, k: number) {
    const an = l.giro + (o.giro ?? 0), c = Math.cos(o.sube ?? 0), F = new V(Math.sin(an) * c, Math.sin(o.sube ?? 0), Math.cos(an) * c), abierta = Math.sqrt(k);
    this.onda(new V(l.x + Math.sin(l.giro) * o.z, this.cota + (o.suelo ? 0 : l.y) + o.y, l.z + Math.cos(l.giro) * o.z), F, o, k);
    if ((o.fuerza ?? 1) === 1 && o.r1 > 2.2 || o.suelo) for (let i = 0, n = o.suelo ? 9 : 6; i < n; i++) {      // el aire levanta el polvo del suelo y se lo lleva por delante
      const a = an + (i / (n - 1) - .5) * 2 * o.arco + (Math.random() - .5) * .25, v = (o.r1 - o.r0) * (2.2 + Math.random() * 1.4) * abierta; this.bruma(l.x + Math.sin(a) * o.r0, this.cota + .1, l.z + Math.cos(a) * o.r0, Math.sin(a) * v, .1 + Math.random() * .3, Math.cos(a) * v, .4 + Math.random() * .4, (.10 + Math.random() * .14) * abierta, '#a89f9c', .26);
    }
  }
  private onda(p: THREE.Vector3, F: THREE.Vector3, o: Onda, k: number) {
    const haciaOjo = this.ojo.clone().sub(p).normalize(), P = haciaOjo.clone().addScaledVector(F, -haciaOjo.dot(F)), canto = P.length(), A = F.clone(); P.normalize();
    if (o.suelo) P.set(0, 1, 0); else A.addScaledVector(P, Math.max(0, 1 - canto) * (haciaOjo.dot(F) > 0 ? -1.6 : 1.6)).normalize();      // de canto solo se vería una raya
    const S = new V().crossVectors(P, F).normalize().applyAxisAngle(A, o.ladeo ?? 0); this.frentes.pon(p, A, S, o, k);
  }
  /** El golpe llega: un frente corto y muy vivo en el punto de contacto, y rayas finas de aire hacia donde empuja. */
  estalla(x: number, y: number, z: number, dir: number, sube: number, fuerte: boolean, color: Color3, k: number) {
    const f = fuerte ? 1 : .62, n = fuerte ? 16 : 8, eje = new V(Math.sin(dir), sube, Math.cos(dir)).normalize(), u = new V(Math.cos(dir), 0, -Math.sin(dir)), w = new V().crossVectors(eje, u), d = new V(), p = new V(x, y, z);
    this.onda(p, eje, recta({ avanza: 1.1 * f, r0: .08, r1: 1.15 * f, arco: 1.45, ancho: .4 * f, vida: .24, fuerza: 1.25 }), k);
    for (let i = 0; i < n; i++) {
      const an = i * 2.4 + Math.random() * .9, abre = .15 + .9 * Math.random() ** 1.2, larga = (.7 + 1.3 * Math.random() ** 2) * f * k;
      d.copy(eje).multiplyScalar(Math.cos(abre)).addScaledVector(u, Math.sin(abre) * Math.cos(an)).addScaledVector(w, Math.sin(abre) * Math.sin(an)); if (d.y < 0 && y - this.cota < .8) d.y *= -.4;
      this.agujas.pon(x + d.x * .25, y + d.y * .25, z + d.z * .25, d, larga, (.007 + .012 * Math.random() ** 2) * k, (fuerte ? .28 : .2) + Math.random() * .12, i % 3 === 0 ? color.cuerpo : color.luz, 0);
    }
  }
  /** una sola raya de aire, para el especial (especial.ts) */
  hilo(x: number, y: number, z: number, d: THREE.Vector3, largo: number, ancho: number, vida: number, color: string) { this.agujas.pon(x, y, z, d, largo, ancho, vida, color, 0); }
  limpia() { this.espera.length = 0; this.frentes.limpia(); this.agujas.limpia(); }
  paso() {
    for (let i = this.espera.length - 1; i >= 0; i--) {
      const { l, a, ondas, k } = this.espera[i]; if (l.ataque === a && l.tClip < a.golpes[0].desde) continue;
      this.espera.splice(i, 1); if (l.ataque === a) for (const o of ondas) this.lanza(l, o, k);
    }
    this.frentes.actualiza(); this.agujas.actualiza();
  }
  /** El puño o el pie deja unas rayas finas de aire mientras pega. */
  arde(l: Luchador, c: Camino, m: THREE.Matrix4, dtJuego: number, color: Color3, k: number) {
    if (l.tClip < c.desde || l.tClip > c.hasta || dtJuego <= 0) { this.brota = 0; return; }
    const x = (l.tClip - c.desde) / (c.hasta - c.desde) * (c.punta.length - 1), i = Math.min(c.punta.length - 2, Math.floor(x)), en = (j: number) => { const p = c.punta[j].clone(); if (c.otra) p.add(c.otra.punta[j]).multiplyScalar(.5); return p; };
    const a = en(i), b = en(i + 1), va = b.clone().sub(a); if (va.lengthSq() < 1e-7) return; va.transformDirection(m).negate(); a.lerp(b, x - i).applyMatrix4(m);
    for (this.brota += dtJuego * 90; this.brota >= 1; this.brota--) { const d = va.clone().add(new V(Math.random() - .5, Math.random() - .3, Math.random() - .5).multiplyScalar(.5)).normalize(); this.agujas.pon(a.x, a.y, a.z, d, (.3 + Math.random() * .5) * k, (.005 + Math.random() * .008) * k, .14 + Math.random() * .14, Math.random() < .5 ? color.luz : color.cuerpo, 0); }
  }
}

/** Frentes de onda. Todos se dibujan de una vez, sin coste medible. Lo caro es copiar la pantalla para deformar el fondo: se copia una vez por
    fotograma y solo mientras hay un frente grande. Los puños rápidos llevan la misma onda, que aclara el aire sin deformarlo. */
class Frentes {
  readonly malla: THREE.Mesh<THREE.InstancedBufferGeometry, THREE.ShaderMaterial>; private i = 0; private nuevos = 0; private ultimo = -99; /** hasta cuándo se deforma el fondo; infinito en la carga, para reservar entonces la copia */ private lente = Infinity; private a: THREE.InstancedBufferAttribute[]; private tiempo: { value: number };
  constructor(tiempo: { value: number }) {
    this.tiempo = tiempo; const L = 48, H = 3, g = new THREE.InstancedBufferGeometry(), p: number[] = [], idx: number[] = [];
    for (let j = 0; j <= H; j++) for (let i = 0; i <= L; i++) p.push(i / L, j / H, 0);
    for (let j = 0; j < H; j++) for (let i = 0; i < L; i++) { const a = j * (L + 1) + i, b = a + L + 1; idx.push(a, b, a + 1, b, b + 1, a + 1); }
    g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setIndex(idx); g.instanceCount = FRENTES;
    this.a = ['sitio', 'frente', 'lado', 'medida', 'forma'].map(n => { const x = new THREE.InstancedBufferAttribute(new Float32Array(FRENTES * 4), 4).setUsage(THREE.DynamicDrawUsage); g.setAttribute(n, x); return x; }); for (let i = 0; i < FRENTES; i++) this.a[0].setW(i, -99);
    const fondo = { value: new THREE.FramebufferTexture(1, 1) }, pantalla = { value: new THREE.Vector2(1, 1) }, mide = new THREE.Vector2(), hay = { value: 1 };
    this.malla = new THREE.Mesh(g, new THREE.ShaderMaterial({
      transparent: true, depthWrite: false, toneMapped: false, side: THREE.DoubleSide, uniforms: { t: tiempo, fondo, pantalla, hay },
      vertexShader: /* glsl */`attribute vec4 sitio,frente,lado,medida,forma; uniform float t; varying vec2 p; varying vec2 empuja; varying float x,semilla,fino,brio;
        void main(){ float e = t-sitio.w; x = e/forma.x; p = position.xy; semilla = lado.w; brio = forma.z; gl_Position = vec4(2.,2.,2.,1.); if(x < 0. || x > 1.) return;
          // sale disparado y se frena, como el aire
          float g = (1.-exp(-4.2*x))/.985, R = mix(medida.x,medida.y,g), an = (p.x-.5)*2.*frente.w, punta = pow(max(0.,sin(3.14159*p.x)),.75);
          R *= 1.+.012*sin(an*3.+semilla*40.)+.004*sin(an*17.+semilla*90.);
          vec3 radio = frente.xyz*cos(an)+lado.xyz*sin(an), q = sitio.xyz+radio*R; if(medida.z > 0.) q += frente.xyz*(medida.z*g-R);
          float w = medida.w*1.7*punta*(.40+.60*g); fino = forma.y/max(w,.001); q -= radio*p.y*w;
          vec4 v = viewMatrix*vec4(q,1.), a = projectionMatrix*v, b = projectionMatrix*(v+viewMatrix*vec4(radio*.2,0.)); vec2 s = b.xy/b.w-a.xy/a.w; empuja = s/max(length(s),.02); gl_Position = a; }`,
      fragmentShader: /* glsl */`uniform sampler2D fondo; uniform vec2 pantalla; uniform float hay; varying vec2 p; varying vec2 empuja; varying float x,semilla,fino,brio;
        float azar(float n){ return fract(sin(n*127.1+semilla*311.7)*43758.5453); }
        float hebra(float s){ float i = floor(s), f = fract(s); f = f*f*(3.-2.*f); return mix(azar(i),azar(i+1.),f); }
        float linea(float h, float en, float g){ float q = (h-en)/g; return exp(-q*q); }
        void main(){
          float punta = pow(max(0.,sin(3.14159*p.x)),.75), h = p.y, queda = 1.-x*x;
          float rota = hebra(p.x*11.)*.6+hebra(p.x*29.+7.)*.4, g = clamp(fino,.008,.09)*(.45+.75*punta);
          // la cresta: una línea fina y viva, más gruesa en el centro, que se rompe en hebras; detrás, un eco débil
          float luz = linea(h,.07,g)*smoothstep(-.1+x*.75,.22+x*.75,rota+punta*.25)*queda;
          luz += .42*linea(h,.24+.05*rota,g*.7)*smoothstep(.40+x*.3,.62+x*.3,hebra(p.x*17.+31.))*queda;
          // el aire arrastrado: rayas muy finas que la cresta deja atrás
          float raya = smoothstep(.62,.95,hebra(p.x*74.+13.))*(.4+.6*hebra(p.x*9.+51.)); luz += .50*raya*smoothstep(.05,.10,h)*pow(max(0.,1.-h*(1.1+.9*hebra(p.x*40.))),1.6)*(1.-x)*punta;
          luz = min(1.,luz*brio*smoothstep(0.,.25,punta)); vec3 hielo = mix(vec3(.95,1.,.99),vec3(.52,.92,.89),smoothstep(.15,.8,x)+.35*h);
          // aire comprimido: deforma el fondo con fuerza en el borde, lo aclara y deja detrás una vaguada más oscura
          float presion = smoothstep(0.,.06,h)*exp(-h*2.4)*(.8+.2*cos(h*15.))*smoothstep(1.,.7,h)*punta*pow(1.-x,.8)*min(1.,brio);
          if(hay < .5){ float a = max(luz,presion*.20); if(a < .008) discard; gl_FragColor = vec4(mix(vec3(.70,.82,.86),hielo,luz/a),a); return; }
          vec3 c = texture2D(fondo,gl_FragCoord.xy/pantalla-empuja*presion*(.85+.3*rota)*vec2(pantalla.y/pantalla.x,1.)*.052).rgb;
          c = c*(1.+.75*presion-.34*linea(h,.5,.22)*punta*(1.-x))+vec3(.05,.075,.08)*presion;
          float a = max(luz,smoothstep(0.,.05,h)*smoothstep(1.,.7,h)*smoothstep(0.,.3,punta)*smoothstep(1.,.7,x)); if(a < .008) discard;
          gl_FragColor = vec4(mix(c,hielo,luz),a); }`      // la copia de la pantalla ya lleva el color de salida
    })); this.malla.frustumCulled = false; this.malla.renderOrder = 8; this.malla.layers.set(CAPA_AIRE);
    this.malla.onBeforeRender = r => {
      if (r.getRenderTarget()) return; hay.value = tiempo.value <= this.lente ? 1 : 0; if (!hay.value) return; r.getDrawingBufferSize(mide);
      if (!mide.equals(pantalla.value)) { fondo.value.dispose(); fondo.value = new THREE.FramebufferTexture(mide.x, mide.y); fondo.value.minFilter = fondo.value.magFilter = THREE.LinearFilter; pantalla.value.copy(mide); }
      r.copyFramebufferToTexture(fondo.value);
    };
  }
  pon(p: THREE.Vector3, F: THREE.Vector3, S: THREE.Vector3, o: Onda, k: number) {
    const i = this.i = (this.i + 1) % FRENTES, [sitio, frente, lado, medida, forma] = this.a, t = this.tiempo.value + (o.tarde ?? 0), r = Math.sqrt(k);
    sitio.setXYZW(i, p.x, p.y, p.z, t); frente.setXYZW(i, F.x, F.y, F.z, o.arco); lado.setXYZW(i, S.x, S.y, S.z, Math.random()); medida.setXYZW(i, o.r0 * r, o.r1 * r, o.avanza * r, o.ancho * k); forma.setXYZW(i, o.vida, .017 * k, o.fuerza ?? 1, 0);
    this.nuevos = Math.min(FRENTES, this.nuevos + 1); this.ultimo = Math.max(this.ultimo, t + o.vida); if (o.r1 > 1.1) this.lente = Math.max(this.lente, t + o.vida);
  }
  limpia() { this.ultimo = this.lente = -99; }
  actualiza() { if (this.lente === Infinity) this.lente = -99; if (this.nuevos) { for (const a of this.a) actualizaInstancias(a, this.nuevos, (this.i + 1 - this.nuevos + FRENTES) % FRENTES); this.nuevos = 0; } this.malla.visible = this.tiempo.value <= this.ultimo; }
}

/** Trazos de pincel largos y afilados que salen disparados. La cola alcanza a la punta: no queda ninguna raya quieta. */
class Agujas {
  readonly malla: THREE.Mesh<THREE.InstancedBufferGeometry>; private i = 0; private nuevas = 0; private ultimo = -99; private a: THREE.InstancedBufferAttribute[]; private color = new THREE.Color(); private tiempo: { value: number };
  constructor(mapa: THREE.Texture, tiempo: { value: number }) {
    this.tiempo = tiempo; const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([0, -1, 0, 1, -1, 0, 1, 1, 0, 0, 1, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]); g.instanceCount = AGUJAS;
    this.a = ['sitio', 'hacia', 'tono', 'forma'].map(n => { const x = new THREE.InstancedBufferAttribute(new Float32Array(AGUJAS * 4), 4).setUsage(THREE.DynamicDrawUsage); g.setAttribute(n, x); return x; }); for (let i = 0; i < AGUJAS; i++) this.a[0].setW(i, -99);
    this.malla = new THREE.Mesh(g, new THREE.ShaderMaterial({
      transparent: true, depthWrite: false, toneMapped: false, side: THREE.DoubleSide, uniforms: { mapa: { value: mapa }, t: tiempo },
      vertexShader: /* glsl */`attribute vec4 sitio,hacia,tono,forma; uniform float t; varying vec2 p; varying vec3 c; varying float x,semilla;
        void main(){ float e = t-sitio.w; x = e/forma.y; p = position.xy; c = tono.rgb; semilla = tono.w; gl_Position = vec4(2.,2.,2.,1.); if(x < 0. || x > 1.) return;
          float cabeza = hacia.w*(1.-exp(-9.*x)), cola = hacia.w*.92*smoothstep(.05,1.,x); vec3 q = sitio.xyz+hacia.xyz*mix(cola,cabeza,position.x);
          vec4 v = viewMatrix*vec4(q,1.); vec2 s = (viewMatrix*vec4(hacia.xyz,0.)).xy; float l = length(s); s = l > .02 ? s/l : vec2(1.,0.);
          v.xy += vec2(-s.y,s.x)*position.y*forma.x*1.5; gl_Position = projectionMatrix*v; }`,
      fragmentShader: /* glsl */`uniform sampler2D mapa; varying vec2 p; varying vec3 c; varying float x,semilla; ${PINTA}
        void main(){ vec3 q = flujo(vec2(semilla+p.x*.55,.32+.30*(p.y+1.)*.5+semilla*.25),x*.8); float perfil = smoothstep(0.,.75,p.x)*smoothstep(1.,.72,p.x)*(1.-x*.55), lado = abs(p.y)/max(.02,perfil), hebra = q.r*.35+q.b*.75;
          // un nervio nítido y, a los lados, cerdas de pincel que se sueltan
          float a = max(1.-smoothstep(.10,.30,lado),smoothstep(.34+lado*.42+x*.3,.52+lado*.42+x*.3,hebra)*(1.-smoothstep(.8,1.,lado)))*(1.-smoothstep(.5,1.,x)); if(perfil < .02 || a < .01) discard;
          gl_FragColor = vec4(mix(c,vec3(1.35,1.4,1.38),(1.-smoothstep(.1,.6,x))*(1.-smoothstep(.1,.7,lado)*.75)),a);
          #include <colorspace_fragment>
        }`
    })); this.malla.frustumCulled = false; this.malla.renderOrder = 7;
  }
  pon(x: number, y: number, z: number, d: THREE.Vector3, largo: number, ancho: number, vida: number, color: string, espera: number) {
    const i = this.i = (this.i + 1) % AGUJAS, [sitio, hacia, tono, forma] = this.a, t = this.tiempo.value + espera; this.color.set(color); sitio.setXYZW(i, x, y, z, t); hacia.setXYZW(i, d.x, d.y, d.z, largo); tono.setXYZW(i, this.color.r, this.color.g, this.color.b, Math.random()); forma.setXYZW(i, ancho, vida, 0, 0);
    this.nuevas = Math.min(AGUJAS, this.nuevas + 1); this.ultimo = Math.max(this.ultimo, t + vida);
  }
  limpia() { this.ultimo = -99; }
  actualiza() { if (this.nuevas) { for (const a of this.a) actualizaInstancias(a, this.nuevas, (this.i + 1 - this.nuevas + AGUJAS) % AGUJAS); this.nuevas = 0; } this.malla.visible = this.tiempo.value <= this.ultimo; }
}
