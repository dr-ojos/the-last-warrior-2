// El fuego de La Senda del Dragón. Cada llama se dibuja en su sitio, con brasas, humo y resplandor, y las luces
// más próximas al guerrero alumbran de verdad: laten, tiñen piedra, hierba y hojas, y hacen bailar las sombras.
import * as THREE from 'three';
import { COLUMNAS, type Terreno } from './mundo-datos';
import { CAPA_MUNDO, comun, type Luces } from './mundo-luz';
import { CIELO, CUERPOS, DECLARA, VIVAS, type LuzDragon } from './dragon-luz';

/** lo que alumbra: sitio, alcance, color ya con su fuerza, desfase del latido y si es llama o farol de papel */
interface Lumbre { x: number; y: number; z: number; alcance: number; r: number; g: number; b: number; h: number; llama: boolean }
const BRASAS = 11, HUMOS = 3, LEJOS = 210;
const suave = (a: number, b: number, v: number) => { const t = Math.max(0, Math.min(1, (v - a) / (b - a))); return t * t * (3 - 2 * t); };
/** cuánto alumbra en cada instante: el papel apenas respira, la leña salta */
export const late = (t: number, h: number, llama: boolean) => llama ? .86 + .13 * Math.sin(t * 9.1 + h) * Math.sin(t * 6.3 + h * 2.7) + .07 * Math.sin(t * 21 + h * 5) + .06 * Math.sin(t * 2.3 + h) : .97 + .03 * Math.sin(t * 2.7 + h);

const LLAMA_V = /* glsl */`
attribute vec4 sitio, trozo; attribute vec2 rasgo; varying vec2 q; varying vec4 v0; varying float vk, zorro; flat varying int parte;
void main() {
  float h = rasgo.x, T = sitio.w; zorro = rasgo.y; parte = int(trozo.x + .5); q = position.xy; vec3 c = sitio.xyz, arriba = vec3(viewMatrix[0][1], viewMatrix[1][1], viewMatrix[2][1]), lado = vec3(viewMatrix[0][0], viewMatrix[1][0], viewMatrix[2][0]), ojo = normalize(cameraPosition - c), sopla = vec3(.10, 0., .30) * viento; float d = length(cameraPosition - c); vk = 0.; vec3 w;
  if (parte == 0) {                                  // la llama gira para mirar a la cámara y se tumba un poco con el viento
    vec3 eje = normalize(mix(vec3(0., 1., 0.), arriba, .42)), o = normalize(cross(eje, ojo)); float y = q.y * .5 + .5; w = c + o * q.x * T * .74 + eje * (y * 2.25 - .20) * T + sopla * y * y * T * (.7 + .3 * sin(tiempo * 1.7 + h)) + ojo * T * .16;
  } else if (parte == 1) {                           // brasas que suben en remolino
    float s = trozo.y, k = fract(tiempo * (.26 + .20 * trozo.z) + s * 7.3 + h); vk = k; float g = s * 40. + tiempo * (1. + trozo.z) + k * 5.; w = c + vec3(cos(g), 0., sin(g)) * T * (.12 + .42 * k * trozo.z) + vec3(0., (.4 + k * (2.2 + 2.6 * trozo.z)) * T, 0.) + sopla * k * k * 5. * T; w += (lado * q.x + arriba * q.y) * (.021 + .018 * trozo.z) * max(1., d * .042) * (1.3 - k) * mix(1., 1.5, step(.8, trozo.z));
  } else if (parte == 2) {                           // un hilo de humo
    float k = fract(tiempo * .16 + trozo.y + h); vk = k; w = c + vec3(sin(h + k * 4.) * .16, 1.7 + k * 2.6, 0.) * T + sopla * k * k * 7. * T + (lado * q.x + arriba * q.y) * T * (.26 + .95 * k);
  } else w = c + vec3(0., .62 * T, 0.) + (lado * q.x + arriba * q.y) * T * 2.7 + ojo * T * .5;
  v0 = vec4(h, T, d, .86 + .13 * sin(tiempo * 9.1 + h) * sin(tiempo * 6.3 + h * 2.7) + .07 * sin(tiempo * 21. + h * 5.)); gl_Position = projectionMatrix * viewMatrix * vec4(w, 1.);
}`;
const LLAMA_F = CIELO + /* glsl */`
varying vec2 q; varying vec4 v0; varying float vk, zorro; flat varying int parte;
void echa(vec3 c, float a, float tapa) { gl_FragColor = vec4(c, 1.);
  #include <colorspace_fragment>
  gl_FragColor = vec4(gl_FragColor.rgb * a, a * tapa); }
void main() {
  float h = v0.x, aire = exp(-pow(v0.z * velo, 1.35)); vec3 fuera = mix(vec3(1., .20, .025), vec3(.30, .16, 1.), zorro), medio = mix(vec3(1., .47, .07), vec3(.52, .50, 1.), zorro), dentro = mix(vec3(1., .86, .42), vec3(.86, .92, 1.), zorro);
  if (parte == 0) {
    float y = q.y * .5 + .5, t = tiempo * 1.25 + h * 3.; float x = q.x + (nube1(vec2(h * 3., y * 1.7 - t * 1.5)) - .5) * y * 1.05;
    float n = nube1(vec2(x * 2.9 + h, y * 1.9 - t * 1.9)) * .60 + nube1(vec2(x * 6.4 + h * 3., y * 3.4 - t * 3.2)) * .40;
    float talle = .74 * sqrt(smoothstep(-.03, .24, y)) * pow(max(0., 1. - y), .72), f = talle * (.42 + 1.05 * n) - abs(x) - smoothstep(.22, .95, y) * (.60 - n) * 1.25, e = fwidth(f) * 1.1 + .012;
    float a = smoothstep(0., e, f); if (a < .01) discard; vec3 c = mix(fuera, medio, smoothstep(.10, .10 + e * 1.5, f)); c = mix(c, dentro, smoothstep(.27, .27 + e * 2., f + (.30 - y) * .16)); c = mix(c, vec3(1., .98, .86), smoothstep(.43, .50, f + (.24 - y) * .2)); c *= mix(1.02, 1.12, v0.w); echa(c, a * mix(1., .72, smoothstep(.55, 1., y)) * mix(aire, 1., .35), .88); return;
  }
  float r = length(q); if (r > 1.) discard;
  if (parte == 1) { echa(mix(dentro, fuera, smoothstep(.15, .85, vk)) * 1.1, smoothstep(1., .45, r) * smoothstep(0., .08, vk) * smoothstep(1., .6, vk) * aire, .35); return; }
  if (parte == 2) { float n = nube1(q * 2.1 + vec2(h, -tiempo * .5)); echa(mix(sombraC * .55, bajoC, .35) * mix(1., .35, nocheD), smoothstep(1., .25, r + n * .5) * smoothstep(0., .25, vk) * smoothstep(1., .45, vk) * .20 * aire * (1. - zorro), 1.); return; }
  float k = 1. - r; echa(medio, (k * k * k * .62 + smoothstep(.55, 1., k) * .20) * v0.w * mix(.30, .85, nocheD) * aire, 0.);
}`;

export class Fuegos {
  readonly malla: THREE.Mesh; private luces: Lumbre[] = []; private llamas: number[][] = []; private u: Luces & LuzDragon; private g: THREE.InstancedBufferGeometry; private cx = 1e9; private cz = 1e9; private ojo = 0;
  /** la luz que recibe el guerrero: hacia dónde está, su color y su fuerza */ readonly cara = { x: 0, y: 1, z: 0, r: 1, g: .6, b: .3, fuerza: 0 };
  private orden: { l: Lumbre; m: number }[] = Array.from({ length: VIVAS + 1 }, () => ({ l: undefined as unknown as Lumbre, m: 1e9 }));
  constructor(t: Terreno, u: Luces & LuzDragon) {
    this.u = u; const tipos = t.indice.piezas;
    for (let q = 0; q < t.piezas.length / COLUMNAS; q++) {
      const p = t.piezas.subarray(q * COLUMNAS, (q + 1) * COLUMNAS), k = tipos[p[0]], s = Math.sin(p[4]), c = Math.cos(p[4]); if (!k.l.length && !k.f) continue;
      const en = (x: number, y: number, z: number) => [p[1] + c * p[5] * x + s * p[7] * z, p[2] + p[6] * y, p[3] - s * p[5] * x + c * p[7] * z] as const;
      for (const f of k.f ?? []) { const [x, y, z] = en(f[0], f[1], f[2]); this.llamas.push([x, y, z, f[3] * p[6], (x * 1.7 + z * 2.3) % 50, f[4]]); }
      for (const l of k.l) { const [x, y, z] = en(l[0], l[1], l[2]); const m = Math.max(l[3], l[4], l[5]), blanda = (v: number, base: number) => (v * .45 + m * base * .55) * l[6], calida = l[3] >= l[5]; this.luces.push({ x, y, z, alcance: l[7] * 1.12, r: l[3] * l[6], g: calida ? blanda(l[4], .62) : l[4] * l[6], b: calida ? blanda(l[5], .26) : l[5] * l[6], h: (x * 1.7 + z * 2.3) % 50, llama: !!k.f }); }
    }
    const g = this.g = new THREE.InstancedBufferGeometry(), pos: number[] = [], tro: number[] = [], idx: number[] = []; let semilla = 3; const azar = () => (semilla = semilla * 16807 % 2147483647) / 2147483647;
    for (const parte of [3, 2, 0, 1]) for (let i = 0; i < [1, BRASAS, HUMOS, 1][parte]; i++) { const o = pos.length / 3, a = parte === 2 ? i / HUMOS : azar(), b = azar(); for (const [x, y] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) { pos.push(x, y, 0); tro.push(parte, a, b, 0); } idx.push(o, o + 1, o + 2, o, o + 2, o + 3); }
    g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('trozo', new THREE.Float32BufferAttribute(tro, 4)); g.setIndex(idx); const tope = Math.max(1, this.llamas.length);
    g.setAttribute('sitio', new THREE.InstancedBufferAttribute(new Float32Array(tope * 4), 4).setUsage(THREE.DynamicDrawUsage)); g.setAttribute('rasgo', new THREE.InstancedBufferAttribute(new Float32Array(tope * 2), 2).setUsage(THREE.DynamicDrawUsage)); g.instanceCount = 0;
    this.malla = new THREE.Mesh(g, new THREE.ShaderMaterial({ uniforms: { ...u }, vertexShader: comun(t) + LLAMA_V, fragmentShader: comun(t) + DECLARA + LLAMA_F, transparent: true, depthWrite: false, toneMapped: false, side: THREE.DoubleSide, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor }));
    this.malla.frustumCulled = false; this.malla.layers.set(CAPA_MUNDO); this.malla.renderOrder = 5;
  }
  get cuantas() { return this.llamas.length; }
  /** elige las luces que alumbran de verdad alrededor de (x, y, z) y las hace latir */
  paso(x: number, y: number, z: number, lejos: boolean) {
    const T = this.u.tiempo.value, noche = this.u.nocheD.value, D = this.u.lumbres.value.image.data as Float32Array, o = this.orden; for (const q of o) q.m = 1e9;
    for (const l of this.luces) {                    // las más próximas, contando con su alcance
      const dx = l.x - x, dz = l.z - z; if (dx * dx + dz * dz > 3600) continue; const m = Math.hypot(dx, (l.y - y) * .7, dz) - l.alcance * .8; if (m >= o[VIVAS].m) continue;
      let i = VIVAS; const suelto = o[i]; while (i > 0 && o[i - 1].m > m) { o[i] = o[i - 1]; i--; } o[i] = suelto; suelto.l = l; suelto.m = m;
    }
    const fin = Math.min(26, o[VIVAS].m), c = this.cara; let fx = 0, fy = 0, fz = 0, fr = 0, fg = 0, fb = 0, total = 0;
    for (let i = 0; i < VIVAS; i++) {
      const { l, m } = o[i]; if (m > 1e8) { D.fill(0, i * 4, i * 4 + 4); D.fill(0, 32 + i * 4, 36 + i * 4); continue; }
      const k = suave(fin, fin - 7, m) * late(T, l.h, l.llama) * (l.llama ? .46 + .54 * noche : .16 + .84 * noche) * .30, b = l.llama ? .10 : 0; D.set([l.x + Math.sin(T * 7.7 + l.h) * b, l.y + Math.sin(T * 5.9 + l.h) * b, l.z + Math.cos(T * 6.7 + l.h * 2) * b, l.alcance], i * 4); D.set([l.r * k, l.g * k, l.b * k, 1], 32 + i * 4);
      const dx = l.x - x, dy = l.y - y - 1, dz = l.z - z, d = Math.hypot(dx, dy, dz), w = Math.max(0, 1 - (d / l.alcance) ** 2) ** 2 * k; if (w > 0) { total += w; fx += dx / d * w; fy += dy / d * w; fz += dz / d * w; fr += l.r * w; fg += l.g * w; fb += l.b * w; }
    }
    let n0 = 0, radio = 0; for (let i = 0; i < VIVAS; i++) if (o[i].m < fin) { n0 = i + 1; radio = Math.max(radio, Math.hypot(o[i].l.x - x, o[i].l.z - z) + o[i].l.alcance + .2); } this.u.ambito.value.set(x, z, radio, n0); this.u.lumbres.value.needsUpdate = true;   // el espejo del agua llega más lejos, pero solo de las que cuentan
    const n = Math.hypot(fx, fy, fz) || 1, a = Math.max(fr, fg, fb, 1e-4); c.x = fx / n; c.y = fy / n; c.z = fz / n; c.r = fr / a; c.g = fg / a; c.b = fb / a; c.fuerza = total > 0 ? a : 0;
    const alcance = lejos ? 620 : LEJOS; if (Math.hypot(x - this.cx, z - this.cz) < 6 && alcance === this.ojo) return; this.cx = x; this.cz = z; this.ojo = alcance; let i = 0; const s = this.g.getAttribute('sitio') as THREE.InstancedBufferAttribute, r = this.g.getAttribute('rasgo') as THREE.InstancedBufferAttribute;
    const cerca = this.llamas.filter(f => Math.hypot(f[0] - x, f[2] - z) < alcance).sort((p, q) => p[2] - p[0] * .3 - q[2] + q[0] * .3); for (const f of cerca) { s.setXYZW(i, f[0], f[1], f[2], f[3]); r.setXY(i++, f[4], f[5]); }
    this.g.instanceCount = i; for (const q of [s, r]) { q.clearUpdateRanges(); q.addUpdateRange(0, i * q.itemSize); q.needsUpdate = true; } this.malla.visible = i > 0;
  }
  /** quién tapa la luz: el guerrero y los rivales que tenga más a mano */
  tapan(lista: { x: number; z: number; suelo?: number; y: number }[]) { const v = this.u.lumbres.value.image.data as Float32Array; for (let i = 0; i < CUERPOS; i++) { const l = lista[i], k = 64 + i * 4; if (l) v.set([l.x, (l.suelo ?? 0) + l.y, l.z, 1.75], k); else v.fill(0, k, k + 4); } }
}
