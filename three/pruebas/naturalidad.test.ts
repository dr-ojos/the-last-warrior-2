import assert from 'node:assert/strict';
import { test } from 'node:test';
import { Group, Quaternion, Vector3, type Object3D } from 'three';
import { clone } from 'three/addons/utils/SkeletonUtils.js';
import { Cuerpo, type Movimientos } from '../src/combate/cuerpo.ts';
import { espera } from '../src/combate/reposos.ts';
// @ts-expect-error la herramienta es JavaScript
import { heroes } from '../herramientas/heroes.mjs';
import { ATAQUES, FICHAS, Partida, cuando, enCurva, type Luchador, type Tipo } from '../src/combate/reglas.ts';

const de = await heroes() as (tipo: string) => { escena: Object3D; m: Movimientos };
const TIPOS = Object.keys(FICHAS) as Tipo[], DT = 1 / 60;
function monta(tipo: Tipo) {
  const { m, escena } = de(tipo), piel = clone(escena), raiz = new Group().add(piel), c = new Cuerpo(m, raiz, piel, tipo), l: Luchador = { ...new Partida(1).yo, tipo, x: 0, z: 0, giro: 0, v: 0, clip: 'Sword_Idle' }, mira = new Vector3(0, 1.4, 2);
  return { m, l, raiz, sitio: (n: string) => piel.getObjectByName(n)!.getWorldPosition(new Vector3()), giro: (n: string) => piel.getObjectByName(n)!.getWorldQuaternion(new Quaternion()), paso: (dt = DT) => { c.paso(l, dt, 1, mira); raiz.updateMatrixWorld(true); }, ataca: (n: string) => Object.assign(l, { estado: 'ataque', ataque: ATAQUES[n], nombreAtaque: n, clip: ATAQUES[n].clip, serie: l.serie + 1, tClip: ATAQUES[n].ini, t: 0 }), avanza: () => { l.t += DT; l.tClip = Math.max(l.tClip, enCurva(l.ataque!.curva, l.t)); } };
}

test('cada uno espera a su manera: respira y se mece sin mover los pies del sitio', () => {
  const posturas = new Map<string, Vector3>();
  for (const tipo of TIPOS) {
    const o = monta(tipo); assert.ok(o.m.clips.has(espera(tipo)), tipo); const mano: Vector3[] = [], cadera: Vector3[] = [], pies: Vector3[][] = [[], []]; let brusco = 0, antes: Quaternion | undefined;
    for (let i = 0; i < 540; i++) { o.l.t = o.l.tClip = i * DT; o.paso(); if (i < 60) continue; mano.push(o.sitio('hand_r')); cadera.push(o.sitio('pelvis')); ['ball_l', 'ball_r'].forEach((n, k) => pies[k].push(o.sitio(n))); const q = o.giro('hand_r'); if (antes) brusco = Math.max(brusco, q.angleTo(antes) * 57.3); antes = q; }
    const vaiven = (p: Vector3[]) => Math.hypot(...(['x', 'y', 'z'] as const).map(e => Math.max(...p.map(v => v[e])) - Math.min(...p.map(v => v[e]))));
    assert.ok(vaiven(cadera) > .03 && vaiven(cadera) < .25, `${tipo}: la cadera se mueve ${vaiven(cadera).toFixed(3)} m`); assert.ok(vaiven(mano) > .08 && vaiven(mano) < .55, `${tipo}: la mano se mueve ${vaiven(mano).toFixed(3)} m`);
    for (const p of pies) { assert.ok(vaiven(p) < .02, `${tipo}: el pie resbala ${vaiven(p).toFixed(3)} m`); assert.ok(Math.min(...p.map(v => v.y)) > -.005, `${tipo}: pie hundido`); } assert.ok(brusco < 4, `${tipo}: la mano da un tirón de ${brusco.toFixed(1)}°`);
    posturas.set(tipo, mano.reduce((s, v) => s.add(v), new Vector3()).divideScalar(mano.length));
  }
  const l = [...posturas]; for (let i = 0; i < l.length; i++) for (let j = i + 1; j < l.length; j++) assert.ok(l[i][1].distanceTo(l[j][1]) > .02, `${l[i][0]} y ${l[j][0]} esperan igual`);
});
test('al acabar el tajo, el pecho y el brazo libre siguen un poco en vez de quedarse clavados', () => {
  for (const [tipo, n] of [['guerrero', 'ligero1'], ['guerrero', 'fuerte1'], ['rai', 'rai_mandoble'], ['xiake', 'xia_luna'], ['errante', 'err_monte'], ['ren', 'ren_doble'], ['kira', 'kir_vals'], ['capitana', 'cap_mandato'], ['espada', 'esp_tajo'], ['lanza', 'lan_corte'], ['hacha', 'hac_tala'], ['dobles', 'dob_alud'], ['mandoble', 'man_oberhau'], ['marcial', 'mar_palma'], ['recluta', 'tajo']] as [Tipo, string][]) {
    const o = monta(tipo); for (let i = 0; i < 40; i++) { o.l.t = o.l.tClip = i * DT; o.paso(); } o.ataca(n); const a = ATAQUES[n], fin = cuando(a.curva, a.golpes[0].hasta); let antes = [o.giro('spine_03'), o.giro('lowerarm_l')], sigue = 0;
    while (o.l.t < fin + .2) { o.avanza(); o.paso(); const q = [o.giro('spine_03'), o.giro('lowerarm_l')]; if (o.l.t > fin) sigue += (q[0].angleTo(antes[0]) + q[1].angleTo(antes[1])) * 57.3; antes = q; }
    assert.ok(sigue > 12, `${tipo} ${n}: se queda clavado, solo sigue ${sigue.toFixed(0)}°`);
  }
});
test('una pausa por impacto no suelta los muelles, y después de pelear el cuerpo vuelve a su sitio', () => {
  const o = monta('guerrero'); for (let i = 0; i < 40; i++) { o.l.t = o.l.tClip = i * DT; o.paso(); } o.ataca('ligero1'); for (let i = 0; i < 16; i++) { o.avanza(); o.paso(); }
  const antes = o.giro('hand_r'); for (let i = 0; i < 8; i++) o.paso(0); assert.ok(o.giro('hand_r').angleTo(antes) * 57.3 < 1.5, 'la mano se mueve con el tiempo parado');
  for (let i = 0; i < 30; i++) { o.avanza(); o.paso(); } Object.assign(o.l, { estado: 'libre', ataque: undefined, nombreAtaque: undefined, clip: 'Sword_Idle' }); for (let i = 0; i < 240; i++) { o.l.t = o.l.tClip = i * DT; o.paso(); } const p = o.sitio('hand_r'); assert.ok(Number.isFinite(p.x) && p.y > .7 && p.y < 1.5 && p.z > .1, `mano en ${p.toArray().map(x => x.toFixed(2))}`);
});
test('corren erguidos y ligeros: tronco poco inclinado, pasos vivos, sin saltitos ni tirones de rodilla', () => {
  for (const tipo of TIPOS) for (const v of FICHAS[tipo].ataques.length ? [FICHAS[tipo].paso] : [FICHAS[tipo].paso, 7.6]) {
    const o = monta(tipo), que = `${tipo} a ${v} m/s`; Object.assign(o.l, { v, clip: v > 5.4 ? 'Sprint_Loop' : 'Jog_Fwd_Loop' }); const alto: number[] = [], muslo: number[] = []; let dobla = 0, tiron = 0, pisadas = 0, enSuelo = false, antes: Quaternion | undefined, giraba = 0;
    for (let i = 0; i < 300; i++) {
      o.l.t += DT; o.l.z += v * DT; o.raiz.position.z = o.l.z; o.paso(); if (i < 120) continue; const c = o.sitio('pelvis'), n = o.sitio('neck_01'), m = o.sitio('thigh_l'), r = o.sitio('calf_l'), rodilla = o.giro('thigh_l').invert().multiply(o.giro('calf_l'));
      alto.push(c.y); muslo.push(Math.atan2(r.z - m.z, m.y - r.y) * 57.3); dobla += Math.atan2(n.z - c.z, n.y - c.y) * 57.3 / 180; const toca = o.sitio('ball_l').y < .04; if (toca && !enSuelo) pisadas++; enSuelo = toca; const g = antes ? rodilla.angleTo(antes) * 57.3 : 0; if (antes && giraba) tiron = Math.max(tiron, Math.abs(g - giraba)); giraba = g; antes = rodilla;
    }
    assert.ok(dobla > 6 && dobla < (v > 5.4 ? 32 : 22), `${que}: el tronco va a ${dobla.toFixed(0)}°`); assert.ok(Math.max(...alto) - Math.min(...alto) < .075, `${que}: da saltitos`); assert.ok(pisadas * 40 >= (v > 5.4 ? 220 : 155), `${que}: solo ${pisadas * 40} pasos por minuto`);
    assert.ok(Math.max(...muslo) > 50 && Math.min(...muslo) < -8, `${que}: el muslo va de ${Math.min(...muslo).toFixed(0)} a ${Math.max(...muslo).toFixed(0)}°`); assert.ok(tiron < 34, `${que}: la rodilla da un tirón de ${tiron.toFixed(0)}°`);
  }
});
