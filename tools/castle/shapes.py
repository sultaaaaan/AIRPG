"""Mesh building for the castle. Godot axes: x right, y up, z to the viewer.

The plan was traced over the reference, so points are given as reference pixels:
P(u, v, h) is the spot that lands on pixel (u, v) when it is h metres high.
"""
import math
import random
import numpy as np

PX, SIN, COS = 20.0, math.sin(math.radians(35.264)), math.cos(math.radians(35.264))
UP = np.array([0., 1., 0.])


def P(u, v, h=0.):
    return np.array([(u - 960) / PX, h, ((v - 540) + PX * COS * h) / (PX * SIN)])


def at(p, h):
    return np.array([p[0], h, p[2]])


def unit(a):
    return a / (np.linalg.norm(a) or 1.)


class Part:
    def __init__(self):
        self.v, self.f, self.uv, self.c, self.n, self.smooth = [], [], [], [], [], False


class World:
    def __init__(self):
        self.parts, self.col, self.chunk = {}, {}, "castle"
        self.r = random.Random(5)

    def part(self, mat):
        return self.parts.setdefault((self.chunk, mat), Part())

    # --- raw ---------------------------------------------------------------
    def quad(self, mat, pts, uv, col=(1, 1, 1), out=None, normal=None):
        p = self.part(mat)
        pts = [np.asarray(q, float) for q in pts]
        if out is not None:
            n = np.cross(pts[1] - pts[0], pts[2] - pts[0])
            if np.dot(n, out) < 0:
                pts, uv = pts[::-1], uv[::-1]
        i = len(p.v)
        p.v += pts; p.uv += list(uv); p.c += [col] * len(pts)
        p.n += [normal if normal is not None else (0, 0, 0)] * len(pts)
        p.f.append(tuple(range(i, i + len(pts))))

    def grid(self, mat, pts, uv, cols):
        """Smooth shared-vertex sheet, pts[i][j]."""
        p = self.part(mat); p.smooth = True
        a, b = len(pts), len(pts[0]); i0 = len(p.v)
        for i in range(a):
            for j in range(b):
                p.v.append(pts[i][j]); p.uv.append(uv[i][j]); p.c.append(cols[i][j]); p.n.append((0, 0, 0))
        for i in range(a - 1):
            for j in range(b - 1):
                k = i0 + i * b + j
                p.f.append((k, k + 1, k + b + 1, k + b))

    def solid(self, pts, faces):
        """Collision only."""
        v, f = self.col.setdefault(self.chunk, ([], []))
        i = len(v); v += [np.asarray(q, float) for q in pts]
        f += [tuple(i + k for k in g) for g in faces]

    # --- solids ------------------------------------------------------------
    def box(self, mat, o, a, b, c, col=(1, 1, 1), uv=None, bottom=False, solid=False, top=None, topcol=None):
        """Parallelepiped from corner o, c is the upright edge. uv = (u0,) keeps masonry running."""
        o, a, b, c = (np.asarray(q, float) for q in (o, a, b, c))
        mid = o + (a + b + c) / 2
        la, lb, lc = (np.linalg.norm(q) for q in (a, b, c))
        r = self.r
        ou, ov = (uv[0], o[1]) if uv else (r.random() * 8, r.random() * 8)
        for q, e, le in ((o, a, la), (o + b, a, la), (o, b, lb), (o + a, b, lb)):
            f = [q, q + e, q + e + c, q + c]
            self.quad(mat, f, [(ou, ov), (ou + le, ov), (ou + le, ov + lc), (ou, ov + lc)], col, q + e / 2 + c / 2 - mid)
        f = [o + c, o + a + c, o + a + b + c, o + b + c]
        t = [(ou, ov), (ou + la, ov), (ou + la, ov + lb), (ou, ov + lb)]
        self.quad(top or mat, f, t, topcol or col, c)
        if bottom:
            self.quad(mat, [q - c for q in f], t, col, -c)
        if solid:
            self.solid([o, o + a, o + a + b, o + b, o + c, o + a + c, o + a + b + c, o + b + c],
                       [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])

    def cbox(self, mat, centre, size, yaw=0., col=(1, 1, 1), tilt=0., **k):
        """Box standing on `centre`, size = (length, height, width)."""
        t = np.array([math.cos(yaw), 0, -math.sin(yaw)]); s = np.array([math.sin(yaw), 0, math.cos(yaw)])
        up = unit(UP + t * tilt); t = unit(t - UP * tilt)
        a, b, c = t * size[0], s * size[2], up * size[1]
        self.box(mat, np.asarray(centre, float) - a / 2 - b / 2, a, b, c, col, **k)

    def beam(self, mat, p, q, w, col=(1, 1, 1), h=None):
        p, q = np.asarray(p, float), np.asarray(q, float)
        d = unit(q - p); s = np.cross(d, UP)
        s = unit(s) if np.linalg.norm(s) > .05 else np.array([1., 0, 0])
        u = np.cross(s, d); h = h or w
        o = p - s * w / 2 - u * h / 2
        a, b, c = q - p, s * w, u * h
        mid = o + (a + b + c) / 2; l = np.linalg.norm(a); k = self.r.random() * 5
        for x, e, le in ((o, b, w), (o + c, b, w), (o, c, h), (o + b, c, h)):
            self.quad(mat, [x, x + a, x + a + e, x + e], [(k, k), (k + l, k), (k + l, k + le), (k, k + le)], col, x + a / 2 + e / 2 - mid)
        for x in (o, o + a):
            self.quad(mat, [x, x + b, x + b + c, x + c], [(k, k), (k + w, k), (k + w, k + h), (k, k + h)], col, x + (b + c) / 2 - mid)

    def prism(self, poly, y0, y1, side="ashlar", top="flags", col=(1, 1, 1), topcol=(1, 1, 1), batter=0., solid=True):
        """Upright block over a simple polygon, any winding."""
        poly = [at(p, 0) for p in poly]
        area = sum(poly[i - 1][0] * p[2] - p[0] * poly[i - 1][2] for i, p in enumerate(poly))
        if area < 0:
            poly = poly[::-1]
        n = len(poly); u = self.r.random() * 8
        for i in range(n):
            a, b = poly[i], poly[(i + 1) % n]; l = np.linalg.norm(b - a)
            out = np.cross(b - a, UP); out = unit(out) * 1.
            if side:
                e = out * batter
                self.quad(side, [at(a + e, y0), at(b + e, y0), at(b, y1), at(a, y1)], [(u, y0), (u + l, y0), (u + l, y1), (u, y1)], col, out)
            u += l
        tris = earcut(poly)
        for t in tris:
            q = [at(poly[k], y1) for k in t]
            if top:
                self.quad(top, q, [(p[0], p[2]) for p in q], topcol, UP)
        if solid:
            self.solid([at(p, y0) for p in poly] + [at(p, y1) for p in poly],
                       [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)] + [tuple(k + n for k in t) for t in tris])
        return poly

    # --- masonry details ---------------------------------------------------
    def band(self, path, y, out, high, closed=False, col=(1.02, 1., .96), mat="trim"):
        """String course: straight stones along a path. `out` pushes it both ways."""
        pts = [at(p, y) for p in path]
        if closed:
            pts.append(pts[0])
        for a, b in zip(pts, pts[1:]):
            d = b - a; l = np.linalg.norm(d)
            if l < .01:
                continue
            d /= l; s = np.cross(d, UP); n = max(1, round(l / 1.1))
            for i in range(n):
                j = 1 + self.r.uniform(-.10, .07)
                q = a + d * (l * i / n - (out * .7 if i == 0 else 0)); e = l / n + (out * .7 if i == 0 else 0) + (out * .7 if i == n - 1 else 0)
                self.box(mat, q - s * out, d * (e - .02), s * out * 2, UP * high, tuple(k * j for k in col), bottom=True)

    def quoins(self, corner, a, b, y0, y1, col=(.98, .95, .85), size=1., step=.36):
        """Corner stones, a and b point into the wall along both faces."""
        a, b = unit(at(a, 0)), unit(at(b, 0)); y = y0; k = self.r.random() < .5
        while y < y1 - .05:
            h = min(step * self.r.uniform(.9, 1.1), y1 - y); la, lb = (.50, .27) if k else (.27, .50); k = not k
            la *= size * self.r.uniform(.85, 1.12); lb *= size * self.r.uniform(.85, 1.12); g = .02 + self.r.random() * .03
            j = self.r.uniform(.84, 1.08)
            self.box("trim", at(corner, y) - a * g - b * g, a * (la + g), b * (lb + g), UP * (h - .025), tuple(c * j for c in col), bottom=True)
            y += h

    def post(self, p, y0, y1, w=.95, yaw=math.pi / 4, bands=(), col=(1, 1, 1), solid=True):
        """Square pier with a pointed cap."""
        p = np.asarray(p, float); r = self.r
        self.cbox("ashlar", at(p, y0), (w, y1 - y0, w), yaw, col, uv=(r.random() * 8,), solid=solid)
        t = np.array([math.cos(yaw), 0, -math.sin(yaw)]); s = np.array([math.sin(yaw), 0, math.cos(yaw)])
        for sa, sb in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
            self.quoins(at(p, 0) + t * w / 2 * sa + s * w / 2 * sb, -t * sa, -s * sb, max(y0, y1 - 9), y1, size=.62, step=.32)
        for y in bands:
            self.cbox("trim", at(p, y), (w + .42, .16, w + .42), yaw, (1, .98, .93), bottom=True)
            self.cbox("trim", at(p, y - .18), (w + .22, .18, w + .22), yaw, (.92, .9, .85), bottom=True)
        k = w / 2 + .13
        self.cbox("trim", at(p, y1), (2 * k, .13, 2 * k), yaw, (.98, .96, .91), bottom=True)
        c = [at(p, y1 + .13) + t * k * i + s * k * j for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; tip = at(p, y1 + .13 + w * .3)
        for i in range(4):
            a, b = c[i], c[(i + 1) % 4]
            self.quad("trim", [a, b, tip], [(0, 0), (1, 0), (.5, .7)], (1.02, 1., .95), (a + b) / 2 - at(p, y1) + UP * .5)

    def parapet(self, path, y, low=.75, high=1.6, thick=.55, ruin=.3, merlon=1.7, gap=1.15, seed=0, inward=None, col=(1, 1, 1), solid=True, corbels=0):
        """Battlement along a path. Columns of stones, some of them fallen. corbels = side (+1/-1) for the outer brackets."""
        r = random.Random(seed * 17 + 3)
        pts = resample([at(p, y) for p in path], .42)
        s = 0.; state, left, wreck = 1, merlon * r.uniform(.6, 1), 0.; run = []; u0 = r.random() * 8
        def slab(run):
            if len(run) < 2:
                return
            a, b = run[0][0], run[-1][1]; d = unit(b - a); n = np.cross(d, UP); l = np.linalg.norm(b - a); w = thick + .2; k = r.uniform(.92, 1.10)
            self.box("trim", a - d * .06 - n * w / 2 + UP * run[0][2], d * (l + .12), n * w, UP * .12, (k, k * .985, k * .95), bottom=True)
        for i in range(len(pts) - 1):
            a, b = pts[i], pts[i + 1]; l = np.linalg.norm(b - a); d = (b - a) / max(l, 1e-6); n = np.cross(d, UP)
            left -= l
            if left <= 0:
                state = 1 - state; left = (merlon if state else gap) * r.uniform(.8, 1.25)
                if state:
                    wreck = r.uniform(.3, 1.2) if r.random() < ruin else 0.
            h = high if state else low
            broken = False
            if wreck > 0:
                h2 = h - wreck * r.uniform(.4, 1.1); h2 = max(.18, round(h2 / .22) * .22)
                broken = h2 < h - .05; h = min(h, h2)
            elif r.random() < ruin * .28:
                h -= .24; broken = True
            j = r.uniform(.93, 1.06); w = thick * (r.uniform(.8, 1.05) if broken else 1)
            c = tuple(k * j for k in col)
            self.box("ashlar", a - n * w / 2, b - a, n * w, UP * h, c, uv=(u0 + s,), top="trim", topcol=(1.0 * j, .98 * j, .92 * j))
            if state and not broken:
                if run and abs(run[-1][2] - h) > .01:
                    slab(run); run = []
                run.append((a, b, h))
            else:
                slab(run); run = []
            if broken and r.random() < .4:
                k = r.uniform(.18, .34)
                self.cbox("trim", (a + b) / 2 + UP * h, (k, k * .7, k), r.random() * 3, (1.05, 1.02, .95))
            s += l
        slab(run)
        if solid:
            for a, b in zip(path, path[1:]):
                a, b = at(a, y), at(b, y); d = unit(b - a); n = np.cross(d, UP) * thick / 2; q = [a - n, b - n, b + n, a + n]
                self.solid(q + [k + UP * high * .9 for k in q], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)])
        if corbels:
            self.brackets(path, y, corbels, thick)

    def brackets(self, path, y, side, thick=.55, every=.95):
        """String course with a row of small brackets under it."""
        self.band([at(p, 0) + 0 for p in path], y - .2, thick / 2 + .17, .2, col=(1.05, 1.03, .98))
        self.band(path, y - .38, thick / 2 + .08, .18, col=(.86, .84, .8))
        pts = resample([at(p, 0) for p in path], every)
        for a, b in zip(pts, pts[1:]):
            d = unit(b - a); n = np.cross(d, UP) * side
            o = (a + b) / 2 + n * thick * .5
            self.box("trim", at(o, y - .80) - d * .13, d * .26, n * .16, UP * .43, (.95, .92, .85), bottom=True)
            self.box("trim", at(o, y - 1.02) - d * .08, d * .16, n * .09, UP * .23, (.8, .77, .7), bottom=True)
            self.box("trim", at(o + d * .47, y - .74) - d * .15, d * .30, n * .012, UP * .36, (.30, .28, .26))

    def arches(self, p, q, y0, y1, holes, depth, back=False, mat="ashlar", col=(1, 1, 1), stones=True, n=None):
        """Wall from p to q with arched openings: holes = (s0, s1, spring, crown, pointed)."""
        p, q = at(p, 0), at(q, 0); L = np.linalg.norm(q - p); t = (q - p) / L
        n = n if n is not None else np.cross(UP, t) * -1
        def curve(h, s):
            k = min(1., abs((s - (h[0] + h[1]) / 2) / ((h[1] - h[0]) / 2)))
            if h[4]:
                z = h[4]; e = math.sqrt(max(0, 1 - ((k + z) / (1 + z)) ** 2)) / math.sqrt(1 - (z / (1 + z)) ** 2)
            else:
                e = math.sqrt(max(0, 1 - k * k))
            return h[2] + (h[3] - h[2]) * e
        marks = {0., L}
        for h in holes:
            for i in range(29):
                marks.add((h[0] + h[1]) / 2 - (h[1] - h[0]) / 2 * math.cos(math.pi * i / 28))
        marks = sorted(k for k in marks if 0 <= k <= L); u0 = self.r.random() * 8
        for a, b in zip(marks, marks[1:]):
            if b - a < 1e-4:
                continue
            m = (a + b) / 2; hole = next((h for h in holes if h[0] < m < h[1]), None)
            ya, yb = (curve(hole, a), curve(hole, b)) if hole else (y0, y0)
            for off, o in ((0, n), (depth, -n)) if back else ((0, n),):
                f = [p + t * a - n * off + UP * ya, p + t * b - n * off + UP * yb, p + t * b - n * off + UP * y1, p + t * a - n * off + UP * y1]
                self.quad(mat, f, [(u0 + a, ya), (u0 + b, yb), (u0 + b, y1), (u0 + a, y1)], col, o)
            if hole:
                f = [p + t * a + UP * ya, p + t * b + UP * yb, p + t * b - n * depth + UP * yb, p + t * a - n * depth + UP * ya]
                self.quad(mat, f, [(ya, 0), (ya + .3, 0), (ya + .3, depth), (ya, depth)], col, -UP)
        for h in holes:
            for s, o in ((h[0], t), (h[1], -t)):
                f = [p + t * s + UP * y0, p + t * s - n * depth + UP * y0, p + t * s - n * depth + UP * h[2], p + t * s + UP * h[2]]
                self.quad(mat, f, [(0, y0), (depth, y0), (depth, h[2]), (0, h[2])], col, o)
            if stones:
                w = (h[1] - h[0]) / 2; c = (h[0] + h[1]) / 2; k = int(w * 9) | 1
                arc = [c - w * math.cos(math.pi * i / k) for i in range(k + 1)]
                for a, b in zip(arc, arc[1:]):
                    A, B = p + t * a + UP * curve(h, a), p + t * b + UP * curve(h, b)
                    d = B - A; o = unit(np.cross(d, n)); o = o if np.dot(o, (A + B) / 2 - (p + t * c + UP * h[2])) > 0 else -o
                    j = self.r.uniform(.85, 1.15); l = self.r.uniform(.5, .62)
                    self.box("trim", A + d * .03 - n * .3, d * .94, o * l, n * (.36 + self.r.random() * .05), (1.02 * j, .99 * j, .84 * j), bottom=True)

    def stair(self, a, b, c, d, steps=None, mat="trim", col=(.86, .84, .76), sides=True, cheek=(1.1, 1.08, 1.02)):
        """Flight from the top edge a-b down to the bottom edge d-c (a above d)."""
        a, b, c, d = (np.asarray(k, float) for k in (a, b, c, d)); drop = a[1] - d[1]; n = steps or max(3, round(drop / .15))
        for i in range(n):
            f, g = i / n, (i + 1) / n; y = a[1] - drop * f - drop / n * .0
            p0, p1 = a + (d - a) * f, b + (c - b) * f; q0, q1 = a + (d - a) * g, b + (c - b) * g
            row = self.r.uniform(.86, 1.1); w = p1 - p0; cuts = sorted([0, 1] + [self.r.uniform(.15, .85) for _ in range(max(1, int(np.linalg.norm(at(w, 0)) / 1.6)))])
            for s, e in zip(cuts, cuts[1:]):
                j = self.r.uniform(.85, 1.12); o = at(p0, y - drop / n - .04) + at(w, 0) * s
                k = at(q0 - p0, 0) * (1.12 + self.r.uniform(-.04, .06))
                self.box(mat, o, at(w, 0) * (e - s) * .985, k, UP * (drop / n + .02 + self.r.uniform(-.015, .015)), tuple(z * j * .5 for z in col), topcol=tuple(z * j * row for z in col))
        base = d[1] - .4
        far = unit(at(a - d, 0)) * .45
        self.solid([a, b, b + far, a + far], [(0, 1, 2, 3)])
        self.solid([a, b, c, d, at(a, base), at(b, base), at(c, base), at(d, base)], [(0, 1, 2, 3), (0, 3, 7, 4), (1, 2, 6, 5), (0, 1, 5, 4)])
        if sides:
            for p, q in ((a, d), (b, c)):
                s = unit(at(b - a, 0)) * (.42 if p is a else -.42); o = -s / 2.2
                f = [p + o + UP * .16, q + o + UP * .16, at(q + o, base), at(p + o, base)]
                for k in (o * 0, s):
                    g = [x + k for x in f]; l = np.linalg.norm(at(q - p, 0))
                    self.quad("ashlar", g, [(0, g[0][1]), (l, g[1][1]), (l, base), (0, base)], (1, 1, 1), (s if k.any() else -s))
                m = max(2, round(np.linalg.norm(q - p) / 1.0)); e = (q - p) / m
                for i in range(m):
                    j = self.r.uniform(.92, 1.1); g = p + e * i + o * 1.15 + UP * .14
                    self.box("trim", g, e * .98, s * 1.14, UP * .14, tuple(z * j for z in cheek), bottom=True)
                g = at(q + o, base); self.quad("ashlar", [g, g + s, at(g + s, q[1] + .16), at(g, q[1] + .16)], [(0, base), (.4, base), (.4, q[1]), (0, q[1])], (1, 1, 1), at(q - p, 0))

    # --- roofs -------------------------------------------------------------
    def tiles(self, a, b, c, d, kind="clay", lost=.006, solid=True):
        """Roof slope: a-b is the upper edge, d-c the lower one."""
        a, b, c, d = (np.asarray(k, float) for k in (a, b, c, d)); r = self.r
        L = np.linalg.norm(b - a); H = np.linalg.norm(d - a); n = unit(np.cross(b - a, d - a)); n = n if n[1] > 0 else -n
        f = lambda s, t, o=0.: (a + (b - a) * s) * (1 - t) + (d + (c - d) * s) * t + n * o
        self.quad("wood", [f(0, 0, -.08), f(1, 0, -.08), f(1, 1, -.08), f(0, 1, -.08)], [(0, 0), (L, 0), (L, H), (0, H)], (.2, .18, .16), n)
        self.quad("wood", [f(0, 0, -.12), f(1, 0, -.12), f(1, 1, -.12), f(0, 1, -.12)], [(0, 0), (L, 0), (L, H), (0, H)], (.35, .31, .27), -n)
        if solid:
            self.solid([a, b, c, d], [(0, 1, 2, 3)])
        if kind == "clay":
            cols, rows = max(2, round(L / .36)), max(2, round(H / .52))
            for i in range(cols):
                for j in range(rows):
                    if r.random() < lost:
                        continue
                    s0, s1 = i / cols, (i + 1) / cols; t0, t1 = j / rows - .01, (j + 1.12) / rows; t1 = min(t1, 1.03)
                    e = r.uniform(-.02, .02); k = r.uniform(.62, 1.15); pale = r.random()
                    col = (.50 * k, .275 * k, .215 * k) if pale > .3 else (.56 * k, .41 * k, .34 * k) if pale > .06 else (.30 * k, .24 * k, .21 * k)
                    ring = [(-.02, .02), (.14, .09), (.36, .155), (.58, .155), (.78, .09), (.92, .02), (1.02, .0)]
                    ou = r.random() * 3
                    for (x0, h0), (x1, h1) in zip(ring, ring[1:]):
                        q = [f(s0 + (s1 - s0) * x0, t0, h0 * .8 - .01), f(s0 + (s1 - s0) * x1, t0, h1 * .8 - .01), f(s0 + (s1 - s0) * x1 + e / cols, t1, h1 + .035), f(s0 + (s1 - s0) * x0 + e / cols, t1, h0 + .035)]
                        self.quad("grain", q, [(ou + x0 * .4, 0), (ou + x1 * .4, 0), (ou + x1 * .4, .5), (ou + x0 * .4, .5)], col, n)
                    q = [f(s0 + (s1 - s0) * x + e / cols, t1, h + .035) for x, h in ring] + [f(s1, t1, -.03), f(s0, t1, -.03)]
                    self.quad("grain", q, [(x, 0) for x in range(len(q))], tuple(z * .35 for z in col), d - a)
        else:
            rows = max(2, round(H / .42))
            for j in range(rows):
                s = -r.random() * .4 / L
                while s < 1:
                    w = r.uniform(.42, .78) / L; s0, s1 = max(0, s), min(1, s + w); s += w
                    if s1 - s0 < .1 / L or r.random() < lost:
                        continue
                    t0, t1 = max(0, j / rows - .02), min(1.03, (j + 1.18 + r.uniform(-.06, .10)) / rows); k = r.uniform(.6, 1.25); g = .012 / L
                    col = (.165 * k, .15 * k, .16 * k) if r.random() > .12 else (.21 * k, .17 * k, .155 * k)
                    if kind == "board":
                        col = (.44 * k, .39 * k, .33 * k)
                    sk = r.uniform(-.02, .03); up = .05 + r.uniform(0, .035)
                    q = [f(s0 + g, t0, .0), f(s1 - g, t0, .0), f(s1 - g, t1, up), f(s0 + g, t1 + sk / H, up)]
                    ou, ov = r.random() * 3, r.random() * 3
                    self.quad("grain" if kind != "board" else "wood", q, [(ou, ov), (ou + w * L, ov), (ou + w * L, ov + .5), (ou, ov + .5)], col, n)
                    dn = n * (up + .01)
                    self.quad("grain", [q[3], q[2], q[2] - dn, q[3] - dn], [(0, 0), (.5, 0), (.5, .05), (0, .05)], tuple(z * .6 for z in col), d - a)

    def gable(self, a, b, along, rise, base, kind="clay", wall="ashlar", over=.35, col=(.8, .8, .8), spikes=True):
        """House: a-b is one gable end at eave height, `along` leads to the other."""
        a, b, along = (np.asarray(k, float) for k in (a, b, along)); y = a[1]; m = at((a + b) / 2, y + rise)
        s = unit(at(b - a, 0)); t = unit(at(along, 0)); e = a + along; f = b + along; g = m + along
        drop = rise / np.linalg.norm(at(m - a, 0)) * over
        ins = lambda p, k, h: p + s * k + t * h
        poly = [ins(a, .15, .3), ins(b, -.15, .3), ins(f, -.15, -.3), ins(e, .15, -.3)]
        self.prism(poly, base, y - .05, wall, None, col)
        for p, q, r, o in ((poly[0], poly[1], m + t * .3, -t), (poly[3], poly[2], g - t * .3, t)):
            r = r - UP * .15
            self.quad(wall, [at(p, y - .05), at(q, y - .05), r], [(0, y), (np.linalg.norm(q - p), y), (np.linalg.norm(q - p) / 2, y + rise)], col, o)
        self.tiles(m, g, e - s * over - UP * drop, a - s * over - UP * drop, kind)
        self.tiles(m, g, f + s * over - UP * drop, b + s * over - UP * drop, kind)
        n = max(2, round(np.linalg.norm(along) / .5))
        for i in range(n):
            j = self.r.uniform(.8, 1.05); p = m + along * i / n; q = m + along * (i + .97) / n
            self.beam("trim", p + UP * .1, q + UP * .1, .3, (.72 * j, .7 * j, .67 * j), .22)
        for o, end in ((m, a), (m, b), (g, e), (g, f)):
            k = s * over * (1 if end is b or end is f else -1) - UP * drop
            d = end + k - o; c = max(2, round(np.linalg.norm(d) / .55))
            for i in range(c):
                j = self.r.uniform(.75, 1.05)
                self.beam("trim", o + d * i / c + UP * .1, o + d * (i + .97) / c + UP * .1, .26, (.62 * j, .6 * j, .58 * j), .26)
        if spikes:
            for p in (m, g):
                self.cbox("trim", p, (.6, .55, .6), math.pi / 4, (.85, .84, .8)); self.spike(p + UP * .5, 1.0)
            for p in (a, b, e, f):
                self.spike(p + UP * .1, 1.5)

    def spike(self, p, h, w=.2):
        self.cbox("trim", p, (w * 1.5, h * .25, w * 1.5), math.pi / 4, (.6, .59, .57))
        b = p + UP * h * .25
        for i in range(4):
            q, k = math.pi / 2 * i, math.pi / 2 * (i + 1); A = b + np.array([math.cos(q), 0, math.sin(q)]) * w; B = b + np.array([math.cos(k), 0, math.sin(k)]) * w
            self.quad("trim", [A, B, p + UP * h], [(0, 0), (.2, 0), (.1, 1)], (.62, .6, .58), (A + B) / 2 - b + UP * .05)
        self.cbox("trim", p + UP * h * .62, (w * 1.1, .07, w * 1.1), 0, (.7, .68, .66))

    # --- nature ------------------------------------------------------------
    def tube(self, pts, radii, mat="bark", sides=7, col=(1, 1, 1), knots=.12):
        p = self.part(mat); p.smooth = True; r = self.r; ring0 = len(p.v); u = 0.; side = None
        for i, q in enumerate(pts):
            d = unit((pts[min(i + 1, len(pts) - 1)]) - (pts[max(i - 1, 0)]))
            if side is None:
                side = np.cross(d, UP if abs(d[1]) < .9 else np.array([1., 0, 0]))
            side = unit(side - d * np.dot(side, d)); s2 = np.cross(d, side)
            if i:
                u += np.linalg.norm(q - pts[i - 1])
            for k in range(sides + 1):
                g = 2 * math.pi * (k % sides) / sides; w = radii[i] * (1 + (hashf(i, k % sides) - .5) * 2 * knots)
                p.v.append(q + (side * math.cos(g) + s2 * math.sin(g)) * w); p.uv.append((k / sides * max(.6, radii[0] * 5), u * .7)); p.c.append(col); p.n.append((0, 0, 0))
        m = sides + 1
        for i in range(len(pts) - 1):
            for k in range(sides):
                o = ring0 + i * m + k
                p.f.append((o, o + 1, o + m + 1, o + m))

    def branch(self, p, d, length, radius, level, wild, col, up=.12, tips=None):
        r = self.r; n = max(3, int(length / max(.22, radius * 1.5)))
        n = min(n, 11); pts, rad = [p], [radius]; d = unit(d); q = p
        kids = []
        for i in range(n):
            k = np.array([r.gauss(0, 1), r.gauss(0, .7), r.gauss(0, 1)]) * wild
            d = unit(d + k + UP * up); q = q + d * length / n; f = (i + 1) / n
            pts.append(q); rad.append(max(.022, radius * (1 - f * .70)))
            if level > 0 and f > .22 and r.random() < (.62 if level > 1 else .5):
                kids.append((q, d, rad[-1], f))
        self.tube(pts, rad, sides=9 if radius > .25 else 6 if radius > .06 else 4 if radius > .03 else 3, col=col, knots=.2 if radius > .2 else .1)
        if tips is not None and level <= 1:
            tips.append(q)
        for q, d0, w, f in kids:
            s = np.array([r.gauss(0, 1), r.gauss(.15, .6), r.gauss(0, 1)]); s = unit(s - d0 * np.dot(s, d0))
            self.branch(q, d0 * .55 + s * .95, length * r.uniform(.46, .78) * (1.12 - f * .4), w * r.uniform(.55, .82), level - 1, wild * 1.08, col, up * .7, tips)

    def leaf(self, p, n, size, cell, col, roll=None):
        r = self.r; n = unit(n); s = np.cross(n, UP if abs(n[1]) < .95 else np.array([1., 0, 0])); s = unit(s); t = np.cross(s, n)
        g = r.uniform(0, 6.28) if roll is None else roll; a = (s * math.cos(g) + t * math.sin(g)) * size / 2; b = (t * math.cos(g) - s * math.sin(g)) * size / 2
        u, v = cell % 2 * .5, cell // 2 * .5; e = .004
        self.quad("leaves", [p - a - b, p + a - b, p + a + b, p - a + b], [(u + e, 1 - v - .5 + e), (u + .5 - e, 1 - v - .5 + e), (u + .5 - e, 1 - v - e), (u + e, 1 - v - e)], col, None, self.leaf_n if self.leaf_n is not None else n)

    leaf_n = None

    def crown(self, centre, size, count, cell, cols, card=.75):
        """Cloud of leaf sprays made of several lumps."""
        r = self.r; centre = np.asarray(centre, float); lumps = [(np.zeros(3), .62)]
        for _ in range(9):
            q = np.array([r.gauss(0, 1), r.gauss(.1, .8), r.gauss(0, 1)]); lumps.append((unit(q) * r.uniform(.45, .85), r.uniform(.2, .42)))
        for _ in range(count):
            o, w = r.choice(lumps); q = unit(np.array([r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1)])); k = q * w * r.uniform(.72, 1.05) + o
            p = centre + k * np.asarray(size); shade = .55 + .5 * min(1, max(0, (k[1] + .9) / 1.6)); c = r.choice(cols); j = shade * r.uniform(.75, 1.15)
            self.leaf_n = tuple(unit(unit(k * np.array([1, 1, 1])) + q * .7 + UP * .25))
            self.leaf(p, unit(q + np.array([r.gauss(0, .5), r.gauss(.2, .5), r.gauss(0, .5)])), card * r.uniform(.7, 1.25), cell, tuple(z * j for z in c))
        self.leaf_n = None

    def rock(self, base, height, width, lean=(0, 0), seed=0, col=(1, 1, 1), sub=4, solid=True, taper=.72, flat=False, parts=0):
        """Bundle of split stone columns."""
        r = random.Random(seed); base = np.asarray(base, float)
        for i in range(sub):
            g = r.uniform(0, 6.28); w = width * (r.uniform(.40, .66) if sub > 1 else .5); o = np.array([math.cos(g), 0, math.sin(g) * .8]) * width * .34 * (0 if i == 0 else 1)
            top = height * (1 if i == 0 else r.uniform(.45, .95)); k = r.randint(5, 7)
            ang = sorted(2 * math.pi * (j + r.uniform(-.3, .3)) / k for j in range(k)); rad = [w * r.uniform(.75, 1.15) for _ in ang]
            tilt = np.array([r.uniform(-.9, .9), 0, r.uniform(-.8, .3)]); cut = parts or max(1, min(4, int(top / 5.5))); y = 0.; tone = r.uniform(.82, 1.12); c = tuple(z * tone for z in col); shift = np.zeros(3)
            for s in range(cut):
                y1 = top if s == cut - 1 else top * (s + r.uniform(.6, 1.2)) / cut
                rings = []
                for yy in (y, y1):
                    f = 1 - (1 - taper) * yy / top; ce = base + o + shift + np.array([lean[0], 0, lean[1]]) * yy
                    rings.append([ce + np.array([math.cos(q) * h * f, yy, math.sin(q) * h * f]) for q, h in zip(ang, rad)])
                if s == cut - 1:
                    rings[1] = [p + UP * float(np.dot(p - np.mean(rings[1], 0), tilt)) * (0 if flat else 1.1) for p in rings[1]]
                else:
                    rings[1] = [p + UP * r.uniform(-.25, .25) for p in rings[1]]
                mid = np.mean(rings[0] + rings[1], 0); u = r.random() * 6
                small = [np.mean(rings[1], 0) + (p - np.mean(rings[1], 0)) * .86 + UP * .16 * min(1, w) for p in rings[1]]
                for j in range(k):
                    j1 = (j + 1) % k; a, b, c1, d = rings[0][j], rings[0][j1], rings[1][j1], rings[1][j]; l = np.linalg.norm(b - a)
                    self.quad("rock", [a, b, c1, d], [(u, a[1]), (u + l, b[1]), (u + l, c1[1]), (u, d[1])], c, (a + b + c1 + d) / 4 - mid)
                    self.quad("rock", [d, c1, small[j1], small[j]], [(u, 0), (u + l, 0), (u + l, .2), (u, .2)], tuple(min(2., z * 1.35) for z in c), (d + c1) / 2 - mid + UP)
                    u += l
                self.quad("rock", small, [(p[0], p[2]) for p in small], tuple(z * 1.15 for z in c), UP)
                if solid:
                    self.solid(rings[0] + rings[1], [(j, (j + 1) % k, (j + 1) % k + k, j + k) for j in range(k)] + [tuple(range(k, 2 * k))])
                y = y1 - .1; shift = shift + np.array([r.uniform(-.1, .1), 0, r.uniform(-.1, .1)]) * width * .5
                rad = [q * r.uniform(.72, 1.02) for q in rad]

    def boulder(self, p, size, seed=0, col=(1, 1, 1), mat="rock", solid=True):
        r = random.Random(seed); part = self.part(mat); p = np.asarray(p, float); a, b = 7, 10; size = np.broadcast_to(np.asarray(size, float), (3,))
        cuts = [(unit(np.array([r.gauss(0, 1), r.gauss(.3, .8), r.gauss(0, 1)])), r.uniform(.62, .9)) for _ in range(9)]; yaw = r.random() * 6
        rows = []
        for i in range(a + 1):
            row = []
            for j in range(b):
                g, h = math.pi * i / a, 2 * math.pi * j / b; q = np.array([math.sin(g) * math.cos(h), math.cos(g), math.sin(g) * math.sin(h)])
                for n, e in cuts:
                    k = np.dot(q, n)
                    if k > e:
                        q = q - n * (k - e)
                q = q * size * .5; row.append(p + np.array([q[0] * math.cos(yaw) + q[2] * math.sin(yaw), q[1], q[2] * math.cos(yaw) - q[0] * math.sin(yaw)]))
            rows.append(row)
        for i in range(a):
            for j in range(b):
                q = [rows[i][j], rows[i][(j + 1) % b], rows[i + 1][(j + 1) % b], rows[i + 1][j]]; m = sum(q) / 4
                self.quad(mat, q, [(k[0] + k[1] * .4, k[2] + k[1] * .7) for k in q], col, m - p)
        if solid:
            v = [q for row in rows for q in row]; self.solid(v, [(i * b + j, i * b + (j + 1) % b, (i + 1) * b + (j + 1) % b, (i + 1) * b + j) for i in range(a) for j in range(b)])

    # --- props -------------------------------------------------------------
    def barrel(self, p, h=1.05, w=.4, lying=None, col=(.42, .33, .24)):
        p = np.asarray(p, float); axis = UP if lying is None else np.array([math.cos(lying), 0, math.sin(lying)]); o = p if lying is None else p + UP * w - axis * h / 2
        s = unit(np.cross(axis, np.array([.3, .2, 1.]))); t = np.cross(axis, s); prof = ((0, .82), (.25, .97), (.5, 1.03), (.75, .97), (1, .82)); n = 11
        ring = lambda f, k: [o + axis * h * f + (s * math.cos(2 * math.pi * j / n) + t * math.sin(2 * math.pi * j / n)) * w * k for j in range(n)]
        for (a, x), (b, y) in zip(prof, prof[1:]):
            A, B = ring(a, x), ring(b, y)
            for j in range(n):
                k = self.r.uniform(.8, 1.1); q = [A[j], A[(j + 1) % n], B[(j + 1) % n], B[j]]
                self.quad("wood", q, [(a, j * .2), (a, j * .2 + .2), (b, j * .2 + .2), (b, j * .2)], tuple(z * k for z in col), sum(q) / 4 - (o + axis * h * (a + b) / 2))
        for f, x in ((.12, .92), (.36, 1.03), (.64, 1.03), (.88, .92)):
            A, B = ring(f - .025, x), ring(f + .025, x)
            for j in range(n):
                q = [A[j], A[(j + 1) % n], B[(j + 1) % n], B[j]]; self.quad("trim", q, [(0, 0), (.1, 0), (.1, .1), (0, .1)], (.16, .14, .13), sum(q) / 4 - (o + axis * h * f))
        for f, z in ((.04, -1), (.96, 1)):
            q = ring(f, .82); self.quad("wood", q, [(k[0], k[2] + k[1]) for k in q], tuple(c * .7 for c in col), axis * z)
        c = o + axis * h / 2; self.cbox_solid(c - UP * (h / 2 if lying is None else w), w * 1.7, h if lying is None else w * 2)

    def cbox_solid(self, p, w, h):
        q = [np.array([p[0] + x * w / 2, p[1], p[2] + z * w / 2]) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        self.solid(q + [k + UP * h for k in q], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)])

    def crate(self, p, s=.8, yaw=0., col=(.5, .42, .33)):
        self.cbox("wood", p, (s * .94, s * .94, s * .94), yaw, tuple(k * .7 for k in col))
        t = np.array([math.cos(yaw), 0, -math.sin(yaw)]) * s / 2; n = np.array([math.sin(yaw), 0, math.cos(yaw)]) * s / 2; p = np.asarray(p, float)
        for a, b in ((t, n), (n, t)):
            for i in (-1, 1):
                for y in (.06, .5, .92):
                    self.beam("wood", p + a * i - b + UP * s * y, p + a * i + b + UP * s * y, s * .05, col, s * .15)
                for j in (-1, 1):
                    self.beam("wood", p + a * i + b * j * .92 + UP * .0, p + a * i + b * j * .92 + UP * s, s * .1, col)
        for y in (-.6, 0, .6):
            self.beam("wood", p - t + n * y + UP * s * .97, p + t + n * y + UP * s * .97, s * .28, col, .05)
        self.cbox_solid(p, s, s)

    def ladder(self, a, b, w=.7, side=None, col=(.22, .17, .13)):
        a, b = np.asarray(a, float), np.asarray(b, float); s = unit(side) * w / 2; n = int(np.linalg.norm(b - a) / .38)
        for k in (-1, 1):
            self.beam("wood", a + s * k, b + s * k, .1, col)
        for i in range(1, n):
            p = a + (b - a) * i / n; self.beam("wood", p - s, p + s, .07, tuple(z * 1.2 for z in col))

    def fence(self, path, h=1.0, col=(.40, .33, .26), every=2.):
        pts = resample([np.asarray(p, float) for p in path], every)
        for p in pts:
            self.beam("wood", p - UP * .1, p + UP * (h + .15) + np.array([self.r.uniform(-.05, .05), 0, self.r.uniform(-.05, .05)]), .15, col)
        for a, b in zip(pts, pts[1:]):
            for y in (.45, .92):
                self.beam("wood", a + UP * h * (y + self.r.uniform(-.04, .03)), b + UP * h * (y + self.r.uniform(-.05, .03)), .08, tuple(k * self.r.uniform(.8, 1.1) for k in col))
        for a, b in zip(path, path[1:]):
            self.solid([a, b, np.asarray(b) + UP * h, np.asarray(a) + UP * h], [(0, 1, 2, 3)])

    def cloth(self, a, b, c, d, sag=.5, col=(.9, .88, .8), rag=.25, n=16):
        """Sheet between four corners, hanging in the middle."""
        a, b, c, d = (np.asarray(k, float) for k in (a, b, c, d)); r = self.r; pts, uv, cols = [], [], []; k0 = r.random() * 9
        L, H = np.linalg.norm(b - a), np.linalg.norm(d - a)
        for i in range(n + 1):
            t = i / n; row, ru, rc = [], [], []
            for j in range(n + 1):
                s = j / n; p = (a * (1 - s) + b * s) * (1 - t) + (d * (1 - s) + c * s) * t
                y = -sag * 4 * s * (1 - s) * (.35 + .65 * 4 * t * (1 - t)) - sag * .5 * 4 * t * (1 - t) + math.sin(s * 19 + k0 + t * 3) * .05 + math.sin(s * 9 - t * 7 + k0) * .05
                if i == n:
                    y -= r.uniform(0, rag)
                row.append(p + UP * y); ru.append((s * L * .5, t * H * .5)); g = .82 + .22 * math.sin(s * 19 + k0 + t * 3 + 1.2) + r.uniform(-.04, .04); rc.append(tuple(z * g for z in col))
            pts.append(row); uv.append(ru); cols.append(rc)
        self.grid("cloth", pts, uv, cols)

    def statue(self, p, h=2.2, yaw=0., col=(.95, .93, .88)):
        """Robed mourner on a low plinth."""
        p = np.asarray(p, float); r = self.r; self.cbox("trim", p, (.95, .3, .95), yaw, col, solid=True); b = p + UP * .3; n = 16; k = h / 2.2
        prof = ((0, .46), (.25, .42), (.6, .33), (.95, .27), (1.2, .30), (1.42, .33), (1.56, .24), (1.64, .13), (1.72, .16), (1.86, .19), (1.99, .15), (2.06, .03)); pts, uv, cols = [], [], []
        f = np.array([math.sin(yaw), 0, math.cos(yaw)]); s = np.array([math.cos(yaw), 0, -math.sin(yaw)])
        for y, w in prof:
            row = []
            for j in range(n + 1):
                g = 2 * math.pi * (j % n) / n; fold = 1 + (.13 * math.sin(g * 6 + y * 1.3) if y < 1.3 else 0); deep = .78 if y > .9 else .95
                row.append(b + UP * y * k + (s * math.cos(g) * w * fold + f * (math.sin(g) * w * fold * deep + (.07 if y > 1.6 else 0))) * k)
            pts.append(row); uv.append([(j / n * 1.5, y * .6) for j in range(n + 1)]); cols.append([col] * (n + 1))
        self.grid("cloth_stone", pts, uv, cols)
        for q in (-1, 1):
            self.tube([b + (UP * 1.4 + s * .3 * q) * k, b + (UP * 1.02 + s * .36 * q + f * .1) * k, b + (UP * 1.12 + s * .08 * q + f * .33) * k], [.1 * k, .09 * k, .05 * k], "cloth_stone", 7, col, .05)


def hashf(i, k):
    x = math.sin(i * 127.1 + k * 311.7) * 43758.5453
    return x - math.floor(x)


def resample(pts, step):
    out = [pts[0]]
    for a, b in zip(pts, pts[1:]):
        n = max(1, round(np.linalg.norm(b - a) / step))
        out += [a + (b - a) * (i + 1) / n for i in range(n)]
    return out


def smooth(pts, n=5):
    """Catmull-Rom through the points."""
    p = [2 * pts[0] - pts[1]] + list(pts) + [2 * pts[-1] - pts[-2]]; out = []
    for i in range(1, len(p) - 2):
        for k in range(n):
            t = k / n; a, b, c, d = p[i - 1:i + 3]
            out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return out + [pts[-1]]


def inside(p, poly):
    x, z = p[0], p[2]; c = False
    for i, a in enumerate(poly):
        b = poly[i - 1]
        if (a[2] > z) != (b[2] > z) and x < (b[0] - a[0]) * (z - a[2]) / (b[2] - a[2]) + a[0]:
            c = not c
    return c


def earcut(poly):
    idx = list(range(len(poly))); out = []
    cr = lambda a, b, c: (b[0] - a[0]) * (c[2] - a[2]) - (b[2] - a[2]) * (c[0] - a[0])
    guard = 0
    while len(idx) > 3 and guard < 4000:
        for i in range(len(idx)):
            guard += 1
            a, b, c = idx[i - 1], idx[i], idx[(i + 1) % len(idx)]
            if cr(poly[a], poly[b], poly[c]) <= 1e-9:
                continue
            if any(k not in (a, b, c) and all(cr(poly[x], poly[y], poly[k]) >= 0 for x, y in ((a, b), (b, c), (c, a))) for k in idx):
                continue
            out.append((a, b, c)); idx.pop(i); break
        else:
            idx.pop(0)
    return out + [tuple(idx)]
