"""House 0678: tenement with fifteen flats and a school in the hall. Metres, local +Y towards the northern street."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from tenement import *

moss,sun,milk,rust,navy,plum,teal='5d7a4a','e2a443','f4e6c8','b8562f','2b4a6b','784568','347775'
DOOR,SKY,DORMER=(moss,sun),'2a3358',[moss,'6d8c56','4c663c']
W,D=18.0,12.0
def feathers(x,y):
    """Rows of owl feathers in autumn colours, every feather has a light rim."""
    v=abs(y)*6
    i=int(v)
    u=(x/1.7+.5*(i%2))%1-.5
    if v%1>.62+.3*abs(u)*2:
        return 'f0dcae'
    return tint(('8a5434','b8743a','a4482c','c98a45','7a4630','b8562f')[i%6],r.uniform(.92,1.08))
h=House(678,W,D,2,('d9b98a','efe2c2'),DOOR,feathers,(moss,'8aa070'),entry=1.3,orbit=58,focus=5.4,overhang=1.3)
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
    # An owl on an open book under the moon.
    rod((2.0,.1,zc+.45),(2.0,.16,zc+.45),.42,'ffda76',20)
    rod((2.18,.13,zc+.55),(2.18,.19,zc+.55),.35,SKY,20)
    for x,z in ((-2.3,.7),(-1.6,.2),(-2.4,-.3),(1.4,-.2),(2.5,-.4),(1.2,.85)):
        for a in (0,pi/4):
            box(x,.13,zc+z,.13,.05,.13,'ffda76',0,(0,a,0))
    for s in (-1,1):
        box(s*.75,.3,zc-.85,1.5,.3,.14,milk,.02,(0,-s*.12,0))
        box(s*.75,.28,zc-.95,1.6,.34,.07,rust,.02,(0,-s*.12,0))
    loft([[(q*cos(a*pi/8),.36+.18*sin(a*pi/8),zc+v) for a in range(16)] for v,q in ((-.75,.35),(-.4,.62),(.1,.66),(.45,.55),(.8,.6),(.95,.4))],'9a6238')
    loft([[(q*cos(a*pi/8),.5+.08*sin(a*pi/8),zc+v) for a in range(16)] for v,q in ((-.65,.2),(-.3,.4),(.05,.4),(.25,.2))],'e8cf9a')
    for s in (-1,1):
        rod((s*.26,.5,zc+.55),(s*.26,.6,zc+.55),.25,milk,16)
        rod((s*.26,.6,zc+.55),(s*.26,.63,zc+.55),.17,sun,14)
        rod((s*.26,.62,zc+.55),(s*.26,.66,zc+.55),.09,ink,12)
        beam(s*.4,.4,zc+.8,s*.58,.4,zc+1.1,.16,'7a4630')
        beam(s*.6,.4,zc+.2,s*.55,.42,zc-.5,.2,'7a4630')
        beam(s*.18,.5,zc-.72,s*.18,.62,zc-.78,.12,sun)
    beam(0,.6,zc+.45,0,.66,zc+.25,.12,'e2a443')
h.roof()
for x in (-14,-7,0,7,14):
    h.dormer(x,1.15,DORMER)
for x in (-10.5,-3.5,3.5,10.5):
    h.dormer(x,1.15,DORMER,back=True)
for x in (-15.5,-5.5,5.5,15.5):
    h.chimney(x,-2.2)
h.paving(4,'b0a48e',back=6)

kit.section='Yard'
for s in (-1,1):
    pot(s*3.0,D+.65,.09,.34)
    bouquet(s*3.0,D+.65,.66,.36,22)
    asset('bench_back',s*6.4,D+.85,.09,tints=[moss])
    asset('street_lamp',s*12.0,D+2.3,.05,0 if s<0 else pi)
asset('tree_birch',-10,-D-4.6)
asset('tree_apple',6.8,-D-4.4)
asset('table_long',-2.0,-D-3.4,.05)
for s in (-1,1):
    asset('bench',-2.9,-D-3.4+s*.95,.05,tints=[rust])
    asset('bench',-1.1,-D-3.4+s*.95,.05,tints=[rust])
asset('rocking_horse',1.8,-D-3.6,.05,.4,tints=[rust,sun])
asset('puppet_stage',11.6,-D-4.4,.05,tints=[moss,sun])
for k in range(3):
    asset('woodpile',-13+k*2.7,-D-.9,.05)
    asset('barrel_open',8+k*1.0,-D-.9,.05)
for y in (6,2.6,-.8):
    asset('garden_flowers',W+1.3,y,0,pi/2,tints=[rust,sun])

LOOKS=[(moss,rust,sun),(navy,sun,rust),(teal,plum,sun),(rust,moss,milk),(plum,teal,sun),(sun,navy,moss)]
h.room(0,'a87850')
h.stairs(0,sun)
h.room(1,'a77a50')
tenement(h,LOOKS)
kit.section='Room0'
# School in the eastern half of the hall, a workshop corner in the west.
asset('blackboard',16.9,0.0,0,pi/2)
asset('globe',16.6,1.9)
asset('table',15.9,-2.6,0,pi/2)
asset('book_stack',15.9,-2.1,.92,tints=[rust,navy])
asset('book_open',15.9,-2.9,.92,pi/2,tints=[moss])
for k,x in enumerate((6.2,8.0,11.6)):
    for s in (-1,1):
        asset('school_desk',x,s*1.65,0,-pi/2,tints=[(teal,rust,sun)[k]])
        asset('school_desk',x,s*3.3,0,-pi/2,tints=[(teal,rust,sun)[k]])
asset('book_wall',3.6,3.5,0,pi)
asset('book_wall',3.0,-4.9)
asset('table_long',-5.8,-2.9)
asset('sewing_kit',-6.6,-2.9,.92,tints=[rust])
asset('paint_pots',-5.0,-2.9,.92)
for s in (-1,1):
    asset('stool',-5.8+s*.9,-1.75)
asset('spinning_wheel',-3.6,-3.4)
asset('sofa',-5.4,3.2,0,pi,tints=[moss,sun])
asset('rug',-5.4,1.9,.07,pi/2,tints=[moss,sun],k=.8)
asset('chest',-7.4,3.4,0,pi,tints=[rust])
asset('coat_rack',-5.8,8.6,0,-pi/2,tints=[moss,rust])
asset('carpet',0,8.4,.07,k=.8,tints=[moss,rust])
kit.section='Room1'
with place((0,0,3.2)):
    asset('carpet',4.0,0,.07,pi/2,tints=[moss,rust])
    asset('carpet',-7.0,0,.07,pi/2,tints=[rust,sun])
    for x in (-6.2,1.8,9.8):
        asset('book_wall',x-.9,2.9,0,pi)
        asset('book_wall',x+.9,2.9,0,pi)
        asset('book_wall',x-.9,3.35)
        asset('book_wall',x+.9,3.35)
    for k,x in enumerate((-6.2,1.8,9.8)):
        c=LOOKS[k]
        asset('rug_round',x,-2.9,.07,tints=[c[0],c[2]])
        asset('table_round',x,-2.9,tints=[c[1]],k=.9)
        asset('book_open',x,-2.9,.8,tints=[c[0]])
        for t in (-1,1):
            asset('armchair',x+t*1.4,-2.9,0,t*pi/2,tints=[c[0],c[2]])
    asset('globe',17.1,2.6)
    asset('sofa',17.4,0,0,pi/2,tints=[rust,sun])
    asset('clock',17.5,-2.6,0,pi/2)
h.walk(0,(0,10),(0,0),'entry')
h.shot(0,10.2,0,'school')
h.shot(0,-3.0,0,'hall')
h.shot(1,1.0,0,'library')
h.shot(1,-10.1,6.4,'flat')
h.save('owl-house','owl_house')
