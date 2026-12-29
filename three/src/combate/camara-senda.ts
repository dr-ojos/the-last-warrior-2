// La cámara mira al oeste. El recorrido hacia -Z queda a la derecha de pantalla.
// La perspectiva estrecha conserva el paralaje entre el puente y el abismo.
export const RUMBO = Math.PI * 1.5;
export class CamaraSenda {
  private objetivo: number;
  private radio: number;
  private readonly tope: number;
  constructor(inicial=24, tope=34) { this.objetivo=this.radio=inicial; this.tope=tope; }
  private salida = 0;
  private destino = 0;
  private anterior = 1;

  acerca(delta: number) {
    this.objetivo = Math.max(15, Math.min(this.tope, this.objetivo * Math.exp(delta * .001)));
  }
  paso(dt: number, arena: boolean, x=0, z=0) {
    this.radio += (this.objetivo - this.radio) * (1 - Math.exp(-9 * dt));
    if (arena && !this.salida) this.destino = Math.PI - Math.atan2(-x,z) - RUMBO;
    this.salida = arena ? Math.min(1, this.salida + dt / 1.8) : 0;
    const t = this.salida;
    const peso = 1 - t * t * (3 - 2 * t);
    // Girar hacia el centro en la llegada sin anular los ajustes del jugador.
    const giro = (this.anterior - peso) * this.destino;
    this.anterior = peso;
    return { peso, radio: this.radio, giro };
  }
}
