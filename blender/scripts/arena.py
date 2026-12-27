"""Arena de combate de prueba, hecha con las ruinas talladas del taller: .glb para Three.js y .fbx para Unreal.

  sh taller.sh arena coliseo                       doce columnas, 14 m de radio
  sh taller.sh arena pequena --radio 9 --columnas 8

Las piezas salen de taller/bosque_piezas.py. Cada una se talla una vez y se repite sin copiar su malla.
"""
import argparse, math, os, sys, time
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.normpath(os.path.join(AQUI, '..', '..')); sys.path.insert(0, os.path.join(AQUI, '..', 'taller'))
p = argparse.ArgumentParser(prog='arena'); p.add_argument('nombre'); p.add_argument('--radio', type=float, default=14.); p.add_argument('--columnas', type=int, default=12)
p.add_argument('--piezas', action='store_true', help='solo dice qué piezas hay'); p.add_argument('--salida', default=os.path.join(RAIZ, 'salida', 'entornos'))
a = p.parse_args(sys.argv[sys.argv.index('--') + 1:]); os.makedirs(a.salida, exist_ok=True); reloj = time.time()
import bpy, numpy as np
import bosque_piezas as taller
if a.piezas: print('PIEZAS', ' '.join(taller.PIECES)); raise SystemExit
PIEDRA = np.array([.30, .29, .28])

def tallar(nombre):
    v, n, ao, rgb, kind, uv, f = taller.bake(nombre)[0]; return nombre, v, n, ao, rgb, f
def malla(nombre, v, n, ao, rgb, f, mat):
    m = bpy.data.meshes.new(nombre); m.from_pydata(np.column_stack([v[:, 0], -v[:, 2], v[:, 1]]).tolist(), [], f.tolist()); m.update()
    for x in m.polygons: x.use_smooth = True
    m.normals_split_custom_set_from_vertices(np.column_stack([n[:, 0], -n[:, 2], n[:, 1]]).tolist())
    c = m.color_attributes.new('Color', 'FLOAT_COLOR', 'POINT'); c.data.foreach_set('color', np.column_stack([np.clip(PIEDRA * rgb * ao[:, None] ** 1.3, 0, 1), np.ones(len(v))]).astype(np.float32).ravel())
    m.color_attributes.active_color = c; m.color_attributes.render_color_index = 0; m.materials.append(mat); return m

talladas = [tallar(n) for n in ('columna', 'tambores', 'farol', 'estela') if n in taller.PIECES]
bpy.ops.wm.read_factory_settings(use_empty=True)
piedra = bpy.data.materials.new('piedra'); piedra.use_nodes = True; nt = piedra.node_tree; bs = next(x for x in nt.nodes if x.type == 'BSDF_PRINCIPLED'); bs.inputs['Roughness'].default_value = .92
at = nt.nodes.new('ShaderNodeVertexColor'); at.layer_name = 'Color'; nt.links.new(at.outputs['Color'], bs.inputs['Base Color'])
mallas = {t[0]: malla(*t, piedra) for t in talladas}
def poner(n, x, y, giro=0., escala=1.):
    o = bpy.data.objects.new(n, mallas[n]); o.location = (x, y, 0); o.rotation_euler[2] = giro; o.scale = (escala,) * 3; bpy.context.collection.objects.link(o)

# suelo: anillos de losas con juntas, inclinadas cada una a su manera
rng = np.random.default_rng(7); V, F, C = [], [], []; anillos = max(4, round(a.radio / 1.6)); paso = a.radio / anillos
for r in range(anillos):
    r0, r1 = r * paso, (r + 1) * paso; n = max(6, round(math.tau * (r0 + r1) / 2 / 1.9)); fase = rng.random()
    for i in range(n):
        h = .025 / max(r1, .5); t0, t1 = (math.tau * (i + fase) / n + h, math.tau * (i + 1 + fase) / n - h); alto = rng.uniform(-.018, .012); tono = rng.uniform(.75, 1.1); k = max(2, round((t1 - t0) * r1 / .8)); b = len(V)
        borde = [(r1 - .02, t) for t in np.linspace(t0, t1, k + 1)] + [(r0 + .02, t) for t in np.linspace(t1, t0, k + 1)]
        for z in (alto, -.35): V += [(q * math.cos(t), q * math.sin(t), z) for q, t in borde]; C += [(*(PIEDRA * tono * (1 if z == alto else .25)), 1)] * len(borde)
        m = len(borde); F.append(list(range(b, b + m))); F += [[b + j, b + m + j, b + m + (j + 1) % m, b + (j + 1) % m] for j in range(m)]
b = len(V); V += [(a.radio * 1.01 * math.cos(t), a.radio * 1.01 * math.sin(t), -.06) for t in np.linspace(0, math.tau, 96, endpoint=False)]; F.append(list(range(b, b + 96))); C += [(.035, .032, .03, 1)] * 96
s = bpy.data.meshes.new('suelo'); s.from_pydata(V, [], F); s.update(); c = s.color_attributes.new('Color', 'FLOAT_COLOR', 'POINT'); c.data.foreach_set('color', np.array(C, np.float32).ravel()); s.color_attributes.active_color = c; s.materials.append(piedra)
bpy.context.collection.objects.link(bpy.data.objects.new('suelo', s))

altas = [n for n in ('columna', 'tambores') if n in mallas]; bajas = [n for n in ('farol', 'estela') if n in mallas]
for i in range(a.columnas):
    t = math.tau * i / a.columnas
    if altas: poner(altas[1] if len(altas) > 1 and i % 4 == 2 else altas[0], math.cos(t) * a.radio * .93, math.sin(t) * a.radio * .93, rng.uniform(0, math.tau), rng.uniform(1.1, 1.35))
    if bajas and i % 3 == 0: u = t + math.pi / a.columnas; poner(bajas[(i // 3) % len(bajas)], math.cos(u) * a.radio * .93, math.sin(u) * a.radio * .93, u + math.pi / 2)

base = os.path.join(a.salida, a.nombre); bpy.ops.wm.save_as_mainfile(filepath=base + '.blend', compress=True)
bpy.ops.export_scene.gltf(filepath=base + '.glb', export_vertex_color='ACTIVE', export_animations=False)
bpy.ops.export_scene.fbx(filepath=base + '.fbx', object_types={'MESH'}, mesh_smooth_type='FACE', colors_type='LINEAR', bake_anim=False, axis_forward='-Z', axis_up='Y')
print(f'ARENA {a.nombre}: {len(bpy.data.objects)} objetos, {sum(sum(len(f.vertices) - 2 for f in o.data.polygons) for o in bpy.data.objects)} triángulos, {time.time() - reloj:.0f} s')
for x in ('blend', 'glb', 'fbx'): print(f'  {base}.{x}  {os.path.getsize(base + "." + x) / 1e6:.1f} MB')
