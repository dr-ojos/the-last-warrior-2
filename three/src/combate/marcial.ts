// Golpes de puño y pie. No había patadas entre las animaciones libres, así que se construyen aquí al cargar, sobre el mismo
// esqueleto: unas pocas posturas clave por técnica (pelvis, pecho, manos y pies) y de ellas salen los 69 huesos a 60 fotogramas
// por segundo. Brazos y piernas se resuelven con cinemática inversa. El modelo del guerrero no cambia.
//
// Espacio del personaje: Y arriba, frente a +Z, su izquierda a +X. Metros y grados. Un giro positivo lleva el frente hacia su
// izquierda, así que adelanta el hombro derecho; una inclinación positiva es hacia delante; un ladeo positivo sube su izquierda.
import * as THREE from 'three';

export type Tres = [number, number, number];
/** `c`: la muñeca, en los ejes del pecho. `m`: en los del personaje. Siempre desde el punto medio entre los hombros. */
interface Mano { c?: Tres; m?: Tres; /** hacia dónde apunta el codo, en los mismos ejes */ codo?: Tres; /** 0, pulgar arriba; 90, palma abajo */ giro?: number; /** hacia dónde sale la hoja que lleva esa mano, en los ejes del personaje; sin ella, la muñeca sigue al antebrazo */ hoja?: Tres; /** grados que se dobla la muñeca hacia el dorso, para golpear con la palma */ palma?: number; /** solo la izquierda de un arma larga: 1, cogida al asta; 0, suelta */ ase?: number }
/** `s`: pie en el suelo: sitio de la bola del pie (x, z), hacia dónde apunta y cuánto levanta el talón. `k` y `m`: en el aire, tobillo desde la cadera, en los ejes de la pelvis o del personaje. */
interface Pata { s?: [number, number, number, number]; k?: Tres; m?: Tres; /** hacia dónde apunta la rodilla, en los ejes de la pelvis */ rod?: Tres; /** 0, pie en ángulo recto; positivo, empeine estirado */ flex?: number }
export interface Clave { t: number; /** x, y, z, giro, inclinación, ladeo */ cad?: [number, number, number, number, number, number]; /** giro, inclinación, ladeo */ pecho?: Tres; /** grados que la cabeza se agacha además de lo que le toca: para embestir con los cuernos o rugir */ cabeza?: number; /** cuánto abre los dedos la izquierda, de 0 (puño) a 1 */ garra?: number; mi?: Mano; md?: Mano; pi?: Pata; pd?: Pata;
  /** solo con escudo (escudo.ts): hacia dónde mira y hacia dónde queda su cabecera, en los ejes del personaje */ cara?: Tres; alza?: Tres }

// La guardia: los pies pisan donde los deja la postura de reposo con espada, para entrar y salir sin resbalar.
const MI: Mano = { c: [.10, .05, .36], codo: [.45, -1, -.1], giro: 25 }, MD: Mano = { c: [-.13, .01, .25], codo: [-.5, -1, -.15], giro: 25 };
const PI: Pata = { s: [.24, .31, 0, 0], flex: 20 }, PD: Pata = { s: [-.28, -.19, -45, 8], flex: 20 };
const guardia = (t: number, vuelta = 0): Clave => ({ t, cad: [0, .85, -.02, -22 + vuelta, 6, 0], pecho: [-34 + vuelta, 11, 0], mi: MI, md: MD, pi: { s: [.24, .31, vuelta, 0], flex: 20 }, pd: { s: [-.28, -.19, -45 + vuelta, 8], flex: 20 } });

export const CLAVES: Record<string, Clave[]> = {
  // ---------------------------------------------------------------- puños
  Marcial_Jab: [guardia(0),
    { t: .10, cad: [-.02, .84, -.06, -14, 6, 0], pecho: [-14, 9, 0], mi: { c: [.13, .02, .24], codo: [.5, -1, -.2], giro: 20 } },
    { t: .22, cad: [.03, .82, .12, -42, 5, 0], pecho: [-66, 13, -4], mi: { m: [.0, .04, .84], codo: [.5, -1, 0], giro: 90 }, md: { c: [-.08, .05, .20], codo: [-.5, -1, -.1], giro: 25 }, pd: { s: [-.28, -.19, -45, 26], flex: 20 } },
    { t: .30, cad: [.03, .82, .13, -43, 5, 0], pecho: [-68, 13, -4], mi: { m: [.0, .04, .84], codo: [.5, -1, 0], giro: 90 } },
    { t: .42, cad: [.01, .84, .04, -30, 6, 0], pecho: [-46, 11, 0], mi: { c: [.10, .04, .42], codo: [.45, -1, -.1], giro: 40 } }, guardia(.60)],
  Marcial_Directo: [guardia(0),
    { t: .11, cad: [-.05, .82, -.06, -32, 6, 0], pecho: [-50, 10, 2], md: { c: [-.16, -.02, .16], codo: [-.6, -1, -.4], giro: 20 } },
    { t: .24, cad: [.05, .80, .16, 34, 6, 0], pecho: [62, 16, 5], md: { m: [.02, .03, .86], codo: [-.5, -1, 0], giro: 90 }, mi: { c: [.10, .04, .18], codo: [.4, -1, -.1], giro: 20 }, pd: { s: [-.26, -.17, 8, 48], flex: 20 } },
    { t: .33, cad: [.05, .80, .17, 36, 6, 0], pecho: [65, 16, 5], md: { m: [.02, .03, .86], codo: [-.5, -1, 0], giro: 90 } },
    { t: .48, cad: [.02, .83, .06, 4, 6, 0], pecho: [8, 12, 0], md: { c: [-.13, .0, .34], codo: [-.5, -1, -.15], giro: 40 }, pd: { s: [-.27, -.18, -24, 24], flex: 20 } }, guardia(.68)],
  Marcial_Gancho: [guardia(0),
    { t: .13, cad: [.06, .78, .0, 16, 8, 3], pecho: [34, 15, 8], mi: { c: [.40, -.10, .16], codo: [1, -.5, -.6], giro: 50 }, md: { c: [-.10, .04, .22], codo: [-.5, -1, -.1], giro: 25 } },
    { t: .21, cad: [.05, .80, .06, -14, 6, 0], pecho: [-4, 11, 2], mi: { m: [.46, .02, .36], codo: [1, .1, -.3], giro: 80 }, pi: { s: [.24, .31, -30, 24], flex: 20 } },
    { t: .28, cad: [.01, .83, .10, -46, 4, -3], pecho: [-68, 7, -6], mi: { m: [.02, .06, .46], codo: [1, .1, .1], giro: 85 }, pi: { s: [.24, .31, -58, 40], flex: 20 } },
    { t: .37, cad: [.0, .83, .09, -60, 4, -3], pecho: [-94, 8, -6], mi: { m: [-.32, .04, .40], codo: [1, .1, .6], giro: 85 }, pi: { s: [.24, .31, -66, 42], flex: 20 } },
    { t: .54, cad: [.0, .84, .02, -36, 6, 0], pecho: [-52, 11, 0], mi: { c: [.08, .03, .34], codo: [.6, -1, 0], giro: 40 }, pi: { s: [.24, .31, -22, 12], flex: 20 } }, guardia(.74)],
  // Puño del revés con giro completo por la espalda: el brazo derecho llega estirado como un látigo.
  Marcial_Reves: [guardia(0),
    { t: .13, cad: [.06, .78, .06, 2, 10, 0], pecho: [26, 16, 0], md: { c: [.12, -.02, .30], codo: [-.8, -.6, .3], giro: 40 }, mi: { c: [.16, -.06, .22], codo: [.7, -1, -.1], giro: 25 }, pi: { s: [.17, .28, -20, 10], flex: 20 }, pd: { s: [-.24, -.14, -60, 40], flex: 20 } },
    { t: .27, cad: [.12, .82, .20, -140, 6, 0], pecho: [-150, 10, 0], md: { c: [.06, .0, .28], codo: [-.9, -.5, -.3], giro: 30 }, mi: { c: [.10, -.02, .20], codo: [.6, -1, -.1], giro: 25 }, pi: { s: [.17, .28, -120, 36], flex: 20 }, pd: { k: [-.02, -.70, -.10], flex: 25 } },
    { t: .39, cad: [.07, .82, .30, -246, 5, 0], pecho: [-276, 8, 0], md: { c: [-.83, .07, .13], codo: [-.1, -.35, -1], giro: 10 }, mi: { c: [.24, -.12, .16], codo: [.8, -.8, -.4], giro: 25 }, pi: { s: [.17, .28, -205, 24], flex: 20 }, pd: { s: [-.10, .66, -300, 0], flex: 0 } },
    { t: .48, cad: [.04, .82, .28, -292, 5, 0], pecho: [-338, 9, 0], md: { c: [-.72, .02, .23], codo: [-.44, -.8, -.5], giro: 20 }, mi: { c: [.20, -.06, .24], codo: [.7, -1, -.2], giro: 25 }, pi: { s: [.20, .30, -262, 20], flex: 20 }, pd: { s: [-.12, .62, -324, 6], flex: 0 } },
    { t: .68, cad: [.01, .83, .08, -360, 6, 0], pecho: [-376, 11, 0], md: { c: [-.20, -.02, .28], codo: [-.6, -1, -.2], giro: 25 }, pi: { s: [.23, .31, -345, 8], flex: 20 }, pd: { k: [-.10, -.70, -.06], flex: 20 } }, guardia(.90, -360)],

  // ---------------------------------------------------------------- patadas
  // Frontal con la pierna adelantada: rodilla arriba y empujón con la planta.
  Marcial_Frontal: [guardia(0),
    { t: .15, cad: [-.15, .88, -.10, -20, -2, 0], pecho: [-24, 6, 0], pi: { m: [-.02, -.24, .30], rod: [0, .8, 1], flex: 5 }, pd: { s: [-.22, -.13, -52, 4], flex: 20 } },
    { t: .26, cad: [-.14, .90, .0, -32, -16, 0], pecho: [-30, -17, 0], pi: { m: [-.03, .13, .90], rod: [0, 1, .3], flex: -8 }, mi: { c: [.20, -.08, .30], codo: [.6, -1, -.2], giro: 25 }, md: { c: [-.16, -.02, .24], codo: [-.6, -1, -.2], giro: 25 }, pd: { s: [-.22, -.13, -62, 12], flex: 20 } },
    { t: .34, cad: [-.14, .90, .01, -32, -16, 0], pecho: [-30, -17, 0], pi: { m: [-.03, .13, .90], rod: [0, 1, .3], flex: -8 } },
    { t: .46, cad: [-.12, .88, -.04, -24, -4, 0], pecho: [-30, 2, 0], pi: { m: [-.01, -.24, .42], rod: [0, .8, 1], flex: 5 } }, guardia(.68)],
  // Circular alta con la pierna de atrás: gira sobre el pie de apoyo, la cadera se abre y el empeine llega a la cabeza.
  Marcial_Circular: [guardia(0),
    { t: .12, cad: [.09, .83, .10, -30, 8, 0], pecho: [-48, 12, 0], pd: { s: [-.28, -.19, -35, 40], flex: 30 }, pi: { s: [.24, .31, 15, 0], flex: 20 } },
    { t: .23, cad: [.19, .90, .17, 34, 2, -20], pecho: [16, 4, -14], pd: { k: [-.34, -.02, -.16], rod: [-.35, .2, 1], flex: 45 }, pi: { s: [.24, .29, 62, 14], flex: 20 }, md: { c: [-.24, -.16, .16], codo: [-.7, -1, -.3], giro: 25 } },
    { t: .33, cad: [.21, .92, .15, 84, 0, -34], pecho: [52, 2, -40], pd: { m: [.0, .46, .79], rod: [0, .15, 1], flex: 55 }, pi: { s: [.24, .27, 112, 22], flex: 20 }, md: { c: [-.36, -.40, -.04], codo: [-.8, -.4, -1], giro: 25 }, mi: { c: [.06, .06, .26], codo: [.5, -1, 0], giro: 25 } },
    { t: .42, cad: [.21, .91, .14, 124, 0, -28], pecho: [84, 4, -34], pd: { m: [.55, .30, .62], rod: [0, .2, 1], flex: 50 }, pi: { s: [.24, .27, 138, 20], flex: 20 } },
    { t: .56, cad: [.17, .89, .14, 74, 2, -10], pecho: [40, 7, -10], pd: { k: [-.10, -.42, .22], rod: [-.1, .4, 1], flex: 25 }, pi: { s: [.24, .29, 80, 12], flex: 20 }, md: { c: [-.22, -.12, .20], codo: [-.6, -1, -.2], giro: 25 } }, guardia(.80)],
  // Giratoria de talón: da la espalda, y la pierna izquierda barre la altura de la cabeza.
  Marcial_Giratoria: [guardia(0),
    { t: .13, cad: [-.02, .78, .10, 40, 8, 0], pecho: [28, 14, 0], pd: { s: [-.05, .24, 60, 14], flex: 20 }, pi: { s: [.24, .20, 40, 30], flex: 20 }, mi: { c: [.16, -.04, .26], codo: [.6, -1, -.1], giro: 25 }, md: { c: [-.06, .0, .28], codo: [-.6, -1, -.1], giro: 25 } },
    { t: .26, cad: [-.06, .88, .16, 150, 4, 8], pecho: [172, 6, 8], pd: { s: [-.05, .24, 150, 24], flex: 20 }, pi: { k: [.16, -.34, .18], rod: [.3, .5, 1], flex: 10 } },
    { t: .36, cad: [-.08, .92, .14, 236, 0, 30], pecho: [252, 0, 36], pd: { s: [-.05, .24, 225, 28], flex: 20 }, pi: { k: [.80, .34, .16], rod: [0, .1, 1], flex: 5 }, mi: { c: [.30, -.22, .14], codo: [.8, -.8, -.4], giro: 25 }, md: { c: [-.20, -.02, .24], codo: [-.6, -1, -.1], giro: 25 } },
    { t: .44, cad: [-.08, .92, .13, 284, 0, 32], pecho: [300, 0, 40], pd: { s: [-.05, .24, 268, 26], flex: 20 }, pi: { k: [.78, .42, -.10], rod: [0, .1, 1], flex: 20 } },
    { t: .54, cad: [-.07, .90, .12, 330, 2, 16], pecho: [338, 4, 20], pd: { s: [-.05, .24, 304, 14], flex: 20 }, pi: { k: [.44, -.18, -.30], rod: [.2, .1, 1], flex: 25 } },
    { t: .70, cad: [-.03, .84, .06, 346, 6, 0], pecho: [340, 10, 0], pi: { s: [.24, .33, 356, 6], flex: 20 }, pd: { k: [-.08, -.70, -.08], flex: 20 } }, guardia(.90, 360)],

  // ---------------------------------------------------------------- técnicas
  // Tornado: salto con vuelta y cuarto, y patada circular en lo más alto.
  Marcial_Tornado: [guardia(0),
    { t: .14, cad: [.02, .68, .04, -36, 16, 0], pecho: [-62, 24, 0], mi: { c: [-.06, -.16, .32], codo: [.8, -.8, 0], giro: 25 }, md: { c: [-.40, -.26, -.06], codo: [-.8, -.5, -.6], giro: 25 }, pd: { s: [-.28, -.19, -40, 30], flex: 30 }, pi: { s: [.24, .31, 10, 12], flex: 20 } },
    { t: .27, cad: [.06, .96, .12, 92, 4, 0], pecho: [128, 4, 4], mi: { c: [.38, .06, .06], codo: [.8, -.6, -.4], giro: 25 }, md: { c: [.02, .08, .34], codo: [-.8, -.6, .1], giro: 25 }, pd: { k: [-.14, -.58, .30], rod: [-.1, .4, 1], flex: 35 }, pi: { s: [.22, .28, 70, 62], flex: 45 } },
    { t: .40, cad: [.05, 1.26, .14, 236, 0, 6], pecho: [276, 2, 6], mi: { c: [.18, -.02, .20], codo: [.7, -1, -.1], giro: 25 }, md: { c: [-.10, .02, .22], codo: [-.6, -1, 0], giro: 25 }, pi: { k: [.18, -.24, .26], rod: [.3, .6, 1], flex: 30 }, pd: { k: [-.10, -.74, -.16], rod: [0, 0, 1], flex: 50 } },
    { t: .51, cad: [.04, 1.35, .12, 366, 0, -14], pecho: [372, 2, -10], pd: { k: [-.36, -.06, -.16], rod: [-.3, .2, 1], flex: 45 }, pi: { k: [.12, -.46, .12], rod: [.2, .2, 1], flex: 35 } },
    { t: .60, cad: [.04, 1.33, .12, 446, 0, -30], pecho: [416, 0, -36], pd: { m: [.0, .14, .90], rod: [0, .15, 1], flex: 55 }, pi: { k: [.06, -.40, -.10], rod: [.2, 0, 1], flex: 40 }, md: { c: [-.38, -.38, -.04], codo: [-.8, -.4, -1], giro: 25 }, mi: { c: [.10, .06, .26], codo: [.5, -1, 0], giro: 25 } },
    { t: .69, cad: [.05, 1.20, .12, 494, 0, -20], pecho: [456, 4, -26], pd: { m: [.62, -.02, .56], rod: [0, .2, 1], flex: 45 }, pi: { k: [.08, -.72, .04], rod: [0, 0, 1], flex: 40 } },
    { t: .82, cad: [.10, .80, .12, 452, 10, -4], pecho: [420, 20, -4], pi: { s: [.24, .29, 430, 10], flex: 20 }, pd: { k: [-.16, -.52, .14], rod: [-.1, .4, 1], flex: 25 }, mi: { c: [.22, -.12, .26], codo: [.7, -1, -.1], giro: 25 }, md: { c: [-.30, -.14, .16], codo: [-.7, -1, -.3], giro: 25 } },
    { t: .96, cad: [.04, .76, .04, 376, 12, 0], pecho: [350, 20, 0], pi: { s: [.24, .31, 385, 4], flex: 20 }, pd: { s: [-.28, -.17, 330, 14], flex: 20 } }, guardia(1.18, 360)],
  // Voladora: de costado en el aire, una pierna recogida y la otra como una lanza.
  Marcial_Voladora: [
    { t: 0, cad: [.0, .84, .04, -6, 12, 0], pecho: [-12, 18, 0], mi: { c: [.20, -.12, .28], codo: [.6, -1, -.4], giro: 25 }, md: { c: [-.24, -.16, .06], codo: [-.6, -1, -.8], giro: 25 }, pi: { s: [.12, .20, 0, 10], flex: 20 }, pd: { k: [-.04, -.72, -.24], rod: [0, 0, 1], flex: 45 } },
    { t: .13, cad: [.05, .92, .14, 14, 4, 0], pecho: [6, 8, 0], pd: { m: [-.04, -.26, .28], rod: [0, .7, 1], flex: 15 }, pi: { s: [.12, .20, 10, 58], flex: 45 }, mi: { c: [.14, .04, .36], codo: [.6, -1, 0], giro: 25 } },
    { t: .26, cad: [.02, 1.20, .12, 62, 0, -22], pecho: [44, 2, -20], pd: { m: [-.02, .02, .34], rod: [-.1, .5, 1], flex: -5 }, pi: { k: [.10, -.44, -.14], rod: [.4, -.1, 1], flex: 30 }, mi: { c: [.24, -.04, .16], codo: [.7, -1, -.2], giro: 25 }, md: { c: [-.24, -.10, .20], codo: [-.7, -1, 0], giro: 25 } },
    { t: .35, cad: [.0, 1.26, .10, 86, 0, -42], pecho: [66, 0, -46], pd: { m: [.0, .06, .915], rod: [0, .3, 1], flex: -15 }, pi: { k: [.0, -.26, -.10], rod: [.6, -.3, 1], flex: 35 }, mi: { c: [.22, .0, .18], codo: [.7, -1, -.2], giro: 25 }, md: { m: [-.10, -.10, .46], codo: [-1, -.2, 0], giro: 50 } },
    { t: .52, cad: [.0, 1.18, .10, 88, 0, -40], pecho: [68, 0, -44], pd: { m: [.0, .02, .915], rod: [0, .3, 1], flex: -15 }, pi: { k: [.0, -.28, -.10], rod: [.6, -.3, 1], flex: 35 }, md: { m: [-.10, -.12, .46], codo: [-1, -.2, 0], giro: 50 } },
    { t: .66, cad: [.0, .92, .14, 58, 8, -8], pecho: [44, 14, -10], pd: { m: [-.02, -.70, .30], rod: [0, .2, 1], flex: 10 }, pi: { k: [.10, -.56, -.24], rod: [.3, 0, 1], flex: 35 }, md: { c: [-.28, -.14, .16], codo: [-.7, -1, -.2], giro: 25 }, mi: { c: [.30, -.06, .14], codo: [.8, -.8, -.3], giro: 25 } },
    { t: .78, cad: [.0, .70, .10, 34, 18, 0], pecho: [26, 30, 0], pd: { s: [-.10, .40, 24, 0], flex: 10 }, pi: { s: [.22, -.16, 40, 40], flex: 30 } }, guardia(1.10)],
  // Puño del dragón: de cuclillas a lo más alto, con una vuelta entera subiendo.
  Marcial_Dragon: [guardia(0),
    { t: .14, cad: [-.04, .60, .02, -36, 20, 0], pecho: [-58, 34, 6], md: { c: [-.24, -.40, .06], codo: [-.4, -.4, -1], giro: -40 }, mi: { c: [.10, .02, .30], codo: [.5, -1, -.1], giro: 25 }, pd: { s: [-.28, -.19, -35, 30], flex: 30 } },
    { t: .24, cad: [.02, .80, .12, 16, 6, 0], pecho: [26, 10, 0], md: { m: [-.04, -.10, .44], codo: [-.2, -1, -.2], giro: -80 }, mi: { c: [.18, -.06, .20], codo: [.6, -1, -.3], giro: 25 }, pd: { s: [-.24, -.14, 10, 58], flex: 40 } },
    { t: .31, cad: [.04, 1.02, .16, 58, -6, 0], pecho: [78, -10, 0], md: { m: [.0, .30, .42], codo: [-.1, -1, .4], giro: -90 }, pd: { k: [-.04, -.44, .30], rod: [0, .6, 1], flex: 30 }, pi: { s: [.22, .29, 40, 64], flex: 50 } },
    { t: .42, cad: [.03, 1.36, .16, 156, -8, 0], pecho: [176, -10, -8], md: { m: [.02, .60, .14], codo: [-.3, .2, 1], giro: -90 }, mi: { c: [.26, -.34, .02], codo: [.8, -.4, -.6], giro: 25 }, pd: { k: [-.02, -.30, .32], rod: [0, .7, 1], flex: 40 }, pi: { k: [.03, -.89, -.08], rod: [0, 0, 1], flex: 60 } },
    { t: .56, cad: [.02, 1.34, .12, 272, -4, 0], pecho: [286, -4, -6], md: { m: [.0, .56, .06], codo: [-1, .3, 0], giro: -80 }, pd: { k: [-.03, -.44, .24], rod: [0, .5, 1], flex: 40 }, pi: { k: [.05, -.84, -.12], rod: [0, 0, 1], flex: 55 } },
    { t: .72, cad: [.0, .84, .04, 334, 10, 0], pecho: [326, 18, 0], md: { c: [-.24, .06, .26], codo: [-.7, -1, 0], giro: 0 }, mi: { c: [.22, -.12, .24], codo: [.7, -1, -.2], giro: 25 }, pi: { s: [.24, .31, 356, 22], flex: 20 }, pd: { s: [-.28, -.19, 320, 32], flex: 20 } },
    { t: .82, cad: [.0, .70, .0, 340, 16, 0], pecho: [328, 26, 0], md: { c: [-.18, -.04, .26], codo: [-.6, -1, -.1], giro: 25 }, pi: { s: [.24, .31, 360, 0], flex: 20 }, pd: { s: [-.28, -.19, 315, 14], flex: 20 } }, guardia(1.08, 360)],
  // Barrido: sentado sobre el talón, la pierna derecha siega el suelo en redondo.
  Marcial_Barrido: [guardia(0),
    { t: .15, cad: [.10, .46, .02, -20, 16, 0], pecho: [-34, 36, 0], pi: { s: [.17, .20, 5, 34], flex: 20 }, pd: { k: [-.58, -.35, -.30], rod: [-.4, .8, .5], flex: 15 }, mi: { c: [.16, -.24, .34], codo: [.8, -.8, -.1], giro: 60 }, md: { c: [-.34, -.10, .04], codo: [-.9, -.5, -.6], giro: 25 } },
    { t: .27, cad: [.12, .43, .06, 70, 14, 4], pecho: [44, 40, 4], pi: { s: [.17, .20, 80, 42], flex: 20 }, pd: { k: [-.80, -.33, .02], rod: [-.1, 1, .4], flex: 10 }, mi: { c: [.26, -.34, .30], codo: [.9, -.4, -.3], giro: 80 }, md: { c: [-.32, .02, .10], codo: [-.9, -.5, -.5], giro: 25 } },
    { t: .39, cad: [.12, .43, .10, 190, 14, 4], pecho: [160, 40, 4], pi: { s: [.17, .20, 190, 44], flex: 20 }, pd: { k: [-.81, -.33, .06], rod: [-.1, 1, .4], flex: 10 } },
    { t: .51, cad: [.12, .46, .06, 292, 14, 2], pecho: [262, 36, 2], pi: { s: [.18, .22, 290, 40], flex: 20 }, pd: { k: [-.72, -.35, .08], rod: [-.1, 1, .4], flex: 10 } },
    { t: .65, cad: [.06, .60, .02, 336, 14, 0], pecho: [318, 28, 0], pi: { s: [.22, .28, 346, 20], flex: 20 }, pd: { k: [-.36, -.50, -.10], rod: [-.2, .6, .8], flex: 15 }, mi: { c: [.16, -.08, .32], codo: [.6, -1, -.1], giro: 30 }, md: { c: [-.20, -.04, .22], codo: [-.6, -1, -.2], giro: 25 } }, guardia(.90, 360)]
};
export const MARCIALES = new Set(Object.keys(CLAVES));
/** con estas animaciones la espada se empuña del revés, pegada al antebrazo: las de arriba y las palmas y patadas de Xiake */
export const DEL_REVES = new Set([...MARCIALES, 'Xia_Palma', 'Xia_Manga', 'Xia_Marea', 'Xia_Grulla', 'Xia_Abanico', 'Xia_Escalera']);

// ------------------------------------------------------------------ de las posturas a los huesos
const V = THREE.Vector3, Q = THREE.Quaternion, FPS = 60, RAD = Math.PI / 180, ARRIBA = new V(0, 1, 0), DEDOS = /^(index|middle|ring|pinky|thumb)/;
const v = (a: ArrayLike<number>) => new V(a[0], a[1], a[2]);
const suave = (x: number, a: number, b: number) => { const t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
const gira = (giro: number, inclina: number, ladea: number) => new Q().setFromEuler(new THREE.Euler(inclina * RAD, giro * RAD, ladea * RAD, 'YXZ'));
/** Pasa por todas las posturas sin rebotar: la velocidad en cada una es la media armónica de los tramos vecinos. */
function curva(ts: number[], xs: number[], t: number) {
  const n = ts.length; if (t <= ts[0]) return xs[0]; if (t >= ts[n - 1]) return xs[n - 1]; let i = 0; while (t > ts[i + 1]) i++;
  const m = (k: number) => (xs[k + 1] - xs[k]) / (ts[k + 1] - ts[k]), roce = (k: number) => { if (k === 0 || k === n - 1) return 0; const a = m(k - 1), b = m(k); return a * b <= 0 ? 0 : 2 * a * b / (a + b); };
  const h = ts[i + 1] - ts[i], x = (t - ts[i]) / h, y = 1 - x; return xs[i] * y * y * (1 + 2 * x) + xs[i + 1] * x * x * (3 - 2 * x) + h * x * y * (roce(i) * y - roce(i + 1) * x);
}
/** base ortonormal con el primer eje en `d` y el tercero perpendicular a `d` y a `p` */
const base = (d: THREE.Vector3, p: THREE.Vector3) => { const x = d.clone().normalize(), z = new V().crossVectors(x, p).normalize(); return new Q().setFromRotationMatrix(new THREE.Matrix4().makeBasis(x, new V().crossVectors(z, x), z)); };

/** Un arma larga, que se coge con las dos manos: hasta dónde puede resbalar la izquierda por el asta, en metros desde la derecha y hacia la punta. */
export interface Asta { de: number; a: number }
/** Lo que mide el arma desde el puño: hacia atrás (negativo) y hacia la punta. `dos`: hay otra igual en la izquierda. */
export interface Arma { cola: number; punta: number; dos?: boolean }
/** Cómo cae el mango en un puño, en los ejes de su mano: por dónde pasa y hacia dónde sale. */
export interface Asidero { centro: THREE.Vector3; hoja: THREE.Vector3 }
const o1 = new V(), o2 = new V(), o3 = new V(), o4 = new V(), g1 = new Q();
/** Dónde va la muñeca izquierda para coger el asta que empuña la derecha: gira lo mínimo, y resbala hasta donde le llega el brazo. Escribe en `meta` y `giro`. */
export function resbala(asta: Asta, d: Asidero, i: Asidero, derecha: THREE.Vector3, giroD: THREE.Quaternion, izquierda: THREE.Vector3, giroI: THREE.Quaternion, hombro: THREE.Vector3, largo: number, meta: THREE.Vector3, giro: THREE.Quaternion) {
  const eje = o1.copy(d.hoja).applyQuaternion(giroD), nace = o2.copy(d.centro).applyQuaternion(giroD).add(derecha), quiere = o3.copy(i.centro).applyQuaternion(giroI).add(izquierda).sub(nace).dot(eje);
  giro.copy(g1.setFromUnitVectors(o3.copy(i.hoja).applyQuaternion(giroI), eje)).multiply(giroI);
  const muneca = nace.sub(o3.copy(i.centro).applyQuaternion(giro)), b = o4.subVectors(muneca, hombro).dot(eje), r = b * b - o4.lengthSq() + largo * largo, s = Math.sqrt(Math.max(0, r)), a = Math.max(asta.de, -b - s), z = Math.min(asta.a, -b + s);
  const y = r > 0 && a <= z ? Math.max(a, Math.min(z, quiere)) : Math.max(asta.de, Math.min(asta.a, -b)); return meta.copy(muneca).addScaledVector(eje, y);
}
/** Los asideros de las dos manos con los dedos cerrados. `sitio` y `local` son los de `marciales`. */
const asidero = (I: Record<string, number>, padre: number[], sitio: THREE.Vector3[], local: THREE.Quaternion[], l: 'l' | 'r'): Asidero => {
  const p = (n: string) => { let h = I[`${n}_${l}`]; const x = sitio[h].clone(); for (h = padre[h]; h !== I['hand_' + l]; h = padre[h]) x.applyQuaternion(local[h]).add(sitio[h]); return x; };
  const hoja = p('index_01').sub(p('pinky_01')).normalize(), nudillo = p('middle_01'), filo = nudillo.clone(); filo.addScaledVector(hoja, -filo.dot(hoja)).normalize(); const palma = p('middle_03').add(p('ring_03')).multiplyScalar(.5).sub(nudillo); palma.addScaledVector(hoja, -palma.dot(hoja)); palma.addScaledVector(filo, -palma.dot(filo)).normalize();
  return { hoja, centro: p('index_01').add(p('pinky_01')).multiplyScalar(.5).addScaledVector(palma, .026).addScaledVector(filo, -.012) };
};

/** Construye las animaciones para el esqueleto de `cuerpo`. Los dedos cerrados se copian de `clips`. */
export function marciales(cuerpo: THREE.Object3D, clips: THREE.AnimationClip[], claves: Record<string, Clave[]> = CLAVES, /** recoge el giro del escudo respecto al pecho */ escudos?: Map<string, Float32Array>, /** la muñeca de la espada va de una postura a otra por el camino corto, en vez de seguir a la hoja en cada instante: sin volteretas de la mano */ suelta = false, /** la izquierda coge la misma arma que la derecha */ asta?: Asta, /** se rellena con los asideros de las dos manos */ manos?: { d?: Asidero; i?: Asidero }, /** el arma que lleva: se aparta sola del tronco y de la cabeza, y los codos no dan la vuelta */ arma?: Arma): THREE.AnimationClip[] {
  let piel: THREE.SkinnedMesh | undefined; cuerpo.traverse(o => { if (o instanceof THREE.SkinnedMesh) piel ??= o; });
  const huesos: THREE.Bone[] = []; cuerpo.traverse(o => { if (o instanceof THREE.Bone) huesos.push(o); });
  const I: Record<string, number> = {}; huesos.forEach((h, i) => { I[h.name] = i; }); const padre = huesos.map(h => h.parent instanceof THREE.Bone ? huesos.indexOf(h.parent) : -1), s = new V();
  // reposo de cada hueso en el espacio del personaje
  const rq: THREE.Quaternion[] = [], rp: THREE.Vector3[] = [];
  huesos.forEach(h => { const q = new Q(), p = new V(), k = piel!.skeleton.bones.findIndex(b => b.name === h.name); piel!.skeleton.boneInverses[k].clone().invert().premultiply(piel!.bindMatrix).decompose(p, q, s); rq.push(q); rp.push(p); });
  const local = huesos.map((_, i) => padre[i] < 0 ? rq[i].clone() : rq[padre[i]].clone().invert().multiply(rq[i])), sitio = huesos.map((_, i) => padre[i] < 0 ? rp[i].clone() : rp[i].clone().sub(rp[padre[i]]).applyQuaternion(rq[padre[i]].clone().invert())), abiertos = local.map(q => q.clone());
  // puños: el izquierdo de un puñetazo y el derecho empuñando la espada
  const mez = new THREE.AnimationMixer(cuerpo); for (const [clip, t, lado] of [['Punch_Jab', .2, '_l'], ['Sword_Idle', .2, '_r']] as const) { mez.stopAllAction(); mez.clipAction(clips.find(c => c.name === clip)!).reset().play(); mez.setTime(t); huesos.forEach((h, i) => { if (DEDOS.test(h.name) && h.name.endsWith(lado)) local[i].copy(h.quaternion); }); } mez.stopAllAction(); mez.uncacheRoot(cuerpo);
  const enD = asidero(I, padre, sitio, local, 'r'), enI = asidero(I, padre, sitio, local, 'l'); if (manos) { manos.d = enD; manos.i = enI; }

  // Las posturas están medidas en el cuerpo del guerrero. En otro más pequeño (Kira) se encogen en proporción a sus piernas y sus brazos.
  const mide = (a: string, b: string) => rp[I[a]].distanceTo(rp[I[b]]), uno = (x: number) => Math.abs(x - 1) < .01 ? 1 : x, talla = uno(rp[I.pelvis].y / 1.0003), alcance = uno((mide('upperarm_l', 'lowerarm_l') + mide('lowerarm_l', 'hand_l')) / .551);
  const HOMBROS = talla === 1 ? new V(0, 1.466, .017) : rp[I.upperarm_l].clone().add(rp[I.upperarm_r]).multiplyScalar(.5);
  const miembro = (a: string, b: string, c: string, polo?: THREE.Vector3) => { const [A, B, C] = [I[a], I[b], I[c]], eje = rp[C].clone().sub(rp[A]), p = polo ?? rp[B].clone().sub(rp[A]), n = new V().crossVectors(eje, p).normalize(), de = (x: number, y: number) => { const d = rp[y].clone().sub(rp[x]); return base(d, new V().crossVectors(n, d)).invert(); }; return { A, B, C, l1: rp[A].distanceTo(rp[B]), l2: rp[B].distanceTo(rp[C]), alto: de(A, B), bajo: de(B, C) }; };
  const brazos = ['l', 'r'].map(l => miembro('upperarm_' + l, 'lowerarm_' + l, 'hand_' + l)), piernas = ['l', 'r'].map(l => miembro('thigh_' + l, 'calf_' + l, 'foot_' + l, new V(0, 0, 1)));

  // la hoja sale del puño a lo ancho de los nudillos, y ese eje va fijo a la mano
  const hojaReposo = rp[I.index_01_r].clone().sub(rp[I.pinky_01_r]).normalize(), nudillos = [rp[I.index_01_l].clone().sub(rp[I.pinky_01_l]).normalize(), hojaReposo];
  return Object.entries(claves).map(([nombre, pasos]) => {
    // cada postura hereda de la anterior lo que no dice
    const llenas: Required<Clave>[] = []; for (const c of pasos) llenas.push({ ...llenas.at(-1), ...c } as Required<Clave>);
    const ts = llenas.map(c => c.t), en = (t: number, f: (c: Required<Clave>) => number) => curva(ts, llenas.map(f), t), vec = (t: number, f: (c: Required<Clave>) => THREE.Vector3) => { const p = llenas.map(f); return new V(...(['x', 'y', 'z'] as const).map(e => curva(ts, p.map(q => q[e]), t)) as Tres); };
    const dura = ts.at(-1)!, n = Math.round(dura * FPS) + 1, tiempos = Array.from({ length: n }, (_, f) => Math.min(dura, f / FPS)), giros = huesos.map(() => new Float32Array(n * 4)), pelvis = new Float32Array(n * 3), escudo = escudos && llenas[0].cara ? new Float32Array(n * 4) : undefined;
    const munecas: THREE.Quaternion[][] = [[], []]; let capta = -1;
    // Con el brazo estirado hacia donde apunta el codo, no hay un lado mejor que otro y el codo saltaba de uno a otro en un fotograma.
    // Una primera vuelta apunta por dónde va el codo en cada instante, sin dejarle correr más de lo que gira un brazo.
    const codos: THREE.Vector3[][] = [[], [], []]; let ensaya = false, mide = false; const aparta: THREE.Vector3[][] = [[], []]; let falta: THREE.Vector3[][] = [[], []], antesI: THREE.Quaternion | undefined;
    const guia = (j: number, t: number, u: THREE.Vector3, polo: THREE.Vector3) => {
      if (!arma) return polo; const x = Math.min(n - 1, Math.round(t * FPS)), l = codos[j]; if (!ensaya) return l[x];
      const q = polo.clone().addScaledVector(u, -polo.dot(u)), w = suave(q.length() / polo.length(), .12, .45); if (!x) return l[0] = q.normalize();
      const p = l[x - 1].clone().addScaledVector(u, -l[x - 1].dot(u)).normalize(), an = Math.atan2(u.dot(new V().crossVectors(p, q)), p.dot(q)); return l[x] = p.applyAxisAngle(u, Math.max(-.26, Math.min(.26, an * w)));
    };
    const posa = (t: number, f: number) => {
      const wq = rq.map(q => q.clone()), wp = rp.map(p => p.clone()), hecho = new Set<number>();
      /** coloca un hueso con el giro que se le pide respecto a su reposo */
      const pon = (i: number, d: THREE.Quaternion) => { wq[i].multiplyQuaternions(d, rq[i]); hecho.add(i); }, ve = (i: number) => wp[i].copy(sitio[i]).applyQuaternion(wq[padre[i]]).add(wp[padre[i]]);
      /** estira o dobla un miembro para que su extremo llegue a `meta`, con la articulación hacia `polo` */
      const llega = (m: typeof brazos[0], meta: THREE.Vector3, polo: THREE.Vector3) => {
        const A = wp[m.A], u = meta.clone().sub(A), d = Math.max(Math.abs(m.l1 - m.l2) + .04, Math.min((m.l1 + m.l2) * .992, u.length())); u.normalize(); const p = polo.clone().addScaledVector(u, -polo.dot(u)).normalize(), nn = new V().crossVectors(u, p).normalize();
        const x = (m.l1 * m.l1 - m.l2 * m.l2 + d * d) / (2 * d), B = A.clone().addScaledVector(u, x).addScaledVector(p, Math.sqrt(Math.max(0, m.l1 * m.l1 - x * x))), C = A.clone().addScaledVector(u, d), d1 = B.clone().sub(A), d2 = C.clone().sub(B);
        const q1 = base(d1, new V().crossVectors(nn, d1)).multiply(m.alto), q2 = base(d2, new V().crossVectors(nn, d2)).multiply(m.bajo); pon(m.A, q1); wp[m.B].copy(B); pon(m.B, q2); wp[m.C].copy(C); return q2;
      };
      // pelvis, espalda y cabeza
      const c = [0, 1, 2, 3, 4, 5].map(k => en(t, q => q.cad[k])), Rp = gira(c[3], c[4], c[5]), P = [0, 1, 2].map(k => en(t, q => q.pecho[k])), Rt = gira(P[0], P[1], P[2]), Yp = new Q().setFromAxisAngle(ARRIBA, c[3] * RAD);
      pon(I.pelvis, Rp); wp[I.pelvis].set(c[0] * talla, c[1] * talla, c[2] * talla); ([['spine_01', .28], ['spine_02', .62], ['spine_03', 1]] as const).forEach(([h, k]) => { ve(I[h]); pon(I[h], Rp.clone().slerp(Rt, k)); });
      const vueltas = Math.round(P[1] / 360) * 360, dobla = P[1] - vueltas, cabeceo = vueltas + dobla * (.25 + .75 * suave(Math.abs(dobla), 60, 120));      // la cabeza se queda a plomo, salvo en un mortal
      let gc = -P[0] % 360; gc = gc > 180 ? gc - 360 : gc < -180 ? gc + 360 : gc; const mira = Math.max(-68, Math.min(68, gc)) * (1 - suave(Math.abs(gc), 115, 175)), Rc = gira(P[0] + mira, cabeceo + (llenas.some(q => q.cabeza) ? en(t, q => q.cabeza ?? 0) : 0), P[2] * .35); ve(I.neck_01); pon(I.neck_01, Rt.clone().slerp(Rc, .45)); ve(I.head); pon(I.head, Rc);
      // brazos: la clavícula acompaña a la mano cuando va lejos
      const O = HOMBROS.clone().sub(rp[I.spine_03]).applyQuaternion(Rt).add(wp[I.spine_03]);
      (['mi', 'md'] as const).forEach((cual, k) => {
        const l = k ? 'r' : 'l', m = brazos[k], eje = (x: Tres | undefined, y: Tres | undefined) => x ? v(x).applyQuaternion(Rt) : v(y!), meta = vec(t, q => eje(q[cual].c, q[cual].m)).multiplyScalar(alcance).add(O), polo = vec(t, q => { const e = v(q[cual].codo!); return q[cual].c ? e.applyQuaternion(Rt) : e; });
        const cl = I['clavicle_' + l]; ve(cl); const hombro = sitio[m.A].clone().applyQuaternion(Rt.clone().multiply(rq[cl])), a = hombro.clone().normalize(), b = meta.clone().sub(wp[cl]).normalize(), lejos = suave(meta.distanceTo(wp[cl].clone().add(hombro)), .30, .56), g = new Q().setFromUnitVectors(a, b), an = 2 * Math.acos(Math.min(1, Math.abs(g.w)));
        pon(cl, new Q().slerp(g, an > 1e-3 ? Math.min(.34, .42 / an) * lejos : 0).multiply(Rt)); ve(m.A); const por = guia(k, t, meta.clone().sub(wp[m.A]).normalize(), polo), Rb = llega(m, meta, por), fuera = wp[m.C].clone().sub(wp[m.B]).normalize(), mano = new Q().setFromAxisAngle(fuera, en(t, q => q[cual].giro!) * RAD * (k ? -1 : 1)).multiply(Rb);
        const suya = munecas[k]; if (llenas[0][cual].hoja) if (suelta && capta < 0 && !ensaya) { const u = curva(ts, ts.map((_, x) => x), t), i = Math.min(ts.length - 2, Math.floor(u)); mano.copy(Rb).multiply(suya[i].clone().slerp(suya[i + 1], u - i)); } else mano.premultiply(new Q().setFromUnitVectors(nudillos[k].clone().applyQuaternion(mano), vec(t, q => v(q[cual].hoja!).normalize()).normalize()));      // la muñeca pone la hoja donde se le pide, con el menor giro posible
        if (capta >= 0) suya[capta] = Rb.clone().invert().multiply(mano);
        if (llenas.some(q => q[cual].palma)) mano.premultiply(new Q().setFromAxisAngle(nudillos[k].clone().applyQuaternion(mano), en(t, q => q[cual].palma ?? 0) * RAD * (k ? 1 : -1)));
        pon(m.C, mano);
        // el arma no atraviesa a quien la lleva: si entra en el tronco o en la cabeza, la mano se aparta lo que haga falta
        const van = aparta[k][Math.min(n - 1, Math.round(t * FPS))]; if (van?.lengthSq() && !ensaya) { llega(m, wp[m.C].clone().add(van), por); pon(m.C, mano); }
        if (arma && mide && capta < 0 && (k || arma.dos)) for (let vez = 0; vez < 5; vez++) {
          const E = k ? enD : enI, dir = E.hoja.clone().applyQuaternion(wq[m.C]), o = E.centro.clone().applyQuaternion(wq[m.C]).add(wp[m.C]), frente = new V(0, 0, 1).applyQuaternion(Rt), saca = new V(); let peor = .002;
          for (const [a, b, radio] of [[wp[I.pelvis].clone().addScaledVector(frente, .02), wp[I.neck_01].clone().addScaledVector(frente, .02), .155], [wp[I.head].clone().add(new V(0, .06, .02).applyQuaternion(Rc)), wp[I.head].clone().add(new V(0, .13, .02).applyQuaternion(Rc)), .135]] as const) {
            const e = b.clone().sub(a), l2 = e.lengthSq(); for (let x = arma.cola; x <= arma.punta; x += .04) { if (Math.abs(x) < .06) continue; const q = o.clone().addScaledVector(dir, x).sub(a), fuera = q.addScaledVector(e, -Math.max(0, Math.min(1, q.dot(e) / l2))), d = fuera.length(), hondo = radio * talla - d; if (hondo > peor) { peor = hondo; saca.copy(fuera).normalize().addScaledVector(frente, 1 - suave(d, .02, .08)).addScaledVector(dir, 0); saca.addScaledVector(dir, -saca.dot(dir)).normalize().multiplyScalar(hondo); } }
          }
          if (peor < .003) break; falta[k][f].add(saca); llega(m, wp[m.C].clone().add(saca), por); pon(m.C, mano);
        }
      });
      if (asta) { const w = Math.min(1, en(t, q => q.mi.ase ?? 1)), h = I.hand_l, m = brazos[0]; if (w > .002 || arma) {
        const meta = new V(), giro = new Q(); resbala(asta, enD, enI, wp[I.hand_r], wq[I.hand_r], wp[h], wq[h], wp[m.A], (m.l1 + m.l2) * .985, meta, giro);
        if (arma) {      // la izquierda no da la vuelta alrededor del asta de un fotograma a otro
          const eje = enD.hoja.clone().applyQuaternion(wq[I.hand_r]); if (antesI && f && f < n) { const lleva = new Q().setFromUnitVectors(enI.hoja.clone().applyQuaternion(antesI), eje).multiply(antesI), g = giro.clone().multiply(lleva.clone().invert()); let an = 2 * Math.atan2(g.x * eje.x + g.y * eje.y + g.z * eje.z, g.w); an -= Math.round(an / (2 * Math.PI)) * 2 * Math.PI; if (Math.abs(an) > .20) { giro.copy(lleva.premultiply(new Q().setFromAxisAngle(eje, Math.sign(an) * .20))); resbala(asta, enD, enI, wp[I.hand_r], wq[I.hand_r], wp[h], giro.clone(), wp[m.A], (m.l1 + m.l2) * .985, meta, giro); } }
          if (f < n) antesI = giro.clone();
        }
        meta.lerpVectors(wp[h].clone(), meta, w); giro.copy(wq[h].clone().slerp(giro, w));
        llega(m, meta, guia(2, t, meta.clone().sub(wp[m.A]).normalize(), vec(t, q => { const e = v(q.mi.codo!); return q.mi.c ? e.applyQuaternion(Rt) : e; }))); wq[h].copy(giro);
      } }
      // piernas: en el suelo manda el pie; en el aire, la cadera
      (['pi', 'pd'] as const).forEach((cual, k) => {
        const l = k ? 'r' : 'l', m = piernas[k], b = I['ball_' + l]; ve(m.A);
        const planta = (q: Required<Clave>) => { const [x, z, g, talon] = q[cual].s!, bola = new V(x * talla, rp[b].y, z * talla); return rp[m.C].clone().sub(rp[b]).applyQuaternion(gira(g, talon, 0)).add(bola); };
        const meta = vec(t, q => { const p = q[cual]; return p.s ? planta(q) : (p.k ? v(p.k).applyQuaternion(Yp) : v(p.m!)).multiplyScalar(talla).add(wp[m.A]); }), aire = en(t, q => q[cual].s ? 0 : 1);
        // en el aire el rumbo del pie es el de la pelvis, para que al pisar no tenga que dar la vuelta
        const rumbos = llenas.map(q => q[cual].s?.[2] ?? q.cad[3]), rumbo = curva(ts, rumbos, t), talon = en(t, q => q[cual].s?.[3] ?? 35);
        const polo = vec(t, q => q[cual].rod ? v(q[cual].rod!).applyQuaternion(Yp) : new V(0, 0, 1).applyQuaternion(new Q().setFromAxisAngle(ARRIBA, ((q[cual].s ? rumbo : c[3]) * .55 + c[3] * .45) * RAD)));
        for (let vez = 0; vez < 3; vez++) {      // si el pie en el aire toca el suelo, la rodilla se dobla un poco más
        const Rr = llega(m, meta, polo), lado = new V(1, 0, 0).applyQuaternion(Rr), Ra = new Q().setFromAxisAngle(lado, en(t, q => q[cual].flex ?? 20) * RAD).multiply(Rr), Rs = gira(rumbo, talon, 0); pon(m.C, Rs.clone().slerp(Ra, aire)); ve(b);
        pon(b, gira(rumbo, 0, 0).slerp(Ra, aire));      // apoyado, los dedos siguen planos aunque suba el talón
        const hondo = Math.max(rp[b].y - wp[b].y, .055 - wp[m.C].y); if (hondo < .002) break; meta.y += hondo; }
      });
      const abre = llenas.some(q => q.garra) ? en(t, q => q.garra ?? 0) : 0; huesos.forEach((h, i) => { if (!hecho.has(i)) { if (padre[i] < 0) return; if (abre && DEDOS.test(h.name) && h.name.endsWith('_l')) wq[i].copy(wq[padre[i]]).multiply(local[i].clone().slerp(abiertos[i], abre)); else wq[i].multiplyQuaternions(wq[padre[i]], local[i]); } (padre[i] < 0 ? wq[i].clone() : wq[padre[i]].clone().invert().multiply(wq[i])).normalize().toArray(giros[i], f * 4); });
      if (escudo) { const z = vec(t, q => v(q.cara).normalize()).normalize(), x = new V().crossVectors(vec(t, q => v(q.alza ?? [0, 1, 0])), z).normalize(); wq[I.spine_03].clone().invert().multiply(new Q().setFromRotationMatrix(new THREE.Matrix4().makeBasis(x, new V().crossVectors(z, x), z))).toArray(escudo, f * 4); }
      wp[I.pelvis].clone().sub(rp[padre[I.pelvis]]).applyQuaternion(rq[padre[I.pelvis]].clone().invert()).toArray(pelvis, f * 3);
    };
    if (arma) { ensaya = true; tiempos.forEach(posa); ensaya = false; }
    if (suelta) { ts.forEach((t, k) => { capta = k; posa(t, n + k); }); capta = -1; }      // lo que escribe fuera de las tablas se pierde: aquí solo interesan las muñecas
    if (arma?.punta) for (let vez = 0; vez < 4; vez++) {      // cada ensayo mide lo que aún entra en el cuerpo y lo añade repartido
      mide = true; falta = [0, 1].map(() => tiempos.map(() => new V())); tiempos.forEach(posa); mide = false;
      falta.forEach((l, k) => l.forEach((_, x) => { const o = new V(); let peso = 0; for (let d = -7; d <= 7; d++) { const y = l[Math.max(0, Math.min(n - 1, x + d))], w = Math.exp(-d * d / 10) * (.004 + y.length()); o.addScaledVector(y, w); peso += w; } o.multiplyScalar(1 / peso); o.multiplyScalar(Math.min(1, x / 5, (n - 1 - x) / 5)); aparta[k][x] = (aparta[k][x] ?? new V()).clone().add(o); }));
    }
    antesI = undefined; tiempos.forEach(posa);
    if (escudo) escudos!.set(nombre, escudo);
    // un cuaternión y su opuesto son el mismo giro: se elige siempre el más cercano al anterior
    for (const g of giros) for (let f = 1; f < n; f++) if (g[f * 4] * g[f * 4 - 4] + g[f * 4 + 1] * g[f * 4 - 3] + g[f * 4 + 2] * g[f * 4 - 2] + g[f * 4 + 3] * g[f * 4 - 1] < 0) for (let k = 0; k < 4; k++) g[f * 4 + k] *= -1;
    return new THREE.AnimationClip(nombre, dura, [new THREE.VectorKeyframeTrack('pelvis.position', tiempos, pelvis), ...huesos.map((h, i) => new THREE.QuaternionKeyframeTrack(h.name + '.quaternion', tiempos, giros[i])).filter((_, i) => padre[i] >= 0)]);
  });
}
