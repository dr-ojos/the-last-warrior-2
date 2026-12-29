import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import { test } from 'node:test';
import { cargaMundo, COLUMNAS } from '../src/combate/mundo-datos.ts';
import { Mundo } from '../src/combate/mundo.ts';
import type { Orden } from '../src/combate/reglas.ts';

const t = await cargaMundo(async n => { const b = await readFile(new URL(`../public/mundo/${n}`, import.meta.url)); return b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength) as ArrayBuffer; });
const orden = (mx: number, mz: number): Orden => ({ mx, mz, correr: true, guardia: false });
const camina = (p: Mundo, x: number, z: number, segundos: number) => { for (let i = 0; i < segundos * 120; i++) { const dx = x - p.yo.x, dz = z - p.yo.z, d = Math.hypot(dx, dz); if (d < .35) return true; p.paso(1 / 120, orden(dx / d, dz / d)); } return false; };
const tipo = (n: string) => t.indice.piezas.findIndex(p => p.n === n);
const colocadas = (n: RegExp) => { const r: number[][] = []; for (let i = 0; i < t.piezas.length; i += COLUMNAS) if (n.test(t.indice.piezas[t.piezas[i]].n)) r.push([...t.piezas.subarray(i, i + COLUMNAS)]); return r; };

test('el mundo mide 4 × 4 km y su costa es irregular', () => {
  assert.equal(t.indice.lado, 4096); let tierra = 0; const radios: number[] = [];
  for (const h of t.h) if (h > t.indice.mar) tierra++;
  assert.ok(tierra * 4 / 1e6 > 8, 'más de 8 km² de tierra');
  for (let k = 0; k < 72; k++) { const a = k / 72 * Math.PI * 2; let r = 2040; while (r > 0 && t.altura(t.indice.centro[0] + Math.sin(a) * r, t.indice.centro[1] + Math.cos(a) * r) < t.indice.mar) r -= 4; radios.push(r); }
  assert.ok(Math.max(...radios) - Math.min(...radios) > 350);
});
test('hay edificios de dos, tres y cuatro pisos, y escaleras a la terraza', () => {
  for (const n of [2, 3, 4]) { assert.ok(colocadas(new RegExp(`^edificio_.*${n}_`)).length > 100, `de ${n} pisos`); assert.ok(colocadas(new RegExp(`^escalera_${n}$`)).length > 60, `escaleras de ${n}`); }
});
test('se sube a pie hasta la terraza por las tres escaleras', () => {
  for (const n of [2, 3, 4]) {
    let subidas = 0; const lista = colocadas(new RegExp(`^escalera_${n}$`)).slice(0, 40);
    for (const [, x, y, z, g] of lista) {
      const s = Math.sin(g), c = Math.cos(g), en = (lx: number, lz: number) => [x + lx * c + lz * s, z - lx * s + lz * c] as const, p = new Mundo(3, t); const pisos = t.indice.piezas[tipo(`escalera_${n}`)].s;
      const [ax, az] = en(pisos[0][0], pisos[0][1]); p.planta(p.yo, { x: ax, z: az, y }); p.vencidos.add('*'); for (const b of t.indice.batallas) p.vencidos.add(b.nombre);
      let bien = true; for (const q of pisos) { const m = q[3] * .82, hacia = [Math.sin(q[4]) * m, Math.cos(q[4]) * m]; for (const e of q[5] === q[6] ? [0] : q[6] > q[5] ? [-1, 1] : [1, -1]) { const [wx, wz] = en(q[0] + hacia[0] * e, q[1] + hacia[1] * e); if (!camina(p, wx, wz, 4)) { bien = false; break; } } if (!bien) break; }
      if (bien) { const [wx, wz] = en(p.yo.suelo! > 0 ? (n % 2 ? 3.35 : -3.35) : 0, -2.4); camina(p, wx, wz, 3); if (Math.abs(p.yo.suelo! - y - n * 3.4) < .3) subidas++; }
    }
    assert.ok(subidas >= lista.length * .9, `${n} pisos: ${subidas} de ${lista.length}`);
  }
});
test('todas las zonas y los campos de batalla tienen sitio donde aparecer', () => {
  for (const z of t.indice.zonas) { const p = new Mundo(1, t, z.id); const { x, z: zz } = p.yo; for (let i = 0; i < 60; i++) p.paso(1 / 120, orden(0, 0)); assert.ok(Math.hypot(p.yo.x - x, p.yo.z - zz) < .7, `${z.id} atascado`); assert.ok(p.yo.suelo! > t.indice.mar, z.id); }
  for (const b of t.indice.batallas) { const e = t.despejado(b.x, b.z, b.y); assert.ok(Math.hypot(e.x - b.x, e.z - b.z) < b.r && Math.abs(e.y - b.y) < 2, `${b.nombre}: ${JSON.stringify(e)} ${b.y}`); }
});
test('al entrar en un campo de batalla salen los rivales y al vencerlos queda conquistado', () => {
  const p = new Mundo(5, t), b = t.indice.batallas.find(q => q.nombre === 'Patio del Horno')!; p.planta(p.yo, t.despejado(b.x, b.z, b.y)); p.paso(1 / 120, orden(0, 0)); assert.equal(p.rivales.length, b.rivales.length); for (const r of p.rivales) r.estado = 'muerto'; p.paso(1 / 120, orden(0, 0)); assert.ok(p.vencidos.has(b.nombre));
});
test('se sale del distrito antiguo por las bocas y se puede volver', () => {
  const p = new Mundo(2, t); for (const b of t.indice.batallas) p.vencidos.add(b.nombre);
  assert.ok(camina(p, 230, 110, 20), 'entra'); assert.ok(camina(p, 206, 110, 20)); assert.ok(camina(p, 268, 110, 20), 'sale');
});
test('no se entra en agua honda', () => {
  const p = new Mundo(2, t); p.planta(p.yo, t.despejado(240, -540)); for (let i = 0; i < 120 * 30; i++) p.paso(1 / 120, orden(0, -1)); assert.ok(t.agua(p.yo.x, p.yo.z) - p.yo.suelo! < 1.5);
});
test('a los patios del castillo, a su torre y al santuario del lago se llega a pie', () => {
  // puntos en el marco del mapa: derecha, abajo
  const ruta = (nombre: string, desde: number, hasta: number, ...pts: [number, number][]) => {
    const p = new Mundo(1, t), l = p.yo; p.planta(l, { x: pts[0][1] + 110, z: 130 - pts[0][0], y: desde });
    for (const [e, s] of pts.slice(1)) for (let k = 0; k < 2600; k++) { const dx = s + 110 - l.x, dz = 130 - e - l.z, d = Math.hypot(dx, dz); if (d < .2) break; l.x += dx / d * .08; l.z += dz / d * .08; p.limita(l, .4); l.y = 0; }
    const [e, s] = pts[pts.length - 1]; assert.ok(Math.hypot(s + 110 - l.x, 130 - e - l.z) < .3 && Math.abs(l.suelo! - hasta) < .5, `${nombre}: ${(130 - l.z).toFixed(1)}, ${(l.x - 110).toFixed(1)} a ${l.suelo!.toFixed(1)} m`);
  };
  ruta('del tercer patio al segundo', 86, 96, [1105, -985], [1150, -1004], [1150, -1030]);
  ruta('del segundo al primero', 96, 108, [1070, -1066], [1040, -1102], [1040, -1130]);
  ruta('por el puente alto al baluarte', 96, 88, [1000, -1060], [985, -1044], [985, -1024], [966, -1025], [920, -1024], [916, -1026], [916, -1046], [905, -1058]);
  ruta('a lo alto de la torre', 108, 118.2, [1062, -1138], [1062, -1147], [1051, -1147], [1051, -1164], [1052, -1167.5], [1052, -1176], [1049, -1176.1], [1044, -1174]);
  ruta('por el muelle al santuario', 7, 7.5, [-1005, 54], [-1013, 58.4], [-1100, 93.6], [-1200, 133.6], [-1236, 148], [-1250, 146]);
});
