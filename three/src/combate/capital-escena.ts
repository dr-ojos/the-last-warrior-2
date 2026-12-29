// Ryukyo, la Capital del Dragón: lo que esta ciudad añade a la escena de la senda. El perfil de rascacielos a lo
// lejos, el tren elevado, el dirigible, los fuegos sobre la bahía y los farolillos que suben al cielo.
import * as THREE from 'three';
import { HORAS_CAPITAL, VENTANAL } from './capital-luz';
import type { Luz, Paisaje } from './dragon-escena';
import { CIELO, DECLARA, MAS, PIEZA_FD, PIEZA_VD } from './dragon-luz';
import { descomprime, type Terreno } from './mundo-datos';
import { CAPA_MUNDO, comun, material } from './mundo-luz';

const V3 = THREE.Vector3, en = (e: number, s: number) => [s + 820, 1240 - e] as const, TORRE = en(946, -726), mas: THREE.ShaderMaterialParameters = { ...MAS, defines: { CAPITAL: 1 } };
const suelta = (o: THREE.Mesh, orden = 0) => { o.frustumCulled = false; o.layers.set(CAPA_MUNDO); o.renderOrder = orden; return o; };
const cuadro = (n: number, dato: Float32Array, k: number) => { const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]); g.setAttribute('dato', new THREE.InstancedBufferAttribute(dato, k)); g.instanceCount = n; return g; };
const AIRE = /* glsl */`vec3 conAire(vec3 c) { vec3 v = lugar - cameraPosition; float d = length(v); v /= d; return mix(c, aireEn(normalize(v + vec3(0., .12, 0.))), 1. - exp(-pow(d * velo, 1.35))); }`;

/** los edificios altos que quedan más allá de lo que se dibuja con detalle: una caja con sus ventanas */
async function perfil(t: Terreno, u: Luz, lee: (n: string) => Promise<ArrayBuffer>) {
  const f = new Float32Array(await descomprime(await lee('perfil.bin'))), n = f.length / 8, g = new THREE.InstancedBufferGeometry(), caja = new THREE.BoxGeometry(1, 1, 1).translate(0, .5, 0), b = new THREE.InstancedInterleavedBuffer(f, 8);
  g.setAttribute('position', caja.getAttribute('position')); g.setAttribute('normal', caja.getAttribute('normal')); g.setIndex(caja.index); g.setAttribute('sitio', new THREE.InterleavedBufferAttribute(b, 4, 0)); g.setAttribute('talla', new THREE.InterleavedBufferAttribute(b, 4, 4)); g.instanceCount = n;
  const hasta = { value: 200 };
  // columnas del archivo: x, y, z, ancho · fondo, alto, giro, azar
  const o = suelta(new THREE.Mesh(g, new THREE.ShaderMaterial({ ...mas, uniforms: { ...u, hasta }, vertexShader: comun(t) + /* glsl */`
attribute vec4 sitio, talla; uniform float hasta; varying vec3 lugar, cara; varying vec2 vuv; varying float vazar, vcara;
void main() { float s = sin(talla.z), c = cos(talla.z); vec3 q = position * vec3(sitio.w, talla.y, talla.x), n = normal; q = vec3(q.x * c + q.z * s, q.y, q.z * c - q.x * s); n = vec3(n.x * c + n.z * s, n.y, n.z * c - n.x * s); lugar = sitio.xyz + q; cara = n; vazar = talla.w; vcara = abs(normal.y);
  vuv = vec2(abs(normal.x) > .5 ? position.z * talla.x : position.x * sitio.w, talla.y - position.y * talla.y) / vec2(2.4, 3.8); float d = length(sitio.xz - foco.xz); gl_Position = d < hasta - 14. ? vec4(0., 0., -9., 1.) : projectionMatrix * viewMatrix * vec4(lugar, 1.); }`,
    fragmentShader: comun(t) + DECLARA + CIELO + 'varying vec3 lugar, cara; varying vec2 vuv; varying float vazar, vcara; vec4 vtinta = vec4(1.); const int vcapa = 0;\n' + VENTANAL + AIRE + /* glsl */`
void main() { vec3 n = normalize(cara), V = normalize(cameraPosition - lugar); float s = smoothstep(.02, .16, dot(n, solD)); vec3 muro = mix(vec3(.30, .34, .48), vec3(.46, .40, .46), vazar) * (mix(sombraC * .8, solC, s) + bajoC * .12), c = vcara > .5 ? muro * .7 : ventanal(vuv, floor(vazar * 910.), fract(vazar * 7.3), n, V); if (vcara < .5) { float pilar = smoothstep(.10, .06, abs(fract(vuv.x * .25) - .5) * 0. + min(fract(vuv.x * .25), 1. - fract(vuv.x * .25))); c = mix(c, muro, .22 + .5 * pilar); }
  float borde = smoothstep(.55, .25, vuv.y) * step(vcara, .5); vec3 neon = vazar < .25 ? vec3(.2, .9, 1.) : vazar < .5 ? vec3(1., .3, .62) : vazar < .75 ? vec3(1., .68, .28) : vec3(.62, .42, 1.); c += neon * borde * nocheD * 1.3; gl_FragColor = vec4(revela(conAire(c)), 1.);\n#include <colorspace_fragment>\n}` }))); return { o, hasta };
}

export const CAPITAL: Paisaje = {
  carpeta: 'capital', mas, horas: HORAS_CAPITAL, emblemas: [0, 1, 2, 5, 4, -1, 3, 4], arena: [21, 7], ligeras: true, alcance: [165, .6, 130, 900], fino: 74, alza: 14, claro: .9,
  hitos: [en(900, -300), en(-200, 260), en(900, -300), TORRE, TORRE, TORRE, TORRE, TORRE],
  vuelos: (ruta, puente, S) => [
    { x: en(-1500, -1000)[0], z: en(-1500, -1000)[1], r: 420, talla: .9, paso: 20, p: a => { const [x, z] = en(-1545, -960); return new V3(x + Math.sin(a) * 88, 176 + 13 * Math.sin(a * 2 + .6), z + Math.cos(a) * 96); } },
    ...([[-300, 150, 14], [-540, 150, 14]] as const).map(([e, s, baja]) => { const [x, z] = en(e, s); return puente(x, z, ruta(x, z)[2], 0, -1, baja); }),
    { x: TORRE[0], z: TORRE[1], r: 260, talla: 1.15, paso: 24, p: a => new V3(TORRE[0] + Math.sin(a) * 58, 92 + 26 * Math.sin(a * 2 + 1), TORRE[1] + Math.cos(a) * 58) },
    { x: 0, z: 0, r: 90, talla: 1.05, paso: 25, p: a => new V3(Math.sin(a) * 84 - 6, S.cumbre + 14 + 13 * Math.sin(a * 2), Math.cos(a) * 84) },
  ],
  async vida({ mundo, t, u, piezas, lee }) {
    const { escena } = mundo, { o: lejos, hasta } = await perfil(t, u, lee), tiempo = u.tiempo; escena.add(lejos);
    // piezas del kit que se mueven solas: los seis coches de cada tren y el dirigible
    const movil = (nombre: string, n: number) => { const p = t.indice.piezas.find(q => q.n === nombre)!, g = new THREE.BufferGeometry(); for (const [k, a] of Object.entries(piezas.base.attributes)) g.setAttribute(k, a); g.setIndex(piezas.base.index); g.setDrawRange(p.i[0], p.i[1]); const dato = new THREE.InstancedBufferAttribute(new Float32Array(n * 2), 2); g.setAttribute('dato', dato); const o = new THREE.InstancedMesh(g, material(t, u, PIEZA_VD, PIEZA_FD, mas), n); o.frustumCulled = false; o.layers.set(CAPA_MUNDO); o.receiveShadow = true; o.castShadow = p.o === 1; escena.add(o); return { o, dato }; };
    const COCHES = 6, tren = movil('tren', COCHES * 2), nave = movil('zepelin', 2), m = new THREE.Matrix4(), eje = new V3(0, 1, 0), giro = new THREE.Quaternion(), uno = new V3(1, 1, 1), sitio = new V3(), [xv] = en(0, 104);
    for (let i = 0; i < COCHES * 2; i++) { tren.dato.setXY(i, i * .13, 6); } for (let i = 0; i < 2; i++) nave.dato.setXY(i, i * .4, 0);

    // fuegos artificiales sobre la bahía: cada flor nace de un punto, se abre en esfera y cae
    { const flores = 9, chispas = 150, a = new Float32Array(flores * chispas * 4); for (let i = 0; i < flores * chispas; i++) { const k = i % chispas, y = 1 - 2 * (k + .5) / chispas, r = Math.sqrt(1 - y * y), g = k * 2.39996; a.set([Math.cos(g) * r, y, Math.sin(g) * r, Math.floor(i / chispas)], i * 4); }
      const [fx, fz] = en(-330, -30); escena.add(suelta(new THREE.Mesh(cuadro(flores * chispas, a, 4), new THREE.ShaderMaterial({ ...MAS, uniforms: { ...u, base: { value: new V3(fx, 0, fz) } }, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, vertexShader: comun(t) + DECLARA + /* glsl */`
attribute vec4 dato; uniform vec3 base; varying vec2 q; varying vec3 c;
void main() { float f = dato.w, ciclo = 5.4, k = tiempo / ciclo + f * .371, n = floor(k), a = fract(k) * ciclo; vec2 z = vec2(azar1(vec2(n, f)), azar1(vec2(n + 9., f + 3.))); vec3 o = base + vec3((z.x - .5) * 300., 130. + z.y * 95., (azar1(vec2(n + 4., f)) - .5) * 360.); float sube = smoothstep(0., 1.2, a), abre = max(0., a - 1.2), radio = 46. * (.7 + .6 * z.y) * (1. - exp(-abre * 2.4)), vive = smoothstep(3.6, .6, abre) * step(.001, abre) * nocheD * smoothstep(1.4, 2., avance);
  vec3 p = o + dato.xyz * radio * (.92 + .16 * azar1(dato.xy * 90.)) - vec3(0., abre * abre * 2.6, 0.); if (abre <= 0.) { p = o - vec3(0., (1. - sube) * 130., 0.); vive = step(dato.y, -.97) * .6 * nocheD * smoothstep(1.4, 2., avance); }
  vec3 t1 = z.x < .3 ? vec3(1., .62, .22) : z.x < .55 ? vec3(1., .30, .52) : z.x < .8 ? vec3(.36, .82, 1.) : vec3(.72, .52, 1.); c = mix(t1, vec3(1., .94, .8), smoothstep(.28, .0, abre)) * vive * mix(.12, 1., smoothstep(.0, .55, abre)) * (.75 + .5 * sin(tiempo * 24. + dato.x * 60.) * smoothstep(1.2, 2.4, abre)) * 1.6; vec4 v = viewMatrix * vec4(p, 1.); v.xy += position.xy * (.55 + .0021 * -v.z) * (1.2 - .25 * abre * .4); q = position.xy; gl_Position = vive < .01 ? vec4(0., 0., -9., 1.) : projectionMatrix * v; }`, fragmentShader: 'varying vec2 q; varying vec3 c; void main() { float r = max(0., 1. - length(q)); gl_FragColor = vec4(c * (r * r + step(.62, r)), 1.); }' })), 4)); }

    // farolillos de papel que suben desde el barrio y cruzan la noche
    { const n = 260, a = new Float32Array(n * 4); for (let i = 0; i < a.length; i++) a[i] = Math.random();
      escena.add(suelta(new THREE.Mesh(cuadro(n, a, 4), new THREE.ShaderMaterial({ ...MAS, uniforms: { ...u }, transparent: true, depthWrite: false, vertexShader: comun(t) + DECLARA + /* glsl */`
attribute vec4 dato; varying vec2 q; varying float a, h;
void main() { vec3 caja = vec3(230., 120., 230.), o = vec3(foco.x - 175., foco.y + 6., foco.z - 115.), p = dato.xyz * caja; p.y += tiempo * (.9 + dato.w); p.x += sin(tiempo * .2 + dato.w * 40.) * 4.; p.z -= tiempo * .8; p = o + mod(p - o, caja); float y = (p.y - o.y) / caja.y; vec4 v = viewMatrix * vec4(p, 1.); v.xy += position.xy * vec2(.55, .72) * (.8 + .5 * dato.w); q = position.xy; h = dato.w; a = smoothstep(2.55, 3., avance) * smoothstep(4.4, 3.6, avance) + .55 * smoothstep(5.4, 6., avance); a *= smoothstep(0., .12, y) * smoothstep(1., .75, y) * step(dato.x + dato.z, 1.5); gl_Position = a < .01 ? vec4(0., 0., -9., 1.) : projectionMatrix * v; }`, fragmentShader: DECLARA + CIELO + 'varying vec2 q; varying float a, h; void main() { float x = abs(q.x) / mix(.62, .92, smoothstep(-1., .7, q.y)); if (x > 1. || abs(q.y) > .95) discard; vec3 c = mix(vec3(1., .32, .10), vec3(1., .82, .42), smoothstep(1., -1., q.y) * (1. - x * .55)) * (1. - .35 * step(.86, abs(q.y))); gl_FragColor = vec4(revela(c * 1.35), a);\n#include <colorspace_fragment>\n}' })), 5)); }

    return (dt, x, z, alcance) => {
      hasta.value = alcance; lejos.visible = u.avance.value > .9 || alcance > 400; const T = tiempo.value, L = 2300;
      for (let k = 0; k < 2; k++) { const v = k ? -1 : 1, c = ((T * 21 * v + k * 1100) % L + L) % L; for (let i = 0; i < COCHES; i++) { const e = -90 + c - i * 19.4 * v; m.compose(sitio.set(xv + (k ? 2.1 : -2.1), e < -70 || e > 1790 ? -400 : 6 + 7.4, 1240 - e), giro.setFromAxisAngle(eje, k ? 0 : Math.PI), uno); tren.o.setMatrixAt(k * COCHES + i, m); } }
      for (const [i, [e, s, r, y]] of ([[1010, -330, 150, 112], [420, 120, 190, 96]] as const).entries()) { const a = T * .021 * (i ? -1 : 1) + i * 2, [cx, cz] = en(e, s), sg = i ? -1 : 1; m.compose(sitio.set(cx + Math.sin(a) * r, y + Math.sin(T * .3 + i) * 2, cz + Math.cos(a) * r), giro.setFromAxisAngle(eje, a + Math.PI / 2 * sg), uno); nave.o.setMatrixAt(i, m); }
      tren.o.instanceMatrix.needsUpdate = nave.o.instanceMatrix.needsUpdate = true; const ciudad = x > -900 && z < 1500; tren.o.visible = nave.o.visible = ciudad; void dt;
    };
  },
};
