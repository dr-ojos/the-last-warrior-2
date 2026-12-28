// En la calzada el norte permanece fijo incluso al seleccionar un objetivo.
// Una perspectiva estrecha conserva el paralaje entre el puente y el abismo.
export const RUMBO = Math.PI - .53;
export class CamaraSenda {
  private objetivo = 24;
  private radio = 24;
  private salida = 0;

  acerca(delta: number) {
    this.objetivo = Math.max(15, Math.min(34, this.objetivo * Math.exp(delta * .001)));
  }
  paso(dt: number, arena: boolean) {
    this.radio += (this.objetivo - this.radio) * (1 - Math.exp(-9 * dt));
    this.salida = arena ? Math.min(1, this.salida + dt / 1.25) : 0;
    const t = this.salida;
    return { peso: 1 - t * t * (3 - 2 * t), radio: this.radio };
  }
}
