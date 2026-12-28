// Barras, avisos y pantallas. Todo es HTML encima del lienzo.
import * as THREE from 'three';
import type { Figura } from './figura';
import { FICHAS, OLEADAS, type Partida } from './reglas';

const $ = (id: string) => document.getElementById(id)!;
function texto(id: string, valor: string) {
  const n = $(id);
  if (n.textContent !== valor) n.textContent = valor;
}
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

export class Interfaz {
  readonly herida = destello($('herida'), [{ opacity: 1, easing: 'ease' }, { opacity: 0 }], 500);
  readonly cansancio = destello($('aguante').parentElement!, [
    { easing: 'ease', borderColor: 'var(--tinta)' },
    { easing: 'ease', borderColor: 'var(--aire)' },
    { borderColor: 'var(--tinta)' }
  ], 250);
  private barras = new Map<number, Barra>(); private v = new THREE.Vector3(); private resto = 1; private restoJefe = 1; private cifras: { n: HTMLElement; p: THREE.Vector3; t: number }[] = []; private aviso = 0;
  private pon(n: HTMLElement, p: THREE.Vector3, c: THREE.Camera) { this.v.copy(p).project(c); const dentro = this.v.z < 1 && Math.abs(this.v.x) < 1.1 && Math.abs(this.v.y) < 1.1; n.style.transform = `translate(${((this.v.x + 1) / 2 * innerWidth).toFixed(1)}px,${((1 - this.v.y) / 2 * innerHeight).toFixed(1)}px)`; n.style.visibility = dentro ? 'visible' : 'hidden'; }
  limpia() { this.barras.forEach(b => b.caja.remove()); this.barras.clear(); this.cifras.forEach(c => c.n.remove()); this.cifras = []; this.resto = this.restoJefe = 1; }
  paso(p: Partida, figuras: Map<number, Figura>, c: THREE.Camera, dt: number) {
    const yo = p.yo, x = yo.vida / yo.vidaMax, baja = (r: number, m: number) => r > m ? Math.max(m, r - dt * .45) : m; this.resto = baja(this.resto, x);
    $('vida').style.transform = `scaleX(${x})`; $('vida-resto').style.transform = `scaleX(${this.resto})`; $('aguante').style.transform = `scaleX(${p.aguante / p.aguanteMax})`; $('estado').classList.toggle('grave', x < .3 && x > 0); $('estado').classList.toggle('sin-aire', p.aguante <= 0);
    texto('vida-n', `${Math.ceil(yo.vida)} / ${yo.vidaMax}`);
    texto('oleada', p.oleada ? `Oleada ${p.oleada} de ${OLEADAS.length}` : '');
    const jefe = p.rivales.find(r => r.tipo === 'campeon');
    const barra = $('jefe'), oculto = !jefe || jefe.estado === 'muerto' && jefe.t > 2;
    if (barra.hidden !== oculto) barra.hidden = oculto;
    if (jefe) { this.restoJefe = baja(this.restoJefe, jefe.vida / jefe.vidaMax); $('jefe-vida').style.transform = `scaleX(${jefe.vida / jefe.vidaMax})`; $('jefe-resto').style.transform = `scaleX(${this.restoJefe})`; }
    if (jefe) $('jefe-temple').style.transform = `scaleX(${jefe.estado === 'rendido' ? 1 - jefe.t / jefe.dura : jefe.estado === 'rematado' ? 0 : jefe.temple / FICHAS.campeon.temple})`;
    const vivas = new Set<number>(), presa = p.remate ? undefined : p.rendidoCerca();
    for (const r of p.rivales) {
      const f = figuras.get(r.id); if (!f || r.estado === 'muerto') continue; vivas.add(r.id); let b = this.barras.get(r.id);
      if (!b) { const caja = nodo('rival', $('rivales')); nodo('mira', caja); const marco = nodo('marco', caja); b = { caja, resto: nodo('resto', marco), vida: nodo('lleno', marco), temple: nodo('lleno-temple', nodo('temple', caja)), aviso: nodo('orden', caja), vista: 1 }; this.barras.set(r.id, b); }
      b.vista = baja(b.vista, r.vida / r.vidaMax); b.vida.style.transform = `scaleX(${r.vida / r.vidaMax})`; b.resto.style.transform = `scaleX(${b.vista})`; b.caja.classList.toggle('fijado', p.fijado === r.id); b.caja.classList.toggle('aturdido', r.estado === 'aturdido'); b.caja.classList.toggle('es-jefe', r.tipo === 'campeon');
      const rendido = r.estado === 'rendido', temple = rendido ? 1 - r.t / r.dura : r.estado === 'rematado' ? 0 : r.temple / FICHAS[r.tipo].temple; b.caja.classList.toggle('rendido', rendido); b.caja.classList.toggle('con-temple', temple > .01); b.temple.style.transform = `scaleX(${temple})`; const peligro = !!r.ataque?.rojo && r.tClip < r.ataque.golpes[0].hasta; b.caja.classList.toggle('peligro', peligro); const orden = peligro ? 'Esquívalo' : !rendido ? '' : presa === r ? 'Remátalo: golpe fuerte' : 'Rendido'; if (b.aviso.textContent !== orden) b.aviso.textContent = orden;
      f.cabeza.getWorldPosition(this.v); this.v.y += .42 * FICHAS[r.tipo].escala; this.pon(b.caja, this.v, c);
    }
    for (const [id, b] of this.barras) if (!vivas.has(id)) { b.caja.remove(); this.barras.delete(id); }
    this.cifras = this.cifras.filter(k => { k.t += dt; k.p.y += dt * .7 * Math.max(0, 1 - k.t * 1.6); this.pon(k.n, k.p, c); k.n.style.opacity = String(Math.min(1, (.8 - k.t) * 4)); if (k.t > .8) k.n.remove(); return k.t <= .8; });
    if (this.aviso > 0 && (this.aviso -= dt) <= 0) $('aviso').classList.remove('ve');
  }
  cifra(x: number, y: number, z: number, texto: string, clase = '') { this.cifras.push({ n: nodo('cifra ' + clase, $('rivales'), texto), p: new THREE.Vector3(x + (Math.random() - .5) * .3, y, z + (Math.random() - .5) * .3), t: 0 }); }
  anuncia(titulo: string, texto = '', dura = 2) { $('aviso').replaceChildren(); nodo('grande', $('aviso'), titulo); if (texto) nodo('chico', $('aviso'), texto); $('aviso').classList.add('ve'); this.aviso = dura; }
  pantalla(cual?: 'inicio' | 'fin' | 'pausa') { for (const s of ['inicio', 'fin', 'pausa']) $(s).hidden = s !== cual; document.body.classList.toggle('en-pantalla', !!cual); }
  fin(gana: boolean, p: Partida) { $('fin-titulo').textContent = gana ? 'Último en pie' : 'Has caído'; $('fin-texto').textContent = gana ? `Has vencido al Campeón en ${Math.floor(p.tiempo / 60)} min ${Math.round(p.tiempo % 60)} s, con ${Math.ceil(p.yo.vida)} de vida.` : `Llegaste a la oleada ${p.oleada} de ${OLEADAS.length} y venciste a ${p.bajas} ${p.bajas === 1 ? 'rival' : 'rivales'}.`; this.pantalla('fin'); $('otra').focus(); }
}
