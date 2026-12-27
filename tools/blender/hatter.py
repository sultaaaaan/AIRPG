"""House 0662: hatter, a single hall under a giant top hat. Metres, local +Y towards the north-western street."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from house_kit import *

plum,sun,mint,milk,navy,rose,moss='8f4a5c','e2a443','8fc0a9','f4e6c8','2b3f63','c4553f','8c9a4c'
W,D=8.4,6.45
def dots(x,y):
    u,v=(x/1.5+(int(y*5)%2)*.5)%1-.5,(y*5)%1-.5 if y>=0 else (-y*5)%1-.5
    return milk if u*u+v*v*.7<.06 else r.choice(['5f9c8a','6aa896','558f7f'])
h=House(662,W,D,1,('e3b3a0','f0dcb8'),(plum,sun),dots,(plum,'b06a7c'),entry=1.3,orbit=34,focus=4.4,overhang=1.4)
h.wall('front',0,[(s*x,.95,1.35,1.72) for s in (-1,1) for x in (4.1,6.7)],[s*x for s in (-1,1) for x in (2.8,5.4,8.1)],skip=1.3,shutters=False,planters=(0,1,2,3))
h.bays('back',0,6,1.22,1.6,1.05)
for q in ('left','right'):
    h.bays(q,0,4,1.22,1.6,1.05)
h.doorway('gate_leaf',(plum,sun))
h.roof()
kit.section='Roof'
z=h.top+h.rise
# The hat: brim, crown, ribbon, feather. It sits slightly askew on a round drum.
rod((0,0,z-1.3),(0,0,z+.1),2.3,h.paint[1],24)
rod((0,0,z-.05),(0,0,z+.12),2.4,wood,24)
m=Matrix.Translation((0,0,z+.1)) @ Matrix.Rotation(-.09,4,'X') @ Matrix.Rotation(.07,4,'Y')
def turn(q,v,n=28):
    return [tuple(m @ Vector((q*cos(a*2*pi/n),q*sin(a*2*pi/n),v))) for a in range(n)]
loft([turn(3.1,.16),turn(3.3,.05),turn(3.35,.2),turn(3.1,.26),turn(2.0,.2)],navy)
loft([turn(1.95,.15),turn(1.85,1.2),turn(1.95,2.4),turn(2.15,3.1),turn(2.1,3.22),turn(1.2,3.2)],navy)
loft([turn(2.03,.24),turn(1.97,.9),turn(1.6,.9)],plum)
loft([turn(2.06,.24),turn(2.05,.34),turn(1.8,.34)],gold)
loft([turn(2.0,.84),turn(1.99,.94),turn(1.7,.94)],gold)
for s in (-1,1):
    p=m @ Vector((s*.5,2.05,.58))
    box(*p,.85,.22,.6,plum,.08,(0,s*.2,0))
p=m @ Vector((0,2.12,.58))
box(*p,.3,.3,.42,gold,.05)
quill=[tuple(m @ Vector((1.75+.1*k+.012*k*k,.9,.6+.42*k))) for k in range(9)]
line(quill,.05,milk,6)
for k,(x,y,q) in enumerate(quill[1:]):
    for s in (-1,1):
        beam(x,y,q,x+s*(.62-.05*k),y,q+.42,.16,(rose,sun)[k%2])
for x in (-6.0,6.0):
    h.dormer(x,1.1,[plum,'a05a6c','7c3e50'])
h.chimney(-6.6,-1.7)
kit.section='Exterior0'
with h.side('front'):
    # Painted hat boxes and three wooden hats along the lintel.
    for s in (-1,1):
        beam(s*2.75,.1,2.0,s*2.75,1.05,2.7,.12,oak)
        box(s*2.75,.75,2.78,1.1,.95,.1,honey,.02)
for s,kind,c in ((-1,'hat_wide',(rose,sun)),(1,'hat_pointed',(moss,gold))):
    asset(kind,s*2.75,D+.75,2.83,0,k=1.6,tints=c)
h.paving(6,'b5a494',back=1.8)

kit.section='Yard'
asset('hat_stand',5.2,D+1.5,.09)
asset('bench_back',-5.2,D+.85,.09,tints=[plum])
asset('street_lamp',8.2,D+2.4,.05,pi)
for s in (-1,1):
    pot(s*3.3,D+.65,.09,.34)
    bouquet(s*3.3,D+.65,.66,.36,22)
asset('barrel_open',-5.5,-D-.9,.05,tints=[mint])
asset('barrel_open',-4.6,-D-.9,.05,tints=[plum])
asset('woodpile',1.5,-D-.9,.05)
asset('tree_blossom',-W-3,-1)
asset('bush',W+.9,2)
asset('garden_flowers',W+1.1,-2.5,0,pi/2,tints=[rose,sun])

# ---- one hall: shop in front, felt and forms behind
h.room(0,'b48256')
h.wall_x(-8.2,-1.3,-1.6)
h.wall_x(1.3,8.2,-1.6)
asset('carpet',0,2.6,.07,tints=[plum,navy])
asset('hat_stand',-2.6,4.4)
asset('hat_stand',2.6,4.4)
kinds=('hat_top','hat_wide','hat_pointed')
colours=((navy,sun),(rose,milk),(moss,gold),(plum,sun),('784568',gold),('347775',milk),('c8862f',navy),('5d8f96',rose))
def hats(x,y,z,n,step,k=.75,start=0,along=0):
    for i in range(n):
        u=(i-(n-1)/2)*step
        asset(kinds[(i+start)%3],x+u*cos(along),y+u*sin(along),z,k=k,tints=colours[(i*3+start)%8])
for i,x in enumerate((-6.9,-5.0,-3.1,3.1,5.0,6.9)):
    asset('shelf',x,-1.25)
    for k in range(2):
        hats(x,-1.23,.7+k*.545,3,.5,.62,i+k)
asset('table_long',5.6,2.0)
hats(5.6,2.0,.92,5,.68,.85,1)
asset('table_long',-5.6,2.0)
hats(-5.6,2.0,.92,5,.68,.85,2)
asset('mirror',-7.6,4.9,0,-pi*.7,tints=[sun])
asset('mirror',7.6,4.9,0,pi*.7,tints=[sun])
asset('armchair',-5.6,5.4,0,pi,tints=[plum,sun])
asset('armchair',5.6,5.4,0,pi,tints=[mint,rose])
asset('rug_round',-5.8,4.7,.07,k=.7,tints=[mint,sun])
asset('rug_round',5.8,4.7,.07,k=.7,tints=[plum,milk])
asset('post_lamp',-1.9,.6,0,pi)
asset('post_lamp',1.9,.6)
# Workshop.
asset('vat_low',-7.0,-3.9,k=.85,tints=[plum])
asset('vat_low',-4.7,-4.9,k=.85,tints=['347775'])
asset('stove_kitchen',5.2,-5.65,size=(2.3,None,None))
asset('workbench',3.4,-2.35,0,pi,size=(2.7,.85,None))
hats(3.4,-2.35,.93,3,.75,.8,0)
stool(3.4,-3.12)
asset('workbench',-2.6,-5.6,size=(2.4,.85,None))
asset('sewing_kit',-2.6,-5.6,.93,tints=[rose])
stool(-2.6,-4.6)
asset('cloth_stack',1.6,-5.8,tints=[plum,milk])
asset('cloth_stack',2.6,-5.8,tints=[mint,navy])
for k in range(5):
    asset('cloth_roll',7.9,-2.4-k*.5,.07,tints=[(plum,mint,sun,navy,rose)[k]])
asset('table_small',6.2,-2.4,0,pi,size=(1.4,.8,None))
asset('sewing_kit',6.2,-2.4,.92,pi,tints=[mint])
for s in (-1,1):
    h.arm(s*1.3,-1.6,0,-.5)
    h.arm(s*8.0,-1.6,0,-.5)
h.walk(0,(0,4.5),(0,-4.2),'hall')
h.walk(0,(0,3.3),(-7.0,3.3),'left')
h.walk(0,(0,3.3),(7.0,3.3),'right')
h.walk(0,(0,-4.2),(6.6,-4.2),'workshop')
h.shot(0,.2,2.2,'shop')
h.shot(0,.6,-3.8,'workshop')
h.save('hatter','hatter')
