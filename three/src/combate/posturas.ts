// Lo que comparten las posturas de Ronin, Ren y Kira: empuñar a dos manos, girar la hoja con el pecho, pasar un golpe a la otra mano
// y tomar las piernas de una patada que ya existe. Los ejes son los de marcial.ts.
import { Quaternion, type AnimationClip } from 'three';
import { CLAVES, type Clave, type Tres } from './marcial.ts';

const RAD = Math.PI / 180;
/** Una dirección dicha en los ejes del pecho, pasada a los del personaje cuando el pecho ha girado `giro` grados. */
export const gira = ([x, y, z]: Tres, giro: number): Tres => { const s = Math.sin(giro * RAD), c = Math.cos(giro * RAD); return [x * c + z * s, y, z * c - x * s]; };
/** La katana a dos manos: la muñeca derecha en `m`, la hoja hacia `hoja`, y la izquierda detrás, en el extremo del puño. Quedan cerca; el agarre exacto lo pone cuerpo.ts. */
export function dos(m: Tres, hoja: Tres, codoD: Tres = [-1, -.7, -.2], codoI: Tres = [1, -.7, -.2]): Pick<Clave, 'mi' | 'md'> {
  const l = Math.hypot(...hoja), u = hoja.map(x => x / l); return { md: { m, codo: codoD, giro: 0, hoja }, mi: { m: [m[0] - u[0] * .11 + .05, m[1] - u[1] * .11, m[2] - u[2] * .11], codo: codoI, giro: 0, palma: 0 } };
}
/** Lo mismo durante un giro entero: todo se dice respecto al pecho, que ha girado `giro` grados. */
export function dosGirando(c: Tres, hoja: Tres, giro: number): Pick<Clave, 'mi' | 'md'> {
  const { mi, md } = dos(c, hoja); return { md: { c, codo: md!.codo, giro: 0, hoja: gira(hoja, giro) }, mi: { c: mi!.m, codo: mi!.codo, giro: 0, palma: 0 } };
}
/** Las piernas y el tronco de una de las patadas de marcial.ts, con otros brazos. */
export const piernasDe = (nombre: string, brazos: (k: number, c: Clave) => Partial<Clave>): Clave[] => CLAVES[nombre].map((c, k) => { const { mi: _i, md: _d, ...resto } = c; return { ...resto, ...brazos(k, c) }; });
const vuelve = (t?: Tres): Tres | undefined => t && [-t[0], t[1], t[2]];
const mano = (x: Clave['mi']): Clave['mi'] => x && { ...x, ...(x.c && { c: vuelve(x.c) }), ...(x.m && { m: vuelve(x.m) }), ...(x.codo && { codo: vuelve(x.codo) }), ...(x.hoja && { hoja: vuelve(x.hoja) }) };
/** El mismo gesto con el otro lado del tronco. Los pies se quedan como estaban. */
export const espejo = (c: Clave): Clave => ({ ...c, ...(c.cad && { cad: [-c.cad[0], c.cad[1], c.cad[2], -c.cad[3], c.cad[4], -c.cad[5]] as Clave['cad'] }), ...(c.pecho && { pecho: [-c.pecho[0], c.pecho[1], -c.pecho[2]] as Tres }), ...(c.md && { mi: mano(c.md) }), ...(c.mi && { md: mano(c.mi) }) });
/** Dónde va una mano y hacia dónde sale su hoja, en los ejes del pecho. Sin hoja, la mano va vacía. */
export type Mano = [Tres, Tres?, Tres?];
const RESTO = { pi: { s: [.24, .31, 0, 0], flex: 20 } as Clave['pi'], pd: { s: [-.28, -.19, -45, 8], flex: 20 } as Clave['pd'] };
/** Una postura dicha desde el pecho: al girar el tronco, manos y hojas van con él. `d`, la derecha; `i`, la izquierda. */
export function desdePecho(t: number, cad: NonNullable<Clave['cad']>, pecho: Tres, d?: Mano, i?: Mano, mas: Partial<Clave> = {}): Clave {
  const lado = ([c, hoja, codo]: Mano, s: number): Clave['mi'] => ({ c, codo: codo ?? [s, -.7, -.2], giro: hoja ? 0 : 40, ...(hoja && { hoja: gira(hoja, pecho[0]) }) });
  return { t, cad, pecho, ...(d && { md: lado(d, -1) }), ...(i && { mi: lado(i, 1) }), ...mas };
}
export const PIES = RESTO;
/** En una vuelta entera la cabeza suelta al rival y lo vuelve a buscar de golpe. Aquí se reparte ese latigazo entre los fotogramas vecinos. */
export function sosiega(clips: AnimationClip[], huesos = /^(head|neck_01)\.quaternion$/, radio = 4) {
  const q = new Quaternion(), s = new Quaternion();
  for (const c of clips) for (const t of c.tracks) if (huesos.test(t.name)) {
    const de = t.values.slice(), n = de.length / 4; for (let f = 1; f < n - 1; f++) { s.fromArray(de, f * 4); let peso = 1; const r = Math.min(radio, f, n - 1 - f); for (let k = 1; k <= r; k++) for (const j of [f - k, f + k]) { const w = Math.exp(-k * k / (radio * radio * .4)); s.slerp(q.fromArray(de, j * 4), w / (peso += w)); } s.toArray(t.values, f * 4); }
  }
  return clips;
}
