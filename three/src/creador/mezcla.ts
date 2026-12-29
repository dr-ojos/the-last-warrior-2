// Cuánto lleva cada forma del maniquí. La misma cuenta está en blender/scripts/maniqui_base.py: si cambia una, cambia la otra.
import type { Cuerpo } from './ficha.ts';
export const DETALLES = ['hombros', 'espalda', 'pecho', 'cintura', 'cadera', 'brazos', 'piernas', 'cuello', 'cabeza', 'cara', 'mandibula', 'menton', 'pomulos', 'nariz', 'perfil'] as const;
/** El guerrero: con estas medidas las armaduras encajan sin tocarlas. */
export const DEFECTO: Cuerpo = { sexo: 'hombre', musculo: .85, peso: .5, altura: .6, edad: .5 };
const tercios = (x: number) => [Math.max(0, 1 - 2 * x), 1 - Math.abs(2 * x - 1), Math.max(0, 2 * x - 1)];
export function mezcla(q: Cuerpo) {
  const w: Record<string, number> = {}, s = q.sexo, m = tercios(q.musculo), p = tercios(q.peso), h = tercios(q.altura), pon = (n: string, v: number) => { if (v) w[n] = v; };
  m.forEach((a, i) => p.forEach((b, j) => pon(`${s}_m${i}_p${j}`, a * b)));
  pon(s + '_bajo', h[0]); pon(s + '_alto', h[2]); pon(s + '_mayor', Math.max(0, 2 * q.edad - 1));
  for (const d of DETALLES) { const x = q[d] ?? 0; pon(d + '_menos', Math.max(0, -x)); pon(d + '_mas', Math.max(0, x)); }
  return w;
}
