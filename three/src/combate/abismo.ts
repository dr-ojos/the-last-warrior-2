import * as THREE from 'three';
import type { Ambiente } from './ambiente';

// Un solo mapa periódico compartido. Las octavas finas se filtran con la
// distancia para que al desplazarse la cámara la bruma no chisporrotee.
function turbulencia() {
  const lado=512;
  const campo=new Float32Array(lado*lado);
  let estado=8761;
  const suave=(x:number)=>x*x*(3-2*x);
  for(let n=8,a=.49;n<=256;n*=2,a*=.54) {
    const valores=Float32Array.from({length:n*n},()=>{
      estado=(Math.imul(estado,1664525)+1013904223)>>>0;
      return estado/4294967296-.5;
    });
    for(let j=0;j<lado;j++){
      const y=j*n/lado, b=Math.floor(y), f=suave(y-b);
      const k=b*n,l=((b+1)%n)*n;
      for(let i=0;i<lado;i++){
        const x=i*n/lado,u=Math.floor(x),v=(u+1)%n,t=suave(x-u);
        campo[j*lado+i]+=a*((1-f)*(valores[k+u]*(1-t)+valores[k+v]*t)+f*(valores[l+u]*(1-t)+valores[l+v]*t));
      }
    }
  }
  const mapa=new THREE.DataTexture(Uint8Array.from(campo,q=>THREE.MathUtils.clamp(128+q*330,0,255)),lado,lado,THREE.RedFormat);
  mapa.wrapS=mapa.wrapT=THREE.RepeatWrapping;
  mapa.magFilter=THREE.LinearFilter;
  mapa.minFilter=THREE.LinearMipmapLinearFilter;
  mapa.generateMipmaps=true;
  mapa.needsUpdate=true;
  return mapa;
}

// Las pilas y los templos son geometría opaca. Cada banco solo cubre los
// fragmentos que están detrás, también al mover la cámara o cambiar el zoom.
export function abismo(raiz:THREE.Group,u:Ambiente['u']) {
  const uniformes={tiempo:u.tiempo,ocaso:u.ocaso,bruma:{value:turbulencia()}};
  const nube=new THREE.ShaderMaterial({
    transparent:true,depthWrite:false,uniforms:uniformes,
    vertexShader:/* glsl */`
      varying vec3 punto;
      varying float cota;
      uniform float tiempo;
      void main(){
        punto=(modelMatrix*vec4(position,1.)).xyz;
        cota=punto.y;
        punto.y+=min(3.,-.19*cota)*(sin(punto.x*.13+punto.z*.036+tiempo*.22)+.43*cos(punto.z*.21-tiempo*.19));
        gl_Position=projectionMatrix*viewMatrix*vec4(punto,1.);
      }`,
    fragmentShader:/* glsl */`
      varying vec3 punto;
      varying float cota;
      uniform float tiempo,ocaso;
      uniform sampler2D bruma;
      void main(){
        float fondo=smoothstep(3.,94.,-cota);
        vec2 viento=vec2(-.61,1.)*tiempo*mix(1.06,.45,fondo);
        vec2 q=(punto.xz+viento)*vec2(.014,.0085)*mix(1.45,.48,fondo)+cota*vec2(.071,.097);
        vec2 remolino=vec2(texture2D(bruma,q*.55).r,texture2D(bruma,q.yx*.73+.003*tiempo).r)-.5;
        q+=remolino*.074;
        float grande=texture2D(bruma,q).r;
        float h=grande*.67+texture2D(bruma,q*2.22-.009*tiempo).r*.24+
          texture2D(bruma,q*5.1+remolino*.17).r*.09;
        float masa=smoothstep(.43-.21*fondo,.71-.16*fondo,h);
        float luz=smoothstep(.21,.77,h+.46*remolino.y);
        float contra=smoothstep(.34,.78,texture2D(bruma,q*.31+.037).r+.18*remolino.x);
        vec3 tono=mix(vec3(.055,.071,.154),vec3(.49,.50,.76),luz);
        tono+=contra*vec3(.33,.097,.035)*(.32+.68*luz);
        tono*=1.-.54*fondo;
        tono*=1.-.112*ocaso;
        float peso=mix(.32,.75,fondo)*masa;
        if(cota< -90.) peso=.995;
        float disipa=smoothstep(12.,39.,punto.z)*(1.-smoothstep(173.,247.,distance(punto,cameraPosition)));
        gl_FragColor=vec4(tono,peso*disipa);
      }`
  });
  const plano=new THREE.PlaneGeometry(364,354,100,96);
  for(const [i,y] of [-112,-78,-54,-38,-24,-13,-5].entries()){
    const m=new THREE.Mesh(plano,nube);
    m.rotation.x=-Math.PI/2;
    m.position.set(-45,y,107);
    m.renderOrder=-18+i;
    m.name='bruma_abismo_'+i;
    raiz.add(m);
  }

  // Las caras superiores conservan un filo cálido del ocaso. Las bases se
  // enfrían y pierden contraste antes de desaparecer en la capa más profunda.
  return new THREE.ShaderMaterial({
    vertexColors:true,uniforms:uniformes,
    vertexShader:/* glsl */`
      varying vec3 p,tinte;
      void main(){
        p=(modelMatrix*vec4(position,1.)).xyz;
        float sol=max(0.,dot(normal,normalize(vec3(-.48,.73,-.58))));
        tinte=vec3(.036,.038,.103)+color.rgb*vec3(.26,.26,.38);
        tinte+=vec3(.51,.278,.162)*sol*(.55+color.r);
        gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);
      }`,
    fragmentShader:/* glsl */`
      varying vec3 p,tinte;
      uniform sampler2D bruma;
      uniform float tiempo,ocaso;
      void main(){
        float profundidad=smoothstep(35.,138.,distance(cameraPosition,p));
        float velo=texture2D(bruma,p.xz*.013+vec2(.004,-.008)*tiempo+p.y*.0019).r;
        float niebla=smoothstep(.36,.81,velo+profundidad*.33);
        vec3 gris=mix(vec3(.19,.205,.361),vec3(.51,.425,.63),velo);
        vec2 piedra=(p.xz+p.y*vec2(.63,.35))*.071;
        float veta=texture2D(bruma,piedra).r+.42*texture2D(bruma,piedra*4.).r;
        vec3 c=mix(tinte*(.61+.49*veta),gris,.055+.32*profundidad+.42*niebla);
        gl_FragColor=vec4(c*(1.-.42*profundidad)*(1.-.1*ocaso),1.);
      }`
  });
}
