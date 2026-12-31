// La luz pintada de La Senda del Dragón: sol y sombra en dos tonos con el canto apenas difuminado, sombras azules,
// aire que aclara lo lejano y colores que cambian con el capítulo. Usa los mismos mapas que el mundo abierto.
import * as THREE from 'three';
import { MECE } from './mundo-piezas';
import { CONTIENE, MOJADO, PISO_URBANO, SUELO_URBANO, VENTANAL } from './capital-luz';

/** una hora del día para cada capítulo, del alba a la noche de la cumbre; la dirección va hacia el sol */
export interface Hora { sol: string; fuerza: number; dir: [number, number, number]; sombra: string; alto: string; bajo: string; velo: number; noche: number; /** mar de nubes: altura y cuánto */ nubes: [number, number]; mota: string; /** cuánta niebla se posa en las hondonadas */ bruma?: number }
export const HORAS: Hora[] = [
  { sol: '#ffd8b8', fuerza: 1.62, dir: [-.50, .56, -.66], sombra: '#7276c4', alto: '#4a82d8', bajo: '#ffcdb4', velo: .0021, noche: .30, nubes: [-40, 0], mota: '#fff0d8', bruma: 0.75 },
  { sol: '#ffeec4', fuerza: 2.10, dir: [-.66, .58, -.26], sombra: '#6a7ccc', alto: '#2f7cdc', bajo: '#cfe9ff', velo: .0020, noche: 0, nubes: [10, 0], mota: '#ffc4da', bruma: 0.34 },
  { sol: '#fff0cc', fuerza: 2.15, dir: [-.76, .56, .30], sombra: '#647ed2', alto: '#2470d8', bajo: '#c6ebff', velo: .0019, noche: 0, nubes: [21, .75], mota: '#fff2b0', bruma: 0.42 },
  { sol: '#fdf0a8', fuerza: 2.15, dir: [-.56, .60, -.52], sombra: '#3c6c90', alto: '#3a8cb8', bajo: '#b4e6cc', velo: .0040, noche: .45, nubes: [20, 0], mota: '#c8ff8a', bruma: 0.85 },
  { sol: '#ffe6b4', fuerza: 2.10, dir: [-.78, .54, .32], sombra: '#6684d4', alto: '#4288d8', bajo: '#cfe4f2', velo: .0022, noche: .10, nubes: [88, .85], mota: '#eef6ff', bruma: 0.66 },
  { sol: '#ffb67c', fuerza: 2.05, dir: [-.68, .42, -.46], sombra: '#74509e', alto: '#5a56b4', bajo: '#ffb274', velo: .0024, noche: .55, nubes: [112, .5], mota: '#ff6a34', bruma: 0.62 },
  { sol: '#b4ccff', fuerza: 1.15, dir: [-.56, .62, -.55], sombra: '#3a4898', alto: '#141d56', bajo: '#7484d0', velo: .0019, noche: 1, nubes: [150, 1], mota: '#ffffff', bruma: 0.8 },
  { sol: '#c4d6ff', fuerza: 1.20, dir: [-.56, .62, -.55], sombra: '#3c489c', alto: '#10184c', bajo: '#8c82d8', velo: .0016, noche: 1, nubes: [176, 1], mota: '#ffffff', bruma: 0.55 },
];
/** luces que alumbran de verdad a la vez, y cuerpos que les hacen sombra */
export const VIVAS = 8, CUERPOS = 5;
function mesa() { const t = new THREE.DataTexture(new Float32Array(VIVAS * 3 * 4), VIVAS, 3, THREE.RGBAFormat, THREE.FloatType); t.needsUpdate = true; return t; }
export function luzDragon() {
  return {
    /** centro (x, z), radio y número de las luces encendidas */ ambito: { value: new THREE.Vector4() }, /** luces vivas y cuerpos que les hacen sombra, en 8 × 3 puntos */ lumbres: { value: mesa() },
    solC: { value: new THREE.Color() }, sombraC: { value: new THREE.Color() }, altoC: { value: new THREE.Color() }, bajoC: { value: new THREE.Color() }, motaC: { value: new THREE.Color() }, solD: { value: new THREE.Vector3(0, 1, 0) },
    velo: { value: .002 }, nocheD: { value: 0 }, avance: { value: 0 }, nubesD: { value: new THREE.Vector2(-40, 0) }, abierta: { value: 0 }, /** x, z, radio y emblema de cada explanada; la última es la cumbre */ explas: { value: Array.from({ length: 9 }, () => new THREE.Vector4(0, 0, -1, 0)) },
  };
}
export type LuzDragon = ReturnType<typeof luzDragon>;
export const MAS: THREE.ShaderMaterialParameters = { fog: false, toneMapped: false };

export const DECLARA = /* glsl */`
uniform vec3 solC, sombraC, altoC, bajoC, motaC, solD; uniform float velo, nocheD, avance, abierta; uniform vec2 nubesD;
`;
/** cielo pintado: el mismo que se ve arriba tiñe lo lejano y se refleja en el agua */
export const CIELO = /* glsl */`
vec3 aireEn(vec3 r) { float h = max(0., r.y); vec3 c = mix(bajoC, altoC, 1. - exp(-h * 3.2)); float s = max(0., dot(r, solD)); return c + solC * (pow(s, 6.) * .16 + pow(s, 40.) * .25) * (1. - nocheD * .7); }
vec3 revela(vec3 c) { float m = max(c.r, max(c.g, c.b)), k = m > .62 ? (.62 + .38 * (1. - exp(-(m - .62) / .38))) / m : 1.; return c * k; }
`;
const por = (n: number, f: (i: number) => string, une: string) => Array.from({ length: n }, (_, i) => f(i)).join(une);
/** las luces vivas, útiles en vértices y en píxeles. `ambito` es el círculo donde alumbra alguna y cuántas hay: fuera de él no se calcula nada */
const VIVA = /* glsl */`
#ifndef CAPITAL
uniform vec4 ambito; uniform highp sampler2D lumbres;                       // fila 0: sitio y alcance; 1: color; 2: cuerpos.
#define VIVA(i) texelFetch(lumbres, ivec2(i, 0), 0)
#define TONO_VIVA(i) texelFetch(lumbres, ivec2(i, 1), 0).rgb
float cuerpo(int j, vec3 p, vec3 L, vec2 v, float l2) { vec4 c = texelFetch(lumbres, ivec2(j, 2), 0); if (c.w < .1) return 1.; float k = clamp(dot(c.xz - p.xz, v) / l2, 0., 1.); vec2 a = p.xz + v * k - c.xz; float d2 = dot(a, a), w = .20 + .09 * k * sqrt(l2); if (d2 > w * w * 2.25) return 1.; float h = mix(p.y, L.y, k) - c.y; return 1. - .82 * (1. - smoothstep(w * .72, w * 1.5, sqrt(d2))) * smoothstep(c.w + .12, c.w - .25, h) * smoothstep(-.6, -.1, h) * smoothstep(1., .97, k); }
float tapado(vec3 p, vec3 L) { vec2 v = L.xz - p.xz; float l2 = max(dot(v, v), .01); return ${por(CUERPOS, j => `cuerpo(${j}, p, L, v, l2)`, ' * ')}; }
vec3 una(int i, vec3 p, vec3 n, float blando, float borde, bool sombra) {
  vec4 u = VIVA(i); vec3 d = u.xyz - p; float a = u.w, q = dot(d, d), r = q / (a * a + 1e-4); if (r > 1.) return vec3(0.); float k = 1. - r; k *= k; float c = dot(d, n) / max(sqrt(q), .05), da = mix(smoothstep(-.06, .34, c) * .85 + smoothstep(.45, .62, c) * .15, .62 + .38 * smoothstep(-.7, .5, c), blando);
  float v = k * .55 + smoothstep(.40, .60, k + borde) * .30 + smoothstep(.72, .90, k + borde) * .45; if (sombra) v *= tapado(p, u.xyz); return TONO_VIVA(i) * mix(vec3(1., .80, .66), vec3(1.), smoothstep(.05, .5, k)) * v * da; }
/** luz viva en un punto; \`blando\` 1 para hojas y hierba, que la dejan pasar; \`borde\` mueve el canto de cada escalón. Sin bucles: con uno, este suelo costaba 10 ms más en Metal */
vec3 lumbre(vec3 p, vec3 n, float blando, float borde, bool sombra) {
  vec2 o = p.xz - ambito.xy; if (dot(o, o) > ambito.z * ambito.z) return vec3(0.);
  vec3 s = ${por(VIVAS, i => `una(${i}, p, n, blando, borde, ${i < 3 ? 'sombra' : 'false'})`, ' + ')};
  return s / (1. + .42 * max(s.r, max(s.g, s.b))); }                    // con techo: dos braseros juntos no queman la piedra clara
vec3 lumbrePieza(vec3 p, vec3 n, float borde) { vec2 o = p.xz - ambito.xy; if (dot(o, o) > ambito.z * ambito.z) return vec3(0.); vec3 s = ${por(5, i => `una(${i}, p, n, .10, borde, false)`, ' + ')}; return s / (1. + .42 * max(s.r, max(s.g, s.b))); }
#endif
`;
/** fuego y faroles: las luces fijas del mapa respiran y las más próximas laten, tiñen y proyectan la sombra de quien pasa */
const LUMBRE = VIVA + /* glsl */`
#ifndef CAPITAL
vec3 farolD(vec2 p) { return farol(p) * (.74 + .10 * sin(p.x * .31 + tiempo * 6.1) * sin(p.y * .27 + tiempo * 4.3)); }
/** la llama alargada sobre el agua quieta */
vec3 reflejo(int i, vec3 R, float rl) { vec4 u = VIVA(i); vec3 d = u.xyz - lugar; float dl = max(length(d.xz), .1), a = u.w * 2.2; if (dl > a) return vec3(0.); float lado = length(d.xz / dl - R.xz / rl), alza = abs(d.y / dl - R.y / rl); return TONO_VIVA(i) * (smoothstep(.22, .03, lado) * smoothstep(.95, .10, alza) * 1.5 + smoothstep(.60, .0, lado) * smoothstep(1.6, .1, alza) * .35) * (1. - dl / a); }
vec3 espejo(vec3 R) { float rl = max(length(R.xz), .05); return ${por(VIVAS, i => `reflejo(${i}, R, rl)`, ' + ')}; }
/** musgo, churretes de lluvia y pie oscurecido de lo que lleva siglos al raso */
void envejece(inout vec3 col, vec3 lisa, float sube, float verde) {
  float vert = 1. - abs(lisa.y), a = dot(lugar.xz, vec2(abs(lisa.z), -abs(lisa.x)) * vec2(1., sign(lisa.x * lisa.z + 1e-4))), chorro = nube1(vec2(a * 3.1, lugar.y * .26)) * .65 + nube1(vec2(a * 8.3, lugar.y * .5 + 4.)) * .35, grano = nube1(lugar.xz * 3.1 + lugar.y * 2.3);
  col *= 1. - .34 * vert * smoothstep(.52, .70, chorro); col *= 1. + .10 * vert * smoothstep(.44, .30, chorro); float m = verde * smoothstep(.60, .70, nube1(lugar.xz * .62 + lugar.y * .5) * .62 + max(0., lisa.y) * .13 + smoothstep(1.1, 0., sube) * .20 + (grano - .5) * .42); col = mix(col, vec3(.15, .25, .055) * (.55 + .95 * grano), m * .82);
}
#endif
`;
const PINTA = CIELO + CONTIENE + LUMBRE + /* glsl */`
float nubeSombra(vec2 p) { return 1. - .75 * smoothstep(.52, .60, nube(p * .0075 + tiempo * vec2(.010, .016))) * (1. - nocheD); }
/** 0 sombra, 1 sol, con el canto casi duro */
/** sombra ancha de copas, casas y rocas: 1 al raso; donde no llega el mapa de sombras hace su papel */
float abrigo(vec2 p) { return texture(mapaLuces, aMapa(p)).a; }
float lejosSombra() { vec2 v = lugar.xz - foco.xz; return smoothstep(40., 52., length(v)); }
float toca(vec3 n) { float l = lejosSombra(), s = luna(); if (l > 0.) s *= mix(1., smoothstep(.62, .80, abrigo(lugar.xz + solD.xz / max(.35, solD.y) * 3.5)), l); return smoothstep(.02, .16, dot(n, dirLuna())) * s * nubeSombra(lugar.xz); }
/** lo que el relieve gana o pierde de sol, en dos escalones */
float rasante(vec3 fina, vec3 lisa) { float d = dot(fina - lisa, dirLuna()); return smoothstep(.02, .20, d) * .26 + smoothstep(.16, .40, d) * .16 - smoothstep(.02, .22, -d) * .24 - smoothstep(.18, .45, -d) * .16; }
vec3 banado(vec3 col, vec3 n, float s, float ao) {
  #ifndef CAPITAL
    float lado = dot(n, vec3(.80, 0., .59)); vec3 baja = (sombraC + (bajoC * .62 - sombraC) * clamp(lado * .30 + .06, 0., .30)) * ((.60 + .40 * n.y + .20 * lado) * ao),      // el cielo también tiene un lado: lo que está en sombra conserva su forma
  #else
    vec3 baja = sombraC * (.62 + .38 * n.y) * ao,
  #endif
   da = solC * (.90 + .16 * smoothstep(.55, .62, dot(n, dirLuna()))); 
  float canto = s * (1. - s) * 4.; vec3 brasa = col * col * 1.6 + col * .35;   // en el borde de la sombra el color se enciende
  return col * (mix(baja, da, s) + bajoC * (.10 + .10 * max(0., -n.y) + .05 * (1. - s)) * ao) + brasa * solC * canto * .22 * (1. - nocheD * .6); }
void pon(vec3 c, float a) {
  vec3 v = lugar - cameraPosition; float d = length(v); v /= d; 
  #ifndef CAPITAL
    float hondo_ = clamp(1.08 - 2.6 * max(c.r, max(c.g, c.b)), 0., 1.), f = 1. - exp(-pow(d * velo * (.90 + .60 * hondo_), 1.35));      // como en un fondo pintado, el aire aclara antes las sombras que las luces: cada plano se separa del siguiente
  #else
    float f = 1. - exp(-pow(d * velo, 1.35));
  #endif
  float h = nubesD.y * .8 * smoothstep(nubesD.x + 26., nubesD.x - 6., lugar.y); f = max(f, h);
  c = mix(c, aireEn(normalize(v + vec3(0., .12, 0.))) * mix(1., .96, h), f); sale(revela(c), a);
}
#ifdef CAPITAL
float nieveEn(float cap) { return 0.; }
#else
float nieveEn(float cap) { return smoothstep(5.25, 5.95, cap); }
#endif
`;

const CAPAS = /* glsl */`
#ifdef CAPITAL
const vec3 PRADO[8] = vec3[8](vec3(.74, 1.04, .50), vec3(.66, 1.06, .36), vec3(.52, 1.0, .42), vec3(.24, .68, .36), vec3(.58, 1.02, .50), vec3(1.02, .84, .34), vec3(1.5, 1.6, 1.8), vec3(1.5, 1.6, 1.8));
#else
const vec3 PRADO[8] = vec3[8](vec3(.64, 1.04, .56), vec3(.66, 1.06, .36), vec3(.52, 1.0, .42), vec3(.24, .68, .36), vec3(.58, 1.02, .50), vec3(1.02, .84, .34), vec3(1.5, 1.6, 1.8), vec3(1.5, 1.6, 1.8));
#endif
const vec3 RISCO[8] = vec3[8](vec3(.98, .84, .70), vec3(.88, .84, .80), vec3(.86, .86, .88), vec3(.56, .68, .62), vec3(.78, .74, .80), vec3(.92, .68, .62), vec3(.62, .68, .90), vec3(.62, .68, .90));
vec3 enCap(vec3 t[8], float c) { c = clamp(c, 0., 6.99); int i = int(c); return mix(t[i], t[i + 1], smoothstep(.1, .9, fract(c))); }
`;
const EMBLEMAS = /* glsl */`const float VUELTA = 6.28318;
float escama(vec2 p) { float f = floor(p.y * 2.); vec2 q = vec2(fract(p.x + .5 * mod(f, 2.)) - .5, fract(p.y * 2.) * .5); float a = length(q), b = length(vec2(abs(q.x) - .5, q.y + .5)); float d = a < .5 ? a : b; return .035 - abs(mod(d, .17) - .085); }
float coma(vec2 q) { float v = .25 - length(q - vec2(0., .43)), a = atan(q.x, q.y), t = clamp(a / 2.25, 0., 1.); return max(v, a > 0. ? .25 * (1. - t) - abs(length(q) - (.43 + .40 * t)) : v); }
vec2 rota(vec2 p, float a) { float s = sin(a), c = cos(a); return vec2(c * p.x - s * p.y, s * p.x + c * p.y); }
/** emblemas tallados: positivo dentro, en radios del emblema */
float emblema(int k, vec2 q) {
  float r = length(q), a = atan(q.x, q.y); if (r > 1.02) return -1.;
  if (k == 0) return r < .94 ? escama(q * 2.6) : -.1;                                    // olas
  if (k == 1) { float c = abs(cos(a * 2.5)), f = .50 + .40 * sqrt(c) - .20 * smoothstep(.955, 1., c) - r; return min(min(f, abs(r - .17) - .03), abs(cos(a * 2.5)) * r * .4 - .012); }   // flor de cerezo
  if (k == 2) return max(.34 - r, min(min(r - .42, .95 - r), .055 * (1.2 - r) + .03 - abs(mod(a, VUELTA / 16.) - VUELTA / 32.) * r));      // sol
  if (k == 3) return min(.94 - r, (sin(a * 3. - log(max(r, .02)) * 5.) - .15) * r * .16);     // espiral de los kami
  if (k == 5) { float v = min(.026 - abs(q.x + q.y * q.y * .12), min(-q.y, q.y + .92)); for (int i = 0; i < 7; i++) { float o = float(i) - 3., L = abs(o) < .5 ? .96 : abs(o) < 1.5 ? .86 : abs(o) < 2.5 ? .66 : .36; vec2 w = rota(q + vec2(0., .10), o * .74); float u = clamp(w.y / L, 0., 1.), an = .20 * L * pow(sin(3.1416 * pow(u, .72)), .8) * (1. - .22 * fract(u * 7.)); v = max(v, w.y < .0 || w.y > L ? -1. : an - abs(w.x) - .004); } return v; }   // hoja de arce
  if (k == 6) { float s = VUELTA / 6., b = abs(mod(a + s * .5, s) - s * .5); vec2 p = vec2(cos(b), sin(b)) * r; float v = min(.035 - p.y, .95 - p.x); for (int i = 0; i < 3; i++) { float o = .30 + float(i) * .22; vec2 w = p - vec2(o, 0.); float l = dot(w, vec2(.5, .866)); v = max(v, min(.028 - abs(dot(w, vec2(-.866, .5))), min(l, .25 - float(i) * .05 - l))); } return max(v, .11 - r); }  // copo
  float v = max(coma(q * 1.12), max(coma(rota(q, VUELTA / 3.) * 1.12), coma(rota(q, -VUELTA / 3.) * 1.12))); if (k == 4) return v;                // tres truenos
  return r < .62 ? max(coma(q * 1.75), max(coma(rota(q, VUELTA / 3.) * 1.75), coma(rota(q, -VUELTA / 3.) * 1.75))) : r > .68 ? escama(vec2(a / VUELTA * 14., r * 5.)) : .02 - abs(r - .65);   // dragon: escamas y truenos
}
`;
export const SUELO_D = DECLARA + PINTA + CAPAS + /* glsl */`
uniform vec4 viejo; uniform vec4 explas[9];
${EMBLEMAS}vec4 capa(int k, vec2 uv, vec2 dx, vec2 dy, float m, out vec3 rel) { rel = textureGrad(capaRelieve, vec3(uv / m, float(SUELOS + k)), dx / m, dy / m).rgb; vec4 c = textureGrad(capaColor, vec3(uv / m, float(SUELOS + k)), dx / m, dy / m); c.rgb = pow(c.rgb, vec3(2.2)); return c; }
float nitida(float w, float h, float af) { float t = w + (h - .5) * 1.1 * (1. - abs(w * 2. - 1.)), s = .13 + af; return smoothstep(.5 - s, .5 + s, t); }   // cada suelo asoma primero por lo más alto
void suma(inout vec3 col, inout vec3 rel, int k, vec2 uv, vec2 dx, vec2 dy, float m, float w, vec3 tinte) { if (w < .004) return; vec3 r; vec3 c = capa(k, uv, dx, dy, m, r).rgb * tinte; w = nitida(w, r.b, min(.37, length(dx) * 2.5)); col = mix(col, c, w); rel = mix(rel, r, w); }
#ifdef CAPITAL
${MOJADO}
${SUELO_URBANO}
#endif
#ifdef CAPITAL
#define ESTRATO
#else
#define ESTRATO * estrato(uv, lugar.y)
float estrato(vec2 uv, float y) {
    float o = y * .34 + nube1(uv * .06) * 2.6, f = fract(o), banda = azar1(vec2(floor(o), 5.)), chorro = nube1(vec2(uv.x * .55, uv.y * .045 + 3.)); return (.82 + .34 * banda) * (1. + .26 * smoothstep(.80, .93, f) - .34 * smoothstep(.0, .14, .14 - f)) * mix(1., .70, smoothstep(.56, .70, chorro));
}
#endif
void main() {
  despeja(2.4); vec2 p = lugar.xz, dx = dFdx(p), dy = dFdy(p), m = aMapa(p); vec4 tr = (texture(mapaTrazos, m) * 255. - 128.) / 16., su = texture(mapaSuelos, m); float agua = (su.a * 255. - 128.) / 8., cap = su.b * 7.; vec3 n = normalSuelo(p);
  float ruido = nube(p * .085 + 7.), fino = nube(p * .52), ancho = nube(p * .021 + 3.), orla = (ruido - .5) * 1.5 + (fino - .5) * .7, cuesta = 1. - n.y, nieve = max(nieveEn(cap + (ruido - .5) * .8), smoothstep(225., 262., lugar.y + orla * 9.));
  vec3 rel = vec3(.5, .5, .9), col = vec3(.1), prado = enCap(PRADO, cap); vec3 seco = mix(prado, prado * vec3(1.35, 1.10, .72), smoothstep(.40, .75, ancho));
  suma(col, rel, 0, p, dx, dy, 5.2, 1., seco * (.90 + .34 * smoothstep(.42, .58, ruido)) * mix(1., 1.32, smoothstep(38., 62., length(p - foco.xz))));
  float bajo = smoothstep(.20, .62, su.r + orla * .22), rosa = smoothstep(.55, 1., cap) * smoothstep(2.6, 1.9, cap), rojo = smoothstep(4.5, 5., cap) * smoothstep(5.9, 5.5, cap);
  suma(col, rel, 1, p, dx, dy, 4.4, bajo * (1. - rosa) * .85, mix(vec3(.80, .92, .62), vec3(1.7, .72, .42), rojo)); suma(col, rel, 6, p, dx, dy, 4.0, bajo * rosa, vec3(1.0, .92, .96));
  if (nieve > .01 && cuesta > .06 && cuesta < .85) cuesta = mix(cuesta, 1. - .25 * (normalSuelo(p + vec2(2.6, 1.1)).y + normalSuelo(p + vec2(-1.1, 2.6)).y + normalSuelo(p - vec2(2.6, 1.1)).y + normalSuelo(p - vec2(-1.1, 2.6)).y), .85);
  suma(col, rel, 5, p, dx, dy, 6., nieve * smoothstep(.42, .20, cuesta + (ruido - .5) * .22), vec3(.94, .98, 1.04));
  float playa = max(smoothstep(4.6, 2.6, lugar.y + orla) * smoothstep(1.7, 1.1, cap), smoothstep(2.4, .4, agua + orla)); suma(col, rel, 4, p, dx, dy, 6., playa * (1. - nieve), mix(vec3(1.22, 1.14, 1.0), vec3(.74, .76, .74), smoothstep(.8, 1.4, cap)));
  suma(col, rel, 3, p, dx, dy, 3.6, smoothstep(.30, .62, su.g + orla * .1) * .85, vec3(.72, .66, .58));
  float cresta = smoothstep(.17, .25, cuesta + orla * .05); if (cresta > .004) {     // paredes pintadas en vetas
    vec3 q = abs(n); vec2 uv = q.x > q.z ? vec2(p.y, lugar.y) : vec2(p.x, lugar.y); vec2 a = dFdx(uv), b = dFdy(uv); if (dot(a, a) + dot(b, b) > 60. * (dot(dx, dx) + dot(dy, dy)) + 1.) { a = dx; b = dy; }
    float veta = nube1(vec2(lugar.y * .23 + nube(p * .03) * 3., 1.7)); suma(col, rel, 2, uv, a, b, 14., cresta, enCap(RISCO, cap) * (.74 + .44 * smoothstep(.35, .65, veta)) ESTRATO * mix(vec3(1.), vec3(.74, 1.04, .60), smoothstep(.55, .72, ruido) * (1. - nieve))); suma(col, rel, 5, p, dx, dy, 6., cresta * nieve * smoothstep(.50, .38, cuesta + (ruido - .5) * .42 + (fino - .5) * .16), vec3(.94, .98, 1.04));
  }
  float borde = tr.g + orla * 1.9, senda = smoothstep(.55, -.35, borde)
  #ifdef CAPITAL
    * (1. - smoothstep(.12, .22, cuesta))
  #endif
  , rodada = smoothstep(.55, .10, abs(tr.g + 1.9 + (ancho - .5) * 1.2)) * smoothstep(.35, .60, fino * .5 + ruido * .5); suma(col, rel, 3, p, dx, dy, 4.2, senda * mix(1., .34 + .4 * smoothstep(.5, .7, ruido), nieve), mix(vec3(1.12, 1.0, .82), vec3(1.10, 1.04, .98), smoothstep(5., 6., cap)) * (.90 + .22 * smoothstep(-.1, -1.5, tr.g + orla) + .16 * smoothstep(.38, .62, ancho) - .14 * rodada) * mix(vec3(1.), vec3(1.06, .98, .88), smoothstep(.4, .7, ruido)));
  #ifndef CAPITAL
  suma(col, rel, 4, p, dx, dy, 5., senda * smoothstep(1.05, .35, cap) * smoothstep(.30, .58, ruido * .6 + fino * .2 + .22 * smoothstep(1.4, .1, cap)), vec3(1.02, .96, .88));      // arena que el viento echa sobre el camino de la playa
  #endif
  suma(col, rel, 0, p, dx, dy, 5.2, smoothstep(.62, .74, fino * .55 + ruido * .45) * smoothstep(-2.4, -.2, tr.g) * senda * (1. - nieve) * .9, seco * .95);     // matas que se comen el camino
  { vec3 r2; vec2 g = vec2(p.x * .81 + p.y * .59, p.y * .81 - p.x * .59), gx = vec2(dx.x * .81 + dx.y * .59, dx.y * .81 - dx.x * .59), gy = vec2(dy.x * .81 + dy.y * .59, dy.y * .81 - dy.x * .59); float k = senda * (1. - nieve) * smoothstep(.40, .60, ancho * .6 + ruido * .4) * smoothstep(-.4, -1.1, tr.g + orla * .5); suma(col, rel, 3, g, gx, gy, 7.3, k, vec3(1.20, 1.06, .86) * (.92 + .16 * ruido)); }
  float hombro = smoothstep(.9, .15, borde) * smoothstep(-.9, -.1, borde) * (1. - nieve); col *= 1. - hombro * .26;
  suma(col, rel, 7, p, dx, dy, 4.6, senda * smoothstep(.56, .62, ruido * .6 + fino * .4) * smoothstep(-.5, -1.3, tr.g + orla) * (1. - nieve) * smoothstep(.9, 1.4, cap) * .9, vec3(1.02, .98, .90)); suma(col, rel, 6, p, dx, dy, 4., senda * rosa * smoothstep(.50, .66, ruido + su.r * .3) * .8, vec3(1.0, .92, .96));
  // explanadas de combate: cada capítulo con su suelo, siempre más claro que lo de alrededor
  float plaza = smoothstep(.35, -.35, tr.a);
  #ifdef CAPITAL
    float urbe = smoothstep(.40, .60, su.g), charco = 0.; if (urbe > .004) charco = urbano(p, dx, dy, tr, ruido, fino, ancho, urbe, col, rel); plaza *= 1. - urbe;
  #endif
  if (plaza > .01) {
    float arena = step(cap, .98), rastrillo = .5 + .5 * sin(tr.a * 7.5 + (fino - .5) * .9); suma(col, rel, 4, p, dx, dy, 5., plaza * arena, vec3(1.08, 1.02, .90) * (.86 + .18 * smoothstep(.25, .6, rastrillo)));
    suma(col, rel, 3, p, dx, dy, 4.4, plaza * (1. - arena) * step(cap, 4.), mix(vec3(1.22, 1.08, .88), vec3(.90, .98, .76), smoothstep(2.6, 3.1, cap))); suma(col, rel, 6, p, dx, dy, 4., plaza * rosa * smoothstep(-6., -1., tr.a + orla * 3.) * .9, vec3(1., .93, .97));
  }
  float losas = smoothstep(.25, -.25, tr.b + orla * .55), gasto = smoothstep(.60, .74, ruido * .55 + ancho * .25 + fino * .22) * smoothstep(-3., -.5, tr.b); suma(col, rel, 7, p, dx, dy, 5.4, losas * (1. - gasto * .9), mix(vec3(1.0, .98, .96), vec3(.86, .88, 1.02), nieve) * (.90 + .2 * ruido));
  suma(col, rel, 5, p, dx, dy, 6., losas * nieve * smoothstep(-2.6, -.2, tr.b + orla) * .9, vec3(.94, .98, 1.04)); suma(col, rel, 1, p, dx, dy, 4.4, max(plaza, senda) * rojo * smoothstep(.56, .70, ruido + smoothstep(-5., 0., tr.a) * .1) * .8, vec3(1.9, .72, .40));
  float luce = 0.; vec3 brasa = vec3(0.); vec4 ex = vec4(0.); float dc = 1e9, talud = 0.; vec2 sesgo = vec2(0.); for (int i = 0; i < 9; i++) { vec2 v = p - explas[i].xy; float l = length(v); if (l < explas[i].z && l < dc) { dc = l; ex = explas[i]; } }
  if (dc < 1e8) {   // suelo ceremonial: sillares en anillo, cenefa y emblema, gastados por el paso
    vec2 v = p - ex.xy; int k = int(ex.w + .5); float R = ex.z, r = dc / R, gris = float(k == 2 || k >= 4), an = atan(v.x, v.y), fila = floor(dc / 1.75), num = max(5., floor(VUELTA * (fila + .5) * 1.75 / 2.7)), g = an / VUELTA * num + azar1(vec2(fila, 3.)), tono = azar1(vec2(floor(g), fila)); float junta = min(min(fract(dc / 1.75), 1. - fract(dc / 1.75)) * 1.75, min(fract(g), 1. - fract(g)) * VUELTA * dc / num), af = fwidth(dc) + .02; float raja = smoothstep(.05 + af, .015, junta) * (1. - smoothstep(.15, .6, af)), roto = smoothstep(.60, .70, ruido * .5 + fino * .3 + ancho * .22);
    float grano = nube(p * 2.7 + tono * 40.), pico = nube(p * 1.35 + 11.); vec3 losa = mix(vec3(.185, .175, .19), vec3(.27, .245, .23), tono) * (.72 + .40 * ruido + .24 * (grano - .5)); losa *= 1. - .38 * smoothstep(.030 + af, .0, abs(nube(p * .42 + tono * 9.) - .5)) * step(.62, tono); if (k == 5) losa *= vec3(1.02, .92, .92); if (k >= 6) losa = losa * vec3(.86, .92, 1.16); losa = mix(losa, mix(vec3(.075, .070, .075), vec3(.10, .145, .045), smoothstep(.45, .60, ruido) * step(float(k), 5.5)), raja * .85) * mix(vec3(1.), col / max(.05, dot(col, vec3(.333))), .12); float cubre = gris * smoothstep(1., .965, r + orla * .012) * (1. - roto * .55 * smoothstep(.35, .9, r)); col = mix(col, losa, cubre); rel = mix(rel, vec3(.5, .5, 1.), cubre * .6);
    float x = emblema(k, v / (R * .60)), e = fwidth(x) + .004, talla = smoothstep(-e, e, x) * step(r, .62), filo = (1. - smoothstep(.015 - e * .5, .015 + e * .5, abs(x))) * step(r, .62), cen = r > .70 && r < .86 ? escama(vec2(an / VUELTA * floor(R * 1.6), (r - .70) * R * .5)) : -1., ce = fwidth(cen) + .01; float franja = smoothstep(-ce, ce, cen) * step(ce, .5) + smoothstep(.10 + af, .06, min(abs(dc - R * .69), abs(dc - R * .87))); franja = min(1., franja); float gasta = (1. - .78 * smoothstep(.555, .585, pico * .6 + ruido * .4)) * (.84 + .3 * grano) * (1. - raja * .5);
    vec3 cal = k == 0 ? col * .74 : k == 1 ? vec3(.74, .34, .44) : k == 3 ? vec3(.10, .24, .07) : k == 5 ? vec3(.44, .115, .050) : k == 2 ? vec3(.36, .20, .055) : k == 4 ? vec3(.10, .12, .23) : vec3(.52, .53, .60); vec3 bronce = gris > .5 ? vec3(.46, .27, .075) * (.70 + .6 * smoothstep(.35, .65, pico)) : k == 0 ? col * .58 : cal * .7;
    { float gx = dFdx(x), gy = dFdy(x), det = dx.x * dy.y - dx.y * dy.x; vec2 g = vec2(gx * dy.y - gy * dx.y, gy * dx.x - gx * dy.x) / (abs(det) < 1e-9 ? 1e-9 : det); float l = length(g); sesgo = l > 1e-4 ? -g / l : vec2(0.); talud = smoothstep(.012 + e, .0, abs(abs(x) - .017)) * sign(abs(x) - .0) * sign(x) * .55 * gasta * step(r, .62) * (1. - smoothstep(.02, .09, e)); }
    col = mix(col, cal * (.86 + .28 * grano), talla * gasta * .92); col = mix(col, bronce, max(filo * gris, franja * mix(.55, .8, gris)) * gasta); if (k == 3 || k >= 6) { luce = (talla * .5 + filo) * gasta * (.7 + .3 * sin(tiempo * 1.3 + dc * .5)); brasa = k == 3 ? vec3(.30, .95, .34) * .45 : vec3(1., .62, .22) * .55; }
  }
  // cumbre: una lámina de agua sobre la piedra que devuelve el cielo
  float dist = length(cameraPosition - lugar), techo = abrigo(p); vec3 N = conRelieve(n, p, (rel.xy * 2. - 1.), .9 * smoothstep(90., 24., dist)); if (dc < 1e8 && talud != 0.) N = normalize(N + vec3(sesgo.x, 0., sesgo.y) * talud); float s = toca(n), mojado = smoothstep(1.6, .1, agua) * .5; col *= 1. - mojado * .45;
  col *= 1. + rasante(N, n) * mix(.55, 1., s) * (cap < 1.2 ? .6 : 1.); vec3 c = banado(col, N, s, mix(.70, 1., rel.b) * mix(.62, 1., techo) * (dc < 1e8 ? 1.45 : 1.)) 
  #ifdef CAPITAL
    + col * farol(p) * nocheD * mix(1.6, .75, nieve)
  #else
    + col * (farolD(p) * nocheD + lumbre(vec3(p.x, lugar.y, p.y), N, 0., (fino - .5) * .14, true) * 1.9) * mix(1.6, .75, nieve)
  #endif
    + brasa * luce * (.25 + .75 * nocheD); float cumbre = smoothstep(48., 43., length(p)) * step(200., lugar.y);
  float blanco = smoothstep(.55, .75, min(col.r, col.b)) * step(5., cap) * (1. - cumbre); if (blanco > .01) { c = mix(c, c * vec3(.90, .97, 1.08), blanco * (1. - rel.b) * .6); vec2 g = p * 9., i = floor(g); float e = step(.965, azar1(i)) * smoothstep(.42, .10, length(fract(g) - .5)) * smoothstep(.55, 1., sin(azar1(i + 7.) * 40. + dot(cameraPosition.xz, vec2(1.7, 1.3)) + tiempo * .8)); c += e * blanco * (.25 + .75 * s) * smoothstep(60., 18., dist) * solC * .9; }
  if (cumbre > .01) { vec3 V = normalize(lugar - cameraPosition); vec2 o = (vec2(nube(p * .9 + tiempo * .25), nube(p * .9 - tiempo * .22 + 9.)) - .5) * .10; vec3 R = reflect(V, normalize(vec3(o.x, 1., o.y))); float F = .22 + .78 * pow(1. - max(0., R.y), 3.); vec3 q = aireEn(R); q += solC * pow(max(0., dot(R, solD)), 420.) * 3. + step(.9965, azar1(floor(R.xz / max(.15, R.y) * 70.))) * .7; c = mix(c, q, cumbre * F * .72); }
  #ifndef CAPITAL
  float charca = senda * smoothstep(2.6, 3., cap) * smoothstep(5.75, 5.4, cap) * (1. - max(max(plaza, losas), nieve)) * step(1e8, dc) * smoothstep(.055, .02, cuesta) * smoothstep(-.2, -.9, tr.g), hoyo = charca > .01 ? nube(p * .23 + 17.) + (fino - .5) * .10 : 1.; charca *= smoothstep(.385, .335, hoyo);
  if (charca > .01) { float lamina = smoothstep(.45, .75, charca); vec3 V = normalize(lugar - cameraPosition); vec2 o = (vec2(nube(p * 1.7 + tiempo * .22), nube(p * 1.7 - tiempo * .19 + 9.)) - .5) * .09; vec3 R = reflect(V, normalize(vec3(o.x, 1., o.y))); float F = .20 + .80 * pow(1. - max(0., R.y), 3.); c = mix(c, c * .52, charca); c = mix(c, aireEn(R) * mix(.42, 1., techo), lamina * F * .85); c += espejo(R) * lamina * 1.7; }     // charcos que guardan el cielo y las antorchas
  #endif
  #ifdef CAPITAL
    if (urbe > .004) c = mojado_(c, p, N, urbe * (1. - .5 * step(dc, 1e8)), charco);
  #endif
  pon(c, 1.);
}`;

export const AGUA_D = /* glsl */`
varying float hondo; varying vec2 corre;
` + DECLARA + PINTA + /* glsl */`
/** celdas de luz en el agua, dibujadas como líneas claras */
float red(vec2 p) { vec2 i = floor(p), f = fract(p); float a = 8., b = 8.; for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) { vec2 g = vec2(x, y), o = vec2(azar1(i + g), azar1(i + g + 37.)); o = .5 + .42 * sin(tiempo * .7 + 6.28 * o); float d = length(g + o - f); if (d < a) { b = a; a = d; } else if (d < b) b = d; } return b - a; }
void main() {
  vec3 plano = cross(dFdx(lugar), dFdy(lugar)); if (hondo < .01 || abs(plano.y) < .62 * length(plano)) discard;   // donde el cauce cae a plomo pinta la cascada
  vec2 p = lugar.xz; float v = length(corre), mar = step(lugar.y, .6), dist = length(cameraPosition - lugar); vec2 baja = v > .05 ? corre : vec2(.10, .06); float a = fract(tiempo * .2), b = fract(tiempo * .2 + .5), w = abs(a * 2. - 1.); vec2 q0 = p - baja * (a - .5) * 5., q1 = p - baja * (b - .5) * 5. + 2.3;
  vec4 su = texture(mapaSuelos, aMapa(p)); float orla = (su.a * 255. - 128.) / 8., cap = su.b * 7., riza = mix(nube(q0 * .6), nube(q1 * .6), w); vec3 N = normalize(vec3((nube(p * .33 + tiempo * .22) - .5) * .35 + (riza - .5) * .2, 1., (nube(p * .31 - tiempo * .19 + 8.) - .5) * .35)), V = normalize(lugar - cameraPosition), R = reflect(V, N); R.y = abs(R.y); float s = luna() * nubeSombra(p);
  vec3 claro = mix(vec3(.20, .78, .72), vec3(.22, .66, .58), smoothstep(2.5, 3.2, cap)), medio = vec3(.05, .42, .56), fondo = vec3(.02, .16, .36); float h = hondo + (riza - .5) * .5; vec3 col = mix(claro, medio, smoothstep(.3, 1.6, h)); col = mix(col, fondo, smoothstep(2.4, 9., h));
  vec3 c = col * (mix(sombraC, solC, s) + bajoC * .15); float F = .06 + .70 * pow(1. - max(0., -dot(N, V)), 4.); c = mix(c, aireEn(R), F);
  float linea = smoothstep(.10, .03, mix(red(q0 * .42), red(q1 * .42), step(.5, w))) * smoothstep(130., 30., dist); c += (claro * .5 + .25) * solC * linea * .32 * (.25 + s) * (1. - su.g * .8);
  // espuma: en la orilla respira, en la corriente se alarga
  float late = .5 + .5 * sin(tiempo * .9 + nube(p * .05) * 9.), filo = -orla * mix(1., 1.35, mar) + (riza - .5) * 1.5; float espuma = smoothstep(.55 + late * .5, .25 + late * .3, min(filo, hondo * 2.6)); if (mar > .5) { float o = fract(orla * .16 + tiempo * .055 + nube(p * .018) * .9); espuma = max(espuma, smoothstep(.93, .985, o) * smoothstep(-8., -1.5, orla) * step(.42, riza)); }
  espuma = max(espuma, smoothstep(1.1, 2., v) * step(.54, riza)) * (1. - su.g); c = mix(c, vec3(.94, .98, 1.) * (mix(sombraC * 1.1, solC * .82, s) + .12), clamp(espuma, 0., 1.) * .9);
  c += solC * step(.997, dot(R, normalize(solD + vec3(0., .02, 0.)))) * 2. + farol(p + N.xz * 3.) * nocheD * .9;
  #ifndef CAPITAL
    c += espejo(R) * 1.6;                                                // la llama, partida por las ondas
  #endif
  pon(c, clamp(.34 + hondo * .9 + espuma, 0., 1.));
}`;

const LADO_H = 176, SEP = .56;
export const LADO_HIERBA_D = LADO_H;
export const HIERBA_VD = DECLARA + CAPAS + VIVA + /* glsl */`
#ifndef CAPITAL
varying vec3 vluz;
#endif
attribute vec2 mata; varying float punta, flor; varying vec3 tono;
void main() {
  vec2 centro = foco.xz + vec2(-9., 0.), celda = floor(centro / ${SEP}) + mata - ${LADO_H / 2}., a = vec2(azar1(celda), azar1(celda + 41.7)), p = (celda + a) * ${SEP}, m = aMapa(p); vec4 tr = (textureLod(mapaTrazos, m, 0.) * 255. - 128.) / 16., su = textureLod(mapaSuelos, m, 0.); vec3 n = normalSuelo(p); float agua = (su.a * 255. - 128.) / 8., cap = su.b * 7., alto = cota(p);
  float hay = smoothstep(.35, 1.6, tr.g + a.x * .7) * step(.4, tr.b) * step(.2, tr.a) * step(1.2, agua + a.y) * step(.80, n.y) * (1. - su.g) * smoothstep(1.15, .45, su.r + a.y * .4) * step(cap, 5.45 + a.x * .3) * (cap < 1.3 ? smoothstep(3.2, 5.2, alto + a.y * 1.5) : 1.); float d = length(p - centro) / ${(LADO_H / 2 * SEP).toFixed(1)}; hay *= smoothstep(1., .84, d) * step(.10, azar1(celda + 9.));
  float g = a.x * 6.283, s = sin(g), c = cos(g), k = hay * (.66 + .85 * a.y) * mix(.75, 1.4, azar1(floor(p / 5.))); vec3 q = position * vec3(1.7, k * 1.2, 1.7); q.xz = mat2(c, -s, s, c) * q.xz; float y = position.y * 1.6, racha = smoothstep(.40, .72, nube(p * .045 - tiempo * vec2(-.16, .42)));
  q.xz += vec2(.12, .30) * (racha * 1.1 + .22 * sin(tiempo * 2.4 + p.x * .8 + p.y * .4) + .12) * viento * y * y * k; vec2 huye = p - foco.xz; float cerca = 1. - smoothstep(.25, 1.2, length(huye)); q.xz += normalize(huye + .001) * cerca * y * .4; q.y *= 1. - .6 * cerca;
  punta = y; vec3 prado = enCap(PRADO, cap); float mancha = smoothstep(.40, .75, nube(p * .021 + 3.)); tono = mix(prado, prado * vec3(1.35, 1.10, .72), mancha) * .20 * (.88 + .26 * a.x) * (1. + racha * .55); flor = step(.955, azar1(celda + 77.)) * step(.7, cap) * step(cap, 3.) * step(.35, hay); if (flor > .5) tono = mix(tono, a.y > .6 ? vec3(1., .86, .36) : a.y > .3 ? vec3(1., .96, .92) : vec3(1., .52, .66), .92);
  vec3 w = vec3(p.x, cotaFina(p) - .03, p.y) + q; if (hay < .1) w = vec3(p.x, -999., p.y); acaba(w, normalize(n + vec3(0., .8, 0.)));
  #ifndef CAPITAL
    vluz = hay < .1 ? vec3(0.) : lumbre(w, normalize(n + vec3(0., .8, 0.)), .75, (a.x - .5) * .16, true) * mix(1.4, 2.6, smoothstep(.05, .85, punta));
  #endif
}`;
export const HIERBA_FD = '\n#ifndef CAPITAL\nvarying vec3 vluz;\n#endif\nvarying float punta, flor; varying vec3 tono;' + DECLARA + PINTA + /* glsl */`
void main() { vec3 n = normalize(cara); float s = luna() * nubeSombra(lugar.xz), alza = smoothstep(.05, .85, punta); vec3 col = mix(tono * vec3(.70, .78, .80), tono * 1.28, alza);
#ifndef CAPITAL
col = mix(tono * vec3(.52, .64, .70), tono * 1.32, alza) * (1. + .75 * alza * s * pow(max(0., dot(normalize(lugar - cameraPosition), dirLuna())), 1.5));
#endif
 if (flor > .5) col = mix(vec3(.10, .22, .06), tono, step(.55, punta)); pon(banado(col, n, s, mix(.72, 1., alza))
  #ifdef CAPITAL
    + col * farol(lugar.xz) * nocheD
  #else
    + col * (farolD(lugar.xz) * nocheD + vluz)
  #endif
  , 1.); }`;

export const PIEZA_VD = DECLARA + VIVA + /* glsl */`
#if defined(HOJA) && !defined(CAPITAL)
varying vec4 vluz;
#endif
attribute vec4 tinta; attribute vec4 clase; attribute vec2 dato; varying vec2 vuv; varying vec4 vtinta; varying float vbase, vazar, vcap; flat varying int vcapa;
${MECE}
#ifdef DRAGON
uniform sampler2D rumbo; uniform float cabeza, largo, talla;
vec3 enRumbo(float s) { float q = fract(s / largo) * 256.; int i = int(q); return mix(texelFetch(rumbo, ivec2(i & 255, 0), 0).xyz, texelFetch(rumbo, ivec2((i + 1) & 255, 0), 0).xyz, fract(q)); }
#endif
void main() {
  vuv = uv; vtinta = tinta * tinta; vcapa = int(clase.x * 255. + .5);
  #ifdef DRAGON
    float s = cabeza + (position.z - 50.) * talla; vec3 T = normalize(enRumbo(s + 3.) - enRumbo(s - 3.)), X = normalize(cross(vec3(0., 1., 0.), T)), Y = cross(T, X); float cola = clamp((50. - position.z) / 100., 0., 1.), o = position.z * .15 - tiempo * 2.2; vec3 b = enRumbo(s) + (Y * sin(o) * 1.7 + X * cos(o * .8) * 1.3) * cola * talla; vazar = .5; vbase = 0.; vcap = 0.;
    acaba(b + (X * position.x + Y * position.y) * talla, normalize(X * normal.x + Y * normal.y + T * normal.z));
  #else
    vazar = dato.x; vbase = dato.y; vec4 w = instanceMatrix * vec4(position, 1.); vec3 pie = instanceMatrix[3].xyz; mat3 g = mat3(instanceMatrix); vec3 n = normalize(g * (normal / vec3(dot(g[0], g[0]), dot(g[1], g[1]), dot(g[2], g[2])))); vcap = textureLod(mapaSuelos, aMapa(pie.xz), 0.).b * 7.;
    #ifdef HOJA
      w.xyz = mece(w.xyz, clase.y, dato.x, pie); vtinta.rgb *= mix(vec3(.86, .94, .90), vec3(1.14, 1.04, .92), dato.x);
    #endif
    #ifndef HOJA
    if (vcapa == 16 || vcapa == 17)
    #endif
    if (corta > 1.02) { vec2 ojo = cameraPosition.xz, v = foco.xz - ojo; float l = length(v); v /= l; vec2 o = pie.xz - ojo; float t = dot(o, v), lado = abs(o.x * v.y - o.y * v.x); w.xyz = mix(w.xyz, pie, smoothstep(1.02, 1.6, corta) * step(-14., t) * smoothstep(l - 1., l - 5., t) * smoothstep(15., 12., lado)); }
    acaba(w.xyz, n);
    #if defined(HOJA) && !defined(CAPITAL)
      vluz = vec4(lumbre(w.xyz, n, .8, (dato.x - .5) * .1, false), smoothstep(.30, .70, nube1(w.xz * .8 + w.y * .7)));
    #endif
  #endif
}`;
export const PIEZA_FD = '\n#if defined(HOJA) && !defined(CAPITAL)\nvarying vec4 vluz;\n#endif\nvarying vec2 vuv; varying vec4 vtinta; varying float vbase, vazar, vcap; flat varying int vcapa;' + DECLARA + PINTA + /* glsl */`
#ifdef CAPITAL
uniform vec4 explas[9];
${EMBLEMAS}
${MOJADO}
${VENTANAL}
${PISO_URBANO}
#endif
void main() {
  #ifndef DRAGON
  despeja(1.9);
  #endif
  vec3 uvc = vec3(vuv, float(vcapa)); vec4 t = texture(capaColor, uvc); vec3 n = normalize(cara), V = normalize(cameraPosition - lugar), L = dirLuna(); float dist = length(cameraPosition - lugar);
  #ifdef HOJA
    vec2 f = fwidth(vuv) * 512.; t.a *= 1. + .32 * max(0., log2(max(f.x, f.y))); if (t.a < .42) discard;
  #endif
  vec3 rel = texture(capaRelieve, uvc).rgb, 
  #ifdef CAPITAL
  fl = (farol(lugar.xz + n.xz * 1.5) * .6 * exp(-max(0., lugar.y - vbase) * .15) + farol(lugar.xz + n.xz * 6.) * .55 * exp(-max(0., lugar.y - vbase) * .045)) * nocheD, c;   // el neon de la calle sube por las fachadas
  #else
  fl = farolD(lugar.xz + n.xz * .8) * exp(-max(0., lugar.y - vbase) * .17) * nocheD, c;
  #endif
  float nieve = nieveEn(vcap);
  #ifdef HOJA
    vec3 col = pow(t.rgb, vec3(2.2)) * vtinta.rgb * 2.; float hueco = smoothstep(.05, .75, vtinta.a), viva = max(col.r, max(col.g, col.b)) - min(col.r, min(col.g, col.b)); col *= (1. - .42 * smoothstep(.40, .85, viva)) * mix(.78, 1.12, smoothstep(.35, .75, rel.b)); if (dot(n, V) < -.3) n = -n; float d = dot(n, L) * .5 + .5, sol = luna() * nubeSombra(lugar.xz); float s = smoothstep(.44, .54, d + (rel.b - .5) * .22) * sol; col = mix(col, vec3(.86, .92, 1.), nieve * smoothstep(.25, .6, n.y + (rel.b - .5) * .5));
    #ifndef CAPITAL
      { float m = max(col.r, max(col.g, col.b)), calida = smoothstep(.05, .30, col.r - col.g * .75) * (1. - nieve); col = mix(col, col * mix(vec3(1.), vec3(1.22, .92, .80), calida), 1. - s); col = mix(vec3(dot(col, vec3(.3, .55, .15))), col, 1. + .22 * calida * (1. - s)); col *= .90 + .22 * vluz.a * m; }     // la sombra de un arce es granate, no parda
    #endif
    float contra = pow(max(0., dot(-V, L)), 2.) * sol; c = banado(col, n, s, mix(.62, 1.06, hueco));
    #ifndef CAPITAL
      c += col * solC * ((1. - s) * .20 * (.35 + .65 * hueco) * (1. - .7 * nocheD));     // la hoja en sombra deja pasar algo de sol
    #endif
    c += col * solC * (smoothstep(.76, .86, d) * sol * .22 + contra * .5 * hueco) + col * fl;
    #ifndef CAPITAL
      c += col * vluz.rgb * 2.4 * mix(.45, 1., hueco);
    #endif
    float envuelve = smoothstep(.55, .9, 1. - abs(dot(n, V))); c += solC * col * envuelve * sol * .18; c += col * col * solC * smoothstep(.30, .46, d) * smoothstep(.62, .48, d) * sol * .7 * hueco * (1. - nocheD * .6);
  #else
    vec3 col = t.rgb * vtinta.rgb * 2.; float rug = rel.b, ao = vtinta.a;
    #ifdef CAPITAL
      if (vcapa >= 39) { pon(encendido(n, V), 1.); return; }
      if (vcapa == 10 && vtinta.b > .985) { pon(ventanal(vuv, floor(vtinta.r * 40.) + floor(vazar * 91.), vtinta.g, n, V), 1.); return; }
      if (vcapa >= 37) { vec3 brasa; if (n.y > .7) { float so = toca(n); col = piso(n, so, ao, brasa); vec3 N = dist < 60. ? conRelieve(n, lugar.xz / 5., rel.xy * 2. - 1., .4 * smoothstep(60., 20., dist)) : n; c = banado(col, N, so, 1.) + col * fl * 1.3 + brasa; pon(mojado_(c, lugar.xz, N, .85, smoothstep(.58, .68, nube(lugar.xz * .085 + 7.) * .6 + nube(lugar.xz * .021 + 3.) * .35)), 1.); return; } col = pow(t.rgb, vec3(2.2)) * vtinta.rgb * 4.; }
    #endif
    if (vcapa == 11) { sale(revela(vtinta.rgb * 2.2), 1.); return; }
    #ifndef CAPITAL
      if (vcapa == 12) {                                                  // papel, brasas y celosías con luz dentro: más claro de frente y en la panza
        float f = max(0., dot(n, V)), laten = .90 + .10 * nube1(vec2(vazar * 50., tiempo * 5.)), hebra = .92 + .08 * nube(lugar.xz * 9. + lugar.y * 14.); vec3 tono = vtinta.rgb * mix(1.25, 2.1, nocheD); c = tono * mix(vec3(.62, .46, .40), vec3(1.08, 1.12, 1.16), smoothstep(.10, .78, f)) * laten * hebra; c += tono * tono * smoothstep(.72, .95, f) * .35; pon(c, 1.); return; }
    #endif
    if (vcapa == 12) { c = vtinta.rgb * mix(1.15, 2.3, nocheD) * (.94 + .06 * sin(tiempo * 7. + vazar * 60.)); pon(c, 1.); return; }
    if (vcapa == 16) {                                                    // piedra tallada y riscos: pintura en tres ejes, musgo donde da la lluvia
      vec3 q = abs(n); q = pow(q, vec3(4.)); q /= q.x + q.y + q.z; vec3 z = lugar / 12.; vec3 a = texture(capaColor, vec3(z.zy, float(SUELOS + 2))).rgb * q.x + texture(capaColor, vec3(z.xz, float(SUELOS + 2))).rgb * q.y + texture(capaColor, vec3(z.xy, float(SUELOS + 2))).rgb * q.z; a = pow(a, vec3(2.2)); col = mix(pow(textureLod(capaColor, vec3(.5, .5, float(SUELOS + 2)), 9.).rgb, vec3(2.2)), a, .92) * vtinta.rgb * 2.6;
      float musgo = smoothstep(.45, .75, n.y + (nube(lugar.xz * .35 + lugar.y * .2) - .5) * .9) * (1. - nieve) * step(.8, vcap); col = mix(col, vec3(.15, .27, .07) * (.8 + .5 * nube(lugar.xz * 1.3)), musgo * .85); float grietas = smoothstep(.35, .62, dot(a, vec3(.333)) * 2.4); col *= mix(.72, 1.14, grietas); rug = 1.;
    } else if (vcapa == 0 && abs(lugar.x - 2110.) < 5.2 && abs(lugar.z - 972.) < 78. && lugar.y > 50.) {   // la espada del coloso: vaceos, línea de temple, óxido y musgo
      float x = lugar.x - 2110., z = lugar.z, ola = sin(z * .42) * .45 + sin(z * 1.13 + 1.) * .22 + (nube(vec2(z * .8, 3.)) - .5) * .8, viejo_ = nube(lugar.xz * vec2(.30, .16) + 9.), pule = nube(vec2(x * 2.6, z * .07)); float temple = x - 1.55 - ola; col *= .62 + .34 * pule;
      col = mix(col, col * vec3(1.45, 1.48, 1.52), smoothstep(-.05, .05, temple)); col = mix(col, vec3(.80, .86, .90), smoothstep(.10, .02, abs(temple)) * .6); float canal = min(abs(x + .75), abs(x + 1.75)); col *= mix(.42, 1., smoothstep(.10, .17, canal)); col = mix(col, vec3(.72, .78, .82), smoothstep(.05, .02, abs(canal - .21)) * .5);
      col = mix(col, vec3(.26, .105, .035) * (.7 + .8 * nube(lugar.xz * 2.2)), smoothstep(.56, .63, viejo_) * .85); col = mix(col, vec3(.13, .24, .06) * (.8 + .5 * nube(lugar.xz * 3.)), smoothstep(.60, .66, nube(lugar.xz * vec2(.42, .22) + 40.) + smoothstep(3., 4.6, abs(x)) * .10)); rug = .25;
    } else if (vcapa == 10 && rug < .2) { c = mix(sombraC * .4, vec3(1.2, .72, .34), nocheD * step(.45, fract(vazar * 13.7 + sqrt(vtinta.r) * 7.3))) + aireEn(reflect(-V, n)) * .25; pon(c, 1.); return; }
    if (dist < 60.) n = conRelieve(n, vuv, rel.xy * 2. - 1., .7 * smoothstep(60., 20., dist) * step(float(vcapa), 15.5));
    #ifndef CAPITAL
      vec3 lz = normalize(cara); float sube = lugar.y - vbase, verde = (1. - nieve) * smoothstep(.7, 1.4, vcap);
      if (dist < 95. && (vcapa == 8 || vcapa == 9 || vcapa == 3)) envejece(col, lz, sube, verde);
      if (vcapa == 17 && dist < 95.) { float g = nube1(lugar.xz * 2.3 + lugar.y * 1.1), m = verde * smoothstep(.56, .68, g * .75 + smoothstep(3.6, .2, sube) * .26 + lz.y * .16 - lz.z * .07); col = mix(col, vec3(.14, .25, .05) * (.5 + 1.1 * g), m * .85); col = mix(col, vec3(.42, .46, .36), smoothstep(.66, .70, nube1(lugar.xz * 3.6 + lugar.y * 2.6 + 30.)) * .5 * (1. - m)); }
      bool laca = vcapa < 2 && vtinta.r > .20 && vtinta.g < vtinta.r * .22 && vtinta.b < vtinta.r * .16, dorado = vcapa == 0 && vtinta.r > .22 && vtinta.b < vtinta.r * .30 && vtinta.g > vtinta.r * .38; float brillo = 0.;
      if (laca || dorado) { float d = nube1(vec2(lugar.x + lugar.z, lugar.y * .3) * 3.1), e = nube1(lugar.xz * 2.7 + lugar.y * 1.7), roce = smoothstep(.66, .76, e + (laca ? smoothstep(1.6, .0, sube) * .10 : 0.)); col = mix(col * (.78 + .44 * d), laca ? vec3(.20, .105, .06) : vec3(.10, .23, .17), roce * .65); brillo = laca ? .55 * (1. - roce) : 1.; }     // laca con roces y pan de oro con verdín
    #endif
    vec3 lisa = normalize(cara); float pie = smoothstep(0., 1.3, lugar.y - vbase); ao *= mix(.55, 1., pie); col *= mix(.80, 1., pie) * (1. + rasante(n, lisa) * 1.15); float blanca = nieve * smoothstep(.52, .72, lisa.y + (nube(lugar.xz * .8) - .5) * .3); if (blanca > .01) { float pisada = smoothstep(.50, .66, nube(lugar.xz * .42 + 3.) * .7 + nube(lugar.xz * 1.9) * .3) * .85 * smoothstep(.94, .99, lisa.y); vec3 zn = vec3(lugar.xz / 6., float(SUELOS + 5)), cn = pow(texture(capaColor, zn).rgb, vec3(2.2)); vec2 rn = texture(capaRelieve, zn).xy * 2. - 1.; blanca *= 1. - pisada; n = normalize(mix(n, normalize(lisa + vec3(-rn.x, 0., rn.y) * .8), blanca)); col = mix(col * mix(vec3(1.), vec3(.62, .70, .92), nieve * .6), cn * (.88 + .34 * smoothstep(.3, .7, nube(lugar.xz * .23))), blanca); } float s = toca(normalize(mix(lisa, n, .45))); c = banado(col, n, s, mix(.42, 1., ao)) + col * fl * (1.1 + .3 * n.y) * mix(1., .55, blanca);
    #ifndef CAPITAL
      c += col * lumbrePieza(lugar, n, (rel.b - .5) * .16) * mix(2.6, 1.2, blanca) * mix(.45, 1., ao);
    #endif
    vec3 H = normalize(L + V); c += solC * s * smoothstep(.965, .985, dot(n, H)) * (1. - rug) * .45 * (1. - blanca);
    #ifndef CAPITAL
      if (brillo > 0.) { vec3 R = reflect(-V, n); vec3 q = aireEn(R) * (dorado ? col * 2.2 : vec3(1.)); c += q * brillo * (dorado ? .20 + .65 * smoothstep(.35, .55, R.y) : .05 + .5 * pow(1. - max(0., dot(n, V)), 4.)); c += solC * s * smoothstep(.93, .96, dot(n, H)) * brillo * (dorado ? col * 2.5 : vec3(.35)); }   // laca y pan de oro
    #endif
    float orillo = smoothstep(.62, .78, 1. - max(0., dot(lisa, V))) * smoothstep(-.35, .35, dot(lisa, L) + .25); c += (solC * s * .30 + aireEn(reflect(-V, lisa)) * .10) * orillo * (.25 + col) * step(dist, 160.);
    #ifdef DRAGON
      c += solC * pow(1. - max(0., dot(n, V)), 2.5) * .55 * col + bajoC * pow(1. - max(0., dot(n, V)), 4.) * .25;
    #endif
  #endif
  pon(c, 1.);
}`;
