// El especial propio de cada estilo de combate. Las reglas (tiempos, trayectoria y daño) están en estilos.ts y reglas.ts; aquí, lo que se ve.
import { DATOS, type Estilo } from '../estilos';
import { Coloso } from './coloso';
import { Dragon } from './dragon-jade';
import { Huracan } from './huracan';
import type { Medio, Paleta, Tecnica } from './materia';
import { Montana } from './montana';
import { Ola } from './ola';
import { PalmaDelSol } from './palma';

const TECNICAS: Record<Estilo, new (m: Medio, color: Paleta) => Tecnica> = { espada: Ola, lanza: Dragon, hacha: Montana, dobles: Huracan, mandoble: Coloso, marcial: PalmaDelSol };
/** Solo se construye la del estilo que se juega: las figuras se esculpen en ese momento, durante la carga. */
export const creaTecnica = (e: Estilo, m: Medio) => new TECNICAS[e](m, DATOS[e].color);
export type { Medio, Tecnica, Toma } from './materia';
