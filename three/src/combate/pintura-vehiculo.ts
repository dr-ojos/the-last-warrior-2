import * as THREE from 'three';
import red from './calles.json';
import { altoLuces, type neones } from './neones';

type Entorno=ReturnType<typeof neones>;
const carteles=8, focos=6, ancho=256, alto=320;

// Un texel por metro identifica la fila de cada vehículo estacionado. Las
// mallas enlazadas comparten geometría, material y tabla de luces. Sólo se
// seleccionan los vecinos al cargar la ciudad.
function entornoLocal({letreros,emisores,filas,lado,tamano,celdas}:Entorno){
  const datos=new Float32Array(4*ancho*(alto+red.vehiculos.length));
  for(const [i,v] of red.vehiculos.entries()){
    const fila=alto+i;
    datos[4*(Math.round(v.x)+32+ancho*(Math.round(v.z)+32))]=fila;
    const distancia=([x,y,z]:[number,number,number,...unknown[]])=>(x-v.x)**2+(y-1)**2+(z-v.z)**2;
    const visibles=letreros.map((p,j)=>{
      const [x,,z,a,w,h]=p;
      const frontal=Math.sin(a)*(v.x-x)+Math.cos(a)*(v.z-z);
      return {p,j,peso:frontal>0?Math.sqrt(w*h)/(1+distancia(p)):0};
    }).filter(r=>r.peso>0).sort((a,b)=>b.peso-a.peso);
    for(const [k,{p,j}] of visibles.slice(0,carteles).entries()){
      const [x,y,z,a,w,h,,r,g,b]=p;
      datos.set([x,y,z,Math.sin(a),Math.cos(a),w,h,(celdas[j]%filas+.5)*lado/tamano,
                 r,g,b,1-(Math.floor(celdas[j]/filas)+.5)*lado/tamano],4*(fila*ancho+k*3));
    }
    const luces=emisores.map(p=>({p,peso:p[6]**2/(1+distancia(p))}))
      .sort((a,b)=>b.peso-a.peso);
    for(const [k,{p}] of luces.slice(0,focos).entries()){
      datos.set([...p,0],4*(fila*ancho+carteles*3+k*2));
    }
  }
  const tabla=new THREE.DataTexture(datos,ancho,alto+red.vehiculos.length,THREE.RGBAFormat,THREE.FloatType);
  tabla.needsUpdate=true;
  return tabla;
}

export function carroceria(entorno:Entorno,grano:THREE.Texture){
  const tabla=entornoLocal(entorno);
  const m=new THREE.MeshStandardMaterial({vertexColors:true});
  m.onBeforeCompile=s=>{
    Object.assign(s.uniforms,{tabla:{value:tabla},indirecta:{value:entorno.luces},
      rotulosCalle:{value:entorno.rotulos.map},grano:{value:grano}});
    const atributos=`
      uniform highp sampler2D tabla;
      varying vec3 panel;
      flat varying int filaAuto;
      varying float superficie;
    `;
    s.vertexShader=atributos+'attribute float _acabado;\n'+s.vertexShader.replace('#include <begin_vertex>',`
      #include <begin_vertex>
      panel=(modelMatrix*vec4(position,1.)).xyz;
      superficie=_acabado;
      filaAuto=int(texelFetch(tabla,ivec2(floor(modelMatrix[3].xz+32.5)),0).r);`);
    s.fragmentShader=atributos+`
      uniform sampler2D rotulosCalle,indirecta,grano;
      vec4 dato(int col){return texelFetch(tabla,ivec2(col,filaAuto),0);}
      float azar(vec2 p){
        vec3 q=fract(p.xyx*vec3(.1031,.103,.0973));
        q+=dot(q,q.yzx+33.33);
        return fract((q.x+q.y)*q.z);
      }
      // El rayo se cruza con el plano real del rótulo. La fuente es el
      // mismo atlas que dibuja los caracteres en la fachada.
      vec3 anuncios(vec3 r,float aspereza){
        vec3 total=vec3(0.);
        for(int i=0;i<${carteles};i++){
          vec4 centro=dato(i*3), base=dato(i*3+1), tinta=dato(i*3+2);
          vec2 frente=vec2(centro.w,base.x);
          float den=dot(r.xz,frente);
          if(den>-.02)continue;
          vec3 delta=panel-centro.xyz;
          float t=-dot(delta.xz,frente)/den;
          if(t<=0. || t>28.)continue;
          vec3 q=delta+r*t;
          vec2 uv=vec2(dot(q.xz,vec2(frente.y,-frente.x)),q.y)/base.yz;
          vec2 d=max(abs(uv)-.49,0.)*base.yz;
          float blur=.14+t*aspereza*.32;
          float halo=exp(-dot(d,d)/(blur*blur));
          float vis=1.-smoothstep(11.,28.,t);
          total+=tinta.rgb*halo*vis*.29;
          if(max(abs(uv.x),abs(uv.y))<.5){
            vec2 coord=vec2(base.w,tinta.w)+uv*${((entorno.lado-4)/entorno.tamano).toFixed(8)};
            total+=textureLod(rotulosCalle,coord,clamp(aspereza*5.+t*.065,0.,2.5)).rgb*vis*2.2*(1.-smoothstep(.463,.5,max(abs(uv.x),abs(uv.y))));
          }
        }
        return total;
      }
      // Zonas de cielo, ventanas altas y asfalto fuera de la imagen.
      vec3 fondoNocturno(vec3 r,vec3 luz){
        vec2 uv=vec2(atan(r.z,r.x)*10.186,r.y*16.);
        float tramo=uv.x/5.;
        float cima=.4+.46*mix(azar(vec2(floor(tramo),7.)),azar(vec2(floor(tramo)+1.,7.)),smoothstep(.41,.59,fract(tramo)));
        vec2 ventana=abs(fract(uv)-.5);
        float hueco=(1.-smoothstep(.27,.39,ventana.x))*(1.-smoothstep(.21,.31,ventana.y));
        float encendido=smoothstep(.75,.93,azar(floor(uv)));
        vec3 pared=vec3(.018,.025,.054)+vec3(.19,.27,.43)*hueco*encendido;
        vec3 cielo=vec3(.143,.218,.39)*(.95-.53*r.y);
        vec3 alto=mix(pared,cielo,smoothstep(cima-.09,cima+.09,r.y));
        return mix(.34*luz+vec3(.017,.019,.033),alto,smoothstep(-.23,.05,r.y));
      }
    `+s.fragmentShader.replace('#include <roughnessmap_fragment>',`
      bool vidrio=abs(superficie-1.)<.45;
      bool cromo=abs(superficie-2.)<.45;
      bool goma=superficie>2.5;
      vec3 eje=normalize(vNormal);
      vec3 nw=abs(inverseTransformDirection(eje,viewMatrix));
      vec2 st=nw.y>.68?panel.xz:vec2(nw.z>nw.x?panel.x:panel.z,panel.y);
      vec3 poro=texture2D(grano,st*1.73).rgb;
      float escurrido=texture2D(grano,st*vec2(2.13,.22)).r;
      float barro=(1.-smoothstep(.11,.57,panel.y))*(.19+.52*poro.g);
      float roughnessFactor=(goma?.65:vidrio?.088:cromo?.164:.217)+barro*.3+.069*(poro.r-.5);
      diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.079,.057,.048),barro*.6);
      float huella=texture2D(grano,st*vec2(.41,2.2)).g;
      diffuseColor.rgb*=.82+.27*poro.b+.21*(escurrido-.5)+.18*(huella-.5);
      if(vidrio)diffuseColor.rgb*=.55;
    `).replace('#include <metalnessmap_fragment>',`
      float metalnessFactor=cromo?.72:goma?.025:vidrio?.08:.31;
    `).replace('#include <normal_fragment_maps>',`
      #include <normal_fragment_maps>
      // Gotas adheridas. El relieve desaparece al ocupar menos de un píxel.
      vec2 celda=st*97.;
      float cerca=1.-smoothstep(.21,1.03,length(fwidth(celda)));
      vec2 id=floor(celda);
      vec2 offset=vec2(azar(id),azar(id+31.));
      vec2 gota=fract(celda)-.5-(offset-.5)*.63;
      gota.y*=.69+.31*nw.y;
      float diametro=.009+.056*offset.y;
      float agua=(1.-smoothstep(.25*diametro,diametro,dot(gota,gota)))*cerca*step(.69,offset.x);
      if(goma)agua*=.18;
      vec2 relieve=gota*agua*1.45+(poro.xy-.5)*.014;
      vec3 desv=nw.y>.68?vec3(relieve.x,0.,relieve.y):nw.z>nw.x?vec3(relieve,0.):vec3(0.,relieve.yx);
      normal=normalize(normal+mat3(viewMatrix)*desv);
    `).replace('#include <opaque_fragment>',`
      vec3 n=inverseTransformDirection(normal,viewMatrix);
      vec3 r=reflect(normalize(panel-cameraPosition),n);
      float f=pow(1.-clamp(dot(normal,normalize(vViewPosition)),0.,1.),3.);
      vec3 luz=texture2D(indirecta,(panel.xz+vec2(64.,32.))/vec2(320.,${altoLuces.toFixed(1)})).rgb;
      vec3 entorno=fondoNocturno(r,luz);
      if(!goma)entorno+=anuncios(r,roughnessFactor);
      vec3 rebote=vec3(0.);
      for(int i=0;i<${focos};i++){
        vec4 origen=dato(${carteles*3}+i*2), colorLuz=dato(${carteles*3+1}+i*2);
        vec3 d=origen.xyz-panel;
        float att=colorLuz.z*colorLuz.z/(1.+dot(d,d));
        vec3 L=normalize(d);
        float nl=max(0.,dot(n,L));
        vec3 fuente=vec3(origen.w,colorLuz.xy)*min(att,1.6);
        rebote+=fuente*nl*.173;
        vec3 e=r-L;
        e.y*=colorLuz.z==7.?1.25:.52;
        float p=dot(e,e)/(.004+.19*roughnessFactor*roughnessFactor);
        entorno+=fuente*nl*(3.4*exp(-p)+.31*exp(-.085*p));
      }
      float intensidad=vidrio?.45:cromo?.39:goma?.009:.155;
      intensidad+=(goma?.035:.55)*f;
      if(vidrio)intensidad*=.65+.35*smoothstep(-.13,.18,r.y);
      float oclusion=mix(.19,1.,smoothstep(.01,.55,panel.y))*(1.-barro*.6);
      vec3 base=outgoingLight*(vidrio?.29:.68)+diffuseColor.rgb*(rebote+.17*luz+vec3(.024,.031,.048));
      outgoingLight=(base+entorno*intensidad*(.80+.3*escurrido+.17*(poro.b-.5))+agua*.025*(luz+.24))*oclusion;
      #include <opaque_fragment>`);
  };
  return m;
}
