"""The proportions of a person, as in the sheets that the user gave: docs/proporciones-humanas.md explains them.

Everything is measured with the head: A is its height, from the chin to the crown, and B its width. `CANON` says how much of
the stature each part takes and `measure` compares a finished body with it. A sculpture that fails must not be baked.
"""
import numpy as np

HEADS = 8.95                                                 # the figure of the sheet
# How far down from the crown, as a part of the stature. The arm hangs straight.
CANON = dict(
    shoulder=.155,                                           # the top of the deltoid
    elbow=.312,                                              # at the waist
    wrist=.468,                                              # at the crotch
    fingers=.566,                                            # half way down the thigh
    crotch=.473, knee=.695, ankle=.93)
# The neck, read from the outline of the sheets, in heads under the chin (A) or widths of the head (B): how much is free at the sides before the trapezius or
# the clothes reach .6 B, where the breast or the collar begins in front, how wide it is under the jaw, and how far (A) its nape goes back from the chin to its base.
NECK = {'hombre': dict(sides=(.12, .40), front=(.26, .50), width=(.68, .98), lean=.07), 'mujer': dict(sides=(.22, .50), front=(.30, .55), width=(.50, .72), lean=.07)}
LOWER = {'mujer': .017}                                      # her shoulders fall more
# Widths in heads (B), for a man and for a woman: (least, most). Clothes may add up to CLOTH to the shoulders. Skirts hide the rest, so waist and hips are only judged on the bare body.
WIDTHS = {'hombre': dict(shoulders=(2.75, 3.25), waist=(1.55, 2.05), hips=(1.75, 2.30)), 'mujer': dict(shoulders=(2.05, 2.55), waist=(1.10, 1.60), hips=(1.75, 2.25))}
CLOTH = .75

def heights(crown):
    """The height of each joint for a figure whose crown is at `crown` and whose soles are at 0."""
    return {k: crown * (1 - v) for k, v in CANON.items()}

def measure(meshes, sex, crown, chin, head_width, joints, clothed=True, wrapped=False):
    """Prints the proportions and returns what is wrong. `joints` needs armL, elbowL, handL and kneeL; the fingers and the neck are read from the mesh. `wrapped`: something is worn on purpose round the neck, such as a scarf."""
    A, B = crown - chin, head_width; want = heights(crown); want['shoulder'] -= crown * LOWER.get(sex, 0); wrong = []; arm = ('arm', 'elbow', 'hand', 'curl', 'tip')
    def pick(test, low, high, inner=True):
        most = 0
        for m in meshes:
            total = np.maximum(sum(m.w.values()), 1e-6); mine = sum((w for k, w in m.w.items() if test(k)), np.zeros(len(m.v))) / total; on = (mine > .5) & (m.v[:, 1] > low) & (m.v[:, 1] < high)
            if on.any(): most = max(most, float(np.abs(m.v[on, 0]).max()))
        return 2 * most / B
    tips = [m.v[:, 1].min() for m in meshes if any(k.startswith('tip') or k.startswith('hand') for k in m.w)]; fingers = float(min(tips))
    trunk = lambda k: k in ('hips', 'waist', 'torso'); s = crown
    wide = dict(shoulders=pick(lambda k: k[:-1] == 'arm', s * .80, s * .87), waist=pick(trunk, s * .665, s * .70), hips=pick(trunk, s * .555, s * .60))
    print(f'ANATOMY {sex}: {crown / A:.2f} heads. Widths in heads:', ', '.join(f'{k} {v:.2f}' for k, v in wide.items()))
    ax = abs(joints['armL'][0]); top_ = max(float(m.v[on, 1].max()) for m in meshes for on in [(sum((w for k, w in m.w.items() if k == 'armL'), np.zeros(len(m.v))) > .5) & (m.v[:, 0] > ax + .01) & (m.v[:, 0] < ax + .04)] if on.any())
    for name, got, tol in (('shoulder', top_, .016), ('elbow', joints['elbowL'][1], .014), ('wrist', joints['handL'][1], .014), ('fingers', fingers, .018), ('knee', joints['kneeL'][1], .020)):
        off = (got - want[name]) / crown; print(f'ANATOMY   {name} at {got:.3f}, canon {want[name]:.3f} ({off * 100:+.1f} % of the stature)')
        if abs(off) > tol: wrong.append(f'{name} {off * 100:+.1f} %')
    body = [m.v for m in meshes if not (set(m.w) & {'head', 'pelo'} and not set(m.w) & {'hips', 'waist'}) and not set(m.w) & {'arma', 'capa'}]; v = np.concatenate(body); down = (chin - v[:, 1]) / A; steps = np.arange(.04, .80, .02)
    def outline(value, mask): return np.array([value[mask & (np.abs(down - d) < .012)].max(initial=-9) for d in steps])
    half = outline(np.abs(v[:, 0]), np.abs(v[:, 2] + .03) < .09); middle = np.abs(v[:, 0]) < .012; ahead = outline(v[:, 2], middle); behind = outline(-v[:, 2], middle); at = lambda e, d: float(np.interp(d, steps, e)); first = lambda on: float(steps[np.argmax(on)]) if on.any() else .8
    got = dict(sides=first(half > .60 * B), front=first((ahead > at(ahead, .16) + .012) & (steps > .1)), width=2 * at(half, .06) / B, lean=(at(behind, .36) - at(behind, .06)) / A); least = NECK[sex]
    print('ANATOMY   neck:', ', '.join(f'{k} {x:.2f}' for k, x in got.items()), 'sheet', least)
    for k, x in got.items():
        low, high = least[k] if isinstance(least[k], tuple) else (least[k], 9)
        if wrapped: low, high = low * .3, 9
        if clothed and k in ('lean', 'sides', 'front'): high = 9
        if x < low - .005 or x > high + .005: wrong.append(f'neck {k} {x:.2f}, not {low}-{high}')
    for name, v in wide.items():
        low, high = WIDTHS[sex][name]
        if clothed and name != 'shoulders': continue
        if v < low or v > high + CLOTH * clothed: wrong.append(f'{name} {v:.2f} heads, not {low}-{high}')
    return wrong
