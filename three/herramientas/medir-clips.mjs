// Mide cada animación de un personaje: duración, desplazamiento y cuándo va más rápida la mano de la espada, que es cuando golpea.
//   node herramientas/medir-clips.mjs ../salida/personajes/guerrero.glb
import { readFileSync } from 'node:fs';
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
globalThis.self ??= globalThis;
const b = readFileSync(process.argv[2]), g = await new GLTFLoader().parseAsync(b.buffer.slice(b.byteOffset, b.byteOffset + b.length), '');
const h = n => g.scene.getObjectByName(n), p = n => h(n).getWorldPosition(new THREE.Vector3());
g.scene.updateMatrixWorld(true); const d = (a, c) => p(a).distanceTo(p(c));
const caja = new THREE.Box3().setFromObject(g.scene), alto = caja.max.y, hombro = p('upperarm_l').y;
const brazo = d('upperarm_l', 'lowerarm_l'), ante = d('lowerarm_l', 'hand_l'), mano = d('hand_l', 'middle_01_l') + d('middle_01_l', 'middle_02_l') + d('middle_02_l', 'middle_03_l') + .025;
const pct = y => ((1 - y / alto) * 100).toFixed(1);
console.log(`Alto ${alto.toFixed(2)}. Desde la coronilla (tabla): codo ${pct(hombro - brazo)} (31.2), muñeca ${pct(hombro - brazo - ante)} (46.8), yemas ${pct(hombro - brazo - ante - mano)} (56.6), rodilla ${pct(p('calf_l').y)} (69.5), entrepierna ~${pct(p('thigh_l').y)}`);
const mez = new THREE.AnimationMixer(g.scene), paso = 1 / 60;
for (const c of g.animations) {
  mez.stopAllAction(); mez.clipAction(c).reset().play(); const mano = [], pel = [], pie = [];
  for (let t = 0; t < c.duration; t += paso) { mez.setTime(t); g.scene.updateMatrixWorld(true); const m = p('hand_r'), k = p('index_01_r').sub(p('pinky_01_r')).normalize(); mano.push(m.addScaledVector(k, .8)); pel.push(p('pelvis')); pie.push([p('ball_l'), p('ball_r')]); }
  const v = mano.map((m, i) => i ? m.distanceTo(mano[i - 1]) / paso : 0), picos = [];
  for (let i = 2; i < v.length - 2; i++) if (v[i] > 5 && v[i] === Math.max(...v.slice(Math.max(0, i - 9), i + 10))) picos.push(`${(i * paso).toFixed(2)}s(${v[i].toFixed(0)})`);
  let zancada = 0, n = 0; for (let i = 1; i < pie.length; i++) for (const k of [0, 1]) { const y = pie[i][k].y, w = -(pie[i][k].z - pie[i - 1][k].z) / paso; if (y < .035 && pie[i - 1][k].y < .035) { zancada += w; n++; } }
  const f = pel.at(-1), i0 = pel[0], lejos = Math.max(...pel.map(q => Math.hypot(q.x - i0.x, q.z - i0.z)));
  console.log(`${c.name.padEnd(22)} ${c.duration.toFixed(2)}s  avance (${(f.x - i0.x).toFixed(2)}, ${(f.z - i0.z).toFixed(2)}) máx ${lejos.toFixed(2)}  suelo ${n ? (zancada / n).toFixed(2) : '-'} m/s  picos ${picos.join(' ')}`);
}
