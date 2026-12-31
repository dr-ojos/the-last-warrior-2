import assert from 'node:assert/strict';
import { test } from 'node:test';
import { ALIVIO, ATAQUES, ESPECIAL, FICHAS, GESTOS, HEROES, PESO, OLEADAS, OLEADAS_CIUDAD, Partida, RADIO, cuando, enCurva, giroCorto, vuelo, type Orden, type Suceso } from '../src/combate/reglas.ts';
import { Distrito } from '../src/combate/distrito.ts';
import { ESTILOS, PREFIJO } from '../src/combate/estilos.ts';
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
test('la voltereta evita el golpe', () => {
  const { p, r } = duelo(1.5); r.quiere = 'tajo'; const s: Suceso[] = []; let cuando = 0; for (let i = 0; i < 240; i++) { p.paso(DT, { ...quieto(), esquivar: !!(r.ataque && r.tClip > .55 && !cuando++) }); s.push(...p.recoge()); } assert.equal(p.yo.vida, p.yo.vidaMax, 'no recibe daño'); assert.ok(s.some(x => x.tipo === 'esquiva' || x.tipo === 'rueda'));
});
test('la guardia sostenida gasta aguante en lugar de vida', () => {
  const { p, r } = duelo(1.5); r.quiere = 'tajo'; const s = corre(p, 2.4, () => ({ guardia: true })); assert.ok(s.some(x => x.tipo === 'bloqueo')); assert.equal(p.yo.vida, p.yo.vidaMax); assert.ok(p.aguante < 100);
});
test('todo ataque rival avisa al menos 0,4 s antes de herir', () => {
  for (const f of Object.values(FICHAS)) for (const [n] of [...f.ataques, ...f.furia?.ataques ?? []]) { const a = ATAQUES[n], s = cuando(a.curva, a.golpes[0].desde); assert.ok(s >= .4, `${n} avisa ${s.toFixed(2)} s`); }
});
test('el tercer tajo derriba y al caído no se le remata', () => {
  const { p, r } = duelo(1.4); r.vida = r.vidaMax = 900; let abajo = 0; for (let t = 0; t < 4 && !abajo; t += DT) { p.paso(DT, { ...quieto(), ligero: Math.round(t / DT) % 12 === 0 }); if (r.estado === 'caido') abajo = r.vida; } assert.ok(abajo, 'cae'); corre(p, .8, t => ({ ligero: t % .1 < DT })); assert.equal(r.vida, abajo); corre(p, 1.2); assert.notEqual(r.estado, 'caido', 'se levanta');
});
test('nadie sale de la arena ni se queda dentro de otro', () => {
  const p = new Partida(9); corre(p, 25, t => ({ mx: Math.sin(t * .7), mz: Math.cos(t * .9), correr: t % 4 < 2, esquivar: t % 1.7 < DT, ligero: t % .5 < DT })); for (const l of [p.yo, ...p.rivales]) { assert.ok(Math.hypot(l.x, l.z) <= RADIO + .1); assert.ok(Number.isFinite(l.x + l.z + l.giro)); }
});
/** un jugador automático que se acerca, pega, esquiva los avisos */
function automata(semilla: number, reflejo = .85) {
  const p = new Partida(semilla), s: Suceso[] = []; let t = 0, dado = 1; const oleadas = new Set<number>(); const esquivado = new Set<string>();
  for (; t < 420 && p.fase !== 'victoria' && p.fase !== 'derrota'; t += DT) {
    const o = quieto(), r = p.vivos().sort((a, b) => Math.hypot(a.x - p.yo.x, a.z - p.yo.z) - Math.hypot(b.x - p.yo.x, b.z - p.yo.z))[0];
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
test('entre oleadas no se elige nada: se recupera parte de la vida, el aliento entero, y entra la siguiente', () => {
  const p = new Partida(4); corre(p, 2); assert.equal(p.oleada, 1); p.yo.vida = 20; p.aguante = 0; for (const r of p.rivales) { r.vida = 0; r.estado = 'muerto'; } corre(p, .1); assert.equal(p.fase, 'descanso');
  let t = 0; for (; p.oleada === 1 && t < 10; t += DT) { p.paso(DT, quieto()); assert.ok(p.yo.vida <= 20 + FICHAS.guerrero.vida * ALIVIO + 1e-6); } assert.ok(t < 3, `espera ${t.toFixed(1)} s`); assert.equal(p.fase, 'lucha'); assert.equal(p.yo.vida, 20 + FICHAS.guerrero.vida * ALIVIO); assert.equal(p.yo.vidaMax, FICHAS.guerrero.vida); assert.equal(p.aguante, p.aguanteMax);
});
test('giroCorto da el camino más corto', () => { assert.ok(Math.abs(giroCorto(Math.PI * 1.5) + Math.PI / 2) < 1e-9); assert.ok(Math.abs(giroCorto(-Math.PI * 1.5) - Math.PI / 2) < 1e-9); });
test('cada golpe se carga despacio, corta de golpe y nunca vuelve atrás', () => {
  for (const [n, a] of Object.entries(ATAQUES)) {
    let antes = -1; for (let t = 0; t < 5; t += DT) { const x = enCurva(a.curva, t); assert.ok(x >= antes, n); antes = x; }
    assert.equal(a.curva[0][1], a.ini, n); assert.ok(Math.abs(a.curva.at(-1)![1] - a.fin) < 1e-9, n);
    if (a.curva.length === 2) { assert.ok(Object.values(GESTOS).some(g => g.acaba === n || g.pasa.includes(n)), `${n}: solo los gestos de un especial van a velocidad fija`); continue; }      // llevan su ritmo en la propia animación
    for (const [i, g] of a.golpes.entries()) { const t = cuando(a.curva, g.desde); if (g.fuego) continue; /* la llama corre sola por el suelo */ if (i && (/^ren_(rueca|replica)$/.test(n) || ESTILOS.some(e => n.startsWith(PREFIJO[e] + '_'))) && cuando(a.curva, a.golpes[i - 1].hasta) > t - .12) continue;      // en las ráfagas de los estilos y de Ren, el golpe anterior es la carga del siguiente
      const corta = (enCurva(a.curva, t + .02) - enCurva(a.curva, t)) / .02, carga = (enCurva(a.curva, t - .05) - enCurva(a.curva, t - .12)) / .07; assert.ok(corta > carga * 1.3, `${n}: corta a ${corta.toFixed(2)} y carga a ${carga.toFixed(2)}`); }
  }
});
test('con un rival fijado se camina de lado sin dejar de mirarlo', () => {
  const { p, r } = duelo(3); p.paso(DT, { ...quieto(), fijar: true }); corre(p, .5, () => ({ mx: 1 })); assert.ok(p.yo.x > .8); assert.ok(Math.abs(giroCorto(Math.atan2(r.x - p.yo.x, r.z - p.yo.z) - p.yo.giro)) < .3);
});

/** levanta la guardia justo antes de cada golpe del rival, volviendo a pulsar cada vez */
function para(p: Partida, r: Partida['yo'], ataque: string, tope = 6) {
  r.quiere = ataque; const s: Suceso[] = [], visto = new Set<string>(); let sigue = 0, empezo = false;
  for (let t = 0; t < tope; t += DT) { const a = r.ataque; if (a) { empezo = true; a.golpes.forEach((g, i) => { const k = `${r.serie}:${i}`; if (g.desde > r.tClip && cuando(a.curva, g.desde) - r.t < .1 && !visto.has(k)) { visto.add(k); sigue = .14; } }); } else if (empezo) break; p.paso(DT, { ...quieto(), guardia: (sigue -= DT) > 0 }); s.push(...p.recoge()); }
  return s;
}
test('se puede parar cada golpe de una serie sin que el rival la corte', () => {
  for (const [tipo, serie] of [['veterano', 'serie'], ['campeon', 'vendaval']] as const) { const { p, r } = duelo(1.5, tipo), s = para(p, r, serie), n = ATAQUES[serie].golpes.length; assert.equal(s.filter(x => x.tipo === 'parada').length, n, serie); assert.equal(p.yo.vida, p.yo.vidaMax, serie); assert.equal(r.estado, tipo === 'veterano' ? 'rendido' : 'libre', serie); }
});
test('una sola parada no rinde a nadie; el recluta cae a la segunda', () => {
  const { p, r } = duelo(1.5); para(p, r, 'tajo'); assert.notEqual(r.estado, 'rendido'); assert.equal(r.temple, 1); corre(p, .3); const s = para(p, r, 'tajo'); assert.ok(s.some(x => x.tipo === 'rendido')); assert.equal(r.estado, 'rendido');
  corre(p, 6); assert.notEqual(r.estado, 'rendido', 'se rehace'); assert.equal(r.temple, 0);
});
test('aporrear la guardia no para los golpes', () => {
  let paradas = 0; for (let k = 0; k < 12; k++) { const { p, r } = duelo(1.5); r.quiere = 'tajo'; paradas += corre(p, 2, t => ({ guardia: Math.round(t / DT + k) % 18 < 9 })).filter(x => x.tipo === 'parada').length; } assert.ok(paradas <= 6, `${paradas} de 12`);
});
test('las series rivales tienen de 2 a 4 golpes, con separaciones desiguales', () => {
  for (const n of ['doblete', 'serie', 'vendaval']) { const a = ATAQUES[n], t = a.golpes.map(g => cuando(a.curva, g.desde)), d = t.slice(1).map((x, i) => x - t[i]); assert.ok(a.golpes.length >= 2 && a.golpes.length <= 4); for (const x of d) assert.ok(x >= .7 && x <= 1.2, `${n}: ${d.map(y => y.toFixed(2))}`); if (d.length > 1) assert.ok(Math.max(...d) - Math.min(...d) > .1, n); }
});
function rinde(tipo: 'recluta' | 'veterano' | 'campeon', x = 0, z = 0) { const { p, r } = duelo(1.5, tipo); Object.assign(p.yo, { x, z }); Object.assign(r, { x, z: z + 1.5, temple: FICHAS[tipo].temple - 1 }); para(p, r, 'tajo'); assert.equal(r.estado, 'rendido'); return { p, r }; }
test('el golpe fuerte remata al rendido en 1,2 a 1,5 s y nadie hiere mientras dura', () => {
  const { p, r } = rinde('veterano'), otro = { ...r, id: 99, tocados: new Set<string>(), estado: 'libre' as const, x: 1.3, z: 0, quiere: 'tajo', vida: 100 }; p.rivales.push(otro); corre(p, .5); p.yo.vida = p.yo.vidaMax; let dura = 0; const s: Suceso[] = [];
  p.paso(DT, { ...quieto(), fuerte: true }); assert.ok(p.remate, 'empieza'); while (p.remate && dura < 4) { p.paso(DT, quieto()); dura += DT; s.push(...p.recoge()); }
  assert.deepEqual(s.filter(x => x.tipo === 'remate').map(x => x.tipo === 'remate' && x.n), [1, 2]); assert.equal(r.estado, 'muerto'); assert.equal(p.yo.vida, p.yo.vidaMax); assert.ok(dura > 1.2 && dura < 1.5, `dura ${dura.toFixed(2)} s`);
});
test('el Campeón aguanta un remate si le queda vida, y no se remata a quien no se ha rendido', () => {
  const { p, r } = rinde('campeon'); corre(p, .5); const antes = r.vida; corre(p, 2, una('fuerte')); assert.notEqual(r.estado, 'muerto'); assert.ok(antes - r.vida >= 150); assert.equal(r.temple, 0);
  const b = duelo(1.4); b.p.paso(DT, { ...quieto(), fuerte: true }); assert.equal(b.p.remate, undefined); assert.equal(b.p.yo.nombreAtaque, 'fuerte1');
});
test('un remate junto al borde no saca a nadie de la arena', () => {
  const { p, r } = rinde('recluta', 0, RADIO - 2); corre(p, .5); for (let t = 0; t < 2; t += DT) { p.paso(DT, { ...quieto(), fuerte: t === 0 }); for (const l of [p.yo, r]) assert.ok(Math.hypot(l.x, l.z) <= RADIO + .01); }
});
test('la pausa crece con el peso del golpe', () => {
  const total = (k: keyof typeof PESO) => PESO[k][0] + PESO[k][1]; assert.equal(total('normal'), .05); assert.equal(total('fuerte'), .12); for (const k of ['rendido', 'remate2', 'ultimo'] as const) assert.ok(total(k) >= .35 && total(k) <= .56, k);
});

/** un rival que lanza el golpe rojo contra un jugador que hace lo que diga `orden` */
function roja(orden: (r: Partida['yo'], falta: number) => Partial<Orden>, tipo: 'veterano' | 'campeon' = 'veterano', s = 2.2) { const { p, r } = duelo(3, tipo); r.quiere = 'rojo'; const todo: Suceso[] = []; for (let i = 0; i < s / DT; i++) { const a = r.ataque; p.paso(DT, { ...quieto(), ...orden(r, a ? cuando(a.curva, a.golpes[0].desde) - r.t : 9) }); todo.push(...p.recoge()); } return { p, r, s: todo }; }
test('el golpe rojo avisa casi un segundo, solo lo usan el Veterano y los jefes, y ni la guardia ni la parada lo frenan', () => {
  assert.ok(cuando(ATAQUES.rojo.curva, ATAQUES.rojo.golpes[0].desde) >= .85); assert.deepEqual(Object.entries(FICHAS).filter(([, f]) => f.ataques.some(([n]) => ATAQUES[n].rojo)).map(([n]) => n), ['veterano', 'campeon', 'kitsune', 'kurogane', 'verdugo']); assert.ok(cuando(ATAQUES.luna.curva, ATAQUES.luna.golpes[0].desde) >= .85);
  for (const orden of [() => ({ guardia: true }), (_: unknown, falta: number) => ({ guardia: falta < .1 })]) { const { p, s } = roja(orden); assert.ok(s.some(x => x.tipo === 'aviso' && x.rojo)); assert.ok(!s.some(x => x.tipo === 'parada' || x.tipo === 'bloqueo')); assert.ok(p.yo.vida < p.yo.vidaMax); }
});
test('esquivar bien el golpe rojo abre al rival; irse antes de tiempo, no', () => {
  for (const tipo of ['veterano', 'campeon'] as const) { let ya = false; const { p, s } = roja((_, falta) => { const si = !ya && falta < .14; ya ||= si; return { esquivar: si, mx: si ? 1 : 0 }; }, tipo); assert.equal(p.yo.vida, p.yo.vidaMax); assert.equal(s.filter(x => x.tipo === 'abierto').length, 1, tipo); assert.ok(s.some(x => x.tipo === 'aturdido'), tipo); }
  let ya = false; const b = roja((_, falta) => { const si = !ya && falta < .8; ya ||= si; return { esquivar: si, mx: si ? 1 : 0, mz: 0 }; }); assert.ok(!b.s.some(x => x.tipo === 'abierto'));
});
test('el golpe rojo no se corta a golpes', () => { const { p, r } = duelo(1.5, 'veterano'); r.vida = r.vidaMax = 900; r.quiere = 'rojo'; let visto = false; for (let t = 0; t < .8; t += DT) { p.paso(DT, { ...quieto(), ligero: Math.round(t / DT) % 12 === 0 }); if (r.nombreAtaque === 'rojo') visto = true; else if (visto) assert.fail(r.estado); } assert.ok(visto && r.vida < 900); });
test('el salto sube, se queda arriba, cae sobre el rival y rebota hacia atrás', () => {
  const { p, r } = duelo(5); r.vida = r.vidaMax = 900; let alto = 0, cerca = 9, toca = 0; const s: Suceso[] = [];
  for (let t = 0; t < 2.4; t += DT) { p.paso(DT, { ...quieto(), saltar: t === 0 }); alto = Math.max(alto, p.yo.y); s.push(...p.recoge()); assert.ok(p.yo.y >= 0); if (s.some(x => x.tipo === 'golpe') && !toca) { toca = t; cerca = Math.hypot(p.yo.x - r.x, p.yo.z - r.z); } }
  assert.ok(alto > 1.9 && alto < 2.3, `sube ${alto.toFixed(2)} m`); assert.ok(toca > .85 && toca < 1.15, `toca a los ${toca.toFixed(2)} s`); assert.ok(cerca < 1.8); assert.ok(p.yo.z < 3, 'rebota'); assert.equal(p.yo.y, 0); assert.equal(p.yo.estado, 'libre'); assert.equal(s.filter(x => x.tipo === 'golpe').length, 1);
  const v = ATAQUES.caida.salto!; assert.equal(vuelo(v, 0).y, 0); assert.equal(vuelo(v, v[3]).y, 0); assert.equal(vuelo(v, v[3]).x, 1);
});
test('correr y golpe fuerte también salta, y sin aguante no se salta', () => {
  const { p } = duelo(11); corre(p, .6, () => ({ mz: 1, correr: true })); p.paso(DT, { mx: 0, mz: 1, correr: true, guardia: false, fuerte: true }); assert.equal(p.yo.nombreAtaque, 'caida');
  const b = duelo(4); b.p.aguante = 20; const s = corre(b.p, .3, t => ({ saltar: t === 0 })); assert.ok(s.some(x => x.tipo === 'cansado')); assert.equal(b.p.yo.estado, 'libre');
});
test('el primer salto suele acertar; si se repite sin parar, los rivales se apartan', () => {
  const primero: number[] = [], luego: number[] = [];
  for (let k = 1; k <= 40; k++) { const p = new Partida(k * 31); corre(p, 1.5); const r = p.rivales[0]; r.vida = r.vidaMax = 1e5; p.yo.vida = p.yo.vidaMax = 1e5; let n = 0, da = 0; const cierra = () => { if (n === 1) primero.push(da); else if (n >= 3) luego.push(da); };
    for (let t = 0; t < 25; t += DT) { const d = Math.hypot(r.x - p.yo.x, r.z - p.yo.z), ve = d < 5 && r.estado !== 'caido'; p.paso(DT, { ...quieto(), saltar: ve }); for (const s of p.recoge()) { if (s.tipo === 'salta') { cierra(); n++; da = 0; } if (s.tipo === 'golpe' && s.de === p.yo.id) da = 1; } } }
  const media = (x: number[]) => x.reduce((a, b) => a + b, 0) / x.length; console.log(`acierta el primero ${media(primero).toFixed(2)}, del tercero en adelante ${media(luego).toFixed(2)}`); assert.ok(media(primero) > .7); assert.ok(media(luego) < media(primero) - .25);
});
test('el suelo solo acusa los golpes en los que la hoja llega a tocarlo', () => {
  const suelos = (orden: (t: number) => Partial<Orden>, dura: number, d = 1.4) => { const { p, r } = duelo(d); r.vida = r.vidaMax = 900; r.espera = 99; const s: Suceso[] = []; for (let t = 0; t < dura; t += DT) { r.espera = 99; r.quiere = undefined; p.paso(DT, { ...quieto(), ...orden(t) }); s.push(...p.recoge()); } return { golpes: s.filter(x => x.tipo === 'golpe').length, suelo: s.filter(x => x.tipo === 'suelo'), p }; };
  const ligeros = suelos(t => ({ ligero: Math.round(t / DT) % 12 === 0 && t < .9 }), 2); assert.ok(ligeros.golpes >= 1); assert.equal(ligeros.suelo.length, 0, 'los tajos rápidos no marcan');
  const uno = suelos(t => ({ fuerte: t < DT }), 1.5); assert.ok(uno.golpes >= 1); assert.equal(uno.suelo.length, 0, 'un golpe fuerte en el cuerpo tampoco');
  const cae = suelos(t => ({ saltar: t < DT }), 2.5, 4); assert.equal(cae.suelo.length, 1, 'la caída marca una vez'); const c = cae.suelo[0]; assert.ok(c.tipo === 'suelo' && c.fuerza > 1 && Math.hypot(c.x, c.z) < RADIO + 2);
  const libre = suelos(t => ({ fuerte: Math.round(t / DT) % 12 === 0 && t < 1.8 }), 3.4, 9); assert.equal(libre.suelo.length, 1, 'el tercer golpe fuerte marca aunque no haya nadie');
});

const MARCIAL = Object.entries(ATAQUES).filter(([, a]) => a.golpes[0].con && !a.salto && a.coste > 0);      // ni los saltos, que buscan su sitio al despegar, ni los del especial y el remate, que no hieren por sí mismos
test('puños y patadas se encadenan en orden, y la técnica depende del golpe anterior', () => {
  const serie = (boton: 'puno' | 'pie', n: number) => { const { p } = duelo(1.2, 'campeon'); const vistos = new Set<string>(); for (let i = 0; i < 2.6 / DT; i++) { p.paso(DT, { ...quieto(), [boton]: i % 12 === 0 }); if (p.yo.nombreAtaque) vistos.add(p.yo.nombreAtaque); } return [...vistos].slice(0, n); };
  assert.deepEqual(serie('puno', 4), ['puno1', 'puno2', 'puno3', 'puno4']); assert.deepEqual(serie('pie', 3), ['pie1', 'pie2', 'pie3']);
  const tecnica = (antes?: 'puno' | 'pie') => { const { p } = duelo(1.2, 'campeon'); if (antes) { corre(p, .2, t => ({ [antes]: t === 0 })); } let nombre = ''; for (let i = 0; i < 90; i++) { p.paso(DT, { ...quieto(), tecnica: i === 0 }); nombre = p.yo.nombreAtaque ?? nombre; } return nombre; };
  assert.equal(tecnica(), 'tornado'); assert.equal(tecnica('puno'), 'dragon'); assert.equal(tecnica('pie'), 'barrido');
});
test('corriendo, la patada es voladora y cruza el hueco', () => {
  const { p, r } = duelo(6.5); let nombre = ''; corre(p, .5, () => ({ mz: 1, correr: true })); const z = p.yo.z; const s: Suceso[] = []; for (let i = 0; i < 140; i++) { p.paso(DT, { ...quieto(), mz: 1, correr: true, pie: i === 0 }); s.push(...p.recoge()); if (i === 5) nombre = p.yo.nombreAtaque!; }
  assert.equal(nombre, 'voladora'); assert.ok(p.yo.z - z > 1.5); assert.ok(s.some(x => x.tipo === 'golpe' && x.a === r.id)); assert.ok(s.some(x => x.tipo === 'salta')); assert.ok(s.some(x => x.tipo === 'cae'));
});
test('cada golpe del cuerpo hiere una vez a quien tiene delante', () => {
  for (const [n] of MARCIAL) { const { p, r } = duelo(1.2); r.vida = r.vidaMax = 900; (p as unknown as { empieza(l: unknown, n: string): void }).empieza(p.yo, n); const s = corre(p, 1.4); assert.equal(s.filter(x => x.tipo === 'golpe' && x.a === r.id).length, ATAQUES[n].golpes.length, n); }      // una vez por golpe: dos de Rai llevan escudo y después espada
});
test('el barrido entra por debajo de la guardia y el puño no', () => {
  const prueba = (n: string) => { const { p, r } = duelo(1.2, 'veterano'); Object.assign(r, { estado: 'guardia', t: 0, dura: 9 }); (p as unknown as { empieza(l: unknown, n: string): void }).empieza(p.yo, n); return corre(p, .6).map(s => s.tipo); };
  assert.ok(prueba('puno1').includes('bloqueo')); const b = prueba('barrido'); assert.ok(b.includes('golpe')); assert.ok(!b.includes('bloqueo'));
});

// ------------------------------------------------------------------ Kitsune, el jefe de la última oleada
function zorro(d = 3) { const { p, r } = duelo(d, 'campeon'); Object.assign(r, { tipo: 'kitsune', vida: FICHAS.kitsune.vida, vidaMax: FICHAS.kitsune.vida }); return { p, r }; }
test('Kitsune cierra la arena, a solas, y antes se recupera toda la vida', () => {
  assert.deepEqual(OLEADAS.at(-1), ['kitsune']); const p = new Partida(5); corre(p, 1.5); p.oleada = OLEADAS.length - 1; p.yo.vida = 10; for (const r of p.rivales) { r.vida = 0; r.estado = 'muerto'; } corre(p, 3);
  assert.equal(p.oleada, OLEADAS.length); assert.deepEqual(p.vivos().map(r => r.tipo), ['kitsune']); assert.equal(p.yo.vida, p.yo.vidaMax);
});
test('Kitsune se enfurece una sola vez, a media vida, y ningún golpe suyo hiere más de lo anunciado', () => {
  const { p, r } = zorro(1.4); r.vida = r.vidaMax / 2 + 5; const s = corre(p, 3, t => ({ ligero: Math.round(t / DT) % 12 === 0 })); assert.ok(r.furia); assert.equal(s.filter(x => x.tipo === 'furia').length, 1); r.vida = 40; corre(p, .5); assert.equal(corre(p, .5, una('ligero')).filter(x => x.tipo === 'furia').length, 0);
  for (const [n] of [...FICHAS.kitsune.ataques, ...FICHAS.kitsune.furia!.ataques]) { const b = zorro(2); b.r.quiere = n; b.p.yo.vida = b.p.yo.vidaMax = 900; const g: Suceso[] = []; for (let i = 0, ya = false; i < 5 / DT; i++) { b.p.paso(DT, quieto()); g.push(...b.p.recoge().filter(x => x.tipo === 'golpe')); if (b.r.ataque) ya = true; else if (ya) break; } assert.ok(g.length >= 1 && g.length <= ATAQUES[n].golpes.length, `${n}: ${g.length}`); }
});
test('Kitsune salta de lejos sobre el jugador, no le hace rodar solo, y se puede parar o esquivar', () => {
  const salta = (orden: (falta: number) => Partial<Orden>) => { const { p, r } = zorro(6.4); r.quiere = 'acecho'; let alto = 0; const s: Suceso[] = []; for (let i = 0; i < 2.2 / DT; i++) { const a = r.ataque; p.paso(DT, { ...quieto(), ...orden(a ? cuando(a.curva, a.golpes[0].desde) - r.t : 9) }); alto = Math.max(alto, r.y); s.push(...p.recoge()); } return { p, r, s, alto }; };
  const a = salta(() => ({})); assert.ok(a.alto > 2.2 && a.alto < 2.7); assert.ok(a.s.some(x => x.tipo === 'golpe' && x.a === a.p.yo.id)); assert.ok(!a.s.some(x => x.tipo === 'rueda')); assert.deepEqual(a.s.filter(x => x.tipo === 'salta' || x.tipo === 'cae').map(x => x.tipo), ['salta', 'cae']); assert.equal(a.r.y, 0);
  const b = salta(f => ({ guardia: f < .1 })); assert.ok(b.s.some(x => x.tipo === 'parada')); assert.equal(b.p.yo.vida, b.p.yo.vidaMax);
  let ya = false; const c = salta(f => { const si = !ya && f < .14; ya ||= si; return { esquivar: si, mx: si ? 1 : 0 }; }); assert.equal(c.p.yo.vida, c.p.yo.vidaMax);
});
test('Kitsune aguanta un remate, y su media luna roja solo se libra esquivando', () => {
  const { p, r } = zorro(1.5); r.temple = FICHAS.kitsune.temple - 1; para(p, r, 'danza', 1.1); assert.equal(r.estado, 'rendido'); corre(p, .5); const antes = r.vida; corre(p, 2.4, una('fuerte')); assert.notEqual(r.estado, 'muerto'); assert.ok(antes - r.vida >= 150);
  const b = zorro(2.4); b.r.quiere = 'luna'; assert.ok(corre(b.p, 2, () => ({ guardia: true })).some(x => x.tipo === 'golpe' && x.a === b.p.yo.id));
  const c = zorro(2.4); c.r.quiere = 'luna'; let ya = false; const s: Suceso[] = []; for (let i = 0; i < 2.4 / DT; i++) { const a = c.r.ataque, si = !ya && !!a && cuando(a.curva, a.golpes[0].desde) - c.r.t < .14; ya ||= si; c.p.paso(DT, { ...quieto(), esquivar: si, mx: si ? 1 : 0 }); s.push(...c.p.recoge()); } assert.equal(c.p.yo.vida, c.p.yo.vidaMax); assert.ok(s.some(x => x.tipo === 'abierto'));
});

// ------------------------------------------------------------------ Kurogane, el jefe de la explanada de la ciudad
function acero(d = 3) { const { p, r } = duelo(d, 'campeon'); Object.assign(r, { tipo: 'kurogane', vida: FICHAS.kurogane.vida, vidaMax: FICHAS.kurogane.vida }); return { p, r }; }
test('Kurogane cierra la explanada de la ciudad, a solas, y Kitsune sigue en la arena', () => {
  assert.deepEqual(OLEADAS_CIUDAD.at(-1), ['kurogane']); assert.deepEqual(OLEADAS_CIUDAD.slice(0, -1), OLEADAS.slice(0, -1)); assert.equal(new Partida(1).oleadas, OLEADAS);
  const p = new Distrito(5); assert.equal(p.oleadas, OLEADAS_CIUDAD); p.enCalle = false; p.yo.x = 0; p.yo.z = 4; corre(p, 1.5); assert.equal(p.oleada, 1); p.oleada = OLEADAS_CIUDAD.length - 1; p.yo.vida = 10; for (const r of p.rivales) { r.vida = 0; r.estado = 'muerto'; } corre(p, 3);
  assert.deepEqual(p.vivos().map(r => r.tipo), ['kurogane']); assert.equal(p.yo.vida, p.yo.vidaMax); for (const r of p.rivales) { r.vida = 0; r.estado = 'muerto'; } corre(p, 3); assert.equal(p.fase, 'victoria');
});
test('Kurogane avisa cada golpe, da los que anuncia y se enfurece una vez', () => {
  for (const [n] of [...FICHAS.kurogane.ataques, ...FICHAS.kurogane.furia!.ataques]) {
    const a = ATAQUES[n]; assert.ok(cuando(a.curva, a.golpes[0].desde) >= (a.rojo ? .85 : .4), n);
    const { p, r } = acero(2); r.quiere = n; p.yo.vida = p.yo.vidaMax = 900; const g: Suceso[] = []; for (let i = 0, ya = false; i < 5 / DT; i++) { p.paso(DT, quieto()); g.push(...p.recoge().filter(x => x.tipo === 'golpe')); if (r.ataque) ya = true; else if (ya) break; } assert.ok(g.length >= 1 && g.length <= a.golpes.length, `${n}: ${g.length}`);
  }
  const { p, r } = acero(1.4); r.vida = r.vidaMax / 2 + 5; assert.equal(corre(p, 3, t => ({ ligero: Math.round(t / DT) % 12 === 0 })).filter(x => x.tipo === 'furia').length, 1); assert.ok(r.furia);
});
test('la carga y la patada de Kurogane se paran; su golpe rojo solo se esquiva', () => {
  const prueba = (n: string, orden: (falta: number) => Partial<Orden>) => { const { p, r } = acero(2.4); r.quiere = n; const s: Suceso[] = []; for (let i = 0; i < 2.6 / DT; i++) { const a = r.ataque; p.paso(DT, { ...quieto(), ...orden(a ? cuando(a.curva, a.golpes[0].desde) - r.t : 9) }); s.push(...p.recoge()); } return { p, s }; };
  for (const n of ['ariete', 'coz']) assert.ok(prueba(n, f => ({ guardia: f < .1 })).s.some(x => x.tipo === 'parada'), n);
  assert.ok(prueba('yunque', () => ({ guardia: true })).s.some(x => x.tipo === 'golpe')); let ya = false; const b = prueba('yunque', f => { const si = !ya && f < .14; ya ||= si; return { esquivar: si, mx: si ? 1 : 0 }; }); assert.equal(b.p.yo.vida, b.p.yo.vidaMax); assert.ok(b.s.some(x => x.tipo === 'abierto'));
});

// ------------------------------------------------------------------ El Verdugo, que solo sale en su duelo de prueba
function mazo(d = 3) { const { p, r } = duelo(d, 'campeon'); Object.assign(r, { tipo: 'verdugo', vida: FICHAS.verdugo.vida, vidaMax: FICHAS.verdugo.vida }); return { p, r }; }
test('el Verdugo no está en ninguna oleada, y sus golpes avisan y apuntan a tiempo', () => {
  assert.ok(![...OLEADAS, ...OLEADAS_CIUDAD].flat().includes('verdugo')); const f = FICHAS.verdugo;
  for (const n of new Set([...f.ataques, ...f.furia!.ataques].map(([x]) => x).concat(f.furia!.ruge!))) {
    const a = ATAQUES[n]; assert.ok(cuando(a.curva, a.golpes[0].desde) >= (a.rojo ? .85 : .4), n); for (const [t] of [a.suelo, ...a.suelos ?? []].filter(x => !!x)) assert.ok(a.golpes.some(g => t >= g.desde - .02 && t <= g.hasta + .02), `${n}: el suelo se abre cuando pega`);
  }
});
test('la llama del Verdugo corre en línea: alcanza a quien está enfrente y no a quien se aparta', () => {
  const prueba = (lado: number) => { const { p, r } = mazo(3); r.quiere = 'ver_juicio'; let ya = false; const s: Suceso[] = []; for (let i = 0; i < 3 / DT; i++) { if (r.ataque && !ya && r.tClip > .95) { ya = true; const a = r.giro + lado; Object.assign(p.yo, { x: r.x + Math.sin(a) * 4.9, z: r.z + Math.cos(a) * 4.9 }); } p.paso(DT, quieto()); s.push(...p.recoge()); } return s.filter(x => x.tipo === 'golpe').length; };
  assert.ok(prueba(0) > 0); assert.equal(prueba(.6), 0);
});
test('la fragua abre el suelo tres veces y el rugido suena una sola vez, al pasar de media vida', () => {
  const { p, r } = mazo(2.2); r.furia = r.rugio = true; r.quiere = 'ver_fragua'; assert.equal(corre(p, 3.2).filter(s => s.tipo === 'suelo').length >= 3, true);
  const b = mazo(3); b.r.vida = b.r.vidaMax / 2 - 5; b.r.furia = true; b.r.espera = 0; let ruge = 0, antes = ''; for (let i = 0; i < 9 / DT; i++) { b.p.yo.vida = b.p.yo.vidaMax; b.p.paso(DT, quieto()); b.p.recoge(); const n = b.r.estado === 'ataque' ? b.r.nombreAtaque! : ''; if (n === 'ver_rugido' && antes !== n) ruge++; antes = n; } assert.equal(ruge, 1);
});

// ---------------------------------------------------------------- el especial (Ñ)
const TODO = ESPECIAL.carga + (ESPECIAL.cruces + 1) * ESPECIAL.cruce + ESPECIAL.silencio + 3 * ESPECIAL.tanda + ESPECIAL.cola, enie = (t: number) => ({ especial: t === 0 });
test('el especial cruza a los rivales y todo el daño llega a la vez, al estallar', () => {
  const { p, r } = duelo(3, 'campeon'); const antes = corre(p, ESPECIAL.carga + .95, enie); assert.equal(antes.filter(s => s.tipo === 'cruce').length, ESPECIAL.cruces + 1); assert.equal(r.vida, r.vidaMax); assert.equal(p.espiritu, 0);
  const luego = corre(p, 2.4); assert.equal(luego.filter(s => s.tipo === 'estallido').length, 3); assert.equal(r.vidaMax - r.vida, luego.reduce((n, s) => n + (s.tipo === 'golpe' && s.a === r.id ? s.dano : 0), 0)); assert.ok(Math.abs(r.vidaMax - r.vida - ESPECIAL.jefe) <= 2); assert.equal(p.especial, undefined);
});
test('el especial tumba a reclutas y veteranos, y los deja a la espalda del guerrero', () => {
  for (const tipo of ['recluta', 'veterano'] as const) { const { p, r } = duelo(2, tipo); corre(p, ESPECIAL.carga + 1.2, enie); assert.ok(Math.abs(giroCorto(Math.atan2(r.x - p.yo.x, r.z - p.yo.z) - p.yo.giro)) > 2.4); assert.ok(Math.hypot(r.x - p.yo.x, r.z - p.yo.z) > 2.5); corre(p, 2); assert.equal(r.estado, 'muerto'); }
});
test('durante el especial nadie hiere al guerrero y los rivales apenas se mueven', () => {
  const { p, r } = duelo(1.5, 'campeon'); Object.assign(r, { espera: 0, quiere: 'serie' }); corre(p, .1); assert.equal(r.estado, 'ataque'); const x = r.tClip, vida = p.yo.vida; corre(p, 2, enie); assert.ok(r.tClip - x < .1); corre(p, .3); assert.equal(p.yo.vida, vida);
});
test('sin la barra llena o sin rivales cerca el especial no sale ni se gasta', () => {
  const a = duelo(2); a.p.espiritu = 99; assert.ok(corre(a.p, .1, enie).some(s => s.tipo === 'negado' && s.motivo === 'espiritu')); assert.equal(a.p.especial, undefined);
  const b = duelo(ESPECIAL.alcance + 2); assert.ok(corre(b.p, .1, enie).some(s => s.tipo === 'negado' && s.motivo === 'rival')); assert.ok(b.p.espiritu === ESPECIAL.lleno);
});
test('la barra del especial sube al herir, y vuelve a servir al llenarse', () => {
  const { p, r } = duelo(1.4); p.espiritu = 0; corre(p, .5, una('ligero')); assert.ok(Math.abs(p.espiritu - (r.vidaMax - r.vida) * ESPECIAL.porDano) < 1e-6 && p.espiritu > 1); p.gana(500); assert.equal(p.espiritu, ESPECIAL.lleno); corre(p, .05, enie); assert.ok(p.especial);
});
test('el especial corta un tajo propio, y al borde de la arena nadie se sale', () => {
  const { p, r } = duelo(1.4, 'campeon'); corre(p, .2, una('ligero')); assert.equal(p.yo.estado, 'ataque'); Object.assign(p.yo, { x: RADIO - 1.5, z: 0 }); Object.assign(r, { x: RADIO - .2, z: 0 });
  for (let t = 0; t < TODO; t += DT) { p.paso(DT, { ...quieto(), especial: t === 0 }); assert.ok(Math.hypot(p.yo.x, p.yo.z) <= RADIO + 1e-6); if (t > ESPECIAL.carga + .8 && t < ESPECIAL.carga + 1) assert.ok(Math.hypot(r.x - p.yo.x, r.z - p.yo.z) > 2.5); }
  corre(p, .5); assert.equal(p.especial, undefined); corre(p, .6, () => ({ mz: 1 })); assert.equal(p.yo.estado, 'libre');
});

test('el remate se completa con todos los héroes, caiga donde caiga el reloj', () => {
  for (const h of Object.keys(HEROES) as (keyof typeof HEROES)[]) for (const paso of [DT, DT * .93, DT * .71]) {
    const p = new Partida(3).encarna(h); for (let i = 0; i < 240; i++) p.paso(DT, quieto());
    const r = p.rivales[0]; Object.assign(r, { x: p.yo.x + .3, z: p.yo.z + 1.2, estado: 'rendido', t: 0, dura: 3 });
    p.paso(paso, { ...quieto(), fuerte: true }); assert.ok(p.remate, h); for (let i = 0; i < 420; i++) p.paso(paso, quieto()); assert.equal(p.bajas, 1, `${h}: el rival sobrevive al remate`);
  }
});
