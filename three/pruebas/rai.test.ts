import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import { test } from 'node:test';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { ATAQUES, ESPECIAL, ESPECIALES, FICHAS, HEROES, Partida, esHeroe, type Orden, type Suceso } from '../src/combate/reglas.ts';
import { deRai } from '../src/combate/rai-golpes.ts';
const DT = 1 / 120, quieto = (): Orden => ({ mx: 0, mz: 0, correr: false, guardia: false });
function corre(p: Partida, s: number, orden: (t: number) => Partial<Orden> = () => ({})) { const todo: Suceso[] = []; for (let i = 0; i < Math.round(s / DT); i++) { p.paso(DT, { ...quieto(), ...orden(i * DT) }); todo.push(...p.recoge()); } return todo; }
function duelo(d = 1.4) { const p = new Partida(3).encarna('rai'); corre(p, 1.5); const r = p.rivales[0]; Object.assign(p.yo, { x: 0, z: 0, giro: 0 }); Object.assign(r, { x: 0, z: d, giro: Math.PI, espera: 99, puesto: 0, v: 0, vida: 900, vidaMax: 900 }); return { p, r }; }
const deRaiSon = Object.keys(ATAQUES).filter(n => n.startsWith('rai_'));

test('Rai pelea solo con sus golpes, y el Último Guerrero no los usa', () => {
  const alcanza = (quien: 'rai' | 'guerrero') => { const h = HEROES[quien], vistos = new Set<string>(), cola = [...Object.values(h.inicia), h.embiste, h.arrolla, h.salta, ...h.remate]; while (cola.length) { const n = cola.pop()!; if (vistos.has(n)) continue; assert.ok(ATAQUES[n], n); vistos.add(n); cola.push(...Object.values(ATAQUES[n].sigue ?? {}) as string[]); } return [...vistos]; };
  assert.ok(alcanza('rai').every(n => n.startsWith('rai_'))); assert.ok(alcanza('guerrero').every(n => !n.startsWith('rai_')));
  for (const n of deRaiSon) if (!['rai_alas', 'rai_ariete', 'rai_aguila'].includes(n)) assert.ok(alcanza('rai').includes(n), `${n} no se puede dar`);
});
test('encarna cambia la vida y el luchador sin tocar al otro', () => {
  const p = new Partida(3).encarna('rai'); assert.equal(p.yo.vidaMax, FICHAS.rai.vida); assert.ok(esHeroe(p.yo.tipo)); assert.equal(new Partida(3).yo.vidaMax, FICHAS.guerrero.vida); assert.equal(new Partida(3).heroe, HEROES.guerrero);
});
test('la M encadena los cuatro golpes de escudo y el yunque agrieta el suelo', () => {
  const { p } = duelo(1.3), vistos: string[] = []; let suelo = 0; for (let t = 0; t < 3; t += DT) { p.paso(DT, { ...quieto(), puno: Math.round(t / DT) % 12 === 0 && vistos.length < 4 }); suelo += p.recoge().filter(s => s.tipo === 'suelo').length; const n = p.yo.nombreAtaque; if (n && vistos.at(-1) !== n) vistos.push(n); }
  assert.deepEqual(vistos.slice(0, 4), ['rai_embate', 'rai_canto', 'rai_alzada', 'rai_yunque']); assert.ok(suelo >= 1);
});
test('la J es del arma: corte bajo que entra bajo la guardia y encadena, también si se pulsa a mitad del golpe', () => {
  for (const [quien, bajo, luego] of [['rai', 'rai_siega', 'rai_torbellino'], ['guerrero', 'siega', 'embestida']] as const) {
    const { p, r } = duelo(1.3); p.encarna(quien); Object.assign(p.yo, { x: 0, z: 0, giro: 0 }); Object.assign(r, { estado: 'guardia', t: 0, dura: 9 }); const vistos: string[] = [], s: Suceso[] = [];
    for (let i = 0; i < 1.6 / DT; i++) { p.paso(DT, { ...quieto(), arma: i === 0 || i === Math.round(.5 / DT) }); s.push(...p.recoge()); const n = p.yo.nombreAtaque; if (n && vistos.at(-1) !== n) vistos.push(n); }
    assert.deepEqual(vistos, [bajo, luego]); assert.ok(s.some(x => x.tipo === 'golpe' && x.a === r.id), quien);
  }
});
test('en Rai, J, K y L son de espada y M, coma y punto, de escudo y piernas', () => {
  const h = HEROES.rai.inicia; for (const b of ['ligero', 'fuerte', 'arma'] as const) assert.ok(!ATAQUES[h[b]].golpes.at(-1)!.con, b);
  for (const n of deRaiSon) for (const b of ['puno', 'pie', 'tecnica'] as const) { const s = ATAQUES[n].sigue?.[b]; if (s) assert.ok(ATAQUES[s].golpes.every(g => g.con), `${n} → ${s}`); }
  for (const b of ['puno', 'pie', 'tecnica'] as const) assert.ok(ATAQUES[h[b]].golpes.every(g => g.con), b);
});
test('F salta y cae con el escudo sobre quien tiene delante', () => {
  const { p, r } = duelo(3), s = corre(p, 2.6 /* si acierta, rebota */, t => ({ saltar: t === 0 })); assert.ok(s.some(x => x.tipo === 'golpe' && x.a === r.id)); assert.ok(s.some(x => x.tipo === 'suelo')); assert.equal(p.yo.y, 0);
});
test('la Carga del Águila hace el mismo daño que el otro especial, salta y cae delante de los rivales', () => {
  const T = ESPECIALES.rai, { p, r } = duelo(2.4); assert.deepEqual(T.parte, ESPECIAL.parte); let alto = 0; const clips = new Set<string>(), s: Suceso[] = [];
  for (let t = 0; t < T.carga + (T.cruces + 1) * T.cruce + T.silencio + 3 * T.tanda + .1; t += DT) { p.paso(DT, { ...quieto(), especial: t === 0 }); s.push(...p.recoge()); alto = Math.max(alto, p.yo.y); if (p.yo.nombreAtaque) clips.add(p.yo.nombreAtaque); }
  assert.deepEqual([...clips], ['rai_alas', 'rai_ariete', 'rai_aguila']); assert.ok(alto > 2.5 && alto < 4); assert.equal(s.filter(x => x.tipo === 'estallido').length, 3); assert.equal(s.filter(x => x.tipo === 'suelo').length, 1); assert.ok(r.vida < r.vidaMax);
  corre(p, 1.2); assert.equal(p.yo.y, 0); assert.equal(p.especial, undefined); assert.equal(p.yo.estado, 'libre'); assert.equal(p.yo.vida, p.yo.vidaMax);
});
test('cada golpe tiene su animación, dura lo que dicen las reglas y lleva el giro del escudo', async () => {
  const { scene, animations } = await new GLTFLoader().parseAsync(Uint8Array.from(await readFile(new URL('../../salida/personajes/guerrero.glb', import.meta.url))).buffer, ''), { clips, giros } = deRai(scene, animations), por = new Map(clips.map(c => [c.name, c]));
  for (const n of deRaiSon) { const a = ATAQUES[n], c = por.get(a.clip); assert.ok(c, `${n}: falta ${a.clip}`); assert.ok(c.duration >= a.fin - .02, `${n}: ${c.duration} y pide ${a.fin}`); const g = giros.get(a.clip); assert.ok(g?.length, n); for (let i = 0; i < g.length; i += 4) assert.ok(Math.abs(Math.hypot(g[i], g[i + 1], g[i + 2], g[i + 3]) - 1) < 1e-3, n); }
  for (const c of clips) for (const k of c.tracks) assert.ok(k.values.every(Number.isFinite), `${c.name} ${k.name}`);
});
