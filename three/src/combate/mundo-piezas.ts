// Las piezas del kit, los árboles y las rocas: una malla repetida por cada tipo. Al moverse se rehace
// la lista de lo que está cerca. Todas leen las mismas texturas y los mismos vértices.
import * as THREE from 'three';
import { COLUMNAS, descomprime, type Terreno } from './mundo-datos';
import { CAPA_MUNDO, comun, material, type Luces } from './mundo-luz';

const CELDA = 64; export const MECE = /* glsl */`
vec3 mece(vec3 w, float alto, float azar, vec3 pie) { float f = alto * alto * viento; w.xz += vec2(.30, .19) * f * (sin(tiempo * .9 + pie.x * .11 + pie.z * .07) * .5 + .35) * (1. + azar * .4); w.y += sin(tiempo * 2.3 + w.x * 1.7 + w.z * 1.3) * .035 * alto * viento; return w; }`;
const PIEZA_V = /* glsl */`
attribute vec4 tinta; attribute vec4 clase; attribute vec2 dato; varying vec2 vuv; varying vec4 vtinta; varying float vbase, vazar; flat varying int vcapa;
${MECE}
void main() {
  vuv = uv; vtinta = tinta * tinta; vcapa = int(clase.x * 255. + .5); vazar = dato.x; vbase = dato.y; vec4 w = instanceMatrix * vec4(position, 1.); vec3 pie = instanceMatrix[3].xyz; mat3 g = mat3(instanceMatrix); vec3 n = normalize(g * (normal / vec3(dot(g[0], g[0]), dot(g[1], g[1]), dot(g[2], g[2]))));
  #ifdef HOJA
    w.xyz = mece(w.xyz, clase.y, dato.x, pie); vtinta.rgb *= mix(vec3(.80, .9, .82), vec3(1.18, 1.05, .9), dato.x);
  #endif
  acaba(w.xyz, n);
}`;
const PIEZA_F = /* glsl */`
varying vec2 vuv; varying vec4 vtinta; varying float vbase, vazar; flat varying int vcapa;
void main() {
  despeja(1.9); vec3 uvc = vec3(vuv, float(vcapa)); vec4 t = texture(capaColor, uvc); vec3 n = normalize(cara), V = normalize(cameraPosition - lugar), L = dirLuna(); float dist = length(cameraPosition - lugar);
  #ifdef HOJA
    vec2 f = fwidth(vuv) * 512.; t.a *= 1. + .32 * max(0., log2(max(f.x, f.y))); if (t.a < .42) discard;
  #endif
  vec3 rel = texture(capaRelieve, uvc).rgb; float luz = luna(), alto = max(0., lugar.y - vbase); vec3 fl = farol(lugar.xz + n.xz * .8) * exp(-alto * .17), c;
  #ifdef HOJA
    vec3 col = pow(t.rgb, vec3(2.2)) * vtinta.rgb * 2.; float hueco = mix(.35, 1., vtinta.a) * mix(.5, 1., rel.b); if (dot(n, V) < 0.) n = normalize(n + V * .6); n = conRelieve(n, vuv, rel.xy * 2. - 1., .7 * smoothstep(50., 16., dist));
    float contra = pow(max(0., dot(-V, L)), 2.6); c = col * (colorLuna() * luz * (max(0., dot(n, L) * .75 + .25) + contra * 1.2) * hueco + bana(n) * hueco * 1.15 + fl * 1.1) * .86 + col * .015;
    c += colorLuna() * luz * pow(1. - abs(dot(n, V)), 3.) * .05 * hueco;
  #else
    vec3 brilla = vec3(0.); vec3 col = t.rgb * vtinta.rgb * 2.; float rug = rel.b;
    if (vcapa == 11) { c = vtinta.rgb * 2.6; c = mix(c, vec3(dot(c, vec3(.33))) * 1.4, .25); sale(c, 1.); return; }
    if (vcapa == 12) { c = vtinta.rgb * (t.r * t.r) * 3.1 * (.93 + .07 * sin(tiempo * 7. + vazar * 60.)); sale(c + .004, 1.); return; }
    if (dist < 70.) n = conRelieve(n, vuv, rel.xy * 2. - 1., .95 * smoothstep(70., 20., dist));
    if (vcapa == 10 && rug < .2) {                                       // cristal: unas ventanas encendidas y otras no
      float a = fract(sqrt(vtinta.r) * 7.31 + vazar * 13.7), q = fract(sqrt(vtinta.g) * 5.77 + vazar * 3.1); vec3 R = reflect(-V, n); float F = .06 + .94 * pow(1. - max(0., dot(n, V)), 4.);
      if (a > .50) brilla = mix(vec3(1., .52, .20), q > .8 ? vec3(.45, .72, 1.) : vec3(1., .70, .36), q) * t.r * t.r * (1.1 + a) * 1.25;
      c = brilla + cieloEn(R) * F * .8 + farol(lugar.xz + n.xz * 4.) * F * .5 + vec3(.004, .006, .012); sale(c, 1.); return;
    }
    float ao = vtinta.a; if (vcapa == 10) col = vec3(.03); c = col * (colorLuna() * luz * max(0., dot(n, L)) + bana(n) * ao + fl * (1.1 + .35 * n.y) * ao) * .62;
    vec3 R = reflect(-V, n), H = normalize(L + V); float F = pow(1. - max(0., dot(n, V)), 4.), liso = (1. - rug) * (1. - rug); c += liso * ((cieloEn(R) * .6 + farol(lugar.xz + R.xz * 3.) * exp(-alto * .1) * .8) * (.05 + F * .8) * ao + colorLuna() * luz * pow(max(0., dot(n, H)), 60.) * .4);
  #endif
  sale(c, 1.);
}`;
/** otros sombreadores para las mismas piezas; sin nada, los del mundo abierto */
export interface EstiloPiezas { V: string; F: string; mas: THREE.ShaderMaterialParameters; /** cuánto se ven los halos de las luces */ halo: THREE.IUniform<number>; /** también las piezas colocadas usan su copia `_l` a lo lejos */ ligeras?: boolean }
interface Lote { malla: THREE.InstancedMesh; hoja?: THREE.InstancedMesh; dato: THREE.InstancedBufferAttribute; n: number; tope: number }

export class Piezas {
  readonly grupo = new THREE.Group(); private lotes: (Lote | undefined)[]; private m: Float32Array; private info: Float32Array; private tipos: Uint16Array; private ligero: Uint16Array; private celdas: Uint32Array[] = []; private brillo: THREE.InstancedBufferGeometry; private clave = ''; private t: Terreno; readonly w: number;
  /** los vértices de todo el kit, para dibujar una pieza suelta */ readonly base: THREE.BufferGeometry;
  constructor(t: Terreno, u: Luces, kit: ArrayBuffer, estilo?: EstiloPiezas) {
    this.t = t; const i = t.indice, [nv, ni] = new Uint32Array(kit, 0, 2), v = new THREE.InterleavedBuffer(new Float32Array(kit, 8, nv * 8), 8), bytes = new Uint8Array(kit, 8, nv * 32), indices = new Uint32Array(kit, 8 + nv * 32, ni).slice(); const n4 = new Int8Array(nv * 4), c4 = new Uint8Array(nv * 4), k4 = new Uint8Array(nv * 4);
    for (let q = 0; q < nv; q++) for (let k = 0; k < 4; k++) { n4[q * 4 + k] = bytes[q * 32 + 12 + k] << 24 >> 24; c4[q * 4 + k] = bytes[q * 32 + 24 + k]; k4[q * 4 + k] = bytes[q * 32 + 28 + k]; }
    for (const p of i.piezas) for (let q = p.i[0]; q < p.i[0] + p.i[1] + p.i[2]; q++) indices[q] += p.v[0];
    const pos = new THREE.InterleavedBufferAttribute(v, 3, 0), uv = new THREE.InterleavedBufferAttribute(v, 2, 4), nor = new THREE.BufferAttribute(n4, 4, true), tin = new THREE.BufferAttribute(c4, 4, true), cla = new THREE.BufferAttribute(k4, 4, true), idx = new THREE.BufferAttribute(indices, 1);
    this.base = new THREE.BufferGeometry(); this.base.setAttribute('position', pos); this.base.setAttribute('normal', nor); this.base.setAttribute('uv', uv); this.base.setAttribute('tinta', tin); this.base.setAttribute('clase', cla); this.base.setIndex(idx);
    const V = estilo?.V ?? PIEZA_V, F = estilo?.F ?? PIEZA_F, macizo = material(t, u, V, F, estilo?.mas), hoja = material(t, u, V, F, { ...estilo?.mas, side: THREE.DoubleSide, defines: { ...estilo?.mas.defines, HOJA: 1 } });
    const sombra = new THREE.ShaderMaterial({ uniforms: { ...u }, side: THREE.DoubleSide, vertexShader: comun(t) + `attribute vec4 clase; attribute vec2 dato; varying vec2 vuv; flat varying int vcapa; ${MECE} void main() { vuv = uv; vcapa = int(clase.x * 255. + .5); vec4 w = instanceMatrix * vec4(position, 1.); w.xyz = mece(w.xyz, clase.y, dato.x, instanceMatrix[3].xyz); gl_Position = projectionMatrix * viewMatrix * w; }`, fragmentShader: comun(t) + 'varying vec2 vuv; flat varying int vcapa; void main() { if (texture(capaColor, vec3(vuv, float(vcapa))).a < .36) discard; gl_FragColor = vec4(1.); }' });
    // cada instancia, con su matriz ya hecha
    const np = t.piezas.length / COLUMNAS, total = np + t.nPlantas, cuenta = new Uint32Array(i.piezas.length); this.m = new Float32Array(total * 16); this.info = new Float32Array(total * 2); this.tipos = new Uint16Array(total); this.ligero = new Uint16Array(total); this.w = i.lado / CELDA; const listas: number[][] = Array.from({ length: this.w ** 2 }, () => []);
    const pon = (q: number, tipo: number, li: number, x: number, y: number, z: number, g: number, sx: number, sy: number, sz: number, azar: number) => { const s = Math.sin(g), c = Math.cos(g); this.m.set([c * sx, 0, -s * sx, 0, 0, sy, 0, 0, s * sz, 0, c * sz, 0, x, y, z, 1], q * 16); this.info[q * 2] = azar; this.info[q * 2 + 1] = y; this.tipos[q] = tipo; this.ligero[q] = li; cuenta[tipo]++; if (li !== tipo) cuenta[li]++; const a = Math.max(0, Math.min(this.w - 1, Math.floor((x - t.x0) / CELDA))), b = Math.max(0, Math.min(this.w - 1, Math.floor((z - t.z0) / CELDA))); listas[a * this.w + b].push(q); };
    const ligera = estilo?.ligeras ? i.piezas.map((p, k) => { const j = i.piezas.findIndex(o => o.n === p.n + '_l'); return j < 0 ? k : j; }) : undefined; if (ligera) this.radio = 110;
    for (let q = 0; q < np; q++) { const p = t.piezas.subarray(q * COLUMNAS, (q + 1) * COLUMNAS); pon(q, p[0], ligera?.[p[0]] ?? p[0], p[1], p[2], p[3], p[4], p[5], p[6], p[7], p[8]); }
    for (let q = 0; q < t.nPlantas; q++) { const p = t.planta(q), [a, b] = i.especies[p.especie]; pon(np + q, a, b, p.x, t.altura(p.x, p.z) - (i.piezas[a].n.startsWith('roca') ? .12 : .04), p.z, p.giro, p.k, p.k * (.9 + p.azar * .2), p.k, p.azar); }
    this.celdas = listas.map(l => Uint32Array.from(l));
    this.lotes = i.piezas.map((p, k) => {
      if (!cuenta[k]) return undefined; const tope = Math.min(cuenta[k], 6000), dato = new THREE.InstancedBufferAttribute(new Float32Array(tope * 2), 2).setUsage(THREE.DynamicDrawUsage); let matriz: THREE.InstancedBufferAttribute | undefined;
      const crea = (ini: number, largo: number, mt: THREE.Material) => { const g = new THREE.BufferGeometry(); g.setAttribute('position', pos); g.setAttribute('normal', nor); g.setAttribute('uv', uv); g.setAttribute('tinta', tin); g.setAttribute('clase', cla); g.setAttribute('dato', dato); g.setIndex(idx); g.setDrawRange(ini, largo); const o = new THREE.InstancedMesh(g, mt, matriz ? 1 : tope); if (matriz) o.instanceMatrix = matriz; else { matriz = o.instanceMatrix; matriz.setUsage(THREE.DynamicDrawUsage); } o.count = 0; o.frustumCulled = false; o.layers.set(CAPA_MUNDO); o.receiveShadow = true; o.castShadow = p.o === 1; this.grupo.add(o); return o; };
      const malla = crea(p.i[0], p.i[1] || 3, p.i[1] ? macizo : hoja); if (!p.i[1]) { malla.geometry.setDrawRange(p.i[0], p.i[2]); malla.customDepthMaterial = sombra; } const h = p.i[1] && p.i[2] ? crea(p.i[0] + p.i[1], p.i[2], hoja) : undefined; if (h) h.customDepthMaterial = sombra; return { malla, hoja: h, dato, n: 0, tope };
    });
    // resplandor de cada luz
    const g = this.brillo = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]); g.setAttribute('sitio', new THREE.InstancedBufferAttribute(new Float32Array(5000 * 4), 4).setUsage(THREE.DynamicDrawUsage)); g.setAttribute('luz', new THREE.InstancedBufferAttribute(new Float32Array(5000 * 3), 3).setUsage(THREE.DynamicDrawUsage)); g.instanceCount = 0;
    const halo = new THREE.Mesh(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { halo: estilo?.halo ?? { value: 1 } }, vertexShader: 'uniform float halo; attribute vec4 sitio; attribute vec3 luz; varying vec2 q; varying vec3 c; void main() { q = position.xy; vec4 v = viewMatrix * vec4(sitio.xyz, 1.); float d = -v.z; v.xy += position.xy * sitio.w; v.z += .5; c = luz * halo * smoothstep(420., 60., d); gl_Position = projectionMatrix * v; }', fragmentShader: 'varying vec2 q; varying vec3 c; void main() { float r = 1. - min(1., length(q)); gl_FragColor = vec4(c * (r * r * r * .34), 1.); }' })); halo.frustumCulled = false; halo.layers.set(CAPA_MUNDO); halo.renderOrder = 5; this.grupo.add(halo);
  }
  private radio = 62; private esfera = new THREE.Sphere(); private tronco = new THREE.Frustum(); private vp = new THREE.Matrix4();
  /** Rehace las listas con las celdas que se ven o que pueden dar sombra cerca de `c`. */
  reparte(c: THREE.Vector3, camara: THREE.PerspectiveCamera, alcance: number, fino: number) {
    this.tronco.setFromProjectionMatrix(this.vp.multiplyMatrices(camara.projectionMatrix, camara.matrixWorldInverse)); const { t, w } = this, a = Math.floor((c.x - t.x0) / CELDA), b = Math.floor((c.z - t.z0) / CELDA), k = Math.ceil(alcance / CELDA), usa: number[] = [];
    for (let i = Math.max(0, a - k); i <= Math.min(w - 1, a + k); i++) for (let j = Math.max(0, b - k); j <= Math.min(w - 1, b + k); j++) { const x = t.x0 + (i + .5) * CELDA, z = t.z0 + (j + .5) * CELDA, d = Math.hypot(x - c.x, z - c.z); if (d > alcance + 45 || !this.celdas[i * w + j].length) continue; this.esfera.center.set(x, t.altura(x, z) + 8, z); this.esfera.radius = this.radio; if (d < 92 || this.tronco.intersectsSphere(this.esfera)) usa.push(i * w + j); }
    const clave = usa.join() + Math.round(c.x / 9) + ',' + Math.round(c.z / 9) + ',' + fino; if (clave === this.clave) return; this.clave = clave;
    for (const l of this.lotes) if (l) l.n = 0; const sitio = this.brillo.getAttribute('sitio') as THREE.InstancedBufferAttribute, luz = this.brillo.getAttribute('luz') as THREE.InstancedBufferAttribute; let nl = 0; const piezas = t.indice.piezas, m = this.m;
    for (const q of usa) for (const id of this.celdas[q]) {
      const o = id * 16, x = m[o + 12], z = m[o + 14], d = Math.hypot(x - c.x, z - c.z), tipo = d > fino ? this.ligero[id] : this.tipos[id], p = piezas[tipo]; if (d > alcance + p.r || d > (p.g === 'flora' && p.y[1] < 1.6 ? 95 : p.y[1] < 1.4 ? 130 : 1e9)) continue; const l = this.lotes[tipo]!; if (l.n >= l.tope) continue;
      l.malla.instanceMatrix.array.set(m.subarray(o, o + 16), l.n * 16); l.dato.array[l.n * 2] = this.info[id * 2]; l.dato.array[l.n * 2 + 1] = this.info[id * 2 + 1]; l.n++;
      for (const e of p.l) { if (nl >= 5000) break; sitio.setXYZW(nl, x + m[o] * e[0] + m[o + 8] * e[2], m[o + 13] + m[o + 5] * e[1], z + m[o + 2] * e[0] + m[o + 10] * e[2], Math.min(4.5, .7 + e[6] * .75)); luz.setXYZ(nl++, e[3], e[4], e[5]); }
    }
    for (const l of this.lotes) if (l) { l.malla.count = l.n; l.malla.visible = l.n > 0; if (l.hoja) { l.hoja.count = l.n; l.hoja.visible = l.n > 0; } if (l.n) for (const [q, k2] of [[l.malla.instanceMatrix, 16], [l.dato, 2]] as const) { q.clearUpdateRanges(); q.addUpdateRange(0, l.n * k2); q.needsUpdate = true; } }
    this.brillo.instanceCount = nl; for (const [q, k2] of [[sitio, 4], [luz, 3]] as const) { q.clearUpdateRanges(); q.addUpdateRange(0, nl * k2); q.needsUpdate = true; }
  }
}
export async function kitDe(lee: (n: string) => Promise<ArrayBuffer>) { return descomprime(await lee('kit.bin')); }
