"""Objects of the arena in the gothic style. Sizes match the collision shapes in the scenes.

blender --background --python tools/castle/props.py -- [names...]   (or python with the bpy module)
writes assets/models/world/<name>.glb. Origin is the middle of the base, the front looks at +Z.
"""
import math
import random
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kit import DARKWOOD, IRON, R, UP, W, castle, export, fresh, log, tone, unit  # noqa: E402

X, Z, O = np.array([1., 0, 0]), np.array([0, 0, 1.]), np.zeros(3)
PLANK, FRAME = (.62, .50, .38), (.40, .32, .24)
STEEL, STONE = (1., 1., 1.), (.95, .92, .85)


def v(x, y, z):
    return np.array([x, y, z], float)


def around(n, start=0.):
    for i in range(n):
        g = start + 2 * math.pi * i / n
        yield i, v(math.cos(g), 0, math.sin(g))


def disc(mat, c, w, col=(1, 1, 1), n=12):
    W.quad(mat, [c + d * w for _, d in around(n)], [(d[0] * w, d[2] * w) for _, d in around(n)], col, UP)


def lathe(mat, c, prof, col=(1, 1, 1), n=12):
    """Turned body, prof = (height, radius) from the bottom up."""
    for (y0, a), (y1, b) in zip(prof, prof[1:]):
        for i in range(n):
            g, h = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
            d, e = v(math.cos(g), 0, math.sin(g)), v(math.cos(h), 0, math.sin(h))
            q = [c + d * a + UP * y0, c + e * a + UP * y0, c + e * b + UP * y1, c + d * b + UP * y1]
            W.quad(mat, q, [(i / n, y0), ((i + 1) / n, y0), ((i + 1) / n, y1), (i / n, y1)], col, (d + e) / 2 + UP * (a - b) * .5)


def flame(c, w, h, tongues=5):
    """Mesh of its own: NightLight puts the burning material on it and hides it by day."""
    chunk, W.chunk = W.chunk, "Flame"; prof = ((0, .55), (.18, 1), (.45, .78), (.75, .36), (1, .04))
    lathe("lamp", c, [(y * h, r * w) for y, r in prof], n=8)
    for i, d in around(tongues, .6):
        lathe("lamp", c + d * w * .6, [(y * h * R.uniform(.45, .7), r * w * .38) for y, r in ((0, .5), (.4, 1), (1, .06))], n=6)
    W.chunk = chunk


def planks(o, along, up, out, l, h, n, col=PLANK, thick=.05):
    """Boards side by side: `along` their length l, stacked over h."""
    for i in range(n):
        c = o + up * h * ((i + .5) / n - .5); e = R.uniform(0, .02) * l
        W.beam("wood", c - along * (l / 2 - e), c + along * l / 2, h / n * .95, tone(col, .7, 1.12), thick) if abs(up[1]) < .5 else \
            W.beam("wood", c - along * (l / 2 - e), c + along * l / 2, thick, tone(col, .7, 1.12), h / n * .95)


def crate():
    """2 x 2 x 2 m, tarred planks in a frame with iron corners."""
    W.cbox("dark", O + UP * .04, (1.84, 1.84, 1.84))
    for out, along in ((X, Z), (-X, Z), (Z, X), (-Z, X)):
        c = out * .93 + UP; planks(c, along, UP, out, 1.8, 1.84, 6)
        for k in (-1, 1):
            W.beam("wood", c + along * .87 * k - UP * .98 + out * .03, c + along * .87 * k + UP * .98 + out * .03, .2 if out[0] else .07, tone(FRAME), .07 if out[0] else .2)
            W.beam("wood", c - along * .8 + UP * .88 * k + out * .03, c + along * .8 + UP * .88 * k + out * .03, .07, tone(FRAME), .2)
        k = R.choice((-1, 1)); a, b = c - along * .76 - UP * .76 * k, c + along * .76 + UP * .76 * k
        W.beam("wood", a + out * .025, b + out * .025, .06, tone(FRAME), .17)
        for y in (.2, 1.8):     # corner irons with nails
            for s in (-1, 1):
                q = out * .995 + along * .86 * s + UP * y; W.cbox("iron", q - UP * .15, (.03 if out[0] else .28, .3, .28 if out[0] else .03), 0, STEEL)
                for t in (-.08, .08):
                    W.cbox("iron", q + along * t + out * .015 - UP * .02 + UP * t, (.035, .035, .035), 0, (1.7, 1.7, 1.7))
    planks(UP * 1.95, X, Z, UP, 1.84, 1.84, 7)
    for k in (-1, 1):
        W.beam("wood", v(-.98, 1.965, .87 * k), v(.98, 1.965, .87 * k), .2, tone(FRAME), .07); W.beam("wood", v(.87 * k, 1.965, -.8), v(.87 * k, 1.965, .8), .2, tone(FRAME), .07)


def chest():
    """1.2 x 0.8 x 0.8 m, rounded lid, lock at the front."""
    l, d, h = 1.12, .70, .44
    W.cbox("dark", UP * .03, (l - .06, h, d - .06))
    for s in (-1, 1):
        planks(v(0, .03 + h / 2, s * d / 2), X, UP, Z * s, l, h, 3, thick=.045); planks(v(s * l / 2, .03 + h / 2, 0), Z, UP, X * s, d, h, 3, thick=.045)
    n = 9; arc = [v(0, h + .04 + .30 * math.sin(math.pi * i / n), -math.cos(math.pi * i / n) * (d / 2 + .02)) for i in range(n + 1)]; c = v(0, h, 0)

    def lid(mat, x0, x1, lift, cols):
        q = [a + unit(a - c) * lift for a in arc]
        for i in range(n):
            col = cols(i); W.quad(mat, [q[i] + X * x0, q[i] + X * x1, q[i + 1] + X * x1, q[i + 1] + X * x0], [(x0, i * .1), (x1, i * .1), (x1, i * .1 + .1), (x0, i * .1 + .1)], col, q[i] - c)
        for x, o in ((x0, -X), (x1, X)):
            W.quad(mat, [a + X * x for a in q], [(a[2], a[1]) for a in q], cols(0), o)
    shades = [tone(PLANK, .7, 1.1) for _ in range(n)]; lid("wood", -l / 2 - .01, l / 2 + .01, 0, lambda i: shades[i])
    for x in (-.46, 0, .46):
        lid("iron", x - .035, x + .035, .016, lambda i: STEEL)
        for s in (-1, 1):
            W.cbox("iron", v(x, .02, s * (d / 2 + .028)), (.07, h, .02), 0, STEEL)
            for y in (.10, .24, .38):
                W.cbox("iron", v(x, y, s * (d / 2 + .042)), (.03, .03, .02), 0, (1.8, 1.8, 1.8))
    for s in (-1, 1):
        W.cbox("iron", v(0, h - .01, s * (d / 2 + .02)), (l + .04, .05, .03), 0, STEEL); W.cbox("iron", v(s * (l / 2 + .02), h - .01, 0), (.03, .05, d), 0, STEEL)
        ring = [v(s * (l / 2 + .05), .27 + .06 * math.cos(g), .09 * math.sin(g)) for g in np.linspace(0, 2 * math.pi, 9)]
        for a, b in zip(ring, ring[1:]):
            W.beam("iron", a, b, .022, (1.5, 1.5, 1.5))
    W.cbox("brass", v(0, h - .12, d / 2 + .05), (.17, .2, .035)); W.cbox("dark", v(0, h - .07, d / 2 + .07), (.03, .07, .012))
    for x in (-1, 1):
        for z in (-1, 1):
            W.cbox("iron", v(x * (l / 2 - .04), 0, z * (d / 2 - .03)), (.13, .12, .13), 0, STEEL)


def pickup():
    """Tied sack with a few spilled coins, about 0.45 m wide."""
    lathe("cloth", O, [(.0, .14), (.03, .20), (.14, .22), (.24, .175), (.31, .09), (.345, .052), (.40, .095), (.43, .10)], (.70, .58, .42), 14)
    lathe("cloth", O, [(.32, .066), (.345, .072), (.365, .066)], (.36, .26, .17), 12); disc("dark", UP * .425, .085)
    W.beam("cloth", v(.05, .345, .03), v(.13, .24, .09), .022, (.36, .26, .17)); W.quad("hide", [v(-.07, .10, .222), v(.06, .11, .222), v(.05, .22, .20), v(-.06, .21, .20)], [(0, 0), (.13, 0), (.13, .12), (0, .12)], (1, 1, 1), Z)
    for i, (x, z) in enumerate(((.25, .08), (.20, .19), (.29, .16), (-.22, .15), (-.15, .23), (.10, .27))):
        lathe("brass", v(x, .012 * (i % 2), z), [(0, .04), (.014, .04), (.015, .001)], tone((1.2, 1.2, 1.2)), 9)


def challenge():
    """Weathered standing stone with cold runes, 0.8 x 1.2 x 0.8 m."""
    W.cbox("trim", O, (.80, .13, .80), 0, (.75, .73, .68)); W.cbox("trim", UP * .13, (.66, .10, .60), .04, (.9, .88, .8))
    a = [v(x, .23, z) for x, z in ((-.25, -.17), (.25, -.17), (.25, .17), (-.25, .17))]; b = [v(x, y, z) for x, y, z in ((-.21, 1.02, -.13), (.20, .96, -.13), (.20, .96, .13), (-.21, 1.02, .13))]; t = [v(-.05, 1.2, -.09), v(-.05, 1.2, .09)]
    for i in range(4):
        j = (i + 1) % 4; q = [a[i], a[j], b[j], b[i]]; m = sum(q) / 4
        W.quad("trim", q, [(0, 0), (.5, 0), (.5, .8), (0, .8)], (1.1, 1.07, 1.), v(m[0], 0, m[2]))
    for q, o in (([b[0], b[1], t[0]], -Z), ([b[2], b[3], t[1]], Z), ([b[1], b[2], t[1], t[0]], X + UP), ([b[3], b[0], t[0], t[1]], UP - X)):
        W.quad("trim", q, [(p[0], p[1] + p[2]) for p in q], (1.15, 1.12, 1.05), o)
    for s in (-1, 1):
        face = lambda x, y: v(x, y, s * (.172 - (y - .23) * .05 + .004))
        for k, strokes in enumerate((((-.0, 0, 0, .15), (0, .15, .08, .09)), ((-.06, 0, .06, .14), (.06, 0, -.06, .14)), ((0, 0, 0, .15), (-.07, .07, 0, .15), (.07, .07, 0, .15)), ((-.05, 0, -.05, .14), (-.05, .14, .05, .07)))):
            y = .32 + k * .18
            for x0, y0, x1, y1 in strokes:
                W.beam("rune", face(x0, y + y0), face(x1, y + y1), .022, (1, 1, 1))
    for i, d in around(5, .5):
        W.boulder(d * .36 + UP * .10, (.17, .14, .15), i, (1., .97, .85), "swirl")
    W.leaf_n = (0, 1, 0)
    for _ in range(26):
        g = R.uniform(0, 6.28); W.leaf(v(math.cos(g) * .38, .13, math.sin(g) * .38), v(R.gauss(0, 1), .2, R.gauss(0, 1)), R.uniform(.1, .18), 3, tone(R.choice(castle.OLIVE), .4, .7), 0.)
    W.leaf_n = None


def torch_post():
    """Charred stake with an iron basket, wedged with stones. The fire starts at 1.80 m."""
    W.tube([O, v(.015, .8, 0), v(0, 1.62, .01)], [.075, .062, .055], "bark", 8, (.75, .66, .56), .15)
    for y in (.55, 1.28, 1.52):
        lathe("iron", v(.005, y, 0), [(0, .07), (.05, .07)], STEEL, 10)
    lathe("iron", O, [(1.56, .06), (1.64, .11), (1.68, .11)], STEEL, 10); disc("clod", UP * 1.78, .13, (1, .7, .5))
    for i, d in around(7):
        W.beam("iron", d * .10 + UP * 1.65, d * .175 + UP * 1.80, .022, (1.3, 1.3, 1.3)); W.beam("iron", d * .175 + UP * 1.80, d * .165 + UP * 1.95, .018, (1.3, 1.3, 1.3))
    lathe("iron", O, [(1.79, .178), (1.82, .182)], STEEL, 14)
    for i, d in around(4, .4):
        log(d * .10 + UP * 1.74, -d * .05 + UP * (1.86 + .02 * i), .03, (.45, .36, .28))
    for i, d in around(6, .3):
        W.boulder(d * .15 + UP * .05, (.24, .19, .21), i, tone(STONE), "swirl")
    flame(UP * 1.80, .115, .46)


def lantern_post():
    """Oak post on a stone foot, iron lantern on the arm towards +X."""
    W.cbox("trim", O, (.42, .14, .42), 0, (.8, .78, .72)); W.cbox("trim", UP * .14, (.30, .12, .30), .05, STONE)
    W.beam("wood", UP * .2, UP * 2.24, .13, FRAME); lathe("iron", O, [(2.24, .11), (2.27, .11), (2.40, .005)], STEEL, 4)
    W.beam("wood", v(-.08, 2.02, 0), v(.62, 2.02, 0), .085, tone(FRAME), .10); W.beam("wood", v(.05, 1.64, 0), v(.36, 1.98, 0), .06, tone(FRAME), .07)
    for y in (.75, 1.9):
        W.cbox("iron", UP * y, (.15, .06, .15), 0, STEEL)
    c = v(.50, 0, 0)
    for i in range(3):
        W.beam("iron", c + UP * (1.98 - i * .045), c + UP * (1.945 - i * .045), .03 if i % 2 else .015, (1.4, 1.4, 1.4), .015 if i % 2 else .03)
    lathe("iron", c, [(1.755, .165), (1.775, .165), (1.86, .05), (1.89, .02)], STEEL, 6); lathe("iron", c, [(1.42, .06), (1.435, .13), (1.46, .13)], STEEL, 6); disc("iron", c + UP * 1.46, .13, STEEL, 6)
    for i, d in around(6):
        W.beam("iron", c + d * .115 + UP * 1.45, c + d * .125 + UP * 1.76, .018, (1.3, 1.3, 1.3))
    lathe("iron", c, [(1.60, .124), (1.615, .124)], STEEL, 6)
    W.chunk = "Flame"; lathe("lamp", c, [(1.47, .085), (1.73, .092), (1.735, .001)], n=6)


def campfire():
    """Ring of stones, about 1.2 m wide, with charred logs."""
    for i, d in around(10):
        W.boulder(d * .53 + UP * .07, (.30, .24, .26), i, tone(STONE, .75, 1.1), "swirl")
    disc("clod", UP * .03, .46, (.8, .75, .75), 14)
    for i, d in around(6, .25):
        log(d * .42 + UP * .06, d * .04 + UP * .40, .055, (.55, .45, .36))
    for i, d in around(3, 1.):
        log(d * .30 + unit(np.cross(d, UP)) * .3 + UP * .08, d * .30 - unit(np.cross(d, UP)) * .3 + UP * .09, .05, (.4, .32, .26))
    flame(UP * .10, .24, .85)


def crag(w, h, seed, cap, step):
    """Bundle of split stone columns filling a w x h x w box: climbing uses that box."""
    r = random.Random(seed); a = w / 2
    # Solid heart, a little inside the box, with a walkable top.
    W.box("rock", v(-a + .4, 0, -a + .4), X * (w - .8), Z * (w - .8), UP * (h - .02), (.45, .43, .40), top=cap, topcol=(.85, .85, .72))

    def column(x, z, rad, top, y0=-.3):
        k = r.randint(5, 7); col = tone((1.05, 1.0, .92), .78, 1.15); ang = sorted(2 * math.pi * (j + r.uniform(-.25, .25)) / k for j in range(k))
        cuts = [y0]; y = y0
        while y < top - 2.2:
            y += r.uniform(1.6, 3.6); cuts.append(min(y, top - .8))
        cuts.append(top); s = 1.; tilt = v(r.uniform(-.35, .35), 0, r.uniform(-.35, .35))
        for n, (lo, hi) in enumerate(zip(cuts, cuts[1:])):
            dx, dz = r.uniform(-.07, .07), r.uniform(-.07, .07); ring = lambda y, q: [v(x + dx + math.cos(g) * rad * q, y, z + dz + math.sin(g) * rad * q) for g in ang]
            A, B = ring(lo, s), ring(hi, s * .97)
            if n == len(cuts) - 2:
                B = [p + UP * min(0, float(np.dot(p - v(x, hi, z), tilt)) - .05) for p in B]
            C = [np.mean(B, 0) + (p - np.mean(B, 0)) * .84 + UP * .10 for p in B]; u = r.random() * 6; m = v(x + dx, (lo + hi) / 2, z + dz)
            for j in range(k):
                i = (j + 1) % k; l = np.linalg.norm(A[i] - A[j]); q = [A[j], A[i], B[i], B[j]]
                W.quad("rock", q, [(u, lo), (u + l, lo), (u + l, hi), (u, hi)], col, sum(q) / 4 - m)
                W.quad("rock", [B[j], B[i], C[i], C[j]], [(u, 0), (u + l, 0), (u + l, .2), (u, .2)], tuple(c * 1.3 for c in col), (B[j] + B[i]) / 2 - m + UP); u += l
            W.quad("rock", C, [(p[0], p[2]) for p in C], tuple(c * 1.12 for c in col), UP); s *= r.uniform(.93, 1.)
    for side in range(4):
        d, o = ((X, Z), (Z, X), (-X, -Z), (-Z, -X))[side]; t = -a + .3
        while t < a - .1:
            rad = r.uniform(.75, 1.25) * step; low = r.random() < .4
            top = h * r.uniform(.45, .85) if low else h + r.uniform(-.35, .02)
            p = d * min(t + rad * .8, a - .5) + o * (a - rad * .78 + (.12 if low else 0)); column(p[0], p[2], rad, top)
            if low:     # a taller one behind it closes the gap
                p = p - o * .5; column(p[0], p[2], rad * .9, h + r.uniform(-.3, .0))
            t += rad * 1.35
    for i in range(int(w * 2.2)):       # split-off blocks at the foot
        d, o = ((X, Z), (Z, X), (-X, -Z), (-Z, -X))[i % 4]; k = r.uniform(.35, .95); p = d * r.uniform(-a, a) + o * (a + r.uniform(0, .25))
        W.boulder(p + UP * k * .2, (k * 1.2, k * .8, k * .8), i + seed * 50, tone((1.1, 1.05, .95)), "rock")


def tufts(a, y, n, inner):
    W.leaf_n = (0, 1, 0); k = 0
    while k < n:
        x, z = R.uniform(-a, a), R.uniform(-a, a)
        if max(abs(x), abs(z)) > inner:
            k += 1; e = R.uniform(.2, .42); W.leaf(v(x, y + e * .38, z), v(R.gauss(0, 1), .15, R.gauss(0, 1)), e, 3, tone(R.choice(castle.OLIVE), .4, .9), 0.)
    W.leaf_n = None


def mountain():
    crag(14, 12, 2, "swirl", 1.); tufts(6.3, 12, 170, 4.2)
    for x, z, k, c in ((-5.4, 5.2, .8, castle.AMBER), (5.6, -5.3, .7, castle.GOLD)):
        W.crown(v(x, 12.3, z), (k * 1.2, k * .8, k), 260, 1, c, .4)
    castle.ivy(v(2.5, 12, 7.05), X, -UP, 2.4, 6, 260, castle.IVY + castle.OLIVE[:2], .42, Z); castle.ivy(v(7.05, 12, -2.), Z, -UP, 2.2, 5, 200, castle.IVY, .42, X)


def peak():
    crag(8, 6, 7, "swirl", .8); tufts(3.5, 6, 60, 2.)
    W.r = random.Random(5); W.branch(v(-2.7, 5.9, -2.6), v(.2, 1, .1), 2.6, .17, 3, .2, (.62, .58, .52), .1)


PROPS = dict(crate=crate, chest=chest, pickup=pickup, challenge=challenge, torch_post=torch_post, lantern_post=lantern_post, campfire=campfire, mountain=mountain, peak=peak)

if __name__ == "__main__":
    asked = [a for a in sys.argv[1:] if a in PROPS] or list(PROPS)
    for i, name in enumerate(PROPS):
        if name in asked:
            fresh(i + 1); PROPS[name]()
            W.col.clear()       # the scenes have collision shapes of their own
            export(name, folder="assets/models/world")
