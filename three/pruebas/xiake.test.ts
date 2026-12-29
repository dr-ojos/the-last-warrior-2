import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import { test } from 'node:test';
import { AnimationMixer, Quaternion, Vector3 } from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { ATAQUES, ESPECIAL, ESPECIALES, FICHAS, GESTOS, HEROES, Partida, type Orden, type Suceso } from '../src/combate/reglas.ts';
import { deXiake } from '../src/combate/xiake-golpes.ts';
const DT = 1 / 120, quieto = (): Orden => ({ mx: 0, mz: 0, correr: false, guardia: false });
function corre(p: Partida, s: number, orden: (t: number) => Partial<Orden> = () => ({})) { const todo: Suceso[] = []; for (let i = 0; i < Math.round(s / DT); i++) { p.paso(DT, { ...quieto(), ...orden(i * DT) }); todo.push(...p.recoge()); } return todo; }
function duelo(d = 1.4) { const p = new Partida(3).encarna('xiake'); corre(p, 1.5); const r = p.rivales[0]; Object.assign(p.yo, { x: 0, z: 0, giro: 0 }); Object.assign(r, { x: 0, z: d, giro: Math.PI, espera: 99, puesto: 0, v: 0, vida: 900, vidaMax: 900 }); return { p, r }; }
const suyos = Object.keys(ATAQUES).filter(n => n.startsWith('xia_')), gestos = [GESTOS.xiake.carga, ...GESTOS.xiake.pasa, GESTOS.xiake.acaba];

test('Xiake pelea solo con sus golpes, y todos se pueden dar', () => {
  const alcanza = (quien: keyof typeof HEROES) => { const h = HEROES[quien], vistos = new Set<string>(), cola = [...Object.values(h.inicia), h.embiste, h.arrolla, h.salta, ...h.remate]; while (cola.length) { const n = cola.pop()!; if (vistos.has(n)) continue; assert.ok(ATAQUES[n], n); vistos.add(n); cola.push(...Object.values(ATAQUES[n].sigue ?? {})); } return vistos; };
  const x = alcanza('xiake'); assert.ok([...x].every(n => n.startsWith('xia_'))); for (const n of suyos) if (!gestos.includes(n)) assert.ok(x.has(n), `${n} no se puede dar`);
  for (const otro of ['guerrero', 'rai'] as const) assert.ok([...alcanza(otro)].every(n => !n.startsWith('xia_')), otro);
});
test('en Xiake, J, K y L son de katana y M, coma y punto, de palmas y piernas', () => {
  const h = HEROES.xiake.inicia; for (const b of ['ligero', 'fuerte', 'arma'] as const) assert.ok(ATAQUES[h[b]].golpes.every(g => !g.con), b); for (const b of ['puno', 'pie', 'tecnica'] as const) assert.ok(ATAQUES[h[b]].golpes.every(g => g.con), b);
  for (const n of suyos) for (const b of ['puno', 'pie', 'tecnica'] as const) { const s = ATAQUES[n].sigue?.[b]; if (s) assert.ok(ATAQUES[s].golpes.every(g => g.con), `${n} → ${s}`); }
});
test('cada botón encadena su serie y toca al rival', () => {
  for (const [boton, serie] of [['ligero', ['xia_nube', 'xia_rio', 'xia_garza']], ['fuerte', ['xia_luna', 'xia_remolino', 'xia_cascada']], ['arma', ['xia_junco', 'xia_rafaga']], ['puno', ['xia_palma', 'xia_manga', 'xia_marea']], ['pie', ['xia_grulla', 'xia_abanico']], ['tecnica', ['xia_escalera']]] as [keyof Orden, string[]][]) {
    const { p, r } = duelo(1.25), vistos: string[] = [], dio = new Set<string>(); for (let i = 0; i < 4 / DT; i++) { p.aguante = p.aguanteMax; if (r.estado === 'caido') { r.estado = 'libre'; r.t = 0; } if (p.yo.nombreAtaque && Math.hypot(r.x - p.yo.x, r.z - p.yo.z) > 1.4) { r.x = p.yo.x + Math.sin(p.yo.giro) * 1.3; r.z = p.yo.z + Math.cos(p.yo.giro) * 1.3; } p.paso(DT, { ...quieto(), [boton]: i % 12 === 0 && vistos.length < serie.length }); const n = p.yo.nombreAtaque; if (n && vistos.at(-1) !== n) vistos.push(n); for (const s of p.recoge()) if (s.tipo === 'golpe' && s.a === r.id) dio.add(n!); }
    assert.deepEqual(vistos.slice(0, serie.length), serie, boton); for (const n of serie) assert.ok(dio.has(n), `${n} no toca`);
  }
});
test('F salta y cae con la katana de punta', () => {
  const { p, r } = duelo(3), s = corre(p, 2.6, t => ({ saltar: t === 0 })); assert.ok(s.some(x => x.tipo === 'golpe' && x.a === r.id)); assert.ok(s.some(x => x.tipo === 'suelo')); assert.equal(p.yo.y, 0);
});
test('Mil Espadas hace el mismo daño que los otros especiales sin moverlo apenas del sitio, y agrieta el suelo una vez', () => {
  const T = ESPECIALES.xiake, { p, r } = duelo(2.4); assert.deepEqual(T.parte, ESPECIAL.parte); assert.equal(T.dano, ESPECIAL.dano); const clips = new Set<string>(), s: Suceso[] = [];
  for (let t = 0; t < T.carga + (T.cruces + 1) * T.cruce + T.silencio + 3 * T.tanda + .1; t += DT) { p.paso(DT, { ...quieto(), especial: t === 0 }); s.push(...p.recoge()); if (p.yo.nombreAtaque) clips.add(p.yo.nombreAtaque); assert.equal(p.yo.y, 0); }
  assert.deepEqual([...clips], gestos); assert.ok(Math.hypot(p.yo.x, p.yo.z) < 2.2); assert.equal(s.filter(x => x.tipo === 'cruce').length, T.cruces + 1); assert.equal(s.filter(x => x.tipo === 'estallido').length, 3); assert.equal(s.filter(x => x.tipo === 'suelo').length, 1); assert.ok(r.vida < r.vidaMax);
  corre(p, 1.4); assert.equal(p.especial, undefined); assert.equal(p.yo.estado, 'libre'); assert.equal(p.yo.vida, FICHAS.xiake.vida);
});
test('sus animaciones duran lo que dicen las reglas, no llevan números rotos, ni hunden los pies, ni dan tirones', async () => {
  const { scene, animations } = await new GLTFLoader().parseAsync(Uint8Array.from(await readFile(new URL('../../salida/personajes/guerrero.glb', import.meta.url))).buffer, ''), { marciales } = await import('../src/combate/marcial.ts'), comunes = [...animations, ...marciales(scene, animations)], { clips } = deXiake(scene, comunes), por = new Map(clips.map(c => [c.name, c]));
  for (const n of suyos) { const a = ATAQUES[n], c = por.get(a.clip); assert.ok(c, `${n}: falta ${a.clip}`); assert.ok(c.duration >= a.fin - .02, `${n}: ${c.duration} y pide ${a.fin}`); }
  for (const c of clips) for (const k of c.tracks) assert.ok(k.values.every(Number.isFinite), `${c.name} ${k.name}`);
  const mez = new AnimationMixer(scene), v = new Vector3(), fallos: string[] = [];
  for (const c of clips) if (c.name.startsWith('Xia_') || c.name === 'Sword_Idle') {
    mez.stopAllAction(); mez.clipAction(c).reset().play(); const antes = new Map<string, Quaternion>();
    for (let f = 0; f / 60 < c.duration - 1e-4; f++) {
      mez.setTime(f / 60); scene.updateMatrixWorld(true); for (const n of ['ball_l', 'ball_r', 'foot_l', 'foot_r']) { const y = scene.getObjectByName(n)!.getWorldPosition(v).y; if (y < -.02) fallos.push(`${c.name} hunde ${n} ${y.toFixed(3)} en ${(f / 60).toFixed(2)}`); }
      for (const n of ['thigh_l', 'thigh_r', 'calf_l', 'calf_r', 'foot_l', 'foot_r', 'upperarm_l', 'upperarm_r', 'lowerarm_l', 'lowerarm_r', 'hand_l', 'hand_r', 'spine_02', 'head']) { const q = scene.getObjectByName(n)!.quaternion.clone(), a = antes.get(n); if (a && a.angleTo(q) > 1.05) fallos.push(`${c.name}: ${n} salta ${(a.angleTo(q) * 57.3).toFixed(0)}° en ${(f / 60).toFixed(2)}`); antes.set(n, q); }
    }
  }
  assert.deepEqual(fallos, []);
});
