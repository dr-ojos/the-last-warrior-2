"""The boots of the two armours that the warriors wear, by the user's wish: plates like the ones of the forearms, in place of the steel shins of the picture.

A flared cuff in three steps, a greave that ends in a point, overlapping plates on the instep and a toe that bends on its own.
guardian.py adds them to both. The shins without feet are only for the enemy. Same units: standing, before `lay`. ANKLE and TOE are the joints of the warriors.
"""
import math

ANKLE, TOE, SPLAY = (.0875, .128, 0), (.1107, .0136, .1412), math.radians(9.3)

def joints(s, n):
    """Rest pose of the two joints that the boots add."""
    return {'ankle' + n: (s * ANKLE[0], ANKLE[1], -.029), 'toe' + n: (s * TOE[0], TOE[1], .1122)}

def boots(g, s, n):
    kn, an, to = 'boot' + n, 'ankle' + n, 'toe' + n; M, hull, turned, carve, white, steel, navy, black = g.M, g.hull, g.turned, g.carve, g.white, g.steel_, g.navy, g.black
    x = s * ANKLE[0]; c, d = math.cos(SPLAY), math.sin(SPLAY)
    # f: outwards, up and ahead along the foot, that opens a little · p: the same on the straight shin
    f = lambda a, y, z: (s * (ANKLE[0] + a * c + z * d), y, z * c - a * d); p = lambda a, y, z: (s * (ANKLE[0] + a), y, z)
    F = lambda *v: hull([f(*w) for w in v]); P = lambda *v: hull([p(*w) for w in v]); both = lambda *v: [(k * a, y, z) for a, y, z in v for k in (1, -1)]
    out = []
    # Cuff: the same three steps as the one of the wrist.
    out.append(lambda: carve(M(kn, turned([(.330, x, -.003, .056, .059), (.314, x, -.003, .073, .077), (.300, x, -.004, .079, .083), (.258, x, -.004, .077, .081), (.244, x, -.004, .064, .068)]), 90, white, .0022),
        [[(x - .08, .290), (x - .030, .290), (x - .012, .268), (x + .012, .268), (x + .030, .290), (x + .08, .290)]]))
    # Shaft, closed round the steel, and the greave in front of it: high in the middle and with a sharp ridge.
    out.append(lambda: M(kn, turned([(.250, x, -.003, .062, .066), (.205, x, -.003, .057, .061), (.160, x, -.002, .053, .058), (.128, x, -.002, .056, .062)]), 91, white, .0022))
    out.append(lambda: M(kn, [P((0, .352, .080), (0, .330, .100), (0, .230, .098), (0, .150, .086), (0, .118, .078), *both((.030, .318, .078), (.044, .280, .070), (.042, .210, .058), (.034, .150, .056), (.018, .330, .060), (.030, .220, .044)))], 92, white, .0018))
    # Heel spur, in steel.
    out.append(lambda: M(kn, [P((0, .232, -.062), (0, .206, -.092), (0, .150, -.070), *both((.016, .215, -.058), (.018, .170, -.054)))], 93, steel, .0018))
    # Dark joint of the ankle, with a bolt on the outer side.
    out.append(lambda: M(an, [g.ball(f(0, .112, .004), (.050, .046, .056))], 94, navy, .0024))
    out.extend(g.bolt(an, f(.0535, .110, -.002), (s * c, 0, -d), .0190, 95))
    # Heel and sole.
    out.append(lambda: M(an, [F(*both((.040, .098, -.040), (.046, .070, -.074), (.044, .018, -.088), (.051, .018, .024), (.048, .066, .026), (.036, .098, -.008)))], 97, white, .0022))
    out.append(lambda: M(an, [F(*both((.040, .000, -.078), (.030, .000, -.090), (.047, .000, .020), (.051, .000, .118), (.044, .026, -.088), (.050, .026, .020), (.0535, .026, .118)))], 98, black, .0022))
    # Instep: three plates, each one over the next, from the shin to the toes.
    for i, (z, y, w, t) in enumerate([(.012, .134, .043, .062), (.052, .108, .048, .060), (.090, .086, .053, .050)]):
        out.append(lambda i=i, z=z, y=y, w=w, t=t: M(an, [F((0, y, z), (0, y - .020, z + t), (0, y - .032, z + t + .004), *both((w * .62, y - .010, z), (w * .58, y - .032, z + t), (w, y - .044, z + .002), (w * 1.02, y - .058, z + t - .008), (w * 1.04, .022, z + .006), (w * 1.04, .022, z + t - .012)))], 99 + i, white, .0020))
    # Toe: a pointed cap that bends with the foot.
    out.append(lambda: carve(M(to, [F((0, .070, .130), (0, .054, .178), (0, .030, .222), (0, .008, .226), *both((.036, .062, .130), (.056, .040, .132), (.057, .010, .134), (.030, .046, .180), (.046, .024, .186), (.045, .008, .188), (.014, .026, .218), (.016, .008, .220)))], 103, white, .0018), [[f(k, 0, z)[::2] for k, z in ((.034, .140), (.022, .188), (0, .206), (-.022, .188), (-.034, .140))]], axis=1))
    out.append(lambda: M(to, [F(*both((.050, .001, .106), (.040, .000, .184), (.014, .000, .214), (.053, .018, .106), (.043, .018, .186), (.015, .018, .218)))], 104, black, .0020))
    return out
