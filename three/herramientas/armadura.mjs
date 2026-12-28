// Copia ligera de una armadura para el combate: npm run armadura -- ronin   ->   ../salida/web/ronin.glb   (también shinobi, el traje de los rivales, y kitsune, el jefe final)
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
  kitsune: { pintura: [.8, .0008], porcelana: [.45, .0008], traje: [.30, .003], pelo: [.40, .002], carmin: [.32, .002], cuerda: [.35, .002], tela: [.50, .0010] } }[nombre] ?? {};
await Promise.all([MeshoptEncoder.ready, MeshoptSimplifier.ready]);
const io = new NodeIO().registerExtensions([EXTMeshoptCompression, EXTTextureWebP]).registerDependencies({ 'meshopt.encoder': MeshoptEncoder });
const doc = await io.read(de), raiz = doc.getRoot(), piel = raiz.listSkins()[0], grupos = new Map();
let antes = 0, despues = 0;
/** las piezas que cuelgan de la cintura: el combate las mueve como tela, así que cada vértice lleva una marca */
const CUELGA = /^(faldon|kusazuri)/, marca = (p, si) => p.setAttribute('_FALDA', doc.createAccessor().setType('SCALAR').setArray(new Float32Array(p.getAttribute('POSITION').getCount()).fill(si ? 1 : 0)).setBuffer(raiz.listBuffers()[0]));
for (const n of raiz.listNodes()) {
  const m = n.getMesh(); if (!m) continue;
  if (n.getName() !== 'katana_mano') for (const p of m.listPrimitives()) { marca(p, CUELGA.test(n.getName())); const k = p.getMaterial(); grupos.set(k, [...(grupos.get(k) ?? []), p]); antes += p.getIndices().getCount() / 3; }
  n.setMesh(null).setSkin(null); if (n.getName() !== piel.getSkeleton()?.getName()) n.dispose();
}
const armazon = raiz.listNodes().find(n => n.listChildren().includes(piel.listJoints()[0]));
for (const [material, partes] of grupos) {
  material.setName(material.getName().replace(/\.\d+$/, ''));      // Blender numera los nombres repetidos
  const p = partes.length > 1 ? joinPrimitives(partes) : partes[0], [ratio, error] = LIGERO[material.getName()] ?? DEJA[material.getName()] ?? NORMAL;
  weldPrimitive(p); simplifyPrimitive(p, { simplifier: MeshoptSimplifier, ratio, error }); despues += p.getIndices().getCount() / 3;
  if (!p.getAttribute('_FALDA').getArray().some(x => x > .5)) p.setAttribute('_FALDA', null);
  // el combate la dibuja con luz de corte neto: le bastan el color y el relieve
  material.setOcclusionTexture(null).setMetallicRoughnessTexture(null);
  armazon.addChild(doc.createNode(material.getName()).setMesh(doc.createMesh(material.getName()).addPrimitive(p)).setSkin(piel));
  console.log(`  ${material.getName()}: ${p.getIndices().getCount() / 3} triángulos`);
}
await doc.transform(prune({ keepLeaves: true, keepAttributes: true }), dedup({ propertyTypes: [PropertyType.ACCESSOR, PropertyType.TEXTURE] }) /* sin unir materiales: su nombre dice cómo se pinta cada pieza */, quantize({ pattern: /^(NORMAL|TEXCOORD_0|WEIGHTS_0)$/, quantizeNormal: 10, quantizeTexcoord: 14 }), textureCompress({ encoder: sharp, targetFormat: 'webp', resize: [2048, 2048], quality: 84 }));
doc.createExtension(EXTMeshoptCompression).setRequired(true);
await mkdir(resolve(salida, 'web'), { recursive: true }); await io.write(a, doc);
console.log(`${nombre}: ${antes} -> ${despues} triángulos, ${(statSync(de).size / 1e6).toFixed(1)} -> ${(statSync(a).size / 1e6).toFixed(1)} MB`);
