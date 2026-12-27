"""Solids for the bosses: clay or tubes under a painted material, baked onto a light mesh.

`fire` saves <name>.glb and its two pictures: the colour and the relief in the axes of the piece, with +y up and +z
towards the viewer. forge() in src/armour-kit.ts loads them as a solid surface and a shape.
"""
from clay import *
from kit import painted
import kit

def body(mesh, name, mat):
    """A clay skin that wears a painted material."""
    o = to_blender(name, mesh.v, mesh.q); a = o.data.attributes.new('tone', 'FLOAT', 'POINT')
    a.data.foreach_set('value', np.broadcast_to(getattr(mesh, 'tone', .5), (len(mesh.v),)).astype(np.float32).copy())
    o.data.normals_split_custom_set_from_vertices(mesh.n.tolist()); o.data.materials.append(mat); return o

def fire(out, name, parts, size=1024, reach=.05):
    """`parts` is a list of (object, triangles). Every one is thinned on its own, so small pieces keep their shape."""
    clock = time.time(); s = bpy.context.scene; s.cycles.device = 'CPU'; low = []
    for o, tris in parts:
        d = o.copy(); d.data = o.data.copy(); bpy.context.collection.objects.link(d); bpy.ops.object.select_all(action='DESELECT'); d.select_set(True); bpy.context.view_layer.objects.active = d
        n = sum(len(p.vertices) - 2 for p in d.data.polygons)
        if n > tris: m = d.modifiers.new('few', 'DECIMATE'); m.ratio = tris / n; m.use_collapse_triangulate = True; bpy.ops.object.modifier_apply(modifier=m.name)
        low.append(d)
    bpy.ops.object.select_all(action='DESELECT')
    for d in low: d.select_set(True)
    bpy.context.view_layer.objects.active = low[0]
    if len(low) > 1: bpy.ops.object.join()
    lo = bpy.context.object; m = lo.data; m.materials.clear(); m.normals_split_custom_set_from_vertices([(0, 0, 0)] * len(m.vertices))
    for a in list(m.attributes):
        if a.name == 'tone': m.attributes.remove(a)
    while m.uv_layers: m.uv_layers.remove(m.uv_layers[0])
    m.uv_layers.new(name='uv'); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=.004, area_weight=.3, correct_aspect=True, scale_to_bounds=False); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(margin=.004, rotate=True); bpy.ops.object.mode_set(mode='OBJECT')
    mat = bpy.data.materials.new('lo'); mat.use_nodes = True; m.materials.append(mat); node = mat.node_tree.nodes.new('ShaderNodeTexImage'); mat.node_tree.nodes.active = node
    bpy.ops.object.select_all(action='DESELECT')
    for o, _ in parts: o.select_set(True)
    lo.select_set(True); bpy.context.view_layer.objects.active = lo
    b = s.render.bake; b.use_selected_to_active = True; b.cage_extrusion = reach; b.max_ray_distance = reach * 2.5; b.margin = 6; b.margin_type = 'EXTEND'
    s.world = s.world or bpy.data.worlds.new('w'); s.world.light_settings.distance = .45
    for kind, value in (('color', 0), ('normal', 1)):
        for x in bpy.data.materials:
            if x.use_nodes and 'swap' in x.node_tree.nodes: x.node_tree.nodes['swap'].inputs[0].default_value = value
        im = bpy.data.images.new(kind, size, size, float_buffer=True, is_data=True); im.colorspace_settings.name = 'Non-Color'; node.image = im; s.cycles.samples = 8 if value else 24
        bpy.ops.object.bake(type='EMIT'); a = np.empty(size * size * 4, np.float32); im.pixels.foreach_get(a); a = np.clip(a.reshape(size, size, 4)[..., :3], 0, 1)
        if not value: a = np.where(a <= .0031308, a * 12.92, 1.055 * np.maximum(a, 1e-8) ** (1 / 2.4) - .055)
        picture(f'{out}/{name}-{kind}.webp', a, 86 if value else 84)
    m.materials.clear(); bpy.ops.object.select_all(action='DESELECT'); lo.select_set(True)
    bpy.ops.export_scene.gltf(filepath=f'{out}/{name}.glb', use_selection=True, export_yup=False, export_materials='NONE', export_animations=False)
    print('TRIANGLES', name, sum(len(p.vertices) - 2 for p in m.polygons), round(time.time() - clock, 1), 's', flush=True)

def peek(path, objects, views=((0, .05), (.7, .15), (2.6, .5)), span=None, size=(1500, 560)):
    """The painted solids from several sides, before they are baked."""
    from mathutils import Matrix, Vector
    s = bpy.context.scene; s.cycles.device = 'GPU'; pts = np.concatenate([np.array([o.matrix_world @ Vector(c) for c in o.bound_box]) for o in objects]); c = (pts.min(0) + pts.max(0)) / 2; span = span or float((pts.max(0) - pts.min(0)).max()) * 1.1; n = len(views)
    for o in objects:
        for i, (yaw, pitch) in enumerate(views):
            R = turn(pitch) @ turn(0, -yaw); m = np.eye(4); m[:3, :3] = R; m[:3, 3] = A((i - (n - 1) / 2) * span, 0, 0) - R @ A(c); d = o.copy(); bpy.context.collection.objects.link(d); d.matrix_world = Matrix(m.tolist())
        o.hide_render = True
    cam = bpy.data.objects.new('eye', bpy.data.cameras.new('eye')); bpy.context.collection.objects.link(cam); cam.data.type = 'ORTHO'; cam.data.ortho_scale = max(n * span, span * size[0] / size[1]); cam.location = (0, 0, 20); s.camera = cam
    r = s.render; r.resolution_x, r.resolution_y = size; r.image_settings.file_format = 'PNG'; s.cycles.samples = 24; s.cycles.max_bounces = 0; s.view_settings.view_transform = 'Standard'; s.world = bpy.data.worlds.new('w'); s.world.use_nodes = True; s.world.node_tree.nodes['Background'].inputs[0].default_value = (.25, .28, .35, 1); r.filepath = path; bpy.ops.render.render(write_still=True)
