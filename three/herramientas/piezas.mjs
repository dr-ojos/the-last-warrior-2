// Lo que carga el creador de personajes: node herramientas/piezas.mjs [maniqui | <traje> ...]   (los trajes de src/creador/catalogo.json)
//   maniqui   ../salida/web/maniqui.glb: la malla con todas sus formas y animaciones
//   indice    solo rehace ../salida/web/piezas/indice.json, con las piezas de cada traje y sus materiales
//   traje     ../salida/web/piezas/<traje>.glb: la armadura sin juntar, pieza a pieza, con menos triángulos y texturas de 2048
import { existsSync, statSync } from 'node:fs';
import { mkdir, readFile, writeFile } from 'node:fs/promises';
import { resolve } from 'node:path';
import { NodeIO, PropertyType } from '@gltf-transform/core';
import { EXTMeshoptCompression, EXTTextureWebP } from '@gltf-transform/extensions';
import { dedup, prune, quantize, resample, simplifyPrimitive, textureCompress, weldPrimitive } from '@gltf-transform/functions';
import { MeshoptDecoder, MeshoptEncoder, MeshoptSimplifier } from 'meshoptimizer';
import sharp from 'sharp';

const salida = resolve(import.meta.dirname, '../../salida'), CATALOGO = JSON.parse(await readFile(resolve(import.meta.dirname, '../src/creador/catalogo.json'), 'utf8')), TRAJES = Object.keys(CATALOGO.trajes), pedidos = process.argv.slice(2);
/** triángulos que se quieren por traje; de rai y kurogane hay más de 400 000 en el original */
const META = 95000, MINIMO = 260;
await Promise.all([MeshoptEncoder.ready, MeshoptSimplifier.ready]);
const io = new NodeIO().registerExtensions([EXTMeshoptCompression, EXTTextureWebP]).registerDependencies({ 'meshopt.encoder': MeshoptEncoder });
const mb = f => (statSync(f).size / 1e6).toFixed(1) + ' MB';
async function guarda(doc, de, a, nota) { doc.createExtension(EXTMeshoptCompression).setRequired(true); await io.write(a, doc); console.log(`${nota}: ${mb(de)} -> ${mb(a)}`); }

async function maniqui() {
  const de = resolve(salida, 'personajes/maniqui.glb'), a = resolve(salida, 'web/maniqui.glb'), doc = await io.read(de);
  for (const m of doc.getRoot().listMeshes()) for (const p of m.listPrimitives()) p.setAttribute('TEXCOORD_0', null);
  // solo giran los huesos, y la cadera además se desplaza: el largo de cada hueso lo pone el cuerpo elegido
  for (const x of doc.getRoot().listAnimations()) for (const c of x.listChannels()) if (c.getTargetPath() === 'scale' || (c.getTargetPath() === 'translation' && c.getTargetNode().getName() !== 'pelvis')) { c.getSampler().dispose(); c.dispose(); }
  // a la octava de milímetro: los decimales que sobran no se ven y no se dejan comprimir
  for (const m of doc.getRoot().listMeshes()) for (const p of m.listPrimitives()) for (const t of p.listTargets()) { const q = t.getAttribute('POSITION'); q.setArray(q.getArray().map(v => Math.round(v * 8192) / 8192)).setSparse(false); }
  await doc.transform(prune({ keepLeaves: true, keepAttributes: true, keepExtras: true }), resample(), dedup({ propertyTypes: [PropertyType.ACCESSOR] }), quantize({ pattern: /^(NORMAL|WEIGHTS_0)$/, patternTargets: /^$/, quantizeNormal: 10 }));
  await guarda(doc, de, a, 'maniqui');
}
/** `error` va en metros: el traje interior va pegado a las placas y con más margen las atraviesa. Además de aligerar, quita los hilos y remaches sueltos que miden menos que el error: el labrado de rai son miles. */
function aligera(doc, p, parte, error) {
  const P = p.getAttribute('POSITION'), n = P.getCount(), xyz = new Float32Array(n * 3), v = []; for (let i = 0; i < n; i++) xyz.set(P.getElement(i, v), i * 3);
  const I = Uint32Array.from(p.getIndices().getArray()), [q] = MeshoptSimplifier.simplify(I, xyz, 3, Math.floor(I.length * parte / 3) * 3, error, ['Prune', 'ErrorAbsolute']);
  if (q.length) p.setIndices(doc.createAccessor().setType('SCALAR').setArray(q).setBuffer(doc.getRoot().listBuffers()[0])); simplifyPrimitive(p, { simplifier: MeshoptSimplifier, ratio: 1, error: 0 });
}
async function traje(nombre) {
  const de = resolve(salida, `armaduras/${nombre}.glb`), a = resolve(salida, `web/piezas/${nombre}.glb`), doc = await io.read(de), raiz = doc.getRoot(); let antes = 0, despues = 0;
  const mallas = raiz.listNodes().filter(n => n.getMesh()), cuenta = p => p.getIndices().getCount() / 3;
  for (const n of mallas) if (/^(katana|espada)_mano$/.test(n.getName())) { n.getMesh().dispose(); n.dispose(); } else for (const p of n.getMesh().listPrimitives()) antes += cuenta(p);
  const parte = Math.min(.55, META / antes);
  for (const n of mallas) if (!n.isDisposed()) for (const p of n.getMesh().listPrimitives()) {
    const t = cuenta(p), cara = p.getMaterial().getName().startsWith('rostro'); weldPrimitive(p);
    if (!cara) aligera(doc, p, Math.min(1, Math.max(parte, MINIMO / t)), n.getName() === 'traje' ? .0012 : .003);
    despues += cuenta(p);
  }
  for (const m of raiz.listMaterials()) m.setName(m.getName().replace(/\.\d+$/, '')).setOcclusionTexture(null);
  await doc.transform(prune({ keepLeaves: true }), dedup({ propertyTypes: [PropertyType.ACCESSOR, PropertyType.TEXTURE] }), quantize({ pattern: /^(NORMAL|TEXCOORD_0|WEIGHTS_0)$/, quantizeNormal: 10, quantizeTexcoord: 14 }),
    textureCompress({ encoder: sharp, targetFormat: 'webp', resize: [2048, 2048], quality: 82, slots: /^(baseColor|normal)/ }), textureCompress({ encoder: sharp, targetFormat: 'webp', resize: [1024, 1024], quality: 80, slots: /^metallic/ }));
  await guarda(doc, de, a, `${nombre}: ${Math.round(antes)} -> ${Math.round(despues)} triángulos`);
}
/** Qué piezas tiene cada traje ya hecho y de qué materiales: de aquí salen las listas de la página y la mira quien crea un personaje. */
async function indice() {
  const lista = {}; await MeshoptDecoder.ready; io.registerDependencies({ 'meshopt.decoder': MeshoptDecoder });
  for (const t of TRAJES) { const f = resolve(salida, `web/piezas/${t}.glb`); if (!existsSync(f)) continue; const p = lista[t] = {}; for (const n of (await io.read(f)).getRoot().listNodes()) if (n.getMesh()) { const s = Object.values(CATALOGO.sitios).some(x => new RegExp(x.piezas).test(n.getName())); if (!s) { console.error(`${t}: la pieza «${n.getName()}» no tiene sitio en catalogo.json`); process.exitCode = 1; } p[n.getName()] = n.getMesh().listPrimitives().map(x => x.getMaterial().getName()).join(' '); for (const m of p[n.getName()].split(' ')) if (!CATALOGO.grupos[m]) { console.error(`${t}: el material «${m}» de «${n.getName()}» no tiene grupo en catalogo.json`); process.exitCode = 1; } } }
  await writeFile(resolve(salida, 'web/piezas/indice.json'), '{\n' + Object.entries(lista).map(([t, p]) => `  "${t}": {\n${Object.entries(p).map(([a, b]) => `    "${a}": "${b}"`).join(',\n')}\n  }`).join(',\n') + '\n}\n'); console.log(`indice: ${Object.keys(lista).length} trajes, ${Object.values(lista).reduce((a, p) => a + Object.keys(p).length, 0)} piezas`);
}
const malos = pedidos.filter(x => !['maniqui', 'indice', ...TRAJES].includes(x)); if (malos.length) { console.error('No conozco: ' + malos.join(', ')); process.exit(1); }
await mkdir(resolve(salida, 'web/piezas'), { recursive: true });
for (const x of pedidos.length ? pedidos : ['maniqui', ...TRAJES]) if (x !== 'indice') await (x === 'maniqui' ? maniqui() : traje(x));
await indice();
