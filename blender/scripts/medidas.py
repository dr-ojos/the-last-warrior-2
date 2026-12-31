"""Ajusta un cuerpo recién creado a las medidas de una lámina, sin perder ni el esqueleto ni los pesos. Lo usa personaje.py con --medidas <archivo.json>.

  {"medidas": {"tronco": .93, "muslo": 1, "pierna": 1, "brazo": 1, "antebrazo": 1, "cuello": 1, "hombros": 1, "caderas": 1, "torax": 1, "cabeza": 1, "rostro": 1, "barbilla": 1,
               "nuca": [ancho, fondo, y],                     estrecha y acorta el cráneo de las orejas hacia atrás, sin tocar la cara; y, desde dónde, en metros sobre el hueso de la cabeza
               "cuello_recto": .036,                            media anchura del cuello, igual de abajo arriba
               "tacon": .075,                                   metros que sube el talón: el tobillo se inclina y los dedos siguen planos
               "ancho": [[z, media anchura, medio fondo], ...]  del tronco, en metros y ya con el tronco escalado, de abajo arriba
               "grosor": {"thigh": [[t, factor], ...]}}}        de brazos y piernas: t va de 0, en la raíz del hueso, a 1

Largos relativos a los del cuerpo. Se deforma con los mismos pesos con que luego se mueve, así que no se abren costuras.
"""
import json
import bpy, numpy as np
import rostro      # la carpeta de scripts ya está en la ruta
LADOS = ('_l', '_r'); DEDOS = ('index', 'middle', 'ring', 'pinky', 'thumb')
def d_boca(H, V):
    """altura de la boca sobre el arranque de la cabeza, con las proporciones del guerrero"""
    return float(np.interp(1.632, [1.57208, 1.67258, 1.83003], [H['neck_01'][2], H['head'][2], V[:, 2].max()]) - H['head'][2])
def aplica(cuerpo, rig, ruta):
    m = json.load(open(ruta))['medidas']; H = {b.name: np.array(b.head_local, float) for b in rig.data.bones}; T = {b.name: np.array(b.tail_local, float) for b in rig.data.bones}; padre = {b.name: b.parent.name if b.parent else None for b in rig.data.bones}; orden = [b.name for b in rig.data.bones]
    base = lambda n: n[:-2] if n.endswith(LADOS) else n
    # largo de cada hueso: cuánto se aleja su articulación de la de su padre
    def paso(n):
        v = H[n] - H[padre[n]]; b = base(n); k = np.ones(3)
        if b in ('spine_01', 'spine_02', 'spine_03'): k = k * m.get('tronco', 1)
        elif b == 'neck_01': k = k * m.get('tronco', 1)
        elif b == 'clavicle': k = np.array([m.get('hombros', 1), 1, m.get('tronco', 1)])
        elif b == 'upperarm': k = np.array([m.get('hombros', 1), 1, 1.])
        elif b == 'thigh': k = np.array([m.get('caderas', 1), 1, 1.])
        elif b == 'head': k = k * m.get('cuello', 1)
        elif b in ('lowerarm', 'hand', 'calf', 'foot'): k = k * m.get({'lowerarm': 'brazo', 'hand': 'antebrazo', 'calf': 'muslo', 'foot': 'pierna'}[b], 1)
        elif b.startswith(DEDOS): k = k * m.get('mano', 1)
        return v * k
    # el pie gira sobre la bola hasta que el talón sube lo pedido; los dedos quedan como estaban
    giros = {}; tac = m.get('tacon', 0.)
    for l in LADOS:
        v = H['ball' + l] - H['foot' + l]; h = np.hypot(v[0], v[1]); L = np.linalg.norm(v); a0 = np.arctan2(-v[2], h); a1 = np.arcsin(min(.97, (-v[2] + tac) / L)); eje = np.cross(v / L, [0, 0, -1.]); eje /= np.linalg.norm(eje); giros['foot' + l] = (eje, a1 - a0)
    def gira(v, eje, a): v = np.asarray(v, float); return v * np.cos(a) + np.cross(eje, v) * np.sin(a) + eje * (v @ eje)[..., None] * (1 - np.cos(a)) if v.ndim > 1 else v * np.cos(a) + np.cross(eje, v) * np.sin(a) + eje * (v @ eje) * (1 - np.cos(a))
    N = {}
    for n in orden:
        p = padre[n]
        if p is None: N[n] = H[n].copy(); continue
        v = paso(n); N[n] = N[p] + (gira(v, *giros[p]) if p in giros else v)
    sube = np.mean([H['ball' + l][2] - N['ball' + l][2] for l in LADOS])
    for n in orden:
        if padre[n] is not None: N[n][2] += sube
    # la piel sigue a los huesos: cada uno lleva su giro y el estirón de su tramo
    V = np.array([v.co for v in cuerpo.data.vertices], float); nom = [g.name for g in cuerpo.vertex_groups]; W = np.zeros((len(V), len(nom)))
    for v in cuerpo.data.vertices:
        for g in v.groups: W[v.index, g.group] = g.weight
    W /= np.maximum(W.sum(1, keepdims=True), 1e-9); R = np.zeros_like(V); hijo = {'spine_01': 'spine_02', 'spine_02': 'spine_03', 'spine_03': 'neck_01', 'neck_01': 'head', 'pelvis': 'spine_01'}
    for l in LADOS: hijo |= {'upperarm' + l: 'lowerarm' + l, 'lowerarm' + l: 'hand' + l, 'thigh' + l: 'calf' + l, 'calf' + l: 'foot' + l, 'clavicle' + l: 'upperarm' + l, 'foot' + l: 'ball' + l}
    cab = m.get('cabeza', 1); man = m.get('mano', 1)
    for j, n in enumerate(nom):
        d = V - H[n]; b = base(n)
        if n in giros: d = gira(d, *giros[n])
        elif b == 'head': k = m.get('rostro', 1); zo = d[:, 2].max() * .26; zb = d_boca(H, V); kb = m.get('barbilla', k); baja = lambda z: np.where(z < zb, zo + (zb - zo) * k + (z - zb) * kb, np.where(z < zo, zo + (z - zo) * k, z)); alto = d[:, 2].max(); d[:, 2] = baja(d[:, 2]); d = d * cab * [m.get('ancho_cabeza', 1), 1, 1]; nx, ny, y0 = m.get('nuca', (1, 1, 0)); y0 = y0 * cab; t_ = np.clip((d[:, 1] - y0 + .045) / .09, 0, 1); t_ = t_ * t_ * (3 - 2 * t_); d[:, 0] *= 1 + (nx - 1) * t_; d[:, 1] = np.where(d[:, 1] > y0, y0 + (d[:, 1] - y0) * ny, d[:, 1])      # `rostro`: cuánto se acorta de los ojos al mentón
        elif b == 'hand' or b.startswith(DEDOS): d = d * man
        elif n in hijo:
            c = hijo[n]; e = H[c] - H[n]; L = np.linalg.norm(e); u = e / L; k = np.linalg.norm(N[c] - N[n]) / L; d = d + u * ((d @ u) * (k - 1))[:, None]
            if b == 'pelvis': d = V - H[n]; d[:, 0] *= m.get('caderas', 1)
            if b in ('spine_03', 'spine_02', 'clavicle', 'neck_01'): d[:, 0] *= m.get('torax', 1)
            if b in m.get('grosor', {}):
                t = np.clip((V - H[n]) @ u / L, -.1, 1.1); q = np.array(m['grosor'][b], float); f = np.interp(t, q[:, 0], q[:, 1]); a = u * (d @ u)[:, None]; d = a + (d - a) * f[:, None]
        R += W[:, [j]] * (N[n] + d)
    # tronco: media anchura y medio fondo a cada altura
    if m.get('ancho'):
        q = np.array(m['ancho'], float); tr = np.array([base(n).startswith(('spine', 'pelvis')) for n in nom]); w = W[:, tr].sum(1) + W[:, [i for i, n in enumerate(nom) if base(n) == 'thigh']].sum(1) * np.interp(R[:, 2], [q[0, 0] - .12, q[0, 0]], [0, 1]); z = R[:, 2]; si = W[:, tr | np.array([base(n) == 'thigh' for n in nom])].sum(1) > .6
        zs = np.linspace(q[0, 0], q[-1, 0], 40); med = np.array([[*np.abs(R[si & (np.abs(z - x) < .012)][:, 0]).max(keepdims=True), *R[si & (np.abs(z - x) < .012)][:, 1].min(keepdims=True), *R[si & (np.abs(z - x) < .012)][:, 1].max(keepdims=True)] for x in zs]); kern = np.array([1, 2, 3, 2, 1]) / 9; med = np.stack([np.convolve(np.pad(med[:, i], 2, 'edge'), kern, 'valid') for i in range(3)], 1)
        fx = np.interp(zs, q[:, 0], q[:, 1]) / med[:, 0]; fy = np.interp(zs, q[:, 0], q[:, 2]) * 2 / (med[:, 2] - med[:, 1]); fx, fy = np.clip(fx, .72, 1.3), np.clip(fy, .72, 1.3); cy = (med[:, 1] + med[:, 2]) / 2; dentro = np.interp(z, [q[0, 0] - .10, q[0, 0], q[-1, 0], q[-1, 0] + .06], [0, 1, 1, 0]) * np.clip(w, 0, 1)
        kx, ky, c = 1 + (np.interp(z, zs, fx) - 1) * dentro, 1 + (np.interp(z, zs, fy) - 1) * dentro, np.interp(z, zs, cy); R[:, 0] *= kx; R[:, 1] = c + (R[:, 1] - c) * ky
    if m.get('cuello_recto'):                              # el cuello sube recto hasta detrás de la oreja, sin abrirse hacia la mandíbula
        w = W[:, [nom.index('neck_01'), nom.index('head')]].sum(1); h = R[:, 2] - N['head'][2]; ax = np.abs(R[:, 0]); r = m['cuello_recto']; tope = np.interp(h, [-.115, -.090, -.050, -.004, .016, .030], [.075, r + .004, r, r, r + .012, .080]); t_ = np.clip((R[:, 1] + .080) / .018, 0, 1); t_ = t_ * t_ * (3 - 2 * t_) * np.clip((w - .3) / .4, 0, 1) * ((ax < .060) | (h < -.018)); R[:, 0] = np.where(ax > tope, np.sign(R[:, 0]) * (ax + (tope + (ax - tope) * .12 - ax) * t_), R[:, 0])
    cuerpo.data.vertices.foreach_set('co', R.astype(np.float32).ravel()); cuerpo.data.update()
    _c = np.array([any(g.group == cuerpo.vertex_groups['head'].index and g.weight > .5 for g in v.groups) for v in cuerpo.data.vertices]); _m = rostro.mide(np.array([v.co for v in cuerpo.data.vertices]), None, _c); rig['rostro'] = [1.592, _m['base'] + .002, 1.640, _m['boca'], 1.668, _m['nariz'], 1.7135, _m['ojos']]      # dónde quedan barbilla, boca, nariz y ojos: los trajes miden la cara con las alturas del guerrero (armadura_patrones.py)
    bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode='EDIT'); eb = rig.data.edit_bones; [setattr(b, 'use_connect', False) for b in eb]
    for n in orden:
        b = eb[n]; v = T[n] - H[n]; v = gira(v, *giros[n]) if n in giros else v; roll = b.matrix.to_3x3().col[2].copy(); b.head = N[n]; b.tail = N[hijo[n]] if n in hijo and np.linalg.norm(T[n] - H[hijo[n]]) < 2e-3 else N[n] + v; b.align_roll(roll)
    bpy.ops.object.mode_set(mode='OBJECT'); print('PERSONAJE a medida: pelvis', np.round(N['pelvis'], 3), 'alto', round(float(R[:, 2].max()), 3), 'suelo', round(float(R[:, 2].min()), 3))
