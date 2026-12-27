import assert from 'node:assert/strict';
import { test } from 'node:test';
import * as THREE from 'three';
import { agrupaSectores } from '../src/combate/sectores.ts';

test('la cámara puede cruzar el cierre de la plaza sin perder caras ni cortar sombras', () => {
  const g = new THREE.CylinderGeometry(15, 15, 10, 96, 2, true);
  g.clearGroups();
  const original = Array.from(g.index!.array);
  const muro = new THREE.Mesh(g), camara = new THREE.PerspectiveCamera(54, 16 / 9, .1, 100);
  const escena = new THREE.Scene(), pintor = {} as THREE.WebGLRenderer;
  const punto = new THREE.Vector3(), vista = new THREE.Frustum();
  escena.add(muro);
  muro.rotation.y = .37;
  muro.updateMatrixWorld();
  agrupaSectores(muro);
  for (let i = 0; i < 64; i++) {
    const a = i * Math.PI / 32;
    camara.lookAt(Math.cos(a), 0, Math.sin(a));
    camara.updateMatrixWorld();
    vista.setFromProjectionMatrix(new THREE.Matrix4().multiplyMatrices(camara.projectionMatrix, camara.matrixWorldInverse));
    muro.onBeforeRender(pintor, escena, camara, g, muro.material, null!);
    const { start, count } = g.drawRange;
    assert.ok(count > 0 && count < original.length);
    const caras = new Set<string>();
    for (let j = start; j < start + count; j += 3) caras.add(g.index!.array.slice(j, j + 3).join());
    assert.equal(caras.size, count / 3);
    for (let j = 0; j < original.length; j += 3) {
      const cara = original.slice(j, j + 3);
      if (cara.some(k => vista.containsPoint(punto.fromBufferAttribute(g.attributes.position, k).applyMatrix4(muro.matrixWorld)))) {
        assert.ok(caras.has(cara.join()), `vista ${i}, cara ${j / 3}`);
      }
    }
  }
  muro.onBeforeShadow(pintor, muro, camara, camara, g, muro.material, null!);
  assert.deepEqual(g.drawRange, { start: 0, count: original.length });
});
