// Los movimientos de cada personaje sin navegador, para las pruebas y para medirlos. Kira y la Capitana traen su propio cuerpo; los estilos se miden con el de ella.
import { readFile } from 'node:fs/promises';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { clone } from 'three/addons/utils/SkeletonUtils.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { deCapitana } from '../src/combate/capitana-golpes.ts';
import { Movimientos } from '../src/combate/cuerpo.ts';
import { marciales } from '../src/combate/marcial.ts';
import { reposos } from '../src/combate/reposos.ts';
import { deVerdugo } from '../src/combate/verdugo-golpes.ts';
import { deErrante } from '../src/combate/errante-golpes.ts';
import { deKira } from '../src/combate/kira-golpes.ts';
import { deRai } from '../src/combate/rai-golpes.ts';
import { deRen } from '../src/combate/ren-golpes.ts';
import { deXiake } from '../src/combate/xiake-golpes.ts';
import { esEstilo } from '../src/combate/estilos.ts';
import { deEstilo } from '../src/combate/estilos/posturas.ts';
const abre = async n => { const { scene, animations } = await new GLTFLoader().parseAsync(Uint8Array.from(await readFile(new URL(`../../salida/personajes/${n}.glb`, import.meta.url))).buffer, ''); return { scene, clips: [...animations, ...marciales(scene, animations)], animations }; };
/** Un personaje del creador, desde su copia para el juego: Node no abre imágenes, así que se leen el cuerpo y las animaciones sin las texturas. */
export async function delCreador(n) {
  const b = await readFile(new URL(`../../salida/web/${n}.glb`, import.meta.url)), largo = b.readUInt32LE(12), j = JSON.parse(b.subarray(20, 20 + largo).toString()); for (const k of ['images', 'textures', 'samplers']) delete j[k]; j.materials = j.materials.map(({ name }) => ({ name })); j.extensionsRequired = j.extensionsRequired?.filter(x => !/texture/.test(x)); j.extensionsUsed = j.extensionsUsed?.filter(x => !/texture/.test(x));
  const t = Buffer.from(JSON.stringify(j)), texto = Buffer.concat([t, Buffer.alloc((4 - t.length % 4) % 4, 32)]), cabeza = Buffer.alloc(20); b.copy(cabeza, 0, 0, 20); cabeza.writeUInt32LE(20 + texto.length + b.length - 20 - largo, 8); cabeza.writeUInt32LE(texto.length, 12);
  const { scene, animations } = await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(Uint8Array.from(Buffer.concat([cabeza, texto, b.subarray(20 + largo)])).buffer, ''); return { scene, clips: [...animations, ...marciales(scene, animations)], animations };
}
const SUYO = { rai: deRai, xiake: deXiake, errante: deErrante, ren: deRen, kira: deKira, capitana: deCapitana };
export async function heroes() {
  const g = await abre('guerrero'), k = await abre('duelista'), l = await delCreador('capitana'), v = await abre('coloso'), comunes = [...g.clips, ...reposos(g.scene, g.animations)], hechos = {};
  /** `tipo` → sus animaciones y el cuerpo que las lleva */
  return tipo => { if (tipo === 'verdugo') return hechos.verdugo ??= (() => { const { clips, asta } = deVerdugo(v.scene, v.clips); return { escena: v.scene, m: new Movimientos(clone(v.scene), clips), asta }; })(); const q = SUYO[tipo] || esEstilo(tipo) ? tipo : 'otros'; if (esEstilo(tipo)) return hechos[q] ??= (() => { const { clips, asta } = deEstilo(tipo, l.scene, l.clips); return { escena: l.scene, m: new Movimientos(clone(l.scene), clips), asta }; })(); return hechos[q] ??= (() => { const { scene } = q === 'kira' ? k : q === 'capitana' ? l : g, clips = q === 'kira' ? k.clips : q === 'capitana' ? l.clips : comunes; return { escena: scene, m: new Movimientos(clone(scene), SUYO[q] ? SUYO[q](scene, clips).clips : clips) }; })(); };
}
