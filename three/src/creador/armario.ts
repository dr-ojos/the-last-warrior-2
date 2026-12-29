// Las piezas de las seis armaduras: se cargan al pedirlas, siguen al cuerpo, cambian de color y dicen qué parte del cuerpo tapan.
import * as THREE from 'three';
import type { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { type HitPointInfo, MeshBVH } from 'three-mesh-bvh';
import { ajusta, type Ajuste, type Maniqui, type Molde, viste } from './cuerpo.ts';
import { type Arma, BASE, colorDe, DEBAJO, GRUPO, LISTA_SITIOS, sitioDe, SUELTA, type Ficha, type Sitio, type Tinte, type Traje } from './ficha.ts';

const URL_PIEZAS = import.meta.glob<string>('../../../salida/web/piezas/*.glb', { query: '?url', import: 'default', eager: true });
const URL_ARMAS = import.meta.glob<string>('../../../salida/armas/{katana,katana_neon,xiake_katana,mandoble,gemela,lanza,hacha}.glb', { query: '?url', import: 'default', eager: true });
/** cuánto se meten hacia dentro, y a qué distancia de una placa empiezan */
const HUNDE = .011, CERCA = .04;
type Recolor = { color: { value: THREE.Color }; media: { value: THREE.Color }; modo: { value: number } };
interface Pieza { nombre: string; sitio: Sitio; malla: THREE.SkinnedMesh; geo: THREE.BufferGeometry; ajuste?: Ajuste; cubre?: Uint8Array; para?: Float32Array; indices: Uint32Array; bvh?: MeshBVH; caja?: THREE.Box3; /** qué vértices de una tela tapa esta placa */ sobre?: Map<Pieza, Uint8Array>; /** hacia dónde se mete la tela que va bajo una placa */ hunde?: Float32Array }
interface Trajes { piezas: Pieza[]; /** uno por sitio y material: así cada sitio puede llevar su color */ materiales: Map<string, { nombre: string; sitio: Sitio; m: THREE.MeshStandardMaterial; r: Recolor; brillo: THREE.Color }> }

/** Cambia el color sin perder el dibujo: guarda el claro y oscuro de la textura y le pone el tono elegido. La misma cuenta está en creador.py. */
function recolorea(m: THREE.MeshStandardMaterial): Recolor {
  const r: Recolor = { color: { value: new THREE.Color(1, 1, 1) }, media: { value: new THREE.Color(1, 1, 1) }, modo: { value: 0 } };
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, { uTinte: r.color, uMedia: r.media, uModo: r.modo });
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform vec3 uTinte, uMedia; uniform float uModo;').replace('#include <map_fragment>', `#include <map_fragment>
      if (uModo > 1.5) diffuseColor.rgb = min(vec3(1.), diffuseColor.rgb * uTinte / max(uMedia, vec3(.01)));
      else if (uModo > .5) { const vec3 L = vec3(.2126, .7152, .0722); diffuseColor.rgb = min(vec3(1.), uTinte * min(2.5, pow(dot(diffuseColor.rgb, L) / max(dot(uMedia, L), .002), .8))); }`);
  };
  m.customProgramCacheKey = () => 'creador'; return r;
}
/** Color medio, en lineal, de la parte de la textura que usan estas mallas. */
function media(geos: THREE.BufferGeometry[], mapa: THREE.Texture | null, liso: THREE.Color) {
  const c = new THREE.Color(), s = new THREE.Color(0, 0, 0); if (!mapa?.image) return liso.clone(); const L = 256, lienzo = document.createElement('canvas'); lienzo.width = lienzo.height = L; const x = lienzo.getContext('2d', { willReadFrequently: true })!; x.drawImage(mapa.image as CanvasImageSource, 0, 0, L, L); const d = x.getImageData(0, 0, L, L).data; let n = 0;
  for (const g of geos) { const uv = g.attributes.uv; if (!uv) continue; for (let i = 0; i < uv.count; i += 3) { const k = (Math.min(L - 1, Math.max(0, Math.floor(uv.getY(i) * L))) * L + Math.min(L - 1, Math.max(0, Math.floor(uv.getX(i) * L)))) * 4; s.add(c.setRGB(d[k] / 255, d[k + 1] / 255, d[k + 2] / 255, THREE.SRGBColorSpace)); n++; } }
  return n ? s.multiplyScalar(1 / n) : liso.clone();
}

/** Deja a la vista unos anillos de triángulos junto a los bordes: si no, al moverse se vería el hueco. */
function margen(c: Uint8Array, I: Uint32Array, de: Uint32Array, cuantos: number, anillos = 2) {
  const J = new Uint8Array(cuantos).fill(1); for (let i = 0; i < c.length; i++) if (!c[i]) J[de[i]] = 0;
  for (let vez = 0; vez < anillos; vez++) { const antes = J.slice(); for (let t = 0; t < I.length; t += 3) { const a = de[I[t]], b = de[I[t + 1]], d = de[I[t + 2]]; if (!(antes[a] && antes[b] && antes[d])) J[a] = J[b] = J[d] = 0; } }
  for (let i = 0; i < c.length; i++) c[i] = J[de[i]]; return c;
}

export class Armario {
  private trajes = new Map<Traje, Promise<Trajes>>(); private armas = new Map<Arma, Promise<THREE.Object3D>>(); private puestas = new Set<Pieza>(); private listos = new Map<Traje, Trajes>(); private turno = 0; private enMano: { arma: THREE.Object3D; l: 'l' | 'r' }[] = []; private agarre = { l: new THREE.Matrix4(), r: new THREE.Matrix4() }; private mano0 = 0;
  private cargador: GLTFLoader; private yo: Maniqui; private molde: Molde;
  constructor(cargador: GLTFLoader, yo: Maniqui) { this.cargador = cargador; this.yo = yo; this.molde = yo.molde; this.empuna(); }
  private carga(t: Traje) {
    let p = this.trajes.get(t); if (p) return p;
    p = this.cargador.loadAsync(URL_PIEZAS[`../../../salida/web/piezas/${t}.glb`]).then(g => {
      const piezas: Pieza[] = [], materiales: Trajes['materiales'] = new Map(), usan = new Map<string, THREE.BufferGeometry[]>();
      g.scene.updateMatrixWorld(true); g.scene.traverse(o => {
        if (!(o instanceof THREE.SkinnedMesh)) return; const nombre = sitioDe(o.name) ? o.name : o.parent?.name ?? '', sitio = sitioDe(nombre); if (!sitio) { console.warn('Pieza sin sitio:', t, o.name); return; }
        const orden = o.skeleton.bones.map(b => Math.max(0, this.molde.nombres.indexOf(b.name))), G = o.geometry as THREE.BufferGeometry, j = G.attributes.skinIndex as THREE.BufferAttribute, k = new Uint16Array(j.count * 4); for (let i = 0; i < j.count; i++) for (let e = 0; e < 4; e++) k[i * 4 + e] = orden[j.getComponent(i, e)];
        G.setAttribute('skinIndex', new THREE.BufferAttribute(k, 4)); const suyo = o.material as THREE.MeshStandardMaterial, material = suyo.name, llave = `${sitio}.${material}`; if (!materiales.has(llave)) { const m = suyo.clone(); m.envMapIntensity = 1.15; materiales.set(llave, { nombre: material, sitio, m, r: recolorea(m), brillo: m.emissive.clone() }); } usan.set(material, [...(usan.get(material) ?? []), G]);
        piezas.push({ nombre, sitio, geo: G, indices: Uint32Array.from(G.index!.array), malla: new THREE.SkinnedMesh(G, materiales.get(llave)!.m) });
      });
      const medias = new Map<string, THREE.Color>(); for (const x of materiales.values()) { if (!medias.has(x.nombre)) medias.set(x.nombre, media(usan.get(x.nombre)!, x.m.map, x.m.color)); x.r.media.value = medias.get(x.nombre)!; }
      const T = { piezas, materiales }; this.listos.set(t, T); return T;
    });
    p.catch(() => this.trajes.delete(t)); this.trajes.set(t, p); return p;
  }
  /** Pone y quita piezas hasta que coinciden con la ficha. Devuelve `false` si mientras cargaba se pidió otra cosa. */
  async pon(f: Ficha) {
    const mio = ++this.turno, trajes = [...new Set(Object.values(f.piezas))], T = await Promise.all(trajes.map(t => this.carga(t))), arma = f.arma === 'ninguna' ? undefined : await this.cargaArma(f.arma); if (mio !== this.turno) return false;
    const quiero = new Set(T.flatMap((x, i) => x.piezas.filter(p => f.piezas[p.sitio] === trajes[i])));
    for (const p of this.puestas) if (!quiero.has(p)) p.malla.removeFromParent(); for (const p of quiero) if (!p.malla.parent) this.yo.cuelga(p.malla); this.puestas = quiero;
    for (const x of this.enMano) x.arma.removeFromParent(); this.enMano = arma ? [{ arma, l: 'r' }, ...f.estilo === 'dobles' || f.arma === 'gemela' ? [{ arma: arma.clone(), l: 'l' as const }] : []] : []; for (const x of this.enMano) this.yo.hueso['hand_' + x.l].add(x.arma);
    this.talla(f.casco); this.sigue(); this.pinta(f); this.yo.tapa(this.tapado()); this.tapaTelas(); return true;
  }
  private casco = 1;
  /** Tamaño del casco. Lo aplica `sigue`. */
  talla(x = 1) { if (x === this.casco) return; this.casco = x; for (const T of this.listos.values()) for (const p of T.piezas) if (p.sitio === 'cabeza') p.para = undefined; }
  /** Lleva las piezas puestas al cuerpo de ahora. */
  sigue() {
    for (const p of this.puestas) {
      if (p.para === this.yo.desvio) continue; const a = p.geo.attributes.position; if (!p.ajuste) { const base = new Float32Array(a.count * 3); for (let i = 0; i < a.count; i++) base.set([a.getX(i), a.getY(i), a.getZ(i)], i * 3); p.geo.setAttribute('position', new THREE.BufferAttribute(base.slice(), 3)); p.ajuste = ajusta(this.molde, base, p.geo.index!.array, p.sitio === 'cabeza' ? 'casco' : p.sitio === 'cara' || p.nombre === 'pelo' ? 'cabeza' : p.sitio === 'llevadas' ? 'suelta' : undefined); }
      if (p.sitio === 'cabeza' && !p.ajuste.lados) { const l: [number, number] = [9, -9]; for (const T of this.listos.values()) if (T.piezas.includes(p)) for (const o of T.piezas) if (o.nombre === p.nombre) { const x = o.ajuste?.base ?? o.geo.attributes.position.array, n = o.geo.attributes.position; for (let i = 0; i < n.count; i++) { const v = o.ajuste ? x[i * 3] : n.getX(i); l[0] = Math.min(l[0], v); l[1] = Math.max(l[1], v); } } p.ajuste.lados = l; }
      const q = p.geo.attributes.position; viste(this.molde, p.ajuste, this.yo.desvio, q.array as Float32Array, this.casco); if (p.hunde) for (let i = 0; i < p.hunde.length; i++) (q.array as Float32Array)[i] -= p.hunde[i]; q.needsUpdate = true; p.para = this.yo.desvio;
    }
    for (const { arma, l } of this.enMano) { const k = this.yo.hueso.middle_01_r.position.length() / this.mano0, m = this.agarre[l].clone(); m.setPosition(new THREE.Vector3().setFromMatrixPosition(m).multiplyScalar(k)); arma.matrixAutoUpdate = false; arma.matrix.copy(m); }
  }
  /** Vértices del cuerpo que quedan debajo de alguna pieza, con un anillo de margen en los bordes. */
  private tapado() {
    const m = this.molde, n = m.base.length / 3, c = new Uint8Array(n); if (!this.puestas.size) return undefined;
    for (const p of this.puestas) { if (SUELTA.test(p.nombre)) continue; p.cubre ??= this.cubre(p, m.base, m.normales, .028, .05); for (let i = 0; i < n; i++) c[i] |= p.cubre[i]; }
    return margen(c, m.indices, m.costura.de, m.costura.cuantos);
  }
  /** Lo mismo con las telas pegadas y las placas que llevan justo encima. */
  private tapaTelas() {
    const placas = [...this.puestas].filter(p => !DEBAJO.test(p.nombre) && !SUELTA.test(p.nombre) && !['cabeza', 'cara'].includes(p.sitio));
    for (const t of this.puestas) {
      if (!DEBAJO.test(t.nombre)) continue; const a = t.ajuste!, n = a.base.length / 3, I = t.indices, c = new Uint8Array(n), N = new Float32Array(n * 3), u = new THREE.Vector3();
      for (let i = 0; i < n; i++) { const j = a.de[i] * 3; u.set(0, 0, 0); for (let k = 0; k < 3; k++) for (let e = 0; e < 3; e++) u.setComponent(e, u.getComponent(e) + this.molde.normales[a.tri[j + k] * 3 + e] * a.bar[j + k]); u.normalize().toArray(N, i * 3); }      // hacia fuera del cuerpo: hay telas con las normales del revés
      for (const p of placas) { p.sobre ??= new Map(); let s = p.sobre.get(t); if (!s) p.sobre.set(t, s = this.cubre(p, a.base, N, .012, .024, CERCA)); for (let i = 0; i < n; i++) c[i] |= s[i]; }
      let h = new Float32Array(a.cuantos); for (let i = 0; i < n; i++) { if (c[i]) h[a.de[i]] = HUNDE; c[i] = c[i] & 1; }
      for (let vez = 0; vez < 3; vez++) { const y = h.slice(); for (let i = 0; i < a.cuantos; i++) { let u = 0; const k0 = a.hasta[i], k1 = a.hasta[i + 1]; for (let k = k0; k < k1; k++) u += h[a.vecinos[k]]; if (k1 > k0) y[i] = Math.min(h[i], h[i] * .4 + u / (k1 - k0) * .6); } h = y; }      // sin escalón donde acaba la placa
      const H = t.hunde = new Float32Array(n * 3); for (let i = 0; i < n * 3; i++) H[i] = N[i] * h[a.de[i / 3 | 0]]; t.para = undefined;
      margen(c, I, a.de, a.cuantos, 1); const deja: number[] = []; for (let i = 0; i < I.length; i += 3) if (!(c[I[i]] && c[I[i + 1]] && c[I[i + 2]])) deja.push(I[i], I[i + 1], I[i + 2]); t.geo.setIndex(deja);
    }
    this.sigue();
  }
  /** Qué puntos tienen la pieza entre `dentro` metros por debajo y `fuera` metros por encima (3), o a menos de `cerca` metros (2). */
  private cubre(p: Pieza, base: Float32Array, normales: Float32Array, dentro: number, fuera: number, cerca = 0) {
    const n = base.length / 3, s = new Uint8Array(n), r = new THREE.Ray(), v = new THREE.Vector3(), junto = {} as HitPointInfo;
    if (!p.bvh) { const G = new THREE.BufferGeometry(); G.setAttribute('position', new THREE.BufferAttribute(p.ajuste!.base, 3)); G.setIndex(Array.from(p.indices)); p.bvh = new MeshBVH(G); p.caja = new THREE.Box3().setFromBufferAttribute(G.attributes.position as THREE.BufferAttribute).expandByScalar(.05); }
    for (let i = 0; i < n; i++) { v.fromArray(base, i * 3); if (!p.caja!.containsPoint(v)) continue; r.direction.fromArray(normales, i * 3); r.origin.copy(v).addScaledVector(r.direction, -dentro); if (p.bvh.raycastFirst(r, THREE.DoubleSide, 0, dentro + fuera)) s[i] = 3; else if (cerca && p.bvh.closestPointToPoint(v, junto, 0, cerca)) s[i] = 2; }
    return s;
  }
  pinta(f: Ficha) {
    for (const T of this.listos.values()) for (const x of T.materiales.values()) {
      const g = GRUPO[x.nombre] as Tinte | undefined, color = colorDe(f, x.sitio, x.nombre); if (g === 'luz') { x.m.emissive.copy(color ? this.luz(color, x.brillo) : x.brillo); continue; }
      const suyo = g === 'piel' ? color?.toLowerCase() !== BASE.piel && color : color; x.r.modo.value = suyo ? g === 'piel' ? 2 : 1 : 0; if (suyo) x.r.color.value.set(suyo);
    }
  }
  private luz(color: string, antes: THREE.Color) { const c = new THREE.Color(color), k = Math.max(antes.r, antes.g, antes.b) / Math.max(c.r, c.g, c.b, .01); return c.multiplyScalar(k); }
  /** Esconde por un momento lo que tapa el rostro. */
  descubre(si: boolean) { for (const p of this.puestas) if (['cabeza', 'cara'].includes(p.sitio)) p.malla.visible = !si; this.yo.tapa(this.tapadoSin(si)); }
  private tapadoSin(si: boolean) { if (!si) return this.tapado(); const todas = this.puestas; this.puestas = new Set([...todas].filter(p => !['cabeza', 'cara'].includes(p.sitio))); const c = this.tapado(); this.puestas = todas; return c; }
  get triangulos() { let n = 0; for (const p of this.puestas) n += p.geo.index!.count / 3; return Math.round(n); }
  get sitios() { return LISTA_SITIOS.filter(s => [...this.puestas].some(p => p.sitio === s)); }

  private cargaArma(a: Arma) {
    let p = this.armas.get(a); if (p) return p; p = this.cargador.loadAsync(URL_ARMAS[`../../../salida/armas/${a}.glb`]).then(g => { g.scene.traverse(o => { if (o instanceof THREE.Mesh) { o.castShadow = true; o.frustumCulled = false; } }); return g.scene; }); p.catch(() => this.armas.delete(a)); this.armas.set(a, p); return p;
  }
  /** La empuñadura, en el hueco del puño cerrado: a lo ancho de los nudillos y con el filo hacia donde pega la mano. Es la misma cuenta que en el combate. */
  private empuna() {
    const y = this.yo, m = new THREE.AnimationMixer(y.grupo), V = THREE.Vector3; m.clipAction(this.molde.clips.find(c => c.name === 'Sword_Idle')!).play(); m.setTime(.2); y.grupo.updateMatrixWorld(true);
    for (const l of ['l', 'r'] as const) {
      const p = (n: string) => y.hueso[`${n}_${l}`].getWorldPosition(new V()), hoja = p('index_01').sub(p('pinky_01')).normalize(), nudillo = p('middle_01'), filo = nudillo.clone().sub(p('hand')); filo.addScaledVector(hoja, -filo.dot(hoja)).normalize();
    const palma = p('middle_03').add(p('ring_03')).multiplyScalar(.5).sub(nudillo); palma.addScaledVector(hoja, -palma.dot(hoja)); palma.addScaledVector(filo, -palma.dot(filo)).normalize(); const centro = p('index_01').add(p('pinky_01')).multiplyScalar(.5).addScaledVector(palma, .026).addScaledVector(filo, -.012);
    this.agarre[l].makeBasis(new V().crossVectors(hoja, filo), hoja, filo).setPosition(centro).premultiply(y.hueso['hand_' + l].matrixWorld.clone().invert());
    }
    this.mano0 = y.hueso.middle_01_r.position.length(); m.stopAllAction(); m.uncacheRoot(y.grupo);
  }
}
