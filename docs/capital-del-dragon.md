# La Capital del Dragón

Se juega en `combate.html?modo=capital`, y se llega desde la victoria en [La Senda del Dragón](senda-del-dragon.md). Se regenera con `sh taller.sh capital`, o por partes: `datos` (relieve, calles, piezas y mapa), `texturas` y `modelos` (`salida/entornos/capital.blend`, `.glb` y `.fbx`).

## Dónde se cambia cada cosa

| Qué | Dónde |
|---|---|
| Recorrido, relieve, calles, canal, desvíos y explanadas | `blender/scripts/capital_relieve.py` |
| Edificios, letreros, coches, sellos, descansos y combates de paso | `blender/scripts/capital_trazado.py` |
| Piezas: torres, puente, autopista, arcos, trenes, dragón | `blender/scripts/capital_kit.py` |
| Fachadas, asfalto, aceras y rótulos | `blender/scripts/capital_texturas.py` |
| Refuerzos, oleadas de la azotea y nombres | `three/src/combate/capital.ts` |
| Hora de cada capítulo, asfalto mojado, neones y ventanas | `three/src/combate/capital-luz.ts` |
| Emblemas, trenes, fuegos, farolillos y ciudad lejana | `three/src/combate/capital-escena.ts` |

El motor es el de la senda. Lo que solo vale para la ciudad va tras `#ifdef CAPITAL` o en un campo opcional de `Paisaje`.

## Explanadas

| Explanada | Rivales y refuerzo | Esquivando casi todo | Parando casi todo | Machacando un botón |
|---|---|---|---|---|
| Mirador de las Nubes | 3 reclutas, luego veterano | 20 | 14 | 18 |
| Parque de los Cerezos | veterano y 2 reclutas, luego veterano y recluta | 19 | 18 | 10 |
| Corazón del Puente | 2 veteranos y recluta, luego veterano y recluta | 19 | 16 | 2 |
| Patio del Gran Farol | veterano y 3 reclutas, luego 2 veteranos | 19 | 15 | 4 |
| Plaza del Rayo | campeón, luego 2 veteranos | 16 | 17 | 0 |
| El Gran Cruce | 3 veteranos, luego campeón | 10 | 13 | 0 |
| Nudo del Cielo | veterano y 2 reclutas, luego campeón | 13 | 14 | 0 |
| Umbral de la Torre | 2 veteranos, luego campeón y recluta | 11 | 10 | 0 |
| Azotea, tres oleadas | acaba en Kurogane | 6 | 6 | 0 |

Son victorias de cada 20 partidas simuladas, sin amuletos ni ataque especial y con toda la vida al entrar. Se repiten con `node herramientas/explanadas.mjs 20 capital`, dentro de `three/`.

## Al cambiar algo

- `node --test pruebas/capital.test.ts` recorre a pie la ruta y los desvíos, vuela a la azotea y comprueba puerta, sellos y combates.
- La altura de los edificios cercanos a la ruta está limitada por el lado de la cámara (`tope` y `techo`, en `capital_trazado.py`): si se quita, tapan al guerrero.
- Las torres a menos de 640 m de la azotea se estiran para que asomen sus coronas. Sin eso, arriba solo se ve cielo.
- Al llegar a un capítulo la cámara baja. `alza` la mantiene por encima de la hierba.
- `claro` ilumina a los luchadores de noche. Sin eso no se distinguían sobre el asfalto.
- La luz pintada, los reflejos, el agua, los trenes, los fuegos y el vuelo del dragón son del navegador. En Unreal habrá que rehacerlos.
