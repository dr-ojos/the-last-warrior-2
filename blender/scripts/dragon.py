"""La Senda del Dragón: peregrinación de 6 km, de una playa al alba a un templo sobre las nubes.
Uso: sh taller.sh dragon [datos|texturas|modelos]...   (sin nada, las tres partes)
Mismo formato que el mundo abierto, para que lo lean los mismos programas, en three/public/dragon y salida/entornos/dragon.*"""
import json, math, os, pickle, hashlib, subprocess, sys, tempfile
import bpy
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.dirname(os.path.dirname(AQUI)); sys.path.insert(0, AQUI)
partes = [a for a in (sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else [])] or ['datos', 'texturas', 'modelos']; sys.argv = [*sys.argv[:1], '--', 'nada']
if not os.path.exists(f'{RAIZ}/salida/entornos/dragon_estatuas.npz'): subprocess.run([bpy.app.binary_path, '-b', '--python-exit-code', '1', '-P', f'{AQUI}/dragon_estatuas.py'], check=True, stdout=subprocess.DEVNULL)
import dragon_kit, dragon_lugares, dragon_arte, dragon_relieve, dragon_texturas, dragon_trazado
dragon_texturas.SENDA = True
from dragon_base import *
from mundo_base import *
from mundo_kit import CAPA, PIEZAS


def relieve():
    h = hashlib.sha1(b''.join(open(f'{AQUI}/{n}.py', 'rb').read() for n in ('mundo_base', 'dragon_relieve'))).hexdigest()[:16]; ruta = f'{tempfile.gettempdir()}/dragon-relieve-{h}.pkl'
    if os.path.exists(ruta): return pickle.load(open(ruta, 'rb'))
    m = dragon_relieve.construye(); pickle.dump(m, open(ruta, 'wb'), 4); return m


def usadas(t):
    """solo viajan las piezas que aparecen, con sus copias ligeras"""
    n = list(PIEZAS); q = {n[f[0]] for f in t.filas} | {'dragon'}
    for tipo, *_ in t.plantas + t.cantos: q |= {k for k in (tipo, f'{tipo}_1', f'{tipo}_2') if k in PIEZAS}
    q |= {k + '_l' for k in q if k + '_l' in PIEZAS}; return {k: p for k, p in PIEZAS.items() if k in q}


def datos():
    m = relieve(); dice('relieve'); t = dragon_trazado.compone(m, PIEZAS); h = m['h']; dice('trazado', len(t.filas), 'piezas', len(t.plantas), 'plantas'); todas = list(PIEZAS); kit = usadas(t); cat = catalogo(kit); nombres = {n: i for i, n in enumerate(kit)}
    guarda('alturas', delta(np.clip(np.round((h + 100) * 100), 0, 65535))); guarda('nivel', delta(np.clip(np.round((m['nivel'] + 100) * 100), 0, 65535))); sdf = lambda d, k=16: np.clip(np.round(128 + d * k), 0, 255).astype(np.uint8)
    guarda('trazos', np.stack([sdf(t.urbana), sdf(m['camino']), sdf(t.losa), sdf(t.plaza_)], 0)); guarda('suelos', np.stack([(t.sombra * 255).astype(np.uint8), (difumina(t.campo.astype(np.float32), 1) * 255).astype(np.uint8), np.clip(m['cap'] / 7 * 255, 0, 255).astype(np.uint8), sdf(m['agua'], 8)], 0))
    f = np.clip(np.round(m['flujo'] * 100 + 128), 0, 255).astype(np.uint8); guarda('flujo', f[:, ::2, ::2]); L = t.luces(); guarda('luces', np.moveaxis((np.sqrt(np.clip(difumina(L, 1) / 4, 0, 1)) * 255).astype(np.uint8), 2, 0)); dice('luces', t.n_luces)
    A = lambda e, s: tuple(dragon_relieve.a_juego(e, s)); a = np.array(t.filas, np.float64); x, z = A(a[:, 1], a[:, 2]); P = np.column_stack([[nombres[todas[int(k)]] for k in a[:, 0]], x, a[:, 3], z, a[:, 4], a[:, 5], a[:, 6], a[:, 7], a[:, 8]]).astype('<f4'); guarda('piezas', P)
    r = np.random.default_rng(77); t.plantas += t.cantos; B = np.zeros(len(t.plantas), np.dtype([('t', 'u1'), ('g', 'u1'), ('k', 'u1'), ('q', 'u1'), ('x', '<u2'), ('z', '<u2')])); especies = []; indice = {}
    for j, (tipo, e, s, k, az) in enumerate(t.plantas):          # en los cantos del camino, `az` es su giro
        n = str(tipo); n = n if n in nombres else f'{n}_{1 + int(az * 2)}' if f'{n}_2' in nombres else f'{n}_1'
        if n not in indice: indice[n] = len(especies); especies.append([nombres[n], nombres.get(n + '_l', nombres[n])])
        giro = int(r.integers(256)); giro = round(az / 6.28319 * 256) % 256 if n.startswith('canto_') else giro; B[j] = (indice[n], giro, min(255, int(k * 128)), int(r.integers(256)), int((s + LADO / 2) * 16), int((LADO / 2 - e) * 16))
    celda = (B['z'] >> 10).astype(int) * 64 + (B['x'] >> 10); guarda('naturaleza', np.bincount(celda, minlength=4096).astype('<u4').tobytes() + B[np.argsort(celda, kind='stable')].tobytes())
    c1 = lambda v: round(float(v), 2); aqui = lambda e, s: [c1(v) for v in A(e, s)]; R = m['ruta']
    zonas = [dict(id=k, nombre=n, x=aqui(p[0][0], p[0][1])[0], z=aqui(p[0][0], p[0][1])[1], r=160, y=c1(t.alto(*p[0][:2]))) for k, n, _, p in dragon_relieve.CAPITULOS]
    batallas = [dict(nombre=n, x=aqui(e, s)[0], z=aqui(e, s)[1], r=c1(r_), rivales=v, y=c1(t.alto(e, s) if y is None else y)) for n, e, s, r_, v, y in t.batallas]
    caminos = [dict(nombre=n, r=l['radio'], p=[aqui(*q[:2]) for q in l['puntos'][::3]] + [aqui(*l['puntos'][-1][:2])], **({} if n == 'ruta' else dict(c=[round(float(q[3]), 2) for q in l['puntos'][::3]] + [round(float(l['puntos'][-1][3]), 2)]))) for n, l in m['lineas'].items()]
    X = t.extra; tri = lambda p: [*aqui(p[0], p[1]), c1(p[2])]
    senda = dict(ruta=[[*aqui(R['e'][i], R['s'][i]), c1(R['y'][i]), round(float(R['cap'][i]), 3)] for i in range(0, len(R['e']), 3)], largo=c1(R['d'][-1]), capitulos=[dict(id=k, nombre=n) for k, n, _, _ in dragon_relieve.CAPITULOS], descansos=[dict(nombre=q[0], x=aqui(q[1], q[2])[0], z=aqui(q[1], q[2])[1], y=c1(q[3]), **(dict(via=q[4]) if len(q) > 4 else {})) for q in X['descansos']], sellos=[dict(nombre=q[0], x=aqui(q[1], q[2])[0], z=aqui(q[1], q[2])[1], y=c1(q[3])) for q in X['sellos']],
                 vientos=[dict(de=tri(q['de']), a=tri(q['a']), alto=q['alto']) for q in X['vientos']], amuletos=[tri(q) for q in X['amuletos']], puerta=[*aqui(*X['puerta'][:2]), X['puerta'][2], c1(X['puerta'][3])], explanadas=[c[0] for c in dragon_relieve.COMBATES], cascadas=[dict(a=tri(c['a']), b=tri(c['b']), ancho=c1(c['a'][3])) for c in m['cascadas']], cumbre=dragon_relieve.CUMBRE[2],
                 lugares=[dict(nombre=q[0], x=aqui(q[1], q[2])[0], z=aqui(q[1], q[2])[1], y=c1(q[3]), r=q[4], frase=q[5]) for q in X['lugares']], vapores=[[*tri(q), q[3]] for q in X['vapores']])
    with open(f'{WEB}/mundo.json', 'w') as f: json.dump(dict(lado=LADO, paso=PASO, n=N, centro=list(dragon_relieve.CENTRO), mar=0, viejo=[9000, 9001, 9000, 9001], bocas=[], capas=dict(total=CAPAS_WEB, hojas=PRIMERA_HOJA, suelos=PRIMER_SUELO, lado=LADO_CAPA), piezas=cat, especies=especies, zonas=zonas, batallas=batallas, caminos=caminos, senda=senda), f, ensure_ascii=False, separators=(',', ':'))
    with open(f'{SALIDA}/dragon_colocacion.json', 'w') as f: json.dump(dict(ejes='metros, Y arriba; giro en radianes alrededor de Y', piezas=[[cat[int(q[0])]['n'], *(round(float(v), 3) for v in q[1:8])] for q in P]), f, separators=(',', ':'))
    png(f'{SALIDA}/dragon_alturas.png', np.clip(np.round((h + 100) * 100), 0, 65535).astype(np.uint16)); mapa(m, t); pickle.dump((h[::4, ::4], m['camino'][::4, ::4], m['cap'][::4, ::4], kit.keys() and list(kit)), open(f'{tempfile.gettempdir()}/dragon-terreno.pkl', 'wb'), 4)
    print(f'ARENA dragon: ruta de {R["d"][-1]:.0f} m, {len(P)} piezas, {len(B)} plantas y rocas, {len(batallas)} combates, {len(dragon_relieve.COMBATES)} en explanadas, {len(X["sellos"])} sellos, {len(X["descansos"])} descansos')


def mapa(m, t):
    """Mapa en pergamino, pintado con la tinta de un rollo."""
    h = m['h']; gy, gx = np.gradient(difumina(h, 2), PASO); luz = np.clip((.62 - gx * .5 - gy * .5) / np.sqrt(1 + gx ** 2 + gy ** 2) * 1.15, .2, 1.25)[..., None]; cap = m['cap'][..., None]; pal = np.array([[.86, .78, .58], [.80, .74, .56], [.68, .70, .46], [.50, .62, .44], [.62, .64, .54], [.80, .56, .38], [.88, .88, .86], [.9, .9, .9]]); i = np.clip(m['cap'].astype(int), 0, 6); c = pal[i] * (1 - (cap - i[..., None])) + pal[i + 1] * (cap - i[..., None]); papel = .94 + .06 * fbm(40, 5, 4)[..., None]; c = c * (.45 + .55 * luz) * papel; c = mezcla(c, np.array([.86, .52, .60]) * papel, (t.sombra * suave(.6, 1, m['cap']) * suave(2.1, 1.8, m['cap']))[..., None] * .8); c = mezcla(c, np.array([.28, .42, .32]) * papel, (t.sombra * (suave(2.7, 3, m['cap']) * suave(4.1, 3.9, m['cap'])))[..., None] * .7)
    w = (m['nivel'] > h + .05)[..., None]; p = np.clip((m['nivel'] - h) / 6, 0, 1)[..., None]; c = np.where(w, (np.array([.50, .70, .68]) * (1 - p) + np.array([.24, .46, .54]) * p) * papel, c); orilla = np.abs(difumina(w[..., 0].astype(np.float32), 2) - .5) < .22; c[orilla] *= .55; c = np.where((m['camino'] < 1.0)[..., None], np.array([.36, .18, .13]), c); c = np.where((t.plaza_ < 0)[..., None], np.array([.80, .24, .16]), c); a = np.clip(c[:2048, :2048], 0, 1); a = (a[::2, ::2] + a[1::2, ::2] + a[::2, 1::2] + a[1::2, 1::2]) / 4; imagen(f'{WEB}/mapa.webp', a, 86)


def texturas():
    C, R = dragon_texturas.capas(); dice('capas', len(C)); filas = math.ceil(len(C) / 4); L = LADO_CAPA
    for nombre, H, q in (('color', C, 88), ('relieve', R, 90)):
        a = np.zeros((filas * L, 4 * L, H[0].shape[2]), np.float32); a[..., -1] = 1
        for k, c in enumerate(H): a[k // 4 * L:(k // 4 + 1) * L, k % 4 * L:(k % 4 + 1) * L] = c
        imagen(f'{WEB}/{nombre}.webp', a, q)


def modelos(): exporta(dragon_texturas.capas(), PIEZAS, pickle.load(open(f'{tempfile.gettempdir()}/dragon-terreno.pkl', 'rb')))


for p in partes: {'datos': datos, 'texturas': texturas, 'modelos': modelos}[p]()
