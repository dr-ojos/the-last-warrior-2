// El plano de la arena y de la calzada, donde no hay calles que dibujar. Gira con la cámara: arriba es hacia donde se mira.
import { FICHAS, RADIO, type Partida } from './reglas';
import { tramo, Travesia } from './travesia';

export function radar(lienzo: HTMLCanvasElement) {
  const c = lienzo.getContext('2d')!, W = lienzo.width, H = lienzo.height; let turno = 0;
  return (p: Partida, giro: number) => {
    if (turno++ % 2) return; const enPuente = p instanceof Travesia && p.etapa !== 'arena', { x: ox, z: oz } = enPuente ? p.yo : { x: 0, z: 0 }, k = H / 2 / (enPuente ? 19 : RADIO + 1.6), s = Math.sin(giro), q = Math.cos(giro);
    const u = (x: number, z: number) => W / 2 + (s * (z - oz) - q * (x - ox)) * k, v = (x: number, z: number) => H / 2 - (s * (x - ox) + q * (z - oz)) * k;
    c.fillStyle = '#0b0d22'; c.fillRect(0, 0, W, H); c.lineJoin = c.lineCap = 'round';
    if (enPuente) { c.beginPath(); for (const l of [-1, 1]) for (let i = 0; i <= 30; i++) { const z = Math.max(13, oz + (l < 0 ? i : 30 - i) * 2 - 30), t = tramo(z); c.lineTo(u(t.x + l * t.ancho, z), v(t.x + l * t.ancho, z)); } c.closePath(); c.fillStyle = '#5b5674'; c.fill(); }
    c.beginPath(); c.arc(u(0, 0), v(0, 0), RADIO * k, 0, 7); c.fillStyle = '#3a3659'; c.fill(); c.strokeStyle = '#a99fe0'; c.lineWidth = 4; c.stroke();
    for (const r of p.rivales) {
      if (r.estado === 'muerto') continue; const jefe = !!FICHAS[r.tipo].jefe, i = Math.max(16, Math.min(W - 16, u(r.x, r.z))), j = Math.max(16, Math.min(H - 16, v(r.x, r.z))), d = jefe ? 15 : 10;
      c.beginPath(); c.moveTo(i, j - d); c.lineTo(i + d, j); c.lineTo(i, j + d); c.lineTo(i - d, j); c.closePath(); c.lineWidth = 6; c.strokeStyle = '#1c0610'; c.stroke(); c.fillStyle = p.fijado === r.id ? '#ffd52e' : '#ff4a50'; c.fill();
    }
    const { x, z, giro: g } = p.yo, dx = Math.sin(g), dz = Math.cos(g); c.save(); c.translate(u(x, z), v(x, z)); c.rotate(Math.atan2(s * dz - q * dx, s * dx + q * dz));
    c.beginPath(); c.moveTo(0, -17); c.lineTo(12, 13); c.lineTo(0, 7); c.lineTo(-12, 13); c.closePath(); c.lineWidth = 6; c.strokeStyle = '#05202c'; c.stroke(); c.fillStyle = '#66fff6'; c.fill(); c.restore();
  };
}
