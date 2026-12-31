"""Ren con la lámina de la espada Derkinig (salida/fichas/ren_derkinig-lamina.png): pelo blanco en punta, chaqueta corta azul y negra, arnés, botas y mandoble de dragón.

Cuerpo propio, a las medidas de la lámina: sh taller.sh personaje mercenario --sexo hombre --musculo .74 --peso .40 --medidas recursos/laminas/ren_derkinig.json
Los trazos «px» son píxeles de la lámina (1024 x 1536): pasan al cuerpo con calco_lamina. La espalda y el perfil salen de sus dos vistas pequeñas.
Aquí «tela» es el azul de la chaqueta, «carmin» su paño negro, «cinta» la camiseta de cuello alto, «mimbre» el pantalón, «pintura» los ribetes de plata, «cuero» botas, guantes y correas,
«mecanismo» hebillas y chapas, «placa» el rojo oscuro de la espada, «acero» su negro, «cuerda» sus facetas violeta y «porcelana» el filo de oro.
"""
import json
from armadura_heroes import *
import calco_lamina as cl
from mathutils.bvhtree import BVHTree
from mathutils.geometry import delaunay_2d_cdt
AZUL, NEGRO, CAMISA, PANTALON, VIVO, CHAPA, GRANATE, FACETA = TELA, CARMIN, CINTA, MIMBRE, PINTURA, MECA, PLACA, CUERDA
if a.color == '1fe9d8': a.color = 'e0141c'                  # la luz de las grietas
rz = np.random.default_rng(5)
L = cl.Lamina(os.path.join(RAIZ, 'recursos', 'laminas', 'ren_derkinig.json'), H, {b.name: b.parent.name if b.parent else None for b in rig.data.bones})
def solo_izquierda(desde):
    """lo hecho en el lado derecho pasa al izquierdo, sin copia"""
    n = len(O.piezas); O.espejo(desde); del O.piezas[desde:n]
def quiebra(pts, paso_=.12):
    """línea de esquinas vivas: puntos de sobra en cada tramo, sin redondear"""
    r = []
    for p, q in zip(pts[:-1], pts[1:]): n = 7; r += [A(p) * (1 - k / n) + A(q) * k / n for k in range(n)]
    return A(r + [A(pts[-1])])
def vivo(c, pts, ancho=.0060, h=.0012, mat=VIVO, pesos='cuerpo', grueso=.0018, alto=None, curvo=False):
    """ribete plano con esquinas vivas sobre un campo. `alto(a, b)`: relieve de la tela de debajo; `ancho`: uno o varios, en metros"""
    q = pasa(np.c_[A(pts), np.zeros(len(pts))], np.linspace(0, 1, 40))[:, :2] if curvo else quiebra(pts); e = A(c.escala(A(pts).mean(0))); ee = A([c.escala(x) for x in q]).reshape(-1, 2); m = q * e; d = uni(np.diff(m, axis=0)); d0, d1 = np.r_[d[:1], d], np.r_[d, d[-1:]]; no = lambda v: np.stack([-v[:, 1], v[:, 0]], 1); bi = uni(no(d0) + no(d1)); bi = bi / np.maximum(np.sum(bi * no(d0), 1, keepdims=True), .45); w = np.interp(np.linspace(0, 1, len(q)), np.linspace(0, 1, np.size(ancho)), np.atleast_1d(ancho)); n = len(q)
    def f(s, t): i = np.rint(A(t) * (n - 1)).astype(int); r = q[i] + bi[i] * (w[i] * (A(s) - .5))[..., None] / ee[i]; return c.punto(r[..., 0], r[..., 1], h + (alto(r[..., 0], r[..., 1]) if alto else 0))
    return O.lienzo(f, 3, n, grueso, mat, pesos, c.parte)
def dobla(a_, b_, lista, ka):
    """pliegues de canto vivo: cada uno es una línea (a0, b0, a1, b1, ancho, alto) en grados y avance; ka lleva los grados a la medida de b"""
    r = np.zeros(np.broadcast(a_, b_).shape)
    for a0, b0, a1, b1, w, h in lista:
        x, y = lado180(A(a_) - a0) * ka, A(b_) - b0; dx, dy = lado180(a1 - a0) * ka, b1 - b0; l2 = dx * dx + dy * dy; u = np.clip((x * dx + y * dy) / l2, 0, 1); d = np.hypot(x - u * dx, y - u * dy); r = np.maximum(r, h * np.sin(np.pi * np.clip(.08 + .84 * u, 0, 1)) * np.maximum(0, 1 - d / w))
    return r

def zonas(p, ns, nt, color):
    """color por casilla en una tela de `lienzo`: así un paño y otro no se pisan. `color(columna, fila)`, de 0 a 1"""
    i, j = np.meshgrid((np.arange(ns - 1) + .5) / (ns - 1), (np.arange(nt - 1) + .5) / (nt - 1)); M = color(i, j).ravel(); m = 2 * len(M); p['M'][:m] = np.repeat(M, 2).tolist(); return p
def reparte(s, nudos, valores):
    """0..1 -> ángulo, por tramos: cada columna sigue siempre el borde de su paño"""
    s = A(s); r = np.zeros(np.broadcast(s, valores[0]).shape)
    for k in range(len(nudos) - 1): u = np.clip((s - nudos[k]) / (nudos[k + 1] - nudos[k]), 0, 1); r = np.where((s >= nudos[k]) if k else True, valores[k] * (1 - u) + valores[k + 1] * u, r)
    return r

# ------------------------------------------------------------------ CARA: pintura propia, de frente, con los ojos en la fila 625
_px = .180 * KX / 1024; _ojo = float(zc(1.7135)); O.cara = dict(x=.090 * KX, z0=_ojo - 911 * _px, z1=_ojo + 625 * _px, lado=(1024, 1536))
O.rostro = bpy.data.images.load(os.path.join(RAIZ, 'recursos', 'caras', 'ren_derkinig.png')); O.rostro.name = 'derkinig_rostro'; O.rostro.pack(); O.rostro.use_fake_user = True

# ------------------------------------------------------------------ PELO blanco: un casquete peinado, púas anchas que salen de la raya y el flequillo calcado
O.parte = cabeza_p; O.grupo = 'pelo'; O.peso = 'head'
FIN = [(0, 60), (22, 62), (38, 66), (50, 82), (62, 84), (74, 80), (84, 84), (96, 96), (110, 106), (180, 112)]; c0_ = A([0, -.030, zc(1.715)]); ALZA = .010
casco = lambda a_, b_, h: craneo.punto(a_, b_, A(h) + ALZA * np.exp(-(A(b_) / 50.)**2))
hacia_ = lambda g, b: A([-math.sin(math.radians(g)) * math.sin(math.radians(b)), -math.cos(math.radians(g)) * math.sin(math.radians(b)), math.cos(math.radians(b))])
polar = lambda p: (math.degrees(math.atan2(-p[0], -p[1])), math.degrees(math.acos(max(-1, min(1, p[2])))))
RAYA, CORONA = hacia_(-26, 38), hacia_(178, 34)              # de dónde nace el pelo de delante, medido en la lámina, y el remolino de atrás
def fuera_de(P, h): d = P - c0_; r = np.linalg.norm(d, axis=-1); a_ = np.degrees(np.arctan2(-d[..., 0], -d[..., 1])); b_ = np.degrees(np.arccos(np.clip(d[..., 2] / np.maximum(r, 1e-6), -1, 1))); return r - np.linalg.norm(casco(a_, np.clip(b_, 3, 119), 0.) - c0_, axis=-1) - h
def rayo_(q): R_, P_ = L.R['head'], L.P['head']; return (L.ojo - P_) @ R_ + H['head'], L.rayo(A(q)) @ R_
def al_craneo(q, h):
    """píxeles de la lámina -> punto sobre la cabeza hinchada `h`; lo que cae fuera de ella se queda en su borde"""
    q = A(q); o_, d_ = rayo_(q); t0 = np.linalg.norm(c0_ - o_); t = np.linspace(t0 - .20, t0 + .10, 220); f = fuera_de(o_ + d_[:, None] * t[None, :, None], A(h)[:, None] if np.ndim(h) else h); r = np.zeros(len(q))
    for i in range(len(q)):
        k = np.flatnonzero(f[i] < 0)
        if len(k) and k[0] > 0: j_ = k[0]; r[i] = t[j_ - 1] + (t[j_] - t[j_ - 1]) * f[i, j_ - 1] / (f[i, j_ - 1] - f[i, j_])
        else: r[i] = t[np.argmin(f[i])]
    return o_ + d_ * r[:, None]
def en_plano(q, atras):
    """píxel -> punto a la distancia del centro de la cabeza, `atras` metros más lejos de la cámara"""
    o_, d_ = rayo_(A(q)); return o_ + d_ * (np.linalg.norm(c0_ - o_) + atras)
def gajo(I, D, lomo=.16, fondo=.0, so=1, sw=.36, hacia=None, pesos='head', n=15, som=.32):
    """mechón de anime entre sus dos bordes (de la raíz a la punta): lomo vivo, una banda de sombra de canto limpio en el lado `so` y el canto entintado"""
    t = np.linspace(0, 1, n); I, D = pasa(A(I), t), pasa(A(D), t); m = (I + D) / 2; lat = D - I; w = np.linalg.norm(lat, axis=1); lat = uni(lat + 1e-9); tg = uni(np.gradient(m, axis=0)); nor = uni(np.cross(lat, tg)); ref = (m - c0_) if hacia is None else np.broadcast_to(A(hacia), m.shape); nor = nor * np.where(np.sum(nor * ref, 1) < 0, -1, 1)[:, None]
    s_ = A([0, .035, sw - .02, sw + .02, .62, .965, 1.]); al = A([0, .22, .80, .86, .85, .22, 0]); br = A([0, som, som, .80, .85, .80, 0.])
    if so < 0: s_, al, br = 1 - s_[::-1], al[::-1], br[::-1]
    at = A([.80, .50, .20]); k = len(s_); V = np.concatenate([np.concatenate([I + (D - I) * x + nor * (w * lomo * a_)[:, None] for x, a_ in zip(s_, al)]), np.concatenate([I + (D - I) * x - nor * (w * fondo * a_ + .0012)[:, None] for x, a_ in zip(at, (.8, 1., .8))])]); c_ = k + 3; F = [(i * n + j, i * n + j + 1, ((i + 1) % c_) * n + j + 1, ((i + 1) % c_) * n + j) for i in range(c_) for j in range(n - 1)]; q = V[A(F[(k // 2) * (n - 1) + 4])[:3].astype(int)]
    if np.cross(q[1] - q[0], q[2] - q[0]) @ nor[4] < 0: F = [f[::-1] for f in F]
    p = O.pon(V, F, PELO, pesos); O.piezas[-1]['at'] = dict(brillo=np.concatenate([np.repeat(br, n), np.repeat(A([.8, .8, .32])[::so], n)])); return p
def dibuja(izq, der, h, so=1, sw=.34, lomo=.10, atras=None, fondo=.03, tras=0.):
    """mechón calcado: sus dos bordes en píxeles de la lámina. Con `atras` la punta sale de la cabeza, a esa distancia del centro. `tras`: metros hacia la oreja, para que de perfil no tape el ojo"""
    t = np.linspace(0, 1, 13); a_, b_ = (pasa(A(q), t) for q in (izq, der)); o_, _ = rayo_(a_[:1]); L3, D3 = [], []; ph = h + .004 * t
    if atras is None: L3, D3 = al_craneo(a_, ph), al_craneo(b_, ph)
    else:
        m = (a_ + b_) / 2; dist = np.linalg.norm(al_craneo(m, h) - o_, axis=1); r = dist[0] + (np.linalg.norm(c0_ - o_) + atras - dist[0]) * t**1.15; dentro_ = fuera_de(al_craneo(m, h), h) < 1e-3; r = np.where(dentro_, np.minimum(r, dist), r); L3, D3 = (o_ + rayo_(q)[1] * r[:, None] for q in (a_, b_))
    if tras:
        for P in (L3, D3):
            P[:, 1] += tras * paso(t, .05, .55)
            for _ in range(3): P += uni(P - c0_) * np.maximum(0, -fuera_de(P, h))[:, None]
    return gajo(L3, D3, lomo, fondo, so, sw, hacia=None if atras is None else uni(o_ - c0_) * .8 + uni(np.mean(L3, 0) - c0_))
def masa(s, t):
    g = vuelta(s); b = 3 + (curva(np.abs(g), FIN) - 3) * A(t); return casco(g, b, .0095 - .0085 * paso(t, .84, 1.))
p = O.lienzo(masa, 121, 40, .003, PELO, cerrado=True); D_ = uni(A(p['V']) - c0_); e1 = uni(np.cross(CORONA, A([1., 0, 0]))); f_ = np.arctan2(D_ @ np.cross(CORONA, e1), D_ @ e1); p['at'] = dict(brillo=np.where((D_[:, 2] < .30) | (D_[:, 1] < -.30), .32, .80)) if isinstance(p, dict) else {}
# contorno de la cabeza, por detrás hacia delante: (borde izquierdo, borde derecho, lado en sombra, cuánto se aleja la punta)
for izq, der, so, sw, at in (
    ([(424, 66), (408, 60), (401, 46), (398, 31)], [(448, 62), (424, 50), (408, 39), (398, 31)], 1, 0.32, .030),
    ([(430, 104), (400, 97), (383, 87), (375, 68), (371, 52), (368, 37)], [(462, 64), (436, 66), (418, 63), (402, 59), (386, 50), (368, 37)], 1, 0.29, .025),
    ([(420, 116), (400, 115), (380, 116), (370, 107), (360, 94), (351, 80)], [(436, 98), (412, 100), (395, 94), (380, 88), (366, 85), (351, 80)], 1, 0.30, .025),
    ([(398, 116), (384, 118), (374, 110), (362, 104)], [(400, 108), (386, 111), (376, 107), (362, 104)], 1, 0.36, .030),
    ([(404, 126), (396, 134), (382, 141), (372, 136), (362, 130), (351, 122)], [(420, 112), (400, 112), (386, 113), (374, 115), (362, 119), (351, 122)], 1, 0.32, .025),
    ([(394, 150), (390, 156), (384, 158), (374, 155), (362, 151)], [(396, 129), (391, 134), (384, 139), (372, 146), (362, 151)], 1, 0.32, .035),
    ([(394, 147), (389, 152), (385, 159), (381, 168), (377, 179)], [(396, 162), (394, 166), (393, 169), (386, 174), (377, 179)], -1, 0.36, .035),
    ([(512, 90), (516, 72), (519, 64), (519, 52), (521, 39)], [(530, 98), (535, 84), (534, 70), (527, 54), (521, 39)], -1, 0.30, .015),
    ([(500, 84), (506, 66), (508, 54), (505, 42), (503, 27)], [(518, 86), (520, 68), (518, 55), (511, 41), (503, 27)], -1, 0.25, .000),
    ([(530, 104), (532, 95), (538, 89), (541, 84), (542, 76)], [(538, 112), (541, 104), (543, 98), (543, 90), (542, 76)], -1, 0.36, .020),
    ([(534, 112), (540, 112), (546, 111), (547, 122), (549, 139)], [(532, 95), (542, 97), (550, 109), (551, 122), (549, 139)], -1, 0.36, -.020),
    ([(534, 124), (538, 126), (543, 124), (545, 116), (548, 108)], [(536, 134), (541, 134), (546, 128), (549, 118), (548, 108)], 1, 0.58, -.015),
    ([(530, 128), (537, 142), (544, 150), (555, 157)], [(538, 118), (541, 134), (546, 146), (555, 157)], 1, 0.29, -.010),
    ([(496, 78), (484, 62), (468, 60), (450, 56), (432, 50), (417, 40), (415, 24), (418, 4)], [(503, 74), (494, 60), (480, 50), (466, 39), (450, 33), (436, 27), (426, 17), (418, 4)], 1, 0.24, .015),
    ([(498, 82), (494, 66), (484, 54), (474, 44), (463, 36), (462, 22), (462, 7)], [(506, 84), (510, 66), (506, 52), (496, 42), (484, 32), (472, 20), (462, 7)], 1, 0.26, -.005)): dibuja(izq, der, .012, so, sw, .13, at, .42)
# lo que la vista grande no enseña: mechones anchos en capas que caen del remolino de la coronilla, como en las vistas de espaldas y de perfil
def hoja_(fi, t1, h0, L_, r, giro_=0., t0=8., so=None, de=None):
    """mechón ancho que nace del remolino, o de la raya, y se despega en la punta. `fi`: hacia dónde cae (0 la nuca, 90 su derecha); `t1`: hasta dónde llega, en grados; `L_`: cuánto sale la punta"""
    ce_, ab, la_ = de or REMOLINO; d = lambda t, w: (lambda f, k: polar(ce_ * math.cos(k) + (ab * math.cos(f) + la_ * math.sin(f)) * math.sin(k)))(math.radians(fi + w), math.radians(t))
    P = [(*d(t0 + (t1 - t0) * u, giro_ * u * u), h) for u, h in ((0, h0 * .6), (.30, h0 + .003), (.58, h0 + .007), (.80, h0 + .008 + L_ * .36), (1., h0 + .006 + L_))]; u = np.linspace(0, 1, 15); e = pasa([casco(g, b, h) for g, b, h in P], u); nor = uni(e - c0_); la = uni(np.cross(uni(np.gradient(e, axis=0)), nor))
    w = r * np.interp(u, [0, .22, .48, .68, .86, 1.], [.45, .95, 1.05, .74, .30, 0])[:, None]; q = e[-1] - c0_; gajo(e - la * w, e + la * w, .13, .10, so or (1 if q[0] > 0 else -1), .24, hacia=nor, som=.46)
def ejes(c, a): a = uni(a - c * (a @ c)); return c, a, uni(np.cross(a, c)) * (1 if np.cross(a, c)[0] < 0 else -1)
REMOLINO, FRENTE_P = ejes(CORONA, A([0, .2, -1.])), ejes(RAYA, A([0, 1., .25])); rh = np.random.default_rng(11)
# de abajo arriba, como tejas: (hacia dónde, hasta dónde baja, altura, cuánto sale la punta, medio ancho)
for fis, t1, h0, L_, r in ((np.linspace(-58, 58, 9), 86, .008, .016, .0165), (np.linspace(-80, 78, 8), 73, .011, .046, .0255), (np.linspace(-102, 98, 9), 57, .015, .050, .0290), (np.linspace(-70, 70, 6), 42, .018, .036, .0260)):
    for k, fi in enumerate(fis): hoja_(fi + rh.uniform(-7, 7), t1 + rh.uniform(-5, 5) - (8 if abs(fi) > 85 else 0), h0 + .002 * (k % 2), L_ * rh.uniform(.75, 1.20), r * rh.uniform(.86, 1.14), rh.uniform(-13, 13))
# arriba el pelo nace en la frente y se peina hacia atrás: las puntas miran atrás y arriba
for fis, t1, h0, L_, r in ((np.linspace(-62, 26, 5), 90, .019, .044, .0280), (np.linspace(-80, 14, 5), 68, .020, .044, .0270), (np.linspace(-66, -14, 3), 48, .020, .034, .0220)):
    for k, fi in enumerate(fis): hoja_(fi + rh.uniform(-5, 5), t1 + rh.uniform(-5, 5), h0 + .002 * (k % 2), L_ * rh.uniform(.80, 1.15), r * rh.uniform(.88, 1.12), rh.uniform(-8, 8), 12., None, FRENTE_P)
O.grupo = 'nuca'
for l in (1, -1):                                           # nuca: puntas que caen hasta el cuello alto
    for g0, z1, r in ((108, 1.646, .0110), (122, 1.620, .0140), (138, 1.626, .0150), (152, 1.606, .0160), (167, 1.618, .0160)): hoja_pelo([craneo.punto(l * g0, 80, .010), craneo.punto(l * g0, 94, .0170), craneo.punto(l * g0, 105, .0165), cuello.punto(l * g0, 1.640, .0160), cuello.punto(l * (g0 - 6), z1, .0100)], A([.6, 1.1, 1.2, .85, .02]) * r, .45, 4, 14, pesa_pelo); O.piezas[-1]['at'] = dict(brillo=np.where(np.arange(len(O.piezas[-1]['V'])) % 4 < 2, .80, .32))
hoja_pelo([craneo.punto(180, 80, .010), craneo.punto(180, 94, .0180), craneo.punto(180, 105, .0170), cuello.punto(180, 1.640, .0160), cuello.punto(176, 1.594, .0100)], A([.6, 1.1, 1.2, .85, .02]) * .0165, .45, 4, 14, pesa_pelo); O.piezas[-1]['at'] = dict(brillo=np.where(np.arange(len(O.piezas[-1]['V'])) % 4 < 2, .80, .32))
O.grupo = 'pelo'
# mechones bajos junto a su oreja derecha y los que caen por su mejilla izquierda
for izq, der, h, so, sw in (
    ([(398, 160), (394, 172), (395, 186), (393, 199)], [(406, 160), (404, 174), (401, 187), (393, 199)], .008, 1, .26),
    ([(404, 164), (402, 174), (405, 186), (409, 198)], [(411, 162), (410, 174), (410, 186), (409, 198)], .009, 1, .26),
    ([(522, 116), (520, 140), (512, 160), (504, 176), (501, 192), (497, 206), (492, 222)], [(536, 124), (536, 146), (530, 162), (522, 176), (514, 190), (504, 206), (492, 222)], .010, 1, .30),
    ([(508, 172), (502, 182), (496, 192), (491, 203)], [(514, 176), (507, 188), (500, 196), (491, 203)], .009, 1, .30),
    ([(516, 100), (524, 122), (522, 148), (518, 166), (520, 182), (518, 203)], [(526, 98), (535, 120), (536, 146), (532, 168), (526, 186), (518, 203)], .0125, 1, .18),
    ([(508, 90), (518, 97), (527, 112), (533, 132), (534, 150), (538, 168), (543, 187)], [(510, 86), (522, 84), (531, 95), (538, 112), (542, 134), (544, 158), (543, 187)], .0165, 1, .15),
    ([(504, 92), (512, 98), (518, 108), (518, 122), (514, 138), (511, 152), (506, 166)], [(508, 90), (520, 102), (526, 116), (527, 132), (522, 146), (515, 158), (506, 166)], .0145, 1, .15),
    ([(497, 98), (488, 112), (476, 126), (466, 138), (459, 146)], [(500, 100), (496, 116), (488, 129), (474, 138), (459, 146)], .0125, 1, .30),
    ([(499, 94), (480, 97), (463, 107), (452, 119), (445, 131), (441, 144)], [(501, 96), (495, 111), (486, 124), (474, 134), (460, 141), (441, 144)], .0135, -1, .22),
    ([(500, 92), (496, 108), (489, 120), (482, 133), (479, 148), (472, 164), (461, 180)], [(505, 92), (513, 106), (516, 122), (510, 140), (501, 154), (483, 168), (461, 180)], .0170, 1, .15),
    ([(498, 90), (480, 91), (460, 102), (442, 116), (428, 126), (418, 138), (415, 154), (410, 180)], [(500, 93), (484, 97), (467, 106), (453, 120), (445, 134), (436, 150), (424, 166), (410, 180)], .0160, 1, .13),
    ([(497, 82), (478, 86), (455, 100), (432, 112), (420, 121), (411, 127), (401, 130)], [(499, 90), (480, 94), (460, 104), (442, 118), (430, 127), (418, 131), (401, 130)], .0185, -1, .24),
    ([(500, 92), (495, 84), (478, 88), (458, 100), (440, 107), (424, 111), (408, 111), (389, 109)], [(503, 88), (500, 72), (490, 63), (470, 64), (450, 72), (430, 85), (411, 99), (389, 109)], .0195, 1, .15),
    ([(442, 142), (434, 152), (432, 162), (431, 171)], [(446, 143), (440, 153), (436, 163), (431, 171)], .013, 1, .26),
    ([(446, 140), (440, 154), (437, 166), (438, 177)], [(449, 142), (444, 155), (441, 167), (438, 177)], .013, 1, .26),
    ([(484, 162), (482, 172), (481, 178), (482, 184)], [(487, 163), (485, 172), (483, 178), (482, 184)], .014, 1, .26)): dibuja(izq, der, h, so, sw, .12, tras={(522, 116): .040, (516, 100): .034, (508, 90): .046, (508, 172): .020}.get(izq[0], 0.))
# su lado izquierdo, que la lámina solo enseña de perfil: patilla delante de la oreja y mechones que caen
def cae(P, r, so=-1, som=.32, sw=.32, lomo=.16):
    e = pasa([casco(g, b, h) for g, b, h in P], np.linspace(0, 1, 11)); nor = uni(e - c0_); la = uni(np.cross(uni(np.gradient(e, axis=0)), nor)); w = r * np.interp(np.linspace(0, 1, 11), [0, .3, .65, 1.], [.7, 1.1, .85, 0])[:, None]; gajo(e - la * w, e + la * w, lomo, .05, so, sw, som=som)
for P, r in (([(-52, 40, .016), (-66, 58, .018), (-74, 76, .016), (-78, 92, .013), (-74, 110, .008)], .0170), ([(-64, 34, .016), (-82, 50, .018), (-94, 66, .020), (-104, 80, .022), (-116, 92, .026)], .0200), ([(-58, 38, .017), (-76, 54, .019), (-88, 70, .019), (-93, 84, .017), (-90, 98, .013)], .0180)): cae(P, r)

# ------------------------------------------------------------------ CUELLO ALTO de la camiseta; lo demás de ella es el propio cuerpo, con sus músculos
O.grupo = 'camiseta'; O.parte = tronco_p; O.peso = 'cuerpo'
pesa_n = mezcla_pesos((1.44, {'spine_03': .85, 'clavicle_r': .075, 'clavicle_l': .075}), (1.52, {'spine_03': .60, 'neck_01': .40}), (1.60, {'spine_03': .20, 'neck_01': .80}))
def alto_c(g, z): r = np.radians(g); return .0060 + .0024 * paso(z, 1.566, 1.588) + .0016 * np.maximum(0, 1 - np.abs(np.sin(z * 58 + 1.2 * np.sin(r))) * 3)
O.lienzo(lambda s, t: (lambda z: cuello.punto(vuelta(s), z, alto_c(vuelta(s), z)))(1.592 - .027 * G(vuelta(s), 0, 62) - (.086 - .027 * G(vuelta(s), 0, 62) - .042 * paso(np.abs(vuelta(s)), 80, 130)) * A(t)), 73, 18, .0030, CAMISA, pesa_n, cerrado=True); g = np.linspace(0, 360, 73); O.tubo(cuello.punto(g, 1.591 - .027 * G(lado180(g), 0, 62), .0086), .0024, 6, CAMISA, pesa_n, tapas=False)
# líneas de plata de la camiseta: la cremallera del centro y las dos de los lados, que ciñen los abdominales
vivo(torso, [(0, 1.500), (1.5, 1.400), (.5, 1.300), (-.5, 1.200), (1.5, 1.120), (0, 1.050)], .0032, .0022, curvo=True)
for l in (1, -1): vivo(torso, [(l * x, z) for x, z in ((29, 1.285), (28, 1.238), (21, 1.222), (23.5, 1.190), (19, 1.155), (18, 1.110), (22, 1.045))], .0034, .0022)

# ------------------------------------------------------------------ CHAQUETA corta: cuerpo azul abierto, espalda negra en V, cuello alzado con picos
O.grupo = 'chaqueta'
_piel = [k for k, f in enumerate(C.F) if W[list(f)][:, [i for i, n in enumerate(nombres) if n.startswith(('spine', 'neck', 'clavicle', 'upperarm', 'pelvis'))]].sum() > 1.5]; piel_t = BVHTree.FromPolygons([Vector(p) for p in C.V], [tuple(C.F[k]) for k in _piel])
def despega(R, d, veces=3):
    """aparta una malla R[fila, columna] de la piel hasta la distancia `d` de cada fila, y la alisa"""
    R = R.copy(); f_, c_n = R.shape[:2]
    for v_ in range(veces):
        for j in range(f_):
            for i in range(c_n):
                p, n, *_ = piel_t.find_nearest(Vector(R[j, i])); e = float((Vector(R[j, i]) - p).dot(n)); dj = d[j, i] if np.ndim(d) == 2 else d[j]
                if e < dj: R[j, i] = R[j, i] + A(n) * (dj - e)
        if v_ < veces - 1:
            for _ in range(5): R[1:-1, 1:-1] = .4 * R[1:-1, 1:-1] + .15 * (R[:-2, 1:-1] + R[2:, 1:-1] + R[1:-1, :-2] + R[1:-1, 2:])
    return R
def hecha(fun, ns, nt, d, veces=3, liso=0):
    S_, T_ = np.meshgrid(np.linspace(0, 1, ns), np.linspace(0, 1, nt)); R = despega(fun(S_, T_), d(S_, T_), veces)
    for _ in range(liso): R[:, 1:-1] = .5 * R[:, 1:-1] + .25 * (R[:, :-2] + R[:, 2:]); R[1:-1] = .5 * R[1:-1] + .25 * (R[:-2] + R[2:])
    def f(s, t): s, t = np.broadcast_arrays(np.clip(A(s), 0, 1) * (ns - 1), np.clip(A(t), 0, 1) * (nt - 1)); i, j = np.minimum(s.astype(int), ns - 2), np.minimum(t.astype(int), nt - 2); u, v = (s - i)[..., None], (t - j)[..., None]; return (R[j, i] * (1 - u) + R[j, i + 1] * u) * (1 - v) + (R[j + 1, i] * (1 - u) + R[j + 1, i + 1] * u) * v
    return f
ZB, ZT = 1.158, 1.492
borde_r = [(ZB, 39), (1.182, 33), (1.234, 25), (1.297, 17.5), (1.345, 29), (1.390, 40), (1.440, 47), (ZT, 50)]; borde_l = [(ZB, 33), (1.196, 28.5), (1.262, 27.5), (1.300, 25), (1.345, 29), (1.390, 38), (1.440, 46), (ZT, 50)]
recta = lambda T: lambda z: np.interp(z, *A(T).T)
br, bl = recta(borde_r), recta(borde_l)
PL_CH = [(62, 1.40, 34, 1.31, .022, .0060), (58, 1.33, 26, 1.29, .018, .0050), (70, 1.26, 36, 1.22, .020, .0060), (76, 1.20, 42, 1.18, .018, .0055), (150, 1.42, 172, 1.30, .020, .0050), (120, 1.36, 150, 1.26, .020, .0050), (118, 1.24, 160, 1.18, .018, .0050)]
def holgura(g, z):
    x = np.abs(lado180(g)); r = np.radians(g); lat = np.clip(np.sin(np.radians(x)), 0, 1); return curva(z, [(1.10, .019), (ZB, .018), (1.20, .0155), (1.28, .0140), (1.36, .0130), (1.44, .0120), (1.50, .0110)]) + .010 * lat**1.6 * (1 - paso(z, 1.13, 1.27)) + .006 * paso(x, 120, 170) * (1 - paso(z, 1.13, 1.24)) + dobla(x, z, PL_CH, .0024) + .0016 * np.sin(r * 5 + z * 34) * (1 - paso(z, 1.38, 1.46))
cha = Forma(tronco_p, lambda g, z: torso_l.punto(g, z, holgura(g, z)), 1.10, 1.500, centro, na=240, nb=110)
def bajo_ch(g): x = np.abs(lado180(g)); return ZB + .045 * paso(x, 55, 100) + .040 * paso(x, 95, 140) + .056 * np.clip(1 - (175 - x) / 40., 0, 1)      # el pico de la espalda
DEL = recta([(ZB, 94), (1.180, 92), (1.188, 66), (1.196, 49), (1.229, 47), (1.290, 57), (1.312, 72), (1.335, 92), (1.40, 93), (1.46, 100), (ZT, 112)]); ATR = recta([(ZB, 175), (1.2415, 163.5), (1.325, 150.5), (1.4085, 140), (1.450, 133), (ZT, 122)])      # dónde empieza y acaba el paño oscuro de la espalda y el costado
NU = (0, .14, .42, .58, .86, 1.)
def cuerpo_ch(s, t): z = ZT + (ZB - ZT) * A(t); g = reparte(s, NU, (br(z), DEL(z), ATR(z), 360 - ATR(z), 360 - DEL(z), 360 - bl(z))); return cha.punto(g, ZT + (bajo_ch(g) - ZT) * A(t), 0.)
zonas(forrado(cuerpo_ch, 151, 84, .0040, AZUL, AZUL, eje_c), 151, 84, lambda i, j: np.where((i > .14) & (i < .42) | (i > .58) & (i < .86), PANTALON, AZUL))
yu = hecha(lambda s, t: yugo.punto(*(lambda g, r: (r * np.sin(g), r * np.cos(g)))(np.radians(50 + 52 * (1 - paso(t, 0, .5)) + (256 - 104 * (1 - paso(t, 0, .5))) * A(s)), .094 + (.130 - .110 * G(A(s), 0, .13) - .110 * G(A(s), 1, .13)) * A(t)), .0110), 71, 18, lambda s, t: .0125 + 0 * t, liso=10); O.lienzo(yu, 71, 18, .0030, AZUL, {'spine_03': .75, 'clavicle_r': .125, 'clavicle_l': .125}, yugo.parte)
# ribete de plata: baja del cuello en diagonal, dobla en el pico y sigue hasta el bajo
for T, l in ((borde_r, 1), (borde_l, -1)): vivo(cha, [(l * (x + .9), z) for z, x in T[:7]], .0050, .0024)
gb = np.linspace(39.5, 327, 120); [O.tubo(cha.punto(q, bajo_ch(q), 0.), .0030, 5, m_, tapas=False) for q, m_ in ((np.linspace(39.5, 92, 30), AZUL), (np.linspace(92, 268, 90), PANTALON), (np.linspace(268, 327, 30), AZUL))]
inicio = len(O.piezas)                                      # los paños negros de la espalda y del costado, con su ribete
ribete = lambda zs, h=.0030: vivo(cha, [(ATR(z), z) for z in zs], .0040, h)
tz = np.linspace(ZT, ZB, 9); vivo(cha, [(ATR(z), ZT + (bajo_ch(ATR(z)) - ZT) * (ZT - z) / (ZT - ZB)) for z in tz], .0026, .0030); vivo(cha, [(x, bajo_ch(x) + .002) for x in (180, 175, 168, 160, 152, 144, 136)], .0026, .0030); vivo(cha, [(103, 1.440), (100, 1.38), (97, 1.31), (96, 1.25)], .0034, .0030)
O.espejo(inicio)
# cuello alzado: de la nuca, pegado, a los picos de delante, que se abren
def anillo(P): P = A(P); return A(list(P) + [q * [-1, 1, 1] for q in P[::-1]])
en_t = lambda g, z, h: torso_l.punto(g, z, h); en_c = lambda g, z, h: cuello.punto(g, z, h)
ce_b = [en_t(46, 1.432, .0200), en_t(54, 1.452, .0170), en_t(66, 1.474, .0150), en_c(84, 1.504, .0170), en_c(104, 1.524, .0150), en_c(126, 1.536, .0125), en_c(152, 1.541, .0115), en_c(179, 1.541, .0110)]
ce_t = [en_t(46, 1.436, .0230) + A([-.004, -.003, .004]), A([-.060, -.118, zc(1.550)]), en_c(50, 1.590, .026), en_c(76, 1.606, .0165), en_c(100, 1.610, .0125), en_c(126, 1.615, .0105), en_c(152, 1.618, .0100), en_c(179, 1.619, .0100)]
def recorre(P): x = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; x /= x[-1]; return lambda s: np.stack([np.interp(s, x, P[:, i]) for i in range(3)], -1)
def fila_c(P):                                              # curva suave salvo en los picos de delante
    P = anillo(P); u = np.linspace(0, 1, 211); Q = pasa(P, u); R = np.stack([np.interp(u * (len(P) - 1), np.arange(len(P)), P[:, i]) for i in range(3)], 1); k = np.maximum(G(u * 15, 1, 1.0), G(u * 15, 14, 1.0))[:, None]; Q = Q * (1 - k) + R * k; return lambda s: np.stack([np.interp(s, u, Q[:, i]) for i in range(3)], -1)
f0, f1 = fila_c(ce_b), fila_c(ce_t)
def cuello_ch(s, t): s, t = np.broadcast_arrays(A(s), A(t)); P = f0(s) * (1 - t)[..., None] + f1(s) * t[..., None]; return P + uni((P - A([0, .015, 0])) * [1, 1, 0]) * (.004 * np.sin(np.pi * t))[..., None]
O.lienzo(hecha(lambda s, t: (lambda g: en_c(g, np.full(np.shape(g), 1.546), .0100) * (1 - A(t))[..., None] + yu(np.clip((g - 102) / 152, 0, 1), .16) * A(t)[..., None])(80 + 196 * A(s)), 81, 12, lambda s, t: .0130 + 0 * t, liso=8), 81, 12, .0030, AZUL, {'spine_03': .85, 'neck_01': .15}, yugo.parte)      # la tela sube hasta la base del cuello
_cu = hecha(cuello_ch, 121, 14, lambda s, t: .0085 + 0 * t, 2); us = np.linspace(0, 1, 121)
p = O.lienzo(_cu, 121, 14, .0036, AZUL, pesa_n)
for k, f in enumerate(p['F']):                              # por detrás, los lados van en negro
    x = A(p['V'])[list(f)].mean(0)
    if x[1] > -.012 and abs(x[0]) > .064: p['M'][k] = NEGRO
O.tubo(_cu(us, np.ones(121)), .0021, 5, VIVO, pesa_n); [O.tubo(_cu(np.full(14, k), np.linspace(0, 1, 14)), .0021, 5, VIVO, pesa_n) for k in (0., 1.)]

# ------------------------------------------------------------------ MANGAS: azules, con el hombro negro acabado en pico, y remangadas en el codo
O.grupo = 'manga_r'; O.parte = brazo_p; inicio = len(O.piezas)
man = Cilindro(brazo_p, [(0, H['upperarm_r']), (1, H['lowerarm_r']), (2, H['hand_r'])], fuera_brazo, FRENTE, -.17, 1.99, tope=.13, suaviza=(12, .014), nb=130)
PL_M = [(150, .10, 70, .30, .10, .0070), (140, .28, 60, .42, .09, .0060), (-150, .16, -70, .34, .10, .0070), (-160, .40, -60, .50, .09, .0060), (120, .46, 30, .58, .09, .0070), (-130, .56, -20, .66, .09, .0070), (170, .60, 80, .70, .08, .0070), (60, .74, -60, .78, .07, .0070), (180, .78, 70, .86, .07, .0070), (-60, .84, -170, .90, .07, .0070)]
def alto_m(g, b):                                           # la hombrera es cuadrada: un escalón arriba, no una bola
    return curva(b, [(-.17, .0050), (-.05, .0080), (.12, .0095), (.35, .0085), (.60, .0095), (.80, .0100), (.95, .0095), (1.05, .0080)]) + .0130 * G(lado180(g), 0, 46) * paso(b, -.17, -.07) * (1 - paso(b, .02, .12)) + dobla(g, b, PL_M, .0042)
sup_m = lambda g, b, h=0.: man.punto(g, b, alto_m(A(g), A(b)) + h)
gm = recta([(-.17, 80), (.18, 86), (.32, 70), (.52, 2), (.60, 1)]); NM = (0, .22, .5, .78, 1.)      # hasta dónde llega el paño negro del hombro
def manga_c(s, t): b = -.17 + 1.17 * A(t); w = gm(b); return sup_m(reparte(s, NM, (-180., -w, 0., w, 180.)), b)
def color_m(i, j): b = -.17 + 1.17 * j; hombro = (i > .22) & (i < .78) & (b < .52); atras = ((i < .22)) & (b < .26); return np.where(hombro | (b > .80), NEGRO, np.where(atras, PANTALON, AZUL))
zonas(O.lienzo(manga_c, 101, 92, .0036, AZUL, cerrado=True), 101, 92, color_m)
RIB = [(88, -.10), (90, .12), (92, .20), (80, .34), (72, .56), (38, .62), (3, .70)]
for l in (1, -1): vivo(man, [(l * g, b) for g, b in RIB], .0038 if l > 0 else .0028, .0040, alto=alto_m)
vivo(man, [(-30, .705), (8, .670), (-10, .740), (32, .705), (4, .805), (42, .850)], (.003, .007, .005, .007, .005, .001), .0060, alto=alto_m)      # el trazo blanco de la manga
def puño(s, t):                                             # vuelta ancha, más abierta abajo
    g = A(s) * 360; t = A(t); b = .86 + .30 * t; return man.punto(g, b, 0.0130 + .0060 * t + .0040 * np.sin(np.pi * t) + dobla(g, b, [(40, .90, 130, 1.06, .06, .006), (-120, .92, -40, 1.08, .06, .006), (170, 1.0, 230, 1.1, .05, .005)], .0042))
O.lienzo(puño, 73, 16, .0045, NEGRO, cerrado=True); O.lienzo(lambda s, t: puño(s, 1 - .5 * A(t)) - uni(puño(s, 1 - .5 * A(t)) - man.punto(A(s) * 360, 1.16 - .15 * A(t), -.04)) * .0042, 73, 6, .0020, AZUL, cerrado=True)      # el forro
u = np.linspace(0, 1, 73); O.tubo(puño(u, np.ones(73)), .0034, 6, VIVO, tapas=False); O.tubo(puño(u, np.zeros(73)), .0040, 6, NEGRO, tapas=False); O.lienzo(lambda s, t: puño(s, 1.) * (1 - A(t)[..., None]) + man.punto(A(s) * 360, 1.10, .004) * A(t)[..., None], 73, 4, .002, NEGRO, cerrado=True)
O.espejo(inicio)

# ------------------------------------------------------------------ BRAZO DERECHO: funda negra rota con grietas de luz, y guantes en los dos
O.grupo = 'brazal'; O.parte = brazo_p; fu = lambda g, b: curva(b, [(1.0, .0060), (1.25, .0075), (1.55, .0060), (1.90, .0050)]) + dobla(g, b, [(60, 1.10, 130, 1.30, .06, .004), (-80, 1.2, -10, 1.36, .06, .004), (140, 1.5, 60, 1.66, .06, .004), (-120, 1.6, -40, 1.74, .05, .004)], .0042)
O.lienzo(lambda s, t: man.punto(A(s) * 360, 1.04 + .88 * A(t), fu(A(s) * 360, 1.04 + .88 * A(t))), 57, 44, .0030, CUERO, cerrado=True)
O.placa(man, [(-40, 1.36), (10, 1.30), (62, 1.40), (80, 1.27), (92, 1.42), (112, 1.52), (126, 1.66), (98, 1.565), (66, 1.555), (30, 1.58), (-10, 1.55), (-44, 1.60)], .0085, .0050, mat=NEGRO, bisel=.0020, redondo=.001, celda=.008, pesos='cuerpo')
O.placa(man, [(18, 1.80), (34, 1.72), (58, 1.705), (84, 1.74), (104, 1.84), (80, 1.80), (50, 1.82)], .0085, .0050, mat=NEGRO, bisel=.0020, redondo=.001, celda=.008, pesos='cuerpo')
for pts, w in (([(28, 1.580), (66, 1.553), (98, 1.562), (128, 1.668)], (.002, .006, .009, .004)), ([(98, 1.562), (84, 1.45), (80, 1.265)], (.011, .007, .001)), ([(80, 1.265), (93, 1.42), (113, 1.52), (128, 1.668)], (.001, .003, .007, .004)), ([(34, 1.72), (58, 1.703), (84, 1.738), (105, 1.842)], (.002, .006, .006, .002)), ([(58, 1.703), (48, 1.80)], (.005, .001))): vivo(man, pts, w, .0142)
for pts, w in (([(36, 1.13), (30, 1.20), (42, 1.26), (36, 1.36), (40, 1.44)], (.001, .008, .004, .006, .001)), ([(60, 1.11), (52, 1.17), (58, 1.24), (54, 1.33)], (.008, .004, .006, .001)), ([(-30, 1.18), (-22, 1.30), (-34, 1.42), (-26, 1.52)], (.001, .006, .004, .001)), ([(-100, 1.16), (-88, 1.32), (-104, 1.46)], (.001, .006, .001)), ([(8, 1.40), (16, 1.50), (6, 1.62)], (.001, .005, .001))): vivo(man, pts, w, .0110, NEON)
O.grupo = 'guante_r'; inicio = len(O.piezas)
def aro_g(b0, b1, h0, h1, mat=CUERO, ab=.0030): O.lienzo(lambda s, t: man.punto(A(s) * 360, b0 + (b1 - b0) * A(t), h0 + (h1 - h0) * A(t) + ab * np.sin(np.pi * A(t))), 49, 8, .0036, mat, 'cuerpo', cerrado=True)
aro_g(1.80, 1.955, .0085, .0060); g = np.linspace(0, 360, 49)
for b_, h_ in ((1.803, .0088), (1.880, .0108), (1.955, .0064)): O.tubo(man.punto(g, np.full(49, b_), h_), .0018, 5, CUERO, tapas=False)
O.espejo(inicio); inicio = len(O.piezas)                    # hebilla facetada, solo en su muñeca derecha
O.placa(man, [(2, 1.825), (34, 1.815), (42, 1.870), (26, 1.925), (4, 1.935)], .0115, .0060, mat=CHAPA, bisel=.0030, redondo=.001, celda=.007, pesos='cuerpo'); vivo(man, [(34, 1.815), (42, 1.870), (20, 1.93)], .0026, .0182); vivo(man, [(42, 1.870), (24, 1.885), (4, 1.935)], .0016, .0182)

# ------------------------------------------------------------------ ARNÉS: tirante de cada hombro con hebilla y correa baja
O.grupo = 'arnes_r'; O.parte = tronco_p; inicio = len(O.piezas)
_ca = [p for p in O.piezas if p['G'] == 'chaqueta']; _v, _f, n_ = [], [], 0
for p in _ca: _v += [tuple(q) for q in p['V']]; _f += [tuple(i + n_ for i in f) for f in p['F']]; n_ += len(p['V'])
ropa_t = BVHTree.FromPolygons(_v, _f)
def correa(P, ancho, mat=CUERO, h=.0040, n=44, pesos='cuerpo', grueso=.0040, arbol=None, eje=(0, .015)):
    """tira que se apoya en la ropa: `P`, puntos cercanos a la superficie por donde pasa"""
    q = pasa(P, np.linspace(0, 1, n)); t = uni(np.gradient(q, axis=0)); R = np.zeros((n, 5, 3)); nn = uni(q - np.stack([np.full(n, eje[0]), np.full(n, eje[1]), np.minimum(q[:, 2], zc(1.40)) - .02], 1)); no = uni(nn - t * np.sum(nn * t, 1, keepdims=True)); la = np.cross(t, no)
    for k in range(5):
        for i in range(n):
            p = q[i] + la[i] * ancho * (k / 4 - .5); o = p + no[i] * .09; hit = (arbol or ropa_t).ray_cast(Vector(o), Vector(-no[i]), .16); R[i, k] = A(hit[0]) if hit[0] is not None else p
    for _ in range(6): R[1:-1] = (R[:-2] + 2 * R[1:-1] + R[2:]) / 4
    R += no[:, None] * (h + .0012 * (1 - (np.linspace(-1, 1, 5))**2))[None, :, None]
    f = lambda s, t: (lambda x, y: (lambda i, j, u, v: (R[i, j] * (1 - u) + R[i + 1, j] * u) * (1 - v) + (R[i, j + 1] * (1 - u) + R[i + 1, j + 1] * u) * v)(np.minimum(x.astype(int), n - 2), np.minimum(y.astype(int), 3), (x - np.minimum(x.astype(int), n - 2))[..., None], (y - np.minimum(y.astype(int), 3))[..., None]))(*np.broadcast_arrays(np.clip(A(s), 0, 1) * (n - 1), np.clip(A(t), 0, 1) * 4))
    O.lienzo(f, n, 5, grueso, mat, pesos); f.no = lambda s: no[min(n - 1, int(s * (n - 1)))]; return f
def hebilla(f, s0, s1, r=.0024, mat=CHAPA, sube=.0050, sale_=.10, pua_=True):
    """marco cuadrado con su púa, sobre una correa"""
    no = f.no((s0 + s1) / 2) * sube; e = lambda s, t: f(s, np.clip(t, 0, 1)) + (f(s, 1.) - f(s, 0.)) * (t - np.clip(t, 0, 1)) + no; E = [e(s0, -sale_), e(s1, -sale_), e(s1, 1 + sale_), e(s0, 1 + sale_)]
    for i in range(4): O.tubo([E[i], (E[i] + E[(i + 1) % 4]) / 2, E[(i + 1) % 4]], r, 4, mat)
    if pua_: O.tubo([e((s0 + s1) / 2, -.05), e((s0 + s1) / 2, .5) + no * .3, e((s0 + s1) / 2, 1.05)], r * .6, 4, mat)
pc = lambda g, z: cha.punto(g, z, .003)
f = correa([pc(96, 1.312), pc(72, 1.322), pc(55, 1.338), pc(45, 1.372), pc(43, 1.408), pc(47, 1.445), A([-.110, -.040, zc(1.515)]), A([-.112, .030, zc(1.515)]), pc(127, 1.462), pc(124, 1.436), pc(122, 1.404)], .032); hebilla(f, .37, .435, .0017, sale_=.04)
for k in (.12, .88): O.tubo(f(np.linspace(.02, .98, 60), np.full(60, k)) + 0, .0007, 4, CHAPA)
for s in (.29, .31, .47): p = f(s, .5); O.tubo([p, p + f.no(s) * .0034], [.0026, .0016], 6, CHAPA)
f = correa([pc(112, 1.268), pc(96, 1.260), pc(78, 1.250), pc(62, 1.232), pc(50, 1.217), pc(42, 1.214)], .030); q = f(.94, .5); O.tubo([f(.94, -.12), f(.94, 1.12)], .0085, 4, CUERO); O.tubo([f(.86, -.12), f(.86, 1.12)], .0030, 4, CHAPA)
O.espejo(inicio)

# ------------------------------------------------------------------ PANTALÓN: negro violáceo, franja azul por fuera, ribete de plata y pliegues marcados
O.grupo = 'pantalon'; O.parte = tronco_p; O.peso = 'cuerpo'
cad = Cilindro(C.parte('spine', 'pelvis', 'thigh'), eje_v(.86, 1.12, lambda z: .012), FRENTE, FUERA, .90, 1.205, tope=.30, suaviza=(8, .012), planos=(0, 0, 1), na=144, nb=56)
def alto_cad(g, z): x = np.abs(lado180(g)); return .0090 + .0050 * (1 - paso(z, .93, .99)) + dobla(x, z, [(8, .985, 46, 1.010, .012, .004), (4, .950, 50, .975, .012, .005), (176, .97, 130, .985, .012, .004), (174, .945, 128, .955, .012, .005)], .0024)
alza = lambda g: .010 + .088 * paso(np.abs(lado180(g)), 35, 150)      # la cintura sube por detrás, como en el perfil de la lámina
hunde = lambda g, z: alto_cad(g, z) - .016 * (1 - paso(z, .965, .992)) * paso(np.abs(lado180(g)), 22, 40) * (1 - paso(np.abs(lado180(g)), 150, 172))      # por los lados se mete bajo la pernera
O.lienzo(lambda s, t: (lambda g, z: cad.punto(g, z, hunde(g, z)))(vuelta(s), 1.062 + alza(vuelta(s)) - (.140 + alza(vuelta(s))) * A(t)), 101, 28, .0030, PANTALON, cerrado=True)
z = np.linspace(1.03, .945, 12); O.tubo(cad.punto(np.full(12, -3.), z, alto_cad(3., z) + .0012), .0010, 4, NEGRO); O.tubo(cad.punto(np.linspace(-3, -12, 12), np.linspace(.945, .932, 12), .0125), .0010, 4, NEGRO)
O.grupo = 'pernera_r'; O.parte = pierna_p; inicio = len(O.piezas)
pata = Cilindro(pierna_p, [(-1, H['thigh_r']), (0, H['calf_r']), (1, H['foot_r'])], FUERA, FRENTE, -1.06, 1.0, tope=.17, suaviza=(10, .016), nb=130)
PL_P = [(175, -.95, 90, -.86, .07, .0060), (180, -.86, 100, -.70, .07, .0070), (185, -.72, 110, -.56, .07, .0060), (230, -.88, 300, -.76, .07, .0060), (170, -.30, 80, -.14, .06, .0090), (20, -.22, 110, -.06, .06, .0090), (160, -.06, 70, .03, .055, .0110), (30, .02, 130, .10, .055, .0100), (250, -.10, 330, -.02, .06, .0110), (290, .04, 210, .10, .06, .0110), (150, .16, 60, .30, .07, .0100), (20, .24, 100, .40, .07, .0110), (200, .20, 280, .36, .07, .0110), (340, .26, 260, .42, .07, .0100), (120, .38, 40, .47, .05, .0100), (170, .40, 250, .48, .05, .0090), (310, .40, 370, .48, .05, .0090)]
def alto_p(g, b): return curva(b, [(-1.06, .0070), (-.80, .0110), (-.50, .0140), (-.20, .0150), (0., .0170), (.18, .0200), (.34, .0290), (.45, .0290), (.52, .0170), (.58, .0040)]) + dobla(g, b, PL_P, .0023) + .0020 * np.abs(np.sin(np.radians(g) * 6)) * G(b, .53, .05)
sup_p = lambda g, b, h=0.: pata.punto(g, b, alto_p(A(g), A(b)) + h)
RP = [(104, -1.03), (103, -.75), (102, -.50), (92, -.24), (84, -.02), (97, .22), (64, .40), (74, .53)]; gp = recta([(b, g) for g, b in RP]); AN = recta([(-1.1, 62), (-.6, 66), (-.32, 44), (-.22, 3), (.6, 3)]); NP = (0, .2, .45, 1.)
def pernera(s, t): b = -1.05 + 1.62 * A(t); return sup_p(reparte(s, NP, (gp(b) - AN(b) - 0., gp(b) - AN(b) * .5, gp(b), gp(b) - AN(b) + 360.)), b)
zonas(O.lienzo(pernera, 91, 130, .0030, PANTALON, cerrado=True), 91, 130, lambda i, j: np.where((i < .45) & (-1.05 + 1.62 * j < -.225), AZUL, PANTALON))
vivo(pata, RP, (.0100, .0100, .0095, .0080, .0065, .0060, .0060, .0050), .0032, alto=alto_p)
vivo(pata, [(-24, .06), (-30, .20), (-10, .38), (-22, .52)], .0030, .0030, alto=alto_p)
O.espejo(inicio)

# muslera, bolsas y bolsillo: en su pierna izquierda van más abajo
def cubo(g0, g1, b0, b1, h, fondo, mat=CUERO, bi=.0040, **k): O.placa(pata, [(g0, b0), (g1, b0), (g1, b1), (g0, b1)], h, fondo, mat=mat, bisel=bi, redondo=.004, celda=.011, **k)
def muslera(d, bolsas=True):
    O.lienzo(lambda s, t: (lambda g, b: sup_p(g, b, .0036 + .0014 * np.sin(np.pi * A(t))))(A(s) * 360, -.710 + d + .012 * np.sin(np.radians(A(s) * 360 - 40)) + .072 * (A(t) - .5)), 61, 6, .0040, CUERO, cerrado=True)
    m = lambda g, b: sup_p(g, b, .0115); E = [m(98, -.738 + d), m(107, -.738 + d), m(107, -.682 + d), m(98, -.682 + d)]
    for i in range(4): O.tubo([E[i], (E[i] + E[(i + 1) % 4]) / 2, E[(i + 1) % 4]], .0019, 4, CHAPA)
    O.tubo([m(98, -.711 + d), m(102.5, -.711 + d), m(108, -.711 + d)], .0013, 4, CHAPA)
    if bolsas:
        for g0, g1 in ((-6, 36), (42, 80)): cubo(g0, g1, -.855 + d, -.690 + d, .0150, .0260); cubo(g0 - 1, g1 + 1, -.865 + d, -.785 + d, .0400, .0050, bi=.0018); p = sup_p((g0 + g1) / 2, -.795 + d, .034); O.tubo([p, p + uni(p * [1, 1, 0] - H['thigh_r'] * [1, 1, 0]) * .003], [.0040, .0026], 7, CHAPA)
        cubo(-2, 86, -.655 + d, -.350 + d, .0145, .0110, AZUL, .0040); cubo(-4, 88, -.662 + d, -.585 + d, .0265, .0040, NEGRO, .0015); vivo(pata, [(-4, -.660 + d), (88, -.660 + d)], .0050, .0312); vivo(pata, [(40, -.560 + d), (46, -.45 + d), (36, -.37 + d)], .0020, .0262, NEGRO)
O.grupo = 'muslera_r'; inicio = len(O.piezas); muslera(.225); solo_izquierda(inicio); muslera(0.)
q = [sup_p(196, -.665, .010), sup_p(200, -.56, .016), sup_p(196, -.44, .024), sup_p(200, -.32, .030)]; O.tubo(pasa(q, np.linspace(0, 1, 14)), .0085, 4, NEGRO, {'thigh_r': 1.}, ry=.0016, arriba=(0, 1, 0))      # la cinta suelta de la muslera

# ------------------------------------------------------------------ CINTURÓN de chapas y las dos correas que caen por la cadera
O.grupo = 'cinturon'; O.parte = tronco_p; O.peso = {'pelvis': .75, 'spine_01': .25}; Z1, Z0 = 1.086, 1.038; ci = lambda g, z, h: cad.punto(g, z + alza(g), h)
O.lienzo(lambda s, t: ci(vuelta(s), Z1 + (Z0 - Z1) * A(t), .0165 + .0016 * np.sin(np.pi * A(t))), 101, 6, .0050, CUERO, cerrado=True); gg = np.linspace(-180, 180, 101)
for z_ in (Z1 - .003, Z0 + .003): O.tubo(ci(gg, np.full(101, z_), .0190), .0011, 4, VIVO, tapas=False)
def chapa(g0, g1, z0, z1, h, alto_, mat=CHAPA, sesgo=0., bi=.0020): O.placa(cad, [(x, z + float(alza(A([x]))[0])) for x, z in ((g0 + sesgo, z1), (g1 + sesgo, z1), (g1, z0), (g0, z0))], h, alto_, mat=mat, bisel=bi, redondo=.0012, celda=.008)
for c_ in (0,):
    e = 12.; q = lambda g, z, h=0.: ci(c_ + g, z, .0245 + h); chapa(c_ - e, c_ + e, Z0 - .002, Z1 + .002, .0175, .0070); Es = [q(-e + 1.6, Z0 + .002), q(e - 1.6, Z0 + .002), q(e - 1.6, Z1 - .002), q(-e + 1.6, Z1 - .002)]; ce = q(0, (Z0 + Z1) / 2, .0065)
    for i, m_ in enumerate((CHAPA, FACETA, CHAPA, FACETA)): b_ = Es[(i + 1) % 4]; O.pon(A([Es[i], b_, ce]), [(0, 1, 2)] if np.cross(b_ - Es[i], ce - Es[i]) @ (ce - A([0, .015, ce[2]])) > 0 else [(0, 2, 1)], m_)
    for i in (0, 2): O.tubo([Es[i], ce, Es[(i + 2) % 4]], .0010, 4, VIVO)
chapa(180 - 43, 180 + 43, Z0 - .002, Z1 + .002, .0175, .0070); _v = np.linspace(-1, 1, 15); _u = np.degrees(np.arcsin(_v * math.sin(math.radians(39)))); q = lambda g, z: ci(180 + A(g), A(z), .0250)      # la chapa de atrás, curva, con su aspa
for l in (Z0 + .004, Z1 - .004): O.tubo(q(_u, np.full(15, l)), .0015, 4, VIVO)
for l in (-39, 39): O.tubo(q(np.full(3, l), np.linspace(Z0 + .004, Z1 - .004, 3)), .0015, 4, VIVO)
for l in (1, -1): O.tubo(q(_u, (Z0 + Z1) / 2 + l * _v * (Z1 - Z0 - .008) / 2), .0010, 4, VIVO)
for g0 in (23, 29, 58, 116, -23, -29, -58, -116): chapa(g0 - .95, g0 + .95, Z0 - .002, Z1 + .002, .0180, .0040, VIVO, bi=.0012)
for g0 in (43, -43, 95, -95): chapa(g0 - 5.5, g0 + 5.5, Z0 - .004, Z1 + .004, .0180, .0040, CUERO)
O.grupo = 'tirantes_r'; inicio = len(O.piezas); _v, _f, n_ = [], [], 0
for p in O.piezas:
    if p['G'] in ('pantalon', 'pernera_r'): _v += [tuple(q) for q in p['V']]; _f += [tuple(i + n_ for i in f) for f in p['F']]; n_ += len(p['V'])
pant_t = BVHTree.FromPolygons(_v, _f); pt = lambda g, z: ci(g, z, .012); pes_t = {'pelvis': .72, 'thigh_r': .28}
f = correa([pt(35, 1.040), pt(44, 1.012), pt(56, .985), pt(74, .962), pt(98, .950), pt(122, .955), pt(142, .982), pt(153, 1.012), pt(157, 1.040)], .026, h=.0048, pesos=pes_t, arbol=pant_t)
for s0, s1 in ((.010, .200), (.880, .985)): O.lienzo(lambda s, t: f(s0 + (s1 - s0) * A(s), .5 + .46 * (2 * A(t) - 1)) + f.no((s0 + s1) / 2) * .0040, 9, 5, .0030, CHAPA, pes_t); [O.tubo([f(x, .06) + f.no(x) * .0062, f(x, .5) + f.no(x) * .0072, f(x, .94) + f.no(x) * .0062], .0016, 4, VIVO, pes_t) for x in (s0 + .004, (s0 * .45 + s1 * .55), s1 - .004)]
O.tubo(f(np.linspace(.2, .88, 40), np.full(40, .03)) + f.no(.5) * .0008, .0016, 4, VIVO, pes_t); O.espejo(inicio)

# ------------------------------------------------------------------ BOTAS altas de suela gruesa: tacón azul, dos correas, vuelta caída en el tobillo y puntera de chapa
O.grupo = 'bota_r'; O.parte = pierna_p; O.peso = 'cuerpo'; inicio = len(O.piezas)
al_b = lambda g, b: curva(b, [(.44, .0085), (.60, .0105), (.80, .0120), (1.0, .0100)])
O.lienzo(lambda s, t: pata.punto(A(s) * 360, .46 + .54 * A(t), al_b(0, .46 + .54 * A(t))), 57, 26, .0036, CUERO, cerrado=True)
def bandab(b0, b1, h, mat=CUERO, ab=.0020): O.lienzo(lambda s, t: (lambda b: pata.punto(A(s) * 360, b, al_b(0, b) + h + ab * np.sin(np.pi * A(t))))(b0 + (b1 - b0) * A(t)), 57, 6, .0050, mat, 'cuerpo', cerrado=True)
en_b = lambda pts, h, alto_, mat, bi=.0016: O.placa(pata, pts, h, alto_, mat=mat, bisel=bi, redondo=.0012, celda=.007, pesos='cuerpo')
bandab(.500, .520, .0030)
for g0, g1 in ((-22, 48), (132, 202)): en_b([(g0, .525), (g1, .525), (g1, .600), (g0, .580)], .0110, .0024, AZUL)
for b0, b1 in ((.610, .690), (.745, .825)):
    bandab(b0, b1, .0050)
    for g0 in (18, 148): en_b([(g0 - 11, b0 - .006), (g0 + 11, b0 - .006), (g0 + 11, b1 + .006), (g0 - 11, b1 + .006)], .0170, .0100, CUERO, .0040); en_b([(g0 - 5, b0 + .016), (g0 + 5, b0 + .016), (g0 + 5, b1 - .016), (g0 - 5, b1 - .016)], .0272, .0016, NEGRO, .0008)
en_b([(68, .515), (90, .528), (112, .515), (92, .625), (88, .625)], .0185, .0040, CHAPA, .0020); vivo(pata, [(90, .52), (90, .66), (90, .80), (90, .94)], (.0050, .0024, .0020, .0020), .0165)
en_b([(-90, .515), (-70, .528), (-50, .515), (-68, .640), (-72, .640)], .0185, .0040, CHAPA, .0020); vivo(pata, [(-70, .66), (-72, .80), (-76, .92)], .0018, .0165)
def vuelta_b(s, t):                                         # caña doblada que cae en pico a los lados y se abre por delante
    g = A(s) * 360; t = A(t); pico = .075 * np.abs(np.cos(np.radians(g)))**1.4 - .040 * G(lado180(g - 90), 0, 30); b = .835 + (.150 + pico) * t; bb = np.minimum(b, .99); P = pata.punto(g, bb, .0150 + .0055 * np.sin(np.pi * np.clip(t * .8 + .1, 0, 1)) + .0050 * t + dobla(g, b, [(30, .86, 100, .97, .05, .006), (150, .87, 200, .98, .05, .006), (250, .86, 310, .98, .05, .006)], .0023)); return P - ARRIBA * ((b - bb) * .43)[..., None]
O.lienzo(vuelta_b, 73, 16, .0045, CUERO, cerrado=True); O.tubo(vuelta_b(np.linspace(0, 1, 73), np.ones(73)), .0030, 5, CUERO, tapas=False)
SU, TA = .027, .044                                         # grueso de la suela y del tacón: el pie queda por dentro, más arriba
def zapato(g, b):
    """bota de puntera ancha y roma, alzada sobre la suela"""
    k = np.clip(b, .075, .90); en = lambda x: np.interp(x, [0, .25, .5, .75, 1], [H['foot_r'][0]] + [xpie(ytalon + largo * v) for v in (.25, .5, .75, 1)]); d = pie.punto(g, k, .0105) - np.stack([en(k), ytalon + largo * k, np.full(g.shape, .030)], -1)
    techo = curva(b, [(-.06, .094), (.10, .104), (.34, .092), (.52, .070), (.70, .054), (.88, .046), (1.0, .040), (1.08, .032), (1.14, .012)]); ancho = np.where(b < .075, np.sqrt(np.clip(1 - ((.075 - b) / .125)**2, 0, 1)), np.where(b < .84, curva(b, [(.075, 1.0), (.60, 1.04), (.84, 1.06)]), 1.06 * np.clip(1 - ((b - .84) / .30)**2.4, 0, 1)**.5))
    d[..., 0] *= ancho; d[..., 2] = np.where(d[..., 2] > 0, d[..., 2] * np.clip(techo / np.maximum(d[..., 2].max(-1, keepdims=True), .004), .12, 1.6), d[..., 2]); Q = np.stack([en(b), ytalon + largo * b, np.full(g.shape, .030)], -1) + d; Q[..., 2] = np.maximum(Q[..., 2], SU - .004); return Q
zap = Forma(pie_p, zapato, .02, 1.09, lambda b: np.stack([np.full(b.shape, H['ball_r'][0]), ytalon + largo * b, np.full(b.shape, .036)], -1))
O.parte = pie_p; O.lienzo(lambda s, t: zapato(s * -360, -.045 + 1.183 * (1 - (1 - A(t))**1.7)), 57, 56, .003, CUERO, cerrado=True); _b = zapato(np.linspace(0, 1, 56, endpoint=False) * -360, np.full(56, 1.138)); [O.pon(_b, [f_], CUERO, 'cuerpo') for f_ in (tuple(range(56)), tuple(range(56))[::-1])]      # la puntera, tapada
def planta(b0, b1, z0, z1, mat=CUERO, k0=1.0, k1=1.04):
    """suela o tacón: el contorno del zapato entre dos cortes, macizo"""
    L_ = []
    for l, orden in ((1, 1), (-1, -1)): t = np.linspace(b0, b1, 14)[::orden]; B = zapato(*np.meshgrid(np.linspace(.05, .95, 61) * -360, t)); L_ += [B[j, (B[j, :, 0] * l).argmin()][:2] for j in range(14)]
    L_ = A(L_); m_ = L_.mean(0); n = len(L_); V = np.concatenate([np.c_[m_ + (L_ - m_) * q, np.full(n, z)] for q, z in ((k0 * .98, z0), (k0, z0 + .002), (k1, z1 - .003), (k1 * .985, z1))]); F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(3) for i in range(n)] + [tuple(range(n))[::-1], tuple(3 * n + i for i in range(n))]; O.pon(V, F if area(L_) > 0 else [f[::-1] for f in F], mat, 'foot_r' if b1 < .5 else 'cuerpo')
planta(.34, 1.115, .010, SU + .003); planta(-.046, .285, .009, TA, AZUL, 1.05, 1.08)
for k in range(7): planta(.36 + .108 * k, .36 + .108 * k + .078, .0, .012, CUERO, .97, .99)
for k in range(3): planta(-.040 + .108 * k, -.040 + .108 * k + .084, .0, .011, AZUL, .97, .99)
planta(.285, .40, SU - .004, TA - .004, CHAPA, .96, 1.0)
chz = lambda pts, h, alto_, mat, bi=.0018: O.placa(zap, pts, h, alto_, mat=mat, bisel=bi, redondo=.001, celda=.007, pesos='cuerpo')
_S, _T = np.meshgrid(np.linspace(-72, 72, 41), np.linspace(0, 1, 12)); _B = .615 + .135 * _T - .030 * np.cos(np.radians(_S)); _G = zapato(_S, _B); _n = uni(np.cross(zapato(_S + 1, _B) - zapato(_S - 1, _B), zapato(_S, _B + .01) - zapato(_S, _B - .01))); _n = _n * np.sign(np.mean(_n[:, 20, 2])); _G = _G + _n * .0052
O.lienzo(lambda s, t: _G[np.rint(A(t) * 11).astype(int), np.rint(A(s) * 40).astype(int)], 41, 12, .0070, AZUL, 'cuerpo')
vivo(zap, [(0, .36), (0, .47), (0, .60)], (.0024, .0080, .0060), .0016); [vivo(zap, [(l * 30, .40), (l * 26, .50), (l * 30, .60)], .0014, .0014) for l in (1, -1)]
vivo(zap, [(-72, .80), (-36, .845), (0, .858), (36, .845), (72, .80)], .0022, .0010, curvo=True)
_xm = float(zapato(A([0.]), A([1.04]))[0, 0]); yp = float(zapato(A([0.]), A([1.115]))[0, 1]); X = A([-1, 1.]); q = lambda x, y, z: A([_xm + x, yp + y, z])      # la chapa de la puntera, en bisel
V = A([q(-.030, .008, .003), q(.030, .008, .003), q(.020, .003, SU + .008), q(-.020, .003, SU + .008), q(-.028, -.007, .003), q(.028, -.007, .003), q(.017, -.0065, SU + .006), q(-.017, -.0065, SU + .006)]); O.pon(V, [(0, 1, 5, 4), (4, 5, 6, 7), (7, 6, 2, 3), (1, 2, 6, 5), (0, 4, 7, 3), (0, 3, 2, 1)], CHAPA, {'ball_r': 1.}); O.tubo([V[4], V[7], V[6], V[5]], .0010, 4, VIVO, {'ball_r': 1.})
_xe, _ta = H['foot_r'][0], ytalon + largo * .02              # la bota de la lámina es más corta y estrecha que el pie de este cuerpo: encoge hacia el talón, y nada en la caña
for p in O.piezas[inicio:]: v = A(p['V']); w = 1 - paso(v[:, 2], .085, .165); eje = _xe + (H['ball_r'][0] - _xe) * np.clip((v[:, 1] - H['foot_r'][1]) / (H['ball_r'][1] - H['foot_r'][1]), 0, 2); v[:, 0] = v[:, 0] + (eje - v[:, 0]) * .07 * w; v[:, 1] = v[:, 1] + (_ta - v[:, 1]) * .125 * w; p['V'] = v
O.espejo(inicio)

# ------------------------------------------------------------------ DERKINIG: mandoble con guarda de dragón. Trazos en píxeles de su vista recta en la lámina
K = Obra(C); K.grupo = 'katana'; K.peso = 'hand_r'; K.parte = brazo_p
DK = json.load(open(os.path.join(RAIZ, 'recursos', 'caras', 'derkinig_hoja.json')))
def derkinig(E=.0013, Y0=540., X0=84.):
    """Origen en el puño; la hoja sube por +Z y el filo mira a -Y"""
    yz = lambda q: np.stack([(A(q)[..., 0] - X0) * E, (A(q)[..., 1] - Y0) * E], -1)
    def gema(px, hx, mat, b=5., canto=.12, x0=0.):
        """bloque de contorno libre tallado en facetas, igual por las dos caras. `b`: ancho del chaflán, en píxeles"""
        q = yz(px); q = q if area(q) > 0 else q[::-1]; m = len(q); a_, d_ = uni(np.roll(q, 1, 0) - q), uni(np.roll(q, -1, 0) - q); no_ = np.stack([-d_[:, 1], d_[:, 0]], 1) + np.stack([a_[:, 1], -a_[:, 0]], 1); no_ = uni(no_); r = np.full(m, b * E)
        for i in range(m):                                  # en las puntas el chaflán no puede cruzarse
            for j in range(m):
                if j in (i, (i - 1) % m): continue
                s0, s1 = q[j], q[(j + 1) % m]; M = np.stack([no_[i], s0 - s1], 1)
                if abs(np.linalg.det(M)) < 1e-12: continue
                t, u = np.linalg.solve(M, s0 - q[i])
                if t > 1e-9 and 0 <= u <= 1: r[i] = min(r[i], t * .42)
        i_ = q + no_ * r[:, None]; an = [np.c_[np.full(m, x + x0), p_] for x, p_ in ((-hx, i_), (-hx * canto, q), (hx * canto, q), (hx, i_))]; K.pon(np.concatenate(an), [(j * m + i, j * m + (i + 1) % m, (j + 1) * m + (i + 1) % m, (j + 1) * m + i) for j in range(3) for i in range(m)] + [tuple(range(m))[::-1], tuple(3 * m + i for i in range(m))], mat)
    ov = lambda y, rx, ry, n=10: np.stack([rx * np.cos(np.arange(n) / n * math.tau), ry * np.sin(np.arange(n) / n * math.tau), np.full(n, (y - Y0) * E)], 1)
    def lof(an, mat): n = len(an[0]); m = len(an); K.pon(np.concatenate(an), [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(m - 1) for i in range(n)] + [tuple(range(n))[::-1], tuple((m - 1) * n + i for i in range(n))], mat)
    # puño con escamas y red de cordón rojo
    an = []
    for i, y in enumerate(np.arange(388, 618, 8.)): k = 1 + .10 * (i % 2) + .25 * float(paso(y, 580, 612)) + .12 * float(1 - paso(y, 392, 412)); an.append(ov(y, .0150 * k, .0190 * k))
    lof(an, CUERO)
    for l in (1, -1):
        for f0 in (0, math.pi): t = np.linspace(0, 1, 70); y = 402 + 186 * t; w = l * t * math.tau * 2.6 + f0; K.tubo(np.stack([.0172 * np.cos(w), .0216 * np.sin(w), (y - Y0) * E], 1), .0016, 4, GRANATE)
    # pomo
    gema([(79, 326), (96, 362), (92, 392), (66, 392), (62, 362)], .024, ACERO, 9); gema([(63, 351), (50, 380), (60, 393), (57, 407), (68, 396), (72, 368)], .011, ACERO, 4); gema([(98, 349), (113, 376), (104, 388), (108, 404), (97, 396), (88, 366)], .011, FACETA, 4); gema([(81, 354), (91, 370), (82, 390), (72, 370)], .0275, NEON, 5)
    # hoja: por filas, de filo a filo
    LO, LI, RO, RI = (DK[k] for k in ('LO', 'LI', 'RO', 'RI'))
    en = lambda T, y: np.interp(y, *A(T).T); ys = np.unique(np.r_[[y for T in (LO, LI, RO, RI) for y, _ in T], np.arange(700, 1317, 14.)]); ce = lambda y: (en(LI, y) + en(RI, y)) / 2 - 3; grueso = lambda y: .0135 * np.interp(y, [700, 1000, 1281, 1318], [1., .80, .30, .06])
    def corte(y): lo, li, ro, ri, c_ = en(LO, y), en(LI, y), en(RO, y), en(RI, y), ce(y); g = grueso(y); return [(lo, 0.), (li, g * .72), (li + (c_ - li) * .55, g * .84), (c_, g * .62), (ri + (c_ - ri) * .50, g), (ri, g * .72), (ro, 0.)]      # canal hondo en el centro
    m = 12; an = []
    for y in ys: q = corte(y); lazo = [(x, h) for x, h in q] + [(x, -h) for x, h in q[-2:0:-1]]; an.append(np.array([[h, (x - X0) * E, (y - Y0) * E] for x, h in lazo]))
    F, MM = [], []
    for j in range(len(ys) - 1):
        ym = (ys[j] + ys[j + 1]) / 2
        for i in range(m): F.append((j * m + i, j * m + (i + 1) % m, (j + 1) * m + (i + 1) % m, (j + 1) * m + i)); MM.append((PORCELANA if ym > 806 else ACERO) if i in (0, 11) else (PORCELANA if ym > 784 else ACERO) if i in (5, 6) else ACERO)
    F += [tuple(range(m))[::-1], tuple((len(ys) - 1) * m + i for i in range(m))]; MM += [ACERO, PORCELANA]; V = np.concatenate(an); T_ = np.array([f[:3] for f in F[:-2]], int); s_ = np.sum(np.cross(V[T_[:, 1]] - V[T_[:, 0]], V[T_[:, 2]] - V[T_[:, 0]]) * (V[T_[:, 0]] * [1, 0, 0])); K.pon(V, F if s_ > 0 else [f[::-1] for f in F], MM)
    def alt(x, y): q = corte(y); return float(np.interp(x, [p_[0] for p_ in q], [p_[1] for p_ in q]))
    def pinta(poli, mat, h=.0010, base=None):
        """mancha de contorno libre pegada a las dos caras de la hoja"""
        b = []; P = A(poli)
        for p_, q_ in zip(P, np.roll(P, -1, 0)): n = max(1, int(np.linalg.norm(q_ - p_) / 6)); b += [p_ + (q_ - p_) * k / n for k in range(n)]
        b = A(b); ve, _, ca, *_ = delaunay_2d_cdt([Vector(p_) for p_ in b], [], [list(range(len(b)))], 1, 1e-4); q = A([v[:] for v in ve]); al = A([alt(x, y) if base is None else base for x, y in q]) + h
        for l in (1, -1): V = np.c_[l * al, yz(q)]; f0 = [tuple(f) for f in ca]; s_ = np.cross(V[f0[0][1]] - V[f0[0][0]], V[f0[0][2]] - V[f0[0][0]])[0] * l; K.pon(V, f0 if s_ > 0 else [f[::-1] for f in f0], mat)
    for q in DK['grietas']: pinta(q, NEON, .0012)      # las grietas, calcadas
    # guarda: la cara del dragón, en bloques calcados del dibujo grande: (medio grueso, material, chaflán)
    for k, (hx, mat, b) in dict(cara=(.034, ACERO, 13), pico_a=(.020, FACETA, 6), pico_b=(.020, ACERO, 6), cuerno_a=(.017, ACERO, 6), cuerno_b=(.022, FACETA, 6), cuerno_c=(.022, ACERO, 6), cuerno_d=(.017, FACETA, 6), ala_a=(.012, GRANATE, 4), ala_b=(.012, GRANATE, 4),
                                ceja_a=(.038, GRANATE, 5), ceja_b=(.038, GRANATE, 5), hocico=(.043, FACETA, 6), ojo_a=(.0412, HOJA, 4), ojo_b=(.0412, HOJA, 4)).items(): gema(DK['guarda'][k], hx, mat, b)
derkinig(); _e = .0013; K.recta = (os.path.join(RAIZ, 'recursos', 'caras', 'derkinig_hoja.png'), ((-35 - 84) * _e, (318 - 540) * _e, (160 - 84) * _e, (1328 - 540) * _e))      # el color, del dibujo grande enderezado (derkinig_grietas.mjs)

# ------------------------------------------------------------------ CUERPO: la camiseta es la propia piel teñida; el antebrazo izquierdo, al aire
_dz = _ojo - 1.7312; OREJA = dict(delante=(.0690, -.0560), detras=(.0820, -.0230), z0=1.6880 + _dz, alto=.0470); BORDE = [(y, z + _dz) for y, z in ((-.1480, 1.6415), (-.1200, 1.6470), (-.0920, 1.6560), (-.0650, 1.6680), (-.0540, 1.6780), (-.0510, 1.6900))]
viste_cuerpo(lambda z, g, de: de('lowerarm') & (g < 0), entra=.0, traje=CAMISA, tapa_pelo=lambda tapa, ga: (tapa < 40) | (ga > 118) & (tapa < 98), guante=lambda z, g, de: de('hand', 'index', 'middle', 'ring', 'pinky', 'thumb', 'ik_hand'),
             quita=lambda z, de: de('ball', 'foot') | de('calf') & (z < .40), molde=dict(fino=.94, pomulo=.7, nariz=.70, labios=.45, mejilla=.0, barbilla=dict(sube=.0030, ancho=[(0, .0060), (.0035, .0125), (.009, .0205), (.016, .0285), (.024, .0365), (.032, .0430)])), orejas=OREJA, borde=BORDE, quijada_=[tuple(b) for b in BORDE])
for p in O.piezas:                                          # la base del cuello también es camiseta: por los hombros no asoma piel
    if p['G'] == 'traje':
        for k, f in enumerate(p['F']):
            if p['M'][k] == PIEL and A(p['V'])[list(f)].mean(0)[2] < 1.598: p['M'][k] = CAMISA if abs(A(p['V'])[list(f)].mean(0)[0]) < .17 or A(p['V'])[list(f)].mean(0)[2] > 1.40 else PIEL
_l = lambda n: os.path.join(RAIZ, 'recursos', 'laminas', n); O.dibujos = dict(L=L, pie=cl.Lamina(_l('ren_derkinig_pie.json'), H, {b.name: b.parent.name if b.parent else None for b in rig.data.bones}), imagen=_l('ren_derkinig_pintura.png'), clases=_l('ren_derkinig_clases.png'), ancho=1024, alto=1536, espalda=(763., .00292), lado=(890., 1003., 707., 1442.),
    mates=dict(tela='azul', carmin='negro', cinta='negro', traje='negro', mimbre='negro', cuero='negro', pelo='pelo', piel='piel'))      # el color de las telas, del pelo y de los brazos sale de los tres dibujos de la lámina
