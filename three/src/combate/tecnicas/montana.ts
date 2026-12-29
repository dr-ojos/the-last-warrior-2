// «Montaña Rota», el especial del hacha. Cada hachazo parte la losa y de la grieta nace una hilera de rocas que corre hacia un rival; el último,
// de un salto, levanta la montaña entera bajo todos. Piedra de verdad, con caras planas y la lava asomando por dentro mientras está caliente.
import * as THREE from 'three';
import { Forma } from '../cataclismo';
import type { Figura } from '../figura';
import { actualizaInstancias } from '../instancias';
import { PEGA, type Cruce, type Especial, type Partida } from '../reglas';
import { entre, materia, monta, suave, V, type Medio, type Paleta, type Tecnica, type Toma } from './materia';

const TODAS = 84;
/** Un colmillo de roca: prisma torcido de siete lados que se afila, con cantos vivos. Base en y = 0, punta en y = 1. */
function colmillo() {
  const L = 7, F = [[0, .54], [.16, .50], [.38, .40], [.60, .29], [.80, .16], [.93, .07]], az = (a: number, b: number) => { const v = Math.sin(a * 127.1 + b * 311.7) * 43758.5453; return v - Math.floor(v); }, P: number[] = [];
  const pt = (f: number, i: number) => { const [y, r] = F[f], q = i % L, a = q / L * Math.PI * 2 + (az(q, 3) - .5) * .5, w = r * (.80 + .42 * az(q, f)); return [Math.cos(a) * w + y * y * .10, y + (az(q, f + 9) - .5) * .07 * (f ? 1 : 0), Math.sin(a) * w * .86]; }, cima = [.13, 1, .02];
  for (let f = 0; f < F.length - 1; f++) for (let i = 0; i < L; i++) { const a = pt(f, i), b = pt(f, i + 1), c = pt(f + 1, i), d = pt(f + 1, i + 1); P.push(...a, ...c, ...b, ...b, ...c, ...d); } for (let i = 0; i < L; i++) P.push(...pt(F.length - 1, i), ...cima, ...pt(F.length - 1, i + 1));
  const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.computeVertexNormals(); return g;
}
interface Roca { nace: number; vida: number; alto: number; ancho: number; x: number; z: number; cota: number; /** hacia dónde se inclina, y cuánto */ dir: number; vence: number; gira: number; brota: boolean; cae: boolean; grande: boolean }

export class Montana implements Tecnica {
  readonly grupo = new THREE.Group(); private malla: THREE.Mesh<THREE.InstancedBufferGeometry, THREE.ShaderMaterial>; private m: Medio; private at: THREE.InstancedBufferAttribute[]; private rocas: Roca[] = []; private i = 0; private t = 0; private p = new V(); private d = new V();
  constructor(m: Medio, color: Paleta) {
    this.m = m; const g = colmillo(); g.instanceCount = TODAS; this.at = ['sitio', 'talla', 'estado'].map(n => { const a = new THREE.InstancedBufferAttribute(new Float32Array(TODAS * 4), 4).setUsage(THREE.DynamicDrawUsage); g.setAttribute(n, a); return a; });
    for (let i = 0; i < TODAS; i++) this.rocas.push({ nace: 0, vida: 0, alto: 0, ancho: 0, x: 0, z: 0, cota: 0, dir: 0, vence: 0, gira: 0, brota: false, cae: false, grande: false });
    this.malla = monta(new THREE.Mesh(g, materia({
      color, tiempo: m.tiempo,
      // sitio: base y giro propio; talla: alto, ancho, rumbo e inclinación; estado: cuánto asoma, calor, semilla y altura del suelo
      vertice: 'attribute vec4 sitio,talla,estado; varying vec4 e; varying float sobre;',
      coloca: /* glsl */`float cg = cos(sitio.w), sg = sin(sitio.w); mat3 g = mat3(cg,0.,-sg,0.,1.,0.,sg,0.,cg); vec3 esc = vec3(talla.y,talla.x,talla.y), q = g*(position*esc), k = normalize(g*(normal/esc));
        float cv = cos(talla.w), sv = sin(talla.w); vec3 h = vec3(sin(talla.z),0.,cos(talla.z)); vec3 eje = vec3(h.z,0.,-h.x); q = q*cv+cross(eje,q)*sv+eje*dot(eje,q)*(1.-cv); k = k*cv+cross(eje,k)*sv+eje*dot(eje,k)*(1.-cv);
        q.y -= (1.-estado.x)*talla.x*1.06; P = sitio.xyz+q; N = k; L = vec3(position.xz,position.y); e = estado; sobre = P.y-estado.w; if(estado.x <= 0.) P = vec3(0.,-999.,0.);`,
      fragmento: 'varying vec4 e; varying float sobre;',
      pinta: /* glsl */`if(sobre < -.02) discard; vec3 p = vec3(L.xy*2.2,L.z*3.4)+e.z*7.; float g = ruido(p*2.6), v = abs(ruido(p*.95)-.5)*2.+(g-.5)*.16;
        float recta = dot(N,normalize(vec3(.35,.80,.45))); vec3 piedra = mix(vec3(.085,.062,.066),vec3(.27,.205,.185),smoothstep(-.02,.06,recta)); piedra = mix(piedra,vec3(.50,.41,.36),smoothstep(.62,.68,recta)); piedra *= .78+.42*g;
        float lava = smoothstep(.20,.05,v)*e.y, pie = smoothstep(.55,.0,sobre+(g-.5)*.35)*min(1.,e.y*1.3);
        c = mix(piedra,vec3(.80,.17,.04),min(1.,lava+pie*.85)); c = mix(c,vec3(1.,.55,.14),smoothstep(.45,.95,lava*.9+pie*.75)); c = mix(c,vec3(1.,.93,.70),smoothstep(.95,1.35,lava+pie*.8));
        c += cuerpo*canto*(.10+.35*e.y);`
    })), 5); this.grupo.add(this.malla);
  }
  private pon(x: number, z: number, cota: number, dir: number, tarde: number, alto: number, ancho: number, vence: number, vida: number, grande = false) { this.i = (this.i + 1) % TODAS; Object.assign(this.rocas[this.i], { nace: this.t + tarde, vida, alto, ancho, x, z, cota, dir, vence, gira: Math.random() * 6.28, brota: false, cae: false, grande }); }
  empieza() { this.limpia(); }
  cruce(p: Partida, _e: Especial, c: Cruce, _n: number, x: number, z: number, cota: number, k: number, ultimo: boolean) {
    if (ultimo) { for (let i = 0; i < 4; i++) this.m.efectos.polvo(p.yo.x, p.yo.z, 5, cota); this.m.alumbra(p.yo.x, cota + 1, p.yo.z, .5); return; }
    const s = Math.sin(c.dir), h = Math.cos(c.dir), x0 = c.x1 + s * 1.5, z0 = c.z1 + h * 1.5, d = Math.max(1.2, Math.hypot(x - x0, z - z0)), n = Math.min(15, Math.round(3 + d * 1.7)), g = Math.sqrt(k);      // la hilera crece según se aleja y revienta bajo el rival
    for (let i = 0; i < n; i++) { const u = i / (n - 1), l = (Math.random() - .5) * (.45 + .5 * u) + Math.sin(i * 1.9) * .16, r = u * d; this.pon(x0 + s * r + h * l, z0 + h * r - s * l, cota, c.dir + (Math.random() - .5) * .9, PEGA + .012 + u * .17, (.45 + .95 * u + .35 * Math.random()) * g, (.42 + .30 * u) * g, .30 + .25 * Math.random(), 1.1 + Math.random() * .5); }
  }
  estalla(n: number, x: number, y: number, z: number, dir: number, k: number) {
    const { furia, efectos, rocas } = this.m, s = Math.sin(dir), h = Math.cos(dir), g = Math.sqrt(k); this.m.alumbra(x, y + 1, z, n === 2 ? 1.7 : 1.2); this.m.destella(n === 2 ? 1 : .6);
    if (!n) {      // la montaña: un pico enorme inclinado hacia delante y otros que lo escoltan, en cuña
      this.pon(x + s * .75, z + h * .75, y, dir, .0, 4.3 * g, 2.15 * g, .20, 1.7, true);
      for (let i = 0; i < 20; i++) { const u = (i + .5) / 20, a = dir + (i % 2 ? 1 : -1) * (.20 + 1.15 * u), r = .8 + 2.7 * u + Math.random() * .4; this.pon(x + Math.sin(a) * r, z + Math.cos(a) * r, y, a, .02 + .13 * u, entre(2.9, .8, u) * (.8 + .4 * Math.random()) * g, entre(1.25, .6, u) * g, .32 + .45 * u, 1.35 + Math.random() * .5); }
      for (let i = 0; i < 6; i++) { const r = -.3 - i * .32, l = (Math.random() - .5) * .7; this.pon(x + s * r + h * l, z + h * r - s * l, y, dir, .01 * i, (.8 - .08 * i) * g, .6 * g, .3, 1.2); }
    }
    const l = [-.9, .9, 0][n], a = [.2, .2, .9][n]; this.p.set(x + h * l + s * a, y + .7, z - s * l + h * a); this.d.set(s * .45, .8, h * .45).normalize(); furia.delante.energia.pon(Forma.Estallido, this.p, this.d, (n === 2 ? 3.2 : 2.0) * k, (n === 2 ? 1.75 : 1.25) * k, n === 2 ? 1.15 : .8, y); this.m.chispea(x + h * l, y + .6, z - s * l, dir, 2.6, 6, 26 + n * 14, k, y);
    const r = rocas.rocas[n]; r.p.set(x + h * l, y + .9, z - s * l); r.d.set(s * .8, -1, h * .8); r.talla = .95 * g; rocas.parte(n, [12, 10, 14][n], y); for (let i = 0; i < 5; i++) efectos.polvo(x + s * i * .5, z + h * i * .5, 5, y);
  }
  paso(p: Partida, _yo: Figura, dt: number, dtJuego: number, k: number, _cota: number) {
    this.t += p.especial?.tandas ? Math.max(dtJuego, dt * .35) : dtJuego; const { efectos } = this.m, [a, b, c] = this.at; let viva = false; this.m.rocas.paso(Math.max(dtJuego, dt * .35));
    this.rocas.forEach((r, i) => {
      const t = this.t - r.nace, x = r.vida ? t / r.vida : 1; let asoma = 0; if (x < 1 && r.vida) { viva = true; if (t > 0) { const u = Math.min(1, t / (r.grande ? .16 : .10)); asoma = u * (1 + .16 * Math.sin(Math.min(1, t / .22) * Math.PI)); asoma *= 1 - suave((x - .72) / .28) * 1.05;
        if (!r.brota) { r.brota = true; efectos.polvo(r.x, r.z, r.grande ? 14 : 2, r.cota); if (r.grande || Math.random() < .55) this.m.chispea(r.x, r.cota + .2, r.z, r.dir, 2.2, r.grande ? 7 : 3, r.grande ? 40 : 4, k, r.cota); if (!r.grande) this.m.alumbra(r.x, r.cota + .8, r.z, .75); }
        if (!r.cae && x > .74) { r.cae = true; if (Math.random() < .6 || r.grande) efectos.polvo(r.x, r.z, r.grande ? 10 : 2, r.cota); } } } else r.vida = 0;
      a.setXYZW(i, r.x, r.cota, r.z, r.gira); b.setXYZW(i, r.alto, r.ancho, r.dir, r.vence); c.setXYZW(i, Math.max(0, asoma), Math.max(0, 1 - t / (r.grande ? 1.5 : .95)), i * .37 % 1, r.cota);
    });
    if (viva || this.malla.visible) for (const q of this.at) actualizaInstancias(q, TODAS); this.malla.visible = viva; return false;
  }
  encuadra(p: Partida, e: Especial, a: Toma) {
    const yo = p.yo, { ojo, mira, cota, estrecha } = a, c = e.cruces[p.tecnica.cruces], g = c?.dir ?? a.giro, s = Math.sin(g), h = Math.cos(g);
    if (a.plano === 0) { const an = a.giro + a.lado * (.85 - .25 * suave(a.t / .9)), r = (3.5 - .7 * suave(a.t / .9)) * estrecha; ojo.set(yo.x + Math.sin(an) * r, cota + .42, yo.z + Math.cos(an) * r); mira.set(yo.x, cota + 1.2, yo.z); }
    else if (a.plano === 1) { const r = 2.9 * estrecha; ojo.set(yo.x - s * r + h * 1.7, cota + 1.35, yo.z - h * r - s * 1.7); mira.set(entre(yo.x, e.x, .62), cota + .72, entre(yo.z, e.z, .62)); }      // tras su hombro, las hileras se alejan
    else { const x = suave(a.t / .8), an = g + a.lado * 1.12, r = (6.0 + 1.0 * suave(a.tras * 1.6)) * estrecha; ojo.set(e.x + Math.sin(an) * r, cota + .55, e.z + Math.cos(an) * r); mira.set(e.x + s * .5, cota + entre(1.9, 1.75, x) + .3 * suave(a.tras * 2), e.z + h * .5); }
  }
  muestra(si: boolean) { this.malla.visible = si; this.m.rocas.malla.visible = si; } limpia() { for (const r of this.rocas) r.vida = 0; this.malla.visible = false; }
}
