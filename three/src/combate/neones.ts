import * as THREE from 'three';
import barrio from './barrio.json';

// Ocho píxeles por metro y margen para el halo de la última luminaria.
export const altoLuces=barrio.suburbio.camino.at(-1)![0]+56;

type Rotulo=[number,number,number,number,number,number,string,number,number,number];
type Luz=[number,number,number,number,number,number,number];
const color=(r:number,g:number,b:number)=>new THREE.Color(r,g,b).getStyle();

// Atlas de carteles. Las dos caras de cada banderola tienen lectura independiente.
export function neones(escena:THREE.Scene, datos:THREE.Object3D['userData'],visibilidad:Float32Array) {
  const carteles:Rotulo[]=JSON.parse(datos.rotulos);
  const luces:Luz[]=JSON.parse(datos.luces);
  const atlas=document.createElement('canvas');
  // Un solo dibujo por texto, color y proporción. La calle y ambos tipos
  // de reflejo comparten los índices de estas celdas de mayor resolución.
  const unicos=new Map<string,number>();
  const celdas=carteles.map(([,,,,w,h,texto,r,g,b])=>{
    const clave=[texto,r,g,b,Math.round(8*Math.log(w/h))].join('/');
    if(!unicos.has(clave))unicos.set(clave,unicos.size);
    return unicos.get(clave)!;
  });
  const dibujados=new Set<number>();
  const tamano=3072;
  atlas.width=atlas.height=tamano;
  const ctx=atlas.getContext('2d')!;
  const posiciones:number[]=[], uv:number[]=[], indices:number[]=[];
  const filas=Math.ceil(Math.sqrt(unicos.size)), lado=Math.floor(atlas.width/filas);
  for (const [i,[x,y,z,a,w,h,texto,r,g,b]] of carteles.entries()) {
    const id=celdas[i];
    const u=id%filas*lado,v=Math.floor(id/filas)*lado;
    if(!dibujados.has(id)){
      dibujados.add(id);
      const tinta=color(r,g,b);
      ctx.save();
      ctx.translate(u+lado/2,v+lado/2);
      ctx.scale((lado-4)/256,(lado-4)/256);
      ctx.shadowColor=ctx.strokeStyle=ctx.fillStyle=tinta;
      if (texto==='紋') {
        // Tres tomoe en torno al vacío central.
        ctx.shadowBlur=6;
        ctx.lineWidth=7;
        ctx.beginPath(); ctx.arc(0,0,117,0,Math.PI*2); ctx.stroke();
        for(let k=0;k<3;k++) {
          ctx.beginPath(); ctx.arc(0,-63,29,0,Math.PI*1.5);
          ctx.bezierCurveTo(65,-92,94,-33,87,21);
          ctx.bezierCurveTo(72,-25,49,-44,16,-39);
          ctx.closePath(); ctx.fill();
          ctx.rotate(Math.PI*2/3);
        }
      } else {
        const n=texto.length,vertical=h>w;
        ctx.fillStyle='#100e1d';ctx.fillRect(-128,-128,256,256);
        ctx.fillStyle=color(.024*r,.024*g,.024*b);
        ctx.fillRect(-122,-122,244,244);
        ctx.lineWidth=3;ctx.shadowBlur=2;ctx.strokeRect(-121,-121,242,242);
        const mitad=Math.min(w/h,h/w);
        const paso=Math.min(215/n,300*mitad);
        const ancho=Math.min(1,1.13*h/w), alto=Math.min(1,1.13*w/h);
        const ajuste=Math.min(1,.92/(n*mitad));
        ctx.scale(ancho*ajuste,alto*ajuste);
        ctx.font='600 181px "Hiragino Sans", "Yu Gothic", sans-serif';
        ctx.textAlign='center';ctx.textBaseline='middle';
        for (let j=0;j<n;j++) {
          const d=(j-(n-1)/2)*paso/((vertical?alto:ancho)*ajuste);
          ctx.fillStyle=tinta;ctx.shadowBlur=8;
          ctx.fillText(texto[j],vertical?0:d,vertical?d:0);
          ctx.fillStyle=color(.27+.73*r,.27+.73*g,.27+.73*b);ctx.shadowBlur=0;
          ctx.fillText(texto[j],vertical?0:d,vertical?d:0);
        }
      }
      ctx.restore();
    }
    for(const [s,t] of [[0,0],[1,0],[1,1],[0,1]]) {
      posiciones.push(x+Math.cos(a)*(s-.5)*w,y+(t-.5)*h,z-Math.sin(a)*(s-.5)*w);
      uv.push((u+2+s*(lado-4))/tamano,1-(v+2+(1-t)*(lado-4))/tamano);
    }
    for(const k of [0,1,2,0,2,3]) indices.push(4*i+k);
  }
  const mapa=new THREE.CanvasTexture(atlas);
  mapa.colorSpace=THREE.SRGBColorSpace; mapa.anisotropy=8;
  const geom=new THREE.BufferGeometry();
  geom.setAttribute('position',new THREE.Float32BufferAttribute(posiciones,3));
  geom.setAttribute('uv',new THREE.Float32BufferAttribute(uv,2));
  geom.setIndex(indices);
  const rotulos=new THREE.MeshBasicMaterial({map:mapa,alphaTest:.2,toneMapped:false});
  escena.add(new THREE.Mesh(geom,rotulos));

  // Una textura para la luz indirecta y un solo dibujo para la bruma en torno a los focos.
  const lienzo=document.createElement('canvas');
  lienzo.width=320*8;lienzo.height=altoLuces*8;
  const c=lienzo.getContext('2d')!;
  c.fillStyle='black';c.fillRect(0,0,lienzo.width,lienzo.height);
  c.globalCompositeOperation='lighter';
  const halos=new THREE.InstancedMesh(new THREE.PlaneGeometry(),new THREE.ShaderMaterial({
    transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,uniforms:{visibilidad:{value:visibilidad}},
    vertexShader:`
      varying vec2 coord; varying vec3 tinte;uniform float visibilidad[${visibilidad.length}];
      void main(){
        coord=position.xy*2.;
        vec4 v=modelViewMatrix*instanceMatrix[3];
        v.xy+=position.xy*instanceMatrix[0].x;
        tinte=instanceColor*(1.-smoothstep(22.,80.,-v.z));
        if(cameraPosition.y>0.)tinte*=visibilidad[int(instanceMatrix[1].x)];
        gl_Position=projectionMatrix*v;
      }`,
    fragmentShader:`
      varying vec2 coord;varying vec3 tinte;
      void main(){
        float d=length(coord);
        float p=pow(max(0.,1.-d),3.);
        gl_FragColor=vec4(tinte,p*.57);
        #include <colorspace_fragment>
      }`
  }),luces.length);
  const matrix=new THREE.Matrix4();
  let count=0,farola=0;
  for(const [x,y,z,r,g,b,d] of luces) {
    const a=(x+64)*8, v=(z+32)*8, radio=d*8;
    const grad=c.createRadialGradient(a,v,0,a,v,radio);
    const potencia=d===7?.87:d>6?.42:.47;
    for(const f of [0,.28,.61,1]) grad.addColorStop(f,color(r,g,b).replace('rgb(','rgba(').replace(')',','+potencia*(1-f)**2+')'));
    c.fillStyle=grad;c.fillRect(a-radio,v-radio,radio*2,radio*2);
    if (d===4 || d===5 && y===1) continue;
    const diametro=d===7?5.7:d*.87;
    matrix.makeScale(diametro,diametro,diametro).setPosition(x,y,z);
    // El shader solo usa el diámetro y la posición. La segunda columna guarda el índice.
    matrix.elements[4]=d===7?++farola:0;
    halos.setMatrixAt(count,matrix);
    halos.setColorAt(count++,new THREE.Color(r,g,b).multiplyScalar(d===7?1:d===5.71?.34:.55));
  }
  halos.count=count;
  escena.add(halos);
  const reflejo=new THREE.CanvasTexture(lienzo);
  reflejo.flipY=false;
  return {luces:reflejo,rotulos,letreros:carteles,emisores:luces,filas,lado,tamano,celdas};
}
