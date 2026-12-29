"""Relieve, costa, ríos y caminos del mundo de 4 × 4 km. Todo en el marco del mapa (e, s)."""
import math
import numpy as np
from mundo_base import *

# --- zonas: nombre, e, s, radio con el que se anuncia, cota
ZONAS = {
    'distrito': ('Distrito de la Luna Roja', 60, -20, 230, 0), 'arrabal': ('Arrabal del Templo de la Luna', -380, -10, 190, 0),
    'norte': ('Barrio de Kita', 60, -380, 230, 0), 'este': ('Barrio de la Seda', 400, 0, 210, 0), 'sur': ('Barrio de Minami', 60, 340, 230, 0),
    'molino': ('Arrabal del Molino', -640, -440, 230, 5), 'faroles': ('Colina de los Faroles', 400, -850, 220, 20),
    'arrozales': ('Vega de los Arrozales', -800, 590, 330, 1.5), 'dique': ('Barrio del Dique', 210, 850, 230, 1),
    'industria': ('Polígono de Hierro', 1030, 330, 330, 0), 'puerto': ('Puerto de Hierro', 1080, 730, 170, -3.4),
    'castillo': ('Castillo de la Garza Rota', 1060, -1040, 260, 96), 'mil': ('Templo de las Mil Gradas', -1060, -1080, 210, 92),
    'lago': ('Lago del Espejo', -1260, 130, 260, 8), 'arces': ('Templo de los Arces', -560, 1130, 170, 14),
    'estandartes': ('Llano de los Estandartes', 480, 1320, 220, 6), 'cantera': ('Cantera de Kuro', 160, -1290, 170, 44),
    'vapor': ('Fuentes de Vapor', -420, -1130, 130, 46), 'bambu': ('Mar de Bambú', -1120, -470, 260, 14),
    'pescadores': ('Aldea de los Pescadores', -130, 1590, 170, -3.6), 'faro': ('Cabo del Faro', 1500, 1010, 130, 14),
    'tumbas': ('Cementerio de las Mil Linternas', 1330, -420, 160, 24), 'cedros': ('Bosque de los Cedros', -160, -800, 220, 18),
}

# --- agua: puntos (e, s, nivel, semiancho)
RIOS = {
    'Kurokawa': [(40, -1640, 128, 4), (110, -1480, 96, 5), (330, -1400, 66, 6), (380, -1230, 46, 7), (250, -1090, 34, 8), (170, -960, 20, 9), (150, -800, 8, 10), (260, -650, 0, 11),
                 (520, -640, -2.6, 12), (680, -500, -3, 13), (690, -300, -3.3, 14), (672, -80, -3.6, 14), (700, 140, -3.9, 15), (690, 380, -4.3, 15), (650, 600, -4.7, 16), (560, 790, -5, 17), (620, 1000, -5.4, 19), (760, 1150, -5.8, 24), (930, 1240, -6, 34)],
    'Sauces': [(-1190, 200, 6, 8), (-1040, 260, 4.6, 8), (-900, 300, 2.6, 9), (-740, 280, .4, 9), (-600, 320, -1.4, 10), (-480, 420, -2.4, 10), (-420, 600, -3, 11), (-330, 760, -3.6, 11), (-360, 940, -4.2, 12), (-240, 1130, -4.8, 13), (-290, 1330, -5.4, 14), (-360, 1500, -5.8, 18), (-420, 1660, -6, 26)],
}
ARROYOS = {
    'Mil Gradas': [(-930, -1290, 118, 1.6), (-870, -1120, 84, 2), (-900, -930, 52, 2.4), (-960, -760, 27, 2.8), (-1000, -560, 16, 3), (-1100, -340, 11.5, 3.2), (-1190, -160, 9, 3.4), (-1230, -20, 7, 4)],
    'Cedros': [(-250, -1330, 92, 1.6), (-330, -1200, 62, 2), (-330, -1020, 34, 2.6), (-300, -860, 19, 3), (-380, -700, 9, 3.2), (-470, -610, 5, 3.4), (-520, -480, 2, 3.4), (-640, -260, .4, 3.6), (-720, -80, -.2, 3.8), (-790, 120, .6 - .5, 4), (-760, 282, .1, 4.4)],
    'Garza': [(1270, -900, 60, 1.6), (1180, -760, 38, 2), (1040, -640, 18, 2.6), (900, -560, 6, 3), (790, -470, -1, 3.4), (690, -430, -3, 4)],
    'Dique': [(-60, 940, 2.4, 2.6), (-130, 1010, -.6, 3), (-190, 1050, -3, 3.2), (-255, 1105, -4.7, 3.6)],
    'Tumbas': [(1420, -250, 22, 1.8), (1300, -120, 9, 2.4), (1130, -40, 1, 2.8), (960, 40, -2.4, 3.2), (820, 30, -3, 3.4), (700, 60, -3.8, 4)],
    'Estandartes': [(130, 1130, 8, 1.8), (240, 1190, 5, 2.2), (300, 1300, 2.6, 2.6), (240, 1430, 0, 3), (280, 1570, -4, 3.4), (330, 1700, -6, 6)],
}
LAGO = (-1260, 130, 205, 8.0 - 2.0)       # e, s, radio, nivel
BALSAS = [(-420, -1130, 13, 45.4), (-392, -1150, 7, 46.2), (-446, -1108, 8, 44.6), (180, -1318, 30, 27.5), (-575, 1085, 17, 12.9)]   # termas, fondo de la cantera, estanque

# --- caminos de tierra: (e, s[, cota]); la cota se deja libre salvo donde importa
CAMINOS = {
    'Ronda del Molino': (4.2, [(-262, -250), (-380, -300), (-500, -380), (-640, -440), (-780, -420), (-930, -470), (-1090, -470)]),
    'Senda del Bambú': (3.4, [(-1090, -470), (-1190, -600), (-1130, -760), (-1040, -850), (-1060, -930)]),
    'Camino de los Cedros': (3.8, [(-60, -560), (-90, -680), (-190, -790), (-230, -930), (-330, -1090), (-430, -1165)]),
    'Subida de la Cantera': (4.2, [(20, -600), (10, -760), (60, -900), (20, -1050), (90, -1190), (140, -1250)]),
    'Paso de las Termas': (3.2, [(-430, -1165), (-560, -1180), (-700, -1130), (-800, -1060), (-930, -1010), (-1030, -985)]),
    'Cuesta de los Faroles': (4.4, [(262, -560), (300, -690), (360, -790), (430, -870), (520, -930), (620, -940)]),
    'Camino del Castillo': (4.4, [(620, -940), (740, -880), (830, -790), (930, -760), (1030, -790, 34), (1130, -800, 46), (1230, -840, 58), (1275, -930, 70), (1240, -1010, 80), (1180, -985, 87)]),
    'Vía de las Tumbas': (3.8, [(930, -760), (1010, -690), (1120, -600), (1220, -500), (1330, -420), (1390, -300), (1330, -180), (1200, -120), (1090, 40), (1030, 130)]),
    'Camino del Lago': (4, [(-600, 70), (-690, 40), (-830, 30), (-950, 10), (-1040, 60)]),
    'Orilla del Lago': (3.2, [(-1040, 60), (-1030, -60), (-1100, -190), (-1230, -300), (-1200, -400), (-1090, -470)]),
    'Camino de la Vega': (4.2, [(-1040, 60), (-1010, 200), (-1010, 330), (-960, 470), (-860, 560), (-740, 610), (-620, 660), (-520, 740)]),
    'Diques del Arroz': (3, [(-860, 560), (-900, 700), (-820, 820), (-700, 860), (-590, 820), (-520, 740)]),
    'Camino del Sur': (4.4, [(-190, 560), (-280, 640), (-400, 690), (-520, 740), (-560, 880), (-590, 1010), (-550, 1080)]),
    'Senda de los Arces': (3.4, [(-550, 1180), (-490, 1290), (-420, 1390), (-300, 1450), (-190, 1530), (-130, 1570)]),
    'Costa Baja': (4, [(-130, 1570), (20, 1500), (110, 1420), (180, 1330), (330, 1290), (470, 1300)]),
    'Camino del Dique': (4.6, [(60, 560), (90, 680), (160, 790), (210, 850), (250, 980), (330, 1110), (420, 1220), (470, 1300)]),
    'Ribera del Dique': (3.6, [(210, 850), (80, 870), (-60, 880), (-180, 860), (-290, 850), (-420, 860), (-560, 880)]),
    'Carretera del Hierro': (6.2, [(600, 60), (690, 60), (780, 90), (880, 130), (1030, 130)]),
    'Carretera del Puerto': (6.2, [(560, 400), (690, 420), (800, 450), (900, 470)]),
    'Camino del Faro': (3.8, [(1290, 560), (1390, 640), (1450, 740), (1440, 850), (1500, 960), (1505, 1000)]),
    'Puente del Norte': (4.6, [(262, -560), (330, -620), (420, -640), (520, -560), (640, -540), (760, -600), (860, -690), (930, -760)]),
}


VIEJO_E = -9999


def construye():
    ang = np.arctan2(S, E); r = np.hypot(E, S)
    # costa irregular: cabos, calas y la bahía del puerto al sudeste
    borde = 1750 + 130 * np.sin(ang * 3 + .8) + 85 * np.sin(ang * 5 - 1.1) + 170 * np.maximum(0, np.cos(4 * ang + np.pi)) ** 1.5
    borde = borde + fbm(560, 11, 5, .55) * 470 + fbm(120, 41, 4) * 60
    tierra = borde - r                                       # metros hasta la costa
    def muerde(e, s, re, rs, fondo, giro=0):
        nonlocal tierra
        c, n = math.cos(giro), math.sin(giro); u, v = (E - e) * c + (S - s) * n, -(E - e) * n + (S - s) * c
        d = (np.hypot(u / re, v / rs) - 1) * min(re, rs) + fbm(210, 77, 5, .6) * 95
        tierra = np.minimum(tierra, d)
    muerde(1190, 1240, 520, 330, 1, .28)                   # bahía
    muerde(1700, 1560, 520, 420, 1)
    muerde(-470, 1800, 330, 200, 1)                        # cala de los pescadores
    muerde(560, 1930, 210, 260, 1, .5); muerde(-1080, 1560, 170, 230, 1, -.6); muerde(-1880, 60, 170, 130, 1); muerde(620, -1840, 150, 170, 1); muerde(1720, -120, 150, 240, 1); muerde(-1790, 700, 190, 260, 1); muerde(-1640, -900, 120, 130, 1)
    tierra = np.maximum(tierra, 150 - np.hypot(E - 1500, S - 1010) + fbm(90, 5, 3) * 40)       # cabo del faro
    tierra = np.maximum(tierra, 95 - distancia([(1420, 640), (1450, 800), (1500, 1010)], 200))
    islotes = [(1560, 1480, 60), (1700, 1300, 45), (-1850, 420, 70), (-1750, -1180, 48), (-620, 1880, 42), (1800, -640, 46), (260, 1900, 52)]
    for e, s, q in islotes: tierra = np.maximum(tierra, q - np.hypot(E - e, S - s) + fbm(70, 9, 3) * 30)

    # relieve
    llano = 3.5 + fbm(420, 101, 5) * 7 + np.maximum(0, fbm(900, 131, 3)) * 16
    def monte(e, s, re, rs, alto, giro=0, f=2.1):
        c, n = math.cos(giro), math.sin(giro); u, v = (E - e) * c + (S - s) * n, -(E - e) * n + (S - s) * c
        d = np.hypot(u / re, v / rs) + fbm(260, 211, 4) * .22
        return alto * np.exp(-np.maximum(d, 0) ** f)
    sierra = sum(monte(*m) for m in [(-60, -1560, 520, 260, 170, .1), (-620, -1450, 420, 260, 190, -.3), (640, -1390, 330, 240, 120, .4), (1080, -1060, 330, 290, 112, .2), (-1090, -1180, 330, 280, 128, -.2),
                                     (1430, -560, 260, 330, 56, 0), (-1480, -330, 260, 420, 62, .1), (-1500, 640, 240, 300, 48, 0), (560, -940, 260, 160, 26, .2), (-560, 1220, 260, 170, 26, 0), (700, 1390, 300, 170, 20, .3), (1500, 1010, 130, 130, 24, 0), (300, 1180, 200, 130, 14, 0)])
    tuerce = (fbm(170, 307, 3) * 85, fbm(170, 311, 3) * 85); picos = crestas(420, 301, 6, e=E * .8 + S * .6 + tuerce[0], s=S * .8 - E * .6 + tuerce[1])
    h = llano + sierra * (.52 + .72 * picos) + suave(20, 120, sierra) * (crestas(150, 351, 4) - .5) * 34
    h = h + fbm(46, 401, 3) * (.5 + suave(6, 60, sierra) * 3.2)

    def llanea(d, cota, dentro, fuera):
        nonlocal h
        t = 1 - suave(dentro, fuera, d); h = mezcla(h, cota, t)
    # la ciudad entera va a cota cero
    ciudad = np.minimum(rect(-262, 605, -565, 565, 90), rect(-610, 200, -190, 165, 20))
    ciudad = np.where(E > VIEJO_E, ciudad, np.minimum(ciudad, 60)) + np.maximum(fbm(150, 61, 3), -.25) * 74 * suave(-120, -20, ciudad); viejo = rect(-590, 206, -200, 172, 4); ciudad = np.minimum(ciudad, viejo)
    llanea(ciudad, 0, 8, 110)
    ondula = fbm(120, 71, 3)
    for k, dentro, fuera, cota in [('molino', 190, 330, 5 + ondula * 2), ('arrozales', 260, 420, 1.6 + ondula * .8), ('dique', 190, 330, 1 + ondula * .6), ('estandartes', 150, 330, 6 + ondula * 1.6),
                                   ('cantera', 130, 210, 44), ('vapor', 60, 150, 47), ('bambu', 200, 360, 14 + ondula * 5), ('pescadores', 110, 210, -3.6), ('tumbas', 90, 230, 24 + ondula * 2), ('arces', 74, 190, 14), ('faro', 26, 90, 15)]:
        _, e, s, _, _ = ZONAS[k]; llanea(np.hypot(E - e, S - s), cota, dentro, fuera)
    # colina de los faroles, en tres bancales
    d = np.hypot((E - 400) / 1.15, S + 850) + ondula * 18
    llanea(d, np.where(d < 80, 26, np.where(d < 150, mezcla(26, 19, suave(80, 92, d)), mezcla(19, 12, suave(150, 162, d)))), 200, 330)
    llanea(np.minimum(rect(760, 1300, 40, 640, 30), rect(806, 1316, 560, 900, 10)), 0, 6, 110)
    tierra = np.maximum(tierra, -np.minimum(rect(800, 1320, 40, 906, 4), 1e3))      # el muelle entra recto en la bahía
    # cantera: tres bancos hasta el agua
    d = np.hypot((E - 170) / 1.2, S + 1310) + fbm(60, 81, 3) * 9
    h = np.where(d < 116, 28 + 6 * suave(38, 46, d) + 5 * suave(60, 68, d) + (np.maximum(h, 39) - 39) * suave(84, 104, d), h)
    # terrazas del castillo: tres patios escalonados y el foso
    castillo(h, llanea)
    # templo de las mil gradas: escalinata recta de tres tramos y dos explanadas
    d = rect(-1140, -980, -1170, -1050, 14); llanea(d, 92, 3, 74)
    d = rect(-1115, -1005, -1040, -975, 10); llanea(d, 66, 2, 34)
    for s0, s1, a, b in [(-1052, -1008, 92, 66), (-976, -900, 66, 34)]:
        t = np.clip((S - s0) / (s1 - s0), 0, 1); llanea(rect(-1066, -1054, s0, s1), mezcla(a, b, t), 4, 26)
    # costa: playa ancha en lo llano y acantilado donde hay sierra
    playa = np.maximum(mezcla(62, 16, suave(16, 50, h)), h * .75); t = np.clip(tierra / playa, 0, 1)
    fondo = MAR - 1.2 - np.clip(-tierra, 0, 260) * .075 + fbm(90, 91, 3) * .9
    h = np.where(tierra > 0, mezcla(MAR - 1.2, np.maximum(h, MAR + .9), t ** mezcla(.8, .62, suave(16, 50, h))), fondo)
    muelle = rect(806, 1316, 46, 902, 2); h = np.where(muelle < 0, 0, h)

    # --- ríos
    nivel = np.full((N, N), MAR, np.float32); flujo = np.zeros((2, N, N), np.float32); agua = np.full((N, N), 1e4, np.float32)   # agua: metros hasta la orilla, negativo dentro
    trazas = {}
    ce, cs, cr, cn = LAGO
    d = np.hypot((E - ce) * .82, S - cs) - cr + fbm(170, 501, 4) * 52
    h = np.where(d < 60, mezcla(cn + .5 + np.maximum(d, 0) * .1, h, suave(4, 60, d)), h)
    h = np.where(d < 3, np.minimum(h, cn + .5 - (3 - d) * .11 - np.clip(-d, 0, 60) * .06), h); nivel = np.where(d < 9, cn, nivel); agua = np.minimum(agua, d)
    for nombre, (pe, ps, pr) in {'isla': (-1275, 150, 40), 'islote': (-1190, 70, 14)}.items():
        q = np.hypot(E - pe, S - ps) + fbm(40, 511, 3) * 7; h = np.where(q < pr + 16, np.maximum(h, mezcla(cn + 1.5, cn - 4, suave(pr - 6, pr + 14, q))), h)
        agua = np.maximum(agua, -(q - pr - 2) * (q < pr + 30) - 1e3 * (q >= pr + 30))
    for familia, bravo in ((RIOS, 7.0), (ARROYOS, 3.0)):
        for nombre, puntos in familia.items():
            c = curva(puntos, 5); q = np.arange(len(c)) * 5.0
            t = np.gradient(c[:, :2], axis=0); t /= np.linalg.norm(t, axis=1)[:, None] + 1e-9
            rng = np.random.default_rng(len(nombre)); fase = rng.random(3) * 9; quita = np.minimum(1, np.minimum(np.arange(len(c)), np.arange(len(c))[::-1]) / 12)
            c[:, 0] += -t[:, 1] * (np.sin(q / 47 + fase[0]) + .6 * np.sin(q / 21 + fase[1])) * bravo * quita; c[:, 1] += t[:, 0] * (np.sin(q / 47 + fase[0]) + .6 * np.sin(q / 21 + fase[1])) * bravo * quita
            c[:, 2] = np.minimum.accumulate(c[:, 2]); c[:, 3] *= 1 + .16 * np.sin(q / 33 + fase[2])
            t = np.gradient(c[:, :2], axis=0); t /= np.linalg.norm(t, axis=1)[:, None] + 1e-9
            pende = np.abs(np.gradient(c[:, 2])) / 5
            if familia is ARROYOS or nombre == 'Kurokawa':                       # saltos de agua: el nivel baja a escalones donde hay pendiente
                z = c[:, 2]; alto = 3.4 if familia is ARROYOS else 5.0; u = z / alto; f = u - np.floor(u); esc = (np.floor(u) + suave(.80, 1, f)) * alto
                c[:, 2] = np.minimum.accumulate(mezcla(z, esc, suave(.05, .09, pende)))
            trazas[nombre] = c; alcance = 90 if familia is RIOS else 46
            d, v = distancia(c, alcance, np.column_stack([c[:, 2], c[:, 3], t]))
            m = d < alcance; semi, niv = v[1] + fbm(22, 601, 2) * mezcla(.4, 1.8, familia is RIOS), v[0]; o = d - semi
            hondo = 1.7 if familia is RIOS else .62
            orilla = 26 if familia is RIOS else 13
            cauce = np.where(o < 0, niv - hondo * suave(0, .75, np.clip(-o / np.maximum(semi, 1), 0, 1)), niv + .1 + np.clip(o, 0, 99) * .20)
            alza = np.maximum(h, niv + .75 + np.clip(o, 0, 6) * .12)                 # las riberas nunca quedan por debajo del agua
            tt = suave(0, orilla, o); hh = np.where(o < 0, cauce, mezcla(np.minimum(cauce, alza), mezcla(alza, h, suave(orilla * .6, alcance * .95 - np.maximum(semi, 1), o)), tt))
            libre = ~((nivel > MAR + .01) & (agua < 2.5))         # no levantar tierra dentro de agua ya hecha
            hh = np.where(tierra > 6, hh, np.minimum(hh, h)); h = np.where(m & libre & (tierra > -40), hh, h)
            pinta = m & (o < 5) & (tierra > -10) & ~((agua < 0) & (nivel > niv + .02) & (d > semi))
            nivel = np.where(pinta & ((nivel <= MAR) | (o < 1)), niv, nivel)
            for k in (0, 1): flujo[k] = np.where(m & (o < 6), v[2 + k], flujo[k])
            agua = np.where(m, np.minimum(agua, o), agua)
    for e, s, r0, n in BALSAS:
        d = np.hypot(E - e, S - s) - r0 + fbm(18, 701, 2) * 2.4; m = d < 12
        h = np.where(m, np.where(d < 0, n - .1 - 1.1 * suave(0, 5, -d), np.maximum(mezcla(n + .35, h, suave(0, 12, d)), n + .3)), h); nivel = np.where(d < 3, n, nivel); agua = np.minimum(agua, d)
    # los riscos se suavizan lo justo para que la rejilla de 2 m no los dibuje en dientes; las terrazas del castillo no se tocan
    for _ in range(2):
        gy, gx = np.gradient(h, PASO); pende = difumina(np.maximum(np.abs(gx), np.abs(gy)), 2); firme = suave(-70, -40, rect(860, 1260, -1230, -915, 0)) * suave(.5, 4, np.abs(agua)) * (tierra > -20) * (muelle > 12)
        h = mezcla(h, difumina(h, 3), suave(.9, 1.7, pende) * firme)
    mar = tierra < 0
    agua = np.where(mar | (h < MAR), np.minimum(agua, np.where(h < MAR, -1, 1)), agua)
    return dict(h=h.astype(np.float32), nivel=nivel, flujo=flujo, agua=agua, tierra=tierra, ciudad=ciudad, trazas=trazas, sierra=sierra)


# --- castillo: patios (e0, e1, s0, s1, cota)
PATIOS = {'tercero': (1010, 1200, -1010, -930, 86), 'segundo': (960, 1160, -1110, -1022, 96), 'primero': (985, 1100, -1205, -1122, 108), 'mirador': (1185, 1240, -1150, -1080, 96), 'poniente': (880, 940, -1080, -1010, 88)}


def castillo(h, llanea):
    base = rect(860, 1260, -1230, -915, 60); llanea(base, 78 + 0 * h, 4, 90)
    for k, (e0, e1, s0, s1, c) in PATIOS.items():
        llanea(rect(e0, e1, s0, s1, 3), c, 0, 3.2)


def traza_caminos(m):
    """Asienta los caminos en el terreno y devuelve la distancia a su borde, los puentes y las líneas."""
    h, nivel, agua = m['h'], m['nivel'], m['agua']; lineas = {}; puentes = []
    borde = np.full((N, N), 1e3, np.float32); original = h.copy()
    for nombre, (radio, puntos) in CAMINOS.items():
        c = curva([p[:2] for p in puntos], 4); q = np.arange(len(c)) * 4.0; quita = np.minimum(1, np.minimum(np.arange(len(c)), np.arange(len(c))[::-1]) / 10)
        t = np.gradient(c, axis=0); t /= np.linalg.norm(t, axis=1)[:, None] + 1e-9; fase = len(nombre)
        vaiven = (np.sin(q / 38 + fase) * 4 + np.sin(q / 17 + fase * 2) * 1.6) * quita
        c = c + np.column_stack([-t[:, 1], t[:, 0]]) * vaiven[:, None]
        y = en(original, c[:, 0], c[:, 1]); moja = (en(agua, c[:, 0], c[:, 1]) < 2.2) & (en(nivel, c[:, 0], c[:, 1]) > MAR - 1)
        niv = en(nivel, c[:, 0], c[:, 1])
        i = 0
        while i < len(c):
            if not moja[i]: i += 1; continue
            j = i
            while j + 1 < len(c) and moja[j + 1]: j += 1
            a, b = max(0, i - 2), min(len(c) - 1, j + 2); cota = max(niv[i:j + 1].max() + 1.7, min(y[a], y[b]))
            y[a:b + 1] = cota; puentes.append(dict(camino=nombre, a=c[a].tolist(), b=c[b].tolist(), cota=float(cota), largo=float(math.dist(c[a], c[b])), radio=radio)); i = b + 1
        fijo = {0, len(c) - 1}
        for p in puntos:
            if len(p) > 2: k = int(np.argmin(np.hypot(c[:, 0] - p[0], c[:, 1] - p[1]))); y[k] = p[2]; fijo.add(k)
        con = sorted(k for k in fijo)
        if any(len(p) > 2 for p in puntos):
            ks = [int(np.argmin(np.hypot(c[:, 0] - p[0], c[:, 1] - p[1]))) for p in puntos if len(p) > 2]
            y[ks[0]:ks[-1] + 1] = np.interp(np.arange(ks[0], ks[-1] + 1), ks, [p[2] for p in puntos if len(p) > 2])
        seco = moja.copy()
        for k in range(len(c)): seco[k] = moja[max(0, k - 2):k + 3].any()
        fija = y.copy()
        for _ in range(60):
            z = y.copy(); z[1:-1] = (y[:-2] + 2 * y[1:-1] + y[2:]) / 4; y = np.where(seco, fija, z)
        d, v = distancia(c, radio + 26, y); d0 = d - radio + ruido(9, 801) * .55
        talud = 1 - suave(1.2, mezcla(9, 24, suave(2, 18, np.abs(v[0] - h))), d0)
        tierra_ = (agua > .5) | (d > radio + 22)
        h[:] = np.where((d < radio + 26) & tierra_, mezcla(h, v[0], talud * suave(.5, 5, agua)), h)
        borde = np.minimum(borde, d0); lineas[nombre] = dict(radio=radio, puntos=np.column_stack([c, y]))
    m['camino'] = borde; m['lineas'] = lineas; m['puentes'] = puentes
    return m
