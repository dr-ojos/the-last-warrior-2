import * as THREE from 'three';
import { Reflector } from 'three/addons/objects/Reflector.js';
import { tramo } from './travesia';

// Mossy Rock, Poly Haven (CC0). Conservar los datos de normales y ARM lineales.
// Solo se usan siete canales. Caben en dos texturas y se ahorra una lectura por
// píxel: color con la oclusión en alfa, y normal XY con la rugosidad en azul.
export async function cantera() {
  const carga=new THREE.ImageLoader();
  const [diff,nor,arm]=await Promise.all(['diff','nor_gl','arm'].map(async nombre=>{
    const imagen=await carga.loadAsync(`${import.meta.env.BASE_URL}senda/mossy_rock_${nombre}_1k.jpg`);
    const lienzo=document.createElement('canvas');
    lienzo.width=imagen.width; lienzo.height=imagen.height;
    // Leer por software. Un lienzo acelerado puede redondear los valores.
    const ctx=lienzo.getContext('2d',{willReadFrequently:true})!;
    ctx.drawImage(imagen,0,0);
    return ctx.getImageData(0,0,lienzo.width,lienzo.height);
  }));
  for(let i=0;i<arm.data.length;i+=4) {
    diff.data[i+3]=arm.data[i];
    nor.data[i+2]=arm.data[i+1];
  }
  const [color,relieve]=[diff,nor].map(({data,width,height})=>{
    const mapa=new THREE.DataTexture(new Uint8Array(data.buffer),width,height);
    mapa.wrapS=mapa.wrapT=THREE.RepeatWrapping;
    mapa.magFilter=THREE.LinearFilter;
    mapa.minFilter=THREE.LinearMipmapLinearFilter;
    mapa.generateMipmaps=true;
    mapa.flipY=true;
    mapa.anisotropy=4;
    mapa.needsUpdate=true;
    return mapa;
  });
  color.colorSpace=THREE.SRGBColorSpace;
  return (m:THREE.MeshStandardMaterial, suelo=false)=>{
    const anterior=m.onBeforeCompile;
    const clave=m.customProgramCacheKey();
    m.customProgramCacheKey=()=>clave+'-liquen';
    m.onBeforeCompile=(s,r)=>{
      anterior.call(m,s,r);
      Object.assign(s.uniforms,{rocaColor:{value:color},rocaRelieve:{value:relieve}});
      s.fragmentShader='uniform sampler2D rocaColor,rocaRelieve,humedad;\n'+s.fragmentShader
        .replace('#include <lights_physical_fragment>',`
          vec2 uvRoca=mat2(.9397,.342,-.342,.9397)*p*.231+.037*(v.gb-.5);
          vec4 roca=texture2D(rocaColor,uvRoca);
          vec3 mineral=roca.rgb, talla=texture2D(rocaRelieve,uvRoca).rgb;
          vec2 fisico=vec2(roca.a,talla.b);
          vec2 relieveRoca=talla.rg*2.-1.;
          float poro=smoothstep(.04,.31,dot(mineral,vec3(.27,.6,.13)));
          float liquido=0.;
          ${suelo?`
            vec2 sitioAgua=fract((p+vec2(24.,-5.))/vec2(23.,31.)+.5);
            float lamina=texture2D(humedad,sitioAgua).r;
            liquido=smoothstep(.36,.64,lamina+.28*(.43-cal.r)+.13*(.4-fisico.y))*smoothstep(.86,.98,N.y);
            normal=normalize(mix(normal,mat3(viewMatrix)*N,.87*liquido));
          `:''}
          float cantoRoca=(1.-metal)*(.43+.55*costra);
          vec3 tintaRoca=clamp(mineral*3.8+.21,.24,1.7);
          diffuseColor.rgb*=mix(vec3(1.),tintaRoca,cantoRoca)*mix(.3,1.,fisico.r);
          roughnessFactor=mix(roughnessFactor,clamp(.31+.51*fisico.y,.35,.87),.58*cantoRoca);
          roughnessFactor=mix(roughnessFactor,.16,liquido);
          vec3 ejeRoca=abs(N.y)>.68?vec3(1.,0.,0.):abs(N.x)>abs(N.z)?vec3(0.,0.,1.):vec3(1.,0.,0.);
          vec3 ejeV=abs(N.y)>.68?vec3(0.,0.,1.):vec3(0.,1.,0.);
          vec2 surcos=relieveRoca*mat2(.9397,.342,-.342,.9397);
          normal=normalize(normal+mat3(viewMatrix)*(ejeRoca*surcos.x+ejeV*surcos.y)*(.13+.32*cantoRoca)*(1.-.93*liquido));
          #include <lights_physical_fragment>`)
        .replace('#include <opaque_fragment>',`
          outgoingLight*=mix(vec3(.58,.59,.68),vec3(1.07),poro*.55+.45*fisico.r);
          #include <opaque_fragment>`);
    };
  };
}

// Un plano tangente a la pendiente próxima, con un único pase de reflejo.
// El pase omite las losas para no leer su propio destino. También excluye
// las ruinas y la bruma bajo el plano, que no aparecen en el reflejo.
export function reflejoCalzada(raiz:THREE.Group, ocultas:THREE.Object3D[], pintor:THREE.WebGLRenderer, plaza?:THREE.Object3D) {
  const agua=new Reflector(new THREE.PlaneGeometry(.01,.01),{
    textureWidth:768,textureHeight:432,multisample:0,clipBias:.001
  });
  agua.rotation.x=-Math.PI/2;
  agua.visible=false;
  const material=agua.material as THREE.ShaderMaterial;
  const matriz=new THREE.Matrix4(), inversa=new THREE.Matrix4();
  const textura=material.uniforms.textureMatrix;
  // Cambiar de destino con la imagen a medias obliga a la gráfica a guardar y
  // recuperar todo el lienzo con su antialiasing. El reflejo se adelanta al
  // hueco entre el mapa de sombras y el lienzo. El plano nunca llega a dibujarse.
  let activo=false, dentro=false;
  const sombras=pintor.shadowMap, proyecta=sombras.render;
  sombras.render=function(luces,escena,camara){
    proyecta.call(sombras,luces,escena,camara);
    if(!activo || dentro || !raiz.parent || escena!==raiz.parent) return;
    dentro=true;
    for(const o of ocultas) o.visible=false;
    try {
      (agua.onBeforeRender as (r:THREE.WebGLRenderer,e:THREE.Object3D,c:THREE.Camera)=>void)(pintor,escena,camara);
      matriz.multiplyMatrices(textura.value,inversa.copy(agua.matrixWorld).invert());
    } finally {
      for(const o of ocultas) o.visible=true;
      agua.visible=dentro=false;
    }
  };
  raiz.add(agua);
  const peso={value:0};
  return {
    uniformes:{imagenPaso:{value:agua.getRenderTarget().texture},proyeccionPaso:{value:matriz},pesoPaso:peso},
    mueve(x:number,z:number) {
      activo=z>43;
      if(plaza) plaza.visible=!activo;
      peso.value=THREE.MathUtils.smoothstep(z,43,50);
      if(!activo) return;
      const desnivel=(tramo(z+3).y-tramo(z-3).y)/6;
      agua.position.set(x,tramo(z).y-.026,z);
      agua.rotation.x=-Math.PI/2-Math.atan(desnivel);
    }
  };
}

export const reflejos=/* glsl */`
  vec3 sombraPaso=mix(vec3(.48,.54,.73),vec3(1.),smoothstep(.22,.68,grano(sitio.xz*.058+vec2(.006*tiempo,0.)).g));
  outgoingLight*=sombraPaso*(1.-.22*liquido);
  outgoingLight+=vec3(.012,.019,.042)*(.6+.65*poro)*smoothstep(.77,.98,N.y);
  if(pesoPaso>0. && N.y>.78) {
    vec4 coordenada=proyeccionPaso*vec4(sitio,1.);
    vec2 uvAgua=coordenada.xy/max(.01,coordenada.w);
    vec2 ondaAgua=(v.gb-.5)*vec2(.012,.026)+relieveRoca*.012;
    uvAgua+=ondaAgua*(1.-.77*liquido);
    vec3 reflejada=textureLod(imagenPaso,uvAgua,0.).rgb;
    reflejada+=vec3(.036,.056,.104)*smoothstep(.007,.024,reflejada.b);
    vec3 luzAgua=vec3(.055,.032,.051)*smoothstep(.2,.8,v.g);
    reflejada+=luzAgua*liquido;
    float brasa=smoothstep(.15,.86,reflejada.r-reflejada.b);
    float capa=(.053+.42*liquido+.34*brasa)*(1.-.88*grieta)*(1.-.65*cobre);
    outgoingLight=mix(outgoingLight,min(vec3(2.8),reflejada),capa*pesoPaso);
  }
`;

// Reflejo especular de una fuente alta y estrecha. La proyección se recalcula
// sobre la normal de cada losa, también en las cuestas y al cambiar el zoom.
export const brilloBraseros=/* glsl */`
  if(N.y>.78) {
    vec3 rayo=reflect(normalize(sitio-cameraPosition),N);
    float barniz=clamp(.24+.76*liquido+.21*(.65-fisico.y)+.33*(v.r-.46),.07,1.);
    vec2 irregular=relieveRoca*.4+(v.gb-.5)*.44;
    for(int i=0;i<4;i++){
      vec3 L=faros[i]-sitio;
      if(dot(L,L)>58.) continue;
      float fase=tiempo*5.1+dot(faros[i].xz,vec2(.73,1.91));
      float pulso=1.+.094*sin(fase)+.066*sin(1.83*fase+.4);
      float altura=dot(L,N);
      vec3 aFuego=L+vec3(-.057,.24*pulso,.078*sin(fase));
      vec2 eje=normalize(cameraPosition.xz-faros[i].xz);
      vec2 transversal=vec2(eje.y,-eje.x);
      vec2 error=(rayo*dot(aFuego,N)/max(.22,dot(rayo,N))-aFuego).xz;
      error+=irregular*(1.-.63*liquido);
      vec2 foco=vec2(dot(error,transversal),dot(error,eje));
      float ancho=.52-.24*liquido;
      float largo=(.81+.61*length(rayo.xz))*pulso;
      vec2 q=foco/vec2(ancho,largo);
      float reflejo=exp(-dot(q,q)*1.57);
      float halo=exp(-dot(q,q)*.31);
      float fractura=smoothstep(.22,.66,.35*cal.r+.33*poro+.32*v.g+.13*liquido);
      float rasante=1.-smoothstep(4.,7.,abs(L.z));
      vec3 luzLocal=vec3(.63,.137,.019)/(1.+dot(L,L)*.63);
      vec3 fuego=vec3(3.9,1.16,.139)*reflejo+vec3(.68,.116,.009)*halo;
      outgoingLight+=rasante*pulso*(luzLocal+fuego*(.18+.82*fractura)*barniz*
        (1.-.93*grieta)*(1.-.38*cobre)*smoothstep(.2,1.25,altura));
    }
  }
`;
