// Las reglas del combate, sin Three.js ni navegador: se prueban con `npm test` y servirán de guía para Unreal.
// Metros y segundos. Un ángulo 0 mira a +Z. Los tiempos de cada golpe son los de su animación, medidos con herramientas/medir-clips.mjs.

export interface Golpe { desde: number; hasta: number; alcance: number; /** medio arco, en radianes */ arco: number; dano: number; empuje: number; fuerte?: boolean }
export interface Ataque {
  clip: string; ini: number; fin: number; golpes: Golpe[]; coste: number;
  /** desde cuándo se puede encadenar el siguiente, y cuál es */
  enlace?: number; sigue?: { ligero?: string; fuerte?: string };
  /** desde cuándo se puede abandonar moviéndose */
  libre?: number;
  /** animación para volver a la guardia */
  vuelta?: string;
  /** metros que avanza entre dos instantes */
  avance?: [number, number, number];
  /** El compás del golpe: [segundos desde que empieza, instante de la animación]. Se carga despacio, corta de golpe, aguanta el remate y se recoge. */
  curva: [number, number][];
}
const g = (desde: number, hasta: number, alcance: number, arco: number, dano: number, empuje: number, fuerte = false): Golpe => ({ desde, hasta, alcance, arco, dano, empuje, fuerte });

export const ATAQUES: Record<string, Ataque> = {
  ligero1: { clip: 'Sword_Regular_A', ini: 0, fin: .46, coste: 7, golpes: [g(.24, .36, 1.95, 1.25, 14, 2.3)], enlace: .37, sigue: { ligero: 'ligero2', fuerte: 'fuerte1' }, vuelta: 'Sword_Regular_A_Rec', avance: [.08, .33, .55], curva: [[0, 0], [.15, .11], [.23, .20], [.32, .37], [.44, .42], [.54, .46]] },
  ligero2: { clip: 'Sword_Regular_B', ini: 0, fin: .56, coste: 7, golpes: [g(.27, .41, 1.95, 1.25, 16, 2.3)], enlace: .44, sigue: { ligero: 'ligero3', fuerte: 'fuerte1' }, vuelta: 'Sword_Regular_B_Rec', avance: [.10, .37, .55], curva: [[0, 0], [.15, .13], [.23, .23], [.33, .43], [.47, .50], [.58, .56]] },
  ligero3: { clip: 'Sword_Regular_C', ini: .15, fin: 1.87, coste: 10, golpes: [g(.64, .82, 2.1, 1.35, 28, 4.5, true)], libre: 1.08, avance: [.42, .78, .8], curva: [[0, .15], [.26, .42], [.42, .59], [.54, .84], [.82, 1.02], [1.25, 1.55], [1.5, 1.87]] },
  fuerte1: { clip: 'Sword_Heavy_Combo', ini: 0, fin: .92, coste: 13, golpes: [g(.48, .62, 2.15, 1.4, 27, 2.5)], enlace: .77, sigue: { fuerte: 'fuerte2', ligero: 'ligero1' }, libre: .77, avance: [.22, .58, .8], curva: [[0, 0], [.24, .28], [.38, .43], [.48, .64], [.68, .76], [.90, .92]] },
  fuerte2: { clip: 'Sword_Heavy_Combo', ini: .77, fin: 1.55, coste: 13, golpes: [g(1.13, 1.29, 2.15, 1.4, 29, 2.5)], enlace: 1.42, sigue: { fuerte: 'fuerte3' }, libre: 1.42, avance: [.93, 1.25, .8], curva: [[0, .77], [.20, .98], [.31, 1.09], [.41, 1.30], [.60, 1.42], [.78, 1.55]] },
  fuerte3: { clip: 'Sword_Heavy_Combo', ini: 1.42, fin: 3.87, coste: 18, golpes: [g(1.80, 1.97, 2.2, 1.6, 24, 1.5), g(2.59, 2.76, 2.3, 1.2, 46, 6.5, true)], libre: 3.15, avance: [2.18, 2.65, 1.1], curva: [[0, 1.42], [.22, 1.67], [.31, 1.77], [.41, 1.98], [.68, 2.36], [.86, 2.54], [.97, 2.78], [1.30, 3.0], [1.95, 3.87]] },
  embestida: { clip: 'Sword_Dash', ini: 0, fin: 1.44, coste: 16, golpes: [g(.31, .50, 2.1, 1.3, 32, 5.5, true)], libre: .90, avance: [.05, .45, 3.2], curva: [[0, 0], [.13, .12], [.22, .26], [.34, .52], [.64, .74], [1.12, 1.44]] },

  tajo: { clip: 'Sword_Regular_C', ini: .12, fin: 1.94, coste: 0, golpes: [g(.64, .81, 1.95, .95, 17, 2.5)], avance: [.52, .75, .75], curva: [[0, .12], [.34, .45], [.68, .59], [.81, .84], [1.10, 1.03], [1.75, 1.94]] },
  punetazo: { clip: 'Punch_Cross', ini: 0, fin: 1, coste: 0, golpes: [g(.21, .34, 1.35, .7, 10, 2)], avance: [.12, .27, .35], curva: [[0, 0], [.30, .09], [.46, .16], [.57, .36], [.76, .48], [1.15, 1]] },
  serie: { clip: 'Sword_Regular_Combo', ini: 0, fin: 2.94, coste: 0, golpes: [g(.24, .36, 1.95, 1, 13, 1.5), g(.73, .87, 1.95, 1, 14, 1.5), g(1.53, 1.68, 2.05, 1.1, 22, 4, true)], avance: [.12, 1.56, 1.7], curva: [[0, 0], [.42, .11], [.60, .19], [.71, .38], [.95, .58], [1.10, .70], [1.21, .89], [1.55, 1.30], [1.76, 1.48], [1.88, 1.70], [2.25, 1.95], [3.05, 2.94]] },
  zarpazo: { clip: 'Sword_Dash', ini: 0, fin: 1.56, coste: 0, golpes: [g(.31, .50, 2.1, 1, 22, 5, true)], avance: [.10, .45, 3.6], curva: [[0, 0], [.55, .10], [.82, .22], [.96, .52], [1.28, .78], [1.90, 1.56]] },
  vendaval: { clip: 'Sword_Heavy_Combo', ini: 0, fin: 4.25, coste: 0, golpes: [g(.48, .62, 2.2, 1.3, 17, 2), g(1.13, 1.29, 2.2, 1.3, 17, 2), g(1.80, 1.97, 2.2, 1.5, 18, 2), g(2.59, 2.76, 2.4, 1.2, 32, 7, true)], avance: [.22, 2.65, 3.0], curva: [[0, 0], [.48, .24], [.75, .43], [.86, .64], [1.16, .92], [1.35, 1.09], [1.46, 1.30], [1.76, 1.60], [1.92, 1.77], [2.03, 1.98], [2.40, 2.38], [2.64, 2.54], [2.76, 2.78], [3.2, 3.05], [4.1, 4.25]] }
};
/** Instante de la animación a los `t` segundos: pasa por los puntos de la curva sin rebotar ni volver atrás. */
export function enCurva(c: [number, number][], t: number) {
  const n = c.length; if (t <= c[0][0]) return c[0][1]; if (t >= c[n - 1][0]) return c[n - 1][1] + t - c[n - 1][0]; let i = 0; while (t > c[i + 1][0]) i++;
  const m = (k: number) => (c[k + 1][1] - c[k][1]) / (c[k + 1][0] - c[k][0]), roce = (k: number) => { if (k === 0) return m(0); if (k === n - 1) return m(n - 2); const a = m(k - 1), b = m(k); return 2 * a * b / (a + b || 1); };
  const h = c[i + 1][0] - c[i][0], x = (t - c[i][0]) / h, y = 1 - x; return c[i][1] * y * y * (1 + 2 * x) + c[i + 1][1] * x * x * (3 - 2 * x) + h * x * y * (roce(i) * y - roce(i + 1) * x);
}
/** Al revés: segundos que tarda un golpe en llegar a un instante de su animación. */
export function cuando(c: [number, number][], tClip: number) { let a = 0, b = c[c.length - 1][0] + 1; for (let i = 0; i < 24; i++) { const m = (a + b) / 2; if (enCurva(c, m) < tClip) a = m; else b = m; } return b; }

export type Tipo = 'guerrero' | 'recluta' | 'veterano' | 'campeon';
interface Ficha { nombre: string; vida: number; paso: number; escala: number; /** daño seguido que aguanta sin perder el ataque */ firmeza: number; ataques: [string, number][]; descanso: [number, number]; guardia: number }
export const FICHAS: Record<Tipo, Ficha> = {
  guerrero: { nombre: 'Guerrero', vida: 100, paso: 4.8, escala: 1, firmeza: 0, ataques: [], descanso: [0, 0], guardia: 0 },
  recluta: { nombre: 'Recluta', vida: 74, paso: 3.9, escala: .98, firmeza: 0, ataques: [['tajo', 3], ['punetazo', 1]], descanso: [1.3, 2.6], guardia: 0 },
  veterano: { nombre: 'Veterano', vida: 122, paso: 4.3, escala: 1.02, firmeza: 30, ataques: [['tajo', 2], ['serie', 2], ['zarpazo', 1]], descanso: [1, 2.1], guardia: .4 },
  campeon: { nombre: 'El Campeón', vida: 520, paso: 4.5, escala: 1.16, firmeza: 95, ataques: [['serie', 2], ['zarpazo', 2], ['vendaval', 2]], descanso: [.7, 1.5], guardia: .18 }
};
export const OLEADAS: Tipo[][] = [['recluta'], ['recluta', 'recluta'], ['veterano', 'recluta'], ['veterano', 'veterano'], ['campeon']];
export const RADIO = 11.9, CUERPO = .42, CORRER = 7.6, ANDAR = 1.5;

export const MEJORAS = {
  fuerza: { titulo: 'Brazo de hierro', texto: 'Tus golpes hacen un 18 % más de daño.' },
  vida: { titulo: 'Corazón firme', texto: 'Sumas 30 de vida máxima.' },
  aguante: { titulo: 'Aliento largo', texto: 'Sumas 25 de aguante y lo recuperas antes.' },
  sed: { titulo: 'Sed de combate', texto: 'Cada golpe que aciertas te cura 2 de vida.' },
  ligereza: { titulo: 'Pies ligeros', texto: 'Esquivar cuesta un 35 % menos de aguante.' },
  castigo: { titulo: 'Sin piedad', texto: 'Haces un 45 % más de daño a los rivales aturdidos.' }
} as const;
export type Mejora = keyof typeof MEJORAS;

export type Estado = 'libre' | 'ataque' | 'esquiva' | 'guardia' | 'herido' | 'caido' | 'aturdido' | 'muerto';
export interface Luchador {
  id: number; tipo: Tipo; x: number; z: number; giro: number; /** velocidad propia y la que le dan los golpes */ v: number; ex: number; ez: number;
  vida: number; vidaMax: number; estado: Estado; /** segundos en este estado */ t: number;
  clip: string; tClip: number; /** cambia al empezar cada animación */ serie: number;
  ataque?: Ataque; nombreAtaque?: string; tocados: Set<string>; desequilibrio: number; dura: number; ritmo: number;
  // solo los rivales
  espera: number; puesto: number; quiere?: string; vuelta: number; /** hacia dónde camina, si no es hacia donde mira */ rumbo?: number; /** golpes seguidos recibidos, y cuánto le queda de no dejarse parar */ racha: number; harto: number;
}
export interface Orden { mx: number; mz: number; correr: boolean; guardia: boolean; ligero?: boolean; fuerte?: boolean; esquivar?: boolean; fijar?: boolean }
export type Suceso =
  | { tipo: 'corte'; de: number; fuerte: boolean } | { tipo: 'aviso'; de: number }
  | { tipo: 'golpe'; de: number; a: number; dano: number; fuerte: boolean; critico: boolean; x: number; z: number }
  | { tipo: 'bloqueo' | 'parada'; de: number; a: number; x: number; z: number } | { tipo: 'esquiva' | 'rueda' | 'muerte' | 'cansado' | 'aturdido'; de: number }
  | { tipo: 'oleada'; numero: number } | { tipo: 'mejora' } | { tipo: 'victoria' } | { tipo: 'derrota' };

const TAU = Math.PI * 2;
export const giroCorto = (a: number) => { a = (a + Math.PI) % TAU; return a < 0 ? a + Math.PI : a - Math.PI; };
const hacia = (a: number, b: number, tope: number) => { const d = giroCorto(b - a); return a + Math.max(-tope, Math.min(tope, d)); };
/** la hoja se oye y se ve un poco antes de llegar */
export const SILBA = .06;
const PARADA = .2, RUEDA = .74, INMUNE: [number, number] = [.03, .46], EN_PIE = .78, CAIDO = 1.75;

export class Partida {
  fase: 'lucha' | 'descanso' | 'mejora' | 'victoria' | 'derrota' = 'descanso';
  tiempo = 0; oleada = 0; nivel = 1; bajas = 0; aguante = 100; aguanteMax = 100; pausa = 0; lento = 0;
  yo: Luchador; rivales: Luchador[] = []; sucesos: Suceso[] = []; ofertas: Mejora[] = []; mejoras: Mejora[] = []; fijado?: number;
  private reposo = 0; private falta = 1.2; private memoria?: { que: 'ligero' | 'fuerte' | 'esquivar'; t: number }; private semilla: number; private ids = 0;

  constructor(semilla = 1) { this.semilla = semilla; this.yo = this.nuevo('guerrero', 0, 4, Math.PI); }
  azar() { let t = this.semilla += 0x6D2B79F5; t = Math.imul(t ^ t >>> 15, t | 1); t ^= t + Math.imul(t ^ t >>> 7, t | 61); return ((t ^ t >>> 14) >>> 0) / 4294967296; }
  tiene(m: Mejora) { return this.mejoras.filter(x => x === m).length; }
  vivos() { return this.rivales.filter(r => r.estado !== 'muerto'); }
  buscar(id: number) { return id === this.yo.id ? this.yo : this.rivales.find(r => r.id === id); }

  private nuevo(tipo: Tipo, x: number, z: number, giro: number): Luchador {
    const vida = FICHAS[tipo].vida;
    return { id: this.ids++, tipo, x, z, giro, v: 0, ex: 0, ez: 0, vida, vidaMax: vida, estado: 'libre', t: 0, clip: 'Sword_Idle', tClip: 0, serie: 0, tocados: new Set(), desequilibrio: 0, dura: 0, ritmo: 1, espera: 1 + this.azar(), puesto: this.azar() * TAU, vuelta: 0, racha: 0, harto: 0 };
  }
  private anima(l: Luchador, clip: string, t = 0, ritmo = 1) { if (l.clip !== clip || t < l.tClip) l.serie++; l.clip = clip; l.tClip = t; l.ritmo = ritmo; }
  private pasa(l: Luchador, estado: Estado) { l.estado = estado; l.t = 0; l.vuelta = 0; if (estado !== 'ataque') { l.ataque = undefined; l.nombreAtaque = undefined; } }

  /** Avanza la partida. `dt` debe ser pequeño y fijo (1/120). */
  paso(dt: number, o: Orden) {
    for (const que of ['esquivar', 'fuerte', 'ligero'] as const) if (o[que]) this.memoria = { que, t: .38 };
    if (o.fijar) this.fija();
    if (this.fase === 'mejora') return;
    if (this.pausa > 0) { this.pausa -= dt; return; }
    if (this.lento > 0) { this.lento -= dt; dt *= .35; }
    this.tiempo += dt; if (this.memoria && (this.memoria.t -= dt) <= 0) this.memoria = undefined;
    this.muevoYo(dt, o); for (const r of this.rivales) this.piensa(r, dt);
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
    this.pasa(l, 'ataque'); l.rumbo = undefined; l.ataque = a; l.nombreAtaque = nombre; l.tocados.clear(); if (!seguido) this.anima(l, a.clip, a.ini);
  }
  private ruedo(o: Orden) {
    this.memoria = undefined; if (!this.gasta(20 * .65 ** this.tiene('ligereza'))) return false;
    if (o.mx || o.mz) this.yo.giro = Math.atan2(o.mx, o.mz);
    this.pasa(this.yo, 'esquiva'); this.anima(this.yo, 'Roll', .07, 1.02 / RUEDA); this.sucesos.push({ tipo: 'rueda', de: this.yo.id }); return true;
  }
  private muevoYo(dt: number, o: Orden) {
    const yo = this.yo, quiere = this.memoria?.que, anda = Math.hypot(o.mx, o.mz) > .15;
    if (yo.estado === 'muerto') return;
    if ((this.reposo -= dt) <= 0) this.aguante = Math.min(this.aguanteMax, this.aguante + dt * (30 + 10 * this.tiene('aguante')) * (yo.estado === 'guardia' ? .35 : 1));
    if (this.fijado !== undefined && this.buscar(this.fijado)?.estado === 'muerto') this.fijado = this.cerca(14)?.id;
    if (yo.estado === 'ataque') {
      const a = yo.ataque!, ultimo = a.golpes[a.golpes.length - 1].hasta;
      if (quiere === 'esquivar' && (yo.tClip > ultimo || yo.t < .09)) { if (this.ruedo(o)) return; }
      const sigue = quiere && quiere !== 'esquivar' ? a.sigue?.[quiere] ?? (a.libre && yo.tClip > a.libre ? quiere + '1' : undefined) : undefined;
      if (sigue && yo.tClip >= (a.enlace ?? a.libre ?? a.fin) && this.ataco(sigue, o)) return;
      if (a.libre && yo.tClip > a.libre && (anda || o.guardia)) this.pasa(yo, 'libre');
    }
    if (yo.estado === 'caido' && yo.t > .5 && quiere === 'esquivar' && this.ruedo(o)) return;
    if (yo.estado === 'guardia') {
      const r = this.apunta({ ...o, mx: 0, mz: 0 }, 6); yo.giro = hacia(yo.giro, r, dt * 9); yo.v = 0; if (yo.tClip > .52) yo.ritmo = 0;
      if (quiere === 'esquivar' && this.ruedo(o)) return;
      if (quiere && quiere !== 'esquivar' && yo.t > .12 && this.ataco(quiere + '1', o)) return;
      if (!o.guardia && yo.t > .22) this.pasa(yo, 'libre');
    }
    if (yo.estado !== 'libre') return;
    if (quiere === 'esquivar' && this.ruedo(o)) return;
    if (quiere === 'ligero' && this.ataco(o.correr && yo.v > 5 ? 'embestida' : 'ligero1', o)) return;
    if (quiere === 'fuerte' && this.ataco('fuerte1', o)) return;
    if (o.guardia) { this.pasa(yo, 'guardia'); this.anima(yo, 'Sword_Block', .05, 3); yo.v = 0; return; }
    const corre = o.correr && anda && this.aguante > 0; if (corre && this.fase === 'lucha') { this.aguante = Math.max(0, this.aguante - dt * 9); this.reposo = Math.max(this.reposo, .3); if (!this.aguante) this.reposo = 1; }
    const tope = anda ? (corre ? CORRER : FICHAS.guerrero.paso * Math.min(1, Math.hypot(o.mx, o.mz))) : 0;
    const rival = !corre && this.fijado !== undefined ? this.buscar(this.fijado) : undefined, rumbo = Math.atan2(o.mx, o.mz);
    if (rival) { yo.giro = hacia(yo.giro, Math.atan2(rival.x - yo.x, rival.z - yo.z), dt * 11); if (anda) yo.rumbo = yo.rumbo === undefined || yo.v < .4 ? rumbo : hacia(yo.rumbo, rumbo, dt * 16); }
    else { if (yo.rumbo !== undefined) { if (yo.v > .4 && anda) yo.giro = yo.rumbo; yo.rumbo = undefined; } if (anda) yo.giro = hacia(yo.giro, rumbo, dt * 13); }
    yo.v += Math.max(-dt * 32, Math.min(dt * 24, tope - yo.v)); this.camina(yo);
  }

  // ------------------------------------------------------------------ los rivales
  private piensa(r: Luchador, dt: number) {
    if (r.estado === 'muerto') return;
    const f = FICHAS[r.tipo], yo = this.yo, dx = yo.x - r.x, dz = yo.z - r.z, d = Math.hypot(dx, dz), mira = Math.atan2(dx, dz); r.espera -= dt; r.desequilibrio = Math.max(0, r.desequilibrio - dt * 9); r.harto -= dt; if (r.estado === 'libre' && r.t > 1.2) r.racha = 0;
    if (r.estado === 'ataque') { const a = r.ataque!; if (r.tClip < a.golpes[0].desde - .02) r.giro = hacia(r.giro, mira, dt * 4.5); else if (a.golpes.some(x => r.tClip < x.desde)) r.giro = hacia(r.giro, mira, dt * 1.6); return; }
    if (r.estado === 'guardia') { r.giro = hacia(r.giro, mira, dt * 6); if (r.tClip > .52) r.ritmo = 0; if (r.t > r.dura) this.pasa(r, 'libre'); return; }
    if (r.estado !== 'libre') return;
    if (yo.estado === 'muerto') { r.v = Math.max(0, r.v - dt * 14); this.camina(r); return; }
    // ve venir un golpe y levanta la guardia
    if (yo.estado === 'ataque' && yo.t < dt * 1.5 && d < 2.6 && this.azar() < f.guardia) { this.pasa(r, 'guardia'); r.dura = .55 + this.azar() * .5; r.v = 0; r.giro = mira; this.anima(r, 'Sword_Block', .05, 3); return; }
    if (r.harto > 0 && !r.quiere && d < 3.2) r.quiere = f.ataques[0][0];
    const atacan = this.rivales.filter(x => x !== r && x.estado !== 'muerto' && (x.estado === 'ataque' || x.quiere)).length, caben = this.oleada >= 4 ? 2 : 1;
    if (!r.quiere && r.espera <= 0 && atacan < caben && this.fase === 'lucha') { let n = this.azar() * f.ataques.reduce((s, x) => s + x[1], 0); r.quiere = f.ataques.find(x => (n -= x[1]) < 0)![0]; }
    let meta = { x: yo.x, z: yo.z }, para = 0;
    if (r.quiere) {
      const a = ATAQUES[r.quiere], entra = a.golpes[0].alcance * f.escala + (a.golpes.length > 1 ? .2 : (a.avance?.[2] ?? 0) * .7) - .3; para = entra;
      if (d < entra) { const n = r.quiere; r.quiere = undefined; r.espera = f.descanso[0] + this.azar() * (f.descanso[1] - f.descanso[0]); r.giro = mira; r.v = 0; this.empieza(r, n); this.sucesos.push({ tipo: 'aviso', de: r.id }); return; }
    } else {                                                // espera su turno a distancia y cambia de sitio de vez en cuando
      if (this.azar() < dt * .35) r.puesto += (this.azar() - .5) * 2.4; const lejos = 3.7;
      meta = { x: yo.x + Math.sin(r.puesto) * lejos, z: yo.z + Math.cos(r.puesto) * lejos }; const q = Math.hypot(meta.x, meta.z); if (q > RADIO - .5) { meta.x *= (RADIO - .5) / q; meta.z *= (RADIO - .5) / q; } para = .35;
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
    let v = l.v;
    if (l.estado === 'ataque' && a) {
      v = 0; const quien = l === this.yo ? this.vivos() : [this.yo];
      if (a.avance) { const [t0, t1, m] = a.avance, tramo = Math.max(0, Math.min(l.tClip, t1) - Math.max(antes, t0)) / (t1 - t0) * m; if (tramo > 0 && !quien.some(q => this.delante(l, q, 1.05))) { l.x += Math.sin(l.giro) * tramo; l.z += Math.cos(l.giro) * tramo; } }
      a.golpes.forEach((h, i) => {
        if (antes < h.desde - SILBA && l.tClip >= h.desde - SILBA) this.sucesos.push({ tipo: 'corte', de: l.id, fuerte: !!h.fuerte });
        if (l.tClip < h.desde || antes > h.hasta) return;
        for (const q of quien) { const k = i + ':' + q.id; if (l.estado === 'ataque' && q.estado !== 'muerto' && !l.tocados.has(k) && this.alcanza(l, q, h)) { l.tocados.add(k); this.hiere(l, q, h); } }
      });
      if (l.estado === 'ataque' && l.tClip >= a.fin) { this.pasa(l, 'libre'); l.v = 0; if (a.vuelta) { this.anima(l, a.vuelta, 0, 1); l.vuelta = 1; } }
    } else if (l.estado === 'esquiva') {
      const x = l.t / RUEDA; v = 0; const s = 7.6 * (1 - x * x * .75) * dt; l.x += Math.sin(l.giro) * s; l.z += Math.cos(l.giro) * s; if (x >= 1) { this.pasa(l, 'libre'); l.v = 3; }
    } else if (l.estado === 'herido' || l.estado === 'aturdido') { v = 0; if (l.estado === 'aturdido' && l.t > .1) l.tClip = .053 + .017 * Math.sin(l.t * 5); if (l.t >= l.dura) { this.pasa(l, 'libre'); l.v = 0; } }
    else if (l.estado === 'caido') { v = 0; if (l.t > EN_PIE && l.clip !== 'LayToIdle') this.anima(l, 'LayToIdle', .1, 1.4 / (CAIDO - EN_PIE)); if (l.t >= CAIDO) { this.pasa(l, 'libre'); l.v = 0; } }
    else if (l.estado === 'libre' && l.vuelta && l.tClip > .95) l.vuelta = 0;
    else if (l.estado === 'muerto') v = 0;
    const va = l.rumbo ?? l.giro; l.x += (Math.sin(va) * v + l.ex) * dt; l.z += (Math.cos(va) * v + l.ez) * dt; const f = Math.exp(-7 * dt); l.ex *= f; l.ez *= f;
    const r = Math.hypot(l.x, l.z); if (r > RADIO) { l.x *= RADIO / r; l.z *= RADIO / r; }
  }
  private delante(l: Luchador, q: Luchador, d: number) { const dx = q.x - l.x, dz = q.z - l.z; return Math.hypot(dx, dz) < d && Math.abs(giroCorto(Math.atan2(dx, dz) - l.giro)) < 1; }
  alcanza(l: Luchador, q: Luchador, h: Golpe) {
    const dx = q.x - l.x, dz = q.z - l.z, d = Math.hypot(dx, dz);
    return d < h.alcance * FICHAS[l.tipo].escala + CUERPO * .6 && (d < .6 || Math.abs(giroCorto(Math.atan2(dx, dz) - l.giro)) < h.arco);
  }
  private hiere(l: Luchador, q: Luchador, h: Golpe) {
    const dir = Math.atan2(q.x - l.x, q.z - l.z), x = q.x - Math.sin(dir) * .35, z = q.z - Math.cos(dir) * .35, mio = l === this.yo;
    if (q.estado === 'caido') return;                       // en el suelo nadie remata
    if (q.estado === 'esquiva' && q.t > INMUNE[0] && q.t < INMUNE[1]) { this.sucesos.push({ tipo: 'esquiva', de: q.id }); if (q === this.yo) { this.lento = .4; this.aguante = Math.min(this.aguanteMax, this.aguante + 14); } return; }
    if (q.estado === 'guardia' && Math.abs(giroCorto(dir + Math.PI - q.giro)) < 1.25) {
      if (q === this.yo && q.t < PARADA) { this.sucesos.push({ tipo: 'parada', de: q.id, a: l.id, x, z }); this.aturde(l, 1.7); this.pausa = .1; this.lento = .25; this.aguante = Math.min(this.aguanteMax, this.aguante + 20); return; }
      this.sucesos.push({ tipo: 'bloqueo', de: q.id, a: l.id, x, z }); q.ex += Math.sin(dir) * h.empuje * .6; q.ez += Math.cos(dir) * h.empuje * .6; this.pausa = .035;
      if (q === this.yo) { this.aguante -= h.dano * 1.25; this.reposo = .7; if (this.aguante <= 0) { this.aguante = 0; this.aturde(q, .9); } } else if (h.fuerte) this.aturde(q, 1.1);
      return;
    }
    const critico = q.estado === 'aturdido'; let dano = h.dano * (mio ? 1.18 ** this.tiene('fuerza') : 1) * (critico ? 1.6 * 1.45 ** (mio ? this.tiene('castigo') : 0) : 1); dano = Math.round(dano * (.94 + this.azar() * .12));
    q.vida = Math.max(0, q.vida - dano); q.ex += Math.sin(dir) * h.empuje / FICHAS[q.tipo].escala; q.ez += Math.cos(dir) * h.empuje / FICHAS[q.tipo].escala;
    this.sucesos.push({ tipo: 'golpe', de: l.id, a: q.id, dano, fuerte: !!h.fuerte, critico, x, z }); this.pausa = Math.max(this.pausa, h.fuerte || critico ? .1 : .05);
    if (mio) this.yo.vida = Math.min(this.yo.vidaMax, this.yo.vida + 2 * this.tiene('sed'));
    if (!q.vida) { this.pasa(q, 'muerto'); q.quiere = undefined; q.v = 0; this.anima(q, 'Death01', .05, 1.1); this.sucesos.push({ tipo: 'muerte', de: q.id }); if (mio) this.bajas++; if (q === this.yo || !this.vivos().length) this.lento = .9; return; }
    q.desequilibrio += dano; const firme = FICHAS[q.tipo].firmeza;
    if (critico) { if (h.fuerte && firme <= 60) this.derriba(q); return; }
    if (q !== this.yo && q.harto > 0 && !critico) return;       // se ha plantado: ya no se deja parar
    if (firme && q.desequilibrio < firme) return;           // sigue con lo suyo
    if (firme > 60) { q.desequilibrio = 0; this.aturde(q, 1.8); return; }
    q.desequilibrio = 0; q.quiere = undefined; if (h.fuerte) { this.derriba(q); return; }
    this.pasa(q, 'herido'); q.v = 0; q.dura = .34; this.anima(q, this.azar() < .5 ? 'Hit_Chest' : 'Hit_Head', 0, 1);
    if (q !== this.yo) { q.espera = Math.max(q.espera, .25 + this.azar() * .5); if (++q.racha >= 3) { q.racha = 0; q.harto = 2.2; } }
  }
  private derriba(l: Luchador) { this.pasa(l, 'caido'); l.v = 0; l.quiere = undefined; l.racha = 0; l.espera = Math.max(l.espera, .5); this.anima(l, 'Hit_Knockback', 0, 1); }
  private aturde(l: Luchador, dura: number) { this.pasa(l, 'aturdido'); l.dura = dura; l.v = 0; l.quiere = undefined; l.serie++; l.clip = 'Hit_Knockback'; l.tClip = 0; l.ritmo = 1; this.sucesos.push({ tipo: 'aturdido', de: l.id }); }
  private separa() {
    const v = [this.yo, ...this.rivales].filter(l => l.estado !== 'muerto');
    for (let i = 0; i < v.length; i++) for (let j = i + 1; j < v.length; j++) {
      const a = v[i], b = v[j]; if (a.estado === 'esquiva' && a.t < .4 || a.estado === 'caido' || b.estado === 'caido') continue; const dx = b.x - a.x, dz = b.z - a.z, d = Math.hypot(dx, dz) || .001, s = CUERPO * (FICHAS[a.tipo].escala + FICHAS[b.tipo].escala) - d;
      if (s > 0) { const k = a === this.yo ? .3 : .5; a.x -= dx / d * s * k; a.z -= dz / d * s * k; b.x += dx / d * s * (1 - k); b.z += dz / d * s * (1 - k); }
    }
  }

  // ------------------------------------------------------------------ oleadas y mejoras
  private turno(dt: number) {
    if (this.fase === 'lucha') {
      if (this.yo.estado === 'muerto') { this.fase = 'derrota'; this.sucesos.push({ tipo: 'derrota' }); }
      else if (!this.vivos().length) { this.fase = 'descanso'; this.falta = 2.4; this.fijado = undefined; }
    } else if (this.fase === 'descanso' && (this.falta -= dt) <= 0) {
      if (this.oleada >= OLEADAS.length) { this.fase = 'victoria'; this.sucesos.push({ tipo: 'victoria' }); }
      else if (this.oleada > 0 && this.nivel <= this.oleada) { this.fase = 'mejora'; const m = Object.keys(MEJORAS) as Mejora[]; this.ofertas = []; while (this.ofertas.length < 3) this.ofertas.push(m.splice(Math.floor(this.azar() * m.length), 1)[0]); this.sucesos.push({ tipo: 'mejora' }); }
      else this.entran();
    }
  }
  private entran() {
    const quienes = OLEADAS[this.oleada++], frente = Math.atan2(-this.yo.x, -this.yo.z); this.rivales = this.rivales.filter(r => r.estado === 'muerto' && r.t < 3);
    quienes.forEach((tipo, i) => { const a = frente + (i - (quienes.length - 1) / 2) * .55, x = Math.sin(a) * (RADIO - 1), z = Math.cos(a) * (RADIO - 1), r = this.nuevo(tipo, x, z, Math.atan2(-x, -z)); r.puesto = Math.atan2(x - this.yo.x, z - this.yo.z); r.espera += i * .9; this.rivales.push(r); });
    this.fase = 'lucha'; this.sucesos.push({ tipo: 'oleada', numero: this.oleada });
  }
  elige(m: Mejora) {
    if (this.fase !== 'mejora' || !this.ofertas.includes(m)) return; this.mejoras.push(m); this.nivel++; const yo = this.yo;
    if (m === 'vida') yo.vidaMax += 30; if (m === 'aguante') this.aguanteMax += 25;
    yo.vida = Math.min(yo.vidaMax, yo.vida + Math.round(yo.vidaMax * .5)); this.aguante = this.aguanteMax; this.memoria = undefined; this.fase = 'descanso'; this.falta = .8;
  }
  recoge() { const s = this.sucesos; this.sucesos = []; return s; }
}
