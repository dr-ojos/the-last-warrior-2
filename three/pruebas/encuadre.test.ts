import assert from 'node:assert/strict';
import { test } from 'node:test';
import { Bone, Box3, BufferGeometry, DetachedBindMode, Float32BufferAttribute,
  Frustum, Matrix4, SkinnedMesh, Uint16BufferAttribute, Vector3 } from 'three';
import { cajaDePose, encuadraTraje, mideTraje } from '../src/combate/encuadre.ts';
import { EsqueletoDePose, RaizDeFigura } from '../src/combate/pose.ts';

function figura() {
  const raiz = new RaizDeFigura(), a = new Bone(), b = new Bone();
  const piel = raiz.comparte(new EsqueletoDePose([a, b]));
  const g = new BufferGeometry()
    .setAttribute('position', new Float32BufferAttribute([0, 0, 0, .3, .2, 0, 0, .5, .2], 3))
    .setAttribute('skinIndex', new Uint16BufferAttribute([0,0,0,0, 0,1,0,0, 1,0,0,0], 4))
    .setAttribute('skinWeight', new Float32BufferAttribute([1,0,0,0, .25,.75,0,0, 1,0,0,0], 4));
  const traje = new SkinnedMesh(g);
  traje.bind(piel, new Matrix4().makeTranslation(.1, 0, .1));
  raiz.add(a, b, traje);
  return { raiz, a, b, piel, traje };
}

test('la caja animada contiene los vértices con mezclas de pesos y escalas distintas', () => {
  const { raiz, a, b, piel, traje } = figura(), patron = mideTraje(raiz)!;
  const caja = new Box3(), punto = new Vector3();
  raiz.scale.set(1.3, .7, 2);
  for (let i = 0; i < 80; i++) {
    raiz.rotation.y = i * .14;
    a.rotation.z = -i * .1;
    b.position.set(Math.sin(i), Math.cos(i), -3);
    b.rotation.set(i * .1, 0, i * .3);
    raiz.updateMatrixWorld();
    piel.update();
    cajaDePose(patron.zonas, piel.boneMatrices!, caja).expandByScalar(1e-5);
    for (let j = 0; j < 3; j++) {
      traje.getVertexPosition(j, punto).applyMatrix4(traje.matrixWorld);
      assert.ok(caja.containsPoint(punto));
    }
  }
});

test('la cámara y el sol prueban la misma postura por separado y conservan el filo de tinta', () => {
  const { raiz, traje, piel } = figura();
  encuadraTraje(raiz, piel, mideTraje(raiz));
  const vista = new Frustum().setFromProjectionMatrix(new Matrix4());
  const sol = new Frustum().setFromProjectionMatrix(new Matrix4().makeTranslation(-5, 0, 0));
  raiz.position.x = 5;
  raiz.updateMatrixWorld();
  assert.equal(traje.intersectsFrustum(vista), false);
  assert.equal(traje.intersectsFrustum(sol), true);
  assert.equal(piel.revision, 1);
  raiz.position.x = .92; // El borde del traje queda en x=1.02 antes de añadir la tinta.
  raiz.updateMatrixWorld();
  assert.equal(traje.intersectsFrustum(vista), true);
  assert.equal(traje.intersectsFrustum(sol), false);
  assert.equal(piel.revision, 2);
});

test('el descarte se desactiva si el traje no admite una cota segura', () => {
  const { traje } = figura();
  traje.geometry.attributes.skinWeight.setXY(0, 1.1, -.1);
  assert.equal(mideTraje(traje), undefined);
  traje.geometry.attributes.skinWeight.setXY(0, 1, 0);
  traje.bindMode = DetachedBindMode;
  assert.equal(mideTraje(traje), undefined);
});
