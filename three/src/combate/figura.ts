// El cuerpo de cada luchador, con su espada, tinta de anime y las animaciones que mandan las reglas.
// Los rivales son copias del guerrero base. El jugador lleva encima la armadura de ronin, que comparte su esqueleto.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { clone } from 'three/addons/utils/SkeletonUtils.js';
import guerreroUrl from '../../../salida/personajes/guerrero.glb?url';
import katanaUrl from '../../../salida/armas/katana.glb?url';
import neonUrl from '../../../salida/armas/katana_neon.glb?url';
import roninUrl from '../../../salida/web/ronin.glb?url';
import { Cuerpo, Movimientos } from './cuerpo';
import { cortaFalda, Falda, type Patron } from './falda';
import { Ala, mideSombrero } from './sombrero';
import { ATAQUES, FICHAS, giroCorto, type Luchador, type Tipo } from './reglas';

const TINTA = new THREE.Color('#0a0a12'), PELIGRO = new THREE.Color('#ff0f1f'), BRASA = new THREE.Color('#2a0004');
const TRAJE: Record<Tipo, string> = { guerrero: '#1d2b4a', recluta: '#7a3b24', veterano: '#5b6470', campeon: '#6d1020' };
/** Armadura: por cuánto se multiplica el color horneado (el metal es casi negro porque vive de reflejos, y aquí no los hay), filo de luz que recoge y color liso para la katana, que no lleva texturas. */
const ARMADURA: Record<string, [[number, number, number], number, string]> = {
  placa: [[1.7, 1.75, 2], .9, '#262a38'], mecanismo: [[2.3, 2.3, 2.7], .6, '#33303c'], cuero: [[2.9, 2.7, 3.3], .5, '#2c2530'], tela: [[2.7, 2.6, 3.6], .4, '#2b2638'],
  mimbre: [[2, 1.9, 2.1], .4, '#4a4248'], traje: [[5, 5, 5.5], .5, '#15151d'], acero: [[1, 1, 1], .9, '#8fb4c4']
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
const profundidad = new THREE.MeshDepthMaterial();
profundidad.onBeforeCompile = s => { s.vertexShader = s.vertexShader.replace('#include <skinbase_vertex>', huesos); };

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

/** Por dónde pasa la hoja en un golpe, en metros y respecto a los pies del luchador. */
export interface Camino { desde: number; hasta: number; mano: THREE.Vector3[]; punta: THREE.Vector3[] }

export class Taller {
  readonly caminos = new Map<string, Camino[]>(); readonly clips = new Map<string, THREE.AnimationClip>();
  private cuerpo: THREE.Group; private katana: THREE.Object3D; private ronin: THREE.Group; private neon: THREE.Object3D; /** cómo cuelga la tela de la armadura */ readonly patron?: Patron; private agarre = new THREE.Matrix4(); readonly movimientos: Movimientos;
  private constructor(cuerpo: THREE.Group, clips: THREE.AnimationClip[], katana: THREE.Object3D, ronin: THREE.Group, neon: THREE.Object3D) { this.cuerpo = cuerpo; this.katana = katana; this.ronin = ronin; this.neon = neon; clips.forEach(c => this.clips.set(c.name, c)); this.patron = cortaFalda(ronin); this.empuna(); this.mide(); this.movimientos = new Movimientos(clone(cuerpo), clips); }
  static async abre() {
    const c = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder), [g, k, r, n] = await Promise.all([guerreroUrl, katanaUrl, roninUrl, neonUrl].map(u => c.loadAsync(u)));
    return new Taller(g.scene, g.animations, k.scene, r.scene, n.scene);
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
        const c: Camino = { desde: g.desde - .09, hasta: g.hasta + .04, mano: [], punta: [] };
        for (let i = 0; i < 56; i++) { m.setTime(c.desde + (c.hasta - c.desde) * i / 55); f.updateMatrixWorld(true); w.multiplyMatrices(mano.matrixWorld, this.agarre); c.mano.push(new THREE.Vector3(0, .15, 0).applyMatrix4(w)); c.punta.push(new THREE.Vector3(0, .85, .01).applyMatrix4(w)); }
        return c;
      }));
    }
  }
  // Un contorno por conjunto compatible, compartido por todas las copias
  // del modelo. La pasada de profundidad usa los mismos vértices sin dilatar.
  private siluetas = new Map<string, THREE.BufferGeometry>();
  entinta(piezas: THREE.Mesh[], tinta: THREE.MeshBasicMaterial) {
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
        this.siluetas.set(clave, g);
      }
      let c: THREE.Mesh;
      if (a instanceof THREE.SkinnedMesh) {
        const piel = new THREE.SkinnedMesh(g, tinta);
        piel.bind(a.skeleton, a.bindMatrix);
        piel.frustumCulled = false;
        piel.customDepthMaterial = profundidad;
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
  crea(tipo: Tipo) { const yo = tipo === 'guerrero'; return new Figura(this, tipo, clone(yo ? this.ronin : this.cuerpo) as THREE.Group, (yo ? this.neon : this.katana).clone(true), this.agarre); }
}

export class Figura {
  private esqueletos: THREE.Skeleton[] = [];
  readonly raiz = new THREE.Group(); readonly espada = new THREE.Group(); readonly tipo: Tipo; readonly cabeza: THREE.Object3D; readonly pecho: THREE.Object3D;
  destello = 0; aviso = 0; /** golpe rojo: enciende el filo y el contorno */ private rojo = 0; private engorda = { value: 1 }; private lineas: THREE.MeshBasicMaterial[] = []; private acero: THREE.Color[] = []; private giro?: number; readonly cuerpo: Cuerpo; /** aparta la hoja del sombrero, si lo lleva */ readonly ala?: Ala; /** la tela del faldón, si lo lleva */ readonly falda?: Falda; private malla: THREE.Group;
  private trajes: THREE.MeshToonMaterial[] = []; private filo: THREE.MeshToonMaterial[] = []; private todos: THREE.Material[] = [];
  constructor(taller: Taller, tipo: Tipo, cuerpo: THREE.Group, katana: THREE.Object3D, agarre: THREE.Matrix4) {
    this.tipo = tipo; this.malla = cuerpo; const linea = contorno(.0052, this.engorda), fina = contorno(.0022, this.engorda), mallas: THREE.Mesh[] = [];
    cuerpo.traverse(o => { if (o instanceof THREE.SkinnedMesh) mallas.push(o); }); const cono = mideSombrero(cuerpo);
    const armado = tipo === 'guerrero', pieza = (o: THREE.Mesh) => {
      const de = o.material as THREE.MeshStandardMaterial, luz = de.name.startsWith('neon'), [k, borde, liso] = ARMADURA[de.name] ?? ARMADURA.placa;
      const m = luz ? new THREE.MeshBasicMaterial({ color: NEON, toneMapped: false, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -60 /* por delante de la tinta de los surcos */ }) : dibujado(de.map ? new THREE.Color(...k) : liso, { map: de.map, normalMap: de.normalMap, side: de.side }, borde);
      m.name = de.name; o.material = m; o.castShadow = !luz; o.receiveShadow = !luz; this.todos.push(m); if (m instanceof THREE.MeshToonMaterial) this.trajes.push(m); return !luz;
    };
    if (armado && taller.patron) { this.falda = new Falda(taller.patron, (mallas[0] as THREE.SkinnedMesh).skeleton); for (const o of mallas as THREE.SkinnedMesh[]) o.skeleton = this.falda.esqueleto; }
    for (const o of mallas as THREE.SkinnedMesh[]) {
      // SkeletonUtils clona el esqueleto por pieza. Si la unión es idéntica,
      // toda la armadura y su tinta pueden leer una sola textura de huesos.
      const propio = o.skeleton;
      const comun = this.esqueletos.find(s => s.bones.length === propio.bones.length &&
        s.bones.every((h, i) => h === propio.bones[i] && s.boneInverses[i].equals(propio.boneInverses[i])));
      if (comun) o.skeleton = comun;
      else this.esqueletos.push(propio);
      o.frustumCulled = false;
      if (armado) { pieza(o); continue; }
      const piel = (o.material as THREE.Material).name.startsWith('piel');
      const m = dibujado(piel ? '#c98f6b' : TRAJE[tipo]);
      o.material = m; this.trajes.push(m); o.castShadow = o.receiveShadow = true;
    }
    taller.entinta(mallas, armado ? fina : linea);
    const COLOR: Record<string, [string, number]> = { acero: ['#8f9bb0', .9], filo: ['#f2f7ff', .6], laton: ['#b98a3c', .5], cordon: ['#1a1c2a', .4], piel_raya: ['#cfc4a4', .3] }, piezas: THREE.Mesh[] = [];
    katana.traverse(o => { if (o instanceof THREE.Mesh) piezas.push(o); });
    for (const o of piezas) { if (armado) { pieza(o); continue; } const n = (o.material as THREE.Material).name, m = dibujado(COLOR[n]?.[0] ?? '#888', {}, COLOR[n]?.[1] ?? .5); o.material = m; o.castShadow = true; if (n === 'filo' || n === 'acero') { this.filo.push(m); this.acero.push(m.color.clone()); } this.todos.push(m); }
    taller.entinta(piezas, fina);
    this.todos.push(...this.trajes, linea, fina); this.lineas.push(linea, fina); this.espada.add(katana); this.espada.matrixAutoUpdate = false; this.espada.matrix.copy(agarre); cuerpo.getObjectByName('hand_r')!.add(this.espada);
    this.cabeza = cuerpo.getObjectByName('head')!; this.pecho = cuerpo.getObjectByName('spine_03')!; this.raiz.add(cuerpo); this.raiz.scale.setScalar(FICHAS[tipo].escala); this.cuerpo = new Cuerpo(taller.movimientos, this.raiz, cuerpo);
    if (cono) this.ala = new Ala(cono, this.cabeza, cuerpo.getObjectByName('hand_r')!, this.espada, agarre);
  }
  /** `mira`: hacia dónde vuelve la cabeza, en el mundo */
  sigue(l: Luchador, dt: number, quieto: boolean, mira?: THREE.Vector3) {
    this.giro = this.giro === undefined ? l.giro : this.giro + giroCorto(l.giro - this.giro) * (1 - Math.exp(-20 * dt)); this.raiz.rotation.y = this.giro; this.raiz.position.set(l.x, l.y, l.z);
    const t = quieto && this.destello > 0 ? .045 : 0; this.malla.position.set((Math.random() - .5) * t, 0, (Math.random() - .5) * t);
    this.cuerpo.paso(l, dt, FICHAS[this.tipo].escala, mira); this.ala?.paso(dt); this.falda?.paso(dt, this.giro);
    this.destello = Math.max(0, this.destello - dt * 7); this.aviso = Math.max(0, this.aviso - dt * 1.8); for (const m of this.trajes) m.emissive.setRGB(1, .55, .38).multiplyScalar(this.destello * this.destello * (this.tipo === 'guerrero' ? .09 : .2)); const a = l.estado === 'ataque' ? l.ataque : undefined, arde = a?.rojo && l.tClip < a.golpes[0].hasta ? 1 : 0; this.rojo += (arde - this.rojo) * (1 - Math.exp(-(arde ? 16 : 9) * dt)); if (this.rojo < .004) this.rojo = 0;
    for (const m of this.filo) m.emissive.setRGB(1, .22, .06).multiplyScalar(this.aviso * 1.6 * (1 - this.rojo)).add(new THREE.Color(1.5, 0, .015).multiplyScalar(this.rojo));
    this.filo.forEach((m, i) => m.color.copy(this.acero[i]).lerp(BRASA, this.rojo));
    const late = this.rojo * (.86 + .14 * Math.sin(l.t * 26)); this.engorda.value = 1 + this.rojo * 1.5; for (const m of this.lineas) m.color.copy(TINTA).lerp(PELIGRO, late);
    const queda = l.estado === 'muerto' && l.tipo !== 'guerrero' ? Math.max(0, 1 - Math.max(0, l.t - 2.2) / 1.2) : 1; if (queda < 1) for (const m of this.todos) { if (!m.alphaHash) { m.alphaHash = true; m.needsUpdate = true; } m.opacity = queda; } this.raiz.visible = queda > 0;
  }
  /** deja compilados sus materiales a medio deshacer; hay que conservar la figura para que no se pierdan */
  deshace(si: boolean) { for (const m of this.todos) { m.alphaHash = si; m.needsUpdate = true; } }
  suelta() {
    this.raiz.removeFromParent();
    this.esqueletos.forEach(s => s.dispose());
    this.todos.forEach(m => m.dispose());
  }
}
