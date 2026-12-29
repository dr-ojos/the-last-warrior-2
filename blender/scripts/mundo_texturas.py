"""Texturas propias del kit del mundo: dieciséis capas de 512 px que casan por los bordes. Todo sale de numpy.
Cada capa se guarda en gris medio .5 con su variación; el color lo pone el vértice (textura × color × 2).
`color`: RGB y rugosidad. `relieve`: normal XY, oclusión y altura."""
import numpy as np
from mundo_base import png, suave, mezcla

T = 512
V, U = np.meshgrid((np.arange(T) + .5) / T, (np.arange(T) + .5) / T, indexing='ij')
#        nombre      metros por baldosa
CAPAS = [('liso', 3.0), ('madera', 2.0), ('teja', 2.4), ('hormigon', 4.0), ('yeso', 4.0), ('azulejo', 1.6), ('chapa', 2.4), ('oxido', 3.0),
         ('sillar', 4.2), ('piedra', 3.0), ('ventana', 1.0), ('luz', 1.0), ('rotulo', 1.0), ('grava', 2.4), ('paja', 2.0), ('ladrillo', 2.0)]


def nudo(n, semilla, m=None, u=U, v=V):
    m = m or n; g = np.random.default_rng(semilla).random((m, n)); x, y = u * n, v * m
    i, j = np.floor(x).astype(int), np.floor(y).astype(int); a, b = x - i, y - j; a = a * a * (3 - 2 * a); b = b * b * (3 - 2 * b)
    i0, j0, i1, j1 = i % n, j % m, (i + 1) % n, (j + 1) % m
    return (g[j0, i0] * (1 - a) + g[j0, i1] * a) * (1 - b) + (g[j1, i0] * (1 - a) + g[j1, i1] * a) * b


def niebla(n, semilla, octavas=5, m=None, cae=.5, **k):
    t = 0; f = 1; s = 0; m = m or n
    for o in range(octavas): t = t + nudo(n << o, semilla + o, m << o, **k) * f; s += f; f *= cae
    return t / s


def celdas(n, semilla, m=None, aparta=.8, u=U, v=V):
    """Voronoi que casa: distancia a la junta (0 en la junta) e identidad de cada celda."""
    m = m or n; r = np.random.default_rng(semilla); p = r.random((m, n, 2)) * aparta + (1 - aparta) / 2; ids = r.random((m, n))
    x, y = u * n, v * m; i, j = np.floor(x).astype(int), np.floor(y).astype(int)
    d1 = np.full(U.shape, 9.); d2 = d1.copy(); c = np.zeros(U.shape)
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            ii, jj = i + a, j + b; q = p[jj % m, ii % n]; d = np.hypot(ii + q[..., 0] - x, jj + q[..., 1] - y)
            cerca = d < d1; d2 = np.where(cerca, d1, np.minimum(d2, d)); c = np.where(cerca, ids[jj % m, ii % n], c); d1 = np.where(cerca, d, d1)
    return d2 - d1, c


def filas(n, m, semilla, traba=.5, junta=.03, ancho=1.0):
    """Aparejo de n × m piezas a hiladas trabadas: distancia a la junta e identidad."""
    j = np.floor(V * m).astype(int); x = U * n + (j % 2) * traba; i = np.floor(x).astype(int) % n; r = np.random.default_rng(semilla).random((m, n))
    a, b = x - np.floor(x), V * m - j; d = np.minimum(np.minimum(a, 1 - a) * T / n, np.minimum(b, 1 - b) * T / m)
    return d, r[j, i], a, b


def capa(nombre):
    f = niebla(6, 1, 6); g = niebla(48, 2, 3); m = niebla(3, 7, 4)
    chorro = niebla(28, 11, 4, m=2)                                     # manchas de agua que escurren
    rug = .85 + 0 * U; tono = np.zeros((T, T, 3)); alt = 0 * U; ao = 1 + 0 * U
    if nombre == 'liso': c = .47 + .05 * f + .02 * g; alt = g * .1; rug = .6 + .2 * f
    elif nombre == 'madera':
        n = 10; x = U * n; i = np.floor(x).astype(int); r = np.random.default_rng(5).random(n)[i % n]; a = np.minimum(x - i, 1 - (x - i))
        veta = niebla(40, 21, 4, m=3, v=(V + r * 7) % 1); junta = suave(.02, .07, a)
        c = (.36 + .13 * r + .26 * (veta - .5) + .10 * f) * (.35 + .65 * junta); alt = junta * .8 + veta * .35; ao = .5 + .5 * junta
        tono[..., 0] = .03 * r; tono[..., 2] = -.02 * r; rug = .78 + .15 * veta
    elif nombre == 'teja':
        n, k = 9, 9; x = U * n; a = x - np.floor(x); y = V * k; b = y - np.floor(y); r = np.random.default_rng(6).random((k, n))[np.floor(y).astype(int) % k, np.floor(x).astype(int) % n]
        lomo = np.where(a < .42, np.sin(a / .42 * np.pi) * 1.0, -.55 * np.sin((a - .42) / .58 * np.pi)); solape = 1 - b
        alt = lomo * 1.5 + solape * .9; sombra = suave(0, .16, b) * .5 + .5; ao = sombra * (.62 + .38 * suave(-.5, .3, lomo))
        c = (.40 + .14 * (r - .5) + .10 * lomo + .12 * (f - .5)) * (.6 + .4 * sombra); musgo = suave(.60, .72, m + .12 * g); c = c * (1 - .3 * musgo); tono[..., 1] = musgo * .05; tono[..., 0] = musgo * .01; rug = .42 + .35 * f + .2 * musgo
    elif nombre == 'hormigon':
        x, y = U * 2, V * 2; j = np.minimum(np.abs(x - np.round(x)), np.abs(y - np.round(y))); junta = suave(.004, .014, j); poro = suave(.70, .80, niebla(90, 31, 2))
        mancha = suave(.46, .78, chorro) * (.35 + .65 * suave(0, .5, 1 - (V * 2 % 1)))
        c = (.50 + .13 * (f - .5) - .15 * mancha - .10 * poro + .04 * g) * (.72 + .28 * junta); alt = junta * .5 - poro * .5 + f * .4; rug = .82 - .2 * mancha; tono[..., 0] = mancha * .012
    elif nombre == 'yeso':
        gr = suave(.02, .0, np.abs(niebla(5, 41, 5) - .5)) * suave(.5, .7, m); mancha = suave(.5, .85, chorro)
        c = .52 + .08 * (f - .5) - .11 * mancha + .03 * g - .16 * gr; alt = f * .5 + g * .2 - gr * .8; tono[..., 0] = .02 * mancha; tono[..., 2] = -.015 * mancha
    elif nombre == 'azulejo':
        d, r, a, b = filas(12, 24, 51, .5); j = suave(.6, 2.2, d); c = (.49 + .10 * (r - .5) + .05 * (f - .5)) * (.55 + .45 * j) - .08 * suave(.55, .8, chorro); alt = j * .8; ao = .6 + .4 * j; rug = mezcla(.9, .24 + .2 * f, j)
    elif nombre == 'chapa':
        x = U * 16; a = x - np.floor(x); onda = .5 + .5 * np.cos(a * 2 * np.pi); ox = suave(.56, .74, m * .5 + chorro * .5); panel = np.abs(V * 2 - np.round(V * 2)); junta = suave(.006, .016, panel)
        c = (.46 + .10 * onda + .10 * (f - .5)) * (.6 + .4 * junta) * (1 - .35 * ox); alt = onda * 1.4 + junta * .5; ao = .62 + .38 * onda; tono[..., 0] = .13 * ox; tono[..., 1] = .02 * ox; tono[..., 2] = -.05 * ox; rug = .38 + .45 * ox + .1 * f
    elif nombre == 'oxido':
        x, y = U * 3, V * 2; j = np.minimum(np.abs(x - np.round(x)), np.abs(y - np.round(y)) * 1.5); junta = suave(.008, .02, j); fx, fy = np.abs((U * 24) % 1 - .5), np.abs((V * 16) % 1 - .5)
        cerca = (j < .055) & (j > .025); remache = np.where(cerca, suave(.34, .16, np.hypot(fx, fy)), 0); ox = suave(.42, .68, niebla(7, 61, 6)); 
        c = (.46 + .14 * (f - .5)) * (.6 + .4 * junta) * (1 - .32 * ox) + remache * .08; alt = junta + remache * 1.2 + ox * g * .5; tono[..., 0] = .20 * ox; tono[..., 1] = .045 * ox; tono[..., 2] = -.05 * ox; rug = .45 + .4 * ox
    elif nombre == 'sillar':
        uu = (U + (niebla(5, 71, 3) - .5) * .06) % 1; vv = (V + (niebla(5, 73, 3) - .5) * .06) % 1; d, r = celdas(6, 72, 8, .72, uu, vv); d2, r2 = celdas(26, 75, 30, .8); hueco = suave(.03, .13, d)
        c = (.44 + .22 * (r - .5) + .24 * (f - .5) + .07 * (g - .5)) * (.24 + .76 * hueco); alt = np.minimum(d, .34) * 7 * (.8 + .4 * r) + f * 1.3 + g * .4; ao = .28 + .72 * suave(0, .22, d); musgo = suave(.52, .68, m + .10 * g) ; tono[..., 1] = musgo * .055; tono[..., 0] = .012 * musgo; tono[..., 2] = -.03 * musgo; c = c * (1 - .22 * musgo)
    elif nombre == 'piedra':
        d, r, a, b = filas(4, 6, 81, .5); d = d + (niebla(24, 82, 3) - .5) * 7; j = suave(.5, 6, d); mella = suave(.66, .74, niebla(14, 83, 4))
        c = (.48 + .15 * (r - .5) + .20 * (f - .5) + .06 * (g - .5) - .1 * mella) * (.38 + .62 * j); alt = j * 1.5 + f * .9 - mella * .8; ao = .4 + .6 * j; musgo = suave(.55, .7, m); tono[..., 1] = .04 * musgo; tono[..., 2] = -.02 * musgo
    elif nombre == 'ventana':
        # una ventana por baldosa: marco, dos hojas y cortina
        mx, my = np.minimum(U, 1 - U), np.minimum(V, 1 - V); marco = np.minimum(mx, my) < .055; medio = np.abs(U - .5) < .022; trav = np.abs(V - .28) < .014
        c = np.where(marco | medio | trav, .34, .5); cort = .5 + .5 * np.sin(U * 90 + np.sin(V * 9)); luz = mezcla(1, .62 + .2 * cort, (np.abs(U - .5) > .30) * 1.)
        c = np.where(marco | medio | trav, .30, .56 * luz * (.72 + .4 * (1 - V))); alt = (marco | medio | trav) * 1.0; rug = np.where(marco | medio | trav, .7, .08); ao = np.where(marco | medio | trav, 0., 1.)   # la oclusión guarda aquí la máscara del cristal
    elif nombre == 'luz': c = .5 + 0 * U; rug = .4 + 0 * U
    elif nombre == 'rotulo': return rotulos()
    elif nombre == 'grava': d, r = celdas(34, 91, None, .9); c = (.42 + .26 * (r - .5) + .16 * (f - .5)) * (.45 + .55 * suave(0, .2, d)); alt = np.minimum(d, .5) * 2.2; ao = .5 + .5 * suave(0, .25, d)
    elif nombre == 'paja':
        h = niebla(90, 95, 3, m=5); y = V * 5; b = y - np.floor(y); corte = suave(0, .1, b); c = (.36 + .42 * (h - .4) + .1 * (f - .5)) * (.55 + .45 * corte); alt = h * 1.2 + (1 - b) * 1.4; ao = .5 + .5 * corte
    elif nombre == 'ladrillo':
        d, r, a, b = filas(8, 24, 97, .5); j = suave(.6, 2.6, d + (g - .5) * 2); c = (.46 + .20 * (r - .5) + .1 * (f - .5)) * (.62 + .38 * j) - .07 * suave(.55, .8, chorro); alt = j * 1.1 + g * .3; ao = .6 + .4 * j; tono[..., 0] = .03 * (r - .5)
    color = np.clip(c[..., None] + tono, 0, 1)
    return empaca(color, rug, alt, ao)


def empaca(color, rug, alt, ao):
    gy, gx = np.roll(alt, -1, 0) - np.roll(alt, 1, 0), np.roll(alt, -1, 1) - np.roll(alt, 1, 1); k = 2.2; l = np.sqrt((gx * k) ** 2 + (gy * k) ** 2 + 1)
    a = np.dstack([color, np.clip(rug, 0, 1)]); q = (alt - alt.min()) / max(1e-6, np.ptp(alt)); b = np.dstack([.5 - .5 * gx * k / l, .5 + .5 * gy * k / l, np.clip(ao, 0, 1), q])
    return (a * 255 + .5).astype(np.uint8), (b * 255 + .5).astype(np.uint8)


GLIFOS = {  # trazos sobre una retícula de 0 a 10, sin tipografías ajenas
    '山': [(5, 1, 5, 9), (1, 4, 1, 9), (9, 4, 9, 9), (1, 9, 9, 9)], '川': [(2, 1, 1, 9), (5, 1, 5, 8), (9, 1, 9, 9)], '月': [(3, 1, 8, 1), (3, 1, 3, 6), (3, 6, 1, 9), (8, 1, 8, 9), (3, 4, 8, 4), (3, 6.4, 8, 6.4)],
    '日': [(2, 1, 8, 1), (2, 1, 2, 9), (8, 1, 8, 9), (2, 5, 8, 5), (2, 9, 8, 9)], '木': [(1, 3.4, 9, 3.4), (5, 1, 5, 9), (5, 3.6, 1, 8), (5, 3.6, 9, 8)], '大': [(1, 4, 9, 4), (5, 1, 4.6, 5), (4.6, 5, 1, 9), (5, 5, 9, 9)],
    '中': [(2, 3, 8, 3), (2, 3, 2, 6.5), (8, 3, 8, 6.5), (2, 6.5, 8, 6.5), (5, 1, 5, 9)], '口': [(2, 2, 8, 2), (2, 2, 2, 8), (8, 2, 8, 8), (2, 8, 8, 8)], '工': [(2, 2, 8, 2), (5, 2, 5, 8), (1, 8, 9, 8)],
    '門': [(1, 1, 1, 9), (1, 1, 4, 1), (4, 1, 4, 4), (1, 2.5, 4, 2.5), (1, 4, 4, 4), (6, 1, 9, 1), (6, 1, 6, 4), (6, 4, 9, 4), (6, 2.5, 9, 2.5), (9, 1, 9, 9)], '火': [(5, 1, 5, 5), (5, 5, 1, 9), (5, 5, 9, 9), (2, 3, 3, 5), (8, 3, 7, 5)],
    '天': [(2, 2, 8, 2), (1, 5, 9, 5), (5, 2, 5, 5), (5, 5, 1, 9), (5, 5, 9, 9)], '下': [(1, 2, 9, 2), (5, 2, 5, 9), (5.4, 4, 8, 6)], '二': [(2.5, 3, 7.5, 3), (1, 8, 9, 8)], '丸': [(1, 4, 7, 4), (7, 4, 7, 8), (7, 8, 9, 8), (4, 1, 3.4, 6), (3.4, 6, 1, 9), (3, 5.5, 5, 7)],
    'ラ': [(2.5, 2, 7.5, 2), (2, 4.4, 8, 4.4), (8, 4.4, 4, 9)], 'メ': [(7.4, 1, 2, 9), (3, 4, 8, 7.5)], 'ン': [(2, 2.5, 4, 4), (2, 8.6, 8.4, 3)], 'ト': [(4, 1, 4, 9), (4, 4, 7.6, 6)], 'コ': [(2, 2, 8, 2), (8, 2, 8, 8), (2, 8, 8.4, 8)], 'ス': [(2, 2, 8, 2), (8, 2, 2, 8.8), (5.4, 5.6, 8.6, 8.8)], 'リ': [(3, 1.4, 3, 6), (7.4, 1, 7.4, 6), (7.4, 6, 4.4, 9)]}


def rotulos():
    """Atlas de 4 × 4 letreros: los ocho primeros verticales de tres signos por celda; el resto, apaisados."""
    img = np.zeros((T, T)); fondo = np.zeros((T, T)); C = T // 4; letras = list(GLIFOS); r = np.random.default_rng(12)
    def signo(x0, y0, lado, g, grueso):
        for ax, ay, bx, by in GLIFOS[g]:
            ax, bx, ay, by = x0 + ax / 10 * lado, x0 + bx / 10 * lado, y0 + ay / 10 * lado, y0 + by / 10 * lado
            x, y = U * T, V * T; dx, dy = bx - ax, by - ay; t = np.clip(((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy + 1e-6), 0, 1); d = np.hypot(x - ax - t * dx, y - ay - t * dy)
            img[:] = np.maximum(img, suave(grueso + .8, grueso - .8, d))
    for k in range(16):
        cx, cy = (k % 4) * C, (k // 4) * C
        cu, cv = (U * T - cx) / C, (V * T - cy) / C; dentro = (cu > .03) & (cu < .97) & (cv > .03) & (cv < .97); marco = dentro & ~((cu > .07) & (cu < .93) & (cv > .07) & (cv < .93))
        fondo[dentro] = .22 if k % 3 else .0; img[marco] = .8
        palabra = r.choice(letras, 4, replace=False)
        if k < 8: signo(cx + C * .14, cy + C * .14, C * .72, palabra[0], 4.6)
        else:
            for q in range(2): signo(cx + C * (.10 + .42 * q), cy + C * .30, C * .38, palabra[q], 2.9)
    c = np.clip(np.maximum(img, fondo), 0, 1); return empaca(np.repeat((c * .9 + .04)[..., None], 3, 2), .5 + 0 * U, img, np.ones((T, T)))


def escribe(carpeta):
    a, b = zip(*(capa(n) for n, _ in CAPAS))
    png(f'{carpeta}/kit_color.png', np.vstack(a)); png(f'{carpeta}/kit_relieve.png', np.vstack(b))
    return a, b


if __name__ == '__main__':
    import sys
    a, b = escribe(sys.argv[-1]); hoja = np.vstack([np.hstack([x[..., :3] for x in a[i:i + 4]]) for i in range(0, 16, 4)]); png(sys.argv[-1] + '/hoja_kit.png', hoja[::2, ::2])
