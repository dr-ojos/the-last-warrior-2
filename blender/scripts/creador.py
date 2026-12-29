"""Hace un personaje a partir de la ficha guardada en el creador (three/creador.html).

  sh taller.sh creador <nombre>                        lee salida/fichas/<nombre>.json; también vale la ruta de otro .json
  sh taller.sh creador <nombre> --boceto               solo la lámina de revisión: para ajustar sin esperar a los archivos
  sh taller.sh creador <nombre> --lamina foto.png      pone al lado la lámina del usuario, a la misma altura

Deja salida/vistas/personajes/<nombre>.png y salida/personajes/<nombre>.blend, .glb y .fbx: el cuerpo elegido, con las piezas de armadura a su medida, sus colores,
el arma en la mano, el esqueleto del maniquí de Unreal y las animaciones. Las piezas salen de salida/armaduras/<traje>.blend
con todo su detalle. Las cuentas son las de three/src/creador/{cuerpo,armario}.ts: si cambian allí, hay que cambiarlas aquí.
"""
import argparse, json, os, re, sys, time
import bpy, bmesh, numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from maniqui_base import *
reloj = time.time(); etapas = []; marca = lambda n: (etapas.append((n, time.time() - reloj - sum(x for _, x in etapas))), print('ETAPA', n, round(etapas[-1][1]), flush=True)); A = lambda x: np.asarray(x, float)

# --- la ficha y el catálogo, que comparten la página, piezas.mjs y este archivo
CAT = json.load(open(os.path.join(RAIZ, 'three', 'src', 'creador', 'catalogo.json'), encoding='utf-8')); SITIOS = {s: x['piezas'] for s, x in CAT['sitios'].items()}; GRUPO, TRAJES, ARMAS, BASE = CAT['grupos'], CAT['trajes'], CAT['armas'], CAT['base']; LUCHAS = CAT['estilos']
RESERVADOS = {*CAT['reservados'], *TRAJES}; MARGEN = {k: (x['de'], x['a']) for k, x in CAT['cuerpo'].items()}; SUELTA, DEBAJO = re.compile(CAT['sueltas']), re.compile(CAT['debajo']); HUNDE, CERCA, LADO = .011, .04, 2048
sitio_de = lambda n: next((s for s, r in SITIOS.items() if re.match(r, n)), None)
limpio = lambda n: re.sub(r'\.\d+$', '', n)
def falla(t): print('ERROR ' + t); sys.exit(t)

o_ = argparse.ArgumentParser(prog='sh taller.sh creador'); o_.add_argument('ficha'); o_.add_argument('--boceto', action='store_true'); o_.add_argument('--lamina'); o_ = o_.parse_args(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else [])
ruta = o_.ficha if o_.ficha.endswith('.json') else os.path.join(RAIZ, 'salida', 'fichas', o_.ficha + '.json')
if o_.lamina and not os.path.exists(o_.lamina): falla(f'No encuentro la lámina {o_.lamina}.')
if not os.path.exists(ruta): falla(f'No encuentro la ficha {ruta}. Guárdala antes en el creador.')
nombre = os.path.splitext(os.path.basename(ruta))[0]; ficha = json.load(open(ruta, encoding='utf-8'))
if not re.fullmatch(r'[a-z0-9_]{1,40}', nombre) or nombre in RESERVADOS: falla(f'«{nombre}» no sirve como nombre: usa minúsculas, números y guion bajo, y que no sea un personaje del juego.')
base = os.path.join(SALIDA, nombre)
for x in () if o_.boceto else ('glb', 'blend', 'fbx'):      # nunca se pisa un personaje que no haya salido de aquí
    if os.path.exists(f'{base}.{x}') and not (os.path.exists(base + '.glb') and b'"creador"' in open(base + '.glb', 'rb').read(4_000_000)): falla(f'Ya existe {base}.{x} y no lo hizo el creador. Guarda la ficha con otro nombre.')
if not isinstance(ficha.get('cuerpo'), dict): falla('La ficha no tiene cuerpo.')
INDICE = json.load(open(os.path.join(RAIZ, 'salida', 'web', 'piezas', 'indice.json'), encoding='utf-8')); hay = lambda s, t: {p: m.split() for p, m in INDICE.get(t, {}).items() if sitio_de(p) == s}
def revisa():
    """Todo lo que la ficha pide y no existe, de una vez y con las opciones. Sin esto, un nombre mal escrito no hacía nada y nadie avisaba."""
    mal, c, pz = [], ficha['cuerpo'], ficha.get('piezas') or {}; es_color = lambda v: isinstance(v, str) and re.fullmatch(r'#[0-9a-fA-F]{6}', v); lista = lambda x: ', '.join(sorted(x))
    if c.get('sexo') not in ('hombre', 'mujer'): mal.append('sexo: hombre o mujer')
    for k, v in c.items():
        if k == 'sexo': continue
        m = MARGEN.get(k) or ((-1, 1) if k in DETALLES else None)
        if not m: mal.append(f'cuerpo.{k} no existe. Hay: {lista([*MARGEN, *DETALLES])}')
        elif not isinstance(v, (int, float)) or not m[0] <= v <= m[1]: mal.append(f'cuerpo.{k} = {v}: va de {m[0]} a {m[1]}')
    for x, t in pz.items():
        if x not in SITIOS: mal.append(f'piezas.{x} no existe. Hay: {lista(SITIOS)}')
        elif not hay(x, t): mal.append(f'piezas.{x}: «{t}» no tiene nada ahí. Lo tienen: {lista(a for a in TRAJES if hay(x, a))}')
    k = ficha.get('casco', 1)
    if not isinstance(k, (int, float)) or not CAT['casco']['de'] <= k <= CAT['casco']['a']: mal.append(f'casco = {k}: va de {CAT["casco"]["de"]} a {CAT["casco"]["a"]}, y 1 es lo normal')
    if ficha.get('arma', 'ninguna') not in ARMAS: mal.append(f'arma «{ficha["arma"]}» no existe. Hay: {lista(ARMAS)}')
    e = ficha.get('estilo')
    if e is not None and e not in LUCHAS: mal.append(f'estilo «{e}» no existe. Hay: {lista(LUCHAS)}')
    elif e is not None and ficha.get('arma', 'ninguna') not in LUCHAS[e]['armas']: mal.append(f'el estilo «{e}» no se pelea con «{ficha.get("arma", "ninguna")}». Va con: {lista(LUCHAS[e]["armas"])}')
    for k, v in (ficha.get('colores') or {}).items():
        if k not in CAT['colores']: mal.append(f'colores.{k} no existe. Hay: {lista(CAT["colores"])}')
        elif not es_color(v): mal.append(f'colores.{k} = {v}: se escribe como #8a5a44')
    for k, v in (ficha.get('tonos') or {}).items():
        x, m = k.split('.') if k.count('.') == 1 else (None, k); usa = {n for a, t in pz.items() if x in (None, a) for ms in hay(a, t).values() for n in ms}
        if x and x not in pz: mal.append(f'tonos.{k}: el personaje no lleva nada en «{x}»')
        elif m not in usa and not (x and m in {GRUPO[n] for n in usa}): mal.append(f'tonos.{k}: nada usa «{m}» ahí. Hay: {lista(usa)}')
        if not es_color(v): mal.append(f'tonos.{k} = {v}: se escribe como #8a5a44')
    for k in ficha.keys() - {'version', 'nombre', 'cuerpo', 'piezas', 'colores', 'tonos', 'arma', 'estilo', 'casco'}: mal.append(f'«{k}» no es parte de una ficha')
    if mal: falla('La ficha pide cosas que no hay:\n  ' + '\n  '.join(mal))
revisa()
num = lambda v, a, b, d: float(min(b, max(a, v))) if isinstance(v, (int, float)) and np.isfinite(v) else d
q = dict(sexo='mujer' if ficha['cuerpo'].get('sexo') == 'mujer' else 'hombre'); q.update({k: num(ficha['cuerpo'].get(k), *m, POR_DEFECTO[k]) for k, m in MARGEN.items()}); q.update({k: num(ficha['cuerpo'].get(k), -1., 1., 0.) for k in DETALLES})
piezas = {s: t for s, t in (ficha.get('piezas') or {}).items() if s in SITIOS and t in TRAJES}; arma = ficha.get('arma') if ficha.get('arma') in ARMAS else 'ninguna'; pareja = arma == 'gemela' or ficha.get('estilo') == 'dobles'
colores = {k: v.lower() for k, v in (ficha.get('colores') or {}).items() if isinstance(v, str) and re.fullmatch(r'#[0-9a-fA-F]{6}', v)}
tonos = {k: v.lower() for k, v in (ficha.get('tonos') or {}).items() if isinstance(v, str) and re.fullmatch(r'#[0-9a-fA-F]{6}', v)}
def color_de(sitio, n): g = GRUPO.get(n); return next((c for c in (tonos.get(f'{sitio}.{n}'), tonos.get(f'{sitio}.{g}'), tonos.get(n), colores.get(g)) if c), None)      # gana lo más concreto
a_lineal = lambda c: np.where(A(c) <= .04045, A(c) / 12.92, ((A(c) + .055) / 1.055)**2.4); a_srgb = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-9)**(1 / 2.4) - .055)
tono = lambda h: a_lineal([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)])
for t in set(piezas.values()):
    if not os.path.exists(os.path.join(RAIZ, 'salida', 'armaduras', t + '.blend')): falla(f'Falta salida/armaduras/{t}.blend. Genérala con: sh taller.sh armadura {t} --diseno {t}')
if not os.path.exists(os.path.join(SALIDA, 'maniqui.blend')): falla('Falta el maniquí. Genéralo con: sh taller.sh maniquies')

# --- el cuerpo
bpy.ops.wm.open_mainfile(filepath=os.path.join(SALIDA, 'maniqui.blend')); escena = bpy.context.scene; cuerpo, rig = bpy.data.objects['maniqui'], bpy.data.objects['maniqui_rig']
def coords(m):
    v = np.empty(len(m.vertices) * 3, np.float32); m.vertices.foreach_get('co', v); return v.reshape(-1, 3).astype(float)
def tris(m):
    m.calc_loop_triangles(); t = np.empty(len(m.loop_triangles) * 3, np.int32); m.loop_triangles.foreach_get('vertices', t); return t.reshape(-1, 3)
def normales(V, T):
    n = np.zeros_like(V); f = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); [np.add.at(n, T[:, k], f) for k in range(3)]; return n / np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]
def arbol(V, T): return BVHTree.FromPolygons([tuple(x) for x in V], T.tolist())
B0 = coords(cuerpo.data); BT = tris(cuerpo.data); BN = normales(B0, BT); claves = cuerpo.data.shape_keys.key_blocks; w, w0 = mezcla(q), mezcla(POR_DEFECTO); D = np.zeros_like(B0)
datos = json.loads(rig['maniqui'])['huesos']; mueve = {}
for n in set(w) | set(w0):
    k = w.get(n, 0.) - w0.get(n, 0.)
    if not k: continue
    c = np.empty(len(B0) * 3, np.float32); claves[n].data.foreach_get('co', c); D += k * (c.reshape(-1, 3) - B0)
    for b, d in datos[n].items(): mueve[b] = mueve.get(b, np.zeros(3)) + k * A(d)
H0 = {b.name: A(b.head_local) for b in rig.data.bones}; FIN = dict(upperarm='lowerarm', thigh='calf', lowerarm='hand', calf='foot')
for b in H0:
    m = re.match(r'^(\w+)_twist_\d+_([lr])$', b)
    if m: a, c = f'{m[1]}_{m[2]}', f'{FIN[m[1]]}_{m[2]}'; t = np.linalg.norm(H0[b] - H0[a]) / np.linalg.norm(H0[c] - H0[a]); mueve[b] = mueve.get(a, np.zeros(3)) * (1 - t) + mueve.get(c, np.zeros(3)) * t
H = {b: H0[b] + mueve.get(b, np.zeros(3)) for b in H0}; zancada = H['thigh_l'][2] / H0['thigh_l'][2]

# --- cómo empuña: con el guerrero en guardia, a lo ancho de los nudillos y con el filo hacia donde pega la mano
if arma != 'ninguna':
    ad = rig.animation_data; mudas = [(p, p.mute) for p in ad.nla_tracks]; [setattr(p, 'mute', True) for p, _ in mudas]; ac = bpy.data.actions['Sword_Idle']; ad.action = ac; ad.action_slot = ac.slots[0]
    f = .2 * escena.render.fps / escena.render.fps_base; escena.frame_set(int(f), subframe=f % 1); bpy.context.view_layer.update(); P = {b.name: b.matrix.copy() for b in rig.pose.bones}; p = lambda n: P[n].translation.copy(); agarres = {}
    for l in 'rl' if pareja else 'r':
        hoja = (p('index_01_' + l) - p('pinky_01_' + l)).normalized(); nudillo = p('middle_01_' + l); filo = nudillo - p('hand_' + l); filo = (filo - hoja * filo.dot(hoja)).normalized(); palma = (p('middle_03_' + l) + p('ring_03_' + l)) / 2 - nudillo; palma -= hoja * palma.dot(hoja); palma = (palma - filo * palma.dot(filo)).normalized()
        M = Matrix((hoja.cross(filo), -filo, hoja)).transposed().to_4x4(); M.translation = (p('index_01_' + l) + p('pinky_01_' + l)) / 2 + palma * .026 - filo * .012; agarres[l] = P['hand_' + l].inverted() @ M
    ad.action = None; [setattr(p_, 'mute', m) for p_, m in mudas]
    for b in rig.pose.bones: b.matrix_basis = Matrix()
    escena.frame_set(0)

# --- cuerpo y esqueleto nuevos. Los huesos se trasladan sin girar: así las animaciones valen tal cual
cuerpo.shape_key_clear(); cuerpo.data.vertices.foreach_set('co', (B0 + D).astype(np.float32).ravel()); cuerpo.data.update()
bpy.ops.object.select_all(action='DESELECT'); rig.select_set(True); bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode='EDIT')
for b in rig.data.edit_bones: d = Vector(mueve.get(b.name, (0, 0, 0))); giro = b.roll; cabeza_, cola = b.head + d, b.tail + d; b.head, b.tail, b.roll = cabeza_, cola, giro
bpy.ops.object.mode_set(mode='OBJECT')
for ac in bpy.data.actions:      # la cadera sube y baja según el largo de las piernas
    for capa in ac.layers:
        for tira in capa.strips:
            for bolsa in tira.channelbags:
                for f in bolsa.fcurves:
                    if f.data_path == 'pose.bones["pelvis"].location':
                        c = np.empty(len(f.keyframe_points) * 2, np.float32)
                        for campo in ('co', 'handle_left', 'handle_right'): f.keyframe_points.foreach_get(campo, c); c[1::2] *= zancada; f.keyframe_points.foreach_set(campo, c); c = c.copy()
                        f.update()
cuerpo.name = cuerpo.data.name = nombre; rig.name = nombre + '_rig'; rig.data.name = nombre + '_rig'; del rig['maniqui']; rig['creador'] = json.dumps(ficha, ensure_ascii=False, separators=(',', ':'))
for m in cuerpo.data.materials:
    k = 'piel' if m.name.startswith('piel') else 'malla'; b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); c = tono(colores.get(k, BASE[k])); b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = dict(piel=.62, malla=.82)[k]; m.diffuse_color = (*c, 1); m.name = 'base_' + k

# --- las piezas de armadura, llevadas al cuerpo nuevo
class Pieza: bvh = None
# Lo que solo depende del traje y no del cuerpo se guarda: la segunda vez, el montaje tarda la mitad. Se puede borrar cuando se quiera
GUARDA = os.path.join(RAIZ, 'salida', 'armaduras', 'ajuste'); os.makedirs(GUARDA, exist_ok=True); fecha = lambda *r_: os.stat(os.path.join(RAIZ, 'salida', *r_)).st_mtime_ns; MIO = fecha('personajes', 'maniqui.blend')
def guardado(clave, firma, hace):
    f = os.path.join(GUARDA, clave + '.npz'); firma = np.array([MIO, *firma])
    try:
        with np.load(f) as z:
            if np.array_equal(z['firma'], firma): return {k: z[k] for k in z.files if k != 'firma'}
    except (OSError, KeyError, ValueError, EOFError): pass
    d = hace(); t = f'{f}.{os.getpid()}.npz'; np.savez(t, firma=firma, **d); os.replace(t, f); return d
def costuras(V):
    _, de = np.unique(np.round(V * 2e4).astype(np.int64), axis=0, return_inverse=True); de = de.ravel(); return de, int(de.max()) + 1
def reparte(X, E, grado, veces, f=.5):
    """cada punto toma una parte de la media de sus vecinos"""
    for _ in range(veces):
        s = np.zeros_like(X)
        for k in range(X.shape[1]): s[:, k] = np.bincount(E[:, 0], X[E[:, 1], k], len(X)) + np.bincount(E[:, 1], X[E[:, 0], k], len(X))
        X = np.where(grado > 0, X * (1 - f) + s / np.maximum(grado, 1) * f, X)
    return X
marca('cuerpo'); cuerpo_bvh = arbol(B0, BT); idx = {g.index: g.name for g in cuerpo.vertex_groups}; manda = [idx[max(v.groups, key=lambda g: g.weight).group] if v.groups else '' for v in cuerpo.data.vertices]; cab = np.flatnonzero(A([n == 'head' for n in manda]))
ejes = [np.polyfit(B0[cab, k], (B0 + D)[cab, k], 1) for k in range(3)]; puestas, trajes = [], {}
for t in sorted(set(piezas.values())):
    antes = set(bpy.data.objects)
    with bpy.data.libraries.load(os.path.join(RAIZ, 'salida', 'armaduras', t + '.blend')) as (de_, a_): a_.objects = de_.objects
    nuevos = [o for o in bpy.data.objects if o not in antes]; mallas = [o for o in nuevos if o.type == 'MESH']; sobran = [o for o in nuevos if o.type != 'MESH']; usan = {}
    for o in mallas if set(colores) - {'malla'} or tonos else ():      # qué parte de la textura usa cada material, contando el traje entero
        uv = o.data.uv_layers.active
        if not uv: continue
        c = np.empty(len(o.data.loops) * 2, np.float32); uv.data.foreach_get('uv', c); mi = np.empty(len(o.data.polygons), np.int32); o.data.polygons.foreach_get('material_index', mi); tot = np.empty(len(mi), np.int32); o.data.polygons.foreach_get('loop_total', tot); de = np.repeat(mi, tot); c = c.reshape(-1, 2)
        for i, m in enumerate(o.data.materials): usan.setdefault(m, []).append(c[de == i])
    trajes[t] = usan
    for o in mallas:
        n = limpio(o.name); s = sitio_de(n)
        if s is None and not re.search(r'_mano$|^guerrer[oa]$', n): print(f'PIEZAS sin sitio: {t} {n}')
        if s is None or piezas.get(s) != t: bpy.data.objects.remove(o); continue
        x = Pieza(); x.o, x.nombre, x.sitio, x.traje = o, n, s, t; assert np.allclose(np.array(o.matrix_world), np.eye(4), atol=1e-5), f'{n} no está en el origen'
        x.V, x.T = coords(o.data), tris(o.data); puestas.append(x); escena.collection.objects.link(o); o.parent = rig; o.matrix_parent_inverse = Matrix()
        for m in o.modifiers:
            if m.type == 'ARMATURE': m.object = rig
    for o in sobran: bpy.data.objects.remove(o)      # su esqueleto, luces y cámaras
marca('abrir trajes')
for x in puestas:
    x.de, x.n = costuras(x.V); primero = np.zeros(x.n, int); primero[x.de[::-1]] = np.arange(len(x.V))[::-1]; x.C = x.V[primero]; E = np.sort(x.de[np.concatenate([x.T[:, [0, 1]], x.T[:, [1, 2]], x.T[:, [2, 0]]])], axis=1); x.E = np.unique(E[E[:, 0] != E[:, 1]], axis=0); x.grado = np.bincount(x.E.ravel(), minlength=x.n)[:, None]; x.hunde = np.zeros_like(x.V)
    def proyecta(x=x):
        c = [cuerpo_bvh.find_nearest(tuple(p)) for p in x.C]; pt = A([k[0] for k in c]); tri = BT[[k[2] for k in c]]; a, b, d = (B0[tri[:, k]] for k in range(3)); u, v, r = b - a, d - a, pt - a; uu, uv_, vv, ru, rv = (np.einsum('ij,ij->i', *z) for z in ((u, u), (u, v), (v, v), (r, u), (r, v))); den = np.maximum(uu * vv - uv_ * uv_, 1e-18); s2 = (vv * ru - uv_ * rv) / den; s3 = (uu * rv - uv_ * ru) / den; bar = np.clip(np.stack([1 - s2 - s3, s2, s3], 1), 0, 1); return dict(tri=tri, bar=bar / bar.sum(1, keepdims=True))
    x.firma = (fecha('armaduras', x.traje + '.blend'), len(x.V)); x.clave = f'{x.traje}_{x.nombre}'; z = guardado(x.clave, x.firma, proyecta); x.tri, x.bar = z['tri'], z['bar']; x.caja = (x.V.min(0) - .05, x.V.max(0) + .05)
# Un cuerpo menudo tiene la cabeza casi igual y los hombros mucho más estrechos: sin esto, el casco le queda enorme. Lo que sobresale del cráneo sigue a los hombros. La misma cuenta está en cuerpo.ts
pecho = np.flatnonzero(A([n in ('spine_03', 'spine_04', 'spine_05') for n in manda])); HOMBROS = float(np.ptp((B0 + D)[pecho, 0]) / np.ptp(B0[pecho, 0])); CASCO = num(ficha.get('casco'), CAT['casco']['de'], CAT['casco']['a'], 1.)
def ciñe(x, V):
    usa = np.unique(x.T); W, W1 = np.ptp(x.V[usa, 0]), np.ptp(V[usa, 0]); craneo = (B0 + D)[cab]; a, b = craneo.min(0), craneo.max(0); c, r = (a + b) / 2, (b - a) / 2 + .012; techo = b[2] + .012
    f = float(np.clip((W * HOMBROS * CASCO - 2 * r[0]) / max(W1 - 2 * r[0], 1e-3), .35, 1)) if W1 > 2 * r[0] else 1.; x.ancho = (W, W1)
    if f == 1: return V
    V = V.copy(); p = (V[:, :2] - c[:2]) / r[:2]; q_ = np.linalg.norm(p, axis=1); V[:, :2] = c[:2] + p * r[:2] * np.where(q_ > 1, (1 + (q_ - 1) * f) / np.maximum(q_, 1e-9), 1)[:, None]; V[:, 2] = np.where(V[:, 2] > techo, techo + (V[:, 2] - techo) * f, V[:, 2]); x.ancho = (W, np.ptp(V[usa, 0])); return V
def viste(x):
    if x.sitio in ('cabeza', 'cara') or x.nombre == 'pelo': V = np.stack([x.V[:, k] * ejes[k][0] + ejes[k][1] for k in range(3)], 1); return ciñe(x, V) if x.sitio == 'cabeza' else V
    d = (D[x.tri] * x.bar[:, :, None]).sum(1)
    if x.sitio == 'llevadas': return x.V + d.mean(0)
    arista = float(np.median(np.linalg.norm(x.C[x.E[:, 0]] - x.C[x.E[:, 1]], axis=1))); veces = int(np.clip(14 * (.010 / max(arista, 1e-4))**2, 14, 160))      # la malla entera es más tupida que la de la web: más pasadas para repartir a la misma distancia
    return x.V + reparte(d, x.E, x.grado, veces)[x.de] - x.hunde

# --- lo que tapan las placas no se dibuja, y la tela que llevan pegada debajo se mete un poco hacia dentro
marca('ajuste')
def cubre(x, V, N, dentro, fuera, cerca=0.):
    s = np.zeros(len(V), np.uint8); x.bvh = x.bvh or arbol(x.V, x.T)
    for i in np.flatnonzero(np.all((V >= x.caja[0]) & (V <= x.caja[1]), axis=1)):
        n = Vector(N[i]); v = Vector(V[i])
        if x.bvh.ray_cast(v - n * dentro, n, dentro + fuera)[0] is not None: s[i] = 3
        elif cerca and x.bvh.find_nearest(v, cerca)[0] is not None: s[i] = 2
    return s
def margen(c, T, de, n, anillos):
    J = np.ones(n, bool); J[de[~c]] = False; I = de[T]
    for _ in range(anillos): J[I[~J[I].all(1)].ravel()] = False
    return J[de]
def quita(o, oculto):
    b = bmesh.new(); b.from_mesh(o.data); b.verts.ensure_lookup_table(); bmesh.ops.delete(b, geom=[f for f in b.faces if all(oculto[v.index] for v in f.verts)], context='FACES'); b.to_mesh(o.data); b.free()
placas = [x for x in puestas if not SUELTA.match(x.nombre) and x.sitio not in ('cabeza', 'cara') and not DEBAJO.match(x.nombre)]
if puestas:
    c = np.zeros(len(B0), np.uint8)
    for x in puestas:
        if not SUELTA.match(x.nombre): c |= guardado(x.clave + '-cuerpo', x.firma, lambda: dict(c=cubre(x, B0, BN, .028, .05)))['c']
    de, n = costuras(B0); quita(cuerpo, margen(c > 0, BT, de, n, 2))
for x in puestas:
    x.oculto = None
    if not DEBAJO.match(x.nombre): continue
    N = (BN[x.tri] * x.bar[:, :, None]).sum(1); N /= np.maximum(np.linalg.norm(N, axis=1), 1e-9)[:, None]; c = np.zeros(x.n, np.uint8)
    for p_ in placas: c |= guardado(f'{x.clave}-{p_.clave}', (*x.firma, *p_.firma), lambda: dict(c=cubre(p_, x.C, N, .012, .024, CERCA)))['c']
    h = np.where(c > 0, HUNDE, 0.)[:, None]
    for _ in range(3): h = np.minimum(h, reparte(h, x.E, x.grado, 1, .6))
    x.hunde = (N * h)[x.de]; x.oculto = margen((c & 1).astype(bool)[x.de], x.T, x.de, x.n, 2)
for x in puestas:
    x.o.data.vertices.foreach_set('co', viste(x).astype(np.float32).ravel()); x.o.data.update()
    if x.oculto is not None: quita(x.o, x.oculto)

# --- colores: se guarda el claro y oscuro de cada textura y se le pone el tono elegido
marca('tapar'); fotos, chicas = {}, {}; TABLA = a_lineal(np.arange(256) / 255).astype(np.float32); VUELTA = a_srgb(np.arange(8192) / 8191).astype(np.float32); LADO = 1024 if o_.boceto else LADO
def reducida(i):
    """la imagen a 2048 como mucho. Image.scale de Blender tarda medio minuto por textura; esto, un segundo"""
    if i not in chicas:
        w, h = i.size; k = max(1, w // LADO); p = np.empty(w * h * 4, np.float32); i.pixels.foreach_get(p); p = p.reshape(h, w, 4)
        chicas[i] = sum(p[a::k, b::k] for a in range(k) for b in range(k)) / k**2 if k > 1 else p
    return chicas[i]
def nueva(nombre_, p, datos=False):
    i = bpy.data.images.new(nombre_, p.shape[1], p.shape[0], alpha=False); i.colorspace_settings.name = 'Non-Color' if datos else 'sRGB'; i.pixels.foreach_set(np.ascontiguousarray(p, np.float32).ravel()); o_.boceto or i.pack(); return i
def foto(i):
    """la textura en lineal"""
    if i not in fotos: fotos[i] = TABLA[(np.clip(reducida(i)[..., :3], 0, 1) * 255 + .5).astype(np.uint8)]
    return fotos[i]
def nodo(m, tipo): return next((n for n in m.node_tree.nodes if n.type == tipo), None)
def imagen_color(m):
    b = nodo(m, 'BSDF_PRINCIPLED'); e = b.inputs['Base Color'].links if b else (); return e[0].from_node if e and e[0].from_node.type == 'TEX_IMAGE' and e[0].from_node.image else None
puro = lambda c: .6 * (A(c) - min(c) * (1 - min(c))); luces = {}; hechos, propias, originales, copias = set(), set(), {}, {}; L = np.float32([.2126, .7152, .0722])
for x in puestas:
    for hueco, m in enumerate(x.o.data.materials):
        if m not in originales: originales[m] = limpio(m.name)
        n = originales[m]; g = GRUPO.get(n); c = color_de(x.sitio, n); clave = (x.traje, n, c); usado = trajes[x.traje].get(m)
        if clave in copias: x.o.data.materials[hueco] = copias[clave]; continue
        m = m.copy(); x.o.data.materials[hueco] = copias[clave] = m; hechos.add(m); b = nodo(m, 'BSDF_PRINCIPLED'); m.name = f'{x.traje}_{n}' + (f'_{x.sitio}' if any(k.startswith(x.sitio + '.') and k.split('.')[1] in (n, g) for k in tonos) else '')
        if g == 'luz' and b: e = b.inputs['Emission Color']; luces[m] = puro(e.default_value[:3])
        if not c or not b or (g == 'piel' and c == BASE['piel']): continue
        c = tono(c).astype(np.float32)
        if g == 'luz': c = c / max(c.max(), .01); luces[m] = c * luces[m].max(); e.default_value = (*(c * max(e.default_value[:3])), 1); m.diffuse_color = e.default_value; continue
        z = imagen_color(m); f = foto(z.image) if z else a_lineal([[b.inputs['Base Color'].default_value[:3]]]) * 0 + A(b.inputs['Base Color'].default_value[:3])
        if z: n_ = f.shape[0] // 256; k = f.reshape(256, n_, 256, n_, 3).mean((1, 3)); u = np.concatenate(usado or [np.zeros((1, 2))]); u = np.clip((u * 256).astype(int), 0, 255); media = k[u[:, 1], u[:, 0]].mean(0).astype(np.float32)
        else: media = f.reshape(-1, 3).mean(0)
        r = f * c / np.maximum(media, .01) if g == 'piel' else c * np.minimum(2.5, (f @ L / max(media @ L, .002))**.8)[..., None]; r = np.minimum(1., r)
        if z: p = np.ones((*r.shape[:2], 4), np.float32); p[..., :3] = VUELTA[(r * 8191 + .5).astype(np.int32)]; z.image = nueva(f'{nombre}_{m.name}', p); propias.add(z.image)
        else: b.inputs['Base Color'].default_value = (*r.reshape(-1, 3)[0], 1)
cambio = {}
for m in hechos:
    for n in m.node_tree.nodes:
        i = getattr(n, 'image', None)
        if n.type != 'TEX_IMAGE' or not i or i in propias or max(i.size) <= LADO: continue
        if i not in cambio: cambio[i] = nueva(i.name + '_2048', reducida(i), i.colorspace_settings.name != 'sRGB')
        n.image = cambio[i]
marca('colores')

# --- el arma, atada a la mano. Con espadas dobles, otra igual en la izquierda
for l, agarre in agarres.items() if arma != 'ninguna' else ():
    antes = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(RAIZ, 'salida', 'armas', arma + '.glb')); nuevos = [o for o in bpy.data.objects if o not in antes]; sobran = [o for o in nuevos if o.type != 'MESH']; bpy.context.view_layer.update(); k = np.linalg.norm(H['middle_01_r'] - H['hand_r']) / np.linalg.norm(H0['middle_01_r'] - H0['hand_r'])
    agarre.translation *= k; mano = rig.data.bones['hand_' + l].matrix_local @ agarre
    for o in [o for o in nuevos if o.type == 'MESH']:
        o.data = o.data.copy(); o.data.transform(mano @ o.matrix_world); o.parent = rig; o.matrix_parent_inverse = Matrix(); o.matrix_basis = Matrix(); o.name = o.data.name = 'arma' if l == 'r' else 'arma_izquierda'; o.vertex_groups.clear(); o.vertex_groups.new(name='hand_' + l).add(range(len(o.data.vertices)), 1., 'REPLACE'); z = o.modifiers.new('Armature', 'ARMATURE'); z.object = rig
        for m in o.data.materials: m.name = 'arma_' + limpio(m.name)
    for o in sobran: bpy.data.objects.remove(o)

# --- guardar
bpy.data.orphans_purge(do_recursive=True); obs = [rig] + [o for o in escena.objects if o.type == 'MESH' and o.parent == rig]
for x in puestas: x.o.name = x.o.data.name = x.nombre
bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in obs]; bpy.context.view_layer.objects.active = rig; escena.frame_set(0)
triangulos = sum(len(f.vertices) - 2 for o in obs if o.type == 'MESH' for f in o.data.polygons); vista = os.path.join(RAIZ, 'salida', 'vistas', 'personajes', nombre + '.png')
def cuenta():
    for x in puestas:      # lo ancho que queda el casco para sus hombros, comparado con el traje original
        if x.sitio == 'cabeza': k = x.ancho[1] / x.ancho[0] / HOMBROS; print(f'PIEZAS casco {x.nombre}: {x.ancho[1] * 100:.0f} cm, {(k - 1) * 100:+.0f} % respecto a sus hombros' + (' GRANDE' if k > 1.05 else ''))
    print(f'PERSONAJE {nombre}: {informe((B0 + D)[:CUERPO], H, q["sexo"], cab[cab < CUERPO])}'); print(f'PIEZAS {len(puestas)} de armadura y {triangulos} triángulos en total, {time.time() - reloj:.0f} s (' + ', '.join(f'{a} {b:.0f}' for a, b in etapas) + ')'); print(f'  {vista}')
marca('montaje')
if not o_.boceto: bpy.ops.wm.save_as_mainfile(filepath=base + '.blend', compress=True); marca('blend')
from creador_lamina import lamina
modo = ficha.get('estilo') or next((e for e, x in LUCHAS.items() if e != 'espada' and arma in x['armas'] and arma not in LUCHAS['espada']['armas'] and arma != 'ninguna'), None); poses = None
if modo:      # en guardia, golpeando y corriendo como pelea en el juego (three/herramientas/posturas.mjs)
    p_ = json.load(open(os.path.join(RAIZ, 'salida', 'web', 'piezas', 'posturas.json'), encoding='utf-8')); poses = (p_['estilos'][modo], float(H['pelvis'][2]) / p_['alto'], {'lanza': 1.8, 'mandoble': 1.45, 'hacha': 1.3}.get(modo, 1.2))
lamina(rig, float((B0 + D)[:CUERPO, 2].max()), vista, o_.lamina, poses=poses); marca('lámina')
if o_.boceto: cuenta(); sys.exit(0)
# en los motores un neón muy fuerte se lava a blanco: al exportar va más puro y más bajo, como en armadura_salida.py. El .blend ya está guardado
for m, c in luces.items(): b = nodo(m, 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (0, 0, 0, 1); b.inputs['Emission Color'].default_value = (*np.maximum(c, 0), 1); b.inputs['Emission Strength'].default_value = 1.
for o in obs:      # si no, Blender deforma todas las mallas en cada fotograma de cada animación y tarda el triple. El esqueleto se exporta igual
    for m_ in o.modifiers: m_.show_viewport = False
bpy.ops.export_scene.gltf(filepath=base + '.glb', use_selection=True, export_animation_mode='NLA_TRACKS', export_force_sampling=False, export_def_bones=False, export_extras=True, export_image_format='JPEG', export_image_quality=88, export_tangents=False)
bpy.ops.export_scene.fbx(filepath=base + '.fbx', use_selection=True, object_types={'ARMATURE', 'MESH'}, add_leaf_bones=False, mesh_smooth_type='FACE', path_mode='COPY', embed_textures=True, bake_anim=True, bake_anim_use_all_actions=False, bake_anim_use_nla_strips=True, primary_bone_axis='Y', secondary_bone_axis='X', axis_forward='-Z', axis_up='Y')
marca('glb y fbx'); cuenta()
for x in ('blend', 'glb', 'fbx'): print(f'  {base}.{x}  {os.path.getsize(base + "." + x) / 1e6:.1f} MB')
