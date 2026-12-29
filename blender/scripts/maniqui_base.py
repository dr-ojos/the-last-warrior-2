"""Lo que comparten el maniquí ajustable (maniqui.py) y el montaje de un personaje (creador.py)."""
import os
import numpy as np
RAIZ = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')); SALIDA = os.path.join(RAIZ, 'salida', 'personajes')
CUERPO = 13380                                             # vértices del cuerpo de MPFB; lo que sigue es geometría auxiliar
POR_DEFECTO = dict(sexo='hombre', musculo=.85, peso=.5, altura=.6, edad=.5)      # el guerrero: con esto las armaduras encajan sin tocarlas
# Retoques: de -1 a 1, y 0 no cambia nada. Ninguno acorta los brazos ni el cuello.
_dos = lambda s: [s.format('l'), s.format('r')]
DETALLES = dict(hombros=['torso/measure-shoulder-dist'], espalda=['torso/torso-vshape'], pecho=['torso/measure-bust-circ'], cintura=['torso/measure-waist-circ'], cadera=['torso/measure-hips-circ'],
    brazos=_dos('arms/{}-upperarm-muscle') + _dos('arms/{}-lowerarm-muscle') + _dos('arms/{}-upperarm-shoulder-muscle'), piernas=_dos('legs/{}-upperleg-muscle') + _dos('legs/{}-lowerleg-muscle'), cuello=['neck/measure-neck-circ'],
    cabeza=['head/head-scale-horiz', 'head/head-scale-depth', 'head/head-scale-vert'], cara=['head/head-fat'], mandibula=['chin/chin-width'], menton=['chin/chin-prominent'], pomulos=_dos('cheek/{}-cheek-bones'), nariz=['nose/nose-scale-horiz'], perfil=['nose/nose-hump'])
ESQUINAS = {f'{s}_m{m}_p{p}' for s in ('hombre', 'mujer') for m in (0, 1, 2) for p in (0, 1, 2)}
PRUEBAS = [dict(), dict(sexo='mujer', musculo=.6, peso=.45), dict(musculo=.2, peso=.2, altura=.2), dict(musculo=1., peso=.9, altura=1.), dict(sexo='mujer', musculo=.9, peso=.3, altura=.9), dict(sexo='mujer', musculo=.2, peso=.8, altura=.1)]

def tercios(x): return max(0., 1 - 2 * x), 1 - abs(2 * x - 1), max(0., 2 * x - 1)
def mezcla(q):
    """Cuánto lleva cada forma. Es la misma cuenta que `mezcla` en three/src/creador/cuerpo.ts."""
    q = {**POR_DEFECTO, **q}; s = q['sexo']; w = {f'{s}_m{i}_p{j}': m * p for i, m in enumerate(tercios(q['musculo'])) for j, p in enumerate(tercios(q['peso'])) if m * p}
    bajo, _, alto = tercios(q['altura']); w.update({s + '_bajo': bajo, s + '_alto': alto, s + '_mayor': max(0., 2 * q['edad'] - 1)})
    for n in DETALLES:
        x = float(q.get(n, 0) or 0); w[n + '_menos'], w[n + '_mas'] = max(0., -x), max(0., x)
    return {k: v for k, v in w.items() if v}

CANON = dict(codo=(.312, .014), muñeca=(.468, .014), rodilla=(.695, .020))      # parte de la estatura desde la coronilla, y margen (blender/taller/anatomy.py)
def medidas(H, alto):
    """Dónde quedan codo, muñeca y rodilla con el brazo colgando recto."""
    l = lambda a, b: float(np.linalg.norm(H[a] - H[b])); hombro = float(H['upperarm_l'][2]); codo = hombro - l('upperarm_l', 'lowerarm_l'); muñeca = codo - l('lowerarm_l', 'hand_l')
    return dict(codo=1 - codo / alto, muñeca=1 - muñeca / alto, rodilla=1 - float(H['calf_l'][2]) / alto)
def cabezas(V, cab):
    """Estatura en cabezas, de la coronilla a la barbilla. `cab` son los vértices de la cabeza."""
    c = V[cab]; delante = c[c[:, 1] < c[:, 1].min() + .3 * np.ptp(c[:, 1])]; return float(V[:, 2].max() / (V[:, 2].max() - delante[:, 2].min()))
def informe(V, H, sexo, cab=None):
    alto = float(V[:, 2].max()); return (f'{cabezas(V, cab):.1f} cabezas · ' if cab is not None else '') + f'{alto:.2f} m · ' + ', '.join(f'{k} {v * 100:.1f} % ({(v - CANON[k][0]) * 100:+.1f}{"" if abs(v - CANON[k][0]) <= CANON[k][1] else " FUERA"})' for k, v in medidas(H, alto).items()) + f' · suela {V[:, 2].min() * 1000:.0f} mm'
