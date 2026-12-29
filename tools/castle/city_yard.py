"""Open places of Valroche: park, fountain, arena, archery range, wells, street lamps, trees.

blender --background --python tools/castle/city_yard.py [-- park lamp ...]   (or python with the bpy module)
writes assets/castle/city/<name>.glb. Park, arena and range lie as on the plan (+X east, +Z south)
and follow the slope around their middle, so they are only good for their own place.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from city_houses import PALE, THINGS, X, Z, shingles, table, v, ROOFS  # noqa: E402
from city_wall import pinnacle  # noqa: E402
from kit import BOARD, DARKWOOD, R, ROOT, UP, W, at, bucket, castle, export, fresh, log, tone, unit  # noqa: E402
from props import flame, lathe  # noqa: E402

DATA = json.loads((ROOT / "data/valroche.json").read_text("utf8"))
UNIT = DATA["scale"]
FIR = [(.10, .17, .085), (.13, .20, .10), (.08, .13, .08), (.16, .19, .09)]


PATCHES = json.loads((ROOT / "data/valroche_ground.json").read_text("utf8"))


def ground(x, y):
    """Height of the land as the game draws it. After a change of the hill write it again:
    godot --headless --path . scenes/Valroche.tscn --quit-after 5 -- valroche-ground"""
    for p in PATCHES.values():
        h = p["rows"]; i, j = (x - p["x"]) / p["step"], (y - p["y"]) / p["step"]
        if 0 <= i <= len(h[0]) - 1 and 0 <= j <= len(h) - 1:
            a, b = min(int(i), len(h[0]) - 2), min(int(j), len(h) - 2); i -= a; j -= b
            return (h[b][a] * (1 - i) + h[b][a + 1] * i) * (1 - j) + (h[b + 1][a] * (1 - i) + h[b + 1][a + 1] * i) * j
    raise ValueError(f"no height at {x:.0f} {y:.0f}")


def site(number, middle=None):
    """Metres of the plan around a place, y follows the hill."""
    b = next(b for b in DATA["buildings"] if b["id"] == number); cx, cy = middle or (b["x"], b["y"]); y0 = ground(cx, cy)
    return b, lambda x, z, y=0.: v(x, ground(cx + x / UNIT, cy + z / UNIT) - y0 + y, z)


def ngon(c, r, n, a0=0.):
    return [c + v(math.cos(a0 + 2 * math.pi * i / n) * r, 0, math.sin(a0 + 2 * math.pi * i / n) * r) for i in range(n)]


def lamp():
    """Street light: iron cage on a forged arm, burning only at night."""
    W.chunk = "lamp"; W.cbox("trim", v(0, -.5, 0), (.5, .75, .5), 0, PALE); W.beam("wood", v(0, .2, 0), v(0, 3.5, 0), .16, DARKWOOD); W.beam("iron", v(0, 3.35, 0), v(.75, 3.35, 0), .06, (1.2, 1.2, 1.2)); W.beam("iron", v(0, 2.8, 0), v(.5, 3.32, 0), .05, (1.2, 1.2, 1.2))
    for y in (.9, 2.6):
        W.cbox("iron", v(0, y, 0), (.2, .08, .2), 0, (1.2, 1.2, 1.2))
    lathe("iron", v(0, 3.5, 0), [(0, .13), (.08, .13), (.3, .01)], (1.1, 1.1, 1.1), 4); c = v(.68, 2.72, 0); W.beam("iron", c + UP * .5, c + UP * .64, .03); W.cbox("iron", c - UP * .05, (.34, .05, .34), 0, (1.1, 1.1, 1.1), bottom=True); lathe("iron", c + UP * .38, [(0, .25), (.16, .05)], (1.1, 1.1, 1.1), 4)
    for x in (-.14, .14):
        for z in (-.14, .14):
            W.beam("iron", c + v(x, 0, z), c + v(x, .4, z), .03, (1.1, 1.1, 1.1))
    W.beam("bone", c, c + UP * .16, .07, (1, .95, .8)); W.chunk = "Flame"; W.cbox("lamp", c + UP * .02, (.22, .34, .22)); W.chunk = "lamp"; W.cbox_solid(v(0, 0, 0), .3, 3)


def well():
    """Common well: stone ring, roof on four posts, wheel and bucket."""
    W.chunk = "well"; c = v(0, 0, 0); castle.slabs([v(x, 0, z) for x, z in ((-2.1, -2.1), (2.1, -2.1), (2.1, 2.1), (-2.1, 2.1))], .05, .95, (.6, .9), (.8, .76, .62), 3, 0)
    for row in range(5):
        for i in range(14):
            g = 2 * math.pi * (i + row % 2 * .5) / 14; W.cbox("trim", v(math.cos(g) * 1.05, -.35 + row * .25, math.sin(g) * 1.05), (.5, .24, .34), math.pi / 2 - g, tone((.9, .87, .8), .82, 1.1))
    W.quad("dark", ngon(v(0, .62, 0), .95, 12), [(0, 0)] * 12, (2, 3, 4), UP)
    for i in range(34):
        g, h = 2 * math.pi * i / 16, 2 * math.pi * (i + 1) / 16; W.beam("trim", v(math.cos(g) * 1.05, .95, math.sin(g) * 1.05), v(math.cos(h) * 1.05, .95, math.sin(h) * 1.05), .44, tone(PALE), .13)
    for k in (-1, 1):
        for s in (-1, 1):
            W.beam("wood", v(k * 1.3, -.5, s * .35), v(k * 1.25, 2.7, s * .12), .16, DARKWOOD)
        W.beam("wood", v(k * 1.25, 2.6, -1.), v(k * 1.25, 2.6, 1.), .15, DARKWOOD)
        shingles(v(-1.6, 3.5, 0), v(1.6, 3.5, 0), v(1.7, 2.5, k * 1.35), v(-1.7, 2.5, k * 1.35), ROOFS["slate"])
    W.beam("wood", v(-1.6, 3.55, 0), v(1.6, 3.55, 0), .2, DARKWOOD); log(v(-1.45, 1.75, 0), v(1.45, 1.75, 0), .11)
    q = ngon(c, .42, 10)
    for i in range(10):
        a, b = (v(1.5, 1.75 + p[0], p[2]) for p in (q[i], q[(i + 1) % 10])); W.beam("iron", a, b, .05, (1.2, 1.2, 1.2))
        if i % 5 == 0:
            W.beam("iron", v(1.5, 1.75, 0), a, .04, (1.2, 1.2, 1.2)); W.beam("iron", v(1.5, 1.75, 0), 2 * v(1.5, 1.75, 0) - a, .04, (1.2, 1.2, 1.2))
    W.beam("cloth", v(.1, 1.7, .1), v(.1, 1.3, .1), .035, (.6, .5, .35)); bucket(v(.1, 1.02, .1)); bucket(v(1.5, .06, 1.2)); W.spike(v(0, 3.5, 0), .9, .1); W.cbox_solid(c, 2.4, 2.)
    THINGS["bench"][0](v(0, .05, -1.95))


def fountain():
    W.chunk = "fountain"; n = 8; o = castle.octagon(v(0, 0, 0), 2.6); i8 = castle.octagon(v(0, 0, 0), 2.2)
    W.prism(castle.octagon(v(0, 0, 0), 3.3), -1.2, .16, "trim", "flags", PALE); W.prism(o, .1, .85, "ashlar", None)
    for i in range(n):
        a, b, c, d = o[i], o[(i + 1) % n], i8[(i + 1) % n], i8[i]; W.quad("trim", [at(k, .92) for k in (a, b, c, d)], [(0, 0), (2, 0), (2, .4), (0, .4)], (.95, .93, .87), UP); W.quad("trim", [at(d, .3), at(c, .3), at(c, .92), at(d, .92)], [(0, 0), (2, 0), (2, .6), (0, .6)], PALE, -d - c); W.beam("trim", at(a, .86), at(b, .86), .3, tone(PALE), .16)
        W.cbox("trim", at(a, .1), (.42, 1., .42), math.pi / 8, PALE)
    W.quad("dark", [at(k, .7) for k in i8], [(0, 0)] * n, (5, 9, 11), UP)
    lathe("trim", v(0, .3, 0), [(0, .6), (.5, .5), (.7, .32), (1.3, .26), (1.5, .4), (1.6, 1.15), (1.75, 1.25), (1.72, 1.08), (1.62, .5)], (.95, .93, .87), 14); lathe("dark", v(0, 1.95, 0), [(0, 1.06), (.001, .02)], (5, 9, 11), 14)
    lathe("trim", v(0, 1.9, 0), [(0, .42), (.4, .3), (.55, .4), (.6, .3)], PALE, 8); W.statue(v(0, 2.3, 0), 1.9)
    for i in range(6):      # thin streams
        g = math.pi / 3 * i; d = v(math.cos(g), 0, math.sin(g)); q = [v(0, 1.98, 0) + d * 1.2, v(0, 1.85, 0) + d * 1.4, v(0, 1.35, 0) + d * 1.55, v(0, .7, 0) + d * 1.62]; W.tube(q, [.03, .035, .03, .045], "plain", 5, (.55, .66, .72), 0)


def tree(kind):
    W.chunk = "leaves"; seed = {"tree_a": 5, "tree_b": 9, "tree_bare": 23}[kind]; W.r.seed(seed)
    if kind == "tree_bare":
        W.branch(v(0, -.4, 0), UP + X * .1, 6.2, .42, 4, .19, (.62, .58, .52), .1); return
    cols = castle.GOLD if kind == "tree_a" else castle.AMBER; h = 5.4 if kind == "tree_a" else 6.4
    W.branch(v(0, -.4, 0), UP + X * .05, h * .95, .3, 3, .14, (.8, .76, .7), .1); W.crown(v(.1, h, 0), (2.7, 2.2, 2.6), 760, 0 if kind == "tree_a" else 1, cols, .95)


def fir(tall=10.5):
    """Black forest: a narrow spruce with hanging boughs and a bare lower trunk."""
    W.chunk = "leaves"; W.tube([v(0, -.4, 0), v(.05, tall * .5, 0), v(0, tall, 0)], [.24, .15, .02], "bark", 7, (.5, .46, .42), .05); y = tall * .16
    while y < tall:
        r = (1 - y / tall) ** .85 * tall * .23 + .12; n = max(4, int(r * 5.5)); a0 = R.random() * 6
        for i in range(n):
            g = a0 + 2 * math.pi * i / n + R.uniform(-.15, .15); d = v(math.cos(g), 0, math.sin(g))
            for k in (.42, .85):
                c = tone(R.choice(FIR), .75 + .35 * k, 1.1 + .3 * k); W.leaf_n = tuple(unit(d * .8 + UP * .7)); W.leaf(v(0, y, 0) + d * r * k - UP * r * k * .42 + UP * R.uniform(-.1, .1), d * .55 + UP * .85 + v(R.gauss(0, .2), 0, R.gauss(0, .2)), max(.35, r * .72) * R.uniform(.85, 1.2), 1, c)
        y += .28 + r * .16
    W.leaf_n = None


def town_tree(kind):
    """Trees people keep between the houses: a broad oak, a lime, a slim poplar, an apple, a willow, a dying one."""
    W.chunk = "leaves"; W.r.seed(sum(map(ord, kind))); grey = (.74, .7, .64)
    if kind == "oak":
        W.branch(v(0, -.5, 0), UP + X * .08, 7.6, .52, 3, .2, (.6, .56, .5), .06)
        for c, s, n in (((-1.7, 6.2, .5), (2.5, 1.9, 2.4), 330), ((1.8, 6.6, -.5), (2.6, 2., 2.5), 350), ((.1, 8., .3), (2.6, 1.8, 2.6), 330), ((.2, 6., -2.), (2.1, 1.6, 1.8), 200)):
            W.crown(v(*c), s, n, 0, castle.AMBER + castle.RUST[:2], 1.05)
        for g in (.3, 2.2, 4.4):    # roots above the ground
            d = v(math.cos(g), 0, math.sin(g)); W.tube([d * .3 + UP * .5, d * .8 + UP * .12, d * 1.5 - UP * .2], [.26, .17, .06], "bark", 6, (.55, .52, .47))
    elif kind == "lime":
        W.branch(v(0, -.4, 0), UP, 6., .3, 3, .13, grey, .16); W.crown(v(0, 5.4, 0), (1.9, 2.3, 1.9), 420, 1, castle.GOLD + castle.OLIVE[:2], .9); W.crown(v(.2, 7.5, -.1), (1.2, 1.3, 1.2), 150, 1, castle.GOLD, .8)
    elif kind == "poplar":
        W.branch(v(0, -.4, 0), UP, 9., .26, 3, .06, grey, .3)
        for y, r, n in ((3.6, .95, 120), (5.6, 1.15, 150), (7.8, 1., 130), (9.8, .7, 90), (11.2, .4, 40)):
            W.crown(v(0, y, 0), (r, 1.5, r), n, 0, castle.GOLD, .7)
    elif kind == "apple":
        W.branch(v(0, -.3, 0), UP + X * .25, 2.7, .19, 3, .3, (.58, .54, .48), .05); W.crown(v(.35, 2.9, 0), (1.6, .95, 1.5), 260, 1, castle.OLIVE + castle.RUST[:1], .62)
        for i in range(14):
            g, r = R.uniform(0, 6.28), R.uniform(.7, 1.5); W.cbox("plain", v(.35 + math.cos(g) * r, 2.2 + R.uniform(-.1, .7), math.sin(g) * r), (.11, .11, .11), g, (.36, .10, .06))
        for i in range(6):
            g, r = R.uniform(0, 6.28), R.uniform(.5, 1.7); W.cbox("plain", v(.2 + math.cos(g) * r, .03, math.sin(g) * r), (.1, .09, .1), g, (.27, .10, .05))
    elif kind == "willow":
        W.branch(v(0, -.4, 0), UP + X * .1, 4.6, .42, 3, .24, (.56, .54, .48), .05); W.crown(v(.1, 5., 0), (2.3, 1.1, 2.3), 240, 1, castle.OLIVE, .8)
        for i in range(46):     # hanging whips
            g, r = R.uniform(0, 6.28), R.uniform(1.3, 2.7); q = v(math.cos(g) * r, 4.9 - r * .25, math.sin(g) * r); d = v(math.cos(g), 0, math.sin(g))
            for k in range(R.randint(4, 7)):
                W.leaf(q + d * .1 * k - UP * .42 * k, d + v(R.gauss(0, .3), .1, R.gauss(0, .3)), .5, 1, tone(R.choice(castle.OLIVE + castle.GOLD[:1]), .7, 1.1))
    else:
        W.branch(v(0, -.4, 0), UP + X * .16, 4.4, .34, 3, .26, (.46, .44, .41), .04); W.crown(v(.9, 4.6, .3), (.8, .5, .8), 26, 0, castle.RUST, .55)
        W.tube([v(.2, 2., .3), v(.3, 1.9, .9)], [.13, .1], "bark", 6, (.5, .48, .44))


def bush(kind):
    """Undergrowth and what the wives plant."""
    W.chunk = "leaves"; W.r.seed(sum(map(ord, kind)) + 3)
    if kind == "bush_a":
        for c, s, n in (((0, .5, 0), (.75, .5, .7), 90), ((.6, .38, .3), (.5, .38, .5), 45)):
            W.crown(v(*c), s, n, 1, castle.OLIVE + castle.RUST[:1], .42)
    elif kind == "bush_b":      # thorns with red leaves
        for i in range(7):
            g = i * .9; W.tube([v(0, -.1, 0), v(math.cos(g) * .4, .7, math.sin(g) * .4), v(math.cos(g) * .9, .95, math.sin(g) * .9)], [.035, .025, .01], "bark", 4, (.4, .36, .32))
        W.crown(v(0, .75, 0), (.85, .42, .8), 85, 0, castle.RUST, .36)
    elif kind == "hedge":
        for i in range(5):
            W.crown(v(-1.1 + i * .55, .55, R.uniform(-.06, .06)), (.42, .55, .34), 38, 1, castle.IVY + castle.OLIVE[:1], .38)
    else:       # kitchen garden: beds behind a low edge of boards
        W.chunk = "garden"
        for k in range(3):
            z = -1.05 + k * 1.05; W.cbox("clod", v(0, -.12, z), (3., .3, .72), 0, tone((1.7, 1.6, 1.5)))
            for s in (-1, 1):
                W.beam("wood", v(-1.52, .08, z + s * .38), v(1.52, .08, z + s * .38), .05, tone(DARKWOOD, .9, 1.5), .22)
        W.chunk = "leaves"
        for k in range(3):
            for i in range(9 if k != 1 else 6):
                q = v(-1.35 + i * (.34 if k != 1 else .52), .2, -1.05 + k * 1.05)
                if k == 1:      # cabbages
                    for j in range(7):
                        g = j * .9; W.leaf(q + v(math.cos(g) * .1, .06, math.sin(g) * .1), v(math.cos(g), 1.2, math.sin(g)), .24, 1, tone((.17, .23, .13)))
                else:
                    for j in range(3):
                        W.leaf(q + UP * R.uniform(0, .25), v(R.gauss(0, 1), .3, R.gauss(0, 1)), .3, 0, tone((.2, .22, .1) if k else (.27, .2, .08)))


def arena():
    """The Copper Ring: a sand floor behind a paling bound in copper, benches on two sides, the betting table by the way in."""
    W.chunk = "arena"; b, g = site(75); r = 9.4; n = 40; p = lambda k, w, y=0.: g(math.cos(k) * w, math.sin(k) * w, y); gate = -math.pi / 2; wide = .2
    for i in range(8):      # floor in rings, sand and sawdust
        for j in range(n):
            a, c = 2 * math.pi * j / n, 2 * math.pi * (j + 1) / n; q = [p(a, r * i / 8, .06), p(a, r * (i + 1) / 8, .06), p(c, r * (i + 1) / 8, .06), p(c, r * i / 8, .06)]
            W.quad("clod" if i < 7 else "flags", q if i else q[1:3] + [q[0]], [(k[0], k[2]) for k in (q if i else q[1:3] + [q[0]])], tone((3.9, 3.9, 3.7) if i < 7 else (.8, .8, .75), .95, 1.05), UP)
    for j in range(n * 3):
        a = 2 * math.pi * j / (n * 3)
        if abs((a - gate + math.pi) % (2 * math.pi) - math.pi) < wide:
            continue
        W.beam("wood", p(a, r, -.5), p(a, r, 1.25 + R.uniform(-.05, .05)), .44, tone(BOARD, .6, 1.05), .08) if j % 9 else W.beam("wood", p(a, r, -.6), p(a, r, 1.75), .3, DARKWOOD)
    q = [p(gate + wide + (2 * math.pi - 2 * wide) * i / n, r - .08, 0) for i in range(n + 1)]
    for a, c in zip(q, q[1:]):
        W.beam("brass", a + UP * 1.12, c + UP * 1.12, .1, tone((.95, .72, .55)), .17); W.beam("brass", a + UP * .35, c + UP * .35, .08, tone((.95, .72, .55)), .12); W.solid([a - UP * .5, c - UP * .5, c + UP * 1.3, a + UP * 1.3], [(0, 1, 2, 3)])
    for side in (0., math.pi):      # benches in three steps
        for s in range(3):
            w = r + 1. + s * .95; h = .55 + s * .5; m = 11
            for i in range(m):
                a, c = side - .8 + 1.6 * i / m, side - .8 + 1.6 * (i + 1) / m; W.beam("wood", p(a, w, h), p(c, w, h), .55, tone(BOARD, .7, 1.05), .08); W.beam("wood", p(a, w + .5, h - .38), p(c, w + .5, h - .38), .5, tone(BOARD, .5, .8), .06)
                W.beam("wood", p(a, w, -.5), p(a, w, h), .14, DARKWOOD)
        for i in range(12):
            a, c = side - .8 + 1.6 * i / 12, side - .8 + 1.6 * (i + 1) / 12; W.solid([p(a, r + .7, -.4), p(c, r + .7, -.4), p(c, r + 3.2, -.4), p(a, r + 3.2, -.4), p(a, r + .7, .6), p(c, r + .7, .6), p(c, r + 3.2, 1.6), p(a, r + 3.2, 1.6)], [(4, 5, 6, 7), (0, 1, 5, 4), (3, 2, 6, 7)])
            W.beam("wood", p(a, r + 3.3, -.5), p(a, r + 3.3, 2.4), .13, DARKWOOD); W.beam("wood", p(a, r + 3.3, 2.3), p(c, r + 3.3, 2.3), .1, DARKWOOD)
    for i in range(8):      # fires on tall poles
        a = gate + .28 + (2 * math.pi - .56) * i / 7; k = p(a, r + .35); W.beam("wood", k - UP * .5, k + UP * 2.7, .13, DARKWOOD); lathe("iron", k + UP * 2.65, [(0, .06), (.12, .17), (.35, .21)], (.9, .9, .9), 8); flame(k + UP * 2.8, .13, .6)
    for s in (-1, 1):       # gate of the ring with a copper hoop hung over it
        k = p(gate + s * wide, r); W.beam("wood", k - UP * .6, k + UP * 4., .32, DARKWOOD); W.spike(k + UP * 3.9, .9, .12); c = tone((.46, .1, .07)); W.cloth(k + v(-.3, 3.5, -.2), k + v(.3, 3.5, -.2), k + v(.3, 1.9, -.25), k + v(-.3, 1.9, -.25), .04, c, .3, 6)
    a, c = p(gate - wide, r, 3.7), p(gate + wide, r, 3.7); W.beam("wood", a, c, .28, DARKWOOD); m = (a + c) / 2 - UP * .0
    ring = [m + v(math.cos(t) * .62, math.sin(t) * .62, -.2) for t in np.linspace(0, 2 * math.pi, 17)]
    for e, f in zip(ring, ring[1:]):
        W.beam("brass", e, f, .15, (1., .74, .56), .12)
    t = g(4., -r - 2.); table(t); W.cbox("weave", t + v(-.3, .86, 0), (.5, .04, .36), .1, (.9, .84, .68))
    for i in range(9):
        lathe("brass", t + v(.2 + R.uniform(0, .5), .85, R.uniform(-.2, .2)), [(0, .035), (R.uniform(.02, .08), .035), (.081, .001)], (1, 1, 1), 7)
    THINGS["board"][0](g(-4.2, -r - 1.8)); THINGS["shields"][0](g(7.2, -r + .2) + Z * .6)
    for name, x, z in (("dummy", -2.4, 2.), ("tools", 6.6, -5.9)):
        THINGS[name][0](g(x, z))


def shooting():
    """Archery ground behind the Forest Gate: three lanes to an earthen bank."""
    W.chunk = "range"; b, g = site(121); z0, z1 = -34., 34.; x = 15.2
    path = lambda pts: [g(*p) for p in pts]
    W.fence(path([(-x, z1), (-x, 10), (-x, -12), (-x, z0)]), 1.1); W.fence(path([(x, z1), (x, 10), (x, -12), (x, z0)]), 1.1)
    # Bank: turned earth faced with logs.
    for i in range(34):
        k = -x + 1 + (2 * x - 2) * (i + .5) / 16; W.boulder(g(k, -29.5) - UP * .6, (3.2, 4.2 + R.uniform(-.4, .5), 4.6), i, tone((1.5, 1.45, 1.3)), "clod", False)
        W.beam("wood", g(k, -26.8, -.5), g(k, -26.9, 1.5 + R.uniform(-.15, .2)), 1.7, tone(BOARD, .6, .9), .2)
    W.cbox_solid(g(0, -28.5), 1, 1); W.solid([g(e * x, z, y) for y in (-.5, 3.4) for e, z in ((-1, -31), (1, -31), (1, -26.9), (-1, -26.9))], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)])
    for i in range(3):
        k = (i - 1) * 9.; c = g(k, -22. + i * 0, 1.45)
        for s in (-1, 1):
            W.beam("wood", c + v(s * .75, -2., .5), c + v(s * .3, 1.2, -.05), .13, DARKWOOD)
        W.beam("wood", c + v(0, -2., -1.3), c + v(0, 1.1, -.1), .13, DARKWOOD); d = unit(v(0, .2, 1)); u = np.cross(UP, d); t = np.cross(d, u); n = 20; q = lambda r, h=0.: [c + (u * math.cos(2 * math.pi * j / n) + t * math.sin(2 * math.pi * j / n)) * r + d * h for j in range(n)]
        for r, h, col, mat in ((1.1, .16, (.95, .85, .6), "thatch"), (.78, .17, (.5, .14, .1), "cloth"), (.5, .18, (.88, .82, .68), "cloth"), (.2, .19, (.42, .1, .08), "cloth")):
            W.quad(mat, q(r, h), [(math.cos(j) * r, math.sin(j) * r) for j in range(n)], col, d)
        for a, e, f, h in zip(q(1.1, .16), q(1.1, .16)[1:] + q(1.1, .16)[:1], q(1.1, -.14)[1:] + q(1.1, -.14)[:1], q(1.1, -.14)):
            W.quad("thatch", [a, e, f, h], [(0, 0), (.3, 0), (.3, .3), (0, .3)], (.8, .7, .48), (a + f) / 2 - c)
        for j in range(4 + i):
            p = c + (u * R.gauss(0, .34) + t * R.gauss(0, .34)) + d * .18; e = p + d * .62 + UP * R.uniform(-.08, .04); W.beam("haft", p, e, .025, (.85, .72, .5)); W.beam("cloth", e - d * .16, e, .07, (.85, .82, .76), .012)
        for z in (-14., -4., 6., 16.):     # lane posts
            for s in (-4.5,) + ((4.5,) if i == 2 else ()):
                W.beam("wood", g(k + s, z, -.4), g(k + s, z, .75), .12, DARKWOOD); W.beam("cloth", g(k + s, z, .7), g(k + s, z - 9.8, .7), .03, (.6, .5, .35))
        W.beam("trim", g(k - 3.2, 23.), g(k + 3.2, 23.), .35, PALE, .2); lathe("hide", g(k + 1.6, 22.2), [(-.1, .13), (.7, .17), (.72, .14)], (.7, .55, .4), 8)
        for j in range(7):
            e = g(k + 1.6 + R.uniform(-.09, .09), 22.2 + R.uniform(-.09, .09)); W.beam("haft", e + UP * .2, e + UP * 1.02, .022, (.85, .72, .5)); W.beam("cloth", e + UP * .88, e + UP * 1.03, .06, (.8, .76, .7), .01)
    # Shelter with a rack of bows, spears and benches behind the line.
    c = g(-9.5, 28.5)
    for px in (-3.6, 0, 3.6):
        for pz in (-1.4, 1.4):
            W.beam("wood", c + v(px, -.5, pz), c + v(px, 2.7 + (pz < 0) * .5, pz), .18, DARKWOOD)
    shingles(c + v(-4.1, 3.4, -1.9), c + v(4.1, 3.4, -1.9), c + v(4.1, 2.6, 1.9), c + v(-4.1, 2.6, 1.9), ROOFS["board"])
    for k in range(24):
        W.beam("wood", c + v(-3.6 + k * .313, -.2, 1.45), c + v(-3.6 + k * .313, 1.7, 1.45), .29, tone(BOARD, .6, 1.), .05)
    W.beam("wood", c + v(-3.4, 1.6, 1.2), c + v(3.4, 1.6, 1.2), .1, DARKWOOD)
    for k in range(7):
        q = c + v(-3. + k * 1., .4, 1.1); pts = [q, q + v(.16, .45, 0), q + v(.2, .75, 0), q + v(.16, 1.05, 0), q + v(0, 1.5, 0)]
        for a, e in zip(pts, pts[1:]):
            W.beam("haft", a, e, .045, (.7, .5, .35))
        W.beam("weave", pts[0], pts[-1], .012, (.9, .85, .7))
    for name, px, pz in (("bench", 0., 29.), ("dummy", 6., 27.), ("dummy", 8.2, 28.5), ("shields", 11., 30.), ("board", 11.5, 24.5), ("barrels", 3.4, 30.)):
        THINGS[name][0](g(px, pz))


def park():
    """Garden of Saint Odilia: a ring walk under golden trees, clipped hedges, her statue, the quiet end by the fountain."""
    b, g = site(43); cx, cy = b["x"], b["y"]; W.chunk = "park"
    p = lambda r, a, y=0.: g((750 + 1.14 * r * math.cos(math.radians(a)) - cx) * UNIT, (565 + r * math.sin(math.radians(a)) - cy) * UNIT, y)     # rings of the plan
    def walk(r0, r1, a0, a1, n):
        for i in range(n):
            a, c = a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n
            for m in range(3):
                k0, k1 = r0 + (r1 - r0) * m / 3, r0 + (r1 - r0) * (m + 1) / 3; q = [p(k0, a, .07), p(k1, a, .07), p(k1, c, .07), p(k0, c, .07)]; W.quad("flags", q, [(k[0], k[2]) for k in q], (.92, .88, .76), UP)
    walk(243, 250, -53, -34.5, 16); walk(243, 250, -25.5, -21, 5); walk(224, 270, -44.3, -42.7, 2); walk(224, 270, -32.6, -31.8, 1)
    # Clipped hedges in long boxes, broken by the paths.
    W.chunk = "leaves"; green = [(.13, .18, .07), (.17, .21, .08), (.10, .14, .06), (.28, .20, .07)]
    for r, spans in ((222, ((-53, -46), (-41, -34), (-31, -23))), (272, ((-53, -46), (-41, -34)))):
        for a0, a1 in spans:
            n = round((a1 - a0) * 1.8)
            for i in range(n):
                a = a0 + (a1 - a0) * (i + .5) / n; q = p(r, a); W.cbox("grain", q - UP * .3, (.8, 1.05, .6), -math.radians(a) + math.pi / 2, (.09, .12, .05))
                for _ in range(34):
                    W.leaf_n = (0, 1, 0); W.leaf(q + v(R.uniform(-.5, .5), R.uniform(.1, .95), R.uniform(-.45, .45)), v(R.gauss(0, 1), .8, R.gauss(0, 1)), R.uniform(.35, .6), 1, tone(R.choice(green), .7, 1.4))
                W.cbox_solid(q, .8, 1.)
    W.leaf_n = None
    for i, (r, a) in enumerate(((232, -50), (232, -46.5), (232, -40.5), (232, -37), (261, -51), (261, -47.5), (261, -40), (261, -36.5), (232, -25), (262, -25.5), (230, -34))):
        q = p(r, a); h = R.uniform(4.6, 6.); W.branch(q - UP * .3, UP + X * R.uniform(-.1, .1), h * .95, .24, 3, .14, (.8, .76, .7), .1); W.crown(q + UP * h, (2.3, 1.9, 2.2), 620, 0, castle.GOLD if i % 3 else castle.AMBER, .85); W.cbox_solid(q, .5, 3)
        for _ in range(26):     # leaves on the ground
            W.leaf_n = (0, 1, 0); W.leaf(q + v(R.gauss(0, 1.8), .1, R.gauss(0, 1.8)), v(R.gauss(0, .1), 1, R.gauss(0, .1)), .45, 0, tone(R.choice(castle.GOLD + castle.AMBER), .5, .9))
        W.leaf_n = None
    W.chunk = "park"; q = p(256, -43.5); W.cbox("trim", q - UP * .4, (1.7, 1.1, 1.7), .75, PALE); W.cbox("trim", q + UP * .7, (1.3, .7, 1.3), .75, (.95, .92, .84)); W.statue(q + UP * 1.3, 2.5, .75); W.cbox_solid(q, 1.7, 3)
    for r, a in ((240, -48.5), (240, -38.5), (253, -49.5), (253, -37.), (240, -23.)):
        q = p(r, a); W.cbox("trim", q + v(-.7, -.3, 0), (.24, .75, .4), 0, PALE); W.cbox("trim", q + v(.7, -.3, 0), (.24, .75, .4), 0, PALE); W.beam("wood", q + v(-1.05, .48, 0), q + v(1.05, .48, 0), .42, (.5, .42, .33), .07); W.cbox_solid(q, 1., .5)
    for r, a in ((226, -44.8), (226, -42.2)):       # posts of the way in
        q = p(r, a); W.post(q, -.5, 2., .6, .7); pinnacle(q, q[1] + 2.05, .26, 1.3)
    W.chunk = "park"; THINGS["shrine"][0](p(262, -30.)); THINGS["garden"][0](p(229, -29.))


PARTS = {"lamp": lamp, "well": well, "fountain": fountain, "arena": arena, "range": shooting, "park": park, "fir": fir, "tree_a": lambda: tree("tree_a"), "tree_b": lambda: tree("tree_b"), "tree_bare": lambda: tree("tree_bare")}
PARTS |= {f"tree_{k}": (lambda k=k: town_tree(k)) for k in ("oak", "lime", "poplar", "apple", "willow", "dying")} | {k: (lambda k=k: bush(k)) for k in ("bush_a", "bush_b", "hedge", "garden_bed")}

if __name__ == "__main__":
    for name in [k for k in sys.argv[1:] if k in PARTS] or list(PARTS):
        fresh(sum(map(ord, name))); PARTS[name]()
        if name.startswith(("tree", "fir", "bush", "hedge", "garden")):
            W.col.clear()
        export(name, folder="assets/castle/city")
