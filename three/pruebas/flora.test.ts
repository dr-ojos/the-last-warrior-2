import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { NodeIO } from '@gltf-transform/core';
import { EXTMeshoptCompression } from '@gltf-transform/extensions';
import { MeshoptDecoder } from 'meshoptimizer';

const atlas = readFileSync(new URL('../../recursos/vegetacion/flora.png', import.meta.url));
for (const nombre of ['ciudad', 'ocaso']) {
  test(nombre + ' conserva el atlas, el recorte y las UV al comprimir la vegetación', async () => {
    await MeshoptDecoder.ready;
    const io = new NodeIO().registerExtensions([EXTMeshoptCompression])
      .registerDependencies({ 'meshopt.decoder': MeshoptDecoder });
    const modelo = await io.readBinary(readFileSync(new URL('../../salida/web/'+nombre+'.glb',import.meta.url)));
    const raiz = modelo.getRoot();
    const flora = raiz.listMaterials().find(m => m.getName()==='Flora');
    assert.ok(flora?.getDoubleSided());
    assert.equal(flora.getAlphaMode(), 'MASK');
    assert.ok(Math.abs(flora.getAlphaCutoff()-.36)<.001);
    const imagen = flora.getBaseColorTexture()?.getImage();
    assert.ok(imagen && atlas.equals(imagen));
    const plantas = raiz.listMeshes().filter(m => m.listPrimitives().some(p => p.getMaterial()===flora));
    assert.ok(plantas.some(m => m.getName().startsWith('follaje_arce')));
    for (const m of plantas) {
      for (const p of m.listPrimitives()) {
        const uv = p.getAttribute('TEXCOORD_0');
        assert.ok(uv && p.getAttribute('COLOR_0'), m.getName());
        if (nombre==='ocaso' && /^(hierbas|hiedra)/.test(m.getName())) {
          // Sólo la hiedra lleva la celda 9. No repetirla en las mallas del graderío.
          const datos = uv.getArray()!;
          const celdas = new Set<number>();
          for (let i=0;i<datos.length;i+=2) {
            celdas.add(Math.floor(datos[i]*4)+4*Math.floor(datos[i+1]*4));
          }
          assert.equal(celdas.has(9),m.getName().startsWith('hiedra'));
        }
      }
    }
  });
}
