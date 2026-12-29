// Las espadas de «Mil Espadas», el especial de Xiake. Son hojas rectas de luz de luna con cuerpo: brota cada una de abajo arriba, espera
// abierta en abanico a su espalda, sale disparada, se clava en el suelo junto a un rival y al final se deshace en vetas. La última es enorme.
// La idea viene de las espadas voladoras de SoloWarriors; el código y el dibujo son de aquí.
import * as THREE from 'three';
import { CAPA_AIRE } from './impetu';
import { actualizaInstancias } from './instancias';

const V = THREE.Vector3, PEQUENAS = 8, TODAS = PEQUENAS + 1, ARRIBA = new V(0, 1, 0);
const suave = (x: number) => { const t = Math.max(0, Math.min(1, x)); return t * t * (3 - 2 * t); };
/** Una espada recta de doble filo de 1,16 m, con la punta en +Y y el origen en la guarda. */
function hoja() {
  const P: number[] = [], C: number[] = [], pon = (a: number[], b: number[], c: number[], filo: [number, number, number]) => { P.push(...a, ...b, ...c); C.push(...filo); };
  const rombo = (y: number, w: number, g: number) => [[w, y, 0], [0, y, g], [-w, y, 0], [0, y, -g]], tramos: [number, number, number][] = [[.03, .052, .013], [.10, .044, .012], [.45, .046, .011], [.70, .050, .010], [.80, .040, .008], [.90, .0005, .0005]];
  for (let k = 0; k < tramos.length - 1; k++) { const a = rombo(...tramos[k]), b = rombo(...tramos[k + 1]); for (let i = 0; i < 4; i++) { const j = (i + 1) % 4, f = (n: number) => n % 2 ? 0 : 1; pon(a[i], a[j], b[j], [f(i), f(j), f(j)]); pon(a[i], b[j], b[i], [f(i), f(j), f(i)]); } }
  const caja = (perfil: [number, number, number][]) => { for (let k = 0; k < perfil.length - 1; k++) { const a = rombo(...perfil[k]), b = rombo(...perfil[k + 1]); for (let i = 0; i < 4; i++) { const j = (i + 1) % 4; pon(a[i], a[j], b[j], [.35, .35, .35]); pon(a[i], b[j], b[i], [.35, .35, .35]); } } };
  caja([[-.012, .001, .001], [.0, .115, .028], [.022, .135, .024], [.044, .046, .018]]); caja([[-.215, .017, .017], [-.10, .022, .019], [-.005, .018, .017]]); caja([[-.262, .001, .001], [-.240, .034, .030], [-.212, .017, .017]]);
  const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('filo', new THREE.Float32BufferAttribute(C, 1)); g.computeVertexNormals(); return g;
}
type Fase = 'nada' | 'espera' | 'vuela' | 'clavada' | 'rota';
interface Espada { fase: Fase; t: number; p: THREE.Vector3; /** hacia dónde apunta */ d: THREE.Vector3; de: THREE.Vector3; dDe: THREE.Vector3; a: THREE.Vector3; dA: THREE.Vector3; talla: number; brota: number; rompe: number; tarda: number; tarde: number; estira: number }

export class Espadas {
  readonly malla: THREE.Mesh<THREE.InstancedBufferGeometry, THREE.ShaderMaterial>; readonly todas: Espada[] = []; /** avisa cuando una se clava */ alClavar?: (i: number, p: THREE.Vector3, d: THREE.Vector3) => void; private at: THREE.InstancedBufferAttribute[]; private q = new THREE.Quaternion(); private v = new V(); private w = new V();
  constructor(tiempo: { value: number }) {
    const g = hoja(); g.instanceCount = TODAS; this.at = ['sitio', 'gira', 'estado'].map(n => { const a = new THREE.InstancedBufferAttribute(new Float32Array(TODAS * 4), 4).setUsage(THREE.DynamicDrawUsage); g.setAttribute(n, a); return a; });
    for (let i = 0; i < TODAS; i++) this.todas.push({ fase: 'nada', t: 0, p: new V(), d: new V(0, 1, 0), de: new V(), dDe: new V(), a: new V(), dA: new V(), talla: 1, brota: 0, rompe: 0, tarda: .14, tarde: 0, estira: 1 });
    this.malla = new THREE.Mesh(g, new THREE.ShaderMaterial({
      transparent: true, premultipliedAlpha: true, side: THREE.DoubleSide, toneMapped: false, uniforms: { t: tiempo },
      // estado: cuánto ha brotado, cuánto se ha deshecho, cuánto se estira al volar y semilla
      vertexShader: /* glsl */`attribute vec4 sitio,gira,estado; attribute float filo; uniform float t; varying vec3 n,ojo,local; varying float f; flat varying vec4 e;
        vec3 rota(vec4 q, vec3 v){ return v+2.*cross(q.xyz,cross(q.xyz,v)+q.w*v); }
        void main(){ e = estado; f = filo; local = position; vec3 p = position; p.y = p.y > 0. ? p.y : p.y*estado.z; p.xz *= 1.+.35*(1.-smoothstep(0.,.25,estado.x));
          if(sitio.w <= 0.){ gl_Position = vec4(2.,2.,2.,1.); return; }
          vec4 v = viewMatrix*vec4(sitio.xyz+rota(gira,p*sitio.w),1.); n = normalize(mat3(viewMatrix)*rota(gira,normal)); ojo = normalize(-v.xyz); gl_Position = projectionMatrix*v; }`,
      fragmentShader: /* glsl */`uniform float t; varying vec3 n,ojo,local; varying float f; flat varying vec4 e;
        float azar(vec3 p){ return fract(sin(dot(p,vec3(127.1,311.7,74.7)))*43758.5453); }
        float ruido(vec3 p){ vec3 i = floor(p), u = fract(p); u = u*u*(3.-2.*u); return mix(mix(mix(azar(i),azar(i+vec3(1,0,0)),u.x),mix(azar(i+vec3(0,1,0)),azar(i+vec3(1,1,0)),u.x),u.y),mix(mix(azar(i+vec3(0,0,1)),azar(i+vec3(1,0,1)),u.x),mix(azar(i+vec3(0,1,1)),azar(i+vec3(1,1,1)),u.x),u.y),u.z); }
        void main(){
          float alto = (local.y+.262)/1.162, r = ruido(vec3(local.x*42.,local.y*9.+e.w*31.,local.z*42.)); if(alto > e.x*1.12+(r-.5)*.12) discard; float frente = smoothstep(.16,0.,e.x*1.12-alto)*(1.-smoothstep(.96,1.,e.x));      // brota desde el pomo
          float queda = r-e.y*1.05+.05; if(queda < 0.) discard; float brasa = (1.-smoothstep(0.,.16,queda))*step(.01,e.y);
          vec3 N = normalize(n)*(gl_FrontFacing ? 1. : -1.); float canto = pow(1.-abs(dot(N,normalize(ojo))),1.8), luz = .5+.5*dot(N,normalize(vec3(.35,.8,.45))), vena = smoothstep(.35,.75,ruido(vec3(local.x*30.,local.y*5.-t*1.7,e.w*9.)));
          float empuna = smoothstep(.045,.03,local.y); vec3 acero = mix(vec3(.06,.09,.22),vec3(.42,.52,.80),smoothstep(.34,.70,luz)); acero += vec3(.30,.36,.50)*smoothstep(.80,.84,luz)+vec3(.20,.28,.52)*vena*.55; acero = mix(acero,mix(vec3(.05,.05,.09),vec3(.42,.46,.60),smoothstep(.35,.9,luz)),empuna*.82);
          float canal = smoothstep(.34,.20,f)*(1.-empuna)*(1.-smoothstep(.62,.72,local.y)); acero = mix(acero,vec3(.10,.15,.38)+vec3(.55,.72,1.1)*smoothstep(.55,.8,ruido(vec3(3.,local.y*26.,e.w*17.)))*smoothstep(.16,.04,f),canal*.85);      // el canal, con un hilo de luz dentro
          float mango = smoothstep(-.215,-.21,local.y)*smoothstep(-.008,-.013,local.y); acero = mix(acero,mix(vec3(.02,.02,.05),vec3(.20,.23,.36),smoothstep(.35,.65,abs(fract(local.y*30.+local.x*9.)-.5)*2.)),mango);      // encordado
          vec3 c = acero+vec3(.34,.46,.85)*canto*.45+vec3(.95,.98,1.05)*smoothstep(.80,.97,f)*(1.-empuna)*.8+vec3(.9,.95,1.)*frente*1.3+vec3(.85,.92,1.)*brasa*1.2;
          float a = mix(.90,.72,canto); gl_FragColor = vec4(c*a,a);
          #include <colorspace_fragment>
        }`
    })); this.malla.frustumCulled = false; this.malla.renderOrder = 5; this.malla.layers.set(CAPA_AIRE); this.malla.visible = false;
  }
  get vivas() { return this.todas.some(e => e.fase !== 'nada'); }
  limpia() { for (const e of this.todas) e.fase = 'nada'; this.escribe(); this.malla.visible = false; }
  /** El abanico a su espalda. `abre`, de 0 a 1; `alta`, visto desde arriba: se tumba hacia atrás para que no se vea de canto. */
  abanico(x: number, z: number, cota: number, giro: number, abre: number, r: number, alta: boolean, t: number) {
    const s = Math.sin(giro), c = Math.cos(giro);
    for (let i = 0; i < PEQUENAS; i++) {
      const e = this.todas[i]; if (e.fase !== 'nada' && e.fase !== 'espera') continue; const orden = Math.abs(i - (PEQUENAS - 1) / 2) / PEQUENAS, k = suave((abre - orden * .55) / .55); if (k <= 0) continue; e.fase = 'espera';
      const an = (i - (PEQUENAS - 1) / 2) * .315 * (.35 + .65 * k), lado = Math.sin(an), sube = Math.cos(an), atras = alta ? .85 : .26, radio = (.62 + .34 * k) * r, flota = Math.sin(t * 2.3 + i * 1.7) * .025;
      e.d.set(c * lado - s * atras * sube, sube * (alta ? .55 : 1), -s * lado - c * atras * sube).normalize(); e.p.set(x - s * .34, cota + 1.18 + flota + (k - 1) * .5, z - c * .34).addScaledVector(e.d, radio); e.talla = r * 1.0; e.brota = k; e.rompe = 0; e.estira = 1;
    }
  }
  /** Sale hacia el sitio `a`, donde queda clavada con la punta hacia `d`. */
  lanza(i: number, a: THREE.Vector3, d: THREE.Vector3, tarda: number) { const e = this.todas[i]; if (e.fase === 'nada') { e.p.copy(a).addScaledVector(d, -4); e.d.copy(d); e.talla = 1; } e.fase = 'vuela'; e.t = 0; e.tarda = tarda; e.de.copy(e.p); e.dDe.copy(e.d); e.a.copy(a); e.dA.copy(d).normalize(); e.brota = 1; }
  /** La grande: se forma en lo alto durante `forma` segundos y cae en `cae`. */
  suelta(x: number, y: number, z: number, d: THREE.Vector3, talla: number, forma: number, cae: number) { const e = this.todas[PEQUENAS]; e.fase = 'vuela'; e.t = 0; e.tarde = forma; e.tarda = cae; e.talla = talla; e.brota = 0; e.rompe = 0; e.dDe.copy(e.dA.copy(d).normalize()); e.d.copy(e.dA); e.a.set(x, y, z).addScaledVector(e.dA, -.80 * talla); e.de.copy(e.a).addScaledVector(e.dA, -.95 * talla); e.p.copy(e.de); }
  rompe(grande: boolean, tarda: number) { this.todas.forEach((e, i) => { if (e.fase === 'nada' || e.fase === 'rota' || grande !== (i === PEQUENAS)) return; e.fase = 'rota'; e.t = 0; e.tarda = tarda * (grande ? 1 : .75 + .5 * ((i * .37) % 1)); }); }
  paso(dt: number) {
    if (!this.vivas) { this.malla.visible = false; return; }
    this.todas.forEach((e, i) => {
      if (e.fase === 'nada' || e.fase === 'espera') return; e.t += dt; const grande = i === PEQUENAS;
      if (e.fase === 'vuela') {
        let u: number; if (grande) { e.brota = suave(e.t / (e.tarde * .8)); u = Math.max(0, (e.t - e.tarde) / e.tarda); } else u = e.t / e.tarda;
        const k = Math.min(1, u), va = k * k * (1.6 - .6 * k); e.p.lerpVectors(e.de, e.a, va); if (!grande) e.p.y += Math.sin(Math.PI * Math.min(1, va * 1.05)) * .55 * (1 - va); e.d.lerpVectors(e.dDe, e.dA, suave(k * 2.2)).normalize(); e.estira = 1 + (u > 0 ? 3.2 * k * (1 - k * k) : 0);
        if (u >= 1) { e.fase = 'clavada'; e.t = 0; e.estira = 1; e.p.copy(e.a); e.d.copy(e.dA); this.alClavar?.(i, this.w.copy(e.p).addScaledVector(e.d, .84 * e.talla), e.d); }
      } else if (e.fase === 'clavada') { const vibra = Math.sin(e.t * 70) * .045 * Math.exp(-e.t * 11) * (grande ? .3 : 1); e.d.copy(e.dA); e.d.x += vibra; e.d.normalize(); }
      else if ((e.rompe = e.t / e.tarda) >= 1) e.fase = 'nada';
    });
    this.escribe(); this.malla.visible = this.vivas;
  }
  private escribe() {
    const [a, b, c] = this.at; this.todas.forEach((e, i) => { a.setXYZW(i, e.p.x, e.p.y, e.p.z, e.fase === 'nada' ? 0 : e.talla); this.q.setFromUnitVectors(ARRIBA, this.v.copy(e.d)); b.setXYZW(i, this.q.x, this.q.y, this.q.z, this.q.w); c.setXYZW(i, e.brota, e.fase === 'rota' ? e.rompe : 0, e.estira, (i * .618) % 1); });
    for (const x of this.at) actualizaInstancias(x, TODAS);
  }
}
