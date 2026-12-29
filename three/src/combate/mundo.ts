// Reglas del mundo abierto: el distrito de siempre en el centro y, alrededor, un terreno con alturas,
// terrazas, puentes, agua y campos de batalla. `suelo` es la cota que pisa cada luchador; `y`, cuánto está en el aire.
import { Distrito } from './distrito.ts';
import type { Batalla, Terreno } from './mundo-datos.ts';
import type { Golpe, Luchador } from './reglas.ts';

const HONDO = 1.15, PENDIENTE = 1.05, RETIRADA = 20;
export interface Sitio { x: number; z: number; /** pisaba una construcción */ obra?: boolean }

export class Mundo extends Distrito {
  readonly terreno: Terreno;
  batalla?: Batalla;
  /** lo que se acaba de conquistar, para la pantalla */ conquistas = 0;
  protected antes = new WeakMap<object, Sitio>();
  constructor(semilla: number, terreno: Terreno, zona?: string) {
    super(semilla, 'avenida'); this.terreno = terreno;
    const q = terreno.indice.zonas.find(z => z.id === zona), en = q && q.id !== 'distrito' && q.id !== 'arrabal' ? terreno.despejado(q.x, q.z) : { x: 268, z: 110, y: 0 };
    this.planta(this.yo, en); this.yo.giro = -Math.PI / 2;
  }
  planta(l: Luchador, en: { x: number; z: number; y: number }) { l.x = en.x; l.z = en.z; l.suelo = en.y; this.antes.set(l, { x: l.x, z: l.z }); }

  /** proyecta sobre la boca más próxima; `d` es lo que habría que moverse */
  private boca(x: number, z: number, m: number) {
    let mejor = { x, z, d: Infinity };
    for (const [x0, z0, x1, z1, r] of this.terreno.indice.bocas) {
      const dx = x1 - x0, dz = z1 - z0, f = Math.max(0, Math.min(1, ((x - x0) * dx + (z - z0) * dz) / (dx * dx + dz * dz))), cx = x0 + dx * f, cz = z0 + dz * f, d = Math.hypot(x - cx, z - cz), fuera = d - (r - m); if (fuera <= 0) return { x, z, d: 0 };
      if (fuera < mejor.d) mejor = { x: cx + (x - cx) / d * (r - m), z: cz + (z - cz) / d * (r - m), d: fuera };
    }
    return mejor;
  }
  override limita(l: { x: number; z: number }, margen = 0) {
    if (!this.enCalle || !this.terreno) return super.limita(l, margen);
    const t = this.terreno;
    if (!('id' in l)) { if (t.enViejo(l.x, l.z) && this.boca(l.x, l.z, .5).d) super.limita(l, margen); return; }      // un punto de paso, no un cuerpo
    const c = l as Luchador, a: Sitio = this.antes.get(c) ?? { x: c.x, z: c.z }, pie = c.suelo ?? 0;
    const sirve = (x: number, z: number) => {
      const s = t.pisa(x, z, pie); if (s.obra) return s.y;
      if (t.enViejo(x, z)) return s.y;
      const d = Math.hypot(x - a.x, z - a.z); if (t.agua(x, z) - s.y > HONDO && t.agua(x, z) - s.y > t.agua(a.x, a.z) - t.altura(a.x, a.z)) return undefined;
      if (d > 1e-6 && s.y - pie > .03 && !(a.obra && s.y - pie < .62)) { const k = .7 / d, h = t.altura(x + (x - a.x) * k, z + (z - a.z) * k); if ((h - t.altura(a.x, a.z)) / (d + .7) > PENDIENTE && s.y - pie > d * PENDIENTE * .8) return undefined; }
      return s.y;
    };
    if (t.enViejo(c.x, c.z)) {
      const b = this.boca(c.x, c.z, .5);
      if (b.d) {
        const q = { x: c.x, z: c.z }; super.limita(q, margen); const d = Math.hypot(q.x - c.x, q.z - c.z), dentro = t.enViejo(a.x, a.z);
        if (!dentro) { c.x = a.x; c.z = a.z; if (b.d < 1) { c.x = b.x; c.z = b.z; } } else if (d <= b.d) { c.x = q.x; c.z = q.z; } else { c.x = b.x; c.z = b.z; }
      }
    } else t.aparta(c, pie);
    let y = sirve(c.x, c.z);
    if (y === undefined) { const x = c.x, z = c.z; if ((y = sirve(x, a.z)) !== undefined) c.z = a.z; else if ((y = sirve(a.x, z)) !== undefined) c.x = a.x; else { c.x = a.x; c.z = a.z; y = t.pisa(a.x, a.z, pie).y; } }
    if (y < pie - .62) c.y += pie - y;                                    // se queda en el aire y cae
    c.suelo = y; a.x = c.x; a.z = c.z; a.obra = t.pisa(c.x, c.z, y).obra; this.antes.set(c, a);
  }
  override alcanza(l: Luchador, q: Luchador, h: Golpe) { return Math.abs((l.suelo ?? 0) - (q.suelo ?? 0)) < 1.6 && super.alcanza(l, q, h); }

  /** lo que tiene delante quien juega: el campo de batalla más próximo sin conquistar */
  destino() { let mejor: Batalla | undefined, d = Infinity; for (const b of this.terreno.indice.batallas) { const q = Math.hypot(b.x - this.yo.x, b.z - this.yo.z); if (q < d && !this.vencidos.has(b.nombre)) { d = q; mejor = b; } } return mejor && { batalla: mejor, metros: Math.round(d) }; }
  protected override turno(dt: number) {
    const yo = this.yo, b = this.batalla;
    if (!b) {
      super.turno(dt); if (!this.enCalle || this.encuentro || this.fase === 'derrota' || yo.estado === 'muerto') return;
      for (const q of this.terreno.indice.batallas) if (!this.vencidos.has(q.nombre) && Math.hypot(q.x - yo.x, q.z - yo.z) < Math.max(8, q.r - 1) && Math.abs(q.y - (yo.suelo ?? 0)) < 5) { this.abre(q); break; }
      return;
    }
    if (yo.estado === 'muerto') { this.enCalle = false; super.turno(dt); this.enCalle = true; return; }      // la derrota es la de siempre
    if (this.especial || this.remate) return;
    if (!this.vivos().length) {
      this.vencidos.add(b.nombre); this.conquistas++; yo.vida = Math.min(yo.vidaMax, yo.vida + yo.vidaMax * .6); this.aguante = this.aguanteMax; this.gana(60); this.aviso = [b.nombre, 'Zona conquistada'];
    } else if (Math.hypot(yo.x - b.x, yo.z - b.z) > b.r + RETIRADA) { this.rivales = []; this.aviso = [b.nombre, 'Te has retirado']; } else return;
    this.batalla = undefined; this.fijado = undefined; this.fase = 'descanso';
  }
  protected abre(b: Batalla) {
    this.batalla = b; this.fase = 'lucha'; const yo = this.yo, lejos = Math.atan2(b.x - yo.x, b.z - yo.z);
    b.rivales.forEach((tipo, i) => {
      const a = lejos + (i - (b.rivales.length - 1) / 2) * .8, d = Math.min(b.r * .55, 7), en = this.terreno.despejado(b.x + Math.sin(a) * d, b.z + Math.cos(a) * d, b.y); const r = this.nuevo(tipo, en.x, en.z, Math.atan2(yo.x - en.x, yo.z - en.z)); this.planta(r, en); r.puesto = Math.atan2(en.x - yo.x, en.z - yo.z); r.espera += i * .5; this.rivales.push(r);
    });
    this.aviso = [b.nombre, b.rivales.length === 1 ? 'Un rival' : `${b.rivales.length} rivales`];
  }
}
