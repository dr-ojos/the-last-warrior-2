// El cuerpo de cada luchador, con su espada, tinta de anime y las animaciones que mandan las reglas.
// El jugador lleva la armadura de ronin, los rivales el traje de shinobi y Kitsune el suyo. Todos comparten el esqueleto del guerrero base, que pone las animaciones.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { clone } from 'three/addons/utils/SkeletonUtils.js';
import guerreroUrl from '../../../salida/personajes/guerrero.glb?url';
import katanaUrl from '../../../salida/armas/katana.glb?url';
import neonUrl from '../../../salida/armas/katana_neon.glb?url';
import roninUrl from '../../../salida/web/ronin.glb?url';
import shinobiUrl from '../../../salida/web/shinobi.glb?url';
import kitsuneUrl from '../../../salida/web/kitsune.glb?url';
import { Cuerpo, Movimientos } from './cuerpo';
import { cortaFalda, Falda, type Patron } from './falda';
import { MARCIALES, marciales } from './marcial';
import { encuadraTraje, mideTraje } from './encuadre';
import { alternaSilueta, indicesDeSilueta } from './silueta';
import { RaizDeFigura } from './pose';
import { Ala, mideSombrero, type Cono } from './sombrero';
import { ATAQUES, FICHAS, giroCorto, type Arma, type Luchador, type Tipo } from './reglas';

const TINTA = new THREE.Color('#0a0a12'), PELIGRO = new THREE.Color('#ff0f1f'), BRASA = new THREE.Color('#2a0004');
/** Armadura: por cuánto se multiplica el color horneado (el metal es casi negro porque vive de reflejos, y aquí no los hay), filo de luz que recoge y color liso para la katana, que no lleva texturas. */
const ARMADURA: Record<string, [[number, number, number], number, string]> = {
  placa: [[1.7, 1.75, 2], .9, '#262a38'], mecanismo: [[2.3, 2.3, 2.7], .6, '#33303c'], cuero: [[2.9, 2.7, 3.3], .5, '#2c2530'], tela: [[2.7, 2.6, 3.6], .4, '#2b2638'],
  mimbre: [[2, 1.9, 2.1], .4, '#4a4248'], traje: [[5, 5, 5.5], .5, '#15151d'], acero: [[1, 1, 1], .9, '#8fb4c4']
};
/** Traje de los rivales: lo mismo, y encima un tinte por rango para distinguirlos de lejos. El recluta lleva los colores de la lámina, el veterano acero y azul, y el Campeón rojo sangre y oro. */
const SHINOBI: typeof ARMADURA = {
  placa: [[1.4, 1.9, 2.1], .8, '#5a2a2c'], mecanismo: [[3, 3, 3], .7, '#6d6766'], cuero: [[2.7, 2.7, 2.7], .5, '#5c3b30'], tela: [[3.3, 3.0, 2.6], .45, '#262b3c'],
  traje: [[3.3, 3.0, 2.6], .4, '#1f2433'], piel: [[1.25, 1.2, 1.15], .3, '#c98f6b'], cuerda: [[1.9, 1.9, 1.9], .4, '#a99f86'], cinta: [[2.4, 2.4, 2.4], .4, '#a0441f']
};
/** Kitsune: negro casi entero para que manden el blanco de la máscara y el rojo de cordones y blasones. */
const KITSUNE: typeof ARMADURA = {
  placa: [[2.2, 2.1, 2.4], .9, '#1a1a22'], mecanismo: [[2.4, 2.1, 1.7], .7, '#b08a44'], cuero: [[2.3, 2.3, 2.6], .45, '#1d2236'], tela: [[1.75, 1.85, 2.25], .4, '#2a2a30'], traje: [[2.0, 2.1, 2.5], .4, '#17171c'],
  piel: [[1.25, 1.2, 1.15], .3, '#c98f6b'], cuerda: [[1.25, 1.2, 1.15], .4, '#d8ccb0'], cinta: [[1.15, 1.12, 1.1], .4, '#e6e0d6'], porcelana: [[1.15, 1.13, 1.12], .35, '#f0ebe2'], pintura: [[1.3, 1, 1], 0, '#a3161c'], carmin: [[1.7, 1.05, 1.05], .45, '#a3161c'], pelo: [[1.9, 1.9, 2.3], .75, '#15141b']
};
/** Color de cada parte de la katana: la de los rivales y la del jefe, con el puño rojo y negro. */
const KATANA: Record<string, [string, number]> = { acero: ['#8f9bb0', .9], filo: ['#f2f7ff', .6], laton: ['#b98a3c', .5], cordon: ['#1a1c2a', .4], piel_raya: ['#cfc4a4', .3] };
const KATANA_JEFE: typeof KATANA = { ...KATANA, laton: ['#c9a04a', .6], cordon: ['#8f1820', .5], piel_raya: ['#17151c', .3] };
type Traje = 'yo' | 'rival' | 'jefe';
const trajeDe = (t: Tipo): Traje => t === 'guerrero' ? 'yo' : t === 'kitsune' ? 'jefe' : 'rival';
const TABLAS: Record<Traje, typeof ARMADURA> = { yo: ARMADURA, rival: SHINOBI, jefe: KITSUNE };
const TINTE: Partial<Record<Tipo, Record<string, [number, number, number]>>> = {
  veterano: { placa: [.80, 2.35, 3.7], cuero: [.42, 1.0, 1.9], cinta: [.30, 1.9, 6.5], tela: [.85, .95, 1.05] },
  campeon: { placa: [3.7, .72, .75], cuero: [1.1, .5, .5], cinta: [2.1, 4.6, 2.2], tela: [.50, .42, .40], traje: [.55, .5, .5], cuerda: [1.35, .98, .40], mecanismo: [2.3, 1.7, .8] }
};
/** El neón va sin luz ni corrección de tono: con ella el turquesa se lava a blanco. */
const NEON = '#1fe6d2';
const tonos = (() => { const t = new THREE.DataTexture(new Uint8Array([88, 88, 88, 255, 168, 168, 168, 255, 255, 255, 255, 255]), 3, 1); t.minFilter = t.magFilter = THREE.NearestFilter; t.needsUpdate = true; return t; })();

// Las piezas rígidas de la armadura suelen depender de uno o dos huesos.
// Cada matriz sin influencia que se omite ahorra cuatro lecturas de textura
// en la malla, en su contorno y en el mapa de sombras.
const huesos = /* glsl */`
  #ifdef USE_SKINNING
    mat4 boneMatX = getBoneMatrix(skinIndex.x);
    mat4 boneMatY = skinWeight.y == 0. ? mat4(0.) : getBoneMatrix(skinIndex.y);
    mat4 boneMatZ = skinWeight.z == 0. ? mat4(0.) : getBoneMatrix(skinIndex.z);
    mat4 boneMatW = skinWeight.w == 0. ? mat4(0.) : getBoneMatrix(skinIndex.w);
  #endif`;
// La comparación PCF lee únicamente la profundidad del mapa solar.
const profundidad = new THREE.MeshDepthMaterial({ colorWrite: false });
profundidad.onBeforeCompile = s => { s.vertexShader = s.vertexShader.replace('#include <skinbase_vertex>', huesos); };
/** La hakama del jefe tiene pliegues tan juntos que se hacían sombra unos a otros en manchas sueltas. La suya se retrasa unos centímetros. */
const profundidadPlisada = new THREE.MeshDepthMaterial({ colorWrite: false, polygonOffset: true, polygonOffsetFactor: 4, polygonOffsetUnits: 20000 });
profundidadPlisada.onBeforeCompile = profundidad.onBeforeCompile;

/** luz de corte neto y un filo claro en el contorno iluminado */
export function dibujado(color: THREE.ColorRepresentation, mas: THREE.MeshToonMaterialParameters = {}, borde = .5) {
  const m = new THREE.MeshToonMaterial({ color, gradientMap: tonos, ...mas });
  m.onBeforeCompile = s => {
    s.uniforms.borde = { value: borde };
    s.vertexShader = s.vertexShader.replace('#include <skinbase_vertex>', huesos);
    s.fragmentShader = 'uniform float borde;\n' + s.fragmentShader.replace('#include <opaque_fragment>', `
    float canto = 1.-max(0.,dot(normalize(vViewPosition),normal)); outgoingLight += vec3(.55,.68,1.)*step(.70,canto)*smoothstep(-.1,.5,normal.y+normal.x*.4)*borde*(.25+diffuseColor.rgb);
    #include <opaque_fragment>`); };
  m.customProgramCacheKey = () => 'dibujado'; return m;
}
/** contorno de tinta: la misma malla, del revés y un poco más gruesa */
export function contorno(grueso: number, engorda = { value: 1 }) {
  const m = new THREE.MeshBasicMaterial({ color: TINTA, side: THREE.BackSide, toneMapped: false });
  m.onBeforeCompile = s => { s.uniforms.engorda = engorda; s.vertexShader = 'uniform float engorda;\n' + s.vertexShader.replace('#include <skinbase_vertex>', huesos).replace('#include <project_vertex>', `
    vec3 fuera = normal;
    #ifdef USE_SKINNING
      fuera = objectNormal;
    #endif
    transformed += normalize(fuera)*${grueso.toFixed(4)}*engorda*clamp(length((modelViewMatrix*vec4(transformed,1.)).xyz)*.22,.6,3.);
    #include <project_vertex>`); };
  m.customProgramCacheKey = () => 'contorno' + grueso; return m;
}

/** Por dónde pasa la hoja, el puño o el pie en un golpe, en metros y respecto a los pies del luchador. */
export interface Camino { desde: number; hasta: number; mano: THREE.Vector3[]; punta: THREE.Vector3[]; /** ancho de la estela, si no es la de la espada */ ancho?: number; /** segunda estela, enroscada con la primera */ otra?: Camino; /** la que lleva el ímpetu del golpe (impetu.ts): una por golpe del cuerpo */ principal?: boolean }
/** de qué hueso a qué hueso va el arma del cuerpo, cuánto sobresale y qué ancho de estela deja */
const PEGA: Record<Arma, [string, string, number, number]> = { puno_l: ['lowerarm_l', 'middle_01_l', .05, .26], puno_r: ['lowerarm_r', 'middle_01_r', .05, .26], pie_l: ['calf_l', 'ball_l', .07, .44], pie_r: ['calf_r', 'ball_r', .07, .44] };

// La esfera de reposo solo ordena el dibujo. El descarte se activa más
// abajo cuando se dispone de una caja animada que incluye la tela y la tinta.
function preparaPiel(piel: THREE.SkinnedMesh) {
  piel.frustumCulled = false;
  const g = piel.geometry;
  if (!g.boundingSphere) g.computeBoundingSphere();
  piel.boundingSphere = g.boundingSphere!.clone();
}

export class Taller {
  // El encuadre y el cono se miden en reposo una vez por traje.
  readonly encuadres: Record<Traje, ReturnType<typeof mideTraje>>;
  readonly sombreros: Partial<Record<Traje, Cono>>;
  readonly caminos = new Map<string, Camino[]>(); readonly clips = new Map<string, THREE.AnimationClip>();
  private cuerpo: THREE.Group; private katana: THREE.Object3D; private ronin: THREE.Group; private shinobi: THREE.Group; private kitsune: THREE.Group; private neon: THREE.Object3D; /** cómo cuelga la tela de cada traje */ readonly patrones: Partial<Record<Traje, Patron>>; private agarre = new THREE.Matrix4(); readonly movimientos: Movimientos;
  private constructor(cuerpo: THREE.Group, clips: THREE.AnimationClip[], katana: THREE.Object3D, ronin: THREE.Group, neon: THREE.Object3D, shinobi: THREE.Group, kitsune: THREE.Group) { this.cuerpo = cuerpo; this.katana = katana; this.ronin = ronin; this.neon = neon; this.shinobi = shinobi; this.kitsune = kitsune; clips.forEach(c => this.clips.set(c.name, c)); this.patrones = { yo: cortaFalda(ronin), rival: cortaFalda(shinobi), jefe: cortaFalda(kitsune) };
    this.encuadres = { yo: mideTraje(ronin), rival: mideTraje(shinobi), jefe: mideTraje(kitsune) };
    this.sombreros = { yo: mideSombrero(ronin), rival: mideSombrero(shinobi) };      // el jefe va sin sombrero
    this.empuna(); this.mide(); this.movimientos = new Movimientos(clone(cuerpo), clips); }
  static async abre() {
    const c = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder), [g, k, r, n, s, z] = await Promise.all([guerreroUrl, katanaUrl, roninUrl, neonUrl, shinobiUrl, kitsuneUrl].map(u => c.loadAsync(u)));
    return new Taller(g.scene, [...g.animations, ...marciales(g.scene, g.animations)], k.scene, r.scene, n.scene, s.scene, z.scene);
  }
  /** Coloca la empuñadura en el hueco del puño cerrado: a lo ancho de los nudillos, con el filo hacia donde pega la mano. */
  private empuna() {
    const m = new THREE.AnimationMixer(this.cuerpo); m.clipAction(this.clips.get('Sword_Idle')!).play(); m.setTime(.2); this.cuerpo.updateMatrixWorld(true);
    const p = (n: string) => this.cuerpo.getObjectByName(n)!.getWorldPosition(new THREE.Vector3()), mano = this.cuerpo.getObjectByName('hand_r')!;
    const hoja = p('index_01_r').sub(p('pinky_01_r')).normalize(), nudillo = p('middle_01_r'), filo = nudillo.clone().sub(p('hand_r')); filo.addScaledVector(hoja, -filo.dot(hoja)).normalize();
    const palma = p('middle_03_r').add(p('ring_03_r')).multiplyScalar(.5).sub(nudillo); palma.addScaledVector(hoja, -palma.dot(hoja)); palma.addScaledVector(filo, -palma.dot(filo)).normalize();
    const centro = p('index_01_r').add(p('pinky_01_r')).multiplyScalar(.5).addScaledVector(palma, .026).addScaledVector(filo, -.012);
    const x = new THREE.Vector3().crossVectors(hoja, filo); this.agarre.makeBasis(x, hoja, filo).setPosition(centro).premultiply(mano.matrixWorld.clone().invert());
    m.stopAllAction(); m.uncacheRoot(this.cuerpo);
  }
  private mide() {
    const f = clone(this.cuerpo), m = new THREE.AnimationMixer(f), mano = f.getObjectByName('hand_r')!, w = new THREE.Matrix4();
    for (const [nombre, a] of Object.entries(ATAQUES)) {
      m.stopAllAction(); m.clipAction(this.clips.get(a.clip)!).reset().play();
      this.caminos.set(nombre, a.golpes.map(g => {
        if (g.con) return { ...this.traza(f, m, g.desde, g.hasta, g.con, a.avance?.[2], g.recto), principal: true };
        const c: Camino = { desde: g.desde - .09, hasta: g.hasta + .04, mano: [], punta: [] };
        for (let i = 0; i < 56; i++) { m.setTime(c.desde + (c.hasta - c.desde) * i / 55); f.updateMatrixWorld(true); w.multiplyMatrices(mano.matrixWorld, this.agarre); c.mano.push(new THREE.Vector3(0, .15, 0).applyMatrix4(w)); c.punta.push(new THREE.Vector3(0, .85, .01).applyMatrix4(w)); }
        return c;
      }));
    }
  }
  /** Estela de un puño o un pie. Si barre, es como la de una hoja; si va recto, dos cintas enroscadas alrededor de su camino. */
  private traza(f: THREE.Object3D, m: THREE.AnimationMixer, desde: number, hasta: number, con: Arma, avance = 0, derecho = false): Camino {
    const [de, a, sale, ancho] = PEGA[con], N = 56, V = THREE.Vector3, c: Camino = { desde: Math.max(0, desde - (derecho ? .09 : .13)), hasta: hasta + .04, mano: [], punta: [], ancho }, ejes: THREE.Vector3[] = [];
    for (let i = 0; i < N; i++) { m.setTime(c.desde + (c.hasta - c.desde) * i / (N - 1)); f.updateMatrixWorld(true); const x = f.getObjectByName(de)!.getWorldPosition(new V()), y = f.getObjectByName(a)!.getWorldPosition(new V()), eje = y.clone().sub(x).normalize(); c.punta.push(y.addScaledVector(eje, sale)); ejes.push(eje); }
    // solo cuenta el tramo en que avanza: la recogida volvería sobre sus pasos
    let largo = 0, recto = 0, fin = N - 1; const va = new V(); for (let i = 1; i < N; i++) { va.subVectors(c.punta[i], c.punta[i - 1]); const d = va.length(); largo += d; recto += va.dot(ejes[i]); }
    if (!derecho && recto / largo < .3) {
      // si da casi la vuelta entera, solo deja estela el final: así no dibuja un anillo
      let i0 = N - 1; for (let giro = 0; i0 > 0 && giro < 3.4; i0--) giro += ejes[i0].angleTo(ejes[i0 - 1]);
      if (i0 > 0) { const toma = (l: THREE.Vector3[]) => Array.from({ length: N }, (_, i) => { const x = i0 + (N - 1 - i0) * i / (N - 1), k = Math.min(N - 2, Math.floor(x)); return l[k].clone().lerp(l[k + 1], x - k); }), e = toma(ejes); c.punta = toma(c.punta); ejes.splice(0, N, ...e); c.desde += (c.hasta - c.desde) * i0 / (N - 1); }
      c.mano = c.punta.map((p, i) => p.clone().sub(ejes[i])); return c;
    }
    let lejos = 0; c.punta.forEach((p, i) => { const d = p.distanceTo(c.punta[0]); if (d > lejos + .004) { lejos = d; fin = i; } }); c.hasta = c.desde + (c.hasta - c.desde) * fin / (N - 1);
    const centro = Array.from({ length: N }, (_, i) => { const x = fin * i / (N - 1), k = Math.min(N - 2, Math.floor(x)); return c.punta[k].clone().lerp(c.punta[k + 1], x - k); }), rumbo = centro[N - 1].clone().sub(centro[0]).normalize(); if (derecho) { const vuela = avance > 2; rumbo.copy(vuela ? new V(0, 0, 1) : ejes[fin]); lejos = vuela ? 1.7 : .8; centro.forEach((p, i) => { p.copy(centro[N - 1]).addScaledVector(rumbo, -lejos * (1 - i / (N - 1))); }); }      // una patada recta la deja a lo largo de la pierna; volando, la deja el cuerpo entero
    const u = new V(1, 0, 0).addScaledVector(rumbo, -rumbo.x).normalize(), w = new V().crossVectors(rumbo, u), vueltas = Math.min(1.5, .45 + lejos * .5), otra: Camino = { ...c, mano: [], punta: [] };
    c.punta = []; c.ancho = otra.ancho = ancho * .8; centro.forEach((p, i) => { const s = i / (N - 1), an = s * vueltas * 2 * Math.PI, d = u.clone().multiplyScalar(Math.cos(an)).addScaledVector(w, Math.sin(an)), radio = ancho * (.72 - .42 * s); for (const [k, x] of [[1, c], [-1, otra]] as const) { x.punta.push(p.clone().addScaledVector(d, radio * k)); x.mano.push(p.clone().addScaledVector(d, (radio - 1) * k)); } });
    c.otra = otra; return c;
  }
  // Un contorno por conjunto compatible, compartido por todas las copias
  // del modelo. La pasada de profundidad usa los mismos vértices sin dilatar.
  private siluetas = new Map<string, THREE.BufferGeometry>();
  entinta(piezas: THREE.Mesh[], tinta: THREE.MeshBasicMaterial, fondo = profundidad) {
    const grupos: THREE.Mesh[][] = [];
    for (const o of piezas) {
      if (!o.castShadow) continue; // el neón queda fuera de ambas pasadas
      const grupo = grupos.find(([a]) => a.parent === o.parent && a.matrix.equals(o.matrix)
        && (a.material as THREE.Material).side === (o.material as THREE.Material).side
        && (!(a instanceof THREE.SkinnedMesh) || (o instanceof THREE.SkinnedMesh &&
          a.skeleton === o.skeleton && a.bindMatrix.equals(o.bindMatrix)))
        && a.geometry.attributes.skinWeight?.array.constructor === o.geometry.attributes.skinWeight?.array.constructor);
      if (grupo) grupo.push(o);
      else grupos.push([o]);
    }
    for (const grupo of grupos) {
      const a = grupo[0], clave = grupo.map(o => o.geometry.id).join('/');
      let g = this.siluetas.get(clave);
      if (!g) {
        g = grupo.length === 1 ? a.geometry : mergeGeometries(grupo.map(o => {
          const parte = new THREE.BufferGeometry().setIndex(o.geometry.index);
          for (const n of ['position', 'normal', 'skinIndex', 'skinWeight']) {
            const atributo = o.geometry.attributes[n];
            if (atributo) parte.setAttribute(n, atributo);
          }
          return parte;
        }))!;
        if (a instanceof THREE.SkinnedMesh) g = indicesDeSilueta(g);
        this.siluetas.set(clave, g);
      }
      let c: THREE.Mesh;
      if (a instanceof THREE.SkinnedMesh) {
        const piel = new THREE.SkinnedMesh(g, tinta);
        piel.bind(a.skeleton, a.bindMatrix);
        preparaPiel(piel);
        piel.customDepthMaterial = fondo;
        alternaSilueta(piel);
        c = piel;
      } else c = new THREE.Mesh(g, tinta);
      c.matrixAutoUpdate = false;
      c.matrix.copy(a.matrix);
      const lado = (a.material as THREE.Material).side;
      const sombra = lado === THREE.DoubleSide ? lado : lado === THREE.FrontSide ? THREE.BackSide : THREE.FrontSide;
      if (tinta.shadowSide === null || tinta.shadowSide === sombra) {
        tinta.shadowSide = sombra;
        c.castShadow = true;
        for (const o of grupo) o.castShadow = false;
      }
      a.parent!.add(c);
    }
  }
  crea(tipo: Tipo) { const yo = tipo === 'guerrero'; return new Figura(this, tipo, clone(yo ? this.ronin : tipo === 'kitsune' ? this.kitsune : this.shinobi) as THREE.Group, (yo ? this.neon : this.katana).clone(true), this.agarre); }
}

export class Figura {
  readonly raiz = new RaizDeFigura(); readonly espada = new THREE.Group(); readonly tipo: Tipo; readonly cabeza: THREE.Object3D; readonly pecho: THREE.Object3D;
  destello = 0; aviso = 0; /** golpe rojo: enciende el filo y el contorno */ private rojo = 0; private engorda = { value: 1 }; private lineas: THREE.MeshBasicMaterial[] = []; private acero: THREE.Color[] = []; private giro?: number; readonly cuerpo: Cuerpo; /** aparta la hoja del sombrero, si lo lleva */ readonly ala?: Ala; /** la tela del faldón, si lo lleva */ readonly falda?: Falda; private malla: THREE.Group;
  /** Al pelear con puños y pies la katana se empuña del revés, con la hoja pegada al antebrazo. `enves`, de 0 a 1. */ private enves = 0; private agarre: THREE.Matrix4; private vuelta = new THREE.Quaternion(); private giroEspada = new THREE.Matrix4(); private base = new THREE.Matrix4();
  private readonly giroAgarre = new THREE.Quaternion();
  private readonly luzFilo = new THREE.Color();
  private trajes: THREE.MeshToonMaterial[] = []; /** los trazos de la máscara del jefe, que se encienden cuando se enfurece */ private marcas?: THREE.MeshToonMaterial; private furia = 0; private filo: THREE.MeshToonMaterial[] = []; private todos: THREE.Material[] = [];
  constructor(taller: Taller, tipo: Tipo, cuerpo: THREE.Group, katana: THREE.Object3D, agarre: THREE.Matrix4) {
    this.tipo = tipo; this.malla = cuerpo; this.agarre = agarre; const linea = contorno(.0034, this.engorda), fina = contorno(.0022, this.engorda), tinte = TINTE[tipo] ?? {}, mallas: THREE.Mesh[] = [];
    cuerpo.traverse(o => { if (o instanceof THREE.SkinnedMesh) mallas.push(o); });
    const traje = trajeDe(tipo), cono = taller.sombreros[traje];
    const yo = tipo === 'guerrero', patron = taller.patrones[traje], TABLA = TABLAS[traje], pieza = (o: THREE.Mesh) => {
      const de = o.material as THREE.MeshStandardMaterial, luz = de.name.startsWith('neon'), [k, borde, liso] = TABLA[de.name] ?? TABLA.placa, c = tinte[de.name] ?? [1, 1, 1];
      const m = luz ? new THREE.MeshBasicMaterial({ color: NEON, toneMapped: false, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -60 /* por delante de la tinta de los surcos */ }) : dibujado(de.map ? new THREE.Color(k[0] * c[0], k[1] * c[1], k[2] * c[2]) : liso, { map: de.map, normalMap: de.normalMap, side: de.side }, borde);
      const pintura = de.name === 'pintura'; if (pintura) { m.polygonOffset = true; m.polygonOffsetFactor = -2; m.polygonOffsetUnits = -40; this.marcas = m as THREE.MeshToonMaterial; }      // trazos sobre la máscara: sin tinta propia
      m.name = de.name; o.material = m; o.castShadow = !luz && !pintura; o.receiveShadow = !luz; this.todos.push(m); if (m instanceof THREE.MeshToonMaterial) this.trajes.push(m); return !luz;
    };
    if (patron) { this.falda = new Falda(patron, (mallas[0] as THREE.SkinnedMesh).skeleton); for (const o of mallas as THREE.SkinnedMesh[]) o.skeleton = this.falda.esqueleto; }
    for (const o of mallas as THREE.SkinnedMesh[]) {
      // SkeletonUtils clona el esqueleto por pieza. Si la unión es idéntica,
      // toda la armadura y su tinta pueden leer una sola textura de huesos.
      o.skeleton = this.raiz.comparte(o.skeleton);
      preparaPiel(o);
      pieza(o);
    }
    taller.entinta(mallas, traje === 'rival' ? linea : fina, traje === 'jefe' ? profundidadPlisada : undefined);
    if (this.raiz.esqueletos.length === 1) {
      encuadraTraje(cuerpo, this.raiz.esqueletos[0], taller.encuadres[traje]);
    }
    const COLOR = traje === 'jefe' ? KATANA_JEFE : KATANA, piezas: THREE.Mesh[] = [];
    katana.traverse(o => { if (o instanceof THREE.Mesh) piezas.push(o); });
    for (const o of piezas) { if (yo) { pieza(o); continue; } const n = (o.material as THREE.Material).name, m = dibujado(COLOR[n]?.[0] ?? '#888', {}, COLOR[n]?.[1] ?? .5); o.material = m; o.castShadow = true; if (n === 'filo' || n === 'acero') { this.filo.push(m); this.acero.push(m.color.clone()); } this.todos.push(m); }
    taller.entinta(piezas, fina);
    this.todos.push(linea, fina); this.lineas.push(linea, fina); this.espada.add(katana); this.espada.matrixAutoUpdate = false; this.espada.matrix.copy(agarre); cuerpo.getObjectByName('hand_r')!.add(this.espada);
    this.cabeza = cuerpo.getObjectByName('head')!; this.pecho = cuerpo.getObjectByName('spine_03')!; this.raiz.add(cuerpo); this.raiz.scale.setScalar(FICHAS[tipo].escala); this.cuerpo = new Cuerpo(taller.movimientos, this.raiz, cuerpo);
    // la hoja sale por el lado del meñique y vuelve hacia el codo, algo separada del brazo
    const mano = cuerpo.getObjectByName('hand_r')!, codo = cuerpo.getObjectByName('lowerarm_r')!, piel = mallas[0] as THREE.SkinnedMesh, inversa = (n: string) => piel.skeleton.boneInverses[piel.skeleton.bones.findIndex(h => h.name === n)], brazo = new THREE.Vector3().setFromMatrixPosition(inversa(codo.name).clone().invert()).applyMatrix4(inversa(mano.name)).normalize();
    const alReves = agarre.clone().invert(); brazo.transformDirection(alReves); const meta = new THREE.Vector3(0, -.62, 0).add(brazo).normalize(); this.vuelta.setFromRotationMatrix(new THREE.Matrix4().makeRotationX(Math.PI)); this.vuelta.premultiply(new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, -1, 0), meta));
    if (cono) this.ala = new Ala(cono, this.cabeza, cuerpo.getObjectByName('hand_r')!, this.espada, agarre);
  }
  /** `mira`: hacia dónde vuelve la cabeza, en el mundo */
  sigue(l: Luchador, dt: number, quieto: boolean, mira?: THREE.Vector3) {
    this.giro = this.giro === undefined ? l.giro : this.giro + giroCorto(l.giro - this.giro) * (1 - Math.exp(-20 * dt)); this.raiz.rotation.y = this.giro; this.raiz.position.set(l.x, l.y, l.z);
    const t = quieto && this.destello > 0 ? .045 : 0; this.malla.position.set((Math.random() - .5) * t, 0, (Math.random() - .5) * t);
    this.cuerpo.paso(l, dt, FICHAS[this.tipo].escala, mira);
    const marcial = MARCIALES.has(l.clip) ? 1 : 0; if (this.enves !== marcial) { this.enves += (marcial - this.enves) * (1 - Math.exp(-(marcial ? 26 : 13) * dt)); if (Math.abs(marcial - this.enves) < .003) this.enves = marcial; this.base.copy(this.agarre).multiply(this.giroEspada.makeRotationFromQuaternion(this.giroAgarre.identity().slerp(this.vuelta, this.enves))); this.ala?.empuna(this.base); this.espada.matrix.copy(this.base); this.espada.matrixWorldNeedsUpdate = true; }
    this.ala?.paso(dt); this.falda?.paso(dt, this.giro);
    this.destello = Math.max(0, this.destello - dt * 7); this.aviso = Math.max(0, this.aviso - dt * 1.8); for (const m of this.trajes) m.emissive.setRGB(1, .55, .38).multiplyScalar(this.destello * this.destello * (this.tipo === 'guerrero' ? .09 : .2)); const a = l.estado === 'ataque' ? l.ataque : undefined, arde = a?.rojo && l.tClip < a.golpes[0].hasta ? 1 : 0; this.rojo += (arde - this.rojo) * (1 - Math.exp(-(arde ? 16 : 9) * dt)); if (this.rojo < .004) this.rojo = 0;
    if (this.marcas) { this.furia += ((l.furia && l.estado !== 'muerto' ? 1 : 0) - this.furia) * (1 - Math.exp(-3 * dt)); this.marcas.emissive.r += this.furia * (1.1 + .25 * Math.sin(l.t * 5)); }
    for (const m of this.filo) m.emissive.setRGB(1, .22, .06).multiplyScalar(this.aviso * 1.6 * (1 - this.rojo)).add(this.luzFilo.setRGB(1.5, 0, .015).multiplyScalar(this.rojo));
    this.filo.forEach((m, i) => m.color.copy(this.acero[i]).lerp(BRASA, this.rojo));
    const late = this.rojo * (.86 + .14 * Math.sin(l.t * 26)); this.engorda.value = 1 + this.rojo * 1.5; for (const m of this.lineas) m.color.copy(TINTA).lerp(PELIGRO, late);
    const queda = l.estado === 'muerto' && l.tipo !== 'guerrero' ? Math.max(0, 1 - Math.max(0, l.t - 2.2) / 1.2) : 1; if (queda < 1) for (const m of this.todos) { if (!m.alphaHash) { m.alphaHash = true; m.needsUpdate = true; } m.opacity = queda; } this.raiz.visible = queda > 0;
  }
  /** deja compilados sus materiales a medio deshacer; hay que conservar la figura para que no se pierdan */
  deshace(si: boolean) { for (const m of this.todos) { m.alphaHash = si; m.needsUpdate = true; } }
  suelta() {
    this.raiz.removeFromParent();
    this.raiz.esqueletos.forEach(s => s.dispose());
    this.todos.forEach(m => m.dispose());
  }
}
