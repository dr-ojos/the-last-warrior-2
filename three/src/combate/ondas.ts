import type { Vector4 } from 'three';

/** Compacta sin reordenar las sumas de las ondas. Redondear los dos
 * tiempos antes de restar replica la edad que calculaba WebGL. */
export function preparaOndas(ondas: Vector4[], tiempo: number, frentes: Vector4[]) {
  const ahora = Math.fround(tiempo);
  let n = 0;
  for (const o of ondas) {
    const edad = Math.fround(ahora - Math.fround(o.z));
    if (o.w && edad < 1) frentes[n++].set(o.x, o.y, edad, o.w);
  }
  return n;
}
