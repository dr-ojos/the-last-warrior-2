// La onda de choque de puños y patadas. En el contacto sale disparado un frente de presión en la dirección del golpe: una proa de aire que vuela
// hacia delante, se abre, dobla la imagen que tiene detrás y deja jirones a su espalda. Sale aunque el golpe no dé en nadie, y los grandes
// empujan además el polvo y el aire del suelo. Todo crece con la distancia de la cámara y sigue corriendo aunque el golpe detenga la imagen.
// El frente tiene volumen y rumbo: no se abre en redondo ni lleva contorno dibujado. Se ve por lo que deforma, y su cola se deshace.
import { DATOS, ESTILOS, PREFIJO } from './estilos';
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

/** Lo que empuja cada golpe: tamaño de su frente en metros y de dónde sale (altura y distancia al cuerpo). */
const GOLPES: Record<string, { talla: number; y: number; z: number; sube?: number }> = {
  ...Object.fromEntries(ESTILOS.flatMap(e => Object.entries(DATOS[e].aire).map(([n, [talla, y, z, sube]]) => [`${PREFIJO[e]}_${n}`, { talla, y, z, ...sube && { sube } }]))),
  puno1: { talla: 1.15, y: 1.38, z: .8 }, puno2: { talla: 1.35, y: 1.38, z: .85 }, puno3: { talla: 1.5, y: 1.35, z: .7, sube: .5 }, puno4: { talla: 1.95, y: 1.4, z: .8 },
  pie1: { talla: 1.9, y: 1.1, z: 1 }, pie2: { talla: 2.0, y: 1.4, z: .95 }, pie3: { talla: 2.5, y: 1.4, z: 1 }, tornado: { talla: 2.7, y: 1.4, z: 1 }, voladora: { talla: 2.9, y: 1.15, z: 1.1 },
  dragon: { talla: 2.7, y: 1.5, z: .6, sube: .7 }, barrido: { talla: 2.4, y: .25, z: .9 },
  // el escudo de Rai es ancho: empuja más aire que un puño. Los tajos que derriban también lo empujan
  rai_embate: { talla: 1.9, y: 1.3, z: .95 }, rai_canto: { talla: 2.0, y: 1.3, z: .85 }, rai_alzada: { talla: 2.1, y: 1.4, z: .7, sube: .6 }, rai_yunque: { talla: 2.6, y: .45, z: .95 }, rai_patada: { talla: 2.0, y: 1.1, z: 1 }, rai_circular: { talla: 2.3, y: 1.25, z: .95 },
  rai_torbellino: { talla: 2.3, y: 1.35, z: .9 }, rai_vuelo: { talla: 2.8, y: 1.5, z: .6, sube: .75 }, rai_carga: { talla: 3.1, y: 1.15, z: 1.15 }, rai_caida: { talla: 3.0, y: .45, z: 1 }, rai_sentencia: { talla: 2.4, y: 1.2, z: 1.1 },
  rai_estocada: { talla: 1.7, y: 1.35, z: 1.6 }, rai_lanza: { talla: 2.3, y: 1.35, z: 1.6 }, rai_siega: { talla: 2.0, y: .35, z: 1.2 },
  // Xiake: las palmas empujan más aire del que toca la mano
  xia_palma: { talla: 1.6, y: 1.32, z: .9 }, xia_manga: { talla: 1.5, y: 1.4, z: .8 }, xia_marea: { talla: 3.0, y: 1.3, z: 1.0 }, xia_grulla: { talla: 1.9, y: 1.25, z: 1 }, xia_abanico: { talla: 2.3, y: 1.45, z: .95 }, xia_escalera: { talla: 2.7, y: 1.5, z: .95, sube: .45 }, xia_vuelo: { talla: 2.8, y: 1.15, z: 1.1 },
  xia_garza: { talla: 1.7, y: 1.4, z: 1.6 }, xia_rafaga: { talla: 2.3, y: 1.35, z: 1.5 }, xia_junco: { talla: 1.9, y: .3, z: 1.2 }, xia_cascada: { talla: 2.3, y: 1.1, z: 1.2 }, xia_meteoro: { talla: 2.8, y: .4, z: .8 },
  // Ronin: pocos golpes y pesados
  err_pomo: { talla: 1.2, y: 1.35, z: .8 }, err_hombro: { talla: 1.7, y: 1.25, z: .8 }, err_rechazo: { talla: 2.4, y: 1.3, z: .95 }, err_empellon: { talla: 1.9, y: 1.1, z: 1 }, err_hacha: { talla: 2.4, y: 1.0, z: 1 }, err_barre: { talla: 2.4, y: .25, z: .9 }, err_embate: { talla: 2.9, y: 1.2, z: 1.1 },
  err_horizonte: { talla: 2.0, y: 1.25, z: 1.3 }, err_golondrina: { talla: 2.3, y: 1.4, z: 1.2, sube: .4 }, err_iai: { talla: 2.4, y: 1.2, z: 1.4 }, err_raiz: { talla: 1.9, y: .35, z: 1.3 }, err_derrumbe: { talla: 2.8, y: .5, z: 1.2 }, err_caida: { talla: 3.0, y: .4, z: 1 },
  // Ren: cortos y seguidos
  ren_pomo: { talla: 1.1, y: 1.35, z: .75 }, ren_codo: { talla: 1.4, y: 1.35, z: .7 }, ren_quiebro: { talla: 2.1, y: 1.3, z: .85 }, ren_patada: { talla: 1.8, y: 1.1, z: 1 }, ren_talon: { talla: 2.3, y: 1.4, z: .95 }, ren_tornado: { talla: 2.7, y: 1.4, z: 1 }, ren_vuelo: { talla: 2.8, y: 1.15, z: 1.1 },
  ren_rueca: { talla: 1.5, y: 1.3, z: 1.1 }, ren_doble: { talla: 1.9, y: .8, z: 1.2 }, ren_replica: { talla: 2.2, y: 1.35, z: 1.1, sube: .5 }, ren_tijera: { talla: 2.1, y: 1.25, z: 1.2 }, ren_ascenso: { talla: 2.3, y: 1.4, z: .8, sube: .7 }, ren_sombra: { talla: 2.3, y: 1.2, z: 1.3 }, ren_siega: { talla: 1.7, y: .35, z: 1.1 }, ren_guillotina: { talla: 2.5, y: .6, z: 1 }, ren_caida: { talla: 2.8, y: .4, z: .9 },
  // Kira: giros amplios
  kir_palma: { talla: 1.3, y: 1.3, z: .8 }, kir_codo: { talla: 1.4, y: 1.3, z: .7 }, kir_reves: { talla: 2.1, y: 1.35, z: .85 }, kir_patada: { talla: 1.8, y: 1.1, z: 1 }, kir_giro: { talla: 2.3, y: 1.35, z: .95 }, kir_luna: { talla: 2.6, y: 1.3, z: .8, sube: .7 }, kir_vuelo: { talla: 2.8, y: 1.15, z: 1.1 },
  kir_rosa: { talla: 1.7, y: 1.2, z: 1.2 }, kir_vals: { talla: 2.0, y: 1.2, z: 1.2 }, kir_torbellino: { talla: 2.2, y: 1.35, z: 1.2 }, kir_replica: { talla: 2.4, y: 1.25, z: 1.3 }, kir_aguijon: { talla: 2.1, y: 1.25, z: 1.7 }, kir_estela: { talla: 2.4, y: 1.2, z: 1.4 }, kir_cola: { talla: 1.9, y: .35, z: 1.2 }, kir_eclipse: { talla: 2.6, y: .6, z: 1.1 }, kir_caida: { talla: 2.9, y: .4, z: .9 },
  // La Capitana: el guantelete, el hombro y la bota empujan de frente
  cap_guantelete: { talla: 1.35, y: 1.3, z: .85 }, cap_guarda: { talla: 1.4, y: 1.35, z: .75 }, cap_hombro: { talla: 2.5, y: 1.15, z: .95 }, cap_bota: { talla: 2.0, y: 1.1, z: 1 }, cap_media: { talla: 2.2, y: 1.35, z: .95 }, cap_rodilla: { talla: 2.6, y: 1.2, z: .9, sube: .35 }, cap_carga: { talla: 3.0, y: 1.15, z: 1.1 },
  cap_lanzada: { talla: 1.9, y: 1.3, z: 1.6 }, cap_avance: { talla: 2.5, y: 1.25, z: 1.6 }, cap_rasante: { talla: 1.9, y: .35, z: 1.2 }, cap_sentencia: { talla: 2.7, y: .55, z: 1.1 }, cap_caida: { talla: 2.9, y: .4, z: 1 },
  // El Verdugo: el martillo y los cuernos desplazan todo el aire que tienen delante
  ver_siega: { talla: 2.1, y: 1.3, z: 1.3 }, ver_losa: { talla: 2.2, y: .5, z: 1.4 }, ver_garra: { talla: 1.8, y: 1.2, z: 1 }, ver_cornada: { talla: 1.6, y: 1.25, z: 1.1, sube: .12 }, ver_salto: { talla: 2.4, y: .45, z: 1.3 }, ver_juicio: { talla: 2.4, y: .5, z: 1.5 }, ver_fragua: { talla: 2.2, y: .5, z: 1.4 }, ver_molino: { talla: 2.1, y: 1.3, z: 1.4 }
};
/** Desde este tamaño el golpe empuja también el aire del suelo. */
const GRANDE = 1.8;
interface Ola { p: THREE.Vector3; hacia: THREE.Vector3; radio: number; /** metros que vuela hacia delante */ avanza: number; vida: number; fuerza: number; tarde?: number; /** altura del suelo, donde el frente se desvanece */ cota: number }
type Bruma = (x: number, y: number, z: number, vx: number, vy: number, vz: number, dura: number, talla: number, color: string, a: number) => void;

export class Impetu {
  readonly grupo = new THREE.Group(); /** dónde está la cámara */ readonly ojo = new V(); /** altura del suelo */ cota = 0;
  private olas: Olas; /** las que corren por el suelo */ private rasas: Olas; private agujas: Agujas; private brota = 0; private talla = 1.3; private ultimas: number[] = []; private espera: { l: Luchador; a: Ataque; k: number; /** instante del golpe */ desde: number }[] = []; private bruma: Bruma;
  constructor(mapa: THREE.Texture, tiempo: { value: number }, bruma: Bruma) { this.bruma = bruma; const vista: Vista = { fondo: { value: new THREE.FramebufferTexture(1, 1) }, pantalla: { value: new THREE.Vector2(1, 1) }, copiada: -1 }; this.rasas = new Olas(tiempo, vista, RASA, 8); this.olas = new Olas(tiempo, vista, PROA, 9); this.agujas = new Agujas(mapa, tiempo); this.grupo.add(this.agujas.malla, this.rasas.malla, this.olas.malla); }
  /** El golpe ha salido: su empujón espera al instante del contacto. `k`: cuánto crece por la distancia de la cámara */
  corte(l: Luchador, k: number, c?: Camino) { const g = GOLPES[l.nombreAtaque!]; if (g) { this.talla = g.talla; this.espera.push({ l, a: l.ataque!, k, desde: c ? c.desde + .09 : l.ataque!.golpes[0].desde }); } }
  /** Un frente suelto, para lo que no es un golpe de la tabla. */
  lanza(p: THREE.Vector3, hacia: THREE.Vector3, talla: number, k: number, fuerza = 1.1) { this.dispara(p, hacia, talla, Math.sqrt(k), fuerza); }
  private empuja(l: Luchador, k: number) {
    const g = GOLPES[l.nombreAtaque!], r = Math.sqrt(k), c = Math.cos(g.sube ?? 0), hacia = new V(Math.sin(l.giro) * c, Math.sin(g.sube ?? 0), Math.cos(l.giro) * c), p = new V(l.x + Math.sin(l.giro) * g.z, this.cota + l.y + g.y, l.z + Math.cos(l.giro) * g.z);
    this.ultimas = this.dispara(p, hacia, g.talla, r, .9);
  }
  /** Dos frentes seguidos hacia delante; el segundo, más corto, persigue al primero. */
  private dispara(p: THREE.Vector3, hacia: THREE.Vector3, R: number, r: number, fuerza: number) {
    const vida = .32 + R * .085; return [this.olas.pon({ p, hacia, radio: R * .74 * r, avanza: (.9 + R * 1.2) * r, vida, fuerza, cota: this.cota }), this.olas.pon({ p, hacia, radio: R * .46 * r, avanza: (.5 + R * .62) * r, vida: vida * .9, fuerza: fuerza * .75, tarde: .055, cota: this.cota })];
  }
  /** El golpe llega: el frente de presión, el aire y el polvo del suelo si es grande, y rayas de aire hacia donde empuja. */
  estalla(x: number, y: number, z: number, dir: number, sube: number, fuerte: boolean, color: Color3, k: number) {
    const r = Math.sqrt(k), R = this.talla * (fuerte ? 1.15 : 1), eje = new V(Math.sin(dir), Math.min(.8, sube), Math.cos(dir)).normalize(), p = new V(x, y, z), bajo = y - this.cota < .6, alta = this.ojo.y - y > .6 * this.ojo.distanceTo(p);
    this.ultimas.forEach(i => this.olas.apaga(i)); this.ultimas = []; this.espera.length = 0;      // si da en alguien, su frente sustituye al que ya había salido
    if (!bajo) this.dispara(p, eje, R, r, fuerte ? 1.25 : 1.05);
    if (R >= GRANDE) {
      if (bajo || !alta) this.rasas.pon({ p: new V(x, this.cota + .10, z), hacia: new V(Math.sin(dir), 0, Math.cos(dir)), radio: R * 1.15 * r, avanza: R * .9 * r, vida: .38 + R * .09, fuerza: 1, tarde: .03, cota: this.cota });      // desde la cámara alta se estorbarían
      for (let i = 0, n = Math.round(9 + R * 4); i < n; i++) {      // el polvo corre por el suelo detrás del frente
        const a = dir + (i / (n - 1) - .5) * 1.7 + (Math.random() - .5) * .25, v = R * (1.4 + Math.random() * 2.6) * r; this.bruma(x + Math.sin(a) * .35, this.cota + .08, z + Math.cos(a) * .35, Math.sin(a) * v, .12 + Math.random() * .4, Math.cos(a) * v, .4 + Math.random() * .45, (.12 + Math.random() * .18) * r, '#a89f9c', .34);
      }
    }
    const f = fuerte ? 1 : .62, n = fuerte ? 14 : 7, u = new V(Math.cos(dir), 0, -Math.sin(dir)), w = new V().crossVectors(eje, u), d = new V();
    for (let i = 0; i < n; i++) {
      const an = i * 2.4 + Math.random() * .9, abre = .06 + .55 * Math.random() ** 1.3, larga = (.7 + 1.3 * Math.random() ** 2) * f * k;
      d.copy(eje).multiplyScalar(Math.cos(abre)).addScaledVector(u, Math.sin(abre) * Math.cos(an)).addScaledVector(w, Math.sin(abre) * Math.sin(an)); if (d.y < 0 && y - this.cota < .8) d.y *= -.4;
      this.agujas.pon(x + d.x * .25, y + d.y * .25, z + d.z * .25, d, larga, (.007 + .012 * Math.random() ** 2) * k, (fuerte ? .28 : .2) + Math.random() * .12, i % 3 === 0 ? color.cuerpo : color.luz, 0);
    }
  }
  limpia() { this.espera.length = 0; this.olas.limpia(); this.rasas.limpia(); this.agujas.limpia(); }
  paso() {
    for (let i = this.espera.length - 1; i >= 0; i--) {
      const { l, a, k, desde } = this.espera[i]; if (l.ataque === a && l.tClip < desde) continue;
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
const RUIDO = /* glsl */`
        float azar(vec2 p){ return fract(sin(dot(p,vec2(127.1,311.7))+semilla*57.)*43758.5453); }
        float ruido(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.-2.*f); return mix(mix(azar(i),azar(i+vec2(1.,0.)),f.x),mix(azar(i+vec2(0.,1.)),azar(i+vec2(1.,1.)),f.x),f.y); }`;
const MIRA = /* glsl */`
        vec3 mira(vec2 m){ vec2 uv = gl_FragCoord.xy/pantalla; m *= vec2(pantalla.y/pantalla.x,1.); return vec3(texture2D(fondo,uv-m*1.045).r,texture2D(fondo,uv-m).g,texture2D(fondo,uv-m*.955).b); }`;
/** El frente que vuela: una proa abierta por detrás. `position.x` va de la punta (0) a la cola (1) y `position.y` da la vuelta al eje. */
const PROA = {
  lado: THREE.DoubleSide as THREE.Side,
  geometria() {
    const L = 14, A = 48, p: number[] = [], idx: number[] = [], g = new THREE.InstancedBufferGeometry(); for (let i = 0; i <= L; i++) for (let j = 0; j <= A; j++) p.push(i / L, j / A, 0);
    for (let i = 0; i < L; i++) for (let j = 0; j < A; j++) { const a = i * (A + 1) + j, b = a + A + 1; idx.push(a, b, a + 1, b, b + 1, a + 1); }
    g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setIndex(idx); return g;
  },
  vertexShader: /* glsl */`attribute vec4 sitio,hacia,medida,forma; uniform float t; varying vec2 vuelta; varying vec3 N,P; varying float u,alto,rota,tuerce; flat varying float x,tam,brio,semilla,fila;${RUIDO}
        void main(){ x = (t-sitio.w)/medida.z; u = position.x; vuelta = vec2(0.); N = P = vec3(0.); alto = rota = tuerce = tam = brio = semilla = fila = 0.; gl_Position = vec4(2.,2.,2.,1.); if(x < 0. || x > 1.) return;
          brio = medida.w; semilla = forma.x; float sale = (1.-exp(-2.6*x))/.9257, an = position.y*6.2831853, R = medida.x*(.22+.78*sale), fondoProa = R*(1.15+.5*sale);
          vec3 F = hacia.xyz, A = normalize(cross(F,abs(F.y) > .9 ? vec3(1.,0.,0.) : vec3(0.,1.,0.))), B = cross(A,F), E = A*cos(an)+B*sin(an); vuelta = vec2(cos(an),sin(an)); rota = ruido(vuelta*3.+7.)*.6+ruido(vuelta*7.+31.)*.4; tuerce = ruido(vuelta*2.+u*2.)*2.6;
          float w = max(u,.02), desvio = 1.+.10*sin(an*2.+semilla*40.)+.06*sin(an*5.+semilla*90.);                  // ni la proa es un círculo perfecto
          vec3 q = sitio.xyz+F*(medida.y*sale-fondoProa*u*u)+E*R*desvio*pow(u,.8);
          N = normalize((viewMatrix*vec4(F*(.8*R*pow(w,-.2))+E*2.*fondoProa*w,0.)).xyz); vec4 v = viewMatrix*vec4(q,1.); P = v.xyz; alto = q.y-forma.y;
          fila = smoothstep(.55,.92,abs(dot((viewMatrix*vec4(F,0.)).xyz,normalize((viewMatrix*vec4(sitio.xyz,1.)).xyz))));      // 1 cuando el golpe se aleja en la línea de la mirada
          tam = R*projectionMatrix[1][1]*.5/max(.5,-v.z); gl_Position = projectionMatrix*v; }`,
  fragmentShader: /* glsl */`uniform sampler2D fondo; uniform vec2 pantalla; varying vec2 vuelta; varying vec3 N,P; varying float u,alto,rota,tuerce; flat varying float x,tam,brio,semilla,fila;${RUIDO}${MIRA}
        void main(){
          float fuerza = brio*pow(1.-x,.85);
          if(fila < .5 && dot(N,P) > 0.) discard;      // solo la pared que mira a la cámara: las dos juntas hacían rejilla
          float orilla = smoothstep(1.,mix(.42+.45*rota-.25*x,.70+.25*rota,fila),u)*smoothstep(0.,.14,fuerza)*smoothstep(.02,.35,alto); if(orilla < .01) discard;      // la cola se deshace y al suelo llega sin corte
          vec3 n = normalize(N), v = normalize(-P); float canto = 1.-abs(dot(n,v)), lomo = smoothstep(.02,.55,canto)*smoothstep(1.,.35,u), aro = smoothstep(.12,.62,u)*smoothstep(1.,.72,u);
          lomo = mix(lomo,aro,fila);      // de canto, la proa; por detrás, el hueco que abre en el aire      // el aire se comprime donde la proa se ve de canto
          vec2 dir = n.xy/max(length(n.xy),.05); vec3 c = mira(dir*lomo*fuerza*mix((.75+.5*rota)*.46,.13,fila)*tam);
          float cara = pow(smoothstep(.22,.95,canto),1.5)*smoothstep(.95,.30,u), vacio = smoothstep(.02,.20,canto)*smoothstep(.60,.28,canto);
          cara = mix(cara,smoothstep(.40,.80,u)*smoothstep(1.,.82,u)*(.12+.38*rota),fila); vacio = mix(vacio,smoothstep(.02,.35,u)*smoothstep(.75,.40,u)*.7,fila); c = c*(1.+1.25*cara*fuerza-.45*vacio*fuerza)+vec3(.15,.21,.22)*cara*fuerza;
          // jirones que corren de la punta a la cola: dicen hacia dónde va
          float hilo = ruido(vuelta*mix(7.,12.,fila)+vec2(tuerce,u*2.6-x*6.))*.62+ruido(vuelta*mix(19.,31.,fila)+vec2(u*3.4-x*9.,tuerce*1.7))*.38;
          float jiron = smoothstep(.42+.24*x,.76+.14*x,hilo)*smoothstep(.10,.55,rota)*smoothstep(.02,.25,u)*(.45+.75*lomo)+.60*cara*(.55+.75*rota);
          gl_FragColor = vec4(mix(c,mix(vec3(.93,.99,1.),vec3(.62,.86,.88),x),min(.90,jiron*.85*min(1.2,fuerza))),orilla); }`
};
/** El aire que corre a ras de suelo, en abanico hacia delante. */
const RASA = {
  lado: THREE.DoubleSide as THREE.Side,
  geometria() { const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]); return g; },
  vertexShader: /* glsl */`attribute vec4 sitio,hacia,medida,forma; uniform float t; varying vec2 q; flat varying vec2 centro,rumbo; flat varying float x,abre,tam,brio,semilla;
        void main(){ x = (t-sitio.w)/medida.z; q = position.xy; gl_Position = vec4(2.,2.,2.,1.); centro = rumbo = vec2(0.); abre = tam = brio = semilla = 0.; if(x < 0. || x > 1.) return;
          abre = (1.-exp(-4.2*x))/.985; brio = medida.w; semilla = forma.x; rumbo = hacia.xz; vec3 c = sitio.xyz+hacia.xyz*medida.y*abre; vec4 k = projectionMatrix*viewMatrix*vec4(c,1.);
          centro = k.xy/k.w; tam = medida.x*projectionMatrix[1][1]*.5/k.w; gl_Position = projectionMatrix*viewMatrix*vec4(c+vec3(q.x,0.,q.y)*medida.x,1.); }`,
  fragmentShader: /* glsl */`uniform sampler2D fondo; uniform vec2 pantalla; varying vec2 q; flat varying vec2 centro,rumbo; flat varying float x,abre,tam,brio,semilla;${RUIDO}${MIRA}
        void main(){
          // La rugosidad y la dirección solo encogen el frente. Saltar el ruido
          // exterior antes de calcularlo, incluso mientras la ola está creciendo.
          float d = length(q); if(d > .93*abre+.00001) discard;
          vec2 n = q/max(d,.001); float fuerza = smoothstep(.05,.85,dot(n,rumbo))*brio*pow(1.-x,1.15); if(fuerza < .003) discard;      // solo hacia delante
          float borde = ruido(n*2.6+7.)*.6+ruido(n*7.+31.)*.4;                                                       // sobre el círculo unidad: sin costura
          float frente = .93*abre*(1.-.17*ruido(n*1.5+semilla*9.)-.025*borde), grosor = .13+.13*abre, s = (frente-d)/grosor; if(s < 0. || s > 2.2) discard;
          float orilla = smoothstep(0.,.05,s)*smoothstep(2.2,1.6,s)*smoothstep(0.,.12,fuerza); if(orilla < .01) discard;
          // un lomo de presión con la cara delantera casi vertical, y detrás la succión
          float lomo = s < 1. ? .5-.5*cos(6.28318*pow(s,.55)) : 0., vacio = s > .75 ? sin(3.14159*clamp((s-.75)/1.45,0.,1.)) : 0.;
          vec2 dir = (gl_FragCoord.xy/pantalla*2.-1.-centro)*vec2(pantalla.x/pantalla.y,1.); dir /= max(length(dir),.001); vec3 c = mira(dir*(lomo-.30*vacio)*fuerza*(.75+.5*borde)*tam*.17);
          float cara = smoothstep(0.,.10,s)*smoothstep(.55,.10,s); c = c*(1.+1.1*cara*fuerza-.45*vacio*fuerza)+vec3(.13,.19,.20)*cara*fuerza;
          float largo = .35+1.25*ruido(n*9.+3.), tuerce = ruido(q*5.+x*2.)*2.4, hilo = ruido(n*11.+vec2(d*7.-x*5.,tuerce))*.6+ruido(n*29.+vec2(tuerce,d*15.))*.4;
          float jiron = smoothstep(.34+.34*x,.74+.16*x,hilo)*smoothstep(0.,.05,s)*pow(max(0.,1.-s/largo),1.2)+.55*smoothstep(0.,.05,s)*smoothstep(.30,.05,s)*smoothstep(.25,.6,borde);
          gl_FragColor = vec4(mix(c,mix(vec3(.93,.99,1.),vec3(.68,.63,.62),x),min(.92,jiron*.60*min(1.2,fuerza))),orilla); }`
};
/** Los frentes de presión, todos los de una clase en una sola llamada. Leen una copia de la pantalla que se hace una vez por fotograma y solo
    mientras hay alguno vivo. El perfil de la ola del suelo, un solo lomo que empuja hacia fuera, viene del ShockWaveEffect de
    pmndrs/postprocessing (licencia Zlib, ver HERRAMIENTAS.md). */
class Olas {
  readonly malla: THREE.Mesh<THREE.InstancedBufferGeometry, THREE.ShaderMaterial>; private i = 0; private nuevos = 0; private ultimo = -99; private a: THREE.InstancedBufferAttribute[]; private tiempo: { value: number };
  constructor(tiempo: { value: number }, vista: Vista, clase: typeof PROA, orden: number) {
    this.tiempo = tiempo; const g = clase.geometria(); g.instanceCount = OLAS;
    this.a = ['sitio', 'hacia', 'medida', 'forma'].map(n => { const x = new THREE.InstancedBufferAttribute(new Float32Array(OLAS * 4), 4).setUsage(THREE.DynamicDrawUsage); g.setAttribute(n, x); return x; }); for (let i = 0; i < OLAS; i++) this.a[0].setW(i, -99);
    const { fondo, pantalla } = vista, mide = new THREE.Vector2();
    this.malla = new THREE.Mesh(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, toneMapped: false, side: clase.lado, uniforms: { t: tiempo, fondo, pantalla }, vertexShader: clase.vertexShader, fragmentShader: clase.fragmentShader }));      // la copia de la pantalla ya lleva el color de salida
    this.malla.frustumCulled = false; this.malla.renderOrder = orden; this.malla.layers.set(CAPA_AIRE);
    this.malla.onBeforeRender = r => {
      if (r.getRenderTarget() || vista.copiada === r.info.render.frame) return; vista.copiada = r.info.render.frame; r.getDrawingBufferSize(mide);
      if (!mide.equals(pantalla.value)) { fondo.value.dispose(); fondo.value = new THREE.FramebufferTexture(mide.x, mide.y); fondo.value.minFilter = fondo.value.magFilter = THREE.LinearFilter; pantalla.value.copy(mide); }
      r.copyFramebufferToTexture(fondo.value);
    };
  }
  pon(o: Ola) {
    const i = this.i = (this.i + 1) % OLAS, [sitio, hacia, medida, forma] = this.a, t = this.tiempo.value + (o.tarde ?? 0);
    sitio.setXYZW(i, o.p.x, o.p.y, o.p.z, t); hacia.setXYZW(i, o.hacia.x, o.hacia.y, o.hacia.z, 0); medida.setXYZW(i, o.radio, o.avanza, o.vida, o.fuerza); forma.setXYZW(i, Math.random(), o.cota, 0, 0);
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
