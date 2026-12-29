"""Lo común del mundo abierto: el marco del mapa, el ruido, las curvas y la escritura de imágenes.

Marco del mapa: `e` crece hacia la derecha de la pantalla y `s` hacia abajo, en metros desde el centro.
El distrito conserva sus coordenadas de siempre: x = s + 110, z = 130 - e, y hacia arriba."""
import math, struct, zlib
import numpy as np

LADO, PASO = 4096, 2                      # metros de lado y de celda
N = LADO // PASO + 1
CX, CZ = 110, 130
MAR = -6.0

EJE = (np.arange(N, dtype=np.float32) * PASO - LADO / 2)
E, S = np.meshgrid(EJE, EJE)              # E[s, e]


def a_mundo(e, s): return s + CX, CZ - e


def suave(a, b, v):
    t = np.clip((v - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def mezcla(a, b, t): return a + (b - a) * t


def ruido(escala, semilla, forma=None, e=None, s=None):
    """Ruido de valores suavizado, de -1 a 1, con celdas de `escala` metros."""
    e = E if e is None else e; s = S if s is None else s
    g = np.random.default_rng(semilla).random((512, 512), dtype=np.float32) * 2 - 1
    u, v = (e + 9000) / escala, (s + 9000) / escala
    i, j = np.floor(u).astype(np.int32), np.floor(v).astype(np.int32)
    fu, fv = u - i, v - j
    fu = fu * fu * fu * (fu * (fu * 6 - 15) + 10); fv = fv * fv * fv * (fv * (fv * 6 - 15) + 10)
    i &= 511; j &= 511; i1, j1 = (i + 1) & 511, (j + 1) & 511
    a = g[j, i] * (1 - fu) + g[j, i1] * fu; b = g[j1, i] * (1 - fu) + g[j1, i1] * fu
    return a * (1 - fv) + b * fv


def fbm(escala, semilla, octavas=5, cae=.5, **k):
    t = 0; f = 1; suma = 0
    for o in range(octavas):
        t = t + ruido(escala / 2 ** o, semilla + o * 17, **k) * f; suma += f; f *= cae
    return t / suma


def crestas(escala, semilla, octavas=5, **k):
    t = 0; f = 1; suma = 0
    for o in range(octavas):
        t = t + (1 - np.abs(ruido(escala / 2 ** o, semilla + o * 31, **k))) ** 2 * f; suma += f; f *= .5
    return t / suma


def curva(puntos, paso=4.0):
    """Catmull-Rom por los puntos dados (todas las columnas), con muestras cada `paso` metros."""
    p = np.asarray(puntos, dtype=np.float64)
    if len(p) == 2:
        n = max(2, int(math.dist(p[0, :2], p[1, :2]) / paso) + 1); t = np.linspace(0, 1, n)[:, None]
        return p[0] * (1 - t) + p[1] * t
    q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); r = []
    for i in range(1, len(q) - 2):
        a, b, c, d = q[i - 1], q[i], q[i + 1], q[i + 2]
        n = max(2, int(math.dist(b[:2], c[:2]) / paso))
        t = np.arange(n)[:, None] / n
        r.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    return np.vstack(r + [p[-1:]])


def ventana(e0, e1, s0, s1):
    i0, i1 = max(0, int((e0 + LADO / 2) // PASO)), min(N, int((e1 + LADO / 2) // PASO) + 2)
    j0, j1 = max(0, int((s0 + LADO / 2) // PASO)), min(N, int((s1 + LADO / 2) // PASO) + 2)
    return slice(j0, j1), slice(i0, i1)


def distancia(linea, alcance, valores=None):
    """Distancia de cada celda a una línea quebrada, hasta `alcance`, y los `valores` del punto más próximo."""
    d = np.full((N, N), 1e4, np.float32); linea = np.asarray(linea, np.float64)
    valores = None if valores is None else np.asarray(valores, np.float32).reshape(len(linea), -1)
    v = None if valores is None else np.zeros((valores.shape[1], N, N), np.float32)
    for k in range(len(linea) - 1):
        (ae, as_), (be, bs) = linea[k, :2], linea[k + 1, :2]
        w = ventana(min(ae, be) - alcance, max(ae, be) + alcance, min(as_, bs) - alcance, max(as_, bs) + alcance)
        ee, ss = E[w], S[w]; de, ds = be - ae, bs - as_; l2 = de * de + ds * ds + 1e-9
        t = np.clip(((ee - ae) * de + (ss - as_) * ds) / l2, 0, 1)
        q = np.hypot(ee - ae - t * de, ss - as_ - t * ds); m = q < d[w]
        d[w] = np.where(m, q, d[w])
        if v is not None:
            for c in range(v.shape[0]):
                v[c][w] = np.where(m, valores[k, c] * (1 - t) + valores[k + 1, c] * t, v[c][w])
    return (d, v) if v is not None else d


def rect(e0, e1, s0, s1, redondo=0):
    """Distancia con signo a un rectángulo: negativa dentro."""
    ce, cs = (e0 + e1) / 2, (s0 + s1) / 2
    de, ds = np.abs(E - ce) - (e1 - e0) / 2 + redondo, np.abs(S - cs) - (s1 - s0) / 2 + redondo
    return np.hypot(np.maximum(de, 0), np.maximum(ds, 0)) + np.minimum(np.maximum(de, ds), 0) - redondo


def en(m, e, s):
    """Muestra bilineal de una capa en puntos sueltos."""
    u = np.clip((np.asarray(e, np.float64) + LADO / 2) / PASO, 0, N - 1.001); v = np.clip((np.asarray(s, np.float64) + LADO / 2) / PASO, 0, N - 1.001)
    i, j = u.astype(int), v.astype(int); fu, fv = u - i, v - j
    return (m[j, i] * (1 - fu) + m[j, i + 1] * fu) * (1 - fv) + (m[j + 1, i] * (1 - fu) + m[j + 1, i + 1] * fu) * fv


def difumina(m, veces=1):
    for _ in range(veces):
        for eje in (0, 1):
            a = np.roll(m, 1, eje); b = np.roll(m, -1, eje)
            m = (a + 2 * m + b) / 4
    return m


def png(ruta, m):
    """PNG de 8 o 16 bits, gris, RGB o RGBA. Sin bibliotecas aparte de numpy."""
    m = np.asarray(m); alto, ancho = m.shape[:2]; c = 1 if m.ndim == 2 else m.shape[2]
    bits = 16 if m.dtype == np.uint16 else 8
    datos = (m.astype('>u2') if bits == 16 else m.astype(np.uint8)).reshape(alto, -1).view(np.uint8).reshape(alto, -1)
    bpp = c * bits // 8
    izq = np.zeros_like(datos); izq[:, bpp:] = datos[:, :-bpp]
    arriba = np.vstack([np.zeros_like(datos[:1]), datos[:-1]])
    f1, f2 = (datos - izq), (datos - arriba)
    coste = lambda f: np.abs(f.astype(np.int8).astype(np.int32)).sum(1)
    usa = coste(f1) <= coste(f2)
    crudo = np.where(usa[:, None], f1, f2); tipo = np.where(usa, 1, 2).astype(np.uint8)
    cuerpo = np.hstack([tipo[:, None], crudo]).tobytes()
    trozo = lambda t, d: struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d))
    color = {1: 0, 2: 4, 3: 2, 4: 6}[c]
    with open(ruta, 'wb') as f:
        f.write(b'\x89PNG\r\n\x1a\n' + trozo(b'IHDR', struct.pack('>IIBBBBB', ancho, alto, bits, color, 0, 0, 0)) + trozo(b'IDAT', zlib.compress(cuerpo, 6)) + trozo(b'IEND', b''))
