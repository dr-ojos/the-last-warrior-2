// La niebla de La Senda del Dragón: dos mantos que siguen el terreno suavizado, así que llenan solos las hondonadas,
// se agarran al agua y se deshacen en las lomas. Reciben la sombra de los árboles y se abren alrededor del guerrero.
import * as THREE from 'three';
import type { Terreno } from './mundo-datos';
import { CAPA_MUNDO, material, type Luces } from './mundo-luz';
import { CIELO, DECLARA, MAS, type LuzDragon } from './dragon-luz';

const REDUCE = 4, LARGO = 230, CAPAS = 2;
/** Cota del terreno alisada (rojo) y cuánta humedad guarda cada sitio (verde). */
function hondonadas(t: Terreno) {
  const m = Math.ceil(t.n / REDUCE), paso = t.indice.paso * REDUCE, a = new Float32Array(m * m), b = new Float32Array(m * m), agua = new Float32Array(m * m);
  for (let j = 0; j < m; j++) for (let i = 0; i < m; i++) { const x = t.x0 + i * paso, z = t.z0 + j * paso, h = t.altura(x, z), w = t.agua(x, z), k = j * m + i; agua[k] = w > h + .05 ? 1 : 0; a[k] = Math.max(h, agua[k] ? w : h); }
  const alisa = (v: Float32Array, r: number) => { for (const [dx, dy] of [[1, 0], [0, 1]]) { for (let j = 0; j < m; j++) for (let i = 0; i < m; i++) { let s = 0; for (let q = -r; q <= r; q++) s += v[Math.max(0, Math.min(m - 1, j + dy * q)) * m + Math.max(0, Math.min(m - 1, i + dx * q))]; b[j * m + i] = s / (r * 2 + 1); } v.set(b); } };
  for (let j = 0; j < m; j++) for (let i = 0; i < m; i++) { let s = a[j * m + i]; for (let q = -1; q <= 1; q++) for (let p = -1; p <= 1; p++) s = Math.min(s, a[Math.max(0, Math.min(m - 1, j + q)) * m + Math.max(0, Math.min(m - 1, i + p))] + 1.5 * Math.hypot(p, q)); b[j * m + i] = s; } a.set(b);      // el fondo del valle manda sobre sus paredes
  alisa(a, 2); alisa(a, 1); alisa(agua, 2); alisa(agua, 1);
  const d = new Uint16Array(m * m * 2), f = THREE.DataUtils.toHalfFloat; for (let k = 0; k < m * m; k++) { d[k * 2] = f(a[k]); d[k * 2 + 1] = f(Math.min(1, agua[k] * 2.2)); }
  const q = new THREE.DataTexture(d, m, m, THREE.RGFormat, THREE.HalfFloatType); q.minFilter = q.magFilter = THREE.LinearFilter; q.needsUpdate = true; return { mapa: q, marco: new THREE.Vector4(t.x0 - paso / 2, t.z0 - paso / 2, 1 / (m * paso), 0) };
}

export class Niebla {
  readonly malla: THREE.Mesh; private centro = { value: new THREE.Vector2() }; private bruma = { value: 0 };
  constructor(t: Terreno, u: Luces & LuzDragon) {
    const { mapa, marco } = hondonadas(t), g = new THREE.InstancedBufferGeometry(), p = new THREE.PlaneGeometry(LARGO, LARGO, 70, 70).rotateX(-Math.PI / 2); g.setAttribute('position', p.getAttribute('position')); g.setIndex(p.getIndex()); g.setAttribute('capa', new THREE.InstancedBufferAttribute(new Float32Array([0, 1.4]), 1)); g.instanceCount = CAPAS;
    const V = DECLARA + /* glsl */`
uniform sampler2D hondo; uniform vec4 marco; uniform vec2 centro; attribute float capa; varying float piso_, humedo, lejos, ancho_, junta;
void main() { vec2 p = position.xz + centro; vec2 h = textureLod(hondo, (p - marco.xy) * marco.z, 0.).rg; piso_ = capa; humedo = h.g; lejos = length(position.xz) / ${(LARGO / 2).toFixed(1)};
  float y = h.r + .7 + capa * (1.25 + .9 * h.g) + sin(p.x * .06 + tiempo * .25 + capa * 2.) * .35 + sin(p.y * .045 - tiempo * .2) * .35; 
  float plaza = smoothstep(-1., 7., (textureLod(mapaTrazos, aMapa(p), 0.).a * 255. - 128.) / 16.); ancho_ = nube1((p + tiempo * vec2(.35, .85) * (.7 + .3 * capa)) * .042 + capa * 7.) * .62; junta = (.55 + .75 * humedo + .30 * smoothstep(2., 7., y - cota(p))) * mix(.35, 1., plaza);      // los bancos anchos se calculan en la malla: en cada píxel costaban el doble
  acaba(vec3(p.x, y, p.y), vec3(0., 1., 0.)); }`;
    const F = DECLARA + CIELO + /* glsl */`
uniform float bruma; varying float piso_, humedo, lejos, ancho_, junta;
void main() {
  vec2 p = lugar.xz, v = tiempo * vec2(.35, .85) * (.7 + .3 * piso_); float q = junta * bruma, bajo = .66 - q * .34; if (ancho_ + .38 < bajo) discard;
  float n = ancho_ + nube1((p + v * 1.5) * .115 + piso_ * 3.) * .38, a = smoothstep(bajo, .80 - q * .30, n) * smoothstep(1., .72, lejos) * smoothstep(6., 20., length(p - foco.xz)); if (a < .01) discard;
  float alza = lugar.y - cotaFina(p); a *= smoothstep(.0, 2.3, alza) * smoothstep(15., 6., alza) * min(.82, .46 + .34 * humedo + .24 * q) * (1. - piso_ * .12); if (a < .01) discard;
  vec3 ve = normalize(lugar - cameraPosition); float sol = luna(), da = smoothstep(.50, .74, n * .8 + .12 + .25 * (n - .5));                                                      // la cresta de cada banco coge el sol; donde cae la sombra de un árbol se apaga
  vec3 c = mix(mix(mix(sombraC, altoC, .35) * 1.25, aireEn(normalize(ve + vec3(0., .16, 0.))), .66), mix(solC, vec3(1.), .35) * mix(.84, .52, nocheD), sol * (.16 + .62 * da)); a *= .72 + .28 * da; if (nocheD > .02) { vec3 f = farol(p); c += f / (1. + max(f.r, max(f.g, f.b))) * nocheD * .55; }
  sale(revela(c), a);
}`;
    this.malla = new THREE.Mesh(g, material(t, u, V, F, { ...MAS, uniforms: { hondo: { value: mapa }, marco: { value: marco }, centro: this.centro, bruma: this.bruma }, transparent: true, depthWrite: false, side: THREE.DoubleSide })); this.malla.frustumCulled = false; this.malla.receiveShadow = true; this.malla.layers.set(CAPA_MUNDO); this.malla.renderOrder = 2.5;
  }
  /** sigue al guerrero a saltos de un cuadro para que la malla no tiemble; `cuanta` es la bruma del capítulo */
  paso(x: number, z: number, cuanta: number) { const s = LARGO / 70; this.centro.value.set(Math.round((x - 38) / s) * s, Math.round(z / s) * s); this.bruma.value = cuanta; this.malla.visible = cuanta > .02; }
}

/** Lo que haría el objetivo: esquinas en penumbra y el resplandor del sol entrando por arriba. Centra la mirada en el guerrero y separa el fondo. */
export function lente(u: Luces & LuzDragon) {
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 3, -1, 0, -1, 3, 0], 3));
  const m = new THREE.Mesh(g, new THREE.ShaderMaterial({ ...MAS, uniforms: { ...u }, vertexShader: DECLARA + 'varying vec2 q; varying float lado; void main() { q = position.xy; lado = clamp(dot(solD, vec3(viewMatrix[0][0], viewMatrix[1][0], viewMatrix[2][0])) * 1.4, -1., 1.); gl_Position = vec4(position.xy, 0., 1.); }',
    fragmentShader: DECLARA + 'varying vec2 q; varying float lado; void main() { float r = length(q * vec2(.80, .92) + vec2(0., .06)), v = smoothstep(.66, 1.42, r) * .40, alto = smoothstep(-.1, 1.25, q.y) * smoothstep(-1.5, 1.1, q.x * lado); vec3 luz = solC * alto * alto * mix(.075, .035, nocheD); gl_FragColor = vec4(luz * (1. - v * .5) + sombraC * v * .035, v); }',
    transparent: true, depthWrite: false, depthTest: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor })); m.frustumCulled = false; m.layers.set(CAPA_MUNDO); m.renderOrder = 50; return m;
}
