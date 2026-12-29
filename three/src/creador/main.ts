// Crear personaje: el panel, la cámara y el bucle. El cuerpo está en cuerpo.ts, las armaduras en armario.ts y la prueba de combate en prueba.ts.
import * as THREE from 'three';
import CameraControls from 'camera-controls';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { Mando } from '../combate/mando.ts';
import { Sonido } from '../combate/sonido.ts';
import { Animador } from './animador.ts';
import { Armario } from './armario.ts';
import { coliseo } from './coliseo.ts';
import { LAMINA, Maniqui, Molde } from './cuerpo.ts';
import { ARMAS, type Arma, BASE, CASCO, CIERRAN, COLORES, conjunto, CUERPO, type Ficha, HAY, lee, limpia, LISTA_SITIOS, LUCHAS, nueva, RESERVADOS, type Retoque, RETOQUES, ROSTRO, type Sitio, SITIOS, type Tinte, TITULO, TRAJES, type Traje } from './ficha.ts';
import type { Estilo } from '../combate/estilos.ts';
import { deLucha, estiloDe, golpesDe } from './lucha.ts';
import { animaciones, Prueba } from './prueba.ts';
import maniquiUrl from '../../../salida/web/maniqui.glb?url';

const $ = <T extends HTMLElement>(id: string) => document.getElementById(id) as T, vista = $('vista'), LLAVE = 'tlw2.creador';
interface Props { className?: string; textContent?: string; title?: string; hidden?: boolean; type?: string; min?: string; max?: string; step?: string; value?: string; href?: string; download?: string; onclick?: () => void; oninput?: (e: Event) => void; atr?: Record<string, string> }
function el<K extends keyof HTMLElementTagNameMap>(que: K, { atr, ...p }: Props = {}, ...hijos: (Node | string)[]): HTMLElementTagNameMap[K] { const e = document.createElement(que); Object.assign(e, p); for (const [k, v] of Object.entries(atr ?? {})) e.setAttribute(k, v); e.append(...hijos); return e; }

// --- escena
CameraControls.install({ THREE });
const pintor = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' }); pintor.setPixelRatio(Math.min(devicePixelRatio, 2)); pintor.shadowMap.enabled = true; pintor.toneMapping = THREE.ACESFilmicToneMapping; pintor.toneMappingExposure = .92; vista.prepend(pintor.domElement); pintor.domElement.tabIndex = -1;
const escena = new THREE.Scene(), camara = new THREE.PerspectiveCamera(34, 1, .05, 600), control = new CameraControls(camara, pintor.domElement); control.maxPolarAngle = 1.6; control.minDistance = .5; control.maxDistance = 11; control.smoothTime = .18;
const cargador = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder), sonido = new Sonido(), mando = new Mando(pintor.domElement);
let ficha: Ficha; try { ficha = lee(JSON.parse(localStorage.getItem(LLAVE)!)); } catch { ficha = nueva(); }
const q = new URLSearchParams(location.search); if (q.has('sexo')) ficha = nueva(q.get('sexo') === 'mujer' ? 'mujer' : 'hombre'); if (TRAJES.includes(q.get('traje') as Traje)) ficha.piezas = conjunto(q.get('traje') as Traje);
if (q.has('ficha') && import.meta.env.DEV) try { ficha = lee(await (await fetch('/fichas/' + limpia(q.get('ficha')!))).json()); } catch { /* si no existe, se abre lo último */ }

const [molde] = await Promise.all([cargador.loadAsync(maniquiUrl).then(g => new Molde(g)), coliseo(escena, pintor, cargador)]).catch(e => { $('carga').textContent = 'No se ha podido cargar el maniquí. Genera los modelos con «sh taller.sh maniquies» y recarga la página.'; throw e; });
const { clips, pisa } = animaciones(molde), yo = new Maniqui(molde), anima = new Animador(yo, clips), armario = new Armario(cargador, yo); escena.add(yo.grupo);
const munecos = ([['hombre', -2.5], ['mujer', 2.5]] as const).map(([sexo, x]) => { const m = new Maniqui(molde); m.pon(nueva(sexo).cuerpo); m.piel.color.set('#cbb592'); m.malla.color.set('#6d4a35'); m.piel.roughness = m.malla.roughness = .55; m.grupo.position.set(x, 0, -3.6); m.grupo.rotation.y = -x * .12; escena.add(m.grupo); return m; });

// --- cifras de daño
const cifras: { e: HTMLElement; en: THREE.Vector3; t: number }[] = [], ve = new THREE.Vector3();
const prueba = new Prueba(yo, anima, pisa, munecos, clips, (r, f) => sonido.suena(r, f), (en, dano, fuerte) => { const e = el('div', { className: fuerte ? 'cifra fuerte' : 'cifra', textContent: String(dano) }); vista.append(e); cifras.push({ e, en, t: 0 }); });

// --- aplicar la ficha
let descubierto = false, probando = false, pedido = 0;
const avisa = (t: string | (Node | string)[], mal = false) => { $('aviso').classList.toggle('mal', mal); $('aviso').replaceChildren(...(typeof t === 'string' ? [t] : t)); };
const recuerda = () => { try { localStorage.setItem(LLAVE, JSON.stringify(ficha)); } catch { /* sin sitio o en privado: se sigue sin recordar */ } };
function cuerpo() { yo.pon(ficha.cuerpo); armario.sigue(); medidas(); recuerda(); }
/** junta varios movimientos del mando en un solo cálculo por fotograma */
const luego = () => { cancelAnimationFrame(pedido); pedido = requestAnimationFrame(cuerpo); };
/** Las animaciones y los golpes del estilo que toca. */
function pelea() { const e = estiloDe(ficha); prueba.heroe = e; anima.cambia(deLucha(molde, clips, e)); ofrece(e); }
async function ropa() { recuerda(); pelea(); try { if (await armario.pon(ficha) && descubierto) armario.descubre(true); } catch (e) { console.error(e); avisa('No se ha podido cargar una armadura. Revisa la conexión y vuelve a elegirla.', true); } }
function colores() { yo.piel.color.set(ficha.colores.piel ?? BASE.piel); yo.malla.color.set(ficha.colores.malla ?? BASE.malla); armario.pinta(ficha); recuerda(); }
async function todo() { $<HTMLInputElement>('nombre').value = ficha.nombre; colores(); cuerpo(); hoja(); await ropa(); }
function medidas() {
  const m = yo.medidas, fila = (t: string, v: string, mal = false) => [el('dt', { textContent: t }), el('dd', { textContent: v, className: mal ? 'mal' : '' })], pc = (x: number) => (x * 100).toFixed(1).replace('.', ',') + ' %';
  // el fallo que se rechazó siempre fue el brazo corto: codo y muñeca por encima de la lámina
  $('medidas').replaceChildren(...fila('Estatura', m.alto.toFixed(2).replace('.', ',') + ' m'), ...fila('Codo', pc(m.codo), m.codo < LAMINA.codo - .014), ...fila('Muñeca', pc(m.muneca), m.muneca < LAMINA.muneca - .014), ...fila('Rodilla', pc(m.rodilla), Math.abs(m.rodilla - LAMINA.rodilla) > .035)); $('medidas').title = 'Altura de cada articulación contada desde la coronilla. En naranja, brazos cortos o piernas fuera de medida.';
}

// --- panel
const PESTANAS = { cuerpo: 'Cuerpo', rostro: 'Rostro', armadura: 'Armadura', colores: 'Colores' } as const; let pestana: keyof typeof PESTANAS = 'cuerpo';
for (const [k, t] of Object.entries(PESTANAS)) $('pestanas').append(el('button', { textContent: t, onclick: () => elige(k as keyof typeof PESTANAS), atr: { role: 'tab', 'data-p': k } }));
$('pestanas').addEventListener('keydown', e => { const d = e.key === 'ArrowRight' ? 1 : e.key === 'ArrowLeft' ? -1 : 0; if (!d) return; const l = Object.keys(PESTANAS) as (keyof typeof PESTANAS)[]; elige(l[(l.indexOf(pestana) + d + l.length) % l.length]); $('pestanas').querySelector<HTMLElement>('[aria-selected=true]')!.focus(); });
function elige(p: keyof typeof PESTANAS) { const cara = p === 'rostro'; if (cara !== descubierto) { descubierto = cara; armario.descubre(cara); encuadra(cara ? 'rostro' : 'frente'); } pestana = p; hoja(); }
function regla(titulo: string, de: number, a: number, valor: number, normal: number, texto: (x: number) => string, cambia: (x: number) => void) {
  const dice = el('output', { textContent: texto(valor) }), i = el('input', { type: 'range', min: String(de), max: String(a), step: '.01', value: String(valor), title: 'Doble clic para volver al valor normal', atr: { 'aria-label': titulo } }), pon = (x: number) => { cambia(x); dice.textContent = texto(x); }; i.oninput = () => pon(+i.value); i.ondblclick = () => { i.value = String(normal); pon(normal); }; return el('label', { className: 'mando' }, el('span', { textContent: titulo }), dice, i);
}
const porCiento = (x: number) => Math.round(x * 100) + ' %', signo = (x: number) => { const n = Math.round(x * 100); return n > 0 ? '+' + n : String(n); };
const retoque = (k: Retoque, t: string) => regla(t, -1, 1, ficha.cuerpo[k] ?? 0, 0, signo, x => { if (Math.abs(x) < .005) delete ficha.cuerpo[k]; else ficha.cuerpo[k] = x; luego(); });
function lista(opciones: [string, string][], valor: string, cambia: (v: string) => void, nombre: string) { const s = el('select', { atr: { 'aria-label': nombre } }, ...opciones.map(([v, t]) => new Option(t, v))); s.value = valor; s.onchange = () => cambia(s.value); return s; }
let donde: Sitio | '' = '';
/** los colores de un solo sitio, que mandan sobre los generales */
const tonos = (s: Sitio) => (Object.keys(COLORES) as Tinte[]).filter(k => k !== 'piel' && k !== 'malla').map(k => {
  const llave = `${s}.${k}`, puesto = ficha.tonos?.[llave], quita = el('button', { className: 'texto', textContent: 'Como el resto', hidden: !puesto, onclick: () => { delete ficha.tonos?.[llave]; colores(); hoja(); } });
  return el('div', { className: 'tinte' }, el('span', { textContent: COLORES[k] }), quita, el('input', { type: 'color', value: puesto ?? ficha.colores[k] ?? '#8a8f9a', atr: { 'aria-label': `Color de ${COLORES[k].toLowerCase()} en ${SITIOS[s].titulo.toLowerCase()}` }, oninput: e => { (ficha.tonos ??= {})[llave] = (e.target as HTMLInputElement).value; quita.hidden = false; colores(); } }));
});
const HOJAS: Record<keyof typeof PESTANAS, () => Node[]> = {
  cuerpo: () => [
    el('div', { className: 'dos' }, ...(['hombre', 'mujer'] as const).map(s => el('button', { className: 'opcion', textContent: s === 'hombre' ? 'Hombre' : 'Mujer', atr: { 'aria-pressed': String(ficha.cuerpo.sexo === s) }, onclick: () => { if (ficha.cuerpo.sexo === s) return; ficha.cuerpo.sexo = s; cuerpo(); hoja(); } }))),
    ...(Object.keys(CUERPO) as (keyof typeof CUERPO)[]).map(k => { const c = CUERPO[k]; return regla(c.titulo, c.de, c.a, ficha.cuerpo[k], c.normal, k === 'edad' ? x => x < .52 ? 'Joven' : x < .75 ? 'Madura' : 'Mayor' : porCiento, x => { ficha.cuerpo[k] = x; luego(); }); }),
    el('h2', { textContent: 'Retoques' }), ...Object.entries(RETOQUES).map(([k, t]) => retoque(k as Retoque, t))],
  rostro: () => [...Object.entries(ROSTRO).map(([k, t]) => retoque(k as Retoque, t)), el('p', { className: 'nota', textContent: 'Aquí se ve la cara sin casco ni máscara. Al salir vuelven a su sitio.' })],
  armadura: () => [
    el('div', { className: 'tres' }, ...TRAJES.map(t => el('button', { className: 'opcion', textContent: TITULO[t], onclick: () => { ficha.piezas = conjunto(t); hoja(); void ropa(); }, atr: { 'aria-pressed': String(LISTA_SITIOS.every(s => ficha.piezas[s] === conjunto(t)[s])) } }))),
    el('div', { className: 'dos' }, el('button', { className: 'opcion', textContent: 'Mezclar al azar', onclick: azar }), el('button', { className: 'opcion', textContent: 'Quitar todo', onclick: () => { ficha.piezas = {}; hoja(); void ropa(); } })),
    ...LISTA_SITIOS.map(s => el('label', { className: 'par' }, el('span', { textContent: SITIOS[s].titulo }), lista([['', 'Nada'], ...HAY[s].map(t => [t, TITULO[t]] as [string, string])], ficha.piezas[s] ?? '', v => { if (v) ficha.piezas[s] = v as Traje; else delete ficha.piezas[s]; void ropa(); }, SITIOS[s].titulo))),
    ...(ficha.piezas.cabeza ? [regla(CASCO.titulo, CASCO.de, CASCO.a, ficha.casco ?? 1, 1, x => `${Math.round(x * 100)} %`, x => { if (Math.abs(x - 1) < .005) delete ficha.casco; else ficha.casco = x; armario.talla(ficha.casco); luego(); })] : []),
    el('label', { className: 'par' }, el('span', { textContent: 'Cómo pelea' }), lista(Object.entries(LUCHAS).map(([k, x]) => [k, x.titulo]), estiloDe(ficha), v => { ficha.estilo = v as Estilo; const suyas = LUCHAS[ficha.estilo].armas; if (!suyas.includes(ficha.arma)) ficha.arma = suyas[0] as Arma; hoja(); void ropa(); }, 'Cómo pelea')),
    ...LUCHAS[estiloDe(ficha)].armas.length > 1 ? [el('label', { className: 'par' }, el('span', { textContent: 'Arma' }), lista(LUCHAS[estiloDe(ficha)].armas.map(a => [a, ARMAS[a as Arma]]), ficha.arma, v => { ficha.arma = v as Arma; void ropa(); }, 'Arma en la mano'))] : []],
  colores: () => [el('label', { className: 'par' }, el('span', { textContent: 'Se aplica a' }), lista([['', 'Todo'], ...LISTA_SITIOS.filter(s => ficha.piezas[s]).map(s => [s, SITIOS[s].titulo] as [string, string])], donde, v => { donde = v as Sitio | ''; hoja(); }, 'Dónde se aplica el color')), ...(donde ? tonos(donde) : []), ...(donde ? [] : Object.keys(COLORES) as Tinte[]).map(k => { const fijo = k === 'piel' || k === 'malla', base = fijo ? BASE[k as keyof typeof BASE] : '#8a8f9a', puesto = fijo ? ficha.colores[k] !== base : !!ficha.colores[k], quita = el('button', { className: 'texto', textContent: 'Original', hidden: !puesto, onclick: () => { if (fijo) ficha.colores[k] = base; else delete ficha.colores[k]; colores(); hoja(); } });
    return el('div', { className: 'tinte' }, el('span', { textContent: COLORES[k] }), quita, el('input', { type: 'color', value: ficha.colores[k] ?? base, atr: { 'aria-label': 'Color de ' + COLORES[k].toLowerCase() }, oninput: e => { ficha.colores[k] = (e.target as HTMLInputElement).value; quita.hidden = false; colores(); } })); }), el('p', { className: 'nota', textContent: 'Cada color cambia todas las piezas de ese material y conserva su dibujo y su desgaste.' })]
};
function hoja() { if (donde && !ficha.piezas[donde]) donde = ''; const h = $('hoja'), arriba = h.dataset.p === pestana ? h.scrollTop : 0; h.dataset.p = pestana; h.replaceChildren(...HOJAS[pestana]()); h.scrollTop = arriba; for (const b of $('pestanas').children) { const si = (b as HTMLElement).dataset.p === pestana; b.setAttribute('aria-selected', String(si)); (b as HTMLElement).tabIndex = si ? 0 : -1; } }
function azar() { const uno = <T,>(l: readonly T[]) => l[Math.floor(Math.random() * l.length)]; ficha.piezas = {}; for (const s of LISTA_SITIOS) if (!['capa', 'llevadas', 'pelo'].includes(s) || Math.random() < .5) ficha.piezas[s] = uno(HAY[s]); if (ficha.piezas.cabeza) delete ficha.piezas.pelo; /* el haori y el kimono ya cubren hombros y cintura: una placa de otro traje los atravesaría */ const t = ficha.piezas.torso; if (t && CIERRAN.includes(t)) { ficha.piezas.cintura = t; if (HAY.hombros.includes(t)) ficha.piezas.hombros = t; else delete ficha.piezas.hombros; } hoja(); void ropa(); }

// --- vistas y animaciones
function encuadra(v: string) {
  const a = yo.medidas.alto, dist = v === 'rostro' ? 1.35 : 2.45 * a, y = v === 'rostro' ? a * .925 : a * .5, g = { frente: .32, perfil: Math.PI / 2, espalda: Math.PI, rostro: .28 }[v] ?? 0; void control.setLookAt(Math.sin(g) * dist, y + dist * .06, Math.cos(g) * dist, 0, y, 0, true);
}
$('vistas').onclick = e => { const v = (e.target as HTMLElement).dataset.v; if (v) encuadra(v); };
const NOMBRES: [string, string][] = [['Idle_Loop', 'Reposo'], ['Sword_Idle', 'En guardia'], ['Walk_Loop', 'Andar'], ['Jog_Fwd_Loop', 'Trotar'], ['Sprint_Loop', 'Correr'], ['Sword_Block', 'Bloqueo'], ['Roll', 'Voltereta'], ['Hit_Chest', 'Encajar un golpe'], ['Death01', 'Caer']];
const elegidas = NOMBRES.filter(([c]) => clips.has(c)); let ofrecido: Estilo | undefined;
/** la lista de animaciones: las comunes y los golpes del estilo */
function ofrece(e: Estilo) { if (e === ofrecido) return; ofrecido = e; const s = $<HTMLSelectElement>('clip'), v = s.value; s.replaceChildren(...elegidas.map(([c, t]) => new Option(t, c)), el('optgroup', { atr: { label: LUCHAS[e].titulo } }, ...golpesDe(e).map(([c, t]) => new Option(t, c)))); s.value = [...s.options].some(o => o.value === v) ? v : elegidas[0][0]; if (anima.clip !== s.value && !probando) anima.pon(s.value, .2); }
 $<HTMLSelectElement>('clip').onchange = e => anima.pon((e.target as HTMLSelectElement).value, .2);

// --- prueba
function prueba_(si: boolean) {
  probando = si; mando.activo = si; mando.limpia(); control.enabled = !si; document.body.classList.toggle('prueba', si); $('ayuda').hidden = !si; $('vistas').hidden = si; $('clip').hidden = si; $('probar').textContent = si ? 'Volver al taller' : 'Probar en el coliseo'; $('probar').blur();
  if (si) { if (descubierto) elige('cuerpo'); sonido.enciende(); prueba.empieza(); control.maxDistance = 11; void control.setLookAt(0, 2.5, 5.2, 0, 1.15, 0, true); pintor.domElement.focus(); } else { if (document.pointerLockElement) document.exitPointerLock(); prueba.acaba(); anima.pon($<HTMLSelectElement>('clip').value, .1); encuadra('frente'); } mide();
}
$('probar').onclick = () => prueba_(!probando); addEventListener('keydown', e => { if (e.code === 'Escape' && probando) prueba_(false); });

// --- guardar y abrir. En local, el servidor de desarrollo las deja en salida/fichas; en la web se descargan.
$<HTMLInputElement>('nombre').oninput = e => { ficha.nombre = (e.target as HTMLInputElement).value; recuerda(); };
const LOCAL = import.meta.env.DEV;
async function guardadas() { if (!LOCAL) return; try { const l = await (await fetch('/fichas')).json() as string[]; const s = $<HTMLSelectElement>('guardadas'); s.replaceChildren(new Option('Personajes guardados', ''), ...l.map(n => new Option(n, n))); s.hidden = !l.length; } catch { /* sin servidor local no hay lista */ } }
$('guardar').onclick = async () => {
  const n = limpia(ficha.nombre); if (!n) { avisa('Escribe un nombre para guardarlo.', true); $('nombre').focus(); return; } if (RESERVADOS.has(n)) { avisa(`«${n}» ya es un personaje del juego. Elige otro nombre.`, true); $('nombre').focus(); return; }
  const texto = JSON.stringify(ficha, null, 2) + '\n';
  if (LOCAL) try { const r = await fetch('/fichas/' + n, { method: 'POST', headers: { 'content-type': 'application/json' }, body: texto }); if (!r.ok) throw new Error(await r.text()); avisa(['Guardado. Pide a Claude o a Codex que lo termine:', el('code', { textContent: `Termina el personaje ${n}` })]); await guardadas(); return; } catch (e) { console.error(e); avisa('No se ha podido guardar en el proyecto. Lo descargo.', true); }
  const u = URL.createObjectURL(new Blob([texto], { type: 'application/json' })); el('a', { href: u, download: n + '.json' }).click(); setTimeout(() => URL.revokeObjectURL(u), 1e4); if (!LOCAL) avisa(`Descargado como ${n}.json. Con «Abrir» puedes seguir otro día.`);
};
async function pon(x: unknown) { try { ficha = lee(x); avisa(''); await todo(); } catch (e) { avisa((e as Error).message, true); } }
$('abrir').onclick = () => $('archivo').click(); $<HTMLInputElement>('archivo').onchange = async e => { const i = e.target as HTMLInputElement, f = i.files?.[0]; i.value = ''; if (!f) return; let x: unknown; try { x = JSON.parse(await f.text()); } catch { avisa('Ese archivo no se puede leer. Tiene que ser una ficha .json guardada desde aquí.', true); return; } await pon(x); };
$<HTMLSelectElement>('guardadas').onchange = async e => { const s = e.target as HTMLSelectElement, n = s.value; s.value = ''; if (n) try { await pon(await (await fetch('/fichas/' + n)).json()); } catch { avisa('No se ha podido abrir ese personaje.', true); } };
let seguro = 0; $('nuevo').onclick = () => { if (Date.now() - seguro > 4000) { seguro = Date.now(); avisa('Se perderá lo que no hayas guardado. Pulsa otra vez para empezar de cero.'); return; } seguro = 0; ficha = nueva(ficha.cuerpo.sexo); avisa(''); void todo(); };

// --- bucle
const mide = () => { const w = Math.max(1, vista.clientWidth), h = Math.max(1, vista.clientHeight); pintor.setSize(w, h); camara.aspect = w / h; camara.updateProjectionMatrix(); }; new ResizeObserver(mide).observe(vista); mide();
const reloj = new THREE.Timer(); let paso = 0;
function avanza(dt: number) {
  if (probando) { prueba.avanza(dt, mando, control.azimuthAngle + Math.PI); void control.rotate(mando.giraX, -mando.giraY * .6, true); mando.giraX = mando.giraY = 0; void control.moveTo(prueba.pos.x, 1.15, prueba.pos.z, true); } else anima.t = (anima.t + dt) % anima.dura();
  anima.pinta(dt); prueba.munecosAvanzan(dt); control.update(dt);
  for (let i = cifras.length - 1; i >= 0; i--) { const c = cifras[i]; c.t += dt; ve.copy(c.en); ve.y += c.t * .7; ve.project(camara); c.e.style.transform = `translate(${(ve.x * .5 + .5) * vista.clientWidth}px,${(-ve.y * .5 + .5) * vista.clientHeight}px) translate(-50%,-50%)`; c.e.style.opacity = String(Math.min(1, (.9 - c.t) * 4)); if (c.t > .9 || ve.z > 1) { c.e.remove(); cifras.splice(i, 1); } }
}
anima.pon('Idle_Loop', 0); await todo(); encuadra('frente'); control.update(10); void guardadas(); $('carga').remove();
pintor.setAnimationLoop(t => { reloj.update(t); paso = Math.min(reloj.getDelta(), .05); avanza(paso); pintor.render(escena, camara); });
Object.assign(window, { creador: { THREE, get ficha() { return ficha; }, pon, yo, anima, armario, control, prueba, prueba_, elige, encuadra, avanza, pinta: () => pintor.render(escena, camara), pintor, clips, pisa, molde, mando } });
