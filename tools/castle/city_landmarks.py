"""Great buildings of Valroche: cathedral, shrine of the grove, market, burial chapel, signal tower.

blender --background --python tools/castle/city_landmarks.py [-- 1 72 ...]   (or python with the bpy module)
writes assets/castle/city/house_<number>.glb, same axes and sizes as city_houses.py.
"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import city_houses as homes  # noqa: E402
from city_houses import DEEP, PALE, ROOFS, SMOKE, THINGS, Face, Roof, X, Z, leaves, plan, shingles, v  # noqa: E402
from city_wall import pinnacle, torch  # noqa: E402
import city_rooms  # noqa: E402
from kit import boxed, BOARD, DARKWOOD, IRON, R, UP, W, at, castle, export, fresh, tone, unit, window  # noqa: E402
from props import flame, lathe  # noqa: E402


def pointed(m, w, spring, crown, k, n=7):
    """Outline of a pointed opening from left to right, k sets how sharp it is."""
    c = lambda e: spring + (crown - spring) * math.sqrt(max(0, 1 - ((e + k) / (1 + k)) ** 2)) / math.sqrt(1 - (k / (1 + k)) ** 2)
    return [(m + w / 2 * e, c(abs(e))) for e in (-math.cos(math.pi * i / (2 * n)) for i in range(2 * n + 1))]


def lancets(f, y0, spring, crown, top, places, w=1.5, lit=.6, glass=((1, 1, 1), (.9, .5, .4), (.7, .9, 1.)), base=None, inner=False, door=None):
    """Wall with tall pointed windows: stone mullions, a trefoil, coloured light behind."""
    cuts = [(0, f.l)] if not door else [(0, door[0]), (door[1], f.l)]
    if base is not None:
        for a, b in cuts:
            for o, n, y in ((0, f.n, base),) + (((-.5, -f.n, max(base, 0.)),) if inner else ()):
                W.quad("ashlar", [f.at(a, y, o), f.at(b, y, o), f.at(b, y0, o), f.at(a, y0, o)], [(a, y), (b, y), (b, y0), (a, y0)], (1, 1, 1), n)
        if door:
            W.quad("ashlar", [f.at(door[0], base), f.at(door[1], base), f.at(door[1], FLOOR), f.at(door[0], FLOOR)], [(0, 0), (3, 0), (3, 2), (0, 2)], (1, 1, 1), f.n)
            for k, side in ((door[0], f.t), (door[1], -f.t)):
                W.quad("ashlar", [f.at(k, FLOOR), f.at(k, FLOOR, -.5), f.at(k, y0, -.5), f.at(k, y0)], [(0, 0), (.5, 0), (.5, y0), (0, y0)], PALE, side)
    W.arches(f.p, f.q, y0, top, [(s - w / 2, s + w / 2, spring, crown, .7) for s in places] + ([door[:5]] if door else []), .5, back=inner, n=f.n)
    if inner:
        shut(f, y0 if base is None else max(base, -1.) + 1., top, door)
    for s in places:
        on = R.random() < lit; line = pointed(s, w, spring, crown, .7); c = R.choice(glass) if on else (1, 1, 1)
        pts = [f.at(s - w / 2, y0, -.42)] + [f.at(a, b, -.42) for a, b in line] + [f.at(s + w / 2, y0, -.42)]
        W.quad("lamp" if on else "dark", pts[::-1], [(0, 0)] * len(pts), tuple(.8 * k for k in c) if on else (3, 3.5, 4), f.n)
        if inner:
            stained(f, pts)
        n = 2 if w > 1.2 else 1
        for i in range(1, n + 1):
            x = s - w / 2 + w * i / (n + 1); W.beam("trim", f.at(x, y0, -.3), f.at(x, spring + (crown - spring) * .55, -.3), .11, PALE)
        for y in np.arange(y0 + .8, spring + .1, .8):
            W.beam("iron", f.at(s - w / 2, y, -.36), f.at(s + w / 2, y, -.36), .035)
        r = w * .2; o = (s, spring + (crown - spring) * .5)
        for i in range(8):
            g, h = math.pi / 4 * i, math.pi / 4 * (i + 1); W.beam("trim", f.at(o[0] + math.cos(g) * r, o[1] + math.sin(g) * r, -.3), f.at(o[0] + math.cos(h) * r, o[1] + math.sin(h) * r, -.3), .09, PALE)
        W.box("trim", f.at(s - w / 2 - .15, y0 - .16, -.4), f.t * (w + .3), f.n * .55, UP * .16, PALE, bottom=True)


FLOOR = .25


GLASS = ((.12, .34, 1.9), (.10, .22, 1.2), (.75, .07, .09), (1., .62, .16), (.14, .55, .42), (.45, .85, 1.7))


def stained(f, pts, o=-.012, glass=GLASS):
    """The same window from inside: small panes in lead, coloured by day, dark at night."""
    n = [q + f.n * o for q in pts]; W.quad("dark", n, [(0, 0)] * len(n), (3, 4, 6), -f.n); chunk, W.chunk = W.chunk, "Daylight"; deep = float(np.dot(pts[0] - f.p, f.n)) + 2 * o
    line = [(float(np.dot(q - f.p, f.t)), float(q[1])) for q in pts]; s0, s1 = min(s for s, _ in line), max(s for s, _ in line); m = max(3, round((s1 - s0) / .3)); g = .016; low = min(y for _, y in line)

    def reach(s):
        """Lower and upper edge of the outline above the place s."""
        ys = [a[1] + (b[1] - a[1]) * (s - a[0]) / (b[0] - a[0]) for a, b in zip(line, line[1:] + line[:1]) if abs(b[0] - a[0]) > 1e-6 and min(a[0], b[0]) - 1e-6 <= s <= max(a[0], b[0]) + 1e-6]; return min(ys), max(ys)
    field = R.choice(glass[:2] + glass[4:]); rim = R.choice(glass[2:4])
    for i in range(m):
        a, b = s0 + (s1 - s0) * i / m + g, s0 + (s1 - s0) * (i + 1) / m - g; (la, ha), (lb, hb) = reach(a), reach(b); y, j = low, 0
        while y < max(ha, hb):
            t = y + .42; q = [f.at(a, max(la, y) + g, deep), f.at(b, max(lb, y) + g, deep), f.at(b, max(max(lb, y) + g, min(hb, t) - g), deep), f.at(a, max(max(la, y) + g, min(ha, t) - g), deep)]; c = rim if i in (0, m - 1) or (i + j) % 5 == 0 else field if R.random() < .7 else R.choice(glass); y, j = t, j + 1
            if max(q[2][1] - q[1][1], q[3][1] - q[0][1]) > .03:
                W.quad("lamp", q, [(0, 0), (.3, 0), (.3, .4), (0, .4)], tone(c, .7, 1.1), -f.n)
    W.chunk = chunk; half = m // 2 if m % 2 == 0 else None
    if half:
        l, h = reach((s0 + s1) / 2); W.beam("trim", f.at((s0 + s1) / 2, l, deep), f.at((s0 + s1) / 2, h, deep), .1, PALE)


def shut(f, y0, y1, door=None, thick=.5):
    """Both sides of a wall for the feet of the player."""
    for a, b in [(0, f.l)] if not door else [(0, door[0]), (door[1], f.l)]:
        for o in (0, -thick):
            W.solid([f.at(a, y0 - 1, o), f.at(b, y0 - 1, o), f.at(b, y1, o), f.at(a, y1, o)], [(0, 1, 2, 3)])
        for k in (a, b):
            W.solid([f.at(k, y0 - 1), f.at(k, y0 - 1, -thick), f.at(k, y1, -thick), f.at(k, y1)], [(0, 1, 2, 3)])


def paving(x0, x1, z0, z1, y):
    q = [v(x0, y, z0), v(x1, y, z0), v(x1, y, z1), v(x0, y, z1)]; W.quad("flags", q, [(k[0], k[2]) for k in q], (.85, .82, .75), UP); W.solid(q, [(0, 1, 2, 3)])


class Hall:
    """Things, lights and the way through a great room, for data/valroche_rooms.json."""
    def __init__(self, kind, x0, x1, z0, z1, y=FLOOR):
        self.y = y; self.out = dict(spots=[], rooms=[[kind, x0, x1, z0, z1, y]], things=[], lights=[], walk=[], door=None)

    def put(self, name, x, z, yaw=0, y=0., light=0.):
        self.out["things"].append([name, x, self.y + y, z, yaw])
        if light:
            self.out["lights"].append([x, self.y + y + 1.6, z, light, 9.])

    def hang(self, x, z, y, top):
        W.beam("iron", v(x, y - .05, z), v(x, top, z), .035, (1.2, 1.2, 1.2)); self.out["things"].append(["chandelier", x, y, z, 0]); self.out["lights"].append([x, y - 1.1, z, 3.4, 16.])

    def stand(self, use, x, z, yaw, *path):
        """A place for the townsfolk, reached from the first two points of the way."""
        self.out["spots"].append([use, x, self.y, z, yaw, 2, list(path) + [(x, z)]])

    def way(self, *points):
        self.out["walk"] = [list(p) for p in points]


def rose(f, s, y, r, spokes=12, lit=True):
    ring = lambda k, i, n, o=.02: f.at(s + math.cos(2 * math.pi * i / n) * k, y + math.sin(2 * math.pi * i / n) * k, o); n = 24
    W.quad("lamp" if lit else "dark", [ring(r, i, n) for i in range(n)], [(0, 0)] * n, (.8, .7, .75), f.n)
    for k, w, o in ((r + .12, .34, .3), (r * .62, .12, .16), (r * .28, .12, .16)):
        for i in range(n):
            W.beam("trim", ring(k, i, n), ring(k, i + 1, n), w, tone((1., .97, .87)), o)
    for i in range(spokes):
        W.beam("trim", ring(r * .28, i, spokes), ring(r * 1.02, i, spokes), .1, PALE)
        g = ring(r * .82, i + .5, spokes); a = r * .15
        for j in range(6):
            e, h = math.pi / 3 * j, math.pi / 3 * (j + 1); W.beam("trim", g + (f.t * math.cos(e) + UP * math.sin(e)) * a, g + (f.t * math.cos(h) + UP * math.sin(h)) * a, .06, PALE)


def box_solid(x0, x1, y0, y1, z0, z1):
    W.solid([v(x, y, z) for y in (y0, y1) for x, z in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)])


def planks(f, s, w, spring, crown):
    n = 10
    for i in range(n):
        e = -1 + 2 * (i + .5) / n; h = min(b for a, b in pointed(s, w, spring, crown, .6) if abs(a - s - e * w / 2) < w / n) - .05
        W.beam("wood", f.at(s + e * w / 2, .25, .08), f.at(s + e * w / 2, h, .08), w / n * .94, tone((.42, .33, .24), .7, 1.1), .06)
    for e in (-1, 1):
        for y in (.8, 1.9, spring - .2):
            W.beam("iron", f.at(s + e * w * .47, y, .13), f.at(s + e * w * .08, y, .13), .04, (1.2, 1.15, 1.1), .12)


def portal(f, s, w, spring, crown, gable=True, ajar=False):
    """Nested orders around plank doors, steps before them, a gable with a needle above."""
    for i in range(3):
        k = w + .55 * i; line = pointed(s, k, spring, crown + .32 * i, .6); o = .12 + .22 * i
        for (a, b), (c, d) in zip(line, line[1:]):
            W.beam("trim", f.at(a, b, o), f.at(c, d, o), .3, tone((1., .97, .87)), .3)
        for e in (-1, 1):
            x = s + e * k / 2; W.tube([f.at(x, -.1, o), f.at(x, spring * .5, o), f.at(x, spring, o)], [.13, .13, .13], "trim", 8, (.95, .92, .84), 0); W.cbox("trim", f.at(x, spring - .1, o), (.4, .2, .4), 0, PALE, bottom=True); W.cbox("trim", f.at(x, -.1, o), (.42, .5, .42), 0, PALE)
    line = pointed(s, w, spring, crown, .6)
    if ajar:        # the leaves stand open against the wall inside
        for e in (-1, 1):
            d = -f.n * .97 - f.t * e * -.24; o = f.at(s + e * w / 2, 0, -.45)
            for i in range(5):
                k = (i + .5) / 5; h = spring + (crown - spring) * math.sqrt(max(0, 1 - (1 - k) ** 2)) * .9; W.beam("wood", o + d * k * w / 2 + UP * .27, o + d * k * w / 2 + UP * h, w / 10 * .94, tone((.42, .33, .24), .7, 1.1), .06)
            for y in (.8, 1.9, spring - .2):
                W.beam("iron", o + d * .05 + UP * y, o + d * w * .46 + UP * y, .04, (1.2, 1.15, 1.1), .12)
    else:
        W.quad("dark", [f.at(s - w / 2, 0, .02)] + [f.at(a, b, .02) for a, b in line] + [f.at(s + w / 2, 0, .02)], [(0, 0)] * (len(line) + 2), (1, 1, 1), f.n)
        planks(f, s, w, spring, crown)
    for i in range(3):
        k = w / 2 + 1.1 + .35 * i; W.box("trim", f.at(s - k, -.6, 0), f.t * 2 * k, f.n * (1.1 + .4 * i), UP * (.85 - .16 * i), tone((.86, .84, .76), .95, 1.03))
    k = w / 2 + 1.1; W.solid([f.at(s - k, .25, 0), f.at(s + k, .25, 0), f.at(s + k, .25, 1.1), f.at(s - k, .25, 1.1), f.at(s + k, -.25, 2.9), f.at(s - k, -.25, 2.9)], [(0, 1, 2, 3), (3, 2, 4, 5)])
    if gable:
        k = w / 2 + 1.; top = crown + 2.6; a, b, c = f.at(s - k, spring + .5, .66), f.at(s + k, spring + .5, .66), f.at(s, top, .66)
        for e in (a, b):
            W.beam("trim", e - f.n * .3, c - f.n * .3, .7, PALE, .22)
            for i in range(1, 6):
                W.spike(e + (c - e) * i / 6 - f.n * .3 + UP * .1, .55, .09)
            W.beam("ashlar", at(e, -.6) - f.n * .33, e - f.n * .33 + UP * .2, .62, (1, 1, 1)); pinnacle(e - f.n * .33, e[1] + .1, .3, 1.8)
        W.spike(c - f.n * .3, 1.9, .17)


def flyer(p, q):
    """Half arch from a pier p to the wall q."""
    n = 7; line = lambda k: p + (q - p) * k + UP * (math.sin(k * math.pi / 2) * .9 * (q[1] - p[1]) * .5 - 0)
    pts = [at(p + (q - p) * k, p[1] + (q[1] - p[1]) * math.sin(k * math.pi / 2)) for k in np.linspace(0, 1, n + 1)]
    for a, b in zip(pts, pts[1:]):
        W.beam("trim", a, b + (b - a) * .05, .5, tone((.95, .92, .84)), .5)
    a, b = p + UP * .9, q + UP * .75
    for i in range(5):
        W.beam("trim", a + (b - a) * i / 5, a + (b - a) * (i + .96) / 5, .6, tone(PALE), .3)


def scaffold(o, a, b, w, d, y0, y1):
    """Poles and planks along one side of a tower, o its corner, a along, b away from the wall."""
    n = max(2, round(w / 2.4)); m = max(2, round((y1 - y0) / 2.3))
    for i in range(n + 1):
        for k in (0, 1):
            q = o + a * w * i / n + b * (.25 + k * d); W.beam("haft", at(q, y0), at(q, y1 + R.uniform(.2, 1.4)), .14, tone((.45, .37, .28)))
    for j in range(1, m + 1):
        y = y0 + (y1 - y0) * j / m
        for k in (0, 1):
            W.beam("haft", at(o - a * .5 + b * (.25 + k * d), y - .12), at(o + a * (w + .5) + b * (.25 + k * d), y - .12), .11, tone((.45, .37, .28)))
        for i in range(n + 1):
            W.beam("haft", at(o + a * w * i / n, y - .2), at(o + a * w * i / n + b * (d + .5), y - .2), .1, tone((.45, .37, .28)))
        for k in range(4):
            if R.random() < .85:
                W.beam("wood", at(o + a * R.uniform(-.3, .5) + b * (.4 + k * d / 4), y), at(o + a * (w - R.uniform(-.3, .8)) + b * (.4 + k * d / 4), y), d / 4.4, tone(BOARD, .7, 1.1), .06)
    for i in range(n):
        for j in range(m):
            if (i + j) % 2:
                W.beam("haft", at(o + a * w * i / n + b * (d + .25), y0 + (y1 - y0) * j / m), at(o + a * w * (i + 1) / n + b * (d + .25), y0 + (y1 - y0) * (j + 1) / m), .09, tone((.45, .37, .28)))


def nave_inside(x0, x1, z, nave, aisle, high, rise, back):
    """Arcades on clustered piers, open timber roof, pews, the altar on its steps under the east windows."""
    W.chunk = "inside"; h = Hall("cathedral", back, x1 - .5, -nave, nave); paving(back, x1 - .4, -z + .4, z - .4, FLOOR); west = [v(back, FLOOR, z), v(back, FLOOR, -z), v(back, high, -z), v(back, high, z)]
    W.quad("ashlar", west, [(0, 0), (2 * z, 0), (2 * z, high), (0, high)], (1, 1, 1), X); W.solid(west, [(0, 1, 2, 3)]); W.quad("ashlar", [v(back, high, nave + .3), v(back, high, -nave - .3), v(back, high + rise + .4, 0)], [(0, 0), (10, 0), (5, rise)], (1, 1, 1), X)
    n, l = 5, x1 - .5 - back; step = l / n
    for s in (-1, 1):
        W.arches(v(back, 0, s * (nave - .1)), v(x1 - .5, 0, s * (nave - .1)), FLOOR, aisle + .05, [(step * i + .55, step * (i + 1) - .55, 3.9, 6.1, .6) for i in range(n)], .8, back=True, n=-Z * s)
        for i in range(n + 1):
            c = v(back + step * i, 0, s * (nave + .3)); W.cbox_solid(at(c, FLOOR), 1.1, 6)
            for a, k in ((-.55, -.55), (.55, -.55), (-.55, .55), (.55, .55)) if 0 < i < n else ():
                q = c + v(a, 0, k); W.tube([at(q, FLOOR), at(q, 2.), at(q, 3.9)], [.13] * 3, "trim", 8, (.95, .92, .84), 0); W.cbox("trim", at(q, 3.8), (.36, .2, .36), 0, PALE, bottom=True); W.cbox("trim", at(q, FLOOR), (.4, .4, .4), 0, PALE)
            if 0 < i < n:       # wall shaft up to the truss
                q = v(c[0], 0, s * (nave - .28)); W.tube([at(q, 5.6), at(q, 9.), at(q, 12.9)], [.14] * 3, "trim", 8, (.95, .92, .84), 0); W.cbox("trim", at(q, 12.8), (.5, .3, .5), 0, PALE, bottom=True); W.beam("wood", at(q, 13.1), v(c[0], high - .1, s * 2.4), .24, DARKWOOD)
        W.band([v(back, 0, s * (nave - .5)), v(x1 - .5, 0, s * (nave - .5))], 8.6, .16, .22, col=PALE)
        W.quad("wood", [v(back, 6.75, s * z), v(x1, 6.75, s * z), v(x1, 8.75, s * nave), v(back, 8.75, s * nave)], [(0, 0), (25, 0), (25, 4.5), (0, 4.5)], (.42, .36, .3), -UP)
    for i in range(1, n):
        x = back + step * i; W.beam("wood", v(x, high - .1, -nave), v(x, high - .1, nave), .32, DARKWOOD, .36); W.beam("wood", v(x, high, 0), v(x, high + rise - .2, 0), .26, DARKWOOD)
        for s in (-1, 1):
            W.beam("wood", v(x, high, s * nave), v(x, high + rise - .2, 0), .24, DARKWOOD, .3); W.beam("wood", v(x, high + .6, 0), v(x, high + 3., s * 2.4), .2, DARKWOOD)
    W.quad("wood", [v(back, high + .06, -nave), v(-2.4, high + .06, -nave), v(-2.4, high + .06, nave), v(back, high + .06, nave)], [(0, 0), (6, 0), (6, 10), (0, 10)], (.4, .34, .28), -UP)
    for i, (a, k) in enumerate(((12.1, 4.1), (12.6, 3.6))):        # steps of the choir
        W.box("trim", v(a, FLOOR, -k), X * (x1 - .5 - a), Z * 2 * k, UP * .16 * (i + 1), PALE, top="flags") if False else W.box("trim", v(a, FLOOR, -k), X * (x1 - .5 - a), Z * 2 * k, UP * .16 * (i + 1), PALE)
    box_solid(12.6, x1 - .5, FLOOR, FLOOR + .32, -3.6, 3.6); W.solid([v(11.9, FLOOR, -4), v(11.9, FLOOR, 4), v(12.6, FLOOR + .32, 4), v(12.6, FLOOR + .32, -4)], [(0, 1, 2, 3)])
    h.put("altar", 14.9, 0, 270, .32, 2.2); h.put("candles", 14.2, 2.7, 270, .32, 1.6); h.put("candles", 14.2, -2.7, 270, .32, 1.6)
    for x in (-6.2, -3.6, 2.6, 5.2, 7.8, 10.2):
        for k in (-2.35, 2.35):
            h.put("pews", x, k, 270)
    for x in (-4.6, 3.6, 10.4):
        h.hang(x, 0, 7.6, high - .1)
    for x, k, yaw in ((-6., -8.1, 0), (3.9, -8.1, 0), (9.1, -8.1, 0), (6.6, 8.1, 180), (11.8, 8.1, 180)):
        h.put("candles", x, k, yaw, 0, 1.5)
    for x, k, yaw in ((-3.4, -7.9, 0.), (6.6, -7.9, 0.), (11.8, -7.9, 0.), (4., 7.9, math.pi), (9.2, 7.9, math.pi)):
        W.statue(v(x, FLOOR, k), 2.1, yaw)
    h.put("shelf_candles", back + .35, 2.2, 90); h.put("coffins", back + 1.1, -6.9, 90); h.put("board", back + .8, 6.8, 90)
    for i, (x, k) in enumerate(((-1., -6.9), (14., -6.9), (14., 6.9))):     # tombs of the first families
        W.cbox("trim", v(x, FLOOR, k), (2.3, .85, 1.05), 0, PALE, solid=True); W.cbox("ashlar", v(x, FLOOR + .85, k), (2.5, .16, 1.25), 0, (1, 1, 1), bottom=True); W.boulder(v(x, FLOOR + 1.12, k), .75, i, (.9, .87, .8), "trim", False)
    h.way((-.1, -.05, z + 3.4), (-.1, FLOOR, z - 1.2), (-.95, FLOOR, 4.), (-.95, FLOOR, 0), (11.2, FLOOR, 0)); homes.ROOMS[1] = h.out; mid = (-.95, 3.6); aisle_, choir = (-.95, 0.), (11.3, 0.)
    h.stand("work", 13.4, 0, 270, mid, aisle_, choir); h.stand("work", 13.4, 2.6, 270, mid, aisle_, choir); h.stand("work", -7., -6.4, 90, mid, (-.95, -6.9)); h.stand("work", 6.6, -7., 0, mid, (-.95, -6.4), (6.6, -6.4)); h.stand("work", 9.1, 7.2, 180, (-.1, 7.)); h.stand("work", 3.9, -7.2, 0, mid, (-.95, -6.4))
    for x in (-6.2, -3.6, 2.6, 5.2, 7.8, 10.2):
        for k in (-1, 1):
            h.stand("rest", x + .46, 1.95 * k, 270, mid, aisle_, (x + .46, 0))
    for x, k in ((3.9, 6.6), (11.8, 6.6), (11.8, -6.6), (-6., -7.1), (1.6, 6.9), (9.1, -7.)):
        h.stand("rest", x, k, 180 if k > 0 else 0, *(((-.1, 7.),) if k > 0 else (mid, (-.95, -6.4))))
    for i in range(len(h.out["spots"])):       # the first step up to the altar
        if h.out["spots"][i][1] > 12.6 and abs(h.out["spots"][i][3]) < 3.6:
            h.out["spots"][i][2] += .32


def cathedral(b):
    """Nave with aisles, west front between two unequal towers. The building stopped when the mint closed."""
    W.chunk = "nave"; w, d = b["w"], b["d"]; x0, x1, z = -w / 2, w / 2, d / 2; nave, aisle, high, back = 4.9, 6.8, 15.2, -8.6; rise = 6.6
    south, north = Face(v(back, 0, z), v(x1, 0, z), Z), Face(v(x1, 0, -z), v(back, 0, -z), -Z); bays = [-5.8, 5.3, 9.6, 13.9]; piers = [-3.7, 3.4, 7.45, 11.75, 15.9]
    for f, places in ((south, [k - back for k in bays]), (north, [x1 - k for k in [-5.8, -1., 3.6, 8., 12.6]])):
        gate = (-.1 - back - 1.3, -.1 - back + 1.3, 3., 5., .6) if f is south else None
        lancets(f, 1.9, 4., 5.7, aisle, places, 1.7, .6, base=DEEP, inner=True, door=gate)
        for a, c in ((0, gate[0] - .3), (gate[1] + .3, f.l)) if gate else ((0, f.l),):
            W.band([f.at(a, 0), f.at(c, 0)], .2, .16, .4, col=PALE)
        W.band([f.p, f.q], aisle - .3, .18, .3, col=PALE)
        W.parapet([f.at(0, 0, -.1), f.at(f.l, 0, -.1)], aisle, .5, .95, .3, .3, .7, .5, 3, solid=False)
    for s in (-1, 1):
        f = Face(v(back, 0, z * s), v(x1, 0, z * s), Z * s)
        up = Face(v(back, 0, nave * s), v(x1, 0, nave * s), Z * s) if s > 0 else Face(v(x1, 0, -nave), v(back, 0, -nave), -Z)
        lancets(up, 9.4, 12.1, 13.8, high, [abs(k - up.p[0]) for k in (-6.2, -1.6, 2.9, 7.2, 11.5)] + [abs(15.2 - up.p[0])], 1.9, .7, base=aisle, inner=True)
        W.band([up.p, up.q], high - .35, .2, .35, col=PALE); W.band([up.p, up.q], 9., .14, .24, col=PALE)
        a, c = v(back, 9., nave * s), v(x1, 9., nave * s); shingles(a, c, at(c + Z * s * (z - nave - .5), aisle + .15), at(a + Z * s * (z - nave - .5), aisle + .15), ROOFS["slate"], .03)
        for x in piers if s > 0 else [-3.4, 1.3, 5.8, 10.3, 15.9]:
            castle.buttress(v(x, 0, z * s), X, Z * s, 1.05, DEEP, ((1.6, 3.4), (1.05, 6.6))); W.cbox("ashlar", v(x, aisle - 1.2, (z + .15) * s), (1.05, 3.6, 1.2), 0, (1, 1, 1)); pinnacle(v(x, 0, (z + .15) * s), aisle + 2.4, .42, 2.8); flyer(v(x, aisle + .9, (z - .3) * s), v(x, 12.4, nave * s))
    # Roof of the finished part, bare rafters behind the towers.
    r = Roof(v((x1 - 2.6) / 2, high, 0), X, x1 + 2.6, nave + .1, rise, "slate", over=.35, verge=.0, stone=True); r.build()
    for i in range(8):
        x = -8.2 + i * .75
        for s in (-1, 1):
            if (i, s) not in ((2, 1), (5, -1), (6, -1)):
                W.beam("wood", v(x, high + .05, nave * s), v(x, high + rise + .1, 0), .2, tone(DARKWOOD), .28)
        W.beam("wood", v(x, high + 2.4, -nave * .62), v(x, high + 2.4, nave * .62), .16, tone(DARKWOOD))
    W.beam("wood", v(-8.6, high + rise + .1, 0), v(-2.4, high + rise + .1, 0), .22, DARKWOOD); W.quad("dark", [v(back, high - .1, -nave), v(-2.6, high - .1, -nave), v(-2.6, high - .1, nave), v(back, high - .1, nave)], [(0, 0)] * 4, (1, 1, 1), UP)
    # East end: three tall windows under a rose, needles at the corners.
    e = Face(v(x1, 0, nave + .3), v(x1, 0, -nave - .3), X); lancets(e, 3.2, 8.2, 10.2, high, [2.1, e.l / 2, e.l - 2.1], 1.9, .9, base=DEEP, inner=True); W.quad("ashlar", [e.at(0, high), e.at(e.l, high), e.at(e.l / 2, high + rise + .8)], [(0, 0), (e.l, 0), (e.l / 2, rise)], (1, 1, 1), X); W.quad("ashlar", [e.at(0, high, -.6), e.at(e.l, high, -.6), e.at(e.l / 2, high + rise + .8, -.6)], [(0, 0), (e.l, 0), (e.l / 2, rise)], (1, 1, 1), -X)
    rose(e, e.l / 2, high + 1.5, 1.35, 8); stained(e, [e.at(e.l / 2 + math.cos(g) * 1.35, high + 1.5 + math.sin(g) * 1.35, -.6) for g in np.arange(0, 6.2, math.pi / 10)])
    for s in (-1, 1):
        W.beam("trim", e.at(e.l / 2 + s * (e.l / 2 + .1), high - .1, -.3), e.at(e.l / 2, high + rise + .9, -.3), .8, PALE, .24); castle.buttress(v(x1, 0, s * (nave - .1)), Z, X, 1.1, DEEP, ((1.3, 5.), (.8, 11.5))); W.cbox("ashlar", v(x1 - .4, high - 1., s * nave), (1.2, 2.4, 1.2), 0, (1, 1, 1)); pinnacle(v(x1 - .4, 0, s * nave), high + 1.3, .45, 3.2)
        g = Face(v(x1, 0, s * z if s > 0 else -nave), v(x1, 0, nave if s > 0 else -z), X); lancets(g, 1.9, 4., 5.7, aisle, [g.l / 2], 1.6, .5, base=DEEP, inner=True); W.quad("ashlar", [v(x1, aisle, s * z), v(x1, aisle, s * nave), v(x1, 9.2, s * nave)], [(0, 0), (4, 0), (4, 2.4)], (1, 1, 1), X)
    W.spike(v(x1 - .3, high + rise + .7, 0), 2.6, .26)
    portal(south, -.1 - back, 2.6, 3., 5., ajar=True); rose(Face(v(-4, 0, z + .02), v(4, 0, z + .02), Z), 3.9, 6.05, .5, 6)
    # West front.
    W.chunk = "front"; west = Face(v(x0 + 1.1, 0, -2.6), v(x0 + 1.1, 0, 2.6), -X); W.box("ashlar", v(x0 + 1.1, DEEP, -2.6), X * 7, Z * 5.2, UP * (17.5 - DEEP), uv=(2.,), top="flags"); W.quad("ashlar", [west.at(0, 17.5), west.at(5.2, 17.5), west.at(2.6, 21.6)], [(0, 0), (5.2, 0), (2.6, 4)], (1, 1, 1), -X); W.quad("ashlar", [west.at(0, 17.5, -.6), west.at(5.2, 17.5, -.6), west.at(2.6, 21.6, -.6)], [(0, 0), (5.2, 0), (2.6, 4)], (1, 1, 1), X)
    portal(west, 2.6, 2.5, 3.2, 5.3); rose(west, 2.6, 11.6, 2.05, 12)
    for e in (0, 5.2):
        W.beam("trim", west.at(e, 17.5, -.3), west.at(2.6, 21.7, -.3), .8, PALE, .24)
    W.spike(west.at(2.6, 21.6, -.3), 2.4, .22)
    for i in range(5):      # saints over the door, one place is empty
        W.box("dark", west.at(.35 + i * .95, 14.5, 0), west.t * .7, west.n * .01, UP * 1.9, (1, 1, 1))
        if i != 3:
            W.statue(west.at(.7 + i * .95, 14.3, .25), 1.5, -math.pi / 2)
    W.band([west.p, west.q], 14.1, .3, .25, col=PALE); W.col.pop("front", None)
    for s, top in ((1, 30.5), (-1, 20.)):
        side = 7.3; c = v(x0 + side / 2 + .2, 0, s * (z - side / 2 + .45)); q = [c + v(i * side / 2, 0, j * side / 2) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        W.prism(q, DEEP, top, "ashlar", "flags", solid=False); W.band(q, .2, .2, .45, True, PALE)
        for y in np.arange(7.2, top - 1, 6.6):
            W.band(q, y, .2, .32, True, PALE)
        for i in range(4):
            a, k = q[i], q[(i + 1) % 4]; o = unit((a + k) / 2 - c); f = Face(a, k, o)
            if np.dot(np.cross(f.t, UP), o) > 0:
                pass
            for y in np.arange(8.6, top - 4.6, 6.6):      # louvred pairs, blind on the sides to the nave
                for e in (-1.15, 1.15):
                    m = f.l / 2 + e; line = pointed(m, 1.35, y + 2.7, y + 4., .7); W.quad("dark", [f.at(m - .67, y, .03)] + [f.at(a1, b1, .03) for a1, b1 in line] + [f.at(m + .67, y, .03)], [(0, 0)] * (len(line) + 2), (1, 1, 1), o)
                    for (a1, b1), (a2, b2) in zip(line, line[1:]):
                        W.beam("trim", f.at(a1, b1, .08), f.at(a2, b2, .08), .22, tone((1., .97, .87)), .22)
                    for g in (-.67, .67):
                        W.beam("trim", f.at(m + g, y - .1, .08), f.at(m + g, y + 2.75, .08), .2, PALE)
                    for g in range(6):
                        W.beam("wood", f.at(m - .6, y + .3 + g * .48, .1), f.at(m + .6, y + .3 + g * .48, .1), .3, tone(DARKWOOD), .05)
                    W.box("trim", f.at(m - .85, y - .22, 0), f.t * 1.7, o * .24, UP * .18, PALE, bottom=True)
            for e, h in ((.62, 1), (f.l - .62, -1)):
                castle.buttress(f.at(e, 0), f.t, o, 1.15, DEEP, ((1.25, 6.), (.85, 12.8), (.5, top - 3.)) if top > 25 else ((1.25, 6.), (.8, 12.8)))
        if s > 0:       # the tall one waits for a spire
            W.parapet([k + (k - c) * .02 for k in q] + [q[0] + (q[0] - c) * .02], top, .8, 1.5, .5, .4, 1.1, .8, 5, solid=False)
            for k in q:
                W.cbox("ashlar", at(k - (k - c) * .06, top), (1.3, 2.2, 1.3), 0, (1, 1, 1)); pinnacle(k - (k - c) * .06, top + 2.2, .5, 3.4)
            scaffold(q[3], X, Z * s, side, 1.5, 22.6, top + 2.)
            # Crane left standing since the money ran out.
            o = at(c, top); W.beam("wood", o, o + UP * 5.6, .4, DARKWOOD); W.beam("wood", o + v(1.6, 5.2, 0), o + v(-6.4, 6.6, 0), .32, DARKWOOD); W.beam("wood", o + UP * 2.4, o + v(-3.2, 5.8, 0), .22, DARKWOOD); W.beam("cloth", o + v(-6.1, 6.4, 0), o + v(-6.1, -3., 0), .05, (.6, .5, .35)); W.cbox("trim", o + v(-6.1, -3.8, 0), (1., .8, .8), .3, PALE)
            for x in (-.4, .4):
                homes.wheel(o + v(1.1, 1.75, x), Z, 1.6)
        else:
            W.parapet([k + (k - c) * .02 for k in q] + [q[0] + (q[0] - c) * .02], top - .2, .6, 2.6, .7, 1.3, 1.4, 1., 8, solid=False); scaffold(q[0], X, -Z, side, 1.5, 0, top); W.ladder(q[0] + v(-.1, 0, -1.2), q[0] + v(1.2, 4.6, -1.), .5, Z)
    nave_inside(x0, x1, z, nave, aisle, high, rise, back)
    for s in (-1, 1):
        box_solid(x0 - .9, x0 + 7.6, DEEP, 15, s * (z - 6.8) if s > 0 else -z - 1.3, z + 1.3 if s > 0 else -(z - 6.8))
    # Builders' yard and first graves.
    W.chunk = "yard"
    for name, p in (("stones", v(8.2, 0, z + 3.4)), ("graves", v(12.6, 0, z + 3.2)), ("tools", v(4.6, 0, z + 2.6)), ("lantern", v(-3.6, 0, z + 3.6)), ("board", v(-6.6, 0, z + 3.8))):
        THINGS[name][0](p)
    W.chunk = "leaves"; castle.ivy(v(13.9, .1, z + .1), X, UP, 2.2, 6.4, 420, castle.IVY + castle.RUST[:2], .36, Z); castle.ivy(v(x1 + .1, .1, 3.), Z, UP, 1.6, 9., 360, castle.IVY, .36, X)


def grove(b):
    """Older than the town: a round chapel among standing stones and golden trees."""
    W.chunk = "shrine"; c = v(0, 0, -.6); o = castle.octagon(c, 4.3)
    W.prism(o, DEEP, .45, "ashlar", "flags", solid=False, batter=.2); q = castle.octagon(c, 3.7); W.band(q, .45, .2, .3, True, PALE); W.band(q, 4.9, .22, .34, True, PALE)
    for i in range(8):
        a, k = q[i], q[(i + 1) % 8]; n = unit((a + k) / 2 - c); a, k = (a, k) if np.dot(np.cross(k - a, UP), n) < 0 else (k, a); f = Face(a, k, n)
        lancets(f, .45, 2.2, 3.5, 5.2, [], inner=True, door=(f.l / 2 - .75, f.l / 2 + .75, 2.2, 3.5, .6) if n[2] > .9 else None)
        if n[2] > .9:
            portal(f, f.l / 2, 1.5, 2.2, 3.5, False, True)
        else:
            m = f.l / 2; line = pointed(m, 1.1, 3., 4.1, .7); W.quad("lamp", [f.at(m - .55, 1.6, .03)] + [f.at(x, y, .03) for x, y in line] + [f.at(m + .55, 1.6, .03)], [(0, 0)] * (len(line) + 2), (.6, .75, .9), n); stained(f, [f.at(m - .55, 1.6, -.5)] + [f.at(x, y, -.5) for x, y in line] + [f.at(m + .55, 1.6, -.5)])
            for (x, y), (x2, y2) in zip([(m - .55, 1.6)] + line, line + [(m + .55, 1.6)]):
                W.beam("trim", f.at(x, y, .06), f.at(x2, y2, .06), .2, tone(PALE), .2)
            W.beam("trim", f.at(m, 1.6, .05), f.at(m, 3.7, .05), .08, PALE)
        castle.buttress(a, unit(np.cross(unit(a - c), UP)), unit(a - c), .6, .2, ((.6, 2.2), (.35, 4.2)))
    homes.cone(c, 4.4, 5.1, 7.2, "dark"); h = Hall("grove", -3., 3., -3.4, 2.4, .45); W.quad("wood", [at(p, 5.) for p in q], [(p[0], p[2]) for p in q], (.42, .36, .3), -UP); W.solid([at(p, .45) for p in o], [tuple(range(8))])
    W.solid([v(-1.6, -.2, c[2] + 6.9), v(1.6, -.2, c[2] + 6.9), v(1.6, .45, c[2] + 4.3), v(-1.6, .45, c[2] + 4.3)], [(0, 1, 2, 3)])
    for i in range(8):
        W.beam("wood", at(q[i], 4.85), at(c, 4.95), .22, DARKWOOD, .26); W.tube([at(q[i] + (c - q[i]) * .16, y) for y in (.45, 2.5, 4.8)], [.12] * 3, "trim", 8, PALE, 0)
    # The stone the chapel was built around.
    W.rock(at(c, .3), 2.7, .8, (.04, -.03), 4, (1., 1., .95), taper=.6); W.cbox_solid(at(c, .45), 1.3, 2.4); homes.lathe("trim", at(c, .45), [(0, 1.15), (.16, 1.1), (.18, .7)], PALE, 12)
    for a, e in (((0, .2), (0, 1.3)), ((0, 1.3), (.24, .95)), ((0, .9), (-.24, .6)), ((-.2, .2), (.2, .2))):
        W.beam("rune", c + v(a[0], 1.1 + a[1], .74), c + v(e[0], 1.1 + e[1], .74 - e[1] * .06), .05, (.8, .8, .8))
    h.put("candles", -2.2, -2.2, 45, 0, 1.4); h.put("candles", 2.2, -2.2, 315, 0, 1.4); h.put("bench", -2.95, -.6, 90); h.put("bench", 2.95, -.6, 270); h.put("herbs", 0, -3.45, 0); h.out["lights"].append([0, 2.4, .9, 1.2, 6.]); h.way((0, -.05, 7.6), (0, .45, 1.5), (-1.7, .45, .6)); homes.ROOMS[2] = h.out
    h.stand("work", 1.75, -1.6, 45, (1.7, .8)); h.stand("rest", -1.9, .4, 300); h.stand("rest", 1.9, .6, 60); h.stand("rest", -1.8, -1.7, 235, (-1.9, .4))
    # Standing stones with worn signs, bowls of light between them.
    for i in range(9):
        g = math.pi * (.62 + i * .22); p = v(math.cos(g) * 7., -.4, -.6 + math.sin(g) * 5.9); h = R.uniform(2., 3.3); W.rock(p, h, .75, (R.uniform(-.1, .1), R.uniform(-.1, .1)), i, (1., 1., .95), taper=.6)
        if i % 3 == 1:
            k = unit(at(c - p, 0)); u = np.cross(UP, k)
            for a, e in (((0, .4), (0, 1.1)), ((0, 1.1), (.18, .85)), ((0, .75), (-.18, .55))):
                f0 = p + UP * h * .35 + k * .62; W.beam("rune", f0 + u * a[0] + UP * a[1], f0 + u * e[0] + UP * e[1], .04, (.6, .6, .6))
    for x in (-2.6, 2.6):
        lathe("trim", v(x, 0, 4.9), [(-.4, .35), (.1, .3), (.6, .16), (.85, .4), (1., .45), (.98, .3)], PALE, 10); flame(v(x, .95, 4.9), .15, .6); W.cbox_solid(v(x, 0, 4.9), .8, 1.)
    castle.slabs([v(-1.4, 0, 4.4), v(1.4, 0, 4.4), v(1.5, 0, 7.6), v(-1.5, 0, 7.6)], .02, .9, (.6, .9), (.8, .76, .62), 3, 0)
    W.chunk = "leaves"
    for x, z, h, k in ((-6., -4.9, 5.4, castle.GOLD), (6.2, -4.6, 6., castle.GOLD), (-7.2, 3.4, 4.6, castle.AMBER), (7.4, 2.9, 4.8, castle.GOLD), (0.4, -6.6, 6.4, castle.AMBER)):
        W.branch(v(x, -.4, z), UP + X * R.uniform(-.1, .1), h, .3, 3, .16, (.8, .76, .7), .1); W.crown(v(x, h + .6, z), (2.5, 2., 2.4), 1300, 0, k, .6); W.cbox_solid(v(x, 0, z), .6, 3)
    castle.ivy(v(-2.6, .4, 2.2), unit(v(1, 0, 1)), UP, 1.4, 4.2, 220, castle.IVY, .3, unit(v(-1, 0, 1)))


def stall(o, col, goods, yaw=0.):
    """Trestle counter with a striped cloth on poles."""
    for x in (-1.15, 1.15):
        W.beam("wood", o + v(x, 0, .5), o + v(x, 2.05, .5), .09, DARKWOOD); W.beam("wood", o + v(x, 0, -.6), o + v(x, 2.6, -.6), .09, DARKWOOD)
    for i in range(6):
        a, k = -1.25 + i * 2.5 / 6, -1.25 + (i + 1) * 2.5 / 6; W.cloth(o + v(a, 2.6, -.65), o + v(k, 2.6, -.65), o + v(k, 2.05, .7), o + v(a, 2.05, .7), .06, col if i % 2 else (.75, .7, .58), .1, 5)
    THINGS[goods][0](o)


def market(b):
    """Open hall: stone arcades, one great roof, stalls and lanterns in the shade."""
    W.chunk = "hall"; w, d = b["w"], b["d"]; x, z = w / 2, d / 2; floor = max(0., -b["slope"] * d) + .15; top = floor + 6.; g = lambda n, l: [(l * i / n + .55, l * (i + 1) / n - .55, floor + 2.9, floor + 4.9, .5) for i in range(n)]
    W.box("ashlar", v(-x, DEEP, -z), X * w, Z * d, UP * (floor - DEEP), uv=(1.,), top="flags"); W.solid([v(a, floor, c) for a, c in ((-x, -z), (x, -z), (x, z), (-x, z))], [(0, 1, 2, 3)])
    for p, q, n, l, k in ((v(-x, 0, z), v(x, 0, z), Z, w, 5), (v(x, 0, z), v(x, 0, -z), X, d, 4), (v(x, 0, -z), v(-x, 0, -z), -Z, w, 5), (v(-x, 0, -z), v(-x, 0, z), -X, d, 4)):
        W.arches(p, q, floor, top, g(k, l), .75, back=True, n=n); t = unit(q - p)
        for i in range(k + 1):
            c = p + t * l * i / k; c = c - n * .37 if 0 < i < k else c
            if 0 < i < k:
                castle.buttress(p + t * l * i / k, t, n, .7, DEEP, ((.6, floor + 1.3), (.35, floor + 4.))); W.cbox_solid(at(c, floor), 1.1, 5)
            elif i == 0:
                W.quoins(p, t, -n, floor, top, size=.9); W.cbox_solid(at(p + t * .3 - n * .3, floor), 1.2, 5)
        W.band([p, q], top - .3, .2, .3, col=PALE)
    for px in (-w / 6, w / 6):      # inner pillars and their arches of timber
        for pz in (-z / 3 + .3, z / 3 - .3):
            W.post(v(px, 0, pz), floor, floor + 3.6, .7, 0); W.beam("wood", v(px, floor + 3.6, pz), v(px, top + 1.4, pz), .34, DARKWOOD)
            for e in (-1, 1):
                W.beam("wood", v(px, floor + 3.7, pz), v(px + e * 1.8, top - .1, pz), .2, DARKWOOD); W.beam("wood", v(px, floor + 3.7, pz), v(px, top - .1, pz + e * 1.6), .2, DARKWOOD)
    for i in range(7):
        k = -x + .8 + (w - 1.6) * i / 6; W.beam("wood", v(k, top - .05, -z + .3), v(k, top - .05, z - .3), .28, DARKWOOD, .36)
    r = Roof(v(0, top, 0), X, w, z, 7.4, "clay", over=.6, verge=.0, stone=True); r.build()
    for f in homes.sides(w, d)[1::2]:
        W.quad("ashlar", [f.at(0, top), f.at(f.l, top), f.at(f.l / 2, top + 7.4)], [(0, 0), (f.l, 0), (f.l / 2, 7.4)], (1, 1, 1), f.n); homes.steps(f, top, 7.4); rose(f, f.l / 2, top + 2.6, 1.3, 8)
    for s, k in ((-5.6, 1), (0, 1), (5.6, 1), (-3, -1), (3, -1)):
        homes.dormer(r, s, k, lit=R.random() < .4)
    # Lantern turret with the bell that opens the trade.
    c = v(0, 0, 0); y = top + 7.; W.prism(castle.octagon(c, .95), y - 1.4, y + .5, "board" if False else "wood", "wood", (.4, .34, .28), solid=False)
    for p in castle.octagon(c, .8):
        W.beam("wood", at(p, y + .4), at(p, y + 2.1), .13, DARKWOOD)
    homes.cone(c, 1.2, y + 2.1, 3., "slate"); lathe("brass", v(0, y + 1., 0), [(0, .34), (.1, .3), (.4, .2), (.55, .12), (.6, .02)], (.8, .8, .8), 10)
    n = max(1, round((floor + .2) / .17)); fr = Face(v(-x, 0, z), v(x, 0, z), Z)
    for i in range(n):      # stair along the whole front
        W.box("trim", v(-x + .4, -.6, z), X * (w - .8), Z * (.3 * (n - i)), UP * (.6 + floor * (i + 1) / n - .0), tone((.86, .84, .76), .95, 1.04))
    W.solid([v(-x + .4, floor, z + .03), v(x - .4, floor, z + .03), v(x - .4, -.25, z + .3 * n + .5), v(-x + .4, -.25, z + .3 * n + .5)], [(0, 1, 2, 3)])
    W.chunk = "stalls"; h = Hall("market", -x + .5, x - .5, -z + .5, z - .5, floor); front = -.25; h.way((0, -.05, z + .3 * n + 1.6), (0, front + .2, z + .3 * n + .4), (0, floor, z - .4), (0, floor, 1.6)); homes.ROOMS[72] = h.out
    for sx, sz in ((-7.6, -4.6), (-3.6, -5.), (3.6, -5.), (7.6, -4.6), (-7.8, 1.4), (7.8, 1.4)):
        s = 1 if sx > 0 else -1; side = sx - s * 1.65; h.out["spots"].append(["counter", sx, floor, sz - 1.15, 180, 3, [(0, 1.6), (side, sz + 1.3), (side, sz - 1.15), (sx, sz - 1.15)]])
        for e in (-.75, .75):
            h.out["spots"].append(["rest", sx + e, floor, sz + 1.35, 0, 3, [(0, 1.6), (sx + e, sz + 1.35)]])
    for px, pz, yaw in ((-1.4, .2, 270), (.4, .4, 90), (1.6, 3.4, 45), (-2., 4., 200), (-5.4, 4.4, 90), (5.2, 4., 300)):
        h.out["spots"].append(["rest", px, floor, pz, yaw, 3, [(px, pz)]])
    h.out["spots"].append(["work", .9, floor, -2.6, 180, 3, [(0, 1.6), (1.9, -.4), (1.9, -2.6), (.9, -2.6)]])
    W.chunk = "goods"
    for i, (sx, sz, col, goods) in enumerate(((-7.6, -4.6, (.42, .12, .09), "pots"), (-3.6, -5., (.18, .24, .14), "bread"), (3.6, -5., (.4, .3, .12), "cheese"), (7.6, -4.6, (.16, .2, .28), "kettles"), (-7.8, 1.4, (.4, .3, .12), "candles"), (7.8, 1.4, (.42, .12, .09), "books"))):
        stall(v(sx, floor, sz), col, goods)
    for name, p in (("sacks", v(-7.8, floor, 5.)), ("barrels", v(7.6, floor, 5.)), ("scale", v(0, floor, -1.4)), ("crates", v(0, floor, -5.4))):
        THINGS[name][0](p)
    for px in (-w / 3, 0, w / 3):
        q = v(px, top - .3, 1.8); W.beam("iron", q, q - UP * 1.5, .025, (1.2, 1.2, 1.2)); W.cbox("lamp", q - UP * 1.95, (.26, .36, .26)); lathe("iron", q - UP * 1.6, [(0, .24), (.18, .04)], (1.1, 1.1, 1.1), 4); W.cbox("iron", q - UP * 2., (.34, .05, .34), 0, (1.1, 1.1, 1.1), bottom=True)


def chapel(b):
    """Burial chapel: steep dark roof, a bell in the open gable, the stair to the dead beside the door."""
    W.chunk = "chapel"; w, d = b["w"], b["d"]; x, z = w / 2, d / 2; eave, rise = 6.6, 9.; body = homes.sides(w, d)
    for i, f in enumerate(body):
        n = (4, 2, 5, 2)[i]; spots = homes.even(f, n, 2.6); spots = [s for s in (2.7, 6.3, f.l - 6.3, f.l - 2.7)] if i == 0 else spots
        lancets(f, 1.8, 4.2, 5.6, eave, spots, 1.25, .35, glass=((.6, .7, .9), (.9, .5, .4)), base=DEEP, inner=True, door=(w / 2 - 1.1, w / 2 + 1.1, 2.9, 4.7, .6) if i == 0 else None)
        for a, k in ((0, w / 2 - 1.4), (w / 2 + 1.4, w)) if i == 0 else ((0, f.l),):
            W.band([f.at(a, 0), f.at(k, 0)], .2, .16, .4, col=PALE)
        W.band([f.p, f.q], eave - .3, .18, .3, col=PALE)
        m = {0: (.5, 4.5, f.l - 4.5, f.l - .5)}.get(i, homes.even(f, 4, .5))
        for s in m:
            castle.buttress(f.at(s, 0), f.t, f.n, .8, DEEP, ((1., 2.6), (.6, 5.2)))
        if i % 2:
            W.quad("ashlar", [f.at(0, eave), f.at(f.l, eave), f.at(f.l / 2, eave + rise)], [(0, 0), (f.l, 0), (f.l / 2, rise)], (1, 1, 1), f.n); homes.steps(f, eave, rise); rose(f, f.l / 2, eave + 2.6, 1.4, 8); W.quad("ashlar", [f.at(0, eave, -.5), f.at(f.l, eave, -.5), f.at(f.l / 2, eave + rise, -.5)], [(0, 0), (f.l, 0), (f.l / 2, rise)], (1, 1, 1), -f.n); stained(f, [f.at(f.l / 2 + math.cos(g) * 1.4, eave + 2.6 + math.sin(g) * 1.4, -.5) for g in np.arange(0, 6.2, math.pi / 10)])
    Roof(v(0, eave, 0), X, w, z, rise, "dark", over=.5, verge=0, stone=True).build()
    portal(body[0], w / 2, 2.2, 2.9, 4.7, ajar=True)
    c = v(-x + 3.2, 0, 0); y = eave + rise - 1.2       # open bell cage on the ridge
    for e in (-1, 1):
        W.box("ashlar", v(c[0] + e * 1.05 - .3, y, -.6), X * .6, Z * 1.2, UP * 4., (1, 1, 1), uv=(1.,))
    W.gable(v(c[0] - 1.5, y + 4., .8), v(c[0] - 1.5, y + 4., -.8), X * 3., 1.5, y + 3.7, "slate", "ashlar", .15, (1, 1, 1), False); lathe("brass", v(c[0], y + 1.7, 0), [(0, .52), (.12, .46), (.6, .3), (.85, .2), (.95, .03)], (.7, .7, .65), 12); W.beam("wood", v(c[0] - 1., y + 2.8, 0), v(c[0] + 1., y + 2.8, 0), .16, DARKWOOD); W.spike(v(c[0], y + 5.4, 0), 1.7, .16)
    W.chunk = "inside"; h = Hall("burial", -x + .5, x - .5, -z + .5, z - .5); paving(-x + .4, x - .4, -z + .4, z - .4, FLOOR)
    for px in (-5.4, 0, 5.4):
        for k in (-3.1, 3.1):
            if px or k < 0:
                W.post(v(px, 0, k), FLOOR, 4.6, .6, 0); W.beam("wood", v(px, 4.6, k), v(px, eave + rise * (1 - abs(k) / z) - .2, k), .28, DARKWOOD)
                for e in (-1, 1):
                    W.beam("wood", v(px, 4.8, k), v(px + e * 1.6, eave - .1, k), .18, DARKWOOD)
        W.beam("wood", v(px, eave - .05, -z + .3), v(px, eave - .05, z - .3), .3, DARKWOOD, .36); W.beam("wood", v(px, eave + 4.4, -3.4), v(px, eave + 4.4, 3.4), .22, DARKWOOD)
    for k in (-3.1, 3.1):
        W.beam("wood", v(-x + .4, eave + .3, k), v(x - .4, eave + .3, k), .28, DARKWOOD, .34)
    h.put("altar", x - 1.7, 0, 270, 0, 2.); h.put("candles", x - 1.9, 2.6, 270, 0, 1.4); h.put("candles", x - 1.9, -2.6, 270, 0, 1.4)
    for px in (2.9, 5.7):
        for k in (-1.75, 1.75):
            h.put("pews", px, k, 270)
    for px, k, yaw in ((-3., -z + .9, 0), (3., -z + .9, 0), (7.4, -z + .9, 0)):      # the dead wait for the ground to thaw
        h.put("coffins", px, k + .4, yaw)
    W.cbox("trim", v(-6.6, FLOOR, 0), (2.6, .75, 1.2), 0, PALE, solid=True); W.cbox("ashlar", v(-6.6, FLOOR + .75, 0), (2.8, .14, 1.4), 0, (1, 1, 1), bottom=True); W.cloth(v(-7.7, 1.3, -.8), v(-5.5, 1.3, -.8), v(-5.5, 1.3, .8), v(-7.7, 1.3, .8), .03, (.24, .22, .22), .05, 5)
    h.put("candles", -9.2, 1.5, 90, 0, 1.4); h.put("candles", -9.2, -1.5, 90, 0, 1.4); h.put("shelf_candles", -3.8, z - .8, 180); h.put("herbs", 4., z - .9, 180); h.put("bench", 7.2, z - .55, 180); h.put("tools", -8., z - 1., 180)
    for px in (-5.4, 3.):
        h.hang(px, 0, 5.6, eave + 4.4)
    for px in (-9., 9.):
        W.statue(v(px, FLOOR, -5.6), 1.9, 0.)
    h.way((0, -.05, z + 3.4), (0, FLOOR, z - 1.4), (0, FLOOR, 0), (5.8, FLOOR, 0), (0, FLOOR, 0), (-4.4, FLOOR, 0)); homes.ROOMS[86] = h.out
    h.stand("work", x - 3.3, 0, 270, (0, 0)); h.stand("work", -4.6, 1.3, 90, (0, 0)); h.stand("work", 0, -5.4, 0, (0, -1.)); h.stand("rest", 3.36, 1.4, 270, (0, 0), (3.36, 0)); h.stand("rest", 3.36, -1.9, 270, (0, 0), (3.36, 0)); h.stand("rest", 6.16, 1.8, 270, (0, 0), (6.16, 0)); h.stand("rest", -5., -1.5, 90, (0, 0))
    W.chunk = "yard"; s = -b["slope"]; low = lambda k: b["slope"] * k
    q = v(x - 3.4, low(2.) - .1, z + 2.4)      # way down, closed with a grate
    W.gable(q + v(-1.5, 1.7, 1.2), q + v(1.5, 1.7, 1.2), v(0, 0, -2.6), 1.5, -1., "slate", "ashlar", .15, (1, 1, 1), False); W.quad("dark", [q + v(a, c, 1.32) for a, c in ((-.8, 0), (.8, 0), (.8, 1.3), (0, 1.9), (-.8, 1.3))], [(0, 0)] * 5, (1, 1, 1), Z); W.cbox_solid(q, 2.6, 3)
    for i in range(6):
        W.beam("iron", q + v(-.7 + i * .28, 0, 1.36), q + v(-.7 + i * .28, 1.6 - abs(i - 2.5) * .15, 1.36), .05, (1.2, 1.2, 1.2))
    W.beam("iron", q + v(-.8, .7, 1.38), q + v(.8, .7, 1.38), .06, (1.2, 1.2, 1.2)); W.cbox("bone", q + v(0, 2.1, 1.33), (.22, .26, .1), 0, (.9, .85, .7))
    for name, px, pz in (("graves", -7.6, 2.2), ("graves", -8., 3.9), ("graves", -4.6, 3.6), ("bare", -9.4, 5.)):
        THINGS[name][0](v(px, low(pz), z + pz))
    THINGS["lantern"][0](v(2.4, low(3), z + 3.)); W.chunk = "leaves"; castle.ivy(v(x - 1.6, .1, z + .1), X, UP, 1.6, 6., 300, castle.IVY, .34, Z)


def wooden_flight(a, b, c, d, rail=(False, True), rise=.19):
    """Open stairs of planks from the edge a-b to the edge d-c, with strings, rails and collision. rail = (side a-d, side b-c)."""
    n = max(1, round(abs(d[1] - a[1]) / rise)) if abs(d[1] - a[1]) > .05 else 0; m = n or max(2, round(np.linalg.norm(d - a) / .3))
    for i in range(m):
        f = (i + .5) / m; p, q = a + (d - a) * f, b + (c - b) * f; y = a[1] + (d[1] - a[1]) * (i + 1) / m if n else a[1]
        W.beam("wood", at(p, y - .03), at(q, y - .03), min(.42, np.linalg.norm(at(d - a, 0)) / m * 1.12), tone(BOARD, .65, 1.05), .06)
    for p, q, r in ((a, d, rail[0]), (b, c, rail[1])):
        W.beam("wood", p - UP * .2, q - UP * .2, .1, DARKWOOD, .3)
        if r:
            k = max(1, round(np.linalg.norm(q - p) / 1.3))
            for i in range(k + 1):
                o = p + (q - p) * i / k; W.beam("wood", o - UP * .25, o + UP * 1.05, .1, DARKWOOD)
            W.beam("wood", p + UP * 1.05, q + UP * 1.05, .1, DARKWOOD); W.beam("wood", p + UP * .55, q + UP * .55, .06, tone(BOARD, .6, .9)); W.solid([p - UP * .3, q - UP * .3, q + UP * 1.3, p + UP * 1.3], [(0, 1, 2, 3)])
    W.solid([a, b, c, d], [(0, 1, 2, 3)])


def climb(c, end, top):
    """Watchman's way to the fire: two flights along the end wall of the house, then a gallery winding round the tower."""
    W.chunk = "climb"; x0, x1 = end - .55, end - 1.75; high, bridge = 7.4, 11.2
    wooden_flight(v(x0, -.05, 5.6), v(x1, -.05, 5.6), v(x1, high, -5.), v(x0, high, -5.), (True, True)); wooden_flight(v(x0, high, -5.), v(x1, high, -5.), v(x1, high, -6.4), v(x0, high, -6.4), (True, False)); W.solid([v(x0, high, -6.4), v(x1, high, -6.4), v(x1, high + 1.3, -6.4), v(x0, high + 1.3, -6.4)], [(0, 1, 2, 3)])
    W.beam("wood", v(x0, high + 1.05, -6.4), v(x1, high + 1.05, -6.4), .1, DARKWOOD)
    # The second flight turns back beside the first one.
    x2 = x1 - 1.3; wooden_flight(v(x1 - .02, high, -6.4), v(x2, high, -6.4), v(x2, high, -5.), v(x1 - .02, high, -5.), (False, True)); W.beam("wood", v(x1, high + 1.05, -6.4), v(x2, high + 1.05, -6.4), .1, DARKWOOD); W.solid([v(x1, high, -6.4), v(x2, high, -6.4), v(x2, high + 1.3, -6.4), v(x1, high + 1.3, -6.4)], [(0, 1, 2, 3)])
    wooden_flight(v(x1 - .02, high, -5.), v(x2, high, -5.), v(x2, bridge, .6), v(x1 - .02, bridge, .6), (True, True))
    low, out = 3., 4.85; ring = lambda r, i, y: at(c, y) + v(math.cos(math.pi / 8 + math.pi / 4 * i), 0, math.sin(math.pi / 8 + math.pi / 4 * i)) * r / math.cos(math.pi / 8)
    first = ring(out, 3, bridge); wooden_flight(v(first[0] + .6, bridge, .6), v(x2, bridge, .6), v(x2, bridge, 2.2), v(first[0] + .6, bridge, 2.2), (False, False)); wooden_flight(v(x2, bridge, 2.2), v(x2, bridge, 2.2) + UP * 0, v(first[0], bridge, 2.2), v(first[0], bridge, 2.2), (True, False), 9.)
    W.beam("wood", v(x2, bridge + 1.05, .6), v(x2, bridge + 1.05, 2.2), .1, DARKWOOD); W.solid([v(x2, bridge, .6), v(x2, bridge, 2.2), v(x2, bridge + 1.3, 2.2), v(x2, bridge + 1.3, .6)], [(0, 1, 2, 3)])
    for x in (x0, x1, x2):       # trestle
        for z, y in ((-6.3, high), (-5., high)) + (((.6, bridge), (2.2, bridge)) if x == x2 else ()):
            W.beam("wood", v(x, -.6, z), v(x, y, z), .22, tone(DARKWOOD)); W.solid([v(x - .11, 0, z - .11), v(x + .11, 0, z + .11), v(x + .11, y, z + .11), v(x - .11, y, z - .11)], [(0, 1, 2, 3)])
    W.beam("wood", v(x2, .3, -5.), v(x2, 5.6, .6), .14, DARKWOOD); W.beam("wood", v(x2, 5.6, -5.), v(x2, .3, .6), .14, DARKWOOD); W.beam("wood", v(x2, 5.8, .6), v(x2, high, -4.9), .14, DARKWOOD); W.beam("wood", v(x0, .3, -6.3), v(x2, 5.4, -6.3), .13, DARKWOOD); W.beam("wood", v(x2, .3, -6.3), v(x0, 5.4, -6.3), .13, DARKWOOD)
    steps = 6
    for k in range(steps + 1):
        i, j = 3 - k, 2 - k; y, z = (bridge + (top - bridge) * min(k + e, steps) / steps for e in (0, 1)); r = 3.72 if z > 21.6 else low
        wooden_flight(ring(r, i, y), ring(out, i, y), ring(out, j, z), ring(r, j, z), (r != low and k < steps, True))
        for e, h in ((i, y),) + (((j, z),) if k == steps else ()):
            W.beam("wood", ring(2.6, e, h - .3), ring(out, e, h - .3), .2, DARKWOOD); W.beam("wood", ring(2.75, e, h - 2.), ring(out - .2, e, h - .35), .17, DARKWOOD)
    q = [ring(3.6, 4, top), ring(out, 4, top)]; W.beam("wood", q[0] + UP * 1.05, q[1] + UP * 1.05, .1, DARKWOOD); W.solid([q[0], q[1], q[1] + UP * 1.3, q[0] + UP * 1.3], [(0, 1, 2, 3)])
    # The tower itself, its platform and the hearth.
    for lo, hi, r in ((3.35, 9., 3.3), (9., 17., 2.97), (17., top - .5, 2.75)):
        W.solid([ring(r, i, lo) for i in range(8)] + [ring(r, i, hi) for i in range(8)], [(i, (i + 1) % 8, (i + 1) % 8 + 8, i + 8) for i in range(8)])
    W.solid([ring(3.8, i, top) for i in range(8)], [tuple(range(8))])
    for i in range(8):
        if i != 4:
            W.solid([ring(3.5, i, top), ring(3.5, i + 1, top), ring(3.5, i + 1, top + 1.5), ring(3.5, i, top + 1.5)], [(0, 1, 2, 3)])
    W.solid([ring(1.4, i, top) for i in range(8)] + [ring(1.4, i, top + 2.) for i in range(8)], [(i, (i + 1) % 8, (i + 1) % 8 + 8, i + 8) for i in range(8)])
    path = [v(end - 1.15, 0, 7.2), v(end - 1.15, 0, 5.6), v(end - 1.15, high, -5.7), v(x2 + .65, high, -5.7), v(x2 + .65, bridge, 1.4)] + [ring(4.2, 3 - k, bridge + (top - bridge) * k / steps) for k in range(steps + 1)] + [ring(3.85, 4.5, top), ring(2.2, 4.5, top)]
    homes.ROOMS[120]["climb"] = [[round(float(e), 2) for e in p] for p in path]


def signal(b):
    """Harbour light: keeper's house at the foot of a tall round-shouldered tower with an open fire."""
    look = dict(up="stone", gables="wood", roof="slate", emblem="star", yard="barrels firewood ropes", stacks=1, dorm=1, lit=.4, rise=5.); small = dict(b, floors=1, side=1); homes.make(small, **look); W.chunk = "tower"
    c = v(-b["w"] / 2 + 4.1, 0, -.4); half, top = 3.3, 24.
    for y0, y1, k in ((3.35, 9., 1.), (9., 17., .9), (17., top, .82)):
        o = castle.octagon(c, half * k); W.prism(o, y0, y1, "ashlar", "trim", solid=False, batter=.1); W.band(o, y1 - .2, .18, .34, True, PALE)
    for i, y in enumerate((7.4, 10.5, 12.8, 15., 18.4, 20.8)):
        g = i * math.pi / 2 + math.pi / 2; n = v(math.cos(g), 0, math.sin(g)); k = half * (1. if y < 9 else .9 if y < 17 else .82); t = np.cross(UP, n); f = Face(c + n * k - t, c + n * k + t, n)
        W.quad("lamp" if i % 2 else "dark", [f.at(1 + a, y + e, .04) for a, e in ((-.3, 0), (.3, 0), (.3, .9), (0, 1.25), (-.3, .9))], [(0, 0)] * 5, (1, 1, 1), n)
        for a in (-.42, .42):
            W.beam("trim", f.at(1 + a, y - .1, .07), f.at(1 + a, y + .95, .07), .16, PALE); W.beam("trim", f.at(1 + a, y + .95, .07), f.at(1, y + 1.45, .07), .16, PALE)
        W.box("trim", f.at(.4, y - .24, 0), f.t * 1.2, n * .24, UP * .16, PALE, bottom=True)
    o = castle.octagon(c, 3.6)
    W.prism(o, top, top + .5, "ashlar", "flags", solid=False); W.parapet([o[(5 + i) % 8] for i in range(8)], top + .5, .6, 1.1, .35, .2, .8, .6, 5, solid=False)     # open where the stairs arrive
    for i in range(8):
        W.brackets([o[i], o[(i + 1) % 8]], top + .2, 1, .1, .85)
        if i % 2 == 0:
            q = at(o[i] - (o[i] - c) * .22, top + .5); W.beam("iron", q, q + UP * 3.4, .16, (1.1, 1.1, 1.1)); W.beam("iron", q + UP * 3.4, at(c, top + 5.6), .14, (1.1, 1.1, 1.1))
    b0 = at(c, top + .5); lathe("ashlar", b0, [(0, .9), (.9, .7), (1., 1.3), (1.5, 1.5), (1.5, 1.2)], (1, 1, 1), 12); lathe("clod", b0 + UP * 1.3, [(.0, 1.3), (.35, .7), (.45, .02)], (.5, .5, .55), 10); homes.cone(c, 1.7, top + 5.3, 2.2, "dark")
    for a, r in (((0, 0), .42), ((.45, .2), .3), ((-.4, .3), .32), ((.1, -.45), .3)):
        flame(b0 + v(a[0], 1.45, a[1]), r, 1.9)
    climb(c, -b["w"] / 2, top + .5)


LANDMARKS = {1: cathedral, 2: grove, 72: market, 86: chapel, 120: signal}

if __name__ == "__main__":
    known = plan(); asked = [int(k) for k in sys.argv[1:] if k.isdigit()] or list(LANDMARKS)
    for number in asked:
        fresh(number * 7 + 1); SMOKE.clear(); LANDMARKS[number](known[number]); homes.outdoors(known[number], *(["yard"] if number not in (1, 2) else []))
        if number == 72:        # the stalls stand on the raised floor
            W.col.pop("goods", None); boxed("goods", "box", ground=lambda z, b=known[72]: max(0., -b["slope"] * b["d"]) + .15)
        if number == 1:
            boxed("yard", "box"); boxed("front", "box", skip=lambda x, z, k=known[1]: abs(z) < k["d"] / 2 and x > -k["w"] / 2)
        if number == 86:        # both sides of the deep doorway
            boxed("chapel", "box", skip=lambda x, z, d=known[86]["d"]: not .8 < abs(x) < 2 or not d / 2 - 1.6 < z < d / 2)
        export(f"house_{number:03d}", folder="assets/castle/city", marks={f"smoke_{i}": p for i, p in enumerate(SMOKE)})
    city_rooms.save(homes.ROOMS)
