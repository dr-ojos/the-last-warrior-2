#!/bin/sh
# Todo lo de Blender, con los complementos de este proyecto y sin tocar tu Blender de siempre.
#   sh taller.sh abrir [archivo.blend]        abre Blender con los complementos
#   sh taller.sh personaje <nombre> [...]     cuerpo, esqueleto y animaciones (blender/scripts/personaje.py)
#   sh taller.sh arena <nombre> [...]         arena de combate (blender/scripts/arena.py)
#   sh taller.sh arma <nombre> [...]          katana, gemela, mandoble, lanza o hacha (blender/scripts/arma.py)
#   sh taller.sh armadura <nombre> [...]      armadura a medida del cuerpo; --diseno ronin, shinobi, kitsune, kurogane, rai, xiake, errante, ren, kira, derkinig o verdugo (blender/scripts/armadura.py)
#   sh taller.sh maniquies                    maniquíes de prueba y lo que necesita el creador de personajes
#   sh taller.sh creador [nombre]             sin nombre abre el creador en el navegador; con nombre hace en Blender salida/fichas/<nombre>.json y su copia para el juego
#   sh taller.sh movimientos <nombre> [estilo]   reposo, guardia, carrera y golpes de un estilo sobre ese personaje, en .glb y .fbx; estilos: espada, mandoble, dobles, lanza, hacha o marcial
#   sh taller.sh taller <script> [...]        un script del taller, por ejemplo: taller mazmorra losas
#   sh taller.sh ciudad                       barrio nocturno y explanada de combate
#   sh taller.sh mundo [parte...]             mundo abierto de 4 × 4 km; partes: datos, texturas, modelos
#   sh taller.sh dragon [parte...]            La Senda del Dragón, ruta de 6 km; partes: datos, texturas, modelos
#   sh taller.sh capital [parte...]           la ciudad a la que lleva la senda, 5,5 km; partes: datos, texturas, modelos
#   sh taller.sh senda                        calzada y puerta del abismo
#   sh taller.sh ocaso                        coliseo circular de pruebas y copia para la web
#   sh taller.sh visor                        ve el resultado en Three.js
#   sh taller.sh jugar                        el combate, en http://127.0.0.1:5460/combate.html
cd "$(dirname "$0")" || exit 1; RAIZ=$PWD
BLENDER=${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}
export BLENDER_USER_RESOURCES="$RAIZ/blender/perfil" PYTHONDONTWRITEBYTECODE=1
orden=$1; [ $# -eq 0 ] || shift
en_blender() { # <script> [...]: sin ventana, y solo enseña el resumen o el fallo
  guion=$1; shift; registro=$(mktemp); "$BLENDER" -b --python-exit-code 1 -P "blender/scripts/$guion.py" -- "$@" > "$registro" 2>&1 || { grep '^ERROR ' "$registro" || tail -25 "$registro"; exit 1; }
  if [ "$guion" = ocaso ] || [ "$guion" = senda ] || [ "$guion" = ciudad ]; then node three/herramientas/plaza.mjs "$guion" || exit 1; fi
  grep -E '^(PERSONAJE|ARENA|ARMA|PIEZAS|FORMAS|  /)' "$registro"
}
case "$orden" in
  abrir) exec "$BLENDER" "$@";;
  personaje|arena|ocaso|senda|ciudad|mundo|dragon|capital|arma|armadura) en_blender "$orden" "$@";;
  maniquies) en_blender personaje maniqui_hombre --sexo hombre; en_blender personaje maniqui_mujer --sexo mujer --musculo .6 --peso .45; en_blender maniqui; node three/herramientas/piezas.mjs;;
  creador) [ $# -gt 0 ] || { cd three && exec npm run dev -- --open /creador.html; }; en_blender creador "$@"; case " $* " in *" --boceto "*) ;; *) node three/herramientas/personaje.mjs "$1" | tail -1;; esac;;
  movimientos) hecho=$(node three/herramientas/movimientos.mjs "$@") || exit 1; echo "$hecho"; en_blender movimientos "$(echo "$hecho" | tail -1 | sed 's/^ *//')";;
  taller) script=$1; shift; mkdir -p "salida/$script"; exec "$BLENDER" -b --python-exit-code 1 -P "blender/taller/$script.py" -- "$RAIZ/salida/$script" "$@";;
  visor) cd three && exec npm run dev -- --open /visor.html;;
  jugar) cd three && exec npm run dev -- --open /combate.html;;
  *) sed -n '2,20p' "$RAIZ/taller.sh"; exit 1;;
esac
