"""House 0647: the Golden Goose tavern, three storeys. Metres, local +Y towards the crossroads in the south-west."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from flats import *

red,sun,pine,milk,navy,plum,teal='a8323a','e2a443','35583f','f4e6c8','2b4a6b','8f4a5c','347775'
W,D=6.6,5.4
def check(x,y):
    """Diamond pattern of the roof, y runs from 0 at the ridge to 1 at the eaves."""
    u,v=(x/2.3)%1-.5,(abs(y)*2.8)%1-.5
    return sun if .33<abs(u)+abs(v)<.5 else ('8a3324' if abs(u)+abs(v)<=.33 else 'b5482f')
h=House(647,W,D,3,('b07a50','f0d9a4','e8c98e'),(sun,pine),check,(pine,'8c9a4c'),entry=1.0,orbit=38,focus=6.6,overhang=1.9)
h.wall('front',0,[(s*x,.95,1.2,1.72) for s in (-1,1) for x in (3.2,5.2)],[s*x for s in (-1,1) for x in (2.2,4.2,6.3)],skip=1.0,shutters=False,planters=(0,1,2,3))
h.wall('front',1,[(s*x,.86,1.06,1.76) for s in (-1,1) for x in (3.3,5.3)],[s*x for s in (-1,1) for x in (2.2,4.3,6.3)],planters=(0,1,2,3))
h.bays('front',2,5,1.06,1.76,.86,planters=(1,2,3))
h.bays('back',0,5,1.22,1.74,.95,shutters=False)
for q in ('left','right'):
    h.bays(q,0,3,1.22,1.74,.95,shutters=False)
for j in (1,2):
    h.bays('back',j,5,1.08,1.74,.86)
    for q in ('left','right'):
        h.bays(q,j,3,1.06,1.76,.86)
h.doorway('door',(red,sun))
kit.section='Exterior1'
with h.side('front'):
    # Golden goose on a nest over the door, a huge tankard at each side of it.
    box(0,.75,3.42,4.0,1.5,.16,honey,.03)
    for s in (-1,1):
        beam(s*1.5,.1,2.65,s*1.5,1.1,3.35,.15,oak)
    rod((0,.85,3.5),(0,.85,3.9),.75,'b98a3a',14,.85)
    for k in range(22):
        a=k*2*pi/22
        beam(.8*cos(a),.85+.8*sin(a)*.8,3.72+.1*(k%2),.8*cos(a+.7),.85+.8*sin(a+.7)*.8,3.86,.06,('d9b55d','c79f47')[k%2])
    loft([[(u,.85+q*cos(a*pi/5)*.85,4.25+v+q*sin(a*pi/5)) for a in range(10)] for u,q,v in ((-1.0,.05,.32),(-.7,.25,.14),(-.2,.5,.0),(.3,.48,.04),(.62,.2,.2))],gold)
    for a,b,q in (((.4,4.45),(.68,4.95),.2),((.68,4.95),(.55,5.35),.16)):
        rod((a[0],.85,a[1]),(b[0],.85,b[1]),q,gold,10,q*.85)
    bead(.6,.85,5.5,.24,gold,.92,10)
    beam(.75,.85,5.5,1.12,.85,5.42,.13,'e08a35')
    for s in (-1,1):
        bead(.7,.85+s*.19,5.56,.045,ink,1,6)
        box(-.25,.85+s*.44,4.38,.95,.1,.42,sun,.04,(0,-.2,0))
        x=s*1.55
        rod((x,.8,3.5),(x,.8,4.35),.36,oak,12,.33)
        for z in (3.6,4.12):
            rod((x,.8,z),(x,.8,z+.08),.375,brass,12)
        for k in range(6):
            a=k*pi/3
            bead(x+.2*cos(a),.8+.2*sin(a),4.4,.18,milk,.9,7)
        bead(x,.8,4.52,.2,milk,.8,7)
        arc(x+s*.42,.8,3.93,.17,.26,oak,.055,9)
        lantern(s*2.55,.85,5.75)
        beam(s*2.5,.05,6.12,s*2.55,.9,6.12,.07,ink)
h.roof()
for x in (-3.9,0,3.9):
    h.dormer(x,1.0,[pine,'43694b','2b4a35'])
h.dormer(2.4,1.0,[pine,'43694b','2b4a35'],back=True)
h.chimney(5.0,-1.2)
h.chimney(-4.9,-1.4)
kit.section='Roof'
z=h.top+h.rise
rod((2.0,0,z),(2.0,0,z+1.1),.045,ink)
bead(2.0,0,z+.55,.12,gold)
asset('goose',2.0,0,z+1.05,k=1.5)
h.paving(6,'b3a58e',back=6.0)

# ---- yard: beer garden behind, a table in the street
kit.section='Yard'
for x,y in ((-3.4,-D-2.2),(-3.4,-D-4.6),(1.2,-D-3.4)):
    asset('table',x,y,.05)
    asset('mugs',x,y,.97)
    for s in (-1,1):
        asset('bench',x,y+s*.85,.05,tints=[pine])
asset('keg_rack',5.0,-D-1.0,.05)
for x in (3.6,4.5):
    asset('barrel',x,-D-3.6,.05)
asset('crate',5.8,-D-3.8,.05,.2)
asset('woodpile',5.0,-D-5.4,.05)
for x in (-1.1,3.1):
    asset('post_lamp',x,-D-5.6,.05)
asset('tree_apple',-W-2.6,-D-3.5)
asset('barrel',-4.3,D+1.2,.09)
asset('mugs',-4.3,D+1.2,1.05,k=.55)
stool(-5.2,D+1.3)
stool(-3.5,D+1.4)
asset('bench_back',4.2,D+.85,.09,tints=[pine])
asset('street_lamp',6.6,D+2.4,.05,pi)
asset('goose',2.6,D+2.0,.09,.6)
asset('goose',3.4,D+2.5,.09,2.2)
for s in (-1,1):
    pot(s*2.15,D+.6,.09,.32)
    bouquet(s*2.15,D+.6,.62,.32,20)

# ---- ground floor: hall, bar, kitchen behind
h.room(0,'9c6b42')
h.stairs(0,gold)
h.wall_x(-4.0,-1.1,-2.0)
h.wall_x(.7,6.4,-2.0)
asset('fireplace',-2.6,-1.42,tints=[teal],size=(2.0,None,None))
asset('bar',5.25,.4,0,pi/2,tints=[pine,sun])
asset('keg_rack',3.6,-2.0+.6,0,0,size=(2.0,.8,1.5))
for y in (-.6,.4,1.4):
    stool(4.2,y)
asset('table_round',2.1,2.6,tints=[red])
asset('mugs',2.1,2.6,.88,k=.8)
asset('table_round',4.6,3.8,tints=[sun])
asset('mugs',4.6,3.8,.88,.8,k=.8)
for x,y,c in ((2.1,2.6,red),(4.6,3.8,pine)):
    for s in (-1,1):
        asset('chair',x+s*1.1,y,0,s*pi/2,tints=[c])
asset('table',-2.4,1.8,size=(2.2,.95,None))
asset('supper',-2.4,1.8,.92,tints=[red])
for s in (-1,1):
    asset('bench',-2.4,1.8+s*.8,tints=[pine])
asset('chest',-3.0,4.85,0,pi,tints=[red])
asset('clock',-1.7,4.9,0,pi)
asset('coat_rack',2.6,5.05,0,pi,tints=[navy,plum])
asset('stove_kitchen',2.6,-4.65,size=(2.4,None,None))
asset('cupboard',4.9,-4.85,tints=[pine,sun])
asset('table',4.2,-2.95,size=(2.0,.85,None))
asset('supper',4.2,-2.95,.92,k=.8,tints=[teal])
asset('shelf_jars',-2.6,-4.95)
asset('barrel',-1.2,-4.75)
asset('sack',.7,-4.8)
asset('basket_full',6.0,-3.3,.03)
h.arm(-1.1,-2.0,0,.5)
h.arm(.7,-2.0,0,-.5)
asset('post_lamp',.95,.9,0,0)
h.walk(0,(0,4.1),(0,-1.3),'hall')
h.walk(0,(-.2,-1),(-.2,-3.6),'kitchen')
h.walk(0,(0,3.9),(-5.2,3.9),'to stairs')
h.walk(0,(-.2,-3.5),(-5.2,-3.6),'back landing')
h.shot(0,.1,1.8,'hall')
h.shot(0,.9,-3.7,'kitchen')

# ---- two guest floors: a passage and three rooms each
for j,(p,q,s3) in ((1,(red,navy,sun)),(2,(teal,plum,pine))):
    h.room(j,('a9764a','b8895a')[j-1])
    if j==1:
        h.stairs(1,gold)
    kit.section='Room%d'%j
    with place((0,0,3.2*j)):
        h.wall_x(-3.0,-1.6,1.2)
        h.wall_x(-.3,1.4,1.2)
        h.wall_x(-3.0,-1.6,-1.2)
        h.wall_x(-.3,1.4,-1.2)
        # The landing stays open along the rail, it leads to the next stairs.
        h.wall_y(-3.0,1.2,5.2)
        h.wall_y(-3.0,-5.2,-1.2)
        h.wall_y(1.4,-5.2,-.65)
        h.wall_y(1.4,.65,5.2)
        # Front room.
        asset('bed_double',-.2,4.1,0,pi,tints=[p,milk])
        asset('nightstand',.95,4.85,0,pi)
        asset('wardrobe',-2.0,4.85,0,pi,tints=[s3,milk])
        # Rear room.
        asset('bed_double',-.2,-4.1,tints=[q,milk])
        asset('nightstand',.95,-4.85)
        asset('chest',-2.2,-4.8,tints=[p])
        # The large room at the right gable.
        asset('bed_double',5.25,-3.6,0,pi/2,tints=[s3,milk])
        asset('bed_single',5.75,4.05,0,pi,tints=[p,milk])
        asset('bed_single',2.3,4.05,0,pi,tints=[q,milk])
        asset('table_round',4.3,1.0,tints=[p])
        asset('mugs',4.3,1.0,.88,k=.7)
        for t in (-1,1):
            asset('chair',4.3,1.0+t*1.1,0,pi if t>0 else 0,tints=[q])
        asset('rug',2.9,-2.6,.07,0,tints=[q,s3],size=(1.2,2.3,None))
        asset('wardrobe',2.3,-4.85,tints=[q,milk])
        asset('stove_tiled',5.8,-1.2,0,pi/2,tints=[p],size=(None,.8,1.7))
        h.arm(-1.6,1.2,0,-.4)
        h.arm(-1.6,-1.2,0,-.4)
        h.arm(1.4,.65,.45,0)
        asset('coat_rack',.55,1.08,0,pi,k=.8,tints=[p,s3])
    h.walk(j,(-3.6,0),(2.6,0),'passage %d'%j)
    h.walk(j,(-3.7,-3.6),(-3.7,3.6),'landing %d'%j)
    h.walk(j,(-.95,0),(-.95,2.3),'front room %d'%j)
    h.walk(j,(-.95,0),(-.95,-2.3),'rear room %d'%j)
    h.shot(j,-.9,.1,'rooms%d'%j)
h.save('tavern','tavern')
