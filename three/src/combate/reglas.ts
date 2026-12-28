// Las reglas del combate, sin Three.js ni navegador: se prueban con `npm test` y servirán de guía para Unreal.
// Metros y segundos. Un ángulo 0 mira a +Z. Los tiempos de cada golpe son los de su animación, medidos con herramientas/medir-clips.mjs.

/** con qué se pega, si no es con la espada */
export type Arma = 'puno_l' | 'puno_r' | 'pie_l' | 'pie_r';
export interface Golpe { desde: number; hasta: number; alcance: number; /** medio arco, en radianes */ arco: number; dano: number; empuje: number; fuerte?: boolean; con?: Arma; /** va derecho al blanco: su estela se enrosca en lugar de barrer */ recto?: boolean; /** entra por debajo de la guardia */ bajo?: boolean }
/** Los cinco botones de ataque. */
export type Boton = 'ligero' | 'fuerte' | 'puno' | 'pie' | 'tecnica';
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
  suelo?: [number, number, number, number];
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
export const INICIA: Record<Boton, string> = { ligero: 'ligero1', fuerte: 'fuerte1', puno: 'puno1', pie: 'pie1', tecnica: 'tornado' };

export const ATAQUES: Record<string, Ataque> = {
  ligero1: { clip: 'Sword_Regular_A', ini: 0, fin: .46, coste: 7, golpes: [g(.24, .36, 1.95, 1.25, 14, 2.3)], enlace: .37, sigue: { ligero: 'ligero2', fuerte: 'fuerte1', puno: 'puno1', pie: 'pie1', tecnica: 'tornado' }, vuelta: 'Sword_Regular_A_Rec', avance: [.08, .33, .55], curva: [[0, 0], [.15, .11], [.23, .20], [.32, .37], [.44, .42], [.54, .46]] },
  ligero2: { clip: 'Sword_Regular_B', ini: 0, fin: .56, coste: 7, golpes: [g(.27, .41, 1.95, 1.25, 16, 2.3)], enlace: .44, sigue: { ligero: 'ligero3', fuerte: 'fuerte1', puno: 'puno3', pie: 'pie2', tecnica: 'tornado' }, vuelta: 'Sword_Regular_B_Rec', avance: [.10, .37, .55], curva: [[0, 0], [.15, .13], [.23, .23], [.33, .43], [.47, .50], [.58, .56]] },
  ligero3: { clip: 'Sword_Regular_C', ini: .15, fin: 1.87, coste: 10, golpes: [g(.64, .82, 2.1, 1.35, 28, 4.5, true)], libre: 1.08, avance: [.42, .78, .8], curva: [[0, .15], [.26, .42], [.42, .59], [.54, .84], [.82, 1.02], [1.25, 1.55], [1.5, 1.87]] },
  fuerte1: { clip: 'Sword_Heavy_Combo', ini: 0, fin: .92, coste: 13, golpes: [g(.48, .62, 2.15, 1.4, 27, 2.5)], enlace: .77, sigue: { fuerte: 'fuerte2', ligero: 'ligero1' }, libre: .77, avance: [.22, .58, .8], curva: [[0, 0], [.24, .28], [.38, .43], [.48, .64], [.68, .76], [.90, .92]] },
  fuerte2: { clip: 'Sword_Heavy_Combo', ini: .77, fin: 1.55, coste: 13, golpes: [g(1.13, 1.29, 2.15, 1.4, 29, 2.5)], enlace: 1.42, sigue: { fuerte: 'fuerte3' }, libre: 1.42, avance: [.93, 1.25, .8], curva: [[0, .77], [.20, .98], [.31, 1.09], [.41, 1.30], [.60, 1.42], [.78, 1.55]] },
  fuerte3: { clip: 'Sword_Heavy_Combo', ini: 1.42, fin: 3.87, coste: 18, golpes: [g(1.80, 1.97, 2.2, 1.6, 24, 1.5), g(2.59, 2.76, 2.3, 1.2, 46, 6.5, true)], libre: 3.15, avance: [2.18, 2.65, 1.1], suelo: [2.66, 1.5, 0, 1], curva: [[0, 1.42], [.22, 1.67], [.31, 1.77], [.41, 1.98], [.68, 2.36], [.86, 2.54], [.97, 2.78], [1.30, 3.0], [1.95, 3.87]] },
  embestida: { clip: 'Sword_Dash', ini: 0, fin: 1.44, coste: 16, golpes: [g(.31, .50, 2.1, 1.3, 32, 5.5, true)], libre: .90, avance: [.05, .45, 3.2], curva: [[0, 0], [.13, .12], [.22, .26], [.34, .52], [.64, .74], [1.12, 1.44]] },

  // Puño y pie (las animaciones están en marcial.ts). Más rápidos y baratos que la espada, pero hay que acercarse más.
  puno1: { clip: 'Marcial_Jab', ini: 0, fin: .60, coste: 4, golpes: [m('puno_l', .18, .28, 1.35, .8, 8, 1.4)], enlace: .34, sigue: { puno: 'puno2', pie: 'pie2', tecnica: 'dragon', ligero: 'ligero1', fuerte: 'fuerte1' }, libre: .42, avance: [.06, .22, .35], curva: [[0, 0], [.09, .09], [.13, .21], [.20, .30], [.30, .42], [.44, .60]] },
  puno2: { clip: 'Marcial_Directo', ini: 0, fin: .68, coste: 4, golpes: [m('puno_r', .20, .31, 1.4, .8, 10, 1.6)], enlace: .38, sigue: { puno: 'puno3', pie: 'pie1', tecnica: 'dragon', ligero: 'ligero1', fuerte: 'fuerte1' }, libre: .48, avance: [.08, .24, .35], curva: [[0, 0], [.10, .10], [.15, .23], [.23, .33], [.34, .48], [.50, .68]] },
  puno3: { clip: 'Marcial_Gancho', ini: 0, fin: .74, coste: 5, golpes: [m('puno_l', .245, .34, 1.35, 1.1, 12, 2)], enlace: .43, sigue: { puno: 'puno4', pie: 'pie2', tecnica: 'dragon', ligero: 'ligero1', fuerte: 'fuerte1' }, libre: .54, avance: [.10, .27, .35], curva: [[0, 0], [.13, .12], [.20, .27], [.29, .37], [.42, .54], [.60, .74]] },
  puno4: { clip: 'Marcial_Reves', ini: 0, fin: .90, coste: 9, golpes: [m('puno_r', .37, .47, 1.5, 1.4, 24, 4.5, true)], sigue: { tecnica: 'barrido' }, enlace: .56, libre: .64, avance: [.12, .37, .6], curva: [[0, 0], [.15, .12], [.28, .28], [.35, .43], [.44, .50], [.60, .68], [.80, .90]] },
  pie1: { clip: 'Marcial_Frontal', ini: 0, fin: .68, coste: 7, golpes: [{ ...m('pie_l', .23, .33, 1.65, .75, 14, 3.4), recto: true }], enlace: .43, sigue: { pie: 'pie2', puno: 'puno2', tecnica: 'barrido', ligero: 'ligero1', fuerte: 'fuerte1' }, libre: .52, avance: [.03, .24, .5], curva: [[0, 0], [.14, .13], [.21, .26], [.30, .34], [.42, .46], [.60, .68]] },
  pie2: { clip: 'Marcial_Circular', ini: 0, fin: .80, coste: 9, golpes: [m('pie_r', .29, .41, 1.7, 1.2, 19, 2.6)], enlace: .52, sigue: { pie: 'pie3', puno: 'puno3', tecnica: 'barrido', ligero: 'ligero1', fuerte: 'fuerte1' }, libre: .62, avance: [.05, .28, .5], curva: [[0, 0], [.16, .13], [.25, .25], [.32, .38], [.40, .45], [.51, .56], [.70, .80]] },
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
  luna: { clip: 'Sword_Heavy_Combo', ini: 1.42, fin: 2.12, coste: 0, golpes: [g(1.80, 1.97, 2.4, 2.2, 28, 6, true)], rojo: true, avance: [1.70, 1.95, 2.2], curva: [[0, 1.42], [.42, 1.60], [.96, 1.75], [1.09, 1.98], [1.40, 2.04], [1.95, 2.12]] }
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

export type Tipo = 'guerrero' | 'recluta' | 'veterano' | 'campeon' | 'kitsune';
interface Ficha { nombre: string; vida: number; paso: number; escala: number; /** daño seguido que aguanta sin perder el ataque */ firmeza: number; /** paradas que aguanta antes de rendirse, y segundos que pasa rendido */ temple: number; rendido: number; ataques: [string, number][]; descanso: [number, number]; guardia: number; /** probabilidad de apartarse de un salto; sube si se repiten */ aparta: number;
  /** solo los jefes: lo que se dice de él al entrar. No caen de un solo remate */ jefe?: string;
  /** a media vida cambia de golpes y descansa menos */ furia?: { ataques: [string, number][]; descanso: [number, number] } }
export const FICHAS: Record<Tipo, Ficha> = {
  guerrero: { nombre: 'Guerrero', vida: 120, paso: 4.8, escala: 1, firmeza: 0, temple: 0, rendido: 0, ataques: [], descanso: [0, 0], guardia: 0, aparta: 0 },
  recluta: { nombre: 'Recluta', vida: 74, paso: 3.9, escala: .98, firmeza: 0, temple: 2, rendido: 3.4, ataques: [['tajo', 2], ['doblete', 2], ['punetazo', 1]], descanso: [1.3, 2.6], guardia: 0, aparta: .1 },
  veterano: { nombre: 'Veterano', vida: 94, paso: 4.3, escala: 1.02, firmeza: 30, temple: 3, rendido: 3.8, ataques: [['tajo', 2], ['serie', 2], ['zarpazo', 1], ['rojo', 1.2]], descanso: [1, 2.1], guardia: .4, aparta: .35 },
  campeon: { nombre: 'El Campeón', vida: 330, paso: 4.5, escala: 1.16, firmeza: 95, temple: 5, rendido: 4.4, ataques: [['serie', 2], ['zarpazo', 2], ['vendaval', 2], ['rojo', 2]], descanso: [.7, 1.5], guardia: .18, aparta: .4, jefe: 'El dueño de la arena' },
  kitsune: { nombre: 'Kitsune', vida: 290, paso: 4.9, escala: 1.14, firmeza: 95, temple: 5, rendido: 4.4, ataques: [['danza', 2.2], ['iai', 1.8], ['coletazo', 1.6], ['rojo', 1.2], ['acecho', 1]], descanso: [.8, 1.6], guardia: .22, aparta: .5, jefe: 'La máscara del zorro blanco',
    furia: { ataques: [['danza', 1.8], ['acecho', 1.8], ['luna', 1.8], ['iai', 1.8], ['coletazo', 1.2]], descanso: [.5, 1.1] } }
};
export const OLEADAS: Tipo[][] = [['recluta'], ['recluta', 'recluta'], ['veterano', 'recluta'], ['veterano', 'veterano'], ['campeon'], ['kitsune']];
export const RADIO = 16, CUERPO = .42, CORRER = 7.6, ANDAR = 1.5;

/** parte de la vida que se recupera, poco a poco, al vencer cada oleada; el aguante vuelve entero. Antes de la última se recupera toda */
export const ALIVIO = .6;
const RESPIRO = 2.4;

export type Estado = 'libre' | 'ataque' | 'rebote' | 'esquiva' | 'guardia' | 'herido' | 'caido' | 'aturdido' | 'rendido' | 'rematado' | 'muerto';
export interface Luchador {
  id: number; tipo: Tipo; x: number; z: number; /** metros sobre el suelo */ y: number; giro: number; /** velocidad propia y la que le dan los golpes */ v: number; ex: number; ez: number;
  vida: number; vidaMax: number; estado: Estado; /** segundos en este estado */ t: number;
  clip: string; tClip: number; /** cambia al empezar cada animación */ serie: number;
  ataque?: Ataque; nombreAtaque?: string; tocados: Set<string>; desequilibrio: number; /** paradas acumuladas, y segundos desde la última */ temple: number; sereno: number; dura: number; ritmo: number;
  /** dónde va a caer, desde qué rumbo saltó y sobre quién */ cae?: { x: number; z: number; dir: number; a?: number };
  // solo los rivales
  /** le han esquivado el golpe rojo: queda vendido al acabarlo */ abierto?: boolean;
  espera: number; puesto: number; quiere?: string; vuelta: number; /** hacia dónde camina, si no es hacia donde mira */ rumbo?: number; /** golpes seguidos recibidos, y cuánto le queda de no dejarse parar */ racha: number; harto: number; /** pasó de media vida */ furia?: boolean;
}
export interface Orden { mx: number; mz: number; correr: boolean; guardia: boolean; ligero?: boolean; fuerte?: boolean; /** M */ puno?: boolean; /** coma */ pie?: boolean; /** punto */ tecnica?: boolean; saltar?: boolean; esquivar?: boolean; fijar?: boolean }
export type Suceso =
  | { tipo: 'corte'; de: number; fuerte: boolean } | { tipo: 'aviso'; de: number; rojo: boolean } | { tipo: 'salta' | 'cae' | 'abierto'; de: number }
  | { tipo: 'suelo'; de: number; x: number; z: number; dir: number; fuerza: number }
  | { tipo: 'golpe'; de: number; a: number; dano: number; fuerte: boolean; critico: boolean; x: number; z: number }
  | { tipo: 'bloqueo' | 'parada'; de: number; a: number; x: number; z: number } | { tipo: 'esquiva' | 'rueda' | 'muerte' | 'cansado' | 'aturdido' | 'rendido' | 'furia'; de: number }
  | { tipo: 'remate'; de: number; a: number; n: 1 | 2; dano: number; ultimo: boolean; x: number; z: number }
  | { tipo: 'oleada'; numero: number } | { tipo: 'victoria' } | { tipo: 'derrota' };

const TAU = Math.PI * 2;
export const giroCorto = (a: number) => { a = (a + Math.PI) % TAU; return a < 0 ? a + Math.PI : a - Math.PI; };
const hacia = (a: number, b: number, tope: number) => { const d = giroCorto(b - a); return a + Math.max(-tope, Math.min(tope, d)); };
/** la hoja se oye y se ve un poco antes de llegar */
export const SILBA = .06;
/** Lo que pesa cada golpe: [segundos con la imagen parada, segundos casi quieta con las chispas vivas]. */
export const PESO = { roce: [.035, 0], normal: [.05, 0], parada: [.07, 0], critico: [.07, 0], fuerte: [.12, 0], castigo: [.12, .2], rendido: [.09, .3], remate1: [.04, .10], remate2: [.08, .42], ultimo: [.10, .45] } as const;
const DENSO = .07, LENTO = .35, DANO_REMATE = 170, LLEGA = 2.9;
const PARADA = .2, RUEDA = .74, INMUNE: [number, number] = [.03, .46], REBOTE = .48, ALTO = .8, SALTA = 6.5, EN_PIE = .78, CAIDO = 1.75;

export class Partida {
  fase: 'lucha' | 'descanso' | 'victoria' | 'derrota' = 'descanso';
  tiempo = 0; oleada = 0; bajas = 0; aguante = 100; aguanteMax = 100; pausa = 0; lento = 0; /** casi quieto */ denso = 0;
  /** el remate en curso: a quién, hacia dónde y desde qué sitios se colocan */
  remate?: { a: number; dir: number; t: number; yo: [number, number, number, number]; el: [number, number, number, number] };
  yo: Luchador; rivales: Luchador[] = []; sucesos: Suceso[] = []; fijado?: number;
  private reposo = 0; private falta = 1.2; private memoria?: { que: Boton | 'saltar' | 'esquivar'; t: number }; private semilla: number; private ids = 0; private alzada = false; private alzo = -9; private ventana = PARADA; /** saltos recientes: los rivales les cogen el aire */ private saltos = 0;

  constructor(semilla = 1) { this.semilla = semilla; this.yo = this.nuevo('guerrero', 0, 4, Math.PI); }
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
    for (const que of ['esquivar', 'saltar', 'tecnica', 'pie', 'puno', 'fuerte', 'ligero'] as const) if (o[que]) this.memoria = { que, t: .38 };
    if (o.fijar) this.fija();
    if (this.pausa > 0) { this.pausa -= dt; return; }
    if (this.denso > 0) { this.denso -= dt; dt *= DENSO; } else if (this.lento > 0) { this.lento -= dt; dt *= LENTO; }
    this.tiempo += dt; this.saltos = Math.max(0, this.saltos - dt * .12); if (this.memoria && (this.memoria.t -= dt) <= 0) this.memoria = undefined;
    if (this.remate) this.coloca(dt); else this.muevoYo(dt, o); this.alzada = o.guardia; for (const r of this.rivales) this.piensa(r, dt);
    const todos = [this.yo, ...this.rivales];
    for (const l of todos) this.fisica(l, dt);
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
  private empieza(l: Luchador, nombre: string) {
    const a = ATAQUES[nombre], seguido = l.clip === a.clip && Math.abs(l.tClip - a.ini) < .15;
    this.pasa(l, 'ataque'); l.rumbo = undefined; l.ataque = a; l.nombreAtaque = nombre; l.tocados.clear(); if (a.salto && l !== this.yo) l.cae = { x: l.x, z: l.z, dir: l.giro, a: this.yo.id }; if (!seguido) this.anima(l, a.clip, a.ini);
  }
  /** Salta hacia el rival y cae sobre él con la espada en alto. */
  private salto(o: Orden) {
    if (this.aguante < ATAQUES.caida.coste) { this.memoria = undefined; this.sucesos.push({ tipo: 'cansado', de: this.yo.id }); return false; }
    if (!this.ataco('caida', o)) return false; this.saltos++; const yo = this.yo, r = this.fijado !== undefined ? this.buscar(this.fijado) : this.cerca(SALTA + .6, yo.giro), s = Math.sin(yo.giro), c = Math.cos(yo.giro);
    const a = r && r.estado !== 'muerto' && Math.hypot(r.x - yo.x, r.z - yo.z) < SALTA + .6 && Math.abs(giroCorto(Math.atan2(r.x - yo.x, r.z - yo.z) - yo.giro)) < .9 ? r.id : undefined;
    if (a !== undefined) yo.giro = Math.atan2(r!.x - yo.x, r!.z - yo.z); yo.cae = { x: yo.x + s * 3.2, z: yo.z + c * 3.2, dir: yo.giro, a }; yo.v = 0; this.sucesos.push({ tipo: 'salta', de: yo.id }); return true;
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
    if (quiere === 'esquivar') this.ruedo(o); else if (quiere === 'saltar') this.salto(o); else if (quiere) { if (quiere !== 'fuerte' || !this.remato()) this.ataco(INICIA[quiere], o); } else if (o.guardia) this.alza();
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
    this.empieza(yo, 'remate1'); yo.giro = dir; yo.v = 0; r.giro = dir + Math.PI; r.estado = 'rematado'; r.t = 0; return true;
  }
  /** lleva a los dos a su sitio en el primer instante, y encadena los dos tajos */
  private coloca(dt: number) {
    const m = this.remate!, yo = this.yo, r = this.buscar(m.a), antes = m.t; m.t += dt; if (!r) { this.remate = undefined; return; }
    const x = (t: number) => { const u = Math.min(1, t / .20); return u * u * (3 - 2 * u); }, k = x(m.t) - x(antes);
    if (k > 0) { yo.x += (m.yo[2] - m.yo[0]) * k; yo.z += (m.yo[3] - m.yo[1]) * k; r.x += (m.el[2] - m.el[0]) * k; r.z += (m.el[3] - m.el[1]) * k; }
    if (yo.nombreAtaque === 'remate1' && yo.tClip >= ATAQUES.remate1.fin - .005) this.empieza(yo, 'remate2');
    else if (yo.nombreAtaque !== 'remate1' && (yo.estado !== 'ataque' || yo.tClip > ATAQUES.remate2.libre!)) this.remate = undefined;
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
    if (yo.estado === 'muerto') return;
    if ((this.reposo -= dt) <= 0) this.aguante = Math.min(this.aguanteMax, this.aguante + dt * 30 * (yo.estado === 'guardia' ? .35 : 1));
    if (this.fijado !== undefined && this.buscar(this.fijado)?.estado === 'muerto') this.fijado = this.cerca(14)?.id;
    if (yo.estado === 'ataque') {
      const a = yo.ataque!, ultimo = a.golpes[a.golpes.length - 1].hasta;
      if (quiere === 'fuerte' && (yo.tClip > ultimo || yo.t < .09) && this.remato()) return;
      if (yo.nombreAtaque === 'caida' && yo.t > .09 && yo.tClip < a.libre!) return;       // en el aire no hay vuelta atrás, y si se falla se paga
      if (quiere === 'saltar' && (yo.tClip > ultimo || yo.t < .09 && yo.nombreAtaque !== 'caida') && this.salto(o)) return;
      if (quiere === 'esquivar' && (yo.tClip > ultimo || yo.t < .09)) { if (this.ruedo(o)) return; }
      if (o.guardia && (yo.tClip > ultimo || yo.t < .09 && !this.alzada)) { this.alza(); return; }
      const sigue = pega ? a.sigue?.[pega] ?? (a.libre && yo.tClip > a.libre ? INICIA[pega] : undefined) : undefined;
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
      if (pega && yo.t > .12 && this.ataco(INICIA[pega], o)) return;
      if (!o.guardia && yo.t > .22) this.pasa(yo, 'libre');
    }
    if (yo.estado !== 'libre') return;
    if (quiere === 'esquivar' && this.ruedo(o)) return;
    if (quiere === 'ligero' && this.ataco(o.correr && yo.v > 5 ? 'embestida' : 'ligero1', o)) return;
    if ((quiere === 'puno' || quiere === 'pie' || quiere === 'tecnica') && this.ataco(quiere !== 'puno' && o.correr && yo.v > 5 ? 'voladora' : INICIA[quiere], o)) return;
    if (quiere === 'saltar' && this.salto(o)) return;
    if (quiere === 'fuerte' && (this.remato() || o.correr && yo.v > 5 && this.salto(o) || this.ataco('fuerte1', o))) return;
    if (o.guardia) { this.alza(); return; }
    const corre = o.correr && anda && this.aguante > 0; if (corre && this.fase === 'lucha') { this.aguante = Math.max(0, this.aguante - dt * 9); this.reposo = Math.max(this.reposo, .3); if (!this.aguante) this.reposo = 1; }
    const tope = anda ? (corre ? CORRER : FICHAS.guerrero.paso * Math.min(1, Math.hypot(o.mx, o.mz))) : 0;
    const rival = !corre && this.fijado !== undefined ? this.buscar(this.fijado) : undefined, rumbo = Math.atan2(o.mx, o.mz);
    if (rival) { yo.giro = hacia(yo.giro, Math.atan2(rival.x - yo.x, rival.z - yo.z), dt * 11); if (anda) yo.rumbo = yo.rumbo === undefined || yo.v < .4 ? rumbo : hacia(yo.rumbo, rumbo, dt * 16); }
    else { if (yo.rumbo !== undefined) { if (yo.v > .4 && anda) yo.giro = yo.rumbo; yo.rumbo = undefined; } if (anda) yo.giro = hacia(yo.giro, rumbo, dt * 13); }
    yo.v += Math.max(-dt * 32, Math.min(dt * 24, tope - yo.v)); this.camina(yo);
  }

  /** Levanta la guardia. Aporrear el botón no sirve: si la anterior no paró nada, la siguiente apenas tiene margen. */
  private alza() { const yo = this.yo; this.ventana = this.tiempo - this.alzo < .45 ? .03 : PARADA; this.alzo = this.tiempo; this.pasa(yo, 'guardia'); this.anima(yo, 'Sword_Block', .05, 3); yo.serie++; yo.v = 0; const r = this.amenaza(); if (r) yo.giro = Math.atan2(r.x - yo.x, r.z - yo.z); }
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
      if (a.suelo && antes < a.suelo[0] && l.tClip >= a.suelo[0]) { const [, z, x, fuerza] = a.suelo, k = FICHAS[l.tipo].escala, s = Math.sin(l.giro), c = Math.cos(l.giro); this.sucesos.push({ tipo: 'suelo', de: l.id, x: l.x + (s * z + c * x) * k, z: l.z + (c * z - s * x) * k, dir: l.giro, fuerza: fuerza * k }); }
      a.golpes.forEach((h, i) => {
        if (antes < h.desde - SILBA && l.tClip >= h.desde - SILBA) this.sucesos.push({ tipo: 'corte', de: l.id, fuerte: !!h.fuerte });
        if (l.tClip < h.desde || antes > h.hasta) return;
        if (this.remate && l === this.yo) { if (!l.tocados.has('remate')) { l.tocados.add('remate'); this.corta(l.nombreAtaque === 'remate1' ? 1 : 2); } return; }
        for (const q of quien) { const k = i + ':' + q.id; if (l.estado === 'ataque' && q.estado !== 'muerto' && !l.tocados.has(k) && this.alcanza(l, q, a.rojo && this.libra(q) ? { ...h, alcance: h.alcance + .9, arco: 1.6 } : h)) { l.tocados.add(k); this.hiere(l, q, h); } }
      });
      if (l.estado === 'ataque' && a.salto && l.tocados.size && l.tClip >= a.golpes[0].hasta) { this.pasa(l, 'rebote'); l.v = 0; this.anima(l, 'NinjaJump_Land', 0, 1); l.serie++; }
      if (l.estado === 'ataque' && l.abierto && l.tClip > a.golpes[a.golpes.length - 1].hasta + .12 && !this.gastaTemple(l, 1)) this.aturde(l, 1.7);
      if (l.estado === 'ataque' && l.tClip >= a.fin) { this.pasa(l, 'libre'); l.v = 0; if (a.vuelta) { this.anima(l, a.vuelta, 0, 1); l.vuelta = 1; } }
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
    if (q.estado === 'caido' || q.estado === 'rematado' || this.remate && q === this.yo) return;                       // en el suelo nadie remata
    const rojo = !!l.ataque?.rojo; if (this.libra(q)) { this.sucesos.push({ tipo: 'esquiva', de: q.id }); if (rojo) { l.abierto = true; this.sucesos.push({ tipo: 'abierto', de: l.id }); } if (q === this.yo && q.estado === 'esquiva') { this.lento = .4; this.aguante = Math.min(this.aguanteMax, this.aguante + 14); } return; }
    if (q.estado === 'rebote' && q.t < .15) return;
    if (q.estado === 'guardia' && !rojo && !h.bajo && Math.abs(giroCorto(dir + Math.PI - q.giro)) < 1.25) {
      if (q === this.yo && q.t < this.ventana) { this.alzo = -9; this.sucesos.push({ tipo: 'parada', de: q.id, a: l.id, x, z }); this.pesa('parada'); this.aguante = Math.min(this.aguanteMax, this.aguante + 10); q.ex += Math.sin(dir) * 1.4; q.ez += Math.cos(dir) * 1.4; l.ex -= Math.sin(dir) * .9; l.ez -= Math.cos(dir) * .9; this.gastaTemple(l, 1); return; }
      this.sucesos.push({ tipo: 'bloqueo', de: q.id, a: l.id, x, z }); q.ex += Math.sin(dir) * h.empuje * .6; q.ez += Math.cos(dir) * h.empuje * .6; this.pesa('roce');
      if (q === this.yo) { this.aguante -= h.dano * 1.25; this.reposo = .7; if (this.aguante <= 0) { this.aguante = 0; this.aturde(q, .9); } } else if (h.fuerte) this.aturde(q, 1.1);
      return;
    }
    const critico = q.estado === 'aturdido' || q.estado === 'rendido'; let dano = h.dano * (critico ? 1.6 : 1); dano = Math.round(dano * (.94 + this.azar() * .12));
    q.vida = Math.max(0, q.vida - dano); q.ex += Math.sin(dir) * h.empuje / FICHAS[q.tipo].escala; q.ez += Math.cos(dir) * h.empuje / FICHAS[q.tipo].escala;
    this.sucesos.push({ tipo: 'golpe', de: l.id, a: q.id, dano, fuerte: !!h.fuerte, critico, x, z }); const pesado = !!h.fuerte || !!l.nombreAtaque?.startsWith('fuerte'); this.pesa(pesado ? critico ? 'castigo' : 'fuerte' : critico ? 'critico' : 'normal');
    if (!q.vida) { this.mata(q); if (q === this.yo || !this.vivos().length) { this.pesa('ultimo'); this.lento = .7; } return; }
    this.enfada(q);
    if (q.estado === 'rendido') return;                     // sigue de rodillas hasta que lo rematen o se rehaga
    if (mio && pesado && this.gastaTemple(q, l.nombreAtaque === 'caida' ? .6 : .4)) return;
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
      const a = v[i], b = v[j]; if (this.remate && a === this.yo || a.y > .5 || a.estado === 'esquiva' && a.t < .4 || a.estado === 'caido' || b.estado === 'caido') continue; const dx = b.x - a.x, dz = b.z - a.z, d = Math.hypot(dx, dz) || .001, s = CUERPO * (FICHAS[a.tipo].escala + FICHAS[b.tipo].escala) - d;
      if (s > 0) { const k = a === this.yo ? .3 : .5; a.x -= dx / d * s * k; a.z -= dz / d * s * k; b.x += dx / d * s * (1 - k); b.z += dz / d * s * (1 - k); }
    }
  }

  // ------------------------------------------------------------------ oleadas
  protected turno(dt: number) {
    if (this.fase === 'lucha') {
      if (this.yo.estado === 'muerto') { this.fase = 'derrota'; this.sucesos.push({ tipo: 'derrota' }); }
      else if (!this.vivos().length) { this.fase = 'descanso'; this.falta = RESPIRO; this.fijado = undefined; }
    } else if (this.fase === 'descanso') {
      const sigue = this.oleada > 0 && this.oleada < OLEADAS.length, yo = this.yo;
      if (sigue) { yo.vida = Math.min(yo.vidaMax, yo.vida + yo.vidaMax * (this.oleada === OLEADAS.length - 1 ? 1 : ALIVIO) * Math.min(dt, this.falta) / RESPIRO); this.aguante = Math.min(this.aguanteMax, this.aguante + this.aguanteMax * dt / RESPIRO); }
      if ((this.falta -= dt) > 0) return;
      if (sigue) yo.vida = Math.round(yo.vida);
      if (this.oleada >= OLEADAS.length) { this.fase = 'victoria'; this.sucesos.push({ tipo: 'victoria' }); }
      else this.entran();
    }
  }
  private entran() {
    const quienes = OLEADAS[this.oleada++], frente = Math.atan2(-this.yo.x, -this.yo.z); this.rivales = this.rivales.filter(r => r.estado === 'muerto' && r.t < 3);
    // La primera oleada conserva el tiempo de aproximación de la plaza anterior.
    const entrada = this.oleada === 1 ? 10.9 : RADIO - 1;
    quienes.forEach((tipo, i) => { const a = frente + (i - (quienes.length - 1) / 2) * .55, x = Math.sin(a) * entrada, z = Math.cos(a) * entrada, r = this.nuevo(tipo, x, z, Math.atan2(-x, -z)); r.puesto = Math.atan2(x - this.yo.x, z - this.yo.z); r.espera += i * .9; this.rivales.push(r); });
    this.fase = 'lucha'; this.sucesos.push({ tipo: 'oleada', numero: this.oleada });
  }
  recoge() { const s = this.sucesos; this.sucesos = []; return s; }
}
