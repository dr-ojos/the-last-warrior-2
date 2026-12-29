// «Ojo del Huracán», el especial de las dos espadas. Gira tan deprisa que levanta una tromba de viento violeta; dentro de ella arrolla a cada rival,
// sube por el ojo y cae con las dos hojas. Al caer, la tromba se parte y dos remolinos salen hacia delante.
// La tromba es un volumen (`Forma.Tromba`, en cataclismo.ts): la mitad de atrás se pinta detrás de quien gira y la de delante lo deja ver.
import * as THREE from 'three';
import { Forma } from '../cataclismo';
import type { Figura } from '../figura';
import { actualizaInstancias } from '../instancias';
import type { Cruce, Especial, Partida } from '../reglas';
import { entre, materia, monta, suave, V, type Medio, type Paleta, type Tecnica, type Toma } from './materia';

const LAJAS = 26, ARRIBA = new V(0, 1, 0);
interface Laja { a: number; h: number; r: number; v: number; talla: number; x: number; y: number; z: number; vx: number; vy: number; vz: number }
export class Huracan implements Tecnica {
  readonly grupo = new THREE.Group(); private malla: THREE.Mesh<THREE.InstancedBufferGeometry, THREE.ShaderMaterial>; private m: Medio; private at: THREE.InstancedBufferAttribute[]; private lajas: Laja[] = []; private fuerza = 0; private x = 0; private z = 0; private cota = 0; private tras = -1; private viva = false; private hijos: { x: number; z: number; dir: number }[] = []; private p = new V(); private d = new V(); private brota = 0;
  constructor(m: Medio, color: Paleta) {
    this.m = m; const de = new THREE.DodecahedronGeometry(1, 0), g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', de.attributes.position); g.setAttribute('normal', de.attributes.normal); g.instanceCount = LAJAS; this.at = ['sitio', 'gira'].map(n => { const a = new THREE.InstancedBufferAttribute(new Float32Array(LAJAS * 4), 4).setUsage(THREE.DynamicDrawUsage); g.setAttribute(n, a); return a; });
    for (let i = 0; i < LAJAS; i++) this.lajas.push({ a: i * 2.4, h: (i * .618) % 1, r: .8 + .5 * ((i * .37) % 1), v: .8 + .5 * ((i * .73) % 1), talla: .045 + .13 * ((i * .29) % 1) ** 2, x: 0, y: -99, z: 0, vx: 0, vy: 0, vz: 0 });
    this.malla = monta(new THREE.Mesh(g, materia({      // cascotes de losa que la tromba arranca y lleva en volandas
      color, tiempo: m.tiempo, vertice: 'attribute vec4 sitio,gira;',
      coloca: /* glsl */`vec3 esc = vec3(1.,.42,.75)*sitio.w, q = position*esc, k = normal/esc, eje = normalize(gira.xyz); float cv = cos(gira.w), sv = sin(gira.w); q = q*cv+cross(eje,q)*sv+eje*dot(eje,q)*(1.-cv); k = k*cv+cross(eje,k)*sv+eje*dot(eje,k)*(1.-cv); P = sitio.xyz+q; N = normalize(k); L = position;`,
      pinta: /* glsl */`float r = dot(N,normalize(vec3(.35,.80,.45))); c = mix(vec3(.10,.075,.13),vec3(.36,.30,.42),smoothstep(-.02,.06,r)); c = mix(c,vec3(.62,.55,.70),smoothstep(.62,.68,r)); c *= .8+.35*ruido(L*3.); c += cuerpo*canto*.75;`
    })), 5); this.grupo.add(this.malla);
  }
  empieza(p: Partida) { this.limpia(); this.viva = true; this.x = p.yo.x; this.z = p.yo.z; }
  cruce(p: Partida, _e: Especial, c: Cruce, _n: number, x: number, z: number, cota: number, k: number, ultimo: boolean) {
    const { efectos } = this.m; if (ultimo) { for (let i = 0; i < 4; i++) efectos.polvo(p.yo.x, p.yo.z, 5, cota); return; }
    const s = Math.sin(c.dir), h = Math.cos(c.dir); this.m.chispea(x, cota + 1.1, z, c.dir, 2.6, 4.5, 14, k, cota); efectos.polvo(x, z, 4, cota);
  }
  estalla(n: number, x: number, y: number, z: number, dir: number, k: number) {
    const { furia, efectos } = this.m, s = Math.sin(dir), h = Math.cos(dir); this.m.alumbra(x, y + 1, z, n === 2 ? 1.6 : 1.1); this.m.destella(n === 2 ? .9 : .6);
    if (!n) { this.tras = 0; this.hijos = [-1, 1].map(l => ({ x: x + h * l * .5, z: z - s * l * .5, dir: dir + l * .75 })); for (const q of this.lajas) { const a = q.a, v = 3 + Math.random() * 5; q.vx = Math.cos(a) * v * .5 + s * v; q.vz = Math.sin(a) * v * .5 + h * v; q.vy = 1 + Math.random() * 4; } }
    const l = [-1, 1, 0][n] * .7; this.p.set(x + h * l + s * .4, y + 1, z - s * l + h * .4); this.d.set(s + h * l * .5, .18, h - s * l * .5).normalize(); furia.delante.energia.pon(Forma.Estallido, this.p, this.d, (n === 2 ? 2.1 : 1.6) * k, (n === 2 ? 1.3 : 1.0) * k, n === 2 ? .8 : .6, y);
    this.p.set(x, y + 1, z); this.d.set(s + h * l * .6, .06, h - s * l * .6).normalize(); this.m.chispea(x, y + .7, z, dir, 2.8, 7, 26 + 12 * n, k, y); for (let i = 0; i < 4; i++) efectos.polvo(x + h * (i - 1.5) * .8, z - s * (i - 1.5) * .8, 4, y);
  }
  paso(p: Partida, _yo: Figura, dt: number, dtJuego: number, k: number, cota: number) {
    if (!this.viva) return false; const e = p.especial, { furia } = this.m, g = Math.sqrt(k), paso = Math.max(dtJuego, dt * .35), sube = !!e && !e.tandas && e.n > p.tecnica.cruces, detras = furia.detras.energia, delante = furia.delante.energia; this.cota = cota;
    if (this.tras < 0 && e && !e.tandas) {
      const w = sube ? (e.t - e.cruces[p.tecnica.cruces].t0) / e.cruces[p.tecnica.cruces].dura : 0; this.fuerza = e.n ? sube ? 1 - .85 * suave((w - .62) / .32) : 1 : suave((e.t - .46) / .5) * .9; const f = 1 - Math.exp(-(e.n && !sube ? 26 : 9) * dt);
      const X = sube ? entre(p.yo.x, e.x, .35) : p.yo.x, Z = sube ? entre(p.yo.z, e.z, .35) : p.yo.z; this.x += (X - this.x) * f; this.z += (Z - this.z) * f;
      const alto = (e.n ? sube ? entre(2.1, 2.9, suave(w * 2)) : 1.9 : entre(1.1, 1.75, this.fuerza)) * g, radio = (e.n ? sube ? entre(1.75, .95, suave((w - .5) / .4)) : 1.65 : entre(.9, 1.45, this.fuerza)) * g; if (this.fuerza < .02) return false;
      this.p.set(this.x, cota + alto * .97, this.z); detras.fija(4, Forma.Tromba, this.p, ARRIBA, alto, radio, this.fuerza, cota, .31); delante.fija(1, Forma.Tromba, this.p, ARRIBA, alto, radio, this.fuerza, cota, .31); furia.detras.centro.set(this.x, cota + 1, this.z); furia.detras.acerca = -.3; furia.delante.centro.copy(furia.detras.centro); this.m.alumbra(this.x, cota + 1.2, this.z, .55 * this.fuerza);
      for (this.brota += dt * 95 * this.fuerza; this.brota >= 1; this.brota--) { const a = Math.random() * 6.283, r = radio * (.6 + Math.random() * .8); this.p.set(this.x, cota + .3 + Math.random() * alto * 1.5, this.z); this.d.set(Math.sin(a) * r, -.4 + Math.random(), Math.cos(a) * r); furia.brasas.pon(this.p, this.d, (.008 + .017 * Math.random() ** 2) * k, .35 + Math.random() * .3, true, cota); }
      if (Math.random() < dt * 26) this.m.efectos.polvo(this.x + (Math.random() - .5) * 1.6, this.z + (Math.random() - .5) * 1.6, 1, cota);
      for (const q of this.lajas) { q.a += dt * q.v * (9 - 3 * q.h) * (.4 + .6 * this.fuerza); q.h = (q.h + dt * .22 * q.v) % 1; const r = radio * (.35 + .75 * q.h) * q.r; q.x = this.x + Math.cos(q.a) * r; q.z = this.z + Math.sin(q.a) * r; q.y = cota + q.h * alto * 1.7 * suave(this.fuerza * 1.4); }
    } else {
      if (this.tras < 0) this.tras = 0; this.tras += paso; const x = this.tras / 1.05; if (x >= 1) { this.viva = false; this.malla.visible = false; return false; } this.fuerza = 1 - suave((x - .55) / .45);
      this.hijos.forEach((q, i) => { const va = .5 + 4.2 * (1 - (1 - x) ** 1.6), alto = entre(1.2, 1.95, suave(x * 2.4)) * g; this.p.set(q.x + Math.sin(q.dir) * va, cota + alto * .97, q.z + Math.cos(q.dir) * va); detras.fija(4 + i, Forma.Tromba, this.p, ARRIBA, alto, 1.35 * g, this.fuerza, cota, .71 + i * .2); if (i) furia.detras.centro.lerp(this.p, .5); else furia.detras.centro.copy(this.p); if (Math.random() < dt * 24) this.m.efectos.polvo(this.p.x, this.p.z, 1, cota); }); furia.detras.acerca = .5;
      for (const q of this.lajas) { q.vy -= 12 * paso; q.x += q.vx * paso; q.y += q.vy * paso; q.z += q.vz * paso; q.a += paso * 5; if (q.y < cota + q.talla * .4) { q.y = cota + q.talla * .4; q.vy *= -.3; q.vx *= .6; q.vz *= .6; } }
    }
    const [a, b] = this.at, ve = this.tras < 0 ? Math.min(1, this.fuerza * 1.5) : this.fuerza; this.lajas.forEach((q, i) => { a.setXYZW(i, q.x, q.y, q.z, q.talla * g * ve); b.setXYZW(i, Math.sin(i * 3.1), Math.cos(i * 1.7), Math.sin(i * 5.3 + 1), q.a * 1.6 + i); }); for (const q of this.at) actualizaInstancias(q, LAJAS); this.malla.visible = true; return true;
  }
  encuadra(p: Partida, e: Especial, a: Toma) {
    const yo = p.yo, { ojo, mira, cota, estrecha } = a, c = e.cruces[p.tecnica.cruces], g = c?.dir ?? a.giro, s = Math.sin(g), h = Math.cos(g);
    if (a.plano === 0) { const x = suave((a.t - .3) / .7), an = a.giro + a.lado * (.55 + .35 * x), r = (3.2 + 1.5 * x) * estrecha; ojo.set(yo.x + Math.sin(an) * r, cota + entre(.9, .55, x), yo.z + Math.cos(an) * r); mira.set(yo.x, cota + entre(1.0, 1.55, x), yo.z); }
    else if (a.plano === 1) { const an = g + a.lado * (1.05 - .3 * a.t), r = 7.4 * estrecha; ojo.set(e.x + Math.sin(an) * r, cota + 1.5, e.z + Math.cos(an) * r); mira.set(e.x, cota + 1.65, e.z); }
    else { const x = suave(a.t / .6), r = (6.8 - .6 * x + .9 * suave(a.tras * 1.4)) * estrecha, l = 2.1; ojo.set(e.x - s * r + h * l, cota + .62 + .5 * suave(a.tras * 1.5), e.z - h * r - s * l); mira.set(entre(yo.x, e.x, .6), cota + 1.35 + yo.y * .50, entre(yo.z, e.z, .6)); }      // a ras de suelo: sube por el ojo de la tromba y cae ante todos
  }
  muestra(si: boolean) { this.malla.visible = si; } limpia() { this.viva = false; this.tras = -1; this.fuerza = 0; this.hijos = []; this.malla.visible = false; }
}
