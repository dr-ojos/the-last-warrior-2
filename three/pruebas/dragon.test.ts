import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import { test } from 'node:test';
import { cargaMundo, COLUMNAS } from '../src/combate/mundo-datos.ts';
import { Dragon, OLEADAS_CUMBRE, REFUERZOS, type Viaje } from '../src/combate/dragon.ts';
import type { Orden } from '../src/combate/reglas.ts';

const t = await cargaMundo(async n => { const b = await readFile(new URL(`../public/dragon/${n}`, import.meta.url)); return b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength) as ArrayBuffer; }), S = t.indice.senda!;
const orden = (mx: number, mz: number): Orden => ({ mx, mz, correr: true, guardia: false }), todas = t.indice.batallas.map(b => b.nombre), sellos = S.sellos.map(s => s.nombre);
const principales = S.descansos.filter(d => !d.via), libre = (v: Partial<Viaje> = {}) => new Dragon(3, t, { descanso: 0, vistos: [0], vencidos: todas, sellos, amuletos: S.amuletos.map((_, i) => i), ...v });
/** anda por una lista de puntos; devuelve dónde se queda parado */
function camina(p: Dragon, puntos: number[][], cada = 1) {
  for (let i = 0; i < puntos.length; i += cada) { if (p.viento) return undefined; const [x, z] = puntos[i]; let k = 0; for (; k < 900; k++) { const dx = x - p.yo.x, dz = z - p.yo.z, d = Math.hypot(dx, dz); if (d < 1.6 || p.viento) break; p.aguante = 100; p.paso(1 / 120, orden(dx / d, dz / d)); if (!p.enCalle) return undefined; } if (k === 900) return `punto ${i}: quiere ${x},${z} y está en ${p.yo.x.toFixed(1)},${p.yo.z.toFixed(1)} a ${p.yo.suelo?.toFixed(1)} m`; }
  return undefined;
}
const viento = (n: number) => S.vientos[n];
test('la senda pasa de seis kilómetros y sube de la playa a la cumbre', () => { assert.ok(S.largo > 6000); assert.equal(S.capitulos.length, 7); assert.ok(S.ruta[0][2] < 8); assert.equal(S.ruta.at(-1)![2], 240); });
test('se recorre a pie de la playa a la cumbre, con el viento en el puente roto', () => {
  const p = libre(), corte = S.ruta.findIndex(q => Math.hypot(q[0] - viento(0).de[0], q[1] - viento(0).de[1]) < 4), sigue = S.ruta.findIndex((q, i) => i > corte && Math.hypot(q[0] - viento(0).a[0], q[1] - viento(0).a[1]) < 4);
  p.planta(p.yo, { x: S.ruta[0][0], z: S.ruta[0][1], y: S.ruta[0][2] }); const inicio = p.tiempo; assert.equal(camina(p, S.ruta.slice(0, corte)), undefined); if (!p.viento) assert.equal(camina(p, [[viento(0).de[0], viento(0).de[1]]]), undefined);
  for (let i = 0; i < 1200 && (p.viento || i < 5); i++) p.paso(1 / 120, orden(0, 0)); assert.ok(Math.hypot(p.yo.x - viento(0).a[0], p.yo.z - viento(0).a[1]) < 3, 'cruza el vacío');
  assert.equal(camina(p, S.ruta.slice(sigue + 1)), undefined); assert.equal(p.enCalle, false, 'entra en la cumbre'); assert.deepEqual(S.descansos.filter((d, i) => !d.via && !p.vistos.has(i)).map(d => d.nombre), [], 'descansos a mano'); assert.ok(p.tiempo - inicio > 12 * 60, `${((p.tiempo - inicio) / 60).toFixed(1)} min corriendo sin pelear`);
});
test('a cada ramal se llega andando desde la senda, ida y vuelta', () => { for (const c of t.indice.caminos.filter(q => q.nombre !== 'ruta')) { const p = libre(), [x, z] = c.p[0]; p.planta(p.yo, { x, z, y: t.pisa(x, z, t.altura(x, z) + 1).y }); assert.equal(camina(p, c.p), undefined, c.nombre); assert.equal(camina(p, [...c.p].reverse()), undefined, `${c.nombre}, vuelta`); } });
test('las corrientes de aire dejan en suelo firme y las islas se pisan', () => {
  S.vientos.forEach((v, n) => { const p = libre(); p.planta(p.yo, { x: v.de[0], z: v.de[1], y: v.de[2] }); for (let i = 0; i < 1400 && (p.viento || i < 5); i++) p.paso(1 / 120, orden(0, 0)); for (let i = 0; i < 60; i++) p.paso(1 / 120, orden(0, 0)); assert.ok(Math.hypot(p.yo.x - v.a[0], p.yo.z - v.a[1]) < 1.5 && Math.abs(p.yo.suelo! - v.a[2]) < 1.2, `viento ${n}: ${p.yo.x.toFixed(1)},${p.yo.z.toFixed(1)},${p.yo.suelo!.toFixed(1)} y debía ${v.a}`); });
});
test('hay ocho explanadas amplias, llanas y despejadas, una por tramo de la senda', () => {
  assert.equal(S.explanadas.length, 8); for (const n of S.explanadas) {
    const b = t.indice.batallas.find(q => q.nombre === n)!; assert.ok(b.r >= 20, n); let mal = 0; for (let k = 0; k < 400; k++) { const a = k * 2.39996, d = Math.sqrt(k / 400) * (b.r - 3), x = b.x + Math.sin(a) * d, z = b.z + Math.cos(a) * d, q = { x, z }; if (Math.abs(t.altura(x, z) - b.y) > .8 || t.agua(x, z) > t.altura(x, z) || t.aparta(q, b.y)) mal++; } assert.ok(mal < 8, `${n}: ${mal} de 400 puntos no sirven`); assert.ok(REFUERZOS[n], n);
  }
});
test('en una explanada entran los refuerzos, se conquista y queda conquistada', () => {
  for (const n of S.explanadas) { const p = libre({ vencidos: todas.filter(q => q !== n) }), b = t.indice.batallas.find(q => q.nombre === n)!; p.planta(p.yo, { x: b.x, z: b.z, y: b.y }); p.paso(1 / 120, orden(0, 0)); assert.equal(p.vivos().length, b.rivales.length, n); for (const r of p.rivales) { assert.ok(Math.abs(r.suelo! - b.y) < 1); r.estado = 'muerto'; }
    for (let i = 0; i < 300; i++) p.paso(1 / 120, orden(0, 0)); assert.equal(p.vivos().length, REFUERZOS[n][0].length, `${n}: refuerzos`); assert.ok(p.batalla); for (const r of p.rivales) r.estado = 'muerto'; p.paso(1 / 120, orden(0, 0)); assert.ok(p.vencidos.has(n)); assert.equal(p.batalla, undefined); }
});
test('ningún combate de paso aparece dentro de un muro', () => { for (const b of t.indice.batallas) { const e = t.despejado(b.x, b.z, b.y); assert.ok(Math.hypot(e.x - b.x, e.z - b.z) < b.r && Math.abs(e.y - b.y) < 1.5, `${b.nombre}: ${JSON.stringify(e)} y ${b.y}`); } });
test('la puerta solo se abre con los cuatro sellos y no se puede rodear', () => {
  const p = libre({ sellos: sellos.slice(1) }), [x, z, y, g] = S.puerta; p.planta(p.yo, { x: x - Math.sin(g) * -8, z: z - Math.cos(g) * -8, y: t.pisa(x - Math.sin(g) * -8, z - Math.cos(g) * -8, y + 1).y }); assert.ok(camina(p, [[0, 0]]), 'cerrada');
  // inundación a pie desde el último descanso: sin los sellos la cumbre queda fuera de alcance
  const q = libre({ sellos: [] }), d = principales.at(-1)!, vistas = new Set<string>(), cola: [number, number, number][] = [[d.x, d.z, d.y]]; let llega = false; const paso = 2;
  while (cola.length && vistas.size < 40000 && !llega) { const [a, b, h] = cola.pop()!; for (const [i, j] of [[paso, 0], [-paso, 0], [0, paso], [0, -paso]]) { const k = `${Math.round((a + i) / paso)},${Math.round((b + j) / paso)}`; if (vistas.has(k) || Math.hypot(a + i - d.x, b + j - d.z) > 420) continue; const l = q.yo; q.planta(l, { x: a, z: b, y: h }); for (let s = 0; s < 16; s++) { l.x += i / 16; l.z += j / 16; q.limita(l); l.y = 0; } if (Math.hypot(l.x - a - i, l.z - b - j) > .7) continue; vistas.add(k); if (Math.hypot(l.x, l.z) < 15) llega = true; cola.push([a + i, b + j, l.suelo!]); } }
  assert.equal(llega, false, `se llega a la cumbre sin abrir la puerta (${vistas.size} casillas)`);
});
test('al vencer al guardián se toma el sello, y el viaje guardado lo recuerda', () => {
  const s = S.sellos[0], p = libre({ sellos: [], amuletos: [] }); p.planta(p.yo, { x: s.x + 3.6, z: s.z, y: s.y }); p.paso(1 / 120, orden(0, 0)); assert.ok(p.sellos.has(s.nombre)); assert.ok(p.recogeHechos().some(h => h.tipo === 'sello')); const q = new Dragon(1, t, JSON.parse(JSON.stringify(p.viaje))); assert.ok(q.sellos.has(s.nombre)); assert.ok(q.viaja(0)); assert.ok(!q.viaja(9), 'solo a los ya vistos');
});
test('los amuletos se alcanzan y suman', () => { S.amuletos.forEach((a, i) => { const p = libre({ amuletos: [] }), e = t.pisa(a[0], a[1], a[2] + .5).y; assert.ok(Math.abs(e - a[2]) < 1.6, `amuleto ${i}: ${e} y ${a[2]}`); p.planta(p.yo, { x: a[0], z: a[1], y: e }); p.paso(1 / 120, orden(0, 0)); assert.ok(p.amuletos.has(i)); assert.ok(p.yo.vidaMax > 120 || p.aguanteMax > 100); }); });
test('en la cumbre se pelea a 240 m y Kitsune cierra la senda', () => {
  assert.deepEqual(OLEADAS_CUMBRE.at(-1), ['kitsune']); const p = libre({ descanso: principales.length - 1 }); p.planta(p.yo, { x: 12, z: 0, y: 240 }); p.paso(1 / 120, orden(0, 0)); assert.equal(p.enCalle, false); for (let o = 0; o < 3; o++) { for (let i = 0; i < 600 && !p.vivos().length; i++) p.paso(1 / 120, orden(0, 0)); assert.ok(p.vivos().every(r => r.suelo === 240)); assert.equal(p.vivos().length, OLEADAS_CUMBRE[o].length); for (const r of p.rivales) r.estado = 'muerto'; } for (let i = 0; i < 600; i++) p.paso(1 / 120, orden(0, 0)); assert.equal(p.fase, 'victoria');
});
test('los caminos apartados suman más de siete kilómetros, vuelven a la senda y llevan a sus lugares', () => {
  const largos = t.indice.caminos.filter(c => c.nombre !== 'ruta' && c.p.length > 30), largo = (q: number[][]) => q.slice(1).reduce((a, r, i) => a + Math.hypot(r[0] - q[i][0], r[1] - q[i][1]), 0), otros = (n: string) => t.indice.caminos.filter(c => c.nombre !== n).flatMap(c => c.p);
  assert.ok(largos.reduce((a, c) => a + largo(c.p), 0) > 7000); for (const c of largos.filter(q => q.nombre !== 'Paso del Zorro')) for (const e of [c.p[0], c.p.at(-1)!]) assert.ok(otros(c.nombre).some(q => Math.hypot(q[0] - e[0], q[1] - e[1]) < 14), `${c.nombre} no enlaza`);
  const p = libre(); for (const c of t.indice.caminos.filter(q => q.nombre !== 'ruta')) { const [x, z] = c.p[0]; p.planta(p.yo, { x, z, y: t.pisa(x, z, t.altura(x, z) + 1).y }); camina(p, c.p); } assert.deepEqual(S.lugares!.filter(q => !p.lugares.has(q.nombre)).map(q => q.nombre), ['Islas del Aire']);
});
test('las islas del aire llevan del santuario del zorro a la cresta, y al revés', () => {
  const p = libre(), llega = (n: number) => { const v = S.vientos[n]; assert.equal(camina(p, [[v.de[0], v.de[1]]]), undefined, `corriente ${n}`); for (let i = 0; i < 2400 && (p.viento || i < 240); i++) { p.paso(1 / 120, orden(0, 0)); if (!p.viento && Math.hypot(p.yo.x - v.a[0], p.yo.z - v.a[1]) < 1 && i > 200) break; } assert.ok(Math.hypot(p.yo.x - v.a[0], p.yo.z - v.a[1]) < 1.5, `corriente ${n} deja en ${p.yo.x.toFixed(0)},${p.yo.z.toFixed(0)}`); for (let i = 0; i < 160; i++) p.paso(1 / 120, orden(0, 0)); };
  const ida = [5, 7, 9, 11, 13], s = S.vientos[5].de; p.planta(p.yo, { x: s[0] - 4, z: s[1] + 8, y: s[2] }); ida.forEach(llega); assert.ok(p.lugares.has('Islas del Aire')); assert.ok(S.ruta.some(q => Math.hypot(q[0] - p.yo.x, q[1] - p.yo.z) < 5), 'acaba en la senda'); [...ida].reverse().forEach(n => llega(n + 1)); assert.ok(Math.hypot(p.yo.x - s[0], p.yo.z - s[1]) < 20);
});
test('en un camino apartado manda su paisaje y al volver a la senda se retoma el capítulo', () => {
  const p = libre(), c = t.indice.caminos.find(q => q.nombre === 'Senda de los Monjes')!, m = c.p[Math.floor(c.p.length / 2)]; p.planta(p.yo, { x: m[0], z: m[1], y: t.altura(m[0], m[1]) }); p.recogeHechos(); p.paso(1 / 120, orden(0, 0)); assert.equal(p.ramal, c.nombre); assert.ok(p.avance > 1.5 && p.avance < 3.6); assert.ok(!p.recogeHechos().some(h => h.tipo === 'capitulo'));
  const r = S.ruta.find(q => q[3] === 5)!; p.planta(p.yo, { x: r[0], z: r[1], y: r[2] }); p.paso(1 / 120, orden(0, 0)); assert.equal(p.ramal, ''); assert.equal(p.avance, 5); const q = new Dragon(1, t, JSON.parse(JSON.stringify(p.viaje))); assert.deepEqual([...q.lugares], [...p.lugares]); assert.doesNotThrow(() => new Dragon(1, t, { descanso: 0, vistos: [0], vencidos: [], sellos: [], amuletos: [] }), 'viajes guardados antes de esto');
});
test('hay hoguera en cada descanso y ningún fuego estorba donde se pelea ni en medio del camino', () => {
  const P = t.indice.piezas, n = t.piezas.length / COLUMNAS, sitio = (q: number) => { const o = q * COLUMNAS; return { k: P[t.piezas[o]], x: t.piezas[o + 1], z: t.piezas[o + 3] }; }, todo = Array.from({ length: n }, (_, q) => sitio(q)), fuegos = todo.filter(p => p.k.f && p.k.n !== 'descanso'), hogueras = todo.filter(p => p.k.n === 'hoguera');
  assert.ok(fuegos.length > 400); for (const f of P.flatMap(p => p.f ?? [])) assert.equal(f.length, 5);
  for (const d of todo.filter(p => p.k.n === 'descanso')) assert.ok(hogueras.some(h => Math.hypot(h.x - d.x, h.z - d.z) < 6), `descanso en ${d.x.toFixed()}, ${d.z.toFixed()}`);
  const sueltos = fuegos.filter(p => ['antorcha', 'kagaribi', 'brasero', 'hoguera'].includes(p.k.n));
  for (const f of sueltos) for (const b of t.indice.batallas) assert.ok(Math.hypot(f.x - b.x, f.z - b.z) >= b.r, `${f.k.n} dentro de ${b.nombre}`);
  for (const f of sueltos) for (const [x, z] of S.ruta) assert.ok(Math.hypot(f.x - x, f.z - z) > 1.5, `${f.k.n} en medio de la senda`);
});
test('las luces vivas van sin bucles: con uno, Metal tardaba 10 ms más por fotograma', async () => {
  const s = await readFile(new URL('../src/combate/dragon-luz.ts', import.meta.url), 'utf8'), v = s.slice(s.indexOf('const VIVA ='), s.indexOf('void envejece')); assert.ok(v.includes('vec3 lumbre(')); assert.ok(!/for \(int/.test(v));
});
test('las peñas de los roquedos dejan libres la senda, los caminos apartados y las explanadas', () => {
  const grandes = Array.from({ length: t.nPlantas }, (_, q) => t.planta(q)).filter(p => /^(penasco|aguja|laja)/.test(t.indice.piezas[t.indice.especies[p.especie][0]].n)); assert.ok(grandes.length > 300);
  for (const p of grandes) { for (const b of t.indice.batallas) assert.ok(Math.hypot(p.x - b.x, p.z - b.z) >= b.r - 1, `peña dentro de ${b.nombre}`); for (const c of t.indice.caminos) for (const q of c.p) assert.ok(Math.hypot(p.x - q[0], p.z - q[1]) > 2.5, `peña en ${c.nombre}: ${p.x.toFixed()}, ${p.z.toFixed()}`); }
});
test('la niebla es solo de la senda, no usa bucles y se abre alrededor del guerrero', async () => {
  const lee = (n: string) => readFile(new URL(`../src/combate/${n}`, import.meta.url), 'utf8'), [luz, capital, niebla] = await Promise.all(['dragon-luz.ts', 'capital-luz.ts', 'dragon-niebla.ts'].map(lee)); assert.equal(luz.match(/bruma: [\d.]+ }/g)?.length, 8); assert.ok(!/bruma:/.test(capital));
  const sombreador = niebla.slice(niebla.indexOf('const V ='), niebla.indexOf('this.malla =')); assert.ok(!/for \(int/.test(sombreador)); assert.ok(sombreador.includes('length(p - foco.xz)'));
});
