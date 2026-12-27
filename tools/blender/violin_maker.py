"""House 0005: violin and toy maker below, a family of four above. Metres, local +Y towards the southern street."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from house_kit import *

coral,sun,navy,teal,plum,moss,milk='c4553f','e2a443','2b4a6b','347775','8f4a5c','8c9a4c','f4e6c8'
W,D=6.6,5.4
h=House(5,W,D,2,('e9b48a','f3dcb0'),(coral,sun),['2d5f66','35706f','3f7d78','2a5560','4a8a80'],(navy,'5d8f96'),focus=4.6,overhang=1.3)
# ---- outside
h.wall('front',0,[(s*x,.95,1.27,1.72) for s in (-1,1) for x in (3.15,5.25)],[s*x for s in (-1,1) for x in (2.1,4.2,6.3)],skip=.79,shutters=False,planters=(0,3))
h.wall('front',1,[(s*x,.86,1.06,1.76) for s in (-1,1) for x in (3.1,5.2)],[s*x for s in (-1,1) for x in (1.75,4.15,6.3)],planters=(0,1,2,3))
h.bays('back',0,5,1.22,1.74,.95,shutters=False)
h.bays('back',1,5,1.08,1.74,.86,shutters=False)
for q in ('left','right'):
    h.bays(q,0,3,1.22,1.74,.95,shutters=False)
    h.bays(q,1,3,1.06,1.76,.86)
h.doorway('door',(teal,sun))
kit.section='Exterior1'
with h.side('front'):
    # The sign: a great violin with its bow on a painted board, notes run along the beam.
    box(0,.03,4.72,2.9,.12,2.6,navy,.02)
    for s in (-1,1):
        box(s*1.45,.12,4.72,.14,.14,2.7,sun,.02)
        box(0,.12,4.72+s*1.3,3.0,.14,.14,sun,.02)
        beam(s*1.0,.1,3.35,s*1.0,.75,3.6,.12,oak)
    box(0,.45,3.5,2.3,.7,.12,oak,.02)
    asset('violin',-.15,.42,3.57,size=(1.0,.45,2.35),tints=['c96a34'])
    beam(.78,.5,3.65,1.05,.35,5.75,.05,honey)
    beam(.86,.52,3.7,1.1,.37,5.7,.018,milk)
    for k,(x,z) in enumerate(((-1.12,5.2),(-1.0,4.3),(.62,5.3))):
        rod((x,.1,z),(x,.14,z),.13,sun,10)
        beam(x+.11,.12,z,x+.11,.12,z+.42,.045,sun)
        beam(x+.11,.12,z+.42,x+.3,.12,z+.3,.05,sun)
    for s in (-1,1):
        lantern(s*1.85,.75,5.7)
        beam(s*1.85,.05,6.1,s*1.85,.85,6.1,.07,ink)
h.roof()
for x in (-3.9,3.9):
    h.dormer(x,1.05,[coral,'d06a4c','b34a38'])
h.dormer(0,1.3,[coral,'d06a4c','b34a38'],back=True)
h.chimney(4.9,-1.4)
# Weather vane: a toy horse on the ridge.
kit.section='Roof'
z=h.top+h.rise
rod((-1.2,0,z),(-1.2,0,z+1.7),.045,ink)
bead(-1.2,0,z+.65,.13,gold)
asset('rocking_horse',-1.2,0,z+1.35,tints=[sun,coral])
h.paving(5,'b8a68c',back=3.6,side=0)

# ---- yard and street
kit.section='Yard'
asset('bench_back',-3.6,D+.85,.09,tints=[teal])
asset('rocking_horse',3.0,D+1.2,.09,.5,tints=[milk,coral])
asset('rocking_horse',4.6,D+1.5,.09,2.6,k=.8,tints=['c98a52',navy])
for s in (-1,1):
    pot(s*6.3,D+.6,.09,.36)
    bouquet(s*6.3,D+.6,.7,.4,24)
asset('street_lamp',6.6,D+2.1,.05,pi)
asset('lumber',-3.6,-D-1.6,.05)
asset('log_pile',3.4,-D-1.9,.05)
asset('barrel_open',0,-D-.9,.05)
asset('stump',.2,-D-2.7,.05)
asset('woodpile',-W-.65,-1.5,0,pi/2,size=(2.4,.7,None))
asset('garden_flowers',-W-1.1,2.6,0,pi/2,tints=[coral,sun])
asset('tree_blossom',W+2.6,-2.2)
asset('bench',W+1.4,1.6,0,pi/2)
asset('bush',W+.9,-4.6)

# ---- ground floor: the shop, varnish and timber behind
h.room(0,'b8895a')
h.stairs(0)
h.wall_x(-4.0,-1.1,-1.9)
h.wall_x(.7,6.4,-1.9)
h.wall_y(-4.05,-1.8,1.95)
with place((-3.95,.05,0),-pi/2):
    box(0,.07,1.98,3.5,.1,.1,honey)
    for k in range(5):
        asset('violin',(k-2)*.66,.08,.92,tints=[('b0602f','8a3d24','c98a3c','6e3226','a8552c')[k]])
asset('tool_wall',3.5,-1.78)
asset('workbench',3.4,-.95,size=(2.7,.85,None))
asset('joiner_kit',2.9,-.95,.93)
asset('violin',4.0,-1.15,.93,.4,k=.75,tints=['d8ab6a'])
stool(3.4,.05)
asset('wood_shavings',3.4,.3,.07)
asset('workbench',5.85,1.4,0,pi/2,size=(2.3,.85,None))
asset('toys',5.85,1.0,.93,pi/2)
asset('paint_pots',5.8,2.1,.93,pi/2)
stool(4.75,1.4)
asset('stove_tiled',5.8,4.45,0,pi/2,tints=[teal],size=(None,.85,1.7))
# The counter with toys and a corner where instruments are tried.
asset('table',2.9,3.55,size=(2.3,.85,None))
asset('toys',2.9,3.55,.93)
asset('rug_round',-2.1,1.4,.07,k=.95,tints=[plum,sun])
asset('chair',-2.5,1.0,0,-.5,tints=[teal])
asset('violin',-1.75,1.6,.07,.5,k=1.35,tints=['a8552c'])
beam(-1.75,1.5,.1,-1.75,1.35,.95,.04,wood)
asset('shelf',-2.9,4.95,0,pi)
for k in range(2):
    asset('toys',-2.9,4.92,.7+k*.545,pi)
asset('rocking_horse',-2.6,2.7,.07,.3,k=.85,tints=[milk,navy])
asset('post_lamp',1.35,2.4,.0,0)
h.arm(-1.1,-1.9,0,.5)
h.arm(.7,-1.9,0,-.5)
asset('shelf_jars',-2.6,-4.95)
asset('barrel_open',-1.1,-4.75,tints=['b0602f'])
asset('lathe',4.2,-4.5)
asset('wood_shavings',4.2,-3.6,.07)
asset('lumber',2.6,-2.55,0,0,size=(2.9,.9,.6))
asset('basket_full',5.9,-2.6,.0,tints=[honey])
h.arm(6.0,-1.9,0,-.5)

# ---- upper floor: a family of four
h.room(1,'a9764a')
with place((0,0,3.2)):
    h.wall_x(-1.75,3.05,-.95)
    h.wall_x(4.35,6.4,-.95)
    h.wall_y(1.3,-5.2,-.95)
    asset('dresser',-1.2,-.55,0,0,size=(1.4,.55,None),tints=[teal,milk])
    asset('cupboard',2.05,-.5,tints=[teal,'5d8f96'])
    asset('stove_small',5.4,-.85,tints=[navy,milk])
    asset('table',1.6,2.75,size=(2.2,1.0,None))
    asset('supper',1.6,2.75,.92,tints=[coral])
    for s in (-1,1):
        asset('chair',1.05,2.75+s*.95,0,pi if s>0 else 0,tints=[coral])
        asset('chair',2.15,2.75+s*.95,0,pi if s>0 else 0,tints=[sun])
    asset('rug',1.6,2.75,.07,pi/2,size=(2.4,3.4,None),tints=[navy,coral])
    asset('sofa',5.85,3.0,0,pi/2,tints=[coral,sun])
    asset('rug_round',4.7,3.0,.07,k=.65,tints=[teal,sun])
    asset('shelf_books',5.5,4.95,0,pi)
    asset('clock',3.9,4.95,0,pi)
    asset('chest',-1.6,4.85,0,pi,tints=[teal])
    asset('violin',-1.6,4.85,.9,pi,k=.7)
    asset('coat_rack',-3.4,5.05,0,pi,tints=[navy,plum])
    # Parents.
    asset('bed_double',-.75,-4.1,tints=[navy,milk])
    for s in (-1,1):
        asset('nightstand',-.75+s*1.25,-4.9)
    bouquet(-2.0,-4.9,.66,.15,9)
    asset('wardrobe',-3.55,-4.9,tints=[sun,milk])
    asset('rug',-.9,-2.4,.07,pi/2,size=(1.1,2.2,None),tints=[coral,navy])
    # Children.
    asset('bed_single',2.05,-4.15,tints=[coral,milk])
    asset('bed_single',5.75,-4.15,tints=[teal,sun])
    asset('nightstand',3.0,-4.9)
    asset('rug_round',3.9,-3.0,.07,k=.8,tints=[sun,coral])
    asset('toys',3.9,-3.1,.09,.5)
    asset('rocking_horse',4.2,-4.6,.07,-1.2,k=.75,tints=[milk,teal])
    h.arm(1.3,-1.4,-.45,0)
    h.arm(3.05,-.95,0,-.45)
    h.arm(-1.75,-.95,-.4,.2)
    asset('post_lamp',4.5,1.0,0,pi)
h.walk(0,(0,4),(0,-1.2),'hall')
h.walk(0,(-.2,-1),(-.2,-4),'store')
h.walk(0,(0,4),(-5.2,4),'to stairs')
h.walk(0,(-.2,-3.4),(-5.2,-4.2),'back landing')
h.walk(1,(-3.2,3.8),(0,1.1),'living')
h.walk(1,(-3.0,3.5),(-2.9,-3.0),'parents')
h.walk(1,(3.7,.5),(3.7,-2.4),'children')
h.shot(0,.2,1.2,'shop')
h.shot(1,.2,1.1,'living')
h.shot(1,3.7,-2.2,'children')
h.save('violin-maker','violin_maker')
