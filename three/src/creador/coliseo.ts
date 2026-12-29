// El coliseo simple de prueba: losas en anillos, columnas y un atardecer despejado. Sale de «sh taller.sh arena coliseo».
import * as THREE from 'three';
import type { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import url from '../../../salida/web/coliseo.glb?url';

/** hasta dónde se puede andar, en metros desde el centro */
export const LIMITE = 12;
export async function coliseo(escena: THREE.Scene, pintor: THREE.WebGLRenderer, cargador: GLTFLoader) {
  const niebla = new THREE.Color('#c98f78'); escena.fog = new THREE.Fog(niebla, 26, 120);
  const cielo = new THREE.Mesh(new THREE.SphereGeometry(300, 32, 20), new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, fog: false, uniforms: { bajo: { value: niebla }, medio: { value: new THREE.Color('#7f6a86') }, alto: { value: new THREE.Color('#2c3a5c') } },
    vertexShader: 'varying vec3 vD; void main() { vD = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }',
    fragmentShader: 'uniform vec3 bajo, medio, alto; varying vec3 vD; void main() { float h = normalize(vD).y; vec3 c = mix(bajo, medio, smoothstep(.0, .22, h)); c = mix(c, alto, smoothstep(.15, .75, h)); gl_FragColor = vec4(c, 1.);\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}' }));
  const pmrem = new THREE.PMREMGenerator(pintor); escena.environment = pmrem.fromScene(new RoomEnvironment(), .04).texture; escena.environmentIntensity = .42; pmrem.dispose();
  const llano = new THREE.Mesh(new THREE.CircleGeometry(220, 64).rotateX(-Math.PI / 2), new THREE.MeshStandardMaterial({ color: '#6d5a4c', roughness: 1 })); llano.position.y = -.09; llano.receiveShadow = true;
  const sol = new THREE.DirectionalLight('#ffd2a0', 3.6); sol.position.set(9, 13, 11); sol.castShadow = true; sol.shadow.mapSize.set(4096, 4096); sol.shadow.bias = -.0003; sol.shadow.normalBias = .025; Object.assign(sol.shadow.camera, { left: -17, right: 17, top: 17, bottom: -17, near: 1, far: 48 });
  const contra = new THREE.DirectionalLight('#86a4ff', 1.5); contra.position.set(-8, 7, -10); escena.add(cielo, llano, sol, contra, new THREE.HemisphereLight('#b9c4ea', '#5b4537', .9));
  const g = await cargador.loadAsync(url); g.scene.traverse(o => { if (o instanceof THREE.Mesh) o.castShadow = o.receiveShadow = true; }); escena.add(g.scene);
}
