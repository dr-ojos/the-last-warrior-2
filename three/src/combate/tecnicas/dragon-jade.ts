// «Dragón de Jade», el especial de la lanza. Da con el asta en la losa y de la piedra sale un dragón que se le enrosca; cada lanzada lo manda contra un
// rival, y la última lo hace subir al cielo y caer de cabeza sobre todos. El cuerpo sigue de verdad el camino de la cabeza, como una serpiente.
// La cabeza y las garras están esculpidas al cargar (esculpe.ts); el tronco es un tubo con escamas, cresta y vientre de placas.
import * as THREE from 'three';
import { Forma } from '../cataclismo';
import type { Figura } from '../figura';
import type { Cruce, Especial, Partida } from '../reglas';
import { bola, cadena, esculpe, funde, huso, resta, type Campo } from './esculpe';
import { entre, materia, monta, suave, V, type Medio, type Paleta, type Tecnica, type Toma, type V3 } from './materia';

const N = 64, LARGO = 9.5, GRUESO = .27;
type P3 = [number, number, number];
/** La cabeza mira a +Z. Se esculpe media y se repite al otro lado. */
function cabeza() {
  const hueso: Campo[] = [bola([0, .10, -.16], [.25, .20, .32]), huso([0, .07, .08], [0, .005, .56], .185, .125), bola([.10, -.015, .56], [.085, .075, .11]), bola([.19, -.03, -.02], [.12, .13, .18]), huso([0, .02, -.30], [0, -.06, -.62], .22, .25)];
  const canto: Campo[] = [...cadena([[.07, .19, .30], [.17, .27, .10], [.27, .30, -.14]] as P3[], [.035, .062, .02]), bola([.075, .085, .62], [.055, .05, .06]), ...cadena([[.05, .16, .52], [.04, .20, .36], [.05, .21, .20]] as P3[], [.03, .035, .03]), ...cadena([[.14, -.045, .60], [.17, -.055, .34], [.20, -.05, .10]] as P3[], [.030, .034, .03])];
  const mandibula: Campo[] = [...cadena([[.13, -.13, -.12], [.13, -.28, .16], [.05, -.36, .47]] as P3[], [.10, .075, .06]), huso([0, -.30, .20], [0, -.365, .48], .085, .065)];
  const colmillo = (a: P3, b: P3, r: number) => huso(a, b, r, .004), dientes: Campo[] = [colmillo([.115, -.06, .60], [.125, -.23, .635], .032), colmillo([.05, -.07, .655], [.05, -.15, .68], .022), colmillo([.15, -.07, .46], [.155, -.16, .47], .024), colmillo([.165, -.07, .34], [.17, -.14, .345], .021), colmillo([.17, -.07, .22], [.175, -.13, .22], .02), colmillo([.075, -.34, .50], [.085, -.19, .545], .028), colmillo([.10, -.32, .38], [.11, -.23, .39], .021), colmillo([.12, -.30, .27], [.125, -.21, .275], .02)];
  const cuerno: Campo[] = [...cadena([[.12, .24, -.14], [.20, .40, -.34], [.24, .49, -.62], [.31, .64, -.86]] as P3[], [.058, .046, .034, .008]), huso([.215, .435, -.42], [.36, .60, -.50], .034, .006), huso([.235, .48, -.58], [.16, .64, -.70], .028, .006)];
  const melena: Campo[] = []; for (let i = 0; i < 6; i++) { const a = -.95 + i * .47, s = Math.cos(a), c = Math.sin(a), l = .52 + .20 * ((i * .37) % 1); melena.push(...cadena([[s * .22, c * .20 + .02, -.26], [s * .40, c * .36 + .02, -.44 - l * .3], [s * .43, c * .42 + .05, -.52 - l]] as P3[], [.088, .068, .006])); }
  melena.push(...cadena([[0, .24, -.22], [0, .43, -.50], [0, .46, -.95]] as P3[], [.09, .07, .006]), ...cadena([[.0, -.37, .44], [.0, -.50, .40], [.0, -.58, .22]] as P3[], [.055, .045, .005]), ...cadena([[.17, -.14, -.02], [.27, -.28, -.16], [.30, -.32, -.42]] as P3[], [.07, .055, .005]));
  const bigote = cadena([[.12, .02, .62], [.32, .10, .66], [.50, .10, .40], [.58, -.02, .02], [.54, -.05, -.38]] as P3[], [.030, .025, .021, .017, .009]), cuenca = bola([.185, .175, .155], [.055, .048, .085]), ojo = bola([.165, .165, .150], [.055, .045, .062]), fauces = huso([0, -.14, .10], [0, -.19, .62], .075, .09), nariz = bola([.085, .10, .675], [.022, .022, .03]);
  const todo = (l: Campo[], d: number, k: number, x: number, y: number, z: number) => { for (const c of l) d = funde(d, c(x, y, z), k); return d; };
  const f: Campo = (x, y, z) => { let d = todo(hueso, 9, .09, x, y, z); d = todo(canto, d, .035, x, y, z); d = funde(d, todo(mandibula, 9, .05, x, y, z), .05); d = resta(d, fauces(x, y, z), .04); d = resta(d, cuenca(x, y, z), .03); d = resta(d, nariz(x, y, z), .02); d = todo(melena, d, .035, x, y, z); d = Math.min(d, ojo(x, y, z)); d = todo(cuerno, d, .02, x, y, z); d = todo(dientes, d, .008, x, y, z); return todo(bigote, d, .02, x, y, z); };
  return esculpe(f, [0, -.64, -1.32], [.64, .72, .78], .0235, true);
}
/** Una pata delantera con cuatro garras: nace en el costado y va hacia atrás, recogida. */
function garra() {
  const c: Campo[] = [bola([.02, .02, 0], [.13, .16, .19]), ...cadena([[.05, -.02, .02], [.20, -.18, -.16], [.27, -.36, .06]] as P3[], [.115, .085, .065]), bola([.28, -.40, .11], [.085, .055, .09])], u: Campo[] = [];
  for (const [x, z] of [[.18, .30], [.27, .35], [.36, .30], [.34, -.06]]) { const m: P3 = [entre(.28, x, .6), -.385, entre(.11, z, .6)]; c.push(...cadena([[.28, -.40, .11], m, [x, -.44, z]] as P3[], [.045, .04, .032])); u.push(...cadena([[x, -.44, z], [x + (x - .28) * .25, -.47, z + (z - .11) * .28], [x + (x - .28) * .35, -.56, z + (z - .11) * .38]] as P3[], [.032, .026, .004])); }
  return esculpe((x, y, z) => { let d = 9; for (const q of c) d = funde(d, q(x, y, z), .05); for (const q of u) d = funde(d, q(x, y, z), .012); return d; }, [-.16, -.62, -.34], [.52, .24, .50], .027);
}
/** El cuerpo entero, dicho por el sitio que ocupa a lo largo (s, de 0 en el cuello a 1 en la cola) y por lo que se aparta del eje. */
function tronco() {
  const P: number[] = [], M: number[] = [], Q: number[] = [], I: number[] = [], A = 132, L = 18, radio = (s: number) => GRUESO * (.82 + .30 * suave(s / .22) - .06 * s) * (1 - suave((s - .30) / .70) * .93) * (s > .985 ? .3 : 1);      // clase: 0 escamas, 1 cresta, 2 garras
  for (let i = 0; i <= A; i++) for (let j = 0; j <= L; j++) { const s = i / A, a = j / L * Math.PI * 2, r = radio(s); P.push(Math.sin(a) * r * .94, Math.cos(a) * r, 0); M.push(s, j / L, 0); Q.push(Math.sin(a), Math.cos(a), .0); } for (let i = 0; i < A; i++) for (let j = 0; j < L; j++) { const a = i * (L + 1) + j, b = a + 1, c = a + L + 1, d = c + 1; I.push(a, c, b, b, c, d); }
  for (let i = 0; i < 58; i++) {      // la cresta: aletas curvas hacia la cola, más altas en el lomo; las últimas hacen el penacho
    const s = .012 + i / 58 * .972, cola = suave((s - .86) / .12), h = (.13 + .13 * Math.sin(Math.min(1, s / .5) * Math.PI * .8)) * (1 - .55 * s) + cola * .34, r = radio(s) * .86, g = .034 * (1 - .6 * s), b = P.length / 3, z = [.050, -.085, -.17 - cola * .30], Y = [r, r, r + h];
    for (const l of [-1, 1]) { P.push(l * g, Y[0], z[0], l * g, Y[1], z[1], l * .003, Y[2], z[2]); M.push(s, 0, 1, s, 0, 1, s, 1, 1); Q.push(l, .15, 0, l, .15, 0, l, .3, 0); } I.push(b, b + 1, b + 2, b + 3, b + 5, b + 4, b, b + 2, b + 5, b, b + 5, b + 3, b + 1, b + 4, b + 5, b + 1, b + 5, b + 2);
    if (cola > .2) for (const l of [-1, 1]) { const e = P.length / 3; P.push(l * r * .5, 0, .04, l * r * .5, 0, -.09, l * (r + h * .75), .02, -.26 - cola * .24); M.push(s, 0, 1, s, 0, 1, s, 1, 1); Q.push(0, 1, 0, 0, 1, 0, 0, 1, 0); I.push(e, e + 1, e + 2, e, e + 2, e + 1); }
  }
  const pata = garra(), p = pata.attributes.position, n = pata.attributes.normal, X = pata.index!; for (const [s, l] of [[.17, 1], [.17, -1], [.47, 1], [.47, -1]]) { const b = P.length / 3, r = radio(s) * .74; for (let i = 0; i < p.count; i++) { P.push(l * (p.getX(i) + r), p.getY(i) - .05, p.getZ(i)); M.push(s, 0, 2); Q.push(l * n.getX(i), n.getY(i), n.getZ(i)); } for (let i = 0; i < X.count; i += 3) { const [u, v, w] = [X.getX(i), X.getX(i + 1), X.getX(i + 2)]; if (l > 0) I.push(b + u, b + v, b + w); else I.push(b + u, b + w, b + v); } }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(Q, 3)); g.setAttribute('donde', new THREE.Float32BufferAttribute(M, 3)); g.setIndex(I); return g;
}
/** Jade: verde hondo en la sombra, claro donde da la luz, y el canto encendido. Se deshace de la cola a la cabeza. */
const JADE = /* glsl */`uniform float x,cota; varying float alto; varying float ese; vec3 jade(float tono, float canto){ vec3 k = mix(tinta*1.5,cuerpo*.36,smoothstep(.36,.41,tono)); k = mix(k,cuerpo*.70,smoothstep(.62,.67,tono)); k = mix(k,mix(cuerpo,brillo,.45),smoothstep(.93,.98,tono)); return k+brillo*canto*.34; }
  float queda(vec3 p){ return ruido(p*2.6)*.6+ruido(p*7.)*.4-clamp(x*2.1-(1.-ese)*1.0,0.,1.)*1.10+.05; }`;

export class Dragon implements Tecnica {
  readonly grupo = new THREE.Group(); private malla: THREE.Mesh<THREE.BufferGeometry, THREE.ShaderMaterial>; private testa: THREE.Mesh<THREE.BufferGeometry, THREE.ShaderMaterial>; private m: Medio;
  private camino: { p: V3; l: number }[] = []; private puntos = Array.from({ length: N }, () => new THREE.Vector4()); private altos = Array.from({ length: N }, () => new V(0, 1, 0)); private viva = false; private tras = -1; private cota = 0; private k = 1; private tramo?: { a: V3; va: V3; b: V3; vb: V3; t: number; dura: number }; private cab = new V(); private vel = new V(0, 1, 0); private p = new V(); private d = new V(); private w = new V(); private u = new V(); private mat = new THREE.Matrix4(); private base = { x: 0, z: 0, giro: 0 }; private pega: { t: number; x: number; z: number; dir: number; k: number }[] = [];
  constructor(m: Medio, color: Paleta) {
    this.m = m; const comun = { x: { value: 0 }, cota: { value: 0 } };
    this.malla = monta(new THREE.Mesh(tronco(), materia({
      color, tiempo: m.tiempo, uniforms: { ...comun, puntos: { value: this.puntos }, altos: { value: this.altos }, k: { value: 1 }, largo: { value: LARGO } },
      vertice: /* glsl */`attribute vec3 donde; uniform vec4 puntos[${N}]; uniform vec3 altos[${N}]; uniform float k,largo; varying float alto,ese; varying vec3 q0;
        vec3 en(float s){ float f = clamp(s,0.,1.)*${N - 1}.; int i = int(min(${N - 2}.,floor(f))); return mix(puntos[i].xyz,puntos[i+1].xyz,f-float(i)); }
        vec3 sube(float s){ float f = clamp(s,0.,1.)*${N - 1}.; int i = int(min(${N - 2}.,floor(f))); return normalize(mix(altos[i],altos[i+1],f-float(i))); }`,
      coloca: /* glsl */`float s = donde.x-position.z*k/largo, e = 1.2/${N - 1}.; vec3 p1 = en(s-e)-en(s+e), T = length(p1) > 1e-5 ? normalize(p1) : vec3(0.,0.,1.), A = sube(s), B = normalize(cross(A,T)); A = cross(T,B); vec3 eje = (en(s-e*.5)+en(s)+en(s+e*.5))/3.;
        float respira = donde.z < .5 ? 1.+.05*sin(t*5.-s*22.) : 1.; P = eje+(B*position.x+A*position.y)*k*respira; N = normalize(B*normal.x+A*normal.y+T*normal.z); L = donde; q0 = position; ese = s; alto = P.y;`,
      fragmento: `varying vec3 q0; ${JADE}`,
      pinta: /* glsl */`if(alto < cota-.02) discard; float q = x > 0. ? queda(vec3(L.x*26.,q0.xy*4.)) : 1.; if(q < 0.) discard; float tono = luz;
        if(L.z < .5){ float an = abs(fract(L.y+.5)-.5)*2.;      // 0 en el lomo, 1 en el vientre
          float vientre = smoothstep(.74,.78,an); vec2 g = vec2(L.x*92.,L.y*13.); float fila = floor(g.x); g.y += mod(fila,2.)*.5; vec2 f = vec2(fract(g.x),fract(g.y)-.5); float borde = f.x-(1.-1.9*f.y*f.y)*.92, escama = smoothstep(.0,.10,abs(borde));      // tejas redondeadas montadas
          float placa = fract(L.x*60.), z = mix((borde > 0. ? .16 : -.10+.24*f.x)-.22*(1.-escama),-.16+.42*placa-.45*smoothstep(.90,1.,placa),vientre); tono += z*.75; c = jade(tono,canto); c = mix(c,mix(cuerpo*.30,mix(cuerpo,brillo,.38),smoothstep(.12,.70,placa)*smoothstep(1.,.93,placa))*(.55+.60*luz),vientre); c = mix(c,tinta*1.2,(1.-escama)*.55*(1.-vientre)); }
        else if(L.z < 1.5){ c = mix(mix(cuerpo*.55,brillo,smoothstep(.1,.95,L.y)),brillo,canto*.5); c *= .72+.5*luz; }
        else c = jade(tono+(ruido(q0*16.)-.5)*.22,canto);
        c += brillo*smoothstep(.12,0.,q)*step(.001,x); a = .97;`
    })), 5);
    this.testa = monta(new THREE.Mesh(cabeza(), materia({
      color, tiempo: m.tiempo, uniforms: { ...comun, m: { value: this.mat } }, vertice: 'uniform mat4 m; varying float alto,ese;',
      coloca: 'P = (m*vec4(position,1.)).xyz; N = normalize(mat3(m)*normal); L = position; alto = P.y; ese = 0.;',
      fragmento: JADE,
      pinta: /* glsl */`if(alto < cota-.02) discard; float q = x > 0. ? queda(L*3.) : 1.; if(q < 0.) discard; vec3 b = vec3(abs(L.x),L.yz); float ojo = 1.-smoothstep(.062,.070,distance(b,vec3(.165,.165,.150))), cuerno = smoothstep(.27,.31,L.y-abs(L.z+.2)*.02)*step(L.z,-.10)*smoothstep(.09,.12,b.x), melena = smoothstep(-.30,-.46,L.z)*(1.-cuerno)+smoothstep(-.42,-.47,L.y);
        float boca = smoothstep(.13,.09,b.x)*smoothstep(-.06,-.10,L.y)*smoothstep(-.33,-.28,L.y)*step(-.05,L.z), diente = smoothstep(-.075,-.095,L.y)*smoothstep(-.335,-.315,L.y)*step(.20,L.z)*step(.042,b.x)*(1.-smoothstep(.17,.20,b.x));
        c = jade(luz+(ruido(L*13.)-.5)*.26,canto); c = mix(c,mix(cuerpo*.62,brillo,smoothstep(.30,.75,luz+canto*.4)),min(1.,melena)*.85); c = mix(c,mix(vec3(.42,.34,.16),vec3(1.,.93,.70),smoothstep(.40,.66,luz)),cuerno);
        c = mix(c,vec3(.30,.05,.06),boca*(1.-diente)*.9); c = mix(c,mix(vec3(.62,.72,.60),vec3(1.),smoothstep(.35,.55,luz)),diente*smoothstep(.0,.35,1.-abs(N.y))); c = mix(c,vec3(1.,.95,.62)*1.1,ojo); c = mix(c,vec3(.02,.05,.03),ojo*step(distance(b.yz,vec2(.168,.170)),.026)); c += brillo*smoothstep(.12,0.,q)*step(.001,x); a = .98;`
    })), 5); this.grupo.add(this.malla, this.testa);
  }
  empieza(p: Partida) { this.limpia(); this.viva = true; this.base = { x: p.yo.x, z: p.yo.z, giro: p.yo.giro }; }
  private va(b: V3, vb: V3, dura: number) { this.tramo = { a: this.cab.clone(), va: this.vel.clone().multiplyScalar(Math.min(26, this.vel.length()) / Math.max(1e-3, this.vel.length())), b: b.clone(), vb: vb.clone(), t: 0, dura }; }
  cruce(p: Partida, e: Especial, c: Cruce, n: number, x: number, z: number, cota: number, k: number, ultimo: boolean) {
    const T = p.tecnica, s = Math.sin(c.dir), h = Math.cos(c.dir), { efectos } = this.m;
    if (ultimo) { this.va(this.p.set(e.x - s * 1.9, cota + 5.2 * k, e.z - h * 1.9), this.d.set(s * 5, 3, h * 5), T.cruce + .46); this.m.alumbra(p.yo.x, cota + 1.2, p.yo.z, .5); return; }
    const a = c.dir + (n * 2.3) % (Math.PI * 2) * (n ? 1 : 0), S = Math.sin(a), H = Math.cos(a); this.va(this.p.set(x + S * .5, cota + 1.05 + (n % 2) * .35, z + H * .5), this.d.set(S * 17, n % 2 ? 5 : -1, H * 17), T.cruce); this.pega.push({ t: T.cruce * .86, x, z, dir: a, k });
    this.p.set(p.yo.x + s * 1.3, cota + 1.35, p.yo.z + h * 1.3); this.d.set(s, .02, h);
  }
  estalla(n: number, x: number, y: number, z: number, dir: number, k: number) {
    const { furia, efectos, rocas } = this.m, s = Math.sin(dir), h = Math.cos(dir), g = Math.sqrt(k); if (!n) { this.tras = 0; const r = rocas.rocas[0]; r.p.set(x, y + .6, z); r.d.set(s, -1, h); r.talla = .9 * g; rocas.parte(0, 20, y); } this.m.alumbra(x, y + 1, z, n === 2 ? 1.6 : 1.2); this.m.destella(n === 2 ? 1 : .6);
    const l = [-.9, .9, 0][n]; this.p.set(x + h * l + s * .5, y + 1, z - s * l + h * .5); this.d.set(s * .8, .5, h * .8).normalize(); furia.delante.energia.pon(Forma.Estallido, this.p, this.d, (n === 2 ? 3.1 : 2.0) * k, (n === 2 ? 1.9 : 1.35) * k, n === 2 ? 1.1 : .75, y);
    if (n === 1) for (let i = 0; i < 5; i++) { const q = dir + (i - 2) * .46; this.d.set(Math.sin(q), .75 + (i % 2) * .5, Math.cos(q)).normalize(); this.p.set(x, y + .3, z).addScaledVector(this.d, 1.1 * k); furia.delante.energia.pon(Forma.Hoja, this.p, this.d, 1.35 * k, .42 * k, .62 + (i % 3) * .1, y); }
    this.p.set(x, y + .9, z); this.d.set(s, .06, h).normalize(); this.m.chispea(x, y + .6, z, dir, 3.4, 6, 28 + 14 * n, k, y); for (let i = 0; i < 6; i++) efectos.polvo(x + s * (i - 1) * .5, z + h * (i - 1) * .5, 4, y);
  }
  private anota() { const c = this.camino, u = c[0]; if (u) { const d = this.cab.distanceTo(u.p); if (d < .02) return; const n = Math.max(1, Math.ceil(d / .10)), de = u.p.clone(), l = u.l; for (let i = 1; i <= n; i++) c.unshift({ p: de.clone().lerp(this.cab, i / n), l: l + d * i / n }); } else c.unshift({ p: this.cab.clone(), l: 0 }); const tope = c[0].l - LARGO * this.k * 1.1; while (c.length > 2 && c[c.length - 2].l < tope) c.pop(); }
  paso(p: Partida, _yo: Figura, dt: number, dtJuego: number, k: number, cota: number) {
    this.m.rocas.paso(Math.max(dtJuego, dt * .35)); if (!this.viva) return false; const e = p.especial, { furia } = this.m, g = Math.sqrt(k); this.k = g; this.cota = cota; let deshace = 0;
    for (const q of this.pega) { q.t -= dtJuego; if (q.t > 0) continue; this.m.alumbra(q.x, cota + 1.1, q.z, .85); this.p.set(q.x, cota + 1.1, q.z); this.d.set(Math.sin(q.dir), .15, Math.cos(q.dir)).normalize(); furia.delante.energia.pon(Forma.Estallido, this.p, this.d, 1.15 * q.k, .72 * q.k, .55, cota); this.m.chispea(q.x, cota + 1.1, q.z, q.dir, 2, 4.5, 16, q.k, cota); } this.pega = this.pega.filter(q => q.t > 0);
    this.w.copy(this.cab); const avanza = this.tras >= 0 || !e || e.tandas ? Math.max(dtJuego, dt * .45) : dtJuego;
    if (e && !e.n) {      // sale de la losa y se enrosca al lancero, hacia arriba
      const t = e.t - .34; if (t < 0) return false; const w = Math.min(1, t / (p.tecnica.carga - .34)), an = this.base.giro + 2.4 - w * 9.2, r = (entre(.72, 1.55, suave(w)) + .1 * Math.sin(w * 9)) * g; this.cab.set(this.base.x + Math.sin(an) * r, cota + entre(-.7, 2.75 * g, w ** .85), this.base.z + Math.cos(an) * r); if (w < .06) { this.m.efectos.polvo(this.cab.x, this.cab.z, 2, cota); this.m.chispea(this.cab.x, cota + .1, this.cab.z, an, 6, 2.5, 3, k, cota); } this.m.alumbra(this.base.x, cota + 1.2, this.base.z, .7);
    } else if (this.tramo) {
      const q = this.tramo; q.t += avanza; const x = q.t / q.dura; if (x < 1) { const a = x * x * x, b = x * x, D = q.dura; this.cab.copy(q.a).multiplyScalar(2 * a - 3 * b + 1).addScaledVector(q.va, (a - 2 * b + x) * D).addScaledVector(q.b, -2 * a + 3 * b).addScaledVector(q.vb, (a - b) * D); if (this.cab.y < cota + .35 && !e?.tandas) this.cab.y = cota + .35; }
      else if (e && !e.tandas && e.n > p.tecnica.cruces) {      // ha llegado arriba: se vuelve y cae en picado, con la boca abierta
        const c = e.cruces[p.tecnica.cruces], s = Math.sin(c.dir), h = Math.cos(c.dir), falta = Math.max(.12, e.estalla - e.t); this.cab.copy(q.b); this.vel.copy(q.vb); this.va(this.p.set(e.x, cota + .1, e.z), this.d.set(s * 9, -30, h * 9), falta);
      } else this.cab.addScaledVector(this.vel, avanza);      // sigue metiéndose en la tierra
    }
    if (avanza > 1e-5 && (e?.n || this.tras >= 0)) { this.d.copy(this.cab).sub(this.w).divideScalar(avanza); if (this.d.lengthSq() > .01) this.vel.copy(this.d); } else if (avanza > 1e-5) this.vel.copy(this.cab).sub(this.w).divideScalar(Math.max(avanza, .004)).clampLength(0, 12);
    if (this.tras >= 0) { this.tras += avanza; deshace = suave((this.tras - .12) / .75); if (this.tras > .92) { this.limpia(); return false; } }
    this.anota(); this.viste(deshace, cota); const y = this.puntos[6]; if (e?.n && !e.tandas) this.m.alumbra(this.cab.x, this.cab.y, this.cab.z, .5);
    if (!deshace) { this.p.set(y.x, y.y, y.z); furia.detras.centro.set(y.x, Math.max(cota + .8, y.y), y.z); furia.detras.acerca = -.5; }
    for (let i = 0; i < 3; i++) if (Math.random() < dt * 60) { const j = Math.floor(Math.random() * N * .8), v = this.puntos[j]; if (v.y > cota) { this.p.set(v.x, v.y, v.z); this.d.set((Math.random() - .5) * 1.6, .2 + Math.random(), (Math.random() - .5) * 1.6); furia.brasas.pon(this.p, this.d, (.008 + .016 * Math.random() ** 2) * k, .5 + Math.random() * .6, false, cota); } }
    return false;
  }
  /** Reparte el cuerpo por el camino que ha hecho la cabeza, ondulando un poco, y orienta la cabeza. */
  private viste(deshace: number, cota: number) {
    const c = this.camino, L = LARGO * this.k, l0 = c[0].l, { puntos, altos, u, w, d } = this; let j = 0; const T = this.m.tiempo.value;
    for (let i = 0; i < N; i++) { const l = l0 - L * i / (N - 1); while (j < c.length - 2 && c[j + 1].l > l) j++; const a = c[j], b = c[Math.min(c.length - 1, j + 1)], f = a.l > b.l ? Math.max(0, Math.min(1, (a.l - l) / (a.l - b.l))) : 0; w.copy(a.p).lerp(b.p, f); if (l < c[c.length - 1].l) w.y -= c[c.length - 1].l - l;      // lo que aún no ha salido sigue bajo tierra
      puntos[i].set(w.x, w.y, w.z, 1); }
    u.set(0, 1, 0); for (let i = 0; i < N; i++) { const a = puntos[Math.max(0, i - 2)], b = puntos[Math.min(N - 1, i + 2)]; d.set(a.x - b.x, a.y - b.y, a.z - b.z); if (d.lengthSq() < 1e-6) d.set(0, 0, 1); d.normalize(); if (!i && Math.abs(d.y) > .9) u.set(-this.vel.x, .2, -this.vel.z).normalize(); u.lerp(w.set(0, 1, 0), .12 * (1 - Math.abs(d.y))).addScaledVector(d, -u.dot(d)); if (u.lengthSq() < 1e-4) u.set(1, 0, 0).addScaledVector(d, -d.x); u.normalize(); altos[i].copy(u); }
    for (let i = 4; i < N; i++) { const a = puntos[i], r = Math.sin(i * .42 - T * 7) * .16 * this.k * Math.min(1, (i - 4) / 14); d.set(puntos[Math.max(0, i - 1)].x - a.x, 0, puntos[Math.max(0, i - 1)].z - a.z); const m = d.length(); if (m > 1e-4) { a.x += d.z / m * r; a.z -= d.x / m * r; } }
    const a = puntos[0], b = puntos[3]; d.set(a.x - b.x, a.y - b.y, a.z - b.z); if (d.lengthSq() < 1e-6) d.set(0, 0, 1); d.normalize(); const lado = w.crossVectors(altos[0], d).normalize(), sube = u.crossVectors(d, lado), e = 1.02 * this.k; this.mat.set(lado.x * e, sube.x * e, d.x * e, a.x + d.x * .40 * e, lado.y * e, sube.y * e, d.y * e, a.y + d.y * .40 * e, lado.z * e, sube.z * e, d.z * e, a.z + d.z * .40 * e, 0, 0, 0, 1);
    for (const o of [this.malla, this.testa]) { o.visible = true; o.material.uniforms.x.value = deshace; o.material.uniforms.cota.value = cota; } this.malla.material.uniforms.k.value = this.k; this.malla.material.uniforms.largo.value = L;
  }
  encuadra(p: Partida, e: Especial, a: Toma) {
    const yo = p.yo, { ojo, mira, cota, estrecha } = a, c = e.cruces[p.tecnica.cruces], g = c?.dir ?? a.giro, s = Math.sin(g), h = Math.cos(g);
    if (a.plano === 0) { const x = suave((a.t - .2) / .8), an = a.giro + a.lado * (.80 - .35 * x), r = (3.7 + 1.5 * x) * estrecha; ojo.set(yo.x + Math.sin(an) * r, cota + .62, yo.z + Math.cos(an) * r); mira.set(yo.x, cota + entre(1.15, 1.7, x), yo.z); }
    else if (a.plano === 1) { const r = (3.9 - .3 * a.t) * estrecha; ojo.set(yo.x - s * r - h * 1.8, cota + 2.0, yo.z - h * r + s * 1.8); mira.set(entre(yo.x, e.x, .75), cota + 1.25, entre(yo.z, e.z, .75)); }
    else { const cae = suave((a.t - .72) / .26), an = g + a.lado * .95, r = (entre(8.6, 6.4, cae) + .9 * suave(a.tras * 1.6)) * estrecha; ojo.set(e.x + Math.sin(an) * r, cota + .55, e.z + Math.cos(an) * r); mira.set(entre(yo.x, e.x, .74), cota + entre(entre(1.9, 3.2, suave(a.t / .55)), 1.75, cae), entre(yo.z, e.z, .74)); }      // sube, la cámara lo sigue, y cae con él
  }
  muestra(si: boolean) { this.malla.visible = this.testa.visible = si; this.m.rocas.malla.visible = si; } limpia() { this.viva = false; this.tras = -1; this.camino = []; this.tramo = undefined; this.pega = []; this.vel.set(0, 1, 0); this.malla.visible = this.testa.visible = false; }
}
