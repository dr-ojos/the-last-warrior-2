#!/bin/sh
# Todo lo de Blender, con los complementos de este proyecto y sin tocar tu Blender de siempre.
#   sh taller.sh abrir [archivo.blend]        abre Blender con los complementos
#   sh taller.sh personaje <nombre> [...]     cuerpo, esqueleto y animaciones (blender/scripts/personaje.py)
#   sh taller.sh arena <nombre> [...]         arena de combate (blender/scripts/arena.py)
#   sh taller.sh arma <nombre> [...]          katana (blender/scripts/arma.py)
#   sh taller.sh armadura <nombre> [...]      armadura a medida del cuerpo; --diseno ronin, shinobi o kitsune (blender/scripts/armadura.py)
#   sh taller.sh taller <script> [...]        un script del taller, por ejemplo: taller mazmorra losas
#   sh taller.sh senda                        calzada y puerta del abismo
#   sh taller.sh ocaso                        coliseo circular de pruebas y copia para la web
#   sh taller.sh visor                        ve el resultado en Three.js
#   sh taller.sh jugar                        el combate, en http://127.0.0.1:5460/combate.html
cd "$(dirname "$0")" || exit 1; RAIZ=$PWD
BLENDER=${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}
export BLENDER_USER_RESOURCES="$RAIZ/blender/perfil" PYTHONDONTWRITEBYTECODE=1
orden=$1; [ $# -eq 0 ] || shift
case "$orden" in
  abrir) exec "$BLENDER" "$@";;
  personaje|arena|ocaso|senda|arma|armadura) registro=$(mktemp); "$BLENDER" -b --python-exit-code 1 -P "blender/scripts/$orden.py" -- "$@" > "$registro" 2>&1 || { tail -25 "$registro"; exit 1; }
    if [ "$orden" = ocaso ] || [ "$orden" = senda ]; then node three/herramientas/plaza.mjs "$orden" || exit 1; fi
    grep -E '^(PERSONAJE|ARENA|ARMA|PIEZAS|FORMAS|  /)' "$registro";;
  taller) script=$1; shift; mkdir -p "salida/$script"; exec "$BLENDER" -b --python-exit-code 1 -P "blender/taller/$script.py" -- "$RAIZ/salida/$script" "$@";;
  visor) cd three && exec npm run dev;;
  jugar) cd three && exec npm run dev -- --open /combate.html;;
  *) sed -n '2,12p' "$RAIZ/taller.sh"; exit 1;;
esac
