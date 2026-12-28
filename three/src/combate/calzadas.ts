import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import modelo from '../../../salida/web/senda.glb?url';
import { plantas, tejido, llama } from './santuario';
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
        p.z+=sin(v.x*17.+tiempo*.93+v.y*5.)*.21+(1.-v.y)*2.;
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
        float borde=smoothstep(0.,.16,min(v.x,1.-v.x))*smoothstep(.04,.71,v.y);
        gl_FragColor=vec4(mix(vec3(.35,.43,.62),vec3(.8,.89,.99),v.y*espuma),
          agua*borde*(1.-smoothstep(42.,116.,distancia)));
      }`
  });
  for(const [x,z,a] of [[-43,115,1],[1,103,-1],[-33,53,1],[12,60,-1]]) {
    for(let i=0;i<3;i++) {
      const m=new THREE.Mesh(new THREE.PlaneGeometry(i===1?3.7:1.43,28,24,14),material);
      m.position.set(x+a*5.25,-17.2,z+(i-1)*2.37);
      m.rotation.y=a*1.26;
      raiz.add(m);
    }
  }
}

function hojas(raiz: THREE.Group, tiempo: THREE.IUniform<number>) {
  const puntos=[];
  for(let i=0;i<720;i++) {
    const z=38+Math.random()*124;
    puntos.push(tramo(z).x+Math.random()*28-14,Math.random()*15,z);
  }
  const g=new THREE.BufferGeometry();
  g.setAttribute('position',new THREE.Float32BufferAttribute(puntos,3));
  const m=new THREE.ShaderMaterial({
    transparent:true,depthWrite:false,uniforms:{tiempo},
    vertexShader:`
      uniform float tiempo;
      varying float a,b;
      void main(){
        a=position.y*37.+tiempo*2.7;
        float f=fract(position.y+tiempo*(.065+.032*sin(position.z)));
        vec3 p=position;
        p.y=15.-f*16.;
        p.x+=sin(a*.67)+f*7.;
        p.z+=1.4*cos(a*.61);
        vec4 q=modelViewMatrix*vec4(p,1.);
        b=sin(f*3.14159)*smoothstep(.85,3.,-q.z)*(1.-smoothstep(25.,55.,-q.z));
        gl_PointSize=clamp(102./max(1.,-q.z),1.,21.);
        gl_Position=projectionMatrix*q;
      }`,
    fragmentShader:`
      varying float a,b;
      void main(){
        vec2 p=mat2(cos(a),-sin(a),sin(a),cos(a))*(gl_PointCoord-.5);
        gl_FragColor=vec4(mix(vec3(.39,.021,.05),vec3(1.,.4,.072),.5+.5*cos(a)),
                           b*(1.-smoothstep(.31,.5,length(p*vec2(1.,2.3)))));
      }`
  });
  raiz.add(new THREE.Points(g,m));
}

// Un lecho de nubes bajo los puentes. Las capas se intersecan con cada
// islote y se disipan al llegar a la entrada del coliseo.
function nubes(raiz: THREE.Group, tiempo: THREE.IUniform<number>) {
  const m=new THREE.ShaderMaterial({
    transparent:true, depthWrite:false, side:THREE.DoubleSide, uniforms:{tiempo},
    vertexShader:`
      varying vec3 p;
      void main(){
        p=(modelMatrix*vec4(position,1.)).xyz;
        gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);
      }`,
    fragmentShader:`
      varying vec3 p; uniform float tiempo;
      float azar(vec2 i){
        i=fract(i*vec2(.1031,.1167));i+=dot(i,i.yx+19.19);
        return fract((i.x+i.y)*i.x);
      }
      float ruido(vec2 q){
        vec2 i=floor(q),f=fract(q);f=f*f*(3.-2.*f);
        return mix(mix(azar(i),azar(i+vec2(1,0)),f.x),mix(azar(i+vec2(0,1)),azar(i+1.),f.x),f.y);
      }
      void main(){
        vec2 q=p.xz*.091+vec2(tiempo*-.027,p.y*.237);
        float n=ruido(q*.6)*.48+ruido(q*1.36-tiempo*.016)*.29+ruido(q*3.6)*.15+ruido(q*8.)*.08;
        float luz=smoothstep(.21,.83,n);
        vec3 c=mix(vec3(.085,.098,.188),vec3(.47,.43,.64),luz);
        c+=vec3(.25,.082,.05)*smoothstep(.25,.98,dot(normalize(p-cameraPosition),normalize(vec3(-.21,0.,-1.))));
        float borde=smoothstep(12.,39.,p.z)*(1.-smoothstep(66.,113.,distance(p,cameraPosition)));
        gl_FragColor=vec4(c,borde*mix(.34,.81,luz));
      }`
  });
  for(const y of [-17,-9,-4.1,-1.3]){
    const plano=new THREE.Mesh(new THREE.PlaneGeometry(320,320),m);
    plano.rotation.x=-Math.PI/2;
    plano.position.set(-16,y,95);
    plano.renderOrder=-13;
    raiz.add(plano);
  }
}

// Disolver solo lo que se interpone entre la cámara y el guerrero. La sombra
// permanece y el encuadre se mantiene estable al pasar bajo el rastrillo.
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
        float opaso=(1.-smoothstep(1.55,2.95,radioPaso))*smoothstep(.55,1.36,(1.-tPaso)*length(destinoPaso));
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
  const raiz=(await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).loadAsync(modelo)).scene;
  const u=mundo.ambiente.u;
  const bloques=superficie(mundo.caliza,u,.72);
  const suelo=superficie(mundo.caliza,u,.27);
  const ilumina=suelo.onBeforeCompile;
  const faros: THREE.Mesh[]=[];
  const cerca=Array.from({length:4},()=>new THREE.Vector3());
  suelo.customProgramCacheKey=()=>'calzada';
  suelo.onBeforeCompile=(s,r)=>{
    ilumina.call(suelo,s,r);
    s.uniforms.faros={value:cerca};
    s.vertexShader='attribute vec2 perfil; varying vec2 orilla;\n'+s.vertexShader.replace('#include <begin_vertex>',
      '#include <begin_vertex>\norilla=perfil;');
    s.fragmentShader=s.fragmentShader
      .replace('1.65*(plano','.75*(plano')
      .replace('1.-.64*costra','1.-.34*costra')
      .replace('float pie = 1.-smoothstep','float pie = .26-.26*smoothstep');
    s.fragmentShader='varying vec2 orilla; uniform vec3 faros[4];\n'+s.fragmentShader
      .replace('#include <opaque_fragment>',`
        ${incrustacion}
        for(int i=0;i<4;i++) {
          vec3 L=faros[i]-sitio;
          outgoingLight+=(1.-smoothstep(4.,7.,abs(L.z)))*vec3(.64,.156,.032)*(.97+.06*sin(tiempo*11.))/(1.+dot(L,L)*.63);
        }
        float charco=smoothstep(.35,.66,grano(sitio.xz*.21).g+.12*(cal.g-.46));
        vec3 R=reflect(normalize(sitio-cameraPosition),N);
        float destello=pow(max(0.,dot(R,normalize(vec3(-.2,.18,-1.)))),69.);
        outgoingLight+=charco*(vec3(.043,.046,.079)+vec3(.36,.176,.097)*destello)*max(0.,N.y);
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
  const mallas:THREE.Mesh[]=[];
  raiz.traverse(o=>{if(o instanceof THREE.Mesh)mallas.push(o);});
  const foco=new THREE.Vector3();
  const obstaculos=new Set<THREE.Material>();
  for (const o of mallas) {
    const n=o.name;
    if(n.startsWith('pendon')) tejido(o,u);
    else if(/^(arce|hierba)/.test(n)) plantas(o,u);
    else if(n.startsWith('calzada')) { marcaBorde(o); o.material=suelo; }
    else if(/^(desfiladero|espada|roca)/.test(n)) o.material=piedra;
    else o.material=bloques;
    if(n.startsWith('faro')) {llama(o,u);faros.push(o);}
    if (!Array.isArray(o.material) && o.material!==suelo) obstaculos.add(o.material);
    o.castShadow=!/^(desfiladero|hierba)/.test(n);
    o.receiveShadow=true;
  }
  for(const m of obstaculos) despeja(m,foco);
  faros.sort((a,b)=>a.position.z-b.position.z);
  const reja=raiz.getObjectByName('rastrillo')!;
  cascadas(raiz,u.tiempo);
  hojas(raiz,u.tiempo);
  nubes(raiz,u.tiempo);
  const espejo = mundo.escena.getObjectByProperty('isReflector',true);
  mundo.escena.add(raiz);
  return (p:Travesia)=>{
    const {x,z}=p.yo, t=p.apertura;
    // Desde más allá del último arco el templo y la rampa ocultan el pavimento.
    if (espejo) espejo.visible=z<55;
    reja.position.y=7.1*t*t*(3-2*t);
    reja.updateMatrixWorld();
    const radio = Math.max(0,Math.min(1,(z-16)/33));
    mundo.cota=tramo(z).y;
    mundo.desplazaSol(x*radio,z*radio);
    const niebla=mundo.escena.fog as THREE.Fog;
    niebla.far=85+53*radio;
    // Tomar las dos parejas a ambos lados del jugador, sin saltos de luz.
    let i=2;
    while(i<faros.length-2 && faros[i].position.z<z) i+=2;
    for(let j=0;j<4;j++){
      cerca[j].copy(faros[i-2+j].position);
      cerca[j].y+=1.7;
    }
    foco.set(x,mundo.cota+1+p.yo.y,p.etapa==='arena' ? 0 : z);
  };
}
