import assert from 'node:assert/strict';
import { test } from 'node:test';
import { Bone, InstancedBufferAttribute, Matrix4, Skeleton } from 'three';
import { RaizDeFigura } from '../src/combate/pose.ts';
import { actualizaInstancias } from '../src/combate/instancias.ts';

test('cámara, sombra y reflejo usan la misma pose hasta actualizar las matrices', () => {
  const raiz = new RaizDeFigura(), hombro = new Bone(), mano = new Bone();
  raiz.add(hombro);
  hombro.add(mano);
  const original = new Skeleton([hombro, mano]);
  const piel = raiz.comparte(original);
  assert.equal(raiz.comparte(original.clone()), piel);
  const distinta = new Skeleton([hombro, mano], [new Matrix4(), new Matrix4().makeTranslation(0, 1, 0)]);
  assert.notEqual(raiz.comparte(distinta), piel);
  piel.computeBoneTexture();
  const textura = piel.boneTexture!;
  const inicio = textura.version;
  for (let i = 0; i < 10; i++) {
    raiz.position.x = i;
    mano.rotation.x = i / 10;
    if (i % 2) raiz.updateMatrixWorld();
    else raiz.updateWorldMatrix(true, true);
    original.update();
    for (let pase = 0; pase < 3; pase++) {
      piel.update();
      assert.equal(textura.version, inicio + i + 1);
      assert.deepEqual(piel.boneMatrices.slice(0, 32), original.boneMatrices);
    }
  }
  piel.dispose();
});

test('sube las instancias modificadas incluso al cruzar el final del búfer', () => {
  for (const ancho of [1, 3, 4, 16]) {
    const datos = new InstancedBufferAttribute(new Float32Array(8 * ancho), ancho);
    actualizaInstancias(datos, 0);
    assert.equal(datos.version, 0);
    actualizaInstancias(datos, 3, 6);
    assert.equal(datos.version, 1);
    assert.deepEqual(datos.updateRanges, [
      { start: 6 * ancho, count: 2 * ancho },
      { start: 0, count: ancho }
    ]);
    datos.clearUpdateRanges();
    actualizaInstancias(datos, 5);
    assert.deepEqual(datos.updateRanges, [{ start: 0, count: 5 * ancho }]);
    actualizaInstancias(datos, 8, 4);
    assert.deepEqual(datos.updateRanges, []);
  }
});
