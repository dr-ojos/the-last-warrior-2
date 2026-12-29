// Tres posturas de cada estilo de combate (en guardia, en el golpe y corriendo) para la lámina de revisión que hace Blender: node herramientas/posturas.mjs   ->   ../salida/web/piezas/posturas.json
// Se guarda cuánto gira cada hueso desde su reposo, que vale para cualquier cuerpo del creador. Vuelve a ejecutarlo si cambias las posturas de un estilo.
import { writeFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { Vector3 } from 'three';
import { ATAQUES } from '../src/combate/reglas.ts';
import { ESTILOS } from '../src/combate/estilos.ts';
import { deEstilo } from '../src/combate/estilos/posturas.ts';
import { CARRERAS, lleva, rehechas } from '../src/combate/estilos/carrera.ts';
import { Movimientos } from '../src/combate/cuerpo.ts';
import { delCreador } from './heroes.mjs';

/** el golpe que mejor enseña cada arma */
const GOLPE = { espada: 'esp_estocada', mandoble: 'man_oberhau', dobles: 'dob_aspas', lanza: 'lan_punta', hacha: 'hac_tala', marcial: 'mar_palma' };
const { scene, clips } = await delCreador('capitana'), quieto = new Map(), red = v => +v.toFixed(5); scene.traverse(o => { if (o.isBone) quieto.set(o.name, { q: o.quaternion.clone().invert(), p: o.position.clone() }); });
const correr = rehechas(new Movimientos(scene, clips.filter(c => CARRERAS.includes(c.name)))).find(c => c.name === 'Sprint_Loop'), sale = {};
function postura(clip, t) {
  const huesos = {}; let cadera = [0, 0, 0];
  for (const k of clip.tracks) {
    const i = k.name.lastIndexOf('.'), n = k.name.slice(0, i), r = quieto.get(n); if (!r) continue; const v = k.createInterpolant().evaluate(Math.min(t, clip.duration));
    if (k.name.endsWith('.quaternion')) { const q = r.q.clone(); q.multiply(r.q.clone().set(v[0], v[1], v[2], v[3])).normalize(); huesos[n] = [q.w, q.x, q.y, q.z].map(red); }
    else if (n === 'pelvis' && k.name.endsWith('.position')) cadera = new Vector3(v[0], v[1], v[2]).sub(r.p).applyQuaternion(r.q).toArray().map(red);
  }
  return { cadera, huesos };
}
for (const e of ESTILOS) {
  const { clips: suyos } = deEstilo(e, scene, clips), de = n => suyos.find(c => c.name === n), a = ATAQUES[GOLPE[e]], g = a.golpes[0];
  sale[e] = { 'En guardia': postura(de('Sword_Idle'), .2), Golpe: postura(de(a.clip), (g.desde + g.hasta) / 2), Carrera: postura(lleva(correr, de('Porte') ?? de('Porte_r')), .2) };
}
const a = resolve(import.meta.dirname, '../../salida/web/piezas/posturas.json'); writeFileSync(a, JSON.stringify({ alto: red(quieto.get('pelvis').p.length()), estilos: sale })); console.log(`POSTURAS de ${ESTILOS.length} estilos\n  ${a}`);
