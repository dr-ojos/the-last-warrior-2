export const DT = 1 / 120;

/** El navegador alterna, por ejemplo, 16,6 y 16,7 ms a 60 Hz.
 * Elegir el paso más próximo al tiempo acumulado evita alternar uno y tres
 * pasos por el redondeo del reloj. El residuo se conserva con su signo. */
export class RelojDeCombate {
  private resto = 0;

  reinicia() { this.resto = 0; }

  pasos(dt: number) {
    this.resto += dt;
    const n = Math.max(0, Math.round(this.resto / DT));
    this.resto -= n * DT;
    return n;
  }
}
