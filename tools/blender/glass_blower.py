"""House 0661: glass blower, a family above. Metres, local +Y towards the southern street."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from flats import *

sea,aqua,rose,sun,milk,violet,leaf,sky='2f7f86','9cc9bd','c4553f','e2a443','f4e6c8','8c5a92','7fb069','5b8fc0'
W,D=6.6,5.4
def waves(x,y):
    t=abs(y)+.05*sin(x*1.4)
    return ['e6efe2','b5dacb','84c0b6','57a3a0','2f7f86','23626e'][min(5,max(0,int(t*6)))]
h=House(661,W,D,2,('9fb9ae','f1e6c6'),(sea,sun),waves,(violet,'a97fae'),focus=4.8,overhang=1.2)
h.wall('front',0,[(s*x,.95,1.27,1.72) for s in (-1,1) for x in (3.1,5.2)],[s*x for s in (-1,1) for x in (2.05,4.15,6.3)],skip=.79,shutters=False,planters=(1,2))
h.wall('front',1,[(s*x,.86,1.06,1.76) for s in (-1,1) for x in (3.3,5.3)],[s*x for s in (-1,1) for x in (2.2,4.3,6.3)],planters=(0,1,2,3))
h.bays('back',0,5,1.22,1.74,.95,shutters=False)
h.bays('back',1,5,1.08,1.74,.86)
for q in ('left','right'):
    h.bays(q,0,3,1.22,1.74,.95,shutters=False)
    h.bays(q,1,3,1.06,1.76,.86)
h.doorway('door',(sea,sun))
gems=(rose,sun,leaf,sky,violet,sea)
kit.section='Exterior1'
with h.side('front'):
    # Rose window of coloured glass.
    zc=4.65
    rod((0,.02,zc),(0,.22,zc),1.28,oak,32)
    rod((0,.2,zc),(0,.26,zc),1.14,ink,32)
    for k in range(12):
        a=k*pi/6
        p=lambda t,b:(t*cos(a+b),zc+t*sin(a+b))
        poly_xz([p(.5,-.2),p(1.08,-.22),p(1.12,0),p(1.08,.22),p(.5,.2)],.27,.05,gems[k%6])
        poly_xz([p(.7,-.1),p(.95,0),p(.7,.1),p(.58,0)],.3,.05,milk)
    for k in range(6):
        a=k*pi/3+pi/6
        rod((.3*cos(a),.26,zc+.3*sin(a)),(.3*cos(a),.31,zc+.3*sin(a)),.13,gems[(k+2)%6],10)
    rod((0,.26,zc),(0,.34,zc),.15,gold,10)
    for k in range(24):
        a=k*pi/12
        bead(1.21*cos(a),.24,zc+1.21*sin(a),.045,gold,1,5)
    # Garlands of glass balls along the beam.
    for s in (-1,1):
        for k in range(12):
            u=.25+k*.52
            z=2.92-.16*sin(pi*((k%4)+.5)/4)
            bead(s*u,.42,z,.1,gems[(k+(s>0)*2)%6],1,8)
            rod((s*u,.42,z+.08),(s*u,.42,3.06),.008,ink,4)
        lantern(s*1.75,.75,5.75)
        beam(s*1.7,.05,6.1,s*1.75,.8,6.1,.07,ink)
h.roof()
for x in (-4.1,4.1):
    h.dormer(x,1.0,[violet,'a272a8','784a80'])
h.dormer(0,1.2,[violet,'a272a8','784a80'],back=True)
h.chimney(-4.7,-1.3)
kit.section='Roof'
z=h.top+h.rise
# A giant bottle rides the ridge.
for s in (-1,1):
    box(2.2+s*.55,0,z+.2,.16,.9,.5,oak,.02)
spin=((-1.1,.42),(-1.0,.5),(.35,.5),(.7,.24),(1.35,.2),(1.4,.27),(1.52,.27))
loft([[(2.2+u,q*cos(a*pi/6),z+.75+q*sin(a*pi/6)) for a in range(12)] for u,q in spin],'3f8f8a')
rod((3.7,0,z+.75),(3.95,0,z+.75),.17,honey,8)
for u in (-.7,.1):
    rod((2.2+u,0,z+.75),(2.28+u,0,z+.75),.52,gold,12)
h.paving(5,'a3a79c',back=4.2)

kit.section='Yard'
asset('woodpile',-3.8,-D-1.0,.05)
asset('barrel_open',-1.6,-D-.9,.05)
for x in (.9,1.7,2.5):
    asset('sack',x,-D-1.0,.05)
asset('crate',4.4,-D-1.2,.05,.1)
asset('cart',4.4,-D-3.2,.05,tints=[sea])
asset('table',-4.2,D+1.1,.09,size=(2.2,.8,None))
for s in (-1,1):
    asset('glassware',-4.2+s*.5,D+1.1,1.01,k=.85)
asset('bench_back',4.1,D+.85,.09,tints=[sea])
asset('street_lamp',6.6,D+2.1,.05,pi)
for s in (-1,1):
    pot(s*1.95,D+.6,.09,.3)
    bouquet(s*1.95,D+.6,.6,.32,20)
asset('tree_apple',W+3.0,-1.0)
asset('bush',-W-.9,2.0)

# ---- ground floor: hot shop on stone, sales in front, sand and stores behind
h.room(0,'b08a5c',slabs=(-1.9,2.3,'a3a096'))
h.stairs(0,sun)
h.wall_x(-4.0,-1.1,-1.9)
h.wall_x(.7,6.4,-1.9)
asset('furnace',5.15,-.4,0,pi/2,k=.95)
rod((5.29,-.4,2.2),(5.29,-.4,3.1),.25,'5c3428',10)
asset('glass_bench',2.1,-.9,0,0)
asset('glass_bench',2.1,1.0,0,pi)
asset('bucket',3.4,1.1,.07)
asset('table',-2.5,-1.35,size=(2.1,.8,None))
for s in (-1,1):
    asset('glassware',-2.5+s*.5,-1.4,.92,k=.85)
asset('stool',-2.5,-.45)
asset('table_long',3.9,3.6,size=(3.2,.95,None))
for k in range(3):
    asset('glassware',2.9+k*1.0,3.6,.92,k=.8)
asset('chair',3.9,4.55,0,pi,tints=[violet])
for x in (-3.2,-1.4):
    asset('shelf_glass',x,4.95,0,pi)
asset('shelf_glass',6.15,2.95,0,pi/2)
asset('rug_round',-2.0,2.7,.07,k=.8,tints=[violet,sun])
asset('table_round',-2.0,2.55,size=(1.1,1.1,None),tints=[sea])
asset('glassware',-2.0,2.55,.88,k=.7)
asset('post_lamp',1.4,2.8,0,pi/2)
for k in range(3):
    asset('sack',2.0+k*.8,-4.8)
asset('barrel_open',1.1,-4.8,tints=['d8c7a0'])
asset('crate',5.6,-4.5)
asset('workbench',4.2,-2.5,0,pi,size=(2.6,.8,None))
asset('paint_pots',4.2,-2.5,.93,pi)
asset('shelf_jars',-2.7,-4.95)
asset('ingots',-1.0,-4.9,tints=[sky])
h.arm(-1.1,-1.9,0,.5)
h.arm(.7,-1.9,0,-.5)
h.arm(6.1,-1.9,0,-.5)
h.room(1,'a9784e')
flat_a(h,1,sea,violet,rose)
h.walk(0,(0,4),(0,-1.2),'hall')
h.walk(0,(-.2,-1),(-.2,-3.6),'store')
h.walk(0,(0,3.9),(-5.2,3.9),'to stairs')
h.walk(0,(-.2,-3.5),(-5.2,-3.6),'back landing')
h.shot(0,.3,1.4,'hot shop')
h.shot(0,.3,3.6,'shop')
h.save('glass-blower','glass_blower')
