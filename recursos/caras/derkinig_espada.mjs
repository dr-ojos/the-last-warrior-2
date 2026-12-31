// Prepara la vista recta de la espada de la lámina para teñir el modelo: sin fondo blanco, ampliada y perfilada.
//   cd three && node ../recursos/caras/derkinig_espada.mjs      -> recursos/caras/derkinig_espada.png (175 x 1010 píxeles de la lámina, por 6)
import { createRequire } from 'module'; import { fileURLToPath } from 'url'; import path from 'path'
const aqui = path.dirname(fileURLToPath(import.meta.url)), s = createRequire(path.join(aqui, '../../three/package.json'))('sharp')
const X = 0, Y = 318, W = 175, H = 1010, K = 6
const { data } = await s(path.join(aqui, '../laminas/ren_derkinig.png')).flatten({ background: '#fff' }).extract({ left: X, top: Y, width: W, height: H }).removeAlpha().raw().toBuffer({ resolveWithObject: true })
let A = Float32Array.from(data), v = new Uint8Array(W * H).fill(1); const cola = []
const claro = i => Math.min(A[3 * i], A[3 * i + 1], A[3 * i + 2]) > 205
for (let y = 0; y < H; y++) for (const x of [0, W - 1]) cola.push(y * W + x)      // el fondo: lo claro que toca el marco, y lo que hay a la derecha de la hoja, que es la otra espada
for (let i = 0; i < W * H; i++) if (i % W > 158) { v[i] = 0 }
while (cola.length) { const i = cola.pop(); if (i < 0 || i >= W * H || v[i] === 2 || (v[i] && !claro(i))) continue; v[i] = 2; const x = i % W; if (x) cola.push(i - 1); if (x < W - 1) cola.push(i + 1); cola.push(i - W, i + W) }
let m = Uint8Array.from(v, x => (x === 1 ? 1 : 0)); for (let k = 0; k < 2; k++) { const n = m.slice(); for (let i = W; i < W * H - W; i++) if (!m[i - 1] || !m[i + 1] || !m[i - W] || !m[i + W]) n[i] = 0; m = n }      // sin el borde mezclado con el blanco
for (let k = 0; k < 40; k++) { const n = m.slice(), B = A.slice(); for (let i = W; i < W * H - W; i++) if (!m[i]) { let c = 0; const q = [0, 0, 0]; for (const j of [i - 1, i + 1, i - W, i + W]) if (m[j]) { c++; for (let l = 0; l < 3; l++) q[l] += A[3 * j + l] } if (c) { for (let l = 0; l < 3; l++) B[3 * i + l] = q[l] / c; n[i] = 1 } } m = n; A = B }
await s(Buffer.from(Uint8Array.from(A)), { raw: { width: W, height: H, channels: 3 } }).resize(W * K, H * K, { kernel: 'lanczos3' }).median(5).sharpen({ sigma: 3.2, m1: 0, m2: 4 }).png().toFile(path.join(aqui, 'derkinig_espada.png'))
