"""Xiake, el samurái de SoloWarriors, sobre el cuerpo del guerrero: haori blanco de forro negro y oro, kimono negro abierto,
hakama recogida en el tobillo, melena suelta con moño y pies descalzos en sandalias.

La referencia es su aspecto en SoloWarriors (arpg/previews/xiake-suelto.jpg), que solo se ha leído. La cara es la misma pintura,
encajada en la cabeza de este cuerpo por `encaja_cara`. K es la katana que empuña, negra de filo carmesí.
"""
from armadura_labrado import *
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
    """tela de dos colores: `fuera` queda del lado al que apunta `hacia` (un punto interior del que se aleja)"""
    p = O.lienzo(fun, ns, nt, grueso, fuera, pesos, parte, cerrado); m = 2 * (ns - 1) * (nt - 1); V = p['V']; f = p['F'][:m:2]; q = A([V[list(x)] for x in f[::max(1, len(f) // 80)]]); c = q.mean(1); n = np.cross(q[:, 1] - q[:, 0], q[:, 3] - q[:, 0]); o = A(hacia); o = c - (np.stack([np.interp(c[:, 2], o[:, 2], o[:, i]) for i in (0, 1)] + [c[:, 2]], 1) if o.ndim > 1 else o)
    mira = np.sum(uni(n) * uni(o), 1).mean() > 0; p['M'][(1 if mira else 0):m:2] = [dentro_] * (m // 2); return p
def trazo(c, pts, anchos, h=.0010, mat=PINTURA, pesos=None, n=26):
    """pincelada de ancho variable, en metros, pintada sobre el campo"""
    pts = A(pts); e = c.escala(pts.mean(0)); t = np.linspace(0, 1, n); q = pasa(pts * e, t); d = uni(np.gradient(q, axis=0)); l = np.stack([-d[:, 1], d[:, 0]], 1); w = np.interp(t, np.linspace(0, 1, len(anchos)), anchos)
    def f(s, t): i = np.rint(t * (n - 1)).astype(int); r = (q[i] + l[i] * (w[i] * (s - .5))[..., None]) / e; return c.punto(r[..., 0], r[..., 1], h)
    return O.lienzo(f, 3, n, .0004, mat, pesos, c.parte)
class Bordado(Chapa):
    """hilo de oro sobre una tela: sigue sus pesos"""
    def __init__(s, c, h=.0008, pesos='cuerpo'): s.c, s.H, s.pesos = c, (lambda q: np.full(len(A(q)), h)), pesos
def cenefa(ch, a, b0, b1, amp, r, n=7, m=60, brotes=1.):
    """rama de volutas alternas a lo largo de una banda"""
    b = np.linspace(b0, b1, m); ta = np.stack([a + amp * np.sin(np.linspace(0, n * math.pi, m)), b], 1); R = np.linalg.norm((ta[m // n] - ta[0]) * ch.c.escala((a, (b0 + b1) / 2))) * .30
    ramaje(ch, ta, [((k + .5) / n, R * brotes, -1 if k % 2 else 1, .9, 1.15, 1) for k in range(n)], r)

# ------------------------------------------------------------------ CARA: la pintura de Xiake, encajada en esta cabeza
CARA = dict(x=.090, z0=1.565, z1=1.835, lado=(1024, 1536)); O.cara = CARA
def encaja_cara(ruta):
    """lleva ojos, nariz, boca y barbilla de la pintura a los de la cabeza. Devuelve la imagen que se proyecta de frente"""
    im = bpy.data.images.load(ruta); w, h = im.size; P = A(im.pixels[:]).reshape(h, w, -1)[::-1, :, :3]; bpy.data.images.remove(im); ancho, alto = CARA['lado']
    x = (np.arange(ancho) + .5) / ancho * 2 * CARA['x'] - CARA['x']; z = CARA['z1'] - (np.arange(alto) + .5) / alto * (CARA['z1'] - CARA['z0'])
    fila = curva(z, [(1.565, 1500), (1.5935, 1396), (1.6170, 1255), (1.6405, 1113), (1.6660, 1004), (1.6900, 862), (1.7150, 694), (1.7270, 606), (1.7450, 470), (1.7900, 200), (1.835, 20)]); col = 530 - x / 1.42e-4
    X, Y = np.meshgrid(col, fila); nariz = (X > 530) & (X < 646) & (Y > 515) & (Y < 1062)                     # la sombra de la nariz se queda; el resto del lado oscuro repite el claro
    X = np.where((X > 530) & ~nariz, 1060 - X, X); X = np.clip(X, 1, w - 2); Y = np.clip(Y, 1, h - 2); i, j = np.floor(X).astype(int), np.floor(Y).astype(int); u, v = (X - i)[..., None], (Y - j)[..., None]
    Q = (P[j, i] * (1 - u) + P[j, i + 1] * u) * (1 - v) + (P[j + 1, i] * (1 - u) + P[j + 1, i + 1] * u) * v; piel = P[60, 200]; borde = paso(np.abs(x), .066, .074)[None, :, None]; borde = np.maximum(borde, paso(z, 1.590, 1.583)[:, None, None]); borde = np.maximum(borde, paso(z, 1.760, 1.775)[:, None, None]); Q = Q * (1 - borde) + piel * borde
    s = bpy.data.images.new('xiake_rostro', ancho, alto, alpha=False); s.colorspace_settings.name = 'sRGB'; s.pixels = np.dstack([Q, np.ones(Q.shape[:2])])[::-1].astype(np.float32).ravel(); s.pack(); s.use_fake_user = True; O.tono = tuple(float(x) for x in piel); return s
O.rostro = encaja_cara(os.path.join(RAIZ, 'recursos', 'caras', 'xiake.jpg'))

O.parte = cabeza_p; O.grupo = 'traje'
def talla(V):
    """cabeza de anime: párpados y labios lisos, porque van pintados, nariz recta y mentón firme. Es una copia; el guerrero no cambia"""
    V = V.copy(); c = A([0, -.035]); g = np.degrees(np.arctan2(-V[:, 0], -(V[:, 1] - c[1]))); z = zi(V[:, 2]); x = np.abs(V[:, 0]); si = (z > 1.585) & (z < 1.80) & (np.abs(g) < 80) & (V[:, 1] < -.03); S = cara.punto(g, z)
    ojo = np.exp(-(np.clip(np.hypot((x - .033) / .024, (z - 1.7135) / .0135) - 1, 0, 9) / .35)**2); boca = np.exp(-(np.clip(np.hypot(x / .032, (z - 1.640) / .012) - 1, 0, 9) / .35)**2) * .75; k = np.where(si, np.maximum(ojo, boca), 0)[:, None]; V = V * (1 - k) + S * k
    puente = np.interp(z, [1.655, 1.664, 1.671, 1.690, 1.712, 1.728, 1.742], [0, .0030, .0068, .0066, .0062, .0040, 0]) * np.exp(-(x / np.interp(z, [1.662, 1.690, 1.72], [.0095, .0065, .0085]))**2); ceja = .0030 * G(z, 1.7270, .0070) * G(x, .032, .022); menton = .0040 * G(z, 1.602, .011) * G(x, 0, .016)
    V[:, 1] -= np.where(si, puente + ceja + menton, 0); quijada = (z > 1.57) & (z < 1.72) & (V[:, 1] < .01); V[:, 0] *= 1 - .075 * np.where(quijada, G(z, 1.622, .036) * paso(-V[:, 1], -.01, .05), 0); return V
CV = talla(C.V)

# ------------------------------------------------------------------ PELO
O.grupo = 'pelo'; O.peso = 'head'
craneo = Globo(cabeza_p, (0, -.030, zc(1.715)))
hebras = lambda g, k=1.: .0013 * np.abs(np.sin(np.radians(g) * 17 + 1.3)) + .0011 * np.abs(np.sin(np.radians(g) * 29 + .4 * k))
def casquete(s, t):
    g = vuelta(s); x = np.abs(g); fin = curva(x, [(0, 51), (22, 50), (45, 53), (62, 62), (78, 71), (94, 74), (106, 78), (115, 94), (125, 112), (180, 118)]); b = 3 + (fin - 3) * A(t); return craneo.punto(g, b, .0120 + .0050 * np.sin(np.pi * np.clip(t, 0, 1)) + hebras(g) * paso(b, 4, 26) * 1.7 - .0095 * paso(t, .82, 1.) * (1 - paso(x, 55, 75)))
O.lienzo(casquete, 121, 30, .003, PELO, cerrado=True)
base = craneo.punto(180, 13, .008); eje = uni(A([0, .20, 1.])); xm = uni(np.cross(eje, (0, 1, 0))); ym = np.cross(eje, xm)
def giro_mono(perfil, surco):
    def f(s, t):
        s, t = np.broadcast_arrays(A(s), A(t)); g = -s * math.tau; n = len(perfil) - 1; r = curva(t, [(k / n, p[0]) for k, p in enumerate(perfil)]) * (1 + surco * np.abs(np.sin(g * 6 + t * 2.4))); z = curva(t, [(k / n, p[1]) for k, p in enumerate(perfil)]); return base + eje * z[..., None] + xm * (r * np.cos(g))[..., None] + ym * (r * np.sin(g) * 1.1)[..., None]
    return f
O.lienzo(giro_mono([(.030, -.008), (.020, .006), (.0165, .018)], .10), 41, 6, .002, PELO, cerrado=True)
O.lienzo(giro_mono([(.0180, .012), (.0195, .016), (.0190, .022), (.0196, .028), (.0178, .033)], 0.), 25, 12, .002, MECA, cerrado=True)
def hoja_pelo(p, r, plano=.38, n=7, suave_=18, pesos=None, arriba=(0, 0, 1)):
    q = pasa(p, np.linspace(0, 1, suave_))
    for _ in range(3): q[1:-1] = (q[:-2] + 2 * q[1:-1] + q[2:]) / 4          # sin codos
    return O.tubo(q, r, n, PELO, pesos, ry=[x * plano for x in r], arriba=arriba)
rz = np.random.default_rng(21)
for k in range(22):                                         # el penacho: hojas de pelo que se abren y acaban en punta
    g = k * 2.399; ab = .15 + .85 * ((k + .5) / 22); d = xm * math.cos(g) + ym * math.sin(g); L = rz.uniform(.060, .086) * (1.15 - .30 * ab); cae = .046 * ab**2
    P = [base + eje * .026 + d * .008, base + eje * (.026 + L * .42) + d * (.012 + .030 * ab), base + eje * (.026 + L * .78) + d * (.014 + .058 * ab), base + eje * (.026 + L - cae) + d * (.016 + .088 * ab)]; hoja_pelo(P, A([.75, 1.2, .85, .04]) * .0150, .36, arriba=d)
for k in range(9): g = k * 1.9 + .6; d = xm * math.cos(g) + ym * math.sin(g); L = rz.uniform(.07, .11); hoja_pelo([base + eje * .026 + d * .010, base + eje * (.026 + L * .6) + d * .030, base + eje * (.026 + L * .95) + d * rz.uniform(.05, .10)], A([.9, .8, .1]) * .0022, .8, 5)

# telas que tocan al pelo: se definen aquí y se cosen más abajo
def holgura(g, z): r = np.radians(g); return curva(z, [(1.02, .014), (1.085, .016), (1.18, .016), (1.28, .012), (1.38, .009), (1.50, .007)]) + (1 - paso(z, 1.36, 1.46)) * (.0022 * np.sin(z * 58 + 2.4 * np.sin(r * 2 + .6)) + .0016 * np.sin(r * 9 + z * 24))
centro = lambda z: np.stack([0 * z, .015 + 0 * z, zc(z)], -1)
ropa = Forma(tronco_p, lambda g, z: torso_l.punto(g, z, holgura(g, z)), 1.02, 1.495, centro, na=180, nb=90)
def holgura_h(g, z):
    """el haori cae suelto desde los hombros: recto por la espalda y con pliegues que bajan"""
    r = np.radians(g); at = .5 - .5 * np.cos(r); k = (1 - paso(z, 1.30, 1.46)) * (1 - G(lado180(A(g) - 180), 0, 34) * G(z, 1.27, .13)); return curva(z, [(1.03, .050), (1.10, .048), (1.18, .043), (1.28, .032), (1.38, .024), (1.50, .018)]) + .010 * at * G(z, 1.16, .11) + k * (.0100 * np.sin(r * 9 + 1.2 * np.sin(z * 9)) * (.4 + .6 * at) + .0040 * np.sin(r * 17 + z * 13) + .0030 * np.sin(z * 31 - r * 3))
haori = Forma(tronco_p, lambda g, z: torso_l.punto(g, z, holgura_h(g, z)), 1.03, 1.495, centro, na=180, nb=90)
borde = lambda z: curva(z, [(1.02, 47), (1.10, 43), (1.20, 41), (1.32, 41), (1.42, 42), (1.50, 46)])      # por dónde se abre, en grados desde el centro

O.grupo = 'melena'; O.parte = cabeza_p
pesa_pelo = mezcla_pesos((1.00, {'spine_02': .8, 'spine_03': .2}), (1.26, {'spine_03': 1}), (1.44, {'spine_03': 1}), (1.53, {'spine_03': .55, 'neck_01': .45}), (1.60, {'neck_01': .55, 'head': .45}), (1.67, {'head': 1}))
onda_p = lambda s, k=1.: (.0032 * np.abs(np.sin(s * 41)) + .0026 * np.abs(np.sin(s * 67 + 1)) + .0022 * np.sin(s * 13)) * k
abre = np.linspace(100, 260, 161)
def dorso(x, z, h):
    """punto de la espalda, por encima del haori, a `x` metros del centro (positivo, su derecha)"""
    x, z, h = np.broadcast_arrays(A(x), A(z), A(h)); r = np.empty(x.shape + (3,))
    for i in np.ndindex(x.shape): zz = float(np.clip(z[i], 1.035, 1.49)); X = torso_l.punto(abre, zz)[:, 0]; r[i] = haori.punto(np.interp(-x[i] * kh, X, abre), zz, h[i])
    return r
fila_d = lambda m, z, h: lambda s: dorso(m * (1 - 2 * A(s).ravel()), np.full(A(s).size, z), h + onda_p(A(s).ravel(), 1.5)).reshape(A(s).shape + (3,))
O.lienzo(filas(*[(lambda b, h, k: lambda s: craneo.punto(105 + 150 * A(s), b, h + onda_p(A(s), k)))(b, h, k) for b, h, k in ((66, .0180, .5), (84, .0230, .8), (104, .0300, 1.))], lambda s: cuello.punto(98 + 164 * A(s), 1.590, .040 + onda_p(A(s))), lambda s: cuello.punto(100 + 160 * A(s), 1.545, .056 + onda_p(A(s))), fila_d(.108, 1.470, .040), fila_d(.112, 1.400, .032), fila_d(.108, 1.320, .024), fila_d(.095, 1.250, .016)), 81, 40, .0040, PELO, pesa_pelo)
def cae_espalda(s, z1, h, r, abierto, fase, cuerda=22):
    """mechón que nace en el casquete, pasa la nuca y cae por la espalda. s de -1 a 1"""
    g = 180 + s * 73; x = -s * .100 * abierto; zs = np.linspace(1.470, z1, 6); u = np.linspace(0, 1, 6); ond = .010 * np.sin(u * 5.5 + fase) * u
    P = np.concatenate([[craneo.punto(180 + s * 74, 40, .0120), craneo.punto(g, 74, .0245 + h * .4), craneo.punto(g, 104, .0350 + h * .7)], [cuello.punto(180 + s * 74, 1.570, .050 + h)], dorso(x * (1 + .35 * u) + ond, zs, .046 + h - .020 * u + .016 * np.sin(u * 4 + fase) * u)]); hoja_pelo(P, A([.25, .85, 1., 1., 1.02, 1., .95, .85, .6, .03]) * r, .34, 7, cuerda, pesa_pelo)
for capa_, (n, h, r) in enumerate(((13, .000, .0175), (12, .010, .0155), (9, .019, .0125))):
    for k in range(n): s = (k + .5) / n * 2 - 1; cae_espalda(s * (1. - .06 * capa_), 1.075 + .10 * abs(s)**1.5 + rz.uniform(-.035, .075) + .035 * capa_, h + rz.uniform(-.003, .003), r * rz.uniform(.8, 1.15), rz.uniform(.90, 1.22), rz.uniform(0, 6.3))
for k in range(16): s = rz.uniform(-1.02, 1.02); cae_espalda(s, rz.uniform(1.02, 1.24), rz.uniform(.012, .034), rz.uniform(.0022, .0038), rz.uniform(1.0, 1.55), rz.uniform(0, 6.3), 18)
def por_delante(l, b0, g1, sale, gc, hc, x, y, gz, z1, h, r, plano=.40):
    """mechón que nace en la raya, dobla sobre la sien y cae por delante del hombro"""
    P = [craneo.punto(l * 5, b0, .0110), craneo.punto(l * (g1 * .42), b0 + 11, .0200 + sale * .8), craneo.punto(l * g1 * .80, 58, .0220 + sale), craneo.punto(l * g1, 76, .0185 + sale * .8)]; P = np.concatenate([P, cara.punto(l * A([gc, gc + 1, gc]), A([1.690, 1.645, 1.603]), A([.0130, .0150, .0220]) + hc)])
    if z1 < 1.52: P = np.concatenate([P, [yugo.punto(l * x, y, .050 + h)], haori.punto(l * A([gz + 5, gz + 2, gz]), A([1.425, (1.425 + z1) / 2, z1]), A([.034, .028, .020]) + h)]); w = [.25, .8, 1., 1.05, 1., .95, .9, .85, .8, .55, .03]
    else: w = [.3, .9, 1.05, 1., .8, .45, .03]
    hoja_pelo(P, A(w) * r, plano, 7, 30, pesa_pelo)
for l in (1, -1):
    for q in ((22, 60, .004, 66, .002, .070, .078, 31, 1.265, .000, .0125), (17, 66, .008, 71, .004, .078, .068, 36, 1.215, .004, .0115), (26, 53, .002, 61, .001, .064, .084, 27, 1.330, .003, .0085), (12, 71, .010, 76, .007, .086, .058, 41, 1.290, .007, .0100), (28, 64, .010, 68, .010, .074, .074, 33, 1.180, .010, .0040)): por_delante(l, *q)
    for q in ((30, 47, .003, 57, .0, 0, 0, 0, 1.60, 0, .0060), (24, 74, .006, 80, .004, 0, 0, 0, 1.60, 0, .0100)): por_delante(l, *q)
def flequillo(p, r): hoja_pelo(p, A([.4, 1., .9, .7, .35, .03]) * r, .5, 6, 20, 'head')     # mechones finos sobre la frente
flequillo([craneo.punto(6, 30, .011), craneo.punto(10, 44, .021), craneo.punto(15, 55, .0225), cara.punto(20, 1.748, .0165), cara.punto(23, 1.722, .0140), cara.punto(22, 1.692, .0125)], .0052)
flequillo([craneo.punto(2, 30, .011), craneo.punto(-4, 43, .021), craneo.punto(-12, 55, .0225), cara.punto(-20, 1.752, .0170), cara.punto(-27, 1.730, .0150), cara.punto(-30, 1.708, .0130)], .0044)
flequillo([craneo.punto(12, 32, .011), craneo.punto(24, 46, .022), craneo.punto(33, 57, .0230), cara.punto(40, 1.744, .0175), cara.punto(44, 1.700, .0150), cara.punto(43, 1.655, .0130)], .0040)
flequillo([craneo.punto(-10, 32, .011), craneo.punto(-26, 46, .022), craneo.punto(-38, 57, .0230), cara.punto(-45, 1.742, .0175), cara.punto(-49, 1.690, .0150), cara.punto(-47, 1.640, .0130)], .0046)

# ------------------------------------------------------------------ KIMONO negro, abierto hasta el esternón, con vivo blanco y oro
O.grupo = 'kimono'; O.parte = tronco_p; O.peso = 'cuerpo'
escote = lambda z: curva(z, [(1.02, -6), (1.10, -5), (1.17, -1.5), (1.215, 3), (1.27, 9.5), (1.33, 15.5), (1.39, 21), (1.44, 27), (1.50, 34)])
def paño_k(l, h0):
    def f(s, t): z = 1.488 - .460 * A(t); e = escote(z) + 1.; return ropa.punto(l * (e + (190 - e) * A(s)), z, h0)
    return f
for l, h0 in ((1, .0), (-1, .0022)): O.lienzo(paño_k(l, h0), 46, 40, .0026, TELA)
for l in (1, -1): O.lienzo(lambda s, t: yugo.punto(*(lambda g, r: (l * r * np.sin(g), r * np.cos(g)))(np.radians(46 + 134 * A(s)), .070 + .105 * A(t)), .0085), 25, 10, .0026, TELA)
def camino(l, w, h):
    """borde del escote: rodea la nuca y baja por el lado l; w es lo que se aparta, en metros"""
    r = .0690 + w; return A([yugo.punto(l * r * math.sin(math.radians(g)), r * 1.04 * math.cos(math.radians(g)), h + .0085) for g in (180, 171, 150, 118, 86, 62)] + [ropa.punto(l * (float(escote(z)) + w * 330), z, h) for z in (1.445, 1.385, 1.320, 1.255, 1.190, 1.110, 1.040)])
def banda(l, w0, w1, h, mat, n=44, bulto=.0020):
    a, b = camino(l, w0, h), camino(l, w1, h); d = uni(ropa.punto(0, 1.4) - A([0, 0, zc(1.4)])); O.lienzo(lambda s, t: pasa(a, t) * (1 - s)[..., None] + pasa(b, t) * s[..., None] + d * (bulto * np.sin(np.pi * s))[..., None], 5, n, .0026, mat)
for l, h in ((1, .0030), (-1, .0062)):
    banda(l, -.0005, .0100, h + .0022, CINTA); banda(l, .0085, .0420, h, TELA); O.tubo(pasa(camino(l, .0098, h + .0042), np.linspace(0, 1, 40)), .0012, 5, ORO); O.tubo(pasa(camino(l, .0385, h + .0024), np.linspace(0, 1, 40)), .0009, 5, ORO)
# lo que pinta el dibujante en el pecho: clavículas, esternón y pectorales
O.grupo = 'traje'
for l in (1, -1): trazo(torso, [(l * 5, 1.4860), (l * 11, 1.4835), (l * 20, 1.4870)], [.0004, .0021, .0003], .0008, n=12); trazo(torso, [(l * 1.4, 1.3050), (l * 6, 1.2920), (l * 13, 1.2905)], [.0003, .0022, .0003], .0008, n=12)
trazo(torso, [(0, 1.4350), (.3, 1.3900), (0, 1.3300), (.2, 1.2750)], [.0002, .0019, .0022, .0003], .0008, n=16); trazo(torso, [(-2.8, 1.4480), (0, 1.4420), (2.8, 1.4480)], [.0003, .0016, .0003], .0008, n=8)

# ------------------------------------------------------------------ HAORI blanco, forro negro, solapas bordadas en oro
O.grupo = 'haori'; eje_c = np.stack([np.zeros(6), np.full(6, .015), zc(np.linspace(1.0, 1.6, 6))], 1)
pesa_h = lambda V: (lambda k, W0: W0 * (1 - k) + np.eye(len(nombres))[nombres.index('pelvis')] * k)(paso(zi(V[:, 2]), 1.16, 1.045)[:, None], tronco_p.pesos(V))
def cuerpo_h(s, t): z = 1.488 - .440 * A(t); e = borde(z); return haori.punto(e + (360 - 2 * e) * A(s), z, 0.)
forrado(cuerpo_h, 91, 36, .0044, CINTA, TRAJE, eje_c, pesa_h)
pesa_ala = {'clavicle_r': .60, 'spine_03': .26, 'upperarm_r': .14}
def fila_h(x, h, largo_=1., baja=0., sale=0.):
    def f(s): y = (.116 - .240 * A(s)) * largo_; k = np.ones_like(A(s)); return yugo.punto(x - .010 * (2 * A(s) - 1)**2, y, h) - ARRIBA * (baja * k)[..., None] + A([-1., 0, -.1]) * (sale * k)[..., None]
    return f
inicio = len(O.piezas)
forrado(filas(fila_h(.068, .0200, .70), fila_h(.100, .0235, .92), fila_h(.135, .0260), fila_h(.168, .0280), fila_h(.192, .0280, 1., .002), fila_h(.205, .0270, 1., .012, .004)), 29, 24, .0044, CINTA, TRAJE, (-.10, .01, 1.30), pesa_ala, yugo.parte)
O.tubo(fila_h(.2055, .0282, 1., .0125, .004)(np.linspace(0, 1, 25)), .0013, 5, ORO, pesa_ala); O.espejo(inicio)
def solapa(l):
    """las dos orillas de la solapa, de la nuca al bajo: la cosida y la que queda libre"""
    n = [(180, .090, .024, .066, .052), (171, .090, .024, .066, .052), (150, .092, .024, .067, .050), (118, .096, .024, .071, .043), (88, .100, .025, .076, .032), (62, .103, .026, .080, .022)]; Z = (1.455, 1.400, 1.330, 1.250, 1.170, 1.100, 1.048)
    en = lambda r, g, h: yugo.punto(l * r * math.sin(math.radians(g)), r * 1.05 * math.cos(math.radians(g)), h); return A([en(r, g, h) for g, r, h, _, _ in n] + [haori.punto(l * (float(borde(z)) + 13.5), z, .0050) for z in Z]), A([en(r, g, .018) + ARRIBA * sube for g, _, _, r, sube in n] + [haori.punto(l * (float(borde(z)) - 2.), z, .0075) for z in Z])
def sup_solapa(l):
    a, b = solapa(l); d = uni(a - np.stack([0 * a[:, 0], .012 + 0 * a[:, 0], a[:, 2] - .10], 1)); return lambda s, t: pasa(a, t) * (1 - A(s))[..., None] + pasa(b, t) * A(s)[..., None] + pasa(d, t) * (.0075 * np.sin(np.pi * np.clip(A(s), 0, 1)))[..., None]
for l in (1, -1):
    f = sup_solapa(l); forrado(f, 9, 60, .0042, CINTA, TRAJE, A([[0, .02, .9], [0, .02, 1.40], [0, -.01, 1.75]]), pesa_h); ca = Pano(tronco_p, f, lambda P: P - np.stack([0 * P[..., 0], .015 + 0 * P[..., 0], P[..., 2] - .05], -1), nb=120); ch = Bordado(ca, .0026, pesa_h)
    for s0, r in ((.07, .0018), (.93, .0018), (.15, .0010), (.85, .0010)): ch.tubo(np.stack([np.full(60, s0), np.linspace(.0, 1., 60)], 1), r, ORO, 0, 5)
    cenefa(ch, .505, .48, .985, .14, .0025, 9, 80, 1.05)

# ------------------------------------------------------------------ MANGAS: blancas hasta el codo; por debajo asoma el forro negro, más largo
O.grupo = 'manga_r'; O.parte = brazo_p; O.peso = 'cuerpo'; inicio = len(O.piezas)
manga_c = Cilindro(brazo_p, [(0, H['upperarm_r']), (1, H['lowerarm_r']), (2, H['hand_r'])], fuera_brazo, FRENTE, -.05, 1.6, tope=.13, suaviza=(12, .014)); 
cae = lambda g: .5 - .5 * np.cos(np.radians(g + 20))        # la bolsa cuelga por debajo del brazo
def alto_manga(g, b, d=0.): r = np.radians(g); k = paso(b, .15, .8); return curva(b, [(-.05, .016), (.15, .024), (.40, .036), (.70, .050), (1.0, .062), (1.25, .070), (1.45, .074)]) * (1 + .95 * cae(g) * paso(b, .30, 1.25)) - d + k * (.0060 * np.sin(r * 6 + 1.4 * np.sin(b * 5)) + .0045 * np.sin(b * 13 + 1.7 * np.sin(r + .6)) + .0030 * np.sin(r * 11 - b * 7))
hasta = lambda g: 1.12 + .10 * cae(g)
def manga(s, t, d=0., mas=0.): g = A(s) * 360; return manga_c.punto(g, -.05 + (hasta(g) + mas + .05) * A(t), alto_manga(g, -.05 + (hasta(g) + mas + .05) * A(t), d))
O.lienzo(manga, 61, 34, .0040, CINTA, cerrado=True)
def forro(s, t): b = 1.00 + (hasta(A(s) * 360) + .19 - 1.00) * A(t); g = A(s) * 360; return manga_c.punto(g, b, alto_manga(g, b, .0065))
O.lienzo(forro, 61, 12, .0034, TRAJE, cerrado=True)
x = np.linspace(0, 1, 61)
for d, r in ((-.0028, .0016), (-.0026, .0008)): O.tubo(manga(x, np.full(61, 1. if r > .001 else .965), d), r, 5, ORO, tapas=False)
O.tubo(forro(x, np.full(61, .985)) , .0011, 5, ORO, tapas=False); O.espejo(inicio)

# blasón de oro en la espalda: dos óvalos y el bambú, con su cordón
O.grupo = 'haori'; O.parte = tronco_p; blason = Bordado(haori, .0032, 'cuerpo'); e = torso_l.escala((180, 1.27)); t = np.linspace(0, math.tau, 61)
for a_, b_, r in ((.054, .108, .0030), (.045, .095, .0016)): blason.tubo(np.stack([180 + a_ * np.cos(t) / e[0], 1.270 + b_ * np.sin(t) / e[1]], 1), r, ORO, 0, 6)
def hoja_b(c, g, L, w):
    u, v = A([math.cos(math.radians(g)), math.sin(math.radians(g))]), A([-math.sin(math.radians(g)), math.cos(math.radians(g))]); trazo(haori, [(180 + (c[0] + q[0]) / e[0], 1.270 + (c[1] + q[1]) / e[1]) for q in (u * L * k + v * L * .06 * math.sin(3.1 * k) for k in (0, .3, .65, 1))], [.0005, w, w * .8, .0003], .0046, ORO, 'cuerpo', 14)
for c, g, L, w in (((0, .010), 90, .060, .015), ((0, .010), 48, .050, .013), ((0, .010), 132, .050, .013), ((0, -.012), -90, .064, .013), ((0, -.004), -52, .048, .012), ((0, -.004), -128, .048, .012), ((0, .0), 8, .032, .009), ((0, .0), 172, .032, .009)): hoja_b(c, g, L, w)

# ------------------------------------------------------------------ COLA del haori: en el combate es tela viva
O.grupo = 'faldon'
def pesa_larga(V):
    z = zi(V[:, 2]); t = np.clip((1.05 - z) / .50, 0, 1); m = .86 * paso(t, .05, .75); d = paso(-V[:, 0], -.085, .085); b = paso(.60 - z, 0., .34) * .80; r = np.zeros((len(V), len(nombres))); r[:, nombres.index('pelvis')] = 1 - m
    for l, k in (('r', d), ('l', 1 - d)): r[:, nombres.index('thigh_' + l)] = m * k * (1 - b); r[:, nombres.index('calf_' + l)] = m * k * b
    return r
O.peso = pesa_larga; LARGO = .60
def cola(s, t, h=0.):
    s, t = np.broadcast_arrays(A(s), A(t)); z = 1.066 - (LARGO + .016 - .035 * np.cos(math.tau * s) + .012 * np.sin(s * 21)) * t; g0 = 47 + 5 * t; g = g0 + (360 - 2 * g0) * s; P0 = haori.punto(g, np.maximum(z, 1.045), -.0060 + .0110 * paso(t, .035, .12)); n = cintura.normal(g); at = np.sin(np.radians(g) / 2)**2; lat = np.sin(np.radians(g))**2
    o = np.sin(s * 7 * math.tau + .6) + .35 * np.sin(s * 15 * math.tau + 1.2 + 2 * t); return P0 * [1, 1, 0] + zc(z)[..., None] * ARRIBA + n * (.010 * paso(t, 0, .25) + (.050 + .075 * at + .056 * lat) * t**1.05 + .023 * paso(t, 0, .7) * np.sign(o) * np.abs(o)**.85 + h)[..., None]
forrado(cola, 111, 26, .0044, CINTA, TRAJE, eje_c)
x = np.linspace(0, 1, 100); O.tubo(cola(x, np.full(100, .985), .0024), .0015, 5, ORO); O.tubo(cola(x, np.full(100, .955), .0024), .0008, 5, ORO)
for l, f in ((1, lambda a, b: cola(A(a), A(b))), (-1, lambda a, b: cola(1 - A(a), A(b)))):
    y = np.linspace(0, .985, 40)
    for a_, r in ((.004, .0015), (.052, .0011)): O.tubo(f(np.full(40, a_), y) + cintura.normal(np.full(40, l * 50.)) * .0026, r, 5, ORO)
    ch = Bordado(Pano(tronco_p, f, lambda P: P * [1, 1, 0] - [0, .015, 0], (0, .10), (0, 1), 24, 70), .0026, pesa_larga); cenefa(ch, .028, .06, .95, .0095, .0026, 8, 70, .95)

# ------------------------------------------------------------------ OBI: faja blanca y cinturón negro labrado en oro, con su lazo
O.grupo = 'obi'; O.peso = {'pelvis': .5, 'spine_01': .5}
obi = Forma(tronco_p, lambda g, z: torso_l.punto(g, z, .0265 + .0016 * np.sin((z - 1.03) * 210) - .004 * paso(np.abs(z - 1.078), .040, .060)), 1.005, 1.150, lambda z: np.stack([0 * z, .012 + 0 * z, zc(z)], -1), na=150, nb=40)
O.lienzo(lambda s, t: obi.punto(vuelta(s), 1.143 - .125 * A(t)), 81, 18, .0036, CINTA, cerrado=True); O.lienzo(lambda s, t: obi.punto(vuelta(s), 1.088 - .058 * A(t), .0048), 81, 10, .0036, PLACA, cerrado=True)
ch = Bordado(obi, .0076, O.peso); g = np.linspace(0, 360, 73)
for z, r in ((1.0885, .0026), (1.0300, .0026), (1.0815, .0010), (1.0370, .0010)): O.tubo(obi.punto(g, z, .0072), r, 6, ORO, tapas=False)
for l in (1, -1): ramaje(ch, np.stack([l * np.linspace(13, 78, 40), 1.0592 + .0075 * np.sin(np.linspace(0, 5 * math.pi, 40))], 1), [((k + .5) / 5, .0115, (-1 if k % 2 else 1) * l, .9, 1.2, 1) for k in range(5)], .0017)
def cinta_(P, w, mat=CUERDA, pesos=None, n=20, plano=.16): O.tubo(P, w, 8, mat, pesos, suave=n, ry=[x * plano for x in w], arriba=(0, -1, 0))
for l in (1, -1): cinta_([obi.punto(l * 1, 1.062, .014), obi.punto(l * 8, 1.079, .020), obi.punto(l * 13, 1.066, .018), obi.punto(l * 8, 1.050, .019), obi.punto(l * 1, 1.058, .016)], [.004, .0075, .0085, .0075, .004], plano=.45)
bolas([obi.punto(0, 1.060, .016)], [cintura.normal(0)], .0105, ORO, None, None, 12); O.tubo(obi.punto(6.2 * np.cos(np.linspace(0, math.tau, 19)), 1.060 + .0125 * np.sin(np.linspace(0, math.tau, 19)), .0165), .0020, 6, ORO, tapas=False)
O.grupo = 'faldon_lazo'; O.peso = pesa_larga
for g0, z1, w in ((4, .735, .0165), (-5, .800, .0150)):
    f = lambda s, t: obi.punto(g0 + 0 * A(s), 1.050 + 0 * A(t), .020) * [1, 1, 0] + ARRIBA * zc(1.052 - (1.052 - z1) * A(t))[..., None] + A([1., 0, 0]) * (w * (2 * A(s) - 1) * (.75 + .25 * A(t)))[..., None] + cintura.normal(g0) * (.034 * A(t)**.8 + .005 * np.sin(A(t) * 6 + g0))[..., None]
    O.lienzo(f, 5, 16, .0026, CINTA); ct = Pano(tronco_p, f, cintura.normal(g0)); ch = Bordado(ct, .0014, pesa_larga); q = [(x_, y_) for i, y_ in enumerate(np.linspace(.50, .95, 7)) for x_ in ((.28, .72) if i % 2 else (.5,))]; cuentas(ch, q, .0028, TRAJE); ch.tubo([(.0, .985), (.5, .985), (1., .985)], .0013, ORO)

# ------------------------------------------------------------------ HAKAMA: vuelo de tablas con pespunte de oro y dos perneras que se recogen en el tobillo
O.grupo = 'hakama'; O.peso = pesa_falda
def tablas(g): x = np.abs(lado180(g)); f = (x / 11.) % 1; return np.where(f < .80, f / .80, (1 - f) / .20) - .5 - 1.0 * np.exp(-(x / 3.)**2)
def vuelo(s, t, h=0.): s, t = np.broadcast_arrays(A(s), A(t)); g = vuelta(s); n = cintura.normal(g); lat = np.sin(np.radians(g))**2; z = 1.040 - .225 * t; return cintura.punto(g) * [1, 1, 0] + zc(z)[..., None] * ARRIBA + n * (.0130 + (.036 + .016 * lat) * t**.9 + (.0020 + .0085 * paso(t, .02, .8)) * tablas(g) + h)[..., None]
O.lienzo(vuelo, 181, 16, .0032, TRAJE, cerrado=True); x = np.linspace(0, 1, 181); O.tubo(vuelo(x, np.full(181, .93), .0022), .0012, 5, ORO, tapas=False)
O.grupo = 'pernera_r'; O.parte = pierna_p; O.peso = 'cuerpo'; inicio = len(O.piezas)
pata = Cilindro(pierna_p, [(-1, H['thigh_r']), (0, H['calf_r']), (1, H['foot_r'])], FUERA, FRENTE, -1.02, 1.0, tope=.17, suaviza=(12, .020))
def pernera(s, t):
    g = A(s) * 360; b = -1.00 + 1.90 * A(t); r = np.radians(g); dentro_ = .5 - .5 * np.cos(r); bulto = curva(b, [(-1., .012), (-.7, .024), (-.35, .036), (0., .048), (.30, .062), (.55, .068), (.72, .054), (.82, .028), (.88, .013), (.92, .010)]); k = paso(b, -.8, -.1) * (1 - paso(b, .74, .86))
    pl = k * (.0105 * np.sin(r * 8 + 1.3 * np.sin(b * 2.5)) + .0060 * np.sin(r * 15 - 2 * b) + .0055 * np.sin(b * 11 + 2 * np.sin(r * 2))) + .0032 * paso(b, .60, .82) * np.sin(r * 22); return pata.punto(g, b, bulto * (1 - .30 * dentro_ * (1 - paso(b, -.2, .3))) + pl)
O.lienzo(pernera, 73, 46, .0034, TRAJE, cerrado=True)
g = np.linspace(0, 360, 33)
for b, r in ((.885, .0050), (.905, .0044)): O.tubo(pata.punto(g, b, .0110), r, 6, TELA, tapas=False)
O.espejo(inicio)

# ------------------------------------------------------------------ BRAZALES negros con franjas y signos de oro, y cordón rojo en la muñeca
O.grupo = 'brazal_r'; O.parte = brazo_p; O.peso = 'rigido'; inicio = len(O.piezas)
funda(ante, .30, .86, lambda s, t: .0062 + .0012 * np.sin(np.pi * t), 45, 12, PLACA, 'rigido', brazo_p); g = np.linspace(0, 360, 41)
for b, r in ((.30, .0028), (.345, .0011), (.485, .0011), (.505, .0011), (.655, .0011), (.675, .0011), (.815, .0011), (.86, .0028)): O.tubo(ante.punto(g, b, .0082), r, 6, ORO, tapas=False)
ea = ante.escala((0, .6)); signos = ([(-1, .8, 1, .8), (0, 1, 0, -1), (-.9, .1, .9, .1), (-.7, -.9, .7, -.9)], [(-.8, 1, -.8, -1), (-.8, .9, .8, .9), (.8, .9, .8, -1), (-.8, 0, .8, 0)], [(-1, .5, 1, .5), (-.4, 1, -.6, -1), (.4, 1, .7, -1), (-.9, -.3, .9, -.3)], [(0, 1, -.9, -.2), (0, 1, .9, -.2), (-.5, -.3, .5, -.3), (0, .2, 0, -1)])
for j, b in enumerate((.415, .580, .735)):
    for i in range(10):
        c0 = A([i * 36 + 18 * (j % 2), b]); w = A([.0085, .0125]) * (1 if j < 2 else .92)
        for x0, y0, x1, y1 in signos[(i * 3 + j) % 4]: q = c0 + A([[x0, -y0], [(x0 + x1) / 2 + .05, -(y0 + y1) / 2], [x1, -y1]]) * w / ea; O.tubo(ante.punto(q[:, 0], q[:, 1], .0080), [.0014, .0017, .0009], 4, ORO, ry=[.0008, .0009, .0005])
for b, r in ((.945, .0030), (.975, .0028)): O.tubo(ante.punto(g, b + .012 * np.sin(np.radians(g)), .0040), r, 7, CARMIN, tapas=False)
O.tubo(np.concatenate([ante.punto(A([60, 66]), A([.96, 1.0]), A([.006, .012])), mano.punto(A([70, 74]), A([.30, .55]), A([.012, .010]))]), [.0026, .0026, .0024, .0030], 6, CARMIN, 'hand_r', suave=10); O.espejo(inicio)

# ------------------------------------------------------------------ PIES descalzos en sandalias
O.grupo = 'sandalia_r'; O.parte = pie_p; O.peso = 'cuerpo'; inicio = len(O.piezas)
def planta():
    """contorno del pie, visto desde arriba, un poco más ancho"""
    k = C.V[(W[:, [nombres.index('foot_r'), nombres.index('ball_r')]].sum(1) > .5) & (C.V[:, 2] < .035)][:, :2]; c = k.mean(0); a = np.radians(np.arange(0, 360, 10)); D = np.stack([np.cos(a), np.sin(a)], 1); h = (k @ D.T).max(0) + .0055; P = []
    for i in range(36): j = (i + 1) % 36; P.append(np.linalg.solve(A([D[i], D[j]]), A([h[i], h[j]])))
    P = A(P); 
    for _ in range(3): P = (np.roll(P, 1, 0) + 2 * P + np.roll(P, -1, 0)) / 4
    return P
S_ = planta(); n = len(S_); med = S_.mean(0); an = lambda k, z: np.c_[med + (S_ - med) * k, np.full(n, z)]; V = np.concatenate([an(.97, -.0005), an(1.02, .003), an(1.02, .0105), an(.985, .0135)]); F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(3) for i in range(n)] + [tuple(range(n))[::-1], tuple(3 * n + i for i in range(n))]; O.pon(V, F if area(S_) > 0 else [f[::-1] for f in F], CUERO)
def correa(pts, w): p = A(pts); O.tubo(pie.punto(p[:, 0], p[:, 1], .0030), w, 8, CUERO, suave=18, ry=[x * .42 for x in w], arriba=(0, 0, 1))
correa([(98, .46), (72, .53), (40, .62), (8, .71), (-14, .80)], [.0070, .0080, .0072, .0062, .0050]); correa([(-104, .50), (-80, .56), (-52, .64), (-30, .73), (-14, .80)], [.0070, .0080, .0072, .0062, .0050]); correa([(-14, .79), (-15, .84), (-16, .885)], [.0046, .0040, .0036])
correa([(-112, .30), (-70, .355), (-30, .385), (0, .395), (30, .385), (70, .355), (112, .30)], [.0070, .0075, .0078, .0080, .0078, .0075, .0070]); O.espejo(inicio)

# ------------------------------------------------------------------ LA SEGUNDA KATANA, envainada a la izquierda, y la que empuña
O.grupo = 'katana_cinto'; O.parte = tronco_p; CINTO = {'pelvis': .6, 'spine_01': .4}; O.peso = CINTO
inicio = len(O.piezas); MA = marco_entre((-.035, -.395, 1.205), (.440, .245, .800), (0, 0, -1)); katana(O, MA, CINTO, funda=True, L=.70)
for q in O.piezas[inicio:]: q['M'] = [{CUERO: PLACA, PLACA: MECA, TELA: TRAJE, MECA: CINTA}.get(m, m) for m in q['M']]
K = Obra(C); K.grupo = 'katana'; K.peso = 'hand_r'; K.parte = brazo_p
def carmesi(L=.80):
    """hoja negra de filo carmesí, guarda de llamas rojas y puño trenzado en rojo. Origen en el puño; la hoja sube por +Z y el filo mira a -Y"""
    M, G0 = np.eye(4), .125; katana(K, M, 'hand_r', L=L)
    for q in K.piezas: q['M'] = [{TELA: CARMIN, MECA: TRAJE, PLACA: MECA}.get(m, m) for m in q['M']]
    del K.piezas[-1]                                       # la guarda redonda deja sitio a la de llamas
    for k in range(8):
        a = k * math.tau / 8 + .2; d = A([math.cos(a), math.sin(a), 0]); lado = A([-math.sin(a), math.cos(a), 0]); L1 = .050 if k % 2 == 0 else .036; K.tubo([A([0, 0, G0 - .006]) + d * .008, A([0, 0, G0 - .004]) + d * L1 * .55 + lado * .006, A([0, 0, G0 + (.014 if k % 2 == 0 else -.012)]) + d * L1 + lado * -.004], [.0085, .0075, .0006], 6, CARMIN, suave=9, ry=[.0045, .0040, .0005], arriba=(0, 0, 1))
    K.torno([(.0001, G0 - .010), (.021, G0 - .009), (.023, G0 - .005), (.021, G0 - .001), (.0001, G0)], 16, M, MECA)
    comba = lambda z: .055 * (z - G0)**2 / L**2; N, ani, w0 = 40, [], .0178
    for i in range(N + 1):
        s = i / N; z = G0 + s * L; w = w0 * (1 - .18 * s); g = .0038 * (1 - .35 * s); c = comba(z); pu = max(0., (s - .93) / .07); lomo, filo = c + w, c - w + 2 * w * pu**1.5 * .95; g *= 1 - .85 * pu; m1, m2 = filo + (lomo - filo) * .62, filo + (lomo - filo) * .27; ani.append(A([(0, lomo, z), (-g, m1, z), (-g * .70, m2, z), (0, filo, z), (g * .70, m2, z), (g, m1, z)]))
    V = np.concatenate(ani); F, MM = [], []
    for j in range(N):
        for i in range(6): F.append((j * 6 + i, j * 6 + (i + 1) % 6, (j + 1) * 6 + (i + 1) % 6, (j + 1) * 6 + i)); MM.append(PINTURA if i in (2, 3) else PLACA)
    F += [tuple(range(6))[::-1], tuple(N * 6 + i for i in range(6))]; MM += [PLACA, PINTURA]; K.pon(V, F, MM)
carmesi()

# ------------------------------------------------------------------ CUERPO: piel en cara, cuello, pecho, antebrazos y pies; el resto, bajo la ropa
nv = A([v.normal[:] for v in cuerpo.data.vertices]); z = zi(CV[:, 2]); g = np.degrees(np.arctan2(-CV[:, 0], -(CV[:, 1] - .015))); manda = np.argmax(W, 1); de = lambda *p: np.array([n.startswith(p) for n in nombres])[manda]
cab, bra, pie_v = de('head', 'neck'), de('lowerarm', 'hand', 'index', 'middle', 'ring', 'pinky', 'thumb', 'ik_hand'), de('foot', 'ball') | (de('calf') & (z < .22)); pecho_v = de('spine', 'clavicle', 'neck') & (z > 1.16) & (np.abs(g) < 62); piel_v = cab | bra | pie_v | pecho_v | (z > 1.53) & (np.abs(CV[:, 0]) < .13)
tapa = np.degrees(np.arccos(np.clip((CV[:, 2] - zc(1.715)) / np.maximum(np.linalg.norm(CV - A([0, -.030, zc(1.715)]), axis=1), 1e-6), -1, 1))); ga = np.abs(np.degrees(np.arctan2(-CV[:, 0], -(CV[:, 1] + .030)))); bajo_pelo = cab & (z > 1.69) & ((tapa < 38) | (ga > 128) & (tapa < 100))
F = [f for f in C.F if not all(bajo_pelo[i] for i in f)]; cen = A([CV[list(f)].mean(0) for f in F]); nf = A([uni(np.cross(CV[f[1]] - CV[f[0]], CV[f[2]] - CV[f[0]])) for f in F]); zf = zi(cen[:, 2]); gf = np.abs(np.degrees(np.arctan2(-cen[:, 0], -(cen[:, 1] + .035))))
pintado = (np.hypot((np.abs(cen[:, 0]) - .033) / .026, (zf - 1.714) / .017) < 1) | (np.hypot(cen[:, 0] / .034, (zf - 1.640) / .014) < 1) | (np.hypot(cen[:, 0] / .022, (zf - 1.668) / .014) < 1); rostro_f = (zf > 1.586) & (zf < 1.80) & (gf < 74) & ((nf[:, 1] < -.10) | pintado) & (np.abs(cen[:, 0]) < .078) & (cen[:, 1] < -.045); piel_f = [sum(piel_v[i] for i in f) * 2 > len(f) for f in F]
O.pon(CV - nv * np.where(piel_v, 0., .0060)[:, None], F, [ROSTRO if r else PIEL if p else TRAJE for r, p in zip(rostro_f, piel_f)], W, grupo='traje')
