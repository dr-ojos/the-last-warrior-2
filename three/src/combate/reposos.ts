// Cómo espera cada uno. Antes, el guerrero y todos los rivales compartían la misma postura agachada y casi quieta. Aquí cada cual tiene la
// suya: un ciclo largo de posturas clave (marcial.ts) en que pasa el peso de una pierna a otra y hace algún gesto, y un temperamento, que
// cuerpo.ts convierte en respiración, balanceo y pulso de la hoja. Los pies pisan donde los de la guardia: se entra y se sale sin resbalar.
import type * as THREE from 'three';
import { marciales, type Clave, type Tres } from './marcial.ts';
import { porEstilo } from './estilos.ts';
import type { Tipo } from './reglas.ts';

/** `respira`, respiraciones por segundo, y `hondo`, cuánto abre el pecho; `mece`, metros que pasa el peso de un pie a otro, y `compas`, veces por segundo; `pulso`, grados que baila la hoja; `peso`, cuánto arrastra el cuerpo a los brazos al frenar (1, normal) */
export interface Temple { respira: number; hondo: number; mece: number; compas: number; pulso: number; peso: number }
export const TEMPLES: Record<Tipo, Temple> = {
  guerrero: { respira: .27, hondo: 1, mece: .020, compas: .13, pulso: 1.6, peso: 1 },
  rai: { respira: .24, hondo: 1.15, mece: .016, compas: .11, pulso: 1.2, peso: 1.1 },
  xiake: { respira: .20, hondo: .9, mece: .026, compas: .12, pulso: 2.2, peso: 1.1 },
  errante: { respira: .21, hondo: 1.3, mece: .022, compas: .10, pulso: 1.0, peso: 1.15 },
  ren: { respira: .25, hondo: .85, mece: .030, compas: .19, pulso: 2.0, peso: .95 },
  kira: { respira: .28, hondo: .85, mece: .032, compas: .15, pulso: 2.4, peso: 1.05 },
  capitana: { respira: .23, hondo: 1.05, mece: .018, compas: .12, pulso: 1.3, peso: 1.1 },
  ...porEstilo(d => d.temple),
  recluta: { respira: .48, hondo: 1.05, mece: .030, compas: .31, pulso: 3.4, peso: .9 },
  veterano: { respira: .30, hondo: 1, mece: .022, compas: .17, pulso: 1.8, peso: 1 },
  campeon: { respira: .22, hondo: 1.5, mece: .024, compas: .10, pulso: 1.2, peso: 1.2 },
  kitsune: { respira: .16, hondo: .8, mece: .034, compas: .11, pulso: 2.4, peso: 1.1 },
  kurogane: { respira: .19, hondo: 1.6, mece: .014, compas: .08, pulso: .8, peso: 1.15 },
  verdugo: { respira: .17, hondo: 1.7, mece: .020, compas: .09, pulso: .7, peso: 1.25 }
};

type Cad = [number, number, number, number, number, number];
const PIES = { pi: { s: [.24, .31, 0, 0] as [number, number, number, number], flex: 20 }, pd: { s: [-.28, -.19, -45, 8] as [number, number, number, number], flex: 20 } };
/** cambia lo que se diga de una postura; los números se suman */
const con = (b: Clave, t: number, x: { cad?: Cad; pecho?: Tres; mi?: Clave['mi']; md?: Clave['md']; pi?: Clave['pi']; pd?: Clave['pd'] } = {}): Clave => ({ ...b, t, cad: b.cad!.map((v, i) => v + (x.cad?.[i] ?? 0)) as Cad, pecho: b.pecho!.map((v, i) => v + (x.pecho?.[i] ?? 0)) as Tres, mi: { ...b.mi, ...x.mi }, md: { ...b.md, ...x.md }, pi: x.pi ?? b.pi, pd: x.pd ?? b.pd });

// El Último Guerrero: erguido, la punta a la altura de los ojos del rival y la izquierda en la boca de la vaina.
const RONIN: Clave = { t: 0, cad: [0, .865, -.02, -22, 4, 0], pecho: [-32, 7, 0], md: { c: [-.13, -.27, .33], codo: [-.8, -1, -.2], giro: 20, hoja: [.10, .46, .88] }, mi: { c: [.22, -.43, .10], codo: [1, -.2, -.7], giro: 20 }, ...PIES };
// Recluta: encogido, la hoja por delante para guardar distancia y sin parar quieto.
const RECLUTA: Clave = { t: 0, cad: [0, .815, -.03, -24, 9, 0], pecho: [-30, 17, 0], md: { c: [-.17, -.18, .34], codo: [-1, -.8, -.2], giro: 20, hoja: [.16, .58, .80] }, mi: { c: [.21, -.16, .36], codo: [.9, -1, -.1], giro: 40 }, ...PIES };
// Veterano: la hoja en alto junto al hombro derecho, lista para bajar.
const VETERANO: Clave = { t: 0, cad: [0, .85, -.03, -28, 5, 0], pecho: [-42, 8, 0], md: { c: [-.23, -.07, .24], codo: [-1, -.5, -.3], giro: 0, hoja: [-.16, .95, -.26] }, mi: { c: [.17, -.17, .37], codo: [.8, -1, -.1], giro: 50 }, ...PIES };
// Campeón: la espada al hombro, el pecho abierto y el puño en la cadera. No tiene prisa.
const CAMPEON: Clave = { t: 0, cad: [0, .885, -.03, -18, 0, 0], pecho: [-24, -1, 0], md: { c: [-.27, -.13, .22], codo: [-1, -.8, .1], giro: 0, hoja: [-.24, .62, -.75] }, mi: { c: [.30, -.42, .06], codo: [1, -.1, -.5], giro: 40 }, ...PIES };
// Kitsune: de perfil, la hoja escondida detrás y la izquierda tendida, como quien invita a bailar.
const KITSUNE: Clave = { t: 0, cad: [0, .84, -.05, -34, 3, 0], pecho: [-56, 5, 0], md: { c: [-.36, -.32, -.02], codo: [-.9, -.3, -.8], giro: 10, hoja: [-.52, -.30, -.80] }, mi: { c: [.26, -.14, .40], codo: [.8, -1, -.1], giro: 60, palma: 20 }, ...PIES };
// Kurogane: una estatua que respira. La hoja cruzada y baja, el puño izquierdo cerrado a un lado.
const KUROGANE: Clave = { t: 0, cad: [0, .88, -.03, -16, 2, 0], pecho: [-20, 5, 0], md: { c: [-.20, -.41, .24], codo: [-1, -.4, -.4], giro: 20, hoja: [.34, -.66, .67] }, mi: { c: [.31, -.40, .14], codo: [1, -.2, -.5], giro: 30 }, ...PIES };

const CICLOS: Partial<Record<Tipo, Clave[]>> = {
  guerrero: [RONIN,
    con(RONIN, 1.7, { cad: [-.030, -.006, -.030, -4, -1, -1], pecho: [-6, -2, 1], md: { c: [-.15, -.30, .30], hoja: [.06, .36, .93] } }),
    con(RONIN, 3.1, { cad: [.012, -.014, .026, 4, 2, 1], pecho: [5, 3, -1], md: { c: [-.11, -.25, .35], hoja: [.14, .50, .85] } }),
    con(RONIN, 4.2, { cad: [.020, -.016, .022, 3, 2, 1], pecho: [1, 4, 0], md: { c: [-.17, -.33, .28], hoja: [-.12, .10, .99] } }),       // deja caer la punta y la vuelve a subir
    con(RONIN, 5.2, { cad: [.004, -.004, .0, 0, 0, 0], pecho: [-4, 0, 0], md: { c: [-.13, -.25, .33], hoja: [.02, .56, .83] }, mi: { c: [.21, -.40, .14] } }),
    con(RONIN, 6.8)],
  recluta: [RECLUTA,
    con(RECLUTA, .8, { cad: [-.034, .010, -.020, -4, -1, -2], pecho: [-5, -1, 2], md: { c: [-.19, -.20, .31], hoja: [.06, .66, .75] } }),
    con(RECLUTA, 1.5, { cad: [.030, -.022, .030, 5, 3, 2], pecho: [7, 4, -2], md: { c: [-.14, -.15, .38], hoja: [.22, .48, .85] }, mi: { c: [.23, -.20, .32] } }),
    con(RECLUTA, 2.3, { cad: [-.020, .006, -.030, -5, -2, -1], pecho: [-8, -4, 1], md: { c: [-.20, -.19, .30], hoja: [.12, .70, .70] }, mi: { c: [.18, -.10, .38] } }),
    con(RECLUTA, 3.1, { cad: [.024, -.018, .016, 3, 2, 1], pecho: [3, 3, 0], md: { c: [-.16, -.21, .35], hoja: [.10, .50, .86] } }),
    con(RECLUTA, 4.0)],
  veterano: [VETERANO,
    con(VETERANO, 1.3, { cad: [-.034, -.004, -.020, -4, -1, -1], pecho: [-5, -1, 1], md: { c: [-.25, -.10, .22], hoja: [-.24, .92, -.32] } }),
    con(VETERANO, 2.5, { cad: [.026, -.020, .030, 6, 2, 1], pecho: [8, 4, -1], md: { c: [-.20, -.05, .27], hoja: [-.06, .98, -.14] }, mi: { c: [.19, -.13, .40] } }),
    con(VETERANO, 3.4, { cad: [.018, -.010, .014, 2, 1, 0], pecho: [0, 2, 0], md: { c: [-.24, -.12, .24], hoja: [-.34, .86, -.38] }, mi: { c: [.15, -.22, .33] } }),
    con(VETERANO, 5.2)],
  campeon: [CAMPEON,
    con(CAMPEON, 1.8, { cad: [-.040, -.008, -.010, -5, -1, -2], pecho: [-7, -2, 3], md: { c: [-.28, -.15, .20], hoja: [-.30, .56, -.77] } }),
    con(CAMPEON, 2.7, { cad: [-.034, -.010, -.006, -4, 0, -2], pecho: [-4, 0, 2], md: { c: [-.27, -.07, .25], hoja: [-.18, .80, -.57] } }),      // levanta la espada y la deja caer otra vez en el hombro
    con(CAMPEON, 3.1, { cad: [-.030, -.016, -.004, -4, 1, -2], pecho: [-6, 2, 1], md: { c: [-.27, -.15, .21], hoja: [-.26, .58, -.77] } }),
    con(CAMPEON, 4.9, { cad: [.036, -.010, .016, 5, 1, 2], pecho: [8, 2, -3], mi: { c: [.31, -.40, .10] } }),
    con(CAMPEON, 7.0)],
  kitsune: [KITSUNE,
    con(KITSUNE, 2.0, { cad: [-.030, -.020, -.040, -6, 0, -2], pecho: [-8, -2, 3], md: { c: [-.37, -.30, -.06], hoja: [-.42, -.22, -.88] }, mi: { c: [.22, -.08, .43], palma: 40 } }),
    con(KITSUNE, 3.7, { cad: [.026, -.030, .036, 6, 2, 2], pecho: [10, 4, -3], md: { c: [-.36, -.35, .02], hoja: [-.64, -.36, -.68] }, mi: { c: [.30, -.22, .34], palma: 6 } }),
    con(KITSUNE, 5.2, { cad: [.010, -.008, .010, 0, 0, 0], pecho: [-4, 0, -4], mi: { c: [.20, -.12, .42], palma: 34 } }),
    con(KITSUNE, 7.4)],
  kurogane: [KUROGANE,
    con(KUROGANE, 2.4, { cad: [-.026, -.006, -.010, -3, 0, -1], pecho: [-5, -1, 2], md: { c: [-.22, -.42, .21], hoja: [.24, -.72, .65] } }),
    con(KUROGANE, 3.4, { cad: [-.020, -.004, -.006, -2, -1, -1], pecho: [-2, -4, 0], md: { c: [-.23, -.36, .24], hoja: [.10, -.60, .79] }, mi: { c: [.33, -.35, .16] } }),      // hincha el pecho y vuelve a asentarse
    con(KUROGANE, 4.4, { cad: [.004, -.018, .008, 0, 2, 0], pecho: [2, 4, 0], md: { c: [-.20, -.43, .24], hoja: [.36, -.70, .62] } }),
    con(KUROGANE, 6.0, { cad: [.024, -.010, .012, 3, 1, 1], pecho: [5, 2, -2] }),
    con(KUROGANE, 8.2)]
};
/** nombre de la animación con que espera cada tipo; Rai y Xiake traen la suya con el nombre común */
export const espera = (tipo?: Tipo) => tipo && (CICLOS[tipo] || tipo === 'verdugo' /* el suyo, en verdugo-golpes.ts */) ? 'Reposo_' + tipo : 'Sword_Idle';
/** Las esperas del guerrero y de los rivales, sobre el esqueleto de `cuerpo`. */
export const reposos = (cuerpo: THREE.Object3D, clips: THREE.AnimationClip[]) => marciales(cuerpo, clips, Object.fromEntries(Object.entries(CICLOS).map(([t, c]) => ['Reposo_' + t, c!])), undefined, true);
