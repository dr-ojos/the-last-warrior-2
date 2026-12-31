# Kira, la duelista del ocaso

Versión nueva hecha en Blender con la técnica de la [armadura de ronin](armadura-ronin.md). Desde el 30-12-2026 SoloWarriors lleva el rediseño hecho con la lámina del usuario.

Pelo blanco con coleta alta violeta, embozo oscuro, bufanda roja de dos colas, chaqueta carmesí de vivos dorados con la luna rota en la espalda, pantalón azul noche y botas. La cara es la que ya tenía ([origen](HERRAMIENTAS.md#caras-de-xiake-ronin-ren-y-kira)).

Tiene cuerpo propio de mujer, `salida/personajes/duelista`, hecho con `sh taller.sh personaje duelista --sexo mujer --musculo .5 --peso .34`. La guerrera guardada no se ha tocado.

![Kira, la duelista del ocaso](../salida/vistas/errantes/kira.jpg)

![Luna Rota](../salida/vistas/errantes/kira-luna-rota.jpg)

## Archivos

| Archivo | Para qué |
| --- | --- |
| `salida/armaduras/kira.blend` | **La plantilla**, con las piezas sueltas y el esqueleto |
| `salida/armaduras/kira.glb` y `.fbx` | Traje con esqueleto y sin animaciones |
| `salida/personajes/kira.glb` y `.fbx` | Personaje vestido con sus 33 animaciones |
| `salida/armas/kira_katana.glb` y `.fbx` | Su arma |
| `salida/web/kira.glb` | Copia ligera, 105.119 triángulos y 2,8 MB: `cd three && npm run armadura -- kira` |

Se rehace con `sh taller.sh armadura kira --diseno kira --cuerpo duelista`. El diseño está en `blender/scripts/armadura_kira.py` y lo común a los tres, en `armadura_heroes.py`.

## En el combate

Se elige en la portada o con `combate.html?heroe=kira`. Vale en todos los modos. Tiene 113 de vida.

| Tecla | Golpes |
| --- | --- |
| Clic o K | Pétalo, brisa, rosa (dos cortes con una vuelta entera) y aguijón. Corriendo, estela |
| Clic derecho o L | Vals, torbellino y eclipse |
| J | Cola, un corte bajo que entra bajo la guardia. Otra vez, estela: cruza al rival |
| M | Palma, codo y revés con giro |
| , (coma) | Patada de frente y con giro. Corriendo, patada voladora |
| . (punto) | Patada de luna, hacia atrás en el aire |
| F | Salta y cae con el sable |
| E | Guardia. Tras parar justo a tiempo, o esquivar por los pelos, sale «¡Contraataca!»: con J, K o L suelta Media Luna |
| O o P | Luna Rota: baila alrededor de los rivales, lanza una luna de fuego y la parte en dos |

- **Movimiento.** Rehecho el 30-12-2026. Es la que más gira. Espera erguida y de perfil, con el sable bajo. Cada corte da el paso que le falta al anterior y empieza donde aquel acabó, sin volver a la guardia. Esquiva con una pirueta baja y corre con el sable arrastrado detrás. [Vídeo](../salida/vistas/kira/combate.mp4), con el modelo nuevo que falta por aprobar.
- **Efectos.** Rojo y naranja de ocaso. La luna es fuego con volumen (`Forma.Luna`, en `cataclismo.ts`), de cara a la cámara.
- **Dónde está cada cosa.** en `three/src/combate`: posturas en `kira-golpes.ts`, tiempos y cámara del especial en `especial.ts`, números en las entradas `kir_*` de `reglas.ts`, ondas en `impetu.ts`, coleta y bufanda en `colas.ts`.
- **Equilibrio.** De 40 partidas simuladas gana 22 quien esquiva casi todo y 21 quien para casi todo. Con el especial, 23 y 23. Machacar botones no gana ninguna.
- **Pruebas.** `three/pruebas/errantes.test.ts`.

## Límites

- En Unreal no se ha probado. Los golpes y los efectos se calculan en el navegador: habrá que exportarlos o rehacerlos, y la tela necesita allí su propia simulación.
