"""Estatuas gigantes de La Senda del Dragón, talladas a partir de las armaduras del proyecto. Solo lee sus .blend.
Lo llama dragon.py cuando falta salida/entornos/dragon_estatuas.npz."""
import math, os, sys
import bpy, numpy as np
from mathutils import Matrix, Vector
RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def abre(nombre, clip=None, t=0):
    bpy.ops.wm.open_mainfile(filepath=f'{RAIZ}/salida/armaduras/{nombre}.blend'); rig = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
    for p in rig.animation_data.nla_tracks: p.mute = True
    rig.animation_data.action = None
    for b in rig.pose.bones: b.matrix_basis.identity(); b.constraints and [setattr(c, 'mute', True) for c in b.constraints]
    if clip: a = bpy.data.actions[clip]; rig.animation_data.action = a; rig.animation_data.action_slot = a.slots[0]; f = t * bpy.context.scene.render.fps; bpy.context.scene.frame_set(int(f), subframe=f % 1)
    bpy.context.view_layer.update(); return rig


def gira(rig, hueso, eje, grados):
    b = rig.pose.bones[hueso]; o = b.head.copy(); b.matrix = Matrix.Translation(o) @ Matrix.Rotation(math.radians(grados), 4, Vector(eje)) @ Matrix.Translation(-o) @ b.matrix; bpy.context.view_layer.update()


def apunta(rig, hueso, hijo, hacia):
    b, c = rig.pose.bones[hueso], rig.pose.bones[hijo]; o = b.head.copy(); q = (c.head - o).normalized().rotation_difference(Vector(hacia).normalized()); b.matrix = Matrix.Translation(o) @ q.to_matrix().to_4x4() @ Matrix.Translation(-o) @ b.matrix; bpy.context.view_layer.update()


def talla(rig, caras, sin=()):
    """Une todo lo que se ve, lo simplifica y lo devuelve en ejes de la pieza (y arriba, z al frente)."""
    dg = bpy.context.evaluated_depsgraph_get(); V, F = [], []; n = 0
    for o in list(bpy.data.objects):
        if o.type != 'MESH' or o.hide_render or o.name.startswith('Icos') or o.name in sin or o.parent != rig: continue
        e = o.evaluated_get(dg); m = e.to_mesh(); m.calc_loop_triangles(); v = np.empty(len(m.vertices) * 3); m.vertices.foreach_get('co', v); v = v.reshape(-1, 3) @ np.array(o.matrix_world)[:3, :3].T + np.array(o.matrix_world)[:3, 3]; t = np.empty(len(m.loop_triangles) * 3, int); m.loop_triangles.foreach_get('vertices', t); t = t.reshape(-1, 3); largo = np.max([np.linalg.norm(v[t[:, i]] - v[t[:, i - 1]], axis=1) for i in range(3)], axis=0); print('  / parte', o.name, len(t), round(float(largo.max()), 2)) if largo.max() > .16 else None; t = t[largo < .16]; V.append(v); F.append(t + n); n += len(v); e.to_mesh_clear()
    me = bpy.data.meshes.new('talla'); me.from_pydata(np.vstack(V).tolist(), [], np.vstack(F).tolist()); me.update(); ob = bpy.data.objects.new('talla', me); bpy.context.collection.objects.link(ob)
    w = ob.modifiers.new('w', 'WELD'); w.merge_threshold = .0015; d = ob.modifiers.new('d', 'DECIMATE'); d.ratio = min(1, caras / len(me.polygons)); d.use_collapse_triangulate = True
    for _ in range(5):
        k = len(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.polygons)
        if k < caras * 1.1: break
        d.ratio *= caras / k
    m = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); m.calc_loop_triangles(); v = np.empty(len(m.vertices) * 3); m.vertices.foreach_get('co', v); v = v.reshape(-1, 3); t = np.empty(len(m.loop_triangles) * 3, int); m.loop_triangles.foreach_get('vertices', t); t = t.reshape(-1, 3)
    v = v[:, [0, 2, 1]] * [1, 1, -1]; v[:, 1] -= np.percentile(v[:, 1], .05); c = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]); print('  / estatua', len(v), len(t), 'alto', v[:, 1].max(), 'manos', [tuple(round(x, 2) for x in rig.pose.bones[k].head) for k in ('hand_l', 'hand_r')]); return v.astype(np.float32), t.astype(np.int32)


def arrodillado():
    r = abre('kurogane'); X = (1, 0, 0)
    gira(r, 'pelvis', X, 8); apunta(r, 'thigh_l', 'calf_l', (.30, -.95, .02)); apunta(r, 'calf_l', 'foot_l', (.02, .02, -1)); apunta(r, 'thigh_r', 'calf_r', (-.16, -.12, -1)); apunta(r, 'calf_r', 'foot_r', (0, 1, .26)); gira(r, 'foot_r', X, 8); gira(r, 'ball_r', X, -70)
    gira(r, 'spine_01', X, 9); gira(r, 'spine_02', X, 9); gira(r, 'spine_03', X, 6); gira(r, 'neck_01', X, 14); gira(r, 'head', X, 16)
    apunta(r, 'upperarm_l', 'lowerarm_l', (.46, -.30, -.84)); apunta(r, 'lowerarm_l', 'hand_l', (-.30, -.86, -.34)); apunta(r, 'upperarm_r', 'lowerarm_r', (-.42, -.30, -.86)); apunta(r, 'lowerarm_r', 'hand_r', (.10, -.42, -.90))
    puno(r, 'l', 30); puno(r, 'r', 75); return talla(r, 80000)
def puno(r, s, g):
    for d in ('index', 'middle', 'ring', 'pinky'):
        for k in (1, 2, 3):
            b = r.pose.bones[f'{d}_0{k}_{s}']; b.rotation_mode = 'QUATERNION'; eje = 'X'; b.matrix_basis = b.matrix_basis @ Matrix.Rotation(math.radians(g * (.8 if k == 1 else 1)), 4, eje)
    bpy.context.view_layer.update()
def firme():
    r = abre('kurogane'); X = (1, 0, 0)
    for s, k in (('l', 1), ('r', -1)):
        apunta(r, f'thigh_{s}', f'calf_{s}', (k * .24, -.05, -1)); apunta(r, f'calf_{s}', f'foot_{s}', (k * .12, .05, -1)); apunta(r, f'upperarm_{s}', f'lowerarm_{s}', (k * .42, -.40, -.82)); apunta(r, f'lowerarm_{s}', f'hand_{s}', (-k * .66, -.72, .06)); puno(r, s, 62)
    gira(r, 'neck_01', X, 6); gira(r, 'head', X, 6); return talla(r, 40000)


if __name__ == '__main__':
    d = {}
    for n, f in (('coloso', arrodillado), ('nio', firme)): v, t = f(); d[n + '_v'], d[n + '_t'] = v, t
    np.savez_compressed(f'{RAIZ}/salida/entornos/dragon_estatuas.npz', **d); print('ARENA estatuas')
    if '--vista' in sys.argv:                                              # lámina rápida para revisarlas
        bpy.ops.wm.read_factory_settings(use_empty=True); e = bpy.context.scene
        for k, n in enumerate(('coloso', 'nio')):
            me = bpy.data.meshes.new(n); me.from_pydata((d[n + '_v'][:, [0, 2, 1]] * [1, -1, 1]).tolist(), [], d[n + '_t'].tolist()); me.shade_smooth(); me.set_sharp_from_angle(angle=.6); o = bpy.data.objects.new(n, me); o.location.x = k * 2.2; e.collection.objects.link(o); q = o.copy(); q.location = (4.4 + k * 2.2, 0, 0); q.rotation_euler.z = 1.3; e.collection.objects.link(q)
        e.render.engine = 'BLENDER_WORKBENCH'; e.display.shading.light = 'STUDIO'; e.display.shading.show_cavity = True; e.render.resolution_x, e.render.resolution_y = 2000, 560; c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); c.data.type = 'ORTHO'; c.data.ortho_scale = 8.4; c.location = (3.3, -20, 1.0); c.rotation_euler = (math.pi / 2, 0, 0); e.collection.objects.link(c); e.camera = c; e.render.filepath = sys.argv[-1]; bpy.ops.render.render(write_still=True)
