import assert from 'node:assert/strict';
import { test } from 'node:test';
import { Vector4 } from 'three';
import { preparaOndas } from '../src/combate/ondas.ts';

test('el pavimento usa solo ondas vivas y respeta el orden y el tiempo de WebGL', () => {
  const ondas = [
    new Vector4(2, 3, 99, 1.5),
    new Vector4(4, 5, 99.91, 1.3),
    new Vector4(6, 7, 100, 0),
    new Vector4(8, 9, 100, .48)
  ];
  const frentes = ondas.map(() => new Vector4());
  const copia = ondas.map(o => o.clone());
  assert.equal(preparaOndas(ondas, 100, frentes), 2);
  assert.deepEqual(frentes[0].toArray(), [4, 5, 100 - Math.fround(99.91), 1.3]);
  assert.deepEqual(frentes[1].toArray(), [8, 9, 0, .48]);
  assert.equal(preparaOndas(ondas, 101, frentes), 0);
  assert.deepEqual(ondas, copia);
});

test('ocho salpicaduras simultáneas se conservan hasta caducar o reiniciar', () => {
  const ondas = Array.from({ length: 8 }, (_, i) => new Vector4(i, -i, 3, 1));
  const frentes = ondas.map(() => new Vector4());
  assert.equal(preparaOndas(ondas, 3.75, frentes), 8);
  assert.deepEqual(frentes.map(o => o.x), ondas.map(o => o.x));
  for (const o of ondas) o.w = 0;
  assert.equal(preparaOndas(ondas, 3.75, frentes), 0);
});
