// «Palma del Sol», el especial del cuerpo a cuerpo. Cada golpe deja salir una palma de luz que empuja al rival; al final se aparta, recoge el aire en la
// cadera y lo suelta en una palma gigantesca que cruza la plaza hacia delante y se los lleva a todos. La mano está esculpida al cargar (esculpe.ts).
import * as THREE from 'three';
import { Forma } from '../cataclismo';
import type { Figura } from '../figura';
import { actualizaInstancias } from '../instancias';
import type { Cruce, Especial, Partida } from '../reglas';
import { bola, cadena, esculpe, funde, huso, resta, type Campo } from './esculpe';
import { entre, materia, monta, suave, V, type Medio, type Paleta, type Tecnica, type Toma } from './materia';

/** Una mano derecha abierta que empuja: la palma mira a +Z, los dedos a +Y y el pulgar a +X visto desde atrás (−X desde delante). De la muñeca a la punta, 2 unidades. */
function mano() {
  const dedos: [number, number, number, number][] = [[.39, .18, .80, -.17], [.135, .25, .92, -.04], [-.13, .22, .85, .06], [-.375, .09, .66, .19]];      // x de la base, y de la base, largo, cuánto se abre
  const carne: Campo[] = [], hondo: Campo[] = [], nudillo: Campo[] = [];
  for (const [x, y, l, abre] of dedos) { const sx = Math.sin(-abre) , cy = Math.cos(abre), pt = (u: number, z: number): [number, number, number] => [x + sx * l * u, y + cy * l * u, z]; carne.push(...cadena([pt(-.25, 0), pt(.42, -.02), pt(.74, .015), pt(1, .075)], [.128, .108, .096, .066])); nudillo.push(bola(pt(.02, -.11), [.078, .07, .040]), bola(pt(.44, -.105), [.066, .058, .032])); hondo.push(bola(pt(.42, .16), [.16, .022, .055]), bola(pt(.74, .16), [.14, .018, .05]), bola(pt(.08, .17), [.17, .024, .05])); }
  const pulgar = cadena([[.30, -.62, .04], [.60, -.30, .10], [.80, -.02, .12], [.90, .22, .10]], [.18, .140, .112, .072]);
  const palma: Campo[] = [bola([.0, -.18, -.01], [.56, .52, .17]), bola([.30, -.44, .10], [.25, .34, .16]), bola([-.34, -.34, .08], [.21, .40, .14]), bola([.02, .10, .07], [.50, .13, .11]), huso([0, -.66, -.02], [0, -1.16, -.03], .30, .33)], hueco = bola([.0, -.12, .24], [.24, .26, .10]);
  const linea = (p: [number, number, number][]) => cadena(p, p.map(() => .017)); hondo.push(...linea([[.46, -.04, .20], [.20, .02, .17], [-.10, -.06, .17], [-.40, -.02, .19]]), ...linea([[.44, -.08, .20], [.16, -.16, .16], [-.16, -.28, .17], [-.36, -.42, .20]]), ...linea([[.42, -.06, .20], [.13, -.26, .17], [.04, -.50, .20], [.06, -.74, .20]]));      // las tres rayas de la mano
  const f: Campo = (x, y, z) => { let d = 9, h = 9; for (const c of palma) d = funde(d, c(x, y, z), .16); for (const c of pulgar) d = funde(d, c(x, y, z), .10); let q = 9; for (const c of carne) q = funde(q, c(x, y, z), .018); d = funde(d, q, .09); d = resta(d, hueco(x, y, z), .10); for (const c of nudillo) d = funde(d, c(x, y, z), .05); if (d < .08) { for (const c of hondo) h = Math.min(h, c(x, y, z)); d = resta(d, h, .03); } return d; };
  const g = esculpe(f, [-.78, -1.14, -.42], [1.08, 1.30, .42], .037), i = new THREE.InstancedBufferGeometry(); i.index = g.index; i.setAttribute('position', g.attributes.position); i.setAttribute('normal', g.attributes.normal); return i;
}
const PALMAS = 7;
interface Palma { t: number; vida: number; x: number; y: number; z: number; dir: number; va: number; talla: number; grande: boolean }
export class PalmaDelSol implements Tecnica {
  readonly grupo = new THREE.Group(); private malla: THREE.Mesh<THREE.InstancedBufferGeometry, THREE.ShaderMaterial>; private m: Medio; private at: THREE.InstancedBufferAttribute[]; private palmas: Palma[] = []; private i = 0; private p = new V(); private d = new V(); private suelta?: { x: number; z: number; cota: number }; private crece = 0;
  constructor(m: Medio, color: Paleta) {
    this.m = m; const g = mano(); g.instanceCount = PALMAS; this.at = ['sitio', 'gesto'].map(n => { const a = new THREE.InstancedBufferAttribute(new Float32Array(PALMAS * 4), 4).setUsage(THREE.DynamicDrawUsage); g.setAttribute(n, a); return a; });
    for (let i = 0; i < PALMAS; i++) this.palmas.push({ t: 1, vida: 0, x: 0, y: 0, z: 0, dir: 0, va: 0, talla: 1, grande: false });
    this.malla = monta(new THREE.Mesh(g, materia({
      color, tiempo: m.tiempo,
      // sitio.w: talla; gesto: rumbo, cuánto se ha deshecho, inclinación y semilla
      vertice: 'attribute vec4 sitio,gesto; varying vec2 e;',
      coloca: /* glsl */`float s = sin(gesto.x), h = cos(gesto.x), v = gesto.z; vec3 q = position, k = normal; q.yz = mat2(cos(v),sin(v),-sin(v),cos(v))*q.yz; k.yz = mat2(cos(v),sin(v),-sin(v),cos(v))*k.yz; mat3 g = mat3(h,0.,-s,0.,1.,0.,s,0.,h);
        P = sitio.xyz+g*q*sitio.w; N = g*k; L = position; e = gesto.yw; if(sitio.w <= 0.) P = vec3(0.,-999.,0.);`,
      fragmento: 'varying vec2 e;',
      pinta: /* glsl */`float r = ruido(vec3(L.x*3.,L.y*3.-t*1.6,L.z*3.)+e.y*9.)*.6+ruido(vec3(L.x*8.,L.y*8.-t*3.,L.z*8.))*.4, q = r-e.x*1.10+.05; if(q < 0.) discard; float pie = smoothstep(-1.14,-.60,L.y+(r-.5)*.5); if(pie < .04) discard;
        float tono = luz+(r-.5)*.26; c = mix(tinta*2.2+cuerpo*.22,cuerpo*.86,smoothstep(.36,.41,tono)); c = mix(c,vec3(1.,.72,.30),smoothstep(.66,.71,tono)); c = mix(c,brillo,smoothstep(.93,.98,tono));
        c += vec3(1.,.66,.28)*canto*.75+brillo*smoothstep(.13,0.,q)*step(.001,e.x)*1.1; a = mix(.90,.99,canto)*pie;`
    })), 5); this.grupo.add(this.malla);
  }
  private lanza(x: number, y: number, z: number, dir: number, va: number, talla: number, vida: number, grande = false) { const i = grande ? PALMAS - 1 : this.i = (this.i + 1) % (PALMAS - 1); this.palmas[i] = { t: 0, vida, x, y, z, dir, va, talla, grande }; }
  empieza() { this.limpia(); }
  cruce(_p: Partida, _e: Especial, c: Cruce, n: number, x: number, z: number, cota: number, k: number, ultimo: boolean) {
    const s = Math.sin(c.dir), h = Math.cos(c.dir), { efectos, furia } = this.m; if (ultimo) { this.suelta = { x: c.x1, z: c.z1, cota }; this.crece = 0; return; }
    const y = cota + (n % 2 ? 1.25 : 1.05), g = Math.sqrt(k); this.lanza(x - s * .75, y, z - h * .75, c.dir, 2.0, .52 * g, .36); this.m.alumbra(x, y, z, .7); this.p.set(x, y, z); this.d.set(s, .08, h).normalize();
    furia.delante.energia.pon(Forma.Estallido, this.p, this.d, .85 * k, .55 * k, .45, cota); this.m.chispea(x, y, z, c.dir, 1.5, 4.5, 14, k, cota); efectos.polvo(c.x0, c.z0, 3, cota);
  }
  estalla(n: number, x: number, y: number, z: number, dir: number, k: number) {
    const { furia, efectos } = this.m, s = Math.sin(dir), h = Math.cos(dir); this.m.alumbra(x, y + 1.1, z, n === 2 ? 1.6 : 1.2); this.m.destella(n === 2 ? 1 : .7);
    // todo sale por delante de la palma: a los lados primero y al frente después
    const l = [-1.1, 1.1, 0][n]; this.p.set(x + h * l + s * (.9 + n * .5), y + 1.15, z - s * l + h * (.9 + n * .5)); this.d.set(s, .06, h).normalize(); furia.delante.energia.pon(Forma.Estallido, this.p, this.d, (n === 2 ? 3.6 : 2.1) * k, (n === 2 ? 1.7 : 1.15) * k, n === 2 ? 1.05 : .7, y);
    this.p.set(x + h * l * .5 + s * .8, y + 1.2, z - s * l * .5 + h * .8); this.m.chispea(x + s, y + 1, z + h, dir, 1.3, 8, 30 + 14 * n, k, y); for (let i = 0; i < 5; i++) efectos.polvo(x + s * i * .7 + h * l, z + h * i * .7 - s * l, 4, y);
  }
  /** entre las dos manos */ private entre(yo: Figura, a: THREE.Vector3) { const [l, r] = this.manos ??= ['hand_l', 'hand_r'].map(n => yo.raiz.getObjectByName(n)!); l.getWorldPosition(a); r.getWorldPosition(this.d); a.lerp(this.d, .5); } private manos?: THREE.Object3D[];
  paso(p: Partida, yo: Figura, dt: number, dtJuego: number, k: number, cota: number) {
    const e = p.especial, { furia } = this.m, g = Math.sqrt(k); let arde = false; const q = this.suelta;
    if (q && e && !e.tandas && e.n > p.tecnica.cruces) {
      const c = e.cruces[p.tecnica.cruces], t = e.t - c.t0, s = Math.sin(c.dir), h = Math.cos(c.dir), va = t - .60; if (va < 0) {      // el sol entre las manos: crece en la cadera
        this.crece = suave((t - .06) / .46); this.entre(yo, this.p); this.d.set(0, 1, 0); furia.delante.energia.fija(1, Forma.Sol, this.p, this.d, (.12 + .20 * this.crece) * g, (.12 + .20 * this.crece) * g, .3 + .7 * this.crece, cota, .4); furia.delante.centro.copy(this.p); arde = true; this.m.alumbra(q.x, cota + 1, q.z, .4 + .6 * this.crece);
        for (let i = 0; i < 3; i++) if (Math.random() < dt * 60) { const a = Math.random() * 6.283, r = .8 + Math.random(); this.d.set(Math.sin(a) * r, (Math.random() - .3) * 1.4, Math.cos(a) * r); furia.brasas.pon(this.p, this.d, (.008 + .014 * Math.random()) * k, .3 + Math.random() * .2, true, cota); }
      } else { furia.delante.energia.fija(1, Forma.Sol, this.p, this.d, .01, .01, 0, cota, .4); const d = Math.max(1, Math.hypot(e.x - q.x, e.z - q.z) - 1.0), falta = e.estalla - c.t0 - .60; this.lanza(q.x + s * .9, cota + 1.55 * g, q.z + h * .9, c.dir, d / falta, 1.62 * g, falta + .95, true); this.palmas[PALMAS - 1].y = cota + 1.62 * g; for (let i = 0; i < 4; i++) this.m.efectos.polvo(q.x, q.z, 5, cota); this.suelta = undefined; }
    }
    const [a, b] = this.at; let viva = false; this.palmas.forEach((w, i) => {
      if (!w.vida) { a.setXYZW(i, 0, 0, 0, 0); return; } const dtp = p.especial?.tandas || !p.especial ? Math.max(dtJuego, dt * .4) : dtJuego; w.t += dtp; const x = w.t / w.vida; if (x >= 1) { w.vida = 0; a.setXYZW(i, 0, 0, 0, 0); return; } viva = true;
      const s = Math.sin(w.dir), h = Math.cos(w.dir), llega = w.vida - .95, frena = w.grande && w.t > llega ? Math.exp(-3.2 * (w.t - llega)) * .75 : 1; w.x += s * w.va * frena * dtp; w.z += h * w.va * frena * dtp;
      const nace = suave(w.t / (w.grande ? .20 : .07)), deshace = w.grande ? suave((w.t - llega - .22) / .70) : suave((x - .40) / .60); a.setXYZW(i, w.x, w.y, w.z, w.talla * (.30 + .70 * nace) * (1 + .18 * deshace)); b.setXYZW(i, w.dir, deshace, w.grande ? .10 : .06, i * .31);
      if (w.grande) { if (w.t < llega) this.m.alumbra(w.x, cota + 1.2, w.z, 1); this.p.set(w.x - s * 1.5 * g, w.y - .1, w.z - h * 1.5 * g); this.d.set(s, .02, h); furia.detras.energia.fija(5, Forma.Hoja, this.p, this.d, 1.25 * g, .80 * g, (w.t < llega ? 1 : 1 - suave((w.t - llega) / .22)) * nace * .8, cota, .62); furia.detras.centro.set(w.x, w.y, w.z); furia.detras.acerca = -.6; arde = true; if (Math.random() < dt * 50) this.m.efectos.polvo(w.x + h * (Math.random() - .5) * 2.4, w.z - s * (Math.random() - .5) * 2.4, 1, cota); }
    });
    if (viva || this.malla.visible) for (const w of this.at) actualizaInstancias(w, PALMAS); this.malla.visible = viva; return arde;
  }
  encuadra(p: Partida, e: Especial, a: Toma) {
    const yo = p.yo, { ojo, mira, cota, estrecha } = a, c = e.cruces[p.tecnica.cruces], g = c?.dir ?? a.giro, s = Math.sin(g), h = Math.cos(g);
    if (a.plano === 0) { const an = a.giro + a.lado * (.50 - .30 * suave(a.t / .9)), r = (3.2 - .9 * suave(a.t / .9)) * estrecha; ojo.set(yo.x + Math.sin(an) * r, cota + .85, yo.z + Math.cos(an) * r); mira.set(yo.x, cota + 1.1, yo.z); }
    else if (a.plano === 1) { const an = g + a.lado * (.9 - .5 * a.t), r = 5.8 * estrecha; ojo.set(e.x + Math.sin(an) * r, cota + 1.35, e.z + Math.cos(an) * r); mira.set(e.x, cota + 1.05, e.z); }
    else {      // de perfil mientras recoge; la palma cruza el cuadro de lado a lado
      const x = suave((a.t - .42) / .42), l = entre(2.9, 6.3, x) * estrecha, f = entre(.55, 2.2, x) + 2.3 * suave(a.tras * 1.3); ojo.set(c.x1 + s * f - h * l, cota + entre(.85, 1.15, x), c.z1 + h * f + s * l); mira.set(c.x1 + s * (f + entre(-.45, .35, x)), cota + entre(1.05, 1.5, x), c.z1 + h * (f + entre(-.45, .35, x)));
    }
  }
  muestra(si: boolean) { this.malla.visible = si; } limpia() { for (const w of this.palmas) w.vida = 0; this.suelta = undefined; this.malla.visible = false; }
}
