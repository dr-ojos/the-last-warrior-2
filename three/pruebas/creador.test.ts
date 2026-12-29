import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { existsSync, readdirSync, readFileSync, realpathSync } from 'node:fs';
import { resolve } from 'node:path';
import { test } from 'node:test';
import { colorDe, GRUPO, HAY, lee, limpia, LISTA_SITIOS, LUCHAS, RESERVADOS, sitioDe, TRAJES } from '../src/creador/ficha.ts';
import { mezcla } from '../src/creador/mezcla.ts';
import { DATOS, ESTILOS } from '../src/combate/estilos.ts';

const raiz = resolve(import.meta.dirname, '../..'), json = (r: string) => JSON.parse(readFileSync(resolve(raiz, r), 'utf8'));
const indice = json('salida/web/piezas/indice.json') as Record<string, Record<string, string>>;

test('cada pieza tiene sitio y cada material su grupo de color', () => {
  assert.deepEqual(Object.keys(indice), TRAJES);
  for (const [t, piezas] of Object.entries(indice)) for (const [p, materiales] of Object.entries(piezas)) {
    assert.ok(sitioDe(p), `${t}: «${p}» no tiene sitio en catalogo.json`);
    for (const m of materiales.split(' ')) assert.ok(GRUPO[m], `${t}: «${m}» de «${p}» no tiene grupo en catalogo.json`);
  }
  for (const s of LISTA_SITIOS) assert.ok(HAY[s].length, `no hay ninguna pieza para «${s}»`);
});

test('están los modelos que usan la página y Blender', () => {
  for (const t of TRAJES) { assert.ok(existsSync(resolve(raiz, `salida/web/piezas/${t}.glb`)), t); }
  assert.ok(existsSync(resolve(raiz, 'salida/web/maniqui.glb')));
});

test('la página y Blender mezclan el cuerpo igual', () => {
  const cuerpos = [{ sexo: 'hombre', altura: .6, musculo: .85, peso: .5, edad: .5 }, { sexo: 'mujer', altura: .3, musculo: .2, peso: .9, edad: .8, hombros: .4, nariz: -.7 }, { sexo: 'hombre', altura: .9, musculo: 1, peso: .1, edad: 1, menton: 1, cintura: -1 }] as const;
  const suyo = JSON.parse(execFileSync('python3', ['-c', `
import ast, json, sys
arbol = ast.parse(open('blender/scripts/maniqui_base.py', encoding='utf-8').read()); quiero = {'POR_DEFECTO', '_dos', 'DETALLES', 'tercios', 'mezcla'}
arbol.body = [n for n in arbol.body if getattr(n, 'name', None) in quiero or isinstance(n, ast.Assign) and any(getattr(t, 'id', None) in quiero for t in n.targets)]
e = {}; exec(compile(arbol, 'maniqui_base', 'exec'), e); print(json.dumps([e['mezcla'](q) for q in json.loads(sys.argv[1])]))`, JSON.stringify(cuerpos)], { cwd: raiz, encoding: 'utf8' })) as Record<string, number>[];
  cuerpos.forEach((c, i) => {
    const mio = Object.fromEntries(Object.entries(mezcla(c)).filter(x => x[1]));
    assert.deepEqual(Object.keys(mio).sort(), Object.keys(suyo[i]).sort());
    for (const k in mio) assert.ok(Math.abs((mio as Record<string, number>)[k] - suyo[i][k]) < 1e-9, k);
  });
});

test('el color más concreto manda sobre el general', () => {
  const f = { colores: { metal: '#111111' }, tonos: { placa: '#222222', 'torso.metal': '#333333', 'torso.placa': '#444444' } };
  assert.equal(colorDe(f, 'torso', 'placa'), '#444444'); assert.equal(colorDe(f, 'torso', 'mecanismo'), '#333333');
  assert.equal(colorDe(f, 'pies', 'placa'), '#222222'); assert.equal(colorDe(f, 'pies', 'mecanismo'), '#111111'); assert.equal(colorDe(f, 'pies', 'tela'), undefined);
});

test('una ficha de fuera se queda con lo que vale', () => {
  const f = lee({ nombre: 'X', cuerpo: { sexo: 'mujer', altura: 9, nariz: -4, raro: 1 }, piezas: { torso: 'ronin', capa: 'ronin', nada: 'rai' }, colores: { metal: 'rojo' }, tonos: { 'torso.placa': '#aabbcc', 'torso.nada': '#aabbcc', placa: 'azul' }, arma: 'tridente' });
  assert.deepEqual([f.cuerpo.altura, f.cuerpo.nariz], [.9, -1]); assert.deepEqual(f.piezas, { torso: 'ronin' }); assert.equal(f.colores.metal, undefined); assert.deepEqual(f.tonos, { 'torso.placa': '#aabbcc' }); assert.notEqual(f.arma, 'tridente');
  assert.throws(() => lee(null)); assert.equal(limpia('Ñandú del Río'), 'nandu_del_rio');
  for (const n of ['guerrero', 'guerrera', ...TRAJES]) assert.ok(RESERVADOS.has(n), n);
});

test('el tamaño del casco vuelve a su margen y el normal no se guarda', () => {
  const con = (casco: unknown) => lee({ cuerpo: { sexo: 'mujer' }, casco }).casco;
  assert.equal(con(.9), .9); assert.equal(con(5), 1.2); assert.equal(con(1), undefined); assert.equal(con('x'), undefined);
});

test('las fichas guardadas usan solo cosas que existen', () => {
  for (const x of readdirSync(resolve(raiz, 'salida/fichas')).filter(x => x.endsWith('.json'))) {
    const o = json(`salida/fichas/${x}`), f = lee(o); assert.deepEqual(f.piezas, o.piezas, x); assert.deepEqual(f.cuerpo, { ...f.cuerpo, ...o.cuerpo }, x); assert.deepEqual(f.tonos ?? {}, o.tonos ?? {}, x); assert.equal(f.casco, o.casco, x);
  }
});

test('la copia de cada personaje terminado sirve para el combate', () => {
  const glb = (r: string) => { const b = readFileSync(resolve(raiz, r)); return JSON.parse(b.toString('utf8', 20, 20 + b.readUInt32LE(12))); }, guerrero = glb('salida/personajes/guerrero.glb');
  const huesos = (g: any) => g.skins[0].joints.map((j: number) => g.nodes[j].name).sort(), clips = (g: any) => g.animations.map((a: any) => a.name).sort();
  for (const x of readdirSync(resolve(raiz, 'salida/fichas')).filter(x => x.endsWith('.json')).map(x => x.slice(0, -5))) {
    if (!existsSync(resolve(raiz, `salida/web/${x}.json`))) continue;
    const g = glb(`salida/web/${x}.glb`), d = json(`salida/web/${x}.json`), m = g.meshes.map((k: any) => g.materials[k.primitives[0].material].name);
    assert.deepEqual(huesos(g), huesos(guerrero), `${x}: mismo esqueleto`); assert.deepEqual(clips(g), clips(guerrero), `${x}: mismas animaciones`);
    assert.deepEqual([...m].sort(), Object.keys(d.materiales).sort(), `${x}: cada malla dice de dónde sale su color`); assert.ok(!m.some((n: string) => n.startsWith('arma')), `${x}: sin arma en la mano`);
    const t = g.meshes.reduce((s: number, k: any) => s + g.accessors[k.primitives[0].indices].count / 3, 0); assert.ok(t < 180000, `${x}: ${t} triángulos`);
  }
});

test('Claude y Codex leen la misma skill y sus enlaces existen', () => {
  const d = resolve(raiz, '.claude/skills/crear-personajes'); assert.equal(realpathSync(resolve(raiz, '.agents/skills/crear-personajes')), realpathSync(d));
  for (const a of ['SKILL.md', 'aprendido.md']) for (const m of readFileSync(resolve(d, a), 'utf8').matchAll(/\]\(([^)#]+)\)/g)) assert.ok(existsSync(resolve(d, m[1])), `${a} enlaza ${m[1]}`);
});

test('el catálogo ofrece los mismos estilos y armas que tiene el combate, y cada arma está hecha', () => {
  assert.deepEqual(Object.keys(LUCHAS).sort(), [...ESTILOS].sort());
  for (const e of ESTILOS) { assert.equal(LUCHAS[e].titulo, DATOS[e].titulo); assert.deepEqual(LUCHAS[e].armas, DATOS[e].armas); for (const a of DATOS[e].armas) if (a !== 'ninguna') assert.ok(existsSync(resolve(raiz, `salida/armas/${a}.glb`)), a); }
});

test('una ficha guarda cómo pelea y, si el arma no es de ese estilo, toma la suya', () => {
  const con = (estilo: unknown, arma: string) => { const f = lee({ cuerpo: { sexo: 'mujer' }, estilo, arma }); return [f.estilo, f.arma]; };
  assert.deepEqual(con('lanza', 'katana'), ['lanza', 'lanza']); assert.deepEqual(con('dobles', 'katana'), ['dobles', 'katana']); assert.deepEqual(con('marcial', 'hacha'), ['marcial', 'ninguna']); assert.deepEqual(con('esgrima', 'katana'), [undefined, 'katana']);
});
