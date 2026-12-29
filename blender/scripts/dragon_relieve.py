"""La Senda del Dragón: ruta, relieve, agua y caminos. Todo en el marco del mapa (e a la derecha, s hacia abajo).
La cumbre cae en el origen del juego (x = 0, z = 0), que es donde las reglas ponen la arena final."""
import math
import numpy as np
from mundo_base import *

MAR = 0.0
CUMBRE = (1180, -1290, 240.0)
CENTRO = (-CUMBRE[1], CUMBRE[0])                       # x = s + 1290, z = 1180 - e
def a_juego(e, s): return s + CENTRO[0], CENTRO[1] - e
def rumbo(de, ds): return math.atan2(ds, -de)           # giro del juego que mira hacia (de, ds)

# --- la peregrinación: siete capítulos seguidos. (e, s, cota)
CAPITULOS = [
    ('playa', 'Playa del Primer Sol', 5.0, [(-1560, 1330, 3), (-1480, 1300, 3.2), (-1400, 1290, 3.6), (-1320, 1322, 4), (-1230, 1330, 5), (-1130, 1262, 8), (-1040, 1160, 12)]),
    ('cerezos', 'Valle de los Mil Cerezos', 4.6, [(-900, 1086, 16), (-770, 1128, 18), (-650, 1066, 22), (-540, 960, 25), (-457, 944, 26.4), (-370, 950, 27), (-260, 896, 31)]),
    ('coloso', 'Tumba del Coloso', 5.0, [(-130, 826, 40), (-10, 800, 47), (80, 822, 52), (142, 820, 54), (274, 820, 54), (330, 836, 55), (440, 902, 60)]),
    ('kami', 'Bosque de los Kami', 4.0, [(560, 930, 63), (690, 866, 66), (764, 745, 71), (706, 616, 78), (590, 562, 85), (460, 478, 92)]),
    ('garganta', 'Garganta del Trueno', 3.6, [(340, 402, 98), (236, 384, 105), (150, 376, 105), (70, 344, 113), (14, 330, 118), (-76, 330, 118), (-170, 336, 122), (-270, 286, 127), (-372, 210, 133), (-424, 90, 141), (-420, -10, 147)]),
    ('torii', 'Camino de los Mil Torii', 4.0, [(-380, -92, 152), (-282, -166, 160), (-232, -186, 168), (-120, -222, 172), (-24, -282, 178), (60, -326, 181), (168, -400, 188)]),
    ('nubes', 'Cresta del Mar de Nubes', 4.6, [(300, -470, 194), (440, -556, 198), (566, -688, 202), (640, -764, 204), (712, -826, 207), (772, -888, 209), (846, -962, 209), (924, -1034, 212), (1006, -1116, 214), (1104, -1214, 240), (1180, -1290, 240)]),
]
VIAS = {     # desvíos: nombre, semiancho, puntos
    'Arenal del Torii': (4.0, [(-1400, 1290, 3.6), (-1446, 1382, 1.5), (-1500, 1470, 2.2)]),
    'Camino de los Arrozales': (2.8, [(-900, 1086, 16), (-936, 1010, 18), (-908, 944, 20)]),
    'Subida del Cerezo Milenario': (3.2, [(-650, 1066, 22), (-706, 1010, 28), (-694, 944, 35), (-738, 884, 40)]),
    'Palma del Coloso': (3.6, [(440, 902, 60), (468, 830, 60), (452, 756, 60)]),
    'Hondonada de la Madre': (3.0, [(764, 745, 71), (830, 706, 70), (896, 636, 69)]),
    'Senda de la Fuente': (2.6, [(706, 616, 78), (690, 540, 84), (650, 484, 86.6)]),
    'Repisa del Trueno': (3.0, [(-270, 286, 127), (-380, 330, 124), (-480, 352, 121), (-572, 346, 120)]),
    'Mirador de los Arces': (2.8, [(-120, -222, 172), (-66, -170, 170), (-18, -122, 169)]),
}
# caminos largos: se separan de la ruta y vuelven a ella por otro sitio. nombre: semiancho, puntos (e, s, cota, capítulo del paisaje).
# Los extremos se ajustan solos al camino que tocan
CAMINOS = {
    'Camino de la Sal': (3.4, [(-1130, 1262, 8, 0), (-1050, 1326, 7, .1), (-960, 1384, 7, .3), (-890, 1402, 7.4, .5), (-808, 1402, 7.4, .6), (-750, 1452, 7, .7), (-690, 1532, 5, .8), (-600, 1546, 10, .8), (-530, 1500, 17, .8), (-456, 1496, 22, .8), (-384, 1420, 25, 1), (-330, 1330, 28, 1), (-306, 1240, 30, 1), (-262, 1130, 33, 1), (-214, 1010, 35, 1), (-196, 861, 35.5, 1.4)]),
    'Camino de la Luna': (3.4, [(560, 930, 63, 3), (640, 1012, 56, 2.5), (690, 1100, 46, 2.2), (736, 1200, 39, 2.1), (800, 1284, 37.4, 2), (905, 1310, 37.4, 2), (1002, 1284, 37.4, 2), (1056, 1190, 38.4, 2.1), (1084, 1080, 40, 2.2), (1130, 960, 41, 2.3), (1186, 919, 41.4, 2.3), (1254, 860, 47, 2.2), (1296, 770, 54, 2.1), (1276, 660, 62, 2.1), (1190, 566, 68, 2.4), (1080, 516, 73, 2.8), (980, 496, 77, 3), (880, 496, 79, 3), (816, 542, 77.4, 3), (776, 586, 77.4, 3), (738, 640, 77, 3), (707, 632, 77.4, 3)]),
    'Pasarela de la Luna': (2.6, [(905, 1310, 37.4, 2), (905, 1264, 37.1, 2), (905, 1220, 36.8, 2)]),
    'Senda de los Monjes': (3.0, [(-908, 944, 20, 1), (-896, 860, 30, 1), (-868, 772, 42, 1.2), (-898, 700, 53, 1.7), (-948, 640, 60, 2), (-1004, 556, 73, 2.4), (-968, 470, 88, 3), (-1012, 396, 104, 3.2), (-986, 338, 114, 3.7), (-926, 300, 120, 4), (-850, 296, 121, 4), (-760, 326, 121.4, 4), (-660, 330, 121, 4), (-580, 346, 120, 4)]),
    'Camino del Castillo': (3.8, [(-420, -10, 147, 4), (-520, -46, 152, 4.5), (-640, -58, 158, 5), (-750, -44, 164, 5), (-836, -72, 170, 5), (-880, -74, 170, 5), (-926, -112, 171, 5), (-944, -200, 178, 5), (-876, -300, 186, 5), (-790, -362, 188, 5), (-700, -376, 188, 5), (-570, -354, 182, 5), (-452, -280, 172, 5), (-380, -190, 161, 5), (-344, -120, 155, 5)]),
    'Paso del Zorro': (3.8, [(300, -470, 194, 6), (296, -560, 199, 6), (238, -650, 205, 6), (158, -736, 212, 6), (112, -840, 219, 6), (130, -944, 224, 6)]),
    'Camino de las Espadas': (3.6, [(460, 478, 92, 3), (512, 390, 98, 3.2), (590, 300, 106, 3.5), (700, 214, 114, 4), (800, 140, 121, 4.3), (822, 84, 122, 4.5), (806, -20, 130, 4.7), (726, -128, 142, 5), (600, -192, 152, 5), (478, -262, 164, 5), (350, -324, 176, 5), (256, -386, 185, 5), (196, -414, 189, 5.2)]),
}
#  lagos: nombre, e, s, radio, nivel, hondura
LAGOS = [('Lago de la Luna', 905, 1204, 88, 34.6, 2.6), ('Poza del Alba', -966, 672, 8.5, 59.7, .7), ('Poza de la Grulla', -984, 650, 6.5, 60.6, .6), ('Poza del Mono', -998, 626, 7, 61.7, .6)]
ISLA_LUNA = (905, 1204, 31, 36.8)
# lugares con nombre propio: se descubren al llegar. nombre, e, s, cota (None: la del suelo), radio, y una frase
LUGARES = [
    ('Aldea de la Sal', -690, 1532, None, 34, 'Redes al sol y barcas en la arena'), ('Faro de la Grulla', -456, 1500, None, 28, 'La última luz antes del mar abierto'), ('Bambú de los Susurros', -306, 1240, None, 30, 'Dicen que las cañas repiten nombres'),
    ('Lago de la Luna', 905, 1290, None, 40, 'Un pabellón de oro sobre el agua quieta'), ('Túnel de las Glicinas', 1296, 740, None, 34, 'Llueven flores sobre el camino'), ('Pozas del Alba', -960, 652, None, 28, 'Agua caliente que baja en escalones'),
    ('Monasterio de la Campana', -930, 292, None, 36, 'La campana que solo suena para el dragón'), ('Castillo de la Grulla Negra', -874, -76, None, 46, 'Nadie ha bajado su estandarte'), ('Valle de los Mil Budas', -700, -376, None, 34, 'Cada viajero dejó uno'),
    ('Santuario del Zorro Blanco', 130, -940, None, 32, 'Kitsune rezó aquí antes de subir'), ('Islas del Aire', 505, -1010, 240.3, 16, 'Donde el viento hace de puente'), ('Campo de las Mil Espadas', 822, 96, None, 40, 'Una por cada soldado que no volvió'), ('Torre de las Estrellas', 596, -196, None, 26, 'Desde aquí se midió el cielo'),
    ('Torii del Mar', -1500, 1470, None, 18, 'La puerta que mira al amanecer'), ('Bancales del Arroz', -908, 944, None, 18, 'El cielo, repetido en cada charca'), ('Fuente Escondida', 650, 490, None, 14, 'Donde nace el agua del bosque'), ('Mirador de los Arces', -18, -122, None, 16, 'Todo el valle en llamas de otoño'),
]
#  vanos: donde el camino va por el aire. (a, b) en el mapa
VANOS = {'espada': ((142, 820), (274, 820)), 'colgante_1': ((236, 384), (150, 376)), 'colgante_2': ((14, 330), (-76, 330)), 'roto': ((566, -688), (640, -764)), 'piedra': ((772, -888), (846, -962))}
#  tramos con escalinata: (a, b) y cota de cada extremo
GRADAS = [((-282, -166, 160), (-232, -186, 168)), ((1006, -1116, 214), (1104, -1214, 240))]

RIOS = {     # e, s, nivel, semiancho
    'Ryūgawa': [(-30, 150, 163, 4), (-30, 226, 160, 5), (-30, 240, 101, 10), (-30, 300, 100, 8), (-31, 372, 98, 7), (-34, 388, 58, 9), (-60, 470, 54, 8), (-180, 590, 46, 8), (-300, 700, 38, 8), (-410, 810, 29, 9), (-452, 890, 23, 9), (-460, 1010, 19, 9), (-540, 1104, 15, 10), (-660, 1196, 11, 10), (-790, 1262, 7, 11), (-850, 1400, 3, 13), (-880, 1540, 0, 18), (-900, 1700, 0, 28)],
    'Trueno': [(192, 250, 131, 2.4), (192, 306, 128, 3), (192, 318, 86, 6), (192, 440, 82, 5), (194, 520, 62, 5), (202, 540, 36, 7), (206, 640, 16, 8), (200, 760, 11, 9), (214, 900, 9, 10), (196, 1080, 6, 9), (238, 1300, 2, 11), (212, 1540, 0, 16), (200, 1700, 0, 24)],
    'Hondonada': [(640, 440, 90, 1.6), (650, 474, 86, 6), (720, 510, 80, 2.4), (800, 580, 72, 2.8), (876, 610, 68, 9), (960, 670, 64, 3.4), (1100, 860, 46, 4), (1260, 1080, 20, 5), (1420, 1290, 4, 7), (1560, 1460, 0, 12), (1700, 1600, 0, 18)],
}
ISLAS = [(-236, 452, 152, 'isla_2'), (-96, 492, 160, 'isla_1'), (628, -946, 232, 'isla_3'), (1010, -880, 236, 'isla_1'), (262, -1000, 230, 'isla_2'), (384, -1046, 236, 'isla_1'), (505, -1010, 240, 'isla_2')]      # islas del aire: e, s, cota, pieza
AGUJAS_LIBRES = ISLAS[:4]


def ruta():
    """La ruta entera cada 4 m: e, s, cota, capítulo (continuo) y si va por el aire."""
    p = [q for c in CAPITULOS for q in c[3]]; cap = [i for i, c in enumerate(CAPITULOS) for _ in c[3]]
    c = curva(p, 4); q = np.zeros(len(c)); j = 0
    marcas = [int(np.argmin(np.hypot(c[:, 0] - e, c[:, 1] - s))) for e, s, _ in p]
    y = np.interp(np.arange(len(c)), marcas, [k[2] for k in p]); fija = np.zeros(len(c), bool)
    for _ in range(14): z = y.copy(); z[1:-1] = (y[:-2] + 2 * y[1:-1] + y[2:]) / 4; y = z
    for (ae, as_, ay), (be, bs, by) in GRADAS:
        i, j = (int(np.argmin(np.hypot(c[:, 0] - e, c[:, 1] - s))) for e, s in ((ae, as_), (be, bs))); y[i:j + 1] = np.linspace(ay, by, j - i + 1); y[max(0, i - 3):i] = ay; y[j + 1:j + 4] = by
        u = np.linspace(0, 1, j - i + 1)[:, None]; c[i:j + 1, :2] = np.array([ae, as_]) * (1 - u) + np.array([be, bs]) * u
    aire = np.zeros(len(c), bool); a_y = lambda q: next(r[2] for r in p if r[:2] == q)
    for a, b in VANOS.values():
        i, j = (int(np.argmin(np.hypot(c[:, 0] - e, c[:, 1] - s))) for e, s in (a, b)); aire[i + 1:j] = True; u = np.linspace(0, 1, j - i + 1)[:, None]; c[i:j + 1, :2] = np.array(a) * (1 - u) + np.array(b) * u; y[i:j + 1] = np.linspace(a_y(a), a_y(b), j - i + 1); y[max(0, i - 5):i] = a_y(a); y[j + 1:j + 6] = a_y(b)
    k = np.interp(np.arange(len(c)), marcas, cap); d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(c[:, :2], axis=0).T))])
    return dict(e=c[:, 0], s=c[:, 1], y=y, cap=k, aire=aire, d=d)


BAJA = 8                                                  # celdas por muestra de los campos lentos
def lento(f):
    """Lleva un campo calculado a 16 m a la rejilla de 2 m."""
    m = (f.shape[0] - 1); u = np.clip(np.arange(N) / BAJA, 0, m - 1e-3); i = u.astype(int); a = u - i; a = a * a * (3 - 2 * a) * .5 + a * .5
    g = f[i] * (1 - a)[:, None] + f[i + 1] * a[:, None]; return (g[:, i] * (1 - a) + g[:, i + 1] * a).astype(np.float32)


def construye():
    R = ruta(); eb, sb = E[::BAJA, ::BAJA], S[::BAJA, ::BAJA]
    vias = {n: (r, curva(p, 4)) for n, (r, p) in VIAS.items()}; en_ruta = np.column_stack([R['e'], R['s'], R['y'], R['cap']])
    for n, (r, c) in vias.items(): vias[n] = (r, np.column_stack([c, np.full(len(c), R['cap'][np.argmin(np.hypot(R['e'] - c[0, 0], R['s'] - c[0, 1]))])]))
    previas = np.vstack([en_ruta] + [c for _, c in vias.values()])
    for n, (r, p) in CAMINOS.items():                                  # los extremos, justo encima del camino que tocan
        p = [list(q) for q in p]
        for k in (0, -1):
            j = int(np.argmin(np.hypot(previas[:, 0] - p[k][0], previas[:, 1] - p[k][1])))
            if math.hypot(previas[j, 0] - p[k][0], previas[j, 1] - p[k][1]) < 24: p[k][:3] = previas[j, :3]
        vias[n] = (r, curva(p, 4))
    # --- a qué capítulo pertenece cada sitio y qué cota tiene la ruta cerca
    P = np.concatenate([np.column_stack([R['e'], R['s'], R['y'], R['cap']])[::4]] + [c[::5] for _, c in vias.values()])
    num = den = nk = ns = 0; cerca = np.full(eb.shape, 1e9)
    for e, s, y, k in P:
        d2 = (eb - e) ** 2 + (sb - s) ** 2; w = 1 / (d2 + 55 ** 2) ** 1.7; num = num + w * y; den = den + w; w3 = 1 / (d2 + 40 ** 2) ** 2.5; nk = nk + w3 * k; ns = ns + w3 * np.clip((sb - s) / 60, -1, 1); cerca = np.minimum(cerca, d2)
    w3 = 0
    for e, s, y, k in P: w3 = w3 + 1 / ((eb - e) ** 2 + (sb - s) ** 2 + 40 ** 2) ** 2.5
    base = lento(num / den); cap = lento(nk / w3); d0 = lento(np.sqrt(cerca)); sur = lento(np.clip(ns / w3 * 1.15, -1, 1))
    de = lambda k, a=.35, b=.65: suave(k - b, k - a, cap) * suave(k + b, k + a, cap)        # peso de cada capítulo
    fino = distancia(np.column_stack([R['e'], R['s']]), 130)
    for r, c in vias.values(): fino = np.minimum(fino, distancia(c, 130))
    d0 = np.where(fino < 128, fino, np.maximum(d0, 128)); norte = np.clip(-sur, 0, 1); baja = np.clip(sur, 0, 1)

    # --- montes: crecen al alejarse del camino, sobre todo hacia el fondo de la pantalla
    tuerce = (fbm(210, 307, 2) * 34, fbm(210, 311, 2) * 34); picos = crestas(380, 301, 6, e=E * .8 + S * .6 + tuerce[0], s=S * .8 - E * .6 + tuerce[1])
    alto = 16 + 26 * suave(.4, 1.6, cap) + 30 * suave(1.6, 3.4, cap) + 40 * suave(3.6, 5, cap) + 60 * suave(5.6, 6.6, cap)
    lejos = suave(14, 150, d0); h = base + lejos * alto * (.25 + 1.25 * picos) * (.30 + .70 * norte) + fbm(150, 101, 5) * 9 * suave(8, 80, d0) + fbm(44, 401, 3) * 2.2 * suave(4, 24, d0)
    h = h - baja * de(1, .5, .9) * suave(6, 60, d0) * 5
    # la garganta cae a plomo por el lado de la cámara; en la cresta, por los dos
    corte = fbm(38, 421, 4) * 7
    h = h - de(4) * baja * suave(6, 30, d0 + corte) * (54 + 10 * fbm(90, 431, 3)) * (1 - suave(150, 300, d0))
    cresta = suave(5.55, 5.95, cap); h = h - cresta * suave(9, 44, d0 + corte) * (np.maximum(0, h - 96) * .92)
    # marco de cumbres lejanas al norte y al este
    borde = np.maximum(suave(1000, 1700, -S - .10 * E), suave(1250, 1800, E - .25 * S)); h = h + borde * (90 + 210 * picos) * suave(160, 420, d0)

    # --- agujas de piedra que salen de las nubes y de la garganta
    r = np.random.default_rng(12); puestas = []
    def aguja(e, s, radio, cima):
        nonlocal h
        w = ventana(e - radio * 2.4, e + radio * 2.4, s - radio * 2.4, s + radio * 2.4); q = np.hypot(E[w] - e, (S[w] - s) * 1.1) + ruido(17, 911, e=E[w], s=S[w]) * radio * .26 + ruido(7, 917, e=E[w], s=S[w]) * 1.4
        t = suave(radio, radio + 9 + radio * .35, q); tapa = cima + ruido(11, 919, e=E[w], s=S[w]) * 2.2 - (q / radio) ** 2 * 3; h[w] = np.maximum(h[w], tapa * (1 - t) + (h[w] - 5) * t)
    for _ in range(9000):
        if len(puestas) > 150: break
        k = int(r.integers(3)); e, s = (r.uniform(180, 1560), r.uniform(-1640, -330)) if k else (r.uniform(-520, 420), r.uniform(430, 640)); radio = 9 + 17 * r.random() ** 1.6; dd, bb = float(en(d0, e, s)), float(en(base, e, s))
        if dd < radio + (22 if k else 30) or float(en(cap, e, s)) < (5.7 if k else 3.4) or any(math.hypot(e - a, s - b) < radio + c + 16 for a, b, c in puestas) or any(math.hypot(e - a, s - b) < radio + 34 for a, b, _, _ in AGUJAS_LIBRES): continue
        if not k and float(en(cap, e, s)) > 4.6: continue
        al_sur = float(en(sur, e, s)) > 0; cima = bb + (r.uniform(-46, -14) if al_sur and dd < 95 else r.uniform(-22, 62)) if k else bb - r.uniform(16, 44)
        aguja(e, s, radio, cima); puestas.append((e, s, radio))

    # --- costa: playa ancha al sudoeste y acantilado en lo demás
    ang = np.arctan2(S, E); rr = np.hypot(E, S); costa = 1800 + 110 * np.sin(ang * 3 + .6) + 70 * np.sin(ang * 5 - 1) + fbm(480, 11, 5) * 300 + fbm(110, 41, 4) * 46; tierra = costa - rr
    q = (S - 1352) * .94 + (E + 1560) * -.18 + fbm(120, 51, 4) * 34; tierra = mezcla(tierra, -q, suave(-900, -1080, E) * suave(620, 900, S)); tierra = np.minimum(tierra, E + 1660 + fbm(130, 53, 4) * 46)
    tierra = np.minimum(tierra, np.where((E > -1000) & (E < 1500), 1590 - S + fbm(170, 55, 4) * 90, tierra)); arena = suave(-960, -1130, E) * suave(900, 1090, S)
    ancho = mezcla(np.maximum(14, h * .5), 74, arena); t = np.clip(tierra / ancho, 0, 1); fondo = MAR - .9 - np.clip(-tierra, 0, 300) * .055 + fbm(80, 91, 3) * .6
    h = np.where(tierra > 0, mezcla(MAR - .9, np.maximum(h, MAR + 1.1), t ** mezcla(.62, 1.05, arena)), fondo)
    for e, s, q in [(-1690, 1440, 30), (-1610, 1540, 22), (-1380, 1530, 17), (-1250, 1490, 24), (-1740, 1260, 26)]:                # farallones frente a la playa
        w = ventana(e - 70, e + 70, s - 70, s + 70); d = np.hypot(E[w] - e, S[w] - s) + ruido(16, 61, e=E[w], s=S[w]) * 8; h[w] = np.maximum(h[w], mezcla(q * 1.1, -26, suave(q * .45, q * .45 + 12, d)))

    # --- cañones
    def canon(linea, alcance=110):
        """linea: e, s, semiancho, cota del fondo"""
        nonlocal h
        c = curva(linea, 6); d, v = distancia(c, alcance, c[:, 2:4]); d = d + fbm(34, 71, 4) * 6; w, f = v; m = d < alcance - 8; pared = suave(-15, 1, d - w); h = np.where(m & (d < w + 2), np.minimum(h, mezcla(f, np.maximum(h, f), pared)), h)
    canon([(196, 470, 22, 58), (202, 560, 30, 30), (204, 700, 50, 10), (208, 820, 63, 7), (206, 950, 54, 6), (196, 1100, 40, 4), (238, 1300, 34, 0), (212, 1560, 40, -2)])
    canon([(192, 306, 14, 84), (193, 384, 38, 80), (194, 470, 34, 58)]); canon([(-30, 232, 20, 98), (-31, 330, 40, 97), (-32, 372, 30, 95), (-36, 400, 36, 54), (-70, 480, 44, 51)])
    canon([(560, -760, 34, 96), (603, -726, 35, 92), (650, -690, 34, 96)]); canon([(765, -970, 34, 92), (809, -925, 35, 90), (860, -880, 34, 92)])

    # --- caminos: asientan el terreno salvo donde van por el aire
    camino = np.full((N, N), 1e3, np.float32); lineas = {}
    def asienta(c, y, aire, radio, nombre, cap_):
        nonlocal h, camino
        d, v = distancia(np.column_stack([c[:, 0], c[:, 1]]), radio + 34, np.column_stack([y, aire.astype(float)])); dd = d - radio + ruido(9, 801) * .5; libre = 1 - suave(.02, .5, v[1])
        talud = 1 - suave(.8, mezcla(5, 26, suave(1, 16, np.abs(v[0] - h))), dd); talud = np.where(h > v[0], talud, 1 - suave(.8, mezcla(4, 12, suave(1, 16, np.abs(v[0] - h))), dd)); h = np.where(d < radio + 34, mezcla(h, v[0], talud * libre), h); camino = np.minimum(camino, np.where(libre > .5, dd, 1e3))
        lineas[nombre] = dict(radio=radio, puntos=np.column_stack([c[:, 0], c[:, 1], y, cap_]))
    radios = np.interp(R['cap'], np.arange(7), [c[2] for c in CAPITULOS])
    for n, (rad, c) in vias.items(): asienta(c[:, :2], c[:, 2], np.zeros(len(c), bool), rad, n, c[:, 3])
    asienta(np.column_stack([R['e'], R['s']]), R['y'], R['aire'], 4.4, 'ruta', R['cap'])
    # explanadas: cumbre, sellos y descansos
    for e, s, q, y in EXPLANADAS:
        d = np.hypot(E - e, S - s) + fbm(16, 821, 3) * 1.2; h = np.where(d < q + 26, mezcla(h, y, 1 - suave(q + .5, q + 7 + 12 * suave(0, 20, np.abs(h - y)), d)), h); camino = np.minimum(camino, d - q + 1.5)
    ce, cs, cy = CUMBRE; d = np.hypot(E - ce, S - cs); h = np.where(d < 95, mezcla(h, cy - .02, 1 - suave(52, 60 + 14 * fbm(20, 831, 3), d)), h)

    # --- ríos y cascadas
    nivel = np.full((N, N), MAR, np.float32); flujo = np.zeros((2, N, N), np.float32); agua = np.full((N, N), 1e4, np.float32); cascadas = []
    for nombre, puntos in RIOS.items():
        c = curva(puntos, 4); ks = [int(np.argmin(np.hypot(c[:, 0] - p[0], c[:, 1] - p[1]))) for p in puntos]; c[:, 2] = np.interp(np.arange(len(c)), ks, [p[2] for p in puntos]); c[:, 3] = np.interp(np.arange(len(c)), ks, [p[3] for p in puntos]); tt = np.gradient(c[:, :2], axis=0); tt /= np.linalg.norm(tt, axis=1)[:, None] + 1e-9
        for a, b in zip(puntos, puntos[1:]):
            if a[2] - b[2] > 15 and math.dist(a[:2], b[:2]) < 24: cascadas.append(dict(a=a, b=b))
        d, v = distancia(c, 60, np.column_stack([c[:, 2], c[:, 3], tt])); m = d < 60; semi, niv = v[1] + fbm(20, 601, 2) * 1.1, v[0]; o = d - semi; hondo = 1.5
        cauce = np.where(o < 0, niv - hondo * suave(0, .8, np.clip(-o / np.maximum(semi, 1), 0, 1)), niv + .1 + np.clip(o, 0, 99) * .22); alza = np.maximum(h, niv + .55 + np.clip(o, 0, 6) * .1)
        hh = np.where(o < 0, cauce, mezcla(np.minimum(cauce, alza), alza, suave(0, 13, o))); hh = np.where(o > 9, h, hh); hh = np.where(tierra > 4, hh, np.minimum(hh, h)); h = np.where(m, hh, h)
        pinta = m & (o < 4) & (tierra > -10); nivel = np.where(pinta, np.maximum(niv, MAR), nivel); agua = np.where(m, np.minimum(agua, o), agua)
        for k in (0, 1): flujo[k] = np.where(m & (o < 6), v[2 + k] * 1.1, flujo[k])
    for nombre, le, ls, lr, ln, hondo in LAGOS:                        # lagos y pozas: orilla suave y fondo que no se vadea más que en las pozas
        d = np.hypot(E - le, S - ls) - lr + fbm(max(14, lr * .5), 607, 2) * min(3, lr * .10); f = min(16, lr * .4); m = d < f + 12; orilla_ = np.maximum(h, ln + .35 + np.clip(d, 0, 9) * .05)
        hh = np.where(d < 0, ln - .25 - hondo * suave(0, f, -d), mezcla(ln + .1 + np.clip(d, 0, 99) * .16, orilla_, suave(0, 6, d))); h = np.where(m, np.where(d > f, np.maximum(h, ln + .5), hh), h); pinta = d < 3; nivel = np.where(pinta, ln, nivel); agua = np.where(m, np.minimum(agua, d), agua); camino = np.where(d < 1, np.maximum(camino, 3), camino); flujo[0] = np.where(pinta, .08, flujo[0]); flujo[1] = np.where(pinta, .03, flujo[1])
    le, ls, lr, ly = ISLA_LUNA; d = np.hypot(E - le, S - ls) - lr + fbm(18, 613, 2) * 1.6; h = np.where(d < 9, mezcla(np.maximum(h, 0), ly, 1 - suave(0, 7, d)), h); agua = np.where(d < 0, np.clip(-d, 0, 30), agua); nivel = np.where(d < -2, MAR, nivel); camino = np.where(d < 1, np.minimum(camino, np.hypot(E - le, S - ls - 16) - 13), camino)
    for _ in range(2):          # los riscos, lo justo para que la rejilla no los dibuje en dientes
        gy, gx = np.gradient(h, PASO); pende = difumina(np.maximum(np.abs(gx), np.abs(gy)), 2); firme = suave(.4, 3, camino) * suave(.5, 4, np.abs(agua)) * (tierra > -20); h = mezcla(h, difumina(h, 2), suave(1.4, 2.4, pende) * firme)
    agua = np.where((tierra < 0) | (h < MAR), np.minimum(agua, np.where(h < MAR, -1, 1)), agua); agua = np.where(tierra < 60, np.minimum(agua, np.maximum(tierra * .12, -8)), agua)
    for a, b in VANOS.values():                                       # nada asoma por encima de un puente
        l = math.dist(a, b); u = ((b[0] - a[0]) / l, (b[1] - a[1]) / l); q = (E - a[0]) * u[0] + (S - a[1]) * u[1]; w = np.abs((E - a[0]) * u[1] - (S - a[1]) * u[0]); ya, yb = (float(R['y'][int(np.argmin(np.hypot(R['e'] - p_[0], R['s'] - p_[1])))]) for p_ in (a, b)); borde = np.minimum(q, l - q); h = np.where((borde > 1) & (w < 12), np.minimum(h, ya + (yb - ya) * q / l - .6 * borde), h)
    return dict(h=h.astype(np.float32), nivel=nivel, flujo=flujo, agua=agua, tierra=tierra, camino=camino, cap=cap, d0=d0, sur=sur, ruta=R, lineas=lineas, cascadas=cascadas, arena=arena)


# explanadas de combate: nombre, e, s, radio, cota, rivales. Llanas, despejadas y con su propio marco (dragon_trazado.py)
COMBATES = [('Arena de los Náufragos', -1230, 1330, 23, 5, ['recluta', 'recluta', 'recluta']), ('Pradera de los Duelos', -770, 1128, 25, 18, ['veterano', 'recluta', 'recluta']), ('Explanada del Juramento', -10, 800, 25, 47, ['veterano', 'veterano', 'recluta']),
            ('Claro de los Kami', 764, 745, 23, 71, ['veterano', 'recluta', 'recluta', 'recluta']), ('Meseta del Trueno', -270, 286, 22, 127, ['campeon']), ('Terraza de los Arces', 60, -326, 23, 181, ['veterano', 'veterano', 'veterano']),
            ('Explanada de las Nubes', 440, -556, 24, 198, ['veterano', 'recluta', 'recluta']), ('Umbral del Dragón', 924, -1034, 21, 212, ['veterano', 'veterano'])]
EXPLANADAS = [(e, s, r, y) for _, e, s, r, y, _ in COMBATES] + [(-1500, 1470, 11, 2.2), (-908, 944, 9, 20), (-738, 884, 24, 40), (452, 756, 17, 60), (896, 636, 21, 69), (650, 490, 7, 86.6), (-572, 346, 15, 120), (-18, -122, 11, 169), (560, 930, 10, 63), (-380, -92, 11, 152), (330, 836, 12, 55),
    (-690, 1532, 17, 5), (-456, 1500, 15, 22), (-306, 1240, 10, 30), (-950, 640, 9, 60.2), (-930, 288, 30, 120), (-880, -84, 44, 170), (-700, -384, 19, 188), (130, -946, 23, 224), (822, 88, 33, 122), (596, -200, 17, 152)]


if __name__ == '__main__':
    import sys, time
    t = time.time(); m = construye(); h = m['h']; print('relieve', time.time() - t, h.min(), h.max(), 'ruta', m['ruta']['d'][-1], len(m['cascadas']))
    gy, gx = np.gradient(h, PASO); luz = np.clip((.62 - gx * .5 - gy * .5) / np.sqrt(1 + gx ** 2 + gy ** 2) * 1.15, .1, 1.4)[..., None]; a = np.clip(h / 260, 0, 1)[..., None]
    c = (np.array([.35, .5, .3]) * (1 - a) + np.array([.9, .88, .85]) * a) * luz; c[m['nivel'] > h + .05] = (.2, .45, .7); c[m['camino'] < 0] = (.9, .6, .2); png(sys.argv[-1], (np.clip(c, 0, 1) * 255).astype(np.uint8)[::2, ::2])
