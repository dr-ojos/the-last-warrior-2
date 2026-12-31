// Las reglas del combate, sin Three.js ni navegador: se prueban con `npm test` y servirán de guía para Unreal.
// Metros y segundos. Un ángulo 0 mira a +Z. Los tiempos de cada golpe son los de su animación, medidos con herramientas/medir-clips.mjs.

import { DATOS, ESTILOS, esEstilo, porEstilo, type Estilo, type Final } from './estilos.ts';

/** con qué se pega, si no es con la espada */
export type Arma = 'puno_l' | 'puno_r' | 'pie_l' | 'pie_r' | 'escudo';
export interface Golpe { desde: number; hasta: number; alcance: number; /** medio arco, en radianes */ arco: number; dano: number; empuje: number; fuerte?: boolean; con?: Arma; /** va derecho al blanco: su estela se enrosca en lugar de barrer */ recto?: boolean; /** entra por debajo de la guardia */ bajo?: boolean; /** la llama que corre por el suelo desde donde dio el golpe: avanza hasta su alcance entre `desde` y `hasta` */ fuego?: boolean; /** quien lleva dos hojas corta con la izquierda, o con las dos */ hoja?: 'izq' | 'dos' }
/** Los cinco botones de ataque. */
export type Boton = 'ligero' | 'fuerte' | 'arma' | 'puno' | 'pie' | 'tecnica';
export interface Ataque {
  clip: string; ini: number; fin: number; golpes: Golpe[]; coste: number;
  /** desde cuándo se puede encadenar el siguiente, y cuál es */
  enlace?: number; sigue?: Partial<Record<Boton, string>>;
  /** desde cuándo se puede abandonar moviéndose */
  libre?: number;
  /** animación para volver a la guardia */
  vuelta?: string;
  /** metros que avanza entre dos instantes */
  avance?: [number, number, number];
  /** El compás del golpe: [segundos desde que empieza, instante de la animación]. Se carga despacio, corta de golpe, aguanta el remate y se recoge. */
  curva: [number, number][];
  /** la hoja da en el suelo: [instante de la animación, metros por delante, metros a la izquierda, fuerza] */
  suelo?: [number, number, number, number]; /** los demás sitios en que da, si son varios */ suelos?: [number, number, number, number][];
  /** golpe rojo: ni se para ni se corta, solo se esquiva */
  rojo?: boolean;
  /** segundos en que despega, llega arriba, empieza a caer y toca suelo, y metros que sube */
  salto?: [number, number, number, number, number];
  /** el cuerpo salta dentro de la animación: instantes en que despega y en que pisa */
  brinco?: [number, number];
  /** solo rivales: metros desde los que se lanza, si no los da su alcance */
  lejos?: number;
}
const g = (desde: number, hasta: number, alcance: number, arco: number, dano: number, empuje: number, fuerte = false): Golpe => ({ desde, hasta, alcance, arco, dano, empuje, fuerte });
const m = (con: Arma, ...x: Parameters<typeof g>): Golpe => ({ ...g(...x), con });
/** con qué golpe empieza cada botón */
export const INICIA: Record<Boton, string> = { ligero: 'ligero1', fuerte: 'fuerte1', arma: 'siega', puno: 'puno1', pie: 'pie1', tecnica: 'tornado' };

/** Con quién se juega. El guerrero lleva la armadura de ronin. */
export type Heroe = 'guerrero' | 'rai' | 'xiake' | 'errante' | 'ren' | 'kira' | 'capitana' | Estilo;
export const HEROES: Record<Heroe, { inicia: Record<Boton, string>; /** corriendo: con el tajo, y con puño, pie o técnica */ embiste: string; arrolla: string; salta: string; remate: [string, string]; guardia: string; /** parte del aguante que cuesta bloquear un golpe */ cubre: number;
  /** quién arrolla también con el botón del puño */ puno: boolean; /** contragolpe que se abre al parar o al esquivar por los pelos, con J, K o L */ replica?: string }> = {
  guerrero: { inicia: INICIA, embiste: 'embestida', arrolla: 'voladora', salta: 'caida', remate: ['remate1', 'remate2'], guardia: 'Sword_Block', cubre: 1.25, puno: false },
  rai: { inicia: { ligero: 'rai_tajo', fuerte: 'rai_mandoble', arma: 'rai_siega', puno: 'rai_embate', pie: 'rai_patada', tecnica: 'rai_vuelo' }, embiste: 'rai_lanza', arrolla: 'rai_carga', salta: 'rai_caida', remate: ['rai_remate1', 'rai_remate2'], guardia: 'Rai_Guardia', cubre: 1.1, puno: true },
  xiake: { inicia: { ligero: 'xia_nube', fuerte: 'xia_luna', arma: 'xia_junco', puno: 'xia_palma', pie: 'xia_grulla', tecnica: 'xia_escalera' }, embiste: 'xia_rafaga', arrolla: 'xia_vuelo', salta: 'xia_meteoro', remate: ['xia_remate1', 'xia_remate2'], guardia: 'Xia_Guardia', cubre: 1.35, puno: false },
  // Ronin, el errante: se llama así por dentro porque «ronin» es la armadura del Último Guerrero.
  errante: { inicia: { ligero: 'err_kesa', fuerte: 'err_monte', arma: 'err_raiz', puno: 'err_pomo', pie: 'err_empellon', tecnica: 'err_barre' }, embiste: 'err_iai', arrolla: 'err_embate', salta: 'err_caida', remate: ['err_remate1', 'err_remate2'], guardia: 'Err_Guardia', cubre: 1, puno: true },
  ren: { inicia: { ligero: 'ren_colmillo', fuerte: 'ren_doble', arma: 'ren_siega', puno: 'ren_pomo', pie: 'ren_patada', tecnica: 'ren_tornado' }, embiste: 'ren_sombra', arrolla: 'ren_vuelo', salta: 'ren_caida', remate: ['ren_remate1', 'ren_remate2'], guardia: 'Ren_Guardia', cubre: 1.35, puno: false, replica: 'ren_replica' },
  kira: { inicia: { ligero: 'kir_petalo', fuerte: 'kir_vals', arma: 'kir_cola', puno: 'kir_palma', pie: 'kir_patada', tecnica: 'kir_luna' }, embiste: 'kir_estela', arrolla: 'kir_vuelo', salta: 'kir_caida', remate: ['kir_remate1', 'kir_remate2'], guardia: 'Kir_Guardia', cubre: 1.25, puno: false, replica: 'kir_replica' },
  capitana: { inicia: { ligero: 'cap_orden', fuerte: 'cap_mandato', arma: 'cap_rasante', puno: 'cap_guantelete', pie: 'cap_bota', tecnica: 'cap_rodilla' }, embiste: 'cap_avance', arrolla: 'cap_carga', salta: 'cap_caida', remate: ['cap_remate1', 'cap_remate2'], guardia: 'Cap_Guardia', cubre: 1.1, puno: true },
  // Estilos de combate: los lleva cualquier personaje creado (estilos.ts).
  ...porEstilo(d => d.heroe)
};

export const esHeroe = (t: string): t is Heroe => t in HEROES;

export const ATAQUES: Record<string, Ataque> = {
  ligero1: { clip: 'Sword_Regular_A', ini: 0, fin: .46, coste: 7, golpes: [g(.24, .36, 1.95, 1.25, 14, 2.3)], enlace: .37, sigue: { arma: 'siega', ligero: 'ligero2', fuerte: 'fuerte1', puno: 'puno1', pie: 'pie1', tecnica: 'tornado' }, vuelta: 'Sword_Regular_A_Rec', avance: [.08, .33, .55], curva: [[0, 0], [.15, .11], [.23, .20], [.32, .37], [.44, .42], [.54, .46]] },
  ligero2: { clip: 'Sword_Regular_B', ini: 0, fin: .56, coste: 7, golpes: [g(.27, .41, 1.95, 1.25, 16, 2.3)], enlace: .44, sigue: { arma: 'siega', ligero: 'ligero3', fuerte: 'fuerte1', puno: 'puno3', pie: 'pie2', tecnica: 'tornado' }, vuelta: 'Sword_Regular_B_Rec', avance: [.10, .37, .55], curva: [[0, 0], [.15, .13], [.23, .23], [.33, .43], [.47, .50], [.58, .56]] },
  ligero3: { clip: 'Sword_Regular_C', ini: .15, fin: 1.87, coste: 10, golpes: [g(.64, .82, 2.1, 1.35, 28, 4.5, true)], libre: 1.08, avance: [.42, .78, .8], curva: [[0, .15], [.26, .42], [.42, .59], [.54, .84], [.82, 1.02], [1.25, 1.55], [1.5, 1.87]] },
  fuerte1: { clip: 'Sword_Heavy_Combo', ini: 0, fin: .92, coste: 13, golpes: [g(.48, .62, 2.15, 1.4, 27, 2.5)], enlace: .77, sigue: { arma: 'siega', fuerte: 'fuerte2', ligero: 'ligero1' }, libre: .77, avance: [.22, .58, .8], curva: [[0, 0], [.24, .28], [.38, .43], [.48, .64], [.68, .76], [.90, .92]] },
  fuerte2: { clip: 'Sword_Heavy_Combo', ini: .77, fin: 1.55, coste: 13, golpes: [g(1.13, 1.29, 2.15, 1.4, 29, 2.5)], enlace: 1.42, sigue: { fuerte: 'fuerte3' }, libre: 1.42, avance: [.93, 1.25, .8], curva: [[0, .77], [.20, .98], [.31, 1.09], [.41, 1.30], [.60, 1.42], [.78, 1.55]] },
  fuerte3: { clip: 'Sword_Heavy_Combo', ini: 1.42, fin: 3.87, coste: 18, golpes: [g(1.80, 1.97, 2.2, 1.6, 24, 1.5), g(2.59, 2.76, 2.3, 1.2, 46, 6.5, true)], libre: 3.15, avance: [2.18, 2.65, 1.1], suelo: [2.66, 1.5, 0, 1], curva: [[0, 1.42], [.22, 1.67], [.31, 1.77], [.41, 1.98], [.68, 2.36], [.86, 2.54], [.97, 2.78], [1.30, 3.0], [1.95, 3.87]] },
  // La J: corte bajo, casi en cuclillas, que entra bajo la guardia. Repetida, sale en embestida.
  siega: { clip: 'Sword_Attack', ini: 0, fin: 1.30, coste: 12, golpes: [{ ...g(.35, .47, 2.0, 1.3, 21, 2.4, true), bajo: true }], enlace: .66, sigue: { arma: 'embestida', ligero: 'ligero2', fuerte: 'fuerte1', puno: 'puno3', pie: 'pie2', tecnica: 'barrido' }, libre: .74, avance: [.16, .42, .6], curva: [[0, 0], [.20, .16], [.32, .31], [.41, .46], [.58, .62], [.98, 1.30]] },
  embestida: { clip: 'Sword_Dash', ini: 0, fin: 1.44, coste: 16, golpes: [g(.31, .50, 2.1, 1.3, 32, 5.5, true)], libre: .90, avance: [.05, .45, 3.2], curva: [[0, 0], [.13, .12], [.22, .26], [.34, .52], [.64, .74], [1.12, 1.44]] },

  // Puño y pie (las animaciones están en marcial.ts). Más rápidos y baratos que la espada, pero hay que acercarse más.
  puno1: { clip: 'Marcial_Jab', ini: 0, fin: .60, coste: 4, golpes: [m('puno_l', .18, .28, 1.35, .8, 8, 1.4)], enlace: .34, sigue: { arma: 'siega', puno: 'puno2', pie: 'pie2', tecnica: 'dragon', ligero: 'ligero1', fuerte: 'fuerte1' }, libre: .42, avance: [.06, .22, .35], curva: [[0, 0], [.09, .09], [.13, .21], [.20, .30], [.30, .42], [.44, .60]] },
  puno2: { clip: 'Marcial_Directo', ini: 0, fin: .68, coste: 4, golpes: [m('puno_r', .20, .31, 1.4, .8, 10, 1.6)], enlace: .38, sigue: { arma: 'siega', puno: 'puno3', pie: 'pie1', tecnica: 'dragon', ligero: 'ligero1', fuerte: 'fuerte1' }, libre: .48, avance: [.08, .24, .35], curva: [[0, 0], [.10, .10], [.15, .23], [.23, .33], [.34, .48], [.50, .68]] },
  puno3: { clip: 'Marcial_Gancho', ini: 0, fin: .74, coste: 5, golpes: [m('puno_l', .245, .34, 1.35, 1.1, 12, 2)], enlace: .43, sigue: { arma: 'siega', puno: 'puno4', pie: 'pie2', tecnica: 'dragon', ligero: 'ligero1', fuerte: 'fuerte1' }, libre: .54, avance: [.10, .27, .35], curva: [[0, 0], [.13, .12], [.20, .27], [.29, .37], [.42, .54], [.60, .74]] },
  puno4: { clip: 'Marcial_Reves', ini: 0, fin: .90, coste: 9, golpes: [m('puno_r', .37, .47, 1.5, 1.4, 24, 4.5, true)], sigue: { tecnica: 'barrido' }, enlace: .56, libre: .64, avance: [.12, .37, .6], curva: [[0, 0], [.15, .12], [.28, .28], [.35, .43], [.44, .50], [.60, .68], [.80, .90]] },
  pie1: { clip: 'Marcial_Frontal', ini: 0, fin: .68, coste: 7, golpes: [{ ...m('pie_l', .23, .33, 1.65, .75, 14, 3.4), recto: true }], enlace: .43, sigue: { arma: 'siega', pie: 'pie2', puno: 'puno2', tecnica: 'barrido', ligero: 'ligero1', fuerte: 'fuerte1' }, libre: .52, avance: [.03, .24, .5], curva: [[0, 0], [.14, .13], [.21, .26], [.30, .34], [.42, .46], [.60, .68]] },
  pie2: { clip: 'Marcial_Circular', ini: 0, fin: .80, coste: 9, golpes: [m('pie_r', .29, .41, 1.7, 1.2, 19, 2.6)], enlace: .52, sigue: { arma: 'siega', pie: 'pie3', puno: 'puno3', tecnica: 'barrido', ligero: 'ligero1', fuerte: 'fuerte1' }, libre: .62, avance: [.05, .28, .5], curva: [[0, 0], [.16, .13], [.25, .25], [.32, .38], [.40, .45], [.51, .56], [.70, .80]] },
  pie3: { clip: 'Marcial_Giratoria', ini: 0, fin: .90, coste: 13, golpes: [m('pie_l', .39, .50, 1.75, 1.5, 32, 5.5, true)], enlace: .64, sigue: { tecnica: 'tornado' }, libre: .72, avance: [.05, .34, .6], curva: [[0, 0], [.18, .13], [.32, .30], [.39, .44], [.48, .53], [.62, .70], [.82, .90]] },
  // Técnicas: sola, el tornado; corriendo, la voladora; tras un puño, el dragón; tras una patada, el barrido.
  tornado: { clip: 'Marcial_Tornado', ini: 0, fin: 1.18, coste: 24, golpes: [m('pie_r', .575, .69, 1.8, 2.2, 36, 6, true)], libre: .94, avance: [.18, .60, 1.2], brinco: [.27, .82], curva: [[0, 0], [.18, .13], [.33, .30], [.50, .50], [.57, .65], [.65, .72], [.78, .84], [.92, .96], [1.16, 1.18]] },
  voladora: { clip: 'Marcial_Voladora', ini: 0, fin: 1.10, coste: 20, golpes: [{ ...m('pie_r', .30, .54, 1.7, .9, 32, 7, true), recto: true }], libre: .84, avance: [.06, .50, 3.6], brinco: [.14, .72], curva: [[0, 0], [.13, .11], [.24, .23], [.30, .36], [.46, .52], [.60, .66], [.74, .78], [1.04, 1.10]] },
  dragon: { clip: 'Marcial_Dragon', ini: 0, fin: 1.08, coste: 22, golpes: [m('puno_r', .26, .39, 1.5, .9, 34, 3.5, true)], libre: .80, avance: [.12, .30, .7], brinco: [.31, .72], curva: [[0, 0], [.18, .13], [.27, .21], [.34, .35], [.43, .44], [.58, .57], [.74, .73], [.86, .82], [1.12, 1.08]] },
  barrido: { clip: 'Marcial_Barrido', ini: 0, fin: .90, coste: 17, golpes: [{ ...m('pie_r', .255, .48, 1.65, Math.PI, 20, 2.5, true), bajo: true }], libre: .68, avance: [.06, .26, .4], curva: [[0, 0], [.18, .13], [.28, .22], [.36, .37], [.48, .51], [.64, .65], [.86, .90]] },

  tajo: { clip: 'Sword_Regular_C', ini: .12, fin: 1.94, coste: 0, golpes: [g(.64, .81, 1.95, .95, 17, 2.5)], avance: [.52, .75, .75], curva: [[0, .12], [.34, .45], [.68, .59], [.81, .84], [1.10, 1.03], [1.75, 1.94]] },
  punetazo: { clip: 'Punch_Cross', ini: 0, fin: 1, coste: 0, golpes: [g(.21, .34, 1.35, .7, 10, 2)], avance: [.12, .27, .35], curva: [[0, 0], [.30, .09], [.46, .16], [.57, .36], [.76, .48], [1.15, 1]] },
  serie: { clip: 'Sword_Regular_Combo', ini: 0, fin: 2.94, coste: 0, golpes: [g(.24, .36, 1.95, 1, 13, 1.5), g(.73, .87, 1.95, 1, 14, 1.5), g(1.53, 1.68, 2.05, 1.1, 22, 4, true)], avance: [.12, 1.56, 1.7], suelo: [1.63, 1.25, .6, .5], curva: [[0, 0], [.42, .11], [.60, .19], [.71, .38], [.95, .50], [1.22, .62], [1.37, .69], [1.48, .89], [1.85, 1.24], [2.22, 1.44], [2.34, 1.51], [2.46, 1.72], [2.85, 1.97], [3.65, 2.94]] },
  doblete: { clip: 'Sword_Regular_Combo', ini: 0, fin: 1.02, coste: 0, golpes: [g(.24, .36, 1.95, 1, 12, 1.5), g(.73, .87, 1.95, 1, 14, 2.5)], vuelta: 'Sword_Regular_B_Rec', avance: [.12, .80, .9], curva: [[0, 0], [.46, .12], [.64, .19], [.75, .38], [1.05, .52], [1.36, .63], [1.50, .69], [1.61, .89], [1.85, .97], [2.05, 1.02]] },
  // El remate: un tajo que sube y otro que atraviesa al rival. Lo lleva «remato», no se encadena.
  remate1: { clip: 'Sword_Heavy_Combo', ini: 1.42, fin: 2.06, coste: 0, golpes: [g(1.80, 1.97, 2.6, 3, 0, 0, true)], curva: [[0, 1.42], [.11, 1.60], [.19, 1.70], [.27, 1.96], [.36, 2.06]] },
  remate2: { clip: 'Sword_Dash', ini: 0, fin: 1.30, coste: 0, golpes: [g(.31, .50, 2.6, 3, 0, 0, true)], libre: .62, avance: [.10, .46, 3.1], curva: [[0, 0], [.10, .13], [.18, .22], [.26, .48], [.42, .62], [.95, 1.30]] },
  caida: { clip: 'Sword_Heavy_Combo', ini: 2.06, fin: 3.87, coste: 40, golpes: [g(2.62, 2.77, 2.3, 1.5, 34, 5, true)], libre: 3.02, salto: [.10, .42, .70, .98, 2.1], suelo: [2.74, 1.4, 0, 1.4], curva: [[0, 2.06], [.12, 2.18], [.42, 2.42], [.76, 2.50], [.91, 2.59], [1.0, 2.78], [1.34, 2.95], [1.95, 3.87]] },
  rojo: { clip: 'Sword_Dash', ini: 0, fin: 1.44, coste: 0, golpes: [g(.31, .50, 2, 1, 32, 6, true)], rojo: true, avance: [.25, .47, 2.8], curva: [[0, 0], [.34, .13], [.84, .22], [.98, .52], [1.32, .74], [2.0, 1.44]] },
  zarpazo: { clip: 'Sword_Dash', ini: 0, fin: 1.56, coste: 0, golpes: [g(.31, .50, 2.1, 1, 22, 5, true)], avance: [.10, .45, 3.6], curva: [[0, 0], [.55, .10], [.82, .22], [.96, .52], [1.28, .78], [1.90, 1.56]] },
  vendaval: { clip: 'Sword_Heavy_Combo', ini: 0, fin: 4.25, coste: 0, golpes: [g(.48, .62, 2.2, 1.3, 17, 2), g(1.13, 1.29, 2.2, 1.3, 17, 2), g(1.80, 1.97, 2.2, 1.5, 18, 2), g(2.59, 2.76, 2.4, 1.2, 32, 7, true)], avance: [.22, 2.65, 3.0], suelo: [2.66, 1.5, 0, 1.2], curva: [[0, 0], [.48, .24], [.75, .43], [.86, .64], [1.18, .88], [1.50, 1.08], [1.61, 1.30], [2.05, 1.56], [2.50, 1.76], [2.61, 1.98], [2.98, 2.34], [3.24, 2.53], [3.36, 2.78], [3.85, 3.0], [4.75, 4.25]] },

  // Kitsune, el jefe final. Juega con el compás: aguanta el gesto más de lo que se espera y entonces corta.
  danza: { clip: 'Sword_Regular_Combo', ini: 0, fin: 2.94, coste: 0, golpes: [g(.24, .36, 2, 1, 12, 1.5), g(.73, .87, 2, 1, 13, 1.5), g(1.53, 1.68, 2.1, 1.1, 21, 4.5, true)], avance: [.12, 1.56, 2.1], suelo: [1.63, 1.25, .6, .6], curva: [[0, 0], [.40, .11], [.56, .19], [.67, .38], [.88, .50], [1.06, .62], [1.20, .69], [1.31, .89], [1.72, 1.24], [2.16, 1.42], [2.38, 1.51], [2.50, 1.72], [2.90, 1.97], [3.60, 2.94]] },
  iai: { clip: 'Sword_Dash', ini: 0, fin: 1.56, coste: 0, golpes: [g(.31, .50, 2.1, .9, 22, 5.5, true)], avance: [.22, .47, 5], curva: [[0, 0], [.42, .13], [1.10, .21], [1.22, .52], [1.55, .78], [2.20, 1.56]] },
  coletazo: { clip: 'Marcial_Giratoria', ini: 0, fin: .90, coste: 0, golpes: [m('pie_l', .39, .50, 1.75, 1.5, 16, 5.5, true)], avance: [.05, .34, .9], curva: [[0, 0], [.34, .13], [.60, .30], [.68, .44], [.78, .53], [.96, .70], [1.30, .90]] },
  acecho: { clip: 'Sword_Heavy_Combo', ini: 2.06, fin: 3.87, coste: 0, lejos: 6.8, golpes: [g(2.62, 2.77, 2.1, 1.3, 24, 5, true)], salto: [.34, .76, 1.04, 1.32, 2.5], suelo: [2.74, 1.4, 0, 1.4], curva: [[0, 2.06], [.34, 2.18], [.76, 2.42], [1.10, 2.50], [1.25, 2.59], [1.34, 2.78], [1.72, 2.95], [2.45, 3.87]] },

  // Kurogane, el jefe de la explanada de la ciudad. Pesa: avisa claro, no se corta con golpes sueltos y castiga quedarse cerca.
  tenaza: { clip: 'Sword_Heavy_Combo', ini: 0, fin: 1.55, coste: 0, golpes: [g(.48, .62, 2.25, 1.4, 14, 2), g(1.13, 1.29, 2.25, 1.4, 18, 4.5, true)], avance: [.30, 1.25, 1.8], curva: [[0, 0], [.46, .26], [.72, .43], [.84, .64], [1.10, .86], [1.44, 1.08], [1.56, 1.30], [1.95, 1.42], [2.40, 1.55]] },
  martillo: { clip: 'Sword_Heavy_Combo', ini: 1.42, fin: 3.87, coste: 0, golpes: [g(1.80, 1.97, 2.25, 1.4, 14, 2), g(2.59, 2.76, 2.4, 1.2, 25, 7, true)], avance: [1.66, 2.65, 2.0], suelo: [2.66, 1.7, 0, 1.3], curva: [[0, 1.42], [.46, 1.62], [.74, 1.76], [.86, 1.98], [1.28, 2.34], [1.68, 2.53], [1.80, 2.78], [2.30, 3.0], [3.20, 3.87]] },
  ariete: { clip: 'Shield_Dash', ini: 0, fin: 1.10, coste: 0, golpes: [{ ...m('puno_l', .075, .34, 1.55, .85, 16, 7, true), recto: true }], avance: [.035, .34, 4.6], curva: [[0, 0], [.64, .035], [.74, .10], [1.08, .36], [1.50, .66], [2.05, 1.10]] },
  coz: { clip: 'Marcial_Frontal', ini: 0, fin: .68, coste: 0, golpes: [{ ...m('pie_l', .23, .33, 1.7, .75, 11, 7.5, true), recto: true }], avance: [.03, .24, .7], curva: [[0, 0], [.32, .13], [.48, .24], [.57, .34], [.76, .46], [1.10, .68]] },
  yunque: { clip: 'Sword_Heavy_Combo', ini: 2.06, fin: 3.87, coste: 0, golpes: [g(2.59, 2.76, 2.6, 1.3, 31, 8, true)], rojo: true, avance: [2.34, 2.65, 2.6], suelo: [2.66, 1.9, 0, 1.5], curva: [[0, 2.06], [.50, 2.32], [1.04, 2.52], [1.16, 2.78], [1.70, 3.0], [2.60, 3.87]] },
  // El Verdugo: martillo en llamas, garra y cuernos. Lento y durísimo; cada golpe se ve venir y ninguno conviene recibirlo. Solo sale en su duelo de prueba.
  ver_siega: { clip: 'Ver_Siega', ini: 0, fin: 1.90, coste: 0, golpes: [g(.44, .56, 2.3, 1.45, 16, 2.6), g(1.03, 1.18, 2.35, 1.45, 21, 5.5, true)], avance: [.33, 1.10, 2.0], curva: [[0, 0], [.44, .22], [.70, .32], [.84, .45], [.95, .60], [1.20, .82], [1.42, .95], [1.55, 1.13], [1.72, 1.26], [2.10, 1.52], [2.55, 1.90]] },
  ver_losa: { clip: 'Ver_Losa', ini: 0, fin: 1.30, coste: 0, golpes: [g(.46, .54, 2.3, .75, 30, 6, true)], avance: [.22, .50, 1.3], suelo: [.52, 1.55, 0, 1.3], curva: [[0, 0], [.42, .22], [.86, .36], [.97, .47], [1.04, .55], [1.50, .76], [1.85, .98], [2.25, 1.30]] },
  ver_garra: { clip: 'Ver_Garra', ini: 0, fin: 1.60, coste: 0, golpes: [m('puno_l', .30, .44, 1.75, 1.15, 13, 1.4), g(.85, .95, 2.2, .95, 23, 5, true)], avance: [.24, .88, 1.7], suelo: [.94, 1.45, -.05, .9], curva: [[0, 0], [.30, .15], [.50, .25], [.62, .42], [.80, .54], [1.10, .69], [1.24, .80], [1.35, .95], [1.75, 1.14], [2.25, 1.60]] },
  ver_cornada: { clip: 'Ver_Cornada', ini: 0, fin: 1.44, coste: 0, lejos: 5.6, golpes: [{ ...m('puno_l', .46, .74, 1.45, .95, 22, 8.5, true), recto: true }], avance: [.38, .64, 5.2], curva: [[0, 0], [.42, .22], [.86, .40], [.98, .46], [1.18, .62], [1.27, .74], [1.62, .93], [2.22, 1.44]] },
  ver_salto: { clip: 'Ver_Salto', ini: 0, fin: 1.70, coste: 0, lejos: 7, golpes: [g(.83, .93, 2.3, 1.4, 27, 6.5, true)], salto: [.38, .80, 1.06, 1.34, 2.3], suelo: [.90, 1.55, 0, 1.6], curva: [[0, 0], [.38, .16], [.80, .46], [1.12, .70], [1.27, .80], [1.36, .92], [1.86, 1.12], [2.60, 1.70]] },
  ver_juicio: { clip: 'Ver_Juicio', ini: 0, fin: 2.16, coste: 0, golpes: [g(1.12, 1.20, 2.5, 1.1, 32, 8, true), { ...g(1.20, 1.50, 5.4, .20, 20, 4, true), bajo: true, fuego: true }], rojo: true, avance: [.98, 1.18, 1.5], suelo: [1.18, 1.65, 0, 1.6], curva: [[0, 0], [.40, .28], [.78, .62], [1.24, .97], [1.34, 1.06], [1.42, 1.20], [1.86, 1.50], [2.30, 1.75], [3.0, 2.16]] },
  // Solo furioso
  ver_fragua: { clip: 'Ver_Fragua', ini: 0, fin: 2.50, coste: 0, golpes: [g(.45, .53, 2.2, .85, 17, 1.8), g(.93, 1.01, 2.2, .85, 17, 1.8), g(1.51, 1.59, 2.4, 1, 28, 7, true)], avance: [.34, 1.52, 2.6], suelo: [.50, 1.5, .1, .8], suelos: [[.98, 1.5, -.1, .8], [1.56, 1.6, 0, 1.5]], curva: [[0, 0], [.46, .27], [.66, .37], [.78, .50], [.92, .58], [1.16, .78], [1.32, .87], [1.43, .98], [1.56, 1.06], [1.88, 1.34], [2.08, 1.44], [2.19, 1.56], [2.62, 1.86], [3.30, 2.50]] },
  ver_molino: { clip: 'Ver_Molino', ini: 0, fin: 1.62, coste: 0, golpes: [g(.38, .56, 2.35, 2.6, 17, 1.6), g(.69, .88, 2.4, 2.6, 24, 6.5, true)], avance: [.30, .86, 3.2], curva: [[0, 0], [.40, .15], [.70, .28], [.79, .37], [.96, .57], [1.16, .68], [1.24, .78], [1.38, .92], [1.70, 1.08], [2.40, 1.62]] },
  ver_rugido: { clip: 'Ver_Rugido', ini: 0, fin: 1.62, coste: 0, lejos: 99, golpes: [{ ...g(.48, .62, 2.4, 3.2, 10, 9, true), bajo: true }], curva: [[0, 0], [.34, .20], [.70, .36], [.80, .52], [1.50, 1.05], [2.10, 1.62]] },
  // El especial (Ñ). Los lleva `dirige`: su daño llega todo junto al estallar, no con la hoja.
  ocaso: { clip: 'Sword_Dash', ini: 0, fin: .52, coste: 0, golpes: [g(.31, .50, 2, 1, 0, 0, true)], curva: [[0, 0], [.16, .12], [.90, .225], [.97, .34], [1.03, .52]] },
  cruce1: { clip: 'Sword_Dash', ini: .26, fin: .52, coste: 0, golpes: [g(.31, .50, 2, 1, 0, 0, true)], curva: [[0, .26], [.03, .34], [.09, .52]] },
  cruce2: { clip: 'Sword_Heavy_Combo', ini: .43, fin: .63, coste: 0, golpes: [g(.48, .62, 2, 1, 0, 0, true)], curva: [[0, .43], [.03, .50], [.09, .63]] },
  cruce3: { clip: 'Sword_Heavy_Combo', ini: 1.08, fin: 1.30, coste: 0, golpes: [g(1.13, 1.29, 2, 1, 0, 0, true)], curva: [[0, 1.08], [.03, 1.15], [.09, 1.30]] },
  cruce4: { clip: 'Sword_Heavy_Combo', ini: 1.75, fin: 1.98, coste: 0, golpes: [g(1.80, 1.97, 2, 1, 0, 0, true)], curva: [[0, 1.75], [.03, 1.82], [.09, 1.98]] },
  silencio: { clip: 'Sword_Dash', ini: .26, fin: 1.44, coste: 0, golpes: [g(.31, .50, 2, 1, 0, 0, true)], libre: 1.02, curva: [[0, .26], [.05, .37], [.13, .52], [.75, .80], [1.25, 1.05], [1.70, 1.44]] },
  luna: { clip: 'Sword_Heavy_Combo', ini: 1.42, fin: 2.12, coste: 0, golpes: [g(1.80, 1.97, 2.4, 2.2, 28, 6, true)], rojo: true, avance: [1.70, 1.95, 2.2], curva: [[0, 1.42], [.42, 1.60], [.96, 1.75], [1.09, 1.98], [1.40, 2.04], [1.95, 2.12]] },

  // Rai, el caballero: espada ancha a la derecha y el escudo pegando con la izquierda (las animaciones están en rai-golpes.ts). Llega más lejos y pesa más que el guerrero, pero tarda más.
  rai_tajo: { clip: 'Rai_Tajo', ini: 0, fin: .72, coste: 8, golpes: [g(.21, .33, 2.0, 1.25, 13, 2.3)], enlace: .42, sigue: { arma: 'rai_siega', ligero: 'rai_reves', fuerte: 'rai_mandoble', puno: 'rai_embate', pie: 'rai_patada', tecnica: 'rai_vuelo' }, libre: .52, avance: [.08, .28, .55], curva: [[0, 0], [.17, .13], [.24, .20], [.32, .33], [.45, .44], [.70, .72]] },
  rai_reves: { clip: 'Rai_Reves', ini: 0, fin: .74, coste: 8, golpes: [g(.20, .33, 2.0, 1.35, 14, 2.3)], enlace: .44, sigue: { arma: 'rai_siega', ligero: 'rai_estocada', fuerte: 'rai_mandoble', puno: 'rai_canto', pie: 'rai_circular', tecnica: 'rai_vuelo' }, libre: .54, avance: [.08, .28, .5], curva: [[0, 0], [.17, .12], [.24, .19], [.32, .33], [.46, .45], [.72, .74]] },
  rai_estocada: { clip: 'Rai_Estocada', ini: 0, fin: .92, coste: 11, golpes: [{ ...g(.27, .40, 2.35, .7, 24, 4.5, true), recto: true }], enlace: .66, sigue: { arma: 'rai_torbellino', puno: 'rai_alzada', tecnica: 'rai_vuelo' }, libre: .78, avance: [.14, .32, 1.1], curva: [[0, 0], [.24, .17], [.31, .25], [.36, .36], [.54, .46], [.92, .92]] },
  rai_mandoble: { clip: 'Rai_Mandoble', ini: 0, fin: 1, coste: 14, golpes: [g(.36, .50, 2.2, 1.0, 27, 2.8)], enlace: .66, sigue: { arma: 'rai_siega', fuerte: 'rai_molino', ligero: 'rai_reves', puno: 'rai_alzada' }, libre: .70, avance: [.18, .42, .8], curva: [[0, 0], [.30, .24], [.40, .35], [.48, .50], [.66, .62], [1.02, 1]] },
  rai_molino: { clip: 'Rai_Molino', ini: 0, fin: .96, coste: 14, golpes: [g(.31, .48, 2.2, 1.9, 28, 3)], enlace: .62, sigue: { fuerte: 'rai_sentencia', puno: 'rai_yunque' }, libre: .68, avance: [.12, .40, .8], curva: [[0, 0], [.19, .13], [.32, .29], [.41, .47], [.56, .60], [.94, .96]] },
  rai_sentencia: { clip: 'Rai_Sentencia', ini: 0, fin: 1.56, coste: 20, golpes: [m('escudo', .20, .32, 1.6, 1.0, 18, 1.2), g(.73, .85, 2.3, 1.2, 46, 6.5, true)], libre: 1.20, avance: [.10, .76, 1.3], suelo: [.84, 1.65, 0, 1.15], curva: [[0, 0], [.20, .14], [.28, .22], [.35, .34], [.62, .56], [.83, .71], [.92, .86], [1.24, 1.02], [1.78, 1.56]] },
  rai_lanza: { clip: 'Rai_Estocada', ini: 0, fin: .92, coste: 16, golpes: [{ ...g(.25, .42, 2.4, .8, 31, 5.5, true), recto: true }], libre: .66, avance: [.05, .36, 3.4], curva: [[0, 0], [.10, .15], [.22, .23], [.31, .40], [.56, .52], [.98, .92]] },
  // El escudo: de frente, del revés, hacia arriba y de canto contra el suelo.
  rai_embate: { clip: 'Rai_Embate', ini: 0, fin: .62, coste: 6, golpes: [{ ...m('escudo', .17, .28, 1.5, .95, 11, 3.2), recto: true }], enlace: .36, sigue: { arma: 'rai_siega', puno: 'rai_canto', ligero: 'rai_tajo', fuerte: 'rai_mandoble', pie: 'rai_patada', tecnica: 'rai_vuelo' }, libre: .46, avance: [.06, .22, .55], curva: [[0, 0], [.13, .10], [.18, .18], [.25, .27], [.36, .38], [.58, .62]] },
  rai_canto: { clip: 'Rai_Canto', ini: 0, fin: .70, coste: 6, golpes: [m('escudo', .19, .32, 1.6, 1.35, 13, 3)], enlace: .42, sigue: { arma: 'rai_siega', puno: 'rai_alzada', ligero: 'rai_tajo', fuerte: 'rai_mandoble', pie: 'rai_circular', tecnica: 'rai_vuelo' }, libre: .52, avance: [.08, .27, .45], curva: [[0, 0], [.15, .12], [.22, .20], [.29, .32], [.42, .44], [.66, .70]] },
  rai_alzada: { clip: 'Rai_Alzada', ini: 0, fin: .80, coste: 8, golpes: [m('escudo', .22, .35, 1.5, .95, 17, 2.4)], enlace: .48, sigue: { arma: 'rai_siega', puno: 'rai_yunque', ligero: 'rai_estocada', fuerte: 'rai_mandoble', tecnica: 'rai_vuelo' }, libre: .58, avance: [.12, .30, .45], curva: [[0, 0], [.18, .14], [.26, .24], [.33, .36], [.48, .50], [.76, .80]] },
  rai_yunque: { clip: 'Rai_Yunque', ini: 0, fin: 1.12, coste: 14, golpes: [m('escudo', .36, .47, 1.75, 1.2, 32, 5.5, true)], libre: .84, avance: [.14, .42, .7], suelo: [.455, .95, .05, .85], curva: [[0, 0], [.26, .22], [.40, .345], [.47, .47], [.70, .62], [1.18, 1.12]] },
  rai_patada: { clip: 'Rai_Patada', ini: 0, fin: .78, coste: 8, golpes: [{ ...m('pie_r', .27, .38, 1.65, .75, 15, 5.2), recto: true }], enlace: .50, sigue: { arma: 'rai_siega', pie: 'rai_circular', ligero: 'rai_reves', fuerte: 'rai_mandoble', puno: 'rai_embate', tecnica: 'rai_vuelo' }, libre: .60, avance: [.05, .28, .55], curva: [[0, 0], [.14, .19], [.25, .26], [.33, .39], [.48, .52], [.70, .78]] },
  rai_circular: { clip: 'Rai_Circular', ini: 0, fin: .84, coste: 10, golpes: [m('pie_r', .30, .42, 1.7, 1.2, 20, 4, true)], enlace: .56, sigue: { arma: 'rai_siega', puno: 'rai_alzada', tecnica: 'rai_vuelo' }, libre: .64, avance: [.06, .30, .5], curva: [[0, 0], [.18, .14], [.28, .25], [.36, .40], [.52, .55], [.80, .84]] },
  rai_siega: { clip: 'Rai_Siega', ini: 0, fin: .86, coste: 13, golpes: [{ ...g(.23, .36, 2.1, 1.4, 21, 2.4, true), bajo: true }], enlace: .58, sigue: { arma: 'rai_torbellino', ligero: 'rai_reves', fuerte: 'rai_mandoble', puno: 'rai_alzada', tecnica: 'rai_vuelo' }, libre: .64, avance: [.08, .30, .5], curva: [[0, 0], [.19, .15], [.27, .23], [.35, .36], [.52, .52], [.82, .86]] },
  rai_torbellino: { clip: 'Rai_Torbellino', ini: 0, fin: 1.30, coste: 26, golpes: [m('escudo', .24, .42, 1.7, 2.4, 11, 1.2), g(.52, .70, 2.2, Math.PI, 24, 6, true)], libre: .98, avance: [.16, .62, 1.3], brinco: [.30, .80], curva: [[0, 0], [.20, .15], [.28, .23], [.35, .34], [.50, .46], [.62, .69], [.86, .90], [1.26, 1.30]] },
  rai_vuelo: { clip: 'Rai_Vuelo', ini: 0, fin: 1.14, coste: 22, golpes: [m('escudo', .24, .38, 1.55, .95, 29, 4, true)], libre: .90, avance: [.12, .32, .8], brinco: [.30, .74], curva: [[0, 0], [.19, .15], [.27, .23], [.35, .37], [.56, .56], [.78, .76], [1.14, 1.14]] },
  rai_carga: { clip: 'Rai_Carga', ini: 0, fin: 1.06, coste: 20, golpes: [{ ...m('escudo', .16, .52, 1.65, .95, 30, 8, true), recto: true }], libre: .78, avance: [.08, .50, 4.4], curva: [[0, 0], [.18, .145], [.46, .50], [.62, .64], [1.02, 1.06]] },
  rai_caida: { clip: 'Rai_Caida', ini: 0, fin: 1.80, coste: 40, golpes: [m('escudo', .82, .97, 1.9, 1.5, 36, 5.5, true)], libre: 1.30, salto: [.12, .46, .74, 1.02, 2.2], suelo: [.945, .95, .05, 1.45], curva: [[0, 0], [.12, .14], [.46, .46], [.80, .70], [.95, .82], [1.04, .96], [1.36, 1.16], [1.95, 1.80]] },
  rai_remate1: { clip: 'Rai_Alzada', ini: 0, fin: .42, coste: 0, golpes: [m('escudo', .22, .35, 2.6, 3, 0, 0, true)], curva: [[0, 0], [.13, .12], [.21, .24], [.30, .36], [.40, .42]] },
  rai_remate2: { clip: 'Rai_Mandoble', ini: 0, fin: 1, coste: 0, golpes: [g(.36, .50, 2.6, 3, 0, 0, true)], libre: .78, avance: [.18, .42, .35], curva: [[0, 0], [.20, .24], [.28, .36], [.34, .50], [.62, .62], [1.10, 1]] },
  // Su especial, «Carga del Águila»: planta el escudo, arrolla a cada rival con las alas abiertas, se eleva y cae.
  rai_alas: { clip: 'Rai_Alas', ini: 0, fin: 1.10, coste: 0, golpes: [g(.55, .75, 1, 1, 0, 0, true)], curva: [[0, 0], [.54, .50], [.68, .78], [1.10, 1.10]] },
  rai_ariete: { clip: 'Rai_Carga', ini: .12, fin: .52, coste: 0, golpes: [{ ...m('escudo', .16, .50, 2, 1, 0, 0, true), recto: true }], curva: [[0, .12], [.18, .50], [.30, .52]] },
  rai_aguila: { clip: 'Rai_Caida', ini: .14, fin: 1.80, coste: 0, golpes: [m('escudo', .82, .97, 2, 1, 0, 0, true)], libre: 1.42, curva: [[0, .14], [.36, .46], [.66, .70], [.78, .82], [.86, .96], [1.22, 1.16], [1.80, 1.80]] },

  // Xiake, el espadachín errante (las animaciones están en xiake-golpes.ts). Ligero: corta antes que los otros dos y se recoge antes, pero cada golpe duele menos.
  xia_nube: { clip: 'Xia_Nube', ini: 0, fin: .72, coste: 7, golpes: [g(.20, .33, 2.0, 1.2, 12, 2)], enlace: .40, sigue: { arma: 'xia_junco', ligero: 'xia_rio', fuerte: 'xia_luna', puno: 'xia_palma', pie: 'xia_grulla', tecnica: 'xia_escalera' }, libre: .48, avance: [.08, .28, .6], curva: [[0, 0], [.15, .13], [.21, .20], [.29, .33], [.41, .44], [.62, .72]] },
  xia_rio: { clip: 'Xia_Rio', ini: 0, fin: .74, coste: 7, golpes: [g(.195, .33, 2.05, 1.4, 13, 2)], enlace: .42, sigue: { arma: 'xia_junco', ligero: 'xia_garza', fuerte: 'xia_luna', puno: 'xia_manga', pie: 'xia_abanico', tecnica: 'xia_escalera' }, libre: .50, avance: [.08, .28, .5], curva: [[0, 0], [.15, .12], [.21, .19], [.29, .33], [.42, .45], [.64, .74]] },
  xia_garza: { clip: 'Xia_Garza', ini: 0, fin: .92, coste: 11, golpes: [{ ...g(.27, .40, 2.35, .7, 24, 4.5, true), recto: true }], enlace: .64, sigue: { arma: 'xia_rafaga', puno: 'xia_marea', tecnica: 'xia_escalera' }, libre: .74, avance: [.14, .32, 1.2], curva: [[0, 0], [.24, .17], [.30, .25], [.35, .36], [.52, .46], [.88, .92]] },
  xia_luna: { clip: 'Xia_Luna', ini: 0, fin: 1, coste: 13, golpes: [g(.37, .49, 2.15, 1.3, 25, 2.6)], enlace: .66, sigue: { arma: 'xia_junco', fuerte: 'xia_remolino', ligero: 'xia_rio', puno: 'xia_marea' }, libre: .70, avance: [.20, .42, .8], curva: [[0, 0], [.27, .22], [.38, .36], [.46, .49], [.62, .62], [.96, 1]] },
  xia_remolino: { clip: 'Xia_Remolino', ini: 0, fin: .96, coste: 13, golpes: [g(.30, .48, 2.15, 2.0, 26, 2.8)], enlace: .62, sigue: { fuerte: 'xia_cascada', puno: 'xia_marea', pie: 'xia_abanico' }, libre: .66, avance: [.12, .40, .8], curva: [[0, 0], [.18, .12], [.30, .28], [.39, .47], [.53, .60], [.88, .96]] },
  xia_cascada: { clip: 'Xia_Cascada', ini: 0, fin: 1.50, coste: 20, golpes: [g(.20, .33, 2.0, 1.1, 17, 1.2), g(.72, .84, 2.3, 1.2, 43, 6.5, true)], libre: 1.14, avance: [.10, .76, 1.3], brinco: [.26, .77], suelo: [.835, 1.6, 0, 1.15], curva: [[0, 0], [.19, .15], [.27, .22], [.34, .34], [.60, .56], [.78, .71], [.87, .85], [1.18, 1.02], [1.66, 1.50]] },
  xia_rafaga: { clip: 'Xia_Rafaga', ini: 0, fin: 1.04, coste: 15, golpes: [g(.24, .37, 2.2, 1.2, 29, 5.5, true)], libre: .68, avance: [.04, .36, 3.7], curva: [[0, 0], [.13, .12], [.22, .23], [.31, .37], [.54, .54], [1.0, 1.04]] },
  // La J: el junco se dobla y corta los tobillos. Repetida, sale en ráfaga.
  xia_junco: { clip: 'Xia_Junco', ini: 0, fin: .86, coste: 12, golpes: [{ ...g(.22, .36, 2.05, 1.4, 19, 2.4, true), bajo: true }], enlace: .56, sigue: { arma: 'xia_rafaga', ligero: 'xia_nube', fuerte: 'xia_luna', puno: 'xia_manga', pie: 'xia_abanico', tecnica: 'xia_escalera' }, libre: .62, avance: [.08, .30, .5], curva: [[0, 0], [.18, .15], [.25, .22], [.33, .36], [.48, .50], [.78, .86]] },

  xia_palma: { clip: 'Xia_Palma', ini: 0, fin: .62, coste: 4, golpes: [{ ...m('puno_l', .17, .28, 1.4, .85, 9, 2), recto: true }], enlace: .35, sigue: { arma: 'xia_junco', puno: 'xia_manga', ligero: 'xia_nube', fuerte: 'xia_luna', pie: 'xia_grulla', tecnica: 'xia_escalera' }, libre: .44, avance: [.05, .22, .5], curva: [[0, 0], [.11, .10], [.16, .19], [.23, .29], [.34, .42], [.52, .62]] },
  xia_manga: { clip: 'Xia_Manga', ini: 0, fin: .72, coste: 5, golpes: [m('puno_r', .20, .34, 1.4, 1.2, 11, 1.8)], enlace: .41, sigue: { arma: 'xia_junco', puno: 'xia_marea', ligero: 'xia_nube', fuerte: 'xia_luna', pie: 'xia_abanico', tecnica: 'xia_escalera' }, libre: .50, avance: [.08, .28, .4], curva: [[0, 0], [.13, .12], [.19, .21], [.27, .35], [.39, .48], [.58, .72]] },
  xia_marea: { clip: 'Xia_Marea', ini: 0, fin: .98, coste: 11, golpes: [{ ...m('puno_l', .31, .45, 1.65, 1.1, 27, 7.5, true), recto: true }], enlace: .66, sigue: { arma: 'xia_rafaga' }, libre: .74, avance: [.18, .38, .9], curva: [[0, 0], [.22, .20], [.29, .31], [.36, .44], [.56, .60], [.90, .98]] },
  xia_grulla: { clip: 'Xia_Grulla', ini: 0, fin: .70, coste: 7, golpes: [{ ...m('pie_l', .21, .33, 1.75, .7, 13, 3.6), recto: true }], enlace: .44, sigue: { arma: 'xia_junco', pie: 'xia_abanico', puno: 'xia_manga', tecnica: 'xia_escalera', ligero: 'xia_nube', fuerte: 'xia_luna' }, libre: .52, avance: [.03, .24, .5], curva: [[0, 0], [.14, .13], [.20, .23], [.29, .34], [.42, .47], [.62, .70]] },
  xia_abanico: { clip: 'Xia_Abanico', ini: 0, fin: .80, coste: 10, golpes: [m('pie_r', .24, .40, 1.7, 1.3, 22, 4, true)], enlace: .54, sigue: { arma: 'xia_junco', puno: 'xia_marea', tecnica: 'xia_escalera' }, libre: .62, avance: [.05, .28, .5], curva: [[0, 0], [.16, .13], [.25, .24], [.33, .39], [.48, .53], [.72, .80]] },
  xia_escalera: { clip: 'Xia_Escalera', ini: 0, fin: 1.12, coste: 22, golpes: [{ ...m('pie_l', .26, .36, 1.6, .85, 12, 1), recto: true }, { ...m('pie_r', .42, .55, 1.75, .95, 23, 6, true), recto: true }], libre: .88, avance: [.14, .46, 1.4], brinco: [.25, .76], curva: [[0, 0], [.18, .14], [.27, .24], [.33, .35], [.46, .41], [.53, .55], [.74, .75], [1.10, 1.12]] },
  xia_vuelo: { clip: 'Marcial_Voladora', ini: 0, fin: 1.10, coste: 20, golpes: [{ ...m('pie_r', .30, .54, 1.7, .9, 30, 7, true), recto: true }], libre: .82, avance: [.06, .50, 3.8], brinco: [.14, .72], curva: [[0, 0], [.13, .11], [.24, .23], [.30, .36], [.46, .52], [.60, .66], [.74, .78], [1.02, 1.10]] },
  xia_meteoro: { clip: 'Xia_Meteoro', ini: 0, fin: 1.70, coste: 40, golpes: [g(.78, .92, 1.95, 1.6, 34, 5.5, true)], libre: 1.24, salto: [.12, .46, .74, 1.02, 2.4], suelo: [.895, .85, 0, 1.4], curva: [[0, 0], [.12, .14], [.46, .46], [.80, .68], [.95, .78], [1.03, .91], [1.36, 1.12], [1.88, 1.70]] },
  xia_remate1: { clip: 'Xia_Nube', ini: 0, fin: .44, coste: 0, golpes: [g(.20, .33, 2.6, 3, 0, 0, true)], curva: [[0, 0], [.13, .12], [.21, .19], [.29, .34], [.40, .44]] },
  xia_remate2: { clip: 'Xia_Remolino', ini: 0, fin: .96, coste: 0, golpes: [g(.30, .48, 2.6, 3, 0, 0, true)], libre: .74, avance: [.12, .40, .5], curva: [[0, 0], [.14, .14], [.24, .28], [.33, .47], [.58, .60], [1.02, .96]] },
  // Su especial: invoca, manda las espadas con dos dedos y deja caer la grande.
  xia_invoca: { clip: 'Xia_Invoca', ini: 0, fin: 1.10, coste: 0, golpes: [g(.60, .75, 1, 1, 0, 0, true)], curva: [[0, 0], [.24, .24], [.60, .54], [.75, .80], [1.10, 1.10]] },
  xia_ordena1: { clip: 'Xia_Ordena', ini: 0, fin: .22, coste: 0, golpes: [g(.05, .15, 1, 1, 0, 0, true)], curva: [[0, 0], [.07, .10], [.20, .22]] },
  xia_ordena2: { clip: 'Xia_Ordena', ini: .28, fin: .50, coste: 0, golpes: [g(.35, .45, 1, 1, 0, 0, true)], curva: [[0, .28], [.07, .40], [.20, .50]] },
  xia_sentencia: { clip: 'Xia_Sentencia', ini: 0, fin: 1.75, coste: 0, golpes: [g(.55, .70, 1, 1, 0, 0, true)], libre: 1.40, curva: [[0, 0], [.20, .22], [.66, .52], [.78, .64], [.88, .72], [1.30, 1.15], [1.90, 1.75]] },

  // Ronin, el errante (las animaciones están en errante-golpes.ts). Katana a dos manos: lento de armar, largo y pesado. Los golpes de cuerpo empujan más que hieren.
  err_kesa: { clip: 'Err_Kesa', ini: 0, fin: .78, coste: 7, golpes: [g(.2, .34, 2.1, 1.2, 14, 2.6)], enlace: .45, sigue: { arma: 'err_raiz', ligero: 'err_alza', fuerte: 'err_monte', puno: 'err_pomo', pie: 'err_empellon', tecnica: 'err_barre' }, libre: .54, avance: [.08, .3, .55], curva: [[0, 0], [.155, .13], [.215, .2], [.295, .34], [.42, .47], [.65, .78]] },
  err_alza: { clip: 'Err_Alza', ini: 0, fin: .82, coste: 8, golpes: [g(.2, .34, 2.1, 1.3, 14, 2.6)], enlace: .47, sigue: { arma: 'err_raiz', ligero: 'err_horizonte', fuerte: 'err_monte', puno: 'err_hombro', pie: 'err_hacha', tecnica: 'err_barre' }, libre: .56, avance: [.08, .3, .5], curva: [[0, 0], [.155, .13], [.215, .2], [.295, .34], [.43, .48], [.68, .82]] },
  err_horizonte: { clip: 'Err_Horizonte', ini: 0, fin: .98, coste: 12, golpes: [g(.2, .34, 2.25, 1.6, 25, 4.8, true)], enlace: .62, sigue: { arma: 'err_iai', fuerte: 'err_golondrina', puno: 'err_rechazo' }, libre: .72, avance: [.1, .32, .9], curva: [[0, 0], [.22, .13], [.29, .2], [.37, .34], [.56, .52], [.94, .98]] },
  err_golondrina: { clip: 'Err_Golondrina', ini: 0, fin: 1.04, coste: 20, golpes: [g(.24, .31, 2.2, 1.3, 17, 1.2), g(.45, .52, 2.3, 1.4, 29, 5.6, true)], libre: .8, avance: [.12, .5, 1.2], curva: [[0, 0], [.2, .16], [.27, .23], [.34, .33], [.47, .44], [.55, .54], [.74, .68], [1.1, 1.04]] },
  err_monte: { clip: 'Err_Monte', ini: 0, fin: 1.04, coste: 14, golpes: [g(.35, .49, 2.3, 1.1, 29, 3)], enlace: .7, sigue: { arma: 'err_raiz', fuerte: 'err_molino', ligero: 'err_alza', puno: 'err_rechazo' }, libre: .74, avance: [.18, .42, .8], curva: [[0, 0], [.29, .22], [.39, .34], [.47, .49], [.66, .66], [1, 1.04]] },
  err_molino: { clip: 'Err_Molino', ini: 0, fin: 1.02, coste: 14, golpes: [g(.34, .5, 2.3, 1.9, 30, 3)], enlace: .68, sigue: { fuerte: 'err_derrumbe', puno: 'err_rechazo', pie: 'err_hacha' }, libre: .72, avance: [.14, .42, .8], curva: [[0, 0], [.22, .16], [.35, .32], [.44, .5], [.58, .62], [.96, 1.02]] },
  err_derrumbe: { clip: 'Err_Derrumbe', ini: 0, fin: 1.44, coste: 22, golpes: [g(.59, .75, 2.4, 1.2, 54, 7, true)], libre: 1.06, avance: [.16, .7, 1.6], brinco: [.28, .69], suelo: [.75, 1.7, 0, 1.3], curva: [[0, 0], [.22, .16], [.38, .32], [.68, .58], [.78, .755], [1.12, .92], [1.62, 1.44]] },
  err_iai: { clip: 'Err_Iai', ini: 0, fin: 1.06, coste: 16, golpes: [g(.22, .36, 2.35, 1.3, 33, 5.8, true)], libre: .72, avance: [.04, .35, 3.5], curva: [[0, 0], [.14, .11], [.23, .21], [.32, .36], [.58, .56], [1.04, 1.06]] },
  err_raiz: { clip: 'Err_Raiz', ini: 0, fin: .88, coste: 13, golpes: [{ ...g(.23, .38, 2.15, 1.4, 22, 2.6, true), bajo: true }], enlace: .58, sigue: { arma: 'err_iai', ligero: 'err_kesa', fuerte: 'err_monte', puno: 'err_hombro', pie: 'err_hacha', tecnica: 'err_barre' }, libre: .64, avance: [.08, .32, .5], curva: [[0, 0], [.2, .16], [.27, .23], [.35, .38], [.5, .52], [.82, .88]] },
  err_pomo: { clip: 'Err_Pomo', ini: 0, fin: .64, coste: 5, golpes: [{ ...m('puno_r', .11, .21, 1.4, .85, 10, 2.6), recto: true }], enlace: .36, sigue: { arma: 'err_raiz', puno: 'err_hombro', ligero: 'err_kesa', fuerte: 'err_monte', pie: 'err_empellon', tecnica: 'err_barre' }, libre: .45, avance: [.05, .22, .5], curva: [[0, 0], [.1, .07], [.17, .14], [.24, .21], [.36, .42], [.56, .64]] },
  err_hombro: { clip: 'Err_Hombro', ini: 0, fin: .78, coste: 6, golpes: [{ ...m('puno_l', .19, .36, 1.4, 1, 13, 3.4), recto: true }], enlace: .45, sigue: { arma: 'err_raiz', puno: 'err_rechazo', ligero: 'err_kesa', fuerte: 'err_monte', pie: 'err_hacha', tecnica: 'err_barre' }, libre: .54, avance: [.08, .32, .7], curva: [[0, 0], [.14, .12], [.21, .2], [.31, .36], [.44, .5], [.66, .78]] },
  err_rechazo: { clip: 'Err_Rechazo', ini: 0, fin: .98, coste: 12, golpes: [{ ...m('puno_r', .27, .38, 1.65, 1, 28, 8, true), recto: true }], enlace: .66, sigue: { arma: 'err_iai' }, libre: .74, avance: [.18, .38, 1], curva: [[0, 0], [.22, .18], [.3, .28], [.37, .38], [.57, .58], [.9, .98]] },
  err_empellon: { clip: 'Err_Empellon', ini: 0, fin: .68, coste: 8, golpes: [{ ...m('pie_l', .23, .33, 1.7, .75, 14, 4.2), recto: true }], enlace: .45, sigue: { arma: 'err_raiz', pie: 'err_hacha', puno: 'err_hombro', ligero: 'err_kesa', fuerte: 'err_monte', tecnica: 'err_barre' }, libre: .53, avance: [.04, .26, .5], curva: [[0, 0], [.15, .13], [.22, .26], [.31, .34], [.43, .46], [.61, .68]] },
  err_hacha: { clip: 'Err_Hacha', ini: 0, fin: .96, coste: 12, golpes: [m('pie_r', .36, .45, 1.7, .9, 26, 4.2, true)], enlace: .64, sigue: { arma: 'err_raiz', puno: 'err_rechazo', tecnica: 'err_barre' }, libre: .72, avance: [.08, .4, .6], curva: [[0, 0], [.22, .18], [.36, .34], [.43, .45], [.58, .6], [.88, .96]] },
  err_barre: { clip: 'Err_Barre', ini: 0, fin: .9, coste: 18, golpes: [{ ...m('pie_r', .255, .48, 1.75, 3.142, 24, 3.4, true), bajo: true }], enlace: .62, sigue: { fuerte: 'err_derrumbe' }, libre: .68, avance: [.06, .26, .4], curva: [[0, 0], [.18, .13], [.28, .22], [.36, .37], [.48, .51], [.64, .65], [.86, .9]] },
  err_embate: { clip: 'Err_Embate', ini: 0, fin: 1.04, coste: 18, golpes: [{ ...m('puno_l', .27, .4, 1.65, 1, 30, 8, true), recto: true }], libre: .76, avance: [.04, .38, 3.6], curva: [[0, 0], [.14, .12], [.24, .25], [.33, .4], [.56, .56], [.98, 1.04]] },
  err_caida: { clip: 'Err_Caida', ini: 0, fin: 1.7, coste: 40, golpes: [g(.78, .92, 2.05, 1.6, 38, 6, true)], libre: 1.24, salto: [.12, .46, .74, 1.02, 2.2], suelo: [.9, 1.1, 0, 1.5], curva: [[0, 0], [.12, .14], [.46, .46], [.8, .68], [.95, .78], [1.03, .91], [1.36, 1.12], [1.88, 1.7]] },
  err_remate1: { clip: 'Err_Kesa', ini: 0, fin: .47, coste: 0, golpes: [g(.2, .34, 2.6, 3, 0, 0, true)], curva: [[0, 0], [.14, .12], [.22, .19], [.3, .35], [.42, .47]] },
  err_remate2: { clip: 'Err_Molino', ini: 0, fin: 1.02, coste: 0, golpes: [g(.34, .5, 2.6, 3, 0, 0, true)], libre: .78, avance: [.14, .42, .5], curva: [[0, 0], [.15, .16], [.26, .32], [.35, .5], [.6, .62], [1.06, 1.02]] },
  // Lluvia de Meteoros: se arrodilla ante el cielo, señala a cada uno y el último cae con su tajo.
  err_vela: { clip: 'Err_Vela', ini: 0, fin: 1.1, coste: 0, golpes: [g(.6, .75, 1, 1, 0, 0, true)], curva: [[0, 0], [.24, .24], [.6, .54], [.75, .8], [1.1, 1.1]] },
  err_llama1: { clip: 'Err_Llama', ini: 0, fin: .22, coste: 0, golpes: [g(.05, .15, 1, 1, 0, 0, true)], curva: [[0, 0], [.08, .1], [.22, .22]] },
  err_llama2: { clip: 'Err_Llama', ini: .32, fin: .54, coste: 0, golpes: [g(.37, .47, 1, 1, 0, 0, true)], curva: [[0, .32], [.08, .42], [.22, .54]] },
  err_sentencia: { clip: 'Err_Sentencia', ini: 0, fin: 1.75, coste: 0, golpes: [g(.6, .73, 1, 1, 0, 0, true)], libre: 1.4, curva: [[0, 0], [.22, .22], [.66, .54], [.78, .66], [.88, .74], [1.3, 1.15], [1.9, 1.75]] },

  // Ren (las animaciones están en ren-golpes.ts). Dos hojas cortas: hay que pegarse al rival, a cambio de ser el más rápido.
  ren_colmillo: { clip: 'Ren_Colmillo', ini: 0, fin: .9, coste: 6, golpes: [g(.2, .33, 1.8, 1.2, 12, 1.8)], enlace: .38, sigue: { arma: 'ren_siega', ligero: 'ren_garra', fuerte: 'ren_doble', puno: 'ren_pomo', pie: 'ren_patada', tecnica: 'ren_tornado' }, libre: .46, avance: [.08, .28, .7], curva: [[0, 0], [.15, .13], [.21, .2], [.29, .33], [.41, .44], [.6, .66], [.86, .9]] },
  ren_garra: { clip: 'Ren_Garra', ini: 0, fin: .92, coste: 6, golpes: [{ ...g(.18, .33, 1.8, 1.4, 12, 1.8), hoja: 'izq' }], enlace: .39, sigue: { arma: 'ren_siega', ligero: 'ren_rueca', fuerte: 'ren_doble', puno: 'ren_codo', pie: 'ren_talon', tecnica: 'ren_tornado' }, libre: .47, avance: [.08, .28, .6], curva: [[0, 0], [.14, .12], [.2, .19], [.28, .33], [.4, .45], [.6, .68], [.88, .92]] },
  ren_rueca: { clip: 'Ren_Rueca', ini: 0, fin: 1.1, coste: 8, golpes: [g(.11, .2, 1.85, 1.2, 6, .4), { ...g(.24, .32, 1.85, 1.2, 6, .4), hoja: 'izq' }, g(.42, .52, 1.9, 1.4, 7, 1.6)], enlace: .59, sigue: { arma: 'ren_siega', ligero: 'ren_tijera', fuerte: 'ren_peonza', puno: 'ren_codo', pie: 'ren_talon', tecnica: 'ren_tornado' }, libre: .66, avance: [.08, .46, 1], curva: [[0, 0], [.11, .1], [.15, .2], [.21, .235], [.26, .325], [.35, .41], [.41, .52], [.55, .64], [.79, .88], [1.03, 1.1]] },
  ren_tijera: { clip: 'Ren_Tijera', ini: 0, fin: 1.08, coste: 11, golpes: [{ ...g(.27, .33, 2, .8, 11, .8), recto: true, hoja: 'dos' }, { ...g(.34, .41, 1.95, 1.3, 16, 4.8, true), hoja: 'dos' }], enlace: .6, sigue: { arma: 'ren_sombra', fuerte: 'ren_ascenso', puno: 'ren_quiebro', tecnica: 'ren_tornado' }, libre: .7, avance: [.16, .33, 1.4], curva: [[0, 0], [.22, .18], [.29, .26], [.36, .42], [.52, .52], [.78, .78], [1.06, 1.08]] },
  ren_doble: { clip: 'Ren_Doble', ini: 0, fin: 1.12, coste: 13, golpes: [{ ...g(.37, .49, 1.95, 1.1, 26, 2.6), hoja: 'dos' }], enlace: .65, sigue: { arma: 'ren_siega', fuerte: 'ren_peonza', ligero: 'ren_garra', puno: 'ren_quiebro' }, libre: .69, avance: [.2, .42, .9], curva: [[0, 0], [.26, .22], [.37, .36], [.45, .49], [.61, .63], [.84, .88], [1.08, 1.12]] },
  ren_peonza: { clip: 'Ren_Peonza', ini: 0, fin: 1.12, coste: 13, golpes: [{ ...g(.25, .345, 1.95, 2.2, 13, .8), hoja: 'izq' }, g(.40, .54, 1.95, 2.2, 15, 2.6)], enlace: .62, sigue: { fuerte: 'ren_guillotina', puno: 'ren_quiebro', pie: 'ren_talon' }, libre: .68, avance: [.1, .46, .9], curva: [[0, 0], [.18, .14], [.25, .25], [.31, .345], [.365, .385], [.435, .54], [.56, .64], [.8, .88], [1.04, 1.12]] },
  ren_guillotina: { clip: 'Ren_Guillotina', ini: 0, fin: 1.54, coste: 20, golpes: [{ ...g(.2, .33, 1.85, 1.1, 15, 1.2), hoja: 'dos' }, { ...g(.72, .84, 2.1, 1.2, 44, 6.2, true), hoja: 'dos' }], libre: 1.14, avance: [.1, .76, 1.5], brinco: [.26, .77], suelo: [.835, 1, 0, 1.05], curva: [[0, 0], [.19, .15], [.27, .22], [.34, .34], [.6, .56], [.78, .71], [.87, .85], [1.18, 1.02], [1.7, 1.54]] },
  ren_ascenso: { clip: 'Ren_Ascenso', ini: 0, fin: 1.22, coste: 19, golpes: [{ ...g(.24, .34, 1.8, 1.3, 13, 1), hoja: 'izq' }, { ...g(.4, .55, 1.9, 1.4, 28, 5.4, true), hoja: 'dos' }], libre: .9, avance: [.12, .5, 1.3], brinco: [.42, .76], curva: [[0, 0], [.18, .14], [.26, .23], [.32, .345], [.48, .41], [.57, .55], [.76, .76], [.94, .92], [1.2, 1.22]] },
  ren_sombra: { clip: 'Ren_Sombra', ini: 0, fin: 1.1, coste: 14, golpes: [{ ...g(.24, .37, 2, 1.4, 28, 5, true), hoja: 'dos' }], libre: .66, avance: [.04, .36, 4.1], curva: [[0, 0], [.12, .12], [.21, .23], [.3, .37], [.52, .54], [1.04, 1.1]] },
  ren_siega: { clip: 'Ren_Siega', ini: 0, fin: .94, coste: 11, golpes: [{ ...g(.22, .36, 1.85, 1.4, 18, 2.2, true), bajo: true, hoja: 'dos' }], enlace: .54, sigue: { arma: 'ren_sombra', ligero: 'ren_garra', fuerte: 'ren_doble', puno: 'ren_codo', pie: 'ren_talon', tecnica: 'ren_tornado' }, libre: .6, avance: [.08, .3, .7], curva: [[0, 0], [.18, .15], [.25, .22], [.33, .36], [.47, .5], [.84, .94]] },
  // Contraluz: solo después de parar o de esquivar por los pelos.
  ren_replica: { clip: 'Ren_Replica', ini: 0, fin: 1.02, coste: 0, golpes: [{ ...g(.11, .2, 2.1, 1.5, 12, .4), hoja: 'izq' }, g(.23, .32, 2.1, 1.5, 19, 4, true)], enlace: .42, sigue: { arma: 'ren_siega', ligero: 'ren_garra', fuerte: 'ren_doble', puno: 'ren_codo', pie: 'ren_talon', tecnica: 'ren_tornado' }, libre: .54, avance: [.05, .28, 1.3], curva: [[0, 0], [.1, .09], [.18, .2], [.27, .32], [.48, .46], [.74, .7], [1.04, 1.02]] },
  ren_pomo: { clip: 'Ren_Pomo', ini: 0, fin: .66, coste: 4, golpes: [{ ...m('puno_l', .11, .22, 1.35, .85, 8, 1.6), recto: true }], enlace: .32, sigue: { arma: 'ren_siega', puno: 'ren_codo', ligero: 'ren_colmillo', fuerte: 'ren_doble', pie: 'ren_patada', tecnica: 'ren_tornado' }, libre: .41, avance: [.05, .2, .5], curva: [[0, 0], [.09, .07], [.15, .14], [.21, .22], [.32, .4], [.54, .66]] },
  ren_codo: { clip: 'Ren_Codo', ini: 0, fin: .8, coste: 5, golpes: [m('puno_r', .16, .3, 1.35, 1.1, 11, 1.8)], enlace: .39, sigue: { arma: 'ren_siega', puno: 'ren_quiebro', ligero: 'ren_garra', fuerte: 'ren_doble', pie: 'ren_talon', tecnica: 'ren_tornado' }, libre: .48, avance: [.08, .26, .6], curva: [[0, 0], [.12, .1], [.18, .17], [.25, .3], [.37, .46], [.64, .8]] },
  ren_quiebro: { clip: 'Ren_Quiebro', ini: 0, fin: 1.04, coste: 11, golpes: [{ ...m('puno_r', .29, .39, 1.6, 1, 26, 6.6, true), recto: true }], enlace: .64, sigue: { arma: 'ren_sombra' }, libre: .72, avance: [.18, .36, 1.1], curva: [[0, 0], [.21, .2], [.28, .29], [.35, .39], [.55, .59], [.96, 1.04]] },
  ren_patada: { clip: 'Ren_Patada', ini: 0, fin: .68, coste: 7, golpes: [{ ...m('pie_l', .23, .33, 1.65, .75, 13, 3.2), recto: true }], enlace: .43, sigue: { arma: 'ren_siega', pie: 'ren_talon', puno: 'ren_codo', tecnica: 'ren_tornado', ligero: 'ren_colmillo', fuerte: 'ren_doble' }, libre: .51, avance: [.03, .25, .5], curva: [[0, 0], [.14, .13], [.21, .26], [.3, .34], [.42, .46], [.6, .68]] },
  ren_talon: { clip: 'Ren_Talon', ini: 0, fin: .9, coste: 12, golpes: [m('pie_l', .39, .5, 1.75, 1.5, 27, 4.8, true)], enlace: .62, sigue: { arma: 'ren_siega', puno: 'ren_quiebro', tecnica: 'ren_tornado' }, libre: .7, avance: [.05, .34, .6], curva: [[0, 0], [.18, .13], [.32, .3], [.39, .44], [.48, .53], [.62, .7], [.82, .9]] },
  ren_tornado: { clip: 'Ren_Tornado', ini: 0, fin: 1.18, coste: 22, golpes: [m('pie_r', .575, .69, 1.8, 2.2, 34, 6, true)], libre: .94, avance: [.18, .6, 1.3], brinco: [.27, .82], curva: [[0, 0], [.18, .13], [.33, .3], [.5, .5], [.57, .65], [.65, .72], [.78, .84], [.92, .96], [1.16, 1.18]] },
  ren_vuelo: { clip: 'Marcial_Voladora', ini: 0, fin: 1.1, coste: 19, golpes: [{ ...m('pie_r', .3, .54, 1.7, .9, 28, 6.6, true), recto: true }], libre: .82, avance: [.06, .5, 4], brinco: [.14, .72], curva: [[0, 0], [.13, .11], [.24, .23], [.3, .36], [.46, .52], [.6, .66], [.74, .78], [1.02, 1.1]] },
  ren_caida: { clip: 'Ren_Caida', ini: 0, fin: 1.7, coste: 40, golpes: [{ ...g(.78, .92, 1.85, 1.6, 33, 5.4, true), hoja: 'dos' }], libre: 1.24, salto: [.12, .46, .74, 1.02, 2.6], suelo: [.895, .65, 0, 1.3], curva: [[0, 0], [.12, .14], [.46, .46], [.8, .68], [.95, .78], [1.03, .91], [1.36, 1.12], [1.88, 1.7]] },
  ren_remate1: { clip: 'Ren_Colmillo', ini: 0, fin: .47, coste: 0, golpes: [g(.2, .33, 2.6, 3, 0, 0, true)], curva: [[0, 0], [.13, .12], [.21, .19], [.29, .34], [.4, .47]] },
  ren_remate2: { clip: 'Ren_Peonza', ini: 0, fin: 1.12, coste: 0, golpes: [{ ...g(.25, .54, 2.6, 3, 0, 0, true), hoja: 'dos' }], libre: .8, avance: [.12, .46, .5], curva: [[0, 0], [.14, .14], [.23, .28], [.33, .5], [.58, .66], [1.02, 1.12]] },
  // Mutilación: se le despega la sombra, cruza a los rivales dejándola en cada corte, sube en vertical y cae.
  ren_umbral: { clip: 'Ren_Umbral', ini: 0, fin: 1.1, coste: 0, golpes: [g(.68, .82, 1, 1, 0, 0, true)], curva: [[0, 0], [.26, .3], [.64, .62], [.76, .82], [1.1, 1.1]] },
  ren_paso1: { clip: 'Ren_Paso', ini: 0, fin: .22, coste: 0, golpes: [{ ...g(.03, .16, 1, 1, 0, 0, true), hoja: 'dos' }], curva: [[0, 0], [.05, .08], [.16, .22]] },
  ren_paso2: { clip: 'Ren_Paso', ini: .32, fin: .54, coste: 0, golpes: [{ ...g(.35, .48, 1, 1, 0, 0, true), hoja: 'dos' }], curva: [[0, .32], [.05, .4], [.16, .54]] },
  ren_juicio: { clip: 'Ren_Caida', ini: .14, fin: 1.7, coste: 0, golpes: [{ ...g(.8, .92, 1, 1, 0, 0, true), hoja: 'dos' }], libre: 1.42, curva: [[0, .14], [.36, .46], [.66, .68], [.78, .8], [.86, .91], [1.22, 1.12], [1.8, 1.7]] },

  // Kira (las animaciones están en kira-golpes.ts). Un sable y casi todo giros: golpes de arco ancho que la llevan al siguiente.
  kir_petalo: { clip: 'Kir_Petalo', ini: 0, fin: .92, coste: 7, golpes: [g(.2, .33, 2, 1.4, 13, 2)], enlace: .4, sigue: { arma: 'kir_cola', ligero: 'kir_brisa', fuerte: 'kir_vals', puno: 'kir_palma', pie: 'kir_patada', tecnica: 'kir_luna' }, libre: .48, avance: [.08, .28, .7], curva: [[0, 0], [.15, .13], [.21, .2], [.29, .33], [.41, .44], [.62, .66], [.9, .92]] },
  kir_brisa: { clip: 'Kir_Brisa', ini: 0, fin: .94, coste: 7, golpes: [g(.19, .33, 2, 1.3, 13, 2)], enlace: .41, sigue: { arma: 'kir_cola', ligero: 'kir_rosa', fuerte: 'kir_vals', puno: 'kir_codo', pie: 'kir_giro', tecnica: 'kir_luna' }, libre: .49, avance: [.08, .28, .6], curva: [[0, 0], [.15, .12], [.21, .19], [.29, .33], [.42, .45], [.64, .68], [.92, .94]] },
  kir_rosa: { clip: 'Kir_Rosa', ini: 0, fin: 1.16, coste: 9, golpes: [g(.14, .24, 2, 1.3, 8, .6), g(.43, .55, 2.1, 1.9, 14, 2.4)], enlace: .57, sigue: { arma: 'kir_cola', ligero: 'kir_aguijon', fuerte: 'kir_torbellino', puno: 'kir_reves', pie: 'kir_giro', tecnica: 'kir_luna' }, libre: .62, avance: [.08, .5, 1], curva: [[0, 0], [.12, .1], [.21, .24], [.34, .41], [.43, .55], [.56, .66], [.78, .9], [1.04, 1.16]] },
  kir_aguijon: { clip: 'Kir_Aguijon', ini: 0, fin: 1.08, coste: 11, golpes: [{ ...g(.27, .4, 2.35, .7, 26, 4.8, true), recto: true }], enlace: .62, sigue: { arma: 'kir_estela', puno: 'kir_reves', tecnica: 'kir_luna' }, libre: .72, avance: [.2, .33, 1.5], curva: [[0, 0], [.13, .13], [.24, .21], [.29, .27], [.33, .35], [.53, .46], [.78, .76], [1.08, 1.08]] },
  kir_vals: { clip: 'Kir_Vals', ini: 0, fin: 1.16, coste: 13, golpes: [g(.39, .5, 2.1, 1.9, 25, 2.6)], enlace: .66, sigue: { arma: 'kir_cola', fuerte: 'kir_torbellino', ligero: 'kir_brisa', puno: 'kir_reves' }, libre: .7, avance: [.16, .44, .9], curva: [[0, 0], [.21, .16], [.36, .36], [.44, .5], [.61, .64], [.84, .9], [1.08, 1.16]] },
  kir_torbellino: { clip: 'Kir_Torbellino', ini: 0, fin: 1.22, coste: 14, golpes: [g(.27, .47, 2.1, 2.4, 27, 2.8)], enlace: .64, sigue: { fuerte: 'kir_eclipse', puno: 'kir_reves', pie: 'kir_giro' }, libre: .7, avance: [.12, .46, 1], brinco: [.17, .5], curva: [[0, 0], [.18, .13], [.28, .25], [.4, .47], [.55, .6], [.84, .92], [1.1, 1.22]] },
  kir_eclipse: { clip: 'Kir_Eclipse', ini: 0, fin: 1.54, coste: 20, golpes: [g(.21, .33, 1.95, 1.1, 16, 1.2), g(.72, .84, 2.2, 1.2, 43, 6.4, true)], libre: 1.14, avance: [.1, .76, 1.4], brinco: [.26, .77], suelo: [.835, 1.45, 0, 1.1], curva: [[0, 0], [.21, .16], [.265, .21], [.34, .34], [.6, .56], [.78, .71], [.87, .85], [1.18, 1.02], [1.7, 1.54]] },
  kir_estela: { clip: 'Kir_Estela', ini: 0, fin: 1.1, coste: 15, golpes: [g(.24, .37, 2.15, 1.4, 29, 5.4, true)], libre: .68, avance: [.04, .36, 3.9], curva: [[0, 0], [.13, .12], [.22, .23], [.31, .37], [.54, .54], [1.06, 1.1]] },
  kir_cola: { clip: 'Kir_Cola', ini: 0, fin: .94, coste: 12, golpes: [{ ...g(.22, .36, 2, 1.5, 19, 2.4, true), bajo: true }], enlace: .55, sigue: { arma: 'kir_estela', ligero: 'kir_brisa', fuerte: 'kir_vals', puno: 'kir_codo', pie: 'kir_giro', tecnica: 'kir_luna' }, libre: .61, avance: [.08, .3, .5], curva: [[0, 0], [.18, .15], [.25, .22], [.33, .36], [.48, .5], [.86, .94]] },
  // Media Luna: solo después de parar o de esquivar por los pelos.
  kir_replica: { clip: 'Kir_Replica', ini: 0, fin: .98, coste: 0, golpes: [g(.13, .24, 2.3, 1.7, 30, 4.4, true)], enlace: .4, sigue: { arma: 'kir_cola', ligero: 'kir_brisa', fuerte: 'kir_torbellino', puno: 'kir_codo', pie: 'kir_giro', tecnica: 'kir_luna' }, libre: .52, avance: [.06, .22, .7], curva: [[0, 0], [.09, .07], [.15, .13], [.2, .24], [.46, .36], [.7, .6], [1.04, .98]] },
  kir_palma: { clip: 'Kir_Palma', ini: 0, fin: .66, coste: 4, golpes: [{ ...m('puno_l', .11, .22, 1.35, .85, 9, 2), recto: true }], enlace: .34, sigue: { arma: 'kir_cola', puno: 'kir_codo', ligero: 'kir_petalo', fuerte: 'kir_vals', pie: 'kir_patada', tecnica: 'kir_luna' }, libre: .43, avance: [.05, .22, .5], curva: [[0, 0], [.1, .07], [.16, .14], [.22, .22], [.34, .4], [.56, .66]] },
  kir_codo: { clip: 'Kir_Codo', ini: 0, fin: .76, coste: 5, golpes: [m('puno_l', .16, .3, 1.35, 1.1, 11, 1.8)], enlace: .4, sigue: { arma: 'kir_cola', puno: 'kir_reves', ligero: 'kir_petalo', fuerte: 'kir_vals', pie: 'kir_giro', tecnica: 'kir_luna' }, libre: .49, avance: [.08, .28, .5], curva: [[0, 0], [.13, .1], [.19, .17], [.26, .3], [.38, .46], [.6, .76]] },
  kir_reves: { clip: 'Kir_Reves', ini: 0, fin: 1.04, coste: 11, golpes: [m('puno_r', .29, .4, 1.65, 1.7, 26, 6, true)], enlace: .65, sigue: { arma: 'kir_estela' }, libre: .73, avance: [.16, .38, .9], curva: [[0, 0], [.19, .14], [.3, .29], [.37, .4], [.57, .6], [.96, 1.04]] },
  kir_patada: { clip: 'Kir_Patada', ini: 0, fin: .68, coste: 7, golpes: [{ ...m('pie_l', .23, .33, 1.65, .75, 13, 3.3), recto: true }], enlace: .44, sigue: { arma: 'kir_cola', pie: 'kir_giro', puno: 'kir_codo', tecnica: 'kir_luna', ligero: 'kir_petalo', fuerte: 'kir_vals' }, libre: .52, avance: [.03, .25, .5], curva: [[0, 0], [.14, .13], [.21, .26], [.3, .34], [.42, .46], [.6, .68]] },
  kir_giro: { clip: 'Kir_Giro', ini: 0, fin: .9, coste: 12, golpes: [m('pie_l', .39, .5, 1.7, 1.5, 27, 4.8, true)], enlace: .62, sigue: { arma: 'kir_cola', puno: 'kir_reves', tecnica: 'kir_luna' }, libre: .7, avance: [.05, .34, .6], curva: [[0, 0], [.18, .13], [.32, .3], [.39, .44], [.48, .53], [.62, .7], [.82, .9]] },
  kir_luna: { clip: 'Kir_Luna', ini: 0, fin: 1.24, coste: 28, golpes: [m('pie_r', .2, .35, 1.7, 1, 31, 5.2, true)], libre: .9, avance: [.1, .3, .6], brinco: [.2, .74], curva: [[0, 0], [.18, .14], [.26, .22], [.33, .35], [.5, .48], [.72, .72], [.98, .94], [1.26, 1.24]] },
  kir_vuelo: { clip: 'Marcial_Voladora', ini: 0, fin: 1.1, coste: 20, golpes: [{ ...m('pie_r', .3, .54, 1.7, .9, 29, 6.8, true), recto: true }], libre: .82, avance: [.06, .5, 3.9], brinco: [.14, .72], curva: [[0, 0], [.13, .11], [.24, .23], [.3, .36], [.46, .52], [.6, .66], [.74, .78], [1.02, 1.1]] },
  kir_caida: { clip: 'Kir_Caida', ini: 0, fin: 1.7, coste: 40, golpes: [g(.78, .92, 1.95, 1.6, 34, 5.5, true)], libre: 1.24, salto: [.12, .46, .74, 1.02, 2.5], suelo: [.895, 1.1, 0, 1.35], curva: [[0, 0], [.12, .14], [.46, .46], [.8, .68], [.95, .78], [1.03, .91], [1.36, 1.12], [1.88, 1.7]] },
  kir_remate1: { clip: 'Kir_Petalo', ini: 0, fin: .47, coste: 0, golpes: [g(.2, .33, 2.6, 3, 0, 0, true)], curva: [[0, 0], [.13, .12], [.21, .19], [.29, .34], [.42, .47]] },
  kir_remate2: { clip: 'Kir_Rosa', ini: .1, fin: 1.16, coste: 0, golpes: [g(.43, .55, 2.6, 3, 0, 0, true)], libre: .92, avance: [.12, .5, .4], curva: [[0, .1], [.13, .24], [.24, .38], [.28, .43], [.34, .55], [.62, .7], [1.02, 1.16]] },
  // Luna Rota: el sable en alto, un vals a través de todos y, de lejos, una luna que se parte sobre ellos.
  kir_alba: { clip: 'Kir_Alba', ini: 0, fin: 1.1, coste: 0, golpes: [g(.66, .8, 1, 1, 0, 0, true)], curva: [[0, 0], [.26, .28], [.62, .58], [.76, .8], [1.1, 1.1]] },
  kir_danza1: { clip: 'Kir_Danza', ini: 0, fin: .22, coste: 0, golpes: [g(.03, .16, 1, 1, 0, 0, true)], curva: [[0, 0], [.05, .08], [.17, .22]] },
  kir_danza2: { clip: 'Kir_Danza', ini: .32, fin: .54, coste: 0, golpes: [g(.35, .48, 1, 1, 0, 0, true)], curva: [[0, .32], [.05, .4], [.17, .54]] },
  kir_ocaso: { clip: 'Kir_Creciente', ini: 0, fin: 1.75, coste: 0, golpes: [g(.56, .7, 1, 1, 0, 0, true)], libre: 1.3, curva: [[0, 0], [.16, .24], [.32, .5], [.4, .7], [.9, 1.1], [1.7, 1.75]] },

  // La Capitana (las animaciones están en capitana-golpes.ts). Katana y antebrazo acorazado: cortes rectos que siempre ganan terreno, y el cuerpo entero cuando se arriman.
  cap_orden: { clip: 'Cap_Orden', ini: 0, fin: .74, coste: 7, golpes: [g(.2, .34, 2, 1.25, 13, 2.4)], enlace: .42, sigue: { arma: 'cap_rasante', ligero: 'cap_relevo', fuerte: 'cap_mandato', puno: 'cap_guantelete', pie: 'cap_bota', tecnica: 'cap_rodilla' }, libre: .5, avance: [.09, .3, .65], curva: [[0, 0], [.17, .14], [.23, .21], [.31, .34], [.43, .45], [.65, .74]] },
  cap_relevo: { clip: 'Cap_Relevo', ini: 0, fin: .74, coste: 7, golpes: [g(.19, .33, 2, 1.25, 13, 2.4)], enlace: .42, sigue: { arma: 'cap_rasante', ligero: 'cap_lanzada', fuerte: 'cap_mandato', puno: 'cap_guarda', pie: 'cap_media', tecnica: 'cap_rodilla' }, libre: .5, avance: [.08, .29, .55], curva: [[0, 0], [.15, .12], [.21, .19], [.29, .33], [.42, .45], [.65, .74]] },
  cap_lanzada: { clip: 'Cap_Lanzada', ini: 0, fin: .94, coste: 11, golpes: [{ ...g(.27, .4, 2.35, .7, 24, 4.6, true), recto: true }], enlace: .62, sigue: { arma: 'cap_avance', puno: 'cap_hombro', tecnica: 'cap_rodilla' }, libre: .72, avance: [.14, .33, 1.3], curva: [[0, 0], [.24, .17], [.31, .26], [.36, .35], [.54, .5], [.9, .94]] },
  cap_mandato: { clip: 'Cap_Mandato', ini: 0, fin: .92, coste: 13, golpes: [g(.27, .41, 2.1, 1.1, 25, 2.8)], enlace: .62, sigue: { arma: 'cap_rasante', fuerte: 'cap_giro', ligero: 'cap_relevo', puno: 'cap_hombro' }, libre: .68, avance: [.16, .38, .9], curva: [[0, 0], [.27, .18], [.36, .27], [.43, .41], [.6, .57], [.93, .92]] },
  cap_giro: { clip: 'Cap_Giro', ini: 0, fin: 1.08, coste: 14, golpes: [g(.41, .56, 2.1, 1.7, 25, 2.8)], enlace: .72, sigue: { fuerte: 'cap_sentencia', puno: 'cap_hombro', pie: 'cap_media' }, libre: .77, avance: [.14, .46, .9], curva: [[0, 0], [.21, .15], [.36, .3], [.44, .41], [.52, .56], [.68, .68], [1.04, 1.08]] },
  cap_sentencia: { clip: 'Cap_Sentencia', ini: 0, fin: 1.42, coste: 18, golpes: [g(.61, .74, 2.2, 1.2, 43, 6.2, true)], libre: 1.06, avance: [.18, .66, 1.5], brinco: [.24, .63], suelo: [.72, 1.4, 0, 1.2], curva: [[0, 0], [.21, .16], [.38, .33], [.62, .5], [.74, .61], [.8, .73], [1.1, .95], [1.58, 1.42]] },
  cap_avance: { clip: 'Cap_Avance', ini: 0, fin: 1.04, coste: 15, golpes: [{ ...g(.25, .39, 2.3, .85, 30, 5.6, true), recto: true }], libre: .7, avance: [.04, .37, 3.7], curva: [[0, 0], [.14, .12], [.23, .23], [.32, .38], [.55, .55], [1, 1.04]] },
  cap_rasante: { clip: 'Cap_Rasante', ini: 0, fin: .88, coste: 12, golpes: [{ ...g(.22, .37, 2, 1.4, 20, 2.4, true), bajo: true }], enlace: .56, sigue: { arma: 'cap_avance', ligero: 'cap_orden', fuerte: 'cap_mandato', puno: 'cap_guarda', pie: 'cap_media', tecnica: 'cap_rodilla' }, libre: .62, avance: [.08, .31, .55], curva: [[0, 0], [.19, .16], [.26, .22], [.34, .37], [.49, .5], [.8, .88]] },
  cap_guantelete: { clip: 'Cap_Guantelete', ini: 0, fin: .6, coste: 4, golpes: [{ ...m('puno_l', .14, .25, 1.4, .85, 9, 2.2), recto: true }], enlace: .33, sigue: { arma: 'cap_rasante', puno: 'cap_guarda', ligero: 'cap_orden', fuerte: 'cap_mandato', pie: 'cap_bota', tecnica: 'cap_rodilla' }, libre: .42, avance: [.05, .22, .5], curva: [[0, 0], [.11, .09], [.17, .17], [.23, .26], [.35, .4], [.52, .6]] },
  cap_guarda: { clip: 'Cap_Guarda', ini: 0, fin: .7, coste: 5, golpes: [m('puno_r', .16, .28, 1.4, 1, 11, 2)], enlace: .4, sigue: { arma: 'cap_rasante', puno: 'cap_hombro', ligero: 'cap_orden', fuerte: 'cap_mandato', pie: 'cap_media', tecnica: 'cap_rodilla' }, libre: .48, avance: [.08, .27, .5], curva: [[0, 0], [.13, .1], [.19, .17], [.26, .29], [.38, .43], [.57, .7]] },
  cap_hombro: { clip: 'Cap_Hombro', ini: 0, fin: .92, coste: 10, golpes: [{ ...m('puno_l', .2, .35, 1.55, 1.1, 25, 7, true), recto: true }], enlace: .6, sigue: { arma: 'cap_avance' }, libre: .7, avance: [.12, .34, 1.2], curva: [[0, 0], [.2, .15], [.28, .24], [.34, .35], [.52, .5], [.86, .92]] },
  cap_bota: { clip: 'Cap_Bota', ini: 0, fin: .68, coste: 7, golpes: [{ ...m('pie_l', .23, .33, 1.7, .75, 13, 4), recto: true }], enlace: .45, sigue: { arma: 'cap_rasante', pie: 'cap_media', puno: 'cap_guarda', tecnica: 'cap_rodilla', ligero: 'cap_orden', fuerte: 'cap_mandato' }, libre: .53, avance: [.03, .25, .5], curva: [[0, 0], [.15, .13], [.22, .26], [.31, .34], [.43, .46], [.61, .68]] },
  cap_media: { clip: 'Cap_Media', ini: 0, fin: .8, coste: 11, golpes: [m('pie_r', .27, .39, 1.7, 1.2, 25, 4.6, true)], enlace: .54, sigue: { arma: 'cap_rasante', puno: 'cap_hombro', tecnica: 'cap_rodilla' }, libre: .63, avance: [.05, .28, .5], curva: [[0, 0], [.17, .13], [.26, .25], [.33, .38], [.42, .46], [.53, .57], [.73, .8]] },
  cap_rodilla: { clip: 'Cap_Rodilla', ini: 0, fin: .98, coste: 23, golpes: [{ ...m('pie_r', .22, .38, 1.55, .9, 29, 5.6, true), recto: true }], libre: .74, avance: [.12, .36, 1.6], brinco: [.2, .56], curva: [[0, 0], [.19, .14], [.27, .23], [.34, .35], [.5, .47], [.68, .64], [.98, .98]] },
  cap_carga: { clip: 'Cap_Carga', ini: 0, fin: 1.04, coste: 18, golpes: [{ ...m('puno_l', .24, .38, 1.65, 1, 29, 7.8, true), recto: true }], libre: .74, avance: [.04, .37, 3.8], curva: [[0, 0], [.14, .12], [.24, .24], [.32, .38], [.55, .56], [.98, 1.04]] },
  cap_caida: { clip: 'Cap_Caida', ini: 0, fin: 1.7, coste: 42, golpes: [g(.78, .92, 1.95, 1.5, 32, 5.2, true)], libre: 1.24, salto: [.12, .46, .74, 1.02, 2.3], suelo: [.9, 1.3, 0, 1.4], curva: [[0, 0], [.12, .14], [.46, .46], [.8, .68], [.95, .78], [1.03, .91], [1.36, 1.12], [1.88, 1.7]] },
  cap_remate1: { clip: 'Cap_Relevo', ini: 0, fin: .45, coste: 0, golpes: [g(.19, .33, 2.6, 3, 0, 0, true)], curva: [[0, 0], [.13, .12], [.21, .19], [.29, .34], [.4, .45]] },
  cap_remate2: { clip: 'Cap_Mandato', ini: 0, fin: .92, coste: 0, golpes: [g(.27, .41, 2.6, 3, 0, 0, true)], libre: .7, avance: [.16, .38, .5], curva: [[0, 0], [.16, .16], [.25, .26], [.32, .41], [.58, .57], [1, .92]] },
  // Última Formación: saluda, levanta la hoja, los señala uno a uno y la baja para que los suyos caigan a la vez.
  cap_alza: { clip: 'Cap_Alza', ini: 0, fin: 1.1, coste: 0, golpes: [g(.66, .8, 1, 1, 0, 0, true)], curva: [[0, 0], [.24, .28], [.56, .56], [.74, .8], [1.1, 1.1]] },
  cap_manda1: { clip: 'Cap_Manda', ini: 0, fin: .22, coste: 0, golpes: [g(.03, .16, 1, 1, 0, 0, true)], curva: [[0, 0], [.06, .08], [.2, .22]] },
  cap_manda2: { clip: 'Cap_Manda', ini: .32, fin: .54, coste: 0, golpes: [g(.35, .48, 1, 1, 0, 0, true)], curva: [[0, .32], [.06, .4], [.2, .54]] },
  cap_fin: { clip: 'Cap_Fin', ini: 0, fin: 1.75, coste: 0, golpes: [g(.56, .7, 1, 1, 0, 0, true)], libre: 1.35, curva: [[0, 0], [.3, .24], [.7, .52], [.79, .62], [.86, .7], [1.32, 1.12], [2.0, 1.75]] },
  // Los de los estilos.
  ...Object.assign({}, ...ESTILOS.map(e => DATOS[e].ataques)) as Record<string, Ataque>
};
/** Instante de la animación a los `t` segundos: pasa por los puntos de la curva sin rebotar ni volver atrás. */
export function enCurva(c: [number, number][], t: number) {
  const n = c.length; if (t <= c[0][0]) return c[0][1]; if (t >= c[n - 1][0]) return c[n - 1][1] + t - c[n - 1][0]; let i = 0; while (t > c[i + 1][0]) i++;
  const m = (k: number) => (c[k + 1][1] - c[k][1]) / (c[k + 1][0] - c[k][0]), roce = (k: number) => { if (k === 0) return m(0); if (k === n - 1) return m(n - 2); const a = m(k - 1), b = m(k); return 2 * a * b / (a + b || 1); };
  const h = c[i + 1][0] - c[i][0], x = (t - c[i][0]) / h, y = 1 - x; return c[i][1] * y * y * (1 + 2 * x) + c[i + 1][1] * x * x * (3 - 2 * x) + h * x * y * (roce(i) * y - roce(i + 1) * x);
}
/** Al revés: segundos que tarda un golpe en llegar a un instante de su animación. */
export function cuando(c: [number, number][], tClip: number) { let a = 0, b = c[c.length - 1][0] + 1; for (let i = 0; i < 24; i++) { const m = (a + b) / 2; if (enCurva(c, m) < tClip) a = m; else b = m; } return b; }

/** Altura y parte del viaje recorrida a los `t` segundos de un salto: sube frenando, se queda un instante y cae acelerando. */
export function vuelo([a, b, c, d, alto]: [number, number, number, number, number], t: number) {
  const u = Math.max(0, Math.min(1, (t - a) / (b - a))), k = Math.max(0, Math.min(1, (t - c) / (d - c))), v = Math.max(0, Math.min(1, (t - a) / (d - a)));
  return { y: t >= d ? 0 : alto * (1 - (1 - u) ** 2) * (1 - k * k), x: v * v * (3 - 2 * v) };
}

export type Tipo = Heroe | 'recluta' | 'veterano' | 'campeon' | 'kitsune' | 'kurogane' | 'verdugo';
interface Ficha { nombre: string; vida: number; paso: number; escala: number; /** daño seguido que aguanta sin perder el ataque */ firmeza: number; /** paradas que aguanta antes de rendirse, y segundos que pasa rendido */ temple: number; rendido: number; ataques: [string, number][]; descanso: [number, number]; guardia: number; /** probabilidad de apartarse de un salto; sube si se repiten */ aparta: number;
  /** solo los jefes: lo que se dice de él al entrar. No caen de un solo remate */ jefe?: string;
  /** a media vida cambia de golpes y descansa menos */ furia?: { ataques: [string, number][]; descanso: [number, number]; /** lo que se lee al enfurecerse */ grito: string; /** lo primero que hace, si tiene un gesto para ello */ ruge?: string } }
export const FICHAS: Record<Tipo, Ficha> = {
  guerrero: { nombre: 'Guerrero', vida: 120, paso: 4.8, escala: 1, firmeza: 0, temple: 0, rendido: 0, ataques: [], descanso: [0, 0], guardia: 0, aparta: 0 },
  rai: { nombre: 'Rai', vida: 125, paso: 4.5, escala: 1, firmeza: 0, temple: 0, rendido: 0, ataques: [], descanso: [0, 0], guardia: 0, aparta: 0 },
  xiake: { nombre: 'Xiake', vida: 118, paso: 5, escala: 1, firmeza: 0, temple: 0, rendido: 0, ataques: [], descanso: [0, 0], guardia: 0, aparta: 0 },
  errante: { nombre: 'Ronin', vida: 126, paso: 4.7, escala: 1, firmeza: 0, temple: 0, rendido: 0, ataques: [], descanso: [0, 0], guardia: 0, aparta: 0 },
  ren: { nombre: 'Ren', vida: 116, paso: 5.2, escala: 1, firmeza: 0, temple: 0, rendido: 0, ataques: [], descanso: [0, 0], guardia: 0, aparta: 0 },
  capitana: { nombre: 'Capitana', vida: 120, paso: 4.75, escala: 1, firmeza: 0, temple: 0, rendido: 0, ataques: [], descanso: [0, 0], guardia: 0, aparta: 0 },
  kira: { nombre: 'Kira', vida: 113, paso: 5.1, escala: 1, firmeza: 0, temple: 0, rendido: 0, ataques: [], descanso: [0, 0], guardia: 0, aparta: 0 },
  ...porEstilo(d => ({ nombre: d.titulo, vida: d.vida, paso: d.paso, escala: 1, firmeza: 0, temple: 0, rendido: 0, ataques: [], descanso: [0, 0] as [number, number], guardia: 0, aparta: 0 })),
  recluta: { nombre: 'Recluta', vida: 74, paso: 3.9, escala: .98, firmeza: 0, temple: 2, rendido: 3.4, ataques: [['tajo', 2], ['doblete', 2], ['punetazo', 1]], descanso: [1.3, 2.6], guardia: 0, aparta: .1 },
  veterano: { nombre: 'Veterano', vida: 94, paso: 4.3, escala: 1.02, firmeza: 30, temple: 3, rendido: 3.8, ataques: [['tajo', 2], ['serie', 2], ['zarpazo', 1], ['rojo', 1.2]], descanso: [1, 2.1], guardia: .4, aparta: .35 },
  campeon: { nombre: 'El Campeón', vida: 330, paso: 4.5, escala: 1.16, firmeza: 95, temple: 5, rendido: 4.4, ataques: [['serie', 2], ['zarpazo', 2], ['vendaval', 2], ['rojo', 2]], descanso: [.7, 1.5], guardia: .18, aparta: .4, jefe: 'El dueño de la arena' },
  kitsune: { nombre: 'Kitsune', vida: 290, paso: 4.9, escala: 1.14, firmeza: 95, temple: 5, rendido: 4.4, ataques: [['danza', 2.2], ['iai', 1.8], ['coletazo', 1.6], ['rojo', 1.2], ['acecho', 1]], descanso: [.8, 1.6], guardia: .22, aparta: .5, jefe: 'La máscara del zorro blanco',
    furia: { ataques: [['danza', 1.8], ['acecho', 1.8], ['luna', 1.8], ['iai', 1.8], ['coletazo', 1.2]], descanso: [.5, 1.1], grito: 'La máscara despierta' } },
  kurogane: { nombre: 'Kurogane', vida: 270, paso: 4.3, escala: 1.2, firmeza: 105, temple: 6, rendido: 4.8, ataques: [['tenaza', 2.2], ['martillo', 1.8], ['ariete', 1.6], ['coz', 1.2], ['rojo', 1]], descanso: [.9, 1.7], guardia: .26, aparta: .25, jefe: 'El acero que guarda el distrito',
    furia: { ataques: [['martillo', 1.8], ['tenaza', 1.6], ['yunque', 1.8], ['ariete', 1.8], ['coz', 1]], descanso: [.6, 1.2], grito: 'El acero arde' } },
  // No está en ninguna oleada: solo se le encuentra en su duelo de prueba (?modo=coliseo&duelo=verdugo).
  verdugo: { nombre: 'El Verdugo', vida: 275, paso: 3.9, escala: 1.1, firmeza: 125, temple: 6, rendido: 4.8, ataques: [['ver_siega', 2.2], ['ver_losa', 1.8], ['ver_garra', 1.8], ['ver_cornada', 1.4], ['ver_salto', 1.2], ['ver_juicio', 1.2]], descanso: [.9, 1.8], guardia: .16, aparta: .25, jefe: 'El que cumple la última sentencia',
    furia: { ataques: [['ver_fragua', 1.9], ['ver_molino', 1.7], ['ver_juicio', 1.7], ['ver_garra', 1.4], ['ver_cornada', 1.4], ['ver_salto', 1.3]], descanso: [.6, 1.3], grito: 'El fuego despierta', ruge: 'ver_rugido' } }
};
export const OLEADAS: Tipo[][] = [['recluta'], ['recluta', 'recluta'], ['veterano', 'recluta'], ['veterano', 'veterano'], ['campeon'], ['kitsune']];
/** En la explanada de la ciudad cierra otro jefe. Kitsune sigue en la Plaza del Ocaso. */
export const OLEADAS_CIUDAD: Tipo[][] = [...OLEADAS.slice(0, -1), ['kurogane']];
export const RADIO = 16, CUERPO = .42, CORRER = 7.6, ANDAR = 1.5;

/** parte de la vida que se recupera, poco a poco, al vencer cada oleada; el aguante vuelve entero. Antes de la última se recupera toda */
export const ALIVIO = .6;
const RESPIRO = 2.4;

export type Estado = 'libre' | 'ataque' | 'rebote' | 'esquiva' | 'guardia' | 'herido' | 'caido' | 'aturdido' | 'rendido' | 'rematado' | 'muerto';
export interface Luchador {
  id: number; tipo: Tipo; x: number; z: number; /** metros sobre el suelo */ y: number; /** cota de lo que pisa, solo en el mundo abierto */ suelo?: number; giro: number; /** velocidad propia y la que le dan los golpes */ v: number; ex: number; ez: number;
  vida: number; vidaMax: number; estado: Estado; /** segundos en este estado */ t: number;
  clip: string; tClip: number; /** cambia al empezar cada animación */ serie: number;
  ataque?: Ataque; nombreAtaque?: string; tocados: Set<string>; desequilibrio: number; /** paradas acumuladas, y segundos desde la última */ temple: number; sereno: number; dura: number; ritmo: number;
  /** dónde va a caer, desde qué rumbo saltó y sobre quién */ cae?: { x: number; z: number; dir: number; a?: number };
  // solo los rivales
  /** le han esquivado el golpe rojo: queda vendido al acabarlo */ abierto?: boolean;
  espera: number; puesto: number; quiere?: string; vuelta: number; /** hacia dónde camina, si no es hacia donde mira */ rumbo?: number; /** golpes seguidos recibidos, y cuánto le queda de no dejarse parar */ racha: number; harto: number; /** pasó de media vida */ furia?: boolean; /** ya ha dado su grito */ rugio?: boolean;
}
export interface Orden { mx: number; mz: number; correr: boolean; guardia: boolean; ligero?: boolean; fuerte?: boolean; /** J */ arma?: boolean; /** M */ puno?: boolean; /** coma */ pie?: boolean; /** punto */ tecnica?: boolean; saltar?: boolean; esquivar?: boolean; fijar?: boolean; /** O, P o Ñ */ especial?: boolean }
export type Suceso =
  | { tipo: 'corte'; de: number; fuerte: boolean } | { tipo: 'aviso'; de: number; rojo: boolean } | { tipo: 'salta' | 'cae' | 'abierto'; de: number }
  | { tipo: 'suelo'; de: number; x: number; z: number; dir: number; fuerza: number }
  | { tipo: 'golpe'; de: number; a: number; dano: number; fuerte: boolean; critico: boolean; x: number; z: number }
  | { tipo: 'bloqueo' | 'parada'; de: number; a: number; x: number; z: number } | { tipo: 'esquiva' | 'rueda' | 'muerte' | 'cansado' | 'aturdido' | 'rendido' | 'furia'; de: number }
  | { tipo: 'remate'; de: number; a: number; n: 1 | 2; dano: number; ultimo: boolean; x: number; z: number }
  | { tipo: 'especial'; de: number } | { tipo: 'negado'; de: number; motivo: 'espiritu' | 'rival' } | { tipo: 'cruce'; de: number; n: number } | { tipo: 'estallido'; de: number; n: number; x: number; z: number; dir: number }
  | { tipo: 'oleada'; numero: number } | { tipo: 'victoria' } | { tipo: 'derrota' };

/** El especial, «Último Ocaso», en segundos: cuánto carga, cuánto dura cada cruce, el silencio de espaldas y lo que separa las tandas del estallido.
 *  `parte` reparte el daño entre las tandas. El espíritu sube con el daño que se hace, las paradas y las esquivas justas. */
export const ESPECIAL = { carga: .85, cruce: .095, cruces: 7, silencio: .68, tanda: .085, parte: [.25, .25, .5], cola: .30, alcance: 10, blancos: 4, dano: 100, jefe: 90, lleno: 100, porDano: .12, porParada: 5, porEsquiva: 3 } as const;
type Tecnica = { readonly [K in keyof typeof ESPECIAL]: K extends 'parte' ? readonly number[] : number };
/** El de Rai, «Carga del Águila»: abre las alas, arrolla a cada rival con el escudo por delante, se eleva y cae sobre todos. Hace el mismo daño. */
/** El de Xiake, «Mil Espadas»: las espadas se abren a su espalda, las manda una a una y la última, enorme, cae sobre todos. Él no se mueve del sitio. */
const SUYOS: Record<Exclude<Heroe, Estilo>, Tecnica> = { guerrero: ESPECIAL, rai: { ...ESPECIAL, carga: 1, cruce: .17, cruces: 5, silencio: .70 }, xiake: { ...ESPECIAL, carga: 1, cruce: .125, cruces: 8, silencio: .66 },
  /** «Lluvia de Meteoros», de Ronin: señala a cada rival y sobre él cae una roca en llamas; la última, enorme, sobre todos. */ errante: { ...ESPECIAL, carga: 1, cruce: .15, cruces: 6, silencio: .72 },
  /** «Mutilación», de Ren: los cruza dejando su sombra en cada corte, sube en vertical y cae sobre ellos. */ ren: { ...ESPECIAL, carga: .95, cruce: .105, cruces: 8, silencio: .74 },
  /** «Luna Rota», de Kira: los atraviesa girando, se aparta y les lanza una luna en llamas que se parte al llegar. */ kira: { ...ESPECIAL, carga: 1, cruce: .125, cruces: 6, silencio: .72 },
  /** «Última Formación», de la Capitana: seis espectros suyos forman a su espalda, los manda uno a uno y caen todos a la vez. */ capitana: { ...ESPECIAL, carga: 1.05, cruce: .15, cruces: 6, silencio: .72 } };
/** Cada estilo tiene el suyo, con los tiempos de su ficha (estilos.ts). */
export const ESPECIALES: Record<Heroe, Tecnica> = { ...SUYOS, ...porEstilo(({ especial: { carga, cruce, cruces, silencio } }) => ({ ...ESPECIAL, carga, cruce, cruces, silencio })) };
/** Cómo acaba cada uno (`Final`, en estilos.ts). */
const ACABA: Record<Exclude<Heroe, Estilo>, Final> = { guerrero: 'lejos', rai: 'cae', xiake: 'quieto', errante: 'quieto', ren: 'cae', kira: 'frente', capitana: 'quieto' };
export const FINAL: Record<Heroe, Final> = { ...ACABA, ...porEstilo(d => d.especial.acaba) };
/** el último golpe lo da cayendo de un salto */ const salta = (f: Final) => f === 'cae' || f === 'brinca';
/** cuánto tarda en tocar el suelo cada hachazo de «Montaña Rota» */ export const PEGA = .15;
/** Las animaciones de cada especial: la carga, una pasada (se alternan) y el final. */
export const GESTOS: Record<Heroe, { carga: string; pasa: string[]; acaba: string }> = {
  guerrero: { carga: 'ocaso', pasa: ['cruce1', 'cruce2', 'cruce3', 'cruce4'], acaba: 'silencio' }, rai: { carga: 'rai_alas', pasa: ['rai_ariete'], acaba: 'rai_aguila' }, xiake: { carga: 'xia_invoca', pasa: ['xia_ordena1', 'xia_ordena2'], acaba: 'xia_sentencia' },
  errante: { carga: 'err_vela', pasa: ['err_llama1', 'err_llama2'], acaba: 'err_sentencia' }, ren: { carga: 'ren_umbral', pasa: ['ren_paso1', 'ren_paso2'], acaba: 'ren_juicio' }, kira: { carga: 'kir_alba', pasa: ['kir_danza1', 'kir_danza2'], acaba: 'kir_ocaso' },
  capitana: { carga: 'cap_alza', pasa: ['cap_manda1', 'cap_manda2'], acaba: 'cap_fin' },
  ...porEstilo(d => d.gestos)
};
/** Una pasada: de dónde a dónde, a través de quién y cuándo empieza. `suelo`: el corte baja hasta clavarse en las losas. */
export interface Cruce { x0: number; z0: number; x1: number; z1: number; a: number; dir: number; t0: number; dura: number; suelo: boolean }
export interface Especial { t: number; blancos: number[]; cruces: Cruce[]; /** cruces empezados */ n: number; /** tandas del estallido ya soltadas */ tandas: number; /** instante del estallido, y su centro */ estalla: number; x: number; z: number }

const TAU = Math.PI * 2;
export const giroCorto = (a: number) => { a = (a + Math.PI) % TAU; return a < 0 ? a + Math.PI : a - Math.PI; };
const hacia = (a: number, b: number, tope: number) => { const d = giroCorto(b - a); return a + Math.max(-tope, Math.min(tope, d)); };
/** la hoja se oye y se ve un poco antes de llegar */
export const SILBA = .06;
/** Lo que pesa cada golpe: [segundos con la imagen parada, segundos casi quieta con las chispas vivas]. */
export const PESO = { roce: [.035, 0], normal: [.05, 0], parada: [.07, 0], critico: [.07, 0], fuerte: [.12, 0], castigo: [.12, .2], rendido: [.09, .3], remate1: [.04, .10], remate2: [.08, .42], ultimo: [.10, .45], ocaso: [.10, .22] } as const;
/** golpes que pesan aunque no derriben */
export const PESADO = new RegExp(String.raw`^(fuerte|rai_(mandoble|molino)|xia_(luna|remolino)|err_(monte|molino)|ren_(doble|peonza)|kir_(vals|torbellino)|cap_(mandato|giro))|^(${ESTILOS.flatMap(e => DATOS[e].pesados).join('|')})$`);
const QUIETO = .025, DENSO = .07, LENTO = .35, DANO_REMATE = 170, LLEGA = 2.9;
const PARADA = .2, RUEDA = .74, INMUNE: [number, number] = [.03, .46], REBOTE = .48, ALTO = .8, SALTA = 6.5, EN_PIE = .78, CAIDO = 1.75;

export class Partida {
  fase: 'lucha' | 'descanso' | 'victoria' | 'derrota' = 'descanso';
  /** quién entra en cada oleada; cambia con el escenario */ oleadas: Tipo[][] = OLEADAS;
  tiempo = 0; oleada = 0; bajas = 0; aguante = 100; aguanteMax = 100; pausa = 0; lento = 0; /** casi quieto */ denso = 0;
  /** el remate en curso: a quién, hacia dónde y desde qué sitios se colocan */
  remate?: { a: number; dir: number; t: number; yo: [number, number, number, number]; el: [number, number, number, number] };
  /** de 0 a 100: con la barra llena se puede soltar el especial. Se empieza con ella llena */ espiritu: number = ESPECIAL.lleno; especial?: Especial; private pide = 0;
  yo: Luchador; /** golpes de quien juega */ heroe = HEROES.guerrero; rivales: Luchador[] = []; sucesos: Suceso[] = []; fijado?: number;
  /** segundos que quedan para soltar el contragolpe, tras parar o esquivar por los pelos (solo quien tiene `replica`) */ contra = 0;
  private reposo = 0; private falta = 1.2; private memoria?: { que: Boton | 'saltar' | 'esquivar'; t: number }; private semilla: number; private ids = 0; private alzada = false; private alzo = -9; private ventana = PARADA; /** saltos recientes: los rivales les cogen el aire */ private saltos = 0;

  constructor(semilla = 1) { this.semilla = semilla; this.yo = this.nuevo('guerrero', 0, 4, Math.PI); }
  /** Cambia de protagonista; antes de empezar a pelear. */
  encarna(quien: Heroe) { const yo = this.yo; yo.tipo = quien; yo.vida = yo.vidaMax = FICHAS[quien].vida; this.heroe = HEROES[quien]; return this; }
  get tecnica() { return ESPECIALES[this.yo.tipo as Heroe] ?? ESPECIAL; }
  azar() { let t = this.semilla += 0x6D2B79F5; t = Math.imul(t ^ t >>> 15, t | 1); t ^= t + Math.imul(t ^ t >>> 7, t | 61); return ((t ^ t >>> 14) >>> 0) / 4294967296; }
  /** a qué paso va el juego ahora mismo: 1 es el normal */
  get compas() { return this.pausa > 0 ? 0 : this.denso > 0 ? DENSO : this.lento > 0 ? LENTO : 1; }
  private pesa(cual: keyof typeof PESO) { const [p, d] = PESO[cual]; this.pausa = Math.max(this.pausa, p); this.denso = Math.max(this.denso, d); }
  vivos() { return this.rivales.filter(r => r.estado !== 'muerto'); }
  buscar(id: number) { return id === this.yo.id ? this.yo : this.rivales.find(r => r.id === id); }

  protected nuevo(tipo: Tipo, x: number, z: number, giro: number): Luchador {
    const vida = FICHAS[tipo].vida;
    return { id: this.ids++, tipo, x, z, y: 0, giro, v: 0, ex: 0, ez: 0, vida, vidaMax: vida, estado: 'libre', t: 0, clip: 'Sword_Idle', tClip: 0, serie: 0, tocados: new Set(), desequilibrio: 0, temple: 0, sereno: 0, dura: 0, ritmo: 1, espera: 1 + this.azar(), puesto: this.azar() * TAU, vuelta: 0, racha: 0, harto: 0 };
  }
  private anima(l: Luchador, clip: string, t = 0, ritmo = 1) { if (l.clip !== clip || t < l.tClip) l.serie++; l.clip = clip; l.tClip = t; l.ritmo = ritmo; }
  private pasa(l: Luchador, estado: Estado) { l.estado = estado; l.t = 0; l.vuelta = 0; l.abierto = false; if (estado !== 'ataque') { l.ataque = undefined; l.nombreAtaque = undefined; } }

  /** Avanza la partida. `dt` debe ser pequeño y fijo (1/120). */
  paso(dt: number, o: Orden) {
    for (const que of ['esquivar', 'saltar', 'tecnica', 'pie', 'puno', 'arma', 'fuerte', 'ligero'] as const) if (o[que]) this.memoria = { que, t: .38 };
    if (o.fijar) this.fija(); if (o.especial) this.pide = .38;
    if (this.pausa > 0) { this.pausa -= dt; return; }
    if (this.denso > 0) { this.denso -= dt; dt *= DENSO; } else if (this.lento > 0) { this.lento -= dt; dt *= LENTO; }
    this.tiempo += dt; this.saltos = Math.max(0, this.saltos - dt * .12); if (this.memoria && (this.memoria.t -= dt) <= 0) this.memoria = undefined;
    if (this.pide > 0 && !this.especial) { this.pide -= dt; this.desata(); }
    if (this.especial) this.dirige(dt); else if (this.remate) this.coloca(dt); else this.muevoYo(dt, o); this.alzada = o.guardia;
    const helado = !!this.especial && !this.especial.tandas; if (!helado) for (const r of this.rivales) this.piensa(r, dt);      // hasta el estallido el mundo está casi parado
    this.fisica(this.yo, dt); for (const r of this.rivales) this.fisica(r, helado ? dt * QUIETO : dt);
    this.separa(); this.turno(dt);
  }

  // ------------------------------------------------------------------ el jugador
  private fija() {
    if (this.fijado !== undefined) { this.fijado = undefined; return; }
    this.fijado = this.cerca(14)?.id;
  }
  private cerca(tope: number, dir?: number) {
    let mejor: Luchador | undefined, nota = Infinity;
    for (const r of this.vivos()) {
      const d = Math.hypot(r.x - this.yo.x, r.z - this.yo.z); if (d > tope) continue;
      const n = d + (dir === undefined ? 0 : Math.abs(giroCorto(Math.atan2(r.x - this.yo.x, r.z - this.yo.z) - dir)) * 1.6); if (n < nota) { nota = n; mejor = r; }
    }
    return mejor;
  }
  private gasta(n: number) { if (this.aguante <= 0) { this.sucesos.push({ tipo: 'cansado', de: this.yo.id }); return false; } this.aguante = Math.max(0, this.aguante - n); this.reposo = this.aguante === 0 ? 1 : .55; return true; }
  private apunta(o: Orden, alcance = 4.2) {
    const yo = this.yo, dir = o.mx || o.mz ? Math.atan2(o.mx, o.mz) : yo.giro, fijo = this.fijado !== undefined ? this.buscar(this.fijado) : undefined;
    const r = fijo && fijo.estado !== 'muerto' ? fijo : this.cerca(alcance, dir);
    if (!r) return dir; const a = Math.atan2(r.x - yo.x, r.z - yo.z);
    return fijo || !(o.mx || o.mz) || Math.abs(giroCorto(a - dir)) < 1.5 ? a : dir;
  }
  private ataco(nombre: string, o: Orden) {
    const a = ATAQUES[nombre]; this.memoria = undefined; if (!this.gasta(a.coste)) return false;
    this.yo.giro = this.apunta(o); this.empieza(this.yo, nombre); return true;
  }
  /** Con qué se abre una serie. Tras parar o esquivar por los pelos, J, K y L sueltan el contragolpe de quien lo tenga. */
  private conQue(b: Boton) { const { replica, inicia } = this.heroe; return replica && this.contra > 0 && (b === 'arma' || b === 'ligero' || b === 'fuerte') ? replica : inicia[b]; }
  private empieza(l: Luchador, nombre: string) {
    if (l === this.yo && nombre === this.heroe.replica) this.contra = 0;
    const a = ATAQUES[nombre], seguido = l.clip === a.clip && Math.abs(l.tClip - a.ini) < .15;
    this.pasa(l, 'ataque'); l.rumbo = undefined; l.ataque = a; l.nombreAtaque = nombre; l.tocados.clear(); if (a.salto && l !== this.yo) l.cae = { x: l.x, z: l.z, dir: l.giro, a: this.yo.id }; if (!seguido) this.anima(l, a.clip, a.ini);
  }
  /** Salta hacia el rival y cae sobre él con la espada en alto. */
  private salto(o: Orden) {
    if (this.aguante < ATAQUES[this.heroe.salta].coste) { this.memoria = undefined; this.sucesos.push({ tipo: 'cansado', de: this.yo.id }); return false; }
    if (!this.ataco(this.heroe.salta, o)) return false; this.saltos++; const yo = this.yo, r = this.fijado !== undefined ? this.buscar(this.fijado) : this.cerca(SALTA + .6, yo.giro), s = Math.sin(yo.giro), c = Math.cos(yo.giro);
    const a = r && r.estado !== 'muerto' && Math.hypot(r.x - yo.x, r.z - yo.z) < SALTA + .6 && Math.abs(giroCorto(Math.atan2(r.x - yo.x, r.z - yo.z) - yo.giro)) < .9 ? r.id : undefined;
    if (a !== undefined) yo.giro = Math.atan2(r!.x - yo.x, r!.z - yo.z); yo.cae = { x: yo.x + s * 3.2, z: yo.z + c * 3.2, dir: yo.giro, a }; yo.v = 0; this.sucesos.push({ tipo: 'salta', de: yo.id }); return true;
  }
  // ------------------------------------------------------------------ el especial
  gana(n: number) { if (!this.especial) this.espiritu = Math.min(ESPECIAL.lleno, this.espiritu + n); }
  /** Corta cualquier golpe propio, pero no saca de una caída ni de un aturdimiento. Sin rivales cerca no se gasta. */
  private desata() {
    const yo = this.yo, niega = (motivo: 'espiritu' | 'rival') => { this.pide = 0; this.sucesos.push({ tipo: 'negado', de: yo.id, motivo }); };
    if (this.espiritu < ESPECIAL.lleno) return niega('espiritu');
    if (this.remate || yo.y > .05 || yo.estado !== 'libre' && yo.estado !== 'guardia' && yo.estado !== 'ataque') return;
    const lejos = (r: Luchador) => Math.hypot(r.x - yo.x, r.z - yo.z), blancos = this.vivos().filter(r => lejos(r) < ESPECIAL.alcance).sort((a, b) => lejos(a) - lejos(b)).slice(0, ESPECIAL.blancos);
    if (!blancos.length || this.fase !== 'lucha') return niega('rival');
    this.pide = 0; this.memoria = undefined; this.espiritu = 0; yo.giro = Math.atan2(blancos[0].x - yo.x, blancos[0].z - yo.z); yo.v = 0; yo.cae = undefined; const T = this.tecnica; this.empieza(yo, GESTOS[yo.tipo as Heroe].carga);
    this.especial = { t: 0, blancos: blancos.map(r => r.id), cruces: [], n: 0, tandas: 0, estalla: T.carga + (T.cruces + 1) * T.cruce + T.silencio, x: 0, z: 0 }; this.sucesos.push({ tipo: 'especial', de: yo.id });
  }
  /** Traza las pasadas: una estrella alrededor de cada rival, y la última los deja a todos a la espalda con sitio para verlos. */
  private traza(e: Especial) {
    const q = e.blancos.map(id => this.buscar(id)!), { cruces, cruce, carga, silencio } = this.tecnica, acaba = FINAL[this.yo.tipo as Heroe]; let x = this.yo.x, z = this.yo.z;
    const pon = (a: Luchador, fin: { x: number; z: number }, dura: number) => { this.limita(fin, .3); e.cruces.push({ x0: x, z0: z, x1: fin.x, z1: fin.z, a: a.id, dir: Math.atan2(fin.x - x, fin.z - z), t0: carga + e.cruces.length * cruce, dura, suelo: acaba === 'lejos' && e.cruces.length % 3 === 1 }); x = fin.x; z = fin.z; };
    if (acaba === 'raya') {      // una sola pasada por el medio de todos; se queda de espaldas, donde acabó
      e.x = q.reduce((s, r) => s + r.x, 0) / q.length; e.z = q.reduce((s, r) => s + r.z, 0) / q.length; const a = Math.hypot(e.x - x, e.z - z) > .4 ? Math.atan2(e.x - x, e.z - z) : this.yo.giro;
      pon(q[0], { x: e.x + Math.sin(a) * 4.6, z: e.z + Math.cos(a) * 4.6 }, cruce); pon(q[0], { x, z }, cruce + silencio); e.cruces[1].dir = e.cruces[0].dir = a; return;
    }
    if (acaba === 'brinca') {      // golpea el suelo desde donde está, de cara a cada uno, y acaba con un salto que cae delante de todos
      e.x = q.reduce((s, r) => s + r.x, 0) / q.length; e.z = q.reduce((s, r) => s + r.z, 0) / q.length;
      for (let i = 0; i < cruces; i++) { const r = q[i % q.length], a = Math.atan2(r.x - x, r.z - z); pon(r, { x: x - Math.sin(a) * .12, z: z - Math.cos(a) * .12 }, cruce); e.cruces.at(-1)!.dir = a; }
      const a = Math.atan2(e.x - x, e.z - z), d = Math.max(0, Math.hypot(e.x - x, e.z - z) - 1.35); return pon(q[0], { x: x + Math.sin(a) * Math.max(.01, d), z: z + Math.cos(a) * Math.max(.01, d) }, cruce + silencio);
    }
    if (acaba === 'quieto') {      // no cruza: cede un paso con cada espada o roca que manda, siempre de cara a quien la recibe
      e.x = q.reduce((s, r) => s + r.x, 0) / q.length; e.z = q.reduce((s, r) => s + r.z, 0) / q.length;
      for (let i = 0; i <= cruces; i++) { const ultimo = i === cruces, r = q[i % q.length], a = Math.atan2(e.x - x, e.z - z), cede = !ultimo && Math.hypot(e.x - x, e.z - z) < 4.2 ? .22 : 0; pon(r, { x: x - Math.sin(a) * cede, z: z - Math.cos(a) * cede }, ultimo ? cruce + silencio : cruce); const c = e.cruces.at(-1)!; c.dir = ultimo ? a : Math.atan2(r.x - x, r.z - z); c.suelo = false; }
      return;
    }
    for (let i = 0; i < cruces; i++) { const r = q[i % q.length], sale = Math.atan2(r.x - x, r.z - z) + .45; pon(r, { x: r.x + Math.sin(sale) * 2.7, z: r.z + Math.cos(sale) * 2.7 }, cruce); }
    e.x = q.reduce((s, r) => s + r.x, 0) / q.length; e.z = q.reduce((s, r) => s + r.z, 0) / q.length;
    if (acaba === 'cae') { const a = Math.atan2(e.x - x, e.z - z); return pon(q[0], { x: e.x - Math.sin(a) * 1.15, z: e.z - Math.cos(a) * 1.15 }, cruce + silencio); }      // el último es un salto que cae delante de ellos
    const recto = Math.atan2(e.x - x, e.z - z); let mejor = recto, nota = -Infinity;
    for (const gira of [0, .5, -.5, 1, -1, 1.6, -1.6, 2.3, -2.3, Math.PI]) { const a = recto + gira, p = { x: e.x + Math.sin(a) * 6.2, z: e.z + Math.cos(a) * 6.2 }; this.limita(p); const n = Math.hypot(p.x - e.x, p.z - e.z) - Math.abs(gira) * .25; if (n > nota) { nota = n; mejor = a; } }
    const aparte = acaba === 'frente' ? 4.2 : 3.4; pon(q[0], { x: e.x + Math.sin(mejor) * aparte, z: e.z + Math.cos(mejor) * aparte }, cruce);
    if (acaba === 'frente') { const c = e.cruces.at(-1)!; c.dir = Math.atan2(e.x - c.x1, e.z - c.z1); }
  }
  private dirige(dt: number) {
    const e = this.especial!, yo = this.yo, T = this.tecnica, acaba = FINAL[yo.tipo as Heroe], cae = salta(acaba), antes = e.t; e.t += dt; yo.v = 0;
    if (!e.cruces.length && e.t >= T.carga) this.traza(e);
    while (e.n < e.cruces.length && e.t >= e.cruces[e.n].t0) { const k = e.n++, c = e.cruces[k]; yo.giro = c.dir; const G = GESTOS[yo.tipo as Heroe]; this.empieza(yo, k === T.cruces ? G.acaba : G.pasa[k % G.pasa.length]); this.sucesos.push({ tipo: 'cruce', de: yo.id, n: k }); }
    const c = e.cruces[e.n - 1]; if (c) { const u = Math.min(1, (e.t - c.t0) / (c.dura * .85)), k = u * (2 - u); yo.x = c.x0 + (c.x1 - c.x0) * k; yo.z = c.z0 + (c.z1 - c.z0) * k; if (cae) { const w = Math.min(1, (e.t - c.t0) / c.dura); yo.y = e.n > T.cruces ? 3.2 * (1 - Math.abs(2 * w - 1) ** 2.4) : 0; } }
    if (acaba === 'brinca') e.cruces.forEach((q, k) => { const pega = q.t0 + PEGA; if (k < T.cruces && antes < pega && e.t >= pega) this.sucesos.push({ tipo: 'suelo', de: yo.id, x: yo.x + Math.sin(q.dir) * 1.15, z: yo.z + Math.cos(q.dir) * 1.15, dir: q.dir, fuerza: .95 }); });      // cada hachazo llega de verdad a la losa
    while (e.tandas < ESPECIAL.parte.length && e.t >= e.estalla + e.tandas * ESPECIAL.tanda) this.revienta(e, e.tandas++);
    if (e.t >= e.estalla + ESPECIAL.parte.length * ESPECIAL.tanda + ESPECIAL.cola) this.especial = undefined;
  }
  /** Una tanda del estallido. La última derriba a quien siga vivo y aturde a los jefes. */
  private revienta(e: Especial, n: number) {
    const ultima = n === ESPECIAL.parte.length - 1, yo = this.yo; this.sucesos.push({ tipo: 'estallido', de: yo.id, n, x: e.x, z: e.z, dir: e.cruces.at(-1)!.dir });
    const acaba = FINAL[yo.tipo as Heroe], rumbo = e.cruces.at(-1)!.dir; if (salta(acaba) && !n) { const { dir } = e.cruces.at(-1)!; this.sucesos.push({ tipo: 'suelo', de: yo.id, x: yo.x + Math.sin(dir) * .95, z: yo.z + Math.cos(dir) * .95, dir, fuerza: 1.6 }); }
    if (acaba === 'quieto' && !n) this.sucesos.push({ tipo: 'suelo', de: yo.id, x: e.x, z: e.z, dir: rumbo, fuerza: 1.7 });
    if (n && esEstilo(yo.tipo) && DATOS[yo.tipo].especial.surco) { const l = Math.hypot(e.x - yo.x, e.z - yo.z), d = n === 1 ? l * .5 : l + 1.5; this.sucesos.push({ tipo: 'suelo', de: yo.id, x: yo.x + Math.sin(rumbo) * d, z: yo.z + Math.cos(rumbo) * d, dir: rumbo, fuerza: 1.1 }); }
    e.cruces.filter(c => c.suelo).forEach((c, k) => { if (k % ESPECIAL.parte.length === n) { const q = this.buscar(c.a); if (q) this.sucesos.push({ tipo: 'suelo', de: yo.id, x: q.x + Math.sin(c.dir) * 1.5, z: q.z + Math.cos(c.dir) * 1.5, dir: c.dir, fuerza: 1 }); } });
    for (const id of e.blancos) {
      const q = this.buscar(id); if (!q || q.estado === 'muerto') continue; const f = FICHAS[q.tipo], dir = acaba === 'raya' ? rumbo : Math.atan2(q.x - yo.x, q.z - yo.z), dano = Math.round((f.jefe ? ESPECIAL.jefe : ESPECIAL.dano) * ESPECIAL.parte[n]);
      q.vida = Math.max(0, q.vida - dano); this.sucesos.push({ tipo: 'golpe', de: yo.id, a: q.id, dano, fuerte: true, critico: ultima, x: q.x, z: q.z });
      if (!q.vida) { q.ex += Math.sin(dir) * 6 / f.escala; q.ez += Math.cos(dir) * 6 / f.escala; this.mata(q, q.estado === 'rendido'); continue; }
      this.enfada(q); if (!ultima) continue; q.ex += Math.sin(dir) * 5 / f.escala; q.ez += Math.cos(dir) * 5 / f.escala; q.desequilibrio = 0; if (q.estado === 'rendido') continue; if (f.jefe) this.aturde(q, 1.8); else this.derriba(q);
    }
    this.pesa(ultima ? 'ocaso' : 'roce'); if (ultima && !this.vivos().length) this.lento = .6;
  }
  /** hasta que empieza a caer corrige el rumbo hacia el rival */
  private vuela(l: Luchador, a: Ataque, dt: number) {
    const m = l.cae!, [, , cae, toca] = a.salto!, antes = vuelo(a.salto!, l.t - dt), ya = vuelo(a.salto!, l.t), r = m.a !== undefined ? this.buscar(m.a) : undefined, mio = l === this.yo; l.y = ya.y;
    if (!mio && l.t >= a.salto![0] && l.t - dt < a.salto![0]) { m.dir = l.giro; this.sucesos.push({ tipo: 'salta', de: l.id }); }
    if (r && l.t < cae) { m.x = r.x - Math.sin(m.dir) * 1.25; m.z = r.z - Math.cos(m.dir) * 1.25; if (Math.hypot(r.x - l.x, r.z - l.z) > .7) l.giro = hacia(l.giro, Math.atan2(r.x - l.x, r.z - l.z), dt * 8); }
    if (mio && r && l.t >= cae - .06 && l.t - dt < cae - .06 && (r.estado === 'libre' || r.estado === 'guardia' || r.estado === 'ataque' && !r.ataque!.rojo && r.tClip < r.ataque!.golpes[0].desde - .03) && this.azar() < Math.min(.97, FICHAS[r.tipo].aparta + .35 * (this.saltos - 1))) {
      // rueda a un lado y vuelve enseguida: quien falla la caída queda vendido
      const lado = this.azar() < .5 ? 1 : -1, sale = Math.atan2(r.x - l.x, r.z - l.z) + lado * 1.3; this.pasa(r, 'esquiva'); r.giro = sale; r.v = 0; r.rumbo = undefined; this.anima(r, 'Roll', .07, 1.02 / RUEDA); r.quiere = FICHAS[r.tipo].ataques[0][0]; m.a = undefined; this.sucesos.push({ tipo: 'rueda', de: r.id });
    }
    if (ya.x > antes.x) { const k = (ya.x - antes.x) / (1 - antes.x); l.x += (m.x - l.x) * k; l.z += (m.z - l.z) * k; }
    if (l.t >= toca && l.t - dt < toca) { this.sucesos.push({ tipo: 'cae', de: l.id }); if (mio && !l.tocados.size) this.reposo = 1; }      // fallar la caída corta el aliento
  }
  private reboto(o: Orden, quiere?: Boton | 'saltar' | 'esquivar') {
    const yo = this.yo; if (yo.t < .24) return;
    if (quiere === 'esquivar') this.ruedo(o); else if (quiere === 'saltar') this.salto(o); else if (quiere) { if (quiere !== 'fuerte' || !this.remato()) this.ataco(this.heroe.inicia[quiere], o); } else if (o.guardia) this.alza();
  }
  /** el rival rendido al que se llega de un paso */
  rendidoCerca() { let mejor: Luchador | undefined, d = LLEGA; for (const r of this.rivales) if (r.estado === 'rendido') { const x = Math.hypot(r.x - this.yo.x, r.z - this.yo.z); if (x < d) { d = x; mejor = r; } } return mejor; }
  private remato() {
    const r = this.rendidoCerca(), yo = this.yo; if (!r) return false; this.memoria = undefined; const dir = Math.atan2(r.x - yo.x, r.z - yo.z), s = Math.sin(dir), c = Math.cos(dir);
    // si al atravesarlo se saldría de la arena, los dos se corren hacia dentro
    const paso = { x: r.x + s * 1.75, z: r.z + c * 1.75 };
    this.limita(paso, .2);
    const ex = paso.x - s * 1.75, ez = paso.z - c * 1.75;
    this.remate = { a: r.id, dir, t: 0, yo: [yo.x, yo.z, ex - s * 1.4, ez - c * 1.4], el: [r.x, r.z, ex, ez] };
    this.empieza(yo, this.heroe.remate[0]); yo.giro = dir; yo.v = 0; r.giro = dir + Math.PI; r.estado = 'rematado'; r.t = 0; return true;
  }
  /** lleva a los dos a su sitio en el primer instante, y encadena los dos tajos */
  private coloca(dt: number) {
    const m = this.remate!, yo = this.yo, r = this.buscar(m.a), antes = m.t; m.t += dt; if (!r) { this.remate = undefined; return; }
    const x = (t: number) => { const u = Math.min(1, t / .20); return u * u * (3 - 2 * u); }, k = x(m.t) - x(antes);
    if (k > 0) { yo.x += (m.yo[2] - m.yo[0]) * k; yo.z += (m.yo[3] - m.yo[1]) * k; r.x += (m.el[2] - m.el[0]) * k; r.z += (m.el[3] - m.el[1]) * k; }
    const [uno, dos] = this.heroe.remate; if (yo.nombreAtaque === uno && yo.tClip >= ATAQUES[uno].fin - .005) this.empieza(yo, dos);
    else if (yo.nombreAtaque !== uno && (yo.estado !== 'ataque' || yo.tClip > ATAQUES[dos].libre!)) this.remate = undefined;
  }
  private corta(n: 1 | 2) {
    const m = this.remate!, yo = this.yo, r = this.buscar(m.a)!, mata = !FICHAS[r.tipo].jefe || r.vida <= DANO_REMATE, dano = n === 1 ? 0 : mata ? r.vida : DANO_REMATE, ultimo = n === 2 && mata && this.vivos().length === 1;
    this.sucesos.push({ tipo: 'remate', de: yo.id, a: r.id, n, dano, ultimo, x: r.x, z: r.z }); this.pesa(n === 1 ? 'remate1' : 'remate2'); if (n === 1) return;
    r.vida -= dano; r.temple = r.desequilibrio = 0;
    if (mata) this.mata(r, true); else { this.derriba(r); r.dura = 0; this.enfada(r); } if (ultimo) this.lento = .5;
  }
  /** a media vida el jefe se quita las cortesías */
  private enfada(q: Luchador) { if (q.furia || !FICHAS[q.tipo].furia || q.vida > q.vidaMax / 2) return; q.furia = true; q.espera = Math.min(q.espera, .6); this.sucesos.push({ tipo: 'furia', de: q.id }); }
  private mata(q: Luchador, rendido = false) { this.pasa(q, 'muerto'); q.quiere = undefined; q.v = 0; this.anima(q, 'Death01', rendido ? .75 : .05, 1.1); this.sucesos.push({ tipo: 'muerte', de: q.id }); if (q !== this.yo) this.bajas++; }
  private ruedo(o: Orden) {
    this.memoria = undefined; if (!this.gasta(20)) return false;
    if (o.mx || o.mz) this.yo.giro = Math.atan2(o.mx, o.mz);
    this.pasa(this.yo, 'esquiva'); this.anima(this.yo, 'Roll', .07, 1.02 / RUEDA); this.sucesos.push({ tipo: 'rueda', de: this.yo.id }); return true;
  }
  private muevoYo(dt: number, o: Orden) {
    const yo = this.yo, quiere = this.memoria?.que, pega = quiere === 'saltar' || quiere === 'esquivar' ? undefined : quiere, anda = Math.hypot(o.mx, o.mz) > .15;
    if (yo.estado === 'muerto') return; this.contra = Math.max(0, this.contra - dt);
    if ((this.reposo -= dt) <= 0) this.aguante = Math.min(this.aguanteMax, this.aguante + dt * 30 * (yo.estado === 'guardia' ? .35 : 1));
    if (this.fijado !== undefined && this.buscar(this.fijado)?.estado === 'muerto') this.fijado = this.cerca(14)?.id;
    if (yo.estado === 'ataque') {
      const a = yo.ataque!, ultimo = a.golpes[a.golpes.length - 1].hasta;
      if (quiere === 'fuerte' && (yo.tClip > ultimo || yo.t < .09) && this.remato()) return;
      if (yo.nombreAtaque === this.heroe.salta && yo.t > .09 && yo.tClip < a.libre!) return;       // en el aire no hay vuelta atrás, y si se falla se paga
      if (quiere === 'saltar' && (yo.tClip > ultimo || yo.t < .09 && yo.nombreAtaque !== this.heroe.salta) && this.salto(o)) return;
      if (quiere === 'esquivar' && (yo.tClip > ultimo || yo.t < .09)) { if (this.ruedo(o)) return; }
      if (o.guardia && (yo.tClip > ultimo || yo.t < .09 && !this.alzada)) { this.alza(); return; }
      const sigue = pega ? a.sigue?.[pega] ?? (a.libre && yo.tClip > a.libre ? this.heroe.inicia[pega] : undefined) : undefined;
      if (sigue && yo.tClip >= (a.enlace ?? a.libre ?? a.fin) && this.ataco(sigue, o)) return;
      if (a.libre && yo.tClip > a.libre && (anda || o.guardia)) this.pasa(yo, 'libre');
    }
    if (yo.estado === 'rebote') { this.reboto(o, quiere); return; }
    if (yo.estado === 'caido' && yo.t > .5 && quiere === 'esquivar' && this.ruedo(o)) return;
    if (yo.estado === 'guardia') {
      const a = this.amenaza(), r = a ? Math.atan2(a.x - yo.x, a.z - yo.z) : this.apunta({ ...o, mx: 0, mz: 0 }, 6); yo.giro = hacia(yo.giro, r, dt * 9); yo.v = 0; if (yo.tClip > .52) yo.ritmo = 0;
      if (quiere === 'esquivar' && this.ruedo(o)) return;
      if (quiere === 'fuerte' && this.remato()) return;
      if (o.guardia && !this.alzada && yo.t > .1) { this.alza(); return; }      // volver a pulsar es volver a parar
      if (quiere === 'saltar' && yo.t > .12 && this.salto(o)) return;
      if (pega && (yo.t > .12 || this.contra > 0) && this.ataco(this.conQue(pega), o)) return;
      if (!o.guardia && yo.t > .22) this.pasa(yo, 'libre');
    }
    if (yo.estado !== 'libre') return;
    if (quiere === 'esquivar' && this.ruedo(o)) return;
    if (this.contra > 0 && pega && this.conQue(pega) === this.heroe.replica && (pega === 'fuerte' && this.remato() || this.ataco(this.heroe.replica!, o))) return;
    if (quiere === 'arma' && this.ataco(this.heroe.inicia.arma, o)) return;
    if (quiere === 'ligero' && this.ataco(o.correr && yo.v > 5 ? this.heroe.embiste : this.heroe.inicia.ligero, o)) return;
    if ((quiere === 'puno' || quiere === 'pie' || quiere === 'tecnica') && this.ataco((quiere !== 'puno' || this.heroe.puno) && o.correr && yo.v > 5 ? this.heroe.arrolla : this.heroe.inicia[quiere], o)) return;
    if (quiere === 'saltar' && this.salto(o)) return;
    if (quiere === 'fuerte' && (this.remato() || o.correr && yo.v > 5 && this.salto(o) || this.ataco(this.heroe.inicia.fuerte, o))) return;
    if (o.guardia) { this.alza(); return; }
    const corre = o.correr && anda && this.aguante > 0; if (corre && this.fase === 'lucha') { this.aguante = Math.max(0, this.aguante - dt * 9); this.reposo = Math.max(this.reposo, .3); if (!this.aguante) this.reposo = 1; }
    const tope = anda ? (corre ? CORRER : FICHAS[yo.tipo].paso * Math.min(1, Math.hypot(o.mx, o.mz))) : 0;
    const rival = !corre && this.fijado !== undefined ? this.buscar(this.fijado) : undefined, rumbo = Math.atan2(o.mx, o.mz);
    if (rival) { yo.giro = hacia(yo.giro, Math.atan2(rival.x - yo.x, rival.z - yo.z), dt * 11); if (anda) yo.rumbo = yo.rumbo === undefined || yo.v < .4 ? rumbo : hacia(yo.rumbo, rumbo, dt * 16); }
    else { if (yo.rumbo !== undefined) { if (yo.v > .4 && anda) yo.giro = yo.rumbo; yo.rumbo = undefined; } if (anda) yo.giro = hacia(yo.giro, rumbo, dt * 13); }
    yo.v += Math.max(-dt * 32, Math.min(dt * 24, tope - yo.v)); this.camina(yo);
  }

  /** Levanta la guardia. Aporrear el botón no sirve: si la anterior no paró nada, la siguiente apenas tiene margen. */
  private alza() { const yo = this.yo; this.ventana = this.tiempo - this.alzo < .45 ? .03 : PARADA; this.alzo = this.tiempo; this.pasa(yo, 'guardia'); this.anima(yo, this.heroe.guardia, .05, 3); yo.serie++; yo.v = 0; const r = this.amenaza(); if (r) yo.giro = Math.atan2(r.x - yo.x, r.z - yo.z); }
  /** el rival cuyo golpe está más cerca de llegar */
  private amenaza() { let mejor: Luchador | undefined, falta = .7; for (const r of this.rivales) if (r.estado === 'ataque' && r.ataque && Math.hypot(r.x - this.yo.x, r.z - this.yo.z) < 3.6) for (const h of r.ataque.golpes) if (h.hasta > r.tClip) { const f = cuando(r.ataque.curva, h.desde) - r.t; if (f < falta) { falta = f; mejor = r; } break; } return mejor; }

  // ------------------------------------------------------------------ los rivales
  private piensa(r: Luchador, dt: number) {
    if (r.estado === 'muerto') return;
    const f = FICHAS[r.tipo], { ataques, descanso } = r.furia ? f.furia! : f, yo = this.yo, dx = yo.x - r.x, dz = yo.z - r.z, d = Math.hypot(dx, dz), mira = Math.atan2(dx, dz); r.espera -= dt; r.desequilibrio = Math.max(0, r.desequilibrio - dt * 9); r.harto -= dt; if ((r.sereno += dt) > 4 && r.estado !== 'rendido') r.temple = Math.max(0, r.temple - dt * .3); if (this.remate) { r.quiere = undefined; r.espera = Math.max(r.espera, .7); } if (r.estado === 'libre' && r.t > 1.2) r.racha = 0;
    if (r.estado === 'ataque') { const a = r.ataque!; if (a.rojo) { if (r.tClip < a.golpes[0].desde - .119) r.giro = hacia(r.giro, mira, dt * 3.2); } else if (r.tClip < a.golpes[0].desde - .02) r.giro = hacia(r.giro, mira, dt * 4.5); else if (a.golpes.some(x => r.tClip < x.desde)) r.giro = hacia(r.giro, mira, dt * 1.6); return; }
    if (r.estado === 'guardia') { r.giro = hacia(r.giro, mira, dt * 6); if (r.tClip > .52) r.ritmo = 0; if (r.t > r.dura) this.pasa(r, 'libre'); return; }
    if (r.estado !== 'libre') return;
    if (yo.estado === 'muerto') { r.v = Math.max(0, r.v - dt * 14); this.camina(r); return; }
    // ve venir un golpe y levanta la guardia
    if (yo.estado === 'ataque' && yo.t < dt * 1.5 && d < 2.6 && this.azar() < f.guardia) { this.pasa(r, 'guardia'); r.dura = .55 + this.azar() * .5; r.v = 0; r.giro = mira; this.anima(r, 'Sword_Block', .05, 3); return; }
    if (r.furia && f.furia!.ruge && !r.rugio) { r.rugio = true; r.quiere = f.furia!.ruge; }
    if (r.harto > 0 && !r.quiere && d < 3.2) r.quiere = ataques[0][0];
    const atacan = this.rivales.filter(x => x !== r && x.estado !== 'muerto' && (x.estado === 'ataque' || x.quiere)).length, caben = this.oleada >= 4 ? 2 : 1;
    if (!r.quiere && r.espera <= 0 && atacan < caben && this.fase === 'lucha') { let n = this.azar() * ataques.reduce((s, x) => s + x[1], 0); r.quiere = ataques.find(x => (n -= x[1]) < 0)![0]; if (atacan && r.quiere === 'rojo') r.quiere = ataques[0][0]; }
    let meta = { x: yo.x, z: yo.z }, para = 0;
    if (r.quiere) {
      const a = ATAQUES[r.quiere], entra = a.lejos ?? a.golpes[0].alcance * f.escala + (a.golpes.length > 1 ? .2 : (a.avance?.[2] ?? 0) * .7) - .3; para = entra;
      if (d < entra) { const n = r.quiere; r.quiere = undefined; r.espera = descanso[0] + this.azar() * (descanso[1] - descanso[0]); r.giro = mira; r.v = 0; this.empieza(r, n); this.sucesos.push({ tipo: 'aviso', de: r.id, rojo: !!a.rojo }); return; }
    } else {                                                // espera su turno a distancia y cambia de sitio de vez en cuando
      if (this.azar() < dt * .35) r.puesto += (this.azar() - .5) * 2.4; const lejos = 3.7;
      meta = { x: yo.x + Math.sin(r.puesto) * lejos, z: yo.z + Math.cos(r.puesto) * lejos }; this.limita(meta,.5); para = .35;
    }
    const mx = meta.x - r.x, mz = meta.z - r.z, m = Math.hypot(mx, mz), anda = m > para + (r.v > .2 || r.quiere ? 0 : .6);
    const tope = anda ? (r.quiere || d > 6 ? f.paso : ANDAR) : 0; r.v += Math.max(-dt * 18, Math.min(dt * 12, tope - r.v));
    // corre de frente, pero rodea sin dejar de mirarte: las piernas van por su lado (cuerpo.ts)
    const rumbo = Math.atan2(mx, mz), ronda = !r.quiere && d < 6;
    if (anda) r.rumbo = ronda ? rumbo : undefined;
    r.giro = hacia(r.giro, !anda || ronda ? mira : rumbo, dt * 7); this.camina(r);
  }

  // ------------------------------------------------------------------ comunes a todos
  private camina(l: Luchador) {
    if (l.vuelta && l.v < .3) return;                       // termina de recoger la espada
    l.vuelta = 0; const clip = l.v > 5.4 ? 'Sprint_Loop' : l.v > 2 ? 'Jog_Fwd_Loop' : l.v > .25 ? 'Walk_Loop' : 'Sword_Idle';
    if (l.clip !== clip) this.anima(l, clip, 0);          // la zancada la ajusta cuerpo.ts
  }
  private fisica(l: Luchador, dt: number) {
    l.t += dt; const antes = l.tClip, a = l.ataque; l.tClip = a && l.estado === 'ataque' ? Math.max(antes, enCurva(a.curva, l.t)) : antes + dt * l.ritmo;
    let v = l.v; if (l.y > 0 && l.estado !== 'rebote' && !(l.estado === 'ataque' && a?.salto)) l.y = Math.max(0, l.y - 9 * dt);
    if (l.estado === 'ataque' && a) {
      v = 0; const quien = l === this.yo ? this.vivos() : [this.yo];
      if (a.avance) { const [t0, t1, m] = a.avance, tramo = Math.max(0, Math.min(l.tClip, t1) - Math.max(antes, t0)) / (t1 - t0) * m; if (tramo > 0 && (this.remate && l === this.yo || !quien.some(q => this.delante(l, q, 1.05)))) { l.x += Math.sin(l.giro) * tramo; l.z += Math.cos(l.giro) * tramo; } }
      if (a.salto && l.cae) this.vuela(l, a, dt);
      if (a.brinco) (['salta', 'cae'] as const).forEach((tipo, k) => { if (antes < a.brinco![k] && l.tClip >= a.brinco![k]) this.sucesos.push({ tipo, de: l.id }); });
      if (a.suelo) for (const da of a.suelos ? [a.suelo, ...a.suelos] : [a.suelo]) if (antes < da[0] && l.tClip >= da[0]) { const [, z, x, fuerza] = da, k = FICHAS[l.tipo].escala, s = Math.sin(l.giro), c = Math.cos(l.giro); this.sucesos.push({ tipo: 'suelo', de: l.id, x: l.x + (s * z + c * x) * k, z: l.z + (c * z - s * x) * k, dir: l.giro, fuerza: fuerza * k }); }
      a.golpes.forEach((h, i) => {
        if (this.especial && l === this.yo) return;      // sus cortes los lleva `dirige`
        if (!h.fuego && antes < h.desde - SILBA && l.tClip >= h.desde - SILBA) this.sucesos.push({ tipo: 'corte', de: l.id, fuerte: !!h.fuerte });
        if (l.tClip < h.desde || antes > h.hasta) return;
        if (this.remate && l === this.yo) { if (!l.tocados.has('remate')) { l.tocados.add('remate'); this.corta(l.nombreAtaque === this.heroe.remate[0] ? 1 : 2); } return; }
        for (const q of quien) { const k = i + ':' + q.id; if (l.estado === 'ataque' && q.estado !== 'muerto' && !l.tocados.has(k) && this.alcanza(l, q, h.fuego ? { ...h, alcance: h.alcance * Math.min(1, (l.tClip - h.desde) / (h.hasta - h.desde) + .15) } : a.rojo && this.libra(q) ? { ...h, alcance: h.alcance + .9, arco: 1.6 } : h)) { l.tocados.add(k); this.hiere(l, q, h); } }
      });
      if (l.estado === 'ataque' && a.salto && l.tocados.size && l.tClip >= a.golpes[0].hasta) { this.pasa(l, 'rebote'); l.v = 0; this.anima(l, 'NinjaJump_Land', 0, 1); l.serie++; }
      if (l.estado === 'ataque' && l.abierto && l.tClip > a.golpes[a.golpes.length - 1].hasta + .12 && !this.gastaTemple(l, 1)) this.aturde(l, 1.7);
      if (l.estado === 'ataque' && l.tClip >= a.fin && !(this.especial && l === this.yo) && !(this.remate && l === this.yo && l.nombreAtaque === this.heroe.remate[0]) /* al primer tajo del remate siempre lo sigue el segundo */) { this.pasa(l, 'libre'); l.v = 0; if (a.vuelta) { this.anima(l, a.vuelta, 0, 1); l.vuelta = 1; } }
    } else if (l.estado === 'rebote') {
      const u = Math.min(1, l.t / REBOTE); v = 0; l.y = 2 * u * (1 - u); const s = 5.6 * (1 - u) * dt; l.x -= Math.sin(l.giro) * s; l.z -= Math.cos(l.giro) * s; if (u >= 1) { this.pasa(l, 'libre'); l.v = 0; }
    } else if (l.estado === 'esquiva') {
      const x = l.t / RUEDA; v = 0; const s = 7.6 * (1 - x * x * .75) * dt; l.x += Math.sin(l.giro) * s; l.z += Math.cos(l.giro) * s; if (x >= 1) { this.pasa(l, 'libre'); l.v = 3; }
    } else if (l.estado === 'herido' || l.estado === 'aturdido') { v = 0; if (l.estado === 'aturdido' && l.t > .1) l.tClip = .053 + .017 * Math.sin(l.t * 5); if (l.t >= l.dura) { this.pasa(l, 'libre'); l.v = 0; } }
    else if (l.estado === 'rendido' || l.estado === 'rematado') { v = 0; l.tClip = .93 + .012 * Math.sin(l.t * 3.6); if (l.estado === 'rendido' && l.t >= l.dura) { l.temple = 0; l.harto = 1.4; this.pasa(l, 'libre'); l.v = 0; } }
    else if (l.estado === 'caido') { v = 0; if (l.t > EN_PIE && l.clip !== 'LayToIdle') this.anima(l, 'LayToIdle', .1, 1.4 / (CAIDO - EN_PIE)); if (l.t >= CAIDO) { this.pasa(l, 'libre'); l.v = 0; } }
    else if (l.estado === 'libre' && l.vuelta && l.tClip > .95) l.vuelta = 0;
    else if (l.estado === 'muerto') v = 0;
    const va = l.rumbo ?? l.giro; l.x += (Math.sin(va) * v + l.ex) * dt; l.z += (Math.cos(va) * v + l.ez) * dt; const f = Math.exp(-7 * dt); l.ex *= f; l.ez *= f;
    this.limita(l);
  }
  protected limita(l: { x: number; z: number }, margen = 0) {
    const r = Math.hypot(l.x, l.z), limite = RADIO - margen;
    if (r > limite) { l.x *= limite / r; l.z *= limite / r; }
  }
  private delante(l: Luchador, q: Luchador, d: number) { const dx = q.x - l.x, dz = q.z - l.z; return Math.hypot(dx, dz) < d && Math.abs(giroCorto(Math.atan2(dx, dz) - l.giro)) < 1; }
  alcanza(l: Luchador, q: Luchador, h: Golpe) {
    const dx = q.x - l.x, dz = q.z - l.z, d = Math.hypot(dx, dz);
    return d < h.alcance * FICHAS[l.tipo].escala + CUERPO * .6 && (d < .6 || Math.abs(giroCorto(Math.atan2(dx, dz) - l.giro)) < h.arco);
  }
  /** a media voltereta o bien alto, los golpes pasan de largo */
  private libra(q: Luchador) { return q.estado === 'esquiva' && q.t > INMUNE[0] && q.t < INMUNE[1] || q.y > ALTO; }
  private hiere(l: Luchador, q: Luchador, h: Golpe) {
    const dir = Math.atan2(q.x - l.x, q.z - l.z), x = q.x - Math.sin(dir) * .35, z = q.z - Math.cos(dir) * .35, mio = l === this.yo;
    if (q.estado === 'caido' || q.estado === 'rematado' || (this.remate || this.especial) && q === this.yo) return;                       // en el suelo nadie remata
    const rojo = !!l.ataque?.rojo; if (this.libra(q)) { this.sucesos.push({ tipo: 'esquiva', de: q.id }); if (rojo) { l.abierto = true; this.sucesos.push({ tipo: 'abierto', de: l.id }); } if (q === this.yo && q.estado === 'esquiva') { this.lento = .4; if (this.heroe.replica) this.contra = 1; this.gana(ESPECIAL.porEsquiva); this.aguante = Math.min(this.aguanteMax, this.aguante + 14); } return; }
    if (q.estado === 'rebote' && q.t < .15) return;
    if (q.estado === 'guardia' && !rojo && !h.bajo && Math.abs(giroCorto(dir + Math.PI - q.giro)) < 1.25) {
      if (q === this.yo && q.t < this.ventana) { this.alzo = -9; this.sucesos.push({ tipo: 'parada', de: q.id, a: l.id, x, z }); this.pesa('parada'); if (this.heroe.replica) this.contra = .8; this.gana(ESPECIAL.porParada); this.aguante = Math.min(this.aguanteMax, this.aguante + 10); q.ex += Math.sin(dir) * 1.4; q.ez += Math.cos(dir) * 1.4; l.ex -= Math.sin(dir) * .9; l.ez -= Math.cos(dir) * .9; this.gastaTemple(l, 1); return; }
      this.sucesos.push({ tipo: 'bloqueo', de: q.id, a: l.id, x, z }); q.ex += Math.sin(dir) * h.empuje * .6; q.ez += Math.cos(dir) * h.empuje * .6; this.pesa('roce');
      if (q === this.yo) { this.aguante -= h.dano * this.heroe.cubre; this.reposo = .7; if (this.aguante <= 0) { this.aguante = 0; this.aturde(q, .9); } } else if (h.fuerte) this.aturde(q, 1.1);
      return;
    }
    const critico = q.estado === 'aturdido' || q.estado === 'rendido'; let dano = h.dano * (critico ? 1.6 : 1); dano = Math.round(dano * (.94 + this.azar() * .12));
    if (mio) this.gana(Math.min(dano, q.vida) * ESPECIAL.porDano);
    q.vida = Math.max(0, q.vida - dano); q.ex += Math.sin(dir) * h.empuje / FICHAS[q.tipo].escala; q.ez += Math.cos(dir) * h.empuje / FICHAS[q.tipo].escala;
    this.sucesos.push({ tipo: 'golpe', de: l.id, a: q.id, dano, fuerte: !!h.fuerte, critico, x, z }); const pesado = !!h.fuerte || PESADO.test(l.nombreAtaque ?? ''); this.pesa(pesado ? critico ? 'castigo' : 'fuerte' : critico ? 'critico' : 'normal');
    if (!q.vida) { this.mata(q); if (q === this.yo || !this.vivos().length) { this.pesa('ultimo'); this.lento = .7; } return; }
    this.enfada(q);
    if (q.estado === 'rendido') return;                     // sigue de rodillas hasta que lo rematen o se rehaga
    if (mio && pesado && this.gastaTemple(q, l.nombreAtaque === this.heroe.salta ? .6 : .4)) return;
    if (q.ataque?.rojo) return;                             // lo encaja y sigue: el golpe rojo no se corta
    q.desequilibrio += dano; const firme = FICHAS[q.tipo].firmeza;
    if (critico) { if (h.fuerte && firme <= 60) this.derriba(q); return; }
    if (q !== this.yo && q.harto > 0 && !critico) return;       // se ha plantado: ya no se deja parar
    if (firme && q.desequilibrio < firme) return;           // sigue con lo suyo
    if (firme > 60) { q.desequilibrio = 0; this.aturde(q, 1.8); return; }
    q.desequilibrio = 0; q.quiere = undefined; if (h.fuerte) { this.derriba(q); return; }
    this.pasa(q, 'herido'); q.v = 0; q.dura = .34; this.anima(q, this.azar() < .5 ? 'Hit_Chest' : 'Hit_Head', 0, 1);
    if (q !== this.yo) { q.espera = Math.max(q.espera, .25 + this.azar() * .5); if (++q.racha >= 3) { q.racha = 0; q.harto = 2.2; } }
  }
  /** Las paradas cansan al rival sin cortarle la serie; al llegar a su temple se rinde. */
  private gastaTemple(l: Luchador, n: number) { if (l === this.yo || l.estado === 'rendido') return false; l.temple += n; l.sereno = 0; if (l.temple < FICHAS[l.tipo].temple - .01) return false; this.rinde(l); return true; }
  private rinde(l: Luchador) { const f = FICHAS[l.tipo]; this.pasa(l, 'rendido'); Object.assign(l, { dura: f.rendido, temple: f.temple, desequilibrio: 0, v: 0, ex: 0, ez: 0, quiere: undefined, clip: 'LayToIdle', tClip: .93, ritmo: 0 }); l.serie++; this.pesa('rendido'); this.sucesos.push({ tipo: 'rendido', de: l.id }); }
  private derriba(l: Luchador) { this.pasa(l, 'caido'); l.v = 0; l.quiere = undefined; l.racha = 0; l.espera = Math.max(l.espera, .5); this.anima(l, 'Hit_Knockback', 0, 1); }
  private aturde(l: Luchador, dura: number) { this.pasa(l, 'aturdido'); l.dura = dura; l.v = 0; l.quiere = undefined; l.serie++; l.clip = 'Hit_Knockback'; l.tClip = 0; l.ritmo = 1; this.sucesos.push({ tipo: 'aturdido', de: l.id }); }
  private separa() {
    const v = [this.yo, ...this.rivales].filter(l => l.estado !== 'muerto');
    for (let i = 0; i < v.length; i++) for (let j = i + 1; j < v.length; j++) {
      const a = v[i], b = v[j]; if ((this.remate || this.especial) && a === this.yo || a.y > .5 || b.y > .5 || a.estado === 'esquiva' && a.t < .4 || a.estado === 'caido' || b.estado === 'caido') continue; const dx = b.x - a.x, dz = b.z - a.z, d = Math.hypot(dx, dz) || .001, s = CUERPO * (FICHAS[a.tipo].escala + FICHAS[b.tipo].escala) - d;
      if (s > 0) { const k = a === this.yo ? .3 : .5; a.x -= dx / d * s * k; a.z -= dz / d * s * k; b.x += dx / d * s * (1 - k); b.z += dz / d * s * (1 - k); }
    }
  }

  // ------------------------------------------------------------------ oleadas
  protected turno(dt: number) {
    if (this.fase === 'lucha') {
      if (this.yo.estado === 'muerto') { this.fase = 'derrota'; this.sucesos.push({ tipo: 'derrota' }); }
      else if (!this.vivos().length) { this.fase = 'descanso'; this.falta = RESPIRO; this.fijado = undefined; }
    } else if (this.fase === 'descanso') {
      const sigue = this.oleada > 0 && this.oleada < this.oleadas.length, yo = this.yo;
      if (sigue) { yo.vida = Math.min(yo.vidaMax, yo.vida + yo.vidaMax * (this.oleada === this.oleadas.length - 1 ? 1 : ALIVIO) * Math.min(dt, this.falta) / RESPIRO); this.aguante = Math.min(this.aguanteMax, this.aguante + this.aguanteMax * dt / RESPIRO); }
      if ((this.falta -= dt) > 0) return;
      if (sigue) yo.vida = Math.round(yo.vida);
      if (this.oleada >= this.oleadas.length) { this.fase = 'victoria'; this.sucesos.push({ tipo: 'victoria' }); }
      else this.entran();
    }
  }
  private entran() {
    const quienes = this.oleadas[this.oleada++], frente = Math.atan2(-this.yo.x, -this.yo.z); this.rivales = this.rivales.filter(r => r.estado === 'muerto' && r.t < 3);
    // La primera oleada conserva el tiempo de aproximación de la plaza anterior.
    const entrada = this.oleada === 1 ? 10.9 : RADIO - 1;
    quienes.forEach((tipo, i) => { const a = frente + (i - (quienes.length - 1) / 2) * .55, x = Math.sin(a) * entrada, z = Math.cos(a) * entrada, r = this.nuevo(tipo, x, z, Math.atan2(-x, -z)); r.puesto = Math.atan2(x - this.yo.x, z - this.yo.z); r.espera += i * .9; this.rivales.push(r); });
    this.fase = 'lucha'; this.sucesos.push({ tipo: 'oleada', numero: this.oleada });
  }
  recoge() { const s = this.sucesos; this.sucesos = []; return s; }
}
