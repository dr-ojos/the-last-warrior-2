import red from './calles.json' with {type:'json'};

// Una calle se representa como la unión de segmentos con extremos redondos.
// La misma proyección sirve para el borde físico, la lluvia y el plano.
interface Red {
  calles:{a:string;b:string;nombre:string;puntos:number[][];radio:number}[];
  plazas:{x:number;z:number;radio:number;nombre:string}[];
}
export function redVial(plano:Red,destino:string,descuento=0){
  const vias=plano.calles.map(c=>{
    let largo=0;
    const tramos=c.puntos.slice(1).map(([z,x],i)=>{
      const [z0,x0]=c.puntos[i],dx=x-x0,dz=z-z0;
      const longitud=Math.hypot(dx,dz),inicio=largo;
      largo+=longitud;
      return {x:x0,z:z0,dx,dz,longitud,inicio,radio:c.radio};
    });
    return {...c,largo,tramos};
  });
  const circulos=plano.plazas.map(({x,z,radio})=>({x,z,radio,dx:0,dz:0,longitud:0,inicio:0}));
  type Tramo=typeof circulos[number];
  const tramos=[...circulos,...vias.flatMap(c=>c.tramos)];
  const bloques=new Map<number,Tramo[]>();
  const celda=(v:number)=>Math.floor(v/12);
  const clave=(i:number,j:number)=>i*1024+j;
  for(const t of tramos){
    const r=t.radio+2;
    for(let i=celda(Math.min(t.x,t.x+t.dx)-r);i<=celda(Math.max(t.x,t.x+t.dx)+r);i++)
      for(let j=celda(Math.min(t.z,t.z+t.dz)-r);j<=celda(Math.max(t.z,t.z+t.dz)+r);j++){
        const id=clave(i,j);
        if(!bloques.has(id))bloques.set(id,[]);
        bloques.get(id)!.push(t);
      }
  }
  function fraccion(t:Tramo,x:number,z:number){
    return t.longitud ? Math.max(0,Math.min(1,((x-t.x)*t.dx+(z-t.z)*t.dz)/t.longitud**2)) : 0;
  }
  function enRed(x:number,z:number,margen=0){
    const cerca=bloques.get(clave(celda(x),celda(z)));
    if(!cerca)return false;
    for(const t of cerca){
      const f=fraccion(t,x,z);
      if((x-t.x-f*t.dx)**2+(z-t.z-f*t.dz)**2<=(t.radio-margen)**2)return true;
    }
    return false;
  }
  function bordeUrbano(x:number,z:number,margen:number){
    let mejor=Infinity,u=x,v=z;
    for(const t of bloques.get(clave(celda(x),celda(z)))??tramos){
      const f=fraccion(t,x,z);
      const dx=x-t.x-f*t.dx,dz=z-t.z-f*t.dz;
      const d=Math.sqrt(dx*dx+dz*dz),fuera=d-t.radio+margen;
      if(fuera<=0)return {x,z,d2:0};
      if(fuera<mejor){
        mejor=fuera;u=x-dx*fuera/d;v=z-dz*fuera/d;
      }
    }
    return {x:u,z:v,d2:mejor**2};
  }

  // Distancias por el eje de las calles, en ambos sentidos desde el destino.
  const distancia:Record<string,number>={[destino]:0};
  for(let i=0;i<vias.length;i++)for(const {a,b,largo} of vias){
    distancia[a]=Math.min(distancia[a]??Infinity,(distancia[b]??Infinity)+largo);
    distancia[b]=Math.min(distancia[b]??Infinity,distancia[a]+largo);
  }
  function ubicacion(x:number,z:number){
    let nombre='',metros=Infinity,mejor=Infinity;
    for(const c of vias)for(const t of c.tramos){
      const f=fraccion(t,x,z);
      const d=(x-t.x-f*t.dx)**2+(z-t.z-f*t.dz)**2;
      if(d>=mejor)continue;
      mejor=d;
      const s=t.inicio+f*t.longitud;
      metros=Math.min(distancia[c.a]+s,distancia[c.b]+c.largo-s);
      nombre=c.nombre;
    }
    const plaza=plano.plazas.find(p=>(x-p.x)**2+(z-p.z)**2<p.radio**2);
    return {nombre:plaza?.nombre??nombre,metros:Math.max(0,Math.round(metros-descuento))};
  }
  return {enRed,bordeUrbano,ubicacion};
}
export const {enRed,bordeUrbano,ubicacion}=redVial(red,"arena",2);

// Las carrocerías están alineadas con los ejes de las calles. Los extremos
// redondeados permiten deslizarse junto al parachoques al esquivar.
export function evitaVehiculos(p:{x:number,z:number},margen=0){
  const radio=.46+margen;
  for(const v of red.vehiculos){
    const x=p.x-v.x,z=p.z-v.z;
    if(Math.abs(x)>3+radio || Math.abs(z)>3+radio)continue;
    const w=(v.dx?v.largo:v.ancho)/2,h=(v.dz?v.largo:v.ancho)/2;
    const dx=x-Math.min(w,Math.max(-w,x)),dz=z-Math.min(h,Math.max(-h,z));
    const d2=dx*dx+dz*dz;
    if(d2>=radio*radio)continue;
    if(d2===0){
      p.x=v.x-v.dz*(w+radio);
      p.z=v.z+v.dx*(h+radio);
    }else{
      const f=radio/Math.sqrt(d2)-1;
      p.x+=dx*f;p.z+=dz*f;
    }
  }
}

const [zPuerto,xPuerto]=red.calles.find(c=>c.a==='inicio' && c.b==='local')!.puntos[0];
export const inicioDistrito={x:xPuerto,z:zPuerto-4};
