"""House 0673: jeweller and gem cutter, two families above. Metres, local +Y towards the northern street."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from flats import *

plum,ruby,sun,milk,teal,navy,rose='6b4a86','b0303c','e2a443','f4e6c8','347775','2b3f63','c4667a'
W,D=8.4,6.45
def facets(x,y):
    """Large cut diamonds, every facet has its own shade."""
    u,v=x/2.8,abs(y)*2
    p,q=u+v,u-v
    i,j=int(p//1),int(q//1)
    base=(('8f3550','a8425c','7a2a44'),('5a4a8c','6a58a0','4a3c78'))[(i+j)%2]
    if min(p%1,q%1)<.1:
        return 'e8c9d0'
    return base[0 if p%1>q%1 else 1]
h=House(673,W,D,2,('d8b8c0','f0e0c8'),(plum,sun),facets,(plum,'8a68a8'),focus=5.0,overhang=1.4)
h.wall('front',0,[(s*x,.95,1.3,1.72) for s in (-1,1) for x in (3.4,6.3)],[s*x for s in (-1,1) for x in (2.05,4.85,8.1)],skip=.79,shutters=False,planters=(0,1,2,3))
h.wall('front',1,[(s*x,.86,1.06,1.76) for s in (-1,1) for x in (3.7,5.4,7.1)],[s*x for s in (-1,1) for x in (2.6,4.55,6.25,8.1)],planters=(0,1,2,3,4,5))
for j in range(2):
    h.bays('back',j,6,1.1,1.72,.9,shutters=j>0)
    for q in ('left','right'):
        h.bays(q,j,4,1.1,1.72,.9,shutters=j>0)
h.doorway('door',(plum,sun))
kit.section='Exterior1'
with h.side('front'):
    # Ring with a cut stone on the signboard.
    zc=4.78
    box(0,.05,zc,4.4,.1,2.35,navy,.02)
    for s in (-1,1):
        box(0,.13,zc+s*1.2,4.5,.16,.13,sun,.02)
        box(s*2.2,.13,zc,.14,.16,2.45,sun,.02)
        lantern(s*2.65,.8,5.8)
        beam(s*2.6,.05,6.16,s*2.65,.85,6.16,.07,ink)
    hoop(0,.3,zc-.42,.52,.52,gold,.1,24)
    front=[((-.5,.62),(.5,.62),(.34,.86),(-.34,.86),'f0a8b4'),((-.5,.62),(0,.08),(-.2,.62),None,'a82a3c'),((-.2,.62),(0,.08),(.2,.62),None,'d8485a'),((.2,.62),(0,.08),(.5,.62),None,'8c2034')]
    for *pts,c in front:
        pts=[(u,zc+v) for u,v in [q for q in pts if q]]
        poly_xz(pts,.36,.16,c)
    for x,z,c in ((-1.45,.55,'5b8fc0'),(1.5,.5,'7fb069'),(-1.5,-.6,'e2a443'),(1.45,-.6,'8a68a8')):
        poly_xz([(x-.22,zc+z+.08),(x,zc+z-.24),(x+.22,zc+z+.08),(x+.12,zc+z+.22),(x-.12,zc+z+.22)],.2,.16,c)
    for x,z in ((-.85,.75),(.85,.8),(.8,-.2),(-.9,-.1)):
        for a in (0,pi/2):
            box(x,.14,zc+z,.24,.05,.05,'fff6e4',0,(0,a,0))
h.roof()
for x in (-5.4,0,5.4):
    h.dormer(x,1.0,[navy,'34507a','24385a'])
h.chimney(6.4,-1.6)
h.paving(4,'aba3a6',back=2.4)

kit.section='Yard'
for s in (-1,1):
    pot(s*1.95,D+.62,.09,.32)
    bouquet(s*1.95,D+.62,.62,.34,20)
asset('bench_back',-5.0,D+.8,.09,tints=[plum])
asset('street_lamp',8.0,D+2.0,.05,pi)
asset('woodpile',-3.0,-D-.9,.05)
asset('barrel_open',3.0,-D-.9,.05)
asset('crate',4.6,-D-1.0,.05)
asset('tree_blossom',W+3.2,1)
asset('garden_flowers',W+1.2,-2.6,0,pi/2,tints=[plum,sun])
asset('bush',W+1.0,4.6)

h.room(0,'a87c5c')
h.stairs(0,sun)
h.wall_x(-5.4,-1.1,-1.2)
h.wall_x(1.1,8.2,-1.2)
asset('carpet',0,2.9,.07,k=.85,tints=[plum,navy])
for k,(x,y,a) in enumerate(((4.2,1.6,0),(6.3,1.6,0),(4.2,4.0,pi),(6.3,4.0,pi))):
    asset('jewel_case',x,y,0,a,tints=[(plum,teal,ruby,navy)[k],(navy,ruby,navy,plum)[k]])
asset('jewel_case',-3.6,1.2,tints=[teal,plum])
asset('mirror',7.2,5.4,0,pi*.75)
asset('armchair',-3.4,5.6,0,pi,tints=[plum,sun])
asset('clock',5.2,6.0,0,pi)
asset('strongbox',7.6,-.6,tints=[navy])
asset('strongbox',-2.2,-.7)
asset('post_lamp',1.8,4.6)
asset('post_lamp',-1.8,3.2,0,pi)
asset('workbench',2.8,-5.65,size=(2.3,.85,None))
asset('jeweller_kit',2.8,-5.65,.93)
asset('stool',2.8,-4.7)
asset('workbench',-1.6,-5.65,size=(2.3,.85,None))
asset('jeweller_kit',-1.6,-5.65,.93)
asset('stool',-1.6,-4.7)
asset('furnace',6.6,-4.7,0,pi/2,k=.8)
asset('grindstone',3.4,-2.0)
asset('ingots',5.2,-1.9)
asset('shelf_glass',7.2,-1.6,0,pi)
asset('strongbox',-3.6,-1.75,0,pi,tints=[ruby])
asset('scales',.6,-5.7,.92)
asset('table_small',.6,-5.7,size=(1.2,.75,None))
h.arm(-1.1,-1.2,0,.5)
h.arm(1.1,-1.2,0,-.5)
h.arm(8.0,-1.2,0,-.5)
h.room(1,'a77a50')
side_flat(h,True,-.65,1.55,plum,teal,sun)
side_flat(h,False,.65,2.0,ruby,navy,sun)
with place((0,0,3.2)):
    h.wall_x(-4.3,8.2,-.65)
    asset('coat_rack',-4.6,-.15,0,pi/2,tints=[plum,teal])
h.walk(0,(0,5.2),(0,-3.4),'hall')
h.walk(0,(0,4.4),(-7.07,4.4),'to stairs')
h.walk(0,(0,2.8),(7.2,2.8),'cases')
h.walk(0,(0,-3.4),(5.0,-3.2),'workshop')
h.walk(0,(0,-3.4),(-7.07,-3.6),'back landing')
h.walk(1,(-5.3,-3.5),(-5.3,3.6),'landing')
h.shot(0,.4,2.8,'shop')
h.shot(0,1.4,-3.3,'workshop')
h.shot(1,1.4,1.6,'flat')
h.save('jeweller','jeweller')
