import { patios, sendas } from './red-arrabal';
import { guardias, amuletos } from './encuentros';
import barrio from './barrio.json';
import red from './calles.json';
import { ubicacion, inicioDistrito } from './red-vial';
import { enSuburbio, centroCalle, distanciaCiudad, entradaCiudad, tramoSuburbio, type Distrito } from './distrito';

// D hacia la derecha y W hacia arriba, como en la vista alta.
// El trazado se dibuja una vez y solo se mueve la posición del guerrero.
export function planoDistrito(hud:HTMLElement){
  const {via}=barrio;
  let completo=false;
  addEventListener('keydown',e=>{if(e.code==='KeyG')completo=true;});
  addEventListener('keyup',e=>{if(e.code==='KeyG')completo=false;});
  addEventListener('blur',()=>{completo=false;});
  const mapa=document.createElement('canvas');
  mapa.width=560;mapa.height=410;
  mapa.className='plano';
  mapa.setAttribute('aria-label','Posición en turquesa, amuletos en verde y rivales en rojo. Mantén G para ver todo el mapa.');
  hud.prepend(mapa);
  const base=mapa.cloneNode() as HTMLCanvasElement;
  // El plano sigue al jugador sin comprimir las manzanas para encajar medio kilómetro.
  base.width=Math.ceil(barrio.suburbio.camino.at(-1)![0]*2.24)+94;
  base.height=658;
  const c=base.getContext('2d')!,vista=mapa.getContext('2d')!;
  const u=(z:number)=>base.width-59-z*2.24, v=(x:number)=>150+x*2.24;
  c.lineCap='round';c.lineJoin='round';
  for(const fondo of [true,false]){
    c.strokeStyle=fondo?'#080a19e0':'#d8d6d1bf';
    function viaPlano(puntos:number[][],ancho:number){
      c.beginPath();c.lineWidth=ancho+(fondo?9:0);
      for(const [z,x] of puntos)c.lineTo(u(z),v(x));
      c.stroke();
    }
    for(const calle of red.calles)viaPlano(calle.puntos,calle.radio*2.35);
    const {lateral,cruces:pasajes,camino,bordePlaza}=barrio.suburbio;
    viaPlano([via.at(-1)!,...camino.slice(0,3)],10);
    viaPlano(camino.slice(3),10);
    for(const calle of sendas)viaPlano(calle.puntos,calle.radio*2.6);
    for(const {x,z,radio} of patios){
      c.beginPath();c.arc(u(z),v(x),radio*1.85+(fondo?4:0),0,Math.PI*2);
      c.fillStyle=fondo?'#080a19':'#e8b676';c.fill();
    }
    viaPlano(pasajes.map(c=>[c.z,lateral.x]),8);
    for(const cruce of pasajes){
      viaPlano([[cruce.z,lateral.x],[cruce.z,centroCalle(cruce.z)]],8);
      if(cruce.plaza){
        const w=cruce.plaza*2.24;
        c.fillStyle=fondo?'#080a19':'#e8b676';
        c.fillRect(u(cruce.z)-w,v(bordePlaza),2*w,v(centroCalle(cruce.z))-v(bordePlaza));
      }
    }
  }
  const nodos=red.calles.flatMap(c=>[c.a,c.b]);
  for(const calle of red.calles){
    if(calle.b==='arena' || nodos.filter(n=>n===calle.b).length!==1)continue;
    const [z,x]=calle.puntos.at(-1)!;
    c.beginPath();c.arc(u(z),v(x),9,0,Math.PI*2);
    c.fillStyle='#251d38';c.fill();c.strokeStyle='#dfb8ef';c.lineWidth=3;c.stroke();
    c.fillStyle='#dfb8ef';c.fillRect(u(z)-4,v(x)-1.5,8,3);
  }
  for(const plaza of red.plazas){
    c.beginPath();c.arc(u(plaza.z),v(plaza.x),plaza.radio*1.55,0,Math.PI*2);
    c.fillStyle='#ffbf70';c.fill();
    c.strokeStyle='#321b25';c.lineWidth=4;c.stroke();
    c.fillStyle='#613635';c.fillRect(u(plaza.z)-4,v(plaza.x)-4,8,8);
  }
  for(const j of barrio.suburbio.jardines){
    c.beginPath();c.arc(u(j.z),v(j.x),j.radio*2.24,0,Math.PI*2);
    c.fillStyle='#285644';c.fill();
  }
  c.beginPath();c.arc(u(0),v(0),35,0,Math.PI*2);
  c.fillStyle='#200e1eee';c.fill();
  c.strokeStyle='#f5644c';c.lineWidth=4;c.stroke();
  c.fillStyle='#ffab84';
  for(const x of [-10,10])c.fillRect(u(0)+x-2,v(0)-10,4,24);
  c.fillRect(u(0)-17,v(0)-14,34,5);c.fillRect(u(0)-13,v(0)-4,26,3);
  const {templo,herrero,comerciante}=barrio.suburbio;
  for(const sitio of [templo,herrero,comerciante]){
    const x=u(sitio.z),y=v(centroCalle(sitio.z))-25;
    c.fillStyle=sitio===comerciante?'#7cd7cb':'#ffbe75';
    c.fillRect(x-7,y+2,14,10);
    c.beginPath();c.moveTo(x-12,y+2);c.lineTo(x,y-7);c.lineTo(x+12,y+2);c.fill();
    if(sitio===templo)c.fillRect(x-12,y-10,24,4);
  }
  return (p:Distrito)=>{
    mapa.hidden=!p.enCalle;
    if(!p.enCalle)return;
    const {x,z}=p.yo;
    const arrabal=enSuburbio(x,z) && z>entradaCiudad;
    const alto=completo?base.height:410, ancho=completo?base.width:560;
    if(mapa.height!==alto || mapa.width!==ancho){
      mapa.height=alto;mapa.width=ancho;
      mapa.classList.toggle('completo',completo);
    }
    vista.clearRect(0,0,ancho,alto);
    const inicio=Math.max(0,Math.min(base.width-ancho,u(z)-ancho*.45));
    const arriba=Math.max(0,Math.min(base.height-alto,v(x)-alto*.43));
    vista.drawImage(base,-inicio,-arriba);
    vista.save();vista.translate(-inicio,-arriba);
    for(const a of amuletos){
      if(p.recogidos.has(a.nombre))continue;
      const i=u(a.z),j=v(a.x);
      vista.beginPath();vista.moveTo(i,j-15);vista.lineTo(i+12,j);vista.lineTo(i,j+15);vista.lineTo(i-12,j);vista.closePath();
      vista.lineWidth=5;vista.strokeStyle='#09241a';vista.stroke();vista.fillStyle='#aaff72';vista.fill();
    }
    for(const g of guardias){
      if(p.vencidos.has(g.nombre))continue;
      const i=u(g.z),j=v(g.x);
      vista.beginPath();vista.arc(i,j,16,0,Math.PI*2);vista.fillStyle='#380d20';vista.fill();
      vista.beginPath();vista.moveTo(i-9,j-9);vista.lineTo(i+9,j+9);vista.moveTo(i+9,j-9);vista.lineTo(i-9,j+9);
      vista.lineWidth=6;vista.strokeStyle='#ff6955';vista.stroke();
    }
    if(completo){
      vista.font='bold 20px system-ui';vista.textAlign='center';vista.lineWidth=6;vista.strokeStyle='#090b18';
      function texto(z:number,x:number,nombre:string,color:string){
        vista.fillStyle=color;vista.strokeText(nombre,u(z),v(x));vista.fillText(nombre,u(z),v(x));
      }
      texto(649,-29,'Templo de la Luna','#fff');
      if(!p.recogidos.has(amuletos[0].nombre))texto(595,-48,'+20 vida','#baff97');
      if(!p.recogidos.has(amuletos[1].nombre))texto(476,215,'+25 aguante','#baff97');
      texto(334,-18,p.vencidos.has(guardias[0].nombre)?'Puente':'Guardias','#ff987d');
      texto(235,-55,'Dōjō','#ff987d');
      texto(333,119,'Pasarela','#fff');
      texto(340,181,'Puente de la luna','#fff');
      texto(152,-14,'Puerta','#fff');
      texto(inicioDistrito.z,inicioDistrito.x+13,'Inicio · Ciudad','#8affed');
      texto(28,-26,'Coliseo','#ff987d');
    }
    vista.restore();
    vista.beginPath();vista.arc(u(z)-inicio,v(x)-arriba,9,0,Math.PI*2);
    vista.strokeStyle='#05202c';vista.lineWidth=6;vista.stroke();
    vista.fillStyle='#5dfff2';vista.fill();
    if(arrabal && !completo && Math.abs(z-548)<=8 && Math.abs(x-9.5)<6)
      return 'W  ·  Senda de los zorros      S  ·  Pagodas';
    if(arrabal)return tramoSuburbio(z,x)+'  ·  ≈ '+distanciaCiudad(z,x)+' m a la ciudad';
    const {nombre,metros}=ubicacion(x,z);
    return nombre+'  ·  ≈ '+metros+' m a la explanada';
  };
}
