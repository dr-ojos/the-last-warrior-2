# Ronin, el espadachín errante

Versión nueva hecha en Blender con la técnica de la [armadura de ronin](armadura-ronin.md). SoloWarriors solo se ha leído: allí sigue como estaba.

Peto negro de cantos dorados con cordón rojo, kimono y hakama azul noche, bufanda carmesí de dos colas, brazales largos, coleta con un mechón gris, barba y cicatriz. La cara es la que ya tenía ([origen](HERRAMIENTAS.md#caras-de-xiake-ronin-ren-y-kira)).

Por dentro se llama `errante`, porque aquí «ronin» ya era la armadura del Último Guerrero.

![Ronin, el espadachín errante](../salida/vistas/errantes/ronin.jpg)

![Lluvia de Meteoros](../salida/vistas/errantes/ronin-meteoros.jpg)

## Archivos

| Archivo | Para qué |
| --- | --- |
| `salida/armaduras/errante.blend` | **La plantilla**, con las piezas sueltas y el esqueleto |
| `salida/armaduras/errante.glb` y `.fbx` | Traje con esqueleto y sin animaciones |
| `salida/personajes/errante.glb` y `.fbx` | Personaje vestido con sus 33 animaciones |
| `salida/armas/errante_katana.glb` y `.fbx` | Su arma |
| `salida/web/errante.glb` | Copia ligera, 136.346 triángulos y 3,6 MB: `cd three && npm run armadura -- errante` |

Se rehace con `sh taller.sh armadura errante --diseno errante`. El diseño está en `blender/scripts/armadura_errante.py` y lo común a los tres, en `armadura_heroes.py`.

## En el combate

Se elige en la portada o con `combate.html?heroe=ronin`. Vale en todos los modos. Tiene 126 de vida.

| Tecla | Golpes |
| --- | --- |
| Clic o K | Tajo cruzado, corte que sube y horizonte. Corriendo, desenvaine |
| Clic derecho o L | Monte, molino y derrumbe, que rompe el suelo |
| J | Raíz, un corte a los tobillos que entra bajo la guardia. Otra vez, desenvaine |
| M | Pomo, hombro y rechazo, que aparta al rival de un empujón |
| , (coma) | Empellón de frente y patada de hacha |
| . (punto) | Barrido, que entra bajo la guardia |
| M, coma o punto corriendo | Embate con el hombro |
| F | Salta y cae con la katana a dos manos |
| E | Guardia |
| O o P | Lluvia de Meteoros: seis rocas ardiendo caen junto a los rivales y una enorme los aplasta |

- **Movimiento.** Es el más pesado y sereno. Espera con la punta baja y la mano al pecho, y pega con la katana a dos manos: `dosManos`, en `cuerpo.ts`, lleva la izquierda a la empuñadura.
- **Efectos.** Naranja de brasa, piedra y polvo. Cada roca agrieta el suelo donde cae.
- **Dónde está cada cosa.** en `three/src/combate`: posturas en `errante-golpes.ts`, rocas en `estrellas.ts`, tiempos y cámara del especial en `especial.ts`, números en las entradas `err_*` de `reglas.ts`, ondas en `impetu.ts`, coleta y bufanda en `colas.ts`.
- **Equilibrio.** De 40 partidas simuladas gana 21 quien esquiva casi todo y 12 quien para casi todo. Con el especial, 29 y 18. Machacar botones no gana ninguna.
- **Pruebas.** `three/pruebas/errantes.test.ts`.

## Límites

- En Unreal no se ha probado. Los golpes y los efectos se calculan en el navegador: habrá que exportarlos o rehacerlos, y la tela necesita allí su propia simulación.
