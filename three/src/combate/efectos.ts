// Estelas, chispas, tinta y polvo. Ningún trazo es macizo: la estela nace nítida y se rompe en hilos con la pintura de
// public/efectos/estela-acero.jpg, 16 fotogramas de un flujo de aire simulado en Blender (blender/taller/estelas.py).
import { porEstilo } from './estilos';
import * as THREE from 'three';
import type { Camino } from './figura';
import { Impetu } from './impetu';
import { cuando } from './reglas';
import { actualizaInstancias } from './instancias';
import type { Ataque, Luchador } from './reglas';

const N = 56, FILO = .22;                                   // dónde está el filo dentro de cada fotograma, desde arriba
const RUIDO = /* glsl */`
  float azar(vec2 p){ p = fract(p*vec2(123.34,456.21)); p += dot(p,p+45.32); return fract(p.x*p.y); }
  float ruido(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.-2.*f); return mix(mix(azar(i),azar(i+vec2(1,0)),f.x),mix(azar(i+vec2(0,1)),azar(i+vec2(1,1)),f.x),f.y); }
  float nube(vec2 p){ return ruido(p)*.55+ruido(p*2.1+7.)*.3+ruido(p*4.3+3.)*.15; }`;

interface Estela { malla: THREE.Mesh<THREE.BufferGeometry, THREE.ShaderMaterial>; dueno?: Luchador; ataque?: Ataque; camino?: Camino; t: number; barre: boolean; viva: boolean }
export interface Color3 { tinta: string; cuerpo: string; luz: string }
export const COLORES: Record<string, Color3> = {
  ...porEstilo(({ color: [tinta, cuerpo, luz] }) => ({ tinta, cuerpo, luz })),
  guerrero: { tinta: '#04211f', cuerpo: '#19d3c3', luz: '#dcfffa' }, recluta: { tinta: '#1c0a06', cuerpo: '#d8622a', luz: '#ffe2bd' },
  veterano: { tinta: '#0d1512', cuerpo: '#7fae9c', luz: '#eefff6' }, campeon: { tinta: '#19030a', cuerpo: '#e0203a', luz: '#ffd9c9' },
  rai: { tinta: '#2a1405', cuerpo: '#f0a52c', luz: '#fff3cf' },
  xiake: { tinta: '#07070f', cuerpo: '#8d9bd0', luz: '#ffffff' },
  errante: { tinta: '#1c0c05', cuerpo: '#f07a36', luz: '#fff0cf' }, ren: { tinta: '#0d0720', cuerpo: '#7f52ff', luz: '#cdf5ff' }, kira: { tinta: '#1e0606', cuerpo: '#ff4a22', luz: '#ffdfa6' }, capitana: { tinta: '#8c0f26', cuerpo: '#ff7d12', luz: '#ffb03c' },
  kitsune: { tinta: '#08060a', cuerpo: '#c1121f', luz: '#fff4ee' },
  kurogane: { tinta: '#0b0c10', cuerpo: '#8d99a8', luz: '#ffe3dc' },
  verdugo: { tinta: '#2b0c04', cuerpo: '#ff7a1a', luz: '#ffe8a8' }
};

/** Quienes empujan aire también con el arma. De los que arden, qué salta de sus golpes: dos chispas, la llama y el humo que la sigue. */
const PROPIOS: Record<string, { chispa: [string, string]; llama: string; humo: string } | null> = {
  ...porEstilo(({ color: [humo, llama, luz] }) => ({ chispa: [llama, luz] as [string, string], llama, humo })),
  rai: null, xiake: null, errante: { chispa: ['#ff9440', '#ffd79a'], llama: '#ff8434', humo: '#2b1a13' }, ren: { chispa: ['#9a6bff', '#7fe9ff'], llama: '#7440f2', humo: '#130d26' }, kira: { chispa: ['#ff5426', '#ffc46e'], llama: '#ff4a1e', humo: '#2a0e0c' }, capitana: { chispa: ['#ffb545', '#fff0c4'], llama: '#ffa02c', humo: '#4a0d1a' }, verdugo: { chispa: ['#ff8a26', '#ffdf8a'], llama: '#ff7a1a', humo: '#1c1210' }
};

export class Efectos {
  readonly grupo = new THREE.Group(); private estelas: Estela[] = []; /** las chispas llevan su propio reloj: siguen volando aunque el golpe detenga la imagen */ private tiempo = { value: 0 }; private motas: Motas; private brumas: Motas;
  /** lo que lanzan puños y patadas más allá del cuerpo */ readonly impetu: Impetu; /** cuánto crecen sus efectos con la cámara lejos; 1 con la cámara a la espalda */ lejos = 1;
  constructor(mapa: THREE.Texture) {
    mapa.colorSpace = THREE.NoColorSpace; mapa.flipY = false; mapa.wrapS = THREE.RepeatWrapping; mapa.generateMipmaps = false; mapa.minFilter = THREE.LinearFilter;
    const idx: number[] = []; for (let i = 0; i < N - 1; i++) { const a = i * 2; idx.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); }
    for (let k = 0; k < 16; k++) {
      const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(N * 6), 3).setUsage(THREE.DynamicDrawUsage)); g.setAttribute('dato', new THREE.BufferAttribute(new Float32Array(N * 8), 4).setUsage(THREE.DynamicDrawUsage)); g.setIndex(idx);
      const m = new THREE.ShaderMaterial({
        transparent: true, depthWrite: false, side: THREE.DoubleSide, toneMapped: false,
        uniforms: { mapa: { value: mapa }, t: { value: 0 }, vida: { value: .5 }, tinta: { value: new THREE.Color() }, cuerpo: { value: new THREE.Color() }, luz: { value: new THREE.Color() } },
        vertexShader: /* glsl */`attribute vec4 dato; uniform float t; varying vec4 d; varying float edad;
          void main(){ d = dato; edad = t-dato.z; vec3 p = position; p.y += max(0.,edad-.1)*.28; gl_Position = projectionMatrix*modelViewMatrix*vec4(p,1.); }`,
        fragmentShader: /* glsl */`uniform sampler2D mapa; uniform float vida; uniform vec3 tinta,cuerpo,luz; varying vec4 d; varying float edad;
          vec3 cuadro(float f){ return texture2D(mapa,vec2(d.x,(clamp(d.y,.01,.99)+f)/16.)).rgb; }
          void main(){
            if(edad < 0.) discard; float x = edad/vida; if(x > 1.) discard;
            float f = pow(x,.8)*15., i = floor(f); vec3 q = mix(cuadro(i),cuadro(min(15.,i+1.)),f-i);
            // los extremos se afinan comiéndose el cuerpo por dentro, no con un corte recto
            float punta = max(.02,smoothstep(-.02,.46,d.w)*smoothstep(1.02,.66,d.w)), hondo = (d.y-${FILO})/${(1 - FILO).toFixed(2)};
            float a = q.r*(1.-smoothstep(punta*.55,punta,hondo))*smoothstep(0.,.10,d.w)*smoothstep(1.,.94,d.w); a = smoothstep(.10+x*.45,.42+x*.35,a)*(1.-smoothstep(.62,1.,x));
            a *= smoothstep(0.,.022,edad-max(0.,hondo)*.05);      // la cabeza acaba en punta: con la imagen detenida se veía un corte recto
            vec3 c = mix(tinta,cuerpo,smoothstep(.12,.55,q.b)); c = mix(c,luz,smoothstep(.62,.95,q.b)*(1.-x*.7)); c += vec3(1.5,1.45,1.35)*q.g*exp(-edad*13.);
            if(a < .01) discard; gl_FragColor = vec4(c,a*.94);
            #include <colorspace_fragment>
          }`
      });
      const malla = new THREE.Mesh(g, m); malla.frustumCulled = false; malla.visible = false; malla.matrixAutoUpdate = false; malla.renderOrder = 6; this.grupo.add(malla); this.estelas.push({ malla, t: 0, barre: false, viva: false });
    }
    this.motas = new Motas(420, this.tiempo, false); this.brumas = new Motas(190, this.tiempo, true); this.impetu = new Impetu(mapa, this.tiempo, (...a) => this.brumas.pon(...a)); this.grupo.add(this.brumas.malla, this.motas.malla, this.impetu.grupo);
  }
  corte(l: Luchador, camino: Camino, fuerte: boolean, color: Color3) {
    if (camino.otra && !camino.seco) this.corte(l, camino.otra, fuerte, color);
    if (camino.ancho && camino.principal) this.impetu.corte(l, this.lejos); else if (l.tipo in PROPIOS && fuerte) this.impetu.corte(l, this.lejos, camino);
    if (camino.seco) return;
    const e = this.estelas.find(x => !x.viva) ?? this.estelas.reduce((a, b) => a.t > b.t ? a : b), p = e.malla.geometry.attributes.position as THREE.BufferAttribute, d = e.malla.geometry.attributes.dato as THREE.BufferAttribute;
    const fuera = new THREE.Vector3(), v = new THREE.Vector3(), remate = l.nombreAtaque?.startsWith('remate') || l.nombreAtaque === 'rai_torbellino' /* pasa a la altura del yelmo: fina y breve, para no taparlo */, ancho = camino.ancho ? camino.ancho * .55 * Math.sqrt(this.lejos) : remate ? .4 : fuerte ? .84 : .62; const curva = l.ataque!.curva, t0 = cuando(curva, camino.desde); let largo = 0, total = 0; for (let i = 1; i < N; i++) total += camino.punta[i].distanceTo(camino.punta[i - 1]);
    for (let i = 0; i < N; i++) {
      const a = camino.mano[i], b = camino.punta[i]; fuera.subVectors(b, a).normalize(); if (i) largo += b.distanceTo(camino.punta[i - 1]); const nace = cuando(curva, camino.desde + (camino.hasta - camino.desde) * i / (N - 1)) - t0, s = largo / total, sobra = ancho * FILO / (1 - FILO);
      v.copy(b).addScaledVector(fuera, sobra); p.setXYZ(i * 2, v.x, v.y, v.z); v.copy(b).addScaledVector(fuera, -ancho); p.setXYZ(i * 2 + 1, v.x, v.y, v.z);
      const u = largo / (4 * ancho / (1 - FILO)); d.setXYZW(i * 2, u, 0, nace, s); d.setXYZW(i * 2 + 1, u, 1, nace, s);
    }
    p.needsUpdate = d.needsUpdate = true; const u = e.malla.material.uniforms; u.vida.value = remate ? .3 : fuerte ? .62 : camino.ancho ? .34 : .44; u.tinta.value.set(color.tinta); u.cuerpo.value.set(color.cuerpo); u.luz.value.set(color.luz);
    Object.assign(e, { dueno: l, ataque: l.ataque, camino, t: 0, barre: true, viva: true }); e.malla.visible = true;
  }
  limpia() { for (const e of this.estelas) e.viva = e.malla.visible = false; this.impetu.limpia(); }
  impacto(x: number, y: number, z: number, dir: number, fuerte: boolean, acero: boolean) {
    const n = fuerte ? 34 : 18;
    for (let i = 0; i < n; i++) { const a = dir + (Math.random() - .5) * (acero ? 3 : 1.5), v = 2 + Math.random() * (fuerte ? 10 : 7); this.motas.pon(x, y, z, Math.sin(a) * v, (Math.random() - .25) * v * .7, Math.cos(a) * v, .16 + Math.random() * .3, .012 + Math.random() * .016, acero || i % 3 === 0 ? '#ffd38a' : '#7d0a16', acero || i % 3 === 0 ? 1 : 0); }
    if (!acero) for (let i = 0; i < (fuerte ? 6 : 3); i++) { const a = dir + (Math.random() - .5) * 1.2, v = 1.6 + Math.random() * 3; this.brumas.pon(x, y + (Math.random() - .5) * .25, z, Math.sin(a) * v, .3 + Math.random() * .6, Math.cos(a) * v, .22 + Math.random() * .28, .10 + Math.random() * (fuerte ? .22 : .12), '#5a0813', .8); }
  }
  /** Puño o pie: sin acero ni sangre. Astillas del color de quien pega, y el aire que empuja sale en hilos por detrás del rival. */
  impactoSeco(x: number, y: number, z: number, dir: number, fuerte: boolean, color: Color3, sube = 0) {
    const g = this.lejos; this.impetu.estalla(x, y, z, dir, sube, fuerte, color, g);
    const n = fuerte ? 40 : 20, s = Math.sin(dir), c = Math.cos(dir);
    for (let i = 0; i < n; i++) { const a = dir + (Math.random() - .5) * (i % 3 ? 1.1 : 3.4), v = 2.4 + Math.random() * (fuerte ? 11 : 7); this.motas.pon(x, y, z, Math.sin(a) * v, (Math.random() - .42) * v * .8, Math.cos(a) * v, .14 + Math.random() * .28, (.012 + Math.random() * .017) * g, i % 3 ? color.cuerpo : color.luz, 1); }
    for (let i = 0; i < (fuerte ? 10 : 5); i++) { const a = Math.random() * 6.28, abre = .25 + Math.random() * .5, v = (fuerte ? 4.4 : 2.8) * (.5 + Math.random() * .7), l = Math.cos(a) * abre; this.brumas.pon(x, y, z, (s + c * l) * v, Math.sin(a) * abre * v, (c - s * l) * v, .20 + Math.random() * .26, (.07 + Math.random() * (fuerte ? .17 : .09)) * g, i % 3 ? '#cfe9ea' : color.cuerpo, i % 3 ? .42 : .5); }
  }
  /** El escudo de Rai: una losa de metal. Lluvia de chispas al rojo que cae y rebota, el frente de aire delante y un golpe de calor corto en el punto del choque. */
  impactoEscudo(x: number, y: number, z: number, dir: number, fuerte: boolean, color: Color3, sube = 0) {
    const g = this.lejos, s = Math.sin(dir), c = Math.cos(dir); this.impetu.estalla(x, y, z, dir, sube, fuerte, color, g);
    for (let i = 0; i < (fuerte ? 58 : 30); i++) { const larga = i % 4 === 0, a = dir + (Math.random() + Math.random() - 1) * (larga ? 1.0 : 1.9), v = (larga ? 6 : 2) + Math.random() * (fuerte ? 9 : 6); this.motas.pon(x, y + (Math.random() - .5) * .5, z, Math.sin(a) * v, (Math.random() - .22) * v * .75 + sube, Math.cos(a) * v, (larga ? .16 : .42) + Math.random() * .4, (.010 + Math.random() * .016) * g, i % 3 ? '#ff9a2e' : color.luz, 1); }
    // el calor del choque: nubes doradas cortas que salen hacia delante, abiertas como el canto del escudo
    for (let i = 0; i < (fuerte ? 9 : 5); i++) { const l = (Math.random() - .5) * 1.5, v = (fuerte ? 5 : 3.2) * (.5 + Math.random() * .7); this.brumas.pon(x + c * l * .22, y + (Math.random() - .5) * .55, z - s * l * .22, (s + c * l * .55) * v, (Math.random() - .3) * v * .45 + sube * 1.4, (c - s * l * .55) * v, .13 + Math.random() * .2, (.08 + Math.random() * (fuerte ? .18 : .10)) * g, i % 2 ? '#ffc257' : '#fff0c8', .62); }
    for (let i = 0; i < (fuerte ? 5 : 2); i++) { const a = dir + (Math.random() - .5) * 1.4, v = 1.4 + Math.random() * 2.4; this.brumas.pon(x, y, z, Math.sin(a) * v, .3 + Math.random() * .7, Math.cos(a) * v, .4 + Math.random() * .4, (.14 + Math.random() * .16) * g, '#8d7a66', .34); }
  }
  /** La espada ancha de Rai: el corte de siempre, y encima metal que salta. */
  impactoBronce(x: number, y: number, z: number, dir: number, fuerte: boolean, color: Color3) {
    const g = Math.sqrt(this.lejos); this.impacto(x, y, z, dir, fuerte, false);
    for (let i = 0; i < (fuerte ? 26 : 10); i++) { const a = dir + (Math.random() - .5) * 1.1, v = 4 + Math.random() * (fuerte ? 9 : 5); this.motas.pon(x, y, z, Math.sin(a) * v, (Math.random() - .3) * v * .6, Math.cos(a) * v, .24 + Math.random() * .4, (.010 + Math.random() * .015) * g, i % 3 ? color.cuerpo : color.luz, 1); }
  }
  /** Las palmas de Xiake: tinta que salta y se abre hacia delante, con luz de luna en el filo y unas gotas carmesí. */
  impactoTinta(x: number, y: number, z: number, dir: number, fuerte: boolean, color: Color3, sube = 0) {
    const g = this.lejos, s = Math.sin(dir), c = Math.cos(dir); this.impetu.estalla(x, y, z, dir, sube, fuerte, color, g);
    // las gotas gruesas: tinta que vuela en abanico y cae
    for (let i = 0; i < (fuerte ? 34 : 16); i++) { const a = dir + (Math.random() + Math.random() - 1) * 1.0, v = 2.6 + Math.random() * (fuerte ? 9 : 6); this.motas.pon(x, y + (Math.random() - .5) * .25, z, Math.sin(a) * v, (Math.random() - .25) * v * .6 + sube, Math.cos(a) * v, .30 + Math.random() * .4, (.013 + Math.random() * .024) * g, i % 5 ? '#0b0b14' : '#a3161c', 0); }
    for (let i = 0; i < (fuerte ? 26 : 12); i++) { const a = dir + (Math.random() - .5) * 1.5, v = 3 + Math.random() * (fuerte ? 10 : 7); this.motas.pon(x, y, z, Math.sin(a) * v, (Math.random() - .4) * v * .7 + sube * .5, Math.cos(a) * v, .12 + Math.random() * .24, (.011 + Math.random() * .015) * g, i % 3 ? color.luz : color.cuerpo, 1); }
    // y el velo de tinta, que nace oscuro y se deshace en gris
    for (let i = 0; i < (fuerte ? 12 : 6); i++) { const l = (Math.random() - .5) * 1.2, v = (fuerte ? 5.4 : 3.4) * (.45 + Math.random() * .75); this.brumas.pon(x + c * l * .15, y + (Math.random() - .5) * .3, z - s * l * .15, (s + c * l * .6) * v, (Math.random() - .35) * v * .4 + sube * 1.2, (c - s * l * .6) * v, .24 + Math.random() * .32, (.08 + Math.random() * (fuerte ? .20 : .11)) * g, i % 3 ? '#12121d' : '#dfe6f7', i % 3 ? .62 : .5); }
  }
  /** Su katana: el corte de siempre, y chispas de plata en la línea del tajo. */
  impactoLuna(x: number, y: number, z: number, dir: number, fuerte: boolean, color: Color3) {
    const g = Math.sqrt(this.lejos); this.impacto(x, y, z, dir, fuerte, false);
    for (let i = 0; i < (fuerte ? 28 : 11); i++) { const a = dir + (Math.random() - .5) * .8, v = 4 + Math.random() * (fuerte ? 10 : 6); this.motas.pon(x, y, z, Math.sin(a) * v, (Math.random() - .35) * v * .5, Math.cos(a) * v, .16 + Math.random() * .3, (.010 + Math.random() * .014) * g, i % 4 ? color.luz : '#e0303a', 1); }
    for (let i = 0; i < (fuerte ? 5 : 2); i++) { const a = dir + (Math.random() - .5) * .9, v = 2 + Math.random() * 3; this.brumas.pon(x, y + (Math.random() - .5) * .2, z, Math.sin(a) * v, .1 + Math.random() * .5, Math.cos(a) * v, .22 + Math.random() * .26, (.08 + Math.random() * .12) * g, '#12121d', .5); }
  }
  /** Ronin, Ren y Kira: el corte o el golpe de siempre, y encima su fuego. Las chispas suben un poco antes de apagarse y la llama sale hacia delante y se vuelve humo. */
  impactoFuego(x: number, y: number, z: number, dir: number, fuerte: boolean, tipo: string, cuerpo: boolean, sube = 0) {
    const c = PROPIOS[tipo]!, g = cuerpo ? this.lejos : Math.sqrt(this.lejos), s = Math.sin(dir), h = Math.cos(dir); if (cuerpo) this.impactoSeco(x, y, z, dir, fuerte, COLORES[tipo], sube); else this.impacto(x, y, z, dir, fuerte, false);
    for (let i = 0; i < (fuerte ? 28 : 12); i++) { const a = dir + (Math.random() + Math.random() - 1) * 1.1, v = 2.5 + Math.random() * (fuerte ? 9 : 6); this.motas.pon(x, y + (Math.random() - .5) * .25, z, Math.sin(a) * v, (Math.random() - .15) * v * .6 + sube, Math.cos(a) * v, .22 + Math.random() * .42, (.010 + Math.random() * .016) * g, c.chispa[i % 3 ? 0 : 1], 1); }
    for (let i = 0; i < (fuerte ? 9 : 4); i++) { const l = (Math.random() - .5) * 1.1, v = (fuerte ? 4.8 : 3) * (.4 + Math.random() * .7), humo = i % 3 === 2; this.brumas.pon(x + h * l * .15, y + (Math.random() - .5) * .3, z - s * l * .15, (s + h * l * .55) * v, .3 + Math.random() * .9 + sube, (h - s * l * .55) * v, (humo ? .34 : .16) + Math.random() * .24, (.07 + Math.random() * (fuerte ? .17 : .09)) * g, humo ? c.humo : i % 2 ? c.llama : c.chispa[1], humo ? .5 : .62); }
  }
  /** una brasa que sube del fuego, y un jirón de humo */
  brasa(x: number, y: number, z: number, vx: number, vy: number, vz: number, dura: number, talla: number, color: string) { this.motas.pon(x, y, z, vx, vy, vz, dura, talla, color, 1); }
  humo(x: number, y: number, z: number, vx: number, vy: number, vz: number, dura: number, talla: number, color: string, a: number) { this.brumas.pon(x, y, z, vx, vy, vz, dura, talla, color, a); }
  /** el puño o el pie que está pegando deja un reguero de luz */
  arde(l: Luchador, camino: Camino, m: THREE.Matrix4, dtJuego: number, color: Color3) { this.impetu.arde(l, camino, m, dtJuego, color, this.lejos); }
  polvo(x: number, z: number, cuanto = 5, altura = 0) { for (let i = 0; i < cuanto; i++) { const a = Math.random() * 6.28, v = .4 + Math.random() * 1.3; this.brumas.pon(x + Math.sin(a) * .15, altura + .08, z + Math.cos(a) * .15, Math.sin(a) * v, .25 + Math.random() * .4, Math.cos(a) * v, .5 + Math.random() * .5, .16 + Math.random() * .22, '#b7a58c', .42); } }
  /** Tajo contra el suelo: si la piedra está seca, chispas y polvo; si hay agua, casi todo lo pone la salpicadura. Astillas de luz a ras de losa, hilos de tierra que saltan y una polvareda baja que se abre hacia delante. */
  suelo(x: number, z: number, dir: number, fuerza: number, color: Color3, mojado: boolean, altura = 0) {
    const n = Math.round(16 + 26 * fuerza), abanico = (k: number) => dir + (Math.random() + Math.random() - 1) * k;
    for (let i = 0; i < (mojado ? n * .3 : n * 1.5); i++) { const a = abanico(2.2), v = (1.5 + Math.random() * 6) * (.6 + .4 * fuerza); this.motas.pon(x, altura + .08, z, Math.sin(a) * v, 1.2 + Math.random() * 6.2, Math.cos(a) * v, .28 + Math.random() * .5, .011 + Math.random() * .014, i % 5 ? '#ffb347' : color.cuerpo, 1); }
    for (let i = 0; i < n; i++) { const a = abanico(2.4), v = (.5 + Math.random() * 2.4) * fuerza; this.motas.pon(x + Math.sin(a) * .2, altura + .04, z + Math.cos(a) * .2, Math.sin(a) * v, 2 + Math.random() * 4.6 * fuerza, Math.cos(a) * v, .35 + Math.random() * .4, .012 + Math.random() * .022, i % 2 ? '#6d5a5c' : '#a08d80', 0); }
    // la polvareda corre a ras de suelo, y tres penachos suben por donde entró la hoja
    for (let i = 0; i < Math.round((7 + 9 * fuerza) * (mojado ? .4 : 1)); i++) { const a = abanico(3), v = (1.2 + Math.random() * 3.6) * fuerza; this.brumas.pon(x + Math.sin(a) * .2, altura + .1 + Math.random() * .08, z + Math.cos(a) * .2, Math.sin(a) * v, .15 + Math.random() * .5, Math.cos(a) * v, .6 + Math.random() * .8, .20 + Math.random() * .26, i % 3 ? '#a3928a' : '#7c6d74', .5); }
    for (let i = 0; i < 3; i++) this.brumas.pon(x + Math.sin(dir) * i * .22, altura + .15, z + Math.cos(dir) * i * .22, Math.sin(dir) * (.6 + i * .5), (3.4 - i * .7) * fuerza, Math.cos(dir) * (.6 + i * .5), .5 + Math.random() * .3, .16 + Math.random() * .1, '#b7a58c', .55);
  }
  paso(dt: number, dtJuego: number, quien: (l: Luchador) => THREE.Matrix4 | undefined) {
    this.tiempo.value += Math.max(dtJuego, dt * .55);
    this.motas.actualiza();
    this.brumas.actualiza();
    this.impetu.paso();
    for (const e of this.estelas) if (e.viva) {
      const l = e.dueno!, c = e.camino!; if (e.barre) { const f = quien(l); if (f) e.malla.matrix.copy(f); if (l.ataque && l.ataque === e.ataque && l.tClip < c.hasta) e.t = Math.max(e.t, l.t - cuando(e.ataque!.curva, c.desde)); else e.barre = false; }
      if (!e.barre) e.t += Math.max(dtJuego, dt * .55);      /* se deshace en hilos aunque el golpe detenga la imagen */ e.malla.material.uniforms.t.value = e.t; if (e.t > e.malla.material.uniforms.vida.value + cuando(e.ataque!.curva, c.hasta) - cuando(e.ataque!.curva, c.desde)) e.viva = e.malla.visible = false;
    }
  }
}

/** cota en la que rebotan las chispas: 0 salvo en el mundo abierto */
export const PISO = { value: 0 };
/** Partículas que mueve la tarjeta gráfica: chispas alargadas o bruma de tinta. */
class Motas {
  readonly malla: THREE.Mesh<THREE.InstancedBufferGeometry>; private i = 0; private sitio: THREE.InstancedBufferAttribute; private vel: THREE.InstancedBufferAttribute; private tono: THREE.InstancedBufferAttribute; private n: number; private tiempo: { value: number }; private color = new THREE.Color();
  private vida: THREE.InstancedBufferAttribute;
  private nuevas = 0;
  private hasta = 0;
  constructor(n: number, tiempo: { value: number }, bruma: boolean) {
    this.n = n; this.tiempo = tiempo; const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]);
    const a = (nombre: string, tam = 4) => { const x = new THREE.InstancedBufferAttribute(new Float32Array(n * tam), tam).setUsage(THREE.DynamicDrawUsage); g.setAttribute(nombre, x); return x; };
    this.sitio = a('sitio'); this.vel = a('vel'); this.tono = a('tono'); this.vida = a('dura', 1);
    g.instanceCount = n; for (let i = 0; i < n; i++) this.sitio.setW(i, -99);
    this.malla = new THREE.Mesh(g, new THREE.ShaderMaterial({
      transparent: true, depthWrite: false, toneMapped: false, side: THREE.DoubleSide, uniforms: { t: tiempo, piso: PISO },
      vertexShader: /* glsl */`attribute vec4 sitio,vel,tono; attribute float dura; uniform float t,piso; varying vec2 p; varying vec4 c; varying float x,semilla;
        void main(){ float e = t-sitio.w; x = e/dura; p = position.xy; c = tono; semilla = fract(sitio.x*7.3+sitio.w*3.1); gl_Position = vec4(2.,2.,2.,1.); if(x < 0. || x > 1.) return;
          float k = ${bruma ? '3.2' : '2.6'}, r = (1.-exp(-k*e))/k; vec3 q = sitio.xyz+vel.xyz*r; q.y ${bruma ? '+= e*.12' : '-= 4.2*e*e'}; ${bruma ? '' : 'q.y = max(q.y,piso+.02);'}
          vec4 v = viewMatrix*vec4(q,1.);
          ${bruma ? 'float g = vel.w*(.55+1.5*sqrt(x)); v.xy += position.xy*g;'
          : 'vec3 w = vel.xyz*exp(-k*e); w.y -= 8.4*e; vec2 s = (viewMatrix*vec4(w,0.)).xy; float l = length(s); s = l > .01 ? s/l : vec2(1.,0.); v.xy += s*position.x*(vel.w+min(.34,l*.028))+vec2(-s.y,s.x)*position.y*vel.w*(1.-x*.6);'}
          gl_Position = projectionMatrix*v; }`,
      fragmentShader: /* glsl */`varying vec2 p; varying vec4 c; varying float x,semilla; ${RUIDO}
        void main(){ ${bruma
          ? 'float n = nube(p*1.7+semilla*40.+vec2(0.,x*1.2)), r = length(p); float a = smoothstep(.22+x*.62,.50+x*.5,n+.42-r*.62)*smoothstep(1.,.7,r)*(1.-x*x); if(a < .01) discard; gl_FragColor = vec4(c.rgb*(.75+.6*n),a*c.a);'
          : 'float a = (1.-abs(p.x))*(1.-p.y*p.y); if(a < .12) discard; vec3 k = c.a > .5 ? mix(vec3(1.7,1.6,1.3),c.rgb*1.3,smoothstep(0.,.35,x)) : c.rgb; gl_FragColor = vec4(k,smoothstep(.1,.35,a)*(1.-x*x));'}
          #include <colorspace_fragment>
        }`
    })); this.malla.frustumCulled = false; this.malla.renderOrder = bruma ? 4 : 7;
  }
  pon(x: number, y: number, z: number, vx: number, vy: number, vz: number, dura: number, talla: number, color: string, a: number) {
    const i = this.i = (this.i + 1) % this.n; this.color.set(color); this.sitio.setXYZW(i, x, y, z, this.tiempo.value); this.vel.setXYZW(i, vx, vy, vz, talla); this.tono.setXYZW(i, this.color.r, this.color.g, this.color.b, a);
    this.vida.setX(i, dura);
    this.nuevas = Math.min(this.nuevas + 1, this.n);
    this.hasta = Math.max(this.hasta, i + 1);
  }
  actualiza() {
    if (this.nuevas) {
      const inicio = (this.i + 1 - this.nuevas + this.n) % this.n;
      actualizaInstancias(this.sitio, this.nuevas, inicio);
      actualizaInstancias(this.vel, this.nuevas, inicio);
      actualizaInstancias(this.tono, this.nuevas, inicio);
      actualizaInstancias(this.vida, this.nuevas, inicio);
      this.nuevas = 0;
    }
    // No mover partículas vivas: cambiaría el orden de las transparencias.
    const ahora = Math.fround(this.tiempo.value);
    while (this.hasta > 0) {
      const k = this.hasta - 1;
      if (ahora - this.sitio.getW(k) <= this.vida.getX(k) + .0001) break;
      this.hasta--;
    }
    this.malla.geometry.instanceCount = this.hasta;
    this.malla.visible = this.hasta > 0;
  }
}
