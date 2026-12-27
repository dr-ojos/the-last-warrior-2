# Everything that the wild is made of (see src/wild-skins.ts). Run: sh tools/blender/build.sh bosque [names]
#   cesped hojarasca roca corteza   tiles of ground, rock and bark        bosque_suelo.py
#   cedro pino hoja flor helecho arce ginkgo haya sauce glicina abeto   sprays of leaves, photographed from models of every leaf   bosque_hojas.py
#   piezas                          rocks, trunks, stumps and ruins, carved  bosque_piezas.py
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
OUT, *WHICH = [a for a in ' '.join(sys.argv[sys.argv.index('--') + 1:]).split() if a]
JOBS = {}
for name in ('bosque_suelo', 'bosque_hojas', 'bosque_piezas'):
    if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), name + '.py')): JOBS.update(__import__(name).TILES)
for name in WHICH or JOBS:
    t = time.time(); JOBS[name](OUT); print('BAKED', name, f'{time.time() - t:.1f} s')
