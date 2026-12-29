"""Piezas de la ciudad ampliada: edificios de dos, tres y cuatro plantas con terraza, escaleras exteriores, pasarelas y calle."""
import math
import numpy as np
from mundo_kit import *

PLANTA = 3.4; FONDO = 10.5
NEON = ['#ff4a5c', '#38e0d0', '#ffb03a', '#c05cff', '#4aa8ff', '#ff6ec0', '#9aff6a', '#fff0c8']
PAREDES = {'tienda': [('yeso', '#8f8a80'), ('azulejo', '#5f7078'), ('ladrillo', '#7a4a3c'), ('azulejo', '#8a7a68')], 'oficina': [('hormigon', '#7c828a'), ('azulejo', '#4c5a68'), ('hormigon', '#8c8880')],
           'vivienda': [('yeso', '#a39a88'), ('ladrillo', '#6d5348'), ('yeso', '#7d8890'), ('hormigon', '#8f8b84')], 'machiya': [('madera', '#6a4a34'), ('madera', '#4c3a2e'), ('yeso', '#b4a890')]}


def climatizador(p, x, y, z, giro=0):
    with p.en(x, y, z, giro):
        p.caja(0, 0, 0, .86, .62, .34, 'liso', '#a9aca8', bisel=.03); p.cil(.14, .31, .172, .22, .22, .01, 10, 'liso', '#4b5054'); p.caja(0, -.08, 0, .7, .08, .28, 'liso', '#50555a')


def fachada(p, estilo, plantas, a, z0, sem, frente, capa, color, tono):
    """Una cara del edificio, de ancho `a`, mirando a +z del marco. Los vanos se reparten a lo ancho."""
    r = np.random.default_rng(sem); n = max(2, int(a // 2.5)); paso = a / n; marco = ['#2f343a', '#51463a', '#6e7274'][sem % 3]
    for f in range(plantas):
        y = f * PLANTA
        if f == 0 and frente:
            fondo = ['#ffcf8a', '#d8ecff', '#ffb878'][sem % 3]
            if estilo == 'machiya':
                for k in range(n):
                    x = -a / 2 + paso * (k + .5); p.ventana(x, .55, paso - .5, 1.9, .02, (.95, .1, r.random()), marco)
                    for q in range(9): p.caja(x - paso / 2 + .3 + q * (paso - .6) / 8, .5, .14, .05, 2.0, .05, 'madera', '#3a281e', 'du')
                p.caja(0, 2.72, .55, a + .2, .1, 1.3, 'teja', '#39414a'); p.caja(0, 2.62, .5, a, .1, 1.1, 'madera', '#4a3426')
                for k in range(n + 1): p.caja(-a / 2 + paso * k, 0, .1, .18, 2.7, .2, 'madera', '#4a3226', 'du')
                for k in range(max(1, n // 2)):
                    x = -a / 2 + paso * (1 + 2 * k); p.cil(x, 1.72, .92, .17, .17, .5, 8, 'luz', '#ff9a4a'); p.luz(x, 1.9, 1.0, '#ff9a4a', 1.1, 6)
            else:
                puerta = sem % n
                for k in range(n):
                    x = -a / 2 + paso * (k + .5)
                    if k == puerta: p.panel(x, .06, .04, 1.5, 2.3, fondo, luz=1.5, alcance=7); p.caja(x, 0, .5, 1.9, .10, 1.0, 'hormigon', '#7a7d80'); [p.caja(x + s * .8, .06, .08, .09, 2.3, .12, 'liso', marco, 'd') for s in (-1, 0, 1)]
                    else: p.panel(x, .55, .03, paso - .35, 1.85, fondo, luz=.9, alcance=6); p.caja(x, 0, .10, paso - .2, .55, .2, 'azulejo' if sem % 2 else 'madera', color); [p.caja(x + s * (paso - .35) / 2, .5, .08, .07, 1.95, .12, 'liso', marco, 'd') for s in (-1, 0, 1)]; [p.caja(x + s * (paso - .9) / 3, .55, .02, (paso - .9) / 4, .3 + .5 * r.random(), .06, 'liso', tuple(r.random(3) * .3 + .1)) for s in (-1, 0, 1)]
                p.caja(0, 2.62, .12, a, .55, .24, 'liso', marco, bisel=.04)
                k = int(r.integers(2, 4)); p.rotulo((r.random() - .5) * (a - k * 1.3), 2.68, .27, k * .95, .44, list(r.integers(8, 16, k)), tono, .08, True)
                for q in range(2 if a > 9 else 1):                      # toldo de tela
                    x = -a / 4 + q * a / 2; c = ['#7c2830', '#25505a', '#8c6a34', '#39454e'][(sem + q) % 4]; w = a / 2.6
                    p.cara([(x - w / 2, 2.06, 1.32), (x + w / 2, 2.06, 1.32), (x + w / 2, 2.56, .2), (x - w / 2, 2.56, .2)], 'liso', c); p.cara([(x - w / 2, 1.86, 1.33), (x + w / 2, 1.86, 1.33), (x + w / 2, 2.06, 1.32), (x - w / 2, 2.06, 1.32)], 'liso', c); p.cara([(x + w / 2, 2.05, 1.32), (x - w / 2, 2.05, 1.32), (x - w / 2, 2.55, .2), (x + w / 2, 2.55, .2)], 'liso', c, .5)
            continue
        if estilo == 'oficina' and frente:
            p.ventana(0, y + .95, a - .7, 1.75, .02, None, marco); 
            for k in range(1, n): p.caja(-a / 2 + paso * k, y + .9, .1, .10, 1.85, .14, 'liso', marco, 'du')
            p.caja(0, y + .1, .16, a, .55, .30, capa, color, bisel=.03)
        elif estilo == 'vivienda' and frente:
            p.caja(0, y - .06, .62, a - .3, .16, 1.24, 'hormigon', '#85878a')
            for k in range(n):
                x = -a / 2 + paso * (k + .5); p.ventana(x, y + .12, paso - .75, 2.15, .02, None, marco, repisa=False)
                if r.random() < .5: climatizador(p, x + paso * .28, y + .12, .28)
                if r.random() < .45:
                    p.tubo((x - .8, y + 2.05, .9), (x + .8, y + 2.05, .9), .015, 4, 'liso', '#a0a4a6')
                    for q in range(3): c = tuple(r.random(3) * .35 + .12); xx = x - .55 + q * .5; p.cara([(xx, y + 1.35 - .2 * r.random(), .9), (xx + .4, y + 1.35, .9), (xx + .4, y + 2.05, .9), (xx, y + 2.05, .9)], 'liso', c); p.cara([(xx + .4, y + 1.35, .89), (xx, y + 1.35, .89), (xx, y + 2.05, .89), (xx + .4, y + 2.05, .89)], 'liso', c)
                if k: p.caja(-a / 2 + paso * k, y + .1, .6, .06, 1.9, 1.1, 'yeso', '#9a9c98')
            p.caja(0, y + .10, 1.20, a - .3, .95, .07, 'chapa' if sem % 2 else 'liso', '#8a9296' if sem % 2 else color); p.caja(0, y + 1.05, 1.20, a - .26, .05, .12, 'liso', marco)
        elif estilo == 'machiya' and frente:
            for k in range(n):
                x = -a / 2 + paso * (k + .5); p.ventana(x, y + .85, paso - .6, 1.6, .02, (r.random(), .08, r.random()), '#3a281e')
                for q in range(7): p.caja(x - paso / 2 + .36 + q * (paso - .72) / 6, y + .8, .13, .045, 1.7, .045, 'madera', '#3a281e', 'du')
            p.caja(0, y - .02, .35, a + .1, .12, .8, 'madera', '#4a3426'); p.baranda((-a / 2, y + .08, .7), (a / 2, y + .08, .7), '#4a3226', .75, 1.0, .03, False)
            if f < plantas - 0: p.caja(0, y + 2.75, .45, a + .3, .1, 1.1, 'teja', '#39414a')
        else:
            for k in range(n):
                x = -a / 2 + paso * (k + .5); q = r.random()
                if not frente and f == 0 and k == sem % n: p.caja(x, 0, .05, 1.0, 2.15, .08, 'oxido', '#56616a'); p.caja(x, 2.2, .4, 1.4, .07, .8, 'liso', marco); p.panel(x, 2.32, .06, .3, .16, '#ffe2b0', luz=.7, alcance=5); continue
                if q < .78: p.ventana(x, y + 1.0, min(1.5, paso - .9), 1.35, .02, None, marco)
                if q > .55: climatizador(p, x + .1, y + .18, .24)
    if not frente:                                                       # bajantes, tuberías y cuadros
        for s in (-1, 1):
            x = s * (a / 2 - .28); p.tubo((x, 0, .1), (x, plantas * PLANTA, .1), .055, 6, 'liso', '#6d7276')
        x = a / 2 - .9; p.caja(x, 1.0, .12, .5, .7, .2, 'oxido', '#6a7a74')
    for f in range(1, plantas + 1): p.caja(0, f * PLANTA - .28, .06, a + .04, .22, .12, 'hormigon' if estilo != 'machiya' else 'madera', '#7f8285' if estilo != 'machiya' else '#4a3426')


def edificio(estilo, plantas, a, sem):
    p = Pieza(f'edificio_{estilo}{plantas}_{sem}', lejos=1); p.ancho, p.fondo, p.plantas = a, FONDO, plantas
    r = np.random.default_rng(sem * 97 + plantas); capa, color = PAREDES[estilo][sem % len(PAREDES[estilo])]; H = plantas * PLANTA; f = FONDO; tono = NEON[(sem * 3 + plantas) % len(NEON)]
    for k in range(plantas):
        y0 = k * PLANTA; p.caja(0, y0, 0, a, PLANTA, f, capa, color, 'ud', ao=(.62 if k == 0 else .82, .92))
    p.caja(0, 0, 0, a + .12, .35, f + .12, 'hormigon', '#5c6064', 'd'); p.cara([(-a / 2, H, f / 2), (a / 2, H, f / 2), (a / 2, H, -f / 2), (-a / 2, H, -f / 2)], 'grava' if sem % 2 else 'hormigon', '#75787a' if sem % 2 else '#6e7478', .86)
    for giro, an, z, fr in ((0, a, f / 2, True), (math.pi, a, f / 2, False), (math.pi / 2, f, a / 2, False), (-math.pi / 2, f, a / 2, False)):
        with p.en(math.sin(giro) * z, 0, math.cos(giro) * z, giro): fachada(p, estilo, plantas, an, 0, sem + (0 if fr else int(abs(giro) * 10)), fr, capa, color, tono)
    p.suelo(0, 0, a, f, H); p.choque(0, 0, a, f, 0, H - .25)
    # banderola vertical de neón
    if estilo in ('tienda', 'oficina'):
        k = min(5, plantas + 1); s = 1 if sem % 2 else -1; x = s * (a / 2 - .15); y = 3.5
        with p.en(x, y, f / 2 + .75, math.pi / 2): p.rotulo(0, 0, .12, .95, k * .98, list(r.integers(0, 8, k)), tono, .24, fuerza=2.4)
        for q in (0.4, k * .98 - .4): p.tubo((x, y + q, f / 2), (x, y + q, f / 2 + .4), .04, 4, 'liso', '#33383d')
    if estilo == 'machiya': p.caja(0, H - .12, 0, a + .9, .16, f + .9, 'teja', '#39414a'); p.caja(0, H - .22, 0, a + .7, .12, f + .7, 'madera', '#4a3426')
    # la terraza: enseres pegados a dos esquinas, con el centro libre para pelear
    with p.en(0, H, 0):
        sx, sz = (1 if sem % 2 else -1), (-1 if plantas % 2 else 1)
        x, z = sx * (a / 2 - 1.7), sz * (f / 2 - 1.6)
        if sem % 3 != 1:
            for q in ((-.7, -.7), (.7, -.7), (.7, .7), (-.7, .7)): p.tubo((x + q[0], 0, z + q[1]), (x + q[0] * .9, 1.5, z + q[1] * .9), .05, 4, 'liso', '#4a4f54')
            p.cil(x, 1.5, z, 1.0, 1.0, 1.7, 12, 'madera' if sem % 2 else 'chapa', '#6a5140' if sem % 2 else '#8c979c'); p.cil(x, 3.2, z, 1.1, .05, .45, 12, 'chapa', '#5d666c', False); p.choque(x, z, 1.7, 1.7, 0, 3)
        else:
            p.caja(x, 0, z, 2.3, 2.3, 2.0, capa, color, 'd', choca=True); p.caja(x, 2.3, z, 2.6, .14, 2.3, 'hormigon', '#74787b'); p.caja(x - sx * 1.16, .02, z, .06, 2.0, .95, 'oxido', '#4d5a62'); p.panel(x - sx * 1.21, 2.06, z, .4, .12, '#ffdca0', -sx * math.pi / 2, .9, 6)
        x2 = -sx * (a / 2 - 1.2)
        for q in range(2): climatizador(p, x2, .1, sz * (f / 2 - 1.3 - q * 1.0), math.pi / 2)
        p.choque(x2, sz * (f / 2 - 1.8), .9, 2.0, 0, 1)
        if estilo in ('vivienda', 'machiya'):
            z3 = -sz * (f / 2 - 1.1); p.caja(-sx * 1.0, 0, z3, 2.4, .42, .7, 'madera', '#5c4432', choca=True); 
            for q in range(6): c = tuple(np.array([.05, .13, .035]) * (1 + r.random())); p.cil(-sx * 1.0 - 1 + q * .4, .38, z3, .2, .08, .28 + .2 * r.random(), 5, 'liso', c)
        else:
            z3 = -sz * (f / 2 - .5); w = min(6, a - 4)
            for q in (-w / 2 + .3, 0, w / 2 - .3): p.tubo((q, 0, z3), (q, 3.2, z3), .06, 4, 'liso', '#3e444a'); p.tubo((q, 2.6, z3), (q, 0, z3 + sz * .9), .035, 4, 'liso', '#3e444a')
            q = 4; p.rotulo(0, 1.5, z3 - sz * .12, w, 1.5, list(r.integers(8, 16, q // 2)), tono, .14, True, 0 if sz < 0 else math.pi, 3); p.choque(0, z3 + sz * .2, w, .8, 0, 3)
    return p


EDIFICIOS = []
for estilo, plantas, a, sem in [('tienda', 2, 10, 1), ('tienda', 2, 12, 2), ('tienda', 3, 10, 3), ('tienda', 3, 12, 4), ('tienda', 4, 10, 5), ('tienda', 4, 12, 6), ('oficina', 3, 14, 1), ('oficina', 4, 12, 2), ('oficina', 4, 14, 3), ('oficina', 2, 14, 5),
                               ('vivienda', 2, 12, 1), ('vivienda', 3, 12, 2), ('vivienda', 3, 14, 3), ('vivienda', 4, 12, 4), ('vivienda', 4, 14, 5), ('machiya', 2, 10, 1), ('machiya', 2, 12, 2), ('machiya', 3, 10, 3), ('machiya', 3, 12, 5)]:
    EDIFICIOS.append(edificio(estilo, plantas, a, sem))

# --- pretil de la terraza: un metro que se estira, y el poste de los huecos
SESGO = 3.35
p = Pieza('pretil'); p.caja(0, 0, -.12, 1, .92, .20, 'hormigon', '#8a8d8e', 'd', choca=True, ao=(.6, 1)); p.caja(0, .92, -.12, 1, .09, .32, 'hormigon', '#6d7174')
p = Pieza('pretil_poste'); p.caja(0, 0, -.12, .22, 1.2, .32, 'hormigon', '#74787a', bisel=.03)

# --- escaleras de incendios: dos carriles en zigzag, pegadas a la fachada (el muro queda en z = 0)
for n in (2, 3, 4):
    p = Pieza(f'escalera_{n}', lejos=1); L, D, w = 5.2, 1.5, 1.34; ac = '#46525a'
    for k in range(n):
        y0, y1 = k * PLANTA, (k + 1) * PLANTA; s = 1 if k % 2 == 0 else -1; z = 2.25 if k % 2 == 0 else .82
        with p.en(0, 0, z, math.pi / 2 * s): p.rampa(0, 0, w, L, y0, y1, 'oxido', '#66727a', .19, zanca=ac, abierta=True, baranda=(True, True))
        xd = s * (L / 2 + D / 2); p.caja(xd, y1 - .10, 1.53, D, .10, 3.0, 'oxido', '#66727a', pisa=True); p.baranda((xd + s * D / 2, y1, .1), (xd + s * D / 2, y1, 3.0), ac); 
        if k < n - 1 or True: p.baranda((xd - s * D / 2, y1, 3.0), (xd + s * D / 2, y1, 3.0), ac)
        p.panel(xd, y1 - .2, 2.98, .5, .1, '#ffd9a0', luz=1.0, alcance=6)
    for x in (-L / 2 - D + .05, -L / 2, L / 2, L / 2 + D - .05):
        for z in (.1, 3.0): p.tubo((x, 0, z), (x, (n if abs(x) > L / 2 + .1 and (x > 0) == (n % 2 == 1) else n - 1 + (abs(x) < L / 2 + .1 and (x > 0) == (n % 2 == 1))) * PLANTA, z), .06, 6, 'liso', ac)
    p.ancho, p.fondo = L + 2 * D, 3.1

# --- pasarelas entre terrazas (largo en z, centradas)
for largo in (6, 8, 10, 12, 14, 16, 18, 20):
    for cae in (0, 1):
        if cae and largo < 10: continue
        p = Pieza(f'pasarela_{largo}{"d" if cae else ""}', lejos=1); y0, y1 = 0, PLANTA * cae; w = 1.9
        n = max(2, round(largo / 2)); f = lambda t: y0 + (y1 - y0) * t
        for k in range(n * 2):
            t0, t1 = k / n / 2, (k + 1) / n / 2; p.viga((0, f(t0) - .05, -largo / 2 + largo * t0), (0, f(t1) - .05, -largo / 2 + largo * t1 - .03), w, .08, 'madera', '#6a503c' if k % 3 else '#5a4434')
        for s in (-1, 1):
            p.viga((s * w / 2, y0 - .2, -largo / 2), (s * w / 2, y1 - .2, largo / 2), .12, .3, 'oxido', '#5c4438'); p.baranda((s * w / 2, y0, -largo / 2), (s * w / 2, y1, largo / 2), '#54483e', 1.05, 1.5)
            for k in range(n): a, b = k / n, (k + 1) / n; p.tubo((s * w / 2, f(a) - .35, -largo / 2 + largo * a), (s * w / 2, f(b) + (0 if k % 2 else -.35), -largo / 2 + largo * b), .03, 4, 'liso', '#4a3a32')
        p.suelo(0, 0, w, largo + .5, y0, y1)
        for k in range(1, n, 3): z = -largo / 2 + largo * k / n; p.cil(w / 2, f(k / n) + .95, z, .12, .12, .3, 6, 'luz', '#ff8a4a'); p.luz(w / 2, f(k / n) + 1, z, '#ff8a4a', 1.0, 6)


# --- calle
@pieza('farola')
def _(p):
    p.cil(0, 0, 0, .20, .15, .5, 8, 'liso', '#30363c', choca=True); p.cil(0, .5, 0, .085, .06, 4.9, 8, 'liso', '#30363c'); p.viga((0, 5.35, 0), (0, 5.6, 1.5), .09, .09, 'liso', '#30363c'); p.caja(0, 5.50, 1.6, .34, .12, .8, 'liso', '#30363c', bisel=.04)
    p.cara([(-.13, 5.49, 1.25), (.13, 5.49, 1.25), (.13, 5.49, 1.95), (-.13, 5.49, 1.95)], 'luz', '#ffc98a'); p.luz(0, 4.6, 1.6, '#ffb870', 3.6, 13)


@pieza('farol_calle')
def _(p):
    p.caja(0, 0, 0, .3, .3, .3, 'piedra', '#77797a', bisel=.04); p.caja(0, .3, 0, .12, 2.5, .12, 'madera', '#4a3226', choca=True); p.caja(0, 2.72, .2, .1, .1, .9, 'madera', '#4a3226'); p.cil(0, 2.02, .5, .2, .2, .6, 8, 'luz', '#ff8a42'); [p.cil(0, y, .5, .14, .14, .06, 8, 'liso', '#241c18') for y in (1.97, 2.62)]; p.luz(0, 2.1, .6, '#ff9048', 2.0, 9)


@pieza('poste')
def _(p):
    p.cil(0, 0, 0, .17, .12, 8.6, 8, 'hormigon', '#7a7c7c', choca=True)
    for y in (8.0, 7.2): p.caja(0, y, 0, 2.2, .12, .12, 'liso', '#5a5f62'); [p.cil(x, y + .12, 0, .05, .05, .2, 6, 'liso', '#a8a49a') for x in (-1, -.5, .5, 1)]
    for s in (-1, 1): p.cil(s * .42, 5.9, .1, .28, .28, .8, 8, 'liso', '#686e70')
    p.caja(0, 5.8, 0, 1.3, .1, .3, 'liso', '#4d5254'); p.caja(0, 1.3, .18, .34, .7, .14, 'oxido', '#5f6e70')


@pieza('cables', sombra=False)
def _(p):                                                              # de poste a poste, 26 m en z
    for x, y, c in ((-1, 8.3, .7), (-.5, 8.3, .9), (.5, 8.3, .8), (1, 8.3, .6), (-1, 7.5, 1.0), (1, 7.5, 1.1), (.1, 6.4, 1.3)):
        q = [(x, y - c * (1 - (2 * t - 1) ** 2), -13 + 26 * t) for t in np.linspace(0, 1, 9)]
        for a, b in zip(q, q[1:]): p.tubo(a, b, .022, 3, 'liso', '#15171a')


@pieza('expendedora')
def _(p):
    for k, (c, l) in enumerate((('#a83238', '#ffe8d0'), ('#2c5a8c', '#d8f0ff'))):
        x = -.52 + k * 1.04; p.caja(x, 0, 0, .98, 1.86, .74, 'liso', c, bisel=.04); p.panel(x, .82, .375, .8, .9, l, luz=1.3, alcance=5); p.caja(x, .2, .37, .7, .22, .03, 'liso', '#16181c')
        for f in range(3): [p.cil(x - .3 + q * .15, .86 + f * .3, .40, .045, .045, .2, 6, 'liso', tuple(p.azar.random(3) * .5)) for q in range(5)]
    p.choque(0, 0, 2.0, .74, 0, 1.9)


@pieza('puesto')
def _(p):
    for x in (-1.5, 1.5):
        for z in (-.8, .8): p.caja(x, 0, z, .09, 2.2, .09, 'madera', '#5a4030')
    p.caja(0, 0, .55, 3.1, .95, .6, 'madera', '#6d4a34', choca=True); p.caja(0, .95, .55, 3.3, .07, .8, 'madera', '#80583c'); p.tejado(0, 2.2, 0, 3.1, 1.7, .5, .35, 'dos', '#7a2a2c', 'liso', .1, '#5c2022', 2)
    for q in range(4): p.cara([(-1.5 + q * .76, 1.75, 1.2), (-.8 + q * .76, 1.75, 1.2), (-.8 + q * .76, 2.2, 1.18), (-1.5 + q * .76, 2.2, 1.18)], 'liso', '#8c2c30' if q % 2 else '#d8cdb8')
    for q in range(7): p.cil(-1.2 + q * .4, 1.02, .5, .13, .09, .12, 7, 'liso', tuple(p.azar.random(3) * .4 + .08))
    for x in (-1.2, 0, 1.2): p.cil(x, 1.45, 1.1, .13, .13, .36, 8, 'luz', '#ff8a48')
    p.luz(0, 1.5, 1.2, '#ff9a58', 2.2, 8); p.choque(0, -.8, 3.0, .15, 0, 2)


@pieza('banco')
def _(p):
    p.caja(0, .42, 0, 1.8, .07, .5, 'madera', '#7a5a40', choca=True); p.caja(0, .55, -.24, 1.8, .4, .06, 'madera', '#7a5a40'); [p.caja(x, 0, 0, .1, .42, .44, 'liso', '#33393e') for x in (-.7, .7)]


@pieza('basura')
def _(p):
    p.caja(0, 0, 0, 1.7, 1.15, .95, 'oxido', '#3f5a50', bisel=.05, choca=True); p.caja(0, 1.15, -.05, 1.76, .1, 1.0, 'liso', '#2d3f3a'); [p.cil(1.3 + q * .3, 0, .1 * q, .28, .2, .5, 7, 'liso', '#202428') for q in range(2)]


@pieza('cajas')
def _(p):
    for x, y, z, s, g in ((0, 0, 0, .8, .1), (.95, 0, .1, .7, -.2), (.3, .8, .05, .6, .4), (-.75, 0, .5, .55, .7)): p.caja(x, y, z, s, s, s, 'madera', '#7a5c40', giro=g); 
    p.choque(.1, .1, 2.2, 1.0, 0, 1.2)


@pieza('jardinera')
def _(p):
    p.caja(0, 0, 0, 2.6, .5, .8, 'hormigon', '#7a7d7e', bisel=.04, choca=True); r = p.azar
    for q in range(9): p.cil(-1.1 + q * .27, .42, (r.random() - .5) * .3, .24, .06, .35 + .3 * r.random(), 5, 'liso', tuple(np.array([.035, .10, .03]) * (1 + r.random())))


@pieza('conos')
def _(p):
    for x, z in ((-.8, 0), (0, .2), (.8, -.1)): p.caja(x, 0, z, .36, .04, .36, 'liso', '#2a2a2a'); p.cil(x, .04, z, .14, .03, .62, 8, 'liso', '#d8542a'); p.cil(x, .3, z, .095, .075, .12, 8, 'liso', '#d8d4cc')


@pieza('santuario_urbano')
def _(p):
    p.caja(0, 0, 0, 3.2, .4, 3.0, 'piedra', '#7b7d7d', bisel=.05, choca=True); p.caja(0, .4, -.3, 1.7, 1.5, 1.4, 'madera', '#7a3428', 'd'); p.panel(0, .7, .42, 1.0, .9, '#ffc070', luz=2, alcance=8); p.tejado(0, 1.95, -.3, 1.7, 1.4, .9, .55, 'dos', '#39423f')
    for x in (-1.2, 1.2): p.caja(x, .4, 1.1, .16, 2.2, .16, 'madera', '#a8382a'); 
    p.caja(0, 2.35, 1.1, 3.0, .2, .24, 'madera', '#a8382a'); p.caja(0, 1.95, 1.1, 2.5, .12, .14, 'madera', '#a8382a')


# --- viaducto del tren viejo: tramo de 24 m con andén a 7 m de altura
def _via(p, abierto):
    for z in (-6, 6): p.caja(0, -9, z, 1.5, 14.6, 1.5, 'hormigon', '#7c7f80', bisel=.12, choca=True); p.cara([(-.75, 4.6, z + .76), (.75, 4.6, z + .76), (2.6, 5.9, z + .76), (-2.6, 5.9, z + .76)], 'hormigon', '#7c7f80'); p.cara([(.75, 4.6, z - .76), (-.75, 4.6, z - .76), (-2.6, 5.9, z - .76), (2.6, 5.9, z - .76)], 'hormigon', '#7c7f80'); [p.cara([(s * .75, 4.6, z - s * .76), (s * 2.6, 5.9, z - s * .76), (s * 2.6, 5.9, z + s * .76), (s * .75, 4.6, z + s * .76)][::-1], 'hormigon', '#7c7f80') for s in (1, -1)]
    p.caja(0, 5.9, 0, 5.6, 1.1, 24, 'hormigon', '#83868a', 'fb'); p.suelo(0, 0, 5.6, 24.4, 7.0)
    for s in (-1, 1):
        for z0, z1 in (((-12, 5.6), (7.4, 12)) if abierto and s > 0 else ((-12, 12),)): p.caja(s * 2.7, 7.0, (z0 + z1) / 2, .2, .95, z1 - z0, 'hormigon', '#8a8d8e', 'd', choca=True); p.caja(s * 2.7, 7.95, (z0 + z1) / 2, .34, .1, z1 - z0, 'hormigon', '#6d7174')
    for s in (-1, 1): p.caja(s * .72, 7.10, 0, .08, .10, 24, 'liso', '#6a4a3a', 'fbd')
    for k in range(30): p.caja(0, 7.0, -11.6 + k * .8, 2.2, .10, .26, 'madera', '#4a3a30', 'd')
    p.caja(-2.55, 7.4, 0, .06, .12, 24, 'liso', '#25292d', 'fb')


_via(Pieza('viaducto', lejos=1), False); _via(Pieza('viaducto_abierto', lejos=1), True)


@pieza('viaducto_roto', lejos=1)
def _(p):
    p.caja(0, -9, -6, 1.5, 14.6, 1.5, 'hormigon', '#7c7f80', bisel=.12, choca=True); p.caja(0, 5.9, -9, 5.6, 1.1, 6, 'hormigon', '#83868a', 'b'); p.caja(0, 5.9, 9.5, 5.6, 1.1, 5, 'hormigon', '#83868a', 'f'); p.suelo(0, -9.1, 5.6, 6.2, 7); p.suelo(0, 9.6, 5.6, 5.2, 7)
    for s in (-1, 1): p.caja(s * 2.7, 7, -9.2, .2, .95, 5.6, 'hormigon', '#8a8d8e', 'd', choca=True); p.caja(s * 2.7, 7, 10, .2, .95, 4, 'hormigon', '#8a8d8e', 'd', choca=True)
    r = p.azar
    for k in range(9): p.tubo((-2.4 + k * .6, 6.4, -6), (-2.4 + k * .6 + r.random() * .4, 6.0 - r.random(), -5 + r.random() * .6), .02, 4, 'liso', '#6a4030')
    p.viga((.9, 7.0, -6.6), (.9, 7.0, 7.6), 1.7, .12, 'madera', '#76583e'); p.suelo(.9, .5, 1.7, 14.6, 7.08); [p.viga((x, 6.85, -6.8), (x, 6.85, 7.7), .12, .2, 'oxido', '#6a4838') for x in (.2, 1.6)]
    for k in range(6): p.caja(-1.5 + r.random() * 3, 0, -3 + k * 1.6, .8 + r.random(), .4 + r.random() * .7, .8 + r.random(), 'hormigon', '#7a7d7e', giro=r.random() * 3, choca=k % 2 == 0)


@pieza('viaducto_estacion', lejos=1)
def _(p):                                                             # escalera ancha desde la calle hasta el andén
    with p.en(3.55, 0, 0, 0): p.rampa(0, 0, 1.8, 11.2, 0, 7.0, 'hormigon', '#7d8082', .175, zanca='#4a4f54', baranda=(False, True))
    with p.en(3.55, 0, 6.5): p.caja(0, 6.8, 0, 1.8, .2, 1.8, 'hormigon', '#7d8082', pisa=True); p.baranda((.9, 7, -.9), (.9, 7, .9), '#4a4f54'); p.baranda((-.9, 7, .9), (.9, 7, .9), '#4a4f54')
    for z in (0, 6.8): p.caja(3.55, 0, z, .5, 3.2 if z == 0 else 6.8, .5, 'hormigon', '#74787a', choca=True)
