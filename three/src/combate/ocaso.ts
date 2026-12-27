// Acabado de la plaza. Los colores de cantera y el relieve vienen del GLB.
import * as THREE from 'three';
import { Reflector } from 'three/addons/objects/Reflector.js';

export async function cielo() {
  const mapa = await new THREE.TextureLoader().loadAsync(import.meta.env.BASE_URL + 'cielo/ocaso.png');
  mapa.colorSpace = THREE.SRGBColorSpace;
  mapa.wrapS = THREE.MirroredRepeatWrapping;
  const esfera = new THREE.Mesh(new THREE.SphereGeometry(150, 48, 24), new THREE.ShaderMaterial({
    uniforms: { mapa: { value: mapa } },
    side: THREE.BackSide, depthWrite: false, toneMapped: false,
    vertexShader: /* glsl */`
      varying vec3 d;
      void main() {
        d = position;
        gl_Position = projectionMatrix * vec4(mat3(viewMatrix)*position,1.);
      }`,
    fragmentShader: /* glsl */`
      varying vec3 d;
      uniform sampler2D mapa;
      void main(){
        vec3 n = normalize(d);
        float a = atan(n.x,-n.z);
        float h = .13 + 1.36*asin(n.y);
        // La mitad opuesta a la puesta de sol sólo prolonga las nubes laterales.
        float u = .45 + .263*a;
        vec3 c = mix(textureLod(mapa,vec2(u+1.65248,h),0.).rgb,
                     textureLod(mapa,vec2(u,h),0.).rgb,smoothstep(-3.13,-2.45,a));
        c *= 1.-.28*smoothstep(1.25,3.14,abs(a));
        c = mix(c,vec3(.003,.007,.085),smoothstep(.86,1.14,h));
        gl_FragColor = vec4(c,1.);
        #include <colorspace_fragment>
      }`
  }));
  esfera.frustumCulled = false;
  esfera.renderOrder = 5;
  return esfera;
}

// Textura periódica con poro fino, vetas de varios tamaños y fisuras ramificadas.
// Se crea una vez para compartir el mismo grano entre muros y suelo.
function cantera() {
  const lado = 1024;
  const lienzo = document.createElement('canvas');
  lienzo.width = lienzo.height = lado;
  const ctx = lienzo.getContext('2d')!;
  let semilla = 28413;
  const azar = () => (semilla = Math.imul(semilla,1664525)+1013904223 >>> 0) / 4294967296;
  function grieta(x: number, y: number, a: number, n: number, grosor: number) {
    for (let i=0; i<n; i++) {
      const t = a + (azar()-.5)*1.86, d = azar()*8+1;
      ctx.beginPath();
      ctx.lineWidth = grosor*(1-i/n)+.3;
      ctx.moveTo(x,y);
      x += Math.cos(t)*d; y += Math.sin(t)*d;
      ctx.lineTo(x,y); ctx.stroke();
      if (grosor>1.2 && azar()<.10) grieta(x,y,a+(azar()<.5?-1:1),Math.floor(n*.38),grosor*.5);
      if (x<5 || x>lado-5 || y<5 || y>lado-5) break;
    }
  }
  for (let i=0; i<32; i++) grieta(azar()*lado,azar()*lado,azar()*6.28,12+azar()*53,1+azar()*2.5);
  const pix = ctx.getImageData(0,0,lado,lado).data;
  const datos = new Uint8Array(pix.length);
  for (let i=0; i<pix.length; i+=4) {
    datos[i] = azar()*256; datos[i+1] = azar()*256; datos[i+2] = azar()*256; datos[i+3] = pix[i+3];
  }
  const tex = new THREE.DataTexture(datos,lado,lado);
  tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
  tex.generateMipmaps = true;
  tex.magFilter = THREE.LinearFilter;
  tex.minFilter = THREE.LinearMipmapLinearFilter;
  tex.anisotropy = 4;
  tex.needsUpdate = true;
  return tex;
}
const ruido = cantera();
const caliza = new THREE.TextureLoader().loadAsync(import.meta.env.BASE_URL + 'piedra/caliza.png');
export async function piedra() {
  const textura = await caliza;
  textura.wrapS = textura.wrapT = THREE.MirroredRepeatWrapping;
  textura.anisotropy = 8;
  return textura;
}
const relieve = /* glsl */`
  uniform sampler2D veta, caliza;
  vec3 textura(vec2 p, vec3 grano) {
    vec2 uv = p*.31 + (grano.gb-.5)*.026;
    return mix(texture2D(caliza,uv).rgb,texture2D(caliza,uv.yx*.45+.36).rgb,.28);
  }
  vec3 farol(vec3 P, vec3 N) {
    // Doce luces idénticas distribuidas en círculo, una sola evaluación por píxel.
    float a = (floor(atan(P.x,-P.z)*1.909859+.02)+.48)*.523599;
    vec3 L = vec3(13.25*sin(a),1.32,-13.25*cos(a))-P;
    float d = dot(L,L);
    return vec3(2.9,.77,.15)*max(0.,dot(N,normalize(L)))/(.24+d*d*.44);
  }
  varying vec3 sitio;
  vec3 grano(vec2 p){
    return texture2D(veta,p*.0019).rgb*.35 + texture2D(veta,p*.0077).rgb*.28
         + texture2D(veta,p*.034).rgb*.22 + texture2D(veta,p*.131).rgb*.15;
  }
`;
function superficie(caliza: THREE.Texture) {
  const m = new THREE.MeshLambertMaterial({ vertexColors: true });
  m.onBeforeCompile = s => {
    s.uniforms.veta = { value: ruido };
    s.uniforms.caliza = { value: caliza };
    s.vertexShader = 'varying vec3 sitio;\n' + s.vertexShader.replace('#include <begin_vertex>', `
      #include <begin_vertex>
      sitio = (modelMatrix*vec4(position,1.)).xyz;`);
    s.fragmentShader = relieve + s.fragmentShader.replace('#include <normal_fragment_maps>', /* glsl */`
      vec3 N = inverseTransformDirection(normal, viewMatrix);
      vec2 p = abs(N.y)>.68 ? sitio.xz : abs(N.x)>abs(N.z) ? sitio.zy : sitio.xy;
      vec3 v = grano(p);
      vec3 cal = textura(p,v);
      float grieta = texture2D(veta,p*.127).a;
      float altura = cal.g - .16*grieta;
      vec3 dx = normalize(dFdx(-vViewPosition)), dy = normalize(dFdy(-vViewPosition));
      vec3 plano = dx*dFdx(altura) + dy*dFdy(altura);
      normal = normalize(normal - 1.7*(plano-normal*dot(plano,normal)));
      `).replace('#include <opaque_fragment>', /* glsl */`
      // El agua escurre por las caras verticales y ennegrece los pies de los fustes.
      float pie = 1.-smoothstep(.05,2.2,sitio.y+.58*(v.b-.5));
      float surco = grano(vec2(p.x*2.3,p.y*.17)).g;
      float liquen = smoothstep(.57,.77,v.g+.11*max(0.,N.y)+pie*.16+.18*(surco-.5));
      float erosion = smoothstep(.45,.61,cal.g+.09*(v.r-.5));
      vec3 piedra = mix(vec3(.74,.82,.93),vec3(1.54,1.31,1.04),erosion);
      piedra *= mix(vec3(1.),vec3(.26,.53,.33),liquen);
      piedra *= (.76+.46*v.r)*(1.-.73*grieta)*(1.-.49*pie);
      piedra *= .72+.38*smoothstep(.28,.57,surco);
      outgoingLight *= piedra;
      // Rebote rosa del horizonte, perfil dorado y luz local del farol más cercano.
      float canto = 1.-max(0.,dot(normalize(vViewPosition),normal));
      float filo = smoothstep(.72,.95,canto)*max(0.,-N.z+.28*N.y-.15*N.x);
      float cielo = smoothstep(.2,10.,sitio.y);
      outgoingLight += diffuseColor.rgb*(vec3(.22,.049,.082)*cielo + vec3(.13,.15,.28)*max(0.,N.x));
      outgoingLight += vec3(.95,.28,.084)*filo*(.44+erosion);
      outgoingLight += farol(sitio,N)*diffuseColor.rgb;
      #include <opaque_fragment>`);
  };
  return m;
}

// Reflector calcula cámara y plano de corte. Conservamos la iluminación y sombras
// de Lambert sobre las losas, usando la imagen reflejada sólo en la cara mojada.
function pavimento(g: THREE.BufferGeometry, caliza: THREE.Texture) {
  g.rotateX(Math.PI/2);
  const espejo = new Reflector(g, { textureWidth: 960, textureHeight: 540, multisample: 0 });
  espejo.rotation.x = -Math.PI/2;
  espejo.receiveShadow = true;
  const { textureMatrix, tDiffuse } = (espejo.material as THREE.ShaderMaterial).uniforms;
  const m = new THREE.MeshLambertMaterial({ vertexColors: true });
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, { veta: { value: ruido }, caliza: { value: caliza }, textureMatrix, tDiffuse });
    s.vertexShader = 'varying vec3 sitio; varying vec4 reflejo; uniform mat4 textureMatrix;\n' +
      s.vertexShader.replace('#include <begin_vertex>', `
        #include <begin_vertex>
        sitio = (modelMatrix * vec4(position,1.)).xyz;
        reflejo = textureMatrix * vec4(position,1.);`);
    s.fragmentShader = relieve + 'uniform sampler2D tDiffuse; varying vec4 reflejo;\n' +
      s.fragmentShader.replace('#include <opaque_fragment>', /* glsl */`
        vec2 p = sitio.xz;
        vec3 v = grano(p);
        vec3 cal = textura(p,v);
        vec4 detalle = texture2D(veta,p*.119);
        float fisura = max(detalle.a,texture2D(veta,p.yx*.073+.37).a*.78);
        float r = length(p);
        float ang = atan(p.y,p.x);
        // Cenefa de bronce y roseta solar erosionadas.
        float banda = min(min(abs(r-4.025),abs(r-8.11)),min(abs(r-1.39),abs(r-12.095)));
        float oro = 1.-smoothstep(.009,.021,abs(banda-.087));
        float rayos = abs(fract(ang*1.90986+.5)-.5);
        float emblema = min(abs(r-.29),abs(r-.36));
        float sol = max(1.-smoothstep(.012,.025,emblema),
          step(.41,r)*(1.-smoothstep(1.07,1.1,r+rayos*2.18)));
        oro = max(oro,sol)*smoothstep(.34,.54,v.b);
        vec3 N = inverseTransformDirection(normal,viewMatrix);
        float cara = smoothstep(.86,.995,N.y)*smoothstep(-.025,-.007,sitio.y);
        float agua = smoothstep(.31,.68,v.r*.67+v.g*.33+.64*(.46-cal.g));
        float brillo = pow(1.-max(0.,dot(normal,normalize(vViewPosition))),2.);
        vec2 uv = reflejo.xy/reflejo.w;
        vec2 onda = (v.gb-.5)*vec2(.036,.084)+(detalle.rg-.5)*vec2(.005,.014);
        uv += onda*(1.22-.97*agua);
        vec3 imagen = texture2D(tDiffuse,uv).rgb;
        vec2 ancho = vec2(.002,.009)*(1.-agua);
        imagen = imagen*.50 + .25*(texture2D(tDiffuse,uv+ancho).rgb+texture2D(tDiffuse,uv-ancho).rgb);
        vec3 base = outgoingLight*(.46+.94*v.b)*(1.-.32*agua);
        base += farol(sitio,N)*diffuseColor.rgb;
        base *= clamp((cal-vec3(.39,.445,.47))*3.15+1.,.26,1.65);
        base *= .54+.46*smoothstep(-.016,.001,sitio.y);
        base *= 1.-.48*smoothstep(11.9,15.,r);
        base = mix(base,vec3(.39,.166,.046)*(.7+v.r),oro*cara);
        float peso = cara*(.065+.50*agua+.31*brillo)*(.54+.84*detalle.b);
        outgoingLight = mix(base,imagen,clamp(peso,0.,.87))*(1.-.88*fisura);
        #include <opaque_fragment>`);
  };
  espejo.material = m;
  return espejo;
}

function halo() {
  const lienzo = document.createElement('canvas');
  lienzo.width = lienzo.height = 128;
  const ctx = lienzo.getContext('2d')!;
  const luz = ctx.createRadialGradient(64,64,0,64,64,64);
  luz.addColorStop(0,'#ffce87');
  luz.addColorStop(.2,'#ff8c40a6');
  luz.addColorStop(.47,'#ff532e42');
  luz.addColorStop(1,'#ff632000');
  ctx.fillStyle = luz;
  ctx.fillRect(0,0,128,128);
  const mapa = new THREE.CanvasTexture(lienzo);
  mapa.colorSpace = THREE.SRGBColorSpace;
  return new THREE.SpriteMaterial({ map: mapa, depthWrite: false, blending: THREE.AdditiveBlending, toneMapped: false });
}

export function viste(plaza: THREE.Group, caliza: THREE.Texture) {
  const torres: { o: THREE.Mesh; m: THREE.Material }[] = [];
  const muros = superficie(caliza), luzFarol = halo();
  const mallas: THREE.Mesh[] = [];
  plaza.traverse(o => { if (o instanceof THREE.Mesh) mallas.push(o); });
  for (const o of mallas) {
    if (o.name === 'suelo') {
      plaza.add(pavimento(o.geometry,caliza));
      o.removeFromParent();
      continue;
    }
    const luz = o.name.startsWith('ascua');
    const cerca = /^(columna|farol|ascua)/.test(o.name);
    const m = luz ? new THREE.MeshBasicMaterial({ color: new THREE.Color(4,1.16,.16) }) : cerca ? superficie(caliza) : muros;
    if (/^(hiedra|hierbas|estandartes)/.test(o.name)) {
      o.material = new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide });
    } else o.material = m;
    o.receiveShadow = !luz;
    o.castShadow = !luz && !o.name.startsWith('acropolis');
    if (luz) {
      const resplandor = new THREE.Sprite(luzFarol);
      resplandor.scale.setScalar(2.95);
      resplandor.onBeforeRender = () => { luzFarol.opacity = m.opacity; };
      o.add(resplandor);
    }
    if (cerca) torres.push({ o, m });
  }
  return torres;
}
