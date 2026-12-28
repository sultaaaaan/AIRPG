"""blender --background --factory-startup --python tools/blender/build.py -- [names...] [--preview DIR] [--noexport]

Without names every model is rebuilt."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from kit import *
import json, time
import weapons, heroes, folk as F, critters as C, world as WD

ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(ROOT, 'assets', 'models')
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
prev = argv[argv.index('--preview') + 1] if '--preview' in argv else None
NOEXP = '--noexport' in argv
names = [a for a in argv if not a.startswith('--') and a != prev]

# name -> (builder, palette, clip kwargs, preview prop, post-build hook)
BIPEDS = {
    'hero': (lambda: heroes.hero_base(), heroes.HERO_PAL, {}, ('sword', 'Prop.R'), None),
    'heroine': (lambda: heroes.hero_base(female=True), heroes.HERO_PAL, {}, ('sword', 'Prop.R'), None),
    'skeleton': (heroes.skeleton, heroes.SKELETON_PAL, {}, ('spiked_mace', 'Prop.R'), None),
    'goblin': (heroes.goblin, heroes.GOBLIN_PAL, {}, ('scimitar', 'Prop.R'), None),
    'merchant': (heroes.merchant, heroes.MERCHANT_PAL, dict(idle='idle_book', only=('idle', 'hit', 'walk')), None, heroes.merchant_book),
    'elder': (heroes.elder, heroes.ELDER_PAL, dict(idle='idle_staff', only=('idle', 'hit', 'walk', 'death')), ('elder_staff', 'Prop.R'), None),
    'knight': (heroes.knight, heroes.KNIGHT_PAL, {}, ('greatsword', 'Prop.R'), None),
}
G2, CLAW = ('greatclub', 'Prop.R'), {}
for n, fn, pl, kw, prop in (
        ('bandit', F.bandit, F.BANDIT_PAL, {}, ('scimitar', 'Prop.R')), ('bandit_captain', F.captain, F.CAPTAIN_PAL, {}, ('scimitar', 'Prop.R')),
        ('berserker', F.berserker, F.BERSERKER_PAL, {}, ('greataxe', 'Prop.R')), ('cultist', F.cultist, F.CULTIST_PAL, {}, ('scimitar', 'Prop.R')),
        ('priest', F.priest, F.PRIEST_PAL, {}, ('mace', 'Prop.R')), ('scout', F.scout, F.SCOUT_PAL, {}, ('longbow', 'Prop.L')),
        ('wanderer', F.wanderer, F.WANDERER_PAL, {}, None), ('orc', F.orc, F.ORC_PAL, {}, ('greataxe', 'Prop.R')),
        ('hobgoblin', F.hobgoblin, F.HOBGOBLIN_PAL, {}, ('sword', 'Prop.R')), ('bugbear', F.bugbear, F.BUGBEAR_PAL, {}, ('mace', 'Prop.R')),
        ('kobold', F.kobold, F.KOBOLD_PAL, {}, ('dagger', 'Prop.R')), ('ghoul', F.ghoul, F.GHOUL_PAL, {}, None), ('zombie', F.zombie, F.ZOMBIE_PAL, {}, None),
        ('vampire_spawn', F.vampire, F.VAMPIRE_PAL, {}, None), ('wight', F.wight, F.WIGHT_PAL, {}, ('sword', 'Prop.R')),
        ('ghost', lambda: F.spirit('ghost'), F.GHOST_PAL, dict(hover=True), None), ('specter', lambda: F.spirit('specter'), F.SPECTER_PAL, dict(hover=True), None),
        ('wraith', lambda: F.spirit('wraith'), F.WRAITH_PAL, dict(hover=True), None),
        ('werewolf', lambda: F.were('werewolf'), F.WEREWOLF_PAL, {}, None), ('wereboar', lambda: F.were('wereboar'), F.WEREBOAR_PAL, {}, ('maul', 'Prop.R')),
        ('wererat', lambda: F.were('wererat'), F.WERERAT_PAL, {}, ('scimitar', 'Prop.R')),
        ('ogre', lambda: F.giant('ogre'), F.OGRE_PAL, {}, G2), ('hill_giant', lambda: F.giant('hill_giant'), F.HILL_PAL, {}, G2),
        ('troll', lambda: F.giant('troll'), F.TROLL_PAL, {}, None), ('ettin', lambda: F.giant('ettin'), F.ETTIN_PAL, {}, ('battleaxe', 'Prop.R')),
        ('flesh_golem', lambda: F.giant('golem'), F.GOLEM_PAL, {}, None), ('harpy', F.harpy, F.HARPY_PAL, dict(flap=True), None),
        ('shambling_mound', F.mound, F.MOUND_PAL, {}, None), ('djinni', F.djinni, F.DJINNI_PAL, dict(hover=True), None), ('giant_ape', F.ape, F.APE_PAL, {}, None)):
    BIPEDS[n] = (fn, pl, kw, prop, None)
# name -> (builder, palette, clip kwargs, preview (centre height, distance))
CRITTERS = {
    'wolf': (C.wolf, C.WOLF_PAL, {}), 'hyena': (lambda: C.wolf('hyena'), C.HYENA_PAL, {}), 'bear': (C.bear, C.BEAR_PAL, dict(stride=.20)),
    'owlbear': (C.owlbear, C.OWLBEAR_PAL, dict(stride=.20)), 'boar': (C.boar, C.BOAR_PAL, dict(rear=False, stride=.18)), 'rat': (C.rat, C.RAT_PAL, dict(stride=.18, lift=.05)),
    'lion': (C.lion, C.LION_PAL, {}), 'manticore': (lambda: C.lion('manticore'), C.MANTICORE_PAL, {}), 'griffon': (C.griffon, C.GRIFFON_PAL, {}),
    'dragon_red': (C.dragon, C.RED_DRAGON_PAL, {}), 'dragon_black': (C.dragon, C.BLACK_DRAGON_PAL, {}), 'bulette': (C.bulette, C.BULETTE_PAL, dict(stride=.18, rear=False)),
    'horse': (lambda: C.hoofed('horse'), C.HORSE_PAL, {}), 'goat': (lambda: C.hoofed('goat'), C.GOAT_PAL, {}), 'elephant': (lambda: C.hoofed('elephant'), C.ELEPHANT_PAL, dict(rear=False, stride=.15, run=.22)),
    'trex': (C.trex, C.TREX_PAL, dict(stride=.26, run=.36, lie=.30)),
    'spider': (C.spider, C.SPIDER_PAL, dict(dead_z=.36)), 'scorpion': (C.scorpion, C.SCORPION_PAL, dict(dead_z=.12, flip=False)), 'fire_beetle': (C.beetle, C.BEETLE_PAL, dict(dead_z=.27)),
    'bat': (C.bat, C.BAT_PAL, dict(fly=True, T=.45, dead_z=.12)), 'stirge': (C.stirge, C.STIRGE_PAL, dict(fly=True, T=.25, dead_z=.12)), 'owl': (lambda: C.bird('owl'), C.OWL_PAL, dict(fly=True, T=.55, dead_z=.12)),
    'raven': (lambda: C.bird('raven'), C.RAVEN_PAL, dict(fly=True, T=.45, dead_z=.12)), 'fly': (C.fly, C.FLY_PAL, dict(fly=True, T=.2, amp=(40, 10), dead_z=.13)),
    'python': (C.Snake, C.SNAKE_PAL, {}), 'mimic': (C.Mimic, C.MIMIC_PAL, {}),
}


# Slots whose surface differs from kit.LOOKS, by model.
HAIRY = {SKIN: 'fur', SKIN2: 'fur', HAIR: 'fur'}
SCALY = {SKIN: 'scales', SKIN2: 'scales', HAIR: 'scales', ACCENT: 'skin'}
MODEL_LOOKS = {
    'skeleton': {SKIN: 'bone', WHITE: 'bone'}, 'knight': {LEATHER2: 'mail'}, 'berserker': {BONE: 'fur'},
    'orc': {BONE: 'fur'}, 'ogre': {BONE: 'fur'}, 'hill_giant': {BONE: 'fur'}, 'ettin': {BONE: 'fur'}, 'elder': {BONE: 'fur'},
    'harpy': {SKIN2: 'fur'}, 'kobold': SCALY, 'troll': {SKIN2: 'hide'}, 'shambling_mound': {SKIN: 'thatch', SKIN2: 'thatch', ACCENT: 'bark'},
    'elephant': {SKIN: 'hide', SKIN2: 'hide'}, 'bat': HAIRY | {ACCENT: 'skin'}, 'griffon': HAIRY, 'manticore': HAIRY | {ACCENT: 'skin'},
    'horse': {HAIR: 'fur'}, 'spider': {SKIN: 'fur', SKIN2: 'fur'}, 'wight': {DMETAL: 'steel', CLOTH: 'mail'},
    **{n: HAIRY for n in ('bugbear', 'werewolf', 'wereboar', 'wererat', 'giant_ape', 'wolf', 'hyena', 'bear', 'owlbear', 'boar', 'rat', 'lion', 'goat', 'owl', 'raven')},
    **{n: SCALY for n in ('dragon_red', 'dragon_black', 'trex', 'bulette', 'python', 'scorpion', 'fire_beetle', 'stirge')},
}


def do_critter(name):
    fn, palette, kw = CRITTERS[name]
    reset(); s = fn()
    if hasattr(s, 'build'):
        s.build()
    s.b.looks.update(MODEL_LOOKS.get(name, {}))
    s.rig.build(); s.b.realize(palette, s.rig.ob); sp = s.clips(**kw)
    if not NOEXP:
        export(os.path.join(OUT, 'creatures', name + '.glb')); save_speeds(name, sp)
    if prev:
        fl = kw.get('fly') or getattr(s, 'wings', 0)
        shots = [('idle', 0, 30, 15), ('idle', 0, 90, 5), ('walk', 5, 80, 8), ('attack', 5, 60, 14), ('death', 18, 40, 25), ('fly' if fl and not kw.get('fly') else 'run', 3, 40, 58)]
        preview(os.path.join(prev, name + '.png'), shots, dist=5.6 if name in ('horse', 'elephant', 'trex') else 4.6 if fl else 3.9, center=(0, 0, .75 if name in ('horse', 'elephant', 'trex') else .5))


SHORT = '--short' in argv
SPEEDS = os.path.join(OUT, 'creatures', 'gait_speeds.json')
HIDE = ('OpenR', 'GripL', 'Beard', 'BeardLong', 'Ears', 'Horns', 'Tusks', 'Snout', 'Plate')


def save_speeds(name, sp):
    lock = SPEEDS + '.lock'     # several builds may run side by side
    while True:
        try:
            os.close(os.open(lock, os.O_CREAT | os.O_EXCL)); break
        except OSError:
            time.sleep(.05)
    d = json.load(open(SPEEDS)) if os.path.exists(SPEEDS) else {}
    d[name] = sp
    with open(SPEEDS, 'w', newline='\n') as f:
        json.dump(d, f, indent=1, sort_keys=True)
    os.remove(lock)


def do_biped(name):
    fn, palette, kw, prop, hook = BIPEDS[name]
    reset()
    s = fn()
    if hook:
        hook(s)
    s.b.looks.update(MODEL_LOOKS.get(name, {}))
    s.rig.build()
    s.b.realize(palette, s.rig.ob)
    sp = s.clips(**kw)
    if not NOEXP:
        export(os.path.join(OUT, 'creatures', name + '.glb'))
        save_speeds(name, sp)
    if prev:
        two = prop and prop[0] in ('greatsword', 'greataxe', 'maul', 'greatclub', 'spiked_mace')
        if prop:
            weapons.attach_preview(prop[0], s.rig, prop[1])
        ci, at = ('combat_idle_2h', 'attack_heavy') if two else ('combat_idle', 'attack_slash')
        shots = [('idle', 0, 0, 8), ('idle', 0, 35, 15), ('idle', 0, 90, 8), ('idle', 0, 180, 12), ('idle', 0, 20, 58), (ci, 0, 30, 15)]
        if not prop:
            at = 'attack_claw'
        if SHORT:
            shots = [('idle', 0, 0, 8), ('idle', 0, 35, 15), ('idle', 0, 180, 12), ('walk', 0, 90, 6), (at, 5 if at != 'attack_heavy' else 7, 50, 14), ('idle', 0, 20, 58)]
        elif 'only' not in kw:
            shots += [('walk', f, 90, 6) for f in (0, 5, 10, 14)] + [('run', f, 90, 6) for f in (0, 4)]
            shots += [(at, f, 50, 14) for f in (0, 3, 5, 6, 8, 12)]
            shots += [('death', f, 60, 20) for f in (3, 9, 23)] + [('hit', 2, 60, 14), ('cast', 8, 50, 14), ('climb', 4, 140, 14)]
        else:
            shots += [('walk', f, 90, 6) for f in (0, 5)] + [('hit', 2, 60, 14)]
        if name in ('hero', 'heroine'):
            preview(os.path.join(prev, name + '_face.png'), [('idle', 0, a, 0) for a in (0, 40, 90)],
                    size=(400, 440), cols=3, hide=HIDE, dist=.72, center=(0, 0, s.top-.15))
        preview(os.path.join(prev, name + '.png'), shots, hide=HIDE, dist=4.6, center=(0, 0, .95))


def do_weapon(name):
    reset()
    b = Builder()
    weapons.WEAPONS[name](b)
    ob = b.realize(weapons.WPAL, None, ao_dist=.08)[0]
    ob.name = ob.data.name = name
    if name in ('longbow', 'shortbow'):
        weapons.bow_key(ob, 1.0 if name == 'longbow' else .78)
    export(os.path.join(OUT, 'weapons', name + '.glb'), anims=False)


def sheet_weapons():
    """One picture with every prop side by side."""
    reset()
    for i, n in enumerate(weapons.WEAPONS):
        b = Builder(); weapons.WEAPONS[n](b)
        g = b.groups['Body']
        off = V(((i % 12) * .42 - 2.3, 0, 1.15 + (2 - i // 12) * 1.9 - 1.0))
        g.v = [Matrix.Rotation(math.radians(70), 3, 'Z') @ p + off for p in g.v]
        b.realize(weapons.WPAL, None, ao_dist=.08, prefix=n)
    preview(os.path.join(prev, 'weapons.png'), [(None, 0, 0, 0)], size=(1800, 1800), cols=1, center=(0, 0, 2.2), dist=12)


def do_world(name):
    fn, palette, dist, sharp = WD.WORLD[name]
    reset(); b = Builder(); fn(b)
    ob = b.realize(palette, None, ao_dist=dist, sharp=sharp)[0]
    ob.name = ob.data.name = name
    if not NOEXP:
        export(os.path.join(OUT, 'world', name + '.glb'), anims=False)
    if prev:
        dist = 7
        preview(os.path.join(prev, name + '.png'), [(None, 0, 30, 20), (None, 0, 160, 50)], cols=2, dist=dist, center=(0, 0, 1.1))


t = time.time()
for n in list(BIPEDS):
    if not names or n in names:
        do_biped(n)
for n in list(CRITTERS):
    if not names or n in names:
        do_critter(n)
for n in WD.WORLD:
    if not names or n in names or 'world' in names:
        do_world(n)
if not names or 'weapons' in names:
    if not NOEXP:
        for n in weapons.WEAPONS:
            do_weapon(n)
    if prev:
        sheet_weapons()
print('DONE %.1fs' % (time.time() - t))
