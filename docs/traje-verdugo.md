# El Verdugo, jefe de los cuernos

Hecho en Blender el 30-12-2026 a partir de la lámina del usuario: caballero demonio con yelmo de cuernos, armadura de púas, tiras de hueso en el pecho, calavera al cinto, faldón roto y martillo en llamas. **Aprobado por el usuario el 30-12-2026 tal como está: no se cambia sin que lo pida.** No está en ninguna oleada ni en SoloWarriors, por decisión suya; se puede probar en un duelo aparte.

![Tres cuartos, perfil y espalda](../salida/vistas/verdugo/vistas.jpg)

## Qué es de la lámina y qué es propuesta

- De la lámina: silueta, postura, proporciones, piezas y colores de frente. El color sale de proyectar el propio dibujo sobre el modelo.
- Propuesta de Claude: el nombre, toda la espalda (hueso repetido, espina de placas, paños de detrás), los costados, la pierna derecha con la greba de la izquierda y la cara oculta del martillo.
- La lámina lleva el logotipo de otra marca. No está en el modelo. La lámina, su pintura y la comparación (`salida/vistas/verdugo/lamina-y-modelo.jpg`) se quedan en el ordenador del usuario y no se suben a GitHub.

## Cómo se rehace

1. Cuerpo, `coloso`, de 1,99 m: `sh taller.sh personaje coloso --sexo hombre --musculo 1 --peso .34 --altura .75 --medidas recursos/laminas/verdugo.json`
2. Prueba rápida: `sh taller.sh armadura verdugo --diseno verdugo --cuerpo coloso --sin-hornear --rico`
3. Definitivo: lo mismo con `--textura 4096` y sin las dos últimas opciones. Copia ligera: `cd three && npm run armadura -- verdugo`

| Archivo | Para qué |
| --- | --- |
| `salida/armaduras/verdugo.blend` | Plantilla con las piezas sueltas y el esqueleto |
| `salida/personajes/verdugo.glb` y `.fbx` | Vestido, con 33 animaciones y los huesos del maniquí de Unreal |
| `salida/armas/verdugo_katana.glb` y `.fbx` | El martillo, con su llama |
| `salida/web/verdugo.glb` | Copia ligera, unos 91.000 triángulos y 2,5 MB, sin el martillo |

El diseño está en `blender/scripts/armadura_verdugo.py`. Casi todo se traza en píxeles de la lámina con `calco_px.py`, que sirve para otras figuras de una sola vista. Las medidas y la postura están en `recursos/laminas/verdugo.json`.

## En el combate

![Siega, salto, cornada, juicio, fragua y rugido](../salida/vistas/verdugo/combate.jpg)

Solo se le encuentra en un duelo de prueba, `combate.html?modo=coliseo&duelo=verdugo`. No está en ninguna oleada ni en la página de inicio. Pelea con su propio cuerpo, `coloso`, un 10 % más grande.

Todo le pesa: carga con el cuerpo entero y le cuesta frenar el martillo. En reposo lo coge junto a la cabeza, como en la lámina; al pelear la mano corre 22 cm por el mango (`CORRE`).

| Golpe | Cómo es | Cómo se responde |
| --- | --- | --- |
| Siega | Barre a una mano y lo devuelve de revés con otro paso | Se para o se esquiva |
| Losa | A dos manos, de arriba al suelo | Se para o se esquiva |
| Garra y mazo | Engancha con la garra izquierda y remata con el martillo | Se para o se esquiva |
| Cornada | Baja la cabeza y embiste desde lejos | Se para o se esquiva |
| Salto | Salta y cae con el martillo | Se para o se esquiva |
| Juicio | Golpe rojo. Alza el martillo, espera y lo clava; una fila de llamas corre 5 m por delante | Solo se esquiva, y hacia un lado |
| Fragua | Tres mazazos seguidos al suelo. Solo furioso | Se para o se esquiva |
| Molino | Dos vueltas con el brazo tendido. Solo furioso | Se para o se esquiva |

A media vida **el fuego despierta**: da un rugido que aparta a quien esté cerca, los ojos se le encienden, la llama crece y descansa menos.

- Posturas en `three/src/combate/verdugo-golpes.ts`, fuego en `verdugo-fuego.ts` y números en `reglas.ts`. La llama fija del modelo se oculta en el juego y en su lugar arde una viva, que se queda atrás al mover el martillo. Naranja y ámbar: el rojo puro solo avisa del golpe imparable.
- De 40 duelos simulados gana 21 quien esquiva casi todo y 25 quien para casi todo. Machacar el tajo, ninguno. Solo saltar gana unos 31: es demasiado, pero a Kurogane, a solas, también le ganan 29 así. Hacer que se aparte más del salto apenas lo cambia (`aparta`).
- El fuego cuesta unos 2 ms por fotograma a 2048 × 1536 en el M5, medido con el ordenador muy cargado. No se compila ningún programa gráfico durante el duelo.

## Falta

- Decidir en qué escenario sale.
- Un freno al salto repetido cuando el jefe pelea solo.
- Medir los fotogramas por segundo con el ordenador en calma.
- Unreal: exportar los golpes, que se crean al cargar el juego, rehacer el fuego y probar el `.fbx`.
