"""House 0026: stable with four stalls, a tack corner and a paddock. Metres, local +Y towards the lane, north-east."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from house_kit import *

rust,sun,pine,milk,hay='a8482f','e2a443','35583f','f4e6c8','d9b55d'
W,D=6.6,5.4
h=House(26,W,D,1,('b98d63','e6c78e'),(rust,sun),['d9b050','c99a3d','e3c067','b98a3a','cfa548'],(pine,'8c9a4c'),entry=1.55,orbit=25,focus=3.0,overhang=1.2)
h.wall('front',0,[(s*4.75,1.05,1.35,1.68) for s in (-1,1)],[s*x for s in (-1,1) for x in (3.55,6.3)],skip=1.55,shutters=False)
h.bays('back',0,4,1.06,1.5,1.3)
for q in ('left','right'):
    h.bays(q,0,3,1.06,1.5,1.3)
h.doorway('gate_leaf',(pine,sun))
h.roof()
kit.section='Roof'
# Hay loft over the gate: a big gable with a hatch, a hoist and a golden horseshoe.
zb=h.top
with place((0,D+.1,0)):
    pierced_wall(4.4,-.1,.24,zb-.1,zb+2.0,[(0,zb+.25,1.3,1.35)],h.paint[1])
    box(0,-.12,zb+.9,1.3,.05,1.3,ink)
    for s in (-1,1):
        box(s*2.16,.04,zb+.95,.2,.26,2.1,wood,.02)
        beam(s*.95,.05,zb+.1,s*2.05,.05,zb+1.75,.15,oak)
        asset('door',s*.68 if s>0 else -1.36,.16,zb+.25,size=(.68,None,1.35),tints=[pine,sun])
        box(s*2.14,-1.9,zb+1.0,.12,3.8,2.0,h.paint[1])
    box(0,.06,zb+.05,4.6,.3,.22,wood,.02)
    box(0,.06,zb+2.0,4.6,.3,.2,wood,.02)
    for k in range(5):
        bead((k-2)*.27,.0,zb+.42,.2,tint(hay,r.uniform(.85,1.1)),.8,6)
    box(0,.75,zb+2.0,.2,1.7,.2,wood,.02)
    rod((-.06,1.4,zb+1.8),(.06,1.4,zb+1.8),.17,honey,12)
    rod((0,1.4,zb+1.65),(0,1.4,zb+1.0),.02,'cea465',5)
    asset('hay_bale',0,1.4,zb+.6,k=.7)
with place((0,D-1.75,0),pi/2):
    kit.roof(2.35,2.55,zb+1.85,2.0,h.tiles,False)
with place((0,D+.72,0)):
    # Horseshoe on the gable, heels up.
    pts=[(.62*sin(a),zb+2.72-.62*cos(a)*1.05) for a in [(-2.35+k*4.7/16) for k in range(17)]]
    for (a,b),(c,d) in zip(pts,pts[1:]):
        beam(a,.05,b,c,.05,d,.2,gold)
    for k in range(1,16,2):
        rod((pts[k][0],.14,pts[k][1]),(pts[k][0],.18,pts[k][1]),.04,ink,6)
for s in (-1,1):
    # Horse heads at both ends of the ridge.
    x=s*(W+.55)
    z=h.top+h.rise
    q=lambda u,v:(x+s*u,0,z+v)
    beam(*q(-.1,-.1),*q(.28,.85),.3,rust)
    beam(*q(.2,.92),*q(.78,.6),.25,rust)
    beam(*q(.62,.7),*q(.86,.56),.2,tint(rust,.7))
    beam(*q(-.3,.05),*q(.1,1.0),.13,sun)
    for t in (-1,1):
        beam(x+s*.2,t*.09,z+1.0,x+s*.2,t*.11,z+1.28,.09,rust)
        bead(x+s*.42,t*.13,z+.84,.04,ink,1,6)
h.paving(6,'a89a86',back=9.6,side=3.3)

# ---- yard: a paddock behind, water and hay at the side
kit.section='Yard'
Y0,Y1=-D-9.4,-D-.9
def run(a,b):
    l=sqrt((b[0]-a[0])**2+(b[1]-a[1])**2)
    n=round(l/2)
    q=atan2(b[1]-a[1],b[0]-a[0])
    for k in range(n):
        t=(k+.5)/n
        asset('fence',a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,0,q,size=(l/n,None,None))
    asset('fence_post',*b)
run((-W,Y1),(-W,Y0))
run((-W,Y0),(W,Y0))
run((W,Y0),(W,Y1-2.4))
run((-W,Y1),(W-2.4,Y1))
asset('horse',-2.6,-D-5.2,.06,2.2,tints=['d8c3a0'])
asset('horse',2.4,-D-6.8,.06,-.7,tints=['5a3a2a'])
asset('trough',-4.8,-D-2.1,.05)
asset('haystack',4.6,-D-8.0,0,k=.8)
asset('tree_apple',-W-3,-D-6)
asset('trough',W+1.0,2.6,.05,pi/2)
asset('bucket',W+1.0,4.0,.07)
for k,(x,y,z) in enumerate(((0,0,0),(0,.75,0),(0,.36,.6))):
    asset('hay_bale',W+1.0,-2.6+y,.06+z)
asset('cart',W+2.6,-.6,.05,pi/2,tints=[rust])
asset('street_lamp',-W+.1,D+2.3,.05)
for s in (-1,1):
    asset('barrel_open',s*5.9,D+.75,.09)
asset('stump',3.9,D+1.1,.09)
asset('bench',-4.4,D+.9,.09,tints=[pine])
for x,y,a in ((-3.2,D+2.1,.4),(4.9,D+2.2,2.4),(8.6,3.8,4)):
    asset('hen',x,y,.09,a,tints=['efe3cc' if a>3 else 'c9773d'])

# ---- inside: stalls along the rear wall, an aisle, tack and feed in front
h.room(0,'a9845a',slabs=(-1.55,1.35,'a39b8c'))
for k in range(5):
    asset('stall',-6.0+k*3.0,-3.6,.0,tints=[sun])
coats=('8a5a3a','4d3428','c9a679')
for k in range(4):
    x=-4.5+k*3
    asset('manger',x,-4.8,size=(1.7,.7,None))
    for q in range(12):
        a=r.random()*pi
        u,v=x+r.uniform(-1.1,1.1),r.uniform(-3.9,-2.3)
        beam(u,v,.085,u+.3*cos(a),v+.3*sin(a),.09,.025,r.choice([hay,'e8cb78','c79f47']))
    if k<3:
        asset('horse',x+(k-1)*.1,-3.05,.07,pi,tints=[coats[k]])
asset('hay_bale',4.2,-3.6)
asset('hay_bale',4.6,-2.9,0,.4)
h.wall_y(2.3,1.9,5.2)
asset('tack_wall',2.42,3.6,0,-pi/2)
asset('saddle_stand',3.4,4.6,0,0,tints=[rust])
asset('saddle_stand',4.5,4.6,0,0,tints=[pine])
asset('chest',5.85,3.9,0,pi/2,tints=[rust])
asset('table_small',5.75,2.2,0,pi/2)
bouquet(5.75,2.6,.93,.14,9)
box(5.7,1.95,.945,.42,.32,.03,milk,0,(0,0,.2))
stool(4.75,2.2)
h.wall_y(-2.3,1.9,5.2)
asset('coat_rack',-2.42,3.2,0,pi/2,tints=[pine,rust])
for k in range(3):
    asset('sack',-3.1-k*.75,4.75,tints=[hay])
asset('barrel_open',-5.75,4.65,tints=[hay])
asset('hay_bale',-5.7,3.3,0,pi/2)
asset('hay_bale',-5.7,2.15,0,pi/2)
asset('hay_bale',-5.7,2.75,.6,pi/2)
asset('ladder',-3.4,2.3,.0,pi)
with place((2.18,3.5,0),pi/2):
    asset('yard_tools',0,0)
asset('bucket',1.75,4.6,.07)
asset('wheel',-1.9,4.5,.06,pi/2,tints=[rust,sun])
h.arm(2.3,1.95,0,-.45)
h.arm(-2.3,1.95,0,-.45)
with place((0,-2.1,0)):
    lantern(0,0,2.5)
    rod((0,0,3.0),(0,0,2.9),.02,ink)
h.walk(0,(0,4),(0,0),'gate')
h.walk(0,(-5.6,.2),(5.6,.2),'aisle')
h.walk(0,(3.4,.2),(3.4,3.2),'tack')
h.walk(0,(-4.4,.2),(-4.4,3.6),'feed')
h.shot(0,0,.3,'stalls')
h.shot(0,3.6,2.6,'tack')
h.shot(0,-6.0,-15.6,'paddock')
h.save('stable','stable')
