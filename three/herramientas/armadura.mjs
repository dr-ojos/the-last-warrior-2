// Copia ligera de una armadura para el combate: npm run armadura -- ronin   ->   ../salida/web/ronin.glb   (también shinobi, el traje de los rivales, los jefes kitsune y kurogane, rai, el caballero, que conserva su espada y su escudo, y xiake, errante, ren y kira, que conservan la cara pintada)
// Una malla por material, menos triángulos y texturas de 2048. Sin la katana de la mano, que el combate pone aparte.
import { statSync } from 'node:fs';
import { mkdir } from 'node:fs/promises';
import { resolve } from 'node:path';
import { NodeIO, PropertyType } from '@gltf-transform/core';
import { EXTMeshoptCompression, EXTTextureWebP } from '@gltf-transform/extensions';
import { dedup, joinPrimitives, prune, quantize, simplifyPrimitive, textureCompress, weldPrimitive } from '@gltf-transform/functions';
import { MeshoptEncoder, MeshoptSimplifier } from 'meshoptimizer';
import sharp from 'sharp';

const nombre = process.argv[2] ?? 'ronin', salida = resolve(import.meta.dirname, '../../salida'), de = resolve(salida, `armaduras/${nombre}.glb`), a = resolve(salida, `web/${nombre}.glb`);
/** parte de los triángulos que se conserva y error máximo, respecto al tamaño de la malla; las luces son finas y se tocan poco */
const DEJA = { neon: [.6, .0006], traje: [.5, .002], tela: [.45, .002], mimbre: [.5, .002] }, NORMAL = [.4, .002];
/** el traje de los rivales sale varias veces a la vez: más ligero */
const LIGERO = { shinobi: { placa: [.24, .003], cuerda: [.22, .004], tela: [.28, .003], traje: [.30, .003], mecanismo: [.22, .004], cuero: [.50, .002], piel: [.60, .002], cinta: [.70, .002] },
  // el jefe sale solo: puede llevar más detalle, sobre todo en la máscara y en sus trazos
  kitsune: { pintura: [.8, .0008], porcelana: [.45, .0008], traje: [.30, .003], pelo: [.40, .002], carmin: [.32, .002], cuerda: [.35, .002], tela: [.50, .0010] },
  // el labrado de rai es de hilo fino: se aligera más la plancha que el oro
  rai: { placa: [.20, .0008], porcelana: [.105, .0045], mecanismo: [.18, .0020], pintura: [.16, .0010], pelo: [.24, .003], carmin: [.22, .0022], cinta: [.24, .003], cuero: [.25, .002], traje: [.25, .002], tela: [.30, .0008], mimbre: [.24, .003] },
  // la cara de xiake es una pintura sobre su relieve: casi no se toca
  xiake: { rostro: [.95, .0002], piel: [.60, .0010], pelo: [.38, .0016], porcelana: [.34, .0009], traje: [.24, .0022], cinta: [.45, .0014], cuero: [.6, .001] },
  errante: { rostro: [.95, .0002], piel: [.60, .0010], pelo: [.36, .0016], porcelana: [.34, .0009], traje: [.24, .0022], tela: [.40, .0016], carmin: [.55, .0010], cinta: [.42, .0014], cuero: [.36, .0014], placa: [.36, .0012], mimbre: [.34, .0018] },
  ren: { rostro: [.95, .0002], piel: [.55, .0010], pelo: [.36, .0016], porcelana: [.34, .0009], traje: [.24, .0022], tela: [.42, .0014], carmin: [.40, .0016], cinta: [.42, .0012], cuero: [.36, .0014], placa: [.36, .0012], mimbre: [.34, .0018] },
  // el dibujo de la chaqueta va en la textura: el relieve de las telas se puede aligerar bastante
  ren_derkinig: { rostro: [.95, .0002], piel: [.95, .0002], pelo: [.44, .0012], tela: [.30, .0014], mimbre: [.26, .0014], cuero: [.30, .0012], carmin: [.24, .0014], pintura: [.55, .0006], cinta: [.50, .0010], mecanismo: [.50, .0007], neon: [.90, .0004] },
  kira: { rostro: [.95, .0002], piel: [.60, .0010], pelo: [.46, .0012], cinta: [.60, .0012], porcelana: [.60, .0006], traje: [.30, .0018], tela: [.40, .0014], placa: [.46, .0007], cuerda: [.42, .0010], mecanismo: [.40, .0010], mimbre: [.50, .0008], cuero: [.40, .0010], neon: [.90, .0004] },
  kurogane: { placa: [.42, .0012], porcelana: [.38, .0015], mecanismo: [.30, .002], cuero: [.30, .0020], neon: [.42, .0010], traje: [.22, .004], tela: [.26, .004], cuerda: [.40, .002], carmin: [.28, .003] } }[nombre] ?? {};
/** piezas que se ven de cerca y llevan labrado menudo: se simplifican aparte, casi sin error, para no perder remaches ni volutas */
const FINO = { kurogane: { piezas: /^(kabuto|mascara)/, deja: { placa: [.36, .0003], porcelana: [.30, .0004], cuero: [.18, .0016], mecanismo: [.30, .0005], carmin: [.30, .0005], neon: [.40, .0006] } } }[nombre];
await Promise.all([MeshoptEncoder.ready, MeshoptSimplifier.ready]);
const io = new NodeIO().registerExtensions([EXTMeshoptCompression, EXTTextureWebP]).registerDependencies({ 'meshopt.encoder': MeshoptEncoder });
const finas = new Set(), doc = await io.read(de), raiz = doc.getRoot(), piel = raiz.listSkins()[0], grupos = new Map();
let antes = 0, despues = 0;
/** las piezas que cuelgan de la cintura: el combate las mueve como tela, así que cada vértice lleva una marca */
const CUELGA = nombre === 'rai' ? /^faldon_tela/ /* su malla va bajo las placas: suelta, se salía por encima */ : /^(faldon|kusazuri)/, marca = (p, si) => p.setAttribute('_FALDA', doc.createAccessor().setType('SCALAR').setArray(new Float32Array(p.getAttribute('POSITION').getCount()).fill(si ? 1 : 0)).setBuffer(raiz.listBuffers()[0]));
/** Coletas y puntas de bufanda: cada una es una cadena (colas.ts). Sus vértices llevan el número de la suya; los demás, 0. */
const COLAS = raiz.listNodes().map(n => n.getName()).filter(n => /^cola_/.test(n)).map(n => n.replace(/\.\d+$/, '')).filter((n, i, l) => l.indexOf(n) === i).sort();
const cola = (p, n) => COLAS.length && p.setAttribute('_COLA', doc.createAccessor().setType('SCALAR').setArray(new Float32Array(p.getAttribute('POSITION').getCount()).fill(1 + COLAS.findIndex(c => n.startsWith(c)))).setBuffer(raiz.listBuffers()[0]));
const escudo = [];
for (const n of raiz.listNodes()) {
  const m = n.getMesh(); if (!m) continue;
  if (nombre === 'rai' && n.getName() === 'escudo') { escudo.push(...m.listPrimitives()); antes += escudo.reduce((s, p) => s + p.getIndices().getCount() / 3, 0); } else
  if (n.getName() !== 'katana_mano') for (const p of m.listPrimitives()) { marca(p, CUELGA.test(n.getName())); cola(p, n.getName()); if (FINO?.piezas.test(n.getName())) finas.add(p); const k = p.getMaterial(); grupos.set(k, [...(grupos.get(k) ?? []), p]); antes += p.getIndices().getCount() / 3; }
  n.setMesh(null).setSkin(null); if (n.getName() !== piel.getSkeleton()?.getName()) n.dispose();
}
/** El escudo de rai sale suelto y sin piel: el combate lo gira sobre el antebrazo para que se quede derecho (escudo.ts). Las correas siguen al brazo. */
const SUELTO = nombre === 'rai' && 'escudo', sueltas = new Map();
const hueso = n => { const k = piel.listJoints().findIndex(j => j.getName() === n), m = piel.getInverseBindMatrices().getElement(k, []); return [0, 1, 2].map(i => -(m[i * 4] * m[12] + m[i * 4 + 1] * m[13] + m[i * 4 + 2] * m[14])); }, A = hueso('lowerarm_l'), B = hueso('hand_l');
/** Acerca al hueso `a`-`b` los puntos de una pieza. `cuanto(radio, t, punto)` da el radio nuevo. */
const cine = (p, a, b, cuanto) => { const P = p.getAttribute('POSITION').clone(), e = b.map((x, i) => x - a[i]), l2 = e.reduce((s, x) => s + x * x, 0), v = []; for (let i = 0; i < P.getCount(); i++) { P.getElement(i, v); const t = v.reduce((s, x, j) => s + (x - a[j]) * e[j], 0) / l2, c = a.map((x, j) => x + e[j] * t), r = Math.hypot(...v.map((x, j) => x - c[j])), n = cuanto(r, t, v); if (n !== r && r > 1e-5) P.setElement(i, c.map((x, j) => x + (v[j] - x) * n / r)); } p.setAttribute('POSITION', P); };
// La malla de debajo de rai va más fina en el muslo: al doblar la pierna asomaba por encima de las placas de la cadera
const paso = (x, a, b) => { const k = Math.max(0, Math.min(1, (x - a) / (b - a))); return k * k * (3 - 2 * k); };
if (nombre === 'rai') for (const [m, partes] of grupos) if (/^traje/.test(m.getName())) for (const p of partes) for (const l of ['l', 'r']) { const a = hueso('thigh_' + l), b = hueso('calf_' + l), s = Math.sign(a[0]); cine(p, a, b, (r, t, v) => { const k = paso(t, -.42, -.12) * (1 - paso(t, .62, .84)) * paso(v[0] * s, .01, .06); return k ? Math.max(Math.min(r, .045), r - .034 * k) : r; }); }
if (SUELTO) {
  const e = B.map((x, i) => x - A[i]), l2 = e.reduce((s, x) => s + x * x, 0);
  const lejos = p => { const d = p.map((x, i) => x - A[i]), t = Math.max(0, Math.min(1.2, d.reduce((s, x, i) => s + x * e[i], 0) / l2)); return Math.hypot(...d.map((x, i) => x - e[i] * t)); };
  for (const p of escudo) {
    const k = p.getMaterial(), aparte = (cual, si) => { const q = p.clone(), I = p.getIndices().getArray(), fuera = []; for (let t = 0; t < I.length; t += 3) if (si(I, t)) fuera.push(I[t], I[t + 1], I[t + 2]); if (!fuera.length) return; q.setIndices(doc.createAccessor().setType('SCALAR').setArray(new Uint32Array(fuera)).setBuffer(raiz.listBuffers()[0])); for (const a of ['JOINTS_0', 'WEIGHTS_0', '_FALDA']) q.setAttribute(a, null); const c = `${cual}|${k.getName().replace(/\.\d+$/, '')}`; sueltas.set(c, [...(sueltas.get(c) ?? []), q]); };
    const P = p.getAttribute('POSITION'), n = P.getCount(), J = p.getIndices().getArray(), raiz_ = Int32Array.from({ length: n }, (_, i) => i), busca = i => { while (raiz_[i] !== i) i = raiz_[i] = raiz_[raiz_[i]]; return i; }, sitio = new Map();      // una correa es un trozo entero que rodea el brazo
    for (let i = 0; i < n; i++) { const c = P.getElement(i, []).map(x => Math.round(x * 2e4)).join(); if (sitio.has(c)) raiz_[busca(i)] = busca(sitio.get(c)); else sitio.set(c, i); } for (let t = 0; t < J.length; t += 3) { raiz_[busca(J[t])] = busca(J[t + 1]); raiz_[busca(J[t + 2])] = busca(J[t + 1]); }
    const suma = new Map(); for (let i = 0; i < n; i++) { const c = busca(i), s = suma.get(c) ?? [0, 0]; s[0] += lejos(P.getElement(i, [])) < .125; s[1]++; suma.set(c, s); }
    const correa = (I, t) => { const s = suma.get(busca(I[t])); return k.getName().startsWith('cuero') && s[0] > s[1] * .5; };
    aparte('correas', correa); aparte('escudo', (I, t) => !correa(I, t));
  }
}
/** El labrado de rai son miles de hilos sueltos: aligerar cada uno no basta, así que también se quitan los que miden menos que el error. */
const poda = (p, ratio, error) => { weldPrimitive(p); const P = p.getAttribute('POSITION'), n = P.getCount(), xyz = new Float32Array(n * 3), v = []; for (let i = 0; i < n; i++) xyz.set(P.getElement(i, v), i * 3); const I = Uint32Array.from(p.getIndices().getArray()), [q] = MeshoptSimplifier.simplify(I, xyz, 3, Math.floor(I.length * ratio / 3) * 3, error, ['Prune']); p.setIndices(doc.createAccessor().setType('SCALAR').setArray(q).setBuffer(raiz.listBuffers()[0])); simplifyPrimitive(p, { simplifier: MeshoptSimplifier, ratio: 1, error: 0 }); };
const reduce = nombre === 'rai' ? poda : (p, ratio, error) => { weldPrimitive(p); simplifyPrimitive(p, { simplifier: MeshoptSimplifier, ratio, error }); };
/** La camiseta de ren_derkinig es la propia piel teñida cara a cara, y al abrirse el cuello del abrigo se veía un borde en dientes. Aquí se pinta recto, un poco más arriba. */
if (nombre === 'ren_derkinig') {
  const cuello = (q, f) => { const P = q.getAttribute('POSITION'), T = q.getAttribute('TEXCOORD_0'), I = q.getIndices().getArray(); for (let t = 0; t < I.length; t += 3) { const v = [0, 1, 2].map(k => P.getElement(I[t + k], [])); if (v.some(p => Math.abs(p[0]) < .12 && p[1] > 1.50) && v.every(p => p[1] < 1.68)) f(v, [0, 1, 2].map(k => T.getElement(I[t + k], []))); } };
  const de = n => [...grupos].filter(([m]) => m.getName().replace(/\.\d+$/, '') === n), [mPiel, pieles] = de('piel')[0], textura = mPiel.getBaseColorTexture(), { data, info: { width: W, height: H, channels: C } } = await sharp(textura.getImage()).raw().toBuffer({ resolveWithObject: true });
  const alto = 1.615; let pintados = 0;
  for (const p of pieles) cuello(p, (v, uv) => {
    const [a, b, c] = uv.map(([x, y]) => [x * W, y * H]), area = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1]); if (!area) return;
    const xs = [a[0], b[0], c[0]], ys = [a[1], b[1], c[1]], R = 3;
    for (let y = Math.max(0, Math.floor(Math.min(...ys)) - R); y <= Math.min(H - 1, Math.ceil(Math.max(...ys)) + R); y++) for (let x = Math.max(0, Math.floor(Math.min(...xs)) - R); x <= Math.min(W - 1, Math.ceil(Math.max(...xs)) + R); x++) {
      const px = x + .5, py = y + .5, j = ((px - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (py - a[1])) / area, k = ((b[0] - a[0]) * (py - a[1]) - (px - a[0]) * (b[1] - a[1])) / area, i = 1 - j - k, m = R / Math.sqrt(Math.abs(area)); if (Math.min(i, j, k) < -m) continue;
      if (i * v[0][1] + j * v[1][1] + k * v[2][1] < alto) { const o = (y * W + x) * C; data[o] = 34; data[o + 1] = 34; data[o + 2] = 44; pintados++; }
    }
  });
  textura.setImage(await sharp(data, { raw: { width: W, height: H, channels: C } }).png().toBuffer()).setMimeType('image/png'); console.log(`  cuello: camiseta hasta ${alto.toFixed(3)} m, ${pintados} puntos`);
}
const armazon = raiz.listNodes().find(n => n.listChildren().includes(piel.listJoints()[0]));
for (const [material, partes] of grupos) {
  material.setName(material.getName().replace(/\.\d+$/, ''));      // Blender numera los nombres repetidos
  const une = l => l.length > 1 ? joinPrimitives(l) : l[0], aligera = (l, [ratio, error]) => { if (!l.length) return []; const q = une(l); reduce(q, ratio, error); return [q]; };
  const p = une([...aligera(partes.filter(q => !finas.has(q)), LIGERO[material.getName()] ?? DEJA[material.getName()] ?? NORMAL), ...aligera(partes.filter(q => finas.has(q)), FINO?.deja[material.getName()] ?? NORMAL)]); despues += p.getIndices().getCount() / 3;
  if (!p.getAttribute('_FALDA').getArray().some(x => x > .5)) p.setAttribute('_FALDA', null);
  // el combate la dibuja con luz de corte neto: le bastan el color y el relieve
  material.setOcclusionTexture(null).setMetallicRoughnessTexture(null);
  armazon.addChild(doc.createNode(material.getName()).setMesh(doc.createMesh(material.getName()).addPrimitive(p)).setSkin(piel));
  console.log(`  ${material.getName()}: ${p.getIndices().getCount() / 3} triángulos`);
}
for (const [clave, partes] of sueltas) {
  const q = partes.length > 1 ? joinPrimitives(partes) : partes[0], [ratio, error] = clave.startsWith('correas') ? [.9, .0004] : { placa: [.12, .0015], porcelana: [.16, .0040], pintura: [.10, .0010], mimbre: [.10, .004], cuero: [.40, .003] }[clave.split('|')[1]] ?? [.25, .002]; if (clave.startsWith('correas')) cine(q, A, B, r => r > .058 ? .058 + (r - .058) * .10 : r);      // ceñidas: el escudo gira sobre el brazo y ellas no lo siguen
  reduce(q, ratio, error); despues += q.getIndices().getCount() / 3;
  q.getMaterial().setOcclusionTexture(null).setMetallicRoughnessTexture(null); armazon.addChild(doc.createNode(clave.replace('|', '_')).setMesh(doc.createMesh(clave).addPrimitive(q))); console.log(`  ${clave}: ${q.getIndices().getCount() / 3} triángulos`);
}
await doc.transform(prune({ keepLeaves: true, keepAttributes: true }), dedup({ propertyTypes: [PropertyType.ACCESSOR, PropertyType.TEXTURE] }) /* sin unir materiales: su nombre dice cómo se pinta cada pieza */, quantize({ pattern: /^(NORMAL|TEXCOORD_0|WEIGHTS_0)$/, quantizeNormal: 10, quantizeTexcoord: 14 }), textureCompress({ encoder: sharp, targetFormat: 'webp', resize: [2048, 2048], quality: 84 }));
doc.createExtension(EXTMeshoptCompression).setRequired(true);
await mkdir(resolve(salida, 'web'), { recursive: true }); await io.write(a, doc);
console.log(`${nombre}: ${antes} -> ${despues} triángulos, ${(statSync(de).size / 1e6).toFixed(1)} -> ${(statSync(a).size / 1e6).toFixed(1)} MB`);
