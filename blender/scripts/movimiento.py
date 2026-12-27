"""Lleva las animaciones de un esqueleto a otro sin torcerlo y deja la piel lista para doblarse.

Lo usa personaje.py. Todo se calcula en el espacio del personaje: Z arriba y el frente hacia -Y. Cuaterniones (w, x, y, z).

- Los brazos y las piernas se alinean por su bisagra, no solo por su dirección: así codo y rodilla doblan por su sitio.
- El tronco, las clavículas y los pies copian solo lo que se mueve respecto a su reposo.
- El giro de muñeca, hombro, cadera y tobillo se reparte en huesos de torsión con los nombres del maniquí de Unreal.
- Los pies nunca atraviesan el suelo, y apoyan planos cuando cargan peso.
"""
import numpy as np

# ------------------------------------------------------------------ cuaterniones
def qmul(a, b):
    a, b = np.broadcast_arrays(a, b); w, x, y, z = np.moveaxis(a, -1, 0); W, X, Y, Z = np.moveaxis(b, -1, 0)
    return np.stack([w * W - x * X - y * Y - z * Z, w * X + x * W + y * Z - z * Y, w * Y - x * Z + y * W + z * X, w * Z + x * Y - y * X + z * W], -1)
def qinv(q): return q * np.array([1., -1, -1, -1])
def qrot(q, v):
    v = np.asarray(v, float); f = np.broadcast_shapes(q.shape[:-1], v.shape[:-1]); q, v = np.broadcast_to(q, f + (4,)), np.broadcast_to(v, f + (3,)); u = q[..., 1:]; t = 2 * np.cross(u, v); return v + q[..., :1] * t + np.cross(u, t)
def qeje(eje, ang):
    ang = np.asarray(ang, float)[..., None] / 2; return np.concatenate([np.cos(ang), np.sin(ang) * np.broadcast_to(eje, ang.shape[:-1] + (3,))], -1)
def unidad(v): return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
def continuo(q):
    """evita saltos de signo entre un fotograma y el siguiente"""
    s = np.ones(len(q)); s[1:] = np.cumprod(np.where(np.sum(q[1:] * q[:-1], -1) < 0, -1, 1)); return q * s[:, None]
def qbase(x, y):
    """giro cuya base tiene X en `x` e Y lo más cerca posible de `y`"""
    x = unidad(np.asarray(x, float)); y = unidad(np.asarray(y, float) - x * np.dot(x, y)); m = np.stack([x, y, np.cross(x, y)], 1)
    k = np.argmax([m.trace(), m[0, 0], m[1, 1], m[2, 2]])
    if k == 0: q = [1 + m.trace(), m[2, 1] - m[1, 2], m[0, 2] - m[2, 0], m[1, 0] - m[0, 1]]
    elif k == 1: q = [m[2, 1] - m[1, 2], 1 + m[0, 0] - m[1, 1] - m[2, 2], m[0, 1] + m[1, 0], m[0, 2] + m[2, 0]]
    elif k == 2: q = [m[0, 2] - m[2, 0], m[0, 1] + m[1, 0], 1 - m[0, 0] + m[1, 1] - m[2, 2], m[1, 2] + m[2, 1]]
    else: q = [m[1, 0] - m[0, 1], m[0, 2] + m[2, 0], m[1, 2] + m[2, 1], 1 - m[0, 0] - m[1, 1] + m[2, 2]]
    return unidad(np.array(q, float))
def qentre(a, b):
    a, b = unidad(a), unidad(b); return unidad(np.concatenate([1 + np.sum(a * b, -1, keepdims=True), np.cross(a, b)], -1))
def torsion(q, eje):
    """ángulo que gira `q` alrededor de `eje`"""
    t = 2 * np.arctan2(q[..., 1:] @ eje, q[..., 0]); return (t + np.pi) % (2 * np.pi) - np.pi
def suave(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def gauss(x, sigma):
    r = int(3 * sigma + 1); k = np.exp(-.5 * (np.arange(-r, r + 1) / sigma) ** 2); k /= k.sum(); x = np.asarray(x, float); f = x.reshape(len(x), -1)
    p = np.pad(f, ((r, r), (0, 0)), 'edge'); return np.stack([np.convolve(p[:, i], k, 'valid') for i in range(f.shape[1])], 1).reshape(x.shape)
def doble(x, giro):
    """pasa de 30 a 60 fotogramas por segundo con una curva suave por los originales"""
    p = np.concatenate([2 * x[:1] - x[1:2], x, 2 * x[-1:] - x[-2:-1]]); m = (-p[:-3] + 9 * p[1:-2] + 9 * p[2:-1] - p[3:]) / 16
    r = np.empty((2 * len(x) - 1,) + x.shape[1:]); r[::2] = x; r[1::2] = m; return unidad(r) if giro else r

# ------------------------------------------------------------------ esqueletos
DEDOS = ('index', 'middle', 'ring', 'pinky', 'thumb')
TORSION = {}                                               # hueso: (el que gira, referencia, parte del giro que lleva)
for l in 'lr':
    TORSION |= {f'lowerarm_twist_02_{l}': (f'lowerarm_{l}', f'hand_{l}', .45), f'lowerarm_twist_01_{l}': (f'lowerarm_{l}', f'hand_{l}', .9), f'calf_twist_02_{l}': (f'calf_{l}', f'foot_{l}', .4), f'calf_twist_01_{l}': (f'calf_{l}', f'foot_{l}', .85)}
    TORSION |= {f'upperarm_twist_01_{l}': (f'upperarm_{l}', f'clavicle_{l}', .1), f'upperarm_twist_02_{l}': (f'upperarm_{l}', f'clavicle_{l}', .55), f'thigh_twist_01_{l}': (f'thigh_{l}', 'pelvis', .15), f'thigh_twist_02_{l}': (f'thigh_{l}', 'pelvis', .6)}

class Reposo:
    """posición y giro de cada hueso en reposo; `padre` por nombre"""
    def __init__(s, pos, giro, padre): s.pos, s.giro, s.padre = pos, giro, padre; s.orden = list(pos)
    def dir(s, a, b): return s.pos[b] - s.pos[a]
FRENTE = np.array([0., -1, 0])

def bisagras(origen, clips):
    """hacia dónde dobla cada codo y cada rodilla del esqueleto original, visto desde su reposo. El codo se mide en sus animaciones"""
    r = {}
    for l in 'lr':
        r[f'thigh_{l}'] = -FRENTE                          # la rodilla del maniquí mira al frente: medido, caminando se desvía 1°
        for a, b, c in ((f'upperarm_{l}', f'lowerarm_{l}', f'hand_{l}'),):
            suma = np.zeros(3)
            for g in clips:
                da, db = qmul(g[a], qinv(origen.giro[a])), qmul(g[b], qinv(origen.giro[b])); u, v = qrot(da, unidad(origen.dir(a, b))), qrot(db, unidad(origen.dir(b, c)))
                p = v - u * np.sum(u * v, -1, keepdims=True); n = np.linalg.norm(p, axis=-1); suma += (qrot(qinv(da), p) * (n > .4)[:, None]).sum(0)
            u = unidad(origen.dir(a, b)); suma -= u * np.dot(u, suma); r[a] = unidad(suma)
    return r

def alineacion(org, dst, bis):
    """giro que lleva el reposo del destino al del original, hueso a hueso"""
    q = {n: np.array([1., 0, 0, 0]) for n in dst.pos}
    for l in 'lr':
        for a, b, c in ((f'upperarm_{l}', f'lowerarm_{l}', f'hand_{l}'), (f'thigh_{l}', f'calf_{l}', f'foot_{l}')):
            pierna = a.startswith('thigh'); ua, ub = unidad(dst.dir(a, b)), unidad(dst.dir(b, c)); dob = -FRENTE if pierna else ub - ua * np.dot(ua, ub)      # hacia dónde dobla el cuerpo nuevo
            q[a] = qmul(qbase(org.dir(a, b), bis[a]), qinv(qbase(ua, dob)))
            q[b] = qmul(qbase(org.dir(b, c), bis[a]), qinv(qbase(ub, -FRENTE if pierna else dob)))
        m = f'hand_{l}'; canto = lambda e: e.pos[f'index_01_{l}'] - e.pos[f'pinky_01_{l}']; q[m] = qmul(qbase(org.dir(m, f'middle_01_{l}'), canto(org)), qinv(qbase(dst.dir(m, f'middle_01_{l}'), canto(dst))))
        for d in DEDOS:
            for i in (1, 2, 3):
                n, k = f'{d}_0{i}_{l}', min(i, 2); par = f'{d}_0{k}_{l}', f'{d}_0{k + 1}_{l}'; q[n] = qmul(qbase(org.dir(*par), canto(org)), qinv(qbase(dst.dir(*par), canto(dst)))) if d != 'thumb' else qmul(qentre(qrot(q[m], dst.dir(*par)), org.dir(*par)), q[m])
    return q

def cadena(dst, giro, cadera):
    """posiciones de todos los huesos a partir de sus giros y de la cadera"""
    p = {}
    for n in dst.orden:
        a = dst.padre[n]
        if n == 'pelvis': p[n] = cadera
        elif a is None: p[n] = np.broadcast_to(dst.pos[n], cadera.shape)
        else: p[n] = p[a] + qrot(giro[a], qrot(qinv(dst.giro[a]), dst.pos[n] - dst.pos[a]))
    return p

def pierna(giro, pos, a, b, c, meta):
    """dobla muslo y pierna para que el tobillo llegue a `meta` sin cambiar el plano de la rodilla"""
    A, B, C = pos[a], pos[b], pos[c]; l1, l2 = np.linalg.norm(B - A, axis=-1), np.linalg.norm(C - B, axis=-1); v = meta - A; d = np.clip(np.linalg.norm(v, axis=-1), abs(l1 - l2) + .02, (l1 + l2) * .999); u = unidad(v)
    viejo = unidad(C - A); g = qentre(viejo, u); rod = qrot(g, (B - A)); rod = rod - u * np.sum(rod * u, -1, keepdims=True); rod = unidad(rod); x = (l1 ** 2 - l2 ** 2 + d ** 2) / (2 * d); h = np.sqrt(np.maximum(l1 ** 2 - x ** 2, 0))
    B2 = A + u * x[:, None] + rod * h[:, None]; C2 = A + u * d[:, None]; g1 = qentre(qrot(g, B - A), B2 - A); giro[a] = unidad(qmul(g1, qmul(g, giro[a]))); g2 = qmul(g1, g); giro[b] = unidad(qmul(qentre(qrot(g2, C - B), C2 - B2), qmul(g2, giro[b])))

def dobla(dst, giro):
    """Gira muslo y brazo sobre sí mismos, y luego pierna y antebrazo, hasta que la articulación doble por su bisagra. Nada cambia de sitio."""
    for l in 'lr':
        for a, b, c, parte in ((f'thigh_{l}', f'calf_{l}', f'foot_{l}', .9), (f'upperarm_{l}', f'lowerarm_{l}', f'hand_{l}', .8)):
            ra, rb = unidad(dst.dir(a, b)), unidad(dst.dir(b, c)); d0 = -FRENTE if a[0] == 't' else rb - ra * np.dot(ra, rb)
            da, db = qmul(giro[a], qinv(dst.giro[a])), qmul(giro[b], qinv(dst.giro[b])); u, v = qrot(da, ra), qrot(db, rb); recta = np.sum(u * v, -1); peso = suave(np.degrees(np.arccos(np.clip(recta, -1, 1))), 12, 45) + 1e-4
            def angulo(eje, x, y): x = x - eje * np.sum(x * eje, -1, keepdims=True); y = y - eje * np.sum(y * eje, -1, keepdims=True); return np.arctan2(np.sum(np.cross(x, y) * eje, -1), np.sum(x * y, -1))
            def filtra(t): t = np.clip(np.unwrap(t), -1.25, 1.25); return parte * gauss(t * peso, 3) / gauss(peso, 3) * suave(gauss(peso, 3), 0, .5)
            giro[a] = qmul(qeje(u, filtra(angulo(u, qrot(da, d0), v))), giro[a])
            n0 = np.cross(ra, d0); giro[b] = qmul(qeje(v, filtra(angulo(v, qrot(db, n0), np.cross(u, v)))), giro[b])

def asienta(dst, giro, cadera, suela, fps):
    """Pies en el suelo. `suela`: puntos de apoyo en reposo de cada pie, {hueso: [puntos]}"""
    for l in 'lr':
        pie, bola, m, p = f'foot_{l}', f'ball_{l}', f'thigh_{l}', f'calf_{l}'
        def alturas():
            q = cadena(dst, giro, cadera); return q, np.stack([(q[h] + qrot(giro[h], qrot(qinv(dst.giro[h]), x - dst.pos[h])))[:, 2] for h in (pie, bola) for x in suela[h]], 1)
        q, h = alturas(); baja = h.min(1); v = np.linalg.norm(np.gradient(q[pie], axis=0), axis=-1) * fps
        carga = gauss(suave(-baja, -.075, -.03) * suave(-v, -1.5, -.5), fps * .025)                # cerca del suelo y casi quieto
        # la suela se tumba sobre el suelo cuando carga
        arriba = qrot(giro[pie], qrot(qinv(dst.giro[pie]), np.array([0, 0, 1.]))); plano = qentre(arriba, np.broadcast_to([0., 0, 1], arriba.shape)); k = (carga * suave(arriba[:, 2], .70, .93))[:, None]
        parcial = unidad(np.array([1., 0, 0, 0]) * (1 - k) + plano * k); giro[pie] = unidad(qmul(parcial, giro[pie])); giro[bola] = unidad(qmul(parcial, giro[bola]))
        rel = qmul(qinv(giro[pie]), giro[bola]); rel0 = qmul(qinv(dst.giro[pie]), dst.giro[bola]); s = np.sign(np.sum(rel * rel0, -1, keepdims=True)); rel = unidad(rel * s * (1 - k) + rel0 * k); giro[bola] = unidad(qmul(giro[pie], rel))
        q, h = alturas(); baja = h.min(1); sube = np.where(baja < 0, -baja, -baja * carga); sube = np.maximum(gauss(sube, fps * .02), -baja); pierna(giro, q, m, p, pie, q[pie] + np.stack([0 * sube, 0 * sube, sube], 1))

def reparte(dst, giro):
    """giro de los huesos de torsión"""
    for n, (h, ref, parte) in TORSION.items():
        if n not in dst.pos: continue
        fin = {'upperarm': 'lowerarm', 'thigh': 'calf', 'lowerarm': 'hand', 'calf': 'foot'}[h[:-2]] + h[-2:]; raiz = h.startswith(('upperarm', 'thigh')); a, b = (ref, h) if raiz else (h, ref)
        d = qmul(qinv(qmul(qinv(dst.giro[a]), dst.giro[b])), qmul(qinv(giro[a]), giro[b])); eje = qrot(qinv(dst.giro[b]), unidad(dst.dir(h, fin))); t = np.unwrap(torsion(d, eje)); t -= 2 * np.pi * np.round(np.median(t) / (2 * np.pi))
        largo = qrot(giro[h], qrot(qinv(dst.giro[h]), unidad(dst.dir(h, fin)))); w = qeje(largo, t * (parte - 1 if raiz else parte)); giro[n] = qmul(w, qmul(giro[h], qmul(qinv(dst.giro[h]), dst.giro[n])))

# ------------------------------------------------------------------ la piel
def pesos(V, caras, W, nombres, dst):
    """Suaviza los pesos en las zonas que doblan y reparte los de las extremidades entre sus huesos de torsión."""
    i = {n: k for k, n in enumerate(nombres)}; W = W / np.maximum(W.sum(1, keepdims=True), 1e-9); a = np.concatenate([[(f[k], f[(k + 1) % len(f)]) for k in range(len(f))] for f in caras]); a = np.unique(np.sort(a, 1), axis=0)
    # las costuras de la malla no existen aquí: cada punto se mezcla con sus vecinos reales
    grado = np.bincount(a.ravel(), minlength=len(V)).astype(float); fijo = [k for n, k in i.items() if n.startswith(DEDOS) or n.startswith(('hand', 'head', 'ball'))]; manda = 1 - np.clip(W[:, fijo].sum(1) * 1.2, 0, 1)
    for _ in range(9):
        m = np.zeros_like(W); np.add.at(m, a[:, 0], W[a[:, 1]]); np.add.at(m, a[:, 1], W[a[:, 0]]); m /= np.maximum(grado, 1)[:, None]; W = W + (m - W) * (.6 * manda)[:, None]
    for l in 'lr':
        for h, fin, claves in ((f'lowerarm_{l}', f'hand_{l}', [(0, f'lowerarm_{l}'), (.45, f'lowerarm_twist_02_{l}'), (.9, f'lowerarm_twist_01_{l}')]), (f'calf_{l}', f'foot_{l}', [(0, f'calf_{l}'), (.4, f'calf_twist_02_{l}'), (.85, f'calf_twist_01_{l}')]),
                               (f'upperarm_{l}', f'lowerarm_{l}', [(.1, f'upperarm_twist_01_{l}'), (.55, f'upperarm_twist_02_{l}'), (1, f'upperarm_{l}')]), (f'thigh_{l}', f'calf_{l}', [(.15, f'thigh_twist_01_{l}'), (.6, f'thigh_twist_02_{l}'), (1, f'thigh_{l}')])):
            d = dst.pos[fin] - dst.pos[h]; s = np.clip((V - dst.pos[h]) @ d / (d @ d), 0, 1); f = suave(s, .05, 1.) if claves[0][0] == 0 else suave(s, 0, .85); w = W[:, i[h]].copy(); W[:, i[h]] = 0; x = [c[0] for c in claves]
            for k, (_, n) in enumerate(claves): W[:, i[n]] += w * np.interp(f, x, np.eye(3)[k])
    quinto = -np.sort(-W, 1)[:, 4:5]; W = np.where(W <= quinto, 0, W); W[W < .004] = 0; return W / W.sum(1, keepdims=True)
