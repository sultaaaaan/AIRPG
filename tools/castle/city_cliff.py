"""Stones and wild growth of the port cliff of Valroche: crags, ledges, scree, sea stacks, roots, ivy, dead trees.
Then what people have built on it and under it: sheds, store caves, burial niches, galleries, hoists, shanties.

blender --background --python tools/castle/city_cliff.py [-- cliff_crag_a ...]   (or python with the bpy module)
writes assets/castle/city/cliff_*.glb. The cliff stands behind (-Z), the sea lies before (+Z), y = 0 is the foot.
Hanging parts (roots, ivy, snag) have y = 0 at the rim. Buildings reach BACK metres behind z = 0, into the rock:
the face is uneven, z = 0 is laid at its foremost point. Galleries have y = 0 at the floor. No collision: scripts/world/valroche_rocks.gd adds it.
"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from city_street import IRONY, SAIL, basket, billet, bones, coil, crate, heap  # noqa: E402
from kit import BOARD, DARKWOOD, R, UP, W, bucket, castle, export, fresh, tone, unit  # noqa: E402
from props import flame, lathe  # noqa: E402

GREY, WARM, WET = (.84, 1.02, 1.22), (1.1, 1.1, 1.06), (.42, .52, .46)
MOSS = [(.44, .42, .13), (.34, .35, .11), (.52, .40, .14), (.27, .29, .10)]
v = lambda x, y, z: np.array([x, y, z], float)


def face(mat, q, col, out):
    """One flat face. The grain of the stone lies level, as in the cliff behind."""
    n = np.cross(q[1] - q[0], q[2] - q[0]) + (np.cross(q[2] - q[0], q[3] - q[0]) if len(q) > 3 else 0)
    if np.linalg.norm(n) < 1e-6:
        return
    a = np.abs(unit(n)); uv = [(p[0], p[2]) for p in q] if a[1] > .7 else [(-p[1] * .85, (p[2] if a[0] > a[2] else p[0]) * 1.45) for p in q]
    W.quad(mat, q, uv, col, out)


def pile(c, rx, rz, height, base=0., taper=.25, lean=(0., 0.), wet=2., grass=True, rough=1., thick=(.7, 2.6), sides=None, tilt=.12, col=None):
    """A stack of broken beds: every bed is a slab with its own outline and split corners."""
    c = np.asarray(c, float); k = sides or R.randint(9, 12); y = base
    ang = [2 * math.pi * (i + R.uniform(-.38, .38)) / k for i in range(k)]; rad = [R.uniform(.72, 1.12) for _ in ang]
    dip = v(R.uniform(-tilt, tilt), 0, R.uniform(-tilt, tilt)); first = True
    while y < base + height - .15:
        h = min(R.uniform(*thick) if R.random() < .7 else R.uniform(.35, .7), base + height - y); last = y + h > base + height - .2
        f = (1 - taper * (y - base) / height) * R.uniform(.88, 1.1); out = [r * f * R.uniform(1 - .13 * rough, 1 + .13 * rough) for r in rad]
        if R.random() < .45:      # a block has fallen out of this bed
            i = R.randrange(k); out[i] *= .72; out[(i + 1) % k] *= .78
        o = c + v(lean[0], 0, lean[1]) * (y - base)
        ring = lambda yy, g, s: [(lambda p: p + UP * (yy + float(np.dot(p - o, dip))))(o + v(math.cos(a) * rx * r * s, 0, math.sin(a) * rz * r * s)) for a, r in zip(ang, g)]
        low, top = ring(y - (.5 if first else .06), out, R.uniform(.93, 1.)), ring(y + h, [r * R.uniform(.92, 1.02) for r in out], .98)
        if h > .9:
            top = [p + UP * R.uniform(-.22, .1) * min(1, h * .4) for p in top]
        t = col or (GREY if R.random() < .6 else WARM); t = tone(t, .74, 1.14); m = o + UP * (y + h / 2)
        for i in range(k):
            j = (i + 1) % k; q = [low[i], low[j], top[j], top[i]]; d = sum(q) / 4 - m; w = min(1., max(0., (y + h / 2 - wet * .4) / max(.1, wet))) if wet else 1.; s = R.uniform(.84, 1.12)
            face("rock", q, tuple((a * b * (1 - w) + a * w) * s for a, b in zip(t, WET)), d)
        # Broken top: a rim of loose edges round a slightly sunken middle.
        mid = sum(top) / k; inner = [mid + (p - mid) * R.uniform(.45, .7) + UP * R.uniform(-.08, .16) for p in top]; mossy = grass and y + h > base + max(1.8, wet)
        for i in range(k):
            j = (i + 1) % k; face("swirl" if mossy else "rock", [top[i], top[j], inner[j], inner[i]], tone((.75, .82, .42) if mossy else tuple(x * 1.1 for x in t), .8, 1.1), UP)
        face("swirl" if mossy else "rock", inner, (.8, .84, .4) if mossy else t, UP)
        if mossy and (last or R.random() < .35):
            tuft(mid, rx * .62, rz * .62, int(6 + rx * rz * (1.6 if last else .8)))
        y += h; first = False
    return c + v(lean[0], 0, lean[1]) * height + UP * (base + height)


def tuft(p, rx, rz, n, size=.55):
    """Dry grass and litter lying on stone."""
    old, W.chunk = W.chunk, "leaves"; W.leaf_n = (0, 1, 0)
    for _ in range(min(n, 70)):
        g, r = R.uniform(0, 6.28), R.random() ** .5; W.leaf(p + v(math.cos(g) * rx * r, R.uniform(.05, .22), math.sin(g) * rz * r), v(R.gauss(0, .7), .7, R.gauss(.3, .7)), size * R.uniform(.7, 1.4), R.choice((1, 2)), tone(R.choice(MOSS), .55, 1.1))
    W.leaf_n = None; W.chunk = old


def stone(p, size, col=None, wet=0.):
    """Angular block: a cube with cut corners, 60 triangles at most."""
    p = np.asarray(p, float); s = np.broadcast_to(np.asarray(size, float), (3,)) / 2; a, b, g = R.uniform(0, 6.28), R.gauss(0, .3), R.gauss(0, .3)
    turn = np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]]) @ np.array([[1, 0, 0], [0, math.cos(b), -math.sin(b)], [0, math.sin(b), math.cos(b)]]) @ np.array([[math.cos(g), -math.sin(g), 0], [math.sin(g), math.cos(g), 0], [0, 0, 1]])
    k = R.randint(6, 8); ang = [2 * math.pi * (i + R.uniform(-.32, .32)) / k for i in range(k)]; r = [R.uniform(.85, 1.2) for _ in ang]
    lv = [(-1, R.uniform(.55, .85)), (R.uniform(-.5, -.1), 1.), (R.uniform(.3, .65), R.uniform(.88, 1.02)), (1, R.uniform(.45, .75))]
    rows = [[p + turn @ (v(math.cos(q) * h * f, y + R.uniform(-.12, .12), math.sin(q) * h * f) * s) for q, h in zip(ang, r)] for y, f in lv]; t = tone(col or (GREY if R.random() < .6 else WARM), .72, 1.12)
    if wet:
        t = tuple(x * (1 - wet) + x * y * wet for x, y in zip(t, WET))
    for a, b in zip(rows, rows[1:]):
        for i in range(k):
            j = (i + 1) % k; q = [a[i], a[j], b[j], b[i]]; face("rock", q, tone(t, .88, 1.1), sum(q) / 4 - p)
    face("rock", rows[-1], tone(t, 1., 1.15), turn @ UP)


def crag(kind):
    """Mass that has parted from the cliff: several piles of different height, blocks at its foot."""
    if kind == "a":     # broad shoulder in steps
        pile(v(-.6, 0, -1.6), 4.2, 3.2, 13.5, taper=.3); pile(v(3.6, 0, -.9), 3.1, 2.7, 9.2, taper=.28); pile(v(-4.2, 0, -.6), 2.8, 2.5, 6.4); pile(v(1.2, 0, 1.4), 2.5, 2., 4.8); pile(v(-1.9, 0, 1.6), 1.9, 1.6, 2.7)
    elif kind == "b":   # low, wide, half fallen
        pile(v(0, 0, -1.2), 3.8, 2.9, 8.4, taper=.2, lean=(.05, .04)); pile(v(4.4, 0, -.4), 2.9, 2.4, 5.2, tilt=.25); pile(v(-3.7, 0, .1), 2.6, 2.4, 4.1, tilt=.3); pile(v(1.5, 0, 1.8), 1.9, 1.6, 2.4, tilt=.35)
    else:               # tall buttress split by a cleft
        pile(v(-1.5, 0, -1.4), 2.6, 2.7, 18.5, taper=.35, lean=(.03, -.03)); pile(v(2., 0, -1.5), 2.3, 2.4, 14.6, taper=.3, lean=(-.02, -.02)); pile(v(.6, 0, .9), 2.2, 1.9, 7.6); pile(v(-3.4, 0, .5), 1.9, 1.8, 4.6); pile(v(3.6, 0, .3), 1.7, 1.6, 3.2)
    for _ in range(9):
        g = R.uniform(.1, 3.04); r = R.uniform(4.6, 6.4); s = R.uniform(.5, 1.5); stone(v(math.cos(g) * r, s * .22, math.sin(g) * r * .62), (s, s * R.uniform(.55, .9), s * R.uniform(.7, 1.1)), wet=.5)


def ledge():
    """Shelf that sticks out of the face, y = 0 is its upper side. Grass on it, roots under it."""
    pile(v(0, 0, -.4), 2.9, 1.7, 1.5, -1.5, taper=-.18, wet=0, tilt=.05, sides=11); pile(v(.7, 0, -.7), 1.9, 1.2, 1.3, -2.7, taper=-.3, wet=0, grass=False, tilt=.05); tuft(v(0, .05, -.2), 2.4, 1.2, 46, .7)
    stone(v(-1.4, .15, -.2), (.9, .6, .7)); stone(v(1.6, .1, -.5), (.6, .5, .5))
    for x in (-1.6, .2, 1.5):
        root(v(x, -.3, 1.1), R.uniform(1., 2.), .05)


def scree():
    """Heap of what came down: big blocks in the middle, rubble at the hem."""
    for i in range(12):     # the earth between the stones
        a, b = math.pi * i / 12, math.pi * (i + 1) / 12; p = lambda g, r, y: v(math.cos(g) * r * 1.35, y, math.sin(g) * r - 1.4)
        for r0, r1, y0, y1 in ((0, 1.7, 2., 1.25), (1.7, 3.6, 1.25, -.1)):
            face("clod", [p(a, r0, y0), p(a, r1, y1), p(b, r1, y1), p(b, r0, y0)], tone((1.5, 1.45, 1.3)), UP)
    for i in range(40):
        g = R.uniform(0, math.pi); r = R.random() ** .7 * 3.9; s = R.uniform(.35, .8) + (1.5 if i < 9 else 0) * (1 - r / 5) * R.uniform(.5, 1.); stone(v(math.cos(g) * r * 1.35, max(0, 2. - r * .55) + s * .12, math.sin(g) * r - 1.4), (s, s * R.uniform(.5, .85), s * R.uniform(.65, 1.1)), wet=.35)
    tuft(v(0, .5, .8), 3.6, 1.6, 22)


def boulders():
    """Three stones that rolled a little further."""
    stone(v(0, .85, 0), (2.7, 2.1, 2.3)); stone(v(1.9, .4, .7), (1.3, 1., 1.1), wet=.4); stone(v(-1.4, .25, 1.2), (.8, .6, .7), wet=.4); stone(v(1., .15, 1.7), (.5, .4, .5)); tuft(v(.1, .1, 0), 1.7, 1.5, 16)


def slabs():
    """Beds that slid off whole and lean on each other."""
    pile(v(-.6, 0, -.3), 2.4, 1.6, 1.1, .1, tilt=.42, thick=(.4, .6), grass=False, sides=7); pile(v(1.3, 0, .5), 1.9, 1.4, .8, .0, tilt=.5, thick=(.35, .5), grass=False, sides=7); pile(v(.2, 0, -.9), 2., 1.2, 1.9, .4, tilt=.35, thick=(.4, .7), sides=8)
    for _ in range(7):
        s = R.uniform(.35, .8); stone(v(R.uniform(-3, 3), s * .2, R.uniform(.6, 2.2)), (s, s * .6, s), wet=.3)


def reef():
    """Low wet teeth just above the tide, y = 0 is the water."""
    for x, z, r, h in ((0, 0, 1.9, 2.6), (2.7, .8, 1.3, 1.4), (-2.6, -.6, 1.5, 1.7), (-1., 2.3, 1.1, .8), (4.6, -.7, .9, .7), (1.2, -2.4, 1.2, 1.1)):
        pile(v(x, 0, z), r, r * .8, h + 2.5, -2.5, taper=.5, wet=2.2, grass=False, tilt=.3, thick=(.5, 1.3), sides=8)


def stack():
    """Pillar of the old shore left standing in the sea, y = 0 is the water."""
    pile(v(0, 0, 0), 3.2, 2.8, 15.5, -3., taper=.38, lean=(.04, 0), wet=2.6); pile(v(2.7, 0, 1.), 2.2, 2., 7.4, -3., wet=2.6); pile(v(-2.7, 0, .6), 2., 1.8, 5., -3., wet=2.6, tilt=.25); pile(v(.3, 0, 2.7), 1.6, 1.4, 4., -3., wet=2.6, grass=False)


def root(p, length, w, wild=.16):
    q, d, n = p, v(R.gauss(0, .25), -.75, R.uniform(.05, .35)), max(4, int(length / .4)); pts = [p]
    for _ in range(n):
        d = unit(d + v(R.gauss(0, wild), -.22, R.gauss(-.05, wild))); q = q + d * length / n; pts.append(q)
    W.tube(pts, [w * (1 - .85 * i / n) for i in range(n + 1)], "bark", 4, tone((.62, .54, .46)), .1)
    return pts


def roots():
    """Torn edge of the turf, y = 0 is the rim."""
    for i in range(13):
        p = v(R.gauss(0, 1.1), R.uniform(-.5, .05), R.uniform(-.1, .35)); pts = root(p, R.uniform(1.2, 4.6), R.uniform(.035, .11))
        if len(pts) > 6:
            root(pts[3], R.uniform(.7, 1.6), .03, .3)
    tuft(v(0, 0, .3), 1.9, .35, 26, .7)


def ivy():
    """Curtain that hangs from the rim over the stone, 7 m long."""
    W.chunk = "leaves"
    for x in (-1.7, -.8, .1, .9, 1.8):
        l = R.uniform(3., 7.); pts = root(v(x, .1, .15), l, .04, .1); n = int(l * 13)
        for i in range(n):
            t = i / n; q = pts[min(len(pts) - 1, int(t * len(pts)))]; W.leaf(q + v(R.gauss(0, .38 * (1.1 - t)), R.uniform(-.2, .2), R.uniform(.02, .3)), v(R.gauss(0, .4), R.gauss(.3, .3), 1), R.uniform(.38, .75), 2, tone(R.choice(castle.IVY + MOSS), .5, 1.05))
    tuft(v(0, .05, .1), 2.4, .3, 24, .7)


def snag():
    """Dead tree that grew out of the rock and never fell, y = 0 at its root."""
    W.chunk = "leaves"; W.branch(v(0, -.3, -.8), v(.25, .35, 1.), 6.2, .3, 2, .2, (.60, .57, .52), .13)
    for _ in range(6):
        root(v(R.gauss(0, .25), -.2, -.1), R.uniform(1., 2.8), .09, .25)
    stone(v(.5, -.6, -.3), (1.3, 1., 1.)); stone(v(-.6, -.5, -.4), (1.1, .8, .9)); tuft(v(0, 0, -.2), .9, .5, 14)


def thorn():
    """Stunted bare tree bent by the sea wind, 3 m high, light enough to stand in dozens."""
    W.chunk = "leaves"; W.branch(v(0, -.4, 0), v(.25, 1, .2), 3.1, .15, 2, .26, (.60, .56, .50), .06)
    for _ in range(3):
        root(v(R.gauss(0, .1), -.05, .05), R.uniform(.6, 1.3), .06, .3)


# --- people on the rock --------------------------------------------------------
BACK = 5.2
DRIFT, TARRED, MASON = (.47, .42, .36), (.24, .20, .17), (.66, .64, .58)
RAGS = [(.40, .36, .30), (.30, .23, .20), (.27, .29, .30), (.46, .42, .33), (.33, .18, .14)]
X, Z = v(1, 0, 0), v(0, 0, 1)


def boards(a, b, low, high, out, hole=None, wide=.3, col=DRIFT, lost=.015):
    """Upright boards from a to b on the ground plan. low and high are heights along the way (0..1), hole = (from, to, sill, head)."""
    a, b = np.asarray(a, float), np.asarray(b, float); l = np.linalg.norm(b - a); t = (b - a) / l; n = max(2, round(l / wide)); w = l / n; across = abs(t[0]) > .7
    low, high = (f if callable(f) else (lambda s, k=f: k) for f in (low, high))
    for i in range(n):
        s = (i + .5) / n; c = a + t * l * s; y0, y1 = low(s), high(s); spans = [(y0, y1)]
        if hole and hole[0] < s * l < hole[1]:
            spans = [(y0, hole[2]), (hole[3], y1)]
        for p, q in spans:
            if q - p < .1:
                continue
            if R.random() > lost:
                j = R.uniform(-.05, .02); k = tone(col, .62, 1.12); lean = t * R.uniform(-.03, .03); W.beam("wood", c + UP * (p + min(0, j)), c + lean + UP * (q + R.uniform(-.09, .05)), *((w * .95, k, .05) if across else (.05, k, w * .95)))
        for p, q in spans:
            if q - p > .1:
                e = c - out * .06; W.quad("dark", [e - t * w / 2 + UP * p, e + t * w / 2 + UP * p, e + t * w / 2 + UP * (q - .06), e - t * w / 2 + UP * (q - .06)], [(0, 0)] * 4, (1, 1, 1), out)


def pole(a, b, w=.13, col=DARKWOOD):
    W.tube([a, (a + b) / 2 + v(R.gauss(0, .03), 0, R.gauss(0, .03)), b], [w * .55, w * .52, w * .46], "bark", 5, tone(col, .9, 1.4), .06)


def roof(a, b, c, d, stones=4, patch=True):
    """Boards weighted with stones, a rag of sailcloth over the worst leak. a-b is the upper edge."""
    W.tiles(a, b, c, d, "board", .05, False); f = lambda s, t: (a + (b - a) * s) * (1 - t) + (d + (c - d) * s) * t
    for _ in range(stones):
        stone(f(R.uniform(.08, .92), R.uniform(.45, .9)) + UP * .16, R.uniform(.24, .4))
    for t in (.35, .8):
        W.beam("wood", f(-.02, t) + UP * .13, f(1.02, t) + UP * .13, .09, tone(TARRED), .06)
    if patch:
        s, t = R.uniform(.1, .5), R.uniform(.1, .35); e = UP * .17; W.cloth(f(s, t) + e, f(s + .34, t) + e, f(s + .36, t + .5) + e, f(s - .02, t + .45) + e, .03, tone(SAIL, .7, .95), .12, 5)


def entry(p, side=1, w=.95, h=1.95, ajar=.5):
    """Plank door in the plane z of p, dark behind it, standing ajar."""
    W.quad("dark", [p - X * w / 2, p + X * w / 2, p + X * w / 2 + UP * h, p - X * w / 2 + UP * h], [(0, 0)] * 4, (1, 1, 1), Z)
    for s in (-1, 1):
        W.beam("wood", p + X * s * (w / 2 + .06) - UP * .1, p + X * s * (w / 2 + .06) + UP * (h + .08), .13, DARKWOOD, .16)
    W.beam("wood", p - X * (w / 2 + .15) + UP * (h + .06), p + X * (w / 2 + .15) + UP * (h + .06), .16, DARKWOOD, .14)
    o = p + X * side * w / 2 + Z * .06; d = v(-side * math.cos(ajar), 0, math.sin(ajar)); n = v(side * math.sin(ajar), 0, math.cos(ajar)); m = 4; e = d * w / m
    for i in range(m):
        q = o + e * i + e * .03; W.box("wood", q + UP * .05, UP * (h - .1 + R.uniform(-.04, .02)), e * .94, n * .05, tone(BOARD, .65, 1.05), bottom=True)
    for y in (.4, 1.45):
        W.box("iron", o + n * .05 + UP * y, d * w * .85, n * .02, UP * .07, IRONY, bottom=True)


def pane(p, w=.5, h=.55, out=Z):
    """Horn window with a cross, lit from within."""
    t = X if abs(out[2]) > .5 else Z; W.quad("lamp", [p - t * w / 2, p + t * w / 2, p + t * w / 2 + UP * h, p - t * w / 2 + UP * h], [(0, 0), (w, 0), (w, h), (0, h)], (.8, .8, .8), out); o = p + out * .03
    for a, b in ((-1, -1), (1, 1)):
        W.beam("wood", o + t * a * w / 2 - UP * .06, o + t * a * w / 2 + UP * (h + .06), .08, DARKWOOD)
    for y in (0, h * .5, h):
        W.beam("wood", o - t * (w / 2 + .05) + UP * y, o + t * (w / 2 + .05) + UP * y, .045 if y == h * .5 else .09, DARKWOOD)
    W.beam("wood", o + UP * 0, o + UP * h, .04, DARKWOOD)


def pipe(p, h):
    lathe("iron", p, [(0, .11), (h, .10)], IRONY, 7); lathe("iron", p + UP * (h + .08), [(0, .2), (.16, .02)], IRONY, 7)
    for g in (0, 2.1, 4.2):
        W.beam("iron", p + UP * (h - .02) + v(math.cos(g), 0, math.sin(g)) * .1, p + UP * (h + .1) + v(math.cos(g), 0, math.sin(g)) * .14, .025, IRONY)


def mesh(f, nu, nv, col=(.40, .35, .27), w=.022):
    """Knotted net over f(s, t), seen from both sides."""
    g = [[f(i / nu, j / nv) + v(R.gauss(0, .02), R.gauss(0, .02), R.gauss(0, .02)) for i in range(nu + 1)] for j in range(nv + 1)]; torn = {(R.randrange(nv), R.randrange(nu)) for _ in range(nu * nv // 14)}
    for j in range(nv + 1):
        for i in range(nu + 1):
            for b, dead in ((g[j][i + 1] if i < nu else None, (j, i) in torn), (g[j + 1][i] if j < nv else None, (j, i) in torn)):
                if b is None or dead:
                    continue
                a = g[j][i]; s = unit(np.cross(unit(b - a), Z)) * (w * (1.8 if j in (0, nv) else 1)); c = tone(col, .7, 1.1)
                for n in (Z, -Z):
                    W.quad("cloth", [a - s, a + s, b + s, b - s], [(0, 0), (.04, 0), (.04, .4), (0, .4)], c, n)


def rag(a, b, h, col, sag=.05):
    """Cloth on a line between a and b, both sides."""
    c, d = b - UP * h * R.uniform(.85, 1.1), a - UP * h * R.uniform(.85, 1.1); W.cloth(a, b, c, d, sag, col, .1, 5); W.cloth(b - Z * .02, a - Z * .02, d - Z * .02, c - Z * .02, sag, tuple(k * .6 for k in col), 0, 2)


def line(a, b, sag=.3, n=5, w=.035, mat="cloth", col=(.42, .35, .25)):
    p = [a + (b - a) * i / n - UP * sag * 4 * (i / n) * (1 - i / n) for i in range(n + 1)]
    for q, r in zip(p, p[1:]):
        W.beam(mat, q, r, w, col)
    return lambda s: a + (b - a) * s - UP * sag * 4 * s * (1 - s)


def chain(a, b):
    n = max(2, int(np.linalg.norm(b - a) / .17)); d = (b - a) / n
    for i in range(n):
        W.beam("iron", a + d * (i - .1), a + d * (i + 1.1), .09 if i % 2 else .03, IRONY, .03 if i % 2 else .09)


def fishes(f, n, l=.3):
    for i in range(n):
        q = f((i + .5) / n); W.beam("scales", q, q - UP * l * R.uniform(.8, 1.1) + X * R.uniform(-.03, .03), .09, tone((.72, .72, .66)), .03)


def shed():
    """Open lean-to of driftwood against the rock, gear and salt fish under it."""
    top = lambda z: 2.35 + (3.1 - z) * .27
    for x in (-2.5, .2, 2.5):
        pole(v(x, -.3, 2.8), v(x + R.uniform(-.08, .08), top(2.8), 2.75), .19)
    W.beam("wood", v(-2.8, top(2.8) + .02, 2.76), v(2.8, top(2.8) - .06, 2.76), .16, DARKWOOD); W.beam("wood", v(-2.8, top(.2) - .02, .2), v(2.8, top(.2) - .02, .2), .14, DARKWOOD)
    for x in (-2.5, .2, 2.5):
        W.beam("wood", v(x, top(-BACK) - .02, -BACK), v(x, top(3.1) + .02, 3.15), .11, DARKWOOD, .13)
    roof(v(-2.9, top(-BACK) + .1, -BACK), v(2.9, top(-BACK) + .16, -BACK), v(2.95, top(3.3) + .1, 3.3), v(-2.95, top(3.3) + .06, 3.3))
    boards((-2.5, 0, -BACK), (-2.5, 0, 2.7), -.2, lambda s: top(-BACK + s * 5.9) - .1, -X); boards((2.5, 0, -BACK), (2.5, 0, 1.4), -.2, lambda s: top(-BACK + s * 4.6) - .1, X)
    W.barrel(v(-1.9, -.03, .9), 1., .38); W.barrel(v(-1.1, -.03, .6), 1., .38); W.barrel(v(-1.8, -.03, 1.8), .8, .31); crate(v(1.8, -.03, .7), .85, .1); crate(v(1.75, .8, .65), .6, .4); crate(v(.8, -.03, .5), .7, -.2); heap(v(.6, 0, 1.9), .7, .4, "cloth", (.21, .18, .14), 3, 9, .25, .7)
    fishes(line(v(-2.3, 2.2, 2.3), v(.1, 2.2, 2.3), .06, 3), 7); basket(v(1.9, 0, 2.), .28, .32, ("scales", (.8, .82, .8))); coil(v(-.35, 0, 1.6), .3, 3, 9)


def hut():
    """Hovel of ship timber with its back in the rock: one door, one window, a stove pipe."""
    top = lambda z: 2.3 + (3.0 - z) * .3; w = 2.3
    boards((-w, 0, 2.9), (w, 0, 2.9), -.2, lambda s: top(2.9) + .05 * math.sin(s * 5), Z, (.75, 1.85, 0, 2.0)); entry(v(-1., 0, 2.9), -1)
    for s in (-1, 1):
        boards((s * w, 0, -BACK), (s * w, 0, 2.9), -.2, lambda k: top(-BACK + 6.1 * k) - .03, X * s); pole(v(s * w, -.3, 2.95), v(s * w, top(2.9) + .05, 2.95), .2)
        W.beam("wood", v(s * (w + .05), .9, -BACK), v(s * (w + .05), 1., 2.95), .07, TARRED, .14)
    pane(v(.95, 1.15, 2.96), .55, .5); roof(v(-w - .35, top(-BACK) + .08, -BACK), v(w + .35, top(-BACK) + .16, -BACK), v(w + .4, top(3.35) + .04, 3.35), v(-w - .4, top(3.35) + .1, 3.35), 6); pipe(v(1.4, top(.8), .8), 1.1)
    W.beam("wood", v(.4, .42, 3.4), v(2., .42, 3.4), .32, tone(BOARD), .06)
    for x in (.55, 1.85):
        W.cbox("trim", v(x, -.1, 3.4), (.2, .5, .28), 0, MASON)
    bucket(v(-2., 0, 3.3)); W.barrel(v(2.75, -.03, 2.4), .95, .36); stone(v(-1., .02, 3.35), (1.2, .2, .7))


def cave():
    """Store cut into the rock: masonry cheeks, a frame of ship timber, a heavy door thrown open on the dark."""
    for s in (-1, 1):
        y = -.3
        while y < 3.3:
            h = R.uniform(.38, .6); o = R.uniform(-.1, .1); W.box("trim", v(s * 1.42, y, -BACK), v(s * (1.15 + o), 0, 0), v(0, 0, BACK + .95 + o), UP * (h - .025), tone(MASON, .7, 1.05), bottom=True); y += h
        for z in (.35, 1.2):
            W.beam("wood", v(s * 1.42, -.2, z), v(s * 1.3, 2.75, z), .3, tone(TARRED, .9, 1.3))
        W.beam("wood", v(s * 1.33, 1.9, 1.2), v(s * .6, 2.72, 1.2), .17, TARRED)
    for z in (.35, 1.2):
        W.beam("wood", v(-1.85, 2.86, z), v(1.85, 2.9, z), .34, tone(TARRED, .9, 1.3))
    for i in range(6):
        W.box("wood", v(-1.8 + i * .6, 3.04, -BACK), v(.57, 0, 0), v(0, .02, BACK + 1.5 + R.uniform(-.15, .2)), UP * .08, tone(DRIFT, .6, 1.), bottom=True)
    for i in range(7):
        s = R.uniform(.45, .9); stone(v(-2. + i * .66, 3.35 + s * .2, R.uniform(-.1, .75)), (s, s * .75, s * .9))
    W.quad("dark", [v(-1.5, -.1, .12), v(1.5, -.1, .12), v(1.5, 3., .12), v(-1.5, 3., .12)], [(0, 0)] * 4, (1, 1, 1), Z)
    W.barrel(v(-.9, -.03, .55), 1., .38); W.barrel(v(-.15, -.03, .5), .9, .34); W.barrel(v(-.6, .93, .5), .6, .3, .1); crate(v(.85, -.03, .5), .65, .15)
    o = v(1.5, .06, 1.4); d = unit(v(.8, 0, .75)); n = unit(v(-.75, 0, .8))
    for i in range(5):
        W.box("wood", o + d * .28 * i, UP * (2.45 + R.uniform(-.05, .03)), d * .27, n * .08, tone(BOARD, .6, .95), bottom=True)
    for y in (.4, 1.3, 2.1):
        W.box("iron", o + n * .08 + UP * y, d * 1.35, n * .025, UP * .1, IRONY, bottom=True)
    W.barrel(v(-2.1, -.03, 1.65), .95, .36); coil(v(-1.55, 0, 2.2), .3, 2, 8); stone(v(2.4, .1, 1.3), (.5, .4, .5))


def crypt():
    """The drowned lie here: rows of niches closed by masonry, a mourner between them, candles on the sill."""
    d = 1.0; front = lambda x0, x1, y0, y1, col=MASON: W.box("trim", v(x0, y0, -.3), v(x1 - x0, 0, 0), v(0, 0, d + .3 + R.uniform(-.03, .05)), UP * (y1 - y0), tone(col, .78, 1.08), bottom=True)
    W.box("ashlar", v(-3.5, -.3, -BACK), v(7., 0, 0), v(0, 0, BACK + .1), UP * 4.7, (.8, .78, .74)); W.quad("dark", [v(-3.3, 0, .12), v(3.3, 0, .12), v(3.3, 4.2, .12), v(-3.3, 4.2, .12)], [(0, 0)] * 4, (1, 1, 1), Z)
    front(-3.55, 3.55, -.3, .5); rows = (.5, 1.62, 2.74)
    for a, b in ((-3.55, -3.2), (-1.3, -.95), (.95, 1.3), (3.2, 3.55)):
        y = .5
        while y < 3.85:
            h = min(R.uniform(.35, .6), 3.9 - y); front(a, b, y, y + h - .02); y += h
    for s in (-1, 1):
        for y in rows:
            a, b = sorted((s * 1.3, s * 3.2))
            if y > .5:
                front(a, b, y - .2, y)
            c = (a + b) / 2; kind = R.random()
            if kind < .45:      # sewn into sailcloth
                W.tube([v(a + .12, y + .2, .5), v(c - .3, y + .27, .5), v(c + .4, y + .22, .5), v(b - .12, y + .14, .5)], [.12, .21, .18, .08], "cloth", 7, tone((.5, .46, .38), .7, 1.), .1)
                for k in (-.4, .1, .5):
                    W.beam("cloth", v(c + k, y + .04, .72), v(c + k, y + .42, .66), .05, (.3, .24, .17))
            elif kind < .85:    # bones
                for i in range(4):
                    x = a + .3 + i * .42; lathe("bone", v(x, y, .7 + R.uniform(-.1, .05)), [(0, .07), (.07, .13), (.19, .14), (.28, .05)], tone((.72, .66, .52), .7, 1.), 7)
                    for e in (-.05, .05):
                        W.cbox("dark", v(x + e, y + .11, .82), (.05, .06, .03), 0)
                for i in range(6):
                    q = v(a + R.uniform(.2, 1.5), y + .05 + R.random() * .12, R.uniform(.35, .85)); W.beam("bone", q, q + v(R.uniform(.25, .42), R.uniform(-.03, .05), R.uniform(-.1, .1)), .05, tone((.7, .64, .5), .7, 1.))
            else:
                front(a, b, y, y + .9, (.7, .69, .66)); W.beam("iron", v(c, y + .15, d + .05), v(c, y + .78, d + .05), .07, IRONY); W.beam("iron", v(c - .2, y + .56, d + .05), v(c + .2, y + .56, d + .05), .07, IRONY)
    front(-3.7, -.95, 3.9, 4.25); front(.95, 3.7, 3.9, 4.25); W.statue(v(0, .5, .5), 2.3, 0, (.62, .60, .55))
    for s in (-1, 1):       # pointed hood over the mourner
        for i in range(4):
            g0, g1 = math.radians(8 + i * 15), math.radians(8 + (i + 1) * 15); p = lambda g, r: v(s * (-1.0 + r * math.cos(g)), 3.0 + r * math.sin(g) * 1.02, 0)
            a, b, c, e = p(g0, 1.95), p(g1, 1.95), p(g1, 2.4), p(g0, 2.4); a[0] = s * abs(a[0]); W.box("trim", a - Z * .2, b - a, Z * (d + .3), e - a, tone(MASON, .8, 1.1), bottom=True)
    W.spike(v(0, 5.05, .5), .9, .16); W.cbox("trim", v(0, -.2, 1.55), (4.4, .5, .9), 0, tone(MASON, .8, .95))
    for i in range(13):
        h = R.uniform(.07, .28); q = v(-1.9 + i * .32, .3, 1.55 + R.uniform(-.25, .3)); W.beam("bone", q, q + UP * h, .06, (.95, .86, .68))
        if i % 3 == 0:
            flame(q + UP * h, .03, .12, 0)
    for s in (-1, 1):       # oars of those who did not come back
        a = v(s * 2.9, .1, 1.35); b = v(s * 2.2, 3.3, 1.08); W.beam("haft", a, b, .06, (.5, .42, .32)); W.beam("haft", b, b + unit(b - a) * .7, .2, (.5, .42, .32), .03)


def arch():
    """What is left of the older sea wall: two buttresses, one arch whole, the next one broken off."""
    for x, h in ((-3.3, 8.2), (1.5, 6.6)):
        y, w, z = -.3, 1.7, 2.5
        while y < h:
            e = R.uniform(.5, .8); c = tone(MASON, .66, 1.05)
            if y > h * .45 and w > 1.5:
                w, z = 1.4, 1.75; W.quad("trim", [v(x - .85, y - .1, 2.55), v(x + .85, y - .1, 2.55), v(x + .75, y + .55, 1.7), v(x - .75, y + .55, 1.7)], [(0, 0), (1.7, 0), (1.7, 1), (0, 1)], (.9, .88, .8), v(0, 1, 1))
            k = R.uniform(-.05, .05); last = y + e > h; W.box("trim", v(x - w / 2 + k, y, -BACK), v(w * (.6 if last else 1) + R.uniform(-.05, .05), 0, 0), v(0, 0, BACK + z * (.6 if last else 1) + R.uniform(-.06, .06)), UP * (e - .025), c); y += e
    def ring(x, r, y, g0, g1, n, z=1.2):
        for i in range(n):
            a, b = (math.radians(g0 + (g1 - g0) * k / n) for k in (i + .02, i + .98)); p = lambda g, q: v(x + q * math.cos(g), y + q * math.sin(g) * 1.25, 0)
            W.box("trim", p(a, r) - Z * BACK, p(b, r) - p(a, r), Z * (BACK + z + R.uniform(-.06, .06)), p(a, r + .5) - p(a, r), tone(MASON, .7, 1.1), bottom=True)
    ring(-.9, 1.65, 3.2, 180, 0, 11); ring(3.95, 1.65, 3.0, 180, 108, 5)
    W.box("ashlar", v(-2.5, 5.45, -BACK), v(2.9, 0, 0), v(0, 0, BACK + .8), UP * .95, (.6, .58, .54))
    for x, y in ((-2.45, 5.1), (-1.75, 5.8), (-.9, 6.02), (-.1, 5.8), (.35, 5.1), (-1.8, 6.4), (-1.2, 6.55), (-2.4, 6.2), (-2.5, 6.9)):
        W.box("trim", v(x - .3, y, -BACK), v(R.uniform(.6, .85), 0, 0), v(0, 0, BACK + 1.05 + R.uniform(-.1, .1)), UP * R.uniform(.5, .66), tone(MASON, .66, 1.))
    for _ in range(11):
        s = R.uniform(.35, .85); W.cbox("trim", v(R.uniform(2.6, 5.4), -.08, R.uniform(.3, 2.9)), (s, s * .6, s * .7), R.uniform(0, 3), tone(MASON, .7, 1.), R.uniform(-.2, .2))
    W.beam("iron", v(-3.3, 2.1, 2.5), v(-3.3, 2.1, 2.72), .12, IRONY)
    for i in range(8):      # mooring ring from the time when boats came up to here
        g, k = 2 * math.pi * i / 8, 2 * math.pi * (i + 1) / 8; W.beam("iron", v(-3.3 + .3 * math.sin(g), 1.8 + .3 * math.cos(g), 2.7), v(-3.3 + .3 * math.sin(k), 1.8 + .3 * math.cos(k), 2.7), .07, IRONY)
    tuft(v(-3.3, 8.3, .3), .5, .6, 14); tuft(v(1.4, 6.7, .2), .5, .6, 14); tuft(v(4, .1, 1.5), 1.6, 1., 20)


def gutter():
    """Spring caught in a wooden launder, it drips into a stone trough."""
    a, b = v(-1.6, 3.7, -BACK), v(.3, 2.35, 3.3); d = unit(b - a); s = unit(np.cross(d, UP)); u = np.cross(s, d)
    for i in range(3):
        p, q = a + (b - a) * i / 3, a + (b - a) * (i + 1.04) / 3; c = tone(DRIFT, .6, 1.); W.beam("wood", p, q, .42, c, .05); W.beam("wood", p + s * .2 + u * .12, q + s * .2 + u * .12, .05, c, .26); W.beam("wood", p - s * .2 + u * .12, q - s * .2 + u * .12, .05, c, .26)
    W.quad("steel", [a + s * .18 + u * .12, a - s * .18 + u * .12, b - s * .18 + u * .1, b + s * .18 + u * .1], [(0, 0), (.3, 0), (.3, 6), (0, 6)], (.36, .46, .46), UP)
    for f in (.55, .9):
        q = a + (b - a) * f; W.beam("wood", q - UP * .07 - s * .5, q - UP * .07 + s * .5, .12, TARRED)
        for k in (-1, 1):
            pole(v(q[0] + s[0] * k * .8, -.3, q[2] + s[2] * k * .8), q + s * k * .3, .15)
    e = b + d * .12
    for n in (Z, -Z):
        W.quad("steel", [e - s * .1, e + s * .1, v(e[0] + .16, .5, e[2] + .25), v(e[0] - .16, .5, e[2] + .25)], [(0, 0), (.2, 0), (.2, 2), (0, 2)], (.5, .6, .6), n)
    c = v(.4, 0, 3.6)
    for o, l in ((v(-1.1, 0, -.55), (2.2, .16)), (v(-1.1, 0, .39), (2.2, .16)), (v(-1.1, 0, -.4), (.16, .8)), (v(.94, 0, -.4), (.16, .8))):
        W.box("trim", c + o - UP * .15, v(l[0], 0, 0), v(0, 0, l[1]), UP * .8, tone((.62, .66, .56)))
    W.quad("steel", [c + v(-.95, .52, -.4), c + v(.95, .52, -.4), c + v(.95, .52, .4), c + v(-.95, .52, .4)], [(0, 0), (1.9, 0), (1.9, .8), (0, .8)], (.26, .34, .33), UP); bucket(c + v(-1.6, 0, .2)); bucket(c + v(-1.45, 0, -.35))
    stone(v(-1.6, 3.3, -1.), (1.2, .9, 1.4), wet=.8); stone(v(1.9, .1, 2.6), (.6, .4, .6), wet=.8); tuft(v(.6, .05, 2.6), 1.4, .5, 18)


def hulk():
    """Fore part of a wrecked cog turned keel up on a low wall, a family lives in it. The door looks at +Z."""
    n, m, L = 7, 12, 7.6
    def p(i, j, k=1.):
        t = i / n; f = min(1, (t * 1.25 + .02)) ** .55; g = math.pi * j / m; return v(2.35 * f * math.cos(g) * k, .55 + (2.9 * f ** .6 * math.sin(g) ** .72) * k + .12 * math.sin(t * 3), -L / 2 + L * t)
    for j in range(m):
        c = tone((.33, .28, .235), .7, 1.2)
        for i in range(n):
            q = [p(i, j), p(i + 1, j), p(i + 1, j + 1), p(i, j + 1)]; g = math.pi * (j + .5) / m; W.quad("wood" if R.random() > .02 else "dark", q, [(i * 1.1, j * .3), (i * 1.1 + 1.1, j * .3), (i * 1.1 + 1.1, j * .3 + .27), (i * 1.1, j * .3 + .27)], tone(c, .9, 1.1), v(math.cos(g), math.sin(g) + .1, -.2))
            if j in (2, 4, 8, 10):
                W.beam("wood", p(i, j, 1.01), p(i + 1, j, 1.01), .05, tone(TARRED), .09)
    for i in range(n):
        W.beam("wood", p(i, 6) + UP * .08, p(i + 1, 6) + UP * .08, .2, DARKWOOD, .3)
    W.beam("wood", v(0, .2, -L / 2 - .1), p(0, 6) + UP * .25, .25, DARKWOOD)
    for i in (2, 5):
        for j in range(m):
            W.beam("wood", p(i, j, 1.02), p(i, j + 1, 1.02), .12, tone(TARRED, .9, 1.3), .1)
    for s in (0, m):
        for i in range(n):
            a, b = p(i, s), p(i + 1, s); a[1] = b[1] = 0; o = X * (.22 if s == 0 else -.22); W.box("ashlar", a - o - UP * .3, b - a, o * 1.7, UP * .95, tone((.95, .93, .88), .8, 1.05))
    z = L / 2 - .15; boards((-2.3, 0, z), (2.3, 0, z), -.2, lambda s: .62 + 2.86 * max(.02, 1 - (2 * s - 1) ** 2) ** .34, Z, (1.6, 2.8, 0, 2.05), .28); entry(v(-.1, 0, z), 1); pane(v(1.2, 1.2, z + .06), .5, .5); pane(v(-.1, 2.45, z + .06), .4, .35)
    pipe(p(4, 4) - UP * .2, 1.); W.beam("wood", v(-1.9, .45, z + .5), v(-.95, .45, z + .5), .3, BOARD, .06)
    for x in (-1.8, -1.05):
        W.cbox("trim", v(x, -.1, z + .5), (.2, .52, .26), 0, MASON)
    W.cloth(p(2, 9) + UP * .1, p(4, 9) + UP * .1, p(4, 11, 1.06), p(2, 11, 1.06), .02, tone(SAIL, .6, .8), .2, 5); stone(v(-.1, .0, z + .45), (1.3, .2, .7))


def shanty():
    """Two crooked floors of wreck timber, each its own way. The door looks at +Z."""
    a, b, h, k = 2.2, 1.9, 2.4, 4.75; lean = v(.16, 0, .05); A, B = a + .38, b + .32; wob = lambda s: h + .06 * math.sin(s * 7)
    boards((-a, 0, b), (a, 0, b), -.2, wob, Z, (.75, 1.85, 0, 2.02), .32); boards((-a, 0, -b), (a, 0, -b), -.2, wob, -Z, None, .4)
    for s in (-1, 1):
        boards((s * a, 0, -b), (s * a, 0, b), -.2, wob, X * s, None, .36)
        for t in (-1, 1):
            pole(v(s * a, -.3, t * b), v(s * a, h, t * b), .24); W.beam("wood", v(s * A, h + .05, t * B) + lean, v(s * A, k, t * B) + lean * 1.8, .17, DARKWOOD)
            W.beam("wood", v(s * a, 1.6, t * b), v(s * A, h, t * B) + lean, .12, DARKWOOD)
    entry(v(-.9, 0, b), -1); pane(v(1.05, 1.1, b + .06), .6, .55)
    for t in (-1, 0, 1):
        W.beam("wood", v(-A - .25, h + .04, t * B) + lean, v(A + .25, h + .04, t * B) + lean, .2, tone(TARRED, 1., 1.3))
    W.quad("wood", [v(-A, h - .06, -B) + lean, v(A, h - .06, -B) + lean, v(A, h - .06, B) + lean, v(-A, h - .06, B) + lean], [(0, 0), (5, 0), (5, 4), (0, 4)], (.3, .26, .22), -UP)
    top = lambda s: k + 1.6 * (1 - abs(2 * s - 1)) - .05; c = (.40, .36, .33)
    boards(v(-A, 0, B) + lean, v(A, 0, B) + lean, h + .1, top, Z, (1.95, 3.05, 3.1, 3.85), .34, c); boards(v(-A, 0, -B) + lean, v(A, 0, -B) + lean, h + .1, top, -Z, None, .43, c)
    for s in (-1, 1):
        boards(v(s * A, 0, -B) + lean, v(s * A, 0, B) + lean, h + .1, k, X * s, None, .4, c)
    pane(v(-.05, 3.15, B + .06) + lean, .85, .62); r = lean * 1.4; e = .45; y = k + 1.72
    for s in (-1, 1):
        roof(*(q + r for q in ((v(0, y, -B - e), v(0, y + .08, B + e)) if s > 0 else (v(0, y + .08, B + e), v(0, y, -B - e)))), *(q + r for q in ((v(A + e, k - .22, B + e), v(A + e, k - .3, -B - e)) if s > 0 else (v(-A - e, k - .3, -B - e), v(-A - e, k - .16, B + e)))), 2, s > 0)
    W.beam("wood", v(0, y + .06, -B - e - .1) + r, v(0, y + .14, B + e + .2) + r, .2, TARRED); pipe(v(-1.3, k + .8, -.6), 1.5)
    W.ladder(v(a + .95, -.05, .9), v(A + .22, h + .9, .5), .5, Z); W.barrel(v(a + .5, -.03, -1.), .95, .36); W.barrel(v(-a - .45, -.03, 1.2), .8, .31); stone(v(-.9, .0, b + .5), (1.2, .22, .7))
    f = line(v(-A, 3.6, B) + lean * 1.4 + Z * .1, v(-A - 1.2, 3.75, B + 1.1), .05, 2); W.beam("wood", v(-A + .2, 3.5, B - .1) + lean, v(-A - 1.3, 3.8, B + 1.2), .07, DARKWOOD); rag(f(.25), f(.95), .8, tone(R.choice(RAGS)))


def ribs():
    """Hull on the stocks: keel, frames, the first planks, props all round. Long side along X."""
    n = 11; L = 10.5; st = lambda t: (1 - abs(2 * t - 1) ** 2.6) ** .6
    def p(t, g):
        f = st(t); q = math.sin(g * math.pi / 2); return v(-L / 2 + L * t + (.5 * (2 * t - 1) * g), .75 + 2.9 * g ** 1.7 + .5 * (2 * t - 1) ** 2, 1.9 * (.22 + .78 * f) * q)
    for x in (-3.8, -1.3, 1.3, 3.8):
        W.cbox("wood", v(x, -.1, 0), (.4, .42, 1.1), 0, tone(TARRED)); W.cbox("wood", v(x, .32, 0), (.38, .3, .7), 0, tone(TARRED, 1., 1.4))
    W.beam("wood", v(-L / 2, .75, 0), v(L / 2, .75, 0), .3, tone(DRIFT, .8, .9), .34)
    for s, h in ((-1, 3.9), (1, 4.6)):
        a, b, c = v(s * L / 2, .7, 0), v(s * (L / 2 + .45), 1.9, 0), v(s * (L / 2 + .75), h, 0); W.beam("wood", a, b, .28, DRIFT); W.beam("wood", b, c, .26, DRIFT)
    for i in range(1, n):
        t = i / n; c = tone(DRIFT, .75, 1.15); cut = R.choice((1., 1., 1., .75))
        for s in (-1, 1):
            q = [p(t, g * cut) * v(1, 1, s) for g in (0, .2, .45, .72, 1.)]
            for a, b in zip(q, q[1:]):
                W.beam("wood", a, b, .15, c, .17)
    for s, rows in ((1, (.12, .22, .32, .42)), (-1, (.12, .22, .32, .42, .52, .62))):
        for g in rows:
            t0, t1 = (.06, .94) if g < .4 else (.06, R.uniform(.45, .7)); c = tone(BOARD, .7, 1.1); m = 6
            for i in range(m):
                a, b = (p(t0 + (t1 - t0) * k / m, g) * v(1, 1, s * 1.07) - UP * .06 for k in (i, i + 1)); W.beam("wood", a, b, .06, c, .3)
    for s in (-1, 1):
        for t in (.2, .5, .8):
            a = p(t, .75) * v(1, 1, s); W.beam("wood", v(a[0] + R.uniform(-.3, .3), -.2, s * 3.1), a, .13, DARKWOOD)
    W.ladder(v(.8, -.05, 2.9), v(.8, 3.2, 1.75), .5, X); billet(v(-3.6, .12, 2.7), v(-.9, .12, 2.9), .14); billet(v(-3.4, .12, 3.05), v(-.7, .12, 3.2), .15); crate(v(2.7, -.03, 2.7), .6, .3); heap(v(3.8, -.03, 2.3), .7, .22, "wood", (.75, .6, .42), 2, 8, .2)


def netpoles():
    """Nets drying on tall poles. Long side along X, seen from both sides."""
    xs = (-4.2, 0, 4.2); hs = (4.3, 4.7, 4.1)
    for x, h in zip(xs, hs):
        pole(v(x, -.3, 0), v(x + .1, h, 0), .24)
        for s in (-1, 1):
            W.beam("wood", v(x, -.2, s * 1.3), v(x + .05, h * .62, 0), .09, DARKWOOD)
    for i in (0, 1):
        a, b = v(xs[i], hs[i] - .15, .05), v(xs[i + 1], hs[i + 1] - .15, .05); f = line(a, b, .35, 4, .045); drop = 3.1 if i == 0 else 2.6; g = 1. if i == 0 else .82
        mesh(lambda s, t, f=f, drop=drop, g=g: f(.04 + s * .92 * g) - UP * t * drop * (.9 + .12 * math.sin(s * 7)) + v(.25 * t * math.sin(s * 6), 0, .16 * math.sin(s * 9 + t * 3)), 13, 8)
        for k in range(7):
            q = f(.06 + k * .13 * g); lathe("wood", q - UP * .12, [(0, .03), (.06, .08), (.12, .03)], (.55, .4, .28), 5)
    f = line(v(xs[1], 2.6, -.05), v(xs[2], 2.5, -.05), .1, 3); fishes(f, 9, .34); heap(v(1.2, -.03, .8), .8, .35, "cloth", (.21, .18, .14), 3, 9, .25, .7); basket(v(2.6, 0, .7), .32, .36, ("scales", (.8, .82, .8))); basket(v(-2.4, 0, .6), .3, .34)


def struts(xs, deep, col=DARKWOOD):
    """What carries a gallery: joists run into the rock, raking struts under them."""
    for x in xs:
        W.beam("wood", v(x, -.2, -BACK), v(x, -.2, deep + .2), .2, tone(col, .9, 1.3), .22); W.beam("wood", v(x, -.3, deep - .1), v(x + .05, -3.2 - deep * .5, -BACK * .72), .19, tone(col, .9, 1.3))
        W.beam("wood", v(x, -.3, .6), v(x, -2.1, -1.3), .13, tone(col, .9, 1.3))
    W.beam("wood", v(xs[0] - .3, -.36, deep - .15), v(xs[-1] + .3, -.36, deep - .15), .17, TARRED); W.beam("wood", v(xs[0] - .1, -2.35, .25), v(xs[-1] + .1, -2.45, .25), .12, TARRED)


def floor(x0, x1, deep):
    n = round((x1 - x0) / .33); w = (x1 - x0) / n
    for i in range(n):
        if R.random() > .04:
            W.box("wood", v(x0 + i * w, -.09, -BACK * .8), v(w * .94, 0, 0), v(0, R.uniform(-.02, .02), BACK * .8 + deep + R.uniform(-.08, .2)), UP * .06, tone(DRIFT, .55, 1.05), bottom=True)


def rails(x0, x1, z, gap=None):
    n = max(2, round((x1 - x0) / 1.5)); xs = [x0 + (x1 - x0) * i / n for i in range(n + 1)]
    for x in xs:
        W.beam("wood", v(x, -.4, z), v(x + R.uniform(-.05, .05), 1.1, z + R.uniform(-.03, .05)), .1, DARKWOOD)
    for y in (.55, 1.05):
        for a, b in zip(xs, xs[1:]):
            if not gap or not gap[0] < (a + b) / 2 < gap[1]:
                W.beam("wood", v(a - .06, y + R.uniform(-.06, .06), z + .03), v(b + .06, y + R.uniform(-.06, .06), z + .03), .07, tone(DRIFT, .6, 1.), .11)


def gallery():
    """Open staging hung on the face: a scrap of roof, stores, a ladder down."""
    struts((-3.4, -1.2, 1.2, 3.4), 2.); floor(-3.8, 3.8, 2.); rails(-3.7, 3.7, 1.95, (1.4, 2.9)); top = lambda z: 2.3 + (2.2 - z) * .3
    for x in (-3.5, -.6):
        W.beam("wood", v(x, -.1, 1.8), v(x, top(1.8), 1.8), .14, DARKWOOD); W.beam("wood", v(x, top(-BACK) - .05, -BACK), v(x, top(2.2) - .05, 2.2), .11, DARKWOOD)
    roof(v(-3.9, top(-BACK) + .02, -BACK), v(-.2, top(-BACK) + .08, -BACK), v(-.2, top(2.4) + .03, 2.4), v(-3.9, top(2.4), 2.4), 3)
    W.barrel(v(-2.9, -.03, .7), .95, .36); W.barrel(v(-2.1, -.03, .6), .95, .36); crate(v(-1.1, -.03, .8), .75, .2); crate(v(.4, -.03, .6), .6, .5); coil(v(1.2, 0, 1.2), .3, 3, 9); W.ladder(v(2.2, -5.6, 1.35), v(2.2, 1.0, 2.2), .6, X)
    f = line(v(-3.4, 2.2, 1.85), v(-.7, 2.2, 1.85), .05, 2); rag(f(.1), f(.4), .9, tone(R.choice(RAGS))); rag(f(.55), f(.8), .7, tone(R.choice(RAGS))); mesh(lambda s, t: v(-.1 + s * 1.5, .98 - t * 1.9, 2.12 + .08 * math.sin(s * 8 + t * 4)), 6, 7)


def cabin():
    """Watcher's or smuggler's cabin that clings to the face, lit at night and by day."""
    struts((-2.7, -.9, .9, 2.7), 2.1); floor(-3.1, 3.1, 2.1); top = lambda z: 2.35 + (1.5 - z) * .38; x0, x1 = -2.8, 1.; z = 1.25
    boards((x0, 0, z), (x1, 0, z), -.05, lambda s: top(z) - .02, Z, (2.0, 2.9, 0, 0)); pane(v(-1.8, 1.0, z + .06), .7, .6); entry(v(.2, 0, z + .04), 1, .85, 1.9, .25)
    for x, s in ((x0, -1), (x1, 1)):
        boards((x, 0, -BACK), (x, 0, z), -.05, lambda k: top(-BACK + k * (BACK + z)) - .05, X * s, None, .36); W.beam("wood", v(x, -.3, z + .03), v(x, top(z), z + .03), .16, DARKWOOD)
    roof(v(x0 - .35, top(-BACK) + .05, -BACK), v(x1 + .4, top(-BACK) + .1, -BACK), v(x1 + .4, top(1.75) + .06, 1.75), v(x0 - .35, top(1.75) + .02, 1.75), 5); pipe(v(-2.1, top(.3), .3), 1.2); rails(-3., 3., 2.05); W.barrel(v(1.7, -.03, .6), .9, .34); crate(v(2.5, -.03, .7), .6, .2)
    f = line(v(x1 + .1, 2.1, 1.3), v(3., 1.95, 2.05), .06, 2); W.beam("wood", v(3., -.1, 2.05), v(3.02, 2.05, 2.05), .1, DARKWOOD); rag(f(.2), f(.8), .85, tone(R.choice(RAGS)))
    for i in range(3):
        W.beam("cloth", v(2.6 + i * .12, -.15, 2.2), v(2.6 + i * .15, -2.5 - i, 2.2), .035, (.42, .35, .25))


def bridge():
    """Rope bridge of 10 m along X, y = 0 where it is tied."""
    s = 1.05; f = lambda x: -s * (1 - (x / 5) ** 2); n = 27
    for i in range(n):
        x = -4.9 + 9.8 * i / (n - 1)
        if R.random() > .1:
            W.beam("wood", v(x, f(x), -.45), v(x + R.uniform(-.04, .04), f(x) + R.uniform(-.03, .03), .5), .24, tone(DRIFT, .55, 1.05), .045)
    for z in (-.42, .42):
        p = [v(-5 + i * 1.25, f(-5 + i * 1.25), z) for i in range(9)]
        for a, b in zip(p, p[1:]):
            W.beam("cloth", a - UP * .04, b - UP * .04, .06, (.42, .35, .25)); W.beam("cloth", a + UP * 1.0, b + UP * 1.0, .05, (.42, .35, .25)); W.beam("cloth", a, (a + b) / 2 + UP, .025, (.42, .35, .25)); W.beam("cloth", b, (a + b) / 2 + UP, .025, (.42, .35, .25))


def hoist():
    """Beam over the drop with a pulley, a netful of cargo on the rope. y = 0 is the beam."""
    W.beam("wood", v(0, -.1, -BACK), v(0, .15, 3.5), .28, DARKWOOD, .32); W.beam("wood", v(0, -2.6, -BACK * .7), v(0, 0, 1.9), .2, DARKWOOD)
    for s in (-1, 1):
        W.beam("wood", v(s * 1.6, -.15, -BACK * .8), v(0, .02, 1.7), .15, DARKWOOD); W.beam("iron", v(s * .1, .1, 3.2), v(s * .1, -.6, 3.2), .05, IRONY)
    c = v(0, -.5, 3.2); q = [c + v(0, math.sin(g), math.cos(g)) * .27 for g in np.linspace(0, 2 * math.pi, 9)]
    for a, b in zip(q, q[1:]):
        W.beam("wood", a, b, .11, tone(BOARD), .1); W.beam("wood", c, a, .05, TARRED)
    e = v(0, -5.2, 3.47); W.beam("cloth", v(0, -.5, 3.47), e, .05, (.42, .35, .25)); W.beam("cloth", v(0, -.5, 2.93), v(.9, -6.4, .2), .045, (.42, .35, .25)); o = e - UP * 1.75
    W.barrel(o + v(-.3, .15, .1), .85, .33); W.barrel(o + v(.35, .2, -.15), .8, .31); crate(o + v(.05, .75, .1), .6, .5)
    r = lambda t: .95 * math.sin(math.pi * min(1, .12 + t * .8)) ** .7
    for i in range(9):
        g = 2 * math.pi * i / 9; p = [o + v(math.cos(g) * r(1 - t) * .9, -.05 + t * 1.8, math.sin(g) * r(1 - t) * .9) if t < 1 else e for t in (0, .2, .45, .7, 1)]
        h = [o + v(math.cos(g + .7) * r(1 - t) * .9, -.05 + t * 1.8, math.sin(g + .7) * r(1 - t) * .9) if t < 1 else e for t in (0, .2, .45, .7, 1)]
        for k in range(4):
            W.beam("cloth", p[k], h[k + 1] if k < 3 else e, .035, (.45, .37, .26)); W.beam("cloth", h[k], p[k + 1] if k < 3 else e, .035, (.45, .37, .26))
    coil(v(0, .28, .3), .26, 2, 8)


def hung():
    """Nets and wet clothes on ropes between pegs driven into the face, 9 m, y = 0 is the upper rope."""
    for x, y in ((-4.5, 0), (4.5, .3), (.3, -.1)):
        W.beam("wood", v(x, y - .25, -BACK), v(x, y + .1, .95), .16, DARKWOOD); W.beam("wood", v(x, y - 1.3, -1.8), v(x, y - .1, .55), .1, DARKWOOD)
    f = line(v(-4.5, .05, .85), v(.3, -.05, .85), .3, 4, .045); g = line(v(.3, -.05, .85), v(4.5, .35, .85), .25, 4, .045); mesh(lambda s, t: f(.04 + s * .9) - UP * t * 3.3 * (.85 + .2 * math.sin(s * 5)) + v(.2 * t * math.sin(s * 6), 0, .15 * math.sin(s * 9 + t * 3)), 14, 9)
    for a, b, h in ((.08, .3, 1.5), (.36, .55, .8), (.6, .74, 1.), (.79, .95, 1.35)):
        rag(g(a), g(b), h, tone(R.choice(RAGS), .8, 1.1))


def cage():
    """Iron cage on a chain from a bracket, y = 0 is the bracket. A smuggler has been in it since spring."""
    W.beam("wood", v(0, -.1, -BACK), v(0, .1, 1.9), .24, DARKWOOD, .28); W.beam("wood", v(0, -1.7, -1.9), v(0, -.05, 1.), .17, DARKWOOD); W.beam("iron", v(0, .25, 1.6), v(0, -.25, 1.6), .1, IRONY, .34); c = v(0, -4.4, 1.6); chain(v(0, -.2, 1.6), c + UP * 1.95)
    n = 8; p = lambda i, r, y: c + v(math.cos(2 * math.pi * i / n) * r, y, math.sin(2 * math.pi * i / n) * r)
    for y, r in ((0, .38), (.75, .46), (1.45, .38)):
        for i in range(n):
            W.beam("iron", p(i, r, y), p(i + 1, r, y), .04, IRONY, .07)
    for i in range(n):
        W.beam("iron", p(i, .38, 0), p(i, .46, .75), .035, IRONY); W.beam("iron", p(i, .46, .75), p(i, .38, 1.45), .035, IRONY); W.beam("iron", p(i, .38, 1.45), c + UP * 1.97, .035, IRONY)
    for s in (-1, 1):
        W.quad("iron", [p(i, .38, .015 + .01 * s) for i in range(n)], [(0, 0)] * n, (.9, .85, .8), UP * s)
    bones(c + UP * .03, .98); chain(v(.03, .0, .9), v(.5, -3.1, .45)); chain(v(-.03, .0, .7), v(-.4, -2.2, .35))


def lantern():
    """Horn lantern on an iron arm, y = 0 where the arm is nailed to the post."""
    W.beam("iron", v(0, -.15, -.12), v(0, .15, -.12), .08, IRONY, .04); W.beam("iron", v(0, .1, -.12), v(0, .16, .55), .04, IRONY); W.beam("iron", v(0, -.12, -.1), v(0, .12, .3), .03, IRONY); W.beam("iron", v(0, .15, .5), v(0, -.02, .5), .02, IRONY); c = v(0, -.42, .5)
    lathe("iron", c, [(-.03, .13), (.02, .13)], IRONY, 6); lathe("iron", c + UP * .3, [(0, .15), (.12, .03)], IRONY, 6)
    for i in range(6):
        g = math.pi * i / 3; W.beam("iron", c + v(math.cos(g) * .115, 0, math.sin(g) * .115), c + v(math.cos(g) * .115, .3, math.sin(g) * .115), .02, IRONY)
    W.beam("bone", c, c + UP * .1, .05, (.95, .86, .68)); flame(c + UP * .09, .05, .17, 0)


PARTS = {"crag_a": lambda: crag("a"), "crag_b": lambda: crag("b"), "crag_c": lambda: crag("c"), "ledge": ledge, "scree": scree, "boulders": boulders, "slabs": slabs, "reef": reef, "stack": stack, "roots": roots, "ivy": ivy, "snag": snag, "thorn": thorn,
         "shed": shed, "hut": hut, "cave": cave, "crypt": crypt, "arch": arch, "gutter": gutter, "hulk": hulk, "shanty": shanty, "ribs": ribs, "netpoles": netpoles,
         "gallery": gallery, "cabin": cabin, "bridge": bridge, "hoist": hoist, "hung": hung, "cage": cage, "lantern": lantern}

if __name__ == "__main__":
    names = [k.removeprefix("cliff_") for k in sys.argv[1:]]
    for name in [k for k in names if k in PARTS] or list(PARTS):
        fresh(sum(map(ord, name)) + 7); W.chunk = "cliff"; PARTS[name](); W.col.clear(); export("cliff_" + name, folder="assets/castle/city")
