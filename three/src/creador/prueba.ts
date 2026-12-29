// Prueba de combate: el personaje se mueve por el coliseo y golpea a los dos maniquíes, que encajan, caen y se levantan.
// Los golpes, su compás y su alcance son los del juego (combate/reglas.ts). No hay rivales que ataquen ni aguante que gastar.
import * as THREE from 'three';
import { SkeletonUtils } from 'three/examples/jsm/Addons.js';
import { Movimientos } from '../combate/cuerpo.ts';
import { CARRERAS, rehechas } from '../combate/estilos/carrera.ts';
import { marciales } from '../combate/marcial.ts';
import type { Mando } from '../combate/mando.ts';
import { ATAQUES, type Boton, enCurva, HEROES, type Heroe, vuelo } from '../combate/reglas.ts';
import { Animador } from './animador.ts';
import { type Maniqui, type Molde } from './cuerpo.ts';
import { LIMITE } from './coliseo.ts';


const giro = (a: number, b: number) => { const d = (b - a) % (2 * Math.PI); return d > Math.PI ? d - 2 * Math.PI : d < -Math.PI ? d + 2 * Math.PI : d; };
/** Todas las animaciones: las del maniquí, con las carreras sin saltitos del combate, y los golpes de puño y pie. `pisa`: metros por segundo de cada carrera. */
export function animaciones(molde: Molde) {
  const copia = SkeletonUtils.clone(molde.escena), clips = new Map(molde.clips.map(c => [c.name, c])), pisa: Record<string, number> = {};
  for (const c of marciales(copia, molde.clips)) clips.set(c.name, c);
  const mov = new Movimientos(copia, molde.clips.filter(c => (CARRERAS as readonly string[]).includes(c.name)));
  for (const c of rehechas(mov)) { pisa[c.name] = mov.clips.get(c.name)!.pisa; clips.set(c.name, c); }
  return { clips, pisa };
}

export type Ruido = 'corte' | 'corteFuerte' | 'golpe' | 'golpeFuerte';
interface Muneco { yo: Maniqui; anima: Animador; vida: number; estado: 'quieto' | 'encaja' | 'cae' | 'sube'; vx: number; vz: number; espera: number }
const VIDA = 150;
export class Prueba {
  /** qué golpes usa: los de un estilo */ heroe: Heroe = 'espada';
  readonly pos = new THREE.Vector3(); rumbo = 0; private vel = new THREE.Vector2(); private golpe?: { nombre: string; t: number; dados: Set<string> }; private guardado?: { boton: Boton; t: number }; private rueda = -1; private dir = 0; private paso = 0; readonly munecos: Muneco[];
  private yo: Maniqui; private anima: Animador; private pisa: Record<string, number>; private suena: (r: Ruido, fuerza: number) => void; private cifra: (en: THREE.Vector3, dano: number, fuerte: boolean) => void;
  constructor(yo: Maniqui, anima: Animador, pisa: Record<string, number>, munecos: Maniqui[], clips: Map<string, THREE.AnimationClip>, suena: Prueba['suena'], cifra: Prueba['cifra']) {
    this.yo = yo; this.anima = anima; this.pisa = pisa; this.suena = suena; this.cifra = cifra;
    this.munecos = munecos.map(m => { const a = new Animador(m, clips); a.pon('Idle_Loop', 0, Math.random() * 2); return { yo: m, anima: a, vida: VIDA, estado: 'quieto', vx: 0, vz: 0, espera: 0 }; });
  }
  empieza() { this.pos.set(0, 0, 0); this.rumbo = Math.PI; this.vel.set(0, 0); this.golpe = this.guardado = undefined; this.rueda = -1; this.anima.pon('Sword_Idle', .2); }
  acaba() { this.pos.set(0, 0, 0); this.rumbo = 0; this.yo.grupo.position.set(0, 0, 0); this.yo.grupo.rotation.y = 0; this.golpe = undefined; this.rueda = -1; }
  private lanza(nombre: string) { const a = ATAQUES[nombre]; if (!a) return; const cerca = this.munecos.filter(m => m.estado !== 'cae').map(m => ({ m, d: m.yo.grupo.position.distanceTo(this.pos) })).sort((x, y) => x.d - y.d)[0]; if (cerca && cerca.d < 3.4) this.rumbo = Math.atan2(cerca.m.yo.grupo.position.x - this.pos.x, cerca.m.yo.grupo.position.z - this.pos.z); this.golpe = { nombre, t: 0, dados: new Set() }; this.guardado = undefined; this.anima.clip === a.clip ? this.anima.t = a.ini : this.anima.pon(a.clip, .09, a.ini); }
  avanza(dt: number, mando: Mando, camara: number) {
    const o = mando.lee(camara, dt), mueve = Math.hypot(o.mx, o.mz) > .1, boton = (['arma', 'fuerte', 'ligero', 'puno', 'pie', 'tecnica'] as const).find(b => o[b]), z = this.yo.zancada; let y = 0;
    if (boton) this.guardado = { boton, t: 0 }; else if (this.guardado && (this.guardado.t += dt) > .45) this.guardado = undefined;
    const corre = o.correr && this.vel.length() > 3;
    if (!this.golpe && this.rueda < 0) {
      if (o.esquivar) { this.rueda = 0; this.dir = mueve ? Math.atan2(o.mx, o.mz) : this.rumbo; this.rumbo = this.dir; this.anima.pon('Roll', .08); }
      else if (o.saltar) this.lanza(HEROES[this.heroe].salta);
      else if (this.guardado) { const b = this.guardado.boton, h = HEROES[this.heroe]; this.lanza(corre && (b === 'ligero' || b === 'arma') ? h.embiste : corre && b !== 'fuerte' ? h.arrolla : corre ? h.salta : h.inicia[b]); }
    }
    if (this.golpe) {
      const g = this.golpe, a = ATAQUES[g.nombre], antes = enCurva(a.curva, g.t); g.t += dt; const t = enCurva(a.curva, g.t); this.anima.t = t; this.vel.set(0, 0);
      if (a.avance) { const [t0, t1, m] = a.avance, k = Math.max(0, Math.min(t, t1) - Math.max(antes, t0)) / (t1 - t0) * m; this.pos.x += Math.sin(this.rumbo) * k; this.pos.z += Math.cos(this.rumbo) * k; }
      if (a.salto) y = vuelo(a.salto, g.t).y;
      a.golpes.forEach((h, i) => { if (t < h.desde - .04 || antes > h.hasta) return; if (!g.dados.has('aire' + i)) { g.dados.add('aire' + i); this.suena(h.fuerte ? 'corteFuerte' : 'corte', h.con ? .5 : .8); } this.munecos.forEach((m, j) => { if (!g.dados.has(`${i}-${j}`) && this.toca(m, h.alcance, h.arco)) { g.dados.add(`${i}-${j}`); this.encaja(m, h.dano, h.empuje, !!h.fuerte); } }); });
      const sigue = this.guardado && a.enlace !== undefined && t >= a.enlace ? a.sigue?.[this.guardado.boton] : undefined;
      if (sigue) this.lanza(sigue); else if (t >= a.fin || (a.libre !== undefined && t >= a.libre && (mueve || this.guardado || o.esquivar))) { this.golpe = undefined; this.anima.pon('Sword_Idle', .22); }
    } else if (this.rueda >= 0) {
      this.rueda += dt; const dura = Math.min(.85, this.anima.dura('Roll')); this.anima.t = this.rueda / dura * this.anima.dura('Roll'); const v = 4.6 * Math.max(0, 1 - this.rueda / dura * .75); this.pos.x += Math.sin(this.dir) * v * dt; this.pos.z += Math.cos(this.dir) * v * dt; if (this.rueda >= dura) { this.rueda = -1; this.anima.pon('Sword_Idle', .18); }
    } else {
      const clip = o.correr ? 'Sprint_Loop' : 'Jog_Fwd_Loop', meta = mueve ? this.pisa[clip] * z : 0, k = 1 - Math.exp(-dt * (mueve ? 9 : 13)); this.vel.x += ((mueve ? o.mx * meta : 0) - this.vel.x) * k; this.vel.y += ((mueve ? o.mz * meta : 0) - this.vel.y) * k; const v = this.vel.length(); this.pos.x += this.vel.x * dt; this.pos.z += this.vel.y * dt;
      if (v > .5) { this.rumbo += giro(this.rumbo, Math.atan2(this.vel.x, this.vel.y)) * (1 - Math.exp(-dt * 11)); const c = v > (this.pisa.Jog_Fwd_Loop + this.pisa.Sprint_Loop) / 2 * z ? 'Sprint_Loop' : v > this.pisa.Walk_Loop * z * 1.4 ? 'Jog_Fwd_Loop' : 'Walk_Loop', d = this.anima.dura(c); this.paso = (this.paso + dt * v / (this.pisa[c] * z) / d) % 1; this.anima.pon(c, .16); this.anima.t = this.paso * d; }
      else if (o.guardia) { this.anima.pon('Sword_Block', .1, 0); this.anima.t = Math.min(.35, this.anima.t + dt); }
      else { if (this.anima.clip !== 'Sword_Idle') this.anima.pon('Sword_Idle', .2); this.anima.t = (this.anima.t + dt) % this.anima.dura(); }
    }
    for (const m of this.munecos) { if (m.estado === 'cae') continue; const p = m.yo.grupo.position, d = Math.hypot(this.pos.x - p.x, this.pos.z - p.z); if (d < .62 && d > .001) { this.pos.x = p.x + (this.pos.x - p.x) / d * .62; this.pos.z = p.z + (this.pos.z - p.z) / d * .62; } }
    const r = Math.hypot(this.pos.x, this.pos.z); if (r > LIMITE) { this.pos.x *= LIMITE / r; this.pos.z *= LIMITE / r; }
    this.yo.grupo.position.set(this.pos.x, y, this.pos.z); this.yo.grupo.rotation.y += giro(this.yo.grupo.rotation.y, this.rumbo) * (1 - Math.exp(-dt * 20));
  }
  private toca(m: Muneco, alcance: number, arco: number) { if (m.estado === 'cae') return false; const p = m.yo.grupo.position, d = Math.hypot(p.x - this.pos.x, p.z - this.pos.z); return d < alcance * (.75 + .25 * this.yo.zancada) + .25 && (d < .7 || Math.abs(giro(this.rumbo, Math.atan2(p.x - this.pos.x, p.z - this.pos.z))) < arco); }
  private encaja(m: Muneco, dano: number, empuje: number, fuerte: boolean) {
    m.vida -= dano; const p = m.yo.grupo.position, d = Math.max(.01, Math.hypot(p.x - this.pos.x, p.z - this.pos.z)); m.vx = (p.x - this.pos.x) / d * empuje; m.vz = (p.z - this.pos.z) / d * empuje; m.yo.grupo.rotation.y = Math.atan2(this.pos.x - p.x, this.pos.z - p.z); this.suena(fuerte ? 'golpeFuerte' : 'golpe', 1); this.cifra(new THREE.Vector3(p.x, m.yo.medidas.alto + .1, p.z), dano, fuerte);
    m.estado = m.vida <= 0 ? 'cae' : 'encaja'; m.espera = 0; const c = m.vida <= 0 ? 'Death01' : fuerte ? 'Hit_Head' : 'Hit_Chest'; if (m.anima.clip === c) m.anima.t = 0; else m.anima.pon(c, .06);
  }
  /** Los maniquíes siguen vivos también mientras se crea el personaje. */
  munecosAvanzan(dt: number) {
    for (const m of this.munecos) {
      const p = m.yo.grupo.position, f = Math.exp(-dt * 6); p.x += m.vx * dt; p.z += m.vz * dt; m.vx *= f; m.vz *= f; const r = Math.hypot(p.x, p.z); if (r > LIMITE) { p.x *= LIMITE / r; p.z *= LIMITE / r; }
      m.anima.t += dt; const fin = m.anima.t >= m.anima.dura();
      if (m.estado === 'quieto') m.anima.t %= m.anima.dura();
      else if (m.estado === 'encaja' && fin) { m.estado = 'quieto'; m.anima.pon('Idle_Loop', .25); }
      else if (m.estado === 'cae' && fin && (m.espera += dt) > 1.6) { m.estado = 'sube'; m.anima.pon('LayToIdle', .3); }
      else if (m.estado === 'sube' && fin) { m.estado = 'quieto'; m.vida = VIDA; m.anima.pon('Idle_Loop', .25); }
      m.anima.pinta(dt);
    }
  }
}
