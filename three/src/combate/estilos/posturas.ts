// Las animaciones de los seis estilos, que se crean al cargar sobre el cuerpo que sea.
import * as THREE from 'three';
import { marciales, type Asidero, type Asta } from '../marcial.ts';
import { DATOS, PREFIJO, type Estilo } from '../estilos.ts';
import type { Clave } from './comun.ts';
import { DOBLES } from './dobles.ts';
import { ESPADA } from './espada.ts';
import { HACHA } from './hacha.ts';
import { LANZA } from './lanza.ts';
import { MANDOBLE } from './mandoble.ts';
import { MARCIAL } from './marcial.ts';

export const POSTURAS: Record<Estilo, Record<string, Clave[]>> = { espada: ESPADA, lanza: LANZA, hacha: HACHA, dobles: DOBLES, mandoble: MANDOBLE, marcial: MARCIAL };
export type AstaMontada = Asta & { d: Asidero; i: Asidero };
/** Las animaciones del estilo y las comunes que siguen haciendo falta. `asta`, cómo resbala la izquierda por un arma larga. */
export function deEstilo(estilo: Estilo, cuerpo: THREE.Object3D, clips: THREE.AnimationClip[]): { clips: THREE.AnimationClip[]; asta?: AstaMontada } {
  const { asta, cola = -.10, filo, manos: manosDe } = DATOS[estilo], manos: { d?: Asidero; i?: Asidero } = {}, propias = marciales(cuerpo, clips, POSTURAS[estilo], undefined, true, asta, manos, manosDe === 'ninguna' ? { cola: 0, punta: 0 } : { cola, punta: filo[1], dos: manosDe === 'pareja' }), suya = new RegExp(`^(${Object.values(PREFIJO).map(p => p[0].toUpperCase() + p.slice(1)).join('|')})_`);
  return { clips: [...propias, ...clips.filter(c => !POSTURAS[estilo][c.name] && !suya.test(c.name) && !/^Porte/.test(c.name))], ...asta && { asta: { ...asta, d: manos.d!, i: manos.i! } } };
}
