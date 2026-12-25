"""Four-legged, many-legged, winged and legless creatures."""
from folk import *

FEET = ('FR', 'FL', 'BR', 'BL')


class Quad:
    def __init__(s, hz=.62, cz=.66, L=.74, hw=.12, cw=.13, neck=(.20, .22), hs=.20, foot=.10, legr=.05, tail=.5, droop=-.35, wings=0.0, fk=1.0, bk=1.0, seed=1):
        s.k, s.hz, s.cz, s.L, s.hw, s.cw, s.hs, s.ft, s.lr = 1.0, hz, cz, L, hw, cw, hs, foot, legr
        r = s.rig = Rig()
        r.add('Root', (0, 0, 0), (0, 0, .15))
        a, b = V((0, -L / 2, hz)), V((0, L / 2, cz))
        s.pts = [a, a.lerp(b, 1 / 3), a.lerp(b, 2 / 3), b]
        r.add('Hips', s.pts[0], s.pts[1], 'Root', (0, 0, 1)); r.add('Spine', s.pts[1], s.pts[2], 'Hips', (0, 0, 1)); r.add('Chest', s.pts[2], s.pts[3], 'Spine', (0, 0, 1))
        s.nb = b + V((0, .02, .03)); s.hb = s.nb + V((0, neck[0], neck[1]))
        r.add('Neck', s.nb, s.hb, 'Chest', (0, 0, 1)); r.add('Head', s.hb, s.hb + V((0, hs, 0)), 'Neck', (0, 0, 1))
        r.add('Jaw', s.hb + V((0, hs * .35, -hs * .08)), s.hb + V((0, hs * 1.0, -hs * .22)), 'Head', (0, 0, 1))
        s.legs_ = {}
        for f in FEET:
            x = 1 if f[1] == 'R' else -1
            if f[0] == 'F':
                j = V((x * cw, L / 2 - .02, cz - .04)); h = j.z
                kn = V((x * cw * 1.02, L / 2 - .02 - .10 * h * fk, h * .56)); an = V((x * cw, L / 2 + .02, h * .17 + .02)); to = V((x * cw, L / 2 + .02 + foot, .015)); pr = 'Chest'
            else:
                j = V((x * hw, -L / 2 + .02, hz - .03)); h = j.z
                kn = V((x * hw * 1.05, -L / 2 + .02 + .16 * h * bk, h * .56)); an = V((x * hw, -L / 2 - .15 * h * bk, h * .27)); to = V((x * hw, -L / 2 - .02 + foot * .6, .015)); pr = 'Hips'
            r.add('U' + f, j, kn, pr); r.add('L' + f, kn, an, 'U' + f); r.add('F' + f, an, to, 'L' + f, (0, 0, 1))
            s.legs_[f] = (j, kn, an, to)
        s.tail = tail
        p, d = a + V((0, -.04, .02)), V((0, -1, droop)).normalized()
        for i in range(4):
            q = p + d * tail / 4
            r.add('Tail%d' % (i + 1), p, q, 'Hips' if i == 0 else 'Tail%d' % i, (0, 0, 1)); p = q; d = (d + V((0, 0, .12))).normalized()
        s.wings = wings
        if wings:
            for n, x in SIDES:
                a0 = V((x * cw * .7, L / 2 - .10, cz + .10)); a1 = a0 + V((x * .34, -.02, .16)) * wings; a2 = a1 + V((x * .50, -.08, -.08)) * wings
                r.add('Wing1.' + n, a0, a1, 'Chest', (0, 1, 0)); r.add('Wing2.' + n, a1, a2, 'Wing1.' + n, (0, 1, 0))
        s.b = Builder(seed)
        s.wt = Chain(r, ['Hips', 'Spine', 'Chest', 'Neck', 'Head'], .10)
        s.ch = {f: Chain(r, ['U' + f, 'L' + f, 'F' + f], .045) for f in FEET}
        s.wtail = Chain(r, ['Tail1', 'Tail2', 'Tail3', 'Tail4'], .05)

    def body(s, slot=SKIN, r=((.10, .11), (.13, .15), (.12, .14), (.14, .17), (.12, .15)), belly=None, neck=(.10, .075), sag=.0, lump=0.0):
        """Radii (x, z) at rump, hips, waist, chest, brisket."""
        a, b = s.pts[0], s.pts[3]
        ys = (-.10, .06, .48, .88, 1.06)
        P = [a + (b - a) * t + V((0, 0, -sag * math.sin(math.pi * max(0, min(1, t))) - (.02 if i in (0,) else 0))) for i, t in enumerate(ys)]
        s.b.tube(P, [(x, z) for x, z in r], slot, s.wt, n=14, ref=(1, 0, 0), p=2.2)
        s.b.tube([s.nb + V((0, -.10, -.03)), s.nb.lerp(s.hb, .35), s.hb + V((0, .02, 0))], [(neck[0] * 1.15, neck[0] * 1.35), (neck[0], neck[0] * 1.15), (neck[1], neck[1] * 1.05)], slot, s.wt, n=11, ref=(1, 0, 0))
        if belly is not None:
            s.b.tube([p + V((0, 0, -r[i + 1][1] * .28)) for i, p in enumerate(P[1:4])], [(x * .86, z * .80) for x, z in r[1:4]], belly, s.wt, n=12, ref=(1, 0, 0))

    def legs(s, slot=SKIN, foot=None, r=1.0, thigh=1.0, claws=True, hoof=None, pad=1.0, shoulder=1.0):
        for f in FEET:
            j, kn, an, to = s.legs_[f]
            x = 1 if f[1] == 'R' else -1
            R, wf = s.lr * r, s.ch[f]
            up = 1.75 * (thigh if f[0] == 'B' else shoulder)
            mid = j.lerp(kn, .45)
            pw = mixw(wf, W('Hips' if f[0] == 'B' else 'Chest'), lambda p: smooth((p.z - j.z + .08) / .12) * .7)
            s.b.tube([j + V((-x * .02, 0, .05)), mid, kn, kn.lerp(an, .45), an], [(R * up * .72, R * up * 1.15), (R * up * .74, R * up), (R * .98, R * 1.12), (R * .82, R * .90), (R * .66, R * .72)], slot, pw, n=9, ref=(1, 0, 0))
            s.b.tube([an, an.lerp(to, .7) + V((0, 0, .02))], [R * .70, R * .74], foot or slot, W('F' + f), n=8)
            q = W('F' + f)
            if hoof is not None:
                s.b.tube([V((to.x, an.lerp(to, .55).y, .085)), V((to.x, to.y - .02, .05)), V((to.x, to.y, .0))], [R * .85, R * 1.05, R * 1.25], hoof, q, n=9, caps=('flat', 'flat'))
            else:
                s.b.ball((to.x, to.y - s.ft * .25, R * .55 * pad), (R * 1.15 * pad, s.ft * .62, R * .60 * pad), foot or slot, q, 10, 6)
                for i in range(3):
                    c = V((to.x + (i - 1) * R * .62 * pad, to.y + s.ft * .22 - abs(i - 1) * .012, R * .42 * pad))
                    s.b.ball(c, (R * .38 * pad, R * .55 * pad, R * .42 * pad), foot or slot, q, 7, 5)
                    if claws:
                        s.b.cone(c + V((0, R * .4, .0)), c + V((0, R * 1.0 + .018, -R * .30)), R * .20, BONE, q, n=5)

    def headspace(s, tilt):
        R = Matrix.Rotation(math.radians(tilt), 3, 'X')
        s.hc = lambda x, y, z: s.hb + R @ (V((x, y - .12, z + .04)) * s.hs)

    def head(s, tilt=-8, **kw):
        s.headspace(tilt)
        beast_head(s.b, s.hc, s.hs, **kw)

    def tailtube(s, r0=.03, r1=.01, slot=SKIN, tuft=None, bushy=0.0):
        B = s.rig.bones
        P = [B['Tail1'][0] + V((0, .06, 0))] + [B['Tail%d' % i][1] for i in range(1, 5)]
        R = [lerp(r0, r1, i / 4) + bushy * math.sin(math.pi * min(1, i / 4 + .08)) for i in range(5)]
        s.b.tube(P, R, slot, s.wtail, n=8)
        if tuft is not None:
            d = (P[4] - P[3]).normalized()
            s.b.tube([P[4] - d * .04, P[4] + d * .02, P[4] + d * .12], [r1, r1 * 3.2, .004], tuft, W('Tail4'), n=7)

    def ruff(s, slot, r=.16, n=13, size=.05, L=.13, rows=2, base=None):
        c0 = base or s.nb
        d = (s.hb - s.nb).normalized()
        up = V((1, 0, 0)).cross(d)
        for q in range(rows):
            c = c0 + d * (.02 + q * .07)
            for i in range(n):
                a = 2 * math.pi * (i + q * .5) / n
                o = V((1, 0, 0)) * math.cos(a) * r * .72 * (1 - q * .12) + up * math.sin(a) * r * (1 - q * .12)
                s.b.cone(c + o, c + o * 1.32 - d * L, size, slot, s.wt, n=5)

    def mane(s, slot, n=9, h=.10, w=.03, start=.0, end=1.0, body=False):
        """Row of tufts along the back of the neck, or the whole spine."""
        for i in range(n):
            t = i / (n - 1)
            if body:
                y = lerp(s.L * .5, -s.L * .5, t); p = V((0, y, lerp(s.cz, s.hz, t) + start))
                s.b.cone(p, p + V((0, -h * .8, h * (1 - .5 * t))), w, slot, s.wt, n=4)
            else:
                p = s.nb.lerp(s.hb, lerp(start, end, t)) + V((0, -.075, .075))
                s.b.cone(p, p + V((0, -h, h * .35)), w, slot, s.wt, n=4)

    # -------------------------------------------------------- pose + clips
    def base(s):
        return dict(b=(0, 0, 0), hr=(0, 0, 0), sp=(0, 0, 0), ch=(0, 0, 0), nk=(0, 0, 0), hd=(0, 0, 0), jaw=0, tl=(0, 0), wg=(0, 0), wf=1.0,
                    FR=(0, 0, 0, 0), FL=(0, 0, 0, 0), BR=(0, 0, 0, 0), BL=(0, 0, 0, 0), roll=0, rz=0, stick=0.0)

    def pose(s, base=None, **kw):
        p = dict(base or s.base()); p.update(kw); return p

    def solve(s, p):
        S = Solver(s.rig)
        S.fk('Root', 0, p['roll'], 0, (0, 0, p['rz']))
        T = lambda b, r, off=None: S.fk(b, r[0], r[1], r[2], off)
        T('Hips', p['hr'], S.R['Root'] @ V(p['b'])); T('Spine', p['sp']); T('Chest', p['ch']); T('Neck', p['nk']); T('Head', p['hd'])
        S.fk('Jaw', -p['jaw'])
        RR, RP = S.R['Root'], S.P['Root']
        for f in FEET:
            j, kn, an, to = s.legs_[f]
            o = p[f]
            Rf = RR @ Matrix.Rotation(math.radians(o[3]), 3, 'X')
            tgt = RP + RR @ (to + V(o[:3])) - Rf @ (to - an)
            if p['stick'] > 0:      # feet follow the body rigidly (falling, flying)
                b = 'Chest' if f[0] == 'F' else 'Hips'
                rb, pb, hb = S.R[b], S.P[b], s.rig.bones[b][0]
                Rb = rb @ Matrix.Rotation(math.radians(o[3]), 3, 'X')
                t2 = pb + rb @ (an + V(o[:3]) - hb)
                tgt = tgt.lerp(t2, p['stick']); Rf = Rf.to_quaternion().slerp(Rb.to_quaternion(), p['stick']).to_matrix()
            bend = kn - (j + an) / 2
            S.ik2('U' + f, 'L' + f, tgt, (S.R['Chest' if f[0] == 'F' else 'Hips']) @ V((0, bend.y, 0)), (kn - j).cross(V((0, bend.y, 0))))
            S.world('F' + f, Rf)
        for i in range(4):
            S.fk('Tail%d' % (i + 1), p['tl'][0] * (.6 + .2 * i), 0, p['tl'][1] * (.6 + .3 * i))
        if s.wings:
            for n, x in SIDES:
                f = p['wf']     # 1 = folded on the back, 0 = spread
                S.fk('Wing1.' + n, 0, -x * (p['wg'][0] + 38 * f), x * -52 * f); S.fk('Wing2.' + n, 0, -x * (p['wg'][1] - 14 * f), x * -62 * f)
        return S.finish()

    def clips(s, heavy=1.0, stride=.24, lift=.09, run=.40, rear=True, name_attack='bite', lie=None, wide=0.0):
        P, pi = s.pose, math.pi
        N = s.base()

        def add(n, L, fn, loop=False):
            bake(s.rig, n, L, lambda t: s.solve(fn(t)), loop)

        def br(p, t, T, a=1.0):
            b = math.sin(2 * pi * t / T); p = dict(p)
            p['b'] = (p['b'][0], p['b'][1], p['b'][2] - .007 * a * (1 + b)); p['nk'] = (p['nk'][0] + 2 * a * b, p['nk'][1], p['nk'][2] + 4 * a * math.sin(2 * pi * t / T + .7)); p['ch'] = (p['ch'][0] + 1 * b, 0, p['ch'][2])
            p['tl'] = (p['tl'][0] + 2 * b, p['tl'][1] + 9 * math.sin(2 * pi * t / T)); p['wg'] = (p['wg'][0] + 2 * b, p['wg'][1]); return p
        add('idle', 3.0, lambda t: br(N, t, 3.0), True)
        G = P(N, b=(0, -.01, -.05 * heavy), nk=(-10, 0, 0), hd=(8, 0, 0), jaw=8, tl=(6, 0), FR=(.02, .03, 0, 0), FL=(-.02, -.02, 0, 0), BR=(.02, -.03, 0, 0), BL=(-.02, .02, 0, 0))
        add('combat_idle', 1.4, lambda t: br(G, t, 1.4, 1.3), True)

        def leg(ph, duty, st, lf):
            ph %= 1.0
            if ph < duty:
                u = ph / duty; return (0, lerp(st, -st, u), 0, -28 * smooth((u - .6) / .4))
            u = (ph - duty) / (1 - duty); return (0, lerp(-st, st, smooth(u)), lf * math.sin(pi * u), lerp(-46, 0, smooth(u * 1.2)))
        sc = s.hz / .62
        st, rn = stride * sc, run * sc

        def walk(t):
            ph = t / 1.0; w = 2 * pi * ph
            return P(N, b=(.008 * math.sin(w), 0, -.02 + .008 * math.cos(2 * w)), hr=(0, 2.5 * math.sin(w), 3 * math.cos(w)), ch=(0, -2 * math.sin(w), -4 * math.cos(w)), nk=(3 * math.sin(2 * w), 0, 2 * math.cos(w)),
                     BL=leg(ph, .62, st, lift), FL=leg(ph + .75, .62, st, lift), BR=leg(ph + .5, .62, st, lift), FR=leg(ph + .25, .62, st, lift), tl=(0, 12 * math.sin(w)))

        def gallop(t):
            ph = t / .5; w = 2 * pi * ph
            return P(N, b=(0, 0, -.02 + .045 * sc * math.sin(w + .6)), hr=(7 * math.sin(w), 0, 0), sp=(-9 * math.sin(w + .5), 0, 0), ch=(-8 * math.sin(w + .8), 0, 0), nk=(-8 + 7 * math.sin(w + 1.2), 0, 0), hd=(6, 0, 0), jaw=6,
                     BL=leg(ph, .36, rn, .16 * sc), BR=leg(ph + .10, .36, rn, .16 * sc), FL=leg(ph + .48, .36, rn, .16 * sc), FR=leg(ph + .58, .36, rn, .16 * sc), tl=(10 + 10 * math.sin(w), 0))
        add('walk', 1.0, walk, True); add('run', .5, gallop, True)
        z = sc
        add('attack', .80, keyed([(0, G),
            (.17, P(G, b=(0, -.10 * z, -.10 * z), hr=(6, 0, 0), ch=(4, 0, 0), nk=(24, 0, 0), hd=(-6, 0, 0), jaw=14, tl=(16, 0)), 'out'),
            (.25, P(G, b=(0, .20 * z, -.03 * z), hr=(-3, 0, 0), sp=(3, 0, 0), ch=(4, 0, 0), nk=(-24, 0, 0), hd=(20, 0, 0), jaw=38, tl=(-10, 0), FR=(.02, .20 * z, 0, 0), FL=(-.02, .12 * z, 0, 0)), 'in'),
            (.31, P(G, b=(0, .22 * z, -.05 * z), hr=(-4, 0, 0), nk=(-34, 0, 0), hd=(14, 0, 8), jaw=0, tl=(-10, 6), FR=(.02, .20 * z, 0, 0), FL=(-.02, .12 * z, 0, 0)), 'out'),
            (.44, P(G, b=(0, .18 * z, -.05 * z), nk=(-24, 0, -14), hd=(8, 14, -10), jaw=2, FR=(.02, .20 * z, 0, 0), FL=(-.02, .12 * z, 0, 0))), (.80, G)]))
        up = 34 if rear else 14
        add('attack_claw', .90, keyed([(0, G),
            (.20, P(G, b=(0, -.06 * z, -.05 * z), hr=(up, 0, 0), sp=(8, 0, 0), ch=(4, 0, 10), nk=(-14, 0, 0), hd=(-14, 0, 0), jaw=24, FR=(.10 * z, .06 * z, .62 * z, 30), FL=(-.04, .02, .34 * z, -20)), 'out'),
            (.30, P(G, b=(0, .10 * z, -.05 * z), hr=(10, 0, 0), ch=(0, 0, 14), nk=(-20, 0, -6), hd=(4, 0, 0), jaw=30, FR=(-.10 * z, .34 * z, .20 * z, -40), FL=(-.04, .10 * z, .10 * z, 0)), 'in'),
            (.40, P(G, b=(0, .10 * z, -.08 * z), hr=(-2, 0, 0), ch=(-4, 0, 18), nk=(-16, 0, -12), jaw=16, FR=(-.12 * z, .20 * z, 0, 0), FL=(-.04, .10 * z, 0, 0)), 'out'), (.90, G)]))
        breath = P(G, b=(0, .06 * z, -.05 * z), hr=(-3, 0, 0), nk=(-16, 0, 0), hd=(14, 0, 0), jaw=38, tl=(-8, 0))
        add('cast', 1.0, keyed([(0, G), (.24, P(G, b=(0, -.08 * z, -.03 * z), hr=(8, 0, 0), ch=(6, 0, 0), nk=(30, 0, 0), hd=(-14, 0, 0), jaw=4), 'out'), (.36, breath, 'in'), (.50, P(breath, nk=(-16, 0, 10))), (.66, P(breath, nk=(-16, 0, -10))), (1.0, G)]))
        add('hit', .42, keyed([(0, G), (.09, P(G, b=(0, -.09 * z, -.07 * z), hr=(4, 5, 0), ch=(4, 0, 8), nk=(26, 0, 14), hd=(-10, 8, 0), jaw=26, tl=(-16, 0)), 'out'), (.42, G)]))
        side = lie if lie is not None else s.cw + s.lr * .9
        fold = dict(FR=(0, .10 * z, .10 * z, -30), FL=(0, .04 * z, .04 * z, -20), BR=(0, .10 * z, .08 * z, -30), BL=(0, .02 * z, .03 * z, -20))
        dead = P(N, roll=84, rz=side, stick=1.0, nk=(-20, 0, -14), hd=(0, 0, -10), jaw=18, tl=(-10, -8), wf=.5, **fold)
        add('death', 1.0, keyed([(0, G), (.14, P(G, b=(0, -.05 * z, -.06 * z), nk=(28, 0, 10), jaw=28), 'out'), (.36, P(G, b=(0, 0, -.24 * z), hr=(-8, 0, 0), nk=(-10, 0, 0), roll=14, rz=side * .2, stick=.3, wf=.8)),
                                 (.62, dead, 'in'), (.70, P(dead, roll=80, rz=side + .015), 'out'), (.78, dead, 'in'), (1.0, dead)]))
        # airborne / paddling
        tuck = dict(FR=(0, .06 * z, .16 * z, -50), FL=(0, .10 * z, .12 * z, -50), BR=(0, -.12 * z, .10 * z, -60), BL=(0, -.16 * z, .06 * z, -60), stick=1.0)
        if s.wings:
            def fly(T, ln):
                def fn(t):
                    w = 2 * pi * t / T
                    return P(N, b=(0, 0, .05 - .06 * math.sin(w - .3)), hr=(-ln, 0, 0), nk=(-6 + ln * .6, 0, 0), wf=0, wg=(6 + 36 * math.sin(w), 26 * math.sin(w - 1.1)), tl=(-4 + 5 * math.sin(w - .5), 0), **tuck)
                return fn
            add('fly_idle', .9, fly(.9, -10), True); add('fly', .7, fly(.7, 6), True)
            fg = fly(.9, -6)(0)
            add('fly_attack', .80, keyed([(0, fg), (.17, P(fg, b=(0, -.12, .16), hr=(20, 0, 0), nk=(20, 0, 0), wg=(52, 20), jaw=16), 'out'), (.26, P(fg, b=(0, .22, -.12), hr=(-14, 0, 0), nk=(-20, 0, 0), hd=(16, 0, 0), wg=(-26, -16), jaw=34, FR=(0, .26, .14, -10), FL=(0, .22, .12, -10)), 'in'), (.36, P(fg, b=(0, .20, -.14), hr=(-10, 0, 0), nk=(-26, 0, 0), wg=(-10, 10), jaw=0), 'out'), (.80, fg)]))
        def paddle(t):
            w = 2 * pi * t / .8
            q = lambda o: (0, .12 * z * math.sin(w + o), .05 * z * math.cos(w + o), -20 + 20 * math.cos(w + o))
            return P(N, b=(0, 0, .02 * math.sin(2 * w)), hr=(4, 0, 0), nk=(16, 0, 0), hd=(-10, 0, 0), FR=q(0), FL=q(pi), BR=q(pi), BL=q(0), tl=(0, 10 * math.sin(w)))
        add('swim', .8, paddle, True)
        return dict(walk=round(2 * st / .62, 3), run=round(2 * rn / (.36 * .5), 3))


def spot(s, slot, n, r, box, seed=4):
    rng = random.Random(seed)
    for _ in range(n):
        y, a = rng.uniform(-s.L * .45, s.L * .45), rng.uniform(.15, math.pi - .15)
        c = V((math.cos(a) * box[0], y, lerp(s.hz, s.cz, y / s.L + .5) + math.sin(a) * box[1]))
        s.b.ball(c, (r * rng.uniform(.6, 1.2),) * 3, slot, s.wt, 6, 4)


def wolf(kind='wolf'):
    hy = kind == 'hyena'
    s = Quad(hz=.60 if hy else .66, cz=.72 if hy else .68, L=.72, hw=.10, cw=.11, neck=(.19, .17 if not hy else .20), hs=.205, foot=.11, legr=.045, tail=.42 if hy else .55, droop=-.9 if hy else -.55)
    s.body(r=((.075, .09), (.105, .125), (.105, .12), (.135, .165), (.10, .14)), belly=SKIN2, neck=(.105, .080)); s.legs(foot=SKIN2, thigh=1.1)
    s.head(snout=.52 if hy else .62, sw=.25, sh=.21, skull=.36, ears='round' if hy else 'dog', ear=1.5 if hy else 1.0, teeth=1.1, drop=.08, brow=.8)
    if hy:
        s.mane(HAIR, 11, .11, .028); s.mane(HAIR, 8, .07, .026, start=.13, body=True); spot(s, HAIR, 26, .022, (.118, .135)); s.tailtube(.022, .012, tuft=HAIR, bushy=.02)
    else:
        s.ruff(SKIN2, .165, 13, .045, .13, 2); s.ruff(SKIN, .145, 12, .042, .10, 2, s.nb + V((0, .03, .05))); s.tailtube(.026, .012, bushy=.045)
        s.b.tube([V((0, .30, s.cz + .13)), V((0, 0, s.cz + .105)), V((0, -.38, s.hz + .085))], [(.075, .035), (.070, .030), (.045, .020)], HAIR, s.wt, n=8, ref=(1, 0, 0))
    return s


WOLF_PAL = pal(skin='#6f7278', skin2='#a7a59c', hair='#4a4c53', glow='#ffc83a', bone='#2e2b2a', white='#f1ead6', dark='#17151a', leather2='#6a2a2a')
HYENA_PAL = pal(skin='#a5885c', skin2='#c2a87c', hair='#4a3726', glow='#e8b83a', bone='#2e2620', white='#f1ead6', dark='#1c1512', leather2='#6a2a2a')


def bear():
    s = Quad(hz=.68, cz=.74, L=.82, hw=.17, cw=.18, neck=(.20, .12), hs=.27, foot=.15, legr=.080, tail=.12, droop=-1.0)
    s.body(r=((.15, .16), (.22, .23), (.23, .24), (.23, .27), (.17, .21)), belly=SKIN2, neck=(.18, .14), sag=.02); s.legs(foot=SKIN2, thigh=1.05, pad=1.1)
    s.b.ball((0, s.L * .32, s.cz + .17), (.16, .19, .13), SKIN, s.wt, 12, 7)
    s.head(snout=.40, sw=.25, sh=.24, skull=.42, ears='round', ear=1.1, teeth=1.0, drop=.08, brow=.8, slot2=SKIN2, eye=.045)
    s.ruff(SKIN, .23, 14, .065, .13, 2); s.tailtube(.05, .035)
    for sd, x in SIDES:
        for t in range(7):
            y = lerp(-.42, .36, t / 6); p = V((x * .20, y, lerp(s.hz, s.cz, t / 6) - .05)); s.b.cone(p, p + V((x * .02, -.09, -.12)), .06, SKIN, s.wt, n=5)
    return s


BEAR_PAL = pal(skin='#6b4529', skin2='#8a6241', glow='#1d1512', bone='#2c241e', white='#f1ead6', dark='#17110e', leather2='#7a3030')


def owlbear():
    s = Quad(hz=.68, cz=.78, L=.80, hw=.17, cw=.18, neck=(.17, .20), hs=.27, foot=.15, legr=.080, tail=.14, droop=-1.0)
    s.body(r=((.15, .16), (.22, .23), (.22, .23), (.24, .28), (.18, .22)), belly=SKIN2, neck=(.20, .17)); s.legs(foot=GOLD, thigh=1.05, pad=1.1)
    s.head(snout=.42, sw=.20, sh=.22, skull=.48, beak=True, ears='tuft', ear=1.2, brow=1.3, eye=.105, eye_x=.55, teeth=0, cheek=1.2)
    for x in (-1, 1):       # facial discs
        s.b.ball(s.hc(x * .22, .62, .16), (.052, .030, .058), SKIN2, W('Head'), 10, 6)
    rng = random.Random(2)
    for q in range(5):
        c = s.nb.lerp(s.hb, .9 - q * .36) + V((0, -.02, 0)); r = .16 + q * .030
        for i in range(17):
            a = 2 * math.pi * (i + q * .5) / 17
            o = V((math.cos(a) * r, -.02 * math.sin(a), math.sin(a) * r * 1.05)); p = c + o
            s.b.tube([p, p + V((o.x * .25, -.06, o.z * .18 - .03)), p + V((o.x * .22, -.13, o.z * .1 - .07))], [(.030, .010), (.042, .010), (.008, .005)], SKIN2 if (i + q) % 3 == 0 else HAIR, s.wt, n=4, ref=V((-o.z, 0, o.x)))
    s.tailtube(.05, .04); return s


OWLBEAR_PAL = pal(skin='#6e4f36', skin2='#c2a477', hair='#8b6844', gold='#c99a3a', glow='#ffb62e', bone='#2c241e', dark='#120e0c')


def boar():
    s = Quad(hz=.54, cz=.62, L=.66, hw=.12, cw=.13, neck=(.17, .00), hs=.27, foot=.06, legr=.046, tail=.22, droop=-.8)
    s.body(r=((.10, .12), (.16, .18), (.175, .19), (.175, .22), (.13, .18)), belly=SKIN2, neck=(.16, .13)); s.legs(hoof=DARK, thigh=1.25, shoulder=1.2)
    s.head(tilt=-16, snout=.62, sw=.24, sh=.22, skull=.40, ears='dog', ear=.75, teeth=0, tusks=1.4, drop=.12, brow=.7, eye=.040)
    s.mane(HAIR, 15, .12, .030, start=.17, body=True); s.mane(HAIR, 6, .10, .030); s.tailtube(.014, .008, tuft=HAIR); return s


BOAR_PAL = pal(skin='#5b4334', skin2='#7a5d48', hair='#2c211b', glow='#e0a03a', bone='#2c241e', white='#efe6c8', dark='#1b1412')


def rat():
    s = Quad(hz=.40, cz=.38, L=.62, hw=.13, cw=.10, neck=(.14, .04), hs=.27, foot=.10, legr=.036, tail=.95, droop=-.35)
    s.body(r=((.12, .13), (.19, .20), (.175, .185), (.14, .155), (.10, .12)), belly=SKIN2, neck=(.115, .10)); s.legs(foot=ACCENT, thigh=1.6)
    s.head(snout=.62, sw=.20, sh=.19, skull=.36, ears='round', ear=2.0, teeth=.5, drop=.10, brow=0, eye=.065, eye_slot=DARK, slot2=SKIN2); s.tailtube(.028, .007, slot=ACCENT)
    for x in (-1, 1):
        for i in range(3):
            s.b.tube([s.hc(x * .12, 1.02, -.12), s.hc(x * .55, 1.0 - i * .1, -.02 - i * .10)], [.004, .002], WHITE, W('Head'), n=4)
        s.b.box(s.hc(x * .035, 1.08, -.26), (.014, .012, .045), WHITE, W('Head'), bevel=.2)
    for i in range(20):
        a = i * .9; p = V((math.cos(a) * .16, -.30 + i * .028, .42 + abs(math.sin(a)) * .14)); s.b.cone(p, p + V((math.cos(a) * .02, -.10, -.02)), .035, SKIN, s.wt, n=4)
    return s


RAT_PAL = pal(skin='#6b625b', skin2='#948678', accent='#c98f88', bone='#cfc4ae', white='#efe8d8', dark='#1a1214', leather2='#7a3030')


def lion(kind='lion'):
    man = kind == 'manticore'
    s = Quad(hz=.66, cz=.70, L=.78, hw=.13, cw=.15, neck=(.18, .20), hs=.23, foot=.13, legr=.060, tail=.95 if man else .75, droop=-.2 if man else -.6, wings=1.25 if man else 0)
    s.body(r=((.10, .12), (.145, .16), (.135, .15), (.17, .20), (.13, .17)), belly=SKIN2, neck=(.13, .11)); s.legs(thigh=1.15, pad=1.05)
    s.head(tilt=-4, snout=.36, sw=.25, sh=.23, skull=.40, ears='round', ear=1.0, teeth=1.6 if man else 1.1, drop=.05, brow=.9, horns='small' if man else None)
    s.ruff(HAIR, .21, 17, .060, .17, 3); s.ruff(HAIR, .155, 15, .050, .12, 1, s.hb + V((0, -.03, .01)))
    if man:
        s.tailtube(.045, .030); bat_wings(s)
        t = s.rig.bones['Tail4'][1]; rng = random.Random(3)
        s.b.ball(t, .055, SKIN, W('Tail4'), 9, 6)
        for i in range(16):
            d = V((rng.uniform(-1, 1), rng.uniform(-1, .3), rng.uniform(-.8, 1))).normalized(); s.b.cone(t + d * .03, t + d * .20, .016, BONE, W('Tail4'), n=5)
    else:
        s.tailtube(.022, .014, tuft=HAIR)
    return s


LION_PAL = pal(skin='#d6a040', skin2='#eac778', hair='#9a5a22', glow='#fff0a0', bone='#4a3420', white='#fff4dc', dark='#2a1a10', leather2='#7a3030')
MANTICORE_PAL = pal(skin='#a8623a', skin2='#c98d5c', hair='#5b2318', glow='#ffe04a', bone='#2d211c', white='#f3e9cf', dark='#1a0f0c', accent='#6e2a22', leather2='#6a1f1f')


def bat_wings(s, membrane=ACCENT, bone=SKIN):
    """Membrane wings with finger bones on Wing1/Wing2."""
    B, sc = s.rig.bones, s.wings
    for n, x in SIDES:
        a0, a1 = B['Wing1.' + n][:2]; a2 = B['Wing2.' + n][1]
        ch = Chain(s.rig, ['Wing1.' + n, 'Wing2.' + n], .06)
        s.b.tube([a0, a1], [.030 * sc, .024 * sc], bone, W('Wing1.' + n), n=7); s.b.tube([a1, a2], [.022 * sc, .007 * sc], bone, W('Wing2.' + n), n=7)
        s.b.cone(a1, a1 + V((x * .02, .10, .05)) * sc, .014 * sc, BONE, W('Wing2.' + n), n=5)
        tips = [a0 + V((x * .03, -.34, -.05)) * sc, a1 + V((x * .03, -.52, -.12)) * sc, a1.lerp(a2, .55) + V((x * .06, -.46, -.12)) * sc, a2 + V((x * .02, -.16, -.05)) * sc]
        for t in tips[1:3]:
            s.b.tube([a1, a1.lerp(t, .5) + V((0, 0, .02 * sc)), t], [.014 * sc, .010 * sc, .004 * sc], bone, W('Wing2.' + n), n=5)
        fan = [(a0, tips[0], tips[1], a1, W('Wing1.' + n)), (a1, tips[1], tips[2], a1, W('Wing2.' + n)), (a1, tips[2], tips[3], a2, W('Wing2.' + n))]
        for o, t0, t1, o1, wf in fan:
            def fn(u, v, o=o, t0=t0, t1=t1, o1=o1):
                q = (u + 1) / 2
                e = t0.lerp(t1, q); i = o.lerp(o1, q)
                return i.lerp(e + (i - e) * .20 * math.sin(math.pi * q), v)
            s.b.sheet(fn, 7, 5, membrane, ch if wf is not None else wf, thick=.010 * sc)


def griffon():
    s = Quad(hz=.68, cz=.74, L=.76, hw=.13, cw=.15, neck=(.15, .26), hs=.22, foot=.13, legr=.056, tail=.70, droop=-.5, wings=1.35)
    s.body(r=((.10, .12), (.14, .155), (.135, .15), (.17, .20), (.14, .18)), belly=SKIN2, neck=(.14, .10)); s.legs(thigh=1.2)
    for f in ('FR', 'FL'):      # bird forelegs
        j, kn, an, to = s.legs_[f]
        s.b.tube([kn.lerp(an, .3), an, to + V((0, -.04, .03))], [.046, .040, .044], GOLD, s.ch[f], n=8); s.b.ball((to.x, to.y - .02, .035), (.072, .085, .040), GOLD, W('F' + f), 9, 5)
    s.head(tilt=-8, snout=.60, sw=.17, sh=.20, skull=.38, beak=True, ears='tuft', ear=.9, brow=1.2, teeth=0, eye=.060, slot=WHITE)
    rng = random.Random(2)
    for q in range(5):
        c = s.nb.lerp(s.hb, .85 - q * .30); r = .10 + q * .022
        for i in range(13):
            a = 2 * math.pi * (i + q * .5) / 13; o = V((math.cos(a) * r, 0, math.sin(a) * r)); p = c + o
            s.b.tube([p, p + V((o.x * .3, -.05, o.z * .2 - .04)), p + V((o.x * .2, -.10, o.z * .1 - .10))], [(.026, .009), (.036, .009), (.006, .004)], WHITE if q < 3 else HAIR if i % 2 else SKIN2, s.wt, n=4, ref=V((-o.z, 0, o.x)))
    quad_feathers(s); s.tailtube(.022, .014, tuft=HAIR); return s


def quad_feathers(s, slot=SKIN2, slot2=HAIR):
    class A: pass
    a = A(); a.k, a.rig, a.b = s.wings * .95, s.rig, s.b
    feather_wings(a, slot, slot2)


GRIFFON_PAL = pal(skin='#a9763e', skin2='#c79a5c', hair='#6b4526', white='#efe6d2', gold='#dca535', glow='#ffcf3a', bone='#2f2620', dark='#17110d')


def dragon():
    s = Quad(hz=.56, cz=.62, L=.72, hw=.13, cw=.14, neck=(.26, .30), hs=.22, foot=.12, legr=.052, tail=1.05, droop=-.30, wings=1.20)
    s.body(r=((.10, .12), (.14, .15), (.15, .165), (.16, .19), (.12, .15)), belly=SKIN2, neck=(.105, .078)); s.legs(thigh=1.35, shoulder=1.1)
    s.head(tilt=-10, snout=.66, sw=.23, sh=.19, skull=.33, ears=None, horns='back', teeth=.9, drop=.06, brow=1.0, eye=.062, slot2=SKIN2)
    s.tailtube(.085, .014); bat_wings(s)
    B = s.rig.bones
    pts = [s.hb.lerp(s.nb, i / 5) + V((0, -.055, .070)) for i in range(5)] + [V((0, lerp(s.L * .42, -s.L * .5, i / 7), lerp(s.cz + .185, s.hz + .135, i / 7))) for i in range(8)]
    for i, p in enumerate(pts):
        s.b.cone(p, p + V((0, -.055, .075)), .026, HAIR, s.wt, n=4)
    for i in range(1, 5):
        for q in range(2):
            p = B['Tail%d' % i][0].lerp(B['Tail%d' % i][1], q * .5) + V((0, 0, .075 - (i + q * .5) * .013)); s.b.cone(p, p + V((0, -.05, .055)), .020, HAIR, W('Tail%d' % i), n=4)
    t = B['Tail4'][1]; s.b.poly([t + V((0, .04, 0)), t + V((.07, -.02, 0)), t + V((0, -.14, .01)), t + V((-.07, -.02, 0))], (0, 0, 1), .016, HAIR, W('Tail4'), edge=.4)
    for i in range(6):          # belly plates
        s.b.tube([s.nb.lerp(s.hb, i / 6) + V((-.055, .075, -.05)), s.nb.lerp(s.hb, i / 6) + V((0, .105, -.075)), s.nb.lerp(s.hb, i / 6) + V((.055, .075, -.05))], [.012, .016, .012], SKIN2, s.wt, n=5)
    return s


RED_DRAGON_PAL = pal(skin='#a92a20', skin2='#e0a254', hair='#4c1210', accent='#d8622c', glow='#ffe03a', bone='#e2d2a8', white='#fff4dc', dark='#1c0a08', leather2='#5a1212')
BLACK_DRAGON_PAL = pal(skin='#2d3036', skin2='#6f7466', hair='#14161a', accent='#4a3d58', glow='#b8ff4a', bone='#cfc8ae', white='#eee8d4', dark='#08090c', leather2='#3c1626')


def bulette():
    s = Quad(hz=.56, cz=.62, L=.80, hw=.19, cw=.21, neck=(.16, -.02), hs=.34, foot=.14, legr=.080, tail=.45, droop=-.6)
    s.body(r=((.16, .14), (.24, .22), (.27, .25), (.27, .25), (.20, .19)), belly=SKIN2, neck=(.21, .18)); s.legs(foot=SKIN2, thigh=1.1, pad=1.15)
    s.head(tilt=-8, snout=.60, sw=.30, sh=.22, skull=.40, ears=None, teeth=1.3, drop=.04, brow=1.3, eye=.040, nose=False)
    for i in range(6):          # overlapping back plates
        y = lerp(s.L * .52, -s.L * .56, i / 5); z = lerp(s.cz, s.hz, i / 5); w = (.26, .31, .33, .32, .28, .20)[i]
        s.b.sheet(lambda u, v, y=y, z=z, w=w: (math.sin(u * 1.45) * w * (1 + .10 * v), y + .10 - v * .25, z + math.cos(u * 1.45) * w * .92 * (1 + .10 * v) - .05), 13, 4, HAIR if i % 2 else SKIN, s.wt, thick=.030)
    s.b.tube([V((0, .16, s.cz + .20)), V((0, .06, s.cz + .40)), V((0, -.10, s.cz + .46))], [(.030, .17), (.022, .11), (.006, .02)], HAIR, s.wt, n=8, ref=(1, 0, 0))
    s.b.sheet(lambda u, v: s.hc(math.sin(u * 1.4) * (.46 - .12 * v), .10 + v * .62, .12 + math.cos(u * 1.4) * (.40 - .18 * v)), 11, 4, HAIR, W('Head'), thick=.028)
    s.tailtube(.09, .03); return s


BULETTE_PAL = pal(skin='#5f6c78', skin2='#a0917c', hair='#465260', glow='#ffb43a', bone='#d8ccaa', white='#f1e8cc', dark='#14171a', leather2='#6a2a2a')


def hoofed(kind):
    P = dict(horse=dict(hz=.98, cz=1.0, L=.92, hw=.14, cw=.14, neck=(.32, .44), hs=.27, foot=.05, legr=.052, tail=.70, droop=-1.6),
             goat=dict(hz=.62, cz=.64, L=.60, hw=.10, cw=.10, neck=(.16, .26), hs=.21, foot=.04, legr=.036, tail=.12, droop=.3),
             elephant=dict(hz=1.02, cz=1.10, L=.96, hw=.24, cw=.25, neck=(.18, .06), hs=.40, foot=.08, legr=.125, tail=.55, droop=-2.2))[kind]
    s = Quad(**P)
    if kind == 'horse':
        s.body(r=((.14, .17), (.20, .23), (.19, .21), (.20, .24), (.15, .20)), neck=(.13, .095)); s.legs(hoof=DARK, thigh=1.5, shoulder=1.35)
        s.head(tilt=-38, snout=.80, sw=.20, sh=.23, skull=.34, ears='horse', teeth=0, drop=.04, brow=.4, eye=.050, jaw_len=.86); s.mane(HAIR, 15, .13, .045, start=-.1, end=1.15); s.tailtube(.035, .010, slot=HAIR, bushy=.05)
    elif kind == 'goat':
        s.body(r=((.09, .11), (.13, .155), (.135, .16), (.13, .165), (.10, .13)), belly=SKIN2, neck=(.085, .062)); s.legs(hoof=DARK, thigh=1.35)
        s.head(tilt=-26, snout=.62, sw=.20, sh=.21, skull=.34, ears='long', ear=.8, teeth=0, horns='goat', drop=.05, brow=.5, eye=.055)
        s.b.cone(s.hc(0, .86, -.26), s.hc(0, .78, -.85), .034, SKIN2, W('Jaw'), n=6); s.tailtube(.03, .012)
    else:
        s.body(r=((.24, .28), (.32, .36), (.34, .38), (.32, .38), (.24, .30)), neck=(.24, .21)); s.legs(thigh=1.05, shoulder=.95, claws=False, pad=1.0); s.tailtube(.025, .012, tuft=HAIR)
        s.headspace(-6)
        s.b.ball(s.hc(0, .30, .20), (.19, .19, .21), SKIN, W('Head'), 14, 10); s.b.ball(s.hc(0, .42, -.18), (.13, .13, .11), SKIN, W('Jaw'), 11, 7)
        P = [s.hc(0, .62, .02), s.hc(0, .86, -.30), s.hc(0, .92, -.75), s.hc(0, .90, -1.20), s.hc(0, .98, -1.60), s.hc(0, 1.20, -1.75)]
        s.b.tube(P, [.095, .080, .066, .054, .044, .036], SKIN, mixw(W('Head'), W('Jaw'), lambda p: smooth((s.hb.z - .15 - p.z) / .3) * .8), n=10)
        for x in (-1, 1):
            s.b.ball(s.hc(x * .38, .52, .24), .018, DARK, W('Head'), 7, 5)
            s.b.tube([s.hc(x * .26, .62, -.22), s.hc(x * .34, 1.05, -.52), s.hc(x * .32, 1.45, -.42)], [.034, .028, .006], WHITE, W('Head'), n=8)
            s.b.sheet(lambda u, v, x=x: s.hc(x * (.42 + v * .72), .12 - v * .20 + .04 * math.sin(u * 3), .20 + u * .52 * math.sin(math.pi * (v * .75 + .22))), 8, 6, SKIN, W('Head'), thick=.020)
    return s


HORSE_PAL = pal(skin='#24222c', skin2='#34313f', hair='#4a3f6a', dark='#0f0e14', glow='#b89aff', bone='#cfc4ae')
GOAT_PAL = pal(skin='#ece5d3', skin2='#fff8e8', hair='#cfc4ae', dark='#4a4038', glow='#d8b03a', bone='#b8a888')
ELEPHANT_PAL = pal(skin='#d5d0ca', skin2='#efeae4', hair='#8c8782', dark='#3a3634', white='#fff8e8', bone='#efe6d0')


def trex():
    s = Quad(hz=.98, cz=1.14, L=.62, hw=.17, cw=.12, neck=(.22, .24), hs=.42, foot=.20, legr=.088, tail=1.15, droop=-.10, fk=.6)
    s.body(r=((.15, .18), (.22, .26), (.21, .26), (.18, .24), (.14, .20)), belly=SKIN2, neck=(.15, .14))
    keep = globals()['FEET']
    globals()['FEET'] = ('BR', 'BL'); s.legs(thigh=1.45, pad=1.05); globals()['FEET'] = keep
    for f in ('FR', 'FL'):      # tiny arms, modelled short on the front-leg bones
        j, kn, an, to = s.legs_[f]
        a = j + V((0, .06, -.06)); e = a + V((0, -.05, -.13)); h = e + V((0, .12, -.03))
        s.b.tube([a, e, h], [.042, .030, .022], SKIN, W('Chest'), n=7)
        for q in (-1, 1):
            s.b.cone(h, h + V((q * .02, .055, -.035)), .012, BONE, W('Chest'), n=5)
    s.head(tilt=-6, snout=.70, sw=.27, sh=.27, skull=.36, ears=None, teeth=1.5, drop=.05, brow=1.4, eye=.045, slot2=SKIN2)
    s.tailtube(.16, .018)
    for i in range(11):
        p = V((0, lerp(s.L * .5, -s.L * .5, i / 10), lerp(s.cz + .24, s.hz + .22, i / 10))); s.b.cone(p, p + V((0, -.06, .06)), .028, HAIR, s.wt, n=4)
    return s


TREX_PAL = pal(skin='#6b5a3a', skin2='#b59c6e', hair='#3d3222', glow='#ffb62e', bone='#2a2420', white='#f1e8cc', dark='#14100c', leather2='#6a1f1f')


# ------------------------------------------------------------------ bugs and flyers
class Critter:
    """Body / Head / Abdomen, `n` leg pairs with IK, optional pincers, tail chain and wings."""

    def __init__(s, z=.40, blen=.30, hlen=.18, alen=.45, legs=4, reach=.55, lk=.30, spread=(55, -50), lr=.022, tail=0, tail_up=True, pincers=False, wings=0.0, hz=0.0, seed=1):
        s.k, s.z, s.wings, s.n, s.pin, s.nt = 1.0, z, wings, legs, pincers, tail
        r = s.rig = Rig()
        r.add('Root', (0, 0, 0), (0, 0, .15)); r.add('Body', (0, -blen / 2, z), (0, blen / 2, z), 'Root', (0, 0, 1))
        r.add('Head', (0, blen / 2, z + hz), (0, blen / 2 + hlen, z + hz), 'Body', (0, 0, 1)); r.add('Jaw', (0, blen / 2 + hlen * .5, z + hz - .03), (0, blen / 2 + hlen, z + hz - .06), 'Head', (0, 0, 1))
        r.add('Abdomen', (0, -blen / 2, z), (0, -blen / 2 - alen, z + .02), 'Body', (0, 0, 1))
        s.lg = {}
        for i in range(legs):
            for n, x in SIDES:
                a = math.radians(lerp(spread[0], spread[1], i / max(1, legs - 1)))
                d = V((x * math.cos(a), math.sin(a), 0))
                j = V((x * .06, blen * .35 - i * blen * .75 / max(1, legs - 1), z)) + d * .05
                to = V((j.x, j.y, 0)) + d * reach * (1 + .12 * abs(math.sin(a))); kn = j.lerp(to, .42); kn.z = z + lk
                nm = '%d.%s' % (i, n)
                r.add('U' + nm, j, kn, 'Body'); r.add('L' + nm, kn, to + V((0, 0, .008)), 'U' + nm); s.lg[nm] = (j, kn, to, d)
        if pincers:
            for n, x in SIDES:
                a = V((x * .10, blen / 2, z)); e = a + V((x * .26, .14, .10)); w = e + V((-x * .02, .24, -.04))
                r.add('P1.' + n, a, e, 'Body', (0, 0, 1)); r.add('P2.' + n, e, w, 'P1.' + n, (0, 0, 1)); r.add('P3.' + n, w, w + V((-x * .05, .20, 0)), 'P2.' + n, (0, 0, 1))
        if tail:
            p, ang = V((0, -blen / 2 - alen, z + .03)), 150
            for i in range(tail):
                a = math.radians(ang); q = p + V((0, math.cos(a), math.sin(a))) * .19; r.add('T%d' % i, p, q, 'Abdomen' if i == 0 else 'T%d' % (i - 1), (1, 0, 0)); p = q; ang -= 34
        if wings:
            for n, x in SIDES:
                a0 = V((x * .05, .02, z + .06)); a1 = a0 + V((x * .34, .04, .10)) * wings; a2 = a1 + V((x * .50, -.04, -.04)) * wings
                r.add('Wing1.' + n, a0, a1, 'Body', (0, 1, 0)); r.add('Wing2.' + n, a1, a2, 'Wing1.' + n, (0, 1, 0))
        s.lr = lr; s.b = Builder(seed); s.wt = Chain(r, ['Abdomen', 'Body', 'Head'], .06)

    def legs(s, slot=SKIN, slot2=None, hair=False, foot=False):
        for nm, (j, kn, to, d) in s.lg.items():
            ch = Chain(s.rig, ['U' + nm, 'L' + nm], .03); R = s.lr
            s.b.tube([j, j.lerp(kn, .5) + V((0, 0, .02)), kn], [R * 1.25, R * 1.35, R * .95], slot, ch, n=7)
            s.b.ball(kn, R * 1.15, slot2 or slot, ch, 7, 5)
            s.b.tube([kn, kn.lerp(to, .5) + d * .03, to], [R * .95, R * .72, R * .25], slot2 or slot, ch, n=7)
            if hair:
                for q in range(4):
                    p = kn.lerp(to, .15 + q * .2); s.b.cone(p, p + d * .045 + V((0, 0, .03)), .008, HAIR, ch, n=3)
                    p = j.lerp(kn, .25 + q * .2); s.b.cone(p, p + V((0, 0, .05)) - d * .01, .008, HAIR, ch, n=3)
            if foot:
                for q in (-1, 0, 1):
                    e = V((q * .035, .07, 0)); s.b.cone(to + V((0, 0, .012)), to + e, .012, slot2 or slot, W('L' + nm), n=5)

    def pose(s, base=None, **kw):
        p = dict(base or dict(b=(0, 0, 0), br=(0, 0, 0), hd=(0, 0, 0), ab=(0, 0, 0), jaw=0, L={}, tuck=0.0, tl=(0, 0), pc=(0, 0, 0), wg=(0, 0), wf=0.0, roll=0, rz=0)); p.update(kw); return p

    def solve(s, p):
        S = Solver(s.rig)
        S.fk('Root', 0, p['roll'], 0, (0, 0, p['rz'])); S.fk('Body', *p['br'], off=S.R['Root'] @ V(p['b'])); S.fk('Head', *p['hd']); S.fk('Jaw', -p['jaw']); S.fk('Abdomen', *p['ab'])
        for nm, (j, kn, to, d) in s.lg.items():
            o = V(p['L'].get(nm, (0, 0, 0)))
            tgt = S.P['Root'] + S.R['Root'] @ (to + o)
            curl = S.P['Body'] + S.R['Body'] @ (j + d * .10 + V((0, 0, -.20)) - s.rig.bones['Body'][0])
            tgt = tgt.lerp(curl, p['tuck'])
            R = S.R['Body']; b = kn - j.lerp(to, .42)
            S.ik2('U' + nm, 'L' + nm, tgt, R @ (V((0, 0, 1)) + d * .15), (kn - j).cross(V((0, 0, 1)) + d * .15))
        for i in range(s.nt):
            S.fk('T%d' % i, p['tl'][0] * (1 if i else .5), 0, p['tl'][1] * .3) if False else S.fk('T%d' % i, p['tl'][0] * (1 if i else .5), p['tl'][1] * .3, 0)
        if s.pin:
            for n, x in SIDES:
                a, e, c = p['pc']; S.fk('P1.' + n, e * .5, 0, -x * a); S.fk('P2.' + n, e * .5, 0, x * a * .8); S.fk('P3.' + n, 0, 0, x * c)
        if s.wings:
            for n, x in SIDES:
                f = p['wf']; S.fk('Wing1.' + n, 0, -x * (p['wg'][0] + 20 * f), -x * 62 * f); S.fk('Wing2.' + n, 0, -x * p['wg'][1], -x * 40 * f)
        return S.finish()

    def clips(s, fly=False, T=.5, amp=(48, 34), dead_z=None, flip=True):
        P, pi = s.pose, math.pi
        N = P()

        def add(n, L, fn, loop=False):
            bake(s.rig, n, L, lambda t: s.solve(fn(t)), loop)

        def crawl(ph, st, lf):
            o = {}
            for nm, (j, kn, to, d) in s.lg.items():
                i = int(nm[0]); q = (ph + (0 if (i + (nm[2] == 'R')) % 2 else .5) + i * .06) % 1
                o[nm] = (0, lerp(st, -st, q / .55), 0) if q < .55 else (0, lerp(-st, st, smooth((q - .55) / .45)), lf * math.sin(pi * (q - .55) / .45))
            return o
        fl = lambda t, T, a=1.0: dict(wg=(amp[0] * a * math.sin(2 * pi * t / T) + 8, amp[1] * a * math.sin(2 * pi * t / T - 1.0)))
        G = P(N, b=(0, 0, -.03), br=(4, 0, 0), jaw=12, tl=(-3, 0), pc=(12, 8, 14))
        if fly:
            hov = lambda t, T2, ln=0, a=1.0: P(N, b=(0, 0, .03 - .05 * math.sin(2 * pi * t / T2 - .4)), br=(ln, 0, 0), hd=(-ln * .7, 0, 0), tuck=.8, **fl(t, T2, a))
            add('idle', T * 2, lambda t: hov(t, T, 14), True); add('combat_idle', T * 2, lambda t: P(hov(t, T, 18), jaw=10), True)
            add('walk', T, lambda t: hov(t, T, -4), True); add('run', T, lambda t: hov(t, T, -14, 1.15), True)
            H = hov(0, T, 14)
            add('attack', .70, keyed([(0, H), (.16, P(H, b=(0, -.14, .16), br=(34, 0, 0), wg=(58, 24), jaw=24), 'out'), (.25, P(H, b=(0, .30, -.10), br=(-24, 0, 0), hd=(16, 0, 0), wg=(-30, -20), jaw=30, tuck=.4), 'in'), (.33, P(H, b=(0, .28, -.10), br=(-18, 0, 0), hd=(4, 0, 0), wg=(10, 0), jaw=0, tuck=.4), 'out'), (.70, H)]))
            add('hit', .40, keyed([(0, H), (.09, P(H, b=(0, -.14, .05), br=(30, 24, 0), hd=(20, 0, 20), wg=(-20, -30), jaw=26), 'out'), (.40, H)]))
            dz = dead_z if dead_z is not None else .07
            D = P(N, b=(0, 0, dz - s.z), br=(0, 0, 20), roll=176, rz=2 * 0 + dz * 0, tuck=.8, wg=(-6, -4), wf=.1, hd=(-14, 0, 16), jaw=14)
            D = P(N, b=(0, 0, dz - s.z), br=(-4, 10, 24), tuck=.9, wg=(-14, -8), wf=.15, hd=(-16, 0, 20), jaw=16)
            add('death', .95, keyed([(0, H), (.12, P(H, br=(30, 40, 0), wg=(50, 20), jaw=26), 'out'), (.32, P(H, b=(0, 0, (dz - s.z) * .35), br=(-30, 120, 60), wg=(60, 30))), (.55, P(D, br=(-4, 370, 24)), 'in'), (.62, P(D, b=(0, 0, dz - s.z + .04), br=(6, 366, 24)), 'out'), (.70, P(D, br=(-4, 370, 24)), 'in'), (.95, P(D, br=(-4, 370, 24)))]))
            add('sleep', 2.0, lambda t: P(N, wf=1, b=(0, 0, 0)), True)
            return dict(walk=1.5, run=5.0)

        def idle(t, T2, G=N, a=1.0):
            w = 2 * pi * t / T2
            tw = {nm: (0, 0, .03 * max(0, math.sin(w * 2 + int(nm[0]))) ** 6) for nm in list(s.lg)[:2]}
            return P(G, b=(0, G['b'][1], G['b'][2] - .012 * a * (1 + math.sin(w))), ab=(2 * math.sin(w), 0, 3 * math.sin(w)), tl=(G['tl'][0] + 2 * math.sin(w), 4 * math.sin(w)), pc=(G['pc'][0] + 3 * math.sin(w), G['pc'][1], G['pc'][2] + 5 * math.sin(2 * w)), jaw=G['jaw'] + 4 * math.sin(2 * w), L=tw)
        add('idle', 2.4, lambda t: idle(t, 2.4), True); add('combat_idle', 1.2, lambda t: idle(t, 1.2, G, 1.4), True)
        sc = s.z / .4
        add('walk', .7, lambda t: P(N, b=(0, 0, .010 * math.sin(4 * pi * t / .7)), br=(0, 2 * math.sin(2 * pi * t / .7), 0), L=crawl(t / .7, .15 * sc, .10), tl=(0, 5 * math.sin(2 * pi * t / .7)), pc=(4, 4, 0)), True)
        add('run', .36, lambda t: P(N, b=(0, 0, .02 * math.sin(4 * pi * t / .36)), br=(-3, 3 * math.sin(2 * pi * t / .36), 0), L=crawl(t / .36, .20 * sc, .14), tl=(3, 5 * math.sin(2 * pi * t / .36)), pc=(4, 6, 0)), True)
        fr = {nm: (0, .16, .42 * sc) for nm in ('0.R', '0.L') if nm in s.lg}
        fs = {nm: (0, .34, .06) for nm in fr}
        if s.nt:        # sting over the head
            seq = [(0, G), (.20, P(G, b=(0, -.08, -.04), br=(6, 0, 0), tl=(12, 0), pc=(34, 16, 34)), 'out'), (.29, P(G, b=(0, .16, .03), br=(-8, 0, 0), tl=(-23, 0), pc=(-10, 6, -4), jaw=20), 'in'), (.42, P(G, b=(0, .16, .02), br=(-8, 0, 0), tl=(-21, 0), pc=(-14, 4, -10))), (.85, G)]
            add('attack', .85, keyed(seq))
            add('attack_claw', .75, keyed([(0, G), (.17, P(G, b=(0, -.10, 0), pc=(40, 14, 40), tl=(4, 0)), 'out'), (.25, P(G, b=(0, .22, -.02), pc=(-22, 0, 30)), 'in'), (.31, P(G, b=(0, .24, -.02), pc=(-26, 0, -16)), 'out'), (.42, P(G, b=(0, .20, -.02), pc=(-24, 0, -16))), (.75, G)]))
        else:
            add('attack', .75, keyed([(0, G), (.18, P(G, b=(0, -.12, .06 * sc), br=(26, 0, 0), hd=(8, 0, 0), jaw=40, L=fr), 'out'), (.26, P(G, b=(0, .26, -.05), br=(-12, 0, 0), hd=(-6, 0, 0), jaw=44, L=fs), 'in'), (.32, P(G, b=(0, .26, -.06), br=(-14, 0, 0), hd=(-12, 0, 0), jaw=0, L=fs), 'out'), (.44, P(G, b=(0, .22, -.05), br=(-10, 0, 0), jaw=4, L=fs)), (.75, G)]))
        add('cast', .85, keyed([(0, G), (.24, P(G, b=(0, -.06, .02), br=(16, 0, 0), ab=(-30, 0, 0), L=fr), 'out'), (.36, P(G, b=(0, .10, -.02), br=(4, 0, 0), ab=(-64, 0, 0), jaw=30, L=fr), 'in'), (.55, P(G, b=(0, .10, -.02), br=(4, 0, 0), ab=(-60, 0, 0), jaw=30, L=fr)), (.85, G)]))
        add('hit', .40, keyed([(0, G), (.09, P(G, b=(0, -.12, -.10 * sc), br=(12, 10, 0), hd=(14, 0, 16), jaw=40, tl=(8, 10), pc=(26, 20, 20)), 'out'), (.40, G)]))
        dz = dead_z if dead_z is not None else .16
        D = P(N, roll=180, rz=2 * 0 + s.z + dz, tuck=.85, hd=(-10, 0, 8), jaw=20, tl=(6, 0), pc=(-10, 20, 10))
        if not flip:        # slumps onto its belly, tail falling behind
            D = P(N, b=(0, 0, dz - s.z), br=(0, 6, 8), ab=(26, 0, 6), jaw=24, tl=(27, 8), pc=(26, -16, 24), L={nm: (d.x * .16, d.y * .16, 0) for nm, (j, kn, to, d) in s.lg.items()})
        add('death', 1.0, keyed([(0, G), (.12, P(G, b=(0, -.06, .06), br=(14, 0, 0), jaw=40), 'out'), (.34, P(G, roll=80, rz=s.z * .75, tuck=.4) if flip else P(G, br=(10, -10, 0), tl=(4, -10), pc=(30, 10, 30))), (.54, D, 'in'), (.62, P(D, rz=D['rz'] + .03), 'out'), (.70, D, 'in'), (1.0, D)]))
        return dict(walk=round(2 * .15 * sc / (.55 * .7), 3), run=round(2 * .20 * sc / (.55 * .36), 3))


def eyes(b, pts, r, slot=GLOW, wf=None):
    for p in pts:
        b.ball(p, r, slot, wf or W('Head'), 7, 5)


def spider():
    s = Critter(z=.42, blen=.30, hlen=.18, alen=.52, legs=4, reach=.68, lk=.34, spread=(58, -58), lr=.030)
    b, z = s.b, s.z
    b.ball((0, 0, z), (.17, .20, .12), SKIN, s.wt, 13, 8); b.ball((0, .21, z + .01), (.125, .125, .10), SKIN, W('Head'), 12, 8)
    b.ball((0, -.44, z + .10), (.27, .32, .25), SKIN, W('Abdomen'), 16, 11); b.ball((0, -.47, z + .16), (.17, .24, .215), ACCENT, W('Abdomen'), 12, 8)
    for i in range(3):
        b.box((0, -.28 - i * .13, z + .355 - i * .012 - abs(i - 1) * .02), (.13 - i * .03, .045, .03), SKIN2, W('Abdomen'), bevel=.45)
    for x in (-1, 1):
        eyes(b, [(x * .038, .325, z + .055), (x * .088, .290, z + .070), (x * .050, .300, z + .100)], .021); eyes(b, [(x * .110, .250, z + .085)], .015)
        b.tube([(x * .050, .29, z - .03), (x * .062, .37, z - .07), (x * .050, .385, z - .14)], [.040, .038, .026], SKIN2, W('Jaw'), n=8); b.cone((x * .050, .385, z - .14), (x * .025, .370, z - .24), .020, WHITE, W('Jaw'), n=6)
        b.tube([(x * .10, .27, z - .03), (x * .17, .40, z + .02), (x * .13, .50, z - .12)], [.022, .020, .012], SKIN, W('Head'), n=6)
    s.legs(SKIN, SKIN2, hair=True)
    rng = random.Random(1)
    for i in range(46):
        a, e = rng.uniform(0, 2 * math.pi), rng.uniform(-.2, 1.3); d = V((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)))
        p = V((0, -.44, z + .10)) + V((d.x * .26, d.y * .31, d.z * .24)); b.cone(p, p + d * .05 + V((0, -.03, 0)), .010, HAIR, W('Abdomen'), n=3)
    return s


SPIDER_PAL = pal(skin='#3b332f', skin2='#5d4c40', accent='#7a2a22', hair='#211c1a', glow='#ff4a3a', white='#e9dfc4')


def scorpion():
    s = Critter(z=.32, blen=.42, hlen=.14, alen=.34, legs=4, reach=.52, lk=.24, spread=(40, -48), lr=.028, tail=6, pincers=True)
    b, z = s.b, s.z
    for i in range(6):
        t = i / 5; b.ball((0, .20 - t * .66, z + .02), (.18 - .05 * abs(t - .35) * 2 - .02 * t, .095, .10 - .02 * t), SKIN if i % 2 else SKIN2, s.wt, 13, 7)
    b.ball((0, .28, z), (.13, .11, .085), SKIN, W('Head'), 11, 7); eyes(b, [(-.035, .36, z + .05), (.035, .36, z + .05), (-.09, .34, z + .035), (.09, .34, z + .035)], .016)
    for x in (-1, 1):
        b.cone((x * .035, .36, z - .02), (x * .02, .46, z - .04), .032, SKIN2, W('Jaw'), n=6)
    s.legs(SKIN2, SKIN)
    B = s.rig.bones
    for i in range(6):
        a, e = B['T%d' % i][:2]; r = .066 - i * .005; b.tube([a, a.lerp(e, .2), a.lerp(e, .8), e], [r * .75, r * 1.08, r, r * .7], SKIN if i % 2 else SKIN2, W('T%d' % i), n=9)
    e, d = B['T5'][1], (B['T5'][1] - B['T5'][0]).normalized(); b.ball(e + d * .04, .065, ACCENT, W('T5'), 9, 7); b.cone(e + d * .08, e + d * .16 + V((0, .05, -.13)), .036, DARK, W('T5'), n=7, bend=(0, .05, .03), steps=4)
    for n, x in SIDES:
        a, e = B['P1.' + n][:2]; w = B['P2.' + n][1]; t = B['P3.' + n][1]
        b.tube([a, e], [.040, .046], SKIN2, W('P1.' + n), n=8); b.ball(e, .052, SKIN, W('P2.' + n), 8, 6); b.tube([e, w], [.044, .055], SKIN, W('P2.' + n), n=8)
        b.ball(w + V((0, .05, 0)), (.090, .125, .075), SKIN, W('P2.' + n), 11, 8)
        b.tube([w + V((x * .05, .11, 0)), w + V((x * .075, .22, .01)), w + V((x * .0, .34, 0))], [(.044, .040), (.036, .032), (.006, .006)], SKIN2, W('P2.' + n), n=7)
        b.tube([w + V((-x * .05, .10, 0)), w + V((-x * .085, .19, .01)), w + V((-x * .02, .32, 0))], [(.036, .034), (.030, .028), (.006, .006)], ACCENT, W('P3.' + n), n=7)
    return s


SCORPION_PAL = pal(skin='#5a3a26', skin2='#7d5535', accent='#a8602c', dark='#1d1210', glow='#ffd24a')


def beetle():
    s = Critter(z=.30, blen=.34, hlen=.16, alen=.46, legs=3, reach=.44, lk=.18, spread=(48, -50), lr=.028)
    b, z = s.b, s.z
    b.ball((0, .06, z + .03), (.22, .16, .15), SKIN2, s.wt, 14, 8); b.ball((0, .24, z), (.13, .12, .10), SKIN, W('Head'), 12, 7)
    for x in (-1, 1):
        b.ball((x * .085, -.24, z + .07), (.17, .35, .20), SKIN, W('Abdomen'), 14, 10, rot=Matrix.Rotation(math.radians(x * 4), 3, 'Z'))
        b.ball((x * .10, -.50, z + .03), (.09, .10, .09), GLOW, W('Abdomen'), 10, 7); b.ball((x * .085, .30, z + .075), .048, GLOW, W('Head'), 10, 7)
        b.tube([(x * .05, .32, z - .02), (x * .12, .44, z - .02), (x * .05, .56, z - .03)], [.034, .030, .006], DARK, W('Jaw'), n=7); b.tube([(x * .05, .33, z + .05), (x * .14, .46, z + .16), (x * .22, .50, z + .13)], [.010, .008, .014], DARK, W('Head'), n=5)
        for i in range(4):
            b.tube([(x * (.05 + i * .045), -.02, z + .255 - i * .022), (x * (.05 + i * .042), -.26, z + .272 - i * .030), (x * (.04 + i * .03), -.50, z + .19 - i * .02)], [.007] * 3, SKIN2, W('Abdomen'), n=4)
    b.box((0, -.24, z + .262), (.012, .56, .02), DARK, W('Abdomen'), bevel=.3); s.legs(DARK, SKIN2); return s


BEETLE_PAL = pal(skin='#5a2418', skin2='#8a3a20', dark='#221412', glow='#ff9a2e')


def swing(s, membrane=ACCENT, bone=SKIN):
    bat_wings(s, membrane, bone)


def bat():
    s = Critter(z=.50, blen=.24, hlen=.18, alen=.14, legs=1, reach=.12, lk=-.12, spread=(-60, -60), lr=.016, wings=1.15, hz=.05)
    b, z = s.b, s.z
    b.ball((0, -.02, z), (.115, .19, .125), SKIN, s.wt, 13, 9); hc = lambda x, y, q: V((x * .20, .10 + (y - .1) * .20, z + .07 + q * .20))
    beast_head(b, hc, .20, snout=.22, sw=.20, sh=.19, skull=.42, ears=None, teeth=1.3, drop=.05, brow=.5, eye=.060)
    for x in (-1, 1):
        b.tube([hc(x * .22, .22, .36), hc(x * .42, .18, .80), hc(x * .46, .20, 1.15)], [(.060, .022), (.062, .018), (.006, .005)], SKIN, W('Head'), n=7); b.tube([hc(x * .23, .27, .42), hc(x * .42, .24, .85)], [(.036, .012), (.030, .010)], SKIN2, W('Head'), n=6)
    fr = random.Random(2)
    for i in range(26):
        a = i * 2.4; p = V((math.cos(a) * .10, .12 - i * .012, z + math.sin(a) * .11)); b.cone(p, p + V((math.cos(a) * .02, -.07, math.sin(a) * .02 - .01)), .030, SKIN2 if i % 3 == 0 else SKIN, s.wt, n=4)
    s.legs(SKIN2, foot=True); bat_wings(s); return s


BAT_PAL = pal(skin='#4a3a34', skin2='#7a5f50', accent='#33262a', glow='#ff7a3a', bone='#cbbf9f', white='#f1e8d0', dark='#140e0e')


def stirge():
    s = Critter(z=.50, blen=.22, hlen=.14, alen=.20, legs=2, reach=.20, lk=-.02, spread=(30, -50), lr=.014, wings=.85, hz=.03)
    b, z = s.b, s.z
    b.ball((0, .0, z), (.10, .14, .10), SKIN, s.wt, 12, 8); b.ball((0, -.20, z - .03), (.12, .17, .12), ACCENT, W('Abdomen'), 13, 9); b.ball((0, .17, z + .04), (.075, .08, .072), SKIN, W('Head'), 10, 7)
    b.tube([(0, .22, z + .03), (0, .34, z + .0), (0, .50, z - .06)], [.026, .016, .003], BONE, W('Head'), n=7)
    for x in (-1, 1):
        b.ball((x * .052, .21, z + .065), .024, GLOW, W('Head'), 8, 6)
        for i in range(3):
            b.cone((x * .06, .14 - i * .03, z + .08), (x * (.12 + i * .02), .08 - i * .05, z + .14), .018, HAIR, W('Head'), n=4)
    s.legs(SKIN2, foot=True); bat_wings(s, SKIN2); return s


STIRGE_PAL = pal(skin='#7a4a34', skin2='#b07a50', accent='#8e1f1c', hair='#4a2a1e', glow='#ffd23c', bone='#dccfa8')


def bird(kind):
    owl = kind == 'owl'
    s = Critter(z=.52, blen=.26, hlen=.16, alen=.18, legs=1, reach=.16, lk=-.10, spread=(-30, -30), lr=.014, wings=1.0 if owl else .95, hz=.10)
    b, z = s.b, s.z
    b.ball((0, -.03, z + .01), (.125 if owl else .10, .21, .135 if owl else .11), SKIN, s.wt, 13, 9); b.ball((0, .04, z - .02), (.10, .13, .11), SKIN2, s.wt, 12, 8)
    hc = lambda x, y, q: V((x * .20, .11 + (y - .1) * .20, z + .13 + q * .20))
    if owl:
        beast_head(b, hc, .20, snout=.26, sw=.10, sh=.13, skull=.52, beak=True, ears='tuft', ear=1.0, brow=1.0, eye=.12, eye_x=.52, eye_y=.18, teeth=0)
        for x in (-1, 1):
            b.ball(hc(x * .24, .60, .22), (.050, .026, .055), SKIN2, W('Head'), 10, 6)
    else:
        beast_head(b, hc, .20, snout=.75, sw=.13, sh=.15, skull=.40, beak=True, ears=None, brow=.5, eye=.055, teeth=0)
    s.legs(GOLD, foot=True)
    class A: pass
    a = A(); a.k, a.rig, a.b = s.wings, s.rig, b; feather_wings(a)
    for i in range(5):
        q = math.radians((i - 2) * 14); d = V((math.sin(q), -math.cos(q), -.05)); p = V((0, -.18, z + .01)); b.tube([p, p + d * .14, p + d * .28], [(.018, .008), (.034, .007), (.010, .004)], HAIR if i % 2 else SKIN2, W('Abdomen'), n=5, ref=(1, 0, 0))
    return s


OWL_PAL = pal(skin='#6d7f5e', skin2='#b9c49a', hair='#46573f', gold='#d8b03a', glow='#ffd23c', dark='#101410')
RAVEN_PAL = pal(skin='#a9b1bd', skin2='#c8ced8', hair='#7a828e', gold='#5e6570', glow='#8fd9ff', dark='#14161a')


def fly():
    s = Critter(z=.48, blen=.24, hlen=.16, alen=.30, legs=3, reach=.26, lk=.02, spread=(50, -60), lr=.013, wings=.75, hz=.0)
    b, z = s.b, s.z
    b.ball((0, .02, z + .02), (.12, .15, .12), SKIN, s.wt, 13, 9); b.ball((0, -.24, z - .01), (.13, .22, .13), SKIN2, W('Abdomen'), 13, 9); b.ball((0, .19, z), (.09, .08, .085), SKIN, W('Head'), 11, 7)
    for i in range(3):
        b.torus((0, -.16 - i * .09, z - .01), .128 - i * .012, .128 - i * .012, .010, HAIR, W('Abdomen'), seg=14, n=4, rot=Matrix.Rotation(math.radians(90), 3, 'X'))
    for x in (-1, 1):
        b.ball((x * .068, .215, z + .025), (.052, .055, .066), GLOW, W('Head'), 11, 8); b.cone((x * .02, .26, z + .05), (x * .05, .33, z + .09), .008, HAIR, W('Head'), n=4)
        n = 'R' if x > 0 else 'L'; B = s.rig.bones; a0, a1, a2 = B['Wing1.' + n][0], B['Wing1.' + n][1], B['Wing2.' + n][1]
        ch = Chain(s.rig, ['Wing1.' + n, 'Wing2.' + n], .06)
        b.sheet(lambda u, v, a0=a0, a2=a2: a0.lerp(a2, v) + V((0, -.06 - u * .13 * math.sin(math.pi * min(1, v * .85 + .12)) ** .7, .03 * math.sin(v * 3))), 6, 8, WHITE, ch, thick=.006)
    b.tube([(0, .24, z - .04), (0, .27, z - .13)], [.018, .026], HAIR, W('Jaw'), n=6); s.legs(HAIR); return s


FLY_PAL = pal(skin='#2a2d33', skin2='#3d4a52', hair='#15171a', glow='#b0322c', white='#aebfcc')


# ------------------------------------------------------------------ snake and mimic
class Snake:
    N = 12

    def __init__(s, L=2.1, r=.085):
        s.k = 1.0; s.L, s.r = L, r; g = s.rig = Rig(); g.add('Root', (0, 0, 0), (0, 0, .15)); d = L / s.N; s.d = d
        for i in range(s.N):       # S0 is the neck, S11 the tail tip
            y = .45 - i * d; g.add('S%d' % i, (0, y, r), (0, y - d, r), 'Root' if i == 0 else 'S%d' % (i - 1), (0, 0, 1))
        g.add('Head', (0, .45, r), (0, .70, r), 'Root', (0, 0, 1)); g.add('Jaw', (0, .52, r - .02), (0, .70, r - .04), 'Head', (0, 0, 1)); s.b = Builder(1)

    def build(s):
        b, N = s.b, s.N; ch = Chain(s.rig, ['S%d' % i for i in range(N)], .08); P, R = [], []
        for i in range(25):
            t = i / 24; P.append((0, .46 - t * s.L, s.r)); R.append((s.r * (.72 + .55 * math.sin(math.pi * min(1, t * 1.25)) ** .8 if t < .8 else s.r * lerp(.72, .05, (t - .8) / .2) / s.r) if False else s.r * max(.08, (.70 + .45 * math.sin(math.pi * min(1, t * 1.2))) * (1 if t < .7 else 1 - (t - .7) / .32))))
        b.tube(P, R, lambda i, j: SKIN2 if 7 <= j <= 10 else (ACCENT if (i // 2) % 2 and j in (1, 2, 3, 4) else SKIN), ch, n=12, ref=(1, 0, 0))
        hc = lambda x, y, z: V((x * .20, .44 + y * .20, s.r + .02 + z * .20)); beast_head(b, hc, .20, snout=.52, sw=.34, sh=.20, skull=.42, ears=None, teeth=1.2, drop=.04, brow=.8, eye=.06, nose=False)
        for x in (-1, 1):
            b.tube([hc(0, 1.0, -.10), hc(0, 1.30, -.08), hc(x * .10, 1.45, -.04)], [.007, .006, .002], LEATHER2, W('Jaw'), n=4)

    def solve(s, p):
        S = Solver(s.rig); S.fk('Root', 0, p.get('roll', 0), 0, (0, 0, p.get('rz', 0)))
        # position chain: heading per segment (yaw) and height of the front part
        up, yaw = p['up'], p['yaw']; B = s.rig.bones
        pts = [V((0, 0, 0))]
        for i in range(s.N):
            a = math.radians(yaw(i)); e = math.radians(up(i)); pts.append(pts[-1] + V((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), -math.sin(e))) * s.d)
        low = min(q.z for q in pts); org = V((0, .45 + p.get('fwd', 0), s.r)) - V((pts[4].x, 0, low)) + V((0, p.get('ret', 0), 0))
        RR = S.R['Root']
        for i in range(s.N):
            S.P['S%d' % i] = S.P['Root'] + RR @ (org + pts[i]); d = pts[i + 1] - pts[i]; S.R['S%d' % i] = RR @ rot_between(V((0, -1, 0)), V((0, 0, 1)), d, V((0, 0, 1)) if abs(d.normalized().z) < .95 else V((0, 1, 0)))
        S.P['Head'] = S.P['S0']; S.R['Head'] = RR @ rot3(p['hd'][0], 0, p['hd'][1]); S.fk('Jaw', -p['jaw'])
        out = {}
        for n in s.rig.order:       # absolute transforms, converted to local ones
            pr = s.rig.bones[n][2]; L = s.rig.rest[n].to_3x3(); Rp = S.R[pr] if pr else Matrix.Identity(3); _, rp = S.parent_state(n)
            out[n] = ((L.transposed() @ Rp.transposed() @ S.R[n] @ L).to_quaternion(), L.transposed() @ Rp.transposed() @ (S.P[n] - rp))
        return out

    def clips(s):
        pi = math.pi
        def mk(rise, amp, ph, hd=(0, 0), jaw=0, fwd=0, **k):
            return dict(up=lambda i: rise * max(0, 1 - i / 3.2), yaw=lambda i: amp * math.sin(i * .95 - ph) * min(1, .25 + i * .3), hd=hd, jaw=jaw, fwd=fwd, **k)
        def add(n, L, fn, loop=False):
            bake(s.rig, n, L, lambda t: s.solve(fn(t)), loop)
        add('idle', 3.0, lambda t: mk(48 + 3 * math.sin(2 * pi * t / 3), 58, 0, (4 * math.sin(2 * pi * t / 3), 8 * math.sin(2 * pi * t / 3 + 1)), 3), True)
        add('combat_idle', 1.4, lambda t: mk(62 + 4 * math.sin(2 * pi * t / 1.4), 62, 0, (-4, 10 * math.sin(2 * pi * t / 1.4)), 10), True)
        add('walk', 1.0, lambda t: mk(16, 46, 2 * pi * t, (0, 6 * math.sin(2 * pi * t))), True); add('run', .5, lambda t: mk(12, 50, 4 * pi * t, (0, 6 * math.sin(4 * pi * t))), True)
        def seq(keys, n, L):
            def fn(t):
                for (t0, a), (t1, b) in zip(keys, keys[1:]):
                    if t <= t1:
                        u = smooth((t - t0) / (t1 - t0)); q = [lerp(x, y, u) for x, y in zip(a, b)]; return mk(q[0], q[1], 0, (q[2], 0), q[3], q[4], roll=q[5], rz=q[6])
                q = keys[-1][1]; return mk(q[0], q[1], 0, (q[2], 0), q[3], q[4], roll=q[5], rz=q[6])
            add(n, L, fn)
        G = (62, 62, -4, 10, 0, 0, 0)
        seq([(0, G), (.18, (76, 80, 10, 30, -.20, 0, 0)), (.26, (26, 14, -6, 44, .42, 0, 0)), (.32, (22, 12, -10, 0, .44, 0, 0)), (.44, (28, 20, -8, 0, .36, 0, 0)), (.75, G)], 'attack', .75)
        seq([(0, G), (.09, (80, 90, 30, 34, -.2, 0, 0)), (.40, G)], 'hit', .40); seq([(0, G), (.15, (84, 70, 40, 36, -.1, 0, 0)), (.50, (0, 60, 0, 24, .1, 90, s.r)), (.62, (0, 52, 0, 20, .1, 172, s.r * 2)), (1.0, (0, 50, 0, 20, .1, 176, s.r * 2))], 'death', 1.0)
        return dict(walk=1.0, run=2.6)


SNAKE_PAL = pal(skin='#5a7a36', skin2='#c9c47e', accent='#2f4520', glow='#ffd23c', white='#f1ead6', dark='#12160c', leather2='#a8322c', bone='#d8ccaa')


class Mimic:
    """A chest that is all mouth; stubby legs only appear while it moves."""

    def __init__(s):
        s.k = 1.0; r = s.rig = Rig(); r.add('Root', (0, 0, 0), (0, 0, .15)); r.add('Body', (0, 0, .02), (0, 0, .4), 'Root'); r.add('Lid', (0, -.36, .52), (0, .36, .52), 'Body', (0, 0, 1))
        p = V((0, .05, .42))
        for i in range(5):
            q = p + V((0, .17, .015)); r.add('G%d' % i, p, q, 'Body' if i == 0 else 'G%d' % (i - 1), (0, 0, 1)); p = q
        for n, x in SIDES:
            for i, y in enumerate((.26, -.26)):
                r.add('Leg%d.%s' % (i, n), (x * .40, y, .16), (x * .46, y, 0), 'Body')
            r.add('Arm.' + n, (x * .56, .12, .34), (x * .80, .34, .40), 'Body', (0, 0, 1)); r.add('Arm2.' + n, (x * .80, .34, .40), (x * .70, .74, .30), 'Arm.' + n, (0, 0, 1))
        s.b = Builder(1)

    def build(s):
        b, wb, wl = s.b, W('Body'), W('Lid'); w, d = .58, .38
        b.box((0, 0, .29), (w * 2, d * 2, .46), WOOD, wb, bevel=.05)
        for i in range(4):
            for y in (-1, 1):
                b.box(((i - 1.5) * .285, y * (d + .004), .29), (.262, .02, .40), WOOD if i % 2 else LEATHER, wb, bevel=.2)
        n = 9
        b.tube([(-w, 0, .52), (w, 0, .52)], [(d, .30), (d, .30)], WOOD, wl, n=18, ref=(0, 1, 0), caps=('flat', 'flat'), mod=lambda i, a: (1, (0, 0, 0)) if False else (1 if math.sin(a) * 1 >= -.05 else .999))
        g = b.groups['Body']
        for x in (-.48, 0, .48):
            b.box((x, 0, .29), (.09, d * 2 + .05, .48), METAL, wb, bevel=.12)
            b.tube([(x - .045, 0, .52), (x + .045, 0, .52)], [(d + .02, .32), (d + .02, .32)], METAL, wl, n=18, ref=(0, 1, 0), caps=('flat', 'flat'))
        b.box((0, 0, .505), (w * 2 - .06, d * 2 - .06, .03), ACCENT, wb, bevel=.2); b.box((0, 0, .53), (w * 2 - .06, d * 2 - .06, .03), LEATHER2, wl, bevel=.2)
        for i in range(12):
            x = (i - 5.5) * .092
            b.cone((x, d - .03, .50), (x, d + .03, .62), .036, WHITE, wb, n=5); b.cone((x + .046, d - .03, .55), (x + .046, d + .05, .41), .036, WHITE, wl, n=5)
        for y in range(5):
            for x in (-1, 1):
                b.cone((x * (w - .05), d - .12 - y * .14, .50), (x * (w - .01), d - .12 - y * .14, .61), .034, WHITE, wb, n=5)
        for x, r_ in ((-.20, .085), (.22, .070), (.02, .055)):
            c = V((x, .20, .80 - abs(x) * .1)); b.ball(c, r_, WHITE, wl, 10, 7); b.ball(c + V((0, r_ * .72, r_ * .18)), r_ * .50, GLOW, wl, 8, 5); b.ball(c + V((0, r_ * 1.10, r_ * .24)), (r_ * .14, r_ * .12, r_ * .36), DARK, wl, 6, 4)
        P = [s.rig.bones['G0'][0]] + [s.rig.bones['G%d' % i][1] for i in range(5)]; b.tube(P, [(.13, .045), (.15, .05), (.14, .045), (.12, .04), (.09, .03), (.03, .015)], ACCENT, Chain(s.rig, ['G%d' % i for i in range(5)], .05), n=9, ref=(1, 0, 0))
        for n_, x in SIDES:
            for i in range(2):
                a, e = s.rig.bones['Leg%d.%s' % (i, n_)][:2]; b.tube([a + V((-x * .05, 0, .04)), a, e + V((0, 0, .03))], [.075, .070, .060], ACCENT, W('Leg%d.%s' % (i, n_)), n=8)
                for q in (-1, 0, 1):
                    b.cone(e + V((q * .035, .03, .025)), e + V((q * .05, .12, .0)), .022, WHITE, W('Leg%d.%s' % (i, n_)), n=5)
            a, m, e = s.rig.bones['Arm.' + n_][0], s.rig.bones['Arm.' + n_][1], s.rig.bones['Arm2.' + n_][1]; b.tube([a, m, m.lerp(e, .6), e], [.075, .062, .085, .06], ACCENT, Chain(s.rig, ['Arm.' + n_, 'Arm2.' + n_], .05), n=9)
            for q in range(3):
                o = V((q * .04 - .04, .02, 0)); b.cone(e + o, e + o * 1.8 + V((0, .10, -.02)), .022, WHITE, W('Arm2.' + n_), n=5)

    def clips(s):
        pi = math.pi; N = dict(b=(0, 0, 0), br=(0, 0, 0), lid=0, tg=(0, 0), tr=0.0, lg=[0, 0, 0, 0], arm=(0, 0), ar=0.0)
        P = lambda base=N, **k: {**base, **k}

        def solve(p):
            S = Solver(s.rig); S.fk('Body', *p['br'], off=V(p['b'])); S.fk('Lid', p['lid'])
            for i in range(5):
                S.fk('G%d' % i, p['tg'][0] * (1 if i else .4), 0, p['tg'][1], off=S.R['Body'] @ V((0, -.85 * (1 - p['tr']) if i == 0 else 0, -.10 * (1 - p['tr']) if i == 0 else 0)))
            j = 0
            for n, x in SIDES:
                for i in range(2):
                    S.fk('Leg%d.%s' % (i, n), p['lg'][j], 0, 0, off=S.R['Body'] @ V((-x * .12 * (1 - p['ar']), 0, .14 * (1 - p['ar'])))); j += 1
                S.fk('Arm.' + n, p['arm'][0], 0, x * p['arm'][1], off=S.R['Body'] @ V((-x * .62 * (1 - p['ar']), -.42 * (1 - p['ar']), 0))); S.fk('Arm2.' + n, 0, 0, x * p['arm'][1] * .6)
            return S.finish()

        def add(n, L, fn, loop=False):
            bake(s.rig, n, L, lambda t: solve(fn(t)), loop)
        # Asleep it is just a chest; the lid opens a crack now and then.
        add('idle', 3.0, lambda t: P(lid=3 + 3 * max(0, math.sin(2 * pi * t / 3)) ** 3), True)
        G = P(b=(0, 0, .06), lid=26, tr=.55, tg=(-4, 0), ar=1.0, arm=(0, 0))
        add('combat_idle', 1.2, lambda t: P(G, b=(0, 0, .06 + .012 * math.sin(2 * pi * t / 1.2)), lid=26 + 7 * math.sin(2 * pi * t / 1.2), tg=(-4 + 4 * math.sin(2 * pi * t / 1.2), 9 * math.sin(2 * pi * t / 1.2 + 1)), arm=(6 * math.sin(2 * pi * t / 1.2), 0)), True)

        def hop(T, h):
            def fn(t):
                w = 2 * pi * t / T; q = [32 * math.sin(w), -32 * math.sin(w), -32 * math.sin(w), 32 * math.sin(w)]; return P(G, b=(0, 0, .08 + h * abs(math.sin(w))), br=(4 * math.sin(2 * w), 6 * math.sin(w), 0), lid=16 + 16 * abs(math.sin(w)), lg=q, tg=(0, 12 * math.sin(w)))
            return fn
        add('walk', .7, hop(.7, .06), True); add('run', .45, hop(.45, .10), True)
        lt = [24, -10, 24, -10]
        add('attack', .80, keyed([(0, P(G, lgs=0)), (.18, P(G, b=(0, -.12, .10), br=(16, 0, 0), lid=62, tr=.4, arm=(20, 26)), 'out'), (.26, P(G, b=(0, .30, .10), br=(-14, 0, 0), lid=70, tr=1.0, tg=(4, 0), arm=(-10, -20)), 'in'), (.33, P(G, b=(0, .32, .06), br=(-10, 0, 0), lid=4, tr=.8, arm=(-14, -24)), 'out'), (.46, P(G, b=(0, .26, .06), lid=10, tr=.7, arm=(-10, -16))), (.80, G)]))
        add('attack_claw', .75, keyed([(0, G), (.18, P(G, br=(6, 0, -16), b=(0, -.06, .08), arm=(24, 34), lid=40), 'out'), (.26, P(G, br=(-6, 0, 16), b=(0, .16, .07), arm=(-8, -34), lid=50), 'in'), (.40, P(G, br=(-4, 0, 20), b=(0, .15, .06), arm=(-12, -40), lid=30), 'out'), (.75, G)]))
        add('hit', .40, keyed([(0, G), (.09, P(G, b=(0, -.12, .05), br=(12, 8, 0), lid=50, tg=(12, 0)), 'out'), (.40, G)]))
        D = P(b=(0, 0, 0), br=(0, 4, 0), lid=104, tr=1.0, tg=(-7, 5), ar=1.0, arm=(-26, 20), lg=[60, 60, 60, 60]); add('death', 1.0, keyed([(0, G), (.14, P(G, b=(0, -.05, .16), br=(14, -8, 0), lid=70), 'out'), (.42, P(D, lid=112), 'in'), (.55, P(D, lid=98), 'out'), (.66, D), (1.0, D)]))
        return dict(walk=1.1, run=2.0)


MIMIC_PAL = pal(wood='#7a4a28', leather='#66401f', metal='#6b7178', accent='#8e2f4a', leather2='#4a1420', white='#efe6c8', glow='#ffc23a', dark='#120a0c')
