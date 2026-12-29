"""Piezas de la Capital del Dragón: edificios de neón, rascacielos, puente de la bahía, autopista, torre y calle.
Mismo banco que el mundo abierto. Los edificios llevan una copia ligera (`_l`) para la distancia. x a la derecha, y arriba, z al frente."""
import math
import numpy as np
import mundo_ciudad, mundo_pueblo, dragon_kit                                   # sus piezas también se usan aquí
import capital_texturas                                                         # da de alta las capas nuevas
from mundo_ciudad import NEON, climatizador
from mundo_kit import *

PISO = 3.6; ROJO, ORO, TINTA = '#d23a24', '#e0a83c', '#20242c'
CIAN, ROSA, LILA, AMBAR, VERDE, AZUL, CREMA = '#35e4f0', '#ff4f9e', '#a86bff', '#ffb347', '#7dff9a', '#4f9bff', '#fff0cf'
TONOS = [CIAN, ROSA, AMBAR, LILA, '#ff5a45', VERDE, AZUL, CREMA]
MEDIDAS = {}                                                                    # ancho, fondo y alto de cada edificio, para repartirlos


def doble(nombre, **k):
    """La función recibe la pieza y si es la copia ligera."""
    def f(g):
        for l in (False, True): g(Pieza(nombre + ('_l' if l else ''), lejos=1, **k), l)
        return g
    return f


# --- superficies con arte
def cuadro(p, a, h, capa, color, u=(0, 1), v=(0, 1), ao=1, x=0, y=0, z=0):
    p.cara([(x - a / 2, y, z), (x + a / 2, y, z), (x + a / 2, y + h, z), (x - a / 2, y + h, z)], capa, color, ao, [(u[0], v[1]), (u[1], v[1]), (u[1], v[0]), (u[0], v[0])])
def cristales(p, a, h, z, cols, filas, tono=.5, x=0, y=0): cuadro(p, a, h, 'ventana', (p.azar.random(), tono, 1.), (0, max(1, round(cols))), (0, max(1, round(filas))), 1, x, y, z)
def letrero(p, x, y, z, a, h, k, color, vertical=False, giro=0, dos=False, luz=1.0, lig=False):
    """Rótulo japonés de neón; `dos`, con la otra cara también encendida."""
    k %= 8; capa = f'sign{"ov" if vertical else "oh"}{k // 4}'; q = k % 4 / 4; u, v = ((q + .004, q + .246), (0, 1)) if vertical else ((0, 1), (q + .004, q + .246))
    with p.en(x, y, z, giro):
        if not lig: p.caja(0, -.06, -.12, a + .12, h + .12, .22, 'liso', '#1c2028')
        cuadro(p, a, h, capa, color, u, v, 1, 0, 0, .012)
        if dos:
            with p.en(0, 0, -.24, math.pi): cuadro(p, a, h, capa, color, u, v, 1, 0, 0, .012)
        if luz and not lig: p.luz(0, h / 2, .7, color, luz * min(2.6, (a * h) ** .5 * .8), 5 + 1.6 * max(a, h) ** .8)
def pantalla(p, x, y, z, a, h, k, giro=0, lig=False, corta=1.0):
    """Pantalla gigante con el arte de los estandartes: 0 dragón, 1 carpa, 2 zorro, 3 grulla."""
    with p.en(x, y, z, giro):
        if not lig: p.caja(0, -.4, -.5, a + .8, h + .8, .9, 'liso', '#14171e'); p.caja(0, -.62, -.1, a + 1, .2, .5, 'luz', [AMBAR, CIAN, ROSA, '#ff6a4a'][k % 4], 'b')
        cuadro(p, a, h, 'estandarte', (1., 1., 1.), (k % 4 / 4 + .004, k % 4 / 4 + .246), (0, corta), 1, 0, 0, .03)
        if not lig: p.luz(0, 2, 2.5, ['#ffb060', '#58c0ff', '#ff6a6a', '#ff7050'][k % 4], 3.4, 22)
def tira(p, a, b, color, an=.12): p.viga(a, b, an, an, 'luz', color)


def cubierta(p, a, f, H, sem, lig):
    """Lo que hay en una azotea: antepecho, máquinas, depósito y alguna antena."""
    r = np.random.default_rng(sem + 700); p.cara([(-a / 2, H, f / 2), (a / 2, H, f / 2), (a / 2, H, -f / 2), (-a / 2, H, -f / 2)], 'grava', '#7a8090', .9)
    if lig: return
    for s in (-1, 1): p.caja(0, H, s * (f / 2 - .1), a, .7, .2, 'hormigon', '#8a8f9a'); p.caja(s * (a / 2 - .1), H, 0, .2, .7, f - .4, 'hormigon', '#8a8f9a')
    x, z = (r.random() - .5) * a * .4, -f * .18; p.caja(x, H, z, a * .32, 2.5, f * .30, 'hormigon', '#7c8290'); p.caja(x, H + 2.5, z, a * .34, .16, f * .32, 'chapa', '#5c6470')
    for q in range(3): climatizador(p, -a / 2 + 1.2 + q * 1.1, H, f * .25)
    if sem % 2: xx = a * .30 * (1 if sem % 4 == 1 else -1); [p.tubo((xx + i, H, f * .1 + j), (xx + i, H + 1.4, f * .1 + j), .05, 4, 'liso', '#4a4f58') for i in (-.6, .6) for j in (-.6, .6)]; p.cil(xx, H + 1.4, f * .1, .95, .95, 1.7, 10, 'chapa', '#9aa4b0'); p.cil(xx, H + 3.1, f * .1, 1.05, .05, .4, 10, 'chapa', '#66707c', False)
    else: xx = a * .28; p.tubo((xx, H, -f * .3), (xx, H + 6, -f * .3), .05, 4, 'liso', '#5a626c', .02); [p.tubo((xx - .8, H + 3 + q, -f * .3), (xx + .8, H + 3 + q, -f * .3), .025, 3, 'liso', '#5a626c') for q in range(3)]


def planta_baja(p, a, f, z, sem, lig, alto=4.2):
    """Escaparates con arte propio, toldo o marquesina y la luz que echan a la acera."""
    r = np.random.default_rng(sem); n = max(1, round(a / 4.8)); w = a / n; luces = ['#ffa85c', '#6ad8ff', '#ff8a4c', '#ff6ad0']
    for k in range(n):
        x = -a / 2 + w * (k + .5); t = int(r.integers(4)); cuadro(p, w - .22, alto - .1, f'tienda{t}', (1., 1., 1.), (0, 1), (0, 1), 1, x, .06, z + .05)
        if lig: continue
        p.luz(x, 1.6, z + 1.2, luces[t], 2.3, 9); p.caja(x - w / 2, 0, z + .08, .24, alto, .30, 'madera' if t in (0, 2) else 'liso', '#5a4032' if t in (0, 2) else '#343c4a', 'b')
        if t in (0, 2): [(p.cil(x + s * w * .40, 2.1, z + .55, .24, .24, .62, 8, 'luz', '#ff7a3a'), p.cil(x + s * w * .40, 2.7, z + .55, .16, .16, .07, 8, 'liso', TINTA)) for s in (-1, 1)]
        else: p.caja(x, alto - .16, z + .55, w - .1, .10, 1.0, 'liso', '#2a303c'); tira(p, (x - w / 2 + .1, alto - .16, z + 1.06), (x + w / 2 - .1, alto - .16, z + 1.06), [CIAN, ROSA][t // 2], .07)
    if not lig: p.caja(a / 2, 0, z + .08, .24, alto, .30, 'liso', '#343c4a', 'b'); p.caja(0, 0, z + .22, a, .14, .44, 'acera', '#8a8c94')


MUROS = [('azulejo', '#8d95a8'), ('hormigon', '#9a9cab'), ('yeso', '#b8a898'), ('ladrillo', '#a06a58'), ('azulejo', '#6d86a0'), ('yeso', '#8c90b0')]
def paredes(p, a, f, y0, y1, capa, color, ao=(.66, 1)): p.caja(0, y0, 0, a, y1 - y0, f, capa, color, 'ud', ao=ao)


# --- edificios de calle: tienda abajo y dos a nueve plantas con rótulos
def edificio(nombre, a, f, plantas, sem):
    H = 4.2 + (plantas - 1) * PISO
    @doble(nombre)
    def _(p, lig):
        r = np.random.default_rng(sem * 13 + plantas); capa, color = MUROS[sem % 6]; tono = TONOS[(sem * 3 + plantas) % 8]; tono2 = TONOS[(sem * 5 + 2) % 8]; marco = ['#3a4252', '#5a4a40', '#6a7284'][sem % 3]; paredes(p, a, f, 0, H, capa, color); cubierta(p, a, f, H, sem, lig); planta_baja(p, a, f, f / 2, sem, lig)
        estilo = sem % 3; lado = 1 if sem % 2 else -1; franja = 1.5 if plantas > 3 else 0                     # franja: columna de rótulos por planta
        for k in range(1, plantas):
            y = 4.2 + (k - 1) * PISO; an = a - .8 - franja; x = -lado * franja / 2
            if estilo == 0: cristales(p, an, 2.3, f / 2 + .03, an / 1.7, 1, .3 + .5 * r.random(), x, y + .75)
            elif estilo == 1:
                n = max(2, round(an / 2.6)); [cristales(p, an / n - .7, 2.0, f / 2 + .03, 2, 1, r.random(), x - an / 2 + an / n * (q + .5), y + .8) for q in range(n)]
            else: cristales(p, an, 2.7, f / 2 + .03, an / 1.4, 1, .75, x, y + .45)
            if not lig:
                if estilo == 1: p.caja(x, y - .05, f / 2 + .5, an, .14, 1.0, 'hormigon', '#8a8f9c'); p.caja(x, y + .1, f / 2 + .97, an, .85, .07, 'chapa', color); [climatizador(p, x - an / 2 + .7 + q * 2.6, y + .1, f / 2 + .4) for q in range(int(an // 3.2))]
                else: p.caja(x, y + .1, f / 2 + .10, an + .1, .34, .2, 'liso', marco, 'b'); [p.caja(x - an / 2 + an * q / 4, y + .5, f / 2 + .08, .12, 2.7, .16, 'liso', marco, 'bdu') for q in range(5)]
            if franja: letrero(p, lado * (a / 2 - .95), y + .3, f / 2 + .22, 1.35, 2.9, int(r.integers(8)), TONOS[int(r.integers(8))], True, luz=.8, lig=lig)
        for g, d, an in ((math.pi, f / 2, a), (math.pi / 2, a / 2, f), (-math.pi / 2, a / 2, f)):                # las otras tres caras, más sobrias
            with p.en(math.sin(g) * d, 0, math.cos(g) * d, g):
                if plantas > 1: cristales(p, an * .80, H - 6.2, .03, an * .80 / 2.2, plantas - 1, .3, 0, 5.0)
                if not lig: [p.tubo((s * (an / 2 - .4), 0, .1), (s * (an / 2 - .4), H, .1), .07, 5, 'liso', '#6a7280') for s in (-1, 1)]; p.caja(an * .36, 1.0, .1, .8, 1.1, .2, 'oxido', '#7a8a8c')
        if not lig: p.caja(0, 4.05, f / 2 + .16, a + .1, .26, .34, 'liso', marco)
        letrero(p, -lado * .2, 4.25, f / 2 + .36, min(a - 1.6, 5.6), min(a - 1.6, 5.6) / 4.4, int(r.integers(8)), tono, luz=1.5, lig=lig)
        if plantas > 2: h = min(9.5, (plantas - 1) * PISO - .4); letrero(p, lado * (a / 2 - .1), 4.6, f / 2 + 1.05, h / 4.6 + .3, h, int(r.integers(8)), tono2, True, math.pi / 2, True, 1.8, lig)
        if plantas > 3: h = min(12, (plantas - 1) * PISO - 1); letrero(p, -lado * (a / 2 - .1), 5.4, f / 2 + .95, h / 4.8 + .2, h, int(r.integers(8)), TONOS[(sem + plantas * 3) % 8], True, math.pi / 2, True, 1.5, lig)
        for l in (-1, 1):                                                      # las esquinas también anuncian
            with p.en(l * a / 2, 0, 0, l * math.pi / 2):
                if plantas > 4 and (sem + l) % 3 == 0: h = min(13, H - 7); pantalla(p, f * .18, 5, .5, h / 3.6, h, sem + l, 0, lig)
                else: letrero(p, f * .20, 4.4, .35, 4.6, 1.1, int(r.integers(8)), TONOS[int(r.integers(8))], luz=1.2, lig=lig)
                if plantas > 2: letrero(p, -f * .30, 5.6, .9, 1.5, min(6.5, H - 6.5), int(r.integers(8)), TONOS[int(r.integers(8))], True, math.pi / 2, True, 1.2, lig)
        if plantas > 4 and sem % 2: letrero(p, 0, H + 1.4, f / 2 - .8, a * .86, a * .86 / 4.2, int(r.integers(8)), tono, dos=True, luz=1, lig=lig); [None if lig else p.tubo((s * a * .3, H, f / 2 - 1.2), (s * a * .3, H + 1.4 + a * .2, f / 2 - 1.2), .08, 4, 'liso', '#3c4450') for s in (-1, 1)]
        if not lig and plantas > 2: tira(p, (-a / 2, H + .05, f / 2 + .05), (a / 2, H + .05, f / 2 + .05), tono2, .10)
        p.suelo(0, 0, a, f, H); p.choque(0, 0, a, f, 0, H - .2); MEDIDAS[nombre] = (a, f, H)


BAJOS, MEDIOS, ALTOS = [], [], []
for k, (a, n) in enumerate([(9.6, 2), (11, 2), (8, 2), (12, 2), (9.6, 3), (10.5, 3), (8.4, 3), (12.5, 3)]): edificio(f'local_{k + 1}', a, 11, n, k + 1); BAJOS.append(f'local_{k + 1}')
for k, (a, n) in enumerate([(9, 5), (11, 6), (8, 7), (12.5, 5), (10, 8), (14, 6), (9.5, 9), (13, 7)]): edificio(f'neon_{k + 1}', a, 13, n, k + 11); MEDIOS.append(f'neon_{k + 1}')


# --- bloques de diez a dieciocho plantas
def bloque(nombre, a, f, plantas, sem):
    H = 4.2 + (plantas - 1) * 3.4
    @doble(nombre)
    def _(p, lig):
        capa, color = [('hormigon', '#a4a6b6'), ('azulejo', '#8f9db4'), ('yeso', '#bcb0a4'), ('azulejo', '#a89aa8')][sem % 4]; paredes(p, a, f, 0, H, capa, color); cubierta(p, a, f, H, sem, lig); planta_baja(p, a, f, f / 2, sem, lig); tono = TONOS[sem % 8]
        for g, d, an in ((0, f / 2, a), (math.pi, f / 2, a), (math.pi / 2, a / 2, f), (-math.pi / 2, a / 2, f)):
            with p.en(math.sin(g) * d, 0, math.cos(g) * d, g):
                n = max(2, round(an / 4)); w = an / n
                for q in range(n):
                    x = -an / 2 + w * (q + .5); cristales(p, w - 1.0, H - 6.2, .03, 2, plantas - 1, .25 + .5 * (q % 2), x, 5.0)
                    if not lig: p.caja(x - w / 2, 4.2, .18, .5, H - 4.2, .42, capa, color, 'bd', ao=(.75, 1))
                if not lig:
                    p.caja(an / 2, 4.2, .18, .5, H - 4.2, .42, capa, color, 'bd', ao=(.75, 1))
                    for k in range(1, plantas, 1 if sem % 2 else 2): p.caja(0, 4.2 + (k - 1) * 3.4 + .1, .12 + .35 * (sem % 2), an, .28 if sem % 2 == 0 else .9, .22 + .5 * (sem % 2) * 0, 'hormigon', '#8c90a0', 'b')
        letrero(p, 0, 4.4, f / 2 + .5, 7, 1.6, sem, tono, luz=1.6, lig=lig); letrero(p, a / 2 - .2, 6, f / 2 + 1.3, 2.4, 10.6, sem + 3, TONOS[(sem + 4) % 8], True, math.pi / 2, True, 2, lig)
        if sem % 2: letrero(p, 0, H + 1.2, f / 2 - 1, a * .8, a * .19, sem + 1, tono, luz=1, lig=lig)
        else: pantalla(p, 0, H - 13, f / 2 + .7, 3.4, 11.5, sem, 0, lig)
        for s in (-1, 1): tira(p, (s * a / 2, 4.4, f / 2 + .3), (s * a / 2, H, f / 2 + .3), tono, .14)
        p.choque(0, 0, a, f, 0, H); MEDIDAS[nombre] = (a, f, H)
for k, (a, f, n) in enumerate([(18, 15, 10), (22, 16, 12), (16, 16, 14), (24, 17, 9), (20, 17, 17), (26, 18, 13)]): bloque(f'bloque_{k + 1}', a, f, n, k + 1); ALTOS.append(f'bloque_{k + 1}')


# --- rascacielos
def corona(p, a, f, H, modo, tono, lig):
    """El remate, que es lo que se reconoce de lejos."""
    if modo == 'pagoda':
        for k in range(3 if not lig else 2): w = 1 - .24 * k; y = H + k * 6.6; p.caja(0, y, 0, a * w * .8, 5.4, f * w * .8, 'madera', ROJO, 'd'); [cuadro(p, a * w * .7, 3.4, 'luz', '#ffb45a', ao=1, x=0, y=y + 1, z=f * w * .4 + .06)]; p.tejado(0, y + 5.2, 0, a * w * .86, f * w * .86, 3.6 - .4 * k, 2.4, 'cuatro', '#3d5f70', 'teja', .34, ORO, 2 if lig else 3)
        p.cil(0, H + 24, 0, .5, .1, 13, 6, 'liso', ORO); [p.cil(0, H + 25 + q * 1.6, 0, 1.5 - .2 * q, 1.5 - .2 * q, .3, 8, 'liso', ORO) for q in range(5)] if not lig else None
    elif modo == 'aguja':
        for k in range(3): w = .74 - .2 * k; p.caja(0, H + k * 7, 0, a * w, 7, f * w, 'azulejo', '#8fa2be', 'd'); [tira(p, (s * a * w / 2, H + k * 7, f * w / 2), (s * a * w / 2, H + k * 7 + 7, f * w / 2), tono, .3) for s in (-1, 1)]; tira(p, (-a * w / 2, H + k * 7 + 7, f * w / 2), (a * w / 2, H + k * 7 + 7, f * w / 2), tono, .3)
        p.cil(0, H + 21, 0, .9, .12, 34, 6, 'liso', '#c8d0dc'); p.cil(0, H + 54, 0, .5, .5, 1, 6, 'luz', '#ff4040')
    elif modo == 'marco':
        for s in (-1, 1): p.caja(s * a * .44, H, 0, a * .12, 13, f * .8, 'azulejo', '#9aa8c0', 'd')
        p.caja(0, H + 13, 0, a, 4, f * .8, 'azulejo', '#9aa8c0'); tira(p, (-a * .38, H + 13, f * .4), (a * .38, H + 13, f * .4), tono, .5); letrero(p, 0, H + 1.5, f * .3, a * .7, a * .165, 3, tono, luz=0, lig=lig)
    elif modo == 'chaflan':
        p.cara([(-a / 2, H, f / 2), (a / 2, H, f / 2), (a / 2, H + 18, -f / 2), (-a / 2, H + 18, -f / 2)], 'ventana', (.4, .6, 1.), 1, [(0, 6), (12, 6), (12, 0), (0, 0)]); p.cara([(a / 2, H, -f / 2), (-a / 2, H, -f / 2), (-a / 2, H + 18, -f / 2), (a / 2, H + 18, -f / 2)], 'azulejo', '#7d8ca8')
        for s in (-1, 1): q = [(s * a / 2, H, f / 2), (s * a / 2, H, -f / 2), (s * a / 2, H + 18, -f / 2)]; p.cara(q if s > 0 else q[::-1], 'azulejo', '#8a98b4'); tira(p, (s * a / 2, H, f / 2), (s * a / 2, H + 18, -f / 2), tono, .5)
    else:
        for q in range(3): w = 1 - .02 * q; tira(p, (-a * w / 2, H - 1.5 - q * 2.2, f / 2 + .5), (a * w / 2, H - 1.5 - q * 2.2, f / 2 + .5), tono, .45)
        p.cil(0, H, 0, 8, 8, .5, 12, 'hormigon', '#8a90a0'); p.caja(-a * .3, H, -f * .3, 6, 5, 6, 'chapa', '#8c96a8')


def rascacielos(nombre, a, f, H, sem, piel, remate, arte=None):
    @doble(nombre)
    def _(p, lig):
        capa, color = [('azulejo', '#9aa8c4'), ('hormigon', '#a6a8ba'), ('azulejo', '#7f92b4'), ('yeso', '#b4aec0')][sem % 4]; tono = [CIAN, ROSA, AMBAR, LILA, AZUL, '#ff6a4a'][sem % 6]; B = 11.0; paredes(p, a + 5, f + 5, 0, B, 'azulejo', '#8790a4'); p.cara([(-a / 2 - 2.5, B, f / 2 + 2.5), (a / 2 + 2.5, B, f / 2 + 2.5), (a / 2 + 2.5, B, -f / 2 - 2.5), (-a / 2 - 2.5, B, -f / 2 - 2.5)], 'grava', '#7a8296'); paredes(p, a, f, B, H, capa, color, (.8, 1)); p.cara([(-a / 2, H, f / 2), (a / 2, H, f / 2), (a / 2, H, -f / 2), (-a / 2, H, -f / 2)], 'grava', '#7a8296')
        with p.en(0, 0, 0): planta_baja(p, a + 4.6, f, f / 2 + 2.5, sem + 40, lig, 4.8)
        cristales(p, a + 3, 4.6, f / 2 + 2.54, (a + 3) / 2.2, 1, .9, 0, 5.8); tira(p, (-a / 2 - 2.5, B, f / 2 + 2.6), (a / 2 + 2.5, B, f / 2 + 2.6), tono, .22); [letrero(p, (q - 1) * a * .32, 4.95, f / 2 + 2.95, a * .27, a * .062, sem + q * 3, TONOS[(sem + q * 2) % 8], luz=1.3, lig=lig) for q in range(3)]; [letrero(p, l * (a / 2 + 2.4), 5.2, f / 2 + 3.6, 1.7, 7.4, sem + 2 + l, TONOS[(sem + 5 + l) % 8], True, math.pi / 2, True, 1.6, lig) for l in (-1, 1)]
        for g, d, an in ((0, f / 2, a), (math.pi, f / 2, a), (math.pi / 2, a / 2, f), (-math.pi / 2, a / 2, f)):
            with p.en(math.sin(g) * d, 0, math.cos(g) * d, g):
                h = H - B - 3; filas = round(h / 3.9)
                if piel == 'cristal':
                    cristales(p, an - 1.2, h, .04, an / 2.0, filas, .55, 0, B + 1.5); n = 0 if lig else round(an / 4)
                    for q in range(n + 1 if n else 0): p.caja(-an / 2 + an * q / n, B, .22, .30, H - B, .5, 'liso', '#a8b4c8', 'bdu')
                    for q in range(1, int(h // 19) + 1): p.caja(0, B + q * 19, .10, an + .3, .9, .5, 'liso', '#8e9cb4', 'b')
                elif piel == 'pilares':
                    n = max(3, round(an / 5.5)); w = an / n
                    for q in range(n): x = -an / 2 + w * (q + .5); cristales(p, w - 1.7, h, .04, 2, filas, .2 + .6 * (q % 2), x, B + 1.5); None if lig else p.caja(x - w / 2, B, .35, 1.3, H - B + 1.4, .8, capa, color, 'bd')
                    if not lig: p.caja(an / 2, B, .35, 1.3, H - B + 1.4, .8, capa, color, 'bd')
                elif piel == 'bandas':
                    if lig: cristales(p, an - .6, h, .04, an / 2.4, filas, .8, 0, B + 1.5)
                    else:
                        for q in range(filas): y = B + 1.5 + q * 3.9; cristales(p, an - .6, 2.5, .04, an / 2.4, 1, .8, 0, y); p.caja(0, y + 2.5, .24, an + .5, 1.2, .5, 'liso', '#b0b8ca', 'b')
                else:                                                             # celosía en diagonal
                    cristales(p, an - .8, h, .04, an / 2.2, filas, .4, 0, B + 1.5); m = max(2, round(h / 17)); hh = h / m
                    for q in range(m):
                        for s in (-1, 1): p.viga((s * an / 2, B + 1.5 + q * hh, .3), (-s * an / 2, B + 1.5 + (q + 1) * hh, .3), .8 if not lig else 1.0, .4, 'liso', '#b8c2d4')
        for s in (-1, 1): tira(p, (s * a / 2, B, f / 2 + .3), (s * a / 2, H, f / 2 + .3), tono, .24)
        if arte is not None: h = min(H - B - 12, 34); pantalla(p, 0, B + 5, f / 2 + 1.0, h / 3.9, h, arte, 0, lig)
        else: letrero(p, a / 2 - 2.6, B + 3, f / 2 + .8, 4.2, 19, sem, tono, True, 0, False, 2, lig)
        corona(p, a, f, H, remate, tono, lig); p.choque(0, 0, a + 5, f + 5, 0, H); MEDIDAS[nombre] = (a + 5, f + 5, H)
TORRES = []
for k, q in enumerate([(26, 24, 74, 'cristal', 'liso', 0), (30, 26, 96, 'pilares', 'marco', None), (24, 24, 118, 'bandas', 'aguja', None), (32, 26, 84, 'celosia', 'chaflan', 1), (28, 28, 132, 'pilares', 'pagoda', None), (26, 26, 150, 'cristal', 'aguja', None), (34, 28, 66, 'bandas', 'liso', 2), (28, 24, 108, 'cristal', 'chaflan', None), (30, 28, 88, 'pilares', 'pagoda', 3), (24, 22, 124, 'celosia', 'marco', None)]): rascacielos(f'rasca_{k + 1}', *q[:3], k, *q[3:]); TORRES.append(f'rasca_{k + 1}')


@doble('cartel_cruce')
def _(p, lig):                                                          # la esquina del Gran Cruce: cuatro estandartes hacen una sola pantalla de 18 m
    a, f, H = 20., 13., 27.; paredes(p, a, f, 0, H, 'azulejo', '#5c6884'); cubierta(p, a, f, H, 8, lig); planta_baja(p, a, f, f / 2, 61, lig, 4.6); letrero(p, 0, 4.8, f / 2 + .5, 12.5, 2.9, 4, ROSA, luz=2.2, lig=lig)
    p.caja(0, 8.2, f / 2 + .2, 18.8, 17.8, .9, 'liso', '#14171e'); [cuadro(p, 4.4, 17, 'estandarte', (1., 1., 1.), (k / 4 + .004, k / 4 + .246), (0, 1), 1, (q - 1.5) * 4.5, 8.6, f / 2 + .68) for q, k in enumerate((1, 0, 2, 3))]
    for s in (-1, 1): tira(p, (s * 9.5, 8.2, f / 2 + .7), (s * 9.5, 26, f / 2 + .7), CIAN, .2); letrero(p, s * (a / 2 + .1), 5, f / 2 + 1.0, 2.2, 9.6, 6 + s, AMBAR, True, math.pi / 2, True, 1.6, lig)
    tira(p, (-9.5, 26.1, f / 2 + .7), (9.5, 26.1, f / 2 + .7), CIAN, .2); tira(p, (-9.5, 8.1, f / 2 + .7), (9.5, 8.1, f / 2 + .7), ROSA, .2); p.luz(-5, 5, f / 2 + 5, '#ff8a70', 2.4, 17); p.luz(5, 5, f / 2 + 5, '#70c0ff', 2.4, 17)
    for g, d, an in ((math.pi / 2, a / 2, f), (-math.pi / 2, a / 2, f), (math.pi, f / 2, a)):
        with p.en(math.sin(g) * d, 0, math.cos(g) * d, g): cristales(p, an * .84, 19, .03, an * .84 / 2.2, 5, .8, 0, 6)
    p.choque(0, 0, a, f, 0, H); MEDIDAS['cartel_cruce'] = (a, f, H)


# --- la Torre del Dragón: 236 m de celosía bermellón con dos miradores; el origen, en la calle
@doble('torre_dragon', sombra=False)
def _(p, lig):
    H = 208.; w = lambda y: 4 + 34 * (1 - min(1, y / H)) ** 2.1; B = '#ff5a34'; n = 13 if not lig else 8; ys = [H * (1 - (1 - k / n) ** 1.25) for k in range(n + 1)]
    for k in range(n):
        y0, y1 = ys[k], ys[k + 1]; a, b = w(y0), w(y1); g = max(.45, 2.0 * (1 - y0 / H)); c = B if (k // 2) % 2 == 0 else '#fff0dc'
        for sx in (-1, 1):
            for sz in (-1, 1): p.viga((sx * a, y0, sz * a), (sx * b, y1, sz * b), g, g, 'liso', c)
        for q in range(4):
            with p.en(0, 0, 0, q * math.pi / 2):
                p.viga((-b, y1, b), (b, y1, b), g * .6, g * .6, 'liso', c); p.viga((-a, y0, a), (b, y1, b), g * .42, g * .42, 'liso', c); p.viga((a, y0, a), (-b, y1, b), g * .42, g * .42, 'liso', c)
                if y0 < 40 and not lig: ym = (y0 + y1) / 2; m = (a + b) / 2; p.viga((-m, ym, m), (0, y1, b), g * .3, g * .3, 'liso', c); p.viga((m, ym, m), (0, y1, b), g * .3, g * .3, 'liso', c)
    for y, r_, h in ((74, 17, 7), (150, 8.5, 5.5)):                               # miradores: dos salas encendidas bajo un alero
        p.cil(0, y - 2.4, 0, r_ * .72, r_, 2.4, 16, 'liso', '#c03a26'); p.cil(0, y, 0, r_, r_, h, 16, 'ventana', (.7, .6, 1.)); p.cil(0, y + h, 0, r_ + 1.6, r_ * .5, 3.2, 16, 'teja', '#3d5f70'); p.cil(0, y - .3, 0, r_ + .3, r_ + .3, .5, 16, 'luz', AMBAR, False); p.cil(0, y + h - .1, 0, r_ + 1.7, r_ + 1.7, .25, 16, 'luz', '#ff7a4a', False)
    p.cil(0, H, 0, 3.4, 2.2, 5, 10, 'liso', ORO); p.cil(0, H + 5, 0, 1.1, .16, 34, 8, 'liso', '#ffe9d0'); [p.cil(0, H + 9 + q * 4.4, 0, 2.4 - .3 * q, 2.4 - .3 * q, .5, 10, 'luz', '#ffb050') for q in range(5)]; p.cil(0, H + 38, 0, .7, .7, 1.4, 6, 'luz', '#ff3030')
    p.caja(0, 0, 0, 44, 9, 44, 'azulejo', '#9a8c94', 'd'); p.tejado(0, 9, 0, 44, 44, 7, 3, 'cuatro', '#3d5f70', 'teja', .3, ORO, 2)
    for q in range(4):
        with p.en(0, 0, 0, q * math.pi / 2): cristales(p, 40, 6, 22.05, 20, 2, .9, 0, 1.6)
        with p.en(0, 0, 0, q * math.pi / 2 + math.pi / 4): p.caja(0, 0, 54, 9, 7, 9, 'hormigon', '#8e94a4', 'd', bisel=.8)
    p.choque(0, 0, 44, 44, 0, 12); MEDIDAS['torre_dragon'] = (84, 84, H)


# --- el rascacielos de la última batalla; el origen, en la azotea
@pieza('cima', lejos=1)
def _(p):
    R = 25.; n = 8; a = [(k + .5) / n * 2 * math.pi for k in range(n + 1)]; q = lambda t, r_, y: (math.sin(t) * r_, y, math.cos(t) * r_); p.cara([q(t, R, 0) for t in a[:-1]], 'acera', '#9a9cb0')
    for k in range(n):
        s, t = a[k], a[k + 1]; m = (s + t) / 2; an = 2 * R * math.sin(math.pi / n); d = R * math.cos(math.pi / n)
        with p.en(math.sin(m) * d, 0, math.cos(m) * d, m):
            p.caja(0, -2.2, .5, an + .8, 2.5, 1.0, 'liso', '#a83a2a', 'd'); tira(p, (-an / 2, -.3, 1.05), (an / 2, -.3, 1.05), AMBAR, .25); p.caja(0, .3, .5, an + .8, .12, 1.1, 'liso', ORO); p.caja(0, -190, -1.5, an, 188, 1, 'azulejo', '#8290b0', 'du'); cristales(p, an - 2.4, 184, -.95, an / 2.2, 47, .6, 0, -188); [p.caja(x * (an / 2 - .4), -190, -.8, .9, 188, .9, 'liso', '#b4bed2', 'bdu') for x in (-1, 1)]
        if math.cos(a[k]) < .35:                                                  # faroles en alto, solo al fondo y a los lados
            x, _, z = q(a[k], R - .4, 0); p.caja(x, 0, z, 1.1, 5.4, 1.1, 'madera', ROJO, 'd', bisel=.1); p.caja(x, 5.4, z, 2.0, .3, 2.0, 'teja', '#3d5f70'); p.cil(x, 5.7, z, .75, .75, 1.7, 8, 'luz', '#ffa04a'); p.cil(x, 7.4, z, 1.25, .1, .9, 8, 'teja', '#3d5f70'); p.luz(x * .9, 5, z * .9, '#ffa050', 3.5, 16)
    p.suelo(0, 0, 46, 46, 0)


# --- puente de la bahía y autopista: teselas de 12 m que suben de 0 a `alza` hacia +z
ALZAS = {0: '0', .5: '05', 1: '1', 1.5: '15', 2: '2'}
def tesela(nombre, w, alza, valla, puente):
    @doble(nombre)
    def _(p, lig):
        L = 12.; e = .35 if not puente else .05; za, zb = -L / 2 - e, L / 2 + e; f = lambda z: alza * (z / L + .5); c = '#8c93a6'; q = lambda x0, x1, dy, capa, color, ao=1: p.cara([(x0, f(zb) + dy, zb), (x0, f(za) + dy, za), (x1, f(za) + dy, za), (x1, f(zb) + dy, zb)][::-1], capa, color, ao)
        q(-w / 2, w / 2, 0, 'asfalto', '#868c9e'); p.suelo(0, 0, w, L + 2 * e, f(za), f(zb))
        for s in (-1, 1):
            q(*sorted((s * (w / 2 - 1.05), s * (w / 2 - .92))), .012, 'liso', '#e8ecf4')                          # línea del arcén
            y = lambda z: f(z) - 1.3; p.cara([(s * w / 2, y(za), za), (s * w / 2, y(zb), zb), (s * w / 2, f(zb), zb), (s * w / 2, f(za), za)][::1 if s < 0 else -1], 'hormigon', c, .8)
            if valla:
                p.viga((s * (w / 2 - .12), f(za) + .30, za), (s * (w / 2 - .12), f(zb) + .30, zb), .26, .6, 'hormigon', '#a0a6b8'); tira(p, (s * (w / 2 - .27), f(za) + .56, za), (s * (w / 2 - .27), f(zb) + .56, zb), ['#ff9a4a', CIAN][puente], .06)
                if not lig: p.baranda((s * (w / 2 - .12), f(za) + .55, za), (s * (w / 2 - .12), f(zb) + .55, zb), '#aab4c8', .55, 2.4, .03, False); p.luz(s * (w / 2 - .5), .6, 0, ['#ff9a50', '#50d8f0'][puente], 1.5, 6)
                with p.en(s * (w / 2 - .12), 0, 0): p.choque(0, 0, .26, L, f(-L / 2) - .1, f(-L / 2) + 1.05, f(L / 2) - .1)
        q(-.09, .09, .012, 'liso', '#ffd060') if puente else None
        if not puente: p.cara([(-.08, f(1.5) + .012, 1.5), (.08, f(1.5) + .012, 1.5), (.08, f(-2) + .012, -2), (-.08, f(-2) + .012, -2)], 'liso', '#e8ecf4')
        p.cara([(-w / 2, f(za) - 1.3, za), (w / 2, f(za) - 1.3, za), (w / 2, f(zb) - 1.3, zb), (-w / 2, f(zb) - 1.3, zb)], 'chapa', '#5c6478', .6)
        if puente and not lig:
            for s in (-1, 1): p.viga((s * 4.6, f(za) - 5, za), (s * 4.6, f(zb) - 5, zb), .4, .4, 'liso', '#b4c0d6'); p.viga((s * 4.6, f(za) - 5, za), (s * 4.6, f(0) - 1.3, 0), .28, .28, 'liso', '#b4c0d6'); p.viga((s * 4.6, f(0) - 1.3, 0), (s * 4.6, f(zb) - 5, zb), .28, .28, 'liso', '#b4c0d6')
        if puente and valla and alza == 0 and not lig:
            for s in (-1, 1): p.cil(s * (w / 2 + .25), 0, 0, .11, .07, 5.6, 6, 'liso', '#c0cadc'); p.viga((s * (w / 2 + .25), 5.6, 0), (s * (w / 2 - 1.6), 5.9, 0), .10, .10, 'liso', '#c0cadc'); p.caja(s * (w / 2 - 1.7), 5.74, 0, .9, .1, .3, 'luz', '#ffe0b0'); p.luz(s * (w / 2 - 1.8), 4.6, 0, '#ffd09a', 2.6, 11)
for v, n in ALZAS.items():
    for valla in (1, 0): tesela(f'puente_{n}{"" if valla else "x"}', 12., v, valla, 1); tesela(f'pista_{n}{"" if valla else "x"}', 10., v, valla, 0)

@doble('pista_pilar')
def _(p, lig):                                                          # una T de 10 m; se estira en alto
    p.caja(0, 0, 0, 2.2, 8.6, 1.9, 'hormigon', '#969cb0', 'd', bisel=.25, choca=True); p.cara([(-1.1, 6.4, .95), (1.1, 6.4, .95), (4.6, 9.2, .95), (-4.6, 9.2, .95)], 'hormigon', '#969cb0'); p.cara([(1.1, 6.4, -.95), (-1.1, 6.4, -.95), (-4.6, 9.2, -.95), (4.6, 9.2, -.95)], 'hormigon', '#969cb0'); p.caja(0, 9.2, 0, 9.4, .8, 2.0, 'hormigon', '#969cb0')
    for s in (-1, 1): q = [(s * 1.1, 6.4, .95), (s * 1.1, 6.4, -.95), (s * 4.6, 9.2, -.95), (s * 4.6, 9.2, .95)]; p.cara(q if s > 0 else q[::-1], 'hormigon', '#7c8296', .7)

def plaza_alta(nombre, R, color):
    @doble(nombre)
    def _(p, lig):                                                      # disco de combate colgado en el aire
        n = 24; a = [k / n * 2 * math.pi for k in range(n + 1)]; q = lambda t, r_, y: (math.sin(t) * r_, y, math.cos(t) * r_); p.cara([q(t, R, .02) for t in a[:-1]], 'asfalto', '#8a90a4')
        for k in range(n): s, t = a[k], a[k + 1]; p.cara([q(s, R, -1.6), q(t, R, -1.6), q(t, R, .02), q(s, R, .02)], 'liso', '#a8b0c4'); p.cara([q(t, R * .5, -5), q(s, R * .5, -5), q(s, R, -1.6), q(t, R, -1.6)][::-1], 'chapa', '#5c6478', .6); tira(p, q(s, R + .06, -.5), q(t, R + .06, -.5), color, .16)
        for g in range(6): p.suelo(0, 0, 2 * R * math.cos(math.pi / 4 + 0), 2 * R * math.sin(math.pi / 4), .02) if g == 0 else None
        for g in (.2618, .5236, .7854, 1.0472, 1.3090, 0, 1.5708):
            with p.en(0, 0, 0, g): p.suelo(0, 0, 2 * R * math.sin(.30), 2 * R * math.cos(.30), .02)
plaza_alta('plaza_puente', 23.5, CIAN); plaza_alta('plaza_pista', 24.5, AMBAR)

@pieza('valla_luz')
def _(p):                                                               # 3 m de pretil para las plazas altas
    p.caja(0, 0, 0, 3.1, .5, .34, 'hormigon', '#a0a6b8', 'd'); p.choque(0, 0, 3.1, .3, 0, 1.1); p.caja(0, .5, 0, 3.1, .08, .2, 'luz', CIAN); p.baranda((-1.5, .55, 0), (1.5, .55, 0), '#aab4c8', .5, 1.5, .03, False); p.luz(0, .7, .4, CIAN, 1.2, 6)

@doble('puente_torre')
def _(p, lig):                                                          # pilono: 100 m sobre el tablero, 45 por debajo
    c = '#dfe6f2'
    for s in (-1, 1):
        x = lambda y: s * (9.6 - .028 * y); [p.viga((x(a), a, 0), (x(b), b, 0), 3.6, 4.6 if a >= 0 else 6, 'liso', c) for a, b in ((-45, 0), (0, 50), (50, 100))]; p.caja(x(100), 100, 0, 4.6, 3, 6, 'liso', ROJO, bisel=.5); p.cil(x(100), 103, 0, .8, .8, 1.6, 8, 'luz', '#ff4a3a'); tira(p, (x(0) - s * 1.85, 1, 2.4), (x(98) - s * 1.85, 98, 2.4), CIAN, .3); p.choque(s * 9.6, 0, 3.6, 5, -3, 8)
    for y in (22, 58, 90): p.caja(0, y, 0, 2 * (9.6 - .028 * y) - 3, 4.5, 3.4, 'liso', c); p.caja(0, y - .3, 1.75, 2 * (9.6 - .028 * y) - 3, .3, .3, 'luz', AMBAR)
    p.tejado(0, 104, 0, 22, 7, 5, 2.4, 'dos', '#3d5f70', 'teja', .4, ORO, 2); p.caja(0, -48, 0, 34, 6, 18, 'hormigon', '#8c94a8', 'd', bisel=1)
    if not lig: [p.luz(s * 7, 3, 3, '#60e0ff', 3, 14) for s in (-1, 1)]

def cable(nombre, largo, baja, hueco):
    @doble(nombre)
    def _(p, lig):                                                      # z a lo largo, tablero en y = 0, enganches a 98 m
        n = 24 if not lig else 12; y = (lambda t: baja + (98 - baja) * (2 * t - 1) ** 2) if baja else (lambda t: 98 * (1 - t) ** 1.25)
        for s in (-1, 1):
            for k in range(n):
                a, b = k / n, (k + 1) / n; za, zb = largo * (a - .5), largo * (b - .5); p.tubo((s * 6.9, y(a), za), (s * 6.9, y(b), zb), .34, 5, 'liso', '#e8eef8'); z = za
                if 0 < k and not (hueco and hueco[0] < z < hueco[1]): p.tubo((s * 6.9, 0, z), (s * 6.9, y(a), z), .07 if not lig else .12, 3, 'liso', '#c4d0e6')
                if not lig: p.cil(s * 6.9, y(a) + .3, z, .3, .3, .5, 5, 'luz', '#fff0c0')
cable('puente_cable', 400., 17., (-66, -14)); cable('puente_cable_lado', 132., 0, None)


# --- barrio de los faroles
@doble('puerta_farol')
def _(p, lig):                                                          # gran puerta roja; se pasa por el centro, bajo el farol
    for x in (-8.6, -4.6, 4.6, 8.6):
        for z in (-2.4, 2.4): p.cil(x, 0, z, .52, .48, 7.4, 10, 'madera', '#e0402a', choca=True); p.cil(x, 0, z, .78, .7, .5, 10, 'piedra', '#8c8a90')
    for s in (-1, 1): p.caja(s * 6.6, .4, 0, 3.4, 6.0, 3.6, 'madera', '#b02c20', 'd', choca=True); cuadro(p, 2.6, 4.2, 'luz', '#ff9c4c', x=s * 6.6, y=1.4, z=1.84); [p.caja(s * 6.6 - 1.2 + q * .6, 1.3, 1.9, .10, 4.4, .10, 'madera', '#4a1c14', 'du') for q in range(5)]
    p.caja(0, 7.2, 0, 20.6, .9, 6.2, 'madera', '#e0402a'); p.caja(0, 8.1, 0, 21.4, .5, 6.8, 'liso', ORO); [p.caja(-10 + q * 1.25, 8.6, 0, .4, .7, 7.6, 'madera', '#b02c20') for q in range(17)] if not lig else None
    p.tejado(0, 9.6, 0, 20, 6.6, 4.6, 2.2, 'dos', '#40566a', 'teja', .4, ORO, 3 if lig else 4); letrero(p, 0, 7.35, 3.2, 4.6, 1.1, 3, '#ffd27a', luz=0, lig=lig)
    p.cil(0, 3.0, 0, 1.25, 1.62, .7, 16, 'luz', '#ff4a2c', False); p.cil(0, 3.7, 0, 1.62, 1.62, 1.9, 16, 'luz', '#ff5434', False); p.cil(0, 5.6, 0, 1.62, 1.2, .7, 16, 'luz', '#ff4a2c', False); [p.cil(0, y, 0, 1.3, 1.3, .34, 16, 'liso', '#1c1614') for y in (2.75, 6.25)]
    if not lig: [p.cil(0, 3.2 + q * .36, 0, 1.655 - .012 * abs(q - 4) ** 2, 1.655 - .012 * abs(q - 4) ** 2, .035, 16, 'liso', '#8c1c10', False) for q in range(9)]
    with p.en(0, 3.55, 1.66): cuadro(p, 1.5, 2.3, 'signov0', '#241410', (.004, .246), (0, 1), .3)
    p.luz(0, 3, 0, '#ff6038', 5.5, 17); p.luz(-6.6, 3, 3, '#ffa050', 2.6, 9); p.luz(6.6, 3, 3, '#ffa050', 2.6, 9)

@pieza('guirnalda', sombra=False)
def _(p):                                                               # farolillos de acera a acera, 16 m en x
    f = lambda x: 6.6 - 1.2 * (1 - (x / 8) ** 2); X = np.linspace(-8, 8, 13); [p.tubo((a, f(a), 0), (b, f(b), 0), .02, 3, 'liso', '#20242c') for a, b in zip(X, X[1:])]
    for k, x in enumerate(X[1:-1]): p.cil(x, f(x) - .78, 0, .24, .24, .62, 8, 'luz', ['#ff5a34', '#ffc060', '#ff8a44'][k % 3]); p.cil(x, f(x) - .84, 0, .15, .15, .74, 6, 'liso', '#241a16')
    for x in (-5, 0, 5): p.luz(x, 4.4, 0, '#ff9048', 2.0, 9)
    for s in (-1, 1): p.cil(s * 8, 0, 0, .09, .07, 6.7, 6, 'madera', '#6a3a2c')

@pieza('farolon')
def _(p):                                                               # farol de pie de tres metros
    p.caja(0, 0, 0, 1.0, .4, 1.0, 'piedra', '#8c8a90', bisel=.06, choca=True); p.caja(0, .4, 0, .16, 2.6, .16, 'madera', '#5a2c20'); p.caja(0, 3.0, 0, 1.5, .12, .9, 'teja', '#3d5f70'); p.cil(0, 1.55, 0, .46, .46, 1.3, 10, 'luz', '#ff7038'); [p.cil(0, y, 0, .36, .36, .1, 10, 'liso', '#241814') for y in (1.48, 2.84)]; p.luz(0, 2, .3, '#ff8040', 3.0, 11)


# --- tren elevado
@doble('via')
def _(p, lig):                                                          # 24 m en z, tablero a 7,4 m
    p.caja(0, 6.2, 0, 9, 1.2, 24, 'hormigon', '#8a90a4', 'fb'); p.caja(0, 5.4, 0, 5, .8, 24, 'hormigon', '#7c8296', 'fbu')
    for s in (-1, 1): p.caja(s * 4.4, 7.4, 0, .2, 1.1, 24, 'hormigon', '#9aa0b4', 'dfb'); tira(p, (s * 4.52, 7.0, -12), (s * 4.52, 7.0, 12), CIAN, .10); [p.caja(s * 2.1 + q, 7.4, 0, .08, .16, 24, 'liso', '#aab0bc', 'fbd') for q in (-.72, .72)] if not lig else None; p.cara([(s * 2.1 - 1.3, 7.42, 12), (s * 2.1 + 1.3, 7.42, 12), (s * 2.1 + 1.3, 7.42, -12), (s * 2.1 - 1.3, 7.42, -12)], 'grava', '#767c8c')
    if not lig:
        for s in (-1, 1): p.cil(s * 4.4, 8.5, 0, .1, .08, 5.4, 6, 'liso', '#707a8c')
        p.viga((-4.4, 13.4, 0), (4.4, 13.4, 0), .14, .14, 'liso', '#707a8c'); [p.tubo((s * 2.1, 12.6, -12), (s * 2.1, 12.6, 12), .025, 3, 'liso', '#20242c') for s in (-1, 1)]
@doble('via_pilar')
def _(p, lig):
    for s in (-1, 1): p.caja(s * 3.2, 0, 0, 1.3, 5.6, 1.5, 'hormigon', '#8a90a4', 'd', bisel=.15, choca=True)
    p.caja(0, 4.6, 0, 8, 1.0, 1.6, 'hormigon', '#8a90a4')
@pieza('tren')
def _(p):                                                               # un coche de 19 m; se mueve en la escena
    p.caja(0, .5, 0, 2.9, 2.9, 18.6, 'liso', '#e6ebf4', bisel=.3); p.caja(0, .2, 0, 2.5, .4, 17, 'liso', '#3a4250')
    for s in (-1, 1):
        with p.en(s * 1.46, 0, 0, s * math.pi / 2): cuadro(p, 17, 1.05, 'luz', '#fff2d4', y=1.7, z=.01); p.caja(0, 1.0, 0, 18, .34, .04, 'luz', ROJO); [p.caja(-7.5 + q * 3, .7, .01, .14, 2.3, .06, 'liso', '#c4ccda') for q in range(6)]
    for s in (-1, 1):
        with p.en(0, 0, s * 9.31, 0 if s > 0 else math.pi): cuadro(p, 2.2, 1.1, 'liso', '#182030', y=1.8, z=.01); [p.caja(q * .95, 1.0, 0, .4, .22, .06, 'luz', '#fff4e0') for q in (-1, 1)]
@doble('estacion')
def _(p, lig):                                                          # 48 m de andenes cubiertos sobre la vía
    for s in (-1, 1):
        p.caja(s * 6.6, 6.6, 0, 4.2, 1.6, 48, 'hormigon', '#949ab0'); p.caja(s * 6.6, 12.2, 0, 5.6, .3, 48, 'chapa', '#6c7a94'); tira(p, (s * 5.0, 12.1, -24), (s * 5.0, 12.1, 24), CREMA, .2); [p.cil(s * 7.4, 8.2, z, .16, .16, 4, 6, 'liso', '#8c98b0') for z in range(-20, 21, 10)]
        with p.en(s * 8.72, 0, 0, s * math.pi / 2): cristales(p, 46, 2.6, 0, 23, 1, .9, 0, 8.6); letrero(p, 0, 12.6, .2, 14, 3.3, 3, CIAN, luz=2.5, lig=lig); [p.caja(x, 0, -2, 1.2, 6.6, 1.2, 'hormigon', '#8a90a4', 'd', choca=True) for x in (-22, 22)]


# --- calle
@pieza('luminaria')
def _(p):
    p.cil(0, 0, 0, .22, .17, .6, 8, 'liso', '#3a4252', choca=True); p.cil(0, .6, 0, .09, .07, 6.0, 8, 'liso', '#4a5468'); p.viga((0, 6.6, 0), (0, 6.9, 1.8), .10, .10, 'liso', '#4a5468'); p.caja(0, 6.78, 1.9, .30, .12, 1.1, 'liso', '#4a5468'); p.cara([(-.13, 6.77, 1.4), (.13, 6.77, 1.4), (.13, 6.77, 2.4), (-.13, 6.77, 2.4)], 'luz', '#dcecff'); p.luz(0, 5.4, 1.9, '#c8d4ff', 1.35, 11)
    for s in (-1, 1): cuadro(p, .8, 2.4, 'estandarte', (1., 1., 1.), (.504, .746), (0, 1), .4, s * .55, 3.4, .0); 
    with p.en(0, 0, 0, math.pi): [cuadro(p, .8, 2.4, 'estandarte', (1., 1., 1.), (.004, .246), (0, 1), .4, s * .55, 3.4, .01) for s in (-1, 1)]
@pieza('foco_alto')
def _(p):                                                               # mástil de catorce metros con cuatro proyectores, para los grandes cruces
    p.cil(0, 0, 0, .34, .26, 1.2, 10, 'liso', '#3a4252', choca=True); p.cil(0, 1.2, 0, .18, .12, 13, 8, 'liso', '#56607a'); p.viga((-1.5, 14.0, 0), (1.5, 14.0, 0), .16, .16, 'liso', '#56607a')
    for x in (-1.2, -.4, .4, 1.2): p.caja(x, 13.7, .25, .6, .6, .4, 'liso', '#2c3444'); cuadro(p, .5, .5, 'luz', '#fff2dc', x=x, y=13.75, z=.46)
    p.luz(0, 9, 8, '#d8c8ff', 1.1, 24); [cuadro(p, 1.5, 5.4, 'estandarte', (1., 1., 1.), (k / 4 + .004, k / 4 + .246), (0, 1), .6, 1.05 * s, 5.2, .02) for s, k in ((-1, 1), (1, 0))]
@doble('arco_neon')
def _(p, lig):                                                          # la entrada del barrio eléctrico: arco de rótulos sobre la calzada
    for s in (-1, 1): p.caja(s * 9.4, 0, 0, 1.5, 8.2, 1.5, 'liso', '#a82a30', 'd', bisel=.12, choca=True); letrero(p, s * 9.4, .9, .80, 1.2, 6.2, 3 if s < 0 else 5, [ROSA, CIAN][s > 0], True, luz=1.6, lig=lig); [tira(p, (s * 9.4 + q * .78, .4, .78), (s * 9.4 + q * .78, 8.2, .78), AMBAR, .10) for q in (-1, 1)]
    n = 14; y = lambda t: 8.4 + 2.6 * math.sin(math.pi * t); P = [(-10.2 + 20.4 * k / n, y(k / n)) for k in range(n + 1)]
    for (a, b), (c, d) in zip(P, P[1:]): p.cara([(a, b - .4, .55), (c, d - .4, .55), (c, d + 1.4, .55), (a, b + 1.4, .55)], 'liso', '#c02c38'); p.cara([(c, d - .4, -.55), (a, b - .4, -.55), (a, b + 1.4, -.55), (c, d + 1.4, -.55)], 'liso', '#c02c38'); p.cara([(a, b + 1.4, .55), (c, d + 1.4, .55), (c, d + 1.4, -.55), (a, b + 1.4, -.55)], 'liso', '#8c1c28'); p.cara([(a, b - .4, -.55), (c, d - .4, -.55), (c, d - .4, .55), (a, b - .4, .55)], 'liso', '#5a141c'); [tira(p, (a, b + q, .60), (c, d + q, .60), t, .13) for q, t in ((-.32, AMBAR), (1.32, CIAN))]; [tira(p, (a, b + q, -.60), (c, d + q, -.60), t, .13) for q, t in ((-.32, AMBAR), (1.32, CIAN))]
    letrero(p, 0, 9.3, .95, 9.6, 2.3, 0, ROSA, dos=True, luz=2.6, lig=lig); [p.cil(x, y((x + 10.2) / 20.4) + 1.4, 0, .5, .05, 1.0, 6, 'luz', AMBAR) for x in (-6.5, 0, 6.5)]; p.luz(-6, 5, 1.5, ROSA, 2.4, 13); p.luz(6, 5, 1.5, CIAN, 2.4, 13)
@pieza('semaforo')
def _(p):
    p.cil(0, 0, 0, .13, .10, 5.6, 8, 'liso', '#5a6478', choca=True); p.viga((0, 5.5, 0), (0, 5.7, 4.2), .10, .10, 'liso', '#5a6478')
    with p.en(0, 5.3, 3.6, -math.pi / 2): p.caja(0, 0, 0, 1.5, .5, .2, 'liso', '#2c3444'); [p.cil(-.45 + q * .45, .25, .12, .15, .15, .02, 8, 'luz', c) for q, c in enumerate(('#38f0a0', '#5a4a20', '#5a2020'))]
    p.caja(.2, 2.3, 0, .3, .8, .3, 'liso', '#2c3444'); p.luz(0, 5, 3.6, '#40f0a8', 1.0, 6)
@pieza('cebra', sombra=False)
def _(p): [p.cara([(x - .25, .025, 2), (x + .25, .025, 2), (x + .25, .025, -2), (x - .25, .025, -2)], 'liso', '#e6ebf6') for x in np.arange(-5.5, 5.6, 1.0)]
@pieza('trazos', sombra=False)
def _(p): [p.cara([(-.08, .02, z + 1.2), (.08, .02, z + 1.2), (.08, .02, z - 1.2), (-.08, .02, z - 1.2)], 'liso', '#dfe5f2') for z in (-9, -3, 3, 9)]
@pieza('flecha', sombra=False)
def _(p): p.cara([(-.12, .02, 2), (.12, .02, 2), (.12, .02, -.6), (-.12, .02, -.6)], 'liso', '#dfe5f2'); p.cara([(-.5, .02, -.6), (.5, .02, -.6), (0, .02, -2)], 'liso', '#dfe5f2')
@pieza('metro')
def _(p):
    for s in (-1, 1): p.caja(s * 1.7, 0, 0, .25, 1.1, 5, 'azulejo', '#8a94b0', 'd', choca=True); p.cil(s * 1.7, 1.1, -2.2, .06, .06, 2, 6, 'liso', '#5a6478'); p.cil(s * 1.7, 1.1, 2.2, .06, .06, 2, 6, 'liso', '#5a6478')
    p.caja(0, 0, -2.4, 3.4, 1.1, .25, 'azulejo', '#8a94b0', 'd', choca=True); p.cara([(-1.55, .03, 2.4), (1.55, .03, 2.4), (1.55, .03, -2.2), (-1.55, .03, -2.2)], 'luz', '#7a98c0'); [p.caja(0, .04, 2 - q * .55, 3.0, .03, .28, 'liso', '#38435a') for q in range(8)]; p.caja(0, 3.1, 0, 4.2, .16, 5.6, 'chapa', '#4a6a9a'); letrero(p, 0, 3.26, 2.6, 3.2, .8, 3, CIAN, luz=1.6); p.choque(0, 0, 3.2, 4.6, 0, 1.2)

def coche(nombre, color, tipo):
    @doble(nombre)
    def _(p, lig):                                                      # perfil de costado extruido, más estrecho arriba; morro en +z
        L, W = dict(taxi=(4.5, 1.72), furgo=(3.5, 1.5), turismo=(4.6, 1.8), bala=(4.4, 1.86))[tipo]; h = dict(taxi=(.92, 1.5), furgo=(1.0, 1.86), turismo=(.88, 1.42), bala=(.74, 1.18))[tipo]; q = dict(taxi=(-.30, .16, -.20, .06), furgo=(-.49, .30, -.46, .16), turismo=(-.34, .18, -.22, .04), bala=(-.40, .20, -.18, .02))[tipo]; y0 = .28
        bajo = [(-.5, y0), (.5, y0), (.5, y0 + .30), (.485, h[0] - .16), (q[1] + .02, h[0]), (q[0], h[0]), (-.49, h[0] - .06)]; P = [(z * L, y) for z, y in bajo]; w = lambda y: W / 2 * (1 - .10 * max(0, (y - .5)))
        for s in (-1, 1): c = [(s * w(y), y, z) for z, y in P]; p.cara(c if s < 0 else c[::-1], 'liso', color, .95)
        for (z0, a), (z1, b) in zip(P, P[1:] + P[:1]): p.cara([(-w(a), a, z0), (w(a), a, z0), (w(b), b, z1), (-w(b), b, z1)], 'liso', color if a > y0 + .1 or b > y0 + .1 else '#20242c', 1)
        T = [(q[0] * L, h[0]), (q[1] * L, h[0]), (q[3] * L, h[1]), (q[2] * L, h[1])]; g = W / 2 * .92; t = W / 2 * .74; x = (g, g, t, t)
        for s in (-1, 1): c = [(s * x[k], T[k][1], T[k][0]) for k in range(4)]; p.cara(c if s < 0 else c[::-1], 'liso', '#1a2436'); c = [(s * (x[k] + .005) * 1.002, T[k][1], T[k][0]) for k in range(4)]
        for i, j, c in ((1, 2, '#283850'), (3, 0, '#283850'), (2, 3, color)): p.cara([(-x[i], T[i][1], T[i][0]), (x[i], T[i][1], T[i][0]), (x[j], T[j][1], T[j][0]), (-x[j], T[j][1], T[j][0])], 'liso', c)
        for sx in (-1, 1):
            for z in (-.31, .31): 
                with p.en(sx * (W / 2 - .01), .32, z * L, 0, math.pi / 2): p.cil(0, -.11, 0, .32, .32, .22, 10 if not lig else 6, 'liso', '#16191f'); p.cil(0, -.13, 0, .19, .19, .26, 8, 'liso', '#aab2c0') if not lig else None
            p.caja(sx * W * .36, .62, L / 2 - .02, .36, .14, .06, 'luz', '#fff2d8'); p.caja(sx * W * .37, .66, -L / 2 + .02, .30, .13, .06, 'luz', '#ff2a2a')
        if tipo == 'taxi': p.caja(0, h[1], -.3, .5, .16, .2, 'luz', '#ffe08a')
        p.choque(0, 0, W, L, 0, 1.3)
for k, (c, t) in enumerate([('#f0b020', 'taxi'), ('#e4e8f0', 'furgo'), ('#2c5aa8', 'turismo'), ('#c42c34', 'bala'), ('#30363f', 'taxi'), ('#6ab0a0', 'furgo'), ('#8a50c0', 'bala')]): coche(f'coche_{k + 1}', c, t)

@pieza('bicis')
def _(p):
    for q in range(4):
        with p.en(-1.05 + q * .7, 0, 0, .12 * (q % 2)):
            c = ['#c83a3a', '#3a78c8', '#e0e4ea', '#48a070'][q]
            for z in (-.52, .52): 
                with p.en(0, .34, z, 0, math.pi / 2): p.cil(0, -.02, 0, .34, .34, .04, 12, 'liso', '#1c2028', False); p.cil(0, -.03, 0, .06, .06, .06, 6, 'liso', '#a0a8b4')
            [p.tubo(a, b, .022, 4, 'liso', c) for a, b in (((0, .34, -.52), (0, .72, -.15)), ((0, .34, -.52), (0, .32, 0)), ((0, .32, 0), (0, .72, -.15)), ((0, .32, 0), (0, .80, .38)), ((0, .70, -.15), (0, .80, .38)), ((0, .34, .52), (0, 1.0, .34)))]; p.caja(0, .84, -.18, .14, .05, .25, 'liso', '#1c2028'); p.tubo((-.24, 1.0, .32), (.24, 1.0, .32), .018, 4, 'liso', '#30343c')
    p.choque(0, 0, 2.6, 1.5, 0, .9)


# --- bahía
@doble('noria', sombra=False)
def _(p, lig):                                                          # 96 m, mirando a +z
    R, y = 44., 52.; n = 32 if not lig else 16
    for z in (-2.2, 2.2):
        for k in range(n):
            a, b = k / n * 6.2832, (k + 1) / n * 6.2832; q = lambda t, r_: (math.sin(t) * r_, y + math.cos(t) * r_, z); p.viga(q(a, R), q(b, R), .5, .5, 'luz' if z > 0 else 'liso', [CIAN, ROSA, LILA, AZUL][k * 4 // n]); p.viga(q(a, R * .84), q(b, R * .84), .3, .3, 'liso', '#dfe6f2')
            if k % 2 == 0: p.tubo((0, y, z), q(a, R), .16, 4, 'luz' if k % 4 == 0 and z > 0 else 'liso', '#a0c8ff')
    for k in range(16): a = k / 16 * 6.2832; p.caja(math.sin(a) * (R + 1.5), y + math.cos(a) * (R + 1.5) - 3.2, 0, 2.6, 2.8, 2.6, 'luz' if k % 2 else 'liso', [ROSA, CIAN, AMBAR, LILA][k % 4], bisel=.4)
    for s in (-1, 1):
        for z in (-5, 5): p.viga((s * 20, 0, z), (0, y, z * .5), 1.4, 1.4, 'liso', '#e8eef8')
    p.cil(0, y, -3, 2.6, 2.6, .1, 8); p.caja(0, 0, 0, 52, 5, 16, 'azulejo', '#8f9ab4', 'd', choca=True); cristales(p, 48, 3, 8.05, 24, 1, .9, 0, 1); letrero(p, 0, 5.2, 7.4, 17, 4, 4, ROSA, luz=2, lig=lig)
@doble('yakata')
def _(p, lig):                                                          # barca de farolillos, 16 m en z
    n = 8; w = lambda t: 2.3 * (1 - abs(2 * t - 1) ** 3 * .75); y = lambda t: .9 + 1.0 * abs(2 * t - 1) ** 3
    for k in range(n):
        a, b = k / n, (k + 1) / n; za, zb = 16 * (a - .5), 16 * (b - .5)
        for s in (-1, 1): q = [(s * w(a) * .6, -.3, za), (s * w(b) * .6, -.3, zb), (s * w(b), y(b), zb), (s * w(a), y(a), za)]; p.cara(q if s < 0 else q[::-1], 'madera', '#7a4430')
        p.cara([(-w(a), y(a) - .25, za), (-w(b), y(b) - .25, zb), (w(b), y(b) - .25, zb), (w(a), y(a) - .25, za)], 'madera', '#9a6a48')
    p.caja(0, .8, 0, 3.4, 1.9, 10, 'luz', '#ffb060', 'd'); [p.caja(s * 1.72, .8, -5 + q * 1.25, .08, 1.9, .12, 'madera', '#4a2a1e') for q in range(9) for s in (-1, 1)] if not lig else None; p.tejado(0, 2.8, 0, 3.6, 10.4, 1.1, .5, 'cuatro', '#40566a', 'teja', .3, '#2b3036', 2)
    for s in (-1, 1):
        for q in range(8): p.cil(s * 2.15, 2.0, -4.6 + q * 1.3, .2, .2, .5, 6, 'luz', '#ff5a34')
@doble('contenedores')
def _(p, lig):
    r = np.random.default_rng(5); C = ['#c8442c', '#2c6a9a', '#e0a030', '#4a8a6a', '#d0d4dc', '#7a4a90']
    for i in range(3):
        for j in range(int(2 + r.integers(3))): p.caja((i - 1) * 3.0, j * 2.6, 0, 2.5, 2.5, 12, 'chapa', C[int(r.integers(6))])
    p.choque(0, 0, 9, 12, 0, 7)
@doble('zepelin', sombra=False)
def _(p, lig):                                                          # dirigible con pantallas; 60 m en z
    n, m = 16, 14; r_ = lambda t: 8.2 * max(0, 1 - (2 * t - 1) ** 2) ** .56; q = lambda t, a: (math.sin(a) * r_(t), math.cos(a) * r_(t), 60 * (t - .5))
    for k in range(n):
        for j in range(m): a, b = j / m * 6.2832, (j + 1) / m * 6.2832; t0, t1 = k / n, (k + 1) / n; nn = lambda a_: (math.sin(a_), math.cos(a_), 0); p.cara([q(t1, a), q(t1, b), q(t0, b), q(t0, a)], 'liso', '#e8ddd0' if (j // 2) % 2 else ROJO, 1, None, [nn(a), nn(b), nn(b), nn(a)])
    for s in (-1, 1):
        with p.en(s * 8.35, -2, 2, s * math.pi / 2): cuadro(p, 26, 6.2, 'signoh1', AMBAR, (0, 1), (.004, .246))
    p.caja(0, -10.4, 4, 3.6, 2.6, 13, 'liso', '#7a4a34', bisel=.5); p.caja(0, -9.6, 4, 3.7, .9, 12, 'luz', '#ffd090')
    for g in range(4):
        with p.en(0, 0, 0, 0, g * math.pi / 2): p.caja(0, 3, -25, .4, 8, 8, 'liso', ROJO)
@pieza('nudo_viento')
def _(p):                                                               # rejilla de donde sube la corriente a la azotea
    p.cil(0, 0, 0, 2.6, 2.4, .14, 16, 'chapa', '#6c7690'); [p.caja(0, .14, -2 + q * .5, 4.2 * math.sqrt(max(.05, 1 - ((q - 4) / 4.6) ** 2)), .05, .16, 'luz', CIAN) for q in range(9)]; p.luz(0, .6, 0, CIAN, 3.5, 10)
