import * as THREE from 'three';
import type { Escenario } from './escena';
import { lluvia } from './lluvia';

type Lampara=[number,number,number,number,number];

// Difusión de luz en el aire. Se integra el haz a lo largo de la visual,
// desde la altura de la óptica hasta el suelo o la salida lateral del cono.
function haces(datos:Lampara[],tiempo:THREE.IUniform<number>,visibilidad:Float32Array){
  const m=new THREE.ShaderMaterial({
    uniforms:{tiempo,visibilidad:{value:visibilidad}}, side:THREE.BackSide,
    transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,
    vertexShader:`
      uniform float visibilidad[${visibilidad.length}];
      varying vec3 origen,fin; varying float visible;
      varying vec2 eje;
      void main(){
        visible=visibilidad[gl_InstanceID+1];
        origen=instanceMatrix[3].xyz;
        eje=instanceMatrix[0].xz;
        float bajo=.5-position.y;
        fin=origen+vec3(position.x,-bajo*(origen.y-.035),position.z);
        fin.xz+=eje*bajo*1.24;
        gl_Position=projectionMatrix*viewMatrix*vec4(fin,1.);
      }`,
    fragmentShader:`
      varying vec3 origen,fin; varying float visible;
      varying vec2 eje;
      uniform float tiempo;

      void main(){
        if(cameraPosition.y<0.)discard;
        vec3 r=normalize(fin-cameraPosition);
        float largo=length(fin-cameraPosition);
        float inicio=max(0.,largo-11.);
        if(r.y<-.001)inicio=max(inicio,(origen.y-cameraPosition.y)/r.y);
        float paso=max(0.,largo-inicio)/14.;
        float vapor=0.;
        for(int k=0;k<14;k++){
          vec3 q=cameraPosition+r*(inicio+(float(k)+.5)*paso)-origen;
          float h=max(0.,-q.y/origen.y);
          vec2 radial=q.xz-eje*1.24*h;
          float ancho=.34+h*4.42;
          float d=dot(radial,radial)/(ancho*ancho);
          float densidad=pow(max(0.,1.-d),2.4)/(.24+3.5*h);
          vapor+=densidad*(1.-smoothstep(.81,1.,h))*(.92+.08*sin(q.z*4.+tiempo*.63+q.y));
        }

        float a=min(.34,vapor*paso*.106)*visible*(1.-smoothstep(31.,65.,largo));
        gl_FragColor=vec4(1.,.724,.413,a);
      }`
  });
  const cono=new THREE.InstancedMesh(new THREE.CylinderGeometry(.34,4.76,1,32),m,datos.length);
  const matriz=new THREE.Matrix4();
  datos.forEach(([x,y,z,dx,dz],i)=>{
    matriz.makeRotationY(-Math.atan2(dz,dx)).setPosition(x,y,z);
    cono.setMatrixAt(i,matriz);
  });
  cono.frustumCulled=false;
  return cono;
}

// El pie, el arco y la lámpara se ocultan juntos. Proyectar sus segmentos
// perpendicularmente al rayo cámara-ronin y medir al punto más cercano.
export function iluminaFarolas(mundo:Escenario,datos:Lampara[],foco:THREE.Vector3,visibilidad:Float32Array){
  const {escena,ambiente}=mundo;
  escena.add(haces(datos,ambiente.u.tiempo,visibilidad));
  const postes=datos.map(([x,y,z,dx,dz])=>{
    const a=x-2.32*dx,b=z-2.32*dz;
    return [new THREE.Vector3(a,.12,b),new THREE.Vector3(a,5.89,b),
            new THREE.Vector3(x,5.89,z),new THREE.Vector3(x,y,z)];
  });
  const eje=new THREE.Vector3(),a=new THREE.Vector3(),v=new THREE.Vector3();
  escena.onBeforeRender=(_r,_s,camara)=>{
    if(camara!==mundo.camara)return;
    eje.copy(camara.position).sub(foco).normalize();
    for(let i=0;i<postes.length;i++){
      const puntos=postes[i];
      let d=10;
      for(let j=1;j<puntos.length;j++){
        a.copy(puntos[j-1]).sub(foco);
        v.copy(puntos[j]).sub(puntos[j-1]);
        const h=a.dot(eje),avance=v.dot(eje);
        if(Math.max(h,h+avance)<.18)continue;
        a.addScaledVector(eje,-h);
        v.addScaledVector(eje,-avance);
        // Recortar antes de proyectar para no ocultar la base que queda detrás.
        const desde=h<.18 ? (.18-h)/avance : 0;
        const hasta=h+avance<.18 ? (.18-h)/avance : 1;
        const t=THREE.MathUtils.clamp(-a.dot(v)/Math.max(.00001,v.lengthSq()),desde,hasta);
        d=Math.min(d,a.addScaledVector(v,t).length());
      }
      visibilidad[i+1]=THREE.MathUtils.smoothstep(d,1.21,1.91);
    }
  };
  // Seis focos se reparten las luminarias cercanas. Los dos más próximos
  // proyectan la sombra móvil del guerrero y de los objetos de la acera.
  const focos=Array.from({length:6},(_,i)=>{
    const luz=new THREE.SpotLight(0xffcc89,0,12,.81,.76,2);
    if(i<2){
      luz.castShadow=true;
      luz.shadow.mapSize.set(768,768);
      luz.shadow.camera.near=.6;
      luz.shadow.normalBias=.021;
      luz.shadow.bias=-.00027;
      luz.shadow.radius=2;
    }
    escena.add(luz,luz.target);
    return luz;
  });
  const fuentes=focos.map(()=>new THREE.Vector4());
  const ejes=focos.map(()=>new THREE.Vector2());
  escena.add(lluvia(ambiente.u.tiempo,fuentes,ejes));
  const orden=datos.map(([x,y,z,dx,dz])=>({x,y,z,dx,dz,d:0}));
  return (x:number,z:number)=>{
    for(const f of orden)f.d=Math.hypot(f.x-x,f.z-z);
    orden.sort((a,b)=>a.d-b.d);
    for(let i=0;i<focos.length;i++){
      const f=orden[i],l=focos[i];
      l.position.set(f.x,f.y,f.z);
      l.target.position.set(f.x+f.dx*1.24,0,f.z+f.dz*1.24);
      const potencia=1-THREE.MathUtils.smoothstep(f.d,18,30);
      l.intensity=365*potencia;
      fuentes[i].set(f.x,f.y,f.z,potencia);
      ejes[i].set(f.dx,f.dz);
    }
  };
}
