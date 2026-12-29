import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import { test } from 'node:test';
import { cargaMundo } from '../src/combate/mundo-datos.ts';
import { Dragon, type Viaje } from '../src/combate/dragon.ts';
import { RELATO_CAPITAL } from '../src/combate/capital.ts';
import type { Orden } from '../src/combate/reglas.ts';

const t = await cargaMundo(async n => { const b = await readFile(new URL(`../public/capital/${n}`, import.meta.url)); return b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength) as ArrayBuffer; }), S = t.indice.senda!;
const orden = (mx: number, mz: number): Orden => ({ mx, mz, correr: true, guardia: false }), todas = t.indice.batallas.map(b => b.nombre), sellos = S.sellos.map(s => s.nombre);
const libre = (v: Partial<Viaje> = {}) => new Dragon(3, t, { descanso: 0, vistos: [0], vencidos: todas, sellos, amuletos: S.amuletos.map((_, i) => i), ...v }, RELATO_CAPITAL), REFUERZOS = RELATO_CAPITAL.refuerzos, OLEADAS = RELATO_CAPITAL.oleadas;
/** anda por una lista de puntos; devuelve dónde se queda parado */
function camina(p: Dragon, puntos: number[][], cada = 1) {
  for (let i = 0; i < puntos.length; i += cada) { if (p.viento) return undefined; const [x, z] = puntos[i]; let k = 0; for (; k < 900; k++) { const dx = x - p.yo.x, dz = z - p.yo.z, d = Math.hypot(dx, dz); if (d < 1.6 || p.viento) break; p.aguante = 100; p.paso(1 / 120, orden(dx / d, dz / d)); if (!p.enCalle) return undefined; } if (k === 900) return `punto ${i}: quiere ${x},${z} y está en ${p.yo.x.toFixed(1)},${p.yo.z.toFixed(1)} a ${p.yo.suelo?.toFixed(1)} m`; }
  return undefined;
}
const viento = (n: number) => S.vientos[n];
test('la capital mide más de cinco kilómetros y va de la montaña a la azotea más alta', () => { assert.ok(S.largo > 5000); assert.equal(S.capitulos.length, 7); assert.equal(S.paisaje, 'capital'); assert.ok(S.ruta[0][2] > 200); assert.equal(S.cumbre, 196); });
test('se recorre a pie de la montaña a la puerta y el viento sube a la azotea', () => {
  const p = libre(), v = viento(0); p.planta(p.yo, { x: S.ruta[0][0], z: S.ruta[0][1], y: S.ruta[0][2] }); const inicio = p.tiempo, fin = S.ruta.findIndex(q => Math.hypot(q[0] - v.de[0], q[1] - v.de[1]) < 6); assert.ok(fin > 0, 'la ruta llega al viento');
  assert.equal(camina(p, S.ruta.slice(0, fin + 1)), undefined); if (!p.viento) assert.equal(camina(p, [[v.de[0], v.de[1]]]), undefined); for (let i = 0; i < 1400 && p.enCalle; i++) p.paso(1 / 120, orden(0, 0));
  assert.equal(p.enCalle, false, `entra en la azotea; está en ${p.yo.x.toFixed(1)},${p.yo.z.toFixed(1)} a ${p.yo.suelo}`); assert.equal(p.vistos.size, S.descansos.length, `descansos a mano: ${S.descansos.filter((_, i) => !p.vistos.has(i)).map(d => d.nombre)}`); assert.ok(p.tiempo - inicio > 10 * 60, `${((p.tiempo - inicio) / 60).toFixed(1)} min corriendo sin pelear`);
});
test('a cada ramal se llega andando desde la senda, ida y vuelta', () => { for (const c of t.indice.caminos.filter(q => q.nombre !== 'ruta')) { const p = libre(), [x, z] = c.p[0]; p.planta(p.yo, { x, z, y: t.pisa(x, z, (c.p[0][2] ?? t.altura(x, z)) + 1).y }); assert.equal(camina(p, c.p), undefined, c.nombre); assert.equal(camina(p, [...c.p].reverse()), undefined, `${c.nombre}, vuelta`); } });
test('las corrientes de aire dejan en suelo firme y las islas se pisan', () => {
  S.vientos.forEach((v, n) => { const p = libre(); p.planta(p.yo, { x: v.de[0], z: v.de[1], y: v.de[2] }); for (let i = 0; i < 1400 && (p.viento || i < 5); i++) p.paso(1 / 120, orden(0, 0)); for (let i = 0; i < 60; i++) p.paso(1 / 120, orden(0, 0)); assert.ok(Math.hypot(p.yo.x - v.a[0], p.yo.z - v.a[1]) < 1.5 && Math.abs(p.yo.suelo! - v.a[2]) < 1.2, `viento ${n}: ${p.yo.x.toFixed(1)},${p.yo.z.toFixed(1)},${p.yo.suelo!.toFixed(1)} y debía ${v.a}`); });
});
test('hay ocho explanadas amplias, llanas y despejadas, una por tramo de la ciudad', () => {
  assert.equal(S.explanadas.length, 8); for (const n of S.explanadas) {
    const b = t.indice.batallas.find(q => q.nombre === n)!; assert.ok(b.r >= 20, n); let mal = 0; for (let k = 0; k < 400; k++) { const a = k * 2.39996, d = Math.sqrt(k / 400) * (b.r - 3), x = b.x + Math.sin(a) * d, z = b.z + Math.cos(a) * d, q = { x, z }; const y = t.pisa(x, z, b.y + .8).y; if (Math.abs(y - b.y) > .8 || t.agua(x, z) > y || t.aparta(q, b.y)) mal++; } assert.ok(mal < 8, `${n}: ${mal} de 400 puntos no sirven`); assert.ok(REFUERZOS[n], n);
  }
});
test('en una explanada entran los refuerzos, se conquista y queda conquistada', () => {
  for (const n of S.explanadas) { const p = libre({ vencidos: todas.filter(q => q !== n) }), b = t.indice.batallas.find(q => q.nombre === n)!; p.planta(p.yo, { x: b.x, z: b.z, y: b.y }); p.paso(1 / 120, orden(0, 0)); assert.equal(p.vivos().length, b.rivales.length, n); for (const r of p.rivales) { assert.ok(Math.abs(r.suelo! - b.y) < 1); r.estado = 'muerto'; }
    for (let i = 0; i < 300; i++) p.paso(1 / 120, orden(0, 0)); assert.equal(p.vivos().length, REFUERZOS[n][0].length, `${n}: refuerzos`); assert.ok(p.batalla); for (const r of p.rivales) r.estado = 'muerto'; p.paso(1 / 120, orden(0, 0)); assert.ok(p.vencidos.has(n)); assert.equal(p.batalla, undefined); }
});
test('ningún combate de paso aparece dentro de un muro', () => { for (const b of t.indice.batallas) { const e = t.despejado(b.x, b.z, b.y); assert.ok(Math.hypot(e.x - b.x, e.z - b.z) < b.r && Math.abs(e.y - b.y) < 1.5, `${b.nombre}: ${JSON.stringify(e)} y ${b.y}`); } });
test('la puerta solo se abre con los cuatro sellos y no se puede rodear', () => {
  const p = libre({ sellos: sellos.slice(1) }), [x, z, y, g] = S.puerta; p.planta(p.yo, { x: x - Math.sin(g) * 8, z: z - Math.cos(g) * 8, y: t.pisa(x - Math.sin(g) * 8, z - Math.cos(g) * 8, y + 1).y }); assert.ok(camina(p, [[viento(0).de[0], viento(0).de[1]]]), 'cerrada');
  // inundación a pie desde el último descanso: sin los sellos el viento queda fuera de alcance
  const q = libre({ sellos: [] }), d = S.descansos.at(-1)!, vistas = new Set<string>(), cola: [number, number, number][] = [[d.x, d.z, d.y]]; let llega = false; const paso = 2;
  while (cola.length && vistas.size < 40000 && !llega) { const [a, b, h] = cola.pop()!; for (const [i, j] of [[paso, 0], [-paso, 0], [0, paso], [0, -paso]]) { const k = `${Math.round((a + i) / paso)},${Math.round((b + j) / paso)}`; if (vistas.has(k) || Math.hypot(a + i - d.x, b + j - d.z) > 420) continue; const l = q.yo; q.planta(l, { x: a, z: b, y: h }); for (let s = 0; s < 16; s++) { l.x += i / 16; l.z += j / 16; q.limita(l); l.y = 0; } if (Math.hypot(l.x - a - i, l.z - b - j) > .7) continue; vistas.add(k); if (l.suelo! > 45 && Math.hypot(l.x - viento(0).de[0], l.z - viento(0).de[1]) < 6) llega = true; cola.push([a + i, b + j, l.suelo!]); } }
  assert.equal(llega, false, `se llega al viento sin abrir la puerta (${vistas.size} casillas)`);
});
test('al vencer al guardián se toma el sello, y el viaje guardado lo recuerda', () => {
  const s = S.sellos[0], p = libre({ sellos: [], amuletos: [] }); p.planta(p.yo, { x: s.x + 3.6, z: s.z, y: s.y }); p.paso(1 / 120, orden(0, 0)); assert.ok(p.sellos.has(s.nombre)); assert.ok(p.recogeHechos().some(h => h.tipo === 'sello')); const q = new Dragon(1, t, JSON.parse(JSON.stringify(p.viaje)), RELATO_CAPITAL); assert.ok(q.sellos.has(s.nombre)); assert.ok(q.viaja(0)); assert.ok(!q.viaja(9), 'solo a los ya vistos');
});
test('los amuletos se alcanzan y suman', () => { S.amuletos.forEach((a, i) => { const p = libre({ amuletos: [] }), e = t.pisa(a[0], a[1], a[2] + .5).y; assert.ok(Math.abs(e - a[2]) < 1.6, `amuleto ${i}: ${e} y ${a[2]}`); p.planta(p.yo, { x: a[0], z: a[1], y: e }); p.paso(1 / 120, orden(0, 0)); assert.ok(p.amuletos.has(i)); assert.ok(p.yo.vidaMax > 120 || p.aguanteMax > 100); }); });
test('en la azotea se pelea a 196 m y Kurogane cierra la ciudad', () => {
  assert.deepEqual(OLEADAS.at(-1), ['kurogane']); const p = libre({ descanso: S.descansos.length - 1 }); p.planta(p.yo, { x: 12, z: 0, y: 196 }); p.paso(1 / 120, orden(0, 0)); assert.equal(p.enCalle, false); for (let o = 0; o < 3; o++) { for (let i = 0; i < 600 && !p.vivos().length; i++) p.paso(1 / 120, orden(0, 0)); assert.ok(p.vivos().every(r => r.suelo === 196)); assert.equal(p.vivos().length, OLEADAS[o].length); for (const r of p.rivales) r.estado = 'muerto'; } for (let i = 0; i < 600; i++) p.paso(1 / 120, orden(0, 0)); assert.equal(p.fase, 'victoria');
});
test('en la calle, bajo la azotea, no empieza el combate final ni hay un muro invisible', () => { const p = libre({ sellos: [] }), [x, z] = S.puerta; p.planta(p.yo, { x, z: z - 6, y: t.pisa(x, z - 6, 7).y }); const y = p.yo.suelo!; if (y < 20) { for (let i = 0; i < 120; i++) p.paso(1 / 120, orden(0, 1)); assert.equal(p.enCalle, true); } });
