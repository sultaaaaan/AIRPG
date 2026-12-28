"""Houses of Valroche, one model for every number of the plan.

blender --background --python tools/castle/city_houses.py [-- 23 24 ...]   (or python with the bpy module)
writes assets/castle/city/house_<number>.glb. Sizes, storeys and the place of the door come from
data/valroche.json, the looks from HOUSES below. x runs along the front, +Z leads out of the door,
y = 0 is the ground by the threshold. scripts/world/valroche_houses.gd puts them on the plan.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kit import BOARD, DARKWOOD, IRON, R, ROOT, UP, W, at, bucket, castle, door, export, fresh, log, tone, unit, wall, wheel, window  # noqa: E402
from props import lathe  # noqa: E402

X, Z = np.array([1., 0, 0]), np.array([0, 0, 1.])
DEEP = -2.2     # foundations go below the slope
STOREY = 3.1
PALE = (.8, .78, .72)
LIME = [(.95, .92, .86), (.82, .74, .62), (.74, .72, .70), (.86, .70, .54), (.70, .62, .52)]
ROOFS = {"slate": (.165, .15, .16), "clay": (.40, .22, .165), "board": (.44, .39, .33), "dark": (.13, .115, .11)}


def v(x, y, z):
    return np.array([x, y, z], float)


class Face:
    """One side of a house: s runs from the left end, seen from outside."""
    def __init__(self, p, q, n):
        self.p, self.n, self.l = at(p, 0), n, float(np.linalg.norm(at(q, 0) - at(p, 0))); self.q = at(q, 0); self.t = (self.q - self.p) / self.l

    def at(self, s, y, o=0.):
        return self.p + self.t * s + UP * y + self.n * o


def sides(w, d, front=0., back=0.):
    """Front, right, back, left. front and back push those sides out."""
    x, a, b = w / 2, d / 2 + front, -d / 2 - back
    return Face(v(-x, 0, a), v(x, 0, a), Z), Face(v(x, 0, a), v(x, 0, b), X), Face(v(x, 0, b), v(-x, 0, b), -Z), Face(v(-x, 0, b), v(-x, 0, a), -X)


# --- walls ----------------------------------------------------------------------------------
def pane(f, s, y, w, h, lit, shutters=True):
    """Window in a timber frame standing a little proud of the plaster."""
    a, b = s - w / 2, s + w / 2
    W.quad("lamp" if lit else "dark", [f.at(a, y, .05), f.at(b, y, .05), f.at(b, y + h, .05), f.at(a, y + h, .05)], [(0, 0), (w, 0), (w, 1), (0, 1)], (1, 1, 1), f.n)
    for x in (a, b):
        W.beam("wood", f.at(x, y - .05, .07), f.at(x, y + h + .05, .07), .12, DARKWOOD, .14)
    W.beam("wood", f.at(a - .16, y - .06, .1), f.at(b + .16, y - .06, .1), .26, DARKWOOD, .1); W.beam("wood", f.at(a - .1, y + h + .05, .08), f.at(b + .1, y + h + .05, .08), .18, DARKWOOD, .12)
    n = max(1, round(w / .5))
    for i in range(1, n):
        W.beam("wood", f.at(a + w * i / n, y, .07), f.at(a + w * i / n, y + h, .07), .07, DARKWOOD)
    W.beam("wood", f.at(a, y + h * .62, .07), f.at(b, y + h * .62, .07), .055, DARKWOOD)
    for i in range(n * 2):      # leading
        if i % 2 == 0:
            W.beam("trim", f.at(a + w * (i + 1) / n / 2, y, .055), f.at(a + w * (i + 1) / n / 2, y + h, .055), .02, IRON)
    if shutters:
        for k in (-1, 1):
            c = (a if k < 0 else b) + k * (w / 4 + .1); out = R.uniform(.09, .16)
            W.beam("wood", f.at(c, y, out), f.at(c, y + h, out + R.uniform(-.02, .03)), w / 2 * .92, tone((.40, .34, .27), .7, 1.1), .05)
            for z in (.2, .8):
                W.beam("wood", f.at(c - w / 4 * .85, y + h * z, out + .04), f.at(c + w / 4 * .85, y + h * z, out + .04), .08, tone(DARKWOOD), .035)


def framed(f, y0, y1, windows, lime, lit=.35, top=None, bay=1.45, shutters=.5, w=.95):
    """Plaster between dark timbers. top(s) gives the slope of a gable, windows are places along the wall."""
    n = max(2, round(f.l / bay)); step = f.l / n; H = y1 - y0; roof = top or (lambda s: y1)
    pts = [f.at(0, y0), f.at(f.l, y0)] + ([f.at(f.l, y1), f.at(0, y1)] if not top else [f.at(f.l * k, roof(f.l * k)) for k in (1, .5, 0)])
    W.quad("plaster", pts, [(np.dot(q - f.p, f.t), q[1]) for q in pts], tone(lime, .92, 1.05), f.n)
    W.beam("wood", f.at(-.08, y0 + .1, .03), f.at(f.l + .08, y0 + .1, .03), .2, DARKWOOD, .24)
    if not top:
        W.beam("wood", f.at(-.08, y1 - .1, .03), f.at(f.l + .08, y1 - .1, .03), .2, DARKWOOD, .22)
    spots = [s for s in windows if 0 < s < f.l]; near = lambda s, g: any(abs(s - k) < g for k in spots)
    for i in range(n + 1):
        s = min(max(step * i, .1), f.l - .1); h = roof(s) - .05
        if h > y0 + .5 and not near(s, w / 2 + .1):
            W.beam("wood", f.at(s, y0 + .1, .03), f.at(s, h, .03), .2, tone(DARKWOOD, .85, 1.1), .18)
    for i in range(n):
        a, b = step * i + .1, step * (i + 1) - .1; m = (a + b) / 2; h = min(roof(a), roof(b), y1) - .15
        if near(m, w / 2 + step / 2) or h < y0 + 1.2:
            continue
        kind = R.random() if 0 < i < n - 1 else 0
        for a, b in (((a, b),) if (kind < .4 and i < n / 2) else ((b, a),) if kind < .4 else ((a, b), (b, a)) if kind < .62 else ()):
            W.beam("wood", f.at(a, y0 + .2, .02), f.at(b, h, .02), .15, tone(DARKWOOD, .85, 1.1), .14)
    if H > 2 and not top:
        for a, b in zip([0.] + spots, spots + [f.l]):
            a, b = a + (w / 2 if a else 0), b - (w / 2 if b < f.l else 0)
            if b - a > .4:
                W.beam("wood", f.at(a, y0 + H * .42, .02), f.at(b, y0 + H * .42, .02), .13, DARKWOOD, .14)
    for s in spots:
        h = 1.25 if not top else 1.0
        if roof(s + w / 2) > y0 + .9 + h and roof(s - w / 2) > y0 + .9 + h:
            pane(f, s, y0 + .95, w, h, R.random() < lit, R.random() < shutters)


def masonry(f, y0, y1, windows, lit=.35, top=None, w=.8, sill=1.05, h=1.15, holes=(), base=None):
    """Ashlar side with windows set deep in the wall. holes are extra openings of kit.wall."""
    hs = [(s - w / 2, s + w / 2, y0 + sill, y0 + sill + h * .8, y0 + sill + h) for s in windows if .3 < s - w / 2 and s + w / 2 < f.l - .3]
    p, t = wall(f.p, f.q, f.n, top or (lambda s: y1), tuple(hs) + tuple(holes), y0 if base is None else base)
    for k in hs:
        window(p, t, f.n, k, R.random() < lit, (R.uniform(1.8, 2.7), R.uniform(1.8, 2.7)) if R.random() < .5 else (0, 0))


def even(f, n, gap=1.4):
    """n places at equal distances."""
    return [gap + (f.l - 2 * gap) * (i / (n - 1) if n > 1 else .5) for i in range(n)]


# --- roofs ----------------------------------------------------------------------------------
def shingles(a, b, c, d, col, lost=.01):
    """Slope of flat tiles: a-b is the ridge side, d-c the eaves."""
    a, b, c, d = (np.asarray(k, float) for k in (a, b, c, d)); L = max(np.linalg.norm(b - a), np.linalg.norm(c - d)); H = np.linalg.norm(d - a)
    n = unit(np.cross(c - d, d - a)); n = n if n[1] > 0 else -n
    f = lambda s, t, o=0.: (a + (b - a) * s) * (1 - t) + (d + (c - d) * s) * t + n * o
    for o, k, side in ((-.05, .16, n), (-.14, .3, -n)):
        W.quad("wood", [f(0, 0, o), f(1, 0, o), f(1, 1, o), f(0, 1, o)], [(0, 0), (L, 0), (L, H), (0, H)], (k, k * .9, k * .8), side)
    look = "wood" if col is ROOFS["board"] else "grain"; rows = max(2, round(H / .5))
    for j in range(rows):
        s = -R.random() * .5 / L
        while s < 1:
            w = R.uniform(.5, .85) / L; s0, s1 = max(0, s), min(1, s + w); s += w
            if s1 - s0 < .1 / L or R.random() < lost:
                continue
            t0, t1 = max(0, j / rows - .02), min(1.02, (j + 1.16 + R.uniform(-.05, .08)) / rows); k = R.uniform(.62, 1.25); up = .05 + R.uniform(0, .04); g = .012 / L
            c1 = tuple(z * k for z in col) if R.random() > .08 else tuple(z * k * m for z, m in zip(col, (.7, .8, .8)))
            q = [f(s0 + g, t0), f(s1 - g, t0), f(s1 - g, t1, up), f(s0 + g, t1 + R.uniform(-.02, .03) / H, up)]; u, y = R.random() * 3, R.random() * 3
            W.quad(look, q, [(u, y), (u + w * L, y), (u + w * L, y + .5), (u, y + .5)], c1, n); W.quad(look, [q[3], q[2], q[2] - n * (up + .01), q[3] - n * (up + .01)], [(0, 0), (.5, 0), (.5, .05), (0, .05)], tuple(z * .55 for z in c1), d - a)


class Roof:
    """Saddle over a rectangle. o is the middle at the height of the eaves, u runs along the ridge."""
    def __init__(self, o, u, long, half, rise, kind, over=.5, verge=.4, stone=False):
        self.o, self.u, self.long, self.half, self.rise, self.over = np.asarray(o, float), u, long, half, rise, over; self.a = np.cross(u, UP); self.col = ROOFS[kind]; self.verge = verge; self.stone = stone
        self.sag = R.uniform(.06, .16) if long > 6 else .02

    def at(self, s, t, lift=0.):
        """s along the ridge from the middle, t across it: 0 ridge, 1 or -1 the wall."""
        e = 1 - (s / (self.long / 2 + self.verge)) ** 2
        return self.o + self.u * s + self.a * t * self.half + UP * (self.rise * (1 - abs(t)) - self.sag * e * (1 - .6 * abs(t)) + .12 + lift)

    def build(self, ends=(1, 1), chop=(0., 0.)):
        """ends says whether to dress a gable end, chop lets the ridge run on into another roof."""
        x0, x1 = -self.long / 2 - (self.verge if ends[0] else 0), self.long / 2 + (self.verge if ends[1] else 0); n = max(1, round((x1 - x0) / 4.5)); out = 1 + self.over / self.half
        xs = [x0 + (x1 - x0) * i / n for i in range(n + 1)]
        for k in (-1, 1):
            for a, b in zip(xs, xs[1:]):
                shingles(self.at(a, 0), self.at(b, 0), self.at(b - (chop[1] if b == x1 else 0), k * out), self.at(a + (chop[0] if a == x0 else 0), k * out), self.col)
            m = max(2, round((x1 - x0) / 1.2))
            for i in range(m + 1):      # rafter feet
                s = x0 + chop[0] + .15 + (x1 - x0 - chop[0] - chop[1] - .3) * i / m; W.beam("wood", self.at(s, k * .97, -.24), self.at(s, k * (out - .03), -.22), .11, tone(DARKWOOD), .15)
            for end, s in zip(ends, (x0, x1)):
                if end and not self.stone:
                    W.beam("wood", self.at(s, 0, -.1), self.at(s, k * (out + .01), -.1), .1, tone(DARKWOOD), .32)
        for a, b in zip(xs, xs[1:]):
            m = max(1, round((b - a) / .5))
            for i in range(m):
                p, q = self.at(a, 0, .05), self.at(b, 0, .05); W.beam("trim", p + (q - p) * i / m, p + (q - p) * (i + .95) / m, .3, tone(tuple(1.9 * c for c in self.col)), .18)
        return self

    def top(self, f, base):
        """Height of the slope over a gable side."""
        return lambda s: base + self.rise * (1 - abs(s - f.l / 2) / (f.l / 2)) + .02


def steps(f, base, rise, needle=True):
    """Stepped stone gable that stands above the roof."""
    n = max(4, round(f.l / 1.7)); k = n if n % 2 else n + 1; m = k // 2; w = f.l / k; h = rise / (m + .35)
    for i in range(k):
        y = base + h * (m - abs(i - m)) + .75; s0 = w * i
        W.box("ashlar", f.at(s0, base - .3, .06), f.t * w, -f.n * .5, UP * (y - base + .3), tone((1, 1, 1), .95, 1.03), uv=(s0 + 3.,)); W.box("trim", f.at(s0 - .07, y, .15), f.t * (w + .14), -f.n * .68, UP * .14, tone((1., .97, .9)), bottom=True)
    if needle:
        W.spike(f.at(f.l / 2, base + h * m + .85, -.2), 1.7, .2)


def chimney(x, z, y0, y1, w=.95, pots=2):
    o = v(x - w / 2, y0, z - w / 2); W.box("ashlar", o, X * w, Z * w, UP * (y1 - y0), (.95, .95, .95), uv=(R.random() * 8,))
    for y, g, h in ((y1 - .55, .09, .12), (y1, .15, .15)):
        W.box("trim", v(x - w / 2 - g, y, z - w / 2 - g), X * (w + 2 * g), Z * (w + 2 * g), UP * h, (.98, .96, .9), bottom=True)
    for i in range(pots):
        lathe("grain", v(x + (i - (pots - 1) / 2) * .42, y1 + .13, z), [(0, .17), (.4, .13), (.42, .17), (.5, .17), (.5, .05)], tone((.52, .30, .23)), 8)
    SMOKE.append(v(x, y1 + .7, z))


def dormer(roof, s, k, t=.62, w=1.5, h=1.45, lit=False, lime=LIME[0]):
    """Small gabled window on the slope k of the roof."""
    n = roof.a * k; p = roof.at(s, k * t, -.05); u = np.cross(UP, n); lean = roof.rise / roof.half; f = Face(p - u * w / 2, p + u * w / 2, n); y = p[1]; f.p = at(f.p, 0); rise = w * .62
    back = h / lean
    W.quad("plaster", [f.at(0, y - .2), f.at(w, y - .2), f.at(w, y + h), f.at(w / 2, y + h + rise), f.at(0, y + h)], [(0, 0), (w, 0), (w, h), (w / 2, h + rise), (0, h)], lime, n)
    for e, side in ((0, -u), (w, u)):
        W.quad("plaster", [f.at(e, y), f.at(e, y + h), f.at(e, y + h, -back)], [(0, 0), (0, h), (back, h)], tuple(.8 * c for c in lime), side); W.beam("wood", f.at(e, y - .1, .02), f.at(e, y + h, .02), .14, DARKWOOD)
    W.beam("wood", f.at(0, y + h, .03), f.at(w, y + h, .03), .14, DARKWOOD); pane(f, w / 2, y + .28, w * .55, h * .66, lit, False)
    deep = back + rise / lean
    for e in (-1, 1):
        a, b = f.at(w / 2, y + h + rise + .08, .32), f.at(w / 2, y + h + rise + .08, -deep - .1); g = .22 * rise / (w / 2)
        c, d = f.at(w / 2 + e * (w / 2 + .22), y + h + .08 - g, .32), f.at(w / 2 + e * (w / 2 + .22), y + h + .08 - g, -back + .1); shingles(a, b, d, c, roof.col); W.beam("wood", a - UP * .06, c - UP * .06, .08, DARKWOOD, .2)


# --- fronts ---------------------------------------------------------------------------------
def leaves(f, h, ajar=0.):
    """Two plank leaves of a cart gate in the opening h of the wall."""
    a, b, y0, spring, crown = h; m, w = (a + b) / 2, (b - a) / 2
    W.quad("dark", [f.at(a, y0, -.32), f.at(b, y0, -.32), f.at(b, crown, -.32), f.at(a, crown, -.32)], [(0, 0)] * 4, (1, 1, 1), f.n)
    for k in (-1, 1):
        hinge = m + k * w; g = ajar * (1 if k < 0 else .35); d = -f.t * k * math.cos(g) + f.n * math.sin(g); o = f.at(hinge, 0, -.2); n = 7
        for i in range(n):
            q = o + d * w * (i + .5) / n; e = 1 - (i + .5) / n; W.beam("wood", q + UP * (y0 + R.uniform(.04, .1)), q + UP * (spring + (crown - spring) * math.sqrt(max(0, 1 - e * e)) - .04), w / n * .95, tone((.45, .36, .26), .7, 1.1), .07)
        side = unit(np.cross(d, UP)); side = side if np.dot(side, f.n) > 0 or ajar else -side
        for y in (.45, (spring + y0) * .5 + .2, spring - .15):
            W.beam("iron", o + d * .04 + side * .05 + UP * (y0 + y), o + d * (w - .1) + side * .05 + UP * (y0 + y), .03, (1.2, 1.15, 1.1), .1)
        W.beam("wood", o + d * .08 + side * .05 + UP * (y0 + .5), o + d * (w - .1) + side * .05 + UP * (spring - .2), .1, DARKWOOD, .08)


def shop(f, h, stripes=(.42, .12, .09), goods=None):
    """Wide low window of a shop: a counter flap, a warm room, an awning."""
    a, b, y0, spring, crown = h; w = b - a
    W.quad("lamp", [f.at(a, y0, -.33), f.at(b, y0, -.33), f.at(b, crown, -.33), f.at(a, crown, -.33)], [(0, 0), (w, 0), (w, 1), (0, 1)], (.42, .40, .38), f.n)
    for i in range(1, 4):       # shelves and posts against the light
        W.beam("wood", f.at(a + w * i / 4, y0, -.28), f.at(a + w * i / 4, crown, -.28), .08, DARKWOOD)
    W.beam("wood", f.at(a, y0 + .62, -.24), f.at(b, y0 + .62, -.24), .16, DARKWOOD, .05)
    for i in range(int(w / .3)):
        lathe("grain", f.at(a + .2 + i * .3, y0 + .64, -.24), [(0, .05), (.08, .085), (.17, .05), (.22, .06)], tone(R.choice(((.42, .25, .16), (.25, .28, .22), (.5, .42, .3)))), 7)
    W.box("wood", f.at(a - .1, y0 - .1, -.1), f.t * (w + .2), f.n * .85, UP * .08, (.5, .42, .33), bottom=True)
    for s in (a + .1, b - .1):
        W.beam("wood", f.at(s, y0 - .75, .05), f.at(s, y0 - .1, .6), .08, DARKWOOD)
    if goods:
        goods(f, a, b, y0)
    p, q = f.at(a - .25, crown + .55, .06), f.at(b + .25, crown + .55, .06); n = max(3, round(w / .55))
    for i in range(n):
        c = p + (q - p) * i / n, p + (q - p) * (i + 1) / n; W.cloth(c[0], c[1], c[1] + f.n * 1.25 - UP * .55, c[0] + f.n * 1.25 - UP * .55, .03, stripes if i % 2 else (.72, .66, .54), .12, 5)
    for s in (a - .2, b + .2):
        W.beam("wood", f.at(s, crown + .05, .05), f.at(s, crown, 1.24), .05, DARKWOOD)


def hood(f, s, w=1.7, y=2.75):
    W.tiles(f.at(s - w / 2, y + .1, 0), f.at(s + w / 2, y + .1, 0), f.at(s + w / 2 + .05, y - .3, 1.05), f.at(s - w / 2 - .05, y - .3, 1.05), "board", 0, solid=False)
    for x in (s - w / 2 + .15, s + w / 2 - .15):
        W.beam("wood", f.at(x, y - .34, 0), f.at(x, y - .34, .95), .1, DARKWOOD); W.beam("wood", f.at(x, y - 1., .03), f.at(x, y - .36, .75), .09, DARKWOOD)


def threshold(f, s, w=1.7):
    W.box("trim", f.at(s - w / 2, -.35, .0), f.t * w, f.n * .85, UP * .47, (.86, .84, .76)); W.box("trim", f.at(s - w / 2 - .15, -.35, .8), f.t * (w + .3), f.n * .5, UP * .36, (.78, .76, .68))
    W.solid([f.at(s - w / 2, .12, 0), f.at(s + w / 2, .12, 0), f.at(s + w / 2, .12, .8), f.at(s - w / 2, .12, .8), f.at(s + w / 2, -.12, 1.7), f.at(s - w / 2, -.12, 1.7)], [(0, 1, 2, 3), (3, 2, 4, 5)])


# Signs are drawn with lines on a square board, -1..1 both ways.
RING = [(math.cos(math.pi * i / 6), math.sin(math.pi * i / 6)) for i in range(13)]
ring = lambda x, y, r, a=0, b=12: [(x + c * r, y + s * r) for c, s in RING[a:b + 1]]
SIGNS = {
    "key": [ring(0, .5, .33), [(0, .17), (0, -.8)], [(0, -.75), (.35, -.75)], [(0, -.48), (.28, -.48)]],
    "shield": [[(-.6, .7), (.6, .7), (.6, 0), (0, -.85), (-.6, 0), (-.6, .7)], [(0, .7), (0, -.8)], [(-.6, .15), (.6, .15)]],
    "wheel": [ring(0, 0, .75)] + [[(0, 0), (math.cos(k) * .75, math.sin(k) * .75)] for k in np.arange(0, 6.2, math.pi / 3)],
    "shoe": [[(-.35, -.75), (-.6, -.2), (-.5, .45), (0, .75), (.5, .45), (.6, -.2), (.35, -.75)]],
    "mug": [[(-.5, .6), (-.4, -.7), (.35, -.7), (.42, .6), (-.5, .6)], [(.42, .35), (.8, .25), (.75, -.3), (.38, -.35)]],
    "hammer": [[(0, -.8), (0, .4)], [(-.5, .5), (.55, .5)], [(-.5, .68), (.5, .68)]],
    "scales": [[(0, -.8), (0, .75)], [(-.7, .5), (.7, .5)], [(-.7, .5), (-.9, -.1), (-.45, -.1), (-.7, .5)], [(.7, .5), (.45, -.1), (.9, -.1), (.7, .5)], [(-.35, -.8), (.35, -.8)]],
    "scissors": [[(-.35, .8), (.2, -.3)], [(.35, .8), (-.2, -.3)], ring(.35, -.55, .25), ring(-.35, -.55, .25)],
    "candle": [[(-.18, .2), (-.18, -.7), (.18, -.7), (.18, .2), (-.18, .2)], [(0, .25), (-.12, .5), (0, .85), (.12, .5), (0, .25)], [(-.5, -.75), (.5, -.75)]],
    "book": [[(0, .5), (-.75, .65), (-.75, -.5), (0, -.65), (.75, -.5), (.75, .65), (0, .5), (0, -.65)]],
    "fish": [[(-.75, 0), (-.2, .4), (.35, 0), (-.2, -.4), (-.75, 0)], [(.35, 0), (.8, .4), (.8, -.4), (.35, 0)]],
    "loaf": [[(-.7, -.4), (-.75, .1), (-.3, .5), (.3, .5), (.75, .1), (.7, -.4), (-.7, -.4)], [(-.25, .4), (-.1, 0)], [(.15, .4), (.3, 0)]],
    "flask": [[(-.15, .8), (-.15, .25), (-.6, -.65), (.6, -.65), (.15, .25), (.15, .8), (-.15, .8)], [(-.42, -.25), (.42, -.25)]],
    "saw": [[(-.8, .2), (.8, .35), (.8, .1), (.5, -.15), (.25, -.02), (0, -.25), (-.25, -.1), (-.5, -.3), (-.8, -.2), (-.8, .2)]],
    "pot": [[(-.35, .6), (-.35, .4), (-.65, 0), (-.3, -.65), (.3, -.65), (.65, 0), (.35, .4), (.35, .6), (-.35, .6)]],
    "barrel": [[(-.4, .75), (-.6, 0), (-.4, -.75), (.4, -.75), (.6, 0), (.4, .75), (-.4, .75)], [(-.55, .3), (.55, .3)], [(-.55, -.3), (.55, -.3)]],
    "anchor": [ring(0, .65, .2), [(0, .45), (0, -.75)], [(-.4, .25), (.4, .25)], [(-.7, -.2), (-.45, -.65), (0, -.8), (.45, -.65), (.7, -.2)]],
    "hand": [[(-.4, -.8), (-.4, 0), (-.7, .3)], [(-.4, 0), (-.3, .7)], [(-.1, .05), (-.05, .85)], [(.15, .05), (.2, .75)], [(.4, -.8), (.4, .55)]],
    "bed": [[(-.8, .5), (-.8, -.6)], [(-.8, -.2), (.8, -.2), (.8, -.6)], [(-.75, 0), (-.4, .1), (-.35, -.15)]],
    "star": [[(0, .85), (.25, .2), (.85, .15), (.38, -.22), (.55, -.8), (0, -.45), (-.55, -.8), (-.38, -.22), (-.85, .15), (-.25, .2), (0, .85)]],
    "tree": [[(0, -.85), (0, .8)], [(0, .8), (.45, .15)], [(0, .8), (-.45, .15)], [(0, .35), (.65, -.4)], [(0, .35), (-.65, -.4)]],
    "axe": [[(-.35, -.8), (.15, .8)], [(.05, .65), (.6, .75), (.65, .1), (-.03, .3)]],
    "drop": [[(0, .8), (.45, 0), (.3, -.55), (0, -.7), (-.3, -.55), (-.45, 0), (0, .8)]],
    "bow": [[(-.3, .85), (.35, .5), (.5, 0), (.35, -.5), (-.3, -.85), (-.3, .85)], [(-.7, 0), (.75, 0)]],
    "bird": [[(-.85, .1), (-.3, .35), (0, 0), (.3, .35), (.85, .1)], [(0, 0), (.15, -.45), (-.15, -.45), (0, 0)]],
    "pick": [[(0, -.85), (0, .6)], [(-.75, .25), (-.35, .6), (0, .68), (.35, .6), (.75, .25)]],
    "bell": [[(-.6, -.45), (-.4, -.2), (-.35, .4), (0, .65), (.35, .4), (.4, -.2), (.6, -.45), (-.6, -.45)], ring(0, -.6, .12)],
    "needle": [[(-.7, -.7), (.6, .6)], ring(.6, .6, .14), [(.6, .6), (.3, .85), (-.3, .5), (-.6, .1), (-.2, -.1)]],
    "bone": [[(-.6, -.5), (.6, .5)], ring(-.7, -.5, .15), ring(-.58, -.65, .15), ring(.7, .5, .15), ring(.58, .65, .15)],
}


def sign(f, s, y, name, size=.9):
    """Board on an iron arm, seen from along the street."""
    a = f.at(s, y + size * .72, .0); W.beam("iron", a, a + f.n * (size + .55), .06, (1.2, 1.2, 1.2)); W.beam("iron", a - UP * .5, a + f.n * (size * .6), .045, (1.2, 1.2, 1.2))
    lathe("iron", a + f.n * (size + .58) - UP * .05, [(0, .02), (.05, .06), (.1, .02)], (1.3, 1.3, 1.3), 6)
    c = f.at(s, y, .3 + size / 2); u = f.n * size / 2
    for i in range(4):
        W.beam("wood", c - u + UP * size * (.25 * i - .375), c + u + UP * size * (.25 * i - .375), size * .24, tone((.30, .20, .15)), .06)
    for k in (-1, 1):
        W.beam("iron", c + u * k * .8 + UP * size * .48, c + u * k * .8 + UP * size * .72, .025, (1.2, 1.2, 1.2)); W.beam("wood", c - u * 1.06 + UP * size * .5 * k, c + u * 1.06 + UP * size * .5 * k, .1, DARKWOOD, .07); W.beam("wood", c + u * k + UP * size * -.53, c + u * k + UP * size * .53, .1, DARKWOOD, .07)
    for line in SIGNS[name]:
        for (x0, y0), (x1, y1) in zip(line, line[1:]):
            g = lambda x, z: c + u * x * .82 + UP * z * size * .41
            W.beam("brass", g(x0, y0), g(x1, y1), .11, (.9, .9, .9), .045)


SMOKE = []


def house(b, up="timber", ground="stone", ridge="side", roof="slate", rise=None, jetty=.45, front=None, wings=(), dormers=(), stacks=((.3, .1),), emblem=None, sign_at=None, lime=None, gables=None, lit=.35, ivy=0, extra=None, hooded=True, storey=STOREY, sill=1.05):
    """Everything up to the chimney. front(f, holes) adds openings of the ground floor before the wall is laid."""
    W.chunk = "house"; w, d, n = b["w"], b["d"], int(b["floors"]); lime = lime or R.choice(LIME); G = storey + .15; eave = G + STOREY * (n - 1); jet = jetty if up == "timber" and n > 1 else 0.
    base, high = sides(w, d), sides(w, d, jet * (n - 1), 0.)
    ds = b["door"] + w / 2; way = (ds - .6, ds + .6, .12, 1.95, 2.35); f = base[0]
    # Ground floor. Openings may bring their own dressing, it is built after the wall.
    holes, later = [way], []
    if front:
        for h, dress in front(f, ds):
            holes.append(h); later.append((h, dress))
    busy = lambda s: any(h[0] - .9 < s < h[1] + .9 for h in holes); k = max(2, round(w / 2.6))
    masonry(f, 0, G, [s for s in even(f, k) if not busy(s)], lit, holes=holes, base=DEEP, sill=sill)
    for h, dress in later:
        dress(f, h)
    door(f.p, f.t, f.n, way); threshold(f, ds)
    if hooded:
        hood(f, ds)
    for i, g in enumerate(base[1:]):
        flat = 2 if i != 1 else 3
        masonry(g, 0, G, even(g, flat, 2.6), lit * .6, base=DEEP, sill=1.35 if i else 1.2, h=.95, w=.7) if ground == "stone" else framed(g, 0, G, even(g, flat, 2.6), lime, lit * .6)
        if ground != "stone":
            W.quad("ashlar", [g.at(0, DEEP, .08), g.at(g.l, DEEP, .08), g.at(g.l, .55, .08), g.at(0, .55, .08)], [(0, DEEP), (g.l, DEEP), (g.l, .55), (0, .55)], (1, 1, 1), g.n); W.band([g.p, g.q], .5, .12, .14, col=PALE)
    for i in range(4):
        g = base[i]; W.quoins(g.p, g.t, base[i - 1].t * -1, .1, (eave if up == "stone" else G) - .05, size=.9, step=.34)
        cuts = [0.] + ([c for h in sorted(holes) if h[2] < .4 for c in (h[0] - .3, h[1] + .3)] if i == 0 else []) + [g.l]
        for a, c in zip(cuts[::2], cuts[1::2]):
            if c - a > .3:
                W.band([g.at(a, 0), g.at(c, 0)], .1 if i == 0 else .1, .1, .34, col=PALE)
    # Upper floors.
    for j in range(1, n):
        y0, y1 = G + STOREY * (j - 1), G + STOREY * j
        if up == "timber":
            lay = sides(w, d, jet * j); k = max(2, round(w / 2.4)); hold = even(lay[0], k, 1.3)
            framed(lay[0], y0, y1, hold, lime, lit); framed(lay[1], y0, y1, even(lay[1], 3, 2.2), lime, lit * .7); framed(lay[2], y0, y1, even(lay[2], 3, 2.2), lime, lit * .7); framed(lay[3], y0, y1, even(lay[3], 3, 2.2), lime, lit * .7)
            W.quad("wood", [lay[0].at(0, y0 + .02), lay[0].at(w, y0 + .02), lay[0].at(w, y0 + .02, -jet - .05), lay[0].at(0, y0 + .02, -jet - .05)], [(0, 0), (w, 0), (w, jet), (0, jet)], (.3, .26, .22), -UP)
            m = round(w / .9)
            for i in range(m + 1):      # beam ends and brackets carry the overhang
                s = .15 + (w - .3) * i / m; W.beam("wood", lay[0].at(s, y0 - .06, -jet - .1), lay[0].at(s, y0 - .06, .1), .17, tone(DARKWOOD), .2)
                if i % 3 == 0:
                    W.beam("wood", lay[0].at(s, y0 - .95, -jet + .05), lay[0].at(s, y0 - .12, -.05), .15, DARKWOOD)
        else:
            k = max(2, round(w / 2.6))
            for i, g in enumerate(base):
                masonry(g, y0, y1, even(g, k if i in (0,) else 3, 1.4 if i == 0 else 2.4), lit * (1 if i == 0 else .6))
            W.band([base[0].p, base[0].q], y0 - .1, .1, .2, col=PALE)
    # Roof.
    full = d + jet * (n - 1); mid = v(0, eave, jet * (n - 1) / 2); stone = (gables or ("steps" if up == "stone" else "wood")) == "steps"
    if ridge == "side":
        half, long, u, ends = full / 2, w, X, (high[1], high[3])
    else:
        half, long, u, ends = w / 2, full, Z, (high[0], high[2])
    rise = rise or half * R.uniform(1.0, 1.12); r = Roof(mid, u, long, half, rise, roof, verge=.1 if stone else .45, stone=stone)
    r.build()
    for g in ends:
        t = r.top(g, eave)
        if up == "timber":
            framed(g, eave, eave + rise, [g.l / 2 - 1.4, g.l / 2 + 1.4] if rise > 4.5 else [g.l / 2], lime, lit, t)
            if rise > 5.5:
                y = eave + rise * .52; k = g.l * .21; pane(g, g.l / 2, y + .5, .8, .85, False, False); W.beam("wood", g.at(g.l / 2 - k, y, .04), g.at(g.l / 2 + k, y, .04), .2, DARKWOOD, .22)
        else:
            masonry(g, eave, eave + rise, [g.l / 2 - 1.5, g.l / 2 + 1.5] if rise > 4.5 else [g.l / 2], lit, t)
        if stone:
            steps(g, eave, rise)
    # Cross gables on the street side: (place, width).
    if ridge == "side":
        for x, ww in wings:
            z1 = d / 2 + jet * (n - 1) + .12; h2 = ww * .56; lean = rise / half; deep = z1 - mid[2]
            g = Face(v(x - ww / 2, 0, z1), v(x + ww / 2, 0, z1), Z); y = eave + .55; back = (half - (rise - h2 - .55) / lean) + .3
            q = Roof(v(x, y, z1 - back / 2), Z, back, ww / 2, h2, roof, over=.35, verge=.4, stone=stone); q.build((0, 1), (back * .55, 0)); q_top = q.top(g, y)
            (framed if up == "timber" else masonry)(g, y - .55, y + h2, [ww / 2], lime if up == "timber" else lit, **({"lit": lit, "top": q_top} if up == "timber" else {"top": q_top}))
            for s in (-1, 1):
                W.quad("plaster" if up == "timber" else "ashlar", [v(x + s * ww / 2, eave - .1, z1), v(x + s * ww / 2, y, z1), v(x + s * ww / 2, y, z1 - 1.6), v(x + s * ww / 2, eave - .1, z1 - 1.6)], [(0, 0), (0, .6), (1.6, .6), (1.6, 0)], lime if up == "timber" else (1, 1, 1), X * s)
            if stone:
                steps(g, y, h2, True)
    for s, k in dormers:
        dormer(r, s, k, lit=R.random() < lit + .1, lime=lime)
    for a, c in stacks:     # shares of the width and depth
        x, z = a * w, c * d; reach = eave + rise * (1 - abs((z - mid[2]) if ridge == "side" else x) / half); chimney(x, z, reach - .8, max(reach + 1.3, eave + rise * .78 + 1.))
    if emblem:
        s = (sign_at if sign_at is not None else ds + (1.9 if ds < w / 2 else -1.9)); sign(f, s, 2.55 if jet else 3., emblem)
    x, z = w / 2, d / 2
    W.solid([v(a, y, c) for y in (DEEP, eave + .5) for a, c in ((-x, -z), (x, -z), (x, z), (-x, z))], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)])
    if extra:
        W.chunk = "yard"; extra(f, ds, eave)
    if ivy:
        W.chunk = "leaves"; castle.ivy(v(ivy * (x - .7), .1, z + .03), X, UP, 1.5, eave * .85, 340, castle.IVY + castle.RUST[:2], .32, Z)
    return r


# --- the houses -----------------------------------------------------------------------------
def cart(o, yaw, load=None):
    """Four-wheeled wagon with ladder sides."""
    a = v(math.cos(yaw), 0, -math.sin(yaw)); c = v(math.sin(yaw), 0, math.cos(yaw)); up = .78
    for i in range(6):
        W.beam("wood", o + c * (i - 2.5) * .21 - a * 1.45 + UP * up, o + c * (i - 2.5) * .21 + a * 1.45 + UP * up, .2, tone(BOARD), .05)
    for k in (-1, 1):
        for y, z in ((.22, .72), (.55, .82)):
            W.beam("wood", o + c * k * z - a * 1.6 + UP * (up + y), o + c * k * z + a * 1.6 + UP * (up + y), .07, tone(BOARD))
        for i in range(7):
            W.beam("wood", o + c * k * .64 + a * (i - 3) * .45 + UP * up, o + c * k * .84 + a * (i - 3) * .45 + UP * (up + .66), .05, DARKWOOD)
        for x, r in ((-1.0, .52), (1.0, .43)):
            wheel(o + a * x + c * k * .92 + UP * r, c, r)
    for x, r in ((-1., .52), (1., .43)):
        W.beam("wood", o + a * x - c * .95 + UP * r, o + a * x + c * .95 + UP * r, .1, DARKWOOD); W.beam("wood", o + a * x + UP * r, o + a * x + UP * up, .16, DARKWOOD)
    for k in (-1, 1):
        W.beam("wood", o + a * 1.3 + c * k * .3 + UP * .5, o + a * 3.0 + c * k * .32 + UP * .12, .07, DARKWOOD)
    if load == "sacks":
        for i in range(9):
            W.boulder(o + a * R.uniform(-1.1, 1.1) + c * R.uniform(-.35, .35) + UP * (up + .12 + (i > 5) * .3), .55, i, tone((.86, .76, .56)), "cloth", False)
    if load == "barrels":
        for i in range(3):
            W.barrel(o + a * (i - 1) * .85 + UP * (up + .03), .95, .36)
    W.cbox_solid(at(o, o[1]), 2., 1.3)


def straw(o, n=60, spread=.8):
    for _ in range(n):
        q = o + v(R.gauss(0, spread), .03 + R.random() * .05, R.gauss(0, spread * .6)); g = R.random() * 6.3; W.beam("thatch", q, q + v(math.cos(g) * .3, R.uniform(-.01, .08), math.sin(g) * .3), .02, tone((.95, .85, .6)))


def gatehole(s, w, h=3.0, ajar=0.):
    """Cart gate for `front`."""
    return (s - w / 2, s + w / 2, .02, h * .74, h), lambda f, k: leaves(f, k, ajar)


def guard(b):
    def front(f, ds):
        return [((ds + 3.2, ds + 5.6, .95, 1.95, 2.35), lambda f, h: shop_bars(f, h))]

    def extra(f, ds, eave):
        # Spears in a rack, a bench, the table where every load is written down.
        o = f.at(ds - 3.6, 0, .35)
        for y in (.5, 1.3):
            W.beam("wood", o - X * .9 + UP * y, o + X * .9 + UP * y, .09, DARKWOOD)
        for i in range(6):
            q = o + X * (i - 2.5) * .28; W.beam("haft", q + Z * .15, q + UP * 2.35 - Z * .1, .035, BOARD); W.beam("iron", q + UP * 2.35 - Z * .1, q + UP * 2.7 - Z * .13, .055, (1.4, 1.4, 1.4), .02)
        t = f.at(ds + 4.4, 0, 1.35)
        W.box("wood", t + v(-1, .78, -.4), X * 2, Z * .8, UP * .07, (.5, .42, .33), bottom=True)
        for x in (-.85, .85):
            for z in (-.3, .3):
                W.beam("wood", t + v(x, -.2, z), t + v(x, .8, z), .1, DARKWOOD)
        W.box("weave", t + v(-.35, .85, -.2), X * .5, Z * .36, UP * .05, (.86, .8, .66)); lathe("brass", t + v(.45, .85, .05), [(0, .09), (.03, .1), (.05, .03), (.2, .025), (.22, .07), (.24, .07)], (.8, .8, .8), 8); W.cbox_solid(t, 1.6, .9)
        W.crate(f.at(ds + 6.3, 0, .7), .75, .2); W.barrel(f.at(.7, 0, .7), 1.05, .4)
        # Watch turret on the corner towards the gate.
        c = v(b["w"] / 2 - .2, 0, b["d"] / 2 - .2); o8 = castle.octagon(c, 1.25); y0, y1 = eave - 1.4, eave + 4.2
        for i in range(4):
            W.prism(castle.octagon(c, .5 + .2 * i), y0 - 1.6 + .4 * i, y0 - 1.2 + .4 * i, "trim", "trim", PALE, solid=False)
        W.prism(o8, y0, y1, "ashlar", "flags", solid=False); W.band(o8, y0, .1, .2, True, PALE); W.band(o8, y1 - .2, .12, .24, True, PALE)
        for i in range(8):
            p, q = o8[i], o8[(i + 1) % 8]; m = (p + q) / 2; n = unit(m - at(c, 0)); g = Face(m - unit(q - p) * .4, m + unit(q - p) * .4, n)
            W.quad("lamp" if i in (1, 2) else "dark", [g.at(.2, y1 - 1.6, .02), g.at(.6, y1 - 1.6, .02), g.at(.6, y1 - .6, .02), g.at(.2, y1 - .6, .02)], [(0, 0), (.4, 0), (.4, 1), (0, 1)], (1, 1, 1), n)
        cone(c, 1.55, y1, 4.4, "slate")
    house(b, up="stone", roof="slate", front=front, dormers=((-4.2, 1), (0., 1), (-2, -1)), stacks=((-.36, -.05),), emblem="shield", ivy=-1, extra=extra)


def shop_bars(f, h):
    """Office window behind an iron grid with a warm room inside."""
    a, b, y0, _, y1 = h; w = b - a; W.quad("lamp", [f.at(a, y0, -.3), f.at(b, y0, -.3), f.at(b, y1, -.3), f.at(a, y1, -.3)], [(0, 0), (w, 0), (w, 1), (0, 1)], (.7, .7, .7), f.n)
    for i in range(1, round(w / .22)):
        s = a + w * i / round(w / .22); W.beam("iron", f.at(s, y0, -.1), f.at(s, y1, -.1), .03, (1.2, 1.2, 1.2))
    for k in (.3, .65):
        W.beam("iron", f.at(a, y0 + (y1 - y0) * k, -.1), f.at(b, y0 + (y1 - y0) * k, -.1), .03, (1.2, 1.2, 1.2), .05)


def cone(c, ap, y, rise, kind):
    """Pointed eight-sided roof."""
    o = castle.octagon(c, ap); tip = at(c, y + rise)
    for i in range(8):
        a, b = at(o[i], y - .1), at(o[(i + 1) % 8], y - .1)
        for j in range(4):
            k, m = 1 - j / 4 * .97, 1 - (j + 1) / 4 * .97; g = lambda p, s: tip + (p - tip) * s
            shingles(g(a, m), g(b, m), g(b, k), g(a, k), ROOFS[kind])
        W.beam("trim", a + UP * .05, tip, .1, (.5, .48, .46), .1)
    W.spike(tip - UP * .15, 1.4, .13)


def carters(b):
    def front(f, ds):
        return [gatehole(f.l - 3.4, 3.4, 3.05, .9)]

    def extra(f, ds, eave):
        cart(f.at(3.2, 0, 2.), .06, "sacks"); wheel(f.at(.9, .55, .25), unit(v(0, -.25, 1)), .55); W.barrel(f.at(1.9, 0, .55), .95, .38); W.crate(f.at(f.l - .8, 0, .65), .7, .3)
        # Hoist over the loft door.
        W.beam("wood", v(b["w"] / 2 - 3.4, eave + 2.75, b["d"] / 2), v(b["w"] / 2 - 3.4, eave + 2.75, b["d"] / 2 + 2.), .2, DARKWOOD); W.beam("cloth", v(b["w"] / 2 - 3.4, eave + 2.7, b["d"] / 2 + 1.85), v(b["w"] / 2 - 3.4, eave - 1.1, b["d"] / 2 + 1.85), .035, (.6, .5, .35)); W.crate(v(b["w"] / 2 - 3.4, eave - 1.75, b["d"] / 2 + 1.85), .6, .5)
    house(b, up="timber", roof="clay", lime=LIME[1], front=front, wings=((b["w"] / 2 - 3.4, 4.6),), dormers=((-4.6, 1), (-1.4, 1), (2, -1)), stacks=((-.3, -.12),), emblem="wheel", extra=extra)


def stable(b):
    def front(f, ds):
        return [gatehole(s, 2.9, 3.0, a) for s, a in ((2.6, .0), (f.l - 2.6, 1.0)) if abs(s - ds) > 2.3]

    def extra(f, ds, eave):
        # Trough, hitching rail, hay and harness.
        o = f.at(f.l / 2 + 2.6, 0, 1.2)
        for z in (-.3, .3):
            W.beam("wood", o + v(-1.1, .42, z), o + v(1.1, .42, z), .07, tone(BOARD), .4)
        for x in (-1.1, 1.1):
            W.cbox("wood", o + v(x, -.1, 0), (.1, .75, .75), 0, BOARD)
        W.quad("dark", [o + v(-1.05, .53, -.27), o + v(1.05, .53, -.27), o + v(1.05, .53, .27), o + v(-1.05, .53, .27)], [(0, 0)] * 4, (4, 5, 6), UP); W.cbox_solid(o, 1.2, .7)
        for s in (-1.4, 1.4):
            W.beam("wood", o + v(s, -.3, .75), o + v(s, 1.05, .75), .13, DARKWOOD)
        W.beam("wood", o + v(-1.7, .98, .75), o + v(1.7, .98, .75), .11, BOARD)
        for i in range(5):
            W.cbox("thatch", f.at(.75 + (i % 3) * .95 - (i > 2) * -.45, .0 + (i > 2) * .5, .6), (.92, .5, .6), R.uniform(-.08, .08), tone((.9, .82, .6)))
        W.cbox_solid(f.at(1.7, 0, .6), 1.4, .9); straw(f.at(3.4, 0, 1.2)); straw(f.at(f.l - 2.5, 0, .8), 90, 1.)
        for i in range(3):      # collars on pegs
            q = f.at(f.l / 2 + 1. + i * .8, 2., .12); W.beam("wood", q - Z * .1, q + Z * .14, .05, DARKWOOD)
            for j in range(8):
                g, k = math.pi / 4 * j, math.pi / 4 * (j + 1); W.beam("leather", q + v(math.sin(g) * .2, -.3 + math.cos(g) * .3, .06), q + v(math.sin(k) * .2, -.3 + math.cos(k) * .3, .06), .08, tone((.6, .5, .42)))
    # One tall roof full of hay with a loft door.
    r = house(b, up="stone", roof="board", rise=b["d"] / 2 * .98, front=front, wings=((0, 4.4),), dormers=((-5, -1), (5, -1)), stacks=(), emblem="shoe", gables="wood", extra=extra, lit=.15, storey=3.6, hooded=False)
    return r


def keeper(b):
    def extra(f, ds, eave):
        # Outer stair to a lookout gallery, a board with the keys of the stores under a small roof.
        o = f.at(ds + 2.6, 1.05, .04); W.box("wood", o, X * 1.5, Z * .06, UP * 1.1, (.4, .33, .26))
        for i in range(10):
            q = o + v(.18 + (i % 5) * .28, .95 - (i // 5) * .5, .1); W.beam("iron", q, q - UP * .26, .03, (1.5, 1.4, 1.2)); lathe("brass", q - UP * .02 + Z * -.01, [(0, .05), (.03, .05)], (.8, .8, .8), 7)
        W.tiles(o + v(-.1, 1.4, 0), o + v(1.6, 1.4, 0), o + v(1.62, 1.18, .4), o + v(-.12, 1.18, .4), "board", 0, solid=False)
        x0 = -b["w"] / 2; z = b["d"] / 2; W.beam("wood", v(x0 + .8, .45, z + .5), v(x0 + 3., .45, z + .5), .4, (.5, .42, .33), .07)
        for x in (x0 + 1.05, x0 + 2.75):
            W.cbox("trim", v(x, -.1, z + .5), (.22, .5, .34), 0, PALE)
        for i in range(3):      # coils of rope for the stair
            lathe("cloth", v(b["w"] / 2 - 1.2 - i * .9, 0, z + .75), [(0, .2), (.02, .42), (.09, .45), (.16, .42), (.24, .4), (.26, .22), (.1, .18)], tone((.62, .52, .36)), 12)
        bucket(v(x0 + 3.4, 0, z + .5))
    house(b, up="timber", ridge="front", roof="slate", lime=LIME[2], rise=8., dormers=((3., 1), (3., -1), (-2.5, 1)), stacks=((.24, -.1), (-.22, .05)), emblem="key", ivy=1, extra=extra)


HOUSES = {23: guard, 24: carters, 25: stable, 98: keeper}


def plan():
    """Numbers of the plan turned into metres: w along the front, d deep, door from the middle of the front."""
    data = json.loads((ROOT / "data/valroche.json").read_text("utf8")); k = data["scale"]; out = {}
    for b in data["buildings"]:
        if not b["floors"]:
            continue
        p = [np.array(q) * k for q in b["polygon"]][:4]; e = np.array(b["entry"]) * k; c = sum(p) / 4
        i = min((0, 2), key=lambda i: np.linalg.norm((p[i] + p[i + 1]) / 2 - e)); a = (p[i] + p[i + 1]) / 2; n = (a - c) / np.linalg.norm(a - c)
        right = np.array([n[1], -n[0]])     # x of the model on the plan when +Z looks along n
        w = np.linalg.norm(p[1] - p[0]); out[b["id"]] = dict(b, w=w, d=np.linalg.norm(p[2] - p[1]), door=float(np.clip(np.dot(e - a, right), -w / 2 + 1.2, w / 2 - 1.2)))
    return out


if __name__ == "__main__":
    known = plan(); asked = [int(k) for k in sys.argv[1:] if k.isdigit()] or list(HOUSES)
    for number in asked:
        fresh(number * 7 + 1); SMOKE.clear(); HOUSES[number](known[number])
        export(f"house_{number:03d}", folder="assets/castle/city", marks={f"smoke_{i}": p for i, p in enumerate(SMOKE)})
