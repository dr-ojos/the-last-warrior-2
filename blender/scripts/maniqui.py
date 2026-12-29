"""El maniquí ajustable del creador de personajes: una sola malla que se vuelve hombre o mujer, fuerte o delgada, alta o baja.

  sh taller.sh maniquies              los dos maniquíes de prueba, este maniquí ajustable y las piezas de armadura para la web

Parte de salida/personajes/maniqui_hombre.blend, que tiene el cuerpo, los pesos y las animaciones del guerrero, y le añade
las formas de MPFB (CC0) como «shape keys». Las articulaciones de cada forma van en la propiedad «maniqui» del esqueleto.
La cuenta que mezcla las formas está en `mezcla` y se repite igual en three/src/creador/cuerpo.ts.
"""
import json, math, os, sys, time
import bpy, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from maniqui_base import *
from bl_ext.blender_org.mpfb.services.humanservice import HumanService
from bl_ext.blender_org.mpfb.services.targetservice import TargetService
import bl_ext.blender_org.mpfb as mpfb
reloj = time.time(); FORMAS_MPFB = os.path.join(os.path.dirname(mpfb.__file__), 'data', 'targets')
os.makedirs(SALIDA, exist_ok=True)

def limpia():
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    for m in list(bpy.data.meshes): bpy.data.meshes.remove(m)
    for m in list(bpy.data.armatures): bpy.data.armatures.remove(m)
def humano(sexo, musculo, peso, altura, edad, detalle=()):
    """Vértices y articulaciones de un cuerpo de MPFB, con las mismas opciones que personaje.py."""
    limpia(); o = HumanService.create_human(mask_helpers=True, macro_detail_dict=dict(gender=sexo, age=edad, muscle=musculo, weight=peso, proportions=1., height=altura, cupsize=.5, firmness=.7, race=dict(asian=.5, caucasian=.3, african=.2)))
    for f in detalle: TargetService.load_target(o, os.path.join(FORMAS_MPFB, f + '.target.gz'), weight=1.)
    TargetService.bake_targets(o); rig = HumanService.add_builtin_rig(o, 'game_engine')
    v = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get('co', v); M = rig.matrix_world
    return v.reshape(-1, 3), {b.name: np.array(M @ b.head_local) for b in rig.data.bones}

# --- todas las formas, con sus articulaciones
DEF = (1., POR_DEFECTO['musculo'], POR_DEFECTO['peso'], POR_DEFECTO['altura'], .5); base0, hueso0 = humano(*DEF); formas = {}
for s, S in ((1., 'hombre'), (0., 'mujer')):
    for m in (0, 1, 2):
        for p in (0, 1, 2): formas[f'{S}_m{m}_p{p}'] = humano(s, m / 2, p / 2, .5, .5)
    centro = formas[f'{S}_m1_p1']; resta = lambda x: (x[0] - centro[0], {n: x[1][n] - centro[1][n] for n in x[1]})
    formas[S + '_bajo'], formas[S + '_alto'] = resta(humano(s, .5, .5, 0., .5)), resta(humano(s, .5, .5, 1., .5)); formas[S + '_mayor'] = resta(humano(s, .5, .5, .5, 1.))
centro = formas['hombre_m1_p1']
for n, archivos in DETALLES.items():
    for signo, fin in (('menos', 'decr'), ('mas', 'incr')): x = humano(1., .5, .5, .5, .5, [f'{f}-{fin}' for f in archivos]); formas[f'{n}_{signo}'] = (x[0] - centro[0], {k: x[1][k] - centro[1][k] for k in x[1]})
print(f'FORMAS {len(formas)} en {time.time() - reloj:.0f} s')

# --- ¿acierta la mezcla? Se compara con cuerpos hechos enteros por MPFB, que no se usaron para calcularla
def mezclado(q):
    w, w0 = mezcla(q), mezcla(POR_DEFECTO); return base0 + sum((w.get(k, 0) - w0.get(k, 0)) * formas[k][0] for k in formas if w.get(k, 0) != w0.get(k, 0))
for q in (dict(sexo='hombre', musculo=.3, peso=.8, altura=.2), dict(sexo='mujer', musculo=.6, peso=.45, altura=.6), dict(sexo='mujer', musculo=.9, peso=.2, altura=.9), dict(sexo='hombre', musculo=1., peso=.9, altura=1., edad=.8)):
    r = {**POR_DEFECTO, **q}; real, _ = humano(float(r['sexo'] == 'hombre'), r['musculo'], r['peso'], r['altura'], r['edad']); d = np.linalg.norm(mezclado(r) - real, axis=1)[:CUERPO]; print(f'FORMAS   {q}: se aparta {d.mean() * 1000:.1f} mm de media y {d.max() * 1000:.1f} de máximo')

# --- a la malla de maniqui_hombre, que tiene unos vértices más en los cortes del traje de entrenamiento
bpy.ops.wm.open_mainfile(filepath=os.path.join(SALIDA, 'maniqui_hombre.blend'))
cuerpo, rig = bpy.data.objects['maniqui_hombre'], bpy.data.objects['maniqui_hombre_rig']; malla = cuerpo.data; V = np.empty(len(malla.vertices) * 3); malla.vertices.foreach_get('co', V); V = V.reshape(-1, 3)
assert np.abs(V[:CUERPO] - base0[:CUERPO]).max() < 1e-4, 'maniqui_hombre no es el cuerpo por defecto: genera los maniquíes otra vez'
orden = np.full((len(V), 2), 0); orden[:CUERPO] = np.arange(CUERPO)[:, None]; parte = np.zeros(len(V)); cerca = {}      # cada vértice nuevo está en una arista: entre a y b, a la parte t
for x in malla.edges:
    a, b = x.vertices
    if (a >= CUERPO) != (b >= CUERPO): n, v = max(a, b), min(a, b); cerca.setdefault(n, []).append(v)
for n in range(CUERPO, len(V)):
    mejor = (9., None)
    for i, a in enumerate(cerca.get(n, [])):
        for b in cerca[n][i + 1:]:
            d = V[b] - V[a]; t = float(np.clip((V[n] - V[a]) @ d / max(d @ d, 1e-12), 0, 1)); e = float(np.linalg.norm(V[a] + d * t - V[n])); mejor = min(mejor, (e, (a, b, t)), key=lambda z: z[0])
    assert mejor[0] < 5e-4, f'vértice {n} sin arista ({mejor[0]:.4f})'
    orden[n], parte[n] = mejor[1][:2], mejor[1][2]
lleva = lambda d: d[orden[:, 0]] * (1 - parte[:, None]) + d[orden[:, 1]] * parte[:, None]
malla.name = cuerpo.name = 'maniqui'; rig.name = 'maniqui_rig'; cuerpo.shape_key_add(name='Base', from_mix=False); huesos = {}
for n, (v, h) in formas.items():
    esquina = n in ESQUINAS; k = cuerpo.shape_key_add(name=n, from_mix=False); d = v - base0 if esquina else v; k.data.foreach_set('co', (V + lleva(d)).ravel()); k.value = 0
    huesos[n] = {b: [round(float(x), 5) for x in (h[b] - hueso0[b] if esquina else h[b])] for b in h if b != 'Root'}
rig['maniqui'] = json.dumps(dict(huesos=huesos, defecto=POR_DEFECTO, detalles=list(DETALLES)), separators=(',', ':'))
base = os.path.join(SALIDA, 'maniqui'); bpy.ops.object.select_all(action='DESELECT'); rig.select_set(True); cuerpo.select_set(True); bpy.context.view_layer.objects.active = rig; bpy.context.scene.frame_set(0)
bpy.ops.wm.save_as_mainfile(filepath=base + '.blend', compress=True)
bpy.ops.export_scene.gltf(filepath=base + '.glb', use_selection=True, export_animation_mode='NLA_TRACKS', export_force_sampling=False, export_def_bones=False, export_extras=True, export_morph_normal=False, export_try_sparse_sk=True, export_morph_animation=False)
bpy.ops.export_scene.fbx(filepath=base + '.fbx', use_selection=True, object_types={'ARMATURE', 'MESH'}, add_leaf_bones=False, mesh_smooth_type='FACE', bake_anim=True, bake_anim_use_all_actions=False, bake_anim_use_nla_strips=True, primary_bone_axis='Y', secondary_bone_axis='X', axis_forward='-Z', axis_up='Y')

# --- proporciones, con el brazo recto hacia abajo y sobre la estatura (docs/proporciones-humanas.md)
for q in PRUEBAS:
    r = {**POR_DEFECTO, **q}; w, w0 = mezcla(r), mezcla(POR_DEFECTO); H = {b: np.array(hueso0[b]) + sum((w.get(k, 0) - w0.get(k, 0)) * np.array(huesos[k][b]) for k in huesos) for b in hueso0 if b != 'Root'}
    print('FORMAS   ' + ' '.join(f'{k}={v}' for k, v in q.items()) + ' · ' + informe(mezclado(r)[:CUERPO], H, r['sexo']))
print(f'PERSONAJE maniqui: {len(formas)} formas, {len(malla.vertices)} vértices, {time.time() - reloj:.0f} s')
for x in ('blend', 'glb', 'fbx'): print(f'  {base}.{x}  {os.path.getsize(base + "." + x) / 1e6:.1f} MB')
