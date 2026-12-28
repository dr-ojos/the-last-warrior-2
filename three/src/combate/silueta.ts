import { BufferAttribute, BufferGeometry, type SkinnedMesh } from 'three';

const dobleIndice = new WeakSet<BufferGeometry>();

// La tinta no lee UV. La sombra tampoco lee normales. Reutilizar un vértice
// solo si todos los datos que recibe esa pasada son iguales, sin cuantizar.
export function indicesDeSilueta(g: BufferGeometry) {
  const { position: p, normal, skinIndex, skinWeight } = g.attributes;
  const indice = g.index;
  if (!indice || !p || !normal || skinIndex?.itemSize !== 4 || skinWeight?.itemSize !== 4 || g.groups.length ||
      Object.keys(g.morphAttributes).length || g.drawRange.start || g.drawRange.count < indice.count) return g;

  const tinta = new Uint32Array(p.count), sombra = new Uint32Array(p.count);
  const anterior = new Int32Array(p.count), ultimo = new Map<number, number>();
  for (let i = 0; i < p.count; i++) {
    const x = p.getX(i), y = p.getY(i), z = p.getZ(i);
    const clave = x + 37 * y + 997 * z;
    anterior[i] = ultimo.get(clave) ?? -1;
    ultimo.set(clave, i);
    tinta[i] = sombra[i] = i;
    // La clave solo acorta la búsqueda. Una colisión nunca basta para unir dos puntos.
    candidatos: for (let j = anterior[i]; j >= 0; j = anterior[j]) {
      if (x !== p.getX(j) || y !== p.getY(j) || z !== p.getZ(j)) continue;
      for (let k = 0; k < 4; k++) {
        if (skinIndex.getComponent(i, k) !== skinIndex.getComponent(j, k) ||
            skinWeight.getComponent(i, k) !== skinWeight.getComponent(j, k)) continue candidatos;
      }
      sombra[i] = sombra[j];
      if (normal.getX(i) === normal.getX(j) && normal.getY(i) === normal.getY(j) && normal.getZ(i) === normal.getZ(j)) {
        tinta[i] = tinta[j];
        break;
      }
    }
  }
  // Mismo orden de caras y un único búfer, con un intervalo por pasada.
  // La geometría del material visible conserva sus índices y sus coordenadas UV.
  const n = indice.count, datos = p.count > 65535 ? new Uint32Array(n * 2) : new Uint16Array(n * 2);
  for (let i = 0; i < n; i++) {
    const j = indice.getX(i);
    datos[i] = tinta[j];
    datos[i + n] = sombra[j];
  }
  const copia = new BufferGeometry().setIndex(new BufferAttribute(datos, 1));
  for (const nombre of ['position', 'normal', 'skinIndex', 'skinWeight']) copia.setAttribute(nombre, g.attributes[nombre]);
  copia.setDrawRange(0, n);
  dobleIndice.add(copia);
  return copia;
}

export function alternaSilueta(piel: SkinnedMesh) {
  const g = piel.geometry, n = g.drawRange.count;
  if (!dobleIndice.has(g)) return;
  piel.onBeforeShadow = () => g.setDrawRange(n, n);
  piel.onAfterShadow = () => g.setDrawRange(0, n);
}
