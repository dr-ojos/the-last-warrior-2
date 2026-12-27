# Memoria

## Decisiones del usuario

- 27-12-2026: juego nuevo, mezcla de ARPG y combate en arena. Nombre: The Last Warrior 2.
- 27-12-2026: herramientas base: Three.js, Blender y Unreal, más las que ya se usan en SoloWarriors.
- 27-12-2026: primer combate jugable en la arena con el guerrero base, sin ropa ni armaduras.
- 27-12-2026: los movimientos debían ser más naturales y épicos. Pidió revisar el esqueleto y el repositorio conceptual-smooth-rigging.
- 27-12-2026: repositorio público en GitHub (`dr-ojos/the-last-warrior-2`) y enlace jugable en GitHub Pages para probar con jugadores.

## Heredado de SoloWarriors

Son preferencias que el usuario dio allí. Confírmalas si este juego toma otro estilo.

- Anime japonés profesional desde el primer boceto: hombros, músculo y pliegues. Nunca figura de juguete.
- Brazos completos y cuello humano visible.
- Los golpes nacen nítidos y se deshacen en hilos y humo, sin líneas macizas.

## Combate, decisiones de Claude por confirmar

- Se juega en Three.js. Las reglas están aparte (`three/src/combate/reglas.ts`) para llevarlas después a Unreal.
- Cámara en tercera persona, dibujo con tinta y luz de corte neto, atardecer.
- Guerrero y rivales son el mismo cuerpo. Los distingue el color de la malla de entrenamiento; el Campeón es un 16 % más grande.
- Katana, tres tajos rápidos, tres fuertes, embestida, voltereta, guardia y parada. Cinco oleadas y seis mejoras.
- Dificultad medida con `herramientas/equilibrio.mjs`: machacar un botón no gana, esquivar bien gana unas dos de cada tres.

## Esqueleto y movimiento, desde el 27-12-2026

- conceptual-smooth-rigging no tiene licencia: solo se usan sus ideas, nunca sus archivos.
- Las animaciones se leen a 30 fotogramas por segundo, que es su velocidad real. Antes iban cerca de un 20 % aceleradas.
- Al pasarlas al guerrero solo se alinean brazos y piernas. El tronco y las clavículas copian el movimiento desde su reposo: alinearlos torcía los hombros 43 grados.
- Dieciséis huesos de torsión con nombres del maniquí de Unreal. Three.js los recalcula en cada fotograma.
- Cada golpe tiene una curva: carga lenta, tajo seco, remate sostenido y recogida. Los rivales avisan al menos 0,4 s.
- Nada de fundir dos posturas: las transiciones conservan la velocidad que llevaba el cuerpo.

## Por decidir

- Qué motor lleva el juego principal: seguir en Three.js o pasar el combate a Unreal.
- Protagonista, mundo y si se mantienen el estilo y la cámara del primer combate.
