// La página de inicio: quién juega y dónde. Sale siempre al abrir el juego; la dirección (?heroe=, ?modo=, ?estilo=, ?zona=) solo deja elegido lo que diga.
// El combate no se carga hasta pulsar «Jugar»; así se abre deprisa y la gráfica queda libre.
import { DATOS, ESTILOS } from '../combate/estilos.ts';
import { FICHAS } from '../combate/reglas.ts';
import { cambiaEstilo, elegibles, estiloPropio, foto, listaDeTeclas, LUGARES, lugarDe, presenta, retrato, teclasDe, tine, ZONAS, type Lugar, type Presentado } from './datos';
import type { Escaparate } from './escaparate';

const $ = <T extends HTMLElement = HTMLElement>(id: string) => document.getElementById(id) as T, q = new URLSearchParams(location.search);
const ALMACEN = 'tlw2-inicio';
const lee = (k: string) => { try { return localStorage.getItem(k); } catch { return null; } };

interface Eleccion { heroe: string; modo: string; estilo: string; zona: string }
const suya: Partial<Eleccion> = (() => { try { return JSON.parse(lee(ALMACEN) ?? '{}') ?? {}; } catch { return {}; } })();
const quienes = elegibles(), e: Eleccion = { heroe: q.get('heroe') ?? suya.heroe ?? 'guerrero', modo: lugarDe(q.get('modo') ?? suya.modo ?? null).modo, estilo: q.get('estilo') ?? (q.has('heroe') ? '' : suya.estilo) ?? '', zona: q.get('zona') ?? suya.zona ?? 'distrito' };
if (!quienes.some(p => p.clave === e.heroe)) e.heroe = presenta(new URLSearchParams({ heroe: e.heroe })).clave;
if (!quienes.some(p => p.clave === e.heroe)) e.heroe = 'guerrero';
if (!(ESTILOS as readonly string[]).includes(e.estilo)) e.estilo = '';

/** la dirección con que se juega lo elegido */
function pide() { const u = new URLSearchParams({ modo: e.modo, heroe: e.heroe }); if (e.estilo && cambiaEstilo(e.heroe)) u.set('estilo', e.estilo); if (e.modo === 'mundo') u.set('zona', e.zona); if (e.modo === 'coliseo' && q.has('duelo')) u.set('duelo', q.get('duelo')!); return u; }
let quien: Presentado, lugar: Lugar, vitrina: Escaparate | undefined, jugando = false;

/** botones de elegir uno, con flechas para pasar de uno a otro */
function grupo(caja: HTMLElement, elige: (valor: string) => void) {
  const todos = () => [...caja.querySelectorAll<HTMLButtonElement>('button')];
  caja.onclick = ev => { const b = (ev.target as Element).closest('button'); if (b) elige(b.value); };
  caja.onkeydown = ev => { const paso = { ArrowRight: 1, ArrowDown: 1, ArrowLeft: -1, ArrowUp: -1 }[ev.key]; if (!paso) return; ev.preventDefault(); const t = todos(), i = t.findIndex(b => b.ariaChecked === 'true'), b = t[(i + paso + t.length) % t.length]; elige(b.value); b.focus(); };
  return (valor: string) => { for (const b of todos()) { const si = b.value === valor; b.ariaChecked = String(si); b.tabIndex = si ? 0 : -1; if (si) b.scrollIntoView({ block: 'nearest', inline: 'nearest' }); } };
}
function tarjeta(valor: string, foto: string, titulo: string, chico = '') {
  const b = document.createElement('button'), t = document.createElement('span'); b.type = 'button'; b.value = valor; b.setAttribute('role', 'radio'); b.style.setProperty('--foto', `url("${foto}")`); t.textContent = titulo; if (chico) t.prepend(Object.assign(document.createElement('small'), { textContent: chico })); b.append(t); return b;
}
$('elenco').append(...quienes.map(p => { const b = tarjeta(p.clave, retrato(p.clave), p.nombre.replace(/^(El|La) /, '')); b.style.setProperty('--suyo', p.tono[1]); return b; }));
$('lugares').append(...LUGARES.map(l => tarjeta(l.modo, foto(l.modo), l.nombre, l.corto)));
const marcaQuien = grupo($('elenco'), v => { e.heroe = v; e.estilo = ''; pintaQuien(); }), marcaLugar = grupo($('lugares'), v => { e.modo = v; pintaLugar(); });

function pintaQuien() {
  quien = presenta(pide()); const h = FICHAS[quien.heroe]; marcaQuien(e.heroe); tine(quien.tono);
  $('su-nombre').textContent = quien.nombre; $('su-arma').textContent = quien.arma; $('frase').textContent = quien.frase; $('su-vida').textContent = `Vida ${h.vida}`; $('su-especial').textContent = quien.especial;
  $('su-paso').textContent = `Paso ${h.paso >= 5 ? 'rápido' : h.paso <= 4.7 ? 'pesado' : 'normal'}`;
  const f = $('fila-estilo'), s = $<HTMLSelectElement>('estilo'); f.hidden = !cambiaEstilo(e.heroe); if (!f.hidden) { s.replaceChildren(new Option(estiloPropio(e.heroe), ''), ...ESTILOS.map(n => new Option(DATOS[n].titulo, n))); s.value = e.estilo; }
  void muestra();
}
function pintaLugar() {
  lugar = lugarDe(e.modo); marcaLugar(e.modo); $('lugar-frase').textContent = lugar.frase; $('fila-zona').hidden = e.modo !== 'mundo';
  const viaje = !!lugar.viaje && !!lee(lugar.viaje); $('fila-viaje').hidden = !viaje; $<HTMLInputElement>('de-cero').checked = false; $('jugar').textContent = viaje ? 'Continuar el viaje' : 'Jugar';
}
async function muestra() {
  const p = quien; $('portada').classList.add('trae');
  try { vitrina ??= new (await import('./escaparate')).Escaparate($<HTMLCanvasElement>('escaparate')); if (p === quien && !jugando) await vitrina.pon(p); } catch (x) { console.error(x); $('su-arma').textContent = 'No se pudo cargar su figura. Aun así puedes jugar con este personaje.'; }
  if (p === quien) $('portada').classList.remove('trae');
}
function pasa(n: number) { const i = quienes.findIndex(p => p.clave === e.heroe); e.heroe = quienes[(i + n + quienes.length) % quienes.length].clave; e.estilo = ''; pintaQuien(); }

async function juega() {
  if (jugando) return; jugando = true;
  if (lugar.viaje && $<HTMLInputElement>('de-cero').checked) try { localStorage.removeItem(lugar.viaje); } catch { /* sin almacén no hay viaje que borrar */ }
  try { localStorage.setItem(ALMACEN, JSON.stringify(e)); } catch { /* se juega igual, sin recordar la elección */ }
  const u = new URL(location.href); u.search = pide().toString(); u.hash = ''; history.replaceState(null, '', u);
  const c = $('carga'); c.style.setProperty('--foto', `url("${foto(lugar.modo)}")`); $('carga-nombre').textContent = lugar.nombre; c.hidden = false; vitrina?.cierra(); $('portada').remove(); document.body.classList.replace('en-inicio', 'en-pantalla');
  await new Promise(r => setTimeout(r, 60));      // que se vea el telón antes de empezar a cargar
  try { await import('../combate/main'); } catch (x) { if ($('carga-texto').textContent === 'Cargando el escenario…') $('carga-texto').textContent = 'No se pudo cargar el juego. Recarga la página para volver a intentarlo.'; throw x; }
}

// «Cambiar de personaje» vuelve aquí: recargar la página deja libre toda la memoria del escenario.
for (const b of document.querySelectorAll<HTMLElement>('.a-inicio')) b.onclick = () => location.reload();
if (import.meta.env.DEV && q.has('directo')) { $('portada').remove(); $('carga').hidden = false; document.body.classList.replace('en-inicio', 'en-pantalla'); await import('../combate/main'); }
else {
  $<HTMLSelectElement>('zona').append(...ZONAS.map(([id, n]) => new Option(n, id))); $<HTMLSelectElement>('zona').value = ZONAS.some(([id]) => id === e.zona) ? e.zona : (e.zona = 'distrito');
  $('zona').onchange = () => { e.zona = $<HTMLSelectElement>('zona').value; }; $('estilo').onchange = () => { e.estilo = $<HTMLSelectElement>('estilo').value; pintaQuien(); };
  $('anterior').onclick = () => pasa(-1); $('siguiente').onclick = () => pasa(1); $('jugar').onclick = () => void juega(); $('de-cero').onchange = () => { $('jugar').textContent = $<HTMLInputElement>('de-cero').checked ? 'Jugar' : 'Continuar el viaje'; };
  $('ver-teclas').onclick = () => { listaDeTeclas($('teclas').querySelector('dl')!, [...teclasDe(quien), ...lugar.teclas, ['N', 'Quitar o poner el sonido'], ['Esc', 'Pausa']]); $<HTMLDialogElement>('teclas').showModal(); };
  const suena = () => { $('sonido-inicio').textContent = lee('tlw2.callado') === '1' ? 'Sonido: no' : 'Sonido: sí'; }; suena(); $('sonido-inicio').onclick = () => { try { localStorage.setItem('tlw2.callado', lee('tlw2.callado') === '1' ? '0' : '1'); } catch { /* sin almacén no se recuerda */ } suena(); };
  pintaLugar(); pintaQuien(); $('jugar').focus({ preventScroll: true });
  if (import.meta.env.DEV) Object.assign(window, { inicio: { quienes, get vitrina() { return vitrina; } } });
}
