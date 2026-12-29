// Los golpes de Xiake, el espadachín errante: katana suelta en la derecha y la izquierda abierta, que empuja, señala y equilibra. Se
// construyen como los de Rai (rai-golpes.ts) y los puños y patadas (marcial.ts): posturas clave y cinemática inversa. El modelo no cambia.
//
// Pelea al revés que Rai: ligero, con el cuerpo de perfil, brazos largos y giros enteros que abren el haori. `hoja` es hacia dónde
// apunta la katana, en los ejes del personaje: Y arriba, frente a +Z, su izquierda a +X.
import * as THREE from 'three';
import { marciales, type Clave } from './marcial.ts';

/** La guardia: de perfil, la izquierda tendida al frente y la hoja baja y suelta a su costado. Los pies pisan donde los deja la de siempre. */
const G = (t: number, vuelta = 0): Clave => ({
  t, cad: [0, .85, -.03, -26 + vuelta, 4, 0], pecho: [-44 + vuelta, 6, 0], mi: { c: [.22, -.12, .42], codo: [.6, -1, -.1], giro: 30, palma: 34 }, md: { c: [-.27, -.30, .04], codo: [-.9, -.6, -.7], giro: 10, hoja: [-.42, -.42, .80] },
  pi: { s: [.24, .31, vuelta, 0], flex: 20 }, pd: { s: [-.28, -.19, -45 + vuelta, 8], flex: 20 }
});
/** La misma, con la katana del revés: la mano sigue al antebrazo. Es la de palmas y patadas. */
const P = (t: number, vuelta = 0): Clave => ({ ...G(t, vuelta), md: { c: [-.27, -.22, .10], codo: [-.9, -.8, -.6], giro: 20 } });
/** cómo se recoge después de casi todos */
const DEDOS_AL_PECHO = { c: [.10, -.08, .30] as [number, number, number], codo: [.8, -.9, -.1] as [number, number, number], giro: 10, palma: 20 };

export const GOLPES_XIAKE: Record<string, Clave[]> = {
  // La hoja cruzada delante, con la izquierda apoyada en el lomo.
  Xia_Guardia: [G(0),
    { t: .26, cad: [.0, .80, -.02, -24, 5, 0], pecho: [-34, 8, 0], md: { c: [-.20, .02, .36], codo: [-1, -.8, 0], giro: 10, hoja: [.86, .48, .16] }, mi: { c: [.20, .13, .38], codo: [.9, -.9, 0], giro: 60, palma: 50 } },
    { t: .48, cad: [.0, .795, -.02, -24, 5, 0], pecho: [-34, 8, 0], md: { c: [-.20, .02, .365], codo: [-1, -.8, 0], giro: 10, hoja: [.86, .48, .16] } },
    { t: .70, cad: [.0, .795, -.02, -24, 5, 0], pecho: [-34, 8, 0] }],

  // ---------------------------------------------------------------- katana
  // Nube: sube en diagonal, de la cadera derecha al hombro izquierdo.
  Xia_Nube: [G(0),
    { t: .12, cad: [-.05, .78, -.07, -40, 8, -3], pecho: [-74, 14, -5], md: { c: [-.40, -.34, -.10], codo: [-1, -.4, -.5], giro: 0, hoja: [-.50, -.42, -.76] }, mi: { c: [.10, -.02, .46], codo: [.7, -1, 0], giro: 30, palma: 40 } },
    { t: .20, cad: [.0, .80, .04, -6, 5, 0], pecho: [-16, 9, 0], md: { m: [-.34, -.30, .42], codo: [-1, -.6, -.1], giro: -10, hoja: [-.55, -.18, .82] } },
    { t: .27, cad: [.05, .84, .13, 18, 0, 2], pecho: [28, -1, 4], md: { m: [.02, .08, .64], codo: [-1, -.6, .1], giro: -20, hoja: [.22, .46, .86] }, mi: { c: [.40, -.14, .12], codo: [1, -.8, -.4], giro: 30, palma: 20 }, pd: { s: [-.27, -.17, -18, 38], flex: 20 } },
    { t: .34, cad: [.06, .87, .13, 28, -4, 3], pecho: [50, -9, 6], md: { m: [.30, .36, .36], codo: [-.8, -.6, .4], giro: -30, hoja: [.70, .70, -.10] }, mi: { c: [.52, -.24, -.14], codo: [1, -.5, -.7], giro: 40, palma: 20 } },
    { t: .44, cad: [.05, .86, .12, 26, -3, 3], pecho: [47, -7, 5], md: { m: [.33, .38, .28], codo: [-.8, -.6, .4], giro: -30, hoja: [.70, .62, -.34] } },
    { t: .58, cad: [.02, .85, .03, -8, 3, 0], pecho: [-10, 4, 0], md: { m: [-.04, .02, .46], codo: [-.9, -.8, 0], giro: 0, hoja: [.10, .30, .94] }, mi: { c: [.26, -.14, .36], codo: [.7, -1, -.1], giro: 30, palma: 34 }, pd: { s: [-.28, -.19, -36, 16], flex: 20 } }, G(.72)],
  // Río: de izquierda a derecha, tendida, con los dos brazos que se abren a la vez.
  Xia_Rio: [G(0),
    { t: .12, cad: [.05, .80, .02, 22, 6, 2], pecho: [54, 9, 4], md: { m: [.34, .14, .28], codo: [-.8, -.8, .4], giro: 60, hoja: [.74, .34, -.56] }, mi: { c: [.16, -.10, .34], codo: [.8, -1, 0], giro: 60, palma: 20 }, pd: { s: [-.27, -.17, -18, 34], flex: 20 } },
    { t: .195, cad: [.03, .80, .11, 0, 5, 0], pecho: [16, 8, 2], md: { m: [.14, .06, .58], codo: [-.9, -.7, .2], giro: 60, hoja: [.72, .10, .68] } },
    { t: .26, cad: [.0, .80, .14, -22, 4, 0], pecho: [-24, 7, 0], md: { m: [-.16, .04, .72], codo: [-1, -.6, 0], giro: 60, hoja: [-.12, .02, 1] }, mi: { c: [.44, -.08, .16], codo: [1, -.8, -.4], giro: 60, palma: 20 } },
    { t: .33, cad: [-.03, .81, .12, -42, 3, -2], pecho: [-62, 5, -4], md: { m: [-.60, .08, .34], codo: [-.6, -.8, -.5], giro: 50, hoja: [-.94, .10, .32] }, mi: { c: [.60, -.02, .06], codo: [.9, -.7, -.6], giro: 70, palma: 30 }, pd: { s: [-.28, -.19, -54, 8], flex: 20 } },
    { t: .45, cad: [-.03, .82, .08, -46, 3, -2], pecho: [-70, 4, -4], md: { m: [-.66, .06, .06], codo: [-.4, -.9, -.6], giro: 40, hoja: [-.94, .20, -.26] } },
    { t: .60, cad: [.0, .84, .0, -32, 4, 0], pecho: [-52, 6, 0], md: { c: [-.32, -.24, .10], codo: [-.8, -.8, -.7], giro: 20, hoja: [-.62, -.05, .78] }, mi: { c: [.26, -.12, .40], codo: [.7, -1, -.1], giro: 30, palma: 34 } }, G(.74)],
  // Garza: recoge la pierna, y la estocada sale a fondo con el otro brazo tendido atrás.
  Xia_Garza: [G(0),
    { t: .09, cad: [-.03, .87, -.04, -26, 0, 0], pecho: [-42, 0, 0], md: { c: [-.34, -.10, .14], codo: [-.7, -1, -.6], giro: 0, hoja: [-.10, .04, 1] } },
    { t: .17, cad: [-.08, .90, -.10, -52, -3, 0], pecho: [-86, -2, 0], md: { c: [-.32, -.04, -.06], codo: [-.6, -1, -.6], giro: 0, hoja: [.04, .04, 1] }, mi: { c: [.05, -.02, .50], codo: [.7, -1, 0], giro: 20, palma: 0 }, pi: { k: [.05, -.46, .30], rod: [.1, .8, 1], flex: 40 }, pd: { s: [-.24, -.14, -62, 4], flex: 20 } },
    { t: .21, cad: [-.03, .86, .0, -30, 2, 0], pecho: [-50, 5, 0], md: { c: [-.44, -.10, .20], codo: [-.6, -1, -.5], giro: 0, hoja: [.02, .03, 1] } },
    { t: .25, cad: [.02, .78, .12, -6, 7, 0], pecho: [-10, 12, 0], md: { m: [-.20, -.06, .46], codo: [-.4, -1, -.2], giro: 0, hoja: [.01, .02, 1] }, mi: { c: [.60, -.02, .10], codo: [.6, -1, -.3], giro: 40, palma: 0 }, pi: { s: [.20, .50, 4, 0], flex: 10 } },
    { t: .32, cad: [.05, .66, .30, 34, 12, 0], pecho: [70, 19, 2], md: { m: [.03, .0, .86], codo: [-.7, -1, 0], giro: 0, hoja: [.0, .0, 1] }, mi: { m: [.60, .12, -.40], codo: [.5, -1, -.2], giro: 60, palma: 0 }, pi: { s: [.20, .66, 6, 0], flex: 10 }, pd: { s: [-.28, -.17, 2, 48], flex: 20 } },
    { t: .46, cad: [.05, .655, .31, 35, 12, 0], pecho: [72, 19, 2], md: { m: [.03, .0, .86], codo: [-.7, -1, 0], giro: 0, hoja: [.0, .02, 1] } },
    { t: .66, cad: [.02, .78, .10, -2, 7, 0], pecho: [-4, 11, 0], md: { m: [-.18, -.20, .42], codo: [-.8, -.8, -.3], giro: 5, hoja: [-.12, -.10, .98] }, mi: { c: [.36, -.12, .24], codo: [.9, -1, -.2], giro: 30, palma: 20 }, pi: { k: [.10, -.66, .16], flex: 15 }, pd: { s: [-.28, -.19, -30, 16], flex: 20 } }, G(.92)],
  // Luna: la hoja da la vuelta por detrás y cae en diagonal hasta abrirse a su derecha.
  Xia_Luna: [G(0),
    { t: .09, cad: [.0, .85, -.04, -10, 0, 0], pecho: [-14, -2, 0], md: { c: [-.48, .06, .16], codo: [-.8, -.9, -.3], giro: 20, hoja: [-.50, .62, .60] } },
    { t: .20, cad: [.02, .88, -.06, 14, -7, 3], pecho: [34, -14, 6], md: { m: [.10, .42, .10], codo: [-.9, .1, .5], giro: 30, hoja: [.52, .10, -.84] }, mi: { c: [.10, -.16, .34], codo: [.9, -1, 0], giro: 30, palma: 20 }, pi: { k: [.06, -.60, .22], rod: [.1, .7, 1], flex: 30 }, pd: { s: [-.26, -.16, -40, 6], flex: 20 } },
    { t: .34, cad: [.03, .85, .06, 8, 2, 2], pecho: [22, 3, 4], md: { m: [.10, .46, .34], codo: [-1, 0, .3], giro: 30, hoja: [.36, .86, .34] }, pi: { s: [.24, .40, 4, 6], flex: 10 } },
    { t: .42, cad: [.0, .72, .18, -14, 13, 0], pecho: [-16, 24, 0], md: { m: [-.14, .0, .70], codo: [-1, -.5, .1], giro: 30, hoja: [-.06, .10, 1] }, mi: { c: [.44, .0, .16], codo: [1, -.6, -.4], giro: 60, palma: 20 }, pi: { s: [.24, .46, 4, 0], flex: 10 }, pd: { s: [-.27, -.17, -24, 36], flex: 20 } },
    { t: .49, cad: [-.03, .64, .18, -30, 16, -2], pecho: [-44, 30, -5], md: { m: [-.52, -.38, .40], codo: [-.8, -.6, -.3], giro: 20, hoja: [-.70, -.42, .58] }, mi: { m: [.56, .22, -.10], codo: [.5, -1, -.4], giro: 70, palma: 30 } },
    { t: .64, cad: [-.03, .645, .17, -31, 16, -2], pecho: [-47, 29, -5], md: { m: [-.58, -.40, .26], codo: [-.7, -.6, -.4], giro: 20, hoja: [-.80, -.44, .40] } },
    { t: .82, cad: [.0, .79, .05, -26, 9, 0], pecho: [-42, 15, 0], md: { c: [-.32, -.28, .06], codo: [-.8, -.7, -.6], giro: 10, hoja: [-.55, -.35, .76] }, mi: { c: [.34, -.06, .28], codo: [.8, -.9, -.2], giro: 30, palma: 34 }, pi: { k: [.06, -.68, .12], flex: 15 }, pd: { s: [-.28, -.19, -40, 14], flex: 20 } }, G(1)],
  // Remolino: vuelta entera con la hoja tendida; el haori se abre con ella.
  Xia_Remolino: [G(0),
    { t: .12, cad: [.06, .76, .06, 4, 9, 0], pecho: [32, 13, 0], md: { c: [.14, -.06, .30], codo: [-.8, -.8, .3], giro: 50, hoja: [.86, .10, -.50] }, mi: { c: [.10, -.08, .30], codo: [.9, -1, 0], giro: 30, palma: 20 }, pi: { s: [.17, .28, -20, 10], flex: 20 }, pd: { s: [-.24, -.14, -60, 40], flex: 20 } },
    { t: .26, cad: [.12, .84, .20, -140, 3, 0], pecho: [-150, 4, 0], md: { c: [-.24, .0, .34], codo: [-1, -.7, -.2], giro: 50, hoja: [.10, .06, -1] }, mi: { c: [.40, -.02, .20], codo: [.9, -.9, -.4], giro: 60, palma: 20 }, pi: { s: [.17, .28, -120, 40], flex: 20 }, pd: { k: [-.02, -.66, -.14], flex: 30 } },
    { t: .33, cad: [.10, .85, .27, -200, 2, 0], pecho: [-218, 3, 0], md: { c: [-.62, .04, .20], codo: [-.7, -.6, -.7], giro: 45, hoja: [.92, .04, -.36] }, mi: { c: [.62, .06, .02], codo: [.8, -.5, -.6], giro: 70, palma: 30 }, pi: { s: [.17, .28, -170, 36], flex: 20 }, pd: { k: [-.10, -.60, -.02], flex: 35 } },
    { t: .40, cad: [.07, .85, .30, -258, 2, 0], pecho: [-290, 3, 0], md: { c: [-.74, .06, .08], codo: [-.4, -.7, -.9], giro: 40, hoja: [.04, .02, 1] }, pi: { s: [.17, .28, -215, 26], flex: 20 }, pd: { s: [-.10, .60, -300, 0], flex: 0 } },
    { t: .49, cad: [.04, .80, .28, -306, 5, 0], pecho: [-344, 7, 0], md: { c: [-.70, .02, -.04], codo: [-.4, -.8, -.8], giro: 35, hoja: [-.94, .08, .30] }, pi: { s: [.20, .30, -268, 20], flex: 20 }, pd: { s: [-.12, .58, -330, 6], flex: 0 } },
    { t: .72, cad: [.01, .83, .07, -372, 5, 0], pecho: [-392, 8, 0], md: { c: [-.36, -.22, .08], codo: [-.8, -.8, -.6], giro: 20, hoja: [-.66, -.10, .74] }, mi: { c: [.32, -.10, .34], codo: [.7, -1, -.2], giro: 30, palma: 34 }, pi: { s: [.23, .31, -350, 8], flex: 20 }, pd: { k: [-.10, -.70, -.06], flex: 20 } }, G(.96, -360)],
  // Cascada: el corte lo levanta del suelo, gira arriba y baja con la hoja hasta la losa.
  Xia_Cascada: [G(0),
    { t: .15, cad: [-.03, .60, -.02, -38, 18, 0], pecho: [-64, 30, 0], md: { m: [-.42, -.50, .06], codo: [-1, -.3, -.5], giro: -10, hoja: [-.45, -.34, -.82] }, mi: { c: [.10, -.10, .40], codo: [.8, -1, 0], giro: 30, palma: 30 }, pd: { s: [-.28, -.19, -38, 30], flex: 30 } },
    { t: .25, cad: [.0, .90, .12, 0, -2, 0], pecho: [10, -6, 0], md: { m: [-.10, .10, .62], codo: [-1, -.5, .1], giro: -10, hoja: [-.06, .50, .86] }, mi: { c: [.36, -.10, .16], codo: [1, -.8, -.4], giro: 40, palma: 20 }, pi: { s: [.24, .34, 10, 52], flex: 45 }, pd: { k: [-.06, -.46, .28], rod: [0, .7, 1], flex: 35 } },
    { t: .36, cad: [.0, 1.28, .16, 60, -10, 0], pecho: [88, -14, 0], md: { m: [.10, .56, .16], codo: [-.9, .1, .5], giro: -10, hoja: [.20, .92, -.34] }, mi: { c: [.50, -.10, -.06], codo: [1, -.4, -.6], giro: 50, palma: 20 }, pi: { k: [.06, -.74, -.18], rod: [0, 0, 1], flex: 55 }, pd: { k: [-.05, -.40, .28], rod: [0, .7, 1], flex: 40 } },
    { t: .54, cad: [.0, 1.44, .18, 210, -4, 0], pecho: [232, -6, 0], md: { c: [-.16, .50, .02], codo: [-1, .1, .1], giro: 0, hoja: [.10, .60, .80] }, mi: { c: [.44, .10, .10], codo: [1, -.4, -.4], giro: 50, palma: 20 }, pi: { k: [.08, -.50, .20], rod: [.1, .6, 1], flex: 45 }, pd: { k: [-.08, -.62, -.12], rod: [0, .2, 1], flex: 50 } },
    { t: .69, cad: [.0, 1.18, .20, 344, 2, 0], pecho: [340, 4, 0], md: { m: [-.10, .48, .26], codo: [-1, 0, .3], giro: 0, hoja: [.0, .84, -.52] }, pi: { k: [.08, -.58, .26], rod: [.1, .6, 1], flex: 25 }, pd: { k: [-.08, -.66, -.16], rod: [0, .1, 1], flex: 45 } },
    { t: .78, cad: [.0, .76, .22, 366, 16, 0], pecho: [370, 32, 0], md: { m: [-.02, -.08, .66], codo: [-1, -.6, .1], giro: 0, hoja: [.0, .16, 1] }, mi: { m: [.42, .22, -.30], codo: [.9, -.2, -.5], giro: 60, palma: 20 }, pi: { s: [.23, .48, 364, 0], flex: 10 }, pd: { s: [-.27, -.16, 344, 40], flex: 20 } },
    { t: .84, cad: [.02, .58, .24, 370, 22, 0], pecho: [378, 45, 0], md: { m: [.02, -.48, .52], codo: [-.9, -.6, .1], giro: 0, hoja: [.02, -.34, .94] } },
    { t: 1.00, cad: [.02, .585, .24, 370, 22, 0], pecho: [377, 44, 0], md: { m: [.02, -.48, .52], codo: [-.9, -.6, .1], giro: 0, hoja: [.02, -.34, .94] } },
    { t: 1.24, cad: [.0, .77, .09, 342, 11, 0], pecho: [332, 19, 0], md: { c: [-.28, -.34, .12], codo: [-.8, -.7, -.5], giro: 10, hoja: [-.40, -.30, .86] }, mi: { c: [.32, -.10, .30], codo: [.7, -1, -.2], giro: 30, palma: 34 }, pi: { k: [.06, -.62, .16], flex: 15 }, pd: { s: [-.28, -.19, 326, 18], flex: 20 } }, G(1.50, 360)],
  // Junco: sentado sobre una pierna, la otra tendida, y la hoja siega los tobillos.
  Xia_Junco: [G(0),
    { t: .15, cad: [-.04, .60, -.04, -40, 14, 0], pecho: [-78, 26, 0], md: { c: [-.46, -.22, -.02], codo: [-1, -.4, -.5], giro: -30, hoja: [-.88, -.06, -.46] }, mi: { c: [.32, .04, .38], codo: [.9, -1, -.5], giro: 30, palma: 40 }, pi: { s: [.28, .42, 10, 0], flex: 10 } },
    { t: .20, cad: [-.03, .52, -.01, -30, 18, 0], pecho: [-58, 33, 0], md: { c: [-.54, -.36, .20], codo: [-1, -.3, -.6], giro: -40, hoja: [-.80, -.08, .40] }, mi: { c: [.46, .06, .30], codo: [.8, -1, -.3], giro: 45, palma: 34 } },
    { t: .24, cad: [-.03, .46, .02, -14, 20, 0], pecho: [-26, 38, 0], md: { m: [-.46, -.56, .42], codo: [-1, -.3, -.7], giro: -50, hoja: [-.62, -.10, .78] }, mi: { m: [.52, .10, .26], codo: [.6, -1, -.1], giro: 60, palma: 30 }, pi: { s: [.30, .52, 12, 0], flex: 5 }, pd: { s: [-.26, -.17, -28, 40], flex: 25 } },
    { t: .31, cad: [.0, .45, .06, 16, 21, 0], pecho: [28, 40, 0], md: { m: [.04, -.62, .70], codo: [-1, -.2, .1], giro: -60, hoja: [.18, -.08, .98] } },
    { t: .38, cad: [.02, .46, .06, 34, 20, 0], pecho: [62, 37, 0], md: { m: [.46, -.56, .42], codo: [-.7, -.4, .5], giro: -60, hoja: [.92, .0, .38] }, mi: { m: [.58, .24, -.22], codo: [.5, -1, -.3], giro: 70, palma: 30 } },
    { t: .50, cad: [.02, .48, .05, 32, 19, 0], pecho: [58, 35, 0], md: { m: [.50, -.50, .30], codo: [-.6, -.5, .5], giro: -60, hoja: [.96, .10, .10] } },
    { t: .66, cad: [.0, .72, .02, -8, 11, 0], pecho: [-8, 20, 0], md: { m: [-.02, -.36, .42], codo: [-.8, -.8, 0], giro: -10, hoja: [.20, -.10, .97] }, mi: { c: [.34, -.06, .22], codo: [.8, -1, -.2], giro: 30, palma: 34 }, pi: { s: [.24, .33, 0, 0], flex: 15 }, pd: { s: [-.28, -.19, -38, 18], flex: 20 } }, G(.86)],
  // Ráfaga: tendido hacia delante, tres pasos y la hoja pasa de un lado a otro del rival.
  Xia_Rafaga: [
    { t: 0, cad: [.0, .76, .02, -30, 16, 0], pecho: [-60, 24, 0], md: { c: [-.40, -.22, -.18], codo: [-.9, -.4, -.8], giro: 0, hoja: [-.44, -.06, -.90] }, mi: { c: [.12, -.02, .40], codo: [.8, -1, 0], giro: 20, palma: 0 }, pi: { s: [.18, .30, 0, 10], flex: 20 }, pd: { k: [-.06, -.62, -.28], rod: [0, 0, 1], flex: 40 } },
    { t: .12, cad: [.0, .78, .10, -34, 24, 0], pecho: [-72, 32, 0], pd: { m: [-.04, -.40, .36], rod: [0, .7, 1], flex: 5 }, pi: { s: [.14, .08, 0, 52], flex: 45 }, mi: { c: [.06, .02, .50], codo: [.8, -1, 0], giro: 20, palma: 0 } },
    { t: .22, cad: [.0, .74, .16, -30, 24, 0], pecho: [-66, 33, 0], md: { m: [-.50, -.20, .06], codo: [-1, -.4, -.4], giro: 0, hoja: [-.80, .0, -.10] }, pd: { s: [-.12, .34, 0, 0], flex: 10 }, pi: { k: [.08, -.54, -.36], rod: [0, 0, 1], flex: 40 } },
    { t: .29, cad: [.02, .70, .22, 6, 18, 0], pecho: [6, 27, 0], md: { m: [-.16, -.10, .70], codo: [-1, -.6, 0], giro: -20, hoja: [-.14, .04, .99] }, mi: { c: [.40, -.08, .10], codo: [1, -.7, -.4], giro: 40, palma: 10 }, pi: { m: [.08, -.44, .40], rod: [0, .7, 1], flex: 5 }, pd: { s: [-.14, .10, 0, 44], flex: 30 } },
    { t: .36, cad: [.05, .66, .26, 34, 15, 2], pecho: [64, 23, 4], md: { m: [.42, .04, .50], codo: [-.7, -.8, .4], giro: -30, hoja: [.90, .16, .40] }, mi: { m: [.60, .06, -.32], codo: [.5, -1, -.2], giro: 60, palma: 10 }, pi: { s: [.22, .58, 4, 0], flex: 10 }, pd: { s: [-.24, -.16, -4, 48], flex: 20 } },
    { t: .54, cad: [.05, .665, .26, 36, 14, 2], pecho: [68, 22, 4], md: { m: [.50, .10, .34], codo: [-.6, -.8, .4], giro: -30, hoja: [.92, .30, .06] } },
    { t: .78, cad: [.02, .79, .09, -8, 8, 0], pecho: [-10, 12, 0], md: { m: [-.10, -.20, .42], codo: [-.8, -.8, -.1], giro: 0, hoja: [-.05, -.05, 1] }, mi: { c: [.34, -.10, .26], codo: [.8, -1, -.2], giro: 30, palma: 30 }, pi: { k: [.08, -.66, .16], flex: 15 }, pd: { s: [-.28, -.19, -36, 16], flex: 20 } }, G(1.04)],

  // ---------------------------------------------------------------- palmas: la katana, del revés contra el antebrazo
  Xia_Palma: [P(0),
    { t: .11, cad: [-.04, .81, -.07, -6, 6, 0], pecho: [6, 9, 2], mi: { c: [.22, -.16, .10], codo: [.8, -.8, -.7], giro: 20, palma: 50 }, md: { c: [-.20, -.14, .24], codo: [-.8, -1, -.3], giro: 20 } },
    { t: .22, cad: [.03, .77, .15, -46, 7, 0], pecho: [-74, 13, -3], mi: { m: [.0, .0, .82], codo: [.6, -1, 0], giro: 10, palma: 72 }, md: { c: [-.26, -.22, .06], codo: [-.8, -.8, -.7], giro: 20 }, pi: { s: [.23, .42, 2, 0], flex: 10 }, pd: { s: [-.28, -.19, -48, 28], flex: 20 } },
    { t: .31, cad: [.03, .77, .16, -47, 7, 0], pecho: [-76, 13, -3], mi: { m: [.0, .0, .82], codo: [.6, -1, 0], giro: 10, palma: 74 } },
    { t: .44, cad: [.01, .82, .05, -34, 5, 0], pecho: [-54, 9, 0], mi: { c: [.16, -.08, .42], codo: [.6, -1, -.1], giro: 25, palma: 45 }, pi: { k: [.06, -.70, .10], flex: 15 }, pd: { s: [-.28, -.19, -45, 14], flex: 20 } }, P(.62)],
  // Manga: el antebrazo derecho, con la hoja pegada, cruza de fuera adentro.
  Xia_Manga: [P(0),
    { t: .12, cad: [-.05, .80, -.05, -40, 5, -2], pecho: [-68, 7, -4], md: { c: [-.46, .06, .02], codo: [-1, -.4, -.6], giro: 40 }, mi: { c: [.12, -.04, .36], codo: [.8, -1, 0], giro: 25, palma: 40 } },
    { t: .21, cad: [.01, .79, .08, 4, 5, 0], pecho: [12, 9, 2], md: { m: [-.36, .08, .56], codo: [-1, -.2, .0], giro: 60 }, pd: { s: [-.27, -.17, -14, 40], flex: 20 } },
    { t: .28, cad: [.05, .78, .15, 32, 5, 2], pecho: [58, 10, 5], md: { m: [.10, .06, .72], codo: [-1, -.3, .1], giro: 80 }, mi: { c: [.30, -.20, .06], codo: [1, -.7, -.6], giro: 25, palma: 30 }, pd: { s: [-.26, -.17, 4, 48], flex: 20 } },
    { t: .37, cad: [.05, .79, .15, 40, 5, 2], pecho: [74, 10, 5], md: { m: [.38, .02, .52], codo: [-1, -.4, .4], giro: 80 } },
    { t: .52, cad: [.02, .83, .05, 2, 5, 0], pecho: [6, 8, 0], md: { c: [-.18, -.10, .32], codo: [-.8, -1, -.2], giro: 40 }, mi: { c: [.24, -.12, .32], codo: [.7, -1, -.2], giro: 30, palma: 34 }, pd: { s: [-.28, -.19, -30, 22], flex: 20 } }, P(.72)],
  // Marea: reúne las dos manos junto a la cadera y empuja con todo el cuerpo.
  Xia_Marea: [P(0),
    { t: .20, cad: [-.05, .72, -.12, -44, 6, 0], pecho: [-72, 8, 0], mi: { c: [-.02, -.26, .26], codo: [.9, -.7, 0], giro: 60, palma: 40 }, md: { c: [-.28, -.26, .10], codo: [-.9, -.6, -.7], giro: 20, palma: 40 }, pi: { s: [.24, .31, 0, 0], flex: 20 }, pd: { s: [-.28, -.19, -48, 2], flex: 20 } },
    { t: .31, cad: [.0, .74, .08, -14, 9, 0], pecho: [-20, 15, 0], mi: { m: [.10, -.10, .50], codo: [1, -.8, 0], giro: 10, palma: 66 }, md: { m: [-.14, -.12, .48], codo: [-1, -.8, 0], giro: 10, palma: 40 }, pi: { k: [.10, -.60, .34], rod: [0, .5, 1], flex: 0 }, pd: { s: [-.28, -.17, -24, 36], flex: 20 } },
    { t: .38, cad: [.02, .68, .26, 2, 12, 0], pecho: [0, 19, 0], mi: { m: [.11, .02, .80], codo: [1, -.8, 0], giro: 10, palma: 78 }, md: { m: [-.12, .0, .78], codo: [-1, -.8, 0], giro: 10, palma: 40 }, pi: { s: [.20, .60, 4, 0], flex: 10 }, pd: { s: [-.27, -.17, -6, 48], flex: 20 } },
    { t: .56, cad: [.02, .68, .27, 2, 12, 0], pecho: [0, 19, 0], mi: { m: [.11, .02, .80], codo: [1, -.8, 0], giro: 10, palma: 78 }, md: { m: [-.12, .0, .78], codo: [-1, -.8, 0], giro: 10, palma: 40 } },
    { t: .76, cad: [.0, .80, .08, -18, 6, 0], pecho: [-28, 10, 0], mi: { c: [.20, -.12, .42], codo: [.7, -1, -.1], giro: 25, palma: 45 }, md: { c: [-.20, -.16, .26], codo: [-.8, -1, -.3], giro: 20, palma: 0 }, pi: { k: [.08, -.66, .14], flex: 15 }, pd: { s: [-.28, -.19, -38, 18], flex: 20 } }, P(.98)],

  // ---------------------------------------------------------------- piernas
  // Grulla: de lado, con el cuerpo echado atrás y el canto del pie a la altura del pecho.
  Xia_Grulla: [P(0),
    { t: .14, cad: [-.12, .88, -.04, -50, -2, 4], pecho: [-54, 2, 4], pi: { m: [.02, -.18, .28], rod: [.4, .9, .6], flex: -5 }, pd: { s: [-.20, -.10, -78, 6], flex: 20 }, mi: DEDOS_AL_PECHO, md: { c: [-.26, -.10, .16], codo: [-.8, -1, -.3], giro: 20 } },
    { t: .25, cad: [-.12, .90, .02, -84, -4, 34], pecho: [-92, -4, 40], pi: { m: [.02, .28, .86], rod: [.6, .8, .2], flex: -14 }, pd: { s: [-.20, -.10, -112, 12], flex: 20 }, mi: { c: [.30, -.20, .12], codo: [.9, -.8, -.4], giro: 30, palma: 20 }, md: { c: [-.40, .10, .10], codo: [-.9, -.6, -.4], giro: 30 } },
    { t: .35, cad: [-.12, .90, .03, -85, -4, 35], pecho: [-93, -4, 41], pi: { m: [.02, .28, .86], rod: [.6, .8, .2], flex: -14 } },
    { t: .48, cad: [-.09, .88, -.01, -56, -1, 8], pecho: [-62, 3, 8], pi: { m: [.02, -.26, .38], rod: [.3, .8, .8], flex: 5 }, pd: { s: [-.23, -.14, -72, 6], flex: 20 }, mi: DEDOS_AL_PECHO }, P(.70)],
  // Abanico: la derecha sube tendida por fuera y barre en arco delante de la cara del rival.
  Xia_Abanico: [P(0),
    { t: .13, cad: [.07, .82, .08, -22, 8, 0], pecho: [-34, 12, 0], pd: { s: [-.28, -.19, -30, 42], flex: 30 }, pi: { s: [.22, .28, 20, 0], flex: 20 }, mi: DEDOS_AL_PECHO, md: { c: [-.34, -.10, .10], codo: [-.8, -.8, -.5], giro: 20 } },
    { t: .24, cad: [.17, .91, .12, 14, -6, -10], pecho: [-6, -4, -8], pd: { m: [-.52, .16, .52], rod: [-.2, .6, 1], flex: 35 }, pi: { s: [.22, .27, 34, 14], flex: 20 }, mi: { c: [.46, .02, .16], codo: [1, -.6, -.4], giro: 60, palma: 20 } },
    { t: .32, cad: [.18, .92, .10, 50, -10, -12], pecho: [26, -10, -12], pd: { m: [.04, .54, .72], rod: [0, .5, 1], flex: 30 }, pi: { s: [.22, .27, 70, 20], flex: 20 }, md: { c: [-.46, -.18, -.06], codo: [-.8, -.6, -.8], giro: 30 } },
    { t: .41, cad: [.17, .91, .10, 96, -4, -8], pecho: [64, -4, -10], pd: { m: [.62, .20, .52], rod: [.2, .5, 1], flex: 30 }, pi: { s: [.22, .27, 104, 18], flex: 20 } },
    { t: .55, cad: [.12, .87, .10, 58, 4, 0], pecho: [34, 8, 0], pd: { k: [-.08, -.48, .24], rod: [0, .5, 1], flex: 25 }, pi: { s: [.23, .29, 62, 10], flex: 20 }, mi: { c: [.30, -.12, .30], codo: [.7, -1, -.2], giro: 30, palma: 30 }, md: { c: [-.28, -.16, .14], codo: [-.8, -1, -.4], giro: 20 } }, P(.80)],
  // Escalera de nubes: sube como por un muro, un pie detrás del otro.
  Xia_Escalera: [P(0),
    { t: .14, cad: [.0, .62, .02, -22, 18, 0], pecho: [-32, 28, 0], mi: { c: [.30, -.34, .0], codo: [.8, -.4, -.8], giro: 20, palma: 0 }, md: { c: [-.32, -.34, -.02], codo: [-.8, -.4, -.8], giro: 20 }, pd: { s: [-.28, -.19, -36, 30], flex: 30 } },
    { t: .23, cad: [.0, .92, .10, -16, -2, 0], pecho: [-20, -2, 0], pi: { m: [.03, -.20, .34], rod: [0, .8, 1], flex: 0 }, pd: { s: [-.24, -.10, -20, 60], flex: 45 }, mi: { c: [.30, .06, .24], codo: [1, -.6, -.2], giro: 40, palma: 20 }, md: { c: [-.34, .0, .18], codo: [-1, -.6, -.3], giro: 20 } },
    { t: .32, cad: [.0, 1.22, .08, -14, -16, 0], pecho: [-16, -16, 0], pi: { m: [.03, .02, .90], rod: [0, 1, .3], flex: -8 }, pd: { k: [-.05, -.62, -.10], rod: [0, .2, 1], flex: 50 }, mi: { c: [.52, .04, .10], codo: [1, -.5, -.4], giro: 60, palma: 20 }, md: { c: [-.50, .0, .06], codo: [-1, -.5, -.5], giro: 30 } },
    { t: .45, cad: [.0, 1.42, .10, 4, -20, 0], pecho: [0, -18, 0], pd: { m: [-.02, .22, .86], rod: [0, 1, .3], flex: 20 }, pi: { k: [.06, -.52, .06], rod: [0, .4, 1], flex: 45 } },
    { t: .56, cad: [.0, 1.40, .10, 6, -16, 0], pecho: [2, -14, 0], pd: { m: [-.02, .26, .82], rod: [0, 1, .3], flex: 20 } },
    { t: .74, cad: [.0, .92, .10, -14, 6, 0], pecho: [-20, 10, 0], pd: { k: [-.10, -.74, .02], rod: [0, .2, 1], flex: 35 }, pi: { s: [.22, .30, 0, 40], flex: 35 }, mi: { c: [.42, .06, .16], codo: [1, -.6, -.3], giro: 50, palma: 20 } },
    { t: .85, cad: [.0, .68, .03, -22, 14, 0], pecho: [-32, 23, 0], pi: { s: [.24, .31, 0, 0], flex: 20 }, pd: { s: [-.28, -.19, -45, 14], flex: 20 }, mi: { c: [.28, -.16, .34], codo: [.7, -1, -.2], giro: 30, palma: 30 }, md: { c: [-.28, -.26, .10], codo: [-.8, -.8, -.6], giro: 15 } }, P(1.12)],

  // ---------------------------------------------------------------- salto
  // Meteoro: arriba encoge las piernas y se deja caer con la katana de punta, a dos manos.
  Xia_Meteoro: [G(0),
    { t: .14, cad: [.0, .58, .0, -20, 20, 0], pecho: [-28, 34, 0], md: { c: [-.30, -.32, .0], codo: [-.8, -.4, -.8], giro: 10, hoja: [-.45, -.30, -.70] }, mi: { c: [.26, -.34, .06], codo: [.8, -.4, -.8], giro: 20, palma: 0 }, pd: { s: [-.28, -.19, -38, 28], flex: 30 } },
    { t: .26, cad: [.0, .98, .08, -14, -4, 0], pecho: [-18, -8, 0], md: { m: [-.26, .30, .30], codo: [-1, -.2, .1], giro: 10, hoja: [-.20, .95, .22] }, mi: { c: [.26, .16, .30], codo: [1, -.5, 0], giro: 30, palma: 0 }, pi: { k: [.06, -.80, -.10], rod: [0, 0, 1], flex: 55 }, pd: { k: [-.06, -.78, -.16], rod: [0, 0, 1], flex: 55 } },
    { t: .46, cad: [.0, 1.02, .06, -8, -10, 0], pecho: [-8, -18, 0], md: { m: [-.06, .54, .16], codo: [-1, .1, .2], giro: 0, hoja: [.0, .30, -.95] }, mi: { m: [.06, .52, .14], codo: [1, .1, .2], giro: 0, palma: 0 }, pi: { k: [.09, -.36, .26], rod: [.2, .7, 1], flex: 40 }, pd: { k: [-.08, -.44, -.18], rod: [-.1, .3, 1], flex: 50 } },
    { t: .70, cad: [.0, 1.02, .08, -4, 4, 0], pecho: [-4, 8, 0], md: { m: [-.05, .40, .40], codo: [-1, .1, .3], giro: 0, hoja: [.0, -.90, .42] }, mi: { m: [.06, .48, .36], codo: [1, .1, .3], giro: 0, palma: 0 } },
    { t: .83, cad: [.0, .78, .14, -4, 16, 0], pecho: [-4, 30, 0], md: { m: [-.04, -.06, .56], codo: [-1, -.3, .2], giro: 0, hoja: [.0, -.96, .28] }, mi: { m: [.05, .02, .52], codo: [1, -.3, .2], giro: 0, palma: 0 }, pi: { s: [.24, .42, 6, 0], flex: 10 }, pd: { s: [-.26, -.16, -24, 40], flex: 20 } },
    { t: .90, cad: [.0, .52, .16, -4, 22, 0], pecho: [-4, 42, 0], md: { m: [-.03, -.30, .50], codo: [-1, -.2, .1], giro: 0, hoja: [.0, -.96, .28] }, mi: { m: [.06, -.20, .46], codo: [1, -.2, .1], giro: 0, palma: 0 } },
    { t: 1.12, cad: [.0, .52, .16, -4, 22, 0], pecho: [-4, 42, 0], md: { m: [-.03, -.31, .50], codo: [-1, -.2, .1], giro: 0, hoja: [.0, -.96, .28] } },
    { t: 1.38, cad: [.0, .72, .06, -18, 13, 0], pecho: [-28, 22, 0], md: { c: [-.28, -.30, .14], codo: [-.8, -.7, -.5], giro: 10, hoja: [-.45, -.35, .80] }, mi: { c: [.28, -.16, .32], codo: [.7, -1, -.2], giro: 30, palma: 30 }, pi: { k: [.08, -.62, .16], flex: 15 }, pd: { s: [-.28, -.19, -40, 18], flex: 20 } }, G(1.70)],

  // ---------------------------------------------------------------- especial
  // Invoca: planta la hoja a su costado, junta dos dedos ante la cara y los alza; las espadas se abren detrás.
  Xia_Invoca: [G(0),
    { t: .24, cad: [.0, .74, .0, -10, 8, 0], pecho: [-12, 13, 0], md: { c: [-.40, -.32, .06], codo: [-.9, -.6, -.6], giro: 10, hoja: [-.52, -.62, .58] }, mi: { m: [.03, .10, .30], codo: [1, -.7, .1], giro: 0, palma: 58 }, pi: { s: [.24, .33, 0, 0], flex: 20 }, pd: { s: [-.28, -.19, -40, 10], flex: 20 } },
    { t: .54, cad: [.0, .73, .0, -10, 8, 0], pecho: [-12, 14, 0], mi: { m: [.03, .12, .30], codo: [1, -.7, .1], giro: 0, palma: 60 } },
    { t: .80, cad: [.0, .88, .0, -14, -4, 0], pecho: [-16, -9, 0], mi: { m: [.12, .66, .14], codo: [1, .2, -.1], giro: 0, palma: 0 }, md: { c: [-.52, -.22, -.04], codo: [-.8, -.6, -.7], giro: 10, hoja: [-.72, -.60, .30] } },
    { t: 1.10, cad: [.0, .89, .0, -14, -5, 0], pecho: [-16, -11, 0], mi: { m: [.12, .67, .12], codo: [1, .2, -.1], giro: 0, palma: 0 } }],
  // Ordena: dos gestos seguidos, uno a cada lado. Cada uno manda una espada.
  Xia_Ordena: [
    { t: 0, cad: [.0, .86, .0, -18, 0, 0], pecho: [-24, -2, 0], mi: { m: [.26, .46, .26], codo: [1, -.3, 0], giro: 30, palma: 0 }, md: { c: [-.48, -.22, -.04], codo: [-.8, -.6, -.7], giro: 10, hoja: [-.70, -.60, .36] }, pi: { s: [.24, .31, 0, 0], flex: 20 }, pd: { s: [-.28, -.19, -45, 8], flex: 20 } },
    { t: .10, cad: [.02, .81, .08, -34, 6, 0], pecho: [-54, 10, 0], mi: { m: [-.10, .06, .82], codo: [.8, -1, 0], giro: 60, palma: 0 } },
    { t: .20, cad: [.02, .81, .08, -34, 6, 0], pecho: [-56, 10, 0], mi: { m: [-.16, .02, .80], codo: [.8, -1, 0], giro: 60, palma: 0 } },
    { t: .30, cad: [.0, .84, .03, -10, 2, 0], pecho: [-10, 3, 0], mi: { m: [.16, .40, .40], codo: [1, -.6, 0], giro: 40, palma: 0 } },
    { t: .40, cad: [.0, .81, .08, 4, 6, 0], pecho: [14, 10, 0], mi: { m: [.34, .06, .74], codo: [1, -.8, 0], giro: 60, palma: 0 } },
    { t: .50, cad: [.0, .81, .08, 5, 6, 0], pecho: [16, 10, 0], mi: { m: [.40, .02, .70], codo: [1, -.8, 0], giro: 60, palma: 0 } }],
  // Sentencia: alza la mano hacia la espada grande y la deja caer con ella.
  Xia_Sentencia: [
    { t: 0, cad: [.0, .84, .02, -12, 2, 0], pecho: [-14, 4, 0], mi: { m: [.22, .30, .46], codo: [1, -.5, 0], giro: 40, palma: 0 }, md: { c: [-.48, -.22, -.04], codo: [-.8, -.6, -.7], giro: 10, hoja: [-.70, -.60, .36] }, pi: { s: [.24, .31, 0, 0], flex: 20 }, pd: { s: [-.28, -.19, -45, 8], flex: 20 } },
    { t: .22, cad: [-.01, .89, -.04, -26, -7, 0], pecho: [-34, -15, 0], mi: { m: [.12, .68, .02], codo: [1, .2, -.2], giro: 0, palma: 40 }, md: { c: [-.54, -.16, -.10], codo: [-.8, -.5, -.8], giro: 10, hoja: [-.80, -.44, .10] } },
    { t: .52, cad: [-.01, .90, -.05, -27, -8, 0], pecho: [-36, -17, 0], mi: { m: [.12, .69, .0], codo: [1, .2, -.2], giro: 0, palma: 44 } },
    { t: .62, cad: [.03, .72, .16, -30, 13, 0], pecho: [-44, 24, 0], mi: { m: [.02, .04, .76], codo: [1, -.6, .1], giro: 80, palma: 40 }, md: { m: [-.50, -.12, -.34], codo: [-.8, -.2, -.6], giro: 10, hoja: [-.60, .10, -.80] }, pi: { s: [.23, .46, 2, 0], flex: 10 }, pd: { s: [-.28, -.18, -34, 34], flex: 20 } },
    { t: .72, cad: [.03, .64, .18, -30, 17, 0], pecho: [-44, 31, 0], mi: { m: [.02, -.28, .68], codo: [1, -.4, .1], giro: 85, palma: 50 } },
    { t: 1.15, cad: [.03, .64, .18, -30, 17, 0], pecho: [-44, 31, 0], mi: { m: [.02, -.29, .67], codo: [1, -.4, .1], giro: 85, palma: 50 } },
    { t: 1.45, cad: [.0, .80, .05, -26, 8, 0], pecho: [-40, 13, 0], mi: { c: [.22, -.12, .42], codo: [.6, -1, -.1], giro: 30, palma: 34 }, md: { c: [-.34, -.26, .0], codo: [-.8, -.6, -.7], giro: 10, hoja: [-.50, -.42, .70] }, pi: { k: [.08, -.66, .14], flex: 15 }, pd: { s: [-.28, -.19, -42, 14], flex: 20 } }, G(1.75)]
};

/** Cómo espera: como quien empuja agua. La palma se recoge al irse el peso atrás y se vuelve a tender al volver, y la hoja la sigue con retraso. Sustituye a la espera con katana. */
const REPOSO: Record<string, Clave[]> = { Sword_Idle: [G(0),
  { t: 1.7, cad: [-.038, .826, -.066, -33, 2, -1], pecho: [-54, 2, 2], mi: { c: [.20, -.17, .33], codo: [.7, -1, -.2], giro: 50, palma: 16 }, md: { c: [-.29, -.29, .01], codo: [-.9, -.5, -.7], giro: 10, hoja: [-.52, -.34, .74] } },
  { t: 3.3, cad: [.028, .816, .022, -19, 6, 1], pecho: [-34, 10, -2], mi: { c: [.23, -.07, .46], codo: [.6, -1, -.1], giro: 24, palma: 46 }, md: { c: [-.26, -.33, .07], codo: [-.9, -.6, -.7], giro: 10, hoja: [-.32, -.50, .82] } },
  { t: 4.7, cad: [.014, .842, .0, -24, 4, 0], pecho: [-42, 5, 1], mi: { c: [.25, -.13, .41], codo: [.6, -1, -.1], giro: 34, palma: 30 }, md: { c: [-.28, -.27, .03], codo: [-.9, -.6, -.7], giro: 10, hoja: [-.46, -.36, .80] } }, G(6.8)] };

/** Con dos dedos tendidos y los demás recogidos, como quien dirige una espada en el aire. */
const SENALA = new Set(['Xia_Garza', 'Xia_Rafaga', 'Xia_Invoca', 'Xia_Ordena', 'Xia_Sentencia']), IZQUIERDA = /^(index|middle|ring|pinky|thumb)_.*_l$/, CIERRA = /^(ring|pinky|thumb)/;

/** Las animaciones de Xiake: las suyas y las comunes. La mano izquierda va abierta: `reposo` guarda sus dedos tendidos. */
export function deXiake(cuerpo: THREE.Object3D, clips: THREE.AnimationClip[]) {
  const reposo = new Map<string, THREE.Quaternion>(); cuerpo.traverse(o => { if (IZQUIERDA.test(o.name)) reposo.set(o.name, o.quaternion.clone()); });
  const suyos = [...marciales(cuerpo, clips, GOLPES_XIAKE, undefined, true), ...marciales(cuerpo, clips, REPOSO, undefined, true)], q = new THREE.Quaternion();
  for (const c of suyos) for (const t of c.tracks) {
    const h = t.name.replace(/\.quaternion$/, ''), tendido = reposo.get(h); if (!tendido) continue; const cierra = SENALA.has(c.name) && CIERRA.test(h) ? .92 : CIERRA.test(h) ? .20 : .10;
    for (let i = 0; i < t.values.length; i += 4) { q.fromArray(t.values, i); tendido.clone().slerp(q, cierra).toArray(t.values, i); }
  }
  return { clips: [...suyos, ...clips.filter(c => c.name !== 'Sword_Idle' && !c.name.startsWith('Xia_'))] };
}
