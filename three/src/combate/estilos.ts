// Estilos de combate: maneras completas de pelear que se le pueden dar a cualquier personaje creado, desde su ficha (`"estilo": "lanza"`).
// Aquí van las reglas de cada uno, sin Three.js: golpes, encadenados, compás, vida y paso. Las posturas están en estilos/<estilo>.ts.
//
// El peso del arma manda en el compás (`CLASE`): cuánto tarda en cargar, lo seco que corta y lo que cuesta recogerla. Las ideas, en docs/estilos-de-combate.md.
import type { Arma, Ataque, Boton, Golpe, Heroe } from './reglas.ts';
import type { Temple } from './reposos.ts';

export const ESTILOS = ['espada', 'lanza', 'hacha', 'dobles', 'mandoble', 'marcial'] as const;
export type Estilo = typeof ESTILOS[number];
export const esEstilo = (x: unknown): x is Estilo => (ESTILOS as readonly unknown[]).includes(x);

/** Velocidad de la animación en cada parte del golpe: al cargar, justo antes de soltar, al cortar, al asentarse y al volver a la guardia. */
const CLASE = { ligera: [.98, .92, 1.75, .90, 1.12], media: [.88, .80, 1.75, .80, 1.02], pesada: [.78, .70, 1.80, .66, .92] } as const;
type Clase = keyof typeof CLASE;
/** El compás de un golpe a partir de su animación: `c`, brazo cargado; `cortes`, de cuándo a cuándo corta cada vez; `p`, asentado; `fin`. */
function compas(clase: Clase, c: number, cortes: [number, number][], p: number, fin: number, ini = 0): [number, number][] {
  const [carga, suelta, corta, posa, vuelve] = CLASE[clase], l: [number, number][] = [[0, ini]]; const va = (a: number, ritmo: number) => { const [t, x] = l.at(-1)!; if (a > x + .004) l.push([t + (a - x) / ritmo, a]); };
  va(c, carga); cortes.forEach(([d, h], i) => { va(d - .02, i ? carga : suelta); va(h + .01, corta); }); va(p, posa); va(fin, vuelve); return l;
}
interface Mas { /** segundos menos de carga: el arma sale antes sin que cambie la postura */ pronto?: number; /** segundos menos de filo: solo hiere al principio del arco, y antes se puede esquivar o cubrirse */ seco?: number; /** compás propio, en lugar del de su clase */ curva?: [number, number][]; con?: Arma | Arma[]; recto?: boolean; bajo?: boolean; hoja?: ('izq' | 'dos' | undefined)[]; /** desde cuándo se puede dejar moviéndose, y desde cuándo encadena; en instantes de la animación */ libre?: number; enlace?: number; sigue?: Partial<Record<Boton, string>>; avance?: [number, number, number]; suelo?: Ataque['suelo']; brinco?: [number, number]; salto?: Ataque['salto']; ini?: number; fuerte?: boolean; /** reparto del daño entre los cortes; sin decirlo, a partes iguales */ parte?: number[] }
/** clip, clase, [carga, [desde, hasta]..., asentado, fin], [alcance, medio arco, daño, empuje, aguante] */
const adelanta = (k: [number, number][], s: number) => s ? k.map(([t, x]): [number, number] => [t - s * Math.min(1, t / k[1][0]), x]) : k;
function golpe(clip: string, clase: Clase, [c, cortes, p, fin]: [number, [number, number][], number, number], [alcance, arco, dano, empuje, coste]: [number, number, number, number, number], x: Mas = {}): Ataque {
  const n = cortes.length, golpes = cortes.map(([desde, hasta], i): Golpe => { const con = Array.isArray(x.con) ? x.con[i] : x.con, hoja = x.hoja?.[i]; return { desde, hasta: +(hasta - (x.seco ?? 0)).toFixed(3), alcance, arco, dano: Math.round(dano * (x.parte?.[i] ?? 1 / n)), empuje: i === n - 1 ? empuje : Math.min(empuje, 1.4), fuerte: !!x.fuerte && i === n - 1, ...con && { con }, ...x.recto && { recto: true }, ...x.bajo && { bajo: true }, ...hoja && { hoja } }; });
  const { pronto = 0, curva, libre, enlace, sigue, avance, suelo, brinco, salto, ini = 0 } = x; return { clip, ini, fin, coste, golpes, curva: adelanta(curva ?? compas(clase, c, cortes, p, fin, ini), pronto), ...libre !== undefined && { libre }, ...enlace !== undefined && { enlace }, ...sigue && { sigue }, ...avance && { avance }, ...suelo && { suelo }, ...brinco && { brinco }, ...salto && { salto } };
}
/** La animación tal cual, sin compás: los gestos de los especiales ya llevan el tiempo en sus posturas. */
const SEGUIDO = (fin: number): [number, number][] => [[0, 0], [fin, fin]];
/** El salto con caída lleva el mismo compás en todos: así cuesta lo mismo esquivarlo. */
const CAIDA: [number, number][] = [[0, 0], [.12, .14], [.46, .46], [.8, .68], [.95, .78], [1.03, .91], [1.36, 1.12], [1.88, 1.7]];
/** Lo que se encadena desde cualquier golpe corto, si el estilo no dice otra cosa. */
const cadena = (p: string, x: Record<Boton, string>, cambia: Partial<Record<Boton, string>> = {}) => Object.fromEntries(Object.entries({ ...x, ...cambia }).map(([b, n]) => [b, p + n])) as Partial<Record<Boton, string>>;

/** Cómo acaba un especial: `lejos` los deja a la espalda; `cae` salta y aterriza ante ellos; `quieto` no se mueve del sitio; `frente` se aparta y los remata de cara;
 *  `brinca` golpea desde su sitio y el último lo da de un salto; `raya` los cruza de una sola pasada y se queda de espaldas. */
export type Final = 'lejos' | 'cae' | 'quieto' | 'frente' | 'brinca' | 'raya';
/** En segundos: la carga, cada pasada, cuántas son y el silencio antes del estallido. `surco`: el último golpe abre también el suelo por delante de los rivales y más allá. */
export interface EspecialDeEstilo { nombre: string; carga: number; cruce: number; cruces: number; silencio: number; acaba: Final; surco?: boolean }
interface Heroico { inicia: Record<Boton, string>; embiste: string; arrolla: string; salta: string; remate: [string, string]; guardia: string; cubre: number; puno: boolean }
export interface DatosDeEstilo {
  titulo: string; /** qué botón hace qué, para la portada */ letra: { arma: string; cuerpo: string; pie: string; tecnica: string };
  /** el arma que se le pone si la ficha no dice otra, y las que le van */ arma: string; armas: string[];
  /** `una`; `dos`, las dos en el mismo mango; `pareja`, un arma en cada mano; `ninguna` */ manos: 'una' | 'dos' | 'pareja' | 'ninguna'; /** de dónde a dónde corta la hoja, en metros desde el puño */ filo: [number, number]; /** por dónde resbala la izquierda en un arma larga, desde la derecha y hacia la punta */ asta?: { de: number; a: number }; /** lo que asoma el mango por detrás del puño, en metros (negativo) */ cola?: number;
  vida: number; paso: number; temple: Temple; heroe: Heroico; ataques: Record<string, Ataque>;
  /** su ataque especial: nombre, tiempos y cómo se mueve. Lo que se ve está en tecnicas/ */ especial: EspecialDeEstilo; gestos: { carga: string; pasa: string[]; acaba: string };
  /** colores de sus golpes: tinta, cuerpo y luz */ color: [string, string, string]; /** aire que empuja cada golpe: tamaño, altura, distancia y cuánto sube */ aire: Record<string, [number, number, number, number?]>;
  /** golpes que pesan sin derribar */ pesados: string[];
}

// ------------------------------------------------------------------ espada a una mano: distancia, paso y muñeca
const E = { arma: 'bajo', ligero: 'tajo', fuerte: 'alto', puno: 'puno', pie: 'patada', tecnica: 'barrido' };
const espada: DatosDeEstilo = {
  titulo: 'Espada', letra: { arma: 'Tajo, revés y estocada a fondo', cuerpo: 'Puño libre y codo. Corriendo, hombro', pie: 'Patada de frente y de lado', tecnica: 'barrido a ras de suelo' },
  arma: 'katana', armas: ['katana', 'katana_neon', 'xiake_katana'], manos: 'una', filo: [.15, .85], vida: 119, paso: 4.9, temple: { respira: .25, hondo: .95, mece: .024, compas: .14, pulso: 1.8, peso: 1 },
  heroe: { inicia: { ligero: 'esp_tajo', fuerte: 'esp_alto', arma: 'esp_bajo', puno: 'esp_puno', pie: 'esp_patada', tecnica: 'esp_barrido' }, embiste: 'esp_flecha', arrolla: 'esp_embate', salta: 'esp_caida', remate: ['esp_remate1', 'esp_remate2'], guardia: 'Esp_Guardia', cubre: 1.2, puno: true },
  ataques: {
    esp_tajo: golpe('Esp_Tajo', 'ligera', [.15, [[.20, .33]], .46, .76], [2, 1.25, 13, 2.2, 7], { enlace: .42, sigue: cadena('esp_', E, { ligero: 'reves' }), libre: .50, avance: [.08, .32, .60] }),
    esp_reves: golpe('Esp_Reves', 'ligera', [.13, [[.18, .31]], .44, .74], [2, 1.35, 13, 2.2, 7], { enlace: .40, sigue: cadena('esp_', E, { ligero: 'estocada', puno: 'codo', pie: 'lateral' }), libre: .48, avance: [.06, .30, .50] }),
    esp_estocada: golpe('Esp_Estocada', 'media', [.20, [[.25, .36]], .52, .92], [2.45, .7, 24, 4.6, 11], { fuerte: true, recto: true, enlace: .58, sigue: cadena('esp_', E, { arma: 'flecha' }), libre: .66, avance: [.14, .34, 1.2] }),
    esp_alto: golpe('Esp_Alto', 'media', [.24, [[.30, .43]], .60, .98], [2.1, 1.1, 25, 2.8, 13], { enlace: .60, sigue: cadena('esp_', E, { fuerte: 'molinete', puno: 'codo' }), libre: .68, avance: [.18, .42, .85] }),
    esp_molinete: golpe('Esp_Molinete', 'media', [.24, [[.36, .52]], .66, 1.04], [2.1, 1.8, 25, 2.8, 14], { enlace: .68, sigue: cadena('esp_', E, { fuerte: 'juicio', pie: 'lateral' }), libre: .74, avance: [.12, .46, .85] }),
    esp_juicio: golpe('Esp_Juicio', 'pesada', [.46, [[.57, .72]], .92, 1.40], [2.2, 1.2, 43, 6, 18], { fuerte: true, libre: 1.02, avance: [.18, .64, 1.5], brinco: [.24, .64], suelo: [.70, 1.35, 0, 1.1] }),
    esp_bajo: golpe('Esp_Bajo', 'media', [.17, [[.23, .37]], .54, .90], [2, 1.4, 20, 2.4, 12], { fuerte: true, bajo: true, enlace: .56, sigue: cadena('esp_', E, { arma: 'flecha', puno: 'codo', pie: 'lateral' }), libre: .62, avance: [.08, .32, .55] }),
    esp_flecha: golpe('Esp_Flecha', 'media', [.20, [[.25, .40]], .60, 1.02], [2.35, .85, 30, 5.6, 15], { fuerte: true, recto: true, libre: .72, avance: [.04, .37, 3.7] }),
    esp_puno: golpe('Esp_Puno', 'ligera', [.10, [[.15, .26]], .32, .60], [1.4, .85, 9, 2, 4], { con: 'puno_l', recto: true, enlace: .34, sigue: cadena('esp_', E, { puno: 'codo' }), libre: .42, avance: [.05, .22, .40] }),
    esp_codo: golpe('Esp_Codo', 'ligera', [.13, [[.19, .30]], .42, .74], [1.4, 1, 15, 3.4, 6], { con: 'puno_r', enlace: .44, sigue: cadena('esp_', E, { puno: 'embate', pie: 'lateral' }), libre: .52, avance: [.08, .28, .55] }),
    esp_embate: golpe('Esp_Embate', 'media', [.20, [[.25, .39]], .58, 1.04], [1.65, 1, 28, 7.4, 17], { fuerte: true, con: 'puno_l', recto: true, libre: .74, avance: [.04, .37, 3.4] }),
    esp_patada: golpe('Esp_Patada', 'ligera', [.15, [[.23, .33]], .46, .68], [1.7, .75, 13, 3.8, 7], { con: 'pie_l', recto: true, enlace: .45, sigue: cadena('esp_', E, { pie: 'lateral', puno: 'codo' }), libre: .53, avance: [.03, .25, .50] }),
    esp_lateral: golpe('Esp_Lateral', 'media', [.22, [[.29, .40]], .52, .92], [1.8, .8, 26, 6, 12], { fuerte: true, con: 'pie_r', recto: true, enlace: .58, sigue: cadena('esp_', E, { pie: 'barrido' }), libre: .66, avance: [.08, .32, .70] }),
    esp_barrido: golpe('Esp_Barrido', 'media', [.15, [[.24, .46]], .60, .90], [1.75, 2.2, 25, 3.4, 20], { fuerte: true, con: 'pie_r', bajo: true, libre: .70, avance: [.10, .34, .40] }),
    esp_caida: golpe('Esp_Caida', 'pesada', [.68, [[.78, .92]], 1.12, 1.70], [1.95, 1.5, 32, 5.2, 42], { curva: CAIDA, fuerte: true, libre: 1.24, salto: [.12, .46, .74, 1.02, 2.2], suelo: [.90, 1.25, 0, 1.4] }),
    esp_remate1: golpe('Esp_Reves', 'media', [.13, [[.18, .31]], .38, .44], [2.6, 3, 0, 0, 0], { fuerte: true }), esp_remate2: golpe('Esp_Estocada', 'pesada', [.20, [[.25, .36]], .52, .92], [2.6, 3, 0, 0, 0], { fuerte: true, libre: .70, avance: [.14, .34, .50] }),
    esp_alza: golpe('Esp_Alza', 'media', [.56, [[.66, .80]], .90, 1.10], [1, 1, 0, 0, 0], { fuerte: true }), esp_pasa1: golpe('Esp_Desenvaina', 'ligera', [.06, [[.07, .20]], .40, .62], [1, 1, 0, 0, 0], { curva: SEGUIDO(.62), fuerte: true }), esp_fin: golpe('Esp_Fin', 'pesada', [.70, [[.72, .74]], 1.16, 2.25], [1, 1, 0, 0, 0], { curva: SEGUIDO(2.25), libre: 1.85 })
  },
  especial: { nombre: 'La Gran Ola', carga: 1.05, cruce: .20, cruces: 1, silencio: 1.0, acaba: 'raya' }, gestos: { carga: 'esp_alza', pasa: ['esp_pasa1'], acaba: 'esp_fin' }, color: ['#0d1326', '#5f86ff', '#e6eeff'], pesados: ['esp_alto', 'esp_molinete'],
  aire: { puno: [1.35, 1.35, .85], codo: [1.5, 1.35, .7], embate: [2.8, 1.15, 1.05], patada: [1.9, 1.1, 1], lateral: [2.5, 1.2, 1.05], barrido: [2.4, .25, .9], estocada: [1.9, 1.3, 1.6], flecha: [2.4, 1.25, 1.6], bajo: [1.9, .35, 1.2], juicio: [2.6, .55, 1.1], caida: [2.8, .4, 1] }
};

// ------------------------------------------------------------------ lanza: la distancia es suya. De punta, de filo y con la contera
const L = { arma: 'rasante', ligero: 'punta', fuerte: 'cenit', puno: 'contera', pie: 'patada', tecnica: 'tornado' };
const lanza: DatosDeEstilo = {
  titulo: 'Lanza', letra: { arma: 'Estocada, corte y ráfaga de puntas', cuerpo: 'Contera y empuje con el asta. Corriendo, patada voladora', pie: 'Patada de frente y circular', tecnica: 'patada tornado con el asta a la espalda' },
  arma: 'lanza', armas: ['lanza'], manos: 'dos', filo: [1.22, 1.77], cola: -.50, asta: { de: .10, a: .62 }, vida: 122, paso: 4.8, temple: { respira: .23, hondo: 1, mece: .026, compas: .13, pulso: .7, peso: 1.05 },
  heroe: { inicia: { ligero: 'lan_punta', fuerte: 'lan_cenit', arma: 'lan_rasante', puno: 'lan_contera', pie: 'lan_patada', tecnica: 'lan_tornado' }, embiste: 'lan_carga', arrolla: 'lan_voladora', salta: 'lan_caida', remate: ['lan_remate1', 'lan_remate2'], guardia: 'Lan_Guardia', cubre: 1.15, puno: true },
  ataques: {
    lan_punta: golpe('Lan_Punta', 'ligera', [.15, [[.20, .32]], .42, .74], [2.6, .62, 14, 2.4, 8], { recto: true, enlace: .37, sigue: cadena('lan_', L, { ligero: 'corte' }), libre: .42, avance: [.10, .30, .55] }),
    lan_corte: golpe('Lan_Corte', 'media', [.18, [[.24, .38]], .52, .86], [2.45, 1.4, 16, 2.4, 9], { enlace: .43, sigue: cadena('lan_', L, { ligero: 'rafaga', puno: 'empuje', pie: 'circular' }), libre: .48, avance: [.08, .34, .45] }),
    lan_rafaga: golpe('Lan_Rafaga', 'ligera', [.13, [[.17, .26], [.40, .49], [.68, .80]], .96, 1.32], [2.65, .7, 35, 5, 15], { recto: true, fuerte: true, parte: [.22, .22, .56], libre: .94, avance: [.56, .78, 1.1] }),
    lan_cenit: golpe('Lan_Cenit', 'pesada', [.28, [[.36, .50]], .70, 1.12], [2.6, .8, 26, 3, 15], { enlace: .70, sigue: cadena('lan_', L, { fuerte: 'helice', puno: 'empuje' }), libre: .78, avance: [.20, .48, .80], suelo: [.50, 1.9, 0, .7] }),
    lan_helice: golpe('Lan_Helice', 'media', [.20, [[.32, .58]], .72, 1.12], [2.5, 2.6, 26, 3.2, 16], { enlace: .74, sigue: cadena('lan_', L, { fuerte: 'clavada', pie: 'circular' }), libre: .82, avance: [.14, .50, .70] }),
    lan_clavada: golpe('Lan_Clavada', 'pesada', [.48, [[.60, .74]], .98, 1.50], [2.3, 1.2, 42, 6, 19], { fuerte: true, libre: 1.10, avance: [.20, .68, 1.6], brinco: [.24, .66], suelo: [.73, 1.35, 0, 1.2] }),
    lan_rasante: golpe('Lan_Rasante', 'media', [.20, [[.27, .43]], .60, 1], [2.5, 1.5, 18, 2.2, 13], { fuerte: true, bajo: true, enlace: .62, sigue: cadena('lan_', L, { arma: 'carga', puno: 'empuje', pie: 'circular' }), libre: .70, avance: [.10, .38, .40] }),
    lan_carga: golpe('Lan_Carga', 'media', [.20, [[.25, .42]], .62, 1.08], [2.7, .7, 30, 6.4, 17], { fuerte: true, recto: true, libre: .76, avance: [.04, .38, 3.6] }),
    lan_contera: golpe('Lan_Contera', 'ligera', [.13, [[.18, .30]], .40, .72], [1.75, .9, 11, 3, 6], { con: 'puno_r', enlace: .42, sigue: cadena('lan_', L, { puno: 'empuje' }), libre: .50, avance: [.06, .27, .45] }),
    lan_empuje: golpe('Lan_Empuje', 'media', [.17, [[.23, .35]], .52, .92], [1.65, 1.2, 21, 7.4, 11], { fuerte: true, con: 'puno_l', recto: true, enlace: .60, sigue: cadena('lan_', L, { arma: 'carga' }), libre: .68, avance: [.10, .32, .90] }),
    lan_patada: golpe('Lan_Patada', 'ligera', [.15, [[.23, .33]], .46, .68], [1.7, .75, 13, 4.4, 7], { con: 'pie_l', recto: true, enlace: .45, sigue: cadena('lan_', L, { pie: 'circular', puno: 'empuje' }), libre: .53, avance: [.03, .25, .45] }),
    lan_circular: golpe('Lan_Circular', 'media', [.23, [[.29, .41]], .56, .80], [1.75, 1.25, 23, 4.4, 11], { fuerte: true, con: 'pie_r', enlace: .56, sigue: cadena('lan_', L, { puno: 'empuje' }), libre: .64, avance: [.05, .28, .50] }),
    lan_tornado: golpe('Lan_Tornado', 'media', [.45, [[.575, .69]], .90, 1.18], [1.8, 2.2, 35, 6, 24], { fuerte: true, con: 'pie_r', libre: .95, avance: [.18, .60, 1.2], brinco: [.27, .82] }),
    lan_voladora: golpe('Lan_Voladora', 'media', [.22, [[.30, .54]], .78, 1.10], [1.7, .9, 30, 7, 20], { fuerte: true, con: 'pie_r', recto: true, libre: .84, avance: [.06, .50, 3.6], brinco: [.14, .72] }),
    lan_caida: golpe('Lan_Caida', 'pesada', [.68, [[.78, .92]], 1.12, 1.70], [1.9, 1.5, 30, 5.2, 42], { curva: CAIDA, fuerte: true, libre: 1.24, salto: [.12, .46, .74, 1.02, 2.5], suelo: [.90, 1.1, 0, 1.4] }),
    lan_remate1: golpe('Lan_Contera', 'media', [.13, [[.18, .30]], .36, .42], [2.6, 3, 0, 0, 0], { fuerte: true }), lan_remate2: golpe('Lan_Remate', 'pesada', [.24, [[.30, .42]], .62, 1.04], [2.8, 3, 0, 0, 0], { fuerte: true, libre: .78, avance: [.18, .40, .30] }),
    lan_alza: golpe('Lan_Alza', 'media', [.56, [[.66, .80]], .90, 1.10], [1, 1, 0, 0, 0], { fuerte: true }), lan_pasa1: golpe('Lan_Corte', 'ligera', [.22, [[.24, .38]], .41, .46], [1, 1, 0, 0, 0], { ini: .18, fuerte: true }), lan_pasa2: golpe('Lan_Punta', 'ligera', [.17, [[.20, .32]], .36, .42], [1, 1, 0, 0, 0], { ini: .13, fuerte: true }), lan_fin: golpe('Lan_Fin', 'pesada', [.88, [[.96, 1.10]], 1.66, 2.30], [1, 1, 0, 0, 0], { curva: SEGUIDO(2.30), fuerte: true, libre: 1.80 })
  },
  especial: { nombre: 'Dragón de Jade', carga: 1.15, cruce: .24, cruces: 4, silencio: .86, acaba: 'quieto' }, gestos: { carga: 'lan_alza', pasa: ['lan_pasa1', 'lan_pasa2'], acaba: 'lan_fin' }, color: ['#0a1c14', '#3fbf86', '#e4ffee'], pesados: ['lan_cenit', 'lan_helice'],
  aire: { contera: [1.6, 1.2, .95], empuje: [2.5, 1.3, 1], patada: [1.9, 1.1, 1], circular: [2.2, 1.35, .95], tornado: [2.7, 1.4, 1], voladora: [2.8, 1.15, 1.1], punta: [1.5, 1.25, 2], rafaga: [1.9, 1.25, 2], carga: [2.6, 1.2, 2], rasante: [2, .35, 1.6], cenit: [2, .8, 1.7], clavada: [2.7, .5, 1.1], caida: [2.9, .4, 1] }
};

// ------------------------------------------------------------------ hacha: poco y muy fuerte. El peso de la cabeza lleva al cuerpo
const H = { arma: 'garfio', ligero: 'tala', fuerte: 'tronco', puno: 'testa', pie: 'pisoton', tecnica: 'derribo' };
const hacha: DatosDeEstilo = {
  titulo: 'Hacha', letra: { arma: 'Tala, revés y hendidura', cuerpo: 'Cabeza del hacha y hombro. Corriendo, embate', pie: 'Pisotón de frente y talón que cae', tecnica: 'derribo: engancha y barre' },
  arma: 'hacha', armas: ['hacha'], manos: 'dos', filo: [.44, .80], cola: -.41, asta: { de: -.34, a: -.13 }, vida: 118, paso: 4.55, temple: { respira: .22, hondo: 1.4, mece: .024, compas: .10, pulso: .9, peso: 1.2 },
  heroe: { inicia: { ligero: 'hac_tala', fuerte: 'hac_tronco', arma: 'hac_garfio', puno: 'hac_testa', pie: 'hac_pisoton', tecnica: 'hac_derribo' }, embiste: 'hac_arado', arrolla: 'hac_embate', salta: 'hac_caida', remate: ['hac_remate1', 'hac_remate2'], guardia: 'Hac_Guardia', cubre: 1, puno: true },
  ataques: {
    hac_tala: golpe('Hac_Tala', 'media', [.19, [[.26, .40]], .56, .92], [2.05, .95, 25, 1.8, 11], { pronto: .05, seco: .07, enlace: .54, sigue: cadena('hac_', H, { ligero: 'reves' }), libre: .60, avance: [.12, .38, .60] }),
    hac_reves: golpe('Hac_Reves', 'media', [.17, [[.24, .38]], .54, .90], [2.05, 1, 25, 1.8, 11], { pronto: .05, seco: .07, enlace: .52, sigue: cadena('hac_', H, { ligero: 'hiende', puno: 'hombro', pie: 'talon' }), libre: .58, avance: [.10, .36, .55] }),
    hac_hiende: golpe('Hac_Hiende', 'pesada', [.30, [[.39, .53]], .78, 1.24], [2.1, .6, 52, 3, 19], { pronto: .05, seco: .07, fuerte: true, libre: .90, avance: [.22, .50, .90], suelo: [.52, 1.25, 0, 1] }),
    hac_tronco: golpe('Hac_Tronco', 'pesada', [.27, [[.36, .51]], .68, 1.12], [2.05, 1.5, 31, 3.6, 16], { enlace: .68, sigue: cadena('hac_', H, { fuerte: 'torbellino', puno: 'hombro' }), libre: .78, avance: [.18, .48, .80] }),
    hac_torbellino: golpe('Hac_Torbellino', 'media', [.20, [[.30, .46], [.62, .78]], .94, 1.36], [2.05, 2.4, 40, 3.4, 20], { enlace: .96, sigue: cadena('hac_', H, { fuerte: 'sismo', pie: 'talon' }), libre: 1.04, avance: [.14, .74, 1.4] }),
    hac_sismo: golpe('Hac_Sismo', 'pesada', [.52, [[.65, .79]], 1.08, 1.62], [2.15, 1.5, 48, 7, 22], { fuerte: true, libre: 1.20, avance: [.22, .72, 1.5], brinco: [.27, .71], suelo: [.77, 1.3, 0, 1.6] }),
    hac_garfio: golpe('Hac_Garfio', 'media', [.20, [[.27, .42]], .60, 1.02], [1.95, 1.3, 23, 2, 13], { fuerte: true, bajo: true, enlace: .62, sigue: cadena('hac_', H, { arma: 'arado', puno: 'hombro', pie: 'talon' }), libre: .70, avance: [.10, .36, .50] }),
    hac_arado: golpe('Hac_Arado', 'pesada', [.24, [[.32, .48]], .68, 1.16], [2.05, 1.1, 34, 6.4, 18], { fuerte: true, libre: .84, avance: [.04, .42, 3.4] }),
    hac_testa: golpe('Hac_Testa', 'media', [.14, [[.20, .31]], .42, .76], [1.6, .8, 13, 3.4, 6], { con: 'puno_r', recto: true, enlace: .44, sigue: cadena('hac_', H, { puno: 'hombro' }), libre: .52, avance: [.08, .28, .55] }),
    hac_hombro: golpe('Hac_Hombro', 'media', [.18, [[.24, .37]], .54, .92], [1.55, 1.1, 26, 7.4, 11], { fuerte: true, con: 'puno_l', recto: true, enlace: .62, sigue: cadena('hac_', H, { arma: 'arado' }), libre: .70, avance: [.12, .34, 1.1] }),
    hac_embate: golpe('Hac_Embate', 'media', [.20, [[.25, .39]], .58, 1.04], [1.65, 1, 31, 8, 18], { fuerte: true, con: 'puno_l', recto: true, libre: .74, avance: [.04, .37, 3.5] }),
    hac_pisoton: golpe('Hac_Pisoton', 'media', [.15, [[.23, .33]], .46, .68], [1.7, .75, 15, 5, 8], { con: 'pie_l', recto: true, enlace: .46, sigue: cadena('hac_', H, { pie: 'talon', puno: 'hombro' }), libre: .54, avance: [.03, .25, .50] }),
    hac_talon: golpe('Hac_Talon', 'media', [.26, [[.33, .44]], .60, .96], [1.65, .9, 28, 4, 13], { fuerte: true, con: 'pie_r', enlace: .62, sigue: cadena('hac_', H, { puno: 'hombro' }), libre: .72, avance: [.12, .40, .70] }),
    hac_derribo: golpe('Hac_Derribo', 'media', [.15, [[.24, .46]], .60, .90], [1.75, 2.2, 27, 3.6, 22], { fuerte: true, con: 'pie_r', bajo: true, libre: .72, avance: [.10, .34, .50] }),
    hac_caida: golpe('Hac_Caida', 'pesada', [.68, [[.78, .92]], 1.12, 1.70], [1.95, 1.6, 32, 6, 44], { curva: CAIDA, fuerte: true, libre: 1.26, salto: [.12, .46, .74, 1.02, 2.0], suelo: [.90, 1.25, 0, 1.6] }),
    hac_remate1: golpe('Hac_Testa', 'media', [.14, [[.20, .31]], .38, .44], [2.6, 3, 0, 0, 0], { fuerte: true }), hac_remate2: golpe('Hac_Tala', 'pesada', [.19, [[.26, .40]], .58, .92], [2.6, 3, 0, 0, 0], { fuerte: true, libre: .72, avance: [.12, .38, .50] }),
    hac_alza: golpe('Hac_Alza', 'media', [.56, [[.66, .80]], .90, 1.10], [1, 1, 0, 0, 0], { fuerte: true }), hac_pasa1: golpe('Hac_Hiende1', 'pesada', [.02, [[.04, .16]], .21, .36], [1, 1, 0, 0, 0], { curva: SEGUIDO(.36), fuerte: true }), hac_pasa2: golpe('Hac_Hiende2', 'pesada', [.02, [[.04, .16]], .21, .36], [1, 1, 0, 0, 0], { curva: SEGUIDO(.36), fuerte: true }), hac_fin: golpe('Hac_Caida', 'pesada', [.72, [[.74, .91]], 1.12, 1.70], [1, 1, 0, 0, 0], { ini: .12, curva: [[0, .12], [.14, .26], [.87, .72], [1.02, .90], [1.60, 1.12], [2.20, 1.70]], fuerte: true, libre: 1.25 })
  },
  especial: { nombre: 'Montaña Rota', carga: 1.05, cruce: .36, cruces: 3, silencio: .66, acaba: 'brinca' }, gestos: { carga: 'hac_alza', pasa: ['hac_pasa1', 'hac_pasa2'], acaba: 'hac_fin' }, color: ['#220a04', '#d9531e', '#ffd9a8'], pesados: ['hac_tala', 'hac_reves', 'hac_tronco', 'hac_torbellino'],
  aire: { testa: [1.5, 1.35, .85], hombro: [2.5, 1.15, .95], embate: [3, 1.15, 1.1], pisoton: [2.1, 1.1, 1], talon: [2.4, 1, 1], derribo: [2.5, .25, .9], hiende: [2.4, .6, 1.2], arado: [2.6, 1, 1.3, .5], garfio: [1.9, .35, 1.2], sismo: [3.1, .5, 1.1], caida: [3.1, .4, 1] }
};

// ------------------------------------------------------------------ dos hojas: muchas, cortas y sin hueco entre una y otra
const D = { arma: 'rastrillo', ligero: 'cruz', fuerte: 'alud', puno: 'pomo', pie: 'patada', tecnica: 'tornado' };
const dobles: DatosDeEstilo = {
  titulo: 'Espadas dobles', letra: { arma: 'Cruz, tijera y aspas, con las dos hojas', cuerpo: 'Pomo y doble pomo. Corriendo, patada voladora', pie: 'Patada de frente y giratoria', tecnica: 'patada tornado' },
  arma: 'gemela', armas: ['gemela', 'katana', 'katana_neon', 'xiake_katana'], manos: 'pareja', filo: [.15, .69], vida: 114, paso: 5.15, temple: { respira: .29, hondo: .85, mece: .032, compas: .20, pulso: 2.2, peso: .9 },
  heroe: { inicia: { ligero: 'dob_cruz', fuerte: 'dob_alud', arma: 'dob_rastrillo', puno: 'dob_pomo', pie: 'dob_patada', tecnica: 'dob_tornado' }, embiste: 'dob_estampida', arrolla: 'dob_voladora', salta: 'dob_caida', remate: ['dob_remate1', 'dob_remate2'], guardia: 'Dob_Guardia', cubre: 1.3, puno: false },
  ataques: {
    dob_cruz: golpe('Dob_Cruz', 'ligera', [.11, [[.17, .26], [.32, .43]], .52, .82], [1.85, 1.2, 15, 2, 8], { hoja: [undefined, 'izq'], enlace: .50, sigue: cadena('dob_', D, { ligero: 'tijera' }), libre: .56, avance: [.06, .40, .70] }),
    dob_tijera: golpe('Dob_Tijera', 'ligera', [.13, [[.18, .30]], .44, .74], [1.85, 1.5, 14, 2.4, 8], { hoja: ['dos'], enlace: .42, sigue: cadena('dob_', D, { ligero: 'aspas', puno: 'doblepomo', pie: 'giratoria' }), libre: .50, avance: [.06, .28, .55] }),
    dob_aspas: golpe('Dob_Aspas', 'ligera', [.16, [[.24, .38], [.44, .60]], .76, 1.12], [1.9, 1.9, 29, 4.6, 13], { hoja: [undefined, 'dos'], fuerte: true, parte: [.35, .65], libre: .84, avance: [.10, .54, 1.1] }),
    dob_alud: golpe('Dob_Alud', 'media', [.22, [[.28, .41]], .58, .94], [1.95, 1.1, 24, 2.8, 13], { hoja: ['dos'], enlace: .58, sigue: cadena('dob_', D, { fuerte: 'ciclon', puno: 'doblepomo' }), libre: .66, avance: [.16, .40, .85] }),
    dob_ciclon: golpe('Dob_Ciclon', 'ligera', [.16, [[.24, .38], [.52, .66], [.78, .92]], 1.06, 1.42], [1.9, 2.6, 33, 2.8, 18], { hoja: ['dos', 'dos', 'dos'], enlace: 1.04, sigue: cadena('dob_', D, { fuerte: 'guillotina', pie: 'giratoria' }), libre: 1.10, avance: [.12, .88, 1.5] }),
    dob_guillotina: golpe('Dob_Guillotina', 'media', [.44, [[.56, .70]], .92, 1.38], [2, 1.3, 41, 5.6, 18], { hoja: ['dos'], fuerte: true, libre: 1, avance: [.18, .64, 1.5], brinco: [.24, .63], suelo: [.69, 1.15, 0, 1.1] }),
    dob_rastrillo: golpe('Dob_Rastrillo', 'ligera', [.17, [[.23, .37]], .52, .88], [1.85, 1.5, 19, 2.2, 12], { hoja: ['dos'], fuerte: true, bajo: true, enlace: .54, sigue: cadena('dob_', D, { arma: 'estampida', puno: 'doblepomo', pie: 'giratoria' }), libre: .60, avance: [.08, .32, .55] }),
    dob_estampida: golpe('Dob_Estampida', 'media', [.19, [[.24, .40]], .58, 1], [2, 1.3, 29, 5, 15], { hoja: ['dos'], fuerte: true, libre: .70, avance: [.04, .38, 3.9] }),
    dob_pomo: golpe('Dob_Pomo', 'ligera', [.10, [[.15, .25]], .32, .58], [1.4, .85, 8, 1.8, 4], { con: 'puno_r', recto: true, enlace: .32, sigue: cadena('dob_', D, { puno: 'doblepomo' }), libre: .40, avance: [.05, .22, .40] }),
    dob_doblepomo: golpe('Dob_Doblepomo', 'media', [.17, [[.23, .34]], .48, .82], [1.45, 1, 22, 6, 9], { con: 'puno_r', fuerte: true, recto: true, enlace: .52, sigue: cadena('dob_', D, { pie: 'giratoria' }), libre: .60, avance: [.10, .32, .80] }),
    dob_patada: golpe('Dob_Patada', 'ligera', [.15, [[.23, .33]], .46, .68], [1.7, .75, 12, 3.4, 7], { con: 'pie_l', recto: true, enlace: .45, sigue: cadena('dob_', D, { pie: 'giratoria', puno: 'doblepomo' }), libre: .53, avance: [.03, .25, .50] }),
    dob_giratoria: golpe('Dob_Giratoria', 'ligera', [.28, [[.36, .50]], .70, .90], [1.75, 1.5, 28, 5.2, 13], { con: 'pie_l', fuerte: true, enlace: .64, sigue: cadena('dob_', D, { arma: 'estampida' }), libre: .72, avance: [.05, .34, .60] }),
    dob_tornado: golpe('Dob_Tornado', 'media', [.45, [[.575, .69]], .90, 1.18], [1.8, 2.2, 34, 6, 24], { fuerte: true, con: 'pie_r', libre: .94, avance: [.18, .60, 1.2], brinco: [.27, .82] }),
    dob_voladora: golpe('Dob_Voladora', 'media', [.22, [[.30, .54]], .78, 1.10], [1.7, .9, 30, 7, 20], { fuerte: true, con: 'pie_r', recto: true, libre: .84, avance: [.06, .50, 3.6], brinco: [.14, .72] }),
    dob_caida: golpe('Dob_Caida', 'media', [.68, [[.78, .92]], 1.12, 1.70], [1.95, 1.5, 31, 5, 42], { curva: CAIDA, hoja: ['dos'], fuerte: true, libre: 1.24, salto: [.12, .46, .74, 1.02, 2.3], suelo: [.90, 1.1, 0, 1.3] }),
    dob_remate1: golpe('Dob_Cruz', 'media', [.11, [[.15, .26]], .30, .32], [2.6, 3, 0, 0, 0], { fuerte: true }), dob_remate2: golpe('Dob_Tijera', 'pesada', [.13, [[.18, .30]], .46, .74], [2.6, 3, 0, 0, 0], { hoja: ['dos'], fuerte: true, libre: .58, avance: [.06, .28, .45] }),
    dob_alza: golpe('Dob_Alza', 'media', [.56, [[.66, .80]], .90, 1.10], [1, 1, 0, 0, 0], { fuerte: true }), dob_pasa1: golpe('Dob_Ciclon', 'media', [.25, [[.26, .55]], .56, .60], [1, 1, 0, 0, 0], { ini: .24, hoja: ['dos'], curva: [[0, .24], [.18, .548], [.21, .60]], fuerte: true }), dob_fin: golpe('Dob_Caida', 'pesada', [.72, [[.74, .91]], 1.12, 1.70], [1, 1, 0, 0, 0], { ini: .12, hoja: ['dos'], curva: [[0, .12], [.14, .26], [.85, .72], [1.0, .90], [1.55, 1.12], [2.10, 1.70]], fuerte: true, libre: 1.25 })
  },
  especial: { nombre: 'Ojo del Huracán', carga: 1, cruce: .18, cruces: 5, silencio: .82, acaba: 'cae' }, gestos: { carga: 'dob_alza', pasa: ['dob_pasa1'], acaba: 'dob_fin' }, color: ['#12071f', '#a04bff', '#f0dcff'], pesados: ['dob_alud', 'dob_ciclon'],
  aire: { pomo: [1.2, 1.35, .8], doblepomo: [2.3, 1.3, .9], patada: [1.8, 1.1, 1], giratoria: [2.4, 1.4, 1], tornado: [2.7, 1.4, 1], voladora: [2.8, 1.15, 1.1], aspas: [2, 1.25, 1.1], estampida: [2.4, 1.2, 1.4], rastrillo: [1.9, .35, 1.1], guillotina: [2.5, .55, 1], caida: [2.8, .4, .9] }
};

// ------------------------------------------------------------------ mandoble: arcos enormes que no paran al cortar. La hoja ya va camino del siguiente
const M = { arma: 'surco', ligero: 'oberhau', fuerte: 'luna', puno: 'pomo', pie: 'patada', tecnica: 'hachazo' };
const mandoble: DatosDeEstilo = {
  titulo: 'Mandoble', letra: { arma: 'Tajo alto, tajo ascendente y corona', cuerpo: 'Pomo y empuje con la guarda. Corriendo, embate', pie: 'Patada de frente y de lado', tecnica: 'talón que cae a plomo' },
  arma: 'mandoble', armas: ['mandoble'], manos: 'dos', filo: [.32, 1.26], cola: -.36, asta: { de: -.25, a: -.13 }, vida: 127, paso: 4.6, temple: { respira: .21, hondo: 1.35, mece: .020, compas: .09, pulso: .8, peso: 1.2 },
  heroe: { inicia: { ligero: 'man_oberhau', fuerte: 'man_luna', arma: 'man_surco', puno: 'man_pomo', pie: 'man_patada', tecnica: 'man_hachazo' }, embiste: 'man_ariete', arrolla: 'man_embate', salta: 'man_caida', remate: ['man_remate1', 'man_remate2'], guardia: 'Man_Guardia', cubre: .95, puno: true },
  ataques: {
    man_oberhau: golpe('Man_Oberhau', 'media', [.20, [[.27, .42]], .58, .96], [2.4, 1.3, 17, 3, 10], { enlace: .54, sigue: cadena('man_', M, { ligero: 'unterhau' }), libre: .62, avance: [.12, .40, .65] }),
    man_unterhau: golpe('Man_Unterhau', 'media', [.18, [[.25, .40]], .56, .94], [2.4, 1.3, 17, 3, 10], { enlace: .52, sigue: cadena('man_', M, { ligero: 'corona', puno: 'guarda', pie: 'lateral' }), libre: .60, avance: [.10, .38, .55] }),
    man_corona: golpe('Man_Corona', 'pesada', [.26, [[.35, .52]], .72, 1.18], [2.45, 1.7, 31, 5, 15], { fuerte: true, libre: .86, avance: [.16, .48, .90] }),
    man_luna: golpe('Man_Luna', 'pesada', [.28, [[.38, .54]], .74, 1.20], [2.5, 1.6, 31, 3.6, 17], { enlace: .72, sigue: cadena('man_', M, { fuerte: 'molino', puno: 'guarda' }), libre: .82, avance: [.20, .50, .90] }),
    man_molino: golpe('Man_Molino', 'media', [.22, [[.36, .58]], .76, 1.22], [2.45, 2.4, 31, 3.6, 17], { enlace: .78, sigue: cadena('man_', M, { fuerte: 'verdugo', pie: 'lateral' }), libre: .86, avance: [.14, .52, 1] }),
    man_verdugo: golpe('Man_Verdugo', 'pesada', [.42, [[.54, .69]], 1, 1.56], [2.5, .9, 49, 7, 22], { fuerte: true, libre: 1.12, avance: [.24, .62, 1.3], suelo: [.67, 1.8, 0, 1.6] }),
    man_surco: golpe('Man_Surco', 'media', [.21, [[.28, .44]], .62, 1.04], [2.4, 1.5, 22, 2.6, 14], { fuerte: true, bajo: true, enlace: .64, sigue: cadena('man_', M, { arma: 'ariete', puno: 'guarda', pie: 'lateral' }), libre: .72, avance: [.10, .38, .50] }),
    man_ariete: golpe('Man_Ariete', 'media', [.21, [[.26, .42]], .64, 1.12], [2.6, .75, 32, 6.4, 18], { fuerte: true, recto: true, libre: .80, avance: [.04, .39, 3.4] }),
    man_pomo: golpe('Man_Pomo', 'ligera', [.13, [[.18, .30]], .40, .72], [1.45, .85, 11, 2.6, 5], { con: 'puno_r', recto: true, enlace: .42, sigue: cadena('man_', M, { puno: 'guarda' }), libre: .50, avance: [.07, .27, .50] }),
    man_guarda: golpe('Man_Guarda', 'media', [.18, [[.24, .37]], .54, .94], [1.55, 1.1, 24, 7.6, 11], { con: 'puno_l', fuerte: true, recto: true, enlace: .62, sigue: cadena('man_', M, { arma: 'ariete' }), libre: .70, avance: [.12, .34, 1] }),
    man_embate: golpe('Man_Embate', 'media', [.20, [[.25, .39]], .58, 1.04], [1.65, 1, 30, 7.8, 18], { con: 'puno_l', fuerte: true, recto: true, libre: .74, avance: [.04, .37, 3.4] }),
    man_patada: golpe('Man_Patada', 'media', [.15, [[.23, .33]], .46, .68], [1.7, .75, 14, 4.6, 8], { con: 'pie_l', recto: true, enlace: .46, sigue: cadena('man_', M, { pie: 'lateral', puno: 'guarda' }), libre: .54, avance: [.03, .25, .50] }),
    man_lateral: golpe('Man_Lateral', 'media', [.22, [[.29, .40]], .52, .92], [1.8, .8, 26, 6.4, 12], { con: 'pie_r', fuerte: true, recto: true, enlace: .60, sigue: cadena('man_', M, { puno: 'guarda' }), libre: .68, avance: [.08, .32, .70] }),
    man_hachazo: golpe('Man_Hachazo', 'media', [.26, [[.33, .44]], .60, .96], [1.65, .9, 32, 4, 20], { con: 'pie_r', fuerte: true, libre: .74, avance: [.12, .40, .80] }),
    man_caida: golpe('Man_Caida', 'pesada', [.68, [[.78, .92]], 1.12, 1.70], [2.2, 1.5, 36, 6, 44], { curva: CAIDA, fuerte: true, libre: 1.26, salto: [.12, .46, .74, 1.02, 2.1], suelo: [.90, 1.6, 0, 1.6] }),
    man_remate1: golpe('Man_Unterhau', 'media', [.18, [[.25, .40]], .44, .47], [2.8, 3, 0, 0, 0], { fuerte: true }), man_remate2: golpe('Man_Oberhau', 'pesada', [.20, [[.27, .42]], .62, .96], [2.8, 3, 0, 0, 0], { fuerte: true, libre: .74, avance: [.12, .40, .40] }),
    man_alza: golpe('Man_Alza', 'media', [.56, [[.66, .80]], .90, 1.10], [1, 1, 0, 0, 0], { fuerte: true }), man_pasa1: golpe('Man_Barre1', 'pesada', [.10, [[.12, .31]], .42, .80], [1, 1, 0, 0, 0], { curva: SEGUIDO(.80), fuerte: true }), man_pasa2: golpe('Man_Barre2', 'pesada', [.10, [[.12, .31]], .42, .80], [1, 1, 0, 0, 0], { curva: SEGUIDO(.80), fuerte: true }), man_fin: golpe('Man_Fin', 'pesada', [.92, [[.98, 1.12]], 1.80, 2.45], [1, 1, 0, 0, 0], { curva: SEGUIDO(2.45), fuerte: true, libre: 1.95 })
  },
  especial: { nombre: 'Hoja del Coloso', carga: 1.2, cruce: .42, cruces: 2, silencio: .70, acaba: 'quieto', surco: true }, gestos: { carga: 'man_alza', pasa: ['man_pasa1', 'man_pasa2'], acaba: 'man_fin' }, color: ['#10131a', '#8fa6c4', '#fff6df'], pesados: ['man_oberhau', 'man_unterhau', 'man_luna', 'man_molino'],
  aire: { pomo: [1.3, 1.35, .8], guarda: [2.5, 1.25, .95], embate: [2.9, 1.15, 1.1], patada: [2, 1.1, 1], lateral: [2.5, 1.2, 1.05], hachazo: [2.5, 1, 1], corona: [2.3, 1.4, 1.4], ariete: [2.6, 1.2, 1.8], surco: [2.1, .35, 1.5], verdugo: [3, .5, 1.5], caida: [3.1, .4, 1.2] }
};

// ------------------------------------------------------------------ cuerpo a cuerpo: sin arma. J, K y L son manos y codos; M, coma y punto, lo de cerca, las piernas y las proyecciones
const C = { arma: 'canilla', ligero: 'unodos', fuerte: 'palma', puno: 'higado', pie: 'lateral', tecnica: 'proyeccion' };
const marcial: DatosDeEstilo = {
  titulo: 'Cuerpo a cuerpo', letra: { arma: 'Uno-dos, codo y ascendente', cuerpo: 'Gancho al hígado y ráfaga de puños. Corriendo, patada voladora', pie: 'Patada lateral y giratoria', tecnica: 'proyección: agarra, carga y lanza' },
  arma: 'ninguna', armas: ['ninguna'], manos: 'ninguna', filo: [0, .1], vida: 118, paso: 5.2, temple: { respira: .33, hondo: .95, mece: .038, compas: .30, pulso: 2.4, peso: .85 },
  heroe: { inicia: { ligero: 'mar_unodos', fuerte: 'mar_palma', arma: 'mar_canilla', puno: 'mar_higado', pie: 'mar_lateral', tecnica: 'mar_proyeccion' }, embiste: 'mar_rodilla', arrolla: 'mar_voladora', salta: 'mar_caida', remate: ['mar_remate1', 'mar_remate2'], guardia: 'Mar_Guardia', cubre: 1.25, puno: true },
  ataques: {
    mar_unodos: golpe('Mar_Unodos', 'ligera', [.08, [[.12, .21], [.27, .37]], .44, .70], [1.68, .85, 12, 2.2, 7], { con: ['puno_l', 'puno_r'], recto: true, enlace: .42, sigue: cadena('mar_', C, { ligero: 'codo' }), libre: .48, avance: [.05, .32, .75] }),
    mar_codo: golpe('Mar_Codo', 'ligera', [.13, [[.18, .30]], .40, .68], [1.58, 1.15, 12, 2.6, 7], { con: 'puno_r', enlace: .40, sigue: cadena('mar_', C, { ligero: 'ascendente', puno: 'rafaga', pie: 'giratoria' }), libre: .48, avance: [.07, .27, .60] }),
    mar_ascendente: golpe('Mar_Ascendente', 'media', [.19, [[.25, .37]], .56, .94], [1.68, .95, 25, 4, 12], { con: 'puno_l', fuerte: true, enlace: .60, sigue: cadena('mar_', C, { tecnica: 'talon' }), libre: .66, avance: [.12, .32, .70] }),
    mar_palma: golpe('Mar_Palma', 'media', [.20, [[.27, .38]], .54, .90], [1.7, .85, 24, 4, 12], { con: 'puno_r', recto: true, enlace: .54, sigue: cadena('mar_', C, { fuerte: 'martillo', puno: 'rafaga' }), libre: .62, avance: [.12, .35, .95] }),
    mar_martillo: golpe('Mar_Martillo', 'ligera', [.24, [[.36, .48]], .62, .92], [1.65, 1.6, 25, 3.4, 13], { con: 'puno_r', enlace: .60, sigue: cadena('mar_', C, { fuerte: 'montana', pie: 'giratoria' }), libre: .68, avance: [.12, .40, .85] }),
    mar_montana: golpe('Mar_Montana', 'pesada', [.32, [[.41, .53]], .82, 1.30], [1.9, 1.2, 42, 8, 18], { con: 'puno_r', fuerte: true, recto: true, libre: .92, avance: [.22, .48, 1.1] }),
    mar_canilla: golpe('Mar_Canilla', 'media', [.17, [[.23, .34]], .48, .80], [1.65, 1.1, 19, 1.8, 10], { con: 'pie_r', fuerte: true, bajo: true, enlace: .50, sigue: cadena('mar_', C, { arma: 'rodilla', puno: 'rafaga', pie: 'giratoria', tecnica: 'talon' }), libre: .58, avance: [.06, .28, .50] }),
    mar_rodilla: golpe('Mar_Rodilla', 'media', [.17, [[.23, .42]], .60, .98], [1.65, .95, 30, 6, 15], { con: 'pie_r', fuerte: true, recto: true, libre: .74, avance: [.04, .40, 3.3], brinco: [.18, .56] }),
    mar_higado: golpe('Mar_Higado', 'ligera', [.12, [[.17, .28]], .36, .64], [1.45, 1, 11, 2, 5], { con: 'puno_l', enlace: .36, sigue: cadena('mar_', C, { puno: 'rafaga' }), libre: .44, avance: [.06, .25, .45] }),
    mar_rafaga: golpe('Mar_Rafaga', 'ligera', [.08, [[.11, .18], [.23, .30], [.35, .42], [.47, .54], [.68, .79]], .92, 1.24], [1.55, .85, 30, 6, 14], { con: ['puno_l', 'puno_r', 'puno_l', 'puno_r', 'puno_r'], recto: true, fuerte: true, parte: [.13, .13, .13, .13, .48], libre: 1, avance: [.05, .76, 1.4] }),
    mar_lateral: golpe('Mar_Lateral', 'ligera', [.22, [[.29, .40]], .52, .92], [1.8, .8, 17, 4.6, 8], { con: 'pie_r', recto: true, enlace: .52, sigue: cadena('mar_', C, { pie: 'giratoria', puno: 'rafaga', tecnica: 'talon' }), libre: .60, avance: [.08, .32, .70] }),
    mar_giratoria: golpe('Mar_Giratoria', 'ligera', [.28, [[.36, .50]], .70, .90], [1.75, 1.5, 28, 5.2, 13], { con: 'pie_l', fuerte: true, enlace: .64, sigue: cadena('mar_', C, { tecnica: 'talon' }), libre: .72, avance: [.05, .34, .60] }),
    mar_talon: golpe('Mar_Talon', 'media', [.26, [[.33, .44]], .60, .96], [1.65, .9, 33, 4, 20], { con: 'pie_r', fuerte: true, libre: .74, avance: [.12, .40, .80] }),
    mar_proyeccion: golpe('Mar_Proyeccion', 'media', [.13, [[.18, .30], [.66, .80]], .96, 1.34], [1.55, 1, 38, 8.6, 24], { con: ['puno_l', 'puno_r'], fuerte: true, parte: [.16, .84], libre: 1.06, avance: [.06, .26, .60] }),
    mar_voladora: golpe('Mar_Voladora', 'media', [.22, [[.30, .54]], .78, 1.10], [1.7, .9, 31, 7, 20], { fuerte: true, con: 'pie_r', recto: true, libre: .84, avance: [.06, .50, 3.6], brinco: [.14, .72] }),
    mar_caida: golpe('Mar_Caida', 'media', [.68, [[.78, .92]], 1.12, 1.70], [1.85, 1.6, 33, 5.6, 42], { curva: CAIDA, con: 'puno_r', fuerte: true, libre: 1.24, salto: [.12, .46, .74, 1.02, 2.3], suelo: [.90, .62, -.05, 1.3] }),
    mar_remate1: golpe('Mar_Higado', 'media', [.12, [[.17, .28]], .34, .40], [2.4, 3, 0, 0, 0], { con: 'puno_l', fuerte: true }), mar_remate2: golpe('Mar_Ascendente', 'pesada', [.19, [[.25, .37]], .58, .94], [2.4, 3, 0, 0, 0], { con: 'puno_l', fuerte: true, libre: .72, avance: [.12, .32, .70] }),
    mar_alza: golpe('Mar_Alza', 'media', [.56, [[.66, .80]], .90, 1.10], [1, 1, 0, 0, 0], { con: 'puno_r', fuerte: true }), mar_pasa1: golpe('Mar_Palma', 'ligera', [.24, [[.27, .38]], .42, .47], [1, 1, 0, 0, 0], { ini: .19, con: 'puno_r', fuerte: true }), mar_pasa2: golpe('Mar_Codo', 'ligera', [.15, [[.18, .30]], .33, .38], [1, 1, 0, 0, 0], { ini: .11, con: 'puno_r', fuerte: true }), mar_fin: golpe('Mar_Fin', 'pesada', [.52, [[.58, .68]], 1.40, 2.0], [1, 1, 0, 0, 0], { con: 'puno_r', curva: SEGUIDO(2.0), fuerte: true, libre: 1.55 })
  },
  especial: { nombre: 'Palma del Sol', carga: 1, cruce: .13, cruces: 6, silencio: .80, acaba: 'frente' }, gestos: { carga: 'mar_alza', pasa: ['mar_pasa1', 'mar_pasa2'], acaba: 'mar_fin' }, color: ['#1d0f04', '#ff8a3a', '#fff0d2'], pesados: ['mar_palma', 'mar_martillo'],
  aire: { unodos: [1.35, 1.38, .85], codo: [1.5, 1.38, .7], ascendente: [2.2, 1.45, .7, .75], palma: [2.1, 1.3, .9], martillo: [2, 1.4, .85], montana: [3.1, 1.2, 1], canilla: [1.7, .4, .95], rodilla: [2.6, 1.2, .95, .3], higado: [1.4, 1.1, .75], rafaga: [1.9, 1.35, .85], lateral: [2.3, 1.2, 1.05], giratoria: [2.4, 1.4, 1], talon: [2.4, 1, 1], proyeccion: [2.6, .7, 1.1], voladora: [2.8, 1.15, 1.1], caida: [2.9, .4, .8] }
};

export const DATOS: Record<Estilo, DatosDeEstilo> = { espada, lanza, hacha, dobles, mandoble, marcial };
/** las tres letras con que empiezan sus golpes */ export const PREFIJO: Record<Estilo, string> = { espada: 'esp', lanza: 'lan', hacha: 'hac', dobles: 'dob', mandoble: 'man', marcial: 'mar' };
/** una tabla por estilo, sacando de cada uno lo que haga falta */
export const porEstilo = <T>(f: (d: DatosDeEstilo, e: Estilo) => T) => Object.fromEntries(ESTILOS.map(e => [e, f(DATOS[e], e)])) as Record<Estilo, T>;
