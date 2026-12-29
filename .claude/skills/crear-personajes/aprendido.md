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
- Una manga que gira con la muñeca atraviesa una placa rígida. La herramienta ya oculta y mete hacia dentro la tela que va debajo.
- El haori y el kimono cubren hombros y cintura: con ellos, no pongas hombreras ni faja de otro traje.
- En un cuerpo menudo los hombros encogen mucho y la cabeza casi nada. La herramienta ya lleva el vuelo del casco a los hombros; si aún se ve grande, baja `casco` a 0,9 y `cabeza` hasta que salgan unas 8,3 cabezas.
- Un abrigo o haori de dos caras deja asomar el forro al doblarse. En el combate, añádelo a `FORRADOS` en `figura.ts`.
- Un rojo con luz de atardecer sale escarlata. Baja su tono en `figura.ts` y compáralo dentro del juego, no en Blender.
- Mira siempre la espalda y las posturas de combate: de frente y en reposo casi todo parece bien.
- Codo y muñeca salen unos 3 puntos por debajo de la tabla de proporciones, también en el guerrero aprobado: brazos largos, no cortos. Solo es un fallo si suben.

## Movimiento

Aprendido al hacer los seis estilos, el 29-12-2026 ([guía](../../../docs/estilos-de-combate.md)).

- Nada de anillos, tampoco en un giro completo del arma. La estela de un molinete se corta sola al último tramo (`sinVuelta`, en `figura.ts`).
- Un arma larga se apunta con la derecha y la izquierda resbala por el asta. Pasa el asta por delante o por un lado del tronco: si cruza el pecho, el codo atraviesa el peto.
- Entre dos posturas seguidas, ningún hueso gira más de 60° en un fotograma. Si salta, pon una postura intermedia con los codos neutros.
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

## Personajes aprobados

Los que el usuario ha dado por buenos. Las armaduras aprobadas son las de sus personajes: ronin, shinobi, kitsune, kurogane, rai y xiake.

| Ficha | Quién es | Sirve de base para |
|---|---|---|
| `salida/fichas/capitana.json` | Capitana, aprobada el 29-12-2026. Mujer de 1,72 m y 8,4 cabezas, armadura de Kurogane en laca granate, cordones dorados, luz ámbar y piernas de ronin | Mujeres con armadura pesada: proporción de cabeza, cuello y casco (`cabeza` −0,3, `cuello` −0,3, `casco` 0,9) y reparto de `tonos` |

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
7. Los trajes `errante` (Ronin), `ren` y `kira` ya están terminados, pero no en el catálogo. El usuario aún no los ha aprobado. Kira va sobre el cuerpo `duelista`.
