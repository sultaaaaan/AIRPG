"""Hand-held props. Grip at the origin, business end along +Z, cutting edge / shot
direction along +Y (Godot: +Y and -Z). One function per model in WEAPONS."""
from kit import *

I = W('x')


def grip(b, z0, z1, r=.015, slot=LEATHER, wraps=5):
    """Leather strip wound around the handle, a cord at both ends."""
    n = max(8, int((z1 - z0) / .011))
    b.tube([(0, 0, lerp(z0, z1, i / n)) for i in range(n + 1)],
           [(r * (1.02 if i % 2 else .86) * .85, r * (1.02 if i % 2 else .86) * 1.15) for i in range(n + 1)], slot, I, n=10, caps=('flat', 'flat'))
    for z in (z0 + .006, z1 - .006):
        b.torus((0, 0, z), r * .84, r * 1.12, .0035, LEATHER2, I, seg=10, n=4, tilt=6)


def pommel(b, z, r=.022, slot=METAL):
    b.ball((0, 0, z), (r * .72, r * 1.05, r), slot, I, 12, 7)
    b.torus((0, 0, z + r * .8), r * .55, r * .72, r * .18, DMETAL, I, seg=10, n=4)
    b.ball((0, 0, z - r * .98), r * .28, DMETAL, I, 6, 4)


def blade(b, z0, z1, w, t=.012, slot=METAL, tip=.12, curve=0.0, w1=None, fuller=True, bend=None, widths=None, back=1.0, chips=.05):
    """Forged blade: ground edges, a dark fuller and the notches of old fights.

    `bend(u)` moves it along Y, `widths` lists the width from hilt to tip, `back`
    shrinks the rear edge of a single-edged blade."""
    w1 = w * .72 if w1 is None else w1
    rng = random.Random(int(abs(z1) * 1000) + int(w * 5000))
    n = 26
    verts, faces, slots, uv = [], [], [], []
    for i in range(n):
        u = i / (n - 1)
        z = lerp(z0, z1, u)
        y = bend(u) if bend else curve * u * u
        s = max(.03, min(1, (1 - u) / tip)) ** .75 if u > 1 - tip else 1
        half = lerp(w, w1, u) / 2
        if widths:
            q = u * (len(widths) - 1); j = min(len(widths) - 2, int(q)); half = lerp(widths[j], widths[j + 1], q - j) / 2
        half = max(.0012, half * s)
        th = lerp(t, t * .55, u) / 2 * max(.12, s)
        front = half * (1 - (rng.uniform(.4, 1) * chips * 2.2 if 1 < i < n - 3 and rng.random() < .22 else rng.uniform(0, chips * .35)))
        rear = half * back * (1 - (rng.uniform(.3, 1) * chips * 1.8 if back == 1 and 1 < i < n - 3 and rng.random() < .16 else 0))
        deep = fuller and .02 < u < .66
        g = th * (.45 if deep else 1.0)
        ring = [(0, front), (th * .92, front * .48), (g, front * .16), (g, -rear * .16), (th * .92, -rear * .48), (0 if back == 1 else th * .5, -rear)]
        ring += [(-x, yy) for x, yy in ring[::-1] if x > 0 and abs(yy) < max(front, rear)] if back == 1 else [(-th * .5, -rear), (-th * .92, -rear * .48), (-g, -rear * .16), (-g, front * .16), (-th * .92, front * .48)]
        m = len(ring)
        verts += [(x, y + yy, z) for x, yy in ring]
        if i:
            for j in range(m):
                k = (j + 1) % m
                a = (i - 1) * m
                faces.append([a + j, a + k, a + m + k, a + m + j])
                mid = (ring[j][1] + ring[k][1]) / 2
                slots.append(DMETAL if deep and abs(mid) < half * .1 else slot)
                zz = lerp(z0, z1, (i - 1) / (n - 1))
                uv.append([(zz, ring[j][1] + ring[j][0]), (zz, ring[k][1] + ring[k][0]), (z, ring[k][1] + ring[k][0]), (z, ring[j][1] + ring[j][0])])
    faces.append(list(range(m))[::-1]); slots.append(slot)
    faces.append(list(range((n - 1) * m, n * m))); slots.append(slot)
    b.add(verts, faces, lambda f: slots[f], I, uv=uv)


def guard_bar(b, z, w, slot=DMETAL, droop=.020, r=.011):
    """Heavy cross guard, its flared ends bent towards the blade."""
    q = w / 2
    b.tube([(0, y * q, z + droop * abs(y) ** 2.2) for y in (-1, -.86, -.5, -.15, .15, .5, .86, 1)],
           [(r * .8, r * 1.5), (r * .95, r * 1.35), (r * .8, r * .85), (r * 1.1, r * 1.1), (r * 1.1, r * 1.1), (r * .8, r * .85), (r * .95, r * 1.35), (r * .8, r * 1.5)], slot, I, n=8, ref=(1, 0, 0), p=2.8, caps=('flat', 'flat'))
    b.box((0, 0, z + .004), (r * 3.0, r * 4.2, r * 2.7), slot, I, bevel=.3)
    for x in (-1, 1):
        b.ball((x * r * 1.5, 0, z + .004), (r * .35, r * .8, r * .8), GOLD, I, 8, 5)


def shaft(b, z0, z1, r=.016, slot=WOOD, knots=0):
    n = max(10, int((z1 - z0) / .075))
    rng = random.Random(4)
    path = [(rng.uniform(-1, 1) * knots * .5, rng.uniform(-1, 1) * knots * .5, lerp(z0, z1, i / (n - 1))) for i in range(n)]
    b.tube(path, [r * (1 + rng.uniform(-1, 1) * knots * 8) for _ in range(n)], slot, I, n=10)


def sword(b, L=.86, w=.062, g=.24, h=.12):
    grip(b, -h, .045); pommel(b, -h - .016, .027, DMETAL); guard_bar(b, .055, g); blade(b, .062, .062 + L, w, .014)


def shortsword(b):
    grip(b, -.075, .045); pommel(b, -.092, .023, DMETAL); guard_bar(b, .055, .15, droop=.006); blade(b, .062, .60, .066, .013, widths=(.062, .054, .060, .066, .058, .040), tip=.2)


def greatsword(b):      # long dark grip, winged guard, heavy blade
    grip(b, -.30, .055, .018, LEATHER2)
    b.cone((0, 0, -.30), (0, 0, -.42), .030, DMETAL, I, n=6, steps=3)
    b.ball((0, 0, -.315), (.024, .032, .024), DMETAL, I, 12, 7)
    b.torus((0, 0, -.12), .017, .022, .006, DMETAL, I, seg=12, n=5)
    b.box((0, 0, .078), (.042, .085, .060), DMETAL, I, bevel=.3)
    for x in (-1, 1):
        b.tube([(0, x * .03, .072), (0, x * .10, .070), (0, x * .165, .092), (0, x * .205, .135), (0, x * .215, .185)], [(.014, .026), (.011, .018), (.010, .017), (.008, .016), (.002, .002)], DMETAL, I, n=8, ref=(1, 0, 0))
        b.tube([(0, x * .02, .10), (0, x * .062, .125), (0, x * .078, .185), (0, x * .070, .235)], [(.011, .020), (.009, .016), (.006, .012), (.002, .002)], DMETAL, I, n=8, ref=(1, 0, 0))
        b.ball((x * .022, 0, .080), (.008, .016, .016), GOLD, I, 10, 6)
    blade(b, .09, 1.28, .108, .022, tip=.13, w1=.084)


def scimitar(b):        # a brute's falchion: single edge, wide clipped point
    grip(b, -.08, .04); pommel(b, -.098, .022, DMETAL); guard_bar(b, .05, .13, droop=-.012)
    blade(b, .055, .70, .06, .011, tip=.10, bend=lambda u: .030 * math.sin(math.pi * u * .9) - .115 * u ** 2.2,
          widths=(.040, .044, .050, .060, .074, .082, .058, .030), back=.82, chips=.09, fuller=False)


def rapier(b):
    grip(b, -.08, .04, .012); pommel(b, -.098, .021, DMETAL); guard_bar(b, .05, .19, DMETAL, droop=.0, r=.0075)
    for a in (75, 105):
        b.torus((0, .022, .0), .026, .052, .0042, DMETAL, I, seg=16, n=6, rot=Matrix.Rotation(math.radians(a), 3, 'Y'))
    b.tube([(0, 0, .040), (0, 0, .052), (0, 0, .070)], [.012, .040, .046], DMETAL, I, n=16, caps=('flat', 'flat'))
    blade(b, .06, .98, .024, .011, tip=.10, fuller=False, chips=.03)


def dagger(b):
    grip(b, -.065, .035, .013); pommel(b, -.080, .018, DMETAL); guard_bar(b, .042, .10, DMETAL, droop=-.010, r=.008); blade(b, .046, .33, .042, .012, tip=.55, w1=.030)


def axe_head(b, z, w=.17, h=.20, back=False, t=.030):
    """Forged head with a bearded, chipped edge; the socket is bound to the haft."""
    rng = random.Random(int(w * 1000))

    def side(x):
        cols, rows = 7, 15
        verts, faces, slots, uv = [], [], [], []
        for f in (1, -1):
            for i in range(cols):
                u = i / (cols - 1)
                for j in range(rows):
                    v = j / (rows - 1) * 2 - 1
                    reach = w * (1 - .16 * v * v) - (rng.uniform(.004, .013) if i == cols - 1 and rng.random() < .25 and f == 1 else 0)
                    y = lerp(.012, reach, u)
                    half = lerp(.034, h * .5, u ** 1.9)
                    drop = -h * .22 * u ** 2 if v < 0 else h * .05 * u ** 2
                    th = t * .5 * (lerp(1.0, .60, u / .7) if u < .7 else lerp(.60, .04, (u - .7) / .3))
                    if f == -1 and i == cols - 1:
                        y = verts[(cols - 1) * rows + j][1] * x
                    verts.append((f * th, x * y, z + v * half + drop * abs(v)))
        o = cols * rows
        for i in range(cols - 1):
            for j in range(rows - 1):
                a = i * rows + j
                for k, q in ((0, [a, a + 1, a + rows + 1, a + rows]), (o, [a + rows, a + rows + 1, a + 1, a])):
                    faces.append([k + e for e in q]); slots.append(METAL if i > 3 else DMETAL)
                    uv.append([(verts[k + e][2], verts[k + e][1]) for e in q])
        rim = [i * rows for i in range(cols)] + [(cols - 1) * rows + j for j in range(1, rows)] + [i * rows + rows - 1 for i in range(cols - 2, -1, -1)]
        for a, c in zip(rim, rim[1:]):
            faces.append([a, c, o + c, o + a]); slots.append(DMETAL); uv.append(None)
        b.add(verts, faces, lambda f: slots[f], I, uv=uv)
    side(1)
    if back:
        side(-1)
    else:
        b.tube([(0, -.012, z), (0, -.060, z), (0, -.105, z - .016)], [(.017, .024), (.012, .017), (.003, .004)], DMETAL, I, n=8, ref=(1, 0, 0))
    b.box((0, 0, z), (.044, .054, .105), DMETAL, I, bevel=.25)
    for q in (-.062, .062):
        b.torus((0, 0, z + q), .021, .023, .006, DMETAL, I, seg=10, n=5)
    for i in range(3):      # rawhide lashing under the head
        b.torus((0, 0, z - .085 - i * .013), .020, .021, .0065, LEATHER2, I, seg=10, n=4, tilt=10 * (-1) ** i)


def battleaxe(b):
    shaft(b, -.18, .62, .0165, knots=.003); axe_head(b, .52, .19, .26); grip(b, -.15, .06, .020); pommel(b, -.19, .021, DMETAL); b.cone((0, 0, .62), (0, 0, .71), .015, DMETAL, I, n=6)


def handaxe(b):
    shaft(b, -.11, .37, .0145, knots=.003); axe_head(b, .30, .135, .17, t=.024); grip(b, -.10, .04, .017)


def greataxe(b):
    shaft(b, -.42, .92, .020, knots=.003); axe_head(b, .74, .26, .42, back=True, t=.036); grip(b, -.30, .06, .024); grip(b, .22, .40, .023, LEATHER2)
    b.cone((0, 0, .90), (0, 0, 1.06), .020, DMETAL, I, n=6); pommel(b, -.43, .028, DMETAL)


def halberd(b):
    shaft(b, -.75, 1.05, .018, knots=.002); axe_head(b, .98, .17, .27, t=.024); blade(b, 1.05, 1.44, .050, .016, tip=.6, fuller=False); grip(b, -.10, .10, .021)
    for x in (-1, 1):
        b.box((x * .017, 0, .80), (.005, .018, .26), DMETAL, I, bevel=.2)


def mace(b):
    shaft(b, -.13, .44, .0155, DMETAL); grip(b, -.12, .05, .019); pommel(b, -.142, .022, DMETAL)
    b.torus((0, 0, .10), .015, .015, .007, DMETAL, I, seg=10, n=5); b.torus((0, 0, .40), .015, .015, .008, DMETAL, I, seg=10, n=5)
    b.ball((0, 0, .50), (.036, .036, .080), DMETAL, I, 12, 8)
    for i in range(7):
        a = i * math.pi * 2 / 7
        d = V((math.cos(a), math.sin(a), 0))
        b.poly([d * .02 + V((0, 0, .415)), d * .064 + V((0, 0, .435)), d * .078 + V((0, 0, .47)), d * .104 + V((0, 0, .505)), d * .074 + V((0, 0, .54)), d * .052 + V((0, 0, .585)), d * .02 + V((0, 0, .59))], d.cross(V((0, 0, 1))), .015, METAL, I, edge=.12)
    b.cone((0, 0, .57), (0, 0, .655), .018, METAL, I, n=6)


def spiked_mace(b):     # long haft, heavy spiked ball
    shaft(b, -.36, .70, .018, WOOD, knots=.003); grip(b, -.30, .06, .021, LEATHER2); pommel(b, -.37, .026, DMETAL)
    b.tube([(0, 0, .54), (0, 0, .57), (0, 0, .67), (0, 0, .71)], [.026, .023, .025, .036], DMETAL, I, n=10)
    b.ball((0, 0, .78), .098, DMETAL, I, 18, 12)
    b.torus((0, 0, .78), .094, .094, .012, DMETAL, I, seg=20, n=5)
    for i in range(18):
        z = 1 - 2 * (i + .5) / 18
        a = i * 2.39996
        r = math.sqrt(1 - z * z)
        d = V((r * math.cos(a), r * math.sin(a), z))
        if d.z < -.85:
            continue
        c = V((0, 0, .78))
        b.cone(c + d * .080, c + d * (.178 if i % 5 else .135), .022, METAL, I, n=6)


def hammer(b):
    shaft(b, -.16, .56, .0165, knots=.002); grip(b, -.14, .05, .020); pommel(b, -.17, .021, DMETAL)
    b.box((0, .0, .50), (.060, .070, .080), DMETAL, I, bevel=.25)
    b.tube([(0, .03, .50), (0, .065, .50), (0, .072, .50), (0, .120, .50), (0, .128, .50)], [.026, .024, .040, .043, .034], METAL, I, n=8, caps=('flat', 'flat'), ref=(1, 0, 0), p=3)
    b.tube([(0, -.03, .505), (0, -.08, .505), (0, -.135, .490), (0, -.170, .465)], [(.022, .028), (.017, .021), (.010, .013), (.002, .002)], METAL, I, n=6, ref=(1, 0, 0))
    b.cone((0, 0, .54), (0, 0, .64), .015, METAL, I, n=6)
    for x in (-1, 1):
        b.box((x * .018, 0, .38), (.005, .020, .18), DMETAL, I, bevel=.2)


def maul(b):
    shaft(b, -.40, .92, .021, knots=.003); grip(b, -.30, .05, .024); grip(b, .22, .40, .024, LEATHER2); pommel(b, -.41, .028, DMETAL)
    b.box((0, 0, .80), (.150, .27, .155), DMETAL, I, bevel=.16)
    for y in (-1, 1):
        b.box((0, y * .148, .80), (.172, .060, .178), METAL, I, bevel=.22)
        for q in range(4):
            a = math.pi / 4 + q * math.pi / 2
            c = V((math.cos(a) * .045, y * .172, .80 + math.sin(a) * .045)); b.cone(c, c + V((0, y * .032, 0)), .022, METAL, I, n=4)
        b.box((0, y * .055, .80), (.160, .030, .166), DMETAL, I, bevel=.2)


def club(b, L=.56, r=.045):
    """A torn-off limb with nails driven through it and an iron band."""
    n = 14; rng = random.Random(int(L * 100))
    b.tube([(math.sin(i * .9) * r * .22, math.cos(i * 1.3) * r * .12, lerp(-.13, L, i / (n - 1))) for i in range(n)],
           [r * v * rng.uniform(.93, 1.07) for v in (.40, .38, .39, .42, .48, .58, .70, .80, .90, 1.0, 1.06, 1.04, 1.0, .72)], WOOD, I, n=11, mod=lambda i, a: 1 + .07 * math.sin(a * 3 + i * .5))
    for t in (.70, .92):
        b.torus((0, 0, L * t), r * 1.0, r * 1.0, r * .13, DMETAL, I, seg=14, n=5, tz=r * .22)
    for i in range(9):
        a = i * 2.4
        z = L * (.60 + .042 * i)
        d = V((math.cos(a), math.sin(a), 0))
        b.cone(d * r * .8 + V((0, 0, z)), d * r * rng.uniform(1.6, 2.0) + V((0, 0, z + rng.uniform(-.2, .3) * r)), r * .16, METAL, I, n=5)
    grip(b, -.11, .05, r * .47)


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
    shaft(b, low, L, .0150, knots=.002); grip(b, -.10, .10, .018)
    b.tube([(0, 0, L - .12), (0, 0, L - .11), (0, 0, L + .03)], [.021, .018, .012], DMETAL, I, n=10)
    for i in range(3):
        b.torus((0, 0, L - .135 - i * .012), .018, .018, .006, LEATHER2, I, seg=10, n=4, tilt=9 * (-1) ** i)
    blade(b, L, L + .29, .07, .018, tip=.42, widths=(.020, .058, .076, .070, .058, .046), fuller=False, chips=.05)
    for x in (-1, 1):
        b.cone((0, x * .012, L - .015), (0, x * .062, L + .030), .010, DMETAL, I, n=5)
    b.cone((0, 0, low + .02), (0, 0, low - .07), .017, DMETAL, I, n=6)


def javelin(b):
    spear(b, .62, -.42)


def trident(b):
    shaft(b, -.62, .98, .015); grip(b, -.10, .10, .018); b.tube([(0, -.09, 1.03), (0, 0, .99), (0, .09, 1.03)], [.012] * 3, METAL, I, n=6)
    for y in (-.09, 0, .09):
        b.cone((0, y, 1.0), (0, y, 1.26 if y == 0 else 1.21), .013, METAL, I, n=5)


def sickle(b):
    grip(b, -.08, .06, .014, LEATHER2); pommel(b, -.095, .017, DMETAL)
    path = [(0, math.sin(a) * .13 - .0, .20 - math.cos(a) * .13) for a in [math.radians(x) for x in range(-20, 215, 13)]]
    b.tube(path, [(.0045 * (1 - .6 * i / len(path)), .019 * (1 - i / (len(path) + .3)) ** .7) for i in range(len(path))], METAL, I, n=4, caps=('flat', 'flat'))


def staff(b):           # a dead branch whose claws hold a cold crystal
    shaft(b, -.80, .72, .0165, WOOD, knots=.013); grip(b, -.09, .09, .022)
    for i in range(4):
        a = i * math.pi / 2 + .4
        d = V((math.cos(a), math.sin(a), 0)); e = V((-d.y, d.x, 0))
        b.tube([V((0, 0, .66)) + d * .010, V((0, 0, .76)) + d * .046, V((0, 0, .84)) + d * .072 + e * .012, V((0, 0, .91)) + d * .052 + e * .020, V((0, 0, .965 - .02 * (i % 2))) + d * .016], [.014, .013, .011, .008, .002], WOOD, I, n=7)
    b.ball((0, 0, .84), (.032, .036, .060), GLOW, I, 6, 4)
    for z in (.62, .20, -.40):
        b.torus((0, 0, z), .020, .020, .008, DMETAL, I, seg=12, n=5)
    b.sheet(lambda u, v: (-.026 - v * .015 + u * .010, .012 * math.sin(v * 5), .60 - v * .20), 3, 6, CLOTH2, I, thick=.004)
    b.cone((0, 0, -.78), (0, 0, -.86), .019, DMETAL, I, n=6)


def quarterstaff(b):
    shaft(b, -.80, .80, .018, WOOD, knots=.006); grip(b, -.12, .12, .021)
    for z in (-1, 1):
        b.tube([(0, 0, z * .70), (0, 0, z * .72), (0, 0, z * .82)], [.021, .024, .024], DMETAL, I, n=10); b.torus((0, 0, z * .755), .024, .024, .005, METAL, I, seg=12, n=5)
        for i in range(4):
            b.torus((0, 0, z * (.30 + i * .012)), .0185, .0185, .006, LEATHER2, I, seg=10, n=4, tilt=9 * (-1) ** i)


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


def shield(b):          # battered heater of planks, face along +Y, up +Z, grip at the origin
    def half(z):        # half width at a height
        return .245 if z > -.02 else .245 * max(0, 1 - ((-.02 - z) / .36) ** 1.75)
    top = lambda x: .315 - .035 * (abs(x) / .245) ** 2
    def low(x):
        return -.02 - .36 * max(0, 1 - abs(x) / .245) ** (1 / 1.75)
    face = lambda x: .088 - 1.05 * x * x
    rng = random.Random(9)
    n = 7
    for i in range(n):
        x0, x1 = lerp(-.24, .24, i / n) + .0016, lerp(-.24, .24, (i + 1) / n) - .0016
        dy = rng.uniform(-.004, .004)
        b.sheet(lambda u, v: (lerp(x0, x1, (u + 1) / 2), face(lerp(x0, x1, (u + 1) / 2)) + dy, lerp(top(lerp(x0, x1, (u + 1) / 2)), low(lerp(x0, x1, (u + 1) / 2)), v)),
                3, 8, ACCENT if i in (2, 3, 4) else CLOTH2, I, thick=.020, inner=WOOD)
    out = [(x, top(x)) for x in [lerp(-.24, .24, i / 8) for i in range(9)]] + [(.245 * (1 - q) ** 1, None) for q in [i / 9 for i in range(1, 19)]]
    pts = []
    for x, z in out:
        pts.append((x, face(x), z if z is not None else low(x)))
    pts.append(pts[0])
    b.tube(pts, [(.016, .013)] * len(pts), DMETAL, I, n=7, ref=(0, 1, 0))
    for z in (.20, -.03):   # iron bands with nails
        b.sheet(lambda u, v, z=z: (u * half(z) * .97, face(u * half(z) * .97) + .014, z + (v - .5) * .034), 13, 2, DMETAL, I, thick=.008)
        for i in range(7):
            x = (i - 3) / 3.3 * half(z)
            b.ball((x, face(x) + .020, z), (.0085, .006, .0085), METAL, I, 7, 4)
    b.tube([(0, .080, .085), (0, .100, .085), (0, .112, .085)], [.088, .082, .062], DMETAL, I, n=16, ref=(1, 0, 0), caps=('flat', 'flat'))
    b.ball((0, .108, .085), (.056, .044, .056), METAL, I, 14, 8)
    for i, (x, z, l) in enumerate(((-.12, .10, .13), (.07, -.13, .11), (.13, .13, .09))):   # old cuts
        b.box((x, face(x) + .0095, z), (.005, .006, l), DARK, I, rot=Matrix.Rotation(math.radians((38, -52, 24)[i]), 3, 'Y'), bevel=.3)
    for s in (-1, 1):
        b.tube([(0, .060, s * .10), (0, .004, s * .085), (0, .0, 0)], [.011, .012, .012], LEATHER, I, n=6, ref=(1, 0, 0))
    b.box((0, .066, .02), (.10, .012, .30), LEATHER2, I, bevel=.3)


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
WPAL = pal(leather='#5a3a28', leather2='#33221a', metal='#6f757b', dmetal='#43474d', wood='#5e4431', gold='#94733f', accent='#6e2f28', cloth='#3a3050', cloth2='#8d8470', glow='#7fc4e8', bone='#b9ab8a')


def attach_preview(name, rig, bone, scale=1.0):
    """Adds the prop skinned to `bone`, for Blender previews only."""
    b = Builder()
    WEAPONS[name](b)
    M = rig.rest[bone]
    g = b.groups['Body']
    g.v = [M @ V((p.x * scale, p.z * scale, -p.y * scale)) for p in g.v]
    g.w = [{bone: 1.0}] * len(g.v)
    return b.realize(WPAL, rig.ob, prefix='prop_')
