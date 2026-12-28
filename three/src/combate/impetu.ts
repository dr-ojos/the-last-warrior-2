// La onda de choque de puños y patadas. En el contacto nace una ola de presión que se abre muy deprisa, dobla la imagen que tiene detrás y arrastra
// aire desgarrado. El golpe lanza además un empujón hacia delante aunque no dé en nadie, y los grandes levantan otra ola por el suelo.
// Todo crece con la distancia de la cámara, y sigue corriendo aunque el golpe detenga la imagen.
// La ola no tiene contorno dibujado: se ve por lo que deforma, empuja más hacia donde va el golpe y su borde se rompe, para que no parezca un anillo.
import * as THREE from 'three';
import type { Color3 } from './efectos';
import type { Camino } from './figura';
import { actualizaInstancias } from './instancias';
import type { Ataque, Luchador } from './reglas';

/** la cámara principal ve esta capa y la del reflejo no: el agua no puede leer la pantalla */
export const CAPA_AIRE = 2;
const OLAS = 24, AGUJAS = 260, V = THREE.Vector3;
const PINTA = /* glsl */`
  vec3 cuadro(vec2 p, float f){ return texture2D(mapa,vec2(p.x,(clamp(p.y,.01,.99)+f)/16.)).rgb; }
  vec3 flujo(vec2 p, float x){ float f = pow(x,.8)*15., i = floor(f); return mix(cuadro(p,i),cuadro(p,min(15.,i+1.)),f-i); }`;

/** Lo que empuja cada golpe: radio de su ola en metros y de dónde sale (altura y distancia al cuerpo). */
const GOLPES: Record<string, { talla: number; y: number; z: number; sube?: number }> = {
  puno1: { talla: 1.15, y: 1.38, z: .8 }, puno2: { talla: 1.35, y: 1.38, z: .85 }, puno3: { talla: 1.5, y: 1.35, z: .7, sube: .9 }, puno4: { talla: 1.95, y: 1.4, z: .8 },
  pie1: { talla: 1.9, y: 1.1, z: 1 }, pie2: { talla: 2.0, y: 1.4, z: .95 }, pie3: { talla: 2.5, y: 1.4, z: 1 }, tornado: { talla: 2.7, y: 1.4, z: 1 }, voladora: { talla: 2.9, y: 1.15, z: 1.1 },
  dragon: { talla: 2.7, y: 1.5, z: .6, sube: 1.35 }, barrido: { talla: 2.4, y: .25, z: .9 }
};
/** Desde este radio el golpe levanta también una ola por el suelo. */
const GRANDE = 1.8;
interface Ola { p: THREE.Vector3; hacia: THREE.Vector3; /** 0 empuja a todos lados; 1, solo hacia delante */ rumbo: number; radio: number; avanza: number; vida: number; fuerza: number; tarde?: number }
type Bruma = (x: number, y: number, z: number, vx: number, vy: number, vz: number, dura: number, talla: number, color: string, a: number) => void;

export class Impetu {
  readonly grupo = new THREE.Group(); /** dónde está la cámara */ readonly ojo = new V(); /** altura del suelo */ cota = 0;
  private olas: Olas; /** las que corren por el suelo, por detrás de las piernas */ private rasas: Olas; private agujas: Agujas; private brota = 0; private talla = 1.3; private ultima = -1; private espera: { l: Luchador; a: Ataque; k: number }[] = []; private bruma: Bruma;
  constructor(mapa: THREE.Texture, tiempo: { value: number }, bruma: Bruma) { this.bruma = bruma; const vista: Vista = { fondo: { value: new THREE.FramebufferTexture(1, 1) }, pantalla: { value: new THREE.Vector2(1, 1) }, copiada: -1 }; this.rasas = new Olas(tiempo, vista, true); this.olas = new Olas(tiempo, vista, false); this.agujas = new Agujas(mapa, tiempo); this.grupo.add(this.agujas.malla, this.rasas.malla, this.olas.malla); }
  /** El golpe ha salido: su empujón espera al instante del contacto. `k`: cuánto crece por la distancia de la cámara */
  corte(l: Luchador, k: number) { const g = GOLPES[l.nombreAtaque!]; if (g) { this.talla = g.talla; this.espera.push({ l, a: l.ataque!, k }); } }
  private empuja(l: Luchador, k: number) {
    const g = GOLPES[l.nombreAtaque!], r = Math.sqrt(k), c = Math.cos(g.sube ?? 0), hacia = new V(Math.sin(l.giro) * c, Math.sin(g.sube ?? 0), Math.cos(l.giro) * c), p = new V(l.x + Math.sin(l.giro) * g.z, this.cota + l.y + g.y, l.z + Math.cos(l.giro) * g.z);
    this.ultima = this.olas.pon({ p, hacia, rumbo: 1, radio: g.talla * r, avanza: g.talla * .38 * r, vida: .24 + g.talla * .07, fuerza: .95 });
  }
  /** El golpe llega: la ola de presión, otra por el suelo si es grande (desde la cámara alta se estorbarían y queda una sola), y rayas de aire hacia donde empuja. */
  estalla(x: number, y: number, z: number, dir: number, sube: number, fuerte: boolean, color: Color3, k: number) {
    const r = Math.sqrt(k), R = this.talla * (fuerte ? 1.15 : 1), vida = .26 + R * .09, eje = new V(Math.sin(dir), sube, Math.cos(dir)).normalize(), p = new V(x, y, z), bajo = y - this.cota < .6, alta = this.ojo.y - y > .6 * this.ojo.distanceTo(p);
    this.olas.apaga(this.ultima); this.ultima = -1; this.espera.length = 0;      // si da en alguien, el estallido sustituye al empujón
    if (!bajo) this.olas.pon({ p, hacia: eje, rumbo: .45, radio: R * r, avanza: R * .28 * r, vida, fuerza: fuerte ? 1.2 : 1 });
    if (R >= GRANDE) {
      if (bajo || !alta) this.rasas.pon({ p: new V(x, this.cota + .10, z), hacia: new V(Math.sin(dir), 0, Math.cos(dir)), rumbo: .35, radio: R * 1.35 * r, avanza: 0, vida: vida * 1.25, fuerza: .85, tarde: .03 });
      for (let i = 0, n = Math.round(9 + R * 4); i < n; i++) {      // el polvo corre por el suelo por delante de la ola
        const a = dir + (i / n - .5) * 6.28 + Math.random() * .3, v = R * (1.6 + Math.random() * 1.5 + 1.2 * Math.max(0, Math.cos(a - dir))) * r; this.bruma(x + Math.sin(a) * .35, this.cota + .08, z + Math.cos(a) * .35, Math.sin(a) * v, .15 + Math.random() * .5, Math.cos(a) * v, .4 + Math.random() * .45, (.12 + Math.random() * .18) * r, '#a89f9c', .34);
      }
    }
    const f = fuerte ? 1 : .62, n = fuerte ? 14 : 7, u = new V(Math.cos(dir), 0, -Math.sin(dir)), w = new V().crossVectors(eje, u), d = new V();
    for (let i = 0; i < n; i++) {
      const an = i * 2.4 + Math.random() * .9, abre = .15 + .9 * Math.random() ** 1.2, larga = (.7 + 1.3 * Math.random() ** 2) * f * k;
      d.copy(eje).multiplyScalar(Math.cos(abre)).addScaledVector(u, Math.sin(abre) * Math.cos(an)).addScaledVector(w, Math.sin(abre) * Math.sin(an)); if (d.y < 0 && y - this.cota < .8) d.y *= -.4;
      this.agujas.pon(x + d.x * .25, y + d.y * .25, z + d.z * .25, d, larga, (.007 + .012 * Math.random() ** 2) * k, (fuerte ? .28 : .2) + Math.random() * .12, i % 3 === 0 ? color.cuerpo : color.luz, 0);
    }
  }
  /** una sola raya de aire, para el especial (especial.ts) */
  hilo(x: number, y: number, z: number, d: THREE.Vector3, largo: number, ancho: number, vida: number, color: string) { this.agujas.pon(x, y, z, d, largo, ancho, vida, color, 0); }
  limpia() { this.espera.length = 0; this.olas.limpia(); this.rasas.limpia(); this.agujas.limpia(); }
  paso() {
    for (let i = this.espera.length - 1; i >= 0; i--) {
      const { l, a, k } = this.espera[i]; if (l.ataque === a && l.tClip < a.golpes[0].desde) continue;
      this.espera.splice(i, 1); if (l.ataque === a) this.empuja(l, k);
    }
    this.olas.actualiza(); this.rasas.actualiza(); this.agujas.actualiza();
  }
  /** El puño o el pie deja unas rayas finas de aire mientras pega. */
  arde(l: Luchador, c: Camino, m: THREE.Matrix4, dtJuego: number, color: Color3, k: number) {
    if (l.tClip < c.desde || l.tClip > c.hasta || dtJuego <= 0) { this.brota = 0; return; }
    const x = (l.tClip - c.desde) / (c.hasta - c.desde) * (c.punta.length - 1), i = Math.min(c.punta.length - 2, Math.floor(x)), en = (j: number) => { const p = c.punta[j].clone(); if (c.otra) p.add(c.otra.punta[j]).multiplyScalar(.5); return p; };
    const a = en(i), b = en(i + 1), va = b.clone().sub(a); if (va.lengthSq() < 1e-7) return; va.transformDirection(m).negate(); a.lerp(b, x - i).applyMatrix4(m);
    for (this.brota += dtJuego * 90; this.brota >= 1; this.brota--) { const d = va.clone().add(new V(Math.random() - .5, Math.random() - .3, Math.random() - .5).multiplyScalar(.5)).normalize(); this.agujas.pon(a.x, a.y, a.z, d, (.3 + Math.random() * .5) * k, (.005 + Math.random() * .008) * k, .14 + Math.random() * .14, Math.random() < .5 ? color.luz : color.cuerpo, 0); }
  }
}

/** la copia de la pantalla, común a todas las olas, y el fotograma en que se hizo */
interface Vista { fondo: { value: THREE.FramebufferTexture }; pantalla: { value: THREE.Vector2 }; copiada: number }
/** Las olas de presión. Cada una es un cuadro que mira a la cámara (o que yace en el suelo) y calcula la onda en su interior.
    El perfil, un solo lomo que empuja hacia fuera, viene del ShockWaveEffect de pmndrs/postprocessing (licencia Zlib, ver HERRAMIENTAS.md).
    Leen una copia de la pantalla que se hace una vez por fotograma y solo mientras hay alguna viva. */
class Olas {
  readonly malla: THREE.Mesh<THREE.InstancedBufferGeometry, THREE.ShaderMaterial>; private i = 0; private nuevos = 0; private ultimo = -99; private a: THREE.InstancedBufferAttribute[]; private tiempo: { value: number };
  constructor(tiempo: { value: number }, vista: Vista, rasa: boolean) {
    this.tiempo = tiempo; const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]); g.instanceCount = OLAS;
    this.a = ['sitio', 'hacia', 'medida', 'forma'].map(n => { const x = new THREE.InstancedBufferAttribute(new Float32Array(OLAS * 4), 4).setUsage(THREE.DynamicDrawUsage); g.setAttribute(n, x); return x; }); for (let i = 0; i < OLAS; i++) this.a[0].setW(i, -99);
    const { fondo, pantalla } = vista, mide = new THREE.Vector2();
    this.malla = new THREE.Mesh(g, new THREE.ShaderMaterial({
      transparent: true, depthWrite: false, depthTest: rasa, toneMapped: false, side: THREE.DoubleSide, uniforms: { t: tiempo, fondo, pantalla, suelo: { value: rasa ? 1 : 0 } },      // las del aire van sin profundidad: al cortarse con el suelo dejarían un borde recto
      vertexShader: /* glsl */`attribute vec4 sitio,hacia,medida,forma; uniform float t,suelo; varying vec2 q; flat varying vec2 centro,rumbo; flat varying float x,abre,tam,brio,lado,semilla;
        void main(){ x = (t-sitio.w)/medida.z; q = position.xy; gl_Position = vec4(2.,2.,2.,1.); centro = rumbo = vec2(0.); abre = tam = brio = lado = semilla = 0.; if(x < 0. || x > 1.) return;
          abre = (1.-exp(-5.*x))/.9933; brio = medida.w; lado = hacia.w; semilla = forma.x;
          vec3 U = vec3(viewMatrix[0][0],viewMatrix[1][0],viewMatrix[2][0]), W = vec3(viewMatrix[0][1],viewMatrix[1][1],viewMatrix[2][1]); if(suelo > .5){ U = vec3(1.,0.,0.); W = vec3(0.,0.,1.); }
          rumbo = vec2(dot(hacia.xyz,U),dot(hacia.xyz,W)); vec3 c = sitio.xyz+hacia.xyz*medida.y*abre; vec4 k = projectionMatrix*viewMatrix*vec4(c,1.);
          centro = k.xy/k.w; tam = medida.x*projectionMatrix[1][1]*.5/k.w; gl_Position = projectionMatrix*viewMatrix*vec4(c+(U*q.x+W*q.y)*medida.x,1.); }`,
      fragmentShader: /* glsl */`uniform sampler2D fondo; uniform vec2 pantalla; uniform float suelo; varying vec2 q; flat varying vec2 centro,rumbo; flat varying float x,abre,tam,brio,lado,semilla;
        float azar(vec2 p){ return fract(sin(dot(p,vec2(127.1,311.7))+semilla*57.)*43758.5453); }
        float ruido(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.-2.*f); return mix(mix(azar(i),azar(i+vec2(1.,0.)),f.x),mix(azar(i+vec2(0.,1.)),azar(i+vec2(1.,1.)),f.x),f.y); }
        void main(){
          // La rugosidad y la dirección solo encogen el frente. Saltar el ruido
          // exterior antes de calcularlo, incluso mientras la ola está creciendo.
          float d = length(q); if(d > .93*abre+.00001) discard;
          vec2 n = q/max(d,.001); float queda = pow(1.-x,1.15);
          float a = dot(n,rumbo), manda = mix(1.,smoothstep(-.25,.85,a),lado);                                      // más fuerza hacia donde va el golpe
          float borde = ruido(n*2.6+7.)*.6+ruido(n*7.+31.)*.4;                                                       // sobre el círculo unidad: sin costura
          float frente = .93*abre*(1.-.17*ruido(n*1.5+semilla*9.)-.025*borde)*mix(1.,.80+.20*manda,lado), grosor = .13+.13*abre, s = (frente-d)/grosor; if(s < 0. || s > 2.2) discard;
          // un lomo de presión con la cara delantera casi vertical, y detrás la succión
          float fuerza = manda*brio*queda;
          float orilla = smoothstep(0.,.05,s)*smoothstep(2.2,1.6,s)*smoothstep(0.,.12,fuerza); if(orilla < .01) discard;
          float lomo = s < 1. ? .5-.5*cos(6.28318*pow(s,.55)) : 0., vacio = s > .75 ? sin(3.14159*clamp((s-.75)/1.45,0.,1.)) : 0.;
          vec2 dir = (gl_FragCoord.xy/pantalla*2.-1.-centro)*vec2(pantalla.x/pantalla.y,1.); dir /= max(length(dir),.001);
          vec2 mueve = dir*(lomo-.30*vacio)*fuerza*(.75+.5*borde)*tam*.17*vec2(pantalla.y/pantalla.x,1.), uv = gl_FragCoord.xy/pantalla;
          vec3 c = vec3(texture2D(fondo,uv-mueve*1.045).r,texture2D(fondo,uv-mueve).g,texture2D(fondo,uv-mueve*.955).b);
          // el aire comprimido coge luz en la cara y deja sombra detrás
          float cara = smoothstep(0.,.10,s)*smoothstep(.55,.10,s); c = c*(1.+1.1*cara*fuerza-.45*vacio*fuerza)+vec3(.13,.19,.20)*cara*fuerza;
          // jirones: aire desgarrado que corre hacia fuera, más roto cuanto más viejo
          float largo = .35+1.25*ruido(n*9.+3.), tuerce = ruido(q*5.+x*2.)*2.4, hilo = ruido(n*11.+vec2(d*7.-x*5.,tuerce))*.6+ruido(n*29.+vec2(tuerce,d*15.))*.4;
          float jiron = smoothstep(.34+.34*x,.74+.16*x,hilo)*smoothstep(0.,.05,s)*pow(max(0.,1.-s/largo),1.2)+.55*smoothstep(0.,.05,s)*smoothstep(.30,.05,s)*smoothstep(.25,.6,borde);
          vec3 tono = mix(vec3(.93,.99,1.),suelo > .5 ? vec3(.68,.63,.62) : vec3(.62,.86,.88),x); float vela = min(.92,jiron*(.85-.30*suelo)*min(1.2,fuerza)*1.1);
          gl_FragColor = vec4(mix(c,tono,vela),orilla); }`      // la copia de la pantalla ya lleva el color de salida
    })); this.malla.frustumCulled = false; this.malla.renderOrder = rasa ? 8 : 9; this.malla.layers.set(CAPA_AIRE);
    this.malla.onBeforeRender = r => {
      if (r.getRenderTarget() || vista.copiada === r.info.render.frame) return; vista.copiada = r.info.render.frame; r.getDrawingBufferSize(mide);
      if (!mide.equals(pantalla.value)) { fondo.value.dispose(); fondo.value = new THREE.FramebufferTexture(mide.x, mide.y); fondo.value.minFilter = fondo.value.magFilter = THREE.LinearFilter; pantalla.value.copy(mide); }
      r.copyFramebufferToTexture(fondo.value);
    };
  }
  pon(o: Ola) {
    const i = this.i = (this.i + 1) % OLAS, [sitio, hacia, medida, forma] = this.a, t = this.tiempo.value + (o.tarde ?? 0);
    sitio.setXYZW(i, o.p.x, o.p.y, o.p.z, t); hacia.setXYZW(i, o.hacia.x, o.hacia.y, o.hacia.z, o.rumbo); medida.setXYZW(i, o.radio, o.avanza, o.vida, o.fuerza); forma.setXYZW(i, Math.random(), 0, 0, 0);
    this.nuevos = Math.min(OLAS, this.nuevos + 1); this.ultimo = Math.max(this.ultimo, t + o.vida); return i;
  }
  apaga(i: number) { if (i < 0) return; this.a[0].setW(i, -99); this.nuevos = Math.max(this.nuevos, (this.i - i + OLAS) % OLAS + 1); }
  limpia() { this.ultimo = -99; }
  actualiza() { if (this.nuevos) { for (const a of this.a) actualizaInstancias(a, this.nuevos, (this.i + 1 - this.nuevos + OLAS) % OLAS); this.nuevos = 0; } this.malla.visible = this.tiempo.value <= this.ultimo; }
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
