// Las dos carreras, trote y esprint, hechas desde el paso. Las animaciones originales corren encorvadas (el tronco iba a 35 y 48 grados), con zancadas de
// estocada y a cámara lenta. De ellas solo quedan los brazos, con más recorrido, y el instante en que pisa cada pie; lo demás se calcula aquí al cargar:
// el pie pisa casi debajo del cuerpo, empuja hasta quedar atrás, el talón sube al glúteo, la rodilla pasa alta y el pie ya vuelve hacia atrás cuando toca.
// Medidas en metros sobre el cuerpo del guerrero; a los demás se les ajustan por el largo de la pierna. Ángulos en grados.
import * as THREE from 'three';

const Q = THREE.Quaternion, V = THREE.Vector3, G = Math.PI / 180, PATAS = ['l', 'r'] as const, X = new V(1, 0, 0), Y = new V(0, 1, 0), Z = new V(0, 0, 1);
/** `[cuándo, delante de la cadera, altura, punta hacia abajo]`: el antepié en el aire, de 0 (despega) a 1 (vuelve a pisar) */
type Vuelo = [number, number, number, number][];
interface Marcha { /** segundos que dura un ciclo de dos pasos */ dura: number; /** parte del ciclo que cada pie pasa en el suelo */ posa: number; /** dónde pisa y dónde despega, respecto a la cadera */ pisa: number; suelta: number; /** altura media de la cadera, y lo que sube y baja */ alto: number; bota: number;
  /** cuánto se echan adelante la cadera, el pecho y la cabeza */ cadera: number; pecho: number; cabeza: number; /** giro de la cadera con la pierna que avanza, y del pecho al revés */ guina: number; contra: number; /** lo que cae la cadera del lado que vuela */ cae: number; /** recorrido de los brazos frente al original, y cuánto conservan su caída al erguir el tronco */ brazos: number; cuelgan: number; vuelo: Vuelo }
export const CARRERA: Record<string, Marcha> = {
  Jog_Fwd_Loop: { dura: 36 / 60, posa: .29, pisa: .37, suelta: -.45, alto: .948, bota: .050, cadera: 7, pecho: 13, cabeza: 4, guina: 7, contra: 13, cae: 3, brazos: 1.15, cuelgan: .75, vuelo: [[.10, -.50, .13, 80], [.26, -.42, .33, 92], [.46, -.06, .34, 58], [.66, .27, .23, 20], [.85, .45, .09, 0]] },
  Sprint_Loop: { dura: 29 / 60, posa: .23, pisa: .39, suelta: -.46, alto: .945, bota: .050, cadera: 12, pecho: 23, cabeza: 6, guina: 9, contra: 17, cae: 3.5, brazos: 1.6, cuelgan: .75, vuelo: [[.10, -.53, .18, 90], [.26, -.44, .44, 104], [.46, -.02, .45, 66], [.66, .36, .34, 24], [.85, .53, .13, 2]] }
};
const tope = (x: number, a: number, b: number) => Math.max(a, Math.min(b, x)), suave = (x: number, a: number, b: number) => { const t = tope((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); }, vuelta = (x: number) => ((x % 1) + 1) % 1;

/** Dónde está el antepié en cada momento del ciclo, con `u` = 0 al pisar. En el suelo retrocede a velocidad fija, que es la del cuerpo. */
function pisada(m: Marcha) {
  const v = (m.suelta - m.pisa) / m.posa, K = [[m.posa, m.suelta, 0, 68], ...m.vuelo.map(([s, ...r]) => [m.posa + s * (1 - m.posa), ...r]), [1, m.pisa, 0, 4]];
  const pend = K.map((k, i) => [1, 2, 3].map(e => i === 0 ? (e === 1 ? v : e === 2 ? 0 : 150 / m.posa * .5) : i === K.length - 1 ? (e === 1 ? v : 0) : (K[i + 1][e] - K[i - 1][e]) / (K[i + 1][0] - K[i - 1][0])));
  const talon = (x: number) => 4 * (1 - suave(x, 0, .3)) + 68 * (x < .35 ? 0 : ((x - .35) / .65) ** 1.7);
  return (u: number) => {
    if (u <= m.posa) { const x = u / m.posa; return { z: m.pisa + v * u, y: 0, punta: talon(x), dedos: 4 * (1 - suave(x, 0, .3)) }; }
    let i = 0; while (i < K.length - 2 && u > K[i + 1][0]) i++; const a = K[i], b = K[i + 1], h = b[0] - a[0], t = (u - a[0]) / h, t2 = t * t, t3 = t2 * t;
    const [z, y, punta] = [1, 2, 3].map(e => (2 * t3 - 3 * t2 + 1) * a[e] + (t3 - 2 * t2 + t) * h * pend[i][e - 1] + (3 * t2 - 2 * t3) * b[e] + (t3 - t2) * h * pend[i + 1][e - 1]);
    return { z, y: Math.max(0, y), punta, dedos: punta * suave(u, m.posa, m.posa + .10) };
  };
}
interface Hueso { i: Record<string, number>; reposo: THREE.Quaternion[]; reposoP: THREE.Vector3[]; padre: number[] }
/** Escribe una carrera sobre el esqueleto. `alturas` y `sitio` son los pies del original: de ahí sale cuándo pisa cada uno. */
export function corre(M: Hueso, como: Marcha, huesos: THREE.Bone[], q0: Float32Array, n0: number, alturas: number[][], sitio: THREE.Vector3[][]) {
  const { i, reposo, reposoP } = M, N = huesos.length, m0 = n0 - 1, n = Math.round(como.dura * 60) + 1, m = n - 1, w = new Q(), P = new Q(), raiz = huesos[i.pelvis].parent!;
  const pierna = reposoP[i.thigh_l].distanceTo(reposoP[i.calf_l]) + reposoP[i.calf_l].distanceTo(reposoP[i.foot_l]), talla = Math.abs(pierna / .924 - 1) < .02 ? 1 : pierna / .924, sobre = reposoP[i.pelvis].y - reposoP[i.thigh_l].y - .006 * talla;
  // cuándo pisa el pie izquierdo del original: los brazos siguen a esas piernas
  const medios = PATAS.map((_, k) => { const bajo = Math.min(...alturas[k]), toca = (f: number) => alturas[k][f % m0] < bajo + .055 && sitio[k][(f + 1) % m0].z < sitio[k][(f + m0 - 1) % m0].z; let de = 0, largo = 0; for (let f = 0; f < m0; f++) { let j = 0; while (j < m0 && toca(f + j)) j++; if (j > largo) { largo = j; de = f; } } return (de + (largo - 1) / 2) / m0; }), medio = medios[0] + (vuelta(medios[1] - medios[0]) - .5) / 2;
  const lee = (h: number, x: number, sale: THREE.Quaternion) => { const f = vuelta(x) * m0, a = Math.floor(f) % m0; return sale.fromArray(q0, (a * N + h) * 4).slerp(w.fromArray(q0, ((a + 1) * N + h) * 4), f - Math.floor(f)); };
  // los brazos: su postura media y lo que se apartan de ella
  const BRAZO = PATAS.flatMap(l => ['clavicle_' + l, 'upperarm_' + l, 'lowerarm_' + l]).map(h => i[h]), media = new Map(BRAZO.map(h => { const s = new THREE.Vector4(), a = lee(h, 0, new Q()), b = new Q(); for (let f = 0; f < m0; f++) { lee(h, f / m0, b); const g = a.dot(b) < 0 ? -1 : 1; s.add(new THREE.Vector4(b.x * g, b.y * g, b.z * g, b.w * g)); } s.normalize(); return [h, new Q(s.x, s.y, s.z, s.w)]; }));
  const amplia = (h: number, x: number, k: number) => { const c = media.get(h)!, d = c.clone().invert().multiply(lee(h, x, new Q())); if (d.w < 0) d.set(-d.x, -d.y, -d.z, -d.w); const s = Math.hypot(d.x, d.y, d.z), a = 2 * Math.atan2(s, d.w); return s < 1e-6 ? c.clone() : c.clone().multiply(new Q().setFromAxisAngle(new V(d.x / s, d.y / s, d.z / s), a * k)); };
  const doblado = (() => { let s = 0; for (let f = 0; f < m0; f++) { for (let h = 0; h < N; h++) huesos[h].quaternion.fromArray(q0, (f * N + h) * 4); raiz.updateWorldMatrix(true, true); const u = new V(0, 1, 0).applyQuaternion(reposo[i.spine_03].clone().invert()).applyQuaternion(huesos[i.spine_03].getWorldQuaternion(new Q())); s += Math.atan2(u.z, u.y) / G / m0; } return s; })();
  const q = new Float32Array(n * N * 4), cad = new Float32Array(n * 3), nAlt = [[], []] as number[][], nSit = [[], []] as THREE.Vector3[][], pie = pisada(como);
  const mundo = (h: number, giro: THREE.Quaternion) => { huesos[h].quaternion.copy(huesos[h].parent!.getWorldQuaternion(w).invert().multiply(P.copy(giro).multiply(reposo[h]))); huesos[h].updateMatrixWorld(true); }, euler = (cabeceo: number, guina: number, ladeo: number) => new Q().setFromAxisAngle(Y, guina * G).multiply(new Q().setFromAxisAngle(X, cabeceo * G)).multiply(new Q().setFromAxisAngle(Z, ladeo * G));
  const gira = (h: number, d: THREE.Quaternion) => { huesos[h].getWorldQuaternion(P).premultiply(d); huesos[h].quaternion.copy(huesos[h].parent!.getWorldQuaternion(w).invert().multiply(P)); huesos[h].updateMatrixWorld(true); };
  const A = new V(), B = new V(), C = new V(), T = new V(), u = new V(), rod = new V(), dir = new V();
  for (let f = 0; f < n; f++) {
    const x = (f % m) / m, a = (x - medio) * 2 * Math.PI, ola = Math.sin(a), lado = Math.cos(a), pel = huesos[i.pelvis];
    for (let h = 0; h < N; h++) lee(h, x, huesos[h].quaternion); for (const h of BRAZO) huesos[h].quaternion.copy(amplia(h, x, como.brazos));
    raiz.updateWorldMatrix(true, true); T.set(.012 * lado * talla, (como.alto - como.bota / 2 * Math.cos(2 * a)) * talla + sobre, reposoP[i.pelvis].z); pel.position.copy(raiz.worldToLocal(T.clone())); mundo(i.pelvis, euler(como.cadera, como.guina * ola, como.cae * lado)); const cx = T.z;
    for (const [h, k] of [['spine_01', .3], ['spine_02', .65], ['spine_03', 1]] as const) mundo(i[h], euler(como.cadera + (como.pecho - como.cadera) * k, como.guina * ola * (1 - k) - como.contra * ola * k, como.cae * lado * (1 - 1.5 * k)));
    mundo(i.neck_01, euler((como.pecho + como.cabeza) / 2, -como.contra * ola * .4, 0)); mundo(i.head, euler(como.cabeza, 0, 0)); raiz.updateWorldMatrix(true, true);
    for (const l of PATAS) gira(i['upperarm_' + l], new Q().setFromAxisAngle(X, (doblado - como.pecho) * como.cuelgan * G));
    PATAS.forEach((l, k) => {
      const [mu, ro, to, pu] = ['thigh_', 'calf_', 'foot_', 'ball_'].map(h => i[h + l]), s = l === 'l' ? 1 : -1, t = pie(vuelta(x - medio + como.posa / 2 + k / 2)), aire = suave(t.y, 0, .25), giro = new Q().setFromAxisAngle(X, t.punta * G);
      T.set(s * (.075 + .03 * aire) * talla, reposoP[pu].y + t.y * talla, cx + t.z * talla).add(C.subVectors(reposoP[to], reposoP[pu]).setX(0).applyQuaternion(giro));
      for (const h of [mu, ro]) mundo(h, new Q()); huesos[mu].getWorldPosition(A); huesos[ro].getWorldPosition(B); huesos[to].getWorldPosition(C); const l1 = A.distanceTo(B), l2 = B.distanceTo(C); u.subVectors(T, A); const largo = u.length(), lim = (l1 + l2) * .955, d = largo < lim ? largo : lim + (l1 + l2) * .04 * Math.tanh((largo - lim) / ((l1 + l2) * .04)); u.normalize();
      const g = new Q().setFromUnitVectors(C.clone().sub(A).normalize(), u); rod.set(s * .10, .15, 1); rod.addScaledVector(u, -rod.dot(u)).normalize(); const ex = (l1 * l1 - l2 * l2 + d * d) / (2 * d); dir.copy(u).multiplyScalar(ex).addScaledVector(rod, Math.sqrt(Math.max(0, l1 * l1 - ex * ex))).normalize();
      gira(mu, new Q().setFromUnitVectors(B.sub(A).applyQuaternion(g).normalize(), dir).multiply(g)); huesos[ro].getWorldPosition(B); huesos[to].getWorldPosition(C); T.copy(A).addScaledVector(u, d); gira(ro, new Q().setFromUnitVectors(C.sub(B).normalize(), T.sub(B).normalize()));
      mundo(to, giro); mundo(pu, new Q().setFromAxisAngle(X, t.dedos * G)); const p = huesos[to].getWorldPosition(new V()), b = huesos[pu].getWorldPosition(new V()); nAlt[k][f] = Math.min(p.y - reposoP[to].y, b.y - reposoP[pu].y); nSit[k][f] = b;
    });
    huesos.forEach((h, k) => h.quaternion.toArray(q, (f * N + k) * 4)); pel.position.toArray(cad, f * 3);
  }
  return { n, dura: m / 60, q, cad, alturas: nAlt, sitio: nSit };
}
