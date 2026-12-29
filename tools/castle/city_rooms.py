"""Inside of the houses of Valroche: linings, floors, stairs, hearths, rooms and what stands in them.

city_houses.py calls `plan_house` before a house is built, so partitions and chimneys agree with the
windows, and `fill` after it. Shell goes into the model of the house. Furniture, lights and the way
through the rooms go to data/valroche_rooms.json, scripts/world/valroche_houses.gd reads it.
"""
import json
import math
import random
import time

import numpy as np

import city_things
from kit import BOARD, DARKWOOD, R, ROOT, UP, W, at, tone, unit

X, Z = np.array([1., 0, 0]), np.array([0, 0, 1.])
PALE = (.8, .78, .72)
STONE, SOFT = .5, .24       # thickness of the walls
RUN = 4.4                   # length of a flight of stairs
STEEP = 3.55                # the same up to an attic
WAY = .42                   # half of a grown man with his elbows
SIZES = {}


def v(x, y, z):
    return np.array([x, y, z], float)


# Rooms: things by the walls, then `|`, things in the middle. The first ones matter most.
KINDS = {
    "common": "cupboard chest shelf_jars spinning bench | dining rug",
    "family": "cupboard loom chest shelf_jars cradle bench | dining",
    "work": "workbench shelf_tools shelf_boxes crates | dining_stools",
    "kitchen": "cauldron shelf_food cupboard barrels sacks | kitchen",
    "bed": "bed chest washstand wardrobe | rug",
    "beds": "bed bed_red chest washstand shelf_boots | rug_green",
    "family_bed": "bed cradle bed_red chest washstand |",
    "dorm": "bunk bunk bunk bunk chest shelf_boots washstand | round_table",
    "cell": "bed desk chest |",
    "noble": "tapestry cupboard shelf_books armour tapestry_blue chest wardrobe | feast rug",
    "noble_bed": "bed_noble wardrobe chest_iron washstand tapestry desk | rug",
    "study": "desk shelf_books shelf_scrolls chest_iron cupboard | rug_green",
    "tavern": "counter kegs shelf_jars bench barrels | dining round_table round_table dining_stools round_table",
    "taproom": "counter kegs cupboard bench | dining dining round_table",
    "guild": "counter rack shelf_scrolls armour tapestry targets chest_iron bench | mapboard dining round_table rug",
    "guard": "rack armour shields bench chest_iron cupboard | dining dining_stools",
    "armoury": "rack rack armour armour shelf_boots chest_iron |",
    "smithy": "forge workbench rack armour coal shelf_metal grindstone | anvil",
    "metal": "forge workbench shelf_metal coal crates | anvil",
    "locks": "workbench workbench shelf_metal chest_iron shelf_tools | dining_stools",
    "seals": "desk workbench shelf_boxes shelf_scrolls strongbox | round_table",
    "stone": "carving stones workbench shelf_tools graves | dining_stools",
    "roofer": "slates planks shelf_tools workbench | dining_stools",
    "pottery": "pots shelf_jars potter shelf_jars workbench | potter kitchen",
    "copper": "kettles shelf_metal workbench shelf_metal | anvil",
    "assay": "alchemy forge shelf_flasks shelf_boxes ore desk | round_table",
    "magic": "alchemy shelf_flasks shelf_books counter herbs shelf_flasks flasks | round_table rug",
    "wizard": "alchemy shelf_books cauldron shelf_flasks herbs desk | round_table",
    "herbs": "herbs alchemy shelf_flasks shelf_jars washstand | kitchen",
    "books": "counter shelf_books shelf_books shelf_books shelf_scrolls books desk | round_table rug",
    "shop": "counter shelf_boxes shelf_jars crates |",
    "shop_metal": "counter shelf_metal shelf_tools strongbox |",
    "shop_arms": "counter rack armour shields |",
    "shop_cloth": "counter shelf_cloth shelf_cloth cloaks |",
    "shop_glass": "counter panes shelf_flasks |",
    "shop_candles": "counter shelf_candles candles |",
    "shop_food": "counter shelf_food bread |",
    "shop_cheese": "counter shelf_food cheese barrels |",
    "shop_hooks": "counter ropes shelf_tools oars |",
    "shop_potion": "counter shelf_flasks herbs |",
    "shop_books": "counter shelf_books shelf_scrolls |",
    "fence": "counter shelf_boxes crates shelf_metal chest strongbox shelf_cloth | round_table",
    "thieves": "chest_iron rack shelf_boxes traps strongbox | dining",
    "bank": "counter desk safe strongbox shelf_scrolls bench | rug",
    "vault": "safe safe chest_iron strongbox chest_iron |",
    "office": "desk shelf_scrolls counter strongbox bench shelf_boxes | round_table",
    "archive": "shelf_scrolls shelf_books shelf_scrolls shelf_books shelf_scrolls copyists shelf_books | mapboard",
    "scribes": "copyists desk shelf_scrolls shelf_books copyists | dining_stools",
    "council": "tapestry shelf_scrolls desk tapestry_blue bench cupboard | feast rug",
    "votes": "counter board desk bench shelf_scrolls bench | dining",
    "school": "shelf_books copyists desk copyists shelf_flasks | dining dining",
    "sewing": "loom shelf_cloth spinning shelf_cloth washing | kitchen",
    "gold": "loom shelf_cloth desk spinning strongbox | round_table",
    "bakery": "oven shelf_food sacks bread sacks | kitchen",
    "laundry": "cauldron tubs washing tubs shelf_cloth | bath",
    "bathhouse": "cauldron bench washstand shelf_cloth tubs | bath bath bath",
    "refectory": "cupboard shelf_jars bench kegs | dining dining dining",
    "candles": "candles cauldron shelf_candles workbench | kitchen",
    "vestry": "wardrobe shelf_candles chest_iron wardrobe strongbox shelf_books shelf_cloth | rug",
    "coopers": "hoops workbench barrels grindstone planks | sawhorse",
    "saws": "planks workbench shelf_tools timber | sawhorse",
    "ropes": "ropes ropewalk shelf_boxes ropes |",
    "sails": "sails loom ropes shelf_cloth | kitchen",
    "nets": "net ropes oars shelf_boxes fishrack | dining_stools",
    "hunters": "traps shelf_boots rack chest targets | dining",
    "coffins": "coffins workbench planks tools graves | dining_stools",
    "carts": "handcart crates barrels tools sacks | sawhorse",
    "coalcellar": "coal firewood sacks tools coal |",
    "cellar": "barrels crates sacks shelf_food kegs |",
    "pantry": "shelf_food barrels sacks cupboard |",
    "wood": "firewood firewood tools timber |",
    "chapel": "altar | pews",
    "map": "desk shelf_scrolls board rack | mapboard",
    "lift": "ropes chest_iron rack tools desk | round_table",
    "steam": "bench tubs cauldron | bath",
    # Great open halls of the stores.
    "store_goods": "crates sacks barrels crates shelf_boxes sacks barrels crates counter | crates barrels",
    "store_salt": "salt sacks salt barrels sacks scale salt counter | salt salt",
    "store_ore": "ore ore shelf_boxes ore crates counter scale | ore",
    "store_tar": "barrels hoops barrels kegs barrels cauldron barrels | barrels barrels",
    "store_wood": "firewood timber firewood tools planks shelf_tools firewood | timber",
    "store_grain": "sacks sacks sacks sacks barrels scale sacks counter | sacks sacks",
    "store_food": "kegs barrels shelf_food kegs sacks shelf_food counter | barrels",
    "store_ropes": "ropes ropes sails ropewalk ropes shelf_boxes net | sails",
    "stable": "stalls stalls hay stalls hay tools | hay",
    "carpentry": "workbench planks timber workbench tools shelf_tools planks | sawhorse sawhorse",
    "boats": "planks oars workbench ropes shelf_tools barrels | boat boat",
    "fish": "catch barrels catch fishrack crates scale counter | catch catch",
    "smoke": "fishrack firewood barrels fishrack cauldron shelf_food | fishrack fishrack",
}
CENTRE_GAP = .95

# number: hall, front room, back room, rooms above
PROGRAMS = {
    3: ("council", "office", "archive", ["council", "study", "scribes"]), 4: ("noble", "study", "kitchen", ["noble_bed", "bed", "noble_bed", "family_bed", "study", "bed"]), 5: ("refectory", "herbs", "kitchen", ["bed", "cell", "cell", "dorm", "study", "cell"]), 6: ("archive", "office", "vault", ["scribes", "archive", "study"]),
    7: ("noble", "office", "kitchen", ["noble_bed", "study", "bed", "family_bed", "bed", "beds"]), 8: ("refectory", "chapel", "kitchen", ["cell", "cell", "cell"]), 9: ("bank", "vault", "office", []), 10: ("noble", "office", "kitchen", ["noble_bed", "council", "study", "family_bed", "bed", "beds"]), 11: ("guard", "office", "armoury", ["dorm", "armoury", "dorm"]),
    12: ("noble", "kitchen", "pantry", ["noble_bed", "bed", "family_bed", "study", "beds", "bed"]), 13: ("vestry", "vestry", "vault", []), 14: ("candles", "bed", "kitchen", ["bed", "study", "beds"]),
    15: ("store_goods",), 16: ("assay", "office", "kitchen", ["bed", "study", "family_bed"]), 17: ("store_salt",), 18: ("common", "carts", "kitchen", ["bed", "beds", "cellar"]), 19: ("metal", "shop_metal", "kitchen", ["beds", "bed", "family_bed"]), 20: ("seals", "office", "kitchen", ["family_bed", "study", "beds"]), 21: ("locks", "shop_metal", "kitchen", ["bed", "work", "family_bed"]), 22: ("refectory", "work", "kitchen", ["dorm", "beds", "dorm", "dorm", "beds", "beds"]),
    23: ("guard", "office", "armoury", ["dorm", "guard", "bed"]), 24: ("common", "carts", "office", ["dorm", "beds", "bed"]), 25: ("stable",), 26: ("common", "kitchen", "pantry", ["family_bed", "beds", "bed"]), 27: ("family", "kitchen", "bed", ["family_bed", "common", "beds", "family_bed", "bed", "beds"]), 28: ("smithy", "shop_arms", "armoury", ["bed", "work", "beds"]), 29: ("office", "seals", "archive", ["study", "shop_cloth", "bed"]), 30: ("scribes", "office", "kitchen", ["family_bed", "study", "bed"]), 31: ("scribes", "office", "kitchen", ["study", "beds", "bed", "family_bed", "beds", "bed"]),
    32: ("stone", "work", "kitchen", ["beds", "bed", "family_bed"]), 33: ("roofer", "kitchen", "pantry", ["family_bed", "bed", "family_bed"]), 34: ("pottery", "shop", "kitchen", ["bed", "family_bed", "beds"]), 35: ("copper", "shop_metal", "kitchen", ["family_bed", "beds", "bed"]), 36: ("refectory", "bed", "kitchen", ["family_bed", "beds", "bed", "beds", "family_bed", "beds"]), 37: ("store_salt",), 38: ("store_ore",), 39: ("refectory", "laundry", "kitchen", ["dorm", "dorm", "dorm", "dorm", "beds", "dorm"]), 40: ("taproom", "kitchen", "cellar", ["beds", "bed", "beds"]), 41: ("common", "coalcellar", "kitchen", ["family_bed", "bed", "beds"]), 42: ("family", "coalcellar", "kitchen", ["family_bed", "beds", "family_bed"]),
    45: ("school", "herbs", "kitchen", ["dorm", "study", "dorm", "dorm", "beds", "school"]), 46: ("guild", "office", "armoury", ["dorm", "map", "dorm"]), 47: ("hunters", "map", "kitchen", ["beds", "bed", "beds"]), 48: ("common", "wood", "kitchen", ["family_bed", "beds", "bed"]), 49: ("sewing", "shop_cloth", "kitchen", ["family_bed", "bed", "beds"]), 50: ("family", "wood", "kitchen", ["family_bed", "beds", "family_bed", "beds", "family_bed", "beds"]), 51: ("store_tar",), 52: ("carpentry",), 53: ("coopers", "cellar", "kitchen", ["family_bed", "beds", "family_bed"]), 54: ("refectory", "saws", "kitchen", ["dorm", "beds", "dorm", "dorm", "beds", "dorm"]), 55: ("hunters", "office", "kitchen", ["bed", "study", "beds"]), 56: ("guard", "office", "armoury", ["dorm", "guard", "bed"]),
    57: ("magic", "shop_potion", "herbs", ["wizard", "study", "bed"]), 58: ("work", "shop_glass", "kitchen", ["family_bed", "bed", "beds"]), 59: ("books", "shop_books", "study", ["archive", "bed", "study"]), 60: ("hunters", "work", "cellar", ["beds", "family_bed", "beds"]), 61: ("wizard", "herbs", "kitchen", ["wizard", "cell", "beds"]), 62: ("gold", "shop_cloth", "kitchen", ["gold", "beds", "family_bed", "beds", "bed", "family_bed"]), 63: ("family", "hunters", "kitchen", ["family_bed", "bed", "beds", "family_bed", "bed", "beds"]), 64: ("guild", "map", "kitchen", ["dorm", "bed", "dorm"]), 65: ("laundry", "sewing", "kitchen", ["family_bed", "bed", "sewing"]), 66: ("store_wood",), 67: ("hunters", "kitchen", "pantry", ["family_bed", "beds", "family_bed", "beds", "bed", "family_bed"]), 68: ("nets", "work", "kitchen", ["bed", "family_bed", "beds"]), 69: ("guard", "bed", "wood", []), 70: ("guard", "office", "kitchen", ["family_bed", "bed", "dorm"]),
    71: ("refectory", "chapel", "kitchen", ["dorm", "cell", "dorm"]), 73: ("votes", "office", "archive", ["council", "study", "scribes"]), 74: ("bakery", "shop_food", "pantry", ["family_bed", "bed", "beds"]), 76: ("candles", "shop_candles", "kitchen", ["family_bed", "bed", "beds"]), 77: ("tavern", "kitchen", "cellar", ["beds", "bed", "beds", "bed", "beds", "family_bed"]), 78: ("common", "work", "kitchen", ["bed", "family_bed", "study"]), 79: ("store_grain",), 80: ("store_food",), 81: ("refectory", "carts", "kitchen", ["dorm", "beds", "dorm", "dorm", "beds", "dorm"]), 82: ("carts", "kitchen", "cellar", ["family_bed", "beds", "family_bed"]), 83: ("common", "shop_cheese", "kitchen", ["family_bed", "bed", "beds"]), 84: ("family", "kitchen", "laundry", ["family_bed", "beds", "family_bed", "beds", "family_bed", "beds"]), 85: ("coffins", "office", "kitchen", ["bed", "family_bed", "beds"]),
    87: ("stone", "office", "kitchen", ["bed", "study", "family_bed"]), 88: ("refectory", "chapel", "kitchen", ["dorm", "school", "dorm", "dorm", "bed", "dorm"]), 89: ("sewing", "shop_cloth", "kitchen", ["family_bed", "bed", "family_bed"]), 90: ("fence", "shop", "thieves", ["bed", "thieves", "dorm"]), 91: ("bathhouse", "steam", "guard", []), 92: ("family", "bed", "kitchen", ["family_bed", "beds", "family_bed", "family_bed", "dorm", "family_bed"]), 93: ("refectory", "wood", "kitchen", ["dorm", "beds", "dorm", "dorm", "beds", "dorm"]), 94: ("ropes", "work", "kitchen", ["family_bed", "beds", "family_bed"]), 95: ("family", "laundry", "kitchen", ["beds", "family_bed", "beds", "family_bed", "beds", "bed"]), 96: ("bakery", "shop_food", "kitchen", ["family_bed", "bed", "beds"]), 97: ("family", "kitchen", "pantry", ["family_bed", "common", "beds", "family_bed", "bed", "beds"]), 98: ("lift", "office", "kitchen", ["bed", "study", "beds"]),
    99: ("map", "office", "kitchen", ["bed", "study", "family_bed"]), 100: ("office", "archive", "vault", ["office", "scribes", "bed"]), 101: ("store_wood",), 102: ("store_tar",), 103: ("carpentry_", "saws", "kitchen", ["family_bed", "beds", "beds"]), 104: ("store_ropes",), 105: ("sails", "sewing", "kitchen", ["family_bed", "bed", "beds"]), 106: ("store_ore",), 107: ("store_salt",), 108: ("refectory", "laundry", "kitchen", ["dorm", "dorm", "dorm", "dorm", "beds", "dorm"]), 109: ("refectory", "bed", "kitchen", ["dorm", "beds", "family_bed", "beds", "dorm", "beds"]), 110: ("boats",), 111: ("ropes", "cellar", "kitchen", ["family_bed", "beds", "bed"]), 112: ("fish",), 113: ("smoke", "smoke", "store_wood", []), 114: ("nets", "kitchen", "pantry", ["family_bed", "beds", "family_bed", "beds", "family_bed", "beds"]), 115: ("taproom", "kitchen", "pantry", ["family_bed", "bed", "beds"]), 116: ("nets", "shop_hooks", "kitchen", ["family_bed", "bed", "beds"]), 117: ("carpentry_", "nets", "kitchen", ["family_bed", "beds", "family_bed"]), 118: ("lift", "work", "kitchen", ["family_bed", "bed", "beds"]), 119: ("refectory", "chapel", "kitchen", ["dorm", "bed", "dorm"]), 120: ("guard", "cellar", "wood", []),
}
PROGRAMS.update({
    122: ("taproom", "kitchen", "cellar", ["dorm", "bed", "dorm"]), 123: ("nets", "kitchen", "pantry", ["family_bed", "beds", "bed"]), 124: ("store_fish",), 125: ("nets", "work", "kitchen", ["bed", "beds", "bed"]),
    126: ("refectory", "bed", "kitchen", ["dorm", "dorm", "dorm"]), 127: ("smithy", "coalcellar", "kitchen", ["bed", "beds", "bed"]), 128: ("coopers", "cellar", "kitchen", ["family_bed", "beds", "bed"]), 129: ("candles", "coalcellar", "cellar", []),
    130: ("family", "nets", "kitchen", ["family_bed", "beds", "family_bed"]), 131: ("magic_", "shop", "kitchen", ["bed", "study", "bed"]), 132: ("store_coal",), 133: ("family", "kitchen", "pantry", ["beds", "family_bed", "beds"]),
    134: ("store_ropes",), 135: ("laundry", "sewing", "kitchen", ["bed", "beds", "bed"]), 136: ("work", "shop", "kitchen", ["family_bed", "bed", "beds"]), 137: ("hunters", "kitchen", "pantry", ["bed", "beds", "bed"]),
    138: ("hunters", "work", "kitchen", ["beds", "bed", "beds"]), 139: ("store_food",), 140: ("ropes", "sewing", "kitchen", ["family_bed", "beds", "bed"]), 141: ("common", "shop_cloth", "kitchen", ["bed", "study", "beds"]),
    142: ("school", "kitchen", "pantry", ["dorm", "study", "dorm"]), 143: ("boats",),
})
KINDS.update({"store_fish": "catch barrels salt catch barrels scale tubs counter | catch barrels", "store_coal": "coal coal sacks coal firewood tools counter | coal",
    "magic_": "counter shelf_boxes crates tapestry chest shelf_jars traps | round_table rug"})
KINDS["carpentry_"] = "workbench planks shelf_tools timber oars | sawhorse"
RAW = {"smithy", "metal", "guard", "vestry", "bathhouse", "smoke", "candles", "stone", "bank"}
STONE_FLOOR = {"smithy", "metal", "stable", "bakery", "laundry", "bathhouse", "steam", "kitchen", "chapel", "guard", "armoury", "pottery", "stone", "copper", "smoke", "fish", "cellar", "vault", "coalcellar", "council", "noble", "bank"}


# --- shell ----------------------------------------------------------------------------------
def lining(f, T, y0, y1, holes, mat, col, back, top=None):
    """Inner side of a wall with niches for the windows behind it."""
    lo, hi = T, f.l - T; n = -f.n; p = lambda s, y, o=0.: f.at(s, y, -T + o); marks = sorted({lo, hi} | {min(hi, max(lo, s)) for h in holes for s in h[:2]} | ({f.l / 2} if top else set()))
    roof = top or (lambda s: y1)
    for a, b in zip(marks, marks[1:]):
        if b - a < 1e-3:
            continue
        h = next((h for h in holes if h[0] < (a + b) / 2 < h[1]), None)
        for ya, yb, za, zb in ((y0, y0, roof(a), roof(b)),) if not h else ((y0, y0, h[2], h[2]), (h[3], h[3], roof(a), roof(b))):
            if za - ya > .01 or zb - yb > .01:
                W.quad(mat, [p(a, ya), p(b, yb), p(b, zb), p(a, za)], [(a, ya), (b, yb), (b, zb), (a, za)] if mat != "wood" else [(ya, a), (yb, b), (zb, b), (za, a)], col, n)
    for s0, s1, h0, h1, kind in holes:
        d = T + .68 if kind == "bay" else T - back; c = tuple(.86 * k for k in col)
        for s, side in ((s0, f.t), (s1, -f.t)):
            W.quad(mat, [p(s, h0), p(s, h1), p(s, h1, d), p(s, h0, d)], [(0, h0), (0, h1), (d, h1), (d, h0)], c, side)
        W.quad(mat, [p(s0, h1), p(s1, h1), p(s1, h1, d), p(s0, h1, d)], [(s0, 0), (s1, 0), (s1, d), (s0, d)], c, -UP)
        if kind == "door":
            continue
        W.quad("wood", [p(s0, h0), p(s1, h0), p(s1, h0, d), p(s0, h0, d)], [(s0, 0), (s1, 0), (s1, d), (s0, d)], (.5, .42, .33), UP); q = [p(s0, h0, d - .01), p(s1, h0, d - .01), p(s1, h1, d - .01), p(s0, h1, d - .01)]
        if kind == "gate":
            W.quad("dark", q, [(0, 0)] * 4, (1, 1, 1), n); m = round((s1 - s0) / .3)
            for i in range(m):
                x = s0 + (s1 - s0) * (i + .5) / m; W.beam("wood", p(x, h0 + .03, d - .05), p(x, h1, d - .05), (s1 - s0) / m * .95, tone((.6, .48, .35), .75, 1.12), .06)
            for y in (h0 + .5, h0 + (h1 - h0) * .72):
                W.beam("wood", p(s0, y, d - .12), p(s1, y, d - .12), .1, (.5, .4, .3), .2)
            W.beam("iron", p((s0 + s1) / 2 - .7, h0 + 1.25, d - .2), p((s0 + s1) / 2 + .7, h0 + 1.25, d - .2), .06, (1.2, 1.2, 1.2), .12); continue
        W.quad("dark", q, [(0, 0)] * 4, (4, 5, 8), n); chunk, W.chunk = W.chunk, "Daylight"; W.quad("lamp", [k + n * .012 for k in q], [(0, 0), (1, 0), (1, 1), (0, 1)], (.42, .95, 2.), n); W.chunk = chunk
        m = max(2, round((s1 - s0) / .45))
        for i in range(m + 1):
            x = s0 + (s1 - s0) * i / m; W.beam("wood", p(x, h0, d - .05), p(x, h1, d - .05), .05, DARKWOOD)
        for y in (h0 + .02, h0 + (h1 - h0) * .6, h1 - .02):
            W.beam("wood", p(s0, y, d - .05), p(s1, y, d - .05), .05, DARKWOOD)


def pieces(x0, x1, z0, z1, hole):
    """Rectangle without the opening of the stairs."""
    if not hole:
        return [(x0, x1, z0, z1)]
    a, b, c, d = hole; return [q for q in ((x0, a, z0, z1), (b, x1, z0, z1), (a, b, z0, c), (a, b, d, z1)) if q[1] - q[0] > .02 and q[3] - q[2] > .02]


def boards(a, b, c, d, y, col, up, wide, lap):
    """Planks along x with butt joints. Each has its own grain and shade."""
    n = max(1, round((d - c) / wide)); w = (d - c) / n
    for i in range(n):
        z = c + w * i; x = a - R.random() * lap
        while x < b:
            e = x + lap * R.uniform(.8, 1.2); p, q = max(a, x), min(b, e); x = e
            if q - p > .02:
                u, k = R.random() * 5, R.random() * 5; g = .011 if up[1] > 0 else .006
                W.quad("wood", [v(p + g, y, z + g), v(q - g, y, z + g), v(q - g, y, z + w - g), v(p + g, y, z + w - g)], [(u, k), (u + (q - p) * .8, k), (u + (q - p) * .8, k + w * .9), (u, k + w * .9)], tone(col, .72, 1.12), up)


def deck(x0, x1, z0, z1, y, hole=None, mat="wood", col=(.52, .43, .33)):
    for a, b, c, d in pieces(x0, x1, z0, z1, hole):
        if mat == "wood":
            W.quad("dark", [v(a, y - .012, c), v(b, y - .012, c), v(b, y - .012, d), v(a, y - .012, d)], [(0, 0)] * 4, (1, 1, 1), UP); boards(a, b, c, d, y, col, UP, .27, 3.2)
        else:
            W.quad(mat, [v(a, y, c), v(b, y, c), v(b, y, d), v(a, y, d)], [(a, c), (b, c), (b, d), (a, d)], col, UP)
        W.solid([v(a, y, c), v(b, y, c), v(b, y, d), v(a, y, d)], [(0, 1, 2, 3)])


def ceiling(x0, x1, z0, z1, y, hole=None):
    for a, b, c, d in pieces(x0, x1, z0, z1, hole):
        W.quad("dark", [v(a, y + .012, c), v(b, y + .012, c), v(b, y + .012, d), v(a, y + .012, d)], [(0, 0)] * 4, (1, 1, 1), -UP); boards(a, b, c, d, y, (.42, .35, .28), -UP, .36, 3.)
    n = round((x1 - x0) / 1.5)
    for i in range(n + 1):
        x = x0 + .12 + (x1 - x0 - .24) * i / n; a = hole[3] if hole and hole[0] - .15 < x < hole[1] + .15 else z0; W.beam("wood", v(x, y - .1, a), v(x, y - .1, z1), .19, tone(DARKWOOD, .95, 1.15), .22)
    if hole:
        a, b, c, d = hole
        for p, q in ((v(a, 0, c), v(a, 0, d)), (v(b, 0, c), v(b, 0, d)), (v(a, 0, d), v(b, 0, d)), (v(a, 0, c), v(b, 0, c))):
            W.beam("wood", at(p, y + .08), at(q, y + .08), .1, DARKWOOD, .34)


def flight(xs, way, z0, z1, y0, y1, closet, RUN=RUN):
    n = round((y1 - y0) / .185); rise = (y1 - y0) / n; g = RUN / n
    for i in range(n):
        x = xs + way * g * i; W.box("wood", v(min(x, x + way * g), y0 + rise * i - (.0 if i else 0), z0), X * g, Z * (z1 - z0), UP * rise, tone((.5, .41, .31), .92, 1.06), bottom=True)
    a, b = v(xs, y0, 0), v(xs + way * RUN, y1, 0)
    for z in (z0 + .03, z1):
        W.beam("wood", a + Z * z + UP * .02, b + Z * z - UP * .1, .07, DARKWOOD, .34)
    W.solid([v(xs, y0, z0), v(xs, y0, z1), v(xs + way * RUN, y1, z1), v(xs + way * RUN, y1, z0)], [(0, 1, 2, 3)])
    for i in range(6):
        k = (i + .3) / 6; p = a + (b - a) * k + Z * (z1 - .02); W.beam("wood", p, p + UP * .95, .06, DARKWOOD)
    W.beam("wood", a + Z * (z1 - .02) + UP * 1., b + Z * (z1 - .02) + UP * .95, .08, tone(DARKWOOD)); k = .62; m = a + (b - a) * k
    W.solid([a + Z * z1, b + Z * z1, b + Z * z1 + UP * .9, a + Z * z1 + UP * .9], [(0, 1, 2, 3)])
    if closet:      # boarded store under the stairs
        W.quad("wood", [at(a, y0) + Z * z1, at(m, y0) + Z * z1, m + Z * z1], [(0, 0), (0, 2.7), (2, 2.7)], (.36, .29, .22), Z); W.quad("wood", [at(m, y0) + Z * z0, at(m, y0) + Z * z1, m + Z * z1, m + Z * z0], [(0, 0), (0, 1.1), (2, 1.1), (2, 0)], (.36, .29, .22), X * way)
        W.solid([at(a, y0) + Z * z1, at(m, y0) + Z * z1, m + Z * z1], [(0, 1, 2)]); W.solid([at(m, y0) + Z * z0, at(m, y0) + Z * z1, m + Z * z1, m + Z * z0], [(0, 1, 2, 3)])


def partition(p, q, y0, y1, gaps, col, mat="plaster"):
    """Thin inner wall. gaps are the middles of doorways a metre wide."""
    p, q = at(p, 0), at(q, 0); l = float(np.linalg.norm(q - p)); t = (q - p) / l; n = np.cross(t, UP); h = 2.12; s = 0.
    for a, b, low in [k for g in sorted(gaps) for k in ((None, g - .58, 0), (g - .58, g + .58, h))] + [(None, l, 0)]:
        a = s if a is None else a; s = b
        if b - a < .02:
            continue
        for e in (-1, 1):
            W.quad(mat, [at(p + t * k + n * e * .08, y) for k, y in ((a, y0 + low), (b, y0 + low), (b, y1), (a, y1))], [(a, low), (b, low), (b, y1 - y0), (a, y1 - y0)] if mat != "wood" else [(low, a), (low, b), (y1 - y0, b), (y1 - y0, a)], col, n * e)
            if not low:
                W.solid([at(p + t * k + n * e * .08, y) for k, y in ((a, y0), (b, y0), (b, y1), (a, y1))], [(0, 1, 2, 3)]); W.beam("wood", at(p + t * a + n * e * .09, y0 + .08), at(p + t * b + n * e * .09, y0 + .08), .05, DARKWOOD, .16)
        if low:
            W.quad("wood", [at(p + t * k + n * e * .08, y0 + h) for k, e in ((a, -1), (b, -1), (b, 1), (a, 1))], [(0, 0), (1, 0), (1, .2), (0, .2)], DARKWOOD, -UP); W.beam("wood", at(p + t * (a - .1), y0 + h + .04), at(p + t * (b + .1), y0 + h + .04), .24, DARKWOOD, .16)
            for k in (a - .05, b + .05):
                W.beam("wood", at(p + t * k, y0), at(p + t * k, y0 + h + .1), .13, DARKWOOD, .24)
    k = max(1, round(l / 2.2))
    for i in range(k + 1):
        s = min(l - .06, max(.06, l * i / k))
        if not any(abs(s - g) < .62 for g in gaps):
            W.beam("wood", at(p + t * s, y0), at(p + t * s, y1), .13, tone(DARKWOOD), .2)


def breast(x, z, y0, y1, half, mouths=()):
    """Chimney going up through a floor. mouths are the sides (+1, -1 along x) where the fire is open."""
    d = .48
    if not mouths:
        W.box("ashlar", v(x - d, y0, z - half), X * 2 * d, Z * 2 * half, UP * (y1 - y0), (.95, .95, .93), uv=(R.random() * 8,)); block(x - d, x + d, y0, y1, z - half, z + half); return
    for s in (-1, 1):
        W.box("ashlar", v(x - d, y0, z + s * half - (.28 if s > 0 else 0)), X * 2 * d, Z * .28, UP * 1.12, (.95, .95, .93), uv=(R.random() * 8,)); block(x - d, x + d, y0, y1, *sorted((z + s * half, z + s * (half - .28))))
    W.box("ashlar", v(x - d, y0 + 1.3, z - half), X * 2 * d, Z * 2 * half, UP * (y1 - y0 - 1.3), (.95, .95, .93), uv=(R.random() * 8,), bottom=True); W.box("trim", v(x - d - .07, y0 + 1.1, z - half - .07), X * (2 * d + .14), Z * (2 * half + .14), UP * .22, PALE, bottom=True); W.box("flags", v(x - d - .45, y0 + .005, z - half - .1), X * (2 * d + .9), Z * (2 * half + .2), UP * .035, (.7, .68, .62))
    for s in (-1, 1):
        if s not in mouths:
            W.box("ashlar", v(x + (s * d if s < 0 else d - .2), y0, z - half + .2), X * .2, Z * (2 * half - .4), UP * 1.2, (.35, .33, .32), uv=(1.,))
    block(x - d, x + d, y0, y0 + 1.2, z - half, z + half)


def block(x0, x1, y0, y1, z0, z1):
    W.solid([v(x, y, z) for y in (y0, y1) for x, z in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)])


# --- plan -----------------------------------------------------------------------------------
def clear_line(spots, lo, hi):
    """Place between lo and hi that is farthest from every window. spots = (middle, half width)."""
    c = np.linspace(lo, hi, 60); near = lambda x: min([abs(x - m) - h for m, h in spots] + [.6]); return float(max(c, key=lambda x: (round(near(x), 2), -abs(x - (lo + hi) / 2))))


def plan_house(b, windows, side, stacks):
    """Chooses partitions and chimneys. windows = (x, half width) on the front of the upper floors."""
    w, d = b["w"], b["d"]; lo = 1.75; hi = min(3.5, w / 2 - 3.6); p = side * clear_line([(side * x, h) for x, h in windows], lo, hi); q = -side * clear_line([(-side * x, h) for x, h in windows], 1.6, hi)
    z = max(1.1, min(1.9, d / 2 - 2.95 - .8)); e, m = w / 2 - STONE - .47, max(1.15, (d / 2 - 2.4) / 2)
    return dict(p=p, q=q, z=z, side=side, stacks=[(p, z), (side * e, -m), (-side * e, m)][:stacks])


def fill(b, number, plan, floors, openings, look):
    """floors = (y of the floor, y of the ceiling, four Faces, soft?)."""
    program = PROGRAMS[number]; w, d = b["w"], b["d"]; out = dict(rooms=[], spots=[], things=[], lights=[], walk=[], door=None); rnd = random.Random(number * 31 + 5); open_hall = len(program) == 1; W.chunk = "inside"
    SLEEP.update(need=PEOPLE.get(number, 0), rnd=random.Random(number * 17 + 3), coming=[sum(map(berths, " ".join(KINDS[k] for k in program[3][i:i + 3]).split())) for i in range(0, 9, 3)] if not open_hall else [])
    p, q, zc, side = plan["p"], plan["q"], plan["z"], plan["side"]; xs, way = p - side * 1.38, -side; zb = -d / 2 + STONE; stair = (min(xs, xs + way * RUN), max(xs, xs + way * RUN), zb + .02, zb + 1.17); hole = (min(xs + way * 1.2, xs + way * (RUN + .02)), max(xs + way * 1.2, xs + way * (RUN + .02)), zb - .26, zb + 1.2)
    lime = look["lime"]; rooms = []
    for j, (y0, y1, faces, soft) in enumerate(floors):
        T = SOFT if soft else STONE; back = .02 if soft else .3; x0, x1 = -w / 2 + T, w / 2 - T; z0, z1 = -d / 2 + T, float(faces[0].p[2]) - T; top = y1 if open_hall else y1 - .02
        mat, col = ("wood", tuple(.62 * k for k in lime)) if soft and look["up"] == "boards" else ("ashlar", (1.02, 1., .95)) if program[0] in RAW or open_hall else ("plaster", tuple(min(1.1, 1.12 * k) for k in lime)); tall = []
        for i, f in enumerate(faces):
            hs = []
            for g, s0, s1, h0, h1, kind in openings:
                if y0 - .3 < h0 < y1 and abs(np.dot(g.n, f.n) - 1) < .01:
                    e = np.dot(g.p - f.p, f.t); a, c = s0 + e, s1 + e; hs.append((a, c, h0, h1, kind)); m0, m1 = f.at(a, 0), f.at(c, 0); tall.append((min(m0[0], m1[0]) - .1, max(m0[0], m1[0]) + .1, min(m0[2], m1[2]) - .75, max(m0[2], m1[2]) + .75) if i % 2 == 0 else (min(m0[0], m1[0]) - .75, max(m0[0], m1[0]) + .75, min(m0[2], m1[2]) - .1, max(m0[2], m1[2]) + .1))
            for a, c in ([(y0, look["G"]), (look["G"], y1)] if open_hall and y1 - look["G"] > .5 else [(y0, top)]):
                lining(f, T, a, c, [h for h in hs if a - .3 < h[2] < c], mat, col, back)
            for g, slope in look["ends"] if open_hall else ():
                if abs(np.dot(g.n, f.n) - 1) < .01:
                    lining(g, T, y1, y1, [(s0, s1, h0, h1, "window") for o, s0, s1, h0, h1, _ in openings if o is g and h0 > y1], mat, col, back, slope)
            cuts = sorted([T, f.l - T] + [s for h in hs if h[4] == "door" for s in h[:2]]); zz = f.p[1]
            for a, c in zip(cuts[::2], cuts[1::2]):     # walls hold from inside and from the street
                for o in (-T, 0.):
                    W.solid([f.at(a if a > T else 0, y0 - 2 if j == 0 else y0, o), f.at(c if c < f.l - T else f.l, y0 - 2 if j == 0 else y0, o), f.at(c if c < f.l - T else f.l, y1, o), f.at(a if a > T else 0, y1, o)], [(0, 1, 2, 3)])
            for h in hs:
                if h[4] == "door":
                    for s in h[:2]:
                        W.solid([f.at(s, y0, 0), f.at(s, y0, -T), f.at(s, h[3], -T), f.at(s, h[3], 0)], [(0, 1, 2, 3)])
                    W.solid([f.at(h[0], h[3]), f.at(h[1], h[3]), f.at(h[1], y1), f.at(h[0], y1)], [(0, 1, 2, 3)]); door_x = float(f.at((h[0] + h[1]) / 2, 0)[0]); a, c = f.at(h[0], y0), f.at(h[1], y0)
                    W.quad("trim", [a, c, c - f.n * T, a - f.n * T], [(0, 0), (1.2, 0), (1.2, .5), (0, .5)], PALE, UP); W.solid([a + f.n * .1, c + f.n * .1, c - f.n * T, a - f.n * T], [(0, 1, 2, 3)]); out["door"] = [round(float(k), 3) for k in f.at(h[0], 0, -.24)]
                    n = 12       # the arch seen from inside
                    for k in range(n):
                        e0, e1 = -1 + 2 * k / n, -1 + 2 * (k + 1) / n; mid, r = (h[0] + h[1]) / 2, (h[1] - h[0]) / 2; g = lambda e: 1.95 + .4 * math.sqrt(max(0, 1 - e * e)); W.quad("trim", [f.at(mid + r * e0, g(e0), -.335), f.at(mid + r * e1, g(e1), -.335), f.at(mid + r * e1, h[3], -.335), f.at(mid + r * e0, h[3], -.335)], [(0, 0), (.1, 0), (.1, .3), (0, .3)], PALE, -f.n)
        for x in (x0, x1):
            for z in (z0, z1):
                W.beam("wood", v(x, y0, z), v(x, top, z), .2, DARKWOOD)
        cut = hole if j else None; above = hole if j + 1 < len(floors) else None; kind = program[0]
        flat = open_hall or (j == 0 and kind in STONE_FLOOR); deck(x0, x1, z0, z1, y0, cut, "flags" if flat else "wood", (.8, .77, .7) if flat else (.52, .43, .33))
        if not open_hall and j == 0:
            ceiling(x0, x1, z0, z1, y1 - .22, above)
        blocks = []; doors = []; hard = []
        for a, c in plan["stacks"]:
            wide = .75 if j == 0 else .52; mouths = () if j else ((-side, side) if abs(a - p) < .01 and program[1] in ("kitchen", "bed", "study", "office", "refectory", "chapel", "smoke", "steam") else (-side,) if abs(a - p) < .01 else (-1 if a > 0 else 1,)); breast(a, c, y0, y1 - .2, wide, mouths)
            hard.append((a - .48, a + .48, c - wide, c + wide)); blocks.append(hard[-1])
            for m in mouths:
                blocks.append((min(a, a + m * 1.35), max(a, a + m * 1.35), c - wide - .1, c + wide + .1))
            if mouths:
                out["things"].append(["hearthfire", a, y0 + .04, c, 90]); out["lights"].append([a + mouths[0] * .75, y0 + .75, c, 2.3, 10.5])
        if open_hall:
            for i in (-1, 1):       # posts under the great roof
                for k in range(3):
                    x, z = (x1 - x0) * (k - 1) / 3.2, i * d * .21
                    if not (z > 0 and abs(x - door_x) < 1.2):
                        W.beam("wood", v(x, y0, z), v(x, look["ridge"](z) - .3, z), .28, DARKWOOD); W.cbox("trim", v(x, y0, z), (.5, .3, .5), 0, PALE); W.beam("wood", v(x, y1 - .5, z), v(x + .9, y1 + .5, z), .15, DARKWOOD); W.beam("wood", v(x, y1 - .5, z), v(x - .9, y1 + .5, z), .15, DARKWOOD); W.cbox_solid(v(x, y0, z), .35, 3); hard.append((x - .25, x + .25, z - .25, z + .25)); blocks.append(hard[-1])
                W.beam("wood", v(x0, y1 + .5, i * d * .21), v(x1, y1 + .5, i * d * .21), .26, DARKWOOD, .32)
            for k in range(5):
                x = x0 + .4 + (x1 - x0 - .8) * k / 4; W.beam("wood", v(x, y1 - .1, z0), v(x, y1 - .1, z1), .26, DARKWOOD, .32)
            blocks.append((door_x - .8, door_x + .8, z1 - 1.7, z1 + .1)); rooms.append((program[0], x0, x1, z0, z1, y0, y1, j)); doors.append((door_x, z1 - .7)); out["walk"] = [[door_x, 0., d / 2 + 2.4], [door_x, y0, z1 - .7]]; path = place_rooms(rooms, blocks, hard, tall, doors, out, rnd, (x0, x1, z0, z1), y0, goal=(door_x, 0.)); out["walk"] += [[a, y0, c] for a, c in path]; continue
        if j == 0:
            split = -.15; zf = (zc + .75 + z1) / 2 + .05; zk = (zb + 1.35 + split) / 2; partition(v(p, 0, z0), v(p, 0, z1), y0, y1 - .2, [zf - z0, zk - z0], col, mat if mat != "ashlar" else "plaster"); a, c = sorted((p, side * x1)); partition(v(a, 0, split), v(c, 0, split), y0, y1 - .2, [], col, mat if mat != "ashlar" else "plaster")
            hall = sorted((p - side * .08, -side * x1)); rooms = [(program[0], *hall, z0, z1, y0, y1, j), (program[1], *sorted((p + side * .08, side * x1)), split + .08, z1, y0, y1, j), (program[2], *sorted((p + side * .08, side * x1)), z0, split - .08, y0, y1, j)]
            blocks += [(p - .95, p + .95, zf - .6, zf + .6), (p - .95, p + .95, zk - .6, zk + .6), (door_x - .8, door_x + .8, z1 - 1.5, z1 + .1)]; doors = [(door_x, z1 - .6), (p - side * .7, zf), (p + side * .7, zf), (p - side * .7, zk), (p + side * .7, zk)]
            out["walk"] = [[door_x, 0., d / 2 + 2.4], [door_x, y0, z1 - .6]]; walls = [(p - .1, p + .1, z0, zk - .58), (p - .1, p + .1, zk + .58, zf - .58), (p - .1, p + .1, zf + .58, z1), (*sorted((p, side * x1)), split - .1, split + .1)]
            if len(floors) > 1:
                flight(xs, way, stair[2], stair[3], y0, floors[1][0], True); hard.append((stair[0], stair[1], z0, stair[3] + .05)); blocks.append(hard[-1]); foot = (xs - way * .55, (stair[2] + stair[3]) / 2); blocks.append((foot[0] - .5, foot[0] + .5, z0, stair[3] + .9)); doors.append(foot)
            path = place_rooms(rooms, blocks, hard, tall, doors, out, rnd, (x0, x1, z0, z1), y0, walls, goal=doors[-1])
            out["walk"] += [[a, y0, c] for a, c in path]
            if len(floors) > 1:
                out["walk"] += [[xs, y0, foot[1]], [xs + way * RUN, floors[1][0], foot[1]], [xs + way * (RUN + .35), floors[1][0], foot[1]]]
            continue
        line = zb + 2.5; parts = sorted((p, q)); gaps = []; rooms = []; xs3 = [x0, parts[0], parts[1], x1]; names = program[3][(j - 1) * 3:(j - 1) * 3 + 3]
        for i in range(3):
            a, c = xs3[i] + (.08 if i else 0), xs3[i + 1] - (.08 if i < 2 else 0); m = (a + c) / 2; gaps.append(m); rooms.append((names[i % len(names)], a, c, line + .08, z1, y0, y1, j)); blocks.append((m - .6, m + .6, line - .95, line + 1.05)); doors += [(m, line - .6), (m, line + .7)]
        last = j + 1 == len(floors); loft = None
        if last and look.get("roof"):
            loft = Attic(look["roof"], y1, x0, x1, z0, z1); up = loft.rise > 3.9 and loft.stairs(rooms, line, hard); loft = loft if up else None
        if loft:        # the doorway of that room moves to the foot of the flight
            i, sx, sway, door = up; m = gaps[i]; gaps[i] = door; doors = [(door, c) if a == m else (a, c) for a, c in doors]; k = next(k for k, q in enumerate(blocks) if abs(q[0] - m + .6) < 1e-6 and abs(q[2] - line + .95) < 1e-6); blocks[k] = (door - .6, door + .6, line - .95, line + 2.)
            sz = line + .7; send = sx + sway * STEEP; well = (*sorted((sx + sway * .9, send)), line + .1, line + 1.27); flight(sx, sway, line + .12, line + 1.22, y0, y1, True, STEEP); hard.append((min(sx, send), max(sx, send), line, line + 1.27)); blocks.append(hard[-1])
        ceiling(x0, x1, z0, z1, y1 - .22, well if loft else above)
        inner = mat if mat != "ashlar" else "plaster"; partition(v(x0, 0, line), v(x1, 0, line), y0, y1 - .2, [g - x0 for g in gaps], col, inner); walls = []
        for a, c in zip([x0] + [g + .58 for g in gaps], [g - .58 for g in gaps] + [x1]):
            walls.append((a, c, line - .1, line + .1))
        for a in parts:
            partition(v(a, 0, line), v(a, 0, z1), y0, y1 - .2, [], col, inner); walls.append((a - .1, a + .1, line, z1))
        hard.append((hole[0], hole[1], z0, stair[3] + .05)); blocks.append(hard[-1]); end = (xs + way * (RUN + .5), (stair[2] + stair[3]) / 2); blocks.append((end[0] - .55, end[0] + .55, z0, stair[3] + .9)); doors.append(end)
        a, c = hole[0], hole[1]; rail = v(a, y0, stair[3] + .06), v(c, y0, stair[3] + .06); near = hole[0] if way > 0 else hole[1]
        W.beam("wood", rail[0] + UP, rail[1] + UP, .09, DARKWOOD); W.solid([rail[0], rail[1], rail[1] + UP, rail[0] + UP], [(0, 1, 2, 3)])
        for i in range(10):
            k = rail[0] + (rail[1] - rail[0]) * i / 9; W.beam("wood", k, k + UP, .05 if i % 9 else .11, DARKWOOD)
        if last:
            W.beam("wood", v(near, y0 + 1, z0), v(near, y0 + 1, stair[3]), .09, DARKWOOD); W.solid([v(near, y0, z0), v(near, y0, stair[3]), v(near, y0 + 1, stair[3]), v(near, y0 + 1, z0)], [(0, 1, 2, 3)])
        else:
            flight(xs, way, stair[2], stair[3], y0, floors[j + 1][0], False); hard.append((stair[0], stair[1], z0, stair[3] + .05)); blocks.append(hard[-1]); foot = (xs - way * .55, (stair[2] + stair[3]) / 2); blocks.append((foot[0] - .5, foot[0] + .5, z0, stair[3] + .9)); doors.append(foot)
        rooms.append(("hallway", x0, x1, z0, line - .08, y0, y1, j)); path = place_rooms(rooms, blocks, hard, tall, doors, out, rnd, (x0, x1, z0, z1), y0, walls, start=end, goal=(up[3], line + .7) if loft else doors[-1] if not last else doors[1])
        out["walk"] += [[a, y0, c] for a, c in path]
        if not last:
            out["walk"] += [[xs, y0, foot[1]], [xs + way * RUN, floors[j + 1][0], foot[1]], [xs + way * (RUN + .35), floors[j + 1][0], foot[1]]]
        if loft:
            out["walk"] += [[sx, y0, sz], [send, y1, sz], [send + sway * .5, y1, sz]]; stood = len(out["spots"]); blocks, hard, tall = [], [], []
            loft.shell(well, look["ends"], openings, mat, col, T, back, plan["stacks"], tall, hard, blocks); a, c = well[:2]; near, r0, r1 = (a if sway > 0 else c), well[2] - .05, well[3] + .05
            for q in ((v(a, y1, r0), v(c, y1, r0)), (v(a, y1, r1), v(c, y1, r1)), (v(near, y1, r0), v(near, y1, r1))):
                W.beam("wood", q[0] + UP, q[1] + UP, .09, DARKWOOD); W.solid([q[0], q[1], q[1] + UP, q[0] + UP], [(0, 1, 2, 3)]); m = max(1, round(np.linalg.norm(q[1] - q[0]) / .5))
                for i in range(m + 1):
                    k = q[0] + (q[1] - q[0]) * i / m; W.beam("wood", k, k + UP, .1 if i in (0, m) else .05, DARKWOOD)
            hard.append((a - .1, c + .1, r0, r1 + .08)); blocks += [hard[-1], (send - .7 + sway * .5, send + .7 + sway * .5, r0 - .3, r1 + .3)]; end = (send + sway * .55, sz)
            # The walk ends by the window of a gable.
            goals = [(s * (loft.area[1] - .9), loft.mid) for s in (-1, 1)] if loft.side else [(0., loft.area[3] - .9), (0., loft.area[2] + .9)]; goal = max(goals, key=lambda k: math.dist(k, end))
            path = place_rooms([("loft_beds" if short(out) > 0 else ("loft", "loft_beds", "loft_store")[number % 3], *loft.area, y1, y1 + 3.1, j + 1)], blocks, hard, tall, [end, goal], out, rnd, loft.area, y1, start=end, goal=goal); out["walk"] += [[a, y1, c] for a, c in path]; out["spots"][stood:] = [k for k in out["spots"][stood:] if k[0] == "bed"]
            out["lights"] += [[t[1], y1 + 1.3, t[3], 1.3, 7.5] for t in out["things"] if t[2] == y1 and t[0] in ("round_table", "dining_stools")]
    return out


# --- attics ---------------------------------------------------------------------------------
class Attic:
    """Room under the slopes. c is the distance from the ridge, along x or z."""
    HEAD, KNEE, LOW, UNDER = 2.88, 1.05, 1.8, .38      # ceiling, low walls, a man upright, thickness of the roof

    def __init__(self, roof, y0, x0, x1, z0, z1):
        self.half, self.rise, self.mid, self.side, self.y0 = roof["half"], roof["rise"], roof["mid"], roof["axis"] == "side", y0; self.x0, self.x1, self.z0, self.z1 = x0, x1, z0, z1
        self.knee, self.stand = self.reach(self.KNEE), self.reach(self.LOW); k = self.knee; self.area = (x0, x1, self.mid - k, self.mid + k) if self.side else (-k, k, z0, z1)

    def reach(self, h):
        return self.half * (1 - (h + self.UNDER) / self.rise)

    def head(self, x, z):
        return self.rise * (1 - abs(z - self.mid if self.side else x) / self.half) - self.UNDER

    def stairs(self, rooms, line, hard):
        """(room, start, direction, middle of the doorway) of the widest room that takes the flight."""
        best = None
        for i, (_, a, c, *_) in enumerate(rooms):
            for way in (1, -1):
                door = a + .68 if way > 0 else c - .68; xs = door + way * .5; end = xs + way * STEEP; rect = (min(xs, end), max(xs, end), line, line + 1.3); out = end + way * .6
                fits = a + .02 < end < c - .02 and self.x0 + .5 < out < self.x1 - .5 and min(self.head(end, line + .65), self.head(out, line + .65), self.head(xs + way * 1.9, line + .65)) > 2.05
                if fits and not any(hit(rect, k, .1) or hit((min(door, xs) - .5, max(door, xs) + .5, line, line + 1.9), k) for k in hard) and (best is None or c - a > best[0] + .3):
                    best = (c - a, i, xs, way, door)
        return best and best[1:]

    def shell(self, hole, ends, openings, mat, col, T, back, stacks, tall, hard, blocks):
        y0, yc = self.y0, self.y0 + self.HEAD; x0, x1, z0, z1 = self.area; lo, hi = (x0, x1) if self.side else (z0, z1); flat = self.reach(self.HEAD); deck(*self.area, y0, hole, "wood", (.46, .39, .31))
        at_ = lambda s, c, y: v(s, y, self.mid + c) if self.side else v(c, y, s); wood = (.44, .36, .28); n = max(2, round((hi - lo) / 1.7)); top = max(flat, 0.); peak = min(yc, y0 + self.rise - self.UNDER)
        for k in (-1, 1):
            a, b, c = (k * self.knee, y0), (k * self.knee, y0 + self.KNEE), (k * top, peak); inward = -(Z if self.side else X) * k
            for (c0, h0), (c1, h1), m in ((a, b, 4), (b, c, max(4, round(math.hypot(self.knee - top, peak - y0 - self.KNEE) / .3)))):
                up = inward if c0 == c1 else unit(inward * (h1 - h0) - UP * abs(c1 - c0)); W.quad("dark", [at_(s, *q) - up * .012 for s, q in ((lo, (c0, h0)), (hi, (c0, h0)), (hi, (c1, h1)), (lo, (c1, h1)))], [(0, 0)] * 4, (1, 1, 1), up)
                for i in range(m):
                    s = lo - R.random() * 3; e0, e1 = i / m, (i + 1) / m
                    while s < hi:
                        e = s + R.uniform(2.4, 3.6); p, q = max(lo, s), min(hi, e); s = e; u, w = R.random() * 5, R.random() * 5
                        if q - p > .03:
                            W.quad("wood", [at_(g, c0 + (c1 - c0) * t, h0 + (h1 - h0) * t) for g, t in ((p + .006, e0 + .02), (q - .006, e0 + .02), (q - .006, e1 - .02), (p + .006, e1 - .02))], [(u, w), (u + q - p, w), (u + q - p, w + .27), (u, w + .27)], tone(wood, .72, 1.12), up)
                W.solid([at_(lo, c0, h0), at_(hi, c0, h0), at_(hi, c1, h1), at_(lo, c1, h1)], [(0, 1, 2, 3)])
            for i in range(n + 1):      # rafters
                s = lo + .12 + (hi - lo - .24) * i / n; W.beam("wood", at_(s, *a), at_(s, *b), .15, tone(DARKWOOD), .15); W.beam("wood", at_(s, b[0], b[1] - .06), at_(s, c[0], c[1] - .06), .16, tone(DARKWOOD, .9, 1.15), .18)
            W.beam("wood", at_(lo, b[0] - k * .04, b[1]), at_(hi, b[0] - k * .04, b[1]), .17, DARKWOOD, .17); s = k * self.stand
            W.solid([at_(lo, s, y0), at_(hi, s, y0), at_(hi, s, peak), at_(lo, s, peak)], [(0, 1, 2, 3)]); w = sorted((s, k * self.half)); q = sorted((k * self.reach(2.15), k * self.half)); strip = lambda e: (x0, x1, self.mid + e[0], self.mid + e[1]) if self.side else (e[0], e[1], z0, z1); hard.append(strip(w)); tall.append(strip(q))
        if flat > .1:
            (lambda q: boards(*q, yc, wood, -UP, .3, 3.))((lo, hi, self.mid - flat, self.mid + flat) if self.side else (-flat, flat, lo, hi)); W.solid([at_(lo, -flat, yc), at_(hi, -flat, yc), at_(hi, flat, yc), at_(lo, flat, yc)], [(0, 1, 2, 3)])
        for i in range(n + 1):          # collars
            s = lo + .12 + (hi - lo - .24) * i / n; g = max(flat, 0) + .25; W.beam("wood", at_(s, -g, yc - .14), at_(s, g, yc - .14), .17, tone(DARKWOOD, .95, 1.15), .2)
        for g, slope in ends:
            hs = [(s0, s1, h0, h1, "window") for o, s0, s1, h0, h1, _ in openings if o is g and h0 > y0]; lining(g, T, y0, y0, hs, mat, col, back, slope); W.solid([g.at(0, y0, -T), g.at(g.l, y0, -T), g.at(g.l, yc, -T), g.at(0, yc, -T)], [(0, 1, 2, 3)])
            for s0, s1, *_ in hs:
                a, b = g.at(s0, 0, -T), g.at(s1, 0, -T); e = g.n * -.75; q = np.array([a, b, a + e, b + e]); tall.append((q[:, 0].min(), q[:, 0].max(), q[:, 2].min(), q[:, 2].max()))
        for a, c in stacks:
            h = self.head(a, c)
            if h > .3:
                breast(a, c, y0, y0 + h, .52); hard.append((a - .48, a + .48, c - .52, c + .52)); blocks.append(hard[-1])


# What is kept under the roof.
KINDS["loft"] = "sconce sconce chest crates sacks shelf_boxes barrels spinning tools chest | dining_stools"
KINDS["loft_beds"] = "sconce sconce bed bed_red chest shelf_boots washstand crates bed | round_table rug_green"
KINDS["loft_store"] = "sconce sconce sacks shelf_jars crates barrels herbs ropes washing sacks | sawhorse round_table"


# --- furniture ------------------------------------------------------------------------------
KINDS["hallway"] = "sconce sconce chest |"
CENTRAL = {"dining", "dining_stools", "feast", "round_table", "mapboard", "kitchen", "potter", "anvil", "sawhorse", "bath", "pews", "boat"}
HUNG = {"tapestry": 2.55, "tapestry_blue": 2.55, "sconce": 1.75}
FLAT = {"rug", "rug_green"}


def size(name):
    if name not in SIZES:
        keep = (W.parts, W.col, W.chunk, W.r.getstate(), R.getstate(), list(city_things.homes.SMOKE)); W.parts, W.col = {}, {}; SIZES[name] = city_things.measure(name); W.parts, W.col, W.chunk = keep[:3]; W.r.setstate(keep[3]); R.setstate(keep[4]); city_things.homes.SMOKE[:] = keep[5]
    return SIZES[name]


def hit(a, b, g=0.):
    return a[0] - g < b[1] and b[0] < a[1] + g and a[2] - g < b[3] and b[2] < a[3] + g


class Grid:
    """Cells of one floor where a grown man fits."""
    def __init__(self, area, solid, c=.15):
        x0, x1, z0, z1 = area; self.c = c; self.x0, self.z0 = x0, z0; nx, nz = int((x1 - x0) / c) + 1, int((z1 - z0) / c) + 1; self.free = np.ones((nx, nz), bool); xs, zs = x0 + np.arange(nx) * c, z0 + np.arange(nz) * c
        self.free &= ((xs > x0 + WAY - .03) & (xs < x1 - WAY + .03))[:, None] & ((zs > z0 + WAY - .03) & (zs < z1 - WAY + .03))[None]
        for a, b, d, e in solid:
            self.free[np.ix_((xs > a - WAY) & (xs < b + WAY), (zs > d - WAY) & (zs < e + WAY))] = False

    def snap(self, p, known=None, near=3):
        """Closest free cell, or the closest one that was reached."""
        i, j = int(round((p[0] - self.x0) / self.c)), int(round((p[1] - self.z0) / self.c)); best = None
        for a in range(max(0, i - near), min(self.free.shape[0], i + near + 1)):
            for b in range(max(0, j - near), min(self.free.shape[1], j + near + 1)):
                if self.free[a, b] and (known is None or (a, b) in known) and (best is None or (a - i) ** 2 + (b - j) ** 2 < best[0]):
                    best = ((a - i) ** 2 + (b - j) ** 2, (a, b))
        return best and best[1]

    def flood(self, start):
        s = self.snap(start)
        if s is None:
            return {}
        seen = {s: None}; todo = [s]; nx, nz = self.free.shape
        for k in todo:
            for q in ((k[0] + 1, k[1]), (k[0] - 1, k[1]), (k[0], k[1] + 1), (k[0], k[1] - 1)):
                if 0 <= q[0] < nx and 0 <= q[1] < nz and self.free[q] and q not in seen:
                    seen[q] = k; todo.append(q)
        return seen

    def path(self, seen, k):
        way = []
        while k:
            way.append(k); k = seen[k]
        way = way[::-1]; out = [way[0]]; i = 0
        clear = lambda a, b: all(self.free[int(round(a[0] + (b[0] - a[0]) * t)), int(round(a[1] + (b[1] - a[1]) * t))] for t in np.linspace(0, 1, 2 + 2 * max(abs(a[0] - b[0]), abs(a[1] - b[1]))))
        while i < len(way) - 1:
            n = next(n for n in range(len(way) - 1, i, -1) if clear(way[i], way[n])); out.append(way[n]); i = n
        return [(float(self.x0 + a * self.c), float(self.z0 + b * self.c)) for a, b in out]


def grid_path(area, solid, start, goals):
    """The way to the last goal, None when any of them is cut off."""
    g = Grid(area, solid); seen = g.flood(start); ends = [g.snap(k) for k in goals]
    return None if not seen or any(e is None or e not in seen for e in ends) else g.path(seen, ends[-1])


# Where people stand: thing -> (use, distance from its front edge).
USES = {"work": "workbench forge anvil desk alchemy oven kitchen loom spinning copyists cauldron potter altar mapboard sawhorse shelf_tools shelf_scrolls shelf_boxes shelf_metal shelf_flasks shelf_cloth shelf_food crates barrels sacks salt ore ropes net catch fishrack stalls scale washing tubs boat carving pots kettles candles bread hay planks timber", "rest": "dining dining_stools feast round_table bench pews rug rug_green hearthfire bath", "bed": "bed bed_red bed_noble bunk"}
USE = {n: k for k, names in USES.items() for n in names.split()}


def people(out, area, solid, start, y0, things, posts, main):
    """Places for the townsfolk with the way there: [use, x, y, z, yaw, points of out["walk"] to follow first, path]."""
    g = Grid(area, solid); seen = g.flood(start); used = []; first = len(out["walk"]); main = [start] + main
    clear = lambda e: all(np.linalg.norm(np.array(e) - a - (np.array(b) - a) * np.clip(np.dot(np.array(e) - a, np.array(b) - a) / max(1e-6, np.dot(np.array(b) - a, np.array(b) - a)), 0, 1)) > .78 for a, b in zip(map(np.array, main), main[1:]))      # nobody stands in the way through the house
    for name, x, y, z, yaw in things:
        kind = USE.get(name)
        if not kind or not seen:
            continue
        a, b, c, d, h = size(name); r = math.radians(yaw); turn = lambda u, w: (x + u * math.cos(r) + w * math.sin(r), z - u * math.sin(r) + w * math.cos(r)); m = (a + b) / 2
        if kind == "bed":
            k = g.snap(turn(m, 0), seen, 9)
            if k:
                q = turn(m, 0); out["spots"].append(["bed", q[0], y0 + (.62 if name != "bunk" else .52), q[1], yaw, first, g.path(seen, k)])
                if name == "bunk":
                    out["spots"].append(["bed", q[0], y0 + 1.57, q[1], yaw, first, g.path(seen, k)])
            continue
        both = name in CENTRAL and name not in ("potter", "kitchen"); wide = (b - a) / 2 if b - a > 2 else 0
        for side in ((1, -1) if both else (1,)):
            for u in ((m - wide * .55, m + wide * .55) if wide else (m,)):
                q = turn(u, (d if side > 0 else c) + side * (.47 if name not in FLAT else -.8)); k = g.snap(q, seen, 3)
                if k is None:
                    continue
                e = (g.x0 + k[0] * g.c, g.z0 + k[1] * g.c)
                if any(abs(e[0] - o[0]) + abs(e[1] - o[1]) < .8 for o in used) or not clear(e):
                    continue
                used.append(e); out["spots"].append([kind, e[0], y0, e[1], yaw if side > 0 else (yaw + 180) % 360, first, g.path(seen, k)])
    for q, yaw in posts:        # behind the counters
        k = g.snap(q, seen, 2)
        if k:
            out["spots"].append(["counter", g.x0 + k[0] * g.c, y0, g.z0 + k[1] * g.c, yaw, first, g.path(seen, k)])


# --- beds for everybody ---------------------------------------------------------------------
PEOPLE = {int(b["id"]): int(b["people"]) for b in json.loads((ROOT / "data/valroche.json").read_text("utf8"))["buildings"]}
BEDROOMS = {"bed", "beds", "family_bed", "dorm", "cell", "study", "wizard", "loft_beds"}
SLEEP = {}


def berths(name):
    return 2 if name == "bunk" else int(USE.get(name) == "bed")


def short(out, storey=None):
    """How many still have no bed when the storeys above get their usual ones."""
    return SLEEP["need"] - sum(berths(t[0]) for t in out["things"]) - (sum(SLEEP["coming"][storey:]) if storey is not None else 0)


def place_rooms(rooms, blocks, hard, tall, doors, out, rnd, area, y0, walls=(), start=None, goal=None):
    """Furnishes rooms of one floor. A piece that would cut off a doorway is left out."""
    taken = []; posts = []; before = len(out["things"]); start = start or doors[0]; goals = [g for g in doors if g != start and g != goal] + ([goal] if goal else []); solid = list(walls) + list(hard)
    if grid_path(area, solid, start, goals) is None:
        print("  no way through floor", y0, [grid_path(area, solid, start, [g]) is not None for g in goals], goals)
    for kind, x0, x1, z0, z1, _, y1, j in rooms:
        out["rooms"].append([kind, x0, x1, z0, z1, y0])
        wall, _, middle = KINDS[kind].partition("|"); sconces = kind != "hallway" and not kind.startswith("loft") and (x1 - x0) * (z1 - z0) < 45; names = ([] if not sconces else ["sconce"]) + wall.split(); big = (x1 - x0) * (z1 - z0) > 60
        tall_hall = y1 - y0 > 3.4
        if not sconces and kind != "hallway" and not kind.startswith("loft"):
            for k in ((.0,) if not big or (x1 - x0) < 9 else (-.27, .27)):
                c = ((x0 + x1) / 2 + k * (x1 - x0), (z0 + z1) / 2 + .6); out["things"].append(["chandelier", c[0], y1 - .3, c[1], 0]); out["lights"].append([c[0], y1 - 1.55, c[1], 2.8 if tall_hall else 1.7, 14. if tall_hall else 9.5])
        if big:
            names += wall.split()[1:] + ["bench", "barrels" if kind not in ("noble", "council", "bank", "archive", "books") else "shelf_books", "sconce", "sconce"]; middle += " " + " ".join(k for k in middle.split() if k not in FLAT)
        if tall_hall:
            names += wall.split() * 2; middle += (" " + middle) * 2
        for where, name in [(0, "counter")] * (names.count("counter") > 0) + [(1, n) for n in middle.split() if n not in FLAT] + [(0, n) for i, n in enumerate(names) if n != "counter" or n in names[:i]] + [(2, n) for n in middle.split() if n in FLAT]:
            a, b, c, d, h = size(name); hung = name in HUNG
            for attempt in range(90):
                yaw = rnd.choice((0, 90)) if where else rnd.choice((0, 90, 180, 270)); g = math.radians(yaw); e, s = (a + b) / 2, (c + d) / 2; hw, hd = (b - a) / 2, (d - c) / 2; w2, d2 = (hw, hd) if yaw % 180 == 0 else (hd, hw); m = CENTRE_GAP if where == 1 else .3 if where == 2 else .04
                if x1 - x0 < 2 * (w2 + m) or z1 - z0 < 2 * (d2 + m):
                    continue
                if where:
                    q = min(1., .15 + attempt / 60.); lim = lambda lo, hi: (lo + hi) / 2 + rnd.uniform(-1, 1) * (hi - lo) / 2 * q; cx, cz = lim(x0 + w2 + m, x1 - w2 - m), lim(z0 + d2 + m, z1 - d2 - m)
                else:
                    cx, cz = rnd.uniform(x0 + w2 + m, x1 - w2 - m), rnd.uniform(z0 + d2 + m, z1 - d2 - m)
                    if yaw == 0: cz = z0 + d2 + m
                    if yaw == 180: cz = z1 - d2 - m
                    if yaw == 90: cx = x0 + w2 + m
                    if yaw == 270: cx = x1 - w2 - m
                rect = (cx - w2, cx + w2, cz - d2, cz + d2); lane, post = rect, None
                if name == "counter" and attempt < 70:      # the trader stands between the counter and the wall
                    ux, uz = round(math.sin(g)), round(math.cos(g)); cx, cz = cx + ux * .98, cz + uz * .98; rect = (cx - w2, cx + w2, cz - d2, cz + d2); lane = (min(lane[0], rect[0]), max(lane[1], rect[1]), min(lane[2], rect[2]), max(lane[3], rect[3])); post = (cx - ux * (d2 if ux == 0 else w2) - ux * .47, cz - uz * (d2 if ux == 0 else w2) - uz * .47)
                if where == 2:
                    if any(hit(rect, k) for k in blocks):
                        continue
                elif hung:
                    if any(hit(rect, k, .15) for k in tall + blocks) or any(hit(rect, t[0], .1) and t[1] > 1.2 for t in taken):
                        continue
                elif any(hit(lane, k) for k in blocks) or any(hit(lane, t[0], CENTRE_GAP if where or t[2] else .06) and t[1] > 0 for t in taken) or (h > 1.25 and any(hit(rect, k) for k in tall)):
                    continue
                elif grid_path(area, solid + [rect], start, ([post] if post else []) + goals) is None:
                    continue
                y = y0 + (HUNG[name] if hung else 0); ox, oz = e * math.cos(g) + s * math.sin(g), -e * math.sin(g) + s * math.cos(g); out["things"].append([name, cx - ox, y, cz - oz, yaw])
                if name == "sconce":
                    out["lights"].append([cx + math.sin(g) * .25, y + .25, cz + math.cos(g) * .25, 1.15, 6.5])
                if name in ("forge", "oven", "cauldron"):
                    out["lights"].append([cx + math.sin(g) * .6, y + 1.2, cz + math.cos(g) * .6, 1.6, 6.])
                taken.append((lane, 0 if where == 2 else 1.3 if hung else h, where == 1))
                if not hung and where != 2:
                    solid.append(rect)
                if post:
                    goals = [post] + goals; posts.append((post, (yaw + 180) % 360))
                break
    # Bunks until the house has a bed for everybody, room by room.
    left = [k for k in rooms if k[0] in BEDROOMS] if SLEEP else []; dice = SLEEP.get("rnd")
    while left and short(out, rooms[0][7]) > 0:
        for room in list(left):
            if short(out, rooms[0][7]) <= 0:
                break
            _, x0, x1, z0, z1, *_ = room; a, b, c, d, h = size("bunk"); e, s = (a + b) / 2, (c + d) / 2; hw, hd = (b - a) / 2 + .04, (d - c) / 2 + .04
            for attempt in range(260):
                yaw = dice.choice((0, 90, 180, 270)); g = math.radians(yaw); w2, d2 = (hw, hd) if yaw % 180 == 0 else (hd, hw)
                if x1 - x0 < 2 * w2 or z1 - z0 < 2 * d2:
                    continue
                cx, cz = dice.uniform(x0 + w2, x1 - w2), dice.uniform(z0 + d2, z1 - d2)
                if dice.random() < .5:
                    cx = dice.choice((x0 + w2, x1 - w2))
                else:
                    cz = dice.choice((z0 + d2, z1 - d2))
                rect = (cx - w2, cx + w2, cz - d2, cz + d2)
                if any(hit(rect, k) for k in blocks + tall) or any(hit(rect, t[0], .5 if t[2] else .02) and t[1] > 0 for t in taken) or grid_path(area, solid + [rect], start, goals) is None:
                    continue
                k = Grid(area, solid + [rect]); 
                if k.snap((cx, cz), k.flood(start), 9) is None:
                    continue
                out["things"].append(["bunk", cx - e * math.cos(g) - s * math.sin(g), y0, cz + e * math.sin(g) - s * math.cos(g), yaw]); taken.append((rect, h, False)); solid.append(rect)
                break
            else:
                left.remove(room)
    path = (grid_path(area, solid, start, goals) or [])[1:]; people(out, area, solid, start, y0, [t for t in out["things"][before:] if t[2] < y0 + 1.], posts, path)
    return path


def save(done):
    """Merges finished houses into the shared file."""
    path = ROOT / "data/valroche_rooms.json"; lock = path.with_suffix(".lock")
    while True:     # several copies of the script may build parts of the town
        try:
            lock.touch(exist_ok=False); break
        except FileExistsError:
            time.sleep(.1)
    data = json.loads(path.read_text("utf8")) if path.exists() else {}; r = lambda k: [r(q) for q in k] if isinstance(k, (list, tuple)) else round(float(k), 2) if isinstance(k, (int, float, np.floating)) and not isinstance(k, bool) else k
    data.update({str(n): {k: r(q) for k, q in d.items()} for n, d in done.items()}); path.write_text("{\n" + ",\n".join(f'"{n}": ' + json.dumps(data[n], ensure_ascii=False, separators=(",", ":")) for n in sorted(data, key=int)) + "\n}\n", "utf8"); lock.unlink()
