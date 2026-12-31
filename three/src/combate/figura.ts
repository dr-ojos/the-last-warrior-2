// El cuerpo de cada luchador, con su espada, tinta de anime y las animaciones que mandan las reglas.
// El jugador lleva la armadura de ronin, los rivales el traje de shinobi y cada jefe el suyo. Todos comparten el esqueleto del guerrero base, que pone las animaciones.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { clone } from 'three/addons/utils/SkeletonUtils.js';
import guerreroUrl from '../../../salida/personajes/guerrero.glb?url';
import katanaUrl from '../../../salida/armas/katana.glb?url';
import neonUrl from '../../../salida/armas/katana_neon.glb?url';
import roninUrl from '../../../salida/web/ronin.glb?url';
import shinobiUrl from '../../../salida/web/shinobi.glb?url';
import kitsuneUrl from '../../../salida/web/kitsune.glb?url';
import kuroganeUrl from '../../../salida/web/kurogane.glb?url';
import raiUrl from '../../../salida/web/rai.glb?url';
import xiakeUrl from '../../../salida/web/xiake.glb?url';
import carmesiUrl from '../../../salida/armas/xiake_katana.glb?url';
import erranteUrl from '../../../salida/web/errante.glb?url';
import erranteKatanaUrl from '../../../salida/armas/errante_katana.glb?url';
import renUrl from '../../../salida/web/ren.glb?url';
import renHojaUrl from '../../../salida/armas/ren_katana.glb?url';
import kiraUrl from '../../../salida/web/kira.glb?url';
import kiraSableUrl from '../../../salida/armas/kira_katana.glb?url';
import duelistaUrl from '../../../salida/personajes/duelista.glb?url';
import capitanaUrl from '../../../salida/web/capitana.glb?url';
import CAPITANA from '../../../salida/web/capitana.json';
import { Colas, cortaColas, type Coletas } from './colas';
import { Cuerpo, Movimientos } from './cuerpo';
import { cortaFalda, Falda, type Patron } from './falda';
import { DEL_REVES, marciales } from './marcial';
import { encuadraTraje, mideTraje } from './encuadre';
import { alternaSilueta, indicesDeSilueta } from './silueta';
import { RaizDeFigura } from './pose';
import { Ala, mideSombrero, type Cono } from './sombrero';
import { Escudo, sueltaEscudo, type Giros } from './escudo';
import { deRai } from './rai-golpes';
import { deErrante } from './errante-golpes';
import { deCapitana } from './capitana-golpes';
import { deKira } from './kira-golpes';
import { deRen } from './ren-golpes';
import { deXiake } from './xiake-golpes';
import { CORRE, deVerdugo } from './verdugo-golpes';
import verdugoUrl from '../../../salida/web/verdugo.glb?url';
import martilloUrl from '../../../salida/armas/verdugo_katana.glb?url';
import colosoUrl from '../../../salida/personajes/coloso.glb?url';
import { reposos } from './reposos';
import type { Creado, Vestido } from './elenco';
import { DATOS, esEstilo, type DatosDeEstilo } from './estilos';
import { deEstilo, type AstaMontada } from './estilos/posturas';
import gemelaUrl from '../../../salida/armas/gemela.glb?url';
import hachaUrl from '../../../salida/armas/hacha.glb?url';
import lanzaUrl from '../../../salida/armas/lanza.glb?url';
import mandobleUrl from '../../../salida/armas/mandoble.glb?url';
import { ATAQUES, esHeroe, FICHAS, HEROES, giroCorto, type Arma, type Heroe, type Luchador, type Tipo } from './reglas';

const TINTA = new THREE.Color('#0a0a12'), PELIGRO = new THREE.Color('#ff0f1f'), BRASA = new THREE.Color('#2a0004');
/** Armadura: por cuánto se multiplica el color horneado (el metal es casi negro porque vive de reflejos, y aquí no los hay), filo de luz que recoge y color liso para la katana, que no lleva texturas. */
const ARMADURA: Record<string, [[number, number, number], number, string]> = {
  placa: [[1.7, 1.75, 2], .9, '#262a38'], mecanismo: [[2.3, 2.3, 2.7], .6, '#33303c'], cuero: [[2.9, 2.7, 3.3], .5, '#2c2530'], tela: [[2.7, 2.6, 3.6], .4, '#2b2638'],
  mimbre: [[2, 1.9, 2.1], .4, '#4a4248'], traje: [[5, 5, 5.5], .5, '#15151d'], acero: [[1, 1, 1], .9, '#8fb4c4']
};
/** Traje de los rivales: lo mismo, y encima un tinte por rango para distinguirlos de lejos. El recluta lleva los colores de la lámina, el veterano acero y azul, y el Campeón rojo sangre y oro. */
const SHINOBI: typeof ARMADURA = {
  placa: [[1.4, 1.9, 2.1], .8, '#5a2a2c'], mecanismo: [[3, 3, 3], .7, '#6d6766'], cuero: [[2.7, 2.7, 2.7], .5, '#5c3b30'], tela: [[3.3, 3.0, 2.6], .45, '#262b3c'],
  traje: [[3.3, 3.0, 2.6], .4, '#1f2433'], piel: [[1.25, 1.2, 1.15], .3, '#c98f6b'], cuerda: [[1.9, 1.9, 1.9], .4, '#a99f86'], cinta: [[2.4, 2.4, 2.4], .4, '#a0441f']
};
/** Kitsune: negro casi entero para que manden el blanco de la máscara y el rojo de cordones y blasones. */
const KITSUNE: typeof ARMADURA = {
  placa: [[2.2, 2.1, 2.4], .9, '#1a1a22'], mecanismo: [[2.4, 2.1, 1.7], .7, '#b08a44'], cuero: [[2.3, 2.3, 2.6], .45, '#1d2236'], tela: [[1.75, 1.85, 2.25], .4, '#2a2a30'], traje: [[2.0, 2.1, 2.5], .4, '#17171c'],
  piel: [[1.25, 1.2, 1.15], .3, '#c98f6b'], cuerda: [[1.25, 1.2, 1.15], .4, '#d8ccb0'], cinta: [[1.15, 1.12, 1.1], .4, '#e6e0d6'], porcelana: [[1.15, 1.13, 1.12], .35, '#f0ebe2'], pintura: [[1.3, 1, 1], 0, '#a3161c'], carmin: [[1.7, 1.05, 1.05], .45, '#a3161c'], pelo: [[1.9, 1.9, 2.3], .75, '#15141b']
};
/** Kurogane: acero claro sobre negro. «porcelana» es su acero oscuro, «carmin» el cordón y «cuerda» el cinto a rayas. */
const KUROGANE: typeof ARMADURA = {
  placa: [[1.5, 1.4, 1.3], 1, '#a09d98'], porcelana: [[2.3, 2.15, 2.1], .9, '#474c58'], mecanismo: [[2.4, 2.5, 2.9], .7, '#22242c'], cuero: [[2.3, 2.35, 2.8], .55, '#1b1d25'], tela: [[2.2, 2.25, 2.8], .4, '#1c1d25'], traje: [[2.4, 2.4, 2.9], .4, '#15161c'],
  cuerda: [[1.7, 1.7, 1.72], .4, '#cfccc4'], carmin: [[1.7, 1, 1.1], .4, '#a3161c']
};
/** El Verdugo: su color ya lleva pintadas la luz y la sombra del dibujo. Hierro negro, hueso y telas de sangre; el cuero y el acero con «arma_» son los del martillo. */
const VERDUGO: typeof ARMADURA = {
  placa: [[1.7, 1.65, 1.7], 1, '#4a4648'], mecanismo: [[1.8, 1.7, 1.7], .8, '#3a3638'], traje: [[1.9, 1.75, 1.8], .6, '#1c1a1d'], cuero: [[1.8, 1.7, 1.7], .5, '#2e2826'], porcelana: [[1.35, 1.32, 1.3], .5, '#cdbfa8'], tela: [[1.75, 1.7, 1.75], .4, '#3a3638'], cinta: [[1.6, 1.5, 1.5], .4, '#8a2420'], carmin: [[1.45, 1.15, 1.15], .45, '#7c211c'],
  arma_acero: [[1.7, 1.5, 1.4], .9, '#4a3a34'], arma_cuero: [[1.8, 1.7, 1.7], .5, '#2b2422']
};
/** Rai: marfil, oro labrado («porcelana»), bronce, fondos oscuros («pintura») y telas rojas. Sin luz propia: el neón es del ronin. */
const RAI: typeof ARMADURA = {
  placa: [[1.25, 1.22, 1.16], .9, '#e8dfc8'], porcelana: [[1.9, 1.7, 1.35], .8, '#c39a3e'], mecanismo: [[2.0, 1.8, 1.5], .7, '#8a5a2c'], pintura: [[1.6, 1.5, 1.5], .3, '#3a2a22'], cuero: [[2.2, 2.0, 1.9], .5, '#4a2f22'], traje: [[2.2, 2.2, 2.4], .4, '#2a2830'],
  tela: [[2.0, 1.9, 1.9], .4, '#4b433f'], carmin: [[1.6, 1.1, 1.1], .45, '#9c1a1c'], cinta: [[1.6, 1.1, 1.1], .45, '#9c1a1c'], pelo: [[1.6, 1.1, 1.1], .6, '#9c1a1c'], mimbre: [[1.8, 1.7, 1.6], .4, '#6b5138']
};
/** Xiake: haori blanco de luna, seda negra, cenefas de oro («porcelana»), pelo negro y la cara pintada. Los colores lisos son los de su katana: hoja negra («placa») de filo carmesí («pintura»). */
const XIAKE: typeof ARMADURA = {
  cinta: [[1.12, 1.12, 1.16], .35, '#e9e6e2'], porcelana: [[1.9, 1.65, 1.25], .7, '#c39a4a'], placa: [[2.2, 2.2, 2.6], .9, '#1b1a22'], tela: [[2.2, 2.1, 2.6], .4, '#26222e'], traje: [[2.2, 2.2, 2.7], .4, '#17151c'], mecanismo: [[2.0, 1.8, 1.4], .7, '#b98d42'], cuero: [[2.2, 2.0, 2.0], .4, '#2a2226'],
  pelo: [[2.0, 2.0, 2.6], .8, '#15141b'], piel: [[1.12, 1.08, 1.05], .25, '#e3b596'], rostro: [[1.10, 1.07, 1.05], .15, '#e3b596'], carmin: [[1.8, 1.05, 1.05], .5, '#a3161c'], cuerda: [[1.7, 1.05, 1.05], .4, '#a3161c'], pintura: [[1, 1, 1], .6, '#d2202a']
};
/** Ronin, el errante: kimono azul de noche, laca negra de cantos de oro («mecanismo») y la bufanda roja, que es lo que manda de lejos. */
const ERRANTE: typeof ARMADURA = {
  placa: [[2.2, 2.2, 2.6], .9, '#1c1b24'], mecanismo: [[1.9, 1.65, 1.3], .7, '#c9985a'], porcelana: [[1.9, 1.65, 1.25], .7, '#c9985a'], acero: [[1, 1, 1], .9, '#c8d2de'], tela: [[1.32, 1.32, 1.5], .4, '#1b264b'], traje: [[2.0, 2.0, 2.4], .4, '#17161e'], cuero: [[2.1, 2.0, 2.1], .4, '#241f28'],
  carmin: [[1.12, .70, .72], .45, '#84241f'], cinta: [[1.3, 1.28, 1.25], .4, '#e2ded6'], mimbre: [[1.8, 1.8, 2.2], .5, '#16141c'], pelo: [[1.9, 1.9, 2.4], .75, '#15141b'], piel: [[1.12, 1.08, 1.05], .25, '#d8a684'], rostro: [[1.10, 1.07, 1.05], .15, '#d8a684']
};
/** Ren: abrigo de noche con ribetes blancos («cinta»), forro azul («carmin») y un mechón claro («porcelana»). Sus hojas son negras, de filo violeta. */
const REN: typeof ARMADURA = {
  tela: [[1.15, 1.35, 2.2], .5, '#1b2036'], traje: [[1.7, 1.8, 2.7], .45, '#12131a'], cinta: [[1.25, 1.25, 1.35], .3, '#dfe2ee'], carmin: [[1.6, 1.6, 1.9], .45, '#274a9c'], mecanismo: [[1.9, 1.9, 2.1], .7, '#8c93a6'], placa: [[1.6, 1.6, 2], .9, '#1c1b2a'], cuero: [[1.0, 1.2, 2.0], .5, '#1d1b22'], mimbre: [[1.0, 1.3, 2.5], .45, '#191b26'],
  porcelana: [[1.15, 1.15, 1.22], .4, '#eceef6'], pelo: [[1.9, 1.9, 2.5], .8, '#14141d'], piel: [[1.12, 1.08, 1.06], .25, '#e6bb9f'], rostro: [[1.10, 1.07, 1.06], .15, '#e6bb9f'], pintura: [[1, 1, 1], .8, '#9a5cff']
};
/** Kira: chaqueta carmesí («tela») con vivos de oro («porcelana»), pelo blanco («cinta») con mechas lila («pelo»). Su sable tiene el filo del color del alba. */
const KIRA: typeof ARMADURA = {
  tela: [[.98, .80, 1.12], .5, '#8a1c36'], porcelana: [[1.9, 1.65, 1.25], .7, '#d0a24e'], placa: [[2.1, 2.0, 2.4], .9, '#1e1a26'], cuero: [[1.2, 1.25, 1.9], .6, '#1c1922'], traje: [[2.1, 2.1, 2.6], .45, '#1a1922'], mimbre: [[2.0, 2.0, 2.6], .45, '#1b1c2b'], carmin: [[1.15, .78, .72], .45, '#b82c24'], acero: [[1, 1, 1], .9, '#d5dbe4'],
  cinta: [[1.14, 1.13, 1.18], .45, '#efeef4'], pelo: [[1.2, 1.15, 1.25], .45, '#b7a3dc'], piel: [[1.10, 1.07, 1.06], .25, '#f0cdb8'], rostro: [[1.08, 1.06, 1.05], .15, '#f0cdb8'], pintura: [[1, 1, 1], .8, '#ff6a2c']
};
/** Su abrigo es una lámina con grosor y forro de otro color. Si se dibujaran las dos caras de cada lado, el forro asomaría por fuera al moverse la tela. */
const FORRADOS = /^(ren|kira)$/, ENCIMA: Partial<Record<Tipo, string[]>> = { ren: ['tela', 'cinta'], kira: ['tela', 'porcelana'] };
/** Cuánto refleja cada material de Kurogane (acero, acero oscuro y lacas) y de Rai (marfil bruñido y oro). Los demás personajes no llevan reflejo. */
const VIVO: Partial<Record<Tipo, Record<string, number>>> = { kurogane: { placa: 1, porcelana: .9, mecanismo: .7, cuero: .8 }, verdugo: { placa: .55, mecanismo: .5, arma_acero: .4 }, rai: { placa: .30, porcelana: .85, mecanismo: .7 }, xiake: { porcelana: .6, mecanismo: .6 }, errante: { placa: .55, mecanismo: .6, porcelana: .6, acero: .8 }, ren: { mecanismo: .6, placa: .6 }, kira: { porcelana: .6, placa: .55, acero: .8, cuero: .3 } };
/** Color de cada parte de la katana: la de los rivales y la del jefe, con el puño rojo y negro. */
const KATANA: Record<string, [string, number]> = { acero: ['#8f9bb0', .9], filo: ['#f2f7ff', .6], laton: ['#b98a3c', .5], cordon: ['#1a1c2a', .4], piel_raya: ['#cfc4a4', .3], madera: ['#5b2c22', .4] };
/** Un personaje del creador (docs de la skill `crear-personajes`): sus texturas ya llevan el color, así que de la tabla de cada traje solo se toma cuánto aclara, y nada donde se repintó. */
function deCreador(ficha: Pick<Creado['ficha'], 'materiales'>): typeof ARMADURA {
  const TRAJES: Record<string, typeof ARMADURA> = { ronin: ARMADURA, kurogane: KUROGANE, kitsune: KITSUNE, shinobi: SHINOBI, rai: RAI, xiake: XIAKE }, tabla: typeof ARMADURA = { placa: [[1, 1, 1], .8, '#888888'] };
  for (const [clave, m] of Object.entries(ficha.materiales)) { if (m.material === 'neon') continue; const [x, borde, liso] = TRAJES[m.traje]?.[m.material] ?? [[1, 1, 1], .3, '#888888'], n = m.repintado ? 1 : Math.cbrt(x[0] * x[1] * x[2]); tabla[clave] = [[n, n, n], borde, m.color ?? liso]; }
  for (const [parte, [color, borde]] of Object.entries(KATANA)) tabla[parte] = [[1, 1, 1], borde, color]; return tabla;
}
/** El traje de quien juega y su espada (la de Rai va en el traje). `punta`: hasta dónde llega la hoja desde el puño. `cuerpo`: el suyo, si no es el del guerrero. */
interface Propio { url: string; espada: string; punta: number; tabla: typeof ARMADURA; golpes?: RegExp; clips?: RegExp; crea?: (cuerpo: THREE.Object3D, clips: THREE.AnimationClip[]) => { clips: THREE.AnimationClip[]; asta?: AstaMontada }; cuerpo?: string; /** de quien lleva neón, si no es turquesa */ luz?: string; /** solo en los estilos: cómo se coge el arma y por dónde corta */ mano?: Pick<DatosDeEstilo, 'manos' | 'filo'> }
const PROPIO = {
  guerrero: { url: roninUrl, espada: neonUrl, punta: .85, tabla: ARMADURA }, rai: { url: raiUrl, espada: neonUrl, punta: .96, tabla: RAI, golpes: /^rai_/, clips: /^Rai_/ },
  xiake: { url: xiakeUrl, espada: carmesiUrl, punta: .90, tabla: XIAKE, golpes: /^xia_/, clips: /^Xia_/, crea: deXiake },
  errante: { url: erranteUrl, espada: erranteKatanaUrl, punta: .90, tabla: ERRANTE, golpes: /^err_/, clips: /^Err_/, crea: deErrante },
  ren: { url: renUrl, espada: renHojaUrl, punta: .50, tabla: REN, golpes: /^ren_/, clips: /^Ren_/, crea: deRen },
  kira: { url: kiraUrl, espada: kiraSableUrl, punta: .86, tabla: KIRA, golpes: /^kir_/, clips: /^Kir_/, crea: deKira, cuerpo: duelistaUrl },
  capitana: { url: capitanaUrl, espada: katanaUrl, punta: .85, tabla: deCreador(CAPITANA), golpes: /^cap_/, clips: /^Cap_/, crea: deCapitana, cuerpo: capitanaUrl, luz: CAPITANA.luz }
} as Record<Heroe, Propio>;      // los estilos se añaden al elegir quién los lleva
const ARMAS: Record<string, string> = { katana: katanaUrl, katana_neon: neonUrl, xiake_katana: carmesiUrl, ren_katana: renHojaUrl, gemela: gemelaUrl, lanza: lanzaUrl, hacha: hachaUrl, mandoble: mandobleUrl };
/** Un personaje del creador con su estilo pasa a ser quien juega. */
export function equipa({ estilo, arma, creado }: Vestido) {
  const d = DATOS[estilo], p = estilo.slice(0, 3), suya = arma.startsWith('xiake') ? XIAKE : arma.startsWith('ren') ? REN : {};
  PROPIO[estilo] = { url: creado.url, cuerpo: creado.url, espada: ARMAS[arma] ?? '', punta: d.manos === 'pareja' && arma !== d.arma ? .85 : d.filo[1], tabla: { ...suya, ...deCreador(creado.ficha) }, golpes: new RegExp(`^${p}_`), clips: new RegExp(`^${p[0].toUpperCase()}${p.slice(1)}_`), crea: (c, clips) => deEstilo(estilo, c, clips), luz: creado.ficha.luz ?? undefined, mano: d };
}
const KATANA_JEFE: typeof KATANA = { ...KATANA, laton: ['#c9a04a', .6], cordon: ['#8f1820', .5], piel_raya: ['#17151c', .3] };
const KATANA_ACERO: typeof KATANA = { ...KATANA, acero: ['#7d8696', .9], laton: ['#5b616e', .7], cordon: ['#16171d', .5], piel_raya: ['#8f1820', .3] };
/** Solo se carga el jefe del escenario en que se juega. */
export type Jefe = 'kitsune' | 'kurogane' | 'verdugo';
const JEFES: Record<Jefe, { url: string; tabla: typeof ARMADURA; katana: typeof KATANA; /** quien trae su cuerpo, su arma y sus golpes */ propio?: { cuerpo: string; arma: string; crea: typeof deVerdugo; golpes: RegExp; clips: RegExp; /** por dónde corta el arma, en metros desde el puño */ filo: [number, number] } }> = { kitsune: { url: kitsuneUrl, tabla: KITSUNE, katana: KATANA_JEFE }, kurogane: { url: kuroganeUrl, tabla: KUROGANE, katana: KATANA_ACERO },
  verdugo: { url: verdugoUrl, tabla: VERDUGO, katana: KATANA, propio: { cuerpo: colosoUrl, arma: martilloUrl, crea: deVerdugo, golpes: /^ver_/, clips: /^Ver_/, filo: [.10 + CORRE, .42 + CORRE] } } };
const esJefe = (t: Tipo): t is Jefe => t in JEFES;
type Traje = 'yo' | 'rival' | 'jefe';
const trajeDe = (t: Tipo): Traje => esHeroe(t) ? 'yo' : esJefe(t) ? 'jefe' : 'rival';
const tablaDe = (t: Tipo) => esHeroe(t) ? PROPIO[t].tabla : esJefe(t) ? JEFES[t].tabla : SHINOBI;
const TINTE: Partial<Record<Tipo, Record<string, [number, number, number]>>> = {
  veterano: { placa: [.80, 2.35, 3.7], cuero: [.42, 1.0, 1.9], cinta: [.30, 1.9, 6.5], tela: [.85, .95, 1.05] },
  campeon: { placa: [3.7, .72, .75], cuero: [1.1, .5, .5], cinta: [2.1, 4.6, 2.2], tela: [.50, .42, .40], traje: [.55, .5, .5], cuerda: [1.35, .98, .40], mecanismo: [2.3, 1.7, .8] }
};
/** El neón va sin luz ni corrección de tono: con ella el turquesa se lava a blanco. */
const NEON = '#1fe6d2';
/** La luz de Kurogane es roja, como en su lámina, y al enfurecerse se pone al rojo vivo. */
const ROJO = new THREE.Color('#e3121f'), ASCUA = new THREE.Color('#ff6a24');
/** Los ojos y las bocas del martillo del Verdugo: fuego, naranja y nunca rojo, y casi blanco al enfurecerse. */
const FUEGO = new THREE.Color('#ff8416'), VIVA = new THREE.Color('#ffdc7a');
/** La llama del martillo de la lámina es una forma fija. En el combate arde de verdad (verdugo-fuego.ts), así que solo se conservan las bocas del horno. */
function apagaLlama(arma: THREE.Object3D) { arma.traverse(o => { if (!(o instanceof THREE.Mesh) || !(o.material as THREE.Material).name.startsWith('neon')) return; const g = o.geometry as THREE.BufferGeometry, p = g.attributes.position, i = g.index!, deja: number[] = []; for (let k = 0; k < i.count; k += 3) { const v = [0, 1, 2].map(n => i.getX(k + n)); if (v.every(n => p.getY(n) > .18 && (p.getX(n) < -.012 || p.getX(n) > .16))) deja.push(...v); } g.setIndex(deja); }); }
const tonos = (() => { const t = new THREE.DataTexture(new Uint8Array([88, 88, 88, 255, 168, 168, 168, 255, 255, 255, 255, 255]), 3, 1); t.minFilter = t.magFilter = THREE.NearestFilter; t.needsUpdate = true; return t; })();

// Las piezas rígidas de la armadura suelen depender de uno o dos huesos.
// Cada matriz sin influencia que se omite ahorra cuatro lecturas de textura
// en la malla, en su contorno y en el mapa de sombras.
const huesos = /* glsl */`
  #ifdef USE_SKINNING
    mat4 boneMatX = getBoneMatrix(skinIndex.x);
    mat4 boneMatY = skinWeight.y == 0. ? mat4(0.) : getBoneMatrix(skinIndex.y);
    mat4 boneMatZ = skinWeight.z == 0. ? mat4(0.) : getBoneMatrix(skinIndex.z);
    mat4 boneMatW = skinWeight.w == 0. ? mat4(0.) : getBoneMatrix(skinIndex.w);
  #endif`;
// La comparación PCF lee únicamente la profundidad del mapa solar.
const profundidad = new THREE.MeshDepthMaterial({ colorWrite: false });
profundidad.onBeforeCompile = s => { s.vertexShader = s.vertexShader.replace('#include <skinbase_vertex>', huesos); };
/** La hakama del jefe tiene pliegues tan juntos que se hacían sombra unos a otros en manchas sueltas. La suya se retrasa unos centímetros. */
const profundidadPlisada = new THREE.MeshDepthMaterial({ colorWrite: false, polygonOffset: true, polygonOffsetFactor: 4, polygonOffsetUnits: 20000 });
profundidadPlisada.onBeforeCompile = profundidad.onBeforeCompile;

/** Acero pintado: el metal refleja un cielo claro, un horizonte oscuro y el suelo mojado en bandas de corte limpio que resbalan al moverse la cámara. */
const REFLEJO = /* glsl */`
    { vec3 mira = normalize(vViewPosition), rebote = reflect(-mira, normal); float alto = rebote.y + rebote.x*.22, suave = max(.035, fwidth(alto));
      float cielo = smoothstep(-suave, suave, alto-.04), franja = smoothstep(-suave, suave, alto-.34)*(1.-smoothstep(-suave, suave, alto-.60)), hilo = smoothstep(-suave, suave, alto-.68)*(1.-smoothstep(-suave, suave, alto-.73));
      float suelo = smoothstep(-suave, suave, alto+.62)*(1.-smoothstep(-suave, suave, alto+.34));
      outgoingLight *= mix(1., mix(.58, 1.06, cielo), metal);
      outgoingLight += diffuseColor.rgb*metal*(vec3(.80,.90,1.05)*(franja*.62+hilo*.34) + vec3(.42,.40,.78)*suelo*.34); }`;
/** luz de corte neto y un filo claro en el contorno iluminado. `metal`, de 0 a 1: cuánto refleja como acero */
export function dibujado(color: THREE.ColorRepresentation, mas: THREE.MeshToonMaterialParameters = {}, borde = .5, metal = 0) {
  const m = new THREE.MeshToonMaterial({ color, gradientMap: tonos, ...mas });
  m.onBeforeCompile = s => {
    s.uniforms.borde = { value: borde }; if (metal) s.uniforms.metal = { value: metal };
    s.vertexShader = s.vertexShader.replace('#include <skinbase_vertex>', huesos);
    s.fragmentShader = (metal ? 'uniform float metal;\n' : '') + 'uniform float borde;\n' + s.fragmentShader.replace('#include <opaque_fragment>', `${metal ? REFLEJO : ''}
    float canto = 1.-max(0.,dot(normalize(vViewPosition),normal)); outgoingLight += vec3(.55,.68,1.)*step(.70,canto)*smoothstep(-.1,.5,normal.y+normal.x*.4)*borde*(.25+diffuseColor.rgb);
    #include <opaque_fragment>`); };
  m.customProgramCacheKey = () => metal ? 'dibujado-acero' : 'dibujado'; return m;
}
/** La ropa de Xiake va en capas a pocos milímetros, y al doblarse asomaban el forro y la hakama por la tela blanca. Lo de encima se dibuja un poco más cerca de la
 *  cámara: 1 cm, y casi 3 en el faldón, que es tela viva; el forro y su tinta se retiran otro tanto. Si la cámara lo ve por dentro, al revés. `nudo`: primer hueso de la tela; el lazo se queda como está. */
function porCapas(m: THREE.Material, nudo: number, /** en metros hacia la cámara: la tela vista por fuera, por dentro, y el resto */ fuera: number, dentro: number, resto: number) {
  const antes = m.onBeforeCompile, clave = m.customProgramCacheKey(), n = (x: number) => x.toFixed(4);
  m.onBeforeCompile = (s, g) => { antes.call(m, s, g); s.vertexShader = s.vertexShader.replace('#include <project_vertex>', `#include <project_vertex>
    #ifdef USE_SKINNING
      vec3 capa = (bindMatrix*vec4(position,1.)).xyz; bool cuelga = skinIndex.x > ${(nudo - .5).toFixed(1)}, lazo = abs(capa.x) < .06 && capa.z > 0.;
      float acerca = cuelga && !lazo ? (dot((modelViewMatrix*skinMatrix*vec4(capa.x,0.,capa.z-.015,0.)).xyz,mvPosition.xyz) < 0. ? ${n(fuera)} : ${n(dentro)}) : !cuelga && capa.y < 1.25 && capa.z > .14 ? 0. /* la empuñadura del wakizashi */ : ${n(resto)}; vec4 cerca = projectionMatrix*vec4(mvPosition.xyz-normalize(mvPosition.xyz)*acerca,1.); gl_Position.z = cerca.z/cerca.w*gl_Position.w;
    #endif`); };
  m.customProgramCacheKey = () => clave + '-capas' + [nudo, fuera, dentro, resto];
}
/** lo que en Xiake va debajo: cuerpo, forro, hakama y kimono */ const DEBAJO = new Set(['traje', 'tela', 'piel', 'rostro']);
/** contorno de tinta: la misma malla, del revés y un poco más gruesa */
export function contorno(grueso: number, engorda = { value: 1 }) {
  const m = new THREE.MeshBasicMaterial({ color: TINTA, side: THREE.BackSide, toneMapped: false });
  m.onBeforeCompile = s => { s.uniforms.engorda = engorda; s.vertexShader = 'uniform float engorda;\n' + s.vertexShader.replace('#include <skinbase_vertex>', huesos).replace('#include <project_vertex>', `
    vec3 fuera = normal;
    #ifdef USE_SKINNING
      fuera = objectNormal;
    #endif
    transformed += normalize(fuera)*${grueso.toFixed(4)}*engorda*clamp(length((modelViewMatrix*vec4(transformed,1.)).xyz)*.22,.6,3.);
    #include <project_vertex>`); };
  m.customProgramCacheKey = () => 'contorno' + grueso; return m;
}

/** Por dónde pasa la hoja, el puño o el pie en un golpe, en metros y respecto a los pies del luchador. */
export interface Camino { desde: number; hasta: number; mano: THREE.Vector3[]; punta: THREE.Vector3[]; /** ancho de la estela, si no es la de la espada */ ancho?: number; /** segunda estela, enroscada con la primera */ otra?: Camino; /** la que lleva el ímpetu del golpe (impetu.ts): una por golpe del cuerpo */ principal?: boolean; /** el escudo de Rai, y las palmas y patadas de Xiake, no pintan estela: empujan aire */ seco?: boolean }
/** de qué hueso a qué hueso va el arma del cuerpo, cuánto sobresale y qué ancho de estela deja */
const PEGA: Record<Arma, [string, string, number, number]> = { puno_l: ['lowerarm_l', 'middle_01_l', .05, .26], puno_r: ['lowerarm_r', 'middle_01_r', .05, .26], pie_l: ['calf_l', 'ball_l', .07, .44], pie_r: ['calf_r', 'ball_r', .07, .44], escudo: ['lowerarm_l', 'middle_01_l', .10, .50] };

// La esfera de reposo solo ordena el dibujo. El descarte se activa más
// abajo cuando se dispone de una caja animada que incluye la tela y la tinta.
function preparaPiel(piel: THREE.SkinnedMesh) {
  piel.frustumCulled = false;
  const g = piel.geometry;
  if (!g.boundingSphere) g.computeBoundingSphere();
  piel.boundingSphere = g.boundingSphere!.clone();
}

/** Un arma que da casi la vuelta entera solo deja estela en el último tramo, `giro` radianes: así no dibuja un anillo alrededor de quien pega. */
function sinVuelta(c: Camino, giro: number): Camino {
  const N = c.punta.length, eje = (i: number) => c.punta[i].clone().sub(c.mano[i]).normalize(); let i0 = N - 1; for (let g = 0; i0 > 0 && g < giro; i0--) g += eje(i0).angleTo(eje(i0 - 1)); if (!i0) return c;
  return empieza(c, i0);
}
/** La misma estela, solo de la muestra `i0` a la `i1`. */
function empieza(c: Camino, i0: number, i1 = c.punta.length - 1): Camino {
  const N = c.punta.length, toma = (l: THREE.Vector3[]) => Array.from({ length: N }, (_, i) => { const x = i0 + (i1 - i0) * i / (N - 1), k = Math.min(N - 2, Math.floor(x)); return l[k].clone().lerp(l[k + 1], x - k); }), t = (i: number) => c.desde + (c.hasta - c.desde) * i / (N - 1);
  return { ...c, desde: t(i0), hasta: t(i1), mano: toma(c.mano), punta: toma(c.punta) };
}
/** Quita de la estela la carga y la recogida: solo pinta el tajo mientras la punta sigue su dirección, y lo acaba en punta. Entera dibujaba una «Z» en el aire y se cortaba en cuadrado. */
function sinCarga(c: Camino, desde: number): Camino {
  const N = c.punta.length, va = (i: number) => c.punta[Math.min(N - 1, i + 2)].clone().sub(c.punta[Math.max(0, i - 2)]), d = Math.min(N - 3, Math.ceil((desde - c.desde) / (c.hasta - c.desde) * (N - 1)) + 4), rumbo = va(d).normalize();
  let i0 = d; for (; i0 > 0; i0--) { const v = va(i0 - 1), largo = v.length(); if (v.dot(rumbo) < largo * .35) break; rumbo.addScaledVector(v.normalize(), .35).normalize(); }
  let i1 = d; const golpe = va(d).normalize(); for (rumbo.copy(golpe); i1 < N - 1; i1++) { const v = va(i1 + 1), largo = v.length(); if (v.dot(rumbo) < largo * .35 || v.dot(golpe) < -largo * .1) break; rumbo.addScaledVector(v.normalize(), .35).normalize(); }
  const e = empieza(c, i0, Math.max(i1, d + 2)); e.mano.forEach((m, i) => { const t = i / (N - 1), w = THREE.MathUtils.smoothstep(t, -.05, .4) * (1 - THREE.MathUtils.smoothstep(t, .78, 1.04)); m.lerp(e.punta[i], 1 - w); });
  return e;
}

/** golpes que solo existen para uno de los héroes */ const GOLPES_PROPIOS = /^(rai|xia|err|ren|kir|cap|esp|lan|hac|dob|man|mar|ver)_/;

export class Taller {
  // El encuadre y el cono se miden en reposo una vez por traje.
  readonly encuadres: Record<Traje, ReturnType<typeof mideTraje>>;
  readonly sombreros: Partial<Record<Traje, Cono>>;
  readonly caminos = new Map<string, Camino[]>(); readonly clips = new Map<string, THREE.AnimationClip>();
  private cuerpo: THREE.Group; private katana: THREE.Object3D; private ronin: THREE.Group; private shinobi: THREE.Group; private deJefe: THREE.Group; /** el jefe de este escenario */ readonly jefe: Jefe; private neon: THREE.Object3D; /** cómo cuelga la tela de cada traje */ readonly patrones: Partial<Record<Traje, Patron>>; private agarre: THREE.Matrix4; readonly movimientos: Movimientos; /** los de quien juega, si lleva escudo */ private movimientosYo?: Movimientos; readonly giros?: Giros; readonly escudo?: THREE.Object3D; readonly heroe: Heroe;
  /** Quien juega con otro cuerpo (Kira) lo trae aquí, con sus animaciones; los demás usan el del guerrero. */ private suyo: { cuerpo: THREE.Object3D; clips: Map<string, THREE.AnimationClip>; agarre: THREE.Matrix4; izquierda: THREE.Matrix4 };
  /** Un jefe con cuerpo y golpes propios (el Verdugo). */ private deEl?: { cuerpo: THREE.Object3D; clips: Map<string, THREE.AnimationClip>; agarre: THREE.Matrix4; arma: THREE.Object3D; movimientos: Movimientos; asta: AstaMontada };
  /** la izquierda respecto a la derecha, para quien empuña a dos manos */ readonly dosManos?: THREE.Matrix4; /** un arma larga: por dónde resbala la izquierda */ readonly asta?: AstaMontada; /** lleva otra hoja igual en la izquierda */ readonly pareja: boolean; /** coletas y bufandas que cuelgan sueltas */ readonly coletas?: Coletas;
  private constructor(cuerpo: THREE.Group, clips: THREE.AnimationClip[], katana: THREE.Object3D, ronin: THREE.Group, neon: THREE.Object3D, shinobi: THREE.Group, deJefe: THREE.Group, jefe: Jefe, heroe: Heroe, otro?: { cuerpo: THREE.Object3D; clips: THREE.AnimationClip[] }, /** sin rivales no hacen falta las estelas */ mide = true, elJefe?: { cuerpo: THREE.Object3D; clips: THREE.AnimationClip[]; arma: THREE.Object3D }) {
    this.heroe = heroe; this.pareja = heroe === 'ren' || PROPIO[heroe].mano?.manos === 'pareja'; this.cuerpo = cuerpo; this.katana = katana; this.ronin = ronin; this.neon = neon; this.shinobi = shinobi; this.deJefe = deJefe; this.jefe = jefe; clips.forEach(c => this.clips.set(c.name, c));
    const base = otro?.cuerpo ?? cuerpo, comunes = otro?.clips ?? clips; let suyos: THREE.AnimationClip[] | undefined;
    if (heroe === 'rai') { const rai = deRai(cuerpo, clips); suyos = rai.clips; this.giros = rai.giros; this.escudo = sueltaEscudo(ronin); } else if (heroe !== 'guerrero') { const h = PROPIO[heroe].crea!(base, comunes); suyos = h.clips; this.asta = h.asta; }
    if (suyos) { this.movimientosYo = new Movimientos(clone(base), suyos); for (const c of suyos) if (PROPIO[heroe].clips!.test(c.name)) this.clips.set(c.name, c); }
    this.patrones = { yo: cortaFalda(ronin), rival: cortaFalda(shinobi), jefe: cortaFalda(deJefe) }; if (heroe === 'xiake' && this.patrones.yo) this.patrones.yo.ancha = true;
    let hay = 0; ronin.traverse(o => { if (o instanceof THREE.SkinnedMesh) hay = o.skeleton.bones.length; }); this.coletas = cortaColas(ronin, hay + (this.patrones.yo?.reposo.length ?? 0));
    this.encuadres = { yo: mideTraje(ronin), rival: mideTraje(shinobi), jefe: mideTraje(deJefe) };
    this.sombreros = { yo: PROPIO[heroe].crea ? undefined : mideSombrero(ronin), rival: mideSombrero(shinobi) };      // los jefes no llevan sombrero de ala
    this.agarre = this.empuna(cuerpo, this.clips.get('Sword_Idle')!, 'r'); const mios = new Map((suyos ?? clips).map(c => [c.name, c]));
    this.suyo = { cuerpo: base, clips: mios, agarre: otro ? this.empuna(base, mios.get('Sword_Idle')!, 'r') : this.agarre, izquierda: this.pareja || heroe === 'errante' ? this.empuna(base, mios.get('Sword_Idle')!, 'l') : this.agarre };
    if (heroe === 'errante') this.dosManos = this.agarre.clone().multiply(new THREE.Matrix4().makeTranslation(0, -.086, 0)).multiply(this.suyo.izquierda.clone().invert());
    if (elJefe) { const { crea, clips: SUYOS } = JEFES[jefe].propio!, { clips: suyosDeEl, asta } = crea(elJefe.cuerpo, elJefe.clips), mapa = new Map(suyosDeEl.map(c => [c.name, c])); apagaLlama(elJefe.arma); this.deEl = { cuerpo: elJefe.cuerpo, clips: mapa, agarre: this.empuna(elJefe.cuerpo, elJefe.clips.find(c => c.name === 'Sword_Idle')!, 'r'), arma: elJefe.arma, movimientos: new Movimientos(clone(elJefe.cuerpo), suyosDeEl), asta }; for (const c of suyosDeEl) if (SUYOS.test(c.name)) this.clips.set(c.name, c); }
    if (mide) this.mide(); this.movimientos = new Movimientos(clone(cuerpo), clips);
  }
  static async abre(jefe: Jefe = 'kitsune', heroe: Heroe = 'guerrero') {
    const c = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder), suyo = PROPIO[heroe].cuerpo, el = JEFES[jefe].propio, [g, k, r, n, s, z, ...mas] = await Promise.all([guerreroUrl, katanaUrl, PROPIO[heroe].url, PROPIO[heroe].espada || katanaUrl, shinobiUrl, JEFES[jefe].url, ...el ? [el.cuerpo, el.arma] : [], ...suyo ? [suyo] : []].map(u => c.loadAsync(u))), [b, a] = el ? mas : [], o = mas[el ? 2 : 0];
    return new Taller(g.scene, [...g.animations, ...marciales(g.scene, g.animations), ...reposos(g.scene, g.animations)], k.scene, r.scene, PROPIO[heroe].espada ? n.scene : new THREE.Group(), s.scene, z.scene, jefe, heroe, o && { cuerpo: o.scene, clips: [...o.animations, ...marciales(o.scene, o.animations)] }, true, b && { cuerpo: b.scene, clips: b.animations, arma: a.scene });
  }
  /** Solo quien juega, para la página de inicio: ni rivales, ni jefe, ni estelas. */
  static async escaparate(heroe: Heroe) {
    const c = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder), yo = PROPIO[heroe], nada = () => new THREE.Group(), [g, r, n, o] = await Promise.all([guerreroUrl, yo.url, yo.espada, yo.cuerpo].map(u => u ? c.loadAsync(u) : undefined));
    return new Taller(g!.scene, [...g!.animations, ...marciales(g!.scene, g!.animations), ...reposos(g!.scene, g!.animations)], nada(), r!.scene, n?.scene ?? nada(), nada(), nada(), 'kitsune', heroe, o && { cuerpo: o.scene, clips: [...o.animations, ...marciales(o.scene, o.animations)] }, false);
  }
  /** Coloca la empuñadura en el hueco del puño cerrado: a lo ancho de los nudillos, con el filo hacia donde pega la mano. */
  private empuna(cuerpo: THREE.Object3D, clip: THREE.AnimationClip, l: 'l' | 'r') {
    const m = new THREE.AnimationMixer(cuerpo); m.clipAction(clip).play(); m.setTime(.2); cuerpo.updateMatrixWorld(true);
    const p = (n: string) => cuerpo.getObjectByName(`${n}_${l}`)!.getWorldPosition(new THREE.Vector3()), mano = cuerpo.getObjectByName('hand_' + l)!;
    const hoja = p('index_01').sub(p('pinky_01')).normalize(), nudillo = p('middle_01'), filo = nudillo.clone().sub(p('hand')); filo.addScaledVector(hoja, -filo.dot(hoja)).normalize();
    const palma = p('middle_03').add(p('ring_03')).multiplyScalar(.5).sub(nudillo); palma.addScaledVector(hoja, -palma.dot(hoja)); palma.addScaledVector(filo, -palma.dot(filo)).normalize();
    const centro = p('index_01').add(p('pinky_01')).multiplyScalar(.5).addScaledVector(palma, .026).addScaledVector(filo, -.012);
    const x = new THREE.Vector3().crossVectors(hoja, filo), agarre = new THREE.Matrix4().makeBasis(x, hoja, filo).setPosition(centro).premultiply(mano.matrixWorld.clone().invert());
    m.stopAllAction(); m.uncacheRoot(cuerpo); return agarre;
  }
  private mide() {
    const comun = clone(this.cuerpo), mComun = new THREE.AnimationMixer(comun), otro = this.suyo.cuerpo === this.cuerpo ? comun : clone(this.suyo.cuerpo), mOtro = otro === comun ? mComun : new THREE.AnimationMixer(otro), w = new THREE.Matrix4(), el = this.deEl, suyoDeEl = JEFES[this.jefe].propio, deEl = el && clone(el.cuerpo), mDeEl = deEl && new THREE.AnimationMixer(deEl);
    for (const [nombre, a] of Object.entries(ATAQUES)) {
      const esDeEl = !!el && suyoDeEl!.golpes.test(nombre); if (!this.clips.has(a.clip) || !esDeEl && GOLPES_PROPIOS.test(nombre) && !PROPIO[this.heroe].golpes?.test(nombre)) continue;      // los golpes de cada héroe solo se miden si es quien juega
      const mio = PROPIO[this.heroe].golpes?.test(nombre) ?? false, f = esDeEl ? deEl! : mio ? otro : comun, m = esDeEl ? mDeEl! : mio ? mOtro : mComun, mano = f.getObjectByName('hand_r')!, izquierda = f.getObjectByName('hand_l')!, agarre = esDeEl ? el.agarre : mio ? this.suyo.agarre : this.agarre;
      const punta = esDeEl ? suyoDeEl!.filo[1] : mio ? PROPIO[this.heroe].punta : .85, nace = esDeEl ? suyoDeEl!.filo[0] : mio && PROPIO[this.heroe].mano?.filo[0] || .15 * Math.min(1, punta / .85);
      m.stopAllAction(); m.clipAction((esDeEl ? el.clips : mio ? this.suyo.clips : this.clips).get(a.clip)!).reset().play();
      this.caminos.set(nombre, a.golpes.map(g => {
        if (g.con) return { ...this.traza(f, m, g.desde, g.hasta, g.con, a.avance?.[2], g.recto), principal: true, seco: g.con === 'escudo' || mio && this.heroe !== 'rai' };
        const hoja = (h: THREE.Object3D, agarre: THREE.Matrix4) => {
          const c: Camino = { desde: Math.max(0, g.desde - .09), hasta: g.hasta + .04, mano: [], punta: [] };
          for (let i = 0; i < 56; i++) { m.setTime(c.desde + (c.hasta - c.desde) * i / 55); f.updateMatrixWorld(true); w.multiplyMatrices(h.matrixWorld, agarre); c.mano.push(new THREE.Vector3(0, nace, 0).applyMatrix4(w)); c.punta.push(new THREE.Vector3(0, punta, .01).applyMatrix4(w)); }
          return esDeEl ? sinVuelta(sinCarga(c, g.desde - .04), 2.4) : mio && PROPIO[this.heroe].mano ? sinVuelta(c, this.pareja ? 2 : 2.7) : mio && HEROES[this.heroe].replica ? sinCarga(c, g.desde) : c;
        };
        if (!g.hoja) return hoja(mano, agarre); const c = hoja(izquierda, this.suyo.izquierda); if (g.hoja === 'dos') c.otra = hoja(mano, agarre); return c;
      }));
    }
  }
  /** Estela de un puño o un pie. Si barre, es como la de una hoja; si va recto, dos cintas enroscadas alrededor de su camino. */
  private traza(f: THREE.Object3D, m: THREE.AnimationMixer, desde: number, hasta: number, con: Arma, avance = 0, derecho = false): Camino {
    const [de, a, sale, ancho] = PEGA[con], N = 56, V = THREE.Vector3, c: Camino = { desde: Math.max(0, desde - (derecho ? .09 : .13)), hasta: hasta + .04, mano: [], punta: [], ancho }, ejes: THREE.Vector3[] = [];
    for (let i = 0; i < N; i++) { m.setTime(c.desde + (c.hasta - c.desde) * i / (N - 1)); f.updateMatrixWorld(true); const x = f.getObjectByName(de)!.getWorldPosition(new V()), y = f.getObjectByName(a)!.getWorldPosition(new V()), eje = y.clone().sub(x).normalize(); c.punta.push(y.addScaledVector(eje, sale)); ejes.push(eje); }
    // solo cuenta el tramo en que avanza: la recogida volvería sobre sus pasos
    let largo = 0, recto = 0, fin = N - 1; const va = new V(); for (let i = 1; i < N; i++) { va.subVectors(c.punta[i], c.punta[i - 1]); const d = va.length(); largo += d; recto += va.dot(ejes[i]); }
    if (!derecho && recto / largo < .3) {
      // si da casi la vuelta entera, solo deja estela el final: así no dibuja un anillo
      let i0 = N - 1; for (let giro = 0; i0 > 0 && giro < 3.4; i0--) giro += ejes[i0].angleTo(ejes[i0 - 1]);
      if (i0 > 0) { const toma = (l: THREE.Vector3[]) => Array.from({ length: N }, (_, i) => { const x = i0 + (N - 1 - i0) * i / (N - 1), k = Math.min(N - 2, Math.floor(x)); return l[k].clone().lerp(l[k + 1], x - k); }), e = toma(ejes); c.punta = toma(c.punta); ejes.splice(0, N, ...e); c.desde += (c.hasta - c.desde) * i0 / (N - 1); }
      c.mano = c.punta.map((p, i) => p.clone().sub(ejes[i])); return c;
    }
    let lejos = 0; c.punta.forEach((p, i) => { const d = p.distanceTo(c.punta[0]); if (d > lejos + .004) { lejos = d; fin = i; } }); c.hasta = c.desde + (c.hasta - c.desde) * fin / (N - 1);
    const centro = Array.from({ length: N }, (_, i) => { const x = fin * i / (N - 1), k = Math.min(N - 2, Math.floor(x)); return c.punta[k].clone().lerp(c.punta[k + 1], x - k); }), rumbo = centro[N - 1].clone().sub(centro[0]).normalize(); if (derecho) { const vuela = avance > 2; rumbo.copy(vuela ? new V(0, 0, 1) : ejes[fin]); lejos = vuela ? 1.7 : .8; centro.forEach((p, i) => { p.copy(centro[N - 1]).addScaledVector(rumbo, -lejos * (1 - i / (N - 1))); }); }      // una patada recta la deja a lo largo de la pierna; volando, la deja el cuerpo entero
    const u = new V(1, 0, 0).addScaledVector(rumbo, -rumbo.x).normalize(), w = new V().crossVectors(rumbo, u), vueltas = Math.min(1.5, .45 + lejos * .5), otra: Camino = { ...c, mano: [], punta: [] };
    c.punta = []; c.ancho = otra.ancho = ancho * .8; centro.forEach((p, i) => { const s = i / (N - 1), an = s * vueltas * 2 * Math.PI, d = u.clone().multiplyScalar(Math.cos(an)).addScaledVector(w, Math.sin(an)), radio = ancho * (.72 - .42 * s); for (const [k, x] of [[1, c], [-1, otra]] as const) { x.punta.push(p.clone().addScaledVector(d, radio * k)); x.mano.push(p.clone().addScaledVector(d, (radio - 1) * k)); } });
    c.otra = otra; return c;
  }
  // Un contorno por conjunto compatible, compartido por todas las copias
  // del modelo. La pasada de profundidad usa los mismos vértices sin dilatar.
  private siluetas = new Map<string, THREE.BufferGeometry>();
  entinta(piezas: THREE.Mesh[], tinta: THREE.MeshBasicMaterial, fondo = profundidad) {
    const grupos: THREE.Mesh[][] = [];
    for (const o of piezas) {
      if (!o.castShadow) continue; // el neón queda fuera de ambas pasadas
      const grupo = grupos.find(([a]) => a.parent === o.parent && a.matrix.equals(o.matrix)
        && (a.material as THREE.Material).side === (o.material as THREE.Material).side
        && (!(a instanceof THREE.SkinnedMesh) || (o instanceof THREE.SkinnedMesh &&
          a.skeleton === o.skeleton && a.bindMatrix.equals(o.bindMatrix)))
        && a.geometry.attributes.skinWeight?.array.constructor === o.geometry.attributes.skinWeight?.array.constructor);
      if (grupo) grupo.push(o);
      else grupos.push([o]);
    }
    for (const grupo of grupos) {
      const a = grupo[0], clave = grupo.map(o => o.geometry.id).join('/');
      let g = this.siluetas.get(clave);
      if (!g) {
        g = grupo.length === 1 ? a.geometry : mergeGeometries(grupo.map(o => {
          const parte = new THREE.BufferGeometry().setIndex(o.geometry.index);
          for (const n of ['position', 'normal', 'skinIndex', 'skinWeight']) {
            const atributo = o.geometry.attributes[n];
            if (atributo) parte.setAttribute(n, atributo);
          }
          return parte;
        }))!;
        if (a instanceof THREE.SkinnedMesh) g = indicesDeSilueta(g);
        this.siluetas.set(clave, g);
      }
      let c: THREE.Mesh;
      if (a instanceof THREE.SkinnedMesh) {
        const piel = new THREE.SkinnedMesh(g, tinta);
        piel.bind(a.skeleton, a.bindMatrix);
        preparaPiel(piel);
        piel.customDepthMaterial = fondo;
        alternaSilueta(piel);
        c = piel;
      } else c = new THREE.Mesh(g, tinta);
      c.matrixAutoUpdate = false;
      c.matrix.copy(a.matrix);
      const lado = (a.material as THREE.Material).side;
      const sombra = lado === THREE.DoubleSide ? lado : lado === THREE.FrontSide ? THREE.BackSide : THREE.FrontSide;
      if (tinta.shadowSide === null || tinta.shadowSide === sombra) {
        tinta.shadowSide = sombra;
        c.castShadow = true;
        for (const o of grupo) o.castShadow = false;
      }
      a.parent!.add(c);
    }
  }
  crea(tipo: Tipo) { const yo = esHeroe(tipo); return new Figura(this, tipo, clone(yo ? this.ronin : esJefe(tipo) ? this.deJefe : this.shinobi) as THREE.Group, tipo === 'rai' ? new THREE.Group() /* su espada va en el traje */ : (yo ? this.neon : tipo === this.jefe && this.deEl?.arma || this.katana).clone(true), yo ? this.suyo.agarre : tipo === this.jefe && this.deEl?.agarre || this.agarre, yo && this.pareja ? this.suyo.izquierda : undefined); }
  mueve(tipo: Tipo) { return esHeroe(tipo) && this.movimientosYo || tipo === this.jefe && this.deEl?.movimientos || this.movimientos; }
  /** por dónde resbala la izquierda de un jefe de arma larga */ astaDe(tipo: Tipo) { return tipo === this.jefe ? this.deEl?.asta : undefined; }
}

export class Figura {
  readonly raiz = new RaizDeFigura(); readonly espada = new THREE.Group(); /** la hoja de la izquierda, en quien lleva dos */ otra?: THREE.Group; readonly tipo: Tipo; readonly cabeza: THREE.Object3D; readonly pecho: THREE.Object3D;
  destello = 0; aviso = 0; /** golpe rojo: enciende el filo y el contorno */ private rojo = 0; private engorda = { value: 1 }; private lineas: THREE.MeshBasicMaterial[] = []; private acero: THREE.Color[] = []; private giro?: number; readonly cuerpo: Cuerpo; /** aparta la hoja del sombrero, si lo lleva */ readonly ala?: Ala; /** la tela del faldón, si lo lleva */ readonly falda?: Falda; /** coleta, lazo y bufanda */ readonly colas?: Colas; /** el escudo de Rai */ readonly escudo?: Escudo; private malla: THREE.Group;
  /** metros que la mano del Verdugo ha corrido por el mango */ corrida = 0;
  /** Al pelear con puños y pies la katana se empuña del revés, con la hoja pegada al antebrazo. `enves`, de 0 a 1. */ private enves = 0; private agarre: THREE.Matrix4; private vuelta = new THREE.Quaternion(); private giroEspada = new THREE.Matrix4(); private base = new THREE.Matrix4();
  private readonly giroAgarre = new THREE.Quaternion();
  private readonly luzFilo = new THREE.Color();
  private trajes: THREE.MeshToonMaterial[] = []; /** los trazos de la máscara del jefe, que se encienden cuando se enfurece */ private marcas?: THREE.MeshToonMaterial; /** las líneas de luz de Kurogane */ private circuitos: THREE.MeshBasicMaterial[] = []; private furia = 0; private filo: THREE.MeshToonMaterial[] = []; private todos: THREE.Material[] = [];
  constructor(taller: Taller, tipo: Tipo, cuerpo: THREE.Group, katana: THREE.Object3D, agarre: THREE.Matrix4, /** dónde empuña la izquierda su propia hoja */ izquierda?: THREE.Matrix4) {
    this.tipo = tipo; this.malla = cuerpo; this.agarre = agarre; const linea = contorno(.0034, this.engorda), fina = contorno(.0022, this.engorda), tinte = TINTE[tipo] ?? {}, mallas: THREE.Mesh[] = [];
    cuerpo.traverse(o => { if (o instanceof THREE.SkinnedMesh) mallas.push(o); }); const sueltas: THREE.Mesh[] = [], correas: THREE.Mesh[] = []; cuerpo.traverse(o => { if (o instanceof THREE.Mesh && !(o instanceof THREE.SkinnedMesh)) correas.push(o); });
    const traje = trajeDe(tipo), cono = taller.sombreros[traje];
    const yo = esHeroe(tipo), vivo = VIVO[tipo], patron = taller.patrones[traje], TABLA = tablaDe(tipo), pieza = (o: THREE.Mesh) => {
      const de = o.material as THREE.MeshStandardMaterial, luz = de.name.startsWith('neon'), [k, borde, liso] = TABLA[de.name] ?? TABLA.placa, c = tinte[de.name] ?? [1, 1, 1];
      const m = luz ? new THREE.MeshBasicMaterial({ color: tipo === 'kurogane' ? ROJO : tipo === 'verdugo' ? FUEGO : yo && PROPIO[tipo].luz || NEON, toneMapped: false, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -60 /* por delante de la tinta de los surcos */ }) : dibujado(de.map ? new THREE.Color(k[0] * c[0], k[1] * c[1], k[2] * c[2]) : liso, { map: de.map, normalMap: de.normalMap, side: FORRADOS.test(tipo) && (de.name === 'tela' || de.name === 'carmin') ? THREE.FrontSide : de.side }, borde, vivo?.[de.name] ?? 0);
      if (vivo) for (const t of [de.map, de.normalMap]) if (t) t.anisotropy = 8;      // el cepillado y los remaches aguantan de lado
      const pintura = de.name === 'pintura' && tipo !== 'rai'; if (pintura) { m.polygonOffset = true; m.polygonOffsetFactor = -2; m.polygonOffsetUnits = -40; this.marcas = m as THREE.MeshToonMaterial; }      // trazos sobre la máscara: sin tinta propia
      if (luz && (tipo === 'kurogane' || tipo === 'verdugo')) this.circuitos.push(m as THREE.MeshBasicMaterial);
      if (de.name === 'arma_acero') { this.filo.push(m as THREE.MeshToonMaterial); this.acero.push((m as THREE.MeshToonMaterial).color.clone()); }
      m.name = de.name; o.material = m; o.castShadow = !luz && !pintura; o.receiveShadow = !luz; this.todos.push(m); if (m instanceof THREE.MeshToonMaterial) this.trajes.push(m); return !luz;
    };
    if (patron) { this.falda = new Falda(patron, (mallas[0] as THREE.SkinnedMesh).skeleton); for (const o of mallas as THREE.SkinnedMesh[]) o.skeleton = this.falda.esqueleto; }
    if (yo && taller.coletas) { this.colas = new Colas(taller.coletas, (mallas[0] as THREE.SkinnedMesh).skeleton); for (const o of mallas as THREE.SkinnedMesh[]) o.skeleton = this.colas.esqueleto; }
    for (const o of mallas as THREE.SkinnedMesh[]) {
      // SkeletonUtils clona el esqueleto por pieza. Si la unión es idéntica,
      // toda la armadura y su tinta pueden leer una sola textura de huesos.
      o.skeleton = this.raiz.comparte(o.skeleton);
      preparaPiel(o);
      pieza(o); if (tipo === 'xiake' && patron) { const m = o.material as THREE.Material; if (!DEBAJO.has(m.name)) { m.side = THREE.FrontSide; porCapas(m, patron.huesos, .028, -.012, .010); } else if (m.name === 'traje') porCapas(m, patron.huesos, -.030, 0, 0); }
      if (FORRADOS.test(tipo) && patron) { const m = o.material as THREE.Material; if (ENCIMA[tipo]!.includes(m.name)) porCapas(m, patron.huesos, .028, -.012, .006); else if (m.name === 'carmin' && tipo === 'ren' || m.name === 'traje' || m.name === 'mimbre') porCapas(m, patron.huesos, -.030, 0, 0); }
    }
    if (tipo === 'rai' && taller.escudo) { const e = taller.escudo.clone(true); e.traverse(o => { if (o instanceof THREE.Mesh) sueltas.push(o); }); this.escudo = new Escudo(taller.giros!, this.raiz, cuerpo, e); }
    for (const o of [...sueltas, ...correas]) pieza(o); taller.entinta(sueltas, fina); taller.entinta(correas, fina);
    if ((tipo === 'xiake' || FORRADOS.test(tipo)) && patron) porCapas(fina, patron.huesos, -.050, 0, 0);
    taller.entinta(mallas, traje === 'rival' ? linea : fina, traje === 'jefe' ? profundidadPlisada : undefined);
    if (this.raiz.esqueletos.length === 1) {
      encuadraTraje(cuerpo, this.raiz.esqueletos[0], taller.encuadres[traje]);
    }
    const COLOR = esJefe(tipo) ? JEFES[tipo].katana : KATANA, piezas: THREE.Mesh[] = [];
    const otra = izquierda && katana.clone(true); for (const k of [katana, otra]) k?.traverse(o => { if (o instanceof THREE.Mesh) piezas.push(o); });
    for (const o of piezas) { if (yo || tipo === 'verdugo') { pieza(o); continue; } const n = (o.material as THREE.Material).name, m = dibujado(COLOR[n]?.[0] ?? '#888', {}, COLOR[n]?.[1] ?? .5); o.material = m; o.castShadow = true; if (n === 'filo' || n === 'acero') { this.filo.push(m); this.acero.push(m.color.clone()); } this.todos.push(m); }
    taller.entinta(piezas, fina);
    this.todos.push(linea, fina); this.lineas.push(linea, fina); this.espada.add(katana); this.espada.matrixAutoUpdate = false; this.espada.matrix.copy(agarre); cuerpo.getObjectByName('hand_r')!.add(this.espada);
    if (otra) { const g = this.otra = new THREE.Group(); g.add(otra); g.matrixAutoUpdate = false; g.matrix.copy(izquierda!); cuerpo.getObjectByName('hand_l')!.add(g); }
    this.cabeza = cuerpo.getObjectByName('head')!; this.pecho = cuerpo.getObjectByName('spine_03')!; this.raiz.add(cuerpo); this.raiz.scale.setScalar(FICHAS[tipo].escala); this.cuerpo = new Cuerpo(taller.mueve(tipo), this.raiz, cuerpo, tipo); if (yo) { this.cuerpo.dosManos = taller.dosManos; this.cuerpo.asta = taller.asta; } else this.cuerpo.asta = taller.astaDe(tipo);
    // la hoja sale por el lado del meñique y vuelve hacia el codo, algo separada del brazo
    const mano = cuerpo.getObjectByName('hand_r')!, codo = cuerpo.getObjectByName('lowerarm_r')!, piel = mallas[0] as THREE.SkinnedMesh, inversa = (n: string) => piel.skeleton.boneInverses[piel.skeleton.bones.findIndex(h => h.name === n)], brazo = new THREE.Vector3().setFromMatrixPosition(inversa(codo.name).clone().invert()).applyMatrix4(inversa(mano.name)).normalize();
    const alReves = agarre.clone().invert(); brazo.transformDirection(alReves); const meta = new THREE.Vector3(0, -.62, 0).add(brazo).normalize(); this.vuelta.setFromRotationMatrix(new THREE.Matrix4().makeRotationX(Math.PI)); this.vuelta.premultiply(new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, -1, 0), meta));
    if (cono) this.ala = new Ala(cono, this.cabeza, cuerpo.getObjectByName('hand_r')!, this.espada, agarre);
  }
  /** `mira`: hacia dónde vuelve la cabeza, en el mundo */
  sigue(l: Luchador, dt: number, quieto: boolean, mira?: THREE.Vector3) {
    this.giro = this.giro === undefined ? l.giro : this.giro + giroCorto(l.giro - this.giro) * (1 - Math.exp(-20 * dt)); this.raiz.rotation.y = this.giro; this.raiz.position.set(l.x, l.y + (l.suelo ?? 0), l.z);
    const t = quieto && this.destello > 0 ? .045 : 0; this.malla.position.set((Math.random() - .5) * t, 0, (Math.random() - .5) * t);
    this.cuerpo.paso(l, dt, FICHAS[this.tipo].escala, mira);
    this.escudo?.paso(l.clip, l.serie, l.tClip, dt, this.cuerpo.tReposo); const marcial = DEL_REVES.has(l.clip) ? 1 : 0; if (this.enves !== marcial) { this.enves += (marcial - this.enves) * (1 - Math.exp(-(marcial ? 26 : 13) * dt)); if (Math.abs(marcial - this.enves) < .003) this.enves = marcial; this.base.copy(this.agarre).multiply(this.giroEspada.makeRotationFromQuaternion(this.giroAgarre.identity().slerp(this.vuelta, this.enves))); this.ala?.empuna(this.base); this.espada.matrix.copy(this.base); this.espada.matrixWorldNeedsUpdate = true; }
    if (this.tipo === 'verdugo') { const meta = l.estado === 'ataque' && l.clip !== 'Ver_Rugido' || l.estado === 'guardia' ? CORRE : 0; if (Math.abs(meta - this.corrida) > 1e-4) { this.corrida += (meta - this.corrida) * (1 - Math.exp(-(meta ? 11 : 6) * dt)); this.espada.matrix.copy(this.agarre).multiply(this.giroEspada.makeTranslation(0, this.corrida, 0)); this.espada.matrixWorldNeedsUpdate = true; } }
    this.ala?.paso(dt); this.falda?.paso(dt, this.giro, l.suelo); this.colas?.paso(dt, l.suelo);
    this.destello = Math.max(0, this.destello - dt * 7); this.aviso = Math.max(0, this.aviso - dt * 1.8); for (const m of this.trajes) m.emissive.setRGB(1, .55, .38).multiplyScalar(this.destello * this.destello * (esHeroe(this.tipo) ? .09 : .2)); const a = l.estado === 'ataque' ? l.ataque : undefined, arde = a?.rojo && l.tClip < a.golpes[0].hasta ? 1 : 0; this.rojo += (arde - this.rojo) * (1 - Math.exp(-(arde ? 16 : 9) * dt)); if (this.rojo < .004) this.rojo = 0;
    if (this.marcas || this.circuitos.length) this.furia += ((l.furia && l.estado !== 'muerto' ? 1 : 0) - this.furia) * (1 - Math.exp(-3 * dt));
    if (this.marcas) this.marcas.emissive.r += this.furia * (1.1 + .25 * Math.sin(l.t * 5));
    for (const m of this.circuitos) m.color.copy(this.tipo === 'verdugo' ? FUEGO : ROJO).lerp(this.tipo === 'verdugo' ? VIVA : ASCUA, this.furia * (.82 + .18 * Math.sin(l.t * 5))).multiplyScalar(l.estado === 'muerto' ? Math.max(.12, 1 - l.t * .9) : 1);
    for (const m of this.filo) m.emissive.setRGB(1, .22, .06).multiplyScalar(this.aviso * 1.6 * (1 - this.rojo)).add(this.luzFilo.setRGB(1.5, 0, .015).multiplyScalar(this.rojo));
    this.filo.forEach((m, i) => m.color.copy(this.acero[i]).lerp(BRASA, this.rojo));
    const late = this.rojo * (.86 + .14 * Math.sin(l.t * 26)); this.engorda.value = 1 + this.rojo * 1.5; for (const m of this.lineas) m.color.copy(TINTA).lerp(PELIGRO, late);
    const queda = l.estado === 'muerto' && !esHeroe(l.tipo) ? Math.max(0, 1 - Math.max(0, l.t - 2.2) / 1.2) : 1; if (queda < 1) for (const m of this.todos) { if (!m.alphaHash) { m.alphaHash = true; m.needsUpdate = true; } m.opacity = queda; } this.raiz.visible = queda > 0;
  }
  /** deja compilados sus materiales a medio deshacer; hay que conservar la figura para que no se pierdan */
  deshace(si: boolean) { for (const m of this.todos) { m.alphaHash = si; m.needsUpdate = true; } }
  suelta() {
    this.raiz.removeFromParent();
    this.raiz.esqueletos.forEach(s => s.dispose());
    this.todos.forEach(m => m.dispose());
  }
}
