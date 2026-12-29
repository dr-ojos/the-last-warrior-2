import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { Reflector } from 'three/addons/objects/Reflector.js';
import distrito from '../../../salida/web/ciudad.glb?url';
import { cielo, piedra, ruido } from './ocaso';
import { iluminaFarolas } from './farolas';
import { ondasLluvia, pinturaVial, salpicaduras, vapor } from './lluvia';
import { CAPA_AIRE } from './impetu';
import { vegetacion } from './flora';
import { revestimientos } from './revestimientos';
import { ventanales } from './ventanales';
import { carroceria } from './pintura-vehiculo';
import { altoLuces, neones } from './neones';
import { Losas } from './losas';
import type { Escenario } from './escena';
import barrio from './barrio.json';
import red from './calles.json';
import { centroCalle } from './distrito';
import { patios, sendas } from './red-arrabal';

// La máscara se dibuja una vez. R = piedra, G = madera y B = patio.
// La unión de los segmentos tiene los mismos radios que las colisiones.
function sueloArrabal(){
  const plano=document.createElement('canvas');
  plano.width=288*6;plano.height=384*6;
  const c=plano.getContext('2d')!;
  c.scale(6,6);c.translate(64,-176);
  c.lineCap=c.lineJoin='round';
  for(const calle of sendas){
    c.strokeStyle=/Puente|Pasarela/.test(calle.nombre)?'#ffff00':'#ff0000';
    c.lineWidth=2*(calle.radio+.47);
    c.beginPath();
    for(const [z,x] of calle.puntos)c.lineTo(x,z);
    c.stroke();
  }
  for(const {x,z,radio} of patios){
    c.fillStyle='#ff00ff';c.beginPath();c.arc(x,z,radio+.47,0,Math.PI*2);c.fill();
  }
  const textura=new THREE.CanvasTexture(plano);
  textura.flipY=false;
  return textura;
}

// Retirar solo la parte de los aleros, cables o puerta que tapa al jugador.
// La cámara virtual del asfalto conserva la arquitectura completa.
function despejar(m:THREE.Material,foco:THREE.Vector3,visibilidad:Float32Array) {
  const previo=m.onBeforeCompile;
  m.customProgramCacheKey=()=>previo.toString()+'-vista-distrito';
  m.onBeforeCompile=(s,r)=>{
    previo.call(m,s,r);
    s.uniforms.foco={value:foco};
    s.uniforms.visibilidad={value:visibilidad};
    s.vertexShader='attribute float _farola; varying float poste; varying vec3 obstaculo;\n'+s.vertexShader.replace('#include <begin_vertex>',`
      #include <begin_vertex>
      poste=_farola;
      obstaculo=(modelMatrix*vec4(position,1.)).xyz;`);
    s.fragmentShader=`uniform float visibilidad[${visibilidad.length}];varying float poste; varying vec3 obstaculo; uniform vec3 foco;\n`+s.fragmentShader.replace('#include <clipping_planes_fragment>',`
      #include <clipping_planes_fragment>
      if(cameraPosition.y>0. && poste>.5){
        float opacidad=visibilidad[int(poste+.5)];
        if(opacidad<=fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.06711,.00584)))))discard;
      }else if(cameraPosition.y>0. && obstaculo.y>.22){
        vec3 eje=normalize(cameraPosition-foco);
        vec3 delta=obstaculo-foco;
        float h=dot(eje,delta);
        float d=length(delta-h*eje);
        if(h>.34 && d<2.45){
          float ruidoPunto=fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.06711,.00584))));
          if(ruidoPunto>smoothstep(1.4,2.45,d))discard;
        }
      }`);
  };
}

// Una sola opacidad por vehículo, incluida la malla de sus pilotos. La
// proyección de los pies hacia la cámara cubre también el borde del techo.
function despejarVehiculo(material:THREE.Material,foco:THREE.Vector3){
  const previo=material.onBeforeCompile;
  material.customProgramCacheKey=()=>previo.toString()+'-vehiculo';
  material.onBeforeCompile=(s,r)=>{
    previo.call(material,s,r);
    s.uniforms.foco={value:foco};
    s.vertexShader='attribute vec2 semiejes; uniform vec3 foco; varying float opacidadAuto;\n'+s.vertexShader.replace('#include <begin_vertex>',`
      #include <begin_vertex>
      vec2 haciaCamara=normalize(cameraPosition.xz-foco.xz);
      vec2 punto=foco.xz+1.13*haciaCamara-modelMatrix[3].xz;
      vec2 local=vec2(dot(punto,modelMatrix[0].xz),dot(punto,modelMatrix[2].xz));
      float distancia=length(max(abs(local)-semiejes,vec2(0.)));
      opacidadAuto=cameraPosition.y<0.?1.:smoothstep(.76,1.53,distancia);`);
    s.fragmentShader='varying float opacidadAuto;\n'+s.fragmentShader.replace('#include <clipping_planes_fragment>',`
      #include <clipping_planes_fragment>
      if(opacidadAuto<=fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.06711,.00584)))))discard;`);
  };
}

const entorno=`
  uniform sampler2D luces,veta,grano,atlas;
  vec3 detalle(vec2 uv,vec2 sector){
    return textureGrad(atlas,sector+.006+.488*fract(uv),dFdx(uv)*.488,dFdy(uv)*.488).rgb;
  }
  varying vec3 lugar;
  vec3 irradiancia(vec2 p){return texture2D(luces,(p+vec2(64.,32.))/vec2(320.,${altoLuces.toFixed(1)})).rgb;}
`;

function asfalto(mundo:Escenario,luces:THREE.Texture,grano:THREE.Texture,atlas:THREE.Texture,farolas:number[][]) {
  const fondo=barrio.suburbio.camino.at(-1)![0]+24;
  const espejo=new Reflector(new THREE.PlaneGeometry(320,fondo+50),{textureWidth:960,textureHeight:540,multisample:0});
  // Reflector clona las capas de la cámara principal. Reflejar también las
  // gotas dibuja una segunda lluvia que asciende desde el pavimento.
  espejo.getReflectionCamera(mundo.camara).layers.disable(CAPA_AIRE);
  espejo.rotation.x=-Math.PI/2;espejo.position.set(96,0,(fondo-50)/2);
  espejo.renderOrder=-1;espejo.receiveShadow=true;
  const {textureMatrix,tDiffuse}=(espejo.material as THREE.ShaderMaterial).uniforms;
  const m=new THREE.MeshStandardMaterial({color:0x555869,roughness:.78});
  m.onBeforeCompile=s=>{
    Object.assign(s.uniforms,{...mundo.ambiente.u,luces:{value:luces},grano:{value:grano},atlas:{value:atlas},veta:{value:ruido},textureMatrix,tDiffuse,vial:{value:pinturaVial(farolas)},arrabal:{value:sueloArrabal()}});
    s.vertexShader='varying vec3 lugar; varying vec4 espejoUV; uniform mat4 textureMatrix;\n'+s.vertexShader.replace('#include <begin_vertex>',`
      #include <begin_vertex>
      lugar=(modelMatrix*vec4(position,1.)).xyz;
      espejoUV=textureMatrix*vec4(position,1.);`);
    s.fragmentShader=entorno+`
      varying vec4 espejoUV;
      uniform sampler2D tDiffuse,humedad,marcas,vial,arrabal;
      uniform vec4 ondas[8],heridas[4];
      uniform vec3 brillos[4];
      uniform float tiempo;
      uniform bool hayGrietas;
      ${ondasLluvia}
      float trazo(float d,float ancho){
        float aa=max(.004,fwidth(d)*.66);
        return 1.-smoothstep(ancho-aa,ancho+aa,abs(d));
      }
    `+s.fragmentShader.replace('#include <opaque_fragment>',`
      vec2 p=lugar.xz;
      vec4 fino=texture2D(veta,p*.163);
      vec4 veta2=texture2D(veta,p.yx*.071+.53);
      vec3 roca=texture2D(grano,p*.129).rgb;
      vec3 brea=detalle(p.yx*.117,vec2(0.));
      vec3 parche=detalle(p*.066+veta2.rg*.001,vec2(0.));
      float mezcla=smoothstep(.24,.62,roca.g);
      float relieve=mix(brea.g,parche.g,mezcla);
      float poro=clamp(.54+1.57*(roca.g-.47)+1.94*(relieve-.31)+.73*(fino.b-.5),.07,1.35);
      float radio=length(p);
      float rotura=hayGrietas && radio<21.?texture2D(marcas,.5+p/42.).r:0.;
      float grieta=max(rotura,max(fino.a,veta2.a*.94));
      float charco=smoothstep(.16,.87,texture2D(humedad,fract(.5+p/42.)).r+.38*(.5-poro));
      float desgaste=smoothstep(.23,.63,poro+.48*(veta2.b-.5));
      vec3 luz=irradiancia(p);
      vec3 color=(totalDiffuse*.19+totalSpecular*.13+.002+luz*.046)*(.24+1.19*poro);
      color+=pow(max(0.,relieve-.23),1.5)*vec3(.054,.063,.071);
      vec4 pintura=texture2D(vial,(p+vec2(32.,8.))/vec2(256.,296.));
      float contacto=pintura.a*(1.-step(.06,max(max(pintura.r,pintura.g),pintura.b)));
      color+=pow(pintura.rgb,vec3(1.8))*pintura.a*(.07+.49*desgaste+.15*luz);
      if(p.y>147. && (p.x<34. || p.y>284.)){
        // Losas de granito con juntas a matajunta y cantos desgastados.
        vec2 piedra=p+fino.rg*.026+veta2.rg*.051;
        piedra.y+=.78*mod(floor(piedra.x/.88),2.);
        vec2 baldosa=piedra/vec2(.88,1.56);
        vec2 canto=abs(fract(baldosa)-.5)*vec2(.88,1.56);
        float junta=min(.44-canto.x,.78-canto.y);
        float tono=.61+.39*fract(sin(dot(floor(baldosa),vec2(53.8,17.41)))*381.4);
        float borde=.38+.62*smoothstep(.004,.035,junta);
        vec3 losa=(vec3(.026,.033,.057)+totalDiffuse*.18+luz*.083)*tono*borde*(.5+poro);
        // Más allá de los pretiles el empedrado da paso al agua del jardín.
        vec2 via=vec2(8.,7.);
        ${barrio.suburbio.camino.map(([b,u,w],i)=>{
          const a=(barrio.suburbio.camino[i-1]??barrio.via.at(-1)!)[0];
          return `via=mix(via,vec2(${u.toFixed(2)},${w.toFixed(2)}),clamp((p.y-${a.toFixed(2)})/${(b-a).toFixed(2)},0.,1.));`;
        }).join('\n')}
        vec3 senda=texture2D(arrabal,(p+vec2(64.,-176.))/vec2(288.,384.)).rgb;
        if(senda.g>.5){
          float vetaMadera=detalle(vec2(p.x*.16,p.y*.48),vec2(0.,.5)).g;
          losa=(vec3(.079,.028,.017)+luz*.091)*(.3+vetaMadera*2.5)*(.45+.55*smoothstep(.0,.06,fract(p.y*3.)));
        }
        bool estanque=(p.y<${(barrio.suburbio.cruces[0].z-barrio.suburbio.cruces[0].plaza).toFixed(1)} && abs(p.x-via.x)>via.y+.48)
          || (p.y>${(barrio.suburbio.cruces.at(-1)!.z+9).toFixed(1)} && (p.x>via.x+via.y+.48 || p.x< -6.5))
          || p.y>${(fondo-23).toFixed(1)};
        if(p.y>180. && p.y<540.)estanque=senda.r<.5;
        if(p.y>=540. && p.y<555. && p.x>14.5)estanque=senda.r<.5;
        if(senda.b>.5){
          vec2 q=abs(fract(p*.5)-.5);
          losa+=vec3(.064,.036,.012)*step(.465,max(q.x,q.y));
        }
        if(estanque){
          losa=vec3(.007,.024,.042)*(.37+poro);
          charco=.94;
        }
        // Bandas de piedra clara y adoquines pequeños en las plazoletas.
        ${barrio.suburbio.cruces.filter(c=>c.plaza).map(c=>`{
          vec2 q=abs(p-vec2(3.,${c.z.toFixed(1)}));
          float d=max(q.x,q.y);
          if(d<7.8){
            vec2 pieza=abs(fract(p*.5*vec2(3.,4.))-.5);
            losa*=.55+.43*smoothstep(.0,.05,.5-max(pieza.x,pieza.y));
            losa+=vec3(.089,.071,.047)*(trazo(d-7.42,.16)+trazo(d-7.08,.064))*desgaste;
          }
        }`).join('\n')}
        // Medallón de latón incrustado en el patio del templo.
        vec2 patio=p-vec2(${centroCalle(barrio.suburbio.templo.z).toFixed(2)},${barrio.suburbio.templo.z.toFixed(2)});
        float r=length(patio);
        if(r<3.6){
          float fase=atan(patio.y,patio.x)*12.;
          float petalo=trazo(r-2.57-.45*cos(fase),.029)*step(2.12,r);
          float aro=trazo(r-3.29,.046)+trazo(r-3.13,.019)+trazo(r-2.04,.034);
          float luna=(1.-smoothstep(1.61,1.64,r))*smoothstep(1.43,1.46,length(patio-vec2(-.4,.32)));
          losa+=vec3(.34,.166,.042)*(aro+petalo+.54*luna)*(.31+.69*desgaste);
        }
        color=mix(color,losa,smoothstep(147.,151.,p.y));
      }
      if(radio<19.){
        float a=atan(p.y,p.x);
        float anillo=trazo(radio-16.,.052)+trazo(radio-15.68,.018);
        float radios=trazo(fract(a*15.27887+.5)-.5,.11)*trazo(radio-15.4,.17);
        float junta=trazo(mod(radio+.8,1.6)-.8,.012);
        junta=max(junta,trazo(fract(a*7.63944+.5*floor(radio/1.6)+.5)-.5,.006));
        color*=1.-.59*junta;
        color+=vec3(.67,.042,.012)*(anillo+radios)*(.41+.59*desgaste);
      }
      vec2 uv=espejoUV.xy/espejoUV.w;
      vec2 rizado=(fino.rg-.5)*vec2(.023,.087)+(roca.rg-.5)*vec2(.026,.11)+vec2(relieve-.31)*vec2(.034,.062);
      uv+=rizado*(1.-.89*charco);
      vec3 gota=ondaGota(p,charco);
      uv+=gota.xy*vec2(.003,.006);
      for(int k=0;k<8;k++) {
        vec4 o=ondas[k]; float edad=tiempo-o.z;
        if(o.w==0. || edad>1.) continue;
        vec2 delta=p-o.xy;
        float d=length(delta)-1.32*edad;
        uv+=delta*.034*o.w*(1.-edad)*sin(d*47.)*exp(-28.*d*d);
      }
      vec2 blur=vec2(.0018,.014)*(1.-charco);
      vec3 imagen=textureLod(tDiffuse,uv,0.).rgb*.50+
        .25*(textureLod(tDiffuse,uv-blur,0.).rgb+textureLod(tDiffuse,uv+blur,0.).rgb);
      float rasante=pow(1.-max(0.,dot(normal,normalize(vViewPosition))),2.);
      float brillo=(.165+.47*charco+.26*rasante)*(.54+.69*poro);
      outgoingLight=(color*(1.-.45*charco)+imagen*brillo)*(1.-.93*grieta);
      outgoingLight*=1.-.84*contacto;
      outgoingLight+=gota.z*(vec3(.045,.066,.098)+.27*luz+.22*imagen);
      if(rotura>.01) for(int k=0;k<4;k++){
        vec4 herida=heridas[k];float edad=tiempo-herida.z;
        if(herida.w==0. || edad>1.6) continue;
        float d=length(p-herida.xy)/herida.w;
        outgoingLight+=brillos[k]*rotura*exp(-edad*(2.3+1.9*d))*(1.-smoothstep(1.2,2.3,d));
      }
      #include <opaque_fragment>`);
  };
  espejo.material=m;
  return espejo;
}

export async function abreCiudad(mundo:Escenario) {
  const {ambiente,escena}=mundo;
  const [g,panorama,grano,atlas]=await Promise.all([
    new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).loadAsync(distrito),
    cielo({...ambiente.u,ocaso:{value:4}}),piedra(),
    new THREE.TextureLoader().loadAsync(import.meta.env.BASE_URL+'ciudad/materiales.png')
  ]);
  atlas.anisotropy=8;
  const piso=g.scene.getObjectByName('asfalto')!;
  const foco=new THREE.Vector3();
  const farolas=JSON.parse(piso.userData.farolas);
  const visibilidad=new Float32Array(farolas.length+1).fill(1);
  const ilumina=iluminaFarolas(mundo,farolas,foco,visibilidad);
  const barrioNocturno=neones(escena,piso.userData,visibilidad);
  const {luces,rotulos}=barrioNocturno;
  escena.add(salpicaduras(ambiente.u.tiempo,ambiente.pisadas,luces));
  escena.add(vapor(JSON.parse(piso.userData.rejillas),ambiente.u.tiempo,foco));
  piso.removeFromParent();
  const fachada=new THREE.MeshStandardMaterial({vertexColors:true,roughness:.76});
  fachada.onBeforeCompile=s=>{
    Object.assign(s.uniforms,{luces:{value:luces},grano:{value:grano},atlas:{value:atlas},veta:{value:ruido}});
    s.vertexShader='varying vec3 lugar;\n'+s.vertexShader.replace('#include <begin_vertex>',`
      #include <begin_vertex>
      lugar=(modelMatrix*vec4(position,1.)).xyz;`);
    s.fragmentShader=entorno+s.fragmentShader.replace('#include <opaque_fragment>',`
      vec2 uvEdificio=vec2(lugar.x+lugar.z,lugar.y+.3*lugar.z);
      vec3 pintura=texture2D(grano,uvEdificio*.18).rgb;
      vec3 luz=irradiancia(lugar.xz)*(1.-smoothstep(3.,10.,lugar.y));
      vec3 N=abs(inverseTransformDirection(normal,viewMatrix));
      vec2 pared=vec2(N.z>N.x?lugar.x:lugar.z,lugar.y);
      bool madera=diffuseColor.r>diffuseColor.b*1.1;
      vec2 coord=pared*.37;
      vec2 sector=madera?vec2(0.,.5):vec2(.5,0.);
      if(N.y>.65){
        coord=lugar.zx*.27;
        sector=lugar.y>2. && diffuseColor.b>1.42*diffuseColor.r ? vec2(.5) : vec2(0.);
      }
      vec3 chapa=detalle(coord,sector);
      vec3 textura=clamp(.09+chapa*3.43,.09,2.55);
      vec3 rasante=(.23+.77*smoothstep(0.,.68,lugar.y))*luz;
      outgoingLight=(outgoingLight*.32+diffuseColor.rgb*rasante*1.12+.022*luz)*textura*clamp(.36+1.25*pintura,.32,1.43);
      outgoingLight+=vec3(.018,.031,.065)*smoothstep(.34,.62,chapa.b)*N.y;
      #include <opaque_fragment>`);
  };
  const texturaFachada=fachada.onBeforeCompile;
  const mobiliario=fachada.clone();
  mobiliario.roughness=.38;
  mobiliario.metalness=.28;
  mobiliario.onBeforeCompile=(s,r)=>{
    texturaFachada.call(mobiliario,s,r);
    s.fragmentShader=s.fragmentShader.replace('#include <opaque_fragment>',`
      vec3 R=reflect(normalize(lugar-cameraPosition),inverseTransformDirection(normal,viewMatrix));
      float Fresnel=pow(1.-abs(dot(normal,normalize(vViewPosition))),2.);
      vec3 brillo=irradiancia(lugar.xz+R.xz*3.4)+vec3(.058,.085,.14)*max(0.,R.y);
      outgoingLight+=brillo*(.35+Fresnel)*(madera?.24:.72)*(.37+.81*pintura.g)*smoothstep(.07,.57,lugar.y);
      #include <opaque_fragment>`);
  };
  const tienda=g.scene.getObjectByName('tiendas') as THREE.Mesh<THREE.BufferGeometry,THREE.MeshStandardMaterial>;
  const mapaLocales=tienda.material.map!;
  mapaLocales.anisotropy=8;
  const {ventanas,escaparates}=ventanales(piso.userData,barrioNocturno,mapaLocales,grano);
  const arquitectura=revestimientos(barrioNocturno,atlas,grano);
  const laca=carroceria(barrioNocturno,grano);
  const emision=new THREE.MeshBasicMaterial({vertexColors:true,toneMapped:false});
  const pilotos=emision.clone();
  const medidas=new Map(red.vehiculos.map(v=>[v.tipo,v]));
  for(const m of [pilotos,laca])despejarVehiculo(m,foco);
  for(const m of [rotulos,emision,fachada,mobiliario,ventanas,escaparates,arquitectura])despejar(m,foco,visibilidad);
  const planta=vegetacion(ambiente.u,{luces,despeja:m=>despejar(m,foco,visibilidad)});
  g.scene.traverse(o=>{
    if(!(o instanceof THREE.Mesh) || planta(o))return;
    if(o===tienda){
      o.material=escaparates;
      return;
    }
    if(o.name==='estandartes'){
      const mapa=o.material.map as THREE.Texture;
      mapa.anisotropy=8;
      const arte=new THREE.MeshBasicMaterial({map:mapa,side:THREE.DoubleSide,toneMapped:false});
      arte.onBeforeCompile=s=>{
        s.uniforms.tiempo=ambiente.u.tiempo;
        s.vertexShader='uniform float tiempo;\n'+s.vertexShader.replace('#include <begin_vertex>',`
          #include <begin_vertex>
          float suelto=pow(1.-uv.y,1.3);
          transformed.xz+=suelto*vec2(.063,.042)*sin(position.y*2.9+tiempo*2.3+position.z);
          transformed.y+=suelto*.017*sin(tiempo*3.1+position.x*5.);
        `);
        s.fragmentShader=s.fragmentShader.replace('#include <opaque_fragment>',`
          outgoingLight*=vec3(.61,.49,.47);
          #include <opaque_fragment>`);
      };
      despejar(arte,foco,visibilidad);
      arte.customProgramCacheKey=()=>o.name;
      o.material=arte;
      return;
    }
    const lit=o.name.startsWith('luz_');
    const tipo=o.name.match(/^(?:luz_)?vehiculo_([a-z]+)/)?.[1];
    const v=tipo && medidas.get(tipo);
    if(v && !o.geometry.hasAttribute('semiejes')){
      const n=o.geometry.getAttribute('position').count;
      const ejes=new THREE.BufferAttribute(new Float32Array(n*2),2);
      for(let i=0;i<n;i++)ejes.setXY(i,v.ancho/2,v.largo/2);
      o.geometry.setAttribute('semiejes',ejes);
    }
    const acera=o.name.startsWith('accesorios_acera');
    if(v)o.material=lit?pilotos:laca;
    else if(lit)o.material=o.geometry.hasAttribute('_cristal')?ventanas:emision;
    else if(/^(galeria_|casa_jardin|posada|tapia|porton_|herreria|comerciante)/.test(o.name))o.material=arquitectura;
    else o.material=acera?mobiliario:fachada;
    o.castShadow=o.receiveShadow=!lit && !o.name.includes('horizonte');
  });
  ambiente.calle=true;
  mundo.losas=new Losas(new THREE.MeshStandardMaterial({vertexColors:true,color:0x626573}));
  escena.fog=new THREE.FogExp2('#1b1b35',.016);
  escena.add(g.scene,panorama,asfalto(mundo,luces,grano,atlas,farolas),mundo.losas.malla);
  // Contraluz frío de alcance corto para separar el traje oscuro del asfalto.
  const borde=new THREE.PointLight(0x86eaff,41,4.8,2);
  escena.add(borde);
  const sol=escena.children.find(o=>o instanceof THREE.DirectionalLight && o.castShadow) as THREE.DirectionalLight;
  const cieloFrio=escena.children.find(o=>o instanceof THREE.HemisphereLight) as THREE.HemisphereLight;
  return (x:number,z:number)=>{
    foco.set(x,1+mundo.sube,z);
    ilumina(x,z);
    borde.position.set(x+.94,3.44+mundo.sube,z+.83);
    const tramo=Math.max(0,z-16);
    sol.target.position.set(x,0,tramo);
    sol.position.set(x-9,34,tramo-28);
    sol.color.set(0xa3bdff);sol.intensity=1.26;
    cieloFrio.color.set(0x9aaaff);cieloFrio.intensity=.65;
  };
}
