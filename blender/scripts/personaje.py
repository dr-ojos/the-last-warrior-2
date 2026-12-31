"""Cuerpo humano con esqueleto y animaciones, listo para Three.js (.glb) y Unreal (.fbx).

  sh taller.sh personaje guerrero                          hombre, complexión de luchador
  sh taller.sh personaje guerrera --sexo mujer             otro cuerpo
  sh taller.sh personaje mole --musculo 1 --peso .8 --altura .8
  sh taller.sh personaje guerrero --clips todos            las 84 animaciones en lugar de la selección de combate
  sh taller.sh personaje espadachina --sexo mujer --medidas recursos/laminas/kira.json   con las proporciones de una lámina (medidas.py)

El cuerpo sale de MPFB (mallas CC0) y lleva su esqueleto «game_engine», con los nombres de hueso del maniquí de Unreal.
Las animaciones son de Quaternius (CC0) y usan esos mismos nombres. movimiento.py las pasa de un cuerpo al otro. Es la base que se viste y se esculpe, no un diseño.
"""
import argparse, os, sys, time
import bmesh, bpy, numpy as np
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import movimiento as mv
from bl_ext.blender_org.mpfb.services.humanservice import HumanService
from bl_ext.blender_org.mpfb.services.targetservice import TargetService

RAIZ = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
COMBATE = '''Idle_Loop Sword_Idle Walk_Loop Jog_Fwd_Loop Sprint_Loop Roll Sword_Regular_A Sword_Regular_B Sword_Regular_C
Sword_Regular_A_Rec Sword_Regular_B_Rec Sword_Regular_Combo Sword_Heavy_Combo Sword_Dash Sword_Block Shield_Dash Punch_Jab Punch_Cross Melee_Hook Spell_Simple_Shoot
NinjaJump_Start NinjaJump_Idle_Loop NinjaJump_Land Hit_Chest Hit_Head Hit_Knockback Death01
Sword_Attack LayToIdle Idle_Shield_Break Melee_Hook_Rec Slide_Start Slide_Exit'''.split()

p = argparse.ArgumentParser(prog='personaje')
p.add_argument('nombre'); p.add_argument('--sexo', choices=('hombre', 'mujer'), default='hombre')
p.add_argument('--musculo', type=float, default=.85); p.add_argument('--peso', type=float, default=.5)
p.add_argument('--altura', type=float, default=.6); p.add_argument('--edad', type=float, default=.5)
p.add_argument('--medidas', help='proporciones tomadas de una lámina'); p.add_argument('--pecho', type=float, default=.5); p.add_argument('--clips', nargs='*', default=COMBATE); p.add_argument('--salida', default=os.path.join(RAIZ, 'salida', 'personajes'))
a = p.parse_args(sys.argv[sys.argv.index('--') + 1:]); os.makedirs(a.salida, exist_ok=True); reloj = time.time()

for o in list(bpy.data.objects): bpy.data.objects.remove(o)

# --- cuerpo y esqueleto
cuerpo = HumanService.create_human(mask_helpers=True, macro_detail_dict=dict(
    gender=1. if a.sexo == 'hombre' else 0., age=a.edad, muscle=a.musculo, weight=a.peso, proportions=1., height=a.altura,
    cupsize=a.pecho, firmness=.7 if a.pecho == .5 else 1., race=dict(asian=.5, caucasian=.3, african=.2)))
TargetService.bake_targets(cuerpo)
rig = HumanService.add_builtin_rig(cuerpo, 'game_engine'); cuerpo.name = a.nombre; rig.name = a.nombre + '_rig'
bpy.context.view_layer.objects.active = cuerpo
for m in list(cuerpo.modifiers):                      # quita la geometría auxiliar de MPFB
    if m.type == 'MASK': bpy.ops.object.modifier_apply(modifier=m.name)
huesos = {b.name for b in rig.data.bones}
for g in list(cuerpo.vertex_groups):
    if g.name not in huesos: cuerpo.vertex_groups.remove(g)
if a.medidas: import medidas; medidas.aplica(cuerpo, rig, a.medidas)

# --- dos materiales provisionales: piel y malla de entrenamiento
def material(nombre, color, aspereza):
    m = bpy.data.materials.new(nombre); m.use_nodes = True; b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value = (*color, 1); b.inputs['Roughness'].default_value = aspereza; m.diffuse_color = (*color, 1); return m
cuerpo.data.materials.clear(); cuerpo.data.materials.append(material('piel', (.42, .27, .20), .6)); cuerpo.data.materials.append(material('malla', (.025, .03, .045), .75))

# --- huesos de torsión, con los nombres del maniquí de Unreal
bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode='EDIT'); eb = rig.data.edit_bones
for n, (h, ref, parte) in mv.TORSION.items():
    b = eb[h]; fin = eb[{'upperarm': 'lowerarm', 'thigh': 'calf', 'lowerarm': 'hand', 'calf': 'foot'}[h[:-2]] + h[-2:]].head; t = eb.new(n); d = fin - b.head
    t.head = b.head + d * parte * .92; t.tail = t.head + d.normalized() * .05; t.roll = b.roll; t.parent = b; t.use_deform = True
bpy.ops.object.mode_set(mode='OBJECT')
def V3(v): return np.array(v, float)
def reposo(arm):
    m = {b.name.lower(): (arm.matrix_world @ b.matrix_local, b.parent.name.lower() if b.parent else None) for b in arm.data.bones}
    return mv.Reposo({n: V3(x.translation) for n, (x, _) in m.items()}, {n: V3(x.to_quaternion()) for n, (x, _) in m.items()}, {n: q for n, (_, q) in m.items()})
destino = reposo(rig); hueso = {b.name.lower(): b.name for b in rig.data.bones}

# --- la malla de entrenamiento se corta recta, en cuello, brazo y muslo
bm = bmesh.new(); bm.from_mesh(cuerpo.data); capa = bm.verts.layers.deform.verify(); nom = [g.name for g in cuerpo.vertex_groups]
def manda(v): d = v[capa]; return nom[max(d.keys(), key=lambda k: d[k])] if d.keys() else ''
cortes = [(('neck_01', 'head', 'spine_03', 'clavicle_l', 'clavicle_r'), destino.pos['neck_01'] + [0, 0, -.004], np.array([0, -.42, 1.]))]
for l in 'lr':
    for h, k, f in ((f'upperarm_{l}', f'lowerarm_{l}', .60), (f'thigh_{l}', f'calf_{l}', .80)): d = destino.pos[k] - destino.pos[h]; cortes.append(((h, k), destino.pos[h] + d * f, d))
fuera = set()
for donde, punto, normal in cortes:
    zona = [f for f in bm.faces if any(manda(v) in donde for v in f.verts)]; geo = list({e for f in zona for e in (*f.verts, *f.edges)}) + zona
    bmesh.ops.bisect_plane(bm, geom=geo, plane_co=Vector(punto), plane_no=Vector(normal), dist=1e-4)
for f in bm.faces:
    m = [manda(v) for v in f.verts]; c = V3(f.calc_center_median()); n = max(set(m), key=m.count); piel = n.startswith(('head', 'hand', 'foot', 'ball', 'lowerarm', 'calf') + mv.DEDOS)
    for donde, punto, normal in cortes:
        if n in donde: piel = (c - punto) @ normal > 0
    f.material_index = int(not piel); f.smooth = True
bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4]); bm.to_mesh(cuerpo.data); bm.free(); cuerpo.data.update()

# --- pesos: suaves donde dobla, y repartidos entre los huesos de torsión
for n in mv.TORSION: cuerpo.vertex_groups.new(name=n)
nom = [g.name for g in cuerpo.vertex_groups]; W = np.zeros((len(cuerpo.data.vertices), len(nom))); P = np.array([v.co for v in cuerpo.data.vertices])
for v in cuerpo.data.vertices:
    for g in v.groups: W[v.index, g.group] = g.weight
W = mv.pesos(P, [tuple(f.vertices) for f in cuerpo.data.polygons], W, nom, destino)
for g in cuerpo.vertex_groups: g.remove(range(len(P)))
for i, j in np.argwhere(W > 0): cuerpo.vertex_groups[int(j)].add([int(i)], float(W[i, j]), 'REPLACE')
suela = {}
for l in 'lr':
    for h in (f'foot_{l}', f'ball_{l}'): q = P[(W[:, nom.index(h)] > .5) & (P[:, 2] < .022)]; suela[h] = [q[k] for k in {int(np.argmin(q[:, 1])), int(np.argmax(q[:, 1])), int(np.argmin(q[:, 0])), int(np.argmax(q[:, 0])), int(np.argmin(q[:, 2]))}]

# --- animaciones, a su velocidad real: las originales van a 30 fotogramas por segundo y salen a 60
escena = bpy.context.scene; escena.render.fps = 30; fuentes = {}
for archivo in ('UAL1_Standard.glb', 'UAL2_Standard.glb'):
    antes, viejas = set(bpy.data.objects), set(bpy.data.actions)
    bpy.ops.import_scene.gltf(filepath=os.path.join(RAIZ, 'recursos', 'animaciones', archivo)); nuevos = set(bpy.data.objects) - antes
    arm = next(o for o in nuevos if o.type == 'ARMATURE')
    for t in arm.animation_data.nla_tracks: t.mute = True
    for act in set(bpy.data.actions) - viejas: fuentes.setdefault(act.name.split('.')[0], (arm, act))
quiero = [c for c in fuentes if 'TPose' not in c] if a.clips == ['todos'] else a.clips
falta = [c for c in quiero if c not in fuentes]
if falta: raise SystemExit('No existen estas animaciones: ' + ', '.join(falta) + '\nHay: ' + ', '.join(sorted(fuentes)))
def lee(clip):
    arm, act = fuentes[clip]; arm.animation_data.action = act
    if act.slots: arm.animation_data.action_slot = act.slots[0]
    ini, fin = (round(x) for x in act.frame_range); g = {b.name.lower(): [] for b in arm.pose.bones}; cad = []
    for f in range(ini, fin + 1):
        escena.frame_set(f)
        for b in arm.pose.bones: g[b.name.lower()].append((arm.matrix_world @ b.matrix).to_quaternion())
        cad.append((arm.matrix_world @ arm.pose.bones['pelvis'].matrix).translation[:])
    return {n: mv.continuo(np.array(q, float)) for n, q in g.items()}, np.array(cad, float)
leidas = {c: lee(c) for c in quiero}; org = reposo(fuentes[quiero[0]][0]); fijo = mv.alineacion(org, destino, mv.bisagras(org, [g for g, _ in leidas.values()]))
alto = destino.pos['thigh_l'][2] / org.pos['thigh_l'][2]; escena.render.fps = 60
for b in rig.pose.bones: b.rotation_mode = 'QUATERNION'
rig.animation_data_create(); hechas = []
for clip in quiero:
    g0, c0 = leidas[clip]; g0 = {n: mv.doble(q, True) for n, q in g0.items()}; c0 = mv.doble(c0, False); F = len(c0); giro = {}
    for n in destino.orden:
        if n in g0: giro[n] = mv.qmul(g0[n], mv.qmul(mv.qinv(org.giro[n]), mv.qmul(fijo[n], destino.giro[n])))
        elif n not in mv.TORSION: a_ = destino.padre[n]; giro[n] = np.broadcast_to(destino.giro[n], (F, 4)) if a_ is None else mv.qmul(giro[a_], mv.qmul(mv.qinv(destino.giro[a_]), destino.giro[n]))
    cadera = destino.pos['pelvis'] + (c0 - org.pos['pelvis']) * alto; mv.dobla(destino, giro); mv.asienta(destino, giro, cadera, suela, 60); mv.reparte(destino, giro)
    nueva = bpy.data.actions.new(clip); nueva.name = clip; nueva.use_fake_user = True; rig.animation_data.action = nueva
    def curva(ruta, i, valores, grupo):
        fc = nueva.fcurve_ensure_for_datablock(rig, ruta, index=i, group_name=grupo); quieto = np.ptp(valores) < 1e-5; v = valores[:1] if quieto else valores
        fc.keyframe_points.add(len(v)); fc.keyframe_points.foreach_set('co', np.column_stack([np.arange(len(v)), v]).ravel()); fc.keyframe_points.foreach_set('interpolation', [1] * len(v)); fc.update()
    for n in destino.orden:
        a_ = destino.padre[n]; base = destino.giro[n] if a_ is None else mv.qmul(giro[a_], mv.qmul(mv.qinv(destino.giro[a_]), destino.giro[n])); local = mv.continuo(mv.unidad(mv.qmul(mv.qinv(base), giro[n])))
        for i in range(4): curva(f'pose.bones["{hueso[n]}"].rotation_quaternion', i, local[:, i], hueso[n])
    d = mv.qrot(mv.qinv(destino.giro['pelvis']), cadera - destino.pos['pelvis'])
    for i in range(3): curva('pose.bones["pelvis"].location', i, d[:, i], 'pelvis')
    hechas.append((clip, F))
rig.animation_data.action = None
for b in rig.pose.bones: b.rotation_quaternion = (1, 0, 0, 0); b.location = (0, 0, 0)
for o in list(bpy.data.objects):
    if o not in (rig, cuerpo): bpy.data.objects.remove(o)
for arm, act in set(fuentes.values()): bpy.data.actions.remove(act)
for clip, n in hechas: bpy.data.actions[clip if clip in bpy.data.actions else clip + '.001'].name = clip
for clip, n in hechas:
    t = rig.animation_data.nla_tracks.new(); t.name = clip; s = t.strips.new(clip, 0, bpy.data.actions[clip]); t.mute = False

# --- archivos
bpy.ops.object.select_all(action='DESELECT'); rig.select_set(True); cuerpo.select_set(True); bpy.context.view_layer.objects.active = rig
escena.frame_set(0); base = os.path.join(a.salida, a.nombre)
bpy.ops.wm.save_as_mainfile(filepath=base + '.blend', compress=True)
bpy.ops.export_scene.gltf(filepath=base + '.glb', use_selection=True, export_animation_mode='NLA_TRACKS', export_force_sampling=False, export_def_bones=False)
bpy.ops.export_scene.fbx(filepath=base + '.fbx', use_selection=True, object_types={'ARMATURE', 'MESH'}, add_leaf_bones=False, mesh_smooth_type='FACE',
    bake_anim=True, bake_anim_use_all_actions=False, bake_anim_use_nla_strips=True, primary_bone_axis='Y', secondary_bone_axis='X', axis_forward='-Z', axis_up='Y')
tri = sum(len(f.vertices) - 2 for f in cuerpo.data.polygons); alto = max((cuerpo.matrix_world @ v.co).z for v in cuerpo.data.vertices)
print(f'PERSONAJE {a.nombre}: {alto:.2f} m, {tri} triángulos, {len(rig.data.bones)} huesos, {len(hechas)} animaciones, {time.time() - reloj:.0f} s')
for x in ('blend', 'glb', 'fbx'): print(f'  {base}.{x}  {os.path.getsize(base + "." + x) / 1e6:.1f} MB')
