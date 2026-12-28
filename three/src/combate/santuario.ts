import * as THREE from 'three';
import type { Ambiente } from './ambiente';
type Datos = Ambiente['u'];

const ruido = /* glsl */`
float azar(vec2 p) {
  p=fract(p*vec2(125.41,387.16));p+=dot(p,p+39.9);return fract(p.x*p.y);
}
float nube(vec2 p){
  vec2 i=floor(p),u=fract(p);u=u*u*(3.-2.*u);
  return mix(mix(azar(i),azar(i+vec2(1,0)),u.x),mix(azar(i+vec2(0,1)),azar(i+vec2(1)),u.x),u.y);
}
`;

export function lejania(u:Datos) {
  return new THREE.ShaderMaterial({
    uniforms:u,vertexColors:true,
    vertexShader:`
      varying vec3 sitio,tono,n;
      void main(){
        sitio=(modelMatrix*vec4(position,1.)).xyz;
        tono=color.rgb;n=mat3(modelMatrix)*normal;
        gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);
      }`,
    fragmentShader: /* glsl */`
      varying vec3 sitio,tono,n;
      uniform float tiempo,ocaso;
      ${ruido}
      void main(){
        float h=sitio.y, d=length(sitio-cameraPosition);
        float noche=smoothstep(0.,4.,ocaso);
        float niebla=smoothstep(25.,109.,d);
        float relieve=.47+.48*nube(sitio.xy*1.4)+.19*nube(sitio.xy*11.);
        float luz=.12+.36*max(0.,dot(normalize(n),normalize(vec3(-.2,.24,-1.))));
        vec3 c=tono*relieve*luz*vec3(.7,.72,.97);
        float o=nube(sitio.xz*.124+tiempo*.018);
        float velo=(1.-smoothstep(-8.,3.,h+o*3.))*niebla;
        float bajo=1.-smoothstep(-12.,1.,h+o*4.);
        vec3 bruma=mix(vec3(.14,.116,.19),vec3(.021,.033,.081),noche);
        c=mix(c*(1.-.55*noche),bruma,niebla*.71);
        c=mix(c,bruma,clamp(velo*.72+bajo*.54,0.,1.));
        gl_FragColor=vec4(c,1.);
        #include <colorspace_fragment>
      }`
  });
}

const ondula = /* glsl */`
  float t=tiempo*2.7+position.x*.53+position.z*.27;
  float a=uv.y*uv.y*viento;
  transformed.x+=a*(.26+.27*cos(t-uv.y*5.));
  transformed.z+=a*(.26*sin(t*1.21+uv.x*4.-uv.y*6.));
  transformed.y+=a*.19*sin(t+uv.x*3.);
`;
const mece = /* glsl */`
  float a=clamp(position.y*.56,0.,1.)*viento;
  transformed.x+=a*.094*sin(tiempo*2.2+dot(position,vec3(.56,1.5,.78)));
  transformed.z+=a*.055*sin(tiempo*3.03+position.x);
`;
function mueve(m:THREE.Material,u:Datos,tela:boolean) {
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms,u);
    s.vertexShader='uniform float tiempo,viento;\n'+s.vertexShader.replace('#include <begin_vertex>',
      '#include <begin_vertex>\n'+(tela?ondula:mece));
  };
  m.customProgramCacheKey=()=>tela?'seda':'hojas';
}
export function plantas(o:THREE.Mesh,u:Datos) {
  const m=new THREE.MeshLambertMaterial({vertexColors:true,side:THREE.DoubleSide});
  o.material=m;
  o.customDepthMaterial=new THREE.MeshDepthMaterial({depthPacking:THREE.RGBADepthPacking});
  mueve(m,u,false);mueve(o.customDepthMaterial,u,false);
}
export function tejido(o:THREE.Mesh,u:Datos) {
  const m=new THREE.MeshStandardMaterial({side:THREE.DoubleSide,roughness:.8});
  o.material=m;
  o.customDepthMaterial=new THREE.MeshDepthMaterial({depthPacking:THREE.RGBADepthPacking});
  mueve(o.customDepthMaterial,u,true);
  m.onBeforeCompile=s=>{
    Object.assign(s.uniforms,u);
    s.vertexShader='varying vec2 panoUV; uniform float tiempo,viento;\n'+
      s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\npanoUV=uv;\n'+ondula);
    s.fragmentShader='varying vec2 panoUV;\n'+ruido+s.fragmentShader.replace('#include <color_fragment>', /* glsl */`
      vec2 p=(panoUV-vec2(.5,.34))*vec2(1.,3.);
      float ang=atan(p.y,p.x);
      float r=length(p);
      float borde=min(panoUV.x,1.-panoUV.x);
      float rayos=abs(fract(ang*1.90986+.5)-.5);
      float sol=max(1.-smoothstep(.003,.012,abs(r-.135)),step(.152,r)*(1.-smoothstep(.35,.37,r+rayos*.62)));
      sol=max(sol,1.-smoothstep(.087,.10,r));
      float oro=max(sol,1.-smoothstep(.003,.012,abs(borde-.045)));
      oro=max(oro,1.-smoothstep(.004,.012,abs(borde-.08+.017*sin(88.*p.y))));
      float desgaste=nube(panoUV*vec2(53.,77.));
      diffuseColor.rgb=mix(vec3(.134,.004,.013),vec3(.52,.23,.058),oro*smoothstep(.14,.4,desgaste))*(.61+.43*desgaste);
    `).replace('#include <opaque_fragment>',`
      outgoingLight+=diffuseColor.rgb*(.094+oro*.17);
      #include <opaque_fragment>`);
  };
}

// Fuego de lenguas ascendentes, proyectado hacia cada cámara, incluida la del reflejo.
export function llama(o:THREE.Mesh,u:Datos) {
  const m=new THREE.ShaderMaterial({
    uniforms:{...u,opacidad:{value:1},semilla:{value:o.position.x}},side:THREE.DoubleSide,depthWrite:false,
    transparent:true,blending:THREE.AdditiveBlending,toneMapped:false,
    vertexShader:`
      varying vec2 st;
      void main(){
        st=uv;
        vec4 p=modelViewMatrix*vec4(0.,1.76,0.,1.);
        p.xy+=position.xy;
        gl_Position=projectionMatrix*p;
      }`,
    fragmentShader:`
      uniform float tiempo,semilla,viento,ocaso,opacidad;
      varying vec2 st;
      ${ruido}
      void main() {
        vec2 p=(st-.5)*3.4;
        float t=tiempo*2.28+semilla;
        float h=p.y+.43;
        float humo=nube(p*vec2(4.,2.)-vec2(0,t))+.36*nube(p*8.-vec2(.5,2.2*t));
        float x=p.x-.13*h*viento+.34*h*(humo-.62);
        humo+=.29*(nube(vec2(13.*x,2.*h-t))-.5);
        float fuego=1.-smoothstep(.34,.60,abs(x)+h*.52+.70*(.74-humo));
        fuego*=smoothstep(-.05,.14,h)*(1.-smoothstep(.81,1.34,h));
        vec3 c=mix(vec3(1.,.09,.002),vec3(1.,.49,.083),smoothstep(.21,.92,fuego));
        float halo=exp(-3.8*length(p+vec2(0.,.16)));
        c=c*min(1.,1.55*fuego)+halo*vec3(1.,.25,.03)*(.44+.065*ocaso);
        gl_FragColor=vec4(c,opacidad);
        #include <colorspace_fragment>
      }`
  });
  const fuego=new THREE.Mesh(new THREE.PlaneGeometry(3.4,3.4),m);
  // La llama mira a cada cámara y su centro se eleva en el vertex shader.
  fuego.geometry.boundingSphere = new THREE.Sphere(new THREE.Vector3(0, 1.76, 0), Math.SQRT2 * 1.7);
  fuego.onBeforeRender=()=>{m.uniforms.opacidad.value=(o.material as THREE.Material).opacity;};
  o.add(fuego);
}

// La niebla interpola los mismos cuatro valores de ruido por celda en las seis
// capas. Calculamos la retícula una vez y dejamos la interpolación a la GPU.
function reticula() {
  const lado = 512, datos = new Uint16Array(lado * lado);
  const f = Math.fround, fract = (x: number) => x - Math.floor(x);
  for (let i = 0; i < datos.length; i++) {
    const x = fract(f((i % lado - lado / 2) * f(125.41)));
    const y = fract(f((Math.floor(i / lado) - lado / 2) * f(387.16)));
    const d = f(f(x * f(x + f(39.9))) + f(y * f(y + f(39.9))));
    datos[i] = THREE.DataUtils.toHalfFloat(fract(f(f(x + d) * f(y + d))));
  }
  const mapa = new THREE.DataTexture(datos, lado, lado, THREE.RedFormat, THREE.HalfFloatType);
  mapa.wrapS = mapa.wrapT = THREE.RepeatWrapping;
  mapa.minFilter = mapa.magFilter = THREE.LinearFilter;
  mapa.needsUpdate = true;
  return mapa;
}

// Capas curvas en el espacio del mundo. El búfer de profundidad recorta cada
// banco contra las columnas, entre la grada, el pórtico y el valle.
function niebla(plaza: THREE.Group, u: Datos) {
  const material = new THREE.ShaderMaterial({
    uniforms: { ...u, reticula: { value: reticula() } }, side: THREE.BackSide, transparent: true, depthWrite: false,
    vertexShader: /* glsl */`
      varying vec3 P;
      void main(){
        P=(modelMatrix*vec4(position,1.)).xyz;
        float ondula=sin(P.x*.57+P.z*.82)+sin(P.z*.41-P.x*.69);
        P.xz+=normalize(P.xz)*(.59*ondula+.29*P.y);
        gl_Position=projectionMatrix*viewMatrix*vec4(P,1.);
      }`,
    fragmentShader: /* glsl */`
      varying vec3 P;
      uniform float tiempo,ocaso,viento;
      uniform sampler2D reticula;
      float nube(vec2 p){
        vec2 f=fract(p);
        vec2 uv=(floor(p)+f*f*(3.-2.*f)+.5)/vec2(textureSize(reticula,0))+.5;
        return textureLod(reticula,uv,0.).r;
      }
      void main(){
        float radio=length(P.xz);
        float d=length(P-cameraPosition);
        float alFondo=smoothstep(19.,46.,radio);
        float alto=mix(4.1,11.,alFondo);
        float y=(P.y-.6*alFondo)/alto;
        // Fuera de este intervalo la opacidad siempre es cero.
        if(y>=1.98 || P.y<=-10. || radio<=16. || d<=2.8) {
          gl_FragColor=vec4(0.); return;
        }
        vec2 q=P.xz*.185 + vec2(-tiempo*.044,tiempo*.012);
        // Girar las coordenadas con la curvatura mantiene irregular el contorno.
        q+=normalize(P.xz)*y*1.94;
        q+=.49*vec2(nube(q+tiempo*.03),nube(q.yx*1.8));
        float masa=nube(q*.64+vec2(0.,tiempo*.015));
        // Los cuatro pesos de jirones suman uno. Ni su máximo puede
        // aportar opacidad por encima de este límite de la capa.
        if(y-.9*masa>1.081) { gl_FragColor=vec4(0.); return; }
        q+=vec2(masa,-masa*.62);
        float jirones=.54*nube(q*1.9)+.27*nube(q*4.1-tiempo*.021)
                     +.13*nube(q*9.4)+.06*nube(q*18.+tiempo*.045);
        float espesor=1.-smoothstep(-.22,1.,y-.9*masa-.44*jirones+.36);
        float cuerpo=smoothstep(.18,.85,jirones+.18*masa);
        float niebla=espesor*(.105+.73*cuerpo)*smoothstep(2.8,11.,d);
        niebla*=smoothstep(-10.,-2.,P.y)*mix(.58,.73,alFondo);
        float luz=pow(max(0.,dot(normalize(P.xz),normalize(vec2(-.2,-1.)))),13.);
        float noche=smoothstep(.1,4.,ocaso);
        // Atenuar la bruma rasante cuando se mira desde arriba.
        niebla *= 1.-.81*smoothstep(.5,.93,abs(P.y-cameraPosition.y)/max(.001,d));
        vec3 fria=mix(vec3(.364,.387,.546),vec3(.214,.254,.44),noche);
        vec3 color=mix(fria,vec3(.751,.571,.569),luz*(1.-noche)*.83);
        color*=.72+.54*jirones;
        gl_FragColor=vec4(color,niebla*smoothstep(0.,1.5,radio-16.));
      }`
  });
  // De atrás hacia delante incluso con la cámara reflejada.
  for (const [i,r] of [65,42,30,25,21,17.9].entries()) {
    const nube=new THREE.Mesh(new THREE.CylinderGeometry(r,r,34,160,4,true),material);
    nube.position.y=6;
    nube.renderOrder=i-8;
    plaza.add(nube);
  }
}

export function ambienteExterior(plaza:THREE.Group,u:Datos) {
  niebla(plaza,u);
  // Ceniza y hojas se mueven con la misma ráfaga que el tejido.
  const puntos=new THREE.BufferGeometry(), datos=[];
  for(let j=0;j<490;j++){
    const a=Math.random()*Math.PI*2,r=j<250?17.85:11+Math.random()*18;
    const t=j<250?Math.floor(a*3.5/Math.PI)*Math.PI/3.5+.204:a;
    datos.push(r*Math.sin(t),Math.random(),-r*Math.cos(t));
  }
  puntos.setAttribute('position',new THREE.Float32BufferAttribute(datos,3));
  const motas=new THREE.Points(puntos,new THREE.ShaderMaterial({
    transparent:true,depthWrite:false,uniforms:u,
    vertexShader:`
      uniform float viento,tiempo;
      varying float edad,tipo,angulo,visible;
      void main(){
        tipo=step(250.,float(gl_VertexID));
        edad=fract(position.y+tiempo*mix(.48,.093,tipo));
        angulo=position.y*117.+tiempo*3.1;
        vec3 p=position;
        p.y=mix(1.44+edad*2.9,11.*(1.-edad),tipo);
        p.x+=sin(angulo)*(.15+.54*tipo)+edad*(.62+2.7*tipo)*viento;
        p.z+=cos(angulo*1.3)*(.24+tipo);
        vec4 v=modelViewMatrix*vec4(p,1.);
        visible=smoothstep(4.,7.,-v.z);
        gl_PointSize=clamp((31.+63.*tipo)/max(1.,-v.z),1.,14.);
        gl_Position=projectionMatrix*v;
      }`,
    fragmentShader:`
      varying float edad,tipo,angulo,visible;
      void main(){
        vec2 p=gl_PointCoord-.5;
        p=mat2(cos(angulo),sin(angulo),-sin(angulo),cos(angulo))*p;
        float a=1.-smoothstep(.23,.5,length(p*vec2(1.+tipo*2.,1.)));
        gl_FragColor=vec4(mix(vec3(2.,.64,.08),vec3(.53,.075,.019),tipo),a*visible*sin(edad*3.14159));
        #include <colorspace_fragment>
      }`
  }));
  motas.frustumCulled=false;
  plaza.add(motas);
  // Volúmenes de luz oblicuos entre las columnas. El test de profundidad los recorta.
  for(let i=0;i<3;i++){
    const eje=new THREE.Vector3(-5,-8,5).normalize();
    const volumen = new THREE.CylinderGeometry(.22,1.37,12,18,1,true);
    const m=new THREE.ShaderMaterial({
      uniforms:u,transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,
      vertexShader:`
        varying float v,centro;
        void main(){
          vec4 mv=modelViewMatrix*vec4(position,1.);
          v=uv.y;centro=dot(normalize(normalMatrix*normal),normalize(-mv.xyz));
          gl_Position=projectionMatrix*mv;
        }`,
      fragmentShader:`
        uniform float ocaso;
        varying float v,centro;
        void main(){
          float f=pow(max(0.,centro),2.)*sin(v*3.14159);
          gl_FragColor=vec4(1.,.54,.22,f*.34*(1.-smoothstep(1.,3.8,ocaso)));
        }`
    });
    const rayo=new THREE.Mesh(volumen,m);
    rayo.quaternion.setFromUnitVectors(new THREE.Vector3(0,-1,0),eje);
    rayo.position.set(9.3+i*2.68,7.8,-21+i*.74);
    plaza.add(rayo);
  }
}
