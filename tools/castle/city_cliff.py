"""Stones and wild growth of the port cliff of Valroche: crags, ledges, scree, sea stacks, roots, ivy, dead trees.

blender --background --python tools/castle/city_cliff.py [-- cliff_crag_a ...]   (or python with the bpy module)
writes assets/castle/city/cliff_*.glb. The cliff stands behind (-Z), the sea lies before (+Z), y = 0 is the foot.
Hanging parts (roots, ivy, snag) have y = 0 at the rim. No collision: scripts/world/valroche_rocks.gd adds it.
"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kit import R, UP, W, castle, export, fresh, tone, unit  # noqa: E402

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


PARTS = {"crag_a": lambda: crag("a"), "crag_b": lambda: crag("b"), "crag_c": lambda: crag("c"), "ledge": ledge, "scree": scree, "boulders": boulders, "slabs": slabs, "reef": reef, "stack": stack, "roots": roots, "ivy": ivy, "snag": snag, "thorn": thorn}

if __name__ == "__main__":
    names = [k.removeprefix("cliff_") for k in sys.argv[1:]]
    for name in [k for k in names if k in PARTS] or list(PARTS):
        fresh(sum(map(ord, name)) + 7); W.chunk = "cliff"; PARTS[name](); W.col.clear(); export("cliff_" + name, folder="assets/castle/city")
