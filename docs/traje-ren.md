# Ren, el cazador de sombras

Versión nueva hecha en Blender con la técnica de la [armadura de ronin](armadura-ronin.md). Desde el 30-12-2026 SoloWarriors lleva el rediseño hecho con la lámina del usuario.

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
| Clic o K | Colmillo, garra, rueca (tres cortes seguidos) y tijera. Corriendo, sombra |
| Clic derecho o L | Doble, peonza y guillotina |
| J | Siega con las dos hojas, que entra bajo la guardia. Otra vez, sombra: cruza al rival |
| M | Pomo, codo y quiebro, muy seguidos |
| , (coma) | Patada de frente y de talón. Corriendo, patada voladora |
| . (punto) | Tornado, una patada en el aire |
| F | Salta y cae con las dos hojas |
| E | Guardia. Tras parar justo a tiempo, o esquivar por los pelos, sale «¡Contraataca!»: con J, K o L suelta Contraluz |
| O o P | Mutilación: cruza a los rivales entre sus sombras, sube con las dos hojas ardiendo y cae sobre ellos |

- **Movimiento.** Rehecho el 30-12-2026. Es el más rápido. Espera suelto, con las dos hojas bajas y abiertas. Al pelear alterna mano y pie en cada corte y abre los brazos del todo en los remates. Esquiva resbalando por el suelo y corre con las hojas tendidas hacia atrás. [Vídeo](../salida/vistas/ren/combate.mp4), con el modelo nuevo que falta por aprobar.
- **Efectos.** Violeta y cian.
- **Dónde está cada cosa.** en `three/src/combate`: posturas en `ren-golpes.ts`, tiempos y cámara del especial en `especial.ts`, números en las entradas `ren_*` de `reglas.ts`, ondas en `impetu.ts`, coleta y bufanda en `colas.ts`.
- **Abrigo.** `porCapas`, en `figura.ts`, dibuja la tela de fuera un poco más cerca de la cámara, para que el forro no asome a través.
- **Equilibrio.** De 40 partidas simuladas gana 22 quien esquiva casi todo y 26 quien para casi todo. Con el especial, 29 y 20. Machacar botones no gana ninguna.
- **Pruebas.** `three/pruebas/errantes.test.ts`.

## Ren con la espada Derkinig, aprobado el 30-12-2026

Otra figura, con una lámina nueva del usuario. Aprobada tal como está: no se cambia sin que lo pida. Desde el 30-12-2026 es el Ren de SoloWarriors, a petición suya; el juego de este proyecto sigue con el anterior. La copia ligera se saca con `cd three && npm run armadura -- ren_derkinig`.

- **Se rehace con** `sh taller.sh armadura ren_derkinig --diseno derkinig --cuerpo mercenario --textura 4096`. Antes, si cambian las medidas, `sh taller.sh personaje mercenario --sexo hombre --musculo .74 --peso .40 --medidas recursos/laminas/ren_derkinig.json`.
- **Postura.** `ren_derkinig.json` es la del dibujo grande. `ren_derkinig_pie.json` es la buena para estar de pie: el ancho sale de la vista de espaldas y la profundidad, de la de perfil.
- **Color.** `recursos/caras/ren_derkinig_pintura.mjs` amplía la lámina y separa azules, negros, pelo y piel. `pinta_vistas`, en `armadura_salida.py`, lleva al modelo los pliegues y sombras de los tres dibujos. La espada se calca del dibujo grande, enderezado: `derkinig_espada.mjs` y después `derkinig_grietas.mjs` dejan su color y sus medidas (`derkinig_hoja.png` y `.json`).
- **Comparar.** `calco_vista.py` con las vistas `perfil_plano` y `espalda_plano`, y `three/herramientas/lado.mjs` para ponerlas junto a la lámina.

## Límites

- Peleando solo con puños y patadas gana 5 de 40: sus golpes de cuerpo son para enlazar con las hojas.
- En Unreal no se ha probado. Los golpes y los efectos se calculan en el navegador: habrá que exportarlos o rehacerlos, y la tela necesita allí su propia simulación.
