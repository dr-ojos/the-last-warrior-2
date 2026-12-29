// Barras, avisos y pantallas. Todo es HTML encima del lienzo.
import * as THREE from 'three';
import type { Figura } from './figura';
import { ATAQUES, ESPECIAL, FICHAS, HEROES, type Partida } from './reglas';
import { Mundo } from './mundo';
import { orbe, type Liquido } from './orbes';
import { radar } from './radar';
import { icono, listaDeTeclas, retrato, teclasDe, tine, type Lugar, type Presentado } from '../inicio/datos';

const $ = (id: string) => document.getElementById(id)!;
// Las barras tienen un único escritor. No volver a formar y analizar la
// misma transformación CSS mientras no cambie la vida, el aguante o el temple.
const ancho = new WeakMap<HTMLElement, number>();
function escala(n: HTMLElement, x: number) {
  if (ancho.get(n) === x) return;
  n.style.transform = `scaleX(${x})`;
  ancho.set(n, x);
}
function texto(id: string, valor: string) {
  const n = $(id);
  if (n.textContent !== valor) n.textContent = valor;
}
function clase(n: Element, c: string, si: boolean) { if (n.classList.contains(c) !== si) n.classList.toggle(c, si); }
const DORADO: Liquido = { hondo: '#a87400', medio: '#e8b008', claro: '#fff0a8', borde: ['#ffe27a', '#e0b02c'] }, AGOTADO: Liquido = { hondo: '#8c1230', medio: '#ff3b56', claro: '#ffd0d4', borde: ['#ff8c98', '#ff5a70'] };
const JUNTA: Liquido = { hondo: '#4a28a8', medio: '#8a5cf0', claro: '#e0c8ff', borde: ['#66fff6', '#8961ee'] };
/** lo que cuesta cada acción de la barra; el especial no gasta aguante */
interface Accion { caja: HTMLElement; viva: HTMLElement; cuenta: HTMLElement; p: number }
const nodo = (clase: string, padre: HTMLElement, texto = '') => { const n = document.createElement('div'); n.className = clase; n.textContent = texto; padre.append(n); return n; };
interface Barra { caja: HTMLElement; vida: HTMLElement; resto: HTMLElement; temple: HTMLElement; aviso: HTMLElement; vista: number }
// Repetir el destello sin forzar un cálculo de layout en medio del golpe.
// La aceleración CSS por tramo es la misma que en los fotogramas clave.
function destello(n: HTMLElement, cuadros: Keyframe[], duration: number) {
  const animacion = new Animation(new KeyframeEffect(n, cuadros, { duration }), document.timeline);
  return () => {
    animacion.cancel();
    animacion.play();
  };
}

const TIEMBLA: Keyframe[] = [{ translate: '0' }, { translate: '-6px' }, { translate: '5px' }, { translate: '-3px' }, { translate: '0' }];

export class Interfaz {
  readonly herida = destello($('herida'), [{ opacity: 1, easing: 'ease' }, { opacity: 0 }], 500);
  readonly cansancio = destello($('aire'), TIEMBLA, 280);
  /** el orbe del especial avisa de que aún no está lleno */
  readonly negado = destello($('especial'), TIEMBLA, 280);
  private aire = orbe($('aire').querySelector('canvas')!, 180, 84, true); private espiritu = orbe($('especial').querySelector('canvas')!, 168, 54); private radar = radar($('radar') as HTMLCanvasElement);
  private lleno: Liquido = JUNTA; private acciones: Record<string, Accion> = {}; private arena = '';
  private barras = new Map<number, Barra>(); private v = new THREE.Vector3(); private resto = 1; private restoJefe = 1; private jefe?: number; private cifras: { n: HTMLElement; p: THREE.Vector3; t: number }[] = []; private aviso = 0;
  private vivas = new Set<number>();
  private pon(n: HTMLElement, p: THREE.Vector3, c: THREE.Camera) { this.v.copy(p).project(c); const dentro = this.v.z < 1 && Math.abs(this.v.x) < 1.1 && Math.abs(this.v.y) < 1.1; n.style.transform = `translate(${((this.v.x + 1) / 2 * innerWidth).toFixed(1)}px,${((1 - this.v.y) / 2 * innerHeight).toFixed(1)}px)`; n.style.visibility = dentro ? 'visible' : 'hidden'; }
  limpia() { this.barras.forEach(b => b.caja.remove()); this.barras.clear(); this.cifras.forEach(c => c.n.remove()); this.cifras = []; this.resto = this.restoJefe = 1; this.jefe = undefined; }
  /** Pone en el HUD y en la pausa a quien juega y dónde. Se llama una vez, al cargar. */
  viste(q: Presentado, l: Lugar) {
    tine(q.tono); const [hondo, medio, claro] = q.tono; this.lleno = { hondo: `#${new THREE.Color(hondo).lerp(new THREE.Color(medio), .4).getHexString()}`, medio, claro, borde: [claro, medio] }; this.arena = l.arena;
    texto('nombre', q.nombre.replace(/^(El|La) /, '')); ($('estado').querySelector('.retrato') as HTMLElement).style.backgroundImage = `url("${retrato(q.clave)}")`; $('tecnica').replaceChildren(...q.especial.split(/ (?=\S+$)/).flatMap((t, i) => i ? [document.createElement('br'), t] : [t]));
    $('barra').replaceChildren(); for (const [id, tecla, nombre, dibujo, color, coste] of [['especial', 'O', q.especial, q.icono, medio, 0], ['guardia', 'E', 'Guardia', 'campana', '#ffd27a', 0], ['salto', 'F', 'Salto', 'viento', '#8fe6ff', ATAQUES[HEROES[q.heroe].salta].coste], ['esquiva', 'V', 'Esquiva', 'esquiva', '#c9a8ff', 20]] as const) {
      const caja = nodo('accion', $('barra')), pinta = (c: string) => { const i = document.createElement('img'); i.src = icono(dibujo); i.alt = ''; i.className = c; return i; }, viva = pinta('viva'); caja.style.setProperty('--c', color); nodo('cara', caja); caja.append(pinta('apagada'), viva);
      const pon = (t: string, x: string) => caja.appendChild(Object.assign(document.createElement(t), { textContent: x })), cuenta = pon('b', ''); pon('kbd', tecla); if (coste) pon('i', String(coste)); pon('span', nombre); this.acciones[id] = { caja, viva, cuenta, p: -1 };
    }
    const abierto = ['mundo', 'dragon', 'capital'].includes(l.modo); $('atajo-otear').hidden = !abierto; $('atajo-mapa').hidden = l.modo === 'coliseo' || l.modo === 'senda'; listaDeTeclas($('pausa-teclas'), [...teclasDe(q), ...l.teclas]);
  }
  /** dónde está quien juega y a qué distancia queda el siguiente paso; sin nada, la arena */
  lugar(t = this.arena) { texto('lugar', t.replace('≈ ', '≈\u00a0')); }
  private accion(id: string, lista: boolean, usa: boolean, p = 1) {
    const a = this.acciones[id]; if (!a) return; clase(a.caja, 'lista', lista); clase(a.caja, 'seca', !lista); clase(a.caja, 'usa', usa); if (a.p === p) return;
    a.p = p; a.viva.style.setProperty('--p', String(p));
  }
  paso(p: Partida, figuras: Map<number, Figura>, c: THREE.Camera, dt: number, giro = 0) {
    const yo = p.yo, x = yo.vida / yo.vidaMax, baja = (r: number, m: number) => r > m ? Math.max(m, r - dt * .45) : m; this.resto = baja(this.resto, x);
    escala($('vida'), x); escala($('vida-resto'), this.resto); clase($('estado'), 'grave', x < .3 && x > 0); texto('vida-n', `${Math.ceil(yo.vida)} / ${yo.vidaMax}`);
    const aire = p.aguante / p.aguanteMax, lleno = Math.min(1, p.espiritu / ESPECIAL.lleno), seco = p.aguante <= 0, listo = lleno >= 1, enRuta = 'enCalle' in p && !!p.enCalle, viaja = p instanceof Mundo && enRuta;
    this.aire(dt, seco ? AGOTADO : DORADO, aire); clase($('aire'), 'bajo', seco); texto('aire-n', `Aguante ${Math.round(p.aguante)}`);
    this.espiritu(dt, listo || p.especial ? this.lleno : JUNTA, lleno, p.especial ? 17 : listo ? 11 : 0); clase($('especial'), 'listo', listo); texto('espiritu-n', listo ? 'Listo' : `${Math.floor(lleno * 100)}%`);
    this.accion('especial', listo, !!p.especial, Math.round(lleno * 50) / 50); this.accion('guardia', !seco, yo.estado === 'guardia'); const salta = p.heroe.salta; this.accion('salto', p.aguante >= ATAQUES[salta].coste, yo.nombreAtaque === salta && yo.estado === 'ataque'); this.accion('esquiva', !seco, yo.estado === 'esquiva');
    texto('bajas', String(p.bajas));
    // fuera de la arena no hay oleadas: en los mundos abiertos se cuentan los campos conquistados
    const rango = $('rango'), avance = $('avance').parentElement!.parentElement!, hay = !!p.oleada && !enRuta, total = viaja ? p.terreno.indice.batallas.length : p.oleadas.length, quedan0 = p.vivos().length; if (rango.hidden === hay) rango.hidden = !hay; if (avance.hidden === (hay || viaja)) avance.hidden = !(hay || viaja);
    if (hay) { texto('rango-n', `${p.oleada}/${total}`); escala($('avance'), Math.max(0, p.oleada - (quedan0 ? 1 : 0)) / total); texto('avance-n', quedan0 === 1 ? 'Queda 1 rival' : quedan0 ? `Quedan ${quedan0} rivales` : 'Oleada superada'); }
    else if (viaja) { escala($('avance'), p.vencidos.size / total); texto('avance-n', `Conquistas ${p.vencidos.size} de ${total}`); }
    clase($('mapa'), 'con-radar', !enRuta); if (!enRuta) this.radar(p, giro);
    const jefe = p.rivales.find(r => FICHAS[r.tipo].jefe);
    const barra = $('jefe'), oculto = !jefe || jefe.estado === 'muerto' && jefe.t > 2;
    if (barra.hidden !== oculto) barra.hidden = oculto;
    if (jefe && this.jefe !== jefe.id) { this.jefe = jefe.id; this.restoJefe = 1; texto('jefe-nombre', FICHAS[jefe.tipo].nombre); }
    if (jefe) { this.restoJefe = baja(this.restoJefe, jefe.vida / jefe.vidaMax); escala($('jefe-vida'), jefe.vida / jefe.vidaMax); escala($('jefe-resto'), this.restoJefe); }
    if (jefe) escala($('jefe-temple'), jefe.estado === 'rendido' ? 1 - jefe.t / jefe.dura : jefe.estado === 'rematado' ? 0 : jefe.temple / FICHAS[jefe.tipo].temple);
    const vivas = this.vivas, presa = p.remate ? undefined : p.rendidoCerca();
    vivas.clear();
    for (const r of p.rivales) {
      const f = figuras.get(r.id); if (!f || r.estado === 'muerto') continue; vivas.add(r.id); let b = this.barras.get(r.id);
      if (!b) { const caja = nodo('rival', $('rivales')); nodo('mira', caja); const marco = nodo('marco', caja); b = { caja, resto: nodo('resto', marco), vida: nodo('lleno', marco), temple: nodo('lleno-temple', nodo('temple', caja)), aviso: nodo('orden', caja), vista: 1 }; this.barras.set(r.id, b); }
      b.vista = baja(b.vista, r.vida / r.vidaMax); escala(b.vida, r.vida / r.vidaMax); escala(b.resto, b.vista); b.caja.classList.toggle('fijado', p.fijado === r.id); b.caja.classList.toggle('aturdido', r.estado === 'aturdido'); b.caja.classList.toggle('es-jefe', !!FICHAS[r.tipo].jefe);
      const rendido = r.estado === 'rendido', temple = rendido ? 1 - r.t / r.dura : r.estado === 'rematado' ? 0 : r.temple / FICHAS[r.tipo].temple; b.caja.classList.toggle('rendido', rendido); b.caja.classList.toggle('con-temple', temple > .01); escala(b.temple, temple); const peligro = !!r.ataque?.rojo && r.tClip < r.ataque.golpes[0].hasta; b.caja.classList.toggle('peligro', peligro); const orden = peligro ? 'Esquívalo' : !rendido ? '' : presa === r ? 'Remátalo: golpe fuerte' : 'Rendido'; if (b.aviso.textContent !== orden) b.aviso.textContent = orden;
      f.cabeza.getWorldPosition(this.v); this.v.y += .42 * FICHAS[r.tipo].escala; this.pon(b.caja, this.v, c);
    }
    for (const [id, b] of this.barras) if (!vivas.has(id)) { b.caja.remove(); this.barras.delete(id); }
    let quedan = 0;
    for (const k of this.cifras) {
      k.t += dt;
      if (k.t > .8) { k.n.remove(); continue; }
      k.p.y += dt * .7 * Math.max(0, 1 - k.t * 1.6);
      this.pon(k.n, k.p, c);
      k.n.style.opacity = String(Math.min(1, (.8 - k.t) * 4));
      this.cifras[quedan++] = k;
    }
    this.cifras.length = quedan;
    if (this.aviso > 0 && (this.aviso -= dt) <= 0) $('aviso').classList.remove('ve');
  }
  cifra(x: number, y: number, z: number, texto: string, clase = '') { this.cifras.push({ n: nodo('cifra ' + clase, $('rivales'), texto), p: new THREE.Vector3(x + (Math.random() - .5) * .3, y, z + (Math.random() - .5) * .3), t: 0 }); }
  anuncia(titulo: string, texto = '', dura = 2) { $('aviso').replaceChildren(); nodo('grande', $('aviso'), titulo); if (texto) nodo('chico', $('aviso'), texto); $('aviso').classList.add('ve'); this.aviso = dura; }
  /** franjas negras y el nombre del ataque mientras dura su plano */
  cine(si: boolean) { document.body.classList.toggle('cine', si); }
  tecnica(si: boolean) { $('tecnica').classList.toggle('ve', si); }
  pantalla(cual?: 'fin' | 'pausa') { for (const s of ['fin', 'pausa']) $(s).hidden = s !== cual; document.body.classList.toggle('en-pantalla', !!cual); }
  fin(gana: boolean, p: Partida) { $('fin-titulo').textContent = gana ? 'Último en pie' : 'Has caído'; $('fin-texto').textContent = gana ? `Has vencido a ${FICHAS[p.oleadas.at(-1)![0]].nombre} en ${Math.floor(p.tiempo / 60)} min ${Math.round(p.tiempo % 60)} s, con ${Math.ceil(p.yo.vida)} de vida.` : `Llegaste a la oleada ${p.oleada} de ${p.oleadas.length} y venciste a ${p.bajas} ${p.bajas === 1 ? 'rival' : 'rivales'}.`; this.pantalla('fin'); $('otra').focus(); }
}
