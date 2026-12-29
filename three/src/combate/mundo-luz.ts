// Lo que comparten los materiales del mundo abierto: texturas en capas, luz de luna con sombra,
// luz de las farolas ya acumulada en un mapa, niebla y el hueco que deja ver al guerrero.
import * as THREE from 'three';
import type { Terreno } from './mundo-datos';

export const CAPA_MUNDO = 4;

async function capas(nombre: string, total: number, lado: number, hojas: [number, number], carpeta: string) {
  const img = await createImageBitmap(await (await fetch(`${import.meta.env.BASE_URL}${carpeta}/${nombre}.webp`)).blob(), { colorSpaceConversion: 'none', premultiplyAlpha: 'none' }), datos = new Uint8Array(lado * lado * 4 * total);
  const c = new OffscreenCanvas(lado, lado).getContext('2d', { willReadFrequently: true })!;
  for (let k = 0; k < total; k++) {
    c.clearRect(0, 0, lado, lado); c.drawImage(img, -(k % 4) * lado, -Math.floor(k / 4) * lado); const p = c.getImageData(0, 0, lado, lado).data;
    if (nombre === 'color' && k >= hojas[0] && k < hojas[1]) {           // el lienzo pierde el color donde no hay hoja: se rellena con el medio
      let r = 0, g = 0, b = 0, n = 1; for (let i = 0; i < p.length; i += 4) if (p[i + 3] > 200) { r += p[i]; g += p[i + 1]; b += p[i + 2]; n++; }
      for (let i = 0; i < p.length; i += 4) if (p[i + 3] < 40) { p[i] = r / n; p[i + 1] = g / n; p[i + 2] = b / n; }
    }
    datos.set(p, k * lado * lado * 4);
  }
  img.close(); const t = new THREE.DataArrayTexture(datos, lado, lado, total); t.format = THREE.RGBAFormat; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.anisotropy = 4; t.needsUpdate = true; return t;
}
function planos(a: Uint8Array, n: number, k: number, alfa = 255) {
  const m = n * n, d = new Uint8Array(m * 4); for (let i = 0; i < m; i++) { for (let q = 0; q < k; q++) d[i * 4 + q] = a[q * m + i]; if (k < 4) d[i * 4 + 3] = alfa; }
  const t = new THREE.DataTexture(d, n, n); t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.needsUpdate = true; return t;
}
function cotas(a: Float32Array, n: number) { const t = new THREE.DataTexture(a as Float32Array<ArrayBuffer>, n, n, THREE.RedFormat, THREE.FloatType); t.needsUpdate = true; return t; }
function normales(h: Float32Array, n: number, paso: number) {
  const d = new Uint8Array(n * n * 2);
  for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) {               // fila = x, columna = −z
    const k = j * n + i, dx = (h[Math.min(n - 1, j + 1) * n + i] - h[Math.max(0, j - 1) * n + i]) / (2 * paso), dz = -(h[j * n + Math.min(n - 1, i + 1)] - h[j * n + Math.max(0, i - 1)]) / (2 * paso), l = 1 / Math.hypot(dx, dz, 1); d[k * 2] = 127.5 - dx * l * 127.5; d[k * 2 + 1] = 127.5 - dz * l * 127.5;
  }
  const t = new THREE.DataTexture(d, n, n, THREE.RGFormat); t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.needsUpdate = true; return t;
}

export async function luzMundo(t: Terreno, luces: Uint8Array, flujo: Uint8Array, tiempo: THREE.IUniform<number>, viento: THREE.IUniform<number>, carpeta = 'mundo') {
  const i = t.indice, { total, hojas, suelos, lado } = i.capas, [color, relieve] = await Promise.all([capas('color', total, lado, [hojas, suelos], carpeta), capas('relieve', total, lado, [hojas, suelos], carpeta)]), n = i.n;
  return {
    capaColor: { value: color }, capaRelieve: { value: relieve }, mapaH: { value: cotas(t.h, n) }, mapaNivel: { value: cotas(t.nivel, n) }, mapaNormal: { value: normales(t.h, n, i.paso) }, mapaTrazos: { value: planos(t.trazos, n, 4) }, mapaSuelos: { value: planos(t.suelos, n, 4) },
    mapaLuces: { value: planos(luces, n, 3) }, mapaFlujo: { value: planos(flujo, (n + 1) / 2, 2) }, tiempo, viento, foco: { value: new THREE.Vector3() }, campo: { value: 0 }, corta: { value: 1 }, cieloAlto: { value: new THREE.Color(0x2b3a78) }, cieloBajo: { value: new THREE.Color(0x3a2f55) }
  };
}
export type Luces = Awaited<ReturnType<typeof luzMundo>>;

export const comun = (t: Terreno) => /* glsl */`
#define N_MAPA ${t.n}.
#define PASO ${t.indice.paso.toFixed(1)}
#define ORIGEN vec2(${t.x0.toFixed(1)}, ${(t.z0 + t.indice.lado).toFixed(1)})
#define HOJAS ${t.indice.capas.hojas}
#define SUELOS ${t.indice.capas.suelos}
precision highp sampler2DArray;
uniform float tiempo, viento, campo, corta; uniform vec3 foco, cieloAlto, cieloBajo;
uniform sampler2D mapaH, mapaNivel, mapaNormal, mapaTrazos, mapaSuelos, mapaLuces, mapaFlujo; uniform sampler2DArray capaColor, capaRelieve;
vec2 aCelda(vec2 p) { return vec2(ORIGEN.y - p.y, p.x - ORIGEN.x) / PASO; }
vec2 aMapa(vec2 p) { return (aCelda(p) + .5) / N_MAPA; }
float cota(vec2 p) { return texelFetch(mapaH, clamp(ivec2(aCelda(p) + .5), ivec2(0), ivec2(N_MAPA - 1.)), 0).r; }
float cotaFina(vec2 p) { vec2 q = aCelda(p), f = fract(q); ivec2 a = ivec2(floor(q)); f.x = 1. - f.x; ivec2 o = a + ivec2(1, 0); float d = texelFetch(mapaH, o, 0).r, r = texelFetch(mapaH, a + ivec2(0, 1), 0).r; return f.y > f.x ? mix(d, texelFetch(mapaH, o + ivec2(0, 1), 0).r, f.y) + (r - texelFetch(mapaH, o + ivec2(0, 1), 0).r) * f.x : mix(d, texelFetch(mapaH, a, 0).r, f.x) + (r - texelFetch(mapaH, a, 0).r) * f.y; }
vec3 normalSuelo(vec2 p) { vec2 q = textureLod(mapaNormal, aMapa(p), 0.).rg * 2. - 1.; return vec3(q.x, sqrt(max(.02, 1. - dot(q, q))), q.y); }
vec3 farol(vec2 p) { vec3 l = texture(mapaLuces, aMapa(p)).rgb; return l * l * 4.; }
float azar1(vec2 p);
float nube1(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(azar1(i), azar1(i + vec2(1., 0.)), f.x), mix(azar1(i + vec2(0., 1.)), azar1(i + 1.), f.x), f.y); }
float nube(vec2 p) { return nube1(p) * .6 + nube1(mat2(.8, .6, -.6, .8) * p * 2.3 + 5.1) * .28 + nube1(p * 5.1 + 9.7) * .12; }
float azar1(vec2 p) { vec3 q = fract(vec3(p.xyx) * .1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
`;
export const verticeLuz = /* glsl */`
#include <common>
#include <fog_pars_vertex>
#include <shadowmap_pars_vertex>
varying vec3 lugar; varying vec3 cara;
void acaba(vec3 mundo, vec3 n) {
  lugar = mundo; cara = n; vec4 worldPosition = vec4(mundo, 1.); vec4 mvPosition = viewMatrix * worldPosition; vec3 transformedNormal = normalize((viewMatrix * vec4(n, 0.)).xyz); gl_Position = projectionMatrix * mvPosition;
  #include <shadowmap_vertex>
  #include <fog_vertex>
}`;
export const fragmentoLuz = /* glsl */`
#include <common>
#include <fog_pars_fragment>
#include <bsdfs>
#include <lights_pars_begin>
#include <shadowmap_pars_fragment>
varying vec3 lugar; varying vec3 cara;
float luna() {
  #if defined(USE_SHADOWMAP) && NUM_DIR_LIGHT_SHADOWS > 0
    DirectionalLightShadow s = directionalLightShadows[0]; return receiveShadow ? getShadow(directionalShadowMap[0], s.shadowMapSize, s.shadowIntensity, s.shadowBias, s.shadowRadius, vDirectionalShadowCoord[0]) : 1.;
  #else
    return 1.;
  #endif
}
vec3 dirLuna() { return inverseTransformDirection(directionalLights[0].direction, viewMatrix); }
vec3 colorLuna() { return directionalLights[0].color; }
vec3 bana(vec3 n) { return mix(hemisphereLights[0].groundColor, hemisphereLights[0].skyColor, n.y * .5 + .5); }
vec3 cieloEn(vec3 r) { return mix(cieloBajo, cieloAlto, smoothstep(-.05, .7, r.y)); }
/** normal con el relieve de una capa, sin tangentes: se deducen de las derivadas */
vec3 conRelieve(vec3 n, vec2 uv, vec2 xy, float fuerza) {
  vec3 px = dFdx(lugar), py = dFdy(lugar); vec2 tx = dFdx(uv), ty = dFdy(uv); vec3 a = cross(py, n), b = cross(n, px), T = a * tx.x + b * ty.x, B = a * tx.y + b * ty.y; float k = inversesqrt(max(max(dot(T, T), dot(B, B)), 1e-20)); return normalize(n + (T * xy.x + B * xy.y) * k * fuerza);
}
float punteado() { return fract(52.982 * fract(dot(gl_FragCoord.xy, vec2(.06711, .00584)))); }
/** quita lo que se interpone entre la cámara y el guerrero */
void despeja(float alza) {
  if (corta < .5) return; vec3 eje = cameraPosition - foco; float l = length(eje); eje /= l; vec3 d = lugar - foco; float h = dot(eje, d); if (h < .5 || h > l || d.y < mix(alza, alza * .2, corta - 1.)) return;
  float r = length(d - h * eje), ancho = mix(mix(2.5, mix(5.4, 7.2, campo), smoothstep(1.4, 4., d.y)), 4.2, corta - 1.);   // al otear, solo un hueco alrededor del guerrero
  if (punteado() > smoothstep(ancho * .62, ancho, r)) discard;
}
void sale(vec3 c, float a) {
  gl_FragColor = vec4(c, a);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
  #include <fog_fragment>
}`;
export function material(t: Terreno, u: Luces, vertice: string, fragmento: string, mas: THREE.ShaderMaterialParameters = {}) {
  const { uniforms, ...resto } = mas;
  return new THREE.ShaderMaterial({ uniforms: { ...THREE.UniformsUtils.clone(THREE.UniformsLib.lights), ...THREE.UniformsUtils.clone(THREE.UniformsLib.fog), ...u, ...uniforms }, vertexShader: comun(t) + verticeLuz + vertice, fragmentShader: comun(t) + fragmentoLuz + fragmento, lights: true, fog: true, ...resto });
}
