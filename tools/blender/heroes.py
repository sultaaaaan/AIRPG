"""The seven reference-based characters: hero, skeleton, goblin, merchant, elder, knight."""
from biped import *


def shoulder_caps(s, slot, r=.082, off=0.0, trim=None):
    k = s.k
    for sd, x in SIDES:
        c = s.sho[sd] + V((x * .012 * k, 0, .012 * k))
        wf = mixw(W('UpperArm.' + sd), W('Chest'), lambda p: .35)
        s.b.ball(c, ((r + off) * k * s.bulk, (r + off) * k * s.bulk, r * .92 * k * s.bulk), slot, wf, 11, 7)
        if trim is not None:
            q = s.sho[sd].lerp(s.elb[sd], .30)
            s.b.torus(q, r * .93 * k * s.bulk, r * .93 * k * s.bulk, .010 * k, trim, wf, seg=12, n=5, rot=(s.elb[sd] - s.sho[sd]).to_track_quat('Z', 'Y').to_matrix())


def pouch(s, x, y, slot=LEATHER, size=1.0, t=.06, bone='Hips', flap=LEATHER2):
    k = s.k
    b = (0.140 * s.hipw * lerp(1, s.bulk, .75) + s.belly * .4 + .045)
    c = V((x * b * k, y * k, s.tz(t)))
    rot = Matrix.Rotation(math.radians(90 * (1 if x > 0 else -1) * (1 - abs(y) * 4)), 3, 'Z')
    s.b.box(c, (.085 * k * size, .045 * k * size, .095 * k * size), slot, W(bone), rot=rot, bevel=.35)
    s.b.box(c + V((0, 0, .025 * k * size)), (.092 * k * size, .055 * k * size, .048 * k * size), flap, W(bone), rot=rot, bevel=.35)


def hero_base(H=1.80, **kw):
    """Reference 2: hooded man in layered black leather with a torn scarf."""
    a = dict(sh=1.10, head=1.0, foot=1.04, bulk=1.10)
    a.update(kw)
    s = Biped(H=H, **a)
    k, b = s.k, s.b
    b.use('Body')
    s.torso(CLOTH, p=2.4)
    s.legs(CLOTH2, off=.006)
    s.arms(CLOTH, off=.010, t1=.66)
    s.arms(SKIN, t0=.62)
    s.hands(SKIN)
    s.boots(LEATHER2, t0=.58, off=.014, sole=DARK)
    for t in (.66, .80):       # boot straps
        for sd, x in SIDES:
            q = s.legpt(sd, t)
            b.torus(q, .066 * k, .070 * k, .009 * k, LEATHER, W('Shin.' + sd), seg=11, n=5, tz=.013 * k)
    s.head(SKIN, jaw=.70, chin=.004, brow_tilt=8)
    # layered leather jerkin
    s.torso(LEATHER2, off=.013, lo=2, hi=5, caps=('flat', 'flat'))
    s.torso(LEATHER, off=.020, lo=4, hi=6, caps=('flat', 'flat'))
    s.torso(LEATHER2, off=.027, lo=6, hi=8, caps=('flat', 'flat'))
    s.torso(LEATHER, off=.022, lo=7, hi=9, caps=('flat', 'flat'))
    for i in range(4):         # front buckles
        b.box((0, (.121 + .018 * (1 - abs(i - 2) * .35)) * lerp(1, s.bulk, .75) * k + .006 * k, s.tz(.17 + i * .075)), (.052 * k, .014 * k, .018 * k), METAL if i % 2 else GOLD, s.wt, bevel=.3)
    shoulder_caps(s, LEATHER, .080, trim=LEATHER2)
    s.bracers(LEATHER, .58, .95, .014, trim=METAL)
    s.skirt(CLOTH, hem=.40, flare=.075, ragged=.012, front_open=.30, trim=LEATHER2, folds=.035)
    s.belt(LEATHER, .115, .044, .032)
    s.belt(LEATHER2, .065, .030, .036, buckle=None)
    s.strap(LEATHER, side=-1, off=.034, w=.040, buckle=METAL)
    pouch(s, 1, .05, size=.95); pouch(s, -1, .07, size=.75)
    # second blade across the back, hilt over the left shoulder
    a0, a1 = V((.13, -.165, .10)), V((-.17, -.150, .60))
    pt = lambda t: V((lerp(a0.x, a1.x, t) * k, lerp(a0.y, a1.y, t) * k, s.tz(lerp(a0.z, a1.z, t))))
    wc = W('Chest')
    b.tube([pt(0), pt(.4), pt(.86)], [(.024 * k, .012 * k), (.030 * k, .014 * k), (.032 * k, .015 * k)], LEATHER2, wc, n=6, ref=(0, 1, 0), frames=None)
    b.tube([pt(.84), pt(.90)], [.026 * k, .026 * k], GOLD, wc, n=6)
    d = (pt(1) - pt(0)).normalized()
    side = d.cross(V((0, 1, 0))).normalized()
    b.tube([pt(.93) - side * .085 * k, pt(.93), pt(.93) + side * .085 * k], [.012 * k, .011 * k, .012 * k], GOLD, wc, n=6)
    b.tube([pt(.93), pt(1.17)], [.014 * k, .013 * k], LEATHER, wc, n=7)
    b.ball(pt(1.20), .020 * k, METAL, wc, 8, 6)
    b.use('Scarf')
    s.cowl(ACCENT, 1.14, .046, -.010)
    s.scarf_tails(ACCENT, .82)
    b.use('Hood')
    s.hood(ACCENT, size=1.0, fwd=.012, point=.09)
    # --- optional pieces, toggled from Godot
    b.use('Hair')
    h = k * s.hs
    b.ball(s.hc(0, -.012, .030), (.099 * h, .114 * h, .112 * h), HAIR, W('Head'), 14, 9, lambda d, q: (q[0], q[1] if d.y < .4 else q[1] * .90, q[2] if d.z > -.35 or d.y < 0 else max(q[2], -.02 * h)))
    b.use('Beard')
    s.beard(HAIR, .15, 1.05)
    b.use('BeardLong')
    s.beard(HAIR, .27, 1.15)
    b.use('Ears')
    for _, x in SIDES:
        b.tube([s.hc(x * .084, .050, -.004), s.hc(x * .132, .020, .022), s.hc(x * .185, -.03, .060)], [(.024 * h, .010 * h), (.022 * h, .008 * h), (.003 * h, .003 * h)], SKIN, W('Head'), n=6, ref=(0, 1, 0))
    b.use('Horns')
    for _, x in SIDES:
        b.tube([s.hc(x * .055, .075, .080), s.hc(x * .085, .085, .150), s.hc(x * .115, .025, .215), s.hc(x * .110, -.045, .245)], [.022 * h, .018 * h, .012 * h, .003 * h], BONE, W('Head'), n=7)
    b.use('Tusks')
    b.ball(s.hc(0, .082, -.074), (.060 * h, .034 * h, .026 * h), SKIN, W('Head'), 10, 6)
    for _, x in SIDES:
        b.cone(s.hc(x * .028, .104, -.070), s.hc(x * .036, .118, -.018), .010 * h, WHITE, W('Head'), n=6)
    b.use('Snout')
    b.tube([s.hc(0, .06, .000), s.hc(0, .125, -.018), s.hc(0, .185, -.036), s.hc(0, .205, -.046)], [(.066 * h, .062 * h), (.054 * h, .046 * h), (.042 * h, .032 * h), (.020 * h, .016 * h)], SKIN, W('Head'), n=10, ref=(1, 0, 0), p=2.6)
    for _, x in SIDES:
        b.ball(s.hc(x * .018, .200, -.018), .008 * h, DARK, W('Head'), 6, 4)
        b.cone(s.hc(x * .050, .060, .058), s.hc(x * .085, -.02, .150), .018 * h, BONE, W('Head'), n=6)
        b.cone(s.hc(x * .030, .180, -.048), s.hc(x * .030, .182, -.082), .008 * h, WHITE, W('Head'), n=5)
    b.use('Plate')
    s.torso(METAL, off=.036, lo=4, hi=9, caps=('flat', 'flat'), mod=lambda i, a: 1 + .05 * max(0, math.sin(a)) ** 8)
    s.torso(DMETAL, off=.040, lo=2, hi=4, caps=('flat', 'flat'))
    for sd, x in SIDES:
        wf = mixw(W('UpperArm.' + sd), W('Chest'), lambda p: .3)
        a = s.sho[sd] + V((x * .02 * k, 0, .055 * k)); q = s.sho[sd].lerp(s.elb[sd], .55) + V((x * .010 * k, 0, 0))
        s.lames(a, q, (.100 * k * s.bulk, .074 * k * s.bulk), 3, METAL, wf, flare=1.10)
        s.lames(s.legpt(sd, .52), s.legpt(sd, .93), (.076 * k, .056 * k), 2, METAL, W('Shin.' + sd), flare=1.06)
        b.ball(s.legpt(sd, .50) + V((0, .030 * k, 0)), (.058 * k, .048 * k, .060 * k), METAL, W('Shin.' + sd), 9, 6)
    return s


HERO_PAL = pal(skin='#d3a07c', hair='#33251d', cloth='#2c3040', cloth2='#22242e', leather='#574036', leather2='#282223', metal='#a9b3bd',
               gold='#b98f45', accent='#3d4a68', dark='#15131a', bone='#cbbd9c', dmetal='#5b6470')


def skeleton():
    """Reference 3: greenish bones, torn hooded cloak, leather and steel greaves."""
    s = Biped(H=1.74, sh=1.04, arm=1.10, head=1.02, hunch=20, bulk=1.0, cape_z=.12)
    k, b = s.k, s.b
    R = s.rig.bones

    def bone(p0, p1, r, wf, r2=None):
        p0, p1 = V(p0), V(p1)
        r2 = r2 or r
        b.tube([p0, p0.lerp(p1, .10), p0.lerp(p1, .26), p0.lerp(p1, .74), p0.lerp(p1, .90), p1], [r * 1.30 * k, r * 1.45 * k, r * .82 * k, r2 * .80 * k, r2 * 1.35 * k, r2 * 1.2 * k], SKIN, wf, n=8)
    # spine, pelvis, ribs
    for i in range(9):
        t = .04 + i * .058
        b.ball((0, (-.030 + .010 * math.sin(t * 7)) * k, s.tz(t)), (.030 * k, .032 * k, .022 * k), SKIN, s.wt, 8, 5)
        b.cone((0, -.05 * k, s.tz(t)), (0, -.085 * k, s.tz(t) - .018 * k), .012 * k, SKIN, s.wt, n=4)
    for _, x in SIDES:
        b.ball((x * .075 * k, -.005 * k, s.tz(.035)), (.070 * k, .042 * k, .072 * k), SKIN, W('Hips'), 10, 7, rot=Matrix.Rotation(math.radians(x * 28), 3, 'Y'))
        b.tube([(x * .02 * k, .025 * k, s.tz(.47)), (x * .10 * k, .035 * k, s.tz(.495)), (x * .185 * k, -.010 * k, s.tz(.505))], [.014 * k, .012 * k, .016 * k], SKIN, W('Chest'), n=6)
        b.poly([(x * .05 * k, -.088 * k, s.tz(.47)), (x * .15 * k, -.080 * k, s.tz(.48)), (x * .11 * k, -.098 * k, s.tz(.33))], (0, 1, 0), .016 * k, SKIN, W('Chest'))
        for i in range(6):
            t = .455 - i * .040
            w = (.118, .138, .148, .146, .134, .112)[i]
            path = []
            for q in range(7):
                a = math.radians(-82 + q * (152 if i < 4 else 118) / 6)
                path.append((x * w * math.cos(a) * k, (.094 * math.sin(a) + .004) * k, s.tz(t) - (.030 * (q / 6) - .012 * math.sin(q / 6 * math.pi)) * k * (1.5 if i > 2 else 1)))
            b.tube(path, [(.0135 * k, .010 * k)] * 7, SKIN, s.wt, n=6, ref=(0, 0, 1))
    b.tube([(0, .098 * k, s.tz(.46)), (0, .104 * k, s.tz(.38)), (0, .098 * k, s.tz(.31))], [(.022 * k, .010 * k), (.018 * k, .010 * k), (.010 * k, .008 * k)], SKIN, s.wt, n=6)
    b.ball((0, 0, s.tz(.33)), (.095 * k, .062 * k, .125 * k), DARK, s.wt, 10, 7)     # dark hollow so the cage reads solid
    # limbs
    for sd, x in SIDES:
        bone(s.sho[sd], s.elb[sd], .025, s.wa[sd])
        off = V((0, .016 * k, 0))
        bone(s.elb[sd] + off, s.wri[sd] + off * .8, .016, s.wa[sd]); bone(s.elb[sd] - off, s.wri[sd] - off * .8, .015, s.wa[sd])
        bone(s.legpt(sd, 0), s.legpt(sd, .5), .034, s.wl[sd], .032)
        bone(s.legpt(sd, .5), s.legpt(sd, 1), .028, s.wl[sd], .024)
        w, d = s.wri[sd], (s.wri[sd] - s.elb[sd]).normalized()
        wh = W('Hand.' + sd)
        b.ball(w + d * .012 * k, (.022 * k, .030 * k, .018 * k), SKIN, wh, 8, 5)
        for i in range(4):
            y = V((0, (.030 - i * .020) * k, 0))
            o = w + d * .02 * k + y * .8; m = w + d * .078 * k + y; e = m + d * .034 * k + V((-x * .012 * k, 0, 0)); f = e + V((-x * .036 * k, 0, 0)) + d * .010 * k
            b.tube([o, m, e, f], [.0095 * k, .0105 * k, .0095 * k, .006 * k], SKIN, wh, n=5)
        o = w + d * .02 * k + V((0, .030 * k, 0))
        b.tube([o, o + d * .03 * k + V((0, .02 * k, 0)), o + d * .062 * k + V((-x * .014 * k, .012 * k, 0))], [.010 * k, .011 * k, .007 * k], SKIN, wh, n=5)
    # skull
    h, wh = k * s.hs, W('Head')

    def cran(d, q):
        x, y, z = q
        if d.z < -.1:
            x *= lerp(1, .66, min(1, (-d.z - .1) * 1.3)); y = y * .9 + .012 * h
        return (x, y, z)
    b.ball(s.hc(0, -.004, .028), (.094 * h, .112 * h, .108 * h), SKIN, wh, 16, 11, cran)
    b.ball(s.hc(0, .062, -.040), (.056 * h, .044 * h, .038 * h), SKIN, wh, 10, 6)
    b.ball(s.hc(0, .082, .036), (.070 * h, .026 * h, .016 * h), SKIN, wh, 10, 5)
    for _, x in SIDES:
        b.ball(s.hc(x * .037, .090, .006), (.026 * h, .020 * h, .024 * h), DARK, wh, 9, 6)
        b.ball(s.hc(x * .035, .104, .006), (.0085 * h, .006 * h, .0085 * h), GLOW, wh, 6, 4)
        b.ball(s.hc(x * .062, .062, -.028), (.020 * h, .030 * h, .014 * h), SKIN, wh, 7, 5)
        b.cone(s.hc(x * .007, .104, -.045), s.hc(x * .003, .102, -.012), .009 * h, DARK, wh, n=4)
    for i in range(6):
        b.box(s.hc((i - 2.5) * .0135, .096 - abs(i - 2.5) * .0045, -.071), (.0115 * h, .010 * h, .018 * h), WHITE, wh, bevel=.3)
        b.box(s.hc((i - 2.5) * .0125, .093 - abs(i - 2.5) * .0045, -.091), (.0105 * h, .010 * h, .016 * h), WHITE, W('Jaw'), bevel=.3)
    b.sheet(lambda u, v: s.hc(math.sin(u * 1.5) * .070, .004 + math.cos(u * 1.5) * .088, -.040 - .062 * (1 - abs(u) ** 3) - v * .028), 11, 3, SKIN, W('Jaw'), thick=.022 * h)
    # leather chest piece, belt, tassets, bracers
    wc = s.wt
    b.sheet(lambda u, v: (u * lerp(.120, .030, v ** 1.5) * k, (.122 - .055 * u * u + .010 * math.sin(v * 3)) * k, s.tz(.49 - v * .20 + .02 * abs(u))), 9, 6, LEATHER, wc, thick=.018 * k)
    b.sheet(lambda u, v: (u * .150 * k, (.128 - .080 * u * u) * k, s.tz(.33 - .055 * (1 - abs(u)) + v * .038)), 11, 2, LEATHER2, wc, thick=.018 * k)
    for sd, x in SIDES:
        b.sheet(lambda u, v, x=x: (x * (.075 + .035 * v + u * .022) * k, (.115 - .19 * v + .02 * math.sin(v * 3.1)) * k, s.tz(.49 + .055 * math.sin(v * 3.1))), 3, 9, LEATHER2, W('Chest'), thick=.014 * k)
    s.belt(LEATHER, .075, .052, .020, buckle=METAL); s.belt(LEATHER2, .118, .024, .022, buckle=None)
    wsk = s.wskirt(s.hipz * .55, .85)
    for x, y, w in ((.135, .030, .075), (-.135, .030, .075), (.125, -.075, .060), (-.125, -.075, .060)):
        b.sheet(lambda u, v, x=x, y=y, w=w: ((x * (1 + .25 * v)) * k, (y + u * w * (1 - .25 * v * v)) * k, s.tz(.06 - v * .25 + .035 * abs(u) * v)), 5, 5, LEATHER, wsk, thick=.016 * k)
    rng = random.Random(5)
    jag = [rng.random() for _ in range(9)]
    for y in (.108, -.112):
        b.sheet(lambda u, v, y=y: (u * (.080 + .018 * v) * k, (y * (1 + .12 * v) + .010 * math.sin(u * 8)) * k, s.tz(.06 - v * (.40 - .10 * jag[int((u + 1) * 4)]))), 9, 6, ACCENT, wsk, thick=.012 * k)
    s.bracers(LEATHER, .60, .93, .022, trim=LEATHER2)
    # steel knees, shins, boots
    for sd, x in SIDES:
        wf = W('Shin.' + sd)
        b.tube([s.legpt(sd, .60), s.legpt(sd, .80), s.legpt(sd, 1.0)], [.052 * k, .056 * k, .046 * k], LEATHER2, wf, n=9)
        fr = V((0, .034 * k, 0))
        b.tube([s.legpt(sd, .56) + fr * .7, s.legpt(sd, .66) + fr, s.legpt(sd, .82) + fr, s.legpt(sd, .97) + fr * .8], [(.050 * k, .032 * k), (.054 * k, .040 * k), (.048 * k, .036 * k), (.044 * k, .034 * k)], METAL, wf, n=9, p=1.7)
        b.ball(s.legpt(sd, .50) + fr * 1.1, (.056 * k, .044 * k, .070 * k), METAL, wf, 9, 7)
        b.torus(s.legpt(sd, .57) + fr * .6, .054 * k, .044 * k, .011 * k, DMETAL, wf, seg=12, n=5)
    s.foot(LEATHER2, DARK, point=.02, off=.006)
    b.ball((s.hipx, .095 * k, .050 * k), (.040 * k, .055 * k, .026 * k), METAL, W('Foot.R'), 8, 5); b.ball((-s.hipx, .095 * k, .050 * k), (.040 * k, .055 * k, .026 * k), METAL, W('Foot.L'), 8, 5)
    # gold crown hanging at the right hip
    c = V((.178 * k, .050 * k, s.tz(-.015))); rot = Matrix.Rotation(math.radians(80), 3, 'Y') @ Matrix.Rotation(math.radians(20), 3, 'X')
    b.torus(c, .058 * k, .058 * k, .008 * k, GOLD, W('Hips'), seg=14, n=5, tz=.018 * k, rot=rot)
    for i in range(7):
        a = i * 2 * math.pi / 7
        d = V((math.cos(a), math.sin(a), 0))
        b.cone(c + rot @ (d * .058 * k + V((0, 0, .012 * k))), c + rot @ (d * .066 * k + V((0, 0, .052 * k))), .013 * k, GOLD, W('Hips'), n=4)
    # cloak
    s.cape(ACCENT, bottom=.14, wrap=112, wide=1.5, ragged=.20, folds=.022, depth=1.2, collar=1.15, nu=25, inner=DARK)
    s.cowl(ACCENT, 1.12, .040, -.004)
    s.hood(ACCENT, size=1.10, point=.12, fwd=.004)
    return s


SKELETON_PAL = pal(skin='#a9b48c', white='#cfcfa6', leather='#7a5230', leather2='#4d3220', metal='#a3b0bc', dmetal='#66717d', accent='#434852', gold='#d8b84a', dark='#14161a', glow='#d6ff8a')


def goblin():
    """Reference 4: green, bald, pot-bellied, long arms and ears, toothy grin."""
    s = Biped(H=1.60, leg=.84, torso=.98, arm=1.26, sh=.98, head=1.42, neck=.7, bulk=.86, hip=.95, foot=1.18, hunch=20, belly=.085)
    k, b = s.k, s.b
    s.torso(SKIN, muscle=0)
    b.ball((0, .105 * k, s.tz(.15)), (.150 * k, .100 * k, .135 * k), SKIN2, s.wt, 14, 9)
    b.ball((0, .203 * k, s.tz(.135)), .008 * k, DARK, s.wt, 6, 4)
    s.arms(SKIN, muscle=1.4); s.legs(SKIN)
    s.hands(SKIN, 1.32, claws=1, claw_len=.034)
    s.foot(SKIN, bare=True, claws=True)
    h, wh = k * s.hs, W('Head')
    s.head(SKIN, jaw=.62, chin=.018, wide=1.04, nose=0, eye=None, brow=None, ears=None, mouth=None, long=.98)
    b.tube([s.hc(0, .084, .022), s.hc(0, .112, -.006), s.hc(0, .142, -.030), s.hc(0, .098, -.038)], [.010 * h, .014 * h, (.022 * h, .015 * h), .008 * h], SKIN, wh, n=8)
    for _, x in SIDES:
        rot = Matrix.Rotation(math.radians(-x * 16), 3, 'Y')
        b.ball(s.hc(x * .042, .088, .012), (.026 * h, .014 * h, .013 * h), GLOW, wh, 9, 6, rot=rot)
        b.ball(s.hc(x * .038, .100, .011), (.006 * h, .005 * h, .010 * h), DARK, wh, 6, 4)
        b.box(s.hc(x * .042, .094, .033), (.060 * h, .024 * h, .017 * h), SKIN, wh, rot=Matrix.Rotation(math.radians(-x * 24), 3, 'Y'), bevel=.45)
        b.tube([s.hc(x * .078, .010, -.012), s.hc(x * .150, -.010, .012), s.hc(x * .225, -.040, .038), s.hc(x * .305, -.085, .062)], [(.036 * h, .014 * h), (.036 * h, .010 * h), (.022 * h, .007 * h), (.003 * h, .003 * h)], SKIN, wh, n=7, ref=(0, .3, 1))
        b.tube([s.hc(x * .100, .010, -.004), s.hc(x * .150, .002, .012), s.hc(x * .225, -.028, .038)], [(.016 * h, .010 * h), (.020 * h, .010 * h), (.010 * h, .006 * h)], SKIN2, wh, n=6, ref=(0, .3, 1))
    # grin: dark crescent on the lower face with triangular teeth
    g = lambda u, v: s.hc(math.sin(u * 1.0) * .072, .030 + math.cos(u * 1.0) * .078, -.052 + .034 * u * u - (v - .5) * .040 * (1 - .75 * u * u))
    b.sheet(g, 11, 4, LEATHER2, wh, thick=.012 * h)
    for i in range(7):
        u = (i - 3) / 3.6
        p = g(u, 0) + V((0, .006 * h, .002 * h)); b.cone(p, p + V((0, .002 * h, -.021 * h)), .0085 * h, WHITE, wh, n=4)
        if i % 2 == 0:
            p = g(u * .85, 1) + V((0, .006 * h, -.002 * h)); b.cone(p, p + V((0, .002 * h, .019 * h)), .0075 * h, WHITE, wh, n=4)
    s.skirt(LEATHER, hem=.60, flare=.050, top=.045, off=.020, ragged=.050, folds=.05, n=26)
    s.belt(LEATHER2, .040, .026, .026, buckle=BONE)
    return s


GOBLIN_PAL = pal(skin='#4f9a45', skin2='#6db358', glow='#ffe23a', leather='#80502a', leather2='#571a1a', bone='#e8dcae', white='#f1e8c8')


def merchant():
    """Reference 5: big hunched trader with fez, patterned vest, basket and book."""
    s = Biped(H=1.86, sh=1.20, bulk=1.34, hip=1.15, head=1.12, arm=1.02, neck=.75, leg=.92, hunch=17, belly=.060, foot=1.16)
    k, b = s.k, s.b
    h, wh = k * s.hs, W('Head')
    s.torso(CLOTH2)
    s.legs(CLOTH, off=.022, t1=.80, flare=.034, puff=.012); s.legs(SKIN, t0=.74)
    s.foot(SKIN, bare=True)
    for sd, x in SIDES:
        wf = W('Foot.' + sd); c = x * s.hipx
        b.box((c, .062 * k, .004 * k), (.118 * k, .285 * k, .020 * k), WOOD, wf, bevel=.3)
        for y in (-.02, .12):
            b.box((c, y * k, -.012 * k), (.108 * k, .035 * k, .022 * k), LEATHER2, wf, bevel=.2)
        for q in (-1, 1):
            b.tube([(c + q * .054 * k, .03 * k, .018 * k), (c + q * .038 * k, .10 * k, .060 * k), (c, .155 * k, .040 * k)], [.010 * k] * 3, LEATHER, wf, n=5)
    s.arms(CLOTH2, off=.030, t1=.60, puff=.020, cuff=.012); s.arms(SKIN, t0=.5); s.hands(SKIN, 1.18)
    s.bracers(GOLD, .82, .97, .012)
    # head: long face, big nose, smile, fez
    s.head(SKIN, jaw=.86, chin=.022, wide=1.02, nose=2.0, brow=SKIN, mouth=None, long=1.10, brow_ridge=1.0, brow_tilt=6)
    b.sheet(lambda u, v: s.hc(math.sin(u) * .070, .030 + math.cos(u) * .084 + .010 * (1 - abs(u)), -.086 + .024 * u * u - v * .010), 9, 2, LEATHER2, wh, thick=.012 * h)
    b.ball(s.hc(0, .098, -.112), (.040 * h, .026 * h, .022 * h), SKIN, wh, 9, 6)
    b.tube([s.hc(0, -.012, .085), s.hc(0, -.014, .095), s.hc(0, -.018, .165), s.hc(0, -.024, .225)], [.108 * h, .106 * h, .090 * h, .068 * h], CLOTH, wh, n=14, caps=('flat', 'round'), dome=.12)
    for i in range(5):
        a = math.radians(90 + (i - 2) * 32)
        p = s.hc(math.cos(a) * .100, -.015 + math.sin(a) * .100, .130)
        n = V((math.cos(a), math.sin(a), .15))
        t = V((-math.sin(a), math.cos(a), 0))
        u = V((0, -.0, 1))
        b.poly([p + u * .024 * h, p + t * .014 * h, p - u * .024 * h, p - t * .014 * h], n, .010 * h, GOLD, wh)
    s.cowl(ACCENT, 1.34, .058, -.012, lump=.12)
    # vest: torso shell plus long front panels and back
    s.torso(CLOTH, off=.020, lo=2, hi=9, caps=('flat', 'flat'))
    for sd, x in SIDES:                 # sleeveless shoulder rims
        s.b.torus(s.sho[sd].lerp(s.elb[sd], .10), .088 * k * s.bulk * .92, .088 * k * s.bulk * .92, .014 * k, GOLD, mixw(W('UpperArm.' + sd), W('Chest'), lambda p: .5), seg=14, n=5, rot=(s.elb[sd] - s.sho[sd]).to_track_quat('Z', 'Y').to_matrix())
    s.skirt(LEATHER2, hem=.36, flare=.040, off=.012, top=.12, folds=.05)
    zb = s.hipz * .34
    wsk = s.wskirt(zb, .75)
    rx = .132 * s.hipw * lerp(1, s.bulk, .75) + s.belly * .5 + .040
    ry = .095 * lerp(1, s.bulk, .75) + s.belly * .7 + .044
    zt = s.tz(.13)

    def panel(a0, a1):
        def fn(u, v):
            a = lerp(a0, a1, (u + 1) / 2)
            f = .075 * v ** .8
            return ((rx + f) * math.cos(a) * k, (s.belly * .45 * (1 - v) + (ry + f) * math.sin(a)) * k, lerp(zt, zb, v))
        return fn
    for a0, a1, nu in ((68, -12, 9), (192, 112, 9), (-10, -170, 13)):
        fn = panel(math.radians(a0), math.radians(a1))
        b.sheet(fn, nu, 7, CLOTH, wsk, thick=.014 * k)
        up = lambda u, v, fn=fn: V(fn(u, v)) + V((fn(u, v)[0], fn(u, v)[1], 0)).normalized() * .010 * k
        for e in (-.97, .97):           # gold edging
            b.sheet(lambda u, v, e=e, up=up: up(e + u * .055, v), 2, 7, GOLD, wsk, thick=.010 * k)
        b.sheet(lambda u, v, up=up: up(u, .965 + v * .035), nu, 2, GOLD, wsk, thick=.010 * k)
        for q in range(3 if nu == 9 else 6):    # diamond pattern
            u0, v0 = (0 if nu == 9 else (-.55 if q % 2 else .55)), (.22 + .28 * q) if nu == 9 else (.22 + .28 * (q // 2))
            c = up(u0, v0)
            du, dv = up(u0 + .16 * 9 / nu, v0) - up(u0 - .16 * 9 / nu, v0), up(u0, v0 + .075) - up(u0, v0 - .075)
            b.poly([c + dv / 2, c + du / 2, c - dv / 2, c - du / 2], du.cross(dv), .010 * k, GOLD, wsk)
    for _, x in SIDES:                  # gold lapels
        b.sheet(lambda u, v, x=x: (x * (lerp(.085, .055, v) + u * .022) * k, (lerp(.118, .150, v ** .7) * lerp(1, s.bulk, .75) + .014) * k, s.tz(.50 - .30 * v)), 3, 7, GOLD, s.wt, thick=.014 * k)
    s.belt(LEATHER, .100, .055, .040, buckle=None)
    c = V((0, (ry + s.belly * .5 + .010) * k, s.tz(.085)))
    b.torus(c, .058 * k, .068 * k, .011 * k, GOLD, W('Hips'), seg=14, n=6, rot=Matrix.Rotation(math.radians(90), 3, 'X'))
    # bag at the right hip with strap
    c = V(((rx + .12) * k, .02 * k, s.tz(-.10)))
    b.ball(c, (.115 * k, .165 * k, .135 * k), LEATHER, W('Hips'), 14, 9, lambda d, q: (q[0], q[1], q[2] if d.z < .3 else q[2] * .78))
    b.ball(c + V((.012 * k, 0, .035 * k)), (.118 * k, .172 * k, .095 * k), LEATHER, W('Hips'), 14, 8, shade=1.0)
    b.torus(c + V((.020 * k, 0, .0)), .112 * k, .165 * k, .010 * k, GOLD, W('Hips'), seg=16, n=5)
    for y in (-.06, .06):
        b.box(c + V((.118 * k, y * k, -.02 * k)), (.018 * k, .026 * k, .085 * k), LEATHER2, W('Hips'), bevel=.3); b.ball(c + V((.126 * k, y * k, -.02 * k)), .013 * k, GOLD, W('Hips'), 7, 5)
    s.strap(LEATHER2, side=-1, off=.052, w=.040, buckle=None, z0=.51, z1=.06)
    # bottles on the left
    for i, (y, sl) in enumerate(((.07, GLOW), (-.02, CLOTH), (-.10, SKIN2))):
        p = V((-(rx + .045) * k, y * k, s.tz(.02)))
        b.tube([p - V((0, 0, .05 * k)), p + V((0, 0, .03 * k)), p + V((-.006 * k, 0, .06 * k)), p + V((-.010 * k, 0, .115 * k))], [.030 * k, .032 * k, .014 * k, .013 * k], sl, W('Hips'), n=8)
        b.ball(p + V((-.011 * k, 0, .122 * k)), .015 * k, WOOD, W('Hips'), 6, 4)
        b.torus(p - V((0, 0, .005 * k)), .034 * k, .034 * k, .009 * k, LEATHER, W('Hips'), seg=9, n=4)
    # wicker basket on the back
    wc = W('Chest'); y0 = -.275
    for i in range(9):
        t = i / 8
        r = .125 + .045 * math.sin(math.pi * (.15 + t * .75))
        b.torus((0, (y0 - .02 * t) * k, s.tz(.06 + t * .50)), r * 1.12 * k, r * .92 * k, .021 * k, WOOD if i % 2 else LEATHER, wc, seg=14, n=5, lump=.12, tz=.034 * k)
    b.tube([(0, y0 * k, s.tz(.05)), (0, (y0 - .02) * k, s.tz(.50))], [.135 * k, .150 * k], LEATHER2, wc, n=12, caps=('flat', 'flat'))
    for i in range(5):
        a = i * 1.2566 + .3
        p = V((math.cos(a) * .165 * k, (y0 - .02 + math.sin(a) * .135) * k, 0))
        b.tube([p + V((0, 0, s.tz(.48))), p + V((0, 0, s.tz(.62)))], [.018 * k, .026 * k], WOOD, wc, n=7, caps=('flat', 'flat'))
    b.torus((0, (y0 - .02) * k, s.tz(.605)), .165 * k, .135 * k, .016 * k, WOOD, wc, seg=16, n=5, lump=.2)
    b.ball((.04 * k, (y0 - .01) * k, s.tz(.53)), (.07 * k, .06 * k, .06 * k), ACCENT, wc, 8, 6); b.ball((-.06 * k, (y0 - .04) * k, s.tz(.53)), (.06 * k, .05 * k, .055 * k), LEATHER2, wc, 8, 6)
    return s


def merchant_book(s):
    """Open book, modelled in the reading pose and mapped back onto the right hand."""
    k, b = s.k, s.b
    P = s.pose(hip=(0, 0, -.012), hR=(.17, .34, -.17, .8, -.2, -.5), hL=(-.17, .34, -.17, -.8, -.2, -.5), hd=(9, 0, 0), nk=(6, 0, 0),
               dR=(0, .35, .94, -1, 0, 0, 1), dL=(0, .35, .94, 1, 0, 0, 1))
    S = Solver(s.rig)
    keep = Solver.finish
    box = {}

    def grab(self):
        box['R'], box['P'] = dict(self.R), dict(self.P)
        return {}
    Solver.finish = grab
    s.solve(P)
    Solver.finish = keep
    Rr, Pr, h0 = box['R']['Hand.R'], box['P']['Hand.R'], s.rig.bones['Hand.R'][0]
    pl, pr = box['P']['Hand.L'], box['P']['Hand.R']
    mid = (pl + pr) / 2 + V((0, .055 * k, .035 * k))
    # local book frame: u across, w up the page (towards the reader's far side), n page normal (towards the face)
    tilt = math.radians(42)
    U, Wd, Nn = V((1, 0, 0)), V((0, math.cos(tilt), math.sin(tilt))), V((0, -math.sin(tilt), math.cos(tilt)))
    back = lambda p: Rr.transposed() @ (V(p) - Pr) + h0
    wf = W('Hand.R')

    def put(u, w, n):
        return back(mid + U * u * k + Wd * w * k + Nn * n * k)
    ang = .22
    for x in (-1, 1):
        lift = lambda u: abs(u) * ang
        def quad(fn, slot, nu, nv, th):
            b.sheet(fn, nu, nv, slot, wf, thick=th * k)
        quad(lambda u, v, x=x: put(x * (.010 + .215 * (u + 1) / 2), (v - .5) * .34, lift((u + 1) / 2 * .215) - .020), CLOTH3, 4, 4, .014)
        quad(lambda u, v, x=x: put(x * (.004 + .200 * (u + 1) / 2), (v - .5) * .31, lift((u + 1) / 2 * .20) + .004 + .020 * math.sin((u + 1) / 2 * math.pi * .9)), WHITE, 6, 4, .034)
        for a, c in ((-1, -1), (-1, 1), (1, -1), (1, 1)):     # gold corners
            u0 = .19 if a > 0 else .045
            quad(lambda u, v, x=x, u0=u0, c=c: put(x * (u0 + u * .028), c * .150 + (v - .5) * .045, lift(u0) - .028), GOLD, 2, 2, .010)
        quad(lambda u, v, x=x: put(x * (.118 + u * .035), (v - .5) * .11, lift(.118) - .029), GOLD, 2, 2, .008)
        for q in range(5):       # glowing runes on the pages
            quad(lambda u, v, x=x, q=q: put(x * (.105 + u * (.060 - .012 * (q % 2))), .105 - q * .050 + (v - .5) * .012, lift(.105) + .043 + .004), GLOW, 3, 2, .004)
    b.tube([put(0, -.175, -.022), put(0, .175, -.022)], [.020 * k, .020 * k], GOLD, wf, n=7)


CLOTH3 = DMETAL     # the merchant has no dark metal, so that slot colours the book cover
MERCHANT_PAL = pal(skin='#e0a98a', cloth='#4d7a2e', cloth2='#ddd6e6', leather='#8a5630', leather2='#6e1f22', gold='#e0b040', accent='#7f9a2c', wood='#7a5534', dmetal='#4a2f9c', glow='#ffcf5a', skin2='#58c8b0', white='#f6ecd0')


def elder():
    """Reference 6: bald, white beard, quilted red-brown jacket, cuffed boots."""
    s = Biped(H=1.74, sh=1.04, bulk=1.06, head=1.03, hunch=7, belly=.018)
    k, b = s.k, s.b
    h, wh = k * s.hs, W('Head')
    s.torso(CLOTH2); s.legs(CLOTH, off=.016)
    s.boots(LEATHER2, t0=.60, off=.014, cuff=BONE, sole=DARK)
    s.arms(CLOTH2, off=.012, t0=.30, t1=.93, puff=.018, cuff=-.006); s.hands(SKIN)
    s.head(SKIN, jaw=.78, wide=1.0, nose=1.35, brow=HAIR, brow_ridge=.8, mouth=None)
    s.beard(HAIR, .185, 1.02, seed=2)
    b.tube([s.hc(-.05, .096, -.055), s.hc(0, .114, -.042), s.hc(.05, .096, -.055)], [.007 * h, .015 * h, .007 * h], HAIR, wh, n=6)
    # hair only around the back and sides
    b.sheet(lambda u, v: s.hc(math.sin(u * 1.95) * (.090 + .012 * math.sin(v * 3)), -.006 - math.cos(u * 1.95) * .104 - .012 * v, .030 - .020 * abs(u) - v * (.125 + .014 * math.sin(u * 17))), 17, 5, HAIR, wh, thick=.020 * h)
    # quilted jacket
    quilt = lambda i, a: 1 + .022 * abs(math.sin(a * 8))
    s.torso(ACCENT, off=.022, lo=2, hi=9, caps=('flat', 'flat'), mod=quilt, n=32)
    s.skirt(ACCENT, hem=.80, flare=.035, off=.030, top=.12, folds=.04, front_open=.25, power=.55, n=28)
    b.torus((0, .004 * k, s.shz + .022 * k), .080 * k, .080 * k, .017 * k, ACCENT, mixw(W('Chest'), W('Neck'), lambda p: .4), seg=14, n=5, tz=.032 * k)
    for sd, x in SIDES:
        wf = mixw(W('UpperArm.' + sd), W('Chest'), lambda p: .3)
        d = (s.elb[sd] - s.sho[sd]).normalized()
        q = d.to_track_quat('Z', 'Y').to_matrix()
        s.arms(ACCENT, off=.024, t0=.02, t1=.44, cuff=.014, sides=sd)
        for i in range(8):          # slashed shoulder roll, white between the panes
            a = i * math.pi / 4
            r = V((math.cos(a), math.sin(a), 0))
            P = [s.sho[sd] - d * .035 * k + q @ (r * .062 * k), s.sho[sd] + d * .025 * k + q @ (r * .094 * k), s.sho[sd] + d * .085 * k + q @ (r * .080 * k)]
            b.tube(P, [.012 * k, .019 * k, .012 * k], ACCENT if i % 2 else CLOTH2, wf, n=5)
        b.torus(s.sho[sd].lerp(s.elb[sd], .86), .076 * k, .076 * k, .009 * k, LEATHER, W('UpperArm.' + sd), seg=12, n=4, rot=q)
    for i in range(5):              # laces
        t = .17 + i * .068
        y = (.118 + .020 * math.sin(i * .8)) * k + .014 * k
        for x in (-1, 1):
            b.tube([(x * .024 * k, y, s.tz(t)), (-x * .024 * k, y + .003 * k, s.tz(t + .040))], [.0055 * k, .0055 * k], BONE, s.wt, n=4)
            b.ball((x * .028 * k, y, s.tz(t)), .008 * k, GOLD, s.wt, 6, 4)
    b.sheet(lambda u, v: (u * .010 * k, (.128 + .012 * math.sin(v * 3)) * k, s.tz(.50 - .37 * v)), 2, 6, DARK, s.wt, thick=.010 * k)
    s.belt(LEATHER, .100, .046, .046, buckle=METAL)
    pouch(s, 1, .045, LEATHER, 1.45, t=.02)
    b.torus((-.12 * k, (.12 + .04) * k, s.tz(.075)), .018 * k, .022 * k, .005 * k, METAL, W('Hips'), seg=10, n=4, rot=Matrix.Rotation(math.radians(90), 3, 'X'))
    return s


ELDER_PAL = pal(skin='#d59a78', hair='#e9e6df', cloth='#3b332f', cloth2='#ded6c6', leather='#7a4423', leather2='#4a2e1f', accent='#7d3b22', bone='#b9a995', metal='#b5b9bd', gold='#b08a48')


def knight():
    """Reference 7: dark layered plate, winged helm with plume, torn teal cape."""
    s = Biped(H=1.86, sh=1.13, bulk=1.08, head=.96, foot=1.06, cape_z=.12)
    k, b = s.k, s.b
    h, wh = k * s.hs, W('Head')
    bf = lerp(1, s.bulk, .75)
    s.torso(LEATHER2); s.legs(LEATHER2, off=.010); s.arms(ACCENT, off=.016, t1=.68); s.hands(DMETAL, 1.12)
    # breastplate with a centre ridge, faulds
    ridge = lambda i, a: 1 + .075 * max(0, math.sin(a)) ** 10
    s.torso(DMETAL, off=.034, lo=6, hi=9, caps=('flat', 'flat'), mod=ridge, n=20)
    s.torso(METAL, off=.030, lo=5, hi=6, caps=('flat', 'flat'), mod=ridge, n=20)
    s.torso(DMETAL, off=.027, lo=3, hi=5, caps=('flat', 'flat'), mod=ridge, n=20)
    b.torus((0, .004 * k, s.shz + .010 * k), .098 * k, .094 * k, .014 * k, METAL, W('Chest'), seg=16, n=5, tz=.040 * k, tilt=-8)
    pk = lambda i, a: (1, (0, 0, -.020 * k * abs(math.sin(a * 5)) ** 3 * (1 if i == 2 else 0)))
    for i in range(3):
        z = .085 - i * .055
        r = .146 * s.hipw * bf + .034 + i * .013
        ry = .104 * bf + .036 + i * .014
        b.tube([(0, 0, s.tz(z + .055)), (0, 0, s.tz(z + .02)), (0, 0, s.tz(z - .022))], [(r * .93 * k, ry * .93 * k), (r * k, ry * k), (r * 1.06 * k, ry * 1.06 * k)], DMETAL if i % 2 == 0 else METAL, W('Hips'), n=20, caps=('flat', 'flat'), mod=pk)
    # teal-gold tabard front and back
    wsk = s.wskirt(s.hipz * .42, .8)
    for y in (1,):
        fn = lambda u, v, y=y: (u * (.078 + .012 * v) * k, y * (.104 * bf + .066 + .035 * v) * k, s.tz(.10) - (v * .52 - .075 * v * (abs(u) ** 1.5)) * k)
        b.sheet(fn, 7, 8, ACCENT, wsk, thick=.012 * k)
        for e in (-.92, .92):
            b.sheet(lambda u, v, e=e: V(fn(e + u * .07, v)) + V((0, y * .008 * k, 0)), 2, 8, GOLD, wsk, thick=.008 * k)
        for q in range(3):
            c = V(fn(0, .30 + q * .24)) + V((0, y * .010 * k, 0))
            b.torus(c, .024 * k, .030 * k, .0055 * k, GOLD, wsk, seg=10, n=4, rot=Matrix.Rotation(math.radians(90), 3, 'X'))
    for sd, x in SIDES:
        wu = mixw(W('UpperArm.' + sd), W('Chest'), lambda p: .25)
        d = (s.elb[sd] - s.sho[sd])
        a = s.sho[sd] + V((x * .022 * k, 0, .062 * k))
        s.lames(a, s.sho[sd] + d * .78 + V((x * .016 * k, 0, 0)), (.112 * k, .082 * k), 4, DMETAL, wu, flare=1.17, spike=.0, seg=11)
        b.ball(a + V((x * .012 * k, 0, -.012 * k)), (.100 * k, .108 * k, .070 * k), METAL, wu, 12, 7)
        b.poly([a + V((-x * .050 * k, -.055 * k, .02 * k)), a + V((-x * .055 * k, .055 * k, .02 * k)), a + V((-x * .030 * k, .030 * k, .085 * k)), a + V((-x * .028 * k, -.030 * k, .095 * k))], (1, 0, .2), .014 * k, METAL, W('Chest'))
        # flared, spiked gauntlets
        e, w = s.elb[sd], s.wri[sd]
        s.lames(w + (e - w) * .02, e + (w - e) * .02, (.050 * k, .068 * k), 3, DMETAL, W('LowerArm.' + sd), flare=1.20, seg=9)
        for i in range(3):
            q = w.lerp(e, .30 + i * .30)
            b.cone(q + V((x * .040 * k, -.015 * k, 0)), q + V((x * .102 * k, -.045 * k, .062 * k)), .022 * k, METAL, W('LowerArm.' + sd), n=4)
        # leg plates
        s.lames(s.legpt(sd, .06), s.legpt(sd, .46), (.108 * k, .080 * k), 4, DMETAL, W('Thigh.' + sd), flare=1.10, seg=10)
        s.lames(s.legpt(sd, .52), s.legpt(sd, .97), (.080 * k, .060 * k), 4, DMETAL, W('Shin.' + sd), flare=1.10, seg=10)
        kn = s.legpt(sd, .50) + V((0, .046 * k, 0))
        b.ball(kn, (.066 * k, .048 * k, .072 * k), METAL, W('Shin.' + sd), 10, 7); b.cone(kn + V((0, .03 * k, .01 * k)), kn + V((0, .080 * k, .055 * k)), .026 * k, METAL, W('Shin.' + sd), n=5)
    s.foot(DMETAL, None, point=.055, off=.012, toe=1.08)
    # helm
    def visor(d, q):
        x, y, z = q
        if d.z < -.1:
            x *= lerp(1, .74, (-d.z)); y = y * .95 + .012 * h
        if d.y > .35:
            y += .030 * h * (1 - min(1, abs(d.x) * 2.4)) * (1 - abs(d.z) * .5)
        return (x, y, z)
    b.ball(s.hc(0, .004, .008), (.110 * h, .128 * h, .150 * h), DMETAL, wh, 18, 13, visor)
    b.sheet(lambda u, v: s.hc(math.sin(u * 1.1) * .108, .012 + math.cos(u * 1.1) * .150 - .020 * abs(u), .030 + .016 * abs(u) - (v - .5) * .020), 9, 2, GLOW, wh, thick=.006 * h)
    b.sheet(lambda u, v: s.hc(math.sin(u * 1.2) * .114, .010 + math.cos(u * 1.2) * .158 - .020 * abs(u), .080 - .022 * abs(u) - .030 * (1 - abs(u)) ** 2 + (v - .5) * .040), 11, 2, METAL, wh, thick=.014 * h)
    b.sheet(lambda u, v: s.hc(math.sin(u * 1.2) * .108, .010 + math.cos(u * 1.2) * .155 - .020 * abs(u), -.005 + .014 * abs(u) - .020 * (1 - abs(u)) ** 2 + (v - .5) * .024), 11, 2, METAL, wh, thick=.012 * h)
    for i in range(3):
        for x in (-1, 1):
            b.box(s.hc(x * (.018 + i * .022), .144 - i * .014, -.062 + i * .006), (.006 * h, .012 * h, .048 * h), DARK, wh, bevel=.3)
    b.tube([s.hc(0, .125, .070), s.hc(0, .075, .145), s.hc(0, -.02, .168), s.hc(0, -.10, .120)], [(.010 * h, .012 * h), (.012 * h, .016 * h), (.012 * h, .018 * h), (.008 * h, .010 * h)], METAL, wh, n=6)
    for _, x in SIDES:
        for q, (l, up) in enumerate(((.105, .165), (.075, .120), (.05, .075))):
            b.poly([s.hc(x * .108, .045 - q * .030, .030), s.hc(x * .112, .010 - q * .030, .020), s.hc(x * (.135 + q * .006), -.045 - q * .030, .030 + up * .9), s.hc(x * .122, .010 - q * .030, .055 + up * .5)], (x, .1, 0), .010 * h, METAL, wh)
    # pale ponytail plume
    b.torus(s.hc(0, -.045, .158), .030 * h, .030 * h, .012 * h, ACCENT, wh, seg=10, n=5)
    b.tube([s.hc(0, -.040, .150), s.hc(0, -.055, .215), s.hc(0, -.110, .240), s.hc(0, -.175, .180), s.hc(0, -.200, .050), s.hc(0, -.200, -.110), s.hc(0, -.185, -.230)],
           [.024 * h, .042 * h, .050 * h, .048 * h, .042 * h, .030 * h, .006 * h], HAIR, wh, n=9, mod=lambda i, a: 1 + .10 * math.sin(a * 5))
    s.strap(LEATHER, side=1, off=.046, w=.038, buckle=METAL)
    s.cape(ACCENT, bottom=.10, wrap=78, wide=1.2, ragged=.16, depth=1.0, folds=.020, nu=21, top=-.02, inner=CLOTH)
    return s


KNIGHT_PAL = pal(dmetal='#474e5c', metal='#7f8a99', leather='#6b4630', leather2='#25262d', accent='#235b66', cloth='#173c45', gold='#c8a452', hair='#d9d2b8', glow='#8fd9e8', dark='#0f1014')
