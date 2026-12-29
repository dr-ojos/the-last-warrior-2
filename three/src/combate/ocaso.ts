// Acabado de la plaza. Los colores de cantera y el relieve vienen del GLB.
import * as THREE from 'three';
import { Reflector } from 'three/addons/objects/Reflector.js';

import { vegetacion } from './flora';
import { agrupaSectores, sombraDePiedra } from './sectores';
import { posicionSolar, type Ambiente } from './ambiente';
import { preparaOndas } from './ondas';
import { ambienteExterior, tejido, llama, lejania } from './santuario';

type Datos = Ambiente['u'];
export async function cielo(u:Datos) {
  const mapa = await new THREE.TextureLoader().loadAsync(import.meta.env.BASE_URL + 'cielo/tormenta.png');
  mapa.colorSpace = THREE.SRGBColorSpace;
  mapa.wrapS = THREE.MirroredRepeatWrapping;
  const esfera = new THREE.Mesh(new THREE.SphereGeometry(150, 48, 24), new THREE.ShaderMaterial({
    uniforms: { ...u, mapa: { value: mapa } },
    side: THREE.BackSide, depthWrite: false, toneMapped: false,
    vertexShader: /* glsl */`
      varying vec3 d;
      void main() {
        d = position;
        gl_Position = projectionMatrix * vec4(mat3(viewMatrix)*position,1.);
      }`,
    fragmentShader: /* glsl */`
      varying vec3 d;
      uniform sampler2D mapa; uniform float tiempo,ocaso;
      void main(){
        vec3 n = normalize(d);
        float a = atan(n.x,-n.z);
        float h = .244 + .918*asin(clamp(n.y,-1.,1.))+ocaso*.014;
        float noche = smoothstep(.6,4.,ocaso);
        float vel = smoothstep(.4,.61,h)*.012*sin(tiempo*.075+a*2.);
        h += .005*sin(a*9.+tiempo*.046)*smoothstep(.43,.7,h);
        // Mantener las proporciones del sol y cerrar la costura detrás de la plaza.
        float u = .514 + .261*a + .046*sin(a) + vel;
        float reverso = .203 + .113*atan(-n.x,n.z) + vel;
        vec3 c = mix(texture2D(mapa,vec2(u,h)).rgb,
                     texture2D(mapa,vec2(reverso,h+.042)).rgb,smoothstep(1.22,1.94,abs(a)));
        c = mix(c,vec3(.004,.006,.024),smoothstep(.79,1.03,h));
        c *= mix(vec3(.97,.83,1.05),vec3(.082,.14,.36),noche);
        c += vec3(.002,.004,.011)*noche;
        float cresta=dot(n,normalize(vec3(-.19,.15-.015*ocaso,-1.)));
        c += vec3(.34,.164,.066)*pow(max(0.,cresta),113.)*(1.-noche);
        float bruma = 1.-smoothstep(-.38,-.11,n.y);
        c = mix(c,mix(vec3(.108,.11,.175),vec3(.023,.027,.086),noche),bruma);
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
export const ruido = cantera();
export async function piedra() {
  const textura = await new THREE.TextureLoader().loadAsync(import.meta.env.BASE_URL + 'piedra/caliza.png');
  textura.wrapS = textura.wrapT = THREE.MirroredRepeatWrapping;
  textura.anisotropy = 8;
  return textura;
}
const relieve = /* glsl */`
  uniform sampler2D veta, caliza; uniform float tiempo,ocaso;
  vec3 textura(vec2 p, vec3 grano) {
    vec2 uv = p*.31 + (grano.gb-.5)*.026;
    return mix(texture2D(caliza,uv).rgb,texture2D(caliza,uv.yx*.45+.36).rgb,.28);
  }
  uniform vec4 brasas[8];
  vec3 brasero(vec3 P, vec3 N) {
    int k = int(floor((atan(P.x,-P.z)-.204)*1.11408460+.5))+4;
    vec4 fuego = brasas[clamp(k,0,7)];
    vec3 L = fuego.xyz-P;
    float d = dot(L,L);
    return fuego.w*vec3(4.9,1.38,.23)*max(0.,dot(N,normalize(L)))/(.61+d*d*.42);
  }
  varying vec3 sitio;
  vec3 grano(vec2 p){
    return texture2D(veta,p*.0019).rgb*.35 + texture2D(veta,p*.0077).rgb*.28
         + texture2D(veta,p*.034).rgb*.22 + texture2D(veta,p*.131).rgb*.15;
  }
`;
// En caliza y pavimento, una luz fuera de alcance o detrás de la normal
// aporta cero a ambos términos del material estándar. Evitar también PCF
// en las caras opuestas al sol. La tinta de los personajes sí las ilumina.
const lucesPiedra = THREE.ShaderChunk.lights_fragment_begin
  .replace('getPointLightInfo( pointLight, geometryPosition, directLight );', `
    // El destello de impacto suele estar apagado o fuera de alcance.
    directLight.visible = any(notEqual(pointLight.color,vec3(0.))) &&
      (pointLight.distance <= 0. || distance(pointLight.position,geometryPosition) <= pointLight.distance);
    directLight.color = vec3(0.);
    if (directLight.visible) {
      getPointLightInfo( pointLight, geometryPosition, directLight );
      directLight.visible = dot(geometryNormal, directLight.direction) > 0.;
    }`)
  .replace('getDirectionalLightInfo( directionalLight, directLight );', `
    getDirectionalLightInfo( directionalLight, directLight );
    directLight.visible = dot(geometryNormal, directLight.direction) > 0.;`)
  .replaceAll('RE_Direct( directLight,', 'if (directLight.visible && any(notEqual(directLight.color,vec3(0.)))) RE_Direct( directLight,');
// Las cinco muestras PCF tienen la misma rotación por píxel. El compilador
// puede resolver el disco sin rotar como constantes y hacer un solo seno y coseno.
const sombrasPiedra = THREE.ShaderChunk.shadowmap_pars_fragment
  .replace('float phi = interleavedGradientNoise( gl_FragCoord.xy ) * PI2;', `
    float phi = interleavedGradientNoise( gl_FragCoord.xy ) * PI2;
    mat2 giroPCF = mat2(cos(phi),sin(phi),-sin(phi),cos(phi));`)
  .replace(/vogelDiskSample\( ([0-4]), 5, phi \)/g, '(giroPCF * vogelDiskSample( $1, 5, 0. ))');
const ilumina = (fragmento: string) => fragmento
  .replace('#include <shadowmap_pars_fragment>', sombrasPiedra)
  .replace('#include <lights_fragment_begin>', lucesPiedra);

/** `musgo`: 0 para la piedra recién partida */
export function superficie(caliza: THREE.Texture, u:Datos, musgo = 1) {
  const m = new THREE.MeshStandardMaterial({ vertexColors: true });
  m.customProgramCacheKey = () => 'caliza' + musgo;
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms,u);
    s.uniforms.veta = { value: ruido };
    s.uniforms.caliza = { value: caliza };
    s.vertexShader = 'varying vec3 sitio;\n' + s.vertexShader.replace('#include <begin_vertex>', `
      #include <begin_vertex>
      #ifdef USE_INSTANCING
        sitio = (modelMatrix*instanceMatrix*vec4(position,1.)).xyz;
      #else
        sitio = (modelMatrix*vec4(position,1.)).xyz;
      #endif`);
    s.fragmentShader = relieve + ilumina(s.fragmentShader).replace('#include <normal_fragment_maps>', /* glsl */`
      vec3 N = inverseTransformDirection(normal, viewMatrix);
      vec2 p = abs(N.y)>.68 ? sitio.xz : abs(N.x)>abs(N.z) ? sitio.zy : sitio.xy;
      vec3 v = grano(p);
      vec3 cal = textura(p,v);
      float grieta = max(texture2D(veta,p*.127).a, texture2D(veta,p.yx*.068+.31).a);
      float costra = smoothstep(.53,.7,v.r+.35*(cal.g-.44));
      float altura = cal.g - .28*grieta - .22*costra;
      float metal = smoothstep(.037,.134,diffuseColor.r-diffuseColor.b);
      metalnessFactor = metal*.5;
      roughnessFactor = clamp(.77+.24*(cal.r-.5)-metal*.42+.18*grieta,.24,1.);
      vec3 dx = normalize(dFdx(-vViewPosition)), dy = normalize(dFdy(-vViewPosition));
      vec3 plano = dx*dFdx(altura) + dy*dFdy(altura);
      normal = normalize(normal - 1.65*(plano-normal*dot(plano,normal)));
      `).replace('#include <opaque_fragment>', /* glsl */`
      // El agua escurre por las caras verticales y ennegrece los pies de los fustes.
      float pie = 1.-smoothstep(.05,2.2,sitio.y+.58*(v.b-.5));
      float surco = grano(vec2(p.x*2.3,p.y*.17)).g;
      float liquen = smoothstep(.57,.77,v.g+.11*max(0.,N.y)+pie*.16+.18*(surco-.5));
      float erosion = smoothstep(.45,.61,cal.g+.09*(v.r-.5));
      vec3 piedra = mix(vec3(.51,.54,.63),vec3(1.29,1.17,1.01),erosion);
      piedra *= mix(vec3(1.),vec3(.26,.53,.33),liquen*${musgo.toFixed(1)});
      piedra *= (.58+.68*v.r)*(1.-.88*grieta)*(1.-.64*costra)*(1.-.49*pie);
      piedra *= .72+.38*smoothstep(.28,.57,surco);
      outgoingLight *= piedra;
      // Rebote rosa del horizonte, perfil dorado y luz local del brasero más cercano.
      float canto = 1.-max(0.,dot(normalize(vViewPosition),normalize(vNormal)));
      float filo = smoothstep(.72,.95,canto)*max(0.,-N.z+.045*N.y-.15*N.x);
      float cielo = smoothstep(.2,10.,sitio.y);
      outgoingLight += (1.-.145*ocaso)*diffuseColor.rgb*(vec3(.093,.061,.098)*cielo + vec3(.092,.11,.206)*max(0.,N.x));
      outgoingLight += (1.-.22*ocaso)*vec3(1.3,.54,.15)*filo*${(.25+.75*musgo).toFixed(2)}*(.44+erosion);
      // Luz fría difusa del cielo en los planos que miran hacia el patio.
      float rebote = max(0.,dot(N,normalize(vec3(-sitio.x,5.,-sitio.z))));
      outgoingLight += diffuseColor.rgb*piedra*rebote*vec3(.022,.035,.065);
      outgoingLight += brasero(sitio,N)*diffuseColor.rgb;
      vec3 vista = normalize(sitio-cameraPosition);
      float halo = pow(max(0.,dot(vista,normalize(vec3(-.19,.15,-1.)))),49.);
      outgoingLight += vec3(.082,.038,.031)*(1.-smoothstep(1.,4.,ocaso))*halo*smoothstep(11.,32.,length(sitio-cameraPosition));
      #include <opaque_fragment>`);
  };
  return m;
}

// El reflejo de un punto del plano y=0 conserva su altura en pantalla.
// No sombrear las filas por encima del último punto que puede leer el agua.
function acotaReflejo(espejo: Reflector, u: Datos) {
  const mapa = espejo.getRenderTarget(), dibuja = espejo.onBeforeRender;
  const frentes = { value: u.ondas.value.map(() => new THREE.Vector4()) };
  const activas = { value: 0 };
  espejo.onBeforeRender = function (renderer, scene, camera, ...resto) {
    // Los contactos del paso actual ya están registrados al entrar aquí.
    activas.value = preparaOndas(u.ondas.value, u.tiempo.value, frentes.value);
    const e = camera.matrixWorld.elements, p = camera.projectionMatrix.elements;
    let alto = 1;
    if (camera instanceof THREE.PerspectiveCamera && e[5] > .001 && e[13] > .05) {
      // Un rayo hasta el disco de 21 m debe descender hasta las losas.
      // Incluir el balanceo de cámara y el pequeño relieve de la cara mojada.
      const distancia = Math.hypot(Math.hypot(e[12], e[14]) + 22, e[13] + .05);
      const descenso = (e[13] - .05) / distancia;
      const techo = (e[9] + Math.abs(e[1]) / p[0] - descenso) * p[5] / e[5];
      // Distorsión de la piedra, dos muestras de desenfoque y ondas activas.
      let margen = .06;
      for (let k = 0; k < activas.value; k++) {
        const o = frentes.value[k];
        margen += .021 * Math.abs(o.w) * (1 - o.z);
      }
      alto = THREE.MathUtils.clamp(.5 + .5 * techo + margen, 0, 1);
    }
    mapa.scissorTest = alto < 1;
    mapa.scissor.set(0, 0, mapa.width, Math.max(1, Math.ceil(mapa.height * alto)));
    dibuja.call(this, renderer, scene, camera, ...resto);
  };
  return { frentes, activas };
}

// Reflector calcula cámara y plano de corte. Conservamos la iluminación y sombras
// física sobre las losas, usando la imagen reflejada sólo en la cara mojada.
function pavimento(g: THREE.BufferGeometry, caliza: THREE.Texture,u:Datos) {
  g.rotateX(Math.PI/2);
  const espejo = new Reflector(g, { textureWidth: 960, textureHeight: 540, multisample: 0 });
  espejo.rotation.x = -Math.PI/2;
  const ondas = acotaReflejo(espejo, u);
  agrupaSectores(espejo, 0, 'y'); // Reflector trabaja en el plano local XY.
  // Resolver el reflejo antes de empezar a llenar el búfer principal con MSAA.
  espejo.renderOrder = -1;
  espejo.receiveShadow = true;
  const { textureMatrix, tDiffuse } = (espejo.material as THREE.ShaderMaterial).uniforms;
  const m = new THREE.MeshStandardMaterial({ vertexColors: true });
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, { ...u, ...ondas, veta: { value: ruido }, caliza: { value: caliza }, textureMatrix, tDiffuse });
    s.vertexShader = 'varying vec3 sitio; varying vec4 reflejo; uniform mat4 textureMatrix;\n' +
      s.vertexShader.replace('#include <begin_vertex>', `
        #include <begin_vertex>
        sitio = (modelMatrix * vec4(position,1.)).xyz;
        reflejo = textureMatrix * vec4(position,1.);`);
    s.fragmentShader = relieve + `
      uniform sampler2D tDiffuse,humedad,marcas;
      uniform bool hayGrietas;
      uniform vec4 heridas[4];
      uniform vec3 brillos[4];
      uniform vec4 frentes[8];
      uniform int activas;
      varying vec4 reflejo;
    ` +
      ilumina(s.fragmentShader).replace('#include <normal_fragment_maps>', /* glsl */`
        vec2 p = sitio.xz;
        vec3 v = grano(p);
        vec3 cal = textura(p,v);
        vec4 detalle = texture2D(veta,p*.119);
        float rotura = hayGrietas ? texture2D(marcas,.5+p/42.).r : 0.;
        float fisura = max(rotura,max(detalle.a,texture2D(veta,p.yx*.073+.37).a*.78));
        float agua = smoothstep(.38,.61,texture2D(humedad,.5+p/42.).r+.64*(.46-cal.g)-.38*rotura);
        float alto = cal.g-.19*fisura;
        vec3 plano = normalize(dFdx(-vViewPosition))*dFdx(alto)+normalize(dFdy(-vViewPosition))*dFdy(alto);
        vec3 N = inverseTransformDirection(normal,viewMatrix);
        normal = normalize(normal - (1.-agua*.96)*(plano-normal*dot(plano,normal)));
        roughnessFactor = mix(.69+.28*(cal.r-.5),.21,agua);
        `).replace('#include <opaque_fragment>', /* glsl */`
        float r = length(p);
        // Cenefa de bronce y roseta solar erosionadas.
        float banda = min(min(abs(r-4.025),abs(r-8.11)),min(abs(r-1.39),min(abs(r-12.095),abs(r-16.02))));
        float cara = smoothstep(.86,.995,N.y)*smoothstep(-.025,-.007,sitio.y);
        float oro = 0.;
        // La banda termina a .087 + .021 m y la roseta a 1.16 m.
        if (cara > 0. && (banda < .109 || r < 1.17)) {
          float ang = atan(p.y,p.x);
          oro = 1.-smoothstep(.009,.021,abs(banda-.087));
          float hojas = abs(fract(ang*floor(r+.5)*3.81972+.5)-.5);
          oro = max(oro, .76*(1.-smoothstep(.004,.014,abs(banda+.125*hojas-.053))));
          float rayos = abs(fract(ang*1.2732395+.5)-.5);
          float emblema = min(abs(r-.29),abs(r-.36));
          float sol = max(1.-smoothstep(.012,.025,emblema),
            step(.31,r)*(1.-smoothstep(1.14,1.16,r+rayos*1.98)));
          oro = max(oro,sol)*smoothstep(.34,.54,v.b);
        }

        float brillo = pow(1.-max(0.,dot(normal,normalize(vViewPosition))),2.);
        vec2 uv = reflejo.xy/reflejo.w;
        vec2 onda = (v.gb-.5)*vec2(.036,.084)+(detalle.rg-.5)*vec2(.005,.014);
        uv += onda*(.89-.75*agua);
        if(activas>0 && agua>.01) {
          for(int k=0;k<activas;k++) {
            vec4 o=frentes[k]; float t=o.z;
            vec2 delta=p-o.xy;
            // A 3.5 m, incluso con t=1, exp(-24*(d-1.32*t)^2)
            // es menor que el mínimo positivo representable en float32.
            if(dot(delta,delta)>12.25) continue;
            float d=length(delta);
            float frente=d-t*1.32;
            uv+=delta/max(.01,d)*sin(frente*43.)*exp(-frente*frente*24.)*max(0.,1.-t)*.021*o.w;
          }
        }
        // El reflector tiene un único nivel. Las tres muestras coinciden
        // cuando el charco cubre la losa, y el canto no recibe reflejo.
        vec3 imagen = vec3(0.);
        if(cara>0.) {
          imagen = textureLod(tDiffuse,uv,0.).rgb;
          if(agua<1.) {
            vec2 ancho = vec2(.002,.009)*(1.-agua);
            imagen = imagen*.50 + .25*(textureLod(tDiffuse,uv+ancho,0.).rgb+textureLod(tDiffuse,uv-ancho,0.).rgb);
          }
        }
        vec3 base = (totalDiffuse+.33*totalSpecular)*(.53+.40*v.b)*(1.-.23*agua);
        // Sombra móvil de las nubes, con luz abierta hacia el paso del valle.
        vec2 q = p*.000052 + vec2(.043-tiempo*.000004,.253);
        float nubes = texture2D(veta,q).r*.74+texture2D(veta,q*3.2).g*.26;
        float paso = abs(p.x+.22*p.y+3.8);
        float sombra = smoothstep(.24,.67,nubes+.28-.047*paso);
        base *= mix(vec3(.45,.51,.67),vec3(1.),sombra);
        base += brasero(sitio,N)*diffuseColor.rgb;
        base *= clamp((cal-vec3(.39,.445,.47))*3.15+1.,.26,1.65);
        base *= .54+.46*smoothstep(-.016,.001,sitio.y);
        base *= 1.-.48*smoothstep(15.95,20.5,r);
        base = mix(base,vec3(.23,.101,.032)*(.76+v.r)*(1.-.181*ocaso),oro*cara);
        float peso = cara*(.028+.47*agua+.14*brillo)*(.74+.42*detalle.b);
        outgoingLight = mix(base,imagen,clamp(peso,0.,.87))*(1.-.88*fisura);
        // La luz del golpe corre por dentro de las grietas y se apaga desde fuera.
        if (hayGrietas && rotura>.02) for (int k=0;k<4;k++) {
          vec4 h=heridas[k]; float t=tiempo-h.z;
          if (h.w==0. || t>1.6) continue;
          float d=length(p-h.xy)/h.w;
          outgoingLight += brillos[k]*rotura*smoothstep(0.,.35,t*11.-d)*exp(-t*(2.3+d*1.9))*smoothstep(2.3,1.2,d);
        }
        #include <opaque_fragment>`);
  };
  espejo.material = m;
  return espejo;
}

export function viste(plaza: THREE.Group, caliza: THREE.Texture, u: Datos, objetivo: THREE.Vector3) {
  const torres: { o: THREE.Mesh; m: THREE.Material; caja: THREE.Box3 }[] = [];
  const muros = superficie(caliza,u);
  const planta = vegetacion(u);
  const mallas: THREE.Mesh[] = [];
  plaza.traverse(o => { if (o instanceof THREE.Mesh) mallas.push(o); });
  const identidad = new THREE.Matrix4();
  const fijas: THREE.Mesh[] = [];
  for (const o of mallas) {
    if (o.name === 'suelo') {
      plaza.add(pavimento(o.geometry,caliza,u));
      o.removeFromParent();
      continue;
    }
    if (planta(o)) continue;
    const cerca = /^(columna|brasero|tambor)/.test(o.name);
    const exterior = /^(acropolis|acueductos)/.test(o.name);
    if (exterior) o.material = lejania(u);
    else if (o.name.startsWith('pendon')) tejido(o,u);
    else o.material = cerca ? superficie(caliza,u) : muros;
    o.receiveShadow = !exterior;
    o.castShadow = !exterior;
    if (o.material === muros && o.parent === plaza && o.matrix.equals(identidad) &&
        /^(cella|graderio|escombros|portico|galeria|relieves|travesano)/.test(o.name)) fijas.push(o);
    if (o.name.startsWith('brasero')) llama(o,u);
    if (cerca) {
      // Se incluye la llama, pero no el dintel alto que une dos columnas.
      const caja = new THREE.Box3().setFromObject(o).expandByScalar(.27);
      if (o.name.startsWith('brasero')) caja.max.y = 2.9;
      if (o.name.startsWith('columna')) {
        caja.min.set(o.position.x - 1.5, 0, o.position.z - 1.5);
        caja.max.set(o.position.x + 1.5, caja.max.y, o.position.z + 1.5);
      }
      torres.push({ o, m:o.material as THREE.Material, caja });
    }
  }
  // Crear la sombra con los índices originales, antes de duplicarlos por sectores.
  if (fijas.length) plaza.add(sombraDePiedra(fijas, posicionSolar(0).sub(objetivo).normalize(), posicionSolar(4).sub(objetivo).normalize()));
  for (const o of mallas) {
    if (/^(hiedra|hierbas)/.test(o.name)) agrupaSectores(o, .3);
    else if (/^(cella|graderio|acropolis|escombros|portico|galeria|relieves)/.test(o.name)) agrupaSectores(o);
  }
  ambienteExterior(plaza,u);
  return torres;
}
