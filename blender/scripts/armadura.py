"""Armadura de ronin con luz de neón, ajustada al cuerpo de un personaje. Es la plantilla para vestir a otros.

  sh taller.sh armadura ronin                               sobre el guerrero
  sh taller.sh armadura ronin_rojo --color ff2a3c           la misma con otra luz
  sh taller.sh armadura ronin --sin-hornear                 deprisa, sin texturas, para probar formas

Lee salida/personajes/<cuerpo>.blend y nunca lo cambia. Salen la armadura suelta por piezas (salida/armaduras),
el personaje vestido con sus animaciones (salida/personajes) y la katana de luz (salida/armas).
El lado derecho se dibuja y el izquierdo es su espejo, salvo la hombrera de láminas y los faldones, que van como en la lámina.
"""
import argparse, math, os, sys, time
import bpy, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from armadura_kit import *
import armadura_salida as salida

RAIZ = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
p = argparse.ArgumentParser(prog='armadura'); p.add_argument('nombre'); p.add_argument('--cuerpo', default='guerrero'); p.add_argument('--color', default='1fe9d8')
p.add_argument('--textura', type=int, default=4096); p.add_argument('--sin-hornear', action='store_true'); p.add_argument('--manto', action='store_true', help='láminas rotas que cuelgan por la espalda'); p.add_argument('--salida', default=os.path.join(RAIZ, 'salida'))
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
alturas = A([(0, 0)] + [(z, H[n][2]) for n, z in REF.items()] + [(1.83003, C.V[:, 2].max())]); zc = lambda z: np.interp(z, alturas[:, 0], alturas[:, 1]); zi = lambda z: np.interp(z, alturas[:, 1], alturas[:, 0])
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

# ------------------------------------------------------------------ CASCO: sombrero de mimbre con dos cuernos
O.peso = 'head'; O.parte = cabeza_p; O.grupo = 'kasa'
coronilla = C.V[C.V[:, 2].argmax()]; RH, HH = .335, .200; t = math.radians(14); inclina = A([[1, 0, 0], [0, math.cos(t), -math.sin(t)], [0, math.sin(t), math.cos(t)]]); inclina = inclina if (inclina @ A([0, -1, 0]))[2] > 0 else inclina.T      # el ala sube por delante: deja ver los ojos
def alto_kasa(r): return -HH * (np.sqrt((A(r) / RH)**2 + .004) - .0632) / .940 - .012 * np.sin(np.pi * np.clip(A(r) / RH, 0, 1))
craneo = C.V[C.V[:, 2] > coronilla[2] - .13]; eje = A([0, (craneo[:, 1].min() + craneo[:, 1].max()) / 2])
def asiento(y):                                            # altura de la punta para que el sombrero descanse en el cráneo, sin aire ni atravesarlo
    a, b = coronilla[2] - .02, coronilla[2] + .20
    for _ in range(24): m = (a + b) / 2; v = (craneo - [0, y, m]) @ inclina; a, b = (m, b) if np.max(v[:, 2] - alto_kasa(np.hypot(v[:, 0], v[:, 1]))) > -.0135 else (a, m)
    return b
cima = min((A([0, y, asiento(y)]) for y in np.linspace(eje[1] - .02, eje[1] + .05, 29)), key=lambda c: c[2]); marco = np.eye(4); marco[:3, :3] = inclina; marco[:3, 3] = cima
print('FORMAS sombrero: punta', cima.round(3), 'coronilla', coronilla.round(3))
def en_kasa(ang, r, h=0.): ang, r, h = np.broadcast_arrays(A(ang), A(r), A(h)); return np.stack([r * np.cos(ang), r * np.sin(ang), alto_kasa(r) + h], -1) @ inclina.T + cima
radios = [.004, .02, .05, .09, .13, .17, .21, .25, .29, RH]
O.torno([(RH, float(alto_kasa(RH)) - .004)] + [(r, float(alto_kasa(r))) for r in radios[::-1]], 72, marco, MIMBRE); O.torno([(r, float(alto_kasa(r)) - .006) for r in radios] + [(RH, float(alto_kasa(RH)) - .004)], 72, marco, MIMBRE)
for k in range(44):                                        # nervios de fuera
    g = k / 44 * math.tau; r = np.linspace(.018 if k % 2 == 0 else .085, RH, 9); O.tubo(en_kasa(g + .10 * r / RH, r, .0012), .0021, 3, MIMBRE, tapas=False)
for r in np.linspace(.036, RH - .012, 11): O.tubo(en_kasa(np.linspace(0, math.tau, 49), r, .0016), .0019, 3, MIMBRE, tapas=False)
for k in range(24):                                        # vuelta oblicua del trenzado
    g = k / 24 * math.tau; r = np.linspace(.06, RH, 10); O.tubo(en_kasa(g - 1.0 * (r - .06) / RH, r, .0006), .0015, 3, MIMBRE, tapas=False)
O.tubo(en_kasa(np.linspace(0, math.tau, 73), RH, -.002), .0062, 6, CUERO, tapas=False)
for k in range(16): g = (k + .5) / 16 * math.tau; O.tubo(en_kasa(g, np.linspace(.07, RH - .006, 5), -.0085), .0030, 5, MECA, tapas=False)
for r in (.15, .215): O.tubo(en_kasa(np.linspace(0, math.tau, 37), r, -.0095), .0028, 4, MECA, tapas=False)
O.torno([(.020, -.011), (.018, -.003), (.012, .002), (.001, .004)], 16, marco, CUERO)       # remate de la punta
def anillo(h):                                             # contorno del cráneo en el plano del sombrero
    v = (C.V[C.V[:, 2] > coronilla[2] - .16] - cima) @ inclina; c = v[np.abs(v[:, 2] - h) < .010]; g = np.linspace(0, math.tau, 41); a = np.arctan2(c[:, 1], c[:, 0]); d = np.hypot(c[:, 0], c[:, 1]); o = np.argsort(a); rr = np.interp(g, np.r_[a[o] - math.tau, a[o], a[o] + math.tau], np.r_[d[o], d[o], d[o]]); rr[-1] = rr[0]
    for _ in range(4): rr[:-1] = (np.roll(rr[:-1], 1) + rr[:-1] * 2 + np.roll(rr[:-1], -1)) / 4; rr[-1] = rr[0]
    return g, rr
hb = float(alto_kasa(.105)) - .034; g, rr = anillo(hb); rr = np.minimum(rr + .004, .125); abajo = np.stack([rr * np.cos(g), rr * np.sin(g), np.full(41, hb)], -1) @ inclina.T + cima; arriba = en_kasa(g, .100, -.018)
for k in range(5): f = k / 4; O.tubo(abajo * (1 - f) + arriba * f, .0085, 8, TELA if k % 2 else CUERO, tapas=False)      # rodete acolchado: apoya en la cabeza y sujeta el sombrero
for l in (1, -1):                                          # cuernos
    b = en_kasa(math.radians(90 - l * 78), .098, -.004); O.tubo([b, b + [l * .012, .004, .022], b + [l * .021, .006, .056], b + [l * .022, .004, .092], b + [l * .017, -.002, .128]], [.0088, .0070, .0056, .0044, .0036], 10, MECA, suave=14)
    O.tubo([b - [l * .002, 0, .004], b + [l * .006, .002, .012]], [.0125, .0095], 12, PLACA); q = b + [l * .0165, -.002, .130]; O.tubo([q - [0, 0, .005], q - [0, 0, .003], q + [0, 0, .001], q + [0, 0, .004]], [.0028, .0050, .0050, .0022], 10, CUERO)
for l in (1, -1): O.tubo([en_kasa(math.radians(90 + l * 95), .10, -.010), cara.punto(-l * 92, 1.70, .010), cara.punto(-l * 80, 1.640, .012), cara.punto(-l * 45, 1.600, .012)], .0024, 6, TELA, suave=14)    # barboquejo

# ------------------------------------------------------------------ MÁSCARA
O.grupo = 'mascara'
# planos duros y aristas: ceño en V, nariz afilada, pómulos altos, quijada y mentón en cuña. Sin morro redondo, colmillos ni dientes
simetrica = lambda m: m + [(-x, y) for x, y in m[::-1] if x > 0]
def arista(a, b, alto, ancho):                             # tejado a dos aguas sobre la línea a-b, en (grados, z)
    k = A([.0015, 1.]); a, b = A(a) * k, A(b) * k
    def f(q): p = A(q) * k; v = b - a; s = np.clip(((p - a) @ v) / (v @ v), 0, 1); return alto * np.clip(1 - np.linalg.norm(p - a - s[:, None] * v, axis=1) / ancho, 0, 1)
    return f
def cuencas(q): g, z = np.abs(q[:, 0]), q[:, 1]; return -.0040 * np.exp(-((g - 24) / 17)**2 - ((z - (1.692 + .0006 * g)) / .012)**2)
O.placa(cara, simetrica([(0, 1.774), (34, 1.770), (70, 1.754), (94, 1.730), (94, 1.692), (80, 1.668), (52, 1.656), (28, 1.650), (0, 1.650)]), .0045, .0045, relieve=cuencas, aros=[(l * 76, 1.7365, .0105) for l in (1, -1)], luz=[[(l * 78, 1.7255), (l * 83, 1.712), (l * 80, 1.703)] for l in (1, -1)], ancho=.0026, celda=.007, redondo=.004)
O.placa(cara, simetrica([(0, 1.655), (20, 1.657), (40, 1.650), (46, 1.630), (34, 1.606), (14, 1.592), (0, 1.590)]), .0010, .0040, mat=MECA, relieve=lambda q: .0060 * np.clip(1 - np.abs(q[:, 0]) / 26, 0, 1), guias=[[(0, 1.594), (0, 1.651)]], surcos=[[(l * 2, 1.6480 - .0085 * k), (l * 15, 1.6450 - .0085 * k), (l * 31, 1.6350 - .0085 * k)] for l in (1, -1) for k in range(3)], ancho=.0024, celda=.006, redondo=.003)      # boca: rejilla en ángulo hacia abajo, de enfado
O.placa(cara, simetrica([(0, 1.7265), (4.5, 1.716), (4.5, 1.692), (8.5, 1.6700), (5, 1.6640), (0, 1.6575)]), .0075, .0060, bisel=.0018, redondo=.0015, relieve=lambda q: np.clip(1 - np.abs(q[:, 0]) / 8.5, 0, 1) * (.0040 + .0050 * paso(-q[:, 1], -1.712, -1.672)), guias=[[(0, 1.659), (0, 1.723)]], celda=.005)      # nariz
O.placa(cara, simetrica([(0, 1.779), (8, 1.775), (6.5, 1.748), (3, 1.733), (0, 1.728)]), .0085, .0060, bisel=.0020, redondo=.0015, relieve=lambda q: .0040 * np.clip(1 - np.abs(q[:, 0]) / 8, 0, 1), guias=[[(0, 1.732), (0, 1.775)]], celda=.005)      # cresta de la frente
O.placa(cara, simetrica([(0, 1.6200), (6, 1.6130), (19, 1.6070), (19, 1.5920), (9, 1.5870), (0, 1.5860)]), .0060, .0065, bisel=.0020, redondo=.0015, relieve=lambda q: .0075 * np.clip(1 - np.abs(q[:, 0]) / 19, 0, 1) * paso(-q[:, 1], -1.622, -1.598), guias=[[(0, 1.590), (0, 1.616)]], celda=.005)      # mentón
for l in (1, -1):
    s = lambda q: [(l * x, y) for x, y in q]
    # ojo rasgado y macizo de luz, que sube hacia la sien
    O.placa(cara, s([(9.5, 1.6950), (20, 1.7010), (33, 1.7115), (43, 1.7225), (36, 1.7065), (25, 1.6955), (15, 1.6925)]), .0062, .0024, bisel=.0008, redondo=.0008, mat=NEON, celda=.005)
    # ceja: baja hacia la nariz y sobresale sobre el ojo
    O.placa(cara, s([(2.5, 1.7020), (9, 1.7005), (21, 1.7065), (37, 1.7190), (56, 1.7370), (68, 1.7560), (48, 1.7510), (28, 1.7370), (12, 1.7255), (3.5, 1.7230)]), .0095, .0070, bisel=.0020, redondo=.0015, relieve=arista((l * 5, 1.7110), (l * 60, 1.7470), .0060, .012), guias=[s([(8, 1.7125), (30, 1.7265), (56, 1.7440)])], luz=[s([(24, 1.7265), (40, 1.7385), (55, 1.7485)])], ancho=.0022, celda=.005)
    # pómulo: cuña que nace junto a la nariz y corta hacia la oreja
    O.placa(cara, s([(14, 1.6840), (26, 1.6875), (42, 1.6990), (60, 1.7120), (78, 1.7220), (82, 1.7030), (64, 1.6780), (46, 1.6540), (33, 1.6330), (25, 1.6440), (17, 1.6640)]), .0070, .0065, bisel=.0020, redondo=.0015, relieve=arista((l * 20, 1.6790), (l * 76, 1.7130), .0080, .016), guias=[s([(20, 1.6790), (48, 1.6960), (76, 1.7130)])], luz=[s([(24, 1.6740), (31, 1.6480)]), s([(56, 1.6930), (44, 1.6720), (31, 1.6480)])], ancho=.0024, celda=.005)
    # quijada: ángulo marcado bajo la oreja y línea recta al mentón
    O.placa(cara, s([(72, 1.6830), (90, 1.6880), (94, 1.6600), (74, 1.6260), (44, 1.6010), (17, 1.5890), (17, 1.6050), (36, 1.6170), (50, 1.6360), (58, 1.6600)]), .0070, .0070, bisel=.0022, redondo=.0015, relieve=arista((l * 22, 1.5985), (l * 78, 1.6420), .0070, .015), guias=[s([(22, 1.5985), (48, 1.6165), (78, 1.6420)])], luz=[s([(83, 1.6760), (73, 1.6540), (58, 1.6370)]), s([(76, 1.6740), (67, 1.6550), (58, 1.6450)])], ancho=.0024, celda=.005)
    O.placa(cara, [(l * 91 + 6.0 * math.cos(k / 16 * math.tau), 1.6700 + .0090 * math.sin(k / 16 * math.tau)) for k in range(16)], .0130, .0055, redondo=.0005, mat=MECA, celda=.006)
    O.placa(cara, [(l * 99, 1.735), (l * 128, 1.728), (l * 128, 1.675), (l * 106, 1.660), (l * 99, 1.690)], .0050, .0060, mat=PLACA, surcos=[[(l * 106, 1.722), (l * 120, 1.716), (l * 119, 1.684)]], celda=.008)
O.placa(cara, [(140, 1.74), (220, 1.74), (224, 1.67), (200, 1.632), (160, 1.632), (136, 1.67)], .0045, .0055, mat=PLACA, surcos=[[(180, 1.735), (180, 1.64)], [(146, 1.69), (180, 1.675), (214, 1.69)]])

# ------------------------------------------------------------------ GORGUERA: el cuello sigue a la vista
O.grupo = 'gorguera'; O.parte = cabeza_p; O.peso = {'spine_03': .45, 'neck_01': .55}
for k, (z0, z1) in enumerate(((1.530, 1.552), (1.550, 1.572), (1.570, 1.590))): O.placa(cuello, [(-152, z0 + .012), (-80, z0 + .004), (0, z0 - .004), (80, z0 + .004), (152, z0 + .012), (152, z1 + .012), (80, z1 + .004), (0, z1 - .004), (-80, z1 + .004), (-152, z1 + .012)], .0065 - .0012 * k, .0042, mat=(MECA, PLACA, MECA)[k], celda=.009)
for l in (1, -1):
    for g in (112, 124, 136): q = cuello.punto(l * g, np.linspace(1.525, 1.635, 7), .0075); O.tubo(q, .0040, 6, MECA)
O.peso = 'rigido'; O.parte = hombro_p; inicio = len(O.piezas)
O.placa(yugo, [(.066, .072), (.105, .078), (.150, .050), (.158, .0), (.145, -.050), (.098, -.082), (.062, -.075), (.078, -.02), (.080, .03)], .006, .006, luz=[[(.096, .060), (.128, .040), (.135, .010)]], puntos=[(.115, -.045, .0026), (.098, -.062, .0026)], surcos=[[(.094, .035), (.094, -.050)]])
O.placa(yugo, [(.058, .080), (.082, .074), (.092, .02), (.090, -.030), (.074, -.085), (.055, -.088), (.064, -.03), (.066, .04)], .012, .005, mat=MECA)
O.placa(yugo, [(.004, .098), (.050, .092), (.098, .086), (.140, .058), (.158, .072), (.142, .112), (.100, .140), (.050, .158), (.004, .160)], .0045, .0065, bisel=.0028, luz=[[(.018, .122), (.062, .118), (.108, .098), (.132, .076)]], surcos=[[(.018, .142), (.060, .140), (.104, .120), (.128, .098)]], puntos=[(.020, .108, .0026)])
for k in range(3): O.tubo([yugo.punto(.066 + .012 * k, .088, .004), yugo.punto(.072 + .012 * k, .125, .016), torso_l.punto(26 + 5 * k, 1.440, .018)], .0036, 6, MECA, suave=8)
O.espejo(inicio)

# ------------------------------------------------------------------ PETO
O.grupo = 'peto'; O.parte = tronco_p; O.peso = 'rigido'
inicio = len(O.piezas)
O.placa(torso_l, [(1, 1.448), (22, 1.462), (40, 1.440), (50, 1.408), (49, 1.350), (34, 1.316), (1, 1.306)], .015, .008, bisel=.0036, abomba=.002, guias=[[(9, 1.424), (12, 1.33)]], luz=[[(9, 1.424), (30, 1.432), (42, 1.405), (43, 1.362)], [(33, 1.336), (19, 1.322), (6, 1.320)]], surcos=[[(8, 1.408), (26, 1.412), (34, 1.388), (30, 1.345), (8, 1.336)]], puntos=[(24, 1.446, .0030), (14, 1.443, .0024)])
O.placa(torso_l, [(46, 1.352), (50, 1.400), (64, 1.402), (82, 1.385), (88, 1.345), (80, 1.306), (60, 1.298)], .008, .005, mat=MECA)
gr = lambda c0, r: [(c0[0] + math.degrees(r * math.cos(k / 26 * math.tau) / .158), c0[1] + r * math.sin(k / 26 * math.tau)) for k in range(26)]
O.placa(torso_l, gr((66, 1.349), .043), .013, .007, mat=PLACA, redondo=.0005, bisel=.004, surcos=[gr((66, 1.349), .037) + gr((66, 1.349), .037)[:1]], celda=.010)
O.placa(torso_l, gr((66, 1.349), .026), .020, .005, mat=MECA, redondo=.0005, bisel=.003, surcos=[[(62, 1.362), (70, 1.336)], [(62, 1.336), (70, 1.362)]], celda=.010)
O.luz(torso, [(50, 1.305), (58, 1.297), (68, 1.297), (78, 1.303)], .0105, .0045)
sesgo = lambda g, z, k=.0026: z + k * (g - 20)
for k, (z, a0, a1) in enumerate(((1.283, 4, 36), (1.243, 4, 57), (1.200, 4, 57), (1.156, 4, 57))):    # costillas en diagonal, como en la lámina
    q = np.linspace(a0, a1, 4); arriba, abajo = [(g, sesgo(g, z)) for g in q], [(g, sesgo(g, z - .050)) for g in q[::-1]]
    b0, b1 = ((10, 31), (18, 53), (9, 56), (9, 53))[k]; luces = [[(g, sesgo(g, z - .013) - .004 * math.sin((g - b0) / (b1 - b0) * math.pi)) for g in np.linspace(b0, b1, 5)]]
    if k in (2, 3): luces.append([(g, sesgo(g, z - .026)) for g in ((9, 22), (9, 30))[k - 2]])
    O.placa(torso, arriba + abajo, .0125 - .0022 * k, .0060, luz=luces, ancho=.0038, redondo=.004)
O.placa(torso, [(60, 1.304), (92, 1.304), (124, 1.300), (126, 1.215), (122, 1.135), (60, 1.135)], .0050, .0055, mat=MECA, ancho=.0030, celda=.010,
    puntos=[(67, 1.281, .0036), (81, 1.283, .0036), (96, 1.281, .0036), (66, 1.226, .0028)],
    cajas=[[(93.5, 1.243), (102, 1.240), (104, 1.219), (95, 1.214)], [(71, 1.232), (81, 1.230), (82.5, 1.211), (73, 1.205)], [(69, 1.197), (77, 1.192), (74, 1.172), (66, 1.178)], [(109, 1.216), (117, 1.212), (118, 1.190), (110, 1.190)]],
    luz=[[(86, 1.264), (84, 1.243), (72, 1.241), (69.5, 1.266)], [(103, 1.200), (98, 1.187), (90, 1.186), (84, 1.205)], [(62.5, 1.190), (64, 1.150)]])
O.placa(torso, [(127, 1.41), (150, 1.452), (170, 1.455), (170, 1.300), (150, 1.285), (127, 1.300)], .0060, .0070, abomba=.003, luz=[[(137, 1.400), (158, 1.425), (163, 1.330)]], surcos=[[(134, 1.330), (150, 1.310), (165, 1.316)]])
for k in range(3): z = 1.283 - .050 * k; O.placa(torso, [(127, z), (170, z), (170, z - .046), (127, z - .040)], .0070 - .001 * k, .0055, luz=[[(134, z - .016), (163, z - .020)]] if k == 1 else ())
O.espejo(inicio)
for k in range(6): z = 1.296 - .031 * k; O.placa(torso, [(-7 + .4 * k, z), (7 - .4 * k, z), (5.5 - .3 * k, z - .028), (0, z - .034), (-5.5 + .3 * k, z - .028)], .0150, .0050, mat=MECA, celda=.009)
O.placa(torso_l, [(-6, 1.452), (6, 1.452), (7.5, 1.38), (5, 1.310), (0, 1.302), (-5, 1.310), (-7.5, 1.38)], .0195, .0060, mat=PLACA, luz=[[(0, 1.436), (0, 1.365)]], puntos=[(0, 1.345, .0036)])
for k in range(9): z = 1.462 - .036 * k; O.placa(torso, [(173.5, z), (186.5, z), (188, z - .017), (184, z - .034), (176, z - .034), (172, z - .017)], .0110, .0085, mat=PLACA if k % 2 else MECA, bisel=.0035, celda=.010, puntos=[(180, z - .017, .0030)] if k % 2 else ())

# ------------------------------------------------------------------ HOMBRERAS
O.grupo = 'hombrera_r'; O.parte = hombro_p; O.peso = {'upperarm_r': .30, 'upperarm_twist_01_r': .30, 'clavicle_r': .40}; inicio = len(O.piezas)
O.placa(hombro, [(-.082, .055), (-.045, .088), (.030, .092), (.080, .060), (.100, .010), (.086, -.036), (.024, -.076), (-.064, -.048), (-.088, .0)], .0200, .0075, bisel=.0042, redondo=.014, abomba=.006, ancho=.0042, dorso=True,
    luz=[[(-.074, .040), (-.060, -.020), (.023, -.052), (.080, -.018)], [(-.002, .050), (-.013, -.002)]], puntos=[(-.002, .058, .0046), (.045, .066, .0026), (.062, .056, .0022), (-.048, .066, .0026)], aros=[(-.034, -.015, .0060), (.024, -.027, .0060)], surcos=[[(-.066, .046), (-.046, .010)], [(.050, .040), (.072, .004), (.040, -.020)]])
O.placa(hombro, [(-.066, -.030), (.024, -.060), (.076, -.026), (.070, -.044), (.020, -.078), (-.058, -.050)], .0130, .0050, mat=MECA, dorso=True)
O.placa(hombro, [(-.088, .078), (-.080, .030), (-.090, -.030), (-.112, -.060), (-.150, -.052), (-.160, .000), (-.138, .062)], .0100, .0070, dorso=True, ancho=.0044,
    luz=[[(-.096, .064), (-.114, .030), (-.112, -.026)]], cajas=[[(-.122, .060), (-.136, .026), (-.143, -.034), (-.132, -.036), (-.126, .022), (-.112, .052)]], puntos=[(-.104, -.042, .0026)])
O.placa(hombro, [(.086, .060), (.100, .020), (.096, -.016), (.108, -.022), (.121, .004), (.114, .048)], .0120, .0060, mat=MECA, dorso=True, luz=[[(.103, .042), (.110, .010), (.105, -.010)]])
O.espejo(inicio)

# ------------------------------------------------------------------ BRAZO, CODO Y GUANTELETE
O.grupo = 'brazo_r'; O.parte = brazo_p; O.peso = 'rigido'; inicio = len(O.piezas)
O.placa(brazo, [(-34, .34), (6, .34), (12, .60), (4, .88), (-14, .93), (-32, .88), (-42, .62)], .0070, .0070, mat=PLACA, redondo=.010, luz=[[(-24, .45), (-30, .66), (-24, .84), (-12, .885), (-1, .84), (1, .70), (0, .46)], [(1, .66), (-6, .64)]], aros=[(-12, .80, .0068)], surcos=[[(-12, .45), (-14, .70)]])
O.placa(brazo, [(20, .38), (62, .35), (100, .40), (98, .70), (72, .86), (40, .82), (20, .66)], .0070, .0070, mat=PLACA, redondo=.008, ancho=.0032,
    luz=[[(27, .62), (30, .72), (48, .785), (66, .775), (88, .60)], [(38, .59), (42, .69), (56, .715), (72, .63), (78, .53)], [(26, .47), (26, .565), (40, .59), (47, .47)]], aros=[(66, .515, .0058), (90, .535, .0050)], surcos=[[(54, .655), (62, .56)], [(58, .665), (67, .57)]])
O.placa(brazo, [(-50, .34), (-108, .34), (-116, .66), (-96, .88), (-54, .86)], .0060, .0060, mat=MECA, surcos=[[(-60, .50), (-100, .50)], [(-60, .60), (-106, .60)], [(-60, .70), (-100, .70)]])
for g in (122, 140, 158, 176, 194, 212): O.tubo(brazo.punto(g, np.linspace(.40, .90, 8), .0040), .0042, 6, MECA, pesos='cuerpo')
O.peso = {'upperarm_twist_02_r': .15, 'upperarm_r': .35, 'lowerarm_r': .5}
codo = Esfera(brazo_p, H['lowerarm_r'], uni(dorso * .8 - pulgar * .55), pulgar, .055, .09, tope=.12, suaviza=.008, n=60)
O.placa(codo, [(.034, 0), (.022, .034), (-.014, .040), (-.042, .024), (-.046, -.020), (-.018, -.040), (.022, -.034)], .0085, .0080, bisel=.0036, redondo=.008, abomba=.003, celda=.009, aros=[(.012, .0, .0074)], cajas=[[(-.010, .020), (-.028, .016), (-.034, -.002), (-.026, -.018), (-.010, -.020)]], ancho=.0028, dorso=True)
O.peso = 'rigido'
O.placa(ante, [(-40, .10), (-24, .055), (14, .055), (34, .10), (30, .52), (22, .905), (-20, .905), (-34, .52)], .0085, .0075, bisel=.0030, redondo=.007, abomba=.002, celda=.010, ancho=.0034,
    luz=[[(20, .165), (9, .165), (7, .43), (7, .50), (6, .865), (-9, .865), (-11, .665)], [(7, .50), (-5, .50)]], aros=[(-6, .095, .0060)], surcos=[[(-24, .14), (-24, .55), (-14, .60), (-14, .64)], [(21, .22), (20, .60)]])
O.placa(ante, [(41, .10), (72, .08), (98, .14), (92, .52), (70, .90), (30, .90), (37, .52)], .0065, .0070, celda=.010, luz=[[(68, .13), (66, .36), (47, .60), (42, .86)], [(68, .24), (78, .20)]], surcos=[[(84, .20), (80, .50), (62, .80)]])
O.placa(ante, [(-47, .12), (-80, .06), (-122, .14), (-116, .52), (-84, .90), (-28, .90), (-42, .52)], .0065, .0070, celda=.010, cajas=[[(-62, .12), (-78, .15), (-82, .25), (-70, .31), (-60, .28)]], ancho=.0028, surcos=[[(-100, .24), (-98, .50), (-70, .80)]])
O.placa(ante, [(104, .16), (232, .16), (238, .50), (270, .88), (82, .88), (100, .50)], .0045, .0050, mat=MECA, surcos=[[(120, .30), (220, .30)], [(118, .45), (222, .45)], [(110, .60), (240, .60)], [(100, .74), (255, .74)]])
O.peso = {'lowerarm_twist_01_r': .7, 'hand_r': .3}
O.placa(ante, [(-176, .905), (-90, .90), (0, .895), (90, .90), (176, .905), (176, .985), (90, .985), (0, .99), (-90, .985), (-176, .985)], .0060, .0060, mat=MECA, celda=.010, aros=[(-13, .944, .0040), (14, .944, .0046)])
# mano
O.peso = 'hand_r'; mano.parte = brazo_p
O.placa(mano, [(-48, .08), (44, .08), (58, .50), (62, .88), (-62, .88), (-58, .50)], .0045, .0050, celda=.007, bisel=.0018, redondo=.004, ancho=.0022, cajas=[[(-34, .20), (30, .20), (48, .76), (-48, .76)]], luz=[[(-19, .24), (-28, .72)], [(-3, .24), (-2, .72)], [(14, .24), (26, .72)]])
for i, d in enumerate(DEDOS):
    for k in (1, 2, 3):
        if d == 'thumb' and k == 1: continue
        h0, h1 = H[f'{d}_0{k}_r'], COLA[f'{d}_0{k}_r']; q = uni(np.cross(h1 - h0, pulgar if d != 'thumb' else dorso)); q = q * np.sign(np.dot(q, dorso)) if d != 'thumb' else uni(pulgar - uni(h1 - h0) * np.dot(pulgar, uni(h1 - h0)))
        c = Cilindro(C.parte(d, lado='r'), [(0, h0), (1, h1)], q, np.cross(q, h1 - h0) * np.sign(np.dot(np.cross(q, h1 - h0), pulgar) or 1), -.2, 1.2, tope=.022, suaviza=(12, .003), na=36, nb=16)
        O.placa(c, [(-52, .02), (52, .02), (58, .5), (40, .90), (-40, .90), (-58, .5)], .0020, .0032, celda=.006, bisel=.0012, redondo=.002, mat=PLACA if k < 3 else MECA, pesos=f'{d}_0{k}_r', puntos=[(0, .26, .0026 if k == 1 else .0020)] if k < 3 else ())
O.espejo(inicio)

# ------------------------------------------------------------------ MANTO de láminas de la espalda y hombrera de láminas izquierda
O.grupo = 'manto'; O.parte = tronco_p
def pesa_manto(V): lado = paso(np.abs(V[:, 0]), .06, .20) * .35; r = np.zeros((len(V), len(nombres))); r[:, nombres.index('spine_03')] = 1 - lado; r[:, nombres.index('clavicle_r')] = lado * (V[:, 0] < 0); r[:, nombres.index('clavicle_l')] = lado * (V[:, 0] >= 0); return r
def reparto(g0, g1, z, campo=torso):
    """grados que avanzan parejos en metros por el contorno del cuerpo, para que todas las láminas midan igual"""
    g = np.linspace(g0, g1, 90); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(campo.punto(g, np.full(90, z)), axis=0), axis=1))]; d /= d[-1]
    def f(s): s = A(s); return np.interp(s, d, g) + np.minimum(s, 0) * (g1 - g0) + np.maximum(s - 1, 0) * (g1 - g0)
    return f
def capa(m0, m1, largo, base, vuelo):
    """cae del cuello y se abre hacia los hombros"""
    f0, f1 = reparto(180 - m0, 180 + m0, 1.44, torso_l), reparto(180 - m1, 180 + m1, 1.36, torso_l)
    def f(s, t, h=0.):
        s, t = np.broadcast_arrays(A(s), A(t)); k = paso(t, -.25, .8); g = f0(s) * (1 - k) + f1(s) * k; z = 1.505 - .050 * (2 * s - 1)**2 * (1 - .6 * k) - largo * t; P = torso_l.punto(g, np.clip(z, 1.30, 1.485), 0); N = uni(torso_l.normal(g, np.full(g.shape, 1.36)) * [1, 1, 0])
        return P * [1, 1, 0] + zc(z)[..., None] * ARRIBA + N * (base + vuelo * np.clip(t, 0, 2)**1.25 - .020 * np.clip(.18 - t, 0, 1) / .18 + h)[..., None]
    return f
def harapo(s): return .5 + .5 * np.abs(((s * 7.3 + .3 * np.sin(s * 23)) % 1) * 2 - 1)
if a.manto:                                                # el usuario pidió la espalda despejada: solo si se pide
    f = capa(80, 97, .260, .032, .075); O.lienzo(lambda s, t: f(s, t * (.78 + .36 * harapo(s)), .007 * np.sin(s * 44) * t), 60, 11, .003, TELA, pesa_manto)
    f = capa(78, 92, .210, .040, .062); O.laminas(f, 6, 19, None, mat=CUERO, pesos=pesa_manto, azar=azar, punta=.25); O.tubo(f(np.linspace(-.01, 1.01, 30), np.full(30, .0), .006), .0065, 7, TELA, pesa_manto)
    for k in range(11): s = (k + .5) / 11; O.laminas(lambda x, y, h, s=s: f(s + (A(x) - .5) * .086 * (1 - .50 * A(y)), .93 + A(y) * (.42 + .10 * (k % 3)), h), 1, 1, None, mat=CUERO, pesos=pesa_manto, azar=azar, punta=.55)
O.grupo = 'banda'; O.parte = tronco_p      # el borde de láminas atadas que baja por el pecho izquierdo
def pesa_banda(V): k = paso(zi(V[:, 2]), 1.12, 1.36); r = np.zeros((len(V), len(nombres))); r[:, nombres.index('spine_01')] = 1 - k; q = 1 - np.abs(2 * k - 1); r[:, nombres.index('spine_02')] = q * .6; r[:, nombres.index('spine_03')] = k; return r
def banda(s, t, h=0.):
    s, t = np.broadcast_arrays(A(s), A(t)); z = 1.478 - .335 * t; g = -41 + 17 * t + (s - .5) * (21 + 3 * t); return torso_l.punto(g, z, .0310 - .006 * t + .004 * np.sin(t * 60) + h)
O.laminas(banda, 9, 2, None, mat=CUERO, pesos=pesa_banda, azar=azar, punta=.18)
for s in (-.10, 1.10):
    for k in range(17): O.tubo([banda(s - .05, (k + .15) / 17, .004), banda(s + .05, (k + .5) / 17, .010), banda(s - .05, (k + .85) / 17, .004)], .0062, 6, TELA, pesa_banda)
O.grupo = 'sode_r'; O.parte = brazo_p; O.peso = 'cuerpo'; inicio = len(O.piezas)      # láminas de los dos hombros: nacen bajo la hombrera, se ciñen al brazo y se mueven con su piel
def sode(s, t, h=0.):
    s, t = np.broadcast_arrays(A(s), A(t)); return brazo.punto(4 + (s - .5) * (164 - 14 * t), .20 + .47 * t, .0125 + .0045 * np.clip(t, 0, 1.1)**2 + h)
O.laminas(sode, 4, 7, None, mat=CUERO); O.tubo(sode(np.linspace(-.01, 1.01, 24), np.full(24, 1.02), .006), .0042, 7, PLACA)
for s in (0., 1.): O.tubo(sode(np.full(12, s), np.linspace(.02, 1.02, 12), .006), .0036, 6, TELA)
O.espejo(inicio)

# ------------------------------------------------------------------ FAJA, FALDONES Y LÁMINAS DE LA CADERA
O.grupo = 'faja'; O.parte = tronco_p; O.peso = {'pelvis': .5, 'spine_01': .5}
def faja(s, t):
    g = s * 360; z = 1.160 - .135 * t; v = (t * 5 + .10 * np.sin(np.radians(g) * 1 + 1)) % 1; return torso.punto(g, z, .0150 + .0065 * paso(v, 0, .25) * (1 - .55 * v) + .0016 * np.sin(np.radians(g) * 9 + t * 26) + .0035 * np.sin(np.pi * t))
O.lienzo(faja, 73, 22, .004, CUERO, cerrado=True)
for z, r in ((1.103, .0042), (1.093, .0042), (1.083, .0042)): O.tubo(torso.punto(np.linspace(0, 360, 73), z + .003 * np.sin(np.radians(np.linspace(0, 360, 73) * 2)), .0275), r, 5, TELA, tapas=False)
nudo = torso.punto(-34, 1.092, .034)
O.tubo([nudo + [.022, .004, .012], nudo + [.008, -.008, .008], nudo + [-.008, -.008, -.008], nudo + [-.022, .004, -.012]], [.006, .0095, .0095, .006], 8, TELA, suave=9); O.tubo([nudo + [.020, .004, -.012], nudo + [0, -.012, 0], nudo + [-.020, .004, .012]], [.006, .010, .006], 8, TELA, suave=9)
for dx, l in ((.006, .20), (-.012, .165)): O.tubo([nudo, nudo + [dx, -.016, -.04], nudo + [dx * 1.5, -.020, -.10], nudo + [dx * 2.2, -.026, -l]], [.0042, .0042, .0042, .0062], 7, TELA, suave=12, pesos={'pelvis': .7, 'thigh_l': .3})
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
O.peso = pesa_falda; O.grupo = 'faldon'
diente = lambda n, k: lambda s: n * (1 + k * np.sin(s * 9.2 + 1) * .5 + k * np.abs(((s * 3.4) % 1) * 2 - 1))
O.lienzo(falda(-72, 60, lambda s: .49 + .085 * np.abs(((s * 2.0 + .12) % 1) * 2 - 1) + .02 * np.sin(s * 31), .022, .085, .0200, 5.0, .4), 70, 16, .0035, TELA)
O.lienzo(falda(98, 178, lambda s: .69 - .24 * np.abs(s - .38) + .012 * np.sin(s * 37), .024, .135, .0270, 3.0, 1.1), 40, 18, .0035, TELA)
O.lienzo(falda(182, 268, lambda s: .65 - .24 * np.abs(s - .60) + .012 * np.sin(s * 33), .024, .125, .0270, 3.0, 2.2), 40, 18, .0035, TELA)
O.lienzo(falda(42, 112, lambda s: .30 + .06 * np.sin(s * 5), .018, .052, .0140, 3, .2), 28, 10, .003, TELA)
O.grupo = 'kusazuri'
for g0, g1, L, cols, filas, vuelo in ((-24, 47, .385, 8, 5, .088), (-112, -48, .330, 7, 5, .078), (126, 166, .440, 5, 7, .145)):
    f = falda(g0, g1, L, .030, vuelo, z0=1.050); O.laminas(f, filas, cols, None, mat=CUERO); O.tubo(f(np.linspace(-.02, 1.02, 18), np.full(18, .0), .006), .0062, 7, PLACA); O.tubo(f(np.linspace(-.02, 1.02, 26), np.full(26, .995), .013), .0068 + .0011 * np.cos(np.arange(26) * math.pi), 7, TELA)
    for s in np.linspace(.12, .88, max(2, cols // 2)): O.tubo([f(s, -.075, -.004), f(s, -.04, .004), f(s, .02, .010)], .0034, 6, TELA)

# ------------------------------------------------------------------ PANTALÓN, ESPINILLERAS Y BOTAS
O.grupo = 'pantalon'; O.parte = pierna_p; O.peso = 'cuerpo'; inicio = len(O.piezas)
def pantalon(s, t):
    g = s * 360; b = .02 + 1.03 * t; r = np.radians(g); bulto = curva(b, [(0, .004), (.25, .016), (.60, .050), (.86, .064), (.97, .034), (1.05, .009)]); pl = .0065 * np.sin(r * 7 + 3 * t) + .0040 * np.sin(r * 12 - 5 * t + 1) + .0045 * np.sin(b * 38 + 2.2 * np.sin(r * 2)) * paso(b, .60, .95); return muslo.punto(g, b, bulto + pl * paso(b, .1, .6) * (1 - .6 * paso(b, .95, 1.05)))
O.lienzo(pantalon, 53, 24, .003, TELA, cerrado=True); O.espejo(inicio)
O.grupo = 'espinillera_r'; O.peso = 'rigido'; inicio = len(O.piezas)
O.placa(pierna, [(52, .115), (70, .075), (90, .062), (110, .075), (128, .115), (124, .50), (112, .885), (68, .885), (56, .50)], .0120, .0080, bisel=.0034, abomba=.004, relieve=lambda q: .007 * np.clip(1 - np.abs(q[:, 0] - 90) / 26, 0, 1), guias=[[(90, .075), (90, .88)]], surcos=[[(66, .16), (68, .80)], [(114, .16), (112, .80)]])
O.placa(pierna, [(-46, .15), (-20, .095), (24, .095), (47, .13), (51, .50), (62, .885), (-34, .885), (-40, .50)], .0090, .0070, bisel=.0028, celda=.013, ancho=.0044, luz=[[(14, .175), (9, .55), (15, .60), (13, .705), (5, .738), (-26, .760), (-29, .855)]], surcos=[[(34, .17), (38, .52), (32, .70), (10, .81), (-8, .83)], [(-30, .20), (-30, .50)]])
O.placa(pierna, [(132, .13), (156, .095), (204, .12), (206, .50), (200, .885), (118, .885), (129, .50)], .0090, .0070, celda=.013, surcos=[[(145, .18), (142, .55), (150, .75)]], luz=[[(168, .60), (168, .80), (190, .82)]])
O.placa(pierna, [(-54, .12), (-90, .10), (-146, .13), (-150, .50), (-154, .885), (-42, .885), (-48, .50)], .0065, .0060, mat=MECA, celda=.013, ancho=.0044, luz=[[(-98, .15), (-98, .32)], [(-98, .50), (-98, .575)], [(-64, .705), (-84, .735), (-110, .735), (-132, .70)], [(-96, .738), (-98, .84)]], surcos=[[(-70, .16), (-74, .62)], [(-128, .16), (-124, .62)]])
O.peso = {'calf_r': .78, 'thigh_twist_02_r': .22}
O.placa(pierna, [(58, -.100), (90, -.120), (122, -.100), (130, .01), (118, .100), (90, .125), (62, .100), (50, .01)], .0220, .0095, bisel=.0045, redondo=.010, abomba=.006, dorso=True, surcos=[[(66, .07), (90, .09), (114, .07)], [(68, -.06), (90, -.075), (112, -.06)]], puntos=[(90, .01, .0040)])
O.placa(pierna, [(-34, -.055), (0, -.085), (46, -.070), (54, .02), (46, .115), (4, .125), (-30, .095)], .0170, .0080, bisel=.0036, redondo=.008, dorso=True, ancho=.0044, puntos=[(24, -.004, .0072)], cajas=[], aros=[(24, -.004, .0165)], luz=[[(8, -.022), (2, .035), (-2, .080), (-12, .100)]])
O.placa(pierna, [(134, -.070), (180, -.080), (206, -.050), (204, .095), (180, .120), (138, .110)], .0150, .0070, mat=MECA, dorso=True, aros=[(160, .01, .0100)])
O.tubo(pierna.punto(np.linspace(-180, 180, 49), .140, .0140), .0050, 7, CUERO, tapas=False)
O.peso = {'calf_twist_01_r': .75, 'foot_r': .25}
for k, b in enumerate((.875, .915, .952)): O.placa(pierna, [(-176, b + .004), (-90, b + .010), (0, b), (90, b - .012), (176, b + .004), (176, b + .042), (90, b + .032), (0, b + .042), (-90, b + .052), (-176, b + .042)], .0130 - .0020 * k, .0050, mat=(PLACA, MECA, CUERO)[k], celda=.013)
O.espejo(inicio)
O.grupo = 'bota_r'; O.parte = pie_p; O.peso = 'cuerpo'; inicio = len(O.piezas); largo = ypunta - ytalon
def bota(g, b):
    """caña ceñida, empeine en pendiente y puntera afilada; b va del talón (0) a la punta (1)"""
    k = np.clip(b, .075, .90); en = lambda x: np.interp(x, [0, .25, .5, .75, 1], [H['foot_r'][0]] + [xpie(ytalon + largo * v) for v in (.25, .5, .75, 1)]); d = pie.punto(g, k, .0075) - np.stack([en(k), ytalon + largo * k, np.full(g.shape, .030)], -1)
    techo = curva(b, [(-.06, .066), (.10, .088), (.34, .082), (.52, .058), (.72, .030), (.90, .016), (1.16, .004)]); ancho = np.where(b < .075, np.sqrt(np.clip(1 - ((.075 - b) / .125)**2, 0, 1)), curva(b, [(.075, 1), (.60, 1.0), (.80, .90), (.95, .62), (1.08, .27), (1.17, .03)]))
    d[..., 0] *= ancho; d[..., 2] = np.where(d[..., 2] > 0, d[..., 2] * np.minimum(1, techo / np.maximum(d[..., 2].max(-1, keepdims=True), .004)), d[..., 2]); Q = np.stack([en(b), ytalon + largo * b, np.full(g.shape, .030)], -1) + d; Q[..., 2] = np.maximum(Q[..., 2], .010 + .010 * paso(b, .85, 1.17)); return Q
O.lienzo(lambda s, t: bota(s * -360, -.045 + 1.21 * t), 37, 28, .003, CUERO, cerrado=True)
calzado = Forma(pie_p, bota, .02, 1.12, lambda b: np.stack([np.full(b.shape, H['ball_r'][0]), ytalon + largo * b, np.full(b.shape, .022)], -1))
suela = []
for l, orden in ((1, 1), (-1, -1)):
    t = np.linspace(.0, 1, 22)[::orden]; s = np.linspace(.05, .95, 91); B = bota(*np.meshgrid(s * -360, -.045 + 1.21 * t)); suela += [B[j, (B[j, :, 0] * l).argmin()][:2] for j in range(22)]
suela = A(suela)[np.r_[0:22, 23:43]]; med = suela.mean(0); fuera_s = lambda k: med + (suela - med) * k; n = len(suela); V = np.concatenate([np.c_[fuera_s(q), np.full(n, z)] for q, z in ((.97, .0), (1.03, .004), (1.035, .014), (1.0, .018))]); F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(3) for i in range(n)] + [tuple(range(n))[::-1], tuple(3 * n + i for i in range(n))]; ar = area(suela); O.pon(V, F if ar > 0 else [f[::-1] for f in F], MECA)
O.peso = 'foot_r'
for k, (b0, b1) in enumerate(((.33, .47), (.44, .57), (.54, .67))): O.placa(calzado, [(-72, b0 + .07), (-34, b0 + .015), (0, b0), (34, b0 + .015), (72, b0 + .07), (80, b1 + .05), (34, b1 + .015), (0, b1), (-34, b1 + .015), (-80, b1 + .05)], .0085 - .0024 * k, .0050, celda=.010, bisel=.0020, mat=(PLACA, MECA, PLACA)[k], surcos=[[(-66, b1 + .025), (0, b1 - .022), (66, b1 + .025)]])
O.peso = {'foot_r': .35, 'ball_r': .65}; O.placa(calzado, [(-84, .74), (-36, .655), (0, .64), (36, .655), (84, .74), (74, .93), (36, 1.06), (0, 1.09), (-36, 1.06), (-74, .93)], .0020, .0048, celda=.009, bisel=.0020, guias=[[(0, .66), (0, 1.07)]], surcos=[[(-58, .76), (0, .70), (58, .76)]])
O.peso = 'foot_r'
for g0 in (62, -62): O.placa(calzado, [(g0, .30), (g0 * 1.42, .22), (g0 * 1.50, .60), (g0 * 1.35, .68), (g0 * 1.18, .56)], .0030, .0045, mat=MECA, celda=.010, surcos=[[(g0 * 1.30, .30), (g0 * 1.38, .60)]])
O.peso = 'foot_r'; talon = Cilindro(pie_p, [(0, (H['foot_r'][0], ytob, .0)), (.10, (H['foot_r'][0], ytob, .10 * kt))], FUERA, FRENTE, .012, .098, tope=.10, suaviza=(10, .010), planos=(0, 0, 1), na=72, nb=30)
O.placa(talon, [(30, .022), (8, .060), (-20, .088), (-90, .094), (-160, .088), (-188, .060), (-210, .022)], .0130, .0070, celda=.011, bisel=.0028, ancho=.0044, aros=[(4, .076 - .012, .0088)], cajas=[[(-44, .026), (-20, .026), (-20, .037), (-44, .037)]], surcos=[[(-64, .03), (-64, .085)], [(-116, .03), (-116, .085)]])
O.placa(talon, [(-48, .040), (-22, .040), (-22, .024), (-48, .024)], .0175, .0022, mat=NEON, celda=.02, bisel=.0008, redondo=.002)
O.espejo(inicio)

# ------------------------------------------------------------------ KATANAS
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
O.grupo = 'katanas_cinto'; O.parte = tronco_p
katana(O, marco_entre((-.195, -.300, 1.110), (-.290, .42, .900), (0, 0, -1)), 'pelvis', funda=True, L=.66)
katana(O, marco_entre((-.165, .262, 1.150), (.330, .222, .720), (0, 0, -1)), 'pelvis', funda=True, L=.60)

# en la mano, igual que la coloca three/src/combate/figura.ts: a lo ancho de los nudillos con el puño de Sword_Idle
esc = bpy.context.scene; ad = rig.animation_data; mudo = [t.mute for t in ad.nla_tracks]
for t in ad.nla_tracks: t.mute = True
ad.action = bpy.data.actions['Sword_Idle']
if ad.action.slots: ad.action_slot = ad.action.slots[0]
esc.frame_set(12); bpy.context.view_layer.update(); q = lambda n: A(rig.pose.bones[n].head); mm = A(rig.pose.bones['hand_r'].matrix)
hoja = uni(q('index_01_r') - q('pinky_01_r')); nud = q('middle_01_r'); filo = nud - q('hand_r'); filo = uni(filo - hoja * np.dot(filo, hoja)); palma = (q('middle_03_r') + q('ring_03_r')) / 2 - nud; palma = palma - hoja * np.dot(palma, hoja); palma = uni(palma - filo * np.dot(palma, filo)); centro = (q('index_01_r') + q('pinky_01_r')) / 2 + palma * .026 - filo * .012
agarre = np.eye(4); agarre[:3, 0] = np.cross(-filo, hoja); agarre[:3, 1] = -filo; agarre[:3, 2] = hoja; agarre[:3, 3] = centro
agarre = A(rig.data.bones['hand_r'].matrix_local) @ np.linalg.inv(mm) @ agarre
ad.action = None
for b in rig.pose.bones: b.rotation_quaternion = (1, 0, 0, 0); b.location = (0, 0, 0)
for t, m in zip(ad.nla_tracks, mudo): t.mute = m
O.grupo = 'katana_mano'; O.parte = brazo_p; katana(O, agarre, 'hand_r', hoja=True)
K = Obra(C); K.grupo = 'katana_neon'; K.parte = brazo_p; katana(K, np.eye(4), 'hand_r', hoja=True)

# ------------------------------------------------------------------ TRAJE: el mismo cuerpo, aprobado, con malla negra hasta la cabeza
nv = A([v.normal[:] for v in cuerpo.data.vertices]); pies = W[:, [nombres.index(x) for x in ('foot_r', 'foot_l', 'ball_r', 'ball_l')]].sum(1) > .60
O.pon(C.V + nv * .0012, [f for f in C.F if not all(pies[i] for i in f)], TRAJE, W, grupo='traje')
print(f'FORMAS {len(O.piezas)} piezas, {sum(len(f) - 2 for q in O.piezas for f in q["F"])} triángulos, {time.time() - reloj:.0f} s')
salida.termina(a, RAIZ, O, K, cuerpo, rig, reloj)
