"""Texturas de la Capital del Dragón: las de la senda y, detrás, asfalto, acera, escaparates, estandartes y rótulos japoneses.
Los rótulos se escriben con Noto Sans CJK (OFL), que viene dentro de Blender. Escaparates y estandartes son el arte propio del distrito."""
import glob, os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import blf, bpy, imbuf
import numpy as np
from mundo_base import suave
from mundo_flora import HOJAS
from mundo_kit import CAPA, METROS
from mundo_texturas import T, U, V
import dragon_texturas
from dragon_texturas import SUELOS, cantos, celdas, empaca, niebla, oleo, pinceladas

PRIMERA = 18 + len(HOJAS) + len(SUELOS)
NUEVAS = [('asfalto', 6.0), ('acera', 4.0), ('tienda0', 1), ('tienda1', 1), ('tienda2', 1), ('tienda3', 1), ('estandarte', 1), ('signov0', 1), ('signov1', 1), ('signoh0', 1), ('signoh1', 1)]
for q, (n, m) in enumerate(NUEVAS):
    CAPA[n] = PRIMERA + q; METROS[PRIMERA + q] = m
VERTICALES = ['竜の湯', 'カラオケ', '居酒屋', '電気街', '純喫茶', 'ラーメン', '映画館', '古書店']
APAISADOS = ['竜京電気', 'ゲーム', '寿司さくら', '竜京駅', '花火大会', 'ホテル月', 'たこ焼き', '夜市横丁']
ARTE = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'three/public/ciudad')


def lee(ruta):
    i = bpy.data.images.load(ruta); i.colorspace_settings.name = 'Non-Color'; a = np.empty(len(i.pixels), np.float32); i.pixels.foreach_get(a); a = a.reshape(i.size[1], i.size[0], 4)[::-1]; bpy.data.images.remove(i); return a
def escala(a, alto, ancho):
    """reducción por promedio de una región cualquiera"""
    y = np.clip(((np.arange(alto * 3) + .5) / (alto * 3) * a.shape[0]).astype(int), 0, a.shape[0] - 1); x = np.clip(((np.arange(ancho * 3) + .5) / (ancho * 3) * a.shape[1]).astype(int), 0, a.shape[1] - 1); return a[y][:, x].reshape(alto, 3, ancho, 3, -1).mean((1, 3))
def ensancha(a, r):
    for _ in range(r): a = np.maximum.reduce([a, np.roll(a, 1, 0), np.roll(a, -1, 0), np.roll(a, 1, 1), np.roll(a, -1, 1)])
    return a
def borra(a, r):
    for _ in range(2):
        for e in (0, 1): a = sum(np.roll(a, k, e) for k in range(-r, r + 1)) / (2 * r + 1)
    return a


fuente = blf.load(next(iter(glob.glob(f'{bpy.utils.resource_path("LOCAL")}/datafiles/fonts/Noto Sans CJK*')))); tmp = tempfile.mkdtemp()
def escribe(signos, alto, ancho, vertical):
    """La máscara de un rótulo, con los signos repartidos y engrosados."""
    k = 2; W, H = ancho * k, alto * k; ib = imbuf.new((W, H)); n = len(signos); celda = min(W if vertical else W / n, H / n if vertical else H); cuerpo = celda * .80
    with blf.bind_imbuf(fuente, ib):
        blf.size(fuente, cuerpo); blf.color(fuente, 1, 1, 1, 1)
        for j, c in enumerate(signos):
            w, h = blf.dimensions(fuente, c); cx, cy = (W / 2, H - (j + .5) * H / n) if vertical else ((j + .5) * W / n, H / 2); c2 = '︱' if vertical and c == 'ー' else c; w = blf.dimensions(fuente, c2)[0]; blf.position(fuente, cx - w / 2, cy - cuerpo * .36, 0); blf.draw_buffer(fuente, c2)
    ruta = f'{tmp}/r.png'; imbuf.write(ib, filepath=ruta); a = lee(ruta)[..., 3]; return a, k


def rotulo(signos, alto, ancho, vertical, modo):
    """r, el trazo encendido; g, el resplandor; b, la caja y su marco."""
    a, k = escribe(signos, alto, ancho, vertical); gordo = ensancha(a, 3); trazo = np.clip(ensancha(gordo, 3) - gordo * .86, 0, 1) if modo else gordo; y, x = np.mgrid[0:alto * k, 0:ancho * k]; b = np.minimum(np.minimum(x, ancho * k - 1 - x), np.minimum(y, alto * k - 1 - y)) / k; marco = ((b > 5) & (b < 9)).astype(float)
    trazo = np.maximum(trazo, marco * .9); halo = np.clip(borra(trazo, 9) * 1.7, 0, 1); return escala(np.dstack([trazo, halo, (b > 2).astype(float), np.ones_like(trazo)]), alto, ancho)


def suelo(nombre):
    f, g, m = niebla(5, 401, 5), niebla(90, 403, 3), niebla(3, 405, 4); k = lambda l, r, v, a: np.stack([l * r, l * v, l * a], -1)
    if nombre == 'asfalto':
        v, l = pinceladas(1300, 41, 26, 5, 1.2); grano = niebla(210, 407, 2); d, _ = celdas(5, 411, None, .95, (U + (niebla(9, 413, 3) - .5) * .08) % 1, V); raja = suave(.016, .004, d) * suave(.52, .64, m); parche = suave(.60, .615, niebla(4, 417, 2)); luz = .335 + .06 * (f - .5) + .05 * (v - .5) + .10 * (grano - .5) - .05 * parche - .13 * raja
        return empaca(np.clip(k(luz, .97, 1.0, 1.08), 0, 1), .55 - .2 * f, grano * .35 - raja * .5, 1 - .5 * raja)
    n = 8; x, y = U * n, V * n * 2; j = np.floor(y).astype(int); x = x + (j % 2) * .5; i = np.floor(x).astype(int) % n; r = np.random.default_rng(9).random((n * 2, n)); a, b = x - np.floor(x), y - j; d = np.minimum(np.minimum(a, 1 - a) / n, np.minimum(b, 1 - b) / n / 2) * T; h = suave(.8, 3.2, d); v, l = pinceladas(1000, 43, 22, 6, .8); id_ = r[j % (n * 2), i]
    luz = (.60 + .13 * (id_ - .5) + .07 * (v - .5) + .06 * (f - .5) + .10 * suave(5, 1, np.minimum(b, 1 - b) * 0 + b * T / n / 2) * h) * h + .30 * (1 - h); return empaca(np.clip(k(luz, 1.02, 1.0, .97), 0, 1), .7 - .1 * f, h * .8 + id_ * .2, .5 + .5 * h)


def capas():
    C, R = dragon_texturas.capas(); plano = np.dstack([np.full((T, T, 2), .5), np.full((T, T), .3), np.ones((T, T))])
    for n in ('asfalto', 'acera'): a, b = (q / 255 for q in suelo(n)); C.append(np.dstack([a[..., :3] * (.5 + .5 * b[..., 2:3]), np.ones((T, T))])); R.append(np.dstack([b[..., :2], a[..., 3], np.ones((T, T))]))
    t = lee(f'{ARTE}/tiendas.png')[..., :3]; m = t.shape[0] // 2; e = lee(f'{ARTE}/estandartes.png')[..., :3]; q = e.shape[1] // 4
    for j, i in ((0, 0), (0, 1), (1, 0), (1, 1)): C.append(np.dstack([escala(t[j * m + 3:(j + 1) * m - 3, i * m + 3:(i + 1) * m - 3], T, T), np.ones((T, T))])); R.append(plano)
    C.append(np.dstack([np.hstack([escala(e[4:-4, i * q + 5:(i + 1) * q - 5], T, T // 4) for i in range(4)]), np.ones((T, T))])); R.append(plano)
    for s in range(2): C.append(np.hstack([rotulo(VERTICALES[s * 4 + i], T, T // 4, True, (i + s) % 2) for i in range(4)])); R.append(plano)
    for s in range(2): C.append(np.vstack([rotulo(APAISADOS[s * 4 + i], T // 4, T, False, (i + s) % 2) for i in range(4)])); R.append(plano)
    return [np.clip(c, 0, 1) for c in C], [np.clip(c[..., :4] if c.shape[2] > 3 else c, 0, 1) for c in R]


if __name__ == '__main__':
    import sys
    from mundo_base import png
    f = []; plano = 0
    for n in ('asfalto', 'acera'): f.append(suelo(n)[0][..., :3] / 255)
    for s in range(2): f.append(np.hstack([rotulo(VERTICALES[s * 4 + i], T, T // 4, True, (i + s) % 2) for i in range(4)])[..., :3])
    for s in range(2): f.append(np.vstack([rotulo(APAISADOS[s * 4 + i], T // 4, T, False, (i + s) % 2) for i in range(4)])[..., :3])
    png(sys.argv[-1], (np.clip(np.vstack([np.hstack(f[:3]), np.hstack(f[3:])]), 0, 1) * 255).astype(np.uint8))
