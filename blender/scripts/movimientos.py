# Pasa a .fbx los movimientos de un estilo de combate, para Unreal. Lo llama «sh taller.sh movimientos <nombre> [estilo]» después de three/herramientas/movimientos.mjs.
#   argumentos: <archivo.glb> [...]   ->   el mismo nombre con .fbx, una toma por animación, a 60 fotogramas por segundo y con los huesos del maniquí de Unreal
import os, sys, time
import bpy

for origen in sys.argv[sys.argv.index('--') + 1:]:
    reloj = time.time(); origen = os.path.abspath(origen); base = os.path.splitext(origen)[0]
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.render.fps = 60; bpy.context.scene.render.fps_base = 1      # antes de importar: los fotogramas salen de aquí
    bpy.ops.import_scene.gltf(filepath=origen)
    rig = next((o for o in bpy.data.objects if o.type == 'ARMATURE'), None)
    if not rig: sys.exit(f'ERROR {origen}: no trae esqueleto')
    d = rig.animation_data; d.action = None; tomas = []
    for pista in d.nla_tracks:
        pista.mute = False; pista.is_solo = False
        for tira in pista.strips: tira.mute = False; tira.name = pista.name; tomas.append((tira.name, tira.frame_end - tira.frame_start))
    if not tomas: sys.exit(f'ERROR {origen}: no trae animaciones')
    sc = bpy.context.scene; sc.frame_start = 0; sc.frame_end = int(max(n for _, n in tomas)) + 1
    for o in bpy.data.objects: o.select_set(o is rig or o.parent is rig)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.export_scene.fbx(filepath=base + '.fbx', use_selection=True, object_types={'ARMATURE', 'MESH'}, add_leaf_bones=False, bake_anim=True, bake_anim_use_all_actions=False, bake_anim_use_nla_strips=True, bake_anim_force_startend_keying=True, primary_bone_axis='Y', secondary_bone_axis='X', axis_forward='-Z', axis_up='Y')
    print(f'PERSONAJE {os.path.basename(base)}: {len(tomas)} tomas y {len(rig.data.bones)} huesos, {time.time() - reloj:.0f} s'); print(f'  {base}.fbx  {os.path.getsize(base + ".fbx") / 1e6:.1f} MB')
