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
from kit import boxed, BOARD, DARKWOOD, IRON, R, ROOT, UP, W, at, bucket, castle, export, fresh, log, tone, unit, wall, wheel, window  # noqa: E402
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
            pane(f, s, y0 + .95, w, h, R.random() < lit, R.random() < shutters); OPEN.append((f, s - w / 2, s + w / 2, y0 + .95, y0 + .95 + h, "window"))


def clad(f, y0, y1, windows, lime, lit=.35, top=None, bay=1.45, shutters=.5, w=.95):
    """Upright weathered boards, the poor man's wall by the water."""
    n = round(f.l / .32); roof = top or (lambda s: y1); step = f.l / n
    for i in range(n):
        a, b = i * step, (i + 1) * step; o = .03 if i % 2 else .06; k = tone(tuple(c * .56 for c in lime), .7, 1.15); e = R.uniform(0, .07)
        pts = [f.at(a, y0 - e, o), f.at(b, y0 - e, o), f.at(b, roof(b), o), f.at(a, roof(a), o)]; W.quad("wood", pts, [(q[1], a * 1.7) if j in (0, 3) else (q[1], a * 1.7 + step) for j, q in enumerate(pts)], k, f.n)
    for y in (y0 + .1,) + (() if top else (y1 - .1,)):
        W.beam("wood", f.at(-.08, y, .07), f.at(f.l + .08, y, .07), .16, DARKWOOD, .22)
    for s in (.05, f.l - .05):
        if roof(s) > y0 + .4:
            W.beam("wood", f.at(s, y0, .05), f.at(s, roof(s), .05), .2, DARKWOOD)
    for s in windows:
        h = 1.15 if not top else .95
        if 0 < s < f.l and min(roof(s + w / 2), roof(s - w / 2)) > y0 + .9 + h:
            pane(f, s, y0 + .95, w, h, R.random() < lit, R.random() < shutters); OPEN.append((f, s - w / 2, s + w / 2, y0 + .95, y0 + .95 + h, "window"))


def masonry(f, y0, y1, windows, lit=.35, top=None, w=.8, sill=1.05, h=1.15, holes=(), base=None):
    """Ashlar side with windows set deep in the wall. holes are extra openings of kit.wall."""
    hs = [(s - w / 2, s + w / 2, y0 + sill, y0 + sill + h * .8, y0 + sill + h) for s in windows if .3 < s - w / 2 and s + w / 2 < f.l - .3]
    p, t = wall(f.p, f.q, f.n, top or (lambda s: y1), tuple(hs) + tuple(holes), y0 if base is None else base)
    for k in hs:
        OPEN.append((f, k[0], k[1], k[2], k[4], "window")); window(p, t, f.n, k, R.random() < lit, (R.uniform(1.8, 2.7), R.uniform(1.8, 2.7)) if R.random() < .5 else (0, 0))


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
OPEN = []       # every window of the house, so the rooms behind get the same ones
ROOMS = {}      # what city_rooms.py put into the finished houses


def leaf(f, h):
    """Plank door that follows the arch. Its own chunk: the game swings it open."""
    chunk, W.chunk = W.chunk, "Door"; a, b, y0, spring, crown = h; m, half, k = (a + b) / 2, (b - a) / 2, 7; w = (b - a) / k; o = -.24
    for i in range(k):
        s = a + w * (i + .5); W.beam("wood", f.at(s, y0 + R.uniform(.01, .04), o), f.at(s, spring + (crown - spring) * math.sqrt(max(0, 1 - ((s - m) / half) ** 2)) - .01, o), w * .96, tone((.47, .37, .27), .72, 1.1), .06)
    for e in (.045, -.045):
        for y in (.42, 1.5):
            W.beam("trim", f.at(a + .04, y0 + y, o + e), f.at(b - .16, y0 + y, o + e), .025, IRON, .07)
        c = f.at(b - .17, y0 + 1.02, o + e * 1.7); q = [c + f.t * .075 * math.cos(g) + UP * .075 * math.sin(g) for g in np.linspace(0, 2 * math.pi, 9)]
        for i in range(8):
            W.beam("trim", q[i], q[i + 1], .022, (.34, .31, .28))
    W.beam("wood", f.at(a + .1, y0 + .5, o - .05), f.at(b - .1, y0 + 1.45, o - .05), .1, DARKWOOD, .04); W.chunk = chunk


def house(b, up="timber", ground="stone", ridge="side", roof="slate", rise=None, jetty=.45, front=None, wings=(), dormers=(), stacks=((.3, .1),), emblem=None, sign_at=None, lime=None, gables=None, lit=.35, ivy=0, extra=None, hooded=True, storey=STOREY, sill=1.05):
    """Everything up to the chimney. front(f, holes) adds openings of the ground floor before the wall is laid."""
    import city_rooms
    OPEN.clear(); W.chunk = "house"; w, d, n = b["w"], b["d"], int(b["floors"]); lime = lime or R.choice(LIME); G = storey + .15; eave = G + STOREY * (n - 1); soft = up != "stone"; skin = clad if up == "boards" else framed; jet = jetty if soft and n > 1 else 0.
    base, high = sides(w, d), sides(w, d, jet * (n - 1), 0.)
    ds = b["door"] + w / 2; way = (ds - .6, ds + .6, .12, 1.95, 2.35); f = base[0]
    # Ground floor. Openings may bring their own dressing, it is built after the wall.
    holes, later = [way], []; program = city_rooms.PROGRAMS[b["id"]]; inside = city_rooms.plan_house(b, [(s - w / 2, .48) for s in (even(sides(w, d)[0], max(2, round(w / 2.4)), 1.3) if soft else even(f, max(2, round(w / 2.6))))] if n > 1 else [], b.get("side") or (1 if b["id"] % 2 else -1), len(stacks)); b["plan"] = inside
    if front:
        for h, dress in front(f, ds):
            holes.append(h); later.append((h, dress)); OPEN.append((f, h[0], h[1], h[2], h[4], "gate" if h[2] < .4 else "window"))
    OPEN.append((f, way[0], way[1], way[2], way[4], "door"))
    busy = lambda s: any(h[0] - .9 < s < h[1] + .9 for h in holes); k = max(2, round(w / 2.6))
    between = lambda s: len(program) > 1 and abs(s - w / 2 - inside["p"]) < .6
    masonry(f, 0, G, [s for s in even(f, k) if not busy(s) and not between(s)], lit, holes=holes, base=DEEP, sill=sill)
    for h, dress in later:
        dress(f, h)
    leaf(f, way); threshold(f, ds)
    if hooded:
        hood(f, ds)
    for i, g in enumerate(base[1:]):
        flat = 2 if i != 1 else 3
        masonry(g, 0, G, even(g, flat, 2.6), lit * .6, base=DEEP, sill=1.35 if i else 1.2, h=.95, w=.7) if ground == "stone" else skin(g, 0, G, even(g, flat, 2.6), lime, lit * .6)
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
        if soft:
            lay = sides(w, d, jet * j); k = max(2, round(w / 2.4)); hold = even(lay[0], k, 1.3)
            skin(lay[0], y0, y1, [s for s in hold if not (j == 1 and "bay" in b and abs(s - b["bay"]) < 1.7)], lime, lit); skin(lay[1], y0, y1, even(lay[1], 3, 2.2), lime, lit * .7); skin(lay[2], y0, y1, even(lay[2], 3, 2.2), lime, lit * .7); skin(lay[3], y0, y1, even(lay[3], 3, 2.2), lime, lit * .7)
            W.quad("wood", [lay[0].at(0, y0 + .02), lay[0].at(w, y0 + .02), lay[0].at(w, y0 + .02, -jet - .05), lay[0].at(0, y0 + .02, -jet - .05)], [(0, 0), (w, 0), (w, jet), (0, jet)], (.3, .26, .22), -UP)
            m = round(w / .9)
            for i in range(m + 1):      # beam ends and brackets carry the overhang
                s = .15 + (w - .3) * i / m; W.beam("wood", lay[0].at(s, y0 - .06, -jet - .1), lay[0].at(s, y0 - .06, .1), .17, tone(DARKWOOD), .2)
                if i % 3 == 0:
                    W.beam("wood", lay[0].at(s, y0 - .95, -jet + .05), lay[0].at(s, y0 - .12, -.05), .15, DARKWOOD)
        else:
            k = max(2, round(w / 2.6))
            for i, g in enumerate(base):
                masonry(g, y0, y1, [s for s in even(g, k if i in (0,) else 3, 1.4 if i == 0 else 2.4) if not (i == 0 and j == 1 and "bay" in b and abs(s - b["bay"]) < 1.7)], lit * (1 if i == 0 else .6))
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
        if soft:
            skin(g, eave, eave + rise, [g.l / 2 - 1.4, g.l / 2 + 1.4] if rise > 4.5 else [g.l / 2], lime, lit, t)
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
            (skin if soft else masonry)(g, y - .55, y + h2, [ww / 2], lime if soft else lit, **({"lit": lit, "top": q_top} if soft else {"top": q_top}))
            for s in (-1, 1):
                W.quad("plaster" if soft else "ashlar", [v(x + s * ww / 2, eave - .1, z1), v(x + s * ww / 2, y, z1), v(x + s * ww / 2, y, z1 - 1.6), v(x + s * ww / 2, eave - .1, z1 - 1.6)], [(0, 0), (0, .6), (1.6, .6), (1.6, 0)], lime if soft else (1, 1, 1), X * s)
            if stone:
                steps(g, y, h2, True)
    for s, k in dormers:
        if any(k * (c if ridge == "side" else a) > 0 and abs(s - (a if ridge == "side" else -c)) < 1.7 for a, c in inside["stacks"]):
            continue
        dormer(r, s, k, lit=R.random() < lit + .1, lime=lime)
    for x, z in inside["stacks"]:     # above the hearths
        reach = eave + rise * (1 - abs((z - mid[2]) if ridge == "side" else x) / half); chimney(x, z, reach - .8, max(reach + 1.3, eave + rise * .78 + 1.))
    if emblem:
        s = (sign_at if sign_at is not None else ds + (1.9 if ds < w / 2 else -1.9)); sign(f, s, 2.55 if jet else 3., emblem)
    if "bay" in b and n > 1:
        g = high[0] if not soft else sides(w, d, jet)[0]; OPEN.append((g, b["bay"] - .9, b["bay"] + .9, STOREY + 1.05, STOREY + 2.5, "bay"))
    hall = len(program) == 1
    if hall:        # the stores are open up to the roof
        floors = [(.12, eave, base, False)]
    else:
        floors = [(.12, G, base, ground != "stone")] + [(G + STOREY * (j - 1), G + STOREY * j, sides(w, d, jet * j) if soft else base, soft) for j in range(1, n)]
    ROOMS[b["id"]] = city_rooms.fill(b, b["id"], inside, floors, list(OPEN), dict(lime=lime, up=up, G=G, ends=[(g, r.top(g, eave)) for g in ends], ridge=lambda z: eave + rise * (1 - abs(z) / half), roof=dict(axis=ridge, half=half, rise=rise, mid=float(mid[2]) if ridge == "side" else 0.)))
    W.chunk = "house"
    if extra:
        W.chunk = "yard"; extra(f, ds, eave)
    if ivy:
        W.chunk = "leaves"; castle.ivy(v(ivy * (w / 2 - .7), .1, d / 2 + .03), X, UP, 1.5, eave * .85, 340, castle.IVY + castle.RUST[:2], .32, Z)
    return r


# --- the houses -----------------------------------------------------------------------------
def wagon(o, yaw, load=None):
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


# Things that stand in front of the doors. Every one gets the middle of its place on the ground.
def table(o, w=1.8, d=.75, h=.78):
    W.box("wood", o + v(-w / 2, h, -d / 2), X * w, Z * d, UP * .07, tone((.5, .42, .33)), bottom=True)
    for x in (-1, 1):
        W.beam("wood", o + v(x * (w / 2 - .15), -.2, -d * .35), o + v(x * (w / 2 - .15), h, d * .25), .09, DARKWOOD); W.beam("wood", o + v(x * (w / 2 - .15), -.2, d * .35), o + v(x * (w / 2 - .15), h, -d * .25), .09, DARKWOOD)
    W.cbox_solid(o, w * .8, h); return o + UP * (h + .07)


def pile(o, w, r, rows, mat="bark", length=.45, col=(.95, .9, .85)):
    """Round things stacked against the wall."""
    n = int(w / (2.1 * r))
    for j in range(rows):
        for i in range(n - j % 2):
            q = o + v(-w / 2 + r * 1.05 + (i + (j % 2) * .5) * 2.1 * r, r + j * r * 1.8, R.uniform(-.05, .05))
            if mat == "bark":
                log(q - Z * length, q + Z * length, r * R.uniform(.85, 1.05), col)
            else:
                W.barrel(q, length * 2, r, math.pi / 2)
    W.cbox_solid(o, w * .8, rows * r * 1.8)


def firewood(o): pile(o, 2.6, .12, 6)
def timber(o):
    for j in range(3):
        for i in range(4 - j):
            q = o + v(0, .17 + j * .31, (i - (3 - j) / 2) * .34); W.beam("wood", q - X * R.uniform(1.6, 1.9), q + X * R.uniform(1.6, 1.9), .28, tone((.55, .45, .33)))
    W.cbox_solid(o, 1.3, 1.)
def planks(o):
    for i in range(9):
        x = o + X * (i - 4) * .22; W.beam("wood", x + Z * R.uniform(.1, .35), x + UP * R.uniform(2.2, 3.) - Z * .55, .2, tone((.58, .47, .34)), .05)
def barrels(o):
    W.barrel(o - X * .55, 1.05, .4); W.barrel(o + X * .35 + Z * .1, .95, .37); W.barrel(o + X * 1.0 + v(0, .33, .25), .85, .33, 0.)
def crates(o):
    W.crate(o - X * .45, .8, .12); W.crate(o + X * .5, .65, -.2); W.crate(o + v(-.35, .8, 0), .5, .5)
def sacks(o):
    for i in range(7):
        W.boulder(o + v((i % 4 - 1.5 + (i > 3) * .5) * .5, (i > 3) * .32, R.uniform(-.08, .1)), (.62, .5, .55), i, tone((.86, .76, .56)), "cloth", False)
    W.cbox_solid(o, 1.3, .7)
def salt(o):
    sacks(o); W.boulder(o + v(.3, 0, .9), (1.1, .5, .9), 5, (1.5, 1.5, 1.5), "plaster", False)
def coal(o):
    for i in range(70):
        g, r = R.random() * 6.3, R.random() * 1.1; W.cbox("clod", o + v(math.cos(g) * r, max(0, .75 * (1 - r / 1.15)) - .05, math.sin(g) * r * .8), (.26, .2, .22), R.random() * 3, (.35, .35, .38), R.uniform(-.3, .3))
    W.boulder(o - UP * .1, (2., .75, 1.5), 3, (.3, .3, .32), "clod"); W.beam("haft", o + v(.9, .1, .5), o + v(1.2, 1.3, -.2), .04, BOARD)
def ore(o):
    crates(o - X * .3)
    for i in range(16):
        W.boulder(o + v(1.05 + R.gauss(0, .3), 0, R.gauss(.2, .25)), .32, i, R.choice(((1.2, .7, .45), (.8, .85, .95), (1., .95, .85))), "rock", False)
def bench(o):
    for x in (-.8, .8):
        W.cbox("trim", o + v(x, -.2, -.2), (.24, .65, .36), 0, PALE)
    W.beam("wood", o + v(-1.1, .47, -.2), o + v(1.1, .47, -.2), .4, (.5, .42, .33), .07); W.cbox_solid(o - Z * .2, .9, .5)
def anvil(o):
    log(o - UP * .1, o + UP * .55, .3); W.cbox("iron", o + UP * .55, (.3, .2, .2), 0, (1.4, 1.4, 1.4)); W.cbox("iron", o + UP * .74, (.72, .14, .26), 0, (1.7, 1.7, 1.7)); W.beam("iron", o + v(.34, .81, 0), o + v(.62, .84, 0), .1, (1.7, 1.7, 1.7)); W.beam("haft", o + v(-.35, .92, .2), o + v(.15, .92, -.05), .04, BOARD); W.cbox("iron", o + v(.13, .88, -.05), (.1, .1, .2), .3, (1.2, 1.2, 1.2)); W.cbox_solid(o, .7, .9)
    b = o + X * 1.3; W.barrel(b, .6, .34); W.quad("dark", [b + v(math.cos(g) * .28, .58, math.sin(g) * .28) for g in np.linspace(0, 6.28, 9)[:-1]], [(0, 0)] * 8, (4, 5, 6), UP)
def forge(o):
    """Open hearth under its own hood."""
    W.box("ashlar", o + v(-1, -.3, -.6), X * 2, Z * 1.2, UP * 1.1, (1, 1, 1), uv=(1.,)); W.quad("lamp", [o + v(x, .81, z) for x, z in ((-.7, -.4), (.7, -.4), (.7, .4), (-.7, .4))], [(0, 0), (1, 0), (1, 1), (0, 1)], (1.4, .7, .4), UP)
    for i in range(40):
        W.cbox("clod", o + v(R.gauss(0, .4), .8, R.gauss(0, .22)), (.14, .1, .12), R.random() * 3, (.4, .4, .45))
    for x in (-.92, .92):
        W.beam("wood", o + v(x, .7, .52), o + v(x, 2.3, .52), .14, DARKWOOD)
    W.tiles(o + v(-1.2, 2.95, -.75), o + v(1.2, 2.95, -.75), o + v(1.25, 2.25, .85), o + v(-1.25, 2.25, .85), "board", .02, solid=False); W.cbox_solid(o, 1.8, 1.4)
def grindstone(o):
    c = o + UP * .75
    for k in (-.18, .18):
        W.beam("wood", o + v(-.45, -.1, k), c + Z * k, .1, DARKWOOD); W.beam("wood", o + v(.45, -.1, k), c + Z * k, .1, DARKWOOD)
    q = [c + v(math.cos(g) * .42, math.sin(g) * .42, 0) for g in np.linspace(0, 2 * math.pi, 15)]
    for s in (-1, 1):
        W.quad("trim", [p + Z * .07 * s for p in q[:-1]], [(p[0], p[1]) for p in q[:-1]], (1, .98, .9), Z * s)
    for a, b in zip(q, q[1:]):
        W.quad("trim", [a - Z * .07, b - Z * .07, b + Z * .07, a + Z * .07], [(0, 0), (.2, 0), (.2, .14), (0, .14)], (1.1, 1.05, 1.), (a + b) / 2 - c)
    W.beam("iron", c - Z * .3, c + Z * .35, .05); W.beam("iron", c + Z * .35, c + v(0, -.25, .35), .04)
def tools(o):
    for i, (h, w) in enumerate(((1.5, .3), (1.6, .22), (1.4, .4), (1.7, .16))):
        x = o + X * (i - 1.5) * .4; W.beam("haft", x + Z * .1, x + UP * h - Z * .5, .045, BOARD); W.beam("iron", x + v(-w / 2, h, -.5), x + v(w / 2, h, -.5), .06, (1.3, 1.3, 1.3), .12)
def pots(o):
    for i in range(9):
        k = R.uniform(.7, 1.3); c = tone(R.choice(((.52, .30, .2), (.62, .42, .28), (.35, .3, .27)))); lathe("grain", o + v((i % 5 - 2) * .42 + (i > 4) * .2, 0, (i > 4) * .42 - .1), [(0, .1 * k), (.12 * k, .2 * k), (.3 * k, .19 * k), (.42 * k, .1 * k), (.48 * k, .13 * k), (.46 * k, .08 * k)], c, 9)
def kiln(o):
    lathe("trim", o - UP * .3, [(0, 1.1), (1., 1.05), (1.6, .8), (2.1, .42), (2.5, .3), (2.9, .3), (2.9, .2)], (.95, .8, .68), 12); W.quad("lamp", [o + v(x, y, 1.1) for x, y in ((-.28, 0), (.28, 0), (.28, .5), (0, .72), (-.28, .5))], [(0, 0)] * 5, (1.2, .6, .35), Z)
    for x in (-.4, .4):
        W.cbox("trim", o + v(x, -.2, 1.05), (.22, .85, .3), 0, PALE)
    W.cbox("trim", o + v(0, .62, 1.05), (1.05, .22, .32), 0, PALE); W.cbox_solid(o, 2., 2.); SMOKE.append(o + UP * 2.9)
def kettles(o):
    t = table(o)
    for i, (x, k) in enumerate(((-.6, 1.), (0, .7), (.5, .9))):
        lathe("brass", t + X * x, [(0, .12 * k), (.05 * k, .2 * k), (.2 * k, .22 * k), (.26 * k, .2 * k), (.27 * k, .23 * k), (.25 * k, .18 * k)], tone((.85, .75, .7)), 10)
    lathe("iron", o + v(1.35, 0, .1), [(.1, .12), (.18, .3), (.45, .36), (.62, .3), (.64, .34), (.6, .26)], (1.1, 1.1, 1.1), 11)
def cauldron(o):
    """Wash or tar kettle over the coals."""
    for g in (0, 2.1, 4.2):
        W.beam("wood", o + v(math.cos(g) * .8, -.1, math.sin(g) * .8), o + UP * 1.9, .08, DARKWOOD)
    W.beam("iron", o + UP * 1.8, o + UP * 1., .03, (1.2, 1.2, 1.2)); lathe("iron", o + UP * .35, [(0, .15), (.1, .36), (.35, .44), (.55, .38), (.58, .42), (.5, .34)], (1.1, 1.1, 1.1), 12); W.quad("dark", [o + v(math.cos(g) * .35, .86, math.sin(g) * .35) for g in np.linspace(0, 6.28, 11)[:-1]], [(0, 0)] * 10, (5, 5, 5), UP)
    for i in range(6):
        g = i * 1.05; log(o + v(math.cos(g) * .5, .05, math.sin(g) * .5), o + v(math.cos(g) * .08, .16, math.sin(g) * .08), .06)
    W.quad("lamp", [o + v(math.cos(g) * .22, .1, math.sin(g) * .22) for g in np.linspace(0, 6.28, 8)[:-1]], [(0, 0)] * 7, (1.2, .6, .3), UP); W.cbox_solid(o, .8, 1.)
def washing(o, cols=((.86, .83, .74), (.50, .40, .34), (.7, .68, .62), (.36, .38, .4)), w=3.4):
    a, b = o - X * w / 2, o + X * w / 2
    for p in (a, b):
        W.beam("wood", p - UP * .4, p + UP * 2.1, .1, DARKWOOD); W.beam("wood", p + v(0, 1.95, -.25), p + v(0, 1.95, .25), .07, DARKWOOD)
    line = lambda t: a + (b - a) * t + UP * (1.95 - .8 * t * (1 - t))
    for i in range(8):
        W.beam("cloth", line(i / 8), line((i + 1) / 8), .022, (.6, .55, .42))
    t = .06
    for c in cols:
        k = R.uniform(.17, .23); h = R.uniform(.7, 1.15); W.cloth(line(t), line(t + k - .02), line(t + k - .02) - UP * h + Z * .08, line(t) - UP * h + Z * .05, .05, c, .1, 7); t += k + .01
def dyed(o): washing(o, ((.42, .09, .07), (.62, .46, .12), (.12, .2, .3), (.2, .28, .13)))
def cloaks(o): washing(o, ((.16, .2, .13), (.22, .16, .12), (.14, .15, .19), (.3, .12, .09)))
def tubs(o):
    for x, r in ((-.6, .45), (.5, .5)):
        W.barrel(o + X * x, .55, r); W.quad("dark", [o + v(x + math.cos(g) * r * .82, .5, math.sin(g) * r * .82) for g in np.linspace(0, 6.28, 9)[:-1]], [(0, 0)] * 8, (6, 7, 8), UP)
    bucket(o + v(-.05, 0, .6))
def ropes(o):
    for i in range(4):
        k = R.uniform(.8, 1.1); lathe("cloth", o + v((i % 3 - 1) * .95, (i > 2) * .27, 0), [(0, .2), (.02, .42 * k), (.09, .45 * k), (.16, .42 * k), (.24, .4 * k), (.26, .22), (.1, .18)], tone((.62, .52, .36)), 12)
def ropewalk(o):
    for x in (-1.7, 1.7):
        W.beam("wood", o + v(x, -.3, -.3), o + v(x, 1.4, -.3), .12, DARKWOOD); W.beam("wood", o + v(x, -.3, .3), o + v(x, 1.4, .3), .12, DARKWOOD); W.beam("wood", o + v(x, 1.2, -.4), o + v(x, 1.2, .4), .12, DARKWOOD)
    for z in (-.25, 0, .25):
        W.beam("cloth", o + v(-1.7, 1.27, z), o + v(1.7, 1.27, z), .045, (.66, .56, .38))
def net(o, w=2.8, fish=False):
    a, b = o - X * w / 2, o + X * w / 2
    for p in (a, b):
        W.beam("wood", p + Z * .4 - UP * .3, p + UP * 2.2, .1, DARKWOOD); W.beam("wood", p - Z * .4 - UP * .3, p + UP * 2.2, .1, DARKWOOD)
    W.beam("wood", a + UP * 2.15 - X * .2, b + UP * 2.15 + X * .2, .09, DARKWOOD)
    if fish:
        for y in (1.3, 1.75):
            W.beam("wood", a + UP * y, b + UP * y, .05, DARKWOOD)
        for y in (2.1, 1.72, 1.27):
            for i in range(9):
                p = a + v(.3 + i * (w - .6) / 8, y, 0); W.beam("scales", p, p - UP * .32, .11, tone((1., 1., .95)), .04); W.beam("scales", p - UP * .32, p - UP * .42, .14, (.8, .8, .8), .02)
        return
    n, m = 11, 7; f = lambda i, j: a + v(w * i / n, 2.12 - 1.9 * j / m - .25 * math.sin(math.pi * i / n) * j / m, .1 + .12 * math.sin(i * 1.7 + j))
    for i in range(n):
        for j in range(m):
            for p, q in ((f(i, j), f(i + 1, j + 1)), (f(i + 1, j), f(i, j + 1))):
                s = Z * .012 + X * .012; W.quad("cloth", [p - s, p + s, q + s, q - s], [(0, 0), (.02, 0), (.02, .3), (0, .3)], (.42, .36, .26), Z)
def fishrack(o): net(o, 2.6, True)
def boat(o, w=3.8):
    """Upturned clinker boat on two trestles."""
    prof = lambda t: math.sqrt(max(0, 1 - abs(2 * t - 1) ** 2.4)); n, m = 10, 6; k = (.36, .30, .24)
    p = lambda i, j: o + v(-w / 2 + w * i / n, .45 + .62 * math.sin(math.pi * j / m) * (.35 + .65 * prof(i / n)), .72 * math.cos(math.pi * j / m) * prof(i / n))
    for j in range(m):
        c = tone(k, .7, 1.2)
        for i in range(n):
            q = [p(i, j), p(i + 1, j), p(i + 1, j + 1), p(i, j + 1)]; W.quad("wood", q, [(i * .4, j * .3), (i * .4 + .4, j * .3), (i * .4 + .4, j * .3 + .25), (i * .4, j * .3 + .25)], c, (q[0] + q[2]) / 2 - o - UP * .4)
    for i in range(n):
        W.beam("wood", p(i, 3) + UP * .03, p(i + 1, 3) + UP * .03, .08, DARKWOOD, .12)
    for x in (-1, 1):
        W.beam("wood", o + v(x, .42, -.75), o + v(x, .42, .75), .12, DARKWOOD)
        for z in (-.6, .6):
            W.beam("wood", o + v(x, -.3, z * 1.2), o + v(x, .42, z), .1, DARKWOOD)
    W.cbox_solid(o, 2.2, 1.)
def oars(o):
    for i in range(5):
        x = o + X * (i - 2) * .3; W.beam("haft", x + Z * .2, x + UP * 2.3 - Z * .55, .05, tone((.7, .6, .45))); W.beam("haft", x + UP * 2.2 - Z * .52, x + UP * 2.8 - Z * .68, .17, tone((.7, .6, .45)), .03)
def anchor(o):
    a = o + v(-.6, .15, .2); b = o + v(.4, 1.5, -.5); d = unit(b - a); W.beam("iron", a, b, .1, (1.1, 1., .9)); s = Z * .8 + X * .3
    W.beam("iron", b - d * .25 - unit(s) * .5, b - d * .25 + unit(s) * .5, .08, (1.1, 1., .9))
    for k in (-1, 1):
        q = [a, a + unit(s) * .4 * k + d * .1, a + unit(s) * .62 * k + d * .4]; W.beam("iron", q[0], q[1], .1, (1.1, 1., .9)); W.beam("iron", q[1], q[2], .11, (1.1, 1., .9))
    ropes(o + X * .9)
def sails(o):
    for i in range(4):
        q = o + v(0, .2 + (i // 3) * .36, (i % 3 - 1) * .42 if i < 3 else 0); W.tube([q - X * 1.4, q, q + X * 1.4], [.17, .22, .17], "cloth", 8, tone((.86, .82, .72)), .12)
        for x in (-.8, 0, .8):
            W.beam("cloth", q + v(x, -.2, .23), q + v(x, .24, .05), .04, (.5, .42, .3))
def stones(o):
    for i in range(5):
        W.cbox("trim", o + v((i % 3 - 1) * .95 + (i > 2) * .45, (i > 2) * .55, R.uniform(-.1, .1)), (.85, .52, .6), R.uniform(-.08, .08), tone((1.05, 1.02, .95)))
    W.cbox_solid(o, 1.8, .9); castle.rubble([o - X, o + X + Z * .5], 0, 26, .35, 4, (.05, .16))
def carving(o):
    W.cbox("trim", o - UP * .2, (1.1, .6, .9), .1, PALE); W.statue(o + UP * .35, 1.5); castle.rubble([o - X, o + X + Z * .5], 0, 26, .35, 4, (.05, .16))
def graves(o):
    for i in range(4):
        x = o + v((i - 1.5) * .72, -.1, -.3 + R.uniform(-.1, .1)); h = R.uniform(.8, 1.15); d = unit(v(0, 1, -.22)); t = tone((.95, .93, .88)); W.box("trim", x - X * .27, X * .54, Z * .13, d * h, t); W.box("trim", x - X * .18 + d * h, X * .36, Z * .13, d * .14, t)
        W.beam("dark", x + d * h * .85 + Z * .14 - X * .0, x + d * h * .45 + Z * .14, .035, (6, 6, 6), .02); W.beam("dark", x + d * h * .72 + Z * .14 - X * .13, x + d * h * .72 + Z * .14 + X * .13, .035, (6, 6, 6), .02)
def coffins(o):
    for i in range(3):
        x = o + v((i - 1) * .85, -.05, -.05); d = unit(v(0, 1, -.28)); c = tone((.42, .33, .24)); w = lambda y: X * (.2 + .15 * min(y / 1.35, 1) - max(0, y - 1.35) * .22); n = np.cross(X, d)
        for y0, y1 in ((0, 1.35), (1.35, 1.9)):
            a, b = x + d * y0, x + d * y1; W.quad("wood", [a - w(y0) + n * -.3, a + w(y0) + n * -.3, b + w(y1) + n * -.3, b - w(y1) + n * -.3], [(0, 0), (0, .5), (1, .5), (1, 0)], c, Z)
            for s in (-1, 1):
                W.quad("wood", [a + w(y0) * s - n * .3, b + w(y1) * s - n * .3, b + w(y1) * s, a + w(y0) * s], [(0, 0), (1, 0), (1, .3), (0, .3)], tuple(.7 * k for k in c), X * s)
        W.beam("trim", x + d * 1.65 - n * .32, x + d * .75 - n * .32, .05, IRON); W.beam("trim", x + d * 1.35 - n * .32 - X * .17, x + d * 1.35 - n * .32 + X * .17, .05, IRON)
def hay(o):
    for i in range(5):
        W.cbox("thatch", o + v((i % 3 - 1) * .95 + (i > 2) * .45, (i > 2) * .5, 0), (.92, .5, .6), R.uniform(-.08, .08), tone((.9, .82, .6)))
    W.cbox_solid(o, 1.8, .9); straw(o + Z * .8, 50)
def trough(o):
    for z in (-.3, .3):
        W.beam("wood", o + v(-1.1, .42, z), o + v(1.1, .42, z), .07, tone(BOARD), .4)
    for x in (-1.1, 1.1):
        W.cbox("wood", o + v(x, -.2, 0), (.1, .85, .75), 0, BOARD)
    W.quad("dark", [o + v(-1.05, .53, -.27), o + v(1.05, .53, -.27), o + v(1.05, .53, .27), o + v(-1.05, .53, .27)], [(0, 0)] * 4, (4, 5, 6), UP); W.cbox_solid(o, 1.2, .7)
def rail(o):
    for s in (-1.3, 1.3):
        W.beam("wood", o + v(s, -.4, 0), o + v(s, 1.05, 0), .13, DARKWOOD)
    W.beam("wood", o + v(-1.6, .98, 0), o + v(1.6, .98, 0), .11, BOARD); straw(o, 40)
def handcart(o):
    for i in range(5):
        W.beam("wood", o + v(-.8, .55, (i - 2) * .19), o + v(.8, .68, (i - 2) * .19), .18, tone(BOARD), .04)
    for z in (-.5, .5):
        W.beam("wood", o + v(-1.9, .06, z), o + v(.85, .66, z), .07, DARKWOOD); W.beam("wood", o + v(-.8, .8, z), o + v(.8, .93, z), .05, DARKWOOD, .14); wheel(o + v(.1, .46, z * 1.25), Z, .46)
        for x in (-.75, 0, .75):
            W.beam("wood", o + v(x, .55, z), o + v(x, .95, z), .05, DARKWOOD)
    W.cbox_solid(o, 1.2, .9)
def carthandle(o): wagon(o, 0., "sacks")
def emptywagon(o): wagon(o, 0.)
def barrelwagon(o): wagon(o, 0., "barrels")
def hoops(o):
    barrels(o)
    for i in range(4):
        c = o + v(-1.35 - i * .05, .45, -.1 + i * .12); q = [c + v(.06 * math.sin(g), math.sin(g) * .42, math.cos(g) * .42) for g in np.linspace(0, 6.284, 13)]
        for a, b in zip(q, q[1:]):
            W.beam("iron", a, b, .025, (1.4, 1.2, 1.), .05)
def sawhorse(o):
    for x in (-.7, .7):
        for k in (-1, 1):
            W.beam("wood", o + v(x, -.2, k * .4), o + v(x, 1.0, -k * .3), .1, DARKWOOD)
    log(o + v(-1.5, .85, 0), o + v(1.5, .85, 0), .19); W.quad("steel", [o + v(.2, .75, -.7), o + v(.2, .75, .7), o + v(.2, 1.2, .65), o + v(.2, 1.12, -.65)], [(0, 0), (1.4, 0), (1.4, .4), (0, .4)], (.7, .65, .6), X); W.quad("steel", [o + v(.19, .75, -.7), o + v(.19, .75, .7), o + v(.19, 1.2, .65), o + v(.19, 1.12, -.65)], [(0, 0), (1.4, 0), (1.4, .4), (0, .4)], (.7, .65, .6), -X)
    for _ in range(18):
        q = o + v(R.gauss(0, .7), .03, R.gauss(0, .5)); W.beam("wood", q, q + v(R.uniform(-.2, .2), .02, R.uniform(-.2, .2)), .07, tone((.8, .63, .44)), .02)
def slates(o):
    for i in range(5):
        x = o + X * (i - 2) * .5
        for j in range(9):
            W.box("grain", x + v(-.21, .02 + j * .05, -.2 + R.uniform(-.03, .03)), X * .42, Z * .5, UP * .04, tone(ROOFS["slate" if i % 2 else "clay"], .8, 1.4))
def candles(o):
    t = table(o)
    for i in range(16):
        h = R.uniform(.1, .32); q = t + v(R.uniform(-.8, .8), 0, R.uniform(-.28, .28)); W.beam("bone", q, q + UP * h, .055, tone((1.1, 1., .85)))
    W.beam("wood", o + v(-.95, 1.7, -.4), o + v(.95, 1.7, -.4), .06, DARKWOOD)
    for i in range(11):
        q = o + v(-.85 + i * .17, 1.68, -.4); W.beam("bone", q, q - UP * .34, .045, tone((1.1, 1., .85)))
    for x in (-.95, .95):
        W.beam("wood", o + v(x, -.1, -.4), o + v(x, 1.75, -.4), .08, DARKWOOD)
def bread(o):
    t = table(o)
    for i in range(12):
        W.boulder(t + v(-.72 + (i % 6) * .29, -.02, (i // 6) * .32 - .16), (.3, .2, .24), i, tone((.80, .48, .24)), "grain", False)
def cheese(o):
    t = table(o)
    for x, y in ((-.6, 0), (-.6, .14), (-.1, 0), (.4, 0), (.4, .14), (.4, .28)):
        lathe("grain", t + v(x, y, 0), [(0, .2), (.03, .22), (.1, .22), (.13, .2), (.131, .0)], tone((.95, .74, .36)), 12)
def books(o):
    t = table(o)
    for i in range(14):
        c = tone(R.choice(((.4, .12, .08), (.14, .2, .16), (.3, .22, .12), (.15, .15, .24)))); W.cbox("leather", t + v(-.75 + (i % 5) * .37, (i // 5) * .07, R.uniform(-.1, .1)), (.28, .065, .2), R.uniform(-.4, .4), c)
    W.cbox("weave", t + v(.55, .02, .15), (.5, .02, .34), .2, (.9, .84, .68))
def herbs(o):
    W.beam("wood", o + v(-1.2, 1.95, -.35), o + v(1.2, 1.95, -.35), .06, DARKWOOD); W.leaf_n = None
    for x in (-1.2, 1.2):
        W.beam("wood", o + v(x, -.2, -.35), o + v(x, 2.0, -.35), .09, DARKWOOD)
    for i in range(7):
        q = o + v(-1 + i * .33, 1.9, -.33); c = R.choice(((.24, .32, .14), (.4, .34, .16), (.3, .16, .24)))
        for k in range(6):
            W.beam("thatch", q, q + v(R.gauss(0, .08), -.5 - R.random() * .15, R.gauss(0, .06)), .035, tone(c))
def flasks(o):
    t = table(o); herbs(o)
    for i in range(9):
        c = R.choice(((.1, .5, .3), (.5, .12, .1), (.2, .3, .65), (.6, .45, .1))); lathe("plain", t + v(-.75 + i * .19, 0, R.uniform(-.2, .2)), [(0, .05), (.03, .075), (.1, .065), (.14, .025), (.2, .025), (.21, .035)], tone(c), 8)
def panes(o):
    for i in range(4):
        x = o + v((i - 1.5) * .62, 0, .1); d = unit(v(0, 1, -.3)); a, b = x - X * .26, x + X * .26; c = ((.6, .16, .1), (.15, .4, .3), (.55, .45, .15), (.16, .25, .5))[i]
        for j in range(3):
            for k in range(2):
                p = a + (b - a) * k / 2 + d * (.05 + j * .4); W.quad("plain", [p, p + X * .26, p + X * .26 + d * .4, p + d * .4], [(0, 0)] * 4, tone(c if (j + k) % 2 else (.6, .62, .55), .8, 1.2), Z)
        for p, q in ((a, b), (a + d * 1.25, b + d * 1.25), (a, a + d * 1.25), (b, b + d * 1.25)):
            W.beam("wood", p, q, .06, DARKWOOD)
def hides(o, n=2):
    for i in range(n):
        c = o + X * (i - (n - 1) / 2) * 1.75
        for x in (-.7, .7):
            W.beam("wood", c + v(x, -.2, .1), c + v(x, 1.9, -.2), .08, DARKWOOD)
        for y in (.35, 1.8):
            W.beam("wood", c + v(-.8, y, -.04), c + v(.8, y, -.04), .07, DARKWOOD)
        q = [(-.25, .5), (.25, .5), (.4, .75), (.6, .6), (.5, 1.2), (.62, 1.6), (.2, 1.6), (0, 1.75), (-.2, 1.6), (-.62, 1.6), (-.5, 1.2), (-.6, .6), (-.4, .75)]; W.quad("fur" if i else "hide", [c + v(x, y, .02 - y * .02) for x, y in q], q, tone((.75, .6, .45)), Z)
def traps(o):
    hides(o - X * .3, 1)
    for i in range(3):
        c = o + v(1.0, .1 + i * .5, -.3); W.beam("iron", c - X * .3, c + X * .3, .05, (1.1, 1., .9))
        for k in range(7):
            W.beam("iron", c + v(-.28 + k * .09, 0, .0), c + v(-.28 + k * .09, .09, .03), .025, (1.4, 1.3, 1.2))
def antlers(o):
    c = o + v(0, 2.7, -.68); W.cbox("bone", c - UP * .1, (.16, .3, .16), 0, (.9, .85, .7))
    for k in (-1, 1):
        q = [c + UP * .2, c + v(k * .3, .4, .12), c + v(k * .45, .75, .16), c + v(k * .38, 1.1, .1)]; W.tube(q, [.045, .04, .03, .012], "bone", 6, (.9, .82, .66), .05)
        for i in (1, 2):
            W.beam("bone", q[i], q[i] + v(k * .24, .22, .06), .03, (.9, .82, .66))
def targets(o):
    for x in (-.8, .8):
        c = o + v(x, 1.1, 0); W.beam("wood", c + v(-.4, -1.4, -.4), c + UP * .5 - Z * .1, .09, DARKWOOD); W.beam("wood", c + v(.4, -1.4, -.4), c + UP * .5 - Z * .1, .09, DARKWOOD)
        for r, col, z in ((.55, (.9, .8, .55), .0), (.36, (.5, .14, .1), .012), (.16, (.9, .84, .7), .024)):
            W.quad("thatch" if r > .5 else "cloth", [c + v(math.cos(g) * r, math.sin(g) * r, z) for g in np.linspace(0, 6.284, 17)[:-1]], [(math.cos(g) * r, math.sin(g) * r) for g in np.linspace(0, 6.284, 17)[:-1]], col, Z)
def board(o):
    """Notices nailed under a small roof."""
    for x in (-.9, .9):
        W.beam("wood", o + v(x, -.3, 0), o + v(x, 2.3, 0), .13, DARKWOOD)
    for i in range(6):
        W.beam("wood", o + v(-.9, .95 + i * .2, 0), o + v(.9, .95 + i * .2, 0), .19, tone(BOARD), .05)
    for i in range(8):
        c = o + v(-.65 + (i % 4) * .42, 1.12 + (i // 4) * .5 + R.uniform(-.06, .06), .045); g = R.uniform(-.12, .12); a, b = v(math.cos(g), math.sin(g), 0) * .15, v(-math.sin(g), math.cos(g), 0) * .2; W.quad("weave", [c - a - b, c + a - b, c + a + b, c - a + b], [(0, 0), (.3, 0), (.3, .4), (0, .4)], tone((.92, .86, .70)), Z)
    for k in (-1, 1):
        W.tiles(o + v(-1.15, 2.65, 0), o + v(1.15, 2.65, 0), o + v(1.15, 2.3, .5 * k), o + v(-1.15, 2.3, .5 * k), "board", 0, solid=False)
def scale(o):
    """Big beam scales for loads."""
    for k in (-1, 1):
        W.beam("wood", o + v(k * .5, -.3, -.3), o + v(0, 2.6, 0), .13, DARKWOOD)
    W.beam("wood", o + v(-1.3, 2.35, 0), o + v(1.3, 2.45, 0), .12, DARKWOOD)
    for k, y in ((-1, .55), (1, .65)):
        c = o + v(k * 1.2, y, 0); W.cbox("wood", c, (.7, .06, .7), 0, BOARD, bottom=True)
        for x in (-.32, .32):
            for z in (-.32, .32):
                W.beam("iron", c + v(x, 0, z), o + v(k * 1.25, 2.38 + k * .04, 0), .02, (1.1, 1.1, 1.1))
    W.cbox("iron", o + v(1.2, .71, 0), (.25, .3, .25), .2, (1.2, 1.2, 1.2)); W.boulder(o + v(-1.2, .6, 0), .45, 3, (.86, .76, .56), "cloth", False); W.cbox_solid(o, 1.8, 1.4)
def strongbox(o):
    W.cbox("wood", o, (1.0, .5, .55), .1, (.45, .35, .27)); W.cbox("iron", o + UP * .5, (1.04, .06, .6), .1, (1.3, 1.3, 1.3))
    for x in (-.35, 0, .35):
        W.cbox("iron", o + v(x, 0, .03 - x * .1), (.08, .52, .58), .1, (1.3, 1.3, 1.3))
def herbbed(o, w=3.):
    for i in range(int(w / .3)):
        for z in (-.35, .35):
            q = o + v(-w / 2 + .15 + i * .3, 0, z); W.boulder(q - UP * .02, (.42, .26, .46), i, tone((1.05, 1., .95)), "clod", False)
            if R.random() < .8:
                for m in range(9):
                    g = m * 2.4; r = .03 + .016 * m; d = v(math.cos(g), 0, math.sin(g)); W.leaf(q + d * r + UP * (.28 - m * .01), d * (.3 + m * .08) + UP, .19, 2, tone(R.choice(((.30, .42, .13), (.38, .47, .16), (.24, .34, .12))), .75, 1.2))
    c = [o + v(x, 0, z) for x, z in ((-w / 2, -.7), (w / 2, -.7), (w / 2, .7), (-w / 2, .7))]
    for i in range(4):
        a, b = c[i], c[(i + 1) % 4]; W.beam("wood", a + UP * .12, b + UP * .12, .08, tone(BOARD), .3); W.beam("wood", a - UP * .2, a + UP * .38, .1, DARKWOOD)
def shields(o):
    for i, col in enumerate(((.42, .1, .07), (.16, .22, .3), (.5, .4, .16))):
        c = o + v((i - 1) * .75, 1.9, -.66); q = [(-.27, .34), (.27, .34), (.27, 0), (0, -.42), (-.27, 0)]; W.quad("leather", [c + v(x, y, .04) for x, y in q], q, col, Z)
        for a, b in zip(q, q[1:] + q[:1]):
            W.beam("iron", c + v(*a, .04), c + v(*b, .04), .05, (1.4, 1.4, 1.4))
        W.beam("iron", c + v(0, .34, .05), c + v(0, -.4, .05), .035, (1.4, 1.4, 1.4))
def dummy(o):
    W.beam("wood", o - UP * .4, o + UP * 1.7, .12, DARKWOOD); W.beam("wood", o + v(-.6, 1.3, 0), o + v(.6, 1.3, 0), .09, DARKWOOD); W.boulder(o + UP * .75, (.55, .75, .42), 2, (.9, .82, .6), "thatch", False); W.boulder(o + UP * 1.5, (.3, .34, .3), 4, (.86, .76, .56), "cloth", False)
    for g in (.3, 1.2):
        W.beam("haft", o + v(math.sin(g) * .3, 1.1, .3), o + v(math.sin(g) * .9, 1.5, .8), .025, (.8, .7, .5))
def lantern(o):
    W.beam("wood", o - UP * .4, o + UP * 2.7, .14, DARKWOOD); W.beam("iron", o + UP * 2.6, o + v(.55, 2.6, 0), .05, (1.2, 1.2, 1.2)); c = o + v(.5, 2.05, 0); W.beam("iron", c + UP * .4, c + UP * .56, .02); W.cbox("lamp", c, (.18, .28, .18), 0, (1, 1, 1)); lathe("iron", c + UP * .28, [(0, .17), (.12, .03)], (1.1, 1.1, 1.1), 4); W.cbox("iron", c - UP * .04, (.24, .04, .24), 0, (1.1, 1.1, 1.1), bottom=True)
    for x in (-.1, .1):
        for z in (-.1, .1):
            W.beam("iron", c + v(x, 0, z), c + v(x, .3, z), .025, (1.1, 1.1, 1.1))
def tree(o):
    W.chunk = "leaves"; W.branch(o - UP * .3, UP + X * .06, 3.6, .13, 2, .1, (1.2, 1.15, 1.1), .1); W.crown(o + UP * 3.9, (1.5, 1.3, 1.4), 620, 0, R.choice((castle.GOLD, castle.AMBER)), .45); W.cbox_solid(o, .35, 3); W.chunk = "yard"
def bare(o):
    W.chunk = "leaves"; W.branch(o - UP * .3, UP - X * .08, 2.6, .17, 4, .2, (.62, .58, .52), .1); W.cbox_solid(o, .35, 3); W.chunk = "yard"
def lowwall(o):
    W.parapet([o - X * 1.7, o + X * 1.7], -.3, .95, 1.1, .42, .5, 2.6, .9, R.randint(0, 99))
def saint(o):
    """Roadside shrine: a saint in a stone niche with a light at her feet."""
    W.cbox("trim", o - UP * .3, (1.15, 1.15, .95), 0, PALE)
    for x in (-.48, .48):
        W.cbox("trim", o + v(x, .85, 0), (.16, 1.5, .7), 0, (.95, .92, .84))
    W.cbox("trim", o + v(0, .85, -.32), (.9, 1.5, .1), 0, (.7, .68, .62)); W.gable(o + v(-.6, 2.3, .42), o + v(.6, 2.3, .42), v(0, 0, -.84), .6, 2.2, "slate", "trim", .1, spikes=False); q = o + UP * .85; W.statue(q - UP * .2, 1.15); W.cbox("lamp", q + v(.3, 0, .3), (.1, .16, .1), 0, (1, 1, 1)); W.cbox_solid(o, 1.1, 2.)


# name: (builder, width, row). Row 1 leans on the wall, row 2 stands out in the yard.
THINGS = {"firewood": (firewood, 2.7, 1), "timber": (timber, 3.9, 2), "planks": (planks, 2.1, 1), "barrels": (barrels, 2.6, 1), "crates": (crates, 1.9, 1), "sacks": (sacks, 2.4, 1), "salt": (salt, 2.4, 1), "coal": (coal, 2.6, 1), "ore": (ore, 2.8, 1), "bench": (bench, 2.3, 1), "anvil": (anvil, 2.6, 2), "forge": (forge, 2.6, 2), "grindstone": (grindstone, 1.2, 2), "tools": (tools, 1.8, 1), "pots": (pots, 2.4, 1), "kiln": (kiln, 2.6, 2), "kettles": (kettles, 2.9, 1), "cauldron": (cauldron, 1.9, 2), "washing": (washing, 3.7, 2), "dyed": (dyed, 3.7, 2), "cloaks": (cloaks, 3.7, 2), "tubs": (tubs, 2.2, 1), "ropes": (ropes, 2.9, 1), "ropewalk": (ropewalk, 3.7, 2), "net": (net, 3.2, 2), "fishrack": (fishrack, 3., 2), "boat": (boat, 4., 2), "oars": (oars, 1.7, 1), "anchor": (anchor, 3., 1), "sails": (sails, 3., 1), "stones": (stones, 3., 2), "carving": (carving, 1.6, 2), "graves": (graves, 3., 1), "coffins": (coffins, 2.6, 1), "hay": (hay, 3., 1), "trough": (trough, 2.4, 2), "rail": (rail, 3.3, 2), "handcart": (handcart, 3., 2), "wagon": (carthandle, 4.8, 2), "emptywagon": (emptywagon, 4.8, 2), "barrelwagon": (barrelwagon, 4.8, 2), "hoops": (hoops, 3.2, 1), "sawhorse": (sawhorse, 3.1, 2), "slates": (slates, 2.6, 1), "candles": (candles, 2.1, 1), "bread": (bread, 2., 1), "cheese": (cheese, 2., 1), "books": (books, 2., 1), "herbs": (herbs, 2.5, 1), "flasks": (flasks, 2.5, 1), "panes": (panes, 2.6, 1), "hides": (hides, 3.5, 2), "traps": (traps, 2.6, 1), "targets": (targets, 3., 2), "board": (board, 2.3, 2), "scale": (scale, 3.3, 2), "strongbox": (strongbox, 1.2, 1), "garden": (herbbed, 3.2, 2), "dummy": (dummy, 1.4, 2), "lantern": (lantern, 1., 2), "tree": (tree, 2.2, 2), "bare": (bare, 1.6, 2), "wall": (lowwall, 3.5, 2), "shrine": (saint, 1.4, 2), "shields": (shields, 2.4, 1), "antlers": (antlers, 1.2, 1)}


# --- parts some houses have -----------------------------------------------------------------
def turret(b, eave, side, up=4.2, ap=1.25, kind="slate", front=1):
    """Round-the-corner watch room on stepped corbels."""
    c = v(side * (b["w"] / 2 - .2), 0, front * (b["d"] / 2 - .2)); o8 = castle.octagon(c, ap); y0, y1 = eave - 1.4, eave + up
    for i in range(4):
        W.prism(castle.octagon(c, ap * (.4 + .16 * i)), y0 - 1.6 + .4 * i, y0 - 1.2 + .4 * i, "trim", "trim", PALE, solid=False)
    W.prism(castle.octagon(c, ap), y0, y1, "ashlar", "flags", solid=False); W.band(o8, y0, .1, .2, True, PALE); W.band(o8, y1 - .2, .12, .24, True, PALE)
    for i in range(8):
        p, q = o8[i], o8[(i + 1) % 8]; m = (p + q) / 2; n = unit(m - at(c, 0)); g = Face(m - unit(q - p) * .4, m + unit(q - p) * .4, n)
        for y in (y1 - 1.6,) + ((y0 + .9,) if up > 3 else ()):
            W.quad("lamp" if R.random() < .3 else "dark", [g.at(.2, y, .02), g.at(.6, y, .02), g.at(.6, y + 1., .02), g.at(.4, y + 1.25, .02), g.at(.2, y + 1., .02)], [(0, 0), (.4, 0), (.4, .8), (.2, 1), (0, .8)], (1, 1, 1), n); W.box("trim", g.at(.08, y - .13), X * 0 + g.t * .64, n * .12, UP * .12, PALE, bottom=True)
    cone(c, ap + .3, y1, ap * 3.5, kind)


def oriel(b, s, y, lime, w=2.3, h=2.1, out=.85):
    """Glazed bay hung on the front, lit from inside."""
    x0 = s - w / 2 - b["w"] / 2; z = b["z"]; a, c, d, e = v(x0, 0, z), v(x0 + .5, 0, z + out), v(x0 + w - .5, 0, z + out), v(x0 + w, 0, z)
    for p, q in ((a, c), (c, d), (d, e)):
        n = unit(np.cross(q - p, UP)) * -1; n = n if n[2] > 0 else -n; f = Face(p, q, n); W.quad("plaster", [f.at(0, y), f.at(f.l, y), f.at(f.l, y + h), f.at(0, y + h)], [(0, 0), (f.l, 0), (f.l, h), (0, h)], lime, n)
        for t in (0, f.l):
            W.beam("wood", f.at(t, y, .02), f.at(t, y + h, .02), .14, DARKWOOD)
        for t in (0, .55, h - .06):
            W.beam("wood", f.at(-.05, y + t, .03), f.at(f.l + .05, y + t, .03), .14, DARKWOOD, .16)
        pane(f, f.l / 2, y + .68, f.l - .4, h - .95, True, False)
    for i in range(3):
        k = 1 - (i + 1) * .27; W.prism([v(x0 + w / 2 - w / 2 * k, 0, z - .05), v(x0 + w / 2 - (w / 2 - .5) * k, 0, z + out * k), v(x0 + w / 2 + (w / 2 - .5) * k, 0, z + out * k), v(x0 + w / 2 + w / 2 * k, 0, z - .05)], y - .2 * (i + 1), y - .2 * i + .02, "wood", None, tuple(1.3 * q for q in DARKWOOD), solid=False)
    tip = v(x0 + w / 2, y + h + 1.2, z)
    for p, q in ((a, c), (c, d), (d, e)):
        g = lambda k: at(k + (k - v(x0 + w / 2, 0, z)) * .16, y + h); shingles(tip - X * .02, tip + X * .02, g(q), g(p), ROOFS["slate"])


def gallery(b, y, w0, w1, stair=False):
    """Balcony of turned posts along the front."""
    z = b["z"]; out = 1.35
    for i in range(6):
        W.beam("wood", v(w0, y - .02, z + .15 + i * .23), v(w1, y - .02, z + .15 + i * .23), .22, tone(BOARD), .06)
    n = max(2, round((w1 - w0) / 1.9))
    for i in range(n + 1):
        x = w0 + (w1 - w0) * i / n; W.beam("wood", v(x, y - .12, z - .1), v(x, y - .12, z + out + .1), .15, DARKWOOD); W.beam("wood", v(x, y - 1.05, z + .02), v(x, y - .16, z + out - .15), .12, DARKWOOD); W.beam("wood", v(x, y - .1, z + out), v(x, y + 1.02, z + out), .12, DARKWOOD)
    W.beam("wood", v(w0 - .1, y + 1.02, z + out), v(w1 + .1, y + 1.02, z + out), .12, DARKWOOD); m = round((w1 - w0) / .28)
    for i in range(m):
        W.beam("wood", v(w0 + (w1 - w0) * (i + .5) / m, y, z + out), v(w0 + (w1 - w0) * (i + .5) / m, y + 1., z + out), .055, tone(BOARD))


def shed(b, side, kind="board"):
    """Lean-to on a gable end."""
    x0, x1 = b["w"] / 2, b["w"] / 2 + 1.95; z0, z1 = -b["d"] / 2 + 1.2, b["d"] / 2 - 2.2; m = lambda x, y, z: v(side * x, y, z)
    shingles(m(x0, 2.95, z0 - .2), m(x0, 2.95, z1 + .2), m(x1 + .25, 2.05, z1 + .2), m(x1 + .25, 2.05, z0 - .2), ROOFS[kind]); n = max(2, round((z1 - z0) / 2.4))
    for i in range(n + 1):
        z = z0 + (z1 - z0) * i / n; W.beam("wood", m(x1, DEEP, z), m(x1, 2.1, z), .17, DARKWOOD); W.beam("wood", m(x0, 2.85, z), m(x1 + .15, 2.05, z), .13, DARKWOOD)
    W.beam("wood", m(x1, 2.05, z0), m(x1, 2.05, z1), .15, DARKWOOD)
    for i in range(int((z1 - z0) / .3)):
        z = z0 + .15 + i * .3
        if i % 7:
            W.beam("wood", m(x1 + .05, -1.2, z), m(x1 + .05, 1.5 + R.uniform(-.2, .3), z), .27, tone(BOARD, .6, 1.05), .04)
    for i in range(5):
        W.beam("wood", m(x0 + .2 + i * .4, -.6, z1), m(x0 + .2 + i * .4, 1.2 if i in (1, 2) else 2.4, z1), .3, tone(BOARD, .6, 1.05), .04)
    W.solid([m(x, y, z) for y in (DEEP, 2.2) for x, z in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)])


def piers(b, n=4):
    """Buttresses of the stores on the long front and back."""
    for k in (-1, 1):
        for i in range(n):
            x = -b["w"] / 2 + .5 + (b["w"] - 1.) * i / (n - 1)
            if k < 0 or i in (0, n - 1):
                castle.buttress(v(x, 0, k * b["d"] / 2), X, Z * k, .75, DEEP, ((.8, 1.5), (.45, 2.6)))


def spread(things, ds, w, taken):
    """Puts things where neither door, gate nor counter is in the way."""
    free = {1: [], 2: []}
    for row, blocks in ((1, sorted([t[:2] for t in taken] + [(ds - 1.35, ds + 1.35)])), (2, sorted([t[:2] for t in taken if t[2] == 2] + [(ds - 1.5, ds + 1.5)]))):
        s = .2
        for a, b in blocks + [(w - .2, w)]:
            if a - s > 1:
                free[row].append([s, a])
            s = max(s, b)
    out = []
    for i, name in enumerate(things):
        fn, wide, row = THINGS[name]
        for r in (row, 2):
            slots = sorted((g for g in free[r] if g[1] - g[0] >= wide), key=lambda g: (g[0] + g[1] > w) != (i % 2 == 1))
            if slots:
                g = slots[0]; outer = g[0] < .5; out.append((fn, (g[0] if outer else g[1] - wide) + wide / 2, r))
                if outer:
                    g[0] += wide + .1
                else:
                    g[1] -= wide + .1
                break
        else:
            print("  no room for", name)
    return out


def make(b, up="timber", roof="slate", ridge="side", lime=None, front="", yard="", wings=0, dorm=2, stacks=1, emblem=None, turrets=(), bay=0, balcony=False, lean=0, stores=False, big=None, **o):
    """House from one line of the table. front: g gate, s shop, b barred office window, - nothing, left and right of the door."""
    w, n = b["w"], int(b["floors"]); jet = o.get("jetty", .45) if up != "stone" and n > 1 else 0.; b["jet"] = jet; b["z"] = b["d"] / 2 + jet; lime = lime if isinstance(lime, tuple) else LIME[lime] if lime is not None else R.choice(LIME); taken = []
    if front and not stores:       # the shop or the office lies behind its own window, a cart gate leads into the hall
        rank = [{"s": 3, "b": 2, "g": 0}.get(k, 1) for k in front.ljust(2, "-")]; b["side"] = 0 if rank[0] == rank[1] else -1 if rank[0] > rank[1] else 1
    if bay and n > 1:
        b["bay"] = w * (.5 + .27 * bay)

    def fronts(f, ds):
        out = []
        for i, k in enumerate(front):
            room = (.75, ds - 1.2) if i == 0 else (ds + 1.2, f.l - .75); p = b["plan"]["p"] + w / 2
            if not stores and k in "gsb" and (p < ds) == (i == 0):     # the shop window belongs to one room
                room = (room[0], p - .4) if i == 0 else (p + .4, room[1])
            m = (room[0] + room[1]) / 2; g = min(room[1] - room[0], big or 3.2)
            if k == "g":
                out.append(gatehole(m, g, min(3.05, o.get("storey", STOREY) - .15), R.choice((0., .0, .9)))); taken.append((m - g / 2, m + g / 2, 2))
            elif k == "s":
                g = min(g, 2.9); out.append(((m - g / 2, m + g / 2, .95, 1.95, 2.3), lambda f, h: shop(f, h, R.choice(((.42, .12, .09), (.18, .24, .14), (.16, .2, .28), (.4, .3, .12)))))); taken.append((m - g / 2 - .2, m + g / 2 + .2, 1))
            elif k == "b":
                out.append(((m - 1.1, m + 1.1, .95, 1.95, 2.35), shop_bars))
        return out

    def extra(f, ds, eave):
        for t in turrets:
            turret(b, eave, *(t if isinstance(t, tuple) else (t,)))
        if bay and n > 1:
            oriel(b, w * (.5 + .27 * bay), STOREY + .55, lime)
        if balcony and n > 1:
            gallery(b, STOREY * (n - 1) + .3, -w / 2 + .5, w / 2 - .5)
        if lean:
            shed(b, lean, "board" if roof == "board" else roof)
        if stores:
            piers(b)
        for fn, s, row in spread(yard.split(), ds, w, taken):
            z = .75 if row == 1 else 3.; fn(f.at(s, b["slope"] * z * .2 * (row - 1), z))
    spots = [w * (.5 + .29 * k) - w / 2 for k in (-1, 1)]; wide = 4.4 if ridge == "side" else 0
    ws = {0: (), 1: ((spots[1], wide),), -1: ((spots[0], wide),), 2: ((spots[0], wide), (spots[1], wide)), 3: ((0., wide + .8),)}[wings] if ridge == "side" else ()
    long = w if ridge == "side" else b["d"]; ds = [(long * k, s) for k, s in ((-.3, 1), (.06, 1), (.3, 1), (-.12, -1), (.24, -1), (-.32, -1))]
    ds = [q for q in ds if not any(q[1] > 0 and abs(q[0] - x) < 3. for x, _ in ws)][:dorm]
    st = (((-.34, .08), (.33, -.14), (.05, .02))[:stacks]) if ridge == "side" else (((.2, -.12), (-.24, .1), (.24, .3))[:stacks])
    house(b, up=up, roof=roof, ridge=ridge, lime=lime, front=fronts if front else None, wings=ws, dormers=ds, stacks=st, emblem=emblem, extra=extra, **o)


def clay(**o): return dict(roof="clay", **o)
STORE = dict(up="stone", storey=3.7, stores=True, stacks=0, dorm=0, lit=.08, gables="wood", hooded=False)
NOBLE = dict(up="stone", roof="slate", hooded=False, lit=.45)

HOUSES = {
    # Smiths' end
    15: dict(STORE, roof="slate", front="gg", big=4.2, wings=3, yard="wagon crates", stacks=0),
    16: dict(ridge="front", lime=2, front="-b", emblem="flask", yard="ore bench", stacks=2, bay=-1),
    17: dict(STORE, roof="clay", front="g-", emblem="scales", yard="scale salt"),
    18: clay(lime=1, wings=1, front="-g", emblem="bell", yard="firewood handcart"),
    19: dict(lime=3, front="g-", emblem="hammer", yard="coal forge", stacks=2, lean=1),
    20: dict(ridge="front", lime=0, front="b-", emblem="star", yard="bench lantern", bay=1),
    21: dict(up="stone", front="-s", emblem="key", yard="grindstone strongbox", wings=-1),
    22: clay(lime=4, wings=2, yard="washing firewood bench", stacks=3, balcony=True),
    23: guard,
    24: clay(lime=1, wings=1, front="-g", emblem="wheel", yard="wagon barrels"),
    25: dict(up="stone", roof="board", storey=3.6, gables="wood", front="gg", big=2.9, wings=3, dorm=0, stacks=0, emblem="shoe", yard="hay trough rail", lit=.12, hooded=False),
    26: dict(lime=4, roof="board", yard="hay trough", lean=-1, emblem=None),
    27: dict(up="boards", lime=1, roof="clay", wings=-1, yard="washing firewood emptywagon", stacks=2),
    28: dict(up="stone", front="gs", emblem="hammer", yard="forge anvil shields", stacks=2, roof="dark", gables="wood"),
    29: dict(up="stone", front="b-", emblem="scales", yard="scale bench", turrets=(1,)),
    30: dict(lime=0, ridge="front", yard="bench tree", front="-b", emblem="book"),
    31: clay(lime=2, wings=2, front="b-", emblem="book", yard="bench lantern", stacks=2),
    32: dict(up="stone", front="g-", gables="wood", roof="board", emblem="pick", yard="stones carving tools", lean=1),
    33: dict(lime=3, wings=3, yard="slates planks", emblem=None, stacks=2),
    34: clay(lime=3, front="s-", emblem="pot", yard="kiln pots", dorm=3),
    35: dict(ridge="front", roof="clay", lime=1, front="s-", emblem="pot", yard="kettles coal"),
    36: dict(up="timber", lime=2, roof="slate", wings=1, yard="washing garden", stacks=3, balcony=True),
    37: dict(STORE, roof="board", front="-g", yard="salt handcart"),
    38: dict(STORE, roof="slate", front="g-", emblem="pick", yard="ore scale"),
    39: dict(up="boards", lime=4, roof="slate", yard="tubs tools washing", stacks=2, dorm=4),
    40: clay(lime=1, front="s-", emblem="hammer", yard="barrels bench board", wings=1, stacks=2, balcony=True, lit=.6),
    41: dict(lime=4, roof="dark", front="g-", yard="coal handcart", lean=1),
    42: dict(up="boards", lime=2, roof="board", yard="coal firewood cauldron", stacks=2),
    # Woodland yards
    45: dict(lime=0, wings=2, emblem="flask", yard="herbs garden", stacks=2, dorm=4),
    46: dict(up="stone", front="g-", big=3.6, emblem="axe", yard="board shields dummy barrels", turrets=(1, (-1, 2.2)), wings=3, stacks=2, lit=.6),
    47: dict(lime=1, roof="board", emblem="bow", yard="antlers targets", ridge="front"),
    48: dict(up="boards", lime=1, roof="board", yard="firewood sawhorse", lean=-1),
    49: clay(lime=0, front="-s", emblem="scissors", yard="cloaks bench"),
    50: dict(up="boards", lime=3, roof="slate", wings=1, yard="firewood washing garden", stacks=2),
    51: dict(STORE, roof="dark", front="g-", emblem="drop", yard="barrels cauldron", lean=1),
    52: dict(up="stone", roof="board", storey=3.6, gables="wood", front="gg", big=4., dorm=0, stacks=0, emblem="saw", yard="timber sawhorse", hooded=False, lit=.1),
    53: dict(lime=1, front="g-", emblem="barrel", yard="hoops barrelwagon", wings=-1, roof="clay"),
    54: dict(up="boards", lime=4, roof="board", yard="planks washing", stacks=2, dorm=4),
    55: dict(up="stone", gables="wood", roof="board", emblem="tree", yard="antlers bench tree", wings=3, front="b-"),
    56: dict(up="stone", front="-b", emblem="shield", yard="barrels board", turrets=((-1, 5.),), dorm=3),
    57: dict(up="timber", lime=(.52, .50, .62), roof="slate", front="s-", emblem="star", yard="flasks lantern", turrets=((1, 5.5, 1.5),), bay=-1, lit=.7),
    58: clay(lime=0, front="-s", emblem="drop", yard="panes crates", ridge="front"),
    59: dict(lime=2, front="s-", emblem="book", yard="books bench tree", bay=1, wings=0, lit=.55),
    60: dict(up="boards", lime=1, roof="dark", emblem="bone", yard="traps hides", front="g-"),
    61: dict(up="stone", roof="dark", gables="wood", yard="cauldron herbs bare", turrets=((-1, 3.4, 1.1),), lit=.5, wings=1),
    62: clay(lime=3, front="-s", emblem="needle", yard="dyed bench", wings=-1, stacks=2),
    63: dict(up="timber", lime=4, roof="board", yard="firewood tree washing", wings=2, stacks=2),
    64: dict(up="stone", gables="wood", roof="slate", emblem="bow", front="b-", yard="board rail", stacks=2),
    65: dict(up="timber", lime=0, roof="clay", emblem="drop", yard="tubs washing cauldron", stacks=2, lean=1),
    66: dict(STORE, roof="board", front="g-", yard="firewood timber tools"),
    67: dict(up="boards", lime=2, roof="slate", yard="hides firewood", wings=1, stacks=3, balcony=True),
    68: dict(lime=1, roof="board", emblem="bird", yard="net ropes", ridge="front"),
    69: dict(up="stone", roof="slate", emblem="shield", yard="bench firewood lantern", turrets=(1,), dorm=2),
    70: dict(up="stone", roof="clay", gables="wood", emblem="bell", yard="barrels rail", turrets=((-1, 4.6),)),
    # Under the vaults
    71: dict(up="stone", roof="clay", front="b-", emblem="hand", yard="shrine bench", wings=2, stacks=2, gables="wood", lit=.5),
    73: dict(up="stone", roof="slate", emblem="hand", yard="board bench", turrets=(-1, 1), front="-b"),
    74: clay(lime=3, front="s-", emblem="loaf", yard="bread sacks firewood", stacks=3, wings=1, lit=.5),
    76: dict(lime=0, front="-s", emblem="candle", yard="candles shrine", bay=-1, lit=.6),
    77: dict(up="timber", lime=1, roof="clay", front="g-", emblem="mug", yard="barrels bench board barrelwagon", wings=2, stacks=3, balcony=True, lit=.65),
    78: dict(up="stone", gables="wood", roof="slate", yard="tools garden", emblem="drop", wings=-1),
    79: dict(STORE, roof="clay", front="gg", big=3.4, yard="sacks wagon", wings=3),
    80: dict(STORE, roof="slate", front="-g", emblem="barrel", yard="barrels handcart"),
    81: dict(up="boards", lime=3, roof="clay", yard="handcart washing bench", stacks=2, dorm=4),
    82: dict(up="timber", lime=2, roof="board", front="g-", yard="handcart crates", lean=-1),
    83: dict(up="timber", lime=0, roof="clay", ridge="front", front="s-", emblem="pot", yard="cheese barrels"),
    84: dict(up="boards", lime=0, roof="slate", yard="net washing", balcony=True, wings=1, stacks=2),
    85: dict(up="stone", gables="wood", roof="dark", yard="coffins tools bare", emblem="bone", lit=.2),
    87: dict(up="stone", gables="wood", roof="slate", front="g-", emblem="hammer", yard="graves carving"),
    88: dict(up="stone", roof="slate", wings=2, stacks=3, yard="shrine washing garden tree", emblem="bird", gables="wood", dorm=4),
    89: clay(lime=4, front="-b", emblem="scissors", yard="dyed bench", stacks=2),
    90: dict(up="timber", lime=(.46, .43, .40), roof="dark", front="s-", emblem="needle", yard="crates strongbox barrels", lit=.2, lean=1, jetty=.7),
    91: dict(up="stone", roof="slate", storey=3.5, gables="wood", emblem="drop", yard="firewood tubs", stacks=3, wings=3, lit=.4),
    92: dict(up="boards", lime=4, roof="board", yard="washing firewood bare", stacks=2, dorm=3, lean=1),
    93: dict(up="boards", lime=1, roof="slate", yard="handcart firewood washing", ridge="front", stacks=2),
    94: dict(up="timber", lime=3, roof="board", emblem="wheel", yard="ropes ropewalk"),
    95: dict(up="boards", lime=2, roof="clay", yard="washing tubs bench", balcony=True, stacks=2),
    96: clay(lime=1, front="s-", emblem="loaf", yard="bread bench", stacks=2, wings=-1, lit=.55),
    97: dict(up="timber", lime=2, roof="slate", wings=2, yard="firewood garden washing", stacks=3),
    98: dict(up="timber", ridge="front", roof="slate", lime=2, front="-b", emblem="key", yard="ropes bench strongbox", stacks=2, dorm=3, ivy=-1),
    # Venets
    3: dict(NOBLE, turrets=((-1, 4.5, 1.4), (1, 4.5, 1.4)), wings=3, emblem="scales", yard="board bench lantern", front="-b", stacks=2),
    4: dict(NOBLE, turrets=((1, 5., 1.5),), bay=-1, emblem="fish", yard="carving lantern", stacks=3),
    5: dict(NOBLE, up="timber", lime=0, wings=2, yard="herbs bench garden", stacks=3, emblem="candle"),
    6: dict(NOBLE, front="bb", emblem="book", yard="lantern strongbox", turrets=((-1, 3.4),), lit=.25),
    7: dict(NOBLE, wings=2, bay=1, emblem="shield", yard="tree lantern", stacks=2),
    8: dict(NOBLE, yard="shrine garden", stacks=2, emblem="hand", ivy=-1),
    9: dict(NOBLE, storey=3.8, front="bb", emblem="scales", yard="strongbox lantern", stacks=1, dorm=0, turrets=(1,), wings=0),
    10: dict(NOBLE, turrets=((-1, 5., 1.5),), bay=1, front="-b", emblem="star", yard="lantern bench carving", stacks=3, roof="dark"),
    11: dict(NOBLE, front="g-", emblem="shield", yard="shields dummy rail", turrets=((1, 4.8, 1.4),), stacks=2),
    12: dict(NOBLE, wings=3, bay=-1, emblem="bird", yard="garden tree", stacks=3, roof="clay"),
    13: dict(NOBLE, storey=4., front="b-", emblem="candle", yard="shrine lantern", dorm=0, stacks=0),
    14: dict(NOBLE, up="timber", lime=2, emblem="candle", yard="candles tree", ridge="front", stacks=2),
    # Lower harbour
    99: dict(up="stone", gables="wood", roof="slate", emblem="star", yard="oars bench anchor", turrets=((-1, 4.),), stacks=2),
    100: dict(up="stone", front="bb", emblem="anchor", yard="board scale crates", wings=2, stacks=2, turrets=(1,)),
    101: dict(STORE, roof="board", front="gg", big=4., yard="timber planks", stacks=0),
    102: dict(STORE, roof="dark", front="g-", emblem="drop", yard="barrels cauldron barrelwagon"),
    103: dict(up="boards", lime=1, roof="board", front="g-", emblem="axe", yard="sawhorse timber", lean=1),
    104: dict(STORE, roof="slate", front="-g", emblem="anchor", yard="ropes net"),
    105: dict(up="timber", lime=0, roof="clay", front="g-", emblem="needle", yard="sails washing", wings=1),
    106: dict(STORE, roof="clay", front="g-", emblem="scales", yard="scale salt ore"),
    107: dict(STORE, roof="board", front="gg", big=4., wings=3, yard="salt wagon"),
    108: dict(up="boards", lime=4, roof="slate", yard="washing barrels bench", stacks=3, dorm=4),
    109: dict(up="boards", lime=3, roof="clay", yard="handcart washing", wings=2, stacks=2),
    110: dict(up="boards", lime=2, roof="board", ground="wood", storey=3.6, front="g-", big=4.4, emblem="axe", yard="boat planks", stacks=0, dorm=0, hooded=False),
    111: dict(up="boards", lime=1, roof="dark", emblem="drop", yard="cauldron boat ropes", lean=-1),
    112: dict(up="stone", gables="wood", roof="clay", storey=3.8, front="gg", big=4.4, emblem="fish", yard="fishrack barrels", stacks=0, wings=3, hooded=False),
    113: dict(up="boards", ground="wood", lime=4, roof="dark", storey=3.4, emblem="fish", yard="fishrack firewood", stacks=3, dorm=0),
    114: dict(up="boards", lime=0, roof="slate", yard="net boat", balcony=True, stacks=3),
    115: dict(up="timber", lime=3, roof="clay", front="s-", emblem="pot", yard="barrels bench board", stacks=2, wings=-1, lit=.6),
    116: dict(up="boards", lime=2, roof="slate", front="-s", emblem="fish", yard="net oars", ridge="front"),
    117: dict(up="boards", lime=1, roof="board", front="g-", yard="oars boat", wings=1),
    118: dict(up="stone", gables="wood", roof="slate", front="g-", emblem="wheel", yard="ropes barrels tools", stacks=2, turrets=((1, 3.),)),
    119: dict(up="stone", gables="wood", roof="clay", wings=2, emblem="bed", yard="shrine washing bench", stacks=3, ivy=1),
    122: dict(up="timber", lime=4, roof="board", front="s-", emblem="anchor", yard="barrels bench board", stacks=2, balcony=True, lit=.7),
    123: dict(up="boards", lime=1, roof="dark", yard="net", lean=1),
    124: dict(STORE, roof="board", front="g-", yard="barrels"),
    125: dict(up="boards", lime=3, roof="slate", ridge="front", yard="ropes"),
    126: dict(up="timber", lime=2, roof="slate", emblem="bed", yard="bench lantern", stacks=2, dorm=3, lit=.6),
    127: dict(up="stone", gables="wood", roof="dark", front="g-", emblem="anchor", yard="anvil coal", stacks=2),
    128: dict(up="boards", lime=0, roof="board", front="g-", emblem="barrel", yard="hoops"),
    129: dict(up="boards", ground="wood", lime=4, roof="dark", storey=3.4, yard="cauldron barrels", stacks=3, dorm=0, emblem="drop"),
    130: dict(up="boards", lime=2, roof="clay", yard="oars", balcony=True),
    131: dict(up="timber", lime=3, roof="slate", ridge="front", front="s-", emblem="star", yard="crates", lit=.6, jetty=.65),
    132: dict(STORE, roof="dark", front="-g", yard="coal"),
    133: dict(up="boards", lime=3, roof="board", yard="fishrack", wings=1),
    134: dict(STORE, up="boards", ground="wood", roof="board", front="g-", yard="net ropes"),
    135: dict(up="timber", lime=0, roof="clay", yard="tubs washing", stacks=2),
    136: dict(up="boards", lime=1, roof="board", ridge="front", yard="crates", lean=-1),
    137: dict(up="boards", lime=4, roof="dark", yard="traps", emblem="fish"),
    138: dict(up="stone", gables="wood", roof="board", emblem="bone", yard="hides", wings=-1),
    139: dict(STORE, roof="slate", front="g-", yard="hay"),
    140: dict(up="timber", lime=1, roof="board", emblem="wheel", yard="ropes washing"),
    141: dict(up="boards", lime=2, roof="slate", ridge="front", front="s-", emblem="shoe", yard="cloaks", lit=.5),
    142: dict(up="boards", lime=0, roof="clay", yard="bench washing", dorm=3, stacks=2),
    143: dict(up="boards", lime=1, roof="board", ground="wood", storey=3.6, front="g-", big=4., yard="boat oars", stacks=0, dorm=0, hooded=False),
}

def ground(x, y):
    """Height of the hill, as in valroche_map.gd."""
    return 3. if y >= 1132 else 38 - 14 * min(1, max(0, (math.hypot((x - 750) / 1.14, y - 565) - 100) / 430))


def plan():
    """Numbers of the plan turned into metres: w along the front, d deep, door from the middle of the front."""
    data = json.loads((ROOT / "data/valroche.json").read_text("utf8")); k = data["scale"]; out = {}
    for b in data["buildings"]:
        if not b["floors"]:
            continue
        p = [np.array(q) * k for q in b["polygon"]][:4]; e = np.array(b["entry"]) * k; c = sum(p) / 4
        i = min((0, 2), key=lambda i: np.linalg.norm((p[i] + p[i + 1]) / 2 - e)); a = (p[i] + p[i + 1]) / 2; n = (a - c) / np.linalg.norm(a - c)
        right = np.array([n[1], -n[0]])     # x of the model on the plan when +Z looks along n
        w = np.linalg.norm(p[1] - p[0]); g = lambda m: ground(*((a + n * m) / k)); out[b["id"]] = dict(b, slope=(g(3.) - g(0.)) / 3., w=w, d=np.linalg.norm(p[2] - p[1]), door=float(np.clip(np.dot(e - a, right), -w / 2 + 1.2, w / 2 - 1.2)))
    return out


def outdoors(b, *chunks):
    """Solid boxes for the things in the yard and for what sticks out of the house. The way to the door stays free."""
    w, d, slope = b["w"], b["d"], b["slope"]; ground = lambda z: slope * (z - d / 2) if z > d / 2 else 0.; door = lambda x, z: abs(x - b["door"]) < .8 and d / 2 - 1 < z < d / 2 + 3
    for chunk in chunks:
        W.col.pop(chunk, None); boxed(chunk, "box", ground=ground, skip=door)
    boxed("house", "box", ground=ground, skip=lambda x, z: door(x, z) or abs(x) < w / 2 + .2 and abs(z) < d / 2 + .2 or not (abs(x) < w / 2 + 2 and abs(z) < d / 2 + 2))


if __name__ == "__main__":
    known = plan(); asked = [int(k) for k in sys.argv[1:] if k.isdigit()] or list(HOUSES)
    import city_rooms
    for number in asked:
        if number not in HOUSES:
            continue
        fresh(number * 7 + 1); SMOKE.clear(); look = HOUSES[number]; look(known[number]) if callable(look) else make(known[number], **look)
        outdoors(known[number], "yard"); export(f"house_{number:03d}", folder="assets/castle/city", marks={f"smoke_{i}": p for i, p in enumerate(SMOKE)})
    city_rooms.save(ROOMS)
