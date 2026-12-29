"""Armaduras ajustadas al cuerpo de un personaje. Es la plantilla para vestir a otros.

  sh taller.sh armadura ronin                               sobre el guerrero
  sh taller.sh armadura ronin_rojo --color ff2a3c           la misma con otra luz
  sh taller.sh armadura shinobi --diseno shinobi            el traje de los enemigos
  sh taller.sh armadura xiake --diseno xiake                Xiake, el samurái de SoloWarriors
  sh taller.sh armadura errante --diseno errante            Ronin; igual con ren
  sh taller.sh armadura kira --diseno kira --cuerpo duelista   Kira, sobre su propio cuerpo
  sh taller.sh armadura ronin --sin-hornear                 deprisa, sin texturas, para probar formas

Lee salida/personajes/<cuerpo>.blend y nunca lo cambia. Salen la armadura suelta por piezas (salida/armaduras),
el personaje vestido con sus animaciones (salida/personajes) y la katana de luz (salida/armas).
Cada diseño está en armadura_<diseño>.py; los patrones del cuerpo y las piezas comunes, en armadura_patrones.py.
"""
import importlib, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from armadura_patrones import *
import armadura_salida as salida

K = importlib.import_module('armadura_' + a.diseno).K                # las piezas se apuntan en O; K es la katana suelta, si el diseño trae una
print(f'FORMAS {len(O.piezas)} piezas, {sum(len(f) - 2 for q in O.piezas for f in q["F"])} triángulos, {time.time() - reloj:.0f} s')
salida.termina(a, RAIZ, O, K, cuerpo, rig, reloj)
