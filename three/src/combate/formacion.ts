// «Última Formación», el especial de la Capitana: seis espectros suyos forman en cuña a su espalda, salen uno a uno cuando ella los señala,
// rodean a los rivales y caen todos a la vez. Sus movimientos se graban al cargar con la figura del juego, tela incluida, y después
// solo se copian matrices: moverlos no vuelve a calcular ninguna animación.
import * as THREE from 'three';
import type { Taller } from './figura';
import { CAPA_AIRE } from './impetu';
import { ATAQUES, ESPECIALES, HEROES, Partida, cuando, enCurva, type Luchador } from './reglas';

const V = THREE.Vector3, CUANTOS = ESPECIALES.capitana.cruces, FPS = 60, CORRE = .40, SE_VA = .55;
const suave = (x: number) => { const t = Math.max(0, Math.min(1, x)); return t * t * (3 - 2 * t); };
/** Un movimiento grabado: por fotograma, las matrices de cada esqueleto y el sitio de la hoja, con el personaje en el origen. */
interface Cinta { huesos: Float32Array[][]; hoja: THREE.Matrix4[] }
/** No recalcula los huesos: usa los que se le escriben. */
class Copia extends THREE.Skeleton { override update() {} }
interface Alma { grupo: THREE.Group; material: THREE.ShaderMaterial; copias: Copia[]; hoja: THREE.Mesh[]; /** en la fila, tras cruzar y al caer */ casa: THREE.Vector3; fin: THREE.Vector3; puesto: THREE.Vector3; blanco: THREE.Vector3; pasado: boolean }

export class Formacion {
  readonly grupo = new THREE.Group(); private almas: Alma[] = []; private cintas: Partial<Record<'guardia' | 'corre' | 'cae', Cinta>> = {}; private cae = .8; private giro = 0; private forma = false; private tras = -1; private cota = 0; private w = new THREE.Matrix4(); private q = new THREE.Quaternion(); private p = new V(); private uno = new V(1, 1, 1);
  /** uno de ellos atraviesa a un rival */ alPasar?: (x: number, z: number, dir: number, n: number) => void;
  /** el golpe conjunto: dónde cae cada hoja */ alCaer?: (x: number, z: number, dir: number) => void;
  get activa() { return this.forma || this.tras >= 0; }

  /** Graba los tres movimientos y prepara las siluetas. Una vez, durante la carga. */
  graba(taller: Taller) {
    const quien = 'capitana', f = taller.crea(quien), base: Luchador = { ...new Partida(1).encarna(quien).yo, x: 0, y: 0, z: 0, giro: 0, v: 0, estado: 'libre', clip: 'Sword_Idle' };
    const mallas: THREE.SkinnedMesh[] = [], hoja: THREE.Mesh[] = [], esqueletos: THREE.Skeleton[] = [];      // solo los contornos, que ya llevan unidas todas las piezas
    f.raiz.traverse(o => { if (!(o instanceof THREE.Mesh)) return; const m = o.material as THREE.Material; if (m.side !== THREE.BackSide || !(m instanceof THREE.MeshBasicMaterial)) return; if (o instanceof THREE.SkinnedMesh) { mallas.push(o); if (!esqueletos.includes(o.skeleton)) esqueletos.push(o.skeleton); } else hoja.push(o); });
    const graba = (nombre: string | undefined, dura: number): Cinta => {
      const a = nombre ? ATAQUES[nombre] : undefined, l: Luchador = { ...base, serie: base.serie + 1 + Object.keys(this.cintas).length }, c: Cinta = { huesos: [], hoja: [] };
      for (let i = 0; i < 45; i++) { l.t = l.tClip = i / FPS; l.clip = 'Sword_Idle'; f.sigue(l, 1 / FPS, false); f.raiz.updateMatrixWorld(true); }      // la tela se asienta antes de empezar
      if (a) Object.assign(l, { estado: 'ataque', ataque: a, nombreAtaque: nombre, clip: a.clip, serie: l.serie + 50 });
      for (let i = 0; i <= Math.round(dura * FPS); i++) {
        l.t = i / FPS; l.tClip = a ? enCurva(a.curva, l.t) : l.t; f.sigue(l, 1 / FPS, false); f.raiz.updateMatrixWorld(true);
        c.huesos.push(esqueletos.map(s => { s.update(); return (s.boneMatrices as Float32Array).slice(); })); c.hoja.push(hoja[0].matrixWorld.clone());
      }
      return c;
    };
    const remata = 'cap_sentencia', s = ATAQUES[remata]; this.cae = cuando(s.curva, s.suelo![0] - .02); this.cintas = { guardia: graba(undefined, 0) }; this.cintas.corre = graba(HEROES[quien].embiste, CORRE + .12); this.cintas.cae = graba(remata, this.cae + .25);
    for (let i = 0; i < CUANTOS; i++) {
      const material = pintura(false), filo = pintura(true), grupo = new THREE.Group(), copias = esqueletos.map(e => { const k = new Copia(e.bones, e.boneInverses); k.computeBoneTexture(); return k; }); grupo.visible = false; grupo.matrixAutoUpdate = false;
      const pon = (m: THREE.Mesh) => { m.matrixAutoUpdate = false; m.frustumCulled = false; m.renderOrder = 5; m.layers.set(CAPA_AIRE); grupo.add(m); };
      for (const m of mallas) { const n = new THREE.SkinnedMesh(m.geometry, material); n.bindMode = THREE.DetachedBindMode; n.bind(copias[esqueletos.indexOf(m.skeleton)], m.bindMatrix); n.matrix.copy(m.bindMatrix); pon(n); }
      const suyas = hoja.map(m => { const n = new THREE.Mesh(m.geometry, filo); pon(n); return n; });
      filo.uniforms.x = material.uniforms.x; this.almas.push({ grupo, material, copias, hoja: suyas, casa: new V(), fin: new V(), puesto: new V(), blanco: new V(), pasado: false }); this.grupo.add(grupo);
    }
    f.suelta();
  }
  private posa(a: Alma, c: Cinta, t: number) {
    const n = c.huesos.length - 1, x = Math.max(0, Math.min(n, t * FPS)), i = Math.min(Math.max(0, n - 1), Math.floor(x)), j = Math.min(n, i + 1), u = x - i;
    a.copias.forEach((k, s) => { const A = c.huesos[i][s], B = c.huesos[j][s], m = k.boneMatrices as Float32Array; for (let e = 0; e < A.length; e++) m[e] = A[e] + (B[e] - A[e]) * u; k.boneTexture!.needsUpdate = true; });
    for (const h of a.hoja) for (let e = 0; e < 16; e++) h.matrix.elements[e] = c.hoja[i].elements[e] + (c.hoja[j].elements[e] - c.hoja[i].elements[e]) * u;
  }
  private coloca(a: Alma, p: THREE.Vector3, dir: number, /** 0, entero; 1, deshecho */ deshecho: number) { a.grupo.visible = deshecho < 1; a.material.uniforms.x.value = Math.max(0, deshecho); a.grupo.matrix.copy(this.w.compose(this.p.set(p.x, this.cota, p.z), this.q.setFromAxisAngle(EJE, dir), this.uno)); a.grupo.matrixWorldNeedsUpdate = true; }

  paso(p: Partida, dt: number, dtJuego: number, cota: number) {
    const e = p.especial, { almas, cintas } = this; if (!almas.length) return;
    if (!e || e.tandas) {      // ya han caído: se deshacen donde están
      if (this.forma) { this.forma = false; this.tras = 0; for (const a of almas) this.alCaer?.(a.puesto.x + (a.blanco.x - a.puesto.x) * .8, a.puesto.z + (a.blanco.z - a.puesto.z) * .8, Math.atan2(a.blanco.x - a.puesto.x, a.blanco.z - a.puesto.z)); }
      if (this.tras < 0) return; this.tras += Math.max(dtJuego, dt * .5); const x = this.tras / SE_VA; if (x >= 1) return this.limpia();
      for (const a of almas) { this.posa(a, cintas.cae!, this.cae + this.tras); this.coloca(a, a.puesto, Math.atan2(a.blanco.x - a.puesto.x, a.blanco.z - a.puesto.z), x); } return;
    }
    const T = p.tecnica, yo = p.yo; if (!this.forma) {
      this.forma = true; this.tras = -1; this.cota = cota; this.giro = yo.giro; const s = Math.sin(yo.giro), c = Math.cos(yo.giro);
      almas.forEach((a, i) => { const l = i % 2 ? -1 : 1, k = Math.floor(i / 2); a.pasado = false; const lado = l * (1.05 + .92 * k), detras = .55 + .75 * k; a.casa.set(yo.x + c * lado - s * detras, 0, yo.z - s * lado - c * detras); });
    }
    almas.forEach((a, i) => {
      const c = e.cruces[i], k = Math.floor(i / 2); if (!c || e.n <= i) { this.posa(a, cintas.guardia!, 0); return this.coloca(a, a.casa, this.giro, 1 - suave((e.t - .34 - k * .13) / .34)); }
      const t = e.t - c.t0; if (!a.pasado) {      // el sitio de cada uno se decide al salir: al otro lado del rival, en abanico
        a.pasado = true; const r = p.buscar(c.a); a.blanco.set(r?.x ?? e.x, 0, r?.z ?? e.z); const hacia = Math.atan2(a.blanco.x - yo.x, a.blanco.z - yo.z), g = hacia + (i - (CUANTOS - 1) / 2) * .74; a.fin.set(a.blanco.x + Math.sin(g) * 2.5, 0, a.blanco.z + Math.cos(g) * 2.5); a.puesto.set(a.blanco.x + Math.sin(g) * 1.45, 0, a.blanco.z + Math.cos(g) * 1.45);
        this.alPasar?.(a.blanco.x, a.blanco.z, Math.atan2(a.fin.x - a.casa.x, a.fin.z - a.casa.z), i);
      }
      const va = Math.atan2(a.fin.x - a.casa.x, a.fin.z - a.casa.z), salta = e.t - (e.estalla - this.cae);
      if (e.n > T.cruces && salta > 0) { const u = suave(salta / (this.cae * .92)), vuelve = Math.atan2(a.blanco.x - a.puesto.x, a.blanco.z - a.puesto.z); let d = (vuelve - va) % (2 * Math.PI); if (d > Math.PI) d -= 2 * Math.PI; if (d < -Math.PI) d += 2 * Math.PI; this.posa(a, cintas.cae!, salta); return this.coloca(a, SITIO.lerpVectors(a.fin, a.puesto, u), va + d * suave(salta / (this.cae * .5)), 0); }
      const u = Math.min(1, t / CORRE); this.posa(a, cintas.corre!, t); this.coloca(a, SITIO.lerpVectors(a.casa, a.fin, 1 - (1 - u) ** 2.2), va, 0);
    });
  }
  /** todos visibles, para compilar su programa durante la carga */
  muestra(si: boolean) { for (const a of this.almas) a.grupo.visible = si; }
  limpia() { this.forma = false; this.tras = -1; for (const a of this.almas) a.grupo.visible = false; }
}
const EJE = new V(0, 1, 0), SITIO = new V();

/** Ámbar en el canto y granate casi transparente por dentro, con un fuego lento que le sube por el cuerpo; al irse se deshace en vetas, sin cortes. `hoja`: la katana, encendida entera. */
function pintura(hoja: boolean) {
  return new THREE.ShaderMaterial({
    transparent: true, toneMapped: false, uniforms: { x: { value: 0 } }, defines: { ...hoja && { HOJA: 1 }, CANTO: 'vec3(1.,.90,.62)' },
    vertexShader: /* glsl */`varying vec3 n,ojo,sitio;
      #include <common>
      #include <skinning_pars_vertex>
      void main(){
        #include <beginnormal_vertex>
        #include <skinbase_vertex>
        #include <skinnormal_vertex>
        #include <begin_vertex>
        #include <skinning_vertex>
        vec4 v = modelViewMatrix*vec4(transformed,1.); sitio = (modelMatrix*vec4(transformed,1.)).xyz; n = normalize(mat3(modelViewMatrix)*objectNormal); ojo = normalize(-v.xyz); gl_Position = projectionMatrix*v; }`,
    fragmentShader: /* glsl */`uniform float x; varying vec3 n,ojo,sitio;
      float azar(vec3 p){ return fract(sin(dot(p,vec3(127.1,311.7,74.7)))*43758.5453); }
      float ruido(vec3 p){ vec3 i = floor(p), f = fract(p); f = f*f*(3.-2.*f); return mix(mix(mix(azar(i),azar(i+vec3(1,0,0)),f.x),mix(azar(i+vec3(0,1,0)),azar(i+vec3(1,1,0)),f.x),f.y),mix(mix(azar(i+vec3(0,0,1)),azar(i+vec3(1,0,1)),f.x),mix(azar(i+vec3(0,1,1)),azar(i+vec3(1,1,1)),f.x),f.y),f.z); }
      void main(){ float canto = pow(1.-abs(dot(normalize(n),normalize(ojo))),2.1), r = ruido(sitio*vec3(15.,1.7,15.))*.62+ruido(sitio*vec3(46.,5.,46.))*.38;
        if(r < x*1.05-.05) discard; float filo = 1.-smoothstep(0.,.14,r-x*1.05+.05);
        #ifdef HOJA
          vec3 c = mix(vec3(.95,.40,.08),vec3(1.20,.80,.34),canto); float a = .62+.30*canto;
        #else
          float arde = smoothstep(.52,.86,r); vec3 c = mix(vec3(.17,.010,.03),vec3(1.10,.60,.15),min(1.,canto*1.25))+vec3(.75,.24,.05)*arde*.55; float a = .30+.62*canto+arde*.22;
        #endif
        c += CANTO*filo*.7*step(.02,x); gl_FragColor = vec4(c,(a+filo*.4)*(1.-x*x));
        #include <colorspace_fragment>
      }`
  });
}
