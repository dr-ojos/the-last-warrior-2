import {readFileSync} from 'node:fs';
import {ubicacion} from '../src/combate/red-vial.ts';
import red from '../src/combate/calles.json' with {type:'json'};
import {test} from 'node:test';
import assert from 'node:assert/strict';
import {Distrito,calleSecundaria} from '../src/combate/distrito.ts';
import {CamaraSenda,RUMBO} from '../src/combate/camara-senda.ts';
import {RADIO} from '../src/combate/reglas.ts';

const dt=1/120;
test('las dos aceras dejan más de doce metros libres, también al rodar y saltar',()=>{
  for(const sentido of [-1,1]) {
    const p=new Distrito(1,'avenida');
    const origen=p.yo.x;
    for(let i=0;i<720;i++) {
      p.paso(dt,{mx:sentido,mz:0,correr:true,guardia:false,esquivar:i===110,saltar:i===340});
      assert.ok(calleSecundaria(p.yo.x,p.yo.z,.57));
    }
    assert.ok((p.yo.x-origen)*sentido>6);
    assert.equal(p.oleada,0);
  }
});
// La avenida ya no es una línea recta. Seguir las esquinas del plano de Blender.
function recorre(p:Distrito,puntos:number[][],camara?:CamaraSenda){
  for(const [z,x] of puntos){
    let n=0;
    while(p.enCalle && Math.hypot(x-p.yo.x,z-p.yo.z)>.4){
      assert.ok(++n<300,`Bloqueado en ${p.yo.x}, ${p.yo.z} hacia ${x}, ${z}`);
      if(camara)assert.deepEqual(camara.paso(dt,false),{peso:1,radio:28,giro:0});
      assert.equal(p.oleada,0);
      assert.equal(p.rivales.length,0);
      const d=Math.hypot(x-p.yo.x,z-p.yo.z);
      p.paso(dt,{mx:(x-p.yo.x)/d,mz:(z-p.yo.z)/d,correr:true,guardia:false});
      assert.ok(calleSecundaria(p.yo.x,p.yo.z,.57));
    }
  }
}

test('desde la puerta de Historia sigue abierto el camino al torii',()=>{
  const p=new Distrito(1,'templo');
  Object.assign(p.yo,{x:8,z:152});
  const ruta=['puerta','estacion','mercado','central','forja','opera','kabuki','mascaras','bano','luna','arena'];
  for(let i=1;i<ruta.length;i++){
    recorre(p,red.calles.find(c=>c.a===ruta[i-1] && c.b===ruta[i])!.puntos);
  }
  assert.equal(p.enCalle,false);
});

test('del puerto al torii se conserva la vista ARPG hasta entrar en el círculo',()=>{
  const p=new Distrito(1,'avenida'), camara=new CamaraSenda(28);
  let giro=RUMBO;
  assert.ok(p.yo.x>=207 && p.yo.z>=260);
  const ruta=['inicio','local','motor','radio','neon','forja','opera','kabuki','mascaras','bano','luna','arena'];
  for(let i=1;i<ruta.length;i++){
    const a=ruta[i-1],b=ruta[i];
    const calle=red.calles.find(c=>(c.a===a && c.b===b)||(c.a===b && c.b===a))!;
    const puntos=calle.a===a?calle.puntos:calle.puntos.toReversed();
    recorre(p,i===1?puntos.filter(([z])=>z<=p.yo.z):puntos,camara);
  }
  assert.equal(p.enCalle,false);
  assert.ok(Math.hypot(p.yo.x,p.yo.z)<=RADIO);
  for(let i=0;i<240;i++) {
    giro+=camara.paso(dt,true,p.yo.x,p.yo.z).giro;
    p.paso(dt,{mx:0,mz:0,correr:false,guardia:false});
  }
  assert.equal(camara.paso(dt,true).peso,0);
  assert.ok(Math.abs(giro-Math.PI)<.04);
  assert.equal(p.oleada,1);
  assert.equal(p.rivales.length,1);
  for(let i=0;i<90;i++)p.paso(dt,{mx:0,mz:1,correr:true,guardia:false});
  assert.ok(Math.hypot(p.yo.x,p.yo.z)<=RADIO+.001);
});


for(const calle of red.calles){
  if(calle.b==='arena')continue;
  test(calle.nombre+' permite recorrer el tramo en ambos sentidos',()=>{
    const p=new Distrito(1,'avenida');
    [p.yo.z,p.yo.x]=calle.puntos[0];
    recorre(p,calle.puntos);
    recorre(p,[...calle.puntos].reverse());
    assert.ok(p.enCalle && p.oleada===0);
  });
}

test('al esquivar hacia el borde del pasaje el guerrero queda en la calzada',()=>{
  const c=red.calles.find(c=>c.radio===3)!;
  const i=Math.floor(c.puntos.length/2);
  const [z,x]=c.puntos[i], [z1,x1]=c.puntos[i+1];
  for(const sentido of [-1,1]){
    const p=new Distrito();
    p.yo.x=x;p.yo.z=z;
    const escala=sentido/Math.hypot(z1-z,x1-x);
    for(let k=0;k<240;k++){
      p.paso(dt,{mx:(z1-z)*escala,mz:(x-x1)*escala,correr:true,guardia:false,esquivar:k===15});
      assert.ok(calleSecundaria(p.yo.x,p.yo.z,.57));
    }
  }
});

test('nueve callejones tienen un fondo cerrado y una salida de vuelta',()=>{
  const nodos=red.calles.flatMap(c=>[c.a,c.b]);
  const fondos=red.calles.filter(c=>c.b!=='arena' && nodos.filter(n=>n===c.b).length===1);
  assert.equal(fondos.length,9);
  for(const c of fondos){
    const p=new Distrito(1,'avenida');
    const [z,x]=c.puntos.at(-1)!, [a,b]=c.puntos.at(-2)!;
    const d=Math.hypot(z-a,x-b);
    Object.assign(p.yo,{x,z});
    for(let i=0;i<160;i++){
      p.paso(dt,{mx:(x-b)/d,mz:(z-a)/d,correr:true,guardia:false,esquivar:i===10});
      assert.ok(calleSecundaria(p.yo.x,p.yo.z,.57));
    }
    assert.ok(Math.hypot(p.yo.x-x,p.yo.z-z)<=c.radio-.57);
    for(let i=0;i<90;i++)p.paso(dt,{mx:0,mz:0,correr:false,guardia:false});
    recorre(p,c.puntos.toReversed());
    assert.ok(p.enCalle);
  }
});

test('las seis plazas urbanas tienen el centro libre en las cuatro direcciones',()=>{
  assert.equal(red.plazas.length,6);
  for(const {nombre,z,x,radio} of red.plazas){
    assert.equal(ubicacion(x,z).nombre,nombre);
    for(const [dx,dz] of [[1,0],[-1,0],[0,1],[0,-1]]){
      const p=new Distrito(1,'avenida');
      const d=radio*.65;
      Object.assign(p.yo,{x:x-dx*d,z:z-dz*d});
      recorre(p,[[z,x],[z+dz*d,x+dx*d]]);
    }
  }
});

test('la ruta al coliseo requiere elegir calles y no se puede completar manteniendo D',()=>{
  const p=new Distrito(1,'avenida');
  assert.ok(ubicacion(p.yo.x,p.yo.z).metros>350);
  for(let i=0;i<120*60;i++)p.paso(dt,{mx:0,mz:-1,correr:true,guardia:false});
  assert.ok(p.enCalle && p.oleada===0);
});

test('las avenidas forman una red conectada con cruces y diagonales',()=>{
  const cruces=new Map<string,number>();
  let rectas=0,diagonales=0;
  for(const calle of red.calles){
    const [z,x]=calle.puntos[0], [a,b]=calle.puntos.at(-1)!;
    for(const k of [calle.a,calle.b])cruces.set(k,(cruces.get(k)??0)+1);
    assert.ok(Number.isFinite(ubicacion(x,z).metros),calle.nombre);
    if(Math.min(Math.abs(x-b),Math.abs(z-a))<.1)rectas++;
    else if(Math.min(Math.abs(x-b),Math.abs(z-a))>30)diagonales++;
  }
  assert.ok(rectas>red.calles.length*.75);
  assert.ok(diagonales>=2);
  assert.ok([...cruces.values()].filter(n=>n>=3).length>=20);
  assert.equal(cruces.get('central'),4);
});

test('cada vehículo con colisión existe en la misma posición en el GLB de juego',()=>{
  const datos=readFileSync(new URL('../../salida/web/ciudad.glb',import.meta.url));
  const {nodes,meshes,accessors}=JSON.parse(datos.toString('utf8',20,20+datos.readUInt32LE(12)));
  const modelos=nodes.filter((n:{name:string})=>n.name.startsWith('vehiculo_'));
  assert.equal(modelos.length,red.vehiculos.length);
  const celdas=new Set<number>();
  for(const modelo of modelos){
    const [x,,z]=modelo.translation;
    const u=Math.round(x)+32,v=Math.round(z)+32;
    assert.ok(u>=0 && u<256 && v>=0 && v<320,modelo.name);
    celdas.add(u+v*256);
    for(const {attributes} of meshes[modelo.mesh].primitives){
      const acabado=accessors[attributes._ACABADO];
      assert.equal(acabado?.type,'SCALAR',modelo.name);
      assert.equal(acabado.count,accessors[attributes.POSITION].count,modelo.name);
    }
  }
  assert.equal(celdas.size,modelos.length,'cada vehículo tiene su propia fila de reflejos');
  for(const v of red.vehiculos){
    assert.ok(modelos.some((n:{name:string,translation:number[]})=>n.name.startsWith('vehiculo_'+v.tipo)
      && Math.hypot(n.translation[0]-v.x,n.translation[2]-v.z)<.01),JSON.stringify(v));
  }
  assert.ok(!nodes.some((n:{name:string})=>n.name.startsWith('hito_')));
});

test('al correr hacia cada vehículo se conserva espacio para el guerrero',()=>{
  for(const v of red.vehiculos){
    const p=new Distrito(1,'avenida');
    const mx=v.dz,mz=-v.dx;
    Object.assign(p.yo,{x:v.x-mx*3,z:v.z-mz*3});
    for(let i=0;i<72;i++){
      p.paso(dt,{mx,mz,correr:true,guardia:false,esquivar:i===10});
      const margen=(v.x-p.yo.x)*mx+(v.z-p.yo.z)*mz-v.ancho/2;
      assert.ok(margen>=.45,v.tipo+' en '+v.x+', '+v.z);
    }
  }
});

test('los reflejos corresponden a escaparates exportados y cada ventanal conserva sus coordenadas',()=>{
  const datos=readFileSync(new URL('../../salida/web/ciudad.glb',import.meta.url));
  const {nodes,meshes,accessors}=JSON.parse(datos.toString('utf8',20,20+datos.readUInt32LE(12)));
  const asfalto=nodes.find((n:{name:string})=>n.name==='asfalto');
  const tramos=JSON.parse(asfalto.extras.vitrinas);
  const tiendas=meshes[nodes.find((n:{name:string})=>n.name==='tiendas').mesh].primitives[0];
  assert.equal(accessors[tiendas.indices].count,tramos.length*6);
  assert.deepEqual(new Set(tramos.map((t:number[])=>t[4])),new Set([0,1,2,3]));
  for(const [x,z,u,v] of tramos){
    assert.ok(Math.hypot(x-u,z-v)>.5);
    assert.ok(x>=-58 && x<=250 && z>=-27 && z<=282);
  }
  const familias=new Set<string>();
  for(const n of nodes){
    if(n.mesh===undefined)continue;
    for(const {attributes} of meshes[n.mesh].primitives){
      if(attributes._CRISTAL===undefined)continue;
      const cristal=accessors[attributes._CRISTAL];
      assert.equal(cristal.type,'VEC3',n.name);
      assert.equal(cristal.count,accessors[attributes.POSITION].count,n.name);
      familias.add(n.name.split('.')[0]);
    }
  }
  for(const nombre of ['casa_jardin','galeria_avenida','galeria_mercado','posada','herreria','comerciante']){
    assert.ok(familias.has('luz_'+nombre),nombre);
  }
});
