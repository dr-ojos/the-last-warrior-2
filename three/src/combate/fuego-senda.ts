import * as THREE from 'three';
import type { Ambiente } from './ambiente';

// El origen está sobre las brasas. Un mismo volumen, en metros, se observa
// desde la cámara del juego y desde la del reflejo en las losas.
const volumen = new THREE.BoxGeometry(3.2,3.7,3.2).translate(0,.57,0);

export function creaFuego(u: Ambiente['u']) {
  const material=new THREE.ShaderMaterial({
    uniforms:{tiempo:u.tiempo,viento:u.viento},
    transparent:true,depthWrite:false,premultipliedAlpha:true,toneMapped:false,
    vertexShader: /* glsl */`
      varying vec3 entrada, ojo;
      varying float fase;
      void main(){
        entrada=position;
        ojo=(inverse(modelViewMatrix)*vec4(0.,0.,0.,1.)).xyz;
        fase=dot(modelMatrix[3].xz,vec2(.73,1.91));
        gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);
      }`,
    fragmentShader: /* glsl */`
      varying vec3 entrada, ojo;
      varying float fase;
      uniform float tiempo,viento;
      uniform mat4 projectionMatrix,modelViewMatrix;
      // Un núcleo con tres lenguas más cortas, alimentadas desde el mismo
      // lecho. La corriente sube por ellas y solo mueve la punta.
      float lengua(vec2 q,float y,vec2 centro,float h,float radio) {
        float t=y/h;
        float pulso=5.*y-6.*tiempo+dot(centro,vec2(5.,8.))+fase;
        vec2 d=q-centro*(1.-.26*t)-.045*t*vec2(sin(pulso),cos(pulso*1.3));
        return (1.-t)*radio-length(d);
      }
      void main(){
        vec3 dir=normalize(entrada-ojo);
        float t=tiempo*5.1+fase;
        vec3 centro=vec3(0.,.49,0.)-entrada;
        float d=length(centro-dir*dot(centro,dir));
        float halo=exp(-2.35*d*d)*(1.-smoothstep(1.2,1.54,d));
        vec3 luz=halo*vec3(.125,.015,.001)*(.95+.05*sin(t));
        // Recortar la integración al interior del fuego, sin gastar muestras
        // en el halo. El resultado es independiente de la inclinación de vista.
        float opacidad=0.;
        float profundidad=dot(centro,dir)-.22;
        vec3 inv=(step(vec3(0.),dir)*2.-1.)/max(abs(dir),vec3(.00001));
        vec3 a=(vec3(-.8,0.,-.8)-entrada)*inv;
        vec3 b=(vec3(.8,1.98,.8)-entrada)*inv;
        vec3 ini=min(a,b), fin=max(a,b);
        float desde=max(ini.x,max(ini.y,ini.z));
        float hasta=min(fin.x,min(fin.y,fin.z));
        if(hasta>desde){
          float paso=(hasta-desde)/18.;
          vec3 p=entrada+dir*(desde+.5*paso);
          float materia=0., calor=0.;
          float altura=1.54+.16*sin(t)+.11*sin(1.83*t+.4);
          vec3 puntas=vec3(1.11,.91,1.19)+.24*sin(vec3(t*1.35,t*1.57,t*.92)+vec3(1.,3.,5.));
          for(int k=0;k<18;k++){
            float h=p.y;
            float onda=6.1*h-1.32*t;
            vec2 q=p.xz-h*(vec2(-.081,.059)*viento
                +.078*vec2(sin(onda),cos(onda*.86+fase))+.042*vec2(cos(onda*1.68),sin(onda*1.73)));
            float cuerpo=lengua(q,h,vec2(0.),altura,.325);
            cuerpo=max(cuerpo,lengua(q,h,vec2(-.19,.32),puntas.x,.15));
            cuerpo=max(cuerpo,lengua(q,h,vec2(.35,.07),puntas.y,.15));
            cuerpo=max(cuerpo,lengua(q,h,vec2(-.1,-.37),puntas.z,.152));
            cuerpo+=.031*sin(17.*q.x+onda)*cos(14.*q.y-onda*.91);
            if(cuerpo>-.026 && materia<.5) profundidad=desde+(float(k)+.5)*paso;
            materia+=smoothstep(-.051,.042,cuerpo);
            calor+=smoothstep(.018,.187,cuerpo);
            p+=dir*paso;
          }
          float llama=1.-exp(-paso*materia*5.);
          float nucleo=1.-exp(-paso*calor*3.3);
          // Las brasas llenan el fondo circular, también en vista cenital.
          if(dir.y<-.01){
            vec2 base=entrada.xz-dir.xz*entrada.y/dir.y;
            float radio=length(base);
            float grano=sin(26.*base.x+4.*sin(base.y*17.))*sin(41.*base.y+cos(base.x*25.));
            float ascua=(1.-smoothstep(.48,.55,radio))*(1.-llama);
            luz+=ascua*vec3(.81,.074,.004)*(.45+.28*grano+.16*sin(3.*t+grano*5.));
          }
          opacidad=llama*.91;
          luz+=vec3(1.42,.106,.003)*llama+vec3(.78,.85,.22)*nucleo;
        }
        // Probar la profundidad de la llama y no la de la caja que la contiene.
        // Así la piedra del borde o una columna cercana pueden ocultarla.
        vec4 clip=projectionMatrix*modelViewMatrix*vec4(entrada+dir*profundidad,1.);
        gl_FragDepth=.5+.5*clip.z/clip.w;
        gl_FragColor=vec4(luz,opacidad);
        #include <colorspace_fragment>
      }`
  });
  // Pavesas con trayectorias tridimensionales cortas arrastradas por el viento.
  const ascuas=new THREE.BufferGeometry();
  const semillas=[];
  for(let i=0;i<13;i++) semillas.push(Math.sin(i*2.4)*.37,i/13,Math.cos(i*2.4)*.37);
  ascuas.setAttribute('position',new THREE.Float32BufferAttribute(semillas,3));
  ascuas.boundingSphere=new THREE.Sphere(new THREE.Vector3(0,1.4,0),1.9);
  const chispas=new THREE.ShaderMaterial({
    uniforms:material.uniforms,transparent:true,depthWrite:false,
    blending:THREE.AdditiveBlending,toneMapped:false,
    vertexShader:`
      uniform float tiempo,viento;
      varying float brillo;
      void main(){
        float s=position.y*53.+modelMatrix[3].z;
        float t=fract(tiempo*(.53+.21*cos(s))+s);
        vec3 p=position;
        p.y=.18+(1.6+1.09*position.y)*t;
        p.xz+=t*(.23*vec2(sin(s+t*8.),cos(s+t*7.))+vec2(-.24,.31)*viento);
        vec4 vista=modelViewMatrix*vec4(p,1.);
        gl_Position=projectionMatrix*vista;
        brillo=sin(t*3.14159)*(.64+.3*sin(s+tiempo*9.));
        gl_PointSize=clamp((34.+33.*brillo)/max(1.,-vista.z),1.,6.);
      }`,
    fragmentShader:`
      varying float brillo;
      void main(){
        gl_FragColor=vec4(1.,.53,.12,brillo*(1.-smoothstep(.12,.49,length(gl_PointCoord-.5))));
      }`
  });
  return (faro:THREE.Mesh)=>{
    const fuego=new THREE.Mesh(volumen,material);
    fuego.name='fuego_senda';
    fuego.position.y=1.33;
    fuego.add(new THREE.Points(ascuas,chispas));
    faro.add(fuego);
  };
}
