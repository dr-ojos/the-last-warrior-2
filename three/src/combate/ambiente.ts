import * as THREE from 'three';
import { esHeroe, type Luchador } from './reglas';
import { actualizaInstancias } from './instancias';

// Mapa común a la simulación y al material. Cada texel representa 8,2 cm.
const LADO = 512;
function humedades() {
  let semilla = 45894;
  const azar = () => (semilla = (Math.imul(semilla,1664525)+1013904223)>>>0)/4294967296;
  const datos = new Uint8Array(LADO**2);
  const parches = Array.from({length: 47}, (_,i) => {
    const a = i*2.4, r = 2.5+azar()*17.8;
    return [r*Math.cos(a),r*Math.sin(a),.5+azar()*1.86,.5+azar()*1.41];
  });
  parches.push([-4,-2,1.5,.87],[4,.5,1.6,1.14],[2.4,4,1,.62],[-2.3,3.9,.95,.57]);
  for (let j=0;j<LADO;j++) for (let i=0;i<LADO;i++) {
    const x = (i+.5)*42/LADO-21, z = (j+.5)*42/LADO-21;
    const u=x+.18*Math.sin(z*5+x)+.11*Math.sin(x*3+z*4), v=z+.2*Math.cos(x*4)+.16*Math.sin(z*3-x);
    let d=4;
    for (const [a,b,rx,rz] of parches) d=Math.min(d,((u-a)/rx)**2+((v-b)/rz)**2);
    datos[i+j*LADO] = THREE.MathUtils.clamp(255*(1.17-d+.12*(azar()-.5)),0,255);
  }
  const mapa = new THREE.DataTexture(datos,LADO,LADO,THREE.RedFormat);
  mapa.magFilter = mapa.minFilter = THREE.LinearFilter;
  mapa.needsUpdate = true;
  return mapa;
}

const LADO_MARCAS = 2048;
function huellas() {
  const c = document.createElement('canvas');
  c.width = c.height = LADO_MARCAS;
  // Blanco sobre negro opaco: el rojo conserva exactamente la cobertura.
  // WebGL copia el lienzo a R8 sin leer los píxeles desde JavaScript.
  c.getContext('2d', { alpha: false });
  const tex = new THREE.CanvasTexture(c);
  tex.format = THREE.RedFormat;
  tex.flipY = false;
  tex.anisotropy = 4;
  return tex;
}

const colores = ['#ffb679','#fe936c','#e76965','#da5986','#949cff'].map(x=>new THREE.Color(x));
const cielo = ['#aabaff','#a8b3ff','#b7afff','#9b93ff','#8295ff'].map(x=>new THREE.Color(x));
const luz = [3.83,3.27,2.36,1.68,1.03];
const mezcla = THREE.MathUtils.lerp;
const unidad = new THREE.Vector3(1,1,1);

export function posicionSolar(fase: number, posicion = new THREE.Vector3()) {
  return posicion.set(-11 + fase*1.1, 16 - fase*1.28, -50);
}

export class Ambiente {
  readonly u = {
    tiempo: {value:0}, ocaso: {value:0}, viento: {value:1},
    // Ocho sectores angulares (-4 a 3). El brasero de la costura tiene
    // dos fases de parpadeo, igual que en el cálculo original por píxel.
    brasas: { value: Array.from({length: 8}, (_, k) => {
      const a = (k - 4) * .89759790 + .204;
      return new THREE.Vector4(17.85 * Math.sin(a), 1.73, -17.85 * Math.cos(a), 1);
    }) },
    humedad: {value:humedades()}, marcas: {value:huellas()}, hayGrietas: {value:false},
    ondas: {value:Array.from({length:8},()=>new THREE.Vector4(0,0,-20,0))},
    // Golpes recientes contra el suelo: sitio, instante y fuerza, y el color de su luz.
    heridas: {value:Array.from({length:4},()=>new THREE.Vector4(0,0,-20,0))},
    brillos: {value:Array.from({length:4},()=>new THREE.Color(0))}
  };
  private turno = 0;
  private herida = 0;
  /** un cuerpo acaba de dar contra las losas */
  alCaer?: (x:number,z:number)=>void;
  // Vista del mismo lienzo para las copias parciales y la restauración de WebGL.
  private origen = new THREE.Texture(this.u.marcas.value.image);
  // El primer dibujo, aún en la carga, copia un píxel negro del lienzo.
  // Así WebGL prepara la copia parcial y sus consultas de estado antes del primer tajo.
  private cambio = new THREE.Box2(new THREE.Vector2(0, 0), new THREE.Vector2(1, 1));
  private transcurrido = 0;
  private pasos = new Map<number,{x:number;z:number;estado:string;golpe:boolean;pie:number}>();
  private destello = new THREE.PointLight(0xffb677,0,7,2);
  private restos = new THREE.InstancedMesh(new THREE.DodecahedronGeometry(1,0), new THREE.MeshStandardMaterial({roughness:.86}),144);
  private particulas = Array.from({length:144},()=>({
    edad:10, duracion:0, origen:new THREE.Vector3(), velocidad:new THREE.Vector3(), radio:0, agua:false
  }));
  private indice = 0;
  private util = new THREE.Object3D();
  private agua = new THREE.Color(0xbadfff);
  private cascote = new THREE.Color(0x957b74);

  constructor(escena:THREE.Scene, private sol:THREE.DirectionalLight, private ambiente:THREE.HemisphereLight, private rebote:THREE.DirectionalLight) {
    this.restos.frustumCulled=false;
    this.restos.count=0;
    this.restos.castShadow=true;
    // Compilar desde el principio la variante con colores por instancia.
    this.restos.setColorAt(0,this.cascote);
    this.restos.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
    this.restos.instanceColor!.setUsage(THREE.DynamicDrawUsage);
    escena.add(this.restos,this.destello);
  }
  actualizaMarcas(pintor: THREE.WebGLRenderer) {
    if (this.cambio.isEmpty()) return;
    pintor.copyTextureToTexture(this.origen, this.u.marcas.value, this.cambio, this.cambio.min);
    this.cambio.makeEmpty();
  }
  limpia() {
    this.u.ocaso.value=0;
    this.pasos.clear();
    if (this.u.hayGrietas.value) {
      const tex=this.u.marcas.value;
      tex.image.getContext('2d')!.clearRect(0, 0, LADO_MARCAS, LADO_MARCAS);
      tex.needsUpdate=true;
      this.cambio.makeEmpty();
      this.u.hayGrietas.value=false;
    }
    for (const o of this.u.ondas.value) o.w=0;
    for (const p of this.pisadas) p.w=0;
    for (const h of this.u.heridas.value) h.w=0;
    for (const p of this.particulas) p.edad=10;
    this.restos.count=0;
    this.destello.intensity=0;
  }
  avanza(dt:number,oleada:number) {
    const u=this.u;
    this.transcurrido+=dt;
    u.tiempo.value=this.transcurrido;
    const destino = THREE.MathUtils.clamp(oleada-1,0,4);
    const fase = u.ocaso.value += THREE.MathUtils.clamp(destino-u.ocaso.value,-dt*.26,dt*.26);
    const i=Math.min(3,Math.floor(fase)), t=fase-i;
    posicionSolar(fase, this.sol.position);
    this.sol.color.copy(colores[i]).lerp(colores[i+1],t);
    this.sol.intensity=mezcla(luz[i],luz[i+1],t);
    this.ambiente.color.copy(cielo[i]).lerp(cielo[i+1],t);
    this.ambiente.intensity=.75-fase*.045;
    this.rebote.intensity=.43+fase*.062;
    u.viento.value=.75+fase*.27+Math.pow(Math.max(0,Math.sin(u.tiempo.value*.89)),4)*.69;
    for (let k = 0; k < u.brasas.value.length; k++) {
      const a = (k - 4) * .89759790 + .204;
      u.brasas.value[k].w = 1 + fase*.17 + .076*Math.sin(10*this.transcurrido + a*18) + .04*Math.sin(22*this.transcurrido + a);
    }
    this.destello.intensity*=Math.exp(-dt*11);
    let n=0;
    for (const p of this.particulas) {
      const e = p.edad+=dt;
      if(e>=p.duracion) continue;
      const m = this.util;
      m.position.copy(p.origen).addScaledVector(p.velocidad,e);
      m.position.y-=6.2*e*e;
      if(m.position.y<0) {
        if(p.agua) {p.edad=10;continue;}
        const rebote=e-p.velocidad.y/6.2;
        m.position.y=.02+Math.max(0,rebote*(p.velocidad.y*.28-rebote*6.2));
      }
      m.scale.copy(unidad).multiplyScalar(p.radio*Math.min(1,(p.duracion-e)*5));
      m.scale.y*=p.agua?2.1:.46;
      m.rotation.set(e*5,n,e*9);
      m.updateMatrix();
      this.restos.setMatrixAt(n,m.matrix);
      this.restos.setColorAt(n++,p.agua ? this.agua : this.cascote);
    }
    this.restos.count=n;
    actualizaInstancias(this.restos.instanceMatrix, n);
    actualizaInstancias(this.restos.instanceColor!, n);
  }
  /** `dir`: si se da, los cascotes salen en abanico hacia ese lado */
  private salta(x:number,z:number,agua:boolean,cantidad:number,dir?:number,fuerza=1) {
    for (let i=0;i<cantidad;i++){
      const p=this.particulas[this.indice++%this.particulas.length];
      const a=dir===undefined ? Math.random()*6.283 : Math.PI/2-dir+(Math.random()+Math.random()-1)*1.9, v=(.24+Math.random()*(agua?1.8:2.65))*fuerza;
      p.origen.set(x,.055,z);
      p.velocidad.set(Math.cos(a)*v,(.65+Math.random()*(agua?1.68:3.47))*(.6+.4*fuerza),Math.sin(a)*v);
      p.edad=0; p.duracion=agua ? .48 : .9+Math.random()*.48;
      p.agua=agua;p.radio=(.32+.73*Math.random())*(agua ? .023 : .108);
    }
  }
  // La ciudad repite el mapa de charcos a lo largo de la calle.
  calle=false;
  private onda(x:number,z:number,fuerza:number) {
    const tex=this.u.humedad.value;
    const local=this.calle ? z-42*Math.floor((z+21)/42) : z;
    const u=this.calle ? x-42*Math.floor((x+21)/42) : x;
    if(Math.abs(u)>=21 || Math.abs(local)>=21) return false;
    if(tex.image.data![Math.floor((u+21)*LADO/42)+LADO*Math.floor((local+21)*LADO/42)]<117) return false;
    this.u.ondas.value[this.turno++%8].set(x,z,this.u.tiempo.value,fuerza);
    return true;
  }
  // Un abanico de agua por pie. La velocidad regula el alcance al correr.
  readonly pisadas=[new THREE.Vector4(0,0,0,0),new THREE.Vector4(0,0,0,0)];
  pisa(pie:number,x:number,z:number,velocidad:number) {
    const fuerza=.62+.38*THREE.MathUtils.smoothstep(velocidad,1,7.6);
    if(!this.onda(x,z,fuerza))return 0;
    this.pisadas[pie].set(x,z,this.u.tiempo.value,fuerza);
    return fuerza;
  }
  contacto(x:number,z:number,fuerza:number) {
    if(!this.onda(x,z,fuerza)) return false;
    this.salta(x,z,true,Math.floor(fuerza*16));
    return true;
  }
  sigue(l:Luchador) {
    const p = this.pasos.get(l.id) ?? {x:l.x,z:l.z,estado:'',golpe:false,pie:1};
    if(p.estado!==l.estado) {p.estado=l.estado;p.golpe=false;}
    const rueda=l.estado==='esquiva';
    if(Math.hypot(p.x-l.x,p.z-l.z)>(rueda ? .36 : .77)){
      p.x=l.x;p.z=l.z;p.pie*=-1;
      // En la ciudad el personaje avisa al apoyar cada pie en la animación.
      if(!this.calle || !esHeroe(l.tipo) || rueda)
        this.contacto(l.x+.13*p.pie*Math.cos(l.giro),l.z-.13*p.pie*Math.sin(l.giro),rueda?1:.48);
    }
    if((l.estado==='caido'||l.estado==='muerto') && l.t>.34 && !p.golpe) {
      p.golpe=true;
      // Un cuerpo levanta polvo o agua, pero no rompe la piedra.
      this.contacto(l.x,l.z,1.46);
      this.alCaer?.(l.x,l.z);
    }
    this.pasos.set(l.id,p);
  }
  /** La hoja da en las losas: grietas en abanico con luz dentro, cascotes hacia delante y salpicadura si hay agua. Dice si estaba mojado. */
  tajoSuelo(x:number,z:number,dir:number,fuerza:number,color:THREE.Color) {
    this.destello.position.set(x,.42,z);
    this.destello.color.copy(color);
    this.destello.intensity=26*fuerza;
    this.u.heridas.value[this.herida%4].set(x,z,this.u.tiempo.value,.55+.45*fuerza);
    this.u.brillos.value[this.herida++%4].copy(color).multiplyScalar(2.4);
    this.salta(x,z,false,Math.round(14+20*fuerza),dir,fuerza);
    const mojado=this.contacto(x,z,1.5);
    if (this.calle && Math.hypot(x,z)>20) return mojado;
    const c=this.u.marcas.value.image.getContext('2d')!;
    const m=LADO_MARCAS/42, cx=LADO_MARCAS/2+x*m, cy=LADO_MARCAS/2+z*m, radio=m*(.7+1.25*fuerza);
    c.save(); c.translate(cx,cy); c.strokeStyle='#fff'; c.lineCap='round';
    // En el lienzo X es la X del mundo e Y es la Z: el rumbo se gira un cuarto.
    const frente=Math.PI/2-dir;
    const raja=(px:number,py:number,a:number,largo:number,grosor:number,rama:number)=>{
      const tramos=Math.max(3,Math.round(largo/9));
      for(let k=0;k<tramos;k++){
        const g=a+(Math.random()-.5)*1.15, l=largo/tramos*(.7+Math.random()*.6);
        c.beginPath();c.moveTo(px,py);px+=Math.cos(g)*l;py+=Math.sin(g)*l;
        c.lineWidth=Math.max(.5,grosor*(1-k/tramos));c.lineTo(px,py);c.stroke();
        if(rama && Math.random()<.42) raja(px,py,a+(Math.random()<.5?-1:1)*(.5+Math.random()*.6),largo*(.22+Math.random()*.2),grosor*.5*(1-k/tramos),rama-1);
      }
    };
    raja(0,0,frente,radio,3.6+1.4*fuerza,2);
    const n=Math.round(5+4*fuerza);
    for(let j=0;j<n;j++){
      const abre=(j+.5+(Math.random()-.5)*.7)/n*2-1;
      raja(0,0,frente+abre*2.5,radio*(1-.62*Math.abs(abre))*(.7+.3*Math.random()),2.8,1);
    }
    c.restore();
    this.sucia(cx,cy,Math.ceil(radio*1.75));
    return mojado;
  }
  /** Destello de un golpe en el cuerpo o en el acero. No marca el suelo: de eso se encarga tajoSuelo. */
  impacto(x:number,z:number,fuerte:boolean,azul:boolean) {
    this.destello.position.set(x,1.13,z);
    this.destello.color.set(azul?0x78cfff:0xffaf4b);
    this.destello.intensity=fuerte?28:14;
  }
  /** Agrupa los impactos del mismo fotograma antes de reconstruir los mipmaps. */
  private sucia(cx:number,cy:number,r:number) {
    this.u.hayGrietas.value=true;
    this.cambio.expandByPoint(new THREE.Vector2(Math.max(0,Math.floor(cx)-r),Math.max(0,Math.floor(cy)-r)));
    this.cambio.expandByPoint(new THREE.Vector2(Math.min(LADO_MARCAS,Math.ceil(cx)+r),Math.min(LADO_MARCAS,Math.ceil(cy)+r)));
  }
}
