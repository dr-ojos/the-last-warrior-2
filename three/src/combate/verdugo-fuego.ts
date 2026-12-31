// El fuego del Verdugo: arde en la cabeza del martillo, se queda atrás al moverla y corre por el suelo cuando la clava. Son lenguas sueltas que
// mueve la tarjeta gráfica, dibujadas a tres tonos y sin degradados, como en una lámina. Todas pintan primero el borde, después el cuerpo y al
// final el corazón: así las que se tocan se funden en una sola llama. Naranja y ámbar, nunca rojo puro, que es el aviso del golpe imparable.
import * as THREE from 'three';
import type { Efectos } from './efectos';
import type { Figura } from './figura';
import { actualizaInstancias } from './instancias';
import { cuando, FICHAS, type Luchador } from './reglas';

const N = 1000, AIRE = 2.4, V = THREE.Vector3, azar = (a = 1, b = 0) => b + Math.random() * (a - b), entre = (k: number) => (Math.random() - .5) * 2 * k;
const RUIDO = /* glsl */`
  float azar(vec2 p){ p = fract(p*vec2(123.34,456.21)); p += dot(p,p+45.32); return fract(p.x*p.y); }
  float ruido(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.-2.*f); return mix(mix(azar(i),azar(i+vec2(1,0)),f.x),mix(azar(i+vec2(0,1)),azar(i+vec2(1,1)),f.x),f.y); }`;
/** borde, cuerpo y corazón de la llama: color, desde dónde empieza dentro de la lengua y hasta qué altura sube */
const TONOS: [string, number, number][] = [['1.,.19,.018', .02, 1], ['1.,.42,.045', .30, .86], ['1.,.80,.33', .56, .64]];

class Lenguas {
  readonly grupo = new THREE.Group(); private i = 0; private nuevas = 0; private hasta = 0; private sitio: THREE.InstancedBufferAttribute; private vel: THREE.InstancedBufferAttribute; private dato: THREE.InstancedBufferAttribute; private g = new THREE.InstancedBufferGeometry(); private t: { value: number };
  constructor(t: { value: number }) {
    this.t = t; const g = this.g; g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]);
    const a = (n: string) => { const x = new THREE.InstancedBufferAttribute(new Float32Array(N * 4), 4).setUsage(THREE.DynamicDrawUsage); g.setAttribute(n, x); return x; }; this.sitio = a('sitio'); this.vel = a('vel'); this.dato = a('dato'); for (let i = 0; i < N; i++) this.sitio.setW(i, -99); g.instanceCount = 0;
    TONOS.forEach(([color, dentro, alto], k) => {
      const m = new THREE.Mesh(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, toneMapped: false, side: THREE.DoubleSide, uniforms: { t },
        vertexShader: /* glsl */`attribute vec4 sitio,vel,dato; uniform float t; varying vec2 p; varying vec3 d;
          void main(){ float e = t-sitio.w, x = e/dato.x; gl_Position = vec4(2.,2.,2.,1.); if(x < 0. || x > 1.) return; p = position.xy; d = vec3(x,dato.z,e);
            vec3 q = sitio.xyz+vel.xyz*(1.-exp(-${AIRE.toFixed(1)}*e))/${AIRE.toFixed(1)}; q.y += dato.y*(e+.5*e*e)*(1.-dato.w);
            vec3 w = vel.xyz*exp(-${AIRE.toFixed(1)}*e); w.y += dato.y*(1.+e); if(dato.w > .5){ w = vec3(vel.x*.18,2.2,vel.z*.18); } vec4 v = viewMatrix*vec4(q,1.); vec2 s = (viewMatrix*vec4(w,0.)).xy; float l = length(s); s = l > .05 ? s/l : vec2(0.,1.);
            float talla = vel.w*(.45+.55*smoothstep(0.,.16,x))*(1.-.55*x*x), largo = dato.w > .5 ? 1.+dato.y*(1.-(1.-x)*(1.-x)) : 1.55+min(1.5,l*.16);
            v.xy += s*(p.y+mix(.55,.93,dato.w))*talla*largo+vec2(s.y,-s.x)*p.x*talla; gl_Position = projectionMatrix*v; }`,
        fragmentShader: /* glsl */`varying vec2 p; varying vec3 d; ${RUIDO}
          void main(){ float h = p.y*.5+.5, n = ruido(vec2(p.x*1.5+d.y*31.,p.y*1.5-d.z*4.6+d.y*17.)), f = ruido(vec2(p.x*3.6-d.y*13.,p.y*3.1-d.z*7.5)); float x = p.x+((n-.5)*1.25+(f-.5)*.5)*h;
            float ancho = 1.5*pow(h,.5)*pow(max(0.,1.-h),.8)+.0001, dentro = (1.-abs(x)/ancho)*smoothstep(0.,.10,h)*(${alto.toFixed(2)}-h > 0. ? 1. : 0.), come = d.x*d.x*.75+(f-.5)*.35*d.x;
            float corte = ${dentro.toFixed(2)}+come*${(1 + k * .55).toFixed(2)}+h*${(k * .22).toFixed(2)}, a = smoothstep(corte,corte+max(.03,fwidth(dentro)*1.4),dentro); if(a < .02) discard;
            gl_FragColor = vec4(${color},a); 
            #include <colorspace_fragment>
          }` }));
      m.frustumCulled = false; m.renderOrder = 5 + k * .1; this.grupo.add(m);
    });
  }
  /** `sube`, metros por segundo que tira hacia arriba el calor. Con `raiz` la llama no se despega del suelo, y `sube` es cuánto se estira. */
  pon(x: number, y: number, z: number, vx: number, vy: number, vz: number, dura: number, talla: number, sube: number, raiz = false) {
    const i = this.i = (this.i + 1) % N; this.sitio.setXYZW(i, x, y, z, this.t.value); this.vel.setXYZW(i, vx, vy, vz, talla); this.dato.setXYZW(i, dura, sube, Math.random(), raiz ? 1 : 0); this.nuevas = Math.min(N, this.nuevas + 1); this.hasta = Math.max(this.hasta, i + 1);
  }
  actualiza() {
    if (this.nuevas) { const inicio = (this.i + 1 - this.nuevas + N) % N; for (const a of [this.sitio, this.vel, this.dato]) actualizaInstancias(a, this.nuevas, inicio); this.nuevas = 0; }
    const ahora = Math.fround(this.t.value); while (this.hasta > 0 && ahora - this.sitio.getW(this.hasta - 1) > this.dato.getX(this.hasta - 1) + .0001) this.hasta--;
    this.g.instanceCount = this.hasta; this.grupo.visible = this.hasta > 0;
  }
  limpia() { for (let i = 0; i < N; i++) this.sitio.setW(i, -99); this.sitio.needsUpdate = true; this.hasta = this.nuevas = 0; }
}

/** Resplandor: una mancha de luz cálida que respira. No tiene borde. */
function halo(t: { value: number }) {
  const m = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({ transparent: true, depthWrite: false, toneMapped: false, blending: THREE.AdditiveBlending, uniforms: { t, radio: { value: 1 }, fuerza: { value: 0 } },
    vertexShader: /* glsl */`uniform float radio; varying vec2 p; void main(){ p = position.xy; vec4 v = modelViewMatrix*vec4(0.,0.,0.,1.); v.xy += p*radio; gl_Position = projectionMatrix*v; }`,
    fragmentShader: /* glsl */`uniform float fuerza,t; varying vec2 p; void main(){ float r = 1.-min(1.,length(p)); r = r*r*(3.-2.*r); gl_FragColor = vec4(vec3(1.,.36,.07)*r*r*fuerza*(.88+.12*sin(t*13.+sin(t*7.3)*2.)),1.);
      #include <colorspace_fragment>
    }` })); m.frustumCulled = false; m.renderOrder = 3; return m;
}

interface Reguero { x: number; y: number; z: number; dir: number; largo: number; dura: number; t: number; van: number; /** una llamarada suelta que brota al acabar `dura`, y no una fila */ talla?: number }
interface Rescoldo { x: number; y: number; z: number; t: number; dura: number; brota: number }
/** la cabeza del martillo en los ejes del arma: centro, eje largo y medio grosor */
const CENTRO = new V(.076, .258, -.024), EJE = new V(.05, -.34, .94), PASO = .24;

export class FuegoVerdugo {
  readonly grupo = new THREE.Group(); private tiempo = { value: 0 }; private lenguas = new Lenguas(this.tiempo); private luz = halo(this.tiempo); private luzSuelo = halo(this.tiempo); private efectos: Efectos;
  private antes?: THREE.Vector3; private brota = 0; private ascuas = 0; private fuerza = .4; private regueros: Reguero[] = []; private rescoldos: Rescoldo[] = []; private ojos?: { hueso: THREE.Object3D; sitio: THREE.Vector3[] }; private de?: Figura; private suelo = 0;
  private p = new V(); private q = new V(); private v = new V();
  constructor(efectos: Efectos) { this.efectos = efectos; this.grupo.add(this.luz, this.luzSuelo, this.lenguas.grupo); }
  limpia() { this.lenguas.limpia(); this.regueros = []; this.rescoldos = []; this.antes = undefined; this.de = undefined; this.luz.visible = this.luzSuelo.visible = false; this.suelo = 0; }
  /** Lo que arde encima de él. `dt`, segundos que ha vivido el luchador en este dibujo. */
  sigue(f: Figura, l: Luchador, dt: number) {
    if (this.de !== f) { this.de = f; this.antes = undefined; this.buscaOjos(f); }
    const k = FICHAS.verdugo.escala, furia = !!l.furia, a = l.estado === 'ataque' ? l.ataque : undefined, g = a?.golpes, va = !!g && l.tClip < g.at(-1)!.hasta + .05, carga = g ? THREE.MathUtils.smoothstep(l.t, .1, cuando(a!.curva, g[0].desde)) : 0;
    const meta = l.estado === 'muerto' ? Math.max(0, .4 - l.t * .4) : l.estado === 'rendido' ? .2 : (furia ? .60 : .40) + (va ? (a!.rojo ? .95 : .42) * carga : 0); this.fuerza += (meta - this.fuerza) * (1 - Math.exp(-7 * dt)); const F = this.fuerza;
    f.espada.updateWorldMatrix(true, false); const M = f.espada.matrixWorld, p = this.p.copy(CENTRO).applyMatrix4(M), antes = this.antes ??= p.clone(), corre = p.distanceTo(antes), v = this.v.subVectors(p, antes).divideScalar(Math.max(dt, 1e-3)); if (corre > 1.5) antes.copy(p);
    if (dt > 1e-4) {
      // en calma arde hacia arriba; al moverlo, la llama se queda por donde ha pasado
      this.brota += dt * (24 + 46 * F) + Math.min(12, corre * (12 + 11 * F)); const n = Math.min(14, Math.floor(this.brota)); this.brota -= Math.floor(this.brota); const rapido = Math.min(1, v.length() / 9);
      for (let i = 0; i < n && F > .03; i++) {
        const s = entre(1), q = this.q.copy(EJE).multiplyScalar(s * .19); q.x += entre(.075); q.y += entre(.05); q.add(CENTRO).applyMatrix4(M).addScaledVector(v, -dt * Math.random());
        const u = Math.random(), talla = k * (.07 + .16 * u * u) * (.75 + F * .75) * (1 - rapido * .28), atras = -.05 - .15 * Math.random(); /* la punta de cada lengua queda hacia atrás, por donde venía */ this.lenguas.pon(q.x, q.y + .03, q.z, v.x * atras + entre(.35), v.y * atras + azar(.6), v.z * atras + entre(.35), azar(.62, .24) * (1 - rapido * .45), talla, (1.0 + F * 1.1) * (1 - rapido * .45));
      }
      this.ascuas += dt * (5 + 26 * F) + corre * 3; for (; this.ascuas >= 1; this.ascuas--) this.efectos.brasa(p.x + entre(.2), p.y + entre(.15), p.z + entre(.2), v.x * .28 + entre(1), azar(3.4, 1.2) + v.y * .2, v.z * .28 + entre(1), azar(1, .4), azar(.014, .007), Math.random() < .3 ? '#ffd27a' : '#ff8a26');
      if (Math.random() < dt * (1.5 + 3 * F)) this.efectos.humo(p.x, p.y + .45, p.z, entre(.2), .7, entre(.2), azar(1.1, .7), azar(.22, .12), '#2a2020', .30);
      if (furia && this.ojos && l.estado !== 'muerto') { this.ojos.hueso.updateWorldMatrix(true, false); for (const o of this.ojos.sitio) if (Math.random() < dt * 24) { const q = this.q.copy(o).applyMatrix4(this.ojos.hueso.matrixWorld); this.lenguas.pon(q.x, q.y, q.z, 0, .1, 0, azar(.30, .16), .034 * k, .8); } if (Math.random() < dt * 12) this.efectos.brasa(l.x + entre(.45), (l.suelo ?? 0) + azar(2.1, 1.1) * k, l.z + entre(.45), entre(.4), azar(2.2, .8), entre(.4), azar(1.1, .5), azar(.012, .006), '#ff9a34'); }
    }
    antes.copy(p); this.luz.visible = F > .05; this.luz.position.copy(p); this.luz.material.uniforms.radio.value = (.55 + F * .75) * k; this.luz.material.uniforms.fuerza.value = .16 + F * .30;
  }
  private buscaOjos(f: Figura) {
    this.ojos = undefined; const hueso = f.cabeza; f.raiz.traverse(o => { if (this.ojos || !(o instanceof THREE.SkinnedMesh) || !(o.material as THREE.Material).name?.startsWith('neon')) return; const i = o.skeleton.bones.findIndex(b => b.name === hueso.name), p = o.geometry.attributes.position, lados = [new V(), new V()], n = [0, 0], w = new V(); if (i < 0) return;
      for (let k = 0; k < p.count; k++) { w.fromBufferAttribute(p, k).applyMatrix4(o.bindMatrix).applyMatrix4(o.skeleton.boneInverses[i]); const x = p.getX(k) > 0 ? 1 : 0; lados[x].add(w); n[x]++; } this.ojos = { hueso, sitio: lados.map((s, k) => s.divideScalar(Math.max(1, n[k]))) }; });
  }
  /** El martillo se clava: la llama revienta hacia delante y, si el golpe la lleva, corre por el suelo. */
  clava(l: Luchador, x: number, z: number, dir: number, fuerza: number) {
    const y = l.suelo ?? 0, a = l.ataque, h = a?.golpes.find(g => g.fuego), g = Math.sqrt(this.efectos.lejos), furia = l.furia ? 1.25 : 1;
    for (let i = 0; i < Math.round(5 + 5 * fuerza * furia); i++) { const an = dir + entre(1.25), d = azar(1.25 * fuerza, .15); this.lenguas.pon(x + Math.sin(an) * d, y, z + Math.cos(an) * d, Math.sin(an) * .6, 0, Math.cos(an) * .6, azar(.55, .28), azar(.24, .12) * g * (.8 + .3 * fuerza) * (1.2 - d * .35), azar(2.4, 1), true); }
    for (let i = 0; i < Math.round(7 + 7 * fuerza * furia); i++) { const an = dir + (Math.random() + Math.random() - 1) * 1.5, v = azar(5.4, 1.2) * fuerza; this.lenguas.pon(x + Math.sin(an) * azar(.3), y + .06, z + Math.cos(an) * azar(.3), Math.sin(an) * v, azar(2.6, .6), Math.cos(an) * v, azar(.50, .24), azar(.26, .10) * g * (.7 + .3 * fuerza), azar(2, .8)); }
    for (let i = 0; i < 16 * fuerza * furia; i++) { const an = dir + entre(1.5), v = azar(5, 1); this.efectos.brasa(x, y + .1, z, Math.sin(an) * v, azar(7, 2.5), Math.cos(an) * v, azar(1.2, .5), azar(.018, .009), Math.random() < .35 ? '#ffd27a' : '#ff8a26'); }
    for (let i = 0; i < 5; i++) this.efectos.humo(x + entre(.3), y + .3, z + entre(.3), Math.sin(dir) * azar(1.6), azar(1.8, .7), Math.cos(dir) * azar(1.6), azar(1.3, .7), azar(.32, .18) * g, '#241a19', .42);
    this.suelo = Math.max(this.suelo, .8 * fuerza); this.luzSuelo.position.set(x, y + .35, z);
    if (h) this.regueros.push({ x, y, z, dir, largo: h.alcance * FICHAS[l.tipo].escala - 1.3, dura: Math.max(.12, cuando(a!.curva, h.hasta) - cuando(a!.curva, h.desde)), t: 0, van: 0 });
    else this.rescoldos.push(...Array.from({ length: 3 }, () => ({ x: x + entre(.35), y, z: z + entre(.35), t: 0, dura: azar(.9, .5), brota: 0 })));
  }
  /** Un golpe da en alguien: le salta la llama por detrás. */
  prende(x: number, y: number, z: number, dir: number, fuerte: boolean) {
    const g = Math.sqrt(this.efectos.lejos); for (let i = 0; i < (fuerte ? 16 : 8); i++) { const an = dir + (Math.random() + Math.random() - 1) * .9, v = azar(fuerte ? 6.5 : 4, 1); this.lenguas.pon(x, y + entre(.2), z, Math.sin(an) * v, azar(1.6, -.4), Math.cos(an) * v, azar(.48, .22), azar(.24, .10) * g, 1.2); }
  }
  /** El rugido: el fuego que llevaba dentro sale por todas partes, en columnas desiguales. */
  ruge(l: Luchador) {
    const y = l.suelo ?? 0; for (let i = 0, an = azar(6.28); i < 8; i++) { an += azar(1.25, .45); const largo = azar(2.7, 1.3); for (let d = azar(.75, .5); d < largo; d += azar(.46, .12)) this.regueros.push({ x: l.x + Math.sin(an + entre(.10)) * d, y, z: l.z + Math.cos(an + entre(.10)) * d, dir: an, largo: 0, dura: .06 + d * .07, t: 0, van: 0, talla: azar(.40, .09) * (1.25 - d / largo * .6) }); }
    for (let i = 0; i < 12; i++) { const an = azar(6.28), v = azar(4.6, 2); this.lenguas.pon(l.x + Math.sin(an) * .6, y + azar(1.2, .3), l.z + Math.cos(an) * .6, Math.sin(an) * v, azar(1.8, .3), Math.cos(an) * v, azar(.45, .22), azar(.20, .09), 1.4); }
    for (let i = 0; i < 46; i++) { const an = azar(6.28), v = azar(5, 1); this.efectos.brasa(l.x, y + azar(2, .4), l.z, Math.sin(an) * v, azar(7, 1), Math.cos(an) * v, azar(1.5, .6), azar(.018, .008), Math.random() < .35 ? '#ffd27a' : '#ff8a26'); } this.suelo = 1.1; this.luzSuelo.position.set(l.x, y + 1, l.z);
  }
  paso(dt: number, dtJuego: number) {
    const d = Math.max(dtJuego, dt * .55); this.tiempo.value += d; const g = Math.sqrt(this.efectos.lejos);
    for (const r of this.regueros) {
      r.t += d; if (r.talla) { if (r.t >= r.dura) { for (let i = 0; i < 2; i++) this.lenguas.pon(r.x + entre(.1), r.y, r.z + entre(.1), Math.sin(r.dir) * 1.4, 0, Math.cos(r.dir) * 1.4, azar(.70, .38), r.talla * azar(1.1, .6), azar(3, 1.3), true); if (Math.random() < .4) this.rescoldos.push({ x: r.x, y: r.y, z: r.z, t: 0, dura: azar(1.1, .6), brota: 0 }); } continue; }
      const llega = r.largo * Math.min(1, r.t / r.dura), s = Math.sin(r.dir), c = Math.cos(r.dir);
      for (; r.van * PASO < llega; r.van++) { const x = r.van * PASO, u = x / r.largo, talla = azar(.44, .30) * (1.12 - .45 * u) * g; for (let i = 0; i < 4; i++) { const l = entre(.10 + .26 * u); this.lenguas.pon(r.x + s * x + c * l, r.y, r.z + c * x - s * l, s * azar(3, 1), 0, c * azar(3, 1), azar(.62, .34), talla * azar(.85, .4), azar(2.6, 1.1), true); } this.rescoldos.push({ x: r.x + s * x + c * entre(.18), y: r.y, z: r.z + c * x - s * entre(.18), t: 0, dura: azar(1.3, .7), brota: Math.random() }); this.efectos.brasa(r.x + s * x, r.y + .1, r.z + c * x, s * 2 + entre(1), azar(5, 2), c * 2 + entre(1), azar(1, .4), azar(.015, .008), '#ff9a34'); this.luzSuelo.position.set(r.x + s * x, r.y + .4, r.z + c * x); this.suelo = Math.max(this.suelo, .7); }
    }
    this.regueros = this.regueros.filter(r => r.t < r.dura);
    for (const r of this.rescoldos) { r.t += d; for (r.brota += d * 11 * (1 - r.t / r.dura); r.brota >= 1; r.brota--) this.lenguas.pon(r.x + entre(.12), r.y + .03, r.z + entre(.12), entre(.15), .1, entre(.15), azar(.5, .3), azar(.15, .07) * g * (1.1 - .6 * r.t / r.dura), azar(1.6, .7), true); } this.rescoldos = this.rescoldos.filter(r => r.t < r.dura);
    this.suelo *= Math.exp(-3.4 * d); this.luzSuelo.visible = this.suelo > .03; this.luzSuelo.material.uniforms.fuerza.value = this.suelo * .55; this.luzSuelo.material.uniforms.radio.value = 1.6; this.lenguas.actualiza();
  }
  /** todo a la vista, para que sus programas se preparen al cargar */
  muestra() { this.luz.visible = this.luzSuelo.visible = this.lenguas.grupo.visible = true; }
}
