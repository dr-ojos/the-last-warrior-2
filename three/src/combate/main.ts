// El combate: une las reglas (paso fijo de 1/120 s) con lo que se ve y se oye.
import * as THREE from 'three';
import { COLORES, Efectos } from './efectos';
import { Escenario } from './escena';
import type { Reflector } from 'three/addons/objects/Reflector.js';
import { CAPA_AIRE } from './impetu';
import { Taller, type Figura } from './figura';
import { Interfaz } from './interfaz';
import { Mando } from './mando';
import { ATAQUES, FICHAS, OLEADAS, Partida, type Luchador, type Orden, type Suceso } from './reglas';
import { CamaraSenda, RUMBO } from './camara-senda';
import { Travesia, tramo, type Etapa } from './travesia';
import { Sonido } from './sonido';
import { DT, RelojDeCombate } from './reloj';

const simulacion = new RelojDeCombate(), $ = (id: string) => document.getElementById(id)!;
const mundo = new Escenario(), ui = new Interfaz(), sonido = new Sonido(), mando = new Mando(mundo.pintor.domElement);
const aventura = new URLSearchParams(location.search).get('modo') === 'senda';
function partida() {
  const semilla = Date.now() & 0xffff;
  return aventura ? new Travesia(semilla) : new Partida(semilla);
}
let camino: ((p:Travesia)=>void) | undefined;
let etapa: Etapa | undefined;
let p = partida(), figuras = new Map<number, Figura>(), jugando = false, pausado = false, fin = 0, efectos: Efectos, taller: Taller, reserva: Figura[] = [];
const luzSuelo = new THREE.Color();
/** cuánto se inclina hacia arriba el estallido de cada golpe del cuerpo */
const SUBE: Record<string, number> = { puno3: .9, dragon: 2.2, pie1: .25, barrido: .35 };

const lado = (l: { x: number; z: number }) => { const c = mundo.giro, dx = l.x - p.yo.x, dz = l.z - p.yo.z; return (-Math.cos(c) * dx + Math.sin(c) * dz) / 5; };
// Repartir la creación y las dos variantes del material entre dibujos del
// descanso. Las figuras del precalentamiento conservan los programas WebGL,
// pero Three también tiene que preparar los uniformes de cada copia nueva.
const siguientes: { figura: Figura; fase: 'desvanecer' | 'opaco' | 'lista' }[] = [];
function preparaRival() {
  const previo = siguientes.at(-1);
  if (previo && previo.fase !== 'lista') {
    const f = previo.figura, desvanece = previo.fase === 'desvanecer';
    if (desvanece) f.deshace(true);
    mundo.pintor.compile(f.raiz, mundo.camara, mundo.escena);
    // Puede empezar la oleada incluso si el descanso se interrumpe aquí.
    if (desvanece) f.deshace(false);
    previo.fase = desvanece ? 'opaco' : 'lista';
    return;
  }
  const tipo = OLEADAS[p.oleada]?.[siguientes.length];
  if (!tipo) return;
  const f = taller.crea(tipo);
  for (const s of f.raiz.esqueletos) {
    s.computeBoneTexture();
    mundo.pintor.initTexture(s.boneTexture!);
  }
  siguientes.push({ figura: f, fase: 'desvanecer' });
}

function figura(l: Luchador) {
  let f = figuras.get(l.id);
  if (!f) {
    const i = siguientes.findIndex(r => r.figura.tipo === l.tipo);
    f = i < 0 ? taller.crea(l.tipo) : siguientes.splice(i, 1)[0].figura;
    figuras.set(l.id, f);
    mundo.escena.add(f.raiz);
    f.sigue(l, 0, false);
  }
  return f;
}
function deCamino() { return p instanceof Travesia && p.etapa !== 'arena'; }
let vista: CamaraSenda | undefined;
addEventListener('wheel', e => {
  if (!mando.activo || !deCamino() || e.ctrlKey) return;
  e.preventDefault();
  vista?.acerca(e.deltaY * (e.deltaMode === 1 ? 16 : e.deltaMode === 2 ? innerHeight : 1));
}, {passive:false});
function posicionInicial() {
  if (!(p instanceof Travesia)) return;
  vista = new CamaraSenda();
  mundo.giro = RUMBO;
  mundo.alto = .105;
  mundo.cota = tramo(p.yo.z).y;
  mundo.sigue(p.yo.x,p.yo.z,1,undefined,vista.paso(0,false));
  figura(p.yo).raiz.position.y = mundo.cota;
  etapa = undefined;
}
function sigueViaje(v: Travesia) {
  if (jugando && etapa !== v.etapa) {
    etapa = v.etapa;
    if (etapa === 'puente') ui.anuncia('Calzada del Abismo','Avanza a la derecha siguiendo los braseros',2.6);
    if (etapa === 'duelo') { ui.anuncia('El centinela','Derrota al guardián del paso'); sonido.suena('aviso',.62,0,.68); }
    if (etapa === 'puerta') { ui.anuncia('La puerta se abre','Cruza el desfiladero'); sonido.suena('caida',.73,0,.57); mundo.sacude(.52); }
    if (etapa === 'arena') { ui.anuncia('Plaza del Ocaso','Vida y aguante recuperados',1.15); sonido.suena('aviso',.44); }
  }
  if (etapa && etapa !== 'arena') {
    const objetivo = etapa==='duelo' ? 'Derrota al centinela' : etapa==='puente' ? 'Alcanza el patio' : 'Entra en la plaza';
    const distancia = Math.max(0, Math.ceil(v.yo.z-(etapa==='puente'?112:14)));
    $('oleada').textContent = etapa==='duelo' ? objetivo : objetivo+'  ·  '+distancia+' m';
  }
}
function cotaSuelo(z: number) { return deCamino() ? tramo(z).y : 0; }
function cuenta(s: Suceso) {
  const de = 'de' in s ? p.buscar(s.de) : undefined, f = de && figura(de);
  switch (s.tipo) {
    case 'corte': {
      if (!de?.ataque || !de.nombreAtaque) break; const i = de.ataque.golpes.findIndex(g => de.tClip <= g.hasta), caminos = taller.caminos.get(de.nombreAtaque)!;
      if (de.nombreAtaque !== 'punetazo') efectos.corte(de, caminos[i < 0 ? caminos.length - 1 : i], s.fuerte, COLORES[de.tipo]); if (s.fuerte && de !== p.yo) efectos.polvo(de.x, de.z);
      const cuerpo = !!de.ataque.golpes[0].con; if (de.nombreAtaque === 'barrido' && !mundo.ambiente.contacto(de.x, de.z, 1.1)) efectos.polvo(de.x, de.z, 14, cotaSuelo(de.z));
      sonido.suena(s.fuerte ? 'corteFuerte' : 'corte', de === p.yo ? .55 : .4, lado(de), cuerpo ? .8 : 1); break;
    }
    case 'aviso': if (s.rojo) { sonido.suena('aviso', .7, lado(de!), .55); sonido.suena('parada', .35, lado(de!), .6); break; } f!.aviso = 1; sonido.suena('aviso', .28, lado(de!)); break;
    case 'golpe': {
      const a = p.buscar(s.a)!, y = 1.2 * FICHAS[a.tipo].escala, dir = Math.atan2(a.x - de!.x, a.z - de!.z), mio = a === p.yo; figura(a).destello = 1; figura(a).cuerpo.sacude(dir, s.fuerte || s.critico ? 1.15 : .75);
      const con = de?.ataque?.golpes[0].con, fuerte = s.fuerte || s.critico;
      if (con) efectos.impactoSeco(s.x, cotaSuelo(s.z) + (de!.nombreAtaque === 'barrido' ? .3 : con.startsWith('pie') && de!.nombreAtaque !== 'pie1' ? 1.35 : 1.25) * FICHAS[a.tipo].escala, s.z, dir, fuerte, COLORES[de!.tipo], SUBE[de!.nombreAtaque!]); else efectos.impacto(s.x, y, s.z, dir, fuerte, false);
      if (s.fuerte || s.critico || de?.nombreAtaque?.startsWith('fuerte'))
        mundo.ambiente.impacto(s.x,s.z,true,de === p.yo);
      ui.cifra(a.x, y + .55, a.z, String(s.dano), mio ? 'mia' : s.critico ? 'critica' : ''); mundo.sacude((mio ? .55 : s.fuerte || s.critico ? .5 : .22) * (con ? efectos.lejos : 1), dir); sonido.suena(fuerte ? 'golpeFuerte' : 'golpe', .75, lado(a), con ? .84 : 1); if (mio) ui.herida(); break;
    }
    case 'bloqueo': { const a = p.buscar(s.a)!; f!.cuerpo.sacude(Math.atan2(de!.x - a.x, de!.z - a.z), .55); figura(a).cuerpo.sacude(Math.atan2(a.x - de!.x, a.z - de!.z), .35); } efectos.impacto(s.x, 1.35, s.z, Math.random() * 6.28, false, true); mundo.sacude(.2); sonido.suena('choque', .6, lado(de!)); break;
    case 'parada': mundo.ambiente.impacto(s.x,s.z,false,true); { const a = p.buscar(s.a)!; figura(a).cuerpo.sacude(Math.atan2(a.x - de!.x, a.z - de!.z), 1.2); f!.cuerpo.sacude(Math.atan2(de!.x - a.x, de!.z - a.z), .3); } efectos.impacto(s.x, 1.4, s.z, Math.random() * 6.28, true, true); mundo.sacude(.5); sonido.suena('parada', .85); ui.cifra(de!.x, 2.1, de!.z, 'Parada', 'parada'); break;
    case 'rendido': figura(de!).aviso = 0; f!.cuerpo.sacude(de!.giro + Math.PI, 1.3); efectos.impacto(de!.x, 1.3 * FICHAS[de!.tipo].escala, de!.z, de!.giro, true, true); efectos.polvo(de!.x, de!.z, 8); mundo.sacude(.6, de!.giro + Math.PI); sonido.suena('parada', .9, lado(de!)); sonido.suena('caida', .3, lado(de!)); break;
    case 'remate': {
      const a = p.buscar(s.a)!, fin = s.n === 2, y = (fin ? 1 : .85) * FICHAS[a.tipo].escala, dir = p.remate?.dir ?? de!.giro; figura(a).destello = 1; if (!fin) figura(a).cuerpo.sacude(dir, 1.6);
      efectos.impacto(s.x, y, s.z, dir + (fin ? 0 : 1.1), true, false); efectos.impacto(s.x, y + .1, s.z, dir, fin, true); if (fin) { mundo.ambiente.impacto(s.x, s.z, true, true); ui.cifra(a.x, y + .9, a.z, String(s.dano), 'critica'); }
      mundo.sacude(fin ? .75 : .35, dir); sonido.suena('golpeFuerte', fin ? 1 : .7); if (fin) sonido.suena('parada', .4); break;
    }
    case 'abierto': ui.cifra(de!.x, 2.2 * FICHAS[de!.tipo].escala, de!.z, 'Abierto', 'critica'); sonido.suena('choque', .4, lado(de!), .8); break;
    case 'salta': efectos.polvo(de!.x, de!.z, 7, cotaSuelo(de!.z)); sonido.suena('corteFuerte', .3, 0, .8); break;
    case 'cae': f!.cuerpo.sacude(de!.giro, .5); mundo.sacude(.2); if (de!.ataque?.brinco && !mundo.ambiente.contacto(de!.x, de!.z, 1.1)) efectos.polvo(de!.x, de!.z, 7, cotaSuelo(de!.z)); break;                // el estruendo lo pone la hoja al dar en el suelo
    case 'suelo': {
      const c = COLORES[de!.tipo], cerca = Math.max(.25, 1 - Math.hypot(s.x - p.yo.x, s.z - p.yo.z) / 14);
      const mojado = !deCamino() && mundo.ambiente.tajoSuelo(s.x, s.z, s.dir, s.fuerza, luzSuelo.set(c.cuerpo)); if (!deCamino() && s.fuerza > .8) mundo.losas.rompe(s.x, s.z, s.dir, s.fuerza); efectos.suelo(s.x, s.z, s.dir, s.fuerza, c, mojado, cotaSuelo(s.z));
      mundo.sacude(.42 * s.fuerza * cerca, s.dir); sonido.suena('caida', .5 * s.fuerza * cerca, lado(s), 1.12 - .2 * s.fuerza); if (s.fuerza < .8) sonido.suena('choque', .25 * cerca, lado(s), .7); break;
    }
    case 'esquiva': if (de === p.yo) ui.cifra(de.x, 1.7, de.z, 'Esquivado', 'parada'); break;
    case 'rueda': if(deCamino() || !mundo.ambiente.contacto(de!.x,de!.z,1.1)) efectos.polvo(de!.x, de!.z, 6, cotaSuelo(de!.z)); sonido.suena('corte', .22); break;
    case 'muerte': efectos.impacto(de!.x, 1.1, de!.z, de!.giro + Math.PI, true, false); sonido.suena('caida', .35, lado(de!)); efectos.polvo(de!.x, de!.z, 8); break;
    case 'furia': ui.cifra(de!.x, 2.35 * FICHAS[de!.tipo].escala, de!.z, 'La máscara despierta', 'critica'); efectos.polvo(de!.x, de!.z, 14); mundo.sacude(.45); sonido.suena('aviso', .7, lado(de!), .5); sonido.suena('caida', .35, lado(de!), .6); break;
    case 'cansado': ui.cansancio(); break;
    case 'oleada': { const n = p.vivos(), jefe = n.map(r => FICHAS[r.tipo]).find(f => f.jefe); ui.anuncia(jefe ? jefe.nombre : `Oleada ${s.numero}`, jefe ? jefe.jefe : n.length === 1 ? 'Un rival' : `${n.length} rivales`); break; }
    case 'victoria': fin = 1.2; break;
    case 'derrota': fin = 2.2; break;
  }
}
function suelta() { mando.limpia(); mando.activo = false; if (document.pointerLockElement) document.exitPointerLock(); }
function atrapa() { void Promise.resolve(mundo.pintor.domElement.requestPointerLock?.()).catch(() => {}); }
function empieza() {
  for (const { figura } of siguientes) figura.suelta();
  siguientes.length = 0;
  mundo.ambiente.limpia(); mundo.losas.limpia();
  // Conservar los materiales del menú igual que los de los rivales de prueba.
  // Al reiniciar, la katana puede tardar varios fotogramas en entrar en el reflejo.
  const menu = figuras.get(p.yo.id);
  if (menu && reserva.includes(menu)) {
    menu.raiz.removeFromParent();
    menu.raiz.esqueletos.forEach(s => s.dispose());
    figuras.delete(p.yo.id);
  }
  figuras.forEach(f => f.suelta()); figuras = new Map(); ui.limpia(); efectos.limpia(); p = partida(); fin = 0; simulacion.reinicia(); mundo.giro = Math.PI; mundo.alto = .105; jugando = true; pausado = false; mando.limpia(); mando.activo = true; sonido.enciende(); ui.pantalla(); posicionInicial(); atrapa();
}
function pausa(si: boolean) { if (!jugando || fin > 0 || p.fase === 'derrota' || p.fase === 'victoria' || pausado === si) return; pausado = si; if (si) { suelta(); ui.pantalla('pausa'); $('sigue').focus(); } else { ui.pantalla(); mando.activo = true; atrapa(); } }

// La mirada y las estelas consumen los valores inmediatamente. Evitar crear
// matrices, listas de candidatos y vectores por luchador en cada dibujo.
const mirada = new THREE.Vector3(), marcoGolpe = new THREE.Matrix4();
function cara(l: Luchador) {
  return mirada.set(l.x, 1.5 * FICHAS[l.tipo].escala, l.z);
}
function objetivoDeMirada() {
  let foco = p.fijado !== undefined ? p.buscar(p.fijado) : undefined;
  if (foco) return foco;
  let cerca = 7;
  for (const r of p.rivales) {
    if (r.estado === 'muerto') continue;
    const distancia = Math.hypot(r.x - p.yo.x, r.z - p.yo.z);
    if (distancia < cerca) { foco = r; cerca = distancia; }
  }
  return foco;
}
function marco(l: Luchador) {
  const f = figuras.get(l.id);
  if (!f) return;
  f.raiz.updateWorldMatrix(true, false);
  if (l.ataque?.golpes[0].con?.startsWith('pie')) return f.raiz.matrixWorld; // la pierna no se inclina con el pecho
  return marcoGolpe.multiplyMatrices(f.raiz.matrixWorld, f.cuerpo.marco);
}

/** adelanta el juego `dt` segundos reales; `orden` sustituye al teclado en las pruebas */
function avanza(dt: number, orden?: Orden) {
  const antes = p.tiempo;
  if (jugando && !pausado) {
    const n = simulacion.pasos(dt);
    if (n) { const o = orden ?? mando.lee(mundo.giro, n * DT); if (!deCamino()) { mundo.giro += mando.giraX; mundo.alto += mando.giraY; } mando.giraX = mando.giraY = 0; for (let i = 0; i < n; i++) { p.paso(DT, o); o.ligero = o.fuerte = o.puno = o.pie = o.tecnica = o.esquivar = o.fijar = false; for (const s of p.recoge()) cuenta(s); } }
    if (fin > 0 && (fin -= dt) <= 0) { jugando = false; suelta(); ui.fin(p.fase === 'victoria', p); if (deCamino()) $('fin-texto').textContent='El centinela todavía guarda el paso.'; }
  }
  const quieto = p.pausa > 0 || pausado, suave = quieto ? 0 : jugando ? dt * p.compas : dt; if (!jugando) p.yo.tClip += dt;
  mundo.ambiente.avanza(pausado ? 0 : dt, p.oleada); if (!pausado) mundo.losas.avanza(dt);
  if (jugando && !quieto && !deCamino()) {
    const brinco = p.yo.ataque?.brinco; if (p.yo.y < .1 && !(brinco && p.yo.tClip > brinco[0] && p.yo.tClip < brinco[1])) mundo.ambiente.sigue(p.yo);
    for (const rival of p.rivales) mundo.ambiente.sigue(rival);
  }
  const foco = objetivoDeMirada(), paso = quieto ? dt * .001 : suave;
  figura(p.yo).sigue(p.yo, paso, quieto, foco && cara(foco));
  const jugador = p.yo.estado === 'muerto' ? undefined : cara(p.yo);
  for (const l of p.rivales) figura(l).sigue(l, paso, quieto, jugador);
  if (p instanceof Travesia) {
    mundo.cota=p.etapa==='arena'?0:tramo(p.yo.z).y;
    figura(p.yo).raiz.position.y=p.yo.y+mundo.cota;
  }
  if (!pausado) for (const f of figuras.values()) f.destello = Math.max(0, f.destello - Math.max(0, dt - suave) * 9);      // el destello no espera a la pausa
  for (const [id, f] of figuras) if (!p.buscar(id)) { f.suelta(); figuras.delete(id); }
  if (!aventura && !jugando && !pausado && p.fase === 'descanso') mundo.giro += dt * .08;
  efectos.lejos = THREE.MathUtils.clamp((mundo.camara.position.distanceTo(figura(p.yo).raiz.position) / 6.5) ** .42, 1, 1.9); efectos.impetu.ojo.copy(mundo.camara.position); efectos.impetu.cota = cotaSuelo(p.yo.z);
  if (p.yo.ataque?.golpes[0].con && jugando && !quieto) { const m = marco(p.yo), c = taller.caminos.get(p.yo.nombreAtaque!)?.[0]; if (m && c) efectos.arde(p.yo, c, m, p.tiempo - antes, COLORES.guerrero); }
  efectos.paso(pausado ? 0 : dt, jugando ? p.tiempo - antes : pausado ? 0 : dt, marco);
  const r = p.fijado !== undefined ? p.buscar(p.fijado) : undefined; mundo.sube = p.yo.y;
  if (!pausado) {
    const alta = vista?.paso(dt,!deCamino(),p.yo.x,p.yo.z);
    if (alta) mundo.giro += alta.giro;
    const objetivo = r && !deCamino() ? { x:r.x, z:r.z, alto:FICHAS[r.tipo].escala } : undefined;
    mundo.sigue(p.yo.x, p.yo.z, dt, objetivo, alta);
    if (!alta?.peso) mundo.remata(p.remate && { x: p.remate.el[2] * .7 + p.yo.x * .3, z: p.remate.el[3] * .7 + p.yo.z * .3, dir: p.remate.dir }, dt);
  }
  if (p instanceof Travesia) camino!(p);
  mundo.camara.updateMatrixWorld(); ui.paso(p, figuras, mundo.camara, dt);
  if (p instanceof Travesia) sigueViaje(p);
  mundo.pinta();
  if (!deCamino() && jugando && !pausado && p.fase === 'descanso' && p.pausa <= 0) preparaRival();
}

try {
  const [, t, mapa] = await Promise.all([mundo.abre(), Taller.abre(), new THREE.TextureLoader().loadAsync(`${import.meta.env.BASE_URL}efectos/estela-acero.jpg`)]); taller = t; efectos = new Efectos(mapa); mundo.escena.add(efectos.grupo); mundo.camara.layers.enable(CAPA_AIRE);
  const menu = figura(p.yo);
  if (aventura) {
    camino = await (await import('./calzadas')).calzada(mundo);
    document.body.classList.add('aventura');
    document.title = 'Calzada del Abismo · The Last Warrior 2';
    $('inicio').querySelector('h1')!.innerHTML='Calzada del<br>Abismo';
    $('inicio').querySelector('p')!.textContent='Cruza el puente, vence al centinela y llega a la Plaza del Ocaso. Allí te esperan seis oleadas.';
    $('inicio').querySelector('dl')!.innerHTML = `
      <dt>W A S D</dt><dd>D hacia la arena · W y S en los cruces · Mayús para correr</dd>
      <dt>Rueda</dt><dd>Acercar o alejar la vista de la calzada</dd>
      <dt>Clic o K</dt><dd>Tajo rápido · Clic derecho o L para golpe fuerte</dd>
      <dt>Tab</dt><dd>Fijar al centinela</dd>
      <dt>Espacio / E</dt><dd>Esquivar / Guardia</dd>`;
    $('luchar').textContent='Iniciar recorrido';
    $('otra').textContent='Reiniciar recorrido';
    $('alternar').textContent='Coliseo de prueba';
    $('alternar').setAttribute('href','./combate.html');
  }
  mundo.ambiente.alCaer = (x, z) => { efectos.polvo(x, z, 12); mundo.sacude(.16); sonido.suena('caida', .22, lado({ x, z }), .85); };
  // Incluir la hoja completa al compilar ambas cámaras, incluso en pantallas estrechas.
  const visibles: THREE.Object3D[] = [];
  menu.espada.traverse(o => {
    if (o.frustumCulled) { visibles.push(o); o.frustumCulled = false; }
  });
  // El reflejo copia las capas de la cámara. Las ondas se calculan sobre la pantalla y saldrían desplazadas en los charcos.
  mundo.escena.traverse(o => { if ((o as Reflector).isReflector) (o as Reflector).getReflectionCamera(mundo.camara).layers.disable(CAPA_AIRE); });
  // se preparan ya los rivales y los efectos, para que el primer golpe no dé un tirón
  const previas = (['recluta', 'campeon', 'kitsune'] as const).map(k => taller.crea(k)); previas.forEach(f => mundo.escena.add(f.raiz)); efectos.grupo.children.forEach(o => { o.visible = true; }); mundo.sigue(0, 4, 1); posicionInicial(); await mundo.pintor.compileAsync(mundo.escena, mundo.camara); mundo.pinta();
  // El shinobi y Kitsune tienen contornos y materiales distintos al desvanecerse.
  // Mantener también un shinobi opaco durante esta segunda pasada.
  for (const f of previas) if (f.tipo !== 'campeon') f.deshace(true);
  mundo.deshace(true);
  await mundo.pintor.compileAsync(mundo.escena, mundo.camara);
  mundo.pinta();
  mundo.deshace(false);
  previas.forEach(f => f.raiz.removeFromParent());
  reserva = [...previas, menu];
  efectos.grupo.children.slice(0, 16).forEach(o => { o.visible = false; });
  for (const o of visibles) o.frustumCulled = true;
  $('carga').remove(); ui.pantalla('inicio'); $('luchar').focus();
} catch (e) { $('carga').textContent = 'No se pudo cargar el combate. Genera los modelos con «sh taller.sh personaje guerrero», «sh taller.sh ocaso», «sh taller.sh arma katana», «sh taller.sh armadura ronin» y «npm run armadura -- ronin», y recarga.'; throw e; }

$('luchar').onclick = $('otra').onclick = empieza; $('sigue').onclick = () => pausa(false); $('reinicia').onclick = empieza;
const pintaSonido = () => { $('sonido').textContent = sonido.callado ? 'Sonido: no' : 'Sonido: sí'; }; $('sonido').onclick = () => { sonido.alterna(); pintaSonido(); }; pintaSonido();
addEventListener('keydown', e => {
  if (e.repeat) return; if (e.code === 'KeyN') { sonido.alterna(); pintaSonido(); } if (e.code === 'KeyP') pausa(!pausado); if (e.code === 'Escape') pausa(true);
});
document.addEventListener('pointerlockchange', () => { if (!document.pointerLockElement && mando.activo) pausa(true); }); addEventListener('blur', () => pausa(true));
let manual = false;
// En pausa, conservar la última imagen. Al cambiar el tamaño se borra el lienzo.
const repintaPausa = () => { if (pausado && !manual) mundo.pinta(); };
addEventListener('resize', repintaPausa);
mundo.pintor.domElement.addEventListener('webglcontextrestored', repintaPausa);
const reloj = new THREE.Timer();
mundo.pintor.setAnimationLoop(t => {
  // Tras compilar la escena, la marca del primer frame puede ser anterior al reloj.
  reloj.update(t);
  if (!manual && !pausado) avanza(THREE.MathUtils.clamp(reloj.getDelta(), 0, .05));
});
if (import.meta.env.DEV) Object.assign(window, { combate: { get p() { return p; }, get figuras() { return figuras; }, get reserva() { return reserva; }, mundo, taller, ATAQUES, estudio: async () => (await import("./estudio")).estudio((window as unknown as { combate: unknown }).combate), empieza, avanza, manual: (si: boolean) => { manual = si; } } });
