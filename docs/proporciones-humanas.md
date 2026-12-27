# Proporciones humanas para los personajes

Medidas que **debe cumplir siempre** un personaje humanoide, por decisión del usuario. Salen de cuatro láminas de anatomía suyas, dos masculinas y dos femeninas. Las rechazadas tenían casi siempre el mismo defecto: **brazos cortos**, y después falta de cuello. **Hay que ser riguroso con las láminas del usuario: se miden, no se copian a ojo.**

La unidad es la cabeza: **A** es su alto, de la barbilla a la coronilla sin pelo, y **B** su ancho.



## Largos

Valen para hombre y mujer. La lámina masculina mide 8,95 cabezas. En el juego la cabeza es algo mayor, 8,3 por cuerpo, así que se usa la última columna, contada desde la coronilla.

| Parte | En cabezas | Dónde acaba | % de la estatura |
| --- | --- | --- | --- |
| Cuello | ver abajo | clavículas | |
| Hombro, alto del deltoides | | a la altura de las clavículas o algo por debajo | 15,5 %, 17 % en la mujer |
| Brazo | 1,5 A | **codo en la cintura**, junto al ombligo | 31,2 % |
| Antebrazo | 1,5 A | **muñeca en la entrepierna** | 46,8 % |
| Mano | casi 1 A, como la cara | **yemas a medio muslo** | 56,6 % |
| Tórax | 1,5 A | | |
| Pelvis | 1 A | entrepierna, cerca de la mitad del cuerpo | 47 a 50 % |
| Muslo | 2 A | rodilla | 69,5 % |
| Pierna | 2 A | tobillo | 93 % |
| Pie, de alto | 0,5 A | suelo | 100 % |

Las medidas del brazo incluyen el hombro, y están tomadas sobre la lámina con el brazo recto. La pierna puede crecer 0,2 A para estilizar. **Si alargas las piernas, no acortes los brazos.**

## Cuello

**Tiene que verse siempre y parecer humano, por decisión del usuario.** Rechazó primero unas cabezas hundidas entre los hombros y después un cuello estirado, recto como un tubo. No basta con darle largo: es un volumen con músculos.

**Forma, sacada del contorno de sus láminas:**

- **De perfil se inclina hacia delante.** La nuca baja desde el cráneo y se va hacia atrás unos 0,15 A hasta la base, donde sigue la espalda redondeada. La garganta baja casi recta y el pecho nace detrás de la barbilla, en el hueco entre las clavículas, y avanza hacia abajo.
- **De frente se abre abajo.** Es más estrecho bajo la mandíbula y se ensancha en la base con el trapecio, que cae en curva hasta el hombro. Nunca hace un ángulo recto.
- **Músculos.** Dos mastoideos bajan en V desde detrás de las orejas hasta el hueco de las clavículas. El trapecio se ve por detrás, y las clavículas suben un poco hacia los hombros. El hombre marca la nuez.
- **Es una pieza con el tronco.** No pongas un tubo aparte entre la cabeza y los hombros.

| | Hombre | Mujer |
| --- | --- | --- |
| De la barbilla al hueco de las clavículas | 0,40 A | 0,42 A |
| Ancho bajo la mandíbula | 0,75 B (hasta 0,98 con el trapecio a la vista) | 0,5 a 0,7 B |
| Altura en la que el trapecio alcanza 0,6 B a cada lado | 0,12 A o más bajo la barbilla | 0,22 A o más |
| Cuánto se va atrás la nuca, de la barbilla a la base | 0,10 A o más | 0,10 A o más |

El cuello de un kimono, un abrigo o una piel se apoya en la base y **nunca sube hasta la mandíbula**. Una bufanda puede taparlo en parte, pero deja aire bajo la barbilla. El pelo de la nuca cae sobre el cuello, sin escalón.

**Parte de un cuerpo real.** El cuello, los hombros y la espalda salen de MPFB, con licencia CC0. En Blender, `real` de [gente_kit.py](../blender/taller/gente_kit.py) lo lleva a estas medidas y `trunk` le añade mastoideos, clavículas y nuez (`NECKS`). `POSE_FRONT` y `POSE_BACK` dan la misma inclinación al tronco y a la ropa.

## Anchos

| | Hombre | Mujer |
| --- | --- | --- |
| Hombros, de deltoides a deltoides | **3 B** | 2,1 a 2,5 B |
| Cintura | 1,6 a 2 B | 1,1 a 1,6 B |
| Cadera | 1,8 a 2,3 B | 1,8 a 2,2 B, **tan ancha como los hombros o casi** |
| Silueta | triángulo hacia abajo | reloj de arena |

Un cuerpo corpulento ensancha hombros y tronco. Necesita brazos **más gruesos, no más cortos**, y el mismo cuello.

## Anatomía que se tiene que ver

- **Cuello y trapecio.** El trapecio baja en pendiente del cuello al deltoides. Nunca es una barra encima del hombro.
- **Hombro.** El deltoides envuelve el principio del brazo, queda algo más bajo que el trapecio y sobresale del tórax.
- **Tronco.** Pectorales sobre las costillas, dorsales que bajan hacia la cintura, abdomen y oblicuos. En la mujer, pecho sobre el pectoral, costillas estrechas, cintura alta y marcada.
- **Brazo.** Bíceps delante y tríceps detrás. El antebrazo es más ancho junto al codo y se afina en la muñeca.
- **Pierna.** Muslo ancho arriba, rodilla fina, gemelo con volumen detrás y algo hacia fuera, tobillo fino. De perfil hace una S suave. **Nunca es un tubo.** En la mujer el muslo y la cadera llevan más volumen, y el tobillo menos.
- **Mano.** De la muñeca a la yema mide como de la barbilla al nacimiento del pelo.

## Cómo comprobarlo

[anatomy.py](../blender/taller/anatomy.py) guarda la tabla en `CANON`, `NECK` y `WIDTHS`. `measure` compara un cuerpo terminado e imprime lo que se desvía. [gente_kit.py](../blender/taller/gente_kit.py) la llama con `check`, que **detiene el horneado** si el cuello, un brazo, una rodilla o unos hombros no cumplen.

El maniquí de [plantilla.py](../blender/taller/plantilla.py) ya las cumple y las imprime al dibujarlo. Para un personaje nuevo llama a `measure` con sus articulaciones, o parte de `folk(sex='mujer')`.

En el juego compara tres cosas en reposo: el codo junto a la cintura, la muñeca a la altura de la entrepierna y los dedos sobre el muslo. Un codo muy doblado, un hombro encogido o una manga que tapa la mano también hacen que el brazo parezca corto.

## Errores ya cometidos

- **Alargar todo el brazo con un solo factor.** El codo quedaba bien y el antebrazo un 15 % corto. Fija codo, muñeca y yemas por separado.
- **No medir el cuello.** La cabeza quedó hundida entre las hombreras y los cuellos de la ropa.
- **Estirar el cuello para cumplir la medida.** Salió un tubo recto pegado al tronco. Un número correcto no asegura una forma correcta: pon la figura al lado de la lámina, de frente, de perfil y de espaldas, y no hornees hasta que coincidan.
- **Medir solo las yemas.** Unos dedos largos esconden un antebrazo corto.
- **Juzgar con la ropa puesta.** Mangas y faldones tapaban hombros de casi 3 cabezas en las mujeres y piernas sin gemelo.
- **Bajar la suela o alargar las piernas** sin volver a medir los brazos.
