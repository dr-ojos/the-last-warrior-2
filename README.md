# The Last Warrior 2

**[Jugar en el navegador](https://dr-ojos.github.io/the-last-warrior-2/)** · necesita ordenador con teclado y ratón.

ARPG con combate en arena. Tres pilares: **Blender** crea los personajes y los entornos, **Three.js** los muestra en el navegador y **Unreal** los recibirá en FBX. Ya hay un primer combate jugable en el navegador.

[Herramientas y licencias](docs/HERRAMIENTAS.md) · [Proporciones humanas](docs/proporciones-humanas.md) · [Unreal](unreal/README.md) · [Memoria](MEMORY.md)

## Uso

Desde esta carpeta:

| Comando | Qué hace |
| --- | --- |
| `sh taller.sh jugar` | Abre el combate en http://127.0.0.1:5460/combate.html |
| `sh taller.sh visor` | Abre el visor en http://127.0.0.1:5460. Usa el mismo puerto que `jugar`: con uno abierto ya tienes las dos páginas |
| `sh taller.sh personaje guerrero` | Cuerpo con esqueleto de 69 huesos y 33 animaciones de combate a 60 fotogramas por segundo |
| `sh taller.sh personaje jugadora --sexo mujer --musculo .7` | Otro cuerpo. No uses el nombre `guerrera`: sobrescribiría la base guardada de la jugadora. También `--peso`, `--altura`, `--edad` y `--clips` |
| `sh taller.sh senda` | Regenera la Calzada del Abismo desde el perfil común y comprime su GLB para Three.js |
| `sh taller.sh ocaso` | Regenera el coliseo de pruebas actual y su GLB comprimido para el combate |
| `sh taller.sh arena coliseo --radio 14 --columnas 12` | Regenera solo el modelo de pruebas anterior |
| `sh taller.sh arma katana --hoja .72` | Katana |
| `sh taller.sh armadura shinobi --diseno shinobi` | Traje de los rivales. [Guía](docs/traje-shinobi.md) |
| `sh taller.sh armadura kitsune --diseno kitsune` | Kitsune, el jefe del coliseo. [Guía](docs/traje-kitsune.md) |
| `sh taller.sh armadura ronin` | Armadura de ronin con luz de neón, a medida del guerrero. También `--color ff2a3c`, `--cuerpo otro` y `--sin-hornear` para probar formas deprisa |
| `sh taller.sh abrir salida/personajes/guerrero.blend` | Abre Blender con los complementos del proyecto |
| `cd three && npm run optimizar -- ../salida/personajes/guerrero.glb` | Copia ligera para la web en `salida/web` |

Cada personaje, arena y arma salen en `.blend`, `.glb` (Three.js) y `.fbx` (Unreal). **Repetir un nombre sobrescribe sus tres archivos.** Si retocas uno a mano, guárdalo con otro nombre.

## Armadura de ronin

[Guía de la armadura](docs/armadura-ronin.md): piezas, colores y cómo usarla de plantilla para otros personajes. En el visor se elige como personaje `ronin`. En el combate la lleva el jugador, en una copia ligera que se rehace con `cd three && npm run armadura -- ronin`; los rivales usan el guerrero base.

## Calzada del Abismo

En el servidor local puedes [iniciar el recorrido](http://127.0.0.1:5460/combate.html?modo=senda) o [entrar directamente al Coliseo de prueba](http://127.0.0.1:5460/combate.html). Solo el recorrido carga el puente y sus materiales.

Mantén **D** para avanzar hacia la derecha o **A** para regresar. **W** y **S** permiten cruzar a la otra orilla del camino. Corre con **Mayús** y ajusta la distancia con la rueda. Al llegar al patio, fija al centinela con **Tab** cuando esté cerca. Véncelo para bajar la reja. En la plaza se recuperan la vida y el aguante, la cámara baja a la espalda del guerrero y comienzan las seis oleadas.

El perfil de `three/src/combate/senda.json` define el trazado, las alturas y el ancho para Blender y para el movimiento. Si cambia, ejecuta `sh taller.sh senda` antes de probarlo. El sombreado de piedra húmeda y los reflejos se aplican en Three.js.

## Plaza del Ocaso

El círculo jugable tiene **32 m de diámetro**. El pavimento de piedra húmeda llega hasta los 42 m. El horizonte queda abierto hacia el valle y los acueductos. La niebla cruza los arcos derruidos y los escalones del templo. Las sombras de las nubes recorren la piedra mientras la luz pasa del ocaso a la noche a lo largo de cinco oleadas.

Con el servidor local abierto, [recorre la plaza](http://127.0.0.1:5460/plaza.html), [mírala desde arriba](http://127.0.0.1:5460/plaza.html#arriba) o [entra de noche](http://127.0.0.1:5460/plaza.html#noche). Arrastra para girar la cámara y usa la rueda para acercarte. **1** recupera la vista frontal, **2** muestra los anillos desde arriba y **O** recorre las cinco fases de luz.

Blender guarda la geometría y la oclusión en `salida/entornos/ocaso` en los tres formatos. El visor de modelos muestra el GLB con su propia luz de estudio. El combate y la vista de la plaza usan la copia de `salida/web` y comparten los materiales, el cielo, las sombras, el viento y el reflejo en los charcos de Three.js. Durante el combate, los pasos levantan gotas y los impactos fuertes agrietan el suelo hasta que reinicias la partida. [Recursos gráficos](docs/cielo-ocaso.md).

## Combate

Seis oleadas seguidas, con un respiro entre una y otra que cura parte de la vida: cuatro de guerreros shinobi, el Campeón y, al final, [Kitsune](docs/traje-kitsune.md), el zorro de la máscara blanca. Antes de él se recupera toda la vida.

| Tecla | Acción |
| --- | --- |
| W A S D, Mayús | Moverse, correr |
| Clic o K | Tajo rápido, hasta tres seguidos. Corriendo, embestida |
| Clic derecho o L | Golpe fuerte, hasta tres seguidos |
| M | Puños: directo de izquierda, directo de derecha, gancho y puño del revés con giro |
| , (coma) | Patadas: frontal, circular alta y giratoria de talón. Corriendo, patada voladora |
| . (punto) | Técnica. Sola o tras un tajo, patada tornado; tras un puño, puño del dragón; tras una patada, barrido, que entra bajo la guardia |
| Espacio o V | Esquivar rodando |
| E o J | Guardia. Púlsala justo antes de cada golpe para pararlo. El rival sigue su serie, pero cada parada llena su barra amarilla y al final se rinde |
| F, o golpe fuerte corriendo | Salto con caída. Gasta 40 de aguante. Si aciertas, rebotas hacia atrás; si fallas o lo repites mucho, quedas vendido |
| Contorno rojo en un rival | Golpe imparable del Veterano, del Campeón y de Kitsune. Esquívalo en el último momento y quedará abierto |
| Golpe fuerte junto a un rendido | Lo remata. El Campeón y Kitsune pierden 170 de vida y se levantan |
| Tab | Fijar a un rival |
| Ratón o flechas | Cámara |
| P, N | Pausa, sonido |

También hay código para mando, sin probar con uno.

- `src/combate/reglas.ts` contiene todas las reglas y los números de vida, daño y tiempos. No depende de Three.js.
- `src/combate/marcial.ts` construye las animaciones de puño y pie a partir de unas pocas posturas clave. Para retocar un golpe se cambian sus posturas; en la consola, `E.ficha('Marcial_Circular', [0, .23, .33])` las enseña sobre fondo claro.
- `src/combate/impetu.ts` lanza hacia delante las ondas de choque de puños y patadas. El tamaño, el origen y la inclinación de cada una están en `GOLPES`.
- `src/combate/cuerpo.ts` mueve el cuerpo sobre la animación: inercia, zancada, pies clavados, resortes al cargar y encajar golpes, mirada y torsión de los huesos.
- El compás de cada golpe es su `curva` en `reglas.ts`: pares de segundos e instante de la animación. Más tiempo antes del tajo da más carga; menos durante el tajo, más pegada.
- En la consola del navegador, con `npm run dev`: `const E = await combate.estudio(); E.mide()` dice si los pies patinan o se hunden y si alguna articulación da tirones. `E.poses` y `E.tira` sacan hojas de posturas.
- `cd three && npm test` prueba las reglas.
- `cd three && node herramientas/equilibrio.mjs` juega 480 partidas solo y dice cuántas gana. Úsalo después de cambiar vida o daño.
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
| `salida` | Lo generado. En GitHub solo están los `.glb`: los `.blend` y `.fbx` se rehacen con `taller.sh` |

## Publicar

Cada subida a la rama `main` pasa las pruebas, compila `three` y actualiza el enlace para jugar (`.github/workflows/publicar.yml`). El visor queda en `/visor.html`.
