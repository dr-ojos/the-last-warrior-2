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
| `sh taller.sh personaje guerrera --sexo mujer --musculo .7` | Otro cuerpo. También `--peso`, `--altura`, `--edad` y `--clips` |
| `sh taller.sh arena coliseo --radio 14 --columnas 12` | Arena de losas y ruinas |
| `sh taller.sh arma katana --hoja .72` | Katana |
| `sh taller.sh abrir salida/personajes/guerrero.blend` | Abre Blender con los complementos del proyecto |
| `cd three && npm run optimizar -- ../salida/personajes/guerrero.glb` | Copia ligera para la web en `salida/web` |

Cada personaje, arena y arma salen en `.blend`, `.glb` (Three.js) y `.fbx` (Unreal). **Repetir un nombre sobrescribe sus tres archivos.** Si retocas uno a mano, guárdalo con otro nombre.

## Combate

Cinco oleadas contra el guerrero base, con una mejora entre una y otra y el Campeón al final.

| Tecla | Acción |
| --- | --- |
| W A S D, Mayús | Moverse, correr |
| Clic o K | Tajo rápido, hasta tres seguidos. Corriendo, embestida |
| Clic derecho o L | Golpe fuerte, hasta tres seguidos |
| Espacio o V | Esquivar rodando |
| E o J | Guardia. Levantada justo a tiempo aturde al rival |
| Tab | Fijar a un rival |
| Ratón o flechas | Cámara |
| P, M | Pausa, sonido |

También hay código para mando, sin probar con uno.

- `src/combate/reglas.ts` contiene todas las reglas y los números de vida, daño y tiempos. No depende de Three.js.
- `src/combate/cuerpo.ts` mueve el cuerpo sobre la animación: inercia, zancada, pies clavados, resortes al cargar y encajar golpes, mirada y torsión de los huesos.
- El compás de cada golpe es su `curva` en `reglas.ts`: pares de segundos e instante de la animación. Más tiempo antes del tajo da más carga; menos durante el tajo, más pegada.
- En la consola del navegador, con `npm run dev`: `const E = await combate.estudio(); E.mide()` dice si los pies patinan o se hunden y si alguna articulación da tirones. `E.poses` y `E.tira` sacan hojas de posturas.
- `cd three && npm test` prueba las reglas.
- `cd three && node herramientas/equilibrio.mjs` juega 120 partidas solo y dice cuántas gana. Úsalo después de cambiar vida o daño.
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
