# Armadura de ronin

Hecha en Blender a partir de la lámina del usuario y ajustada al cuerpo aprobado del guerrero, que no cambia. No usa recursos de terceros.

## Archivos

| Archivo | Para qué |
| --- | --- |
| `salida/armaduras/ronin.blend` | **La plantilla.** Piezas sueltas, esqueleto, animaciones y el cuerpo base oculto |
| `salida/armaduras/ronin.glb` y `.fbx` | Armadura con esqueleto y sin animaciones |
| `salida/personajes/ronin.glb` y `.fbx` | Personaje vestido con sus 33 animaciones |
| `salida/web/ronin.glb` | Copia ligera para el combate: `cd three && npm run armadura -- ronin` |
| `salida/armas/katana_neon.glb` y `.fbx` | Katana de luz, con el mismo origen que `katana.glb` |
| `salida/armaduras/ronin_texturas` | Color, relieve y ORM (oclusión, aspereza, metal) en 4096 px |

En GitHub solo van los `.glb`. Lo demás se rehace con `sh taller.sh armadura ronin`.

## Piezas

| Objeto | Qué es |
| --- | --- |
| `kasa` | Sombrero de mimbre con dos cuernos, sobre un rodete que apoya en el cráneo |
| `mascara`, `gorguera` | Máscara fiera con ceño, ojos de luz y circuitos, sin colmillos. Protección del cuello |
| `peto`, `banda` | Pecho, costillas, abdomen y espalda. Láminas atadas que bajan por el pecho izquierdo |
| `hombrera_r`, `hombrera_l`, `sode_r`, `sode_l` | Hombreras y, saliendo de debajo, láminas ceñidas a los dos brazos |
| `manto` | Láminas rotas de la espalda. No se generan salvo con `--manto`: el usuario pidió la espalda despejada |
| `brazo_r`, `brazo_l` | Brazo, codo, guantelete y dedos |
| `faja`, `faldon`, `kusazuri` | Faja con cordón, telas y láminas de la cadera |
| `pantalon`, `espinillera_r`, `espinillera_l`, `bota_r`, `bota_l` | Piernas |
| `katanas_cinto`, `katana_mano` | Dos katanas envainadas y la de luz |
| `traje` | Malla negra con la forma exacta del cuerpo |

## Usarla de plantilla

- **Otra luz:** `sh taller.sh armadura ronin_rojo --color ff2a3c`. En Blender, cambia el color de emisión de `neon` y `neon_hoja`.
- **Otro cuerpo:** crea antes el cuerpo, `sh taller.sh personaje jugadora --sexo mujer --musculo .7`, y vístelo con `sh taller.sh armadura capitana --cuerpo jugadora`. La `guerrera` guardada no sirve: es de una versión anterior, sin huesos de torsión ni animaciones, y el programa la rechaza.
- **Otro personaje:** abre el `.blend`, guárdalo con otro nombre y borra, oculta o cambia piezas. También están marcadas para el navegador de recursos de Blender.
- **Otra forma:** cada placa es un contorno en `blender/scripts/armadura_ronin.py`, dibujado sobre la piel extendida. En brazos, piernas y tronco son grados alrededor y altura; en los hombros, metros. El derecho se refleja solo.

Repetir un nombre sobrescribe sus archivos. Si retocas uno a mano, guárdalo con otro nombre.

## Límites

- En Blender, el visor y Unreal, telas y láminas de la cadera siguen a los muslos, sin física: en posturas extremas pueden cruzarse con las piernas o con las vainas.
- En el combate de Three.js el faldón es tela simulada (`three/src/combate/falda.ts`): cuelga de la cintura, coge aire y se aparta de las piernas. Puede cruzarse con las vainas.
- El combate la dibuja con tinta y tonos planos, no con el metal del `.blend`. Los colores están en `ARMADURA`, en `three/src/combate/figura.ts`. Si rehaces la armadura, rehaz también la copia web.
- El metal necesita algo que reflejar. En Three.js, pon un `scene.environment`; sin él, como en el visor actual, las placas salen casi negras.
- Los `.glb` y `.fbx` llevan las luces más puras y más bajas que el `.blend`, para que el motor no las lave a blanco.
- El FBX se ha vuelto a abrir en Blender (69 huesos y 33 animaciones), pero no se ha probado en Unreal.

El traje de los rivales usa la misma técnica: [traje de shinobi](traje-shinobi.md).
