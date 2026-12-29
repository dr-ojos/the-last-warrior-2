# Herramientas

Revisado el 27 de diciembre de 2026 en un Mac con M5 y 24 GB, macOS 26.7.3 y Blender 5.3.1.

## Instaladas

### Personajes

| Herramienta | Para qué | Licencia |
| --- | --- | --- |
| [MPFB 2.0.18](https://github.com/makehumancommunity/mpfb2) | Cuerpos de hombre y mujer con músculo, peso, altura y edad. Su esqueleto usa los nombres de hueso del maniquí de Unreal | Programa GPL 3.0, mallas CC0 |
| [Universal Animation Library 1 y 2](https://quaternius.com/packs/universalanimationlibrary2.html), versión gratuita | 84 animaciones: espada, escudo, puños, esquiva, carrera, golpes recibidos y muerte | CC0 |
| Bulletproof Retarget | Pasar animaciones de otros esqueletos, como Mixamo | GPL 3.0 |
| LoopTools, Bool Tool | Modelar armas y armaduras | GPL |
| `taller/clay.py`, `kit.py`, `kiln.py`, `drape.py` | Esculpir por código, pintar con acabado anime, hornear y simular tela | Tuyos, de SoloWarriors |
| `taller/enemigo_kit.py`, `gente_kit.py`, `tropa_kit.py`, `arnes_kit.py` | Cuerpos, ropa, pelo, placas, cuernos, máscaras y armas | Tuyos |
| `taller/anatomy.py` | Mide las proporciones antes de hornear | Tuyo |

### Entornos y efectos

| Herramienta | Para qué | Licencia |
| --- | --- | --- |
| Hojas, corteza, roca, césped y hojarasca de `arpg/public/bosque` | Árboles, rocas y suelos del mundo abierto. `mundo.py` las lee y las junta en `three/public/mundo/color.webp` y `relieve.webp`. `dragon.py` hace lo mismo para `three/public/dragon`. El resto de texturas del mundo se dibuja por código en `mundo_texturas.py` | Tuyas, de SoloWarriors, hechas con su `bosque.py` |
| Noto Sans CJK, incluida en Blender | Dibujar los rótulos en japonés de La Capital del Dragón, en `capital_texturas.py`. Solo quedan en imágenes; el archivo de la letra no se copia | SIL OFL 1.1 |
| [Mossy Rock de Poly Haven](https://polyhaven.com/a/mossy_rock) | Calzada del Abismo, mapas de color, normal OpenGL, oclusión y rugosidad a 1K en `three/public/senda` | [CC0](https://polyhaven.com/license) |
| [postprocessing de pmndrs](https://github.com/pmndrs/postprocessing) | Perfil de la onda de `ShockWaveEffect`, reescrito y modificado en `three/src/combate/impetu.ts`. No se instala la biblioteca | Zlib |
| A.N.T. Landscape, Landform | Generar terreno y tallar ríos, cuestas y erosión | GPL |
| Modular Tree | Árboles por nodos | GPL 3.0 |
| BagaPie, IvyGen | Repartir vegetación y piedras, hiedra | GPL |
| Archimesh | Puertas, ventanas y muros | GPL 2.0 |
| Cell Fracture | Romper columnas y paredes | GPL 3.0 |
| LODGen, Texel Density Checker | Versiones ligeras y tamaño de textura uniforme | GPL 3.0 |
| `taller/bosque*.py`, `mazmorra.py`, `portal.py` | Rocas, ruinas, hojas, suelos y portales | Tuyos |
| `taller/estelas.py`, `sangre.py`, `elementos.py`, `grieta.py` | Estelas de armas, sangre, fuego, líquido y suelo roto | Tuyos |

La licencia GPL es del complemento, no de lo que modeles con él. Si un complemento trae modelos propios, como BagaPie, comprueba la licencia de ese modelo antes de publicarlo.

Los [escaparates, estandartes y materiales del Distrito de la Luna Roja](arte-ciudad.md) son imágenes propias generadas con ImageGen integrado. La geometría de la ciudad se genera en Blender con `ciudad.py`. No se incorporan recursos de terceros.

Los [tres panoramas y la caliza de la Plaza del Ocaso](cielo-ocaso.md) se generaron para este proyecto con ImageGen. Las ruinas y el pavimento se construyen en Blender con el generador propio `ocaso.py`. No incorporan archivos de terceros ni se presentan como recursos CC0.

### Three.js

| Librería | Para qué | Licencia |
| --- | --- | --- |
| three 0.188 | Dibujar el juego | MIT |
| three-mesh-bvh | Colisiones y rayos rápidos contra el escenario | MIT |
| Rapier 0.21 | Física | Apache 2.0 |
| recast-navigation | Caminos de los enemigos | MIT |
| camera-controls | Cámara | MIT |
| glTF Transform, meshoptimizer | Aligerar modelos | MIT |

El combate usa solo three. Rapier, recast-navigation y three-mesh-bvh siguen instaladas para cuando haya escenarios con obstáculos. camera-controls mueve la cámara del visor y la del creador de personajes, que usa también three-mesh-bvh para ajustar las armaduras al cuerpo.

### Iconos de la barra y de los especiales

`three/public/habilidades/*.webp` son 16 iconos copiados de `arpg/public/inventory/habilidades`, de SoloWarriors, del mismo usuario. Allí se dibujan con `tools/paint-skills.mjs`. Los retratos (`three/public/retratos`), las miniaturas y el fondo (`three/public/inicio`) son capturas de este juego.

### Sonidos y efectos copiados de SoloWarriors

| Recurso | Dónde | Licencia |
| --- | --- | --- |
| Golpes, tajos y choques de espada | `three/public/sonidos` | [CC0](../three/public/sonidos/CREDITOS.md) |
| `estela-acero.jpg`, la pintura de los tajos | `three/public/efectos` | Tuya, hecha con `taller/estelas.py` |

SoloWarriors usa three 0.160. Su código de sombreadores no se puede copiar aquí sin revisarlo.

### Puente con Unreal

[Unreal Engine Assets Exporter 4.4.9](https://github.com/xavier150/Blender-For-UnrealEngine-Addons) (GPL 3.0) exporta por lotes desde Blender. Tiene versión para Blender 5.0 a 5.3.

## Recursos libres para descargar cuando hagan falta

| Recurso | Contenido | Licencia |
| --- | --- | --- |
| [Poly Haven](https://polyhaven.com) | Texturas, cielos HDRI y modelos | [CC0](https://polyhaven.com/license) |
| [ambientCG](https://ambientcg.com) | Materiales | [CC0](https://docs.ambientcg.com/license/) |
| [Universal Base Characters](https://quaternius.com/packs/universalbasecharacters.html) | Seis cuerpos y veinte peinados | CC0 |

## Descartadas por ahora

| Herramienta | Motivo |
| --- | --- |
| Send to Unreal, de poly-hammer | Sus notas solo citan pruebas con Blender 3.6 a 4.2 |
| Send to Unreal, copia de Tzeentchnet | Admite Blender 5, pero la 3.0 salió el 26 de diciembre y casi no tiene usuarios |
| postprocessing | Aún no admite three 0.188 |
| Terrain Mixer | Pensado para renderizar con Cycles, y pesa 67 MB |
| [conceptual-smooth-rigging](https://github.com/gokayfem/conceptual-smooth-rigging) | No tiene licencia: sus archivos y su código no se pueden copiar. Se han aplicado sus ideas con código propio en `blender/scripts/movimiento.py` y `three/src/combate/cuerpo.ts`. Trae un complemento, `stride_skin`, con licencia GPL 3.0 que repara muslos; no se ha instalado |
| Generadores 3D con IA | Obligan a subir tus láminas a un servicio externo |

## Límites conocidos

- El combate no tiene controles táctiles.
- No hay animación propia de caminar de lado: `cuerpo.ts` gira la cadera hacia donde camina y deja el pecho mirando al rival.
- La inercia, los pies clavados y los resortes solo existen en Three.js. En Unreal habrá que rehacerlos con sus herramientas; los huesos y las animaciones sí van en el FBX.
- Las esculturas con `enemigo_kit.py` y `arnes_kit.py` se guardan en el formato `.bin` de SoloWarriors, no en `.glb` ni `.fbx`. Falta escribir ese paso para usarlas aquí. `kiln.py` sí guarda `.glb`.
- El cuerpo de `personaje.py` es una base sin ropa, pelo ni ojos. No pasa por `anatomy.py`: revísalo con la [guía de proporciones](proporciones-humanas.md) al diseñar.
- El FBX se ha vuelto a abrir en Blender con sus huesos y animaciones. **No se ha probado en Unreal.**

### Agua del Distrito de la Luna Roja

Efectos originales generados con Sound para este juego. La lluvia estéreo tiene un fundido cruzado circular y las salpicaduras son cuatro cortes de una toma de pasos en agua, editados con FFmpeg. Se usan como audio generado para el proyecto con las condiciones de uso de Sound. No se incorporaron grabaciones de bibliotecas externas.

### Caras de Xiake, Ronin, Ren y Kira

`recursos/caras/ronin.jpg`, `ren.jpg` y `kira.jpg` son copias de las caras de esos personajes en SoloWarriors, con el mismo origen y las mismas condiciones que la de Xiake. Cada una se usa solo sobre el rostro de su personaje.

`recursos/caras/xiake.jpg` es una copia de `arpg/public/faces/xia.jpg`, de SoloWarriors, del mismo usuario. Según la documentación de ese proyecto se generó con Canva el 22-12-2026. No es CC0: rige lo que permita la cuenta de Canva del usuario. Solo se usa pintada sobre el rostro de Xiake.

### Estilos de combate y armas nuevas

La lanza, el hacha, el mandoble y la gemela son modelos propios (`blender/scripts/armas_formas.py`), y las animaciones de los seis estilos también son propias. No se descargó ningún archivo. Se consultaron estos recursos para una posible ampliación:

- [KayKit Character Animations](https://kaylousberg.itch.io/kaykit-character-animations): CC0 según su página. Sin usar.
- [Human Melee Animations](https://kevdev.itch.io/human-melee-animatons-free): licencia sin confirmar. No usar sin aclararla.
- [Bandai Namco Research Motion Dataset](https://github.com/BandaiNamcoResearchInc/Bandai-Namco-Research-Motiondataset/blob/master/README.md): no permite uso comercial. Descartado.
