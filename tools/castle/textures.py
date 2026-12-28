"""Seamless textures of the ruined castle, drawn from noise. No outside images.

python tools/castle/textures.py  ->  assets/castle/textures/<name>.png + <name>_n.png
Alpha of <name>_n.png is roughness, alpha of <name>.png is cavity shading or cutout.
"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd

OUT = Path(__file__).resolve().parents[2] / "assets/castle/textures"
OUT.mkdir(parents=True, exist_ok=True)
rng = np.random.default_rng(7)


def noise(n, fx, fy=None, octaves=5, gain=.5, seed=0):
    """Periodic fractal noise, about -1..1."""
    fy = fy or fx
    r = np.random.default_rng(seed)
    out, amp, total = np.zeros((n, n), np.float32), 1., 0.
    for _ in range(octaves):
        if max(fx, fy) > n // 2:
            break
        g = r.uniform(-1, 1, (fy, fx)).astype(np.float32)
        y, x = np.arange(n) * fy / n, np.arange(n) * fx / n
        yi, xi = y.astype(int), x.astype(int)
        ty, tx = (y - yi)[:, None], (x - xi)[None, :]
        ty, tx = ty * ty * (3 - 2 * ty), tx * tx * (3 - 2 * tx)
        a = g[yi][:, xi]; b = g[yi][:, (xi + 1) % fx]
        c = g[(yi + 1) % fy][:, xi]; d = g[(yi + 1) % fy][:, (xi + 1) % fx]
        out += amp * ((a * (1 - tx) + b * tx) * (1 - ty) + (c * (1 - tx) + d * tx) * ty)
        total += amp; amp *= gain; fx *= 2; fy *= 2
    return out / total * 1.8


def blur(a, s):
    return nd.gaussian_filter(a, s, mode="wrap")


def step(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def save(name, rgb, height, strength, rough, alpha=None):
    n = height.shape[0]
    gx = (np.roll(height, -1, 1) - np.roll(height, 1, 1)) * strength
    gy = (np.roll(height, -1, 0) - np.roll(height, 1, 0)) * strength
    l = np.sqrt(gx * gx + gy * gy + 1)
    nrm = np.stack([-gx / l, gy / l, 1 / l], -1) * .5 + .5
    rough = np.broadcast_to(np.asarray(rough, np.float32), (n, n))[..., None]
    if alpha is None:
        h = height - blur(height, n / 200)
        alpha = np.clip(.72 + h * 1.6, 0, 1)
    f = lambda a: (np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)
    Image.fromarray(f(np.concatenate([rgb, alpha[..., None]], -1))).save(OUT / f"{name}.png", optimize=True)
    bump = Image.fromarray(f(np.concatenate([nrm, rough], -1)))
    if name in ("grass", "litter"):  # Lies flat under the camera, half the size is enough.
        bump = bump.resize((n // 2, n // 2), Image.BOX)
    bump.save(OUT / f"{name}_n.png", optimize=True)
    print(name, n)


def masonry(n, metres, rows, widths, warp, joint, seed, split=0.):
    """Block id, distance to the joint in metres and random values per block."""
    r = np.random.default_rng(seed)
    y, x = np.mgrid[0:n, 0:n].astype(np.float32) * metres / n
    x = x + noise(n, 24, seed=seed + 1) * warp + noise(n, 90, octaves=3, seed=seed + 2) * warp * .5
    y = y + noise(n, 24, seed=seed + 3) * warp + noise(n, 90, octaves=3, seed=seed + 4) * warp * .5
    x, y = x % metres, y % metres
    h = []
    while sum(h) < metres:
        h.append(r.uniform(*rows))
    h = np.array(h) * metres / sum(h)
    ys = np.concatenate([[0], np.cumsum(h)]); ys[-1] = metres + 1e-3
    row = np.searchsorted(ys, y, "right") - 1
    dist, ident = np.zeros((n, n), np.float32), np.zeros((n, n), np.int64)
    count = 0
    for i in range(len(h)):
        m = row == i
        w = []
        while sum(w) < metres:
            w.append(r.uniform(*widths))
        w = np.array(w) * metres / sum(w)
        xs = np.concatenate([[0], np.cumsum(w)]); xs[-1] = metres + 1e-3
        off = r.uniform(0, metres)
        xx, yy = (x[m] + off) % metres, y[m]
        k = np.searchsorted(xs, xx, "right") - 1
        d = np.minimum(np.minimum(xx - xs[k], xs[k + 1] - xx), np.minimum(yy - ys[i], ys[i + 1] - yy))
        ident[m] = count + k
        cut = r.random(len(w)) < split
        mid = (ys[i] + ys[i + 1]) / 2
        hit = cut[k]
        d = np.where(hit, np.minimum(d, np.abs(yy - mid)), d)
        ident[m] += np.where(hit & (yy > mid), 5000, 0)
        dist[m] = d
        count += len(w)
    vals = r.random((12000, 5)).astype(np.float32)
    v = vals[ident]
    return dist, v


def ashlar():
    n = 2048
    d, v = masonry(n, 8., (.2, .36), (.3, .85), .035, .02, 11, .16)
    chip = noise(n, 40, seed=21)
    fine = noise(n, 160, octaves=4, seed=22)
    edge = step(.004, .034 + .0, d + chip * .012)
    face = v[..., 0] * .34 + (v[..., 1] - .5) * 0
    pits = step(.45, .8, noise(n, 120, octaves=3, seed=23))
    height = edge * (.55 + face) + fine * .07 + chip * .10 - pits * .10
    tone = .30 + .17 * v[..., 2] - .10 * (v[..., 3] < .16) + .09 * (v[..., 3] > .9)
    rgb = tone[..., None] * np.array([1.0, .945, .875])
    warm = (v[..., 4] - .5)[..., None]
    rgb = rgb * (1 + warm * np.array([.12, .02, -.12]))
    rgb = rgb * (1 + (fine * .20 + chip * .16)[..., None])
    rgb *= (.42 + .58 * edge)[..., None]
    rgb *= (1 - pits * .25)[..., None]
    lichen = step(.35, .8, noise(n, 14, seed=25) + fine * .4) * edge
    rgb = rgb * (1 - lichen[..., None] * .35) + lichen[..., None] * .35 * np.array([.42, .40, .29])
    save("ashlar", rgb, height, 9., .9)


def flags():
    n = 2048
    d, v = masonry(n, 10., (.38, .85), (.42, 1.25), .10, .02, 31, .3)
    chip = noise(n, 30, seed=41); fine = noise(n, 140, octaves=4, seed=42)
    crack = np.abs(noise(n, 9, seed=43)) < .012
    crack = blur(crack.astype(np.float32), 1.2)
    edge = step(.004, .05, d + chip * .022) * (1 - crack)
    lost = v[..., 3] < .10
    height = edge * (.35 + .55 * v[..., 0]) * np.where(lost, .25, 1) + fine * .10 + chip * .12
    tone = .27 + .15 * v[..., 2]
    tone = np.where(lost, tone * .55, tone)
    rgb = tone[..., None] * np.array([1., .96, .89])
    rgb *= 1 + (v[..., 4] - .5)[..., None] * np.array([.10, .0, -.10])
    rgb *= (1 + fine * .22 + chip * .18)[..., None]
    rgb *= (.38 + .62 * edge)[..., None]
    a = step(.25, .7, noise(n, 10, seed=45) + fine * .5)[..., None] * edge[..., None]
    rgb = rgb * (1 - a * .4) + a * .4 * np.array([.42, .37, .22])
    save("flags", rgb, height, 9., .9)


def grain():
    """Bare stone for caps, slabs, shingles and tiles. Colour comes from the model."""
    n = 1024
    a, b, c = noise(n, 6, seed=51), noise(n, 40, seed=52), noise(n, 200, octaves=2, seed=53)
    pits = step(.4, .8, noise(n, 60, octaves=3, seed=54))
    height = a * .3 + b * .22 + c * .06 - pits * .16
    tone = .72 + a * .12 + b * .13 + c * .06 - pits * .16
    save("grain", tone[..., None] * np.array([1., .99, .97]), height, 6., .88)


def rock():
    n = 2048
    wx = noise(n, 6, seed=61) * 90
    yy, xx = np.mgrid[0:n, 0:n]
    def warp(a, k=1.):
        return nd.map_coordinates(a, [(yy + noise(n, 5, seed=62) * 60 * k) % n, (xx + wx * k) % n], order=1, mode="grid-wrap")
    strata = warp(noise(n, 26, 3, seed=63), .6)
    ridge = 1 - np.abs(warp(noise(n, 12, 4, seed=64)))
    fine = noise(n, 130, 60, octaves=4, seed=65)
    big = noise(n, 5, seed=66)
    height = strata * .55 + ridge ** 3 * .5 + fine * .16
    tone = .25 + strata * .07 + big * .05 + fine * .05
    rgb = tone[..., None] * np.array([1.10, .93, .72])
    rgb += (step(.2, .9, noise(n, 8, seed=67)) * .05)[..., None] * np.array([1.4, .8, .2])
    vein = np.exp(-(warp(noise(n, 9, 4, octaves=4, seed=68)) / .016) ** 2) * step(-.1, .5, noise(n, 14, seed=69))
    vein = np.maximum(vein, .7 * np.exp(-(warp(noise(n, 4, 9, octaves=4, seed=70)) / .010) ** 2) * step(.15, .6, noise(n, 12, seed=71)))
    vein *= .55 + .45 * (fine > -.1)
    rgb = rgb * (1 - vein[..., None] * .6) + vein[..., None] * .6 * np.array([.60, .52, .37])
    rgb *= (.65 + .5 * step(-.7, .6, height))[..., None]
    save("rock", rgb, height + vein * .25, 8., .86)


def swirl():
    """Layered rock that breaks through the courtyard grass."""
    n = 1024
    f = noise(n, 4, octaves=3, seed=81) * 2.3 + noise(n, 24, octaves=3, seed=82) * .16
    saw = (f * 2.6) % 1.
    height = saw * .8 + noise(n, 90, octaves=3, seed=83) * .16
    tone = .15 + .22 * saw + noise(n, 60, seed=84) * .05
    rgb = tone[..., None] * np.array([1., .92, .77])
    save("swirl", rgb, height, 9., .9)


def grass():
    n = 2048
    h = np.zeros((n, n), np.float32); tint = np.zeros((n, n), np.float32)
    img = Image.new("F", (n, n)); dr = ImageDraw.Draw(img)
    r = np.random.default_rng(91)
    for i in range(52000):
        x, y = r.uniform(0, n, 2); a = r.normal(-1.57, .9); l = r.uniform(10, 34); c = float(r.uniform(.15, 1.) * (.5 + .5 * i / 52000))
        for ox in (0, n) if x < 40 else (0, -n) if x > n - 40 else (0,):
            for oy in (0, n) if y < 40 else (0, -n) if y > n - 40 else (0,):
                dr.line((x + ox, y + oy, x + ox + np.cos(a) * l, y + oy + np.sin(a) * l), fill=c, width=int(r.integers(2, 5)))
    h = blur(np.array(img), .8)
    big = noise(n, 9, seed=92)
    tone = .10 + .40 * h + big * .05
    rgb = tone[..., None] * np.array([1., .98, .62])
    save("grass", rgb, h, 3.5, .95)


def litter():
    """Bare earth with stones and fallen leaves, leaf mask in alpha."""
    n = 2048
    a = noise(n, 12, seed=101); b = noise(n, 70, seed=102)
    peb = step(.35, .6, noise(n, 60, octaves=2, seed=103))
    height = a * .35 + b * .3 + peb * .3
    rgb = (.15 + a * .035 + b * .05 + peb * .03)[..., None] * np.array([1.08, .86, .68])
    leaf = Image.new("L", (n, n)); col = Image.new("F", (n, n))
    d1, d2 = ImageDraw.Draw(leaf), ImageDraw.Draw(col)
    r = np.random.default_rng(104)
    for _ in range(15000):
        x, y = r.uniform(12, n - 12, 2); t = r.uniform(0, 6.28); s = r.uniform(4, 10)
        pts = [(x + np.cos(t + q) * s * w, y + np.sin(t + q) * s * w) for q, w in ((0, 1.2), (.9, .7), (2.2, .75), (3.14, 1.), (4.1, .7), (5.4, .75))]
        d1.polygon(pts, fill=255); d2.polygon(pts, fill=float(r.uniform(.35, 1.)))
    m = np.array(leaf, np.float32) / 255; c = np.array(col)
    leafrgb = c[..., None] * np.array([.62, .30, .07]) + (c > .8)[..., None] * np.array([.05, .10, .02])
    rgb = rgb * (1 - m[..., None]) + leafrgb * m[..., None]
    save("litter", rgb, height + blur(m * c, .8) * .5, 5., .95, np.clip(m * .8 + .2, 0, 1))


def wood():
    n = 1024
    g = noise(n, 4, 90, octaves=5, seed=111); k = noise(n, 3, 10, seed=112)
    crack = step(.45, .7, noise(n, 3, 60, octaves=2, seed=113))
    height = g * .5 - crack * .7
    tone = .50 + g * .20 + k * .10 - crack * .28
    save("wood", tone[..., None] * np.array([1., .93, .84]), height, 6., .9)


def bark():
    n = 1024
    yy, xx = np.mgrid[0:n, 0:n]
    w = noise(n, 6, seed=121) * 50
    a = nd.map_coordinates(noise(n, 22, 5, seed=122), [yy, (xx + w) % n], order=1, mode="grid-wrap")
    r = 1 - np.abs(a) * 1.6
    f = noise(n, 90, 40, seed=123)
    height = r * .8 + f * .2
    tone = .34 + r * .20 + f * .09
    save("bark", tone[..., None] * np.array([1., .86, .67]), height, 8., .92)


def cloth():
    n = 1024
    a, b = noise(n, 5, seed=131), noise(n, 30, seed=132)
    yy, xx = np.mgrid[0:n, 0:n]
    weave = np.sin(xx * np.pi / 3) * np.sin(yy * np.pi / 3)
    tone = .52 + a * .10 + b * .07 + weave * .03
    save("cloth", tone[..., None] * np.array([1., .97, .86]), a * .25 + b * .15 + weave * .05, 5., .95)


def leaves():
    """Atlas of leaf sprays: 0 birch, 1 oak and maple, 2 ivy, 3 grass tuft."""
    n = 1024
    rgb, alpha = Image.new("RGB", (n, n), (128, 128, 128)), Image.new("L", (n, n))
    d, da = ImageDraw.Draw(rgb), ImageDraw.Draw(alpha)
    r = np.random.default_rng(141)
    def leaf(cx, cy, t, s, shape, v):
        pts = [(cx + np.cos(t + q) * s * w, cy + np.sin(t + q) * s * w) for q, w in shape]
        d.polygon(pts, fill=(int(255 * v),) * 3); da.polygon(pts, fill=255)
        d.line((cx - np.cos(t) * s, cy - np.sin(t) * s, cx + np.cos(t) * s, cy + np.sin(t) * s), fill=(int(255 * v * .75),) * 3, width=2)
    birch = ((0, 1.1), (.7, .75), (1.8, .6), (3.14, .8), (4.4, .6), (5.6, .75))
    maple = ((0, 1.2), (.35, .6), (.9, 1.05), (1.4, .5), (2.1, .85), (3.14, .5), (4.2, .85), (4.9, .5), (5.4, 1.05), (5.95, .6))
    for cell, shape, count, size in ((0, birch, 80, 27), (1, maple, 46, 40), (2, maple, 60, 34)):
        ox, oy = cell % 2 * 512, cell // 2 * 512
        for i in range(count):
            q, w = r.uniform(0, 6.28), 205 * np.sqrt(r.random())
            leaf(ox + 256 + np.cos(q) * w, oy + 256 + np.sin(q) * w, r.uniform(0, 6.28), size * r.uniform(.7, 1.15), shape, .45 + .55 * (i / count) * r.uniform(.8, 1.))
    for i in range(70):
        x = 768 + r.normal(0, 60); a = (x - 768) / 150 + r.normal(0, .22); l = r.uniform(180, 470); v = r.uniform(.45, 1.)
        w = r.uniform(4, 8)
        tip = (x + np.sin(a) * l, 1020 - np.cos(a) * l); mid = (x + np.sin(a * .55) * l * .55, 1020 - np.cos(a * .55) * l * .55)
        tip = (min(max(tip[0], 518), 1018), max(tip[1], 520))
        for dr, f in ((d, (int(255 * v),) * 3), (da, 255)):
            dr.polygon([(x - w, 1022), (mid[0] - w * .8, mid[1]), tip, (mid[0] + w * .8, mid[1]), (x + w, 1022)], fill=f)
    a = np.array(alpha, np.float32) / 255; c = np.array(rgb, np.float32) / 255
    fill = nd.distance_transform_edt(a < .5, return_distances=False, return_indices=True)
    c = c[fill[0], fill[1]]
    save("leaves", c, c[..., 0] * .5, 2., .8, a)


def iron():
    """Hammered black iron with rust in the hollows."""
    n = 1024
    a = noise(n, 26, octaves=2, seed=141); b = noise(n, 6, seed=142); f = noise(n, 120, octaves=3, seed=143)
    rust = step(.12, .6, b + f * .5)
    tone = (.46 + a * .10 + f * .08)[..., None]
    rgb = tone * np.array([.98, 1., 1.03]) * (1 - rust[..., None]) + tone * np.array([1.08, .84, .66]) * rust[..., None]
    save("iron", rgb, a * .6 + f * .15 - rust * .12, 5., .62 + rust * .3)


def plaster():
    """Old lime plaster: trowel marks, cracks, dirt."""
    n = 1024
    a = noise(n, 4, seed=151); b = noise(n, 9, 26, octaves=4, seed=152); f = noise(n, 110, octaves=3, seed=153)
    crack = step(.045, .0, np.abs(noise(n, 5, octaves=5, seed=154))) * step(.0, .5, noise(n, 3, octaves=2, seed=155))
    tone = .60 + a * .13 + b * .06 + f * .05 - crack * .22
    save("plaster", tone[..., None] * np.array([1., .95, .84]), a * .4 + b * .3 + f * .1 - crack * .6, 5., .95)


def thatch():
    """Straw laid down the slope (v), darker where courses overlap."""
    n = 1024
    g = noise(n, 150, 5, octaves=3, seed=161); k = noise(n, 9, 3, seed=162)
    yy = np.mgrid[0:n, 0:n][0] / n * 4 + noise(n, 14, 4, octaves=3, seed=163) * .10
    course = (yy % 1.)
    lap = step(.0, .12, course) * (1 - .35 * step(.7, 1., course))
    tone = (.30 + .24 * lap) + g * .16 + k * .07
    save("thatch", tone[..., None] * np.array([1., .86, .60]), g * .5 + lap * .6, 6., .95)


def hide():
    """Worn leather: creases and scuffs."""
    n = 1024
    a = 1 - np.abs(noise(n, 14, octaves=4, seed=171)) * 2; b = noise(n, 5, seed=172); f = noise(n, 140, octaves=2, seed=173)
    crease = step(.72, 1., a)
    tone = .50 + b * .12 + f * .06 - crease * .14
    save("hide", tone[..., None] * np.array([1., .85, .68]), b * .3 + f * .12 - crease * .5, 5., .78)


def skin():
    """Living hide of people and beasts: pores, veins, dirt in the creases."""
    n = 1024
    a = noise(n, 5, seed=181); b = noise(n, 22, octaves=4, seed=182); f = noise(n, 150, octaves=2, seed=183)
    vein = step(.07, .0, np.abs(noise(n, 7, octaves=4, seed=184))) * step(-.1, .6, noise(n, 4, octaves=2, seed=185))
    crease = step(.80, 1., 1 - np.abs(noise(n, 18, 30, octaves=3, seed=186)) * 2)
    tone = .58 + a * .09 + b * .07 + f * .04 - vein * .08 - crease * .08
    rgb = tone[..., None] * np.array([1., .93, .87]) + (a * .04)[..., None] * np.array([1., -.2, -.3])
    save("skin", rgb, b * .25 + f * .12 + vein * .2 - crease * .35, 4., .74 - a * .08)


def fur():
    """Matted fur and hair, strands along u."""
    n = 1024
    bend = noise(n, 5, seed=191) * 26
    y, x = np.mgrid[0:n, 0:n]
    def strands(k, seed):
        g = noise(n, 7, k, octaves=2, seed=seed)
        return g[(y + bend.astype(int)) % n, x]
    g = strands(110, 192) * .6 + strands(230, 193) * .4; k = strands(26, 194); a = noise(n, 6, seed=195)
    tone = .44 + g * .24 + k * .15 + a * .05
    save("fur", tone[..., None] * np.array([1., .93, .84]), g * .5 + k * .6, 7., .93)


def scales():
    """Overlapping horn plates, tips towards +u."""
    n = 1024; rows, cols = 16, 16
    y, x = np.mgrid[0:n, 0:n].astype(np.float32) / n
    x = x + noise(n, 14, seed=201) * .006; y = y + noise(n, 14, seed=202) * .006
    height, ident = np.full((n, n), -1., np.float32), np.zeros((n, n), np.int64)
    for back in (2, 1, 0):      # rows further along lie underneath
        r = np.floor(x * cols) - back + 1; u = x * cols - r
        c = np.floor(y * rows + (r % 2) * .5); v = y * rows + (r % 2) * .5 - c - .5
        shape = 1 - (np.abs(v) / .5) ** 2.2 - np.clip(u - .9, 0, 9) / .75
        inside = (shape > 0) & (u > 0)
        h = .25 + .45 * u + .3 * np.clip(shape, 0, 1) ** .5
        up = inside & (h > height)
        height = np.where(up, h, height); ident = np.where(up, ((r % cols) * 61 + (c % rows)).astype(np.int64), ident)
    tint = np.random.default_rng(203).uniform(-.07, .07, 4096)[ident]
    height = np.clip(height, 0, 1.2); f = noise(n, 90, octaves=3, seed=204)
    tone = .30 + .28 * height + tint + f * .06
    save("scales", tone[..., None] * np.array([1., .97, .9]), blur(height, 1.2) * .9 + f * .06, 7., .60 + f * .08)


def mail():
    """Riveted rings, four in one."""
    n = 1024; k = 22
    y, x = np.mgrid[0:n, 0:n].astype(np.float32) / n * k
    height = np.zeros((n, n), np.float32)
    for row, lean in ((0, 1), (1, -1)):
        for ox in (-1, 0, 1):
            for oy in (-1, 0, 1):
                cy = np.floor((y - row * .5)) + oy; cx = np.floor(x - row * .5) + ox
                dx, dy = x - row * .5 - cx - .5, y - row * .5 - cy - .5
                r = np.hypot(dx, dy); ring = np.clip(1 - ((r - .52) / .15) ** 2, 0, 1) ** .5
                height = np.maximum(height, ring * (.75 + .25 * lean * dy / .52))
    f = noise(n, 60, octaves=3, seed=211); rust = step(.2, .7, noise(n, 5, seed=212))[..., None]
    tone = (.10 + .52 * height + f * .05)[..., None]
    save("mail", tone * np.array([.98, 1., 1.03]) * (1 - rust) + tone * np.array([1.08, .84, .64]) * rust, height * .9, 7., .5 + rust[..., 0] * .3)


if __name__ == "__main__":
    for f in (ashlar, flags, grain, rock, swirl, grass, litter, wood, bark, cloth, leaves, iron, plaster, thatch, hide, skin, fur, scales, mail):
        if len(sys.argv) < 2 or f.__name__ in sys.argv[1:]:
            f()
