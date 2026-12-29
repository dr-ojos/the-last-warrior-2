"""Mundo abierto de 4 × 4 km alrededor del Distrito de la Luna Roja.
Uso: sh taller.sh mundo [datos|texturas|modelos]...   (sin nada, las tres partes)
  datos      relieve, agua, caminos, colocación de piezas y plantas, luces y mapa  →  three/public/mundo
  texturas   capas del kit, hojas y suelos                                         →  three/public/mundo
  modelos    las piezas y el terreno en .blend, .glb y .fbx                        →  salida/entornos
El relieve se guarda en una carpeta temporal con la huella de sus scripts, para no repetirlo si no cambian."""
import gzip, hashlib, json, math, os, pickle, sys, tempfile, time
import bpy
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.dirname(os.path.dirname(AQUI)); sys.path.insert(0, AQUI)
import mundo_relieve, mundo_texturas, mundo_ciudad, mundo_pueblo, mundo_flora, mundo_trazado
from mundo_base import *
from mundo_flora import HOJAS
from mundo_kit import CAPA, METROS, PIEZAS
WEB, SALIDA = f'{RAIZ}/three/public/mundo', f'{RAIZ}/salida/entornos'
BOSQUE = os.environ.get('BOSQUE', os.path.join(os.path.dirname(RAIZ), 'SoloWarriors/arpg/public/bosque'))      # hojas, corteza y hierba del mundo abierto de SoloWarriors: solo se leen
SUELOS = ['cesped', 'hojarasca', 'roca', 'tierra', 'arena', 'asfalto', 'acera', 'losa']
PRIMERA_HOJA, PRIMER_SUELO = 18, 18 + len(HOJAS); CAPAS_WEB = PRIMER_SUELO + len(SUELOS); LADO_CAPA = 512
partes = [a for a in (sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else [])] or ['datos', 'texturas', 'modelos']
t0 = time.time(); dice = lambda *a: print('  /', *a, f'{time.time() - t0:.0f} s', flush=True)
os.makedirs(WEB, exist_ok=True); os.makedirs(SALIDA, exist_ok=True)


def guarda(nombre, datos):
    b = gzip.compress(datos if isinstance(datos, bytes) else np.ascontiguousarray(datos).tobytes(), 7, mtime=0)
    with open(f'{WEB}/{nombre}.bin', 'wb') as f: f.write(b)
    dice(nombre, f'{len(b) / 1e6:.2f} MB')


def delta(m):
    """Alturas de 16 bits como diferencia con el vecino, bytes altos y bajos por separado: se comprimen a la cuarta parte."""
    d = m.astype(np.uint16).copy(); d[:, 1:] -= m[:, :-1].astype(np.uint16); d[1:, 0] -= m[:-1, 0].astype(np.uint16)
    return np.concatenate([(d >> 8).astype(np.uint8).ravel(), (d & 255).astype(np.uint8).ravel()])


def relieve():
    h = hashlib.sha1(b''.join(open(f'{AQUI}/{n}.py', 'rb').read() for n in ('mundo_base', 'mundo_relieve'))).hexdigest()[:16]; ruta = f'{tempfile.gettempdir()}/mundo-relieve-{h}.pkl'
    if os.path.exists(ruta):
        with open(ruta, 'rb') as f: return pickle.load(f)
    m = mundo_relieve.construye()
    with open(ruta, 'wb') as f: pickle.dump(m, f, 4)
    return m


def capa_web(k): return k if k < 100 else PRIMERA_HOJA + k - 100


def malla(p):
    """Une las capas de una pieza: primero lo macizo y después las hojas."""
    d = p.datos(); nv = len(d['v']); capa = np.zeros(nv, np.uint8); mac, hoj = [], []; uv = d['uv'].copy()
    for k, t in d['i'].items():
        c = CAPA[k]; capa[t.ravel()] = capa_web(c); (hoj if c >= 100 else mac).append(t.ravel())
        if c >= 100: q = np.unique(t); a = c - 100; uv[q] = uv[q] * [4, 3] - [a % 4, a // 4]
    return d, uv, capa, np.concatenate(mac) if mac else np.zeros(0, np.int32), np.concatenate(hoj) if hoj else np.zeros(0, np.int32)


def catalogo():
    V, I, cat = [], [], []; nv = ni = 0; forma = np.dtype([('p', '<f4', 3), ('n', 'i1', 4), ('uv', '<f4', 2), ('c', 'u1', 4), ('k', 'u1', 4)])
    for p in PIEZAS.values():
        d, uv, capa, mac, hoj = malla(p); v = np.zeros(len(d['v']), forma); alto = max(.5, d['v'][:, 1].max()); v['p'] = d['v']; v['n'][:, :3] = np.clip(np.round(d['n'] * 127), -127, 127); v['uv'] = uv; v['c'] = np.clip(np.sqrt(np.clip(d['c'], 0, 1)) * 255 + .5, 0, 255)
        v['k'][:, 0] = capa; v['k'][:, 1] = np.clip(d['v'][:, 1] / alto, 0, 1) * 255; V.append(v); I += [mac, hoj]; g = lambda t: [[round(float(x), 3) for x in q] for q in t]
        cat.append(dict(n=p.nombre, g=p.grupo, r=round(float(np.hypot(d['v'][:, 0], d['v'][:, 2]).max()), 2), y=[round(float(d['v'][:, 1].min()), 2), round(float(d['v'][:, 1].max()), 2)], v=[nv, len(v)], i=[ni, len(mac), len(hoj)], s=g(p.suelos), c=g(p.cajas), l=g(p.luces), o=int(p.sombra)))
        nv += len(v); ni += len(mac) + len(hoj)
    V, I = np.concatenate(V), np.concatenate(I).astype('<u4'); guarda('kit', np.array([len(V), len(I)], '<u4').tobytes() + V.tobytes() + I.tobytes()); return cat


def datos():
    m = relieve(); dice('relieve'); mundo_relieve.CAMINOS.update(mundo_trazado.CALLEJAS); mundo_relieve.traza_caminos(m); dice('caminos')
    t = mundo_trazado.compone(m, PIEZAS); dice('trazado', len(t.filas), 'piezas', len(t.plantas), 'plantas'); h = m['h']; cat = catalogo()
    guarda('alturas', delta(np.clip(np.round((h + 100) * 100), 0, 65535))); guarda('nivel', delta(np.clip(np.round((m['nivel'] + 100) * 100), 0, 65535)))
    sdf = lambda d, k=16: np.clip(np.round(128 + d * k), 0, 255).astype(np.uint8)                          # ± 8 m alrededor del borde
    guarda('trazos', np.stack([sdf(t.urbana), sdf(m['camino']), sdf(t.losa), sdf(m['ciudad'])], 0))
    guarda('suelos', np.stack([(t.sombra * 255).astype(np.uint8), (difumina(t.campo.astype(np.float32), 1) * 255).astype(np.uint8), sdf(t.hierro), sdf(m['agua'], 8)], 0))
    f = np.clip(np.round(m['flujo'] * 100 + 128), 0, 255).astype(np.uint8); guarda('flujo', f[:, ::2, ::2])
    L = t.luces(); guarda('luces', np.moveaxis((np.sqrt(np.clip(difumina(L, 1) / 4, 0, 1)) * 255).astype(np.uint8), 2, 0)); dice('luces', t.n_luces)
    # piezas y plantas, ya en coordenadas del juego
    a = np.array(t.filas, np.float64); x, z = a_mundo(a[:, 1], a[:, 2]); P = np.column_stack([a[:, 0], x, a[:, 3], z, a[:, 4], a[:, 5], a[:, 6], a[:, 7], a[:, 8]]).astype('<f4'); guarda('piezas', P)
    nombres = {n: i for i, n in enumerate(PIEZAS)}; r = np.random.default_rng(77); B = np.zeros(len(t.plantas), np.dtype([('t', 'u1'), ('g', 'u1'), ('k', 'u1'), ('q', 'u1'), ('x', '<u2'), ('z', '<u2')])); especies = []; indice = {}
    for j, (tipo, e, s, k, az) in enumerate(t.plantas):
        n = str(tipo); n = n if n in nombres else f'{n}_{1 + int(az * 2)}' if f'{n}_2' in nombres else f'{n}_1'
        if n not in indice: indice[n] = len(especies); especies.append([nombres[n], nombres.get(n + '_l', nombres[n])])
        B[j] = (indice[n], int(r.integers(256)), min(255, int(k * 128)), int(r.integers(256)), int((s + LADO / 2) * 16), int((LADO / 2 - e) * 16))
    celda = (B['z'] >> 10).astype(int) * 64 + (B['x'] >> 10); orden = np.argsort(celda, kind='stable'); guarda('naturaleza', np.bincount(celda, minlength=4096).astype('<u4').tobytes() + B[orden].tobytes())
    c1 = lambda v: round(float(v), 1); aqui = lambda e, s: [c1(v) for v in a_mundo(e, s)]
    zonas = [dict(id=k, nombre=n, x=aqui(e, s)[0], z=aqui(e, s)[1], r=r_, y=c1(t.alto(e, s))) for k, (n, e, s, r_, _) in mundo_relieve.ZONAS.items()]
    batallas = [dict(nombre=n, x=aqui(e, s)[0], z=aqui(e, s)[1], r=c1(r_), rivales=v, y=c1(t.alto(e, s) if y is None else y)) for n, e, s, r_, v, y in t.batallas]
    caminos = [dict(nombre=n, r=l['radio'], p=[aqui(*q[:2]) for q in l['puntos'][::4]] + [aqui(*l['puntos'][-1][:2])]) for n, l in m['lineas'].items()] + [dict(nombre=n, r=c1(r_), p=[aqui(*p), aqui(*q)]) for p, q, r_, n in t.calles]
    with open(f'{WEB}/mundo.json', 'w') as f: json.dump(dict(lado=LADO, paso=PASO, n=N, centro=[CX, CZ], mar=MAR, viejo=list(mundo_trazado.VIEJO), bocas=mundo_trazado.BOCAS, capas=dict(total=CAPAS_WEB, hojas=PRIMERA_HOJA, suelos=PRIMER_SUELO, lado=LADO_CAPA), piezas=cat, especies=especies, zonas=zonas, batallas=batallas, caminos=caminos), f, ensure_ascii=False, separators=(',', ':'))
    with open(f'{SALIDA}/mundo_colocacion.json', 'w') as f: json.dump(dict(ejes='metros, Y arriba; giro en radianes alrededor de Y', piezas=[[cat[int(q[0])]['n'], *(round(float(v), 3) for v in q[1:8])] for q in P]), f, separators=(',', ':'))
    png(f'{SALIDA}/mundo_alturas.png', np.clip(np.round((h + 100) * 100), 0, 65535).astype(np.uint16)); mapa(m, t); dice('mapa')
    with open(f'{tempfile.gettempdir()}/mundo-terreno.pkl', 'wb') as f: pickle.dump((h[::4, ::4], t.sombra[::4, ::4], m['camino'][::4, ::4], t.urbana[::4, ::4]), f, 4)
    print(f'ARENA mundo: {len(P)} piezas, {len(B)} plantas y rocas, {len(t.edif)} edificios, {sum("escalera" in d for d in t.edif)} con escalera a la terraza, {t.puentes} pasarelas, {len(batallas)} campos de batalla')


def mapa(m, t):
    """Mapa general de 1024 px, para la tecla G y para la documentación."""
    h = m['h']; gy, gx = np.gradient(h, PASO); luz = np.clip((.62 - gx * .5 - gy * .5) / np.sqrt(1 + gx ** 2 + gy ** 2) * 1.15, .15, 1.35)[..., None]; pone = lambda q, k: c.__setitem__(q, k)
    c = np.stack([.17 + .0010 * h, .25 + .0008 * h, .19 + .0010 * h], -1); r = suave(.75, 1.1, np.hypot(gx, gy))[..., None]; c = c * (1 - r) + np.array([.36, .37, .42]) * r; c = mezcla(c, np.array([.06, .15, .12]), t.sombra[..., None] * .75)
    pone(m['ciudad'] < 0, (.24, .24, .31)); pone(t.hierro < 0, (.29, .26, .27)); pone(t.campo, (.26, .33, .22)); c = c * luz; w = (m['nivel'] > h + .05)[..., None]; p = np.clip((m['nivel'] - h) / 5, 0, 1)[..., None]
    c = np.where(w, np.array([.14, .33, .42]) * (1 - p) + np.array([.035, .085, .16]) * p, c); pone(t.arroz, (.17, .34, .40)); pone(m['camino'] < 0, (.66, .55, .40)); pone(t.urbana < 0, (.10, .10, .15)); pone(t.losa < 0, (.48, .46, .44)); pone(t.tapa, (.42, .23, .24))
    e0, e1, s0, s1 = mundo_trazado.VIEJO; q = (E > e0) & (E < e1) & (S > s0) & (S < s1); c[q] = (.30, .12, .19); a = np.clip(c[:2048, :2048], 0, 1); a = (a[::2, ::2] + a[1::2, ::2] + a[::2, 1::2] + a[1::2, 1::2]) / 4; imagen(f'{WEB}/mapa.webp', a, 82)


def imagen(ruta, a, calidad=86):
    """Guarda una matriz (fila 0 arriba) en WebP sin gestión de color."""
    if a.shape[2] == 3: a = np.dstack([a, np.ones(a.shape[:2])])
    i = bpy.data.images.new('hoja', a.shape[1], a.shape[0], alpha=True, float_buffer=False); i.colorspace_settings.name = 'sRGB'; i.alpha_mode = 'CHANNEL_PACKED'; i.pixels.foreach_set(np.ascontiguousarray(a[::-1], np.float32).ravel()); i.file_format = 'WEBP'; i.save(filepath=ruta, quality=calidad); bpy.data.images.remove(i); dice(os.path.basename(ruta), f'{os.path.getsize(ruta) / 1e6:.2f} MB')


def foto(nombre):
    i = bpy.data.images.load(f'{BOSQUE}/{nombre}.webp'); i.alpha_mode = 'CHANNEL_PACKED'; a, l = i.size; p = np.empty(a * l * 4, np.float32); i.pixels.foreach_get(p); bpy.data.images.remove(i); p = p.reshape(l, a, 4)[::-1]; fy, fx = l // LADO_CAPA, a // LADO_CAPA
    return p.reshape(LADO_CAPA, fy, LADO_CAPA, fx, 4).mean((1, 3))


def suelo(nombre):
    """Suelos propios: tierra, arena, asfalto, acera y losa. Color ya definitivo, en sRGB."""
    from mundo_texturas import U, V, celdas, filas, niebla, empaca
    f, g, m = niebla(6, 101, 6), niebla(56, 102, 3), niebla(3, 107, 4); ao = 1 + 0 * U; rug = .9 + 0 * U; k = lambda c, *t: np.stack([c * q for q in t], -1)
    if nombre == 'tierra': d, r = celdas(22, 111, None, .9); pi = suave(.62, .8, r) * suave(.04, .2, d); c = k(.40 + .16 * (f - .5) + .07 * (g - .5) + .13 * pi, 1.05, .86, .66); alt = f * 1.4 + g * .4 + pi * .9
    elif nombre == 'arena': o = np.sin((V * 9 + (f - .5) * 2.4) * 2 * np.pi) * .5 + .5; c = k(.60 + .07 * (f - .5) + .05 * o + .05 * (g - .5), 1.04, .93, .74); alt = o * .8 + g * .25
    elif nombre == 'asfalto': d, r = celdas(5, 121, None, .9); gr = suave(.03, .0, d + (g - .5) * .05) * suave(.5, .62, m); c = k(.27 + .07 * (f - .5) + .13 * (g - .5) - .12 * gr, .97, .98, 1.05); alt = g * .7 - gr * 1.2; rug = .74 - .22 * suave(.5, .7, m); ao = 1 - .5 * gr
    elif nombre == 'acera': d, r, _, _ = filas(4, 4, 131, 0); j = suave(.8, 2.6, d); man = suave(.55, .75, m); c = k((.46 + .07 * (r - .5) + .09 * (f - .5) + .05 * (g - .5) - .07 * man) * (.6 + .4 * j), .99, .99, 1.03); alt = j * .9 + g * .2; ao = .6 + .4 * j; rug = .78 - .2 * man
    else:
        uu, vv = (U + (niebla(5, 141, 3) - .5) * .05) % 1, (V + (niebla(5, 143, 3) - .5) * .05) % 1; d, r = celdas(6, 145, 6, .7, uu, vv); j = suave(.03, .11, d); mu = suave(.5, .7, m + .1 * g) * (1 - .6 * j)
        c = k((.45 + .15 * (r - .5) + .14 * (f - .5) + .05 * (g - .5)) * (.42 + .58 * j), 1, .985, .95) + mu[..., None] * np.array([-.06, .02, -.08]); alt = j * 1.5 + f * .5; ao = .45 + .55 * j; rug = .8 - .1 * f
    return empaca(np.clip(c, 0, 1), rug, alt, ao)


def capas():
    """Todas las capas de la web: el kit, roca y corteza, las hojas y los suelos. Relieve: normal XY y rugosidad."""
    C, R = [], []; lin = lambda q: np.where(q <= .04045, q / 12.92, ((q + .055) / 1.055) ** 2.4)
    for n, _ in mundo_texturas.CAPAS:
        a, b = (q / 255 for q in mundo_texturas.capa(n)); ao = 1 if n == 'ventana' else (.35 + .65 * b[..., 2:3]); C.append(np.dstack([a[..., :3] * ao, np.ones(a.shape[:2])])); R.append(np.dstack([b[..., :2], a[..., 3]]))
    for n in ('roca', 'corteza'): a, b = foto(n + '_color'), foto(n + '_relieve'); c = lin(a[..., :3]); c = c / c.mean() * .46; C.append(np.dstack([np.clip(c, 0, 1), np.ones(a.shape[:2])])); R.append(b[..., :3])
    for n in HOJAS: C.append(foto(n + '_color')); R.append(foto(n + '_relieve')[..., :3])
    for n in SUELOS:
        if n in ('cesped', 'hojarasca', 'roca'): a, b = foto(n + '_color'), foto(n + '_relieve'); C.append(np.dstack([a[..., :3], np.ones(a.shape[:2])])); R.append(b[..., :3])
        else: a, b = (q / 255 for q in suelo(n)); C.append(np.dstack([a[..., :3] * (.5 + .5 * b[..., 2:3]), np.ones(a.shape[:2])])); R.append(np.dstack([b[..., :2], a[..., 3]]))
    return C, R


def texturas():
    C, R = capas(); dice('capas', len(C)); filas = math.ceil(len(C) / 4); L = LADO_CAPA
    for nombre, H, q in (('color', C, 88), ('relieve', R, 90)):
        a = np.zeros((filas * L, 4 * L, H[0].shape[2]), np.float32); a[..., -1] = 1
        for k, c in enumerate(H): a[k // 4 * L:(k // 4 + 1) * L, k % 4 * L:(k % 4 + 1) * L] = c
        imagen(f'{WEB}/{nombre}.webp', a, q)


def modelos():
    """El kit en fila, cada pieza con su nombre, y el terreno a 8 m. Un material por capa con su textura, para Unreal y los visores."""
    bpy.ops.wm.read_factory_settings(use_empty=True); C, R = capas(); mats = {}; tmp = tempfile.mkdtemp()
    def material(k):
        if k in mats: return mats[k]
        nombre = next(n for n, i in CAPA.items() if capa_web(i) == k); mt = bpy.data.materials.new('mundo_' + nombre); mt.use_nodes = True; nt = mt.node_tree; bs = nt.nodes['Principled BSDF']; L = C[k]; i = bpy.data.images.new('mundo_' + nombre, LADO_CAPA, LADO_CAPA, alpha=True); i.pixels.foreach_set(np.ascontiguousarray(L[::-1], np.float32).ravel()); i.filepath_raw = f'{tmp}/{nombre}.png'; i.file_format = 'PNG'; i.save(); i.pack()
        tx, vc, mx = nt.nodes.new('ShaderNodeTexImage'), nt.nodes.new('ShaderNodeVertexColor'), nt.nodes.new('ShaderNodeMix'); tx.image = i; vc.layer_name = 'Color'; mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1
        nt.links.new(tx.outputs['Color'], mx.inputs['A']); nt.links.new(vc.outputs['Color'], mx.inputs['B']); nt.links.new(mx.outputs['Result'], bs.inputs['Base Color']); bs.inputs['Roughness'].default_value = .75
        if k >= PRIMERA_HOJA: nt.links.new(tx.outputs['Alpha'], bs.inputs['Alpha']); mt.surface_render_method = 'DITHERED'
        if nombre in ('luz', 'rotulo'): nt.links.new(mx.outputs['Result'], bs.inputs['Emission Color']); bs.inputs['Emission Strength'].default_value = 2
        mats[k] = mt; return mt
    x = z = fila = 0; gris = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.clip(c, 1e-9, None) ** (1 / 2.4) - .055)
    for p in PIEZAS.values():
        d, uv, capa, mac, hoj = malla(p); t = np.concatenate([mac, hoj]).reshape(-1, 3); me = bpy.data.meshes.new(p.nombre); v = d['v'][:, [0, 2, 1]] * [1, -1, 1]; me.from_pydata(v.tolist(), [], t.tolist()); us = np.unique(capa); lista = {int(k): i for i, k in enumerate(us)}
        for k in us: me.materials.append(material(int(k)))
        me.polygons.foreach_set('material_index', [lista[int(c)] for c in capa[t[:, 0]]]); u = me.uv_layers.new(name='UVMap'); u.data.foreach_set('uv', (np.column_stack([uv[:, 0], 1 - uv[:, 1]])[t.ravel()]).astype(np.float32).ravel()); co = me.color_attributes.new('Color', 'FLOAT_COLOR', 'POINT'); col = d['c'].copy(); col[:, :3] = np.clip(col[:, :3] * 2 * col[:, 3:4], 0, 1); col[:, 3] = 1; co.data.foreach_set('color', col.astype(np.float32).ravel())
        me.normals_split_custom_set_from_vertices((d['n'][:, [0, 2, 1]] * [1, -1, 1]).tolist()); o = bpy.data.objects.new(p.nombre, me); r = float(np.abs(d['v'][:, [0, 2]]).max()); 
        if x + 2 * r > 420: x = 0; z += fila + 4; fila = 0
        o.location = (x + r, -(z + r), 0); x += 2 * r + 3; fila = max(fila, 2 * r); bpy.context.collection.objects.link(o)
    ruta = f'{tempfile.gettempdir()}/mundo-terreno.pkl'
    if os.path.exists(ruta):
        h, so, ca, ur = pickle.load(open(ruta, 'rb')); n = h.shape[0]; e = np.arange(n) * PASO * 4 - LADO / 2; ee, ss = np.meshgrid(e, e); wx, wz = a_mundo(ee, ss); i = (np.arange(n - 1)[:, None] * n + np.arange(n - 1)); q = np.stack([i, i + 1, i + n + 1, i + n], -1).reshape(-1, 4); me = bpy.data.meshes.new('terreno'); me.from_pydata(np.column_stack([wx.ravel(), -wz.ravel(), h.ravel()]).tolist(), [], q[:, ::-1].tolist())
        gy, gx = np.gradient(h, PASO * 4); c = np.stack([.06 + 0 * h, .09 + 0 * h, .045 + 0 * h], -1); c = mezcla(c, np.array([.03, .06, .025]), so[..., None]); c = mezcla(c, np.array([.14, .14, .15]), suave(.7, 1.1, np.hypot(gx, gy))[..., None]); c[ca < 0] = (.2, .15, .09); c[ur < 0] = (.03, .03, .035); co = me.color_attributes.new('Color', 'FLOAT_COLOR', 'POINT'); co.data.foreach_set('color', np.dstack([c, np.ones(h.shape)]).astype(np.float32).ravel())
        mt = bpy.data.materials.new('mundo_terreno'); mt.use_nodes = True; vc = mt.node_tree.nodes.new('ShaderNodeVertexColor'); vc.layer_name = 'Color'; mt.node_tree.links.new(vc.outputs['Color'], mt.node_tree.nodes['Principled BSDF'].inputs['Base Color']); me.materials.append(mt); o = bpy.data.objects.new('terreno', me); o.location = (0, 0, 0); bpy.context.collection.objects.link(o)
    base = f'{SALIDA}/mundo'; dice('escena'); bpy.ops.wm.save_as_mainfile(filepath=base + '.blend', compress=True); bpy.ops.export_scene.gltf(filepath=base + '.glb', export_vertex_color='ACTIVE', export_animations=False, export_image_format='WEBP', export_image_quality=80); dice('glb')
    bpy.ops.export_scene.fbx(filepath=base + '.fbx', object_types={'MESH'}, mesh_smooth_type='FACE', path_mode='COPY', embed_textures=True, colors_type='LINEAR', bake_anim=False, axis_forward='-Z', axis_up='Y'); dice('fbx')
    print('ARENA', base, len(PIEZAS), 'piezas', sum(len(o.data.loop_triangles) or len(o.data.polygons) for o in bpy.data.objects), 'caras')


for p in partes: {'datos': datos, 'texturas': texturas, 'modelos': modelos}[p]()
