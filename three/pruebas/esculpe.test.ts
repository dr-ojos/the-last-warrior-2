// El escultor de formas con el que se hacen el dragón y la palma: superficies cerradas, hacia fuera y con normales sanas.
import assert from 'node:assert/strict';
import { test } from 'node:test';
import { bola, cadena, esculpe, funde, resta } from '../src/combate/tecnicas/esculpe.ts';
for (const espejo of [false, true]) test(`esculpe una malla cerrada${espejo ? ' a partir de su mitad' : ''}`, () => {
  const a = bola([espejo ? 0 : .1, 0, 0], [.4, .3, .5]), b = cadena([[.2, .1, .2], [.4, .4, .3], [.5, .6, .1]], [.1, .08, .04]), c = bola([0, .3, .3], [.12, .1, .12]);
  const g = esculpe((x, y, z) => { let d = a(x, y, z); for (const q of b) d = funde(d, q(x, y, z), .05); return resta(d, c(x, y, z), .03); }, [espejo ? 0 : -.5, -.5, -.7], [.7, .8, .7], .05, espejo), p = g.attributes.position, n = g.attributes.normal, i = g.index!;
  const lados = new Map<string, number>(), clave = (v: number) => [p.getX(v), p.getY(v), p.getZ(v)].map(q => Math.round(q * 1e4)).join(); let volumen = 0; assert.ok(i.count > 600);
  for (let t = 0; t < i.count; t += 3) { const v = [0, 1, 2].map(k => i.getX(t + k)), [A, B, C] = v.map(q => [p.getX(q), p.getY(q), p.getZ(q)]); volumen += (A[0] * (B[1] * C[2] - B[2] * C[1]) - A[1] * (B[0] * C[2] - B[2] * C[0]) + A[2] * (B[0] * C[1] - B[1] * C[0])) / 6; for (let k = 0; k < 3; k++) { const x = clave(v[k]), y = clave(v[(k + 1) % 3]); if (x === y) continue; const l = x < y ? x + '|' + y : y + '|' + x; lados.set(l, (lados.get(l) ?? 0) + (x < y ? 1 : -1)); } }
  assert.ok(volumen > .15, `volumen ${volumen}`); assert.equal([...lados.values()].filter(q => q).length, 0, 'aristas sueltas'); for (let v = 0; v < n.count; v++) assert.ok(Math.abs(Math.hypot(n.getX(v), n.getY(v), n.getZ(v)) - 1) < .01);
});
