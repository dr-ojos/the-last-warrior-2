"""Lo común a todas las armaduras: el cuerpo que se viste, sus patrones y las piezas que comparten los diseños. Lo carga armadura.py."""
import argparse, math, os, sys, time
import bpy, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from armadura_kit import *

RAIZ = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
p = argparse.ArgumentParser(prog='armadura'); p.add_argument('nombre'); p.add_argument('--cuerpo', default='guerrero'); p.add_argument('--diseno', default='ronin', choices=('ronin', 'shinobi', 'kitsune', 'kurogane', 'rai', 'xiake', 'errante', 'ren', 'kira', 'derkinig', 'verdugo')); p.add_argument('--color', default='1fe9d8')
p.add_argument('--textura', type=int, default=4096); p.add_argument('--sin-hornear', action='store_true'); p.add_argument('--rico', action='store_true', help='con --sin-hornear: guarda la prueba con los materiales de verdad, para verla en Cycles'); p.add_argument('--manto', action='store_true', help='láminas rotas que cuelgan por la espalda'); p.add_argument('--salida', default=os.path.join(RAIZ, 'salida'))
a = p.parse_args(sys.argv[sys.argv.index('--') + 1:]); reloj = time.time(); azar = np.random.default_rng(7)
if a.nombre == a.cuerpo or a.nombre in ('guerrero', 'guerrera'): raise SystemExit('Ese nombre pisaría un cuerpo base. Elige otro.')
origen = a.cuerpo if a.cuerpo.endswith('.blend') else os.path.join(RAIZ, 'salida', 'personajes', a.cuerpo + '.blend'); a.cuerpo = os.path.basename(origen)[:-6]
if not os.path.exists(origen): raise SystemExit(f'No existe {origen}. Crea ese cuerpo con «sh taller.sh personaje {a.cuerpo}».')
bpy.ops.wm.open_mainfile(filepath=origen)
cuerpo, rig = bpy.data.objects[a.cuerpo], bpy.data.objects[a.cuerpo + '_rig']
nombres = [g.name for g in cuerpo.vertex_groups]; W = np.zeros((len(cuerpo.data.vertices), len(nombres)))
for v in cuerpo.data.vertices:
    for g in v.groups: W[v.index, g.group] = g.weight
if 'thigh_twist_01_r' not in rig.data.bones or 'Sword_Idle' not in bpy.data.actions: raise SystemExit(f'{a.cuerpo} es de una versión anterior, sin huesos de torsión ni animaciones. Genera uno nuevo con «sh taller.sh personaje <otro nombre>» y usa ese.')
H = {b.name: A(b.head_local) for b in rig.data.bones}; COLA = {b.name: A(b.tail_local) for b in rig.data.bones}
C = Cuerpo([v.co[:] for v in cuerpo.data.vertices], [tuple(f.vertices) for f in cuerpo.data.polygons], W, nombres, H); O = Obra(C)
DEDOS = ('index', 'middle', 'ring', 'pinky', 'thumb')
FRENTE, FUERA, ARRIBA = A([0, -1, 0]), A([-1, 0, 0]), A([0, 0, 1])

# Las alturas de este archivo son las del guerrero. zc las lleva a las articulaciones de cada cuerpo, y zi al revés
REF = dict(foot_r=.07559, calf_r=.52949, pelvis=1.00033, spine_01=1.08855, spine_03=1.21544, clavicle_r=1.49514, neck_01=1.57208, head=1.67258)
alturas = A([(0, 0)] + [(z, H[n][2]) for n, z in REF.items()] + [(1.83003, C.V[:, 2].max())])
if 'rostro' in rig: r_ = A(list(rig['rostro'])).reshape(-1, 2); alturas = np.concatenate([alturas[(alturas[:, 0] < r_[0, 0]) | (alturas[:, 0] > r_[-1, 0])], r_]); alturas = alturas[np.argsort(alturas[:, 0])]      # cuerpo a medida de una lámina (medidas.py)
zc = lambda z: np.interp(z, alturas[:, 0], alturas[:, 1]); zi = lambda z: np.interp(z, alturas[:, 1], alturas[:, 0])
kh, kc = abs(H['upperarm_r'][0]) / .21688, abs(H['thigh_r'][0]) / .11225                    # ancho de hombros y de cadera frente a los del guerrero
kb = float(np.linalg.norm(H['lowerarm_r'] - H['upperarm_r'])) / .27270; kt = H['foot_r'][2] / .07559
eje_v = lambda z0, z1, y: [(z, (0, y(z), float(zc(z)))) for z in np.linspace(z0, z1, 12)]

# ------------------------------------------------------------------ patrones del cuerpo
tronco_p, brazo_p, pierna_p = C.parte('spine', 'pelvis', 'clavicle', 'thigh', 'neck'), C.parte('upperarm', 'lowerarm', 'hand', 'clavicle', lado='r'), C.parte('thigh', 'calf', lado='r')
hombro_p, cabeza_p, pie_p = C.parte('upperarm', 'clavicle', 'spine_03', lado='r'), C.parte('head', 'neck'), C.parte('foot', 'ball', 'calf', lado='r')
z_ = lambda n: H[n][2]
torso = Cilindro(tronco_p, eje_v(.86, 1.52, lambda z: float(np.interp(z, (1.1, 1.3, 1.52), (.012, .020, .012)))), FRENTE, FUERA, .88, 1.50, tope=.30, suaviza=(6, .012), planos=(0, 0, 1), na=180, nb=110)
fuera_brazo = uni(np.cross(COLA['upperarm_r'] - H['upperarm_r'], FRENTE)); fuera_brazo = fuera_brazo * np.sign(-fuera_brazo[0])
brazo = Cilindro(brazo_p, [(0, H['upperarm_r']), (1, H['lowerarm_r'])], fuera_brazo, FRENTE, -.1, 1.02, tope=.13, suaviza=(8, .010))
pulgar = H['index_01_r'] - H['pinky_01_r']; dorso = np.cross(H['middle_01_r'] - H['hand_r'], pulgar); dorso = uni(dorso * np.sign(np.dot(dorso, fuera_brazo)))
ante = Cilindro(brazo_p, [(0, H['lowerarm_r']), (1, H['hand_r'])], dorso, pulgar, -.06, 1.06, tope=.10, suaviza=(8, .010))
mano = Cilindro(C.parte('hand', 'index_01', 'middle_01', 'ring_01', 'pinky_01', lado='r'), [(0, H['hand_r']), (1, (H['middle_01_r'] + H['ring_01_r']) / 2)], dorso, pulgar, -.1, 1.25, tope=.09, suaviza=(8, .005))
muslo = Cilindro(pierna_p, [(0, H['thigh_r']), (1, H['calf_r'])], FUERA, FRENTE, .0, 1.12, tope=.17, suaviza=(8, .012))
pierna = Cilindro(pierna_p, [(-1, H['thigh_r']), (0, H['calf_r']), (1, H['foot_r'])], FUERA, FRENTE, -.14, 1.0, tope=.14, suaviza=(8, .012))
torso_l = Cilindro(tronco_p, eje_v(.86, 1.52, lambda z: float(np.interp(z, (1.1, 1.3, 1.52), (.012, .020, .012)))), FRENTE, FUERA, .88, 1.50, tope=.30, suaviza=(13, .026), planos=(0, 0, 1), na=180, nb=110)
hombro = Esfera(hombro_p, H['upperarm_r'], fuera_brazo + ARRIBA * .12, FRENTE, .085, .235, tope=.22, suaviza=.012); hombro.a /= 1.16 * kb; hombro.b /= 1.16 * kb      # la hombrera de la lámina es grande
yugo = Esfera(C.parte('spine', 'clavicle', 'neck', 'upperarm'), (0, 0, zc(1.495) - .135 * kh), ARRIBA, FUERA, .16 * kh, .30 * kh, tope=.35, suaviza=.012); yugo.a /= kh; yugo.b /= kh
cuello = Cilindro(cabeza_p, [(1.50, (0, .012, zc(1.50))), (1.66, (0, -.030, zc(1.66)))], FRENTE, FUERA, 1.515, 1.64, tope=.10, suaviza=(8, .008))
cara = Cilindro(cabeza_p, [(1.55, (0, -.035, zc(1.55))), (1.83, (0, -.035, zc(1.83)))], FRENTE, FUERA, 1.585, 1.80, tope=.17, suaviza=(8, .009), planos=(0, 0, 1), na=180, nb=90)
ytalon, ypunta = C.V[pie_p.cuerpo.W[:, [nombres.index('foot_r'), nombres.index('ball_r')]].sum(1) > .5][:, 1].max(), C.V[C.V[:, 2] < .05][:, 1].min()
ytob = ytalon - .0440 * (ytalon - ypunta) / .27318; xpie = lambda y: float(np.interp(-y, [-ytalon, .143, -ypunta], [H['foot_r'][0], H['ball_r'][0], COLA['ball_r'][0]]))
pie = Cilindro(pie_p, [(k, (xpie(y), y, .040)) for k, y in ((k, ytalon + (ypunta - ytalon) * k) for k in (0, .25, .5, .75, 1))], ARRIBA, FUERA, .06, .95, tope=.12, suaviza=(10, .010), planos=(0, 1, 0))

# ------------------------------------------------------------------ paños que cuelgan de la cintura
def reparto(g0, g1, z, campo=torso):
    """grados que avanzan parejos en metros por el contorno del cuerpo, para que todas las láminas midan igual"""
    g = np.linspace(g0, g1, 90); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(campo.punto(g, np.full(90, z)), axis=0), axis=1))]; d /= d[-1]
    def f(s): s = A(s); return np.interp(s, d, g) + np.minimum(s, 0) * (g1 - g0) + np.maximum(s - 1, 0) * (g1 - g0)
    return f
def pesa_falda(V):
    t = np.clip((1.06 - zi(V[:, 2])) / .50, 0, 1); m = .82 * paso(t, .05, .75); d = paso(-V[:, 0], -.075, .075); r = np.zeros((len(V), len(nombres))); r[:, nombres.index('pelvis')] = 1 - m; r[:, nombres.index('thigh_r')] = m * d; r[:, nombres.index('thigh_l')] = m * (1 - d); return r
ang = np.radians(np.arange(360)); normal_c = np.stack([-np.sin(ang), -np.cos(ang)], 1); contorno = torso.punto(np.arange(360), 1.045)[:, :2]
apoyo = (contorno @ normal_c.T).max(0); apoyo = np.real(np.fft.ifft(np.fft.fft(apoyo) * np.exp(-(np.fft.fftfreq(360) * 360 / 9)**2))); borde_c = normal_c * apoyo[:, None] + np.stack([-np.cos(ang), np.sin(ang)], 1) * np.gradient(np.r_[apoyo[-1], apoyo, apoyo[0]], math.radians(1))[1:-1, None]
class Cintura:                                             # la cadera sin hendiduras: los paños nunca se cruzan
    def _en(s, T, g): g = A(g) % 360; i = np.floor(g).astype(int); return T[i % 360] + (T[(i + 1) % 360] - T[i % 360]) * (g - i)[..., None]
    def punto(s, g, z=0, h=0): q = s._en(borde_c, g); return np.concatenate([q, np.zeros(q.shape[:-1] + (1,))], -1)
    def normal(s, g, z=0): q = s._en(normal_c, g); return uni(np.concatenate([q, np.zeros(q.shape[:-1] + (1,))], -1))
cintura = Cintura()
def falda(g0, g1, largo, base, vuelo, pliegue=0., ondas=5., fase=0., z0=1.062):
    """paño que cuelga de la faja. `largo` puede depender de s"""
    medida = reparto(g0, g1, 1.045, cintura)
    def f(s, t, h=0.):
        s, t = np.broadcast_arrays(A(s), A(t)); g = medida(s); P = cintura.punto(g); n = cintura.normal(g); L = largo(s) if callable(largo) else largo; caida = np.clip(1.4 * t, 0, 1); lat = np.sin(np.radians(g))**2
        o = np.sin(s * ondas * math.tau + fase) + .35 * np.sin(s * ondas * 2.3 * math.tau + fase * 2 + 2 * t); o = np.sign(o) * np.abs(o)**.8
        return P * [1, 1, 0] + zc(z0 - L * t)[..., None] * ARRIBA + n * (base + (.012 + .022 * lat) * caida + vuelo * t**1.4 + pliegue * paso(t, 0, .7) * o + h)[..., None]
    return f

# ------------------------------------------------------------------ pantalón, calzado y katanas
def pantalon(s, t):
    g = s * 360; b = .02 + 1.03 * t; r = np.radians(g); bulto = curva(b, [(0, .004), (.25, .016), (.60, .050), (.86, .064), (.97, .034), (1.05, .009)]); pl = .0065 * np.sin(r * 7 + 3 * t) + .0040 * np.sin(r * 12 - 5 * t + 1) + .0045 * np.sin(b * 38 + 2.2 * np.sin(r * 2)) * paso(b, .60, .95); return muslo.punto(g, b, bulto + pl * paso(b, .1, .6) * (1 - .6 * paso(b, .95, 1.05)))
largo = ypunta - ytalon
def bota(g, b):
    """caña ceñida, empeine en pendiente y puntera afilada; b va del talón (0) a la punta (1)"""
    k = np.clip(b, .075, .90); en = lambda x: np.interp(x, [0, .25, .5, .75, 1], [H['foot_r'][0]] + [xpie(ytalon + largo * v) for v in (.25, .5, .75, 1)]); d = pie.punto(g, k, .0075) - np.stack([en(k), ytalon + largo * k, np.full(g.shape, .030)], -1)
    techo = curva(b, [(-.06, .066), (.10, .088), (.34, .082), (.52, .058), (.72, .030), (.90, .016), (1.16, .004)]); ancho = np.where(b < .075, np.sqrt(np.clip(1 - ((.075 - b) / .125)**2, 0, 1)), curva(b, [(.075, 1), (.60, 1.0), (.80, .90), (.95, .62), (1.08, .27), (1.17, .03)]))
    d[..., 0] *= ancho; d[..., 2] = np.where(d[..., 2] > 0, d[..., 2] * np.minimum(1, techo / np.maximum(d[..., 2].max(-1, keepdims=True), .004)), d[..., 2]); Q = np.stack([en(b), ytalon + largo * b, np.full(g.shape, .030)], -1) + d; Q[..., 2] = np.maximum(Q[..., 2], .010 + .010 * paso(b, .85, 1.17)); return Q
calzado = Forma(pie_p, bota, .02, 1.12, lambda b: np.stack([np.full(b.shape, H['ball_r'][0]), ytalon + largo * b, np.full(b.shape, .022)], -1))
def pon_suela(mat=MECA):
    suela = []
    for l, orden in ((1, 1), (-1, -1)):
        t = np.linspace(.0, 1, 22)[::orden]; s = np.linspace(.05, .95, 91); B = bota(*np.meshgrid(s * -360, -.045 + 1.21 * t)); suela += [B[j, (B[j, :, 0] * l).argmin()][:2] for j in range(22)]
    suela = A(suela)[np.r_[0:22, 23:43]]; med = suela.mean(0); fuera_s = lambda k: med + (suela - med) * k; n = len(suela); V = np.concatenate([np.c_[fuera_s(q), np.full(n, z)] for q, z in ((.97, .0), (1.03, .004), (1.035, .014), (1.0, .018))]); F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(3) for i in range(n)] + [tuple(range(n))[::-1], tuple(3 * n + i for i in range(n))]; ar = area(suela); O.pon(V, F if ar > 0 else [f[::-1] for f in F], mat)
def katana(O, M, pesos, hoja=None, funda=None, L=.74):
    """Con el origen en el centro del puño, la hoja sube por +Z y el filo mira a -Y, igual que arma.py"""
    M = A(M); T = lambda q: A(q) @ M[:3, :3].T + M[:3, 3]; G = .125; comba = lambda z: .045 * (A(z) - G)**2 * (A(z) > G) / L**2 * 1.0
    def lof(anillos, mat, tapas=True): n = len(anillos[0]); V = np.concatenate([T(r) for r in anillos]); m = len(anillos); F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(m - 1) for i in range(n)]; F += [tuple(range(n))[::-1], tuple((m - 1) * n + i for i in range(n))] if tapas else []; O.pon(V, F, mat, pesos)
    ov = lambda z, rx, ry, n=14, y=0.: np.stack([rx * np.cos(np.arange(n) / n * math.tau), y + ry * np.sin(np.arange(n) / n * math.tau), np.full(n, z)], 1)
    lof([ov(z, .0118 - .0012 * math.cos(z * 11), .0165 - .0012 * math.cos(z * 11)) for z in np.linspace(-G + .008, G - .012, 9)], MECA); lof([ov(-G - .006, .0095, .014), ov(-G, .0138, .0190), ov(-G + .016, .0138, .0190), ov(-G + .018, .0120, .0172)], PLACA)
    for lado in (1, -1):
        r = []
        for i in range(97): t = lado * math.tau * 4 * i / 96; z = -G + .022 + (2 * G - .050) * i / 96; k = 1.10 + .04 * math.cos(2 * t + (0 if lado > 0 else math.pi)); x, y = .0118 * k * math.cos(t), .0165 * k * math.sin(t); r.append(A([(x, y, z - .0062), (x * 1.15, y * 1.15, z - .003), (x * 1.15, y * 1.15, z + .003), (x, y, z + .0062)])[::lado])
        lof(r, TELA, False)
    lof([ov(G - .021, .0135, .0185), ov(G - .009, .0148, .0200)], PLACA)
    for z0, z1, r0, m in ((G - .009, G - .001, .040, PLACA),): lof([ov(z0, r0 * .92, r0, 32), ov(z0 + .0015, r0 * .97, r0 * 1.05, 32), ov(z1 - .0015, r0 * .97, r0 * 1.05, 32), ov(z1, r0 * .92, r0, 32)], m)
    tir = lambda q, w, mat: O.tubo(T(q), w, 5, mat, pesos, tapas=True)
    if hoja:
        t = np.linspace(0, math.tau, 33); tir(np.stack([.0395 * np.cos(t), .0430 * np.sin(t), np.full(33, G - .005)], 1), .0021, NEON)
        for y in (.027, -.027): lof([ov(G - .0015, .009, .0085, 12, y), ov(G + .0008, .007, .0065, 12, y)], NEON); lof([ov(G - .0112, .007, .0065, 12, y), ov(G - .0085, .009, .0085, 12, y)], NEON)
        lof([ov(G - .002, .0075, .0215), ov(G + .028, .0062, .0195)], PLACA); N = 34; ani = []; w0 = .0180
        for i in range(N + 1):
            s = i / N; z = G + .012 + s * L; w = w0 * (1 - .20 * s); g = .0036 * (1 - .35 * s); c = float(comba(z)) * 1.0; pu = max(0., (s - .93) / .07); lomo = c + w; filo = c - w + 2 * w * pu**1.5 * .95; g *= 1 - .85 * pu; m1 = filo + (lomo - filo) * .60; m2 = filo + (lomo - filo) * .30; ani.append(A([(0, lomo, z), (-g, m1, z), (-g * .72, m2, z), (0, filo, z), (g * .72, m2, z), (g, m1, z)]))
        n = 6; V = np.concatenate([T(r) for r in ani]); F, MM = [], []
        for j in range(N):
            for i in range(n): F.append((j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i)); MM.append(HOJA if i in (2, 3) else ACERO)
        F += [tuple(range(n))[::-1], tuple(N * n + i for i in range(n))]; MM += [ACERO, HOJA]; O.pon(V, F, MM, pesos)
        for lado in (1, -1):                               # circuitos de la hoja: del dibujo de la lámina
            def sobre(q): q = A(q); z = G + .012 + q[:, 0] * L; w = w0 * (1 - .20 * q[:, 0]); return np.stack([lado * (.0040 * (1 - .35 * q[:, 0]) + .0002) * (1 - .55 * np.abs(q[:, 1] - .2)), comba(z) + w * q[:, 1], z], 1)
            for q, w in (([(.03, .55), (.09, .55), (.10, .92), (.24, .92), (.27, .45), (.33, .30), (.42, .30), (.45, .86), (.62, .86), (.65, .42), (.74, .42), (.76, .80), (.90, .78), (.94, .55)], .00125), ([(.03, .20), (.16, .15), (.20, -.10), (.30, -.12), (.36, .05), (.55, .02), (.60, -.18), (.80, -.12), (.92, .2)], .0020), ([(.20, -.10), (.23, .42), (.27, .45)], .0011), ([(.45, .30), (.50, .55), (.60, .55)], .0010)):
                p2 = redondea(A(q) * [L, w0], .006, False, 2) / [L, w0]; tir(sobre(reparte(p2, .035, False)), w, NEON)
            for c0, r in (((.062, -.05), .0085), ((.105, -.25), .0060), ((.150, .45), .0062)): t = np.linspace(0, math.tau, 17); tir(sobre(np.stack([c0[0] + r * 1.7 * np.cos(t) / L, c0[1] + r * np.sin(t) / w0], 1)), .0011, NEON)
    if funda:
        z = np.linspace(G - .001, G + .012 + L + .02, 22); lof([ov(q, .0150 - .0020 * (k / 21), .0245 - .0035 * (k / 21), 14, float(comba(q))) for k, q in enumerate(z)], CUERO)
        for q, l in ((G, .022), (G + L + .008, .026), (G + .15, .012), (G + .24, .012)): y = float(comba(q)); lof([ov(q, .0162, .0258, 14, y), ov(q + .002, .0172, .0268, 14, y), ov(q + l - .002, .0170, .0266, 14, y), ov(q + l, .0158, .0252, 14, y)], PLACA)
        for k in range(5): r0 = G + .165 + k * .0155; tir(np.stack([.0185 * np.cos(np.linspace(0, math.tau, 15)), .0280 * np.sin(np.linspace(0, math.tau, 15)) + float(comba(r0)), np.full(15, r0)], 1), .0036, TELA)
def marco_entre(puno, punta, filo): cu = lambda q: A([q[0] * kc, q[1] * kc, float(zc(q[2]))]); puno, punta = cu(puno), cu(punta); z = uni(punta - puno); y = -uni(A(filo) - z * np.dot(filo, z)); M = np.eye(4); M[:3, 0] = np.cross(y, z); M[:3, 1] = y; M[:3, 2] = z; M[:3, 3] = puno; return M
