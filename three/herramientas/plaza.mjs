// Comprimir sin desplazar los pivotes de columnas y faroles ni cuantizar la altura de los biseles.
import { NodeIO } from '@gltf-transform/core';
import { EXTMeshoptCompression } from '@gltf-transform/extensions';
import { MeshoptEncoder } from 'meshoptimizer';
import { resolve } from 'node:path';
import { mkdir } from 'node:fs/promises';

await MeshoptEncoder.ready;
const io = new NodeIO().registerExtensions([EXTMeshoptCompression])
  .registerDependencies({ 'meshopt.encoder': MeshoptEncoder });
const salida = resolve(import.meta.dirname, '../../salida');
const modelo = ['senda','ciudad'].includes(process.argv[2]) ? process.argv[2]+'.glb' : 'ocaso.glb';
const plaza = await io.read(resolve(salida, 'entornos', modelo));
plaza.createExtension(EXTMeshoptCompression).setRequired(true);
await mkdir(resolve(salida, 'web'), { recursive: true });
await io.write(resolve(salida, 'web', modelo), plaza);
