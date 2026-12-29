// La luz de la Capital del Dragón: horas propias (tarde dorada, ocaso, hora azul y noche de neón) y lo que el
// sombreador de la senda no tiene: asfalto mojado, ventanas que se encienden, rótulos y emblemas de neón.
// Entra en los programas de dragon-luz.ts solo con `CAPITAL` definido; sin él, la senda se dibuja igual que siempre.
import type { Hora } from './dragon-luz';

export const HORAS_CAPITAL: Hora[] = [
  { sol: '#ffe4b4', fuerza: 1.80, dir: [-.50, .66, .46], sombra: '#6c78cc', alto: '#3a84dc', bajo: '#ffe0c4', velo: .0017, noche: .05, nubes: [122, 1], mota: '#fff2d0' },
  { sol: '#ffcc94', fuerza: 1.80, dir: [-.62, .54, .50], sombra: '#7868ba', alto: '#5a78cc', bajo: '#ffc8a4', velo: .0018, noche: .22, nubes: [60, 0], mota: '#ffc4da' },
  { sol: '#ff9c7a', fuerza: 1.62, dir: [-.62, .44, .60], sombra: '#6652ac', alto: '#4a40a0', bajo: '#ff9c90', velo: .0016, noche: .60, nubes: [0, 0], mota: '#ffd0a0' },
  { sol: '#b4aaff', fuerza: 1.08, dir: [-.52, .70, .42], sombra: '#4a4aa4', alto: '#1e2468', bajo: '#8c68b6', velo: .0026, noche: .95, nubes: [0, 0], mota: '#ffb060' },
  { sol: '#a4b4ff', fuerza: 1.02, dir: [-.50, .74, .38], sombra: '#42429e', alto: '#141a58', bajo: '#7450ae', velo: .0026, noche: 1, nubes: [0, 0], mota: '#ff9ad8' },
  { sol: '#acbeff', fuerza: 1.06, dir: [-.52, .70, -.44], sombra: '#40469e', alto: '#121a56', bajo: '#6456be', velo: .0022, noche: 1, nubes: [0, 0], mota: '#9ae4ff' },
  { sol: '#b8caff', fuerza: 1.18, dir: [-.56, .60, -.55], sombra: '#3c489c', alto: '#101a54', bajo: '#6a66c8', velo: .0016, noche: 1, nubes: [0, 0], mota: '#ffd0a0' },
  { sol: '#c8d8ff', fuerza: 1.28, dir: [-.56, .60, -.55], sombra: '#3e4aa0', alto: '#0f184e', bajo: '#7870d0', velo: .0013, noche: 1, nubes: [0, 0], mota: '#ffffff' },
];

/** la suma de muchos rótulos no quema el suelo: a más luz, más se contiene */
export const CONTIENE = /* glsl */`
#ifdef CAPITAL
vec3 farolC(vec2 p) { vec3 l = farol(p); return l * 1.15 / (1. + 1.05 * max(l.r, max(l.g, l.b))); }
#define farol farolC
#endif
`;
/** suelo mojado: el cielo y los rótulos se estiran hacia quien mira */
export const MOJADO = /* glsl */`
vec3 mojado_(vec3 c, vec2 p, vec3 N, float k, float ch) {
  vec3 V = normalize(lugar - cameraPosition); vec2 o = vec2(nube(p * 1.7 + tiempo * .30), nube(p * 1.7 - tiempo * .26 + 9.)) - .5; vec3 R = reflect(V, normalize(vec3(N.x * (1. - ch) + o.x * .09, 1.15, N.z * (1. - ch) + o.y * .09))); R.y = abs(R.y); vec2 d = normalize(R.xz + 1e-4);
  float F = mix(.12, .34, ch) + .60 * pow(1. - max(0., R.y), 3.); vec3 q = farol(p + d * 1.6) * .35 + farol(p + d * 4.5) * .55 + farol(p + d * 9.) * .55 + farol(p + d * 15.) * .40;
  float az = atan(R.z, -R.x) * 30.; q += mix(vec3(1., .62, .34), vec3(.42, .70, 1.), azar1(vec2(floor(az * .5), 4.))) * smoothstep(.62, .90, nube1(vec2(az, R.y * 5.))) * smoothstep(.95, .35, R.y) * ch * .34;   // ventanas altas, rotas por el agua
  return c * (1. - ch * .40 * k) + (q * nocheD * mix(1.1, 1.9, ch) + aireEn(R) * .42) * F * k;
}`;

export const SUELO_URBANO = /* glsl */`
/** calzada, bordillo y acera; devuelve cuánto charco hay */
float urbano(vec2 p, vec2 dx, vec2 dy, vec4 tr, float ruido, float fino, float ancho, float urbe, inout vec3 col, inout vec3 rel) {
  vec3 r1, r2; vec3 a = capa(8, p, dx, dy, 6., r1).rgb, b = capa(9, p, dx, dy, 4., r2).rgb; float e = max(fwidth(tr.r), .02), via = smoothstep(e, -e, tr.r), gris = dot(b, vec3(.333));
  a *= vec3(.33, .34, .43) * (.82 + .34 * smoothstep(.3, .7, ancho)) * (1. - .22 * smoothstep(.9, .3, abs(fract(tr.r * .29) - .5) * 2.) * step(tr.r, -1.5)); b = mix(vec3(gris), b, .7) * vec3(.54, .53, .61) * (.78 + .36 * ruido);
  float tactil = smoothstep(.16 + e, .16, abs(tr.r - 1.15)) * step(tr.a, 90.); vec2 g = fract(p * 3.4) - .5; b = mix(b, vec3(.52, .34, .05) * (.75 + .5 * smoothstep(.34, .24, length(g))), tactil * .75 * smoothstep(.5, .1, e));
  float bordillo = smoothstep(.30 + e, .30, tr.r) * (1. - via); b = mix(b, vec3(.36, .36, .40) * (.86 + .2 * fino), bordillo); a = mix(a, a * .45, smoothstep(-.34, -.10, tr.r) * via);
  col = mix(col, mix(b, a, via), urbe); r1.xy = mix(vec2(.5), r1.xy, .30); rel = mix(rel, mix(r2, r1, via), urbe); return urbe * smoothstep(.49, .60, ruido * .55 + ancho * .30 + .16 * smoothstep(-.9, -.1, tr.r) * via) * mix(.55, 1., via);
}`;

/** ventanas, escaparates, pantallas y rótulos: todo lo que da luz en las piezas */
export const VENTANAL = /* glsl */`
vec3 ventanal(vec2 g, float semilla, float tipo, vec3 n, vec3 V) {
  vec2 w = max(fwidth(g), vec2(1e-4)), i = floor(g), f = g - i; float lejos = smoothstep(.40, .95, max(w.x, w.y)), fila = azar1(vec2(i.y * 1.7 + 3., semilla)), h = azar1(i + semilla * vec2(3.1, 7.7)), h2 = azar1(i * 1.3 + semilla + 9.), prob = mix(.46, .22 + .62 * step(.42, fila), step(.65, tipo)) * (.30 + .70 * nocheD);
  vec3 l = mix(mix(vec3(1., .56, .24), vec3(1., .80, .50), h2), mix(vec3(.46, .74, 1.), vec3(.80, .94, 1.), h2), step(mix(.86, .48, tipo), azar1(i + 41.))); if (h2 > .965) l = vec3(1., .36, .74);
  float dentro = mix(1.25, .50, f.y) * (.82 + .18 * step(.5, fract(f.x * 3. + h * 7.))) * (1. - .45 * step(.62, h2) * step(f.x, .22 + .3 * h)), marco = smoothstep(.035, .035 + w.x * 1.3, min(f.x, 1. - f.x)) * smoothstep(.06, .06 + w.y * 1.3, min(f.y, 1. - f.y));
  vec3 R = reflect(-V, n); float F = .22 + .60 * pow(1. - max(0., dot(n, V)), 3.); vec3 vidrio = mix(vec3(.018, .026, .055), aireEn(R), F) + solC * pow(max(0., dot(R, solD)), 90.) * 1.4 * (1. - nocheD * .5); vidrio *= .82 + .30 * h;
  vec2 j = floor(g / vec2(3., 2.)); float m = azar1(j + semilla * 5.3); vec3 medio = mix(vec3(1., .66, .36), vec3(.62, .82, 1.), step(mix(.80, .45, tipo), azar1(j + 17.))) * (.16 + .84 * step(1. - prob * 1.05, m)) * .52;
  return mix((vidrio + step(h, prob) * l * dentro * mix(.85, 1.35, nocheD)) * mix(.30, 1., marco), vidrio + medio * mix(.4, 1., nocheD), lejos);
}
vec3 encendido(vec3 n, vec3 V) {
  vec4 t = texture(capaColor, vec3(vuv, float(vcapa))); vec3 a = pow(t.rgb, vec3(2.2));
  if (vcapa <= 42) { float brillo = pow(1. - max(0., dot(n, V)), 4.); return a * mix(1.0, 1.75, nocheD) + aireEn(reflect(-V, n)) * brillo * .3; }
  if (vcapa == 43) { vec2 q = vuv * vec2(1024., 512.); float raya = .86 + .14 * sin(q.y * 1.6) * smoothstep(1.2, .2, fwidth(q.y)); return a * mix(1.15, 1.9, nocheD) * raya * (.96 + .04 * sin(tiempo * 9. + vazar * 50.)) * (vtinta.r); }
  float falla = step(.93, fract(vazar * 7.31 + vtinta.g * 3.7)) * step(.55, azar1(vec2(floor(tiempo * 11.), vazar * 90.))), k = mix(.80, 1., nocheD) * (1. - .75 * falla);
  vec3 c = vtinta.rgb; return mix(vec3(.018, .018, .035), c * c * .10, .5) * t.b + c * t.g * t.g * 1.15 * k + mix(c, vec3(1.), .55) * smoothstep(.18, .62, t.r) * 1.75 * k;
}`;

/** pavimento de las piezas: tableros del puente y de la autopista, plazas en el aire y la azotea final */
export const PISO_URBANO = /* glsl */`
vec3 piso(vec3 n, float s, float ao, out vec3 brasa) {
  vec2 p = lugar.xz; float m = vcapa == 37 ? 6. : 4., ruido = nube(p * .11 + 7.), fino = nube(p * .55); vec3 col = pow(texture(capaColor, vec3(p / m, float(vcapa))).rgb, vec3(2.2)) * vtinta.rgb * 4.2 * (.80 + .36 * ruido); brasa = vec3(0.);
  for (int i = 0; i < 9; i++) { vec2 v = p - explas[i].xy; float R = explas[i].z, l = length(v); if (l > R || lugar.y < 20. || lugar.y < vbase - 1.) continue; int k = int(explas[i].w + .5);
    float x = emblema(k, v / (R * .62)), e = fwidth(x) + .004, dentro = step(l, R * .632), talla = smoothstep(-e, e, x) * dentro, filo = (1. - smoothstep(.018 - e * .5, .018 + e * .5, abs(x))) * dentro, gasta = .55 + .45 * smoothstep(.36, .52, fino * .6 + ruido * .4), an = atan(v.x, v.y), aro = (1. - smoothstep(.10, .10 + fwidth(l) * 1.5, abs(l - R * .72))) + (1. - smoothstep(.05, .05 + fwidth(l) * 1.5, abs(l - R * .76))) * step(.35, fract(an * 7.6394));
    vec3 tono = k == 7 ? vec3(1., .62, .20) : k == 0 ? vec3(.24, .82, 1.) : k == 4 ? vec3(.62, .52, 1.) : vec3(1., .42, .30); col = mix(col, vec3(.055, .055, .085), dentro * .45); col = mix(col, tono * .20, talla * gasta * .60); brasa = tono * (filo * .62 + talla * .045 + aro * .55) * gasta * (.35 + .65 * nocheD) * (.90 + .10 * sin(tiempo * 1.4 + l * .6)); }
  return col;
}`;
