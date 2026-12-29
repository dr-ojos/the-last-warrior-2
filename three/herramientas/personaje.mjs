// Copia ligera de un personaje creado, lista para el combate: npm run personaje -- capitana   ->   ../salida/web/capitana.glb y capitana.json
// Una malla por material, menos triángulos, una textura de color por traje y sus animaciones. Sin el arma de la mano, que el combate pone aparte.
// El .json dice de qué traje y material sale cada malla, el color de su luz, su arma y su estatura.
// En el combate, cada tabla de color aclara y tiñe para su traje. Aquí el color lo eligió quien creó el personaje: de la tabla se toma solo cuánto aclara, sin su tinte, y a lo `repintado` no se le toca el color.
import { existsSync, readFileSync, statSync, writeFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { NodeIO, PropertyType } from '@gltf-transform/core';
import { ALL_EXTENSIONS, EXTMeshoptCompression } from '@gltf-transform/extensions';
import { dedup, joinPrimitives, prune, quantize, simplifyPrimitive, textureCompress, weldPrimitive } from '@gltf-transform/functions';
import { MeshoptEncoder, MeshoptSimplifier } from 'meshoptimizer';
import sharp from 'sharp';

const nombre = process.argv[2]; if (!nombre) { console.error('Falta el nombre: npm run personaje -- capitana'); process.exit(1); }
const salida = resolve(import.meta.dirname, '../../salida'), de = resolve(salida, `personajes/${nombre}.glb`), a = resolve(salida, `web/${nombre}.glb`), ficha = JSON.parse(readFileSync(resolve(salida, `fichas/${nombre}.json`), 'utf8'));
if (existsSync(a) && !existsSync(a.replace(/glb$/, 'json'))) { console.error(`salida/web/${nombre}.glb es de otra herramienta: elige otro nombre`); process.exit(1); }
/** Parte de los triángulos que se conserva y error máximo. Lo que rodea la cara se mira de cerca y casi no pierde forma. */
const DEJA = { neon: [.42, .0010], traje: [.24, .003], tela: [.32, .003], placa: [.40, .0012], porcelana: [.36, .0014], mecanismo: [.30, .0020], cuero: [.30, .0020], carmin: [.32, .0025], cuerda: [.40, .002], pelo: [.38, .0016], cinta: [.42, .0014], rostro: [.95, .0002], piel: [.60, .0010], pintura: [.60, .0008] };
const CERCA = /^(kabuto|kasa|casco|capucha|visera|mascara)/, FINO = { cuero: [.18, .0016], neon: [.40, .0006] };
/** Lo que cuelga de la cintura se mueve como tela. La malla del faldón de rai va bajo las placas y no. */
const cuelga = (pieza, traje) => traje === 'rai' ? /^faldon_tela/.test(pieza) : /^(faldon|kusazuri)/.test(pieza);

await Promise.all([MeshoptEncoder.ready, MeshoptSimplifier.ready]);
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.encoder': MeshoptEncoder });
const doc = await io.read(de), raiz = doc.getRoot(), piel = raiz.listSkins()[0], bufer = raiz.listBuffers()[0], grupos = new Map(), pantalon = new Set(); let antes = 0, despues = 0, alto = 0;
for (const n of raiz.listNodes()) {
  const m = n.getMesh(); if (!m) continue;
  if (!/^arma(_izquierda)?$/.test(n.getName())) for (const p of m.listPrimitives()) {
    const k = p.getMaterial(), traje = k.getName().split('_')[0], P = p.getAttribute('POSITION'), cuantos = P.getCount(); alto = Math.max(alto, P.getMax([])[1]);
    p.setAttribute('_FALDA', doc.createAccessor().setType('SCALAR').setArray(new Float32Array(cuantos).fill(cuelga(n.getName(), traje) ? 1 : 0)).setBuffer(bufer));
    if (n.getName() === 'pantalon') pantalon.add(p);
    antes += p.getIndices().getCount() / 3; grupos.set(k, [...(grupos.get(k) ?? []), [p, CERCA.test(n.getName())]]);
  }
  n.setMesh(null).setSkin(null); n.dispose();
}

// El exportador de Blender añade un hueso de sobra. Se quita si ningún vértice depende de él, para que el esqueleto sea el mismo que el de los demás.
const sobra = piel.listJoints().findIndex(j => j.getName() === 'neutral_bone');
if (sobra >= 0) {
  const J = [], W = []; for (const l of grupos.values()) for (const [p] of l) { const j = p.getAttribute('JOINTS_0'), w = p.getAttribute('WEIGHTS_0'); for (let i = 0; i < j.getCount(); i++) { j.getElement(i, J); w.getElement(i, W); if (J.some((x, q) => x === sobra && W[q] > 0)) throw Error('hay vértices sin hueso: revisa los pesos en Blender'); } }
  if (sobra !== piel.listJoints().length - 1) throw Error('el hueso de sobra no es el último'); const h = piel.listJoints()[sobra], M = piel.getInverseBindMatrices(); M.setArray(M.getArray().slice(0, sobra * 16)); piel.removeJoint(h);
  for (const c of raiz.listAnimations()) for (const x of c.listChannels()) if (x.getTargetNode() === h) x.dispose(); h.dispose();
}

// Las láminas de la cadera se apartan de unas piernas de este grosor (`PIERNAS`, en falda.ts). Un pantalón ancho sobresalía y se las tragaba al correr: se ciñe solo donde ellas lo tapan.
const hueso = n => { const k = piel.listJoints().findIndex(j => j.getName() === n), m = piel.getInverseBindMatrices().getElement(k, []); return [0, 1, 2].map(i => -(m[i * 4] * m[12] + m[i * 4 + 1] * m[13] + m[i * 4 + 2] * m[14])); }, paso = (x, a, b) => { const k = Math.max(0, Math.min(1, (x - a) / (b - a))); return k * k * (3 - 2 * k); };
if (pantalon.size && [...grupos.values()].flat().some(([p]) => p.getAttribute('_FALDA').getElement(0, [])[0] > .5)) {
  const talla = hueso('pelvis')[1]; for (const p of pantalon) for (const l of 'lr') {
    const A = hueso('thigh_' + l), B = hueso('calf_' + l), e = B.map((x, i) => x - A[i]), l2 = e.reduce((s, x) => s + x * x, 0), lado = Math.sign(A[0]), P = p.getAttribute('POSITION').clone(), v = [];
    for (let i = 0; i < P.getCount(); i++) { P.getElement(i, v); const t = v.reduce((s, x, j) => s + (x - A[j]) * e[j], 0) / l2, c = A.map((x, j) => x + e[j] * t), r = Math.hypot(...v.map((x, j) => x - c[j])), tope = talla * (.105 + .035 * Math.max(0, t)) - .010, k = paso(t, -.45, -.12) * (1 - paso(t, .50, .82)) * paso(v[0] * lado, .005, .05); if (r > tope && k) { const f = 1 + (tope / r - 1) * k; P.setElement(i, v.map((x, j) => c[j] + (x - c[j]) * f)); } }
    p.setAttribute('POSITION', P);
  }
}

// Cada tono traía su textura entera. Cada material ocupa su trozo del dibujo, así que caben todos en una por traje.
const repintado = new Set([...grupos.keys()].filter(k => k.getBaseColorTexture()?.getName().startsWith(nombre + '_'))), LADO = 2048, trajes = new Map(); let pisados = 0;
for (const k of grupos.keys()) { const t = k.getName().split('_')[0]; if (k.getBaseColorTexture()) trajes.set(t, [...(trajes.get(t) ?? []), k]); }
for (const [traje, suyos] of trajes) {
  const texturas = [...new Set(suyos.map(k => k.getBaseColorTexture()))]; if (texturas.length < 2) continue;
  const lee = t => sharp(t.getImage()).resize(LADO, LADO).ensureAlpha().raw().toBuffer(), imagen = new Map(await Promise.all(texturas.map(async t => [t, await lee(t)])));
  const dueño = new Uint8Array(LADO * LADO), uv = []; let ojo = 0;
  for (const k of suyos) { const mio = texturas.indexOf(k.getBaseColorTexture()) + 1; for (const [p] of grupos.get(k)) { const U = p.getAttribute('TEXCOORD_0'), I = p.getIndices().getArray();
    for (let t = 0; t < I.length; t += 3) { const [A, B, C] = [0, 1, 2].map(i => { U.getElement(I[t + i], uv); return [uv[0] * LADO - .5, uv[1] * LADO - .5]; }), s = (B[0] - A[0]) * (C[1] - A[1]) - (B[1] - A[1]) * (C[0] - A[0]);
      const x0 = Math.max(0, Math.floor(Math.min(A[0], B[0], C[0]))), x1 = Math.min(LADO - 1, Math.ceil(Math.max(A[0], B[0], C[0]))), y0 = Math.max(0, Math.floor(Math.min(A[1], B[1], C[1]))), y1 = Math.min(LADO - 1, Math.ceil(Math.max(A[1], B[1], C[1])));
      for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) { const e = (P, Q) => ((Q[0] - P[0]) * (y - P[1]) - (Q[1] - P[1]) * (x - P[0])) * Math.sign(s) / (Math.hypot(Q[0] - P[0], Q[1] - P[1]) || 1); if (s && Math.min(e(A, B), e(B, C), e(C, A)) < -.75) continue; const i = y * LADO + x; if (dueño[i] && dueño[i] !== mio) ojo++; else dueño[i] = mio; } } } }
  let borde = dueño; for (let v = 0; v < 6; v++) { const n = borde.slice(); for (let y = 1; y < LADO - 1; y++) for (let x = 1; x < LADO - 1; x++) { const i = y * LADO + x; if (!borde[i]) n[i] = borde[i - 1] || borde[i + 1] || borde[i - LADO] || borde[i + LADO]; } borde = n; }      // margen para que no se cuele el color de al lado
  const junta = Buffer.from(imagen.get(texturas.find(t => !t.getName().startsWith(nombre)) ?? texturas[0])); borde.forEach((d, i) => { if (d) imagen.get(texturas[d - 1]).copy(junta, i * 4, i * 4, i * 4 + 4); }); pisados += ojo;
  const una = doc.createTexture(`${traje}_color`).setMimeType('image/png').setImage(await sharp(junta, { raw: { width: LADO, height: LADO, channels: 4 } }).removeAlpha().png().toBuffer()); for (const k of suyos) k.setBaseColorTexture(una);
}

const armazon = raiz.listNodes().find(n => n.listChildren().includes(piel.listJoints()[0])), materiales = {}, aligera = (l, [ratio, error]) => { if (!l.length) return []; const q = l.length > 1 ? joinPrimitives(l) : l[0]; weldPrimitive(q); simplifyPrimitive(q, { simplifier: MeshoptSimplifier, ratio, error }); return [q]; };
for (const [k, partes] of grupos) {
  const [traje, tipo, sitio] = k.getName().split('_'), clave = tipo === 'neon' ? ['neon', traje, sitio].filter(Boolean).join('_') : k.getName(), r = DEJA[tipo] ?? [.4, .002];
  const l = [...aligera(partes.filter(x => !x[1]).map(x => x[0]), r), ...aligera(partes.filter(x => x[1]).map(x => x[0]), FINO[tipo] ?? [Math.min(1, r[0]), .0004])], p = l.length > 1 ? joinPrimitives(l) : l[0]; despues += p.getIndices().getCount() / 3;
  if (!p.getAttribute('_FALDA').getArray().some(x => x > .5)) p.setAttribute('_FALDA', null);
  materiales[clave] = { traje, material: tipo, ...repintado.has(k) && { repintado: true } }; if (!k.getBaseColorTexture() && tipo !== 'neon') materiales[clave].color = '#' + k.getBaseColorFactor().slice(0, 3).map(x => Math.round(255 * (x <= .0031308 ? x * 12.92 : 1.055 * x ** (1 / 2.4) - .055)).toString(16).padStart(2, '0')).join('');
  k.setName(clave).setOcclusionTexture(null).setMetallicRoughnessTexture(null); armazon.addChild(doc.createNode(clave).setMesh(doc.createMesh(clave).addPrimitive(p)).setSkin(piel)); console.log(`  ${clave}: ${p.getIndices().getCount() / 3} triángulos`);
}
await doc.transform(prune({ keepLeaves: true, keepAttributes: true }), dedup({ propertyTypes: [PropertyType.ACCESSOR, PropertyType.TEXTURE] }), quantize({ pattern: /^(NORMAL|TEXCOORD_0|WEIGHTS_0)$/, quantizeNormal: 10, quantizeTexcoord: 14 }), textureCompress({ encoder: sharp, targetFormat: 'webp', resize: [LADO, LADO], quality: 84 }));
doc.createExtension(EXTMeshoptCompression).setRequired(true); await io.write(a, doc);
writeFileSync(a.replace(/glb$/, 'json'), JSON.stringify({ nombre: ficha.nombre, arma: ficha.arma, ...ficha.estilo && { estilo: ficha.estilo }, luz: ficha.colores?.luz ?? null, alto: +alto.toFixed(3), huesos: piel.listJoints().length, clips: raiz.listAnimations().length, materiales }, null, 1) + '\n');
console.log(`${nombre}: ${antes} -> ${despues} triángulos, ${(statSync(de).size / 1e6).toFixed(1)} -> ${(statSync(a).size / 1e6).toFixed(1)} MB, ${raiz.listTextures().length} texturas, ${pisados} puntos disputados entre tonos`);
