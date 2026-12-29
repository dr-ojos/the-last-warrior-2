# Rai, el caballero

Versión nueva del Rai de SoloWarriors, hecha en Blender con la técnica de la [armadura de ronin](armadura-ronin.md): los patrones salen del cuerpo aprobado del guerrero, que no cambia. SoloWarriors solo se ha leído. Allí Rai sigue como estaba. No usa recursos de terceros.

## Qué se conserva y qué cambia

Se conserva lo que el usuario aprobó en SoloWarriors: armadura de un solo color marfil y simétrica, ribetes y bandas de oro, yelmo cerrado sin cara, penacho de seda roja, hombreras con pared junto al cuello y volutas, púas en cadera y rodillas, cinta roja en los muslos, telas rojas y granates, espada ancha de bronce y escudo doblado por el medio.

| Antes | Ahora |
| --- | --- |
| Labrado de trama repetida, cortado en dientes por los bordes | Tallos, roleos y hojas trazados a medida de cada pieza |
| Marfil con manchas | Esmalte limpio, con trazos finos de buril |
| Púas de la cadera amontonadas | Hojas en fila que crecen hacia el costado |
| Escudo con reverso de tabla lisa | Reverso forrado, con armazón, remaches y dos correas por las que pasa el antebrazo |
| Espalda y corvas casi vacías | Omóplatos, espina, canesú labrado, láminas de la cintura y quijote cerrado por detrás |
| Banda blanca suelta en la cadera | Retirada. Las telas nacen del cinto y de dos barras prendidas al espaldar |

## Proporciones

Corrección del usuario, 28-12-2026: en la primera prueba la cabeza se veía pequeña y el tórax enorme. La armadura se ciñó al cuerpo real. El yelmo, que en la segunda prueba seguía grande, también: deja algo más de un centímetro por lado. No volver a engordar el peto ni el yelmo.

| Medida | Cuerpo | Armadura |
| --- | --- | --- |
| Ancho del pecho | 40,8 cm | 41,9 cm |
| Ancho de la cintura | 28,0 cm | 30,6 cm |
| Ancho de la cabeza y del yelmo | 18,1 cm | 20,5 cm |
| Fondo de la cabeza y del yelmo | 22,8 cm | 26,8 cm |
| De hombro a hombro, con hombreras | 64,7 cm | 77,7 cm |

## Archivos

| Archivo | Para qué |
| --- | --- |
| `salida/armaduras/rai.blend` | **La plantilla**, con las piezas sueltas y el esqueleto |
| `salida/armaduras/rai.glb` y `.fbx` | Armadura con esqueleto y sin animaciones |
| `salida/personajes/rai.glb` y `.fbx` | Personaje vestido con sus 33 animaciones. Se elige en el visor como `rai` |
| `salida/web/rai.glb` | Copia ligera: `cd three && npm run armadura -- rai` |

Se rehace con `sh taller.sh armadura rai --diseno rai`. En GitHub solo van los `.glb`. El diseño está en `blender/scripts/armadura_rai.py`.

`blender/scripts/armadura_labrado.py` guarda las herramientas de orfebrería, que sirven para otros trajes: `chapa` (plancha con ribete), `cenefa` (banda de roleos que siempre cabe entera), `ramaje` y `zarcillo` (tallos con hojas), `voluta`, `broche`, `pua` y `cuentas`.

## Piezas

| Objeto | Qué es |
| --- | --- |
| `casco` | Bóveda con cresta, medio casquete de oro labrado, frontal en caballete, visera con doce respiraderos, cubrenuca de láminas y penacho |
| `gola`, `peto` | Cuello alto con cenefa, pectorales, media franja de oro, broche con cordones rojos, espaldar y láminas de la cintura |
| `hombrera_*` | Cúpula, dos láminas, pared del cuello, broches y volutas sobre una plancha festoneada |
| `manga_*`, `brazal_*`, `avambrazo_*`, `mano_*` | Manga acolchada, brazal, codal, avambrazo labrado, puño de oro y dedos articulados |
| `cinto`, `cadera`, `escarcela_*` | Escudete, láminas de oro, hojas, y placas de marfil y oro que giran con el muslo como en una bisagra |
| `faldon_malla`, `faldon_tela`, `capa` | Faldón de malla, taparrabos rojo, paño granate y dos paños rasgados en la espalda |
| `pantalon`, `quijote_*`, `rodillera_*`, `greba_*`, `escarpe_*` | Malla, quijote con cinta roja, rodillera con quilla y púas, greba, tobillera de oro y escarpe de láminas |
| `escudo` | Objeto aparte, en el antebrazo izquierdo |
| `espada_mano` | Objeto aparte, en la mano derecha |
| `traje` | Cuerpo bajo la armadura. No se dibuja lo que tapan el yelmo y la coraza, para que no asome al agacharse |

## En el combate

Se elige en la portada, junto al Último Guerrero, o con `combate.html?heroe=rai`. Vale en todos los modos. Usa las teclas de SoloWarriors, como los demás, con golpes propios de espada ancha y escudo: J, K y L son de arma; M, coma y punto, de escudo y piernas; O y P, el especial.

| Tecla | Golpes de Rai |
| --- | --- |
| Clic o K | Tajo, revés y estocada. Corriendo, lanza: una estocada larga |
| Clic derecho o L | Mandoble, molino y sentencia, que abre con el escudo y acaba con la espada en el suelo |
| J | Siega, que entra bajo la guardia. Otra vez, torbellino de escudo y espada |
| M | Escudo: embate, canto, alzada y yunque, que clava la punta en la losa |
| , (coma) | Patada de asalto y patada circular |
| . (punto) | Alza el vuelo con el escudo |
| M, coma o punto corriendo | Carga con el escudo por delante |
| F | Salto que cae con el escudo |
| E | Guardia tras el escudo. Bloquear le cuesta algo menos de aguante que al Último Guerrero |
| O o P | Carga del Águila: abre alas de luz, embiste cinco veces, salta y cae ante los rivales |

- **Efectos.** Oro y marfil, sin neón, que es del ronin. El escudo no deja estela: empuja el aire hacia delante y suelta chispas de bronce. Las grietas del suelo salen solo cuando el escudo o la espada lo tocan.
- **Dónde está cada cosa**, en `three/src/combate`: posturas en `rai-golpes.ts`, escudo en `escudo.ts`, números en las entradas `rai_*` de `reglas.ts`, ondas en `impetu.ts`, alas en `cataclismo.ts` y `especial.ts`.
- **Equilibrio.** `node herramientas/equilibrio.mjs 40 2 arena rai`, desde `three/`. De 40 partidas simuladas gana 16 quien esquiva casi todo y 19 quien para casi todo; el Último Guerrero, 14 y 19. Machacar botones no gana ninguna.
- **Pruebas.** `three/pruebas/rai.test.ts`.

## Límites

- La copia web tiene 186.771 triángulos y 5,7 MB. Kurogane tiene unos 156.000. Las capas finas (rendija de los ojos, fondo del labrado) casi no se simplifican, porque el marfil asomaba a través.
- `salida/personajes/rai.glb` pesa 60 MB y `salida/armaduras/rai.glb`, 57 MB. GitHub avisa a partir de 50 MB y rechaza a partir de 100.
- El mango del escudo sigue al antebrazo. Los dedos izquierdos no se cierran sobre él.
- En Unreal no se ha probado. Los golpes, la colocación del escudo y los efectos se calculan en el navegador: habrá que exportarlos o rehacerlos. Las telas van atadas al cuerpo y necesitan allí su propia simulación.
