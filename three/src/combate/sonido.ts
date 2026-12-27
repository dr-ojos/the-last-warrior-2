// Sonidos CC0 traídos de SoloWarriors (public/sonidos/CREDITOS.md). Sin voces.
const GRUPOS = { corte: ['swing-1', 'swing-2', 'swing-3', 'swing-4', 'swing-5'], corteFuerte: ['swing-heavy-1', 'swing-heavy-2', 'swing-heavy-3', 'swing-heavy-4'], golpe: ['hit-1', 'hit-2', 'hit-3', 'hit-4', 'hit-5', 'hit-6'], golpeFuerte: ['heavy-1', 'heavy-2', 'heavy-3', 'heavy-4', 'heavy-5'], choque: ['clash-1', 'clash-2', 'clash-3', 'clash-4', 'clash-5'], parada: ['clash-heavy-1', 'clash-heavy-2', 'clash-heavy-3'], aviso: ['glint-1', 'glint-2'], caida: ['slam-1', 'slam-2'] } as const;
export type Ruido = keyof typeof GRUPOS;
export class Sonido {
  callado = localStorage.getItem('tlw2.callado') === '1'; private ctx?: AudioContext; private sale?: GainNode; private listos = new Map<string, AudioBuffer>(); private ultimo = new Map<string, number>();
  /** el navegador solo deja sonar tras una pulsación */
  enciende() {
    if (this.ctx) return void this.ctx.resume(); this.ctx = new AudioContext(); const c = this.ctx.createDynamicsCompressor(); this.sale = this.ctx.createGain(); this.sale.gain.value = this.callado ? 0 : .7; this.sale.connect(c).connect(this.ctx.destination);
    for (const n of Object.values(GRUPOS).flat()) void fetch(`${import.meta.env.BASE_URL}sonidos/${n}.${n.startsWith('slam') ? 'mp3' : 'wav'}`).then(r => r.arrayBuffer()).then(b => this.ctx!.decodeAudioData(b)).then(b => this.listos.set(n, b)).catch(() => console.warn('Falta el sonido', n));
  }
  alterna() { this.callado = !this.callado; localStorage.setItem('tlw2.callado', this.callado ? '1' : '0'); if (this.sale) this.sale.gain.value = this.callado ? 0 : .7; return this.callado; }
  /** `lado`: de -1 a 1 */
  suena(r: Ruido, vol = 1, lado = 0, tono = 1) {
    if (!this.ctx || !this.sale || this.callado) return; const ahora = this.ctx.currentTime; if (ahora - (this.ultimo.get(r) ?? -1) < .035) return; this.ultimo.set(r, ahora);
    const g = GRUPOS[r], b = this.listos.get(g[Math.floor(Math.random() * g.length)]); if (!b) return; const s = this.ctx.createBufferSource(), v = this.ctx.createGain(), p = this.ctx.createStereoPanner(); s.buffer = b; s.playbackRate.value = (.94 + Math.random() * .12) * tono; v.gain.value = vol; p.pan.value = Math.max(-.7, Math.min(.7, lado)); s.connect(v).connect(p).connect(this.sale); s.start();
  }
}
