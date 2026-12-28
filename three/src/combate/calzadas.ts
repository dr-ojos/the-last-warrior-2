import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import modelo from '../../../salida/web/senda.glb?url';
import { tejido } from './santuario';
import { abismo } from './abismo';
import { creaFuego } from './fuego-senda';
import { cantera, reflejoCalzada, reflejos, brilloBraseros } from './piedra-senda';
import { superficie } from './ocaso';
import { tramo, type Travesia } from './travesia';
import type { Escenario } from './escena';

// El agua cae en tiras que se deshacen en la bruma del fondo del barranco.
function cascadas(raiz: THREE.Group, tiempo: THREE.IUniform<number>) {
  const material=new THREE.ShaderMaterial({
    transparent:true, depthWrite:false, side:THREE.DoubleSide, uniforms:{tiempo},
    vertexShader:`
      varying vec2 v;
      varying float distancia;
      uniform float tiempo;
      void main() {
        v=uv;
        vec3 p=position;
        float caida=1.-v.y;
        p.z+=sin(v.x*17.+tiempo*.93+v.y*5.)*.16+3.7*(1.-exp(-caida*24.))+caida*2.;
        p.x+=(1.-v.y)*sin(tiempo*.62+v.y*6.);
        vec4 q=modelViewMatrix*vec4(p,1.);
        distancia=-q.z;
        gl_Position=projectionMatrix*q;
      }`,
    fragmentShader:`
      varying vec2 v;
      varying float distancia;
      uniform float tiempo;
      void main(){
        float a=v.x+.013*cos(v.y*14.+tiempo);
        float agua=.52+.22*sin(54.*a)+.12*sin(194.*a)+.08*cos(292.*a);
        float espuma=.65+.31*sin(22.*v.y+7.*tiempo+21.*a);
        float borde=smoothstep(0.,.21,min(v.x,1.-v.x))*smoothstep(.18,.87,v.y)*(1.-smoothstep(.96,1.,v.y));
        gl_FragColor=vec4(mix(vec3(.35,.43,.62),vec3(.8,.89,.99),v.y*espuma),
          agua*borde*.55*(1.-smoothstep(37.,82.,distancia)));
      }`
  });
  for(const [x,z,a] of [[-43,115,1],[1,103,-1],[-33,53,1],[12,60,-1]]) {
    for(let i=0;i<3;i++) {
      const m=new THREE.Mesh(new THREE.PlaneGeometry(i===1?3.7:1.43,57,24,47),material);
      m.position.set(x+a*5.25,-31.7,z+(i-1)*2.37);
      m.rotation.y=a*1.26;
      m.renderOrder=-16;
      raiz.add(m);
    }
  }
}

// Disolver solo lo que se interpone entre la cámara y el guerrero. La sombra
// permanece y el encuadre se mantiene estable en la entrada del templo.
function despeja(m:THREE.Material, foco:THREE.Vector3) {
  const anterior=m.onBeforeCompile, clave=m.customProgramCacheKey();
  m.customProgramCacheKey=()=>clave+'-paso';
  m.onBeforeCompile=(s,r)=>{
    anterior.call(m,s,r);
    s.uniforms.centroPaso={value:foco};
    s.vertexShader='varying vec3 vistaPaso;\n'+s.vertexShader.replace('#include <project_vertex>',
      '#include <project_vertex>\nvistaPaso=mvPosition.xyz;');
    s.fragmentShader='varying vec3 vistaPaso; uniform vec3 centroPaso;\n'+s.fragmentShader.replace('#include <clipping_planes_fragment>',`
      #include <clipping_planes_fragment>
      vec3 destinoPaso=(viewMatrix*vec4(centroPaso,1.)).xyz;
      float tPaso=dot(vistaPaso,destinoPaso)/max(.01,dot(destinoPaso,destinoPaso));
      if(tPaso>0. && tPaso<1. && centroPaso.z>0.) {
        float radioPaso=length(vistaPaso/tPaso-destinoPaso);
        float despeje=1.-smoothstep(2.8,4.7,radioPaso);
        // La cornisa del templo ocupa todo el primer plano en la última curva.
        float fachada=smoothstep(17.,24.,centroPaso.z)*(1.-smoothstep(32.,40.,centroPaso.z));
        despeje=max(despeje,fachada*(1.-smoothstep(6.,9.,radioPaso)));
        float opaso=despeje*smoothstep(.58,1.38,(1.-tPaso)*length(destinoPaso));
        float tramaPaso=fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.06711,.00584))));
        if(opaso>tramaPaso) discard;
      }`);
  };
}

// Distancia al borde en metros. El dibujo sigue las curvas sin estirarse al
// pasar del puente estrecho al patio. Las juntas interrumpen el bronce.
function marcaBorde(o:THREE.Mesh) {
  const pos=o.geometry.getAttribute('position');
  const perfil=new Float32Array(pos.count*2);
  for(let i=0;i<pos.count;i++){
    const t=tramo(pos.getZ(i));
    perfil[2*i]=pos.getX(i)-t.x;
    perfil[2*i+1]=t.ancho;
  }
  o.geometry.setAttribute('perfil',new THREE.BufferAttribute(perfil,2));
}

const incrustacion=/* glsl */`
  float borde=orilla.y-abs(orilla.x);
  float paso=abs(fract(sitio.z*.625)-.5)*1.6;
  float banda=abs(borde-.93);
  float trazo=min(abs(banda-.236)-.024,abs(banda-.30)-.011);
  trazo=min(trazo,abs(banda+.36*paso-.143)-.025);
  trazo=min(trazo,abs(banda+.36*(.8-paso)-.143)-.014);
  float anchoAA=max(.009,fwidth(borde)*.68);
  float cobre=1.-smoothstep(-anchoAA,anchoAA,trazo);
  float friso=1.-smoothstep(.31,.338,banda);
  float r=length(sitio.xz-vec2(-24.,98.));
  if(r<6.6) {
    vec2 planoPatio=abs(sitio.xz-vec2(-24.,98.));
    float a=atan(planoPatio.y,planoPatio.x+.0001);
    float m=abs(fract(a*7.63944)-.5);
    float anillos=min(abs(r-5.7)-.048,abs(r-6.22)-.04);
    anillos=min(anillos,abs(r-5.96)+m*.53-.222);
    float rombo=abs(planoPatio.x+planoPatio.y-2.62);
    anillos=min(anillos,min(abs(rombo-.16)-.041,abs(r-1.62)-.033));
    cobre=max(cobre,1.-smoothstep(-.015,.015,anillos));
    friso=max(friso,1.-smoothstep(.32,.38,abs(r-5.96)));
  }
  float desgaste=smoothstep(.28,.59,cal.r*.59+v.g*.41)*(1.-grieta);
  float frente=smoothstep(.82,.99,N.y)*smoothstep(31.,38.,sitio.z);
  outgoingLight*=1.-frente*(friso*.63+.39*(1.-smoothstep(.24,1.75,borde)));
  outgoingLight+=frente*cobre*desgaste*(vec3(.29,.126,.034)+outgoingLight*vec3(1.65,.74,.27));
`;

export async function calzada(mundo:Escenario) {
  const [glb,viste]=await Promise.all([new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).loadAsync(modelo),cantera()]);
  const raiz=glb.scene;
  const mallas:THREE.Mesh[]=[];
  raiz.traverse(o=>{if(o instanceof THREE.Mesh)mallas.push(o);});
  const ocultas:THREE.Object3D[]=mallas.filter(o=>/^(calzada|viaducto|santuario_hundido)/.test(o.name));
  const espejo=reflejoCalzada(raiz,ocultas,mundo.pintor,mundo.escena.getObjectByProperty('isReflector',true));
  const u=mundo.ambiente.u;
  const bloques=superficie(mundo.caliza,u,.72);
  const suelo=superficie(mundo.caliza,u,.27);
  const ilumina=suelo.onBeforeCompile;
  const fuego=creaFuego(u);
  const fondo=new THREE.Group();
  const ruinas=abismo(fondo,u);
  raiz.add(fondo);
  ocultas.push(fondo);
  const faros: THREE.Mesh[]=[];
  const cerca=Array.from({length:4},()=>new THREE.Vector3());
  suelo.customProgramCacheKey=()=>'calzada';
  suelo.onBeforeCompile=(s,r)=>{
    ilumina.call(suelo,s,r);
    Object.assign(s.uniforms,espejo.uniformes);
    s.uniforms.faros={value:cerca};
    s.vertexShader='attribute vec2 perfil; varying vec2 orilla;\n'+s.vertexShader.replace('#include <begin_vertex>',
      '#include <begin_vertex>\norilla=perfil;');
    s.fragmentShader=s.fragmentShader
      .replace('1.65*(plano','.75*(plano')
      .replace('1.-.64*costra','1.-.34*costra')
      .replace('float pie = 1.-smoothstep','float pie = .26-.26*smoothstep');
    s.fragmentShader='varying vec2 orilla; uniform vec3 faros[4]; uniform mat4 proyeccionPaso; uniform sampler2D imagenPaso; uniform float pesoPaso;\n'+s.fragmentShader
      .replace('#include <opaque_fragment>',`
        ${incrustacion}
        ${reflejos}
        ${brilloBraseros}
        #include <opaque_fragment>`);
  };
  const piedra=superficie(mundo.caliza,u,.54);
  const detalle=piedra.onBeforeCompile;
  piedra.customProgramCacheKey=()=>'espadas';
  piedra.onBeforeCompile=(s,r)=>{
    detalle.call(piedra,s,r);
    s.fragmentShader=s.fragmentShader.replace('#include <opaque_fragment>',`
      outgoingLight+=vec3(.12,2.7,2.34)*smoothstep(.35,.56,diffuseColor.g-diffuseColor.r);
      outgoingLight=mix(outgoingLight,vec3(.13,.117,.22),.91*(1.-smoothstep(-23.,1.,sitio.y)));
      #include <opaque_fragment>`);
  };
  viste(suelo,true);
  viste(bloques);
  viste(piedra);
  const foco=new THREE.Vector3();
  for (const o of mallas) {
    const n=o.name;
    if(/^(viaducto|santuario_hundido)/.test(n)) {
      o.material=ruinas;
      continue;
    }
    if(n.startsWith('pendon')) tejido(o,u);
    else if(n.startsWith('calzada')) { marcaBorde(o); o.material=suelo; }
    else if(/^(desfiladero|espada|roca)/.test(n)) o.material=piedra;
    else o.material=bloques;
    if(n.startsWith('faro')) {fuego(o);faros.push(o);}
    o.castShadow=!n.startsWith('desfiladero');
    o.receiveShadow=true;
  }
  const obstaculos=new Set<THREE.Material>();
  mundo.escena.traverse(o=>{
    if(o instanceof THREE.Mesh && /^(cella|portico|galeria|relieves|follaje|hiedra|pendon|travesano)/.test(o.name))
      obstaculos.add(o.material);
  });
  for(const m of obstaculos) despeja(m,foco);
  faros.sort((a,b)=>a.position.z-b.position.z);
  const reja=raiz.getObjectByName('rastrillo')!;
  cascadas(raiz,u.tiempo);
  mundo.escena.add(raiz);
  return (p:Travesia)=>{
    const {x,z}=p.yo, t=p.apertura;
    espejo.mueve(x,z);
    reja.position.y=-3.3*t*t*(3-2*t);
    reja.visible=t<1;
    reja.updateMatrixWorld();
    const radio = Math.max(0,Math.min(1,(z-16)/33));
    mundo.desplazaSol(x*radio,z*radio,radio);
    const niebla=mundo.escena.fog as THREE.Fog;
    niebla.far=85+53*radio;
    // Tomar las dos parejas a ambos lados del jugador, sin saltos de luz.
    let i=2;
    while(i<faros.length-2 && faros[i].position.z<z) i+=2;
    for(let j=0;j<4;j++){
      cerca[j].copy(faros[i-2+j].position);
      cerca[j].y+=1.83;
    }
    foco.set(x,mundo.cota+1+p.yo.y,p.etapa==='arena' ? 0 : z);
  };
}
