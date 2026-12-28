import assert from 'node:assert/strict';
import { test } from 'node:test';
import { DT, RelojDeCombate } from '../src/combate/reloj.ts';

test('los sellos de tiempo con décimas de milisegundo conservan la cadencia a 60 y 120 Hz', () => {
  for (const hz of [60, 120]) {
    const reloj = new RelojDeCombate();
    let anterior = 0;
    for (let i = 1; i <= hz * 90; i++) {
      const ahora = Math.round(10000 * i / hz) / 10000;
      assert.equal(reloj.pasos(ahora - anterior), 120 / hz);
      anterior = ahora;
    }
  }
});

test('los retrasos y las frecuencias variables conservan el tiempo con desfase máximo de medio paso', () => {
  const reloj = new RelojDeCombate();
  let pasos = 0, tiempo = 0;
  const intervalos = [1/144, 1/60, .0334, .05, .0141, 0, .007, 1/90];
  for (let i = 0; i < 5000; i++) {
    const dt = intervalos[i % intervalos.length], n = reloj.pasos(dt);
    assert.ok(n >= 0 && n <= 6);
    if (dt === 0) assert.equal(n, 0);
    tiempo += dt;
    pasos += n;
    assert.ok(Math.abs(pasos * DT - tiempo) <= DT / 2 + 1e-9);
  }
  reloj.reinicia();
  assert.equal(reloj.pasos(.49 * DT), 0);
  assert.equal(reloj.pasos(.02 * DT), 1);
});
