// Las carreras de un personaje como animaciones sueltas: rehechas (zancada.ts) y con los brazos llevando el arma.
// El combate hace lo mismo al vuelo (cuerpo.ts); esto es para el creador y para exportarlas.
import * as THREE from 'three';
import type { Movimientos } from '../cuerpo.ts';

const BRAZO = /^(clavicle|upperarm|lowerarm|hand|index|middle|ring|pinky|thumb).*_([lr])\.quaternion$/;
/** Una carrera con los brazos llevando el arma: los de `Porte`, o solo el derecho si es `Porte_r`. */
export function lleva(carrera: THREE.AnimationClip, porte?: THREE.AnimationClip) {
  if (!porte) return carrera; const solo = porte.name === 'Porte_r', k = carrera.duration / porte.duration, suyas = new Map(porte.tracks.map(t => [t.name, t]));
  return new THREE.AnimationClip(carrera.name, carrera.duration, carrera.tracks.map(t => { const m = BRAZO.exec(t.name), p = m && !(solo && m[2] === 'l') ? suyas.get(t.name) : undefined; return p ? new THREE.QuaternionKeyframeTrack(t.name, Float32Array.from(p.times, x => x * k), Array.from(p.values)) : t; }));
}
export const CARRERAS = ['Walk_Loop', 'Jog_Fwd_Loop', 'Sprint_Loop'] as const;

/** Las carreras rehechas al cargar (zancada.ts), a 60 fotogramas por segundo. */
export function rehechas(m: Movimientos) {
  const N = m.nombres.length; return CARRERAS.map(n => {
    const c = m.clips.get(n)!, t = Float32Array.from({ length: c.n }, (_, f) => f / 60);
    return new THREE.AnimationClip(n, c.dura, [new THREE.VectorKeyframeTrack('pelvis.position', t, c.c), ...m.nombres.map((h, i) => { const q = new Float32Array(c.n * 4); for (let f = 0; f < c.n; f++) q.set(c.q.subarray((f * N + i) * 4, (f * N + i) * 4 + 4), f * 4); return new THREE.QuaternionKeyframeTrack(h + '.quaternion', t, q); })]);
  });
}
