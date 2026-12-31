# The Last Warrior 2

**[Jugar en el navegador](https://dr-ojos.github.io/the-last-warrior-2/)** · necesita ordenador con teclado y ratón.

ARPG con combate en arena. Tres pilares: **Blender** crea los personajes y los entornos, **Three.js** los muestra en el navegador y **Unreal** los recibirá en FBX. Ya hay un primer combate jugable en el navegador.

[Herramientas y licencias](docs/HERRAMIENTAS.md) · [Proporciones humanas](docs/proporciones-humanas.md) · [Unreal](unreal/README.md) · [Memoria](MEMORY.md)

## Uso

Desde esta carpeta:

| Comando | Qué hace |
| --- | --- |
| `sh taller.sh jugar` | Abre el juego en http://127.0.0.1:5460/combate.html. Siempre sale primero la página de inicio, donde se elige personaje y escenario |
| `sh taller.sh visor` | Abre el visor en http://127.0.0.1:5460/visor.html. Usa el mismo puerto que `jugar`: con uno abierto ya tienes las dos páginas |
| `sh taller.sh personaje guerrero` | Cuerpo con esqueleto de 69 huesos y 33 animaciones de combate a 60 fotogramas por segundo |
| `sh taller.sh personaje jugadora --sexo mujer --musculo .7` | Otro cuerpo. No uses el nombre `guerrera`: sobrescribiría la base guardada de la jugadora. También `--peso`, `--altura`, `--edad` y `--clips` |
| `sh taller.sh creador capitana` | Monta el personaje de `salida/fichas/capitana.json`: lámina de revisión, `.blend`, `.glb` y `.fbx`. Con `--boceto`, solo la lámina |
| `sh taller.sh movimientos capitana lanza` | Reposo, guardia, carrera y golpes de un estilo sobre ese personaje, en `.glb` y `.fbx`. [Estilos](docs/estilos-de-combate.md) |
| `sh taller.sh creador` | Abre la página del creador para ver y retocar personajes en el coliseo de prueba |
| `sh taller.sh maniquies` | Rehace los maniquíes de prueba, de hombre y de mujer |
| `sh taller.sh ciudad` | Regenera el suburbio y el Distrito de la Luna Roja para Blender, Three.js y Unreal |
| `sh taller.sh mundo` | Regenera el mundo abierto de 4 × 4 km. Con `datos`, `texturas` o `modelos` hace solo esa parte |
| `sh taller.sh dragon` | Regenera La Senda del Dragón. Con `datos`, `texturas` o `modelos` hace solo esa parte |
| `sh taller.sh capital` | Regenera La Capital del Dragón, con las mismas partes |
| `sh taller.sh senda` | Regenera la Calzada del Abismo desde el perfil común y comprime su GLB para Three.js |
| `sh taller.sh ocaso` | Regenera el coliseo de pruebas actual y su GLB comprimido para el combate |
| `sh taller.sh arena coliseo --radio 14 --columnas 12` | Regenera solo el modelo de pruebas anterior |
| `sh taller.sh arma katana --hoja .72` | Katana. También `gemela`, `mandoble`, `lanza` y `hacha` |
| `sh taller.sh armadura shinobi --diseno shinobi` | Traje de los rivales. [Guía](docs/traje-shinobi.md) |
| `sh taller.sh armadura kitsune --diseno kitsune` | Kitsune, el jefe del coliseo. [Guía](docs/traje-kitsune.md) |
| `sh taller.sh armadura kurogane --diseno kurogane` | Kurogane, el jefe de la ciudad. [Guía](docs/traje-kurogane.md) |
| `sh taller.sh armadura rai --diseno rai` | Rai, el caballero de SoloWarriors, rehecho. [Guía](docs/traje-rai.md) |
| `sh taller.sh armadura xiake --diseno xiake` | Xiake, el samurái de SoloWarriors, rehecho. [Guía](docs/traje-xiake.md) |
| `sh taller.sh armadura errante --diseno errante` | Ronin, el espadachín de SoloWarriors, rehecho. [Guía](docs/traje-errante.md) |
| `sh taller.sh armadura ren --diseno ren` | Ren, el de las dos hojas. [Guía](docs/traje-ren.md) |
| `sh taller.sh armadura kira --diseno kira --cuerpo duelista` | Kira, la duelista. [Guía](docs/traje-kira.md) |
| `sh taller.sh armadura verdugo --diseno verdugo --cuerpo coloso --textura 4096` | El Verdugo, jefe con yelmo de cuernos y martillo en llamas. Se prueba en `combate.html?modo=coliseo&duelo=verdugo`. [Guía](docs/traje-verdugo.md) |
| `sh taller.sh armadura ronin` | Armadura de ronin con luz de neón, a medida del guerrero. También `--color ff2a3c`, `--cuerpo otro` y `--sin-hornear` para probar formas deprisa |
| `sh taller.sh abrir salida/personajes/guerrero.blend` | Abre Blender con los complementos del proyecto |
| `cd three && npm run optimizar -- ../salida/personajes/guerrero.glb` | Copia ligera para la web en `salida/web` |

Cada personaje, arena y arma salen en `.blend`, `.glb` (Three.js) y `.fbx` (Unreal). **Repetir un nombre sobrescribe sus tres archivos.** Si retocas uno a mano, guárdalo con otro nombre.

## Crear personajes conversando

Pídeselo a Claude o a Codex en este proyecto, o en otro nombrando la skill (`/crear-personajes` en Claude, `$crear-personajes` en Codex): «crea un ronin viejo y delgado con capa roja», o dale una lámina. Los dos leen la skill [crear-personajes](.claude/skills/crear-personajes/SKILL.md), montan el personaje, revisan su [lámina](salida/vistas/personajes/capitana.png) y lo corrigen contigo. Lo que corriges queda en [lo aprendido](.claude/skills/crear-personajes/aprendido.md) y se aplica al siguiente.

Cada personaje elige cómo pelea: espada, mandoble, espadas dobles, lanza, hacha o cuerpo a cuerpo. Con eso ya se juega, en http://127.0.0.1:5460/combate.html?heroe=capitana&estilo=lanza. [Guía de estilos](docs/estilos-de-combate.md).

Las piezas, los colores y los márgenes del cuerpo se amplían en un solo archivo, `three/src/creador/catalogo.json`. Para ver un personaje en movimiento y probarlo contra los maniquíes: http://127.0.0.1:5460/creador.html?ficha=capitana

## Armadura de ronin

[Guía de la armadura](docs/armadura-ronin.md): piezas, colores y cómo usarla de plantilla para otros personajes. En el visor se elige como personaje `ronin`. En el combate la lleva el jugador, en una copia ligera que se rehace con `cd three && npm run armadura -- ronin`; los rivales usan el guerrero base.

## Del Templo de la Luna a la ciudad

[Iniciar la historia](http://127.0.0.1:5460/combate.html) · [Mapa de las rutas](salida/vistas/suburbio/mapa-rutas.png) · [Mapa en el juego](salida/vistas/suburbio/red-plano.jpg).

Desde el patio del templo, pasa junto a la forja y al comerciante. Usa **W A S D** para moverte, **Mayús** para correr y mantén **G** para consultar el mapa. En verde aparecen los amuletos que quedan por recoger y en rojo los rivales. La cabecera estima la distancia más corta por las calles. En la plaza del santuario debes elegir una salida.

| Ruta desde el templo | Hasta la puerta | Qué encontrarás |
| --- | ---: | --- |
| Calle de los Pinos y puente bermellón | 601 m | Gira con **W** en el pabellón. Hay un amuleto de +20 de vida máxima y dos guardias en el puente. |
| Pagodas y pasarela | 677 m | Gira con **S** en el santuario y atraviesa el bambú para evitar a los guardias. |
| Ermita del monte | 936 m | Continúa al sur desde las pagodas. Recoge +25 de aguante máximo, pasa por la casa de té y cruza el puente de la luna. |

Las tres distancias se miden sobre el eje de las calles y terminan junto a la puerta, pasando por las casas del canal. Hay unos 2,20 km de calles en el suburbio. Puedes combinar rutas y tomar un desvío hacia el dōjō. Si vences al veterano recuperas la vida y el espíritu. Los amuletos duran hasta el final de la partida y se conservan en el coliseo. Las casas del herrero y del comerciante siguen siendo exteriores.

[El cruce del santuario](salida/vistas/suburbio/red-giro.jpg) · [Amuleto de la ermita](salida/vistas/suburbio/red-ermita.jpg) · [Los guardias](salida/vistas/suburbio/red-guardias.jpg) · [Dōjō](salida/vistas/suburbio/red-dojo.jpg).

## Distrito de la Luna Roja

[Empezar en la avenida del Puerto](http://127.0.0.1:5460/combate.html?modo=ciudad). Una vez en la ciudad, elige el camino con **W A S D**. El plano muestra al guerrero en turquesa, las plazas en dorado y el torii de la explanada en rojo. **Mayús** permite correr y la rueda ajusta la distancia de la vista ARPG.

[Mapa del distrito](salida/vistas/ciudad/mapa-puerto.png) · [Vehículos en el puerto](salida/vistas/ciudad/vehiculos-puerto.jpg) · [Antes y después](salida/vistas/ciudad/vehiculos-comparacion.jpg) · [Reflejos en movimiento](salida/vistas/ciudad/vehiculos-lluvia.mp4) · [Recorrido anterior al coliseo con sonido](salida/vistas/ciudad/puerto-coliseo.mp4).

[Fachadas antes y después](salida/vistas/ciudad/fachadas-comparacion.jpg) · [Recorrido por los escaparates con lluvia](salida/vistas/ciudad/fachadas-lluvia.mp4) · [Mercado desde la cámara ARPG](salida/vistas/ciudad/mercado-lluvia.jpg).

Las tiendas, casas y oficinas combinan vitrinas, celosías, persianas y balcones. En Three.js los cristales reflejan los locales de enfrente al cambiar el ángulo de visión. Las luces de los letreros tiñen los revestimientos cercanos según su altura. Los primeros planos de la comparación se tomaron con una cámara de inspección.

El distrito tiene 2,88 km de calles, seis plazas y nueve callejones sin salida marcados en violeta. En Ciudad empiezas en la esquina inferior izquierda del mapa, frente al puerto. Recorre la avenida del Puerto y sube por la calle del Motor. Sigue a la derecha por la Calle Eléctrica hasta el Bulevar Central. Gira hacia el Teatro por la Gran vía de la Forja y sube por las calles de las Máscaras y de los Baños hasta el Paseo del Torii. En Historia se conserva el acceso desde el templo.

Las aceras y las bandas de estacionamiento tienen autos, motos, bicicletas con soportes, parquímetros y bancos. La pintura, el vidrio, los cromados y la goma responden por separado a los rótulos y farolas. Los vehículos se pueden rodear por la calzada. Los cruces quedan despejados y los pasos de cebra se sitúan en sus accesos.

Tras el torii se abre una explanada de 32 metros de diámetro. Al pisar el interior del círculo, la cámara desciende y gira hacia el centro. Allí puedes girarla con el ratón o las flechas y fijar a un rival con **Tab**. Al reiniciar vuelves al comienzo de la calle.

Durante el recorrido y en la explanada cae una lluvia suave. Las gotas brillan al cruzar la luz de las farolas y forman pequeñas ondas en los charcos. Al pisar el agua, el guerrero levanta pequeñas salpicaduras que llegan un poco más lejos y suenan con más fuerza al correr. La tecla **N** activa o silencia el sonido. [Ver la lluvia y las pisadas en el juego](salida/vistas/ciudad/lluvia.mp4).

El patio y los extremos del suburbio están en `three/src/combate/barrio.json`. Los caminos, plazas y encuentros se definen en `three/src/combate/arrabal.json`. La red urbana se genera desde `blender/scripts/trazado.py`. Tras cambiar el trazado, regenera el entorno con `sh taller.sh ciudad`. [Arte y texturas](docs/arte-ciudad.md).

## La Senda del Dragón

[Emprender la senda](http://127.0.0.1:5460/combate.html?modo=dragon). Seis kilómetros a pie en siete capítulos, del alba en la playa a un templo nevado sobre las nubes. Otros ocho de caminos apartados salen de la senda y vuelven a ella más adelante.

- Ocho explanadas de combate, cada una con su suelo, su emblema y sus refuerzos. Hay otros veintitrés combates, nueve de ellos en los caminos apartados.
- Diecisiete lugares por descubrir: un pabellón de oro en un lago, un castillo negro, pozas de agua caliente, islas en el aire… El rollo los marca con «?» hasta que llegas.
- Cuatro sellos abren la Puerta del Dragón. Arriba esperan dos oleadas y Kitsune.
- Veinte descansos curan y guardan el viaje. Desde la pausa se vuelve a cualquiera ya visto.
- Mantén R para mirar el horizonte y G para abrir el rollo del camino. Las columnas de pétalos te llevan por el aire.

[Capítulos](salida/vistas/dragon/capitulos.jpg) · [Cumbre](salida/vistas/dragon/cumbre.jpg) · [Lugares](salida/vistas/dragon/lugares.jpg) · [Rollo](salida/vistas/dragon/rollo.jpg) · [Guía para cambiarla](docs/senda-del-dragon.md)

## La Capital del Dragón

[Bajar a la ciudad](http://127.0.0.1:5460/combate.html?modo=capital). Continúa la senda: al vencer en la cumbre aparece el enlace para bajar. Son 5,5 km, de la montaña a una gran ciudad de neón, entre la mañana y la noche.

- Siete capítulos: montaña, colinas, el puente de la bahía, faroles, barrio eléctrico, gran cruce y autopista elevada.
- Ocho explanadas de combate y otros quince encuentros.
- Cuatro sellos fuera del camino abren la Puerta del Cielo. El viento sube a una azotea a 196 m, donde espera Kurogane.
- Su viaje se guarda aparte del de la senda. R mira el horizonte y G abre el plano.

[Capítulos](salida/vistas/capital/capitulos.jpg) · [Azotea](salida/vistas/capital/azotea.jpg) · [Plano](salida/vistas/capital/plano.jpg) · [Guía para cambiarla](docs/capital-del-dragon.md)

## Mundo abierto

[Explorar el mundo](http://127.0.0.1:5460/combate.html?modo=mundo). Una isla de 4 × 4 km, de costa irregular, con el Distrito de la Luna Roja en el centro. En el menú eliges la zona donde empezar.

- **Ciudad.** Tres barrios nuevos rodean el distrito, con edificios de dos, tres y cuatro pisos. En 882 hay escalera exterior hasta la terraza y 381 pasarelas unen unas con otras.
- **Alrededores.** Arrabales, polígono industrial y puerto, templos, bosques de cedros y de bambú, ríos y riachuelos, lago, arrozales, cantera, fuentes de vapor, cementerio, faro y aldea de pescadores.
- **Castillo de la Garza Rota.** Tres patios en alto unidos por rampas, murallas transitables, puentes y una torre derruida que se sube por dentro.
- **Combates.** 33 campos de batalla, en rojo en el mapa. Al vencer a todos sus rivales quedan conquistados. Si caes, vuelves a la zona y conservas lo conquistado. La explanada mantiene sus seis oleadas con Kurogane.

**R** (mantener) otea el horizonte y **G** (mantener) abre el mapa. El resto de los mandos no cambia.

[Mapa](salida/vistas/mundo/mapa.jpg) · [Ciudad](salida/vistas/mundo/ciudad.jpg) · [Terrazas](salida/vistas/mundo/terrazas.jpg) · [Castillo](salida/vistas/mundo/castillo.jpg) · [Industria](salida/vistas/mundo/industria.jpg) · [Templo](salida/vistas/mundo/templo.jpg) · [Bambú](salida/vistas/mundo/bambu.jpg)

El trazado se edita en `blender/scripts/mundo_trazado.py` y el relieve en `mundo_relieve.py`. Para Unreal salen el kit de piezas y el terreno (`salida/entornos/mundo.fbx`), las alturas (`mundo_alturas.png`) y la posición de cada pieza (`mundo_colocacion.json`). El montaje en Unreal no se ha probado.

## Calzada del Abismo

En el servidor local puedes [iniciar el recorrido](http://127.0.0.1:5460/combate.html?modo=senda) o [entrar directamente al Coliseo de prueba](http://127.0.0.1:5460/combate.html?modo=coliseo). Solo el recorrido carga el puente y sus materiales.

Mantén **D** para avanzar hacia la derecha o **A** para regresar. **W** y **S** permiten cruzar a la otra orilla del camino. Corre con **Mayús** y ajusta la distancia con la rueda. Al llegar al patio, fija al centinela con **Tab** cuando esté cerca. Véncelo para bajar la reja. En la plaza se recuperan la vida y el aguante, la cámara baja a la espalda del guerrero y comienzan las seis oleadas.

El perfil de `three/src/combate/senda.json` define el trazado, las alturas y el ancho para Blender y para el movimiento. Si cambia, ejecuta `sh taller.sh senda` antes de probarlo. El sombreado de piedra húmeda y los reflejos se aplican en Three.js.

## Plaza del Ocaso

El círculo jugable tiene **32 m de diámetro**. El pavimento de piedra húmeda llega hasta los 42 m. El horizonte queda abierto hacia el valle y los acueductos. La niebla cruza los arcos derruidos y los escalones del templo. Las sombras de las nubes recorren la piedra mientras la luz pasa del ocaso a la noche a lo largo de cinco oleadas.

Con el servidor local abierto, [recorre la plaza](http://127.0.0.1:5460/plaza.html), [mírala desde arriba](http://127.0.0.1:5460/plaza.html#arriba) o [entra de noche](http://127.0.0.1:5460/plaza.html#noche). Arrastra para girar la cámara y usa la rueda para acercarte. **1** recupera la vista frontal, **2** muestra los anillos desde arriba y **O** recorre las cinco fases de luz.

Blender guarda la geometría y la oclusión en `salida/entornos/ocaso` en los tres formatos. El visor de modelos muestra el GLB con su propia luz de estudio. El combate y la vista de la plaza usan la copia de `salida/web` y comparten los materiales, el cielo, las sombras, el viento y el reflejo en los charcos de Three.js. Durante el combate, los pasos levantan gotas y los impactos fuertes agrietan el suelo hasta que reinicias la partida. [Recursos gráficos](docs/cielo-ocaso.md).

## Combate

Seis oleadas seguidas, con un respiro entre una y otra que cura parte de la vida: cuatro de guerreros shinobi, el Campeón y, al final, [Kitsune](docs/traje-kitsune.md), el zorro de la máscara blanca. En la explanada de la ciudad el último es [Kurogane](docs/traje-kurogane.md), el samurái de acero. Antes del jefe se recupera toda la vida.

| Tecla | Acción |
| --- | --- |
| W A S D, Mayús | Moverse, correr |
| Clic o K | Tajo rápido, hasta tres seguidos. Corriendo, embestida |
| Clic derecho o L | Golpe fuerte, hasta tres seguidos |
| J | Corte bajo, que entra bajo la guardia. Otra vez, embestida |
| M | Puños: directo de izquierda, directo de derecha, gancho y puño del revés con giro |
| , (coma) | Patadas: frontal, circular alta y giratoria de talón. Corriendo, patada voladora |
| . (punto) | Técnica. Sola o tras un tajo, patada tornado; tras un puño, puño del dragón; tras una patada, barrido, que entra bajo la guardia |
| O o P | Ataque especial, Último Ocaso. También con Ñ. Necesita la barra turquesa llena y un rival cerca. La barra se llena al herir, parar y esquivar en el último momento |
| Espacio o V | Esquivar rodando |
| E | Guardia. Púlsala justo antes de cada golpe para pararlo. El rival sigue su serie, pero cada parada llena su barra amarilla y al final se rinde |
| F, o golpe fuerte corriendo | Salto con caída. Gasta 40 de aguante. Si aciertas, rebotas hacia atrás; si fallas o lo repites mucho, quedas vendido |
| Contorno rojo en un rival | Golpe imparable del Veterano, del Campeón y de los jefes. Esquívalo en el último momento y quedará abierto |
| Golpe fuerte junto a un rendido | Lo remata. El Campeón y los jefes pierden 170 de vida y se levantan |
| Tab | Fijar a un rival |
| Ratón o flechas | Cámara |
| Esc, N | Pausa, sonido |

También hay código para mando, sin probar con uno.

El reparto es el de SoloWarriors: J, K y L para el arma, M, coma y punto para puños y pies, O y P para el especial.

En la portada se elige entre el Último Guerrero, [Rai](docs/traje-rai.md#en-el-combate), el caballero de espada ancha y escudo, [Xiake](docs/traje-xiake.md#en-el-combate), el samurái de katana carmesí y palmas, [Ronin](docs/traje-errante.md#en-el-combate), a dos manos, [Ren](docs/traje-ren.md#en-el-combate), con dos hojas cortas, [Kira](docs/traje-kira.md#en-el-combate), con sable y giros, y [la Capitana](docs/capitana.md#en-el-combate), con katana y guantelete. Las teclas son las mismas; los golpes, los efectos y el especial, de cada uno. Enlaces directos: `combate.html?heroe=` seguido de `rai`, `xiake`, `ronin`, `ren`, `kira` o `capitana`.

- `src/combate/reglas.ts` contiene todas las reglas y los números de vida, daño y tiempos. No depende de Three.js.
- `src/combate/marcial.ts` construye las animaciones de puño y pie a partir de unas pocas posturas clave. Para retocar un golpe se cambian sus posturas; en la consola, `E.ficha('Marcial_Circular', [0, .23, .33])` las enseña sobre fondo claro.
- `src/combate/impetu.ts` lanza hacia delante las ondas de choque de puños y patadas. El tamaño, el origen y la inclinación de cada una están en `GOLPES`.
- `src/combate/cuerpo.ts` mueve el cuerpo sobre la animación: inercia, zancada, pies clavados, resortes al cargar y encajar golpes, mirada y torsión de los huesos.
- `src/combate/reposos.ts` dice cómo espera cada personaje: su ciclo de posturas y su temple (`TEMPLES`: respiración, balanceo y pulso de la hoja).
- El compás de cada golpe es su `curva` en `reglas.ts`: pares de segundos e instante de la animación. Más tiempo antes del tajo da más carga; menos durante el tajo, más pegada.
- En la consola del navegador, con `npm run dev`: `const E = await combate.estudio(); E.mide()` dice si los pies patinan o se hunden y si alguna articulación da tirones. `E.poses` y `E.tira` sacan hojas de posturas.
- `cd three && npm test` prueba las reglas.
- `cd three && node herramientas/equilibrio.mjs` juega 480 partidas solo y dice cuántas gana. Con `40 2 arena rai` prueba un solo estilo de juego con Rai; en vez de `rai` valen `xiake`, `errante` (Ronin), `ren`, `kira`, `capitana` y los estilos `espada`, `mandoble`, `dobles`, `lanza`, `hacha` y `marcial`. Úsalo después de cambiar vida o daño.
- `cd three && node herramientas/corre.mjs kira` mide cómo corre un personaje: pasos por minuto, zancada, inclinación del tronco y recorrido de piernas y brazos.
- `cd three && node herramientas/rigidez.mjs xiake --detalle` mide lo natural que se mueve un personaje: cuánto se queda quieto, cuánto va la mano por detrás de la cadera y cuánto sigue al frenar. Sin nombre, los mide a todos.
- `node herramientas/medir-clips.mjs <archivo.glb>` da el instante de impacto de cada animación. Los tiempos de los golpes salen de ahí.

## Carpetas

| Carpeta | Contenido |
| --- | --- |
| `blender/scripts` | Generadores de personajes, arenas y armas |
| `blender/taller` | Scripts de escultura, entornos y efectos copiados de SoloWarriors |
| `blender/perfil` | Complementos de Blender, solo para este proyecto. Se rehace con `sh blender/instalar-complementos.sh` |
| `recursos/animaciones` | 84 animaciones CC0 de Quaternius |
| `three` | Combate (`src/combate`), visor y librerías web |
| `unreal` | Sitio del proyecto de Unreal, aún sin crear |
| `salida` | Lo generado. En GitHub solo están los modelos que usa el juego y algunas imágenes: los originales grandes, los `.blend` y los `.fbx` se rehacen con `taller.sh`, y los vídeos se quedan en este ordenador |

## Página de inicio y HUD

La página de inicio está en `three/src/inicio`. Los textos, colores e iconos de cada personaje y escenario están en `datos.ts`. En la dirección, `?heroe=`, `?modo=`, `?estilo=` y `?zona=` dejan algo elegido, pero la página sale igual. En el servidor local, `?directo` la salta para capturas y pruebas: carga el juego sin empezar y deja `window.combate`.

Los retratos salen de las figuras del juego. Con el servidor abierto, dentro de `three`: `npm run retratos`, o `npm run retratos -- capitana` para uno solo.

## Publicar

Cada subida a la rama `main` pasa las pruebas, compila `three` y actualiza el enlace para jugar (`.github/workflows/publicar.yml`). La raíz del sitio lleva a la página de inicio. El visor queda en `/visor.html`.
