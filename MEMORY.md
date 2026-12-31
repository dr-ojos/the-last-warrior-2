# Memoria

## Decisiones del usuario

- 27-12-2026: juego nuevo, mezcla de ARPG y combate en arena. Nombre: The Last Warrior 2.
- 27-12-2026: herramientas base: Three.js, Blender y Unreal, más las que ya se usan en SoloWarriors.
- 27-12-2026: primer combate jugable en la arena con el guerrero base, sin ropa ni armaduras.
- 27-12-2026: los movimientos debían ser más naturales y épicos. Pidió revisar el esqueleto y el repositorio conceptual-smooth-rigging.
- 27-12-2026: repositorio público en GitHub (`dr-ojos/the-last-warrior-2`) y enlace jugable en GitHub Pages para probar con jugadores.
- 27-12-2026: el personaje jugable y el del visor es el hombre. Su figura actual (`salida/personajes/guerrero`, con la malla de cuello a muslo) está aprobada: «estaba perfecto». Rechazó una versión más ancha y musculosa, con el torso desnudo. No cambiar su cuerpo sin que lo pida.
- 27-12-2026: el archivo de la mujer (`salida/personajes/guerrera`) se conserva: será la base de una jugadora. No borrarlo ni sobrescribirlo.

## Calzada del Abismo · 27-12-2026

- El usuario pidió conservar el Coliseo de prueba e iniciar una ruta ARPG hacia la arena, con cámara alta tipo Diablo IV, avance de izquierda a derecha y menos estructuras en primer plano. El camino está suspendido sobre un abismo y debe quedar sin árboles.
- `combate.html` mantiene el acceso directo a la Plaza del Ocaso. `combate.html?modo=senda` añade unos 140 m de calzada, un duelo con un veterano y una reja que se hunde al vencerlo. Se recuperan vida y aguante al entrar en la arena. La baja del centinela queda fuera del recuento de las cinco oleadas.
- Cámara de la calzada a 53° sobre el suelo, campo vertical de 32°, rumbo fijo incluso al fijar a un rival y zoom con rueda. D sigue el puente hacia la derecha y A a la izquierda fuera del duelo. Al entrar, la cámara gira hacia el centro y desciende durante 1,8 s. La arena independiente conserva su cámara.
- En Blender se retiraron tres arcos y las columnas altas del primer plano. Queda un umbral partido. Se quitaron ambos arces, sus islotes, las matas y las hojas. Los bordes se rompen en geometría con losas melladas, sillares desplazados, huecos y cornisas incompletas fuera del espacio de movimiento. La fachada de la plaza se desvanece en la línea de visión del acceso. `sh taller.sh senda` exporta BLEND, GLB, FBX y el GLB comprimido a partir de `three/src/combate/senda.json`. No regenera la plaza.
- En Three.js, caliza y mapas CC0 de Mossy Rock documentados en HERRAMIENTAS, bronce erosionado, niebla por capas, cascadas, luz solar que acompaña al jugador, luces locales y reflejo plano aproximado a la pendiente. Solo se usa un reflector a la vez. El FBX lleva la geometría y los colores de vértice. Los materiales y efectos dinámicos corresponden al navegador.
- Los 16 braseros de la calzada tienen cuencos de 24 lados. En `three/src/combate/fuego-senda.ts` la llama ocupa un volumen en coordenadas locales con profundidad, lecho de ascuas y chispas. El reflejo y la vista elevada usan el mismo volumen. `santuario.ts` conserva el fuego de la arena independiente.
- Para dar altura al abismo se alternan ménsulas cortas y pilas de 122 m. En Blender se añadieron cuatro viaductos rotos a distintas profundidades y seis santuarios con losas desprendidas. Quedan por debajo del camino. Las cascadas se separan de la roca a medida que caen.
- `three/src/combate/abismo.ts` anima siete bancos de nubes entre las cotas −5 y −112 m, con deriva y ondulación propias. Las ruinas pierden contraste con la distancia y quedan cubiertas según su profundidad. Se excluyen del pase de reflejo junto con la niebla.
- `three/src/combate/piedra-senda.ts` combina el reflejo plano con el brillo de los cuatro braseros de los tramos adyacentes. El destello sigue el ritmo de cada llama y se fragmenta según humedad, rugosidad, grietas y orientación de la losa. En `salida/vistas/senda/abismo.mp4` se ve el recorrido con la rueda un poco alejada y sin figuras ni interfaz. La cámara inicial del juego se mantiene.
- 28-12-2026: el usuario pidió aligerarla sin perder detalle. El reflejo se dibuja entre el mapa de sombras y la imagen principal, porque hacerlo a mitad de imagen obliga a la gráfica a guardar y recuperar todo el lienzo. Las tres texturas de Mossy Rock se juntan en dos al cargar. Se ahorran entre 1,1 y 1,3 ms por fotograma a 2048 × 1536 en el M5, cerca del 13 %, y 27 vistas del recorrido salieron idénticas píxel a píxel. Se probaron sin ganancia clara: recortar mallas y nubes por tramos, ordenar de cerca a lejos y enmascarar el reflejo. Lo más caro que queda es el sombreador del suelo, unos 3 ms.
- Para comparar versiones, fijar también el reloj del ambiente y comprobar qué código sirve Vite: con `watch: null` guarda en memoria el primero que leyó. Los tiempos se comparan alternando ambas versiones dentro de la misma página.
- 28-12-2026: publicada completa, a petición del usuario. Quedan fuera la ciudad, el suburbio, Kurogane, el ataque de la Ñ y la vegetación nueva de la plaza. La portada sigue abriendo el coliseo.

## Heredado de SoloWarriors

Son preferencias que el usuario dio allí. Confírmalas si este juego toma otro estilo.

- Anime japonés profesional desde el primer boceto: hombros, músculo y pliegues. Nunca figura de juguete.
- Brazos completos y cuello humano visible.
- Los golpes nacen nítidos y se deshacen en hilos y humo, sin líneas macizas.

## Combate, decisiones de Claude por confirmar

- Se juega en Three.js. Las reglas están aparte (`three/src/combate/reglas.ts`) para llevarlas después a Unreal.
- Cámara en tercera persona, dibujo con tinta y luz de corte neto, atardecer.
- Guerrero y rivales son el mismo cuerpo. Los distingue el color de la malla de entrenamiento; el Campeón es un 16 % más grande.
- Katana, tres tajos rápidos, tres fuertes, embestida, voltereta, guardia y parada. Cinco oleadas, sin mejoras entre ellas.
- Dificultad medida con `herramientas/equilibrio.mjs`: machacar un botón no gana, esquivar bien gana unas dos de cada tres y parar bien, algo más de la mitad.

## Duelo, ejecución y peso, 27-12-2026

- El usuario eligió empezar por estas tres ideas de `docs/analisis-combate-videos.md`. Después pidió el golpe rojo y el salto con caída, también hechos. Las losas que se rompen llegaron después, con los golpes contra el suelo. Queda la postura final: no hacerla sin que lo pida.
- Una parada ya no aturde ni corta la serie. Suma 1 al `temple` del rival: el recluta se rinde a las 2, el veterano a las 3 y el Campeón a las 5. Un golpe fuerte suma 0,4. Tras 4 s de calma empieza a bajar.
- Hay que volver a pulsar para cada parada. La ventana es de 0,2 s, y de 0,03 s si se aporrea el botón. La guardia se orienta sola hacia el golpe más próximo y puede cortar la recogida de un tajo.
- La ejecución usa clips que ya existían (`remate1` y `remate2`), así que el cuerpo del guerrero no cambia. Dura 1,3 s y nadie hiere al jugador mientras tanto.
- El peso de cada golpe está en `PESO` (reglas.ts): segundos parado y segundos casi quieto. Chispas y estelas llevan su propio reloj para no congelarse: una estela quieta parece una losa maciza.

## Golpe rojo y salto con caída, 27-12-2026

- Pedidos por el usuario «sin tocar el cuerpo»: usan clips que ya existían (`Sword_Dash`, `Sword_Heavy_Combo` y `NinjaJump_Land`).
- Golpe rojo (`rojo`): solo Veterano y Campeón, 0,9 s de aviso. No se para, no se bloquea y no se corta a golpes. Una voltereta en el último momento, o estar en el aire, deja al rival abierto 1,7 s y cuenta como una parada.
- El aviso es rojo puro en filo y contorno, más la palabra «Esquívalo», para no depender solo del color. Sin anillos ni discos. El contorno va sin corrección de tono: con ella salía salmón.
- Salto (`caida`): F, o golpe fuerte corriendo. Sube 2,1 m y toca a los 0,95 s. Los rivales se apartan más cuanto más se repite, y fallar corta 1 s la recuperación de aguante. Sin esos frenos, solo saltar ganaba 40 de 40 partidas.

## Esqueleto y movimiento, desde el 27-12-2026

- conceptual-smooth-rigging no tiene licencia: solo se usan sus ideas, nunca sus archivos.
- Las animaciones se leen a 30 fotogramas por segundo, que es su velocidad real. Antes iban cerca de un 20 % aceleradas.
- Al pasarlas al guerrero solo se alinean brazos y piernas. El tronco y las clavículas copian el movimiento desde su reposo: alinearlos torcía los hombros 43 grados.
- Dieciséis huesos de torsión con nombres del maniquí de Unreal. Three.js los recalcula en cada fotograma.
- Cada golpe tiene una curva: carga lenta, tajo seco, remate sostenido y recogida. Los rivales avisan al menos 0,4 s.
- Nada de fundir dos posturas: las transiciones conservan la velocidad que llevaba el cuerpo.
- Corrección del usuario: al correr daba saltitos. Venía de los clips `Jog_Fwd_Loop` y `Sprint_Loop`: la cadera subía 26 cm. No pasar de unos 6 cm.
- 29-12-2026, corrección del usuario: «mejora el movimiento de correr, es como si corrieran lentos, se ve raro». Los clips originales corren encorvados (tronco a 35 y 48°) y con pasos larguísimos. `three/src/combate/zancada.ts` calcula al cargar toda la carrera: tronco a unos 15 y 25°, pie casi debajo del cuerpo, empuje atrás, talón recogido, rodilla alta y unos 200 pasos por minuto al trotar y 245 al esprintar. De los clips solo quedan los brazos. No volver a encorvarlos ni a alargar la zancada. Sustituye a `asienta`.
- Vale para jugadores, rivales, creador y visor. No cambia la velocidad ni las reglas. Los `.glb` y `.fbx` de los personajes conservan los clips originales: para Unreal, usar los de `sh taller.sh movimientos`.

## Armadura de ronin, 27-12-2026

- El usuario dio una lámina (ronin con kasa, máscara y circuitos turquesa en una ciudad de neón) y pidió su armadura en Blender, exacta, profesional y ajustada al cuerpo, para usarla de plantilla de otros jugadores y personajes. Después pidió ponérsela al jugador en el combate.
- `sh taller.sh armadura <nombre>` la genera sobre cualquier cuerpo con el esqueleto del proyecto. Lee el `.blend` del cuerpo y no lo cambia. Cada pieza es un objeto aparte. [Guía](docs/armadura-ronin.md).
- El lado derecho sigue la lámina. Lo que la lámina no enseña (espalda, frente del pecho, brazo izquierdo) es propuesta de Claude.
- La lleva solo el jugador; los rivales llevan el traje de shinobi. El cuerpo del guerrero no cambia: la armadura comparte su esqueleto, sus golpes y sus reglas.
- Corrección del usuario: el sombrero parecía flotar. Va apoyado en el cráneo sobre un rodete acolchado, centrado en la cabeza e inclinado hacia atrás para que se vean los ojos.
- Corrección del usuario: la máscara parecía un mono. Ahora es fiera, de planos duros: ceño en V, ojos rasgados de luz, nariz recta, pómulos y quijada. **Sin colmillos**, por petición suya. No volver al morro redondeado.
- Correcciones del usuario: el sombrero seguía alto y jugando se veía toda la nuca. Ahora baja hasta cubrir la cabeza por detrás; la altura sale sola de la forma del cráneo.
- Pidió quitar las láminas de la espalda (`--manto` las recupera) y llevar la placa de láminas en los dos hombros, ceñida al brazo. Nada que cuelgue separado del cuerpo: le parece que flota.
- La hoja no atraviesa el sombrero: `three/src/combate/sombrero.ts` lo trata como un cono y gira la espada del jugador sobre el puño lo justo. No cambia animaciones, golpes ni rivales. En Unreal habrá que hacer lo mismo.
- El faldón y las láminas de la cadera son tela viva en el combate, como pidió el usuario (referencia: Xiake de SoloWarriors, solo leído). `three/src/combate/falda.ts`: 140 nudos con gravedad, aire y piernas que empujan; cuesta unos 0,2 ms por cuadro. `armadura.mjs` marca esos vértices. El `.glb` y el `.fbx` conservan la tela atada a los muslos: en Unreal habrá que usar su propia simulación.
- En el combate se dibuja con tinta y luz de corte neto. El neón va sin corrección de tono y la estela del jugador es turquesa, como su hoja.

## Traje de los rivales, 27-12-2026

- El usuario dio otra lámina (shinobi de laca granate, telas azul noche, cuerda clara y katana a la espalda) y pidió vestir a los enemigos con la misma técnica que al jugador. [Guía](docs/traje-shinobi.md).
- `sh taller.sh armadura shinobi --diseno shinobi`. `armadura_patrones.py` guarda lo común y cada diseño va en su archivo: `armadura_ronin.py` y `armadura_shinobi.py`. Al separarlo se comprobó que el ronin sale idéntico.
- Sin neón: es del jugador. Recluta con los colores de la lámina, Veterano en acero y azul, Campeón en rojo sangre, negro y oro (`TINTE`, en `figura.ts`). Los colores de Veterano y Campeón son decisión de Claude, por confirmar.
- Llevan la misma tela viva que el jugador. No cambian ni sus golpes, ni sus avisos, ni las reglas.

## Kitsune, jefe del coliseo, 27-12-2026

- El usuario dio una lámina (samurái con máscara de zorro blanca, pelo largo con moño, kimono carbón con blasones rojos y dos katanas) y pidió un jefe hecho con la misma técnica que los demás personajes, que aparezca en el coliseo. [Guía](docs/traje-kitsune.md).
- `sh taller.sh armadura kitsune --diseno kitsune`. Comparte cuerpo, esqueleto y patrones con ronin y shinobi. `armadura_kit.py` gana cuatro materiales: porcelana, pintura, carmín y pelo.
- Por confirmar, decisiones de Claude: el nombre, que sea una sexta oleada detrás del Campeón (que se conserva), sus golpes, que a media vida se enfurezca y que antes de él se recupere toda la vida.
- Un jefe es quien tiene `jefe` en su ficha (`reglas.ts`): barra propia, anuncio y no muere de un solo remate. `furia` cambia sus golpes a media vida.
- Sin neón, que es del jugador. Los trazos de la máscara y los blasones se encienden en rojo al enfurecerse. No se usa el contorno, porque el contorno rojo avisa del golpe imparable.
- Bajo la hakama la pierna va 2,6 cm más fina: los muslos asomaban entre los pliegues. Es solo en este traje; el cuerpo del guerrero no cambia.
- La máscara no lleva colmillos ni morro redondeado: cara humana de planos duros, ceño en V y orejas que nacen de la propia máscara.
- De 40 partidas simuladas gana 14 quien esquiva casi todo, 19 quien para casi todo y ninguna quien machaca un botón. Antes de la sexta oleada eran 22 y 28. A Kitsune, llegando con la vida entera, le ganan unas dos de cada tres veces.

## Kurogane, jefe de la ciudad, 28-12-2026

- El usuario dio una lámina (samurái de acero con kabuto de cuernos, máscara mecánica y circuitos de luz roja) y pidió otro jefe para la explanada de la ciudad, con la misma técnica que Kitsune. [Guía](docs/traje-kurogane.md).
- `sh taller.sh armadura kurogane --diseno kurogane`. El frente se calca de la lámina con `calco`. La lámina no enseña la espalda: es propuesta de Claude.
- Cada escenario tiene sus oleadas: `oleadas` en `Partida` y `OLEADAS_CIUDAD` en el distrito. Kurogane cierra la ciudad. Kitsune sigue cerrando la Plaza del Ocaso, también al llegar por la calzada. `Taller.abre` carga solo el jefe que toca.
- La luz roja sale de la lámina. Por eso su katana es de acero y sin luz, y no lleva contorno rojo fijo: el filo y el contorno rojos siguen avisando solo del golpe imparable. Al enfurecerse, a media vida, sus circuitos pasan a naranja.
- Corrección del usuario, 28-12-2026: pidió mejorar texturas y arte, «en especial el casco». El casco y la máscara se rehicieron calcados de una ampliación de la lámina, con láminas, remaches, volutas y cantos en escalera. El acero dejó de tener nubes: ahora va cepillado (trama `acero`), y en el combate refleja en bandas de corte limpio. No volver al acero manchado ni a una nariz que sobresalga: la máscara se apoya en un rostro alisado y la malla del traje no lleva cabeza. La copia web pasa de 115 000 a 156 000 triángulos y el jefe cuesta alrededor de 1 ms más por fotograma que el Campeón.
- 28-12-2026: el usuario aprobó el casco y las texturas de Kurogane tal como están. No cambiarlos sin que lo pida.
- Por confirmar, decisiones de Claude: el nombre, los golpes (tenaza, martillo, ariete, coz y yunque) y que entre después del Campeón.
- De 40 partidas simuladas con las oleadas de la ciudad gana 8 quien esquiva casi todo, 25 quien para casi todo y ninguna quien machaca un botón. Con Kitsune, medido el mismo día, son 14 y 19. A Kurogane le conviene pararle los golpes.

## Rai, el caballero de SoloWarriors, 28-12-2026

- El usuario pidió mejorar a Rai con la herramienta de armaduras. SoloWarriors solo se leyó: la versión nueva vive en este proyecto y allí Rai sigue igual. [Guía](docs/traje-rai.md).
- `sh taller.sh armadura rai --diseno rai`. Se conserva el diseño que aprobó allí: un solo color marfil, simétrico, oro labrado, sin cara, penacho y telas rojas, escudo doblado y espada de bronce. `armadura_labrado.py` traza roleos y cenefas a medida, sin tramas repetidas, y sirve para otros trajes.
- Correcciones del usuario: la cabeza se veía desproporcionada y el tórax enorme, y después el casco seguía grande. El peto añade 1 cm al ancho del cuerpo y el yelmo 2,4 cm al de la cabeza. No volver a engordarlos. La robustez va en hombreras y placas, no en el tórax.
- Lo que tapan el peto y el yelmo no se dibuja en `traje`: con la armadura tan ceñida, el cuerpo asomaba al agacharse.
- Por confirmar: llevarlo a SoloWarriors, que usa otro formato y otro esqueleto.
- 28-12-2026: el usuario pidió para Rai movimientos, golpes y efectos propios, como los del Último Guerrero. Se juega en todos los modos con `?heroe=rai` o desde la portada. El héroe por defecto no cambia. `HEROES` en `reglas.ts` dice qué golpes usa cada uno.
- Los golpes de escudo van en la M. Se crean al cargar con posturas clave (`rai-golpes.ts`), como los marciales: en Unreal habrá que exportarlos. `escudo.ts` coloca el escudo en el antebrazo, siempre con la cara hacia fuera.
- Efectos en oro y marfil, sin neón. El escudo no deja estela. El especial comparte daño y programas gráficos con Último Ocaso, con alas en vez de cristal y espectros.
- El faldón de malla no es tela viva: suelto, se salía por encima de las escarcelas. Solo lo son las telas rojas.
- Por confirmar, decisiones de Claude: el reparto por teclas, los nombres, la Carga del Águila (idea de SoloWarriors, código propio), 125 de vida y paso algo más lento.
- De 40 partidas simuladas gana 16 quien esquiva casi todo y 19 quien para casi todo; el Último Guerrero, 14 y 19. Con el especial, 21 y 24, frente a 17 y 18. Machacar botones no gana ninguna. Medido el mismo día en el M5 a 3200 × 2000, esperando a la gráfica y con la máquina cargada: 24 ms por fotograma en calma y 31 en el especial, frente a 27 y 38 del Último Guerrero.

## Teclas de SoloWarriors, 28-12-2026

- El usuario recordó el reparto de SoloWarriors y pidió el mismo aquí, para todos los héroes: **J, K y L, arma; M, coma y punto, puños y pies; O y P, especiales.** No volver a poner la guardia en J ni la pausa en P. Sustituye a lo que digan apartados anteriores.
- Por confirmar, decisiones de Claude: K sigue siendo el tajo rápido y L el fuerte. J es un corte bajo que entra bajo la guardia y, repetido, embestida (Último Guerrero), torbellino (Rai) o ráfaga (Xiake). O y P lanzan el mismo especial, y la Ñ también. La guardia queda solo en E y la pausa en Esc.
- Al mover la siega y el torbellino de Rai a la J, la coma pasó a patada de asalto y circular, y el punto a vuelo con el escudo, algo más suave: antes, aporrearlo ganaba alguna partida.

## Xiake, el samurái de SoloWarriors, 28-12-2026

- El usuario pidió para Xiake lo mismo que para Rai: traje con la herramienta de armaduras y movimientos, golpes y efectos propios. SoloWarriors solo se leyó. [Guía](docs/traje-xiake.md).
- `sh taller.sh armadura xiake --diseno xiake`. Se juega con `?heroe=xiake` o desde la portada. El héroe por defecto no cambia.
- Efectos en blanco de luna, tinta y carmesí, sin neón. Palmas y patadas no pintan estela: dejaban una «X» blanca en el aire, parecida a los arcos que el usuario ya rechazó.
- Las muñecas de Xiake van de postura a postura por el camino corto (`suelta`, en `marcial.ts`). Seguir la hoja en cada instante hacía girar la mano de golpe. Rai y el Último Guerrero no cambian.
- Por confirmar, decisiones de Claude: los nombres, el reparto de golpes, 118 de vida, el paso algo más rápido y el especial Mil Espadas. Se inspira en las espadas voladoras de SoloWarriors, con código propio.
- De 40 partidas simuladas gana 17 quien esquiva casi todo y 13 quien para casi todo; con el especial, 25 y 17. Machacar botones no gana ninguna. Medido en el M5 a 2048 × 1536, esperando a la gráfica y con un rival: 7,3 ms por fotograma en calma y 15 de máximo en el especial, igual que los otros dos. Ningún programa gráfico se compila durante el combate.

## Ronin, Ren y Kira, de SoloWarriors, 29-12-2026

- El usuario pidió «haz las mejoras a Ren, Kira y Ronin». Se entendió como lo mismo que a Rai y Xiake: traje en Blender, reposo, movimientos, golpes, efectos y especial propios, y jugables aquí. SoloWarriors solo se leyó. Guías: [Ronin](docs/traje-errante.md), [Ren](docs/traje-ren.md) y [Kira](docs/traje-kira.md).
- Se juegan con `?heroe=ronin`, `ren` o `kira`, o desde la portada. El héroe por defecto no cambia. Ronin se llama `errante` en archivos y código, porque «ronin» ya era la armadura del Último Guerrero.
- Kira tiene cuerpo propio, `duelista`. Ni el guerrero ni la guerrera guardada cambian.
- Ronin pega a dos manos y es el más pesado; Ren lleva dos hojas cortas y es el más rápido; Kira gira. Efectos: brasa y piedra, violeta y cian, rojo de ocaso. Sin neón turquesa, que es del Último Guerrero.
- Por confirmar, decisiones de Claude: los nombres y el reparto de golpes, la vida (126, 116 y 113), el paso y los especiales Lluvia de Meteoros, Mutilación y Luna Rota, inspirados en los de SoloWarriors con código propio.
- De 40 partidas simuladas, esquivando y parando casi todo: Ronin 21 y 12, Ren 25 y 9, Kira 18 y 16. Con el especial: 29 y 18, 24 y 11, 29 y 12. Machacar botones no gana ninguna. A Ren le cuesta más ganar solo parando.
- Rendimiento medido con la máquina muy cargada por otra sesión: los tres cuestan lo mismo o menos que el Último Guerrero en esas condiciones, sin programas gráficos nuevos durante el especial. Falta medirlo con la máquina en calma.

### Llevados a SoloWarriors, 29-12-2026

- El usuario pidió «reemplaza a los que están en SoloWarriors e intégralos con los controles de teclas, Ki y Maná; los ataques especiales están asociados a Maná». Autoriza a modificar SoloWarriors solo para esto. Rai y Xiake no entraban en el encargo.
- Publicado en SoloWarriors el 29-12-2026 a petición del usuario (`79f0830`), con la Kira de pelo blanco y máscara, que aceptó en lugar de la roja que había allí. Allí llevan las teclas, el Ki, el Maná, las armas y el nivel de ese juego. Se copiaron los modelos de `salida/web` y el movimiento, los golpes y los efectos de `three/src/combate`, en `arpg/src/tlw2/vivo`.
- Diferencias a propósito: en una serie solo derriba el último golpe, los primeros empujan menos y la luna de Kira se gira hacia la cámara. Si se rehace un modelo aquí, hay que volver a copiarlo allí.

### Rediseño de Kira y Ren con láminas del usuario, 29-12-2026

- El usuario dio una lámina para cada uno y los pidió idénticos en detalle, cara, proporciones y postura. En estos dos mandan las proporciones de la lámina sobre la tabla. **Desde el 30-12-2026 los lleva SoloWarriors, a petición suya. El juego de este proyecto sigue con los anteriores.**
- Cuerpos nuevos `espadachina` (Kira) y `cazador` (Ren) en `salida/personajes`. Los demás no cambian. La postura y las medidas de cada lámina están en `recursos/laminas/`; las comparaciones, en `salida/vistas/kira/` y `salida/vistas/ren/`. La Kira anterior está en `salida/armaduras/kira_clasica/`.
- 30-12-2026, correcciones del usuario a Kira: el cuello se ensanchaba hacia arriba, las orejas se veían mal, la mandíbula seguía hasta la oreja y el mentón salió primero robusto y después largo. Ahora: cuello recto, oreja propia separada de la mandíbula y barbilla corta y redonda. No volver a lo anterior.
- No hornear sin `--salida` hasta que los apruebe: escribiría encima de los archivos que usa el juego.
- Las espaldas son propuesta de Claude. El verde azulado de Ren es metal, sin luz: el neón sigue siendo del Último Guerrero.

### Ren con otra figura y la espada Derkinig, 30-12-2026

- El usuario dio una lámina nueva para Ren (chaqueta corta azul y negra, pelo blanco en punta, mandoble de dragón) y pidió rehacerlo idéntico en Blender. El Ren anterior se conserva entero.
- 30-12-2026: el usuario lo aprobó tal como está. No cambiarlo sin que lo pida. El mismo día pidió «ahora exporta este Ren a SoloWarriors»: hecho, en lugar del anterior, y publicado allí el mismo día junto con la Kira nueva, a petición suya (`91e1911`). Allí pelea con el mandoble, con efectos violetas. El Ren que tenía SoloWarriors está en `salida/armaduras/ren_cazador/solowarriors-30-12-2026.zip`. **El juego de este proyecto sigue con el de antes.**
- Archivos con nombre propio, `ren_derkinig`: traje en `armadura_derkinig.py`, cuerpo `mercenario`, medidas en `recursos/laminas/ren_derkinig.json` y comparaciones en `salida/vistas/ren_derkinig/`. [Cómo se hizo](docs/traje-ren.md).
- Corrección del usuario: «fíjate bien en la postura, en especial al de perfil, esa es la correcta». La postura de pie sale de la vista de perfil y está en `ren_derkinig_pie.json`. La del dibujo grande, vista desde abajo, solo sirve para calcar.
- Por decidir si se lleva también al juego de este proyecto: allí Ren pelea hoy con dos hojas cortas.

### Combate de Kira y Ren rehecho, 30-12-2026

- El usuario pidió «mejora sus movimientos, ataques, combate». Cambian reposo, guardia, carrera, esquiva, golpes y estelas de los dos. No cambian sus modelos en el juego: los nuevos siguen sin aprobar.
- Los golpes ya no vuelven a la guardia entre uno y otro: cada uno empieza donde acabó el anterior y pasa el pie contrario.
- `replica`, en `HEROES`: tras una parada justa o una esquiva por los pelos, J, K o L sueltan un contragolpe sin coste. De momento solo lo tienen ellos.
- Sus estelas pintan solo el tajo, sin la carga, y acaban en punta (`sinCarga`, en `figura.ts`).
- Fallo corregido para todos: a veces el remate se cortaba tras el primer tajo y el rival no moría. Al hacha le pasaba siempre. Al arreglarlo, el hacha gana 37 de 40 esquivando y 33 parando, y Ronin 33 parando: **falta reajustar su dificultad, si el usuario quiere.**
- Por confirmar, decisiones de Claude: los nombres Rosa, Rueca, Media Luna y Contraluz, y el contragolpe.
- 30-12-2026: el usuario pidió «exporta estos personajes a SoloWarriors, reemplaza a los Ren y Kira». Hecho y publicado el 30-12-2026; el Ren de aquel encargo lo sustituyó después el del mandoble. Se quitaron las letras «LAVIA» de la katana de Kira.
- Correcciones suyas al verlos allí: Kira tenía «postura de robot» y después «los hombros muy caídos». El reposo nuevo solo está en SoloWarriors: peso en una pierna, cadera y hombros en sentidos opuestos, brazos sueltos y clavículas que no siguen al brazo que cuelga.
- Aquí el contragolpe se pierde si se pulsa pronto, en plena voltereta. En SoloWarriors está arreglado (`CORTA`, en `reglas.ts`). Aquí se probó y se deshizo: esquivando casi todo, Kira pasaba de ganar 22 a 38 de 40 y Ren de 19 a 36. Para traerlo hay que endurecer antes otra cosa.

## El Verdugo, jefe de los cuernos, 30-12-2026

- El usuario dio una lámina (caballero demonio con cuernos, púas, calavera al cinto, faldón roto y martillo en llamas) y pidió un jefe enemigo idéntico, en Blender. [Guía](docs/traje-verdugo.md).
- 30-12-2026: el usuario lo aprobó tal como está. No cambiarlo sin que lo pida. Pidió no llevarlo a ningún juego: no añadirlo al combate ni a SoloWarriors hasta que lo diga.
- Cuerpo nuevo, `coloso`. Los demás no cambian. Corrección del usuario: «la cadera está rara, la anatomía rara». Cintura, cadera y muslo hacen ahora una sola curva: no volver al escalón.
- La espalda, los costados, la pierna derecha y la cara oculta del martillo son propuesta de Claude, aprobada con el conjunto. El nombre es provisional. El logotipo de la lámina es de otra marca y no se copia: antes de publicarlo hay que comprobar de quién es el diseño.
- 30-12-2026: el usuario pidió «hazle sus golpes, movimientos y efectos de combate». Tiene reposo, carrera, ocho golpes, rugido y fuego vivo. Sigue fuera de las oleadas y de la página de inicio: se prueba en `combate.html?modo=coliseo&duelo=verdugo`. Su modelo no cambia.
- Por confirmar, decisiones de Claude: los golpes y sus nombres, 275 de vida, la furia a media vida y el Juicio, golpe rojo cuya llama corre por el suelo y se evita hacia un lado.
- Es el primer jefe con cuerpo, arma y golpes suyos: `propio`, en `JEFES` (`figura.ts`). Los demás siguen con el cuerpo del guerrero. A solas es tan difícil como Kurogane.

## Reposo y golpes menos rígidos, 29-12-2026

- El usuario pidió mejorar los reposos y que los movimientos de combate dejaran de verse rígidos, en todos los personajes. Se cambió solo el movimiento: `reglas.ts` quedó idéntico, así que no varían daño, tiempos ni dificultad.
- La rigidez venía de tres cosas: cadera, pecho y mano llegaban a la vez a su máximo; las articulaciones frenaban en seco; y el Último Guerrero y todos los rivales compartían el mismo reposo, agachado y casi inmóvil.
- `reposos.ts`: cada uno espera a su manera. Último Guerrero erguido con la punta al frente; recluta inquieto; veterano con la hoja en alto; Campeón con el puño en la cadera; Kitsune de perfil con la hoja escondida; Kurogane como una estatua que respira. Rai y Xiake tienen el suyo en `rai-golpes.ts` y `xiake-golpes.ts`. Las posturas son decisión de Claude, por confirmar.
- `cuerpo.ts`, para todos: el tronco se adelanta hasta 60 ms al brazo (`TIRA`), lo que frena sigue y se asienta con muelles (`SIGUE`), el tronco se enrosca al cargar, y tras pelear jadean. Los tajos originales ya no se encogen hasta hacerse una bola. La hoja conserva el instante del impacto.
- Cuando la hoja va al suelo (`suelo`) o el cuerpo salta (`brinco`), todo eso se apaga: si no, la hoja se hundía 20 cm más y la rodilla daba un tirón en el tornado.
- `herramientas/rigidez.mjs` lo mide y `pruebas/naturalidad.test.ts` lo vigila. La mano va ahora de 18 a 56 ms por detrás de la cadera, según el personaje; antes, de −8 a 15. Cuesta 3 µs más por luchador y fotograma, y unos 0,2 s más de carga.
- Todo se calcula en el navegador: en Unreal habrá que exportar los reposos y rehacer los muelles.

## Por decidir

- Qué motor lleva el juego principal: seguir en Three.js o pasar el combate a Unreal.
- Protagonista, mundo y si se mantienen el estilo y la cámara del primer combate.

## Coliseo de pruebas, 27-12-2026

- El usuario eligió una plaza central circular, desgastada y de inspiración helénica fantástica. Pidió galerías de dos y tres plantas, columnas, piedra mojada con reflejos y atardecer anime violeta, rosa y azul oscuro. Cuidar la profundidad y la luz y sombra de cada estructura.
- Plaza del Ocaso es el entorno por defecto del combate y el visor. El modelo anterior sigue como `coliseo`. La primera versión tenía un radio jugable de 11,9 m. Se bajó la inclinación inicial de cámara y se abrió el campo visual para incluir las fachadas.
- `sh taller.sh ocaso` genera BLEND, GLB y FBX con oclusión por vértice y comprime el GLB web sin cambiar los pivotes. `three/src/combate/ocaso.ts` añade caliza, erosión, cenefas, reflejo plano, cielo y luces de los braseros. El acabado en tiempo real se ve en `combate.html` y `plaza.html` (1 frontal, 2 aérea, O cambia la luz). El FBX requiere reproducir esos materiales y luces en Unreal.
- Cielo y caliza propios generados con ImageGen, documentados en `docs/cielo-ocaso.md`. SoloWarriors se consultó como referencia visual y técnica.
- El primer intervalo del reloj se limita a 0–50 ms. Tras una carga lenta podía ser negativo y hundir la cámara bajo la plaza.

## Ampliación de la Plaza del Ocaso y reloj solar, 27-12-2026

- El usuario pidió menos ruinas, una atmósfera más oscura y una plaza más amplia. El generador conserva el tamaño de las losas centrales, añade anillos hasta los 21 m de radio y aleja la periferia. Quedan dos templos, galerías discontinuas, seis columnas cercanas y siete braseros a 17,85 m del centro. El reloj solar de bronce roto, los acueductos y la niebla ocupan el claro hacia el ocaso.
- `RADIO` pasa de 11,9 a 16 m en las reglas y sirve para encuadrar los remates. El primer rival entra a 10,9 m del centro para conservar el ritmo inicial. Los demás entran a 15 m. La cámara oculta los obstáculos que se interponen en la visual al acercarse al borde.
- Esta versión empleaba `cielo/eclipse.png`. En Three.js, `ambiente.ts` gobierna los charcos, las ondas, los fragmentos, las grietas hasta el reinicio y los cambios de luz con cada oleada. `santuario.ts` anima el viento, los pendones, los braseros y el brillo del reloj en la quinta oleada. La vista libre permite entrar por `#noche` o `#arriba`.
- Las capturas previas a la retirada del reloj están en `salida/vistas/reloj/`. Para comprobar la ampliación, `three/pruebas/plaza.test.ts` prueba el paso por el límite antiguo, el radio final y la distancia de aparición inicial.

## Ruinas de la tormenta, 27-12-2026

- El usuario pidió retirar el reloj, desgastar más las ruinas, reforzar sombras, niebla y profundidad y oscurecer el cielo. Se eliminaron el reloj, la aguja, el pedestal y el islote del generador de Blender y su iluminación de Three.js. La vista central queda abierta al valle. Se mantienen las cenefas del pavimento, el emblema de los pendones y el radio de combate de 16 m.
- Los dos templos tienen derrumbes distintos, columnas partidas e inclinadas, frisos incompletos, sillares desconchados y cascotes. Las galerías han perdido vanos altos. Se recalculó la oclusión de la arquitectura y se conservaron la geometría y el sombreado por vértice del pavimento.
- El cielo activo es `three/public/cielo/tormenta.png`, generado con ImageGen y documentado en `docs/cielo-ocaso.md`. En Three.js se combinan la sombra móvil de las nubes, la luz rasante y seis capas de niebla animada a distintas distancias fuera del centro. La última oleada mantiene la transición a noche cerrada.
- Las vistas actuales de Three.js están en `salida/vistas/tormenta/`. El modelo GLB comprimido y el original carecen de piezas del reloj. El FBX conserva la geometría, pero los efectos de atmósfera se aplican en Three.js.

## Sin mejoras y golpes contra el suelo, 27-12-2026

- El usuario pidió quitar la elección de mejoras entre combates. No volver a ponerla. Entre oleadas pasan 2,4 s: se recupera un 60 % de la vida (`ALIVIO`) y todo el aguante, y entra la siguiente.
- Las mejoras compensaban la dificultad. Para no endurecer el juego, el guerrero tiene 120 de vida (antes 100), el Veterano 94 (antes 122) y el Campeón 330 (antes 520). De 40 partidas simuladas gana 22 quien esquiva casi todo, 28 quien para casi todo y ninguna quien machaca el botón. Antes eran 27, 21 y 0.
- El suelo solo se daña si la hoja lo toca de verdad, por petición del usuario. Los golpes en el cuerpo, la ejecución y los cuerpos que caen no dejan grietas. El dato es `suelo` en `ATAQUES` (reglas.ts), medido con el recorrido de la hoja: `fuerte3`, `caida`, el último golpe de `vendaval` y el tercero de `serie`.
- En piedra seca saltan chispas y polvo; en un charco, casi todo es salpicadura. Las grietas se abren en abanico hacia donde iba el tajo, con luz del color del luchador que se apaga en 1,5 s, y quedan hasta reiniciar. En los tres golpes grandes además se levantan losas (`losas.ts`) unos 2,6 s. Sin anillos ni discos.

## Rendimiento del combate, 27-12-2026

- Se conserva la resolución del lienzo, el antialiasing, la sombra de 4096 × 4096, el reflejo de 960 × 540 en cada fotograma y las seis capas de niebla. La simulación sigue a 120 pasos por segundo.
- Las correcciones intermedias de la animación recalculan solo las ramas necesarias. Se sigue escribiendo la pose de los 69 huesos. Las piezas de un mismo luchador comparten la textura del esqueleto cuando coinciden los huesos y sus matrices inversas. Se libera al retirar la figura.
- La escena actualiza sus matrices una vez para ambas cámaras. La niebla interpola una tabla de ruido precalculada y las ondas caducadas se omiten. Los golpes actualizan solo la región afectada de la textura de grietas. La pausa conserva la imagen y vuelve a dibujar al redimensionar la ventana o restaurar WebGL.
- `three/pruebas/animacion.test.ts` compara las ramas con el recálculo completo en muestras de cada clip del GLB real, incluidos los huesos y el marco de la estela. Se permiten importaciones con extensión TypeScript para que Node pueda ejecutar la prueba sin empaquetar.

### Segunda pasada para acercarse a 60 FPS sin reducir el detalle

- La cámara principal y la del reflejo eligen por separado qué sectores de la plaza dibujar. Las cajas incluyen los tres vértices de cada cara y un margen para el viento en la vegetación. El pavimento del reflector usa el plano local XY. El reflejo mantiene su frecuencia y resolución. Se omiten las filas que el agua no puede leer, con margen para las ondas, el desenfoque y la inclinación de la cámara.
- Las 17 piezas fijas de las ruinas proyectan su sombra en una sola llamada en la capa 1. Solo se descartan las caras que miran al sol durante todo su recorrido lineal. Si cambia la trayectoria solar hay que revisar este criterio en `sectores.ts`. Las columnas que se desvanecen, las telas y los luchadores siguen proyectando su propia sombra. El mapa conserva la profundidad y el filtrado PCF. Su anexo auxiliar de color pasa de RGBA8 a R8 y ahorra 48 MiB a 4096 × 4096.
- Se calculan la posición y el parpadeo de los braseros fuera del cálculo por píxel. Se omiten las luces sin aporte sobre la piedra. Las llamas usan una esfera de visibilidad centrada a la altura del fuego.
- Los luchadores agrupan los contornos compatibles y reutilizan la geometría sin dilatar para la profundidad. Se omiten lecturas de matrices con peso nulo. Al iniciar o reiniciar se libera la armadura anterior después del primer fotograma para conservar los programas gráficos ya compilados.
- Para comparar versiones se usa una partida activa por vez, con el mismo ronin y dos rivales en la cuarta oleada, semilla 125, 60 fotogramas de calentamiento y 360 de combate. Se mide el tiempo real entre fotogramas aunque la simulación avance a intervalos fijos. Revisar el percentil 95 y los fotogramas de más de 33,4 ms además de los FPS. La carga de otros procesos afecta mucho al resultado.

### Materiales de la Plaza del Ocaso

- La caliza de las ruinas y el pavimento conservan las cinco muestras PCF de Three.js. Se rota el disco completo una vez por píxel y se evita evaluar las luces que no contribuyen. Revisar las sustituciones de los fragmentos de Three.js en `ocaso.ts` al actualizar la biblioteca.
- El pavimento consulta la textura de grietas desde que se marca la primera losa hasta el reinicio. Calcula el bronce solo en las franjas de los anillos y la roseta. El canto sin reflejo omite la lectura y, donde las tres muestras del charco coinciden, basta una sola.
- `ondas.ts` prepara las ondas activas antes de dibujar el agua. Conserva el orden, la precisión temporal de WebGL y el máximo de ocho. Las ondas más allá de 3,5 m ya tienen amplitud cero en float32. Las seis capas de niebla evitan las cuatro lecturas finales donde incluso la máxima densidad da opacidad cero.
- Se conserva el orden de dibujo original y el muestreo del cielo. En diez vistas a 1920 × 1080 con los mismos efectos, incluidas grietas y fragmentos, el cambio máximo de los materiales fue de un nivel en un canal de 8 bits.

### Estabilidad del combate a 2560 × 1440, 27-12-2026

- `pose.ts` actualiza cada textura de huesos una vez por pose, también para los nudos del faldón. Three.js cambia el contador de fotograma al entrar en el reflejo. La señal para renovar la pose es la actualización de las matrices de la figura.
- `instancias.ts` envía los intervalos modificados de chispas, polvo, salpicaduras, cascotes y losas. Se mantienen las capacidades, el orden de las transparencias y el movimiento. `pruebas/transferencias.test.ts` cubre el cierre del búfer circular y el uso de una pose desde varias cámaras.
- Las grietas blancas sobre fondo negro opaco guardan la cobertura en el canal rojo. El lienzo se copia directamente a una textura R8 de 2048 × 2048, con los mismos mipmaps y anisotropía 4. Ahorra unos 16 MiB de textura. En Chrome con Metal coincidieron los píxeles de las diez vistas de control a 1440p, incluidos los impactos y el borrado.
- En los descansos de la arena se prepara un rival por fotograma y se reserva su textura de huesos antes de aparecer. Al iniciar se retiene el material del guerrero del menú junto a los dos rivales de prueba, fuera de escena. Esto sustituye la espera de un fotograma al reiniciar. La katana puede tardar más en aparecer en el reflejo y provocaba dos recompilaciones.
- Para ordenar la armadura y sus contornos, Three.js pedía una esfera por pieza animada al primer dibujo. Se copia la esfera de la geometría común. El descarte se decide aparte con la caja de la pose. En cinco reinicios a 1440p la mediana de tiempo de CPU dentro de `pinta()` del primer fotograma pasó de 57,9 a 4,1 ms.
- Durante la carga se copia un píxel negro con el mismo procedimiento que se usará al marcar las losas. En la secuencia de la cuarta oleada a 1440p, el dibujo del primer impacto pasó de 103,5 a 4,7 ms de CPU. Las mediciones de CPU dentro de `pinta()` no incluyen el tiempo de presentar el fotograma. Medir también el intervalo real entre dibujos y anotar si Blender o Metal están trabajando a la vez.

### Tirones de animación e interfaz, 27-12-2026

- Cada cuerpo reutiliza los vectores y cuaterniones de apoyo de los pies. Se mide el sombrero una sola vez por modelo y se reutilizan los objetos auxiliares del agarre y del brillo de la hoja.
- La tela calcula una caja por cápsula al interpolar la pierna. En cada una de las cinco iteraciones se comprueba la posición actual de cada nudo contra la caja antes del cálculo de contacto. Se conservan los 140 nudos, los pasos de simulación y la corrección de penetración.
- Los avisos de herida y cansancio se reinician con Web Animations. Se conservan los 500 y 250 ms y la aceleración de cada tramo. Dos golpes y dos avisos repetidos dieron la misma opacidad y color en cinco instantes, con cero lecturas de `offsetWidth` frente a cuatro.
- Para comparar la animación entre versiones hay que fijar también la variación aleatoria de los golpes. Coincidieron las matrices de los luchadores, la tela y la espada en 108 muestras de una secuencia de 540 pasos, y las diez vistas de control a 2560 × 1440.
- Medición tras terminar Blender, con Chrome sobre Metal en el Apple M5 y MSAA 4×. En la cuarta oleada con dos rivales se midieron 60 FPS en 1200 intervalos reales y ninguno pasó de 20 ms. Con el reloj del juego, en las sesiones de 3600, 5400 y 7200 intervalos se midieron 57,04, 58,58 y 58,39 FPS respectivamente. Persisten ráfagas de tirones. La actividad de otros procesos varió entre pruebas, así que estas cifras no aíslan la ganancia del código.

### Combate completo a 1440p, 27-12-2026

- `encuadre.ts` mide una vez los vértices afectados por cada hueso después de asignar los pesos del faldón. Al actualizar la pose se transforma la caja de cada hueso con las matrices de la piel. La cámara principal, el reflejo y el sol prueban por separado la caja conjunta, con margen para el contorno máximo y el redondeo de los pesos. Si se modifica el grosor de la tinta o su animación, revisar ese margen. Ante un traje incompatible se sigue dibujando completo.
- En una repetición de 3816 cuadros de las cinco oleadas iniciales se evitaron 11 055 llamadas y 144 978 900 triángulos de las mallas animadas, con los mismos 695 479 004 triángulos de sombra. Coincidieron los píxeles de diez vistas a 2560 × 1440 al activar y desactivar el descarte.
- `silueta.ts` construye dos intervalos de índices al preparar cada traje. La tinta comparte costuras UV cuando posición, huesos, pesos y normal coinciden exactamente. La profundidad puede compartir también las aristas duras, porque el material de sombra no lee normales ni texturas. Si se añade desplazamiento o recorte por textura hay que revisar esta condición. Se conserva el orden de caras y el material visible mantiene sus UV. El coste es un intervalo de índices adicional por geometría compartida.
- El contorno del guerrero pasó de 101 732 vértices distintos a 83 858 y su sombra a 49 093. En el shinobi, de 63 279 a 46 823 y 31 102. Para aislar el cambio se dibujó dos veces cada una de diez vistas sin avanzar la simulación, alternando los índices originales y los compartidos. Los píxeles RGB coincidieron a 1440p.
- La mirada busca al rival más próximo en una pasada y comparte los vectores y matrices auxiliares de uso inmediato. La interfaz reutiliza el conjunto de barras vivas y compacta las cifras en su propia lista. Los cambios de escala de las barras solo se escriben al variar el valor. En 5096 cuadros con Kitsune se pasó de 37 362 a 4464 escrituras de escala CSS, con las mismas 425 muestras de interfaz al fijar el azar.
- Para medir, reproducir las órdenes de la semilla 308 por pasos de simulación a 120 Hz y cronometrar intervalos reales entre fotogramas con el reloj del juego. Separar la sexta oleada de Kitsune del resultado de las cinco originales. Registrar Blender y carga gráfica durante toda la partida.
- Preparar durante la carga también el desvanecimiento de Kitsune. Su tinta y materiales usan variantes distintas a las del shinobi. Antes se crearon dos programas WebGL al desaparecer el jefe. En las dos repeticiones finales se midieron cero programas nuevos y cero errores WebGL durante el combate.
- En la versión local de las 22:34 con Chrome y Metal en el M5, sin Blender, a 2560 × 1440 con MSAA 4×, se ganó la partida de seis oleadas con 46 de vida. En ventana, de la primera a la quinta se midieron 40,16 FPS en 2506 intervalos, P95 de 32,3 ms, máximo de 42,3 ms y 88 por encima de 33,4 ms. La sexta dio 39,31 FPS. Sin ventana se midieron 33,79 FPS en las cinco primeras, con un pico de 147,5 ms. La carga externa varió entre sesiones. Sigue pendiente sostener 60 FPS.

## Cadencia de las seis oleadas, 27-12-2026

- Medir de la entrada de la primera oleada hasta la victoria sobre Kitsune, con los descansos incluidos. Separar la espera inicial y distinguir las pruebas en ventana de las que corren sin ventana. Se cronometran los intervalos entre llamadas de animación de Chrome, sin medir directamente la presentación física del monitor.
- `reloj.ts` avanza al paso más cercano de 120 Hz y conserva el residuo con signo. El redondeo de las marcas del navegador a décimas de milisegundo ya no alterna uno y tres pasos a 60 Hz. El desfase respecto al tiempo acumulado queda acotado a medio paso.
- Durante el descanso, `main.ts` reparte entre cuadros la creación de cada rival, su variante de desvanecimiento y su material opaco. El rival queda opaco aun con el descanso interrumpido. Los materiales del traje se registran una sola vez.
- La sombra de piedra comparte únicamente posiciones idénticas, de 174 444 a 68 761 posiciones, manteniendo los 281 982 índices en el mismo orden de caras. La profundidad de piedra y trajes omite la escritura de color, válida con PCF. Las ondas de golpe descartan píxeles fuera del frente máximo y del umbral de opacidad antes de las lecturas de pantalla. Si el ruido o la dirección pasan a ampliar el radio, revisar el límite del frente.
- En la comparación local sin ventana, semilla 308, M5 con Metal, 2560 × 1440 y MSAA 4×, se fijaron los mismos efectos de golpe en las dos versiones. La referencia dio 59,98 FPS con P99 de 19,5 ms, máximo de 27 ms y 20 intervalos por encima de 20 ms. Con los cambios se midieron 60,00 FPS con P99 de 18,9 ms, máximo de 20,7 ms y 3 intervalos por encima de 20 ms. Ninguno superó 33,4 ms. La carga externa varía entre ejecuciones.

- La versión local con los últimos efectos, probada en ventana a las 23:27 sin Blender, ganó con 46 de vida. En 5024 intervalos dio 60,00 FPS, P95 de 19,2 ms, P99 de 20,1 ms y máximo de 22,5 ms. Hubo 54 intervalos aislados de más de 20 ms, ninguno consecutivo. Todos avanzaron dos pasos. Cero programas nuevos, errores WebGL y tareas largas durante la partida. Con esa versión y su referencia de los mismos efectos, los píxeles RGB de 21 pares de imágenes coincidieron al fijar el azar, la ceniza y la fase de reposo. Son muestras de una secuencia, sin garantía para todas las cargas de la máquina.

- Entrega del 28-12-2026 sobre `aa7d2d6`. Incluye el coliseo con Kitsune y las seis oleadas optimizadas. Conserva la calzada ya publicada. Ciudad, cambios nuevos de la calzada y ataque especial quedan para otra entrega. En la copia aislada pasaron 57 pruebas y la compilación. Repetición local en Chrome sin ventana a 1440p con Metal en M5 y MSAA 4×, semilla 308, victoria con 46 de vida en 5024 intervalos desde la primera oleada. Media de 60,00 FPS, P99 de 18,4 ms y máximo de 23,8 ms. Dos intervalos superaron 20 ms. Cero programas nuevos y errores WebGL durante el combate.

## Puños, patadas y técnicas, 27-12-2026

- El usuario pidió golpes de puño y pie con técnicas avanzadas de artes marciales, efectos como los de la espada y las teclas M, coma y punto. El sonido, que estaba en M, pasó a N.
- M: jab, directo, gancho y revés con giro. Coma: frontal, circular y giratoria; corriendo, voladora. Punto: tornado; tras un puño, dragón; tras una patada, barrido, que ignora la guardia. Se encadenan entre sí y con la espada. El reparto de golpes por tecla es propuesta de Claude.
- No había patadas en los recursos CC0. `three/src/combate/marcial.ts` crea las once animaciones al cargar, con posturas clave y cinemática inversa sobre el esqueleto del guerrero. El cuerpo, el `.glb` y el `.fbx` no cambian: en Unreal habrá que exportar estos clips.
- Mientras pelea con el cuerpo, el jugador empuña la katana del revés, pegada al antebrazo. Solo los usa el jugador; los rivales siguen igual.
- Las estelas usan la pintura de la espada: los golpes que barren dejan un arco y los rectos dos cintas enroscadas. El impacto suelta astillas turquesa y aire, sin sangre. Sin anillos ni discos.
- Corrección del usuario: con la cámara alta de la Calzada no se apreciaban, y los quería más espectaculares y épicos. Todo crece con la distancia de la cámara (`lejos`, de 1 a 1,9). No cambia daño, alcance ni tiempos.
- Correcciones del usuario: rechazó las cintas pintadas (gruesas y cortadas en línea recta), después los arcos finos, por deficientes, y después la ola redonda: **la onda de choque va hacia delante, en la dirección del golpe**. `three/src/combate/impetu.ts` lanza en el contacto una proa de aire con volumen que vuela por delante del puño o del pie, dobla la imagen y deja jirones a su espalda; otra más corta la persigue. El dragón y el gancho suben, pero siempre hacia el frente. En los golpes grandes, el polvo y el aire del suelo salen en abanico hacia delante. Sale también al fallar. No volver a cintas, arcos dibujados ni olas en redondo. La estela pegada al puño o al pie sigue fina y su cabeza acaba en punta.
- Los frentes leen una copia de la pantalla que se hace una vez por fotograma y solo mientras hay alguno vivo. Medidos el 28-12-2026 a 2048 × 1536 en el Apple M5, añadieron unos 2 ms sobre un fotograma de 15 ms, con la gráfica ocupada por otras partidas abiertas a la vez. No comparar tiempos de días distintos: la misma versión da de 6 a 25 ms según esa carga. Medir las versiones por turnos y junto a un sombreador fijo que indique cuánto rinde la gráfica. En calma, la Calzada publicada cuesta unos 6 ms y la local, unos 10. De esa diferencia, el segundo reflejo (`piedra-senda.ts`) supone cerca de 1,4 ms. Van en la capa 2, que el reflejo del suelo no ve. Referencias consultadas y licencia, en HERRAMIENTAS.md; no se descargó ningún archivo.
- `desde` de cada golpe es el instante en que el puño o el pie llega al rival: si se adelanta, la imagen se congela antes del contacto.
- De 40 partidas simuladas, machacar puños, patadas o técnicas no gana ninguna; esquivar casi todo peleando solo con el cuerpo gana 20 (con espada, 22).

## Ataque especial «Último Ocaso», 27-12-2026

- El usuario pidió «un ataque especial con la tecla Ñ, épico». El nombre, la forma y los valores son decisión de Claude, por confirmar.
- El mundo se oscurece y los rivales quedan casi quietos. El guerrero carga agachado, los cruza siete veces mientras el espacio se quiebra como un espejo, acaba de espaldas y todo estalla a la vez. Dura casi 3 s y nadie puede herirlo mientras tanto.
- Gasta entera la barra turquesa (`espiritu`), que empieza llena y sube al herir, parar y esquivar justo. No se recupera entre oleadas. Sin un rival a menos de 10 m la Ñ no gasta nada.
- Alcanza hasta a cuatro rivales. Mata a reclutas y veteranos. Al Campeón y a Kitsune les quita unos 90 de vida y los aturde 1,8 s. Valores en `ESPECIAL` (`reglas.ts`).
- En la arena y en la explanada hay planos de cámara y franjas de cine. En la Calzada se respeta la cámara alta, que solo se acerca un tercio y encuadra a guerrero y rivales.
- Corrección del usuario, 28-12-2026: «se ven muchas líneas, sin efectos especiales». **No volver a los cortes dibujados ni a los hilos.** Ahora hay llama espectral y brasas en la carga, lenguas de fuego y espectros del guerrero en los cruces, un cristal quebrado en trozos que dobla la imagen, un instante a dos tintas y un estallido con volumen, esquirlas y resplandor. Sin anillos ni discos.
- `three/src/combate/cataclismo.ts` contiene fuego, cristal, brasas y resplandor. `especial.ts` lleva los tiempos, la penumbra, los espectros y la cámara. El fuego se calcula a un tercio de resolución en `prepara`, que debe llamarse antes de `mundo.pinta()`. A resolución completa añadía hasta 74 ms por fotograma.
- El reflejo de los charcos no ve `CAPA_AIRE` en ningún escenario (`main.ts`). Sin esa exclusión, el fuego aparecía desplazado en el suelo.
- Solo se agrieta el suelo en los cruces en que la hoja lo toca. Usa clips que ya existían y no cambia el cuerpo. En Unreal habrá que rehacerlo.
- Equilibrio simulado: esquivando casi todo se gana el 48 % de 120 partidas con el especial, frente al 38 % de 160 sin él. Parando casi todo no cambia de forma apreciable (38 % y 41 %). Machacar botones sigue sin ganar ninguna.
- Medido el 28-12-2026 en el M5 a 2048 × 1536, sin Blender: los efectos añaden entre 1 y 9 ms por fotograma, con el máximo en el estallido. En la cuarta oleada, con dos veteranos y la máquina en calma, 60 FPS y ningún intervalo de más de 20 ms, igual que sin los efectos. Con el equipo cargado por otros procesos, una prueba bajó a 36 FPS. No se compila ningún programa gráfico durante el ataque.

## Distrito de la Luna Roja · 27-12-2026

- El usuario pidió un recorrido por casas japonesas tradicionales y cyberpunk, de noche, con neones, farolas urbanas y asfalto mojado y gastado, hasta una explanada que sirve de coliseo. Pidió ensanchar la calle, oscurecer el conjunto, mejorar el arte y las texturas, y después dar más presencia y luz a las farolas.
- **Todo recorrido mantiene la vista ARPG hasta entrar en la explanada.** El usuario pidió que las estructuras no impidan ver al personaje. En la ciudad, D avanza hacia la derecha, A vuelve, W y S cruzan la calle y la rueda acerca y aleja. El encuadre alto en diagonal (42° de inclinación) se mantiene incluso bajo la puerta. Solo al entrar en el círculo gira hacia el centro y baja durante 1,8 s. En la vista principal se desvanece la parte que tapa al ronin. El reflejo conserva los edificios.
- Opción local `combate.html?modo=ciudad`, separada de la calzada y de la arena original. Se eligieron unos 119 m de recorrido, calzada de 14 m entre bordillos y explanada con el radio de combate de 16 m. El modo usa las oleadas comunes. No se inicia ningún encuentro antes de entrar en el círculo.
- `sh taller.sh ciudad` lee `three/src/combate/barrio.json` y exporta BLEND, GLB, FBX y GLB comprimido. Fachadas con celosías y tejas, restaurantes, tiendas de electrónica, salones de juegos, mercado lateral y pabellón sobre graderíos. [Arte original y prompts](docs/arte-ciudad.md). Los estandartes y los comercios llevan sus propias UV y texturas.
- Three.js aplica el acabado de madera, chapa, cerámica, asfalto y marcas viales. El reflector, los charcos, el vapor, el viento, el rotulado, la visibilidad y la iluminación dinámica son del navegador. Las 18 farolas tienen base de fundición, brazo curvo, molduras de latón y difusor. Seis focos locales siguen las luminarias cercanas, dos con sombras. Se conserva la oscuridad entre zonas iluminadas. Estos efectos se deben reproducir en Unreal.
- La farola se desvanece entera con su halo y haz si obstruye la cámara. El atributo `_FAROLA` del GLB enlaza cada pieza con su luminaria. Se conserva la luz proyectada y el reflejo en el asfalto mientras el poste queda oculto.
- El usuario pidió lluvia suave, especialmente visible bajo las farolas, y pequeñas ondas en los charcos. En Three.js la lluvia cubre la calle y la explanada del distrito. Las gotas se tiñen de ámbar al cruzar los haces de los seis focos activos y quedan tenues fuera de ellos. El tejado del torii resguarda el suelo.
- `lluvia.ts` comparte entre las gotas y el asfalto el cálculo de cada impacto en coordenadas del mundo y el reloj de ambiente. Las ondas usan el mapa de humedad, deforman el reflejo y duran hasta 0,52 s. Las ocho ondas de pisadas y combate quedan disponibles. La lluvia se pausa con la partida y es un efecto de Three.js que habrá que reproducir en Unreal.
- El usuario pidió algo más de presencia de la lluvia al cruzar las farolas, salpicaduras al pisar charcos y revisar el aparente rebote hacia el cielo. Se realzaron el brillo, la longitud y el grosor de las gotas dentro del haz. La cámara del reflector de la ciudad clonaba las capas de la principal y dibujaba las gotas invertidas. Se desactivó `CAPA_AIRE` en esa cámara para conservar el reflejo de la ciudad sin duplicar lluvia ni salpicaduras.
- En la ciudad, `Cuerpo.alPisar` avisa cuando el antepié vuelve a apoyarse tras levantarse. La posición del apoyo y el mapa de humedad determinan dónde nace la onda. Cada pie lanza gotas pequeñas en arcos bajos con alcance según la velocidad. Se mantiene el sistema anterior para esquivas, rivales y otros escenarios.
- 28-12-2026. El usuario pidió ampliar mucho el escenario, añadir calles y callejones y oír lluvia suave y salpicaduras al pisar charcos. Se mantuvo el recorrido directo y se abrieron cuatro manzanas alrededor de la avenida. El Mercado de los Faroles y la Calle Eléctrica se comunican por la Calle de la Estación, el Pasaje de los Izakaya y la Calle de los Baños. Los ejes suman aproximadamente 495 m desde el inicio hasta la arena si se cuentan todas las ramas una vez. El pasaje mide 5,30 m de ancho. La planta y los límites salen de `barrio.json` para Blender y Three.js.
- El minimapa del distrito muestra posición, calles y torii durante la vista ARPG. La distancia de la cabecera es orientativa. El modo de cámara y el acceso al combate siguen dependiendo de entrar en el círculo. Se ampliaron los mapas de luces y de lluvia y se repite la humedad en X y Z para que coincidan las pisadas, las ondas y el sonido en ambas calles nuevas.
- El sonido de agua del distrito se generó con Sound. El bucle estéreo de 19 s tiene un fundido circular. Las cuatro salpicaduras se alternan con variaciones de tono y volumen. El evento que activa los efectos visuales al apoyar cada pie dispara el sonido solo si hay agua. La tecla N silencia todo el juego y la pausa desvanece el agua. El audio y el plano están implementados en Three.js. La geometría se regeneró con `sh taller.sh ciudad`.

## Inicio de la historia en el suburbio · 28-12-2026

- El usuario pidió empezar en un templo a las afueras de la ciudad, con la casa del herrero y la del comerciante. Pidió un suburbio japonés nocturno con más vegetación, casas normales con jardines, plazoletas y un recorrido de al menos 500 m. «Modo dar» se interpretó como ambiente oscuro.
- La historia abre por defecto en `combate.html` y también con `?modo=historia`. Al reiniciar se regresa al patio del templo. Se conservan los accesos directos con `?modo=ciudad` para la avenida, `?modo=coliseo` para el coliseo de prueba y `?modo=senda` para la Calzada del Abismo.
- Se eligió el nombre Templo de la Luna. Desde el patio (Z 670) hasta la puerta (Z 152) hay 518 m de separación longitudinal y unos 532 m por las curvas. Los ramales y la avenida interior quedan fuera de la cuenta. El HUD muestra la longitud del eje restante redondeada hacia arriba. En los ramales es aproximada. La prueba de distancia mide el movimiento del guerrero sin desvíos y verifica el mínimo de 500 m. El recorrido de centro a puerta con D y Mayús mide 531,4 m al interpolar el cruce en el paso de simulación de 120 Hz. Tarda unos 70 s corriendo o 111 s caminando. Tras la puerta hay que elegir las calles del distrito con WASD.
- La casa del herrero lleva fragua, yunque y armas. La del comerciante tiene mostrador y toldo. Se diseñaron los exteriores sin introducir oficios interactivos, diálogos ni economía. Hay veinte viviendas con jardín, una paralela con tres cruces y dos plazas transitables con bancos, farolillos y jardines que se pueden rodear. Una tiene pabellón y cerezo, la otra santuario y rocalla. El camino continúa entre pagodas, bambú, pinos, arces y casas junto al canal. El puente bermellón cruza el río.
- `blender/scripts/suburbio.py` usa las herramientas de `ciudad.py`. El perfil compartido en `three/src/combate/barrio.json` guarda Z, centro X y semiancho en metros. Regenerar con `sh taller.sh ciudad`. Los modelos del suburbio se incluyen en los archivos de ciudad para Blender, Three.js y Unreal. Los materiales dinámicos de granito, el medallón de luna, el agua, los efectos y el plano se aplican en Three.js. La cámara conserva la vista ARPG. El plano se desplaza para que se distingan los cruces.

## Ampliación del Distrito de la Luna Roja · 28-12-2026

- El usuario pidió una ciudad mucho mayor, irregular, con curvas, callejones sin salida y pequeñas plazas. El coliseo ocupa la esquina superior derecha del mapa. Se mantuvo el centro de combate en X 0, Z 0 y se extendió la ciudad hacia la izquierda y hacia abajo. La vista ARPG solo cambia al entrar en la explanada.
- La red urbana tiene 27 tramos de 1.472 m en total, seis plazas con hitos y nueve callejones con portones. Desde el acceso directo a Ciudad hay unos 382 m por el eje de la ruta corta. Se puede rodear el mercado por el Canal y llegar al Teatro desde la Forja o desde la Calle Eléctrica. Se conserva el seguimiento de curvas con D en el suburbio. En la ciudad se elige el rumbo con WASD.
- Las coordenadas y curvas de la ciudad se editan en `blender/scripts/trazado.py`. Regenerar con `sh taller.sh ciudad`. El generador ensambla las manzanas y el suburbio, produce Blender, FBX y GLB y guarda la red en `three/src/combate/calles.json`. `barrio.json` conserva el enlace a la puerta y el perfil del suburbio. El minimapa identifica plazas doradas y fondos violetas. El indicador estima metros por las calles.

## Vegetación del arrabal y de la Plaza del Ocaso · 28-12-2026

- El usuario pidió mejorar arte, diseño y textura de los árboles y de la vegetación. Se eligieron arces en carmín y ámbar, pinos podados por pisos, un cerezo de copa abierta con pétalos en el suelo y bambú con nudos. Los jardines combinan azaleas, helechos y hierbas. En la plaza se conservan cuatro arces en la periferia y se renovaron la hiedra y las espigas. La Calzada del Abismo sigue sin árboles.
- `blender/scripts/flora.py` genera troncos con raíces, ramas ahusadas y grupos de hojas curvados. El arrabal enlaza las mallas de los árboles y agrupa las plantas bajas por zona. La semilla de las plantas se separa de la de las casas. Las llamadas a `reserva` en `suburbio.py` conservan el avance anterior del generador de parcelas.
- `recursos/vegetacion/flora.png` es una textura original de 16 celdas. Para redibujarla se usa `python3 recursos/vegetacion/atlas.py` con Pillow y NumPy. Después hay que ejecutar `sh taller.sh ciudad` y `sh taller.sh ocaso`. El atlas se incrusta en los GLB y FBX. En Unreal, usar un material de dos caras con la máscara alfa a 0,36 y multiplicar el color del atlas por el color de vértice. Falta comprobar la importación en Unreal.
- `three/src/combate/flora.ts` comparte el viento entre hojas y sombra. La copa recoge la luz de faroles del distrito y se despeja ante el jugador. El viento y la iluminación dinámica se aplican en el navegador. Las pruebas de `three/pruebas/flora.test.ts` comprueban el atlas incrustado, las UV y que la hiedra no se duplique en las mallas de hierba. Las capturas del juego están en `salida/vistas/vegetacion/`.

## Cuadrícula urbana del Distrito de la Luna Roja · 28-12-2026

- El usuario aclaró que el distrito debe parecer una gran ciudad como Tokio. El trazado anterior, dominado por curvas, parecía un pueblo. La versión vigente tiene 65 tramos y 2.747 m de calles. Las avenidas atraviesan varias manzanas rectangulares, con calles en T, diagonales y variaciones junto al canal. Se conservan seis plazas, nueve fondos de calle y el coliseo al noreste del plano.
- El cruce central tiene dos pasos de cebra diagonales además de los cuatro laterales. Se añadieron semáforos, barandas, edificios de oficinas y comercios de hasta siete plantas, directorios japoneses y máquinas expendedoras. Las casas de madera se concentran en el sector de los baños. Se conserva la cámara ARPG hasta pisar la explanada.
- Desde Ciudad hay unos 378 m por el Bulevar Central, la Gran vía de la Forja, el Teatro y los Baños. El mapa y el recorrido vigentes están en `salida/vistas/ciudad/mapa-metropolitano.png` y `salida/vistas/ciudad/bulevar-coliseo.mp4`. Las vistas anteriores corresponden a otra red de calles.

## Rutas del suburbio y exploración · 28-12-2026

- El usuario señaló que antes bastaba mantener D y que faltaban motivos para explorar. Pidió no limitar la distancia. La calle del templo acaba en la plaza del santuario. Se eliminó el seguimiento automático de las curvas. W y S permiten elegir salida incluso si se llega al murete. Mantener G amplía el mapa. Continúa la cámara ARPG alta hasta el coliseo.
- La red del suburbio suma unos 2,20 km. Las rutas de ejemplo por el eje de las calles hasta la puerta son Pinos y puente bermellón (601 m), bambú y pasarela (677 m) y ermita, casa de té y puente de la luna (936 m). Las tres pasan por las casas del canal. Los enlaces permiten combinar rutas y desviarse por el dōjō. El HUD estima la distancia mínima restante por la red. El plano vigente es `salida/vistas/suburbio/mapa-rutas.png`. El vídeo recorrido.mp4 y mapa-general.png corresponden al antiguo trayecto lineal.
- Se eligieron dos mejoras opcionales para esta partida. Los amuletos de los pinos y del monte aumentan en 20 la vida máxima y en 25 el aguante máximo, respectivamente. Se recogen al acercarse, una vez por partida. Los guardias del puente y el veterano del dōjō permiten retirarse sin recompensa y volver. Vencer al veterano restaura vida y espíritu. Estos encuentros no consumen oleadas del coliseo. Al reiniciar se restablecen.
- `three/src/combate/arrabal.json` define nodos, vías, patios, amuletos y encuentros. `barrio.json` conserva los extremos y el recinto del templo. Blender usa la misma red mediante `sh taller.sh ciudad`. El agua, la máscara del pavimento, los talismanes animados, el mapa y los encuentros son de Three.js. Se comprobó el GLB y se generó el FBX sin probarlo en Unreal. Se adaptó la integración al cambio simultáneo de las plazas urbanas sin pedestales.

## Avenida del Puerto, estacionamiento y cruces · 28-12-2026

- El usuario pidió autos, motos, bicicletas y detalles urbanos sin tapar al personaje, quitar los elementos poco naturales de los cruces y empezar abajo a la izquierda. Ciudad empieza y reinicia en X 207, Z 262, en la avenida del Puerto. Historia mantiene el templo y su acceso por la puerta. El coliseo sigue arriba a la derecha y conserva la transición de cámara.
- El distrito suma 68 tramos y 2.876 m de calles. Desde el nuevo inicio la ruta corta marca unos 453 m. Se quitaron los pedestales, sus colisiones, los medallones de las seis plazas y la X de pintura del cruce central. Los pasos de cebra permanecen en los accesos. Las rejillas con vapor se sitúan al borde de la calzada.
- Hay 56 automóviles y furgonetas, 21 motos y 39 bicicletas estacionadas. Se modelaron en `blender/scripts/vehiculos.py` con mallas compartidas, además de parquímetros, bancos, soportes, contenedores, armarios eléctricos y conos. El trazado guarda sus dimensiones para Three.js. La prueba de distrito compara el archivo de juego con las colisiones. Regenerar con `sh taller.sh ciudad`. El mapa y el video vigentes son `salida/vistas/ciudad/mapa-puerto.png` y `salida/vistas/ciudad/puerto-coliseo.mp4`.

## Acabado de los vehículos bajo la lluvia · 28-12-2026

- El usuario pidió corregir formas demasiado rectas, texturas uniformes y la falta de reflejos, luz y sombra en autos, motos y otros objetos. Se reconstruyeron las cinco familias de vehículos con paneles curvados, lunas, ópticas, neumáticos y aros perfilados, y se detallaron bancos, parquímetros, contenedores y cuadros eléctricos. No se añadieron recursos externos.
- Se conservaron los 116 emplazamientos, dimensiones de colisión, desvanecimiento ante el guerrero, recorrido y cámara ARPG. El atributo por vértice `_ACABADO` en el GLB separa pintura, vidrio, metal y goma. En Three.js, `pintura-vehiculo.ts` proyecta los rótulos próximos desde su atlas, usa focos reales de la calle y aproxima el cielo y las ventanas lejanas. Hay microgotas, escurridos, suciedad baja y oclusión bajo chasis y ruedas después del reflejo del suelo.
- Regeneración con `sh taller.sh ciudad` para Blender, GLB y FBX. La prueba de distrito comprueba el atributo y la independencia de las celdas de reflejo. Comparación en `salida/vistas/ciudad/vehiculos-comparacion.jpg` y cámara de juego en `salida/vistas/ciudad/vehiculos-lluvia.mp4`. El video anterior hasta el coliseo conserva el acabado previo. Los primeros planos usan una cámara de inspección y no cambian la del recorrido.

## Fachadas, viviendas y comercios bajo la lluvia · 28-12-2026

- El usuario pidió reducir la uniformidad de las fachadas y mejorar texturas, luces, sombras y reflejos en ventanales con un detalle comparable al de los vehículos. Se conservaron el trazado, la posición de los vehículos, la cámara ARPG y el desvanecimiento ante el jugador. Se usaron los atlas existentes y geometría original.
- `blender/scripts/fachadas.py` define variaciones para las galerías, miradores, balcones, lamas, toldos, entradas y casas del arrabal. `ciudad.py` exporta el atributo `_CRISTAL` en la capa emisiva y los segmentos `vitrinas` de los 390 escaparates ya situados en el distrito. Se regeneraron BLEND, GLB, FBX y GLB comprimido con `sh taller.sh ciudad`.
- En Three.js, `neones.ts` agrupa letreros repetidos y comparte sus índices con las carrocerías y los cristales. `revestimientos.ts` añade relieve, humedad, sombra bajo cornisas y luz de los rótulos en altura. `ventanales.ts` refleja escaparates, letreros y farolas según la perspectiva. Los interiores y las plantas lejanas se simulan. Estos materiales se verificaron en Three.js local.
- Comparación en `salida/vistas/ciudad/fachadas-comparacion.jpg` con cámara de inspección y recorrido ARPG en `salida/vistas/ciudad/fachadas-lluvia.mp4`. La prueba de distrito verifica segmentos de vitrinas y atributos de los paños en el GLB comprimido.

## Mundo abierto de 4 × 4 km · 28-12-2026

- El usuario pidió un mundo de 4 × 4 km de borde irregular, con el distrito en el centro y más grande, edificios de dos a cuatro pisos con subida a las terrazas, más suburbios, zona industrial para batallas, templos, bosques, ríos y riachuelos, castillo en ruinas con caminos en alturas y otras zonas. Referencia: el escenario 1 de SoloWarriors, que se interpretó como su mundo abierto (`arpg`), solo leído. Aquel tiene 30,5 km² de tierra y este unos 9.
- Es un modo aparte, `combate.html?modo=mundo`. Historia, ciudad, calzada y coliseo no cambian. El distrito y el arrabal de la historia están dentro, a cota 0 y sin modificar.
- Decisiones de Claude por confirmar: los nombres, las zonas añadidas (lago, arrozales, cantera, fuentes de vapor, cementerio, faro, pescadores, estandartes), 33 campos de batalla que se conquistan, volver a la zona al caer y la tecla R para otear.
- Se mantiene la vista ARPG alta. Solo cambia al entrar en la explanada y mientras se mantiene R. Lo que tapa al guerrero se recorta.
- `sh taller.sh mundo [datos|texturas|modelos]`. Relieve en `mundo_relieve.py`, trazado en `mundo_trazado.py`, piezas en `mundo_kit.py`, `mundo_ciudad.py`, `mundo_pueblo.py` y `mundo_flora.py`. `datos` tarda unos 40 s y escribe `three/public/mundo/`, 13 MB en total.
- El terreno es una rejilla de 2 m. Un desnivel mayor de unos 3 m entre puntos se dibuja en dientes, y por eso los riscos se suavizan. Las terrazas del castillo conservan el corte vertical.
- `Luchador.suelo` guarda la cota que se pisa e `y` sigue siendo la altura del salto. Golpes, cifras, chispas (`PISO` en `efectos.ts`) y tela suman esa cota. En los demás modos vale 0.
- En los shaders no caben tildes ni eñes en los nombres.
- `three/pruebas/mundo.test.ts` sube a pie por escaleras de dos, tres y cuatro pisos y recorre las rampas, el puente alto y la torre del castillo y el muelle del lago. Si se mueve una rampa hay que pasarla: el hueco de medio metro entre rampa y muralla dejaba patios sin acceso.
- Medido el 28-12-2026 en el M5 a 2048 × 1536 y sin rivales: 60 FPS parado en ciudad, Minami, cedros, industria, bambú y castillo, sin intervalos por encima de 21 ms. Corriendo, cada fotograma cuesta entre 8 y 14 ms de mediana, con picos aislados de hasta 23 ms, medidos esperando a la gráfica porque la ventana estaba oculta. Falta medir una partida real con la ventana a la vista y con varios rivales.
- El kit para Unreal son 184 piezas y el terreno en `mundo.fbx`, más alturas y colocación. El agua, la lluvia, la luz y los materiales mezclados del suelo son del navegador. No se ha probado en Unreal.

## Creador de personajes, 29-12-2026

- El usuario pidió recrear los maniquíes de prueba y el coliseo simple, y una herramienta para crear personajes. Corrección suya: **no es una página estática, es una skill que usan Claude y Codex y que mejora con cada personaje**. Los personajes se hacen conversando, para ir más rápido y con mejor acabado.
- La skill es `.claude/skills/crear-personajes` y `.agents/skills` la enlaza para Codex. Sus correcciones van a `aprendido.md`. Una corrección que se repite se arregla en el código.
- 29-12-2026: a petición del usuario se puede llamar desde cualquier proyecto. `~/.claude/skills/crear-personajes` y `~/.agents/skills/crear-personajes` son enlaces a la de aquí: hay una sola. Si esta carpeta se mueve o cambia de nombre, hay que rehacerlos. Trabaja y guarda siempre en esta carpeta.
- `three/src/creador/catalogo.json` es el único sitio donde se añaden trajes, piezas, colores, armas y márgenes. Lo leen la página, Blender y `herramientas/piezas.mjs`.
- El maniquí sale de MPFB con las formas de hombre, mujer, músculo, peso, altura, edad y rostro. Su punto de partida es el cuerpo del guerrero, y por eso las armaduras le ajustan sin tocarlas. Ni el guerrero ni la guerrera guardada cambian.
- `creador.py` y `three/src/creador/{cuerpo,armario}.ts` repiten las mismas cuentas de ajuste. Un cambio en uno va también al otro.
- Un personaje creado se prueba en `creador.html`. Para jugar con él hay que darle golpes propios: la primera es la Capitana. El `.fbx` no se ha probado en Unreal.
- Corrección del usuario: a la capitana le quedaba grande el casco. Las piezas de la cabeza seguían al cráneo, que casi no cambia, y no a los hombros, que en ella encogen. Ahora lo que sobresale del cráneo sigue al ancho del pecho. En el cuerpo del guerrero no cambia nada, y el casco aprobado de Kurogane tampoco.
- 29-12-2026: el usuario aprobó a `capitana` con el casco ya corregido. No cambiarla sin que lo pida. Es la base para otros personajes: para una variante, copiar su ficha con otro nombre.
- 29-12-2026: el usuario pidió dejarla lista como personaje ya creado, para exportarla al juego más adelante. `sh taller.sh creador <nombre>` deja ahora también la copia ligera, `salida/web/<nombre>.glb` y `.json`. Cómo conectar otro al juego, en `aprendido.md`.
- 29-12-2026: el usuario pidió añadirle también golpes y efectos de combate. Se juega en todos los modos con `?heroe=capitana` o desde la portada. El héroe por defecto y su aspecto no cambian. [Guía](docs/capitana.md).
- Golpes en `capitana-golpes.ts`, creados al cargar como los de los demás; espectros del especial en `formacion.ts`. Efectos en ámbar y granate. En Unreal habrá que exportar los golpes y rehacer el especial.
- Por confirmar, decisiones de Claude: nombres, reparto de golpes, 120 de vida y el especial «Última Formación», seis espectros suyos que caen a la vez.
- De 40 partidas simuladas gana 19 quien esquiva casi todo y 11 quien para casi todo; con el especial, 25 y 14. Machacar botones o solo saltar no gana ninguna.

## Estilos de combate del creador, 29-12-2026

- El usuario pidió mejorar la herramienta de creación con mejores movimientos activos y de reposo, golpes de espada, lanza, hacha, espadas dobles y mandoble, artes marciales y cuerpo a cuerpo. [Guía](docs/estilos-de-combate.md).
- Cada ficha elige `estilo`: `espada`, `mandoble`, `dobles`, `lanza`, `hacha` o `marcial`. Con eso el personaje ya se juega en todos los modos, con `?heroe=<nombre>`; `&estilo=` prueba otro con el mismo cuerpo. Los héroes que ya existían no cambian, y la Capitana sin `estilo` pelea con sus golpes.
- Números en `three/src/combate/estilos.ts`, posturas en `estilos/`. `reglas.ts` los suma a los héroes. Animaciones y armas propias, sin descargas.
- Al correr, los brazos llevan el arma a cuestas. En un giro completo, la estela se corta al último tramo para no dibujar un anillo.
- La lámina de Blender enseña guardia, golpe y carrera del estilo. `herramientas/posturas.mjs` las rehace si cambian.
- `sh taller.sh movimientos <nombre> [estilo]` saca los movimientos en `.glb` y `.fbx`. El `.fbx` se reabrió en Blender, no en Unreal.
- Por confirmar, decisiones de Claude: nombres y reparto de golpes, vida y colores.
- 29-12-2026: el usuario pidió «haz un especial propio para cada estilo». Ya no usan los de otros héroes: La Gran Ola (espada), Dragón de Jade (lanza), Montaña Rota (hacha), Ojo del Huracán (dobles), Hoja del Coloso (mandoble) y Palma del Sol (cuerpo a cuerpo). Mismo daño que los demás. Están en `three/src/combate/tecnicas/`, con figuras esculpidas al cargar y sin recursos externos. Nombres e ideas, por confirmar. Los héroes no cambian. En Unreal habrá que rehacerlos.
- De 40 partidas simuladas gana entre 20 y 27 quien esquiva casi todo y entre 3 y 22 quien para casi todo. Con el especial, entre 19 y 31 y entre 0 y 21. Machacar botones o solo saltar no gana ninguna. Falta medir los fotogramas por segundo con la máquina en calma.

## La Senda del Dragón, 29-12-2026

- El usuario pidió «un escenario ARPG muy épico, muy anime japonés profesional, de recorridos largos, de mucha aventura» y después «explanadas de combate». Es un modo aparte, `?modo=dragon`; los demás no cambian. [Guía](docs/senda-del-dragon.md).
- 6,3 km en siete capítulos, cada uno con su hora del día: playa, cerezos, coloso caído, bosque, garganta, torii y cresta nevada. Ocho explanadas de 21 a 25 m de radio, con suelo y emblema propios, y refuerzos cuando caen los primeros rivales.
- Se mantiene la vista ARPG alta. Solo cambia al entrar en la arena de la cumbre, al mantener R y, durante 2,6 s, al llegar a un capítulo (no, si el sistema pide menos movimiento).
- Por confirmar, decisiones de Claude: los nombres, los cuatro sellos que abren la última puerta, los descansos que guardan el viaje, los amuletos (+8 de vida o +10 de aguante), las corrientes de aire y que Kitsune cierre también esta senda.
- El viaje se guarda en el navegador (`tlw2-senda-del-dragon`). Al caer se vuelve al último descanso con todo lo conquistado.
- El suelo y las piezas usan el motor del mundo abierto con otros sombreadores (`estilo`, en `mundo-terreno.ts` y `mundo-piezas.ts`). Sin ese parámetro, el mundo abierto se dibuja igual que antes.
- Machacar un botón gana la primera explanada y casi ninguna desde la quinta. Un campeón acompañado de dos veteranos era casi imposible: por eso llega como refuerzo.
- 29-12-2026: el usuario pidió mejorar «arte, texturas, luces y sombras». Se repintaron los suelos, la roca, la corteza y las copas, y cada suelo se mezcla con el vecino según su altura, sin bordes borrosos. Los emblemas van tallados, con canto nítido.
- Luz: el borde de la sombra se enciende de color, el relieve recoge el sol y las piezas se oscurecen al pie. `abriga` (`dragon-escena.ts`) calcula al cargar la penumbra ancha bajo copas y rocas, que también hace de sombra a lo lejos. Hay haces de sol en el bosque, los arces y el alba.
- Al repintar un suelo, mantener su tono medio (`TONO`, en `dragon_texturas.py`): de él dependen los colores de cada capítulo. Los suelos casi lisos llevan menos altura (`ALTO`); con más, la arena se mezclaba a rayas.
- Medido el 29-12-2026 a 2048 × 1536, esperando a la gráfica y sin rivales: de 7,6 a 10 ms por fotograma, cerca de 1 ms más que con los sombreadores anteriores. Falta medir una partida real con la ventana a la vista. El `.fbx` no se ha probado en Unreal.
- 29-12-2026: el usuario pidió «más caminos y lugares». Hay seis caminos apartados, unos 8 km que salen de la senda y vuelven a ella, con trece lugares nuevos (diecisiete en total con los que ya había), nueve combates, siete descansos y ocho amuletos más. La ruta principal y sus ocho explanadas no cambian.
- Se conserva la vista ARPG alta: lo alto va siempre al norte del camino. En los caminos apartados manda su propia hora del día y no se anuncian capítulos. Los viajes guardados antes siguen valiendo.
- Por confirmar, decisiones de Claude: los nombres de caminos y lugares, que descubrir un lugar llene el aguante, y que todos sean opcionales.
- Falta medir los tiempos con la máquina en calma: el 29-12-2026 otros procesos la ocupaban y los lugares nuevos costaban lo mismo que la senda de siempre y que la capital, que no había cambiado.
- 29-12-2026: el usuario pidió mejorar «las texturas y arte de los caminos, árboles, arbustos, monumentos, antorchas, faroles, fuego (efecto de iluminación)». Solo cambia esta senda; la capital conserva sus sombreadores y sus datos.
- El fuego es una llama dibujada a tres tonos, con brasas y humo. Las ocho luces más próximas al guerrero laten, tiñen piedra, hierba y hojas, se reflejan en charcos y agua, y guerrero y rivales les hacen sombra. Naranja y ámbar, nunca rojo puro, que avisa del golpe imparable. Fuego violeta solo en el santuario del zorro.
- Hay una hoguera en cada descanso, braseros o cestas de fuego alrededor de las explanadas y antorchas en los caminos. Ningún fuego queda dentro de un combate ni en medio de la senda: lo vigila una prueba.
- Rendimiento: un bucle sobre las luces en el sombreador del suelo costaba 10 ms por fotograma en Metal, aunque no hiciera nada. Va desenrollado. Con la máquina cargada, 20,9 ms de media frente a 17,8 de la versión anterior a 2048 × 1536. Falta medirlo en calma.
- Por confirmar, decisiones de Claude: que haya fuego encendido también de día, más tenue, y los charcos en el bosque y los arces.

## La Capital del Dragón, 29-12-2026

- El usuario pidió un escenario que se una con la Senda y llegue a «una ciudad tipo Tokyo», con arte de anime japonés profesional y épico. Es un modo aparte, `?modo=capital`; los demás no cambian. Al vencer en la cumbre aparece el enlace para bajar a la ciudad. [Guía](docs/capital-del-dragon.md).
- 5,5 km en siete capítulos, de la mañana a la noche: montaña, colinas, puente de la bahía, faroles, barrio eléctrico, gran cruce y autopista elevada. Ocho explanadas, cuatro sellos fuera del camino y final en una azotea a 196 m.
- Es otra ciudad, distinta del Distrito de la Luna Roja, que sigue igual. Usa el motor de la senda con `Paisaje` (escena), `Relato` (reglas) y `#ifdef CAPITAL` (sombreadores).
- Se mantiene la vista ARPG alta, con las mismas excepciones que en la senda.
- Por confirmar, decisiones de Claude: el nombre (la ciudad es Ryūkyō, 竜京), que Kurogane sea el jefe final, los sellos, los desvíos y que el viaje se guarde aparte (`tlw2-capital-del-dragon`).
- Lo que tapaba al guerrero eran los edificios del lado de la cámara y la hierba al llegar a un capítulo. De noche, los luchadores necesitan luz propia sobre el asfalto. Los emblemas muy repetidos o brillantes distraen en el combate.
- Medido en el M5 a 2048 × 1536, esperando a la gráfica y sin rivales: de 5,4 a 10 ms por fotograma, como la senda. Falta una partida real con la ventana a la vista. El `.fbx` no se ha probado en Unreal.

## Página de inicio y HUD, 29-12-2026

- El usuario pidió una página de inicio donde elegir personaje, que aparezca siempre al principio, y un HUD parecido al de SoloWarriors. SoloWarriors solo se leyó. Sustituye a las portadas de cada modo que describen apartados anteriores.
- **La página de inicio sale siempre**, también con `?modo=` o `?heroe=`, que solo dejan algo elegido. «Cambiar de personaje», en la pausa y al final, vuelve a ella. El combate no se carga hasta pulsar «Jugar» y entonces empieza solo.
- Para capturas y pruebas en el servidor local, `?directo` la salta y no empieza la partida.
- HUD: retrato, vida y oleada arriba a la izquierda; plano a la derecha; abajo, el orbe del especial con los colores del héroe delante del círculo dorado del aguante, y la barra de acciones en el centro. Como en SoloWarriors, la barra no lleva iconos de los golpes.
- Los planos de cada escenario se conservan dentro de un marco común. La arena y la Calzada, que no tenían, llevan un radar con los rivales.
- Por confirmar, decisiones de Claude: que en esa página se elija también el escenario, que recuerde la última elección, las frases de cada personaje, contar bajas donde SoloWarriors pone el nivel, y usar los sitios del Ki y el Maná para el especial y el aguante. No se añadieron niveles, Ki ni Maná: las reglas no cambian.
- La raíz del sitio lleva a la página de inicio y el visor pasa a `visor.html`.
- Las imágenes que van en variables de CSS necesitan la dirección completa (`raiz`, en `datos.ts`): con una relativa, en local se ven y en la versión compilada no.
- En la Plaza del Ocaso, a 1440 × 900 y con un rival, el HUD no cambia el tiempo por fotograma: 16,6 ms con él y sin él.
- 29-12-2026: publicado a petición del usuario, con los siete personajes y los siete escenarios que ofrece la página de inicio. En GitHub no están los vídeos ni los originales grandes de `salida/entornos`, `salida/armaduras` y `salida/personajes`: el juego no los usa y alguno pasa del límite de 100 MB por archivo.
