# La Capitana

Primer personaje salido del creador que se juega en el combate. Mujer de 1,72 m con la armadura de Kurogane en laca granate, cordones dorados y luz ámbar. Su aspecto está aprobado desde el 29-12-2026: no se cambia sin que el usuario lo pida.

![Sus cortes en el juego](../salida/vistas/personajes/capitana-golpes.jpg)

![Última Formación](../salida/vistas/personajes/capitana-formacion.jpg)

## Archivos

| Archivo | Qué es |
| --- | --- |
| `salida/fichas/capitana.json` | Su ficha: cuerpo, piezas y colores |
| `salida/personajes/capitana.blend`, `.glb` y `.fbx` | Personaje completo |
| `salida/web/capitana.glb` y `.json` | Copia ligera que carga el juego, 155.737 triángulos |

Se rehace con `sh taller.sh creador capitana`.

## En el combate

Se elige en la portada o con `combate.html?heroe=capitana`. Vale en todos los modos. Tiene 120 de vida.

| Tecla | Golpes |
| --- | --- |
| Clic o K | Orden, relevo y lanzada. Corriendo, avance de punta |
| Clic derecho o L | Mandato, giro y sentencia, que cae contra el suelo |
| J | Rasante, un corte bajo que entra bajo la guardia. Otra vez, avance de punta |
| M | Guantelete, puño de la espada y hombro, que aparta al rival. Corriendo, carga |
| , (coma) | Bota de frente y patada circular. Corriendo, carga |
| . (punto) | Rodillazo en salto. Corriendo, carga |
| F | Salta y descarga la katana contra el suelo |
| E | Guardia |
| O o P | Última Formación: seis espectros suyos forman a su espalda, los manda uno a uno y caen todos a la vez |

- **Movimiento.** Es una soldado: erguida, pasos cortos y siempre hacia delante. Espera con la hoja al frente y a veces saluda con ella.
- **Efectos.** Ámbar con borde granate, sin neón turquesa, que es del Último Guerrero. La onda de choque va hacia delante. No hay anillos, cintas ni cortes dibujados.
- **El suelo** solo se agrieta donde la hoja lo toca de verdad: en la sentencia y en el salto.
- **Dónde está cada cosa.** En `three/src/combate`: posturas en `capitana-golpes.ts`, espectros en `formacion.ts`, cámara y fuego del especial en `especial.ts`, números en las entradas `cap_*` de `reglas.ts`, ondas en `impetu.ts`.
- **Equilibrio.** De 40 partidas simuladas gana 19 quien esquiva casi todo y 11 quien para casi todo. Con el especial, 25 y 14. Machacar botones o solo saltar no gana ninguna.
- **Coste.** Medido a 2048 × 1536 en el M5 con la máquina muy cargada: 20 ms por fotograma en calma y 27 en el especial, con 46 de máximo. Kira, justo después, 16, 20 y 36. La diferencia en calma es sobre todo su armadura, que tiene los triángulos de Kurogane.
- **Pruebas.** `three/pruebas/errantes.test.ts` y `naturalidad.test.ts`.

Son decisión de Claude, por confirmar: los nombres, el reparto de golpes, la vida y el especial.

## Límites

- En Unreal no se ha probado. Los golpes y los efectos se calculan en el navegador: habrá que exportar las animaciones y rehacer el especial.
