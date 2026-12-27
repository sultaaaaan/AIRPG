"""House 0663: bowyer and fletcher with a shooting range, a family above. Metres, local +Y towards the eastern alley."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from flats import *

pine,moss,red,milk,sun,sky='35583f','8c9a4c','b0402c','f4e6c8','e2a443','5d8f96'
W,D=6.6,5.4
h=House(663,W,D,2,('a9a06a','ece0b4'),(red,sun),['4f6b3c','5f7d45','425c36','6f8c50'],(pine,moss),focus=4.6,overhang=1.2)
h.wall('front',0,[(s*x,.95,1.2,1.72) for s in (-1,1) for x in (3.1,5.2)],[s*x for s in (-1,1) for x in (2.05,4.15,6.3)],shutters=False,skip=.79,planters=(0,3))
h.wall('front',1,[(s*5.3,.86,1.06,1.76) for s in (-1,1)],[s*x for s in (-1,1) for x in (4.3,6.3)],planters=(0,1))
h.bays('back',0,5,1.22,1.74,.95,shutters=False)
h.bays('back',1,5,1.08,1.74,.86)
for q in ('left','right'):
    h.bays(q,0,3,1.22,1.74,.95,shutters=False)
    h.bays(q,1,3,1.06,1.76,.86)
h.doorway('door',(red,sun))
kit.section='Exterior1'
with h.side('front'):
    # A great bow lies across the storey, its arrow points along the alley.
    box(0,.06,4.72,8.0,.12,2.5,pine,.02)
    for s in (-1,1):
        box(0,.14,4.72+s*1.27,8.1,.16,.13,sun,.02)
        box(s*4.02,.14,4.72,.14,.16,2.6,sun,.02)
    pts=[(-3.5+7*k/20,.36,3.95+1.45*(1-(k/10-1)**2)) for k in range(21)]
    for k,(a,b) in enumerate(zip(pts,pts[1:])):
        rod(a,b,.17-.007*abs(k-9.5),'7a4128' if k in(9,10) else honey,9)
    for s in (-1,1):
        q=pts[0] if s<0 else pts[-1]
        rod(q,(q[0]+s*.22,.36,q[2]+.2),.09,sun,8)
        rod(q,(0,.36,3.78),.025,milk,5)
        for k in range(2):
            rod((s*(.55+k*.5),.33,5.36-.12*k),(s*(.63+k*.5),.33,5.34-.12*k),.19,red,9)
    rod((0,.5,3.6),(0,.5,5.75),.05,'d8ab6a',7)
    loft([[(-t,.5-t*.3,z),(t,.5-t*.3,z),(t,.5+t*.3,z),(-t,.5+t*.3,z)] for z,t in ((5.55,.2),(5.95,.01))],'8d949a')
    for s in (-1,1):
        for k in range(3):
            beam(s*.03,.5,3.72+k*.13,s*.24,.5,3.62+k*.13,.05,red if k%2==0 else milk)
        for x,z,t in ((s*3.1,4.0,.42),):
            for q,c in enumerate((red,milk,red,sun)):
                rod((x,.13,z),(x,.2+q*.02,z),t*(1-q*.25),c,20)
        lantern(s*4.35,.8,5.7)
        beam(s*4.3,.05,6.05,s*4.35,.85,6.05,.07,ink)
h.roof()
for x in (-3.9,3.9):
    h.dormer(x,1.05,[red,'c4553f','9c3626'])
h.dormer(0,1.2,[red,'c4553f','9c3626'],back=True)
h.chimney(4.9,-1.4)
kit.section='Roof'
z=h.top+h.rise
# Weather vane: an arrow through a ring.
rod((-1.4,0,z),(-1.4,0,z+1.5),.045,ink)
arc(-1.4,0,z+1.3,.3,.3,gold,.05,14)
rod((-2.4,0,z+1.3),(-.5,0,z+1.3),.045,gold,7)
poly_xz([(-.55,z+1.12),(-.1,z+1.3),(-.55,z+1.48)],0,.08,gold)
for k in range(2):
    poly_xz([(-2.5+k*.2,z+1.05),(-2.35+k*.2,z+1.3),(-2.5+k*.2,z+1.55),(-2.6+k*.2,z+1.3)],0,.05,red)
h.paving(4,'a8a088',back=9.4)

# ---- yard: a range behind the house
kit.section='Yard'
Y=-D-9.0
for x,c in ((-4.2,red),(0,sky),(4.2,red)):
    asset('target',x,Y,.05,0,tints=[c,milk])
    asset('hay_bale',x-.85,Y-.2,.05,pi/2)
    asset('hay_bale',x+.85,Y-.2,.05,pi/2)
for x in (-2.1,2.1):
    for k in range(4):
        box(x,Y+1.2+k*1.5,.1,.09,1.3,.05,milk)
box(0,-D-1.9,.1,12,.12,.05,milk)
asset('arrow_barrel',-1.5,-D-1.2,.05,tints=[red])
asset('arrow_barrel',2.9,-D-1.2,.05,tints=[sky])
asset('bench',-4.4,-D-.9,.05,tints=[pine])
for s in (-1,1):
    for k in range(4):
        asset('fence',s*(W+.45),-D-1.6-k*2,.0,pi/2,tints=[moss,sun])
    asset('fence_post',s*(W+.45),-D-8.6+0,0)
asset('post_lamp',.3,-D-.8,.05,pi/2)
asset('street_lamp',-6.7,D+1.9,.05)
asset('target',5.4,D+.75,.09,0,k=.9,tints=[red,milk])
asset('bench_back',-3.4,D+.85,.09,tints=[pine])
asset('tree_birch',-W-2.6,1.5)

# ---- ground floor: shop, fletcher's table, bow workshop behind
h.room(0,'ad8556')
h.stairs(0,sun)
h.wall_x(-4.0,-1.1,-1.9)
h.wall_x(.7,6.4,-1.9)
h.wall_y(-4.05,-1.8,1.95)
with place((-3.95,.05,0),-pi/2):
    box(0,.05,.85,3.5,.1,.1,honey)
    for k in range(5):
        asset('bow',(k-2)*.66,.05,.42,tints=[('b67a44','7a4128','d8ab6a','855039','c99257')[k]])
for k in range(5):
    asset('bow',1.35+k*1.0,-1.8,.4,tints=[('855039','d8ab6a','7a4128','c99257','b67a44')[k]])
asset('table_long',4.2,2.6,0,pi/2,size=(3.0,1.0,None))
asset('fletcher_kit',4.2,2.0,.92,pi/2)
asset('fletcher_kit',4.2,3.2,.92,pi/2)
stool(3.1,2.0)
stool(3.1,3.2)
asset('bow_rack',5.95,.0,0,pi/2)
for k in range(3):
    asset('arrow_barrel',1.4+k*.7,-1.35,tints=[(red,sky,sun)[k]])
asset('target',-2.2,.2,0,-.5,tints=[sky,milk])
asset('rug',.0,2.6,.07,0,tints=[pine,sun])
asset('shelf',-2.6,4.95,0,pi)
for k in range(2):
    asset('fletcher_kit',-2.6,4.92,.7+k*.545,pi)
asset('chest',2.2,4.85,0,pi,tints=[pine])
asset('stove_tiled',5.8,4.5,0,pi/2,tints=[pine],size=(None,.85,1.7))
asset('post_lamp',1.3,3.7,0,0)
asset('tool_wall',3.5,-2.02,0,pi)
asset('workbench',3.4,-2.65,0,pi,size=(2.7,.85,None))
asset('joiner_kit',3.0,-2.65,.93,pi)
stool(3.4,-3.55)
asset('wood_shavings',3.2,-3.9,.07)
asset('trestle',4.0,-4.75,0,0)
asset('trestle',5.6,-4.75,0,0)
for k in range(4):
    rod((3.4,-5.0+k*.17,.7),(6.2,-5.0+k*.17,.72),.04,[honey,'d8ab6a','c99257',honey][k],6)
asset('lumber',.9,-4.8,0,0,size=(2.6,.8,.6))
asset('shelf_jars',-2.7,-4.95)
asset('basket_full',-1.2,-4.75,.03,tints=[milk])
h.arm(-1.1,-1.9,0,.5)
h.arm(.7,-1.9,0,-.5)
h.arm(6.1,-1.9,0,-.5)
h.room(1,'9c7348')
flat_b(h,1,pine,sky,red)
h.walk(0,(0,4),(0,-1.2),'hall')
h.walk(0,(-.2,-1),(-.2,-3.3),'store')
h.walk(0,(0,4),(-5.2,4),'to stairs')
h.walk(0,(-.2,-3.4),(-5.2,-3.6),'back landing')
h.shot(0,.3,1.2,'shop')
h.shot(0,.9,-3.4,'workshop')
h.shot(0,0,-9.6,'range')
h.save('bowyer','bowyer')
