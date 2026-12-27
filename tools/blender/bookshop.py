"""House 0680: book and map shop below, six flats. Metres, local +Y towards the eastern street."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from flats import *

navy,red,sun,milk,teal,plum,moss='2b4a6b','912736','e2a443','f4e6c8','347775','784568','8c9a4c'
W,D=10.5,7.5
spines=[]
x=-20
while x<20:
    w=r.uniform(.75,1.7)
    spines.append((x,x+w,r.choice(['a33a3f','2f6f86','d09a3e','3b5688','7d4d80','7f9147','c2603f'])))
    x+=w
def shelf(x,y):
    """The roof is a row of book spines with gilded bands."""
    v=abs(y)
    c=next((c for a,b,c in spines if a<=x<b),navy)
    return gold if .16<v<.25 or .78<v<.86 else tint(c,r.uniform(.92,1.08))
h=House(680,W,D,2,('9db8b4','eee0c2'),(red,sun),shelf,(red,'b5535c'),focus=5.4,overhang=1.7)
h.wall('front',0,[(s*x,.8,1.5,1.9) for s in (-1,1) for x in (3.2,5.7,8.4)],[s*x for s in (-1,1) for x in (1.95,4.45,7.0,10.2)],skip=.79,shutters=False,planters=(0,5))
h.wall('front',1,[(s*x,.86,1.06,1.76) for s in (-1,1) for x in (4.1,6.3,8.7)],[s*x for s in (-1,1) for x in (3.0,5.2,7.5,10.2)],planters=(0,1,2,3,4,5))
for j in range(2):
    h.bays('back',j,8,1.1,1.72,.9,shutters=j>0)
    for q in ('left','right'):
        h.bays(q,j,5,1.1,1.72,.9,shutters=j>0)
h.doorway('door',(red,sun))
kit.section='Exterior1'
with h.side('front'):
    # A giant open book on a bracketed shelf, a quill in an inkwell and a candle.
    zc=4.8
    box(0,.05,zc,5.4,.1,2.4,navy,.02)
    for s in (-1,1):
        box(0,.13,zc+s*1.22,5.5,.16,.13,sun,.02)
        box(s*2.7,.13,zc,.14,.16,2.5,sun,.02)
        beam(s*1.6,.1,2.85,s*1.6,.95,3.4,.14,oak)
    box(0,.58,3.5,4.6,1.1,.14,honey,.03)
    for s in (-1,1):
        # Cover, pages and lines are parallel plates that open away from the spine.
        m=(0,0,-s*.28)
        box(s*.92,.62,zc-.12,1.86,.09,1.95,red,.02,m)
        box(s*.9,.72,zc-.1,1.72,.12,1.78,'e8d9b8',.02,m)
        box(s*.89,.785,zc-.1,1.66,.05,1.72,'fbf3df',.02,m)
        for k in range(7):
            if s>0 and k<4:
                continue
            box(s*.9,.82,zc+.55-k*.2,(1.2,1.3,1.05)[k%3],.02,.055,'6b5a4a',0,m)
    rod((.9,.72,zc+.25),(.9,.86,zc+.25),.42,'8fb6c4',14)
    rod((.78,.75,zc+.18),(.78,.89,zc+.18),.2,moss,8)
    rod((1.08,.7,zc+.36),(1.08,.86,zc+.36),.16,sun,8)
    box(0,.5,zc-.12,.16,.1,1.95,red,.02)
    beam(0,.8,zc+.8,.06,.95,zc-1.35,.1,gold)
    loft([ring(q,z,12,2.15,.62) for z,q in ((3.57,.22),(3.62,.26),(3.85,.22),(3.92,.12),(4.0,.14))],teal)
    quill=[(2.15+.03*k*k*.35,.62,3.95+k*.22) for k in range(8)]
    line(quill,.025,milk,5)
    for k,(x,y,z) in enumerate(quill[2:]):
        for s in (-1,1):
            beam(x,y,z,x+s*(.26-.02*k),y,z+.2,.07,milk)
    rod((-2.15,.62,3.57),(-2.15,.62,3.63),.26,gold,12)
    rod((-2.15,.62,3.63),(-2.15,.62,4.2),.12,'fbf3df',10)
    kit.section+='Glow'
    loft([ring(q,z,8,-2.15,.62) for z,q in ((4.24,.03),(4.33,.08),(4.52,.01))],glass)
    kit.section=kit.section[:-4]
    for s in (-1,1):
        lantern(s*3.05,.8,5.8)
        beam(s*3.0,.05,6.16,s*3.05,.85,6.16,.07,ink)
h.roof()
for x in (-6.6,0,6.6):
    h.dormer(x,1.05,[navy,'36597b','24405c'])
for x in (-3.6,3.6):
    h.dormer(x,1.05,[navy,'36597b','24405c'],back=True)
h.chimney(8.4,-1.6)
h.chimney(-7.6,-1.6)
h.paving(4,'a9a69e',back=3.6)

kit.section='Yard'
for s in (-1,1):
    pot(s*1.95,D+.62,.09,.32)
    bouquet(s*1.95,D+.62,.62,.34,20)
asset('table',4.9,D+.85,.09,size=(2.4,.85,None))
for k in range(4):
    asset('book_stack',4.1+k*.53,D+.85,1.01,.3*k,tints=[(red,navy,plum,teal)[k],(sun,moss,milk,red)[k]])
asset('bench_back',-5.2,D+.8,.09,tints=[navy])
asset('street_lamp',9.6,D+1.9,.05,pi)
asset('bench_back',-3.6,-D-1.0,.05,pi,tints=[red])
asset('table_round',.4,-D-2.0,.05,tints=[teal])
asset('book_open',.4,-D-2.0,.95,tints=[red])
for s in (-1,1):
    asset('chair',.4+s*1.15,-D-2.0,.05,-s*pi/2,tints=[navy])
asset('woodpile',5.6,-D-.9,.05)
asset('barrel_open',8.0,-D-.9,.05)
asset('tree_blossom',-W-3.0,1)
asset('garden_flowers',W+1.2,2.0,0,pi/2,tints=[red,sun])
asset('garden_cabbage',W+1.2,-1.4,0,pi/2)
asset('bush',W+1.0,-5.0)

# ---- ground floor: shop in front, two flats behind
h.room(0,'9c6c46')
h.stairs(0,sun)
h.wall_x(-6.4,-1.3,.95)
h.wall_x(1.3,10.3,.95)
asset('carpet',0,4.6,.07,pi/2,k=.8,tints=[red,navy])
for k in range(3):
    asset('book_wall',-5.3+k*1.75,1.3)
for k in range(4):
    asset('book_wall',2.5+k*1.75,1.3)
asset('book_wall',10.0,3.6,0,pi/2)
asset('book_wall',10.0,5.4,0,pi/2)
asset('table_long',3.8,6.5)
for k in range(5):
    asset('book_stack',2.8+k*.5,6.5,.92,.4*k,tints=[(red,navy,plum,teal,moss)[k],(sun,moss,milk,red,navy)[k]])
asset('table',6.4,3.7,size=(1.9,1.0,None))
asset('book_open',6.1,3.7,.92,.1,tints=[navy])
asset('book_stack',6.95,3.75,.92,tints=[red,teal])
asset('chair',6.4,4.7,0,pi,tints=[red])
asset('globe',8.3,3.4,tints=['3f7fa0'])
asset('armchair',8.4,6.2,0,pi*.8,tints=[teal,sun])
asset('map_board',10.2,1.85,0,pi/2)
asset('rug_round',8.2,5.8,.07,k=.8,tints=[teal,sun])
asset('table',-3.6,3.6,size=(2.2,1.0,None))
for k in range(3):
    asset('book_stack',-4.3+k*.7,3.6,.92,.5*k,tints=[(teal,plum,red)[k],(red,sun,navy)[k]])
asset('armchair',-3.0,6.4,0,pi,tints=[red,sun])
asset('globe',-4.4,6.5,k=.9,tints=[teal])
asset('post_lamp',1.6,5.0)
asset('post_lamp',-1.7,5.6,0,pi)
h.arm(-1.3,.95,0,.45)
h.arm(1.3,.95,0,-.42)
h.arm(9.0,.95,0,-.42)
flat_d(h,0,-2.25,False,red,navy,sun)
flat_d(h,0,6.1,False,teal,plum,sun,five=True)
kit.section='Room0'
for x in (-6.4,1.92):
    h.wall_y(x,-7.3,-.95)
four_flats(h,1,[(navy,red,sun),(plum,teal,sun),(moss,red,navy),(red,teal,sun)])
h.walk(0,(0,5.8),(0,0),'hall')
h.walk(0,(0,4.75),(-9.1,4.85),'to stairs')
h.walk(0,(0,2.6),(4.6,2.6),'shelves')
h.walk(0,(-7.3,-3.6),(-7.3,0),'back landing')
h.walk(0,(-7.3,0),(8.6,0),'corridor 0')
h.shot(0,.2,3.8,'shop')
h.shot(0,6.0,2.5,'reading')
h.shot(1,-2.25,1.9,'flat')
h.save('bookshop','bookshop')
