"""La Capital del Dragón: de la montaña de la senda a una ciudad como Tokio. Ruta, relieve, bahía y canales.
Marco del mapa: e a la derecha, s hacia abajo. La azotea de la arena final cae en el origen del juego (x = 0, z = 0)."""
import math
import numpy as np
from mundo_base import *

MAR = 0.0; CALLE = 6.0                                   # cota del agua y de la ciudad
CUMBRE = (1240, -820, 196.0)
CENTRO = (-CUMBRE[1], CUMBRE[0])
def a_juego(e, s): return s + CENTRO[0], CENTRO[1] - e
def rumbo(de, ds): return math.atan2(ds, -de)

# --- siete capítulos seguidos: (e, s, cota). En la ciudad las esquinas caen sobre la cuadrícula de calles
CAPITULOS = [
    ('nubes', 'Descenso de las Nubes', 4.6, [(-1690, -1190, 236), (-1600, -1150, 232), (-1510, -1080, 222), (-1450, -980, 208), (-1470, -880, 192), (-1400, -790, 176), (-1290, -760, 160), (-1210, -690, 143)]),
    ('colinas', 'Colinas del Verano', 4.0, [(-1150, -600, 128), (-1180, -500, 112), (-1110, -410, 98), (-1000, -370, 84), (-930, -300, 70), (-985, -210, 58), (-945, -110, 47), (-870, -30, 40)]),
    ('bahia', 'Gran Puente de la Bahía', 6.0, [(-805, 70, 38), (-755, 135, 38), (-690, 150, 38), (-420, 150, 38), (-150, 150, 38), (66, 150, 6), (160, 150, 6)]),
    ('faroles', 'Barrio de los Faroles', 5.4, [(240, 150, 6), (240, 330, 6), (330, 330, 6), (430, 330, 6), (540, 330, 6), (640, 330, 6), (640, 215, 6)]),
    ('neon', 'Ciudad Eléctrica', 6.0, [(640, 60, 6), (730, 60, 6), (820, 60, 6), (820, -160, 6), (820, -290, 6)]),
    ('cruce', 'El Gran Cruce', 7.0, [(940, -290, 6), (1060, -290, 6), (1060, -372, 6)]),
    ('cielo', 'Autopista del Cielo', 5.0, [(1060, -540, 30), (1030, -590, 34), (970, -612, 38), (890, -620, 40), (838, -690, 46), (850, -775, 50), (930, -826, 55), (1040, -800, 58), (1140, -748, 58), (1196, -752, 58), (1236, -766, 58)]),
]
VIAS = {     # desvíos: semiancho y puntos
    'Escalera del Santuario': (3.2, [(-1110, -410, 98), (-1190, -370, 104), (-1262, -310, 110)]),
    'Senda de la Cascada': (3.0, [(-1400, -790, 176), (-1350, -860, 172), (-1290, -905, 168)]),
    'Paseo del Parque': (3.0, [(-930, -300, 70), (-850, -330, 72), (-775, -330, 70)]),
    'Bajada al Puerto': (4.0, [(-805, 70, 38), (-872, 130, 30), (-880, 220, 19), (-838, 300, 9), (-780, 338, 5)]),
}
CALLES_VIA = {     # desvíos por la ciudad: van por calles que ya existen
    'Jardín de la Pagoda': [(540, 330, 6), (540, 440, 6), (528, 466, 6), (529, 482, 6), (540, 486, 6)],
    'Callejón de los Gatos': [(240, 150, 6), (330, 150, 6), (330, 60, 6)],
    'Calle del Cine': [(820, -120, 6), (900, -120, 6), (900, -200, 6)],
}
#  tramos por el aire, con tablero propio de 12 m por pieza: (desde, hasta)
AIRE = {'puente': ((-690, 150), (66, 150)), 'autopista': ((1060, -372), (1236, -766))}
TESELA = 12.0; ALZAS = (0, .5, 1, 1.5, 2)

# explanadas de combate: nombre, e, s, radio, cota, rivales
COMBATES = [('Mirador de las Nubes', -1470, -880, 21, 192, ['recluta', 'recluta', 'recluta']), ('Parque de los Cerezos', -930, -300, 22, 70, ['veterano', 'recluta', 'recluta']), ('Corazón del Puente', -420, 150, 21, 38, ['veterano', 'veterano', 'recluta']),
            ('Patio del Gran Farol', 540, 330, 23, 6, ['veterano', 'recluta', 'recluta', 'recluta']), ('Plaza del Rayo', 820, -160, 21, 6, ['campeon']), ('El Gran Cruce', 1060, -290, 25, 6, ['veterano', 'veterano', 'veterano']),
            ('Nudo del Cielo', 890, -620, 22, 40, ['veterano', 'recluta', 'recluta']), ('Umbral de la Torre', 1140, -748, 21, 58, ['veterano', 'veterano'])]
EXPLANADAS = [(e, s, r, y) for _, e, s, r, y, _ in COMBATES[:2]] + [(-1262, -310, 16, 110), (-1290, -905, 9, 168), (-775, -330, 12, 70), (-780, 338, 18, 5), (-1690, -1190, 26, 236)]

# --- cuadrícula: posición de cada calle y las que son avenida
EV = [60, 150, 240, 330, 430, 540, 640, 730, 820, 900, 980, 1060, 1150, 1240, 1330, 1420, 1520, 1620, 1720]
SV = [-1270, -1180, -1100, -1010, -930, -820, -700, -620, -540, -455, -372, -290, -200, -120, -30, 60, 150, 270, 330, 420, 510, 600, 690]
ANCHAS = {('v', 240): 5.4, ('h', 330): 5.4, ('h', 150): 6, ('v', 640): 6, ('h', 60): 6, ('v', 820): 7, ('h', -290): 9, ('v', 1060): 9, ('v', 1420): 8, ('h', -540): 8, ('h', -930): 7.5, ('v', 980): 7, ('h', 510): 7, ('v', 1240): 7}
CANAL = (215, 9.0)                                        # s y semiancho del canal que cruza la ciudad
VIA_TREN = 104.0                                          # s de la línea elevada


def recta(p, paso=4.0, corte=9.0):
    """Quebrada densa con las esquinas matadas: sin los bombeos de una curva suave."""
    q = [np.array(p[0], float)]
    for a, b, c in zip(p, p[1:], p[2:]):
        a, b, c = (np.array(v, float) for v in (a, b, c)); u, v = a - b, c - b; lu, lv = np.linalg.norm(u[:2]), np.linalg.norm(v[:2]); k = min(corte, lu * .45, lv * .45)
        if abs(u[0] * v[1] - u[1] * v[0]) / lu / lv < .02: q.append(b); continue
        for t in np.linspace(0, 1, 5): q.append((1 - t) ** 2 * (b + u / lu * k) + 2 * t * (1 - t) * b + t * t * (b + v / lv * k))
    q.append(np.array(p[-1], float)); r = [q[0]]
    for a, b in zip(q, q[1:]): n = max(1, round(np.linalg.norm(b[:2] - a[:2]) / paso)); r += [a + (b - a) * i / n for i in range(1, n + 1)]
    return np.array(r)


def cerca(c, e, s): return int(np.argmin(np.hypot(c[:, 0] - e, c[:, 1] - s)))


def ruta():
    """La ruta cada pocos metros: e, s, cota, capítulo continuo y si va por el aire. Los tramos del aire salen en teselas."""
    p = [q for c in CAPITULOS for q in c[3]]; cap = [i for i, c in enumerate(CAPITULOS) for _ in c[3]]; n0 = sum(len(c[3]) for c in CAPITULOS[:2]) + 2
    monte = curva(p[:n0 + 1], 4)[:-1]; plano = recta([*p[n0:n0 + 1], *p[n0 + 1:-10]]); alto = curva(p[-11:], 4)[1:]; c = np.vstack([monte, plano, alto])
    marcas = [cerca(c, e, s) for e, s, _ in p]; y = np.interp(np.arange(len(c)), marcas, [q[2] for q in p]); z = y.copy()
    for _ in range(14): z[1:-1] = (z[:-2] + 2 * z[1:-1] + z[2:]) / 4
    i0 = cerca(c, *AIRE['puente'][0]); y[:i0] = z[:i0]; k = np.interp(np.arange(len(c)), marcas, cap); teselas = []; aire = np.zeros(len(c), bool); d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(c[:, :2], axis=0).T))])
    llanas = [(e, s, r + 7) for _, e, s, r, _, _ in COMBATES] + [(1236, -766, 14)]
    for nombre, (a, b) in AIRE.items():
        i, j = cerca(c, *a), cerca(c, *b); n = round((d[j] - d[i]) / TESELA); q = np.linspace(d[i], d[j], n + 1); E_, S_, Y = (np.interp(q, d, v) for v in (c[:, 0], c[:, 1], y)); cota = [Y[0]]
        for t in range(n):
            falta = Y[t + 1] - cota[-1]; quieto = any(math.hypot((E_[t] + E_[t + 1]) / 2 - e, (S_[t] + S_[t + 1]) / 2 - s) < r for e, s, r in llanas); alza = 0 if quieto else min(ALZAS, key=lambda v: abs(v - abs(falta))) * (1 if falta > 0 else -1); cota.append(cota[-1] + alza); teselas.append((nombre, E_[t], S_[t], E_[t + 1], S_[t + 1], cota[-2], cota[-1]))
        y[i:j + 1] = np.interp(d[i:j + 1], q, cota); aire[i + 1:j + 1 if nombre == 'autopista' else j] = True; print('   aire', nombre, n, 'teselas, acaba en', cota[-1], 'y se quería', Y[-1])
    return dict(e=c[:, 0], s=c[:, 1], y=y, cap=k, aire=aire, d=d, teselas=teselas)


BAJA = 8
def lento(f):
    m = f.shape[0] - 1; u = np.clip(np.arange(N) / BAJA, 0, m - 1e-3); i = u.astype(int); a = u - i; a = a * a * (3 - 2 * a) * .5 + a * .5
    g = f[i] * (1 - a)[:, None] + f[i + 1] * a[:, None]; return (g[:, i] * (1 - a) + g[:, i + 1] * a).astype(np.float32)


def construye():
    R = ruta(); eb, sb = E[::BAJA, ::BAJA], S[::BAJA, ::BAJA]; vias = {n: (r, curva(p, 4)) for n, (r, p) in VIAS.items()}; monte = R['cap'] < 2.12
    P = np.concatenate([np.column_stack([R['e'], R['s'], R['y'], R['cap']])[monte][::4]] + [np.column_stack([c[:, 0], c[:, 1], c[:, 2], np.full(len(c), R['cap'][cerca(np.column_stack([R['e'], R['s']]), c[0, 0], c[0, 1])])])[::5] for _, c in vias.values()])
    num = den = nk = w3 = ns = 0; cerq = np.full(eb.shape, 1e9)
    for e, s, y, k in P:
        d2 = (eb - e) ** 2 + (sb - s) ** 2; w = 1 / (d2 + 55 ** 2) ** 1.7; num = num + w * y; den = den + w; q = 1 / (d2 + 40 ** 2) ** 2.5; nk = nk + q * k; w3 = w3 + q; ns = ns + q * np.clip((sb - s) / 60, -1, 1); cerq = np.minimum(cerq, d2)
    base, cap, sur, d0 = lento(num / den), lento(nk / w3), lento(np.clip(ns / w3 * 1.15, -1, 1)), lento(np.sqrt(cerq)); fino = distancia(np.column_stack([R['e'], R['s']])[monte], 130)
    for r, c in vias.values(): fino = np.minimum(fino, distancia(c, 130))
    d0 = np.where(fino < 128, fino, np.maximum(d0, 128)); norte, baja = np.clip(-sur, 0, 1), np.clip(sur, 0, 1)

    # --- la sierra del oeste, que se despeña en la bahía, y el telón de montes del norte y del este
    tuerce = fbm(210, 307, 2) * 34, fbm(210, 311, 2) * 34; picos = crestas(380, 301, 6, e=E * .8 + S * .6 + tuerce[0], s=S * .8 - E * .6 + tuerce[1]); lejos = suave(14, 150, d0)
    h = base + lejos * (34 + 60 * suave(1.4, .2, cap)) * (.25 + 1.25 * picos) * (.30 + .70 * norte) + fbm(150, 101, 5) * 9 * suave(8, 80, d0) + fbm(44, 401, 3) * 2.2 * suave(4, 24, d0)
    corte = fbm(38, 421, 4) * 7; h = h - suave(.9, .5, cap) * suave(9, 44, d0 + corte) * np.maximum(0, h - 96) * mezcla(.35, .85, baja)          # el descenso va por una cresta entre nubes
    h = h * suave(2050, 1500, np.hypot(E * 1.0, S * .9) + fbm(200, 471, 4) * 120) + 4
    costa = -640 + fbm(230, 11, 5) * 150 + fbm(70, 41, 4) * 26 + 70 * suave(300, -500, S); firme = suave(110, 40, distancia([(-805, 70), (-690, 150)], 130)); costa = np.maximum(costa, mezcla(-9e3, -664, firme > .5)); tierra = costa - E; tierra = np.where(np.hypot(E + 780, S - 338) < 60, np.maximum(tierra, 40 - np.hypot(E + 780, S - 338) + 14), tierra)
    fondo = MAR - 5 + fbm(80, 91, 3) * .8; oeste = np.where(tierra > 0, mezcla(MAR - .9, np.maximum(h, MAR + 1.1), suave(0, np.maximum(7, h * .42), tierra)), np.maximum(fondo, MAR - .9 + tierra * .2))
    # --- la ciudad: una mesa a cota 6 con muelles a plomo
    borde = np.maximum(rect(-1200, 2400, -2400, 742, 40), -96 + 210 * suave(-560, -900, S) - 900 * suave(-1180, -1420, S) - E); llano = CALLE + 0 * E; telon = np.maximum(suave(1290, 1640, -S - .06 * E), suave(1760, 1960, E)); telon = np.maximum(telon, suave(60, -520, E) * suave(1120, 1420, -S)); picos2 = crestas(420, 901, 6, e=E * .82 + S * .57 + tuerce[0] * 2.2, s=S * .82 - E * .57 + tuerce[1] * 2.2); telon = telon * suave(0, 320, -borde); llano = llano + telon * (24 + 210 * picos2 ** 1.2)
    ciudad = suave(1.2, -.8, borde); h = mezcla(np.where(borde < 60, np.maximum(oeste, 0 * E - 5), oeste), llano, ciudad)
    union = suave(-1000, -1220, S) * suave(700, -100, np.abs(E + 300)) * suave(-800, -500, E) * (1 - ciudad * .0); h = np.maximum(h, union * (30 + 170 * picos) - 6 * (1 - union)); tierra = np.maximum(np.maximum(tierra, -borde), np.where(union > .1, 60, -1e3)); ciudad = ciudad * (1 - suave(.02, .3, telon)) * (1 - suave(.1, .4, union * (h > 9)))
    s0, sr = CANAL; canal = np.maximum(np.abs(S - s0) - sr, -(E + 200)); canal = np.where(E > 1900, 99, canal); h = np.where((ciudad > .5) & (canal < 0), -2.6, h); tierra = np.where((E > -140) & (canal < 30) & (ciudad > .5), np.minimum(tierra, canal), tierra)

    h = np.maximum(h, -8)
    # --- agujas de piedra entre las nubes, al pie del descenso
    r = np.random.default_rng(12); puestas = []
    for _ in range(4000):
        if len(puestas) > 46: break
        e, s, radio = r.uniform(-1900, -1120), r.uniform(-1500, -560), 9 + 17 * r.random() ** 1.6; dd = float(en(d0, e, s))
        if dd < radio + 24 or float(en(cap, e, s)) > .95 or any(math.hypot(e - a, s - b) < radio + c + 16 for a, b, c in puestas): continue
        cima = float(en(base, e, s)) + (r.uniform(-60, -22) if float(en(sur, e, s)) > 0 and dd < 95 else r.uniform(-26, 40)); w = ventana(e - radio * 2.4, e + radio * 2.4, s - radio * 2.4, s + radio * 2.4); q = np.hypot(E[w] - e, (S[w] - s) * 1.1) + ruido(17, 911, e=E[w], s=S[w]) * radio * .26 + ruido(7, 917, e=E[w], s=S[w]) * 1.4
        t = suave(radio, radio + 9 + radio * .35, q); h[w] = np.maximum(h[w], (cima + ruido(11, 919, e=E[w], s=S[w]) * 2.2 - (q / radio) ** 2 * 3) * (1 - t) + (h[w] - 5) * t); puestas.append((e, s, radio))

    # --- caminos de la montaña
    camino = np.full((N, N), 1e3, np.float32); lineas = {}
    def asienta(c, y, aire, radio, nombre):
        nonlocal h, camino
        d, v = distancia(c, radio + 34, np.column_stack([y, aire.astype(float)])); dd = d - radio + ruido(9, 801) * .5; libre = 1 - suave(.02, .5, v[1]); hondo = suave(1, 16, np.abs(v[0] - h)); talud = np.where(h > v[0], 1 - suave(.8, mezcla(5, 26, hondo), dd), 1 - suave(.8, mezcla(4, 12, hondo), dd)); h = np.where(d < radio + 34, mezcla(h, v[0], talud * libre), h); camino = np.minimum(camino, np.where(libre > .5, dd, 1e3))
    for n, (rad, c) in vias.items(): asienta(c[:, :2], c[:, 2], np.zeros(len(c), bool), rad, n); lineas[n] = dict(radio=rad, puntos=c[:, :3])
    for n, p in CALLES_VIA.items(): lineas[n] = dict(radio=4, puntos=recta(p))
    asienta(np.column_stack([R['e'], R['s']])[monte], R['y'][monte], R['aire'][monte], 4.6, 'ruta'); lineas['ruta'] = dict(radio=4.4, puntos=np.column_stack([R['e'], R['s'], R['y']]))
    for e, s, q, y in EXPLANADAS: d = np.hypot(E - e, S - s) + fbm(16, 821, 3) * 1.2; h = np.where(d < q + 26, mezcla(h, y, 1 - suave(q + .5, q + 7 + 12 * suave(0, 20, np.abs(h - y)), d)), h); camino = np.minimum(camino, d - q + 1.5)
    q = distancia([(-690, 150), (-600, 150)], 30); estribo = lambda h: np.where((E > -700) & (q < 16), np.minimum(h, 38 - np.maximum(0, E + 688) * 1.6), h); h = estribo(h)

    # --- una cascada junto al santuario de la cascada
    nivel = np.full((N, N), MAR, np.float32); flujo = np.zeros((2, N, N), np.float32); agua = np.full((N, N), 1e4, np.float32); cascadas = []
    for _ in range(2): gy, gx = np.gradient(h, PASO); pende = difumina(np.maximum(np.abs(gx), np.abs(gy)), 2); firme = suave(.4, 3, camino) * (1 - suave(.0, .2, ciudad)) * (borde > 6); h = mezcla(h, difumina(h, 2), suave(1.4, 2.4, pende) * firme)
    agua = np.where(h < MAR, np.minimum(agua, -np.clip(MAR - h, 0, 9)), agua); agua = np.where(np.abs(tierra) < 60, np.minimum(agua, np.where(h < MAR, -1, np.maximum(np.abs(tierra) * .4, .5))), agua)
    h = np.maximum(estribo(h), -8); dr = np.minimum(distancia(np.column_stack([R['e'], R['s']]), 260), d0)
    return dict(h=h.astype(np.float32), nivel=nivel, flujo=flujo, agua=agua, tierra=tierra, camino=camino, cap=np.where(E > -640, np.maximum(cap, 2), cap), d0=dr, sur=sur, ruta=R, lineas=lineas, cascadas=cascadas, ciudad=ciudad, canal=canal, picos=picos)


if __name__ == '__main__':
    import sys, time
    t = time.time(); m = construye(); h = m['h']; R = m['ruta']; print('relieve', time.time() - t, h.min(), h.max(), 'ruta', R['d'][-1], [round(float(R['d'][np.searchsorted(R['cap'], k)])) for k in range(7)])
    gy, gx = np.gradient(h, PASO); luz = np.clip((.62 - gx * .5 - gy * .5) / np.sqrt(1 + gx ** 2 + gy ** 2) * 1.15, .1, 1.4)[..., None]; a = np.clip(h / 260, 0, 1)[..., None]
    c = (np.array([.35, .5, .3]) * (1 - a) + np.array([.9, .88, .85]) * a) * luz; c = np.where(m['ciudad'][..., None] > .5, np.array([.5, .5, .55]), c); c[m['nivel'] > h + .05] = (.2, .45, .7); c[m['camino'] < 0] = (.9, .6, .2)
    for e, s in zip(R['e'], R['s']): i, j = int((s + 2048) / 2), int((e + 2048) / 2); c[i - 3:i + 4, j - 3:j + 4] = (.9, .1, .1)
    png(sys.argv[-1], (np.clip(c, 0, 1) * 255).astype(np.uint8)[::2, ::2])
