"""Two-legged rig, body/outfit parts and the shared biped clip set."""
from kit import *

SIDES = (('R', 1), ('L', -1))


CLOTHES = (CLOTH, CLOTH2, ACCENT)


def finer(path, rad, steps=2):
    """Rounds a chain of rings: every span becomes `steps` spans on a smooth curve."""
    P = [V(p) for p in path]; Q = [V((*r, 0)) for r in rad]; out, ro = [], []
    at = lambda L, i: L[max(0, min(len(L) - 1, i))]
    for i in range(len(P) - 1):
        for j in range(steps):
            t = j / steps
            for L, o in ((P, out), (Q, ro)):
                a, b, c, d = at(L, i - 1), at(L, i), at(L, i + 1), at(L, i + 2)
                o.append(((b * 2) + (c - a) * t + (a * 2 - b * 5 + c * 4 - d) * t * t + (b * 3 - a - c * 3 + d) * t ** 3) / 2)
    out.append(P[-1]); ro.append(Q[-1])
    return out, [(max(.001, r.x), max(.001, r.y)) for r in ro]


class Biped:
    def __init__(s, H=1.8, leg=1.0, sh=1.0, arm=1.0, head=1.0, bulk=1.0, hip=1.0, foot=1.0,
                 hunch=0.0, neck=1.0, belly=0.0, torso=1.0, tail=0, wings=False, cape_z=0.0, seed=1):
        raw = 0.085 + 0.85 * leg + 0.53 * torso + 0.075 * neck + 0.27 * head
        s.k = k = H / raw
        s.H = H
        s.sh, s.arm, s.hs, s.bulk, s.hipw, s.fs, s.hunch, s.belly = sh, arm, head, bulk, hip, foot, hunch, belly
        s.ank = 0.085 * k
        s.knee = s.ank + 0.42 * leg * k
        s.hipz = s.ank + 0.85 * leg * k
        s.tz = lambda t: s.hipz + t * torso * k          # torso height, t in 0..0.53
        s.shz = s.tz(0.53)
        s.hdz = s.shz + 0.075 * neck * k
        s.top = s.hdz + 0.27 * head * k
        s.shx = 0.19 * sh * k
        s.hipx = 0.095 * hip * k
        s.la, s.lf = 0.28 * arm * k, 0.26 * arm * k
        s.leglen = s.hipz - s.ank
        r = s.rig = Rig()
        r.add('Root', (0, 0, 0), (0, 0, 0.15 * k))
        r.add('Hips', (0, 0, s.hipz + 0.02 * k), (0, 0, s.tz(0.13)), 'Root')
        r.add('Spine', (0, 0, s.tz(0.13)), (0, 0, s.tz(0.30)), 'Hips')
        r.add('Chest', (0, 0, s.tz(0.30)), (0, 0, s.shz), 'Spine')
        r.add('Neck', (0, 0, s.shz), (0, 0.01 * k, s.hdz), 'Chest')
        r.add('Head', (0, 0.01 * k, s.hdz), (0, 0.01 * k, s.top), 'Neck')
        r.add('Jaw', (0, 0.02 * k, s.hdz + 0.07 * k * head), (0, 0.10 * k * head, s.hdz + 0.02 * k * head), 'Head', (0, 0, 1))
        a = math.radians(9)
        s.sho, s.elb, s.wri = {}, {}, {}
        for n, x in SIDES:
            sho = V((x * s.shx, 0, s.shz - 0.035 * k))
            elb = sho + V((x * math.sin(a), 0, -math.cos(a))) * s.la
            wri = elb + V((x * math.sin(a) * 0.6, 0.06, -math.cos(a))).normalized() * s.lf
            pc = wri + (wri - elb).normalized() * 0.065 * k
            s.sho[n], s.elb[n], s.wri[n] = sho, elb, wri
            r.add('UpperArm.' + n, sho, elb, 'Chest')
            r.add('LowerArm.' + n, elb, wri, 'UpperArm.' + n)
            r.add('Hand.' + n, wri, wri + (wri - elb).normalized() * 0.13 * k, 'LowerArm.' + n)
            r.add('Prop.' + n, pc, pc + V((0, 0.12 * k, 0)), 'Hand.' + n, (0, 0, 1))
            r.add('Thigh.' + n, (x * s.hipx, 0, s.hipz), (x * s.hipx, 0.012 * k, s.knee), 'Hips')
            r.add('Shin.' + n, (x * s.hipx, 0.012 * k, s.knee), (x * s.hipx, 0, s.ank), 'Thigh.' + n)
            r.add('Foot.' + n, (x * s.hipx, 0, s.ank), (x * s.hipx, 0.14 * k * foot, 0.02 * k), 'Shin.' + n, (0, 0, 1))
        m = s.elb['L'].lerp(s.wri['L'], 0.55) + V((-0.06 * k * bulk, 0, 0))
        r.add('Shield.L', m, m + V((0, 0.12 * k, 0)), 'LowerArm.L', (1, 0, 0))
        r.add('Back', (0, -0.15 * k, s.tz(0.42)), (0, -0.15 * k, s.tz(0.55)), 'Chest')
        r.add('Belt', (-0.17 * k * hip, 0, s.tz(0.10)), (-0.17 * k * hip, 0, s.tz(0.22)), 'Hips')
        cz = cape_z or 0.18 * k
        y = -0.15 * k
        pts = [V((0, y, lerp(s.shz - 0.02 * k, cz, t))) for t in (0, 0.33, 0.66, 1.0)]
        for i in range(3):
            r.add('Cape%d' % (i + 1), pts[i], pts[i + 1], 'Chest' if i == 0 else 'Cape%d' % i)
        s.tail = tail
        if tail:
            p = V((0, -0.10 * k, s.hipz + 0.02 * k)); d = V((0, -1, -0.55)).normalized()
            for i in range(4):
                q = p + d * tail / 4
                r.add('Tail%d' % (i + 1), p, q, 'Hips' if i == 0 else 'Tail%d' % i, (0, 0, 1))
                p = q; d = (d + V((0, 0, 0.16))).normalized()
        s.wings = wings
        if wings:
            for n, x in SIDES:
                a0 = V((x * 0.07 * k, -0.10 * k, s.tz(0.46)))
                a1 = a0 + V((x * 0.32, -0.10, 0.20)) * k
                a2 = a1 + V((x * 0.42, -0.05, -0.10)) * k
                r.add('Wing1.' + n, a0, a1, 'Chest', (0, 0, 1))
                r.add('Wing2.' + n, a1, a2, 'Wing1.' + n, (0, 0, 1))
        s.b = Builder(seed)
        s.wt = Chain(r, ['Hips', 'Spine', 'Chest', 'Neck', 'Head'], 0.07 * k)
        s.wa = {n: Chain(r, ['UpperArm.' + n, 'LowerArm.' + n, 'Hand.' + n], 0.035 * k) for n, _ in SIDES}
        s.wl = {n: Chain(r, ['Thigh.' + n, 'Shin.' + n], 0.05 * k) for n, _ in SIDES}
        s.wc = Chain(r, ['Chest', 'Cape1', 'Cape2', 'Cape3'], 0.10 * k)

    # ------------------------------------------------------------ weights
    def wskirt(s, hem, power=0.95):
        k = s.k
        top = s.tz(0.08)

        def fn(p):
            f = smooth((top - p.z) / min(0.24 * k, max(0.01, top - hem))) * power if p.z < top else 0
            right = smooth(p.x / (0.13 * k) + 0.5)
            w = {'Hips': 1 - f, 'Thigh.R': f * right, 'Thigh.L': f * (1 - right)}
            return {a: b for a, b in w.items() if b > 0.01}
        return fn

    # ------------------------------------------------------------ body
    def torso(s, slot=SKIN, fat=1.0, off=0.0, lo=0, hi=99, muscle=0.0, p=2.35, mod=None, n=14, caps=('round', 'round')):
        """Rings from crotch to neck; `off` inflates for clothing layers."""
        k, b, sh, hp = s.k, s.bulk, s.sh, s.hipw
        be = s.belly
        R = [(-0.07, 0.085 * hp, 0.075, 0), (-0.01, 0.135 * hp, 0.098, 0), (0.06, 0.143 * hp, 0.103, 0.0),
             (0.13, 0.130 * hp, 0.094, 0.004), (0.20, 0.122 * lerp(hp, sh, .5), 0.090, 0.006), (0.28, 0.140 * sh, 0.102, 0.008),
             (0.36, 0.160 * sh, 0.115, 0.012), (0.43, 0.170 * sh, 0.116, 0.008), (0.49, 0.158 * sh, 0.100, 0),
             (0.53, 0.115 * sh, 0.082, -0.003), (0.56, 0.066 * lerp(1, sh, .4), 0.062, 0), (0.62, 0.054 * lerp(1, sh, .4), 0.056, 0.006)]
        path, rad = [], []
        bf = lerp(1, b, 0.75)
        for i, (t, rx, ry, y) in enumerate(R):
            if i < lo or i > hi:
                continue
            g = math.exp(-((t - 0.13) / 0.12) ** 2) * be
            o = off if i < 10 else off * 0.6
            path.append((0, (y + g * 0.55) * k, s.tz(t)))
            rad.append(((rx * bf * fat + g * 0.55 + o) * k, (ry * bf * fat + g * 0.8 + o) * k))
        if slot in CLOTHES and mod is None:      # cloth hangs in folds, tighter at the waist
            path, rad = finer(path, rad); n = max(n, 26)
            mod = lambda i, a: 1 + .020 * math.sin(a * 6 + i * .55) + .014 * math.sin(a * 11 - i * .9)
        elif mod is None:
            path, rad = finer(path, rad); n = max(n, 18)
        s.b.tube(path, rad, slot, s.wt, n=n, p=p, mod=mod, caps=caps)
        if muscle:
            for _, x in SIDES:   # pectorals and shoulder blades
                s.b.ball((x * 0.068 * sh * k, 0.085 * bf * k, s.tz(0.42)), (0.072 * sh * k, 0.045 * k * muscle, 0.052 * k), slot, s.wt, 10, 6)
                s.b.ball((x * 0.075 * sh * k, -0.075 * bf * k, s.tz(0.42)), (0.07 * sh * k, 0.045 * k * muscle, 0.08 * k), slot, s.wt, 8, 6)

    @staticmethod
    def _prof(prof, t):
        for i in range(len(prof) - 1):
            if prof[i][0] <= t <= prof[i + 1][0]:
                return lerp(prof[i][1], prof[i + 1][1], (t - prof[i][0]) / (prof[i + 1][0] - prof[i][0]))
        return prof[-1][1]

    def arms(s, slot=SKIN, fat=1.0, off=0.0, t0=0.0, t1=1.0, cuff=0.0, sides='RL', puff=0.0, n=9, muscle=0.0):
        k = s.k
        prof = [(0.0, .058), (0.12, .062), (0.30, .053), (0.46, .042), (0.54, .043), (0.68, .046), (0.84, .037), (1.0, .031)]
        for sd, x in SIDES:
            if sd not in sides:
                continue
            path, rad = [], []
            for t in sorted(set([t0, t1] + [q[0] for q in prof if t0 < q[0] < t1])):
                r = s._prof(prof, t) * s.bulk * fat + off
                r += muscle * 0.012 * (math.exp(-((t - .25) / .1) ** 2) + math.exp(-((t - .66) / .1) ** 2))
                r += puff * math.sin(math.pi * (t - t0) / (t1 - t0))
                path.append(s.sho[sd].lerp(s.elb[sd], t * 2) if t <= 0.5 else s.elb[sd].lerp(s.wri[sd], t * 2 - 1))
                rad.append(r * k)
            if cuff:
                rad[-1] += cuff * k
            path, rad = finer(path, [(r, r) for r in rad])
            m = None
            if slot in CLOTHES:     # creases gather around the elbow and the wrist
                m = lambda i, a, x=x: 1 + .045 * math.sin(i * 2.4 + x * math.cos(a) * 1.6) + .02 * math.sin(a * 5 + i)
            s.b.tube(path, rad, slot, s.wa[sd], n=max(n, 13), mod=m)

    def legpt(s, sd, t):
        x = (1 if sd == 'R' else -1) * s.hipx
        kn = V((x, 0.012 * s.k, s.knee))
        return V((x, 0, s.hipz)).lerp(kn, t * 2) if t <= .5 else kn.lerp(V((x, 0, s.ank)), t * 2 - 1)

    def legs(s, slot=SKIN, fat=1.0, off=0.0, t0=0.0, t1=1.0, n=10, flare=0.0, puff=0.0):
        k = s.k
        prof = [(0.0, .082), (0.12, .082), (0.3, .070), (0.48, .052), (0.56, .052), (0.68, .056), (0.85, .042), (1.0, .036)]
        for sd, x in SIDES:
            path, rad = [], []
            for t in sorted(set([t0, t1] + [q[0] for q in prof if t0 < q[0] < t1])):
                r = s._prof(prof, t) * lerp(1, s.bulk, .8) * fat + off + puff * math.sin(math.pi * (t - t0) / (t1 - t0))
                path.append(s.legpt(sd, t)); rad.append(r * k)
            if flare:
                rad[-1] += flare * k
            path, rad = finer(path, [(r, r) for r in rad])
            m = None
            if slot in CLOTHES:
                m = lambda i, a, x=x: 1 + .035 * math.sin(i * 2.2 + x * math.cos(a) * 1.8) + .02 * math.sin(a * 5 - i)
            s.b.tube(path, rad, slot, s.wl[sd], n=max(n, 13), mod=m)

    def hands(s, slot=SKIN, size=1.0, claws=0, claw_len=0.03):
        k = s.k * size
        for sd, x in SIDES:
            w, d = s.wri[sd], (s.wri[sd] - s.elb[sd]).normalized()
            wf = W('Hand.' + sd)
            f = V((0, 1, 0))
            # palm: thin in X, wide in Y (thumb side forward)
            s.b.tube([w - d * 0.012 * k, w + d * 0.03 * k, w + d * 0.075 * k], [(0.024 * k, 0.028 * k), (0.026 * k, 0.042 * k), (0.022 * k, 0.040 * k)],
                     slot, wf, n=8, p=2.6)
            for i in range(4):  # fingers curl towards the body axis
                o = w + d * 0.078 * k + f * (0.030 - i * 0.021) * k
                m = o + d * 0.032 * k + V((-x * 0.010 * k, 0, 0))
                e = m + d * 0.010 * k + V((-x * 0.034 * k, 0, 0))
                s.b.tube([o, m, e], [0.0125 * k, 0.0125 * k, 0.010 * k], slot, wf, n=6)
                if claws:
                    s.b.cone(e, e + (V((-x * 0.6, 0, 0)) + d * 0.9).normalized() * claw_len * k, 0.009 * k, BONE, wf, n=5)
            o = w + d * 0.022 * k + f * 0.036 * k
            m = o + d * 0.032 * k + f * 0.018 * k + V((-x * 0.012 * k, 0, 0))
            s.b.tube([o, m, m + d * 0.022 * k + V((-x * 0.014 * k, 0, 0))], [0.015 * k, 0.013 * k, 0.010 * k], slot, wf, n=6)
            if claws:
                q = m + d * 0.022 * k
                s.b.cone(q, q + d * claw_len * k, 0.009 * k, BONE, wf, n=5)

    def foot(s, slot=LEATHER, sole=None, size=1.0, toe=1.0, point=0.0, bare=False, claws=False, off=0.0):
        k = s.k
        z = s.fs * size
        for sd, x in SIDES:
            c = x * s.hipx
            wf = W('Foot.' + sd)
            rings = [(-0.055, .030, .030), (-0.04, .038, .048), (0.0, .042, .060), (0.05, .045, .046), (0.10, .048, .034), (0.14 * toe, .040, .026), (0.175 * toe + point, .018, .014)]
            path, rad, fr = [], [], []
            for y, rx, rz in rings:
                h = lerp(1, z, .5)
                path.append((c, y * k * z, max(rz + off * .5, 0.012) * k * h + (0.012 * k if sole is not None else 0) + (point * .25 * k if y > .15 else 0)))
                rad.append(((rx + off) * k * z, (rz + off * .5) * k * h))
                fr.append(((1, 0, 0), (0, 0, 1)))
            s.b.tube(path[::-1], rad[::-1], slot, wf, n=10, frames=fr, p=2.6)   # frames give t = -Y
            if sole is not None:
                s.b.box((c, 0.055 * k * z, 0.009 * k), (0.092 * k * z, 0.235 * k * z * lerp(1, toe, .7), 0.018 * k), sole, wf, bevel=0.5)
            if bare:
                for i in range(4):
                    q = V((c + (i - 1.5) * 0.021 * k * z, (0.155 - abs(i - 1.2) * 0.010) * k * z * toe, 0.016 * k))
                    s.b.ball(q, (0.012 * k * z, 0.024 * k * z, 0.013 * k), slot, wf, 6, 5)
                    if claws:
                        s.b.cone(q + V((0, 0.012 * k * z, 0.003 * k)), q + V((0, 0.048 * k * z, -0.008 * k)), 0.010 * k, BONE, wf, n=5)

    # ------------------------------------------------------------ head
    def hc(s, x=0.0, y=0.0, z=0.0):
        """Point in head space: units of k * head size, origin at skull centre."""
        h = s.k * s.hs
        return V((x * h, 0.012 * s.k + y * h, s.hdz + (0.135 + z) * h))

    def head(s, slot=SKIN, jaw=0.72, chin=0.0, wide=1.0, nose=1.0, eye=(WHITE, DARK), brow=HAIR, ears='human',
             mouth='line', eye_size=1.0, brow_tilt=0.0, long=1.0, brow_ridge=0.0, eye_y=0.0, gaunt=.55, female=False):
        """Sculpted head, dimensions in millimetres of the head's own size. The front
        half of each ring also carries the eyelids, brows and mouth."""
        b, w = s.b, W('Head')
        mm = s.k * s.hs / 1000
        origin = s.hc()

        def pt(x, y, z):
            return origin + V((x * wide, y, z * long)) * mm

        def stroke(points, radii, sl, shade=1):
            b.tube([pt(*p) for p in points], [r * mm for r in radii], sl, w, n=7, shade=shade, ref=(0, 1, 0))
        # height, half width, front, back
        rings = [(-124, 25, 81, -8), (-118, 39, 91, -9),
                 (-108, 49 if female else 59, 96, -13),
                 (-85, 66 if female else 78, 93, -48), (-68, 74 if female else 81, 97, -69),
                 (-52, 80, 98, -84), (-42, 82.5, 98, -91), (-36, 84, 98, -95),
                 (-31, 85.3, 98, -98), (-26, 86.5, 98, -102), (-12, 89, 99, -109),
                 (5, 88, 96, -113), (21, 87, 101, -114), (44, 88, 99, -110),
                 (70, 85, 93, -98), (94, 74, 76, -84), (116, 53, 48, -62), (130, 20, 18, -31)]
        low = lambda z: smooth(-z / 100)
        rings = [(z, a * (1 + (jaw / .74 - 1) * .7 * low(z)), f + chin * 900 * low(z), r) for z, a, f, r in rings]

        def depth(x, z):
            for a, c in zip(rings, rings[1:]):
                if z <= c[0]:
                    t = (z - a[0]) / (c[0] - a[0])
                    width, front = (lerp(a[j], c[j], t) for j in (1, 2))
                    recess = (5 + 5 * gaunt) * math.exp(-((abs(x) - 36) / 21) ** 2 - ((z - 6) / 13) ** 2)
                    recess += 13 * gaunt * math.exp(-((abs(x) - 57) / 17) ** 2 - ((z + 52) / 20) ** 2)
                    bone = 6 * gaunt * math.exp(-((abs(x) - 58) / 15) ** 2 - ((z + 17) / 9) ** 2)
                    bone += 9 * brow_ridge * math.exp(-(x / 62) ** 4 - ((z - 24) / 11) ** 2)
                    ridge = max(0, min(1, (26 - z) / 57, (z + 46) / 12))
                    tip = max(.12, nose) * ((19 if female else 23) * ridge * math.exp(-(x / (12 * max(.9, nose ** .4 if nose else .9))) ** 2) + 6 * math.exp(-((abs(x) - 12) / 6) ** 2 - ((z + 36) / 5) ** 2))
                    return tip + bone + front * max(0, 1 - (abs(x) / width) ** 2.35) ** .5 - recess
            return 0
        count = 56
        verts, faces = [], []
        for i, (z, width, front, back) in enumerate(rings):
            for j in range(count):
                angle = j * math.tau / count
                if j < count // 2:
                    angle += .20 * math.sin(2 * angle)
                x = width * math.cos(angle)
                y = depth(x, z) if j <= count // 2 else -back * math.sin(angle)
                verts.append(pt(x, y, z))
                if i:
                    u, v = i * count + j, i * count + (j + 1) % count
                    faces.append((u - count, v - count, v, u))
        faces.extend([list(reversed(range(count))), list(range(len(verts) - count, len(verts)))])
        b.add(verts, faces, slot, w)

        def line(points, radii, sl, offset=1, shade=1):
            stroke([(x, depth(x, z) + offset, z) for x, z in points], radii, sl, shade)
        for sign in (-1, 1):
            if ears == 'human':
                b.ball(pt(88 * sign, 0, -13), (14 * mm, 17 * mm, 31 * mm), slot, w, 10, 7)
                stroke([(96 * sign, 10, -20), (97 * sign, 14, 0), (91 * sign, 14, 5), (85 * sign, 14, -6)], [2, 4, 4, 1], slot, .57)
            elif ears == 'elf':
                b.tube([pt(84 * sign, 4, -12), pt(104 * sign, -14, 16), pt(126 * sign, -52, 60)],
                       [(20 * mm, 9 * mm), (22 * mm, 8 * mm), (3 * mm, 3 * mm)], slot, w, n=7, ref=(0, 1, 0))
            if eye:
                def lid(t, v):      # almond patch, the iris is clipped by both lids
                    x = sign * (35 + 17 * eye_size * t)
                    z = 4 + 2 * t + (1 - t * t) * lerp(-4.5, 7 if female else 6, v) * eye_size
                    return pt(x, depth(x, z) + eye_y * 1000 + 1.3 + 3 * (1 - t * t) * math.sin(v * math.pi), z)
                grid = [lid(i / 6 - 1, j / 4) for j in range(5) for i in range(13)]
                quads = [(i, i + 1, i + 14, i + 13) for i in range(52) if i % 13 < 12]
                iris = eye[1] if eye[1] is not None else eye[0]
                b.add(grid, [q[::-1] if sign > 0 else q for q in quads],
                      lambda i: iris if i % 12 in range(4, 8) else eye[0], w, .72 if eye[0] == WHITE else 1)
                b.tube([lid(t, 1) for t in (-1, -.6, 0, .55, 1, 1.15)], [r * mm for r in (.6, 1.6, 2, 2, 1.5, .2)], DARK, w, n=6)
            if brow is not None:
                points = [(11, 20), (22, 22), (42, 28), (53, 29), (69, 21)]
                line([(sign * x, z + (3 if female else 0) + brow_tilt * .16 * (x - 40) / 30) for x, z in points],
                     [1, 4, 4, 3, .4] if female else [2, 6, 6, 4, 1], brow, 2, .55)
            if nose:
                b.ball(pt(sign * 10, 104 + 4 * nose, -39), (4 * mm, 3 * mm, 2 * mm), slot, w, 8, 5, shade=.25)
        if mouth == 'line':
            lip = [(-30, -66), (-17, -65), (-7, -63), (0, -64), (7, -63), (17, -65), (30, -66)]
            line(lip, [.4, 3, 4, 3, 4, 3, .4], slot, .7, .62)
            line([(-23, -68), (0, -71), (23, -68)], [1, 4, 1], slot, .6, .7)
            line([(x, z - 3) for x, z in lip], [.5, 1, 1, 1, 1, 1, .5], DARK, 3.6)
        s.face = (pt, line, stroke)
        return s.k * s.hs

    def beard(s, slot=HAIR, length=0.12, width=1.0, seed=0):
        h, wh = s.k * s.hs, W('Head')

        def fn(u, v):
            a = u * 1.25
            taper = lerp(1, 0.35, v ** 1.3)
            rag = 0.018 * math.sin(u * 13 + seed) * v
            return s.hc(math.sin(a) * 0.092 * width * taper, 0.012 + math.cos(a) * 0.094 + v * 0.018,
                        -0.040 + 0.055 * abs(u) ** 2 * (1 - v) - v * (length * (1 - .45 * abs(u)) + rag))
        s.b.sheet(fn, 9, 6, slot, wh, thick=0.030 * h)
        s.b.box(s.hc(0, 0.104, -0.052), (0.066 * h, 0.020 * h, 0.016 * h), slot, wh, bevel=.45)

    def hood(s, slot=ACCENT, inner=DARK, size=1.0, point=0.10, fwd=0.0, wf=None):
        h = s.k * s.hs * size
        c = s.hc(0, 0, 0)
        R = [(0.00, .098, .138, 0), (0.094, .106, .150, 0), (0.108, .120, .164, 0), (0.060, .136, .176, 0), (-0.02, .142, .180, 0),
             (-0.09, .124, .160, -.012), (-0.145, .088, .118, -.034), (-0.185, .036, .055, -.066)]
        path = [c + V((0, (y + (fwd if i in (1, 2) else fwd * .5 if i == 3 else 0)) * h, dz * h)) for i, (y, _, _, dz) in enumerate(R)]

        def mod(i, a):
            up = max(0.0, math.sin(a))
            y = 0.028 * math.sin(a) if i in (1, 2, 3) else 0
            return (1 + point * up ** 8, (0, y * h, 0))
        s.b.tube(path, [(rx * h, rz * h) for _, rx, rz, _ in R], lambda i, j: inner if i < 1 else slot, wf or W('Head'), n=16,
                 frames=[((1, 0, 0), (0, 0, 1))] * len(R), caps=(None, 'round'), mod=mod)

    def cowl(s, slot=ACCENT, size=1.0, t=0.045, z=0.0, lump=.16):
        k = s.k
        wf = mixw(W('Chest'), W('Neck'), lambda p: 0.35)
        s.b.torus((0, 0.012 * k, s.shz + (0.018 + z) * k), 0.092 * size * k, 0.085 * size * k, t * k, slot, wf, seg=16, n=7, tz=t * .85 * k, tilt=-10, lump=lump)
        s.b.torus((0, 0.006 * k, s.shz + (0.060 + z) * k), 0.074 * size * k, 0.074 * size * k, t * .72 * k, slot, wf, seg=14, n=6, tilt=-6, lump=lump)

    # ------------------------------------------------------------ clothing
    def skirt(s, slot=CLOTH, hem=0.45, flare=0.06, top=0.12, off=0.022, ragged=0.0, folds=0.03, front_open=0.0, n=40, trim=None, power=.95, seed=0):
        """Closed skirt from the waist down to z = hem * hip height."""
        k = s.k
        zt, zb = s.tz(top), s.hipz * hem
        bf = lerp(1, s.bulk, .75)
        rx0, ry0 = (0.132 * s.hipw * bf + s.belly * .5 + off) * k, (0.095 * bf + s.belly * .7 + off) * k
        levels = 8
        ragged = max(ragged, .012); folds *= 1.5
        path, rad = [], []
        for i in range(levels):
            t = i / (levels - 1)
            f = flare * k * t ** 0.8 + 0.02 * k * math.sin(math.pi * min(1, t * 2))
            path.append((0, s.belly * .4 * k * (1 - t), lerp(zt, zb, t))); rad.append((rx0 + f, ry0 + f * 1.05))
        for i in (levels - 1, levels - 2, 1):   # inside
            path.append((path[i][0], path[i][1], path[i][2] + (0.006 * k if i == levels - 1 else 0))); rad.append((rad[i][0] - 0.013 * k, rad[i][1] - 0.013 * k))
        rng = random.Random(seed)
        jag = [rng.uniform(-1, 1) for _ in range(n)]

        def mod(i, a):
            lv = i if i < levels else {levels: levels - 1, levels + 1: levels - 2, levels + 2: 1}[i]
            t = lv / (levels - 1)
            j = int(round(a / (2 * math.pi) * n)) % n
            kk = 1 + folds * (math.sin(a * 7 + math.sin(a * 2) * 1.5) + .5 * math.sin(a * 13 + t * 2)) * t * 1.3
            if front_open and math.sin(a) < 0:      # local -Y is the front here
                kk *= 1 - front_open * max(0, -math.sin(a)) ** 14 * t
            dz = ragged * k * (jag[j] + (0.6 if j % 2 else -0.6)) if ragged and lv == levels - 1 else 0
            return (kk, (0, 0, dz))
        # frames: side +X, up -Y gives t = -Z (downwards)
        s.b.tube(path, rad, (lambda i, j: trim if trim is not None and i == levels - 2 else slot), s.wskirt(zb, power), n=n,
                 frames=[((1, 0, 0), (0, -1, 0))] * len(path), mod=mod, caps=(None, None))

    def cape(s, slot=ACCENT, top=0.0, bottom=0.18, wrap=70, wide=1.0, ragged=0.05, seed=3, inner=None, folds=0.018, depth=1.0, collar=1.0, nu=17, nv=9):
        k = s.k
        zt, zb = s.shz + top * k, bottom * s.hipz
        rng = random.Random(seed)
        jag = [rng.uniform(0, 1) for _ in range(nu)]
        w0 = math.radians(wrap)

        def fn(u, v):
            i = int(round((u + 1) / 2 * (nu - 1)))
            t = v * (1 - ragged * jag[i] * (1.7 if i % 2 else 0.5))
            q = smooth(min(1, v * 5))
            rx = lerp(0.075 * collar, 0.205 * s.sh * lerp(1, s.bulk, .6), q) + 0.055 * wide * t
            ry = lerp(0.078, 0.140 * lerp(1, s.bulk, .6), q) + 0.10 * depth * t
            a = u * lerp(w0, w0 * 0.92, v)
            rip = folds * math.sin(u * 14 + 0.6) * smooth(v * 2)
            z = lerp(zt + 0.035 * k * (1 - q), zb, t) - (0.03 * k * (abs(u) ** 2) * q)
            return ((rx + rip) * math.sin(a) * k, -(ry + rip) * math.cos(a) * k, z)
        s.b.sheet(fn, nu, nv, slot if inner is None else inner, s.wc, thick=0.014 * k, inner=None if inner is None else slot)

    def scarf_tails(s, slot=ACCENT, length=0.85):
        """Two torn cloth strips trailing from the shoulder, on the cape bones."""
        k = s.k
        for q, (x0, dx, wd, ln) in enumerate(((-0.07, -0.10, 0.075, length), (0.03, 0.02, 0.060, length * .78))):
            def fn(u, v):
                w = wd * (0.75 + 0.5 * math.sin(v * 2.6 + q)) * (1 if v < .92 else .55 + .3 * u)
                return ((x0 + dx * v + u * w + .012 * math.sin(v * 9 + q * 2)) * k, (-0.115 - 0.075 * v - q * .018 - .012 * math.sin(v * 7 + u)) * k,
                        s.shz + (0.03 - v * ln + 0.05 * v * u * (1 if q else -1) * (1 if v > .9 else .3)) * k)
            s.b.sheet(fn, 5, 11, slot, s.wc, thick=0.012 * k)

    def belt(s, slot=LEATHER, t=0.115, w=0.042, off=0.028, buckle=GOLD):
        k = s.k
        bf = lerp(1, s.bulk, .75)
        rx = (0.132 * s.hipw * bf + s.belly * .52 + off) * k
        ry = (0.096 * bf + s.belly * .76 + off) * k
        y = s.belly * .52 * k
        s.b.tube([(0, y, s.tz(t) - w * k / 2), (0, y, s.tz(t) - w * k * .3), (0, y, s.tz(t) + w * k * .3), (0, y, s.tz(t) + w * k / 2)],
                 [(rx - .008 * k, ry - .008 * k), (rx, ry), (rx, ry), (rx - .008 * k, ry - .008 * k)], slot, s.wt, n=18, p=2.35, caps=(None, None))
        if buckle is not None:
            s.b.box((0, y + ry, s.tz(t)), (w * 1.25 * k, 0.014 * k, w * 1.2 * k), buckle, W('Hips'), bevel=.3)
            s.b.box((0, y + ry + .004 * k, s.tz(t)), (w * .7 * k, 0.014 * k, w * .65 * k), slot, W('Hips'), bevel=.3)
            # the loose end hangs down
            s.b.sheet(lambda u, v: ((.045 + .012 * math.sin(v * 2.5) + u * w * .36 * (1 if v < .95 else .4)) * k, y + ry + (.012 + .022 * v) * k, s.tz(t) - v * .21 * k), 3, 7, slot, s.wskirt(s.tz(t) - .3 * k, .7), thick=.008 * k)

    def strap(s, slot=LEATHER, side=1, off=0.020, w=0.035, buckle=METAL, z0=.50, z1=.15):
        """Diagonal chest strap around the torso (front and back)."""
        k = s.k
        bf = lerp(1, s.bulk, .75)

        def fn(u, v):
            a = v * 2 * math.pi
            q = (1 - math.cos(a)) / 2
            t = lerp(z0, z1, q)
            rx = (lerp(0.150, 0.128, q) * s.sh * bf + off) * k
            ry = (lerp(0.105, 0.098, q) * bf + off + .012 * math.sin(math.pi * t / .6)) * k
            return (side * rx * math.cos(a) * .92, ry * math.sin(a) + 0.006 * k, s.tz(t) + u * w * k * .5)
        s.b.sheet(fn, 3, 25, slot, s.wt, thick=0.012 * k)
        if buckle is not None:
            s.b.box((side * 0.03 * k, (0.118 * bf + off) * k, s.tz(.34)), (w * 1.3 * k, .016 * k, w * 1.2 * k), buckle, W('Chest'), bevel=.3,
                    rot=Matrix.Rotation(math.radians(side * 50), 3, 'Y'))

    def bracers(s, slot=LEATHER, t0=0.60, t1=0.95, off=0.014, trim=None, spikes=0, sides='RL'):
        k = s.k
        for sd, x in SIDES:
            if sd not in sides:
                continue
            a, b = s.elb[sd].lerp(s.wri[sd], t0 * 2 - 1), s.elb[sd].lerp(s.wri[sd], t1 * 2 - 1)
            r0, r1 = (0.047 * s.bulk + off) * k, (0.036 * s.bulk + off) * k
            P = [a, a.lerp(b, .12), a.lerp(b, .5), a.lerp(b, .88), b]
            s.b.tube(P, [r0 * 1.10, r0 * 1.02, (r0 + r1) / 2, r1, r1 * 1.12], (lambda i, j: trim if trim is not None and i in (0, 3) else slot), s.wa[sd], n=9, caps=('flat', 'flat'))
            for i in range(spikes):
                q = a.lerp(b, .1 + .28 * i)
                s.b.cone(q + V((x * r0 * .7, -r0 * .4, 0)), q + V((x * (r0 + .035 * k), -.02 * k, .045 * k)), .02 * k, slot, s.wa[sd], n=4)

    def boots(s, slot=LEATHER2, t0=0.62, off=0.012, cuff=None, sole=DARK, point=0.0, foot=True):
        k = s.k
        s.legs(slot, off=off, t0=t0, t1=1.0)
        if cuff is not None:
            for sd, x in SIDES:
                z = lerp(s.knee, s.ank, t0 * 2 - 1)
                r = (0.056 * lerp(1, s.bulk, .8) + off) * k
                s.b.tube([(x * s.hipx, 0, z - .075 * k), (x * s.hipx, 0, z - .06 * k), (x * s.hipx, 0, z + .01 * k), (x * s.hipx, 0, z + .018 * k)],
                         [r * 1.12, r * 1.34, r * 1.16, r * .9], cuff, W('Shin.' + sd), n=10, caps=(None, None))
        r = lambda t: (s._prof([(.48, .052), (.56, .052), (.68, .056), (.85, .042), (1.0, .036)], t) * lerp(1, s.bulk, .8) + off + .004) * k
        for sd, x in SIDES:     # straps with buckles
            for t in (.80, .92):
                if t > t0 + .06:
                    c = s.legpt(sd, t)
                    s.b.torus(c, r(t), r(t), .006 * k, LEATHER if slot != LEATHER else LEATHER2, W('Shin.' + sd), seg=14, n=5, tz=.013 * k, tilt=6)
                    s.b.box(c + V((x * r(t) * .75, r(t) * .75, 0)), (.022 * k, .022 * k, .028 * k), METAL, W('Shin.' + sd), bevel=.3)
        if foot:
            s.foot(slot, sole, point=point, off=.004)

    def lames(s, a, b, r, n, slot, wf, flare=1.12, spike=0.0, ref=(1, 0, 0), seg=9):
        """Overlapping armour rings from a to b (pauldrons, greaves, tassets)."""
        a, b = V(a), V(b)
        for i in range(n):
            t0, t1 = i / n, (i + 1.25) / n
            r0, r1 = lerp(r[0], r[1], i / max(1, n)), lerp(r[0], r[1], (i + 1) / max(1, n))
            P = [a.lerp(b, t0), a.lerp(b, (t0 + t1) / 2), a.lerp(b, min(1.05, t1))]
            m = (lambda q, an: 1 + spike * max(0, math.sin(an)) ** 6 * (1 if q == 2 else .5)) if spike else None
            s.b.tube(P, [r0 * .92, (r0 + r1) / 2 * 1.04, r1 * flare], slot, wf, n=seg, caps=('round', 'flat'), dome=.35, mod=m, ref=ref)

    # ------------------------------------------------------------ poses
    def neutral(s):
        return dict(hip=(0, 0, 0), hr=(0, 0, 0), sp=(0, 0, 0), ch=(0, 0, 0), nk=(0, 0, 0), hd=(0, 0, 0),
                    fL=(0, 0, 0), fR=(0, 0, 0), tL=0.0, tR=0.0, yL=6.0, yR=-6.0, kL=(-.12, 1, 0), kR=(.12, 1, 0),
                    lf=0.0, gL=(0, 5, 0), gR=(0, 5, 0),
                    hL=s.A('L', 4, 9, 14), hR=s.A('R', 4, 9, 14), dL=(0, 1, 0, 0, 0, -1, 0), dR=(0, 1, 0, 0, 0, -1, 0),
                    two=0.0, gr=-0.17, cp=(0, 0, 0), cs=0.0, jaw=0.0, tl=(0, 0), wg=(0, 0))

    def pose(s, base=None, **kw):
        p = dict(base or s.neutral())
        p.update(kw)
        return p

    def A(s, side, swing, out, flex, tw=0):
        """Arm by angles -> (hand x,y,z, pole x,y,z) in chest space (k units)."""
        x = 1 if side == 'R' else -1
        up = Matrix.Rotation(math.radians(swing), 3, 'X') @ Matrix.Rotation(math.radians(-x * out), 3, 'Y')
        ud = up @ V((0, 0, -1))
        fd = up @ (Matrix.Rotation(math.radians(x * tw), 3, 'Z') @ (Matrix.Rotation(math.radians(flex), 3, 'X') @ V((0, 0, -1))))
        p = ud * (s.la / s.k) + fd * (s.lf / s.k) + V((x * s.shx / s.k, 0, -0.035))
        pole = (ud - fd)
        pole = pole.normalized() if pole.length > .05 else up @ V((0, -1, 0))
        return tuple(p) + tuple(pole)

    def solve(s, p):
        k, S = s.k, Solver(s.rig)
        T = lambda b, r, off=None: S.fk(b, -r[0], r[1], r[2], off)
        hu = s.hunch
        T('Hips', p['hr'], V(p['hip']) * k)
        T('Spine', (p['sp'][0] + hu * .45, p['sp'][1], p['sp'][2]))
        T('Chest', (p['ch'][0] + hu * .55, p['ch'][1], p['ch'][2]))
        T('Neck', (p['nk'][0] - hu * .35, p['nk'][1], p['nk'][2]))
        T('Head', (p['hd'][0] - hu * .55, p['hd'][1], p['hd'][2]))
        S.fk('Jaw', -p['jaw'])
        F = S.R['Chest'] @ Matrix.Rotation(math.radians(hu * .8), 3, 'X')
        O = S.P['Chest'] + S.R['Chest'] @ (V((0, 0, s.shz)) - s.rig.bones['Chest'][0])
        # hands
        dirs = {}
        for sd in 'RL':
            q = p['d' + sd]
            dirs[sd] = (V(q[0:3]), V(q[3:6]), q[6])
        if p['two'] > 0:
            d = dirs['R'][0].normalized()
            hl = V(p['hL'][:3]).lerp(V(p['hR'][:3]) + d * p['gr'], p['two'])
            p = dict(p); p['hL'] = tuple(hl) + tuple(p['hL'][3:])
            dirs['L'] = (dirs['L'][0].lerp(d, p['two']), dirs['L'][1].lerp(dirs['R'][1], p['two']), max(p['two'], dirs['L'][2]))
        for sd, x in SIDES:
            a, b, h = 'UpperArm.' + sd, 'LowerArm.' + sd, 'Hand.' + sd
            d, e, w = dirs[sd]
            Rw = rot_between(V((0, 1, 0)), V((0, 0, -1)), F @ d, F @ e) if w > 0.001 else None
            tgt = O + F @ (V(p['h' + sd][:3]) * k)
            d0 = s.elb[sd] - s.sho[sd]
            S.ik2(a, b, tgt, F @ V(p['h' + sd][3:6]), d0.cross(V((0, -1, 0))))
            S.fk(h, 0, 0, 0)
            if Rw is not None:
                S.R[h] = S.R[h].to_quaternion().slerp(Rw.to_quaternion(), min(1, w)).to_matrix()
        # legs
        for sd, x in SIDES:
            a, b, f = 'Thigh.' + sd, 'Shin.' + sd, 'Foot.' + sd
            pitch, yaw = p['t' + sd], p['y' + sd]
            Ry = Matrix.Rotation(math.radians(yaw), 3, 'Z')
            Rf = Ry @ Matrix.Rotation(math.radians(pitch), 3, 'X')
            piv = V((0, 0.10 * k * s.fs, -s.ank)) if pitch < 0 else V((0, -0.045 * k * s.fs, -s.ank))
            tgt = V((x * s.hipx, 0, s.ank)) + V(p['f' + sd]) * k + Ry @ piv - Rf @ piv
            pole = V(p['k' + sd])
            if p['lf'] > 0:
                g = p['g' + sd]   # (hip swing, knee flex, toe point), body space
                RH = S.R['Hips']
                hp = S.P['Hips'] + RH @ (V((x * s.hipx, 0, s.hipz)) - s.rig.bones['Hips'][0])
                th = RH @ Matrix.Rotation(math.radians(g[0]), 3, 'X') @ Matrix.Rotation(math.radians(-x * 6), 3, 'Y')
                sh = th @ Matrix.Rotation(math.radians(-g[1]), 3, 'X')
                t2 = hp + th @ V((0, 0, s.knee - s.hipz)) + sh @ V((0, 0, s.ank - s.knee))
                tgt = tgt.lerp(t2, p['lf'])
                pole = pole.lerp(th @ V((0, 1, 0)), p['lf'])
                Rf = Rf.to_quaternion().slerp((sh @ Matrix.Rotation(math.radians(-g[2]), 3, 'X')).to_quaternion(), p['lf']).to_matrix()
            S.ik2(a, b, tgt, pole, V((0, 0, -1)).cross(V((0, 1, 0))))
            S.world(f, Rf)
        c = p['cp']
        for i in range(3):
            S.fk('Cape%d' % (i + 1), -c[i] + (hu * .8 if i == 0 else 0), p['cs'], 0)
        if s.tail:
            for i in range(4):
                S.fk('Tail%d' % (i + 1), p['tl'][0] * .5, 0, p['tl'][1] * (.6 + .3 * i))
        if s.wings:
            for n, x in SIDES:
                S.fk('Wing1.' + n, 0, -x * p['wg'][0], 0)
                S.fk('Wing2.' + n, 0, -x * p['wg'][1], 0)
        return S.finish()

    # ------------------------------------------------------------ clips
    def clips(s, only=None, hover=False, idle='idle', gait=1.0, flap=False):
        """Bakes the full set. Returns reference speeds for the walk/run clips."""
        P, A, pi = s.pose, s.A, math.pi
        N = s.neutral()
        L = s.leglen / s.k
        out = {}

        def add(name, length, fn, loop=False):
            if only and name not in only:
                return
            def wrapped(t):
                p = fn(t)
                if flap and name not in ('death',):
                    w = 2 * pi * t / (length / max(1, round(length / .5)))
                    p = dict(p); p['wg'] = (8 + 34 * math.sin(w), 4 + 26 * math.sin(w - 1.0))
                return s.solve(p)
            bake(s.rig, name, length, wrapped, loop)

        def breathe(p, t, T, amt=1.0):
            b = math.sin(2 * pi * t / T)
            p = dict(p)
            p['hip'] = (p['hip'][0], p['hip'][1], p['hip'][2] - .006 * amt * (1 + b))
            p['ch'] = (p['ch'][0] - 1.6 * amt * b, p['ch'][1], p['ch'][2])
            p['hd'] = (p['hd'][0] + 1.2 * amt * b, p['hd'][1], p['hd'][2] + 3 * amt * math.sin(2 * pi * t / T + 1))
            for h in ('hL', 'hR'):
                q = p[h]; p[h] = (q[0], q[1], q[2] + .007 * amt * b) + tuple(q[3:])
            p['cp'] = (p['cp'][0] + 1.5 * b, p['cp'][1] + 2 * math.sin(2 * pi * t / T - .8), p['cp'][2] + 3 * math.sin(2 * pi * t / T - 1.6))
            p['tl'] = (p['tl'][0] + 2 * b, p['tl'][1] + 9 * math.sin(2 * pi * t / T))
            return p

        if hover:   # legless spirits: float, no gait
            N = P(N, hip=(0, 0, 0.10), hL=A('L', 25, 16, 45), hR=A('R', 25, 16, 45), cp=(4, 6, 8))
        stand = P(N, fL=(-.02, .03, 0), fR=(.02, -.03, 0), hip=(0, 0, -.012 + N['hip'][2]))
        guard = P(N, hip=(0, 0, -.07), hr=(3, 0, -14), sp=(3, 0, -4), ch=(4, 0, -6), hd=(-5, 0, 20),
                  fL=(-.05, .17, 0), fR=(.06, -.15, 0), yL=2, yR=-32, kR=(.45, 1, 0),
                  hR=(.27, .17, -.33, .55, -.6, -.6), hL=(-.20, .27, -.24, -.6, -.4, -.7),
                  dR=(-.10, .72, .69, 0, .69, -.72, 1), cp=(4, 3, 2))
        if hover:
            guard = P(N, hip=(0, .02, .08), hr=(8, 0, 0), hL=A('L', 60, 14, 45), hR=A('R', 60, 14, 45), cp=(8, 8, 8))

        def fl(p, t, T):
            if hover:
                p = dict(p); p['hip'] = (p['hip'][0], p['hip'][1], p['hip'][2] + .035 * math.sin(2 * pi * t / T))
            return p
        if idle == 'idle_staff':    # leaning on a tall staff
            st = P(stand, hR=(.30, .26, -.20, .8, -.3, -.5), dR=(0, 0, 1, 0, 1, 0, 1), hd=(2, 0, 4), sp=(3, 0, 0))
        elif idle == 'idle_book':   # both hands hold an open book
            st = P(stand, hR=(.17, .34, -.17, .8, -.2, -.5), hL=(-.17, .34, -.17, -.8, -.2, -.5), hd=(9, 0, 0), nk=(6, 0, 0),
                   dR=(0, .35, .94, -1, 0, 0, 1), dL=(0, .35, .94, 1, 0, 0, 1))
        else:
            st = stand
        add('idle', 3.0, lambda t: fl(breathe(st, t, 3.0), t, 3.0), True)
        add('combat_idle', 1.6, lambda t: fl(breathe(guard, t, 1.6, 1.3), t, 1.6), True)

        # ---- locomotion
        def gaitf(cycle, duty, stride, lift, bob, lean, armsw, flex, twist, drop, cape, run):
            def leg(ph):
                ph %= 1.0
                if ph < duty:
                    u = ph / duty
                    y = lerp(stride, -stride, u)
                    pitch = lerp(16 if not run else 6, 0, smooth(u * 5)) if u < .2 else -(42 if run else 34) * smooth((u - .55) / .45)
                    return (y, 0.0, pitch)
                u = (ph - duty) / (1 - duty)
                y = lerp(-stride, stride, smooth(u) * .85 + u * .15)
                z = lift * math.sin(pi * min(1, u ** .8)) + (.10 if run else 0) * math.sin(pi * u) * (1 - u)
                pitch = lerp(-(60 if run else 40), 16 if not run else 6, smooth(u * 1.15))
                return (y, z, pitch)

            def fn(t):
                ph = t / cycle
                a, b = leg(ph), leg(ph + .5)
                sn = math.cos(2 * pi * ph)      # +1: right leg ahead
                bo = math.cos(4 * pi * (ph - duty * .5))
                sw = armsw * sn
                lag = math.cos(4 * pi * ph - 1.2)
                return P(N, hip=(.012 * math.sin(2 * pi * ph) * (0 if run else 1), 0, -drop - bob * bo), hr=(lean * .45, 2.5 * math.sin(2 * pi * ph), twist * sn),
                         sp=(lean * .3, 0, -twist * .8 * sn), ch=(lean * .25, 0, -twist * 1.1 * sn), hd=(-lean * .6, 0, twist * .8 * sn),
                         fR=(-.02, a[0], a[1]), tR=a[2], fL=(.02, b[0], b[1]), tL=b[2], yL=2, yR=-2,
                         hR=A('R', -sw + (8 if run else 2), 11, flex - (0 if not run else 14 * sn), 12 if run else 0),
                         hL=A('L', sw + (8 if run else 2), 11, flex + (0 if not run else 14 * sn), 12 if run else 0),
                         cp=(cape[0] + 3 * lag, cape[1] + 4 * lag, cape[2] + 7 * lag), cs=2.5 * sn, tl=(0, 14 * sn))
            return fn
        if hover:
            for name, T, ln in (('walk', 1.6, 12), ('run', 1.0, 26)):
                add(name, T, lambda t, T=T, ln=ln: P(N, hip=(0, 0, .10 + .03 * math.sin(2 * pi * t / T)), hr=(ln, 0, 0), sp=(ln * .3, 0, 0), hd=(-ln, 0, 0),
                    hL=A('L', 60 + 6 * math.sin(2 * pi * t / T), 16, 30), hR=A('R', 60 - 6 * math.sin(2 * pi * t / T), 16, 30), cp=(ln, ln * 1.1, ln * .8 + 6 * math.sin(2 * pi * t / T))), True)
            out['walk'], out['run'] = 1.5, 4.0
        else:
            sw = .34 * L / .85 * gait
            add('walk', .95, gaitf(.95, .60, sw, .075, .016, 4, 26, 16, 8, .035, (7, 5, 4), False), True)
            out['walk'] = round(2 * sw * s.k / (.60 * .95), 3)
            sr = .47 * L / .85 * gait
            add('run', .60, gaitf(.60, .36, sr, .20, .028, 17, 46, 82, 13, .075, (34, 14, 9), True), True)
            out['run'] = round(2 * sr * s.k / (.36 * .60), 3)

        # ---- attacks (strike lands at ~0.25 s)
        g = guard
        step = dict(fL=(-.05, .30, 0), fR=(.06, -.20, 0))
        zz = .1 if hover else 0
        add('attack_slash', .75, keyed([
            (0, g),
            (.17, P(g, hip=(.02, -.04, -.08), hr=(-2, 0, -26), sp=(-4, 0, -16), ch=(-6, 6, -24), hd=(0, 0, 56),
                    hR=(.33, -.06, .12, .8, -.5, .1), dR=(.35, -.55, .75, -.3, .7, .6, 1), hL=(-.12, .34, -.16, -.7, -.3, -.6), cp=(0, 2, 2)), 'out'),
            (.25, P(g, hip=(0, .08, -.11), hr=(8, 0, 6), sp=(8, 0, 6), ch=(10, 0, 10), hd=(-10, 0, -14),
                    hR=(.12, .50, -.08, .7, -.4, -.5), dR=(.25, .95, .1, -.95, .25, -.2, 1), hL=(-.30, .06, -.28, -.6, -.7, -.3), cp=(16, 8, 4), **step), 'in'),
            (.33, P(g, hip=(-.01, .10, -.12), hr=(9, 0, 18), sp=(9, 0, 14), ch=(12, -5, 24), hd=(-12, 0, -44),
                    hR=(-.18, .36, -.33, .5, -.2, -.8), dR=(-.90, .30, -.32, -.3, -.92, -.1, 1), hL=(-.33, -.06, -.30, -.5, -.8, -.3), cp=(18, 14, 8), **step), 'out'),
            (.45, P(g, hip=(-.01, .09, -.11), hr=(8, 0, 19), sp=(8, 0, 15), ch=(11, -5, 26), hd=(-11, 0, -48),
                    hR=(-.21, .32, -.35, .5, -.2, -.8), dR=(-.95, .10, -.3, -.1, -.98, -.1, 1), hL=(-.33, -.07, -.30, -.5, -.8, -.3), cp=(8, 12, 10), **step)),
            (.75, g)]))
        add('attack_slash2', .72, keyed([
            (0, g),
            (.17, P(g, hip=(0, -.03, -.08), hr=(2, 0, 16), sp=(2, 0, 16), ch=(4, -6, 24), hd=(-4, 0, -46),
                    hR=(-.24, .22, .02, .7, .2, -.5), dR=(-.75, -.45, .5, .5, -.2, .6, 1), hL=(-.30, .02, -.30, -.6, -.7, -.3)), 'out'),
            (.25, P(g, hip=(0, .08, -.10), hr=(7, 0, -6), sp=(6, 0, -6), ch=(8, 0, -8), hd=(-8, 0, 16),
                    hR=(.10, .52, -.10, .7, -.3, -.5), dR=(-.1, .98, .1, .98, .1, -.1, 1), cp=(14, 8, 4), **step), 'in'),
            (.34, P(g, hip=(.02, .08, -.11), hr=(6, 0, -24), sp=(6, 0, -16), ch=(8, 6, -26), hd=(-8, 0, 56),
                    hR=(.46, .22, -.14, .5, -.7, -.4), dR=(.92, .15, .2, .15, -.97, .1, 1), hL=(-.18, .32, -.24, -.6, -.4, -.6), cp=(16, 14, 8), **step), 'out'),
            (.44, P(g, hip=(.02, .07, -.10), hr=(6, 0, -25), sp=(6, 0, -17), ch=(8, 6, -28), hd=(-8, 0, 58),
                    hR=(.46, .16, -.16, .5, -.7, -.4), dR=(.95, -.05, .2, 0, -.97, .1, 1), cp=(8, 12, 10), **step)),
            (.72, g)]))
        g2 = P(g, hR=(.14, .24, -.34, .7, -.5, -.6), dR=(-.25, .62, .74, 0, .74, -.62, 1), two=1.0)
        add('combat_idle_2h', 1.6, lambda t: fl(breathe(g2, t, 1.6, 1.3), t, 1.6), True)
        add('attack_heavy', .95, keyed([
            (0, g2),
            (.24, P(g2, hip=(.02, -.06, -.05), hr=(-8, 0, -14), sp=(-9, 0, -8), ch=(-12, 4, -12), hd=(10, 0, 34),
                    hR=(.16, .04, .22, .9, .1, .1), dR=(.22, -.72, .62, 0, .62, .72, 1), cp=(0, 2, 2)), 'out'),
            (.33, P(g2, hip=(0, .10, -.12), hr=(14, 0, 2), sp=(14, 0, 2), ch=(16, 0, 2), hd=(-20, 0, -4),
                    hR=(.04, .48, -.06, .8, -.2, -.5), dR=(0, .95, .3, 0, .3, -.95, 1), cp=(20, 8, 4), **step), 'in'),
            (.40, P(g2, hip=(0, .12, -.17), hr=(20, 0, 5), sp=(18, 0, 4), ch=(18, 0, 6), hd=(-26, 0, -12),
                    hR=(0, .40, -.36, .8, -.2, -.5), dR=(-.05, .86, -.5, 0, -.5, -.86, 1), cp=(26, 14, 8), **step), 'out'),
            (.56, P(g2, hip=(0, .11, -.16), hr=(19, 0, 5), sp=(17, 0, 4), ch=(17, 0, 6), hd=(-24, 0, -12),
                    hR=(0, .39, -.38, .8, -.2, -.5), dR=(-.05, .84, -.54, 0, -.54, -.84, 1), cp=(14, 14, 10), **step)),
            (.95, g2)]))
        gs = P(g, dR=(-.05, .98, .2, 0, .2, -.98, 1), hR=(.25, .12, -.30, .55, -.7, -.5))
        lunge = dict(fL=(-.05, .38, 0), fR=(.06, -.22, 0), tR=-20)
        stab = P(gs, hip=(0, .16, -.15), hr=(12, 0, 14), sp=(8, 0, 10), ch=(8, 0, 18), hd=(-10, 0, -34),
                 hR=(.20, .55, -.06, .7, -.2, -.7), dR=(.62, .78, .02, 0, 0, -1, 1), hL=(-.32, -.10, -.28, -.5, -.8, -.3), cp=(18, 8, 4), **lunge)
        add('attack_stab', .68, keyed([
            (0, gs),
            (.16, P(gs, hip=(.02, -.07, -.09), hr=(0, 0, -30), sp=(0, 0, -14), ch=(0, 0, -20), hd=(0, 0, 58),
                    hR=(.26, -.14, -.18, .6, -.8, -.2), dR=(-.55, .84, .05, 0, .05, -1, 1), hL=(-.10, .38, -.14, -.6, -.4, -.6)), 'out'),
            (.25, stab, 'in'), (.37, P(stab, cp=(12, 14, 8))), (.68, gs)]))
        gc = P(g, hR=(.28, .24, -.18, .7, -.5, -.4), hL=(-.26, .30, -.16, -.7, -.5, -.4), dR=N['dR'], hr=(6, 0, -8), sp=(6, 0, 0), ch=(8, 0, 0), hd=(-14, 0, 8))
        add('combat_idle_claw', 1.5, lambda t: fl(breathe(gc, t, 1.5, 1.5), t, 1.5), True)
        hp = {} if hover else step
        add('attack_claw', .78, keyed([
            (0, gc),
            (.17, P(gc, hip=(0, -.05, -.06 + zz), hr=(-6, 0, -16), sp=(-8, 0, -10), ch=(-10, 0, -18), hd=(6, 0, 40), jaw=22,
                    hR=(.40, -.02, .26, .9, -.4, .1), hL=(-.34, .18, .05, -.8, -.4, 0)), 'out'),
            (.26, P(gc, hip=(0, .12, -.12 + zz), hr=(14, 0, 10), sp=(12, 0, 8), ch=(14, 0, 14), hd=(-18, 0, -20), jaw=28,
                    hR=(.02, .50, -.14, .8, -.2, -.3), hL=(-.36, .05, -.05, -.8, -.6, 0), cp=(18, 8, 4), **hp), 'in'),
            (.36, P(gc, hip=(0, .13, -.13 + zz), hr=(15, 0, -4), sp=(13, 0, -6), ch=(15, 0, -12), hd=(-20, 0, 14), jaw=18,
                    hR=(-.10, .30, -.40, .8, -.2, -.3), hL=(-.04, .50, -.10, -.8, -.3, -.2), cp=(18, 12, 6), **hp)),
            (.46, P(gc, hip=(0, .12, -.13 + zz), hr=(15, 0, -8), sp=(13, 0, -8), ch=(15, 0, -14), hd=(-20, 0, 22), jaw=8,
                    hR=(.06, .20, -.42, .8, -.4, -.3), hL=(.10, .32, -.38, -.8, -.3, -.2), cp=(12, 12, 6), **hp), 'out'),
            (.78, gc)]))
        gp = P(g, hR=(.16, .24, -.16, .6, -.5, -.6), hL=(-.14, .32, -.13, -.6, -.4, -.7), dR=N['dR'])
        punch = P(gp, hip=(0, .10, -.11), hr=(10, 0, 18), sp=(6, 0, 8), ch=(8, 0, 20), hd=(-10, 0, -36), hR=(.24, .52, -.02, .6, -.3, -.7), hL=(-.16, .18, -.14, -.6, -.6, -.6), cp=(14, 8, 4), **step)
        add('attack_punch', .55, keyed([
            (0, gp),
            (.13, P(gp, hip=(0, -.04, -.08), hr=(0, 0, -28), ch=(0, 0, -22), hd=(0, 0, 44), hR=(.24, -.06, -.16, .6, -.8, -.1)), 'out'),
            (.22, punch, 'in'), (.30, punch), (.55, gp)]))

        # ---- ranged. The chest is turned right by `tw`, so world-forward is `e` in chest space.
        tw = 62
        fx, fy = -math.sin(math.radians(tw)), math.cos(math.radians(tw))
        e = V((fx, fy, 0))
        base = dict(hip=(0, 0, -.045), hr=(0, 0, -tw * .45), sp=(0, 0, -tw * .25), ch=(-2, 0, -tw * .30), nk=(0, 0, tw * .4), hd=(0, 0, tw * .55),
                    fL=(-.02, .16, 0), fR=(.05, -.17, 0), yL=-15, yR=-60, kR=(.7, .7, 0))
        reach = (s.la + s.lf) / s.k * .97
        hl = V((-s.shx / s.k, 0, -.02)) + e * reach
        bowd = (0, 0, 1, fx, fy, 0, 1)

        def nock(dist, dz=0.0):
            q = hl - e * dist
            return (q.x, q.y, q.z + dz, .75, -.55, .15)
        aim = P(N, **base, hL=tuple(hl) + (-.3, -.3, -.9), dL=bowd, hR=nock(.16), dR=(0, 0, 1, fx, fy, 0, .0))
        full = reach * .93
        relaxed = P(g, dL=(-.1, .75, .65, 0, .65, -.75, 1), dR=N['dR'], hR=A('R', 10, 14, 40), hL=(-.27, .20, -.33, -.5, -.6, -.6))
        add('combat_idle_bow', 1.6, lambda t: breathe(relaxed, t, 1.6, 1.2), True)
        drawn = P(aim, ch=(-4, 0, -tw * .30 - 4), hR=nock(full, .02))
        add('shoot_bow', .90, keyed([
            (0, relaxed), (.10, aim, 'out'), (.29, drawn, 'io'), (.35, drawn),
            (.40, P(aim, ch=(-5, 0, -tw * .30 - 8), hR=nock(full + .12, .03), hL=tuple(hl + V((0, 0, .015))) + (-.3, -.3, -.9)), 'out'),
            (.58, P(aim, ch=(-3, 0, -tw * .30 - 6), hR=nock(full + .10, .0))), (.90, relaxed)]))
        xb = P(N, hip=(0, 0, -.05), hr=(0, 0, -18), ch=(4, 0, -10), hd=(2, 0, 26), nk=(4, 0, 0), fL=(-.03, .16, 0), fR=(.05, -.14, 0), yR=-35, kR=(.4, 1, 0),
               hR=(.13, .20, -.10, .8, -.4, -.5), dR=(-.42, .90, .03, 0, 0, -1, 1), two=1.0, gr=.26)
        xl = P(xb, hR=(.14, .20, -.28, .8, -.5, -.4), dR=(-.35, .85, -.25, 0, -.3, -.95, 1), hd=(4, 0, 20))
        add('combat_idle_crossbow', 1.6, lambda t: breathe(xl, t, 1.6, 1.2), True)
        add('shoot_crossbow', .85, keyed([
            (0, xl), (.20, xb, 'out'), (.33, xb),
            (.38, P(xb, ch=(-6, 0, -12), sp=(-4, 0, 0), hR=(.13, .13, -.06, .8, -.4, -.5), dR=(-.42, .88, .16, 0, .16, -.97, 1), cp=(0, 4, 4)), 'out'),
            (.55, xb), (.85, xl)]))
        add('throw', .75, keyed([
            (0, g),
            (.20, P(g, hip=(0, -.06, -.07), hr=(-6, 0, -26), sp=(-8, 0, -12), ch=(-8, 0, -22), hd=(6, 0, 52), hR=(.26, -.16, .20, .9, -.4, .2), dR=(-.55, .8, .15, 0, .15, -1, 1), hL=(-.18, .46, -.02, -.5, -.3, -.8)), 'out'),
            (.32, P(g, hip=(0, .12, -.11), hr=(14, 0, 14), sp=(10, 0, 8), ch=(12, 0, 18), hd=(-16, 0, -34), hR=(.16, .54, .02, .8, -.2, -.3), dR=(.5, .85, -.2, 0, -.2, -1, 1), hL=(-.32, 0, -.3, -.5, -.8, -.3), cp=(18, 8, 4), **step), 'in'),
            (.44, P(g, hip=(0, .12, -.12), hr=(16, 0, 18), sp=(12, 0, 10), ch=(14, 0, 24), hd=(-18, 0, -44), hR=(-.08, .38, -.32, .8, -.2, -.3), hL=(-.32, 0, -.3, -.5, -.8, -.3), cp=(14, 12, 6), **step), 'out'),
            (.75, g)]))
        up = (.10, .15, .98, 0, .98, -.15, 1)
        push = P(g, hip=(0, .08, -.09 + zz), hr=(8, 0, 4), sp=(6, 0, 2), ch=(8, 0, -16), hd=(-10, 0, 10), hL=(-.22, .58, .04, -.6, -.2, -.7), hR=(.32, .20, .18, .8, -.4, -.2), dR=up, cp=(18, 10, 6), **hp)
        add('cast', .95, keyed([
            (0, g),
            (.22, P(g, hip=(0, -.03, -.05 + zz), hr=(-3, 0, -12), sp=(-5, 0, -8), ch=(-8, 0, -8), hd=(4, 0, 26), hL=(-.08, .24, -.08, -.8, -.2, -.5), hR=(.24, .22, .02, .8, -.3, -.4), dR=up), 'out'),
            (.36, push, 'in'), (.60, P(push, cp=(12, 12, 10), hL=(-.22, .58, .06, -.6, -.2, -.7))), (.95, g)]))
        add('hit', .42, keyed([
            (0, g), (.09, P(g, hip=(0, -.10, -.09 + zz), hr=(-10, 4, -6), sp=(-10, 0, -6), ch=(-14, 4, -10), hd=(-10, 6, 10), hL=(-.36, .12, -.12, -.7, -.6, -.2), hR=(.38, .08, -.22, .7, -.6, -.2), jaw=18, cp=(-4, -6, -8)), 'out'),
            (.42, g)]))

        # ---- death: buckle, fall on the back
        gz = -(s.hipz / s.k + .02 - .125 * lerp(1, s.bulk, .6))
        ly = P(N, hip=(0, -.30, gz), hr=(-88, 0, 6), sp=(-2, 0, 2), ch=(-2, 0, 4), nk=(-2, 0, 0), hd=(4, 0, 26),
               lf=1.0, gL=(6, 12, 35), gR=(20, 38, 25),
               hL=(-.44, -.02, .10, -.4, -.2, -.6), hR=(.46, -.03, -.22, .5, -.3, .4), dR=(.92, .02, -.38, .38, 0, .92, 1), cp=(-3, -2, -2), jaw=16)
        add('death', 1.15, keyed([
            (0, P(g, hip=(0, -.06, -.09 + zz), hr=(-10, 4, -6), sp=(-10, 0, -4), ch=(-12, 4, -6), hd=(-14, 6, 10), jaw=18)),
            (.28, P(g, hip=(0, -.10, -.34), hr=(-14, 0, 0), sp=(4, 0, 0), ch=(10, 0, 4), hd=(18, 0, 6), hL=A('L', 10, 26, 30), hR=A('R', 6, 26, 26), dR=(.3, .8, -.5, 0, -.5, -.8, 1), cp=(4, 6, 6), tR=-30)),
            (.62, P(ly, hip=(0, -.26, gz + .16), hr=(-58, 0, 4), sp=(8, 0, 0), ch=(8, 0, 0), hd=(20, 0, 10), gL=(36, 30, 20), gR=(52, 62, 20), cp=(10, 10, 10)), 'in'),
            (.78, ly, 'in'), (.86, P(ly, hip=(0, -.31, gz + .025), hd=(-4, 0, 26)), 'out'), (.96, ly, 'in'), (1.15, ly)]))

        # ---- airborne, water, wall
        jp = P(N, lf=1.0, gR=(48, 70, 20), gL=(6, 40, 35), hip=(0, 0, .02), hr=(8, 0, 0), ch=(4, 0, 0), hd=(-8, 0, 0), hR=A('R', 40, 34, 60), hL=A('L', 60, 34, 50), cp=(-2, -4, -6))
        add('jump', .40, keyed([
            (0, P(N, hip=(0, 0, -.16), hr=(16, 0, 0), sp=(8, 0, 0), hd=(-14, 0, 0), hR=A('R', -36, 14, 20), hL=A('L', -36, 14, 20))),
            (.12, P(jp, gR=(30, 30, 40), gL=(-6, 10, 45), hR=A('R', 80, 30, 30), hL=A('L', 80, 30, 30)), 'out'), (.40, jp)]))

        def fall(t):
            q = math.sin(2 * pi * t / .8)
            return P(jp, gR=(30 + 6 * q, 50, 25), gL=(4 - 6 * q, 34, 30), hR=A('R', 20, 78 + 8 * q, 26), hL=A('L', 20, 78 - 8 * q, 26), cp=(40, 24, 18 + 6 * q))
        add('fall', .8, fall, True)

        def swim(t):    # crawl; the water line sits 1.35 above the feet of the hero
            ph = t / 1.2
            w = 2 * pi * ph
            kick = math.sin(w * 2)

            def arm(sd, q):
                q %= 1.0
                if q < .55:       # pull under the body
                    u = q / .55
                    a, fx_ = lerp(168, -20, smooth(u)), 34 * math.sin(pi * u)
                else:             # recover over the water
                    u = (q - .55) / .45
                    a, fx_ = lerp(-20, -192, smooth(u)), 70 * math.sin(pi * u)
                return A(sd, a, 8 + 16 * math.sin(pi * u), fx_)
            return P(N, hip=(0, -.10, 1.14 - s.hipz / s.k), hr=(66, 12 * math.sin(w), 0), sp=(-5, 0, 0), ch=(-5, 0, 7 * math.sin(w)), nk=(-20, 0, 0), hd=(-30, 0, -10 * math.sin(w)),
                     lf=1.0, gR=(-4 + 16 * kick, 14 - 10 * kick, 45), gL=(-4 - 16 * kick, 14 + 10 * kick, 45), hR=arm('R', ph), hL=arm('L', ph + .5), cp=(4 + 3 * kick, 3, 4))
        add('swim', 1.2, swim, True)

        def tread(t):
            w = 2 * pi * t / 1.6
            return P(N, hip=(0, 0, .02 * math.sin(w * 2)), hr=(10, 0, 0), hd=(-8, 0, 0), lf=1.0,
                     gR=(26 + 20 * math.sin(w), 46 + 18 * math.cos(w), 30), gL=(26 - 20 * math.sin(w), 46 - 18 * math.cos(w), 30),
                     hR=(.40 + .10 * math.sin(w), .22, -.14, .5, -.6, -.6), hL=(-.40 - .10 * math.sin(w), .22, -.14, -.5, -.6, -.6), cp=(30, 14, 8 + 6 * math.sin(w)))
        add('swim_idle', 1.6, tread, True)

        def climb(t):
            w = 2 * pi * t / 1.0
            u = math.sin(w)
            q = lambda v: smooth(v * .5 + .5)
            return P(N, hip=(.02 * u, .02, .01 * math.cos(2 * w)), hr=(2, 4 * u, 0), ch=(-4, 3 * u, 5 * u), nk=(-10, 0, 0), hd=(-16, 0, 0),
                     hR=(.21, .27, lerp(.02, .42, q(u)), .9, -.4, -.5), hL=(-.21, .27, lerp(.02, .42, q(-u)), -.9, -.4, -.5),
                     fR=(.05, .13, lerp(.05, .36, q(-u))), fL=(-.05, .13, lerp(.05, .36, q(u))), tR=-18, tL=-18, yL=20, yR=-20,
                     kR=(.75, .8, 0), kL=(-.75, .8, 0), cp=(6, 4, 3 + 2 * u))
        add('climb', 1.0, climb, True)
        return out
