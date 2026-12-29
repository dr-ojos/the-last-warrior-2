// Combate CC0 y efectos de agua del distrito (public/sonidos/CREDITOS.md).
const GRUPOS = { corte: ['swing-1', 'swing-2', 'swing-3', 'swing-4', 'swing-5'], corteFuerte: ['swing-heavy-1', 'swing-heavy-2', 'swing-heavy-3', 'swing-heavy-4'], golpe: ['hit-1', 'hit-2', 'hit-3', 'hit-4', 'hit-5', 'hit-6'], golpeFuerte: ['heavy-1', 'heavy-2', 'heavy-3', 'heavy-4', 'heavy-5'], choque: ['clash-1', 'clash-2', 'clash-3', 'clash-4', 'clash-5'], parada: ['clash-heavy-1', 'clash-heavy-2', 'clash-heavy-3'], aviso: ['glint-1', 'glint-2'], caida: ['slam-1', 'slam-2'] } as const;
export type Ruido = keyof typeof GRUPOS;
export class Sonido {
  callado = localStorage.getItem('tlw2.callado') === '1'; private ctx?: AudioContext; private sale?: GainNode; private listos = new Map<string, AudioBuffer>(); private ultimo = new Map<string, number>();
  private agua?: GainNode;
  private ultimaPisada = -1;
  private charcos: AudioBuffer[] = [];
  /** El navegador solo deja sonar tras una pulsación. */
  enciende(ciudad = false) {
    if (this.ctx) {
      this.pausaAgua(false);
      void this.ctx.resume();
      return;
    }
    const ctx=this.ctx=new AudioContext();
    const c=ctx.createDynamicsCompressor();
    this.sale=ctx.createGain();
    this.sale.gain.value=this.callado ? 0 : .7;
    this.sale.connect(c).connect(ctx.destination);
    const carga=async(n:string, listo:(b:AudioBuffer)=>void)=>{
      try {
        const ext=n.startsWith('slam')?'mp3':'wav';
        const r=await fetch(`${import.meta.env.BASE_URL}sonidos/${n}.${ext}`);
        listo(await ctx.decodeAudioData(await r.arrayBuffer()));
      } catch { console.warn('Falta el sonido',n); }
    };
    if(ciudad){
      const agua=this.agua=ctx.createGain();
      agua.connect(this.sale);
      for(let i=1;i<=4;i++)void carga('charco-'+i,b=>this.charcos.push(b));
      void carga('lluvia',b=>{
        const bucle=ctx.createBufferSource(), entrada=ctx.createGain();
        bucle.buffer=b;
        bucle.loop=true;
        entrada.gain.setValueAtTime(0,ctx.currentTime);
        entrada.gain.linearRampToValueAtTime(.91,ctx.currentTime+.65);
        bucle.connect(entrada).connect(agua);
        bucle.start();
      });
    }
    for(const n of Object.values(GRUPOS).flat())void carga(n,b=>this.listos.set(n,b));
  }
  pausaAgua(pausa:boolean){
    if(this.agua && this.ctx)this.agua.gain.setTargetAtTime(pausa?0:1,this.ctx.currentTime,.045);
  }
  salpica(fuerza:number,pie:number){
    const ctx=this.ctx, n=this.charcos.length;
    if(!ctx || !this.agua || this.callado || !n || !fuerza)return;
    const i=(this.ultimaPisada+1+Math.floor(Math.random()*Math.max(1,n-1)))%n;
    this.ultimaPisada=i;
    const s=ctx.createBufferSource(), v=ctx.createGain(), pan=ctx.createStereoPanner();
    s.buffer=this.charcos[i];
    s.playbackRate.value=1.04+.18*fuerza+Math.random()*.10;
    v.gain.value=.50*fuerza;
    pan.pan.value=pie ? .09 : -.09;
    s.connect(v).connect(pan).connect(this.agua);
    s.start();
  }
  alterna() { this.callado = !this.callado; localStorage.setItem('tlw2.callado', this.callado ? '1' : '0'); if (this.sale) this.sale.gain.value = this.callado ? 0 : .7; return this.callado; }
  /** `lado`: de -1 a 1 */
  suena(r: Ruido, vol = 1, lado = 0, tono = 1) {
    if (!this.ctx || !this.sale || this.callado) return; const ahora = this.ctx.currentTime; if (ahora - (this.ultimo.get(r) ?? -1) < .035) return; this.ultimo.set(r, ahora);
    const g = GRUPOS[r], b = this.listos.get(g[Math.floor(Math.random() * g.length)]); if (!b) return; const s = this.ctx.createBufferSource(), v = this.ctx.createGain(), p = this.ctx.createStereoPanner(); s.buffer = b; s.playbackRate.value = (.94 + Math.random() * .12) * tono; v.gain.value = vol; p.pan.value = Math.max(-.7, Math.min(.7, lado)); s.connect(v).connect(p).connect(this.sale); s.start();
  }
}
