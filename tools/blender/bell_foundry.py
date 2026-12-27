"""House 0011: bell founder and clockmaker with a belfry, two families above. Metres, local +Y towards the western street."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from house_kit import *

navy,bronze,sun,teal,coral,milk,plum,moss='2b3f63','c8862f','e2a443','347775','c4553f','f4e6c8','8f4a5c','8c9a4c'
W,D=8.4,6.45
h=House(11,W,D,2,('c98f6a','efdcb4'),(sun,navy),['8a4a34','9c5a3e','a8674a','7a402e'],(navy,'4a6a94'),entry=1.3,orbit=40,focus=6.0,overhang=1.0)
# ---- outside
h.wall('front',0,[(s*x,.95,1.27,1.72) for s in (-1,1) for x in (4.0,6.7)],[s*x for s in (-1,1) for x in (2.75,5.35,8.1)],skip=1.3,shutters=False,planters=(0,1,2,3))
h.wall('front',1,[(s*x,.86,1.06,1.76) for s in (-1,1) for x in (4.0,6.7)],[s*x for s in (-1,1) for x in (2.75,5.35,8.1)],planters=(0,1,2,3))
h.bays('back',0,6,1.22,1.74,.95,shutters=False)
h.bays('back',1,6,1.06,1.74,.86)
for q in ('left','right'):
    h.bays(q,0,4,1.22,1.74,.95,shutters=False)
    h.bays(q,1,4,1.06,1.76,.86)
h.doorway('gate_leaf',(navy,sun))
kit.section='Exterior1'
with h.side('front'):
    # The town clock over the gate: dial, twelve marks, gilded hands, sun and moon.
    zc=4.66
    box(0,.06,4.62,4.9,.14,2.5,navy,.02)
    for s in (-1,1):
        box(0,.15,4.62+s*1.25,5.0,.16,.13,sun,.02)
        box(s*2.45,.15,4.62,.13,.16,2.6,sun,.02)
    rod((0,.1,zc),(0,.3,zc),1.16,bronze,32)
    rod((0,.28,zc),(0,.35,zc),1.03,milk,32)
    rod((0,.34,zc),(0,.37,zc),.52,'5d8f96',24)
    rod((0,.36,zc),(0,.385,zc),.4,milk,24)
    for k in range(12):
        a=k*pi/6
        l=.24 if k%3==0 else .15
        box(.84*sin(a),.37,zc+.84*cos(a),.075,.04,l,navy,0,(0,a,0))
    for a,l,t in ((-.95,.55,.1),(.95,.82,.07)):
        beam(-.15*sin(a),.42,zc-.15*cos(a),l*sin(a),.42,zc+l*cos(a),t,coral)
        bead(l*sin(a),.42,zc+l*cos(a),t*.9,coral,1,6)
    rod((0,.36,zc),(0,.48,zc),.1,gold,10)
    for k in range(10):
        a=k*pi/5
        beam(-1.82+.28*cos(a),.2,5.3+.28*sin(a),-1.82+.44*cos(a),.2,5.3+.44*sin(a),.06,gold)
    rod((-1.82,.13,5.3),(-1.82,.25,5.3),.25,gold,16)
    rod((1.82,.13,5.3),(1.82,.22,5.3),.33,milk,18)
    rod((1.95,.2,5.38),(1.95,.25,5.38),.27,navy,18)
    for x,z,t in ((-1.85,3.95,.38),(1.85,3.95,.38),(-1.42,3.62,.2),(1.42,3.62,.2)):
        rod((x,.14,z),(x,.22,z),t*.8,bronze,16)
        rod((x,.2,z),(x,.26,z),t*.3,ink,10)
        for k in range(10):
            a=k*pi/5
            box(x+t*.9*cos(a),.18,z+t*.9*sin(a),t*.24,.08,t*.26,bronze,0,(0,-a,0))
h.roof()
for x in (-5.6,5.6):
    h.dormer(x,1.05,[navy,'36507a','243656'])
for x in (-4.5,0):
    h.dormer(x,1.05,[navy,'36507a','243656'],back=True)
h.chimney(6.8,-1.1)
h.chimney(5.9,-1.1)
kit.section='Roof'
# Open belfry astride the ridge with one great bell.
zr=h.top+h.rise
box(0,0,zr-.25,2.5,2.5,1.7,h.paint[1],.02)
for s in (-1,1):
    for t in (-1,1):
        box(s*1.2,t*1.2,zr+1.2,.22,.22,4.6,wood,.02)
    for z in (zr-1.0,zr+.62,zr+3.35):
        box(0,s*1.22,z,2.7,.24,.2,wood,.02)
        box(s*1.22,0,z,.24,2.7,.2,wood,.02)
    for t in (-1,1):
        beam(s*1.2,t*1.2,zr+2.7,s*.6,t*1.2,zr+3.3,.12,oak)
        beam(t*1.2,s*1.2,zr+2.7,t*1.2,s*.6,zr+3.3,.12,oak)
        beam(t*.0,s*1.27,zr-.95,t*1.1,s*1.27,zr+.5,.11,oak)
    for k in range(7):
        box((k-3)*.34,s*1.2,zr+.98,.07,.07,.55,honey)
        box(s*1.2,(k-3)*.34,zr+.98,.07,.07,.55,honey)
    box(0,s*1.2,zr+1.28,2.3,.12,.1,honey)
    box(s*1.2,0,zr+1.28,.12,2.3,.1,honey)
box(0,0,zr+3.3,2.5,.2,.2,oak)
asset('bell',0,0,zr+1.45,k=1.6,tints=[sun])
layers=((1.72,3.42),(1.3,3.95),(.85,4.75),(.42,5.75),(.05,6.7))
for i,((a,z),(b,y)) in enumerate(zip(layers,layers[1:])):
    q=lambda t,v:[(-t,-t,zr+v),(t,-t,zr+v),(t,t,zr+v),(-t,t,zr+v)]
    loft([q(a,z),q(b,y+.03)],[navy,'36507a','2b4a6b','36507a'][i])
rod((0,0,zr+6.6),(0,0,zr+7.6),.04,ink)
bead(0,0,zr+6.85,.14,gold)
asset('hen',0,0,zr+7.4,k=1.5,tints=[gold])
h.paving(6,'a99c8c',back=4.2)

# ---- yard and street
kit.section='Yard'
asset('bell',4.7,D+1.35,.12,.3,k=1.35,tints=[bronze])
for s in (-1,1):
    box(4.7+s*.5,D+1.35,.11,.16,1.5,.12,oak)
asset('bell',6.35,D+1.1,.09,-.3,k=.8,tints=[sun])
asset('bench_back',-5.3,D+.85,.09,tints=[navy])
asset('street_lamp',-8.2,D+2.4,.05)
for s in (-1,1):
    pot(s*3.25,D+.65,.09,.34)
    bouquet(s*3.25,D+.65,.66,.36,22)
asset('woodpile',-4.8,-D-1.0,.05)
asset('barrel_open',-1.6,-D-.9,.05)
asset('barrel_open',-.7,-D-1.0,.05)
asset('crate',2.0,-D-1.3,.05,.1)
asset('ingots',3.7,-D-1.1,.05,tints=[bronze])
asset('cart',5.9,-D-2.4,.05,tints=[navy])
asset('post_lamp',.6,-D-3.4,.05)
asset('tree_birch',W+2.8,2.0)
asset('bush',W+.9,-1.5)
asset('bush',-W-.9,3.5)

# ---- ground floor: clocks on the left, casting on the right, stores behind
h.room(0,'a47a50',slabs=(-2.2,2.5,'9b9084'))
h.stairs(0,gold)
h.wall_x(-5.7,-1.3,-2.3)
h.wall_x(1.3,8.2,-2.3)
asset('furnace',6.85,-.1,0,pi/2)
rod((7.0,-.1,2.3),(7.0,-.1,3.1),.26,'5c3428',10)
# Casting pit: a ring of bricks, the mould inside, a fresh bell on the hook.
for k in range(16):
    a=k*pi/8
    box(3.6+1.0*cos(a),-.1+1.0*sin(a),.16,.36,.2,.24,tint('a0583c',r.uniform(.82,1.12)),.02,(0,0,a+pi/2))
rod((3.6,-.1,.05),(3.6,-.1,.1),.92,'6b5140',16)
kit.solid_box(3.6,-.1,0,2.0,2.0,.6)
asset('hoist',3.6,-.1)
asset('bell',3.6,-.1,.8,k=1.05,tints=[sun])
asset('ingots',7.5,2.3,0,pi/2,tints=[bronze])
asset('ingots',7.5,3.3,0,pi/2,tints=['9aa3a8'])
asset('bucket',2.1,1.6,.07)
asset('stump',5.3,2.75)
asset('anvil',5.3,2.75,.55,k=.7)
# Bells for sale on a long table.
asset('table_long',4.7,5.5)
for k,(q,c) in enumerate(((.62,bronze),(.52,sun),(.44,'9aa3a8'),(.36,bronze),(.28,sun))):
    asset('bell',3.35+k*.66,5.5,.93,k=q,tints=[c])
# Clockmaker's corner.
for k,x in enumerate((-5.2,-4.3,-3.4,-2.5,-1.65)):
    asset('wall_clock',x,-2.18,.98,k=.85,tints=[(teal,coral,navy,plum,moss)[k],sun])
asset('workbench',-3.6,-1.45,size=(2.7,.85,None))
asset('clock_parts',-3.9,-1.4,.93)
asset('wall_clock',-2.75,-1.5,.93,k=.5,tints=[coral,sun])
stool(-3.6,-.5)
asset('clockwork',-3.2,1.2,0,-.35)
asset('table',-3.0,4.0,0,0,size=(2.2,.9,None))
asset('clock_parts',-3.0,4.0,.92,pi)
asset('chair',-3.0,5.0,0,pi,tints=[navy])
asset('clock',-5.4,5.9,0,pi)
asset('clock',-4.6,5.9,0,pi)
asset('shelf',-2.0,5.98,0,pi)
for k in range(2):
    asset('clock_parts',-2.0,5.95,.7+k*.545,pi)
asset('post_lamp',1.5,3.6,0,pi/2)
# Stores.
asset('tool_wall',4.75,-2.42,0,pi)
asset('workbench',4.4,-3.05,0,pi,size=(2.6,.85,None))
asset('joiner_kit',4.4,-3.05,.93,pi)
asset('shelf_jars',2.6,-5.98)
asset('grindstone',7.4,-3.3,0,pi/2)
asset('crate',7.4,-5.4)
asset('sack',5.9,-5.65)
asset('sack',5.1,-5.7)
asset('barrel_open',4.2,-5.7,tints=['6b5140'])
asset('ingots',-1.9,-5.85,tints=[sun])
asset('lumber',-4.3,-5.6,0,0,size=(2.8,1.0,.7))
asset('basket_full',-1.9,-2.85,.03,tints=[ink])
h.arm(-1.3,-2.3,0,.5)
h.arm(1.3,-2.3,0,-.5)
h.arm(-5.7,-2.3,0,-.5)
h.arm(8.0,-2.3,0,-.5)

# ---- upper floor: landing and two flats
h.room(1,'a9764a')
with place((0,0,3.2)):
    h.wall_y(-4.2,-6.25,-4.35)
    h.wall_y(-4.2,-3.0,3.0)
    h.wall_y(-4.2,4.35,6.25)
    h.wall_x(-4.2,8.2,-.95)
    asset('coat_rack',-6.6,6.08,0,pi,tints=[navy,coral])
    asset('bench',-6.6,5.9,0,pi,tints=[teal])
    h.arm(-4.2,0,-.45,0)
    # Founder's family of four, street side.
    h.wall_y(3.6,-.95,1.15)
    h.wall_y(3.6,2.55,6.25)
    h.wall_x(5.2,8.2,2.65)
    asset('cupboard',-2.6,-.5,tints=[navy,'4a6a94'])
    asset('stove_kitchen',2.0,-.3,size=(2.1,None,None))
    asset('rug_round',-.4,3.0,.07,k=1.15,tints=[coral,sun])
    asset('table_round',-.4,3.0,tints=[navy])
    asset('supper',-.4,3.0,.88,k=.75,tints=[coral])
    for a in (0,pi/2,pi,-pi/2):
        asset('chair',-.4-1.15*sin(a),3.0+1.15*cos(a),0,a+pi,tints=[(coral,sun)[a in (0,pi)]])
    asset('sofa',1.6,5.75,0,pi,tints=[navy,sun])
    asset('dresser',-1.2,5.9,0,pi,tints=[coral,milk])
    asset('clock',-3.3,5.9,0,pi)
    asset('bed_double',6.95,4.55,0,pi/2,tints=[coral,milk])
    asset('nightstand',7.9,3.15,0,pi/2)
    asset('wardrobe',4.75,5.85,0,pi,tints=[navy,milk])
    asset('bed_bunk',7.5,.5,tints=[teal,milk])
    asset('rug_round',5.7,1.2,.07,k=.7,tints=[sun,teal])
    asset('toys',5.4,.3,.07,.3)
    asset('chest',4.6,-.5,tints=[coral])
    h.arm(3.6,2.55,-.45,0)
    h.arm(5.2,2.65,0,-.45)
    # Clockmaker's family of three, yard side.
    h.wall_y(2.3,-6.25,-4.5)
    h.wall_y(2.3,-3.05,-.95)
    asset('stove_small',-3.0,-5.6,tints=[teal,milk])
    asset('cupboard',-.9,-5.85,tints=[teal,'5d8f96'])
    asset('shelf_jars',1.2,-5.98)
    asset('table_round',-1.0,-2.4,tints=[sun])
    asset('supper',-1.0,-2.4,.88,k=.7,tints=[teal])
    for s in (-1,1):
        asset('chair',-1.0+s*1.15,-2.4,0,s*pi/2,tints=[teal])
    asset('wall_clock',-2.6,-1.07,1.0,pi,k=.8,tints=[coral,sun])
    asset('wall_clock',.9,-1.07,1.0,pi,k=.8,tints=[plum,sun])
    asset('armchair',1.65,-1.65,0,2.6,tints=[plum,sun])
    asset('bed_double',7.0,-5.15,0,pi/2,tints=[plum,milk])
    asset('bed_single',7.5,-2.25,0,pi,tints=[teal,milk])
    asset('nightstand',6.5,-1.35,0,pi)
    asset('shelf_books',4.6,-1.3,0,pi)
    asset('wardrobe',3.7,-5.85,tints=[teal,milk])
    asset('rug',4.6,-3.8,.07,pi/2,size=(1.1,2.2,None),tints=[plum,sun])
    asset('clockwork',5.4,-6.0,0,0,k=.5)
    h.arm(2.3,-4.5,-.45,0)
    h.arm(2.3,-3.05,.45,0)
h.walk(0,(0,4.5),(0,-1.5),'hall')
h.walk(0,(0,-1.5),(0,-4.6),'store')
h.walk(0,(0,2.9),(-5.4,2.9),'to stairs')
h.walk(0,(0,-4.2),(-6.2,-4.2),'back landing')
h.walk(0,(0,4.4),(6.6,4.4),'bells')
h.walk(1,(-5.3,-3.7),(-5.3,3.6),'landing')
h.walk(1,(-5.3,3.65),(-2.6,3.65),'founder')
h.walk(1,(1.4,1.85),(4.9,1.85),'bedrooms')
h.walk(1,(-5.3,-3.7),(4.6,-3.75),'clockmaker')
h.shot(0,.2,2.4,'foundry')
h.shot(0,6.0,4.2,'furnace')
h.shot(0,-1.7,.6,'clocks')
h.shot(1,1.4,1.7,'founder')
h.shot(1,.6,-3.75,'clockmaker')
h.save('bell-foundry','bell_foundry')
