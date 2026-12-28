"""Surroundings of the playing field in scenes/Game.tscn: ruined walls, trees, camp, grass.

blender --background --python tools/castle/arena.py   (or python with the bpy module)
writes assets/castle/arena.glb and docs/art/castle/arena.blend. The field itself (80 x 80 m,
pond at 14, -12) is GroundWithBasin, everything solid here stays more than 28 m from the
middle or behind the camp.
"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kit import DARKWOOD, P, R, UP, W, at, bucket, castle, export, fresh, log, tone, unit  # noqa: E402,F401

E = 38.2    # middle of the outer wall


def v(x, z, y=0.):
    return np.array([x, y, z], float)


def curtain(a, b, h, seed, inward, ruin=.55):
    """Stretch of the old wall with battlements, plinth and piers."""
    d = unit(b - a); l = np.linalg.norm(b - a); n = inward
    W.box("ashlar", a - n * .55 - UP * .4, d * l, n * 1.1, UP * (h + .4), (1, 1, 1), uv=(R.random() * 8,), top="flags", solid=True)
    W.band([a + n * .55, b + n * .55], -.1, .1, .42, col=(.8, .78, .72)); W.band([a + n * .55, b + n * .55], h - .12, .14, .16)
    W.parapet([a, b], h, .7, 1.5, .8, ruin, seed=seed)
    for i in range(int(l / 7)):
        castle.buttress(a + d * (3.5 + i * 7) + n * .55, d, n, .95, -.3, ((.9, h * .5), (.5, h * .8)))
    castle.rubble([a + n * 1.4, b + n * 1.4], 0, int(l * 4), .8, seed, (.1, .42))


def tree(p, tall, cols, seed):
    W.r.seed(seed); W.branch(p - UP * .2, v(.05, .03, 1), tall * 1.05, .24, 3, .11, (.95, .9, .85), .12)
    W.crown(p + UP * tall, (tall * .52, tall * .42, tall * .5), 1500, 0, cols, .55); W.cbox_solid(p, .6, 3)


def bush(p, k, cols, n=260):
    W.crown(p + UP * k * .5, (k * 1.2, k * .85, k * 1.1), int(n * k), 1, cols, .42)


def walls():
    W.chunk = "walls"; n = v(0, 1); s = v(0, -1); e = v(-1, 0); w = v(1, 0)
    curtain(v(-E, -E), v(-7, -E), 4.2, 1, n); curtain(v(7, -E), v(E, -E), 4.2, 2, n)
    curtain(v(E, -E), v(E, -9), 3.8, 3, e); curtain(v(E, 2), v(E, E), 2.6, 4, e, .85)
    curtain(v(-E, -E), v(-E, 0), 3.8, 5, w, .7); curtain(v(-E, 9), v(-E, E), 2.4, 6, w, .9)
    curtain(v(-E, E), v(-5, E), 1.8, 7, s, .9); curtain(v(5, E), v(E, E), 1.8, 8, s, .9)
    for x, z, h in ((-E, -E, 6.8), (E, -E, 6.6), (-7, -E, 6.4), (7, -E, 6.4), (E, -9, 5.2), (E, 2, 4.4), (-E, 0, 5.2), (-E, 9, 4.), (-5, E, 3.4), (5, E, 3.4), (-E, E, 4.), (E, E, 4.)):
        W.post(v(x, z), -.4, h, 2.1, 0, bands=(h - 1.6,))
    # The great gate in the north wall, bricked by darkness.
    W.arches(v(-6.2, -E + .9), v(6.2, -E + .9), -.3, 9.2, [(3.4, 9., 3.0, 6.6, .55)], 1.8, back=True, n=n)
    W.quad("dark", [v(-3.4, -E - .6, -.3), v(3.4, -E - .6, -.3), v(3.4, -E - .6, 7), v(-3.4, -E - .6, 7)], [(0, 0)] * 4, (1, 1, 1), n)
    W.parapet([v(-6.2, -E), v(6.2, -E)], 9.2, .8, 1.7, .9, .6, seed=9, solid=False)
    W.solid([v(x, z, y) for y in (-.3, 9.2) for x, z in ((-6.2, -E - .9), (6.2, -E - .9), (6.2, -E + .9), (-6.2, -E + .9))], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)])
    for x in (-4.9, 4.9):
        W.statue(v(x, -E + 2.6), 2.4)
    # Remains of a chapel in the north-east corner of the field.
    W.chunk = "chapel"; c = v(32, -31); q = [c + v(-4, -4), c + v(4, -4), c + v(4, 4)]
    W.arches(q[0], q[1], -.3, 6.4, [(2.6, 5.4, 2.4, 4.9, .5)], .9, back=True, n=n); W.parapet(q[:2], 6.4, .3, 1.2, .9, .9, 1.4, 1., 31, solid=False)
    W.arches(q[1] + v(0, .9), q[2], -.3, 4.6, [(.9, 2.7, 2., 3.6, .5), (4.4, 6.2, 2., 3.6, .5)], .9, back=True, n=e); W.parapet(q[1:], 4.6, .2, 1., .9, .9, 1.2, 1.2, 32, solid=False)
    for a, b, h in ((q[0], q[1], 6.), (q[1], q[2], 4.5)):
        W.solid([a, b, b + UP * h, a + UP * h], [(0, 1, 2, 3)])
    for p, h in ((q[0], 6.9), (q[1], 7.4), (q[2], 3.2)):
        W.post(p, -.3, h, 1.3, 0)
    castle.slabs([c + v(-4, -3.5), c + v(3.6, -3.5), c + v(3.6, 4.5), c + v(-4, 4.5)], 0, 1.6, seed=3, yaw=0.); castle.rubble([q[0] + v(1, 1.5), q[2] - v(1.5, 0)], 0, 130, 1.3, 33, (.1, .5))


def camp():
    """Canvas and stores behind the camp fire ring, clear of the people standing there."""
    W.chunk = "camp"
    castle.tent(v(-17.3, -6.2), v(-13.2, -6.2), v(-13.0, -3.9), v(-17.5, -3.9), 0, 1.7, 2.4, .35)
    for x, z, k in ((-16.8, -5.7, 1.), (-16.0, -6.0, .9), (-13.7, -5.8, 1.)):
        W.barrel(v(x, z), k, .37 * k)
    W.crate(v(-14.9, -5.7), .8, .2); W.crate(v(-14.8, -5.8, .8), .55, .7); bucket(v(-15.6, -4.9))
    for i in range(3):
        for j in range(4 - i):
            log(v(-19.3, 1.6 + j * .27 + i * .13, .13 + i * .23), v(-18.0, 1.6 + j * .27 + i * .13, .13 + i * .23), .125)
    for a, b in (((-15.9, 4.6), (-14.0, 5.0)), ((-13.1, 4.5), (-12.6, 2.9))):
        log(v(*a, .2), v(*b, .2), .2)       # seats by the fire


def plants():
    W.chunk = "trees"; k = 0
    for i, (x, z, h, c) in enumerate(((-31, -31, 5.6, "AMBER"), (-34, -14, 6.2, "GOLD"), (-30, 28, 5.4, "GOLD"), (31, 30, 6., "AMBER"), (34, 12, 5.4, "GOLD"), (-12, -33, 5.2, "AMBER"), (15, -34, 5.6, "GOLD"), (-33.5, 5, 5., "RUST"), (12, 34, 5.4, "RUST"), (-14, 34, 5.8, "AMBER"))):
        tree(v(x, z), h, getattr(castle, c), 40 + i)
    for i, (x, z, h) in enumerate(((33, -5, 6.), (-24, -34, 5.4), (24, 33.5, 5.))):      # dead ones
        W.r.seed(70 + i); W.branch(v(x, z, -.3), v(.12, .05, 1), h, .42, 4, .19, (.62, .58, .52), .1); W.cbox_solid(v(x, z), .8, 3)
    W.chunk = "bushes"; W.r.seed(12)
    ring = [(R.uniform(-36, 36), R.uniform(-36, 36)) for _ in range(150)]
    for x, z in ring:
        if max(abs(x), abs(z)) > 28.5 and not (22 < x and z < -22) and not (abs(x) < 6 and abs(z) > 28):
            bush(v(x, z), R.uniform(.5, 1.5), getattr(castle, R.choice(("GOLD", "AMBER", "AMBER", "RUST"))))
    W.chunk = "stones"
    for i in range(46):
        g = R.uniform(0, 6.28); d = R.uniform(28.5, 36); x, z = d * math.cos(g) * 1.12, d * math.sin(g) * 1.12
        if max(abs(x), abs(z)) < 36 and abs(x) > 5:
            e = R.uniform(.7, 2.2); W.boulder(v(x, z, -.05), (e * 1.25, e * .8, e), i, (1.15, 1.1, 1.), "swirl")
    for i in range(44):     # low stones along the rim of the pond, no taller than a step
        g = i / 44 * 4; side = int(g); t = (g - side) * 12 - 6; x, z = ((t, -6), (6, t), (-t, 6), (-6, -t))[side]
        if R.random() < .8:
            e = R.uniform(.25, .6); W.boulder(v(14 + x + R.uniform(-.25, .25), -12 + z + R.uniform(-.25, .25), .0), (e * 1.4, e * .45, e), 90 + i, (1., .97, .88), "swirl", solid=False)
    W.chunk = "grass"; W.leaf_n = (0, 1, 0); W.r.seed(21); n = 0
    while n < 3600:
        x, z = R.uniform(-37, 37), R.uniform(-37, 37)
        if 7.6 < x < 20.4 and -18.4 < z < -5.6 or bare(x, z) > .3 or max(abs(x + 15), abs(z - 14)) < 7.6:
            continue
        n += 1; e = R.uniform(.16, .36); W.leaf(v(x, z, e * .38), np.array([R.gauss(0, 1), .15, R.gauss(0, 1)]), e, 3, tone(R.choice(castle.OLIVE), .3, .8), 0.)
    W.leaf_n = None


# The same worn places as `worn` of Ground in scenes/Game.tscn: x, z, radius.
WORN = [(-14, 0, 4.2), (-14.6, 3.2, 2.6), (18, 4.6, 2.8), (0, 0, 3.4), (-5, -.4, 2.6), (-9, 0, 2.6), (0, -7.6, 2.8), (0, -13, 2.4), (0, -18, 2.4), (0, -24, 3.8), (0, -31, 2.8), (0, -35, 3.2), (-10, -10.4, 2.4),
        (10, 9.6, 2.4), (5, 4.6, 2.6), (12, 3.6, 2.4), (4, -16, 2.2), (6.6, -3, 2.2), (-7, 3.4, 2.2), (0, 6, 2.4), (0, 13, 2.4), (0, 20, 2.4), (0, 27, 2.4), (0, 34, 2.8)]


def bare(x, z):
    return max(math.exp(-((x - a) ** 2 + (z - b) ** 2) / (r * r)) for a, b, r in WORN)


def paving():
    W.chunk = "paving"
    castle.slabs([v(-10, -1.6), v(3, -1.4), v(3, 1.4), v(-10, 1.4)], -.045, .5, (.7, 1.1), seed=4, yaw=.1)
    castle.slabs([v(-1.5, -36), v(1.5, -36), v(1.5, -2), v(-1.5, -2)], -.045, .4, (.7, 1.1), seed=6, yaw=.05)
    castle.rubble([v(-9, 0), v(0, 0), v(0, -34)], -.02, 130, 1.5, 11, (.05, .15))


if __name__ == "__main__":
    fresh(11); walls(); camp(); paving(); plants()
    export("arena", "arena")
