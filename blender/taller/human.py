"""Two real bodies, a man and a woman, from which the necks, shoulders and backs of the townsfolk are taken (trunk in gente_kit.py).

They come from the base mesh and the shapes of MPFB 2 / MakeHuman (https://github.com/makehumancommunity/mpfb2), whose assets are
CC0 1.0. human.npz holds the two finished bodies, so this script is only needed to change them:
   python3 human.py <folder with a copy of src/mpfb/data>
"""
import gzip, os, sys
import numpy as np
HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'human.npz')
def bodies(data):
    v, q, g = [], [], ''
    for l in open(data + '/3dobjs/base.obj'):
        if l.startswith('v '): v.append([float(x) for x in l.split()[1:4]])
        elif l.startswith('g '): g = l[2:].strip()
        elif l.startswith('f ') and g == 'body': i = [int(x.split('/')[0]) - 1 for x in l.split()[1:]]; q.append(i if len(i) == 4 else i + [i[-1]])
    v, q = np.array(v), np.array(q); n = q.max() + 1
    def shape(name):
        d = np.zeros_like(v)
        for l in gzip.open(f'{data}/targets/{name}.target.gz', 'rt'):
            if l[0] != '#' and l.strip(): a = l.split(); d[int(a[0])] = [float(x) for x in a[1:4]]
        return d
    out = dict(quads=q.astype(np.uint16))
    for name, sex, muscle, weight in (('hombre', 'male', .72, .42), ('mujer', 'female', .55, .38)):
        p = v + shape(f'macrodetails/asian-{sex}-young')
        for a, x in (('maxmuscle', max(0, 2 * muscle - 1)), ('averagemuscle', 1 - abs(2 * muscle - 1))):
            for b, y in (('averageweight', 2 * weight), ('minweight', 1 - 2 * weight)): p = p + x * y * (shape(f'macrodetails/universal-{sex}-young-{a}-{b}') + shape(f'macrodetails/proportions/{sex}-young-{a}-{b}-idealproportions'))
        p = p[:n]; p[:, 1] -= p[:, 1].min(); out[name] = (p * 1.8375 / p[:, 1].max()).astype(np.float32)
    np.savez_compressed(HERE, **out)
def body(sex): d = np.load(HERE); return d[sex], d['quads'].astype(np.int64)
if __name__ == '__main__': bodies(sys.argv[1]); print(os.path.getsize(HERE) // 1024, 'KB')
