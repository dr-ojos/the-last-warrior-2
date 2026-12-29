// «La Gran Ola», el especial de la espada. Un solo tajo que cruza a todos; el espadachín se queda de espaldas, y por donde pasó la hoja se levanta
// una ola de tormenta que le sigue, se encrespa sobre los rivales y rompe hacia delante. La inspira la estampa japonesa de las olas con garras de espuma.
import * as THREE from 'three';
import { Forma } from '../cataclismo';
import type { Figura } from '../figura';
import type { Cruce, Especial, Partida } from '../reglas';
import { entre, materia, monta, suave, V, type Medio, type Paleta, type Tecnica, type Toma } from './materia';

const U = 168, W = 60;
// El perfil de la ola, de la espalda a la base de delante pasando por la cresta (el octavo punto es la punta). x, hacia delante; y, arriba: en alturas de ola.
const NACE = [[-1.30, 0], [-1.0, .05], [-.70, .13], [-.42, .22], [-.15, .27], [.08, .25], [.25, .18], [.33, .12], [.35, .09], [.37, .06], [.39, .04], [.41, .02], [.46, 0]];
const ALTA = [[-1.70, 0], [-1.12, .14], [-.64, .46], [-.28, .86], [.12, 1.08], [.54, 1.04], [.80, .82], [.80, .60], [.62, .72], [.36, .72], [.14, .48], [.05, .18], [.22, 0]];
const ROTA = [[-1.60, 0], [-1.05, .10], [-.58, .24], [-.15, .40], [.28, .50], [.68, .47], [.98, .30], [1.14, .08], [1.10, .05], [1.05, .03], [1.02, .02], [1.0, .01], [1.06, 0]];
const lista = (p: number[][]) => p.map(([x, y]) => `vec2(${x.toFixed(3)},${y.toFixed(3)})`).join(',');

export class Ola implements Tecnica {
  readonly grupo = new THREE.Group(); private malla: THREE.Mesh<THREE.BufferGeometry, THREE.ShaderMaterial>; private m: Medio; private tras = -1; private dir = 0; private x = 0; private z = 0; private cota = 0; private talla = 3.2; private viva = false; private va = 0; private p = new V(); private d = new V(); private moja = 0;
  constructor(m: Medio, color: Paleta) {
    this.m = m; const g = new THREE.BufferGeometry(), P: number[] = [], I: number[] = []; for (let j = 0; j <= W; j++) for (let i = 0; i <= U; i++) P.push(i / U * 2 - 1, j / W, 0); for (let j = 0; j < W; j++) for (let i = 0; i < U; i++) { const a = j * (U + 1) + i, b = a + 1, c = a + U + 1, d = c + 1; I.push(a, b, c, b, d, c); }
    g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setIndex(I);
    this.malla = monta(new THREE.Mesh(g, materia({
      color, tiempo: m.tiempo, lado: THREE.DoubleSide, uniforms: { sitio: { value: new V() }, rumbo: { value: new THREE.Vector2(0, 1) }, alza: { value: 0 }, rompe: { value: 0 }, x: { value: 0 }, talla: { value: 3 }, ancho: { value: 4 } },
      vertice: /* glsl */`uniform vec3 sitio; uniform vec2 rumbo; uniform float alza,rompe,talla,ancho; const vec2 A[13] = vec2[13](${lista(NACE)}); const vec2 B[13] = vec2[13](${lista(ALTA)}); const vec2 C[13] = vec2[13](${lista(ROTA)}); varying float cresta;
        float az(float k){ return fract(sin(k*127.1)*43758.5453); } float ru(float k){ float i = floor(k), f = fract(k); return mix(az(i),az(i+1.),f*f*(3.-2.*f)); }
        vec3 ola(float u, float v){
          float borde = pow(max(0.,1.-u*u*u*u),.8), suya = clamp(alza*1.35-.35*u*u-.22*ru(u*3.+7.),0.,1.), cae = clamp(rompe*1.5-.35*ru(u*4.+2.)-.15*abs(u),0.,1.);
          float q = clamp(v,0.,1.)*12., f = fract(q); int i = int(min(11.,floor(q))); if(q >= 12.) f = 1.; int a = max(0,i-1), d = min(12,i+2);
          #define PT(n) mix(mix(A[n],B[n],suya),C[n],cae)
          vec2 p0 = PT(a), p1 = PT(i), p2 = PT(i+1), p3 = PT(d), s = .5*(2.*p1+(p2-p0)*f+(2.*p0-5.*p1+4.*p2-p3)*f*f+(3.*p1-p0-3.*p2+p3)*f*f*f);
          float garra = ru(u*17.+t*.5)*.6+ru(u*41.+5.)*.4, punta = exp(-pow((v-.583)/.045,2.))*suya*(1.-.6*cae); s += vec2(.34,-.16)*punta*(smoothstep(.30,.85,garra)-.25);      // dedos de espuma que se doblan hacia abajo
          float alto = talla*borde*(.88+.24*ru(u*2.6+1.3)), onda = (ru(u*7.+t*.8)-.5)*.10*s.y; return vec3(u*ancho*(1.-.10*s.y),max(0.,s.y+onda)*alto,(s.x+onda)*alto*.92-u*u*1.15); }`,
      coloca: /* glsl */`float u = position.x, v = position.y; vec3 q = ola(u,v), a = ola(u+.008,v)-ola(u-.008,v), b = ola(u,v+.012)-ola(u,v-.012), nn = cross(a,b); nn = length(nn) > 1e-9 ? normalize(nn) : vec3(0.,1.,0.);
        mat3 m = mat3(vec3(rumbo.y,0.,-rumbo.x),vec3(0.,1.,0.),vec3(rumbo.x,0.,rumbo.y)); P = sitio+m*q; N = m*nn; L = vec3(u*ancho,v,q.y/talla); cresta = q.y;`,
      fragmento: 'uniform float alza,rompe,x; varying float cresta;',
      pinta: /* glsl */`float punta = abs(L.y-.583), dentro = smoothstep(.575,.60,L.y), alza1 = smoothstep(.35,.8,alza);
        // el agua sube en franjas que se curvan con la ola: azul hondo, azul y, donde es fina, casi luz
        float serpea = ruido(vec3(L.x*.55,L.y*2.2-t*.5,1.))*1.5, veta = ruido(vec3(L.x*2.3+serpea,L.y*1.5-t*.55,2.)), hilo = ruido(vec3(L.x*6.2+serpea*2.2,L.y*2.6-t*1.1,5.)), fina = smoothstep(.45,1.05,L.z);
        float tono = (luz-.5)*.75+.30+fina*.26+(veta-.5)*.95; c = mix(tinta*1.9,cuerpo*.30,smoothstep(.10,.15,tono)); c = mix(c,cuerpo*.58,smoothstep(.36,.41,tono)); c = mix(c,cuerpo*.92,smoothstep(.62,.67,tono));
        c = mix(c,mix(cuerpo,brillo,.55),smoothstep(.70,.74,hilo)*(.45+.55*fina)); c = mix(c,mix(cuerpo*.7,brillo,.30),dentro*fina*.45);
        // la espuma: en la cresta, a jirones por la espalda, al pie, y por todas partes cuando rompe
        float grumo = ruido(vec3(L.x*4.6,L.y*15.-t*.7,7.))*.55+ruido(vec3(L.x*11.,L.y*34.-t*1.2,3.))*.45, blanca = smoothstep(.075-.045*rompe,.0,punta-.03*(1.-rompe)-.05*grumo*(1.-.75*rompe))*1.15*alza1+smoothstep(.16,.0,punta)*(.42-.24*rompe)*(1.-dentro)*alza1+smoothstep(.20,.0,L.z)*.75*(1.-.55*rompe)+rompe*.42*smoothstep(.42,.72,veta), e = smoothstep(.62,.68,blanca*.72+grumo*.52);
        c = mix(c,mix(mix(cuerpo*.72,brillo,.45),brillo*1.02,smoothstep(.40,.46,luz*.55+grumo*.45)),e); c += brillo*canto*.10;
        float r = x > 0. ? ruido(vec3(L.x*2.1,L.y*13.,7.))*.6+ruido(vec3(L.x*6.,L.y*33.,1.))*.4 : 1.; if(r < x*1.1-.06) discard; c = mix(brillo,c,smoothstep(0.,.10,r-x*1.1+.06+step(x,.001))); a = .97;`
    })), 5); this.grupo.add(this.malla);
  }
  empieza() { this.limpia(); }
  cruce(_p: Partida, _e: Especial, c: Cruce, _n: number, x: number, z: number, cota: number, k: number, ultimo: boolean) {
    const { furia, efectos } = this.m, s = Math.sin(c.dir), h = Math.cos(c.dir); this.cota = cota; this.dir = c.dir;
    if (!ultimo) {      // el tajo: el agua revienta a lo largo de todo el paso
      this.d.set(s, .05, h).normalize(); for (let i = 0; i < 6; i++) { const u = (i + .6) / 6; this.p.set(entre(c.x0, c.x1, u), cota + 1.05, entre(c.z0, c.z1, u)); furia.delante.energia.pon(Forma.Estallido, this.p, this.d, 1.15 * k, .62 * k, .42 + .03 * i, cota, i * .022); }
      this.m.alumbra(x, cota + 1.1, z, .9); for (let i = 0; i < 4; i++) efectos.polvo(c.x0, c.z0, 4, cota); return;
    }
    this.viva = true; this.tras = -1; this.talla = 3.35 * Math.sqrt(k); this.m.alumbra(x, cota + 1.1, z, .5);
  }
  estalla(n: number, x: number, y: number, z: number, dir: number, k: number) {
    const { furia, efectos } = this.m, s = Math.sin(dir), h = Math.cos(dir); if (!n) this.tras = 0; this.m.alumbra(x, y + 1, z, n === 2 ? 1.5 : 1.1); this.m.destella(n === 2 ? .8 : .5);
    // la espuma salta hacia delante, a todo lo ancho
    for (let i = 0; i < 26 + n * 14; i++) { const l = (Math.random() - .5) * 6.4 * k, v = 2 + Math.random() * 6; this.p.set(x + h * l + s * Math.random(), y + .5 + Math.random() * 1.9, z - s * l + h * Math.random()); this.d.set(s * v + (Math.random() - .5) * 2.4, .8 + Math.random() * 4.2, h * v + (Math.random() - .5) * 2.4); furia.brasas.pon(this.p, this.d, (.012 + .03 * Math.random() ** 2) * k, .7 + Math.random() * .9, false, y); }
    const l = [-1.7, 1.7, 0][n] * k; this.p.set(x + h * l + s * .5, y + .9, z - s * l + h * .5); this.d.set(s, .22, h).normalize(); furia.delante.energia.pon(Forma.Estallido, this.p, this.d, (n === 2 ? 2.7 : 1.9) * k, (n === 2 ? 1.7 : 1.3) * k, n === 2 ? 1.0 : .75, y);
    for (let i = 0; i < 5; i++) efectos.polvo(x + h * (i - 2) * 1.2, z - s * (i - 2) * 1.2, 3, y);
  }
  paso(p: Partida, _yo: Figura, dt: number, dtJuego: number, k: number, cota: number) {
    if (!this.viva) return false; const e = p.especial, u = this.malla.material.uniforms, s = Math.sin(this.dir), h = Math.cos(this.dir); let deshace = 0;
    if (this.tras < 0 && e) { const c = e.cruces[p.tecnica.cruces], w = Math.min(1, Math.max(0, (e.t - c.t0) / (e.estalla - c.t0))); this.x = e.x; this.z = e.z; this.va = entre(-5.8, -1.0, w ** 1.35); u.alza.value = suave(w * 1.18); u.rompe.value = 0; this.m.alumbra(this.x + s * this.va, cota + 1.2, this.z + h * this.va, .35 + .5 * w); }
    else { if (this.tras < 0) this.tras = 0; this.tras += Math.max(dtJuego, dt * .5); const w = this.tras; this.va = -1.0 + 1.7 * (1 - Math.exp(-4.2 * w)); u.alza.value = 1; u.rompe.value = suave(w / .42); deshace = Math.max(0, (w - .26) / .50); if (deshace >= 1) { this.viva = false; this.malla.visible = false; return false; } }
    u.x.value = deshace; u.talla.value = this.talla; u.ancho.value = 4.1 * Math.sqrt(k); u.rumbo.value.set(s, h); u.sitio.value.set(this.x + s * this.va, cota, this.z + h * this.va); this.malla.visible = true;
    for (this.moja += dt * 70 * u.alza.value * (1 - deshace); this.moja >= 1; this.moja--) {      // gotas que se desprenden de la cresta y bruma a sus pies
      const l = (Math.random() - .5) * 1.6 * u.ancho.value, y = this.talla * (1 - .45 * u.rompe.value) * u.alza.value; this.p.set(u.sitio.value.x + h * l + s * this.talla * .5, cota + y * (.8 + .3 * Math.random()), u.sitio.value.z - s * l + h * this.talla * .5); this.d.set(s * (1.5 + Math.random() * 3), Math.random() * 1.2, h * (1.5 + Math.random() * 3)); this.m.furia.brasas.pon(this.p, this.d, (.009 + .018 * Math.random() ** 2) * k, .5 + Math.random() * .5, false, cota); if (Math.random() < .25) this.m.efectos.polvo(u.sitio.value.x + h * l + s, u.sitio.value.z - s * l + h, 1, cota);
    }
    return false;
  }
  encuadra(p: Partida, e: Especial, a: Toma) {
    const yo = p.yo, { ojo, mira, cota, estrecha } = a, c = e.cruces[p.tecnica.cruces], g = c?.dir ?? a.giro, s = Math.sin(g), h = Math.cos(g);
    if (a.plano === 0) { const an = a.giro + a.lado * (.62 - .16 * suave(a.t / .9)), r = (3.3 - 1.0 * suave(a.t / .95)) * estrecha; ojo.set(yo.x + Math.sin(an) * r, cota + .72 - .14 * suave(a.t), yo.z + Math.cos(an) * r); mira.set(yo.x, cota + 1.02, yo.z); }
    else if (a.plano === 1) { ojo.set(e.x + h * 6.2 * estrecha + s * 1.0, cota + 1.25, e.z - s * 6.2 * estrecha + h * 1.0); mira.set(e.x + s * .6, cota + 1.05, e.z + h * .6); }
    else {      // delante del espadachín, a ras de suelo: él de cara, los rivales detrás y la ola que se levanta sobre todos
      const abre = suave(a.t / 1.1), r = (2.0 + 1.3 * abre + .5 * suave(a.tras * 2)) * estrecha, l = 1.25 + .25 * abre; ojo.set(c.x1 + s * r + h * l, cota + .50 + .12 * abre, c.z1 + h * r - s * l); mira.set(entre(c.x1, e.x, .55), cota + 1.12 + .62 * abre, entre(c.z1, e.z, .55));
    }
  }
  muestra(si: boolean) { this.malla.visible = si; } limpia() { this.viva = false; this.tras = -1; this.malla.visible = false; }
}
