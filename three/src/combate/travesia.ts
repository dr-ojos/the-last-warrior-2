// Misma polilínea y cotas que usa Blender. Los ataques siguen midiendo la
// altura de salto desde la superficie local.
import perfil from './senda.json' with { type: 'json' };
import { Partida, RADIO, type Orden } from './reglas.ts';

export function tramo(z: number) {
  let i = 1;
  while (i < perfil.length - 1 && z > perfil[i][0]) i++;
  const a = perfil[i-1], b = perfil[i];
  const f = Math.max(0,Math.min(1,(z-a[0])/(b[0]-a[0])));
  const entre = (k:number) => a[k] + f*(b[k]-a[k]);
  return { x: entre(1), y: entre(2), ancho: entre(3) };
}
export type Etapa = 'puente' | 'duelo' | 'puerta' | 'arena';

export class Travesia extends Partida {
  etapa: Etapa = 'puente';
  apertura = 0;
  constructor(semilla = 1) {
    super(semilla);
    Object.assign(this.yo, {x: tramo(153).x, z:153, giro: Math.PI+.16});
  }
  protected limita(p: { x:number; z:number }, margen=0) {
    if (this.etapa === 'arena') return super.limita(p,margen);
    const minimo = this.apertura < .82 ? 82.5 : 13;
    p.z = Math.min(this.etapa==='duelo' ? 113-margen : 160, Math.max(minimo+margen,p.z));
    const t = tramo(p.z);
    const libre = t.ancho - (p.z<35 ? .63 : 1.03) - margen;
    p.x = Math.max(t.x-libre,Math.min(t.x+libre,p.x));
  }
  protected turno(dt: number) {
    if (this.etapa==='arena' || this.yo.estado==='muerto') {
      super.turno(dt);
      return;
    }
    if (this.etapa==='puente' && this.yo.z <= 112) {
      this.etapa='duelo';
      this.fase='lucha';
      this.rivales.push(this.nuevo('veterano',-24,91,0));
    } else if (this.etapa==='duelo' && !this.vivos().length && !this.remate) {
      this.etapa='puerta';
      this.fase='descanso';
      this.fijado=undefined;
    } else if (this.etapa==='puerta') {
      this.apertura=Math.min(1,this.apertura+dt/2.4);
      if (this.apertura===1) this.rivales.length=0;
      if (Math.hypot(this.yo.x,this.yo.z)<=RADIO-.06) {
        this.etapa='arena';
        this.aguante=this.aguanteMax;
        this.yo.vida=this.yo.vidaMax;
        // El centinela no cuenta para las bajas de las seis oleadas.
        this.bajas=0;
      }
    }
  }
  override paso(dt:number, orden:Orden) {
    // Al mantener D o A en el puente, seguir su tangente. Las diagonales
    // y el combate conservan control libre en los dos ejes de pantalla.
    if ((this.etapa==='puente' || this.etapa==='puerta') && Math.abs(orden.mx)<.001 && orden.mz) {
      const z=this.yo.z, sentido=Math.sign(orden.mz);
      const dx=tramo(z+sentido*2).x-tramo(z).x;
      const velocidad=Math.abs(orden.mz)/Math.hypot(dx,2);
      orden={...orden,mx:dx*velocidad,mz:sentido*2*velocidad};
    }
    super.paso(dt,orden);
    if (this.etapa!=='arena') {
      this.limita(this.yo);
      for (const r of this.rivales) this.limita(r);
    }
  }
}
