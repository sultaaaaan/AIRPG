"""Furniture of Valroche. Every piece is one model used by many rooms.

blender --background --python tools/castle/city_things.py [-- bed ...]   (or python with the bpy module)
writes assets/castle/city/things/<name>.glb. y = 0 is the floor, the back looks to -Z.
Which room gets what is decided in city_rooms.py.
"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import city_houses as homes  # noqa: E402
from city_houses import PALE, THINGS, X, Z, table, v  # noqa: E402
from kit import boxed, BOARD, DARKWOOD, R, ROOT, UP, W, at, castle, export, fresh, tone, unit  # noqa: E402
from props import flame, lathe  # noqa: E402

OAK = (.5, .41, .31)
LINEN = [(.80, .76, .66), (.62, .56, .46), (.46, .20, .15), (.24, .30, .24), (.28, .30, .38)]


def plank(o, size, col=OAK, mat="wood"):
    W.cbox(mat, o, size, 0, tone(col, .88, 1.1), bottom=True)


def legs(x, z, h, w=.09, y=0.):
    for a in (-x, x):
        for c in (-z, z):
            W.beam("wood", v(a, y, c), v(a, y + h, c), w, DARKWOOD)


def candle(p, h=.16):
    lathe("brass", p, [(0, .07), (.015, .075), (.03, .02)], (.8, .8, .8), 7); W.beam("bone", p + UP * .02, p + UP * (h + .02), .045, (1.1, 1., .85)); flame(p + UP * (h + .03), .02, .09, 1)


def bed(w=1.15, col=None, post=False):
    col = col or R.choice(LINEN); plank(v(0, .22, 0), (w, .16, 2.05)); legs(w / 2 - .05, .97, .4, .1)
    for z, h in ((-1.02, 1.05), (1.02, .66)):
        for i in range(4):
            W.beam("wood", v(-w / 2 + w * (i + .5) / 4, .2, z), v(-w / 2 + w * (i + .5) / 4, h, z), w / 4.2, tone(OAK), .06)
    W.boulder(v(0, .3, 0), (w * .98, .32, 1.98), 3, (.82, .76, .6), "cloth", False); W.boulder(v(0, .36, .32), (w * 1.04, .34, 1.4), 5, col, "cloth", False); W.boulder(v(0, .5, -.76), (w * .62, .2, .36), 7, (.86, .83, .74), "cloth", False)
    if post:
        for x in (-w / 2, w / 2):
            for z in (-1.02, 1.02):
                W.beam("wood", v(x, 0, z), v(x, 2.15, z), .11, DARKWOOD)
            W.beam("wood", v(x, 2.12, -1.05), v(x, 2.12, 1.05), .1, DARKWOOD); W.cloth(v(x, 2.1, -1.), v(x, 2.1, -.45), v(x * 1.03, .3, -.5), v(x * 1.03, .3, -1.), .05, col, .05, 6); W.cloth(v(x, 2.1, .6), v(x, 2.1, 1.), v(x * 1.03, .3, 1.), v(x * 1.03, .3, .7), .05, col, .05, 5)
        for z in (-1.02, 1.02):
            W.beam("wood", v(-w / 2, 2.12, z), v(w / 2, 2.12, z), .1, DARKWOOD)
        W.quad("cloth", [v(-w / 2, 2.18, -1.02), v(w / 2, 2.18, -1.02), v(w / 2, 2.18, 1.02), v(-w / 2, 2.18, 1.02)], [(0, 0), (1, 0), (1, 2), (0, 2)], tuple(.8 * k for k in col), UP); W.quad("cloth", [v(-w / 2, 2.16, -1.02), v(w / 2, 2.16, -1.02), v(w / 2, 2.16, 1.02), v(-w / 2, 2.16, 1.02)], [(0, 0), (1, 0), (1, 2), (0, 2)], tuple(.6 * k for k in col), -UP)
    W.solid(*block(w, .55, 2.05))


def block(w, h, d):
    return [v(x, y, z) for y in (0, h) for x, z in ((-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2))], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)]


def bunk():
    for y in (.3, 1.35):
        plank(v(0, y, 0), (.95, .1, 1.95)); W.boulder(v(0, y + .06, 0), (.9, .2, 1.85), 3, (.76, .68, .5), "cloth", False); W.boulder(v(0, y + .1, .35), (.96, .22, 1.2), 5, R.choice(LINEN), "cloth", False)
        W.beam("wood", v(.47, y + .22, -.9), v(.47, y + .22, .2), .05, DARKWOOD, .12)
    for x in (-.47, .47):
        for z in (-.97, .97):
            W.beam("wood", v(x, 0, z), v(x, 1.95, z), .1, DARKWOOD)
    for y in (.5, .85, 1.2):
        W.beam("wood", v(-.45, y, 1.), v(.45, y, 1.), .06, DARKWOOD)
    W.solid(*block(1., 1.8, 2.))


def stool(o):
    plank(o + UP * .42, (.36, .06, .36))
    for g in (.4, 2.5, 4.6):
        W.beam("wood", o + v(math.cos(g) * .17, 0, math.sin(g) * .17), o + v(math.cos(g) * .1, .43, math.sin(g) * .1), .05, DARKWOOD)


def chair(o, face=1.):
    plank(o + UP * .43, (.46, .06, .44))
    for x in (-.19, .19):
        W.beam("wood", o + v(x, 0, .18 * face), o + v(x, .45, .18 * face), .06, DARKWOOD); W.beam("wood", o + v(x, 0, -.2 * face), o + v(x, 1.1, -.25 * face), .06, DARKWOOD)
    for y in (.65, .85, 1.03):
        W.beam("wood", o + v(-.2, y, -.24 * face), o + v(.2, y, -.24 * face), .04, OAK, .1)


def crockery(t, w, d, n=4):
    for i in range(n):
        p = t + v(-w / 2 + w * (i + .5) / n, 0, R.choice((-1, 1)) * d * .25); lathe("grain", p, [(0, .06), (.02, .12), (.035, .13), (.03, .1)], tone((.55, .42, .3)), 9); q = p + v(.2, 0, .05); lathe("wood" if i % 2 else "grain", q, [(0, .045), (.11, .05), (.115, .04)], tone((.5, .38, .28)), 7)


def dining(w=1.9, seats="bench"):
    t = table(v(0, 0, 0), w, .85, .74); crockery(t, w - .3, .8); candle(t + v(.05, 0, 0))
    for s in (-1, 1):
        if seats == "bench":
            plank(v(0, .42, s * .78), (w - .1, .06, .3))
            for x in (-w / 2 + .25, w / 2 - .25):
                plank(v(x, 0, s * .78), (.07, .42, .26), DARKWOOD)
        else:
            for x in np.linspace(-w / 2 + .4, w / 2 - .4, max(2, round(w / .8))):
                (chair if seats == "chair" else stool)(v(x, 0, s * .75), *((-s,) if seats == "chair" else ()))
    W.solid(*block(w, .8, 1.7))


def feast():
    dining(3.4, "chair"); lathe("brass", v(.7, .81, 0), [(0, .1), (.03, .11), (.05, .03), (.16, .03), (.2, .12), (.26, .14)], (.8, .8, .8), 10)


def round_table():
    lathe("wood", v(0, .7, 0), [(0, .55), (.06, .56), (.061, .0)], OAK, 14); W.beam("wood", v(0, 0, 0), v(0, .7, 0), .16, DARKWOOD); plank(v(0, 0, 0), (.7, .08, .14), DARKWOOD); plank(v(0, 0, 0), (.14, .08, .7), DARKWOOD); candle(v(0, .765, 0)); crockery(v(0, .765, 0), .8, .7, 3)
    for g in (.5, 2.6, 4.7):
        stool(v(math.cos(g) * .85, 0, math.sin(g) * .85))
    W.solid(*block(1.2, .8, 1.2))


def counter():
    for i in range(9):
        W.beam("wood", v(-1.4 + i * .35, 0, .2), v(-1.4 + i * .35, 1.0, .2), .33, tone(OAK, .7, 1.), .05)
    plank(v(0, 1.0, 0), (3.1, .09, .72)); plank(v(-1.5, 0, 0), (.08, 1., .5), DARKWOOD); plank(v(1.5, 0, 0), (.08, 1., .5), DARKWOOD); W.beam("iron", v(-1.5, .18, .25), v(1.5, .18, .25), .05); candle(v(1.2, 1.09, 0)); W.cbox("weave", v(.3, 1.09, .05), (.4, .03, .3), .2, (.86, .8, .66)); W.solid(*block(3.1, 1.1, .75))


def kegs():
    for x in (-.85, 0, .85):
        W.barrel(v(x, .45, 0), .85, .36, math.pi / 2); lathe("brass", v(x, .62, .5), [(0, .03), (.1, .03)], (1, 1, 1), 6)
        W.barrel(v(x, 1.28, 0), .85, .34, math.pi / 2)
    for x in (-1.25, -.42, .42, 1.25):
        W.beam("wood", v(x, 0, -.35), v(x, 2.05, -.35), .1, DARKWOOD); W.beam("wood", v(x, 0, .35), v(x, 1.3, .35), .1, DARKWOOD)
    for y in (.42, 1.25):
        for z in (-.3, .3):
            W.beam("wood", v(-1.3, y, z), v(1.3, y, z), .1, DARKWOOD)
    W.solid(*block(2.6, 2., .9))


def shelf(goods=None, w=1.7, h=2.05, d=.38):
    for x in (-w / 2, w / 2):
        plank(v(x, 0, 0), (.06, h, d), DARKWOOD)
    for i, y in enumerate((.12, .62, 1.12, 1.6)):
        plank(v(0, y, 0), (w, .045, d))
        if goods:
            goods(v(0, y + .045, 0), w - .16, d, i)
    plank(v(0, h - .04, 0), (w + .1, .06, d + .06), DARKWOOD); W.quad("wood", [v(-w / 2, 0, -d / 2 + .01), v(w / 2, 0, -d / 2 + .01), v(w / 2, h, -d / 2 + .01), v(-w / 2, h, -d / 2 + .01)], [(0, 0), (0, w), (h, w), (h, 0)], (.3, .26, .21), Z); W.solid(*block(w, h, d))


def g_books(o, w, d, i):
    x = -w / 2
    while x < w / 2 - .06:
        k = R.uniform(.035, .075); h = R.uniform(.24, .36)
        if R.random() < .88:
            W.cbox("leather", o + v(x + k / 2, 0, -.02), (k * .92, h, .24), 0, tone(R.choice(((.42, .13, .09), (.15, .21, .17), (.32, .23, .13), (.16, .16, .26), (.5, .42, .3)))), R.uniform(-.06, .06))
        x += k
def g_jars(o, w, d, i):
    for j in range(int(w / .21)):
        if R.random() < .85:
            k = R.uniform(.7, 1.15); lathe("grain", o + v(-w / 2 + .1 + j * .21, 0, R.uniform(-.05, .05)), [(0, .055 * k), (.09 * k, .085 * k), (.2 * k, .07 * k), (.24 * k, .045 * k), (.27 * k, .055 * k)], tone(R.choice(((.52, .32, .22), (.36, .38, .32), (.62, .52, .38)))), 8)
def g_flasks(o, w, d, i):
    for j in range(int(w / .16)):
        if R.random() < .85:
            lathe("plain", o + v(-w / 2 + .08 + j * .16, 0, R.uniform(-.07, .07)), [(0, .045), (.03, .065), (.1, .055), (.14, .022), (.2, .022), (.21, .03)], tone(R.choice(((.1, .5, .3), (.5, .12, .1), (.2, .3, .65), (.6, .45, .1), (.4, .2, .5)))), 7)
def g_cloth(o, w, d, i):
    for j in range(int(w / .36)):
        for k in range(R.randint(1, 4)):
            W.cbox("weave", o + v(-w / 2 + .18 + j * .36, k * .075, 0), (.32, .07, .28), 0, tone(R.choice(LINEN + [(.55, .42, .14), (.4, .1, .08)])))
def g_tools(o, w, d, i):
    for j in range(int(w / .3)):
        q = o + v(-w / 2 + .15 + j * .3, .03, 0); W.beam("haft", q - Z * .13, q + Z * .1, .035, BOARD); W.cbox("iron", q + Z * .1, (R.uniform(.07, .16), .07, .06), 0, (1.3, 1.3, 1.3))
def g_metal(o, w, d, i):
    for j in range(int(w / .32)):
        k = R.uniform(.7, 1.1); lathe("brass" if R.random() < .5 else "iron", o + v(-w / 2 + .16 + j * .32, 0, 0), [(0, .07 * k), (.03, .12 * k), (.14 * k, .13 * k), (.17 * k, .11 * k)], (1., .95, .9), 9)
def g_food(o, w, d, i):
    for j in range(int(w / .26)):
        q = o + v(-w / 2 + .13 + j * .26, 0, 0)
        if i % 2:
            W.boulder(q - UP * .02, (.24, .17, .26), j, tone((.8, .48, .24)), "grain", False)
        else:
            lathe("grain", q, [(0, .11), (.09, .12), (.1, .0)], tone((.92, .72, .36)), 10)
def g_boxes(o, w, d, i):
    x = -w / 2 + .15
    while x < w / 2 - .1:
        k = R.uniform(.2, .34); W.cbox("wood", o + v(x, 0, 0), (k, R.uniform(.16, .34), .28), 0, tone((.5, .42, .33))); x += k + .06
def g_boots(o, w, d, i):
    for j in range(int(w / .3)):
        for e in (-.06, .06):
            q = o + v(-w / 2 + .15 + j * .3 + e, 0, 0); W.cbox("leather", q + Z * .03, (.09, .08, .25), 0, (.5, .36, .25)); W.cbox("leather", q - Z * .05, (.09, .26, .1), 0, (.5, .36, .25))
def g_candles(o, w, d, i):
    for j in range(int(w / .1)):
        W.beam("bone", o + v(-w / 2 + .05 + j * .1, 0, R.uniform(-.08, .08)), o + v(-w / 2 + .05 + j * .1, R.uniform(.12, .32), 0), .05, tone((1.1, 1., .85)))
def g_scrolls(o, w, d, i):
    for j in range(int(w / .09)):
        for k in range(R.randint(1, 3)):
            q = o + v(-w / 2 + .05 + j * .09, .04 + k * .075, 0); W.beam("weave", q - Z * .15, q + Z * .15, .07, tone((.88, .80, .62)))


def cupboard():
    plank(v(0, .08, 0), (1.3, .95, .5)); plank(v(0, 1.03, 0), (1.4, .06, .56), DARKWOOD); plank(v(0, 1.09, -.1), (1.25, .95, .3), OAK); plank(v(0, 2.04, -.08), (1.4, .08, .4), DARKWOOD)
    for x in (-.31, .31):
        for y, h, z in ((.16, .8, .26), (1.16, .8, .06)):
            W.cbox("wood", v(x, y, z), (.54, h, .03), 0, tone(DARKWOOD, 1.5, 1.8)); lathe("brass", v(x * .25, y + h * .5, z + .03), [(-.02, .02), (.02, .02)], (1, 1, 1), 6)
    W.solid(*block(1.4, 2., .55))


def wardrobe():
    plank(v(0, .06, 0), (1.35, 1.95, .56)); plank(v(0, 2.0, 0), (1.5, .1, .66), DARKWOOD)
    for x in (-.33, .33):
        W.cbox("wood", v(x, .16, .29), (.58, 1.7, .03), 0, tone(DARKWOOD, 1.5, 1.8))
        for y in (.25, 1.05):
            W.cbox("wood", v(x, y, .31), (.4, .65, .03), 0, tone(OAK, .7, .9))
    W.solid(*block(1.45, 2., .6))


def chest(iron=False):
    plank(v(0, .04, 0), (1.05, .42, .5), (.46, .36, .27)); n = 6
    pts = [(.27 * math.cos(math.pi * i / n), .46 + .19 * math.sin(math.pi * i / n)) for i in range(n + 1)]
    for (a, b), (c, d) in zip(pts, pts[1:]):
        W.quad("wood", [v(-.53, b, a), v(.53, b, a), v(.53, d, c), v(-.53, d, c)], [(0, 0), (1.05, 0), (1.05, .12), (0, .12)], tone((.46, .36, .27)), v(0, b + d - .8, a + c)); 
        for x in (-.38, .38) + ((0,) if iron else ()):
            W.beam("iron", v(x, b + .01, a), v(x, d + .01, c), .02, (1.3, 1.3, 1.3), .02)
    for x in (-.53, .53):
        W.quad("wood", [v(x, b, a) for a, b in pts], [(a, b) for a, b in pts], (.4, .31, .23), X * x)
    for x in (-.38, .38) + ((0,) if iron else ()):
        W.cbox("iron", v(x, .03, .0), (.07, .44, .53), 0, (1.2, 1.2, 1.2))
    W.cbox("brass", v(0, .34, .26), (.13, .16, .03)); W.solid(*block(1.05, .65, .52))


def desk():
    t = table(v(0, 0, 0), 1.5, .75, .76); W.cbox("wood", t + v(0, 0, -.28), (1.4, .26, .16), 0, OAK); g_scrolls(t + v(0, .26, -.28), 1.2, .2, 0); W.cbox("weave", t + v(-.1, .0, .1), (.42, .02, .32), .1, (.92, .86, .7)); W.cbox("leather", t + v(.45, 0, .12), (.3, .07, .22), -.2, (.4, .13, .09)); lathe("iron", t + v(-.5, 0, .1), [(0, .04), (.06, .04)], (1, 1, 1), 7); W.beam("bone", t + v(-.5, .04, .1), t + v(-.4, .3, .05), .02); candle(t + v(.65, .0, -.05)); chair(v(0, 0, .75), -1); W.solid(*block(1.5, .85, .8))


def workbench():
    plank(v(0, .8, 0), (2., .12, .75), (.55, .45, .34)); legs(.85, .28, .8, .13); plank(v(0, .22, 0), (1.8, .05, .6)); W.cbox("iron", v(-.75, .92, .2), (.2, .14, .2), 0, (1.2, 1.2, 1.2)); g_tools(v(.2, .92, .1), 1.2, .4, 0); W.beam("wood", v(-1., 1.75, -.34), v(1., 1.75, -.34), .3, OAK, .04)
    for i in range(7):
        x = -.85 + i * .28; W.beam("haft", v(x, 1.72, -.3), v(x, 1.4, -.3), .035, BOARD); W.cbox("iron", v(x, 1.36, -.3), (.12, .08, .05), 0, (1.3, 1.3, 1.3))
    W.solid(*block(2., .95, .75))


def kitchen():
    t = table(v(0, 0, 0), 1.9, .8, .8); g_food(t + v(-.45, 0, 0), .8, .3, 1); W.cbox("wood", t + v(.35, 0, .05), (.42, .04, .28), .1, BOARD); W.beam("steel", t + v(.3, .06, .1), t + v(.5, .06, 0), .035, (1, 1, 1), .01); lathe("iron", t + v(.75, 0, -.1), [(0, .1), (.05, .16), (.16, .17)], (1, 1, 1), 10)
    for i in range(3):
        W.beam("thatch", t + v(.1 + i * .06, .03, .25), t + v(.2 + i * .06, .03, .1), .035, (.6, .8, .35))
    W.solid(*block(1.9, .85, .85))


def oven():
    """Domed bread oven of brick."""
    W.box("ashlar", v(-1.1, 0, -1.), X * 2.2, Z * 1.9, UP * .85, (1, 1, 1), uv=(1.,)); n = 8
    for i in range(n):
        for j in range(4):
            p = lambda a, b: v(math.cos(math.pi * a / n) * 1.05 * math.cos(b * math.pi / 9), .85 + math.sin(math.pi * a / n) * 1.0 * math.cos(b * math.pi / 9), .55 - b * .42); q = [p(i, j), p(i + 1, j), p(i + 1, j + 1), p(i, j + 1)]; W.quad("trim", q, [(i * .4, j * .4), (i * .4 + .4, j * .4), (i * .4 + .4, j * .4 + .4), (i * .4, j * .4 + .4)], tone((1., .78, .64)), sum(q) / 4 - v(0, .7, -.4))
        a, b = p(i, 0), p(i + 1, 0); W.quad("trim", [a, b, v(0, .95, .55)], [(0, 0), (.4, 0), (.2, 1)], tone((1., .78, .64)), Z)
    W.quad("lamp", [v(x, y, .57) for x, y in ((-.3, .88), (.3, .88), (.3, 1.2), (0, 1.4), (-.3, 1.2))], [(0, 0)] * 5, (1.1, .6, .35), Z); plank(v(0, .85, .75), (.9, .07, .4), PALE, "trim")
    for x in (-.4, .4):
        W.cbox("trim", v(x, .85, .55), (.16, .5, .14), 0, PALE)
    W.box("ashlar", v(-.35, 1.6, -.95), X * .7, Z * .6, UP * 1.2, (1, 1, 1), uv=(3.,)); W.beam("haft", v(1.2, 0, .8), v(1.15, 1.9, .3), .04, BOARD); W.solid(*block(2.2, 1.8, 2.))


def bath():
    n = 16; o = lambda a, r, y: v(math.cos(2 * math.pi * a / n) * r * 1.15, y, math.sin(2 * math.pi * a / n) * r * .75)
    for i in range(n):
        q = [o(i, .85, 0), o(i + 1, .85, 0), o(i + 1, .95, .75), o(i, .95, .75)]; W.quad("wood", q, [(0, i * .3), (0, i * .3 + .28), (.75, i * .3 + .28), (.75, i * .3)], tone(OAK), q[0]); q = [o(i, .88, .75), o(i + 1, .88, .75), o(i + 1, .85, .4), o(i, .85, .4)]; W.quad("wood", q, [(0, 0), (0, .3), (.4, .3), (.4, 0)], (.3, .25, .2), -q[0] + UP)
        for y in (.15, .58):
            W.beam("iron", o(i, .9 + y * .06, y), o(i + 1, .9 + y * .06, y), .02, (1.2, 1.2, 1.2), .06)
    W.quad("plain", [o(i, .87, .56) for i in range(n)], [(0, 0)] * n, (.42, .52, .52), UP); W.cloth(v(-.5, .78, .62), v(.1, .78, .62), v(.1, .2, .78), v(-.5, .2, .78), .03, (.85, .82, .74), .05, 5); stool(v(1.45, 0, .3)); W.solid(*block(2.1, .8, 1.4))


def loom():
    for x in (-.8, .8):
        for z in (-.5, .5):
            W.beam("wood", v(x, 0, z), v(x, 1.8, z), .1, DARKWOOD)
        for y in (.5, 1.75):
            W.beam("wood", v(x, y, -.5), v(x, y, .5), .1, DARKWOOD)
    for y, z in ((1.75, -.5), (1.75, .5), (.75, .5), (.75, -.5)):
        W.beam("wood", v(-.85, y, z), v(.85, y, z), .11, DARKWOOD)
    for i in range(24):
        x = -.65 + i * .056; W.beam("cloth", v(x, .8, .45), v(x, 1.2, 0), .012, (.86, .82, .7)); W.beam("cloth", v(x, 1.2, 0), v(x, .8, -.45), .012, (.86, .82, .7))
    W.quad("weave", [v(-.66, .82, .5), v(.66, .82, .5), v(.66, 1.0, .25), v(-.66, 1.0, .25)], [(0, 0), (1.3, 0), (1.3, .4), (0, .4)], (.5, .2, .14), UP + Z); plank(v(0, .45, .95), (1.1, .06, .28)); legs(.45, .05, .45, .06); W.solid(*block(1.7, 1.7, 1.1))


def spinning():
    c = v(.2, .85, 0); n = 12
    for i in range(n):
        g, h = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n; a, b = c + v(math.cos(g), math.sin(g), 0) * .42, c + v(math.cos(h), math.sin(h), 0) * .42; W.beam("wood", a, b, .05, OAK, .07)
        if i % 2 == 0:
            W.beam("wood", c, a, .025, OAK)
    W.beam("wood", v(-.6, .42, 0), v(.65, .55, 0), .14, DARKWOOD, .06)
    for x, z in ((-.55, -.2), (-.55, .2), (.6, 0)):
        W.beam("wood", v(x, 0, z), v(x * .9, .48, z * .3), .05, DARKWOOD)
    for z in (-.1, .1):
        W.beam("wood", v(.2, .5, z), v(.2, .9, z), .05, DARKWOOD)
    W.beam("wood", v(-.5, .45, 0), v(-.5, 1.15, 0), .04, DARKWOOD); W.boulder(v(-.5, 1.05, 0), (.22, .3, .22), 2, (.9, .87, .8), "cloth", False); stool(v(-.6, 0, .55)); W.solid(*block(1.2, .9, .4))


def rack():
    for y in (.45, 1.35):
        W.beam("wood", v(-.95, y, 0), v(.95, y, 0), .1, DARKWOOD)
    for x in (-.95, .95):
        W.beam("wood", v(x, 0, 0), v(x, 1.6, 0), .1, DARKWOOD); plank(v(x, 0, .02), (.1, .08, .42), DARKWOOD)
    for i in range(4):
        x = -.75 + i * .28; W.beam("steel", v(x, .12, .12), v(x, 1.0, .07), .05, (1, 1, 1), .014); W.beam("iron", v(x - .1, 1.0, .07), v(x + .1, 1.0, .07), .035, (1.2, 1.2, 1.2)); W.beam("leather", v(x, 1.0, .07), v(x, 1.2, .06), .035, (.6, .4, .3)); lathe("brass", v(x, 1.2, .06), [(0, .03), (.04, .03)], (1, 1, 1), 6)
    for i in range(3):
        x = .4 + i * .22; W.beam("haft", v(x, 0, .14), v(x, 2.0, .02), .035, BOARD); W.beam("steel", v(x, 2.0, .02), v(x, 2.3, .0), .07, (1, 1, 1), .02)
    W.solid(*block(2., 1.6, .35))


def armour():
    W.beam("wood", v(0, 0, 0), v(0, 1.45, 0), .08, DARKWOOD); plank(v(0, 0, 0), (.5, .06, .1), DARKWOOD); plank(v(0, 0, 0), (.1, .06, .5), DARKWOOD); W.beam("wood", v(-.27, 1.38, 0), v(.27, 1.38, 0), .07, DARKWOOD)
    lathe("steel", v(0, .85, 0), [(0, .19), (.12, .17), (.35, .23), (.52, .2), (.57, .1)], (.9, .9, .9), 10); lathe("mail", v(0, .5, 0), [(0, .26), (.36, .2)], (1, 1, 1), 10); lathe("steel", v(0, 1.5, 0), [(0, .11), (.12, .13), (.24, .1), (.3, .02)], (.9, .9, .9), 10); W.quad("dark", [v(-.09, 1.62, .13), v(.09, 1.62, .13), v(.09, 1.65, .13), v(-.09, 1.65, .13)], [(0, 0)] * 4, (1, 1, 1), Z)
    for s in (-1, 1):
        lathe("steel", v(s * .27, 1.28, 0), [(0, .1), (.08, .12), (.16, .03)], (.85, .85, .85), 8); W.beam("mail", v(s * .29, 1.3, 0), v(s * .32, .85, .05), .1, (.9, .9, .9))
    W.solid(*block(.6, 1.7, .5))


def altar():
    W.cbox("trim", v(0, 0, 0), (2.4, .16, 1.5), 0, PALE); W.cbox("trim", v(0, .16, -.1), (1.8, .82, .75), 0, (.95, .92, .84)); W.cbox("trim", v(0, .98, -.1), (2., .1, .9), 0, (1., .97, .9)); W.cloth(v(-.45, 1.09, .36), v(.45, 1.09, .36), v(.45, .5, .4), v(-.45, .5, .4), .02, (.45, .1, .08), .1, 6); W.quad("cloth", [v(-.45, 1.09, -.5), v(.45, 1.09, -.5), v(.45, 1.09, .36), v(-.45, 1.09, .36)], [(0, 0), (1, 0), (1, 1), (0, 1)], (.45, .1, .08), UP)
    for x in (-.8, .8):
        lathe("brass", v(x, 1.08, -.1), [(0, .1), (.03, .1), (.06, .03), (.32, .03), (.35, .08)], (.9, .9, .9), 8); candle(v(x, 1.42, -.1), .22)
    W.statue(v(0, 1.08, -.3), 1.35); W.solid(*block(2., 1.1, 1.))


def pews():
    for i in range(3):
        z = -.95 + i * .95; plank(v(0, .42, z), (2.6, .06, .34)); W.beam("wood", v(-1.3, .82, z + .2), v(1.3, .82, z + .2), .04, OAK, .32)
        for x in (-1.25, 0, 1.25):
            plank(v(x, 0, z + .05), (.07, .95 if x else .42, .4), DARKWOOD)
    W.solid(*block(2.6, .9, 2.5))


def stalls():
    """Two horse boxes with hay racks."""
    for x in (-1.7, 0, 1.7):
        W.beam("wood", v(x, 0, 1.3), v(x, 1.9, 1.3), .16, DARKWOOD); W.beam("wood", v(x, 0, -1.2), v(x, 1.9, -1.2), .14, DARKWOOD)
        for y in (.35, .75, 1.15):
            W.beam("wood", v(x, y, -1.2), v(x, y, 1.3), .07, tone(OAK), .34)
        W.solid([v(x, y, z) for y in (0, 1.4) for z in (-1.2, 1.3)], [(0, 1, 3, 2)])
    for x in (-.85, .85):
        for i in range(9):
            W.beam("wood", v(x - .6 + i * .15, 1.0, -1.15), v(x - .6 + i * .15, 1.6, -.85), .035, DARKWOOD)
        W.boulder(v(x, 1.15, -1.1), (1.25, .5, .45), 3, (.9, .82, .55), "thatch", False); W.cbox("wood", v(x, .3, -.98), (1.3, .35, .4), 0, OAK); homes.straw(v(x, 0, .1), 70, .45); W.beam("wood", v(x - .8, .95, 1.3), v(x + .8, .95, 1.3), .09, OAK)


def potter():
    W.beam("wood", v(0, 0, 0), v(0, .75, 0), .08, DARKWOOD); lathe("wood", v(0, .1, 0), [(0, .45), (.07, .45), (.071, 0)], OAK, 14); lathe("wood", v(0, .75, 0), [(0, .24), (.04, .24), (.041, 0)], OAK, 12); lathe("clod", v(0, .79, 0), [(0, .1), (.1, .15), (.22, .12), (.3, .14)], (5, 4.4, 3.8), 12); plank(v(0, .55, -.6), (1., .07, .34)); W.beam("wood", v(-.45, 0, -.6), v(-.45, .6, -.6), .08, DARKWOOD); W.beam("wood", v(.45, 0, -.6), v(.45, .6, -.6), .08, DARKWOOD); W.solid(*block(.9, .8, .9))


def alchemy():
    t = table(v(0, 0, 0), 2., .8, .8); g_flasks(t + v(-.45, 0, -.2), 1., .3, 0); lathe("plain", t + v(.45, .2, 0), [(0, .03), (.06, .12), (.16, .1), (.22, .03), (.32, .03)], (.15, .5, .4), 10)
    for g in (0, 2.1, 4.2):
        W.beam("iron", t + v(.45 + math.cos(g) * .14, 0, math.sin(g) * .14), t + v(.45 + math.cos(g) * .1, .22, math.sin(g) * .1), .015)
    candle(t + v(.45, 0, 0), .05); W.tube([t + v(.45, .5, 0), t + v(.6, .62, 0), t + v(.8, .4, 0), t + v(.8, .15, 0)], [.02, .02, .015, .012], "brass", 6, (1, 1, 1), 0); lathe("plain", t + v(.8, 0, 0), [(0, .05), (.05, .07), (.13, .03)], (.55, .4, .1), 8); W.cbox("bone", t + v(-.1, 0, .22), (.13, .14, .16), .4, (.9, .86, .74)); W.cbox("leather", t + v(-.6, 0, .18), (.34, .06, .26), .2, (.2, .16, .28)); W.cbox("weave", t + v(-.6, .06, .18), (.3, .015, .22), .2, (.9, .84, .7))
    for i in range(5):
        W.beam("rune", t + v(.1 + i * .04, .02, .3), t + v(.12 + i * .04, .1 + R.random() * .12, .28), .03, (.8, .8, .8))
    W.solid(*block(2., .9, .85))


def safe():
    W.cbox("iron", v(0, 0, 0), (1.2, 1.75, .75), 0, (1.1, 1.1, 1.1)); W.cbox("iron", v(0, .1, .36), (1., 1.55, .06), 0, (1.6, 1.6, 1.6))
    for y in (.3, .85, 1.4):
        W.beam("iron", v(-.55, y, .42), v(.55, y, .42), .05, (1.1, 1.1, 1.1), .12)
        for i in range(6):
            lathe("brass", v(-.45 + i * .18, y - .02, .46), [(0, .025), (.04, .025)], (1, 1, 1), 5)
    W.cbox("brass", v(.3, .98, .42), (.16, .22, .06)); W.solid(*block(1.2, 1.75, .8))


def mapboard():
    t = table(v(0, 0, 0), 2.4, 1.3, .8); W.cbox("weave", t, (2., .02, 1.1), .04, (.86, .76, .55))
    for i in range(9):
        a = t + v(R.uniform(-.9, .7), .025, R.uniform(-.45, .45)); W.beam("leather", a, a + v(R.uniform(.1, .4), 0, R.uniform(-.2, .2)), .02, (.4, .2, .12), .006)
    for i in range(6):
        lathe("brass" if i % 2 else "bone", t + v(-.8 + i * .3, .02, .25 - .17 * (i % 4)), [(0, .035), (.04, .02), (.1, .03), (.13, .01)], (1, 1, 1), 7)
    candle(t + v(-1.05, 0, .5)); candle(t + v(1.05, 0, -.5)); W.beam("steel", t + v(.5, .04, .1), t + v(.8, .04, .35), .03, (1, 1, 1), .01); W.solid(*block(2.4, .85, 1.35))


def washstand():
    t = table(v(0, 0, 0), .75, .5, .8); lathe("grain", t, [(0, .1), (.05, .2), (.1, .22), (.07, .18)], (.8, .78, .7), 12); lathe("grain", t + v(.27, 0, -.1), [(0, .06), (.1, .1), (.2, .05), (.26, .07)], (.8, .78, .7), 9); W.cloth(v(-.3, .75, .27), v(-.05, .75, .27), v(-.05, .35, .29), v(-.3, .35, .29), .02, (.86, .83, .75), .05, 4); W.solid(*block(.75, .85, .5))


def rug(col=(.42, .12, .09)):
    for w, d, c, y in ((2.6, 1.7, (.16, .13, .12), .012), (2.4, 1.5, col, .016), (1.9, 1.05, (.6, .46, .2), .02), (1.75, .9, tuple(.8 * k for k in col), .024)):
        W.quad("weave", [v(-w / 2, y, -d / 2), v(w / 2, y, -d / 2), v(w / 2, y, d / 2), v(-w / 2, y, d / 2)], [(0, 0), (w, 0), (w, d), (0, d)], c, UP)


def chandelier():
    """Hangs from the origin."""
    W.beam("iron", v(0, 0, 0), v(0, -.75, 0), .03, (1.1, 1.1, 1.1)); n = 10; r = .5; q = [v(math.cos(2 * math.pi * i / n) * r, -1., math.sin(2 * math.pi * i / n) * r) for i in range(n + 1)]
    for i in range(n):
        W.beam("wood", q[i], q[i + 1], .1, DARKWOOD, .07)
        if i % 2 == 0:
            candle(q[i] + UP * .04, .1); W.beam("iron", q[i], v(0, -.7, 0), .015, (1.1, 1.1, 1.1))


def sconce():
    """Wall light, the wall is at the back of the origin."""
    W.beam("iron", v(0, -.12, 0), v(0, .12, 0), .06, (1.1, 1.1, 1.1), .03); W.beam("iron", v(0, 0, 0), v(0, -.03, .16), .03, (1.1, 1.1, 1.1)); candle(v(0, -.03, .16), .13)


def hearthfire():
    """Burning logs for a fireplace."""
    for a, c in ((v(-.3, .08, .05), v(.28, .1, -.05)), (v(-.25, .1, -.1), v(.3, .09, .1)), (v(-.12, .2, .08), v(.2, .22, -.1))):
        homes.log(a, c, .06, (.5, .42, .36))
    for i in range(24):
        W.cbox("clod" if i % 3 else "lamp", v(R.gauss(0, .2), 0, R.gauss(0, .1)), (.09, .07, .09), R.random() * 3, (.5, .5, .5) if i % 3 else (1., .5, .25))
    flame(v(0, .1, 0), .17, .55); flame(v(.17, .1, .05), .1, .34, 3); flame(v(-.18, .1, .02), .11, .38, 3)


def tapestry(col=(.42, .10, .08)):
    W.beam("wood", v(-.75, 0, .06), v(.75, 0, .06), .07, DARKWOOD); W.cloth(v(-.68, 0, .06), v(.68, 0, .06), v(.68, -1.75, .1), v(-.68, -1.75, .1), .05, col, .12, 9)
    for g in range(12):
        a, b = math.pi / 6 * g, math.pi / 6 * (g + 1); W.beam("weave", v(math.cos(a) * .32, -.8 + math.sin(a) * .32, .13), v(math.cos(b) * .32, -.8 + math.sin(b) * .32, .13), .05, (.72, .58, .3), .02)
    W.beam("weave", v(0, -.5, .13), v(0, -1.3, .14), .06, (.72, .58, .3), .02)


def cradle():
    for s in (-1, 1):
        W.quad("wood", [v(-.4, .2, s * .16), v(.4, .2, s * .16), v(.45, .55, s * .27), v(-.45, .55, s * .27)], [(0, 0), (.8, 0), (.9, .4), (0, .4)], OAK, Z * s); W.quad("wood", [v(-.4, .2, s * .16), v(.4, .2, s * .16), v(.45, .55, s * .27), v(-.45, .55, s * .27)], [(0, 0), (.8, 0), (.9, .4), (0, .4)], OAK, -Z * s); W.beam("wood", v(s * .4, .06, -.32), v(s * .4, .06, .32), .07, DARKWOOD); plank(v(s * .42, .06, 0), (.05, .6, .4), OAK)
    W.boulder(v(0, .25, 0), (.8, .26, .36), 3, (.86, .82, .72), "cloth", False); W.solid(*block(.95, .6, .6))


def copyists():
    """Two sloped writing desks."""
    for x in (-.6, .6):
        plank(v(x, 0, 0), (.9, .85, .5)); W.quad("wood", [v(x - .5, .85, .3), v(x + .5, .85, .3), v(x + .5, 1.15, -.27), v(x - .5, 1.15, -.27)], [(0, 0), (1, 0), (1, .6), (0, .6)], OAK, UP + Z); W.quad("weave", [v(x - .25, .9, .24), v(x + .2, .9, .24), v(x + .2, 1.13, -.2), v(x - .25, 1.13, -.2)], [(0, 0), (.4, 0), (.4, .5), (0, .5)], (.92, .86, .7), UP + Z); candle(v(x + .38, 1.14, -.25), .1); stool(v(x, 0, .7))
    W.solid(*block(2., 1., .6))


def catch():
    """Fish on a wet stone table."""
    W.cbox("trim", v(0, .78, 0), (2.2, .12, .9), 0, PALE)
    for x in (-.8, .8):
        W.cbox("trim", v(x, 0, 0), (.3, .78, .7), 0, PALE)
    for i in range(13):
        p = v(-.9 + i * .15, .94, R.uniform(-.15, .15)); W.beam("scales", p - Z * .2, p + Z * .15, .09, tone((1, 1, .95)), .05); W.beam("scales", p + Z * .15, p + Z * .25, .12, (.8, .8, .8), .02)
    W.solid(*block(2.2, .9, .9))


NEW = {"bed": bed, "bed_red": lambda: bed(1.15, LINEN[2]), "bed_noble": lambda: bed(1.6, (.42, .10, .09), True), "bunk": bunk, "dining": dining, "dining_stools": lambda: dining(1.5, "stool"), "feast": feast, "round_table": round_table, "counter": counter, "kegs": kegs,
       "shelf_empty": shelf, "shelf_books": lambda: shelf(g_books), "shelf_jars": lambda: shelf(g_jars), "shelf_flasks": lambda: shelf(g_flasks), "shelf_cloth": lambda: shelf(g_cloth), "shelf_tools": lambda: shelf(g_tools), "shelf_metal": lambda: shelf(g_metal), "shelf_food": lambda: shelf(g_food), "shelf_boxes": lambda: shelf(g_boxes), "shelf_boots": lambda: shelf(g_boots), "shelf_candles": lambda: shelf(g_candles), "shelf_scrolls": lambda: shelf(g_scrolls),
       "cupboard": cupboard, "wardrobe": wardrobe, "chest": chest, "chest_iron": lambda: chest(True), "desk": desk, "workbench": workbench, "kitchen": kitchen, "oven": oven, "bath": bath, "loom": loom, "spinning": spinning, "rack": rack, "armour": armour, "altar": altar, "pews": pews, "stalls": stalls, "potter": potter, "alchemy": alchemy, "safe": safe, "mapboard": mapboard, "washstand": washstand,
       "rug": rug, "rug_green": lambda: rug((.16, .24, .15)), "chandelier": chandelier, "sconce": sconce, "hearthfire": hearthfire, "tapestry": tapestry, "tapestry_blue": lambda: tapestry((.14, .19, .3)), "cradle": cradle, "copyists": copyists, "catch": catch}
# Things from the yards that are at home indoors too.
OLD = "barrels crates sacks salt coal ore bench anvil forge grindstone tools pots kettles cauldron tubs ropes sails hay candles bread cheese books herbs flasks panes traps shields dummy hoops strongbox coffins stones carving fishrack oars boat planks slates scale sawhorse firewood timber ropewalk board net washing dyed cloaks handcart graves targets".split()
ALL = {**NEW, **{k: (lambda f: lambda: f(v(0, 0, 0)))(THINGS[k][0]) for k in OLD}}


def construct(name):
    fresh(sum(map(ord, name)) * 3 + 1); homes.SMOKE.clear(); W.chunk = "thing"; ALL[name]()


def measure(name):
    """Box around a piece: x0, x1, z0, z1, height."""
    construct(name); p = np.array([q for part in W.parts.values() for q in part.v] + [q for col in W.col.values() for q in col[0]]); W.parts.clear(); W.col.clear()
    return [float(k) for k in (p[:, 0].min(), p[:, 0].max(), p[:, 2].min(), p[:, 2].max(), p[:, 1].max())]


HANGS = {"rug", "rug_green", "chandelier", "sconce", "tapestry", "tapestry_blue", "hearthfire"}      # nobody bumps into these


def build(name):
    """Model of a piece with one convex body for every box. Everything stays inside the measured rectangle."""
    x0, x1, z0, z1, _ = measure(name); construct(name); W.col.clear()
    if name not in HANGS:
        boxed("thing", "box", limits=(x0, x1, z0, z1))
    export(name, folder="assets/castle/city/things"); return len(W.col)


if __name__ == "__main__":
    (ROOT / "assets/castle/city/things").mkdir(exist_ok=True)
    for name in [k for k in sys.argv[1:] if k in ALL] or list(ALL):
        print("things", name, build(name), "boxes")
