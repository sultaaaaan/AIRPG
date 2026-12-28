"""Small house of a poor family, made of the castle's own stone, tiles and wood.

blender --background --python tools/castle/house.py   (or python with the bpy module)
writes assets/castle/house.glb and docs/art/castle/house.blend. All stone, wood
and cloth is one surface over the atlas, see atlas.py.
"""
import math
import random
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import build as castle  # noqa: E402
from atlas import KINDS  # noqa: E402
from shapes import UP, at, unit  # noqa: E402

W, R, ROOT = castle.W, castle.R, castle.ROOT
BOARD, DARKWOOD = castle.BOARD, castle.DARKWOOD
IRON = (.16, .14, .13)
GREENS = [(.30, .42, .13), (.38, .47, .16), (.24, .34, .12)]

# The house stands turned to the viewer: s along the front, f out of the door.
f = unit(np.array([-.5, 0, .866]))
s = np.cross(UP, f)
YAW = math.atan2(-s[2], s[0])
MARKS = {}
LONG, DEEP, EAVE, RISE = 7.4, 5.0, 2.55, 2.15   # outer walls
X, Z = LONG / 2, DEEP / 2


def L(x, y, z):
    """House metres: x to the right of the door, z towards the gate."""
    return s * x + UP * y + f * (z - 2.6)


def tone(col, lo=.8, hi=1.12):
    k = R.uniform(lo, hi)
    return tuple(c * k for c in col)


def wall(p, q, n, top, holes=(), y0=-.4, depth=.34):
    """Masonry from p to q seen from n. top(s) is its height, holes = (s0, s1, sill, spring, crown)."""
    p, q = at(p, 0), at(q, 0); l = np.linalg.norm(q - p); t = (q - p) / l; u0 = R.random() * 8

    def arc(h, a):
        k = min(1., abs(a - (h[0] + h[1]) / 2) / ((h[1] - h[0]) / 2))
        return h[3] + (h[4] - h[3]) * math.sqrt(max(0, 1 - k * k))
    marks = {0., l / 2, l}
    for h in holes:
        marks |= {(h[0] + h[1]) / 2 - (h[1] - h[0]) / 2 * math.cos(math.pi * i / 14) for i in range(15)}
    marks = sorted(marks)
    face = lambda a, b, ya, yb, za, zb: W.quad("ashlar", [p + t * a + UP * ya, p + t * b + UP * yb, p + t * b + UP * zb, p + t * a + UP * za], [(u0 + a, ya), (u0 + b, yb), (u0 + b, zb), (u0 + a, za)], (1, 1, 1), n)
    for a, b in zip(marks, marks[1:]):
        if b - a < 1e-5:
            continue
        h = next((h for h in holes if h[0] < (a + b) / 2 < h[1]), None)
        if not h:
            face(a, b, y0, y0, top(a), top(b)); continue
        if h[2] > y0:
            face(a, b, y0, y0, h[2], h[2])
        ya, yb = arc(h, a), arc(h, b); face(a, b, ya, yb, top(a), top(b))
        W.quad("trim", [p + t * a + UP * ya, p + t * b + UP * yb, p + t * b + UP * yb - n * depth, p + t * a + UP * ya - n * depth], [(a, 0), (b, 0), (b, depth), (a, depth)], (.7, .68, .62), -UP)
    for h in holes:
        for a, o in ((h[0], t), (h[1], -t)):
            c = p + t * a
            W.quad("trim", [c + UP * h[2], c + UP * h[2] - n * depth, c + UP * h[3] - n * depth, c + UP * h[3]], [(0, 0), (depth, 0), (depth, h[3] - h[2]), (0, h[3] - h[2])], (.8, .78, .72), o)
            y, k = h[2], R.random() < .5
            while y < h[3] - .06:   # jamb stones, long and short
                e = min(R.uniform(.2, .3), h[3] - y); w = (.34 if k else .2) * R.uniform(.9, 1.1); k = not k
                W.box("trim", c + UP * y - n * .1, -o * w, n * (.13 + R.random() * .03), UP * (e - .02), tone((1., .97, .87)), bottom=True); y += e
        w = (h[1] - h[0]) / 2; m = (h[0] + h[1]) / 2; k = max(5, int(w * 11) | 1)
        cuts = [m - w * math.cos(math.pi * i / k) for i in range(k + 1)]
        for a, b in zip(cuts, cuts[1:]):    # arch stones
            A, B = p + t * a + UP * arc(h, a), p + t * b + UP * arc(h, b); d = B - A; o = unit(np.cross(d, n)); o = o if np.dot(o, (A + B) / 2 - p - t * m - UP * (h[3] - w)) > 0 else -o
            W.box("trim", A + d * .03 - n * .1, d * .94, o * R.uniform(.26, .34), n * (.14 + R.random() * .04), tone((1., .97, .86)), bottom=True)
        if h[2] > .1:
            W.box("trim", p + t * (h[0] - .14) + UP * (h[2] - .13) - n * .3, t * (h[1] - h[0] + .28), n * .44, UP * .14, (1.05, 1.02, .93), bottom=True)
    return p, t


def window(p, t, n, h, lit=True, shutters=(1.9, 2.5)):
    """Small leaded pane set deep in the wall, plank shutters thrown open."""
    a, b, y0, _, y1 = h; w = b - a; o = p - n * .27
    W.quad("lamp" if lit else "dark", [o + t * a + UP * y0, o + t * b + UP * y0, o + t * b + UP * y1, o + t * a + UP * y1], [(0, 0), (w, 0), (w, 1), (0, 1)], (1, 1, 1), n)
    o = o + n * .04; m = (a + b) / 2
    W.beam("wood", o + t * m + UP * y0, o + t * m + UP * y1, .07, DARKWOOD)
    W.beam("wood", o + t * a + UP * (y0 + .03), o + t * b + UP * (y0 + .03), .08, DARKWOOD)
    for k in (.38, .72):
        W.beam("wood", o + t * a + UP * (y0 + (y1 - y0) * k), o + t * b + UP * (y0 + (y1 - y0) * k), .05, DARKWOOD)
    for k in (.25, .75):
        W.beam("trim", o + t * (a + w * k) + UP * y0, o + t * (a + w * k) + UP * y1, .022, IRON)
    for edge, side, swing in ((a, -1, shutters[0]), (b, 1, shutters[1])):
        if not swing:
            continue
        c = p + t * (edge + side * .03) + n * .07; g = math.pi - swing; d = unit(t * side * math.cos(g) + n * math.sin(g)); v = w / 2 + .03; e = np.cross(d, UP); e = e if np.dot(e, n) > 0 else -e
        for i in range(3):
            q = c + d * v * (i + .5) / 3; W.beam("wood", q + UP * (y0 - .03), q + UP * (y1 - .02 + R.uniform(-.03, .03)), v / 3 * .94, tone((.40, .34, .27)), .04)
        for y in (y0 + .16, y1 - .2):
            W.beam("wood", c + e * .04 + UP * y, c + d * v + e * .04 + UP * y, .08, tone(DARKWOOD), .035)


def door(p, t, n, h):
    a, b, y0, _, y1 = h; o = p - n * .24; k = 6; w = (b - a) / k
    W.quad("dark", [o + t * a - n * .06 + UP * y0, o + t * b - n * .06 + UP * y0, o + t * b - n * .06 + UP * y1, o + t * a - n * .06 + UP * y1], [(0, 0)] * 4, (1, 1, 1), n)
    for i in range(k):
        q = o + t * (a + w * (i + .5)); W.beam("wood", q + UP * (y0 + R.uniform(.01, .05)), q + UP * y1, w * .95, tone((.47, .37, .27), .72, 1.1), .06)
    for y in (.42, 1.5):    # straps, nails, ring
        W.beam("trim", o + t * (a + .04) + n * .045 + UP * (y0 + y), o + t * (b - .16) + n * .045 + UP * (y0 + y), .025, IRON, .07)
        for i in range(5):
            W.cbox("trim", o + t * (a + .12 + i * .18) + n * .065 + UP * (y0 + y - .015), (.035, .035, .03), YAW, (.3, .28, .26))
    c = o + t * (b - .17) + n * .075 + UP * (y0 + 1.02); ring = [c + t * .075 * math.cos(g) + UP * .075 * math.sin(g) for g in np.linspace(0, 2 * math.pi, 9)]
    for i in range(8):
        W.beam("trim", ring[i], ring[i + 1], .022, (.34, .31, .28))


def roof():
    """Clay slopes with a tired ridge, stone verge, a few holes mended with boards."""
    over, n = .42, 6; lean = RISE / Z
    xs = [-X - .22 + (LONG + .44) * i / n for i in range(n + 1)]
    sag = lambda x: .13 * (1 - (x / (X + .22)) ** 2) + .025 * math.sin(x * 2.3)
    ridge = [L(x, EAVE + RISE + .1 - sag(x), 0) for x in xs]
    for z in (1, -1):
        low = [L(x, EAVE + .1 - lean * over - sag(x) * .35, z * (Z + over)) for x in xs]
        for i in range(n):
            W.tiles(ridge[i], ridge[i + 1], low[i + 1], low[i], "clay", .022)
        for i in range(12):     # rafter feet
            x = -X + .2 + (LONG - .4) * i / 11
            W.beam("wood", L(x, EAVE + .02 + .1, z * (Z - .1)), L(x, EAVE - lean * over - .06, z * (Z + over - .07)), .1, tone(DARKWOOD), .13)
        for a, b in ((ridge[0], low[0]), (ridge[-1], low[-1])):
            for i in range(6):
                d = b - a; W.beam("trim", a + d * i / 6 + UP * .07, a + d * (i + .96) / 6 + UP * .07, .25, tone((.66, .64, .6)), .2)
    for i in range(n):
        for j in range(3):
            a, b = ridge[i], ridge[i + 1]; W.beam("trim", a + (b - a) * j / 3 + UP * .11, a + (b - a) * (j + .96) / 3 + UP * .11, .3, tone((.74, .71, .67)), .2)
    # Boards nailed over a leak.
    q = lambda x, t, lift=0.: L(x, EAVE + RISE + .28 - sag(x) * .8 + lift - lean * t, t)
    for i in range(4):
        x = 1.15 + i * .25; W.beam("wood", q(x, .95 + R.uniform(-.08, .08), .09), q(x, 1.95 + R.uniform(-.12, .12), .09), .23, tone((.50, .43, .35)), .035)
    for t in (1.15, 1.75):
        W.beam("wood", q(1.05, t, .13), q(2.02, t, .13), .07, DARKWOOD, .04)
    W.leaf_n = (0, 1, 0)
    for _ in range(150):    # moss and blown leaves under the ridge and along the eaves
        x = R.gauss(-2.0, 1.1) if R.random() < .6 else R.uniform(-X, X); t = R.choice((abs(R.gauss(0, .3)) + .15, Z + over - .1 - abs(R.gauss(0, .3))))
        if abs(x) < X:
            W.leaf(q(x, t) - UP * .04, UP + f * .7, R.uniform(.12, .26), 2 if R.random() < .4 else 3, tone(R.choice(castle.OLIVE + castle.AMBER[:2]), .5, .9))
    W.leaf_n = None


def chimney():
    x, z, w = -2.75, -.55, .92; top = 5.75; o = L(x - w / 2, 3.2, z - w / 2)
    W.box("ashlar", o, s * w, f * w, UP * (top - 3.2), (.95, .95, .95), uv=(R.random() * 8,), solid=True)
    for i in (0, 1):
        for j in (0, 1):
            W.quoins(o + s * w * i + f * w * j, s * (1 - 2 * i), f * (1 - 2 * j), 3.9, top, size=.62, step=.26)
    for y, g, h in ((top - .5, .1, .12), (top, .16, .14)):
        W.box("trim", L(x - w / 2 - g, y, z - w / 2 - g), s * (w + 2 * g), f * (w + 2 * g), UP * h, (.98, .96, .9), bottom=True)
    for d, h in ((-.2, .42), (.2, .34)):
        c = L(x + d, top + .14, z); n = 9
        ring = lambda y, k: [c + UP * y + (s * math.cos(g) + f * math.sin(g)) * k for g in np.linspace(0, 2 * math.pi, n + 1)]
        for a, b, k in ((ring(0, .17), ring(h, .13), .9), (ring(h, .16), ring(h + .06, .16), 1.05), (ring(h + .06, .16), ring(h + .061, .08), .8)):
            for i in range(n):
                W.quad("grain", [a[i], a[i + 1], b[i + 1], b[i]], [(i * .1, 0), (i * .1 + .1, 0), (i * .1 + .1, h), (i * .1, h)], (.52 * k, .30 * k, .23 * k), (a[i] + b[i]) / 2 - c + UP * .05)
        W.quad("dark", ring(h + .062, .09)[:-1], [(0, 0)] * n, (1, 1, 1), UP)
    MARKS["smoke"] = L(x, top + .7, z)


def walls():
    d, w1, w2 = (2.35, 3.4, .16, 1.62, 2.06), (.72, 1.42, 1.02, 1.62, 1.78), (5.02, 5.82, 1.02, 1.62, 1.8)
    flat = lambda _: EAVE; peak = lambda a: EAVE + RISE * (1 - abs(a - Z) / Z) - .02
    p, t = wall(L(-X, 0, Z), L(X, 0, Z), f, flat, (d, w1, w2)); door(p, t, f, d); window(p, t, f, w1, True, (2.6, 1.75)); window(p, t, f, w2, True, (2.0, 2.75))
    MARKS["lamp"] = p + t * 5.42 + f * .7 + UP * 1.35
    p, t = wall(L(X, 0, Z), L(X, 0, -Z), s, peak, ((2.22, 2.78, 3.15, 3.62, 3.86),)); window(p, t, s, (2.22, 2.78, 3.15, 3.62, 3.86), False, (0, 2.2))
    w = (3.6, 4.3, 1.1, 1.65, 1.8); p, t = wall(L(X, 0, -Z), L(-X, 0, -Z), -f, flat, (w,)); window(p, t, -f, w, False)
    w = (1.0, 1.65, 1.1, 1.65, 1.8); p, t = wall(L(-X, 0, -Z), L(-X, 0, Z), -s, peak, (w,)); window(p, t, -s, w)
    for x, a in ((-X, s), (X, -s)):
        for z, b in ((-Z, f), (Z, -f)):
            W.quoins(L(x, 0, z), a, b, .1, EAVE + .1, size=.95, step=.31)
    # Plinth, broken by the door.
    for a, b in ((L(-X, 0, Z), L(-X + d[0] - .2, 0, Z)), (L(-X + d[1] + .2, 0, Z), L(X, 0, Z)), (L(X, 0, Z), L(X, 0, -Z)), (L(X, 0, -Z), L(-X, 0, -Z)), (L(-X, 0, -Z), L(-X, 0, Z))):
        W.band([a, b], -.1, .1, .36, col=(.80, .78, .72))
    W.solid([L(x, y, z) for y in (-.3, EAVE + .2) for x, z in ((-X, -Z), (X, -Z), (X, Z), (-X, Z))], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)])
    # Leaning corner is propped by two stepped piers.
    castle.buttress(L(-X, 0, Z - .75), f, -s, .7, -.3, ((.75, .95), (.42, 1.75)))
    castle.buttress(L(-X + .75, 0, -Z), s, -f, .7, -.3, ((.7, .95), (.4, 1.75)))
    m = -X + (d[0] + d[1]) / 2
    W.cbox("trim", L(m, -.12, Z + .42), (1.55, .27, .86), YAW, (.86, .84, .76), bottom=True); W.cbox("trim", L(m + .06, -.12, Z + 1.02), (1.85, .16, .5), YAW + .03, (.76, .74, .66))
    # The hero walks up the step as up a ramp.
    W.solid([L(m - .95, .15, Z), L(m + .95, .15, Z), L(m + .95, .15, Z + .8), L(m - .95, .15, Z + .8), L(m + 1.1, -.1, Z + 1.7), L(m - 1.1, -.1, Z + 1.7)], [(0, 1, 2, 3), (3, 2, 4, 5)])
    # Board hood over the door on two struts.
    W.tiles(L(m - .95, 2.72, Z - .02), L(m + .95, 2.72, Z - .02), L(m + 1.0, 2.36, Z + 1.0), L(m - 1.0, 2.36, Z + 1.0), "board", 0, solid=False)
    for x in (m - .8, m + .8):
        W.beam("wood", L(x, 2.32, Z + .02), L(x, 2.32, Z + .9), .1, DARKWOOD); W.beam("wood", L(x, 1.72, Z + .04), L(x, 2.3, Z + .72), .09, DARKWOOD); W.beam("wood", L(x, 1.6, Z + .05), L(x, 2.62, Z + .05), .11, DARKWOOD)
    W.beam("wood", L(m - .95, 2.33, Z + .86), L(m + .95, 2.33, Z + .86), .1, DARKWOOD)
    return m


def log(a, b, w, col=(.95, .9, .85)):
    """Firewood with pale cut ends."""
    d = unit(b - a); W.tube([a, a + (b - a) * .5, b], [w, w * 1.03, w * .97], "bark", 8, tone(col, .7, 1.05), .07)
    u = unit(np.cross(d, UP if abs(d[1]) < .9 else s)); v = np.cross(d, u); k = R.uniform(.75, 1.1)
    for c, e in ((a, -d), (b, d)):
        q = [c + e * .006 + (u * math.cos(g) + v * math.sin(g)) * w for g in np.linspace(0, 2 * math.pi, 9)[:-1]]
        W.quad("wood", q, [(np.dot(x - c, u) * 2, np.dot(x - c, v) * .6) for x in q], (.86 * k, .68 * k, .47 * k), e)


def woodshed():
    """Lean-to on the right gable, open to the yard and full of firewood."""
    x0, x1, z0, z1 = X, X + 2.25, -2.0, 1.45
    W.tiles(L(x0 + .02, 2.75, z0 - .2), L(x0 + .02, 2.75, z1 + .3), L(x1 + .3, 1.82, z1 + .3), L(x1 + .3, 1.82, z0 - .2), "clay", .03)
    for z in (z0, z1):
        for x, y in ((x0 + .12, 2.58), (x1, 1.84)):
            W.beam("wood", L(x, -.2, z), L(x + R.uniform(-.03, .03), y, z), .17, DARKWOOD)
        W.beam("wood", L(x0 + .05, 2.58, z), L(x1 + .2, 1.8, z), .13, DARKWOOD)
    W.beam("wood", L(x1, 1.78, z0 - .1), L(x1, 1.78, z1 + .2), .15, DARKWOOD); W.beam("wood", L(x1, 1.2, z1), L(x1 - .6, 2.02, z1), .1, DARKWOOD)
    for i in range(13):
        z = z0 + .1 + i * .27
        if i != 8:
            W.beam("wood", L(x1 + .06, -.05, z), L(x1 + .06, 1.62 + R.uniform(-.2, .05), z), .25, tone(BOARD, .65, 1.05), .04)
    for i in range(8):
        W.beam("wood", L(x0 + .15 + i * .27, -.05, z0), L(x0 + .15 + i * .27, 2.45 - i * .1, z0), .25, tone(BOARD, .6, .95), .04)
    for k, (z, tall) in enumerate(((-.05, 8), (1.0, 6))):
        for j in range(tall):
            y = .12 + j * .2; n = 9 - (j % 2) - (2 if j == tall - 1 else 0)
            for i in range(n):
                w = R.uniform(.085, .115); q = L(x0 + .27 + (j % 2) * .1 + i * .215, y, z + R.uniform(-.05, .05)); log(q - f * .42, q + f * .42, w)
    W.solid([L(x, y, z) for y in (-.2, 2.0) for x, z in ((x0, z0), (x1 + .1, z0), (x1 + .1, z1), (x0, z1))], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)])


def wheel(c, axle, w):
    u, v = unit(np.cross(axle, UP)), UP; n = 12; q = [c + (u * math.cos(2 * math.pi * i / n) + v * math.sin(2 * math.pi * i / n)) * w for i in range(n)]
    for i in range(n):
        W.beam("wood", q[i], q[(i + 1) % n], .07, tone(BOARD), .09)
        if i % 2 == 0:
            W.beam("wood", c, q[i], .045, tone(BOARD, .7, .9))
    W.beam("wood", c - axle * .1, c + axle * .1, .14, DARKWOOD)


def cart(o, yaw):
    """Two-wheeled hand cart resting on its shafts."""
    a = s * math.cos(yaw) + f * math.sin(yaw); b = np.cross(a, UP); up = lambda t: UP * (.62 + t * .17)
    for i in range(5):
        k = (i - 2) * .2; W.beam("wood", o + b * k + a * -.75 + up(-.75), o + b * k + a * .75 + up(.75), .19, tone(BOARD), .04)
    for k in (-.5, .5):
        W.beam("wood", o + b * k - a * 1.95 + UP * .1, o + b * k + a * .8 + up(.8), .08, DARKWOOD)
        for y in (.16, .34):
            W.beam("wood", o + b * k * 1.02 - a * .75 + up(-.75) + UP * y, o + b * k * 1.02 + a * .75 + up(.75) + UP * y, .035, tone(BOARD), .14)
        for t in (-.7, 0, .7):
            W.beam("wood", o + b * k + a * t + up(t), o + b * k + a * t + up(t) + UP * .44, .06, DARKWOOD)
        wheel(o + b * k * 1.32 + UP * .5, b, .47)
    W.beam("wood", o - b * .66 + UP * .5, o + b * .66 + UP * .5, .08, DARKWOOD)
    for _ in range(5):
        W.boulder(o + a * R.uniform(-.4, .5) + b * R.uniform(-.25, .25) + UP * .78, .32, R.randint(0, 99), tone((.95, .82, .5)), "cloth", False)     # sacks of straw
    W.cbox_solid(at(o, 0), 1.3, 1.0)


def well(o):
    n = 10
    for row in range(4):
        for i in range(n):
            g = 2 * math.pi * (i + row % 2 * .5) / n; d = np.array([math.cos(g), 0, math.sin(g)])
            W.cbox("trim", o + d * .62 + UP * (-.1 + row * .22), (.42, .21, .28), math.pi / 2 - g, tone((.86, .84, .76), .78, 1.12))
    W.quad("dark", [o + np.array([math.cos(g), 0, math.sin(g)]) * .55 + UP * .45 for g in np.linspace(0, 2 * math.pi, 9)[:-1]], [(0, 0)] * 8, (1, 1, 1), UP)
    for k in (-1, 1):
        W.beam("wood", o + s * .74 * k - UP * .1, o + s * .7 * k + UP * 1.95, .13, DARKWOOD)
    log(o - s * .85 + UP * 1.5, o + s * .85 + UP * 1.5, .085)
    W.beam("trim", o + s * .85 + UP * 1.5, o + s * .85 + UP * 1.25 + f * .1, .04, IRON); W.beam("trim", o + s * .85 + UP * 1.25 + f * .1, o + s * 1.08 + UP * 1.25 + f * .1, .04, IRON)
    a = UP * 2.32
    for k in (-1, 1):
        W.tiles(o + a - s * .95, o + a + s * .95, o + UP * 1.86 + s * .98 + f * .62 * k, o + UP * 1.86 - s * .98 + f * .62 * k, "board", 0, solid=False)
    W.beam("cloth", o + UP * 1.45, o + UP * .95, .03, (.6, .5, .35)); bucket(o + UP * .68); W.cbox_solid(o, 1.35, 1.0)


def bucket(o):
    n = 9; r = lambda y, w: [o + UP * y + np.array([math.cos(g), 0, math.sin(g)]) * w for g in np.linspace(0, 2 * math.pi, n + 1)]
    a, b = r(0, .13), r(.27, .17)
    for i in range(n):
        W.quad("wood", [a[i], a[i + 1], b[i + 1], b[i]], [(0, i * .1), (0, i * .1 + .1), (.3, i * .1 + .1), (.3, i * .1)], tone((.46, .37, .27)), (a[i] + b[i]) / 2 - o)
    W.quad("dark", r(.22, .155)[:-1], [(0, 0)] * n, (1, 1, 1), UP); q = r(.19, .165)
    for i in range(n):
        W.beam("trim", q[i], q[i + 1], .02, IRON, .035)


def washing(a, b):
    """Two shirts' worth of patched cloth on a line."""
    for p in (a, b):
        W.beam("wood", p - UP * .2, p + UP * 2.05 + s * R.uniform(-.08, .08), .1, DARKWOOD); W.beam("wood", p + UP * 1.9 - f * .3, p + UP * 1.9 + f * .3, .07, DARKWOOD)
    line = lambda t: a + (b - a) * t + UP * (1.92 - .22 * 4 * t * (1 - t))
    for i in range(10):
        W.beam("cloth", line(i / 10), line((i + 1) / 10), .022, (.6, .55, .42))
    for t0, t1, h, col in ((.1, .43, 1.15, (.86, .83, .74)), (.53, .8, .85, (.50, .40, .34))):
        W.cloth(line(t0), line(t1), line(t1) - UP * h + f * .1, line(t0) - UP * h + f * .06, .06, col, .12, 10)


def garden(x0, x1, z0, z1):
    """Vegetable bed: turned ridges, cabbages, bean poles, a wattle edge."""
    rows = 4
    for i in range(rows):
        z = z0 + (z1 - z0) * (i + .5) / rows
        for j in range(int((x1 - x0) / .3)):
            W.boulder(L(x0 + .15 + j * .3, .02, z + R.uniform(-.05, .05)), (.42, .28, .44), R.randint(0, 999), tone((1.05, 1., .95)), "clod", False)
        for j in range(int((x1 - x0) / .55)):
            q = L(x0 + .3 + j * .55 + R.uniform(-.07, .07), .16, z)
            if i == 0:
                W.beam("wood", q - UP * .2, q + UP * 1.35 + s * R.uniform(-.1, .1), .045, BOARD)
                for _ in range(26):
                    y = R.random(); W.leaf(q + UP * y * 1.2 + np.array([R.gauss(0, .1), 0, R.gauss(0, .1)]), np.array([R.gauss(0, 1), .5, R.gauss(0, 1)]), R.uniform(.16, .3), 2, tone(R.choice(GREENS + castle.AMBER[:1]), .6, 1.05))
            elif R.random() < .84:
                for m in range(15):
                    g = m * 2.4; w = .04 + .013 * m; d = np.array([math.cos(g), 0, math.sin(g)])
                    W.leaf(q + d * w + UP * (.16 - m * .008), d * (.25 + m * .06) + UP, .2 + m * .008, 2, tone(R.choice(GREENS), .75, 1.2))
    corners = [L(x0 - .1, 0, z0 - .1), L(x1 + .1, 0, z0 - .1), L(x1 + .1, 0, z1 + .1), L(x0 - .1, 0, z1 + .1)]
    for i in range(4):
        a, b = corners[i], corners[(i + 1) % 4]; n = int(np.linalg.norm(b - a) / .45)
        for j in range(n + 1):
            q = a + (b - a) * j / n; W.beam("wood", q - UP * .1, q + UP * R.uniform(.3, .42), .055, tone(BOARD))
        for y in (.1, .19, .28):
            W.beam("wood", a + UP * y, b + UP * y, .04, tone(BOARD, .7, 1.1), .07)


def stump(o):
    log(o - UP * .1, o + UP * .5, .3); W.cbox_solid(o, .5, .5)
    W.beam("wood", o + UP * .56 + s * .02, o + UP * .98 - s * .52, .04, (.55, .45, .32)); W.cbox("trim", o + UP * .45 + s * .05, (.24, .17, .05), YAW, (.42, .42, .42), .4)
    for _ in range(16):
        q = o + s * R.gauss(.3, .5) + f * R.gauss(.2, .45); g = R.random() * 3; d = np.array([math.cos(g), 0, math.sin(g)]) * R.uniform(.14, .24)
        W.beam("wood", q - d + UP * .06, q + d + UP * R.uniform(.06, .12), R.uniform(.08, .13), tone((.80, .63, .44)))


def yard(door_x):
    # Field-stone wall in front and on the left, a tired fence on the rest.
    gate = (door_x - .95, door_x + .95); x0, x1, z0, z1 = -8.2, 8.6, -5.4, 8.3
    for i, path in enumerate(([L(x0, 0, z0 + 3), L(x0, 0, z1), L(gate[0] - .3, 0, z1)], [L(gate[1] + .3, 0, z1), L(5.6, 0, z1)])):
        W.parapet(path, -.15, .78, .95, .5, .5, 2.6, .9, 70 + i)
        castle.rubble(path, 0, 46, .45, 20 + i, (.1, .34))
    W.fence([L(5.7, 0, z1), L(x1, 0, z1 - .2), L(x1, 0, 1.2)], 1.); W.fence([L(x1, 0, -.6), L(x1, 0, z0), L(-1.5, 0, z0 - .2)], 1.); W.fence([L(-3.4, 0, z0), L(x0, 0, z0), L(x0, 0, z0 + 2.9)], 1.)
    W.beam("wood", L(x1, .9, 1.2), L(x1 + .5, .05, -.5), .08, BOARD)     # fallen rail
    for x in (gate[0] - .15, gate[1] + .15):
        W.post(L(x, 0, z1), -.3, 1.4, .62, YAW)
    h = L(gate[0] + .2, 0, z1 - .1); d = unit(s * .55 - f * .84)    # gate left ajar
    for i in range(7):
        q = h + d * (.12 + i * .235); W.beam("wood", q + UP * .12, q + UP * (1.12 + R.uniform(-.1, .06)), .19, tone(BOARD), .04)
    for a, b in ((.35, .35), (.92, .92), (.35, .92)):
        W.beam("wood", h + UP * a - s * .04 - f * .04, h + d * 1.68 + UP * b - s * .04 - f * .04, .05, DARKWOOD, .1)
    W.solid([h, h + d * 1.7, h + d * 1.7 + UP * 1.1, h + UP * 1.1], [(0, 1, 2, 3)])
    castle.slabs([L(door_x - .8, 0, Z + 1.25), L(door_x + .9, 0, Z + 1.25), L(door_x + .8, 0, z1 + 1.6), L(door_x - .85, 0, z1 + 1.6)], 0, 2.1, (.5, .8), (.80, .76, .62), 5, -YAW)
    castle.slabs([L(X - 2.4, 0, Z + .35), L(X + 2, 0, 1.7), L(X + 1.6, 0, 3.6), L(X - 2.4, 0, 3.7)], 0, .8, (.5, .8), (.70, .67, .54), 9, -YAW)

    W.barrel(L(-X + .55, 0, Z + .55), 1.0, .37); W.quad("dark", [L(-X + .55, .985, Z + .55) + np.array([math.cos(g), 0, math.sin(g)]) * .27 for g in np.linspace(0, 6.28, 9)[:-1]], [(0, 0)] * 8, (4, 5, 6), UP)
    bucket(L(-X + 1.2, 0, Z + .75))
    # Bench under the big window.
    for x in (1.15, 2.35):
        W.cbox("trim", L(x, -.05, Z + .42), (.22, .46, .34), YAW, (.8, .78, .7))
    W.beam("wood", L(.85, .45, Z + .42), L(2.65, .45, Z + .42), .4, (.50, .42, .33), .07); W.cbox_solid(L(1.75, 0, Z + .42), .5, .5); bucket(L(2.3, .485, Z + .4))
    W.crate(L(3.25, 0, Z + .42), .55, YAW + .1); W.crate(L(4.35, 0, 2.05), .6, YAW - .3)
    stump(L(5.3, 0, 3.6)); well(L(3.6, 0, 5.9)); cart(L(6.7, 0, 5.2), 1.25); garden(-7.2, -3.2, 3.9, 7.1); washing(L(-7.4, 0, .9), L(-4.6, 0, 1.5))
    W.ladder(L(-1.3, 0, -Z - 1.0), L(-1.3, 2.75, -Z - .3), .5, s)
    castle.ivy(L(X - .55, .1, Z + .03), s, UP, 1.0, 2.6, 330, castle.IVY + castle.OLIVE[:2], .27, f)
    castle.ivy(L(X + .03, .1, Z - .45), -f, UP, .9, 2.3, 200, castle.IVY + castle.OLIVE[:2], .27, s)


def dead_tree(p, d, length, w, seed):
    W.r = random.Random(seed); W.branch(p - UP * .3, np.asarray(d, float), length, w, 4, .19, (.62, .58, .52), .1); W.cbox_solid(p, w * 1.7, 3)


def nature():
    W.chunk = "leaves"
    p = L(-8.9, 0, -5.6); dead_tree(p, (.12, 1, .05), 5.4, .42, 23)
    for i in range(7):
        g = i * .9; e = np.array([math.cos(g), 0, math.sin(g)]); W.tube([p + UP * .8, p + e * .45 + UP * .3, p + e * 1.3 + UP * .02, p + e * 2 - UP * .15], [.36, .26, .15, .05], "bark", 7, (.62, .58, .52), .2)
    W.r = random.Random(8)
    for (x, z), h, size, n in (((9.9, -4.6), 4.3, (2.6, 2.2, 2.4), 2300), ((-14, 3.5), 4.8, (2.7, 2.3, 2.6), 2000)):
        a = L(x, -.1, z); W.branch(a, UP + s * .05, h * 1.1, .15, 2, .08, (1.9, 1.9, 1.8), .1); W.crown(a + UP * h, size, n, 0, castle.GOLD if x > 0 else castle.AMBER, .5); W.cbox_solid(a, .35, 3)
    for x, z, k, n, c in ((10.2, -2.2, 1.0, 420, "GOLD"), (9.7, 1.8, .7, 240, "AMBER"), (-9.6, -2.5, 1.1, 480, "AMBER"), (-9.4, 9.6, .8, 280, "GOLD"), (11.5, 9.5, 1.2, 520, "AMBER"), (2.5, -7.4, 1.2, 520, "AMBER"), (5.0, -7.8, .9, 300, "GOLD"), (-13, -4, 1.4, 600, "AMBER"), (14.5, 2, 1.5, 620, "AMBER"), (-13.5, 11, 1.2, 450, "AMBER"), (7.4, 14.5, 1.2, 460, "GOLD"), (-5, 16, 1.4, 520, "AMBER")):
        W.crown(L(x, 0, z) + UP * k * .55, (k * 1.25, k * .9, k * 1.2), n, 1, getattr(castle, c), .42)
    W.chunk = "yard"
    for i, (x, z, w, h) in enumerate(((10.4, 7.3, 2.6, .9), (-9.9, 6.2, 2.4, .8), (-11, -.5, 3.4, 1.3), (7.2, -7.2, 3.0, 1.1), (13, -3, 4, 1.7), (1.5, 11.6, 2.2, .5), (-7.5, 12.4, 3., .9), (12, 12.5, 3.6, 1.2), (-3.5, -8.5, 3.6, 1.4), (-16, -2, 4.4, 2.0))):
        W.boulder(L(x, -.1, z), (w * 1.2, h, w * .9), i, (1.15, 1.1, 1.), "swirl"); W.boulder(L(x + R.uniform(-1, 1), -.1, z + R.uniform(-.6, .6)), (w * .6, h * 1.35, w * .55), i + 40, (1.1, 1.05, .95), "swirl")
    W.chunk = "leaves"; n = 0
    while n < 2600:     # tufts, thick along the walls, none on the paths
        x, z = R.uniform(-19, 19), R.uniform(-14, 19)
        if (-X - .25 < x < X + 2.6 and -Z - .2 < z < Z + .25) or worn(x, z) > .35 or (-7.4 < x < -3 and 3.7 < z < 7.3):
            continue
        n += 1; k = R.uniform(.16, .42); e = R.uniform(.16, .34); W.leaf_n = (0, 1, 0)
        W.leaf(L(x, height(x, z), z) + UP * e * .38, np.array([R.gauss(0, 1), .15, R.gauss(0, 1)]), e, 3, tuple(c * k for c in R.choice(castle.OLIVE)), 0.)
    W.leaf_n = None


def worn(x, z):
    """How bare the soil is: the way from the road to the door, the wood yard, the well."""
    g = lambda d, w: math.exp(-(d / w) ** 2)
    path = g(x + .85 + .25 * math.sin(z * .6), 1.15) if z > 2.4 else 0.
    road = g(z - 11.6 - .9 * math.sin(x * .16), 1.7)
    return max(path, road, g(math.hypot((x - 4.8) * .7, z - 3.4), 1.7), .9 * g(math.hypot(x - 3.6, z - 5.9), 1.5), .8 * g(math.hypot(x - 1.5, (z - 3.6) * 1.4), 2.0), .9 * g(math.hypot((x + 5.2) * .6, z - 5.5), 1.6))


def height(x, z):
    """Flat by the house, gently rolling outside the fence."""
    away = max(0., max(abs(x) - 9.5, abs(z - 1.5) - 8.5)); k = min(1., away / 8)
    return .03 * math.sin(x * 1.1) * math.sin(z * .9) + k * k * (.35 * math.sin(x * .21 + 1) + .3 * math.sin(z * .19 + x * .07)) - .06 * worn(x, z)


def ground():
    W.chunk = "ground"; n, d = 141, .5; pts, uv, cols = [], [], []
    for i in range(n):
        row, ru, rc = [], [], []
        for j in range(n):
            # Fine mesh by the house, coarse far away.
            c = lambda k: (k - n // 2) * d * (1 + max(0, abs(k - n // 2) - 44) * .055)
            x, z = c(j), c(i) + 1.5; b = worn(x, z); out = min(1, max(0, (max(abs(x) - 9, abs(z - 1.5) - 8)) / 7)); w = math.sin(x * .37 + 2) * math.sin(z * .31)
            row.append(L(x, height(x, z), z)); ru.append((x, z)); rc.append((max(0, .95 - .25 * out + .15 * w - 1.0 * b), min(1, .28 + .28 * out + .12 * w), .5))
        pts.append(row); uv.append(ru); cols.append(rc)
    W.grid("ground", pts, uv, cols)
    W.solid([p for row in pts for p in row], [(i * n + j, i * n + j + 1, i * n + n + j + 1, i * n + n + j) for i in range(n - 1) for j in range(n - 1)])
    W.chunk = "edge"; e = 21.     # invisible limit of the walk
    q = [L(x, -4, z + 1.5) for x, z in ((-e, -e), (e, -e), (e, e), (-e, e))]
    W.solid(q + [p + UP * 14 for p in q], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])


def export():
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True)
    turn = lambda a: np.stack([a[:, 0], -a[:, 2], a[:, 1]], 1)

    def add(name, data):
        o = bpy.data.objects.new(name, data); bpy.context.scene.collection.objects.link(o); return o

    def mesh(name, v, f_):
        m = bpy.data.meshes.new(name); m.from_pydata(turn(np.asarray(v, np.float32)).tolist(), [], f_); add(name, m); return m
    # Everything the atlas covers becomes one surface per chunk.
    groups = {}
    for (chunk, mat), p in W.parts.items():
        groups.setdefault((chunk, "castle_atlas" if mat in KINDS else mat), []).append((mat, p))
    for (chunk, look), parts in groups.items():
        v, f_, uv, uv2, c, n, smooth = [], [], [], [], [], [], []
        for mat, p in parts:
            i = len(v); v += p.v; uv += p.uv; c += p.c; n += p.n; f_ += [tuple(i + k for k in g) for g in p.f]; smooth += [p.smooth] * len(p.f)
            uv2 += [(KINDS.index(mat) if mat in KINDS else 0, 1)] * len(p.v)
        m = mesh(f"{chunk}_{look}", v, f_); loops = np.empty(len(m.loops), np.int32); m.loops.foreach_get("vertex_index", loops)
        m.uv_layers.new(name="UVMap").data.foreach_set("uv", np.asarray(uv, np.float32)[loops].ravel())
        if look == "castle_atlas":
            m.uv_layers.new(name="Look").data.foreach_set("uv", np.asarray(uv2, np.float32)[loops].ravel())
        c = np.clip(np.asarray(c, np.float32) / 2, 0, 1); c = np.concatenate([c, np.ones((len(c), 1), np.float32)], 1)
        a = m.color_attributes.new("Color", "FLOAT_COLOR", "POINT"); a.data.foreach_set("color", c.ravel()); m.color_attributes.active_color = a
        m.polygons.foreach_set("use_smooth", np.array(smooth))
        if look == "leaves":
            m.normals_split_custom_set(turn(np.asarray(n, np.float32))[loops].tolist())
        m.materials.append(bpy.data.materials.get(look) or bpy.data.materials.new(look))
        print(chunk, look, len(f_), "faces")
    for chunk, (v, f_) in W.col.items():
        mesh(f"{chunk}_body-colonly", v, f_)
    for name, p in MARKS.items():
        add(name, None).location = turn(p[None])[0]
    out = ROOT / "assets/castle/house.glb"
    bpy.ops.export_scene.gltf(filepath=str(out), export_format="GLB", export_vertex_color="ACTIVE", export_yup=True, export_animations=False, export_skins=False, export_morph=False)
    print("saved", out.stat().st_size // 1024, "KB")
    if "--fast" not in sys.argv:
        bpy.context.preferences.filepaths.save_version = 0
        bpy.ops.wm.save_as_mainfile(filepath=str(ROOT / "docs/art/castle/house.blend"), compress=True)


if __name__ == "__main__":
    ground()
    W.chunk = "house"; door_x = walls(); roof(); chimney(); woodshed()
    W.chunk = "yard"; yard(door_x)
    nature()
    export()
