// Lo que cuentan la página de inicio, la pausa y el HUD de cada personaje y de cada escenario.
// Un héroe nuevo se añade en HEROE; los del creador salen solos, con los datos de su estilo.
import { creados, elenco, estiloDe, type Vestido } from '../combate/elenco.ts';
import { DATOS, esEstilo, type Estilo } from '../combate/estilos.ts';
import type { Heroe } from '../combate/reglas.ts';

/** tinta, cuerpo y luz */
export type Tono = [string, string, string];
type Propio = Exclude<Heroe, Estilo>;
export interface Presentado {
  /** como se escribe en ?heroe= */ clave: string; heroe: Heroe; vestido?: Vestido;
  nombre: string; arma: string; frase: string; especial: string; icono: string; tono: Tono;
}
interface Ficha { nombre: string; arma: string; frase: string; especial: string; icono: string; tono: Tono; teclas: Record<'J' | 'M' | ',' | '.' | 'F', string> }

const HEROE: Record<Propio, Ficha> = {
  guerrero: {
    nombre: 'El Último Guerrero', arma: 'Katana, puños y patadas', frase: 'Equilibrado. Corta, para y remata con técnicas de artes marciales.', especial: 'Último Ocaso', icono: 'tajos', tono: ['#04211f', '#1fe6d2', '#dcfffa'],
    teclas: { J: 'Corte bajo, que entra bajo la guardia. Otra vez, embestida', M: 'Puños, hasta cuatro seguidos', ',': 'Patadas, hasta tres seguidas. Corriendo, patada voladora', '.': 'Patada tornado. Tras un puño, puño del dragón. Tras una patada, barrido', F: 'Salto con caída' }
  },
  rai: {
    nombre: 'Rai', arma: 'Espada ancha y escudo', frase: 'El más resistente al bloquear. Golpea también con el escudo.', especial: 'Carga del Águila', icono: 'petalos', tono: ['#2a1405', '#ffc85a', '#fff3cf'],
    teclas: { J: 'Siega, que entra bajo la guardia. Otra vez, torbellino', M: 'Escudo, hasta cuatro seguidos: embate, canto, alzada y yunque. Corriendo, carga', ',': 'Patada de asalto y patada circular. Corriendo, carga con el escudo', '.': 'Vuelo con el escudo. Corriendo, carga', F: 'Salto que cae con el escudo' }
  },
  xiake: {
    nombre: 'Xiake', arma: 'Katana carmesí y palmas', frase: 'Ligero y preciso. Encadena la katana con palmas y patadas en el aire.', especial: 'Mil Espadas', icono: 'feijian', tono: ['#0b0b14', '#c9d4ff', '#ffffff'],
    teclas: { J: 'Junco, un corte a los tobillos que entra bajo la guardia. Otra vez, ráfaga', M: 'Palmas, hasta tres seguidas: palma, manga y marea', ',': 'Patada de la grulla y abanico. Corriendo, patada voladora', '.': 'Escalera de nubes, dos patadas en el aire. Corriendo, voladora', F: 'Meteoro: salta y cae con la katana de punta' }
  },
  errante: {
    nombre: 'Ronin', arma: 'Katana a dos manos', frase: 'El más pesado y con más vida. Pega a dos manos y aparta a empujones.', especial: 'Lluvia de Meteoros', icono: 'meteoro', tono: ['#1c0c05', '#ffa14e', '#fff3df'],
    teclas: { J: 'Raíz, un corte a los tobillos que entra bajo la guardia. Otra vez, desenvaine', M: 'Pomo, hombro y rechazo, que lo aparta todo. Corriendo, embate', ',': 'Empellón de frente y patada de hacha. Corriendo, embate', '.': 'Barrido, que entra bajo la guardia. Corriendo, embate', F: 'Salta y cae con la katana a dos manos' }
  },
  ren: {
    nombre: 'Ren', arma: 'Dos hojas cortas', frase: 'El más rápido. Series cortas con las dos manos y mucha movilidad.', especial: 'Mutilación', icono: 'mutilacion', tono: ['#0d0720', '#a98bff', '#f1f4ff'],
    teclas: { J: 'Siega con las dos hojas, que entra bajo la guardia. Otra vez, sombra: cruza al rival', M: 'Pomo, codo y quiebro, muy seguidos', ',': 'Patada de frente y de talón. Corriendo, patada voladora', '.': 'Tornado, una patada en el aire. Corriendo, voladora', F: 'Salta y cae con las dos hojas' }
  },
  kira: {
    nombre: 'Kira', arma: 'Sable y giros', frase: 'Pelea girando. Atraviesa a los rivales y siempre acaba lejos.', especial: 'Luna Rota', icono: 'cuatroLlamas', tono: ['#1e0606', '#ff7a3c', '#fff1dc'],
    teclas: { J: 'Cola, un corte bajo que entra bajo la guardia. Otra vez, estela: cruza al rival', M: 'Palma, codo y revés con giro', ',': 'Patada de frente y con giro. Corriendo, patada voladora', '.': 'Patada de luna, hacia atrás en el aire. Corriendo, voladora', F: 'Salta y cae con el sable' }
  },
  capitana: {
    nombre: 'La Capitana', arma: 'Katana y guantelete', frase: 'Firme en la guardia. Abre hueco con el guantelete y el hombro.', especial: 'Última Formación', icono: 'espectros', tono: ['#3a0712', '#ffb54a', '#fff4dc'],
    teclas: { J: 'Rasante, un corte a los tobillos que entra bajo la guardia. Otra vez, avance de punta', M: 'Guantelete, puño de la espada y hombro. Corriendo, carga', ',': 'Bota de frente y patada circular. Corriendo, carga con el hombro', '.': 'Rodillazo en salto. Corriendo, carga', F: 'Salta y descarga la katana contra el suelo' }
  }
};
const ICONO: Record<Estilo, string> = { espada: 'agua', lanza: 'leviatan', hacha: 'tierra', dobles: 'tornado', mandoble: 'iai', marcial: 'palma' };
const clave = (h: string) => h === 'errante' ? 'ronin' : h;

/** Quien juega según la dirección de la página, con todo lo que hay que decir de él. */
export function presenta(q: URLSearchParams): Presentado {
  const { heroe, vestido } = elenco(q);
  if (!esEstilo(heroe)) { const { teclas: _, ...f } = HEROE[heroe]; return { clave: clave(heroe), heroe, ...f }; }
  const d = DATOS[heroe], n = vestido!.creado.ficha.nombre, suyo = HEROE[vestido!.nombre as Propio]?.nombre;
  return { clave: vestido!.nombre, heroe, vestido, nombre: suyo ?? n[0].toUpperCase() + n.slice(1).replaceAll('_', ' '), arma: d.titulo, frase: `${d.letra.arma}.`, especial: d.especial.nombre, icono: ICONO[heroe], tono: d.color as Tono };
}
/** Todos los que se pueden elegir: los de siempre y los que se hayan exportado del creador. */
export const elegibles = () => [...Object.keys(HEROE).map(clave), ...Object.keys(creados).filter(n => !(n in HEROE))].map(h => presenta(new URLSearchParams({ heroe: h })));
/** Los personajes del creador pueden pelear con cualquier estilo. */
export const cambiaEstilo = (c: string) => Object.hasOwn(creados, c);
/** El estilo con que pelea si no se elige otro; la Capitana tiene golpes propios. */
export const estiloPropio = (c: string) => c in HEROE ? 'Golpes propios' : DATOS[estiloDe(creados[c])].titulo;

export function teclasDe(p: Presentado): [string, string][] {
  let t: Ficha['teclas'], tajo = 'Tajo rápido, hasta tres seguidos. Corriendo, embestida';
  if (esEstilo(p.heroe)) { const l = DATOS[p.heroe].letra; tajo = `${l.arma}. Corriendo, embestida`; t = { J: 'Golpe bajo, que entra bajo la guardia. Otra vez, embestida', M: l.cuerpo, ',': l.pie, '.': l.tecnica[0].toUpperCase() + l.tecnica.slice(1), F: 'Salto con caída' }; } else t = HEROE[p.heroe].teclas;
  return [
    ['W A S D', 'Moverte. Con Mayús corres'], ['K o clic', tajo], ['L o clic derecho', 'Golpe fuerte, hasta tres seguidos. Junto a un rival rendido, lo remata'],
    ['J', t.J], ['M', t.M], [', (coma)', t[',']], ['. (punto)', t['.']], ['F', `${t.F}. También con golpe fuerte mientras corres`],
    ['O o P', `${p.especial}, el ataque especial. Con el orbe lleno y un rival cerca. Se llena al herir, parar y esquivar a tiempo`],
    ['Espacio o V', 'Esquivar rodando'], ['E', 'Guardia. Púlsala justo antes de cada golpe para pararlo: el rival acaba rindiéndose'],
    ['Contorno rojo', 'Ese golpe no se puede parar. Esquívalo en el último momento y el rival queda abierto'], ['Tab', 'Fijar a un rival']
  ];
}

export type Modo = 'historia' | 'ciudad' | 'coliseo' | 'senda' | 'dragon' | 'capital' | 'mundo';
export interface Lugar { modo: Modo; nombre: string; corto: string; frase: string; /** cómo se llama la arena donde se cierra */ arena: string; teclas: [string, string][]; /** donde se guarda el viaje */ viaje?: string }
const CAMARA: [string, string] = ['Ratón o flechas', 'Girar la cámara en la arena'], RUEDA: [string, string] = ['Rueda', 'Acercar o alejar la vista'];
export const LUGARES: Lugar[] = [
  { modo: 'historia', nombre: 'Templo de la Luna', corto: 'Historia', arena: 'Explanada de la Luna Roja', frase: 'Sal del templo, elige camino por el arrabal y llega a la ciudad. Kurogane te espera en la explanada.', teclas: [RUEDA, ['G (mantener)', 'Mapa con los amuletos en verde y los combates en rojo'], CAMARA] },
  { modo: 'coliseo', nombre: 'Plaza del Ocaso', corto: 'Coliseo', arena: 'Plaza del Ocaso', frase: 'Combate directo. Seis oleadas en la arena y, al final, Kitsune, el zorro de la máscara blanca.', teclas: [['Ratón o flechas', 'Girar la cámara']] },
  { modo: 'dragon', nombre: 'La Senda del Dragón', corto: 'Aventura', arena: 'Cumbre del Dragón', frase: 'Seis kilómetros del alba en la playa a un templo sobre las nubes. Reúne los cuatro sellos. Kitsune guarda la cumbre.', teclas: [RUEDA, ['R (mantener)', 'Mirar el horizonte'], ['G (mantener)', 'Abrir el rollo del camino'], CAMARA], viaje: 'tlw2-senda-del-dragon' },
  { modo: 'capital', nombre: 'La Capital del Dragón', corto: 'Aventura', arena: 'La azotea más alta', frase: 'Baja de la montaña, cruza el gran puente y atraviesa la ciudad de neón hasta su azotea más alta. Kurogane te espera arriba.', teclas: [RUEDA, ['R (mantener)', 'Mirar el horizonte'], ['G (mantener)', 'Abrir el plano de la ciudad'], CAMARA], viaje: 'tlw2-capital-del-dragon' },
  { modo: 'mundo', nombre: 'El mundo de la Luna Roja', corto: 'Mundo abierto', arena: 'Explanada de la Luna Roja', frase: 'Una isla de cuatro kilómetros con la ciudad en el centro. Explora y conquista sus campos de batalla.', teclas: [RUEDA, ['R (mantener)', 'Otear el horizonte'], ['G (mantener)', 'Mapa del mundo. En rojo, los campos de batalla'], CAMARA] },
  { modo: 'ciudad', nombre: 'Distrito de la Luna Roja', corto: 'Ciudad', arena: 'Explanada de la Luna Roja', frase: 'Empieza en la avenida del Puerto y busca el torii rojo, arriba a la derecha del mapa. Kurogane te espera en la explanada.', teclas: [RUEDA, ['G (mantener)', 'Mapa de la ciudad'], CAMARA] },
  { modo: 'senda', nombre: 'Calzada del Abismo', corto: 'Recorrido', arena: 'Plaza del Ocaso', frase: 'Cruza el puente roto, vence al centinela y entra en la Plaza del Ocaso. Allí te esperan seis oleadas.', teclas: [RUEDA, CAMARA] }
];
export const lugarDe = (modo: string | null) => LUGARES.find(l => l.modo === modo) ?? LUGARES[0];

// Dirección completa: puesta en una variable de CSS, una relativa se buscaría junto a la hoja de estilos y no junto a la página.
const raiz = new URL(import.meta.env.BASE_URL, document.baseURI).href;
export const foto = (modo: Modo) => `${raiz}inicio/${modo}.jpg`;
/** Retrato para la página de inicio y el HUD. Se hacen con `npm run retratos`. */
export const retrato = (c: string) => `${raiz}retratos/${c}.jpg`;
export const icono = (n: string) => `${raiz}habilidades/${n}.webp`;
/** Tiñe la página con los colores de quien se elige. */
export function tine([tinta, cuerpo, luz]: Tono) { for (const [k, v] of Object.entries({ tinta, cuerpo, luz })) document.body.style.setProperty(`--e-${k}`, v); }
export const listaDeTeclas = (dl: HTMLElement, teclas: [string, string][]) => dl.replaceChildren(...teclas.flatMap(([k, t]) => [Object.assign(document.createElement('dt'), { textContent: k }), Object.assign(document.createElement('dd'), { textContent: t })]));
/** Dónde se puede empezar en el mundo abierto. El arrabal del templo es el principio de la historia. */
export const ZONAS: [string, string][] = [['distrito', 'Distrito de la Luna Roja'], ['norte', 'Barrio de Kita'], ['este', 'Barrio de la Seda'], ['sur', 'Barrio de Minami'], ['molino', 'Arrabal del Molino'], ['faroles', 'Colina de los Faroles'], ['arrozales', 'Vega de los Arrozales'], ['dique', 'Barrio del Dique'], ['industria', 'Polígono de Hierro'], ['puerto', 'Puerto de Hierro'], ['castillo', 'Castillo de la Garza Rota'], ['mil', 'Templo de las Mil Gradas'], ['lago', 'Lago del Espejo'], ['arces', 'Templo de los Arces'], ['estandartes', 'Llano de los Estandartes'], ['cantera', 'Cantera de Kuro'], ['vapor', 'Fuentes de Vapor'], ['bambu', 'Mar de Bambú'], ['pescadores', 'Aldea de los Pescadores'], ['faro', 'Cabo del Faro'], ['tumbas', 'Cementerio de las Mil Linternas'], ['cedros', 'Bosque de los Cedros']];
