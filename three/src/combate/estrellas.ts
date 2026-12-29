// Las rocas de «Lluvia de Meteoros», el especial de Ronin. Son piedra con cuerpo: caen al rojo por la cara que corta el aire, con vetas
// encendidas, y al dar en el suelo saltan en pedazos que ruedan y se enfrían. La cola de fuego la pone cataclismo.ts.
// La idea es del Ronin de SoloWarriors; el código y el dibujo son de aquí. Sin anillos ni líneas.
import * as THREE from 'three';
import { ORO } from './cataclismo';
import { CAPA_AIRE } from './impetu';
import { actualizaInstancias } from './instancias';

const V = THREE.Vector3, PEQUENAS = 6, ROCAS = PEQUENAS + 1, TROZOS = 44, TODAS = ROCAS + TROZOS;
/** Una esfera abollada con caras planas. La misma sirve para la roca y, a menor tamaño, para sus pedazos. */
function roca() {
  const de = new THREE.IcosahedronGeometry(1, 3), p = de.attributes.position, g = new THREE.InstancedBufferGeometry(), v = new V(), P: number[] = [];
  for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i).normalize(); const { x, y, z } = v, r = .86 + .13 * Math.sin(x * 2.7 + 1.3) * Math.cos(z * 3.1 - y * 2) + .08 * Math.sin(y * 5.3 + x * 4.1) + .05 * Math.sin(z * 9.7 + y * 7.9); v.multiplyScalar(r); v.y *= .88; P.push(v.x, v.y, v.z); }
  g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.computeVertexNormals(); de.dispose(); return g;
}
export interface Roca { viva: boolean; cae: boolean; t: number; tarda: number; talla: number; p: THREE.Vector3; de: THREE.Vector3; a: THREE.Vector3; /** hacia dónde cae */ d: THREE.Vector3 }
interface Trozo { t: number; vida: number; talla: number; p: THREE.Vector3; v: THREE.Vector3; gira: THREE.Vector3; cota: number }

export class Estrellas {
  readonly malla: THREE.Mesh<THREE.InstancedBufferGeometry, THREE.ShaderMaterial>; readonly rocas: Roca[] = []; private trozos: Trozo[] = []; private at: THREE.InstancedBufferAttribute[]; private q = new THREE.Quaternion(); private e = new THREE.Euler(); private i = 0;
  /** avisa cuando una da en el suelo; la número 6 es la grande */ alCaer?: (i: number, r: Roca) => void;
  constructor() {
    const g = roca(); g.instanceCount = TODAS; this.at = ['sitio', 'gira', 'estado'].map(n => { const a = new THREE.InstancedBufferAttribute(new Float32Array(TODAS * 4), 4).setUsage(THREE.DynamicDrawUsage); g.setAttribute(n, a); return a; });
    for (let i = 0; i < ROCAS; i++) this.rocas.push({ viva: false, cae: false, t: 0, tarda: .3, talla: 1, p: new V(), de: new V(), a: new V(), d: new V(0, -1, 0) });
    for (let i = 0; i < TROZOS; i++) this.trozos.push({ t: 1, vida: 0, talla: 0, p: new V(), v: new V(), gira: new V(), cota: 0 });
    this.malla = new THREE.Mesh(g, new THREE.ShaderMaterial({
      transparent: true, toneMapped: false, uniforms: { oro: ORO },      // entre los transparentes para que la penumbra no la apague
      // estado: hacia dónde cae (xyz) y lo caliente que está
      vertexShader: /* glsl */`attribute vec4 sitio,gira,estado; varying vec3 n,local; varying float frente; flat varying float calor,semilla;
        vec3 rota(vec4 q, vec3 v){ return v+2.*cross(q.xyz,cross(q.xyz,v)+q.w*v); }
        void main(){ calor = estado.w; semilla = float(gl_InstanceID)*1.7; local = position; n = rota(gira,normal); frente = dot(rota(gira,normalize(position)),estado.xyz);
          gl_Position = sitio.w <= 0. ? vec4(2.,2.,2.,1.) : projectionMatrix*viewMatrix*vec4(sitio.xyz+rota(gira,position)*sitio.w,1.); }`,
      fragmentShader: /* glsl */`uniform float oro; varying vec3 n,local; varying float frente; flat varying float calor,semilla;
        float azar(vec3 p){ return fract(sin(dot(p,vec3(127.1,311.7,74.7)))*43758.5453); }
        float ruido(vec3 p){ vec3 i = floor(p), u = fract(p); u = u*u*(3.-2.*u); return mix(mix(mix(azar(i),azar(i+vec3(1,0,0)),u.x),mix(azar(i+vec3(0,1,0)),azar(i+vec3(1,1,0)),u.x),u.y),mix(mix(azar(i+vec3(0,0,1)),azar(i+vec3(1,0,1)),u.x),mix(azar(i+vec3(0,1,1)),azar(i+vec3(1,1,1)),u.x),u.y),u.z); }
        void main(){ vec3 p = local*2.6+semilla; float g = ruido(p*2.7), a = abs(ruido(p)-.5)*2., luz = smoothstep(.02,.10,dot(normalize(n),normalize(vec3(.35,.75,.45))));
          vec3 piedra = mix(vec3(.070,.052,.060),vec3(.30,.225,.20),luz)*(.74+.52*g);
          float veta = (1.-smoothstep(.03,.17,a+(g-.5)*.12))*calor, cara = smoothstep(.10,.95,frente+(g-.5)*.7)*calor;
          vec3 c = mix(piedra,vec3(.82,.20,.045),min(1.,veta*.95+cara*.9)); c = mix(c,vec3(1.,.60,.18),smoothstep(.35,.95,cara+veta*.55)); c = mix(c,vec3(1.,.95,.78),smoothstep(.86,1.25,cara+veta*.35)); if(oro > 5.5 || oro < 4.5) c = piedra*1.25;      // solo las de Ronin y las del hacha arden; las demás son cascotes de losa
          gl_FragColor = vec4(c,1.); }`
    })); this.malla.frustumCulled = false; this.malla.renderOrder = 5; this.malla.layers.set(CAPA_AIRE); this.malla.visible = false;
  }
  get vivas() { return this.rocas.some(r => r.viva) || this.trozos.some(r => r.t < r.vida); }
  limpia() { for (const r of this.rocas) r.viva = false; for (const r of this.trozos) r.vida = 0; this.escribe(); this.malla.visible = false; }
  /** Cae sobre `a` en `tarda` segundos, viniendo de `alto` metros atrás. */
  lanza(i: number, a: THREE.Vector3, d: THREE.Vector3, alto: number, talla: number, tarda: number) { const r = this.rocas[i]; r.viva = r.cae = true; r.t = 0; r.tarda = tarda; r.talla = talla; r.d.copy(d).normalize(); r.a.copy(a).addScaledVector(r.d, -talla * .55); r.de.copy(r.a).addScaledVector(r.d, -alto); r.p.copy(r.de); }
  /** En pedazos: salen hacia donde caía, botan y se enfrían. */
  parte(i: number, cuantos: number, cota: number) {
    const r = this.rocas[i]; r.viva = false; const dir = Math.atan2(r.d.x, r.d.z), f = Math.sqrt(r.talla);
    for (let k = 0; k < cuantos; k++) { const t = this.trozos[this.i = (this.i + 1) % TROZOS], a = dir + (Math.random() + Math.random() - 1) * 2.4, v = (2 + Math.random() * 7) * f; t.t = 0; t.vida = 1 + Math.random() * .8; t.cota = cota; t.talla = r.talla * (.06 + .17 * Math.random() ** 2.2); t.p.copy(r.p).add(new V((Math.random() - .5) * r.talla, 0, (Math.random() - .5) * r.talla)); t.p.y = Math.max(cota + t.talla, t.p.y); t.v.set(Math.sin(a) * v, (1.8 + Math.random() * 5) * f, Math.cos(a) * v); t.gira.set(Math.random() * 14 - 7, Math.random() * 14 - 7, Math.random() * 6); }
  }
  paso(dt: number) {
    if (!this.vivas) { this.malla.visible = false; return; }
    this.rocas.forEach((r, i) => { if (!r.viva || !r.cae) return; r.t += dt; const u = Math.min(1, r.t / r.tarda); r.p.lerpVectors(r.de, r.a, u * (.55 + .45 * u)); if (u >= 1) { r.cae = false; this.alCaer?.(i, r); } });
    for (const t of this.trozos) { if (t.t >= t.vida) continue; t.t += dt; t.v.y -= 13 * dt; t.p.addScaledVector(t.v, dt); if (t.p.y < t.cota + t.talla * .6) { t.p.y = t.cota + t.talla * .6; t.v.set(t.v.x * .55, Math.abs(t.v.y) * .30, t.v.z * .55); t.gira.multiplyScalar(.6); } }
    this.escribe(); this.malla.visible = this.vivas;
  }
  private escribe() {
    const [a, b, c] = this.at; let k = 0;
    this.rocas.forEach((r, i) => { this.q.setFromEuler(this.e.set(i * 1.3 + r.t * 5 / Math.sqrt(r.talla), i * 2.1, r.t * 3)); a.setXYZW(k, r.p.x, r.p.y, r.p.z, r.viva ? r.talla : 0); b.setXYZW(k, this.q.x, this.q.y, this.q.z, this.q.w); c.setXYZW(k++, r.d.x, r.d.y, r.d.z, 1); });
    this.trozos.forEach((t, i) => { const x = t.vida ? t.t / t.vida : 1; this.q.setFromEuler(this.e.set(i + t.gira.x * t.t, i * 2.3 + t.gira.y * t.t, t.gira.z * t.t)); a.setXYZW(k, t.p.x, t.p.y, t.p.z, x < 1 ? t.talla * Math.min(1, (1 - x) * 4) : 0); b.setXYZW(k, this.q.x, this.q.y, this.q.z, this.q.w); c.setXYZW(k++, 0, -1, 0, Math.max(0, 1 - x * 1.5)); });
    for (const x of this.at) actualizaInstancias(x, TODAS);
  }
}
