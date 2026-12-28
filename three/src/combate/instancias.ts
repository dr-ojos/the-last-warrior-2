import type { BufferAttribute } from 'three';

/** Solo las instancias escritas desde el último dibujo. Si el lote cruza
 * el final del búfer circular se envían dos tramos en el mismo fotograma. */
export function actualizaInstancias(atributo: BufferAttribute, cantidad: number, inicio = 0) {
  if (!cantidad) return;
  const { itemSize, count } = atributo;
  if (cantidad >= count) {
    atributo.clearUpdateRanges();
  } else {
    const primero = Math.min(cantidad, count - inicio);
    atributo.addUpdateRange(inicio * itemSize, primero * itemSize);
    if (primero < cantidad) atributo.addUpdateRange(0, (cantidad - primero) * itemSize);
  }
  atributo.needsUpdate = true;
}
