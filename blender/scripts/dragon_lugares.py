"""Piezas de los lugares apartados de La Senda del Dragón: pabellón de oro, castillo negro, gran campana, budas, zorros, espadas clavadas y esfera de estrellas.
Se importa después de dragon_kit.py. Metros, y arriba, el frente mira a +z."""
import math
import numpy as np
from mundo_kit import *
from mundo_kit import mez
from mundo_pueblo import MADERA, OSCURA, muro_casa
from dragon_kit import LACRE, ORO_, PIEDRA, suave

NEGRO, TEJA_N, BLANCO = '#2a2c33', '#2b333d', '#ece6d8'


def bulto(p, x, y, z, rx, ry, rz, capa='roca', color=PIEDRA, n=14, m=9, desde=-1., giro=0, cabecea=0, ao0=.55):
    """Elipsoide; `desde` recorta la base (-1 entero, 0 media esfera)."""
    cg, sg, cc, sc = math.cos(giro), math.sin(giro), math.cos(cabecea), math.sin(cabecea); a0 = math.asin(max(-1, desde)); la = np.linspace(a0, math.pi / 2, m + 1)
    def pt(f, t):
        v = np.array([math.cos(f) * math.sin(t), math.sin(f), math.cos(f) * math.cos(t)]); q = v * [rx, ry, rz]; k = v / [rx, ry, rz]; k /= np.linalg.norm(k); r = []
        for a in (q, k): b = np.array([a[0], a[1] * cc - a[2] * sc, a[1] * sc + a[2] * cc]); r.append(np.array([b[0] * cg + b[2] * sg, b[1], -b[0] * sg + b[2] * cg]))
        return r[0] + [x, y, z], r[1]
    for i in range(m):
        for j in range(n):
            q = [pt(la[i], j / n * 6.2832), pt(la[i], (j + 1) / n * 6.2832), pt(la[i + 1], (j + 1) / n * 6.2832), pt(la[i + 1], j / n * 6.2832)]
            if i == m - 1: q = q[:3]
            if i == 0 and desde <= -1: q = q[1:]
            p.cara([tuple(a) for a, _ in q], capa, color, [ao0 + (1 - ao0) * suave(-.8, .6, b[1]) for _, b in q], None, [b for _, b in q])


# --- el pabellón de oro del Lago de la Luna: 19 m de ancho, tres pisos
@pieza('pabellon_luna', lejos=1)
def _(p):
    p.caja(0, -1.5, 0, 20, 2.0, 16, 'sillar', '#a7a59c', 'd', bisel=.2, choca=True); p.caja(0, .5, 0, 18.6, .3, 14.6, 'madera', '#8a5a3c', bisel=.05)
    with p.en(0, 0, 8.9): p.rampa(0, 0, 5, 1.8, .5, 0, 'piedra', '#c4bfb0', .17, zanca=None, baranda=(False, False), canto=1)
    y = .8; oro, claro = '#ffc040', '#ffd978'
    for k, (a, f, h, v) in enumerate(((14, 10, 4.0, 2.4), (12, 8.4, 3.6, 2.2), (6.6, 6.0, 3.2, 1.9))):
        with p.en(0, y, 0): muro_casa(p, a, f, h, 'madera' if k == 0 else 'liso', '#7a4a30' if k == 0 else claro, sem=60 + k)
        n = max(3, round(a / 2.8)); lados = [(-a / 2 - 1.3 + (a + 2.6) * j / n, s * (f / 2 + 1.3)) for j in range(n + 1) for s in (-1, 1)] + [(s * (a / 2 + 1.3), 0) for s in (-1, 1)]
        for x, z in lados: p.cil(x, y - .2, z, .17, .15, h + .2, 8, 'liso', '#5a2c1e' if k == 0 else oro)
        for s in (-1, 1):                                             # barandas del corredor
            for yy, g in ((.95, .11), (.5, .07)): p.caja(0, y + yy, s * (f / 2 + 1.3), a + 2.6, g, g, 'liso', '#b8442c' if k == 0 else oro); p.caja(s * (a / 2 + 1.3), y + yy, 0, g, g, f + 2.6, 'liso', '#b8442c' if k == 0 else oro)
        p.tejado(0, y + h, 0, a + 1.6, f + 1.6, 3.4 if k == 2 else 1.7, v, 'cuatro', '#4d4038', curva=.38, remate=ORO_, capas=4); p.caja(0, y + h - .32, f / 2 + 1.3, a + 3, .3, .2, 'liso', ORO_)
        for x in np.linspace(-a / 2, a / 2, 4 if k < 2 else 2): p.cil(x, y + h - 1.25, f / 2 + 1.9, .27, .27, .7, 9, 'luz', '#ffb45a')
        p.luz(0, y + 2.2, f / 2 + 2.6, '#ffc060', 4.2, 17); y += h + (1.15 if k < 2 else 0); 
        if k < 2: p.caja(0, y - .12, 0, [15, 9.4][k], .14, [11.4, 8.8][k], 'madera', '#8a5a3c')
    y += 3.3; p.cil(0, y, 0, .16, .1, .7, 7, 'liso', ORO_); bulto(p, 0, y + 1.05, 0, .26, .42, .5, 'liso', ORO_, 9, 6)            # el fénix de la cumbrera
    for s in (-1, 1): [p.cara([(s * .15, y + 1.0, .25), (s * 1.25, y + 1.9, -.1), (s * 1.05, y + 1.35, -.5), (s * .15, y + .9, -.35)][::q], 'liso', ORO_) for q in (1, -1)]
    p.tubo((0, y + 1.2, .35), (0, y + 1.85, .62), .1, 6, 'liso', ORO_, .06); p.tubo((0, y + 1.1, -.4), (0, y + 1.9, -1.1), .14, 6, 'liso', ORO_, .03)
    p.choque(0, 0, 15.4, 11.4, .4, 15)


# --- torre del homenaje de la Grulla Negra: 44 m de alto sobre un basamento en talud
@pieza('castillo_negro', lejos=1)
def _(p):
    A, F, H = 30., 24., 8.; n = 6
    for k in range(n):                                                # basamento curvo, como los de verdad
        g = lambda t: 3.4 * (1 - t) ** 1.9; t0, t1 = k / n, (k + 1) / n; a0, f0, a1, f1 = A / 2 + g(t0), F / 2 + g(t0), A / 2 + g(t1), F / 2 + g(t1); y0, y1 = -2 + (H + 2) * t0, -2 + (H + 2) * t1; c = '#77797a' if k % 2 else '#818384'
        for q in ([(-a0, y0, f0), (a0, y0, f0), (a1, y1, f1), (-a1, y1, f1)], [(a0, y0, -f0), (-a0, y0, -f0), (-a1, y1, -f1), (a1, y1, -f1)], [(a0, y0, f0), (a0, y0, -f0), (a1, y1, -f1), (a1, y1, f1)], [(-a0, y0, -f0), (-a0, y0, f0), (-a1, y1, f1), (-a1, y1, -f1)]): p.cara(q, 'sillar', c, mez(.6, 1, t1))
    p.cara([(-A / 2, H, F / 2), (A / 2, H, F / 2), (A / 2, H, -F / 2), (-A / 2, H, -F / 2)], 'piedra', '#8d8f8d'); p.choque(0, 0, A + 6, F + 6, -2, 44)
    y = H; pisos = [(25, 19, 5.4, 2.6, 2.6), (21, 15.4, 4.8, 2.4, 2.4), (16.6, 12, 4.4, 2.2, 2.2), (12, 9, 4.0, 2.0, 2.0), (8.6, 7, 3.8, 1.9, 4.2)]
    for k, (a, f, h, v, alto) in enumerate(pisos):
        p.caja(0, y, 0, a, h, f, 'madera', NEGRO, 'du', ao=(.7, 1)); p.caja(0, y + h * .62, 0, a + .1, h * .38, f + .1, 'yeso', BLANCO, 'du', ao=(.9, .8)); m = max(3, round(a / 2.3))
        for g, an, z in ((0, a, f / 2), (math.pi, a, f / 2), (math.pi / 2, f, a / 2), (-math.pi / 2, f, a / 2)):
            with p.en(math.sin(g) * z, y, math.cos(g) * z, g):
                for j in range(m + 1): p.caja(-an / 2 + an * j / m, 0, .05, .2, h * .62, .14, 'madera', '#3a3c45', 'du')
                for j in range(m):
                    x = -an / 2 + an * (j + .5) / m
                    if (j + k) % 3 != 1: p.caja(x, h * .2, .08, an / m * .52, h * .3, .06, 'luz', '#ffb255' if (j * 7 + k * 3) % 4 else '#5a3a22'); [p.caja(x + d, h * .2, .14, .07, h * .3, .05, 'madera', '#1d1e23', 'du') for d in (-.22, 0, .22)]
        p.tejado(0, y + h, 0, a + .8, f + .8, alto, v, 'cuatro' if k < 4 else 'dos', TEJA_N, curva=.36, remate='#8c95a0', capas=4)
        if k in (0, 2):                                               # frontones que rompen la cubierta
            for s in (1, -1):
                w, hh, z = 4.4 - k * .6, 3.6 - k * .3, s * (f / 2 + v + .2)
                with p.en(0, y + h + .1, 0, 0 if s > 0 else math.pi):
                    zz = abs(z); p.cara([(-w, 0, zz), (w, 0, zz), (0, hh, zz)], 'yeso', BLANCO); p.caja(0, hh * .28, zz + .03, .9, .9, .08, 'liso', ORO_, giro=0)
                    for q in (-1, 1): p.cara([(q * (w + .7), -.35, zz + .5), (0, hh + .35, zz + .5), (0, hh + .35, zz - 5), (q * (w + .7), -.35, zz - 5)][::q], 'teja', TEJA_N); p.viga((q * (w + .7), -.3, zz + .5), (0, hh + .4, zz + .5), .3, .34, 'liso', '#8c95a0')
        for x in (-a / 2 + .6, a / 2 - .6): p.cil(x, y + h - 1.3, f / 2 + v * .7, .3, .3, .8, 9, 'luz', '#ff8a3c')
        y += h + (1.75 if k < 4 else 0)
        if k < 4: b = pisos[k + 1]; p.caja(0, y - .7, 0, b[0] + .3, .7, b[1] + .3, 'yeso', BLANCO, 'du')
    y += 4.0
    for s in (-1, 1):                                                 # los delfines de oro
        q = [(s * 4.9, y, 0), (s * 5.3, y + .9, 0), (s * 4.9, y + 1.8, 0), (s * 4.2, y + 2.5, 0)]; [p.tubo(a, b, .46 - .12 * j, 8, 'liso', ORO_, .34 - .11 * j) for j, (a, b) in enumerate(zip(q, q[1:]))]; [p.cara([(s * 4.2, y + 2.3, 0), (s * 3.3, y + 3.2, .5), (s * 4.3, y + 3.4, 0), (s * 3.3, y + 3.2, -.5)][::d], 'liso', ORO_) for d in (1, -1)]
    for s in (-1, 1): p.caja(s * 3.2, 0, F / 2 + 3.6, .8, 4.6, .8, 'madera', OSCURA); p.cil(s * 4.6, 2.4, F / 2 + 3.7, .4, .4, 1.1, 10, 'luz', '#ff8a3c')
    p.caja(0, 0, F / 2 + 2.9, 5.6, 4.6, 1.2, 'madera', '#4a3428'); p.caja(0, 4.6, F / 2 + 3.4, 8, .5, 1.6, 'madera', OSCURA); [p.caja(x, 1.0 + 1.3 * j, F / 2 + 3.52, 5.4, .16, .1, 'oxido', '#8a6a2e') for j in range(3) for x in (0,)]
    p.luz(0, 3, F / 2 + 6, '#ff9444', 5, 22); p.luz(0, 20, F / 2 + 4, '#ffb060', 4, 22)
@pieza('estandarte_negro')
def _(p):                                                             # nobori de 8 m con el blasón de la grulla
    p.cil(0, -.5, 0, .12, .08, 8.8, 7, 'madera', '#22201f', choca=True); p.tubo((0, 7.9, 0), (1.5, 7.9, 0), .05, 5, 'madera', '#22201f'); n = 10; f = lambda y: .14 * math.sin(y * 1.7 + 1)
    for k in range(n):
        y0, y1 = 7.85 - k * .62, 7.85 - (k + 1) * .62; c = '#24262e' if k not in (0, n - 1) else ORO_
        for s in (1, -1): p.cara([(.1, y1, f(y1)), (1.45, y1, f(y1) * 1.7), (1.45, y0, f(y0) * 1.7), (.1, y0, f(y0))][::s], 'yeso', c)
    m = 12; o = (.78, 6.1)
    for s in (1, -1):
        z = .13 * s + f(6.1) * 1.3; p.cara([(o[0] + math.sin(t) * .5 * s, o[1] + math.cos(t) * .5, z) for t in np.arange(m) / m * -6.2832][::1], 'liso', BLANCO); p.cara([(o[0] - .3 * s, o[1] - .1, z + .02 * s), (o[0] + .05 * s, o[1] - .28, z + .02 * s), (o[0] + .34 * s, o[1] + .26, z + .02 * s)], 'liso', '#24262e')


# --- la gran campana: 5 m de bronce bajo una cubierta de 13 m
@pieza('gran_campana', lejos=1)
def _(p):
    p.caja(0, -1, 0, 13, 2.2, 13, 'sillar', PIEDRA, 'd', bisel=.2, choca=True); 
    for x in (-4.6, 4.6):
        for z in (-4.6, 4.6): p.tubo((x * 1.10, 1.2, z * 1.10), (x * .94, 9.6, z * .94), .46, 10, 'madera', LACRE); p.cil(x * 1.1, 1.1, z * 1.1, .7, .62, .5, 10, 'piedra', PIEDRA)
    for y, g in ((3.2, .5), (8.6, .7)):
        for s in (-1, 1): p.caja(0, y, s * 4.75, 10.6, g, .4, 'madera', LACRE) if y > 5 or s < 0 else None; p.caja(s * 4.75, y, 0, .4, g, 10.6, 'madera', LACRE)
    p.caja(0, 9.3, 0, 10.8, .5, .7, 'madera', OSCURA); p.tejado(0, 9.7, 0, 9.8, 9.8, 4.6, 2.6, 'cuatro', '#35525a', curva=.42, remate=ORO_, capas=5)
    perfil = [(0, 2.05), (.25, 2.12), (.7, 1.98), (2.2, 1.86), (3.6, 1.72), (4.5, 1.42), (5.0, .8), (5.15, .1)]; B = '#4f7a66'
    for (h0, r0), (h1, r1) in zip(perfil, perfil[1:]): p.cil(0, 2.5 + h0, 0, r0, r1, h1 - h0, 20, 'oxido', B, False)
    for h, r_ in ((.95, 2.02), (2.5, 1.92), (3.4, 1.82)): p.cil(0, 2.5 + h, 0, r_, r_, .14, 20, 'liso', ORO_)
    for j in range(24): a = j / 24 * 6.283; p.cil(math.sin(a) * 1.78, 5.45 + .34 * (j % 2), math.cos(a) * 1.78, .1, .1, .2, 6, 'liso', '#3d5f50')
    for g in (0, 1.571, 3.1416, 4.712): p.caja(math.sin(g) * 1.95, 4.0, math.cos(g) * 1.95, .7, 1.0, .1, 'liso', ORO_, giro=g)
    p.tubo((0, 7.6, 0), (0, 9.3, 0), .3, 8, 'oxido', '#3d5f50'); p.tubo((-7.4, 4.2, 0), (-2.6, 4.2, 0), .42, 10, 'madera', '#7a5438')
    for x in (-6.4, -3.8): p.tubo((x, 4.5, 0), (x * .8, 9.4, 0), .06, 5, 'paja', '#d8bf86')
    for s in (-1, 1): p.cil(s * 5.2, 7.0, 5.4, .4, .4, 1.1, 10, 'luz', '#ffb060')
    p.luz(0, 5, 6, '#ffb060', 4, 17)


# --- budas y zorros de piedra
@pieza('buda_gigante', lejos=1)
def _(p):                                                             # 17 m, sentado sobre un loto
    C, V = '#c9cdc0', '#b4bdb0'; n = 18
    p.cil(0, -1.5, 0, 9.4, 9.0, 2.6, 24, 'sillar', '#8d8f88'); p.cil(0, 1.1, 0, 7.6, 7.9, .9, 24, 'piedra', '#a7a89e')
    for j in range(n):
        g = j / n * 6.2832; bulto(p, math.sin(g) * 6.9, 2.35, math.cos(g) * 6.1, 1.35, 1.15, .7, 'roca', '#b3b1a4', 8, 5, giro=g, cabecea=-.45)
    bulto(p, 0, 3.9, 1.0, 6.7, 1.9, 4.4, 'roca', V, 20, 8); bulto(p, 0, 7.4, -.6, 3.9, 5.2, 2.9, 'roca', C, 18, 10); bulto(p, 0, 10.4, -.7, 4.5, 1.9, 2.4, 'roca', C, 18, 8)                                                   # piernas, tronco y hombros
    for s in (-1, 1): p.tubo((s * 4.1, 10.3, -.5), (s * 4.9, 6.7, .8), 1.25, 11, 'roca', V, 1.05); p.tubo((s * 4.9, 6.9, .7), (s * 1.4, 5.5, 3.6), 1.1, 11, 'roca', C, .75); bulto(p, s * 4.9, 6.8, .8, 1.2, 1.2, 1.2, 'roca', V, 11, 7); bulto(p, s * 4.0, 10.4, -.55, 1.55, 1.45, 1.6, 'roca', C, 12, 8); bulto(p, s * 5.4, 4.2, 2.2, 1.9, 1.5, 1.9, 'roca', C, 12, 7)
    bulto(p, 0, 5.5, 3.9, 1.7, .6, 1.0, 'roca', C, 12, 6); q = [(-3.4, 11.0, .9), (-1.6, 9.2, 2.1), (1.0, 7.5, 2.3), (3.0, 6.2, 2.0)]; [p.tubo(a, b, .34, 7, 'roca', '#7e877e') for a, b in zip(q, q[1:])]                                          # manos y pliegue del manto
    p.cil(0, 11.4, -.3, 1.35, 1.2, 1.5, 14, 'roca', C); bulto(p, 0, 14.1, -.1, 2.1, 2.45, 2.15, 'roca', C, 18, 12); bulto(p, 0, 14.9, -.35, 2.28, 2.0, 2.2, 'roca', '#5f6d6a', 18, 10, .02); bulto(p, 0, 16.9, -.5, 1.1, .9, 1.1, 'roca', '#5f6d6a', 12, 7)
    for s in (-1, 1): bulto(p, s * 2.15, 13.6, -.2, .28, 1.25, .5, 'roca', V, 8, 7); p.tubo((s * .35, 14.35, 1.98), (s * 1.35, 14.2, 1.62), .11, 6, 'liso', '#4e5a56'); p.tubo((s * .3, 14.9, 1.98), (s * 1.45, 14.95, 1.52), .13, 6, 'roca', V, .06)
    p.tubo((0, 14.7, 2.0), (0, 13.75, 2.3), .2, 7, 'roca', C, .32); p.tubo((-.5, 13.05, 1.92), (.5, 13.05, 1.92), .13, 6, 'liso', '#6d5a50'); p.cil(0, 15.05, 1.86, .18, .18, .18, 8, 'liso', ORO_)
    for s in (-1, 1): p.cil(s * 4.4, 1.2, 8.2, .5, .7, .9, 10, 'liso', '#2c2826'); p.cil(s * 4.4, 2.1, 8.2, .5, .08, 1.0, 8, 'luz', '#ff9a40', False); p.luz(s * 4.4, 3, 8.6, '#ff9440', 3.0, 13)
    p.choque(0, 0, 15.5, 15.5, -1, 17)
def jizo(nombre, babero, alto):
    p = Pieza(nombre, 'obra'); C = '#a3a59b'; p.caja(0, -.3, 0, .72, .5, .62, 'piedra', '#8f9189', 'd'); k = alto
    p.cil(0, .2, 0, .27, .2, .72 * k, 9, 'roca', C); bulto(p, 0, .2 + .74 * k, 0, .24, .16, .21, 'roca', C, 9, 5); bulto(p, 0, .2 + 1.0 * k, .02, .19, .21, .19, 'roca', '#b1b3a8', 9, 6)
    for s in (-1, 1): p.tubo((s * .22, .2 + .70 * k, 0), (s * .05, .2 + .46 * k, .24), .075, 5, 'roca', C)
    q = [(-.21, .2 + .80 * k, .19), (.21, .2 + .80 * k, .19), (.24, .2 + .42 * k, .36), (0, .2 + .36 * k, .39), (-.24, .2 + .42 * k, .36)]; p.cara([q[4], q[3], q[2], q[1], q[0]], 'yeso', babero); p.cara([q[4], q[3], q[2], q[1], q[0]][::-1], 'yeso', babero)
    if alto > 1: p.cil(0, .2 + 1.12 * k, .0, .2, .06, .16, 9, 'yeso', babero)
    p.choque(0, 0, .5, .5, 0, 1.2)
jizo('jizo_1', '#c23a22', 1.0); jizo('jizo_2', '#d8542c', 1.14); jizo('jizo_3', '#e6dcc4', .9)
@pieza('zorro_guardian', lejos=1)
def _(p):                                                             # 6,5 m, sentado, con una llave de oro en la boca
    C, S = '#f1f0ec', '#d9d9da'; p.caja(0, -1.5, 0, 4.0, 2.9, 4.6, 'sillar', PIEDRA, 'd', bisel=.15, choca=True); p.caja(0, 1.4, 0, 3.6, .3, 4.2, 'piedra', '#c4bfb0', bisel=.08); y = 1.7
    bulto(p, 0, y + 1.0, -.65, 1.15, 1.2, 1.35, 'yeso', C, 14, 9); bulto(p, 0, y + 2.1, .15, .88, 1.55, .85, 'yeso', C, 14, 9, cabecea=.12); bulto(p, 0, y + 2.3, .55, .62, 1.0, .6, 'yeso', '#ffffff', 12, 8)
    for s in (-1, 1):
        p.tubo((s * .46, y + 1.9, .85), (s * .44, y + .2, 1.15), .27, 9, 'yeso', C, .2); bulto(p, s * .44, y + .16, 1.35, .27, .18, .42, 'yeso', C, 9, 5); bulto(p, s * .92, y + .72, -.1, .5, .78, .95, 'yeso', S, 11, 7); bulto(p, s * .9, y + .16, .72, .28, .18, .5, 'yeso', C, 9, 5)
        q = [(s * .16, y + 4.55, .15), (s * .72, y + 4.35, .05), (s * .58, y + 5.55, -.05)]; o = (s * .42, y + 4.5, -.25)
        for a, b, c, col in ((q[0], q[1], q[2], '#c8452e'), (q[1], o, q[2], C), (o, q[0], q[2], C)): [p.cara([a, b, c][::d], 'yeso', col) for d in (1, -1)]
        p.tubo((s * .26, y + 4.18, .92), (s * .60, y + 4.36, .66), .06, 5, 'liso', '#c8452e'); p.cil(s * .56, y + 3.55, .72, .1, .1, .08, 6, 'liso', '#c8452e')
    bulto(p, 0, y + 4.05, .2, .72, .68, .74, 'yeso', C, 14, 9); p.tubo((0, y + 3.95, .7), (0, y + 3.72, 1.5), .36, 9, 'yeso', C, .13); bulto(p, 0, y + 3.74, 1.52, .13, .12, .12, 'liso', '#2a2422', 7, 5); p.caja(0, y + 3.42, 1.15, 1.5, .13, .13, 'liso', ORO_); p.caja(.7, y + 3.2, 1.15, .13, .3, .13, 'liso', ORO_)
    p.cil(0, y + 3.05, .28, .68, .74, .34, 14, 'yeso', LACRE, False); bulto(p, 0, y + 2.9, 1.0, .2, .2, .2, 'liso', ORO_, 8, 6)
    for k in range(5):                                                # la cola, abierta en cinco
        g = (k - 2) * .34; a = [(math.sin(g) * .3, y + .7, -1.7), (math.sin(g) * 1.5, y + 2.0, -2.4), (math.sin(g) * 2.5, y + 3.6 + math.cos(g) * .8, -2.1), (math.sin(g) * 2.9, y + 4.5 + math.cos(g) * 1.0, -1.6)]
        for (u, v, r0, r1, col) in ((a[0], a[1], .30, .50, C), (a[1], a[2], .50, .40, C), (a[2], a[3], .40, .03, '#c8452e')): p.tubo(u, v, r0, 8, 'yeso', col, r1)
    p.choque(0, 0, 3.6, 4.2, 1, 7)


# --- las espadas de los caídos
def hoja_clavada(p, L, w, incl, giro, guarda=ORO_, trenza='#2b3550', acero='#c3ccd4', trapo=None):
    """Katana hundida en la tierra. L: metros de hoja a la vista."""
    with p.en(0, 0, 0, giro, incl):
        n = 5; f = lambda t: .05 * L * (t ** 2); g = w * .30
        for k in range(n):
            a, b = k / n, (k + 1) / n; y0, y1 = -.2 * L * (1 - a) + L * a, -.2 * L * (1 - b) + L * b; x0, x1 = f(a), f(b)
            for s in (1, -1): p.cara([(x0 - w * .5, y0, 0), (x0 + w * .12, y0, g * .5 * s), (x1 + w * .12, y1, g * .5 * s), (x1 - w * .5, y1, 0)][::s], 'liso', acero, .95); p.cara([(x0 + w * .12, y0, g * .5 * s), (x0 + w * .5, y0, g * .3 * s), (x1 + w * .5, y1, g * .3 * s), (x1 + w * .12, y1, g * .5 * s)][::s], 'liso', '#8d98a4', .8)
            p.cara([(x0 + w * .5, y0, g * .3), (x0 + w * .5, y0, -g * .3), (x1 + w * .5, y1, -g * .3), (x1 + w * .5, y1, g * .3)], 'liso', '#7d8894', .7)
        x = f(1); p.cil(x, L, 0, w * 1.25, w * 1.25, w * .22, 10, 'liso', guarda); m = 5; H = L * .36
        for k in range(m): p.cil(x + .012 * L * k / m, L + w * .22 + H * k / m, 0, w * .46, w * .42, H / m, 6, 'paja', trenza if k % 2 else '#e6dcc4')
        p.cil(x + .012 * L, L + w * .22 + H, 0, w * .5, w * .4, w * .35, 7, 'liso', guarda)
        if trapo: [p.cara([(x, L * .98, w * .5), (x - .5 * L, L * .80, w * 1.5), (x - .62 * L, L * .52, w * .8), (x - .08 * L, L * .74, w * .6)][::s], 'yeso', trapo) for s in (1, -1)]
for k, (L, i, c, t_) in enumerate(((1.25, .10, '#2b3550', None), (1.05, -.18, '#6a2a22', '#b23a26'), (1.45, .22, '#2c2826', None), (.9, -.06, '#3b5a44', None), (1.2, .30, '#4a3a5e', '#e6dcc4'))):
    q = Pieza(f'espada_{k + 1}', 'obra'); hoja_clavada(q, L, .085, i, .4 * k, [ORO_, '#4a4a4e'][k % 2], c, trapo=t_)
@pieza('espada_general', lejos=1)
def _(p):                                                             # la del general: 24 m, hundida en un túmulo de roca
    hoja_clavada(p, 17, 2.3, -.13, .15, ORO_, '#7a2418', '#cfd8de'); r = p.azar
    for k in range(11): g = k / 11 * 6.283; d = 2.6 + r.random() * 1.6; bulto(p, math.sin(g) * d, -.4, math.cos(g) * d, 1.3 + r.random(), 1.2 + r.random() * 1.3, 1.2 + r.random(), 'roca', ['#7d7f7a', '#8b8d86', '#6f726e'][k % 3], 7, 4, giro=g)
    q = [(math.sin(t) * 1.6 - .2, 6.2 + .3 * math.cos(t * 2), math.cos(t) * 1.3) for t in np.arange(13) / 12 * 6.2832]                                                                    # cuerda sagrada con papeles
    for j, (a, b) in enumerate(zip(q, q[1:])): p.tubo(a, b, .24, 7, 'paja', '#e0c68c'); [p.cara([(a[0] - .22, a[1] - 1.5, a[2] * 1.12), (a[0] + .22, a[1] - 1.6, a[2] * 1.12), (a[0] + .22, a[1], a[2] * 1.06), (a[0] - .22, a[1], a[2] * 1.06)][::s], 'liso', '#f6f2e8') for s in (1, -1)] if j % 2 == 0 else None
    p.choque(0, 0, 6.4, 6.4, -1, 16)


# --- la esfera que midió el cielo
@pieza('esfera_estrellas', lejos=1)
def _(p):                                                             # 13 m, de bronce, sobre un estrado octogonal
    for k, (a, h) in enumerate(((7.0, .5), (5.8, .5), (4.6, .5))): p.cil(0, .5 * k - .3 * (k == 0), 0, a, a - .1, h + .3 * (k == 0), 8, 'piedra', ['#a7a498', '#b9b5a8', '#c8c3b4'][k], suave=False)
    B, O, y, R = '#7a6a3e', ORO_, 7.9, 4.7
    for g in range(4):                                                # cuatro dragones de bronce que la sostienen
        a = g * math.pi / 2 + .785; q = [(math.sin(a) * 3.6, 1.4, math.cos(a) * 3.6), (math.sin(a + .2) * 4.4, 3.0, math.cos(a + .2) * 4.4), (math.sin(a) * 3.7, 4.6, math.cos(a) * 3.7), (math.sin(a) * 4.0, 5.9, math.cos(a) * 4.0)]; [p.tubo(u, v, .44 - .05 * k, 8, 'oxido', '#4f7a66', .39 - .05 * k) for k, (u, v) in enumerate(zip(q, q[1:]))]; bulto(p, *q[3], .5, .42, .62, 'oxido', '#4f7a66', 8, 5, giro=a)
    def aro(radio, grueso, eje, color, n=36, ancho=.5):
        e = np.array(eje, float); e /= np.linalg.norm(e); o = np.cross(e, [0, 1, 0] if abs(e[1]) < .9 else [1, 0, 0]); o /= np.linalg.norm(o); w = np.cross(e, o); P = lambda t, r, s: tuple(np.array([0, y, 0]) + (o * math.cos(t) + w * math.sin(t)) * r + e * s)
        for j in range(n):
            a, b = j / n * 6.2832, (j + 1) / n * 6.2832; r0, r1, h = radio - grueso, radio, ancho / 2
            for q in ([P(a, r1, -h), P(b, r1, -h), P(b, r1, h), P(a, r1, h)], [P(a, r0, h), P(b, r0, h), P(b, r0, -h), P(a, r0, -h)], [P(a, r0, h), P(a, r1, h), P(b, r1, h), P(b, r0, h)], [P(b, r0, -h), P(b, r1, -h), P(a, r1, -h), P(a, r0, -h)]): p.cara(q[::-1], 'liso', color)
    aro(R, .34, (0, 1, 0), O, 40, .5); aro(R, .30, (0, 0, 1), B, 40, .4); aro(R - .4, .26, (1, .0, 0), B, 36, .36); aro(R - .8, .24, (.4, .9, .1), O, 34, .6); aro(R - 1.3, .2, (-.6, .5, .5), '#a8842e', 32, .3)
    bulto(p, 0, y, 0, 1.15, 1.15, 1.15, 'luz', '#9fd8ff', 14, 10); p.tubo((-1.7, y - 3.7, -.8), (1.7, y + 3.7, .8), .1, 6, 'liso', O)
    for k in range(9): g = k * 2.4; h = -2.5 + k * .62; r_ = math.sqrt(max(.1, 3.1 ** 2 - h * h)); bulto(p, math.sin(g) * r_, y + h, math.cos(g) * r_, .2, .2, .2, 'luz', '#ffe2a0', 7, 5)
    p.luz(0, y - 2, 4, '#a8d8ff', 4.6, 18); p.choque(0, 0, 10.5, 10.5, 0, 12)
@pieza('casa_farero')
def _(p):                                                             # barraca de tablas con farol
    p.caja(0, -.4, 0, 5.4, .8, 4.2, 'sillar', PIEDRA, 'd', choca=True)
    with p.en(0, .4, 0): muro_casa(p, 4.6, 3.6, 2.7, 'madera', '#7a5a42', sem=81)
    p.tejado(0, 3.1, 0, 4.6, 3.6, 1.7, .9, 'dos', '#4a5358', curva=.2); p.cil(1.7, 2.1, 2.3, .2, .2, .5, 8, 'luz', '#ffb060'); p.luz(1.7, 2.2, 2.9, '#ffb060', 2.4, 10); p.choque(0, 0, 4.8, 3.8, 0, 3.4)
