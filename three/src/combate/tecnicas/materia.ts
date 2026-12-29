// Lo común a las figuras de los especiales de cada estilo: un cuerpo de luz con sombra de corte limpio, canto encendido y ruido que lo recorre.
// Nada de líneas sueltas: todo tiene bulto y se lee por su volumen.
import * as THREE from 'three';
import type { Cataclismo } from '../cataclismo';
import type { Efectos } from '../efectos';
import type { Estrellas } from '../estrellas';
import type { Figura } from '../figura';
import { CAPA_AIRE } from '../impetu';
import type { Cruce, Especial, Partida } from '../reglas';

export type V3 = THREE.Vector3;
export const V = THREE.Vector3;
export const suave = (x: number) => { const t = Math.max(0, Math.min(1, x)); return t * t * (3 - 2 * t); };
export const entre = (a: number, b: number, x: number) => a + (b - a) * x;
export type Paleta = readonly [string, string, string];
/** El color tal como se escribe, sin pasarlo a lineal: estos sombreadores pintan ya en el espacio de la pantalla. */
export const crudo = (c: string) => { const k = new THREE.Color().setHex(parseInt(c.slice(1), 16), THREE.LinearSRGBColorSpace); return new V(k.r, k.g, k.b); };

/** Lo que el especial le presta a cada técnica. */
export interface Medio {
  readonly furia: Cataclismo; readonly efectos: Efectos; readonly rocas: Estrellas; readonly tiempo: { value: number };
  /** luz en el suelo y resplandor: dónde y cuánta */ alumbra(x: number, y: number, z: number, fuerza: number): void;
  /** brasas en abanico */ chispea(x: number, y: number, z: number, dir: number, abre: number, v: number, cuantas: number, k: number, cota: number): void;
  /** los rayos del resplandor */ destella(fuerza: number): void;
}
/** El encuadre de un plano: segundos que lleva, de qué lado, y el rumbo con que empezó. */
export interface Toma { plano: number; t: number; ojo: V3; mira: V3; lado: number; giro: number; /** segundos desde el estallido */ tras: number; /** cuánto hay que alejarse en pantallas estrechas */ estrecha: number; cota: number }
/** Un especial de estilo. `k` crece con la distancia de la cámara; `cota` es la altura del suelo. */
export interface Tecnica {
  readonly grupo: THREE.Group;
  empieza(p: Partida, yo: Figura): void;
  /** empieza una pasada; la última es el remate */ cruce(p: Partida, e: Especial, c: Cruce, n: number, x: number, z: number, cota: number, k: number, ultimo: boolean): void;
  /** las tres tandas del golpe final */ estalla(n: number, x: number, y: number, z: number, dir: number, k: number): void;
  /** después de mover las figuras. Dice si hay fuego en la capa de atrás. */ paso(p: Partida, yo: Figura, dt: number, dtJuego: number, k: number, cota: number, alta: boolean): boolean;
  encuadra(p: Partida, e: Especial, a: Toma): void;
  muestra(si: boolean): void; limpia(): void;
}

export const RUIDO = /* glsl */`
  float azar(vec3 p){ return fract(sin(dot(p,vec3(127.1,311.7,74.7)))*43758.5453); }
  float ruido(vec3 p){ vec3 i = floor(p), u = fract(p); u = u*u*(3.-2.*u); return mix(mix(mix(azar(i),azar(i+vec3(1,0,0)),u.x),mix(azar(i+vec3(0,1,0)),azar(i+vec3(1,1,0)),u.x),u.y),mix(mix(azar(i+vec3(0,0,1)),azar(i+vec3(1,0,1)),u.x),mix(azar(i+vec3(0,1,1)),azar(i+vec3(1,1,1)),u.x),u.y),u.z); }`;

/** `coloca`: GLSL que rellena P (mundo), N (mundo) y L (lo que use `pinta`), a partir de los atributos.
 *  `pinta`: GLSL que recibe N, O (hacia el ojo), L, canto (0 de frente, 1 de perfil) y luz (0 a 1), y deja el color en c y la opacidad en a. */
export function materia({ vertice = '', coloca, fragmento = '', pinta, uniforms = {}, color, tiempo, lado = THREE.FrontSide }: { vertice?: string; coloca: string; fragmento?: string; pinta: string; uniforms?: Record<string, THREE.IUniform>; color: Paleta; tiempo: { value: number }; lado?: THREE.Side }) {
  return new THREE.ShaderMaterial({
    transparent: true, premultipliedAlpha: true, toneMapped: false, side: lado, uniforms: { t: tiempo, tinta: { value: crudo(color[0]) }, cuerpo: { value: crudo(color[1]) }, brillo: { value: crudo(color[2]) }, ...uniforms },
    vertexShader: /* glsl */`uniform float t; varying vec3 n,ojo,L; ${vertice}
      void main(){ vec3 P = vec3(0.), N = vec3(0.,1.,0.); L = vec3(0.); ${coloca} n = N; ojo = cameraPosition-P; gl_Position = projectionMatrix*viewMatrix*vec4(P,1.); }`,
    fragmentShader: /* glsl */`uniform float t; uniform vec3 tinta,cuerpo,brillo; varying vec3 n,ojo,L; ${RUIDO} ${fragmento}
      void main(){ vec3 N = normalize(n)*(gl_FrontFacing ? 1. : -1.), O = normalize(ojo); float canto = pow(1.-abs(dot(N,O)),2.2), luz = .5+.5*dot(N,normalize(vec3(.35,.80,.45))); vec3 c = cuerpo; float a = 1.; ${pinta}
        gl_FragColor = vec4(c*a,a); }`
  });
}
/** Se pinta sobre la penumbra y fuera del reflejo, como todo lo del especial. */
export function monta<T extends THREE.Object3D>(o: T, orden = 5): T { o.frustumCulled = false; o.renderOrder = orden; o.layers.set(CAPA_AIRE); o.visible = false; return o; }
