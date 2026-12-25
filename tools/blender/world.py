"""Static world props. Sizes match the collision shapes in the scenes."""
from kit import *

I = W('x')


def _hash(x, y, z, s=0):
    v = math.sin(x * 127.1 + y * 311.7 + z * 74.7 + s * 53.3) * 43758.5453
    return v - math.floor(v)


def _noise(p, f, s=0):
    p = V(p) * f
    i = V((math.floor(p.x), math.floor(p.y), math.floor(p.z)))
    q = p - i
    q = V((smooth(q.x), smooth(q.y), smooth(q.z)))
    c = lambda a, b, d: _hash(i.x + a, i.y + b, i.z + d, s)
    x = lambda b, d: lerp(c(0, b, d), c(1, b, d), q.x)
    return lerp(lerp(x(0, 0), x(1, 0), q.y), lerp(x(0, 1), x(1, 1), q.y), q.z) * 2 - 1


def rock_box(b, w, d, h, n, nz, seed=1, amp=.42, top=ACCENT):
    """Craggy block whose faces stay close to the w x d x h box (climbing uses that box)."""
    verts, index, faces = [], {}, []

    def vid(i, j, k):
        key = (i, j, k)
        if key not in index:
            p = V(((i / n - .5) * w, (j / n - .5) * d, k / nz * h))
            jit = w / n * .26
            on = [abs(i / n - .5) > .499, abs(j / n - .5) > .499, k == nz]
            q = p.copy()
            if not on[0]: q.x += (_hash(i, j, k, 1 + seed) - .5) * 2 * jit
            if not on[1]: q.y += (_hash(i, j, k, 2 + seed) - .5) * 2 * jit
            if not on[2] and k: q.z += (_hash(i, j, k, 3 + seed) - .5) * 1.6 * jit
            m = amp * (.55 * _noise(q, 1.1 / (w / 10), seed) + .45 * _noise(q, .45, seed + 5) - .25)
            m = min(m, .10) + (-.16 if k % 3 == 1 else 0)          # strata ledges
            if on[0]: q.x += math.copysign(m, p.x)
            if on[1]: q.y += math.copysign(m, p.y)
            if on[2]: q.z += min(.05, m * .35)
            if sum(on) >= 2:                                 # break the box edges
                c = .22 + .30 * _hash(i, j, k, 9)
                if on[0]: q.x -= math.copysign(c, p.x)
                if on[1]: q.y -= math.copysign(c, p.y)
                if on[2]: q.z -= c * .45
            index[key] = len(verts); verts.append(q)
        return index[key]
    for a in range(n):
        for k in range(nz):
            for f in (lambda u, v: (u, 0, v), lambda u, v: (n - u, n, v), lambda u, v: (0, n - u, v), lambda u, v: (n, u, v)):
                q = [vid(*f(a, k)), vid(*f(a + 1, k)), vid(*f(a + 1, k + 1)), vid(*f(a, k + 1))]
                faces += [[q[0], q[1], q[2]], [q[0], q[2], q[3]]] if _hash(a, k, len(faces)) > .5 else [[q[0], q[1], q[3]], [q[1], q[2], q[3]]]
        for c in range(n):
            q = [vid(a, c, nz), vid(a + 1, c, nz), vid(a + 1, c + 1, nz), vid(a, c + 1, nz)]
            faces += [[q[0], q[1], q[2]], [q[0], q[2], q[3]]]

    def slot(i):
        P = [verts[x] for x in faces[i]]
        nn = (P[1] - P[0]).cross(P[2] - P[0]).normalized()
        z = sum(p.z for p in P) / 3
        if nn.z > .62 and _hash(i, 1, 1) > .06: return top
        if z > h * .86 and _hash(i, 2, 7) > .45: return top
        return SKIN2 if _noise(P[0], .5, 3) > .12 else (CLOTH if _hash(i, 4, 4) > .86 else SKIN)
    b.add(verts, faces, slot, I)


def boulder(b, c, r, seed, slot=SKIN):
    b.ball(c, r, slot, I, 9, 6, lambda d, q: tuple(V(q) * (1 + .22 * _noise(d * 2.0 + V((seed, 0, 0)), 1.0, seed))))


def mountain(b):
    rock_box(b, 14, 14, 12, 11, 10, seed=2)
    rng = random.Random(3)
    for i in range(20):
        s = rng.randrange(4); u = rng.uniform(-6.6, 6.6); r = rng.uniform(.18, .48)
        p = [(u, -7.05), (u, 7.05), (-7.05, u), (7.05, u)][s]
        boulder(b, (p[0], p[1], r * .35), (r, r * .9, r * .75), i, SKIN if i % 3 else SKIN2)
    for i in range(34):         # tufts on the plateau
        x, y = rng.uniform(-6.2, 6.2), rng.uniform(-6.2, 6.2)
        if max(abs(x), abs(y)) < 4.4: continue
        for q in range(4):
            a = q * 1.6 + i; b.cone((x, y, 11.92), (x + math.cos(a) * .14, y + math.sin(a) * .14, 12.05 + rng.uniform(.08, .26)), .05, CLOTH2, I, n=3)


def peak(b):
    rock_box(b, 8, 8, 6, 8, 6, seed=7, amp=.36, top=WHITE)
    rng = random.Random(8)
    for i in range(12):
        s = rng.randrange(4); u = rng.uniform(-3.6, 3.6); r = rng.uniform(.15, .36); p = [(u, -4.02), (u, 4.02), (-4.02, u), (4.02, u)][s]
        boulder(b, (p[0], p[1], r * .3), (r, r, r * .8), i, SKIN if i % 2 else WHITE)


ROCK_PAL = pal(skin='#948d84', skin2='#7c766f', cloth='#aaa08f', accent='#6b8a47', cloth2='#7f9a4c', white='#e4e9ee')


def crate(b):
    b.box((0, 0, 1), (1.86, 1.86, 1.86), LEATHER2, I, bevel=.01)
    for ax in range(3):
        u, v = [(1, 2), (0, 2), (0, 1)][ax]
        for sg in (-1, 1):
            def put(cu, cv, su, sv, depth, off, slot, shade=1.0):
                c, z = [0, 0, 0], [0, 0, 0]
                c[ax], z[ax], c[u], z[u], c[v], z[v] = sg * off, depth, cu, su, cv, sv
                b.box((c[0], c[1], c[2] + 1), z, slot, I, bevel=.12, shade=shade)
            for i in range(5):
                put((i - 2) * .345, 0, .325, 1.72, .05, .945, WOOD if i % 2 else LEATHER, .94 + .06 * ((i * 7) % 3))
            for q in (-1, 1):
                put(q * .885, 0, .23, 2.0, .056, .972, SKIN); put(0, q * .885, 1.56, .23, .056, .966, SKIN)
        if ax < 2:
            for sg in (-1, 1):       # diagonal brace on the sides
                R = Matrix.Rotation(math.radians(45 * sg), 3, 'X' if ax == 0 else 'Y')
                c = V((0, 0, 1)); c[ax] = sg * .975; b.box(c, [.045, .20, 2.12] if ax == 0 else [.20, .045, 2.12], SKIN, I, rot=R, bevel=.12)
    for x in (-1, 1):
        for y in (-1, 1):
            for z in (.08, 1.92):
                b.box((x * .94, y * .94, z), (.16, .16, .16), METAL, I, bevel=.18)


CRATE_PAL = pal(wood='#96683c', leather='#a4754a', leather2='#4b3220', skin='#77502c', metal='#5c6168')


def chest(b):
    """1.2 x 0.8 x 0.8, lock on the front (+Y)."""
    w, d = .57, .37
    b.box((0, 0, .235), (w * 2, d * 2, .43), WOOD, I, bevel=.05)
    for i in range(4):
        for y in (-1, 1):
            b.box(((i - 1.5) * .28, y * (d + .003), .235), (.258, .018, .36), WOOD if i % 2 else LEATHER, I, bevel=.2)
    f = [((0, 1, 0), (0, 0, 1))]
    b.tube([(-w, 0, .45), (w, 0, .45)], [(d + .01, .32)] * 2, WOOD, I, n=20, frames=f * 2, caps=('flat', 'flat'))
    for x in (-.50, -.17, .17, .50):
        t = .06 if abs(x) > .3 else .04
        b.box((x, 0, .235), (t, d * 2 + .045, .45), METAL, I, bevel=.12); b.tube([(x - t / 2, 0, .45), (x + t / 2, 0, .45)], [(d + .028, .342)] * 2, METAL, I, n=20, frames=f * 2, caps=('flat', 'flat'))
        for z in (.10, .36):
            b.ball((x, d + .024, z), .014, GOLD, I, 6, 4)
    b.box((0, 0, .45), (w * 2 + .02, d * 2 + .05, .035), METAL, I, bevel=.2)
    b.box((0, d + .035, .43), (.17, .04, .19), GOLD, I, bevel=.2); b.ball((0, d + .055, .45), (.022, .012, .022), DARK, I, 7, 5); b.box((0, d + .055, .415), (.016, .012, .05), DARK, I, bevel=.2)
    for x in (-1, 1):
        b.torus((x * (w + .025), 0, .30), .06, .085, .012, GOLD, I, seg=12, n=5, rot=Matrix.Rotation(math.radians(90), 3, 'Y') @ Matrix.Rotation(math.radians(90), 3, 'Z'))
        for y in (-1, 1):
            b.box((x * (w - .04), y * (d - .04), .03), (.12, .12, .06), METAL, I, bevel=.2)


CHEST_PAL = pal(wood='#7a4a28', leather='#8a5832', metal='#5f666e', gold='#d6a63c', dark='#120d0a')


def pickup(b):
    """Tied loot sack with a few coins, about 0.45 m wide."""
    P = [(0, 0, .015), (0, 0, .05), (.005, 0, .14), (0, .005, .24), (0, 0, .31), (.005, 0, .345), (0, 0, .40), (0, 0, .43)]
    b.tube(P, [.15, .195, .215, .17, .085, .050, .085, .105], LEATHER, I, n=14, mod=lambda i, a: 1 + (.05 if i > 3 else .018) * math.sin(a * 7 + i))
    b.torus((.003, 0, .345), .054, .054, .014, GOLD, I, seg=12, n=5)
    b.tube([(.05, .02, .345), (.11, .04, .30), (.12, .05, .23)], [.010, .010, .016], GOLD, I, n=5)
    b.box((0, .205, .16), (.10, .02, .10), LEATHER2, I, rot=Matrix.Rotation(math.radians(8), 3, 'Y'), bevel=.2)
    for i, (x, y) in enumerate(((.24, .06), (.20, .16), (.27, .13), (-.22, .12), (-.18, .20))):
        b.tube([(x, y, .004 + .012 * (i % 2)), (x, y, .018 + .012 * (i % 2))], [.040, .040], GOLD, I, n=10, caps=('flat', 'flat'))
    b.ball((.10, .23, .035), (.030, .030, .036), GLOW, I, 6, 4)


PICKUP_PAL = pal(leather='#a57845', leather2='#6e4726', gold='#f0c04a', glow='#5ad0ff')


def challenge(b):
    """Rune stone, 0.8 x 1.2 x 0.8."""
    b.box((0, 0, .07), (.80, .80, .14), SKIN2, I, bevel=.12); b.box((0, 0, .19), (.68, .68, .10), SKIN, I, bevel=.15)
    b.box((0, 0, .66), (.54, .44, .90), SKIN, I, bevel=.14, taper=(.80, .80)); b.box((0, 0, 1.13), (.46, .38, .12), SKIN2, I, bevel=.25)
    for y in (-1, 1):
        for q in range(4):
            z = .36 + q * .19; f = y * (.226 - (z - .2) * .048)
            b.box((0, f, z), (.030, .012, .13), GLOW, I, bevel=.2)
            for x in (-1, 1):
                b.box((x * .055, f, z + .03 * (-1) ** q), (.095, .012, .024), GLOW, I, rot=Matrix.Rotation(math.radians(x * 35 * (-1) ** q), 3, 'Y'), bevel=.2)
    b.ball((0, 0, 1.19), (.07, .07, .05), GLOW, I, 8, 5)
    for i, (x, y) in enumerate(((.33, .30), (-.32, .33), (.30, -.33), (-.34, -.28))):
        boulder(b, (x, y, .16), .07, i, ACCENT if i % 2 else SKIN2)


CHALLENGE_PAL = pal(skin='#6c7480', skin2='#525a66', accent='#5d7a3c', glow='#5ac8ff')


def dummy(b):
    """Straw training dummy, 2.3 m tall on a wooden cross."""
    for a in (0, 90):
        b.box((0, 0, .06), (1.05, .15, .12), WOOD, I, rot=Matrix.Rotation(math.radians(a), 3, 'Z'), bevel=.12)
    b.tube([(0, 0, .06), (0, 0, 1.9)], [.075, .065], WOOD, I, n=9); b.tube([(-.80, 0, 1.52), (-.3, 0, 1.55), (.3, 0, 1.55), (.80, 0, 1.52)], [.045, .055, .055, .045], WOOD, I, n=8)
    b.tube([(0, 0, .72), (0, 0, .80), (0, 0, 1.05), (0, .01, 1.40), (0, 0, 1.62), (0, 0, 1.72)], [(.27, .22), (.36, .28), (.38, .30), (.42, .30), (.34, .24), (.14, .13)], SKIN, I, n=16, ref=(1, 0, 0), p=2.3, mod=lambda i, a: 1 + .035 * math.sin(a * 9 + i))
    b.ball((0, .01, 1.98), (.25, .25, .28), SKIN2, I, 14, 10)
    for z, rx, ry in ((1.70, .15, .14), (.86, .385, .30), (1.18, .41, .315), (1.50, .40, .29)):
        b.torus((0, .003, z), rx, ry, .022, LEATHER2, I, seg=18, n=5, lump=.1)
    for r, sl in ((.19, CLOTH), (.13, WHITE), (.07, CLOTH)):          # painted target
        b.tube([(0, .29 + (.19 - r) * .16, 1.24), (0, .322 + (.19 - r) * .16, 1.24)], [r, r], sl, I, n=16, ref=(1, 0, 0), caps=('flat', 'flat'))
    for x in (-1, 1):
        b.tube([(x * .36, 0, 1.55), (x * .60, 0, 1.545), (x * .74, 0, 1.52)], [.095, .10, .085], SKIN, I, n=10); b.torus((x * .70, 0, 1.525), .092, .092, .014, LEATHER2, I, seg=10, n=4, rot=Matrix.Rotation(math.radians(90), 3, 'Y'))
        for q in range(9):
            a = q * .7; b.cone((x * .74, math.cos(a) * .05, 1.52 + math.sin(a) * .05), (x * .90, math.cos(a) * .10, 1.50 + math.sin(a) * .11), .022, SKIN2, I, n=3)
        for s in (-1, 1):             # stitched cross eyes
            b.box((x * .085, .243, 2.02), (.075, .014, .018), DARK, I, rot=Matrix.Rotation(math.radians(45 * s), 3, 'Y'), bevel=.2)
    b.box((0, .250, 1.90), (.13, .014, .016), DARK, I, bevel=.2)
    for i in range(5):
        b.box(((i - 2) * .028, .254, 1.90), (.010, .014, .042), DARK, I, bevel=.2)
    for q in range(16):
        a = q * .393; b.cone((math.cos(a) * .26, math.sin(a) * .21, .76), (math.cos(a) * .36, math.sin(a) * .30, .58), .045, SKIN2, I, n=3)
    b.tube([(0, 0, 2.16), (0, 0, 2.19), (0, 0, 2.20)], [.36, .35, .20], LEATHER, I, n=16, caps=('flat', 'flat')); b.tube([(0, 0, 2.18), (0, 0, 2.38)], [.20, .15], LEATHER, I, n=14); b.torus((0, 0, 2.215), .197, .197, .02, CLOTH, I, seg=16, n=5)


DUMMY_PAL = pal(skin='#c9a24e', skin2='#e0be6e', wood='#6d4727', leather='#7d5a34', leather2='#4a3220', cloth='#a8322c', white='#efe6d0', dark='#231811')

def flame(b, c, r, h, seed=1):
    """Tongues of fire; a separate `Flame` mesh, so NightLight can animate and hide it."""
    b.use('Flame'); c = V(c)
    rng = random.Random(seed)
    b.tube([c, c + V((0, 0, h * .18)), c + V((.01, 0, h * .45)), c + V((-.015, .01, h * .75)), c + V((.01, 0, h))], [r * .55, r, r * .78, r * .36, r * .04], GLOW, I, n=8)
    for i in range(5):
        a = i * 1.257 + seed; d = V((math.cos(a), math.sin(a), 0)); k = rng.uniform(.45, .72)
        b.tube([c + d * r * .45, c + d * r * .85 + V((0, 0, h * k * .4)), c + d * r * .72 + V((0, 0, h * k))], [r * .34, r * .36, r * .03], GLOW, I, n=6)
    b.use('Body')


def torch_post(b):
    """Standing torch, 1.9 m to the bowl, held by a few stones."""
    b.tube([(0, 0, 0), (.01, 0, .7), (0, .01, 1.62)], [.062, .052, .046], WOOD, I, n=8)
    for z in (.62, 1.30):
        b.torus((.005, 0, z), .056, .056, .014, LEATHER2, I, seg=10, n=4)
    b.tube([(0, 0, 1.56), (0, 0, 1.66), (0, 0, 1.80)], [.055, .10, .15], METAL, I, n=10, caps=('flat', 'flat'))
    b.torus((0, 0, 1.80), .15, .15, .016, METAL, I, seg=12, n=4)
    for i in range(4):
        a = i * math.pi / 2 + .4; d = V((math.cos(a), math.sin(a), 0))
        b.tube([d * .14 + V((0, 0, 1.78)), d * .175 + V((0, 0, 1.92))], [.013, .007], METAL, I, n=5)
    b.ball((0, 0, 1.80), (.12, .12, .05), DARK, I, 9, 5)
    for i in range(5):
        a = i * 1.257; boulder(b, (math.cos(a) * .13, math.sin(a) * .13, .05), (.11, .10, .09), i, SKIN if i % 2 else SKIN2)
    flame(b, (0, 0, 1.80), .115, .46, 2)


def lantern_post(b):
    """Wooden post with an iron lantern hanging from its arm (towards +X)."""
    b.box((0, 0, 1.10), (.13, .13, 2.20), WOOD, I, bevel=.14); b.box((0, 0, .09), (.30, .30, .18), SKIN, I, bevel=.18)
    b.cone((0, 0, 2.18), (0, 0, 2.34), .11, METAL, I, n=4)
    b.box((.26, 0, 2.02), (.66, .085, .085), WOOD, I, bevel=.14)
    b.box((.17, 0, 1.84), (.055, .055, .40), LEATHER, I, rot=Matrix.Rotation(math.radians(45), 3, 'Y'), bevel=.12)
    x = .50
    b.tube([(x, 0, 1.99), (x, 0, 1.86)], [.010, .010], METAL, I, n=5)
    b.cone((x, 0, 1.76), (x, 0, 1.89), .15, METAL, I, n=6); b.box((x, 0, 1.755), (.22, .22, .03), METAL, I, bevel=.2); b.box((x, 0, 1.45), (.22, .22, .04), METAL, I, bevel=.2)
    for sx in (-1, 1):
        for sy in (-1, 1):
            b.box((x + sx * .092, sy * .092, 1.60), (.020, .020, .30), METAL, I, bevel=.1)
    b.use('Flame'); b.box((x, 0, 1.60), (.150, .150, .26), GLOW, I, bevel=.12); b.use('Body')


def campfire(b):
    """Ring of stones, about 1.2 m wide, with burning logs."""
    for i in range(10):
        a = i * .6283; r = .10 + .03 * _hash(i, 1, 2)
        boulder(b, (math.cos(a) * .52, math.sin(a) * .52, .06), (r * 1.25, r * 1.1, r), i, SKIN if i % 3 else SKIN2)
    b.tube([(0, 0, .0), (0, 0, .035)], [.42, .36], DARK, I, n=14, caps=('flat', 'flat'))
    for i in range(6):
        a = i * 1.047 + .25; d = V((math.cos(a), math.sin(a), 0))
        b.tube([d * .40 + V((0, 0, .05)), d * .05 + V((0, 0, .40))], [.052, .036], WOOD if i % 2 else LEATHER2, I, n=7, caps=('flat', 'flat'))
    flame(b, (0, 0, .10), .24, .85, 5)


LIGHT_PAL = pal(skin='#8b867d', skin2='#6f6a62', wood='#7a5030', leather='#8a5c38', leather2='#3d2819', metal='#4a4d54', dark='#1d1512', glow='#ffb347')

# name -> (builder, palette, ambient occlusion distance, sharp edge angle)
WORLD = dict(mountain=(mountain, ROCK_PAL, 1.6, 25), peak=(peak, ROCK_PAL, 1.2, 25), crate=(crate, CRATE_PAL, .07, 42), chest=(chest, CHEST_PAL, .2, 42), pickup=(pickup, PICKUP_PAL, .12, 42),
             challenge=(challenge, CHALLENGE_PAL, .3, 42), dummy=(dummy, DUMMY_PAL, .3, 42),
             torch_post=(torch_post, LIGHT_PAL, .2, 42), lantern_post=(lantern_post, LIGHT_PAL, .2, 42), campfire=(campfire, LIGHT_PAL, .3, 42))
