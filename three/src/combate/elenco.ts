// Con quién se juega, según la dirección de la página:
//   ?heroe=kira                    uno de los de siempre
//   ?heroe=<personaje>             uno del creador, con el estilo de su ficha
//   ?heroe=<personaje>&estilo=lanza   el mismo cuerpo peleando de otra manera, para probar; sin personaje, la Capitana
// La Capitana, sin decir estilo, pelea con sus propios golpes.
import CREADOS from 'virtual:creados';
import { DATOS, ESTILOS, esEstilo, type Estilo } from './estilos.ts';
import { esHeroe, type Heroe } from './reglas.ts';

export interface Creado { url: string; ficha: { nombre: string; arma: string; estilo?: string; luz: string | null; materiales: Record<string, { traje: string; material: string; color?: string; repintado?: boolean }> } }
/** los personajes que tienen copia ligera en salida/web */
export const creados: Record<string, Creado> = CREADOS;
/** Un personaje del creador peleando con un estilo. */
export interface Vestido { nombre: string; estilo: Estilo; arma: string; creado: Creado }
/** El estilo de un personaje: el de su ficha o, si no lo dice, el que usa el arma que lleva. */
export const estiloDe = (c: Creado): Estilo => esEstilo(c.ficha.estilo) ? c.ficha.estilo : ESTILOS.find(e => DATOS[e].armas.includes(c.ficha.arma)) ?? 'espada';
export function elenco(q: URLSearchParams): { heroe: Heroe; vestido?: Vestido } {
  const dice = q.get('heroe') ?? '', pide = q.get('estilo'), quien = dice === 'ronin' ? 'errante' : dice;
  if (esHeroe(quien) && !esEstilo(quien) && !esEstilo(pide)) return { heroe: quien };
  const nombre = Object.hasOwn(creados, dice) ? dice : 'capitana', creado = creados[nombre]; if (!creado || !Object.hasOwn(creados, dice) && !esEstilo(pide) && !esEstilo(dice)) return { heroe: 'guerrero' };
  const estilo = esEstilo(pide) ? pide : esEstilo(dice) ? dice : estiloDe(creado); return { heroe: estilo, vestido: { nombre, estilo, arma: DATOS[estilo].armas.includes(creado.ficha.arma) ? creado.ficha.arma : DATOS[estilo].arma, creado } };
}
