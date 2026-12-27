"""House 0022: ship carver, a prow with a sea dragon over the door, a family above. Metres, local +Y towards the quay in the north."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from house_kit import *

sea,foam,gilt,red,navy,milk,moss='2f7f86','9cc9bd','e2a443','b0402c','23415a','f4e6c8','8c9a4c'
W,D=6.6,5.4
h=House(22,W,D,2,('7fa9a5','e6dcc0'),(gilt,red),['3a4a66','465978','536a8a','2f3d56'],(red,'d9705a'),entry=1.0,focus=5.0,overhang=2.9)
# ---- outside
h.wall('front',0,[(s*x,.95,1.2,1.72) for s in (-1,1) for x in (3.2,5.2)],[s*x for s in (-1,1) for x in (2.2,4.2,6.3)],skip=1.0,shutters=False)
h.wall('front',1,[(s*x,.86,1.06,1.76) for s in (-1,1) for x in (3.3,5.3)],[s*x for s in (-1,1) for x in (2.2,4.3,6.3)],planters=(0,1,2,3))
h.bays('back',0,5,1.22,1.74,.95,shutters=False)
h.bays('back',1,5,1.08,1.74,.86)
for q in ('left','right'):
    h.bays(q,0,3,1.22,1.74,.95,shutters=False)
    h.bays(q,1,3,1.06,1.76,.86)
h.doorway('door',(red,gilt))

def dragon(k=1.0,c=sea,belly=milk,mane=gilt):
    """Sea dragon figurehead: neck rising towards +Y and a head that looks along +Y. Base at 0."""
    spine=[(0,0,.34),(.25,.35,.33),(.42,.8,.3),(.4,1.25,.26),(.3,1.65,.23),(.38,2.0,.22),(.6,2.2,.21)]
    rings=[]
    for i,(y,z,q) in enumerate(spine):
        a,b=spine[max(0,i-1)],spine[min(len(spine)-1,i+1)]
        dy,dz=b[0]-a[0],b[1]-a[1]
        n=sqrt(dy*dy+dz*dz)
        rings.append([(k*q*cos(t*pi/5),k*(y-q*sin(t*pi/5)*dz/n),k*(z+q*sin(t*pi/5)*dy/n)) for t in range(10)])
    loft(rings,c)
    for i,(y,z,q) in enumerate(spine[:-1]):
        # Fins along the back, scales of the belly in front.
        box(0,k*(y-q-.06),k*(z+.12),.07*k,.24*k,.3*k,mane,0,(.6,0,0))
        box(0,k*(y+q*.9),k*(z+.1),q*1.2*k,.1*k,.2*k,belly,.02)
    box(0,k*.82,k*2.3,.42*k,.5*k,.36*k,c,.05)
    box(0,k*1.2,k*2.33,.3*k,.5*k,.16*k,c,.04)
    box(0,k*1.12,k*2.13,.26*k,.44*k,.08*k,c,.03,(-.18,0,0))
    box(0,k*1.12,k*2.22,.2*k,.4*k,.05*k,red)
    for s in (-1,1):
        bead(s*.2*k,k*.98,k*2.42,.07*k,milk,1,7)
        bead(s*.235*k,k*1.0,k*2.42,.04*k,ink,1,6)
        beam(s*.15*k,k*.68,k*2.42,s*.3*k,k*.3,k*2.85,.09*k,mane)
        bead(s*.08*k,k*1.43,k*2.42,.045*k,mane,1,5)
        for q in range(3):
            box(s*.12*k,k*(1.05+q*.14),k*2.235,.035*k,.05*k,.07*k,milk)
        box(s*.27*k,k*.6,k*2.25,.05*k,.4*k,.32*k,mane,0,(.5,0,s*.4))

kit.section='Exterior1'
with h.side('front'):
    # A real ship's bow comes out of the wall over the door.
    z0=3.0
    hull=[]
    for y,w,low,top in ((-.05,1.75,.15,2.1),(.6,1.6,.2,2.15),(1.2,1.15,.38,2.25),(1.75,.55,.7,2.4),(2.1,.09,1.15,2.55)):
        hull.append([(-w,y,z0+top),(-w*.95,y,z0+(low+top*2)/3),(-w*.62,y,z0+(low*2+top)/3),(0,y,z0+low),(w*.62,y,z0+(low*2+top)/3),(w*.95,y,z0+(low+top*2)/3),(w,y,z0+top)])
    loft(hull,navy)
    for a,b in zip(hull,hull[1:]):
        for i,c,t in ((0,gilt,.13),(1,red,.1),(2,gilt,.07)):
            for q in (i,-1-i):
                beam(*a[q],*b[q],t,c)
        beam(*a[3],*b[3],.14,oak)
    for s in (-1,1):
        x=s*1.55
        rod((x-s*.02,.72,z0+1.62),(x+s*.1,.78,z0+1.62),.2,gilt,12)
        rod((x+s*.08,.77,z0+1.62),(x+s*.13,.79,z0+1.62),.11,ink,10)
        beam(s*.9,.1,2.72,s*.9,.75,z0+.42,.16,oak)
    with place((0,1.75,z0+2.05)):
        dragon(.78)
    for s in (-1,1):
        lantern(s*2.25,1.0,z0+1.9)
        beam(s*2.2,.05,z0+2.3,s*2.25,1.05,z0+2.3,.07,ink)
h.roof()
for x in (-4.2,4.2):
    h.dormer(x,1.0,[red,'c4553f','9c3626'])
h.dormer(0,1.2,[red,'c4553f','9c3626'],back=True)
h.chimney(-4.9,-1.5)
kit.section='Roof'
z=h.top+h.rise
rod((2.0,0,z),(2.0,0,z+1.0),.045,ink)
asset('ship_model',2.0,0,z+.9,k=1.5,tints=[red,milk])
h.paving(5,'a5a096',back=3.6)

# ---- yard and quay side
kit.section='Yard'
asset('log_pile',-3.4,-D-1.9,.05)
asset('lumber',3.4,-D-1.6,.05)
asset('stump',.2,-D-2.6,.05)
asset('barrel_open',0,-D-.9,.05)
asset('bench_back',4.2,D+.8,.09,tints=[sea])
asset('anchor',-4.2,D+.35,.09)
asset('barrel',-6.0,D+.75,.09)
asset('crate',-5.5,D+1.9,.09,.2)
asset('street_lamp',6.6,D+2.1,.05,pi)
for s in (-1,1):
    pot(s*2.1,D+.6,.09,.32)
    bouquet(s*2.1,D+.6,.62,.32,20)
# A finished swan waits for its ship.
with place((3.0,D+2.6,.09),-.5):
    for s in (-1,1):
        box(s*.35,0,.12,.12,1.1,.2,oak)
    loft([[(q*cos(t*pi/4),y,.62+q*sin(t*pi/4)*.8) for t in range(8)] for y,q in ((-.7,.05),(-.35,.32),(.1,.4),(.45,.22))],milk)
    for a,b,q in (((.35,.75),(.62,1.15),.13),((.62,1.15),(.5,1.55),.11),((.5,1.55),(.68,1.85),.1)):
        rod((0,*a),(0,*b),q,milk,8,q*.9)
    bead(0,.74,1.9,.14,milk,.9,8)
    beam(0,.84,1.9,0,1.08,1.84,.08,gilt)
    for s in (-1,1):
        box(s*.36,-.15,.75,.08,.8,.4,'dfe8e2',.03,(.25,0,0))
        box(s*.41,-.25,.8,.04,.55,.12,gilt,0,(.25,0,0))
kit.solid_box(3.0,D+2.6,.09,1.0,1.9,1.9,-.5)

# ---- ground floor: carving hall, paint corner, timber
h.room(0,'a98258')
h.stairs(0,gilt)
h.wall_x(-4.0,-1.2,-2.0)
h.wall_x(.8,6.4,-2.0)
# The next dragon stands on the carving block.
with place((3.2,1.1,0),-pi/2):
    box(0,0,.16,1.3,1.3,.3,oak,.03)
    with place((0,-.25,.3)):
        dragon(.72,honey,'e3c18a','d8ab6a')
kit.solid_box(3.2,1.1,0,1.3,1.3,2.4)
asset('wood_shavings',3.4,1.4,.07,k=1.2)
asset('stool',2.05,1.85)
asset('tool_wall',3.4,-1.88)
asset('workbench',3.4,-1.05,size=(2.7,.85,None))
asset('joiner_kit',3.1,-1.05,.93)
asset('table',4.2,4.2,size=(1.9,.9,None))
asset('ship_model',3.8,4.2,.92,.2,tints=['8f5735',milk])
asset('paint_pots',4.7,4.2,.92)
asset('chair',4.2,3.3,0,0,tints=[red])
asset('stove_tiled',6.0,2.5,0,pi/2,tints=[sea],size=(None,.8,1.7))
asset('shelf',-2.9,4.95,0,pi)
for k in range(2):
    asset('ship_model',-2.9+.35,4.92,.7+k*.545,pi,k=.5,tints=[(red,sea)[k],milk])
    asset('paint_pots',-2.9-.35,4.92,.7+k*.545,pi,k=.65)
asset('trestle',-2.9,.2,0,pi/2)
asset('trestle',-2.9,1.6,0,pi/2)
with place((-2.9,.9,.66)):
    # Carved name board on trestles.
    box(0,0,.05,.6,2.5,.1,sea,.02)
    for s in (-1,1):
        box(s*.26,0,.11,.05,2.5,.04,gilt)
        bead(0,s*1.05,.12,.13,gilt,.5,8)
    line([(.12*sin(k*.9),-.8+k*.1,.13) for k in range(17)],.03,gilt,5)
asset('post_lamp',1.5,2.8)
asset('lumber',4.4,-4.4,0,0,size=(3.4,1.1,.8))
asset('shelf_jars',-2.6,-4.95)
asset('barrel_open',-1.1,-4.75,tints=[sea])
asset('grindstone',2.0,-2.95)
asset('crate',5.7,-2.8)
asset('anchor',.9,-5.1)
h.arm(-1.2,-2.0,0,.5)
h.arm(.8,-2.0,0,-.5)
h.arm(6.0,-2.0,0,-.5)

# ---- upper floor: the family
h.room(1,'9c6d48')
with place((0,0,3.2)):
    h.wall_y(1.1,.9,5.2)
    h.wall_x(1.1,3.0,-1.2)
    h.wall_x(4.3,6.4,-1.2)
    h.wall_y(1.1,-5.2,-1.2)
    # Kitchen and table along the rear left.
    asset('stove_kitchen',-1.4,-4.7,size=(2.2,None,None))
    asset('cupboard',-3.5,-4.85,tints=[sea,foam])
    asset('table_round',-1.6,-1.9,tints=[red])
    asset('supper',-1.6,-1.9,.88,k=.75,tints=[sea])
    for a in (0,pi/2,pi,-pi/2):
        asset('chair',-1.6-1.15*sin(a),-1.9+1.15*cos(a),0,a+pi,tints=[(red,gilt)[a in (0,pi)]])
    asset('dresser',.75,-3.3,0,pi/2,tints=[navy,milk])
    # Living corner in front.
    asset('rug_round',-1.7,3.2,.07,tints=[navy,gilt])
    asset('sofa',-1.7,4.75,0,pi,tints=[sea,gilt])
    asset('armchair',.45,3.4,0,pi/2,tints=[red,gilt])
    asset('ship_model',-3.4,4.9,.85,0,tints=[red,milk])
    asset('chest',-3.4,4.85,0,pi,tints=[navy])
    # Parents.
    asset('bed_double',5.25,1.9,0,pi/2,tints=[sea,milk])
    asset('nightstand',6.0,.55,0,pi/2)
    asset('wardrobe',2.1,4.85,0,pi,tints=[navy,milk])
    asset('rug',3.0,2.0,.07,tints=[navy,gilt],size=(1.2,2.4,None))
    asset('shelf_books',4.4,4.95,0,pi)
    # Children.
    asset('bed_bunk',5.8,-3.9,tints=[gilt,milk])
    asset('rug_round',3.6,-3.2,.07,k=.85,tints=[red,milk])
    asset('toys',3.6,-3.3,.09,.4)
    asset('ship_model',2.2,-4.75,.85,.1,k=.8,tints=[sea,milk])
    asset('chest',2.2,-4.8,tints=[sea])
    h.arm(1.1,.9,-.45,0)
    h.arm(1.1,-1.2,-.45,0)
    h.arm(4.3,-1.2,0,-.45)
    asset('post_lamp',3.0,.3)
h.walk(0,(0,4),(0,-1.4),'hall')
h.walk(0,(-.2,-1),(-.2,-3.6),'store')
h.walk(0,(0,3.9),(-5.2,3.9),'to stairs')
h.walk(0,(-.2,-3.6),(-5.2,-3.9),'back landing')
h.walk(1,(-3.6,3.4),(-.2,.1),'living')
h.walk(1,(0,-.1),(2.2,-.1),'parents')
h.walk(1,(3.65,-.3),(3.65,-2.6),'children')
h.shot(0,.3,1.2,'carving')
h.shot(1,-.4,.2,'living')
h.shot(1,3.6,-2.4,'children')
h.save('carver','carver')
