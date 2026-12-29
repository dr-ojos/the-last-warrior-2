// Escultura por volúmenes: se suman y se restan formas blandas (cápsulas, elipsoides) y de la superficie que queda sale una malla.
// Con esto se modelan al cargar el dragón, la palma y demás figuras de los especiales, sin archivos ni recursos de fuera.
import * as THREE from 'three';

/** Distancia a una superficie: negativa por dentro. */
export type Campo = (x: number, y: number, z: number) => number;
type P3 = readonly [number, number, number];

/** Une dos formas; `k`, los metros en que se funden. */
export const funde = (a: number, b: number, k: number) => { const h = Math.max(k - Math.abs(a - b), 0) / k; return Math.min(a, b) - h * h * k * .25; };
export const resta = (a: number, b: number, k: number) => -funde(-a, b, k);
/** Un huso de `a` a `b`, con su grosor en cada punta. */
export function huso(a: P3, b: P3, ra: number, rb: number): Campo {
  const [ax, ay, az] = a, dx = b[0] - ax, dy = b[1] - ay, dz = b[2] - az, l = dx * dx + dy * dy + dz * dz;
  return (x, y, z) => { const px = x - ax, py = y - ay, pz = z - az, h = Math.max(0, Math.min(1, (px * dx + py * dy + pz * dz) / l)), qx = px - dx * h, qy = py - dy * h, qz = pz - dz * h; return Math.sqrt(qx * qx + qy * qy + qz * qz) - (ra + (rb - ra) * h); };
}
/** Varios husos seguidos: cuernos, dedos, bigotes. */
export const cadena = (puntos: P3[], grosor: number[]): Campo[] => puntos.slice(1).map((b, i) => huso(puntos[i], b, grosor[i], grosor[i + 1]));
export function bola(c: P3, r: P3): Campo { const m = Math.min(...r); return (x, y, z) => { const a = (x - c[0]) / r[0], b = (y - c[1]) / r[1], d = (z - c[2]) / r[2]; return (Math.sqrt(a * a + b * b + d * d) - 1) * m; }; }

/** La malla de `f` = 0 dentro de una caja, con un vértice por celda que cruza (redes de superficie). `espejo`: solo se calcula x ≥ 0 y se repite al otro lado. */
export function esculpe(f: Campo, min: P3, max: P3, paso: number, espejo = false): THREE.BufferGeometry {
  const x0 = espejo ? -paso * 1.5 : min[0], nx = Math.ceil((max[0] - x0) / paso) + 1, ny = Math.ceil((max[1] - min[1]) / paso) + 1, nz = Math.ceil((max[2] - min[2]) / paso) + 1, v = new Float32Array(nx * ny * nz), en = (i: number, j: number, k: number) => (k * ny + j) * nx + i;
  for (let k = 0; k < nz; k++) for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) { const x = x0 + i * paso; v[en(i, j, k)] = f(espejo ? Math.abs(x) : x, min[1] + j * paso, min[2] + k * paso); }
  const P: number[] = [], I: number[] = [], id = new Int32Array(v.length).fill(-1), LADOS = [[0, 1], [2, 3], [4, 5], [6, 7], [0, 2], [1, 3], [4, 6], [5, 7], [0, 4], [1, 5], [2, 6], [3, 7]], c = new Float32Array(8);
  for (let k = 0; k < nz - 1; k++) for (let j = 0; j < ny - 1; j++) for (let i = 0; i < nx - 1; i++) {
    let dentro = 0; for (let q = 0; q < 8; q++) { c[q] = v[en(i + (q & 1), j + (q >> 1 & 1), k + (q >> 2))]; if (c[q] < 0) dentro++; } if (!dentro || dentro === 8) continue;
    let sx = 0, sy = 0, sz = 0, n = 0; for (const [a, b] of LADOS) { if (c[a] < 0 === c[b] < 0) continue; const t = c[a] / (c[a] - c[b]); sx += (a & 1) + ((b & 1) - (a & 1)) * t; sy += (a >> 1 & 1) + ((b >> 1 & 1) - (a >> 1 & 1)) * t; sz += (a >> 2) + ((b >> 2) - (a >> 2)) * t; n++; }
    id[en(i, j, k)] = P.length / 3; P.push(x0 + (i + sx / n) * paso, min[1] + (j + sy / n) * paso, min[2] + (k + sz / n) * paso);
  }
  const cara = (a: number, b: number, d: number, e: number, vuelve: boolean) => { if (a < 0 || b < 0 || d < 0 || e < 0) return; if (vuelve) I.push(a, d, b, a, e, d); else I.push(a, b, d, a, d, e); };
  for (let k = 1; k < nz - 1; k++) for (let j = 1; j < ny - 1; j++) for (let i = 1; i < nx - 1; i++) {
    const a = v[en(i, j, k)] < 0;
    if (a !== v[en(i + 1, j, k)] < 0) cara(id[en(i, j - 1, k - 1)], id[en(i, j, k - 1)], id[en(i, j, k)], id[en(i, j - 1, k)], !a);
    if (a !== v[en(i, j + 1, k)] < 0) cara(id[en(i - 1, j, k - 1)], id[en(i - 1, j, k)], id[en(i, j, k)], id[en(i, j, k - 1)], !a);
    if (a !== v[en(i, j, k + 1)] < 0) cara(id[en(i - 1, j - 1, k)], id[en(i, j - 1, k)], id[en(i, j, k)], id[en(i - 1, j, k)], !a);
  }
  if (espejo) {      // lo que cae al otro lado de x = 0 se quita y se repite lo demás
    const n = P.length / 3, otro = new Int32Array(n), medio = I.length; for (let q = 0; q < n; q++) { if (P[q * 3] < paso * .5) { P[q * 3] = Math.max(0, P[q * 3]); if (P[q * 3] < paso * .25) { P[q * 3] = 0; otro[q] = q; continue; } } otro[q] = P.length / 3; P.push(-P[q * 3], P[q * 3 + 1], P[q * 3 + 2]); }
    const J: number[] = []; for (let q = 0; q < medio; q += 3) { const [a, b, d] = [I[q], I[q + 1], I[q + 2]]; if (!P[a * 3] && !P[b * 3] && !P[d * 3]) continue; J.push(a, b, d, otro[a], otro[d], otro[b]); } I.length = 0; for (const q of J) I.push(q);
  }
  const g = new THREE.BufferGeometry(), N = new Float32Array(P.length), h = paso * .6, w = (x: number, y: number, z: number) => f(espejo ? Math.abs(x) : x, y, z);
  for (let q = 0; q < P.length; q += 3) { const x = P[q], y = P[q + 1], z = P[q + 2], a = w(x + h, y, z) - w(x - h, y, z), b = w(x, y + h, z) - w(x, y - h, z), d = w(x, y, z + h) - w(x, y, z - h), l = Math.hypot(a, b, d) || 1; N[q] = a / l; N[q + 1] = b / l; N[q + 2] = d / l; }
  g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.BufferAttribute(N, 3)); g.setIndex(I); return g;
}
