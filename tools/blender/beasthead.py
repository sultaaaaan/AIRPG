"""One parametric animal head for every rig. hc(x, y, z) maps head units to rest
space: origin at the neck joint, +Y towards the nose, 1.0 = head size."""
from kit import *


def beast_head(b, hc, h, snout=.62, sw=.26, sh=.24, skull=.34, drop=.10, ears='dog', ear=1.0, eye=.055, teeth=1.0, nose=True, tusks=0.0,
               horns=None, beak=False, slot=SKIN, slot2=SKIN2, brow=.6, jaw_len=.92, y0=.30, eye_slot=GLOW, cheek=1.0, eye_x=.62, eye_y=.24):
    wh, wj = W('Head'), W('Jaw')
    r3 = lambda a, c, d: (a * h, c * h, d * h)
    b.ball(hc(0, y0, .10), r3(skull, skull * 1.08, skull * .95), slot, wh, 13, 9)
    tip = y0 + skull * .6 + snout
    if beak:
        P = [hc(0, y0 + skull * .55, .10), hc(0, y0 + skull * .55 + snout * .45, .10), hc(0, y0 + skull * .5 + snout * .85, .0), hc(0, y0 + skull * .5 + snout * .95, -.20)]
        b.tube(P, [(sw * h, sh * 1.05 * h), (sw * .80 * h, sh * .85 * h), (sw * .42 * h, sh * .50 * h), (.02 * h, .02 * h)], GOLD, wh, n=9, ref=(1, 0, 0), p=1.8)
        b.tube([hc(0, y0 + skull * .5, -.08), hc(0, y0 + skull * .5 + snout * .40, -.09), hc(0, y0 + skull * .5 + snout * .68, -.10)], [(sw * .78 * h, sh * .42 * h), (sw * .58 * h, sh * .30 * h), (.03 * h, .02 * h)], GOLD, wj, n=8, ref=(1, 0, 0))
    else:
        P = [hc(0, y0 + skull * .35, .06), hc(0, y0 + skull * .6 + snout * .30, .02 - drop * .3), hc(0, y0 + skull * .6 + snout * .75, -drop * .75), hc(0, tip, -drop)]
        b.tube(P, [(sw * 1.18 * h, sh * 1.05 * h), (sw * h, sh * .88 * h), (sw * .82 * h, sh * .70 * h), (sw * .66 * h, sh * .52 * h)], slot, wh, n=10, ref=(1, 0, 0), p=2.5)
        J = [hc(0, y0 + skull * .1, -.14), hc(0, y0 + skull * .6 + snout * .3, -.15 - drop * .6), hc(0, y0 + skull * .5 + snout * jaw_len, -.13 - drop * 1.1)]
        b.tube(J, [(sw * 1.0 * h, sh * .55 * h), (sw * .80 * h, sh * .42 * h), (sw * .55 * h, sh * .28 * h)], slot2, wj, n=9, ref=(1, 0, 0), p=2.5)
        b.tube([hc(0, y0 + skull * .3, -.10), hc(0, y0 + skull * .5 + snout * jaw_len * .9, -.085 - drop)], [(sw * .7 * h, .03 * h), (sw * .45 * h, .025 * h)], LEATHER2, wj, n=7, ref=(1, 0, 0))
        if nose:
            b.ball(hc(0, tip + .02, -drop + sh * .25), r3(sw * .42, .07, sh * .30), DARK, wh, 8, 5)
        if teeth:
            for x in (-1, 1):
                for i, q in enumerate((.92, .66, .42)):
                    s = teeth * (.13 if i == 0 else .07)
                    y = y0 + skull * .6 + snout * q
                    b.cone(hc(x * sw * .60, y, -drop * q - sh * .30), hc(x * sw * .62, y, -drop * q - sh * .35 - s), .028 * h * (1 + teeth * .3), WHITE, wh, n=5)
                    b.cone(hc(x * sw * .50, y - .05, -.13 - drop * q), hc(x * sw * .54, y - .05, -.09 - drop * q + s * .7), .024 * h * (1 + teeth * .3), WHITE, wj, n=5)
    for x in (-1, 1):
        ex, ey, ez = x * skull * eye_x, y0 + skull * (.60 + eye_y), .10 + skull * .32
        b.ball(hc(ex, ey, ez), r3(eye * 1.1, eye, eye), eye_slot, wh, 8, 6)
        b.ball(hc(ex + x * eye * .25, ey + eye * .75, ez), r3(eye * .45, eye * .4, eye * .75), DARK, wh, 6, 4)
        if brow:
            b.ball(hc(ex * .95, ey - .02, ez + eye * 1.15), r3(.13 * brow + .03, .12, .05 * brow + .01), slot, wh, 8, 5, rot=Matrix.Rotation(math.radians(-x * 22), 3, 'Y'))
        if cheek:
            b.ball(hc(x * skull * .62, y0 + .05, -.03), r3(.17 * cheek, .22 * cheek, .20 * cheek), slot, wh, 8, 6)
        e = ear
        if ears == 'dog':
            b.tube([hc(x * skull * .55, y0 - .06, .10 + skull * .75), hc(x * skull * .75, y0 - .08, .10 + skull * .75 + .22 * e), hc(x * skull * .80, y0 - .06, .10 + skull * .75 + .42 * e)],
                   [(.13 * e * h, .06 * h), (.10 * e * h, .045 * h), (.012 * h, .012 * h)], slot, wh, n=7)
            b.tube([hc(x * skull * .57, y0 - .01, .10 + skull * .80), hc(x * skull * .78, y0 - .03, .10 + skull * .75 + .31 * e)], [(.08 * e * h, .03 * h), (.02 * h, .015 * h)], slot2, wh, n=6)
        elif ears == 'round':
            b.ball(hc(x * skull * .78, y0 - .08, .10 + skull * .82), r3(.14 * e, .06, .14 * e), slot, wh, 9, 6)
            b.ball(hc(x * skull * .78, y0 - .03, .10 + skull * .80), r3(.09 * e, .04, .09 * e), slot2, wh, 8, 5)
        elif ears == 'long':
            b.tube([hc(x * skull * .75, y0 - .08, .10 + skull * .55), hc(x * (skull * .9 + .22 * e), y0 - .14, .10 + skull * .55 + .05), hc(x * (skull * .9 + .42 * e), y0 - .20, .10 + skull * .40 - .05)],
                   [(.10 * e * h, .04 * h), (.10 * e * h, .035 * h), (.015 * h, .012 * h)], slot, wh, n=7, ref=(0, .4, 1))
        elif ears == 'horse':
            b.cone(hc(x * skull * .45, y0 - .06, .10 + skull * .75), hc(x * skull * .60, y0 - .03, .10 + skull * .75 + .32 * e), .075 * h, slot, wh, n=6)
        elif ears == 'tuft':
            b.cone(hc(x * skull * .55, y0 - .02, .10 + skull * .6), hc(x * skull * 1.15, y0 - .22, .10 + skull * .75 + .34 * e), .12 * h, slot, wh, n=6)
        if tusks:
            y = y0 + skull * .6 + snout * .62
            b.tube([hc(x * sw * .70, y, -.12 - drop * .7), hc(x * (sw * .85 + .10), y + .10, -.06 - drop * .5), hc(x * (sw * .85 + .10), y + .14, .10 * tusks + .02)], [.05 * h, .042 * h, .008 * h], WHITE, wj if not beak else wh, n=6)
        if horns == 'back':
            b.tube([hc(x * skull * .5, y0 - .05, .10 + skull * .7), hc(x * skull * .8, y0 - .28, .10 + skull * .95), hc(x * skull * .85, y0 - .62, .10 + skull * 1.0)], [.085 * h, .06 * h, .01 * h], BONE, wh, n=7)
            b.cone(hc(x * skull * .85, y0 - .02, -.05), hc(x * skull * 1.4, y0 - .35, .02), .06 * h, BONE, wh, n=6)
        elif horns == 'goat':
            P = [hc(x * skull * .40, y0 - .02, .10 + skull * .80), hc(x * skull * .55, y0 - .14, .10 + skull * 1.7), hc(x * skull * .80, y0 - .50, .10 + skull * 2.1), hc(x * skull * .95, y0 - .80, .10 + skull * 1.5)]
            b.tube(P, [.10 * h, .085 * h, .055 * h, .01 * h], BONE, wh, n=7)
        elif horns == 'small':
            b.cone(hc(x * skull * .5, y0 - .08, .10 + skull * .75), hc(x * skull * .65, y0 - .42, .10 + skull * 1.25), .06 * h, BONE, wh, n=6)
