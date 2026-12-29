import * as THREE from 'three';
import { anchoCalle, calleSecundaria, centroCalle, entradaCiudad } from './distrito';
import { CAPA_AIRE } from './impetu';
import red from './calles.json';
import barrio from './barrio.json';
import { altoLuces } from './neones';

// El vértice de la gota calcula el próximo impacto y el asfalto reconstruye
// el último con el mismo reloj. Las celdas están fijas en el mundo.
const lado=.65;
const caida=`
  const float ladoGota=${lado};
  vec2 azarGota(vec2 celda,float turno){
    uvec2 n=uvec2(ivec2(celda))*uvec2(1597334677u,3812015801u)+uint(turno)*2246822519u;
    n=(n^(n.yx>>16u))*3266489917u;
    n=(n^(n.yx>>13u))*2246822519u;
    return vec2(n)/4294967296.;
  }
  vec3 cicloGota(vec2 celda){
    vec2 semilla=azarGota(celda,1731.);
    float periodo=1.06+.47*semilla.x;
    float reloj=tiempo/periodo+semilla.y;
    return vec3(floor(reloj),fract(reloj)*periodo,periodo);
  }
  vec2 impactoGota(vec2 celda,float turno){
    return (celda+.27+.46*azarGota(celda,turno))*ladoGota;
  }
  const vec3 verticalGota=vec3(-.045,1.,.115);
  bool bajoTejado(vec2 destino){
    vec2 techo=destino+7.*verticalGota.xz;
    return (abs(techo.y-23.5)<1.84 && abs(techo.x)<9.)
        || (abs(techo.y-${entradaCiudad.toFixed(1)})<2. && abs(techo.x-8.)<8.3);
  }
`;

// La cresta principal y su estela caben en la celda incluso al desvanecerse.
// La pendiente perturba el reflejo y el tercer canal recoge el destello.
export const ondasLluvia=caida+`
  vec3 ondaGota(vec2 p,float charco){
    float pixel=length(fwidth(p))*.52;
    if(charco<.28 || pixel>.15) return vec3(0.);
    vec2 celda=floor(p/ladoGota);
    vec3 ciclo=cicloGota(celda);
    float edad=ciclo.y;
    if(edad>.52) return vec3(0.);
    vec2 centro=impactoGota(celda,ciclo.x);
    if(bajoTejado(centro) || textureLod(humedad,fract(.5+centro/42.),0.).r<.46) return vec3(0.);
    vec2 delta=p-centro;
    float r=length(delta);
    float frente=r-(.28+.05*fract(ciclo.z*13.))*edad;
    float ancho=max(.014,pixel*.81);
    float cresta=1.-smoothstep(0.,ancho,abs(frente));
    float valle=1.-smoothstep(0.,ancho,abs(frente+.027));
    float eco=1.-smoothstep(0.,ancho,abs(frente+.054));
    float fuerza=smoothstep(.28,.85,charco)*(1.-smoothstep(.09,.52,edad));
    fuerza*=min(1.,.027/ancho)*(1.-smoothstep(.11,.15,pixel));
    vec2 dir=delta/max(.001,r);
    float brillo=(cresta+.41*eco)*(.74+.26*dir.x)+cresta*(1.-smoothstep(.0,.09,edad));
    return fuerza*vec3(dir*(cresta-valle+.36*eco),brillo);
  }
`;

export function lluvia(tiempo:THREE.IUniform<number>,fuentes:THREE.Vector4[],ejes:THREE.Vector2[]){
  const celdas:number[]=[];
  const fin=barrio.suburbio.camino.at(-1)![0];
  for(let j=Math.floor(-21/lado);j*lado<fin;j++){
    const z=(j+.5)*lado;
    for(let i=Math.floor(-56/lado);i*lado<(z<558?222:50);i++){
      const x=(i+.5)*lado;
      if(Math.hypot(x,z)<21 || calleSecundaria(x,z,-1.5) || (z>=148 && (z<=180 || z>=540) && Math.abs(x-centroCalle(z))<anchoCalle(z)+1.5))
        celdas.push(i,j);
    }
  }
  const plano=new THREE.PlaneGeometry();
  const g=new THREE.InstancedBufferGeometry();
  g.setIndex(plano.index);
  g.setAttribute('position',plano.attributes.position);
  g.setAttribute('celda',new THREE.InstancedBufferAttribute(new Float32Array(celdas),2));
  g.instanceCount=celdas.length/2;
  const m=new THREE.ShaderMaterial({
    uniforms:{tiempo,fuentes:{value:fuentes},ejes:{value:ejes}},
    transparent:true,depthWrite:false,side:THREE.DoubleSide,forceSinglePass:true,
    blending:THREE.AdditiveBlending,
    vertexShader:`
      attribute vec2 celda;
      uniform float tiempo;
      uniform vec4 fuentes[${fuentes.length}];
      uniform vec2 ejes[${ejes.length}];
      varying vec4 tinta;
      varying vec2 borde;
      ${caida}
      void main(){
        vec3 ciclo=cicloGota(celda);
        vec2 destino=impactoGota(celda,ciclo.x+1.);
        float altura=(ciclo.z-ciclo.y)*7.3;
        vec3 pos=vec3(destino.x,0.,destino.y)+verticalGota*altura;
        vec4 vista=viewMatrix*vec4(pos,1.);
        float fondo=-vista.z;
        if(fondo<1. || fondo>48. || (altura<7. && bajoTejado(destino))){
          gl_Position=vec4(2.,2.,2.,1.);
          return;
        }
        float luz=0.;
        for(int k=0;k<${fuentes.length};k++){
          vec4 f=fuentes[k];
          float h=clamp(1.-altura/f.y,0.,1.);
          vec2 d=(pos.xz-f.xz-ejes[k]*1.24*h)/(.34+4.42*h);
          luz=max(luz,f.w*smoothstep(0.,.06,h)*(1.-smoothstep(.14,1.,dot(d,d))));
        }
        float alfa=smoothstep(1.,4.,fondo)*(1.-smoothstep(32.,48.,fondo));
        alfa*=smoothstep(0.,.14,ciclo.y)*(.72+.28*fract(ciclo.z*13.));
        tinta=vec4(mix(vec3(.55,.72,.98),vec3(1.,.84,.57),luz),alfa*(.23+.77*luz));
        borde=position.xy*2.;
        vec3 arriba=mat3(viewMatrix)*verticalGota;
        vec2 eje=arriba.xy+vista.xy*arriba.z/fondo;
        vec2 lateral=vec2(eje.y,-eje.x)/max(.001,length(eje));
        vista.xyz+=arriba*(position.y+.5)*(.18+.11*fract(ciclo.z*37.)+.08*luz);
        vista.xy+=lateral*borde.x*(.004+.00155*fondo/projectionMatrix[1][1])*(1.+.22*luz);
        gl_Position=projectionMatrix*vista;
      }`,
    fragmentShader:`
      varying vec4 tinta;
      varying vec2 borde;
      void main(){
        float perfil=(1.-smoothstep(.0,1.,abs(borde.x)))*(1.-smoothstep(.22,1.,abs(borde.y)));
        gl_FragColor=vec4(tinta.rgb,tinta.a*perfil);
      }`
  });
  const gotas=new THREE.Mesh(g,m);
  gotas.name='Lluvia';
  gotas.layers.set(CAPA_AIRE);
  gotas.frustumCulled=false;
  return gotas;
}

// Gotas cortas que se abren alrededor de la suela. La gravedad las devuelve
// al suelo en menos de un tercio de segundo, sin rebote ni reflejo duplicado.
export function salpicaduras(tiempo:THREE.IUniform<number>,pisadas:THREE.Vector4[],luces:THREE.Texture){
  const m=new THREE.ShaderMaterial({
    uniforms:{tiempo,pisadas:{value:pisadas},luces:{value:luces}},
    transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,
    vertexShader:`
      uniform vec4 pisadas[2];
      uniform float tiempo;
      uniform sampler2D luces;
      varying vec2 borde;
      varying vec4 tinta;
      void main(){
        vec4 paso=pisadas[gl_InstanceID%2];
        float edad=tiempo-paso.z;
        float i=float(gl_InstanceID/2);
        float fase=fract(dot(paso.xy,vec2(3.27,1.61)));
        vec4 azar=fract(sin((i+fase)*vec4(15.1,37.4,61.7,93.2))*1731.);
        float a=2.39996*i+fase*6.283+azar.x*.67;
        float v=(.52+1.24*azar.y)*paso.w;
        float vy=(.59+1.05*azar.z)*paso.w;
        float y=.018+edad*(vy-4.905*edad);
        if(paso.w==0. || y<=0.){
          gl_Position=vec4(2.,2.,2.,1.);
          return;
        }
        vec2 radial=vec2(cos(a),sin(a));
        vec2 punto=paso.xy+radial*(.055+v*edad);
        vec4 vista=viewMatrix*vec4(punto.x,y,punto.y,1.);
        vec2 velocidad=(mat3(viewMatrix)*vec3(radial.x*v,vy-9.81*edad,radial.y*v)).xy;
        float radio=(.008+.012*azar.w)*smoothstep(0.,.031,y);
        borde=position.xy*2.;
        vista.xy+=borde*radio+velocidad*dot(borde,velocidad)*.009;
        vec3 luz=texture2D(luces,(paso.xy+vec2(64.,32.))/vec2(320.,${altoLuces.toFixed(1)})).rgb;
        tinta=vec4(vec3(.56,.78,.98)+luz*.48,(.48+.38*azar.z)*(1.-smoothstep(.12,.33,edad)));
        gl_Position=projectionMatrix*vista;
      }`,
    fragmentShader:`
      varying vec2 borde;
      varying vec4 tinta;
      void main(){
        gl_FragColor=vec4(tinta.rgb,tinta.a*(1.-smoothstep(.08,1.,dot(borde,borde))));
      }`
  });
  const gotas=new THREE.InstancedMesh(new THREE.PlaneGeometry(),m,2*28);
  gotas.name='Salpicaduras';
  gotas.layers.set(CAPA_AIRE);
  gotas.frustumCulled=false;
  return gotas;
}

// Trazos de pintura y restos arrastrados por la lluvia. La cobertura final
// depende del relieve del asfalto para que el desgaste no se repita por letra.
export function pinturaVial(farolas:number[][]){
  const mapa=document.createElement('canvas');
  mapa.width=3072; mapa.height=3552;
  const c=mapa.getContext('2d')!;
  c.scale(12,12);c.translate(32,8);
  c.lineCap='round';c.lineJoin='round';
  c.font='bold 1.43px "Hiragino Sans", "Yu Gothic", sans-serif';
  c.textAlign='center';c.textBaseline='middle';
  // Borrar el interior de todas las vías de una vez abre los cruces.
  for(const borrar of [false,true]){
    c.globalCompositeOperation=borrar?'destination-out':'source-over';
    for(const {puntos,radio} of red.calles){
      if(!borrar && radio<4.5)continue;
      c.strokeStyle='#b6b6ab';
      c.beginPath();
      for(const [z,x] of puntos)c.lineTo(x,z);
      c.lineWidth=2*radio-(borrar?1.28:.98);
      c.stroke();
    }
  }
  c.globalCompositeOperation='source-over';
  let semilla=699;
  const azar=()=>((semilla=Math.imul(semilla,1664525)+1013904223>>>0)/4294967296);
  for(const {puntos,radio} of red.calles){
    if(radio>=5.4){
      c.strokeStyle='#d5a565';c.lineWidth=.14;c.setLineDash([2.3,3.8]);
      c.beginPath();
      for(const [z,x] of puntos.slice(7,-7))c.lineTo(x,z);
      c.stroke();c.setLineDash([]);
    }
    for(let i=2;i<puntos.length-2;i++){
      const [z,x]=puntos[i], [a,b]=puntos[i+1];
      c.save();c.translate(x,z);c.rotate(Math.atan2(x-b,a-z));
      if(radio>=5 && puntos.length>=21 && i===Math.floor(puntos.length/2)){
        c.fillStyle='#bd9666';
        for(let j=0;j<3;j++)c.fillText('止まれ'[j],radio*.49,j*1.45);
        c.translate(-radio*.5,0);
        c.fillStyle='#a3b8c7';
        c.beginPath();c.moveTo(0,-2.45);
        for(const [u,v] of [[.85,-.71],[.24,-1],[.24,1.87],[-.24,1.87],[-.24,-1],[-.85,-.71]])c.lineTo(u,v);
        c.fill();
      }else{
        const lado=azar()>.5?1:-1;
        for(let j=0;j<21;j++){
          c.save();c.translate(lado*(radio-.09-azar()**3*2.38),azar()*2.1);
          c.rotate(azar()*6.28);
          c.fillStyle=['#ad3416','#a37636','#d95819','#581e1c','#80422d'][j%5];
          c.beginPath();c.ellipse(0,0,.04+azar()*.063,.039,0,0,Math.PI*2);c.fill();
          if(j===0 && i%3===0){
            c.fillStyle='#958f83';c.fillRect(-.13,-.07,.22,.15);
            c.fillStyle='#554439';c.fillRect(-.09,-.04,.15,.026);
          }
          c.restore();
        }
      }
      c.restore();
    }
  }
  // Las bandas se trazan a la entrada de cada cruce, alineadas con el carril.
  const cruces=new Map<string,{ancho:number,ramas:number}>();
  for(const calle of red.calles)for(const id of [calle.a,calle.b]){
    const cruce=cruces.get(id)??{ancho:0,ramas:0};
    cruce.ancho=Math.max(cruce.ancho,calle.radio);cruce.ramas++;
    cruces.set(id,cruce);
  }
  function pasoCebra(ancho:number){
    c.fillStyle='#ccd2d0';
    for(let j=-ancho+.3;j<ancho-.32;j+=.88)c.fillRect(j,-1.6,.48,3.2);
  }
  for(const {a,b,puntos,radio} of red.calles){
    if(radio<4.4)continue;
    const [z0,x0]=puntos[0],[z1,x1]=puntos.at(-1)!;
    const largo=Math.hypot(z1-z0,x1-x0);
    if(Math.min(Math.abs(z1-z0),Math.abs(x1-x0))>.1)continue;
    for(const inicio of [true,false]){
      const id=inicio?a:b;
      const {ancho,ramas}=cruces.get(id)!;
      if(ramas<3 || id==='arena')continue;
      const distancia=Math.max(ancho,red.plazas.find(p=>p.id===id)?.radio??0)+2.2;
      if(distancia+2>largo/2)continue;
      c.save();
      c.translate(inicio?x0:x1,inicio?z0:z1);
      c.rotate(Math.atan2(x0-x1,z1-z0)+(inicio?0:Math.PI));
      c.translate(0,distancia);
      pasoCebra(radio-.72);
      c.fillRect(.14,2.36,radio-.95,.23);
      c.restore();
    }
  }
  c.globalCompositeOperation='destination-out';c.fillStyle='black';
  for(const {x,z,radio} of [...red.plazas,{x:0,z:0,radio:21}]){
    c.beginPath();c.arc(x,z,radio,0,Math.PI*2);c.fill();
  }
  c.globalCompositeOperation='source-over';
  for(const {x,z,dx,dz,ancho,largo,tipo} of red.vehiculos){
    c.save();c.translate(x,z);c.rotate(Math.atan2(-dx,dz));
    if(tipo!=='bici' && tipo!=='moto'){
      c.strokeStyle='#9babae';c.lineWidth=.092;
      for(const lado of [-1,1]){
        const v=lado*(largo/2+.52);
        c.beginPath();c.moveTo(-.51,v);c.lineTo(-1.2,v);c.lineTo(-1.2,v-lado*.61);c.stroke();
      }
    }
    // Penumbra bajo el chasis, desplazada en sentido opuesto a la farola.
    // El núcleo oscuro de cada neumático queda en el punto de apoyo.
    const bici=tipo==='bici', moto=tipo==='moto', dos=bici||moto;
    const radio=bici?.09:moto?.21:ancho*.44;
    const fondo=bici?.69:moto?.83:largo*.45;
    let a=0,b=0,dist=100;
    for(const [u,,v] of farolas){
      const d=(u-x)**2+(v-z)**2;
      if(d<dist){
        dist=d;
        const f=.13*(1-d/100);
        a=((x-u)*dz-(z-v)*dx)*f;
        b=((x-u)*dx+(z-v)*dz)*f;
      }
    }
    c.fillStyle='#000';
    for(let j=10;j>=0;j--){
      const f=j/10, r=radio+f*(dos?.22:.52), l=fondo+f*.49;
      c.globalAlpha=(bici?.106:.176)*(1.-.85*f);
      c.beginPath();c.roundRect(f*a-r,f*b-l,2*r,2*l,r*.61);c.fill();
    }
    c.globalAlpha=1;
    for(const xRueda of dos?[0]:[-.765,.765]){
      for(const zRueda of bici?[-.55,.55]:moto?[-.686,.686]:[.72-largo/2,largo/2-.69]){
        c.save();c.translate(xRueda,zRueda);c.scale(bici?.12:moto?.2:.31,bici?.26:.49);
        const sombra=c.createRadialGradient(0,0,.25,0,0,1);
        sombra.addColorStop(0,'#000');sombra.addColorStop(1,'#0000');
        c.fillStyle=sombra;c.fillRect(-1,-1,2,2);c.restore();
      }
    }
    c.restore();
  }
  const t=new THREE.CanvasTexture(mapa);
  t.flipY=false; t.anisotropy=4;
  return t;
}

// Volutas lentas sobre las rejillas. La altura, el viento y la expansión
// dependen de la edad. Se atenúan junto al guerrero y no escriben profundidad.
export function vapor(rejillas:number[][], tiempo:THREE.IUniform<number>, foco:THREE.Vector3){
  const m=new THREE.ShaderMaterial({
    uniforms:{tiempo,foco:{value:foco}}, transparent:true,depthWrite:false,
    vertexShader:`
      varying vec2 p; varying float fuerza;
      uniform vec3 foco;uniform float tiempo;
      void main(){
        vec3 origen=instanceMatrix[3].xyz;
        float fase=float(gl_InstanceID)*.47213;
        float edad=fract(fase+tiempo*.27);
        float t=tiempo*.52+fase*6.28;
        vec3 v=origen+vec3(.39*sin(t)*edad,.14+edad*1.79,-edad*(.64+.23*cos(t)));
        vec4 vista=modelViewMatrix*vec4(v,1.);
        p=position.xy*2.;
        vista.xy+=position.xy*(.42+edad*2.12);
        fuerza=smoothstep(.0,.18,edad)*(1.-edad)*smoothstep(1.6,3.7,distance(foco.xz,origen.xz));
        fuerza*=1.-smoothstep(29.,55.,-vista.z);
        gl_Position=projectionMatrix*vista;
      }`,
    fragmentShader:`
      varying vec2 p;varying float fuerza;
      void main(){
        gl_FragColor=vec4(.53,.62,.77,.109*fuerza*pow(max(0.,1.-dot(p,p)),2.));
      }`
  });
  const nube=new THREE.InstancedMesh(new THREE.PlaneGeometry(),m,rejillas.length*9);
  rejillas.forEach(([x,z],k)=>{
    for(let i=0;i<9;i++)nube.setMatrixAt(k*9+i,new THREE.Matrix4().makeTranslation(x,0,z));
  });
  nube.frustumCulled=false;
  return nube;
}
