// Inspección de la arena con el mismo acabado que durante el combate.
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { Escenario } from './combate/escena';

const mundo = new Escenario();
await mundo.abre();
mundo.sigue(0,0,1);
const { camara, pintor } = mundo;
const control = new OrbitControls(camara, pintor.domElement);
control.enablePan = false;
control.minDistance = 2;
control.maxDistance = 43;
control.maxPolarAngle = Math.PI/2;
function vista(arriba: boolean) {
  control.target.set(0, arriba ? 0 : 1.9, 0);
  camara.position.set(0, arriba ? 39 : 1.9, arriba ? 7 : 8);
  control.update();
}
control.addEventListener('change', () => mundo.pinta());
addEventListener('resize', () => mundo.pinta());
addEventListener('keydown', e => {
  if (e.code === 'Digit1' || e.code === 'Digit2') vista(e.code === 'Digit2');
});
vista(location.hash === '#arriba');
document.querySelector('p')?.remove();
