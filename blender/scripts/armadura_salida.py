"""Convierte las piezas de armadura_kit.py en objetos con esqueleto, materiales y texturas, y los guarda. Lo llama armadura.py."""
import os, time
import bpy, numpy as np
from armadura_kit import MAT, NEON, HOJA, TRAJE

# color base, metal, aspereza, desgaste del canto, grano (tamaño, fuerza) y trama
ASPECTO = dict(
    placa=((.020, .021, .028), .85, .30, (.20, .21, .26), (420, .05), None), mecanismo=((.0085, .009, .013), .55, .48, (.075, .080, .10), (600, .07), None),
    cuero=((.020, .0165, .024), .10, .46, (.085, .070, .090), (330, .22), 'cuero'), tela=((.018, .0145, .027), 0., .86, (.030, .025, .042), (900, .10), 'tela'),
    mimbre=((.034, .027, .038), 0., .62, (.115, .090, .105), (260, .25), 'mimbre'), traje=((.0065, .0065, .010), .15, .55, (.012, .012, .018), (700, .06), 'traje'), acero=((.030, .20, .21), .9, .16, (.4, .7, .7), (300, .02), None))

ASPECTO.update(piel=((.42, .235, .150), 0., .55, (.46, .27, .18), (300, .05), None), cuerda=((.190, .172, .130), 0., .85, (.30, .275, .21), (500, .20), 'cuerda'), cinta=((.135, .030, .012), 0., .80, (.22, .06, .03), (700, .10), None))
ASPECTO.update(porcelana=((.72, .70, .66), 0., .30, (.80, .78, .74), (500, .02), None), pelo=((.0060, .0060, .0085), 0., .34, (.045, .050, .075), (700, .04), None), carmin=((.42, .022, .018), 0., .62, (.60, .06, .05), (700, .12), None), pintura=((.50, .026, .020), 0., .55, (.50, .026, .020), (700, .02), None))
# el enemigo: laca granate gastada, telas azul noche y cáñamo
ASPECTOS = dict(ronin={}, shinobi=dict(
    placa=((.046, .016, .018), .10, .36, (.17, .105, .095), (420, .06), 'laca'), mecanismo=((.050, .046, .046), .70, .42, (.24, .22, .21), (600, .07), None), cuero=((.050, .026, .021), .05, .42, (.19, .13, .10), (330, .20), 'cuero'),
    tela=((.0125, .0150, .0245), 0., .88, (.034, .038, .052), (900, .10), 'tela'), traje=((.0100, .0120, .0190), 0., .80, (.022, .025, .036), (700, .06), 'traje')),
    # el jefe: laca negra de espejo, latón viejo, kimono carbón y faja azul noche
    kitsune=dict(placa=((.0090, .0095, .0140), .25, .16, (.11, .12, .16), (420, .02), None), mecanismo=((.300, .190, .075), .85, .34, (.62, .46, .24), (600, .06), None), cuero=((.0130, .0150, .0270), 0., .78, (.035, .040, .062), (900, .10), None),
        tela=((.0235, .0230, .0265), 0., .88, (.050, .049, .056), (900, .10), None), traje=((.0075, .0075, .0100), 0., .74, (.018, .018, .024), (700, .06), None), cuerda=((.300, .245, .160), 0., .80, (.42, .36, .26), (500, .20), None), cinta=((.60, .58, .53), 0., .85, (.70, .68, .62), (700, .10), None)))

def lineal(hexa): c = [int(hexa[i:i + 2], 16) / 255 for i in (0, 2, 4)]; return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055)**2.4 for x in c)
class Nodos:
    def __init__(s, arbol): s.t = arbol
    def __call__(s, tipo, entradas=None, sale=0, **props):
        n = s.t.nodes.new('ShaderNode' + tipo)
        for k, v in props.items(): setattr(n, k, v)
        for k, v in (entradas or {}).items():
            e = n.inputs[k]
            if isinstance(v, bpy.types.NodeSocket): s.t.links.new(v, e)
            else: e.default_value = v
        return n.outputs[sale]
    def mate(s, op, x, y=0., z=0., limita=False): return s('Math', {0: x, 1: y, 2: z}, operation=op, use_clamp=limita)
    def mezcla(s, f, x, y): return s('Mix', {0: f, 6: x, 7: y}, sale=2, data_type='RGBA')
    def rampa(s, x, a, b, c=0., d=1.): return s('MapRange', {0: x, 1: a, 2: b, 3: c, 4: d}, interpolation_type='SMOOTHSTEP')

def material_rico(nombre):
    """acero, cuero, tela o mimbre con cantos gastados, suciedad y grano. Se hornea a imagen. Devuelve también sus salidas"""
    base, metal, asp, canto, (tam, fuerza), trama = ASPECTO[nombre]; m = bpy.data.materials.new(nombre); m.use_nodes = True; N = Nodos(m.node_tree); m.node_tree.nodes.clear(); m.diffuse_color = (*[min(1, x * 4) for x in base], 1)
    pos = N('TexCoord', sale=3); ruido = lambda e, d=3, r=.55: N('TexNoise', {'Vector': pos, 'Scale': e, 'Detail': d, 'Roughness': r})
    geo = N('NewGeometry', sale=1); bisel = N('Bevel', {'Radius': .0022}, samples=6); liso = N('VectorMath', {0: bisel, 1: geo}, sale=1, operation='DOT_PRODUCT')
    filo = N.rampa(N.mate('ADD', N.mate('SUBTRACT', 1., liso), N.mate('MULTIPLY', N.mate('SUBTRACT', ruido(70), .5), .10)), .035, .16)
    oclu = N('AmbientOcclusion', {'Distance': .05}, sale=1, samples=12); mancha = ruido(9, 5, .62); raya = N('TexNoise', {'Vector': N('Mapping', {'Vector': pos, 'Rotation': (.5, .3, .9), 'Scale': (900, 40, 60)}), 'Scale': 1., 'Detail': 2.}); arana = N.rampa(raya, .66, .72)
    claro = N.mezcla(N.rampa(mancha, .30, .72), (*[x * .62 for x in base], 1), (*[x * 1.45 for x in base], 1)); relieve = N.mate('MULTIPLY', ruido(tam, 3), fuerza)
    if trama in ('tela', 'traje'):
        esc = 2600 if trama == 'tela' else 1500; x = N('SeparateXYZ', {0: pos}); sep = x.node.outputs; s1 = N.mate('SINE', N.mate('MULTIPLY', N.mate('ADD', sep[0], sep[1]), esc)); s2 = N.mate('SINE', N.mate('MULTIPLY', sep[2], esc)); hilo = N.mate('MULTIPLY', s1, s2); relieve = N.mate('ADD', relieve, N.mate('MULTIPLY', hilo, .10 if trama == 'tela' else .16)); claro = N.mezcla(N.rampa(hilo, -.6, .9, 0, .35), claro, (*[min(1, v * 2.4) for v in base], 1))
        if trama == 'tela':                                # brocado tenue, como el pantalón de la lámina
            v = N('TexVoronoi', {'Vector': pos, 'Scale': 26.}, sale=0, feature='F1', distance='MANHATTAN'); dibujo = N.rampa(N.mate('SINE', N.mate('MULTIPLY', v, 42.)), .55, .8, 0, .32); claro = N.mezcla(dibujo, claro, (.020, .042, .055, 1))
    if trama == 'mimbre':
        x = N('SeparateXYZ', {0: pos}); sep = x.node.outputs; ang = N.mate('ARCTAN2', sep[1], sep[0]); r = N.mate('SQRT', N.mate('ADD', N.mate('MULTIPLY', sep[0], sep[0]), N.mate('MULTIPLY', sep[1], sep[1]))); tiras = N.mate('MULTIPLY', N.mate('SINE', N.mate('MULTIPLY', ang, 176.)), N.mate('SINE', N.mate('MULTIPLY', r, 620.))); relieve = N.mate('ADD', relieve, N.mate('MULTIPLY', tiras, .55)); claro = N.mezcla(N.rampa(tiras, -.5, .8, 0, .55), claro, (*[v * 2.3 for v in base], 1))
    if trama == 'cuerda': x = N('SeparateXYZ', {0: pos}); sep = x.node.outputs; hebra = N.mate('SINE', N.mate('MULTIPLY', N.mate('ADD', N.mate('ADD', sep[0], sep[1]), sep[2]), 760.)); relieve = N.mate('ADD', relieve, N.mate('MULTIPLY', hebra, .45)); claro = N.mezcla(N.rampa(hebra, -.9, .3, .55, 0.), claro, (*[v * .42 for v in base], 1))
    if trama == 'laca':                                    # pinceladas verticales de brillo y arañazos claros, como en la lámina
        veta = N('TexNoise', {'Vector': N('Mapping', {'Vector': pos, 'Scale': (150, 150, 9)}), 'Scale': 1., 'Detail': 3.}); claro = N.mezcla(N.rampa(veta, .48, .85, 0, .20), claro, (*canto, 1)); claro = N.mezcla(N.mate('MULTIPLY', N.mate('MULTIPLY', arana, N.rampa(mancha, .50, .68)), .55), claro, (*canto, 1)); relieve = N.mate('ADD', relieve, N.mate('MULTIPLY', arana, -.12))
    if trama == 'cuero': g = N('TexVoronoi', {'Vector': pos, 'Scale': 420.}, feature='DISTANCE_TO_EDGE'); relieve = N.mate('ADD', relieve, N.mate('MULTIPLY', N.rampa(g, 0, .12), .16))
    gasta = N.mate('MULTIPLY', filo, N.rampa(mancha, .28, .60, .35, 1.)); color = N.mezcla(gasta, claro, (*canto, 1))
    if metal > .3: color = N.mezcla(N.mate('MULTIPLY', arana, .35), color, (*canto, 1)); relieve = N.mate('ADD', relieve, N.mate('MULTIPLY', arana, -.10))
    sucio = N.rampa(oclu, .25, .95, .38, 1.); color = N('Mix', {0: 1., 6: color, 7: N('CombineColor', {0: sucio, 1: sucio, 2: sucio})}, sale=2, data_type='RGBA', blend_type='MULTIPLY')
    aspe = N.mate('ADD', asp, N.mate('ADD', N.mate('MULTIPLY', N.mate('SUBTRACT', mancha, .5), .38), N.mate('MULTIPLY', gasta, -.10))); aspe = N.mate('ADD', aspe, N.mate('MULTIPLY', N.mate('SUBTRACT', 1., sucio), .30)); aspe = N('Clamp', {0: aspe, 1: .06, 2: 1.}); norm = N('Bump', {'Height': relieve, 'Distance': .0011, 'Strength': .8})
    b = N('BsdfPrincipled', {'Base Color': color, 'Metallic': metal, 'Roughness': aspe, 'Normal': norm}); sal = m.node_tree.nodes.new('ShaderNodeOutputMaterial'); m.node_tree.links.new(b, sal.inputs[0])
    return m, dict(bsdf=b, salida=sal, color=color, orm=N('CombineColor', {0: oclu, 1: aspe, 2: metal}))
def material_luz(nombre, color, fuerza):
    m = bpy.data.materials.new(nombre); m.use_nodes = True; b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (*[x * .25 for x in color], 1); b.inputs['Roughness'].default_value = .35; b.inputs['Emission Color'].default_value = (*color, 1); b.inputs['Emission Strength'].default_value = fuerza; m.diffuse_color = (*color, 1); return m

def material_liso(nombre):
    base, metal, asp, *_ = ASPECTO[nombre]; m = bpy.data.materials.new(nombre); m.use_nodes = True; b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (*[x * 1.6 for x in base], 1); b.inputs['Metallic'].default_value = metal; b.inputs['Roughness'].default_value = asp; return m

def malla(nombre, piezas, mats, nombres, col):
    """una malla con todas las piezas; los grupos de vértices son los huesos"""
    V, F, M, G, k = [], [], [], [], 0; grupos = list(dict.fromkeys(p['G'] for p in piezas))
    for p in piezas: V.append(p['V']); F += [tuple(i + k for i in f) for f in p['F']]; M += p['M']; G += [grupos.index(p['G'])] * len(p['F']); k += len(p['V'])
    V = np.concatenate(V); W = np.concatenate([p['W'] for p in piezas]); me = bpy.data.meshes.new(nombre); me.from_pydata(V.tolist(), [], F)
    for m in mats: me.materials.append(m)
    me.polygons.foreach_set('material_index', M); t = me.attributes.new('pieza', 'INT', 'FACE'); t.data.foreach_set('value', G); o = bpy.data.objects.new(nombre, me); col.objects.link(o)
    for n in nombres: o.vertex_groups.new(name=n)
    for j in range(W.shape[1]):
        w = np.round(W[:, j], 3)
        for x in np.unique(w[w > 0]): o.vertex_groups[j].add(np.flatnonzero(w == x).tolist(), float(x), 'REPLACE')
    me.validate(); me.update(); return o, grupos
def solo(*obs):
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs: o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
def alisa(o):
    solo(o); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.remove_doubles(threshold=2e-5); bpy.ops.mesh.tris_convert_to_quads(face_threshold=np.radians(9), shape_threshold=np.radians(35), materials=True, sharp=False); bpy.ops.object.mode_set(mode='OBJECT'); bpy.ops.object.shade_smooth_by_angle(angle=np.radians(42), keep_sharp_edges=False)
    m = o.modifiers.new('normales', 'WEIGHTED_NORMAL'); m.keep_sharp = True; m.weight = 60; bpy.ops.object.modifier_apply(modifier=m.name)
def separa(o, grupos, col):
    """un objeto por pieza, para poder combinar, cambiar o quitar cada una"""
    r = []; g = np.zeros(len(o.data.polygons), int); o.data.attributes['pieza'].data.foreach_get('value', g)
    for i, n in enumerate(grupos):
        c = o.copy(); c.data = o.data.copy(); c.name = c.data.name = n; col.objects.link(c); solo(c); c.data.polygons.foreach_set('select', g != i); c.data.vertices.foreach_set('select', np.zeros(len(c.data.vertices), bool)); c.data.edges.foreach_set('select', np.zeros(len(c.data.edges), bool)); bpy.context.tool_settings.mesh_select_mode = (False, False, True)
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.delete(type='FACE'); bpy.ops.object.mode_set(mode='OBJECT'); c.data.attributes.remove(c.data.attributes['pieza']); bpy.ops.object.material_slot_remove_unused()
        usados = {x.group for v in c.data.vertices for x in v.groups}
        for vg in [vg for vg in c.vertex_groups if vg.index not in usados]: c.vertex_groups.remove(vg)
        r.append(c)
    bpy.data.objects.remove(o); return r

def desdobla(o, mates):
    solo(o); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=np.radians(66), island_margin=.0, area_weight=0., correct_aspect=True, scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT')
    # traje: va casi todo tapado, ocupa la mitad. Las luces no llevan textura
    mi = np.zeros(len(o.data.polygons), int); o.data.polygons.foreach_get('material_index', mi); uv = o.data.uv_layers.active; co = np.zeros(len(o.data.loops) * 2); uv.data.foreach_get('uv', co); co = co.reshape(-1, 2); ini, tot = np.zeros(len(mi), int), np.zeros(len(mi), int); o.data.polygons.foreach_get('loop_start', ini); o.data.polygons.foreach_get('loop_total', tot); de = np.repeat(mi, tot)
    co[de == TRAJE] *= .5; co[np.isin(de, (NEON, HOJA))] *= .02; uv.data.foreach_set('uv', co.ravel()); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method='FRACTION', margin=.0009, shape_method='AABB'); bpy.ops.object.mode_set(mode='OBJECT')
def hornea(o, ricos, lado, carpeta, nombre):
    e = bpy.context.scene; e.render.engine = 'CYCLES'; pref = bpy.context.preferences.addons['cycles'].preferences
    try:
        pref.compute_device_type = 'METAL'; pref.get_devices(); [setattr(d, 'use', True) for d in pref.devices]; e.cycles.device = 'GPU'
    except Exception as x: print('SIN GPU', x)
    e.render.bake.margin = 6; e.render.bake.use_selected_to_active = False; os.makedirs(carpeta, exist_ok=True); im = {}; solo(o)
    for canal, muestras in (('color', 24), ('orm', 24), ('normal', 8)):
        i = bpy.data.images.new(f'{nombre}_{canal}', lado, lado, alpha=False); i.colorspace_settings.name = 'sRGB' if canal == 'color' else 'Non-Color'; e.cycles.samples = muestras; e.cycles.use_denoising = False; sueltos = []
        for m in o.data.materials:
            t = m.node_tree; n = t.nodes.new('ShaderNodeTexImage'); n.image = i; t.nodes.active = n; [setattr(x, 'select', x == n) for x in t.nodes]; r = ricos.get(m.name)
            if r and canal != 'normal': em = t.nodes.new('ShaderNodeEmission'); t.links.new(r[canal], em.inputs[0]); t.links.new(em.outputs[0], r['salida'].inputs[0]); sueltos.append((t, em))
            sueltos.append((t, n))
        bpy.ops.object.bake(type='NORMAL' if canal == 'normal' else 'EMIT')
        for t, n in sueltos: t.nodes.remove(n)
        for r in ricos.values(): r['bsdf'].id_data.links.new(r['bsdf'], r['salida'].inputs[0])
        i.filepath_raw = os.path.join(carpeta, f'{nombre}_{canal}.png'); i.file_format = 'PNG'; i.save(); im[canal] = i; print(f'  textura {canal}')
    return im
def material_final(m, im):
    """el mismo material, ya con sus imágenes: lo que entienden Three.js y Unreal"""
    n = m.name; t = m.node_tree; t.nodes.clear(); N = Nodos(t); uv = N('UVMap'); foto = lambda c: N('TexImage', {'Vector': uv}, image=im[c]); orm = N('SeparateColor', {0: foto('orm')}).node.outputs
    b = N('BsdfPrincipled', {'Base Color': foto('color'), 'Roughness': orm[1], 'Metallic': orm[2], 'Normal': N('NormalMap', {'Color': foto('normal')})}); s = t.nodes.new('ShaderNodeOutputMaterial'); t.links.new(b, s.inputs[0])
    g = bpy.data.node_groups.get('glTF Material Output')
    if not g: g = bpy.data.node_groups.new('glTF Material Output', 'ShaderNodeTree'); g.interface.new_socket('Occlusion', in_out='INPUT', socket_type='NodeSocketFloat')
    x = t.nodes.new('ShaderNodeGroup'); x.node_tree = g; t.links.new(orm[0], x.inputs[0])

def luces_de_juego(color):
    """El corrector de tono de los motores lava a blanco un neón muy fuerte. Al exportar va más puro y más bajo; devuelve cómo deshacerlo para el .blend."""
    m0 = min(color); puro = [.6 * (x - m0 * (1 - m0)) for x in color]; antes = []
    for m in bpy.data.materials:
        if m.name not in ('neon', 'neon_hoja') or not m.node_tree: continue
        b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
        for c, v in (('Base Color', (0, 0, 0, 1)), ('Emission Color', (*puro, 1)), ('Emission Strength', 1.)):
            e = b.inputs[c]; antes.append((e, tuple(e.default_value) if c != 'Emission Strength' else e.default_value)); e.default_value = v
    def deshaz():
        for e, v in antes: e.default_value = v
    return deshaz

def exporta(base, obs, anima, imagen='JPEG'):
    solo(*obs); bpy.ops.export_scene.gltf(filepath=base + '.glb', use_selection=True, export_animations=anima, **(dict(export_animation_mode='NLA_TRACKS', export_force_sampling=False) if anima else {}), export_def_bones=False, export_image_format=imagen, export_image_quality=88, export_tangents=False)
    bpy.ops.export_scene.fbx(filepath=base + '.fbx', use_selection=True, object_types={'ARMATURE', 'MESH'}, add_leaf_bones=False, mesh_smooth_type='FACE', path_mode='COPY', embed_textures=True, bake_anim=anima, bake_anim_use_all_actions=False, bake_anim_use_nla_strips=True, primary_bone_axis='Y', secondary_bone_axis='X', axis_forward='-Z', axis_up='Y')
def termina(a, raiz, O, K, cuerpo, rig, reloj):
    for m in cuerpo.data.materials: m.name = 'base_' + m.name              # deja libres los nombres de MAT
    color = lineal(a.color); ASPECTO.update(ASPECTOS[a.diseno]); ASPECTO['acero'] = (tuple(.012 + .22 * x for x in color), *ASPECTO['acero'][1:]); nombres = O.cuerpo.nombres; mats, ricos = [], {}
    for n in MAT:
        if n == 'neon': m = material_luz(n, color, 3.2)
        elif n == 'neon_hoja': m = material_luz(n, color, 3.0)
        elif a.sin_hornear: m = material_liso(n)
        else: m, r = material_rico(n); ricos[n] = r
        mats.append(m)
    esc = bpy.context.scene; col = bpy.data.collections.new('Armadura'); esc.collection.children.link(col); base = bpy.data.collections.new('Cuerpo_base'); esc.collection.children.link(base)
    for c in list(cuerpo.users_collection): c.objects.unlink(cuerpo)
    base.objects.link(cuerpo); cuerpo.hide_render = True; cuerpo.hide_viewport = True; esc.frame_set(0)
    rig.data.pose_position = 'REST'; o, grupos = malla('todo', O.piezas, mats, nombres, col); alisa(o); k = None
    if K: k, _ = malla('katana_neon', K.piezas, mats, nombres, col); k.vertex_groups.clear(); alisa(k); k.location = (0, 5, 0)
    arm, per, armas = (os.path.join(a.salida, x) for x in ('armaduras', 'personajes', 'armas')); [os.makedirs(x, exist_ok=True) for x in (arm, per, armas)]
    if not a.sin_hornear:
        solo(o)
        if k: k.data.attributes.remove(k.data.attributes['pieza'])
        desdobla(o, mats); print(f'DESDOBLADO {time.time() - reloj:.0f} s'); im = hornea(o, ricos, a.textura, os.path.join(arm, a.nombre + '_texturas'), a.nombre)
        for m in mats:
            if m.name in ricos: material_final(m, im)
    obs = separa(o, grupos, col)
    for x in obs: x.parent = rig; q = x.modifiers.new('esqueleto', 'ARMATURE'); q.object = rig
    rig.name = a.nombre + '_rig'; rig.data.pose_position = 'POSE'; b = os.path.join(arm, a.nombre)
    if a.sin_hornear:
        if k: bpy.data.objects.remove(k)
        bpy.ops.wm.save_as_mainfile(filepath=b + '_prueba.blend', compress=True); print(f'ARMADURA de prueba en {b}_prueba.blend, {time.time() - reloj:.0f} s'); return
    termina_archivos(a, b, per, armas, arm, obs, k, im, rig, cuerpo, reloj)
def termina_archivos(a, b, per, armas, arm, obs, k, im, rig, cuerpo, reloj):
    for i in im.values(): i.pack()
    deshaz = luces_de_juego(lineal(a.color)); bk = os.path.join(armas, 'katana_neon' if a.nombre == 'ronin' else a.nombre + '_katana')
    if k: k.location = (0, 0, 0); solo(k); bpy.ops.export_scene.gltf(filepath=bk + '.glb', use_selection=True, export_animations=False, export_image_format='NONE'); bpy.ops.export_scene.fbx(filepath=bk + '.fbx', use_selection=True, object_types={'MESH'}, mesh_smooth_type='FACE', bake_anim=False, axis_forward='-Z', axis_up='Y')
    hay_katana = bool(k)
    if k: bpy.data.objects.remove(k)
    for o in obs: o.asset_mark(); o.asset_data.description = f'Pieza de la armadura {a.nombre}'
    exporta(b, [rig] + obs, False); bp = os.path.join(per, a.nombre); exporta(bp, [rig] + obs, True)
    deshaz()
    for x in obs: x.select_set(False)
    bpy.ops.wm.save_as_mainfile(filepath=b + '.blend', compress=True)
    tri = {o.name: sum(len(f.vertices) - 2 for f in o.data.polygons) for o in obs}; print(f'ARMADURA {a.nombre}: {len(obs)} piezas, {sum(tri.values())} triángulos, {time.time() - reloj:.0f} s'); print('PIEZAS ' + ', '.join(f'{n} {t}' for n, t in tri.items()))
    for f in [b + '.blend', b + '.glb', b + '.fbx', bp + '.glb', bp + '.fbx', bk + '.glb', bk + '.fbx'][:None if hay_katana else -2]: print(f'  {f}  {os.path.getsize(f) / 1e6:.1f} MB')
