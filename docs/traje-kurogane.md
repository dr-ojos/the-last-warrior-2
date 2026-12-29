# Kurogane, el jefe de la ciudad

Hecho en Blender a partir de la lámina del usuario (samurái de acero con circuitos de luz roja), con la misma técnica que [Kitsune](traje-kitsune.md) y la [armadura de ronin](armadura-ronin.md): los patrones salen del cuerpo aprobado del guerrero, que no cambia. No usa recursos de terceros.

## Archivos

| Archivo | Para qué |
| --- | --- |
| `salida/armaduras/kurogane.blend` | **La plantilla**, con las piezas sueltas y el esqueleto |
| `salida/armaduras/kurogane.glb` y `.fbx` | Armadura con esqueleto y sin animaciones |
| `salida/personajes/kurogane.glb` y `.fbx` | Personaje vestido con sus 33 animaciones |
| `salida/web/kurogane.glb` | Copia ligera para el combate: `cd three && npm run armadura -- kurogane` |

Se rehace con `sh taller.sh armadura kurogane --diseno kurogane`. En GitHub solo van los `.glb`. El diseño está en `blender/scripts/armadura_kurogane.py`. El frente del casco, la máscara y el peto se calcan de la lámina: la función `calco` lleva cada punto del dibujo a su sitio en el cuerpo.

## Piezas

| Objeto | Qué es |
| --- | --- |
| `kabuto` | Bóveda de dieciocho láminas montadas con filo de acero, cerco de remaches y roseta en la cima. Visera con cenefa, dos cuernos planos con su muesca y nervio, frontal labrado en volutas con un crisantemo. Alas curvas con el blasón de tres aspas de la explanada. Cubrenucas de cuatro filas de láminas cosidas con cordón rojo, luz entre ellas y cantos de acero en escalera |
| `mascara` | Plancha facetada del pómulo a la quijada, puente bajo, respiradero en Y con lamas, chapas y conductos a los lados y ojos de luz en ángulo. Sin colmillos |
| `cuello`, `peto`, `tirantes` | Cuello de tela ceñido, gola, pectorales, costillas y abdomen con sus circuitos; cajas de luz en los hombros |
| `hombrera_*`, `sode_*`, `manga_*`, `guantelete_*` | Escamas de acero con púa, láminas atadas con cordón rojo, manga negra, guantelete en filo y mano articulada |
| `cinto`, `bolsas` | Cinto a rayas con su nudo, cuatro bolsas y dos empuñaduras cortas |
| `kusazuri` | Faldones de cinco láminas y escudos negros con luz en el canto. En el combate son tela viva |
| `muslera_*`, `greba_*`, `bota_*`, `pantalon` | Muslera, rodillera facetada, greba y bota de suela gruesa |
| `traje` | Malla negra con la forma exacta del cuerpo. No lleva la cabeza, que queda entera bajo el casco y la máscara |

## Materiales

| Material | Cómo es |
| --- | --- |
| Acero claro y acero oscuro | Cepillado fino, canto vivo gastado, mellas oscuras en el filo y algún rasguño |
| Laca y piezas mecánicas | El mismo cepillado, casi negro, con el canto claro |
| Tela | Tejido técnico con un acolchado tenue en rombos |
| Cordón y cinto | Trenzados |

El casco y la máscara ocupan más sitio en la textura (`REALCE`, en `armadura_salida.py`) y se simplifican aparte para el combate (`FINO`, en `three/herramientas/armadura.mjs`), así no pierden remaches ni volutas. En el juego, el acero refleja cielo, horizonte y suelo en bandas de corte limpio que resbalan al moverse la cámara (`REFLEJO`, en `figura.ts`). Es solo de Kurogane.

Para probar formas y materiales sin hornear: `sh taller.sh armadura kurogane --diseno kurogane --sin-hornear --rico`. El resultado se mira en Blender con Cycles.

## En el combate

Cierra la explanada del Distrito de la Luna Roja, en la sexta oleada, después del Campeón. Kitsune sigue siendo el último de la Plaza del Ocaso. Es un 20 % más grande que el jugador. Antes de él se recupera toda la vida.

Kitsune engaña con el compás. Kurogane pesa: avisa claro, aguanta los golpes sueltos sin perder el suyo y empuja lejos.

| Golpe | Cómo es | Cómo se responde |
| --- | --- | --- |
| Tenaza | Dos tajos anchos, uno por cada lado | Se para o se esquiva |
| Martillo | Un tajo y un mandoble que rompe el suelo | Se para o se esquiva |
| Ariete | Se agacha y carga con el hombro | Se para o se esquiva |
| Coz | Patada frontal que aparta | Se para o se esquiva |
| Rojo | La estocada imparable de Veterano y Campeón | Solo se esquiva |
| Yunque | Mandoble rojo que abre el suelo. Solo a partir de media vida | Solo se esquiva |

A media vida **el acero arde**: los circuitos pasan del rojo al naranja vivo, descansa menos y suma el yunque. Se rinde a las seis paradas y aguanta un remate si le quedan más de 170 de vida.

Sus números están en `FICHAS` y `ATAQUES` (`three/src/combate/reglas.ts`), la última oleada en `OLEADAS_CIUDAD` y sus colores en `KUROGANE` (`figura.ts`). Solo se descarga el jefe del escenario en que se juega.

## Límites

- La lámina lo enseña solo de frente. La espalda, los costados, la nuca, el nombre y los golpes son propuesta de Claude.
- La lámina no enseña su arma. Empuña la katana de acero de los rivales, con el puño negro y rojo: con una hoja de luz roja se confundiría el aviso del golpe imparable.
- En Unreal no se ha probado. Allí los faldones van atados a los muslos y necesitan su propia simulación, y los golpes hay que rehacerlos a partir de `reglas.ts`.
