import * as THREE from 'three';
import type { Ambiente } from './ambiente';

// UV del GLB, origen arriba. Las dos primeras filas son brotes y matas.
// La tercera contiene hojarasca, hiedra, flores y corteza. La cuarta, bambú, pasto y cerezo.
const brisa = /* glsl */`
  vec3 sitio=(modelMatrix*vec4(position,1.)).xyz;
  vec2 celda=floor(uv*4.);
  float punta=1.-fract(uv.y*4.);
  float fase=dot(sitio.xz,vec2(.41,.28));
  float rafaga=.68+.32*sin(tiempo*.87-fase*.65);
  float balanceo=.054*smoothstep(.25,6.,sitio.y)*sin(tiempo*1.63-fase);
  float flexible=celda.y<2. || (celda.y==2. && celda.x==1.) || (celda.y==3. && celda.x!=1.) ? punta*punta : 0.;
  float temblor=flexible*sin(tiempo*3.2+fase*3.7+sitio.y*2.);
  vec3 delta=vec3(balanceo+.048*temblor,.023*temblor,.43*balanceo+.017*temblor);
  // Pasar la ráfaga a espacio local. Las copias giradas comparten dirección de viento.
  mat3 ejes=mat3(modelMatrix);
  vec3 escala2=vec3(dot(ejes[0],ejes[0]),dot(ejes[1],ejes[1]),dot(ejes[2],ejes[2]));
  transformed+=(delta*ejes)/escala2*rafaga*viento*smoothstep(.024,.45,sitio.y);
`;

// Un par de materiales por entorno, compartido por todas las copias del vivero.
export function vegetacion(u:Ambiente['u'], distrito?:{luces:THREE.Texture; despeja:(m:THREE.Material)=>void}) {
  let hojas:THREE.MeshLambertMaterial, sombra:THREE.MeshDepthMaterial;
  return (o:THREE.Mesh)=>{
    const base=o.material as THREE.MeshStandardMaterial;
    if(base.name!=='Flora' || !base.map)return false;
    if(!hojas){
      base.map.anisotropy=4;
      const opciones={map:base.map,side:THREE.DoubleSide,alphaTest:base.alphaTest};
      hojas=new THREE.MeshLambertMaterial({...opciones,vertexColors:true});
      sombra=new THREE.MeshDepthMaterial({...opciones,depthPacking:THREE.RGBADepthPacking});
      for(const m of [hojas,sombra]){
        m.onBeforeCompile=s=>{
          s.uniforms.tiempo=u.tiempo;
          s.uniforms.viento=u.viento;
          s.vertexShader='uniform float tiempo,viento; varying vec3 jardin;\n'+s.vertexShader
            .replace('#include <begin_vertex>', '#include <begin_vertex>\n'+brisa+'\njardin=sitio;');
          if(m===sombra)return;
          if(distrito)s.uniforms.lucesFlora={value:distrito.luces};
          s.fragmentShader='varying vec3 jardin; uniform sampler2D lucesFlora;\n'+s.fragmentShader.replace('#include <opaque_fragment>',`
            float altura=smoothstep(.2,6.5,jardin.y);
            float brote=1.-fract(vMapUv.y*4.);
            vec2 casilla=floor(vMapUv*4.);
            float hoja=(casilla==vec2(3.,2.) || casilla==vec2(1.,3.)) ? 0. : 1.;
            // La luz difusa atraviesa las puntas. La madera conserva los surcos oscuros.
            vec3 ambiente=vec3(.065,.079,.118)*(.63+altura)*(.52+hoja*(.35+brote));
            ${distrito?`
              vec3 farol=texture2D(lucesFlora,(jardin.xz+vec2(64.,32.))/(vec2(textureSize(lucesFlora,0))*.125)).rgb;
              ambiente+=farol*(.88-.47*altura)*(.71+.43*hoja);
              vec3 reflejo=vec3(.026,.036,.059)*brote*brote*hoja*altura;
              outgoingLight=outgoingLight*.69+reflejo*diffuseColor.g;
            `:'ambiente*=.59;'}
            outgoingLight+=diffuseColor.rgb*ambiente;
            #include <opaque_fragment>`);
        };
      }
      distrito?.despeja(hojas);
    }
    o.material=hojas;
    o.customDepthMaterial=sombra;
    o.castShadow=o.receiveShadow=true;
    return true;
  };
}
