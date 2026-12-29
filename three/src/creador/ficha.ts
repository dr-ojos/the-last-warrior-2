// La ficha: todo lo que define a un personaje. Es lo que se guarda y lo que lee blender/scripts/creador.py.
// Trajes, sitios, colores y márgenes salen de catalogo.json, que comparten esta página, Blender y herramientas/piezas.mjs.
import catalogo from './catalogo.json' with { type: 'json' };
import type { Estilo } from '../combate/estilos.ts';
import indice from '../../../salida/web/piezas/indice.json' with { type: 'json' };
export type Sexo = 'hombre' | 'mujer';
const llaves = <T extends object>(o: T) => Object.keys(o) as (keyof T & string)[];
export const TITULO = catalogo.trajes; export type Traje = keyof typeof TITULO; export const TRAJES = llaves(TITULO);

/** Dónde va cada pieza. El orden importa: la primera regla que coincide manda. */
export type Sitio = keyof typeof catalogo.sitios; export const LISTA_SITIOS = llaves(catalogo.sitios);
export const SITIOS = Object.fromEntries(LISTA_SITIOS.map(s => [s, { titulo: catalogo.sitios[s].titulo, piezas: new RegExp(catalogo.sitios[s].piezas) }])) as Record<Sitio, { titulo: string; piezas: RegExp }>;
export const sitioDe = (pieza: string) => LISTA_SITIOS.find(s => SITIOS[s].piezas.test(pieza));
/** qué trajes tienen algo para cada sitio, según las piezas que hay hechas */
export const HAY = Object.fromEntries(LISTA_SITIOS.map(s => [s, TRAJES.filter(t => llaves((indice as Partial<Record<Traje, Record<string, string>>>)[t] ?? {}).some(p => sitioDe(p) === s))])) as unknown as Record<Sitio, readonly Traje[]>;
/** lo que cuelga o vuela no tapa el cuerpo: al moverse lo descubre */
export const SUELTA = new RegExp(catalogo.sueltas);
/** telas pegadas al cuerpo: van debajo de las placas, y al girar la muñeca o doblar la rodilla las atravesarían */
export const DEBAJO = new RegExp(catalogo.debajo);
/** torsos de tela que ya cubren hombros y cintura */
export const CIERRAN: readonly string[] = catalogo.cierran;
export const ARMAS = catalogo.armas; export type Arma = keyof typeof ARMAS;
/** cómo pelea, y con qué armas se puede */
export const LUCHAS = catalogo.estilos as Record<Estilo, { titulo: string; armas: string[] }>;

/** Mandos del cuerpo. `de` y `a` dejan fuera los extremos que ya no parecen humanos. */
export const CUERPO = catalogo.cuerpo, RETOQUES = catalogo.retoques, ROSTRO = catalogo.rostro, CASCO = catalogo.casco;
export type Retoque = keyof typeof RETOQUES | keyof typeof ROSTRO;
export type Cuerpo = { sexo: Sexo } & Record<keyof typeof CUERPO, number> & Partial<Record<Retoque, number>>;

export const COLORES = catalogo.colores; export type Tinte = keyof typeof COLORES;
/** La piel y la malla siempre tienen color. En lo demás, sin color se queda el de la armadura. */
export const BASE = catalogo.base;
/** a qué color responde cada material de las armaduras */
export const GRUPO = catalogo.grupos as Record<string, Tinte>;

export interface Ficha { version: 1; nombre: string; cuerpo: Cuerpo; colores: Partial<Record<Tinte, string>>; /** colores más finos, que mandan sobre los de arriba: «torso.placa», «torso.metal» o «porcelana» */ tonos?: Record<string, string>; /** tamaño del casco; 1 es el que toca por los hombros */ casco?: number; piezas: Partial<Record<Sitio, Traje>>; arma: Arma; /** cómo pelea; si falta, lo decide el arma */ estilo?: Estilo }
export const nueva = (sexo: Sexo = 'hombre'): Ficha => ({ version: 1, nombre: '', cuerpo: sexo === 'hombre' ? { sexo, altura: .6, musculo: .85, peso: .5, edad: .5 } : { sexo, altura: .6, musculo: .6, peso: .45, edad: .5 }, colores: { ...BASE }, piezas: {}, arma: 'katana' });

export const conjunto = (t: Traje): Ficha['piezas'] => Object.fromEntries(LISTA_SITIOS.filter(s => HAY[s].includes(t)).map(s => [s, t]));
/** nombre de archivo: minúsculas, sin tildes ni espacios */
export const limpia = (x: string) => x.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/[^a-z0-9]+/g, '_').replace(/^_+|_+$/g, '').slice(0, 40);
/** Estos nombres son de cuerpos y trajes que ya existen: un personaje nuevo los pisaría. */
export const RESERVADOS = new Set<string>([...catalogo.reservados, ...TRAJES]);

/** El color de un material en un sitio: gana lo más concreto. La misma regla está en creador.py. */
export function colorDe(f: Pick<Ficha, 'colores' | 'tonos'>, sitio: Sitio, material: string): string | undefined { const g = GRUPO[material], t = f.tonos ?? {}; return t[`${sitio}.${material}`] ?? t[`${sitio}.${g}`] ?? t[material] ?? f.colores[g]; }
const TONO = new RegExp(`^((${LISTA_SITIOS.join('|')})\\.(${[...new Set([...Object.keys(GRUPO), ...Object.values(GRUPO)])].join('|')})|${Object.keys(GRUPO).join('|')})$`);

/** Lee una ficha de fuera: se queda con lo que entiende y devuelve los números a su margen. */
export function lee(x: unknown): Ficha {
  const o = (x ?? {}) as Record<string, any>; if (typeof o !== 'object' || !o.cuerpo) throw new Error('Este archivo no es una ficha de personaje.');
  const f = nueva(o.cuerpo.sexo === 'mujer' ? 'mujer' : 'hombre'), n = (v: unknown, a: number, b: number) => typeof v === 'number' && Number.isFinite(v) ? Math.max(a, Math.min(b, v)) : undefined;
  f.nombre = typeof o.nombre === 'string' ? o.nombre.slice(0, 40) : '';
  for (const k of Object.keys(CUERPO) as (keyof typeof CUERPO)[]) f.cuerpo[k] = n(o.cuerpo[k], CUERPO[k].de, CUERPO[k].a) ?? f.cuerpo[k];
  for (const k of [...Object.keys(RETOQUES), ...Object.keys(ROSTRO)] as Retoque[]) { const v = n(o.cuerpo[k], -1, 1); if (v) f.cuerpo[k] = v; }
  for (const k of Object.keys(COLORES) as Tinte[]) if (/^#[0-9a-f]{6}$/i.test(o.colores?.[k] ?? '')) f.colores[k] = o.colores[k];
  const tonos = Object.entries((o.tonos ?? {}) as Record<string, unknown>).filter((x): x is [string, string] => TONO.test(x[0]) && typeof x[1] === 'string' && /^#[0-9a-f]{6}$/i.test(x[1])); if (tonos.length) f.tonos = Object.fromEntries(tonos);
  for (const s of LISTA_SITIOS) if (HAY[s].includes(o.piezas?.[s])) f.piezas[s] = o.piezas[s];
  const casco = n(o.casco, catalogo.casco.de, catalogo.casco.a); if (casco !== undefined && casco !== 1) f.casco = casco;
  if (Object.hasOwn(ARMAS, o.arma)) f.arma = o.arma;
  if (Object.hasOwn(LUCHAS, o.estilo ?? '')) { f.estilo = o.estilo as Estilo; if (!LUCHAS[f.estilo].armas.includes(f.arma)) f.arma = LUCHAS[f.estilo].armas[0] as Arma; }
  return f;
}
