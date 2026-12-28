import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import { test } from 'node:test';
import { AnimationMixer, Group, Quaternion, Vector3 } from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { clone } from 'three/addons/utils/SkeletonUtils.js';
import { Cuerpo, Movimientos } from '../src/combate/cuerpo.ts';
import { MARCIALES, marciales } from '../src/combate/marcial.ts';
import { ATAQUES, Partida } from '../src/combate/reglas.ts';

test('actualizar por ramas conserva los huesos y la estela en todos los clips', async t => {
  const bytes = await readFile(new URL('../../salida/personajes/guerrero.glb', import.meta.url));
  const { scene, animations } = await new GLTFLoader().parseAsync(Uint8Array.from(bytes).buffer, '');
  const m = new Movimientos(clone(scene), [...animations, ...marciales(scene, animations)]);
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

test('los golpes de puño y pie son posturas válidas: ni pies hundidos, ni tirones, y terminan donde dicen las reglas', async () => {
  const bytes = await readFile(new URL('../../salida/personajes/guerrero.glb', import.meta.url));
  const { scene, animations } = await new GLTFLoader().parseAsync(Uint8Array.from(bytes).buffer, '');
  const clips = marciales(scene, animations), mez = new AnimationMixer(scene), v = new Vector3();
  assert.deepEqual(new Set(clips.map(c => c.name)), MARCIALES);
  for (const a of Object.values(ATAQUES)) if (MARCIALES.has(a.clip)) assert.ok(Math.abs(clips.find(c => c.name === a.clip)!.duration - a.fin) < 1e-6, a.clip);
  for (const c of clips) {
    mez.stopAllAction(); mez.clipAction(c).reset().play(); const antes = new Map<string, Quaternion>();
    for (let f = 0; f / 60 < c.duration - 1e-4; f++) {
      mez.setTime(f / 60); scene.updateMatrixWorld(true);
      for (const n of ['ball_l', 'ball_r', 'foot_l', 'foot_r']) assert.ok(scene.getObjectByName(n)!.getWorldPosition(v).y > -.02, `${c.name} hunde ${n} en ${(f / 60).toFixed(2)}`);
      for (const n of ['thigh_l', 'thigh_r', 'calf_l', 'calf_r', 'foot_l', 'foot_r', 'upperarm_l', 'upperarm_r', 'lowerarm_l', 'lowerarm_r', 'spine_02', 'head']) { const q = scene.getObjectByName(n)!.quaternion.clone(); assert.ok([q.x, q.y, q.z, q.w].every(Number.isFinite)); const p = antes.get(n); if (p) assert.ok(p.angleTo(q) < 1.05, `${c.name}: ${n} salta ${(p.angleTo(q) * 57.3).toFixed(0)}° en ${(f / 60).toFixed(2)}`); antes.set(n, q); }
    }
  }
});
