import * as THREE from 'three';
import { amuletos } from './encuentros';
import type { Distrito } from './distrito';

// Talismán de jade y cerco de latón. La luz queda dentro de la malla emisiva.
export function talismanes(escena:THREE.Scene){
  const jade=new THREE.MeshBasicMaterial({color:0xb9ff8d});
  const oro=new THREE.MeshBasicMaterial({color:0xffc96e});
  const piedra=new THREE.OctahedronGeometry(.38);
  const cerco=new THREE.TorusGeometry(.64,.032,6,32);
  const piezas=amuletos.map(a=>{
    const raiz=new THREE.Group();
    const aro=new THREE.Mesh(cerco,oro),gema=new THREE.Mesh(piedra,jade);
    gema.scale.y=1.6;
    const marca=aro.clone();
    marca.rotation.x=Math.PI/2;marca.scale.setScalar(2.1);marca.position.y=.04;
    raiz.position.set(a.x,0,a.z);raiz.add(aro,gema,marca);
    escena.add(raiz);
    return {a,raiz,aro,gema};
  });
  return (p:Distrito)=>{
    for(const {a,raiz,aro,gema} of piezas){
      raiz.visible=!p.recogidos.has(a.nombre);
      aro.rotation.set(-.65,Math.PI/2,0,'YXZ');
      gema.rotation.y=p.tiempo*1.8;
      aro.position.y=gema.position.y=1.46+.15*Math.sin(p.tiempo*3);
    }
  };
}
