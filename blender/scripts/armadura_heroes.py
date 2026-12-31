"""Lo que comparten los guerreros de cara descubierta traídos de SoloWarriors (Ronin, Ren y Kira): la cara pintada, encajada
en la cabeza de cualquier cuerpo, el pelo por mechones, las telas y el cuerpo que queda debajo de la ropa.

Nace de lo aprendido con Xiake (armadura_xiake.py), que conserva su propio archivo. Las alturas son las del guerrero: zc y zi las
llevan a la cabeza de cada cuerpo, y KX estrecha la cara.
"""
from armadura_labrado import *
import armadura_labrado
ORO = PORCELANA
vuelta = lambda s: 180 - 360 * A(s)
G = lambda x, m, s: np.exp(-((A(x) - m) / s)**2)
lado180 = lambda g: (A(g) + 180) % 360 - 180
def pasa(p, t): p = A(p); t = np.clip(A(t), 0, 1) * (len(p) - 1); return np.stack([curva(t, list(enumerate(p[:, i]))) for i in range(p.shape[1])], -1)
def filas(*r):
    """tela que pasa por varias filas; cada una lleva de s a puntos"""
    def f(s, t):
        s, t = np.broadcast_arrays(A(s), A(t)); P = np.stack([np.broadcast_to(q(s), s.shape + (3,)) for q in r]); n = len(r); x = np.clip(t * (n - 1), 0, n - 1.0001); i = np.floor(x).astype(int); u = (x - i)[..., None]
        def fila(k): return np.take_along_axis(P, np.clip(k, 0, n - 1)[None, ..., None], 0)[0]
        a, b, c, d = fila(i - 1), fila(i), fila(i + 1), fila(i + 2); return b + .5 * u * (c - a + u * (2 * a - 5 * b + 4 * c - d + u * (3 * (b - c) + d - a)))
    return f
def mezcla_pesos(*tr):
    """pesos que cambian con la altura: [(z, {hueso: peso})] de abajo arriba"""
    Z = A([q[0] for q in tr]); M = np.zeros((len(tr), len(nombres)))
    for i, (_, d) in enumerate(tr):
        for k, w in d.items(): M[i, nombres.index(k)] = w
    return lambda V: np.stack([np.interp(zi(V[:, 2]), Z, M[:, j]) for j in range(len(nombres))], 1)
def forrado(fun, ns, nt, grueso, fuera, dentro_, hacia, pesos=None, parte=None, cerrado=False):
    """tela de dos colores: `fuera` queda del lado que se aleja de `hacia`, un punto o una línea interior"""
    p = O.lienzo(fun, ns, nt, grueso, fuera, pesos, parte, cerrado); m = 2 * (ns - 1) * (nt - 1); V = p['V']; f = p['F'][:m:2]; q = A([V[list(x)] for x in f[::max(1, len(f) // 80)]]); c = q.mean(1); n = np.cross(q[:, 1] - q[:, 0], q[:, 3] - q[:, 0]); o = A(hacia); o = c - (np.stack([np.interp(c[:, 2], o[:, 2], o[:, i]) for i in (0, 1)] + [c[:, 2]], 1) if o.ndim > 1 else o)
    mira = np.sum(uni(n) * uni(o), 1).mean() > 0; p['M'][(1 if mira else 0):m:2] = [dentro_] * (m // 2); return p
def trazo(c, pts, anchos, h=.0010, mat=PINTURA, pesos=None, n=26):
    """pincelada de ancho variable, en metros, pintada sobre el campo"""
    pts = A(pts); e = c.escala(pts.mean(0)); t = np.linspace(0, 1, n); q = pasa(pts * e, t); d = uni(np.gradient(q, axis=0)); l = np.stack([-d[:, 1], d[:, 0]], 1); w = np.interp(t, np.linspace(0, 1, len(anchos)), anchos)
    def f(s, t): i = np.rint(t * (n - 1)).astype(int); r = (q[i] + l[i] * (w[i] * (s - .5))[..., None]) / e; return c.punto(r[..., 0], r[..., 1], h)
    return O.lienzo(f, 3, n, .0004, mat, pesos, c.parte)
class Bordado(Chapa):
    """hilo sobre una tela: sigue sus pesos"""
    def __init__(s, c, h=.0008, pesos='cuerpo'): s.c, s.H, s.pesos = c, (lambda q: np.full(len(A(q)), h)), pesos
centro = lambda z: np.stack([0 * z, .015 + 0 * z, zc(z)], -1)
eje_c = np.stack([np.zeros(8), np.full(8, .015), zc(np.linspace(.2, 1.6, 8))], 1)
CIN = {'pelvis': .5, 'spine_01': .5}

# ------------------------------------------------------------------ cara
_c = C.V[(W[:, nombres.index('head')] > .5) & (np.abs(zi(C.V[:, 2]) - 1.71) < .02)]; ANCHO_CARA = float(np.abs(_c[:, 0]).max())
KX = ANCHO_CARA / .0790                                    # ancho de la cabeza frente a la del guerrero
def encaja_cara(archivo, nombre, sin_marca=None, tono_=None, escala=1.42e-4, encima=None):
    """Lleva la pintura a esta cabeza y la prepara para proyectarla de frente. La pintura trae media cara en sombra: aquí se
    aclara, porque la luz la pone el juego. `sin_marca`: qué franja del lado claro no se debe copiar al otro (una cicatriz).
    `encima(Q, x, z)`: retoque final, con x (positivo, su izquierda) y z en metros del guerrero"""
    cara_ = dict(x=.090 * KX, z0=float(zc(1.565)), z1=float(zc(1.835)), lado=(1024, 1536)); O.cara = cara_
    im = bpy.data.images.load(os.path.join(RAIZ, 'recursos', 'caras', archivo)); w, h = im.size; P = A(im.pixels[:]).reshape(h, w, -1)[::-1, :, :3].copy(); bpy.data.images.remove(im); ancho, alto = cara_['lado']
    x = (np.arange(ancho) + .5) / ancho * 2 * cara_['x'] - cara_['x']; z = zi(cara_['z1'] - (np.arange(alto) + .5) / alto * (cara_['z1'] - cara_['z0']))
    fila = curva(z, [(1.565, 1500), (1.5935, 1396), (1.6170, 1255), (1.6405, 1113), (1.6660, 1004), (1.6900, 862), (1.7150, 694), (1.7270, 606), (1.7450, 470), (1.7900, 200), (1.835, 20)]); col = 530 - x / (escala * KX)
    X, Y = np.meshgrid(col, fila); nariz = (X > 530) & (X < 646) & (Y > 515) & (Y < 1062); espejo = np.where((X > 530) & ~nariz, 1060 - X, X)
    def toma(X, Y):
        X = np.clip(X, 1, w - 2); Y = np.clip(Y, 1, h - 2); i, j = np.floor(X).astype(int), np.floor(Y).astype(int); u, v = (X - i)[..., None], (Y - j)[..., None]; return (P[j, i] * (1 - u) + P[j, i + 1] * u) * (1 - v) + (P[j + 1, i] * (1 - u) + P[j + 1, i + 1] * u) * v
    Q = toma(espejo, Y); piel = P[60, 200].copy()
    if sin_marca:                                          # donde el espejo repetiría la marca se usa el lado de verdad, aclarado
        q = toma(X, Y); osc = P[60, w - 60]; medio = float((piel + osc).sum() / 2); m = q.sum(-1)
        for eje in (0, 1): m = np.max([np.roll(m, k, eje) for k in range(-9, 10, 3)], 0)
        q = np.where((m < medio)[..., None], np.minimum(1, q * piel / osc), q); k = np.clip(sin_marca(1060 - X, Y), 0, 1)[..., None] * (X > 530)[..., None]; Q = Q * (1 - k) + q * k
    borde = paso(np.abs(x) / KX, .066, .074)[None, :, None]; borde = np.maximum(borde, paso(z, 1.590, 1.583)[:, None, None]); borde = np.maximum(borde, paso(z, 1.760, 1.775)[:, None, None]); Q = Q * (1 - borde) + piel * borde
    if encima: Q = encima(Q, *np.meshgrid(x / KX, z))
    if tono_ is not None: Q = np.clip(Q * (A(tono_) / piel), 0, 1); piel = A(tono_)
    s = bpy.data.images.new(nombre + '_rostro', ancho, alto, alpha=False); s.colorspace_settings.name = 'sRGB'; s.pixels = np.dstack([Q, np.ones(Q.shape[:2])])[::-1].astype(np.float32).ravel(); s.pack(); s.use_fake_user = True; O.tono = tuple(float(x) for x in piel); O.rostro = s
def talla(V, nariz=1., menton=1., quijada=.075, labios=.75):
    """cabeza de anime: párpados y labios lisos, porque van pintados, nariz recta y mentón firme. Es una copia; el cuerpo base no cambia"""
    V = V.copy(); g = np.degrees(np.arctan2(-V[:, 0], -(V[:, 1] + .035))); z = zi(V[:, 2]); x = np.abs(V[:, 0]) / KX; si = (z > 1.585) & (z < 1.80) & (np.abs(g) < 80) & (V[:, 1] < -.03); S = cara.punto(g, z)
    ojo = np.exp(-(np.clip(np.hypot((x - .033) / .024, (z - 1.7135) / .0135) - 1, 0, 9) / .35)**2); boca = np.exp(-(np.clip(np.hypot(x / .032, (z - 1.640) / .012) - 1, 0, 9) / .35)**2) * labios; boca = np.where((labios > .75) & (np.linalg.norm(V - S, axis=1) > .0065), 0, boca); k = np.where(si, np.maximum(ojo, boca), 0)[:, None]; V = V * (1 - k) + S * k
    puente = nariz * np.interp(z, [1.655, 1.664, 1.671, 1.690, 1.712, 1.728, 1.742], [0, .0030, .0068, .0066, .0062, .0040, 0]) * np.exp(-(x / np.interp(z, [1.662, 1.690, 1.72], [.0095, .0065, .0085]))**2); ceja = .0030 * G(z, 1.7270, .0070) * G(x, .032, .022); barbilla = menton * .0040 * G(z, 1.602, .011) * G(x, 0, .016)
    V[:, 1] -= np.where(si, puente + ceja + barbilla, 0)
    if labios > .75: V[:, 1] -= np.where(si, .0020 * G(z, 1.6450, .0030) * G(x, 0, .015) + .0014 * G(z, 1.6340, .0036) * G(x, 0, .013), 0)      # del todo lisos y con un relieve suave: sin el pliegue de la boca
    q = (z > 1.57) & (z < 1.72) & (V[:, 1] < .01); V[:, 0] *= 1 - quijada * np.where(q, G(z, 1.622, .036) * paso(-V[:, 1], -.01, .05), 0); return V

# ------------------------------------------------------------------ pelo
craneo = Globo(cabeza_p, (0, -.030, zc(1.715)))
hebras = lambda g, k=1.: .0013 * np.abs(np.sin(np.radians(g) * 17 + 1.3)) + .0011 * np.abs(np.sin(np.radians(g) * 29 + .4 * k))
pesa_pelo = mezcla_pesos((1.00, {'spine_02': .8, 'spine_03': .2}), (1.26, {'spine_03': 1}), (1.44, {'spine_03': 1}), (1.53, {'spine_03': .55, 'neck_01': .45}), (1.60, {'neck_01': .55, 'head': .45}), (1.67, {'head': 1}))
def hoja_pelo(p, r, plano=.38, n=7, suave_=18, pesos=None, arriba=(0, 0, 1), mat=PELO):
    """mechón en forma de hoja, sin codos y acabado en punta"""
    q = pasa(p, np.linspace(0, 1, suave_))
    for _ in range(3): q[1:-1] = (q[:-2] + 2 * q[1:-1] + q[2:]) / 4
    return O.tubo(q, r, n, mat, pesos, ry=[x * plano for x in r], arriba=arriba)
def casquete(fin, alto=.0120, bulto=.0050, mat=PELO, b0=3):
    """el pelo pegado al cráneo; `fin`: hasta dónde baja, en grados desde la coronilla, según el ángulo"""
    def f(s, t): g = vuelta(s); x = np.abs(g); B = curva(x, fin); b = b0 + (B - b0) * A(t); return craneo.punto(g, b, alto + bulto * np.sin(np.pi * np.clip(t, 0, 1)) + hebras(g) * paso(b, 4, 26) * 1.7 - (alto - .0025) * paso(t, .82, 1.) * (1 - paso(x, 55, 75)))
    return O.lienzo(f, 121, 30, .003, mat, cerrado=True)

# ------------------------------------------------------------------ cuerpo bajo la ropa
def sin_islas(F, si, minimo=60):
    """quita de una selección de caras los grupos sueltos y pequeños"""
    jefe = {}
    def raiz(i):
        while jefe.setdefault(i, i) != i: jefe[i] = jefe[jefe[i]]; i = jefe[i]
        return i
    si = np.array(si); ks = np.flatnonzero(si)
    for k in ks:
        for v in F[k][1:]: jefe[raiz(v)] = raiz(F[k][0])
    r = np.array([raiz(F[k][0]) for k in ks]); u, n = np.unique(r, return_counts=True); si[ks[np.isin(r, u[n < minimo])]] = False; return si
def tapa_huecos(F, V, vale, lados=20):
    """cierra los agujeros pequeños que la malla del cuerpo trae bajo las orejas y la mandíbula; `vale`: vértices donde mirar"""
    ar = {(a_, b_) for f in F for a_, b_ in zip(f, tuple(f[1:]) + (f[0],))}; sig = {}
    for a_, b_ in ar:
        if (b_, a_) not in ar and vale[a_] and vale[b_]: sig.setdefault(b_, []).append(a_)
    F2 = []
    for s in list(sig):
        lazo = [s]                                          # al volver a pasar por un vértice se cierra lo recorrido: hay agujeros que se tocan por una punta
        while lazo and sig.get(lazo[-1]) and len(lazo) <= lados:
            x = sig[lazo[-1]].pop()
            if x in lazo: k = lazo.index(x); F2.append(tuple(lazo[k:])); lazo = lazo[:k + 1]
            else: lazo.append(x)
    F2 = [f for f in F2 if len(f) > 2]
    return F2
def viste_cuerpo(desnudo, entra=.0060, tapa_pelo=lambda tapa, ga: (tapa < 38) | (ga > 128) & (tapa < 100), quita=None, traje=TRAJE, guante=None, tela=None, molde=None, orejas=None, quijada_=None, sombra=1., borde=None, **t):
    """Pone el cuerpo: piel donde `desnudo(z, g, de)` lo diga, rostro pintado delante y tela oscura, más fina, en lo demás.
    `quita(z, de)`: partes que la ropa tapa del todo y no hace falta dibujar. `orejas`: lo que pide rostro.oreja, para cambiar las del cuerpo por unas propias. `quijada_`: [(y, z), ...] del borde de la mandíbula; por debajo, el cuello va en sombra.
    `borde`: lo mismo, pero con la rama que sube hasta el lóbulo: esculpe el canto y el hueco tras la mandíbula (rostro.mandibula)"""
    CF, W, nv = C.F, globals()['W'], A([v.normal[:] for v in cuerpo.data.vertices]); sobra = np.zeros(len(CF), bool)
    if molde is None: CV = talla(C.V, **t)
    else: import rostro; CV, sobra, (pv, pf) = rostro.moldea(C.V, C.F, W[:, nombres.index('head')] > .5, **molde); O.pon(pv, pf, ROSTRO, 'head', grupo='traje')      # rostro esculpido, no solo alisado
    if molde is not None:                                  # la piel que repite el parche se quita: a una décima de milímetro asoma en motas
        from mathutils import Vector; from mathutils.bvhtree import BVHTree
        ar_ = BVHTree.FromPolygons([Vector(p) for p in pv], [tuple(f) for f in pf]); cerca = lambda p: ar_.find_nearest(Vector(p), .0011)[0] is not None; pega = np.zeros(len(CV), bool)
        for i in np.flatnonzero(W[:, nombres.index('head')] > .5): pega[i] = cerca(CV[i])
        if borde is not None:                              # y la que lo roza se queda un pelo por debajo, para que no asome a trozos
            for i in np.flatnonzero(W[:, nombres.index('head')] > .5):
                q_, n_, _, e_ = ar_.find_nearest(Vector(CV[i]), .0040)
                if q_ is not None and CV[i][1] < -.07: n_ = A(n_) if n_[1] < 0 else -A(n_); CV[i] += n_ * min(0., -.0012 - float((CV[i] - A(q_)) @ n_))
        sobra = np.array([bool(sb) or (all(pega[i] for i in f) and cerca(CV[list(f)].mean(0))) for f, sb in zip(CF, sobra)])
    if orejas is not None:
        import rostro; CV = rostro.aplana_orejas(CV, W[:, nombres.index('head')] > .5); oV, oF, oh = rostro.oreja(**orejas)
        for l in (1, -1): O.pon(oV * [l, 1, 1], oF if l > 0 else [f[::-1] for f in oF], PIEL, 'head', grupo='traje')['at'] = dict(hueco=oh)
    if borde is not None:                                  # malla más fina junto al canto: con la del cuerpo saldría a escalones
        import rostro; hw = [nombres.index('head'), nombres.index('neck_01')]; CF = [f for f, sb in zip(CF, sobra) if not sb]; cb = W[:, hw].sum(1) > .5; nu = tapa_huecos(CF, CV, cb & (CV[:, 1] > -.125)); poros = [f for f in nu if np.ptp(CV[list(f)], axis=0).max() < .009]; nu = [f for f in nu if f not in poros]
        for f in poros: CV[list(f)] = CV[list(f)].mean(0)            # los agujeros diminutos se cierran juntando su borde
        CF = CF + [f if sum(np.cross(CV[f[i]] - CV[f[0]], CV[f[(i + 1) % len(f)]] - CV[f[0]]) @ nv[list(f)].mean(0) for i in range(1, len(f))) > 0 else f[::-1] for f in nu]
        for ancho in (.018, .009):
            e_ = lambda c: (np.abs(rostro.fuera_de(c[:, 1], c[:, 2], borde)) < ancho) & (np.abs(c[:, 0]) > .015) & (np.abs(c[:, 0]) < .1) & (c[:, 1] > borde[0][0]) & (c[:, 2] > borde[0][1] - .02)
            CV, CF, (W, nv) = rostro.afina(CV, CF, [W, nv], e_)
        CV = rostro.mandibula(CV, CF, W[:, hw].sum(1) > .5, borde); sobra = np.zeros(len(CF), bool)
    z = zi(CV[:, 2]); g = np.degrees(np.arctan2(-CV[:, 0], -(CV[:, 1] - .015))); manda = np.argmax(W, 1); de = lambda *p: np.array([n.startswith(p) for n in nombres])[manda]
    cab = de('head', 'neck'); piel_v = cab | (z > 1.53) & (np.abs(CV[:, 0]) < .13 * kh) | desnudo(z, g, de); m0 = A([0, -.030, zc(1.715)]); tapa = np.degrees(np.arccos(np.clip((CV[:, 2] - m0[2]) / np.maximum(np.linalg.norm(CV - m0, axis=1), 1e-6), -1, 1))); ga = np.abs(np.degrees(np.arctan2(-CV[:, 0], -(CV[:, 1] + .030))))
    fuera = cab & (z > 1.69) & tapa_pelo(tapa, ga)
    if quita is not None: fuera = fuera | quita(z, de)
    F = [f for f, sb in zip(CF, sobra) if not sb and not all(fuera[i] for i in f)]; F = F + (tapa_huecos(F, CV, cab & (CV[:, 1] > -.112)) if quijada_ is not None else []); cen = A([CV[list(f)].mean(0) for f in F]); nf = A([uni(np.cross(CV[f[1]] - CV[f[0]], CV[f[2]] - CV[f[0]])) for f in F]); zf = zi(cen[:, 2]); gf = np.abs(np.degrees(np.arctan2(-cen[:, 0], -(cen[:, 1] + .035)))); xf = cen[:, 0] / KX
    pintado = (np.hypot((np.abs(xf) - .033) / .026, (zf - 1.714) / .017) < 1) | (np.hypot(xf / .034, (zf - 1.640) / .014) < 1) | (np.hypot(xf / .022, (zf - 1.668) / .014) < 1); rostro_f = (zf > 1.586) & (zf < 1.80) & (gf < 74) & ((nf[:, 1] < -.10) | pintado) & (np.abs(xf) < .078) & (cen[:, 1] < -.045 * KX); piel_f = [sum(piel_v[i] for i in f) * 2 > len(f) for f in F]
    gv = guante(z, g, de) if guante else np.zeros(len(z), bool); guantes = [sum(gv[i] for i in f) * 2 > len(f) for f in F]; tv = tela(z, g, de) if tela else np.zeros(len(z), bool); telas = [sum(tv[i] for i in f) * 2 > len(f) for f in F]; rostro_f = sin_islas(F, rostro_f)
    bajo = (lambda P: rostro.fuera_de(P[:, 1], P[:, 2], borde)) if borde is not None else (lambda P: np.interp(P[:, 1], *np.asarray(quijada_, float).T) - P[:, 2])
    if quijada_ is not None: baja_f = bajo(cen); rostro_f = np.asarray(rostro_f) & (baja_f < (-.0018 if borde is not None else np.where(cen[:, 1] > -.112, -.012, .001)))
    O.pon(CV + nv * np.where(gv, .0012, np.where(tv, .0048, 0))[:, None] - nv * np.where(piel_v | tv, 0., entra)[:, None], F, [ROSTRO if r else TELA if e else CUERO if u else PIEL if p else traje for r, p, u, e in zip(rostro_f, piel_f, guantes, telas)], W, grupo='traje')
    if quijada_ is not None: baja = bajo(CV); filo = (.0005, np.interp(CV[:, 1], [-.118, -.092], [.011, .0045])) if borde is not None else (.004, .010); O.piezas[-1]['at'] = dict(hueco=np.where(cab, sombra * np.clip((W[:, [nombres.index('head'), nombres.index('neck_01')]].sum(1) - .45) / .5, 0, 1) * np.clip((baja + filo[0]) / filo[1], 0, 1) * (.62 - .22 * np.clip((baja - .008) / .05, 0, 1)) * np.clip((CV[:, 1] + .122) / .022, 0, 1), 0.))
    return CV
