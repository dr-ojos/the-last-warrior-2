import assert from 'node:assert/strict';
import { test } from 'node:test';
import * as THREE from 'three';
import { agrupaSectores, sombraDePiedra } from '../src/combate/sectores.ts';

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

test('la sombra conserva las caras posteriores y las que cambian de lado al ponerse el sol', () => {
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute([
    0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0, 1
  ], 3));
  // Normales +Z, -Z y +X. Solo la primera mira siempre al sol.
  g.setIndex([0, 1, 2, 0, 2, 1, 0, 2, 3]);
  const pared = new THREE.Mesh(g), tela = new THREE.Mesh(g);
  pared.castShadow = tela.castShadow = true;
  tela.material.side = THREE.DoubleSide;
  const sombra = sombraDePiedra([pared, tela], new THREE.Vector3(1, 0, 1), new THREE.Vector3(-1, 0, 1));
  assert.equal(pared.castShadow, false);
  assert.equal(tela.castShadow, true);
  assert.equal(sombra.castShadow, true);
  assert.equal(sombra.layers.isEnabled(0), false);
  assert.equal(sombra.layers.isEnabled(1), true);
  assert.deepEqual(Array.from(sombra.geometry.index!.array), [0, 1, 2, 0, 1, 3]);
  assert.deepEqual(Array.from(sombra.geometry.attributes.position.array),
    [0, 0, 0, 0, 1, 0, 1, 0, 0, 0, 0, 1]);
  assert.equal(g.index!.count, 9);
});

test('las costuras de la piedra comparten posición sin fundir puntos distintos ni perder caras', () => {
  const pieza = (x: number, y: number) => {
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute([x,y,0, 0,1,0, 1,0,0], 3));
    const o = new THREE.Mesh(g.setIndex([0, 1, 2]));
    o.castShadow = true;
    return o;
  };
  // (37,-1,0) y (0,0,0) caen en la misma clave. La posición no coincide.
  const piezas = [pieza(0, 0), pieza(0, 0), pieza(37, -1)];
  const sol = new THREE.Vector3(0, 1, 0);
  const sombra = sombraDePiedra(piezas, sol, sol);
  const g = sombra.geometry;
  assert.equal(g.attributes.position.count, 4);
  assert.equal(g.index!.count, 9);
  for (let i = 0; i < 9; i++) {
    const punto = new THREE.Vector3().fromBufferAttribute(g.attributes.position, g.index!.getX(i));
    const original = piezas[Math.floor(i / 3)].geometry.attributes.position;
    assert.deepEqual(punto, new THREE.Vector3().fromBufferAttribute(original, i % 3));
  }
  assert.equal(sombra.customDepthMaterial!.depthWrite, true);
  assert.equal(sombra.customDepthMaterial!.colorWrite, false);
});
