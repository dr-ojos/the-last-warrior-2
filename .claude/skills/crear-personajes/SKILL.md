---
name: crear-personajes
description: Crea, viste, corrige y exporta personajes de The Last Warrior 2 conversando con el usuario, a partir de una descripción o de una lámina. Úsala cuando pida un personaje nuevo (jugador, enemigo, jefe, aldeano), otra versión de uno que ya existe, cambiar cuerpo, rostro, armadura o colores, diseñar una armadura nueva, o cuando corrija uno que acabas de hacer. Guarda lo aprendido con cada personaje. Desde otro proyecto, úsala cuando el usuario la nombre o pida hacer un personaje con esta herramienta, no para tocar los que ya tiene ese proyecto.
---

# Crear personajes

El usuario describe o enseña una lámina. Tú haces el personaje, lo revisas, se lo enseñas y lo corriges con él. No le pidas que use mandos ni la terminal: la página `creador.html` es solo un apoyo para ver y retocar.

**Lee antes [aprendido.md](aprendido.md)**: gustos del usuario, errores ya cometidos y personajes aprobados de los que partir. Para el cuerpo manda [proporciones-humanas](../proporciones-humanas/SKILL.md).

## Dónde trabaja

Todo se hace en la carpeta de The Last Warrior 2, aunque la llamen desde otro proyecto. Las rutas y los comandos de esta skill parten de esa raíz. Si no estás en ella, búscala antes de nada:

```bash
for d in ~/.claude/skills ~/.agents/skills; do [ -e "$d/crear-personajes" ] && cd -P "$d/crear-personajes" && cd ../../.. && pwd && break; done
```

Desde otro proyecto, además:

- Usa rutas completas a partir de esa raíz, entre comillas porque lleva espacios, también para los archivos que enlaza esta skill: `sh "<raíz>/taller.sh" creador <nombre>`, `cd "<raíz>/three" && …`.
- Lee `AGENTS.md` y `MEMORY.md` de la raíz: fuera de ella no se cargan solos. Mandan sobre el personaje; en los archivos del otro proyecto mandan las reglas del otro.
- La ficha, los modelos y lo aprendido se guardan en la raíz, nunca una copia de la herramienta en el otro proyecto. Una lámina que esté fuera se pasa con su ruta completa.
- Entrega con el personaje ya aprobado: copia `<raíz>/salida/web/<nombre>.glb` (ligero, Three.js) o `salida/personajes/<nombre>.glb` y `.fbx` a la carpeta que diga el usuario, sin pisar nada que ya exista allí.
- Viajan el modelo, el esqueleto del maniquí de Unreal y las animaciones. Golpes, efectos y especial son código de este juego: adaptarlos es otro encargo. SoloWarriors usa otro formato y otro esqueleto, y solo se modifica si el usuario lo pide.

## Pasos

1. **Entiende el encargo.** Si hay lámina, guárdala en `salida/fichas/<nombre>-lamina.png` y anota cuerpo, silueta, piezas, materiales y colores. Pregunta solo lo que cambie el resultado y no se pueda deducir; lo demás, decídelo y dilo.
2. **Elige el camino.**
   - *Con piezas que ya existen*: escribe la ficha (abajo). Es cosa de minutos.
   - *Con piezas nuevas*, si ninguna da la silueta pedida: sigue «Armadura nueva». Prefiere hacer solo las piezas que faltan.
3. **Escribe la ficha** en `salida/fichas/<nombre>.json`. Parte de la de un personaje aprobado que se parezca.
4. **Saca la lámina de revisión**, unos 30 s, algo más la primera vez con cada traje: `sh taller.sh creador <nombre> --boceto`, y si el usuario dio una, `--lamina salida/fichas/<nombre>-lamina.png` para verlas juntas.
5. **Mírala antes de enseñarla** en `salida/vistas/personajes/<nombre>.png` con esta lista. Corrige y repite hasta que pase:
   - silueta reconocible a la primera y fiel a la lámina, de frente, de perfil y de espaldas;
   - brazos completos, cuello visible, pies en el suelo;
   - cabeza y casco proporcionados: de 8 a 8,5 cabezas de estatura, que sale en el informe, y el casco no más ancho que medio hombro a hombro con la armadura;
   - nada atraviesa ni flota, tampoco en guardia, en el tajo y corriendo;
   - tres colores como mucho, con uno que mande, y el oro, el cuero y las cintas distinguibles del metal;
   - rostro o máscara con carácter en el primer plano;
   - en las tres posturas de combate, empuña el arma como toca: las manos sobre el asta o el puño, sin atravesar el cuerpo.
6. **Enséñasela**, junto con el enlace para verlo en movimiento (`creador.html?ficha=<nombre>` en el servidor local, `cd three && npm run dev`), con lo que decidiste tú y lo que no se pudo hacer. Corrige sobre la misma ficha.
7. **Cuando lo apruebe**, haz los archivos en segundo plano, de medio minuto a cinco, según lo ocupado que esté el ordenador: `sh taller.sh creador <nombre>`. Deja `.blend`, `.glb` (Three.js) y `.fbx` (Unreal) en `salida/personajes/`, y la copia ligera para el combate en `salida/web/<nombre>.glb`, con su `.json`. Con eso ya se juega: dale el enlace `combate.html?heroe=<nombre>`. Hazle el retrato para la página de inicio y el HUD con el servidor local abierto: `cd three && npm run retratos -- <nombre>`; sin él falla `pruebas/inicio.test.ts`. En la página de inicio aparece solo. Los movimientos sueltos para Unreal, con `sh taller.sh movimientos <nombre>`.
8. **Aprende.** Es parte del trabajo, no un extra: ver «Mejorar la herramienta».

## La ficha

```json
{
  "version": 1, "nombre": "Capitana",
  "cuerpo": { "sexo": "mujer", "altura": 0.6, "musculo": 0.6, "peso": 0.45, "edad": 0.5, "hombros": 0.2, "menton": -0.3 },
  "piezas": { "interior": "ronin", "torso": "kurogane", "piernas": "ronin", "pies": "ronin" },
  "colores": { "piel": "#8a5a44", "malla": "#1d2026", "tela": "#3a1420" },
  "tonos": { "torso.placa": "#2a3140", "torso.porcelana": "#8c6a2f" },
  "arma": "lanza", "estilo": "lanza"
}
```

- Nombres, márgenes y opciones están en [catalogo.json](../../../three/src/creador/catalogo.json). Qué piezas tiene cada traje y de qué materiales, en `salida/web/piezas/indice.json`; cómo son, en `salida/vistas/armadura/`.
- `retoques` y `rostro` van dentro de `cuerpo`, de −1 a 1. El 0 no cambia nada.
- `casco`, de 0,7 a 1,2, ajusta lo que el casco sobresale de la cabeza. El 1 es lo que le toca por sus hombros. `cabeza`, dentro de `cuerpo`, cambia el tamaño de la cabeza.
- `estilo` dice cómo pelea: `espada`, `mandoble`, `dobles`, `lanza`, `hacha` o `marcial`. Trae reposo, guardia, carrera, golpes, efectos y especial, y con él ya se juega. Elígelo por el carácter del personaje, no solo por el arma. Sin decirlo, se deduce del arma. [Guía](../../../docs/estilos-de-combate.md).
- Sin color, cada pieza conserva el suyo, que ya está trabajado. Un solo color para todo el metal borra oro y bronce y parece juguete: usa `tonos`, que afina por `sitio.material`, `sitio.grupo` o `material`. Gana lo más concreto. El color sale más vivo que el escrito: baja uno o dos pasos.
- Lo que no exista da error antes de empezar, con las opciones que hay.
- El archivo se llama en minúsculas, sin tildes ni espacios. No se puede usar el nombre de un traje ni pisar un personaje que no hizo esta herramienta.

## Armadura nueva

1. Lee [armadura-ronin.md](../../../docs/armadura-ronin.md) y el script del traje más parecido en `blender/scripts/armadura_*.py`. `armadura_patrones.py` y `armadura_labrado.py` tienen lo común.
2. Hazla con `sh taller.sh armadura <traje> --diseno <traje>` sobre el cuerpo `guerrero`: así el creador la ajusta a cualquier otro. Sin cuello, brazos ni manos tapados por error.
3. Añádela a `trajes` en `catalogo.json`. Si alguna pieza tiene un nombre nuevo, ponla en su sitio. Un traje de tela que cubra hombros y cintura va también en `cierran`.
4. `cd three && node herramientas/piezas.mjs <traje>` la prepara para la página y rehace el índice. Avisa si una pieza no tiene sitio.
5. Pruébala en `guerrero`, en una mujer delgada y en un hombre grande antes de darla por buena.

Arma nueva: su forma en `blender/scripts/armas_formas.py`, `sh taller.sh arma <nombre>`, y su nombre en `armas` del catálogo y en las `armas` del estilo que la use, en el catálogo y en `three/src/combate/estilos.ts`.

## Movimientos y golpes

Para cambiar o añadir golpes, o un estilo nuevo, lee [estilos-de-combate.md](../../../docs/estilos-de-combate.md) y «Movimiento» en [aprendido.md](aprendido.md). Un cambio en un estilo afecta a todos los que lo usan: si es para uno solo, dale golpes propios como a la Capitana.

## Mejorar la herramienta

Al cerrar cada personaje:

- Apunta en [aprendido.md](aprendido.md) cada corrección del usuario, como regla corta y con su porqué. Une las repetidas y borra las que ya haga cumplir el código. Que no pase de unas 80 líneas.
- Si aprobó el personaje, añádelo a la tabla de aprobados con una línea sobre para qué sirve de base. Lo que haya decidido el usuario va además en `MEMORY.md`.
- **Una corrección que aparece por segunda vez se arregla en el código**, no en el texto: un margen en `catalogo.json`, una comprobación en `creador.py`, una vista más en `creador_lamina.py`.
- Si algo te hizo perder tiempo, arréglalo o apúntalo en «Pendiente de mejorar». Empieza la siguiente sesión por lo primero de esa lista si estorba al encargo.
- Las cuentas de ajuste están repetidas en `three/src/creador/{cuerpo,armario}.ts` y `blender/scripts/creador.py`. Si cambias una, cambia la otra y pasa `cd three && node --test pruebas/creador.test.ts`.

## Límites

- Los personajes con el mismo estilo comparten golpes y especial. Si el usuario quiere uno único, se escribe a mano. Ejemplo hecho: la Capitana. Los pasos, en «Pasar un personaje al combate» de [aprendido.md](aprendido.md).
- La tela viva y las trazas de luz del combate son de Three.js. El `.fbx` no se ha probado dentro de Unreal.
- Trabaja a veces más de una sesión a la vez en este proyecto: mira `git status` y no toques lo que otra esté cambiando.
