"""Calca una lámina sobre un cuerpo. Coloca el esqueleto en la postura del dibujo, con la cámara del dibujo, y desde ahí lleva cada
punto de la imagen a su sitio en el cuerpo en reposo: contornos de placas, color y detalles caen donde los enseña la lámina.

Los datos van en recursos/laminas/<nombre>.json: "camara" (distancia, altura y foco en píxeles, y el píxel del centro) y "puntos"
({articulación: [x, y, peso]}, en píxeles de la lámina). La postura se ajusta sola a esos puntos por mínimos cuadrados.
Metros, Z arriba y el frente hacia -Y; lo que en la imagen queda a la derecha es +X.
"""
import json, math, os
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
def rot(w):
    w = np.asarray(w, float); a = np.linalg.norm(w)
    if a < 1e-9: return np.eye(3)
    k = w / a; K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]]); return np.eye(3) + math.sin(a) * K + (1 - math.cos(a)) * K @ K
EJE = {'spine': ('spine_01', 'spine_02', 'spine_03')}
class Lamina:
    def __init__(s, ruta, huesos, padre, V=None, F=None, W=None, nombres=None):
        """`huesos`: {nombre: posición en reposo}; `padre`: {nombre: nombre del padre}, de la raíz a las puntas"""
        s.d = json.load(open(ruta)); s.H = {n: np.asarray(p, float) for n, p in huesos.items()}; s.padre = padre; s.orden = list(huesos); c = s.d['camara']; s.D, s.alto, s.f, s.cx, s.cy = (float(c[k]) for k in ('distancia', 'altura', 'foco', 'x', 'y')); s.V, s.F, s.W, s.nombres = V, F, W, nombres; s.ojo = np.array([0., -s.D, s.alto]); s.inc = math.radians(c.get('inclina', 0.)); s.ajusta()
    def proyecta(s, P): P = np.asarray(P, float); y, z, c, k = P[..., 1] + s.D, P[..., 2] - s.alto, math.cos(s.inc), math.sin(s.inc); h = y * c + z * k; return np.stack([s.cx + s.f * P[..., 0] / h, s.cy - s.f * (z * c - y * k) / h, h], -1)      # `inclina`: grados que la cámara mira hacia arriba
    def rayo(s, q): q = np.asarray(q, float); v, c, k = (s.cy - q[..., 1]) / s.f, math.cos(s.inc), math.sin(s.inc); d = np.stack([(q[..., 0] - s.cx) / s.f, c - v * k, k + v * c], -1); return d / np.linalg.norm(d, axis=-1, keepdims=True)
    # --- postura
    def giros(s, w):
        """giro de cada hueso respecto a su reposo y posición de su raíz"""
        R, P = {}, {}; g = lambda n: rot(w[n]) if n in w else np.eye(3)
        for n in s.orden:
            p = s.padre[n]
            if n == 'pelvis': R[n] = g(n); P[n] = s.H[n] + np.asarray(w['sitio'], float); continue
            if p is None: R[n] = np.eye(3); P[n] = s.H[n].copy(); continue
            P[n] = P[p] + R[p] @ (s.H[n] - s.H[p]); e = w['tronco'] if n in EJE['spine'] else None; R[n] = R[p] @ (rot(np.asarray(e) / 3) if e is not None else g(n))
        return R, P
    def lleva(s, R, P, n, x): return P[n] + R[n] @ (np.asarray(x, float) - s.H[n])
    def ajusta(s):
        ini = {k: np.radians(v) if k != 'sitio' else np.asarray(v, float) for k, v in s.d['postura'].items()}; claves = list(ini); x0 = np.concatenate([ini[k] for k in claves]); suelto = np.concatenate([np.full(3, s.d.get('soltura', {}).get(k, 1.)) for k in claves])
        def abre(x): return {k: x[3 * i:3 * i + 3] for i, k in enumerate(claves)}
        puntos = s.d['puntos']; marcas = {k: (v[0], np.asarray(v[1:4], float)) for k, v in s.d.get('marcas', {}).items()}
        def resto(x):
            R, P = s.giros(abre(x)); r = []
            for n, (u, v, *p) in puntos.items():
                q = s.lleva(R, P, *marcas[n]) if n in marcas else P[n]; a = s.proyecta(q); k = (p[0] if p else 1.) / 4.; r += [(a[0] - u) * k, (a[1] - v) * k]
            for n, z in s.d.get('suelo', {}).items(): q = s.lleva(R, P, *marcas[n]) if n in marcas else P[n]; r.append((q[2] - z) * 150)
            if 'perfil' in s.d:                              # la vista de lado de la lámina: cuánto queda cada articulación por delante (-) o por detrás (+) de las caderas, en metros
                yc = (P['thigh_l'][1] + P['thigh_r'][1]) / 2; r += [((s.lleva(R, P, *marcas[n]) if n in marcas else P[n])[1] - yc - v[0]) * v[1] for n, v in s.d['perfil'].items()]
            return np.concatenate([r, (x - x0) * 6. / suelto])
        x = x0.copy(); r = resto(x); lam = 1e-2                  # Levenberg-Marquardt: solo da los pasos que mejoran
        for _ in range(70):
            J = np.stack([(resto(x + e) - r) / 1e-5 for e in np.eye(len(x)) * 1e-5], 1); JJ = J.T @ J
            while lam < 1e8:
                d = np.linalg.solve(JJ + lam * np.diag(np.diag(JJ) + 1e-6), -J.T @ r); r2 = resto(x + d)
                if r2 @ r2 < r @ r: break
                lam *= 4
            else: break
            fin = r @ r - r2 @ r2 < 1e-6 * (r @ r); x, r, lam = x + d, r2, max(lam / 6, 1e-9)
            if fin: break
        s.coste = float(r @ r); s.w = abre(x) | {k: np.radians(v) for k, v in s.d.get('dedos', {}).items()}; s.R, s.P = s.giros(s.w)
        if 'cabeza' in s.d and 'head' in s.R: s.R['head'] = s.R['head'] @ rot(np.radians(s.d['cabeza']))      # giro fino de la cabeza, que calcula calco_rostro.py con el contorno de la cara
        if s.d.get('pies_planos'):                           # la suela apoya entera: del pie solo se conserva hacia dónde apunta
            for n in s.orden:
                if n.startswith('foot'): v = s.R[n] @ np.array([0., -1, 0]); h = math.hypot(v[0], v[1]); s.R[n] = np.array([[-v[1] / h, -v[0] / h, 0], [v[0] / h, -v[1] / h, 0], [0, 0, 1.]])
                elif n.startswith('ball'): p = s.padre[n]; s.R[n] = s.R[p].copy(); s.P[n] = s.P[p] + s.R[p] @ (s.H[n] - s.H[p])
        s.falla = {n: np.round((s.proyecta(s.lleva(s.R, s.P, *marcas[n]) if n in marcas else s.P[n])[:2] - np.array([u, v])), 1).tolist() for n, (u, v, *_) in puntos.items()}
    def posa(s, V, W, nombres):
        r = np.zeros_like(V)
        for j, n in enumerate(nombres):
            k = W[:, j] > 0
            if k.any(): r[k] += W[k, j][:, None] * (s.P[n] + (V[k] - s.H[n]) @ s.R[n].T)
        return r
    # --- de la imagen al cuerpo
    def prepara(s, V, F, W, nombres, hinche=.007):
        """el cuerpo posado, hinchado lo que abulta la armadura, listo para lanzar rayos"""
        P = s.posa(V, W, nombres); N = np.zeros_like(P); T = np.array([t for f in F for t in ((f[0], f[k], f[k + 1]) for k in range(1, len(f) - 1))]); n = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); [np.add.at(N, T[:, k], n) for k in range(3)]; N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12); s.T, s.Vr, s.Pp = T, V, P + N * hinche
    def arbol(s, vale=None):
        """`vale`: qué vértices cuentan. Así un brazo que pasa por delante no se lleva los puntos del torso"""
        T = s.T if vale is None else s.T[vale[s.T].all(1)]; return BVHTree.FromPolygons([Vector(p) for p in s.Pp], T.tolist()), T
    def al_cuerpo(s, q, arbol):
        """píxeles (n, 2) -> puntos del cuerpo en reposo. Lo que cae fuera de la silueta se acerca a ella"""
        A, T = arbol; q = np.asarray(q, float); r = []; o = Vector(s.ojo); d = s.rayo(q)
        for i in range(len(q)):
            h = A.ray_cast(o, Vector(d[i]))
            if h[0] is None:
                t = s.D; p = Vector(s.ojo + d[i] * t)
                for _ in range(6): n = A.find_nearest(p); c = np.array(n[0]); t = (c - s.ojo) @ d[i]; p = Vector(s.ojo + d[i] * t)
                h = (n[0], n[1], n[2], n[3])
            a, b, c = T[h[2]]; x = np.array(h[0]); u, v, w = s.Pp[a], s.Pp[b], s.Pp[c]; e, f, g = v - u, w - u, x - u; ee, ef, ff, ge, gf = e @ e, e @ f, f @ f, g @ e, g @ f; m = max(ee * ff - ef * ef, 1e-18); k, l = (ff * ge - ef * gf) / m, (ee * gf - ef * ge) / m; r.append(s.Vr[a] * (1 - k - l) + s.Vr[b] * k + s.Vr[c] * l)
        return np.array(r)
def pintura(ruta, salida, fondos=(), k=2, recorta=()):
    """La lámina lista para teñir el modelo: sin fondo (lo rellena el color del borde de la figura), ampliada y perfilada.
    `fondos`: [(x, y, tolerancia)] píxeles de fondo desde los que se extiende además del blanco del marco. `recorta`: polígonos de fondo que se confunden con la figura (suelo, reflejos)"""
    import bpy
    im = bpy.data.images.load(ruta); w, h = im.size; X = np.array(im.pixels[:]).reshape(h, w, 4)[::-1, :, :3].copy(); bpy.data.images.remove(im); fondo = np.zeros((h, w), bool)
    claro = (X.min(-1) > .74) & (X.max(-1) - X.min(-1) < .13); sem = np.zeros((h, w), bool); sem[[0, -1]] = True; sem[:, [0, -1]] = True; casos = [(claro, sem & claro)]
    for x, y, t in fondos: c = np.abs(X - X[y - 2:y + 3, x - 2:x + 3].mean((0, 1))).max(-1) < t; q = np.zeros((h, w), bool); q[y, x] = True; casos.append((c, q))
    for vale, m in casos:
        while True:
            n = m.copy(); n[1:] |= m[:-1]; n[:-1] |= m[1:]; n[:, 1:] |= m[:, :-1]; n[:, :-1] |= m[:, 1:]; n &= vale
            if n.sum() == m.sum(): break
            m = n
        fondo |= m
    yy, xx = np.mgrid[:h, :w]
    for pol in recorta:
        d = np.zeros((h, w), bool)
        for (x0, y0), (x1, y1) in zip(pol, [*pol[1:], pol[0]]):
            if y0 != y1: d ^= ((yy >= min(y0, y1)) & (yy < max(y0, y1))) & (xx < x0 + (yy - y0) * (x1 - x0) / (y1 - y0))
        fondo |= d
    f = fondo.copy()
    for _ in range(2): f = f | np.roll(f, 1, 0) | np.roll(f, -1, 0) | np.roll(f, 1, 1) | np.roll(f, -1, 1)
    Y, vale = np.where(f[..., None], 0, X), (~f).astype(float)
    for _ in range(26):
        s_, c = np.zeros_like(Y), np.zeros((h, w))
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)): v = np.roll(vale, (a, b), (0, 1)); s_ += np.roll(Y, (a, b), (0, 1)) * v[..., None]; c += v
        nuevo = (vale == 0) & (c > 0); Y[nuevo] = s_[nuevo] / c[nuevo][:, None]; vale[nuevo] = 1
    i = bpy.data.images.new('pintura', w, h); i.pixels = np.dstack([Y, np.where(f, 0., 1.)])[::-1].astype(np.float32).ravel(); i.scale(w * k, h * k); Z = np.array(i.pixels[:]).reshape(h * k, w * k, 4); bpy.data.images.remove(i); R = Z[..., :3]; B = R.copy()
    for eje in (0, 1): B = (np.roll(B, 2, eje) + 4 * np.roll(B, 1, eje) + 6 * B + 4 * np.roll(B, -1, eje) + np.roll(B, -2, eje)) / 16
    Z[..., :3] = np.clip(R + (R - B) * .9, 0, 1); i = bpy.data.images.new('pintura', w * k, h * k, alpha=True); i.pixels = Z.astype(np.float32).ravel(); i.filepath_raw = salida; i.file_format = 'PNG'; i.save()
def rasteriza(q, T, ancho, alto):
    """dibuja triángulos (q: x, y, fondo) y devuelve, por píxel, qué triángulo se ve (-1, ninguno), su fondo y sus pesos"""
    Z = np.full((alto, ancho), np.inf); I = np.full((alto, ancho), -1); B = np.zeros((alto, ancho, 3)); A = q[T]; lo, hi = np.floor(A[..., :2].min(1)).astype(int), np.ceil(A[..., :2].max(1)).astype(int); den = (A[:, 1, 1] - A[:, 2, 1]) * (A[:, 0, 0] - A[:, 2, 0]) + (A[:, 2, 0] - A[:, 1, 0]) * (A[:, 0, 1] - A[:, 2, 1])
    for k in np.flatnonzero((np.abs(den) > 1e-9) & (hi[:, 0] >= 0) & (hi[:, 1] >= 0) & (lo[:, 0] < ancho) & (lo[:, 1] < alto)):
        x0, y0, x1, y1 = max(0, lo[k, 0]), max(0, lo[k, 1]), min(ancho, hi[k, 0] + 1), min(alto, hi[k, 1] + 1); X, Y = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5); a, b, c = A[k]
        u = ((b[1] - c[1]) * (X - c[0]) + (c[0] - b[0]) * (Y - c[1])) / den[k]; v = ((c[1] - a[1]) * (X - c[0]) + (a[0] - c[0]) * (Y - c[1])) / den[k]; w = 1 - u - v; z = u * a[2] + v * b[2] + w * c[2]; m = (u >= -1e-6) & (v >= -1e-6) & (w >= -1e-6) & (z < Z[y0:y1, x0:x1])
        Z[y0:y1, x0:x1][m] = z[m]; I[y0:y1, x0:x1][m] = k; B[y0:y1, x0:x1][m] = np.stack([u, v, w], -1)[m]
    return I, Z, B
def en_campo(campo, P):
    """de puntos cercanos a la superficie a las coordenadas (a, b) del patrón"""
    if not hasattr(campo, '_kd'):
        na, nb = (len(campo.a) * 3, len(campo.b) * 3); a = campo.a[0] + np.arange(na) * (campo.a[1] - campo.a[0]) / 3; b = np.linspace(campo.b[0], campo.b[-1], nb); X, Y = np.meshgrid(a, b); Q = campo.punto(X.ravel(), Y.ravel()); kd = KDTree(len(Q)); [kd.insert(Vector(p), i) for i, p in enumerate(Q)]; kd.balance(); campo._kd = (kd, X.ravel(), Y.ravel())
    kd, X, Y = campo._kd; r = []
    for p in np.atleast_2d(P):
        i = kd.find(Vector(p))[1]; q = np.array([X[i], Y[i]]); ea, eb = (campo.a[1] - campo.a[0]) / 2, (campo.b[1] - campo.b[0]) / 2
        for _ in range(3):
            o = campo.punto(q[0], q[1]); u, v = (campo.punto(q[0] + ea, q[1]) - campo.punto(q[0] - ea, q[1])) / (2 * ea), (campo.punto(q[0], q[1] + eb) - campo.punto(q[0], q[1] - eb)) / (2 * eb); d = p - o; M = np.array([[u @ u, u @ v], [u @ v, v @ v]]); z = np.linalg.solve(M + 1e-12 * np.eye(2), [d @ u, d @ v]); q = q + np.clip(z, [-6 * ea, -6 * eb], [6 * ea, 6 * eb]); q[1] = np.clip(q[1], campo.b[0], campo.b[-1])
        r.append(q)
    r = np.array(r)
    if campo.vuelta: c = r[0, 0]; r[:, 0] = np.degrees(np.unwrap(np.radians(r[:, 0]))); r[:, 0] -= 360 * np.round(np.median(r[:, 0]) / 360)
    return r

class Calco:
    """Dibuja sobre un cuerpo con las coordenadas de la lámina. `casco`: el cuerpo engordado lo que abulta la armadura"""
    def __init__(s, L, C): s.L, s.C = L, C; s.L.prepara(C.V, C.F, C.W, C.nombres, 0.); s.arboles = {}
    def _arbol(s, partes):
        if partes not in s.arboles: v = np.array([n.startswith(partes) and not n.endswith('_l') for n in s.C.nombres])[s.C.manda]; s.arboles[partes] = s.L.arbol(v)
        return s.arboles[partes]
    def __call__(s, campo, pts, partes):
        """píxeles -> (a, b) del campo. Lo que se sale de la silueta da la vuelta por detrás"""
        pts = np.asarray(pts, float); ar = s._arbol(partes); P = s.L.al_cuerpo(pts, ar); q = en_campo(campo, P); d = s.L.rayo(pts)
        for i in range(len(pts)):
            if ar[0].ray_cast(Vector(s.L.ojo), Vector(d[i]))[0] is None:
                W = s.C.cuerpo_pesos(P[i:i + 1]); u = s.L.proyecta(s.L.posa(P[i:i + 1], W, s.C.nombres))[0]; sale = np.hypot(*(u[:2] - pts[i])) / s.L.f * u[2]; e = campo.escala(q[i])[0]; ea = .01 / e; z = []
                for k in (1, -1): x = campo.punto(q[i, 0] + k * ea, q[i, 1])[None]; z.append(s.L.proyecta(s.L.posa(x, s.C.cuerpo_pesos(x), s.C.nombres))[0, 2])
                q[i, 0] += (1 if z[0] > z[1] else -1) * sale * 1.15 / e
        return q
def tine(o, L, nombres, imagen, primero_espejo, mates, escala=(941, 1672)):
    """Prepara la malla para tomar el color de la lámina: dos mapas (el propio y el del lado contrario) y cuánto vale cada uno en cada vértice"""
    import bpy
    me = o.data; V = np.array([v.co for v in me.vertices], float); N = np.array([v.normal for v in me.vertices], float); W = np.zeros((len(V), len(nombres)))
    for v in me.vertices:
        for g in v.groups: W[v.index, g.group] = g.weight
    W /= np.maximum(W.sum(1, keepdims=True), 1e-9); esp = [nombres.index(n[:-2] + {'_l': '_r', '_r': '_l'}[n[-2:]]) if n.endswith(('_l', '_r')) else i for i, n in enumerate(nombres)]; me.calc_loop_triangles(); T = np.zeros(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get('vertices', T); T = T.reshape(-1, 3); im = bpy.data.images.load(imagen); im.alpha_mode = 'CHANNEL_PACKED'; w, h = im.size; al = np.array(im.pixels[3::4]).reshape(h, w)[::-1][::2, ::2]; an, at = escala
    # los trazos finos (cintas) no cuentan como tapa
    P = L.posa(V, W, nombres); q = L.proyecta(P); _, Z, _ = rasteriza(q, T, an, at); lu = me.loops; li = np.zeros(len(lu), int); lu.foreach_get('vertex_index', li)
    def capa(V, N, W):
        hom_ = (W[:, [i for i, n in enumerate(nombres) if n in ('spine_03', 'clavicle_l', 'clavicle_r', 'neck_01')]].sum(1) > .5) & (N[:, 2] > .55)      # lo alto de los hombros se ve muy de lado
        P = L.posa(V, W, nombres); n = L.posa(V + N * 1e-3, W, nombres) - P; n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9); q = L.proyecta(P); d = L.ojo - P; d /= np.linalg.norm(d, axis=1, keepdims=True); mira = (n * d).sum(1); x, y = np.clip(q[:, 0].astype(int), 1, an - 2), np.clip(q[:, 1].astype(int), 1, at - 2); z = np.min([Z[y + a, x + b] for a in (-1, 0, 1) for b in (-1, 0, 1)], 0); ve = q[:, 2] < z + .010
        # en la cabeza, lo que se ve de refilón no tiñe: se estira
        ca_ = W[:, [i for i, n in enumerate(nombres) if n in ('head', 'neck_01', 'neck_02')]].sum(1) > .5; f = np.clip((mira - np.where(ca_ | hom_, .36, .16)) / .30, 0, 1) * ve; return q[:, :2] / [an, at], f, ve & (mira > .02)
    a = capa(V, N, W); b = capa(V * [-1, 1, 1], N * [-1, 1, 1], W[:, esp]); ca = W[:, nombres.index('head')] > .3; ed = np.zeros(len(me.edges) * 2, int); me.edges.foreach_get('vertices', ed); ed = ed.reshape(-1, 2); ed = ed[ca[ed].all(1)]      # en el pelo, el tinte se apaga poco a poco: sin dientes entre un triángulo y otro
    for f_, de in ((a[1], a[2]), (b[1], b[2])):
        e2 = ed[de[ed].all(1)]
        for _ in range(10): s_, c_ = np.zeros(len(V)), np.zeros(len(V)); np.add.at(s_, e2[:, 0], f_[e2[:, 1]]); np.add.at(s_, e2[:, 1], f_[e2[:, 0]]); np.add.at(c_, e2[:, 0], 1); np.add.at(c_, e2[:, 1], 1); q_ = c_ > 0; f_[q_] = .5 * f_[q_] + .5 * s_[q_] / c_[q_]
    if 'tinte' in me.attributes: ti = np.zeros(len(V), np.float32); me.attributes['tinte'].data.foreach_get('value', ti); a[1][ti > .5] = 1.; b[1][ti > .5] = 0.      # el flequillo va entero con el color de la foto
    izq = np.clip(V[:, 0] / .004, 0, 1) if primero_espejo else np.zeros(len(V)); izq = izq * (W[:, [i for i, n in enumerate(nombres) if n in ('head', 'neck_01', 'neck_02')]].sum(1) < .5)      # el peinado no es simétrico: cada lado enseña el suyo
    tr_ = W[:, [i for i, n in enumerate(nombres) if n.startswith('spine')]].sum(1); izq = izq * (1 - np.clip((a[1] - .30) / .40, 0, 1) * np.clip((tr_ - .5) / .3, 0, 1))      # en el torso, lo que la lámina enseña de su izquierda manda sobre el reflejo
    for n, (uv, f, _) in (('lamina', a), ('lamina2', b)): u = me.uv_layers.new(name=n, do_init=False); u.data.foreach_set('uv', np.stack([uv[li, 0], 1 - uv[li, 1]], 1).astype(np.float32).ravel())
    fa, fb = a[1], b[1]; prop = np.where(izq > .5, fa * (1 - fb), fa); otro = np.where(izq > .5, fb, fb * (1 - fa)); s_ = np.maximum(prop + otro, 1e-6)
    for n, v in (('vale', np.clip(prop + otro, 0, 1)), ('espejo', otro / s_)): t = me.attributes.new(n, 'FLOAT', 'POINT'); t.data.foreach_set('value', v.astype(np.float32))
    return im
def tine_vistas(o, L, Lpie, nombres, vistas):
    """Como `tine`, con todos los dibujos de la lámina: el grande (`frente`, y su reflejo donde no llega) y las vistas pequeñas de espaldas y de lado, con la postura de pie.
    Deja un mapa y un peso por dibujo, del que menos manda al que más: `vistas` = (ancho, alto, espalda=(x del eje, metros por píxel), lado=(x0, x1, y0, y1) que ocupa la figura)"""
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    me = o.data; V = np.array([v.co for v in me.vertices], float); N = np.array([v.normal for v in me.vertices], float); W = np.zeros((len(V), len(nombres)))
    for v in me.vertices:
        for g in v.groups: W[v.index, g.group] = g.weight
    W /= np.maximum(W.sum(1, keepdims=True), 1e-9); esp = [nombres.index(n[:-2] + {'_l': '_r', '_r': '_l'}[n[-2:]]) if n.endswith(('_l', '_r')) else i for i, n in enumerate(nombres)]; me.calc_loop_triangles(); T = np.zeros(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get('vertices', T); T = T.reshape(-1, 3).tolist(); an, at = vistas['ancho'], vistas['alto']; li = np.zeros(len(me.loops), int); me.loops.foreach_get('vertex_index', li); M = np.array([-1, 1, 1.]); PL = L.posa(V, W, nombres); PP = Lpie.posa(V, W, nombres); arbol = {k: BVHTree.FromPolygons([Vector(p) for p in P], T) for k, P in (('L', PL), ('P', PP))}; cab = W[:, nombres.index('head')] > .5
    def ve(k, P, n, hacia):
        """cuánto mira cada punto a la cámara, y nada si algo lo tapa"""
        mira = (n * hacia).sum(1); r = np.clip((mira - np.where(cab, .30, .14)) / .30, 0, 1)
        for i in np.flatnonzero(r > 0):
            if arbol[k].ray_cast(Vector(P[i] + n[i] * .002 + hacia[i] * .006), Vector(hacia[i]), 3.)[0] is not None: r[i] = 0
        return r
    def posa(l, V, N, W): P = l.posa(V, W, nombres); n = l.posa(V + N * 1e-3, W, nombres) - P; return P, n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
    def frente(V, N, W): P, n = posa(L, V, N, W); d = L.ojo - P; d /= np.linalg.norm(d, axis=1, keepdims=True); return L.proyecta(P)[:, :2], ve('L', P, n, d)
    ex, k = vistas['espalda']; fijo = lambda v: np.broadcast_to(np.array(v, float), V.shape); P, n = posa(Lpie, V, N, W); q = Lpie.proyecta(P); atras = np.stack([2 * ex - q[:, 0], q[:, 1]], 1), ve('P', P, n, fijo((0, 1, 0)))
    x0, x1, y0, y1 = vistas['lado']; z0, z1 = PP[:, 2].min(), PP[:, 2].max(); e = (y1 - y0) / (z1 - z0); bajo = PP[:, 2] < z0 + .10 * (z1 - z0); yb = (PP[bajo, 1].min() + PP[bajo, 1].max()) / 2; de = lambda P: np.stack([(x0 + x1) / 2 + (P[:, 1] - yb) * e, y1 - (P[:, 2] - z0) * e], 1)
    Pm, nm = posa(Lpie, V * M, N * M, W[:, esp]); capas = dict(lado=(de(P), ve('P', P, n, fijo((1, 0, 0)))), lado2=(de(Pm), ve('P', Pm, nm, fijo((1, 0, 0)))), atras=atras, espejo=frente(V * M, N * M, W[:, esp]), frente=frente(V, N, W)); ed = np.zeros(len(me.edges) * 2, int); me.edges.foreach_get('vertices', ed); ed = ed.reshape(-1, 2)
    ind = W[:, [i for i, n in enumerate(nombres) if n in ('head', 'neck_01', 'neck_02', 'lowerarm_r', 'lowerarm_l') or n.startswith(('hand_', 'index', 'middle', 'ring', 'pinky', 'thumb'))]].sum(1) > .5; capas['espejo'][1][ind] = 0; capas['lado2'][1][ind & ~cab] = 0      # ni el peinado ni los antebrazos son simétricos
    br = np.clip(W[:, [i for i, n in enumerate(nombres) if n.startswith(('lowerarm', 'hand', 'upperarm'))]].sum(1), 0, 1); t = me.attributes.new('v_brazo', 'FLOAT', 'POINT'); t.data.foreach_set('value', br.astype(np.float32))
    # un solo mapa por punto mezcla mal en el borde entre dibujos: cada uno conserva el suyo
    for n, (uv, f) in capas.items():
        for _ in range(2): s_, c_ = np.zeros(len(V)), np.zeros(len(V)); np.add.at(s_, ed[:, 0], f[ed[:, 1]]); np.add.at(s_, ed[:, 1], f[ed[:, 0]]); np.add.at(c_, ed[:, 0], 1); np.add.at(c_, ed[:, 1], 1); f = np.minimum(f, s_ / np.maximum(c_, 1))
        u = me.uv_layers.new(name=n, do_init=False); u.data.foreach_set('uv', np.stack([uv[li, 0] / an, 1 - uv[li, 1] / at], 1).astype(np.float32).ravel()); t = me.attributes.new('v_' + n, 'FLOAT', 'POINT'); t.data.foreach_set('value', f.astype(np.float32))
    return list(capas)      # `v_brazo`: la piel solo toma color de la lámina en los brazos; cara y cuello tienen el suyo
