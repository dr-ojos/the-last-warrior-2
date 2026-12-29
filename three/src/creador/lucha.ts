// Cómo pelea un personaje creado: las animaciones de su estilo sobre el cuerpo del maniquí. Los golpes y sus reglas están en combate/estilos.ts.
import * as THREE from 'three';
import { SkeletonUtils } from 'three/examples/jsm/Addons.js';
import { DATOS, ESTILOS, type Estilo } from '../combate/estilos.ts';
import { CARRERAS, lleva } from '../combate/estilos/carrera.ts';
import { deEstilo } from '../combate/estilos/posturas.ts';
import type { Molde } from './cuerpo.ts';
import type { Ficha } from './ficha.ts';

/** El que dice la ficha o, si no lo dice, el que va con su arma. */
export const estiloDe = (f: Pick<Ficha, 'estilo' | 'arma'>): Estilo => f.estilo ?? ESTILOS.find(e => DATOS[e].armas.includes(f.arma)) ?? 'espada';

const hechas = new WeakMap<Molde, Map<Estilo, Map<string, THREE.AnimationClip>>>();
/** Las animaciones del maniquí con las del estilo encima. Se calculan la primera vez que se pide cada uno. */
export function deLucha(molde: Molde, comunes: Map<string, THREE.AnimationClip>, estilo: Estilo) {
  let de = hechas.get(molde); if (!de) hechas.set(molde, de = new Map()); let clips = de.get(estilo); if (clips) return clips;
  clips = new Map(comunes); for (const c of deEstilo(estilo, SkeletonUtils.clone(molde.escena), molde.clips).clips) if (!(CARRERAS as readonly string[]).includes(c.name)) clips.set(c.name, c);
  for (const n of CARRERAS) clips.set(n, lleva(comunes.get(n)!, clips.get('Porte') ?? clips.get('Porte_r')));
  de.set(estilo, clips); return clips;
}
const TITULOS: Record<string, string> = { rafaga: 'Ráfaga', helice: 'Hélice', ciclon: 'Ciclón', pisoton: 'Pisotón', talon: 'Talón', proyeccion: 'Proyección', higado: 'Gancho al hígado', montana: 'Montaña', puno: 'Puño', reves: 'Revés', caida: 'Salto con caída', doblepomo: 'Doble pomo', unodos: 'Uno-dos', patada: 'Patada de frente', lateral: 'Patada de lado', circular: 'Patada circular', giratoria: 'Patada giratoria', tornado: 'Patada tornado', voladora: 'Patada voladora', testa: 'Cabeza del hacha', hiende: 'Hendidura', luna: 'Media luna' };
/** Los golpes de un estilo, para verlos uno a uno: animación y nombre. Sin las partes sueltas del remate ni del especial. */
export const golpesDe = (e: Estilo): [string, string][] => Object.entries(DATOS[e].ataques).filter(([n]) => !/_(remate\d|alza|pasa\d|fin)$/.test(n)).map(([n, a]) => { const k = n.slice(n.indexOf('_') + 1); return [a.clip, TITULOS[k] ?? k[0].toUpperCase() + k.slice(1)]; });
