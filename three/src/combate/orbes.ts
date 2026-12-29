// Los dos orbes de abajo a la izquierda, como en SoloWarriors: el del especial, con los colores de quien juega, delante del círculo dorado del aguante.
// Tonos planos y borde de tinta. Se dibujan como mucho 30 veces por segundo y, con movimiento reducido, solo si cambia algo.
const TINTA = '#08091a', TAU = Math.PI * 2, CUADRO = 1 / 30;
export interface Liquido { hondo: string; medio: string; claro: string; borde: [string, string] }
/** `lado` en píxeles CSS y `r` radio del cristal. `llama`, cuánto arde alrededor; `cuartos`, si lleva marcas. */
export function orbe(lienzo: HTMLCanvasElement, lado: number, r: number, cuartos = false) {
  const x = lienzo.getContext('2d')!, quieto = matchMedia('(prefers-reduced-motion: reduce)'), C = lado / 2, G = r - 3;
  let t = 0, espera = 0, nivel = 0, bate = 0, arde = 0, puesto = '';
  const fuego = (alto: number, prisa: number, color: string) => {
    x.beginPath();
    for (let i = 0; i <= 110; i++) { const a = i / 110 * TAU, sube = .22 + .78 * Math.max(0, -Math.sin(a)) ** .8, lengua = Math.abs(Math.sin(a * 4.5 + 1.1 * Math.sin(t * prisa + a * 2))) ** 1.7, d = r + 2 + alto * sube * (.25 + .75 * lengua) * (.86 + .14 * Math.sin(t * 9 + a * 5)); x.lineTo(C + Math.cos(a) * d, C + Math.sin(a) * d); }
    x.fillStyle = color; x.fill();
  };
  const capa = (y: number, ola: number, fase: number, color: string | CanvasGradient) => { x.beginPath(); x.moveTo(C - r, C + r); for (let i = -r; i <= r; i += 4) x.lineTo(C + i, y + ola * (Math.sin(i * .08 + fase) + .42 * Math.sin(i * .16 - fase * 1.35))); x.lineTo(C + r, C + r); x.closePath(); x.fillStyle = color; x.fill(); };
  function dibuja(q: Liquido) {
    const dpr = Math.min(2, devicePixelRatio || 1), px = Math.round(lado * dpr); if (lienzo.width !== px) lienzo.width = lienzo.height = px;
    x.setTransform(dpr, 0, 0, dpr, 0, 0); x.clearRect(0, 0, lado, lado);
    if (arde > .4) { fuego(arde * 1.5, 2.6, q.hondo); fuego(arde, 3.4, q.medio); fuego(arde * .45, 4.1, q.claro); }
    x.save(); x.beginPath(); x.arc(C, C, G, 0, TAU); x.clip(); x.fillStyle = '#0d0e26f0'; x.fillRect(0, 0, lado, lado);
    if (nivel > .004) {
      const y = C + G - 2 * G * nivel, ola = (1.5 + 5 * bate) * Math.min(1, 5 * nivel, .15 + 5 * (1 - nivel)), cuerpo = x.createLinearGradient(0, y - 4, 0, C + G);
      cuerpo.addColorStop(0, q.claro); cuerpo.addColorStop(.06, q.claro); cuerpo.addColorStop(.1, q.medio); cuerpo.addColorStop(1, q.hondo); capa(y - 2.5, ola, t * 2 + 2, q.hondo); capa(y, ola, t * 2.6, cuerpo);
      x.beginPath(); x.rect(0, y + 3, lado, lado); x.clip(); x.strokeStyle = q.claro; x.lineCap = 'round';
      if (cuartos) for (let i = 0; i < 10; i++) { const a = i * 2.4 - t * .35 * (1 - .04 * i); x.globalAlpha = .38 + .24 * Math.sin(t * 1.5 + i * 2); x.lineWidth = i % 2 ? 1.8 : 4; x.beginPath(); x.arc(C, C, 20 + 5.6 * i, a, a + .75 + .2 * (i % 3)); x.stroke(); }
      else for (let i = 0; i < 4; i++) { x.globalAlpha = .34 + .16 * Math.sin(t * 1.7 + i * 2); x.lineWidth = i % 2 ? 2 : 4.5; x.beginPath(); for (let k = -G; k <= G; k += 5) x.lineTo(C + (.2 + .25 * (G - k) / G) * G * Math.sin(k * .052 + t * 1.25 + i * TAU / 4), C + k); x.stroke(); }
    }
    x.restore(); x.lineCap = 'round'; x.strokeStyle = '#ffffffb8'; x.lineWidth = 4; x.beginPath(); x.arc(C, C, G - 8, 3.55, 4.25); x.stroke();
    const b = x.createLinearGradient(C - r, C - r, C + r, C + r); b.addColorStop(0, q.borde[0]); b.addColorStop(1, q.borde[1]);
    for (const [color, ancho] of [[TINTA, 7], [b, 3]] as const) { x.strokeStyle = color; x.lineWidth = ancho; x.beginPath(); x.arc(C, C, r, 0, TAU); x.stroke(); }
    x.strokeStyle = TINTA; x.lineWidth = 2.5;
    if (cuartos) for (const c of [.25, .5, .75]) { const y = C + G - 2 * G * c, e = Math.sqrt(G * G - (y - C) ** 2); for (const s of [-1, 1]) { x.beginPath(); x.moveTo(C + s * e, y); x.lineTo(C + s * (e - 11), y); x.stroke(); } }
    else for (const s of [-1, 1]) { const u = C + s * r * .707, v = C - s * r * .707; x.beginPath(); x.moveTo(u - 3, v + 7); x.lineTo(u + 3, v - 7); x.stroke(); }
  }
  return (dt: number, q: Liquido, lleno: number, llama = 0) => {
    if ((espera += dt) < CUADRO) return; const paso = Math.min(.1, espera), calma = quieto.matches, falta = lleno - nivel; espera = 0;
    nivel = calma || Math.abs(falta) < .002 ? lleno : nivel + falta * Math.min(1, paso * 7); bate = calma ? 0 : Math.min(1, Math.max(bate - paso * .9, Math.abs(falta) * 3)); arde = calma ? llama : arde + (llama - arde) * Math.min(1, paso * 6); if (!calma) t += paso;
    const ahora = calma ? `${q.medio} ${nivel.toFixed(2)} ${llama} ${devicePixelRatio}` : ''; if (calma && ahora === puesto) return; puesto = ahora; dibuja(q);
  };
}
