"""Ren, el cazador de sombras, con el aspecto de la lámina que dio el usuario (salida/fichas/ren-lamina.png).

Cuerpo propio, a las medidas de la lámina: delgado y de piernas largas y finas.
sh taller.sh personaje cazador --sexo hombre --musculo .55 --peso .32 --medidas recursos/laminas/ren.json
La lámina solo enseña el frente: la espalda es propuesta nuestra. Mide 236 x 419 píxeles, así que de ella salen medidas y colores, no la pintura.
Aquí «cinta» es la camiseta, «traje» la sudadera, «tela» el abrigo, «carmin» su forro, «mimbre» el pantalón, «porcelana» la hombrera, «pintura» su filo de luz,
«cuerda» las correas de cuero, «cuero» los zapatos y el cinturón, y «placa» el mechón azul. La hombrera va solo en el hombro izquierdo.
K es su daga: el combate pone una en cada mano.
"""
from armadura_heroes import *
FORRO, PANTALON, CAMISA, SUDADERA, ESCAMA, FILO, CORREA, AZUL = CARMIN, MIMBRE, CINTA, TRAJE, PORCELANA, PINTURA, CUERDA, PLACA
rz = np.random.default_rng(12)
def solo_izquierda(desde):
    """lo hecho en el lado derecho pasa al izquierdo, sin copia"""
    n = len(O.piezas); O.espejo(desde); del O.piezas[desde:n]
def sombra_flequillo(Q, x, z):
    """la sombra que el flequillo echa sobre los ojos, de canto limpio, y los lados de la cara lisos"""
    k = paso(np.abs(x), .046, .060) * (1 - paso(z, 1.700, 1.712)); Q = Q * (1 - k[..., None]) + Q[60, Q.shape[1] // 2] * 0 + PIEL_REN * k[..., None]
    m = paso(z, 1.6985 + .0035 * np.sin(x * 210) - .10 * x, 1.7005 + .0035 * np.sin(x * 210) - .10 * x) * (np.abs(x) < .075); return Q * (1 - m[..., None] * (1 - A([.74, .62, .62])))
_i = bpy.data.images.load(os.path.join(RAIZ, 'recursos', 'caras', 'ren.jpg')); PIEL_REN = A(_i.pixels[:]).reshape(_i.size[1], _i.size[0], -1)[::-1][60, 200, :3].copy(); bpy.data.images.remove(_i)
encaja_cara('ren.jpg', 'ren', encima=sombra_flequillo, tono_=(.930, .745, .585))

# ------------------------------------------------------------------ PELO corto y revuelto, echado hacia su derecha; el flequillo tapa los ojos
O.parte = cabeza_p; O.grupo = 'pelo'; O.peso = 'head'
FIN = [(0, 48), (22, 50), (45, 58), (62, 70), (78, 80), (94, 82), (106, 90), (115, 98), (125, 104), (180, 108)]
c_ = lambda g, z, h: cara.punto(g, z, h)
hacia_ = lambda g, b: A([-math.sin(math.radians(g)) * math.sin(math.radians(b)), -math.cos(math.radians(g)) * math.sin(math.radians(b)), math.cos(math.radians(b))])
polar = lambda p: (math.degrees(math.atan2(-p[0], -p[1])), math.degrees(math.acos(max(-1, min(1, p[2]))))); REMOLINO = hacia_(-140, 24)
def rumbo(p, sesgo): t = p * (p @ REMOLINO) - REMOLINO; t = t / max(np.linalg.norm(t), .15); l_ = A([-1., -.15, 0]); return uni(t + sesgo * (l_ - p * (l_ @ p)))
def peina(g, b, L, r, alto, sesgo=.55, sale=0., n=7):
    """mechón que sigue el remolino de la coronilla y barre hacia su derecha; se para donde acaba el pelo"""
    p = hacia_(g, b); c = [(g, b)]
    for _ in range(n): p = uni(p + rumbo(p, sesgo) * math.radians(L / n)); q = polar(p); c.append(q); 
    fin = [k for k, (x, y) in enumerate(c) if k > 1 and y > float(curva(abs(lado180(x)), FIN)) + 7]; c = c[:fin[0] + 1] if fin else c
    if len(c) < 4: return
    t = np.linspace(0, 1, len(c)); hoja_pelo([craneo.punto(x, y, .004 + alto * math.sin(math.pi * min(1, .12 + .68 * u)) + sale * u**2.2) for (x, y), u in zip(c, t)], A([.25, .90, 1.1, 1.0, .72, .36, .02]) * r, .30, 7, 18)
# el pelo pegado al cráneo es una sola masa peinada: sus surcos salen del remolino y barren hacia su derecha
bulto_d = lambda g, b: .0170 * G(lado180(g), 82, 46) * paso(b, 12, 48) * (1 - paso(b, 78, 98))      # más volumen a su derecha, hacia donde barre
def masa(s, t):
    g = vuelta(s); x = np.abs(g); b = 3 + (curva(x, FIN) - 3) * A(t); r1, r2 = np.radians(g), np.radians(b); D = np.stack([-np.sin(r1) * np.sin(r2), -np.cos(r1) * np.sin(r2), np.cos(r2)], -1); c = D @ REMOLINO; d = np.arccos(np.clip(c, -1, 1))
    e1 = uni(np.cross(REMOLINO, A([1., 0, 0]))); e2 = np.cross(REMOLINO, e1); f = np.arctan2(D @ e2, D @ e1) + .75 * d; v = paso(d, .12, .60)
    surco = .0052 * np.abs(np.sin(f * 9 + .8 * np.sin(d * 3)))**.7 + .0018 * np.abs(np.sin(f * 15 + 1.3 + d))**.8; delante = paso(b, 6, 26) * (1 - paso(x, 48, 72)); return craneo.punto(g, b, .0095 + bulto_d(g, b) + surco * v * (1 - .75 * delante) - .0050 * delante + .0060 * np.sin(np.pi * np.clip(t, 0, 1)) - .0110 * paso(t, .86, 1.) * (1 - paso(x, 55, 75)))
O.lienzo(masa, 181, 60, .003, PELO, cerrado=True)
def rizo(f0, d0, r, sesgo, alto, larga=9, fin_=9):
    """mechón largo, del remolino al borde del pelo: solo asoma la punta"""
    e1 = uni(np.cross(REMOLINO, A([1., 0, 0]))); e2 = np.cross(REMOLINO, e1); p = uni(REMOLINO * math.cos(d0) + (e1 * math.cos(f0) + e2 * math.sin(f0)) * math.sin(d0)); c = [polar(p)]
    for _ in range(60):
        p = uni(p + rumbo(p, sesgo) * math.radians(4)); q = polar(p); c.append(q)
        if q[1] > float(curva(abs(lado180(q[0])), FIN)) + fin_: break
    x = abs(lado180(c[-1][0]))
    if x < 50 or len(c) < 6: return
    c = c[::max(1, len(c) // 9)] + [c[-1]]; t = np.linspace(0, 1, len(c)); hoja_pelo([craneo.punto(x, y, .0060 + float(bulto_d(x, y)) + alto * math.sin(math.pi * min(1, .10 + .62 * u)) - .0050 * u**3) for (x, y), u in zip(c, t)], A([.25, .85, 1.1, 1.1, 1.0, .78, .40, .02]) * r, .34, 7, 26)
for k in range(46): rizo(k * math.tau / 46 + rz.uniform(-.05, .05), rz.uniform(.12, .55), rz.uniform(.0120, .0165), rz.uniform(.18, .50), rz.uniform(.0085, .0125), fin_=rz.uniform(4, 13))
def fleco(g0, b0, pts, r, mat=PELO, alza=.0150): hoja_pelo([craneo.punto(g0 * .55 - 6, 7, .0090), craneo.punto(g0 * .85, b0 * .62, .0165), craneo.punto(g0, b0, alza + .0035)] + [c_(g_, z_, h_ + .0100 * float(paso(g_, 12, 52))) for g_, z_, h_ in pts], A([.30, .80, 1.05, 1.12, 1.05, .80, .42, .02]) * r, .28, 7, 30, 'head', mat=mat)
_fl = len(O.piezas)
# el flequillo: cortina cerrada que tapa los ojos, con las puntas a distinta altura y barrida hacia su derecha
for g0, b0, g3, z3, r, h, v in ((-50, 42, -60, 1.700, .0120, 0, 4), (-41, 37, -50, 1.704, .0140, .001, 9), (-32, 32, -39, 1.694, .0145, 0, 10), (-24, 29, -29, 1.699, .0140, .0020, 11), (-15, 27, -18, 1.688, .0145, 0, 12), (-7, 26, -9, 1.697, .0130, .0020, 9), (1, 26, 2, 1.685, .0145, 0, 12), (9, 26, 12, 1.694, .0140, .0020, 12), (18, 27, 23, 1.682, .0150, 0, 11), (27, 29, 34, 1.691, .0140, .0020, 12), (35, 33, 45, 1.680, .0145, 0, 9), (44, 38, 56, 1.688, .0130, .0015, 9)):
    fleco(g0, b0, ((g0 + (g3 - g0) * .50, 1.775, .0165 + h), (g0 + (g3 - g0) * .82, 1.738, .0160 + h), (g3, z3 + .014, .0135 + h), (g3 + v, z3, .0100 + h)), r)
# mechones que cruzan el flequillo en diagonal y lo rompen
for g0, b0, m1, m2, g3, z3, r, sa in ((-34, 26, -30, -22, -8, 1.690, .0100, .003), (-16, 22, -8, 4, 19, 1.689, .0105, .003), (2, 20, 14, 28, 44, 1.691, .0110, .004), (16, 22, 34, 50, 68, 1.700, .0120, .010), (28, 24, 50, 66, 84, 1.712, .0120, .020)):
    fleco(g0, b0, ((m1, 1.782, .0205), (m2, 1.745, .0205), (g3 - 6, z3 + .013, .0180 + sa * .5), (g3 + 3, z3, .0150 + sa)), r)
for g0, b0, g3, z3, r in ((-37, 34, -45, 1.686, .0060), (-12, 27, -13, 1.679, .0060), (6, 26, 9, 1.677, .0065), (22, 28, 30, 1.673, .0070), (40, 36, 52, 1.671, .0065)): fleco(g0, b0, ((g0 + (g3 - g0) * .50, 1.772, .0200), (g0 + (g3 - g0) * .82, 1.736, .0195), (g3, z3 + .014, .0155), (g3 + 9, z3, .0110)), r)
# el brillo azul de la lámina son las puntas del propio flequillo, a su derecha: nada va suelto delante de la cara
for p in O.piezas[_fl:]:
    V_ = A(p['V']); g_ = np.degrees(np.arctan2(-V_[:, 0], -(V_[:, 1] + .035))); z_ = zi(V_[:, 2])
    for k, f in enumerate(p['F']):
        g, z = g_[list(f)].mean(), z_[list(f)].mean()
        if p['M'][k] == PELO and 8 < g < 82 and z < 1.700 + .010 * min(1, (g - 8) / 30) + .0035 * math.sin(g * 1.9): p['M'][k] = AZUL
# las puntas que se levantan a su derecha: nacen pegadas al pelo y se despegan hacia fuera, como en la lámina
# van en matas de tres: una grande y dos menores que se abren, para que el contorno salga roto y no redondo
def mata(g, b, L, alza, r, abre=.55, n=3):
    p = hacia_(g, b); t0 = rumbo(p, 1.1); lado = np.cross(p, t0)
    for k in range(n):
        s_ = (0, 1, -1)[k]; e = (.84, .60, .48)[k]; t = uni(t0 + lado * s_ * abre); q = [polar(uni(p - rumbo(p, .9) * math.radians(x) + lado * s_ * .10 * (1 - x / 60))) for x in (48, 24)]; o = craneo.punto(*polar(uni(p + lado * s_ * .12)), .0135 + float(bulto_d(g, b)))
        hoja_pelo([craneo.punto(*q[0], .006 + float(bulto_d(*q[0]))), craneo.punto(*q[1], .0125 + float(bulto_d(*q[1]))), o, o + t * L * e * .50 + p * alza * e * .30, o + t * L * e * .92 + p * alza * e + ARRIBA * .012 * e], A([.35, 1.15, 1.30, .92, .02]) * r * (1, .80, .70)[k], .42, 7, 22)
for g, b, L, alza, r in ((60, 74, .096, .058, .0215), (84, 78, .070, .046, .0180), (72, 76, .070, .026, .0205), (100, 70, .056, .026, .0170), (62, 57, .072, .034, .0215), (84, 48, .062, .036, .0195), (44, 36, .074, .036, .0205), (74, 24, .066, .036, .0180), (14, 22, .060, .030, .0170), (118, 50, .044, .024, .0160), (-22, 14, .046, .016, .0130)): mata(g, b, L, alza, r)
for l in (1, -1):                                           # patillas y nuca cortas, pegadas
    for g0, z1, r in ((68, 1.672, .0085), (78, 1.664, .0085)) if l > 0 else ((68, 1.690, .0070),): hoja_pelo([craneo.punto(l * g0, 62, .010), craneo.punto(l * g0, 74, .016), cara.punto(l * (g0 + 2), 1.708, .011), cara.punto(l * (g0 + 3), z1, .005)], A([.6, 1., .75, .02]) * r, .36, 6, 14, 'head')
    for g0, z1, r in ((111, 1.644, .0125), (120, 1.632, .0140), (130, 1.626, .0150), (140, 1.615, .0150), (151, 1.621, .0155), (162, 1.609, .0155), (173, 1.616, .0155)): hoja_pelo([craneo.punto(l * g0, 62, .008), craneo.punto(l * g0, 80, .0165), craneo.punto(l * g0, 94, .0165), cuello.punto(l * g0, 1.640, .0120), cuello.punto(l * (g0 - 4), z1, .0040)], A([.5, 1.0, 1.1, .85, .02]) * r, .34, 6, 18, pesa_pelo)
hoja_pelo([craneo.punto(180, 62, .008), craneo.punto(180, 80, .0180), craneo.punto(180, 94, .0180), cuello.punto(180, 1.640, .0135), cuello.punto(177, 1.606, .0045)], A([.5, 1.0, 1.1, .85, .02]) * .0160, .34, 6, 18, pesa_pelo)

# ------------------------------------------------------------------ CAMISETA blanca, holgada y de cuello abierto
_o = C.V[(W[:, nombres.index('head')] > .5) & (np.abs(zi(C.V[:, 2]) - 1.690) < .030)]; _o = _o[_o[:, 0] > _o[:, 0].max() - .012]; _l = _o[_o[:, 2].argmin()]; O.torno([(.0004, -.0034), (.0030, -.0022), (.0034, 0.), (.0030, .0022), (.0004, .0034)], 10, [[1, 0, 0, _l[0] + .0012], [0, 1, 0, _l[1] - .0015], [0, 0, 1, _l[2] + .0045], [0, 0, 0, 1]], MECA, 'head')      # el pendiente de la oreja izquierda

O.grupo = 'camiseta'; O.parte = tronco_p; O.peso = 'cuerpo'
def liga(g, z):
    r = np.radians(g); return .0105 + .0060 * G(z, 1.108, .024) * (.35 + .65 * paso(np.cos(r), .2, .8)) - .0090 * paso(z, 1.095, 1.070) + .0082 * np.maximum(0, 1 - np.abs(np.sin(z * 26 + r * 1.35 + .5 * np.sin(r * 3)))**.55) * paso(z, 1.40, 1.30) * paso(z, 1.075, 1.10) * (.25 + .75 * (np.cos(r) > 0) * np.abs(np.cos(r))) + .0076 * np.maximum(0, 1 - np.abs(np.sin(z * 31 - r * 1.1 + 1.1))**.5) * (1 - paso(z, 1.16, 1.27)) * paso(z, 1.075, 1.095) * (.25 + .75 * (np.cos(r) > 0) * np.abs(np.cos(r))) + .0030 * np.sin(r * 4 + z * 38) * (1 - paso(z, 1.26, 1.40)) + .0026 * np.sin(z * 74 - r * 5) * (1 - paso(z, 1.12, 1.27)) + .0018 * np.sin(z * 40 + r * 9) * G(z, 1.30, .08)
cami = Forma(tronco_p, lambda g, z: torso_l.punto(g, z, liga(g, z + .020 * (1 - paso(z, 1.12, 1.22))) - .0055 * paso(z, 1.36, 1.46)), 1.00, 1.49, centro, na=240, nb=130); cuello_c = lambda g: 1.482 - .024 * G(lado180(g), 0, 34)
O.lienzo(lambda s, t: (lambda g: cami.punto(g, cuello_c(g) - (cuello_c(g) - 1.042) * A(t)))(vuelta(s)), 121, 72, .0024, CAMISA, cerrado=True)
gg = np.linspace(0, 360, 97); O.tubo(cami.punto(gg, cuello_c(gg), .0006), .0034, 6, CAMISA, tapas=False)

# ------------------------------------------------------------------ SUDADERA gris: capucha caída y dos delanteros largos, en pico
O.grupo = 'capucha'
# una sola pieza: sube desde el pico derecho por el pecho, rodea el cuello como capucha caída y baja hasta el pico izquierdo
KD = [(1.105, 47, .034, 8, .0), (1.170, 40, .024, 15, .0), (1.260, 31, .0170, 18, .0), (1.350, 25, .0170, 18, .001), (1.430, 21, .0160, 20, .004)]; KI = [(1.110, 17, .0170, 8, .0), (1.170, 19, .0165, 15, .0), (1.260, 20, .0165, 18, .0), (1.350, 20, .0170, 18, .001), (1.430, 19, .0160, 20, .004)]
def aro(k, z, h):
    """una fila de la prenda, `k` de 0 (borde del cuello) a 1 (borde de fuera); alturas y vuelo detrás de la garganta"""
    def frente(L, l): return [torso_l.punto(l * (g0 + an * k), z0 + (.075 * abs(k - .25) if i == 0 else 0) - (.028 * k if i == 4 else 0), h0 + (.0060 + bu) * math.sin(math.pi * min(1, .15 + .8 * k))) for i, (z0, g0, h0, an, bu) in enumerate(L)]
    def nuca(l):
        P = []
        for g, z1, h1 in zip((46, 72, 104, 140), z, h): g = l * g; P.append(torso_l.punto(g, z1, h1) if z1 < 1.475 else cuello.punto(g, z1, h1) if z1 > 1.525 else (lambda q: torso_l.punto(g, min(z1, 1.495), h1) * (1 - q) + cuello.punto(g, max(z1, 1.515), h1) * q)(float(paso(z1, 1.475, 1.525))))
        return P
    z1, h1 = z[4], h[4]; at = [torso_l.punto(180, z1, h1) if z1 < 1.475 else cuello.punto(180, z1, h1)]; P = A(frente(KD, 1) + nuca(1) + at + nuca(-1)[::-1] + frente(KI, -1)[::-1]); return lambda s: pasa(P, s)
capu = filas(aro(0., [1.500, 1.530, 1.536, 1.532, 1.528], [.0100, .0075, .0080, .0090, .0100]), aro(.2, [1.528, 1.584, 1.606, 1.612, 1.612], [.0190, .0180, .0200, .0240, .0270]), aro(.4, [1.532, 1.588, 1.612, 1.616, 1.612], [.0330, .0450, .0560, .0660, .0700]), aro(.6, [1.510, 1.552, 1.566, 1.556, 1.540], [.0430, .0620, .0800, .0960, .1010]), aro(.8, [1.484, 1.506, 1.500, 1.448, 1.396], [.0330, .0400, .0480, .0620, .0720]), aro(1., [1.466, 1.484, 1.474, 1.408, 1.344], [.0240, .0260, .0290, .0360, .0400]))
pesa_n = mezcla_pesos((1.44, {'spine_03': .85, 'clavicle_r': .075, 'clavicle_l': .075}), (1.52, {'spine_03': .72, 'neck_01': .28}), (1.60, {'spine_03': .42, 'neck_01': .58}))
pesa_c = lambda V: (lambda k: tronco_p.pesos(V) * (1 - k) + pesa_n(V) * k)(paso(zi(V[:, 2]), 1.32, 1.44)[:, None])
_piel = [k for k, f in enumerate(C.F) if W[list(f)][:, [i for i, n in enumerate(nombres) if n.startswith(('spine', 'neck', 'clavicle', 'upperarm', 'pelvis'))]].sum() > 1.5]; piel_t = BVHTree.FromPolygons([Vector(p) for p in C.V], [tuple(C.F[k]) for k in _piel])
def despega(R, d, veces=3):
    """aparta una malla R[fila, columna] de la piel hasta la distancia `d` de cada fila, y la alisa"""
    R = R.copy(); f_, c_n = R.shape[:2]
    for v_ in range(veces):
        for j in range(f_):
            for i in range(c_n):
                p, n, *_ = piel_t.find_nearest(Vector(R[j, i]))
                if p is None: continue
                e = float((Vector(R[j, i]) - p).dot(n)); dj = d[j, i] if np.ndim(d) == 2 else d[j]
                if e < dj: R[j, i] = R[j, i] + A(n) * (dj - e)
        if v_ < veces - 1:
            for _ in range(5): R[1:-1, 1:-1] = .4 * R[1:-1, 1:-1] + .15 * (R[:-2, 1:-1] + R[2:, 1:-1] + R[1:-1, :-2] + R[1:-1, 2:]); R[0, 1:-1] = .5 * R[0, 1:-1] + .25 * (R[0, :-2] + R[0, 2:]); R[-1, 1:-1] = .5 * R[-1, 1:-1] + .25 * (R[-1, :-2] + R[-1, 2:])
    return R
def hecha(fun, ns, nt, d, veces=3):
    """la misma tela, ya apartada de la piel; se puede pedir en cualquier punto"""
    S_, T_ = np.meshgrid(np.linspace(0, 1, ns), np.linspace(0, 1, nt)); R = despega(fun(S_, T_), d(S_, T_), veces)
    def f(s, t):
        s, t = np.broadcast_arrays(np.clip(A(s), 0, 1) * (ns - 1), np.clip(A(t), 0, 1) * (nt - 1)); i, j = np.minimum(s.astype(int), ns - 2), np.minimum(t.astype(int), nt - 2); u, v = (s - i)[..., None], (t - j)[..., None]; return (R[j, i] * (1 - u) + R[j, i + 1] * u) * (1 - v) + (R[j + 1, i] * (1 - u) + R[j + 1, i + 1] * u) * v
    return f
def _capa(s, t): r = np.radians(360 * A(s)); P = capu(s, t); f = uni(P * [1, 1, 0]); return P + f * (.0028 * np.sin(r * 9 + 5 * A(t)) * np.sin(np.pi * A(t)))[..., None]
capucha = hecha(_capa, 201, 36, lambda s, t: curva(t, [(0, .0125), (.12, .0190), (.35, .0275), (.75, .0265), (1, .0225)]) - .0060 * paso(np.abs(s - .5), .22, .10) * (1 - t))
O.lienzo(capucha, 141, 26, .0044, SUDADERA, pesa_c); u = np.linspace(0, 1, 201)
for t_ in (.0, 1.): O.tubo(capucha(u, np.full(201, t_)), .0030, 6, SUDADERA, pesa_c)
O.tubo(capucha(u, np.full(201, .10)) + uni(capucha(u, np.full(201, .10)) * [1, 1, 0]) * .0026, .0010, 4, SUDADERA, pesa_c)

# ------------------------------------------------------------------ ABRIGO largo: cuerpo abierto, solapas, mangas y faldón rasgado
O.grupo = 'abrigo'; O.peso = 'cuerpo'
borde = lambda z: curva(z, [(1.02, 52), (1.10, 49), (1.20, 44), (1.32, 40), (1.42, 39), (1.50, 42)])
def holgura(g, z): r = np.radians(g); at = .5 - .5 * np.cos(r); return .036 * np.clip(-np.sin(r), 0, 1)**1.4 * (1 - paso(z, 1.06, 1.33)) + curva(z, [(1.02, .030), (1.10, .025), (1.20, .022), (1.30, .020), (1.40, .018), (1.50, .014)]) + (1 - paso(z, 1.36, 1.47)) * (.0030 * np.sin(r * 5 + z * 30) * at + .0018 * np.sin(z * 46 - r * 6))
abr = Forma(tronco_p, lambda g, z: torso_l.punto(g, z, holgura(g, z)), 1.02, 1.495, centro, na=180, nb=90)
pesa_a = lambda V: (lambda k, W0: W0 * (1 - k) + np.eye(len(nombres))[nombres.index('pelvis')] * k)(paso(zi(V[:, 2]), 1.14, 1.045)[:, None], tronco_p.pesos(V))
def cuerpo_a(s, t): z = 1.488 - .440 * A(t); e = borde(z); return abr.punto(e + (360 - 2 * e) * A(s), z, 0.)
forrado(cuerpo_a, 111, 42, .0040, TELA, FORRO, eje_c, pesa_a)
O.lienzo(hecha(lambda s, t: yugo.punto(*(lambda g, r: (r * np.sin(g), r * np.cos(g)))(np.radians(50 + 52 * (1 - paso(t, 0, .5)) + (256 - 104 * (1 - paso(t, 0, .5))) * A(s)), 0.094 + (.130 - .110 * G(A(s), 0, .13) - .110 * G(A(s), 1, .13)) * A(t)), .0150 - .0030 * paso(t, .7, 1)), 71, 18, lambda s, t: .0150 - .0020 * t), 71, 18, .0030, TELA, {'spine_03': .75, 'clavicle_r': .125, 'clavicle_l': .125}, yugo.parte)
def solapa(l):
    def f(s, t): z = 1.440 - .213 * A(t); w = 20 * np.sin(np.pi * np.clip(.16 + .84 * (1 - A(t)), 0, 1) / 2)**.9 + .5; g = borde(z) - 1.5 + w * A(s); return abr.punto(l * g, z - .020 * A(s) * A(t), .0050 + .0040 * np.sin(np.pi * A(s)))
    return f
for l in (1, -1): f = solapa(l); O.lienzo(f if l > 0 else (lambda s, t, f=f: f(1 - A(s), t)), 13, 26, .0036, TELA, pesa_a); O.tubo(f(np.ones(26), np.linspace(0, 1, 26)), .0016, 5, MECA, pesa_a)
for l in (1, -1): f = lambda s, t, l=l: (lambda z, k: abr.punto(l * (borde(z) - 6.5 * k), z, -.0028 - .0016 * k))(1.33 - .232 * A(t), A(s) if l < 0 else 1 - A(s)); O.lienzo(f, 5, 30, .0026, FORRO, pesa_a)      # la vista del forro
for l in (1, -1): z = np.linspace(1.470, 1.050, 40); O.tubo(abr.punto(l * borde(z), z, .0006), .0030, 6, TELA, pesa_a)
z = np.linspace(1.46, 1.07, 24); O.tubo(abr.punto(np.full(24, 180.), z, .0022), .0010, 4, MECA, pesa_a)      # costuras de la espalda
for l in (1, -1): O.tubo(abr.punto(180 + l * np.linspace(56, 34, 24), np.linspace(1.40, 1.07, 24), .0022), .0010, 4, MECA, pesa_a)

def pesa_larga(V):
    z = zi(V[:, 2]); t = np.clip((1.05 - z) / .50, 0, 1); m = .86 * paso(t, .05, .75); d = paso(-V[:, 0], -.085, .085); b = paso(.60 - z, 0., .34) * .80; r = np.zeros((len(V), len(nombres))); r[:, nombres.index('pelvis')] = 1 - m
    for l, k in (('r', d), ('l', 1 - d)): r[:, nombres.index('thigh_' + l)] = m * k * (1 - b); r[:, nombres.index('calf_' + l)] = m * k * b
    return r
# el bajo: picos largos a los lados y rasgado por dentro, más corto atrás en el centro
NU = 46; us = np.sort(np.r_[0, 1, (np.arange(1, NU) + rz.uniform(-.44, .44, NU - 1)) / NU]); roto = np.where(np.arange(NU + 1) % 2 == 0, rz.uniform(-.012, .020, NU + 1), rz.uniform(.015, .125, NU + 1))
largo_f = lambda s: curva(s, [(0, .470), (.05, .485), (.13, .640), (.21, .600), (.30, .660), (.41, .560), (.5, .470), (.59, .575), (.70, .650), (.79, .610), (.88, .655), (.95, .520), (1, .490)])
bajo = lambda s: largo_f(s) - np.interp(s, us, roto)
def cola(s, t, h=0.):
    s, t = np.broadcast_arrays(A(s), A(t)); z = 1.080 - bajo(s) * t; g0 = 50 + 12 * t; g = g0 + (360 - 2 * g0) * s; P0 = abr.punto(g, np.maximum(z, 1.030), -.0040 + .0070 * paso(t, .03, .10)); n = cintura.normal(g); at = np.sin(np.radians(g) / 2)**2; lat = np.sin(np.radians(g))**2
    o = np.sin(s * 5 * math.tau + .6) + .35 * np.sin(s * 11 * math.tau + 1.2 + 2 * t); u = (1.080 - z) / .58; return P0 * [1, 1, 0] + zc(z)[..., None] * ARRIBA + n * (.006 * paso(t, 0, .25) + (.045 + .085 * at + (.150 + .085 * paso(np.sin(np.radians(g)), -.2, .8)) * lat) * u**1.20 + .021 * paso(t, 0, .7) * np.sign(o) * np.abs(o)**.85 + h)[..., None]
O.grupo = 'faldon'; O.peso = pesa_larga; forrado(cola, 201, 28, .0036, TELA, FORRO, eje_c)
for l in (0., 1.): O.tubo(cola(np.full(40, abs(l - .0015)), np.linspace(0, 1, 40), .0004), .0028, 6, TELA, pesa_larga)

# mangas largas, con pliegues en el codo y puño ribeteado en turquesa
O.grupo = 'manga_r'; O.parte = brazo_p; O.peso = 'cuerpo'; inicio = len(O.piezas)
manga_c = Cilindro(brazo_p, [(0, H['upperarm_r']), (1, H['lowerarm_r']), (2, H['hand_r'])], fuera_brazo, FRENTE, -.17, 1.99, tope=.13, suaviza=(12, .014), nb=130)
def alto_m(g, b): r = np.radians(g); k = G(b, 1.0, .30); return curva(b, [(-.17, .0020), (-.05, .0090), (.15, .0120), (.50, .0100), (.90, .0125), (1.10, .0140), (1.50, .0125), (1.80, .0145), (1.96, .0165)]) + k * (.0052 * np.abs(np.sin(b * 15 + 1.6 * np.sin(r + .5))) - .0015) + .0020 * np.sin(b * 21 + 2 * np.sin(r * 2)) * paso(b, .1, .3) * (1 - paso(b, 1.6, 1.8)) + .0014 * np.sin(r * 5 + b * 7)
O.lienzo(lambda s, t: manga_c.punto(A(s) * 360, -.17 + 2.10 * A(t), alto_m(A(s) * 360, -.17 + 2.10 * A(t))), 57, 90, .0036, TELA, cerrado=True)
g = np.linspace(0, 360, 49); mg = lambda g, b, h=0.: manga_c.punto(g, b, alto_m(A(g), A(b)) + h); O.tubo(mg(g, np.full(49, 1.925)), .0030, 6, TELA, tapas=False)
def cinta_m(pts, r, mat, h=.0024, n=40): p = pasa(np.c_[A(pts), np.zeros(len(pts))], np.linspace(0, 1, n)); O.tubo(mg(p[:, 0], p[:, 1], h), r, 5, mat, ry=.0014)
def quebrada(pts, r, mat, h=.0024):                         # línea de esquinas vivas
    for a, b in zip(pts[:-1], pts[1:]): t = np.linspace(0, 1, 9)[:, None]; q = A(a) * (1 - t) + A(b) * t; O.tubo(mg(q[:, 0], q[:, 1], h), r, 5, mat, ry=.0016)
quebrada([(-200, 1.880), (-32, 1.880), (8, 1.735), (34, 1.835), (58, 1.700), (84, 1.880), (160, 1.880)], .0026, FILO); quebrada([(-14, 1.880), (12, 1.785), (36, 1.880), (58, 1.770), (74, 1.880)], .0016, FILO); quebrada([(-200, 1.900), (160, 1.900)], .0011, FILO)
O.espejo(inicio)

# ------------------------------------------------------------------ HOMBRERA de escamas de dragón, solo en su hombro izquierdo
O.grupo = 'hombrera_r'; inicio = len(O.piezas); pesa_h = {'clavicle_r': .50, 'upperarm_r': .38, 'spine_03': .12}
# calcada de la lámina: los píxeles caen sobre el hombro posado y de ahí pasan a la cúpula del hombro. El lado de atrás, que no se ve, es el reflejo del de delante
import calco_lamina as cl
L = cl.Lamina(os.path.join(RAIZ, 'recursos', 'laminas', 'ren.json'), H, {b.name: b.parent.name if b.parent else None for b in rig.data.bones}); L.prepara(C.V, C.F, W, nombres, .028)
_ar = L.arbol(A([n.startswith(('upperarm', 'clavicle', 'spine_03', 'lowerarm')) and not n.endswith('_r') for n in nombres])[C.manda])
hom = Esfera(C.parte('upperarm', 'clavicle', 'spine_03', lado='r'), H['upperarm_r'], fuera_brazo + ARRIBA * .55, FRENTE, .085, .260, tope=.24, suaviza=.016)
def px(pts, campo=None): return cl.en_campo(campo or hom, L.al_cuerpo(pts, _ar) * [-1, 1, 1])
def con_brillo(desde, valor):
    """claro y sombra pintados: `valor`(V) de -1, hondo, a 1, luz"""
    for p in O.piezas[desde:]: p.setdefault('at', {})['brillo'] = np.asarray(valor(A(p['V'])), float)
def lado_atras(P, cresta, k=.92): return [(cresta[0] - (x - cresta[0]) * k, y) for x, y in P[::-1]]
def lama(alto_, bajo_, h0, vuela, punta, pesos, ns=71, nt=14):
    """lámina curva entre dos trazos de la lámina, de delante a la cresta; sigue por detrás en espejo. La cresta sale en punta"""
    U, E = px(alto_), px(bajo_); cu_, ce_ = U[-1], E[-1]; U, E = [np.concatenate([Q[:-1], [c], A(lado_atras([tuple(q) for q in Q[:-1]], c))]) for Q, c in ((U, cu_), (E, ce_))]
    def tira_(Q, s): x = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]; x /= x[-1]; return np.stack([np.interp(s, x, Q[:, i]) for i in (0, 1)], -1)
    fino = np.linspace(0, 1, 200); U, E = [np.stack([_suave(tira_(Q, fino)[:, i]) for i in (0, 1)], -1) for Q in (U, E)]
    def f(s, t, h=0.):
        s, t = np.broadcast_arrays(A(s), A(t)); i = np.clip(s, 0, 1) * 199; g = lambda Q: np.stack([np.interp(i, np.arange(200), Q[:, k]) for k in (0, 1)], -1); q = g(U) * (1 - t[..., None]) + g(E) * t[..., None]; pu = np.maximum(0, 1 - np.abs(s - .5) / .17)**1.5
        return hom.punto(q[..., 0], q[..., 1], h0 + .0075 * np.sin(np.pi * np.clip(t * .85, 0, 1)) + vuela * t**2 + punta * pu * t**2.2 + h)
    n = len(O.piezas); O.lienzo(f, ns, nt, .0050, ESCAMA, pesos); k = ns * nt; tt = np.tile(np.repeat(np.linspace(0, 1, nt), ns), 2); ss = np.tile(np.tile(np.linspace(0, 1, ns), nt), 2); O.piezas[n].setdefault('at', {})['brillo'] = np.clip(-1.15 + 1.75 * tt**.8 + .55 * np.exp(-((ss - .16) / .07)**2) * np.sin(np.pi * tt), -1, 1)
    u = np.linspace(0, 1, ns); O.tubo(f(u, np.full(ns, .985), .0014), .0021, 6, FILO, pesos, ry=.0016); O.tubo(f(u, np.full(ns, .80), .0026), .0008, 5, FILO, pesos); return f
def _suave(y, v=7): k = np.ones(v) / v; return np.r_[y[:v], np.convolve(y, k, 'same')[v:-v], y[-v:]]
br_, ho_ = {'upperarm_r': 1.}, {'upperarm_r': .80, 'clavicle_r': .20}
lama([(684, 448), (680, 425), (684, 398), (700, 378), (716, 371), (736, 372)], [(695, 451), (698, 433), (703, 419), (714, 410), (728, 409), (742, 411)], .0145, .007, .013, br_)
lama([(666, 420), (661, 396), (667, 372), (681, 355), (699, 346), (722, 342)], [(681, 421), (683, 403), (688, 392), (697, 384), (708, 377), (724, 374), (738, 377)], .0175, .008, .015, br_)
lama([(648, 402), (643, 380), (651, 350), (669, 326), (690, 314), (714, 312)], [(665, 402), (664, 383), (669, 370), (677, 361), (690, 352), (705, 347), (720, 345)], .0205, .009, .013, ho_)
def chapa(pts, h, alto_, pesos, valor=None, campo=None, atras=(), crudo=(), abomba=0., filo_=.0019, **k):
    """placa calcada; `atras`: puntos que siguen por detrás, ya en coordenadas del campo"""
    c = campo or hom; P = np.concatenate([px(pts, c)] + ([A(atras)] if len(atras) else [])); n = len(O.piezas); O.placa(c, P, h, alto_, mat=ESCAMA, bisel=.0026, redondo=.0022, celda=.0075, abomba=abomba, pesos=pesos, **k); m = len(O.piezas)
    if valor: con_brillo(n, valor)
    q = np.concatenate([P, P[:1]]); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; u = np.linspace(0, d[-1], int(len(q) * 7)); O.tubo(c.punto(np.interp(u, d, q[:, 0]), np.interp(u, d, q[:, 1]), h + alto_ * .80), filo_, 5, FILO, pesos, tapas=False); return P
# la placa de arriba, con el gancho abierto por delante, y su otra mitad por la espalda
frente_ = [(634, 292), (621, 296), (607, 306), (598, 321), (601, 337), (613, 332), (625, 322), (636, 324), (641, 335), (640, 352), (645, 366), (656, 344), (672, 328), (692, 319), (714, 316)]
Pf = px(frente_); cre = Pf[-1]; tras = [(cre[0] - (x - cre[0]) * .66, y) for x, y in Pf[[14, 13, 12, 11, 10, 8, 5, 3, 2, 1, 0]][1:]]
manchas = lambda V: np.clip(-.15 + .95 * np.sin(V[:, 1] * 62 + V[:, 2] * 38 + .8) * np.sin(V[:, 0] * 47 - V[:, 2] * 25), -.9, .9)
chapa(frente_, .0270, .0060, pesa_h, manchas, atras=tras)
def cuerno(base, va, r, mat=ESCAMA, pesos=pesa_h, curva_=(0, 0, 0), n=9):
    """púa curva, ancha en la raíz"""
    base, va = A(base), A(va); q = pasa([base - va * .12, base + va * .30 + A(curva_) * .5, base + va * .70 + A(curva_) * .8, base + va], np.linspace(0, 1, 14)); O.tubo(q, A([1., .92, .60, .28, .02]) * r, n, mat, pesos, ry=A([.62, .56, .38, .18, .01]) * r)
p = hom.punto(cre[0], cre[1], .0290); s_ = uni(hom.punto(cre[0], cre[1], .06) - p); cuerno(p - s_ * .004 + ARRIBA * .002, s_ * .034 + ARRIBA * .004, .0150, curva_=(0, 0, .006)); cuerno(p + ARRIBA * .004, s_ * .035 + ARRIBA * .005, .0045, FILO, curva_=(0, 0, .007))
# la garra que baja por el pecho, los colgantes festoneados, el rizo y la púa larga
pesa_f = {'upperarm_r': .30, 'clavicle_r': .40, 'spine_03': .30}
chapa([(605, 359), (625, 361), (637, 353), (643, 364), (643, 384), (640, 398), (625, 398), (607, 402), (592, 410), (577, 422), (584, 398), (597, 372)], .0190, .0070, pesa_f, lambda V: np.clip(-.35 + 1.1 * np.sin(V[:, 0] * 95 + V[:, 2] * 70), -.9, .9))
chapa([(640, 403), (664, 402), (667, 412), (681, 419), (679, 424), (666, 423), (660, 438), (653, 426), (637, 412)], .0230, .0050, br_, lambda V: np.full(len(V), -.55))
def rizo_m(pts, r, h=.0235):
    q = pasa(np.c_[px(pts), np.zeros(len(pts))], np.linspace(0, 1, 34)); w = A([.45, .9, 1.05, 1., .85, .6]); w = np.interp(np.linspace(0, 1, 34), np.linspace(0, 1, 6), w) * r; n = len(O.piezas); O.tubo(hom.punto(q[:, 0], q[:, 1], h), w, 8, ESCAMA, br_, ry=w * .6); con_brillo(n, lambda V: np.full(len(V), .15)); O.tubo(hom.punto(q[:, 0], q[:, 1], h + r * .55), w * .36, 5, FILO, br_)
rizo_m([(702, 416), (712, 424), (722, 437), (728, 452), (725, 464), (713, 469)], .0050); rizo_m([(678, 440), (681, 450), (692, 450), (696, 438), (703, 428)], .0036)
q = L.al_cuerpo([(726, 474), (740, 484), (753, 492), (767, 500)], _ar) * [-1, 1, 1]; nq = [uni(x - (H['upperarm_r'] + (H['lowerarm_r'] - H['upperarm_r']) * float(np.clip((x - H['upperarm_r']) @ (H['lowerarm_r'] - H['upperarm_r']) / ((H['lowerarm_r'] - H['upperarm_r']) @ (H['lowerarm_r'] - H['upperarm_r'])), 0, 1)))) for x in q]; q = A([x + v * h for x, v, h in zip(q, nq, (.018, .022, .027, .036))]); q = pasa(q, np.linspace(0, 1, 16)); w = A(curva(np.linspace(0, 1, 16), [(0, .0035), (.18, .0095), (.55, .0072), (1., .0004)])); n = len(O.piezas); O.tubo(q, w, 9, ESCAMA, br_, ry=w * .5); con_brillo(n, lambda V: np.full(len(V), .85)); O.tubo(q + A(nq[1]) * .0036, w * .22, 5, FILO, br_)
# correa del brazo y garra del codo
def banda(b, an, h, mat): O.lienzo(lambda s, t: mg(A(s) * 360, b + an * (A(t) - .5), h + .0012 * np.sin(np.pi * A(t))), 49, 5, .0034, mat, 'cuerpo', cerrado=True)
banda(.800, .105, .0045, CORREA); O.placa(manga_c, [(62, .757), (80, .757), (80, .843), (62, .843)], .0270, .0030, mat=MECA, bisel=.0010, redondo=.003, celda=.007, pesos={'upperarm_r': 1.})
solo_izquierda(inicio)

# ------------------------------------------------------------------ CORREAS del pecho: sujetan la hombrera; cuero pardo y hebillas
O.grupo = 'correas_r'; O.parte = tronco_p; inicio = len(O.piezas)
def correa(pts, an, h, mat, n=40, pesos='cuerpo'):
    q = pasa(np.c_[A(pts), np.zeros(len(pts))], np.linspace(0, 1, n)); d = np.gradient(q[:, :2] * [.0026, 1], axis=0); d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9); no_ = np.stack([-d[:, 1] / .0026, d[:, 0]], 1); f = lambda s, t: (lambda i, k: abr_o(np.interp(i, np.arange(n), q[:, 0]) + np.interp(i, np.arange(n), no_[:, 0]) * k, np.interp(i, np.arange(n), q[:, 1]) + np.interp(i, np.arange(n), no_[:, 1]) * k, h + .0012 * (1 - (2 * A(t) - 1)**2)))(A(s) * (n - 1), an * (A(t) - .5))
    O.lienzo(f, n, 5, .0032, mat, pesos); return f
abr_o = lambda g, z, h: abr.punto(g, np.clip(z, 1.03, 1.494), h)
_at = L.arbol(A([n.startswith(('spine', 'clavicle')) and not n.endswith('_r') for n in nombres])[C.manda]); px_t = lambda P: cl.en_campo(abr, L.al_cuerpo(P, _at) * [-1, 1, 1])      # calcada: la correa ancha baja en diagonal y se pierde bajo el brazo
_q = px_t([(586, 474), (603, 492), (625, 514), (650, 535)]); print('CORREA', _q.round(3).tolist()); f = correa([tuple(q) for q in _q] + [(_q[-1][0] + 26, _q[-1][1] - .010), (134, _q[-1][1] + .030), (150, 1.37), (156, 1.47)], .042, .0100, CORREA); [O.tubo(f(np.linspace(0, 1, 40), np.full(40, k)) , .0008, 4, MECA) for k in (.14, .86)]
for u in np.linspace(.04, .34, 6): p = f(u, .5); O.tubo([p, p + uni(p * [1, 1, 0]) * .0030], [.0026, .0016], 7, MECA)
for a_, b_ in (((43, 1.418), (63, 1.366)), ((65, 1.398), (45, 1.340)), ((42, 1.388), (57, 1.348))): correa([a_, A(a_) * .5 + A(b_) * .5, b_], .0115, .0150, CUERO, 16)
for g0, z0 in ((45.5, 1.411), (60.5, 1.373), (62.5, 1.391), (47.5, 1.346), (44.5, 1.381), (54.5, 1.379)): p = abr.punto(g0, z0, .0165); O.tubo([p, p + uni(p * [1, 1, 0]) * .0040], [.0034, .0018], 8, CAMISA)      # remaches claros de las correas
O.placa(abr, [(48, 1.330), (53, 1.345), (58, 1.330), (53, 1.312)], .0130, .0045, mat=ESCAMA, bisel=.0016, redondo=.001, celda=.007); O.tubo([abr.punto(53, 1.329, .0175), abr.punto(53, 1.329, .0205)], [.0042, .0020], 8, FILO)
solo_izquierda(inicio)

# ------------------------------------------------------------------ PANTALÓN ceñido, CINTURÓN labrado y cadena
O.grupo = 'pantalon'; O.parte = tronco_p; O.peso = 'cuerpo'
cad_c = Cilindro(C.parte('spine', 'pelvis', 'thigh'), eje_v(.86, 1.10, lambda z: .012), FRENTE, FUERA, .90, 1.08, tope=.30, suaviza=(8, .012), planos=(0, 0, 1), na=144, nb=40)
O.lienzo(lambda s, t: cad_c.punto(vuelta(s), 1.062 - .135 * A(t), .0060 + .0008 * np.sin(np.radians(vuelta(s)) * 6 + 20 * A(t))), 81, 14, .0030, PANTALON, cerrado=True)
O.grupo = 'pernera_r'; O.parte = pierna_p; inicio = len(O.piezas)
pata = Cilindro(pierna_p, [(-1, H['thigh_r']), (0, H['calf_r']), (1, H['foot_r'])], FUERA, FRENTE, -1.06, 1.0, tope=.17, suaviza=(10, .016))
def alto_pt(g, b): r = np.radians(g); return curva(b, [(-1.06, .0055), (-.6, .0062), (-.2, .0070), (0., .0078), (.30, .0072), (.70, .0088), (.93, .0105), (1.0, .0085)]) + .0022 * np.abs(np.sin(b * 34 + 1.2 * np.sin(2 * r))) * G(b, .90, .11) + .0018 * np.sin(b * 30 + 1.8 * np.sin(r)) * G(b, 0., .16) + .0016 * np.sin(b * 22 + 2 * np.sin(r + .8)) * G(b, -.86, .16)
O.lienzo(lambda s, t: pata.punto(A(s) * 360, -1.05 + 2.01 * A(t), alto_pt(A(s) * 360, -1.05 + 2.01 * A(t))), 57, 96, .0026, PANTALON, cerrado=True)
O.tubo(pata.punto(np.full(60, 0.), np.linspace(-1.0, .92, 60), alto_pt(0., np.linspace(-1., .92, 60)) + .0014), .0009, 4, PANTALON); O.espejo(inicio); inicio = len(O.piezas)
for k in range(6): b = np.linspace(-.72 + .02 * k, -.34 + .03 * k, 16); O.tubo(pata.punto(np.linspace(46 + 5 * k, 24 + 11 * k, 16), b, alto_pt(40., b) + .0012), .0009, 4, MECA)      # costuras en abanico del muslo izquierdo
solo_izquierda(inicio)
O.grupo = 'cinturon'; O.parte = tronco_p; O.peso = {'pelvis': .75, 'spine_01': .25}; ci = lambda g, z, h: cad_c.punto(g, z - .022, h)
O.lienzo(lambda s, t: ci(vuelta(s), 1.074 - .036 * A(t), .0125), 81, 5, .0042, CUERO, cerrado=True)
O.lienzo(lambda s, t: ci(vuelta(s), 1.040 - .014 * np.sin(np.radians(vuelta(s) - 60)) - .018 * A(t), .0140), 81, 4, .0034, CUERO, cerrado=True)
gg = np.linspace(-180, 180, 97)
for z0 in (1.073, 1.039): O.tubo(ci(gg, np.full(97, z0), .0150), .0012, 5, MECA, tapas=False)
for g0 in np.r_[np.arange(16, 100, 9.), np.arange(-62, -180, -9.), np.arange(100, 181, 9.)]: p = ci(g0, 1.056, .0150); O.tubo([p, p + uni(p * [1, 1, 0]) * .0032], [.0036, .0020], 8, MECA)
def flor(g0, z0, r, h=.0150):
    """roseta turquesa: rombo, cuatro hojas y perla"""
    kg = 300 / 1.; O.placa(cad_c, [(g0 - r * kg, z0 - .022), (g0, z0 - .022 + r * .95), (g0 + r * kg, z0 - .022), (g0, z0 - .022 - r * .95)], h, .0042, mat=ESCAMA, bisel=.0018, redondo=.0008, celda=.006); p = ci(g0, z0, h + .0042); f = uni(p * [1, 1, 0]); O.tubo([p, p + f * .0022, p + f * .0042], [r * .34, r * .30, r * .12], 9, FILO)
    for a0 in (45, 135, 225, 315): c = (math.cos(math.radians(a0)), math.sin(math.radians(a0))); q = lambda k: ci(g0 + c[0] * r * kg * k, z0 + c[1] * r * k, h + .0030); O.tubo([q(.18), q(.55), q(.98)], [.0008, r * .20, .0004], 6, FILO)
for g0, z0, r in ((24, 1.058, .0105), (14, 1.057, .0125), (3, 1.055, .0145), (-9, 1.053, .0165), (-21.5, 1.051, .0175), (-34, 1.049, .0160), (-45, 1.048, .0135), (-55, 1.048, .0110)): flor(g0, z0, r)
for g0 in (8.5, -3, -15, -28, -40): p = ci(g0, 1.034, .0165); O.tubo([p + ARRIBA * .006, p, p - ARRIBA * .010], [.0008, .0040, .0004], 7, ESCAMA)
def cadena(pts, n, pesos):
    q = A([ci(g, max(z, .93), h) * [1, 1, 0] + ARRIBA * float(zc(z)) for g, z, h in pts]); q = pasa(q, np.linspace(0, 1, 200)); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; q = np.stack([np.interp(np.linspace(0, d[-1], n + 1), d, q[:, i]) for i in range(3)], 1)
    for i in range(n): m, d = (q[i] + q[i + 1]) / 2, uni(q[i + 1] - q[i]); u = uni(np.cross(d, ARRIBA + A([.1, .2, 0]))); w = np.cross(d, u); u = u if i % 2 else w; t = np.linspace(0, math.tau, 9); L = np.linalg.norm(q[i + 1] - q[i]) * .74; O.tubo(m + d * (np.cos(t) * L)[:, None] + u * (np.sin(t) * .0040)[:, None], .0013, 4, ESCAMA, pesos, tapas=False)
pc = {'pelvis': .62, 'thigh_l': .38}
cadena([(-20, 1.030, .020), (-25, .990, .024), (-38, .972, .026), (-52, .980, .026), (-64, 1.028, .022)], 24, pc); cadena([(-24, 1.000, .024), (-28, .930, .030), (-38, .870, .034), (-50, .842, .034), (-60, .872, .032), (-66, .960, .028), (-68, 1.030, .022)], 40, {'pelvis': .45, 'thigh_l': .55}); p = ci(-25, .990, .027); O.tubo([p + ARRIBA * .010, p, p - ARRIBA * .012], [.001, .0062, .001], 8, FILO, pc)

# ------------------------------------------------------------------ ZAPATOS de vestir, lisos y de puntera fina
O.grupo = 'bota_r'; O.parte = pierna_p; O.peso = 'cuerpo'; inicio = len(O.piezas)
def cana(s, t): g = A(s) * 360; b = .84 + .20 * A(t); return pata.punto(g, np.minimum(b, .985), curva(b, [(.84, .0050), (.93, .0062), (1.04, .0030)])) - ARRIBA * (np.maximum(b - .985, 0) * .45)[..., None]
O.lienzo(cana, 45, 14, .0034, CUERO, cerrado=True)
def zapato(g, b):
    """zapato de vestir: empeine bajo, puntera redonda y talón recto"""
    k = np.clip(b, .075, .90); en = lambda x: np.interp(x, [0, .25, .5, .75, 1], [H['foot_r'][0]] + [xpie(ytalon + largo * v) for v in (.25, .5, .75, 1)]); d = pie.punto(g, k, .0065) - np.stack([en(k), ytalon + largo * k, np.full(g.shape, .030)], -1)
    techo = curva(b, [(-.06, .066), (.10, .086), (.34, .076), (.52, .052), (.70, .034), (.88, .026), (1.0, .019), (1.09, .004)]); ancho = np.where(b < .075, np.sqrt(np.clip(1 - ((.075 - b) / .125)**2, 0, 1)), np.where(b < .80, curva(b, [(.075, .96), (.60, .98), (.80, .94)]), .94 * np.sqrt(np.clip(1 - ((b - .80) / .292)**2.4, 0, 1))))
    d[..., 0] *= ancho; d[..., 2] = np.where(d[..., 2] > 0, d[..., 2] * np.minimum(1, techo / np.maximum(d[..., 2].max(-1, keepdims=True), .004)), d[..., 2]); Q = np.stack([en(b), ytalon + largo * b, np.full(g.shape, .030)], -1) + d; Q[..., 2] = np.maximum(Q[..., 2], .010); return Q
zap = Forma(pie_p, zapato, .02, 1.06, lambda b: np.stack([np.full(b.shape, H['ball_r'][0]), ytalon + largo * b, np.full(b.shape, .022)], -1))
O.parte = pie_p; O.lienzo(lambda s, t: zapato(s * -360, -.045 + 1.133 * t), 45, 40, .003, CUERO, cerrado=True); O.peso = 'foot_r'
def planta(b0, b1, z0, z1):
    """suela o tacón: el contorno del zapato entre dos cortes, macizo"""
    L_ = []
    for l, orden in ((1, 1), (-1, -1)):
        t = np.linspace(b0, b1, 20)[::orden]; B = zapato(*np.meshgrid(np.linspace(.05, .95, 61) * -360, t)); L_ += [B[j, (B[j, :, 0] * l).argmin()][:2] for j in range(20)]
    L_ = A(L_); m_ = L_.mean(0); n = len(L_); V = np.concatenate([np.c_[m_ + (L_ - m_) * q, np.full(n, z)] for q, z in ((.985, z0), (1.02, z0 + .003), (1.02, z1 - .002), (1.0, z1))]); F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(3) for i in range(n)] + [tuple(range(n))[::-1], tuple(3 * n + i for i in range(n))]; O.pon(V, F if area(L_) > 0 else [f[::-1] for f in F], CUERO)
planta(-.044, 1.085, .006, .016); planta(-.044, .27, .0, .0085)
for b_, r_ in ((.60, .0011), (.64, .0008)): O.tubo(zap.punto(np.linspace(-66, 66, 17), b_ - .06 * np.abs(np.linspace(-1, 1, 17))**2, .0010), r_, 5, CUERO)
O.espejo(inicio)

# ------------------------------------------------------------------ DAGA
K = Obra(C); K.grupo = 'katana'; K.peso = 'hand_r'; K.parte = brazo_p
def daga(L=.46):
    """acero oscuro de un filo, con el canto violeta. Origen en el puño; la hoja sube por +Z y el filo mira a -Y"""
    ov = lambda z, rx, ry, n=12, y=0.: np.stack([rx * np.cos(np.arange(n) / n * math.tau), y + ry * np.sin(np.arange(n) / n * math.tau), np.full(n, z)], 1)
    def lof(an, mat, tapas=True): n = len(an[0]); m = len(an); K.pon(np.concatenate(an), [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(m - 1) for i in range(n)] + ([tuple(range(n))[::-1], tuple((m - 1) * n + i for i in range(n))] if tapas else []), mat)
    lof([ov(z, .0120 + .0012 * math.sin(z * 210), .0158 + .0012 * math.sin(z * 210) + .002 * math.cos(z * 30)) for z in np.linspace(-.072, .058, 27)], CUERO); lof([ov(-.090, .006, .008), ov(-.086, .0125, .0165), ov(-.074, .0135, .0180), ov(-.070, .0115, .0155)], MECA)
    lof([ov(.056, .010, .020), ov(.060, .0125, .036), ov(.068, .0125, .038), ov(.073, .009, .024)], MECA); G0 = .070; N, ani = 34, []
    for i in range(N + 1):
        s = i / N; z = G0 + s * L; w = .0205 * (1 - .10 * s) * (1 + .16 * math.sin(math.pi * min(1, s * 1.15))); gr = .0042 * (1 - .4 * s); c = .030 * s * s; pu = max(0., (s - .74) / .26); lomo, filo = c + w * (1 - pu**1.6 * .9), c - w * (1 - pu**2.6 * 1.15); gr *= 1 - .85 * pu; m1, m2 = filo + (lomo - filo) * .60, filo + (lomo - filo) * .30; ani.append(A([(0, lomo, z), (-gr, m1, z), (-gr * .7, m2, z), (0, filo, z), (gr * .7, m2, z), (gr, m1, z)]))
    F, MM = [], []
    for j in range(N):
        for i in range(6): F.append((j * 6 + i, j * 6 + (i + 1) % 6, (j + 1) * 6 + (i + 1) % 6, (j + 1) * 6 + i)); MM.append(PINTURA if i in (2, 3) else MECA)
    F += [tuple(range(6))[::-1], tuple(N * 6 + i for i in range(6))]; MM += [MECA, PINTURA]; K.pon(np.concatenate(ani), F, MM)
daga()


# ------------------------------------------------------------------ CUERPO
_cab = C.V[W[:, nombres.index('head')] > .5]; _zm = float(list(rig['rostro'])[1]); _b = _cab[(np.abs(_cab[:, 2] - _zm - .004) < .006) & (np.abs(_cab[:, 0]) < .012)]; _yb, _ye = float(_b[:, 1].min()), float(_o[:, 1].mean()); _ze = float(_l[2])      # barbilla y lóbulo
mandibula = [(_yb + (_ye - _yb) * u, _zm + (_ze - _zm) * v) for u, v in ((0, 0), (.5, .16), (.95, .55), (1.12, .92), (1.8, 1.05), (2.5, 1.05))]; print('MANDIBULA', np.round(mandibula, 4).tolist())
viste_cuerpo(lambda z, g, de: de('hand', 'index', 'middle', 'ring', 'pinky', 'thumb', 'ik_hand') | de('spine', 'clavicle', 'neck') & (z > 1.36) & (np.abs(g) < 46 + 60 * np.clip((z - 1.40) / .03, 0, 1)) | de('lowerarm') & (z < 1.19), traje=PANTALON, nariz=1.05, menton=1.5, quijada=.31, labios=1., quijada_=mandibula, sombra=1.1)
