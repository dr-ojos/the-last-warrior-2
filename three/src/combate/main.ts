// El combate: une las reglas (paso fijo de 1/120 s) con lo que se ve y se oye.
import * as THREE from 'three';
import { COLORES, Efectos, PISO } from './efectos';
import { Escenario } from './escena';
import { Especial } from './especial';
import type { Reflector } from 'three/addons/objects/Reflector.js';
import { CAPA_AIRE } from './impetu';
import { equipa, Taller, type Figura } from './figura';
import { Interfaz } from './interfaz';
import { Mando } from './mando';
import { elenco } from './elenco';
import { DATOS, ESTILOS, esEstilo, PREFIJO, type Estilo } from './estilos';
import { ATAQUES, FICHAS, Partida, PESADO, type Ataque, type Heroe, type Luchador, type Orden, type Suceso } from './reglas';
import { CamaraSenda, RUMBO } from './camara-senda';
import { Travesia, tramo, type Etapa } from './travesia';
import { Distrito } from './distrito';
import { talismanes } from './amuletos';
import { planoDistrito } from './plano-distrito';
import { Sonido, type Ruido } from './sonido';
import { DT, RelojDeCombate } from './reloj';
import { FuegoVerdugo } from './verdugo-fuego';
import { Mundo } from './mundo';
import { cargaMundo } from './mundo-datos';
import { Dragon, RELATO, type Viaje } from './dragon';
import { RELATO_CAPITAL } from './capital';
import { lugarDe, presenta } from '../inicio/datos';

const simulacion = new RelojDeCombate(), $ = (id: string) => document.getElementById(id)!;
const mundo = new Escenario(), ui = new Interfaz(), sonido = new Sonido(), mando = new Mando(mundo.pintor.domElement);
const modo = new URLSearchParams(location.search).get('modo');
/** con quién se juega: ?heroe=rai, xiake, ronin, ren, kira o capitana; sin nada, el Último Guerrero. Ronin se llama `errante` por dentro: aquí «ronin» ya era la armadura del Último Guerrero. */
const { heroe, vestido } = elenco(new URLSearchParams(location.search)); if (vestido) equipa(vestido);
/** de quién es el especial que se hace */ const tecnica = heroe;
/** ?modo=coliseo&duelo=verdugo: un combate de prueba contra un jefe que no está en ninguna oleada */ const duelo = modo === 'coliseo' && new URLSearchParams(location.search).get('duelo') === 'verdugo';
const aventura = modo === 'senda', historia = !modo || modo === 'historia';
/** La Senda del Dragón: va sobre el mundo abierto, con sus propios datos, reglas y luz */ const capital = modo === 'capital', senda = modo === 'dragon' || capital;   // la capital es la ciudad a la que baja la senda: mismas reglas, otro lugar
const abierto = modo === 'mundo' || senda;
const ciudad = historia || modo === 'ciudad' || abierto;
let zona = new URLSearchParams(location.search).get('zona') ?? undefined;
const terreno = abierto ? await cargaMundo((await import('./mundo-escena')).leeDe(capital ? 'capital' : senda ? 'dragon' : 'mundo')).catch(e => { $('carga-texto').textContent = `No se pudo cargar el mundo. Ejecuta «sh taller.sh ${capital ? 'capital' : senda ? 'dragon' : 'mundo'}» y recarga.`; throw e; }) : undefined;
/** el viaje de La Senda del Dragón se conserva entre partidas */
const VIAJE = capital ? 'tlw2-capital-del-dragon' : 'tlw2-senda-del-dragon'; let viaje: Viaje | undefined; if (senda) try { viaje = JSON.parse(localStorage.getItem(VIAJE) ?? 'null') ?? undefined; } catch { /* sin almacén, se empieza en la playa */ }
function guarda(v?: Viaje) { viaje = v; try { if (v) localStorage.setItem(VIAJE, JSON.stringify(v)); else localStorage.removeItem(VIAJE); } catch { /* se sigue jugando sin guardar */ } }
const amuletos = ciudad && !senda ? talismanes(mundo.escena) : undefined;
const planoAbierto = terreno && !senda ? (await import('./plano-mundo')).planoMundo($('mapa'), terreno) : undefined;
const planoSenda = terreno && senda ? await import('./dragon-plano').then(m => m.planoDragon($('mapa'), terreno, capital ? m.TINTAS.neon : undefined)) : undefined;
const plano = ciudad && !abierto ? planoDistrito($('mapa')) : undefined;
function partida() {
  const semilla = Date.now() & 0xffff;
  const p = terreno && senda ? new Dragon(semilla, terreno, viaje, capital ? RELATO_CAPITAL : RELATO) : terreno ? new Mundo(semilla, terreno, zona) : ciudad ? new Distrito(semilla,historia?'templo':'avenida') : aventura ? new Travesia(semilla) : new Partida(semilla);
  p.encarna(heroe); if (duelo) p.oleadas = [['verdugo']]; return p;
}
let oteando = false, /** segundos de vista alzada al llegar a un capítulo */ alza = 0;
if (abierto) { addEventListener('keydown', e => { if (e.code === 'KeyR') oteando = true; }); addEventListener('keyup', e => { if (e.code === 'KeyR') oteando = false; }); addEventListener('blur', () => { oteando = false; }); }
let camino: ((p:Travesia)=>void) | undefined;
let etapa: Etapa | undefined;
let p = partida(), figuras = new Map<number, Figura>(), jugando = false, pausado = false, fin = 0, efectos: Efectos, fragua: FuegoVerdugo | undefined, especial: Especial, acerca = 0, taller: Taller, reserva: Figura[] = [];
const luzSuelo = new THREE.Color();
/** Cómo suena el especial de cada estilo: en cada pasada y al empezar el remate. Ruido, volumen, tono y cuánto sube el tono de una pasada a otra. */
const SUENA: Record<Estilo, Record<'pasa' | 'remate', [Ruido, number, number, number?][]>> = {
  espada: { pasa: [['corteFuerte', .8, 1.15], ['parada', .4, 1.5]], remate: [['caida', .5, .42], ['aviso', .5, .5]] },
  lanza: { pasa: [['corteFuerte', .45, .6, .05], ['golpeFuerte', .35, .75]], remate: [['aviso', .8, .42], ['corteFuerte', .5, .5]] },
  hacha: { pasa: [['corteFuerte', .5, .6]], remate: [['corteFuerte', .9, .52], ['caida', .35, .6]] },
  dobles: { pasa: [['corte', .55, 1.1, .05], ['corte', .4, 1.4, .05]], remate: [['corteFuerte', .8, .7], ['aviso', .4, .7]] },
  mandoble: { pasa: [['corteFuerte', .9, .48, .04], ['golpeFuerte', .45, .65]], remate: [['aviso', .8, .45], ['corteFuerte', .6, .42]] },
  marcial: { pasa: [['golpe', .55, .9, .05], ['corte', .3, .8]], remate: [['aviso', .7, .55], ['caida', .3, .5]] }
};
/** cuánto se inclina hacia arriba el estallido de cada golpe del cuerpo */
const SUBE: Record<string, number> = { ...Object.fromEntries(ESTILOS.flatMap(e => Object.entries(DATOS[e].aire).map(([n, [, , , sube]]) => [`${PREFIJO[e]}_${n}`, sube ? sube * 1.6 : .15]))), puno3: .9, dragon: 2.2, cap_rodilla: 1.1, cap_bota: .25, cap_carga: .2, cap_hombro: .12, pie1: .25, barrido: .35, rai_alzada: .9, rai_vuelo: 2.2, rai_patada: .25, rai_sentencia: 1.1, rai_embate: .12, rai_carga: .2, xia_grulla: .25, xia_escalera: 1.2, xia_marea: .15, xia_abanico: .3, err_empellon: .25, err_barre: .35, err_rechazo: .1, ren_patada: .25, ren_talon: .3, ren_tornado: .3, kir_patada: .25, kir_giro: .3, kir_luna: 1.8, kir_torbellino: .5, ren_replica: 1.1, ren_ascenso: 1.6, ver_cornada: 1.1, ver_garra: .1 };
/** los cortes y barridos a ras de suelo, y las patadas de frente, que dan en el vientre */
const suyos = (si: (a: Ataque) => boolean) => ESTILOS.flatMap(e => Object.entries(DATOS[e].ataques)).filter(([, a]) => si(a)).map(([n]) => n).join('|');
const BAJOS = new RegExp(`^(barrido|siega|rai_siega|xia_junco|err_raiz|err_barre|ren_siega|kir_cola|cap_rasante)$|^(${suyos(a => !!a.golpes[0].bajo)})$`), DE_FRENTE = new RegExp(`^(pie1|xia_grulla|err_empellon|ren_patada|kir_patada|cap_bota)$|^(${suyos(a => !!a.golpes[0].con?.startsWith('pie') && !!a.golpes[0].recto)})$`), DE_FUEGO = new RegExp(`^(verdugo|errante|ren|kira|capitana|${ESTILOS.join('|')})$`);
/** cómo suena el aire al cortar: grave cuanto más pesa el arma */ const TIMBRE: Record<string, number> = { rai: .86, errante: .80, ren: 1.18, lanza: 1.08, hacha: .74, dobles: 1.2, mandoble: .72, verdugo: .6 };
/** el golpe del ataque que está entrando ahora: en los de Rai se alternan escudo y espada */
function golpeDe(l?: Luchador) { const g = l?.ataque?.golpes; return g && (g.find(h => l!.tClip <= h.hasta + .02) ?? g.at(-1)); }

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
  const tipo = p.oleadas[p.oleada]?.[siguientes.length];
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
function enCalzada() { return p instanceof Travesia && p.etapa !== 'arena'; }
function deCamino() { return enCalzada() || (p instanceof Distrito && p.enCalle); }
let vista: CamaraSenda | undefined;
addEventListener('wheel', e => {
  if (!mando.activo || !deCamino() || e.ctrlKey) return;
  e.preventDefault();
  vista?.acerca(e.deltaY * (e.deltaMode === 1 ? 16 : e.deltaMode === 2 ? innerHeight : 1));
}, {passive:false});
function posicionInicial() {
  if (!(p instanceof Travesia || p instanceof Distrito)) return;
  vista = new CamaraSenda(abierto ? 30 : historia ? 33 : ciudad ? 28 : 24, abierto ? 52 : 34);
  mundo.giro = RUMBO;
  mundo.alto = .105;
  mundo.cota = ciudad ? p.yo.suelo ?? 0 : tramo(p.yo.z).y;
  mundo.sigue(p.yo.x,p.yo.z,1,undefined,vista.paso(0,false));
  figura(p.yo).raiz.position.y = mundo.cota;
  mundo.mundo?.salta();
  if (ciudad) figura(p.yo).cuerpo.alPisar = (pie,x,z) => {
    if (jugando && !pausado && p.yo.v > .35) sonido.salpica(enCampo(x,z) ? vadea(p.yo) ? .9 : 0 : mundo.ambiente.pisa(pie,x,z,p.yo.v),pie);
  };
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
    ui.lugar(etapa==='duelo' ? objetivo : objetivo+'  ·  '+distancia+' m');
  } else ui.lugar();
}
// En el mundo abierto cada luchador pisa a su altura; en los demás modos `pisado` es 0.
let pisado = 0;
function cotaSuelo(z:number) { return enCalzada() ? tramo(z).y : pisado; }
function enCampo(x:number,z:number) { return p instanceof Mundo && !p.terreno.enViejo(x,z); }
function vadea(l: Luchador) { return p instanceof Mundo && p.terreno.agua(l.x,l.z) - (l.suelo ?? 0) > .04; }
function moja(x:number,z:number,fuerza:number) { return !enCampo(x,z) && mundo.ambiente.contacto(x,z,fuerza); }
function cuenta(s: Suceso) {
  const de = 'de' in s ? p.buscar(s.de) : undefined, f = de && figura(de); pisado = (de ?? p.yo).suelo ?? 0;
  switch (s.tipo) {
    case 'corte': {
      if (!de?.ataque || !de.nombreAtaque) break; const i = de.ataque.golpes.findIndex(g => de.tClip <= g.hasta), caminos = taller.caminos.get(de.nombreAtaque)!;
      if (de.nombreAtaque === 'ver_rugido') { fragua?.ruge(de); mundo.ambiente.impacto(de.x, de.z, true, false); mundo.sacude(.6); efectos.polvo(de.x, de.z, 16, cotaSuelo(de.z)); sonido.suena('aviso', .9, lado(de), .34); sonido.suena('caida', .7, lado(de), .5); break; }
      if (de.nombreAtaque !== 'punetazo') efectos.corte(de, caminos[i < 0 ? caminos.length - 1 : i], s.fuerte, COLORES[de.tipo]); if (s.fuerte && de !== p.yo) efectos.polvo(de.x, de.z, 5, cotaSuelo(de.z));
      const con = golpeDe(de)?.con, cuerpo = !!con, metal = con === 'escudo'; if (BAJOS.test(de.nombreAtaque) && !moja(de.x, de.z, 1.1)) efectos.polvo(de.x, de.z, 14, cotaSuelo(de.z));
      sonido.suena(s.fuerte ? 'corteFuerte' : 'corte', de === p.yo ? .55 : .4, lado(de), metal ? .62 : cuerpo ? .8 : TIMBRE[de.tipo] ?? 1); break;
    }
    case 'aviso': if (s.rojo) { sonido.suena('aviso', .7, lado(de!), .55); sonido.suena('parada', .35, lado(de!), .6); break; } f!.aviso = 1; sonido.suena('aviso', .28, lado(de!)); break;
    case 'golpe': {
      const a = p.buscar(s.a)!, y = 1.2 * FICHAS[a.tipo].escala, dir = Math.atan2(a.x - de!.x, a.z - de!.z), mio = a === p.yo; figura(a).destello = 1; figura(a).cuerpo.sacude(dir, s.fuerte || s.critico ? 1.15 : .75);
      const con = golpeDe(de)?.con, fuerte = s.fuerte || s.critico, metal = con === 'escudo', rai = de?.tipo === 'rai', xiake = de?.tipo === 'xiake';
      if (metal) efectos.impactoEscudo(s.x, cotaSuelo(s.z) + (de!.nombreAtaque === 'rai_yunque' || de!.nombreAtaque === 'rai_caida' ? .85 : 1.25) * FICHAS[a.tipo].escala, s.z, dir, fuerte, COLORES[de!.tipo], SUBE[de!.nombreAtaque!]); else if (DE_FUEGO.test(de!.tipo)) efectos.impactoFuego(s.x, (con ? (BAJOS.test(de!.nombreAtaque!) ? .3 : con.startsWith('pie') && !DE_FRENTE.test(de!.nombreAtaque!) ? 1.35 : 1.25) * FICHAS[a.tipo].escala : BAJOS.test(de!.nombreAtaque ?? '') ? .4 : y) + pisado, s.z, dir, fuerte, de!.tipo, !!con, SUBE[de!.nombreAtaque!]); else if (con) efectos[xiake ? 'impactoTinta' : 'impactoSeco'](s.x, cotaSuelo(s.z) + (de!.nombreAtaque === 'barrido' ? .3 : con.startsWith('pie') && de!.nombreAtaque !== 'pie1' && de!.nombreAtaque !== 'xia_grulla' ? 1.35 : 1.25) * FICHAS[a.tipo].escala, s.z, dir, fuerte, COLORES[de!.tipo], SUBE[de!.nombreAtaque!]); else if (rai) efectos.impactoBronce(s.x, (de!.nombreAtaque === 'rai_siega' ? .45 : y) + pisado, s.z, dir, fuerte, COLORES.rai); else if (xiake) efectos.impactoLuna(s.x, (de!.nombreAtaque === 'xia_junco' ? .4 : y) + pisado, s.z, dir, fuerte, COLORES.xiake); else efectos.impacto(s.x, y + pisado, s.z, dir, fuerte, false);
      if (de?.tipo === 'verdugo') fragua?.prende(s.x, y + pisado, s.z, dir, fuerte);
      if (s.fuerte || s.critico || PESADO.test(de?.nombreAtaque ?? ''))
        mundo.ambiente.impacto(s.x,s.z,!rai && !xiake /* sus trajes claros devuelven mucha luz */,de === p.yo && heroe === 'guerrero');
      ui.cifra(a.x, y + .55 + pisado, a.z, String(s.dano), mio ? 'mia' : s.critico ? 'critica' : ''); mundo.sacude((mio ? .55 : s.fuerte || s.critico ? .5 : .22) * (con ? efectos.lejos : 1), dir); sonido.suena(fuerte ? 'golpeFuerte' : 'golpe', .75, lado(a), metal ? .74 : con ? .84 : rai ? .92 : 1); if (metal) sonido.suena(fuerte ? 'parada' : 'choque', fuerte ? .42 : .34, lado(a), .62); if (mio) ui.herida(); break;
    }
    case 'bloqueo': { const a = p.buscar(s.a)!; f!.cuerpo.sacude(Math.atan2(de!.x - a.x, de!.z - a.z), .55); figura(a).cuerpo.sacude(Math.atan2(a.x - de!.x, a.z - de!.z), .35); } efectos.impacto(s.x, 1.35 + pisado, s.z, Math.random() * 6.28, false, true); mundo.sacude(.2); sonido.suena('choque', .6, lado(de!)); break;
    case 'parada': mundo.ambiente.impacto(s.x,s.z,false,heroe === 'guerrero'); { const a = p.buscar(s.a)!; figura(a).cuerpo.sacude(Math.atan2(a.x - de!.x, a.z - de!.z), 1.2); f!.cuerpo.sacude(Math.atan2(de!.x - a.x, de!.z - a.z), .3); } efectos.impacto(s.x, 1.4 + pisado, s.z, Math.random() * 6.28, true, true); mundo.sacude(.5); sonido.suena('parada', .85); ui.cifra(de!.x, 2.1 + pisado, de!.z, p.contra > 0 ? '¡Contraataca!' : 'Parada', 'parada'); break;
    case 'rendido': figura(de!).aviso = 0; f!.cuerpo.sacude(de!.giro + Math.PI, 1.3); efectos.impacto(de!.x, 1.3 * FICHAS[de!.tipo].escala + pisado, de!.z, de!.giro, true, true); efectos.polvo(de!.x, de!.z, 8, cotaSuelo(de!.z)); mundo.sacude(.6, de!.giro + Math.PI); sonido.suena('parada', .9, lado(de!)); sonido.suena('caida', .3, lado(de!)); break;
    case 'remate': {
      const a = p.buscar(s.a)!, fin = s.n === 2, y = (fin ? 1 : .85) * FICHAS[a.tipo].escala, dir = p.remate?.dir ?? de!.giro; figura(a).destello = 1; if (!fin) figura(a).cuerpo.sacude(dir, 1.6);
      efectos.impacto(s.x, y + pisado, s.z, dir + (fin ? 0 : 1.1), true, false); efectos.impacto(s.x, y + .1 + pisado, s.z, dir, fin, true); if (fin) { mundo.ambiente.impacto(s.x, s.z, true, heroe === 'guerrero'); ui.cifra(a.x, y + .9 + pisado, a.z, String(s.dano), 'critica'); }
      mundo.sacude(fin ? .75 : .35, dir); sonido.suena('golpeFuerte', fin ? 1 : .7); if (fin) sonido.suena('parada', .4); break;
    }
    case 'abierto': ui.cifra(de!.x, 2.2 * FICHAS[de!.tipo].escala + pisado, de!.z, 'Abierto', 'critica'); sonido.suena('choque', .4, lado(de!), .8); break;
    case 'salta': efectos.polvo(de!.x, de!.z, 7, cotaSuelo(de!.z)); sonido.suena('corteFuerte', .3, 0, .8); break;
    case 'cae': f!.cuerpo.sacude(de!.giro, .5); mundo.sacude(.2); if (de!.ataque?.brinco && !moja(de!.x, de!.z, 1.1)) efectos.polvo(de!.x, de!.z, 7, cotaSuelo(de!.z)); break;                // el estruendo lo pone la hoja al dar en el suelo
    case 'suelo': {
      const c = COLORES[de!.tipo], cerca = Math.max(.25, 1 - Math.hypot(s.x - p.yo.x, s.z - p.yo.z) / 14);
      const mojado = !enCalzada() && (enCampo(s.x, s.z) ? vadea(de!) : mundo.ambiente.tajoSuelo(s.x, s.z, s.dir, s.fuerza, luzSuelo.set(c.cuerpo))); if (!deCamino() && s.fuerza > .8) mundo.losas.rompe(s.x, s.z, s.dir, s.fuerza); efectos.suelo(s.x, s.z, s.dir, s.fuerza, c, mojado, cotaSuelo(s.z)); if (de!.tipo === 'verdugo') { fragua?.clava(de!, s.x, s.z, s.dir, s.fuerza); mundo.ambiente.impacto(s.x, s.z, s.fuerza > 1, false); }
      mundo.sacude(.42 * s.fuerza * cerca, s.dir); sonido.suena('caida', .5 * s.fuerza * cerca, lado(s), 1.12 - .2 * s.fuerza); if (s.fuerza < .8) sonido.suena('choque', .25 * cerca, lado(s), .7); break;
    }
    case 'esquiva': if (de === p.yo) ui.cifra(de.x, 1.7 + pisado, de.z, p.contra > 0 ? '¡Contraataca!' : 'Esquivado', 'parada'); break;
    case 'rueda': if(enCalzada() || !moja(de!.x,de!.z,1.1)) efectos.polvo(de!.x, de!.z, 6, cotaSuelo(de!.z)); sonido.suena('corte', .22); break;
    case 'muerte': efectos.impacto(de!.x, 1.1 + pisado, de!.z, de!.giro + Math.PI, true, false); sonido.suena('caida', .35, lado(de!)); efectos.polvo(de!.x, de!.z, 8, cotaSuelo(de!.z)); break;
    case 'furia': ui.cifra(de!.x, 2.35 * FICHAS[de!.tipo].escala + pisado, de!.z, FICHAS[de!.tipo].furia!.grito, 'critica'); efectos.polvo(de!.x, de!.z, 14, cotaSuelo(de!.z)); mundo.sacude(.45); sonido.suena('aviso', .7, lado(de!), .5); sonido.suena('caida', .35, lado(de!), .6); break;
    case 'especial': especial.empieza([figura(p.yo), ...p.rivales.map(figura)], p); efectos.polvo(de!.x, de!.z, 3, cotaSuelo(de!.z)); ui.tecnica(true); sonido.suena('aviso', .8, 0, .5); sonido.suena('corteFuerte', .5, 0, .45); break;
    case 'negado': if (s.motivo === 'espiritu') ui.negado(); else ui.cifra(de!.x, 2 + pisado, de!.z, 'Sin rival cerca', 'parada'); break;
    case 'cruce': especial.cruce(p, s.n, cotaSuelo(de!.z), Math.sqrt(efectos.lejos)); if (esEstilo(tecnica)) { const s0 = SUENA[tecnica]; if (s.n === p.tecnica.cruces) { ui.tecnica(false); for (const [n, v, tono] of s0.remate) sonido.suena(n, v, 0, tono); } else for (const [n, v, tono, sube] of s0.pasa) sonido.suena(n, v, s.n % 2 ? .4 : -.4, tono + s.n * (sube ?? 0)); }
      else if (tecnica === 'rai') { if (s.n === p.tecnica.cruces) { ui.tecnica(false); sonido.suena('corteFuerte', .9, 0, .55); } else { sonido.suena('parada', .45, s.n % 2 ? .4 : -.4, .6 + s.n * .05); sonido.suena('golpeFuerte', .5, 0, .8); } }
      else if (tecnica === 'xiake') { if (s.n === p.tecnica.cruces) { ui.tecnica(false); sonido.suena('aviso', .7, 0, .6); sonido.suena('corteFuerte', .5, 0, .5); } else { sonido.suena('corte', .55, s.n % 2 ? .5 : -.5, 1.05 + s.n * .04); sonido.suena('parada', .30, s.n % 2 ? .5 : -.5, 1.3 + s.n * .06); } }
      else if (tecnica === 'errante') { if (s.n === p.tecnica.cruces) { ui.tecnica(false); sonido.suena('aviso', .8, 0, .42); sonido.suena('caida', .5, 0, .5); } else sonido.suena('corteFuerte', .4, s.n % 2 ? .5 : -.5, .55 + s.n * .03); }
      else if (tecnica === 'ren') { if (s.n === p.tecnica.cruces) { ui.tecnica(false); sonido.suena('corteFuerte', .9, 0, .7); sonido.suena('parada', .3, 0, 1.3); } else { sonido.suena('corte', .55, s.n % 2 ? .5 : -.5, 1.2 + s.n * .05); sonido.suena('corte', .35, s.n % 2 ? -.4 : .4, 1.45 + s.n * .05); } }
      else if (tecnica === 'kira') { if (s.n === p.tecnica.cruces) { ui.tecnica(false); sonido.suena('aviso', .6, 0, .55); sonido.suena('corteFuerte', .8, 0, .62); } else { sonido.suena('corteFuerte', .5, s.n % 2 ? .5 : -.5, .9 + s.n * .05); sonido.suena('golpeFuerte', .3, 0, .7); } }
      else if (tecnica === 'capitana') { if (s.n === p.tecnica.cruces) { ui.tecnica(false); sonido.suena('aviso', .7, 0, .5); sonido.suena('corteFuerte', .6, 0, .6); } else { sonido.suena('corte', .5, s.n % 2 ? .5 : -.5, .95 + s.n * .05); sonido.suena('golpeFuerte', .28, s.n % 2 ? .3 : -.3, .75 + s.n * .04); } }
      else if (s.n === p.tecnica.cruces) { ui.tecnica(false); sonido.suena('corteFuerte', .9, 0, .85); sonido.suena('parada', .3, 0, 1.5); } else sonido.suena('corte', .6, (s.n % 2 ? .5 : -.5), 1 + s.n * .07); mundo.sacude(.16); break;
    case 'estallido': especial.estalla(s.n, s.x, cotaSuelo(s.z), s.z, s.dir, Math.sqrt(efectos.lejos)); mundo.sacude(s.n === 2 ? .9 : .5, s.dir); sonido.suena('parada', .7, 0, .7 + s.n * .1); if (s.n === 2) { sonido.suena('caida', .9, 0, .7); sonido.suena('golpeFuerte', 1, 0, .7); } break;
    case 'cansado': ui.cansancio(); break;
    case 'oleada': { const n = p.vivos(), jefe = n.map(r => FICHAS[r.tipo]).find(f => f.jefe); ui.anuncia(jefe ? jefe.nombre : `Oleada ${s.numero}`, jefe ? jefe.jefe : n.length === 1 ? 'Un rival' : `${n.length} rivales`); break; }
    case 'victoria': fin = 1.2; break;
    case 'derrota': fin = 2.2; break;
  }
}
/** lo que pasa en La Senda del Dragón y no es un golpe: sellos, descansos, amuletos, corrientes y capítulos */
function sigueSenda(v: Dragon) {
  const S = v.senda, { x, z } = v.yo, y = v.yo.suelo ?? 0; let salva = false;
  for (const h of v.recogeHechos()) {
    if (h.tipo === 'capitulo' && jugando) { ui.anuncia(S.capitulos[h.n].nombre, `Capítulo ${h.n + 1} de ${S.capitulos.length}`, 3); sonido.suena('aviso', .4, 0, .5); if (!matchMedia('(prefers-reduced-motion: reduce)').matches) alza = 2.6; }
    if (h.tipo === 'lugar') { salva = true; const q = S.lugares![h.n]; if (jugando) { ui.anuncia(q.nombre, `${q.frase} · Lugar ${v.lugares.size} de ${S.lugares!.length}`, 3); sonido.suena('parada', .4, 0, .8); if (!matchMedia('(prefers-reduced-motion: reduce)').matches && !v.batalla) alza = 2.2; } }
    if (h.tipo === 'descanso') { salva = true; sonido.suena('parada', .35, 0, .5); }
    if (h.tipo === 'sello') { salva = true; mundo.mundo?.ruge?.(); mundo.sacude(.5); sonido.suena('parada', .8, 0, .45); sonido.suena('caida', .5, 0, .5); const s = S.sellos[h.n]; efectos.impacto(s.x, s.y + 3, s.z, 0, true, true); }
    if (h.tipo === 'puerta') { mundo.sacude(.7); sonido.suena('caida', .8, 0, .42); }
    if (h.tipo === 'amuleto') { salva = true; efectos.impacto(x, y + 1.1, z, 0, false, true); sonido.suena('parada', .5, 0, 1.4); }
    if (h.tipo === 'viento') { sonido.suena('corteFuerte', .5, 0, .4); sonido.suena('corte', .4, 0, .5); }
    if (h.tipo === 'refuerzos') { sonido.suena('aviso', .7, 0, .6); mundo.sacude(.2); }
    if (h.tipo === 'conquista') { salva = true; sonido.suena('parada', .5, 0, .7); }
  }
  if (salva) guarda(v.viaje);
}
/** elegir a qué descanso ya visto se vuelve, desde la pausa */
const viajes = document.createElement('select'); viajes.className = 'placa'; viajes.setAttribute('aria-label', 'Viajar a un descanso ya visitado');
viajes.onchange = () => { const n = Number(viajes.value); if (viajes.value && p instanceof Dragon && p.viaja(n)) { guarda(p.viaje); mundo.cota = p.yo.suelo ?? 0; mundo.mundo?.salta(); figura(p.yo).cuerpo.alPisar = undefined; posicionInicial(); pausa(false); } };
function preparaViajes() { if (!(p instanceof Dragon)) return; const v = p; viajes.replaceChildren(new Option(v.batalla ? 'No se viaja en pleno combate' : 'Viajar a un descanso…', ''), ...v.senda.descansos.flatMap((d, i) => v.vistos.has(i) ? [new Option(d.nombre, String(i))] : [])); viajes.disabled = !!v.batalla || !v.enCalle; }
/** tras vencer, el camino sigue: de la cumbre de la senda se baja a la capital, y de la capital se vuelve a la senda */
function enlaza() {
  if (document.getElementById('sigue-viaje')) return; const a = document.createElement('a'), u = new URL(location.href); u.searchParams.set('modo', capital ? 'dragon' : 'capital'); a.id = 'sigue-viaje'; a.className = capital ? 'placa' : 'principal'; a.href = u.href; a.textContent = capital ? 'Volver a La Senda del Dragón' : 'Bajar a la Capital del Dragón'; const b = $('otra'); if (capital) b.after(a); else { b.before(a); b.className = 'placa'; }
}
function suelta() { mando.limpia(); mando.activo = false; if (document.pointerLockElement) document.exitPointerLock(); }
function atrapa() { void Promise.resolve(mundo.pintor.domElement.requestPointerLock?.()).catch(() => {}); }
/** Tras caer en el mundo abierto se vuelve a la zona, con los campos ya conquistados. */
function continua() {
  if (p instanceof Dragon) { if (p.fase === 'victoria') guarda(); else if (jugando || p.fase === 'derrota') guarda(p.viaje); return undefined; }
  if (!(p instanceof Mundo) || p.fase !== 'derrota') return;
  const q = new Mundo(Date.now() & 0xffff, p.terreno, p.terreno.zona(p.yo.x, p.yo.z)?.id ?? zona);
  p.vencidos.forEach(n => q.vencidos.add(n));
  return q;
}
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
  figuras.forEach(f => f.suelta()); figuras = new Map(); ui.limpia(); efectos.limpia(); fragua?.limpia(); especial.limpia(); acerca = 0; ui.cine(false); ui.tecnica(false); p = continua() ?? partida(); fin = 0; simulacion.reinicia(); mundo.giro = Math.PI; mundo.alto = .105; jugando = true; pausado = false; mando.limpia(); mando.activo = true; sonido.enciende(ciudad && !senda); ui.pantalla(); posicionInicial(); atrapa();
}
function pausa(si: boolean) { if (!jugando || fin > 0 || p.fase === 'derrota' || p.fase === 'victoria' || pausado === si) return; pausado = si; sonido.pausaAgua(si); if (si) { suelta(); preparaViajes(); ui.pantalla('pausa'); $('sigue').focus(); } else { ui.pantalla(); mando.activo = true; atrapa(); } }

// La mirada y las estelas consumen los valores inmediatamente. Evitar crear
// matrices, listas de candidatos y vectores por luchador en cada dibujo.
const mirada = new THREE.Vector3(), marcoGolpe = new THREE.Matrix4();
function cara(l: Luchador) {
  return mirada.set(l.x, 1.5 * FICHAS[l.tipo].escala + (l.suelo ?? 0), l.z);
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
    if (n) { const o = orden ?? mando.lee(mundo.giro, n * DT); if (!deCamino()) { mundo.giro += mando.giraX; mundo.alto += mando.giraY; } mando.giraX = mando.giraY = 0; for (let i = 0; i < n; i++) { p.paso(DT, o); o.ligero = o.fuerte = o.arma = o.puno = o.pie = o.tecnica = o.esquivar = o.fijar = o.especial = false; for (const s of p.recoge()) cuenta(s); } }
    if (fin > 0 && (fin -= dt) <= 0) { jugando = false; suelta(); ui.fin(p.fase === 'victoria', p); if (p instanceof Dragon && p.fase === 'victoria') { $('fin-texto').textContent = `${capital ? 'Kurogane ha caído y la ciudad respira.' : 'Kitsune ha caído y el dragón vela en paz. Al otro lado de la montaña brilla una ciudad.'} Conquistaste ${p.senda.explanadas.filter(n => (p as Dragon).vencidos.has(n)).length} de ${p.senda.explanadas.length} explanadas y hallaste ${p.amuletos.size} de ${p.senda.amuletos.length} amuletos.`; $('otra').textContent = 'Empezar otro viaje'; enlaza(); } else if(p instanceof Distrito && (p.enCalle || senda)) $('fin-texto').textContent=senda?'Has caído. Vuelves al último descanso con todo lo conquistado.':abierto?'Has caído. Vuelves a la zona en la que estabas y conservas lo conquistado.':'Has caído en el suburbio. Prueba otro camino desde el templo.'; if (enCalzada()) $('fin-texto').textContent='El centinela todavía guarda el paso.'; }
  }
  const quieto = p.pausa > 0 || pausado, suave = quieto ? 0 : jugando ? dt * p.compas : dt; if (!jugando) p.yo.tClip += dt;
  mundo.ambiente.avanza(pausado ? 0 : dt, p.oleada); if (!pausado) mundo.losas.avanza(dt);
  if (jugando && !quieto && !enCalzada() && !enCampo(p.yo.x,p.yo.z)) {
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
  if (p instanceof Mundo) {
    // La cámara sigue los peldaños sin copiar cada escalón; el cuerpo, casi al momento.
    pisado = PISO.value = p.yo.suelo ?? 0;
    mundo.cota += (pisado - mundo.cota) * (1 - Math.exp(-9 * dt));
    if (mundo.mundo) { alza = Math.max(0, alza - dt); mundo.mundo.otea = !jugando && senda ? .8 : jugando && p.enCalle && !p.batalla ? oteando ? 1 : alza ? .55 : 0 : 0; }
    if (p instanceof Dragon) { mundo.mundo?.viaje!(p, dt); sigueSenda(p); }
  }
  if (!pausado) for (const f of figuras.values()) f.destello = Math.max(0, f.destello - Math.max(0, dt - suave) * 9);      // el destello no espera a la pausa
  for (const [id, f] of figuras) if (!p.buscar(id)) { f.suelta(); figuras.delete(id); }
  if (!ciudad && !aventura && !jugando && !pausado && p.fase === 'descanso') mundo.giro += dt * .08;
  // con la cámara alta de la calzada los golpes del cuerpo crecen para que se lean
  efectos.lejos = THREE.MathUtils.clamp((mundo.camara.position.distanceTo(figura(p.yo).raiz.position) / 6.5) ** .42, 1, 1.9); efectos.impetu.ojo.copy(mundo.camara.position); efectos.impetu.cota = cotaSuelo(p.yo.z);
  if (golpeDe(p.yo)?.con && p.yo.ataque!.golpes[0].con && jugando && !quieto) { const m = marco(p.yo), c = taller.caminos.get(p.yo.nombreAtaque!)?.[0]; if (m && c) efectos.arde(p.yo, c, m, p.tiempo - antes, COLORES[p.yo.tipo]); }
  if (fragua && !pausado) { for (const r of p.rivales) if (r.tipo === 'verdugo') fragua.sigue(figura(r), r, paso); fragua.paso(dt, jugando ? p.tiempo - antes : dt); }
  efectos.paso(pausado ? 0 : dt, jugando ? p.tiempo - antes : pausado ? 0 : dt, marco);
  if (!pausado) especial.paso(p, figura(p.yo), dt, jugando ? p.tiempo - antes : dt, Math.sqrt(efectos.lejos));
  const r = p.fijado !== undefined ? p.buscar(p.fijado) : undefined; mundo.sube = p.yo.y;
  if (!pausado) {
    const alta = vista?.paso(dt,!deCamino(),p.yo.x,p.yo.z);
    // desde la cámara alta no hay corte de plano: se acerca un tercio mientras dura
    acerca += ((p.especial && !p.especial.tandas ? .34 : 0) - acerca) * (1 - Math.exp(-6 * dt)); if (alta) { mundo.giro += alta.giro; alta.radio *= 1 - acerca * alta.peso; }
    const objetivo = r && !deCamino() ? { x:r.x, z:r.z, alto:FICHAS[r.tipo].escala } : undefined;
    const plan = p.especial, medio = alta && plan?.cruces.length ? .6 * alta.peso : 0;      // desde arriba, el especial se encuadra entre el guerrero y los rivales
    mundo.sigue(p.yo.x + ((plan?.x ?? 0) - p.yo.x) * medio, p.yo.z + ((plan?.z ?? 0) - p.yo.z) * medio, dt, objetivo, alta);
    if (!alta?.peso) mundo.remata(p.remate && { x: p.remate.el[2] * .7 + p.yo.x * .3, z: p.remate.el[3] * .7 + p.yo.z * .3, dir: p.remate.dir }, dt);
    if (!deCamino()) especial.encuadra(p, mundo.camara, mundo.cota, dt, mundo); ui.cine(!!p.especial && !p.especial.tandas && !deCamino());
  }
  if (p instanceof Travesia) camino!(p);
  mundo.camara.updateMatrixWorld(); ui.paso(p, figuras, mundo.camara, dt, mundo.giro);
  if (p instanceof Travesia) sigueViaje(p); else if (!(p instanceof Distrito)) ui.lugar();
  if (p instanceof Distrito) {
    amuletos?.(p);
    if(p.aviso){ui.anuncia(...p.aviso);p.aviso=undefined;}
    const nombre=p instanceof Dragon ? p.enCalle ? planoSenda!(p) : undefined : p instanceof Mundo ? p.enCalle ? planoAbierto!(p) : undefined : plano?.(p);
    ui.lugar(nombre);
  }
  especial.prepara(mundo.pintor, mundo.camara); mundo.pinta();
  if (!deCamino() && jugando && !pausado && p.fase === 'descanso' && p.pausa <= 0) preparaRival();
}

try {
  const [, t, mapa] = await Promise.all([mundo.abre(ciudad, terreno), Taller.abre(duelo ? 'verdugo' : ciudad && !senda || capital ? 'kurogane' : 'kitsune', heroe), new THREE.TextureLoader().loadAsync(`${import.meta.env.BASE_URL}efectos/estela-acero.jpg`)]); taller = t; efectos = new Efectos(mapa); especial = new Especial(efectos); mundo.escena.add(efectos.grupo, especial.grupo); if (duelo) { fragua = new FuegoVerdugo(efectos); fragua.muestra(); mundo.escena.add(fragua.grupo); } mundo.camara.layers.enable(CAPA_AIRE);
  const menu = figura(p.yo); especial.viste(menu); if (tecnica === 'capitana') especial.formacion.graba(taller);
  // quién juega y dónde ya se eligió en la página de inicio (../inicio)
  const lugar = lugarDe(modo); ui.viste(presenta(new URLSearchParams(location.search)), lugar); document.title = `${lugar.nombre} · The Last Warrior 2`;
  document.body.classList.toggle('aventura', ciudad || aventura); if (aventura) camino = await (await import('./calzadas')).calzada(mundo);
  if (senda) { $('reinicia').textContent = 'Volver al último descanso'; $('reinicia').after(viajes); }
  if (ciudad || aventura) $('otra').textContent = capital ? 'Seguir el viaje' : senda ? 'Seguir la senda' : 'Reiniciar recorrido';
  especial.alImpactar = (x, z, dir) => cuenta({ tipo: 'suelo', de: p.yo.id, x, z, dir, fuerza: .75 });      // cada roca de Ronin toca de verdad el suelo
  mundo.ambiente.alCaer = (x, z) => { efectos.polvo(x, z, 12); mundo.sacude(.16); sonido.suena('caida', .22, lado({ x, z }), .85); };
  // Incluir la hoja completa al compilar ambas cámaras, incluso en pantallas estrechas.
  const visibles: THREE.Object3D[] = [];
  menu.espada.traverse(o => {
    if (o.frustumCulled) { visibles.push(o); o.frustumCulled = false; }
  });
  // El reflejo copia las capas de la cámara. Lo que se calcula sobre la pantalla (ondas, fuego del especial) saldría desplazado en los charcos.
  mundo.escena.traverse(o => { if ((o as Reflector).isReflector) (o as Reflector).getReflectionCamera(mundo.camara).layers.disable(CAPA_AIRE); });
  // se preparan ya los rivales y los efectos, para que el primer golpe no dé un tirón
  const previas = (['recluta', 'campeon', taller.jefe] as const).map(k => taller.crea(k)); previas.forEach(f => mundo.escena.add(f.raiz)); efectos.grupo.children.forEach(o => { o.visible = true; }); especial.muestra(true); mundo.sigue(0, 4, 1); posicionInicial(); especial.prepara(mundo.pintor, mundo.camara); await mundo.pintor.compileAsync(mundo.escena, mundo.camara); mundo.pinta();
  // El shinobi y el jefe tienen contornos y materiales distintos al desvanecerse.
  // Mantener también un shinobi opaco durante esta segunda pasada.
  for (const f of previas) if (f.tipo !== 'campeon') f.deshace(true);
  mundo.deshace(true);
  await mundo.pintor.compileAsync(mundo.escena, mundo.camara);
  mundo.pinta();
  mundo.deshace(false);
  previas.forEach(f => f.raiz.removeFromParent());
  reserva = [...previas, menu];
  efectos.grupo.children.slice(0, 16).forEach(o => { o.visible = false; });
  especial.muestra(false);
  for (const o of visibles) o.frustumCulled = true;
} catch (e) { $('carga-texto').textContent = ciudad ? 'No se pudo cargar la ciudad. Comprueba los modelos de combate y ejecuta «sh taller.sh ciudad».' : 'No se pudo cargar el combate. Genera los modelos con «sh taller.sh personaje guerrero», «sh taller.sh ocaso», «sh taller.sh arma katana», «sh taller.sh armadura <traje> --diseno <traje>» y «npm run armadura -- <traje>» (ronin, shinobi, kitsune y kurogane), y recarga.'; throw e; }

$('otra').onclick = empieza; $('sigue').onclick = () => pausa(false); $('reinicia').onclick = empieza;
const pintaSonido = () => { $('sonido').textContent = sonido.callado ? 'Sonido: no' : 'Sonido: sí'; }; $('sonido').onclick = () => { sonido.alterna(); pintaSonido(); }; pintaSonido();
addEventListener('keydown', e => {
  if (e.repeat) return; if (e.code === 'KeyN') { sonido.alterna(); pintaSonido(); } if (e.code === 'Escape') pausa(true);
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
if (import.meta.env.DEV) Object.assign(window, { combate: { get p() { return p; }, get figuras() { return figuras; }, get reserva() { return reserva; }, mundo, taller, ATAQUES, get especial() { return especial; }, estudio: async () => (await import("./estudio")).estudio((window as unknown as { combate: unknown }).combate), empieza, avanza, manual: (si: boolean) => { manual = si; } } });
// Todo listo: se quita el telón y empieza, salvo con ?directo, que deja el mando a las herramientas. Si se cambió de ventana mientras cargaba, espera en pausa.
$('carga').remove(); if (!(import.meta.env.DEV && new URLSearchParams(location.search).has('directo'))) { empieza(); if (!document.hasFocus()) pausa(true); }
