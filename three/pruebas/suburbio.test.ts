import {sendas} from '../src/combate/red-arrabal.ts';
import {guardias} from '../src/combate/encuentros.ts';
import barrio from '../src/combate/barrio.json' with {type:'json'};
import {test} from 'node:test';
import assert from 'node:assert/strict';
import {Distrito,centroCalle,calleSecundaria,anchoCalle,entradaCiudad,tramoSuburbio,distanciaCiudad} from '../src/combate/distrito.ts';
import {CamaraSenda,RUMBO} from '../src/combate/camara-senda.ts';

const dt=1/120;
const {lateral:calle,cruces}=barrio.suburbio;
test(calle.nombre+' permite rodear las dos manzanas y volver por los tres cruces',()=>{
  for(let i=1;i<cruces.length;i++){
    const p=new Distrito(), de=cruces[i], a=cruces[i-1];
    p.yo.z=de.z;p.yo.x=centroCalle(de.z);
    function ve(eje:'x'|'z',meta:number){
      const sentido=Math.sign(meta-p.yo[eje]);
      for(let k=0;k<1200 && (meta-p.yo[eje])*sentido>.05;k++){
        p.paso(dt,{mx:eje==='x'?sentido:0,mz:eje==='z'?sentido:0,correr:true,guardia:false});
        const {x,z}=p.yo;
        assert.ok(calleSecundaria(x,z,.57)||Math.abs(x-centroCalle(z))<=anchoCalle(z)-.57);
        assert.ok(p.enCalle && p.oleada===0);
      }
      assert.ok(Math.abs(meta-p.yo[eje])<.09,`Bloqueado en ${p.yo.x}, ${p.yo.z}`);
      for(let k=0;k<35;k++)p.paso(dt,{mx:0,mz:0,correr:false,guardia:false});
    }
    ve('x',calle.x);
    ve('z',a.z);
    ve('x',centroCalle(a.z));
    ve('z',de.z);
    assert.ok(Math.abs(p.yo.x-centroCalle(p.yo.z))<2);
  }
});

function recorre(p:Distrito,puntos:number[][],paz=false){
  let metros=0;
  for(const [z,x] of puntos){
    for(let k=0;k<2000;k++){
      const a=p.yo.x,b=p.yo.z,d=Math.hypot(x-a,z-b);
      if(d<.24)break;
      assert.ok(k<1999,`Bloqueado en ${a},${b} hacia ${x},${z}`);
      p.paso(dt,{mx:(x-a)/d,mz:(z-b)/d,correr:true,guardia:false});
      metros+=Math.hypot(p.yo.x-a,p.yo.z-b);
      assert.ok(p.enCalle && !p.oleada);
      if(paz)assert.equal(p.encuentro,undefined);
    }
  }
  return metros;
}

const puntos=(...ids:string[])=>ids.slice(1).flatMap((b,i)=>{
  const a=ids[i];
  return sendas.find(c=>c.a===a && c.b===b)!.puntos;
});
const salida=[[166,5],[155,8],[entradaCiudad,8]];
const pinos=[[620,9.5],[620,-18],[548,-18]];
const canal=puntos('ribera','canal','arces','umbral');

test('mantener D no elige ninguna ruta ni atraviesa el estanque',()=>{
  const p=new Distrito();
  const camara=new CamaraSenda(33), sitios=new Set<string>();
  for(let k=0;k<120*100;k++){
    p.paso(dt,{mx:-Math.cos(RUMBO),mz:Math.sin(RUMBO),correr:true,guardia:false});
    sitios.add(tramoSuburbio(p.yo.z,p.yo.x));
    assert.deepEqual(camara.paso(dt,false),{peso:1,radio:33,giro:0});
  }
  for(const s of [barrio.suburbio.templo,barrio.suburbio.herrero,barrio.suburbio.comerciante,...cruces])
    assert.ok(sitios.has(s.nombre));
  assert.ok(p.yo.z>=540 && p.yo.z<541 && !p.oleada && !p.recogidos.size);
});

test('al llegar al murete, W y S permiten salir por cualquiera de las dos bocas',()=>{
  for(const mx of [-1,1]){
    const p=new Distrito();
    for(let i=0;i<2400;i++)p.paso(dt,{...quieto,correr:true,mz:-1});
    for(let i=0;i<460;i++)p.paso(dt,{...quieto,correr:true,mx});
    assert.ok(Math.abs(p.yo.z-548)<2);
    assert.ok(mx*(p.yo.x-9.5)>20);
  }
});

for(const calle of sendas)test(calle.nombre+' conecta ambos extremos a pie en los dos sentidos',()=>{
  const p=new Distrito();
  [p.yo.z,p.yo.x]=calle.puntos[0];
  recorre(p,calle.puntos);
  recorre(p,calle.puntos.toReversed());
  assert.ok(p.yo.vida>0);
});

test('la ruta corta pasa por guardias y alcanza la puerta sin sumar el distrito',()=>{
  const p=new Distrito();
  const ruta=[...pinos,...puntos('pinos','linternas','pinar','ribera'),...canal,...salida];
  assert.ok(p.yo.z-entradaCiudad>=500);
  const metros=recorre(p,ruta);
  assert.ok(metros>500 && Math.abs(distanciaCiudad(670)-metros)<5);
  assert.equal(p.yo.vidaMax,140);
  assert.ok(p.aviso?.[0].includes('Guardias'));
  recorre(p,[[148,8],[134,8]]);
  assert.ok(calleSecundaria(p.yo.x,p.yo.z,.58));
  recorre(p,ruta.toReversed().concat([[670,9.5]]));
  assert.equal(p.yo.vidaMax,140);
});

for(const desvio of [['bambu','vado','isla'],['cedros','monte','te','loto','isla']]){
  test('las pagodas permiten evitar el combate por '+desvio.join(', '),()=>{
    const p=new Distrito();
    const ruta=[[620,9.5],[548,9.5],...puntos('santuario','pagodas',...desvio,'ribera'),...canal,...salida];
    const metros=recorre(p,ruta,true);
    assert.ok(metros>distanciaCiudad(670));
    assert.equal(p.aguanteMax,desvio.includes('monte')?125:100);
    assert.equal(p.yo.vidaMax,120);
    recorre(p,ruta.toReversed().concat([[670,9.5]]),true);
    assert.equal(p.aguanteMax,desvio.includes('monte')?125:100);
  });
}

const quieto={mx:0,mz:0,correr:false,guardia:false};
for(const g of guardias)test(g.nombre+' combate sin consumir oleadas y se puede vencer una vez',()=>{
  const p=new Distrito();
  Object.assign(p.yo,{x:g.x,z:g.z+6,vida:80});
  p.paso(dt,quieto);
  assert.equal(p.vivos().length,g.cantidad);
  p.paso(dt,{...quieto,especial:true});
  for(let i=0;i<840;i++)p.paso(dt,quieto);
  assert.ok(p.vencidos.has(g.nombre));
  assert.equal(p.yo.vida,g.tipo==='veterano'?120:80);
  assert.equal(p.espiritu,g.tipo==='veterano'?100:0);
  assert.equal(p.oleada,0);
  assert.equal(p.fase,'descanso');
  assert.equal(p.rivales.length,0);
  Object.assign(p.yo,{x:0,z:15});
  for(let k=0;k<180;k++)p.paso(dt,quieto);
  assert.equal(p.oleada,1);
});

test('huir del puente permite volver a intentarlo, caer termina la partida',()=>{
  const p=new Distrito();
  Object.assign(p.yo,{x:0,z:345});
  p.paso(dt,quieto);
  recorre(p,[[352,0],[363,-12],[376,-12]]);
  assert.ok(!p.vencidos.size && !p.rivales.length && !p.encuentro);
  recorre(p,[[363,-12],[352,0],[345,0]]);
  assert.equal(p.vivos().length,2);
  p.yo.vida=1;
  for(let k=0;k<2400;k++)p.paso(dt,quieto);
  assert.equal(p.fase,'derrota');
  assert.equal(p.recoge().filter(s=>s.tipo==='derrota').length,1);
});

test('los jardines de las plazas desvían al guerrero sin atravesar las piedras',()=>{
  for(const j of barrio.suburbio.jardines){
    const p=new Distrito();
    p.yo.z=j.z;
    p.yo.x=centroCalle(j.z);
    for(let i=0;i<180;i++){
      p.paso(dt,{mx:-1,mz:0,correr:true,guardia:false,esquivar:i===66});
      assert.ok(Math.hypot(p.yo.x-j.x,p.yo.z-j.z)>j.radio+.4);
    }
    assert.ok(p.yo.x<j.x+j.radio+1);
  }
});
