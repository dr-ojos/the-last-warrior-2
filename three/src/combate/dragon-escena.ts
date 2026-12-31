// Monta La Senda del Dragón: terreno y piezas con la luz pintada, y todo lo que se mueve —cielo, mar de nubes,
// cascadas, pétalos, corrientes de aire, sellos— además del dragón, que pasa por debajo de los puentes.
import * as THREE from 'three';
import type { Escenario } from './escena';
import type { Dragon } from './dragon';
import type { Hora } from './dragon-luz';
import { AGUA_D, CIELO, DECLARA, HIERBA_FD, HIERBA_VD, HORAS, LADO_HIERBA_D, luzDragon, MAS, PIEZA_FD, PIEZA_VD, SUELO_D } from './dragon-luz';
import { Losas } from './losas';
import { COLUMNAS, descomprime, type Terreno } from './mundo-datos';
import { leeDe, type EstadoMundo } from './mundo-escena';
import { Fuegos } from './dragon-fuego';
import { lente, Niebla } from './dragon-niebla';
import { CAPA_MUNDO, comun, luzMundo, material } from './mundo-luz';
import { kitDe, Piezas } from './mundo-piezas';
import { Suelo } from './mundo-terreno';

const suave = THREE.MathUtils.smoothstep, V3 = THREE.Vector3;
let mas_ = MAS;
const pinta = (u: object, vertexShader: string, fragmentShader: string, mas: THREE.ShaderMaterialParameters = {}) => new THREE.ShaderMaterial({ ...mas_, uniforms: u as Record<string, THREE.IUniform>, vertexShader, fragmentShader, ...mas });
const cuadro = (n: number, dato: Float32Array, k: number) => { const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]); g.setAttribute('dato', new THREE.InstancedBufferAttribute(dato, k)); g.instanceCount = n; return g; };
const pon = (o: THREE.Mesh, orden: number) => { o.frustumCulled = false; o.layers.set(CAPA_MUNDO); o.renderOrder = orden; return o; };

const CIELO_F = (t: Terreno) => comun(t) + DECLARA + CIELO + /* glsl */`
#ifdef CAPITAL
#define CANTO(m) smoothstep(.02, .15, m)
#else
#define CANTO(m) step(.02, m)
#endif
varying vec3 r;
float pompa(float x, float s) { float f = fract(x) - .5; return sqrt(max(0., .25 - f * f)) * 2. * (.5 + .5 * azar1(vec2(floor(x), s))); }
float pompas(float x, float s) { return max(pompa(x, s), pompa(x + .5, s + 31.)); }
void main() {
  vec3 d = normalize(r); float h = d.y, az =
  #ifdef CAPITAL
  atan(d.z, -d.x)   // la costura, a la espalda: aqui se mira al norte
  #else
  atan(d.z, d.x)
  #endif
  , s = max(0., dot(d, solD)); vec3 c = aireEn(d);
  vec2 e = d.xz / max(.04, h) * 6.; float est = step(.985, azar1(floor(d.xz / (h + .5) * 190.))) * step(.3, fract(az * 71.)); c += est * nocheD * smoothstep(.05, .4, h) * (.5 + .5 * sin(tiempo * 2. + az * 400.)) * .8;
  float via = smoothstep(.30, .0, abs(dot(d, normalize(vec3(.5, .35, -.7))) + (nube(d.xy * 5.) - .5) * .25)); c += vec3(.30, .28, .58) * via * nocheD * nube(d.xz * 9.) * .7;
  
  #ifdef CAPITAL
  float disco = mix(.9990, .9948, nocheD);
  #else
  float disco = mix(.9994, .9975, nocheD);
  #endif
  c = mix(c, solC * mix(2.6, 1.25, nocheD) * (1. - nocheD * .22 * smoothstep(.45, .6, nube(d.xz * 38.))), smoothstep(disco, disco + .0003, s)); c += solC * pow(s, mix(260., 90., nocheD)) * .5;
  // la montaña sagrada, siempre detrás del templo de la cumbre
  #ifndef CAPITAL
  float o = abs(atan(sin(az + 2.36), cos(az + 2.36))), perfil = .24 * exp(-o * 4.2) + .045 * exp(-o * 1.3) - .022 * smoothstep(.045, .0, o) + (nube1(vec2(az * 40., 3.)) - .5) * .008; if (o < 1.2) { float dentro = smoothstep(.002, -.002, h - perfil), nieve = smoothstep(-.012, .012, h - .105 - (nube1(vec2(az * 34., 8.)) - .5) * .075), lado = smoothstep(-.03, .03, sin(az + 2.36) * sign(cos(az + 2.36)) * -1. + (nube(vec2(az * 52., h * 7.)) - .5) * .16); vec3 roca = mix(sombraC * .80, altoC * .9 + solC * .10, lado), blanco = mix(sombraC * 1.35 + .05, vec3(.95) * mix(vec3(1.), solC * .6, .6) * mix(vec3(1.), vec3(.56, .66, .98), nocheD), lado); c = mix(c, mix(mix(roca, blanco, nieve), bajoC, smoothstep(.13, -.01, h) * .85), dentro * .95); }
  #else
  c += vec3(.95, .38, .52) * exp(-max(0., h) * 7.) * nocheD * .16;
  #endif
  // cúmulos: pompas apiladas de atrás adelante, cada una con el borde de arriba encendido
  #ifdef CAPITAL
  float hueco = smoothstep(3.10, 2.45, abs(az));
  #else
  const float hueco = 1.;
  #endif
  for (int k = 0; k < 2; k++) { float f = float(k), x = az * (2.1 + f * 1.3) + f * 7.3 + tiempo * (.0012 + f * .0010), masa = smoothstep(.34, .60, nube1(vec2(x * 1.15, f + 20.))) * (.20 - f * .085) * (.6 + .8 * nube1(vec2(x * .5, f + 40.))) * hueco, base = .035 - f * .035;
    for (int j = 0; j < 4; j++) { float g = float(j), top = masa * (1. - g * .21) * (.16 + nube1(vec2(x * 2.6 + g * 5.3, g + 3.)) * .40) + smoothstep(0., .10, masa) * (pompas(x * 4.4 + g * 1.7, g) * .042 + pompas(x * 10. + g * 3.1, g + 5.) * .020 + pompas(x * 24. + g * 2.3, g + 9.) * .008), y = h - base, d = top - y; float dentro = smoothstep(0., .0025, d) * smoothstep(-.03, .02, y) * CANTO(masa); float luz = smoothstep(.030 + .030 * nube(vec2(x * 16., h * 40.)), .006, d) * .8 + .2 * smoothstep(0., .22, y); vec3 q = mix(mix(sombraC * 1.3, bajoC, .62), mix(vec3(1.02), solC * .66, .5) * mix(1., .50, nocheD), luz); c = mix(c, mix(q, bajoC, smoothstep(.09, -.02, h) * .8), dentro * (.95 - f * .1)); } }
  gl_FragColor = vec4(revela(c), 1.);
  #include <colorspace_fragment>
}`;
const NUBES_V = /* glsl */`
varying float cerca; uniform vec2 centro;
float bulto(vec2 p) { p += tiempo * vec2(.6, -1.5); float a = nube(p * .011), b = nube(p * .036 + 5.); return a * 26. + b * b * 13. - 18.; }
void main() { vec2 p = position.xz + centro; float y = nubesD.x + bulto(p), e = 5.; vec3 n = normalize(vec3(y - nubesD.x - bulto(p + vec2(e, 0.)), e * .8, y - nubesD.x - bulto(p + vec2(0., e)))); cerca = length(position.xz); acaba(vec3(p.x, y, p.y), n); }`;
const NUBES_F = CIELO + /* glsl */`
varying float cerca;
void main() {
  vec4 su = texture(mapaSuelos, aMapa(lugar.xz)); float a = nubesD.y * smoothstep(1.7, .8, abs(su.b * 7. - min(avance, 6.))) * smoothstep(-1., 13., lugar.y - cotaFina(lugar.xz) + (nube(lugar.xz * .12 + tiempo * .03) - .5) * 7.) * smoothstep(900., 600., cerca); if (a < .01) discard; vec3 n = normalize(cara), v = normalize(lugar - cameraPosition);
  float d = dot(n, solD) + (nube(lugar.xz * .09 + tiempo * .05) - .5) * .35, s = smoothstep(.34, .46, d), f = smoothstep(.70, .78, d); vec3 c = mix(sombraC * 1.25 + bajoC * .22, mix(vec3(1.), solC, .5) * mix(.98, .62, nocheD), s) + solC * f * .14;
  #ifndef CAPITAL
  float seno = smoothstep(nubesD.x - 12., nubesD.x + 12., lugar.y + (nube(lugar.xz * .045 - tiempo * .02) - .5) * 9.), sq = smoothstep(.40, .58, d * .62 + seno * .34); c = mix(mix(sombraC * .95, altoC, .30) + bajoC * .16, mix(vec3(1.), solC * .5, .5) * mix(.90, .60, nocheD), sq * (.45 + .55 * seno)) + solC * f * seno * .06;      // el valle entre dos olas de nube queda en sombra
  #endif
  c = mix(c, aireEn(normalize(v + vec3(0., .1, 0.))), 1. - exp(-length(lugar - cameraPosition) * velo * .8)); sale(revela(c), a * .97);
}`;

/** Penumbra ancha bajo copas, casas y rocas: va en el canal libre del mapa de luces. */
function abriga(t: Terreno, mapa: THREE.DataTexture) {
  const n = t.n, paso = t.indice.paso, luz = new Float32Array(n * n).fill(1), kit = t.indice.piezas;
  const mancha = (x: number, z: number, r: number, k: number) => { const i0 = Math.max(0, Math.ceil((x - r - t.x0) / paso)), i1 = Math.min(n - 1, Math.floor((x + r - t.x0) / paso)), j0 = Math.max(0, Math.ceil((z - r - t.z0) / paso)), j1 = Math.min(n - 1, Math.floor((z + r - t.z0) / paso)); for (let i = i0; i <= i1; i++) for (let j = j0; j <= j1; j++) { const d = Math.hypot(t.x0 + i * paso - x, t.z0 + j * paso - z) / r; if (d < 1) luz[t.celda(i, j)] *= 1 - k * (1 - d * d); } };
  const pieza = (k: number, x: number, y: number, z: number, e: number, flora: boolean) => { const p = kit[k], alto = p.y[1] * e; if (alto < 1.2 || p.r * e > 16 || y - t.altura(x, z) > 2.5) return; mancha(x, z, Math.max(paso * 1.3, p.r * e * (flora ? .95 : 1.1)), flora ? .42 : .5); };
  for (let q = 0; q < t.piezas.length / COLUMNAS; q++) { const p = t.piezas.subarray(q * COLUMNAS, (q + 1) * COLUMNAS); pieza(p[0], p[1], p[2], p[3], Math.max(p[5], p[7]), false); }
  for (let q = 0; q < t.nPlantas; q++) { const p = t.planta(q); pieza(t.indice.especies[p.especie][0], p.x, t.altura(p.x, p.z), p.z, p.k, true); }
  const d = mapa.image.data as Uint8Array; for (let i = 0; i < n * n; i++) d[i * 4 + 3] = 40 + 215 * luz[i]; mapa.needsUpdate = true;
}

const BLANCO = new THREE.Color('#e8ecff');
type V = THREE.Vector3;
/** un vuelo cerrado del dragón: dónde se activa, tamaño, metros por segundo y recorrido */
export interface Vuelo { x: number; z: number; r: number; talla: number; paso: number; p: (a: number) => V }
/** todo lo que distingue a un lugar de otro sobre la misma ruta de aventura */
export interface Paisaje {
  carpeta: string; mas: THREE.ShaderMaterialParameters; horas: Hora[]; /** emblema de cada explanada, -1 sin él, y [radio, emblema] de la arena final */ emblemas?: number[]; arena: [number, number]; ligeras?: boolean;
  /** metros que se dibujan: andando, por metro de altura, tope de lo anterior, y al mirar el horizonte */ alcance: [number, number, number, number]; fino: number; /** metros de más que sube la cámara sobre el terreno al otear, para no hundirse en la hierba */ alza?: number; /** luz de frente para los luchadores cuando el sol queda detrás */ frente?: number; /** luz de más para los luchadores cuando es de noche: sobre asfalto oscuro no se distinguían */ claro?: number;
  vuelos(ruta: (x: number, z: number) => number[], puente: (x: number, z: number, y: number, dx: number, dz: number, baja: number, cerca?: number) => Vuelo, S: NonNullable<Terreno['indice']['senda']>): Vuelo[]; /** hacia dónde se gira la vista en cada capítulo */ hitos: (readonly [number, number])[];
  /** lo que solo tiene este lugar; devuelve su paso por fotograma */ vida?(p: { mundo: Escenario; t: Terreno; u: Luz; piezas: Piezas; lee: (n: string) => Promise<ArrayBuffer> }): Promise<(dt: number, x: number, z: number, alcance: number) => void>;
}
export type Luz = Awaited<ReturnType<typeof luzMundo>> & ReturnType<typeof luzDragon>;
const en = (e: number, s: number) => [s + 1290, 1180 - e] as const;
export const SENDA: Paisaje = {
  carpeta: 'dragon', mas: MAS, frente: 1, horas: HORAS, arena: [20.5, 7], alcance: [190, .5, 110, 620], fino: 58,
  hitos: [en(-1900, 1700), en(452, 749), en(452, 749), en(896, 633), en(1180, -1290), en(1180, -1290), en(1180, -1290), en(1180, -1290)],     // el mar, el coloso, el árbol madre, el templo…
  vuelos: (ruta, puente, S) => [
    { x: en(-1560, 1470)[0], z: en(-1560, 1470)[1], r: 520, talla: .9, paso: 19, p: a => { const [x, z] = en(-1590, 1500); return new V3(x + Math.sin(a) * 74, 20 + 11 * Math.sin(a * 2 + .6), z + Math.cos(a) * 92); } },
    ...([[208, 820, 1, 0, 25], [193, 380, 1, 0, 15], [-31, 330, 1, 0, 11], [603, -726, 74, -76, 20], [809, -925, 74, -74, 22]] as const).map(([e, s, de, ds, baja]) => { const [x, z] = en(e, s); return puente(x, z, ruta(x, z)[2], ds, -de, baja); }),
    ...([[905, 1204, 1, 420, 58, 150, 66], [-884, -110, 1.05, 400, 205, 96, 78]] as const).map(([e, s, talla, r, y, ae, as_]) => { const [x, z] = en(e, s); return { x, z, r, talla, paso: 21, p: (a: number) => new V3(x + Math.cos(a) * as_, y + 9 * Math.sin(a * 2), z - Math.sin(a) * ae) }; }),
    { x: 0, z: 0, r: 300, talla: 1.05, paso: 25, p: a => new V3(Math.sin(a) * 82 - 6, S.cumbre + 15 + 13 * Math.sin(a * 2), Math.cos(a) * 82) },
  ],
};

export async function abreDragon(mundo: Escenario, t: Terreno, P = SENDA) {
  const HORAS = P.horas, MAS = mas_ = P.mas, lee = leeDe(P.carpeta);
  const { escena, camara, ambiente } = mundo, S = t.indice.senda!, { piedra, superficie } = await import('./ocaso');
  const [kit, luces, flujo, caliza] = await Promise.all([kitDe(lee), lee('luces.bin').then(descomprime), lee('flujo.bin').then(descomprime), piedra()]);
  mundo.caliza = caliza; mundo.losas = new Losas(superficie(caliza, ambiente.u, 0)); mundo.losas.malla.position.y = S.cumbre; escena.add(mundo.losas.malla); escena.fog = new THREE.FogExp2('#cfe0ff', .002);
  const d = luzDragon(), u = Object.assign(await luzMundo(t, new Uint8Array(luces), new Uint8Array(flujo), ambiente.u.tiempo, ambiente.u.viento, P.carpeta), d), tiempo = u.tiempo; u.campo.value = 1; abriga(t, u.mapaLuces.value);
  const suelo = new Suelo(t, u, { suelo: SUELO_D, agua: AGUA_D, hierbaV: HIERBA_VD, hierbaF: HIERBA_FD, ladoHierba: LADO_HIERBA_D, mas: MAS }), piezas = new Piezas(t, u, kit, { V: PIEZA_VD, F: PIEZA_FD, mas: MAS, halo: d.nocheD, ligeras: P.ligeras }); escena.add(suelo.grupo, piezas.grupo); const fuegos = t.indice.piezas.some(p => p.f) ? new Fuegos(t, u) : undefined; if (fuegos) escena.add(fuegos.malla); const bruma = HORAS.some(h => h.bruma) ? new Niebla(t, u) : undefined; if (bruma) escena.add(bruma.malla, lente(u));

  S.explanadas.forEach((n, i) => { const b = t.indice.batallas.find(q => q.nombre === n)!; const k = P.emblemas?.[i] ?? i; u.explas.value[i].set(b.x, b.z, k < 0 ? -1 : b.r - 1, k); }); u.explas.value[8].set(0, 0, ...P.arena);

  // --- cielo y mar de nubes
  const cupula = pon(new THREE.Mesh(new THREE.SphereGeometry(2100, 48, 32), pinta(u, 'varying vec3 r; void main() { r = position; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); gl_Position.z = gl_Position.w * .99999; }', CIELO_F(t), { side: THREE.BackSide, depthWrite: false })), 2);
  const centro = { value: new THREE.Vector2() }, manto = new THREE.PlaneGeometry(1800, 1800, 190, 190).rotateX(-Math.PI / 2), nubes = pon(new THREE.Mesh(manto, material(t, u, DECLARA + NUBES_V, DECLARA + NUBES_F, { ...MAS, uniforms: { centro }, transparent: true, depthWrite: false })), 3); escena.add(cupula, nubes);

  // --- cascadas: una cinta de agua que se separa de la roca y su bruma al caer
  { const v: number[] = [], uv: number[] = [], an: number[] = [], idx: number[] = [], rocio: number[] = [], F = 48, C = 10;
    for (const { a, b, ancho } of S.cascadas) {
      const dx = b[0] - a[0], dz = b[1] - a[1], l = Math.hypot(dx, dz) || 1, nx = -dz / l, nz = dx / l, alto = a[2] - b[2] + .6;
      for (let c = 0; c < 2; c++) for (let i = 0; i <= F; i++) for (let j = 0; j <= C; j++) { const k = i / F, u_ = j / C * 2 - 1, w = u_ * ancho * (1 + k * .25) * (c ? .72 : 1), s = k * (l + 5) - 3, px = a[0] + dx / l * s + nx * w, pz = a[1] + dz / l * s + nz * w, q = Math.max(0, Math.min(1, s / l)), y = Math.max(a[2] + .3 - alto * q ** 1.7, t.altura(px, pz) + .8) + c * .35 + (1 - u_ * u_) * .5; if (i < F && j < C) { const o = v.length / 3; idx.push(o, o + C + 1, o + 1, o + 1, o + C + 1, o + C + 2); } v.push(px, y, pz); uv.push(u_ * ancho + c * 31, a[2] - y + s); an.push(j / C * 2 - 1, k); }
      for (let i = 0; i < 26; i++) rocio.push(b[0] + (Math.random() - .6) * 5, b[2] + .4, b[1] + (Math.random() - .5) * ancho * 2.6, Math.random());
    }
    for (const [x, z, y, r] of S.vapores ?? []) for (let i = 0; i < 16; i++) { const g = i * 2.4, d = r * Math.sqrt(i / 16) * .9; rocio.push(x + Math.sin(g) * d - 1, y + .2, z + Math.cos(g) * d, Math.random()); }      // el vaho de las pozas
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(v, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setAttribute('borde', new THREE.Float32BufferAttribute(an, 2)); g.setIndex(idx);
    escena.add(pon(new THREE.Mesh(g, pinta(u, 'attribute vec2 borde; varying vec2 q, b; void main() { q = uv; b = borde; gl_Position = projectionMatrix * viewMatrix * vec4(position, 1.); }', comun(t) + DECLARA + CIELO + 'varying vec2 q, b; void main() { float y = q.y - tiempo * 15., h = nube1(vec2(q.x * 1.5, y * .13)) * .6 + nube1(vec2(q.x * 4.2, y * .24 + 7.)) * .4, a = smoothstep(1., .72, abs(b.x) + (h - .5) * .5) * smoothstep(1.02, .9, b.y); vec3 c = mix(mix(sombraC, vec3(.30, .72, .84), .55), mix(vec3(1.), solC, .4), smoothstep(.44, .54, h + b.y * .16)); gl_FragColor = vec4(revela(c * mix(1., .6, nocheD)), a * mix(.72, .96, step(.46, h)));\n#include <colorspace_fragment>\n}', { transparent: true, depthWrite: false, side: THREE.DoubleSide })), 3));
    escena.add(pon(new THREE.Mesh(cuadro(rocio.length / 4, new Float32Array(rocio), 4), pinta(u, 'attribute vec4 dato; varying vec2 q; varying float a; uniform float tiempo; void main() { float k = fract(tiempo * .22 + dato.w * 7.); vec4 v = viewMatrix * vec4(dato.xyz + vec3(k * 3., k * 5.5, (dato.w - .5) * k * 5.), 1.); v.xy += position.xy * (1.2 + 3.4 * k); q = position.xy; a = sin(k * 3.1416) * .34; gl_Position = projectionMatrix * v; }', DECLARA + CIELO + 'varying vec2 q; varying float a; void main() { float r = 1. - length(q); if (r < 0.) discard; gl_FragColor = vec4(revela(mix(vec3(1.), bajoC, .4) * mix(1., .5, nocheD)), smoothstep(0., .6, r) * a);\n#include <colorspace_fragment>\n}', { transparent: true, depthWrite: false })), 4)); }

  // --- lo que lleva el aire: pétalos, polen, esporas, hojas de arce o nieve, según el capítulo
  { const n = 1500, a = new Float32Array(n * 4); for (let i = 0; i < a.length; i++) a[i] = Math.random();
    escena.add(pon(new THREE.Mesh(cuadro(n, a, 4), pinta(u, comun(t) + DECLARA + `attribute vec4 dato; varying vec2 q; varying float a, hoja; varying vec3 tono;
void main() { vec3 caja = vec3(62., 24., 72.); float c = avance;
  #ifdef CAPITAL
  float petalo = smoothstep(.7, 1.1, c) * smoothstep(3., 2.4, c), arce = 0., nieve = 0.,
  #else
  float petalo = smoothstep(.55, 1., c) * smoothstep(2.4, 1.9, c), arce = smoothstep(4.5, 5., c) * smoothstep(5.95, 5.4, c), nieve = smoothstep(5.4, 6., c),
  #endif
  flota = 1. - max(max(petalo, arce), nieve); hoja = max(petalo, arce);
  float s = dato.w * 43., cae = mix(.12, 1.25, max(hoja, nieve)) * (.7 + dato.x * .6); vec3 p = dato.xyz * caja; p.y -= tiempo * cae; p.z -= tiempo * mix(.35, 1.9, max(hoja, nieve)); p.x += sin(tiempo * .7 + s) * 1.1; p.z += cos(tiempo * .9 + s * 1.7) * .9; vec3 o = foco + vec3(-8., 7., 0.) - caja * .5; p = o + mod(p - o, caja);
  float g = s + tiempo * (1.2 + dato.x * 2.), w = mix(.030, .105, hoja) + nieve * .028; vec2 r = position.xy * vec2(1., mix(1., .25 + .75 * abs(sin(g * 1.3)), hoja)); r = mat2(cos(g), -sin(g), sin(g), cos(g)) * r; vec4 v = viewMatrix * vec4(p, 1.); v.xy += r * w * (1. + arce * .7) * max(1., -v.z * .028); q = position.xy;
  a = (hoja > .3 || nieve > .3 ? .95 : .55 * (.4 + .6 * sin(tiempo * (1. + dato.x) + s))) * step(dato.z, mix(.40, .85, max(hoja, nieve))) * smoothstep(9., 17., -v.z); tono = motaC * mix(.82, 1.12, dato.x) * mix(1., .75, nocheD * nieve); gl_Position = projectionMatrix * v; }`, DECLARA + CIELO + 'varying vec2 q; varying float a, hoja; varying vec3 tono; void main() { float r = length(q * vec2(1., mix(1., 1.5 + q.x * .5, hoja))); float m = smoothstep(1., mix(.0, .8, max(hoja, step(5.5, avance))), r); if (m * a < .02) discard; gl_FragColor = vec4(revela(tono), m * a);\n#include <colorspace_fragment>\n}', { transparent: true, depthWrite: false })), 6)); }

  // --- haces de sol entre las copas: anchos, sin canto y solo donde hay bosque que los corte
  { const n = 46, a = new Float32Array(n * 4); for (let i = 0; i < a.length; i++) a[i] = Math.random();
    escena.add(pon(new THREE.Mesh(cuadro(n, a, 4), pinta(u, comun(t) + DECLARA + `attribute vec4 dato; varying vec2 q; varying float a, h;
void main() { vec2 caja = vec2(74., 84.), c = foco.xz + vec2(-14., 0.), p = dato.xy * caja; p = c - caja * .5 + mod(p - c + caja * .5, caja); float y = cota(p), sombra = 1. - textureLod(mapaLuces, aMapa(p), 0.).a, largo = 17. + 9. * dato.z; vec3 base = vec3(p.x, y, p.y), eje = normalize(solD + vec3(0., .25, 0.)), m = base + eje * largo * (position.y * .5 + .42), v = normalize(m - cameraPosition), lado = normalize(cross(eje, v)); q = position.xy; h = dato.w * 40.;
  #ifdef CAPITAL
  float fuerza = .55 * smoothstep(2., 1.2, avance);
  #else
  float fuerza = smoothstep(4., 15., length(p - foco.xz)) * max(max(.62 * smoothstep(2.4, 3., avance) * smoothstep(4.1, 3.6, avance), .42 * smoothstep(4.4, 5., avance) * smoothstep(5.9, 5.5, avance)), .34 * smoothstep(2.5, 2.1, avance));
  #endif
  vec2 o = abs(p - c) / caja * 2.; a = fuerza * smoothstep(.10, .34, sombra) * smoothstep(1., .75, max(o.x, o.y)) * (.55 + .45 * sin(tiempo * .35 + h)) * smoothstep(7., 16., length(m - cameraPosition)) * (2. - corta);
  #ifndef CAPITAL
  a *= .82;
  #endif
  gl_Position = projectionMatrix * viewMatrix * vec4(m + lado * position.x * (1.1 + 1.9 * dato.z), 1.); }`, comun(t) + DECLARA + 'varying vec2 q; varying float a, h; void main() { float x = 1. - q.x * q.x, f = x * x * smoothstep(1., .1, q.y) * smoothstep(-1., -.45, q.y) * (.55 + .45 * nube1(vec2(q.x * 2.2 + h, tiempo * .12 + h))); gl_FragColor = vec4(solC * f * a * .16, 1.);\n#include <colorspace_fragment>\n}', { transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide })), 5)); }

  // --- corrientes: pétalos que suben en espiral y se inclinan hacia donde llevan
  { const n = 110, a: number[] = [], b: number[] = []; for (const v of S.vientos) { const dx = v.a[0] - v.de[0], dz = v.a[1] - v.de[1], l = Math.hypot(dx, dz); for (let i = 0; i < n; i++) { a.push(v.de[0], v.de[2], v.de[1], Math.random()); b.push(dx / l, dz / l, Math.random()); } }
    const g = cuadro(a.length / 4, new Float32Array(a), 4); g.setAttribute('va', new THREE.InstancedBufferAttribute(new Float32Array(b), 3));
    escena.add(pon(new THREE.Mesh(g, pinta(u, 'attribute vec4 dato; attribute vec3 va; varying vec2 q; varying float a; uniform float tiempo; void main() { float k = fract(dato.w + tiempo * (.20 + .12 * va.z)), g = dato.w * 50. + k * 11., r = .35 + k * 2.1 + va.z * .5; vec3 p = dato.xyz + vec3(cos(g) * r, k * 11., sin(g) * r) + vec3(va.x, 0., va.y) * k * k * 9.; vec4 v = viewMatrix * vec4(p, 1.); float w = tiempo * 3. + dato.w * 60.; v.xy += mat2(cos(w), -sin(w), sin(w), cos(w)) * (position.xy * vec2(1., .45)) * .15 * max(1., -v.z * .03); q = position.xy; a = sin(k * 3.1416); gl_Position = projectionMatrix * v; }', DECLARA + CIELO + 'varying vec2 q; varying float a; void main() { if (length(q) > 1.) discard; gl_FragColor = vec4(revela(mix(motaC, vec3(.86, 1., 1.), .55) * 1.25), a);\n#include <colorspace_fragment>\n}', { transparent: true, depthWrite: false, side: THREE.DoubleSide })), 6)); }

  // --- gemas de los sellos, amuletos y los haces que los señalan
  const nS = S.sellos.length, gemas = new THREE.InstancedMesh(new THREE.OctahedronGeometry(1, 0), pinta(u, 'attribute vec3 tono; varying vec3 n, c, m; void main() { vec4 w = instanceMatrix * vec4(position, 1.); n = normalize(mat3(instanceMatrix) * normal); m = w.xyz; c = tono; gl_Position = projectionMatrix * viewMatrix * w; }', DECLARA + CIELO + 'varying vec3 n, c, m; void main() { vec3 v = normalize(cameraPosition - m); float l = dot(normalize(n), normalize(vec3(-.3, .8, .4))); vec3 k = c * mix(.55, 1.25, smoothstep(-.1, .1, l)) + pow(1. - abs(dot(v, normalize(n))), 2.) * .6 + step(.82, l) * .5; gl_FragColor = vec4(revela(k * 1.2), 1.);\n#include <colorspace_fragment>\n}'), nS + S.amuletos.length);
  gemas.geometry.setAttribute('tono', new THREE.InstancedBufferAttribute(new Float32Array([...S.sellos.flatMap(() => [.25, .95, 1.]), ...S.amuletos.flatMap(() => [1., .72, .18])]), 3)); pon(gemas, 0); const brillo = new Float32Array((nS + S.amuletos.length) * 4), halos = pon(new THREE.Mesh(cuadro(brillo.length / 4, brillo, 4), pinta(u, 'attribute vec4 dato; varying vec2 q; varying float s; void main() { q = position.xy; s = step(1.5, dato.w); vec4 v = viewMatrix * vec4(dato.xyz, 1.); v.xy += position.xy * dato.w * vec2(1., 1. + s * 5.) + vec2(0., s * dato.w * 5.); gl_Position = projectionMatrix * v; }', 'varying vec2 q; varying float s; void main() { float r = max(0., 1. - length(q)); float haz = pow(max(0., 1. - abs(q.x)), 3.) * smoothstep(1., -.8, q.y) * smoothstep(-1., -.85, q.y); gl_FragColor = vec4(mix(vec3(1., .72, .28) * r * r * .8, vec3(.35, .92, 1.) * haz * .55, s), 1.); }', { transparent: true, depthWrite: false, blending: THREE.AdditiveBlending })), 6); escena.add(gemas, halos);

  // --- el velo de talismanes de la última puerta
  const velo = pon(new THREE.Mesh(new THREE.PlaneGeometry(8.2, 6.4), pinta(u, 'varying vec2 q; uniform float tiempo; void main() { q = position.xy; vec3 p = position; p.z += sin(q.x * 2.1 + tiempo * 1.4) * .10 * (3.2 - q.y); gl_Position = projectionMatrix * modelViewMatrix * vec4(p, 1.); }', comun(t) + DECLARA + CIELO + 'varying vec2 q; void main() { vec2 c = vec2(q.x / .62, (q.y + 3.2) / 1.5); float col = floor(c.x); c.y += azar1(vec2(col, 3.)) * .9; vec2 i = floor(c), f = fract(c); float papel = step(.10, f.x) * step(f.x, .90) * step(.05, f.y) * step(f.y, .95) * step(.12, azar1(i + 5.)); vec2 g = (f - .5) * vec2(1., 2.2); float tinta = step(abs(g.x + sin(g.y * 9. + azar1(i) * 6.) * .10), .055) * step(abs(g.y), .75) + step(abs(abs(g.y) - .45), .06) * step(abs(g.x), .22 * azar1(i + 2.) + .08) + step(.40, abs(g.x)) * step(abs(g.x), .37); vec3 k = mix(vec3(1., .93, .78), vec3(.85, .07, .05), min(1., tinta)) * mix(.95, .75, nocheD); float a = papel * smoothstep(0., .25, azar1(i + 9.) + .25 - abierta * 1.3); float luz = .20 * (1. - abierta) * (.6 + .4 * sin(tiempo * 2. + q.y)); if (a + luz < .02) discard; gl_FragColor = vec4(revela(mix(vec3(1., .35, .16), k, step(.5, a))), max(a, luz));\n#include <colorspace_fragment>\n}', { transparent: true, side: THREE.DoubleSide, depthWrite: false })), 4); { const [x, z, y, g] = S.puerta; velo.position.set(x, y + 3.2, z); velo.rotation.y = g; } escena.add(velo);

  // --- el dragón: un vuelo cerrado en cada sitio donde se le puede ver bien
  const idx = t.indice.piezas.findIndex(p => p.n === 'dragon'), tipo = t.indice.piezas[idx], camino = new Float32Array(256 * 4), rumbo = new THREE.DataTexture(camino, 256, 1, THREE.RGBAFormat, THREE.FloatType), cabeza = { value: 0 }, largo = { value: 1 }, talla = { value: 1 };
  const cuerpo = new THREE.BufferGeometry(); for (const [n, a] of Object.entries(piezas.base.attributes)) cuerpo.setAttribute(n, a); cuerpo.setIndex(piezas.base.index); cuerpo.setDrawRange(tipo.i[0], tipo.i[1]); const dragon = pon(new THREE.Mesh(cuerpo, material(t, u, PIEZA_VD, PIEZA_FD, { ...MAS, defines: { ...MAS.defines, DRAGON: 1 }, side: THREE.DoubleSide, uniforms: { rumbo: { value: rumbo }, cabeza, largo, talla } })), 0); dragon.receiveShadow = true; escena.add(dragon);
  const puente = (x: number, z: number, y: number, dx: number, dz: number, baja: number, cerca = 34): Vuelo => { const l = Math.hypot(dx, dz), ux = dx / l, uz = dz / l; return { x, z, r: 130, talla: .8, paso: 24, p: a => { const c = Math.cos(a), s = Math.sin(a); return new V3(x + uz * c * 150 + ux * s * cerca, y - baja + (c < 0 ? 26 * c * c : 0) + 3 * Math.sin(a * 3), z - ux * c * 150 + uz * s * cerca); } }; };
  const ruta = (x: number, z: number) => S.ruta.reduce((m, q) => Math.hypot(q[0] - x, q[1] - z) < Math.hypot(m[0] - x, m[1] - z) ? q : m), vuelos = P.vuelos(ruta, puente, S);
  let vuelo: Vuelo | undefined; const traza = (v: Vuelo) => { vuelo = v; const m = 720, q = Array.from({ length: m + 1 }, (_, i) => v.p(i / m * Math.PI * 2)), l = [0]; for (let i = 1; i <= m; i++) l.push(l[i - 1] + q[i].distanceTo(q[i - 1])); largo.value = l[m]; for (let i = 0, j = 0; i < 256; i++) { const s = l[m] * i / 256; while (l[j + 1] < s) j++; const k = (s - l[j]) / (l[j + 1] - l[j]), p = q[j].clone().lerp(q[j + 1], k); camino.set([p.x, p.y, p.z, 1], i * 4); } rumbo.needsUpdate = true; talla.value = v.talla; cabeza.value = 0; };

  // --- luces de los luchadores y cámara
  const sol = escena.children.find(o => o instanceof THREE.DirectionalLight && o.castShadow) as THREE.DirectionalLight, cielo = escena.children.find(o => o instanceof THREE.HemisphereLight) as THREE.HemisphereLight, relleno = escena.children.find(o => o instanceof THREE.DirectionalLight && !o.castShadow) as THREE.DirectionalLight;
  camara.layers.enable(CAPA_MUNDO); camara.near = .25; camara.far = 2600; camara.updateProjectionMatrix(); const sc = sol.shadow.camera; sc.layers.enable(CAPA_MUNDO); Object.assign(sc, { left: -52, right: 52, top: 46, bottom: -46, near: 1, far: 150 }); sc.updateProjectionMatrix(); sol.shadow.bias = -.0004; sol.shadow.normalBias = .05;
  const farol = new THREE.PointLight(0xffc27a, 0, 9, 1.6); escena.add(farol); const mapa = new Uint8Array(luces), alumbra = (x: number, z: number, c: number) => { const i = Math.round((x - t.x0) / t.indice.paso), j = Math.round((z - t.z0) / t.indice.paso); if (i < 0 || j < 0 || i >= t.n || j >= t.n) return 0; const v = mapa[c * t.n * t.n + t.celda(i, j)] / 255; return v * v * 4; };
  const A = new THREE.Color(), B = new THREE.Color(), m4 = new THREE.Matrix4(), giro = new THREE.Quaternion(), eje = new V3(0, 1, 0), talla3 = new V3(), sitio = new V3(); let avance = -1, meta = 0, antes = tiempo.value, quieto = false, destello = 0;
  const color = (c: THREE.Color, k: 'sol' | 'sombra' | 'alto' | 'bajo' | 'mota', i: number, f: number) => c.copy(A.set(HORAS[i][k])).lerp(B.set(HORAS[i + 1][k]), f);
  const mezcla = (i: number, f: number, q: (h: (typeof HORAS)[number]) => number) => q(HORAS[i]) + (q(HORAS[i + 1]) - q(HORAS[i])) * f;
  const HITOS = P.hitos, [cerca0, porAlto, tope, lejos0] = P.alcance;
  const estado: EstadoMundo = {
    horizonte: 0, otea: 0, mirada: 0, enViejo: () => false, salta: () => { quieto = false; avance = -1; }, alto: (x, z) => Math.max(t.altura(x, z), t.agua(x, z)) + (P.alza ?? 0) * estado.mirada,
    /** lo que cambia con la partida */
    viaje(p: Dragon, dt: number) {
      fuegos?.tapan([p.yo, ...p.rivales.filter(r => r.vida > 0).sort((a, b) => Math.hypot(a.x - p.yo.x, a.z - p.yo.z) - Math.hypot(b.x - p.yo.x, b.z - p.yo.z))]); meta = p.avance; if (avance < 0) avance = meta; destello = Math.max(0, destello - dt * .7); u.abierta.value += ((p.abierta ? 1 : 0) - u.abierta.value) * (1 - Math.exp(-1.4 * dt)); velo.visible = u.abierta.value < .99; const T = tiempo.value;
      const gema = (i: number, x: number, y: number, z: number, k: number, halo: number) => { gemas.setMatrixAt(i, m4.compose(sitio.set(x, y + Math.sin(T * 1.6 + i) * .14, z), giro.setFromAxisAngle(eje, T * 1.1 + i), talla3.set(k * .62, k, k * .62))); brillo.set([x, y, z, halo], i * 4); };
      S.sellos.forEach((s, i) => { const hecho = p.sellos.has(s.nombre); gema(i, s.x, s.y + 3.1, s.z, hecho ? 0 : p.vencidos.has(s.nombre) ? .62 : .46, hecho ? 0 : 2.4); }); S.amuletos.forEach((a, i) => { const hay = !p.amuletos.has(i); gema(nS + i, a[0], a[2] + 1.05, a[1], hay ? .30 : 0, hay ? 1.1 : 0); }); gemas.instanceMatrix.needsUpdate = true; halos.geometry.getAttribute('dato').needsUpdate = true;
    },
    ruge() { destello = 1; },
  };
  mundo.mundo = estado; const vida = await P.vida?.({ mundo, t, u, piezas, lee });
  // la sombra de una malla suelta se compila ahora y no a mitad del primer especial
  const ensayo = new THREE.Mesh(new THREE.BoxGeometry(.01, .01, .01), new THREE.MeshBasicMaterial({ colorWrite: false, depthWrite: false })); ensayo.castShadow = true; ensayo.frustumCulled = false; escena.add(ensayo); let cuadros = 0;
  return (x: number, z: number) => {
    if (cuadros < 20) { ensayo.position.set(x, mundo.cota - 1, z); if (++cuadros === 20) { escena.remove(ensayo); ensayo.geometry.dispose(); } }
    const dt = Math.max(0, Math.min(.1, tiempo.value - antes)); antes = tiempo.value; const y = mundo.cota, cumbre = suave(300 - Math.hypot(x, z), 0, 200); if (avance < 0) avance = meta; avance += (meta - avance) * (quieto ? 1 - Math.exp(-.5 * dt) : 1); quieto = true;
    const k = Math.min(6.999, avance + cumbre * (avance > 5.5 ? 1 : 0)), i = Math.floor(k), f = suave(k - i, .25, 1); color(u.solC.value, 'sol', i, f).multiplyScalar(mezcla(i, f, h => h.fuerza)); color(u.sombraC.value, 'sombra', i, f); color(u.altoC.value, 'alto', i, f); color(u.bajoC.value, 'bajo', i, f); color(u.motaC.value, 'mota', i, f); u.avance.value = k; u.nocheD.value = mezcla(i, f, h => h.noche); u.velo.value = mezcla(i, f, h => h.velo);
    bruma?.paso(x, z, mezcla(i, f, h => h.bruma ?? 0));
    const n0 = HORAS[i].nubes, n1 = HORAS[i + 1].nubes; if (n0[1] && n1[1]) u.nubesD.value.set(n0[0] + (n1[0] - n0[0]) * f, n0[1] + (n1[1] - n0[1]) * f); else u.nubesD.value.set(n0[1] ? n0[0] : n1[0], n0[1] + (n1[1] - n0[1]) * f);
    u.solD.value.set(...HORAS[i].dir).normalize().lerp(sitio.set(...HORAS[i + 1].dir).normalize(), f).normalize();
    estado.mirada += (estado.otea - estado.mirada) * (1 - Math.exp(-3.2 * dt)); const mirada = estado.mirada < .002 ? estado.mirada = 0 : estado.mirada; u.foco.value.set(x, y + 1 + mundo.sube, z); u.corta.value = 1 + mirada;
    { const [hx, hz] = HITOS[Math.floor(k)], r = Math.atan2(hx - x, hz - z) - (Math.PI * 1.5 - .31); estado.horizonte = THREE.MathUtils.clamp(Math.atan2(Math.sin(r), Math.cos(r)), -1.75, 1.75) || 1e-3; }
    sol.target.position.set(x - 6, y, z); sol.position.copy(u.solD.value).multiplyScalar(74).add(sol.target.position); const fz = mezcla(i, f, h => h.fuerza); sol.color.copy(u.solC.value).multiplyScalar(1 / fz); sol.intensity = fz * 2.3 + destello * 2; cielo.color.copy(u.sombraC.value).lerp(u.altoC.value, .3); cielo.groundColor.copy(u.bajoC.value).multiplyScalar(.55); cielo.intensity = 4.6; const claro = (P.claro ?? 0) * u.nocheD.value; if (claro) { cielo.color.lerp(BLANCO, claro * .4); cielo.groundColor.lerp(BLANCO, claro * .25); cielo.intensity *= 1 + claro; } relleno.color.copy(u.bajoC.value); relleno.intensity = 2.4 * (1 + claro); relleno.position.set(9, 5, 4); if (P.frente) { const f = P.frente * suave(.45 - u.solD.value.z, 0, .8); relleno.position.set(9 - 6 * f, 5 + f, 4 + 8 * f); relleno.intensity *= 1 + 1.1 * f; cielo.intensity *= 1 + .35 * f; }
    const niebla = escena.fog as THREE.FogExp2; niebla.color.copy(u.bajoC.value); niebla.density = u.velo.value * .8; const r = alumbra(x, z, 0), g = alumbra(x, z, 1), b = alumbra(x, z, 2), m = Math.max(r, g, b, .001); farol.color.setRGB(r / m, g / m, b / m); farol.intensity = m * 13 * u.nocheD.value; farol.position.set(x + .8, y + 3 + mundo.sube, z - .6);
    if (fuegos) { fuegos.paso(x, y + mundo.sube, z, mirada > .04); const c = fuegos.cara; if (c.fuerza > farol.intensity / 16) { farol.color.setRGB(c.r, c.g, c.b); farol.intensity = Math.min(3.4, c.fuerza) * 16; farol.position.set(x + c.x * 2.1, y + mundo.sube + 1.1 + Math.max(.2, c.y) * 1.5, z + c.z * 2.1); } }
    cupula.position.copy(camara.position); centro.value.set(Math.round(x / 10) * 10 - 120, Math.round(z / 10) * 10); nubes.visible = u.nubesD.value.y > .01;
    const cerca = vuelos.find(v => Math.hypot(v.x - x, v.z - z) < v.r); if (cerca && cerca !== vuelo) traza(cerca); dragon.visible = !!vuelo && Math.hypot(vuelo.x - x, vuelo.z - z) < vuelo.r + 420; if (dragon.visible) cabeza.value += vuelo!.paso * dt;
    camara.updateMatrixWorld(); const lejos = mirada > .04; suelo.reparte(u.foco.value, lejos ? 2300 : 330 + Math.max(0, y) * 2); const alcance = lejos ? lejos0 : cerca0 + Math.min(tope, y * porAlto); piezas.reparte(u.foco.value, camara, alcance, P.fino); vida?.(dt, x, z, alcance);
  };
}
