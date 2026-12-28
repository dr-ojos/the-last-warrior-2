import assert from 'node:assert/strict';
import { test } from 'node:test';
import { BufferGeometry, Float32BufferAttribute, SkinnedMesh, Uint16BufferAttribute } from 'three';
import { alternaSilueta, indicesDeSilueta } from '../src/combate/silueta.ts';

test('la tinta comparte las costuras UV y solo la sombra comparte las aristas duras', () => {
  // El último punto tiene la misma clave de búsqueda que el primero, en otro sitio.
  const g = new BufferGeometry()
    .setAttribute('position', new Float32BufferAttribute([0,0,0, 0,0,0, 0,0,0, 0,0,0, 0,0,0, 37,-1,0], 3))
    .setAttribute('normal', new Float32BufferAttribute([0,0,1, 0,0,1, 0,1,0, 0,0,1, 0,0,1, 0,0,1], 3))
    .setAttribute('uv', new Float32BufferAttribute([0,0, 1,1, 0,0, 0,0, 0,0, 0,0], 2))
    .setAttribute('skinIndex', new Uint16BufferAttribute([0,1,0,0, 0,1,0,0, 0,1,0,0, 0,2,0,0, 0,1,0,0, 0,1,0,0], 4))
    .setAttribute('skinWeight', new Float32BufferAttribute([.5,.5,0,0, .5,.5,0,0, .5,.5,0,0, .5,.5,0,0, .7,.3,0,0, .5,.5,0,0], 4))
    .setIndex([0, 1, 2, 3, 4, 5]);
  const copia = indicesDeSilueta(g), piel = new SkinnedMesh(copia);
  alternaSilueta(piel);
  const indices = () => Array.from(copia.index!.array.slice(copia.drawRange.start, copia.drawRange.start + copia.drawRange.count));
  assert.deepEqual(indices(), [0, 0, 2, 3, 4, 5]);
  piel.onBeforeShadow();
  assert.deepEqual(indices(), [0, 0, 0, 3, 4, 5]);
  piel.onAfterShadow();
  assert.deepEqual(indices(), [0, 0, 2, 3, 4, 5]);
  assert.deepEqual(Array.from(g.index!.array), [0, 1, 2, 3, 4, 5]);
  assert.equal(copia.attributes.position, g.attributes.position);
  g.setDrawRange(0, 3);
  assert.equal(indicesDeSilueta(g), g);
});
