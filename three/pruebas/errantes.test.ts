// Ronin, Ren, Kira, la Capitana y los estilos del creador: que cada botón dé lo suyo, que los golpes toquen y que las animaciones aguanten cuadro a cuadro.
import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import { test } from 'node:test';
import { AnimationMixer, Quaternion, Vector3, type AnimationClip, type Object3D } from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { ATAQUES, ESPECIAL, ESPECIALES, FICHAS, FINAL, GESTOS, HEROES, Partida, cuando, type Heroe, type Orden, type Suceso } from '../src/combate/reglas.ts';
import { marciales } from '../src/combate/marcial.ts';
import { deErrante } from '../src/combate/errante-golpes.ts';
import { deKira } from '../src/combate/kira-golpes.ts';
import { deRen } from '../src/combate/ren-golpes.ts';
import { DATOS, ESTILOS, esEstilo, PREFIJO } from '../src/combate/estilos.ts';
import { deEstilo } from '../src/combate/estilos/posturas.ts';
import { deCapitana } from '../src/combate/capitana-golpes.ts';
import { delCreador } from '../herramientas/heroes.mjs';
const DT = 1 / 120, quieto = (): Orden => ({ mx: 0, mz: 0, correr: false, guardia: false });
const TRES: [Heroe, string, string, string, (c: Object3D, a: AnimationClip[]) => { clips: AnimationClip[] }][] = [['errante', 'err_', 'Err_', 'guerrero', deErrante], ['ren', 'ren_', 'Ren_', 'guerrero', deRen], ['kira', 'kir_', 'Kir_', 'duelista', deKira], ['capitana', 'cap_', 'Cap_', '', deCapitana],
  ...ESTILOS.map((e): typeof TRES[number] => { const p = PREFIJO[e] + '_'; return [e, p, p[0].toUpperCase() + p.slice(1), '', (c, a) => deEstilo(e, c, a)]; })];
function corre(p: Partida, s: number, orden: (t: number) => Partial<Orden> = () => ({})) { const todo: Suceso[] = []; for (let i = 0; i < Math.round(s / DT); i++) { p.paso(DT, { ...quieto(), ...orden(i * DT) }); todo.push(...p.recoge()); } return todo; }
function duelo(quien: Heroe, d = 1.4) { const p = new Partida(3).encarna(quien); corre(p, 1.5); const r = p.rivales[0]; Object.assign(p.yo, { x: 0, z: 0, giro: 0 }); Object.assign(r, { x: 0, z: d, giro: Math.PI, espera: 99, puesto: 0, v: 0, vida: 900, vidaMax: 900 }); return { p, r }; }
const alcanza = (quien: Heroe) => { const h = HEROES[quien], vistos = new Set<string>(), cola = [...Object.values(h.inicia), h.embiste, h.arrolla, h.salta, ...h.remate, ...h.replica ? [h.replica] : []]; while (cola.length) { const n = cola.pop()!; if (vistos.has(n)) continue; assert.ok(ATAQUES[n], n); vistos.add(n); cola.push(...Object.values(ATAQUES[n].sigue ?? {})); } return vistos; };

for (const [quien, pre, Pre, cuerpo, crea] of TRES) {
  const nombre = FICHAS[quien].nombre, suyos = Object.keys(ATAQUES).filter(n => n.startsWith(pre)), gestos = [GESTOS[quien].carga, ...GESTOS[quien].pasa, GESTOS[quien].acaba];
  test(`${nombre} pelea solo con sus golpes: J, K y L de arma; M, coma y punto, de cuerpo`, () => {
    const x = alcanza(quien), h = HEROES[quien].inicia, sinArma = esEstilo(quien) && DATOS[quien].manos === 'ninguna'; assert.ok([...x].every(n => n.startsWith(pre))); for (const n of suyos) if (!gestos.includes(n)) assert.ok(x.has(n), `${n} no se puede dar`);
    const mira = (n: string, b: string) => assert.ok(ATAQUES[n].golpes.every(g => !!g.con === (sinArma || ['puno', 'pie', 'tecnica'].includes(b))), `${n} en ${b}`);
    for (const [b, n] of Object.entries(h)) mira(n, b); for (const n of suyos) for (const [b, s] of Object.entries(ATAQUES[n].sigue ?? {})) mira(s!, b);
  });
  test(`${nombre}: cada golpe toca a un rival a su alcance`, () => {
    for (const n of alcanza(quien)) {
      if (HEROES[quien].remate.includes(n) || n === HEROES[quien].salta) continue; const { p, r } = duelo(quien, 1.25), a = ATAQUES[n]; (p as unknown as { empieza(l: unknown, n: string): void }).empieza(p.yo, n); let da = 0;
      for (let i = 0; i < 1.4 / DT; i++) { const d = Math.hypot(r.x - p.yo.x, r.z - p.yo.z); if (d > 1.5) { r.x = p.yo.x + Math.sin(p.yo.giro) * 1.4; r.z = p.yo.z + Math.cos(p.yo.giro) * 1.4; } p.paso(DT, quieto()); da += p.recoge().filter(s => s.tipo === 'golpe' && s.a === r.id).length; }
      assert.ok(da >= 1, `${n} no toca`); assert.ok(da <= a.golpes.length, `${n} toca ${da} veces`);
    }
  });
  test(`${nombre}: con F salta, cae sobre el rival y marca el suelo`, () => { const { p, r } = duelo(quien, 3), s = corre(p, 2.6, t => ({ saltar: t === 0 })); assert.ok(s.some(x => x.tipo === 'golpe' && x.a === r.id)); assert.ok(s.some(x => x.tipo === 'suelo')); assert.equal(p.yo.y, 0); });
  test(`${nombre}: su especial hace el mismo daño que los otros, usa sus gestos y termina en pie`, () => {
    const T = ESPECIALES[quien], { p, r } = duelo(quien, 2.4); assert.deepEqual(T.parte, ESPECIAL.parte); assert.equal(T.dano, ESPECIAL.dano); const clips = new Set<string>(), s: Suceso[] = [], fin = FINAL[quien], grietas = fin === 'frente' || fin === 'raya' ? 0 : fin === 'brinca' ? T.cruces + 1 : esEstilo(quien) && DATOS[quien].especial.surco ? 3 : 1; let alto = 0;      // el hacha parte el suelo en cada golpe; el mandoble, a lo largo de la hoja
    for (let t = 0; t < T.carga + (T.cruces + 1) * T.cruce + T.silencio + 3 * T.tanda + .1; t += DT) { p.paso(DT, { ...quieto(), especial: t === 0 }); s.push(...p.recoge()); if (p.yo.nombreAtaque) clips.add(p.yo.nombreAtaque); alto = Math.max(alto, p.yo.y); }
    assert.deepEqual([...clips], gestos); assert.equal(s.filter(x => x.tipo === 'cruce').length, T.cruces + 1); assert.equal(s.filter(x => x.tipo === 'estallido').length, 3); assert.ok(r.vida < r.vidaMax); assert.equal(s.filter(x => x.tipo === 'suelo').length, grietas);
    assert.equal(alto > 2, fin === 'cae' || fin === 'brinca'); if (FINAL[quien] === 'quieto') assert.ok(Math.hypot(p.yo.x, p.yo.z) < 2.2);
    if (FINAL[quien] === 'frente') assert.ok(Math.hypot(p.yo.x - r.x, p.yo.z - r.z) > 2.5); if (fin === 'raya') assert.ok(p.yo.z > r.z + 2 && Math.abs(p.yo.giro) < .2, 'cruza y se queda de espaldas'); corre(p, 1.4); assert.equal(p.especial, undefined); assert.equal(p.yo.estado, 'libre'); assert.equal(p.yo.y, 0); assert.equal(p.yo.vida, FICHAS[quien].vida);
  });
  if (esEstilo(quien)) test(`${nombre}: su especial es solo suyo y el gesto final da en el instante del estallido`, () => {
    const T = DATOS[quien].especial, a = ATAQUES[GESTOS[quien].acaba]; assert.ok(ESTILOS.every(e => e === quien || DATOS[e].especial.nombre !== T.nombre && DATOS[e].especial.acaba + DATOS[e].especial.cruces !== T.acaba + T.cruces)); assert.equal(T.nombre.length > 0 && !['Mutilación', 'Luna Rota', 'Lluvia de Meteoros', 'Última Formación'].includes(T.nombre), true);
    const estalla = T.cruce + T.silencio, [g] = a.golpes, de = cuando(a.curva, g.desde), hasta = cuando(a.curva, g.hasta); if (T.acaba === 'raya') return;      // la espada ya cortó al pasar: el gesto final es envainar
    if (T.acaba === 'frente') assert.ok(de < estalla - .1, 'la palma sale antes de llegar'); else assert.ok(de < estalla + .02 && estalla < hasta + .14, `golpea de ${de.toFixed(2)} a ${hasta.toFixed(2)} y estalla a ${estalla.toFixed(2)}`);
  });
  test(`${nombre}: sus animaciones duran lo que dicen las reglas, no hunden los pies ni dan tirones`, async () => {
    const { scene, animations } = !cuerpo ? await delCreador('capitana') : await new GLTFLoader().parseAsync(Uint8Array.from(await readFile(new URL(`../../salida/personajes/${cuerpo}.glb`, import.meta.url))).buffer, ''), comunes = [...animations, ...marciales(scene, animations)], { clips } = crea(scene, comunes), por = new Map(clips.map(c => [c.name, c]));
    for (const n of suyos) { const a = ATAQUES[n], c = por.get(a.clip); assert.ok(c, `${n}: falta ${a.clip}`); assert.ok(c.duration >= a.fin - .02, `${n}: ${c.duration} y pide ${a.fin}`); }
    for (const c of clips) for (const k of c.tracks) assert.ok(k.values.every(Number.isFinite), `${c.name} ${k.name}`);
    const mez = new AnimationMixer(scene), v = new Vector3(), fallos = new Map<string, string>();
    for (const c of clips) if (c.name.startsWith(Pre) || c.name === 'Sword_Idle') {
      mez.stopAllAction(); mez.clipAction(c).reset().play(); const antes = new Map<string, Quaternion>();
      for (let f = 0; f / 60 < c.duration - 1e-4; f++) {
        mez.setTime(f / 60); scene.updateMatrixWorld(true); for (const n of ['ball_l', 'ball_r', 'foot_l', 'foot_r']) { const y = scene.getObjectByName(n)!.getWorldPosition(v).y; if (y < -.02) fallos.set(`${c.name} hunde ${n}`, `${y.toFixed(3)} en ${(f / 60).toFixed(2)}`); }
        for (const n of ['thigh_l', 'thigh_r', 'calf_l', 'calf_r', 'foot_l', 'foot_r', 'upperarm_l', 'upperarm_r', 'lowerarm_l', 'lowerarm_r', 'hand_l', 'hand_r', 'spine_02', 'head']) { const q = scene.getObjectByName(n)!.quaternion.clone(), a = antes.get(n); if (a && a.angleTo(q) > 1.05) fallos.set(`${c.name}: ${n} salta`, `${(a.angleTo(q) * 57.3).toFixed(0)}° en ${(f / 60).toFixed(2)}`); antes.set(n, q); }
      }
    }
    assert.deepEqual([...fallos].map(x => x.join(' ')), []);
  });
}
