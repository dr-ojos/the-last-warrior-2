// Reglas de La Senda del Dragón: una peregrinación de 6 km. Explanadas de combate, sellos que abren la última
// puerta, descansos que guardan el viaje, corrientes de aire que llevan de un lado a otro y la cumbre.
// `suelo` es la cota que se pisa, como en el mundo abierto.
import { Mundo, type Sitio } from './mundo.ts';
import type { Batalla, Senda, Terreno } from './mundo-datos.ts';
import { Partida, type Luchador, type Orden, type Tipo } from './reglas.ts';

const HONDO = 1.1, PENDIENTE = 1.05, CAIDA = 5.5, RETIRADA = 20, /** metros de la senda a partir de los que se busca el tramo más próximo en toda ella */ LEJOS = 45;
/** quién llega a cada explanada cuando caen los primeros */
export const REFUERZOS: Record<string, Tipo[][]> = {
  'Arena de los Náufragos': [['veterano']],
  'Pradera de los Duelos': [['veterano', 'recluta']],
  'Explanada del Juramento': [['veterano', 'recluta']],
  'Claro de los Kami': [['veterano', 'veterano']],
  'Meseta del Trueno': [['veterano', 'veterano']],
  'Terraza de los Arces': [['campeon']],
  'Explanada de las Nubes': [['campeon']],
  'Umbral del Dragón': [['campeon', 'recluta']],
  // en los caminos apartados
  'Campana del Monasterio': [['veterano', 'veterano']],
  'Patio de la Grulla Negra': [['campeon', 'recluta']],
  'Campo de las Mil Espadas': [['veterano', 'veterano', 'recluta']],
};
export const OLEADAS_CUMBRE: Tipo[][] = [['veterano', 'veterano', 'recluta'], ['campeon', 'recluta'], ['kitsune']];
/** lo que cambia de una ruta a otra: quién llega y cómo se llaman las cosas */
export interface Relato { refuerzos: Record<string, Tipo[][]>; oleadas: Tipo[][]; puerta: string; arena: string; amuleto: string; explanada: string; /** la puerta solo cierra a esta altura o más arriba */ desde?: number }
export const RELATO: Relato = { refuerzos: REFUERZOS, oleadas: OLEADAS_CUMBRE, puerta: 'la Puerta del Dragón', arena: 'Templo del Dragón', amuleto: 'Amuleto del peregrino', explanada: 'Explanada conquistada' };
const alza = (t: string) => t[0].toUpperCase() + t.slice(1);
/** lo que se conserva entre partidas */
export interface Viaje { descanso: number; vistos: number[]; vencidos: string[]; sellos: string[]; amuletos: number[]; lugares?: string[] }
export type Hecho = { tipo: 'lugar' | 'sello' | 'amuleto' | 'descanso' | 'puerta' | 'capitulo' | 'viento' | 'refuerzos' | 'conquista'; n: number };
const suave = (x: number) => x * x * (3 - 2 * x);

export class Dragon extends Mundo {
  readonly relato: Relato;
  readonly senda: Senda;
  readonly sellos = new Set<string>(); readonly amuletos = new Set<number>(); readonly vistos = new Set<number>([0]); readonly lugares = new Set<string>();
  /** el camino apartado por el que se anda, si no se está en la senda */ ramal = '';
  descanso = 0; capitulo = -1; /** el que acaba de empezar */ hechos: Hecho[] = [];
  /** 0 a 7: cuánto se ha avanzado por los capítulos en el sitio donde se está */ avance = 0;
  viento?: { n: number; t: number; dura: number; x: number; z: number; y: number }; private calma = 0; private espera = 0;
  /** cuántas tandas han entrado ya en la explanada */ tanda = 0; private llegan = 0; private cercano = 0; private junto = true; private llama = false;
  constructor(semilla: number, terreno: Terreno, viaje?: Viaje, relato = RELATO) {
    super(semilla, terreno, '-'); this.relato = relato; this.oleadas = relato.oleadas; this.senda = terreno.indice.senda!;
    if (viaje) { viaje.vencidos.forEach(n => this.vencidos.add(n)); viaje.sellos.forEach(n => this.sellos.add(n)); viaje.vistos.forEach(n => this.vistos.add(n)); viaje.amuletos.forEach(n => this.amuletos.add(n)); viaje.lugares?.forEach(n => this.lugares.add(n)); this.descanso = Math.max(0, Math.min(this.senda.descansos.length - 1, viaje.descanso)); }
    this.aparece(this.descanso);
  }
  override encarna(quien: Parameters<Partida['encarna']>[0]) { super.encarna(quien); for (const n of this.amuletos) this.premia(n); return this; }
  get viaje(): Viaje { return { descanso: this.descanso, vistos: [...this.vistos], vencidos: [...this.vencidos], sellos: [...this.sellos], amuletos: [...this.amuletos], lugares: [...this.lugares] }; }
  get abierta() { return this.sellos.size >= this.senda.sellos.length; }
  /** planta al jugador en un descanso; también sirve para viajar entre los ya vistos */
  aparece(n: number) {
    const d = this.senda.descansos[n], r = this.senda.ruta; this.descanso = n; this.junto = true; this.planta(this.yo, d); this.yo.y = this.yo.v = 0; this.cercano = r.reduce((a, q, i) => Math.hypot(q[0] - d.x, q[1] - d.z) < Math.hypot(r[a][0] - d.x, r[a][1] - d.z) ? i : a, 0);
    const a = r[Math.min(r.length - 1, this.cercano + 2)]; this.yo.giro = Math.atan2(a[0] - d.x, a[1] - d.z); this.avance = r[this.cercano][3]; this.viento = undefined; this.ramal = ''; if (this.terreno && this.apartado()) this.yo.giro = Math.PI * 1.5;
  }
  viaja(n: number) { if (!this.vistos.has(n) || this.batalla || !this.enCalle || this.yo.estado === 'muerto' || this.especial) return false; this.aparece(n); return true; }

  protected override nuevo(tipo: Tipo, x: number, z: number, giro: number) { const l = super.nuevo(tipo, x, z, giro); if (this.terreno && !this.enCalle) l.suelo = this.senda.cumbre; return l; }
  override limita(l: { x: number; z: number }, margen = 0) {
    if (!this.terreno || !this.enCalle) { super.limita(l, margen); return; }
    if (!('id' in l)) return;                                             // un punto de paso, no un cuerpo
    const t = this.terreno, c = l as Luchador, a: Sitio = this.antes.get(c) ?? { x: c.x, z: c.z }, pie = c.suelo ?? 0; t.aparta(c, pie);
    const moja = (x: number, z: number, y: number) => t.agua(x, z) - y;
    const sirve = (x: number, z: number) => {
      if (!this.abierta && pie >= (this.relato.desde ?? -1e9) && this.cierra(x, z)) return undefined;
      const s = t.pisa(x, z, pie); if (s.obra) return pie - s.y > CAIDA ? undefined : s.y; if (pie - s.y > CAIDA) return undefined;
      const hondo = moja(x, z, s.y); if (hondo > HONDO && hondo > moja(a.x, a.z, t.altura(a.x, a.z))) return undefined;
      const d = Math.hypot(x - a.x, z - a.z);
      if (d > 1e-6 && s.y - pie > .03 && !(a.obra && s.y - pie < .62)) { const k = .7 / d, h = t.altura(x + (x - a.x) * k, z + (z - a.z) * k); if ((h - t.altura(a.x, a.z)) / (d + .7) > PENDIENTE && s.y - pie > d * PENDIENTE * .8) return undefined; }
      return s.y;
    };
    let y = sirve(c.x, c.z);
    if (y === undefined) { const x = c.x, z = c.z; if ((y = sirve(x, a.z)) !== undefined) c.z = a.z; else if ((y = sirve(a.x, z)) !== undefined) c.x = a.x; else { c.x = a.x; c.z = a.z; y = t.pisa(a.x, a.z, pie).y; } }
    if (y < pie - .62) c.y += pie - y;
    c.suelo = y; a.x = c.x; a.z = c.z; a.obra = t.pisa(c.x, c.z, y).obra; this.antes.set(c, a);
  }
  /** el velo de talismanes entre las dos torres de la puerta, que también guarda la montaña por los lados */
  private cierra(x: number, z: number) { const [px, pz, , g] = this.senda.puerta, dx = x - px, dz = z - pz, s = Math.sin(g), c = Math.cos(g); return Math.abs(dx * s + dz * c) < .8 && Math.abs(dx * c - dz * s) < 60 || Math.hypot(x, z) < Math.hypot(px, pz) - 34; }

  override paso(dt: number, o: Orden) {
    if (this.viento) { this.vuela_(dt); return; }
    Partida.prototype.paso.call(this, dt, o);
    if (this.enCalle) this.limita(this.yo);
  }
  /** la corriente sube, cruza y deja en tierra; nadie más se mueve mientras tanto */
  private vuela_(dt: number) {
    const v = this.viento!, { a, alto } = this.senda.vientos[v.n], yo = this.yo; v.t = Math.min(v.dura, v.t + dt); this.tiempo += dt; const u = v.t / v.dura, k = suave(u);
    const x = v.x + (a[0] - v.x) * k, z = v.z + (a[1] - v.z) * k; yo.x = x; yo.z = z; yo.suelo = v.y + (a[2] - v.y) * k; yo.y = Math.sin(u * Math.PI) ** .8 * alto; yo.giro = Math.atan2(a[0] - v.x, a[1] - v.z); yo.v = 0;
    if (yo.clip !== 'NinjaJump_Land') { yo.clip = 'NinjaJump_Land'; yo.serie++; } yo.ritmo = 0; yo.tClip = .02 + .06 * Math.sin(v.t * 3) ** 2; yo.t += dt; this.aguante = Math.min(this.aguanteMax, this.aguante + 40 * dt);
    if (u >= 1) { this.viento = undefined; this.calma = 1.2; yo.y = 0; yo.estado = 'libre'; yo.t = 0; yo.ritmo = 1; yo.tClip = .3; this.planta(yo, { x: a[0], z: a[1], y: a[2] }); this.sucesos.push({ tipo: 'cae', de: yo.id }); }
  }

  private premia(n: number) { if (n % 2) { this.aguanteMax += 10; this.aguante += 10; } else { this.yo.vidaMax += 8; this.yo.vida += 8; } }
  private anota(tipo: Hecho['tipo'], n: number) { this.hechos.push({ tipo, n }); }
  recogeHechos() { const h = this.hechos; this.hechos = []; return h; }

  /** metros de senda que faltan hasta la cumbre */
  get resta() { return Math.round(this.senda.largo * (1 - this.cercano / (this.senda.ruta.length - 1))); }
  protected override turno(dt: number) {
    if (!this.enCalle) { Partida.prototype['turno'].call(this, dt); return; }
    const yo = this.yo, { x, z } = yo, S = this.senda; if (this.fase === 'derrota') return;
    if (yo.estado === 'muerto') { this.fase = 'lucha'; Partida.prototype['turno'].call(this, dt); return; }
    this.sigueRuta(); this.calma -= dt; if (this.rivales.length && !this.especial && !this.remate) this.rivales = this.rivales.filter(r => r.estado !== 'muerto' || r.t < 3);
    if (this.batalla) { this.pelea(dt); return; }
    for (const [i, q] of (S.lugares ?? []).entries()) if (!this.lugares.has(q.nombre) && Math.hypot(q.x - x, q.z - z) < q.r && Math.abs(q.y - (yo.suelo ?? 0)) < 9) { this.lugares.add(q.nombre); this.aguante = this.aguanteMax; this.anota('lugar', i); this.espera = 2.4; }      // primero se ve el sitio; la pelea, un momento después
    if ((this.espera -= dt) <= 0) for (const q of this.terreno.indice.batallas) if (!this.vencidos.has(q.nombre) && Math.hypot(q.x - x, q.z - z) < Math.max(7, q.r - 2) && Math.abs(q.y - (yo.suelo ?? 0)) < 4) { this.tanda = 0; this.abre(q); return; }
    S.descansos.forEach((d, i) => {
      if (Math.hypot(d.x - x, d.z - z) > 4.6 || Math.abs(d.y - (yo.suelo ?? 0)) > 3) return; const nuevo = !this.vistos.has(i); if (!nuevo && this.descanso === i && (this.junto || yo.vida >= yo.vidaMax)) return;
      this.vistos.add(i); this.descanso = i; this.junto = true; yo.vida = yo.vidaMax; this.aguante = this.aguanteMax; this.anota('descanso', i); if (nuevo) this.aviso = [d.nombre, 'Viaje guardado. Vida restaurada'];
    });
    const d = S.descansos[this.descanso]; if (Math.hypot(d.x - x, d.z - z) > 9) this.junto = false;
    S.sellos.forEach((s, i) => { if (this.sellos.has(s.nombre) || !this.vencidos.has(s.nombre) || Math.hypot(s.x - x, s.z - z) > 4.4) return; this.sellos.add(s.nombre); this.gana(100); yo.vida = yo.vidaMax; this.anota('sello', i); this.aviso = [`Sello: ${s.nombre}`, this.abierta ? `${alza(this.relato.puerta)} se ha abierto` : `Faltan ${S.sellos.length - this.sellos.size} para abrir ${this.relato.puerta}`]; if (this.abierta) this.anota('puerta', 0); });
    S.amuletos.forEach((a, i) => { if (this.amuletos.has(i) || Math.hypot(a[0] - x, a[1] - z) > 2 || Math.abs(a[2] - (yo.suelo ?? 0)) > 3) return; this.amuletos.add(i); this.premia(i); this.anota('amuleto', i); this.aviso = [this.relato.amuleto, i % 2 ? '+10 de aguante' : '+8 de vida']; });
    if (this.calma <= 0 && yo.estado === 'libre') S.vientos.forEach((v, i) => { if (!this.viento && Math.hypot(v.de[0] - x, v.de[1] - z) < 1.7 && Math.abs(v.de[2] - (yo.suelo ?? 0)) < 2) { this.viento = { n: i, t: 0, dura: 1.6 + Math.hypot(v.a[0] - v.de[0], v.a[1] - v.de[1]) / 34, x, z, y: yo.suelo ?? 0 }; this.anota('viento', i); this.sucesos.push({ tipo: 'salta', de: yo.id }); } });
    const [px, pz] = S.puerta, cerca = Math.hypot(x - px, z - pz) < 9; if (cerca && !this.abierta && !this.llama) this.aviso = [`${alza(this.relato.puerta)} está sellada`, `Busca ${S.sellos.filter(s => !this.sellos.has(s.nombre)).map(s => s.nombre).join(', ')}`]; this.llama = cerca;
    if (Math.hypot(x, z) < 15.9 && this.abierta && Math.abs((yo.suelo ?? 0) - S.cumbre) < 30) { this.enCalle = false; yo.suelo = S.cumbre; yo.vida = yo.vidaMax; this.aguante = this.aguanteMax; this.aviso = [this.relato.arena, 'Vida y aguante recuperados']; }
  }
  private sigueRuta() {
    const r = this.senda.ruta, d = (i: number) => (r[i][0] - this.yo.x) ** 2 + (r[i][1] - this.yo.z) ** 2; let i = this.cercano, mejor = d(i); for (let k = Math.max(0, i - 40); k < Math.min(r.length, i + 40); k++) { const q = d(k); if (q < mejor) { mejor = q; i = k; } }
    if (mejor > LEJOS ** 2 && this.apartada) for (let k = 0; k < r.length; k++) { const q = d(k); if (q < mejor) { mejor = q; i = k; } }      // se ha vuelto a la senda por otro sitio
    this.cercano = i; if (this.apartado(mejor)) return; this.avance = r[i][3]; const c = Math.min(this.senda.capitulos.length - 1, Math.floor(this.avance + .001)); if (c !== this.capitulo) { const sube = c > this.capitulo; this.capitulo = c; if (sube) this.anota('capitulo', c); }
  }
  private get apartada() { return this.terreno.indice.caminos.some(c => c.c); }
  /** en un camino apartado mandan la hora y el paisaje de ese camino, y no se anuncia ningún capítulo */
  private apartado(senda = Infinity) {
    this.ramal = ''; if (senda < 30 ** 2) return false; if (senda === Infinity) senda = Math.min(...this.senda.ruta.map(q => (q[0] - this.yo.x) ** 2 + (q[1] - this.yo.z) ** 2)); if (senda < 30 ** 2) return false; let mejor = senda;
    for (const c of this.terreno.indice.caminos) if (c.c) c.p.forEach((q, k) => { const m = (q[0] - this.yo.x) ** 2 + (q[1] - this.yo.z) ** 2; if (m < mejor) { mejor = m; this.ramal = c.nombre; this.avance = c.c![k]; } });
    return !!this.ramal;
  }
  /** en las explanadas entran refuerzos; en los demás combates basta con vencer a los que hay */
  private pelea(dt: number) {
    const b = this.batalla!, yo = this.yo, lejos = Math.hypot(yo.x - b.x, yo.z - b.z); if (this.especial || this.remate) return;
    if (!this.vivos().length) {
      const refuerzo = this.relato.refuerzos[b.nombre]?.[this.tanda];
      if (refuerzo) { if (!this.llegan) { this.llegan = 1.6; this.fijado = undefined; yo.vida = Math.min(yo.vidaMax, yo.vida + yo.vidaMax * .5); this.aguante = this.aguanteMax; this.aviso = [b.nombre, 'Llegan refuerzos']; this.anota('refuerzos', this.tanda); } if ((this.llegan -= dt) > 0) return; this.llegan = 0; this.tanda++; this.entran_(b, refuerzo); return; }
      this.vencidos.add(b.nombre); this.conquistas++; yo.vida = Math.min(yo.vidaMax, yo.vida + yo.vidaMax * .6); this.aguante = this.aguanteMax; this.gana(60); this.anota('conquista', this.conquistas);
      const sello = this.senda.sellos.some(s => s.nombre === b.nombre); this.aviso = [b.nombre, sello ? 'El sello está libre. Acércate al altar' : this.senda.explanadas.includes(b.nombre) ? this.relato.explanada : 'Paso despejado'];
    } else if (lejos > b.r + RETIRADA) { this.rivales = []; this.aviso = [b.nombre, 'Te has retirado']; } else return;
    this.batalla = undefined; this.llegan = 0; this.fijado = undefined; this.fase = 'descanso';
  }
  private entran_(b: Batalla, tipos: Tipo[]) {
    const antes = this.rivales; this.rivales = []; const aviso = this.aviso; this.abre({ ...b, rivales: tipos as Batalla['rivales'] }); this.batalla = b; this.aviso = aviso; this.rivales.push(...antes);
  }
}
