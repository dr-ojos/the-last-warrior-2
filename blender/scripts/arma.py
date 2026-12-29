"""Armas para los personajes: .glb para Three.js y .fbx para Unreal. Sin más, una katana.

  sh taller.sh arma katana                         hoja de 72 cm
  sh taller.sh arma nodachi --hoja .95 --curva .03
  sh taller.sh arma gemela --hoja .56 --curva .026   una de las dos hojas cortas del estilo de espadas dobles
  sh taller.sh arma lanza                          también hacha y mandoble: sus formas están en armas_formas.py

El origen está en el centro de la empuñadura. En Three.js la hoja sube por +Y y el filo mira a +Z.
"""
import argparse, math, os, sys
import bpy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from armas_formas import FORMAS, PUNO
RAIZ = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
p = argparse.ArgumentParser(prog='arma'); p.add_argument('nombre'); p.add_argument('--hoja', type=float, default=.72); p.add_argument('--curva', type=float, default=.019); p.add_argument('--forma', help='lanza, hacha, mandoble o katana; sin decirlo, la que se llame igual')
p.add_argument('--salida', default=os.path.join(RAIZ, 'salida', 'armas')); a = p.parse_args(sys.argv[sys.argv.index('--') + 1:]); os.makedirs(a.salida, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
def material(nombre, color, metal, aspereza):
    m = bpy.data.materials.new(nombre); m.use_nodes = True; b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value = (*color, 1); b.inputs['Metallic'].default_value = metal; b.inputs['Roughness'].default_value = aspereza; return m
MAT = [material('acero', (.50, .54, .60), .9, .28), material('filo', (.88, .92, .97), .9, .16), material('laton', (.42, .27, .10), .9, .4), material('cordon', (.022, .024, .034), 0, .85), material('piel_raya', (.62, .58, .48), 0, .8), material('madera', (.085, .026, .020), 0, .42)]
V, F, M = [], [], []
def tubo(anillos, mat, tapas=True):
    """Une anillos de puntos con el mismo número de lados. `mat` puede depender del lado."""
    b, n = len(V), len(anillos[0]); [V.extend(r) for r in anillos]
    for i in range(len(anillos) - 1):
        for j in range(n): F.append((b + i * n + j, b + i * n + (j + 1) % n, b + (i + 1) * n + (j + 1) % n, b + (i + 1) * n + j)); M.append(mat(j) if callable(mat) else mat)
    if tapas:
        F.append(tuple(b + j for j in reversed(range(n)))); M.append(mat(0) if callable(mat) else mat); e = b + (len(anillos) - 1) * n; F.append(tuple(e + j for j in range(n))); M.append(mat(0) if callable(mat) else mat)
def ovalo(z, rx, ry, n=14, y=0.): return [(rx * math.cos(math.tau * i / n), y + ry * math.sin(math.tau * i / n), z) for i in range(n)]
forma = FORMAS.get(a.forma or a.nombre)
if forma:                                                                   # la hoja se mide desde el puño derecho hasta la punta
    sube = PUNO.get(a.forma or a.nombre, 0); G = 0; a.hoja = forma(tubo, ovalo, a) + sube; V[:] = [(x, y, z + sube) for x, y, z in V]
else:
    G = .125                                                    # media empuñadura: el filo mira a -Y, que es +Z en Three.js
    # hoja: lomo, mesa, línea del temple y filo. Se curva hacia el lomo y acaba en punta
    anillos, N = [], 28
    for i in range(N + 1):
        s = i / N; z = G + .012 + s * a.hoja; w = .0155 * (1 - .22 * s); g = .0034 * (1 - .35 * s); c = a.curva * 4 * (s * s * .5 - s * .5) * -1; c = -c
        punta = max(0., (s - .94) / .06); y0 = c + w * (1 - 2. * punta ** 1.6 * .02); fil = c - w + 2 * w * punta ** 1.5 * .93
        y1 = min(c + w * .30, c + w); yt = fil + (c + w - fil) * .30; g *= 1 - .8 * punta
        anillos.append([(0, c + w, z), (-g, max(y1, fil + (c + w - fil) * .62), z), (-g * .72, yt, z), (0, fil, z), (g * .72, yt, z), (g, max(y1, fil + (c + w - fil) * .62), z)])
    tubo(anillos, lambda j: 1 if j in (2, 3) else 0)
    tubo([ovalo(G - .002, .0065, .019), ovalo(G + .026, .0055, .0175)], 2)                        # habaki
    tubo([ovalo(G - .009, .034, .037, 28), ovalo(G - .0065, .038, .041, 28), ovalo(G - .0035, .038, .041, 28), ovalo(G - .001, .034, .037, 28)], 2)     # guarda
    tubo([ovalo(G - .009 - .012 * k, .0145 - .001 * k, .0195 - .001 * k) for k in (0, 1)], 2)
    tubo([ovalo(z, .0118 - .0012 * math.cos(z * 11), .0162 - .0012 * math.cos(z * 11)) for z in [-G + .01 + k * (2 * G - .03) / 8 for k in range(9)]], 4)     # piel de raya
    tubo([ovalo(-G - .004, .0095, .014), ovalo(-G, .0135, .0185), ovalo(-G + .014, .0135, .0185)], 2)                        # remate
    for lado in (1, -1):                                       # dos cordones que se cruzan
        vueltas, pasos = 8, 8 * 16; tira = []
        for i in range(pasos + 1):
            t = lado * math.tau * vueltas / 2 * i / pasos; z = -G + .018 + (2 * G - .046) * i / pasos; r = 1.10 + .03 * math.cos(2 * t + (0 if lado > 0 else math.pi)); x, y = .0118 * r * math.cos(t), .0162 * r * math.sin(t)
            tira.append([(x * 1.0, y * 1.0, z - .0062), (x * 1.13, y * 1.13, z - .003), (x * 1.13, y * 1.13, z + .003), (x, y, z + .0062)])
        tubo(tira, 3, False)
m = bpy.data.meshes.new(a.nombre); m.from_pydata(V, [], F); [m.materials.append(x) for x in MAT if forma or x.name != 'madera']
for f, k in zip(m.polygons, M): f.material_index = k; f.use_smooth = k in (3, 4, 5) or bool(forma) and k == 2
m.update(); o = bpy.data.objects.new(a.nombre, m); bpy.context.collection.objects.link(o); bpy.context.view_layer.objects.active = o; o.select_set(True)
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode='OBJECT')
base = os.path.join(a.salida, a.nombre); bpy.ops.wm.save_as_mainfile(filepath=base + '.blend', compress=True)
bpy.ops.export_scene.gltf(filepath=base + '.glb', export_animations=False); bpy.ops.export_scene.fbx(filepath=base + '.fbx', object_types={'MESH'}, mesh_smooth_type='FACE', bake_anim=False, axis_forward='-Z', axis_up='Y')
print(f'ARMA {a.nombre}: {2 * G + a.hoja:.2f} m{" del puño a la punta" if forma else ""}, {sum(len(f.vertices) - 2 for f in m.polygons)} triángulos')
for x in ('blend', 'glb', 'fbx'): print(f'  {base}.{x}  {os.path.getsize(base + "." + x) / 1e3:.0f} KB')
