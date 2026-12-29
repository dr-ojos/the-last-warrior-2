// Visor de lo que sale de Blender: elige un personaje, un entorno y una animación. Lista solo lo que hay en ../salida.
import * as THREE from 'three';
import CameraControls from 'camera-controls';
import { GLTFLoader, type GLTF } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { clone } from 'three/addons/utils/SkeletonUtils.js';
import { Movimientos } from './combate/cuerpo';
import { CARRERAS, rehechas } from './combate/estilos/carrera';

const personajes = import.meta.glob<string>('../../salida/personajes/*.glb', { query: '?url', import: 'default', eager: true });
const entornos = import.meta.glob<string>('../../salida/entornos/*.glb', { query: '?url', import: 'default', eager: true });
const $ = <T extends HTMLElement>(id: string) => document.getElementById(id) as T;
const nombre = (ruta: string) => ruta.split('/').pop()!.replace('.glb', '');

CameraControls.install({ THREE });
const pintor = new THREE.WebGLRenderer({ antialias: true });
pintor.setPixelRatio(Math.min(devicePixelRatio, 2)); pintor.shadowMap.enabled = true; pintor.toneMapping = THREE.ACESFilmicToneMapping; document.body.append(pintor.domElement);
const escena = new THREE.Scene(); escena.background = new THREE.Color('#2b3140'); escena.fog = new THREE.Fog('#2b3140', 25, 70);
const camara = new THREE.PerspectiveCamera(40, 1, .05, 200), control = new CameraControls(camara, pintor.domElement);
control.setLookAt(2.6, 1.7, 4.2, 0, 1, 0, false); control.maxPolarAngle = 1.55;
escena.add(new THREE.HemisphereLight('#a9bbe0', '#4a3b30', 1.6));
const sol = new THREE.DirectionalLight('#ffd9a8', 4); sol.position.set(9, 14, 7); sol.castShadow = true; sol.shadow.mapSize.set(2048, 2048); sol.shadow.bias = -.0004; sol.shadow.normalBias = .03;
Object.assign(sol.shadow.camera, { left: -18, right: 18, top: 18, bottom: -18, far: 45 }); escena.add(sol);
const contra = new THREE.DirectionalLight('#6f95ff', 2.2); contra.position.set(-8, 6, -9); escena.add(contra);

const cargador = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
const puesto: { personaje?: GLTF; entorno?: GLTF } = {}, turno = { personaje: 0, entorno: 0 };
let mezcla: THREE.AnimationMixer | undefined, accion: THREE.AnimationAction | undefined;
const triangulos = (o?: THREE.Object3D) => { let n = 0; o?.traverse(x => { if (x instanceof THREE.Mesh) n += (x.geometry.index?.count ?? x.geometry.attributes.position.count) / 3; }); return Math.round(n); };

function anima(clip: string) {
  const c = puesto.personaje?.animations.find(x => x.name === clip); if (!c || !mezcla) return;
  const nueva = mezcla.clipAction(c); if (nueva === accion) return;
  nueva.reset().play(); if (accion) nueva.crossFadeFrom(accion, .18, false); accion = nueva;
}
async function pon(tipo: 'personaje' | 'entorno', url: string | undefined) {
  const mio = ++turno[tipo];
  if (puesto[tipo]) escena.remove(puesto[tipo]!.scene); puesto[tipo] = undefined;
  if (url) {
    const g = await cargador.loadAsync(url); if (mio !== turno[tipo]) return;   // se eligió otro mientras cargaba
    puesto[tipo] = g; escena.add(g.scene);
    g.scene.traverse(o => { if (o instanceof THREE.Mesh) { o.castShadow = o.receiveShadow = true; o.frustumCulled = !(o instanceof THREE.SkinnedMesh); } });
    if (tipo === 'personaje') {
      const suyas = g.animations.filter(a => (CARRERAS as readonly string[]).includes(a.name)); if (suyas.length === CARRERAS.length) { const como = rehechas(new Movimientos(clone(g.scene), suyas)); g.animations = g.animations.map(a => como.find(c => c.name === a.name) ?? a); }      // las carreras, como en el combate
      mezcla = new THREE.AnimationMixer(g.scene); accion = undefined;
      const lista = $<HTMLSelectElement>('clip'); lista.replaceChildren(...g.animations.map(a => new Option(a.name.replaceAll('_', ' '), a.name)));
      const pedido = new URLSearchParams(location.search).get('clip'); lista.value = g.animations.some(a => a.name === pedido) ? pedido! : g.animations[0]?.name ?? ''; anima(lista.value);
    }
  }
  $('datos').textContent = `Personaje: ${triangulos(puesto.personaje?.scene).toLocaleString('es')} triángulos\nEntorno: ${triangulos(puesto.entorno?.scene).toLocaleString('es')} triángulos`;
}
for (const [tipo, archivos] of [['personaje', personajes], ['entorno', entornos]] as const) {
  const lista = $<HTMLSelectElement>(tipo), claves = Object.keys(archivos), pedido = new URLSearchParams(location.search).get(tipo) ?? (tipo === 'entorno' ? 'ocaso' : 'guerrero');
  lista.replaceChildren(...claves.map(k => new Option(nombre(k), k)), new Option(claves.length ? 'Ninguno' : 'Aún no hay ninguno', ''));
  lista.value = claves.find(k => nombre(k) === pedido) ?? claves[0] ?? ''; lista.onchange = () => void pon(tipo, archivos[lista.value]); void pon(tipo, archivos[lista.value]);
}
$<HTMLSelectElement>('clip').onchange = e => anima((e.target as HTMLSelectElement).value);
const mide = () => { pintor.setSize(innerWidth, innerHeight); camara.aspect = innerWidth / innerHeight; camara.updateProjectionMatrix(); }; addEventListener('resize', mide); mide();
const reloj = new THREE.Timer();
pintor.setAnimationLoop(t => { reloj.update(t); const dt = Math.min(reloj.getDelta(), .05); mezcla?.update(dt * Number($<HTMLSelectElement>('ritmo').value)); control.update(dt); pintor.render(escena, camara); });
Object.assign(window, { visor: { escena, control, puesto, anima, mezcla: () => mezcla } });
