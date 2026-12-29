# Estilos de combate

Seis maneras completas de pelear para cualquier personaje del creador. Se eligen en su ficha con `"estilo"` y no hay que escribir ningún golpe. Cada una trae reposo, guardia, carrera con el arma a cuestas, unos 15 golpes, dos remates, un salto, especial, colores y ondas de choque.

| Estilo | En la ficha | Arma | Cómo se mueve | Especial |
| --- | --- | --- | --- | --- |
| Espada | `espada` | Cualquier katana | Suelto, a una mano, con el puño libre | La Gran Ola |
| Mandoble | `mandoble` | Espada grande a dos manos | Pasos hondos. La hoja no se para: enlaza un tajo con el siguiente | Hoja del Coloso |
| Espadas dobles | `dobles` | Gemelas o dos katanas | Rápido, las hojas nunca llegan a la vez | Ojo del Huracán |
| Lanza | `lanza` | Lanza, la que más alcanza | De punta. La mano izquierda resbala por el asta | Dragón de Jade |
| Hacha | `hacha` | Hacha a dos manos | Pocos golpes y fuertes. La cabeza del hacha arrastra al cuerpo y se recoge despacio | Montaña Rota |
| Cuerpo a cuerpo | `marcial` | Ninguna | Rebota sobre los pies. Puños, codos, rodillas, patadas y una proyección | Palma del Sol |

## Especiales

Uno propio por estilo, con sus gestos, su cámara y su figura. Todos hacen el mismo daño, gastan la barra entera y dejan a salvo a quien lo lanza. No llevan anillos ni líneas dibujadas.

| Especial | Qué pasa |
| --- | --- |
| **La Gran Ola** (espada) | Cruza a todos de un solo tajo y se queda de espaldas. Detrás se levanta una ola con garras de espuma, y rompe sobre ellos mientras envaina |
| **Dragón de Jade** (lanza) | Da con el asta en la losa y sale un dragón que se le enrosca. Cada lanzada lo manda contra un rival. Al final sube y cae de cabeza sobre todos |
| **Montaña Rota** (hacha) | Tres hachazos al suelo. De cada grieta corre una hilera de rocas con lava hacia un rival, y el último salto levanta un pico entero |
| **Ojo del Huracán** (dobles) | Gira hasta levantar una tromba violeta, arrolla con ella, sube por dentro y cae con las dos hojas. La tromba se parte en dos |
| **Hoja del Coloso** (mandoble) | De la espada crece otra de luz, tan larga como lejos esté el rival. Barre a un lado, al otro, y la deja caer |
| **Palma del Sol** (cuerpo a cuerpo) | Seis golpes que sueltan palmas de luz. Se aparta, junta un sol en las manos y lo suelta en una palma gigante |

Los nombres y las ideas son propuesta de Claude, por confirmar. Son del navegador: en Unreal habrá que rehacerlos.

## Teclas

| Tecla | Espada | Mandoble | Dobles | Lanza | Hacha | Cuerpo a cuerpo |
| --- | --- | --- | --- | --- | --- | --- |
| K o clic | Tajo, revés, estocada | Tajo alto, ascendente, corona | Cruz, tijera, aspas | Estocada, corte, ráfaga | Tala, revés, hendidura | Uno-dos, codo, ascendente |
| L o clic derecho | Alto, molinete, juicio | Luna, molino, verdugo | Alud, ciclón, guillotina | Cenital, hélice, clavada | Tronco, torbellino, sismo | Palma, martillo, montaña |
| J | Corte bajo, flecha | Surco, ariete | Rastrillo, estampida | Rasante, carga | Garfio, arado | Patada a la canilla, rodilla |
| M | Puño, codo | Pomo, guarda | Pomo, doble pomo | Contera, empuje | Cabeza del hacha, hombro | Gancho al hígado, ráfaga |
| , (coma) | De frente, de lado | De frente, de lado | De frente, giratoria | De frente, circular | Pisotón, talón | Lateral, giratoria |
| . (punto) | Barrido | Talón a plomo | Tornado | Tornado | Derribo | Proyección |
| F | Salto y golpe contra el suelo, en todos | | | | | |
| O o P | Especial, en todos | | | | | |

## Cómo se usa

- **En la ficha.** `"estilo": "lanza", "arma": "lanza"`. Si no se dice estilo, se deduce del arma.
- **Verlo sin pelear.** `creador.html?ficha=<nombre>`: los selectores «Cómo pelea» y «Arma», y la lista de sus golpes uno a uno.
- **Jugarlo.** Tras `sh taller.sh creador <nombre>`, en `combate.html?heroe=<nombre>`, en todos los modos. Para probar otro estilo con el mismo cuerpo: `combate.html?heroe=capitana&estilo=hacha`.
- **Llevarlo a Unreal.** `sh taller.sh movimientos <nombre> [estilo]` deja en `salida/movimientos/` un `.glb` y un `.fbx` con el esqueleto y una animación por movimiento, a 60 fotogramas por segundo. El `.fbx` se ha vuelto a abrir en Blender, no en Unreal.

La Capitana no cambia: sin `estilo`, pelea con sus golpes propios.

## Dónde está cada cosa

| Archivo | Qué guarda |
| --- | --- |
| `three/src/combate/estilos.ts` | Números: tiempos, alcance, daño, coste, vida, color, qué golpe sigue a cuál |
| `three/src/combate/estilos/<estilo>.ts` | Posturas clave de cada golpe, del reposo y de la carrera |
| `three/src/combate/estilos/comun.ts` | Atajos para escribir posturas: a una mano, a dos o en pareja |
| `three/src/combate/tecnicas/` | Lo que se ve de cada especial, un archivo por estilo. `esculpe.ts` modela figuras al cargar, sin archivos, y `materia.ts` les da color |
| `three/src/creador/catalogo.json` | Estilos y armas que ofrece el creador |
| `blender/scripts/armas_formas.py` | Forma de la lanza, el hacha, el mandoble y la gemela |

Para cambiar un golpe: edita su postura, míralo en la página del creador y pasa `cd three && node --test pruebas/errantes.test.ts pruebas/naturalidad.test.ts pruebas/reglas.test.ts`. Si tocas tiempos, daño o alcance, pasa también `node herramientas/equilibrio.mjs 40 2 x lanza` (esquivando) y `40 4` (parando). Si cambias el reposo, la carrera o el golpe principal, `node herramientas/posturas.mjs` rehace las posturas de la lámina de Blender.

## Equilibrio

Partidas ganadas de 40 simuladas con las seis oleadas del coliseo, medido el 29-12-2026:

| Estilo | Vida | Esquivando casi todo | Parando casi todo | Esquivando, con especial | Parando, con especial |
| --- | --- | --- | --- | --- | --- |
| Espada | 119 | 27 | 7 | 31 | 8 |
| Mandoble | 127 | 21 | 4 | 19 | 2 |
| Espadas dobles | 114 | 23 | 22 | 28 | 21 |
| Lanza | 122 | 20 | 9 | 25 | 6 |
| Hacha | 118 | 25 | 7 | 30 | 20 |
| Cuerpo a cuerpo | 118 | 21 | 3 | 25 | 0 |

Machacar un botón no gana ninguna partida, ni soltando además el especial. Solo saltar, tampoco. Mandoble y cuerpo a cuerpo se juegan esquivando: ganar solo parando cuesta más que con los héroes, y a cuerpo a cuerpo casi no se consigue.

Rendimiento de los especiales, medido el 29-12-2026 a 2048 × 1536 esperando a la gráfica y con la máquina ocupada: entre 34 y 37 ms por fotograma de mediana, frente a 42 del Último Ocaso en las mismas condiciones. Ninguno compila programas gráficos durante el ataque. Falta medirlo con la máquina en calma.

## De dónde salen los movimientos

Son originales, hechos con posturas clave y cinemática inversa sobre el esqueleto del maniquí. No se descargó ninguna animación. Lo que se tomó de las fuentes son ideas:

- Una guardia es un lugar de paso, no una pose fija ([ARMA](https://thearma.org/essays/StancesIntro.htm)). Por eso los golpes acaban cerca de donde empieza el siguiente.
- El paso acompaña al tajo, casi siempre en diagonal ([Sword and Pen](https://swordandpen.substack.com/p/umbe-schreiten)).
- El peso del arma manda en la velocidad, el arco y la recogida ([MoCap Online](https://mocaponline.com/blogs/mocap-news/sword-melee-animation-guide)). Lo pesado carga y se recoge más despacio ([Slynyrd](https://www.slynyrd.com/blog/2018/9/8/pixelblog-9-melee-attacks)).
- Una estocada se queda clavada y un arma grande sigue de largo ([My Game Design](https://mygamedesign-frontend.pages.dev/how-do-you-create-weight-and-impact-in-combat-animations)).
- Una carga demasiado larga parece que no responde ([GDQuest](https://www.gdquest.com/library/juicy_attack)).
