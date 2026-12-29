// Los movimientos de un estilo, sueltos, para llevarlos a otro motor: npm run movimientos -- capitana [lanza]   ->   ../salida/movimientos/capitana_lanza.glb
// Solo el esqueleto del personaje, con los nombres del maniquí de Unreal, y sus animaciones a 60 fotogramas por segundo: reposo, guardia, carreras con el arma a cuestas y golpes.
// «sh taller.sh movimientos» lo hace y además lo pasa a .fbx. La inercia de los músculos, la torsión y la tela se calculan en el juego y no van aquí.
import { mkdirSync, readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { Document, NodeIO } from '@gltf-transform/core';
import { ATAQUES, enCurva } from '../src/combate/reglas.ts';
import { DATOS, ESTILOS, esEstilo, PREFIJO } from '../src/combate/estilos.ts';
import { deEstilo } from '../src/combate/estilos/posturas.ts';
import { Movimientos } from '../src/combate/cuerpo.ts';
import { CARRERAS, lleva, rehechas } from '../src/combate/estilos/carrera.ts';
import { delCreador } from './heroes.mjs';

const [nombre, pide] = process.argv.slice(2); if (!nombre) { console.error('Falta el nombre: npm run movimientos -- capitana lanza'); process.exit(1); }
const salida = resolve(import.meta.dirname, '../../salida'), ficha = JSON.parse(readFileSync(resolve(salida, `web/${nombre}.json`), 'utf8')), estilo = pide ?? ficha.estilo ?? ESTILOS.find(e => DATOS[e].armas.includes(ficha.arma)) ?? 'espada';
if (!esEstilo(estilo)) { console.error(`No hay estilo «${estilo}». Hay: ${ESTILOS.join(', ')}`); process.exit(1); }
const { scene, clips } = await delCreador(nombre), { clips: suyos } = deEstilo(estilo, scene, clips), P = PREFIJO[estilo], mias = new RegExp(`^(${P[0].toUpperCase() + P.slice(1)}_|Sword_Idle$|Sword_Block$)`), porte = suyos.find(c => /^Porte/.test(c.name));
const lista = [...suyos.filter(c => mias.test(c.name)), ...rehechas(new Movimientos(scene, clips.filter(c => CARRERAS.includes(c.name)))).map(c => lleva(c, porte))];
const doc = new Document(), bufer = doc.createBuffer(), escena = doc.createScene(nombre), nudos = new Map();
const copia = (o, padre) => { const n = doc.createNode(o.name).setTranslation(o.position.toArray()).setRotation(o.quaternion.toArray()).setScale(o.scale.toArray()); nudos.set(o.name, n); padre.addChild(n); for (const h of o.children) if (!h.isMesh) copia(h, n); };
const raiz = scene.getObjectByName('pelvis'); let alto = raiz; while (alto.parent && alto.parent !== scene && alto.parent.type !== 'Scene') alto = alto.parent; copia(alto, escena);
const huesos = []; scene.getObjectByName(alto.name).traverse(o => { if (o.isBone && nudos.has(o.name)) huesos.push(nudos.get(o.name)); }); const piel = doc.createSkin('esqueleto'); huesos.forEach(h => piel.addJoint(h));
const dato = (tipo, a) => doc.createAccessor().setType(tipo).setArray(a instanceof Float32Array ? a : Float32Array.from(a)).setBuffer(bufer);
// Un triángulo mínimo atado a la cadera: sin una malla, los motores no reconocen el esqueleto
const malla = doc.createMesh('ancla').addPrimitive(doc.createPrimitive().setAttribute('POSITION', dato('VEC3', [0, 0, 0, .001, 0, 0, 0, .001, 0])).setAttribute('JOINTS_0', doc.createAccessor().setType('VEC4').setArray(new Uint8Array(12)).setBuffer(bufer)).setAttribute('WEIGHTS_0', dato('VEC4', [1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0]))); escena.addChild(doc.createNode('ancla').setMesh(malla).setSkin(piel));
for (const c of lista) {
  const a = Object.values(ATAQUES).find(a => a.clip === c.name), x = doc.createAnimation(c.name), n = Math.max(1, Math.round((a ? a.fin : c.duration) * 60)), T = dato('SCALAR', Array.from({ length: n + 1 }, (_, i) => i / 60));
  for (const t of c.tracks) {
    const i = t.name.lastIndexOf('.'), nudo = nudos.get(t.name.slice(0, i)), q = t.name.endsWith('quaternion'); if (!nudo || !q && !t.name.endsWith('position')) continue;
    const I = t.createInterpolant(), k = q ? 4 : 3, v = new Float32Array((n + 1) * k); for (let f = 0; f <= n; f++) v.set(I.evaluate(Math.min(c.duration, a ? enCurva(a.curva, f / 60) : f / 60)), f * k);      // con el compás del golpe: carga lenta, tajo seco y remate sostenido
    const s = doc.createAnimationSampler().setInput(T).setOutput(dato(q ? 'VEC4' : 'VEC3', v)); x.addSampler(s).addChannel(doc.createAnimationChannel().setTargetNode(nudo).setTargetPath(q ? 'rotation' : 'translation').setSampler(s));
  }
}
mkdirSync(resolve(salida, 'movimientos'), { recursive: true }); const a = resolve(salida, `movimientos/${nombre}_${estilo}.glb`); await new NodeIO().write(a, doc);
console.log(`MOVIMIENTOS ${nombre}, ${DATOS[estilo].titulo.toLowerCase()}: ${lista.length} animaciones y ${huesos.length} huesos\n  ${a}`);
