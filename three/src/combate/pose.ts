import { Group, Skeleton } from 'three';

// Three.js cuenta el reflejo como otro fotograma y vuelve a pedir update().
// Ambas cámaras ven las mismas matrices, incluidas las de la tela.
export class EsqueletoDePose extends Skeleton {
  pendiente = true;
  revision = 0;

  override update() {
    if (!this.pendiente) return;
    super.update();
    this.revision++;
    this.pendiente = false;
  }
}

export class RaizDeFigura extends Group {
  readonly esqueletos: EsqueletoDePose[] = [];

  comparte(original: Skeleton) {
    const comun = this.esqueletos.find(s => s.bones.length === original.bones.length &&
      s.bones.every((h, i) => h === original.bones[i] && s.boneInverses[i].equals(original.boneInverses[i])));
    if (comun) return comun;
    const piel = original instanceof EsqueletoDePose ? original :
      new EsqueletoDePose(original.bones, original.boneInverses);
    this.esqueletos.push(piel);
    return piel;
  }

  override updateMatrixWorld(force?: boolean) {
    super.updateMatrixWorld(force);
    for (const s of this.esqueletos) s.pendiente = true;
  }

  override updateWorldMatrix(padres?: boolean, hijos?: boolean, force?: boolean) {
    const cambio = super.updateWorldMatrix(padres, hijos, force);
    if (hijos) for (const s of this.esqueletos) s.pendiente = true;
    return cambio;
  }
}
