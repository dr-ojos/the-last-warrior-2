// Lo que comparten las posturas de los seis estilos: maneras de coger el arma, piernas ya resueltas y la guardia de partida.
// Las muñecas (`c`) se dicen en los ejes del pecho, desde el punto medio de los hombros; la hoja, en los del personaje salvo que se diga otra cosa.
import { CLAVES, type Clave, type Tres } from '../marcial.ts';
import { GOLPES_ERRANTE } from '../errante-golpes.ts';
import { gira } from '../posturas.ts';

export type { Clave, Tres };
/** Unos brazos, a falta de saber cuánto ha girado el pecho. */
export type Brazos = (giro: number) => Partial<Clave>;
const uno = (h: Tres): Tres => { const l = Math.hypot(...h); return [h[0] / l, h[1] / l, h[2] / l]; };
const CD: Tres = [-1, -.7, -.2], CI: Tres = [1, -.7, -.2];

/** Un arma larga con las dos manos: muñeca derecha, hacia dónde sale la hoja y a qué distancia coge la izquierda (positivo, hacia la punta). El sitio exacto lo pone `resbala`. */
export const asta = (c: Tres, hoja: Tres, separa: number, codoD: Tres = CD, codoI: Tres = CI): Brazos => g => { const u = gira(uno(hoja), -g); return { md: { c, codo: codoD, giro: 0, hoja }, mi: { c: [c[0] + u[0] * separa, c[1] + u[1] * separa, c[2] + u[2] * separa], codo: codoI, giro: 0, hoja, ase: 1 } }; };
/** Lo mismo en un giro entero: la hoja va dicha desde el pecho. */
export const astaG = (c: Tres, hoja: Tres, separa: number, codoD?: Tres, codoI?: Tres): Brazos => g => asta(c, gira(hoja, g), separa, codoD, codoI)(g);
/** El arma larga solo en la derecha. La izquierda, libre, donde se diga; `hojaI` es hacia dónde quedan sus nudillos. Todo desde el pecho. */
export const suelta = (c: Tres, hoja: Tres, ci: Tres, hojaI: Tres = [.1, .9, .4], codoD: Tres = CD, codoI: Tres = CI): Brazos => g => ({ md: { c, codo: codoD, giro: 0, hoja: gira(hoja, g) }, mi: { c: ci, codo: codoI, giro: 0, hoja: gira(hojaI, g), ase: 0 } });
/** Un arma en la derecha y la izquierda vacía, o una en cada una. Desde el pecho: al girar el tronco van con él. */
export const una = (c: Tres, hoja: Tres, ci: Tres, codoD: Tres = CD, codoI: Tres = CI, giroI = 40): Brazos => g => ({ md: { c, codo: codoD, giro: 0, hoja: gira(hoja, g) }, mi: { c: ci, codo: codoI, giro: giroI } });
export const pareja = (d: [Tres, Tres, Tres?], i: [Tres, Tres, Tres?]): Brazos => g => ({ md: { c: d[0], codo: d[2] ?? CD, giro: 0, hoja: gira(d[1], g) }, mi: { c: i[0], codo: i[2] ?? CI, giro: 0, hoja: gira(i[1], g) } });
/** Las manos vacías: sitio, giro del puño, codo y cuánto se abre la palma. */
type Puno = [Tres, number, Tres?, number?];
export const punos = (d: Puno, i: Puno): Brazos => () => ({ md: { c: d[0], giro: d[1], codo: d[2] ?? [-.6, -1, -.2], palma: d[3] ?? 0 }, mi: { c: i[0], giro: i[1], codo: i[2] ?? [.6, -1, -.2], palma: i[3] ?? 0 } });

/** Una postura. */
export const K = (t: number, cad: NonNullable<Clave['cad']>, pecho: Tres, brazos?: Brazos, mas: Partial<Clave> = {}): Clave => ({ t, cad, pecho, ...brazos?.(pecho[0]), ...mas });
/** La guardia de un estilo, con los pies de siempre: el izquierdo delante. `vuelta`, los grados que lleva dados. */
export const guardia = (cad: NonNullable<Clave['cad']>, pecho: Tres, brazos: Brazos) => (t: number, vuelta = 0): Clave => ({ t, cad: [cad[0], cad[1], cad[2], cad[3] + vuelta, cad[4], cad[5]], pecho: [pecho[0] + vuelta, pecho[1], pecho[2]], ...brazos(pecho[0]), pi: { s: [.24, .31, vuelta, 0], flex: 20 }, pd: { s: [-.28, -.19, -45 + vuelta, 8], flex: 20 } });
type Guardia = ReturnType<typeof guardia>;

// ------------------------------------------------------------------ pies
/** el izquierdo sale */ export const SALE = { pi: { k: [.08, -.58, .35], rod: [0, .5, 1], flex: 0 } } satisfies Partial<Clave>;
/** paso largo: el izquierdo pisa lejos y el talón derecho empuja */ export const FONDO = { pi: { s: [.22, .55, 4, 0], flex: 10 }, pd: { s: [-.28, -.17, -14, 44], flex: 20 } } satisfies Partial<Clave>;
/** sin dar paso, el talón de atrás gira y empuja */ export const EMPUJA = { pd: { s: [-.27, -.17, -18, 38], flex: 20 } } satisfies Partial<Clave>;
/** el izquierdo vuelve a su sitio */ export const RECOGE = { pi: { k: [.08, -.66, .15], flex: 15 }, pd: { s: [-.28, -.19, -36, 16], flex: 20 } } satisfies Partial<Clave>;
/** paso cruzado: el derecho pasa delante */ export const PASA = { pd: { k: [-.06, -.60, .26], rod: [-.1, .5, 1], flex: 5 }, pi: { s: [.24, .29, 14, 22], flex: 20 } } satisfies Partial<Clave>;
export const PASADO = { pd: { s: [-.20, .60, -4, 0], flex: 8 }, pi: { s: [.24, .26, 24, 44], flex: 20 } } satisfies Partial<Clave>;
export const DESPASA = { pd: { k: [-.12, -.66, .02], rod: [-.1, .3, 1], flex: 20 }, pi: { s: [.24, .31, 6, 6], flex: 20 } } satisfies Partial<Clave>;

// ------------------------------------------------------------------ cuerpos ya resueltos: piernas y tronco; los brazos los pone cada estilo
const cuerpoDe = (c: Clave[]) => c.map(({ mi: _i, md: _d, ...r }) => r as Clave);
const E = (n: string) => cuerpoDe(GOLPES_ERRANTE['Err_' + n]);
/** Los instantes de las posturas están al lado: dicen en qué momento va cada uno de los brazos que se le dan, sin contar la guardia primera y la última. */
export const CUERPOS = {
  /** hacha de arriba abajo, sin salto: .22 .35 .42 .49 .68 .86 */ monte: E('Monte'),
  /** una vuelta entera por la espalda: .13 .27 .34 .41 .50 .62 .80 */ molino: E('Molino'),
  /** salto y caída sin girar: .17 .28 .44 .59 .69 .75 .94 1.18 */ derrumbe: E('Derrumbe'),
  /** rodilla en tierra, a ras de suelo: .15 .23 .31 .38 .52 .68 */ raiz: E('Raiz'),
  /** hombro izquierdo: .13 .19 .25 .36 .56 */ hombro: E('Hombro'),
  /** empujón con las dos piernas: .19 .29 .36 .54 .76 */ rechazo: E('Rechazo'),
  /** hombro corriendo, desde el primer instante: 0 .12 .23 .30 .37 .56 .80 */ embate: E('Embate'),
  /** tajo corriendo, desde el primer instante: 0 .12 .22 .29 .36 .58 .82 */ iai: E('Iai'),
  /** talón que cae: .13 .24 .31 .345 .38 .44 .56 .74 */ talon: E('Hacha'),
  /** salto con caída: .14 .26 .46 .72 .83 .90 1.12 1.38 */ caida: E('Caida'),
  /** remate del especial, desde el primer instante: 0 .22 .52 .63 .72 1.15 1.45 */ sentencia: E('Sentencia'),
  /** patada de frente: .15 .26 .34 .46 */ frontal: cuerpoDe(CLAVES.Marcial_Frontal), /** circular: .12 .23 .33 .42 .56 */ circular: cuerpoDe(CLAVES.Marcial_Circular), /** de talón, girando: .13 .26 .36 .44 .54 .70 */ giratoria: cuerpoDe(CLAVES.Marcial_Giratoria),
  /** .14 .27 .40 .51 .60 .69 .82 .96 */ tornado: cuerpoDe(CLAVES.Marcial_Tornado), /** desde el primer instante: 0 .13 .26 .35 .52 .66 .78 */ voladora: cuerpoDe(CLAVES.Marcial_Voladora), /** .15 .27 .39 .51 .65 */ barrido: cuerpoDe(CLAVES.Marcial_Barrido),
  /** patada de lado con la pierna de atrás: .12 .23 .33 .41 .54 .72 */
  lateral: [{ t: 0 },
    { t: .12, cad: [.08, .84, .09, -12, 7, 0], pecho: [-24, 10, 0], pd: { s: [-.28, -.19, -30, 42], flex: 30 }, pi: { s: [.24, .31, 20, 0], flex: 20 } },
    { t: .23, cad: [.17, .90, .15, 58, 2, -14], pecho: [40, 6, -12], pd: { m: [-.05, -.08, .36], rod: [-.3, .5, 1], flex: -5 }, pi: { s: [.24, .29, 78, 12], flex: 20 } },
    { t: .33, cad: [.18, .90, .11, 88, 0, -38], pecho: [64, 2, -44], pd: { m: [.0, .10, .905], rod: [0, .3, 1], flex: -14 }, pi: { s: [.24, .27, 114, 14], flex: 20 } },
    { t: .41, cad: [.18, .90, .115, 90, 0, -38], pecho: [66, 2, -44], pd: { m: [.0, .10, .91], rod: [0, .3, 1], flex: -14 } },
    { t: .54, cad: [.15, .885, .12, 62, 3, -12], pecho: [40, 8, -12], pd: { k: [-.10, -.42, .22], rod: [-.1, .4, 1], flex: 15 }, pi: { s: [.24, .29, 78, 10], flex: 20 } },
    { t: .72, cad: [.06, .85, .05, 8, 5, 0], pecho: [-2, 9, 0], pd: { k: [-.12, -.68, .0], rod: [-.1, .3, 1], flex: 20 }, pi: { s: [.24, .31, 24, 4], flex: 20 } }, { t: .92 }] as Clave[]
};
/** Viste un cuerpo ya resuelto: guardia al empezar y al acabar, y unos brazos por postura (sin decirlos, siguen los de la anterior). `ritmo` mueve los instantes. */
export function viste(base: Clave[], G: Guardia, brazos: (Brazos | undefined)[], ritmo: (t: number) => number = t => t, /** no parte de la guardia */ enMarcha = false): Clave[] {
  const fin = base.at(-1)!, vuelta = Math.round((fin.cad?.[3] ?? 0) / 360) * 360;
  return base.map((b, i) => i === 0 && !enMarcha ? G(0) : i === base.length - 1 ? G(ritmo(b.t), vuelta) : { ...b, t: ritmo(b.t), ...brazos[enMarcha ? i : i - 1]?.(b.pecho![0]) });
}
/** Mueve los instantes: el que era `a` pasa a ser `b`, y lo de en medio se reparte. */
export const ritmo = (...pares: [number, number][]) => (t: number) => { let [a0, b0] = [0, 0]; for (const [a, b] of pares) { if (t <= a) return b0 + (t - a0) / (a - a0) * (b - b0); [a0, b0] = [a, b]; } return b0 + (t - a0); };
/** Una patada con los brazos que se digan: los mismos todo el rato, o una lista por posturas (la última se queda). */
export const patada = (nombre: keyof typeof CUERPOS, G: Guardia, brazos: Brazos | Brazos[], enMarcha = false) => viste(CUERPOS[nombre], G, CUERPOS[nombre].map((_, k) => Array.isArray(brazos) ? brazos[Math.min(k, brazos.length - 1)] : brazos), undefined, enMarcha);
/** Las mismas piernas con el tronco más de lado: giro de la cadera y del pecho en cada postura. */
export const tuerce = (base: Clave[], giros: [number, number][]) => base.map((b, i) => giros[i] ? { ...b, cad: [b.cad![0], b.cad![1], b.cad![2], giros[i][0], b.cad![4], 0] as Clave['cad'], pecho: [giros[i][1], b.pecho![1], 0] as Tres } : b);
/** Con qué brazos se lleva el arma al correr. Un ciclo de zancada: a `x` = 0 y `x` = 1, las dos posturas extremas. */
export const porte = (de: Brazos, a: Brazos): Clave[] => { const c = (t: number, b: Brazos): Clave => ({ t, cad: [0, .9, 0, 0, 6, 0], pecho: [0, 10, 0], ...b(0), pi: { s: [.14, .1, 0, 0] }, pd: { s: [-.14, -.1, 0, 0] } }); return [c(0, de), c(.5, a), c(1, de)]; };
