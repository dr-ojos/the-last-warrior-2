// Los efectos con cuerpo del «Último Ocaso» (especial.ts decide cuándo sale cada uno):
//   Energia     llama espectral y explosión: volúmenes que se recorren rayo a rayo sobre un ruido en tres dimensiones
//   Brasas      motas de luz que acuden al guerrero, quedan suspendidas y salen despedidas
//   Fractura    el espacio alrededor de los rivales se quiebra en planos desplazados, como un cristal
//   Esquirlas   los trozos de ese cristal, que doblan la imagen que tienen detrás
//   Resplandor  la luz que desborda, los rayos del estallido y el fotograma de impacto
// Todo se ve por su volumen, su luz o lo que deforma: nada de líneas sueltas, anillos ni discos.
import * as THREE from 'three';
import { CAPA_AIRE } from './impetu';
import { actualizaInstancias } from './instancias';

const V = THREE.Vector3;
type Reloj = { value: number };
const dinamico = (g: THREE.BufferGeometry, nombre: string, n: number) => { const a = new THREE.InstancedBufferAttribute(new Float32Array(n * 4), 4).setUsage(THREE.DynamicDrawUsage); g.setAttribute(nombre, a); return a; };

/** Ruido suave que se repite en los tres ejes. Se calcula una vez al cargar. */
function ruido3(lado = 48) {
  const datos = new Uint8Array(lado ** 3), capas = [6, 12, 24].map((n, c) => ({ n, peso: [.56, .29, .15][c], v: Float32Array.from({ length: n ** 3 }, () => Math.random()) })), curva = (f: number) => f * f * (3 - 2 * f);
  for (const { n, peso, v } of capas) {
    const eje = Array.from({ length: lado }, (_, i) => { const p = i * n / lado, a = Math.floor(p); return [a, (a + 1) % n, curva(p - a)]; });
    for (let z = 0, i = 0; z < lado; z++) for (let y = 0; y < lado; y++) for (let x = 0; x < lado; x++, i++) {
      const [x0, x1, fx] = eje[x], [y0, y1, fy] = eje[y], [z0, z1, fz] = eje[z], fila = (Y: number, Z: number) => { const o = (Z * n + Y) * n; return v[o + x0] + (v[o + x1] - v[o + x0]) * fx; };
      const a = fila(y0, z0), b = fila(y0, z1), p = a + (fila(y1, z0) - a) * fy, q = b + (fila(y1, z1) - b) * fy; datos[i] += (p + (q - p) * fz) * peso * 255;
    }
  }
  const t = new THREE.Data3DTexture(datos, lado, lado, lado); t.format = THREE.RedFormat; t.minFilter = t.magFilter = THREE.LinearFilter; t.wrapS = t.wrapT = t.wrapR = THREE.RepeatWrapping; t.unpackAlignment = 1; t.needsUpdate = true; return t;
}

/** Copia de lo ya pintado, para lo que dobla la imagen. La capa del aire no se ve en el reflejo, así que solo se copia desde la cámara principal. */
class Copia {
  readonly fondo = { value: new THREE.FramebufferTexture(1, 1) }; readonly pantalla = { value: new THREE.Vector2(1, 1) }; private mide = new THREE.Vector2();
  toma(r: THREE.WebGLRenderer) {
    if (r.getRenderTarget()) return; r.getDrawingBufferSize(this.mide);
    if (!this.mide.equals(this.pantalla.value)) { this.fondo.value.dispose(); this.fondo.value = new THREE.FramebufferTexture(this.mide.x, this.mide.y); this.fondo.value.minFilter = this.fondo.value.magFilter = THREE.LinearFilter; this.pantalla.value.copy(this.mide); }
    r.copyFramebufferToTexture(this.fondo.value);
  }
}

/** Las dos últimas solo existen en el sombreador de los estilos (`conEstilo`): a los héroes con especial propio no les cuesta nada. */
export const enum Forma { Aura, Estela, Estallido, Hoja, Ala, Luna, Tromba, Sol }
/** 0, la llama turquesa del ronin; 1, la luz de oro de Rai; 2, la de luna de Xiake; 3, violeta y cian de Ren; 4, el rojo y naranja de Kira; 5, las ascuas de Ronin; 6, el ámbar de la Capitana; y, de los estilos, 7 jade, 8 azul y 9 oro blanco. Con 0 los colores no cambian. */
export const ORO = { value: 0 };
const TINTE = /* glsl */`uniform float oro; vec3 rampa(vec3 a, vec3 b, vec3 c, float s){ return s < .5 ? mix(a,b,s*2.) : mix(b,c,s*2.-1.); }
        vec3 tinte(vec3 c){ float m = max(c.r,max(c.g,c.b)), s = m > 0. ? 1.-min(c.r,min(c.g,c.b))/m : 0.;
          if(oro > 2.5) return m*(oro < 3.5 ? rampa(vec3(1.,.98,1.05),vec3(.38,.80,1.25),vec3(.60,.22,1.22),s) : oro < 4.5 ? rampa(vec3(1.05,.97,.80),vec3(1.32,.52,.14),vec3(1.22,.15,.07),s) : oro < 5.5 ? rampa(vec3(1.05,.98,.82),vec3(1.28,.72,.24),vec3(1.12,.37,.08),s) : oro < 6.5 ? rampa(vec3(1.06,1.02,.86),vec3(1.30,.94,.32),vec3(1.02,.44,.10),s) : oro < 7.5 ? rampa(vec3(.96,1.05,.94),vec3(.40,1.18,.66),vec3(.12,.74,.50),s) : oro < 8.5 ? rampa(vec3(.98,1.02,1.08),vec3(.46,.76,1.30),vec3(.20,.36,1.22),s) : rampa(vec3(1.06,1.03,.94),vec3(1.16,.97,.62),vec3(.88,.64,.36),s));
          return mix(c,m*(oro > 1.5 ? mix(vec3(1.02,1.03,1.08),vec3(.50,.60,.92),s) : mix(vec3(1.05,1.,.86),vec3(1.25,.78,.24),s)),min(oro,1.)); }
        `;
const VOLUMENES = 16;
class Energia {
  readonly malla: THREE.Mesh<THREE.InstancedBufferGeometry, THREE.ShaderMaterial>; private a: THREE.InstancedBufferAttribute[]; private i = 1; private ultimo = -99; private tiempo: Reloj; private cambia = false;
  /** `detras`: solo la mitad del aura que queda a la espalda del guerrero */
  constructor(tiempo: Reloj, ruido: THREE.Data3DTexture, detras = false) {
    this.tiempo = tiempo; const caja = new THREE.BoxGeometry(2, 2, 2), g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', caja.attributes.position); g.setIndex(caja.index); g.instanceCount = VOLUMENES;
    this.a = ['sitio', 'eje', 'medida', 'forma'].map(n => dinamico(g, n, VOLUMENES)); for (let i = 0; i < VOLUMENES; i++) this.a[0].setW(i, -99);
    this.malla = new THREE.Mesh(g, new THREE.ShaderMaterial({
      transparent: true, premultipliedAlpha: true, depthTest: false, depthWrite: false, defines: detras ? { DETRAS: 1 } : {}, toneMapped: false, uniforms: { t: tiempo, ruido: { value: ruido }, oro: ORO },
      // sitio.w: cuándo nace; eje.w: media longitud; medida: radio, vida, clase, semilla; forma: fuerza, altura del suelo
      vertexShader: /* glsl */`attribute vec4 sitio,eje,medida,forma; uniform float t; varying vec3 q; flat varying vec3 ojo,arriba,talla; flat varying vec4 dato; flat varying float x,sobre;
        void main(){ x = (t-sitio.w)/medida.y; q = ojo = arriba = talla = vec3(0.); dato = vec4(0.); sobre = 0.; gl_Position = vec4(2.,2.,2.,1.); if(x < 0. || x > 1. || forma.x < .01) return;
          vec3 A = eje.xyz, B = normalize(cross(A,abs(A.y) > .9 ? vec3(1.,0.,0.) : vec3(0.,1.,0.))), C = cross(A,B); if(forma.w != 0.){ vec3 D = C; C = D*cos(forma.w)+B*sin(forma.w); B = B*cos(forma.w)-D*sin(forma.w); } mat3 m = mat3(A,B,C);
          talla = vec3(eje.w,medida.x*(forma.z > 0. ? forma.z : 1.),medida.x); q = position*talla; dato = vec4(medida.z,medida.w,forma.x,t); arriba = vec3(A.y,B.y,C.y); sobre = sitio.y-forma.y;
          ojo = (cameraPosition-sitio.xyz)*m; gl_Position = projectionMatrix*viewMatrix*vec4(sitio.xyz+m*q,1.); }`,
      fragmentShader: /* glsl */`${TINTE}uniform sampler3D ruido; varying vec3 q; flat varying vec3 ojo,arriba,talla; flat varying vec4 dato; flat varying float x,sobre;
        float N(vec3 p){ return texture(ruido,p).r; }
        // x: cuánta materia hay; y: lo caliente que está
        vec2 llama(vec3 p){
          float T = dato.w, s = dato.y*7.;
          #ifdef ESTILO
          if(dato.x > 6.5){      // una bola de fuego que hierve
            vec3 e = p/talla; float r = length(e), n = N(e*.34+vec3(T*.5,-T*.9,0.)+s)*.6+N(e*.85+vec3(0.,-T*1.7,T*.4)+s)*.4, d = 1.05-r*1.25+(n-.5)*1.5; return vec2(smoothstep(0.,.2,d)*9.,.55+(1.-r)*1.9+(n-.5)*.9);
          }
          if(dato.x > 5.5){      // una tromba: embudo que se cimbrea, con la pared rasgada en brazos que giran y el ojo vacío
            float h = (p.x+talla.x)/(2.*talla.x); vec2 q = p.yz-vec2(sin(h*3.6-T*3.1),cos(h*3.1-T*2.6))*talla.y*.13*h; float r = length(q), R = talla.y*(.26+.10*sin(h*7.-T*4.)*h+.60*pow(h,1.35)), an = T*8.5-h*5.2+r/talla.y*2.6;
            vec2 g = mat2(cos(an),-sin(an),sin(an),cos(an))*q; float n = N(vec3(g*.62,h*.55-T*.35)+s)*.55+N(vec3(g*1.45,h*1.25-T*.8)+s)*.45, pared = abs(r-R)/(talla.y*(.16+.14*h));
            float d = n*2.7-1.22-pared*.85-smoothstep(.80,1.,h)*.9-smoothstep(.05,0.,h)*.2; return vec2(smoothstep(0.,.26,d)*3.0,.12+d*1.15+(n-.5)*.9);
          }
          #endif
          if(dato.x > 4.5){      // una luna en llamas: gruesa por delante, deshecha en fuego por detrás. Semilla 2 o 3: la mitad de arriba o la de abajo
            vec2 e = vec2(p.x/talla.x,p.z/talla.z); float n = N(vec3(p.x*.45+T*1.1,p.y*1.2,p.z*.55)+s)*.6+N(vec3(p.x*1.2+T*2.1,p.y*2.2,p.z*1.5)+s)*.4;
            if(dato.y > 1.5 && e.y*(dato.y > 2.5 ? -1. : 1.) < (n-.5)*.7) return vec2(0.);
            float fuera = .80-length(e-vec2(.12,0.)), dentro = length(e-vec2(-.20,0.))-.70, y = abs(p.y)/talla.y, m = smoothstep(0.,.05,fuera)*smoothstep(-.62*n+.06,.10,dentro);
            float d = m*1.35-y*(.75+.5*y)-(1.-n)*.90; return vec2(smoothstep(0.,.2,d)*6.,.16+d*1.0+(n-.5)*1.5+smoothstep(.15,.02,fuera)*.55-smoothstep(.10,-.22,dentro)*.45);
          }
          if(dato.x > 3.5){      // un ala: brazo curvo y plumas de fuego que cuelgan, más largas hacia la punta
            float u = (p.x+talla.x)/(2.*talla.x), c = p.z/talla.z, arco = -.62+.95*(u-.42)*(u-.42)*(u > .42 ? 1.9 : 1.1), largo = mix(.62,1.42,smoothstep(.05,.62,u))*(1.-.62*smoothstep(.72,1.,u));
            float v = (c-arco)/largo, f = u*8.5-v*u*2.6, pluma = abs(fract(f)-.5)*2., corta = 1.-.34*smoothstep(.25,1.,pluma); if(v < -.10 || v > 1.1) return vec2(0.);
            float n = N(vec3(p.x*.5,p.y*1.1,p.z*.55-T*.75)+s)*.6+N(vec3(p.x*1.5,p.y*2.,p.z*1.2-T*1.5)+s)*.4, ancho = abs(p.y)/talla.y, dentro = smoothstep(-.08,.03,v)*(1.-smoothstep(corta-.26,corta,v+(n-.5)*.30))*smoothstep(0.,.07,u);
            float d = dentro*(1.05-ancho*1.15)-(1.-n)*(.28+.75*smoothstep(.25,1.,v))-smoothstep(.45,1.,pluma)*smoothstep(.22,.55,v)*.55; // dos filas de plumas cortas montadas sobre las largas: el canto de cada una brilla y lo que queda debajo se apaga
            float onda = abs(fract(u*13.+v*1.5)-.5)*2., onda2 = abs(fract(u*17.+.5+v*1.5)-.5)*2., b1 = v-(.45-.15*onda*onda)+(n-.5)*.05, b2 = v-(.23-.10*onda2*onda2)+(n-.5)*.04;
            float canto = smoothstep(-.16,0.,b1)*(1.-smoothstep(0.,.015,b1))*.17+smoothstep(-.12,0.,b2)*(1.-smoothstep(0.,.015,b2))*.17, sombra = smoothstep(0.,.02,b1)*(1.-smoothstep(.02,.18,b1))*.30+smoothstep(0.,.02,b2)*(1.-smoothstep(.02,.12,b2))*.26;
            return vec2(smoothstep(0.,.22,d)*7.,.30+d*1.0+(1.-smoothstep(0.,.10,v))*.34-v*.12+canto-sombra-.30*smoothstep(.55,1.,pluma)*smoothstep(.36,.60,v));
          }
          if(dato.x < .5){      // aura: una llama hueca que sube en espiral alrededor del cuerpo
            float h = (p.x+talla.x)/(2.*talla.x), an = h*2.4-T*2.2, r = length(p.yz); vec2 g = mat2(cos(an),-sin(an),sin(an),cos(an))*p.yz;
            float n = N(vec3(g*.50,h*.42-T*.85)+s)*.60+N(vec3(g*1.25,h*.95-T*1.7)+s)*.40, pared = abs(r-talla.y*(.58-.30*h+.10*sin(h*5.+T*3.)*h))/talla.y;
            float d = n*2.5-1.02-pared*1.9-h*h*.85-smoothstep(.08,0.,h)*.30; return vec2(smoothstep(0.,.30,d)*2.8,d*2.1+.08);
          }
          if(dato.x < 1.5){      // la estela de un cruce: una lengua de fuego plana que se deshace en humo
            float u = p.x/talla.x, cabeza = min(1.,x*9.)*2.-1.; if(u > cabeza) return vec2(0.);
            float punta = pow(max(0.,1.-u*u),.55), r = length(p.yz*vec2(1.,2.3))/(talla.y*(.30+.70*punta)), n = N(vec3(p.x*.16-T*.25,p.yz*vec2(.62,.95)-vec2(T*.22,0.))+s)*.6+N(vec3(p.x*.42-T*.6,p.yz*1.7)+s)*.4;
            float vetas = N(vec3(p.x*.10-T*.3,p.yz*vec2(1.9,2.6))+s+.3), d = (n*1.5+vetas*1.5)*(.60+.40*punta)-.98-r*.60-x*.85; return vec2(smoothstep(0.,.22,d)*5.5*punta,d*2.0+.34+(vetas-.5)*1.3-x*.9);
          }
          if(dato.x < 2.5){      // el estallido: lóbulos que revientan hacia fuera y se vacían por dentro
            vec3 e = p/talla; float r = length(e); vec3 d = e/max(r,.001); float sale = 1.-exp(-6.*x);
            float bulto = N(d*.34+s)*.66+N(d*.95+s)*.34, n = N(p*.13-d*sale*.26+s)*.45+N(p*.33-d*sale*.45+s+.4)*.33+N(p*.80-d*T*.5+s+.7)*.22;
            float frente = sale*(.22+1.12*smoothstep(.25,.75,bulto)), m = smoothstep(0.,.16,frente-r+(n-.5)*.62), hueco = .16+x*.92+.22*(1.-r/max(.05,frente))*x;      // se consume antes de ennegrecer: queda en jirones, no en una nube cerrada
            float masa = m*smoothstep(hueco,hueco+.13,n+.10); return vec2(masa*mix(4.2,.9,smoothstep(.15,.75,x)),1.10-x*1.95-r*.52+(n-.5)*5.2);
          }
          float u = (p.x+talla.x)/(2.*talla.x), r = length(p.yz)/talla.y, n = N(vec3(p.x*.7-T*1.7,p.yz*1.5)+s)*.6+N(vec3(p.x*1.6-T*3.,p.yz*3.2)+s)*.4;      // la hoja, encendida
          float d = n*1.6-.40-r*(.9+u*.5)-smoothstep(.12,0.,u)*.5; return vec2(d*11.,d*2.+.45);
        }
        void main(){
          vec3 d = q-ojo; float a = length(d); d /= a; vec3 s = 1./d, b0 = (-talla-ojo)*s, b1 = (talla-ojo)*s, lejos = max(b0,b1); float fin = min(lejos.x,min(lejos.y,lejos.z)), baja = dot(d,arriba), alto = sobre+dot(ojo,arriba);
          if(baja < 0.) fin = min(fin,-alto/baja); if(fin <= a) discard;
          #ifdef DETRAS
            if(dato.x < .5) a = max(a,-dot(ojo,d)); if(fin <= a) discard;
          #endif
          #ifdef ESTILO
            if(dato.x > 5.5 && dato.x < 6.5 && dato.y < .65){ float medio = -dot(ojo,d);      // la mitad de atrás en su capa y la de delante en la suya, más clara
            #ifdef DETRAS
              a = max(a,medio);
            #else
              fin = min(fin,medio);
            #endif
            if(fin <= a) discard; }
          #endif
          int pasos = dato.x > .5 && dato.x < 2.5 ? 34 : 24; float h = (fin-a)/float(pasos), l = a+h*(.15+.7*fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))))); vec3 c = vec3(0.); float queda = 1.;
          for(int i = 0; i < pasos; i++, l += h){
            vec2 k = llama(ojo+d*l); if(k.x <= .01) continue;
            #if defined(ESTILO) && !defined(DETRAS)
              if(dato.x > 5.5 && dato.x < 6.5) k.x *= .34;
            #endif
            float o = 1.-exp(-k.x*h*3.2*dato.z), v = clamp(k.y,0.,1.3);
            vec3 color = mix(vec3(.025,.075,.105),vec3(.01,.27,.33),smoothstep(.02,.34,v)); color = mix(color,vec3(.05,.74,.71),smoothstep(.30,.72,v)); color = mix(color,vec3(.93,1.,.97),smoothstep(.72,1.12,v));
            o *= mix(.42,1.,smoothstep(.04,.40,v)); c += queda*o*tinte(color); queda *= 1.-o; if(queda < .03) break;      // el humo frío deja ver lo que hay detrás
          }
          float f = 1.-queda; if(f < .004) discard; float apaga = 1.-smoothstep(.80,1.,x); gl_FragColor = vec4(c,f*.96)*apaga; }`
    })); this.malla.frustumCulled = false; this.malla.visible = false;
  }
  private escribe(i: number, clase: Forma, p: THREE.Vector3, eje: THREE.Vector3, largo: number, radio: number, vida: number, fuerza: number, cota: number, nace: number, semilla: number, plano = 0, vuelco = 0) {
    const [a, b, c, d] = this.a; a.setXYZW(i, p.x, p.y, p.z, nace); b.setXYZW(i, eje.x, eje.y, eje.z, largo); c.setXYZW(i, radio, vida, clase, semilla); d.setXYZW(i, fuerza, cota, plano, vuelco); this.cambia = true; this.ultimo = Math.max(this.ultimo, nace + vida);
  }
  pon(clase: Forma, p: THREE.Vector3, eje: THREE.Vector3, largo: number, radio: number, vida: number, cota: number, tarde = 0) { this.i = this.i + 1 < VOLUMENES ? this.i + 1 : 2; this.escribe(this.i, clase, p, eje, largo, radio, vida, 1, cota, this.tiempo.value + tarde, Math.random()); }
  /** El aura y la hoja acompañan al guerrero: ocupan siempre los dos primeros sitios. */
  viva(clase: Forma.Aura | Forma.Hoja, p: THREE.Vector3, eje: THREE.Vector3, largo: number, radio: number, fuerza: number, cota: number) { this.escribe(clase === Forma.Aura ? 0 : 1, clase, p, eje, largo, radio, .2, fuerza, cota, this.tiempo.value - .02, .37); }
  /** Las alas de Rai: sitios 1 y 2 de la capa de atrás. `plano`, lo delgada que es respecto a lo ancho; `vuelco`, radianes que se tumban las plumas hacia la espalda. */
  ala(k: 0 | 1, p: THREE.Vector3, eje: THREE.Vector3, largo: number, radio: number, fuerza: number, cota: number, vuelco: number) { this.escribe(1 + k, Forma.Ala, p, eje, largo, radio, .2, fuerza, cota, this.tiempo.value - .02, .37 + k * .21, .20, k ? vuelco : -vuelco); }
  /** Uno que alguien mueve en cada fotograma, en el sitio que diga (desde el 1; en la capa de delante los reparte `pon`). */
  fija(i: number, clase: Forma, p: THREE.Vector3, eje: THREE.Vector3, largo: number, radio: number, fuerza: number, cota: number, semilla = .37, plano = 0, vuelco = 0) { this.escribe(i, clase, p, eje, largo, radio, .2, fuerza, cota, this.tiempo.value - .02, semilla, plano, vuelco); }
  limpia() { for (let i = 0; i < VOLUMENES; i++) this.a[0].setW(i, -99); this.ultimo = -99; this.cambia = true; this.malla.visible = false; }
  actualiza() { if (this.cambia) { for (const a of this.a) actualizaInstancias(a, VOLUMENES); this.cambia = false; } this.malla.visible = this.tiempo.value <= this.ultimo; }
}

/** Un lienzo aparte a un tercio de resolución para los volúmenes: son difusos y a tamaño completo costaban decenas de milisegundos.
    Después se pone sobre la escena a una hondura fija, sin hundirse en el suelo, para que los cuerpos que están delante lo tapen. */
class Capa {
  readonly energia: Energia; readonly malla: THREE.Mesh<THREE.BufferGeometry, THREE.ShaderMaterial>; readonly lienzo: THREE.WebGLRenderTarget; readonly centro = new V(); /** metros que se adelanta hacia la cámara */ acerca = 0; cota = 0; private escena = new THREE.Scene(); private mide = new THREE.Vector2(); private v = new V(); private color = new THREE.Color();
  constructor(tiempo: Reloj, ruido: THREE.Data3DTexture, detras: boolean) {
    this.energia = new Energia(tiempo, ruido, detras); this.escena.add(this.energia.malla); this.escena.matrixWorldAutoUpdate = false; this.lienzo = new THREE.WebGLRenderTarget(1, 1, { depthBuffer: false, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter });
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 3, -1, 0, -1, 3, 0], 3));
    this.malla = new THREE.Mesh(g, new THREE.ShaderMaterial({
      transparent: true, premultipliedAlpha: true, depthWrite: false, toneMapped: false, uniforms: { mapa: { value: this.lienzo.texture }, grano: { value: new THREE.Vector2() }, plano: { value: 1 }, cota: { value: 0 } },
      vertexShader: 'varying vec3 rayo; varying vec2 uv0; void main(){ uv0 = position.xy*.5+.5; rayo = vec3(position.x/projectionMatrix[0][0],position.y/projectionMatrix[1][1],-1.)*mat3(viewMatrix); gl_Position = vec4(position.xy,0.,1.); }',
      fragmentShader: /* glsl */`uniform sampler2D mapa; uniform vec2 grano; uniform float plano,cota; uniform mat4 projectionMatrix; varying vec3 rayo; varying vec2 uv0;
        void main(){ vec4 c = textureLod(mapa,uv0,0.)*.2; c += (textureLod(mapa,uv0+grano*vec2(.9,.4),0.)+textureLod(mapa,uv0+grano*vec2(-.4,.9),0.)+textureLod(mapa,uv0+grano*vec2(-.9,-.4),0.)+textureLod(mapa,uv0+grano*vec2(.4,-.9),0.))*.2; if(c.a < .004) discard;
          float z = plano; if(rayo.y < -.0001) z = min(z,(cota-cameraPosition.y)/rayo.y*.985); z = -max(z,.2); gl_FragColor = c; gl_FragDepth = clamp(.5+.5*(projectionMatrix[2][2]*z+projectionMatrix[3][2])/-z,0.,1.); }`
    })); this.malla.frustumCulled = false; this.malla.layers.set(CAPA_AIRE); this.malla.renderOrder = detras ? 0 : 1; this.malla.visible = false;
  }
  /** Antes de dibujar la escena, con la cámara ya en su sitio. */
  prepara(r: THREE.WebGLRenderer, cam: THREE.PerspectiveCamera) {
    this.malla.visible = this.energia.malla.visible; if (!this.malla.visible) return; r.getDrawingBufferSize(this.mide); const x = Math.ceil(this.mide.x / 3), y = Math.ceil(this.mide.y / 3); if (this.lienzo.width !== x || this.lienzo.height !== y) this.lienzo.setSize(x, y);
    const u = this.malla.material.uniforms; u.grano.value.set(1 / x, 1 / y); u.plano.value = -this.v.copy(this.centro).applyMatrix4(cam.matrixWorldInverse).z - this.acerca; u.cota.value = this.cota;
    const antes = r.getRenderTarget(), alfa = r.getClearAlpha(); r.getClearColor(this.color); r.setClearColor(0, 0); r.setRenderTarget(this.lienzo); r.render(this.escena, cam); r.setRenderTarget(antes); r.setClearColor(this.color, alfa);
  }
}

const BRASAS = 420;
class Brasas {
  readonly malla: THREE.Mesh<THREE.InstancedBufferGeometry, THREE.ShaderMaterial>; private a: THREE.InstancedBufferAttribute[]; private i = 0; private nuevas = 0; private ultimo = -99; private tiempo: Reloj;
  constructor(tiempo: Reloj) {
    this.tiempo = tiempo; const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]); g.instanceCount = BRASAS;
    this.a = ['sitio', 'vel', 'forma'].map(n => dinamico(g, n, BRASAS)); for (let i = 0; i < BRASAS; i++) this.a[0].setW(i, -99);
    this.malla = new THREE.Mesh(g, new THREE.ShaderMaterial({
      transparent: true, premultipliedAlpha: true, depthWrite: false, toneMapped: false, uniforms: { t: tiempo, oro: ORO },
      // forma: vida, acude (1) o vuela (0), semilla, altura del suelo
      vertexShader: /* glsl */`attribute vec4 sitio,vel,forma; uniform float t; varying vec2 p; varying float x,semilla;
        void main(){ float e = t-sitio.w; x = e/forma.x; p = position.xy; semilla = forma.z; gl_Position = vec4(2.,2.,2.,1.); if(x < 0. || x > 1.) return; vec3 q;
          if(forma.y > .5){ float k = 1.-x*x, a = x*x*3.4; q = sitio.xyz+vec3(vel.x*cos(a)-vel.z*sin(a),vel.y,vel.x*sin(a)+vel.z*cos(a))*k; }
          else { float r = (1.-exp(-3.*e))/3.; q = sitio.xyz+vel.xyz*r+vec3(sin(e*2.1+semilla*40.),.0,cos(e*1.7+semilla*70.))*.10*e; q.y += .16*e-.55*e*e*step(1.5,length(vel.xyz)); }
          q.y = max(q.y,forma.w+.03); vec4 v = viewMatrix*vec4(q,1.); float g = vel.w*(1.-.55*x)*(.8+.35*sin(e*19.+semilla*50.)); v.xy += position.xy*g*3.2; gl_Position = projectionMatrix*v; }`,
      fragmentShader: /* glsl */`${TINTE}varying vec2 p; varying float x,semilla;
        void main(){ float r = length(p); if(r > 1.) discard; float nucleo = smoothstep(.34,.16,r), halo = pow(1.-r,2.6)*.55, a = smoothstep(0.,.08,x)*(1.-smoothstep(.62,1.,x));
          vec3 c = mix(vec3(.05,.72,.68),vec3(.35,1.,.92),semilla)*halo+vec3(.90,1.,.97)*nucleo; gl_FragColor = vec4(tinte(c),nucleo*.8)*a; }`
    })); this.malla.frustumCulled = false; this.malla.renderOrder = 2; this.malla.layers.set(CAPA_AIRE); this.malla.visible = false;
  }
  pon(p: THREE.Vector3, v: THREE.Vector3, talla: number, vida: number, acude: boolean, cota: number) {
    const i = this.i = (this.i + 1) % BRASAS, [a, b, c] = this.a; a.setXYZW(i, p.x, p.y, p.z, this.tiempo.value); b.setXYZW(i, v.x, v.y, v.z, talla); c.setXYZW(i, vida, acude ? 1 : 0, Math.random(), cota); this.nuevas = Math.min(BRASAS, this.nuevas + 1); this.ultimo = Math.max(this.ultimo, this.tiempo.value + vida);
  }
  limpia() { for (let i = 0; i < BRASAS; i++) this.a[0].setW(i, -99); this.nuevas = BRASAS; this.ultimo = -99; this.malla.visible = false; }
  actualiza() { if (this.nuevas) { for (const a of this.a) actualizaInstancias(a, this.nuevas, (this.i + 1 - this.nuevas + BRASAS) % BRASAS); this.nuevas = 0; } this.malla.visible = this.tiempo.value <= this.ultimo; }
}

/** El espacio alrededor de los rivales se rompe como un espejo. Cada cruce alcanza más lejos; al estallar, los trozos se separan y se consumen.
    No lleva grietas dibujadas: los trozos se distinguen porque cada uno enseña la escena desplazada y con otra luz. */
class Fractura {
  readonly malla: THREE.Mesh<THREE.BufferGeometry, THREE.ShaderMaterial>; private centro = new V(); private yo = new V(); private fin = 1e6; private alcanza = 0; private quiere = 0; private antes = 0; private tiempo: Reloj; /** desde la cámara alta el suelo queda delante del plano */ alta = false;
  constructor(tiempo: Reloj, copia: Copia) {
    this.tiempo = tiempo; const u = { fondo: copia.fondo, pantalla: copia.pantalla, centro: { value: this.centro }, yo: { value: new THREE.Vector2() }, medida: { value: new THREE.Vector2(4.6, 3.6) }, acerca: { value: 1.6 }, alcance: { value: 0 }, rompe: { value: 0 }, late: { value: 0 }, tam: { value: .1 }, piso: { value: -1 }, semilla: { value: 0 } };
    this.malla = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({
      transparent: true, depthWrite: false, toneMapped: false, uniforms: u,
      vertexShader: /* glsl */`uniform vec3 centro; uniform vec2 medida; uniform float acerca; varying vec2 s; void main(){ s = position.xy*medida; vec4 v = viewMatrix*vec4(centro,1.); v.xy += s; vec4 c = projectionMatrix*v; float z = min(v.z+acerca,-.3); gl_Position = vec4(c.xy,(projectionMatrix[2][2]*z+projectionMatrix[3][2])/-z*c.w,c.w); }`,
      fragmentShader: /* glsl */`uniform sampler2D fondo; uniform vec2 pantalla,yo; uniform float alcance,rompe,late,tam,piso,semilla; varying vec2 s;
        vec2 azar(vec2 p){ p += semilla; return fract(sin(vec2(dot(p,vec2(127.1,311.7)),dot(p,vec2(269.5,183.3))))*43758.5453); }
        void main(){
          float lejos = length(s*vec2(.80,1.)); if(lejos > alcance+.7) discard;
          mat2 gira = mat2(.86,.51,-.51,.86); vec2 S = s*pow(max(lejos,.12),-.38), q = gira*S*vec2(1.75,3.1), base = floor(q), f = q-base, aqui = vec2(0.), cerca = vec2(0.); float menor = 9.;      // trozos alargados, como los de un cristal
          for(int j = -1; j <= 1; j++) for(int i = -1; i <= 1; i++){ vec2 g = vec2(float(i),float(j)), r = g+azar(base+g)-f; float d = dot(r,r); if(d < menor){ menor = d; cerca = r; aqui = g; } }
          float canto = 9.; vec2 borde = vec2(0.); for(int j = -1; j <= 1; j++) for(int i = -1; i <= 1; i++){ vec2 g = aqui+vec2(float(i),float(j)), r = g+azar(base+g)-f, e = r-cerca; if(dot(e,e) > .0001){ float d = dot(.5*(cerca+r),normalize(e)); if(d < canto){ canto = d; borde = normalize(e); } } }
          vec2 id = base+aqui, h = azar(id+17.), g = azar(id+53.), medio = (transpose(gira)*(q+cerca))/vec2(1.75,3.1); medio *= pow(max(length(medio*vec2(.80,1.)),.05),.613);
          float d0 = length(medio*vec2(.80,1.)), abre = smoothstep(0.,.35,alcance-d0-h.x*.55); if(abre <= 0. || medio.y < piso || length((medio-yo)*vec2(1.,.8)) < 1.25 || dot(medio,yo) > dot(yo,yo)*.72) discard;      // un trozo entra entero o no entra
          float se = max(0.,rompe*1.5-g.x*.5), queda = canto-se*.42; if(queda < 0.) discard;      // al romperse cada trozo encoge a su tiempo
          vec2 lado = transpose(gira)*borde, m = ((h-.5)*.42+lado*smoothstep(.10,0.,canto)*.10)*abre+normalize(medio+.001)*se*(.6+h.y); vec2 uv = gl_FragCoord.xy/pantalla, e = vec2(pantalla.y/pantalla.x,1.)*tam;
          vec3 c = vec3(texture2D(fondo,uv-m*e*1.05).r,texture2D(fondo,uv-m*e).g,texture2D(fondo,uv-m*e*.95).b); vec2 cara = normalize(g-.5+.001);
          float plano = .5+.5*dot(cara,normalize(vec2(.5,.85))), reflejo = pow(.5+.5*sin(dot(s,cara)*2.6+h.y*9.+late*2.),7.);      // cada uno mira hacia un sitio
          c *= mix(1.,.45+1.25*plano,abre); c += (vec3(.004,.045,.055)*plano+vec3(.10,.40,.40)*reflejo*(.22+late*.5)+vec3(.05,.42,.40)*late*late*g.y*g.y+vec3(.30,.85,.80)*se*.8)*abre;
          c += vec3(.30,.75,.72)*smoothstep(.07,0.,canto)*max(0.,dot(lado,vec2(.5,.85)))*(.26+.4*late)*abre;      // solo los cantos vueltos hacia la luz brillan
          gl_FragColor = vec4(c,1.-smoothstep(.55,1.,rompe)); }`
    })); this.malla.frustumCulled = false; this.malla.renderOrder = 3; this.malla.layers.set(CAPA_AIRE); this.malla.visible = false;
    const der = new V(), arr = new V(), v = new V();
    this.malla.onBeforeRender = (r, _, cam) => {
      copia.toma(r); const t = this.tiempo.value, m = cam.matrixWorld.elements; der.set(m[0], m[1], m[2]); arr.set(m[4], m[5], m[6]); this.alcanza += (this.quiere - this.alcanza) * (1 - Math.exp(-14 * Math.max(0, t - this.antes))); this.antes = t;
      v.subVectors(this.yo, this.centro); u.yo.value.set(v.dot(der), v.dot(arr)); u.alcance.value = this.alcanza; u.medida.value.set((this.alcanza + .7) / .8, this.alcanza + .7); u.acerca.value = this.alta ? 9 : 1.6; u.piso.value = this.alta ? -9 : -.92; u.rompe.value = Math.max(0, Math.min(1, (t - this.fin) / .42)); const p = cam as THREE.PerspectiveCamera; v.copy(this.centro).applyMatrix4(cam.matrixWorldInverse); u.tam.value = p.projectionMatrix.elements[5] * .5 / Math.max(1, -v.z); this.malla.material.uniformsNeedUpdate = true;
    };
  }
  /** hasta dónde llega la rotura, en metros */
  quiebra(alcance: number) { if (!this.quiere) { this.antes = this.tiempo.value; this.malla.material.uniforms.semilla.value = Math.floor(Math.random() * 90); } this.quiere = alcance; this.malla.visible = true; }
  sitio(centro: THREE.Vector3, yo: THREE.Vector3, late: number) { this.centro.copy(centro); this.yo.copy(yo); this.malla.material.uniforms.late.value = late; }
  rompe() { this.fin = this.tiempo.value; }
  limpia() { this.quiere = this.alcanza = 0; this.fin = 1e6; this.malla.visible = false; }
  actualiza() { if (this.tiempo.value > this.fin + .42) this.malla.visible = false; }
}

const ESQUIRLAS = 84;
class Esquirlas {
  readonly malla: THREE.Mesh<THREE.InstancedBufferGeometry, THREE.ShaderMaterial>; private a: THREE.InstancedBufferAttribute[]; private ultimo = -99; private tiempo: Reloj; private i = 0;
  constructor(tiempo: Reloj, copia: Copia) {
    this.tiempo = tiempo; const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([0, 0, 0, 1, 1, 0, 0, 2, 0], 3)); g.instanceCount = ESQUIRLAS;
    this.a = ['sitio', 'vel', 'forma'].map(n => dinamico(g, n, ESQUIRLAS)); for (let i = 0; i < ESQUIRLAS; i++) this.a[0].setW(i, -99);
    this.malla = new THREE.Mesh(g, new THREE.ShaderMaterial({
      transparent: true, depthWrite: false, toneMapped: false, side: THREE.DoubleSide, uniforms: { t: tiempo, fondo: copia.fondo, pantalla: copia.pantalla },
      vertexShader: /* glsl */`attribute vec4 sitio,vel,forma; uniform float t; varying vec3 canto,n; varying float x; flat varying float semilla;
        float azar(float k){ return fract(sin(k*78.233+forma.y*419.2)*43758.5453); }
        void main(){ float e = t-sitio.w; x = e/forma.x; semilla = forma.y; canto = n = vec3(0.); gl_Position = vec4(2.,2.,2.,1.); if(x < 0. || x > 1.) return;
          float k = position.x, an = k*2.094+azar(k+1.)*1.3; canto = vec3(k < .5 ? 1. : 0.,k > .5 && k < 1.5 ? 1. : 0.,k > 1.5 ? 1. : 0.); vec3 q = vec3(cos(an),sin(an)*(.35+.65*azar(9.)),0.)*vel.w*(.5+.8*azar(k+4.));
          vec3 eje = normalize(vec3(azar(5.),azar(6.),azar(7.))-.5); float g = azar(8.)*6.28+e*(3.+9.*azar(3.)), c = cos(g), s = sin(g); q = q*c+cross(eje,q)*s+eje*dot(eje,q)*(1.-c); vec3 z = vec3(0.,0.,1.); z = z*c+cross(eje,z)*s+eje*dot(eje,z)*(1.-c);
          float r = (1.-exp(-2.4*e))/2.4; vec3 w = sitio.xyz+vel.xyz*r; w.y -= 2.3*e*e; w.y = max(w.y,forma.z+.04); n = normalize(mat3(viewMatrix)*z); gl_Position = projectionMatrix*viewMatrix*vec4(w+q,1.); }`,
      fragmentShader: /* glsl */`uniform sampler2D fondo; uniform vec2 pantalla; varying vec3 canto,n; varying float x; flat varying float semilla;
        void main(){ vec3 N = normalize(n)*(gl_FrontFacing ? 1. : -1.); vec2 uv = gl_FragCoord.xy/pantalla, m = N.xy*.085; vec3 c = vec3(texture2D(fondo,uv+m*1.2).r,texture2D(fondo,uv+m).g,texture2D(fondo,uv+m*.8).b);
          float b = min(canto.x,min(canto.y,canto.z)), filo = smoothstep(.09,.01,b), f = pow(1.-abs(N.z),2.), luz = pow(max(0.,dot(N,normalize(vec3(.4,.8,.45)))),14.);
          c = c*1.25+vec3(.05,.42,.40)*(.20+f)+vec3(.55,1.,.94)*filo*.55+vec3(1.)*luz*1.3; gl_FragColor = vec4(c,(1.-smoothstep(.55,1.,x))*.94); }`
    })); this.malla.frustumCulled = false; this.malla.renderOrder = 4; this.malla.layers.set(CAPA_AIRE); this.malla.visible = false;
  }
  revienta(c: THREE.Vector3, dir: number, n: number, k: number, cota: number) {
    const [a, b, f] = this.a, t = this.tiempo.value; for (let j = 0; j < n; j++) {
      const i = this.i = (this.i + 1) % ESQUIRLAS, an = j * 2.4 + Math.random(), y = Math.random() * 1.5 - .35, v = (1.8 + Math.random() * 6.5) * k, r = .3 + Math.random() * 1.1, vida = .7 + Math.random() * .75;
      a.setXYZW(i, c.x + Math.sin(an) * r, c.y + y * .7, c.z + Math.cos(an) * r, t); b.setXYZW(i, Math.sin(an) * v + Math.sin(dir) * 1.6, y * v * .8 + 1.2, Math.cos(an) * v + Math.cos(dir) * 1.6, (.07 + .30 * Math.random() ** 2.2) * k); f.setXYZW(i, vida, Math.random(), cota, 0); this.ultimo = Math.max(this.ultimo, t + vida);
    }
    for (const x of this.a) actualizaInstancias(x, ESQUIRLAS);
  }
  limpia() { this.ultimo = -99; for (let i = 0; i < ESQUIRLAS; i++) this.a[0].setW(i, -99); actualizaInstancias(this.a[0], ESQUIRLAS); this.malla.visible = false; }
  actualiza() { this.malla.visible = this.tiempo.value <= this.ultimo; }
}

/** Lo último que se pinta: la luz que desborda del fuego, sacada de su propio lienzo. Solo mientras revienta copia además la pantalla, para arrastrarla desde el foco.
    Trabaja sobre los colores de salida, así que la interfaz queda aparte. */
class Resplandor {
  readonly malla: THREE.Mesh<THREE.BufferGeometry, THREE.ShaderMaterial>; readonly foco = new V(); brillo = 0; rayos = 0; /** fotograma de impacto: la imagen se queda un instante en dos tintas */ golpe = 0; private visto = new V();
  /** solo durante la carga hay fuego detrás */ carga = false;
  constructor(copia: Copia, detras: THREE.Texture, delante: THREE.Texture) {
    const u = { fondo: copia.fondo, detras: { value: detras }, delante: { value: delante }, pantalla: { value: new THREE.Vector2(1, 1) }, foco: { value: new THREE.Vector2(.5, .5) }, brillo: { value: 0 }, rayos: { value: 0 }, golpe: { value: 0 }, corre: { value: 0 }, carga: { value: 0 }, oro: ORO }, g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 3, -1, 0, -1, 3, 0], 3));
    this.malla = new THREE.Mesh(g, new THREE.ShaderMaterial({
      transparent: true, premultipliedAlpha: true, depthTest: false, depthWrite: false, toneMapped: false, uniforms: u, vertexShader: 'varying vec2 uv0; void main(){ uv0 = position.xy*.5+.5; gl_Position = vec4(position.xy,0.,1.); }',
      fragmentShader: /* glsl */`${TINTE}uniform sampler2D fondo,detras,delante; uniform vec2 pantalla,foco; uniform float brillo,rayos,golpe,corre,carga; varying vec2 uv0;
        vec3 luz(vec2 p, float n){ vec3 c = textureLod(delante,p,n).rgb; if(carga > .5) c += textureLod(detras,p,n).rgb; return c; }
        void main(){
          vec2 al = foco-uv0, f = vec2(pantalla.y/pantalla.x,1.); float azar = fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))));
          vec3 halo = (luz(uv0+f*vec2(.012,.006),2.6)+luz(uv0-f*vec2(.012,.006),2.6))*.24+(luz(uv0+f*vec2(-.016,.034),4.2)+luz(uv0+f*vec2(.016,-.034),4.2)+luz(uv0+f*vec2(.036,.014),4.2)+luz(uv0-f*vec2(.036,.014),4.2))*.13, rayo = vec3(0.);
          if(rayos > .02) for(int i = 0; i < 8; i++){ float k = (float(i)+azar)/8.; vec3 c = textureLod(delante,uv0+al*k*.62,1.5).rgb; rayo += c*c*(1.-k*.7); }
          float lleno = max(textureLod(detras,uv0,0.).a,textureLod(delante,uv0,0.).a); vec3 suma = (halo*brillo*tinte(vec3(.60,1.,.95))+rayo*.16*rayos*tinte(vec3(.55,1.,.95)))*(1.-.85*lleno);      // desborda hacia fuera: sobre el propio fuego lo aplanaría
          if(corre < .5){ gl_FragColor = vec4(suma,0.); return; }
          vec3 c = vec3(0.); for(int i = 0; i < 6; i++) c += texture2D(fondo,uv0+al*(float(i)+azar)/6.*.10*max(0.,rayos-.22)*1.28*smoothstep(.05,.45,length(al/f))).rgb; c = c/6.+suma;
          if(golpe > .01){ float l = dot(c,vec3(.3,.5,.2)), k = smoothstep(.16,.24,l); c = mix(c,mix(tinte(vec3(.80,1.,.97)),tinte(vec3(.004,.02,.035)),k),golpe); }
          gl_FragColor = vec4(c,1.); }`
    })); this.malla.frustumCulled = false; this.malla.renderOrder = 9; this.malla.layers.set(CAPA_AIRE); this.malla.visible = false;
    this.malla.onBeforeRender = (r, _, cam) => { const corre = this.rayos > .22 || this.golpe > .01; if (corre) copia.toma(r); r.getDrawingBufferSize(u.pantalla.value); this.visto.copy(this.foco).project(cam); u.foco.value.set(this.visto.x * .5 + .5, this.visto.y * .5 + .5); u.brillo.value = this.brillo; u.rayos.value = this.rayos; u.golpe.value = this.golpe; u.corre.value = corre ? 1 : 0; u.carga.value = this.carga ? 1 : 0; this.malla.material.uniformsNeedUpdate = true; };
  }
  limpia() { this.brillo = this.rayos = this.golpe = 0; this.malla.visible = false; }
  actualiza() { this.malla.visible = this.brillo > .01 || this.rayos > .01 || this.golpe > .01; }
}

export class Cataclismo {
  /** va en un grupo propio para pintarse detrás de los luchadores que el especial destaca */ readonly grupo = new THREE.Group(); /** la llama a la espalda del guerrero */ readonly detras: Capa; /** la hoja, las estelas y el estallido */ readonly delante: Capa; readonly brasas: Brasas; readonly fractura: Fractura; readonly esquirlas: Esquirlas; readonly resplandor: Resplandor;
  constructor(tiempo: Reloj) {
    const copia = new Copia(), ruido = ruido3(); this.detras = new Capa(tiempo, ruido, true); this.delante = new Capa(tiempo, ruido, false); this.brasas = new Brasas(tiempo); this.fractura = new Fractura(tiempo, copia); this.esquirlas = new Esquirlas(tiempo, copia); this.resplandor = new Resplandor(copia, this.detras.lienzo.texture, this.delante.lienzo.texture);
    this.grupo.renderOrder = 8; this.grupo.add(this.detras.malla, this.delante.malla, ...this.partes.slice(2).map(p => p.malla));
  }
  private get partes() { return [this.detras.energia, this.delante.energia, this.brasas, this.fractura, this.esquirlas, this.resplandor]; }
  /** Con las formas de los estilos. Antes de compilar. */
  conEstilo() { for (const c of [this.detras, this.delante]) { const m = c.energia.malla.material; m.defines.ESTILO = 1; m.needsUpdate = true; } }
  muestra(si: boolean) { for (const p of this.partes) p.malla.visible = si; this.detras.malla.visible = this.delante.malla.visible = si; }
  limpia() { for (const p of this.partes) p.limpia(); this.detras.malla.visible = this.delante.malla.visible = false; }
  actualiza() { for (const p of this.partes) p.actualiza(); }
  prepara(r: THREE.WebGLRenderer, cam: THREE.PerspectiveCamera) { this.detras.prepara(r, cam); this.delante.prepara(r, cam); }
}
