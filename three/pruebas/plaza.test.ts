import assert from 'node:assert/strict';
import { test } from 'node:test';
import { Partida, RADIO } from '../src/combate/reglas.ts';

test('se puede correr más allá del antiguo borde hasta los 16 metros', () => {
  const p = new Partida(22);
  for (let i = 0; i < 480; i++) {
    p.paso(1/120, { mx: 0, mz: 1, correr: true, guardia: false });
    assert.ok(Math.hypot(p.yo.x, p.yo.z) <= RADIO + 1e-6);
  }
  assert.ok(Math.abs(p.yo.z - 16) < .01);
});

test('el primer rival mantiene su distancia de entrada pese a la ampliación', () => {
  const p = new Partida(22);
  for (let i = 0; i < 240 && !p.oleada; i++) {
    p.paso(1/120, { mx: 0, mz: 0, correr: false, guardia: false });
  }
  assert.equal(p.oleada, 1);
  const r = p.rivales[0];
  assert.ok(Math.abs(Math.hypot(r.x, r.z) - 10.9) < .01);
});
