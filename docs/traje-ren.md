# Ren, el cazador de sombras

Versión nueva hecha en Blender con la técnica de la [armadura de ronin](armadura-ronin.md). SoloWarriors solo se ha leído: allí sigue como estaba.

Pelo revuelto con mechón blanco, abrigo largo azul noche de vivo claro y forro azul, arco blanco roto en el faldón, mangas remangadas y botas. La cara es la que ya tenía ([origen](HERRAMIENTAS.md#caras-de-xiake-ronin-ren-y-kira)).

![Ren, el cazador de sombras](../salida/vistas/errantes/ren.jpg)

![Mutilación](../salida/vistas/errantes/ren-mutilacion.jpg)

## Archivos

| Archivo | Para qué |
| --- | --- |
| `salida/armaduras/ren.blend` | **La plantilla**, con las piezas sueltas y el esqueleto |
| `salida/armaduras/ren.glb` y `.fbx` | Traje con esqueleto y sin animaciones |
| `salida/personajes/ren.glb` y `.fbx` | Personaje vestido con sus 33 animaciones |
| `salida/armas/ren_katana.glb` y `.fbx` | Su arma |
| `salida/web/ren.glb` | Copia ligera, 89.626 triángulos y 2,2 MB: `cd three && npm run armadura -- ren` |

Se rehace con `sh taller.sh armadura ren --diseno ren`. El diseño está en `blender/scripts/armadura_ren.py` y lo común a los tres, en `armadura_heroes.py`.

## En el combate

Se elige en la portada o con `combate.html?heroe=ren`. Vale en todos los modos. Tiene 116 de vida.

| Tecla | Golpes |
| --- | --- |
| Clic o K | Colmillo, garra y tijera, con una hoja y con la otra. Corriendo, sombra |
| Clic derecho o L | Doble, peonza y guillotina |
| J | Siega con las dos hojas, que entra bajo la guardia. Otra vez, sombra: cruza al rival |
| M | Pomo, codo y quiebro, muy seguidos |
| , (coma) | Patada de frente y de talón. Corriendo, patada voladora |
| . (punto) | Tornado, una patada en el aire |
| F | Salta y cae con las dos hojas |
| E | Guardia |
| O o P | Mutilación: cruza a los rivales entre sus sombras, sube con las dos hojas ardiendo y cae sobre ellos |

- **Movimiento.** Es el más rápido. Lleva una hoja corta en cada mano y pelea agachado y cerca.
- **Efectos.** Violeta y cian.
- **Dónde está cada cosa.** en `three/src/combate`: posturas en `ren-golpes.ts`, tiempos y cámara del especial en `especial.ts`, números en las entradas `ren_*` de `reglas.ts`, ondas en `impetu.ts`, coleta y bufanda en `colas.ts`.
- **Abrigo.** `porCapas`, en `figura.ts`, dibuja la tela de fuera un poco más cerca de la cámara, para que el forro no asome a través.
- **Equilibrio.** De 40 partidas simuladas gana 25 quien esquiva casi todo y 9 quien para casi todo. Con el especial, 24 y 11. Machacar botones no gana ninguna. A Ren le conviene esquivar.
- **Pruebas.** `three/pruebas/errantes.test.ts`.

## Límites

- Quien solo pare golpes con Ren lo tiene más difícil que con los demás: sus hojas son cortas.
- En Unreal no se ha probado. Los golpes y los efectos se calculan en el navegador: habrá que exportarlos o rehacerlos, y la tela necesita allí su propia simulación.
