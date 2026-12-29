// Los golpes de Rai, el caballero: espada ancha en la derecha y el escudo en la izquierda, que también pega. Se construyen como los
// puños y patadas (marcial.ts): unas pocas posturas clave por golpe y cinemática inversa. El modelo no cambia.
//
// La espada se dirige con `hoja` (hacia dónde apunta) y el escudo con `cara` (hacia dónde mira) y `alza` (hacia dónde queda su
// cabecera), siempre en los ejes del personaje: Y arriba, frente a +Z, su izquierda a +X.
import * as THREE from 'three';
import { marciales, type Clave, type Tres } from './marcial.ts';

const LADO: Tres = [.42, 0, 1], RECTO: Tres = [0, 1, 0];
/** La guardia: el escudo por delante, derecho y separado del cuerpo, y la espada baja a su costado. Los pies pisan donde los deja la de siempre. */
const G = (t: number, vuelta = 0): Clave => ({
  t, cad: [0, .84, -.02, -22 + vuelta, 6, 0], pecho: [-34 + vuelta, 10, 0], mi: { c: [.17, -.20, .38], codo: [.8, -1, -.2], giro: 10 }, md: { c: [-.20, -.22, .16], codo: [-.8, -.7, -.7], giro: 10, hoja: [-.10, .62, .78] },
  pi: { s: [.24, .31, vuelta, 0], flex: 20 }, pd: { s: [-.28, -.19, -45 + vuelta, 8], flex: 20 }, cara: LADO, alza: RECTO
});

export const GOLPES_RAI: Record<string, Clave[]> = {
  Rai_Guardia: [G(0),
    { t: .30, cad: [.0, .78, .0, -26, 9, 0], pecho: [-40, 15, 0], mi: { c: [.02, -.09, .45], codo: [.9, -1, .1], giro: 10 }, md: { c: [-.24, -.16, .02], codo: [-.9, -.6, -.7], giro: 10, hoja: [-.12, .45, .88] }, cara: [.02, .05, 1] },
    { t: .52, cad: [.0, .775, .01, -26, 9, 0], pecho: [-40, 15, 0], mi: { c: [.02, -.08, .46], codo: [.9, -1, .1], giro: 10 } },
    { t: .70, cad: [.0, .775, .01, -26, 9, 0], pecho: [-40, 15, 0] }],

  // ---------------------------------------------------------------- espada
  // Del hombro derecho a la cadera izquierda.
  Rai_Tajo: [G(0),
    { t: .13, cad: [-.05, .82, -.07, -32, 3, -3], pecho: [-62, 1, -5], md: { c: [-.34, .20, -.04], codo: [-1, -.3, -.4], giro: 0, hoja: [-.25, .62, -.74] }, mi: { c: [.20, -.16, .32], codo: [.9, -1, -.2], giro: 10 } },
    { t: .205, cad: [.0, .81, .04, -6, 6, 0], pecho: [-16, 10, 0], md: { m: [-.26, .16, .46], codo: [-1, -.4, .0], giro: -20, hoja: [-.45, .70, .55] } },
    { t: .27, cad: [.05, .80, .12, 14, 8, 2], pecho: [22, 16, 4], md: { m: [.04, -.04, .62], codo: [-.9, -.8, .1], giro: -40, hoja: [.18, .10, .98] }, pd: { s: [-.27, -.17, -18, 34], flex: 20 } },
    { t: .335, cad: [.06, .79, .13, 24, 9, 3], pecho: [46, 20, 6], md: { m: [.32, -.30, .42], codo: [-.7, -.9, .3], giro: -40, hoja: [.80, -.42, .42] }, mi: { c: [.30, -.20, .14], codo: [1, -.9, -.5], giro: 10 }, cara: [.85, 0, .5] },
    { t: .44, cad: [.05, .80, .11, 20, 9, 2], pecho: [42, 19, 5], md: { m: [.36, -.38, .30], codo: [-.6, -.9, .3], giro: -40, hoja: [.86, -.46, .10] } },
    { t: .58, cad: [.02, .83, .03, -8, 7, 0], pecho: [-4, 13, 0], md: { m: [.02, -.34, .42], codo: [-.8, -.8, -.1], giro: -10, hoja: [.40, .10, .90] }, mi: { c: [.20, -.20, .32], codo: [.8, -1, -.2], giro: 10 }, cara: LADO, pd: { s: [-.28, -.19, -36, 16], flex: 20 } }, G(.72)],
  // Del revés: el escudo se abre a su izquierda y la hoja barre hasta la derecha.
  Rai_Reves: [G(0),
    { t: .12, cad: [.05, .81, .02, 18, 8, 2], pecho: [44, 15, 4], md: { m: [.32, -.06, .30], codo: [-.7, -.9, .3], giro: 60, hoja: [.80, .52, -.28] }, mi: { c: [.30, -.22, .20], codo: [1, -.9, -.4], giro: 10 }, cara: [.80, 0, .6], pd: { s: [-.27, -.17, -20, 30], flex: 20 } },
    { t: .195, cad: [.03, .81, .10, 2, 6, 0], pecho: [18, 12, 2], md: { m: [.16, -.02, .54], codo: [-.9, -.7, .2], giro: 60, hoja: [.72, .22, .65] } },
    { t: .26, cad: [.0, .81, .13, -18, 6, 0], pecho: [-18, 12, 0], md: { m: [-.12, -.03, .68], codo: [-1, -.6, 0], giro: 60, hoja: [-.04, .08, 1] } },
    { t: .33, cad: [-.03, .81, .12, -36, 5, -2], pecho: [-54, 11, -4], md: { m: [-.52, -.02, .38], codo: [-.7, -.8, -.5], giro: 50, hoja: [-.88, .10, .45] }, pd: { s: [-.28, -.19, -52, 10], flex: 20 } },
    { t: .45, cad: [-.03, .82, .08, -40, 5, -2], pecho: [-62, 10, -4], md: { m: [-.60, -.06, .10], codo: [-.5, -.9, -.6], giro: 40, hoja: [-.96, .16, -.16] }, mi: { c: [.22, -.20, .34], codo: [.8, -1, -.2], giro: 10 }, cara: LADO },
    { t: .60, cad: [.0, .83, .01, -28, 6, 0], pecho: [-44, 10, 0], md: { c: [-.28, -.20, .12], codo: [-.8, -.8, -.7], giro: 20, hoja: [-.50, .50, .70] } }, G(.74)],
  // Estocada a fondo: el escudo se aparta, el brazo se estira y la hoja va recta.
  Rai_Estocada: [G(0),
    { t: .17, cad: [-.06, .79, -.13, -40, 4, 0], pecho: [-72, 6, 0], md: { c: [-.28, -.16, -.10], codo: [-.7, -.2, -1], giro: 0, hoja: [.02, .06, 1] }, mi: { c: [.06, -.12, .44], codo: [.9, -1, 0], giro: 10 }, cara: [.05, 0, 1] },
    { t: .25, cad: [.02, .76, .10, -4, 8, 0], pecho: [-8, 14, 0], md: { m: [-.12, -.12, .36], codo: [-.8, -.9, -.3], giro: 0, hoja: [.01, .02, 1] }, mi: { c: [.26, -.18, .30], codo: [1, -.9, -.2], giro: 10 }, cara: [.6, 0, .8], pi: { s: [.22, .44, 4, 0], flex: 10 } },
    { t: .32, cad: [.04, .70, .26, 26, 10, 0], pecho: [54, 18, 2], md: { m: [.02, -.05, .84], codo: [-.7, -1, 0], giro: 0, hoja: [.0, -.02, 1] }, mi: { c: [.42, -.24, -.02], codo: [1, -.7, -.7], giro: 10 }, cara: [1, 0, .05], pi: { s: [.22, .60, 6, 0], flex: 10 }, pd: { s: [-.28, -.17, 0, 44], flex: 20 } },
    { t: .46, cad: [.04, .69, .27, 28, 10, 0], pecho: [57, 18, 2], md: { m: [.02, -.05, .84], codo: [-.7, -1, 0], giro: 0, hoja: [.0, -.03, 1] } },
    { t: .66, cad: [.02, .78, .10, 0, 8, 0], pecho: [4, 14, 0], md: { m: [-.16, -.20, .44], codo: [-.8, -.8, -.3], giro: 5, hoja: [-.05, .25, .95] }, mi: { c: [.24, -.20, .30], codo: [.8, -1, -.2], giro: 10 }, cara: LADO, pi: { k: [.10, -.66, .16], flex: 15 }, pd: { s: [-.28, -.19, -30, 16], flex: 20 } }, G(.92)],
  // Mandoble: por encima de la cabeza y abajo, con todo el tronco detrás.
  Rai_Mandoble: [G(0),
    { t: .24, cad: [-.03, .87, -.09, -24, -6, 0], pecho: [-40, -13, 0], md: { m: [-.14, .38, -.02], codo: [-1, .1, .2], giro: 0, hoja: [.06, .22, -.97] }, mi: { c: [.14, -.10, .42], codo: [.9, -1, 0], giro: 10 }, cara: [.25, .1, 1], pd: { s: [-.28, -.19, -45, 4], flex: 20 } },
    { t: .355, cad: [.0, .84, .05, -6, 4, 0], pecho: [-10, 6, 0], md: { m: [-.10, .36, .34], codo: [-1, -.1, .4], giro: 0, hoja: [.02, .86, .50] }, pi: { k: [.08, -.60, .30], flex: 0 } },
    { t: .43, cad: [.03, .77, .15, 8, 14, 0], pecho: [14, 27, 0], md: { m: [-.01, -.02, .66], codo: [-1, -.6, .2], giro: 0, hoja: [.0, .10, 1] }, mi: { c: [.30, -.18, .18], codo: [1, -.9, -.4], giro: 10 }, cara: [.8, 0, .6], pi: { s: [.24, .40, 4, 0], flex: 10 }, pd: { s: [-.27, -.17, -20, 34], flex: 20 } },
    { t: .50, cad: [.03, .73, .16, 12, 18, 0], pecho: [20, 36, 0], md: { m: [.04, -.40, .52], codo: [-.9, -.7, .1], giro: 0, hoja: [.06, -.52, .85] } },
    { t: .64, cad: [.03, .74, .15, 11, 17, 0], pecho: [18, 34, 0], md: { m: [.04, -.42, .50], codo: [-.9, -.7, .1], giro: 0, hoja: [.06, -.54, .84] } },
    { t: .82, cad: [.0, .81, .05, -10, 9, 0], pecho: [-14, 16, 0], md: { m: [-.16, -.30, .36], codo: [-.8, -.8, -.4], giro: 5, hoja: [-.05, .20, .97] }, mi: { c: [.20, -.20, .34], codo: [.8, -1, -.2], giro: 10 }, cara: LADO, pi: { k: [.06, -.70, .10], flex: 15 }, pd: { s: [-.28, -.19, -38, 14], flex: 20 } }, G(1)],
  // Molino: vuelta entera por la espalda y la hoja llega estirada.
  Rai_Molino: [G(0),
    { t: .13, cad: [.06, .78, .06, 2, 10, 0], pecho: [28, 15, 0], md: { c: [.16, -.10, .26], codo: [-.8, -.8, .3], giro: 50, hoja: [.80, .30, -.50] }, mi: { c: [.18, -.16, .30], codo: [.9, -1, -.1], giro: 10 }, cara: [.35, 0, 1], pi: { s: [.17, .28, -20, 10], flex: 20 }, pd: { s: [-.24, -.14, -60, 40], flex: 20 } },
    { t: .27, cad: [.12, .81, .20, -140, 6, 0], pecho: [-150, 9, 0], md: { c: [-.10, -.04, .32], codo: [-1, -.7, -.1], giro: 50, hoja: [-.1, .12, -1] }, mi: { c: [.18, -.14, .30], codo: [.9, -1, -.1], giro: 10 }, cara: [-.3, 0, -1], pi: { s: [.17, .28, -120, 36], flex: 20 }, pd: { k: [-.02, -.70, -.10], flex: 25 } },
    { t: .34, cad: [.10, .81, .27, -196, 5, 0], pecho: [-212, 8, 0], md: { c: [-.52, -.02, .30], codo: [-.8, -.6, -.7], giro: 45, hoja: [.95, .10, -.2] }, cara: [-.9, 0, .3], pi: { s: [.17, .28, -165, 30], flex: 20 }, pd: { k: [-.04, -.64, .10], flex: 25 } },
    { t: .41, cad: [.07, .81, .30, -250, 5, 0], pecho: [-280, 8, 0], md: { c: [-.70, .0, .16], codo: [-.4, -.7, -.9], giro: 40, hoja: [.10, .04, 1] }, cara: [-.2, 0, 1], pi: { s: [.17, .28, -205, 24], flex: 20 }, pd: { s: [-.10, .60, -300, 0], flex: 0 } },
    { t: .49, cad: [.04, .81, .28, -296, 5, 0], pecho: [-332, 9, 0], md: { c: [-.66, -.03, .02], codo: [-.4, -.8, -.8], giro: 35, hoja: [-.90, .04, .42] }, cara: [.3, 0, 1], pi: { s: [.20, .30, -262, 20], flex: 20 }, pd: { s: [-.12, .58, -324, 6], flex: 0 } },
    { t: .72, cad: [.01, .82, .08, -360, 6, 0], pecho: [-380, 11, 0], md: { c: [-.34, -.20, .10], codo: [-.8, -.8, -.6], giro: 20, hoja: [-.60, .40, .70] }, cara: LADO, pi: { s: [.23, .31, -345, 8], flex: 20 }, pd: { k: [-.10, -.70, -.06], flex: 20 } }, G(.96, -360)],
  // Sentencia: el escudo levanta al rival y la espada cae sobre él hasta la losa.
  Rai_Sentencia: [G(0),
    { t: .14, cad: [.02, .66, .02, -30, 20, 0], pecho: [-46, 32, 0], mi: { m: [.18, -.48, .28], codo: [.9, -.6, -.6], giro: 10 }, cara: [.05, .45, .9] },
    { t: .26, cad: [.02, .86, .12, -36, -2, 0], pecho: [-54, -4, 0], mi: { m: [.08, .10, .50], codo: [.9, -.8, .1], giro: 10 }, cara: [.05, .30, .95], md: { c: [-.34, .0, -.14], codo: [-.9, -.4, -.8], giro: 0, hoja: [-.3, .5, -.8] } },
    { t: .36, cad: [.0, .92, .10, -32, -9, 0], pecho: [-46, -14, 0], mi: { m: [.10, .38, .30], codo: [.9, -.5, .3], giro: 10 }, cara: [.05, .72, .7], md: { m: [-.24, .34, -.10], codo: [-1, 0, -.1], giro: 0, hoja: [-.05, .30, -.95] }, pi: { s: [.24, .31, 0, 22], flex: 20 }, pd: { s: [-.28, -.19, -45, 26], flex: 20 } },
    { t: .56, cad: [-.02, .93, .02, -26, -11, 0], pecho: [-38, -18, 0], mi: { c: [.22, -.02, .38], codo: [1, -.8, 0], giro: 10 }, cara: [.3, .1, 1], md: { m: [-.10, .46, -.06], codo: [-1, .2, .2], giro: 0, hoja: [.05, .10, -1] } },
    { t: .72, cad: [.0, .84, .14, -4, 6, 0], pecho: [-6, 10, 0], md: { m: [-.06, .34, .40], codo: [-1, -.1, .4], giro: 0, hoja: [.0, .80, .60] }, pi: { k: [.08, -.56, .36], flex: 0 }, mi: { c: [.32, -.14, .20], codo: [1, -.8, -.4], giro: 10 }, cara: [.8, 0, .6] },
    { t: .80, cad: [.03, .66, .24, 10, 20, 0], pecho: [16, 40, 0], md: { m: [.0, -.20, .64], codo: [-1, -.6, .2], giro: 0, hoja: [.0, -.10, 1] }, pi: { s: [.23, .52, 4, 0], flex: 10 }, pd: { s: [-.26, -.16, -10, 46], flex: 20 } },
    { t: .86, cad: [.03, .56, .26, 14, 24, 0], pecho: [22, 50, 0], md: { m: [.03, -.50, .50], codo: [-.9, -.6, .1], giro: 0, hoja: [.03, -.36, .93] }, mi: { c: [.40, -.10, .02], codo: [1, -.6, -.7], giro: 10 }, cara: [1, .1, .1] },
    { t: 1.04, cad: [.03, .565, .26, 14, 24, 0], pecho: [21, 49, 0], md: { m: [.03, -.50, .50], codo: [-.9, -.6, .1], giro: 0, hoja: [.03, -.36, .93] } },
    { t: 1.28, cad: [.0, .76, .10, -8, 12, 0], pecho: [-10, 22, 0], md: { m: [-.14, -.38, .34], codo: [-.8, -.8, -.4], giro: 5, hoja: [-.08, .15, .98] }, mi: { c: [.22, -.20, .32], codo: [.8, -1, -.2], giro: 10 }, cara: LADO, pi: { k: [.06, -.62, .16], flex: 15 }, pd: { s: [-.28, -.19, -34, 18], flex: 20 } }, G(1.56)],
  // Siega: agachado tras el escudo, la hoja corta por debajo de la guardia.
  Rai_Siega: [G(0),
    { t: .15, cad: [-.02, .62, -.02, -34, 18, 0], pecho: [-62, 34, 0], md: { c: [-.44, -.22, -.04], codo: [-1, -.5, -.5], giro: -30, hoja: [-.92, -.10, -.36] }, mi: { c: [.06, -.10, .44], codo: [.9, -1, 0], giro: 10 }, cara: [.05, .1, 1] },
    { t: .225, cad: [.03, .56, .08, -8, 22, 0], pecho: [-18, 42, 0], md: { m: [-.30, -.44, .46], codo: [-1, -.4, .1], giro: -50, hoja: [-.62, -.28, .74] }, pd: { s: [-.27, -.17, -22, 34], flex: 20 } },
    { t: .29, cad: [.06, .54, .12, 14, 22, 0], pecho: [18, 44, 0], md: { m: [.02, -.48, .56], codo: [-1, -.4, .2], giro: -60, hoja: [.12, -.30, .95] }, mi: { c: [.30, -.10, .18], codo: [1, -.8, -.4], giro: 10 }, cara: [.8, .1, .6] },
    { t: .36, cad: [.07, .55, .12, 30, 20, 0], pecho: [48, 40, 0], md: { m: [.38, -.44, .40], codo: [-.8, -.6, .5], giro: -60, hoja: [.86, -.24, .44] } },
    { t: .50, cad: [.06, .60, .10, 28, 18, 0], pecho: [46, 34, 0], md: { m: [.42, -.42, .24], codo: [-.7, -.7, .4], giro: -50, hoja: [.96, -.16, .10] } },
    { t: .68, cad: [.02, .77, .03, -8, 10, 0], pecho: [-6, 18, 0], md: { m: [.0, -.36, .40], codo: [-.8, -.8, -.1], giro: -10, hoja: [.30, .20, .93] }, mi: { c: [.20, -.20, .32], codo: [.8, -1, -.2], giro: 10 }, cara: LADO, pd: { s: [-.28, -.19, -36, 16], flex: 20 } }, G(.86)],

  // ---------------------------------------------------------------- escudo
  // Embate: el hombro empuja y el escudo da de plano.
  Rai_Embate: [G(0),
    { t: .10, cad: [-.03, .80, -.09, -14, 8, 0], pecho: [-10, 13, 0], mi: { c: [.20, -.16, .24], codo: [1, -.9, -.5], giro: 10 }, cara: [.12, 0, 1] },
    { t: .20, cad: [.03, .77, .15, -44, 10, 0], pecho: [-66, 16, -3], mi: { m: [.02, -.10, .66], codo: [1, -.8, 0], giro: 10 }, cara: [.0, .04, 1], md: { c: [-.28, -.14, -.02], codo: [-.9, -.6, -.7], giro: 10, hoja: [-.35, .55, .60] }, pi: { s: [.24, .40, 0, 0], flex: 10 }, pd: { s: [-.28, -.19, -40, 34], flex: 20 } },
    { t: .29, cad: [.03, .77, .16, -46, 10, 0], pecho: [-68, 16, -3], mi: { m: [.02, -.10, .67], codo: [1, -.8, 0], giro: 10 } },
    { t: .42, cad: [.01, .81, .06, -32, 8, 0], pecho: [-48, 13, 0], mi: { c: [.14, -.18, .42], codo: [.9, -1, -.1], giro: 10 }, cara: [.25, 0, 1], pi: { k: [.08, -.72, .10], flex: 15 } }, G(.62)],
  // Del revés: cruza el escudo por delante y lo abre de golpe hacia fuera.
  Rai_Canto: [G(0),
    { t: .12, cad: [-.03, .79, .0, -44, 9, 0], pecho: [-82, 14, 0], mi: { m: [-.24, -.10, .40], codo: [.9, -.7, .5], giro: 10 }, cara: [-.55, 0, .85], pi: { s: [.24, .34, -12, 6], flex: 20 } },
    { t: .20, cad: [.02, .78, .10, -20, 9, 0], pecho: [-44, 14, 0], mi: { m: [.06, -.06, .62], codo: [.9, -.8, .1], giro: 10 }, cara: [.10, 0, 1], md: { c: [-.32, -.14, .0], codo: [-.9, -.6, -.7], giro: 10, hoja: [-.55, .50, .45] } },
    { t: .28, cad: [.06, .79, .13, 8, 7, 0], pecho: [6, 11, 2], mi: { m: [.44, -.02, .48], codo: [.7, -.9, -.4], giro: 10 }, cara: [.72, 0, .70], pd: { s: [-.27, -.17, -20, 34], flex: 20 } },
    { t: .35, cad: [.07, .80, .12, 24, 6, 0], pecho: [34, 10, 3], mi: { m: [.66, -.02, .16], codo: [.3, -1, -.6], giro: 10 }, cara: [1, 0, .05] },
    { t: .50, cad: [.04, .82, .06, 4, 6, 0], pecho: [6, 11, 0], mi: { c: [.38, -.18, .22], codo: [.8, -1, -.4], giro: 10 }, cara: [.8, 0, .6], pd: { s: [-.28, -.19, -34, 18], flex: 20 } }, G(.70)],
  // Alzada: de las rodillas a la barbilla con la cabecera por delante.
  Rai_Alzada: [G(0),
    { t: .14, cad: [.01, .66, .02, -20, 18, 0], pecho: [-28, 30, 0], mi: { m: [.18, -.50, .26], codo: [.9, -.5, -.7], giro: 10 }, cara: [.05, .42, .9], pd: { s: [-.28, -.19, -42, 20], flex: 20 } },
    { t: .24, cad: [.02, .84, .12, -34, 0, 0], pecho: [-52, 2, -2], mi: { m: [.06, -.02, .54], codo: [.9, -.8, .1], giro: 10 }, cara: [.05, .28, .95], md: { c: [-.30, -.20, -.06], codo: [-.8, -.6, -.8], giro: 10, hoja: [-.40, .10, .90] } },
    { t: .34, cad: [.01, .93, .12, -42, -8, 0], pecho: [-62, -12, -4], mi: { m: [.08, .34, .36], codo: [.9, -.5, .3], giro: 10 }, cara: [.05, .66, .75], pi: { s: [.24, .33, 0, 26], flex: 20 }, pd: { s: [-.28, -.17, -40, 38], flex: 20 } },
    { t: .44, cad: [.0, .92, .10, -42, -8, 0], pecho: [-62, -12, -4], mi: { m: [.10, .38, .30], codo: [.9, -.5, .3], giro: 10 }, cara: [.05, .72, .7] },
    { t: .60, cad: [.0, .84, .03, -28, 4, 0], pecho: [-42, 6, 0], mi: { c: [.18, -.08, .38], codo: [.9, -1, 0], giro: 10 }, cara: [.3, .1, 1], pi: { s: [.24, .31, 0, 6], flex: 20 }, pd: { s: [-.28, -.19, -45, 14], flex: 20 } }, G(.80)],
  // Yunque: el escudo en alto con las dos piernas detrás, y la punta contra la losa.
  Rai_Yunque: [G(0),
    { t: .20, cad: [-.01, .92, -.02, -20, -8, 0], pecho: [-30, -14, 0], mi: { m: [.10, .40, .24], codo: [1, -.3, .3], giro: 10 }, cara: [.05, .35, .94], md: { c: [-.36, -.10, -.06], codo: [-.9, -.6, -.7], giro: 10, hoja: [-.6, .3, .2] }, pi: { s: [.24, .31, 0, 20], flex: 20 }, pd: { s: [-.28, -.19, -45, 24], flex: 20 } },
    { t: .345, cad: [.0, .84, .10, -26, 4, 0], pecho: [-36, 8, 0], mi: { m: [.06, .26, .48], codo: [1, -.6, .2], giro: 10 }, cara: [.02, .10, 1], pi: { k: [.08, -.56, .34], flex: 0 } },
    { t: .455, cad: [.02, .52, .22, -30, 22, 0], pecho: [-40, 42, 0], mi: { m: [.05, -.46, .52], codo: [1, -.3, .1], giro: 10 }, cara: [.0, .20, .98], md: { c: [-.44, .02, -.20], codo: [-.8, -.4, -.8], giro: 10, hoja: [-.8, .5, -.2] }, pi: { s: [.24, .50, 4, 0], flex: 10 }, pd: { s: [-.26, -.18, -20, 50], flex: 20 } },
    { t: .64, cad: [.02, .53, .22, -30, 21, 0], pecho: [-40, 40, 0], mi: { m: [.05, -.45, .52], codo: [1, -.3, .1], giro: 10 } },
    { t: .88, cad: [.0, .76, .08, -24, 11, 0], pecho: [-36, 18, 0], mi: { c: [.14, -.18, .40], codo: [.9, -1, -.1], giro: 10 }, cara: [.3, 0, 1], md: { c: [-.26, -.18, .08], codo: [-.8, -.7, -.7], giro: 10, hoja: [-.30, .55, .75] }, pi: { k: [.06, -.62, .16], flex: 15 }, pd: { s: [-.28, -.19, -40, 18], flex: 20 } }, G(1.12)],

  // ---------------------------------------------------------------- pierna y técnicas
  // Patada de asalto: el escudo se abre y la planta derecha empuja desde la cadera.
  Rai_Patada: [G(0),
    { t: .15, cad: [.10, .86, .02, -8, 0, 0], pecho: [-22, 8, 0], pd: { m: [.02, -.24, .32], rod: [0, .8, 1], flex: 5 }, pi: { s: [.18, .26, 12, 4], flex: 20 }, mi: { c: [.24, -.18, .30], codo: [1, -1, -.2], giro: 10 }, cara: [.55, 0, .85] },
    { t: .27, cad: [.12, .88, .14, 20, -14, 0], pecho: [4, -10, 0], pd: { m: [.05, .06, .90], rod: [0, 1, .3], flex: -8 }, pi: { s: [.18, .26, 26, 14], flex: 20 }, mi: { c: [.38, -.18, .12], codo: [1, -.8, -.5], giro: 10 }, cara: [.95, 0, .3], md: { c: [-.34, -.24, -.02], codo: [-.8, -.7, -.7], giro: 10, hoja: [-.55, .30, .55] } },
    { t: .37, cad: [.12, .88, .15, 20, -14, 0], pecho: [4, -10, 0], pd: { m: [.05, .06, .90], rod: [0, 1, .3], flex: -8 } },
    { t: .52, cad: [.09, .86, .08, 0, -2, 0], pecho: [-14, 4, 0], pd: { m: [.0, -.26, .40], rod: [0, .8, 1], flex: 5 }, pi: { s: [.20, .28, 12, 4], flex: 20 }, mi: { c: [.24, -.20, .30], codo: [.9, -1, -.2], giro: 10 }, cara: LADO }, G(.78)],
  // Circular: el empeine de la derecha entra de lado a la altura de las costillas, con el escudo abierto para hacer contrapeso.
  Rai_Circular: [G(0),
    { t: .14, cad: [.09, .82, .08, -30, 8, 0], pecho: [-50, 12, 0], pd: { s: [-.28, -.19, -35, 40], flex: 30 }, pi: { s: [.24, .31, 15, 0], flex: 20 }, mi: { c: [.10, -.14, .42], codo: [.9, -1, 0], giro: 10 }, cara: [.2, 0, 1] },
    { t: .25, cad: [.17, .89, .15, 30, 2, -14], pecho: [10, 4, -8], pd: { k: [-.34, -.10, -.14], rod: [-.35, .2, 1], flex: 45 }, pi: { s: [.24, .29, 58, 14], flex: 20 }, mi: { c: [.36, -.12, .24], codo: [1, -.9, -.3], giro: 10 }, cara: [.85, 0, .5], md: { c: [-.32, -.20, .04], codo: [-.8, -.7, -.7], giro: 10, hoja: [-.50, .35, .60] } },
    { t: .35, cad: [.19, .90, .14, 78, 0, -24], pecho: [44, 2, -26], pd: { m: [.0, .26, .82], rod: [0, .15, 1], flex: 55 }, pi: { s: [.24, .27, 106, 22], flex: 20 }, mi: { c: [.46, -.10, .10], codo: [1, -.8, -.4], giro: 10 }, cara: [1, 0, .1], md: { c: [-.42, -.26, -.08], codo: [-.8, -.6, -.8], giro: 10, hoja: [-.75, .20, .30] } },
    { t: .44, cad: [.19, .89, .13, 112, 0, -18], pecho: [74, 4, -20], pd: { m: [.52, .14, .64], rod: [0, .2, 1], flex: 50 }, pi: { s: [.24, .27, 128, 20], flex: 20 } },
    { t: .59, cad: [.15, .87, .11, 60, 3, -6], pecho: [30, 8, -6], pd: { k: [-.10, -.46, .22], rod: [-.1, .4, 1], flex: 25 }, pi: { s: [.24, .29, 68, 12], flex: 20 }, mi: { c: [.26, -.18, .32], codo: [.9, -1, -.2], giro: 10 }, cara: [.6, 0, .8], md: { c: [-.24, -.22, .12], codo: [-.8, -.7, -.7], giro: 10, hoja: [-.20, .55, .70] } }, G(.84)],
  // Torbellino: vuelta y media en el aire; primero llega el escudo y después la hoja.
  Rai_Torbellino: [G(0),
    { t: .15, cad: [.02, .68, .03, -40, 16, 0], pecho: [-76, 24, 0], mi: { m: [-.16, -.12, .36], codo: [.9, -.7, .3], giro: 10 }, cara: [-.4, 0, .9], md: { c: [-.44, -.14, -.10], codo: [-1, -.5, -.4], giro: -30, hoja: [-.85, .05, -.50] }, pd: { s: [-.28, -.19, -40, 30], flex: 30 }, pi: { s: [.24, .31, 10, 12], flex: 20 } },
    { t: .28, cad: [.05, .92, .12, 60, 4, 0], pecho: [40, 5, 0], mi: { c: [.58, .02, .26], codo: [.7, -.8, -.3], giro: 10 }, cara: [.75, 0, .6], md: { c: [-.56, -.02, .10], codo: [-1, -.5, -.3], giro: -40, hoja: [-.75, .02, -.66] }, pd: { k: [-.12, -.62, .20], rod: [-.1, .4, 1], flex: 35 }, pi: { s: [.22, .28, 50, 58], flex: 45 } },
    { t: .42, cad: [.05, 1.18, .13, 190, 2, 3], pecho: [176, 3, 3], mi: { c: [.60, .02, .10], codo: [.6, -.9, -.4], giro: 10 }, cara: [-1, 0, 0], md: { c: [-.62, .0, .12], codo: [-.9, -.6, -.3], giro: -50, hoja: [.98, .02, .15] }, pi: { k: [.14, -.44, .10], rod: [.2, .4, 1], flex: 35 }, pd: { k: [-.10, -.60, -.12], rod: [0, .1, 1], flex: 45 } },
    { t: .55, cad: [.04, 1.20, .13, 310, 3, 0], pecho: [306, 5, 0], mi: { c: [.52, -.06, .10], codo: [.7, -.9, -.4], giro: 10 }, cara: [.3, 0, -1], md: { c: [-.62, .0, .20], codo: [-.9, -.6, -.2], giro: -50, hoja: [-.80, .0, .60] } },
    { t: .64, cad: [.04, 1.06, .14, 384, 6, 0], pecho: [398, 10, 0], mi: { c: [.44, -.12, .08], codo: [.8, -.9, -.4], giro: 10 }, cara: [1, 0, .1], md: { c: [-.52, -.04, .36], codo: [-.9, -.7, 0], giro: -50, hoja: [.10, -.02, 1] }, pi: { k: [.12, -.66, .14], rod: [.1, .3, 1], flex: 25 }, pd: { k: [-.12, -.66, -.14], rod: [0, .1, 1], flex: 35 } },
    { t: .76, cad: [.05, .74, .12, 402, 14, 0], pecho: [440, 24, 0], md: { c: [-.18, -.22, .44], codo: [-.8, -.8, .2], giro: -40, hoja: [.95, -.20, .15] }, pi: { s: [.24, .33, 380, 0], flex: 20 }, pd: { s: [-.27, -.17, 350, 30], flex: 20 } },
    { t: .92, cad: [.04, .72, .10, 394, 14, 0], pecho: [428, 24, 0], md: { c: [-.16, -.26, .42], codo: [-.8, -.8, .2], giro: -30, hoja: [.92, -.25, .28] } },
    { t: 1.10, cad: [.01, .80, .03, 352, 9, 0], pecho: [350, 16, 0], mi: { c: [.22, -.20, .32], codo: [.8, -1, -.2], giro: 10 }, cara: LADO, md: { c: [-.16, -.26, .24], codo: [-.8, -.8, -.4], giro: 0, hoja: [.20, .30, .93] }, pi: { s: [.24, .31, 364, 2], flex: 20 }, pd: { s: [-.28, -.19, 322, 14], flex: 20 } }, G(1.30, 360)],
  // Vuelo: de cuclillas a lo más alto detrás del escudo.
  Rai_Vuelo: [G(0),
    { t: .15, cad: [-.01, .58, .0, -24, 22, 0], pecho: [-32, 36, 0], mi: { m: [.18, -.52, .26], codo: [.9, -.5, -.7], giro: 10 }, cara: [.05, .45, .9], pd: { s: [-.28, -.19, -38, 28], flex: 30 } },
    { t: .24, cad: [.0, .84, .12, -30, 2, 0], pecho: [-46, 2, 0], mi: { m: [.06, .0, .54], codo: [.9, -.8, .1], giro: 10 }, cara: [.05, .30, .95], md: { c: [-.34, -.24, -.10], codo: [-.8, -.6, -.8], giro: 10, hoja: [-.40, -.20, .60] }, pi: { s: [.24, .33, 0, 50], flex: 40 }, pd: { s: [-.26, -.12, -30, 58], flex: 40 } },
    { t: .36, cad: [.0, 1.18, .16, -36, -8, 0], pecho: [-54, -12, -3], mi: { m: [.06, .42, .34], codo: [.9, -.4, .4], giro: 10 }, cara: [.05, .60, .8], md: { c: [-.40, -.30, -.14], codo: [-.7, -.6, -.8], giro: 10, hoja: [-.45, -.55, .30] }, pi: { k: [.08, -.40, .30], rod: [.1, .7, 1], flex: 35 }, pd: { k: [-.06, -.80, -.12], rod: [0, 0, 1], flex: 55 } },
    { t: .52, cad: [.0, 1.34, .16, -34, -6, 0], pecho: [-50, -8, -3], mi: { m: [.08, .46, .26], codo: [.9, -.3, .4], giro: 10 }, cara: [.05, .70, .7], pi: { k: [.08, -.44, .24], rod: [.1, .6, 1], flex: 35 } },
    { t: .72, cad: [.0, .86, .12, -28, 8, 0], pecho: [-42, 14, 0], mi: { c: [.18, .0, .40], codo: [1, -.9, 0], giro: 10 }, cara: [.25, .15, 1], md: { c: [-.34, -.16, .0], codo: [-.8, -.7, -.6], giro: 10, hoja: [-.35, .35, .80] }, pi: { s: [.24, .36, 0, 14], flex: 20 }, pd: { s: [-.28, -.17, -42, 34], flex: 20 } },
    { t: .84, cad: [.0, .70, .06, -26, 14, 0], pecho: [-38, 24, 0], mi: { c: [.16, -.14, .40], codo: [.9, -1, 0], giro: 10 }, cara: LADO, pi: { s: [.24, .34, 0, 0], flex: 20 }, pd: { s: [-.28, -.19, -45, 12], flex: 20 } }, G(1.14)],
  // Carga: encogido detrás del escudo, tres zancadas y el cuerpo entero contra el rival.
  Rai_Carga: [
    { t: 0, cad: [.0, .76, .02, -22, 18, 0], pecho: [-40, 26, 0], mi: { c: [.08, -.12, .44], codo: [1, -1, 0], giro: 10 }, md: { c: [-.32, -.22, -.12], codo: [-.8, -.5, -.9], giro: 10, hoja: [-.30, .20, -.93] }, pi: { s: [.18, .30, 0, 10], flex: 20 }, pd: { k: [-.06, -.62, -.28], rod: [0, 0, 1], flex: 40 }, cara: [.0, .06, 1], alza: RECTO },
    { t: .12, cad: [.0, .80, .10, -26, 22, 0], pecho: [-52, 30, 0], mi: { m: [.03, -.16, .52], codo: [1, -.9, 0], giro: 10 }, pd: { m: [-.04, -.40, .36], rod: [0, .7, 1], flex: 5 }, pi: { s: [.14, .08, 0, 52], flex: 45 } },
    { t: .24, cad: [.0, .78, .14, -34, 24, 0], pecho: [-60, 32, 0], pd: { s: [-.12, .34, 0, 0], flex: 10 }, pi: { k: [.08, -.54, -.36], rod: [0, 0, 1], flex: 40 } },
    { t: .34, cad: [.0, .80, .16, -26, 22, 0], pecho: [-56, 30, 0], pi: { m: [.06, -.38, .38], rod: [0, .7, 1], flex: 5 }, pd: { s: [-.12, .06, 0, 54], flex: 45 }, mi: { m: [.02, -.10, .62], codo: [1, -.8, 0], giro: 10 } },
    { t: .46, cad: [.02, .74, .24, -40, 16, 0], pecho: [-68, 22, -2], pi: { s: [.22, .54, 0, 0], flex: 10 }, pd: { s: [-.24, -.16, -24, 48], flex: 20 }, mi: { m: [.02, -.06, .68], codo: [1, -.8, 0], giro: 10 }, cara: [.0, .10, 1] },
    { t: .60, cad: [.02, .74, .24, -40, 15, 0], pecho: [-67, 21, -2] },
    { t: .80, cad: [.0, .80, .09, -28, 9, 0], pecho: [-44, 14, 0], mi: { c: [.14, -.18, .42], codo: [.9, -1, -.1], giro: 10 }, cara: [.25, 0, 1], md: { c: [-.26, -.22, .06], codo: [-.8, -.7, -.7], giro: 10, hoja: [-.20, .50, .60] }, pi: { k: [.08, -.70, .14], flex: 15 }, pd: { s: [-.28, -.19, -40, 18], flex: 20 } }, G(1.06)],
  // Caída: en el aire recoge las rodillas tras el escudo y baja con la punta por delante. La altura la ponen las reglas.
  Rai_Caida: [G(0),
    { t: .14, cad: [.0, .60, -.02, -20, 20, 0], pecho: [-28, 32, 0], mi: { m: [.18, -.46, .28], codo: [.9, -.5, -.6], giro: 10 }, cara: [.05, .35, .94], pd: { s: [-.28, -.19, -40, 28], flex: 30 } },
    { t: .30, cad: [.0, .94, .04, -22, -4, 0], pecho: [-34, -6, 0], mi: { m: [.10, .30, .40], codo: [1, -.5, .3], giro: 10 }, cara: [.05, .45, .9], md: { c: [-.40, -.12, -.12], codo: [-.8, -.6, -.7], giro: 10, hoja: [-.7, .3, .1] }, pi: { k: [.08, -.60, .16], rod: [.1, .4, 1], flex: 45 }, pd: { k: [-.08, -.76, -.16], rod: [0, 0, 1], flex: 50 } },
    { t: .46, cad: [.0, .96, .04, -22, -10, 0], pecho: [-34, -16, 0], mi: { m: [.10, .46, .22], codo: [1, -.3, .3], giro: 10 }, cara: [.05, .40, .92], md: { c: [-.52, .06, -.08], codo: [-.7, -.7, -.5], giro: 10, hoja: [-.85, .5, .0] }, pi: { k: [.10, -.38, .24], rod: [.2, .7, 1], flex: 35 }, pd: { k: [-.10, -.52, -.16], rod: [-.1, .1, 1], flex: 45 } },
    { t: .70, cad: [.0, .94, .08, -24, 4, 0], pecho: [-36, 6, 0], mi: { m: [.06, .30, .46], codo: [1, -.6, .2], giro: 10 }, cara: [.02, .06, 1], md: { c: [-.54, .10, -.14], codo: [-.7, -.6, -.6], giro: 10, hoja: [-.80, .60, -.1] } },
    { t: .82, cad: [.01, .82, .16, -28, 16, 0], pecho: [-38, 28, 0], mi: { m: [.05, -.10, .56], codo: [1, -.5, .1], giro: 10 }, cara: [.0, .12, .99], pi: { k: [.10, -.52, .34], rod: [.1, .5, 1], flex: 5 }, pd: { k: [-.08, -.62, -.14], rod: [0, .1, 1], flex: 35 } },
    { t: .94, cad: [.02, .50, .22, -30, 24, 0], pecho: [-40, 46, 0], mi: { m: [.05, -.48, .52], codo: [1, -.3, .1], giro: 10 }, cara: [.0, .22, .98], md: { c: [-.46, .04, -.22], codo: [-.8, -.4, -.8], giro: 10, hoja: [-.80, .55, -.2] }, pi: { s: [.24, .50, 4, 0], flex: 10 }, pd: { s: [-.26, -.18, -20, 52], flex: 20 } },
    { t: 1.20, cad: [.02, .51, .22, -30, 23, 0], pecho: [-40, 44, 0], mi: { m: [.05, -.47, .52], codo: [1, -.3, .1], giro: 10 } },
    { t: 1.50, cad: [.0, .76, .08, -24, 11, 0], pecho: [-36, 18, 0], mi: { c: [.14, -.18, .40], codo: [.9, -1, -.1], giro: 10 }, cara: [.3, 0, 1], md: { c: [-.26, -.18, .08], codo: [-.8, -.7, -.7], giro: 10, hoja: [-.30, .55, .75] }, pi: { k: [.06, -.62, .16], flex: 15 }, pd: { s: [-.28, -.19, -40, 18], flex: 20 } }, G(1.80)],
  // El especial: hinca el escudo, reúne la luz agachado y se yergue con la espada en alto mientras se abren las alas.
  Rai_Alas: [G(0),
    { t: .22, cad: [.0, .52, .08, -14, 24, 0], pecho: [-18, 44, 0], mi: { m: [.10, -.40, .50], codo: [1, -.4, 0], giro: 10 }, cara: [.0, .16, .98], md: { c: [-.30, -.34, .06], codo: [-.9, -.4, -.7], giro: 10, hoja: [-.35, -.30, .90] }, pi: { s: [.24, .44, 4, 0], flex: 10 }, pd: { s: [-.26, -.18, -20, 48], flex: 20 } },
    { t: .56, cad: [.0, .50, .08, -14, 25, 0], pecho: [-18, 47, 0], mi: { m: [.10, -.41, .50], codo: [1, -.4, 0], giro: 10 } },
    { t: .82, cad: [.0, .90, .02, -12, -4, 0], pecho: [-14, -14, 0], mi: { c: [.34, -.10, .28], codo: [1, -.8, -.3], giro: 10 }, cara: [.55, .1, .85], md: { m: [-.34, .46, .10], codo: [-1, .1, -.2], giro: 0, hoja: [-.16, .98, .10] }, pi: { s: [.24, .34, 0, 6], flex: 20 }, pd: { s: [-.28, -.19, -40, 14], flex: 20 } },
    { t: 1.10, cad: [.0, .90, .02, -12, -5, 0], pecho: [-14, -16, 0] }]
};

/** Cómo espera: el peso va de una pierna a otra detrás del escudo, lo baja para mirar por encima y mide la distancia con la espada. Sustituye a la espera con katana. */
const REPOSO: Record<string, Clave[]> = { Sword_Idle: [G(0),
  { t: 1.6, cad: [-.036, .832, -.044, -26, 5, -1], pecho: [-40, 8, 2], mi: { c: [.18, -.23, .36], codo: [.8, -1, -.2], giro: 10 }, md: { c: [-.23, -.25, .11], codo: [-.8, -.6, -.7], giro: 10, hoja: [-.20, .50, .84] }, cara: [.50, .06, 1] },
  { t: 2.9, cad: [.026, .812, .030, -17, 9, 1], pecho: [-26, 15, -2], mi: { c: [.14, -.15, .41], codo: [.8, -1, -.1], giro: 10 }, md: { c: [-.21, -.18, .20], codo: [-.8, -.7, -.6], giro: 10, hoja: [-.02, .70, .71] }, cara: [.30, -.03, 1] },
  { t: 4.1, cad: [.020, .830, .012, -20, 7, 1], pecho: [-34, 11, -1], mi: { c: [.17, -.21, .37], codo: [.8, -1, -.2], giro: 10 }, md: { c: [-.24, -.28, .14], codo: [-.9, -.6, -.6], giro: 10, hoja: [-.34, .26, .90] }, cara: LADO }, G(6.2)] };
/** Al andar, correr, rodar o encajar un golpe el brazo izquierdo sigue sujetando el escudo como en la guardia. */
const BRAZO = /^((clavicle|upperarm|lowerarm|hand)_l$|(index|middle|ring|pinky|thumb)_.*_l$)/;

/** Las animaciones de Rai: las suyas y las comunes con el brazo del escudo en su sitio. */
export function deRai(cuerpo: THREE.Object3D, clips: THREE.AnimationClip[]) {
  const giros = new Map<string, Float32Array>(), suyos = [...marciales(cuerpo, clips, GOLPES_RAI, giros), ...marciales(cuerpo, clips, REPOSO, giros)], reposo = suyos.find(c => c.name === 'Sword_Idle')!;
  const fijo = new Map(reposo.tracks.map(t => [t.name, Array.from(t.values.slice(0, 4))]));
  const comunes = clips.filter(c => c.name !== 'Sword_Idle' && !c.name.startsWith('Punch') && !c.name.startsWith('Rai_')).map(c => new THREE.AnimationClip(c.name, c.duration, c.tracks.map(t => { const h = t.name.replace(/\.quaternion$/, ''); return h !== t.name && BRAZO.test(h) && fijo.has(t.name) ? new THREE.QuaternionKeyframeTrack(t.name, [0, c.duration], [...fijo.get(t.name)!, ...fijo.get(t.name)!]) : t; })));
  return { clips: [...suyos, ...comunes], giros };
}
