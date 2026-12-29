# Traje de shinobi, los rivales

Hecho en Blender a partir de la segunda lámina del usuario, con la misma técnica que la [armadura de ronin](armadura-ronin.md): los patrones salen del cuerpo aprobado del guerrero, que no cambia. No usa recursos de terceros.

## Archivos

| Archivo | Para qué |
| --- | --- |
| `salida/armaduras/shinobi.blend` | **La plantilla**, con las piezas sueltas y el esqueleto |
| `salida/armaduras/shinobi.glb` y `.fbx` | Traje con esqueleto y sin animaciones |
| `salida/personajes/shinobi.glb` y `.fbx` | Personaje vestido con sus 33 animaciones |
| `salida/web/shinobi.glb` | Copia ligera para el combate: `cd three && npm run armadura -- shinobi` |

Se rehace con `sh taller.sh armadura shinobi --diseno shinobi`. En GitHub solo van los `.glb`.

El diseño está en `blender/scripts/armadura_shinobi.py`. Lo que comparte con el ronin (cuerpo, patrones, calzado, katanas y faldones) está en `armadura_patrones.py`. Para otro enemigo, copia `armadura_shinobi.py` con otro nombre y añádelo a las opciones de `--diseno`.

## Piezas

| Objeto | Qué es |
| --- | --- |
| `capucha`, `visera`, `mascara`, `ojos` | Capucha, visera lacada con disco y remaches, carrilleras, antifaz y barbera. Solo se ven los ojos |
| `panuelo` | Pañuelo del cuello, con la cola plisada sobre el pecho izquierdo |
| `hombrera_*`, `guardabrazo_*`, `manga_*`, `brazal_*` | Placa atada con cordones, casquete acanalado con cinta, manga ancha, brazal y mitón |
| `peto` | Peto remachado, cordaje cruzado, saquito con etiqueta y anilla |
| `faldon`, `faldon_placas`, `faldon_cuerdas` | Tela, faldar de laca y cuerda con nudos. En el combate se mueven como tela |
| `pantalon`, `espinillera_*`, `bota_*` | Bombacho, rodillera, espinillera, vendas, tabi de dedo partido y sandalia |
| `katana_espalda` | Katana envainada, en diagonal |
| `traje` | Malla con la forma exacta del cuerpo y la piel que se ve |

## En el combate

Los tres rangos llevan el mismo traje con distinto tinte (`SHINOBI` y `TINTE`, en `three/src/combate/figura.ts`):

- **Recluta:** los colores de la lámina, granate y azul noche.
- **Veterano:** acero gris y cinta azul.
- **Campeón:** rojo sangre, tela negra y cordones dorados. Es un 16 % más grande.

El aviso de ataque, el contorno rojo, el destello al recibir un golpe y las reglas no cambian.

## Límites

- Los jefes tienen su propio traje: [Kitsune](traje-kitsune.md) y [Kurogane](traje-kurogane.md).
- La lámina no enseña la espalda: es propuesta de Claude.
- En la lámina lleva un rollo de cuerda en la mano derecha. Aquí cuelga de la cadera, porque esa mano empuña la katana.
- En los ataques más bruscos, el faldón puede estirarse un instante o dejar ver el pantalón.
- En Unreal no se ha probado. Allí el faldón va atado a los muslos y necesita su propia simulación.
