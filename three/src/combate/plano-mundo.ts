// Plano del mundo abierto. El pequeño sigue al guerrero; con G se ve la isla entera con sus zonas y combates.
import type { Mundo } from './mundo';
import type { Terreno } from './mundo-datos';
import ciudad from './calles.json' with { type: 'json' };
import arrabal from './arrabal.json' with { type: 'json' };
import barrio from './barrio.json' with { type: 'json' };

type Via = { p: number[][]; r: number; nombre?: string };
/** las calles del distrito y del arrabal de la historia, que guardan primero z y luego x */
const viejas = (): Via[] => {
  const nodos = arrabal.nodos as unknown as Record<string, number[]>, gira = (q: number[][]) => q.map(([z, x]) => [x, z]);
  return [
    ...ciudad.calles.map(c => ({ p: gira(c.puntos), r: c.radio, nombre: c.nombre })),
    ...arrabal.sendas.map(c => ({ p: gira([nodos[c.a], ...(c.via ?? []), nodos[c.b]].filter(Boolean)), r: c.radio, nombre: c.nombre })),
    { p: gira(barrio.suburbio.camino), r: 4.4 },
  ];
};

export function planoMundo(hud: HTMLElement, t: Terreno) {
  let todo = false; addEventListener('keydown', e => { if (e.code === 'KeyG') todo = true; }); addEventListener('keyup', e => { if (e.code === 'KeyG') todo = false; }); addEventListener('blur', () => { todo = false; });
  const chico = document.createElement('canvas'), grande = document.createElement('canvas'); chico.width = 560; chico.height = 380; grande.width = grande.height = 1280;
  chico.className = 'plano'; grande.style.cssText = 'position:absolute;left:50%;top:50%;transform:translate(-50%,-50%);height:min(88vh,88vw);filter:drop-shadow(0 6px 30px #000);border-radius:4px;display:none';
  chico.setAttribute('aria-label', 'Plano de los alrededores. Mantén G para ver el mundo entero.'); grande.setAttribute('aria-label', 'Mapa del mundo con sus zonas y campos de batalla.'); hud.prepend(chico); hud.parentElement!.append(grande);
  const img = new Image(); img.src = `${import.meta.env.BASE_URL}mundo/mapa.webp`; const a = chico.getContext('2d')!, b = grande.getContext('2d')!, { lado, centro, zonas, batallas } = t.indice, antiguas = viejas(), caminos: Via[] = [...t.indice.caminos, ...antiguas];
  // derecha es −z y abajo es +x, igual que en la vista alta
  const trazas = caminos.map(c => { const p = new Path2D(); for (const [x, z] of c.p) p.lineTo(centro[1] - z, x - centro[0]); return { p, r: c.r, x0: Math.min(...c.p.map(q => q[0])), x1: Math.max(...c.p.map(q => q[0])), z0: Math.min(...c.p.map(q => q[1])), z1: Math.max(...c.p.map(q => q[1])) }; });
  let calle = '', cuenta = 0;
  const flecha = (c: CanvasRenderingContext2D, x: number, y: number, giro: number, k: number) => { c.save(); c.translate(x, y); c.rotate(-giro + Math.PI / 2 + Math.PI / 2); c.scale(k, k); c.fillStyle = '#63f3e3'; c.strokeStyle = '#04141b'; c.lineWidth = 2.5; c.beginPath(); c.moveTo(0, 11); c.lineTo(7.5, -8); c.lineTo(0, -4); c.lineTo(-7.5, -8); c.closePath(); c.stroke(); c.fill(); c.restore(); };
  const marca = (c: CanvasRenderingContext2D, x: number, y: number, r: number, hecho: boolean) => { c.save(); c.translate(x, y); c.rotate(Math.PI / 4); c.fillStyle = hecho ? '#7d8a92' : '#ff5a3c'; c.strokeStyle = '#1a0806'; c.lineWidth = r * .35; c.strokeRect(-r, -r, 2 * r, 2 * r); c.fillRect(-r, -r, 2 * r, 2 * r); c.restore(); };
  // cada rótulo busca el hueco más próximo a su zona para no pisar los ya escritos
  const rotulos: [number, number, number][] = [];
  const letrero = (c: CanvasRenderingContext2D, n: string, x: number, y: number) => { const m = c.measureText(n).width / 2 + 5; for (const d of [0, -24, 24, -48, 48, -72, 72]) if (!rotulos.some(([a, b, l]) => Math.abs(a - x) < l + m && Math.abs(b - y - d) < 22)) { y += d; break; } rotulos.push([x, y, m]); return y; };
  return (p: Mundo) => {
    const { x, z, giro } = p.yo, e = centro[1] - z, s = x - centro[0];
    if (cuenta++ % 3 === 0) {
      const k = 1.45, w = chico.width, h = chico.height, m = img.width / lado; a.fillStyle = '#080a19'; a.fillRect(0, 0, w, h); a.save(); a.translate(w / 2, h / 2); a.scale(k, k); a.translate(-e, -s); a.globalAlpha = .92; if (img.width) { const mw = w / k, mh = h / k, sx = (e - mw / 2 + lado / 2) * m, sy = (s - mh / 2 + lado / 2) * m; a.drawImage(img, sx, sy, mw * m, mh * m, e - mw / 2, s - mh / 2, mw, mh); } a.globalAlpha = 1; a.lineCap = a.lineJoin = 'round';
      for (const paso of [0, 1]) for (const q of trazas) { if (q.x0 > x + 160 || q.x1 < x - 160 || q.z0 > z + 220 || q.z1 < z - 220) continue; a.lineWidth = q.r * 2 + (paso ? 0 : 4); a.strokeStyle = paso ? '#c9c2b4' : '#0b0d1b'; a.stroke(q.p); } a.restore();
      for (const q of batallas) { const u = w / 2 + (centro[1] - q.z - e) * k, v = h / 2 + (q.x - centro[0] - s) * k; if (u > -20 && u < w + 20 && v > -20 && v < h + 20) marca(a, u, v, 7, p.vencidos.has(q.nombre)); } flecha(a, w / 2, h / 2, giro, 1.5);
      let d = 14, nombre = ''; for (const c of caminos) { if (!c.nombre) continue; for (let i = 1; i < c.p.length; i++) { const [ax, az] = c.p[i - 1], [bx, bz] = c.p[i], dx = bx - ax, dz = bz - az, f = Math.max(0, Math.min(1, ((x - ax) * dx + (z - az) * dz) / (dx * dx + dz * dz || 1))), q = Math.hypot(x - ax - dx * f, z - az - dz * f); if (q < d) { d = q; nombre = c.nombre; } } } calle = nombre;
    }
    grande.style.display = todo ? '' : 'none'; chico.style.visibility = todo ? 'hidden' : '';
    if (todo) {
      const k = grande.width / lado, w = grande.width; b.drawImage(img, 0, 0, w, w); const u = (q: number) => (centro[1] - q + lado / 2) * k, v = (q: number) => (q - centro[0] + lado / 2) * k; b.textAlign = 'center'; b.lineJoin = 'round';
      b.save(); b.translate(w / 2, w / 2); b.scale(k, k); b.lineCap = b.lineJoin = 'round'; b.strokeStyle = '#c9a76a'; for (const q of trazas.slice(-antiguas.length)) { b.lineWidth = Math.max(4, q.r * 1.1); b.stroke(q.p); } b.restore(); rotulos.length = 0;
      for (const q of batallas) marca(b, u(q.z), v(q.x), 5.5, p.vencidos.has(q.nombre)); b.font = '500 19px Georgia,serif'; for (const q of zonas) { b.lineWidth = 5; b.strokeStyle = '#070917d0'; const n = q.nombre, y = letrero(b, n, u(q.z), v(q.x) - 16); b.strokeText(n, u(q.z), y); b.fillStyle = '#f3e6cf'; b.fillText(n, u(q.z), y); } flecha(b, u(z), v(x), giro, 1.7);
      b.textAlign = 'left'; b.font = '17px Georgia,serif'; b.fillStyle = '#e8dcc6'; b.fillText(`Campos de batalla conquistados: ${batallas.filter(q => p.vencidos.has(q.nombre)).length} de ${batallas.length}`, 26, w - 28);
    }
    const zona = t.zona(x, z)?.nombre ?? 'Campo abierto', d = p.destino(); return p.batalla ? `${p.batalla.nombre}  ·  quedan ${p.vivos().length}` : `${calle && calle !== zona ? calle + '  ·  ' : ''}${zona}${d ? `  ·  ${d.batalla.nombre} a ${d.metros} m` : ''}`;
  };
}
