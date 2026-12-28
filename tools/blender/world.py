"""Static world props of the old kit: only the training dummy. The rest is in tools/castle/props.py."""
from kit import *

I = W('x')


def dummy(b):
    """Straw training dummy, 2.3 m tall on a wooden cross."""
    b.looks.update({SKIN: 'thatch', SKIN2: 'thatch', CLOTH: 'cloth', WHITE: 'cloth'})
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


DUMMY_PAL = pal(skin='#96814f', skin2='#ab9560', wood='#574232', leather='#7d5a34', leather2='#4a3220', cloth='#6e2f28', white='#b3a88f', dark='#231811')

# name -> (builder, palette, ambient occlusion distance, sharp edge angle)
WORLD = dict(dummy=(dummy, DUMMY_PAL, .3, 42))
