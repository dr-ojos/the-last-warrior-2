import { AttachedBindMode, Box3, SkinnedMesh, Vector3, type Object3D } from 'three';
import type { EsqueletoDePose } from './pose.ts';

interface Zona { hueso: number; centro: Vector3; radio: Vector3 }
interface PatronDeEncuadre { zonas: Zona[]; error: number }

// Se mide una sola vez por traje, después de asignar los pesos de la tela.
// Cada vértice entra en las cajas de TODOS los huesos que pueden moverlo.
export function mideTraje(modelo: Object3D): PatronDeEncuadre | undefined {
  const cajas = new Map<number, Box3>(), p = new Vector3();
  let error = 0;
  modelo.traverse(o => {
    if (!(o instanceof SkinnedMesh)) return;
    const { position, skinIndex, skinWeight } = o.geometry.attributes;
    if (o.bindMode !== AttachedBindMode || o.morphTargetInfluences?.length || !position ||
        skinWeight?.itemSize !== 4 || skinIndex?.itemSize !== 4 ||
        skinIndex.count !== position.count || skinWeight.count !== position.count) {
      error = Infinity;
      return;
    }
    for (let i = 0; i < position.count; i++) {
      p.fromBufferAttribute(position, i).applyMatrix4(o.bindMatrix);
      let suma = 0;
      for (let j = 0; j < 4; j++) {
        const peso = skinWeight.getComponent(i, j);
        if (peso === 0) continue;
        if (!(peso > 0)) { error = Infinity; return; }
        suma += peso;
        const k = skinIndex.getComponent(i, j);
        if (!Number.isInteger(k) || k < 0) { error = Infinity; return; }
        let caja = cajas.get(k);
        if (!caja) cajas.set(k, caja = new Box3());
        caja.expandByPoint(p);
      }
      error = Math.max(error, Math.abs(1 - suma));
    }
  });
  if (!(error < .01) || !cajas.size) return;
  const zonas = Array.from(cajas, ([hueso, caja]) => ({
    hueso, centro: caja.getCenter(new Vector3()), radio: caja.getSize(new Vector3()).multiplyScalar(.5)
  }));
  return { zonas, error };
}

// Centro y semiejes transformados en lugar de deformar la malla en CPU.
// La mezcla de pesos positivos queda dentro de la unión convexa de las cajas.
export function cajaDePose(zonas: Zona[], matrices: Float32Array, caja: Box3) {
  caja.makeEmpty();
  const { min, max } = caja, m = matrices;
  for (const { hueso, centro: c, radio: r } of zonas) {
    const i = hueso * 16;
    const x = m[i]*c.x + m[i+4]*c.y + m[i+8]*c.z + m[i+12];
    const y = m[i+1]*c.x + m[i+5]*c.y + m[i+9]*c.z + m[i+13];
    const z = m[i+2]*c.x + m[i+6]*c.y + m[i+10]*c.z + m[i+14];
    const dx = Math.abs(m[i])*r.x + Math.abs(m[i+4])*r.y + Math.abs(m[i+8])*r.z;
    const dy = Math.abs(m[i+1])*r.x + Math.abs(m[i+5])*r.y + Math.abs(m[i+9])*r.z;
    const dz = Math.abs(m[i+2])*r.x + Math.abs(m[i+6])*r.y + Math.abs(m[i+10])*r.z;
    min.x = Math.min(min.x, x-dx); max.x = Math.max(max.x, x+dx);
    min.y = Math.min(min.y, y-dy); max.y = Math.max(max.y, y+dy);
    min.z = Math.min(min.z, z-dz); max.z = Math.max(max.z, z+dz);
  }
  return caja;
}

export function encuadraTraje(cuerpo: Object3D, piel: EsqueletoDePose, patron?: PatronDeEncuadre) {
  if (!patron || patron.zonas.some(z => z.hueso >= piel.bones.length)) return;
  const caja = new Box3(), borde = new Box3(), origen = new Vector3();
  let revision = -1;
  cuerpo.traverse(o => {
    if (!(o instanceof SkinnedMesh) || o.skeleton !== piel) return;
    o.frustumCulled = true;
    o.intersectsFrustum = frustum => {
      piel.update();
      if (revision !== piel.revision) {
        cajaDePose(patron.zonas, piel.boneMatrices!, caja);
        revision = piel.revision;
      }
      // Incluir el filo más grueso (.0034 × 2.5 × 3) y el redondeo de los pesos
      // respecto al origen de la pieza. Cada cámara y el sol prueban su propio volumen.
      const m = o.matrixWorld;
      origen.setFromMatrixPosition(m);
      // La norma de cada fila limita el desplazamiento sobre ese eje,
      // también si se combinan una rotación y una escala no uniforme.
      const e = m.elements;
      const escala = Math.sqrt(Math.max(
        e[0]**2 + e[4]**2 + e[8]**2, e[1]**2 + e[5]**2 + e[9]**2, e[2]**2 + e[6]**2 + e[10]**2
      ));
      const margen = .003 + .026 * escala + patron.error * Math.max(
        Math.abs(caja.min.x - origen.x), Math.abs(caja.max.x - origen.x),
        Math.abs(caja.min.y - origen.y), Math.abs(caja.max.y - origen.y),
        Math.abs(caja.min.z - origen.z), Math.abs(caja.max.z - origen.z)
      );
      return frustum.intersectsBox(borde.copy(caja).expandByScalar(margen));
    };
  });
}
