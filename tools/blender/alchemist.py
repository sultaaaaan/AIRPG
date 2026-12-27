"""House 0664: alchemist, a family above. Metres, local +Y towards the western street."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from flats import *

violet,night,acid,sun,milk,rose,teal='6b4a86','2a2c55','7fb069','e2a443','f4e6c8','c4553f','347775'
W,D=6.6,5.4
def stars(x,y):
    return gold if r.random()<.055 else r.choice(['3b3a70','464585','33315f','514c92'])
h=House(664,W,D,2,('a68bb0','eadfca'),(sun,violet),stars,(night,'5a5ca0'),focus=5.0,overhang=1.7)
h.wall('front',0,[(s*x,.95,1.2,1.72) for s in (-1,1) for x in (3.1,5.2)],[s*x for s in (-1,1) for x in (2.05,4.15,6.3)],skip=.79,shutters=False,planters=(0,3))
h.wall('front',1,[(s*x,.86,1.06,1.76) for s in (-1,1) for x in (3.4,5.4)],[s*x for s in (-1,1) for x in (2.35,4.4,6.3)],planters=(0,1,2,3))
h.bays('back',0,5,1.22,1.74,.95,shutters=False)
h.bays('back',1,5,1.08,1.74,.86)
for q in ('left','right'):
    h.bays(q,0,3,1.22,1.74,.95,shutters=False)
    h.bays(q,1,3,1.06,1.76,.86)
h.doorway('door',(violet,sun))
kit.section='Exterior1'
with h.side('front'):
    # A giant potion on a shelf over the door under a painted night sky.
    box(0,.05,4.78,4.2,.1,2.3,night,.02)
    for s in (-1,1):
        box(s*2.1,.12,4.78,.14,.16,2.4,sun,.02)
        box(0,.12,4.78+s*1.17,4.3,.16,.13,sun,.02)
        beam(s*1.0,.1,2.75,s*1.0,.95,3.36,.14,oak)
    rod((-1.5,.1,5.35),(-1.5,.17,5.35),.36,gold,18)
    rod((-1.36,.14,5.44),(-1.36,.2,5.44),.3,night,18)
    for x,z,t in ((1.5,5.5,.17),(1.15,4.95,.1),(1.7,4.6,.12),(-1.2,4.6,.1),(-1.75,4.35,.13),(.95,5.6,.08)):
        for a in (0,pi/4):
            box(x,.14,z,t*1.5,.05,t*1.5,gold,0,(0,a,0))
    box(0,.6,3.42,2.7,1.15,.14,honey,.03)
    cy=.68
    loft([[(q*cos(a*pi/9),cy+q*.75*sin(a*pi/9),z) for a in range(18)] for z,q in ((3.5,.5),(3.62,.72),(3.95,.86),(4.3,.74),(4.6,.4),(4.75,.24))],acid)
    loft([[(q*cos(a*pi/9),cy+q*.75*sin(a*pi/9),z) for a in range(18)] for z,q in ((4.75,.24),(5.25,.22),(5.3,.32),(5.4,.32))],'cfe6d8')
    rod((0,cy,5.4),(0,cy,5.62),.2,'9a6238',10,.23)
    for x,z,q in ((-.3,4.0,.13),(.25,4.2,.1),(.05,3.85,.08),(.38,3.9,.07),(-.12,4.35,.07)):
        bead(x,cy+.58-.2*abs(x)-(z-3.95)*.25,z,q,'c9e89a',1,8)
    rod((0,cy,4.86),(0,cy,4.94),.27,gold,14)
    for s,c,k in ((-1,rose,.5),(1,'5b8fc0',.55)):
        x=s*1.05
        loft([[(x+k*q*cos(a*pi/6),cy+k*q*sin(a*pi/6),3.49+k*v) for a in range(12)] for v,q in ((0,.4),(.1,.5),(.75,.12),(1.1,.12),(1.15,.2),(1.25,.2))],c)
        rod((x,cy,3.49+k*1.25),(x,cy,3.49+k*1.5),k*.13,'9a6238',8)
        lantern(s*2.6,.8,5.7)
        beam(s*2.55,.05,6.05,s*2.6,.85,6.05,.07,ink)
h.roof()
for x in (-4.1,4.1):
    h.dormer(x,1.0,[teal,'3f8783','2c6664'])
h.chimney(4.6,-1.5)
kit.section='Roof'
# Coloured puffs over the chimney and a brass observatory on the ridge.
for k,(u,v,q) in enumerate(((0,0,.3),(.25,.55,.4),(.05,1.2,.5),(.5,1.85,.42))):
    bead(4.6+u,-1.5,h.height(-1.5)+2.75+v,q,('a8d48a','b9dfa0','cbe8b6','dcf0cc')[k],.85,8)
z=h.top+h.rise
rod((-1.0,0,z-.5),(-1.0,0,z+.75),1.0,h.paint[1],16)
for v in (z+.15,z+.72):
    rod((-1.0,0,v),(-1.0,0,v+.13),1.08,wood,16)
loft([[(-1.0+q*cos(a*pi/10),q*sin(a*pi/10),z+.85+v) for a in range(20)] for v,q in ((0,1.05),(.35,1.0),(.7,.78),(.95,.42),(1.05,.05))],'c8862f')
box(-1.0,.62,z+1.4,.42,.9,.85,ink,.02,(.5,0,0))
rod((-1.0,.3,z+1.2),(-1.0,1.75,z+2.0),.16,brass,12,.2)
rod((-1.0,1.7,z+1.97),(-1.0,1.8,z+2.03),.235,gold,12)
h.paving(4,'9b97a0',side=3.3)

kit.section='Yard'
asset('garden_flowers',W+1.4,3.6,.05,pi/2,tints=[violet,sun])
asset('garden_cabbage',W+1.4,.6,.05,pi/2)
asset('garden_flowers',W+1.4,-2.4,.05,pi/2,tints=[rose,milk])
for k in range(4):
    asset('fence',W+3.5,-4.4+k*2.6,0,pi/2,size=(2.6,None,None),tints=['784568',sun])
asset('fence_post',W+3.5,4.7)
asset('barrel_open',-W-.8,-1.0,.0,tints=[acid])
asset('woodpile',-W-.65,1.8,0,pi/2,size=(2.4,.7,None))
asset('bench_back',-3.7,D+.85,.09,tints=[violet])
asset('barrel',4.5,D+.7,.09)
asset('glassware',4.5,D+.7,1.05,k=.5)
asset('street_lamp',-6.7,D+1.8,.05)
for s in (-1,1):
    pot(s*1.95,D+.6,.09,.3)
    bouquet(s*1.95,D+.6,.6,.32,20)

h.room(0,'8f6a4c',slabs=(-1.9,2.0,'8f8c98'))
h.stairs(0,sun)
h.wall_x(-4.0,-1.1,-1.9)
h.wall_x(.7,6.4,-1.9)
asset('cauldron',3.4,.2,tints=[acid])
stool(2.1,-.5)
asset('herbs',2.0,-1.8,.0)
asset('herbs',4.4,-1.8,.0)
asset('table_long',5.75,1.0,0,pi/2,size=(3.0,.95,None))
asset('alembic',5.75,.3,.92,pi/2,tints=[acid,violet])
asset('alembic',5.75,1.75,.92,pi/2,tints=[rose,'5b8fc0'])
asset('table',-2.5,-1.3,size=(2.1,.8,None))
asset('alembic',-2.5,-1.35,.92,tints=['5b8fc0',sun])
asset('shelf_glass',-2.9,4.95,0,pi)
asset('shelf_books',5.4,4.95,0,pi)
asset('shelf_glass',3.6,4.95,0,pi)
asset('table',3.0,3.2,size=(2.4,.85,None))
asset('glassware',2.4,3.2,.92,k=.85)
asset('glassware',3.5,3.2,.92,k=.7)
asset('rug_round',-2.1,2.3,.07,k=.95,tints=[night,gold])
asset('armchair',-2.6,2.1,0,-.6,tints=[violet,sun])
asset('hat_pointed',-1.4,4.9,.86,tints=[night,gold])
asset('chest',-1.3,4.85,0,pi,tints=[violet])
asset('post_lamp',1.2,2.0,0,0)
asset('shelf_jars',-2.7,-4.95)
asset('shelf_jars',2.4,-4.95)
asset('barrel_open',.8,-4.75,tints=[acid])
asset('workbench',4.6,-2.6,0,pi,size=(2.5,.8,None))
asset('glassware',4.6,-2.6,.93)
asset('sack',4.2,-4.8)
asset('sack',5.0,-4.8)
asset('crate',5.7,-4.35)
asset('basket_full',-1.2,-4.75,.03,tints=[acid])
h.arm(-1.1,-1.9,0,.5)
h.arm(.7,-1.9,0,-.5)
h.arm(6.1,-1.9,0,-.5)
h.room(1,'96704e')
flat_b(h,1,violet,teal,sun)
h.walk(0,(0,4),(0,-1.2),'hall')
h.walk(0,(-.2,-1),(-.2,-3.6),'store')
h.walk(0,(0,3.9),(-5.2,3.9),'to stairs')
h.walk(0,(-.2,-3.5),(-5.2,-3.6),'back landing')
h.shot(0,.3,1.3,'laboratory')
h.save('alchemist','alchemist')
