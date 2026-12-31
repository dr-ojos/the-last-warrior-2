// Cara de Kira, pintada a mano mirando la lámina del usuario: 1024 x 1536, de frente, a la escala de su cabeza.
// Regenerar: node recursos/caras/kira_lamina.mjs (usa sharp, de three/node_modules)
import { createRequire } from 'module'
import { fileURLToPath } from 'url'
import { dirname, join } from 'path'
const aqui = dirname(fileURLToPath(import.meta.url)), sharp = createRequire(join(aqui, '../../three/package.json'))('sharp')
const OJO = 625, BOCA = 911, NARIZ = 820, SEP = 174      // filas y columnas a 0,185 mm por píxel, las mismas que mide blender/scripts/rostro.py
const ojo = `
 <path d="M-150,-46 C-110,-92 20,-96 96,-10 C110,30 60,60 0,58 C-70,56 -128,20 -150,-46Z" fill="#a4585a" opacity=".40" filter="url(#b14)"/>
 <path d="M-122,-60 C-70,-92 30,-86 92,-22" fill="none" stroke="#8d4a4c" stroke-width="4" opacity=".28" filter="url(#b2)"/>
 <clipPath id="ab"><path d="M90,28 C62,-14 26,-40 -14,-42 C-52,-42 -80,-28 -98,-8 C-76,20 -42,38 2,40 C40,41 66,38 90,28Z"/></clipPath>
 <g clip-path="url(#ab)"><rect x="-140" y="-80" width="270" height="150" fill="#dccbcc"/><ellipse cx="78" cy="26" rx="22" ry="14" fill="#c98a88" opacity=".7" filter="url(#b4)"/>
  <circle cx="-6" cy="-3" r="40" fill="#4a0b14"/><circle cx="-6" cy="-3" r="36.5" fill="url(#iris)"/><g stroke="#ff9aa2" stroke-width="2" opacity=".35">${[...Array(26)].map((_, i) => { const a = i / 26 * Math.PI * 2; return `<line x1="${-6 + Math.cos(a) * 17}" y1="${-3 + Math.sin(a) * 17}" x2="${-6 + Math.cos(a) * 32}" y2="${-3 + Math.sin(a) * 32}"/>` }).join('')}</g>
  <circle cx="-6" cy="-3" r="13" fill="#22050a"/><ellipse cx="-6" cy="24" rx="22" ry="9" fill="#ff8a90" opacity=".45" filter="url(#b4)"/>
  <path d="M-130,-60 L110,-60 L96,28 C62,2 26,-22 -14,-18 C-52,-18 -80,-8 -110,6Z" fill="#3a1016" opacity=".62" filter="url(#b4)"/>
  <circle cx="-22" cy="-17" r="8" fill="#fff4f2"/><circle cx="12" cy="13" r="4" fill="#ffd9d6" opacity=".9"/></g>
 <path d="M97,36 C70,-8 30,-34 -12,-36 C-50,-36 -78,-24 -98,-4 C-110,-2 -124,-12 -142,-32 C-126,-28 -118,-31 -106,-40 C-78,-64 -38,-66 -4,-62 C42,-54 78,-20 97,36Z" fill="#24090e"/>
 <path d="M-98,-6 C-76,22 -42,41 2,43 C34,44 54,42 70,37" fill="none" stroke="#6d2d30" stroke-width="5" opacity=".85" filter="url(#b1)"/>
 <path d="M-104,-8 C-86,18 -66,30 -40,38 C-62,38 -92,26 -116,-6Z" fill="#3a1216" opacity=".85" filter="url(#b1)"/>
 <path d="M112,-46 C70,-66 -20,-90 -80,-98 C-110,-101 -138,-98 -166,-86 C-138,-110 -104,-118 -70,-116 C0,-110 72,-88 116,-68 C120,-58 118,-50 112,-46Z" fill="#4a2426" opacity=".88" filter="url(#b2)"/>`
const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="1024" height="1536"><defs>
 ${[1, 2, 4, 8, 14, 26, 46].map(n => `<filter id="b${n}" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="${n}"/></filter>`).join('')}
 <linearGradient id="iris" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#5c0c18"/><stop offset=".5" stop-color="#a02533"/><stop offset="1" stop-color="#dc5866"/></linearGradient>
 <linearGradient id="la" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#b45a58"/><stop offset=".55" stop-color="#8c2a2e"/><stop offset="1" stop-color="#6a1218"/></linearGradient>
 <linearGradient id="lb" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#b83a44"/><stop offset=".5" stop-color="#cf4c57"/><stop offset="1" stop-color="#cc6a6a"/></linearGradient></defs>
 <rect width="1024" height="1536" fill="#e6c6bf"/>
 <path d="M0,0 H1024 V520 C760,440 264,440 0,520Z" fill="#a8686a" opacity=".55" filter="url(#b26)"/>
 <ellipse cx="512" cy="660" rx="46" ry="150" fill="#f6dfd6" opacity=".55" filter="url(#b26)"/><ellipse cx="512" cy="1040" rx="54" ry="26" fill="#f3d8cf" opacity=".6" filter="url(#b14)"/>
 ${[1, -1].map(s => `<g transform="translate(512,0) scale(${s},1)"><path d="M230,850 C216,930 170,1000 90,1070 L230,1080 Z" fill="#c08886" opacity=".22" filter="url(#b46)"/><ellipse cx="222" cy="742" rx="84" ry="46" fill="#d9767a" opacity=".30" filter="url(#b26)" transform="rotate(-14 222 742)"/><ellipse cx="150" cy="716" rx="70" ry="34" fill="#f7e2da" opacity=".5" filter="url(#b14)"/>
  <path d="M30,560 C44,610 36,700 46,775" fill="none" stroke="#b9787a" stroke-width="20" opacity=".30" filter="url(#b14)"/><path d="M14,${NARIZ + 12} C26,${NARIZ - 4} 44,${NARIZ - 4} 50,${NARIZ + 10} C38,${NARIZ + 20} 24,${NARIZ + 20} 14,${NARIZ + 12}Z" fill="#7e4040" opacity=".62" filter="url(#b4)" transform="translate(4,${NARIZ * .22}) scale(.78)"/></g>`).join('')}
 <ellipse cx="512" cy="812" rx="15" ry="12" fill="#fff0ea" opacity=".85" filter="url(#b8)"/><path d="M484,852 C500,860 526,860 540,852 L531,880 L495,880Z" fill="#c38a86" opacity=".45" filter="url(#b8)"/>
 <g transform="translate(512,${BOCA})"><path d="M-70,8 C-52,40 -28,50 0,50 C28,50 52,40 70,8 Z" fill="#cf6468" opacity=".75" filter="url(#b8)"/><path d="M-62,6 C-46,34 -24,42 0,42 C24,42 46,34 62,6 Z" fill="url(#lb)" filter="url(#b4)"/>
  <path d="M-94,1 C-66,-5 -42,-22 -20,-28 C-9,-30 -6,-24 0,-24 C6,-24 9,-30 20,-28 C42,-22 66,-5 94,1 C60,10 30,9 0,9 C-30,9 -60,10 -94,1Z" fill="url(#la)" filter="url(#b2)"/><path d="M-24,-30 C-10,-34 -6,-27 0,-27 C6,-27 10,-34 24,-30" fill="none" stroke="#f2cfc6" stroke-width="5" opacity=".55" filter="url(#b2)"/>
  <path d="M-102,-3 C-84,1 -60,3 -34,2 C-18,2 -10,7 0,7 C10,7 18,2 34,2 C60,3 84,1 102,-3 C84,8 60,9 34,9 C18,10 10,13 0,13 C-10,13 -18,10 -34,9 C-60,9 -84,8 -102,-3Z" fill="#4a0a10" filter="url(#b1)"/><ellipse cx="-101" cy="-2" rx="9" ry="6" fill="#7a3034" opacity=".55" filter="url(#b4)"/><ellipse cx="101" cy="-2" rx="9" ry="6" fill="#7a3034" opacity=".55" filter="url(#b4)"/>
  <ellipse cx="-16" cy="21" rx="24" ry="5" fill="#ffc9c4" opacity=".75" filter="url(#b4)"/><ellipse cx="22" cy="23" rx="12" ry="4" fill="#ffc9c4" opacity=".5" filter="url(#b4)"/><path d="M-42,56 C-16,66 16,66 42,56" fill="none" stroke="#a8625e" stroke-width="10" opacity=".45" filter="url(#b8)"/></g>
 <g transform="translate(${512 - SEP},${OJO}) rotate(4) scale(.87,.80)">${ojo}</g><g transform="translate(${512 + SEP},${OJO}) rotate(-4) scale(-.87,.80)">${ojo.replace('id="ab"', 'id="ac"').replace('#ab)', '#ac)').replace('cx="-22" cy="-17"', 'cx="10" cy="-17"').replace('cx="12" cy="13"', 'cx="-24" cy="13"')}</g></svg>`
await sharp(Buffer.from(svg)).png().toFile(join(aqui, 'kira_lamina.png'))
