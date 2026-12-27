// Inspección de la arena con el mismo acabado que durante el combate.
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { Escenario } from './combate/escena';

const mundo = new Escenario();
await mundo.abre();
mundo.sigue(0,0,1);
const { camara, pintor } = mundo;
const control = new OrbitControls(camara, pintor.domElement);
control.enablePan = false;
control.minDistance = 2;
control.maxDistance = 60;
control.maxPolarAngle = Math.PI/2;
function vista(arriba: boolean) {
  control.maxPolarAngle = Math.PI/2;
  control.target.set(0, arriba ? 0 : 3.38, 0);
  camara.position.set(0, arriba ? 53 : 3.85, arriba ? 13 : 13.2);
  control.update();
}
control.addEventListener('change', () => {
  // Al alejarse, se pasa por encima de los dinteles en lugar de atravesarlos.
  const d = control.getDistance();
  const limite = Math.PI/2 - Math.min(.86, Math.max(0, (d-16)*.103));
  control.maxPolarAngle = limite;
  if (control.getPolarAngle() > limite + .0001) control.update();
});
let oleada = location.hash === '#noche' ? 5 : 1;
mundo.ambiente.u.ocaso.value = oleada - 1;
mundo.ambiente.avanza(0, oleada);
const reloj = new THREE.Timer();
pintor.setAnimationLoop(t => {
  reloj.update(t);
  mundo.ambiente.avanza(Math.max(0,Math.min(.08,reloj.getDelta())),oleada);
  mundo.pinta();
});
addEventListener('keydown', e => {
  if(e.code==='KeyO') oleada=oleada%5+1;
  if (e.code === 'Digit1' || e.code === 'Digit2') vista(e.code === 'Digit2');
});
vista(location.hash === '#arriba');
document.querySelector('p')?.remove();

if (import.meta.env.DEV) Object.assign(window, { plaza: {mundo,control,vista,
  fase(n:number){oleada=n;mundo.ambiente.u.ocaso.value=n-1;mundo.ambiente.avanza(0,n);}
} });
