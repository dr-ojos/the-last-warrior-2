import datos from './arrabal.json' with {type:'json'};
import barrio from './barrio.json' with {type:'json'};
import { redVial } from './red-vial.ts';

const {lateral,cruces,templo,entrada,camino}=barrio.suburbio;
const nodos:Record<string,number[]>=datos.nodos;
export const patios=datos.patios.map(p=>({...p,z:nodos[p.id][0],x:nodos[p.id][1]}));
export const sendas=datos.sendas.map(({via,...c})=>({...c,puntos:[nodos[c.a],...via,nodos[c.b]]}));
export const ejePatio=nodos.santuario[1];
// También los tres pasajes del templo cuentan al calcular la distancia más corta.
const calles=[...sendas];
function unir(a:string,b:string,nombre:string,radio:number,...puntos:number[][]){
  calles.push({a,b,nombre,radio,puntos});
}
for(let i=0;i<cruces.length;i++){
  const {z,nombre,radio}=cruces[i];
  const a=i?'calle'+i:'santuario',b=i?'lateral'+i:'pinos';
  unir(a,b,nombre,radio,[z,ejePatio],[z,lateral.x]);
  if(i){
    const previo=cruces[i-1].z;
    unir(a,i===1?'santuario':'calle1','Calle de los jardines',4.5,[z,ejePatio],[previo,ejePatio]);
    unir(b,i===1?'pinos':'lateral1',lateral.nombre,lateral.radio,[z,lateral.x],[previo,lateral.x]);
  }
}
unir('templo','calle2',templo.nombre,4.5,[templo.z,ejePatio],[cruces.at(-1)!.z,ejePatio]);
unir('umbral','puerta','Camino de los arces',4.4,...camino.slice(0,3).reverse().map(([z,x])=>[z,x]),[entrada,8]);
export const redArrabal=redVial({calles,plazas:patios},'puerta');
