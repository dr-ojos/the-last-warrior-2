# Kitsune, el jefe del coliseo

Hecho en Blender a partir de la lámina del usuario (samurái con máscara de zorro blanco), con la misma técnica que la [armadura de ronin](armadura-ronin.md) y el [traje de shinobi](traje-shinobi.md): los patrones salen del cuerpo aprobado del guerrero, que no cambia. No usa recursos de terceros.

## Archivos

| Archivo | Para qué |
| --- | --- |
| `salida/armaduras/kitsune.blend` | **La plantilla**, con las piezas sueltas y el esqueleto |
| `salida/armaduras/kitsune.glb` y `.fbx` | Traje con esqueleto y sin animaciones |
| `salida/personajes/kitsune.glb` y `.fbx` | Personaje vestido con sus 33 animaciones |
| `salida/web/kitsune.glb` | Copia ligera para el combate: `cd three && npm run armadura -- kitsune` |

Se rehace con `sh taller.sh armadura kitsune --diseno kitsune`. En GitHub solo van los `.glb`. El diseño está en `blender/scripts/armadura_kitsune.py`.

## Piezas

| Objeto | Qué es |
| --- | --- |
| `mascara` | Zorro de porcelana: orejas de hueco rojo, espiral en la frente, ojos rasgados, pinceladas y sonrisa. El cordón rojo se ata con una flor en la sien |
| `pelo`, `melena` | Moño alto vendado de blanco y melena lisa por la espalda y sobre los hombros |
| `kimono`, `manga_*`, `hombros`, `cordones` | Kimono carbón con cuello alto y solapa blanca, hombros angulosos, blasones rojos y cordón anudado en el pecho |
| `faja`, `faldon` | Faja azul noche con nudo y cordón. Hakama plisada y cola del sobretodo, que en el combate son tela viva |
| `brazal_*`, `bota_*` | Brazal de laca negra con remaches rojos y guante; polaina, tabi y sandalia |
| `katanas_cinto` | Las dos katanas de la lámina, envainadas, con sus vueltas de cordón y borlas |
| `traje` | Malla con la forma exacta del cuerpo y la piel que se ve |

## En el combate

Entra solo, en la sexta y última oleada, después del Campeón. Es un 14 % más grande que el jugador. Antes de él se recupera toda la vida.

| Golpe | Cómo es | Cómo se responde |
| --- | --- | --- |
| Danza | Dos tajos seguidos y un tercero que se hace esperar | Se para o se esquiva |
| Iai | Se queda quieto con la hoja recogida y cruza cinco metros | Se para o se esquiva |
| Coletazo | Patada giratoria | Se para o se esquiva |
| Acecho | Salta desde casi siete metros y cae con la espada en alto | Se para o se esquiva. Si acierta o se lo paran, rebota hacia atrás |
| Rojo | La estocada imparable de Veterano y Campeón | Solo se esquiva |
| Media luna | Tajo rojo bajo y muy ancho. Solo a partir de media vida | Solo se esquiva |

A media vida **la máscara despierta**: se le encienden en rojo los trazos y los blasones, descansa menos y salta más a menudo. Se rinde a las cinco paradas y, como el Campeón, aguanta un remate si le quedan más de 170 de vida.

Sus números están en `FICHAS` y `ATAQUES` (`three/src/combate/reglas.ts`) y sus colores en `KITSUNE` (`figura.ts`).

## Límites

- La lámina lo enseña de tres cuartos y hasta los muslos. La espalda, el brazo izquierdo, los pies, el nombre y los golpes son propuesta de Claude.
- Pelea con una tercera katana, como el ronin: las dos del cinto siguen envainadas.
- El pelo va unido a la cabeza y al pecho. No es tela viva.
- En Unreal no se ha probado. Allí la hakama va atada a los muslos y necesita su propia simulación, y los golpes hay que rehacerlos a partir de `reglas.ts`.
