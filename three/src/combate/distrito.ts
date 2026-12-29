import { redArrabal } from './red-arrabal.ts';
import { amuletos, guardias } from './encuentros.ts';
import { bordeUrbano, enRed, evitaVehiculos, inicioDistrito } from './red-vial.ts';
import barrio from './barrio.json' with {type:'json'};
import { OLEADAS_CIUDAD, Partida, RADIO, type Orden } from './reglas.ts';

const { via, semiancho, suburbio }=barrio;
const [puerta,ejePuerta]=via.at(-1)!;
export const enSuburbio=(x:number,z:number)=>z>=puerta && (x<34 || z>284);
const obstaculos=suburbio.jardines;
const perfil=[[puerta,ejePuerta,semiancho],...suburbio.camino];
const limite=perfil.at(-1)![0];

function interpola(z:number,indice:1|2){
  for(let i=1;i<perfil.length;i++){
    const a=perfil[i-1],b=perfil[i];
    if(z<=b[0])return a[indice]+(b[indice]-a[indice])*Math.max(0,(z-a[0])/(b[0]-a[0]));
  }
  return perfil.at(-1)![indice];
}
export const centroCalle=(z:number)=>interpola(z,1);
export const anchoCalle=(z:number)=>interpola(z,2);

const {lateral,cruces:pasajes,bordePlaza}=suburbio;
const extremo=lateral.x-lateral.radio;
const bordes=[
  {x0:extremo,x1:lateral.x+lateral.radio,z0:pasajes[0].z-pasajes[0].radio,z1:pasajes.at(-1)!.z+pasajes.at(-1)!.radio},
  ...pasajes.map(c=>({x0:extremo,x1:centroCalle(c.z),z0:c.z-c.radio,z1:c.z+c.radio})),
  ...pasajes.filter(c=>c.plaza).map(c=>({x0:bordePlaza,x1:centroCalle(c.z),z0:c.z-c.plaza,z1:c.z+c.plaza})),
];
const acota=(v:number,a:number,b:number)=>Math.max(a,Math.min(v,b));

export function calleSecundaria(x:number,z:number,margen=0){
  return enRed(x,z,margen) || redArrabal.enRed(x,z,margen) || bordes.some(b=>x>=b.x0+margen && x<=b.x1-margen && z>=b.z0+margen && z<=b.z1-margen);
}

export const entradaCiudad=suburbio.entrada;
export function tramoSuburbio(z:number,x=centroCalle(z)){
  if(z<pasajes[0].z-8 || x>15)return redArrabal.ubicacion(x,z).nombre;
  if(z>=pasajes[0].z-pasajes[0].radio && z<=pasajes.at(-1)!.z+pasajes.at(-1)!.radio && Math.abs(x-lateral.x)<=lateral.radio)return lateral.nombre;
  for(const c of pasajes){
    if(Math.abs(c.z-z)<=(c.plaza||c.radio))return c.nombre;
  }
  const {templo,herrero,comerciante}=suburbio;
  if(z>(templo.z+herrero.z)/2)return templo.nombre;
  if(z>(herrero.z+comerciante.z)/2)return herrero.nombre;
  if(z>comerciante.z-6)return comerciante.nombre;
  return 'Calle de los jardines';
}

export function distanciaCiudad(z:number,x=centroCalle(z)){
  return redArrabal.ubicacion(x,z).metros;
}

export class Distrito extends Partida {
  enCalle=true;
  override oleadas=OLEADAS_CIUDAD;
  readonly recogidos=new Set<string>();
  readonly vencidos=new Set<string>();
  encuentro?:typeof guardias[number];
  aviso?:[string,string];
  constructor(semilla=1,desde:'templo'|'avenida'='templo') {
    super(semilla);
    if(desde==='templo'){
      this.yo.z=suburbio.templo.z;
      this.yo.x=centroCalle(this.yo.z);
    }else Object.assign(this.yo,inicioDistrito);
  }
  protected override limita(l:{x:number;z:number},margen=0) {
    if (!this.enCalle) return super.limita(l,margen);
    if(!enSuburbio(l.x,l.z))evitaVehiculos(l,margen);
    // Los jardines quedan dentro de la plaza, fuera de la vía y del cruce central.
    for(const j of obstaculos){
      const dx=l.x-j.x,dz=l.z-j.z,radio=j.radio+.48+margen;
      if(dx*dx+dz*dz>=radio*radio)continue;
      const d=Math.hypot(dx,dz);
      l.x=j.x+(d?dx/d:1)*radio;
      l.z=j.z+(d?dz/d:0)*radio;
    }
    // Unión de corredores. Al rozar una esquina, deslizar por el bordillo
    // más cercano sin atraer al jugador de vuelta a la avenida.
    const m=.58+margen;
    // El perfil lineal sólo se usa en el recinto del templo y bajo la puerta.
    const patio=pasajes[0].z-pasajes[0].plaza;
    let z=acota(l.z,puerta,limite-margen);
    const umbral=suburbio.camino[2][0];
    if(z>umbral && z<patio)z=patio-z<z-umbral?patio:umbral;
    const eje=centroCalle(z), ancho=anchoCalle(z);
    let x=acota(l.x,eje-ancho+m,eje+ancho-m);
    let mejor=(x-l.x)**2+(z-l.z)**2;
    if(mejor===0)return;
    for(const b of bordes){
      const u=acota(l.x,b.x0+m,b.x1-m),v=acota(l.z,b.z0+m,b.z1-m);
      const d=(u-l.x)**2+(v-l.z)**2;
      if(d===0)return;
      if(d<mejor){x=u;z=v;mejor=d;}
    }
    const urbano=enSuburbio(l.x,l.z)
      ? redArrabal.bordeUrbano(l.x,l.z,m)
      : bordeUrbano(l.x,l.z,m);
    if(urbano.d2<mejor){x=urbano.x;z=urbano.z;}
    l.x=x;l.z=z;
  }
  protected override turno(dt:number) {
    if (!this.enCalle) return super.turno(dt);
    if(this.fase==='derrota')return;
    if(this.encuentro){
      this.resuelveEncuentro(dt);
      return;
    }
    if(this.rivales.length && !this.especial && !this.remate)this.rivales=this.rivales.filter(r=>r.t<3);
    if(enSuburbio(this.yo.x,this.yo.z)){
      this.explora();
      return;
    }
    if (Math.hypot(this.yo.x,this.yo.z)<RADIO-.05) {
      this.enCalle=false;
      this.aguante=this.aguanteMax;
    }
  }
  private explora(){
    const {x,z}=this.yo;
    for(const a of amuletos){
      if(this.recogidos.has(a.nombre) || Math.hypot(x-a.x,z-a.z)>2.2)continue;
      this.recogidos.add(a.nombre);
      if(a.atributo==='vida'){
        this.yo.vidaMax+=a.valor;
        this.yo.vida+=a.valor;
      }else{
        this.aguanteMax+=a.valor;
        this.aguante+=a.valor;
      }
      this.aviso=[a.nombre,'+'+a.valor+' de '+a.atributo+' hasta el fin de la partida'];
    }
    for(const g of guardias){
      if(this.vencidos.has(g.nombre) || Math.hypot(x-g.x,z-g.z)>13)continue;
      this.encuentro=g;
      this.fase='lucha';
      for(let i=0;i<g.cantidad;i++){
        const u=g.x+(i-(g.cantidad-1)/2)*3.6;
        const rival=this.nuevo(g.tipo,u,g.z,Math.atan2(x-u,z-g.z));
        rival.puesto=Math.atan2(u-x,g.z-z);
        this.rivales.push(rival);
      }
      this.aviso=[g.nombre,g.tipo==='veterano'?'Véncelo para recuperar vida y espíritu':'Cruza el puente o retírate al pinar'];
    }
  }

  private resuelveEncuentro(dt:number){
    const g=this.encuentro!;
    // Sólo la derrota es común a las oleadas. Una retirada no da la recompensa.
    if(this.yo.estado==='muerto')return super.turno(dt);
    if(this.especial || this.remate)return;
    if(!this.vivos().length){
      this.vencidos.add(g.nombre);
      if(g.tipo==='veterano'){
        this.yo.vida=this.yo.vidaMax;
        this.gana(100);
        this.aviso=['Dōjō conquistado','Vida y espíritu restaurados'];
      }else this.aviso=['Puente despejado','Los guardias no volverán'];
    }else if(Math.hypot(this.yo.x-g.x,this.yo.z-g.z)>29){
      this.rivales=[];
    }else return;
    this.fijado=undefined;
    this.encuentro=undefined;
    this.fase='descanso';
  }

  override paso(dt:number,o:Orden) {
    // Si se llega hasta el murete del santuario, W o S inicia el giro
    // hacia la boca elegida sin tener que dar marcha atrás en la esquina.
    const {z,x}=this.yo;
    const cruce=pasajes[0].z, eje=centroCalle(cruce);
    if(this.enCalle && z>=cruce-pasajes[0].plaza && z<cruce && Math.abs(x-eje)<6 &&
       o.mx && Math.abs(o.mz)<.001 && (x-eje)*o.mx>=-.1){
      const giro=Math.min(1.6,(cruce-z)*.65);
      const escala=1/Math.hypot(1,giro);
      o={...o,mx:o.mx*escala,mz:Math.abs(o.mx)*giro*escala};
    }
    super.paso(dt,o);
    if(this.enCalle)this.limita(this.yo);
  }
}
