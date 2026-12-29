# Xiake, el samurái

Versión nueva del Xiake de SoloWarriors, hecha en Blender con la técnica de la [armadura de ronin](armadura-ronin.md). Los patrones salen del cuerpo aprobado del guerrero, que no cambia, así que los brazos tienen su largo humano. SoloWarriors solo se ha leído: allí Xiake sigue como estaba.

Se conserva su diseño: haori blanco de forro negro con ribetes y ramas de oro, kimono negro abierto, hakama oscura, melena azabache con moño, brazales negros labrados, blasón de bambú en la espalda, katana carmesí en la mano y otra al cinto. La cara es la que ya tenía ([origen](HERRAMIENTAS.md#caras-de-xiake-ronin-ren-y-kira)).

![Mil Espadas](../salida/vistas/xiake/mil-espadas.jpg)

## Archivos

| Archivo | Para qué |
| --- | --- |
| `salida/armaduras/xiake.blend` | **La plantilla**, con las piezas sueltas y el esqueleto |
| `salida/armaduras/xiake.glb` y `.fbx` | Traje con esqueleto y sin animaciones |
| `salida/personajes/xiake.glb` y `.fbx` | Personaje vestido con sus 33 animaciones |
| `salida/armas/xiake_katana.glb` y `.fbx` | La katana carmesí |
| `salida/web/xiake.glb` | Copia ligera, 115.911 triángulos y 3,2 MB: `cd three && npm run armadura -- xiake` |

Se rehace con `sh taller.sh armadura xiake --diseno xiake`. El diseño está en `blender/scripts/armadura_xiake.py`.

## En el combate

Se elige en la portada o con `combate.html?heroe=xiake`. Vale en todos los modos. Tiene 118 de vida, dos menos que el Último Guerrero.

| Tecla | Golpes de Xiake |
| --- | --- |
| Clic o K | Nube, río y garza: corte que sube, corte que vuelve y estocada. Corriendo, ráfaga |
| Clic derecho o L | Luna, remolino y cascada |
| J | Junco, un corte a los tobillos que entra bajo la guardia. Otra vez, ráfaga |
| M | Palmas: palma, manga y marea, a dos manos |
| , (coma) | Patada de la grulla y abanico. Corriendo, patada voladora |
| . (punto) | Escalera de nubes: dos patadas en el aire |
| F | Meteoro: salta y cae con la katana de punta |
| E | Guardia |
| O o P | Mil Espadas: ocho espadas de luz se abren a su espalda, se clavan una a una junto a los rivales y una enorme cae sobre todos |

- **Efectos.** Blanco de luna, negro de tinta y algo de carmesí. Las palmas y las patadas no pintan estela: empujan el aire hacia delante y sueltan gotas de tinta. La katana suelta chispas de plata.
- **Dónde está cada cosa**, en `three/src/combate`: posturas en `xiake-golpes.ts`, espadas del especial en `espadas.ts`, tiempos y cámara en `especial.ts`, números en las entradas `xia_*` de `reglas.ts`, ondas en `impetu.ts`.
- **Tela.** El faldón y el lazo son tela viva. `falda.ts` cuenta con unas piernas más anchas, por la hakama. `porCapas`, en `figura.ts`, dibuja la tela blanca un poco más cerca de la cámara, porque el forro y la hakama asomaban a través al doblarse.
- **Equilibrio.** De 40 partidas simuladas gana 17 quien esquiva casi todo y 13 quien para casi todo. Con el especial, 25 y 17. Machacar botones no gana ninguna.
- **Pruebas.** `three/pruebas/xiake.test.ts`.

## Límites

- En posturas muy bajas, algún pliegue del faldón todavía deja ver un poco de tela oscura cerca del bajo.
- En Unreal no se ha probado. Los golpes, las espadas y los efectos se calculan en el navegador: habrá que exportarlos o rehacerlos, y la tela necesita allí su propia simulación.
