import * as THREE from 'three';
import { altoLuces, type neones } from './neones';

type Calle=ReturnType<typeof neones>;
type Vitrina=[number,number,number,number,number];
type Lampara=[number,number,number,number,number];
const ancho=320, fondo=320;

// Cada celda guarda el tramo de escaparate y la farola que la atraviesan.
// Tras la cuadrícula hay cuatro texeles por tramo con el plano de fachada
// y los dos rótulos cercanos. Todos los cristales usan la misma tabla.
function reflejos(vitrinas:Vitrina[],farolas:Lampara[],calle:Calle){
  const datos=new Float32Array(4*ancho*(fondo+Math.ceil(vitrinas.length*4/ancho)));
  function celda(x:number,z:number){
    return 4*((Math.floor(x)+64)+ancho*(Math.floor(z)+32));
  }
  for(const [i,[x,z,u,v,tipo]] of vitrinas.entries()){
    const w=Math.hypot(u-x,v-z), a=(u-x)/w,b=(v-z)/w;
    if(x< -58||x>250||z< -27||z>282)continue;
    const base=ancho*fondo+4*i;
    datos.set([x,z,a,b,w,tipo,0,0],4*base);
    const carteles=calle.letreros.map(([p,y,q,ang,dx,dy],j)=>{
      const s=(p-x)*a+(q-z)*b,t=(q-z)*a-(p-x)*b;
      const peso=Math.abs(t)<2.4 && a*Math.cos(ang)-b*Math.sin(ang)>.75 &&
        s>-1.8 && s<w+2.4 ? dx*dy/(1+.14*(s-w*.5)**2) : 0;
      return {j,peso,s,y,dx,dy};
    }).filter(r=>r.peso>0).sort((m,n)=>n.peso-m.peso);
    for(const [k,r] of carteles.slice(0,2).entries()){
      datos[4*base+6+k]=calle.celdas[r.j]+1;
      datos.set([r.s,r.y,r.dx,r.dy],4*(base+2+k));
    }
    for(let s=-1.4;s<w+2.1;s+=.5)for(let t=-1.8;t<=1.8;t+=.5){
      datos[celda(x+a*s-b*t,z+b*s+a*t)]=base;
    }
  }
  for(const [x,y,z] of farolas){
    if(x< -58||x>250||z< -27||z>282)continue;
    for(let i=-3;i<=3;i++)for(let j=-3;j<=3;j++){
      datos.set([x,y,z],celda(x+i,z+j)+1);
    }
  }
  const tabla=new THREE.DataTexture(datos,ancho,datos.length/(4*ancho),THREE.RGBAFormat,THREE.FloatType);
  tabla.needsUpdate=true;
  return tabla;
}

export function ventanales(datos:THREE.Object3D['userData'],calle:Calle,tiendas:THREE.Texture,grano:THREE.Texture){
  const tabla=reflejos(JSON.parse(datos.vitrinas),JSON.parse(datos.farolas),calle);
  const comun=`
    varying vec3 puntoVidrio,frenteVidrio,hoja;
  `;
  const fragmento=comun+`
    uniform highp sampler2D manzanas;
    uniform sampler2D locales,letras,gotas,luzCalle;
    float ruidoVidrio(vec2 v){
      vec3 a=fract(vec3(v.xyx)*vec3(.1031,.103,.0973));
      a+=dot(a,a.yzx+33.33);
      return fract((a.x+a.y)*a.z);
    }
    vec4 tramo(int i){return texelFetch(manzanas,ivec2(i%${ancho},i/${ancho}),0);}
    vec3 luz(vec2 p){
      return texture2D(luzCalle,(p+vec2(64.,32.))/vec2(320.,${altoLuces.toFixed(1)})).rgb;
    }
    vec3 enfrente(vec2 pos,vec4 ficha,int base){
      vec2 uv=vec2(pos.x/ficha.x,(pos.y-.16)/2.55);
      vec3 c=vec3(.024,.023,.053);
      if(min(uv.x,uv.y)>0. && max(uv.x,uv.y)<1.){
        vec2 q=vec2(mod(ficha.y,2.),floor(ficha.y*.5))*.5+.005;
        vec2 st=vec2(.49*uv.x,.49-uv.y*(ficha.y>2.5?.368:.49));
        c=textureLod(locales,q+st,2.25).rgb*1.75;
      }else if(pos.y>3.6){
        vec2 p=pos*vec2(.89,1./3.18);
        vec2 d=abs(fract(p)-.5);
        float mascara=(1.-smoothstep(.37,.42,d.x))*(1.-smoothstep(.24,.3,d.y));
        float f=ruidoVidrio(floor(p)+float(base));
        c+=mascara*mix(vec3(.17,.38,.65),vec3(.74,.39,.16),step(.68,f))*f*f;
      }
      for(int k=0;k<2;k++){
        float indice=ficha[2+k]-1.;
        if(indice<0.)continue;
        vec4 rotulo=tramo(base+2+k);
        vec2 r=(pos-rotulo.xy)/rotulo.zw;
        if(max(abs(r.x),abs(r.y))<.499){
          vec2 q=vec2(mod(indice,${calle.filas}.),floor(indice/${calle.filas}.))+.5;
          vec2 st=(q*${calle.lado}.+vec2(r.x,-r.y)*${calle.lado-4}.)/${calle.tamano}.;
          c=textureLod(letras,vec2(st.x,1.-st.y),1.1).rgb*2.7;
        }
      }
      return c;
    }
    // Intersección con el local real de la otra acera. Cuando la visual cae
    // sobre la calzada, la imagen secundaria se diluye en el asfalto mojado.
    vec3 calleReflejada(vec3 p,vec3 r,float veta){
      vec2 ray=normalize(r.xz);
      float pendiente=r.y/max(.05,length(r.xz));
      float suelo=pendiente<-.01?-p.y/pendiente:100.;
      vec3 ambiente=luz(p.xz+ray*min(12.,suelo));
      vec3 fondo=vec3(.018,.033,.059)+ambiente*.24;
      vec3 destello=vec3(0.);
      if(p.y>19. || p.z>284.)return fondo;
      for(int i=0;i<12;i++){
        float paso=2.3+float(i)*2.37;
        vec2 q=p.xz+ray*paso;
        if(q.x< -64. || q.x>=256. || q.y< -32. || q.y>=288.)break;
        vec4 fila=texelFetch(manzanas,ivec2(floor(q)+vec2(64.,32.)),0);
        if(fila.z>0.){
          vec2 d=fila.yw-p.xz;
          float t=dot(d,ray);
          float y=p.y+pendiente*t;
          vec2 foco=vec2(length(d-ray*t),abs(y)-fila.z);
          float dist=dot(foco,foco);
          if(t>0.)destello=max(destello,vec3(1.,.72,.42)*(3.5*exp(-dist*6.)+.51*exp(-dist*.72))*(y<0.?.28:1.));
        }
        if(fila.x<1.)continue;
        int base=int(fila.x);
        vec4 eje=tramo(base);
        vec2 normalCalle=vec2(-eje.w,eje.z);
        float ang=dot(normalCalle,ray);
        if(ang>-.13)continue;
        float t=dot(eje.xy-p.xz,normalCalle)/ang;
        if(t<1.6 || abs(t-paso)>4.)continue;
        float y=p.y+t*pendiente;
        float x=dot(p.xz+ray*t-eje.xy,eje.zw);
        vec4 ficha=tramo(base+1);
        if(x< -1.6 || x>ficha.x+2.3 || abs(y)>18.)continue;
        vec3 fachada=enfrente(vec2(x,abs(y)),ficha,base);
        fondo=mix(fondo,fachada,(y<0.?.39*veta:1.)*(1.-smoothstep(19.,30.,t)));
        break;
      }
      return fondo+destello;
    }
    // Habitación aparente tras el vidrio. La pared del fondo se desplaza
    // con el observador y las lamas permanecen en el plano de la ventana.
    vec3 interior(vec2 uv,vec2 vista,vec3 tinte,float semilla,bool moderno){
      float id=ruidoVidrio(vec2(semilla,3.));
      float habitaciones=moderno?3.:2.;
      vec2 p=vec2(uv.x*habitaciones,uv.y);
      float azar=ruidoVidrio(vec2(floor(p.x),semilla));
      vec2 q=vec2(fract(p.x),p.y);
      vec2 pared=q+vista*(moderno?.24:.11);
      float techo=smoothstep(.761,.99,pared.y);
      float fondo=smoothstep(.0,.32,pared.y)*(1.-techo*.62);
      float canto=smoothstep(.0,.08,min(q.x,1.-q.x));
      float lampara=exp(-length((pared-vec2(.34+.4*azar,.71))*vec2(3.7,3.2)));
      float muebles=.14+.28*ruidoVidrio(vec2(floor(pared.x*6.),semilla));
      float silueta=smoothstep(muebles-.039,muebles+.039,pared.y);
      vec3 tono=mix(tinte,vec3(.36,.184,.079),moderno?step(.74,azar)*.67:.08);
      vec3 cuarto=tono*(.22+fondo*.62+lampara*1.86)*(.35+.65*silueta);
      if(moderno){
        float fluorescente=(1.-smoothstep(.014,.042,abs(pared.y-.829)))*smoothstep(.04,.21,min(pared.x,1.-pared.x));
        cuarto+=vec3(.49,.68,.93)*fluorescente;
        float alto=.96-.67*azar;
        float persiana=smoothstep(alto,alto+.026,q.y);
        cuarto=mix(cuarto,tono*(.36+.235*sin(uv.y*171.)),persiana*.86);
        cuarto*=.5+.5*canto;
      }else{
        float tela=.5+.5*cos(uv.x*118.+.4*sin(uv.y*6.));
        cuarto=mix(cuarto,tono*(.59+.32*tela),.76*(1.-smoothstep(.08,.174,min(uv.x,1.-uv.x))));
        cuarto=mix(cuarto,tinte,.19);
      }
      return cuarto*(.48+.64*id)*(.36+.83*smoothstep(.13,.33,azar));
    }
    vec3 cristal(vec3 color,bool tienda){
      vec3 p=puntoVidrio;
      vec3 n=normalize(frenteVidrio);
      vec3 eje=vec3(n.z,0.,-n.x);
      vec3 v=normalize(cameraPosition-p);
      float nv=clamp(dot(n,v),0.,1.);
      vec2 st=vec2(dot(p,eje),p.y);
      vec2 uv=hoja.xy;
      bool oficina=hoja.z>1.5;
      float semilla=floor(dot(p,n)*2.)+13.*floor((p.y+.11)/3.18);
      vec3 detalle=texture2D(gotas,st*vec2(1.14,.13)).rgb;
      vec2 g=st*69.;
      vec2 gotasUV=fract(g)-.5;
      float tam=ruidoVidrio(floor(g));
      gotasUV.x+=(tam-.5)*.4;
      gotasUV.y*=.64;
      float agua=(1.-smoothstep(.011,.045,dot(gotasUV,gotasUV)))*step(.75,tam)*(1.-smoothstep(.31,1.1,length(fwidth(g))));
      vec2 distorsion=(detalle.xy-.5)*.009+gotasUV*agua*.73;
      vec3 r=reflect(-v,normalize(n+eje*distorsion.x+vec3(0.,distorsion.y,0.)));
      vec3 imagen=calleReflejada(p,r,detalle.g+.34);
      float borde=pow(1.-nv,3.);
      float marco=min(min(uv.x,1.-uv.x)*2.,min(uv.y,1.-uv.y));
      vec3 dentro=tienda?color*.874:interior(uv,vec2(-dot(v,eje),-v.y),color,semilla,oficina);
      float brillo=tienda?.45:oficina?.47:.12;
      float velo=(brillo+.42*borde)*(.71+.45*detalle.r);
      if(tienda){
        // Los paños laterales tienen más reflejo que la entrada central.
        float central=1.-smoothstep(.17,.29,abs(uv.x-.5));
        velo*=.329+.671*central;
        dentro*=.94-.26*central+.19*detalle.r;
      }
      vec3 finalVidrio=dentro*(1.-.41*velo)+imagen*velo;
      finalVidrio+=luz(p.xz)*(.009+.021*detalle.b)+agua*.034;
      if(tienda){
        float dintel=smoothstep(.702,.886,uv.y);
        finalVidrio=mix(finalVidrio,color*.82,dintel);
        finalVidrio*=.76+.24*smoothstep(.02,.19,uv.y);
      }
      return finalVidrio*(.54+.46*smoothstep(0.,.097,marco))*(.97-.18*smoothstep(.7,1.,uv.y));
    }
  `;
  function material(tienda:boolean){
    const m=new THREE.MeshBasicMaterial({vertexColors:!tienda,map:tienda?tiendas:null,toneMapped:false});
    m.onBeforeCompile=s=>{
      Object.assign(s.uniforms,{manzanas:{value:tabla},locales:{value:tiendas},letras:{value:calle.rotulos.map},
        gotas:{value:grano},luzCalle:{value:calle.luces}});
      s.vertexShader=comun+(tienda?'':'attribute vec3 _cristal;\n')+s.vertexShader.replace('#include <begin_vertex>',`
        #include <begin_vertex>
        puntoVidrio=(modelMatrix*vec4(position,1.)).xyz;
        frenteVidrio=mat3(modelMatrix)*normal;
        ${tienda?`float alto=uv.x>.5 && uv.y>.5?.368:.49;
          hoja=vec3((mod(uv.x,.5)-.005)/.49,(.495-mod(uv.y,.5))/alto,1.);`:'hoja=_cristal;'}`);
      s.fragmentShader=fragmento+s.fragmentShader.replace('#include <opaque_fragment>',`
        if(hoja.z>2.5){
          float centro=1.-abs(hoja.y-.5)*2.;
          float varilla=abs(fract(hoja.y*20.)-.5);
          vec3 papel=mix(vec3(.39,.021,.006),vec3(1.,.243,.046),centro);
          vec2 trama=vec2(puntoVidrio.x+puntoVidrio.z,puntoVidrio.y);
          float fibra=texture2D(gotas,trama*2.).g;
          outgoingLight=papel*(.72+.51*fibra)*(.64+.36*smoothstep(.025,.146,varilla));
        }else if(hoja.z>.5 && gl_FrontFacing)outgoingLight=cristal(outgoingLight,${tienda});
        #include <opaque_fragment>`);
    };
    return m;
  }
  return {ventanas:material(false),escaparates:material(true)};
}
