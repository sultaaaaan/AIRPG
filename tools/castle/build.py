"""Ruined gothic castle after the dark fantasy reference.

blender --background --python tools/castle/build.py
writes assets/castle/castle.glb and docs/art/castle/castle.blend.
Add `-- --plan` to only count the faces without Blender output.
"""
import math
import random
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
from shapes import P, UP, World, at, inside, resample, smooth, unit  # noqa: E402

W = World()
R = random.Random(3)
T45, N45 = unit(np.array([1., 0, 1.])), unit(np.array([-1., 0, 1.]))  # along the hall front, out of it
GOLD = [(.98, .46, .035), (.90, .36, .03), (1.0, .56, .06), (.78, .27, .025)]
AMBER = [(.66, .33, .05), (.54, .24, .04), (.75, .42, .08), (.42, .20, .05)]
RUST = [(.55, .17, .08), (.46, .13, .07), (.58, .27, .11), (.36, .22, .08)]
IVY = [(.46, .24, .07), (.36, .22, .08), (.52, .16, .07), (.30, .25, .09)]
OLIVE = [(.34, .33, .10), (.44, .38, .12), (.28, .27, .09), (.52, .38, .12)]
BOARD, DARKWOOD = (.42, .36, .30), (.26, .215, .18)


def trace(points, h):
    return [P(u, v, h) for u, v in points]


def octagon(c, ap):
    k = ap / math.cos(math.pi / 8)
    return [np.array([c[0] + k * math.cos(math.pi / 8 + math.pi / 4 * i), 0, c[2] + k * math.sin(math.pi / 8 + math.pi / 4 * i)]) for i in range(8)]


def ivy(p, along, up, w, h, count, cols, card=.45, out=None):
    along, up = unit(np.asarray(along, float)), unit(np.asarray(up, float)); n = out if out is not None else np.cross(along, up)
    for _ in range(count):
        s, t = R.gauss(0, .33) * w, R.random() ** 1.4 * h
        s *= .5 + .5 * (1 - t / h)
        c = R.choice(cols); k = R.uniform(.6, 1.15)
        W.leaf(p + along * s + up * t + n * R.uniform(.05, .22), n + np.array([R.gauss(0, .4), R.gauss(.25, .4), R.gauss(0, .4)]), card * R.uniform(.6, 1.2), 2, tuple(z * k for z in c))


def stake(p, h, cols=RUST, n=70):
    """Leafy vine that climbed a stump."""
    W.beam("wood", p, p + UP * h, .12, DARKWOOD)
    for _ in range(n):
        t = R.random() ** 1.5; g = R.uniform(0, 6.28); w = .16 + .75 * (1 - t) ** 2.2
        q = p + np.array([math.cos(g) * w * R.random() ** .5, .06 + h * t, math.sin(g) * w * R.random() ** .5]); k = R.uniform(.6, 1.2)
        W.leaf(q, np.array([math.cos(g), .7, math.sin(g)]), R.uniform(.3, .55), 2, tuple(z * k for z in R.choice(cols)))


def slabs(poly, y, keep, size=(.75, 1.2), col=(.62, .58, .40), seed=0, yaw=math.pi / 4):
    """Moss-grown paving with holes in it."""
    r = random.Random(seed); xs = [p[0] for p in poly]; zs = [p[2] for p in poly]; c = np.array([sum(xs) / len(xs), y, sum(zs) / len(zs)])
    t, s = np.array([math.cos(yaw), 0, math.sin(yaw)]), np.array([-math.sin(yaw), 0, math.cos(yaw)]); far = max(max(xs) - min(xs), max(zs) - min(zs)) * .8
    a = -far
    while a < far:
        w = r.uniform(*size); b = -far + r.random()
        while b < far:
            l = r.uniform(*size) * 1.15; p = c + t * (a + w / 2) + s * (b + l / 2)
            n = math.sin(p[0] * .55 + seed) + math.sin(p[2] * .62 + seed * 2.1) + math.sin((p[0] + p[2]) * .31) + r.uniform(-1.1, 1.1)
            if inside(p, poly) and n < keep:
                k = r.uniform(.72, 1.18); g = .035; sh = [r.uniform(0, .10) for _ in range(8)]
                q = [c + t * (a + g + sh[0]) + s * (b + g + sh[1]), c + t * (a + w - g - sh[2]) + s * (b + g + sh[3]), c + t * (a + w - g - sh[4]) + s * (b + l - g - sh[5]), c + t * (a + g + sh[6]) + s * (b + l - g - sh[7])]
                e = .05 + r.uniform(0, .05); q = [x + UP * (e + r.uniform(-.012, .012)) for x in q]; m = sum(q) / 4; u, v = r.random() * 4, r.random() * 4
                cc = tuple(z * k for z in col)
                W.quad("trim", q, [(u, v), (u + w, v), (u + w, v + l), (u, v + l)], cc, UP)
                for i in range(4):
                    A, B = q[i], q[(i + 1) % 4]; W.quad("trim", [A, B, B - UP * .14, A - UP * .14], [(0, 0), (1, 0), (1, .1), (0, .1)], tuple(z * .6 for z in cc), (A + B) / 2 - m)
            b += l
        a += w


def rubble(path, y, count, spread, seed=0, size=(.08, .34), mat="trim"):
    r = random.Random(seed); pts = resample([at(p, y) for p in path], .3)
    for _ in range(int(count * .6)):
        p = r.choice(pts) + np.array([r.gauss(0, spread), 0, r.gauss(0, spread)]); k = r.uniform(*size); j = r.uniform(.6, 1.1)
        W.cbox(mat, p, (k * r.uniform(1, 1.8), k * r.uniform(.3, .65), k * r.uniform(.8, 1.3)), r.random() * 3, (j * .8, j * .77, j * .7), r.uniform(-.25, .25))


def buttress(p, along, out, w, y0, stages, col=(1, 1, 1)):
    """Stepped pier against a wall, stages = (depth, top)."""
    y = y0
    for i, (d, top) in enumerate(stages):
        nxt = stages[i + 1][0] if i + 1 < len(stages) else 0.; o = at(p, y) - along * w / 2
        W.box("ashlar", o, along * w, out * d, UP * (top - y), col, uv=(R.random() * 8,), solid=True)
        for s in (0, 1):
            c = o + along * w * s + out * d
            W.quoins(c, along * (1 if s == 0 else -1), -out, y, top, size=.95)
        rise = (d - nxt) * 1.35; a = at(p, top) - along * (w / 2 + .09); e = along * (w + .18); f0 = out * (d + .12)
        q = [a + f0, a + e + f0, a + e + out * nxt + UP * rise, a + out * nxt + UP * rise]
        W.quad("trim", q, [(0, 0), (w, 0), (w, 1.4), (0, 1.4)], (1.25, 1.23, 1.17), out + UP)
        W.quad("trim", [q[0], q[1], q[1] - UP * .16, q[0] - UP * .16], [(0, 0), (w, 0), (w, .2), (0, .2)], (1.05, 1.03, .98), out)
        for s, z in ((0, -along), (1, along)):
            b = a + e * s; W.quad("trim", [b + f0, b + out * nxt, b + out * nxt + UP * rise], [(0, 0), (1, 0), (1, 1)], (.95, .93, .88), z)
            W.quad("trim", [b + f0, b + out * nxt, b + out * nxt - UP * .16, b + f0 - UP * .16], [(0, 0), (1, 0), (1, .2), (0, .2)], (.95, .93, .88), z)
        W.quad("trim", [a + f0, a + e + f0, a + e, a], [(0, 0), (1, 0), (1, 1), (0, 1)], (.6, .6, .57), -UP)
        y = top


def tent(a, b, c, d, y, h0, h1, sag=.5, poles=True, rag=.3):
    a, b, c, d = (at(k, y) for k in (a, b, c, d))
    if poles:
        for p, h in ((a, h0), (b, h0), (c, h1), (d, h1)):
            m = (a + b + c + d) / 4; o = unit(at(p - m, 0))
            W.beam("wood", p + o * .5, p + UP * (h + .35) - o * .12, .09, BOARD)
            W.beam("wood", p + o * .2 + np.array([.4, 0, .1]), p + UP * (h + .2) - o * .1, .07, BOARD)
    W.cloth(a + UP * h0, b + UP * h0, c + UP * h1, d + UP * h1, sag, rag=rag)


# ----------------------------------------------------------------------------
def ground():
    W.chunk = "ground"
    r = np.random.default_rng(4); hull = [P(700, 190, 7), P(470, 300, 7), P(385, 400, 7), P(375, 560, 7), P(600, 690, 7), P(690, 740, 7), P(960, 860, 7), P(1080, 930, 5), P(1240, 985, 5), P(1420, 985, 5), P(1650, 920, 5), P(1810, 860, 5), np.array([90, 0, 30.]), np.array([90, 0, -90.]), np.array([-12, 0, -90.])]
    waves = [(r.uniform(.05, .5), r.uniform(0, 6.28), r.uniform(0, 6.28)) for _ in range(22)]
    def noise(x, z):
        return sum(math.sin(x * f * math.cos(g) + z * f * math.sin(g) + h) * (.05 / f) ** .8 for f, g, h in waves)
    x0, x1, z0, z1, d = -95, 95, -75, 85, 1.
    pts, uv, cols = [], [], []; nx, nz = int((x1 - x0) / d) + 1, int((z1 - z0) / d) + 1
    for i in range(nz):
        row, ru, rc = [], [], []
        for j in range(nx):
            x, z = x0 + j * d, z0 + i * d; p = np.array([x, 0, z]); n = noise(x, z)
            if inside(p, hull):
                h, grass, leaf = n * .10, .95, .25 + .3 * (n > .7)
            else:
                f = min(1, max(0, (z + 28) / 30)); h = -1.2 - 4.3 * f + n * .45; grass, leaf = .5 + n * .28, .5 + .4 * math.sin(x * .13 + 1) * math.cos(z * .17)
            row.append(np.array([x, h, z])); ru.append((x, z)); rc.append((min(1, max(0, grass)), min(1, max(0, leaf)), .5))
        pts.append(row); uv.append(ru); cols.append(rc)
    W.grid("ground", pts, uv, cols)
    v = [p for row in pts for p in row]
    W.solid(v, [(i * nx + j, i * nx + j + 1, i * nx + nx + j + 1, i * nx + nx + j) for i in range(nz - 1) for j in range(nx - 1)])
    W.chunk = "yard"
    for i, (u, v, w, hh) in enumerate(((862, 585, 4.6, 1.0), (905, 540, 4.2, .9), (850, 545, 4., 1.1), (905, 615, 3.4, .6), (1010, 575, 4.8, 1.1), (1050, 560, 4.2, 1.3), (1090, 600, 3., .8), (1105, 650, 3.8, .9), (1120, 690, 3.2, .7), (1150, 740, 4., .8), (1225, 765, 4.4, .8), (1172, 655, 3.6, 1.), (1300, 835, 4.8, 1.), (1330, 855, 3.4, .8), (1180, 890, 4.4, .9), (1300, 925, 3.6, .5), (815, 655, 4.6, .9), (780, 690, 5., .7), (930, 515, 5, 1.2), (1255, 905, 2.4, .4))):
        W.boulder(P(u, v, 0) - UP * .05, (w * 1.25, hh * .95, w * .95), i, (1.25, 1.2, 1.05), "swirl")
        W.boulder(P(u + R.uniform(-30, 30), v + R.uniform(-14, 14), 0), (w * .7, hh * 1.25, w * .6), i + 60, (1.2, 1.15, 1.0), "swirl")
    yard = [P(k, l, 0) for k, l in ((800, 520), (1050, 560), (1120, 700), (1290, 760), (1330, 880), (1200, 900), (960, 760), (820, 760), (740, 660))]
    n = 0
    while n < 1500:
        p = np.array([R.uniform(-13, 20), 0, R.uniform(-4, 36)])
        if inside(p, yard):
            n += 1; k = R.uniform(.25, .6); s = R.uniform(.25, .5); W.leaf_n = (0, 1, 0)
            W.leaf(p + UP * s * .42, np.array([R.gauss(0, 1), .15, R.gauss(0, 1)]), s, 3, tuple(z * k for z in R.choice(OLIVE)), 0.)
    W.leaf_n = None
    for u, v, h, yaw in ((790, 603, 1.5, .5), (778, 630, 1.0, .9), (846, 588, 1.3, .7), (806, 642, .8, .2), (825, 600, .9, 1.2)):
        q = P(u, v, 0); W.cbox("trim", q, (.95, .25, .6), yaw, (.55, .53, .48)); W.cbox("trim", q + UP * .25, (.7, h, .22), yaw, (.6, .58, .52), .07, solid=True); W.cbox("trim", q + UP * (h + .2), (.45, .22, .2), yaw, (.62, .6, .55), .07)
    q = P(927, 588, 0)
    for s, y, h in ((2.0, 0, .35), (1.6, .35, .35), (1.1, .7, 1.1), (1.3, 1.8, .2), (.7, 2., .4)):
        W.cbox("trim", q + UP * y, (s, h, s * .8), math.pi / 4, (.36, .34, .30), solid=True)
    rubble([P(840, 700), P(1250, 800)], 0, 150, 2.6, 8, (.05, .22))


def west_wall():
    W.chunk = "west"
    outer = smooth(trace([(725, 165), (660, 190), (600, 215), (540, 243), (480, 275), (432, 300), (390, 340), (362, 385), (349, 430), (343, 500)], 8.6), 3)
    inner = smooth(trace([(720, 224), (660, 245), (600, 268), (540, 296), (497, 325), (462, 357), (440, 395), (431, 440), (429, 480), (437, 520)], 8.6), 3)
    W.prism(outer + inner[::-1], -7, 7)
    W.parapet(outer, 7, seed=1, corbels=1, ruin=.35); W.parapet(inner, 7, seed=2, corbels=-1, ruin=.35)
    W.post(P(456, 294, 9.4), 7, 9.4); W.post(P(495, 322, 9.2), 7, 9.2); W.post(P(438, 392, 9.4), 7, 9.4, .85); W.post(P(344, 492, 9.7), 7, 9.7); W.post(P(430, 480, 9.2), 7, 9.2, .8)
    join = trace([(343, 500), (437, 520), (505, 590), (640, 668), (597, 727), (505, 672), (415, 606), (335, 598)], 8.6)
    W.prism(join, -7, 7.02)
    W.parapet(trace([(437, 520), (505, 590), (570, 628), (640, 668)], 8.6), 7, seed=3, ruin=.6, corbels=1)
    W.parapet(trace([(415, 606), (505, 672), (597, 727)], 8.6), 7, seed=4, ruin=.5, corbels=1)
    W.parapet(trace([(335, 598), (405, 603)], 8.6), 7, seed=5, ruin=.6, corbels=1)
    W.post(P(415, 590, 9.5), -1, 9.5, 1.05, bands=(6.2,))
    rubble([P(400, 340, 7), P(385, 480, 7), P(390, 560, 7), P(560, 670, 7)], 7, 230, .8, 1); rubble([P(640, 215, 7), P(460, 330, 7)], 7, 120, .7, 2)
    for i in range(46):
        q = R.choice([P(395, 450, 7), P(400, 540, 7), P(600, 250, 7), P(540, 660, 7), P(440, 360, 7)]) + np.array([R.gauss(0, 1.3), .0, R.gauss(0, 1.8)])
        k = R.uniform(.8, 1.1); W.cbox("trim", q, (R.uniform(.4, .9), .07, R.uniform(.35, .7)), R.random() * 3, (.78 * k, .75 * k, .67 * k), R.uniform(-.06, .06))
    ivy(P(360, 440, 7), (0, 0, 1), UP, 5, 1.6, 70, IVY); ivy(P(662, 262, 7.4), (1, 0, -.7), (0, -1, 0), 4, 1.8, 110, IVY, out=np.array([.5, 0, .8]))
    W.barrel(P(668, 212, 7), lying=.4); W.barrel(P(655, 205, 7), lying=.6); W.barrel(P(661, 206, 7.7), lying=.5); W.crate(P(490, 305, 7), .7, .4); W.crate(P(505, 300, 7), .6, .9)
    # Square bastion.
    W.chunk = "bastion_w"
    b = trace([(32, 500), (98, 655), (328, 588), (345, 500), (270, 468)], 8.6)
    W.prism(b, -7.5, 7.01, batter=.3); q = b + [b[0]]
    W.parapet(q[0:2], 7, seed=11, ruin=.6, corbels=-1); W.parapet(q[1:3], 7, seed=12, ruin=.55, corbels=1); W.parapet(q[4:6], 7, seed=13, ruin=.8); W.parapet([b[4], P(345, 512, 8.6)], 7, seed=14, ruin=.95, high=1.2)
    W.post(P(96, 630, 9.7), -7.5, 9.7, 1.25, bands=(5.7, 1.), yaw=.25); W.post(P(328, 577, 9.9), -7.5, 9.9, 1.2, bands=(5.7,), yaw=.25); W.post(P(34, 496, 9.6), -7.5, 9.6, 1.1, yaw=.25); W.post(P(266, 456, 9.6), 7, 9.6, 1.05, yaw=.25)
    for a, c, h, s in (((213, 535), (292, 512), 2.3, 21), ((232, 588), (308, 565), 1.9, 22)):
        a, c = P(*a, 7), P(*c, 7); W.parapet([a, c], 7, .9, h, .75, .35, 2.2, 1., s); W.post(c, 7, 7 + h + .7, .95, yaw=.25); W.post(a, 7, 7 + h + .1, .9, yaw=.25)
    tent(P(82, 540, 7), P(190, 528, 7), P(186, 508, 7), P(84, 520, 7), 7, 1.7, 2.2, .45)
    for i, (u, v, y, l) in enumerate(((98, 558, 0, None), (112, 552, 0, None), (138, 560, 0, None), (172, 552, 0, None), (163, 545, 0, None), (205, 505, 0, .5), (218, 500, 0, .5), (211, 502, .75, .5), (196, 512, 0, .8), (228, 505, 0, 1.), (325, 535, 0, None), (242, 512, 0, None))):
        W.barrel(P(u, v, 7) + UP * y, R.uniform(.9, 1.1), R.uniform(.34, .42), l)
    for u, v, s, y in ((137, 540, .75, .4), (103, 568, .6, .2), (120, 566, .7, .8), (184, 560, .7, .3), (197, 556, .55, 1.), (255, 505, .85, .7), (160, 570, .5, .4), (300, 530, .6, .2)):
        W.crate(P(u, v, 7), s, y, (.42, .34, .27))
    rubble([P(150, 600, 7), P(290, 600, 7)], 7, 90, 1.4, 5); rubble([P(230, 545, 7), P(300, 595, 7)], 7, 60, .6, 6, (.12, .4))
    # Timber lift shaft on its left side.
    W.chunk = "lift"
    c = [P(20, 672, 5.4), P(75, 640, 5.4), P(66, 600, 5.4), P(8, 628, 5.4)]
    W.prism(c, -6, 5.3, "wood", "wood", (.18, .15, .13), (.3, .25, .2))
    for a, d in zip(c, c[1:] + c[:1]):
        a, d = at(a, 0), at(d, 0); o = unit(np.cross(d - a, UP)); o = o if np.dot(o, a - sum(c) / 4) > 0 else -o; y = -6
        while y < 5.2:
            h = R.uniform(.3, .42); k = R.uniform(.65, 1.1); W.beam("wood", at(a, y + h / 2) + o * .06, at(d, y + h / 2) + o * .06, .08, tuple(z * k for z in (.36, .30, .25)), h * .93); y += h
        for y in (-5, -2.4, .2, 2.8, 5.2):
            W.beam("wood", at(a, y) + o * .14, at(d, y) + o * .14, .14, DARKWOOD, .24)
        W.beam("wood", at(a, -6) + o * .1, at(a, 5.6) + o * .1, .24, DARKWOOD)
    for i in range(9):
        a, d = c[3] + (c[2] - c[3]) * (i + .5) / 9, c[0] + (c[1] - c[0]) * (i + .5) / 9; k = R.uniform(.8, 1.15); W.beam("wood", at(a, 5.45), at(d, 5.45), .33, tuple(z * k for z in BOARD), .1)


def round_tower():
    W.chunk = "tower_c"
    c = P(692, 717, 8.6); body, top = octagon(c, 4.35), octagon(c, 4.85)
    W.prism(body, -8, 5.6, "ashlar", None, batter=.35); W.prism(top, 5.6, 7, "ashlar", "flags")
    W.band(octagon(c, 4.6), 5.25, .28, .35, True, (.85, .83, .78)); W.band(top, 6.75, .22, .26, True); W.band(octagon(c, 4.42), 1.4, .22, .3, True); W.band(octagon(c, 4.42), 1.1, .12, .3, True, (.85, .83, .78))
    for i in range(8):
        # Open towards the wall walk (4) and the plank bridge (start of 0).
        if i != 4:
            W.parapet([top[i] if i else top[0] * .4 + top[1] * .6, top[(i + 1) % 8]], 7, .8, 1.55, .5, .35 if i != 1 else .7, 1.9, .9, 30 + i)
        a, b = top[i], top[(i + 1) % 8]; W.brackets([a, b], 6.7, -1, .1, .8)
        W.quoins(body[i], body[i - 1] - body[i], body[(i + 1) % 8] - body[i], -6, 5.2, size=.8)
    W.post(P(628, 655, 9.6), 7, 9.6, .8); W.barrel(P(762, 730, 7)); W.crate(P(770, 720, 7), .7, .3); W.barrel(P(750, 742, 7), .8, .3)
    rubble([P(650, 730, 7), P(740, 740, 7)], 7, 60, 1.2, 7)
    a, b = P(764, 768, 7.1), P(815, 822, 7.1); s = unit(np.cross(b - a, UP)) * 1.15
    for i in range(12):
        q = a + (b - a) * (i + .5) / 12; k = R.uniform(.8, 1.25); W.beam("wood", q - s * R.uniform(.9, 1.15), q + s * R.uniform(.9, 1.15) + UP * .03, .27, tuple(z * k for z in (.48, .41, .36)), .07)
    for k in (-.7, .7):
        W.beam("wood", a + s * k - UP * .15, b + s * k - UP * .15, .2, DARKWOOD)
    W.solid([a - s, a + s, b + s, b - s], [(0, 1, 2, 3)])
    # Low curtain wall between the tower and the front bastion.
    W.prism([P(735, 868, 3.6), P(800, 850, 3.6), P(800, 890, 3.6), P(735, 905, 3.6)], -7, 2.6); W.tiles(P(748, 850, 3.8), P(800, 822, 3.8), P(800, 846, 3.1), P(748, 874, 3.1), "slate")


def front_bastion():
    W.chunk = "bastion_s"
    f = lambda *p: trace(p, 8.6)
    poly = f((967, 705), (1148, 810), (1100, 848), (1027, 808), (967, 845), (1022, 882), (965, 922), (903, 886), (908, 866), (845, 907), (790, 872), (785, 803))
    W.prism(poly, -7.5, 7)
    k = W.parapet
    k(f((836, 777), (856, 767)), 7, seed=41, ruin=.7); k(f((912, 737), (967, 705)), 7, seed=42, ruin=.7); W.band(f((850, 770), (912, 737)), 7, .3, .22)
    k(f((967, 705), (1148, 810)), 7, seed=43, ruin=.55, corbels=-1); k(f((1148, 810), (1100, 848)), 7, seed=44, ruin=.15, corbels=1); k(f((1027, 808), (1100, 848)), 7, seed=45, ruin=.15, corbels=1)
    k(f((967, 845), (1022, 882)), 7, seed=46, ruin=.1); k(f((965, 922), (1022, 882)), 7, seed=47, ruin=.1, corbels=1); k(f((903, 886), (965, 922)), 7, seed=48, ruin=.3, corbels=1); k(f((790, 872), (845, 907)), 7, seed=49, ruin=.4)
    k(f((785, 803), (790, 872)), 7, seed=50, ruin=.2)
    for a, b in (((845, 907), (910, 866)), ((795, 870), (860, 836))):
        k(f(a, b), 7, 1.75, 1.75, .8, 0, seed=51)
    for u, v, h, y0, w in ((967, 698, 9.7, 7, 1.), (1148, 802, 9.8, -7, 1.2), (786, 802, 9.6, -7.5, 1.15), (1027, 800, 9.6, 7, 1.1), (967, 842, 9.5, 7, 1.), (1022, 876, 9.6, -7, 1.1), (964, 916, 9.2, -7, 1.15), (1102, 846, 9., 4, 1.05)):
        W.post(P(u, v, h), y0, h, w, bands=(5.6,) if y0 < 0 else ())
    for u, v in ((845, 907),):
        W.quoins(P(u, v, 8.6), T45 * -1, unit(np.array([1., 0, -1.])), -7, 8.6)
    a, b, c, d = P(1032, 838, 7), P(972, 875, 7), P(1034, 942, 5), P(1100, 905, 5)
    W.stair(b, a, d, c, 11, col=(.62, .6, .54), sides=False)
    tent(P(948, 762, 7), P(1010, 800, 7), P(1052, 772, 7), P(980, 735, 7), 7, 1.7, 2.6, .55)
    for i, (u, v, y) in enumerate(((965, 785, 0), (978, 792, 0), (990, 798, 0), (975, 780, .7), (986, 788, .7), (984, 780, 1.35), (945, 772, 0), (955, 768, .6))):
        W.barrel(P(u, v, 7) + UP * y, 1., .38, .6)
    for i in range(24):
        q = P(1015 + R.gauss(0, 12), 822 + R.gauss(0, 5), 7); W.beam("wood", q, q + np.array([R.gauss(0, .3), 1.1, R.gauss(0, .3)]), .06, BOARD)
    q = P(907, 868, 7)
    for i in range(3):
        g = i * 2.09 + .4; W.beam("wood", q + np.array([math.cos(g) * .65, 0, math.sin(g) * .65]), q + UP * 1.7, .06, DARKWOOD)
    W.barrel(q + UP * .55, .35, .22, col=(.12, .11, .10))
    for u, v in ((853, 825), (876, 832), (868, 868), (878, 820)):
        q = P(u, v, 7); W.beam("wood", q + UP * .38, q + UP * .4 + np.array([1.1, 0, R.uniform(-.7, .3)]), .3, BOARD, .06); W.beam("wood", q + np.array([.2, 0, 0]), q + np.array([.25, .4, 0]), .12, DARKWOOD); W.beam("wood", q + np.array([.9, 0, -.1]), q + np.array([.9, .4, -.1]), .12, DARKWOOD)
    rubble([P(880, 830, 7), P(960, 830, 7), P(1080, 810, 7)], 7, 130, 1.6, 9)
    ivy(P(815, 895, 8), T45, (0, -1, 0), 2.2, 9, 34, [(.34, .33, .09), (.42, .38, .11)], .3, N45)


def south_wall():
    W.chunk = "south"
    out = trace([(1022, 925), (1060, 957), (1130, 985), (1230, 1005), (1320, 1010), (1410, 1002), (1500, 985), (1600, 953), (1680, 914), (1750, 872)], 6.6)
    inn = trace([(1105, 893), (1190, 926), (1250, 938), (1330, 950), (1415, 945), (1500, 937), (1565, 908), (1650, 862), (1690, 828), (1768, 792)], 6.6)
    so, si = smooth(out[1:], 3), smooth(inn, 3)
    W.prism([out[0]] + so + trace([(1875, 990), (1980, 930), (1980, 790)], 6.6) + si[::-1], -7.5, 5)
    W.parapet(so, 5, seed=61, ruin=.45, corbels=1)
    W.parapet(smooth(inn[:5], 3), 5, seed=62, ruin=.45, corbels=-1); W.parapet(smooth(inn[5:], 3), 5, seed=63, ruin=.4, corbels=-1)
    W.parapet(trace([(1750, 872), (1875, 990)], 6.6), 5, seed=64, ruin=.75, corbels=1)
    for u, v, h, y in ((1106, 890, 7.6, 0), (1416, 936, 7.7, 5), (1568, 896, 7.7, 5), (1690, 826, 7.6, 5), (1752, 864, 7.6, 5), (1250, 938, 7.3, 5), (1872, 985, 7., -7)):
        W.post(P(u, v, h), y, h, .95)
    W.band(so, 2.6, .32, .26, col=(.8, .78, .7)); W.band(so, -1.4, .3, .26, col=(.7, .72, .5))
    rubble([P(1150, 960, 5), P(1330, 985, 5), P(1560, 950, 5), P(1700, 880, 5)], 5, 230, .7, 11)
    for i in range(50):
        q = R.choice([P(1170, 960, 5), P(1330, 978, 5), P(1520, 965, 5), P(1650, 905, 5), P(1770, 850, 5)]) + np.array([R.gauss(0, 2.2), 0, R.gauss(0, .7)]); k = R.uniform(.8, 1.1)
        W.cbox("trim", q, (R.uniform(.45, 1.), .07, R.uniform(.35, .75)), R.random() * 3, (.82 * k, .78 * k, .68 * k), R.uniform(-.06, .06))
    ivy(P(1395, 1012, 6.5), (1, 0, 0), (0, -1, 0), 3.4, 3.4, 170, IVY, .4, np.array([0, 0, 1.])); ivy(P(1372, 1010, 6.6), (1, 0, 0), (0, -1, 0), 1.6, 3.2, 60, IVY, .4, np.array([0, 0, 1.]))
    W.ladder(P(1047, 970, 5.2) + np.array([-.1, 0, .8]), at(P(1047, 970, 5.2) + np.array([-.1, 0, 1.6]), -7), .7, (1, 0, .3))
    for i, (u, v, y) in enumerate(((1778, 826, 0), (1790, 818, 0), (1812, 812, 0), (1800, 808, .8), (1770, 812, 0))):
        (W.barrel if i % 2 else W.crate)(P(u, v, 5) + UP * y, .9)
    for i in range(26):
        q = P(1786 + R.gauss(0, 9), 902 + R.gauss(0, 6), 5) + UP * R.uniform(.05, .5); d = np.array([.95, 0, .35 + R.gauss(0, .1)]) * 1.1; W.beam("bark", q - d, q + d, .15, (.6, .5, .42))
    # Wooden stair from the wall walk down to the barn yard.
    a, b, c, d = P(1428, 958, 5), P(1488, 940, 5), P(1458, 905, 3.5), P(1400, 925, 3.5); c, d = at(c, 0), at(d, 0)
    c, d = b + np.array([-.5, -5, -7.]), a + np.array([-1.6, -5, -5.6])
    for i in range(20):
        f = i / 19; W.beam("wood", a + (d - a) * f + UP * .06, b + (c - b) * f + UP * .06, .34, tuple(z * R.uniform(.85, 1.2) for z in (.50, .42, .35)), .08)
    W.beam("wood", a, d, .2, DARKWOOD, .3); W.beam("wood", b, c, .2, DARKWOOD, .3); W.solid([a, b, c, d], [(0, 1, 2, 3)])
    # Small round tower at the right edge.
    W.chunk = "tower_e"
    c = P(1935, 800, 14.6); body, top = octagon(c, 5.0), octagon(c, 5.45)
    W.prism(body, -7.5, 11.4, "ashlar", None); W.prism(top, 11.4, 13, "ashlar", "flags"); W.band(top, 12.75, .24, .28, True); W.band(octagon(c, 5.2), 11.1, .3, .3, True); W.band(octagon(c, 5.05), 5.8, .24, .3, True)
    for i in range(8):
        W.parapet([top[i], top[(i + 1) % 8]], 13, .8, 1.55, .5, .3, 1.8, .9, 70 + i); W.brackets([top[i], top[(i + 1) % 8]], 12.7, -1, .1, .8); W.quoins(body[i], body[i - 1] - body[i], body[(i + 1) % 8] - body[i], 3, 11, size=.8)


def hall():
    W.chunk = "terrace_n"
    A, B = P(722, 220, 8.6), P(1095, 402, 8.6); C, D = P(1185, 390, 7), P(1300, 60, 7)
    W.prism([A, B, C, D, P(780, -160, 7), P(640, 90, 7)], -1, 7, "ashlar", "dirt", topcol=(.10, .62, .5))
    W.parapet([A, B], 7, seed=81, ruin=.45); W.band([A, B], 6.6, .34, .2)
    W.post(P(722, 178, 9.9), -1, 9.9, 1.05); W.post(P(1097, 386, 9.6), 0, 9.6, 1.15, bands=(5.9, 3.0)); W.band([B, C], 7, .22, .25)
    W.ladder(P(1128, 402, 7.2) + T45 * .3, P(1128, 495, 2.4) + T45 * .8, .7, N45)
    rubble([P(1000, 330, 7), P(1080, 380, 7)], 7, 110, .7, 12, (.1, .42)); rubble([P(860, 240, 7), P(1110, 370, 7)], 7, 130, 1.4, 13, (.06, .3))
    for u, v, n in ((1000, 372, 60), (870, 262, 60), (905, 282, 50), (1055, 385, 40)):
        ivy(P(u, v, 7.2), T45, (0, 1, 0), 2.4, 1.2, n, IVY, .4, N45)
    ivy(P(975, 350, 7), T45, (0, -1, 0), 1.2, 4, 26, [(.45, .40, .08)], .35, N45); ivy(P(1080, 440, 6.5), T45, (0, -1, 0), 1.2, 5, 34, [(.42, .38, .08)], .35, N45)
    W.chunk = "hall"
    F0, F1 = at(P(757, 166, 7), 0), at(P(1195, 396, 7), 0); t = unit(F1 - F0); n = np.array([-t[2], 0, t[0]]); L = np.linalg.norm(F1 - F0); top = 44.
    s = lambda u: (u - 757) / (1195 - 757) * L
    W.arches(F0, F1, 6.8, top, [(s(903), s(1040), 14.4, 24.6, .55)], 1.0, n=n, stones=False)
    G0, G1 = F0 - n * 1., F1 - n * 1.
    W.arches(G0 + t * s(890), G0 + t * s(1052), 6.8, 25.5, [(s(922) - s(890), s(1012) - s(890), 13.6, 18.4, .5)], 11, n=n, stones=False)
    mid = lambda u: G0 + t * s(u)
    e = [mid(890) - n * 11, mid(1052) - n * 11]; W.quad("dark", [at(e[0], 6), at(e[1], 6), at(e[1], 20), at(e[0], 20)], [(0, 0)] * 4, (1, 1, 1), n)
    side = -n * 24
    W.quad("ashlar", [at(F1, 4), at(F1 + side, 4), at(F1 + side, top), at(F1, top)], [(0, 4), (24, 4), (24, top), (0, top)], (.95, .95, .95), t)
    W.quad("ashlar", [at(F0, 4), at(F0 + side, 4), at(F0 + side, top), at(F0, top)], [(0, 4), (24, 4), (24, top), (0, top)], (.95, .95, .95), -t)
    W.quad("flags", [at(F0, top), at(F1, top), at(F1 + side, top), at(F0 + side, top)], [(0, 0), (L, 0), (L, 24), (0, 24)], (1, 1, 1), UP)
    def block(a, b, y0, y1, d=24.):
        q = [F0 + t * a, F0 + t * b, F0 + t * b - n * d, F0 + t * a - n * d]; W.solid([at(k, y0) for k in q] + [at(k, y1) for k in q], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)])
    block(0, s(922), 4, top); block(s(1012), L, 4, top); W.solid([at(k, y) for y in (6, 20) for k in e], [(0, 1, 3, 2)])
    # Moulded orders of the portal.
    def order(p0, u0, u1, y0, spring, crown, z, w, col, out=.0):
        a, b = s(u0), s(u1); m, h = (a + b) / 2, (b - a) / 2; pts = []
        c = lambda k: spring + (crown - spring) * math.sqrt(max(0, 1 - ((k + z) / (1 + z)) ** 2)) / math.sqrt(1 - (z / (1 + z)) ** 2)
        for i in range(25):
            q = -math.cos(math.pi * i / 24); pts.append(at(p0 + t * (m + h * q), c(abs(q))) + n * out)
        for a, b in zip(pts, pts[1:]):
            W.beam("trim", a, b + (b - a) * .06, w, col)
    for i in range(4):
        k = i * 6; order(F0 - n * (.05 + i * .24), 900 + k, 1043 - k, 7, 14.4, 24.8 - i * .42, .55, .3, ((1.12, 1.1, 1.04) if i % 2 == 0 else (.8, .78, .74)))
    for i in range(3):
        order(G0 - n * (i * .2 - .12), 920 + i * 4, 1014 - i * 4, 7, 13.6, 18.6 - i * .28, .5, .26, ((1.1, 1.08, 1.02), (.75, .73, .7), (.95, .93, .88))[i])
    def shaft(p, y0, y1, w, col=(1.05, 1.03, .97)):
        W.tube([at(p, y0), at(p, (y0 + y1) / 2), at(p, y1)], [w, w, w], "trim", 10, col, 0); W.tube([at(p, y1 - .05), at(p, y1 + .3), at(p, y1 + .62)], [w, w * 1.35, w * 1.75], "trim", 10, col, 0); W.cbox("trim", at(p, y1 + .6), (w * 4, .28, w * 4), math.pi / 4, col, bottom=True); W.cbox("trim", at(p, y0), (w * 3.6, .5, w * 3.6), math.pi / 4, col)
        W.tube([at(p, y1 - .5), at(p, y1 - .36)], [w * 1.3, w * 1.3], "trim", 10, col, 0)
    for u, z, w in ((904, .05, .27), (911, .32, .24), (918, .6, .2), (1040, .05, .27), (1034, .35, .22)):
        shaft(F0 + t * s(u) - n * z + n * .1, 7, 13.7, w)
    for u in (920, 1015):
        shaft(G0 + t * s(u) + n * .12, 7, 12.9, .24)
    # Portcullis and the mourners behind it.
    for i in range(9):
        q = G0 + t * (s(924) + (s(1010) - s(924)) * i / 8) - n * 4; W.beam("wood", at(q, 14.4 + (i % 2) * .5), at(q, 19), .16, (.2, .16, .13))
    for y in (15.2, 16.4, 17.5):
        W.beam("wood", at(G0 + t * s(922) - n * 4, y), at(G0 + t * s(1012) - n * 4, y), .16, (.2, .16, .13))
    for u, v, h, g in ((812, 198, 2.6, .3), (834, 203, 1.9, -.2), (1036, 342, 2.6, -.5)):
        W.statue(P(u, v, 7), h * 1.15, g, (1.3, 1.28, 1.2))
    W.statue(F0 + t * s(972) - n * 4.5 + UP * 7, 2.7, -.5, (.6, .58, .54)); W.statue(F0 + t * s(990) - n * 5.6 + UP * 7, 2.9, -.3, (.6, .58, .54))
    ivy(F0 + t * s(925) - n * .7 + UP * 13.4, t, (0, -1, 0), 1.7, 6.4, 170, IVY, .42, n); ivy(F0 + t * s(944) - n * 2.4 + UP * 12.5, -n, (0, -1, 0), 2.4, 5.5, 110, IVY, .42, t)
    # Openings, niche with a saint.
    def hole(u, y, w, h, bars=False):
        q = F0 + t * s(u) + n * .03; a = at(q, y) - t * w / 2; W.quad("dark", [a, a + t * w, a + t * w + UP * h, a + UP * h], [(0, 0)] * 4, (1, 1, 1), n)
        for o in (-.09, w):
            W.box("trim", a + t * o - n * .02, t * .09, n * .09, UP * h, (.8, .78, .73))
        W.box("trim", a - t * .1 + UP * h - n * .02, t * (w + .2), n * .12, UP * .16, (1.05, 1.03, .98)); W.box("trim", a - t * .1 - UP * .14 - n * .02, t * (w + .2), n * .16, UP * .14, (1.05, 1.03, .98))
        if bars:
            for i in range(4):
                W.beam("wood", a + t * w * (i + .5) / 4 + n * .05, a + t * w * (i + .5) / 4 + n * .05 + UP * h * R.uniform(.7, 1), w / 4.6, (.45, .30, .25), .05)
    hole(1118, 14., .95, 1.9); hole(1110, 22.6, .35, 1.6); hole(849, 20.4, .9, 1.7, True); hole(945, 24.9 - 1.6, .4, .45); hole(1112, 30, .9, 2.)
    q = G0 + t * s(968) + n * .06 + UP * 20.2
    for o, w in ((-.62, .16), (.46, .16)):
        W.box("trim", q + t * o, t * w, n * .22, UP * 3.2, (1.05, 1.03, .97))
    W.box("trim", q - t * .7, t * 1.4, n * .3, UP * .2, (1.1, 1.08, 1.02)); W.box("trim", q - t * .7 + UP * 3.2, t * 1.4, n * .26, UP * .22, (1.1, 1.08, 1.02)); W.quad("dark", [q - t * .5, q + t * .5, q + t * .5 + UP * 3.2, q - t * .5 + UP * 3.2], [(0, 0)] * 4, (1, 1, 1), n); W.statue(q + UP * .15 - n * .02, 2.3, math.atan2(n[0], n[2]))
    for u, y in ((944, 22.3), (1002, 21.1)):
        q = G0 + t * s(u) + n * .02 + UP * y; W.quad("dark", [q, q + t * .42, q + t * .42 + UP * .42, q + UP * .42], [(0, 0)] * 4, (1, 1, 1), n)
    hi = [(2.1, 16.2), (1.55, 23.), (1.0, 31.), (.7, 40.)]
    for u, st in ((798, hi), (884, hi), (1068, hi), (1156, hi)):
        buttress(F0 + t * s(u), t, n, 1.45, 5 if u > 1100 else 6.8, st)
    buttress(F1 - t * .72, t, n, 1.45, 4, hi)
    for i in range(6):
        buttress(F1 - n * (1.0 + i * 4.3), n, t, 1.5, 4, [(1.8, 13.5 + i % 2), (1.3, 21.), (.8, 33.)], (.95, .95, .96))
    W.band([F0, F1], 33, .3, .3); W.band([F1, F1 + side], 27, .3, .3)
    W.quoins(F0, t, -n, 6.8, top)
    ivy(F0 + t * s(1137) + n * 2.2 + UP * 9.6, t, (0, -1, 0), 1.3, 5, 100, IVY, .4, n)
    # Darker wing to the left with its corner shaft.
    a = F0 - t * .4 - n * .8; b = a - t * 13
    W.prism([a, b, b - n * 14, a - n * 14], 0, 40, "ashlar", "flags", (.85, .85, .87))
    buttress(a - t * .6, t, n, 1.1, 6.8, [(1.0, 16.8), (.75, 23.5), (.5, 32)]); buttress(b + t * .8, t, n, 1.3, 0, [(1.2, 12), (.8, 21)])


def middle():
    """Lower terrace, upper paved yard, both garden stairs."""
    W.chunk = "terrace_e"
    p1, p2, p3 = P(1105, 508, 3.9), P(1207, 530, 4.6), P(1150, 575, 4.6); p4 = P(1213, 640, 2.7); a, b = P(1212, 640, 2.4), P(1279, 677, 2.4); q1, q2 = P(1322, 668, 4.6), P(1382, 636, 4.6)
    W.prism([P(1090, 440, 2.4), p1, p2, p3, p4, a, b, q1, q2, P(1500, 640, 5), P(1480, 520, 5), P(1180, 400, 5)], -1, 2.4, "ashlar", "dirt", topcol=(.25, .45, .5))
    k = dict(high=1.7)
    W.parapet([p1, p2], 2.4, seed=91, ruin=.6, **k); W.parapet([p3, p2], 2.4, seed=92, ruin=.4, **k); W.parapet([p3, p4], 2.4, seed=93, ruin=.55, **k); W.parapet([b + np.array([.3, 0, .1]), q1], 2.4, seed=94, ruin=.3, **k); W.parapet([q1, q2], 2.4, seed=95, ruin=.2, **k)
    W.post(p2, 0, 4.7, 1.05); W.post(p3, 0, 4.7, 1.1, bands=(1.5,)); W.post(q1, 0, 4.7, 1.05); W.post(q2, 2.4, 4.7, 1.)
    W.stair(a, b, P(1194, 762, 0), P(1121, 722, 0), 17)
    slabs([P(k, l, 2.4) for k, l in ((1215, 625), (1290, 588), (1385, 640), (1330, 678), (1285, 670))], 2.4, 1.3, col=(.52, .45, .36), seed=3)
    rubble([P(1180, 520, 2.4), P(1240, 560, 2.4), P(1230, 600, 2.4)], 2.4, 130, 1.3, 14, (.05, .25)); rubble([P(1390, 625, 2.4), P(1420, 640, 2.4)], 2.4, 40, .4, 15, (.15, .4))
    e = trace([(1168, 420), (1260, 468), (1350, 513), (1437, 557), (1502, 592)], 5)
    W.prism(e + [P(1720, 470, 5), np.array([75, 0, 5.]), np.array([75, 0, -75.]), np.array([12, 0, -75.]), P(1150, 380, 5)], -1, 5, "ashlar", "dirt", topcol=(.12, .62, .5))
    W.band(e[:3], 5, .22, .14); W.stair(P(1348, 518, 5), P(1431, 562, 5), P(1373, 628, 2.4), P(1296, 586, 2.4), 17)
    W.post(P(1357, 508, 5.7), 2.4, 5.8, .75); W.post(P(1436, 550, 5.7), 2.4, 5.8, .75)
    W.fence(trace([(1250, 462), (1298, 487), (1343, 510)], 5.1), 1.1); W.fence(trace([(1440, 560), (1482, 582)], 5.1), 1.1)
    slabs([P(k, l, 5) for k, l in ((1350, 500), (1435, 455), (1500, 480), (1500, 530), (1440, 548))], 5, 2.2, col=(.62, .58, .42), seed=5)
    slabs([P(k, l, 5) for k, l in ((1600, 400), (1700, 350), (1720, 420), (1620, 470))], 5, 1.5, col=(.5, .47, .36), seed=6)
    W.chunk = "garden"
    B, C = P(1322, 735, 5), P(1615, 898, 5)
    W.prism([B, C, P(1700, 860, 5), P(1800, 800, 5), P(1500, 612, 5), P(1326, 703, 5)], -1, 5, "ashlar", "dirt", topcol=(.18, .22, .5))
    W.parapet([B, C], 5, .5, .5, .7, .05, seed=96); W.parapet([P(1326, 703, 5), P(1440, 648, 5)], 5, .3, .3, .5, .05, seed=97)
    W.fence(trace([(1362, 752), (1420, 783), (1480, 816)], 5.5), .95); W.fence(trace([(1330, 702), (1380, 678), (1440, 650)], 5.3), 1.)
    W.post(P(1316, 684, 8.6), 0, 8.6, 1.05, bands=(4.4, 1.9)); buttress(at(P(1362, 757, 5), 0), T45, N45, 1.7, 0, [(1.3, 3.6)])
    slabs([P(k, l, 5) for k, l in ((1390, 690), (1440, 665), (1610, 755), (1600, 800), (1565, 825), (1395, 740))], 5, .75, col=(.66, .61, .42), seed=9)
    slabs([P(k, l, 5) for k, l in ((1400, 660), (1470, 640), (1480, 690), (1400, 710))], 5, 1.0, col=(.66, .61, .42), seed=10)
    rubble([P(1370, 740, 5), P(1500, 800, 5), P(1620, 860, 5)], 5, 260, 1.6, 16, (.05, .2), "clod"); rubble([P(1450, 680, 5), P(1640, 800, 5)], 5, 200, 1.6, 17, (.05, .18), "clod")
    tent(P(1628, 800, 5), P(1672, 828, 5), P(1690, 800, 5), P(1650, 778, 5), 5, 1.4, 2.3, .4, rag=.9)


def keep():
    """High terrace with the great octagonal tower, aqueduct behind it."""
    W.chunk = "terrace_k"; f = 16.5
    A, B = P(1497, 480, 18.1), P(1850, 664, 18.1); C, E = P(1670, 368, 18.1), B + unit(np.array([1., 0, -1.])) * 24
    W.prism([A, B, E, E + np.array([10, 0, -30.]), C + np.array([0, 0, -8.]), C], 0, f, "ashlar", "flags")
    W.parapet([A, B], f, seed=101, ruin=.65, corbels=1); W.parapet([A, C], f, seed=102, ruin=.1); W.parapet([B, E], f, seed=103, ruin=.4, corbels=1)
    W.post(P(1500, 432, 20), 4, 20., 1.35, bands=(15.6, 12.2)); m = A + (B - A) * .40; W.post(m, 4, 19.6, 1.35, bands=(14.4, 9.6)); W.post(B, 4, 19.8, 1.5, bands=(14.6,)); W.post(P(1581, 382, 19.4), f, 19.4, 1.1)
    t = unit(at(B - A, 0)); n = np.array([-t[2], 0, t[0]]); W.band([A, B], 11., .36, .3, col=(.85, .84, .74)); L = np.linalg.norm(B - A)
    for u in (1542, 1620, 1700, 1782):
        q = A + t * (u - 1497) / (1850 - 1497) * L + n * .04; q = at(q, 13.4)
        W.quad("dark", [q, q + t * .5, q + t * .5 + UP * 1.1, q + t * .25 + UP * 1.45, q + UP * 1.1], [(0, 0)] * 5, (1, 1, 1), n)
        for o in (-.14, .5):
            W.box("trim", q + t * o, t * .14, n * .09, UP * 1.1, (1.0, .98, .92))
        ivy(q + t * .55 + UP * .9, t, (0, -1, 0), .6, 2.1, 22, IVY, .3, n)
    q = A + t * (1568 - 1497) / (1850 - 1497) * L + n * .3; W.ladder(at(q, f + .6), at(q + n * .5, 11.), .8, t); W.ladder(at(q + n * .5, 11.), at(q + n * 1.2, 5), .8, t)
    for u, h in ((1700, 2.4), (1720, 3.2), (1738, 2.2)):
        ivy(A + t * (u - 1497) / (1850 - 1497) * L + n * .35 + UP * 18, t, (0, -1, 0), 1., h, 60, IVY, .4, n)
    ax, az = P(1620, 462, f), P(1740, 490, f)
    W.band(trace([(1590, 478), (1655, 444), (1740, 492)], f), f, .35, .12, col=(.75, .73, .65)); W.band(trace([(1520, 470), (1840, 640)], f), f, .7, .06, col=(.8, .78, .7))
    slabs([P(k, l, f) for k, l in ((1600, 480), (1655, 450), (1740, 495), (1860, 495), (1960, 540), (1960, 560), (1860, 610), (1780, 600))], f, .7, col=(.62, .57, .43), seed=12)
    c = np.array([41.85, 0, 11.]); g = (.92, .9, .84)
    for ap, y in ((7.2, .3), (6.8, .6), (6.3, .95)):
        W.prism(octagon(c, ap), f, f + y, "trim", "trim", g, g)
    W.chunk = "tower_k"
    body = octagon(c, 5.55); W.prism(body, f, 47, "ashlar", "flags", batter=.12)
    for y, o in ((22.0, .24), (29.6, .28), (38.4, .32), (43.2, .4)):
        W.band(octagon(c, 5.62), y, o, .3, True, (1.08, 1.06, 1.)); W.band(octagon(c, 5.6), y - .28, o * .6, .28, True, (.85, .83, .78)); W.band(octagon(c, 5.6), y + .3, o * .5, .22, True, (.95, .93, .88))
    for i in range(8):
        W.quoins(body[i], body[i - 1] - body[i], body[(i + 1) % 8] - body[i], f + 1, 43, size=.85); W.brackets([body[i], body[(i + 1) % 8]], 43.4, -1, .1, .8)
    q = np.array([body[3][0], 0, 0.]); d = unit(body[2] - body[3]); o = np.array([-d[2], 0, d[0]]) * -1; o = o if np.dot(o, body[3] - c) > 0 else -o; p = (body[2] + body[3]) / 2
    for y, h in ((26, 1.2), (35.4, 1.3)):
        W.quad("dark", [at(p, y) + o * .1 - d * .18, at(p, y) + o * .1 + d * .18, at(p, y + h) + o * .1 + d * .18, at(p, y + h) + o * .1 - d * .18], [(0, 0)] * 4, (1, 1, 1), o)
    ivy(at(body[2], f + 7) + o * .1, d, (0, -1, 0), 1.6, 6.5, 190, IVY, .42, o); ivy(at(body[1], f + 4), (1, 0, 0), (0, -1, 0), 1.2, 3.8, 60, IVY, .42, np.array([.7, 0, .7])); ivy(at(body[4], f + 6), d, (0, -1, 0), 1.4, 5.6, 80, IVY, .42, o)
    W.chunk = "terrace_k"
    W.stair(P(1862, 440, f + 3.), P(1905, 418, f + 3.), P(1950, 462, f), P(1890, 492, f), 12, "wood", (.30, .26, .22))
    for u, v, h in ((1562, 470, 2.), (1621, 508, 2.9), (1703, 482, 2.6), (1660, 545, 2.6), (1818, 540, 2.7), (1762, 575, 1.4), (1900, 600, 2.4), (1625, 478, 2.4), (1590, 440, 1.4), (1674, 420, 2.3), (1640, 420, 1.2), (1845, 625, 1.4)):
        stake(P(u, v, f), h * .8, RUST, 90)
    for _ in range(330):
        p = P(R.uniform(1530, 1930), R.uniform(440, 640), f); k = R.uniform(.6, 1.2)
        if inside(p, [A, B, E, C]):
            W.leaf(p + UP * .09, UP + np.array([R.gauss(0, .15), 0, R.gauss(0, .15)]), R.uniform(.3, .7), 2, tuple(z * k for z in R.choice(RUST)))
    tent(P(1775, 595, f), P(1866, 598, f), P(1880, 560, f), P(1792, 548, f), f, 1.5, 3.1, .25, rag=.12)
    rubble([P(1540, 480, f), P(1700, 580, f), P(1840, 640, f)], f, 170, .9, 18, (.06, .3))
    # Aqueduct with a timber gallery on it.
    W.chunk = "aqueduct"
    k = P(1440, 465, 5); t, n = T45, N45; p0 = at(k - t * 12, 0); d = 4.25; holes = [(2.6, 8.7, 28.3, 32., 0), (12, 18.15, 28.3, 32.2, 0), (21.2, 29.7, 28.3, 32.6, 0)]
    W.arches(p0 - t * 9, p0 + t * 31, 4, 35, [(h[0] + 9, h[1] + 9, *h[2:]) for h in holes], d, True, n=n)
    W.quad("flags", [at(p0 - t * 9, 35), at(p0 + t * 31, 35), at(p0 + t * 31 - n * d, 35), at(p0 - t * 9 - n * d, 35)], [(0, 0), (40, 0), (40, d), (0, d)], (1, 1, 1), UP)
    for a, b in ((-9, 2.6), (8.7, 12), (18.15, 21.2)):
        r = [p0 + t * a, p0 + t * b, p0 + t * b - n * d, p0 + t * a - n * d]
        for y in (28.1, 20.8, 11.):
            for o, h, e, z in ((.3, .3, 0, 1.08), (.2, .28, -.28, .85), (.12, .25, -.53, .95)):
                W.band(r, y + e, o, h, True, (z, z * .98, z * .92))
        for c0, u, v in ((r[0], t, -n), (r[1], -t, -n), (r[2], -t, n)):
            W.quoins(c0, u, v, 5, 28, size=1.0)
        W.solid([at(q, 4) for q in r] + [at(q, 35) for q in r], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
    for i in range(26):
        a = p0 + t * (6 + i * .98) + n * .02
        if i % 2 == 0:
            W.beam("wood", at(a - n * .3, 34.2), at(a + n * .85, 34.2), .24, DARKWOOD); W.beam("wood", at(a + n * .75, 34.1), at(a + n * .75, 33.2), .13, DARKWOOD)
        for j in range(3):
            q = a + t * j * .33 + n * .35; k = R.uniform(.7, 1.15); W.beam("wood", at(q, 34.4), at(q, 37.2 + R.uniform(-.1, .1)), .3, tuple(z * k for z in (.36, .29, .24)), .07)
    for y in (34.45, 36., 37.2):
        W.beam("wood", at(p0 + t * 5.5 + n * .5, y), at(p0 + t * 31 + n * .5, y), .2, DARKWOOD, .24)
    e = lambda s, o, y: at(p0 + t * s - n * o, y)
    W.tiles(e(5.5, 2.6, 39.6), e(31, 2.6, 39.6), e(31, -.95, 37.2), e(5.5, -.95, 37.2), "slate", solid=False); W.tiles(e(20.4, .2, 38.3), e(26, .2, 38.3), e(26, -2.4, 35.9), e(20.4, -2.4, 35.9), "board", .0, solid=False)
    for s in (20.6, 25.8):
        W.beam("wood", e(s, -2.2, 35.9), e(s, -.4, 34.6), .16, DARKWOOD)
    # Timber loft at the right edge.
    W.chunk = "terrace_k"
    a = P(1870, 372, f + 3.4); W.prism([a, a + np.array([9, 0, 0]), a + np.array([9, 0, -6]), a + np.array([0, 0, -6])], f + 3.2, f + 6.4, "wood", None, (.3, .26, .22), solid=False)
    W.tiles(a + np.array([0, 5.4, -3.5]), a + np.array([10, 5.4, -3.5]), a + np.array([10, 3., .9]), a + np.array([-.8, 3., .9]), "slate", solid=False)
    for i in range(5):
        q = a + np.array([i * 2., 0, .5]); W.beam("wood", at(q, f), at(q, f + 6.2), .2, BOARD)


def houses():
    W.chunk = "houses"
    d = lambda u, v: at(P(u, v, 0) - P(0, 0, 0), 0)
    W.gable(P(520, 430, 3.2), P(597, 474, 3.2), d(218, -125), 2.0, -.5)
    W.gable(P(492, 548, 3.), P(612, 516, 3.), d(130, 92), 2.4, -.5)
    W.tiles(P(668, 543, 4.7), P(724, 520, 4.7), P(757, 576, 2.7), P(702, 592, 2.7)); W.prism([P(675, 560, 3.), P(722, 535, 3.), P(750, 575, 3.), P(705, 590, 3.)], -.5, 2.8, "ashlar", None, (.7, .7, .7))
    W.tiles(P(690, 640, 2.4), P(735, 612, 2.4), P(778, 662, .9), P(725, 690, .9), "clay"); W.prism([P(690, 660, 1.4), P(735, 632, 1.4), P(765, 660, 1.), P(722, 685, 1.)], -.5, 1., "ashlar", None, (.6, .6, .6))
    W.gable(P(128, 382, 1.4), P(240, 446, 1.4), d(-240, 138), 2.6, -6.5)
    W.gable(P(585, 168, 7.4), P(662, 212, 7.4), d(75, -43), 2.2, 0)
    W.tiles(P(1160, 888, 4.4), P(1262, 938, 4.4), P(1302, 920, 3.2), P(1200, 868, 3.2))
    W.chunk = "sheds"
    lo, lo2, hi, hi2 = P(762, 407, 4.9), P(950, 478, 4.9), P(862, 340, 7.), P(1037, 400, 7.)
    W.tiles(hi, hi2, lo2, lo, "slate", .04); W.tiles(P(905, 430, 6.1), P(960, 452, 6.1), P(945, 480, 5.), P(888, 462, 5.), "board", 0, solid=False)
    s = unit(at(lo2 - lo, 0)); o = unit(at(lo - hi, 0)); y = 2.5
    fl = [at(lo, 0) - o * .5 + s * .4, at(lo2, 0) - o * .5 - s * .4, at(hi2, 0) - s * .4, at(hi, 0) + s * .4]; n = 34
    for i in range(n):
        a, b = fl[0] + (fl[1] - fl[0]) * (i + .5) / n, fl[3] + (fl[2] - fl[3]) * (i + .5) / n; W.beam("wood", at(a, y), at(b, y), .33, tuple(z * R.uniform(.7, 1.1) for z in BOARD), .08)
    W.solid([at(q, y) for q in fl], [(0, 1, 2, 3)])
    for i in range(7):
        q = fl[0] + (fl[1] - fl[0]) * i / 6; W.beam("wood", at(q, -.2), at(q, 5.1), .26, DARKWOOD)
        q = fl[3] + (fl[2] - fl[3]) * i / 6; W.beam("wood", at(q, -.2), at(q, 6.7), .26, DARKWOOD)
    for i in range(5):
        q = fl[1] + (fl[2] - fl[1]) * i / 4; W.beam("wood", at(q, -.2), at(q, 5.1 + i * .4), .26, DARKWOOD)
    for a, b in ((fl[0], fl[1]), (fl[1], fl[2])):
        for h in (2.35, 3.0, 3.5):
            W.beam("wood", at(a, h), at(b, h), .16, DARKWOOD, .26)
        L = np.linalg.norm(b - a); m = int(L / .3)
        for i in range(m):
            W.beam("wood", at(a + (b - a) * i / m, 2.4), at(a + (b - a) * i / m, 3.5), .24, tuple(z * R.uniform(.55, .9) for z in BOARD), .05)
    W.beam("wood", at(fl[1], .2), at(fl[2], 2.4), .18, DARKWOOD); W.beam("wood", P(1000, 575, 0), at(fl[1], 2.6), .24, DARKWOOD)
    lo, lo2, hi, hi2 = P(1352, 884, 2.9), P(1480, 957, 2.9), P(1437, 820, 4.7), P(1568, 892, 4.7)
    W.tiles(hi, hi2, lo2, lo, "slate", .015); s = unit(at(lo2 - lo, 0)); o = unit(at(lo - hi, 0))
    fl = [at(lo, 0) - o * .4 + s * .3, at(lo2, 0) - o * .4 - s * .3, at(hi2, 0) - s * .3, at(hi, 0) + s * .3]
    for i in range(5):
        q = fl[0] + (fl[1] - fl[0]) * i / 4; W.beam("wood", at(q, -.2), at(q, 3.), .24, DARKWOOD)
    for i in range(4):
        q = fl[0] + (fl[3] - fl[0]) * i / 3; W.beam("wood", at(q, -.2), at(q, 3. + i * .58), .24, DARKWOOD)
    for h in (.4, .8, 1.2):
        W.beam("wood", at(fl[0] + (fl[1] - fl[0]) * .25, h), at(fl[1], h), .1, BOARD, .36)
    W.cbox("wood", at(fl[0] + (fl[1] - fl[0]) * .15, 0), (2, .8, 1.), .8, BOARD, solid=True); W.quad("cloth", [at(fl[0], .1) + s * .4, at(fl[0], .1) + s * 4 - o, at(fl[0], .5) + s * 4 - o * 3, at(fl[0], .5) + s * .4 - o * 2], [(0, 0), (1, 0), (1, 1), (0, 1)], (.45, .37, .2), UP)
    tent(P(1312, 905, 0), P(1335, 908, 0), P(1362, 868, 0), P(1340, 850, 0), 0, .3, 2., .3, rag=.4); tent(P(1118, 632, 0), P(1140, 628, 0), P(1105, 600, 0), P(1078, 602, 0), 0, .8, 2.7, .35, rag=.5)
    # Slate roof of the store outside the wall, seen under the round tower.
    W.tiles(P(505, 742, 1.6), P(605, 805, 1.6), P(515, 868, -1.6), P(410, 800, -1.6), "slate", .02)
    W.prism([P(430, 800, -1.6), P(515, 855, -1.6), P(600, 812, 0), P(520, 760, 0)], -7, -1.7, "wood", None, (.3, .26, .22))
    for i in range(6):
        a, b = P(515, 858, -1.7), P(600, 805, -1.7); W.beam("wood", at(a, -6 + i * .75), at(b, -6 + i * .75), .12, DARKWOOD, .5)
    W.tiles(P(680, 1062, -4), P(712, 1035, -4), P(748, 1062, -5.6), P(718, 1090, -5.6), "board", .0)


def far_walls():
    W.chunk = "far"
    out, inn = trace([(-160, 412), (0, 334), (120, 278), (240, 218), (330, 172)], 6.6), trace([(-160, 482), (0, 404), (120, 346), (240, 288), (345, 236)], 6.6)
    W.prism(out + inn[::-1], -7, 5); W.parapet(out, 5, seed=111, ruin=.35, corbels=-1); W.parapet(inn, 5, seed=112, ruin=.6, high=1.2, corbels=1); rubble([P(60, 345, 5), P(300, 235, 5)], 5, 160, .9, 21)
    for u, v, y in ((38, 338, 0), (48, 330, 0), (30, 330, 0), (40, 330, .7), (52, 338, 0)):
        W.barrel(P(u, v, 5) + UP * y, lying=.6, h=1.1)
    b = trace([(236, 25), (430, 133), (560, 30), (365, -75)], 8.6); W.prism(b, -5, 7); W.parapet(b[:2], 7, seed=113, ruin=.8, corbels=1); W.parapet([b[1], b[2]], 7, seed=114, ruin=.5, corbels=1); W.parapet([b[0], b[3]], 7, seed=115, ruin=.4); W.parapet([b[3], b[2]], 7, seed=116, ruin=.3)
    W.post(P(236, 14, 9.6), -5, 9.6, 1.2, bands=(4.6, 1.6)); W.post(P(556, 16, 9.6), 0, 9.6, 1.1); rubble([P(300, 40, 7), P(470, 50, 7)], 7, 170, 2., 22, (.1, .5))
    W.prism(trace([(560, 95), (640, 135), (780, 60), (700, 15)], 6), -2, 5); W.parapet(trace([(560, 60), (660, 5)], 6.6), 5, seed=117, ruin=.6); rubble([P(600, 80, 5), P(660, 60, 5)], 5, 90, 1.5, 23)
    # What lies outside the picture, so the wide view does not end in a void.
    a = trace([(-160, 412), (-700, 690)], 6.6); c = trace([(-160, 482), (-700, 760)], 6.6); W.prism(a + c[::-1], -7, 5); W.parapet(a, 5, seed=118, solid=False); W.parapet(c, 5, seed=119, solid=False)


def rocks():
    W.chunk = "rocks"; g = -6.2
    lit, dim = (1.5, 1.46, 1.36), (1.05, 1.03, 1.)
    # u, top, base on the pixel grid, width in metres, colour
    for i, (u, v, base, w, c, s) in enumerate(((472, 525, 905, 2.5, lit, 3), (443, 632, 935, 3.6, lit, 4), (494, 560, 890, 2.2, lit, 3), (400, 700, 985, 3.2, dim, 4), (372, 790, 1050, 3., dim, 4), (500, 650, 900, 2., lit, 2),
            (255, 664, 905, 2.4, dim, 3), (225, 742, 915, 1.6, dim, 2), (213, 815, 990, 3., dim, 4), (120, 795, 1060, 2.4, dim, 2), (112, 868, 1110, 4., dim, 5), (175, 875, 1040, 3., dim, 4), (270, 858, 1035, 3., dim, 4), (312, 815, 1000, 2.6, dim, 4), (345, 765, 930, 2.4, dim, 3),
            (240, 930, 1130, 3.4, dim, 4), (320, 945, 1130, 3., dim, 4), (180, 965, 1150, 3.6, dim, 4), (420, 890, 1090, 3., dim, 4), (500, 855, 1030, 2., dim, 3), (533, 862, 1050, 2., dim, 3), (553, 908, 1100, 2., dim, 3),
            (470, 912, 1150, 2.4, lit, 4), (440, 990, 1160, 2.4, dim, 3), (485, 1025, 1210, 3., lit, 4), (575, 1060, 1200, 1.8, lit, 2), (520, 985, 1150, 2.4, dim, 3), (380, 1010, 1190, 3., dim, 4), (110, 985, 1190, 3.6, dim, 4), (960, 1008, 1200, 2.4, lit, 3), (985, 1035, 1190, 1.6, lit, 2))):
        p = P(u, base, g); h = (base - v) / 16.33; W.rock(p, h, w * 1.45, (R.uniform(-.02, .07), 0), i + 5, c, s, taper=.66)
    W.rock(P(20, 1195, g), 16.5, 15, (.02, 0), 77, lit, 1, taper=.16, parts=1); W.rock(P(75, 1215, g), 8., 9, (0, 0), 78, lit, 1, taper=.4, parts=1); W.rock(P(-10, 1215, g), 11., 9, (0, 0), 79, lit, 1, taper=.4, parts=1)
    for i, (u, v, base, w, c, s) in enumerate(((460, 52, 235, 1.8, lit, 1), (516, 50, 250, 2., lit, 2), (538, 75, 250, 1.8, lit, 2), (490, 128, 240, 2.2, lit, 2), (565, 128, 225, 2., lit, 2), (592, 138, 235, 2.6, lit, 1), (540, 130, 262, 1.8, lit, 2), (530, 228, 262, 1.6, lit, 1))):
        W.rock(P(u, base, -2), (base - v) / 16.33, w * 1.4, (.06, 0), i + 90, c, s, taper=.75)
    for i, (u, v, w) in enumerate(((120, 45, 4), (145, 60, 3), (105, 65, 3), (165, 30, 5), (205, 45, 8), (95, 80, 3), (60, 30, 5), (30, 55, 4), (20, 850, 5), (60, 860, 4), (45, 885, 4), (70, 905, 3), (120, 30, 3), (1150, 1105, 6), (1195, 1100, 5), (700, 1010, 4), (630, 1040, 3), (600, 1010, 3))):
        W.boulder(P(u, v, -1.5 if v < 200 else -5.5), (w, w * .8, w), i + 40, (.8, .76, .7) if u not in (1195,) else lit)
    W.boulder(P(1155, 1075, -2), (3.4, 4.5, 3), 91, dim); W.boulder(P(1190, 1080, -2.4), (3.4, 5.4, 3), 92, lit)


def trees():
    W.chunk = "trees"
    bone, dark = (1.15, 1.05, .92), (.8, .74, .66)
    def dead(p, d, length, w, seed, level=4, wild=.2, col=bone, solid=True):
        W.r = random.Random(seed); W.branch(np.asarray(p, float), np.asarray(d, float), length, w, level, wild, col)
        if solid:
            for i in range(9):
                g = i * .7 + W.r.random() * .5; q = np.asarray(p, float); e = np.array([math.cos(g), 0, math.sin(g)]); f = np.array([-e[2], 0, e[0]]) * W.r.uniform(-.8, .8) * w
                W.tube([q + e * w * .4 + UP * w * 1.5, q + e * w * 1.05 + UP * w * .55, q + e * w * 1.9 + f * .4 + UP * w * .16, q + e * w * 3.1 + f - UP * w * .12], [w * .5, w * .42, w * .27, w * .1], "bark", 7, col, .2)
        if solid:
            W.cbox_solid(np.asarray(p, float) - UP * .3, w * 1.7, length * .5)
    b = P(805, 570, 0)
    # Trunk leans left, then three limbs part from it as in the picture.
    k1, k2, k3 = b + np.array([-.55, 1.5, 0]), b + np.array([.1, 3.2, -.2]), b + np.array([1.5, 4.6, -.4])
    W.r = random.Random(2); W.tube([b - UP * .4, k1, k2, k3], [1.25, .95, .78, .62], "bark", 11, bone, .22); W.cbox_solid(b - UP * .3, 1.7, 4)
    for i in range(10):
        g = i * .63 + W.r.random() * .4; e = np.array([math.cos(g), 0, math.sin(g)]); f = np.array([-e[2], 0, e[0]]) * W.r.uniform(-1, 1); l = W.r.uniform(2.2, 4.2)
        W.tube([b + e * .5 + UP * 1.5, b + e * 1.2 + UP * .6, b + e * l * .65 + f * .4 + UP * .2, b + e * l + f - UP * .15], [.55, .45, .27, .1], "bark", 7, bone, .22)
    for q, d, l, w, seed in ((k3, (.75, 1.1, -.2), 14, .64, 21), (k3, (1.0, .22, .1), 13., .5, 22), (k2, (-.5, 1, .1), 13, .54, 23), (k1, (-1, .5, 0), 14., .58, 24), (k2, (-1, .8, .1), 12., .46, 25), (k3, (.2, 1, .2), 9.5, .45, 26), (k2, (.5, .1, .7), 5.5, .3, 27)):
        dead(q, d, l, w, seed, 3, .15, bone, False)
    c = P(325, 440, -3.5); dead(c, (-.1, 1, 0), 9, 1.15, 41, 2, .15, dark)
    for d, l, w, seed in (((.8, .8, 0), 9, .55, 43), ((-.9, .7, 0), 9, .55, 44), ((.2, 1, .2), 9, .5, 51), ((-.4, 1, -.1), 9, .45, 52), ((.9, .3, .3), 7, .36, 53), ((-.8, .3, .4), 7, .36, 54)):
        dead(c + UP * W.r.uniform(2.5, 5), d, l, w, seed, 3, .2, dark, False)
    dead(P(405, 285, -2), (.05, 1, 0), 14, .62, 45, 3, .13, bone); dead(P(385, 280, -2), (-.35, 1, 0), 12, .5, 46, 3, .15, bone); dead(P(290, 330, -2), (.3, 1, 0), 9, .42, 47, 3, .17, dark); dead(P(410, 270, 3), (.6, 1, 0), 9, .4, 55, 3, .16, bone, False); dead(P(400, 270, 5), (-.7, .9, 0), 8, .34, 56, 3, .17, bone, False)
    dead(P(860, 1130, -5.5), (.1, 1, 0), 5, .2, 48, 3, .2); dead(P(945, 1110, -5.5), (-.3, 1, 0), 6, .18, 49, 3, .2); dead(P(1845, 65, 45), (.1, 1, .2), 5, .16, 50, 3, .2, solid=False)
    W.r = random.Random(5)
    W.chunk = "leaves"
    def tree(base, y, crown, size, n, cols, cell=0, card=.62):
        p, c = P(*base, y), np.asarray(crown, float); white = (1.9, 1.9, 1.8)
        W.branch(p, c - p, np.linalg.norm(c - p) * 1.25, .15, 2, .08, white, .1)
        W.crown(c, size, n, cell, cols, card); W.cbox_solid(p, .35, 3)
    a = P(1470, 694, 5); tree((1470, 694), 5, a + UP * 4.6, (3.4, 2.9, 3.0), 3600, GOLD); W.crown(a + np.array([-2.9, 2.6, -.3]), (1.5, 1.1, 1.4), 800, 0, GOLD, .55)
    a = P(1705, 832, 5); tree((1705, 832), 5, a + UP * 4.4, (3.2, 3.1, 3.0), 3600, GOLD); W.crown(a + np.array([-1.2, 3.0, .7]), (1.7, 1.2, 1.4), 900, 0, GOLD, .55)
    for u, v, y, s, n, c, cell in ((1482, 706, 5, 1.7, 900, GOLD, 1), (1450, 700, 5, 1.1, 400, AMBER, 1), (1585, 766, 5, 1.35, 700, GOLD, 1), (1562, 757, 5, .9, 300, AMBER, 1), (1612, 780, 5, .8, 260, GOLD, 1),
            (1210, 500, 2.4, 1.9, 1000, AMBER, 1), (1180, 500, 2.4, 1.3, 500, AMBER, 1), (1255, 520, 2.4, 1.4, 650, AMBER, 1), (1300, 553, 2.4, 1.5, 750, GOLD, 1), (1272, 560, 2.4, .8, 260, GOLD, 1), (1240, 470, 5, 1.2, 420, AMBER, 1),
            (1380, 470, 5, 1.6, 700, AMBER, 1), (1350, 365, 5, 1.4, 450, AMBER, 1), (1322, 420, 5, 1.1, 360, AMBER, 1), (1500, 370, 5, 2., 800, AMBER, 1), (1515, 420, 5, 1.8, 700, AMBER, 1), (1650, 340, 5, 2.2, 900, AMBER, 1)):
        W.crown(P(u, v, y) + UP * s * .6, (s * 1.25, s * .95, s * 1.2), int(n * 1.3), cell, c, .5)
    for u, v, y, h, s, n in ((1268, 445, 5, 3.0, 2.3, 1700), (1520, 330, 5, 8., 2.6, 1500), (1512, 300, 5, 4.5, 2.4, 1200), (1660, 330, 5, 7.5, 2.8, 1500), (1645, 345, 5, 4., 2.6, 1200)):
        tree((u, v), y, P(u, v, y) + UP * h, (s, s * .95, s), n, AMBER, 1, .6)
    ivy(P(1505, 480, 20), N45 * -1, (0, -1, 0), .1, .1, 1, IVY)
    # The strange pink bloom outside the walls and frosty shrubs.
    pink = [(1.0, .36, .34), (.95, .48, .44), (.8, .24, .26), (1., .62, .56)]
    q = P(125, 178, -1.4)
    for i in range(7):
        g = i * .9; W.beam("wood", q + np.array([math.cos(g) * .2, 0, math.sin(g) * .2]), q + np.array([math.cos(g) * .7, 1.9, math.sin(g) * .7]), .06, (.5, .3, .25))
    W.crown(q + UP * 2.2, (1.65, .85, 1.5), 620, 2, pink, .55)
    for u, v, s in ((78, 165, .5), (70, 178, .5), (112, 178, .5), (140, 185, .5), (113, 200, .55), (80, 190, .45)):
        W.crown(P(u, v, -1.4) + UP * .5, (s, s * .5, s), 45, 2, pink, .42); W.beam("wood", P(u, v, -1.4), P(u, v, -1.4) + UP * .5, .05, (.4, .3, .2))
    for u, v, cols in ((240, 1112, [(.9, .5, .08), (.35, .25, .28), (.5, .2, .12), (.4, .4, .5)]), (50, 838, [(.5, .56, .65), (.7, .74, .8)]), (150, 1085, [(.3, .3, .34)])):
        q = P(u, v, -5.5); h = 4.2 if u == 240 else 1.5
        for _ in range(15):
            e = np.array([R.gauss(0, .16), 1, R.gauss(0, .16)]); W.beam("wood", q, q + e * h * R.uniform(.6, 1), .05, (.3, .26, .28))
        for _ in range(170 if u == 240 else 40):
            f = R.random(); W.leaf(q + np.array([R.gauss(0, .13 * h), 0, R.gauss(0, .13 * h)]) * (1.1 - f * .8) + UP * h * (.15 + f * .85), np.array([R.gauss(0, 1), .4, R.gauss(0, 1)]), R.uniform(.3, .6), 0, R.choice(cols))
    n = 0
    while n < 2600:
        u, v = R.choice([(R.uniform(0, 330), R.uniform(80, 330)), (R.uniform(230, 350), R.uniform(380, 520)), (R.uniform(540, 780), R.uniform(980, 1080)), (R.uniform(0, 100), R.uniform(800, 960))]); n += 1
        y = -1.3 if v < 340 else -3.4 if v < 540 else -5.4; s = R.uniform(.3, .65); k = R.uniform(.22, .55); W.leaf_n = (0, 1, 0)
        p = P(u, v, y); f = min(1, max(0, (p[2] + 28) / 30)); p = P(u, v, -1.2 - 4.3 * f)
        W.leaf(p + UP * s * .35, np.array([R.gauss(0, 1), .15, R.gauss(0, 1)]), s, 3, tuple(z * k for z in R.choice(OLIVE + AMBER[:2])), 0.)
    W.leaf_n = None


PLAN = (ground, west_wall, round_tower, front_bastion, south_wall, hall, middle, keep, houses, far_walls, rocks, trees)


def export():
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True)
    turn = lambda a: np.stack([a[:, 0], -a[:, 2], a[:, 1]], 1)
    def mesh(name, v, f):
        m = bpy.data.meshes.new(name); m.from_pydata(turn(np.asarray(v, np.float32)).tolist(), [], f); o = bpy.data.objects.new(name, m); bpy.context.scene.collection.objects.link(o); return m
    for (chunk, mat), p in W.parts.items():
        m = mesh(f"{chunk}_{mat}", p.v, p.f); loops = np.empty(len(m.loops), np.int32); m.loops.foreach_get("vertex_index", loops)
        uv = m.uv_layers.new(name="UVMap"); uv.data.foreach_set("uv", np.asarray(p.uv, np.float32)[loops].ravel())
        c = np.clip(np.asarray(p.c, np.float32) / 2, 0, 1); c = np.concatenate([c, np.ones((len(c), 1), np.float32)], 1)
        a = m.color_attributes.new("Color", "FLOAT_COLOR", "POINT"); a.data.foreach_set("color", c.ravel()); m.color_attributes.active_color = a
        m.polygons.foreach_set("use_smooth", np.full(len(m.polygons), p.smooth))
        if mat == "leaves":
            m.normals_split_custom_set(turn(np.asarray(p.n, np.float32))[loops].tolist())
        k = bpy.data.materials.get(mat) or bpy.data.materials.new(mat); m.materials.append(k)
    for chunk, (v, f) in W.col.items():
        mesh(f"{chunk}_body-colonly", v, f)
    out = ROOT / "assets/castle/castle.glb"
    bpy.ops.export_scene.gltf(filepath=str(out), export_format="GLB", export_vertex_color="ACTIVE", export_yup=True, export_animations=False, export_skins=False, export_morph=False)
    art = ROOT / "docs/art/castle"; art.mkdir(parents=True, exist_ok=True); bpy.context.preferences.filepaths.save_version = 0
    if "--fast" not in sys.argv:
        bpy.ops.wm.save_as_mainfile(filepath=str(art / "castle.blend"), compress=True)
    print("saved", out.stat().st_size // 1024, "KB")


if __name__ == "__main__":
    t0 = time.time()
    for f in PLAN:
        n = sum(len(p.f) for p in W.parts.values()); f(); print(f.__name__, sum(len(p.f) for p in W.parts.values()) - n, round(time.time() - t0, 1))
    if "--plan" not in sys.argv:
        export()
    print("done", round(time.time() - t0, 1))
