"""House 0012: puppet maker with a little theatre, a family above. Metres, local +Y towards the western lane."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from flats import *

wine,sun,teal,milk,plum,navy,skin='a8323a','e2a443','347775','f4e6c8','784568','2b3f63','e8b98a'
W,D=6.6,5.4
stripes=lambda x,y:(wine,'eed7ae')[int((x+20)//1.1)%2]
h=House(12,W,D,2,('d8a06a','f2dcae'),(wine,sun),stripes,(teal,'5d8f96'),entry=1.3,focus=5.0,overhang=1.6)
h.wall('front',0,[(s*5.2,.95,1.2,1.72) for s in (-1,1)],[s*x for s in (-1,1) for x in (4.2,6.3)],skip=1.3,shutters=False,planters=(0,1))
h.wall('front',1,[(s*x,.86,1.06,1.76) for s in (-1,1) for x in (3.3,5.3)],[s*x for s in (-1,1) for x in (2.2,4.3,6.3)],planters=(0,1,2,3))
h.bays('back',0,5,1.22,1.74,.95,shutters=False)
h.bays('back',1,5,1.08,1.74,.86)
for q in ('left','right'):
    h.bays(q,0,3,1.22,1.74,.95,shutters=False)
    h.bays(q,1,3,1.06,1.76,.86)
h.doorway('gate_leaf',(wine,sun))

def giant(x,y,z,k,coat,hat,lift):
    """Marionette of k metres a head, hung on ropes, feet at z."""
    p=lambda u,v:(x+u*k,y,z+v*k)
    rod(p(0,1.1),p(0,2.0),.42*k,coat,12,.3*k)
    for q in range(3):
        bead(x,y+.38*k,z+(1.3+q*.25)*k,.05*k,gold,1,6)
    bead(*p(0,2.45),.42*k,skin,1.05,12)
    loft([[(x+q*k*cos(a*pi/5),y+q*k*sin(a*pi/5),z+v*k) for a in range(10)] for v,q in ((2.62,.46),(2.72,.42),(3.35,.05))],hat)
    bead(*p(0,3.4),.12*k,milk,1,8)
    bead(x,y+.42*k,z+2.42*k,.09*k,wine,1,7)
    for s in (-1,1):
        bead(x+s*.16*k,y+.36*k,z+2.55*k,.05*k,ink,1.2,6)
        bead(x+s*.24*k,y+.33*k,z+2.36*k,.07*k,'d9705a',1,6)
        up=2.0 if s==lift else 1.35
        rod(p(s*.3,1.85),p(s*.72,(1.85+up)/2),.1*k,coat,7)
        rod(p(s*.72,(1.85+up)/2),p(s*.95,up+.2),.09*k,coat,7)
        bead(*p(s*1.0,up+.28),.13*k,skin,1,8)
        rod(p(s*.2,1.15),p(s*.22,.6),.11*k,hat,7)
        rod(p(s*.22,.6),p(s*.28,.12),.1*k,hat,7)
        box(x+s*.3*k,y+.12*k,z+.08*k,.2*k,.42*k,.16*k,'5c3020',.02)
        rod(p(s*1.0,up+.3),p(s*.6,4.2),.012,milk,4)
    rod(p(0,3.4),p(0,4.2),.012,milk,4)
    box(x,y,z+4.22*k,1.5*k,.09,.09,oak,.01)
    box(x,y,z+4.22*k,.09,.6*k,.09,oak,.01)
kit.section='Exterior0'
with h.side('front'):
    # Theatre portal: columns, drawn curtains and a painted pediment, a giant puppet at each side.
    for s in (-1,1):
        giant(s*3.55,.62,.75,.52,(teal,plum)[s>0],(sun,wine)[s>0],s)
        box(s*3.55,.55,.4,1.3,.75,.6,honey,.04)
        box(s*3.55,.94,.4,.36,.04,.36,wine,0,(0,pi/4,0))
kit.section='Exterior1'
with h.side('front'):
    box(0,.1,4.75,4.0,.14,2.2,navy,.02)
    for s in (-1,1):
        for k in range(5):
            rod((s*(1.05+k*.2),.3,3.72),(s*(1.35+k*.12),.3,5.6),.13,tint(wine,.82+.18*(k%2)),8,.09)
        rod((s*2.05,.3,3.6),(s*2.05,.3,5.75),.13,sun,10)
        bead(s*2.05,.3,5.85,.18,gold,1,8)
        bead(s*1.45,.42,4.4,.09,gold,1,7)
    for k in range(9):
        rod(((k-4)*.42,.36,5.72),((k-4)*.42,.36,5.3),.22,tint(wine,.85+.15*(k%2)),8,.1)
    box(0,.3,5.78,4.3,.36,.14,sun,.02)
    box(0,.4,3.56,4.4,.75,.14,honey,.03)
    # Two masks, the merry and the sad one.
    for s,c in ((-1,sun),(1,'9cc9bd')):
        loft([[(s*.48+t*cos(a*pi/8)*(1 if sin(a*pi/8)>0 else .82),.24+v,4.62+t*1.25*sin(a*pi/8)) for a in range(16)] for v,t in ((0,.42),(.12,.38),(.2,.2))][::-1],c)
        for q in (-1,1):
            box(s*.48+q*.15,.42,4.76,.13,.05,.07,ink,0,(0,q*s*.35,0))
        line([(s*.48+u*.06,.42,4.4+(-s)*(.02*u*u-.05)) for u in range(-3,4)],.028,ink,5)
    for s in (-1,1):
        lantern(s*2.55,.8,5.7)
        beam(s*2.5,.05,6.05,s*2.55,.85,6.05,.07,ink)
h.roof()
for x in (-4,4):
    h.dormer(x,1.0,[teal,'3f8783','2c6664'])
h.dormer(0,1.2,[teal,'3f8783','2c6664'],back=True)
h.chimney(-4.9,-1.5)
kit.section='Roof'
z=h.top+h.rise
for x,c in ((-6.2,sun),(0,wine),(6.2,sun)):
    rod((x,0,z),(x,0,z+1.5),.04,ink)
    poly_xz([(x,z+1.0),(x+.95,z+1.22),(x,z+1.45)],0,.04,c)
    bead(x,0,z+1.52,.09,gold)
h.paving(5,'b9a48c',back=5.4)

# ---- yard: an open air stage for summer evenings
kit.section='Yard'
asset('puppet_stage',2.6,-D-4.6,.05,tints=[plum,teal])
for x in (1.5,3.7):
    asset('bench',x,-D-2.4,.05,tints=[wine])
asset('lumber',-3.6,-D-1.4,.05)
asset('barrel_open',-1.2,-D-.9,.05)
asset('post_lamp',.2,-D-4.6,.05,pi)
asset('street_lamp',6.6,D+2.1,.05,pi)
asset('bench_back',-5.4,D+1.9,.09,pi,tints=[teal])
asset('tree_blossom',-W-2.6,-3.0)
asset('garden_flowers',W+1.1,1.5,0,pi/2,tints=[wine,sun])
asset('bush',W+.9,-3.6)

# ---- ground floor: hall with the stage, workshop behind
h.room(0,'b07c50')
h.stairs(0,gold)
h.wall_x(-4.0,-1.1,-1.9)
h.wall_x(.7,6.4,-1.9)
h.wall_y(-4.05,-1.8,1.95)
asset('puppet_stage',5.6,1.4,0,pi/2,tints=[wine,navy])
for x in (2.1,3.3):
    for y in (.45,2.35):
        asset('bench',x,y,0,pi/2,tints=[(wine,teal)[y>1]])
coats=((teal,sun),(plum,wine),(sun,navy),(wine,teal),(navy,sun))
with place((-3.95,.05,0),-pi/2):
    for k in range(5):
        asset('puppet',(k-2)*.7,.02,.72,tints=coats[k])
for k in range(3):
    asset('puppet',-3.4+k*.8,-1.8,.72,tints=coats[(k+2)%5])
asset('table_small',-2.7,3.0,0,0)
asset('toys',-2.7,3.0,.92)
asset('chair',-2.7,2.1,0,0,tints=[wine])
asset('shelf',-2.4,4.95,0,pi)
for k in range(2):
    asset('toys',-2.4,4.92,.7+k*.545,pi)
asset('post_lamp',1.35,4.2)
asset('stove_tiled',5.7,4.5,0,pi/2,tints=[wine],size=(None,.85,1.7))
asset('tool_wall',3.5,-2.02,0,pi)
asset('workbench',3.3,-2.65,0,pi,size=(2.7,.85,None))
asset('joiner_kit',2.8,-2.65,.93,pi)
asset('puppet',4.2,-2.75,.93,pi,k=.55,tints=[sun,wine])
stool(3.3,-3.55)
asset('wood_shavings',3.4,-3.8,.07)
asset('lathe',4.6,-4.65)
asset('paint_pots',-2.6,-4.8,.92)
asset('table',-2.6,-4.75,size=(1.9,.8,None))
asset('basket_full',.9,-4.75,.03,tints=[sun])
h.arm(-1.1,-1.9,0,.5)
h.arm(.7,-1.9,0,-.5)
h.arm(6.1,-1.9,0,-.5)
h.room(1,'a9764a')
flat_a(h,1,teal,plum,wine)
h.walk(0,(0,4),(0,-1.2),'hall')
h.walk(0,(-.2,-1),(-.2,-3.6),'store')
h.walk(0,(0,4.1),(-5.2,4.1),'to stairs')
h.walk(0,(-.2,-3.4),(-5.2,-3.6),'back landing')
h.shot(0,.3,1.4,'theatre')
h.shot(0,.9,-3.5,'workshop')
h.save('puppet-theatre','puppet_theatre')
