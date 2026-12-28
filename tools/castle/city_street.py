"""What people leave in the streets of Valroche: carts, stacks, fences, signs, graves, harbour gear, mud and weeds.

blender --background --python tools/castle/city_street.py [-- stall_a boat ...]   (or python with the bpy module)
writes assets/castle/city/street_<name>.glb. Origin in the middle of the base, long side along X, face to +Z.
scripts/world/valroche_streets.gd repeats them hundreds of times, so they stay light and carry no collision.
"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from city_houses import PALE, THINGS, X, Z, table, v  # noqa: E402
from kit import BOARD, DARKWOOD, R, UP, W, bucket, castle, export, fresh, tone, unit, wheel  # noqa: E402
from props import flame, lathe  # noqa: E402

O = v(0, 0, 0)
IRONY = (1.1, 1., .92)
SAIL = (.48, .45, .38)
EARTH = (1.0, 1.06, 1.06)
WEED = castle.OLIVE + [(.24, .28, .09), (.30, .24, .10)]
FALLEN = [(.42, .20, .05), (.34, .17, .06), (.54, .24, .04), (.26, .16, .07)]


def billet(a, b, r, mat="bark", n=6, col=(.9, .85, .8), ends=(.62, .5, .36)):
    """Round wood for stacks: one length, flat pale ends."""
    d = unit(b - a); s = unit(np.cross(d, UP if abs(d[1]) < .9 else X)); t = np.cross(d, s); g0 = R.random() * 2; u = R.random() * 4; l = np.linalg.norm(b - a); c = tone(col, .65, 1.05)
    p = lambda c0, i: c0 + (s * math.cos(g0 + 2 * math.pi * i / n) + t * math.sin(g0 + 2 * math.pi * i / n)) * r
    for i in range(n):
        q = [p(a, i), p(a, i + 1), p(b, i + 1), p(b, i)]; W.quad(mat, q, [(i * .2, u), (i * .2 + .2, u), (i * .2 + .2, u + l), (i * .2, u + l)], c, sum(q) / 4 - (a + b) / 2)
    for c0, e in ((a, -d), (b, d)):
        W.quad("wood", [p(c0, i) for i in range(n)], [(math.cos(i) * r * 3, math.sin(i) * r) for i in range(n)], tone(ends, .7, 1.1), e)


def strawbits(c, n, spread, flat=True):
    for _ in range(n):
        q = c + v(R.gauss(0, spread), .02 + R.random() * .03, R.gauss(0, spread * .7)); g = R.random() * 6.3; d = v(math.cos(g), 0 if flat else R.uniform(-.3, .3), math.sin(g)) * R.uniform(.12, .22); s = v(-math.sin(g), 0, math.cos(g)) * .016
        W.quad("thatch", [q - s, q + s, q + s + d, q - s + d], [(0, 0), (.05, 0), (.05, .4), (0, .4)], tone((.62, .56, .42), .6, 1.1), UP)


def heap(c, r, h, mat, col, rings=4, n=11, rough=.14, squash=.8):
    """Soft mound sunk into the ground."""
    pts, uv, cols = [], [], []
    shape = [R.uniform(1 - rough, 1 + rough) for _ in range(n)]
    for i in range(rings + 1):
        f = i / rings; row = []
        for j in range(n + 1):
            g = 2 * math.pi * j / n; k = r * f * shape[j % n]; row.append(c + v(math.cos(g) * k, h * (1 - f ** 1.7) * (1 + (R.uniform(-rough, rough) if 0 < i and j < n else 0)) - (.14 if i == rings else 0), math.sin(g) * k * squash))
        row[-1] = row[0]; pts.append(row); uv.append([(p[0] + p[1] * .4, p[2] + p[1] * .5) for p in row]); cols.append([tone(col, .75, 1.1) for _ in row])
    W.grid(mat, pts, uv, cols)


def rug(a, b, c, d, sag, col, n=8, rag=.1):
    W.cloth(a, b, c, d, sag, col, rag, n); W.cloth(b - UP * .02, a - UP * .02, d - UP * .02, c - UP * .02, sag, tuple(k * .55 for k in col), 0, 3)


def basket(o, r=.26, h=.32, fill=None):
    lathe("thatch", o, [(0, r * .75), (h * .55, r), (h, r * .92), (h * .86, r * .7)], tone((.36, .335, .28)), 8)
    n = 8; W.quad("dark" if fill is None else fill[0], [o + v(math.cos(2 * math.pi * i / n) * r * .72, h * .84, math.sin(2 * math.pi * i / n) * r * .72) for i in range(n)], [(0, 0)] * n, (1, 1, 1) if fill is None else fill[1], UP)
    if fill and fill[0] == "scales":
        for i in range(5):
            g = R.random() * 6; q = o + v(R.uniform(-.1, .1), h * .9, R.uniform(-.1, .1)); d = v(math.cos(g), R.uniform(0, .25), math.sin(g)) * r; W.beam("scales", q - d, q + d, .07, tone((.95, .97, .95)), .035)


def coil(o, r=.36, turns=3, n=9):
    for i in range(turns):
        k = r * R.uniform(.9, 1.06); lathe("cloth", o + v(R.uniform(-.03, .03), i * .075, R.uniform(-.03, .03)), [(0, k * .92), (.04, k), (.08, k * .92)] + ([(.08, k * .5), (.0, k * .45)] if i == turns - 1 else []), tone((.6, .5, .35)), n)


# --- wood, trade, stables ----------------------------------------------------
def barrels():
    for x, z in ((-.62, 0), (.2, -.12)):
        W.barrel(v(x, -.03, z), 1.02, .39)
    W.barrel(v(.95, 0, .15), .85, .32, .35)
    W.quad("wood", [v(-.62 + math.cos(g) * .3, 1.0, math.sin(g) * .3) for g in np.linspace(0, 6.28, 8)[:-1]], [(math.cos(g), math.sin(g)) for g in np.linspace(0, 6.28, 8)[:-1]], (.5, .4, .3), UP)


def cask():
    W.barrel(v(0, -.03, 0), .98, .38); W.barrel(v(.78, -.03, .2), .7, .3); W.quad("plain", [v(math.cos(g) * .31, .93, math.sin(g) * .31) for g in np.linspace(0, 6.28, 8)[:-1]], [(0, 0)] * 7, (.10, .12, .13), UP)


def crate(p, s, yaw):
    """Six faces of boards and a frame, a quarter of W.crate."""
    c = tone((.44, .36, .28)); W.cbox("wood", p, (s * .94, s * .96, s * .94), yaw, c); t = v(math.cos(yaw), 0, -math.sin(yaw)) * s / 2; n = v(math.sin(yaw), 0, math.cos(yaw)) * s / 2; e = tuple(k * .72 for k in c)
    for a, b in ((t, n), (n, t)):
        for i in (-1, 1):
            for y in (.08, .92):
                W.beam("wood", p + a * i - b + UP * s * y, p + a * i + b + UP * s * y, .045, e, s * .14)
    for i in (-1, 1):
        for j in (-1, 1):
            W.beam("wood", p + t * i + n * j, p + t * i + n * j + UP * s, s * .11, e)


def crates():
    crate(v(-.62, -.04, 0), .85, .1); crate(v(.42, -.04, .05), .75, -.16); crate(v(-.45, .81, -.02), .6, .42); basket(v(1.05, 0, .3))


def covered():
    """Goods under canvas, tied down with rope."""
    c = tone(SAIL); hs = lambda x: .95 + .28 * math.sin(x * 1.9 + 1); pts, uv, cols = [], [], []; n, m = 9, 8
    prof = ((-.92, -.06), (-.74, .45), (-.6, .92), (-.3, 1.08), (0, 1.12), (.3, 1.06), (.62, .9), (.78, .42), (.95, -.06))
    for i in range(n + 1):
        x = -1.25 + 2.5 * i / n; end = i in (0, n); row = [v(x * (1.06 if end else 1), y * hs(x) * (.72 if end else 1) + R.uniform(-.04, .04) * (y > 0), z * (1.03 if y < 0 else 1) + R.uniform(-.05, .05)) for z, y in prof]; pts.append(row); uv.append([(x * .6, j * .22) for j in range(m + 1)]); cols.append([tone(c, .8, 1.1) for _ in row])
    W.grid("cloth", pts, uv, cols)
    for i, o in ((0, -X), (n, X)):
        W.quad("cloth", pts[i], [(p[2] * .6, p[1] * .6) for p in pts[i]], tuple(k * .8 for k in c), o)
    for i in (2, 6):
        for a, b in zip(pts[i], pts[i][1:]):
            W.beam("cloth", a + UP * .02, b + UP * .02, .035, (.42, .34, .22))
    crate(v(1.55, -.04, .3), .55, .5); W.barrel(v(-1.6, -.03, .2), .8, .31)


def firewood():
    """Split wood between stakes under a board lid."""
    for j in range(6):
        for i in range(11 - j % 2):
            x = -1.15 + i * .23 + (j % 2) * .115; y = .1 + j * .19; k = R.uniform(-.05, .05); billet(v(x, y, -.3 + k), v(x, y, .3 + k), R.uniform(.095, .118), n=5)
    for x in (-1.32, 1.32):
        for z in (-.22, .22):
            W.beam("wood", v(x, -.3, z), v(x * 1.03, 1.45, z), .08, DARKWOOD)
    for i in range(4):
        W.box("wood", v(-1.5, 1.3 + i * -.045 + .12, -.45 + i * .23), v(3., R.uniform(-.05, .05), 0), v(0, -.05, .25), UP * .03, tone(BOARD, .6, 1.))
    for i in range(4):
        q = v(1.7 + R.uniform(-.1, .2), .08, R.uniform(-.2, .4)); d = v(R.uniform(-.3, .3), .02, R.uniform(-.2, .2)); billet(q - d, q + d, .09, n=5)


def chopping():
    """Block with an axe, split wood around."""
    billet(v(0, -.2, 0), v(0, .5, 0), .3, n=9); W.beam("haft", v(-.42, .95, .1), v(.05, .56, 0), .045, BOARD); W.cbox("iron", v(.05, .46, 0), (.2, .14, .05), .2, IRONY)
    for i in range(12):
        g = R.random() * 6.3; r = R.uniform(.5, 1.25); q = v(math.cos(g) * r, .07 + (i % 4 == 0) * .1, math.sin(g) * r); a = R.random() * 6; d = v(math.cos(a), .05, math.sin(a)) * .24; billet(q - d, q + d, .085, n=4, col=(1., .85, .65))
    for i in range(24):
        q = v(R.gauss(0, .6), .025, R.gauss(0, .5)); a = R.random() * 6; s = v(math.cos(a), 0, math.sin(a)) * .05; W.quad("wood", [q - s, q + v(s[2], 0, -s[0]) * .5, q + s, q - v(s[2], 0, -s[0]) * .5], [(0, 0), (.1, 0), (.1, .1), (0, .1)], tone((.85, .66, .46)), UP)


def timber():
    for j in range(3):
        for i in range(5 - j):
            q = v(0, .16 + j * .27, (i - (4 - j) / 2) * .34); k = R.uniform(-.15, .15); billet(q - X * (1.75 + k), q + X * (1.75 - k), .16, n=7)
    for x in (-1.1, 1.1):
        for z in (-.95, .95):
            W.beam("wood", v(x, -.3, z), v(x, .75, z * 1.02), .1, DARKWOOD)


def lean():
    """Ladder, wheel, boards and a shovel leaning on a wall behind (-Z)."""
    d = lambda x, y, z=.0: v(x, y, .38 - y * .24 + z)
    for x in (-1.2, -.78):
        W.beam("wood", d(x, -.05), d(x * 1., 2.7), .07, DARKWOOD)
    for i in range(7):
        W.beam("wood", d(-1.2, .3 + i * .35), d(-.78, .3 + i * .35), .045, BOARD)
    c = v(.05, .5, .22); ax = unit(v(.08, .35, 1)); u = unit(np.cross(ax, UP)); t = np.cross(u, ax); q = [c + (u * math.cos(2 * math.pi * i / 10) + t * math.sin(2 * math.pi * i / 10)) * .5 for i in range(10)]
    for i in range(10):
        W.beam("wood", q[i], q[(i + 1) % 10], .07, tone(BOARD), .09)
        if i < 5 and i != 2:
            W.beam("wood", q[i], q[i + 5], .045, DARKWOOD)
    W.beam("wood", c - ax * .09, c + ax * .09, .15, DARKWOOD)
    for i in range(4):
        W.beam("wood", d(.85 + i * .2, -.05), d(.8 + i * .22, R.uniform(1.6, 2.3)), .18, tone(BOARD, .6, 1.), .035)
    W.beam("haft", d(.55, .25, .12), d(.6, 1.5, .02), .04, BOARD); W.beam("iron", d(.55, 0, .14), d(.55, .32, .12), .2, IRONY, .025)


def cart():
    """Two-wheeled handcart rested on its shafts, a few sacks and a basket aboard."""
    f = lambda x, y, z: v(x, y + x * .1, z)
    for i in range(4):
        W.beam("wood", f(-.85, .6, (i - 1.5) * .25), f(.85, .6, (i - 1.5) * .25), .23, tone(BOARD), .04)
    for z in (-.52, .52):
        W.beam("wood", v(-1.95, .06, z * .8), f(.9, .56, z), .07, DARKWOOD); W.beam("wood", f(-.85, .84, z), f(.85, .84, z), .04, tone(BOARD), .28); wheel(v(.12, .5, z * 1.24), Z, .5)
    W.beam("wood", v(.12, .5, -.7), v(.12, .5, .7), .09, DARKWOOD); W.beam("wood", f(.85, .84, -.52), f(.85, .84, .52), .04, tone(BOARD), .28)
    for i, (x, z) in enumerate(((.45, -.2), (.4, .22), (-.1, 0))):
        heap(f(x, .62, z), .33, .4, "cloth", tone((.46, .40, .30)), 3, 7, .1, .85)
    basket(f(-.55, .62, .1), .22, .28, ("clod", (1.2, 1., .6)))


def wagon():
    """Hay wagon down on one side, the lost wheel lies by it."""
    k = .17; f = lambda x, y, z: v(x + (0), y + z * k + .06 * x, z)
    for i in range(5):
        W.beam("wood", f(-1.6, .78, (i - 2) * .26), f(1.6, .78, (i - 2) * .26), .25, tone(BOARD), .05)
    for s in (-1, 1):
        for y, z in ((1.02, .74), (1.36, .86)):
            W.beam("wood", f(-1.75, y, z * s), f(1.75, y, z * s), .07, tone(BOARD))
        for i in range(6):
            W.beam("wood", f((i - 2.5) * .62, .78, .64 * s), f((i - 2.5) * .62, 1.46, .89 * s), .05, DARKWOOD)
        W.beam("wood", f(1.4, .5, .3 * s), v(3.1, .1, .33 * s), .07, DARKWOOD)
    for x, r in ((-1.05, .54), (1.05, .46)):
        W.beam("wood", f(x, r + .04, -.95), f(x, r + .04, .95), .1, DARKWOOD); W.beam("wood", f(x, r, 0), f(x, .8, 0), .18, DARKWOOD); wheel(f(x, r + .14, .95), Z, r)
    wheel(f(1.05, .5, -.92), Z, .46); wheel(v(-1.35, .12, -1.6), unit(v(.12, 1, .1)), .54); W.cbox("trim", v(-1.05, -.05, -.85), (.4, .38, .36), .4, PALE)
    heap(f(0, 1.0, 0), 1.65, 1.05, "thatch", (.56, .52, .39), 5, 13, .12, .5)
    strawbits(v(.2, 0, -.9), 45, .8); W.beam("haft", v(-1.9, 0, .9), f(-1.5, 1.5, .85), .04, BOARD)


def hayrick():
    lathe("thatch", v(0, -.1, 0), [(0, 1.15), (.5, 1.3), (1.1, 1.2), (1.7, .75), (2.2, .2), (2.35, .05)], (.54, .50, .38), 11); W.beam("wood", v(0, 2., 0), v(.05, 2.9, 0), .08, DARKWOOD); strawbits(O, 70, .95)
    for i in range(8):
        g = i * .785; W.beam("cloth", v(math.cos(g) * .8, 1.62, math.sin(g) * .8), v(math.cos(g + .785) * .8, 1.62, math.sin(g + .785) * .8), .04, (.45, .36, .22))
    W.beam("haft", v(1.35, .0, .7), v(.75, 1.45, .3), .04, BOARD)


def dung():
    heap(O, 1.35, .8, "clod", (.8, .74, .6), 5, 13, .2); strawbits(UP * .06, 30, .8)
    for _ in range(46):
        g, r = R.random() * 6.3, R.uniform(.1, 1.15); q = v(math.cos(g) * r, .84 * (1 - (r / 1.35) ** 1.7) + .02, math.sin(g) * r * .8); d = v(R.gauss(0, 1), R.uniform(-.2, .3), R.gauss(0, 1)) * .14; W.quad("thatch", [q - d, q + v(.02, 0, .02), q + d, q - v(.02, -.01, .02)], [(0, 0), (.1, 0), (.1, .3), (0, .3)], tone((.56, .5, .36), .5, 1.1), UP)
    W.beam("haft", v(.3, .5, .25), v(.75, 1.75, .5), .04, BOARD)
    for i in (-1, 0, 1):
        W.beam("iron", v(.3 + i * .07, .55, .25 - i * .05), v(.22 + i * .07, .28, .2 - i * .05), .025, IRONY)


def rail():
    """Hitching rail with a trough and a bucket."""
    for s in (-1.4, 1.4):
        W.beam("wood", v(s, -.4, -.35), v(s, 1.12, -.35), .14, DARKWOOD)
    W.beam("wood", v(-1.7, .98, -.35), v(1.7, 1.02, -.35), .11, BOARD); W.beam("cloth", v(-.5, 1.06, -.35), v(-.45, .35, -.28), .03, (.5, .42, .28))
    for z in (.02, .56):
        W.beam("wood", v(-1., .38, z), v(1., .38, z), .07, tone(BOARD), .42)
    for x in (-.98, .98):
        W.cbox("wood", v(x, -.2, .29), (.1, .8, .66), 0, BOARD)
    W.quad("plain", [v(-.95, .5, .04), v(.95, .5, .04), v(.95, .5, .54), v(-.95, .5, .54)], [(0, 0)] * 4, (.13, .15, .16), UP); bucket(v(1.45, 0, .35)); strawbits(v(0, 0, .5), 40, .7)


def washing():
    a, b = v(-1.9, 0, 0), v(1.9, 0, 0)
    for p in (a, b):
        W.beam("wood", p - UP * .4, p + v(R.uniform(-.08, .08), 2.15, 0), .1, DARKWOOD); W.beam("wood", p + v(0, 1.98, -.3), p + v(0, 1.98, .3), .07, DARKWOOD)
    for z, cols in ((-.24, ((.60, .56, .47), (.30, .24, .20), (.52, .48, .42))), (.24, ((.25, .27, .29), (.58, .53, .44), (.36, .2, .15), (.5, .47, .4)))):
        line = lambda t: a + (b - a) * t + v(0, 1.98 - .9 * t * (1 - t), z)
        for i in range(6):
            W.beam("cloth", line(i / 6), line((i + 1) / 6), .022, (.5, .45, .34))
        t = .07
        for c in cols:
            k = R.uniform(.17, .22); h = R.uniform(.7, 1.2); q = [line(t), line(t + k), line(t + k) - UP * h, line(t) - UP * h]; W.cloth(*q, .04, c, .1, 5); W.quad("cloth", [p - Z * .02 for p in q], [(0, 0), (.5, 0), (.5, .8), (0, .8)], tuple(j * .7 for j in c), -Z); t += k + .03
    basket(v(.4, 0, .75), .3, .3, ("cloth", (.55, .5, .42)))


def bench():
    for x in (-.75, .75):
        W.cbox("trim", v(x, -.2, 0), (.26, .62, .4), R.uniform(-.1, .1), PALE)
    W.beam("wood", v(-1.1, .45, 0), v(1.1, .46, 0), .42, (.45, .37, .29), .08)


# --- borders -----------------------------------------------------------------
def wattle():
    """Woven hurdle, 2.6 m."""
    x = lambda i: -1.3 + 2.6 * i / 6
    for i in range(7):
        W.beam("bark", v(x(i), -.35, 0), v(x(i) + R.uniform(-.04, .04), R.uniform(1.0, 1.25), R.uniform(-.03, .03)), .07, (.7, .6, .5))
    for j in range(8):
        y = .06 + j * .125; c = tone((.62, .5, .37), .55, 1.05)
        for i in range(6):
            z = .055 * (1 if (i + j) % 2 else -1); p, q = v(x(i) - .02, y + R.uniform(-.02, .02), -z), v(x(i + 1) + .02, y + R.uniform(-.02, .02), z)
            for s in (-1, 1):
                k = [p + Z * .02 * s, q + Z * .02 * s, q + Z * .02 * s + UP * .115, p + Z * .02 * s + UP * .115]; W.quad("bark", k, [(j, 0), (j, .45), (j + .12, .45), (j + .12, 0)], c, Z * s)


def palings():
    """Rough board fence, 2.6 m, some boards gone."""
    for y in (.35, .92):
        W.beam("wood", v(-1.32, y, -.05), v(1.32, y + R.uniform(-.04, .04), -.05), .07, DARKWOOD, .1)
    for x in (-1.25, 1.25):
        W.beam("wood", v(x, -.45, -.12), v(x, 1.3, -.12), .14, DARKWOOD)
    for i in range(12):
        if i in (4, 9):
            continue
        x = -1.2 + i * .218; h = R.uniform(1.15, 1.45); l = R.uniform(-.05, .05) if i != 8 else .22; W.box("wood", v(x - .09, -.08, 0), X * .18, Z * .035, v(l, h, 0), tone(BOARD, .5, .95))


def drystone(broken=False):
    """Dry-stone wall, 2.6 m."""
    top = lambda x: 5 if not broken else max(0, 4.6 - max(0, x + .5) * 3.2) + (1.3 if x > 1.05 else 0)
    for row in range(5):
        x = -1.3
        while x < 1.28:
            l = min(R.uniform(.26, .5), 1.32 - x)
            if row < top(x + l / 2) and l > .08:
                W.cbox("rock" if R.random() < .25 else "trim", v(x + l / 2, -.12 + row * .205, R.uniform(-.03, .03)), (l * .97, .2 + R.uniform(-.02, .03), .5 - row * .035 + R.uniform(-.05, .05)), R.uniform(-.06, .06), tone((.98, .97, .9), .68, 1.1), R.uniform(-.05, .05))
            x += l
    if not broken:
        for i in range(8):
            W.cbox("trim", v(-1.14 + i * .325, .9, R.uniform(-.03, .03)), (.2, .24, .42), R.uniform(-.1, .1), tone((.95, .95, .86), .7, 1.1), R.uniform(-.3, .3))
    else:
        for _ in range(16):
            W.cbox("trim", v(R.uniform(-.1, 1.4), -.05, R.gauss(0, .5)), (R.uniform(.16, .4), R.uniform(.12, .24), R.uniform(.16, .3)), R.random() * 3, tone((.98, .97, .9), .7, 1.1), R.uniform(-.3, .3))
    grass(10, 1.3, .38, (.25, .42))


# --- signs, faith, justice ---------------------------------------------------
def sign():
    W.beam("wood", v(0, -.5, 0), v(.06, 3.05, 0), .17, DARKWOOD); W.cbox("trim", v(0, -.15, 0), (.5, .3, .46), .3, PALE); W.cbox("trim", v(.4, -.08, .12), (.3, .24, .28), 1, PALE)
    for y, g, l in ((2.7, .35, 1.15), (2.35, 2.75, .95), (2.0, -1.2, 1.05)):
        d = v(math.cos(g), R.uniform(-.06, .06), -math.sin(g)); n = unit(np.cross(d, UP)); a = v(.05, y, 0) - d * .22 + n * .1; c = tone(BOARD, .8, 1.15); u = np.cross(n, d)
        pts = [a - u * .13, a + d * l - u * .13, a + d * (l + .2), a + d * l + u * .13, a + u * .13]
        for s in (-1, 1):
            W.quad("wood", [p + n * .025 * s for p in pts], [(0, 0), (l, 0), (l + .2, .13), (l, .26), (0, .26)], c, n * s)
            for k in range(4):
                q = a + d * (.32 + k * .19) + n * .03 * s; W.beam("dark", q - u * .05, q + u * .05 + d * .05, .03, (1.5, 1.3, 1.), .006)
        for p, q in zip(pts, pts[1:] + pts[:1]):
            W.quad("wood", [p - n * .025, q - n * .025, q + n * .025, p + n * .025], [(0, 0), (.4, 0), (.4, .05), (0, .05)], tuple(k * .7 for k in c), (p + q) / 2 - sum(pts) / 5)


def notices():
    """Notice board under a small roof."""
    for x in (-1., 1.):
        W.beam("wood", v(x, -.5, 0), v(x, 2.45, 0), .14, DARKWOOD)
    for i in range(5):
        W.beam("wood", v(-.98, .95 + i * .25, 0), v(.98, .95 + i * .25, 0), .05, tone(BOARD, .6, 1.), .24)
    for s in (-1, 1):
        W.box("wood", v(-1.3, 2.62, 0), X * 2.6, v(0, -.3, .42 * s), UP * .05, tone(BOARD, .5, .7), bottom=True)
    for i in range(9):
        w, h = R.uniform(.2, .34), R.uniform(.26, .42); c = v(-.72 + (i % 5) * .36, 1.28 + (i > 4) * .45 + R.uniform(-.08, .08), .035 + i * .002); k = R.uniform(-.12, .12); a, b = v(math.cos(k), math.sin(k), 0) * w / 2, v(-math.sin(k), math.cos(k), .0) * h / 2; W.quad("weave", [c - a - b + Z * .03, c + a - b + Z * .015, c + a + b, c - a + b], [(0, 0), (.3, 0), (.3, .4), (0, .4)], tone((.72, .64, .47), .7, 1.05), Z)
        for j in range(3):
            q = c - a * .7 + b * (.5 - j * .4) + Z * .022; W.quad("dark", [q, q + a * 1.3, q + a * 1.3 + b * .1, q + b * .1], [(0, 0)] * 4, (2, 1.6, 1.2), Z)


def shrine():
    """Saint in a niche, candles burn at her feet at night."""
    W.chunk = "body"; W.cbox("trim", v(0, -.3, .1), (1.7, .42, 1.5), 0, PALE); W.cbox("trim", v(0, .1, 0), (1.1, .75, .85), 0, PALE)
    for x in (-.46, .46):
        W.cbox("trim", v(x, .85, 0), (.17, 1.5, .7), 0, (.9, .87, .8))
    W.cbox("trim", v(0, .85, -.3), (.8, 1.5, .12), 0, (.6, .58, .54)); W.statue(v(0, .85, -.03), 1.15)
    for s in (-1, 1):
        W.quad("trim", [v(0, 2.95, .46), v(0, 2.95, -.46), v(s * .72, 2.25, -.46), v(s * .72, 2.25, .46)], [(0, 0), (.9, 0), (.9, 1), (0, 1)], (.6, .58, .55), v(s, 1, 0)); W.quad("trim", [v(0, 2.85, .46), v(0, 2.85, -.46), v(s * .72, 2.15, -.46), v(s * .72, 2.15, .46)], [(0, 0), (.9, 0), (.9, 1), (0, 1)], (.35, .34, .32), v(-s, -1, 0))
    for s in (-1, 1):
        W.quad("trim", [v(-.62, 2.3, .4 * s), v(.62, 2.3, .4 * s), v(0, 2.92, .4 * s)], [(0, 0), (1.2, 0), (.6, .6)], (.85, .82, .75), Z * s)
    W.spike(v(0, 2.9, 0), .7, .1)
    for i in range(9):
        h = R.uniform(.08, .26); q = v(-.62 + i * .155, .12, .55 + R.uniform(-.08, .14)); W.beam("bone", q, q + UP * h, .06, tone((.95, .86, .68)))
        if i % 2 == 0:
            flame(q + UP * h, .025, .1, 0)
    for i in range(6):
        W.leaf_n = (0, 1, 0); W.leaf(v(R.uniform(-.7, .7), .16, .75), v(0, 1, .2), .3, 1, tone(R.choice(FALLEN)))
    W.leaf_n = None


def cross():
    """Old wayside cross, tilted and chipped."""
    W.cbox("trim", v(0, -.35, 0), (1.7, .5, 1.7), .1, PALE); W.cbox("trim", v(.02, .13, 0), (1.1, .3, 1.1), .16, PALE); l = v(.05, 1, .02); s = unit(v(1, -.05, -.12)); p = v(0, .4, 0)
    W.beam("trim", p, p + l * 2.5, .28, (.88, .86, .8), .2); W.beam("trim", p + l * 1.95 - s * .62, p + l * 1.95 + s * .45, .24, (.88, .86, .8), .18); W.beam("trim", p + l * 1.95 - s * .66, p + l * 1.95 - s * .52, .32, (.8, .78, .72), .2)
    c = p + l * 1.95; q = [c + s * math.cos(g) * .43 + l * math.sin(g) * .43 for g in np.linspace(0, 2 * math.pi, 13)]
    for a, b in zip(q, q[1:]):
        W.beam("trim", a, b, .12, tone((.84, .82, .76)), .09)
    W.beam("thatch", p + l * 1.6 - s * .15 + Z * .14, p + l * 1.6 + s * .2 + Z * .14, .1, (.45, .32, .2)); grass(12, .95, .95, (.25, .45), .72)


def grave_a():
    heap(v(0, -.05, .55), .95, .28, "clod", (.8, .78, .7), 3, 9, .1, .55)
    for i in range(len(W.part("clod").v)):      # the mound lies along Z
        p = W.part("clod").v[i]; W.part("clod").v[i] = v((p[2] - .55) * 1., p[1], p[0] + .75)
    d = unit(v(.05, 1, -.16)); t = tone((.92, .9, .84)); W.box("trim", v(-.33, -.2, -.35), X * .66, Z * .16, d * 1.1, t); W.box("trim", v(-.21, -.2, -.35) + d * 1.1, X * .42, Z * .16, d * .17, t); f = v(0, -.2, -.18) + Z * .015
    W.beam("dark", f + d * .95, f + d * .45, .045, (3, 3, 3), .02); W.beam("dark", f + d * .78 - X * .15, f + d * .78 + X * .15, .045, (3, 3, 3), .02); grass(9, .6, 1., (.22, .4))


def grave_b():
    heap(v(0, -.05, .55), .8, .2, "clod", (.75, .74, .68), 3, 9, .1, .55)
    p = W.part("clod")
    p.v[:] = [v(q[2] - .55, q[1], q[0] + .65) for q in p.v]
    W.beam("wood", v(0, -.3, -.3), v(.1, 1.2, -.36), .11, DARKWOOD); W.beam("wood", v(-.3, .78, -.32), v(.42, .88, -.32), .1, DARKWOOD); W.cbox("trim", v(.3, -.05, 1.35), (.2, .16, .2), .4, PALE); W.cbox("trim", v(-.25, -.05, 1.4), (.24, .15, .18), 1.4, PALE); grass(8, .6, 1., (.22, .42))


def tomb():
    W.cbox("trim", v(0, -.3, 0), (2.3, .42, 1.25), 0, PALE); W.cbox("ashlar", v(0, .1, 0), (1.95, .62, .9), 0, (.9, .9, .88)); W.cbox("trim", v(.05, .72, .04), (2.2, .16, 1.12), .04, (.92, .9, .83), .03); W.beam("cloth_stone", v(-.75, .95, .03), v(.45, .98, .02), .1, (.9, .88, .82)); W.beam("cloth_stone", v(.12, .97, -.28), v(.14, .97, .34), .1, (.9, .88, .82))
    for i in range(5):
        W.beam("bone", v(-.8 + i * .12, .86, .42), v(-.8 + i * .12, 1. + R.uniform(-.05, .08), .42), .055, (.9, .8, .62))
    grass(12, 1.4, .9, (.25, .42), .85)


def bones(c, k=1.):
    """What is left of a man sitting in a cage."""
    b = lambda p, q, w: W.beam("bone", c + v(*p) * k, c + v(*q) * k, w * k, tone((.72, .66, .52), .7, 1.)); lathe("bone", c + v(.05, 1.28, .08) * k, [(0, .05), (.06, .11), (.18, .12), (.25, .05)], (.8, .74, .6), 7)
    for x in (-.045, .045):
        W.cbox("dark", c + v(.05 + x, 1.38, .185) * k, (.045, .05, .02), 0)
    b((0, .55, -.05), (.03, 1.28, .03), .05)
    for y, w in ((.8, .16), (.92, .19), (1.04, .19), (1.15, .15)):
        b((-w, y, .06), (w, y + .02, .06), .035); b((-w, y, .06), (-w * .6, y, -.1), .035); b((w, y + .02, .06), (w * .6, y, -.1), .035)
    for s in (-1, 1):
        b((s * .19, 1.18, 0), (s * .26, .8, .06), .04); b((s * .26, .8, .06), (s * .16, .5, .2), .035); b((s * .08, .52, 0), (s * .2, .5, .3), .05); b((s * .2, .5, .3), (s * .17, .06, .22), .045)
    W.cloth(c + v(-.2, 1.1, .1) * k, c + v(.12, 1.05, .1) * k, c + v(.1, .55, .12) * k, c + v(-.18, .6, .12) * k, .02, (.2, .16, .13), .2, 4)


def gibbet():
    """Iron cage on a tall post."""
    W.cbox("trim", v(-.8, -.35, 0), (.95, .55, .95), .2, PALE); W.beam("wood", v(-.8, -.3, 0), v(-.8, 4.6, 0), .26, DARKWOOD); W.beam("wood", v(-1., 4.35, 0), v(.95, 4.42, 0), .2, DARKWOOD); W.beam("wood", v(-.8, 3.4, 0), v(.05, 4.35, 0), .14, DARKWOOD)
    c = v(.55, 1.95, 0); W.beam("iron", c + UP * 2.4, c + UP * 1.95, .05, IRONY); n = 8; p = lambda i, r, y: c + v(math.cos(2 * math.pi * i / n) * r, y, math.sin(2 * math.pi * i / n) * r)
    for y, r in ((0, .34), (.75, .4), (1.45, .34)):
        for i in range(n):
            W.beam("iron", p(i, r, y), p(i + 1, r, y), .035, IRONY, .06)
    for i in range(n):
        W.beam("iron", p(i, .34, 0), p(i, .4, .75), .03, IRONY); W.beam("iron", p(i, .4, .75), p(i, .34, 1.45), .03, IRONY); W.beam("iron", p(i, .34, 1.45), c + UP * 1.97, .03, IRONY)
    W.quad("iron", [p(i, .34, .01) for i in range(n)], [(0, 0)] * n, (.9, .85, .8), -UP); W.quad("iron", [p(i, .34, .02) for i in range(n)], [(0, 0)] * n, (.9, .85, .8), UP); bones(c + UP * .02, .98)


def stocks():
    """Pillory on a low platform."""
    for i in range(6):
        W.beam("wood", v(-1.2, .42, (i - 2.5) * .29), v(1.2, .42, (i - 2.5) * .29), .27, tone(BOARD, .55, .95), .07)
    for x in (-1.1, 1.1):
        for z in (-.75, .75):
            W.beam("wood", v(x, -.4, z), v(x, .4, z), .16, DARKWOOD)
    W.beam("wood", v(-.95, .2, 1.05), v(.95, .2, 1.05), .3, tone(BOARD, .6, .9), .06)
    for x in (-.72, .72):
        W.beam("wood", v(x, .4, 0), v(x, 2.15, 0), .16, DARKWOOD); W.beam("wood", v(x, .45, -.6), v(x, 1.2, -.05), .09, DARKWOOD)
    W.beam("wood", v(-.75, 1.52, 0), v(.75, 1.52, 0), .09, tone(BOARD, .6, .8), .24); W.beam("wood", v(-.75, 1.77, 0), v(.75, 1.77, 0), .09, tone(BOARD, .6, .8), .24)
    for x, r in ((0, .11), (-.42, .06), (.42, .06)):
        for s in (-1, 1):
            W.quad("dark", [v(x + math.cos(g) * r, 1.645 + math.sin(g) * r, .05 * s) for g in np.linspace(0, 6.28, 9)[:-1]], [(0, 0)] * 8, (1, 1, 1), Z * s)
    W.beam("iron", v(.8, 1.65, .06), v(.8, 1.35, .08), .05, IRONY); strawbits(v(0, .46, 0), 20, .5)


def gallows():
    for x in (-1.5, 1.5):
        W.beam("wood", v(x, -.5, 0), v(x, 3.9, 0), .24, DARKWOOD); W.beam("wood", v(x, 0, -.9), v(x, 1.6, 0), .12, DARKWOOD); W.beam("wood", v(x, 0, .9), v(x, 1.6, 0), .12, DARKWOOD); W.beam("wood", v(x, 3.1, 0), v(x * .5, 3.85, 0), .12, DARKWOOD)
    W.beam("wood", v(-1.9, 3.95, 0), v(1.9, 3.95, 0), .22, DARKWOOD)
    for x, y in ((-.65, 2.3), (.15, 2.1), (.85, 2.75)):
        W.beam("cloth", v(x, 3.95, 0), v(x, y + .34, 0), .035, (.55, .46, .32)); q = [v(x + math.sin(g) * .12, y + .17 + math.cos(g) * .17, 0) for g in np.linspace(0, 6.284, 9)]
        for a, b in zip(q, q[1:]):
            W.beam("cloth", a, b, .035, (.55, .46, .32))
    for i in range(3):
        W.beam("wood", v(.1, .62, (i - 1) * .13), v(.85, .62, (i - 1) * .13), .12, tone(BOARD), .05)
    for x in (.18, .78):
        for z in (-.15, .15):
            W.beam("wood", v(x, -.05, z * 1.2), v(x, .6, z), .06, DARKWOOD)


def brazier():
    W.chunk = "body"
    for g in (0, 2.09, 4.19):
        W.beam("iron", v(math.cos(g) * .42, -.05, math.sin(g) * .42), v(math.cos(g) * .2, .85, math.sin(g) * .2), .045, IRONY)
    lathe("iron", v(0, .7, 0), [(0, .14), (.12, .3), (.36, .37), (.38, .32), (.2, .26)], IRONY, 9); heap(v(0, .86, 0), .27, .12, "clod", (.5, .45, .42), 2, 7, .2, 1); flame(v(0, .92, 0), .17, .62)
    billet(v(.5, .07, .2), v(.9, .08, .5), .08, n=5); billet(v(.45, .07, .42), v(.95, .1, .3), .07, n=5); W.beam("wood", v(-.85, .4, -.35), v(-.85, .4, .35), .3, BOARD, .06); W.cbox("trim", v(-.85, -.1, -.25), (.24, .48, .18), 0, PALE); W.cbox("trim", v(-.85, -.1, .25), (.24, .48, .18), 0, PALE)


# --- market ------------------------------------------------------------------
def stall(kind):
    pairs = {"a": ((.30, .12, .09), (.44, .41, .34)), "b": ((.17, .20, .15), (.42, .39, .32)), "c": ((.30, .27, .24), (.36, .32, .27))}[kind]
    for x in (-1.45, 1.45):
        W.beam("wood", v(x, -.3, .62), v(x, 2.1, .62), .1, DARKWOOD); W.beam("wood", v(x, -.3, -.75), v(x, 2.65, -.75), .1, DARKWOOD); W.beam("wood", v(x, 2.62, -.8), v(x, 1.98, .95), .08, DARKWOOD)
    W.beam("wood", v(-1.55, 2.08, .62), v(1.55, 2.08, .62), .08, DARKWOOD); W.beam("wood", v(-1.55, 2.62, -.75), v(1.55, 2.62, -.75), .08, DARKWOOD); n = 5
    for i in range(n):
        a, b = -1.65 + 3.3 * i / n, -1.65 + 3.3 * (i + 1) / n; q = [v(a, 2.72, -.85), v(b, 2.72, -.85), v(b, 2.03, 1.1), v(a, 2.03, 1.1)]; c = pairs[i % 2]
        W.cloth(*q, .07, c, .02, 4); W.quad("cloth", [p - UP * .24 for p in q], [(0, 0), (.6, 0), (.6, 2), (0, 2)], tuple(k * .5 for k in c), -UP); W.quad("cloth", [q[3] - UP * .02, q[2] - UP * .02, q[2] - UP * R.uniform(.24, .32), q[3] - UP * R.uniform(.24, .32)], [(0, 0), (.6, 0), (.6, .3), (0, .3)], tuple(k * .85 for k in c), Z)
        W.quad("cloth", [q[3] - v(0, .02, .01), q[2] - v(0, .02, .01), q[2] - v(0, .26, .01), q[3] - v(0, .26, .01)], [(0, 0), (.6, 0), (.6, .3), (0, .3)], tuple(k * .5 for k in c), -Z)
    for i in range(3):
        W.beam("wood", v(-1.4, .86, .0 + i * .24), v(1.4, .86, .0 + i * .24), .23, tone(BOARD), .05)
    for i in range(9):
        W.box("wood", v(-1.4 + i * .312, .02, .6), X * .3, Z * .03, UP * .8, tone(BOARD, .5, .9))
    for x in (-1.3, 1.3):
        W.cbox("wood", v(x, -.1, .25), (.1, .95, .65), 0, DARKWOOD)
    if kind == "a":     # fish, loaves, roots
        for i in range(4):
            basket(v(-1.05 + i * .7, .88, .22), .27, .2, (("scales", (.8, .82, .8)), ("clod", (1.6, 1.1, .5)), ("scales", (.8, .82, .8)), ("grain", (.6, .36, .18)))[i])
        for i in range(5):
            W.beam("scales", v(-1.1 + i * .16, 2.02, .5), v(-1.1 + i * .16, 1.62, .5), .09, tone((.9, .9, .85)), .03)
        basket(v(1.0, 0, 1.0), .3, .34, ("clod", (1.8, 1.5, .7)))
    elif kind == "b":   # pots, cloth, candles
        for i in range(6):
            k = R.uniform(.7, 1.1); lathe("grain", v(-1.2 + i * .26, .88, .3 - (i % 2) * .22), [(0, .09 * k), (.12 * k, .15 * k), (.26 * k, .08 * k), (.31 * k, .11 * k)], tone((.46, .28, .19)), 7)
        for i in range(5):
            c = tone(R.choice(((.36, .11, .08), (.18, .22, .15), (.2, .2, .27), (.45, .36, .2)))); billet(v(.45 + (i % 3) * .27, .97 + (i > 2) * .17, .02), v(.45 + (i % 3) * .27, .97 + (i > 2) * .17, .55), .1, "cloth", 6, c, c)
        crate(v(-.9, -.04, 1.1), .5, .3)
    else:               # packed up for the day
        heap(v(-.6, .86, .25), .6, .45, "cloth", SAIL, 3, 9, .12, .5); heap(v(.5, .86, .22), .65, .32, "cloth", (.5, .42, .32), 3, 9, .12, .5); W.beam("cloth", v(.5, 1.2, -.1), v(.5, 1.18, .5), .03, (.4, .32, .2)); basket(v(1.05, .88, .3))
        for x in (-.7, 0.):
            heap(v(x, -.02, 1.), .36, .5, "cloth", (.45, .39, .29), 3, 7, .1, .9)
    crate(v(.7, -.04, -.35), .55, .2); strawbits(v(0, 0, .9), 30, .8)


def sacks():
    for x, z, h in ((-.62, 0, .62), (0, .08, .7), (.6, -.05, .58), (-.25, .55, .42)):
        heap(v(x, -.02, z), .36, h, "cloth", tone((.44, .38, .29)), 4, 8, .1, .85); W.beam("cloth", v(x, h - .06, z), v(x + .05, h + .1, z), .1, (.55, .46, .32))
    heap(v(.75, -.03, .55), .42, .26, "grain", (.42, .34, .2), 3, 9, .15)


# --- harbour -----------------------------------------------------------------
def bollard():
    """Mooring post, the rope runs off the quay to -Z."""
    lathe("wood", v(0, -.3, 0), [(0, .2), (.85, .19), (.9, .25), (1.05, .25), (1.12, .16), (1.121, .01)], (.42, .35, .28), 9)
    for i in range(3):
        lathe("cloth", v(0, .2 + i * .07, 0), [(0, .19), (.035, .245), (.07, .19)], tone((.6, .5, .35)), 9)
    q = [v(.2, .3, -.05), v(.32, .04, -.35), v(.1, .02, -.8), v(.05, -.25, -1.15), v(0, -1.6, -1.3)]
    for a, b in zip(q, q[1:]):
        W.beam("cloth", a, b, .055, (.55, .46, .33))
    coil(v(.62, 0, .25), .3, 2, 8)


def hull(o, L=3.8, w=.72, h=.62, over=False, col=(.34, .28, .22)):
    """Clinker boat, keel down or up. Returns the surface function."""
    prof = lambda t: max(0, 1 - abs(2 * t - 1) ** 2.4) ** .5; n, m = 9, 8; s = -1 if over else 1
    def p(i, j, k=1.):
        g = math.pi * j / m; f = prof(i / n); y = h * (1 - math.sin(g) * (.4 + .6 * f) * k) + (.22 * (2 * i / n - 1) ** 2 if j in (0, m) or True else 0) * abs(math.cos(g)); return o + v(-L / 2 + L * i / n, y if not over else h - y, w * math.cos(g) * f * k)
    for j in range(m):
        c = tone(col, .65, 1.2)
        for i in range(n):
            q = [p(i, j), p(i + 1, j), p(i + 1, j + 1), p(i, j + 1)]; uv = [(i * .4, j * .3), (i * .4 + .4, j * .3), (i * .4 + .4, j * .3 + .25), (i * .4, j * .3 + .25)]; e = v(0, math.sin(math.pi * (j + .5) / m) * -s, math.cos(math.pi * (j + .5) / m)); W.quad("wood", q, uv, c, e)
            if not over:
                q = [p(i, j, .93), p(i + 1, j, .93), p(i + 1, j + 1, .93), p(i, j + 1, .93)]; W.quad("wood", q, uv, tuple(k * .7 for k in c), -e)
    for i in range(n):
        for j in (0, m):
            W.beam("wood", p(i, j), p(i + 1, j), .08, DARKWOOD, .06)
        if over:
            W.beam("wood", p(i, m // 2) + UP * .03, p(i + 1, m // 2) + UP * .03, .07, DARKWOOD, .1)
    return p


def boat():
    """Boat turned over on two logs, oars and a tar bucket."""
    billet(v(-1., .1, -.9), v(-1., .1, .9), .13, n=6); billet(v(1., .1, -.9), v(1., .1, .9), .13, n=6); hull(v(0, .22, 0), 3.9, .78, .66, True)
    for z in (1.05, 1.2):
        a, b = v(-1.3, .04, z), v(1.2, .06, z + .05); W.beam("haft", a, b, .05, (.55, .45, .32)); W.beam("haft", b, b + v(.5, 0, 0), .17, (.55, .45, .32), .03)
    bucket(v(1.75, 0, .75))


def rowboat():
    """Afloat, the water line is y = 0."""
    p = hull(v(0, -.28, 0), 4.4, .85, .72)
    for x in (-.9, .15, 1.15):
        W.beam("wood", v(x, .22, -.68 if x < 1 else -.52), v(x, .22, .68 if x < 1 else .52), .26, tone(BOARD, .6, .9), .05)
    for z in (-.22, .25):
        W.beam("haft", v(-1.5, .32, z), v(1.2, .36, z * 1.1), .05, (.55, .45, .32)); W.beam("haft", v(1.2, .36, z * 1.1), v(1.7, .37, z * 1.1), .15, (.55, .45, .32), .03)
    coil(v(1.5, .08, 0), .22, 2, 8); basket(v(-.4, -.1, .1), .24, .3, ("scales", (.8, .82, .8)))


def nets():
    THINGS["net"][0](O); heap(v(.4, -.02, .75), .6, .28, "cloth", (.34, .29, .21), 3, 9, .2, .7)
    for i in range(6):
        lathe("wood", v(R.uniform(-.1, .9), .16 + R.random() * .1, .75 + R.uniform(-.2, .2)), [(0, .03), (.05, .07), (.1, .03)], (.55, .4, .28), 6)


def fishrack(): THINGS["fishrack"][0](O); basket(v(-.8, 0, .7), .3, .3, ("scales", (.8, .82, .8)))


def baskets():
    for x, z, r, f in ((-.6, 0, .34, "scales"), (.1, -.12, .3, None), (.62, .15, .32, "scales"), (-.15, .5, .27, "scales")):
        basket(v(x, -.02, z), r, .36, None if f is None else (f, (.8, .82, .8)))
    basket(v(.1, .28, -.12), .28, .32)
    for i in range(5):
        q = v(R.uniform(-.6, .7), .03, .75 + R.uniform(-.1, .25)); g = R.random() * 6; W.beam("scales", q, q + v(math.cos(g), 0, math.sin(g)) * .3, .08, tone((.9, .92, .9)), .03)


def ropes():
    coil(v(-.5, 0, 0), .42, 4, 11); coil(v(.42, 0, .15), .36, 3, 11); coil(v(.0, 0, .72), .28, 2, 9); W.barrel(v(.55, -.02, -.65), .8, .31)
    q = [v(-.1, .02, .1), v(.15, .02, .5), v(.75, .02, .75), v(1.2, .02, .5)]
    for a, b in zip(q, q[1:]):
        W.beam("cloth", a, b, .05, (.55, .46, .33))


def anchor():
    a, b = v(-.9, .16, .1), v(.95, .42, -.25); d = unit(b - a); s = unit(v(.15, .55, 1)); W.beam("iron", a, b, .13, IRONY); W.beam("wood", b - d * .3 - v(0, .4, .7), b - d * .3 + v(0, .45, .7), .15, DARKWOOD)
    for k in (-1, 1):
        q = [a, a + s * .45 * k + d * .14, a + s * .75 * k + d * .48]; W.beam("iron", q[0], q[1], .13, IRONY); W.beam("iron", q[1], q[2], .12, IRONY); W.beam("iron", q[2] - d * .02 - np.cross(d, s) * .15, q[2] - d * .02 + np.cross(d, s) * .15, .05, IRONY, .24)
    q = [b + v(.1 * i + .06 * math.sin(i * 2), -.36 + .04 * (i % 2) if i > 1 else -.12 * i, .16 * math.sin(i * .9)) for i in range(11)]
    for i, (p, r) in enumerate(zip(q, q[1:])):
        W.beam("iron", p, r, .1 if i % 2 else .045, IRONY, .045 if i % 2 else .1)
    W.cbox("trim", v(-.75, -.06, -.45), (.4, .22, .35), .4, PALE)


# --- ground ------------------------------------------------------------------
def grass(n, ax, az, size=(.2, .42), hole=0., cols=None):
    """Blades around the origin, thicker towards the middle or outside of `hole`."""
    W.leaf_n = (0, 1, 0); k = 0
    while k < n:
        x, z = R.uniform(-1, 1), R.uniform(-1, 1)
        if x * x + z * z > 1 or max(abs(x * ax), abs(z * az)) < hole:
            continue
        k += 1; e = R.uniform(*size); W.leaf(v(x * ax, e * .4, z * az), v(R.gauss(0, 1), .12, R.gauss(0, 1)), e, 3, tone(R.choice(cols or WEED), .22, .58), 0.)
    W.leaf_n = None


def tufts(): grass(20, 1.1, .55, (.22, .5))
def weeds():
    grass(12, .8, .6, (.45, .85)); grass(8, 1.1, .8, (.2, .35)); W.leaf_n = (0, 1, 0)
    for _ in range(9):      # docks and nettles
        x, z = R.gauss(0, .4), R.gauss(0, .3); W.leaf(v(x, R.uniform(.12, .5), z), v(R.gauss(0, 1), .6, R.gauss(0, 1)), R.uniform(.3, .5), 0, tone(R.choice([(.20, .24, .09), (.30, .22, .09), (.17, .2, .08)]), .4, .8))
    for _ in range(4):
        x, z = R.gauss(0, .4), R.gauss(0, .3); q = v(x + R.uniform(-.15, .15), R.uniform(.8, 1.15), z); W.beam("bark", v(x, 0, z), q, .02, (.6, .45, .3)); W.beam("fur", q - UP * .05, q + UP * .12, .055, (.55, .36, .22))
    W.leaf_n = None


def litter():
    W.leaf_n = (0, 1, 0)
    for _ in range(12):
        x, z = R.gauss(0, .75), R.gauss(0, .5); W.leaf(v(x, R.uniform(.03, .06), z), v(R.gauss(0, .06), 1, R.gauss(0, .06)), R.uniform(.35, .7), R.choice((1, 2)), tone(R.choice(FALLEN), .3, .7))
    W.leaf_n = None


def cobbles():
    for i in range(15):
        x, z = R.gauss(0, .62), R.gauss(0, .28); k = R.uniform(.09, .3); W.cbox("trim" if i % 3 else "rock", v(x, -k * .22, z), (k * R.uniform(1, 1.6), k * R.uniform(.45, .8), k * R.uniform(.8, 1.2)), R.random() * 3, tone((.9, .88, .82), .65, 1.1), R.uniform(-.25, .25))


def mud(ruts=True):
    """Flat patch to be laid on the paving, its rim sinks under the stones."""
    n, m = 12, 9; pts, uv, cols = [], [], []; edge = [[R.uniform(.72, 1.) for _ in range(40)] for _ in range(2)]
    for i in range(n + 1):
        row, ru, rc = [], [], []; t = 2 * i / n - 1
        for j in range(m + 1):
            s = 2 * j / m - 1; r = max(abs(t) ** 2.2 + s * s * (.75 + .5 * math.sin(i * 1.3 + (s > 0) * 2)), 0) ** .5; rut = ruts and j in (2, 3, 6, 7) and (j in (2, 7)) != 0
            y = .05 * (1 - r ** 3) + R.uniform(-.008, .008) - (.022 if rut else 0); y = -.05 if r > 1 or i in (0, n) or j in (0, m) else y
            row.append(v(t * 2.7 + R.uniform(-.1, .1), y, s * 1.35 + R.uniform(-.06, .06) + .08 * math.sin(i * .9))); ru.append((t * 2.7, s * 1.35)); rc.append(tone(tuple(k * (.5 if rut else 1) for k in EARTH), .85, 1.12))
        pts.append(row); uv.append(ru); cols.append(rc)
    W.grid("clod", pts, uv, cols)
    for _ in range(8):
        W.cbox("trim", v(R.uniform(-2.2, 2.2), -.01, R.uniform(-1, 1)), (R.uniform(.06, .16), R.uniform(.05, .09), R.uniform(.06, .14)), R.random() * 3, tone((.8, .78, .7), .6, 1.))


def puddle():
    n = 14; shape = [R.uniform(.8, 1.15) for _ in range(n)]; ring = lambda k, y: [v(math.cos(2 * math.pi * i / n) * k * 1.35 * shape[i], y, math.sin(2 * math.pi * i / n) * k * .85 * shape[i]) for i in range(n)]
    a, b, c = ring(1.12, -.05), ring(1.02, .03), ring(.92, .018)
    for p, q in ((a, b), (b, c)):
        for i in range(n):
            k = [p[i], p[(i + 1) % n], q[(i + 1) % n], q[i]]; W.quad("clod", k, [(e[0], e[2]) for e in k], tone(EARTH, .75, 1.), UP)
    W.quad("steel", c, [(e[0] * .1, e[2] * .1) for e in c], (.24, .28, .31), UP)


PARTS = {k: globals()[k] for k in ("barrels cask crates covered sacks firewood chopping timber lean cart wagon hayrick dung rail washing bench wattle palings drystone "
         "sign notices shrine cross grave_a grave_b tomb gibbet stocks gallows brazier bollard boat rowboat nets fishrack baskets ropes anchor tufts weeds litter cobbles mud puddle").split()}
PARTS |= {"broken": lambda: drystone(True), "stall_a": lambda: stall("a"), "stall_b": lambda: stall("b"), "stall_c": lambda: stall("c")}

if __name__ == "__main__":
    for name in [k for k in sys.argv[1:] if k in PARTS] or list(PARTS):
        fresh(sum(map(ord, name))); PARTS[name](); W.col.clear(); print("==", name, sum(len(g) - 2 for p in W.parts.values() for g in p.f), "triangles"); export("street_" + name, folder="assets/castle/city")
