"""Every other two-legged creature, assembled from the Biped parts."""
from heroes import *
from beasthead import beast_head


def biped_beast_head(s, tilt=0.0, up=0.0, scale=1.0, **kw):
    h = s.k * s.hs * .27 * scale
    o = s.hc(0, -.040, -.030 + up)
    R = Matrix.Rotation(math.radians(tilt), 3, 'X')
    hc = lambda x, y, z: o + R @ (V((x, y - .1, z + .15)) * h)
    beast_head(s.b, hc, h, **kw)
    sl = kw.get('slot', SKIN)
    f = lambda p: smooth((p.z - s.shz) / (s.hdz - s.shz + .04 * s.k))
    s.b.tube([V((0, -.01 * s.k, s.shz - .05 * s.k)), V((0, .0, (s.shz + s.hdz) / 2)), hc(0, .16, .04)], [.105 * s.k * lerp(1, s.bulk, .6), .088 * s.k * lerp(1, s.bulk, .5), .30 * h], sl, mixw(W('Neck'), W('Head'), f), n=10)
    return hc, h


def hair_cap(s, slot=HAIR, long=0.0, top=.030):
    h = s.k * s.hs
    s.b.ball(s.hc(0, -.014, top), (.100 * h, .114 * h, .112 * h), slot, W('Head'), 14, 9,
             lambda d, q: (q[0], q[1] if d.y < .35 else q[1] * .86, q[2] if d.z > -.35 or d.y < 0 else max(q[2], -.012 * h)))
    if long:
        s.b.sheet(lambda u, v: s.hc(math.sin(u * 1.5) * (.098 + .02 * v), -.020 - math.cos(u * 1.5) * .098 - .03 * v, .04 - v * (long - .05 * abs(u) + .03 * math.sin(u * 15))), 13, 5, slot, W('Head'), thick=.022 * h)


def fur(s, slot, pts, wf, size=.05, down=.06, seed=2):
    """Shaggy tufts at the given points."""
    rng = random.Random(seed)
    k = s.k
    for p, n in pts:
        p, n = V(p), V(n).normalized()
        d = (n * .5 + V((rng.uniform(-.2, .2), rng.uniform(-.2, .2), -1))).normalized()
        s.b.cone(p, p + d * down * k * rng.uniform(.8, 1.3), size * k, slot, wf, n=5)


def ring_pts(s, t, rx, ry, n, y=0.0, x=0.0):
    k = s.k
    out = []
    for i in range(n):
        a = 2 * math.pi * i / n
        out.append(((x + rx * math.cos(a)) * k, (y + ry * math.sin(a)) * k, s.tz(t))) if False else out.append((((x + rx * math.cos(a)) * k, (y + ry * math.sin(a)) * k, s.tz(t)), (math.cos(a), math.sin(a), 0)))
    return out


def pauldron(s, slot=METAL, sides='RL', r=.088, spikes=0):
    k = s.k
    for sd, x in SIDES:
        if sd not in sides:
            continue
        wf = mixw(W('UpperArm.' + sd), W('Chest'), lambda p: .3)
        a = s.sho[sd] + V((x * .02 * k, 0, .050 * k))
        s.lames(a, s.sho[sd].lerp(s.elb[sd], .5) + V((x * .01 * k, 0, 0)), ((r + .014) * k * s.bulk, r * .86 * k * s.bulk), 3, slot, wf, flare=1.12)
        for i in range(spikes):
            q = a + V((x * .02 * k, (i - (spikes - 1) / 2) * .07 * k, -.01 * k))
            s.b.cone(q, q + V((x * .07 * k, 0, .10 * k)), .024 * k, BONE, wf, n=5)


def bandit():
    s = Biped(H=1.76, sh=1.05, bulk=1.05, head=1.02)
    s.torso(CLOTH2); s.legs(CLOTH, off=.016, puff=.012); s.arms(CLOTH2, off=.018, t1=.62, puff=.012); s.arms(SKIN, t0=.55); s.hands(SKIN)
    s.boots(LEATHER2, t0=.68, off=.014)
    s.head(SKIN, jaw=.74, brow_tilt=12); hair_cap(s)
    h, wh, k = s.k * s.hs, W('Head'), s.k
    # face scarf and headband
    s.b.sheet(lambda u, v: s.hc(math.sin(u * 1.7) * (.090 - .012 * v), .012 + math.cos(u * 1.7) * (.106 - .006 * v), -.026 - v * (.092 - .03 * abs(u))), 13, 4, ACCENT, wh, thick=.012 * h)
    s.b.torus(s.hc(0, 0, .052), .098 * h, .112 * h, .010 * h, ACCENT, wh, seg=16, n=5, tz=.018 * h)
    s.torso(LEATHER, off=.018, lo=2, hi=8, caps=('flat', 'flat'))
    s.skirt(LEATHER, hem=.78, flare=.03, off=.022, front_open=.3, power=.6)
    s.belt(LEATHER2); s.strap(LEATHER2, side=1, off=.030); pouch(s, -1, .05)
    s.bracers(LEATHER2); s.cowl(ACCENT, 1.05, .034)
    return s


BANDIT_PAL = pal(skin='#c98f6b', hair='#2c211b', cloth='#4a4234', cloth2='#8c7f66', leather='#5e3f29', leather2='#33241b', accent='#8f2f28')


def captain():
    s = Biped(H=1.84, sh=1.10, bulk=1.10, cape_z=.3)
    k, h, wh = s.k, s.k * s.hs, W('Head')
    s.torso(CLOTH2); s.legs(CLOTH2, off=.010); s.arms(CLOTH, off=.026, t1=.88, cuff=.030); s.hands(SKIN)
    s.boots(LEATHER2, t0=.52, off=.016, cuff=LEATHER)
    s.head(SKIN, jaw=.78, nose=1.3, brow_tilt=8); hair_cap(s, long=.17); s.beard(HAIR, .13, .9)
    s.torso(CLOTH, off=.024, lo=2, hi=9, caps=('flat', 'flat'))
    s.skirt(CLOTH, hem=.42, flare=.085, off=.030, front_open=.42, trim=GOLD, folds=.05)
    for x in (-1, 1):
        s.b.sheet(lambda u, v, x=x: (x * (.040 + .020 * v + u * .018) * k, (.150 - .012 * v) * k * lerp(1, s.bulk, .75), s.tz(.47 - .34 * v)), 3, 6, GOLD, s.wt, thick=.012 * k)
    s.belt(LEATHER, w=.055); s.strap(LEATHER2, side=-1, off=.036, w=.045); pouch(s, -1, .05)
    pauldron(s, GOLD, r=.070)
    # tricorne
    n = 24
    path = [s.hc(0, -.01, .070), s.hc(0, -.01, .080), s.hc(0, -.01, .085)]
    fr = [((1, 0, 0), (0, 1, 0))] * 3
    s.b.tube(path, [(.105 * h, .120 * h), (.20 * h, .20 * h), (.105 * h, .120 * h)], LEATHER2, wh, n=n, frames=fr, caps=('flat', 'flat'),
             mod=lambda i, a: (1, (0, 0, (.075 * h * abs(math.cos(1.5 * (a - math.pi / 2))) ** .8 - .02 * h) if i == 1 else 0)))
    s.b.ball(s.hc(0, -.012, .100), (.104 * h, .118 * h, .062 * h), LEATHER2, wh, 14, 7)
    s.b.sheet(lambda u, v: s.hc(.085 + .03 * v + u * .018 * math.sin(math.pi * min(1, v + .12)), -.03 - v * .20, .14 + .10 * math.sin(v * 2.4)), 3, 8, ACCENT, wh, thick=.008 * h)
    s.cowl(ACCENT, .96, .026)
    return s


CAPTAIN_PAL = pal(skin='#c58a63', hair='#1f1814', cloth='#6d1f26', cloth2='#d8cdb4', leather='#6b4227', leather2='#2a1f1a', accent='#e8e2d0', gold='#cfa23c')


def berserker():
    s = Biped(H=1.90, sh=1.24, bulk=1.34, neck=.8, head=.96, arm=1.03, hunch=6)
    k = s.k
    s.torso(SKIN, muscle=1.0); s.arms(SKIN, muscle=1.8); s.legs(CLOTH, off=.018, puff=.02); s.hands(SKIN, 1.12)
    s.boots(LEATHER2, t0=.66, off=.026, cuff=HAIR)
    s.head(SKIN, jaw=.86, nose=1.4, brow_tilt=16, brow_ridge=.8); hair_cap(s, long=.24); s.beard(HAIR, .17, 1.1, seed=1)
    # fur mantle
    rng = random.Random(1)
    for q in range(3):
        n = 16
        for i in range(n):
            a = 2 * math.pi * (i + q * .5) / n
            r = (.10 + q * .055)
            p = V((r * 1.75 * math.cos(a) * k * s.sh * .92, (r * 1.10 * math.sin(a) - .005) * k, s.shz + (.055 - q * .035) * k))
            s.b.cone(p, p + V((math.cos(a) * .07 * k, math.sin(a) * .06 * k, -.075 * k * rng.uniform(.8, 1.3))), .050 * k, FUR if (i + q) % 3 else HAIR, W('Chest') if abs(math.cos(a)) < .8 else mixw(W('Chest'), W('UpperArm.' + ('R' if math.cos(a) > 0 else 'L')), lambda p: .4), n=5)
    s.skirt(LEATHER, hem=.66, flare=.05, off=.028, ragged=.03, folds=.05, power=.8)
    s.belt(LEATHER2, w=.065, off=.034, buckle=METAL); s.strap(LEATHER2, side=-1, off=.028, w=.05); s.bracers(LEATHER2, trim=METAL)
    for x in (-1, 1):       # war paint
        s.b.sheet(lambda u, v, x=x: s.hc(x * (.030 + .010 * u), .101 - .004 * v, -.012 - v * .045), 2, 3, ACCENT, W('Head'), thick=.006 * s.k)
    return s


FUR = BONE
BERSERKER_PAL = pal(skin='#c78a66', hair='#6e3417', cloth='#4d4033', leather='#5c4029', leather2='#35261b', bone='#8b7a63', accent='#234f86')


def cultist():
    s = Biped(H=1.76, sh=.98, bulk=.98, hunch=6)
    k = s.k
    s.torso(CLOTH, off=.014); s.legs(CLOTH2); s.arms(CLOTH, off=.022, t1=.92, cuff=.040); s.hands(SKIN); s.foot(LEATHER2, DARK)
    s.head(SKIN, jaw=.66, eye=(GLOW, None), brow=None, mouth='line')
    s.skirt(CLOTH, hem=.10, flare=.10, off=.026, folds=.055, trim=GOLD, power=.95)
    s.cowl(ACCENT, 1.22, .050, -.012); s.hood(CLOTH, size=1.06, point=.30, fwd=.024)
    s.b.sheet(lambda u, v: (u * (.055 + .006 * v) * k, (.140 + .050 * v) * k, s.tz(.46) - v * .80 * k), 3, 9, ACCENT, s.wskirt(s.hipz * .15, .9), thick=.012 * k)
    c = V((0, .152 * k, s.tz(.34)))
    s.b.torus(c, .034 * k, .034 * k, .006 * k, GOLD, W('Chest'), seg=12, n=5, rot=Matrix.Rotation(math.radians(90), 3, 'X'))
    s.b.ball(c, (.012 * k, .008 * k, .022 * k), GLOW, W('Chest'), 6, 4)
    s.belt(GOLD, w=.026, off=.034, buckle=None)
    return s


CULTIST_PAL = pal(skin='#b08a78', cloth='#35203f', cloth2='#241a2a', accent='#8c1d2c', gold='#b9923f', glow='#ff5a4a')


def priest():
    s = Biped(H=1.76, sh=1.0, bulk=1.04, belly=.012, cape_z=.2)
    k, h, wh = s.k, s.k * s.hs, W('Head')
    s.torso(CLOTH, off=.012); s.legs(CLOTH); s.arms(CLOTH, off=.022, t1=.94, cuff=.046); s.hands(SKIN); s.foot(LEATHER, DARK)
    s.head(SKIN, jaw=.74); hair_cap(s); s.beard(HAIR, .07, .9)
    s.skirt(CLOTH, hem=.09, flare=.095, off=.024, folds=.05, trim=GOLD, power=.95)
    for x in (-1, 1):   # stole
        s.b.sheet(lambda u, v, x=x: (x * (.058 + u * .026) * k, (.128 + .070 * v ** .7) * k, s.tz(.50) - v * .72 * k), 3, 9, ACCENT, s.wskirt(s.hipz * .2, .9), thick=.012 * k)
        s.b.box((x * .058 * k, .205 * k, s.tz(.50) - .70 * k), (.056 * k, .016 * k, .03 * k), GOLD, s.wskirt(s.hipz * .2, .9), bevel=.2)
    s.belt(GOLD, w=.03, off=.030, buckle=None)
    c = V((0, .150 * k, s.tz(.36)))
    s.b.torus(c, .030 * k, .030 * k, .007 * k, GOLD, W('Chest'), seg=12, n=5, rot=Matrix.Rotation(math.radians(90), 3, 'X'))
    for i in range(8):
        a = i * math.pi / 4
        s.b.cone(c + V((math.cos(a) * .03 * k, 0, math.sin(a) * .03 * k)), c + V((math.cos(a) * .056 * k, 0, math.sin(a) * .056 * k)), .009 * k, GOLD, W('Chest'), n=4)
    s.b.tube([s.hc(0, -.012, .070), s.hc(0, -.010, .15), s.hc(0, -.008, .245)], [(.104 * h, .112 * h), (.100 * h, .070 * h), (.012 * h, .012 * h)], CLOTH, wh, n=12)   # mitre
    s.b.torus(s.hc(0, -.012, .078), .104 * h, .114 * h, .012 * h, GOLD, wh, seg=16, n=5, tz=.018 * h)
    s.cape(ACCENT, bottom=.16, wrap=62, wide=.8, ragged=0, folds=.012)
    return s


PRIEST_PAL = pal(skin='#d3a17f', hair='#7d6b55', cloth='#e6dfcd', accent='#b8862c', gold='#e2b64a', leather='#6b4a30')


def scout():
    s = Biped(H=1.76, sh=1.0, bulk=.98, cape_z=.3)
    s.torso(CLOTH2); s.legs(CLOTH2, off=.006); s.arms(CLOTH, off=.014, t1=.64); s.arms(SKIN, t0=.58); s.hands(SKIN)
    s.boots(LEATHER, t0=.60, off=.012, cuff=LEATHER2); s.head(SKIN, jaw=.68); hair_cap(s)
    s.torso(CLOTH, off=.016, lo=2, hi=9, caps=('flat', 'flat')); s.skirt(CLOTH, hem=.72, flare=.04, off=.022, ragged=.012, power=.65)
    s.belt(LEATHER2); s.strap(LEATHER, side=1, off=.028); s.bracers(LEATHER); pouch(s, 1, .04)
    s.cowl(ACCENT, 1.12, .042); s.hood(ACCENT, point=.16); s.cape(ACCENT, bottom=.42, wrap=74, wide=.9, ragged=.10)
    quiver(s)
    return s


def quiver(s, slot=LEATHER):
    k, wc = s.k, W('Chest')
    a, b = V((.13 * k, -.185 * k, s.tz(.52))), V((-.06 * k, -.195 * k, s.tz(.12)))
    s.b.tube([a, a.lerp(b, .08), b], [.046 * k, .042 * k, .036 * k], slot, wc, n=9, caps=('flat', 'round'))
    d = (a - b).normalized()
    for i in range(5):
        o = V((math.cos(i * 1.26) * .02 * k, math.sin(i * 1.26) * .02 * k, 0))
        s.b.tube([a + o, a + o + d * .10 * k], [.005 * k, .005 * k], WOOD, wc, n=5)
        s.b.box(a + o + d * .085 * k, (.028 * k, .006 * k, .060 * k), ACCENT, wc, bevel=.2)
        s.b.box(a + o + d * .085 * k, (.006 * k, .028 * k, .060 * k), ACCENT, wc, bevel=.2)


SCOUT_PAL = pal(skin='#cc9873', hair='#5b3d25', cloth='#5b6a37', cloth2='#5d5340', leather='#6d472b', leather2='#3a291d', accent='#3a4f2b')


def wanderer():
    """Elven traveller NPC: long hair, pointed ears, travelling cloak."""
    s = Biped(H=1.80, sh=.94, bulk=.90, head=.98, cape_z=.12)
    k = s.k
    s.torso(CLOTH2); s.legs(CLOTH2, off=.006); s.arms(CLOTH2, off=.014, t1=.62); s.arms(CLOTH2, off=.018, t0=.5, t1=.93, cuff=.02); s.hands(SKIN)
    s.boots(LEATHER, t0=.58, off=.012, cuff=GOLD); s.head(SKIN, jaw=.62, ears='elf', nose=.8); hair_cap(s, long=.30)
    s.torso(CLOTH, off=.016, lo=2, hi=9, caps=('flat', 'flat')); s.skirt(CLOTH, hem=.34, flare=.075, off=.022, front_open=.4, trim=GOLD)
    s.belt(LEATHER, buckle=GOLD); s.bracers(LEATHER, trim=GOLD); pouch(s, -1, .05); s.cowl(ACCENT, 1.05, .034)
    s.cape(ACCENT, bottom=.10, wrap=72, wide=1.1, ragged=.02, folds=.022); shoulder_caps(s, LEATHER, .070, trim=GOLD)
    s.b.torus(s.hc(0, .002, .056), .093 * k * s.hs, .108 * k * s.hs, .006 * k, GOLD, W('Head'), seg=16, n=5)
    s.b.ball(s.hc(0, .110, .056), .010 * k, GLOW, W('Head'), 6, 4)
    return s


WANDERER_PAL = pal(skin='#e0b494', hair='#d9c07a', cloth='#2f6a5c', cloth2='#d6cfb6', leather='#6f4c30', accent='#24475a', gold='#d8b45a', glow='#8ff0d8')


def orc():
    s = Biped(H=1.86, sh=1.26, bulk=1.36, neck=.7, head=1.04, arm=1.08, hunch=14, foot=1.1)
    k, h, wh = s.k, s.k * s.hs, W('Head')
    s.torso(SKIN, muscle=1.0); s.arms(SKIN, muscle=1.6); s.legs(CLOTH, off=.016); s.hands(SKIN, 1.2, claws=1, claw_len=.018); s.boots(LEATHER2, t0=.66, off=.020, cuff=FUR)
    s.head(SKIN, jaw=1.02, chin=.026, wide=1.08, nose=0, ears='elf', brow_ridge=1.3, brow_tilt=18, brow=None, mouth='line', eye=(GLOW, DARK))
    s.b.ball(s.hc(0, .104, -.026), (.028 * h, .020 * h, .018 * h), SKIN, wh, 9, 6); s.b.ball(s.hc(0, .072, -.082), (.074 * h, .044 * h, .036 * h), SKIN, wh, 11, 7)
    for x in (-1, 1):
        s.b.cone(s.hc(x * .040, .100, -.080), s.hc(x * .050, .120, -.012), .014 * h, WHITE, wh, n=6)
    # topknot
    s.b.ball(s.hc(0, -.03, .125), (.035 * h, .035 * h, .035 * h), HAIR, wh, 9, 6)
    s.b.tube([s.hc(0, -.04, .14), s.hc(0, -.10, .19), s.hc(0, -.17, .13), s.hc(0, -.19, -.02)], [.022 * h, .034 * h, .030 * h, .004 * h], HAIR, wh, n=7)
    s.skirt(LEATHER, hem=.62, flare=.04, off=.026, ragged=.045, folds=.05, power=.85)
    s.belt(LEATHER2, w=.065, buckle=METAL, off=.032); s.strap(LEATHER2, side=1, off=.030, w=.055, buckle=METAL)
    pauldron(s, METAL, 'L', .094, spikes=3); s.bracers(LEATHER2, trim=METAL)
    return s


ORC_PAL = pal(skin='#66804a', hair='#1b1816', cloth='#4a3b2c', leather='#6a4527', leather2='#33251b', bone='#8d8068', glow='#ffc04a', metal='#7d848a', white='#e9e0c4')


def hobgoblin():
    s = Biped(H=1.82, sh=1.12, bulk=1.10, head=1.0)
    k, h, wh = s.k, s.k * s.hs, W('Head')
    s.torso(CLOTH); s.legs(CLOTH, off=.010); s.arms(CLOTH, off=.012); s.hands(SKIN, 1.05); s.boots(LEATHER2, t0=.6, off=.014)
    s.head(SKIN, jaw=.84, chin=.014, nose=0, ears='elf', brow_ridge=1.0, brow_tilt=16, eye=(GLOW, DARK))
    s.b.ball(s.hc(0, .106, -.022), (.022 * h, .018 * h, .016 * h), ACCENT, wh, 8, 5)
    for x in (-1, 1):
        s.b.cone(s.hc(x * .024, .100, -.072), s.hc(x * .026, .108, -.040), .008 * h, WHITE, wh, n=5)
    ridge = lambda i, a: 1 + .05 * max(0, math.sin(a)) ** 8
    s.torso(METAL, off=.028, lo=4, hi=9, caps=('flat', 'flat'), mod=ridge); s.torso(LEATHER, off=.024, lo=2, hi=4, caps=('flat', 'flat'))
    s.skirt(LEATHER, hem=.60, flare=.05, off=.028, trim=METAL, folds=.06, power=.85); s.belt(LEATHER2, w=.05, off=.040); pauldron(s, METAL)
    s.bracers(METAL, off=.018, trim=LEATHER2)
    for sd, x in SIDES:
        s.lames(s.legpt(sd, .54), s.legpt(sd, .94), (.072 * k, .054 * k), 3, METAL, W('Shin.' + sd), flare=1.08)
    # crested helmet
    s.b.ball(s.hc(0, -.010, .040), (.106 * h, .122 * h, .112 * h), METAL, wh, 14, 9, lambda d, q: (q[0], q[1] if d.y < .4 else q[1] * .92, q[2] if d.z > -.3 or d.y < -.2 else max(q[2], -.016 * h)))
    s.b.tube([s.hc(0, .098, .10), s.hc(0, .05, .195), s.hc(0, -.06, .200), s.hc(0, -.15, .10), s.hc(0, -.16, -.03)], [(.012 * h, .028 * h), (.014 * h, .050 * h), (.014 * h, .055 * h), (.012 * h, .046 * h), (.008 * h, .012 * h)], ACCENT, wh, n=7)
    s.cowl(ACCENT, 1.0, .030)
    return s


HOBGOBLIN_PAL = pal(skin='#b8593a', cloth='#3a3133', leather='#6b2a22', leather2='#33231c', metal='#6f7780', accent='#a3242a', glow='#ffd84a', hair='#1a1414')


def furry(s, slot=SKIN, slot2=SKIN2, density=1.0, seed=3):
    """Shaggy body: tufts over chest, shoulders, forearms and shins."""
    k = s.k
    b = s.bulk
    for j, t in enumerate((.50, .42, .33, .24, .14)):
        rx, ry = (.165, .175, .165, .140, .140)[j] * s.sh * lerp(1, b, .75), (.098, .118, .115, .098, .100)[j] * lerp(1, b, .75) + s.belly * (.4 if t < .3 else .1)
        fur(s, slot if j % 2 else slot2, ring_pts(s, t, rx * .97, ry * .97, int(13 * density)), s.wt, .048, .085, seed + j)
    for sd, x in SIDES:
        for i, t in enumerate((.12, .28, .44, .60, .76, .90)):
            c = s.sho[sd].lerp(s.elb[sd], t * 2) if t < .5 else s.elb[sd].lerp(s.wri[sd], t * 2 - 1)
            r = (.052, .050, .042, .042, .040, .034)[i] * b * k
            for q in range(5):
                a = q * 1.2566 + i
                n = V((math.cos(a), math.sin(a), 0))
                fur(s, slot if q % 2 else slot2, [(c + n * r * .9, n)], s.wa[sd], .030, .065, seed + i * 7 + q)
        for i, t in enumerate((.12, .30, .48, .66, .84)):
            c = s.legpt(sd, t)
            r = (.080, .070, .050, .048, .040)[i] * lerp(1, b, .8) * k
            for q in range(5):
                a = q * 1.2566 + i
                n = V((math.cos(a), math.sin(a), 0))
                fur(s, slot if q % 2 else slot2, [(c + n * r * .9, n)], s.wl[sd], .034, .072, seed + i * 5 + q)


def bugbear():
    s = Biped(H=1.95, sh=1.28, bulk=1.40, neck=.6, head=1.06, arm=1.18, hunch=18, foot=1.2)
    s.torso(SKIN); s.arms(SKIN, muscle=1); s.legs(SKIN); s.hands(SKIN2, 1.3, claws=1, claw_len=.026); s.foot(SKIN2, bare=True, claws=True); furry(s)
    biped_beast_head(s, tilt=-4, scale=1.12, snout=.26, sw=.30, sh=.26, skull=.42, drop=.05, ears='long', ear=1.25, teeth=1.2, eye=.06, brow=1.1)
    s.skirt(LEATHER, hem=.60, flare=.04, off=.040, ragged=.05, folds=.05, power=.85); s.belt(LEATHER2, w=.065, off=.050, buckle=METAL); s.strap(LEATHER2, side=1, off=.050, w=.055); pauldron(s, METAL, 'R', .098, spikes=2)
    return s


BUGBEAR_PAL = pal(skin='#8a5a32', skin2='#a9774a', leather='#5b3b25', leather2='#33241b', metal='#6e757c', glow='#ffd23c', white='#ece2c4', bone='#d8ccaa')


def kobold():
    s = Biped(H=1.62, leg=.80, arm=1.02, head=1.34, sh=.88, bulk=.82, neck=1.0, hunch=18, foot=1.25, tail=.75, belly=.02)
    k = s.k
    s.torso(SKIN); s.b.ball((0, .055 * k, s.tz(.20)), (.085 * k, .070 * k, .20 * k), SKIN2, s.wt, 11, 8)
    s.arms(SKIN); s.legs(SKIN); s.hands(SKIN, 1.15, claws=1); s.foot(SKIN, bare=True, claws=True); tail(s, .062)
    biped_beast_head(s, tilt=-6, scale=1.05, snout=.66, sw=.24, sh=.20, skull=.33, drop=.08, ears=None, horns='small', teeth=.8, eye=.075, brow=.8)
    for i in range(6):
        s.b.cone((0, -.075 * k, s.tz(.50 - i * .08)), (0, -.13 * k, s.tz(.47 - i * .08)), .022 * k, ACCENT, s.wt, n=4)
    s.skirt(LEATHER, hem=.62, flare=.03, off=.020, ragged=.03, folds=.05); s.belt(LEATHER2, buckle=BONE, off=.026); s.strap(LEATHER2, side=1, off=.020, buckle=None); s.bracers(LEATHER2)
    return s


def tail(s, r=.05, slot=SKIN, tip=.18, tuft=False):
    B = s.rig.bones
    P = [B['Tail1'][0]] + [B['Tail%d' % i][1] for i in range(1, 5)]
    ch = Chain(s.rig, ['Tail1', 'Tail2', 'Tail3', 'Tail4'], .06 * s.k)
    s.b.tube(P, [r * s.k * lerp(1, tip, i / 4) for i in range(5)], slot, ch, n=8)
    if tuft:
        for i in range(9):
            t = i / 8
            p = P[0].lerp(P[4], t) if False else P[min(3, int(t * 4))].lerp(P[min(3, int(t * 4)) + 1], t * 4 - min(3, int(t * 4)))
            d = (P[4] - P[0]).normalized()
            for q in range(4):
                a = q * 1.57 + i
                n = V((math.cos(a), 0, math.sin(a)))
                s.b.cone(p + n * r * .6 * s.k, p + n * r * 1.5 * s.k + d * .11 * s.k, r * .8 * s.k, slot, ch, n=4)


KOBOLD_PAL = pal(skin='#a4502f', skin2='#d49a62', leather='#6b4a2c', leather2='#3a291c', accent='#6d2a1c', glow='#ffd83a', bone='#dccfa8', white='#efe6cc')


def ghoul():
    s = Biped(H=1.72, sh=1.0, bulk=.80, arm=1.22, hunch=30, head=1.08, foot=1.15)
    k, h, wh = s.k, s.k * s.hs, W('Head')
    s.torso(SKIN, muscle=.4); s.arms(SKIN, muscle=.7); s.legs(SKIN); s.hands(SKIN, 1.35, claws=1, claw_len=.05); s.foot(SKIN, bare=True, claws=True)
    ribs(s, SKIN2, .100, .086)
    s.head(SKIN, jaw=.70, nose=0, ears='elf', brow=None, brow_ridge=1.2, eye=(GLOW, DARK), eye_size=1.1, mouth=None); maw(s)
    s.b.cone(s.hc(0, .100, .000), s.hc(0, .116, -.030), .014 * h, SKIN2, wh, n=5)
    hair_cap(s, long=.20, top=.020)
    s.skirt(CLOTH, hem=.50, flare=.03, off=.016, ragged=.08, folds=.07, n=26); s.belt(LEATHER2, w=.03, off=.022, buckle=None)
    return s


def ribs(s, slot, rx, ry, n=5):
    k = s.k
    for i in range(n):
        t = .44 - i * .044
        for x in (-1, 1):
            P = []
            for q in range(6):
                a = math.radians(-60 + q * 27)
                P.append((x * rx * s.sh * lerp(1, s.bulk, .75) * 1.32 * math.cos(a) * k, (ry * lerp(1, s.bulk, .75) * 1.26 * math.sin(a) + .008) * k, s.tz(t) - .02 * k * q / 5))
            s.b.tube(P, [.009 * k] * 6, slot, s.wt, n=5, ref=(0, 0, 1))


def maw(s, wide=1.0):
    """Open mouth full of teeth."""
    h, wh = s.k * s.hs, W('Head')
    g = lambda u, v: s.hc(math.sin(u * .9) * .062 * wide, .030 + math.cos(u * .9) * .076, -.050 + .012 * u * u - v * .048 * (1 - .7 * u * u))
    s.b.sheet(g, 9, 4, LEATHER2, wh, thick=.012 * h)
    for i in range(7):
        u = (i - 3) / 3.6
        for v, d in ((0, -.017), (1, .014)):
            p = g(u * (1 if v == 0 else .85), v) + V((0, .006 * h, 0)); s.b.cone(p, p + V((0, .002 * h, d * h)), .007 * h, WHITE, wh, n=4)


GHOUL_PAL = pal(skin='#8f9a86', skin2='#a7ac93', hair='#4d4a44', cloth='#4b4238', leather2='#4a1518', glow='#ff8a3a', bone='#cfc8a8', white='#e6dfc0')


def zombie():
    s = Biped(H=1.74, sh=1.04, bulk=1.02, hunch=16)
    k, h, wh = s.k, s.k * s.hs, W('Head')
    s.torso(SKIN); s.arms(SKIN); s.arms(CLOTH2, off=.018, t1=.40, sides='R', cuff=.012); s.arms(CLOTH2, off=.018, t1=.72, sides='L', cuff=.014); s.legs(CLOTH, off=.016, t1=.82, flare=.012); s.legs(SKIN, t0=.75)
    s.hands(SKIN, 1.08, claws=1, claw_len=.012); s.foot(SKIN, bare=True)
    s.head(SKIN, jaw=.78, nose=.7, brow=None, brow_ridge=.9, eye=(WHITE, None), mouth=None); maw(s, .8)
    hair_cap(s, top=.034)
    s.torso(CLOTH2, off=.014, lo=2, hi=9, caps=('flat', 'flat')); s.skirt(CLOTH2, hem=.80, flare=.02, off=.018, ragged=.07, folds=.05, n=26, power=.5); s.belt(LEATHER2, w=.03, off=.024)
    s.b.ball((.07 * k, .104 * k, s.tz(.30)), (.050 * k, .032 * k, .062 * k), LEATHER, s.wt, 9, 6)     # torn wound with ribs
    for i in range(3):
        s.b.tube([(.028 * k, .138 * k, s.tz(.33 - i * .03)), (.112 * k, .118 * k, s.tz(.335 - i * .03))], [.008 * k, .008 * k], BONE, s.wt, n=5)
    return s


ZOMBIE_PAL = pal(skin='#7f8f6a', hair='#3b352c', cloth='#4c4a52', cloth2='#7a6f5c', leather='#6e1f22', leather2='#3a1a18', white='#e4e2c0', bone='#d6cda8')


def vampire():
    s = Biped(H=1.80, sh=1.0, bulk=.94, cape_z=.08)
    k, h, wh = s.k, s.k * s.hs, W('Head')
    s.torso(CLOTH2); s.legs(CLOTH, off=.008); s.arms(CLOTH, off=.016, t1=.9, cuff=.02); s.arms(CLOTH2, off=.006, t0=.85); s.hands(SKIN, 1.12, claws=1, claw_len=.04); s.foot(LEATHER2, DARK, point=.02)
    s.head(SKIN, jaw=.60, chin=.008, nose=1.2, ears='elf', brow_tilt=20, eye=(GLOW, DARK)); hair_cap(s, long=.22)
    for x in (-1, 1):
        s.b.cone(s.hc(x * .014, .104, -.066), s.hc(x * .014, .104, -.094), .006 * h, WHITE, wh, n=5)
    s.torso(CLOTH, off=.014, lo=2, hi=8, caps=('flat', 'flat')); s.skirt(CLOTH, hem=.42, flare=.05, off=.018, front_open=.5, folds=.04); s.belt(ACCENT, w=.05, buckle=GOLD)
    for i in range(4):
        s.b.ball((0, .132 * k, s.tz(.20 + i * .06)), .010 * k, GOLD, s.wt, 6, 4)
    s.cape(CLOTH, bottom=.05, wrap=88, wide=1.2, ragged=.06, inner=ACCENT)
    # high collar
    s.b.sheet(lambda u, v: (math.sin(u * 2.0) * (.105 + .055 * v) * k, (-.010 - math.cos(u * 2.0) * (.085 + .055 * v)) * k, s.shz + (.0 + v * (.17 - .05 * abs(u))) * k), 13, 4, CLOTH, W('Chest'), thick=.012 * k, inner=ACCENT)
    return s


VAMPIRE_PAL = pal(skin='#cfc6c8', hair='#16141a', cloth='#22202b', cloth2='#d9d3cc', accent='#8d1422', gold='#c7a24a', leather2='#17151a', glow='#ff3b3b')


def wight():
    s = Biped(H=1.82, sh=1.10, bulk=1.0, hunch=8, cape_z=.1)
    k, h, wh = s.k, s.k * s.hs, W('Head')
    s.torso(CLOTH); s.legs(CLOTH, off=.008); s.arms(CLOTH, off=.008, t1=.6); s.arms(SKIN, t0=.5, fat=.86); s.hands(SKIN, 1.1, claws=1, claw_len=.022); s.boots(LEATHER2, t0=.6, off=.012)
    s.head(SKIN, jaw=.64, nose=.5, brow=None, brow_ridge=1.2, eye=(GLOW, None), eye_size=.9, mouth=None); maw(s, .85)
    hair_cap(s, long=.33, top=.026)
    s.torso(DMETAL, off=.030, lo=4, hi=9, caps=('flat', 'flat')); s.torso(LEATHER, off=.024, lo=2, hi=4, caps=('flat', 'flat')); pauldron(s, DMETAL, spikes=2); s.bracers(DMETAL)
    s.skirt(LEATHER, hem=.55, flare=.04, off=.026, ragged=.06, folds=.06); s.belt(LEATHER2, w=.05, off=.036, buckle=GOLD)
    for i in range(9):     # iron crown
        a = i * 2 * math.pi / 9
        s.b.cone(s.hc(math.cos(a) * .098, math.sin(a) * .110 - .004, .058), s.hc(math.cos(a) * .104, math.sin(a) * .116 - .004, .135 + .02 * (i % 2)), .016 * h, GOLD, wh, n=4)
    s.b.torus(s.hc(0, -.004, .056), .098 * h, .110 * h, .008 * h, GOLD, wh, seg=16, n=5, tz=.016 * h)
    s.cape(ACCENT, bottom=.12, wrap=80, ragged=.20, nu=21)
    return s


WIGHT_PAL = pal(skin='#94a5a8', hair='#c9ccc8', cloth='#2f3138', leather='#4b3a30', leather2='#26211f', dmetal='#4c535c', accent='#3c2b45', gold='#8d7a45', glow='#7df0ff')


def spirit(kind='ghost'):
    """Legless spirits: a torn shroud that tapers into a wisp."""
    wr = kind == 'wraith'
    s = Biped(H=1.78, sh=1.06 if wr else .96, bulk=.92, arm=1.15, hunch=14, cape_z=.1)
    k, h, wh = s.k, s.k * s.hs, W('Head')
    s.torso(CLOTH, off=.014); s.arms(CLOTH, off=.026, t1=.86, cuff=.055); s.arms(SKIN, t0=.6, fat=.75); s.hands(SKIN, 1.25, claws=1, claw_len=.05 if kind != 'ghost' else .02)
    wsk = s.wskirt(.05 * k, .3)
    for j, (r, z1, sl) in enumerate(((1.0, .10, CLOTH), (.72, -.02, CLOTH2))):    # trailing shroud
        n = 20
        rng = random.Random(4 + j)
        jag = [rng.uniform(0, 1) for _ in range(n)]
        zt = s.tz(.12)
        lv = 7
        path = [(0, -.16 * k * (i / (lv - 1)) ** 2, lerp(zt, z1 * k, i / (lv - 1))) for i in range(lv)]
        rad = [((.140 + .030 * math.sin(i / (lv - 1) * math.pi) - .055 * (i / (lv - 1)) ** 2) * r * k, (.105 + .035 * math.sin(i / (lv - 1) * math.pi) - .045 * (i / (lv - 1)) ** 2) * r * k) for i in range(lv)]
        s.b.tube(path, rad, sl, wsk, n=n, frames=[((1, 0, 0), (0, -1, 0))] * lv, caps=('flat', 'flat'),
                 mod=lambda i, a, jag=jag, n=n: (1 + .07 * math.sin(a * 6 + i * .4), (0, 0, (.24 * k * jag[int(round(a / (2 * math.pi) * n)) % n] * (1 if int(round(a / (2 * math.pi) * n)) % 2 else .2)) if i == lv - 1 else 0)))
    if wr:
        s.b.ball(s.hc(0, 0, 0), (.085 * h, .09 * h, .12 * h), DARK, wh, 12, 8)
        for x in (-1, 1):
            s.b.ball(s.hc(x * .034, .088, .006), (.017 * h, .010 * h, .009 * h), GLOW, wh, 7, 5)
        s.hood(CLOTH, size=1.18, point=.22, fwd=.02); pauldron(s, DMETAL, spikes=2); s.belt(DMETAL, w=.03, off=.034, buckle=None)
        s.cape(CLOTH2, bottom=.10, wrap=100, wide=1.4, ragged=.28, nu=23)
    else:
        s.head(SKIN, jaw=.64, nose=0 if kind == 'specter' else .8, brow=None, brow_ridge=.8, eye=(GLOW, None), eye_size=1.3, mouth=None)
        s.b.ball(s.hc(0, .094, -.072), (.022 * h, .014 * h, .034 * h), DARK, wh, 8, 6)
        s.b.sheet(lambda u, v: s.hc(math.sin(u * 1.6) * (.100 + .06 * v), -.010 - math.cos(u * 1.6) * .106 - .16 * v ** 1.4, .10 - v * (.34 + .06 * math.sin(u * 17))), 15, 7, HAIR, wh, thick=.012 * h)
        if kind == 'specter':
            s.hood(CLOTH2, size=1.10, point=.14, fwd=-.01)
        s.cape(CLOTH2, bottom=.18, wrap=86, wide=1.1, ragged=.30, nu=21)
    return s


GHOST_PAL = pal(skin='#bfe0ea', hair='#d8f0f4', cloth='#8fb9cc', cloth2='#6d9ab4', glow='#eaffff', dark='#2a4a5a', bone='#d8f0f4')
SPECTER_PAL = pal(skin='#9fd0b0', hair='#b8e6c4', cloth='#4d7a68', cloth2='#355a50', glow='#c8ffd0', dark='#14302a', bone='#cfeeda')
WRAITH_PAL = pal(skin='#5b5b6e', cloth='#23232f', cloth2='#17171f', dmetal='#3a3d4a', glow='#ff4d3a', dark='#08080c', bone='#8a8a9c')


def were(kind):
    big = kind == 'wereboar'
    s = Biped(H=1.90 if kind != 'wererat' else 1.70, sh=1.26 if big else 1.14 if kind == 'werewolf' else .98, bulk=1.34 if big else 1.12 if kind == 'werewolf' else .90,
              neck=.8, head=1.05, arm=1.14, hunch=22, foot=1.2, tail=.0 if False else (.35 if big else .75), belly=.03 if big else 0)
    s.torso(SKIN); s.arms(SKIN, muscle=1); s.legs(SKIN); s.hands(SKIN2, 1.25, claws=1, claw_len=.045); s.foot(SKIN2, bare=True, claws=True)
    furry(s, density=.9 if kind != 'wererat' else .8)
    if kind == 'werewolf':
        tail(s, .055, tuft=True)
        biped_beast_head(s, tilt=-6, scale=1.22, snout=.62, sw=.24, sh=.22, skull=.36, drop=.10, ears='dog', ear=1.1, teeth=1.4, brow=.9)
        for i in range(7):
            s.b.cone(s.hc(0, -.06 - i * .008, .12 - i * .035), s.hc(0, -.16, .13 - i * .045), .035 * s.k, SKIN2, W('Head'), n=5)
    elif big:
        tail(s, .022)
        biped_beast_head(s, tilt=-6, scale=1.25, snout=.56, sw=.27, sh=.25, skull=.40, drop=.12, ears='dog', ear=.8, teeth=.5, tusks=1.4, brow=1.0)
        for i in range(8):
            s.b.cone(s.hc(0, -.02 - i * .012, .14 - i * .03), s.hc(0, -.12 - i * .01, .19 - i * .045), .030 * s.k, HAIR, W('Head') if i < 5 else W('Neck'), n=4)
    else:
        tail(s, .030, SKIN2, tip=.2)
        biped_beast_head(s, tilt=-4, scale=1.12, snout=.66, sw=.19, sh=.18, skull=.33, drop=.10, ears='round', ear=1.6, teeth=.8, brow=.6, eye=.06)
    s.skirt(CLOTH, hem=.56, flare=.03, off=.030, ragged=.08, folds=.06, n=26); s.belt(LEATHER2, off=.038, w=.04)
    if kind == 'wererat':
        s.strap(LEATHER2, side=1, off=.034)
    return s


WEREWOLF_PAL = pal(skin='#5a5450', skin2='#7a726a', cloth='#4a3a5a', leather2='#33241b', glow='#ffcf3a', white='#efe8d0', bone='#d8d0b8', dark='#17130f')
WEREBOAR_PAL = pal(skin='#5e4433', skin2='#86664c', hair='#2e221b', cloth='#5d4a2c', leather2='#33241b', glow='#ff9a3a', white='#efe6c8', bone='#cfc3a0')
WERERAT_PAL = pal(skin='#6d6258', skin2='#b98d80', cloth='#4c5238', leather2='#3a2a1f', glow='#ff5a4a', white='#eee6cc', bone='#d8cdb0')


def giant(kind):
    P = dict(ogre=dict(H=1.90, sh=1.30, bulk=1.55, belly=.10, head=.88, neck=.5, arm=1.10, leg=.86, hunch=14, foot=1.2),
             hill_giant=dict(H=1.90, sh=1.26, bulk=1.42, belly=.08, head=.84, neck=.6, arm=1.06, leg=.94, hunch=8, foot=1.15),
             troll=dict(H=1.95, sh=1.16, bulk=1.12, belly=.02, head=.92, neck=1.0, arm=1.38, leg=.98, hunch=32, foot=1.3),
             ettin=dict(H=1.88, sh=1.46, bulk=1.48, belly=.05, head=.86, neck=.7, arm=1.06, leg=.90, hunch=8, foot=1.15),
             golem=dict(H=1.90, sh=1.36, bulk=1.46, belly=.02, head=.92, neck=.5, arm=1.12, leg=.92, hunch=8, foot=1.2))[kind]
    s = Biped(**P)
    k, h, wh = s.k, s.k * s.hs, W('Head')
    s.torso(SKIN, muscle=.9 if kind != 'troll' else .4); s.arms(SKIN, muscle=1.4)
    claws = kind == 'troll'
    s.hands(SKIN, 1.25 if not claws else 1.5, claws=int(claws), claw_len=.05)
    if kind == 'golem':
        s.legs(CLOTH, off=.012); s.boots(LEATHER2, t0=.70, off=.02)
        s.head(SKIN, jaw=1.0, chin=.01, wide=1.02, nose=.9, brow_ridge=1.6, brow=HAIR, brow_tilt=6, eye=(GLOW, DARK), long=1.06); hair_cap(s, top=.045)
        for x in (-1, 1):       # neck bolts
            s.b.tube([(x * .05 * k, 0, s.shz + .05 * k), (x * .115 * k, 0, s.shz + .055 * k)], [.014 * k, .014 * k], METAL, W('Neck'), n=6); s.b.ball((x * .12 * k, 0, s.shz + .055 * k), .024 * k, METAL, W('Neck'), 6, 4)

        def stitch(a, b_, n, wf):
            a, b_ = V(a), V(b_)
            s.b.tube([a, b_], [.006 * k, .006 * k], DARK, wf, n=4)
            d = (b_ - a).normalized().cross(V((0, 1, 0))).normalized() * .022 * k
            for i in range(n):
                p = a.lerp(b_, (i + .5) / n)
                s.b.tube([p - d, p + d], [.005 * k, .005 * k], DARK, wf, n=4)
        y = .158 * k
        stitch((-.10 * k, y, s.tz(.46)), (.05 * k, y + .012 * k, s.tz(.18)), 8, s.wt); stitch((.12 * k, y - .012 * k, s.tz(.40)), (.02 * k, y + .012 * k, s.tz(.29)), 5, s.wt)
        s.b.tube([s.hc(-.05, .098, .062), s.hc(-.01, .112, .035)], [.005 * h, .005 * h], DARK, wh, n=4)
        s.b.sheet(lambda u, v: ((-.09 + u * .05) * k, (.150 + .004) * k, s.tz(.30 - .09 * v)), 4, 3, SKIN2, s.wt, thick=.018 * k)
        s.skirt(CLOTH, hem=.68, flare=.02, off=.024, ragged=.05, folds=.05, power=.8); s.belt(LEATHER2, w=.06, off=.03)
        s.arms(SKIN2, off=.004, t0=.62, t1=.80, sides='R'); s.bracers(METAL, .82, .96, .016)
        return s
    s.legs(SKIN); s.foot(SKIN, bare=True, claws=claws)
    if kind in ('ogre', 'hill_giant'):
        s.head(SKIN, jaw=1.10, chin=.030, wide=1.10, nose=2.0, brow_ridge=1.6, brow=HAIR, brow_tilt=12, ears='human', mouth='line', eye_size=.9)
        s.b.ball(s.hc(0, .066, -.090), (.080 * h, .050 * h, .036 * h), SKIN, wh, 11, 7)
        for x in (-1, 1):
            s.b.cone(s.hc(x * .040, .104, -.078), s.hc(x * .045, .118, -.028), .013 * h, WHITE, wh, n=6)
        if kind == 'hill_giant':
            hair_cap(s, long=.20); s.beard(HAIR, .20, 1.15, seed=5)
        else:
            s.b.ball(s.hc(0, -.02, .125), (.022 * h, .022 * h, .03 * h), HAIR, wh, 7, 5); s.b.cone(s.hc(0, -.03, .14), s.hc(0, -.14, .17), .03 * h, HAIR, wh, n=6)
    elif kind == 'troll':
        s.head(SKIN, jaw=.86, chin=.030, wide=.98, nose=0, brow_ridge=1.6, brow=None, ears='elf', eye=(GLOW, DARK), mouth=None, long=1.05); maw(s, 1.05)
        s.b.tube([s.hc(0, .088, .02), s.hc(0, .135, -.01), s.hc(0, .185, -.055), s.hc(0, .190, -.090)], [.012 * h, .022 * h, .026 * h, .010 * h], SKIN, wh, n=8)
        for i in range(9):
            t = i / 8
            s.b.cone(s.hc(0, .03 - t * .14, .13 - t * t * .16), s.hc(.01 * (-1) ** i, -.02 - t * .20, .25 - t * .26), .030 * h, HAIR, wh, n=5)
        for i in range(8):
            s.b.ball(((-1) ** i * .05 * k, -.115 * k, s.tz(.46 - i * .045)), (.020 * k, .014 * k, .018 * k), SKIN2, s.wt, 6, 4)
    if kind == 'ettin':     # two heads side by side
        base = s.hc
        for q, x0 in enumerate((-.115, .115)):
            R = Matrix.Rotation(math.radians(12 if x0 > 0 else -12), 3, 'Y')
            o0 = base()
            s.hc = lambda x=0., y=0., z=0., x0=x0, R=R: o0 + V((x0 * k, .01 * k, -.005 * k)) + R @ (V((x, y, z)) * h)
            s.head(SKIN, jaw=1.0, chin=.020, wide=1.04, nose=1.7, brow_ridge=1.4, brow=HAIR, brow_tilt=14, eye=(GLOW, DARK) if q else (WHITE, DARK))
            for x in (-1, 1):
                s.b.cone(s.hc(x * .034, .102, -.078), s.hc(x * .038, .114, -.034), .011 * h, WHITE, wh, n=5)
            if q:
                hair_cap(s, long=.16)
            else:
                s.beard(HAIR, .12, 1.0, seed=3); s.b.cone(s.hc(0, -.02, .11), s.hc(0, -.10, .20), .05 * h, HAIR, wh, n=6)
            s.b.tube([V((x0 * .5 * k, 0, s.shz - .03 * k)), V((x0 * k, .005 * k, s.hdz + .06 * k))], [.075 * k, .062 * k], SKIN, W('Neck'), n=9)
        s.hc = base
    s.skirt(FUR if kind != 'troll' else LEATHER, hem=.58, flare=.03, off=.022, ragged=.06, folds=.06, n=26, power=.9)
    s.belt(LEATHER2, off=.028, w=.055, buckle=BONE)
    if kind != 'troll':
        s.strap(LEATHER, side=-1, off=.024, w=.075, buckle=METAL)
        s.bracers(LEATHER2, trim=METAL, spikes=2 if kind == 'ettin' else 0)
    if kind == 'ettin':
        pauldron(s, LEATHER, 'RL', .10, spikes=2)
    return s


OGRE_PAL = pal(skin='#b39a62', skin2='#c8b27e', hair='#3a2a1c', leather='#6a472c', leather2='#3b2a1d', bone='#8a7355', white='#e9dfc0', metal='#7b7f84')
HILL_PAL = pal(skin='#c99a78', skin2='#dab294', hair='#7a3f1e', leather='#6e4b2e', leather2='#3d2b1e', bone='#a08a68', white='#e9dfc0', metal='#84888c')
TROLL_PAL = pal(skin='#5e7a5c', skin2='#7d946c', hair='#27352c', leather='#5a4630', leather2='#401a1a', glow='#ffd23c', white='#e8e0be', bone='#cfc5a0')
ETTIN_PAL = pal(skin='#b07f66', skin2='#c89a80', hair='#3a261a', leather='#5d4028', leather2='#33241a', bone='#97805f', glow='#ffd23c', metal='#767b82')
GOLEM_PAL = pal(skin='#8fa08a', skin2='#b39c86', hair='#1d1a19', cloth='#4a4038', leather2='#2f2621', metal='#8a929a', glow='#e8ff7a', dark='#1c1614')


def harpy():
    s = Biped(H=1.72, sh=.94, bulk=.88, hip=1.05, head=1.02, arm=1.0, hunch=10, foot=1.35, wings=True, tail=.42)
    k, h, wh = s.k, s.k * s.hs, W('Head')
    s.torso(SKIN); s.arms(SKIN); s.hands(SKIN, 1.15, claws=1, claw_len=.04); s.legs(SKIN2, t1=.56, off=.022); s.legs(GOLD, t0=.52, fat=.75); s.foot(GOLD, bare=True, claws=True)
    s.head(SKIN, jaw=.62, nose=1.3, ears='elf', brow_tilt=20, eye=(GLOW, DARK)); hair_cap(s, long=.34)
    for t, r in ((.44, .12), (.38, .13), (.31, .12)):
        fur(s, SKIN2, ring_pts(s, t, r * 1.18, r * .90, 13), s.wt, .040, .075)
    for t in (.10, .02):
        fur(s, SKIN2, ring_pts(s, t, .150, .115, 14), s.wt, .045, .09)
    feather_wings(s)
    for i in range(5):
        a = math.radians((i - 2) * 16)
        p = s.rig.bones['Tail1'][0]
        d = V((math.sin(a), -math.cos(a), -.55)).normalized()
        s.b.tube([p, p + d * .20 * k, p + d * .40 * k], [(.022 * k, .010 * k), (.040 * k, .008 * k), (.008 * k, .004 * k)], SKIN2 if i % 2 else HAIR, W('Tail1'), n=6)
    return s


def feather_wings(s, slot=SKIN2, slot2=HAIR, size=1.0, b=None, bones=None):
    """Two rows of feathers along Wing1/Wing2."""
    k = s.k * size
    B = bones or s.rig.bones
    bb = b or s.b
    for n, x in SIDES:
        a0, a1 = B['Wing1.' + n][:2]
        a2 = B['Wing2.' + n][1]
        ch = Chain(s.rig, ['Wing1.' + n, 'Wing2.' + n], .05 * k)
        bb.tube([a0, a1, a2], [.034 * k, .028 * k, .012 * k], slot, ch, n=7)
        for row, (ln, wd, sl, m) in enumerate(((.46, .060, slot2, 11), (.26, .062, slot, 10))):
            for i in range(m):
                t = (i + .6) / m
                p = a0.lerp(a1, t * 2) if t < .5 else a1.lerp(a2, t * 2 - 1)
                fan = lerp(-.2, 1.25, t ** 1.5)
                d = V((x * fan, -1.0, -.18)).normalized()
                L = ln * k * lerp(.75, 1.15, math.sin(t * math.pi * .7))
                wf = W('Wing1.' + n) if t < .47 else W('Wing2.' + n)
                o = V((0, 0, .010 * k * (1 if row else -.2) + .002 * k * (i % 2)))
                bb.tube([p + o, p + o + d * L * .55, p + o + d * L * .9, p + o + d * L], [(wd * .6 * k, .008 * k), (wd * k, .007 * k), (wd * .7 * k, .006 * k), (wd * .2 * k, .004 * k)], sl, wf, n=4, ref=(d.y, -d.x, 0))


HARPY_PAL = pal(skin='#c9a58c', skin2='#8b6a4c', hair='#4a3526', gold='#c79a3e', glow='#ffd23c', bone='#3a3028')


def mound(kind='mound'):
    """Heaped plant creature; recoloured as elementals too."""
    s = Biped(H=1.86, sh=1.30, bulk=1.56, belly=.06, head=.9, neck=.3, arm=1.16, leg=.78, hunch=16, foot=1.4)
    k, h = s.k, s.k * s.hs
    s.torso(SKIN); s.arms(SKIN, fat=1.15); s.legs(SKIN, fat=1.15); s.hands(SKIN2, 1.5); s.foot(SKIN2, off=.02)
    s.b.ball(s.hc(0, .0, -.02), (.12 * h, .12 * h, .12 * h), SKIN, W('Head'), 11, 8)
    for x in (-1, 1):
        s.b.ball(s.hc(x * .045, .106, .008), (.022 * h, .014 * h, .017 * h), GLOW, W('Head'), 8, 6)
    s.b.ball(s.hc(0, .098, -.075), (.055 * h, .024 * h, .022 * h), DARK, W('Head'), 9, 6)
    rng = random.Random(9)

    def leaf(p, n, wf, L=.13, sl=None):
        n = V(n).normalized()
        d = (n * .8 + V((rng.uniform(-.5, .5), rng.uniform(-.5, .5), -.75))).normalized()
        side = d.cross(n)
        side = side.normalized() if side.length > .1 else V((1, 0, 0))
        L = L * k * rng.uniform(.7, 1.3)
        s.b.tube([p, p + d * L * .5 + n * .02 * k, p + d * L], [(.018 * k, .012 * k), (.050 * k, .012 * k), (.005 * k, .004 * k)], sl or rng.choice((SKIN, SKIN2, SKIN2, ACCENT)), wf, n=5, ref=side)
    for t in (.54, .47, .40, .32, .24, .16, .08):
        rx, ry = .185 * s.sh if t > .3 else .185, .150 + (.05 if t < .3 else 0)
        for p, n in ring_pts(s, t, rx, ry, 15, y=.01):
            leaf(V(p), n, s.wt)
    for sd, _ in SIDES:
        for t in (.05, .2, .35, .5, .65, .8, .92):
            c = s.sho[sd].lerp(s.elb[sd], t * 2) if t < .5 else s.elb[sd].lerp(s.wri[sd], t * 2 - 1)
            for q in range(6):
                a = q * 1.05 + t * 9
                n = V((math.cos(a), math.sin(a), 0)); leaf(c + n * .062 * k, n, s.wa[sd], .11)
        for t in (.15, .4, .65, .88):
            c = s.legpt(sd, t)
            for q in range(6):
                a = q * 1.05 + t * 9
                n = V((math.cos(a), math.sin(a), 0)); leaf(c + n * .085 * k, n, s.wl[sd], .11)
    for i in range(14):
        a = i * .449
        n = V((math.cos(a), math.sin(a) - .2, .5)); leaf(s.hc(math.cos(a) * .10, math.sin(a) * .10 - .02, .06), n, W('Head'), .13)
    return s


MOUND_PAL = pal(skin='#3f5a2c', skin2='#5d7a38', accent='#7a6a34', glow='#ffd84a', dark='#141a0e')


def djinni():
    s = Biped(H=1.90, sh=1.22, bulk=1.20, head=.98, arm=1.04, cape_z=.3)
    k, h, wh = s.k, s.k * s.hs, W('Head')
    s.torso(SKIN, muscle=1.0); s.arms(SKIN, muscle=1.5); s.hands(SKIN, 1.1); s.bracers(GOLD, .64, .95, .014)
    s.head(SKIN, jaw=.74, ears='elf', brow_tilt=12, nose=1.1, eye=(GLOW, None)); s.beard(HAIR, .13, .75)
    s.b.ball(s.hc(0, -.03, .14), (.04 * h, .04 * h, .04 * h), GOLD, wh, 9, 6); s.b.tube([s.hc(0, -.04, .16), s.hc(0, -.12, .22), s.hc(0, -.20, .10), s.hc(0, -.20, -.10)], [.026 * h, .040 * h, .032 * h, .004 * h], HAIR, wh, n=7)
    z = s.tz(.12)
    P = [(.02 * math.sin(i * 1.1) * 3 * k * (i / 7), -.10 * k * math.sin(i * .8) * (i / 7), lerp(z, .02 * k, i / 7)) for i in range(8)]
    s.b.tube(P, [.150 * k, .180 * k, .175 * k, .150 * k, .120 * k, .085 * k, .050 * k, .008 * k], CLOTH2, s.wskirt(.1 * k, .3), n=14, mod=lambda i, a: 1 + .10 * math.sin(a * 4 + i * 1.3))
    s.belt(ACCENT, w=.085, off=.034, buckle=GOLD); s.b.torus((0, .01 * k, s.shz - .01 * k), .125 * k, .105 * k, .016 * k, GOLD, W('Chest'), seg=16, n=6, tilt=-14)
    for sd, x in SIDES:
        s.b.torus(s.sho[sd].lerp(s.elb[sd], .55), .070 * k, .070 * k, .012 * k, GOLD, W('UpperArm.' + sd), seg=12, n=5)
    return s


DJINNI_PAL = pal(skin='#4f8fc4', hair='#1b2438', cloth2='#a8d4ee', accent='#8e2f5a', gold='#e2b64a', glow='#f4ffff')


def ape():
    s = Biped(H=1.85, sh=1.44, bulk=1.62, belly=.05, head=1.0, neck=.4, arm=1.36, leg=.74, hunch=34, foot=1.35)
    s.torso(SKIN); s.arms(SKIN, muscle=1.4); s.legs(SKIN); s.hands(SKIN2, 1.4); s.foot(SKIN2, bare=True); furry(s, slot2=SKIN, density=1.2)
    k = s.k
    s.b.ball((0, .150 * k, s.tz(.38)), (.150 * k, .055 * k, .095 * k), SKIN2, s.wt, 12, 7)
    biped_beast_head(s, tilt=-8, scale=1.25, snout=.20, sw=.29, sh=.26, skull=.40, drop=.08, ears='round', ear=.7, teeth=1.0, brow=1.6, eye=.045, slot2=SKIN2)
    return s


APE_PAL = pal(skin='#3a3532', skin2='#6f625a', glow='#c98a3a', white='#e9e0c8')
