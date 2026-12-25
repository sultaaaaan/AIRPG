"""Hand-held props. Grip at the origin, business end along +Z, cutting edge / shot
direction along +Y (Godot: +Y and -Z). One function per model in WEAPONS."""
from kit import *

I = W('x')


def grip(b, z0, z1, r=.015, slot=LEATHER, wraps=5):
    path = [(0, 0, lerp(z0, z1, i / 8)) for i in range(9)]
    b.tube(path, [(r * (1.0 if i % 2 else .86) * .85, r * (1.0 if i % 2 else .86) * 1.15) for i in range(9)], slot, I, n=8, caps=('flat', 'flat'))


def pommel(b, z, r=.022, slot=METAL):
    b.ball((0, 0, z), (r * .8, r, r), slot, I, 8, 6)


def blade(b, z0, z1, w, t=.012, slot=METAL, tip=.12, curve=0.0, w1=None, fuller=True):
    w1 = w * .78 if w1 is None else w1
    n = 9
    path, rad = [], []
    for i in range(n):
        u = i / (n - 1)
        z = lerp(z0, z1, u)
        s = min(1, (1 - u) / tip) ** .7 if u > 1 - tip else 1
        path.append((0, curve * u * u, z)); rad.append((lerp(t, t * .7, u) / 2 * max(.15, s), max(.0015, lerp(w, w1, u) / 2 * s)))
    b.tube(path, rad, slot, I, n=4, caps=('flat', 'flat'), frames=[((1, 0, 0), (0, 1, 0))] * n)
    if fuller:
        b.box((0, curve * .1, lerp(z0, z1, .36)), (t * 1.02, w * .16, (z1 - z0) * .62), DMETAL, I, bevel=.4)


def guard_bar(b, z, w, slot=GOLD, droop=.012, r=.011):
    b.tube([(0, -w / 2, z + droop), (0, -w / 4, z), (0, w / 4, z), (0, w / 2, z + droop)], [r * 1.25, r, r, r * 1.25], slot, I, n=6, ref=(1, 0, 0))


def shaft(b, z0, z1, r=.016, slot=WOOD, knots=0):
    n = 10
    rng = random.Random(4)
    path = [(rng.uniform(-1, 1) * knots * .5, rng.uniform(-1, 1) * knots * .5, lerp(z0, z1, i / (n - 1))) for i in range(n)]
    b.tube(path, [r * (1 + rng.uniform(-1, 1) * knots * 8) for _ in range(n)], slot, I, n=8)


def sword(b, L=.80, w=.055, g=.20, h=.10):
    grip(b, -h, .045); pommel(b, -h - .012, .024, GOLD); guard_bar(b, .055, g); blade(b, .062, .062 + L, w)


def shortsword(b):
    sword(b, .52, .060, .15, .075)


def greatsword(b):      # reference 7: long dark grip, winged guard, heavy blade
    grip(b, -.30, .055, .018, LEATHER2)
    b.cone((0, 0, -.30), (0, 0, -.40), .026, DMETAL, I, n=5, steps=2, bend=(0, 0, 0))
    b.ball((0, 0, -.315), (.024, .028, .024), METAL, I, 8, 6)
    b.box((0, 0, .075), (.040, .070, .055), DMETAL, I, bevel=.3)
    for x in (-1, 1):
        b.tube([(0, x * .02, .075), (0, x * .10, .078), (0, x * .17, .105), (0, x * .215, .165)], [(.012, .024), (.010, .020), (.008, .013), (.002, .002)], DMETAL, I, n=6, ref=(1, 0, 0))
        b.tube([(0, x * .02, .10), (0, x * .07, .125), (0, x * .10, .175)], [(.010, .016), (.008, .011), (.002, .002)], METAL, I, n=6, ref=(1, 0, 0))
    blade(b, .09, 1.22, .098, .020, tip=.16, w1=.080)


def scimitar(b):
    grip(b, -.08, .04); pommel(b, -.095, .020, GOLD); guard_bar(b, .05, .13, droop=-.012)
    n = 9
    path = [(0, -.13 * (i / 8) ** 2 + .035 * math.sin(math.pi * i / 8), .055 + .60 * i / 8) for i in range(n)]
    wd = [.020, .021, .023, .026, .029, .031, .028, .018, .002]
    b.tube(path, [(.005, w) for w in wd], METAL, I, n=4, caps=('flat', 'flat'))


def rapier(b):
    grip(b, -.08, .04, .012); pommel(b, -.095, .020, GOLD); guard_bar(b, .05, .16)
    b.torus((0, .022, .0), .026, .050, .004, GOLD, I, seg=12, n=5, rot=Matrix.Rotation(math.radians(90), 3, 'Y'))
    b.ball((0, 0, .058), (.034, .034, .012), GOLD, I, 10, 5)
    blade(b, .06, .92, .022, .010, tip=.08, fuller=False)


def dagger(b):
    grip(b, -.065, .035, .013); pommel(b, -.075, .017); guard_bar(b, .042, .10, METAL, r=.008); blade(b, .046, .30, .040, .010, tip=.35)


def axe_head(b, z, w=.17, h=.20, back=False, t=.030):
    def side(x):
        pts = [(0, x * .015, z + .035), (0, x * .06, z + .042), (0, x * w * .86, z + h * .52), (0, x * w, z + h * .20), (0, x * w * 1.03, z - h * .12), (0, x * w * .84, z - h * .50), (0, x * .06, z - .036), (0, x * .015, z - .032)]
        b.poly(pts, (1, 0, 0), t, METAL, I, edge=.22)
    side(1)
    if back:
        side(-1)
    else:
        b.cone((0, -.012, z), (0, -.085, z + .006), .020, METAL, I, n=5)
    b.box((0, 0, z), (.040, .050, .085), DMETAL, I, bevel=.3)


def battleaxe(b):
    shaft(b, -.16, .62, .016); axe_head(b, .52, .17, .22); grip(b, -.14, .06, .019); b.cone((0, 0, .62), (0, 0, .70), .014, METAL, I, n=6)


def handaxe(b):
    shaft(b, -.10, .36, .014); axe_head(b, .30, .12, .15, t=.024); grip(b, -.09, .04, .017)


def greataxe(b):
    shaft(b, -.40, .92, .019); axe_head(b, .74, .23, .34, back=True, t=.034); grip(b, -.30, .06, .023); b.cone((0, 0, .90), (0, 0, 1.03), .018, METAL, I, n=6); pommel(b, -.41, .026)


def halberd(b):
    shaft(b, -.75, 1.05, .017); axe_head(b, .98, .15, .24, t=.024); blade(b, 1.05, 1.38, .045, .014, tip=.5, fuller=False)


def mace(b):
    shaft(b, -.13, .42, .015, DMETAL); grip(b, -.12, .05, .019); pommel(b, -.135, .020)
    b.ball((0, 0, .50), (.038, .038, .062), METAL, I, 10, 7)
    for i in range(6):
        a = i * math.pi / 3
        d = V((math.cos(a), math.sin(a), 0))
        b.poly([d * .02 + V((0, 0, .425)), d * .078 + V((0, 0, .46)), d * .092 + V((0, 0, .50)), d * .078 + V((0, 0, .545)), d * .02 + V((0, 0, .575))], d.cross(V((0, 0, 1))), .014, METAL, I)
    b.cone((0, 0, .555), (0, 0, .61), .018, METAL, I)


def spiked_mace(b):     # reference 3: long haft, heavy spiked ball
    shaft(b, -.36, .70, .017, DMETAL); grip(b, -.30, .06, .021, LEATHER2); pommel(b, -.37, .025, DMETAL)
    b.ball((0, 0, .78), .098, DMETAL, I, 12, 9)
    for i in range(16):
        z = 1 - 2 * (i + .5) / 16
        a = i * 2.39996
        r = math.sqrt(1 - z * z)
        d = V((r * math.cos(a), r * math.sin(a), z))
        if d.z < -.9:
            continue
        c = V((0, 0, .78))
        b.cone(c + d * .085, c + d * .172, .023, METAL, I, n=6)


def hammer(b):
    shaft(b, -.14, .50, .016); grip(b, -.12, .05, .020); pommel(b, -.15, .020)
    b.box((0, .01, .50), (.075, .17, .085), METAL, I, bevel=.22); b.box((0, 0, .50), (.085, .05, .095), DMETAL, I, bevel=.25); b.cone((0, -.07, .50), (0, -.15, .49), .026, METAL, I, n=5)


def maul(b):
    shaft(b, -.38, .80, .020); grip(b, -.30, .05, .024); b.box((0, 0, .80), (.15, .30, .16), DMETAL, I, bevel=.18)
    for y in (-.13, .13):
        b.box((0, y, .80), (.165, .045, .175), METAL, I, bevel=.2)


def club(b, L=.56, r=.045):
    n = 8
    b.tube([(math.sin(i * 1.7) * .006, 0, lerp(-.13, L, i / (n - 1))) for i in range(n)], [r * v for v in (.42, .40, .46, .62, .82, 1.0, 1.02, .8)], WOOD, I, n=8)
    for i in range(7):
        a = i * 2.4
        z = L * (.62 + .05 * i)
        b.cone((math.cos(a) * r * .8, math.sin(a) * r * .8, z), (math.cos(a) * r * 1.75, math.sin(a) * r * 1.75, z + .01), .010, METAL, I, n=5)
    grip(b, -.11, .05, r * .48)


def greatclub(b):
    club(b, 1.02, .085)


def flail(b):
    shaft(b, -.16, .40, .016); grip(b, -.14, .05, .020)
    p = V((0, .02, .42))
    for i in range(5):
        b.torus(p + V((0, .028 * i, .012 * i)), .012, .018, .0045, METAL, I, seg=8, n=4, rot=Matrix.Rotation(math.radians(90 * (i % 2)), 3, 'Y') @ Matrix.Rotation(math.radians(70), 3, 'X'))
    c = V((0, .20, .49)); b.ball(c, .055, DMETAL, I, 10, 7)
    for i in range(12):
        z = 1 - 2 * (i + .5) / 12; a = i * 2.39996; r = math.sqrt(1 - z * z); d = V((r * math.cos(a), r * math.sin(a), z))
        b.cone(c + d * .05, c + d * .09, .014, METAL, I, n=5)


def spear(b, L=1.02, low=-.62):
    shaft(b, low, L, .0145); grip(b, -.10, .10, .018); b.tube([(0, 0, L - .05), (0, 0, L + .02)], [.020, .014], DMETAL, I, n=8)
    pts = [(0, 0, L), (0, .034, L + .07), (0, .026, L + .13), (0, 0, L + .24), (0, -.026, L + .13), (0, -.034, L + .07)]
    b.poly(pts, (1, 0, 0), .020, METAL, I, edge=.45)


def javelin(b):
    spear(b, .62, -.42)


def trident(b):
    shaft(b, -.62, .98, .015); grip(b, -.10, .10, .018); b.tube([(0, -.09, 1.03), (0, 0, .99), (0, .09, 1.03)], [.012] * 3, METAL, I, n=6)
    for y in (-.09, 0, .09):
        b.cone((0, y, 1.0), (0, y, 1.26 if y == 0 else 1.21), .013, METAL, I, n=5)


def sickle(b):
    grip(b, -.08, .06, .014, WOOD); pommel(b, -.09, .016)
    path = [(0, math.sin(a) * .13 - .0, .20 - math.cos(a) * .13) for a in [math.radians(x) for x in range(-20, 215, 26)]]
    b.tube(path, [(.004, .015 * (1 - i / (len(path) + .5))) for i in range(len(path))], METAL, I, n=4, caps=('flat', 'flat'))


def staff(b):           # wizard's staff with a glowing crystal
    shaft(b, -.80, .72, .0165, WOOD, knots=.010); grip(b, -.09, .09, .021)
    for i in range(3):
        a = i * 2.094
        d = V((math.cos(a), math.sin(a), 0))
        b.tube([V((0, 0, .70)) + d * .012, V((0, 0, .78)) + d * .060, V((0, 0, .87)) + d * .062, V((0, 0, .94)) + d * .022], [.013, .012, .010, .004], WOOD, I, n=6)
    b.ball((0, 0, .84), (.036, .036, .055), GLOW, I, 6, 4)
    b.torus((0, 0, .69), .020, .020, .008, GOLD, I, seg=10, n=5)


def quarterstaff(b):
    shaft(b, -.80, .80, .018, WOOD, knots=.004); grip(b, -.12, .12, .021)
    for z in (-.78, .78):
        b.tube([(0, 0, z - .05), (0, 0, z + .05)], [.023, .023], METAL, I, n=8)


def elder_staff(b):     # reference 6: tall gnarled wood, forked top with a cord
    shaft(b, -1.02, .72, .019, WOOD, knots=.014)
    b.tube([(0, 0, .70), (.02, .01, .78), (.035, .02, .86)], [.024, .021, .012], WOOD, I, n=7)
    b.cone((0, 0, .62), (-.05, -.02, .72), .014, WOOD, I, n=6)
    for i in range(4):
        b.torus((.004 + i * .002, 0, .68 + i * .018), .024, .024, .005, CLOTH2, I, seg=9, n=4, tilt=12 * (-1) ** i)
    b.sheet(lambda u, v: (-.028 - v * .03 + u * .007, .016 * math.sin(v * 5), .68 - v * .22), 3, 6, CLOTH2, I, thick=.004)
    b.tube([(0, 0, -1.03), (0, 0, -.98)], [.022, .022], DMETAL, I, n=7)


def wand(b):
    shaft(b, -.05, .26, .008, WOOD, knots=.005); grip(b, -.05, .05, .011); b.ball((0, 0, .275), (.014, .014, .020), GLOW, I, 6, 4)


def bow(b, k=1.0):      # reference 1: brown recurve, leather wraps, light tips and bands
    P = [(0, 0, 0), (.16, -.006, 0), (.30, -.030, 0), (.44, -.074, 0), (.57, -.126, 0), (.68, -.160, 0), (.745, -.158, 0), (.79, -.132, 0)]
    R = [(.017, .022), (.016, .019), (.020, .013), (.019, .012), (.016, .011), (.013, .010), (.011, .010), (.007, .007)]
    path = [(0, y * k, -z * k) for z, y, _ in P[:0:-1]] + [(0, y * k, z * k) for z, y, _ in P]
    rad = R[:0:-1] + R
    n = len(path)
    b.tube(path, rad, WOOD, I, n=8, ref=(1, 0, 0))
    grip(b, -.085 * k, .085 * k, .024, LEATHER2)
    for s in (-1, 1):
        for z, y, r in ((.105, -.002, .023), (.36, -.047, .022), (.60, -.137, .018)):
            b.torus((0, y * k, s * z * k), r * .95, r * .80, .0055, BONE, I, seg=10, n=5, tilt=s * (12 + z * 25))
        for j in range(3):  # leather bindings near the tips
            z, y = .645 + j * .018, -.150 - j * .003
            b.torus((0, y * k, s * z * k), .0155, .0135, .0065, LEATHER, I, seg=9, n=4, tilt=s * 24)
        b.tube([(0, -.158 * k, s * .735 * k), (0, -.148 * k, s * .772 * k), (0, -.110 * k, s * .815 * k)], [.0125, .0115, .004], BONE, I, n=7)
    # string (top nock -> centre -> bottom nock)
    ny, nz = -.160 * k, .705 * k
    m = 9
    b.tube([(0, ny, lerp(nz, -nz, i / (m - 1))) for i in range(m)], [.0032 + (.0018 if i in (3, 4, 5) else 0) for i in range(m)], DARK, I, n=5, caps=('flat', 'flat'))


BOW_DRAW = .50     # how far behind the grip the string is at full draw


def bow_key(ob, k=1.0):
    """Shape key 'draw': limbs flex and the string follows the hand."""
    ob.shape_key_add(name='Basis')
    key = ob.shape_key_add(name='draw')
    ny, nz = -.160 * k, .705 * k
    for i, v in enumerate(ob.data.vertices):
        x, y, z = v.co
        u = min(1.0, abs(z) / (.79 * k))
        f = max(0, (u - .12) / .88) ** 1.7
        dy, dz = -.115 * k * f, -math.copysign(.075 * k * f, z)
        if abs(x) < .0056 and abs(y - ny) < .0056 and abs(z) <= nz + 1e-4 and abs(z) < .64 * k:   # string body
            g = 1 - abs(z) / nz
            tip = (ny - .115 * k * .83)
            dy = lerp(tip, -BOW_DRAW * k, g) - ny
            dz = -math.copysign(.055 * k * (1 - g), z) if abs(z) > 1e-6 else 0
        key.data[i].co = (x, y + dy, z + dz)


def longbow(b):
    bow(b, 1.0)


def shortbow(b):
    bow(b, .78)


def crossbow(b, k=1.0):
    # stock lies along +Z (the shot direction for this one), top side is -Y
    b.box((0, .012 * k, .13 * k), (.042 * k, .050 * k, .62 * k), WOOD, I, bevel=.25)
    b.box((0, .030 * k, -.20 * k), (.036 * k, .085 * k, .15 * k), WOOD, I, bevel=.3, taper=(1, .7))
    b.box((0, -.016 * k, .16 * k), (.016 * k, .010 * k, .50 * k), DMETAL, I, bevel=.2)
    b.tube([(0, .045 * k, .0), (0, .085 * k, -.02 * k), (0, .085 * k, -.07 * k)], [.006 * k] * 3, METAL, I, n=5)
    b.box((0, -.024 * k, .10 * k), (.022 * k, .022 * k, .035 * k), METAL, I, bevel=.3)
    pts = [(.0, .40), (.09, .405), (.19, .375), (.27, .315), (.30, .285)]
    path = [(-x * k, -.010 * k, z * k) for x, z in pts[:0:-1]] + [(x * k, -.010 * k, z * k) for x, z in pts]
    r = [.007, .010, .013, .015]
    b.tube(path, [(a * k, a * 1.4 * k) for a in r + [.017] + r[::-1]], DMETAL, I, n=6, ref=(0, 1, 0))
    b.tube([(-.295 * k, -.016 * k, .288 * k), (0, -.020 * k, .125 * k), (.295 * k, -.016 * k, .288 * k)], [.0035 * k] * 3, DARK, I, n=5, ref=(0, 1, 0))
    for z in (.36, .22):
        b.box((0, .010 * k, z * k), (.050 * k, .058 * k, .022 * k), GOLD, I, bevel=.3)
    b.torus((0, -.008 * k, .455 * k), .026 * k, .036 * k, .006 * k, METAL, I, seg=10, n=5, rot=Matrix.Rotation(math.radians(90), 3, 'X'))
    b.tube([(0, -.026 * k, .14 * k), (0, -.026 * k, .47 * k)], [.006 * k] * 2, WOOD, I, n=6)
    b.cone((0, -.026 * k, .47 * k), (0, -.026 * k, .53 * k), .011 * k, METAL, I, n=4)


def hand_crossbow(b):
    crossbow(b, .60)


def shield(b):          # round, face along +Y, up +Z, grip at the origin
    n, R = 20, .30
    rot = Matrix.Rotation(math.radians(-90), 3, 'X')    # +Z -> +Y
    prof = [(0, .055), (.10, .052), (.20, .040), (.275, .018)]
    verts, faces = [], []
    for r, h in prof:
        for j in range(n):
            a = 2 * math.pi * j / n
            verts.append(rot @ V((r * math.cos(a), r * math.sin(a), h + .02)))
    for i in range(3):
        for j in range(n):
            faces.append([i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j])
    b.add(verts, faces, lambda f: ACCENT if (f % n) // 5 % 2 == 0 else CLOTH2, I)
    b.add([v - V((0, .022, 0)) for v in verts], [f[::-1] for f in faces], WOOD, I)
    b.torus((0, .022, 0), .285, .285, .016, METAL, I, seg=20, n=6, rot=rot)
    b.ball((0, .070, 0), (.062, .042, .062), METAL, I, 12, 7)
    for i in range(8):
        a = i * math.pi / 4 + .39
        b.ball((math.cos(a) * .285, .040, math.sin(a) * .285), .011, GOLD, I, 6, 4)
    b.box((0, -.004, 0), (.045, .02, .24), LEATHER, I, bevel=.3)


def book(b):            # closed spell book, for casters and pickups
    b.box((0, 0, .11), (.045, .16, .22), WHITE, I, bevel=.1)
    for x in (-.026, .026):
        b.box((x, 0, .11), (.010, .175, .235), CLOTH, I, bevel=.2)
    b.box((0, -.086, .11), (.062, .012, .235), CLOTH, I, bevel=.3); b.box((.032, .0, .11), (.006, .06, .08), GOLD, I, bevel=.2)


def torch(b):
    shaft(b, -.12, .34, .016); b.tube([(0, 0, .32), (0, 0, .44)], [.028, .040], CLOTH2, I, n=8); b.ball((0, 0, .50), (.045, .045, .085), GLOW, I, 7, 6)


def arrow(b, bolt=False):
    """Points along +Y so that Godot sees it along -Z; centred on its middle."""
    L = .42 if bolt else .78
    r = .0085 if bolt else .0075
    y0, y1 = -L / 2, L / 2
    b.tube([(0, y0, 0), (0, y1 - .04, 0)], [r, r], LEATHER2, I, n=6, ref=(1, 0, 0))
    pts = [(-.020, y1 - .055), (0, y1 - .040), (.020, y1 - .055), (.016, y1 - .015), (0, y1 + .045), (-.016, y1 - .015)]
    b.poly([(x, y, 0) for x, y in pts], (0, 0, 1), .016, METAL, I, edge=.45)
    b.tube([(0, y1 - .085, 0), (0, y1 - .040, 0)], [r * 1.5, r * 1.2], METAL, I, n=6, ref=(1, 0, 0))
    n = 2 if bolt else 3
    for i in range(n):
        a = 2 * math.pi * i / n + (0 if bolt else math.pi / 2)
        d = V((math.cos(a), 0, math.sin(a)))
        w = .030 if bolt else .040
        ln = .10 if bolt else .15
        q = [(.004, y0 + .03), (w, y0 + .015), (w * 1.05, y0 + .045), (w * .8, y0 + ln * .75), (.004, y0 + ln + .02)]
        b.poly([d * x + V((0, y, 0)) for x, y in q], d.cross(V((0, 1, 0))), .004, ACCENT, I)
    b.tube([(0, y0 - .012, 0), (0, y0 + .02, 0)], [r * 1.35, r * 1.2], BONE, I, n=6, ref=(1, 0, 0))


def bolt(b):
    arrow(b, True)


WEAPONS = dict(sword=sword, shortsword=shortsword, greatsword=greatsword, scimitar=scimitar, rapier=rapier, dagger=dagger, battleaxe=battleaxe,
               handaxe=handaxe, greataxe=greataxe, halberd=halberd, mace=mace, spiked_mace=spiked_mace, hammer=hammer, maul=maul, club=club,
               greatclub=greatclub, flail=flail, spear=spear, javelin=javelin, trident=trident, sickle=sickle, staff=staff, quarterstaff=quarterstaff,
               elder_staff=elder_staff, wand=wand, longbow=longbow, shortbow=shortbow, crossbow=crossbow, hand_crossbow=hand_crossbow,
               shield=shield, book=book, torch=torch, arrow=arrow, bolt=bolt)
WPAL = pal(leather='#6a3d24', leather2='#3a2318', metal='#b9c2ca', dmetal='#5a626e', wood='#7d4a28', gold='#c99a3a', accent='#8a3b24', cloth='#3f2a72', cloth2='#cfc4ae', glow='#7fd4ff', bone='#d9ccaa')


def attach_preview(name, rig, bone, scale=1.0):
    """Adds the prop skinned to `bone`, for Blender previews only."""
    b = Builder()
    WEAPONS[name](b)
    M = rig.rest[bone]
    g = b.groups['Body']
    g.v = [M @ V((p.x * scale, p.z * scale, -p.y * scale)) for p in g.v]
    g.w = [{bone: 1.0}] * len(g.v)
    return b.realize(WPAL, rig.ob, prefix='prop_')
