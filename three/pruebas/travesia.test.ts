import { test } from 'node:test';
import assert from 'node:assert/strict';
import { Partida, RADIO, type Orden } from '../src/combate/reglas.ts';
import { Travesia, tramo } from '../src/combate/travesia.ts';

const paso = (p:Partida, o:Partial<Orden>={}) => {
  p.paso(1/120,{mx:0,mz:0,correr:false,guardia:false,...o});
  return p.recoge();
};
function avanza(p:Travesia) {
  const dx=tramo(p.yo.z-4).x-p.yo.x;
  const d=Math.hypot(dx,4);
  paso(p,{mx:dx/d,mz:-4/d,correr:true});
}
test('el coliseo de prueba comienza directamente con las oleadas',()=>{
  const p=new Partida(1);
  for(let i=0;i<180;i++) paso(p);
  assert.equal(p.oleada,1);
  assert.equal(p.rivales[0].tipo,'recluta');
});
test('salto, voltereta y carrera respetan los pretiles y la puerta cerrada',()=>{
  const p=new Travesia(1);
  for(let i=0;i<480;i++) {
    paso(p,{mx:1,correr:true,saltar:i===160,esquivar:i===320});
    const {x,ancho}=tramo(p.yo.z);
    assert.ok(Math.abs(p.yo.x-x)<ancho);
  }
  for(let i=0;i<1800;i++) {
    avanza(p);
    assert.ok(p.yo.z>=82.5);
  }
  assert.equal(p.oleada,0);
  assert.equal(p.apertura,0);
  assert.equal(p.rivales.length,1);
});
test('recorrido desde el inicio, duelo real, reja y transición a la arena',()=>{
  const p=new Travesia(17);
  const etapas=new Set<string>();
  for(let i=0;i<120*90 && !p.oleada;i++){
    etapas.add(p.etapa);
    if(p.etapa==='duelo'){
      const r=p.rivales[0], x=r.x-p.yo.x,z=r.z-p.yo.z,d=Math.hypot(x,z);
      paso(p,{mx:d>1.55?x/d:0,mz:d>1.55?z/d:0,ligero:d<1.79 && i%15===0});
    }else if(p.etapa!=='arena') avanza(p);
    else paso(p);
  }
  assert.deepEqual([...etapas],['puente','duelo','puerta','arena']);
  assert.equal(p.apertura,1);
  assert.equal(p.oleada,1);
  assert.equal(p.rivales.length,1);
  assert.equal(p.rivales[0].tipo,'recluta');
  assert.equal(p.yo.vida,p.yo.vidaMax);
  assert.equal(p.bajas,0);
  assert.ok(Math.hypot(p.yo.x,p.yo.z)<=RADIO);
});

test('la vista alta admite zoom limitado y desciende una sola vez al entrar', async ()=>{
  const { CamaraSenda } = await import('../src/combate/camara-senda.ts');
  const vista=new CamaraSenda();
  assert.deepEqual(vista.paso(0,false),{peso:1,radio:24,giro:0});
  vista.acerca(-99999);
  assert.equal(vista.paso(5,false).radio,15);
  vista.acerca(99999);
  assert.equal(vista.paso(5,false).radio,34);
  assert.equal(vista.paso(.9,true).peso,.5);
  assert.equal(vista.paso(.9,true).peso,0);
  assert.equal(vista.paso(1,true).peso,0);
});

test('D avanza hacia el coliseo a la derecha y la llegada encuadra el centro',async ()=>{
  const { RUMBO, CamaraSenda } = await import('../src/combate/camara-senda.ts');
  const p=new Travesia();
  for(let i=0;i<120*8;i++) paso(p,{mx:-Math.cos(RUMBO),mz:Math.sin(RUMBO),correr:true});
  assert.equal(p.etapa,'duelo');
  const camara=new CamaraSenda();
  let direccion=RUMBO;
  for(let i=0;i<240;i++) direccion+=camara.paso(1/120,true,-7,14).giro;
  assert.ok(Math.abs(direccion-Math.atan2(7,-14))<1e-6);
});
