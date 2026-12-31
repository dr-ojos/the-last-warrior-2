// La cabeza de la lámina de Kira ampliada diez veces y repasada a mano: ojos, cejas, nariz y labios se redibujan nítidos encima de sus propios trazos.
// Un píxel de la lámina son 10 unidades; el origen es el píxel (425, 275). calco_piel.py la lleva después a la cara del modelo.
// Uso: node recursos/caras/kira_retoque.mjs
import { createRequire } from 'module'
import { fileURLToPath } from 'url'
import { dirname, join } from 'path'
const aqui = dirname(fileURLToPath(import.meta.url)), sharp = createRequire(join(aqui, '../../three/package.json'))('sharp')
const X0 = 425, Y0 = 275, N = 130, K = 10
const p = (...q) => { let s = ''; for (let i = 0; i < q.length; i += 2) s += (i ? ' ' : '') + ((q[i] - X0) * K).toFixed(1) + ',' + ((q[i + 1] - Y0) * K).toFixed(1); return s }
/** curva suave por los puntos dados, en píxeles de la lámina */
const curva = (...q) => { const P = []; for (let i = 0; i < q.length; i += 2) P.push([(q[i] - X0) * K, (q[i + 1] - Y0) * K]); let s = `M${P[0].map(v => v.toFixed(1))}`; for (let i = 0; i < P.length - 1; i++) { const a = P[Math.max(0, i - 1)], b = P[i], c = P[i + 1], d = P[Math.min(P.length - 1, i + 2)]; s += `C${[b[0] + (c[0] - a[0]) / 6, b[1] + (c[1] - a[1]) / 6, c[0] - (d[0] - b[0]) / 6, c[1] - (d[1] - b[1]) / 6].map(v => v.toFixed(1))},${c.map(v => v.toFixed(1))}` } return s }
/** pincelada con grosor: por arriba los primeros puntos y por abajo los segundos */
const trazo = (a, b, color, o = 1, f = 'd1') => { const r = []; for (let i = b.length - 2; i >= 0; i -= 2) r.push(b[i], b[i + 1]); return `<path d="${curva(...a)}L${curva(...r).slice(1)}Z" fill="${color}" opacity="${o}" filter="url(#${f})"/>` }
const iris = (x, y, rx, ry, id) => { const c = (v, k) => ((v - k) * K).toFixed(1); return `<g clip-path="url(#${id})"><ellipse cx="${c(x, X0)}" cy="${c(y, Y0)}" rx="${rx * K}" ry="${ry * K}" fill="#4d0c18"/><ellipse cx="${c(x, X0)}" cy="${c(y + .3, Y0)}" rx="${rx * K * .86}" ry="${ry * K * .86}" fill="url(#ir)"/><ellipse cx="${c(x, X0)}" cy="${c(y, Y0)}" rx="${rx * K * .36}" ry="${ry * K * .38}" fill="#2a060d" filter="url(#d2)"/><ellipse cx="${c(x + .3, X0)}" cy="${c(y + 2.1, Y0)}" rx="${rx * K * .5}" ry="${ry * K * .24}" fill="#f0838c" opacity=".55" filter="url(#d3)"/></g>` }
const luz = (x, y, r, o = .95) => `<circle cx="${(x - X0) * K}" cy="${(y - Y0) * K}" r="${r}" fill="#fff" opacity="${o}" filter="url(#d1)"/>`
const O1 = curva(463.2, 321.6, 466.5, 319.8, 470.5, 319.0, 475, 320.2, 479.5, 323.8, 484, 330.2) + 'L' + curva(484, 330.2, 479, 329.6, 473.5, 328.4, 468.5, 326.0, 463.2, 321.6).slice(1) + 'Z'
const O2 = curva(509.8, 335.0, 513, 331.6, 517, 329.6, 522, 329.0, 528, 330.0, 532.5, 332.4) + 'L' + curva(532.5, 332.4, 528.5, 335.4, 522.5, 336.9, 516.5, 336.4, 509.8, 335.0).slice(1) + 'Z'
const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="${N * K}" height="${N * K}"><defs>${[1, 2, 3, 6, 12].map(n => `<filter id="d${n}" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="${n * 1.1}"/></filter>`).join('')}
 <linearGradient id="ir" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#5a0f1b"/><stop offset=".55" stop-color="#a3263a"/><stop offset="1" stop-color="#cf4656"/></linearGradient>
 <linearGradient id="bl" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#a58890"/><stop offset=".5" stop-color="#d3bfc2"/><stop offset="1" stop-color="#dcc6c5"/></linearGradient>
 <clipPath id="o1"><path d="${O1}"/></clipPath><clipPath id="o2"><path d="${O2}"/></clipPath></defs>
 <path d="${O1}" fill="url(#bl)" opacity=".7"/><path d="${O2}" fill="url(#bl)" opacity=".7"/>${iris(472, 323.6, 4.3, 4.7, 'o1')}${iris(518.2, 331.9, 3.9, 4.5, 'o2')}
 <g clip-path="url(#o1)"><path d="${curva(461, 323, 466, 321.2, 471, 320.4, 476, 321.8, 481, 326.4, 485, 331.5)}" fill="none" stroke="#3a0d15" stroke-width="24" opacity=".55" filter="url(#d3)"/></g><g clip-path="url(#o2)"><path d="${curva(509, 335.5, 513, 332.6, 517.5, 330.6, 523, 330.0, 529, 331.2, 534, 333.4)}" fill="none" stroke="#3a0d15" stroke-width="22" opacity=".55" filter="url(#d3)"/></g>
 ${trazo([455.2, 315.6, 460, 317.6, 466, 317.2, 471, 317.0, 476, 318.6, 480.5, 322.8, 484.8, 330.8], [457.5, 318.6, 461.5, 321.4, 465.8, 320.8, 470.6, 319.7, 475, 321.0, 479.3, 324.6, 484.8, 330.8], '#2a0a10', .80, 'd3')}
 ${trazo([508.8, 335.6, 512, 330.8, 516.5, 328.0, 522, 327.2, 528, 327.8, 533, 330.2, 538, 332.4], [508.8, 335.6, 513, 332.6, 517, 330.3, 522, 329.8, 527.6, 330.8, 531.5, 333.4, 538, 332.4], '#2a0a10', .80, 'd3')}
 <path d="${curva(464, 322.5, 468.5, 326.8, 474, 329.2, 481, 330.2)}" fill="none" stroke="#7d3a40" stroke-width="9" opacity=".55" filter="url(#d3)"/><path d="${curva(512, 336.2, 518, 337.5, 524, 337.6, 530, 335.2)}" fill="none" stroke="#6d2d34" stroke-width="9" opacity=".55" filter="url(#d2)"/>
 <path d="${curva(461, 314.6, 468, 313.8, 475, 315.4, 480.5, 319.2)}" fill="none" stroke="#8d4a50" stroke-width="4" opacity=".45" filter="url(#d2)"/><path d="${curva(513, 326.4, 519, 324.6, 526, 324.6, 532, 326.4)}" fill="none" stroke="#8d4a50" stroke-width="4" opacity=".4" filter="url(#d2)"/>
 ${luz(470.4, 321.8, 5, .7)}${luz(474.3, 325.8, 3, .35)}${luz(516.8, 330.4, 5, .7)}${luz(520.2, 334.0, 3, .35)}
 ${trazo([455, 304.6, 464, 304.8, 474, 306.4, 484, 309.6, 497, 314.6], [455, 311.4, 464, 312.6, 473, 315.0, 483, 319.0, 497, 325.0], '#c8a09b', .94, 'd6')}${trazo([504.5, 309, 512, 308.6, 522, 309.4, 531, 312, 538, 314], [504.5, 325.4, 512, 323.8, 522, 322.4, 531, 322.0, 538, 322.4], '#c59b96', .94, 'd6')}
 ${trazo([459, 308.2, 466, 308.0, 474, 309.6, 482, 312.4, 492, 317.0], [459, 309.2, 466, 310.5, 473, 312.6, 481, 315.6, 492, 318.8], '#5a2a2c', .62, 'd2')}${trazo([508.6, 321.0, 515, 318.4, 523, 317.2, 530, 317.6, 537, 319.2], [508.6, 322.6, 515, 321.2, 523, 320.1, 530, 319.6, 537, 320.0], '#5a2a2c', .62, 'd2')}
 <path d="${curva(486.6, 357.8, 489.4, 356.9, 491.8, 358.6)}" fill="none" stroke="#4a1a1e" stroke-width="8" opacity=".7" filter="url(#d2)" stroke-linecap="round"/><path d="${curva(498.2, 360.6, 500, 359.4, 501.2, 358.4)}" fill="none" stroke="#5a2226" stroke-width="7" opacity=".6" filter="url(#d2)" stroke-linecap="round"/>
 <path d="${curva(479, 374.2, 485, 375.6, 491, 377, 497, 377.6, 499, 378.4, 496.5, 381.4, 491, 382.2, 485.5, 380.4, 479, 374.2)}Z" fill="#b5313c" opacity=".38" filter="url(#d6)"/>
 ${trazo([474.4, 370.7, 479, 371.7, 485, 372.2, 491, 374.0, 497, 374.8, 502.4, 375.5], [474.4, 371.0, 479, 372.4, 485, 373.2, 491, 375.0, 497, 375.6, 502.4, 375.8], '#4f0a10', .8, 'd2')}
 <path d="${curva(483, 376.4, 487.5, 377.2, 491.5, 377.6)}" fill="none" stroke="#f6b9b4" stroke-width="11" opacity=".42" filter="url(#d6)" stroke-linecap="round"/></svg>`
const base = await sharp(join(aqui, '../../salida/fichas/kira-lamina.png')).extract({ left: X0, top: Y0, width: N, height: N }).removeAlpha().resize(N * K, N * K, { kernel: 'cubic' }).blur(4.5).png().toBuffer()
await sharp(base).composite([{ input: Buffer.from(svg) }]).png().toFile(join(aqui, 'kira_retoque.png'))
