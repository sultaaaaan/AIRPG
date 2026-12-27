"""House 0025: tenement with fifteen flats round a common hall. Metres, local +Y towards the southern street."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from tenement import *

navy,sun,milk,teal,coral,moss,plum='2b4a6b','e2a443','f4e6c8','347775','c4553f','8c9a4c','784568'
DOOR,SKY,DORMER=(coral,sun),'8fc4cf',[coral,'d0664f','a8452f']
W,D=18.0,12.0
def sea(x,y):
    """Waves with foam, darker towards the eaves."""
    v=abs(y)*4.2+.32*sin(x*1.5)
    if v%1>.8:
        return r.choice(['f2f4ea','dcecec'])
    return tint(('6fb0c0','4f97b0','3c7a9c','2f6088','28507a')[min(4,max(0,int(v)))],r.uniform(.94,1.06))
h=House(25,W,D,2,('a9cdd0','f0e3c4'),DOOR,sea,(navy,'5d8f96'),entry=1.3,orbit=58,focus=5.4,overhang=1.3)
h.wall('front',0,[(s*x,.95,1.3,1.72) for s in (-1,1) for x in (3.7,6.4,9.1,11.8,14.5,16.9)],[s*x for s in (-1,1) for x in (2.3,5.05,7.75,10.45,13.15,15.75,17.7)],skip=1.3,shutters=False,planters=(0,2,4,6,8,10))
h.wall('front',1,[(s*x,.86,1.06,1.76) for s in (-1,1) for x in (4.6,6.8,9.1,11.8,14.5,16.9)],[s*x for s in (-1,1) for x in (3.4,5.7,7.95,10.45,13.15,15.75,17.7)],planters=(0,1,2,3,4,5,6,7,8,9,10,11))
for j in range(2):
    h.bays('back',j,13,1.1,1.72,.9,shutters=j>0)
    for q in ('left','right'):
        h.bays(q,j,8,1.1,1.72,.9,shutters=j>0)
h.doorway('gate_leaf',DOOR)
kit.section='Exterior1'
with h.side('front'):
    zc=4.78
    box(0,.05,zc,6.0,.1,2.4,SKY,.02)
    for s in (-1,1):
        box(0,.13,zc+s*1.22,6.1,.16,.13,sun,.02)
        box(s*3.0,.13,zc,.14,.16,2.5,sun,.02)
        lantern(s*3.5,.8,5.8)
        beam(s*3.45,.05,6.16,s*3.5,.85,6.16,.07,ink)
    # A whale over the waves.
    loft([[(x+.0,.3+.14*cos(a*pi/8)*(q>0),zc+dz+q*sin(a*pi/8)) for a in range(16)] for x,q,dz in ((-1.75,.12,-.05),(-1.6,.5,.0),(-1.0,.78,.05),(-.2,.8,.05),(.6,.55,.05),(1.2,.28,.18),(1.65,.12,.42))],navy)
    for s in (-1,1):
        beam(1.62,.32,zc+.4,1.75+s*.35,.32,zc+.95,.2,navy)
    for k in range(5):
        beam(-1.55+k*.3,.47,zc-.42,-1.35+k*.3,.47,zc-.6,.06,milk)
    bead(-1.25,.46,zc+.15,.09,milk,1,8)
    bead(-1.27,.53,zc+.15,.045,ink,1,6)
    for s in (-1,1):
        line([(-.8,.3,zc+.8),(-.8+s*.12,.3,zc+1.0),(-.8+s*.35,.3,zc+1.05),(-.8+s*.45,.3,zc+.9)],.05,milk,6)
    for k in range(12):
        arc(-2.7+k*.49,.24,zc-1.02,.25,.2,(teal,'5d9fb0')[k%2],.08,10)
h.roof()
for x in (-14,-7,0,7,14):
    h.dormer(x,1.15,DORMER)
for x in (-10.5,-3.5,3.5,10.5):
    h.dormer(x,1.15,DORMER,back=True)
for x in (-15.5,-5.5,5.5,15.5):
    h.chimney(x,-2.2)
h.paving(6,'a9aca6',back=6)

kit.section='Yard'
for s in (-1,1):
    pot(s*3.0,D+.65,.09,.34)
    bouquet(s*3.0,D+.65,.66,.36,22)
    asset('bench_back',s*6.4,D+.85,.09,tints=[navy])
    asset('street_lamp',s*12.0,D+3.6,.05,0 if s<0 else pi)
    asset('tree_apple',s*9.5,-D-4.2)
for k in range(4):
    x=-6+k*2.7
    for s in (-1,1):
        box(x+s*1.1,-D-4.4,1.1,.1,.1,2.2,oak)
    rod((x-1.1,-D-4.4,2.15),(x+1.1,-D-4.4,2.15),.02,'cea465',5)
    box(x,-D-4.4,1.45,1.6,.04,1.35,(milk,coral,sun,teal)[k])
    kit.solid_box(x,-D-4.4,0,2.4,.3,2.2)
for k in range(3):
    asset('woodpile',-13+k*2.7,-D-.9,.05)
    asset('barrel_open',8+k*1.0,-D-.9,.05)
for y in (6,2.6,-.8):
    asset('garden_flowers',W+1.3,y,0,pi/2,tints=[coral,sun])
    asset('garden_cabbage',W+1.3,y-1.7 if y<0 else y-8.6,0,pi/2)

LOOKS=[(navy,coral,sun),(teal,sun,coral),(plum,moss,sun),(coral,navy,milk),(moss,plum,coral),(sun,teal,navy)]
h.room(0,'b98e62',slabs=(-5.3,5.3,'b9b4a6'))
h.stairs(0,sun)
h.room(1,'a77a50')
tenement(h,LOOKS)
kit.section='Room0'
# Common hall: long tables, kitchen corner, laundry, children's corner.
for x in (-5.6,4.4):
    asset('table_long',x,2.5)
    asset('mugs',x-.7,2.5,.92)
    asset('supper',x+.6,2.5,.92,tints=[coral])
    for s in (-1,1):
        asset('bench',x-.85,2.5+s*.95,tints=[teal])
        asset('bench',x+.85,2.5+s*.95,tints=[teal])
asset('vat_low',8.4,-3.0,k=.85,tints=['7fb6c8'])
asset('vat_low',11.2,-3.0,k=.85,tints=['7fb6c8'])
asset('basket_full',9.8,-3.4,.03,tints=[milk])
asset('stove_kitchen',2.9,-4.5,size=(2.3,None,None))
asset('table',-4.3,-3.0,tints=[])
asset('baking_kit',-4.3,-3.0,.92)
asset('barrel_open',-6.2,-3.4)
asset('sack',-7.0,-3.4)
asset('fireplace',17.1,-3.2,0,pi/2)
asset('armchair',15.4,-2.6,0,-pi/2,tints=[coral,sun])
asset('rug',16.0,2.9,.07,tints=[navy,sun])
asset('rocking_horse',16.6,2.6,0,.5,tints=[coral,sun])
asset('toys',15.6,3.6,.07)
asset('sofa',9.0,3.0,0,pi,tints=[navy,sun])
asset('shelf_books',11.6,3.6,0,pi)
asset('coat_rack',-4.0,8.6,0,-pi/2,tints=[navy,coral])
asset('carpet',0,8.4,.07,k=.8,tints=[navy,coral])
kit.section='Room1'
with place((0,0,3.2)):
    asset('carpet',4.0,0,.07,pi/2,tints=[navy,coral])
    asset('carpet',-7.0,0,.07,pi/2,tints=[teal,sun])
    for k,(x,s) in enumerate(((-6.2,1),(1.8,1),(9.8,1),(-6.2,-1),(1.8,-1),(9.8,-1))):
        c=LOOKS[k]
        asset('rug_round',x,s*2.9,.07,tints=[c[0],c[2]])
        asset('table_round',x,s*2.9,tints=[c[1]],k=.9)
        for t in (-1,1):
            asset('armchair',x+t*1.4,s*2.9,0,t*pi/2,tints=[c[0],c[2]])
    asset('clock',17.5,2.6,0,pi/2)
    asset('sofa',17.4,0,0,pi/2,tints=[coral,sun])
    asset('shelf_books',17.5,-2.6,0,pi/2)
h.walk(0,(0,10),(0,0),'entry')
h.shot(0,-1.0,0,'hall')
h.shot(0,11.5,0,'laundry')
h.shot(1,1.0,0,'gallery')
h.shot(1,-10.1,6.4,'flat')
h.save('whale-house','whale_house')
