// El combate: une las reglas (paso fijo de 1/120 s) con lo que se ve y se oye.
import * as THREE from 'three';
import { COLORES, Efectos } from './efectos';
import { Escenario } from './escena';
import { Taller, type Figura } from './figura';
import { Interfaz } from './interfaz';
import { Mando } from './mando';
import { ATAQUES, FICHAS, Partida, type Luchador, type Mejora, type Orden, type Suceso } from './reglas';
import { Sonido } from './sonido';

const DT = 1 / 120, $ = (id: string) => document.getElementById(id)!;
const mundo = new Escenario(), ui = new Interfaz(), sonido = new Sonido(), mando = new Mando(mundo.pintor.domElement);
let p = new Partida(Date.now() & 0xffff), figuras = new Map<number, Figura>(), jugando = false, pausado = false, resto = 0, fin = 0, efectos: Efectos, taller: Taller, reserva: Figura[] = [];

const lado = (l: { x: number; z: number }) => { const c = mundo.giro, dx = l.x - p.yo.x, dz = l.z - p.yo.z; return (-Math.cos(c) * dx + Math.sin(c) * dz) / 5; };
function figura(l: Luchador) { let f = figuras.get(l.id); if (!f) { f = taller.crea(l.tipo); figuras.set(l.id, f); mundo.escena.add(f.raiz); f.sigue(l, 0, false); } return f; }
function cuenta(s: Suceso) {
  const de = 'de' in s ? p.buscar(s.de) : undefined, f = de && figura(de);
  switch (s.tipo) {
    case 'corte': {
      if (!de?.ataque || !de.nombreAtaque) break; const i = de.ataque.golpes.findIndex(g => de.tClip <= g.hasta), caminos = taller.caminos.get(de.nombreAtaque)!;
      if (de.nombreAtaque !== 'punetazo') efectos.corte(de, caminos[i < 0 ? caminos.length - 1 : i], s.fuerte, COLORES[de.tipo]); if (s.fuerte && de !== p.yo) efectos.polvo(de.x, de.z);
      sonido.suena(s.fuerte ? 'corteFuerte' : 'corte', de === p.yo ? .55 : .4, lado(de)); break;
    }
    case 'aviso': if (s.rojo) { sonido.suena('aviso', .7, lado(de!), .55); sonido.suena('parada', .35, lado(de!), .6); break; } f!.aviso = 1; sonido.suena('aviso', .28, lado(de!)); break;
    case 'golpe': {
      const a = p.buscar(s.a)!, y = 1.2 * FICHAS[a.tipo].escala, dir = Math.atan2(a.x - de!.x, a.z - de!.z), mio = a === p.yo; figura(a).destello = 1; figura(a).cuerpo.sacude(dir, s.fuerte || s.critico ? 1.15 : .75); efectos.impacto(s.x, y, s.z, dir, s.fuerte || s.critico, false);
      if (s.fuerte || s.critico || de?.nombreAtaque?.startsWith('fuerte'))
        mundo.ambiente.impacto(s.x,s.z,true,de === p.yo);
      ui.cifra(a.x, y + .55, a.z, String(s.dano), mio ? 'mia' : s.critico ? 'critica' : ''); mundo.sacude(mio ? .55 : s.fuerte || s.critico ? .5 : .22, dir); sonido.suena(s.fuerte || s.critico ? 'golpeFuerte' : 'golpe', .75, lado(a)); if (mio) { $('herida').classList.remove('ve'); void $('herida').offsetWidth; $('herida').classList.add('ve'); } break;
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
    case 'salta': efectos.polvo(de!.x, de!.z, 7); sonido.suena('corteFuerte', .3, 0, .8); break;
    case 'cae': if (!mundo.ambiente.contacto(de!.x, de!.z, 1.3)) efectos.polvo(de!.x, de!.z, 12); f!.cuerpo.sacude(de!.giro, .5); mundo.sacude(.42); sonido.suena('caida', .45); break;
    case 'esquiva': if (de === p.yo) ui.cifra(de.x, 1.7, de.z, 'Esquivado', 'parada'); break;
    case 'rueda': if(!mundo.ambiente.contacto(de!.x,de!.z,1.1)) efectos.polvo(de!.x, de!.z, 6); sonido.suena('corte', .22); break;
    case 'muerte': efectos.impacto(de!.x, 1.1, de!.z, de!.giro + Math.PI, true, false); sonido.suena('caida', .35, lado(de!)); efectos.polvo(de!.x, de!.z, 8); break;
    case 'cansado': $('estado').classList.remove('falta'); void $('estado').offsetWidth; $('estado').classList.add('falta'); break;
    case 'oleada': { const n = p.vivos(), jefe = n.find(r => r.tipo === 'campeon'); ui.anuncia(jefe ? FICHAS.campeon.nombre : `Oleada ${s.numero}`, jefe ? 'El último de la arena' : n.length === 1 ? 'Un rival' : `${n.length} rivales`); break; }
    case 'mejora': suelta(); ui.ofrece(p, elige); break;
    case 'victoria': fin = 1.2; break;
    case 'derrota': fin = 2.2; break;
  }
}
function suelta() { mando.limpia(); mando.activo = false; if (document.pointerLockElement) document.exitPointerLock(); }
function elige(m: Mejora) { p.elige(m); ui.pantalla(); mando.activo = true; mundo.pintor.domElement.focus(); atrapa(); }
function atrapa() { void Promise.resolve(mundo.pintor.domElement.requestPointerLock?.()).catch(() => {}); }
function empieza() {
  mundo.ambiente.limpia();
  figuras.forEach(f => f.suelta()); figuras = new Map(); ui.limpia(); efectos.limpia(); p = new Partida(Date.now() & 0xffff); fin = 0; resto = 0; mundo.giro = Math.PI; mundo.alto = .105; jugando = true; pausado = false; mando.limpia(); mando.activo = true; sonido.enciende(); ui.pantalla(); atrapa();
}
function pausa(si: boolean) { if (!jugando || p.fase === 'mejora' || fin > 0 || p.fase === 'derrota' || p.fase === 'victoria' || pausado === si) return; pausado = si; if (si) { suelta(); ui.pantalla('pausa'); $('sigue').focus(); } else { ui.pantalla(); mando.activo = true; atrapa(); } }

/** adelanta el juego `dt` segundos reales; `orden` sustituye al teclado en las pruebas */
function avanza(dt: number, orden?: Orden) {
  const antes = p.tiempo;
  if (jugando && !pausado) {
    resto += dt; const n = Math.floor(resto / DT); resto -= n * DT;
    if (n) { const o = orden ?? mando.lee(mundo.giro, n * DT); mundo.giro += mando.giraX; mundo.alto += mando.giraY; mando.giraX = mando.giraY = 0; for (let i = 0; i < n; i++) { p.paso(DT, o); o.ligero = o.fuerte = o.esquivar = o.fijar = false; for (const s of p.recoge()) cuenta(s); } }
    if (fin > 0 && (fin -= dt) <= 0) { jugando = false; suelta(); ui.fin(p.fase === 'victoria', p); }
  }
  const quieto = p.pausa > 0 || pausado, suave = quieto ? 0 : jugando ? dt * p.compas : dt; if (!jugando) p.yo.tClip += dt;
  mundo.ambiente.avanza(pausado ? 0 : dt, p.oleada);
  if (jugando && !quieto) {
    if (p.yo.y < .1) mundo.ambiente.sigue(p.yo);
    for (const rival of p.rivales) mundo.ambiente.sigue(rival);
  }
  const foco = (p.fijado !== undefined ? p.buscar(p.fijado) : undefined) ?? p.vivos().map(r => ({ r, d: Math.hypot(r.x - p.yo.x, r.z - p.yo.z) })).filter(x => x.d < 7).sort((a, b) => a.d - b.d)[0]?.r, cara = (l: Luchador) => new THREE.Vector3(l.x, 1.5 * FICHAS[l.tipo].escala, l.z);
  for (const l of [p.yo, ...p.rivales]) figura(l).sigue(l, quieto ? dt * .001 : suave, quieto, l === p.yo ? foco && cara(foco) : p.yo.estado === 'muerto' ? undefined : cara(p.yo));
  if (!pausado) for (const f of figuras.values()) f.destello = Math.max(0, f.destello - Math.max(0, dt - suave) * 9);      // el destello no espera a la pausa
  for (const [id, f] of figuras) if (!p.buscar(id)) { f.suelta(); figuras.delete(id); }
  if (!jugando && !pausado && p.fase === 'descanso') mundo.giro += dt * .08;
  efectos.paso(pausado || p.fase === 'mejora' ? 0 : dt, jugando && p.fase !== 'mejora' ? p.tiempo - antes : pausado ? 0 : dt, l => { const f = figuras.get(l.id);
    if (!f) return;
    f.raiz.updateWorldMatrix(true, false);
    return new THREE.Matrix4().multiplyMatrices(f.raiz.matrixWorld, f.cuerpo.marco); });
  const r = p.fijado !== undefined ? p.buscar(p.fijado) : undefined; mundo.sube = p.yo.y; if (!pausado) mundo.sigue(p.yo.x, p.yo.z, dt, r && { x: r.x, z: r.z, alto: FICHAS[r.tipo].escala }); if (!pausado) mundo.remata(p.remate && { x: p.remate.el[2] * .7 + p.yo.x * .3, z: p.remate.el[3] * .7 + p.yo.z * .3, dir: p.remate.dir }, dt); mundo.camara.updateMatrixWorld(); ui.paso(p, figuras, mundo.camara, dt); mundo.pinta();
}

try {
  const [, t, mapa] = await Promise.all([mundo.abre(), Taller.abre(), new THREE.TextureLoader().loadAsync(`${import.meta.env.BASE_URL}efectos/estela-acero.jpg`)]); taller = t; efectos = new Efectos(mapa); mundo.escena.add(efectos.grupo); figura(p.yo);
  // se preparan ya los rivales y los efectos, para que el primer golpe no dé un tirón
  const previas = (['recluta', 'campeon'] as const).map(k => taller.crea(k)); previas.forEach(f => mundo.escena.add(f.raiz)); efectos.grupo.children.forEach(o => { o.visible = true; }); mundo.sigue(0, 4, 1); await mundo.pintor.compileAsync(mundo.escena, mundo.camara); mundo.pinta();
  previas[0].deshace(true); mundo.deshace(true); await mundo.pintor.compileAsync(mundo.escena, mundo.camara); mundo.pinta(); mundo.deshace(false); previas.forEach(f => f.raiz.removeFromParent()); reserva = previas; efectos.grupo.children.slice(0, 16).forEach(o => { o.visible = false; });
  $('carga').remove(); ui.pantalla('inicio'); $('luchar').focus();
} catch (e) { $('carga').textContent = 'No se pudo cargar el combate. Genera los modelos con «sh taller.sh personaje guerrero», «sh taller.sh ocaso», «sh taller.sh arma katana», «sh taller.sh armadura ronin» y «npm run armadura -- ronin», y recarga.'; throw e; }

$('luchar').onclick = $('otra').onclick = empieza; $('sigue').onclick = () => pausa(false); $('reinicia').onclick = empieza;
const pintaSonido = () => { $('sonido').textContent = sonido.callado ? 'Sonido: no' : 'Sonido: sí'; }; $('sonido').onclick = () => { sonido.alterna(); pintaSonido(); }; pintaSonido();
addEventListener('keydown', e => {
  if (e.repeat) return; if (e.code === 'KeyM') { sonido.alterna(); pintaSonido(); } if (e.code === 'KeyP') pausa(!pausado); if (e.code === 'Escape') pausa(true);
  if (p.fase === 'mejora') { const m = p.ofertas[Number(e.key) - 1]; if (m) elige(m); }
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
