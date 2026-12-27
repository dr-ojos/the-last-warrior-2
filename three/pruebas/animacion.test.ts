import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import { test } from 'node:test';
import { Group, Vector3 } from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { clone } from 'three/addons/utils/SkeletonUtils.js';
import { Cuerpo, Movimientos } from '../src/combate/cuerpo.ts';
import { Partida } from '../src/combate/reglas.ts';

test('actualizar por ramas conserva los huesos y la estela en todos los clips', async t => {
  const bytes = await readFile(new URL('../../salida/personajes/guerrero.glb', import.meta.url));
  const { scene, animations } = await new GLTFLoader().parseAsync(Uint8Array.from(bytes).buffer, '');
  const m = new Movimientos(clone(scene), animations);
  const todos = m.nombres.map((_, i) => i);
  assert.ok(m.activos.length < todos.length);
  // La referencia repite el cálculo completo tras cada corrección.
  const completo = Object.assign(Object.create(m), { activos: todos, ramas: todos.map(() => todos) });
  const crea = (mov: Movimientos) => {
    const piel = clone(scene), raiz = new Group().add(piel);
    const huesos = m.nombres.map(n => piel.getObjectByName(n)!);
    const azar = t.mock.method(Math, 'random', () => .5); // fase inicial de respiración
    const cuerpo = new Cuerpo(mov, raiz, piel);
    azar.mock.restore();
    return { cuerpo, huesos };
  };
  const a = crea(m), b = crea(completo);
  const l = new Partida(37).yo, mira = new Vector3(1, 1.4, 2);
  for (const [nombre, clip] of m.clips) {
    l.clip = nombre;
    l.serie++;
    l.estado = nombre.endsWith('_Loop') ? 'libre' : 'ataque';
    l.v = l.estado === 'libre' ? 5 : 0;
    for (let i = 0; i < clip.n; i += 4) {
      l.t = l.tClip = i / 60;
      l.rumbo = l.t;
      a.cuerpo.paso(l, 1 / 60, 1, mira);
      b.cuerpo.paso(l, 1 / 60, 1, mira);
      assert.ok(a.cuerpo.marco.equals(b.cuerpo.marco), nombre);
      for (const h of todos) {
        const x = a.huesos[h], y = b.huesos[h];
        assert.ok(x.quaternion.equals(y.quaternion) && x.position.equals(y.position), `${nombre} ${i} ${x.name}`);
      }
    }
  }
});
