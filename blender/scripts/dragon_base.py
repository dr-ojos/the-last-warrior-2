"""Escritura de los datos y modelos de La Senda del Dragón. Son las funciones de mundo.py, que no se puede importar porque trabaja al cargarse."""
import gzip, math, os, tempfile, time
import bpy
import numpy as np
from mundo_base import *
from mundo_flora import HOJAS
from mundo_kit import CAPA
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.dirname(os.path.dirname(AQUI)); WEB, SALIDA = f'{RAIZ}/three/public/dragon', f'{RAIZ}/salida/entornos'
PRIMERA_HOJA, PRIMER_SUELO = 18, 18 + len(HOJAS); CAPAS_WEB = PRIMER_SUELO + 8; LADO_CAPA = 512; NOMBRE, CENTRO = 'dragon', (1290, 1180)      # otro escenario puede cambiar estos valores (capital.py)
t0 = time.time(); dice = lambda *a: print('  /', *a, f'{time.time() - t0:.0f} s', flush=True); os.makedirs(WEB, exist_ok=True); os.makedirs(SALIDA, exist_ok=True)


def guarda(nombre, datos):
    b = gzip.compress(datos if isinstance(datos, bytes) else np.ascontiguousarray(datos).tobytes(), 7, mtime=0)
    with open(f'{WEB}/{nombre}.bin', 'wb') as f: f.write(b)
    dice(nombre, f'{len(b) / 1e6:.2f} MB')


def delta(m):
    """Alturas de 16 bits como diferencia con el vecino, bytes altos y bajos por separado: se comprimen a la cuarta parte."""
    d = m.astype(np.uint16).copy(); d[:, 1:] -= m[:, :-1].astype(np.uint16); d[1:, 0] -= m[:-1, 0].astype(np.uint16)
    return np.concatenate([(d >> 8).astype(np.uint8).ravel(), (d & 255).astype(np.uint8).ravel()])


def capa_web(k): return k if k < 100 else PRIMERA_HOJA + k - 100


def malla(p):
    """Une las capas de una pieza: primero lo macizo y después las hojas."""
    d = p.datos(); nv = len(d['v']); capa = np.zeros(nv, np.uint8); mac, hoj = [], []; uv = d['uv'].copy()
    for k, t in d['i'].items():
        c = CAPA[k]; capa[t.ravel()] = capa_web(c); (hoj if c >= 100 else mac).append(t.ravel())
        if c >= 100: q = np.unique(t); a = c - 100; uv[q] = uv[q] * [4, 3] - [a % 4, a // 4]
    return d, uv, capa, np.concatenate(mac) if mac else np.zeros(0, np.int32), np.concatenate(hoj) if hoj else np.zeros(0, np.int32)


def catalogo(PIEZAS):
    V, I, cat = [], [], []; nv = ni = 0; forma = np.dtype([('p', '<f4', 3), ('n', 'i1', 4), ('uv', '<f4', 2), ('c', 'u1', 4), ('k', 'u1', 4)])
    for p in PIEZAS.values():
        d, uv, capa, mac, hoj = malla(p); v = np.zeros(len(d['v']), forma); alto = max(.5, d['v'][:, 1].max()); v['p'] = d['v']; v['n'][:, :3] = np.clip(np.round(d['n'] * 127), -127, 127); v['uv'] = uv; v['c'] = np.clip(np.sqrt(np.clip(d['c'], 0, 1)) * 255 + .5, 0, 255)
        v['k'][:, 0] = capa; v['k'][:, 1] = np.clip(d['v'][:, 1] / alto, 0, 1) * 255; V.append(v); I += [mac, hoj]; g = lambda t: [[round(float(x), 3) for x in q] for q in t]
        cat.append(dict(n=p.nombre, g=p.grupo, r=round(float(np.hypot(d['v'][:, 0], d['v'][:, 2]).max()), 2), y=[round(float(d['v'][:, 1].min()), 2), round(float(d['v'][:, 1].max()), 2)], v=[nv, len(v)], i=[ni, len(mac), len(hoj)], s=g(p.suelos), c=g(p.cajas), l=g(p.luces), o=int(p.sombra), **(dict(f=p.fuegos) if getattr(p, 'fuegos', None) else {})))
        nv += len(v); ni += len(mac) + len(hoj)
    V, I = np.concatenate(V), np.concatenate(I).astype('<u4'); guarda('kit', np.array([len(V), len(I)], '<u4').tobytes() + V.tobytes() + I.tobytes()); return cat


def imagen(ruta, a, calidad=86):
    """Guarda una matriz (fila 0 arriba) en WebP sin gestión de color."""
    if a.shape[2] == 3: a = np.dstack([a, np.ones(a.shape[:2])])
    i = bpy.data.images.new('hoja', a.shape[1], a.shape[0], alpha=True, float_buffer=False); i.colorspace_settings.name = 'sRGB'; i.alpha_mode = 'CHANNEL_PACKED'; i.pixels.foreach_set(np.ascontiguousarray(a[::-1], np.float32).ravel()); i.file_format = 'WEBP'; i.save(filepath=ruta, quality=calidad); bpy.data.images.remove(i); dice(os.path.basename(ruta), f'{os.path.getsize(ruta) / 1e6:.2f} MB')


def exporta(texturas, PIEZAS, terreno):
    """El kit en fila, cada pieza con su nombre, y el terreno a 8 m. Un material por capa con su textura, para Unreal y los visores."""
    bpy.ops.wm.read_factory_settings(use_empty=True); C, R = texturas; mats = {}; tmp = tempfile.mkdtemp()
    def material(k):
        if k in mats: return mats[k]
        nombre = next(n for n, i in CAPA.items() if capa_web(i) == k); mt = bpy.data.materials.new(f'{NOMBRE}_{nombre}'); mt.use_nodes = True; nt = mt.node_tree; bs = nt.nodes['Principled BSDF']; L = C[k]; i = bpy.data.images.new(f'{NOMBRE}_{nombre}', LADO_CAPA, LADO_CAPA, alpha=True); i.pixels.foreach_set(np.ascontiguousarray(L[::-1], np.float32).ravel()); i.filepath_raw = f'{tmp}/{nombre}.png'; i.file_format = 'PNG'; i.save(); i.pack()
        tx, vc, mx = nt.nodes.new('ShaderNodeTexImage'), nt.nodes.new('ShaderNodeVertexColor'), nt.nodes.new('ShaderNodeMix'); tx.image = i; vc.layer_name = 'Color'; mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1
        nt.links.new(tx.outputs['Color'], mx.inputs['A']); nt.links.new(vc.outputs['Color'], mx.inputs['B']); nt.links.new(mx.outputs['Result'], bs.inputs['Base Color']); bs.inputs['Roughness'].default_value = .75
        if k >= PRIMERA_HOJA: nt.links.new(tx.outputs['Alpha'], bs.inputs['Alpha']); mt.surface_render_method = 'DITHERED'
        if nombre in ('luz', 'rotulo'): nt.links.new(mx.outputs['Result'], bs.inputs['Emission Color']); bs.inputs['Emission Strength'].default_value = 2
        mats[k] = mt; return mt
    x = z = fila = 0; gris = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.clip(c, 1e-9, None) ** (1 / 2.4) - .055)
    for p in [PIEZAS[k] for k in terreno[3]]:
        d, uv, capa, mac, hoj = malla(p); t = np.concatenate([mac, hoj]).reshape(-1, 3); me = bpy.data.meshes.new(p.nombre); v = d['v'][:, [0, 2, 1]] * [1, -1, 1]; me.from_pydata(v.tolist(), [], t.tolist()); us = np.unique(capa); lista = {int(k): i for i, k in enumerate(us)}
        for k in us: me.materials.append(material(int(k)))
        me.polygons.foreach_set('material_index', [lista[int(c)] for c in capa[t[:, 0]]]); u = me.uv_layers.new(name='UVMap'); u.data.foreach_set('uv', (np.column_stack([uv[:, 0], 1 - uv[:, 1]])[t.ravel()]).astype(np.float32).ravel()); co = me.color_attributes.new('Color', 'FLOAT_COLOR', 'POINT'); col = d['c'].copy(); col[:, :3] = np.clip(col[:, :3] * 2 * col[:, 3:4], 0, 1); col[:, 3] = 1; co.data.foreach_set('color', col.astype(np.float32).ravel())
        me.normals_split_custom_set_from_vertices((d['n'][:, [0, 2, 1]] * [1, -1, 1]).tolist()); o = bpy.data.objects.new(p.nombre, me); r = float(np.abs(d['v'][:, [0, 2]]).max()); 
        if x + 2 * r > 420: x = 0; z += fila + 4; fila = 0
        o.location = (x + r, -(z + r), 0); x += 2 * r + 3; fila = max(fila, 2 * r); bpy.context.collection.objects.link(o)
    h, ca, cap, lista_ = terreno; n = h.shape[0]; e = np.arange(n) * PASO * 4 - LADO / 2; ee, ss = np.meshgrid(e, e); wx, wz = ss + CENTRO[0], CENTRO[1] - ee; i = (np.arange(n - 1)[:, None] * n + np.arange(n - 1)); q = np.stack([i, i + 1, i + n + 1, i + n], -1).reshape(-1, 4); me = bpy.data.meshes.new('terreno'); me.from_pydata(np.column_stack([wx.ravel(), -wz.ravel(), h.ravel()]).tolist(), [], q[:, ::-1].tolist())
    pal = np.array([[.62, .52, .32], [.24, .40, .12], [.22, .34, .10], [.08, .22, .07], [.18, .26, .10], [.34, .20, .06], [.74, .80, .90], [.8, .85, .95]]); j = np.clip(cap.astype(int), 0, 6); c = mezcla(pal[j], pal[j + 1], (cap - j)[..., None]); gy, gx = np.gradient(h, PASO * 4); c = mezcla(c, np.array([.30, .28, .25]), suave(.7, 1.1, np.hypot(gx, gy))[..., None]); c[ca < 0] = (.42, .32, .20); co = me.color_attributes.new('Color', 'FLOAT_COLOR', 'POINT'); co.data.foreach_set('color', np.dstack([c, np.ones(h.shape)]).astype(np.float32).ravel())
    mt = bpy.data.materials.new(f'{NOMBRE}_terreno'); mt.use_nodes = True; vc = mt.node_tree.nodes.new('ShaderNodeVertexColor'); vc.layer_name = 'Color'; mt.node_tree.links.new(vc.outputs['Color'], mt.node_tree.nodes['Principled BSDF'].inputs['Base Color']); me.materials.append(mt); o = bpy.data.objects.new('terreno', me); bpy.context.collection.objects.link(o)
    base = f'{SALIDA}/{NOMBRE}'; dice('escena'); bpy.ops.wm.save_as_mainfile(filepath=base + '.blend', compress=True); bpy.ops.export_scene.gltf(filepath=base + '.glb', export_vertex_color='ACTIVE', export_animations=False, export_image_format='WEBP', export_image_quality=80); dice('glb')
    bpy.ops.export_scene.fbx(filepath=base + '.fbx', object_types={'MESH'}, mesh_smooth_type='FACE', path_mode='COPY', embed_textures=True, colors_type='LINEAR', bake_anim=False, axis_forward='-Z', axis_up='Y'); dice('fbx')
    print('ARENA', base, len(PIEZAS), 'piezas', sum(len(o.data.loop_triangles) or len(o.data.polygons) for o in bpy.data.objects), 'caras')
