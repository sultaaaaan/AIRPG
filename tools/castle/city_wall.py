"""Walls of Valroche. The outer one: gatehouse, three stretches, two towers. The one around
the upper town, Venets: gate, two stretches, a turret, all lower and dressed with more care.

blender --background --python tools/castle/city_wall.py [-- gate wall_a ...]   (or python with the bpy module)
writes assets/castle/city/<name>.glb. The outer face looks to +Z, y = 0 is the ground by the
wall. scripts/world/valroche_wall.gd puts the parts along the plan of the town. Only the
gatehouse carries its own collision, stretches and towers get plain blocks in Godot.
"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kit import BOARD, DARKWOOD, IRON, R, ROOT, UP, W, at, bucket, castle, door, export, fresh, tone, unit, window  # noqa: E402
from props import flame, lathe  # noqa: E402

X, Z = np.array([1., 0, 0]), np.array([0, 0, 1.])
LONG = 12.      # one stretch of wall
HIGH = 7.2      # wall walk above the ground
FACE = 1.7      # half the thickness
DEEP = -1.6     # foundations go below the slope
PALE = (.8, .78, .72)
RAG = (.30, .10, .07)


def v(x, y, z):
    return np.array([x, y, z], float)


def slit(p, t, n, y, h=1.3):
    """Arrow slit with a cross bar and pale stones around it."""
    q = p + n * .012 + UP * y
    for w, k, lift in ((.15, h, 0.), (.46, .15, h * .55)):
        W.quad("dark", [q - t * w / 2 + UP * lift, q + t * w / 2 + UP * lift, q + t * w / 2 + UP * (lift + k), q - t * w / 2 + UP * (lift + k)], [(0, 0)] * 4, (1, 1, 1), n)
    for s in (-1, 1):
        for i in range(4):
            w = .3 if i % 2 else .2
            if i != 2:
                W.box("trim", p + t * s * (.1 if s > 0 else .1 + w) + UP * (y + h * i / 4) if s > 0 else p - t * (.1 + w) + UP * (y + h * i / 4), t * w, n * .05, UP * (h / 4 - .02), tone((1., .97, .87)), bottom=True)
    W.box("trim", p - t * .34 + UP * (y + h), t * .68, n * .08, UP * .2, tone((1., .97, .87)), bottom=True)
    W.box("trim", p - t * .3 + UP * (y - .14), t * .6, n * .1, UP * .14, tone(PALE), bottom=True)


def spire(c, ap, y, rise, lost=.02):
    """Steep eight-sided slate roof laid in courses, narrower towards the tip."""
    rows = 5; low = castle.octagon(c, ap)
    k = lambda i: 1 - .96 * i / rows
    ring = lambda i: [at(c + (at(p, 0) - at(c, 0)) * k(i), y + rise * i / rows + (.12 if i == 0 else 0)) for p in low]
    for i in range(rows):
        a, b = ring(i), ring(i + 1)
        for j in range(8):
            m = (j + 1) % 8; W.tiles(b[j], b[m], a[m], a[j], "slate", lost, solid=False)
    for j in range(8):
        a, b = ring(0)[j], ring(rows)[j]
        for i in range(7):
            W.beam("trim", a + (b - a) * i / 7 + UP * .06, a + (b - a) * (i + .95) / 7 + UP * .06, .17, tone((.5, .48, .46)), .13)
        W.beam("wood", at(low[j], y + .02), at(low[(j + 1) % 8], y + .02), .2, DARKWOOD)
    W.spike(at(c, y + rise * .97), 1.7, .16)


def drum(c, ap, top, slits, roof=0., seed=1, ruin=.35, open_side=None):
    """Eight-sided tower with a sloped foot, brackets and battlements."""
    foot, head = castle.octagon(c, ap), castle.octagon(c, ap + .42)
    W.prism(foot, DEEP, 1.5, "ashlar", None, batter=.32, solid=False); W.band(foot, 1.42, .13, .22, True, PALE)
    W.prism(foot, 1.5, top - .9, "ashlar", None, solid=False); W.prism(head, top - .9, top, "ashlar", "flags", solid=False)
    W.band(foot, top * .55, .1, .2, True); W.band(castle.octagon(c, ap + .2), top - 1.12, .22, .24, True, PALE); W.band(head, top - .16, .12, .2, True)
    for i in range(8):
        a, b = head[i], head[(i + 1) % 8]; out = unit((a + b) / 2 - at(c, 0))
        W.brackets([a, b], top - .5, 1 if np.dot(np.cross(unit(b - a), UP), out) > 0 else -1, .1, .85)
        if i != open_side:
            W.parapet([a, b], top, .8, 1.7, .5, ruin, 1.25, .8, seed * 10 + i, solid=False)
        W.quoins(foot[i], foot[i - 1] - foot[i], foot[(i + 1) % 8] - foot[i], 1.6, top - 1.2, size=.8)
        p, q = foot[i], foot[(i + 1) % 8]
        for y in slits.get(i, ()):
            slit((p + q) / 2, unit(q - p), out, y)
    if roof:
        for p in castle.octagon(c, ap - .1):
            W.beam("wood", at(p, top), at(p, top + 2.3), .24, DARKWOOD)
        inner = castle.octagon(c, ap - .5); W.prism(inner, top, top + 2.25, "dark", None, solid=False)
        spire(c, ap + .85, top + 2.15, roof)


def torch(p, n):
    """Iron basket on an arm."""
    W.beam("iron", p + UP * -.35, p + n * .5 - UP * .02, .05, (1.2, 1.2, 1.2)); W.beam("iron", p, p + n * .55, .06, (1.2, 1.2, 1.2))
    c = p + n * .55
    lathe("iron", c, [(-.05, .05), (.06, .15), (.3, .19)], (.9, .9, .9), 8); lathe("iron", c, [(.28, .2), (.33, .2)], (1.2, 1.2, 1.2), 8)
    flame(c + UP * .22, .13, .6)


def banner(p, t, n, w, h):
    """Faded town colours, torn at the hem."""
    W.beam("wood", p - t * (w / 2 + .15) + n * .16, p + t * (w / 2 + .15) + n * .16, .09, DARKWOOD)
    a, b = p - t * w / 2 + n * .16, p + t * w / 2 + n * .16
    W.cloth(a, b, b - UP * h + n * .14, a - UP * h + n * .1, .04, RAG, .55, 12)
    q = p + n * .27 - UP * h * .4      # a key on the cloth, the sign of Saint Odilia
    for i in range(8):
        g, k = math.pi / 4 * i, math.pi / 4 * (i + 1); W.beam("cloth", q + (t * math.cos(g) + UP * math.sin(g)) * .2, q + (t * math.cos(k) + UP * math.sin(k)) * .2, .06, (.66, .58, .40), .03)
    W.beam("cloth", q - UP * .2, q - UP * .85, .07, (.66, .58, .40), .03)
    for y in (.62, .8):
        W.beam("cloth", q - UP * y, q - UP * y + t * .2, .07, (.66, .58, .40), .03)


def gate():
    """Two unequal towers with the passage between them, 5.2 m wide."""
    W.chunk = "gate"; half, front, back, top = 2.6, 2.2, -2.7, 9.4
    W.arches(v(-3.4, 0, front), v(3.4, 0, front), DEEP, top, [(.8, 6., 3.1, 5.5, .5)], front - back, back=True, n=Z)
    # Second, deeper order around the arch: the stones frame the way in from afar.
    W.arches(v(-3.3, 0, front + .4), v(3.3, 0, front + .4), DEEP, 6.9, [(.35, 6.25, 3.1, 5.95, .5)], .42, n=Z)
    W.box("trim", v(-3.3, 6.9, front), X * 6.6, Z * .52, UP * .2, PALE, bottom=True)
    W.quad("flags", [v(-3.4, top, back), v(3.4, top, back), v(3.4, top, front), v(-3.4, top, front)], [(0, 0), (6.8, 0), (6.8, 4.9), (0, 4.9)], (1, 1, 1), UP)
    W.parapet([v(-2.9, 0, front + .3), v(2.9, 0, front + .3)], top, .8, 1.7, .55, .2, 1.2, .8, 5, corbels=1, solid=False); W.parapet([v(-3.4, 0, back + .2), v(3.4, 0, back + .2)], top, .6, 1.2, .45, .5, seed=6, solid=False)
    # The saint above the way in, small lit windows at her sides.
    W.box("dark", v(-.55, 7.15, front + .005), X * 1.1, Z * .01, UP * 1.7, (1, 1, 1)); W.statue(v(0, 6.95, front + .32), 1.55)
    W.col.clear()   # she stands high above the heads
    for s in (-1, 1):
        window(v(s * 1.75 - .4, 0, front + .3), X, Z, (.12, .68, 7.35, 8.1, 8.3), True, (0, 0))
        W.quad("dark", [v(s * 1.35 - .42, 7.2, front + .01), v(s * 1.35 + .42, 7.2, front + .01), v(s * 1.35 + .42, 8.4, front + .01), v(s * 1.35 - .42, 8.4, front + .01)], [(0, 0)] * 4, (1, 1, 1), Z)
    # Portcullis, drawn up: the points hang above the riders.
    for i in range(9):
        x = -2.4 + i * .6; W.beam("wood", v(x, 3.75, 1.35), v(x, 5.7, 1.35), .13, tone(DARKWOOD)); W.beam("iron", v(x, 3.4, 1.35), v(x, 3.8, 1.35), .07, (1.1, 1.1, 1.1))
    for y in (4.0, 4.6, 5.2):
        W.beam("wood", v(-half, y, 1.35), v(half, y, 1.35), .12, tone(DARKWOOD))
    for s in (-1, 1):   # grooves it runs in
        W.beam("dark", v(s * (half - .01), DEEP, 1.35), v(s * (half - .01), 3.4, 1.35), .2, (1, 1, 1), .06)
    # Oak leaves thrown open into the town.
    for s in (-1, 1):
        a = v(s * (half - .05), 0, back - .05); d = unit(v(s * .16, 0, -1)); n = v(-s, 0, 0); k = 8
        for i in range(k):
            q = a + d * 2.5 * (i + .5) / k; W.beam("wood", q + UP * (.06 + R.uniform(0, .05)), q + UP * (3.0 + 1.9 * math.sqrt((i + .5) / k)), 2.5 / k * .95, tone((.42, .33, .24), .7, 1.1), .12)
        for y in (.55, 1.8, 2.9):
            W.beam("iron", a + n * .08 + UP * y, a + d * 2.45 + n * .08 + UP * y, .04, (1.2, 1.15, 1.1), .13)
        W.beam("wood", a - n * .1 + UP * .3, a + d * 2.4 - n * .1 + UP * 2.9, .12, DARKWOOD, .12)
        W.solid([a, a + d * 2.5, a + d * 2.5 + UP * 4, a + UP * 4], [(0, 1, 2, 3)])
    # Towers: the taller one keeps its roof, the other lost it long ago.
    left, right = v(-5.7, 0, .9), v(5.7, 0, .9)
    drum(left, 2.95, 12.2, {1: (3.2, 8.2), 2: (5.6,), 0: (6.,), 3: (8.4,)}, 6.6, 3, .2)
    drum(right, 2.95, 10.4, {1: (3.2, 7.), 0: (5.4,), 3: (5.4,)}, 0, 4, .75)
    for c, h in ((left, 12.), (right, 10.2)):
        o = castle.octagon(c, 3.); W.solid([at(p, DEEP) for p in o] + [at(p, h) for p in o], [(i, (i + 1) % 8, (i + 1) % 8 + 8, i + 8) for i in range(8)] + [tuple(range(8, 16))])
    for s in (-1, 1):   # jambs of the passage, its vault is out of reach
        W.solid([v(s * half, DEEP, front + .4), v(s * half, DEEP, back), v(s * half, 5.5, back), v(s * half, 5.5, front + .4)], [(0, 1, 2, 3)])
        W.solid([v(s * half, DEEP, back), v(s * 5.6, DEEP, back), v(s * 5.6, 5.5, back), v(s * half, 5.5, back)], [(0, 1, 2, 3)])
        c = v(s * 5.7, 0, .9)
        banner(c + v(-s * .0, 7.3 if s > 0 else 8.1, 2.98), X, Z, 1.15, 3.2)
        torch(v(s * 3.18, 2.75, front + .42), Z)
        # Guards' doors on the town side.
        # A shallow stone porch stands proud of the sloped foot of the tower. The ground rises here.
        z = .9 - 2.95 - .62; o = v(s * 5.7, 0, z)
        for k in (-1, 1):
            W.box("trim", o + X * (.6 if k > 0 else -.95) + UP * -.4, X * .35, Z * .7, UP * 3.2, (1., .97, .87))
        W.box("trim", o - X * 1.1 + UP * 2.8, X * 2.2, Z * .75, UP * .34, (1., .97, .87), bottom=True)
        door(o - X * .6, X, -Z, (0, 1.2, .3, 2.5, 2.8)); W.cbox("trim", o + UP * -.15 - Z * .3, (1.7, .45, .75), 0, PALE)
    # What a watch leaves behind on the town side.
    W.chunk = "watch"
    W.barrel(v(8.0, .2, -2.9), 1.05, .4); W.barrel(v(8.8, .2, -2.6), .95, .38); W.crate(v(3.6, .2, -3.4), .7, .2); bucket(v(7.3, .2, -3.0))
    W.beam("wood", v(-9.4, .75, -3.), v(-7.6, .75, -3.), .36, (.5, .42, .33), .07)
    for x in (-9.2, -7.8):
        W.cbox("trim", v(x, .1, -3.), (.22, .63, .32), 0, PALE)
    for i in range(5):      # spears leaning by the door
        W.beam("wood", v(-4.4 + i * .13, .2, -3.1), v(-4.35 + i * .12, 2.3, -2.75), .035, BOARD); W.beam("iron", v(-4.35 + i * .12, 2.3, -2.75), v(-4.34 + i * .12, 2.62, -2.69), .05, (1.4, 1.4, 1.4), .02)
    castle.rubble([v(6, 0, 4.6), v(9, 0, 3.8)], 0, 60, .6, 5, (.1, .42)); castle.rubble([v(-9, 0, 4.), v(-4, 0, 4.6)], 0, 24, .5, 6, (.08, .24))
    W.chunk = "leaves"
    castle.ivy(v(7.2, .1, 3.75), unit(v(1, 0, -.6)), UP, 1.9, 7.4, 420, castle.IVY + castle.RUST[:2], .34, unit(v(.5, 0, 1)))
    castle.ivy(v(-7.8, .1, -1.2), unit(v(1, 0, -1)), UP, 1.4, 4.6, 200, castle.IVY, .32, unit(v(-1, 0, -1)))


def wall(kind):
    """Twelve metres of the outer wall. a is sound, b wears a timber gallery, c is crumbling."""
    W.chunk = "wall"; e = LONG / 2; seed = "abc".index(kind) + 1; ruin = (.15, .3, .9)[seed - 1]
    W.box("ashlar", v(-e, DEEP, -FACE), X * LONG, Z * FACE * 2, UP * (HIGH - DEEP), uv=(R.random() * 8,), top="flags")
    a, b = v(-e, 0, FACE), v(e, 0, FACE)
    W.quad("ashlar", [v(-e, DEEP, FACE + .45), v(e, DEEP, FACE + .45), v(e, 1.5, FACE), v(-e, 1.5, FACE)], [(0, DEEP), (LONG, DEEP), (LONG, 1.5), (0, 1.5)], (.95, .94, .9), Z)
    W.band([a, b], 1.42, .12, .22, col=PALE); W.band([a, b], HIGH - 2.2, .08, .16)
    W.parapet([v(-e, 0, FACE + .08), v(e, 0, FACE + .08)], HIGH, .85, 1.75, .55, ruin, 1.5, .95, 20 + seed, solid=False, corbels=1)
    W.parapet([v(-e, 0, -FACE + .2), v(e, 0, -FACE + .2)], HIGH, .4, .55, .35, ruin, 2.4, .8, 30 + seed, solid=False)
    # The pier at one end covers the joint with the next stretch.
    castle.buttress(v(e, 0, FACE), X, Z, 1.3, DEEP, ((1.05, 2.9), (.6, 5.3))); castle.buttress(v(0, 0, FACE), X, Z, .9, DEEP, ((.75, 2.3), (.4, 4.3)))
    castle.buttress(v(e, 0, -FACE), X, -Z, 1.2, DEEP, ((.55, 4.9),))
    for x in (-3.1, 3.):
        slit(v(x, 0, FACE), X, Z, 3.1)
    if kind == "b":     # gallery of planks hung out over the ditch
        x0, x1 = -4.9, .1; y = HIGH + .1; out = FACE + 1.75
        for i in range(6):
            x = x0 + .1 + (x1 - x0 - .2) * i / 5
            W.beam("wood", v(x, y - .1, FACE - .4), v(x, y - .1, out + .1), .17, DARKWOOD); W.beam("wood", v(x, y - 1.7, FACE + .02), v(x, y - .2, out - .1), .13, DARKWOOD); W.beam("wood", v(x, y - .1, out), v(x, y + 2.1, out), .15, DARKWOOD)
        for i in range(20):
            x = x0 + (x1 - x0) * (i + .5) / 20
            if i not in (6, 13):
                W.beam("wood", v(x, y + R.uniform(-.25, .05), out + .1), v(x, y + (1.25 if i % 5 in (2, 3) else 1.9), out + .1), .24, tone(BOARD, .6, 1.05), .05)
        for i in range(5):
            W.beam("wood", v(x0, y + .02, FACE + .4 + i * .3), v(x1, y + .02, FACE + .4 + i * .3), .28, tone(BOARD, .6, 1.), .06)
        W.tiles(v(x0 - .2, y + 2.95, FACE - .5), v(x1 + .2, y + 2.95, FACE - .5), v(x1 + .2, y + 1.95, out + .45), v(x0 - .2, y + 1.95, out + .45), "board", .05, solid=False)
        for x in (x0 + .1, (x0 + x1) / 2, x1 - .1):
            W.beam("wood", v(x, HIGH, FACE - .45), v(x, y + 2.85, FACE - .45), .16, DARKWOOD)
    if kind == "c":
        castle.rubble([v(-4, 0, FACE + 1.3), v(3, 0, FACE + 1.3)], .0, 90, .8, 8, (.12, .5))
        W.chunk = "leaves"; castle.ivy(v(2.9, .1, FACE + .05), X, UP, 2.4, 7.6, 460, castle.IVY + castle.RUST[:2], .36, Z); castle.ivy(v(-3.6, 0, -FACE - .03), X, UP, 1.8, 5.2, 260, castle.IVY + castle.OLIVE[:2], .34, -Z)
    if kind == "a":
        castle.rubble([v(-5, 0, FACE + 1.), v(5, 0, FACE + 1.)], .0, 22, .4, 9, (.08, .22))


def tower(kind):
    W.chunk = "tower"; c = v(0, 0, .5)
    if kind == "a":
        drum(c, 3.3, 10.6, {1: (3.2, 7.4), 0: (5.4,), 2: (5.4,)}, 0, 7, .5)
        W.barrel(v(-1.3, 10.6, -.4), .9, .36); W.crate(v(1.2, 10.6, -.6), .7, .3)
        W.chunk = "leaves"; castle.ivy(v(2.6, .1, 2.9), unit(v(1, 0, -1)), UP, 1.7, 7., 340, castle.IVY + castle.RUST[:2], .34, unit(v(1, 0, 1)))
    else:
        drum(c, 3.3, 10.9, {1: (3.2, 7.6), 0: (5.4,), 2: (5.4,)}, 7., 8, .25)


def pinnacle(p, y, w=.34, h=2.):
    """Slim stone needle on a square foot."""
    W.cbox("trim", at(p, y), (w * 1.9, .5, w * 1.9), 0, PALE); W.cbox("trim", at(p, y + .5), (w * 2.3, .12, w * 2.3), 0, (.95, .92, .84))
    W.spike(at(p, y + .6), h, w)


def grille(a, d, w, n):
    """Leaf of an iron gate, a is the hinge at the ground, d the way it hangs."""
    k = 9; top = lambda i: 3.0 + 1.3 * i / k
    for i in range(k + 1):
        q = a + d * w * i / k; W.beam("iron", q + UP * .12, q + UP * top(i), .055, (1.2, 1.2, 1.2)); W.beam("iron", q + UP * top(i), q + UP * (top(i) + .3), .1, (1.4, 1.4, 1.4), .03)
    for y in (.2, 1.5, 2.75):
        W.beam("iron", a + UP * y, a + d * w + UP * y, .07, (1.1, 1.1, 1.1), .1)
    for i in range(k):      # rings between the bars
        q = a + d * w * (i + .5) / k + UP * 1.68; r = w / k * .42
        for j in range(8):
            g, m = math.pi / 4 * j, math.pi / 4 * (j + 1); W.beam("iron", q + (d * math.cos(g) + UP * math.sin(g)) * r, q + (d * math.cos(m) + UP * math.sin(m)) * r, .03, (1.4, 1.4, 1.4))
    W.solid([a, a + d * w, a + d * w + UP * 4, a + UP * 4], [(0, 1, 2, 3)])


def crown_wall(kind):
    """Eight metres of the inner wall: blind pointed niches between piers with needles."""
    W.chunk = "wall"; e, face, top = 4., 1.05, 5.2; seed = "ab".index(kind)
    W.box("ashlar", v(-e, DEEP, -face - .2), X * 8, Z * (2 * face + .2), UP * (top - DEEP), uv=(R.random() * 8,), top="flags")
    a, b = v(-e, 0, face + .28), v(e, 0, face + .28)
    W.box("ashlar", v(-e, DEEP, face), X * 8, Z * .45, UP * (1.1 - DEEP), uv=(R.random() * 8,)); W.band([v(-e, 0, face + .4), v(e, 0, face + .4)], 1.05, .09, .18, col=PALE)
    W.arches(a, b, 1.2, top, [(s, s + 1.75, 2.9, 4.35, .8) for s in (.72, 3.12, 5.52)], .28, n=Z)
    if kind == "b":
        W.statue(v(0, 1.2, face + .14), 1.7); W.col.clear()
    W.band([a, b], top - .3, .14, .3, col=PALE); W.band([v(-e, 0, -face - .2), v(e, 0, -face - .2)], top - .3, .1, .22, col=PALE); W.band([v(-e, 0, -face - .2), v(e, 0, -face - .2)], .3, .12, .2, col=PALE)
    W.parapet([a - Z * .1, b - Z * .1], top, .55, 1.15, .42, (.12, .5)[seed], .85, .6, 40 + seed, solid=False)
    castle.buttress(v(e, 0, face), X, Z, .8, DEEP, ((1.0, 2.6), (.62, 4.7))); castle.buttress(v(e, 0, -face - .2), X, -Z, .8, DEEP, ((.5, 4.4),))
    W.cbox("ashlar", v(e, top - .4, face + .1), (.8, 1.5, .8), 0, (.95, .95, .92)); pinnacle(v(e, 0, face + .1), top + 1.1)
    if kind == "b":
        W.chunk = "leaves"; castle.ivy(v(2.9, .1, face + .32), X, UP, 1.3, 5., 260, castle.IVY + castle.RUST[:2], .32, Z)


def crown_tower():
    """Slim turret of the inner wall."""
    W.chunk = "tower"; c = v(0, 0, .1)
    drum(c, 1.75, 7.6, {1: (2.6, 5.4), 0: (4.,), 2: (4.,)}, 5.2, 9, .1)


def crown_gate():
    """The way into the upper town: one pointed arch under a steep gable between two turrets."""
    W.chunk = "gate"; half, front, back = 2.55, 1.15, -1.25; top = 7.
    W.arches(v(-3.3, 0, front), v(3.3, 0, front), DEEP, top, [(.75, 5.85, 3., 5.75, .85)], front - back, back=True, n=Z)
    W.arches(v(-3.3, 0, front + .35), v(3.3, 0, front + .35), DEEP, 6.5, [(.4, 6.2, 3., 6.05, .85)], .37, n=Z)
    W.quad("flags", [v(-3.3, top, back), v(3.3, top, back), v(3.3, top, front), v(-3.3, top, front)], [(0, 0), (6.6, 0), (6.6, 2.4), (0, 2.4)], (1, 1, 1), UP)
    # Gable of ashlar with a round eye, needles climbing its edges.
    peak = v(0, 11.6, 0); z0, z1 = front - .55, front + .1
    for z, n in ((z1, Z), (z0, -Z)):
        W.quad("ashlar", [v(-3.1, top, z), v(3.1, top, z), v(0, 11.4, z)], [(0, 0), (6.2, 0), (3.1, 4.4)], (1, 1, 1), n)
    for s in (-1, 1):
        a, b = v(s * 3.25, top - .1, (z0 + z1) / 2), v(0, 11.5, (z0 + z1) / 2)
        for i in range(8):
            W.beam("trim", a + (b - a) * i / 8, a + (b - a) * (i + .96) / 8, .82, tone(PALE), .24)
            if 0 < i < 8:
                W.spike(a + (b - a) * i / 8 + UP * .1, .62, .1)
    W.spike(peak - UP * .1 + Z * (z0 + z1) / 2, 2.2, .2)
    o = v(0, 8.75, z1 + .02); ring = lambda r, i: o + (X * math.cos(math.pi * i / 10) + UP * math.sin(math.pi * i / 10)) * r
    W.quad("lamp", [ring(.95, i) for i in range(20)], [(0, 0)] * 20, (1, 1, 1), Z)
    for i in range(20):
        W.beam("trim", ring(1.03, i), ring(1.03, i + 1), .2, tone((1., .97, .87)), .26)
        if i % 2 == 0:      # tracery: six petals would be too thin here, spokes and a heart read well
            W.beam("trim", ring(.36, i), ring(.97, i), .07, PALE); W.beam("trim", ring(.36, i), ring(.36, i + 2), .08, PALE)
    W.band([v(-3.3, 0, front + .4), v(3.3, 0, front + .4)], 6.5, .1, .24, col=PALE)
    for s in (-1, 1):
        c = v(s * 4.55, 0, 0)
        drum(c, 1.55, 9.6, {1: (6.9,)}, 6.4, 11 + s, .05)
        o8 = castle.octagon(c, 1.6); W.solid([at(p, DEEP) for p in o8] + [at(p, 9.5) for p in o8], [(i, (i + 1) % 8, (i + 1) % 8 + 8, i + 8) for i in range(8)])
        W.box("ashlar", v(s * 6.1 - .6, DEEP, -1.25), X * 1.2, Z * 2.5, UP * (5.3 - DEEP), uv=(R.random() * 8,), top="flags"); W.solid([v(s * 5.4, DEEP, z) for z in (-1.3, 1.3)] + [v(s * 6.8, DEEP, z) for z in (1.3, -1.3)] + [v(s * 5.4, 5.3, z) for z in (-1.3, 1.3)] + [v(s * 6.8, 5.3, z) for z in (1.3, -1.3)], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
        # A mourner on a bracket at the height of the eyes of a rider, a torch below the arch.
        q = v(s * 4.55, 3.1, 1.62); W.cbox("trim", q - UP * .3 + Z * .3, (1.0, .3, .85), 0, PALE, bottom=True); W.cbox("trim", q - UP * .6 + Z * .15, (.6, .3, .5), 0, PALE, bottom=True)
        W.statue(q + Z * .28, 1.9)
        W.beam("trim", q + UP * 2.5, q + UP * 2.5 + Z * .85, .95, PALE, .16); W.spike(q + UP * 2.55 + Z * .45, 1.2, .3)
        torch(v(s * 3.05, 2.6, front + .36), Z)
        W.solid([v(s * half, DEEP, front + .4), v(s * half, DEEP, back), v(s * half, 5.5, back), v(s * half, 5.5, front + .4)], [(0, 1, 2, 3)])
        grille(v(s * (half - .02), 0, back - .05), unit(v(s * .12, 0, -1)), 2.35, v(-s, 0, 0))
    W.chunk = "leaves"; castle.ivy(v(5.9, .1, 1.3), X, UP, 1.1, 5.2, 260, castle.IVY + castle.RUST[:2], .32, Z)


PARTS = {"gate": gate, "wall_a": lambda: wall("a"), "wall_b": lambda: wall("b"), "wall_c": lambda: wall("c"), "tower_a": lambda: tower("a"), "tower_b": lambda: tower("b"),
         "crown_gate": crown_gate, "crown_a": lambda: crown_wall("a"), "crown_b": lambda: crown_wall("b"), "crown_tower": crown_tower}

if __name__ == "__main__":
    (ROOT / "assets/castle/city").mkdir(exist_ok=True)
    asked = [k for k in sys.argv[1:] if k in PARTS] or list(PARTS)
    for name in asked:
        fresh(sum(map(ord, name))); PARTS[name]()
        if not name.endswith("gate"):
            W.col.clear()
        export(name, folder="assets/castle/city")
