"""Sculpts @TITLE@. Describe here the picture: what he wears, what he holds and its scale (a pixel is ... mm).

  npm run enemigo -- boceto @NAME@      draws the clay in half a minute, beside the picture if there is one
  npm run enemigo -- horno @NAME@       bakes it and takes it to the game

The stance, the light and the weapon are in src/foes/@NAME@.json. This is the vocabulary (each file explains its own):
enemigo_kit.py (`bust`, a bare trunk; `arc`, a curved weapon; `rich`, more picture for what is small), gente_kit.py (clothes, hair and
hands of people) and tropa_kit.py (plates, horns, masks, cloaks, weapons). magan.py uses all three.
"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from enemigo_kit import *

# The colours of the picture, from three to five.
SKIN, CLOTH, PLATE, TRIM, GLOW = '#8d93a6', '#23262f', '#3a4152', '#8f98ab', '#ffcf5a'

def design():
    B = folk(1.0, sex='hombre')                              # his build: 'hombre' or 'mujer'; the first number makes him wider
    S = hide(SKIN); C = cloth(CLOTH); P = iron(PLATE); T = iron(TRIM)
    # First the body. Do not dress it until it stands well beside the picture.
    parts = trunk(B, S) + both_(lambda s, n: [arm_(B, s, n, S), hand_(s, n, S), leg_(B, s, n, S)]) + feet(S, bare=True)(B)
    parts += skull_(S) + demon_face(S, GLOW)             # under a helmet or hair, only what is seen
    # Then what he wears: replace it all with what the picture shows.
    parts += both_(lambda s, n: trousers(B, s, n, C)) + [belt(B, P)]
    # And the weapon: the grip at the origin, the point up and the edge towards +X.
    parts += [blade(.92, .021, .050, coat=steel_(TRIM)), haft(-.13, .13, .0135, C), ring(.140, .040, .012, T)]
    return parts

if __name__ == '__main__': bake('@NAME@', design, rough=True)     # `rough` goes with "soft" in the .json: noise, roughness, hollows and soft shadows
