"""Compara un personaje con su lámina: la misma postura y la misma cámara, lado a lado.
Uso: Blender -b -P calco_vista.py -- <archivo.blend> <lamina.json> <salida.png> [frente|perfil|espalda|busto<grados>|34|cara|torso|piernas ...] [--luz plana|estudio|suave]"""
import json, math, os, sys
import bpy, numpy as np
from mathutils import Matrix, Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
import calco_lamina as cl
arg = sys.argv[sys.argv.index('--') + 1:]; luz = 'estudio'
if '--luz' in arg: i = arg.index('--luz'); luz = arg[i + 1]; del arg[i:i + 2]
blend, datos, salida, *vistas = arg; vistas = vistas or ['lamina']; bpy.ops.wm.open_mainfile(filepath=blend); rig = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); B = rig.data.bones
H = {b.name: np.array(b.head_local) for b in B}; L = cl.Lamina(datos, H, {b.name: b.parent.name if b.parent else None for b in B}); e = bpy.context.scene; rig.data.pose_position = 'POSE'
if rig.animation_data: rig.animation_data_clear()
for b in B:                                                # la postura de la lámina, hueso a hueso
    pb = rig.pose.bones[b.name]; pb.rotation_mode = 'QUATERNION'; M = lambda n: Matrix.Translation(Vector(L.P[n])) @ Matrix(L.R[n].tolist()).to_4x4() @ Matrix.Translation(-Vector(H[n])); m = M(b.name) @ b.matrix_local; p = b.parent
    pb.matrix_basis = ((M(p.name) @ p.matrix_local) @ (p.matrix_local.inverted() @ b.matrix_local)).inverted() @ m if p else b.matrix_local.inverted() @ m
arma = bpy.data.objects.get('arma')
_ar = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(blend))), 'armas', os.path.splitext(os.path.basename(blend))[0] + '_katana.glb')
if not arma and ('empunadura' in L.d or 'arma_matriz' in L.d) and os.path.exists(_ar):      # el personaje terminado lleva el arma en su propio archivo
    for g_ in bpy.data.node_groups:
        if g_.name == 'glTF Material Output': g_.name = 'salida_propia'      # el nuestro solo lleva la oclusión y el importador falla con él
    antes_ = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=_ar); n_ = [x for x in bpy.data.objects if x not in antes_]; arma = next((x for x in n_ if x.type == 'MESH'), None)
    if arma: m_ = arma.matrix_world.copy(); arma.parent = None; arma.data.transform(m_); arma.matrix_world = Matrix()
if arma and 'empunadura' in L.d:                           # el arma, por dos píxeles de la lámina: el centro del puño y la punta. Si la punta no cae en el eje: su (y, z) en el arma, y -1 si se ve la otra cara
    (gx, gy), (tx, ty), largo, *mas = L.d['empunadura']; vy, vz = mas[0] if mas else (0., 1.); be = math.atan2(vy, vz); cara = mas[1] if len(mas) > 1 else 1; m = L.lleva(L.R, L.P, 'hand_r', (H['middle_01_r'] + H['hand_r']) / 2); d0, d1 = L.rayo((gx, gy)), L.rayo((tx, ty)); g = L.ojo + d0 * ((m - L.ojo) @ d0); b_ = (g - L.ojo) @ d1; c_ = np.sum((g - L.ojo)**2) - largo**2; di = b_ * b_ - c_; p = L.ojo + d1 * (b_ - math.sqrt(max(di, 0)) * (1 if di > 0 else 0)); u_ = Vector(p - g).normalized(); x = Vector((0, cara, 0)); x = (x - u_ * x.dot(u_)).normalized(); w_ = u_.cross(x); z = u_ * math.cos(be) - w_ * math.sin(be); y = z.cross(x); arma.matrix_world = Matrix(((x.x, y.x, z.x, g[0]), (x.y, y.y, z.y, g[1]), (x.z, y.z, z.z, g[2]), (0, 0, 0, 1))); arma.hide_render = False; print('ARMA', [list(r) for r in arma.matrix_world], 'OJO', L.ojo.tolist())
if arma and 'arma_matriz' in L.d: arma.matrix_world = Matrix(L.d['arma_matriz']); arma.hide_render = False      # trazada sobre la propia lámina
w, h = L.d.get('medida', (941, 1672)); cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); e.collection.objects.link(cam); e.camera = cam; cd = cam.data; cd.sensor_fit = 'VERTICAL'; cd.sensor_height = 24; cd.lens = L.f * 24 / h; cd.clip_start = .05
e.render.engine = 'BLENDER_EEVEE' if 'BLENDER_EEVEE' in {i.identifier for i in e.render.bl_rna.properties['engine'].enum_items} else 'BLENDER_EEVEE_NEXT'; e.eevee.taa_render_samples = 40; e.view_settings.view_transform = 'Standard'; e.view_settings.look = 'None'
mu = bpy.data.worlds.new('m'); e.world = mu; mu.use_nodes = True; bg = next(n for n in mu.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (.86, .84, .84, 1); bg.inputs[1].default_value = 1. if luz == 'plana' else .62
def foco(p, en, f, t): l = bpy.data.lights.new('l', 'AREA'); l.energy = f; l.size = t; o = bpy.data.objects.new('l', l); e.collection.objects.link(o); o.location = p; o.rotation_euler = (Vector(en) - Vector(p)).to_track_quat('-Z', 'Y').to_euler()
if luz == 'suave':                                         # fondo claro, pero sin que lave los negros: la figura recibe menos cielo del que se ve
    nt = mu.node_tree; lp = nt.nodes.new('ShaderNodeLightPath'); mx = nt.nodes.new('ShaderNodeMix'); mx.inputs[2].default_value = .60; mx.inputs[3].default_value = 1.; nt.links.new(lp.outputs[0], mx.inputs[0]); nt.links.new(mx.outputs[0], bg.inputs[1]); foco((-1.0, -3.6, 2.6), (0, 0, 1.2), 95, 3.0); principal = e.collection.objects[-1]; foco((2.4, 1.2, 2.4), (0, 0, 1.2), 26, 1.8); foco((-2.2, 1.6, 2.0), (0, 0, 1.2), 18, 1.8)
if luz == 'estudio': foco((-1.8, -2.6, 3.0), (0, 0, 1.1), 95, 1.2); foco((2.4, 1.6, 2.2), (0, 0, 1.1), 90, .8); foco((-2.4, 1.8, 1.6), (0, 0, 1.), 60, .8)
C0 = L.P['spine_02']; fotos = []
def mira(ojo, en, foco_): cam.location = ojo; cam.rotation_euler = (Vector(en) - Vector(ojo)).to_track_quat('-Z', 'Y').to_euler(); cd.lens = foco_
RECORTE = dict(cara=(370, 180, 260, 260), torso=(290, 390, 380, 380), cadera=(320, 640, 360, 260), piernas=(330, 850, 400, 780), brazo=(225, 400, 240, 560), botas=(330, 1400, 510, 240))
RECORTE |= {k: tuple(v) for k, v in L.d.get('recortes', {}).items()}      # cada lámina puede traer los suyos
for v in vistas:
    W, Hh, k = w, h, 1.; cd.shift_x = cd.shift_y = 0
    if v == 'lamina' or v in RECORTE: cam.location = L.ojo; cam.rotation_euler = (math.pi / 2 + L.inc, 0, 0); cd.lens = L.f * 24 / h; cd.shift_x = (w / 2 - L.cx) / h; cd.shift_y = -(h / 2 - L.cy) / h
    else:
        g = dict(frente=0, perfil=90, espalda=180, tres=-45, atras=145).get(v.removesuffix('_plano'), 0); r = math.radians(g); k_, zc_ = L.d.get('encuadre', (1., .90)); mira((C0[0] + 4.6 * k_ * math.sin(r), -4.6 * k_ * math.cos(r), 1.25 * zc_ / .90), (C0[0], 0, zc_), 56)
        if v.endswith('_plano'): cd.type = 'ORTHO'; cd.ortho_scale = 2.1; cam.location = (4 * math.sin(r), -4 * math.cos(r), .98); cam.rotation_euler = (math.pi / 2, 0, r)      # sin perspectiva, como las vistas pequeñas de una lámina de personaje
    if luz == 'suave':                                        # cada dibujo de la lámina está iluminado de frente: el foco principal gira con la cámara
        r = math.radians(dict(perfil=90, espalda=180).get(v.removesuffix('_plano'), 0)); p_ = (-1.0 * math.cos(r) + 3.6 * math.sin(r), -1.0 * math.sin(r) - 3.6 * math.cos(r), 2.6); principal.location = p_; principal.rotation_euler = (Vector((0, 0, 1.2)) - Vector(p_)).to_track_quat('-Z', 'Y').to_euler()
    if v.startswith('busto'):                                 # la cabeza de cerca, girando alrededor: busto-90, busto180...
        r = math.radians(float(v[5:] or 0)); c_ = L.P['head']; W = Hh = 900; mira((c_[0] + 1.9 * math.sin(r), c_[1] - 1.9 * math.cos(r), c_[2] + .12), (c_[0], c_[1], c_[2] + .05), 125)
    if v in RECORTE: x, y, cw, ch = RECORTE[v]; k = 1000 / max(cw, ch); e.render.use_border = e.render.use_crop_to_border = True; e.render.border_min_x, e.render.border_max_x, e.render.border_min_y, e.render.border_max_y = x / w, (x + cw) / w, 1 - (y + ch) / h, 1 - y / h
    else: e.render.use_border = False
    e.render.resolution_x, e.render.resolution_y = W, Hh; e.render.resolution_percentage = int(100 * k * (1. if v in RECORTE else 1)); e.render.filepath = f'{salida[:-4]}_{v}.png'; bpy.ops.render.render(write_still=True); fotos.append((v, e.render.filepath))
print('VISTAS', [f for _, f in fotos])
