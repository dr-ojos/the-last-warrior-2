// Cara de Ren (Derkinig), dibujada sobre los trazos de la lámina del usuario y puesta de frente: 1024 x 1536.
// Regenerar: node recursos/caras/ren_derkinig.mjs (usa sharp, de three/node_modules)
import { createRequire } from 'module'
import { fileURLToPath } from 'url'
import { dirname, join } from 'path'
const aqui = dirname(fileURLToPath(import.meta.url)), sharp = createRequire(join(aqui, '../../three/package.json'))('sharp')
const OJO = 625, BOCA = 967, NARIZ = 855, SEP = 186      // mismas filas y columnas que mide blender/scripts/rostro.py en este cuerpo
// el ojo se dibuja como en el detalle de la lámina: comisura de dentro baja, a la izquierda, y la de fuera alta
const ojo = `
 <path d="M-118,40 C-90,-14 -20,-48 60,-62 L140,-66 C118,-24 100,14 74,34 C30,58 -60,72 -118,40Z" fill="#d98f82" opacity=".42" filter="url(#b8)"/>
 <clipPath id="ab"><path d="M-92,34 C-80,14 -58,0 -30,-10 C10,-24 50,-32 96,-38 C92,-16 84,2 70,14 C46,30 -6,36 -44,40 C-66,42 -80,42 -92,34Z"/></clipPath>
 <g clip-path="url(#ab)"><rect x="-120" y="-70" width="260" height="130" fill="#f3eff4"/><path d="M-120,-70 H130 V-22 C60,-22 0,-8 -40,4 C-66,12 -84,26 -96,44 L-120,44Z" fill="#a99fb8" opacity=".85"/>
  <circle cx="0" cy="0" r="47" fill="#101a4a"/><circle cx="0" cy="0" r="42.5" fill="url(#iris)"/><path d="M-43,-46 H43 V2 C16,-8 -16,0 -43,14Z" fill="#0f1c5c" opacity=".88"/>
  <path d="M-42,18 l24,-9 M-36,28 l22,-9 M40,-8 l-14,4 M36,20 l-12,-7" stroke="#eaf6ff" stroke-width="4" opacity=".9"/>
  <path d="M0,-18 C7,-8 7,10 0,22 C-7,10 -7,-8 0,-18Z" fill="#060a24"/><ellipse cx="-3" cy="-11" rx="9" ry="5.5" fill="#fff"/></g>
 <path d="M-150,54 C-128,46 -122,34 -112,28 L-128,28 C-112,18 -96,4 -76,-6 C-30,-28 40,-46 90,-53 C112,-56 134,-56 156,-62 C138,-46 122,-24 108,-2 C98,14 88,22 72,30 C84,10 90,-14 94,-34 C52,-32 12,-23 -28,-9 C-58,2 -82,16 -94,34 C-106,40 -126,50 -150,54Z" fill="#08070d" stroke="#08070d" stroke-width="7" stroke-linejoin="round"/>
 <path d="M-92,40 C-60,50 0,44 40,34 C56,29 66,22 74,14" fill="none" stroke="#7a4238" stroke-width="4" opacity=".9"/>
 <path d="M-108,2 C-70,-26 0,-54 100,-70" fill="none" stroke="#a5624f" stroke-width="3.4" opacity=".75"/>
 <path d="M-60,62 C-20,70 20,66 48,56" fill="none" stroke="#c98a7a" stroke-width="5" opacity=".45" filter="url(#b2)"/>
 <path d="M-136,-34 C-84,-62 20,-112 148,-146 L156,-142 C60,-110 -30,-68 -126,-28Z" fill="#a596ad" stroke="#4a3d4d" stroke-width="3.2"/>
 <path d="M-120,-14 C-60,-48 20,-86 110,-112" fill="none" stroke="#d28f7f" stroke-width="15" opacity=".40" filter="url(#b4)"/>`
const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="1024" height="1536"><defs>
 ${[1, 2, 4, 8, 14, 26, 46].map(n => `<filter id="b${n}" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="${n}"/></filter>`).join('')}
 <linearGradient id="iris" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1b3692"/><stop offset=".5" stop-color="#2a6fd0"/><stop offset="1" stop-color="#62c2f6"/></linearGradient></defs>
 <rect width="1024" height="1536" fill="#ffdfd0"/>
 <path d="M0,0 H1024 V470 L880,560 L800,452 L700,520 L610,430 L530,560 L440,430 L340,520 L240,450 L150,560 L0,470Z" fill="#cf8d83" opacity=".62" filter="url(#b1)"/>
 ${[1, -1].map(s => `<g transform="translate(512,0) scale(${s},1)"><path d="M344,560 C330,760 300,880 210,1000 C300,960 420,880 460,700Z" fill="#e3a698" opacity=".10" filter="url(#b26)"/><g transform="translate(${SEP},${OJO}) scale(1.13)">${ojo}</g></g>`).join('')}
 <path d="M526,${NARIZ - 96} C538,${NARIZ - 50} 546,${NARIZ - 20} 540,${NARIZ + 4} L516,${NARIZ + 20}" fill="none" stroke="#b06a5c" stroke-width="3.6" opacity=".62"/>
 <path d="M488,${NARIZ + 16} L536,${NARIZ + 12} L514,${NARIZ + 34}Z" fill="#d28c7e" opacity=".45" filter="url(#b1)"/>
 <path d="M446,${BOCA + 4} C470,${BOCA - 5} 500,${BOCA - 3} 512,${BOCA} C528,${BOCA - 3} 556,${BOCA - 4} 578,${BOCA + 5}" fill="none" stroke="#6e332c" stroke-width="6" stroke-linecap="round"/>
 <path d="M446,${BOCA + 4} l16,-2 M562,${BOCA + 2} l16,3" stroke="#3a1512" stroke-width="8" stroke-linecap="round"/>
 <path d="M486,${BOCA + 34} C502,${BOCA + 40} 524,${BOCA + 40} 540,${BOCA + 33}" fill="none" stroke="#c98173" stroke-width="7" opacity=".7" filter="url(#b2)"/>
</svg>`
await sharp(Buffer.from(svg)).png().toFile(join(aqui, 'ren_derkinig.png'))
