import assert from 'node:assert/strict';
import { test } from 'node:test';
import { ATAQUES, FICHAS, OLEADAS, Partida, RADIO, cuando, enCurva, giroCorto, type Orden, type Suceso } from '../src/combate/reglas.ts';
const DT = 1 / 120, quieto = (): Orden => ({ mx: 0, mz: 0, correr: false, guardia: false });
function corre(p: Partida, s: number, orden: (t: number) => Partial<Orden> = () => ({})) { const todo: Suceso[] = []; for (let i = 0; i < Math.round(s / DT); i++) { p.paso(DT, { ...quieto(), ...orden(i * DT) }); todo.push(...p.recoge()); } return todo; }
/** deja un rival delante del jugador, sin ganas de atacar */
function duelo(d = 1.4, tipo: 'recluta' | 'veterano' | 'campeon' = 'recluta') { const p = new Partida(3); corre(p, 1.5); const r = p.rivales[0]; Object.assign(p.yo, { x: 0, z: 0, giro: 0 }); Object.assign(r, { x: 0, z: d, giro: Math.PI, espera: 99, puesto: 0, tipo, vida: FICHAS[tipo].vida, vidaMax: FICHAS[tipo].vida }); return { p, r }; }
const una = (cual: 'ligero' | 'fuerte' | 'esquivar') => (t: number) => ({ [cual]: t === 0 });

test('un tajo hiere una sola vez y solo a quien tiene delante', () => {
  const { p, r } = duelo(); assert.equal(corre(p, .5, una('ligero')).filter(s => s.tipo === 'golpe').length, 1); assert.ok(r.vida < r.vidaMax);
  const b = duelo(1.4); b.r.z = -1.4; b.p.yo.giro = 0; b.r.v = 0; assert.equal(b.p.alcanza(b.p.yo, b.r, ATAQUES.ligero1.golpes[0]), false);
  const c = duelo(6); assert.equal(corre(c.p, .5, una('ligero')).filter(s => s.tipo === 'golpe').length, 0);
});
test('pulsar seguido encadena los tres tajos distintos', () => {
  const { p } = duelo(1.4, 'campeon'); const vistos = new Set<string>(); for (let t = 0; t < 2.2; t += DT) { p.paso(DT, { ...quieto(), ligero: Math.round(t / DT) % 12 === 0 }); if (p.yo.nombreAtaque) vistos.add(p.yo.nombreAtaque); } assert.deepEqual([...vistos].slice(0, 3), ['ligero1', 'ligero2', 'ligero3']);
});
test('la voltereta evita el golpe y la guardia a tiempo aturde al rival', () => {
  const { p, r } = duelo(1.5); r.quiere = 'tajo'; let s: Suceso[] = [], cuando = 0; for (let i = 0; i < 240; i++) { p.paso(DT, { ...quieto(), esquivar: !!(r.ataque && r.tClip > .55 && !cuando++) }); s.push(...p.recoge()); } assert.equal(p.yo.vida, 100, 'no recibe daño'); assert.ok(s.some(x => x.tipo === 'esquiva' || x.tipo === 'rueda'));
  const b = duelo(1.5); b.r.quiere = 'tajo'; s = []; for (let i = 0; i < 260; i++) { b.p.paso(DT, { ...quieto(), guardia: !!(b.r.ataque && b.r.tClip > .55) }); s.push(...b.p.recoge()); } assert.ok(s.some(x => x.tipo === 'parada')); assert.ok(s.some(x => x.tipo === 'aturdido' && x.de === b.r.id)); assert.equal(b.p.yo.vida, 100);
});
test('la guardia sostenida gasta aguante en lugar de vida', () => {
  const { p, r } = duelo(1.5); r.quiere = 'tajo'; const s = corre(p, 2.4, () => ({ guardia: true })); assert.ok(s.some(x => x.tipo === 'bloqueo')); assert.equal(p.yo.vida, 100); assert.ok(p.aguante < 100);
});
test('todo ataque rival avisa al menos 0,4 s antes de herir', () => {
  for (const f of Object.values(FICHAS)) for (const [n] of f.ataques) { const a = ATAQUES[n], s = cuando(a.curva, a.golpes[0].desde); assert.ok(s >= .4, `${n} avisa ${s.toFixed(2)} s`); }
});
test('el tercer tajo derriba y al caído no se le remata', () => {
  const { p, r } = duelo(1.4); r.vida = r.vidaMax = 900; let abajo = 0; for (let t = 0; t < 4 && !abajo; t += DT) { p.paso(DT, { ...quieto(), ligero: Math.round(t / DT) % 12 === 0 }); if (r.estado === 'caido') abajo = r.vida; } assert.ok(abajo, 'cae'); corre(p, .8, t => ({ ligero: t % .1 < DT })); assert.equal(r.vida, abajo); corre(p, 1.2); assert.notEqual(r.estado, 'caido', 'se levanta');
});
test('nadie sale de la arena ni se queda dentro de otro', () => {
  const p = new Partida(9); corre(p, 25, t => ({ mx: Math.sin(t * .7), mz: Math.cos(t * .9), correr: t % 4 < 2, esquivar: t % 1.7 < DT, ligero: t % .5 < DT })); for (const l of [p.yo, ...p.rivales]) { assert.ok(Math.hypot(l.x, l.z) <= RADIO + .1); assert.ok(Number.isFinite(l.x + l.z + l.giro)); }
});
/** un jugador automático que se acerca, pega, esquiva los avisos y elige la primera mejora */
function automata(semilla: number, reflejo = .85) {
  const p = new Partida(semilla), s: Suceso[] = []; let t = 0, dado = 1; const oleadas = new Set<number>(); const esquivado = new Set<string>();
  for (; t < 420 && p.fase !== 'victoria' && p.fase !== 'derrota'; t += DT) {
    if (p.fase === 'mejora') p.elige(p.ofertas[0]); const o = quieto(), r = p.vivos().sort((a, b) => Math.hypot(a.x - p.yo.x, a.z - p.yo.z) - Math.hypot(b.x - p.yo.x, b.z - p.yo.z))[0];
    if (r) { const dx = r.x - p.yo.x, dz = r.z - p.yo.z, d = Math.hypot(dx, dz); if (d > 1.7) { o.mx = dx / d; o.mz = dz / d; } else if (p.aguante > 25) o.ligero = Math.round(t / DT) % 14 === 0;
      for (const e of p.vivos()) if (e.ataque) e.ataque.golpes.forEach((g, i) => { const k = `${e.id}:${e.serie}:${i}`; if (cuando(e.ataque!.curva, g.desde) - e.t < .16 && g.desde > e.tClip && !esquivado.has(k)) { esquivado.add(k); dado = p.azar(); if (dado < reflejo) o.esquivar = true; } }); }
    p.paso(DT, o); s.push(...p.recoge()); if (p.fase === 'lucha') oleadas.add(p.oleada);
  }
  return { p, s, t, oleadas };
}
test('la partida se puede ganar entera y también perder', () => {
  const b = [1, 2, 3, 4, 5, 6].map(x => automata(x)); console.log(b.map(x => `${x.p.fase} oleada ${x.p.oleada} ${x.t.toFixed(0)}s vida ${x.p.yo.vida}`).join(' | ')); const gana = b.filter(x => x.p.fase === 'victoria'); assert.ok(gana.length >= 1); assert.equal(gana[0].oleadas.size, OLEADAS.length); assert.equal(gana[0].p.bajas, OLEADAS.flat().length);
  const m = [1, 2, 3, 4].map(x => automata(x, .1)); console.log(m.map(x => `${x.p.fase} oleada ${x.p.oleada} ${x.t.toFixed(0)}s`).join(' | ')); assert.ok(m.some(x => x.p.fase === 'derrota'));
});
test('quien no hace nada acaba perdiendo', () => { const p = new Partida(2); corre(p, 90); assert.equal(p.fase, 'derrota'); });
test('las mejoras cambian lo que prometen', () => { const p = new Partida(4); p.fase = 'mejora'; p.ofertas = ['vida', 'aguante', 'fuerza']; p.elige('vida'); assert.equal(p.yo.vidaMax, 130); assert.equal(p.nivel, 2); p.elige('fuerza'); assert.equal(p.nivel, 2, 'solo una por oleada'); });
test('giroCorto da el camino más corto', () => { assert.ok(Math.abs(giroCorto(Math.PI * 1.5) + Math.PI / 2) < 1e-9); assert.ok(Math.abs(giroCorto(-Math.PI * 1.5) - Math.PI / 2) < 1e-9); });
test('cada golpe se carga despacio, corta de golpe y nunca vuelve atrás', () => {
  for (const [n, a] of Object.entries(ATAQUES)) {
    let antes = -1; for (let t = 0; t < 5; t += DT) { const x = enCurva(a.curva, t); assert.ok(x >= antes, n); antes = x; }
    assert.equal(a.curva[0][1], a.ini, n); assert.ok(Math.abs(a.curva.at(-1)![1] - a.fin) < 1e-9, n);
    for (const g of a.golpes) { const t = cuando(a.curva, g.desde), corta = (enCurva(a.curva, t + .02) - enCurva(a.curva, t)) / .02, carga = (enCurva(a.curva, t - .05) - enCurva(a.curva, t - .12)) / .07; assert.ok(corta > carga * 1.3, `${n}: corta a ${corta.toFixed(2)} y carga a ${carga.toFixed(2)}`); }
  }
});
test('con un rival fijado se camina de lado sin dejar de mirarlo', () => {
  const { p, r } = duelo(3); p.paso(DT, { ...quieto(), fijar: true }); corre(p, .5, () => ({ mx: 1 })); assert.ok(p.yo.x > .8); assert.ok(Math.abs(giroCorto(Math.atan2(r.x - p.yo.x, r.z - p.yo.z) - p.yo.giro)) < .3);
});
