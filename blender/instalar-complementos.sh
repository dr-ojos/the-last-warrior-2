#!/bin/sh
# Vuelve a crear blender/perfil con los complementos del proyecto. Unos 65 MB, de extensions.blender.org y GitHub.
cd "$(dirname "$0")" || exit 1; export BLENDER_USER_RESOURCES="$PWD/perfil"; mkdir -p perfil
BLENDER=${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}
"$BLENDER" --online-mode --command extension install --sync --enable mpfb,modular_tree,antlandscape,landform_terrain_tools,Bagapie,archimesh,ivygen,looptools,bool_tool,cell_fracture,lod_gen,texel_density_checker,bulletproof_retarget 2>&1 | grep -E 'STATUS Inst|rror'
zip=$(mktemp -d)/exportador.zip
curl -fsSL -o "$zip" https://github.com/xavier150/Blender-For-UnrealEngine-Addons/releases/download/v4.4.9/unrealengine_assets_exporter_4.4.9-blender_5.0-5.3.zip &&
  "$BLENDER" --command extension install-file -r user_default --enable "$zip" 2>&1 | grep -E 'STATUS Inst|rror'
