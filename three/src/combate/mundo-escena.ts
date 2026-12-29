// Monta el mundo abierto alrededor del distrito: carga los mapas, reparte lo que se dibuja según dónde
// esté el guerrero y lleva la luna, la niebla y la lluvia de la ciudad al campo.
import * as THREE from 'three';
import type { Escenario } from './escena';
import { abreCiudad } from './ciudad';
import { descomprime, type Terreno } from './mundo-datos';
import { CAPA_MUNDO, comun, luzMundo } from './mundo-luz';
import { kitDe, Piezas } from './mundo-piezas';
import { Suelo } from './mundo-terreno';

export const leeDe = (carpeta: string) => async (n: string) => { const r = await fetch(`${import.meta.env.BASE_URL}${carpeta}/${n}`); if (!r.ok) throw new Error(`${n}: ${r.status}`); return r.arrayBuffer(); };
export const lee = leeDe('mundo');
const suave = THREE.MathUtils.smoothstep, mezcla = THREE.MathUtils.lerp;

/** gotas en una caja que acompaña al guerrero */
function lluvia(t: Terreno, tiempo: THREE.IUniform<number>, foco: THREE.IUniform<THREE.Vector3>, fuerza: THREE.IUniform<number>) {
  const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, 0, 0, 1, 0, 0, 1, 1, 0, -1, 1, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]); const n = 3600, a = new Float32Array(n * 3); for (let i = 0; i < a.length; i++) a[i] = Math.random(); g.setAttribute('gota', new THREE.InstancedBufferAttribute(a, 3)); g.instanceCount = n;
  const m = new THREE.Mesh(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, uniforms: { tiempo, foco, fuerza }, vertexShader: `attribute vec3 gota; uniform float tiempo, fuerza; uniform vec3 foco; varying vec2 q; varying float a; void main() { vec3 c = vec3(44., 22., 44.); vec3 p = gota * c; p.y -= tiempo * (17. + gota.x * 5.); p.x -= tiempo * 1.1; vec3 o = foco + vec3(0., 5., 0.) - c * .5; p = o + mod(p - o, c); vec4 v = viewMatrix * vec4(p, 1.); vec3 d = mat3(viewMatrix) * vec3(.06, 1., 0.); v.xyz += d * position.y * .55; v.x += position.x * .0045 * max(1., -v.z * .09); q = position.xy; a = fuerza * smoothstep(1., 5., -v.z) * step(gota.z, fuerza); gl_Position = projectionMatrix * v; }`, fragmentShader: 'varying vec2 q; varying float a; void main() { gl_FragColor = vec4(vec3(.42, .52, .72) * a * .28 * (1. - abs(q.x)) * sin(q.y * 3.1416), 1.); }' }));
  m.frustumCulled = false; m.layers.set(CAPA_MUNDO); m.renderOrder = 6; return m;
}
/** partículas que suben de los bosques y del agua: luciérnagas */
function luciernagas(t: Terreno, u: Awaited<ReturnType<typeof luzMundo>>) {
  const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]); const n = 700, a = new Float32Array(n * 3); for (let i = 0; i < a.length; i++) a[i] = Math.random(); g.setAttribute('chispa', new THREE.InstancedBufferAttribute(a, 3)); g.instanceCount = n;
  const m = new THREE.Mesh(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { ...u }, vertexShader: comun(t) + `attribute vec3 chispa; varying vec2 q; varying float a; void main() { vec2 c = vec2(90.); vec2 p = chispa.xy * 90.; vec2 o = foco.xz - c * .5; p = o + mod(p - o, c); vec4 su = textureLod(mapaSuelos, aMapa(p), 0.); vec4 tr = (textureLod(mapaTrazos, aMapa(p), 0.) * 255. - 128.) / 16.; float s = chispa.z * 43.; p += vec2(sin(tiempo * .5 + s), cos(tiempo * .41 + s * 1.7)) * 1.3; float y = cotaFina(p) + .5 + 1.6 * chispa.z + .35 * sin(tiempo * .8 + s); a = campo * step(1., tr.a) * max(su.r, su.g) * pow(max(0., sin(tiempo * (.7 + chispa.x) + s)), 3.); vec4 v = viewMatrix * vec4(p.x, y, p.y, 1.); v.xy += position.xy * .13; q = position.xy; gl_Position = projectionMatrix * v; }`, fragmentShader: 'varying vec2 q; varying float a; void main() { float r = max(0., 1. - length(q)); gl_FragColor = vec4(vec3(.75, 1., .32) * (r * r * r + smoothstep(.72, .9, r)) * a, 1.); }' }));
  m.frustumCulled = false; m.layers.set(CAPA_MUNDO); m.renderOrder = 6; return m;
}

// Lo que cae sobre las bocas por donde el distrito se abre al resto de la ciudad.
function abreBocas(antiguos: THREE.Object3D[], t: Terreno) {
  const caja = new THREE.Box3(); let n = 0; for (const o of antiguos) o.traverse(m => {
    if (!(m instanceof THREE.Mesh) || m.name === 'asfalto' || (m as { isInstancedMesh?: boolean }).isInstancedMesh) return; if (m.name.includes('horizonte')) { m.visible = false; return; }
    caja.setFromObject(m); if (caja.isEmpty() || caja.max.x - caja.min.x > 60 || caja.max.z - caja.min.z > 60) return;
    for (const [x0, z0, x1, z1, r] of t.indice.bocas) if (caja.max.x > Math.min(x0, x1) - r * .7 && caja.min.x < Math.max(x0, x1) + r * .7 && caja.max.z > Math.min(z0, z1) - r * .7 && caja.min.z < Math.max(z0, z1) + r * .7 && caja.min.y < 3 && caja.max.y > .5) { m.visible = false; n++; break; }
  }); return n;
}

export async function abreMundo(mundo: Escenario, t: Terreno) {
  const { escena, camara, ambiente } = mundo, previos = new Set(escena.children), noche = abreCiudad(mundo);
  const [antes, kit, luces, flujo] = await Promise.all([noche, kitDe(lee), lee('luces.bin').then(descomprime), lee('flujo.bin').then(descomprime)]); const antiguos = escena.children.filter(o => { if (previos.has(o)) return false; let l = false; o.traverse(q => { if ((q as THREE.Light).isLight) l = true; }); return !l && (o as THREE.Light).isLight !== true && !(o as { target?: unknown }).target; });
  const u = await luzMundo(t, new Uint8Array(luces), new Uint8Array(flujo), ambiente.u.tiempo, ambiente.u.viento), suelo = new Suelo(t, u), piezas = new Piezas(t, u, kit), cae = { value: 1 }, gotas = lluvia(t, ambiente.u.tiempo, u.foco, cae), bichos = luciernagas(t, u);
  escena.updateMatrixWorld(true); abreBocas(antiguos, t); const panorama = antiguos.find(o => o instanceof THREE.Mesh && o.geometry instanceof THREE.SphereGeometry); const viejos = antiguos.filter(o => o !== panorama);
  escena.add(suelo.grupo, piezas.grupo, gotas, bichos); camara.layers.enable(CAPA_MUNDO); camara.far = 900; camara.updateProjectionMatrix();
  const sol = escena.children.find(o => o instanceof THREE.DirectionalLight && o.castShadow) as THREE.DirectionalLight, cielo = escena.children.find(o => o instanceof THREE.HemisphereLight) as THREE.HemisphereLight, niebla = escena.fog as THREE.FogExp2, borde = escena.children.find(o => o instanceof THREE.PointLight && o.color.getHex() === 0x86eaff) as THREE.PointLight;
  // la luz de las farolas cercanas también da en los luchadores
  const farol = new THREE.PointLight(0xffc27a, 0, 9, 1.6); escena.add(farol); const mapa = new Uint8Array(luces), brillo = (x: number, z: number, c: number) => { const i = Math.round((x - t.x0) / t.indice.paso), j = Math.round((z - t.z0) / t.indice.paso); if (i < 0 || j < 0 || i >= t.n || j >= t.n) return 0; const v = mapa[c * t.n * t.n + t.celda(i, j)] / 255; return v * v * 4; };
  const luna = new THREE.Color(0xa3bdff), claro = new THREE.Color(0xc4d2ff), aireCiudad = new THREE.Color('#1b1b35'), aireCampo = new THREE.Color('#26345a'); let quieto = false;
  const estado: EstadoMundo = { otea: 0, mirada: 0, enViejo: (x, z) => t.enViejo(x, z), salta: () => { quieto = false; }, alto: (x, z) => t.enViejo(x, z) ? 0 : Math.max(t.altura(x, z), t.agua(x, z)) }; mundo.mundo = estado; sol.shadow.camera.layers.enable(CAPA_MUNDO);
  return (x: number, z: number) => {
    antes(x, z); const [cx, cz] = t.indice.centro, e = cz - z, s = x - cx, fuera = Math.hypot(Math.max(-640 - e, e - 620, 0), Math.max(-600 - s, s - 600, 0)); u.campo.value += (suave(fuera, 0, 170) - u.campo.value) * (quieto ? .04 : 1); quieto = true; const c = u.campo.value, y = mundo.cota;
    estado.mirada += (estado.otea - estado.mirada) * .12; const mirada = estado.mirada < .002 ? 0 : estado.mirada; u.foco.value.set(x, y + 1 + mundo.sube, z); u.corta.value = 1 + mirada;
    borde.position.y += y; borde.intensity = mezcla(41, 26, c); sol.target.position.set(x, y, z - 4); sol.position.set(x - 14, y + 40, z - 32); sol.color.copy(luna).lerp(claro, c); sol.intensity = mezcla(1.25, 2.5, c); cielo.color.set(0x9aaaff); cielo.groundColor.set(0x60445e); cielo.intensity = mezcla(.62, .95, c);
    niebla.color.copy(aireCiudad).lerp(aireCampo, c); niebla.density = mezcla(mezcla(.013, .0052, c), mezcla(.0075, .0038, c), mirada) * (1 - .45 * suave(y, 20, 90)); farol.position.set(x + .8, y + 3 + mundo.sube, z - .6); const r = brillo(x, z, 0), g = brillo(x, z, 1), b = brillo(x, z, 2), m = Math.max(r, g, b, .001); farol.color.setRGB(r / m, g / m, b / m); farol.intensity = m * 13;
    const cerca = t.enViejo(x, z, mirada > .1 ? 260 : 75); for (const o of viejos) o.visible = cerca; const dentro = t.enViejo(x, z); cae.value += ((dentro ? 0 : 1 - c) - cae.value) * .05; gotas.visible = cae.value > .02; bichos.visible = c > .02;
    if (panorama) panorama.position.set(x, 0, z);
    camara.updateMatrixWorld(); const alcance = mirada > .05 ? 430 : 150 + Math.min(150, Math.max(0, y) * 1.5); suelo.reparte(u.foco.value, mirada > .05 ? 900 : alcance + 60); piezas.reparte(u.foco.value, camara, alcance, 62); suelo.hierba.visible = !dentro;
  };
}
export type EstadoMundo = { /** 1 mientras se otea el horizonte */ otea: number; mirada: number; /** la luz se ajusta de golpe al aparecer en otro sitio */ salta: () => void; enViejo: (x: number, z: number) => boolean; alto: (x: number, z: number) => number; /** solo en La Senda del Dragón: cuánto gira la vista, en radianes, al mirar el horizonte */ horizonte?: number; viaje?: (p: import('./dragon').Dragon, dt: number) => void; ruge?: () => void };
