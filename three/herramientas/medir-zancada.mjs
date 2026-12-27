// Velocidad a la que pisa cada ciclo: la mediana del pie mientras está en la parte más baja de su recorrido.
import { readFileSync } from 'node:fs'; import * as THREE from 'three'; import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'; globalThis.self ??= globalThis;
const b = readFileSync(process.argv[2]), g = await new GLTFLoader().parseAsync(b.buffer.slice(b.byteOffset, b.byteOffset + b.length), ''), m = new THREE.AnimationMixer(g.scene);
for (const n of ['Walk_Loop', 'Jog_Fwd_Loop', 'Sprint_Loop']) {
  const c = g.animations.find(a => a.name === n); m.stopAllAction(); m.clipAction(c).play(); const P = [];
  for (let i = 0; i <= 240; i++) { m.setTime(c.duration * i / 240 * .9999); g.scene.updateMatrixWorld(true); P.push(['foot_l', 'ball_l'].map(k => g.scene.getObjectByName(k).getWorldPosition(new THREE.Vector3()))); }
  const dt = c.duration / 240, bajo = Math.min(...P.map(p => p[1].y)), v = []; for (let i = 1; i <= 240; i++) if (P[i][1].y < bajo + .02) v.push(-(P[i][1].z - P[i - 1][1].z) / dt); v.sort((x, y) => x - y);
  const z = P.map(p => p[1].z); console.log(n, 'mediana', v[v.length >> 1]?.toFixed(2), 'apoyo', (v.length / 240).toFixed(2), 'recorrido', (Math.max(...z) - Math.min(...z)).toFixed(2), 'suelo', bajo.toFixed(3));
}
