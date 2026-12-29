// Mide cuánta vida tiene cada movimiento, con el cuerpo completo del juego (animación y capas) y sin navegador.
//   node herramientas/rigidez.mjs [guerrero|rai|xiake|errante|ren|kira|capitana|espada|lanza|hacha|dobles|mandoble|marcial|recluta|veterano|campeon|kitsune|kurogane ...]
// quieto: parte del golpe en que nada pasa de 20 °/s · cadena: milisegundos que la mano va por detrás de la cadera (si son 0, todo se mueve a la vez)
// frena: grados que el pecho y los brazos siguen moviéndose en los 0,2 s después del golpe · tirón: mayor cambio de giro entre dos fotogramas
import { Group, Quaternion, Vector3 } from 'three';
import { clone } from 'three/addons/utils/SkeletonUtils.js';
import { Cuerpo } from '../src/combate/cuerpo.ts';
import { heroes } from './heroes.mjs';
import { ATAQUES, FICHAS, HEROES, Partida, enCurva, cuando } from '../src/combate/reglas.ts';
const DT = 1 / 60, G = 180 / Math.PI, ver = ['pelvis', 'spine_03', 'head', 'upperarm_r', 'lowerarm_r', 'hand_r', 'upperarm_l', 'lowerarm_l'];
const de = await heroes();
let azar = 7; Math.random = () => (azar = (azar * 16807) % 2147483647) / 2147483647;
export function monta(tipo) { const { m, escena, asta } = de(tipo), piel = clone(escena), raiz = new Group().add(piel), c = Object.assign(new Cuerpo(m, raiz, piel, tipo), asta && { asta }), h = n => piel.getObjectByName(n); return { c, raiz, h, piel }; }
function sigue(o, l, dt = DT) { o.raiz.rotation.y = l.giro; o.raiz.position.set(l.x, l.y, l.z); o.c.paso(l, dt, FICHAS[l.tipo].escala, new Vector3(l.x + Math.sin(l.giro) * 1.5, 1.4, l.z + Math.cos(l.giro) * 1.5)); o.raiz.updateMatrixWorld(true); return ver.map(n => o.h(n).getWorldQuaternion(new Quaternion())); }
const giro = (a, b) => 2 * Math.acos(Math.min(1, Math.abs(a.dot(b)))) * G;
const golpes = t => FICHAS[t].ataques.length ? [...new Set([...FICHAS[t].ataques, ...(FICHAS[t].furia?.ataques ?? [])].map(x => x[0]))] : Object.keys(ATAQUES).filter(n => { const h = HEROES[t], v = new Set(), cola = [...Object.values(h.inicia), h.embiste, h.arrolla, h.salta]; while (cola.length) { const x = cola.pop(); if (v.has(x)) continue; v.add(x); cola.push(...Object.values(ATAQUES[x].sigue ?? {})); } return v.has(n); });
const pocos = process.argv.slice(2).filter(x => x in FICHAS), todo = pocos.length ? pocos : Object.keys(FICHAS), detalle = process.argv.includes('--detalle');
for (const tipo of todo) {
  const base = { ...new Partida(1).yo, tipo, x: 0, z: 0, giro: 0, v: 0, estado: 'libre', vuelta: 0 };
  // reposo: 12 s quieto
  { const o = monta(tipo), l = { ...base, clip: 'Sword_Idle' }, serie = []; for (let i = 0; i < 780; i++) { l.t = l.tClip = i * DT; const q = sigue(o, l); if (i > 60) serie.push([...q, o.h('pelvis').getWorldPosition(new Vector3()), o.h('hand_r').getWorldPosition(new Vector3())]); }
    const amp = k => Math.max(...serie.filter((_, i) => i % 10 === 0).flatMap((a, i, t) => t.slice(i).map(b => giro(a[k], b[k])))), vel = k => serie.slice(1).reduce((s, x, i) => s + giro(x[k], serie[i][k]) * 60, 0) / serie.length, sitio = k => { const c = ['x', 'y', 'z'].map(e => Math.max(...serie.map(s => s[k][e])) - Math.min(...serie.map(s => s[k][e]))); return (Math.hypot(...c) * 100).toFixed(1); };
    console.log(`\n${tipo} · reposo: cadera ${sitio(ver.length)} cm, mano ${sitio(ver.length + 1)} cm, giro de ${ver.map((n, k) => `${n} ${amp(k).toFixed(0)}°`).filter((_, k) => [0, 1, 2, 3, 6].includes(k)).join(', ')}; pecho a ${vel(1).toFixed(1)} °/s`); }
  const suma = [0, 0, 0, 0]; let n = 0;
  for (const nombre of golpes(tipo)) {
    const a = ATAQUES[nombre], o = monta(tipo), l = { ...base, clip: 'Sword_Idle' }; for (let i = 0; i < 40; i++) { l.t = l.tClip = i * DT; sigue(o, l); }
    Object.assign(l, { estado: 'ataque', ataque: a, nombreAtaque: nombre, clip: a.clip, serie: 1 }); const fin = cuando(a.curva, a.enlace ?? a.libre ?? a.golpes.at(-1).hasta + .25), da = cuando(a.curva, (a.golpes[0].desde + a.golpes[0].hasta) / 2), acaba = cuando(a.curva, a.golpes.at(-1).hasta); let antes, antesV, quieto = 0, m = 0, tiron = 0, donde = ''; const vs = [];
    for (let i = 1; i * DT <= Math.max(fin, acaba + .2); i++) { l.t = i * DT; l.tClip = Math.max(l.tClip > a.fin || i === 1 ? a.ini : l.tClip, enCurva(a.curva, l.t)); const q = sigue(o, l); if (antes) { const v = q.map((x, k) => giro(x, antes[k]) * 60); vs.push([l.t, ...v]); if (l.t <= fin) { m++; if (Math.max(...v) < 20) quieto++; } if (antesV) v.forEach((x, k) => { const j = Math.abs(x - antesV[k]) / 60; if (j > tiron) { tiron = j; donde = ver[k] + ' ' + l.t.toFixed(2); } }); antesV = v; } antes = q; }
    const desfase = (() => { const M = x => { const s = vs.filter(v => Math.abs(v[0] - da) < .26).map(v => v[x + 1]); return s; }, p = M(0), h = M(5); let mejor = -1, lag = 0; for (let d = -5; d <= 9; d++) { let xy = 0, xx = 0, yy = 0; for (let i = 0; i < p.length; i++) { const y = h[i + d]; if (y === undefined) continue; xy += p[i] * y; xx += p[i] ** 2; yy += y ** 2; } const c = xy / Math.sqrt(xx * yy || 1); if (c > mejor) { mejor = c; lag = d; } } return lag; })(), cadena = desfase * 1000 / 60, tras = vs.filter(v => v[0] > acaba && v[0] <= acaba + .2), frena = tras.reduce((s, v) => s + (v[2] + v[4] + v[7]) / 3 / 60, 0);
    [quieto / m * 100, cadena, frena, tiron].forEach((x, k) => { suma[k] += x; }); n++; if (detalle) console.log(`  ${nombre.padEnd(16)} quieto ${(quieto / m * 100).toFixed(0).padStart(3)} %  cadena ${cadena.toFixed(0).padStart(4)} ms  frena ${frena.toFixed(0).padStart(3)}°  tirón ${tiron.toFixed(0).padStart(3)}° ${donde}`);
  }
  console.log(`${tipo} · ${n} golpes: quieto ${(suma[0] / n).toFixed(0)} %, cadena ${(suma[1] / n).toFixed(0)} ms, frena ${(suma[2] / n).toFixed(0)}°, tirón medio ${(suma[3] / n).toFixed(0)}°`);
}
