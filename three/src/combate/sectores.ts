import * as THREE from 'three';

/** Recorta las mallas que rodean la arena sin dividirlas en más llamadas de dibujo.
 * Cada triángulo se asigna por su centro, pero la caja incluye sus tres vértices.
 * El índice se repite para poder cruzar el norte con un único intervalo. */
export function agrupaSectores(o: THREE.Mesh, margen = 0, eje: 'y' | 'z' = 'z') {
  const g = o.geometry, p = g.attributes.position, indice = g.index;
  if (!indice || g.groups.length) return;
  const n = 32;
  const sectores = Array.from({ length: n }, () => ({ caja: new THREE.Box3(), inicio: 0, fin: 0 }));
  const a = new THREE.Vector3(), b = new THREE.Vector3(), c = new THREE.Vector3();
  const pertenencia = new Uint8Array(indice.count / 3);
  for (let j = 0; j < indice.count; j += 3) {
    a.fromBufferAttribute(p, indice.getX(j));
    b.fromBufferAttribute(p, indice.getX(j + 1));
    c.fromBufferAttribute(p, indice.getX(j + 2));
    const angulo = Math.atan2(a[eje] + b[eje] + c[eje], a.x + b.x + c.x);
    const k = Math.floor((angulo / (2 * Math.PI) + 1) * n) % n;
    pertenencia[j / 3] = k;
    sectores[k].caja.expandByPoint(a).expandByPoint(b).expandByPoint(c);
    sectores[k].fin += 3;
  }
  let cursor = 0;
  for (const s of sectores) {
    s.inicio = cursor;
    cursor += s.fin;
    s.fin = s.inicio;
    s.caja.expandByScalar(margen);
  }
  const datos = p.count > 65535 ? new Uint32Array(2 * cursor) : new Uint16Array(2 * cursor);
  for (let j = 0; j < indice.count; j += 3) {
    const s = sectores[pertenencia[j / 3]];
    datos[s.fin++] = indice.getX(j);
    datos[s.fin++] = indice.getX(j + 1);
    datos[s.fin++] = indice.getX(j + 2);
  }
  datos.set(datos.subarray(0, cursor), cursor);
  g.setIndex(new THREE.BufferAttribute(datos, 1));
  g.setDrawRange(0, cursor);

  const frustum = new THREE.Frustum(), clip = new THREE.Matrix4();
  const dibuja = o.onBeforeRender;
  o.onBeforeRender = function (renderer, escena, camara, ...resto) {
    dibuja.call(this, renderer, escena, camara, ...resto);
    clip.multiplyMatrices(camara.projectionMatrix, camara.matrixWorldInverse).multiply(o.matrixWorld);
    frustum.setFromProjectionMatrix(clip);
    // Excluir el mayor hueco invisible. Si hay más huecos, se dibujan:
    // nunca queda fuera un sector que pueda verse en esta cámara.
    let primero = -1, fin = 0, hueco = 0, inicio = 0;
    for (const s of sectores) {
      if (s.inicio === s.fin || !frustum.intersectsBox(s.caja)) continue;
      if (primero < 0) primero = s.inicio;
      if (s.inicio - fin > hueco) { hueco = s.inicio - fin; inicio = s.inicio; }
      fin = s.fin;
    }
    if (primero < 0) g.setDrawRange(0, 0);
    else if (cursor - fin + primero >= hueco) g.setDrawRange(primero, fin - primero);
    else g.setDrawRange(inicio, cursor - hueco);
  };
  // El sol tiene su propio encuadre e incluye objetos fuera de las dos vistas.
  o.onBeforeShadow = () => g.setDrawRange(0, cursor);
}

/** Solo para la piedra fija de una cara. El mapa solar dibuja las caras
 * posteriores. Si una normal mira al sol en los dos extremos de su recorrido
 * lineal, también lo hace durante toda la transición entre oleadas. */
export function sombraDePiedra(piezas: THREE.Mesh[], inicio: THREE.Vector3, fin: THREE.Vector3) {
  const puntos: number[] = [], caras: number[] = [];
  // Los cortes de material y las aristas duras duplican posiciones en el GLB.
  // La sombra de la piedra solo lee XYZ, sin normales, UV ni desplazamiento.
  const posiciones = new Map<number, number>();
  const a = new THREE.Vector3(), b = new THREE.Vector3(), c = new THREE.Vector3();
  for (const o of piezas) {
    const g = o.geometry, p = g.attributes.position, indice = g.index;
    if (!indice || !o.castShadow || (o.material as THREE.Material).side !== THREE.FrontSide) continue;
    const usados = new Int32Array(p.count).fill(-1);
    const copia = (i: number) => {
      if (usados[i] === -1) {
        const x = p.getX(i), y = p.getY(i), z = p.getZ(i);
        const clave = x + 37 * y + 997 * z;
        let j = posiciones.get(clave);
        // Ante una colisión, conservar ambos vértices sin redondear.
        if (j === undefined || puntos[j] !== x || puntos[j + 1] !== y || puntos[j + 2] !== z) {
          j = puntos.length;
          posiciones.set(clave, j);
          puntos.push(x, y, z);
        }
        usados[i] = j / 3;
      }
      caras.push(usados[i]);
    };
    // Antes de ordenar los índices por sectores. Las piezas comparten el
    // espacio de la plaza. Conservar también caras casi paralelas al rayo.
    for (let j = 0; j < indice.count; j += 3) {
      const x = indice.getX(j), y = indice.getX(j + 1), z = indice.getX(j + 2);
      a.fromBufferAttribute(p, x);
      b.fromBufferAttribute(p, y).sub(a);
      c.fromBufferAttribute(p, z).sub(a);
      const normal = b.cross(c);
      const margen = .001 * normal.length();
      if (normal.dot(inicio) > margen && normal.dot(fin) > margen) continue;
      copia(x); copia(y); copia(z);
    }
    o.castShadow = false;
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(puntos, 3));
  g.setIndex(caras);
  const sombra = new THREE.Mesh(g, new THREE.MeshBasicMaterial());
  sombra.customDepthMaterial = new THREE.MeshDepthMaterial({ colorWrite: false });
  sombra.name = 'sombra_ruinas';
  sombra.layers.set(1);
  sombra.castShadow = true;
  return sombra;
}
