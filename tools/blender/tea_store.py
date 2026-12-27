"""House 0679: tea and spice store with a teapot on the signboard. Metres, local +Y towards the northern street."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from house_kit import *

teal,sun,red,milk,leaf,plum,spice='2f7f7a','e2a443','b0402c','f4e6c8','7f9a4c','784568','c8702f'
W,D=8.4,6.45
def wave(x,y):
    """Rows of scallops from saffron to paprika."""
    v=abs(y)+.05*sin(x*2.8)
    return r.choice([('f0c35a','e8b548'),('e2a443','d99538'),('d07f33','c8702f'),('b8542c','ad4a2a')][min(3,int(v*4))])
h=House(679,W,D,1,('dfa56a','f0dcb0'),(teal,sun),wave,(teal,'5aa39a'),entry=1.3,orbit=34,focus=4.4,overhang=1.4)
h.wall('front',0,[(s*x,.95,1.35,1.72) for s in (-1,1) for x in (4.1,6.7)],[s*x for s in (-1,1) for x in (2.8,5.4,8.1)],skip=1.3,shutters=False,planters=(0,1,2,3))
h.bays('back',0,6,1.22,1.6,1.05)
for q in ('left','right'):
    h.bays(q,0,4,1.22,1.6,1.05)
h.doorway('gate_leaf',(teal,sun))
h.roof()
kit.section='Exterior0'
zc=h.board(3.3,2.0,'24524f',sun)
# Round teapot with a cup, steam and tea leaves on the signboard.
asset('teapot',-.25,D+.42,zc-.78,0,k=3.6,size=None,tints=[red,sun])
with h.side('front'):
    for k in range(3):
        line([(1.05+k*.13,.34,zc+.45),(1.12+k*.13,.34,zc+.56),(1.02+k*.13,.34,zc+.68),(1.1+k*.13,.34,zc+.8)],.025,milk,5)
    for x,z in ((-1.35,.6),(-1.4,-.5),(1.35,-.6)):
        for s in (-1,1):
            beam(x,.3,zc+z,x+s*.2,.3,zc+z+.16,.1,leaf)
for x in (-6.0,6.0):
    h.dormer(x,1.1,[teal,'3b9089','276b67'])
h.chimney(-6.6,-1.7)
kit.section='Exterior0'
with h.side('front'):
    for s in (-1,1):
        beam(s*2.75,.1,2.0,s*2.75,1.05,2.7,.12,oak)
        box(s*2.75,.75,2.78,1.1,.95,.1,honey,.02)
for s,c in ((-1,(red,sun)),(1,(leaf,milk))):
    asset('teapot',s*2.75,D+.75,2.83,0 if s>0 else pi,k=1.9,tints=c)
h.paving(5,'b5a48c',back=3.4)

kit.section='Yard'
asset('spice_sacks',5.2,D+.9,.09)
asset('tea_chest',-4.4,D+.85,.09,.1,tints=[red,sun])
asset('tea_chest',-5.4,D+.85,.09,-.1,tints=[teal,sun])
asset('street_lamp',8.0,D+2.2,.05,pi)
for s in (-1,1):
    pot(s*3.3,D+.65,.09,.32)
    bouquet(s*3.3,D+.65,.64,.34,20)
asset('cart',-5.0,-D-2.0,.05,tints=[teal])
asset('crate',-1.2,-D-.9,.05,.1)
asset('crate',.2,-D-.9,.05)
asset('barrel',2.0,-D-.8,.05)
asset('barrel',2.9,-D-.8,.05)
asset('post_lamp',5.0,-D-2.2,.05)
asset('tree_apple',-W-3.0,-1)
asset('bush',W+1.0,2.6)
asset('garden_flowers',W+1.2,-1.6,0,pi/2,tints=[spice,sun])

# ---- one hall: tasting and counter in front, chests behind
h.room(0,'a8764a')
h.wall_x(-8.2,-1.3,-1.4)
h.wall_x(1.3,8.2,-1.4)
asset('carpet',0,2.6,.07,tints=[teal,red])
asset('bar',4.9,1.5,size=(4.2,None,None))
asset('scales',4.0,1.5,1.12)
asset('teapot',5.0,1.5,1.12,.4,tints=[red,milk])
asset('teapot',5.8,1.5,1.12,-.3,tints=[plum,sun])
for k in range(3):
    asset('shelf_jars',2.9+k*1.9,-1.05)
    asset('shelf_jars',-2.9-k*1.9,-1.05)
for x,y,c in ((-4.8,1.7,red),(-5.6,4.7,teal)):
    asset('rug_round',x,y,.07,k=.95,tints=[c,sun])
    asset('table_round',x,y,k=.9,tints=[c])
    asset('teapot',x,y,.8,.5,k=.9,tints=[sun,c])
    asset('mugs',x+.1,y+.32,.8,k=.6)
    for q in (0,pi*2/3,-pi*2/3):
        asset('chair',x-1.1*sin(q),y+1.1*cos(q),0,q+pi,tints=[(teal,red)[c==teal]])
asset('spice_sacks',4.6,5.6,0,pi)
asset('spice_sacks',7.7,4.2,0,pi/2)
asset('post_lamp',-1.9,.6,0,pi)
asset('post_lamp',1.9,4.6)
colours=((teal,sun),(red,sun),(leaf,milk),(plum,sun),(spice,milk),('2b4a6b',sun))
for i in range(4):
    for j in range(2):
        for k in range(2-(i%2)*(j%2)):
            asset('tea_chest',-7.6+i*.95,-5.7+j*.8,.0+.72*k,.06*((i+j+k)%3-1),tints=colours[(i+j*2+k*3)%6])
            asset('tea_chest',7.6-i*.95,-5.7+j*.8,.0+.72*k,.06*((i+k)%3-1),tints=colours[(i*2+j+k)%6])
asset('spice_sacks',-6.2,-2.0,0,pi)
asset('spice_sacks',-3.4,-2.0,0,pi)
asset('table',3.6,-2.1,0,pi,size=(2.2,.8,None))
asset('scales',3.1,-2.1,.92)
asset('teapot',4.1,-2.1,.92,tints=[teal,sun])
asset('sack',6.0,-2.0)
asset('sack',6.8,-2.0)
asset('barrel',-2.9,-5.8)
asset('barrel',2.9,-5.8)
for s in (-1,1):
    h.arm(s*1.3,-1.4,0,-.5)
    h.arm(s*8.0,-1.4,0,-.5)
h.walk(0,(0,4.8),(0,-3.8),'hall')
h.walk(0,(0,3.2),(-2.6,3.2),'tables')
h.walk(0,(0,3.2),(6.4,3.2),'counter')
h.walk(0,(0,-3.8),(-7.4,-3.6),'chests left')
h.walk(0,(0,-3.8),(7.4,-3.6),'chests right')
h.shot(0,.2,2.6,'shop')
h.shot(0,.4,-3.7,'store')
h.save('tea-store','tea_store')
