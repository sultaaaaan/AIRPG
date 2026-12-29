"""Common parts of everything built in the gothic style: walls, windows, doors, small wood, export.

Start a new model from here, props.py is a short example and house.py a whole building:
    from kit import *
    W.crate(at_origin, .8); export("my_thing")
Units are metres, axes are those of Godot: x right, y up, z to the viewer.
Basic shapes live in shapes.World, looks (the first argument of most calls) in atlas.json.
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
from shapes import P, UP, at, resample, smooth, unit  # noqa: E402,F401

W, R, ROOT = castle.W, castle.R, castle.ROOT
BOARD, DARKWOOD = castle.BOARD, castle.DARKWOOD
IRON = (.16, .14, .13)
SIDE = np.array([1., 0, 0])


def fresh(seed=1):
    """Forget what was built before, so one script can write several models."""
    W.parts.clear(); W.col.clear(); W.chunk = "body"; W.r.seed(seed); R.seed(seed)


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
    yaw = math.atan2(-t[2], t[0]); a, b, y0, _, y1 = h; o = p - n * .24; k = 6; w = (b - a) / k
    W.quad("dark", [o + t * a - n * .06 + UP * y0, o + t * b - n * .06 + UP * y0, o + t * b - n * .06 + UP * y1, o + t * a - n * .06 + UP * y1], [(0, 0)] * 4, (1, 1, 1), n)
    for i in range(k):
        q = o + t * (a + w * (i + .5)); W.beam("wood", q + UP * (y0 + R.uniform(.01, .05)), q + UP * y1, w * .95, tone((.47, .37, .27), .72, 1.1), .06)
    for y in (.42, 1.5):    # straps, nails, ring
        W.beam("trim", o + t * (a + .04) + n * .045 + UP * (y0 + y), o + t * (b - .16) + n * .045 + UP * (y0 + y), .025, IRON, .07)
        for i in range(5):
            W.cbox("trim", o + t * (a + .12 + i * .18) + n * .065 + UP * (y0 + y - .015), (.035, .035, .03), yaw, (.3, .28, .26))
    c = o + t * (b - .17) + n * .075 + UP * (y0 + 1.02); ring = [c + t * .075 * math.cos(g) + UP * .075 * math.sin(g) for g in np.linspace(0, 2 * math.pi, 9)]
    for i in range(8):
        W.beam("trim", ring[i], ring[i + 1], .022, (.34, .31, .28))


def log(a, b, w, col=(.95, .9, .85)):
    """Firewood with pale cut ends."""
    d = unit(b - a); W.tube([a, a + (b - a) * .5, b], [w, w * 1.03, w * .97], "bark", 8, tone(col, .7, 1.05), .07)
    u = unit(np.cross(d, UP if abs(d[1]) < .9 else SIDE)); v = np.cross(d, u); k = R.uniform(.75, 1.1)
    for c, e in ((a, -d), (b, d)):
        q = [c + e * .006 + (u * math.cos(g) + v * math.sin(g)) * w for g in np.linspace(0, 2 * math.pi, 9)[:-1]]
        W.quad("wood", q, [(np.dot(x - c, u) * 2, np.dot(x - c, v) * .6) for x in q], (.86 * k, .68 * k, .47 * k), e)


def wheel(c, axle, w):
    u, v = unit(np.cross(axle, UP)), UP; n = 12; q = [c + (u * math.cos(2 * math.pi * i / n) + v * math.sin(2 * math.pi * i / n)) * w for i in range(n)]
    for i in range(n):
        W.beam("wood", q[i], q[(i + 1) % n], .07, tone(BOARD), .09)
        if i % 2 == 0:
            W.beam("wood", c, q[i], .045, tone(BOARD, .7, .9))
    W.beam("wood", c - axle * .1, c + axle * .1, .14, DARKWOOD)


def bucket(o):
    n = 9; r = lambda y, w: [o + UP * y + np.array([math.cos(g), 0, math.sin(g)]) * w for g in np.linspace(0, 2 * math.pi, n + 1)]
    a, b = r(0, .13), r(.27, .17)
    for i in range(n):
        W.quad("wood", [a[i], a[i + 1], b[i + 1], b[i]], [(0, i * .1), (0, i * .1 + .1), (.3, i * .1 + .1), (.3, i * .1)], tone((.46, .37, .27)), (a[i] + b[i]) / 2 - o)
    W.quad("dark", r(.22, .155)[:-1], [(0, 0)] * n, (1, 1, 1), UP); q = r(.19, .165)
    for i in range(n):
        W.beam("trim", q[i], q[i + 1], .02, IRON, .035)


def boxed(chunk, name, limits=None, ground=lambda z: 0., skip=lambda x, z: False, cell=.08, most=14):
    """Upright boxes that follow what is seen of a chunk between the knee and the head. They become convex
    bodies: the hero meets them, not a hollow shell. ground gives the height under z, skip leaves places free."""
    got = []
    for (c, _), part in W.parts.items():
        q = np.asarray(part.v, float)
        for f in part.f if c == chunk else ():
            for k in range(1, len(f) - 1):
                a, b, e = q[f[0]], q[f[k]], q[f[k + 1]]
                if max(a[1], b[1], e[1]) < -3 or min(a[1], b[1], e[1]) > 4:
                    continue
                n = min(400, int(max(np.linalg.norm(b - a), np.linalg.norm(e - a), np.linalg.norm(e - b)) / (cell * .6)) + 1)
                i, j = np.meshgrid(np.arange(n + 1), np.arange(n + 1)); keep = i + j <= n; got.append(a + (b - a) * (i[keep] / n)[:, None] + (e - a) * (j[keep] / n)[:, None])
    if not got:
        return 0
    g = np.concatenate(got); base = np.vectorize(ground, otypes=[float])(g[:, 2]); h = g[:, 1] - base; g, h = g[(h > .22) & (h < 1.9)], h[(h > .22) & (h < 1.9)]
    if len(g):
        take = ~np.vectorize(skip, otypes=[bool])(g[:, 0], g[:, 2]); g, h = g[take], h[take]
    if not len(g):
        return 0
    x0, x1, z0, z1 = limits or (g[:, 0].min(), g[:, 0].max(), g[:, 2].min(), g[:, 2].max()); nx, nz = max(1, round((x1 - x0) / cell)), max(1, round((z1 - z0) / cell)); w, d = max(.02, (x1 - x0) / nx), max(.02, (z1 - z0) / nz)
    high = np.zeros((nx, nz)); np.maximum.at(high, (np.clip(((g[:, 0] - x0) / w).astype(int), 0, nx - 1), np.clip(((g[:, 2] - z0) / d).astype(int), 0, nz - 1)), h); shape = high > 0
    for _ in range(3):      # small gaps between legs, bars and planks close
        near = np.pad(shape, 1); shape = shape | (near[:-2, 1:-1] & near[2:, 1:-1]) | (near[1:-1, :-2] & near[1:-1, 2:])
    count = 0; seen = np.zeros_like(shape)
    for s in zip(*np.nonzero(shape)):       # every piece by itself
        if seen[s]:
            continue
        todo = [s]; seen[s] = True
        for i, j in todo:
            for q in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1), (i + 1, j + 1), (i - 1, j - 1), (i + 1, j - 1), (i - 1, j + 1)):
                if 0 <= q[0] < nx and 0 <= q[1] < nz and shape[q] and not seen[q]:
                    seen[q] = True; todo.append(q)
        if len(todo) < 3:
            continue
        t = np.array(todo); (a0, b0), (a1, b1) = t.min(0), t.max(0) + 1; every = np.zeros((a1 - a0, b1 - b0), bool); every[t[:, 0] - a0, t[:, 1] - b0] = True; left = every.copy(); size = left.sum(); made = 0; mx, mz = every.shape
        while left.sum() > .03 * size and made < most:
            best = (0,); run = np.zeros(mx, int); wide = np.zeros((mx, mz), int)        # the rectangle that takes most of what is left
            for j in range(mz):
                run = np.where(every[:, j], run + 1, 0); wide[:, j] = run
            sums = np.pad(left.cumsum(0).cumsum(1), ((1, 0), (1, 0))).tolist(); deeps = wide.tolist()
            for j in range(mz):
                for i in range(mx):
                    deep = mz
                    for e in range(i, mx):
                        deep = min(deep, deeps[e][j])
                        if not deep:
                            break
                        gain = sums[e + 1][j + 1] - sums[i][j + 1] - sums[e + 1][j + 1 - deep] + sums[i][j + 1 - deep]
                        if gain > best[0]:
                            best = (gain, i, e + 1, j + 1 - deep, j + 1)
            _, a, b, c, e = best; left[a:b, c:e] = False; made += 1; count += 1; a, b, c, e = a + a0, b + a0, c + b0, e + b0; p, q, r, s_ = x0 + a * w, x0 + b * w, z0 + c * d, z0 + e * d; low = ground((r + s_) / 2); top = low + max(.3, float(high[a:b, c:e].max()))
            W.col[f"{name}{len(W.col)}"] = ([np.array([x, y, z], float) for y in (low - (.4 if low else 0), top) for x, z in ((p, r), (q, r), (q, s_), (p, s_))], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7), (3, 2, 1, 0)])
    return count


def export(name, blend=None, marks=None, folder="assets/castle"):
    """Write everything built so far to <folder>/<name>.glb. marks = {name: point} become empty nodes.
    A chunk named Flame stays a mesh of its own: NightLight animates it."""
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
        m = mesh(chunk if chunk == "Flame" else f"{chunk}_{look}", v, f_); loops = np.empty(len(m.loops), np.int32); m.loops.foreach_get("vertex_index", loops)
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
        mesh(chunk + ("-convcolonly" if chunk.startswith("box") else "_body-colonly"), v, f_)
    for mark, p in (marks or {}).items():
        add(mark, None).location = turn(p[None])[0]
    out = ROOT / folder / f"{name}.glb"
    bpy.ops.export_scene.gltf(filepath=str(out), export_format="GLB", export_vertex_color="ACTIVE", export_yup=True, export_animations=False, export_skins=False, export_morph=False)
    print("saved", out.name, out.stat().st_size // 1024, "KB")
    if blend and "--fast" not in sys.argv:
        bpy.context.preferences.filepaths.save_version = 0
        bpy.ops.wm.save_as_mainfile(filepath=str(ROOT / "docs/art/castle" / f"{blend}.blend"), compress=True)
