# Lo aprendido haciendo personajes

Se lee antes de empezar y se actualiza al terminar cada uno. Reglas cortas, con su porqué.

## Gustos del usuario

- Anime japonés profesional desde el primer boceto. Nunca figura de juguete.
- Los brazos completos y el cuello humano a la vista. Es lo que más veces ha devuelto.
- Manda la lámina. Lo que no enseña es propuesta tuya: dilo.
- El cuerpo del guerrero está aprobado. No lo ensanches ni le pongas más músculo por tu cuenta.
- Nada que cuelgue separado del cuerpo: «flota». El sombrero baja hasta cubrir la cabeza por detrás.
- Máscaras fieras, de planos duros, sin colmillos ni morro redondeado: parecía un mono.
- Cascos y petos ceñidos. Un casco grande o un tórax hinchado desproporcionan la figura. La robustez va en las hombreras. Corregido dos veces, en Rai y en la capitana: el casco, con sus alas, no debe pasar de la mitad del ancho de los hombros armados, y se tiene que ver el cuello.
- El acero va limpio y cepillado, sin manchas ni nubes.
- El neón turquesa es del jugador. Un enemigo solo lleva luz si su lámina la trae.
- El contorno rojo avisa del golpe imparable. No lo uses de adorno.

## Oficio

- Un único color para todo el metal deja plano al personaje. Cambia la placa y conserva el oro, el bronce y las cintas con `tonos`.
- El haori y el kimono cubren hombros y cintura: con ellos, no pongas hombreras ni faja de otro traje.
- En un cuerpo menudo los hombros encogen mucho y la cabeza casi nada. La herramienta ya lleva el vuelo del casco a los hombros; si aún se ve grande, baja `casco` a 0,9 y `cabeza` hasta que salgan unas 8,3 cabezas.
- Un abrigo o haori de dos caras deja asomar el forro al doblarse. En el combate, añádelo a `FORRADOS` en `figura.ts`.
- Un rojo con luz de atardecer sale escarlata. Baja su tono en `figura.ts` y compáralo dentro del juego, no en Blender.
- Mira siempre la espalda y las posturas de combate: de frente y en reposo casi todo parece bien.

- **Si hay lámina, cara y pelo se calcan y se tiñen con ella, como la armadura.** Dibujarlos a mano salió plano y de plástico, y el usuario lo rechazó tres veces. El orden que funcionó: contorno (`calco_rostro.py` ajusta el óvalo y el giro de la cabeza a los puntos medidos en la foto), piel (`calco_piel.py`, desde la imagen ampliada y repasada, `recursos/caras/kira_retoque.mjs`) y pelo (`capa` en `armadura_kira.py`: cada mechón, por su contorno en píxeles).
- Superpón el calco desde el primer rostro y corrige sobre él, no a ojo. «Más volumen en las mejillas» es arriba, bajo el ojo: nunca en la mandíbula, que baja casi vertical hasta la boca y ahí se curva. Una mandíbula recta en V no se parece a la foto.
- **Mandíbula y oreja.** Corregido por el usuario: la cara no puede seguir plana hasta la oreja. La rama sube hasta justo bajo el lóbulo, el ángulo queda a la altura de la boca y detrás hay un hueco en sombra (`borde` de `viste_cuerpo`, `rostro.mandibula`). La oreja es propia (`rostro.oreja`) y el cuello, recto: no se ensancha hacia arriba (`cuello_recto`, `nuca`).
- **Barbilla.** Corregido dos veces: primero robusta y luego, al estrecharla con parches, «larga como una bruja». El contorno se da entero, con una sola curva de la punta a la boca (`molde.barbilla`): corta y redonda. Míralo también de frente y sin inclinar: en la postura de la lámina el escalón no se veía. Vale también para los hombres: en Ren, sin `barbilla`, la quijada salía ancha. Antes de dar la cara por buena, amplía cabeza y lámina a la misma escala.
- Los labios de anime: el superior fino y oscuro, el inferior más corto, lleno y rosado, y la línea de la boca más larga que los dos.
- Enseña la comparación con la lámina antes de llevar el personaje al juego. Se hace con `three/herramientas/superpone.mjs`, por zonas: cabeza, torso, cada pieza. Lo que se vea distinto se lee en píxeles con `--rejilla` y se traza con esos puntos; así salió bien a la primera la hombrera de Ren, que a ojo había fallado.
- Un brazo o una cabeza que no encajan suelen ser un punto mal anotado en la lámina: comprueba que cae en el centro de la manga antes de deformar el cuerpo.
- Pelo: el flequillo se recorta por su contorno en la lámina, en capas que solapan, con pocas hebras finas encima. Puntas sueltas iguales parecen un peine. La nuca y el casco van en una sola superficie, sin escalón. En Ronin, el pelo sigue la curva de la frente y la coronilla queda pegada al cráneo. Revisar ambos volúmenes de perfil para detectar bultos que el frontal oculta.
- Una lámina que se proyecta como pintura trae sus reflejos y el fondo: se borran antes (`calco_kira_pintura.py`), porque en otra postura parecen bultos o manchas.
- Una coraza es lisa: se apoya en un pecho sin relieve (`pecho_liso`), nunca copia el cuerpo de debajo.
- Mota o mancha en la piel: antes de retocar la textura, mira qué cara y qué material se ven. Han sido caras repetidas junto al parche, agujeros de la malla de MPFB y la malla oscura del traje asomando.
- En una prueba de posturas, comprueba que cada imagen es distinta: en Blender 5 una acción cargada de otro archivo no se aplica sin su `action_slot`, y salía cuatro veces la guardia.
- Tras tocar `armadura_heroes.py`, `rostro.py` o el kit, reconstruye también Ren y Ronin: un arreglo para Kira rompió a Ren.
- Lámina pequeña (la de Ren mide 236 × 419): no se proyecta, saldría borrosa. Se miden en ella postura, contorno y colores (`recursos/laminas/<nombre>.json`) y el detalle se modela.
- Pelo corto revuelto: una sola masa peinada desde el remolino, flequillo cerrado y matas de tres puntas (`mata`, en `armadura_ren.py`) donde el contorno de la lámina se rompe. Hojas sueltas por todo el cráneo parecen laurel; sin matas, un casco.
- **Si la lámina trae frente, perfil y espalda, la postura la da el perfil.** Corregido por el usuario con Ren: calcada solo del dibujo grande, el tronco se iba 37° hacia atrás y de frente no se notaba. Apunta en `perfil` cuánto queda cada articulación por delante o por detrás de las caderas, haz un `<nombre>_pie.json` y compáralo con `lado.mjs` antes de vestir el cuerpo.
- Con varios dibujos en la lámina, tiñe con todos (`O.dibujos`, `pinta_vistas`): trae pliegues y sombras que a mano salen planos. Hace falta un mapa de qué es cada píxel, o el azul mancha el negro de al lado. Ejemplo: `ren_derkinig_pintura.mjs`.
- Dos paños de color sobre la misma prenda se hacen en una sola tela, con el color por casilla (`zonas` y `reparte`, en `armadura_derkinig.py`). Superpuestos, parpadean.
- Pelo en punta: cada mechón, entre sus dos bordes calcados (`gajo` y `dibuja`, en `armadura_derkinig.py`), ancho en la raíz y afilado; más ancho en medio parece una corona de plumas. Lo de arriba nace en la frente y se peina hacia atrás. Con anillos iguales alrededor del remolino salía una piña. Mira siempre la cabeza de perfil y ampliada: un mechón calcado de frente puede tapar el ojo (`tras`).
- Un arma dibujada en escorzo se endereza con la matriz que da `calco_vista.py` (línea `ARMA`) y se calca de ahí el contorno, con sus muescas y sus grietas (`derkinig_grietas.mjs`). La vista pequeña no trae ese detalle.
- Mancha negra o borde roto entre dos prendas: suele ser la prenda de dentro asomando un par de milímetros. Recórtala ahí o separa la de fuera, no la pintes.
- Revisa los archivos terminados, no solo la prueba: el arma pintada salía blanca y los negros, grises (`textura_arma` y `sin_brillo`, en `armadura_salida.py`).
- Tela suelta sobre el cuerpo: sepárala de la piel con `despega` y suavízala con `hecha` (`armadura_ren.py`), o el borde sale en dientes.
- Si el usuario pide las proporciones de su lámina, mandan sobre la tabla: `medidas.py` estira tronco, piernas, hombros y ancho de cabeza sin cambiar los huesos. Dilo al enseñarlo.
- **Cadera y cintura.** Corregido por el usuario en el Verdugo: «la cadera está rara, la anatomía rara». Los anchos de `ancho` van en metros del propio cuerpo, no del guerrero: con otra estatura apretaban el muslo y dejaban un escalón. Mira el cuerpo desnudo de frente, de perfil y de espaldas, y que cintura, cadera y muslo hagan una sola curva, antes de ponerle nada.
- **Figura de una sola vista y mucho detalle roto (jefes, monstruos): modela sobre los píxeles.** `calco_px.py` traza cada pieza con puntos de la lámina y le da fondo: `chapa` (placa sobre otra pieza), `bulto` (volumen cerrado), `huso` (cuernos, grebas), `aro` (cintos, golas), `pincho`, `cadena`; `contorno` saca bordes rotos de una máscara. Su `tine` pinta también la cara de atrás y los costados con la pintura de la misma pieza. Ejemplo: `armadura_verdugo.py`.
- Lo que cuelga y no toca nada en la lámina (un jirón que asoma por detrás) hay que alargarlo bajo la pieza de la que sale: de perfil flotaba.
- Si el usuario da un perfil ajeno como guía, manda en frente, nariz, labios y barbilla vistos de lado; de frente sigue mandando su lámina.

## Movimiento

Aprendido al hacer los seis estilos, el 29-12-2026 ([guía](../../../docs/estilos-de-combate.md)).

- Nada de anillos, tampoco en un giro completo del arma. La estela de un molinete se corta sola al último tramo (`sinVuelta`, en `figura.ts`).
- Lo que hace que un golpe parezca pobre es volver siempre a la misma guardia con el mismo pie delante y los brazos a medio estirar. Haz que cada golpe de la serie empiece en la postura final del anterior, cambia de pie y lleva la mano hasta el final del brazo. Ejemplos: `kira-golpes.ts` y `ren-golpes.ts`.
- Con el tronco inclinado, «hacia delante» apunta al suelo: mide la altura de la punta, no la supongas. Así aparecieron hojas metidas 48 cm en la piedra.
- Después de cambiar un golpe, mira la partida entera con `equilibrio.mjs`, también parando y mezclando teclas: así salió un fallo del remate que no se veía en las posturas.
- Un arma larga se apunta con la derecha y la izquierda resbala por el asta. Pasa el asta por delante o por un lado del tronco: si cruza el pecho, el codo atraviesa el peto.
- Entre dos posturas seguidas, ningún hueso gira más de 60° en un fotograma. Si salta, pon una postura intermedia con los codos neutros.
- Un martillo o un hacha grande apoya la cabeza, no la punta: con posturas de espada se hundía 60 cm. `(await combate.estudio()).roce('<tipo>', '<prefijo>')`, en la consola del juego, dice cuánto baja cada golpe y qué partes del cuerpo toca el arma.
- Fuego: lenguas de tamaños muy distintos, con la punta hacia donde venía el arma. Iguales y verticales parecen una hilera de gotas. Las del suelo no despegan la base, y ninguna debe tapar la cara de quien pega.
- La hoja entra en el suelo 3 cm como mucho, y solo lleva `suelo` el golpe que de verdad lo toca.
- Dos hojas nunca llegan a la vez: sepáralas entre 0,1 y 0,2 s o parecen una.
- Una carrera que parece a cámara lenta no se arregla acelerándola: hay que mirar el tronco, que no pase de unos 25°, y que el paso no sea más largo que la pierna. `node herramientas/corre.mjs <nombre>` lo mide y `zancada.ts` lo cambia para todos.
- Un arma pesada no se equilibra con más daño ni dejando que encaje golpes: así ganaba machacando un botón. Lo que funciona es sacar el golpe antes, un filo breve y una recogida larga (`pronto`, `seco` y `libre`): quien esquiva la aprovecha y quien machaca lo paga.
- El fuego y las figuras de un especial van del color del estilo.
- Un especial se recuerda por una figura con cuerpo (ola, dragón, montaña, mano), no por más fuego. Se esculpen al cargar con `tecnicas/esculpe.ts`, y `tecnicas/materia.ts` les da sombra de corte neto. Ejemplo corto: `palma.ts`.
- En esas figuras, casi todo el cuerpo en tono medio y oscuro y muy poco blanco. La primera ola era toda clara y parecía un monte de nieve.
- El frente de aire (`impetu.lanza`) repetido en un especial se ve como anillos desde arriba y como una burbuja de lado. No lo uses ahí.
- Una hoja enorme se ve como una raya si queda de canto: dale grosor y ládeala hacia la cámara (`endereza`, en `coloso.ts`).
- El gesto final tiene que dar en el instante del estallido, y la cámara del remate, de perfil. Hay prueba en `errantes.test.ts`.
- Reposo: nunca de pie y simétrico, «de robot». El peso en una pierna, cadera y hombros en sentidos opuestos, brazos sueltos, según la lámina. Sin pasarse: con el pecho a 5 o 6 grados y las clavículas siguiendo a la mano, los hombros quedaban caídos. Unos 3 grados bastan. Míralo en la pantalla de elegir personaje, no solo en combate.

## Personajes aprobados

Los que el usuario ha dado por buenos. Las armaduras aprobadas son las de sus personajes: ronin, shinobi, kitsune, kurogane, rai y xiake.

| Ficha | Quién es | Sirve de base para |
|---|---|---|
| `salida/fichas/capitana.json` | Capitana, aprobada el 29-12-2026. Mujer de 1,72 m y 8,4 cabezas, armadura de Kurogane en laca granate, cordones dorados, luz ámbar y piernas de ronin | Mujeres con armadura pesada: proporción de cabeza, cuello y casco (`cabeza` −0,3, `cuello` −0,3, `casco` 0,9) y reparto de `tonos` |
| `ren_derkinig` (sin ficha: `armadura_derkinig.py`, cuerpo `mercenario`) | Ren con la espada Derkinig, aprobado el 30-12-2026 y llevado ese día a SoloWarriors. Chaqueta corta azul y negra, pelo blanco en punta y mandoble de dragón | Hombres con ropa moderna, pelo en punta calcado de lámina y armas dibujadas en escorzo |
| `verdugo` (sin ficha: `armadura_verdugo.py`, cuerpo `coloso`) | El Verdugo, jefe aprobado el 30-12-2026. Caballero demonio de 1,99 m con cuernos, púas, faldón roto y martillo en llamas. Con golpes y fuego propios (`verdugo-golpes.ts`, `verdugo-fuego.ts`); fuera de las oleadas, por decisión del usuario | Jefes y monstruos calcados de una sola vista con `calco_px.py`, y cuerpos altos |

## Pasar un personaje al combate

Con un estilo de la ficha no hace falta nada de esto. Es solo para darle golpes y especial únicos.

Hecho con la Capitana el 29-12-2026 ([guía](../../../docs/capitana.md)). Copia su camino, que toca todo lo necesario: busca `capitana` y `cap_` en `three/src/combate`, `three/combate.html`, `three/herramientas` y `three/pruebas`.

Para la página de inicio y el HUD, una entrada en `HEROE` de `three/src/inicio/datos.ts` (nombre, frase, especial, icono, colores y teclas) y su retrato con `npm run retratos -- <nombre>`. Ya no se toca `combate.html` por cada héroe.

La figura, en `figura.ts`:

- Una entrada en `PROPIO` con `tabla: deCreador(FICHA)`, `url` y `cuerpo` apuntando al mismo `salida/web/<nombre>.glb`, que trae traje, esqueleto y animaciones; `espada`, la de `arma` en su `.json`.
- Su tabla de color sale de `materiales` en el `.json`: la fila `traje` + `material` de las tablas que ya existen, pero solo con cuánto aclara (raíz cúbica del producto de los tres), sin su tinte, y 1 en lo `repintado`. Con las tablas tal cual, el granate salía rojo vivo y el pantalón negro, azul.
- La luz, con `luz` del `.json` en vez de `NEON`. `mideSombrero` solo si lleva `kasa`.
- No uses `ancha` en su falda: al correr se levanta arrugada. El pantalón ya sale ceñido bajo las láminas.

Sus golpes y efectos:

- Posturas clave en `<nombre>-golpes.ts`, con el carácter del personaje: la Capitana es una soldado, erguida y siempre hacia delante. Mide antes de poner `suelo` dónde toca la punta de la hoja, y corrige si se hunde más de unos 3 cm.
- Tiempos, daño y vida en `reglas.ts`. Parte de un héroe parecido y pasa `equilibrio.mjs`. Meta: esquivando casi todo, unas 17 a 21 de 40; machacando un botón, ninguna. Alcance, daño y coste de la técnica y del salto son lo que más lo mueve.
- Un color propio que no sea el turquesa del Último Guerrero ni el rojo puro, que avisa del golpe imparable. En la estela, elígelo más saturado de lo que quieres ver: el juego lo aclara. Un ámbar claro salía crema.
- En el especial usa fuego con volumen (`Forma.Estallido`). `Forma.Estela`, vista desde la cámara alta de la Calzada, es un bloque rayado de borde recto, justo lo que el usuario rechazó.
- Míralo siempre también en `?modo=senda`: la cámara alta enseña fallos que en el coliseo no se ven.
- Para comparar cambios, reinicia el servidor si lleva `watch: null`: guarda el primer código que leyó y parece que nada cambia.

## Pendiente de mejorar

1. Que el cuerpo a cuerpo y el mandoble puedan ganar parando: hoy casi no pueden.
2. Pelo suelto y peinados aparte de los de Kitsune y Xiake.
3. Rostro pintado para quien no lleva máscara: hoy es la cara lisa del maniquí, salvo con el traje interior de Xiake. Para otros, `encaja_cara` en `armadura_heroes.py`.
4. La copia para el combate junta los tonos en una textura por traje; quien mezcle cinco trajes llevará diez texturas. Y al correr a tope, el muslo aún tapa la lámina de delante.
5. En la lámina, la hoja de la katana se sale del cuadro en reposo y en guardia.
6. El `.fbx` lleva el color, el relieve y la luz, pero no el metal ni la rugosidad: el formato no admite esa textura combinada. En Unreal hay que conectarla a mano, y aún no se ha probado.
7. `errante` (Ronin) está terminado, pero no en el catálogo ni aprobado. `kira` (cuerpo `espadachina`) y `ren` (cuerpo `cazador`) se rediseñaron con las láminas del usuario y ya los lleva SoloWarriors. El juego de aquí lleva aún los anteriores. Para traerlos, hornear a 4096, copia web, `figura.ts`, retratos y pruebas.
