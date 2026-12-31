# La Senda del Dragón

Al vencer en la cumbre continúa en [La Capital del Dragón](capital-del-dragon.md), que usa el mismo motor: lo que se cambie en `dragon-*.ts` o `dragon_base.py` afecta a las dos.

Se juega en `combate.html?modo=dragon`. Se regenera con `sh taller.sh dragon`, o por partes: `datos` (relieve, recorrido, piezas y mapa), `texturas` y `modelos` (`salida/entornos/dragon.blend`, `.glb` y `.fbx`).

## Dónde se cambia cada cosa

| Qué | Dónde |
|---|---|
| Recorrido, relieve, ríos, ramales y puentes | `blender/scripts/dragon_relieve.py` |
| Caminos apartados, lugares con nombre y lagos | `CAMINOS`, `LUGARES` y `LAGOS`, en `dragon_relieve.py` |
| Qué hay en cada lugar, sus combates, descansos y amuletos | `apartados`, en `dragon_trazado.py` |
| Piezas de los lugares: castillo, pabellón, campana, zorro… | `blender/scripts/dragon_lugares.py` |
| Explanadas: sitio, radio y primeros rivales | `COMBATES`, en `dragon_relieve.py` |
| Refuerzos de cada explanada y oleadas de la cumbre | `REFUERZOS` (también los de los caminos apartados) y `OLEADAS_CUMBRE`, en `three/src/combate/dragon.ts` |
| Sellos, descansos, corrientes, amuletos, bosque y adornos | `blender/scripts/dragon_trazado.py` |
| Piezas: coloso, espada, torii, templo, dragón… | `blender/scripts/dragon_kit.py` y `dragon_estatuas.py` |
| Antorchas, braseros, faroles, hogueras, copas de los árboles, arbustos, torii y cantos del camino | `blender/scripts/dragon_arte.py` |
| Dónde va cada fuego y cada canto | `luminarias` y `bordillos`, en `dragon_trazado.py` |
| Llama, brasas, humo y latido de la luz | `three/src/combate/dragon-fuego.ts` |
| Cómo alumbra el fuego y las sombras que proyecta | `lumbre` y `tapado`, en `dragon-luz.ts` |
| Musgo, churretes, laca y pan de oro | `envejece` y `PIEZA_FD`, en `dragon-luz.ts` |
| Hora del día y colores de cada capítulo | `HORAS`, en `three/src/combate/dragon-luz.ts` |
| Texturas de suelos, roca, corteza y hojas | `blender/scripts/dragon_texturas.py`. `TONO` guarda el tono medio de cada suelo y `ALTO`, cuánto pesa su altura al mezclarse |
| Penumbra bajo copas y rocas, haces de sol | `abriga` y «haces de sol», en `dragon-escena.ts` |
| Suelo y emblemas de las explanadas | `emblema` y `SUELO_D`, en `dragon-luz.ts` |
| Cielo, mar de nubes, cascadas, pétalos y vuelo del dragón | `three/src/combate/dragon-escena.ts` |

## Explanadas

| Explanada | Suelo | Rivales y refuerzo | Gana esquivando casi todo | Gana parando casi todo |
|---|---|---|---|---|
| Arena de los Náufragos | Arena rastrillada, olas | 3 reclutas, luego veterano | 30 de 30 | 28 de 30 |
| Pradera de los Duelos | Tierra, flor de cerezo | veterano y 2 reclutas, luego veterano y recluta | 29 de 30 | 23 de 30 |
| Explanada del Juramento | Sillares, sol | 2 veteranos y recluta, luego veterano y recluta | 18 de 20 | 17 de 20 |
| Claro de los Kami | Tierra y musgo, espiral | veterano y 3 reclutas, luego 2 veteranos | 27 de 30 | 16 de 30 |
| Meseta del Trueno | Sillares, tres truenos | campeón, luego 2 veteranos | 14 de 20 | 15 de 20 |
| Terraza de los Arces | Sillares, hoja de arce | 3 veteranos, luego campeón | 11 de 20 | 11 de 20 |
| Explanada de las Nubes | Sillares, copo de nieve | veterano y 2 reclutas, luego campeón | 20 de 30 | 20 de 30 |
| Umbral del Dragón | Sillares, escamas | 2 veteranos, luego campeón y recluta | 14 de 30 | 11 de 30 |

La cumbre, con sus tres oleadas, se gana 8 y 10 de cada 30 veces. Son partidas simuladas sin amuletos ni ataque especial, entrando con toda la vida. Se repiten con `node herramientas/explanadas.mjs 30`, dentro de `three/`.

## Caminos apartados

Ninguno hace falta para llegar a la cumbre. Suman unos ocho kilómetros y cada uno vuelve a la senda por otro sitio.

| Camino | Largo | Sale de | Vuelve en | Lugares |
|---|---|---|---|---|
| Camino de la Sal | 1,5 km | Playa | Cerezos | Aldea de la Sal, Faro de la Grulla, Bambú de los Susurros |
| Camino de la Luna | 2,1 km | Bosque de los Kami | El mismo bosque, más arriba | Lago de la Luna, Túnel de las Glicinas |
| Senda de los Monjes | 1,1 km | Bancales del Arroz | Repisa del Trueno | Pozas del Alba, Monasterio de la Campana |
| Camino del Castillo | 1,4 km | Garganta | Camino de los torii | Castillo de la Grulla Negra, Valle de los Mil Budas |
| Paso del Zorro | 0,5 km | Cresta | Por el aire, de isla en isla | Santuario del Zorro Blanco, Islas del Aire |
| Camino de las Espadas | 1,4 km | Bosque de los Kami | Camino de los torii | Campo de las Mil Espadas, Torre de las Estrellas |

En ellos mandan la luz y el paisaje de su propio trazado (`c`, en `mundo.json`), y no se anuncian capítulos. Llegar a un lugar llena el aguante y queda en el viaje guardado.

| Combate | Gana esquivando casi todo | Gana parando casi todo |
|---|---|---|
| Patio de la Grulla Negra | 6 de 12 | 6 de 12 |
| Campo de las Mil Espadas | 11 de 12 | 5 de 12 |
| Campana del Monasterio | 12 de 12 | 7 de 12 |
| Los otros seis | 11 o 12 de 12 | 11 o 12 de 12 |

Se miden con `node herramientas/explanadas.mjs 12 apartados`.

## Al cambiar algo

- `node --test pruebas/dragon.test.ts` recorre a pie la senda y los ramales, vuela con cada corriente, conquista las ocho explanadas y comprueba que sin los sellos no se llega a la cumbre.
- Los puentes rojos se colocan con `cruce`, que endereza el camino bajo el tablero. Junto a sus bocas no crece nada.
- El relieve va cada 2 m. Bajo un puente (`VANOS`) nada puede asomar por encima del tablero.
- Nada de bucles sobre las luces en los sombreadores del suelo y de las piezas: con uno, Metal tardaba unos 10 ms más por fotograma. Se escriben desenrollados con `por`. El de las piezas va justo: al añadirle cálculos puede pasar de golpe a costar 6 u 8 ms más, así que hay que medirlo.
- `dragon_texturas.SENDA` separa las texturas de esta senda (tierra, piedra tallada, hierro y hojas) de las que comparte con la capital.
- Los sombreadores no admiten tildes ni eñes en los nombres.
- La luz pintada, el fuego, el agua, las nubes, la nieve, los emblemas y el vuelo del dragón son del navegador. En Unreal habrá que rehacerlos.
