"""Walls of Valroche. The outer one: two gatehouses, three stretches, two towers. The one around
the upper town, Venets: gate, two stretches, a turret, all lower and dressed with more care.

blender --background --python tools/castle/city_wall.py [-- gate wall_a ...]   (or python with the bpy module)
writes assets/castle/city/<name>.glb. The outer face looks to +Z, y = 0 is the ground by the
wall. scripts/world/valroche_wall.gd puts the parts along the plan of the town. Gatehouses,
outer towers and the stairs carry their own collision, the rest gets plain blocks in Godot.
"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kit import BOARD, DARKWOOD, IRON, R, ROOT, UP, W, at, bucket, castle, door, export, fresh, log, tone, unit, window  # noqa: E402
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


def drum(c, ap, top, slits, roof=0., seed=1, ruin=.35, open_side=None, walk=False):
    """Eight-sided tower with a sloped foot, brackets and battlements. walk lets the wall walk pass through."""
    foot, head = castle.octagon(c, ap), castle.octagon(c, ap + .42)
    W.prism(foot, DEEP, 1.5, "ashlar", None, batter=.32, solid=False); W.band(foot, 1.42, .13, .22, True, PALE)
    if walk:
        passage(c, ap, foot, top)
    else:
        W.prism(foot, 1.5, top - .9, "ashlar", None, solid=False)
    W.prism(head, top - .9, top, "ashlar", "flags", solid=False)
    W.band(foot, 6.2 if walk else top * .55, .1, .2, True); W.band(castle.octagon(c, ap + .2), top - 1.12, .22, .24, True, PALE); W.band(head, top - .16, .12, .2, True)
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


def passage(c, ap, foot, top):
    """Upper half of a wall tower: two arched doorways and a corridor between them at the height of the walk."""
    W.prism(foot, 1.5, HIGH, "ashlar", None, solid=False); y1 = top - .9; near, far = v(0, 0, -1.15), v(0, 0, 1.25); end = ap - .5
    for i in range(8):
        a, b = foot[i], foot[(i + 1) % 8]; m = (a + b) / 2 - at(c, 0); out = unit(m); t = unit(b - a); l = np.linalg.norm(b - a)
        if abs(out[0]) < .9:
            W.quad("ashlar", [at(a, HIGH), at(b, HIGH), at(b, y1), at(a, y1)], [(0, HIGH), (l, HIGH), (l, y1), (0, y1)], (1, 1, 1), out); continue
        s = np.dot(v(0, 0, .05) - v(0, 0, a[2]), t); W.arches(a, b, HIGH, y1, [(s - .62, s + .62, HIGH + 1.55, HIGH + 2.15, .5)], .5, back=True, n=out)
        for z in (-.57 - 0, .67):      # the jambs, so that nobody slips past the opening
            e = 1 if z > 0 else -1; x = c[0] + out[0] * ap
            W.solid([v(x, HIGH, z), v(x, y1, z), v(x, y1, z + e * 1.1), v(x, HIGH, z + e * 1.1)], [(0, 1, 2, 3)]); W.solid([v(x, HIGH, z), v(x, y1, z), v(x - out[0] * .55, y1, z), v(x - out[0] * .55, HIGH, z)], [(0, 1, 2, 3)])
    for o, n in ((near, Z), (far, -Z)):
        q = [o - X * end + UP * HIGH, o + X * end + UP * HIGH, o + X * end + UP * y1, o - X * end + UP * y1]
        W.quad("ashlar", q, [(0, 0), (2 * end, 0), (2 * end, y1 - HIGH), (0, y1 - HIGH)], (.9, .9, .88), n); W.solid(q, [(0, 1, 2, 3)])
    W.quad("flags", [v(-ap, HIGH + .015, -1.15), v(ap, HIGH + .015, -1.15), v(ap, HIGH + .015, 1.25), v(-ap, HIGH + .015, 1.25)], [(0, 0), (6, 0), (6, 2.4), (0, 2.4)], (.9, .9, .88), UP)
    W.quad("wood", [v(-end, y1 - .02, -1.15), v(end, y1 - .02, -1.15), v(end, y1 - .02, 1.25), v(-end, y1 - .02, 1.25)], [(0, 0), (6, 0), (6, 2.4), (0, 2.4)], (.3, .26, .22), -UP)
    for i in range(5):
        x = -end + 2 * end * (i + .5) / 5; W.beam("wood", v(x, y1 - .12, -1.15), v(x, y1 - .12, 1.25), .2, tone(DARKWOOD))
    W.beam("wood", v(-1.9, HIGH + 1.15, -1.), v(-.1, HIGH + 1.15, -1.), .08, DARKWOOD)     # spears on a rack, a torch opposite
    for i in range(4):
        x = -1.7 + i * .45; W.beam("wood", v(x, HIGH, -.82), v(x, HIGH + 1.75, -1.05), .035, BOARD); W.beam("iron", v(x, HIGH + 1.75, -1.05), v(x, HIGH + 2.02, -1.08), .05, (1.4, 1.4, 1.4), .02)
    torch(v(0, HIGH + 1.5, 1.25), -Z * .7)
    o8 = castle.octagon(c, ap + .05); W.solid([at(p, DEEP) for p in o8] + [at(p, HIGH) for p in o8], [(i, (i + 1) % 8, (i + 1) % 8 + 8, i + 8) for i in range(8)] + [tuple(range(8, 16))])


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
    """Twelve metres of the outer wall. a is sound, b wears a timber gallery, c is crumbling, d has stairs from the town."""
    W.chunk = "wall"; e = LONG / 2; seed = "abcd".index(kind) + 1; ruin = (.15, .3, .9, .1)[seed - 1]
    W.box("ashlar", v(-e, DEEP, -FACE), X * LONG, Z * FACE * 2, UP * (HIGH - DEEP), uv=(R.random() * 8,), top="flags")
    a, b = v(-e, 0, FACE), v(e, 0, FACE)
    W.quad("ashlar", [v(-e, DEEP, FACE + .45), v(e, DEEP, FACE + .45), v(e, 1.5, FACE), v(-e, 1.5, FACE)], [(0, DEEP), (LONG, DEEP), (LONG, 1.5), (0, 1.5)], (.95, .94, .9), Z)
    W.band([a, b], 1.42, .12, .22, col=PALE); W.band([a, b], HIGH - 2.2, .08, .16)
    W.parapet([v(-e, 0, FACE + .08), v(e, 0, FACE + .08)], HIGH, .85, 1.75, .55, ruin, 1.5, .95, 20 + seed, solid=False, corbels=1)
    W.parapet([v(-e, 0, -FACE + .2), v(4.4 if kind == "d" else e, 0, -FACE + .2)], HIGH, .4, .55, .35, ruin, 2.4, .8, 30 + seed, solid=False)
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
    if kind == "d":
        W.col.clear(); z0, z1, x0, x1 = -FACE - 1.65, -FACE, -5.3, 4.6
        W.stair(v(x1, HIGH, z0), v(x1, HIGH, z1), v(x0, 0, z1), v(x0, 0, z0), 40)
        W.box("ashlar", v(x1, DEEP, z0), X * (e - x1), Z * (z1 - z0), UP * (HIGH - DEEP), top="flags", solid=True); W.band([v(x1, 0, z0), v(e, 0, z0)], HIGH - .3, .1, .22, col=PALE)
        W.parapet([v(x1 - .1, 0, z0 + .16), v(e - .15, 0, z0 + .16), v(e - .15, 0, z1)], HIGH, .75, .75, .3, 0, 9., .1, 44, solid=False)
        W.solid([v(x1, HIGH, z0 + .1), v(e - .1, HIGH, z0 + .1), v(e - .1, HIGH + 1.1, z0 + .1), v(x1, HIGH + 1.1, z0 + .1)], [(0, 1, 2, 3)]); W.solid([v(e - .1, HIGH, z0), v(e - .1, HIGH, z1), v(e - .1, HIGH + 1.1, z1), v(e - .1, HIGH + 1.1, z0)], [(0, 1, 2, 3)])
        W.solid([v(x0, 0, z0 + .06), v(x1, HIGH, z0 + .06), v(x1, HIGH + 1., z0 + .06), v(x0, 1., z0 + .06)], [(0, 1, 2, 3)])
        for i in range(5):      # iron rail over the drop
            f = (i + .4) / 5; q = v(x0 + (x1 - x0) * f, HIGH * f, z0 + .02); W.beam("iron", q, q + UP * 1.05, .06, (1.1, 1.1, 1.1))
        W.beam("iron", v(x0 + .8, HIGH * .08 + 1.05, z0 + .02), v(x1, HIGH + 1.0, z0 + .02), .055, (1.2, 1.2, 1.2))
    if kind == "a":
        castle.rubble([v(-5, 0, FACE + 1.), v(5, 0, FACE + 1.)], .0, 22, .4, 9, (.08, .22))


def tower(kind):
    W.chunk = "tower"; c = v(0, 0, .5)
    if kind == "a":
        drum(c, 3.3, 10.6, {1: (3.2, 7.4), 0: (5.4,), 2: (5.4,)}, 0, 7, .5, walk=True)
        W.barrel(v(-1.3, 10.6, -.4), .9, .36); W.crate(v(1.2, 10.6, -.6), .7, .3)
        W.chunk = "leaves"; castle.ivy(v(2.6, .1, 2.9), unit(v(1, 0, -1)), UP, 1.7, 7., 340, castle.IVY + castle.RUST[:2], .34, unit(v(1, 0, 1)))
    else:
        drum(c, 3.3, 10.9, {1: (3.2, 7.6), 0: (5.4,), 2: (5.4,)}, 7., 8, .25, walk=True)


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


def antlers(p, w, n=Z):
    """Skull with branching horns, w wide, on a board."""
    W.cbox("wood", p - UP * .35 + n * .04, (.5, .9, .08), 0, DARKWOOD)
    W.box("trim", p + n * .08 - X * .13 - UP * .3, X * .26, n * .22, UP * .55, (1.1, 1.04, .88), bottom=True); W.box("trim", p + n * .1 - X * .08 - UP * .55, X * .16, n * .2, UP * .3, (1.05, .98, .82), bottom=True)
    for s in (-1, 1):
        W.quad("dark", [p + n * .305 + X * (s * .08 + a) + UP * b for a, b in ((-.04, -.02), (.04, -.02), (.04, .07), (-.04, .07))], [(0, 0)] * 4, (1, 1, 1), n)
        path = [p + n * .2 + X * s * w * x + UP * w * y + n * z for x, y, z in ((.04, .1, 0), (.2, .22, .1), (.38, .42, .16), (.47, .68, .12), (.46, .9, 0))]
        for a, b, k in zip(path, path[1:], (.1, .085, .07, .05)):
            W.beam("trim", a, b, k, (.95, .87, .7))
        for q, d in ((path[1], v(s * .05, .3, .2)), (path[2], v(s * .28, .16, .1)), (path[2], v(-s * .04, .34, .1)), (path[3], v(s * .26, .2, 0)), (path[3], v(-s * .16, .24, .08))):
            W.beam("trim", q, q + d * w * .75, .045, (.98, .9, .74))


def forest_gate():
    """The way to the Black Forest: a squat stone base, a hall of black timber hung out over it,
    a steep board roof and the trophies of the hunters. Passage as wide as in the other gate."""
    W.chunk = "gate"; half, front, back, top, wide = 2.6, 2.2, -2.7, 7.2, 8.6
    W.arches(v(-wide, 0, front), v(wide, 0, front), DEEP, top, [(wide - half, wide + half, 3.1, 5.4, .5)], front - back, back=True, n=Z)
    W.arches(v(-3.6, 0, front + .4), v(3.6, 0, front + .4), DEEP, 6.5, [(.65, 6.55, 3.1, 5.85, .5)], .42, n=Z)
    W.box("trim", v(-3.6, 6.5, front), X * 7.2, Z * .52, UP * .2, PALE, bottom=True)
    for s in (-1, 1):
        W.box("ashlar", v(s * wide - .2, DEEP, back), X * .4, Z * (front - back), UP * (top - DEEP), uv=(R.random() * 8,))
        for x in (4.6, 8.3):    # stepped piers carry the hall
            castle.buttress(v(s * x, 0, front), X, Z, 1.2, DEEP, ((1.15, 3.), (.7, 6.1)))
        slit(v(s * 6.45, 0, front), X, Z, 3.4, 1.5)
        castle.buttress(v(s * 8.2, 0, back), X, -Z, 1.1, DEEP, ((.55, 5.),))
        W.solid([v(s * half, DEEP, front + .4), v(s * half, DEEP, back), v(s * half, 5.5, back), v(s * half, 5.5, front + .4)], [(0, 1, 2, 3)])
        W.solid([v(s * half, DEEP, front + .4), v(s * 9.2, DEEP, front + .9), v(s * 9.2, 12, front + .9), v(s * half, 5.5, front + .4)], [(0, 1, 2, 3)])
        W.solid([v(s * half, DEEP, back), v(s * 9.2, DEEP, back), v(s * 9.2, 12, back), v(s * half, 5.5, back)], [(0, 1, 2, 3)])
        W.solid([v(s * 9.2, DEEP, back), v(s * 9.2, DEEP, front + .9), v(s * 9.2, 12, front + .9), v(s * 9.2, 12, back)], [(0, 1, 2, 3)])
    W.band([v(-wide, 0, front), v(wide, 0, front)], top - .28, .12, .26, col=PALE); W.band([v(-wide, 0, back), v(wide, 0, back)], top - .28, .12, .26, col=PALE)
    # Hall of the watch. Joists reach out over the stone, braces under them.
    y0, y1, a, z0, z1 = top + .1, top + 3.1, 9.2, back - .7, front + 1.
    for i in range(12):
        x = -8.9 + 17.8 * i / 11
        W.beam("wood", v(x, y0, z0 - .25), v(x, y0, z1 + .25), .3, tone(DARKWOOD))
        for z, n in ((front, 1), (back, -1)):
            W.beam("wood", v(x, y0 - 1.15, z + n * .02), v(x, y0 - .1, z + n * (.9 if n > 0 else .6)), .19, tone(DARKWOOD))
    W.box("wood", v(-a, y0 + .1, z0), X * 2 * a, Z * (z1 - z0), UP * .1, tone(BOARD), bottom=True)
    for z, n in ((z1, 1.), (z0, -1.)):
        W.quad("dark", [v(-a, y0, z - n * .14), v(a, y0, z - n * .14), v(a, y1, z - n * .14), v(-a, y1, z - n * .14)], [(0, 0)] * 4, (1, 1, 1), Z * n)
        for i in range(60):     # upright planks, loopholes left between the posts
            x = -a + 2 * a * (i + .5) / 60; hole = i % 10 in (4, 5)
            for lo, hi in (((y0 + .1, y0 + 1.15), (y0 + 2.2, y1)) if hole else ((y0 + .1, y1),)):
                W.beam("wood", v(x, lo - R.uniform(0, .1) * (lo < y0 + 1), z), v(x, hi, z), 2 * a / 60 * .96, tone(BOARD, .55, .95), .07)
        for i in range(7):
            x = -a + 2 * a * i / 6; W.beam("wood", v(x, y0 - .3, z + n * .08), v(x, y1 + .1, z + n * .08), .3, DARKWOOD)
            if i < 6:
                m = x + a / 3; W.beam("wood", v(x, y0 + .2, z + n * .07), v(x + .85, y0 + 1.1, z + n * .07), .15, DARKWOOD); W.beam("wood", v(x + a / 3, y0 + .2, z + n * .07), v(x + a / 3 - .85, y0 + 1.1, z + n * .07), .15, DARKWOOD)
                W.beam("wood", v(m - .55, y0 + 2.22, z + n * .1), v(m + .55, y0 + 2.22, z + n * .1), .12, DARKWOOD)
                q = v(m, y0 + 2.2, z + n * .1); W.quad("wood", [q - X * .42, q + X * .42, q + X * .42 + v(0, -.55, n * .75), q - X * .42 + v(0, -.55, n * .75)], [(0, 0), (.8, 0), (.8, .9), (0, .9)], (.4, .34, .27), v(0, 1, n * .6)); W.quad("wood", [q - X * .42, q + X * .42, q + X * .42 + v(0, -.55, n * .75), q - X * .42 + v(0, -.55, n * .75)], [(0, 0), (.8, 0), (.8, .9), (0, .9)], (.25, .21, .17), v(0, -1, -n * .6))
        for y in (y0 + 1.15, y1):
            W.beam("wood", v(-a - .1, y, z + n * .08), v(a + .1, y, z + n * .08), .2, DARKWOOD)
    mid, peak = (z0 + z1) / 2, y1 + 4.9
    for s in (-1, 1):
        W.quad("dark", [v(s * (a - .12), y0, z0), v(s * (a - .12), y0, z1), v(s * (a - .12), y1, z1), v(s * (a - .12), peak, mid), v(s * (a - .12), y1, z0)], [(0, 0)] * 5, (1, 1, 1), X * s)
        for i in range(19):
            z = z0 + (z1 - z0) * (i + .5) / 19; W.beam("wood", v(s * a, y0 - R.uniform(0, .12), z), v(s * a, y1 + (peak - y1) * (1 - abs(z - mid) / ((z1 - z0) / 2)), z), (z1 - z0) / 19 * .95, tone(BOARD, .55, .95), .07)
        W.beam("wood", v(s * (a + .08), y1, z0 - .1), v(s * (a + .08), y1, z1 + .1), .24, DARKWOOD); W.beam("wood", v(s * (a + .08), y1, mid), v(s * (a + .08), peak, mid), .22, DARKWOOD)
        for z in (z0, z1):      # rafters cross above the ridge like horns
            d = v(0, peak - y1, mid - z); W.beam("wood", v(s * (a + .5), y1, z) - d * .13, v(s * (a + .5), y1, z) + d * 1.2, .24, DARKWOOD, .3)
    over = .13; low = lambda z: v(0, y1 - (peak - y1) * over, z + (z - mid) * over)
    for z in (z0, z1):
        W.tiles(v(-a - .5, peak, mid), v(a + .5, peak, mid), low(z) + X * (a + .5), low(z) - X * (a + .5), "board", .03, solid=False)
    W.beam("wood", v(-a - .6, peak + .06, mid), v(a + .6, peak + .06, mid), .26, DARKWOOD)
    # A louvre with a cold bell on the ridge, a gable for the hoist above the way in.
    for x in (-.6, .6):
        for z in (mid - .6, mid + .6):
            W.beam("wood", v(x, peak - 1.1, z), v(x, peak + 1.7, z), .18, DARKWOOD)
    c = v(0, 0, mid); W.quad("dark", [v(-.5, peak - .4, mid), v(.5, peak - .4, mid), v(.5, peak + .1, mid), v(-.5, peak + .1, mid)], [(0, 0)] * 4, (1, 1, 1), Z)
    lathe("iron", at(c, peak + .55), [(0, .36), (.14, .3), (.5, .2), (.62, .05)], (1.1, 1., .8), 10); W.beam("wood", v(-.6, peak + 1.3, mid), v(.6, peak + 1.3, mid), .14, DARKWOOD)
    r = [v(-1, peak + 1.6, mid - 1), v(1, peak + 1.6, mid - 1), v(1, peak + 1.6, mid + 1), v(-1, peak + 1.6, mid + 1)]; tip = v(0, peak + 4.1, mid)
    for i in range(4):
        W.tiles(tip, tip + (r[(i + 1) % 4] - r[i]) * .02, r[(i + 1) % 4], r[i], "board", .0, solid=False)
    W.spike(tip - UP * .15, 1.3, .13)
    g = z1 + .75; ridge, eave = y1 + 3.0, y1 + .2
    for s in (-1, 1):
        W.tiles(v(0, ridge, g + .3), v(0, ridge, mid + 1.), v(s * 2.2, eave - .2, mid + 1.), v(s * 2.2, eave - .2, g + .3), "board", .02, solid=False)
        W.beam("wood", v(s * 2.25, eave - .3, g + .2), v(-s * .18, ridge + .25, g + .2), .22, DARKWOOD, .26); W.beam("wood", v(s * 1.8, y0 - .1, g - .1), v(s * 1.8, eave, g - .1), .28, DARKWOOD); W.beam("wood", v(s * 1.8, y0 - 1.2, front + .5), v(s * 1.8, y0, g), .22, DARKWOOD)
    W.quad("dark", [v(-1.8, y0, g - .16), v(1.8, y0, g - .16), v(1.8, eave, g - .16), v(0, ridge - .1, g - .16), v(-1.8, eave, g - .16)], [(0, 0)] * 5, (1, 1, 1), Z)
    for i in range(12):
        x = -1.8 + 3.6 * (i + .5) / 12; W.beam("wood", v(x, y0 - R.uniform(0, .15), g - .1), v(x, eave + (ridge - eave) * (1 - abs(x) / 1.95), g - .1), .285, tone(BOARD, .55, .95), .07)
    for x in (-1.8, 1.8):
        W.quad("wood", [v(x, y0, z1), v(x, y0, g), v(x, eave, g), v(x, eave, z1)], [(0, 0), (.8, 0), (.8, 3), (0, 3)], (.35, .3, .25), X * x)
    antlers(v(0, y0 + 1.7, g), 2.5)
    for s in (-1, 1):
        window(v(s * 1.18 - .3, 0, g - .02), X, Z, (.05, .55, y0 + .5, y0 + 1.25, y0 + 1.45), True, (0, 0))
        antlers(v(s * 4.6, 5.4, front + .72), 1.25)
        o = v(s * 6.45, y0 - .55, z1 + .2)      # hides hung to dry under the hall
        W.beam("wood", o - X * .95, o + X * .95, .08, DARKWOOD); W.cloth(o - X * .75, o + X * .75, o + X * .5 - UP * 1.9, o - X * .5 - UP * 1.7, .06, (.30, .20, .13) if s > 0 else (.24, .22, .2), .7, 10)
        torch(v(s * 3.18, 2.75, front + .42), Z)
        # Sharpened logs lean out along the foot of the wall.
        for i in range(9):
            x = s * (5.4 + i * .42 + R.uniform(-.06, .06)); W.beam("wood", v(x, -.5, front + 1.5), v(x + R.uniform(-.1, .1), 1.75 + R.uniform(-.25, .2), front + 2.35), .21, tone(DARKWOOD, .9, 1.7)); W.spike(v(x, 1.7, front + 2.33), .45, .1)
        W.beam("wood", v(s * 5.2, .75, front + 1.85), v(s * 9.1, .75, front + 1.85), .16, DARKWOOD)
        # Oak leaves thrown open into the town.
        p = v(s * (half - .05), 0, back - .05); d = unit(v(s * .16, 0, -1)); n = v(-s, 0, 0); k = 8
        for i in range(k):
            q = p + d * 2.5 * (i + .5) / k; W.beam("wood", q + UP * (.06 + R.uniform(0, .05)), q + UP * (3.0 + 1.8 * math.sqrt((i + .5) / k)), 2.5 / k * .95, tone((.34, .27, .2), .7, 1.1), .12)
        for y in (.55, 1.8, 2.9):
            W.beam("iron", p + n * .08 + UP * y, p + d * 2.45 + n * .08 + UP * y, .04, (1.2, 1.15, 1.1), .13)
        W.solid([p, p + d * 2.5, p + d * 2.5 + UP * 4, p + UP * 4], [(0, 1, 2, 3)])
        o = v(s * 5.6, 0, back - .3)       # guards' door
        for m in (-1, 1):
            W.box("trim", o + X * (.6 if m > 0 else -.95) + UP * -.4, X * .35, Z * .4, UP * 3.2, (1., .97, .87))
        W.box("trim", o - X * 1.1 + UP * 2.8 - Z * .1, X * 2.2, Z * .5, UP * .34, (1., .97, .87), bottom=True); door(o - X * .6, X, -Z, (0, 1.2, .3, 2.5, 2.8)); W.cbox("trim", o + UP * -.15 - Z * .3, (1.7, .45, .75), 0, PALE)
    for i in range(9):      # portcullis of logs, drawn up
        x = -2.4 + i * .6; W.beam("wood", v(x, 3.75, 1.35), v(x, 5.6, 1.35), .17, tone(DARKWOOD)); W.beam("iron", v(x, 3.4, 1.35), v(x, 3.8, 1.35), .08, (1.1, 1.1, 1.1))
    for y in (4.0, 4.7):
        W.beam("wood", v(-half, y, 1.35), v(half, y, 1.35), .14, tone(DARKWOOD))
    # Firewood, a chopping block and a sledge by the guards' wall.
    W.chunk = "watch"
    for row in range(4):
        for i in range(8 - row):
            q = v(7.0 + (i + row / 2) * .27 - 0, .32 + row * .235, back - .5); log(q - Z * .55, q + Z * .4, .125, tone((.6, .5, .4)))
    W.cbox("wood", v(-7.2, 0, back - 1.), (.6, .75, .6), .3, tone(BOARD)); W.beam("wood", v(-7.15, .72, back - 1.), v(-6.75, 1.35, back - 1.1), .05, BOARD); W.beam("iron", v(-7.25, .85, back - 1.), v(-7.0, .7, back - 1.), .06, (1.4, 1.4, 1.4), .2)
    W.barrel(v(-8.2, .2, back - .6), 1.0, .4)
    castle.rubble([v(-9, 0, 4.4), v(-4, 0, 4.7)], 0, 24, .5, 6, (.08, .24)); castle.rubble([v(4, 0, 4.7), v(9, 0, 4.4)], 0, 24, .5, 7, (.08, .24))
    W.chunk = "leaves"
    castle.ivy(v(-6.4, .1, front + .05), X, UP, 1.5, 6.2, 300, castle.IVY + castle.OLIVE[:2], .34, Z); castle.ivy(v(7.2, .1, back - .05), X, UP, 1.4, 5.4, 220, castle.IVY, .32, -Z)


PARTS = {"gate": gate, "forest_gate": forest_gate, "wall_a": lambda: wall("a"), "wall_b": lambda: wall("b"), "wall_c": lambda: wall("c"), "wall_d": lambda: wall("d"), "tower_a": lambda: tower("a"), "tower_b": lambda: tower("b"),
         "crown_gate": crown_gate, "crown_a": lambda: crown_wall("a"), "crown_b": lambda: crown_wall("b"), "crown_tower": crown_tower}

if __name__ == "__main__":
    (ROOT / "assets/castle/city").mkdir(exist_ok=True)
    asked = [k for k in sys.argv[1:] if k in PARTS] or list(PARTS)
    for name in asked:
        fresh(sum(map(ord, name))); PARTS[name]()
        if name[:6] in ("wall_a", "wall_b", "wall_c", "crown_") and name != "crown_gate":
            W.col.clear()
        export(name, folder="assets/castle/city")
