import * as THREE from 'three';
import { altoLuces, type neones } from './neones';

// Luz rebotada de los rótulos y los locales. Un metro por muestra y por
// piso de altura. Se interpola en 3D para que no se tiñan todas las plantas.
function luzVertical({letreros,emisores}:ReturnType<typeof neones>){
  const lado=320, alto=13, pixeles=new Uint8Array(lado*lado*alto*4);
  function fuente(x:number,y:number,z:number,r:number,g:number,b:number,radio:number,potencia:number){
    x+=64;z+=32;
    if(z<0||z>lado||x<0||x>lado||y>alto+radio)return;
    for(let j=Math.max(0,Math.floor(y-radio));j<Math.min(alto,y+radio);j++){
      for(let k=Math.max(0,Math.floor(z-radio));k<Math.min(lado,z+radio);k++){
        for(let i=Math.max(0,Math.floor(x-radio));i<Math.min(lado,x+radio);i++){
          const d=((x-i)**2+(z-k)**2+1.29*(y-j)**2)/radio**2;
          if(d>=1)continue;
          const p=4*(i+lado*(k+j*lado)), luz=potencia*(1-d)**3;
          pixeles[p]=Math.min(255,pixeles[p]+r*luz);
          pixeles[p+1]=Math.min(255,pixeles[p+1]+g*luz);
          pixeles[p+2]=Math.min(255,pixeles[p+2]+b*luz);
        }
      }
    }
  }
  for(const [x,y,z,r,g,b,d] of emisores)fuente(x,y,z,r,g,b,Math.min(6,d*1.26),d===7?97:63);
  for(const [x,y,z,a,w,h,,r,g,b] of letreros){
    const n=Math.ceil(Math.max(w,h));
    for(let i=0;i<n;i++){
      const t=(i+.5)/n-.5;
      const u=w>h?t*w:0;
      fuente(x+Math.cos(a)*u,y+(h>w?t*h:0),z-Math.sin(a)*u,r,g,b,2.52,57);
    }
  }
  const t=new THREE.Data3DTexture(pixeles,lado,lado,alto);
  t.minFilter=t.magFilter=THREE.LinearFilter;
  t.needsUpdate=true;
  return t;
}

export function revestimientos(calle:ReturnType<typeof neones>,atlas:THREE.Texture,grano:THREE.Texture){
  const volumen=luzVertical(calle);
  const m=new THREE.MeshStandardMaterial({vertexColors:true,roughness:.57});
  m.onBeforeCompile=s=>{
    Object.assign(s.uniforms,{volumen:{value:volumen},atlas:{value:atlas},grano:{value:grano},
      luzIndirecta:{value:calle.luces}});
    s.vertexShader='varying vec3 paredMundo;\n'+s.vertexShader.replace('#include <begin_vertex>',`
      #include <begin_vertex>
      paredMundo=(modelMatrix*vec4(position,1.)).xyz;`);
    s.fragmentShader=`
      varying vec3 paredMundo;
      uniform highp sampler3D volumen;
      uniform sampler2D grano,atlas,luzIndirecta;
      vec3 panelUV(vec2 p,vec2 sector){
        return textureGrad(atlas,sector+.005+.49*fract(p),.49*dFdx(p),.49*dFdy(p)).rgb;
      }
    `+s.fragmentShader.replace('#include <roughnessmap_fragment>',`
      vec3 P=paredMundo;
      vec3 N=inverseTransformDirection(normalize(vNormal),viewMatrix);
      vec3 absN=abs(N);
      bool madera=diffuseColor.r>diffuseColor.b*1.27 && diffuseColor.g<diffuseColor.r*.82;
      bool piedra=diffuseColor.r>.146 && !madera && diffuseColor.b<diffuseColor.r*1.4;
      bool teja=absN.y>.68 && P.y>2.2 && diffuseColor.b>1.53*diffuseColor.r;
      vec2 st=absN.y>.68?P.xz:vec2(absN.z>absN.x?P.x:P.z,P.y);
      float offset=fract(dot(floor(P*absN+.32),vec3(.327,.17,.715)));
      vec2 coord=st*vec2(.314,.288)+offset;
      vec3 gr=texture2D(grano,st*.318+offset).rgb;
      float escurrido=texture2D(grano,st*vec2(1.32,.083)).g;
      vec2 celda=teja?vec2(.5):madera?vec2(0.,.5):piedra?vec2(0.):vec2(.5,0.);
      vec3 trama=panelUV(coord+(gr.rg-.5)*.009,celda);
      vec2 baldosa=st*vec2(1.12,1.76)+offset;
      baldosa.x+=floor(baldosa.y)*.5;
      vec2 canto=abs(fract(baldosa)-.5);
      float junta=smoothstep(.473,.497,max(canto.x,canto.y));
      float tablas=smoothstep(.452,.495,abs(fract(st.x*5.23+offset)-.5));
      float relieve=dot(trama,vec3(.31,.5,.19))-.083*(piedra?junta:madera?tablas:0.);
      float mojado=smoothstep(.31,.72,.53*escurrido+.47*gr.b+.21*max(N.y,0.));
      float roughnessFactor=clamp((madera?.68:piedra?.81:.53)+.25*relieve-.32*mojado,.26,.93);
    `).replace('#include <normal_fragment_maps>',`
      #include <normal_fragment_maps>
      vec3 dx=dFdx(-vViewPosition),dy=dFdy(-vViewPosition);
      vec3 ax=cross(dy,normal),ay=cross(normal,dx);
      float det=dot(dx,ax);
      vec3 pendiente=dFdx(relieve)*ax+dFdy(relieve)*ay;
      normal=normalize(normal-sign(det)*pendiente*.009/max(abs(det),.000004));
    `).replace('#include <opaque_fragment>',`
      vec3 eco=texture(volumen,(P.xzy+vec3(64.5,32.5,.5))/vec3(320.,320.,13.)).rgb;
      eco*=1.-smoothstep(10.,13.,P.y);
      vec3 suelo=texture2D(luzIndirecta,(P.xz+vec2(64.,32.))/vec2(320.,${altoLuces}.)).rgb;
      if(P.z>282.)eco=suelo*vec3(1.,.81,.63)*(1.-smoothstep(2.,7.,P.y));
      float altura=mod(P.y,3.18);
      float alero=(1.-smoothstep(.08,.74,abs(altura-2.69)))*(1.-absN.y);
      float desgaste=smoothstep(.35,.61,escurrido)*(1.-smoothstep(.21,1.18,P.y));
      float ao=(1.-.42*alero)*(.52+.48*smoothstep(.025,.51,P.y))*(.67+.33*smoothstep(-.72,.18,N.y));
      float granoFino=.73+.36*gr.g+.22*escurrido;
      vec3 textura=clamp(.29+trama*3.39,.27,2.03)*granoFino;
      textura*=1.-(madera?.31*tablas:piedra?.37*junta:0.)-.26*desgaste;
      vec3 rebote=diffuseColor.rgb*(.053+.91*eco+.28*suelo*(1.-smoothstep(1.,7.,P.y)));
      vec3 reflejo=reflect(normalize(P-cameraPosition),inverseTransformDirection(normal,viewMatrix));
      vec3 brillo=suelo*.27+eco*.52+vec3(.049,.076,.129)*smoothstep(-.12,.84,reflejo.y);
      float borde=pow(1.-clamp(dot(normal,normalize(vViewPosition)),0.,1.),3.);
      float barniz=(madera?.29:piedra?.23:.58)*(.42+mojado)*(.24+borde);
      outgoingLight=((outgoingLight*.48+rebote)*textura+brillo*barniz)*ao;
      #include <opaque_fragment>`);
  };
  return m;
}
