import * as THREE from 'three';
import type { Luchador } from './reglas';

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

function huellas() {
  const c = document.createElement('canvas');
  c.width = c.height = 2048;
  const tex = new THREE.CanvasTexture(c);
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
    humedad: {value:humedades()}, marcas: {value:huellas()},
    ondas: {value:Array.from({length:8},()=>new THREE.Vector4(0,0,-20,0))}
  };
  private turno = 0;
  // El lienzo conserva todas las grietas para restaurar WebGL o reiniciar.
  // Esta vista solo sirve como origen de la copia parcial, nunca se dibuja.
  private origen = new THREE.Texture(this.u.marcas.value.image);
  private cambio = new THREE.Box2();
  private marcado = false;
  private transcurrido = 0;
  private pasos = new Map<number,{x:number;z:number;estado:string;golpe:boolean;pie:number}>();
  private destello = new THREE.PointLight(0xffb677,0,7,2);
  private restos = new THREE.InstancedMesh(new THREE.DodecahedronGeometry(1,0), new THREE.MeshStandardMaterial({roughness:.86}),144);
  private particulas = Array.from({length:144},()=>({
    edad:10, duracion:0, origen:new THREE.Vector3(), velocidad:new THREE.Vector3(), radio:0, agua:false
  }));
  private indice = 0;
  private util = new THREE.Object3D();
  private color = new THREE.Color();

  constructor(escena:THREE.Scene, private sol:THREE.DirectionalLight, private ambiente:THREE.HemisphereLight, private rebote:THREE.DirectionalLight) {
    this.restos.frustumCulled=false;
    this.restos.count=0;
    this.restos.castShadow=true;
    // Compilar desde el principio la variante con colores por instancia.
    this.restos.setColorAt(0,this.color);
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
    if (this.marcado) {
      const tex=this.u.marcas.value;
      tex.image.getContext('2d')!.clearRect(0,0,2048,2048);
      tex.needsUpdate=true;
      this.cambio.makeEmpty();
      this.marcado=false;
    }
    for (const o of this.u.ondas.value) o.w=0;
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
      this.restos.setColorAt(n++,this.color.set(p.agua?0xbadfff:0x957b74));
    }
    this.restos.count=n;
    if(n) {
      this.restos.instanceMatrix.needsUpdate=true;
      this.restos.instanceColor!.needsUpdate=true;
    }
  }
  private salta(x:number,z:number,agua:boolean,cantidad:number) {
    for (let i=0;i<cantidad;i++){
      const p=this.particulas[this.indice++%this.particulas.length];
      const a=Math.random()*6.283, v=.24+Math.random()*(agua?1.8:2.65);
      p.origen.set(x,.055,z);
      p.velocidad.set(Math.cos(a)*v,.65+Math.random()*(agua?1.68:3.47),Math.sin(a)*v);
      p.edad=0; p.duracion=agua ? .48 : .9+Math.random()*.48;
      p.agua=agua;p.radio=(.32+.73*Math.random())*(agua ? .023 : .108);
    }
  }
  contacto(x:number,z:number,fuerza:number) {
    const tex=this.u.humedad.value;
    if(tex.image.data![Math.floor((x+21)*LADO/42)+LADO*Math.floor((z+21)*LADO/42)]<117) return false;
    this.u.ondas.value[this.turno++%8].set(x,z,this.u.tiempo.value,fuerza);
    this.salta(x,z,true,Math.floor(fuerza*16));
    return true;
  }
  sigue(l:Luchador) {
    const p = this.pasos.get(l.id) ?? {x:l.x,z:l.z,estado:'',golpe:false,pie:1};
    if(p.estado!==l.estado) {p.estado=l.estado;p.golpe=false;}
    const rueda=l.estado==='esquiva';
    if(Math.hypot(p.x-l.x,p.z-l.z)>(rueda ? .36 : .77)){
      p.x=l.x;p.z=l.z;p.pie*=-1;
      this.contacto(l.x+.13*p.pie*Math.cos(l.giro),l.z-.13*p.pie*Math.sin(l.giro),rueda?1:.48);
    }
    if((l.estado==='caido'||l.estado==='muerto') && l.t>.34 && !p.golpe) {
      p.golpe=true;
      this.salta(l.x,l.z,false,11);
      this.contacto(l.x,l.z,1.46);
    }
    this.pasos.set(l.id,p);
  }
  impacto(x:number,z:number,rompe:boolean,azul:boolean) {
    this.destello.position.set(x,1.13,z);
    this.destello.color.set(azul?0x78cfff:0xffaf4b);
    this.destello.intensity=rompe?28:14;
    if(!rompe) return;
    this.salta(x,z,false,23);
    this.contacto(x,z,1.5);
    const tex = this.u.marcas.value, c=tex.image.getContext('2d')!;
    const cx = 1024+x*2048/42, cy = 1024+z*2048/42;
    c.save(); c.translate(cx,cy);
    c.strokeStyle='#fff';
    for(let j=0;j<9;j++){
      c.save(); c.rotate((j+Math.random()*.61)*Math.PI*2/9);
      let dx=0,dy=0;
      for(let k=0;k<7;k++) {
        c.beginPath();c.moveTo(dx,dy);dx+=3+Math.random()*9;dy+=Math.random()*12-6;
        c.lineWidth=2.6-.34*k;c.lineTo(dx,dy);c.stroke();
        if(k===3){c.beginPath();c.moveTo(dx,dy);c.lineTo(dx+4,dy+10);c.lineTo(dx+11,dy+13);c.stroke();}
      }
      c.restore();
    }
    c.restore();
    // Siete tramos de hasta (12,6) píxeles más el grosor y el suavizado.
    // Agrupar los impactos del mismo fotograma antes de reconstruir los mipmaps.
    this.marcado=true;
    this.cambio.expandByPoint(new THREE.Vector2(Math.max(0,Math.floor(cx)-98),Math.max(0,Math.floor(cy)-98)));
    this.cambio.expandByPoint(new THREE.Vector2(Math.min(2048,Math.ceil(cx)+98),Math.min(2048,Math.ceil(cy)+98)));
  }
}
