// «Hoja del Coloso», el especial del mandoble. Levanta la espada y de ella crece otra de luz, de varios metros y con cuerpo. La lleva en las manos de verdad:
// barre a todos a un lado, los barre al otro y la deja caer desde lo alto. El suelo se abre a lo largo de la hoja.
import * as THREE from 'three';
import { Forma } from '../cataclismo';
import type { Figura } from '../figura';
import type { Cruce, Especial, Partida } from '../reglas';
import { entre, materia, monta, suave, V, type Medio, type Paleta, type Tecnica, type Toma } from './materia';

/** Media anchura, medio grosor y altura (0 en la guarda, 1 en la punta) de cada corte de la hoja. La sección es un rombo con canal. */
const CORTES: [number, number, number][] = [[.0, .30, .05], [.015, .92, .20], [.035, 1.06, .24], [.055, .62, .22], [.075, .58, .20], [.13, .62, .20], [.15, .92, .16], [.17, .98, .15], [.21, .80, .15], [.45, .76, .13], [.70, .72, .11], [.86, .66, .085], [.94, .42, .05], [1, .004, .004]];
function hoja() {
  const P: number[] = [], C: number[] = [], S = 12, anillo = ([y, w, g]: [number, number, number]) => Array.from({ length: S }, (_, i) => { const a = i / S * Math.PI * 2, c = Math.cos(a), s = Math.sin(a), filo = Math.abs(c), canal = Math.abs(s) > .8 && y > .2 && y < .8 ? .52 : 1; return [c * w, y, Math.sign(s) * Math.pow(Math.abs(s), 1.25) * g * canal, filo]; });
  for (let k = 0; k < CORTES.length - 1; k++) { const a = anillo(CORTES[k]), b = anillo(CORTES[k + 1]); for (let i = 0; i < S; i++) { const j = (i + 1) % S; for (const q of [a[i], b[j], a[j], a[i], b[i], b[j]]) { P.push(q[0], q[1], q[2]); C.push(q[3]); } } }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('filo', new THREE.Float32BufferAttribute(C, 1)); g.computeVertexNormals(); return g;
}
export class Coloso implements Tecnica {
  readonly grupo = new THREE.Group(); private malla: THREE.Mesh<THREE.BufferGeometry, THREE.ShaderMaterial>; private m: Medio; private p = new V(); private d = new V(); private largo = 4.6; private crece = 0; private tras = -1; private viva = false; private punta = new V(); private antes = new V();
  constructor(m: Medio, color: Paleta) {
    this.m = m; this.malla = monta(new THREE.Mesh(hoja(), materia({
      color, tiempo: m.tiempo, lado: THREE.DoubleSide, uniforms: { m: { value: new THREE.Matrix4() }, medida: { value: new V(.3, 4, .1) }, brota: { value: 0 }, x: { value: 0 } },
      vertice: 'attribute float filo; uniform mat4 m; uniform vec3 medida; varying float f;',
      coloca: /* glsl */`f = filo; L = position; vec3 q = position*medida, k = normal/medida; P = (m*vec4(q,1.)).xyz; N = normalize(mat3(m)*k);`,
      fragmento: 'uniform float brota,x; uniform vec3 medida; varying float f;',
      pinta: /* glsl */`float r = ruido(vec3(L.x*3.,L.y*26.,L.z*3.)), va = brota*1.08; if(L.y > va+(r-.5)*.07) discard; float frente = smoothstep(.10,0.,va-L.y)*step(brota,.999);
        float queda = x > 0. ? r*.7+ruido(vec3(L.x*8.,L.y*70.,2.))*.3-x*1.08+.05 : 1.; if(queda < 0.) discard;
        float corre = ruido(vec3(L.x*2.2,L.y*9.-t*2.6,1.)), hondo = smoothstep(.46,.28,f)*step(.21,L.y)*step(L.y,.80), empuna = step(L.y,.056);
        c = mix(tinta*1.5+cuerpo*.10,cuerpo*.80,smoothstep(.42,.47,luz)); c = mix(c,mix(cuerpo,brillo,.55),smoothstep(.66,.70,luz)); c = mix(c,brillo*1.03,smoothstep(.86,.89,luz));
        c = mix(c,mix(tinta*1.3,vec3(1.,.80,.42),smoothstep(.40,.72,corre)),hondo*.95);      // por el canal sube la luz de oro
        c = mix(c,mix(vec3(.30,.20,.10),vec3(1.,.82,.46),smoothstep(.40,.62,luz)),empuna);
        c = mix(c,brillo*1.06,smoothstep(.90,.985,f)*(1.-empuna)); c += vec3(1.,.90,.66)*(canto*.35+frente*1.3+smoothstep(.12,0.,queda)*step(.001,x)*1.2); a = .96;`
    })), 5); this.grupo.add(this.malla);
  }
  empieza() { this.limpia(); this.viva = true; }
  private lejos(e: Especial, p: Partida) { return Math.min(9, Math.max(4.4, Math.max(...e.blancos.map(id => { const q = p.buscar(id); return q ? Math.hypot(q.x - p.yo.x, q.z - p.yo.z) : 0; })) + .9)); }
  cruce(p: Partida, _e: Especial, c: Cruce, n: number, _x: number, _z: number, cota: number, k: number, ultimo: boolean) {
    const { efectos } = this.m; if (ultimo) { this.m.alumbra(p.yo.x, cota + 1.4, p.yo.z, .8); return; }
    // la hoja pasa por todos: aire hacia el lado al que barre, y el golpe en cada uno
    const l = n % 2 ? -1 : 1, s = Math.sin(c.dir), h = Math.cos(c.dir); for (const id of p.especial!.blancos) { const q = p.buscar(id); if (!q) continue; this.pega.push({ t: .19 + .02 * this.pega.length, x: q.x, z: q.z, dir: Math.atan2(h * l * .9 + s * .4, -s * l * .9 + h * .4), k, cota }); }
    efectos.polvo(p.yo.x, p.yo.z, 6, cota);
  }
  private pega: { t: number; x: number; z: number; dir: number; k: number; cota: number }[] = [];
  estalla(n: number, x: number, y: number, z: number, dir: number, k: number) {
    const { furia, efectos } = this.m, s = Math.sin(dir), h = Math.cos(dir); if (!n) this.tras = 0; this.m.alumbra(x, y + 1, z, n === 2 ? 1.7 : 1.2); this.m.destella(n === 2 ? 1 : .7);
    if (!n) for (let i = 0; i < 5; i++) {      // la luz brota de la grieta, de su mano hacia la punta y más allá
      const l = (i / 4 - .60) * (this.largo + 1.6); this.p.set(x + s * l, y + .75 * k, z + h * l); this.d.set(s * .8, 1, h * .8).normalize(); furia.delante.energia.pon(Forma.Estallido, this.p, this.d, (.95 + .16 * i) * k, (.85 + .10 * i) * k, .55 + .05 * i, y, i * .035);
    }
    if (n) { const l = n === 1 ? .6 : 1.4; this.p.set(x + s * l, y + .9, z + h * l); this.d.set(s, .20, h).normalize(); furia.delante.energia.pon(Forma.Estallido, this.p, this.d, (n === 2 ? 3.4 : 2.1) * k, (n === 2 ? 2.0 : 1.5) * k, n === 2 ? 1.1 : .75, y); }
    this.p.set(x + s * n * .6, y + .9, z + h * n * .6); this.d.set(s, .05, h).normalize(); this.m.chispea(x + s * n, y + .5, z + h * n, dir, 1.7, 7, 30 + n * 14, k, y); for (let i = 0; i < 6; i++) { const l = (i / 5 - .6) * this.largo; efectos.polvo(x + s * l, z + h * l, 3, y); }
  }
  /** La punta no se hunde en la losa, y la hoja se ladea un poco para no verse nunca de canto. */
  private endereza(m: THREE.Matrix4, cota: number, pelea: boolean) {
    const { o, a, b, q } = this; o.setFromMatrixPosition(m); a.set(0, 1, 0).transformDirection(m); const y = o.y + a.y * this.largo, min = cota + .14; if (y < min) { b.copy(a); b.y = 0; const h = b.length(); if (h > .05) { const s = Math.max(-.95, (min - o.y) / this.largo); b.multiplyScalar(Math.sqrt(1 - s * s) / h).setY(s); q.setFromUnitVectors(a, b); this.gira(m, q, o); } }
    b.copy(this.m.efectos.impetu.ojo).sub(o).transformDirection(this.inversa.copy(m).invert()); let g = Math.atan2(b.x, b.z); if (g > Math.PI / 2) g -= Math.PI; if (g < -Math.PI / 2) g += Math.PI; const tope = .75, va = pelea ? Math.max(-tope, Math.min(tope, g)) * Math.cos(g / 1.05) ** .25 : 0; if (Number.isFinite(va)) this.ladea += (va - this.ladea) * .25; m.multiply(this.inversa.makeRotationY(this.ladea));
  }
  private gira(m: THREE.Matrix4, q: THREE.Quaternion, o: THREE.Vector3) { m.setPosition(0, 0, 0).premultiply(this.inversa.makeRotationFromQuaternion(q)).setPosition(o); } private o = new V(); private a = new V(); private b = new V(); private q = new THREE.Quaternion(); private inversa = new THREE.Matrix4(); private ladea = 0;
  paso(p: Partida, yo: Figura, dt: number, dtJuego: number, k: number, cota: number, alta: boolean) {
    const e = p.especial, { furia } = this.m; for (const q of this.pega) { q.t -= dtJuego; if (q.t > 0) continue; this.m.alumbra(q.x, q.cota + 1.1, q.z, .8); this.d.set(Math.sin(q.dir), .10, Math.cos(q.dir)).normalize(); this.p.set(q.x, q.cota + 1.1, q.z); furia.delante.energia.pon(Forma.Estallido, this.p, this.d, 1.25 * q.k, .70 * q.k, .55, q.cota); this.m.chispea(q.x, q.cota + 1.1, q.z, q.dir, 1.4, 5, 16, q.k, q.cota); } this.pega = this.pega.filter(q => q.t > 0);
    if (!this.viva) return false; const u = this.malla.material.uniforms, g = Math.sqrt(k); let deshace = 0;
    if (e && !e.tandas) { this.largo = this.lejos(e, p); this.crece = suave((e.t - .62) / .50); }
    else { if (this.tras < 0) this.tras = 0; this.tras += Math.max(dtJuego, dt * .45); deshace = (this.tras - .30) / .60; if (deshace >= 1) { this.viva = false; this.malla.visible = false; return false; } }
    if (this.crece <= .01) return false; yo.espada.updateWorldMatrix(true, false); const m = u.m.value as THREE.Matrix4; m.copy(yo.espada.matrixWorld); this.endereza(m, cota, !!e && e.n > 0); u.medida.value.set(.33 * g, this.largo, .72 * g); u.brota.value = this.crece; u.x.value = Math.max(0, deshace); this.malla.visible = true;
    this.d.set(0, 1, 0).transformDirection(m); this.punta.set(0, this.largo * this.crece, 0).applyMatrix4(m); this.p.set(0, this.largo * .5 * this.crece, 0).applyMatrix4(m);
    const arde = (1 - deshace) * (.45 + .55 * this.crece); furia.detras.energia.fija(3, Forma.Hoja, this.p, this.d, this.largo * .54 * this.crece + .2, (alta ? .50 : .38) * g, arde * .42, cota, .23); furia.detras.centro.copy(this.p); furia.detras.acerca = -.2;
    const corre = this.punta.distanceTo(this.antes) / Math.max(dt, .004); this.antes.copy(this.punta); if (e && e.n && !e.tandas) this.m.alumbra(entre(p.yo.x, this.punta.x, .7), cota + 1, entre(p.yo.z, this.punta.z, .7), .55);
    for (let i = 0; i < 4; i++) if (Math.random() < dt * (14 + Math.min(60, corre * 1.4))) { const f = .25 + .75 * Math.random(); this.p.set((Math.random() - .5) * .3, this.largo * this.crece * f, 0).applyMatrix4(m); this.d.set((Math.random() - .5) * 1.2, .3 + Math.random(), (Math.random() - .5) * 1.2); if (this.p.y > cota) furia.brasas.pon(this.p, this.d, (.009 + .02 * Math.random() ** 2) * k, .5 + Math.random() * .6, false, cota); }
    return true;
  }
  encuadra(p: Partida, e: Especial, a: Toma) {
    const yo = p.yo, { ojo, mira, cota, estrecha } = a, c = e.cruces[p.tecnica.cruces], g = c?.dir ?? a.giro, s = Math.sin(g), h = Math.cos(g);
    if (a.plano === 0) { const x = suave((a.t - .45) / .6), an = a.giro + a.lado * (.75 - .20 * x), r = (3.0 + 2.6 * x) * estrecha; ojo.set(yo.x + Math.sin(an) * r, cota + .55, yo.z + Math.cos(an) * r); mira.set(yo.x, cota + 1.15 + 1.35 * x, yo.z); }      // la espada crece hacia el cielo
    else if (a.plano === 1) { const d = Math.hypot(e.x - yo.x, e.z - yo.z), r = 4.4 * estrecha; ojo.set(yo.x - s * r + h * 1.9, cota + 3.5, yo.z - h * r - s * 1.9); mira.set(yo.x + s * (1.2 + d * .35), cota + .75, yo.z + h * (1.2 + d * .35)); }      // desde arriba: la hoja barre la plaza
    else { const d = Math.hypot(e.x - yo.x, e.z - yo.z), cae = suave((a.t - .62) / .30), an = g + a.lado * 1.25, r = (6.9 - .7 * cae + .8 * suave(a.tras * 1.6)) * estrecha, m = d * .56; ojo.set(yo.x + s * m + Math.sin(an) * r, cota + .70, yo.z + h * m + Math.cos(an) * r); mira.set(yo.x + s * m, cota + entre(2.35, 1.15, cae), yo.z + h * m); }      // de perfil: se ve entera y cae sobre todos
  }
  muestra(si: boolean) { this.malla.visible = si; } limpia() { this.viva = false; this.crece = 0; this.tras = -1; this.pega = []; this.malla.visible = false; }
}
