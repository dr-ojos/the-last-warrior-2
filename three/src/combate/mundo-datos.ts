// Los datos del mundo abierto que genera Blender (sh taller.sh mundo datos), sin nada de Three.js:
// alturas, agua, trazos del suelo, piezas con lo que se pisa y lo que choca, y campos de batalla.
export interface Tipo { n: string; g: string; r: number; y: [number, number]; v: [number, number]; i: [number, number, number]; s: number[][]; c: number[][]; l: number[][]; /** llamas: x, y, z, tamaño y clase */ f?: number[][]; o: number }
export interface Batalla { nombre: string; x: number; z: number; y: number; r: number; rivales: ('recluta' | 'veterano' | 'campeon')[] }
export interface Zona { id: string; nombre: string; x: number; z: number; r: number; y: number }
export interface Indice {
  lado: number; paso: number; n: number; centro: [number, number]; mar: number; viejo: [number, number, number, number]; bocas: number[][];
  capas: { total: number; hojas: number; suelos: number; lado: number }; piezas: Tipo[]; especies: [number, number][];
  zonas: Zona[]; batallas: Batalla[]; caminos: { nombre: string; r: number; p: number[][]; /** a qué capítulo se parece cada punto de un camino apartado */ c?: number[] }[]; /** solo en La Senda del Dragón */ senda?: Senda;
}
type Punto = [number, number, number];
export interface Senda {
  /** x, z, altura y capítulo (0 a 7) cada pocos metros */ ruta: number[][]; largo: number; capitulos: { id: string; nombre: string }[]; descansos: Hito[]; sellos: Hito[]; vientos: { de: Punto; a: Punto; alto: number }[]; amuletos: Punto[];
  /** x, z, altura y giro */ puerta: number[]; explanadas: string[]; /** `capital`: la ciudad a la que lleva la senda; sin nada, la propia senda */ paisaje?: string; cascadas: { a: Punto; b: Punto; ancho: number }[]; cumbre: number;
  /** sitios con nombre fuera de la ruta, que se descubren al llegar */ lugares?: (Hito & { r: number; frase: string })[]; /** agua caliente: x, z, altura y radio */ vapores?: number[][];
}
export interface Hito { nombre: string; x: number; z: number; y: number; /** el camino apartado en el que está */ via?: string }
/** columnas de cada pieza colocada: tipo, x, y, z, giro, escala x, escala y, escala z, azar */
export const COLUMNAS = 9;
const CAJA = 9, CELDA = 8;

export async function descomprime(b: ArrayBuffer): Promise<ArrayBuffer> {
  return new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
}
/** deshace la diferencia con el vecino (mundo.py, `delta`) */
function alturas(b: ArrayBuffer, n: number) {
  const o = new Uint8Array(b), m = n * n, r = new Float32Array(m); let fila = 0;
  for (let j = 0; j < n; j++) { let v = 0; for (let i = 0; i < n; i++) { const k = j * n + i, d = o[k] << 8 | o[m + k]; if (!i) v = fila = fila + d & 65535; else v = v + d & 65535; r[k] = v / 100 - 100; } }
  return r;
}

export type Lee = (nombre: string) => Promise<ArrayBuffer>;
export async function cargaMundo(lee: Lee) {
  const [indice, ...b] = await Promise.all([lee('mundo.json'), ...['alturas', 'nivel', 'trazos', 'suelos', 'piezas', 'naturaleza'].map(async n => descomprime(await lee(n + '.bin')))]);
  return new Terreno(JSON.parse(new TextDecoder().decode(indice)), b);
}

export class Terreno {
  readonly indice: Indice; readonly h: Float32Array; readonly nivel: Float32Array;
  /** cuatro planos de n × n: asfalto, camino, losa y ciudad; distancia al borde, 128 = borde, 16 por metro */ readonly trazos: Uint8Array;
  /** bosque, cultivo, patio de hierro y distancia al agua (8 por metro) */ readonly suelos: Uint8Array;
  readonly piezas: Float32Array; /** plantas por celdas de 64 m: cuántas hay en cada una y sus ocho bytes */ readonly cuentas: Uint32Array; readonly plantas: DataView; readonly nPlantas: number;
  readonly x0: number; readonly z0: number; readonly n: number;
  private pisos: number[] = []; private cajas: number[] = []; private porPiso = new Map<number, number[]>(); private porCaja = new Map<number, number[]>();
  constructor(indice: Indice, [h, nivel, trazos, suelos, piezas, plantas]: ArrayBuffer[]) {
    this.indice = indice; this.n = indice.n; this.h = alturas(h, this.n); this.nivel = alturas(nivel, this.n); this.trazos = new Uint8Array(trazos); this.suelos = new Uint8Array(suelos);
    this.piezas = new Float32Array(piezas); this.cuentas = new Uint32Array(plantas, 0, 4096); this.plantas = new DataView(plantas, 16384); this.nPlantas = this.plantas.byteLength / 8;
    this.x0 = indice.centro[0] - indice.lado / 2; this.z0 = indice.centro[1] - indice.lado / 2;
    for (let i = 0; i < this.piezas.length; i += COLUMNAS) { const p = this.piezas; this.levanta(indice.piezas[p[i]], p[i + 1], p[i + 2], p[i + 3], p[i + 4], p[i + 5], p[i + 6], p[i + 7]); }
    for (let i = 0; i < this.nPlantas; i++) { const q = this.planta(i), t = indice.piezas[indice.especies[q.especie][0]]; if (t.c.length) this.levanta(t, q.x, this.altura(q.x, q.z), q.z, q.giro, q.k, q.k, q.k); }
  }
  planta(i: number) { const v = this.plantas, o = i * 8; return { especie: v.getUint8(o), giro: v.getUint8(o + 1) / 256 * Math.PI * 2, k: v.getUint8(o + 2) / 128, azar: v.getUint8(o + 3) / 255, x: this.x0 + v.getUint16(o + 4, true) / 16, z: this.z0 + v.getUint16(o + 6, true) / 16 }; }

  // --- lo que se pisa y lo que choca, llevado a su sitio
  private levanta(t: Tipo, x: number, y: number, z: number, giro: number, kx: number, ky: number, kz: number) {
    const s = Math.sin(giro), c = Math.cos(giro);
    const pon = (q: number[], lista: number[], mapa: Map<number, number[]>) => {
      const lx = q[0] * kx, lz = q[1] * kz, recto = Math.abs(Math.cos(q[4])) > .7, a = q[2] * (recto ? kx : kz), f = q[3] * (recto ? kz : kx), g = giro + q[4], sg = Math.sin(g), cg = Math.cos(g), px = x + lx * c + lz * s, pz = z - lx * s + lz * c;
      const id = lista.length; lista.push(px, pz, a, f, sg, cg, y + q[5] * ky, y + q[6] * ky, q[7] * ky);
      const ex = Math.abs(cg) * a + Math.abs(sg) * f + .6, ez = Math.abs(sg) * a + Math.abs(cg) * f + .6;
      for (let i = Math.floor((px - ex) / CELDA); i <= Math.floor((px + ex) / CELDA); i++) for (let j = Math.floor((pz - ez) / CELDA); j <= Math.floor((pz + ez) / CELDA); j++) { const k = i * 4096 + j, l = mapa.get(k); if (l) l.push(id); else mapa.set(k, [id]); }
    };
    for (const q of t.s) pon(q, this.pisos, this.porPiso);
    for (const q of t.c) pon(q, this.cajas, this.porCaja);
  }

  /** altura del terreno, con los mismos triángulos que se dibujan */
  altura(x: number, z: number, m = this.h) {
    const n = this.n, u = Math.max(0, Math.min(n - 1.001, (x - this.x0) / this.indice.paso)), v = Math.max(0, Math.min(n - 1.001, (z - this.z0) / this.indice.paso)), i = Math.floor(u), j = Math.floor(v), a = u - i, b = v - j;
    // las filas del archivo van de arriba abajo en el mapa (x) y las columnas de izquierda a derecha (−z)
    const k = this.celda(i, j), p = m[k], q = m[this.celda(i + 1, j)], r = m[this.celda(i, j + 1)], t = m[this.celda(i + 1, j + 1)];
    return a > b ? p + (q - p) * a + (t - q) * b : p + (r - p) * b + (t - r) * a;
  }
  celda(i: number, j: number) { return i * this.n + (this.n - 1 - j); }
  agua(x: number, z: number) { return this.altura(x, z, this.nivel); }
  /** capa 0-3 de `trazos` en metros hasta el borde, negativo dentro */
  trazo(capa: number, x: number, z: number) { const n = this.n, i = Math.max(0, Math.min(n - 1, Math.round((x - this.x0) / this.indice.paso))), j = Math.max(0, Math.min(n - 1, Math.round((z - this.z0) / this.indice.paso))); return (this.trazos[capa * n * n + this.celda(i, j)] - 128) / 16; }

  /** la superficie más alta a la que se llega desde `pie`, contando escaleras, terrazas y puentes */
  pisa(x: number, z: number, pie: number, sube = .62) {
    let y = this.altura(x, z), obra = false; const l = this.porPiso.get(Math.floor(x / CELDA) * 4096 + Math.floor(z / CELDA)), p = this.pisos;
    if (y > pie + 2.5) y = -Infinity;                                     // se está debajo: un túnel o una bodega
    if (l) for (const i of l) {
      const dx = x - p[i], dz = z - p[i + 1], u = dx * p[i + 5] - dz * p[i + 4], v = dx * p[i + 4] + dz * p[i + 5]; if (Math.abs(u) > p[i + 2] + .02 || Math.abs(v) > p[i + 3] + .02) continue;
      const a = p[i + 6] + (p[i + 7] - p[i + 6]) * (v / p[i + 3] * .5 + .5); if (a <= pie + sube && a > y - .02) { y = a; obra = true; }
    }
    return { y: y === -Infinity ? pie : y, obra };
  }
  /** saca un círculo de los muros que tocan un cuerpo entre `pie` y `pie + 1,5` */
  aparta(l: { x: number; z: number }, pie: number, radio = .42) {
    const p = this.cajas; let toca = false;
    for (let vuelta = 0; vuelta < 3; vuelta++) {
      const lista = this.porCaja.get(Math.floor(l.x / CELDA) * 4096 + Math.floor(l.z / CELDA)); if (!lista) return toca; let movio = false;
      for (const i of lista) {
        const dx = l.x - p[i], dz = l.z - p[i + 1], s = p[i + 4], c = p[i + 5], u = dx * c - dz * s, v = dx * s + dz * c, a = p[i + 2], f = p[i + 3]; if (Math.abs(u) > a + radio || Math.abs(v) > f + radio) continue;
        const base = p[i + 6] + (p[i + 7] - p[i + 6]) * Math.max(0, Math.min(1, v / f * .5 + .5)); if (base > pie + 1.55 || base + p[i + 8] < pie + .46) continue;
        const cu = Math.max(-a, Math.min(a, u)), cv = Math.max(-f, Math.min(f, v)); let nu = u, nv = v; const d = Math.hypot(u - cu, v - cv);
        if (d >= radio) continue;
        if (d > 1e-5) { nu = cu + (u - cu) / d * radio; nv = cv + (v - cv) / d * radio; } else if (a - Math.abs(u) < f - Math.abs(v)) nu = Math.sign(u || 1) * (a + radio); else nv = Math.sign(v || 1) * (f + radio);
        l.x = p[i] + nu * c + nv * s; l.z = p[i + 1] - nu * s + nv * c; movio = toca = true;
      }
      if (!movio) break;
    }
    return toca;
  }
  /** un sitio despejado y seco cerca de un punto, mejor si está en un camino */
  despejado(x: number, z: number, y?: number) {
    let mejor = { x, z, y: this.pisa(x, z, y ?? this.altura(x, z) + .5).y }, nota = Infinity;
    for (let k = 0; k < 900; k++) {
      const a = k * 2.39996, d = Math.sqrt(k) * .9, p = { x: x + Math.sin(a) * d, z: z + Math.cos(a) * d }, h = this.altura(p.x, p.z), s = this.pisa(p.x, p.z, y ?? h + .3);
      if (y !== undefined && Math.abs(s.y - y) > 1.2 || !s.obra && this.agua(p.x, p.z) > h - .05 || Math.abs(this.altura(p.x + 1, p.z) - h) + Math.abs(this.altura(p.x, p.z + 1) - h) > .9 && !s.obra || this.enViejo(p.x, p.z)) continue;
      const q = { ...p }; if (this.aparta(q, s.y, .8)) continue; const n = d + (y === undefined && this.trazo(1, p.x, p.z) > -.6 && this.trazo(0, p.x, p.z) > -.6 && this.trazo(2, p.x, p.z) > -.6 ? 12 : 0); if (n < nota) { nota = n; mejor = { ...p, y: s.y }; }
    }
    return mejor;
  }
  enViejo(x: number, z: number, margen = 0) { const [cx, cz] = this.indice.centro, e = cz - z, s = x - cx, [e0, e1, s0, s1] = this.indice.viejo; return e > e0 - margen && e < e1 + margen && s > s0 - margen && s < s1 + margen; }
  zona(x: number, z: number) { let mejor: Zona | undefined, nota = 1.25; for (const q of this.indice.zonas) { const d = Math.hypot(x - q.x, z - q.z) / q.r; if (d < nota) { nota = d; mejor = q; } } return mejor; }
}
