// Terreno, agua y hierba. La misma rejilla de 16 × 16 celdas se reparte en trozos de 32 m o más
// alrededor de quien mira, y cada vértice lee su altura del mapa.
import * as THREE from 'three';
import type { Terreno } from './mundo-datos';
import { CAPA_MUNDO, material, type Luces } from './mundo-luz';

const Q = 16, BASE = 32, MAXIMO = 1600;
function rejilla() {
  const v: number[] = [], idx: number[] = [], w = Q + 1;
  for (let i = 0; i <= Q; i++) for (let j = 0; j <= Q; j++) v.push(i, 0, j);
  for (let i = 0; i < Q; i++) for (let j = 0; j < Q; j++) { const a = i * w + j, b = a + w; idx.push(a, b + 1, b, a, a + 1, b + 1); }       // la misma diagonal que `altura`
  const falda = (a: [number, number], b: [number, number]) => { for (let k = 0; k < Q; k++) { const p = (t: number) => [a[0] + (b[0] - a[0]) * t / Q, a[1] + (b[1] - a[1]) * t / Q], [x0, z0] = p(k), [x1, z1] = p(k + 1), o = v.length / 3; v.push(x0, 0, z0, x1, 0, z1, x1, 1, z1, x0, 1, z0); idx.push(o, o + 1, o + 2, o, o + 2, o + 3); } };
  falda([0, Q], [0, 0]); falda([Q, 0], [Q, Q]); falda([0, 0], [Q, 0]); falda([Q, Q], [0, Q]);
  const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(v, 3)); g.setIndex(idx); g.setAttribute('trozo', new THREE.InstancedBufferAttribute(new Float32Array(MAXIMO * 3), 3).setUsage(THREE.DynamicDrawUsage)); g.instanceCount = 0; return g;
}

export const SUELO_V = /* glsl */`
attribute vec3 trozo;
void main() { vec2 p = trozo.xy + position.xz * trozo.z / ${Q}.; float y = cota(p) - position.y * trozo.z * .09; acaba(vec3(p.x, y, p.y), normalSuelo(p)); }`;
const SUELO_F = /* glsl */`
uniform vec4 viejo;
vec4 capa(int k, vec2 uv, vec2 dx, vec2 dy, float m, out vec3 rel) { rel = textureGrad(capaRelieve, vec3(uv / m, float(SUELOS + k)), dx / m, dy / m).rgb; vec4 c = textureGrad(capaColor, vec3(uv / m, float(SUELOS + k)), dx / m, dy / m); c.rgb = pow(c.rgb, vec3(2.2)); return c; }
void suma(inout vec3 col, inout vec3 rel, int k, vec2 uv, vec2 dx, vec2 dy, float m, float w, vec3 tinte) { if (w < .004) return; vec3 r; vec3 c = capa(k, uv, dx, dy, m, r).rgb * tinte; col = mix(col, c, w); rel = mix(rel, r, w); }
void main() {
  vec2 p = lugar.xz; if (all(greaterThan(p, viejo.xy)) && all(lessThan(p, viejo.zw))) discard; despeja(2.4);
  vec2 dx = dFdx(p), dy = dFdy(p); vec2 m = aMapa(p); vec4 tr = (texture(mapaTrazos, m) * 255. - 128.) / 16., su = texture(mapaSuelos, m); float agua = (su.a * 255. - 128.) / 8., hierro = (su.b * 255. - 128.) / 16.; vec3 n = normalSuelo(p);
  float ruido = nube(p * .085 + 7.), fino = nube(p * .52), ancho = nube(p * .021 + 3.), orla = (ruido - .5) * 1.5 + (fino - .5) * .7;
  vec3 rel = vec3(.5, .5, .9), col = vec3(.03); float cuesta = 1. - n.y;
  vec3 verde = mix(mix(vec3(.50, .78, .55), vec3(1.05, .98, .50), smoothstep(.2, .8, ancho)), vec3(.62, .86, .50), ruido * .6);
  suma(col, rel, 0, p, dx, dy, 3.1, 1., verde * (.72 + .6 * ruido));
  suma(col, rel, 3, p, dx, dy, 3.3, smoothstep(.60, .80, ruido * .6 + ancho * .3 + fino * .2) * .75, vec3(.80, .78, .62)); suma(col, rel, 1, p, dx, dy, 3.4, smoothstep(.52, .22, ancho * .7 + ruido * .3) * .6, vec3(.70, .78, .60));
  suma(col, rel, 1, p, dx, dy, 3.4, smoothstep(.22, .75, su.r + orla * .25), vec3(1.05, .95, .85));
  suma(col, rel, 3, p, dx, dy, 3.6, smoothstep(.30, .62, su.g + orla * .1) * .85, vec3(.62, .60, .62));
  suma(col, rel, 4, p, dx, dy, 4., max(smoothstep(3.4, .8, agua + orla) * step(lugar.y, 24.), smoothstep(-3.2, -4.6, lugar.y + orla * .5)), vec3(.80, .78, .80));
  float cresta = smoothstep(.16, .30, cuesta + orla * .05); if (cresta > .004) { vec3 q = abs(n); vec2 uv = q.x > q.z ? p.yx * vec2(1., 0.) + vec2(0., lugar.y) : p * vec2(1., 0.) + vec2(0., lugar.y); vec2 a = dFdx(uv), b = dFdy(uv); if (dot(a, a) + dot(b, b) > 60. * (dot(dx, dx) + dot(dy, dy)) + 1.) { a = dx; b = dy; } suma(col, rel, 2, uv, a, b, 5.2, cresta, mix(vec3(1.25, 1.15, 1.02), vec3(.75, .92, .70), smoothstep(.45, .7, ruido)) * (.7 + .6 * fino)); }
  float senda = smoothstep(.75, -.45, tr.g + orla * 1.3); suma(col, rel, 3, p, dx, dy, 3., senda * .95, vec3(.86, .80, .76) * (.55 + .75 * ancho) * (1. - .30 * smoothstep(.5, .1, abs(tr.g + 1.7)) * fino)); suma(col, rel, 0, p, dx, dy, 3.1, senda * smoothstep(.56, .8, ruido * .6 + fino * .5) * .55, verde * .7);
  col = mix(col, pow(textureLod(capaColor, vec3(p / 3., float(SUELOS + 3)), 8.).rgb, vec3(2.2)) * vec3(.80, .72, .66) * (.6 + .7 * ruido), senda * .45);
  suma(col, rel, 6, p, dx, dy, 4.4, smoothstep(.5, -.5, tr.a + orla * .5), vec3(.62, .64, .72));
  float fierro = smoothstep(.6, -.6, hierro + orla); suma(col, rel, 5, p, dx, dy, 5., fierro, vec3(1.05, .90, .82) * (.35 + ruido * .75)); suma(col, rel, 3, p, dx, dy, 3.4, fierro * smoothstep(.52, .72, ancho * .5 + ruido * .5) * .75, vec3(.62, .50, .44)); col *= 1. - fierro * .75 * smoothstep(.60, .74, ruido * .45 + fino * .55);
  float mojado = max(max(smoothstep(4., -2., tr.a), fierro * .8), smoothstep(1.4, .1, agua) * .8);
  float bordillo = smoothstep(.34, .26, abs(tr.r - .12)); suma(col, rel, 6, p, dx, dy, 1.3, bordillo * step(tr.a, 0.), vec3(1.2, 1.2, 1.3));
  float calzada = smoothstep(.04, -.04, tr.r); suma(col, rel, 5, p, dx, dy, 4.2, calzada, vec3(.95, .95, 1.05)); col += calzada * smoothstep(.055, .03, abs(tr.r + .62)) * smoothstep(.25, .55, fino) * vec3(.20, .21, .22);
  float losas = smoothstep(.25, -.25, tr.b + orla * .75), gasto = smoothstep(.54, .70, ruido * .55 + ancho * .25 + fino * .22); suma(col, rel, 7, p, dx, dy, 3.6, losas * (1. - gasto * .92), mix(vec3(.56, .58, .60), vec3(.86, .82, .80), ancho) * (.62 + .5 * fino)); col = mix(col, col * vec3(.62, .85, .50), losas * smoothstep(.40, .70, ruido) * .55);
  float dist = length(cameraPosition - lugar); vec3 N = conRelieve(n, p, (rel.xy * 2. - 1.), .8 * smoothstep(90., 20., dist));
  float charco = mojado * smoothstep(.555, .60, ruido * .60 + fino * .40) * smoothstep(.2, .02, cuesta) * max(calzada, smoothstep(0., -.4, hierro) * .7); N = normalize(mix(N, vec3(0., 1., 0.), charco * .92)); col *= 1. - mojado * (.40 + .42 * charco);
  vec3 L = dirLuna(), V = normalize(cameraPosition - lugar), H = normalize(L + V); float luz = luna(); vec3 fl = farol(p);
  vec3 c = col * (colorLuna() * max(0., dot(N, L)) * luz + bana(N) + fl * (.75 + .5 * N.y)) * .5;
  vec3 R = reflect(-V, N); float F = pow(1. - max(0., dot(N, V)), 4.), liso = mix(.06, .55, mojado) * (1. - rel.b * .75) + charco * .55;
  // en el agua del asfalto se alargan hacia la cámara los letreros y las farolas
  vec2 va = normalize(p - cameraPosition.xz), al = vec2(-va.y, va.x); vec2 tiembla = al * (fino - .5) * 1.4 + N.xz * 1.5; vec3 neon = farol(p + va * 3. + tiembla) * .5 + farol(p + va * 6.5 + tiembla) * .3 + farol(p + va * 11. + tiembla) * .2; neon = pow(neon / (1. + neon * .5), vec3(1.35)); neon = max(vec3(0.), mix(vec3(dot(neon, vec3(.33))), neon, 1.6)); neon *= .62 + .55 * nube1(p * vec2(.8, 1.5) + (fino - .5) * 1.2);
  c += (cieloEn(R) * .34 + neon * mix(.9, .36, charco)) * liso * (.10 + .9 * F + charco * .34) + colorLuna() * luz * pow(max(0., dot(N, H)), mix(24., 160., charco)) * liso * .35;
  sale(c, 1.);
}`;
export const AGUA_V = /* glsl */`
attribute vec3 trozo; varying float hondo; varying vec2 corre;
void main() { vec2 p = trozo.xy + position.xz * trozo.z / ${Q}.; ivec2 q = clamp(ivec2(aCelda(p) + .5), ivec2(0), ivec2(N_MAPA - 1.)); float y = texelFetch(mapaNivel, q, 0).r; hondo = y - texelFetch(mapaH, q, 0).r; vec2 f = textureLod(mapaFlujo, aMapa(p), 0.).rg * 2.55 - 1.28; corre = vec2(f.y, -f.x); acaba(vec3(p.x, y - position.y * .4, p.y), vec3(0., 1., 0.)); }`;
const AGUA_F = /* glsl */`
varying float hondo; varying vec2 corre;
vec3 onda(vec2 p, float k) { return texture(capaRelieve, vec3(p * k, float(SUELOS + 2))).rgb * 2. - 1.; }
void main() {
  if (hondo < .01) discard; vec2 p = lugar.xz; float v = length(corre), t = tiempo; vec2 baja = v > .05 ? corre : vec2(.22, .13);
  float a = fract(t * .16), b = fract(t * .16 + .5), w = abs(a * 2. - 1.); vec2 q0 = p - baja * (a - .5) * 6., q1 = p - baja * (b - .5) * 6. + 3.7;
  vec2 riza = mix(onda(q0, .115).xy + onda(q0.yx + t * .05, .27).xy * .6, onda(q1, .115).xy + onda(q1.yx + t * .05, .27).xy * .6, w); float lejos = smoothstep(120., 20., length(cameraPosition - lugar));
  vec4 su = texture(mapaSuelos, aMapa(p)); riza *= 1. - .82 * su.g; float mar = smoothstep(-5.2, -5.9, lugar.y); vec2 ola = mar * vec2(cos(p.x * .21 + p.y * .13 + t * .9), cos(p.y * .24 - p.x * .09 + t * .7)) * .10; vec3 N = normalize(vec3(-(riza.x * (.16 + .14 * min(v, 1.5)) * mix(.3, 1., lejos) + ola.x), 1., -(riza.y * (.16 + .14 * min(v, 1.5)) * mix(.3, 1., lejos) + ola.y)));
  vec3 V = normalize(cameraPosition - lugar), L = dirLuna(), R = reflect(-V, N), H = normalize(L + V); float F = .03 + .97 * pow(1. - max(0., dot(N, V)), 5.), luz = luna(), somero = exp(-hondo * 1.35);
  vec2 lecho = p - riza * .35 * min(1., hondo); vec3 fondo = pow(texture(capaColor, vec3(lecho / 2.6, float(SUELOS + 3))).rgb, vec3(2.2)) * vec3(.62, .82, .78); float red = pow(1. - abs(onda(lecho + t * .12, .21).x + onda(lecho.yx - t * .1, .17).y), 7.) * somero; fondo *= 1. + red * 2.2;
  vec3 hondura = mix(vec3(.010, .075, .085), vec3(.006, .034, .070), smoothstep(.4, 4., hondo)), fl = farol(p + N.xz * 2.);
  vec3 c = mix(hondura * (colorLuna() * .55 * luz + bana(vec3(0., 1., 0.)) * .8 + fl * .5), fondo * (colorLuna() * .4 * luz + bana(vec3(0., 1., 0.)) * .5 + fl * .6), somero * .8);
  c += F * cieloEn(R) * 1.25 + farol(p + R.xz / max(.3, R.y) * 3.2) * (.05 + F * .9) + colorLuna() * luz * (pow(max(0., dot(N, H)), 260.) * 2.6 + pow(max(0., dot(N, H)), 40.) * .07);
  float margen = (su.a * 255. - 128.) / 8., encaje = texture(capaColor, vec3((mix(q0, q1, w) + riza * .3) * .31, 13.)).g, orilla = (1. - su.g) * smoothstep(-1.5, .3, margen + (encaje - .3) * 2.2) * smoothstep(.26, .02, hondo + (encaje - .3) * .30 + .04 * sin(t * 1.3 + p.x * .6 + p.y * .5)), rabion = smoothstep(.95, 1.9, v) * smoothstep(.36, .62, encaje + riza.x * .4); float espuma = clamp(orilla * .42 + rabion * .7, 0., 1.);
  c = mix(c, vec3(.30, .40, .46) * (colorLuna() * .5 * luz + bana(vec3(0., 1., 0.)) + fl) * .7, espuma); sale(c, clamp(.30 + hondo * 1.5 + espuma + F, 0., 1.));
}`;
const LADO_HIERBA = 132, SEPARA = .56;
const HIERBA_V = /* glsl */`
attribute vec2 mata; varying float punta; varying vec3 tono;
void main() {
  vec2 celda = floor(foco.xz / ${SEPARA}) + mata - ${LADO_HIERBA / 2}., a = vec2(azar1(celda), azar1(celda + 41.7)), p = (celda + a) * ${SEPARA}; vec2 m = aMapa(p); vec4 tr = (textureLod(mapaTrazos, m, 0.) * 255. - 128.) / 16., su = textureLod(mapaSuelos, m, 0.); vec3 n = normalSuelo(p); float agua = (su.a * 255. - 128.) / 8., hierro = (su.b * 255. - 128.) / 16.;
  float hay = smoothstep(.55, 1.5, tr.g + a.x * .7) * step(.6, tr.r) * step(.3, tr.b) * step(.5, tr.a) * step(.5, hierro) * step(1.7, agua + a.y) * step(.82, n.y) * (1. - su.g) * smoothstep(.95, .35, su.r + a.y * .35); float d = length(p - foco.xz) / ${(LADO_HIERBA / 2 * SEPARA).toFixed(1)}; hay *= smoothstep(1., .82, d) * step(.12, azar1(celda + 9.));
  float g = a.x * 6.283, s = sin(g), c = cos(g), k = hay * (.62 + .75 * a.y) * mix(.7, 1.25, azar1(floor(p / 5.))); vec3 q = position * vec3(1.15, k, 1.15); q.xz = mat2(c, -s, s, c) * q.xz; float y = position.y; float sopla = sin(tiempo * 1.7 + p.x * .35 + p.y * .22) * .5 + sin(tiempo * 3.1 + p.x * .9) * .22 + .35; q.xz += vec2(.20, .13) * sopla * viento * y * y * k; vec2 huye = p - foco.xz; float cerca = 1. - smoothstep(.25, 1.1, length(huye)); q.xz += normalize(huye + .001) * cerca * y * .35; q.y *= 1. - .6 * cerca;
  punta = y; float mancha = smoothstep(.2, .8, nube(p * .021 + 3.)); tono = mix(vec3(.030, .080, .034), vec3(.105, .115, .034), mancha) * (.7 + .6 * a.x) * (.8 + .4 * azar1(floor(p / 3.) + 3.)); vec3 w = vec3(p.x, cotaFina(p) - .03, p.y) + q; if (hay < .1) w = vec3(p.x, -999., p.y); acaba(w, normalize(n + vec3(0., .6, 0.)));
}`;
const HIERBA_F = /* glsl */`
varying float punta; varying vec3 tono;
void main() { vec3 n = normalize(cara), L = dirLuna(), V = normalize(cameraPosition - lugar); float luz = luna(); vec3 c = tono * mix(.32, 1.5, punta) * (colorLuna() * luz * (max(0., dot(n, L)) * .8 + .5 * pow(max(0., dot(-V, L)), 3.)) + bana(n) + farol(lugar.xz) * .9) * .62; sale(c, 1.); }`;

/** otros sombreadores para el mismo terreno; sin nada, los del mundo abierto */
export interface EstiloSuelo { suelo: string; agua: string; hierbaV: string; hierbaF: string; ladoHierba: number; mas: THREE.ShaderMaterialParameters }

export class Suelo {
  readonly grupo = new THREE.Group(); private suelo = rejilla(); private mar = rejilla(); private moja: Uint8Array[] = []; private ultimo = new THREE.Vector3(1e9, 0, 0); private antes = 0; readonly hierba: THREE.Mesh; readonly agua: THREE.Mesh;
  private t: Terreno;
  constructor(t: Terreno, u: Luces, estilo?: EstiloSuelo) {
    const mas = estilo?.mas, LADO_H = estilo?.ladoHierba ?? LADO_HIERBA;
    this.t = t; const [e0, e1, s0, s1] = t.indice.viejo, [cx, cz] = t.indice.centro; const viejo = { value: new THREE.Vector4(s0 + cx + .05, cz - e1 + .05, s1 + cx - .05, cz - e0 - .05) };
    const m = new THREE.Mesh(this.suelo, material(t, u, SUELO_V, estilo?.suelo ?? SUELO_F, { ...mas, uniforms: { viejo } })); m.receiveShadow = true;
    this.agua = new THREE.Mesh(this.mar, material(t, u, AGUA_V, estilo?.agua ?? AGUA_F, { ...mas, transparent: true, depthWrite: true })); this.agua.receiveShadow = true; this.agua.renderOrder = 2;
    const g = new THREE.InstancedBufferGeometry(), v: number[] = [], idx: number[] = []; let s = 7; const r = () => (s = s * 16807 % 2147483647) / 2147483647;
    for (let k = 0; k < 6; k++) { const a = r() * 6.28, d = r() * .22, x = Math.sin(a) * d, z = Math.cos(a) * d, b = r() * 6.28, w = .018 + r() * .014, h = .28 + r() * .34, l = .05 + r() * .16, c = Math.cos(b), q = Math.sin(b), o = v.length / 3; for (const [t2, an] of [[0, 1], [.55, .8], [1, 0]]) for (const e of an ? [-1, 1] : [0]) v.push(x + c * w * an * e + q * l * t2 * t2, h * t2, z - q * w * an * e + c * l * t2 * t2); idx.push(o, o + 1, o + 3, o, o + 3, o + 2, o + 2, o + 3, o + 4); }
    g.setAttribute('position', new THREE.Float32BufferAttribute(v, 3)); g.setIndex(idx); const mata = new Float32Array(LADO_H ** 2 * 2); for (let i = 0; i < LADO_H ** 2; i++) { mata[i * 2] = i % LADO_H; mata[i * 2 + 1] = Math.floor(i / LADO_H); } g.setAttribute('mata', new THREE.InstancedBufferAttribute(mata, 2)); g.instanceCount = LADO_H ** 2;
    this.hierba = new THREE.Mesh(g, material(t, u, estilo?.hierbaV ?? HIERBA_V, estilo?.hierbaF ?? HIERBA_F, { ...mas, side: THREE.DoubleSide })); this.hierba.receiveShadow = true;
    this.grupo.add(m, this.agua, this.hierba); for (const o of this.grupo.children) { o.frustumCulled = false; o.layers.set(CAPA_MUNDO); }
    // qué trozos de 32 m tienen agua, y sus agrupaciones de 64, 128…
    const w = t.indice.lado / BASE, c0 = new Uint8Array(w * w), paso = BASE / t.indice.paso; for (let i = 0; i < w; i++) for (let j = 0; j < w; j++) { let si = 0; for (let a = 0; a <= paso && !si; a++) for (let b = 0; b <= paso; b++) { const k = t.celda(i * paso + a, j * paso + b); if (t.nivel[k] > t.h[k]) { si = 1; break; } } c0[i * w + j] = si; }
    this.moja.push(c0); for (let q = w; q > 1; q >>= 1) { const a = this.moja[this.moja.length - 1], h = q >> 1, b = new Uint8Array(h * h); for (let i = 0; i < q; i++) for (let j = 0; j < q; j++) b[(i >> 1) * h + (j >> 1)] |= a[i * q + j]; this.moja.push(b); }
  }
  /** reparte los trozos alrededor de `c` hasta `alcance` metros */
  reparte(c: THREE.Vector3, alcance: number) {
    if (this.ultimo.distanceToSquared(c) < 16 && Math.abs(this.antes - alcance) < 8) return; this.ultimo.copy(c); this.antes = alcance; const a = this.suelo.getAttribute('trozo') as THREE.InstancedBufferAttribute, b = this.mar.getAttribute('trozo') as THREE.InstancedBufferAttribute; let n = 0, m = 0; const { x0, z0 } = this.t, niveles = this.moja.length - 1;
    const baja = (i: number, j: number, k: number) => {
      const s = BASE << k, x = x0 + i * s, z = z0 + j * s, dx = Math.max(x - c.x, 0, c.x - x - s), dz = Math.max(z - c.z, 0, c.z - z - s), d = Math.hypot(dx, dz); if (d > alcance) return;
      if (k && d < s * 1.5) { for (const [p, q] of [[0, 0], [0, 1], [1, 0], [1, 1]]) baja(i * 2 + p, j * 2 + q, k - 1); return; }
      if (n < MAXIMO) a.setXYZ(n++, x, z, s); const w = this.t.indice.lado / s; if (this.moja[k][i * w + j] && m < MAXIMO) b.setXYZ(m++, x, z, s);
    };
    baja(0, 0, niveles); this.suelo.instanceCount = n; this.mar.instanceCount = m; for (const [q, l] of [[a, n], [b, m]] as const) { q.clearUpdateRanges(); q.addUpdateRange(0, l * 3); q.needsUpdate = true; }
  }
}
