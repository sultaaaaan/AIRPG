"""House 0010: carpet weavers, looms and sales below, knotting and finished carpets above. Metres, local +Y towards the western lane."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from house_kit import *

red,navy,sun,teal,plum,milk,orange='912736','23515a','e2a443','347775','784568','f4e6c8','c65a33'
W,D=10.5,7.5
h=House(10,W,D,2,('d9907a','f0d3a4'),(sun,navy),['6d3040','7e3a48','8f4650','5c2836'],(navy,teal),entry=1.3,orbit=38,focus=5.0,overhang=1.0)
# ---- outside
h.wall('front',0,[(s*x,.95,1.3,1.68) for s in (-1,1) for x in (3.6,6.2,8.8)],[s*x for s in (-1,1) for x in (2.35,4.9,7.5,10.2)],skip=1.3,shutters=False)
h.wall('front',1,[(s*x,.86,1.06,1.76) for s in (-1,1) for x in (4.45,9.0)],[s*x for s in (-1,1) for x in (3.45,10.2)],planters=(0,1,2,3))
h.bays('back',0,7,1.3,1.7,.95,shutters=False)
h.bays('back',1,7,1.06,1.74,.86)
for q in ('left','right'):
    h.bays(q,0,5,1.2,1.7,.95,shutters=False)
    h.bays(q,1,5,1.06,1.74,.86)
h.doorway('gate_leaf',(navy,sun))
kit.section='Exterior1'
with h.side('front'):
    # A giant carpet over the gate, hung from a gilded pole, is the sign of the house.
    rod((-3.3,.42,6.05),(3.3,.42,6.05),.12,honey,10)
    for s in (-1,1):
        bead(s*3.4,.42,6.05,.2,gold,1,9)
        beam(s*2.9,.05,6.05,s*2.9,.42,6.05,.12,ink)
    def lay(u,v,lift,du,dv,c,turned=False):
        box(u,.36+lift,4.45+v,du,.05,dv,c,0,(0,pi/4 if turned else 0,0))
    lay(0,0,0,6.0,3.1,red)
    for f,c,t in ((.14,sun,.12),(.46,navy,.34),(.76,sun,.08)):
        for s in (-1,1):
            lay(s*(3.0-f),0,.02,t,3.1-2*f+t,c)
            lay(0,s*(1.55-f),.02,6.0-2*f+t,t,c)
    for k in range(19):
        for s in (-1,1):
            lay((k-9)*.29,s*1.09,.04,.13,.13,milk if k%2 else orange,True)
    for k,c in enumerate((teal,sun,teal)):
        for q,(f,e) in enumerate(((1.0,milk),(.84,c),(.56,red),(.36,milk),(.2,navy))):
            lay((k-1)*1.6,0,.03+q*.015,f,f,e,True)
    for k in range(44):
        box((k-21.5)*.136,.36,2.83,.06,.04,.2,milk)
    for s,c in ((-1,(teal,sun)),(1,(plum,sun))):
        asset('carpet_hung',s*6.7,.16,2.95,size=(1.95,None,3.2),tints=c)
    for s in (-1,1):
        lantern(s*3.75,.75,5.75)
        beam(s*3.75,.05,6.15,s*3.75,.85,6.15,.07,ink)
h.roof()
for x in (-6.6,0,6.6):
    h.dormer(x,1.15,[navy,'2b5f68','1f4850'])
for x in (-4,4):
    h.dormer(x,1.15,[navy,'2b5f68','1f4850'],back=True)
h.chimney(8.6,-1.6)
h.chimney(-7.6,-1.8)
h.paving(3,'b79f8d',back=4.8)

# ---- yard: dyed wool and carpets drying behind
kit.section='Yard'
for s in (-1,1):
    pot(s*2.5,D+.6,.09,.34)
    bouquet(s*2.5,D+.6,.66,.36,22)
asset('bench',-6.4,D+.6,.09,tints=[navy])
asset('bench',6.4,D+.6,.09,tints=[navy])
for k,c in enumerate((red,navy,sun)):
    asset('vat',-6.8+k*2.6,-D-2.4,.05,tints=[c])
for k,(a,b) in enumerate(((teal,sun),(orange,milk),(plum,sun))):
    asset('carpet_rack',2.2+k*3.1,-D-2.2,.05,tints=[a,b])
asset('barrel_open',-8.9,-D-1.0,.05)
asset('barrel_open',-8.9,-D-2.0,.05)
asset('post_lamp',.6,-D-3.8,.05)
asset('tree_apple',W+3,-3)
for y in (-5.8,1.0,4.4):
    asset('bush',W+.9,y)

# ---- ground floor: carpets for sale in front, four looms behind
h.room(0,'a9764a')
h.stairs(0,gold)
h.wall_x(-7.0,-1.4,0)
h.wall_x(1.4,10.3,0)
pairs=((red,navy),(teal,sun),(orange,navy),(plum,sun),(navy,orange),('637441',milk),(red,sun),(teal,milk))
for k,x in enumerate((-6.1,-4.4,-2.7,2.5,4.2,5.9,7.6,9.3)):
    asset('carpet_hung',x,.12,.05,k=.54,tints=pairs[k])
asset('carpet',0,4.4,.07,tints=[red,navy])
asset('carpet_rack',-4.6,2.3,tints=[teal,sun])
asset('carpet_rack',-4.6,4.5,tints=[plum,milk])
asset('table_long',5.6,3.9)
asset('cloth_stack',4.6,3.9,.92,k=.8,tints=[red,sun])
asset('cloth_stack',6.7,3.9,.92,k=.8,tints=[teal,milk])
asset('chair',5.6,5.1,0,pi,tints=[navy])
for k in range(7):
    asset('cloth_roll',9.95,1.2+k*.5,.07,tints=[(red,sun,teal,plum,navy,orange,milk)[k]])
asset('sofa',8.4,6.8,0,pi,tints=[navy,sun])
asset('chest',3.0,6.85,0,pi,tints=[red])
asset('clock',5.2,6.95,0,pi)
asset('shelf',-4.4,7.0,0,pi)
for k in range(2):
    for s in (-1,1):
        asset('cloth_stack',-4.4+s*.4,6.98,.7+k*.545,pi,k=.6,tints=[(red,teal,sun,plum)[k*2+(s>0)],milk])
asset('post_lamp',1.75,2.2)
asset('post_lamp',-2.2,6.7,0,pi)
for k,x in enumerate((-6.0,-2.75,2.75,6.0)):
    asset('loom',x,-6.0,tints=pairs[k])
    stool(x+.1,-4.6)
    asset('basket_full',x-1.0,-4.75,.03,k=.72,tints=[pairs[k][1]])
for x in (-4.6,3.4,6.8):
    asset('yarn_shelf',x,-.55)
asset('warping_mill',9.1,-2.6,tints=[orange])
asset('spinning_wheel',-2.3,-2.5,0,.3)
stool(-1.75,-1.85)
asset('spinning_wheel',3.6,-2.3,0,2.9,tints=[sun])
for k in range(3):
    asset('basket_full',9.8,-4.6-k*.8,tints=[(red,teal,sun)[k]])
h.arm(-1.4,0,0,-.5)
h.arm(1.4,0,0,-.5)
h.arm(8.9,0,0,-.5)
h.arm(-7.0,0,0,-.5)

# ---- upper floor: knotting frames behind, trimming and the master's corner in front
h.room(1,'b8895a')
with place((0,0,3.2)):
    h.wall_x(-5.8,-1.4,0)
    h.wall_x(1.4,10.3,0)
    h.wall_y(5.0,1.6,7.3)
    for k,x in enumerate((-5.4,-1.9,1.9,5.4)):
        asset('carpet_frame',x,-6.3,tints=pairs[k+3])
        asset('bench',x,-5.35,size=(1.9,None,None))
        asset('basket_full',x+1.6,-5.4,.03,k=.65,tints=[pairs[k][0]])
    asset('yarn_shelf',-3.6,-.55)
    asset('yarn_shelf',3.6,-.55)
    asset('yarn_shelf',7.4,-.55)
    for k in range(6):
        asset('cloth_roll',9.95,-1.3-k*.5,.07,tints=[(sun,navy,red,teal,orange,plum)[k]])
    asset('carpet_rack',8.3,-3.3,0,pi/2,tints=[red,navy])
    # Trimming table with a carpet spread over it.
    asset('table_long',0,3.3)
    asset('rug',0,3.3,.925,pi/2,size=(1.0,2.7,None),tints=[teal,orange])
    asset('stool',-1.0,4.35)
    asset('stool',1.0,4.35)
    asset('carpet',-4.4,4.4,.07,tints=[plum,sun])
    asset('cloth_stack',-6.6,6.7,0,tints=[red,navy])
    asset('cloth_stack',-5.6,6.7,0,tints=[teal,sun])
    asset('cloth_stack',-6.1,6.7,.56,tints=[orange,milk])
    asset('shelf_jars',-2.6,7.0,0,pi)
    for k,x in enumerate((-4.8,-3.1,2.5,4.2)):
        asset('carpet_hung',x,.12,.05,k=.54,tints=pairs[7-k])
    # Master.
    asset('rug',7.6,3.9,.07,pi/2,tints=[red,navy],size=(1.8,3.0,None))
    asset('table',7.6,4.0,size=(1.9,.9,None))
    bouquet(8.2,4.0,.95,.14,9)
    box(7.3,4.0,.94,.7,.5,.03,milk,0,(0,0,.1))
    asset('chair',7.6,5.0,0,pi,tints=[red])
    asset('shelf_books',6.4,6.95,0,pi)
    asset('sofa',9.8,2.6,0,pi/2,tints=[teal,sun])
    asset('chest',8.6,6.85,0,pi,tints=[navy])
    asset('stove_tiled',9.6,5.6,0,pi/2,tints=[navy],size=(None,.85,1.7))
    asset('carpet_hung',6.7,.12,.05,k=.54,tints=(orange,navy))
    h.arm(5.0,1.6,.45,0)
    h.arm(-1.4,0,0,-.5)
    h.arm(1.4,0,0,-.5)
    asset('post_lamp',-2.4,5.4)
h.walk(0,(0,5),(0,-3.2),'hall')
h.walk(0,(0,-3.5),(6.8,-3.5),'looms')
h.walk(0,(0,5.8),(-7.4,5.7),'to stairs')
h.walk(0,(0,-3.6),(-7.6,-3.6),'back landing')
h.walk(1,(-7.3,3.4),(-2.2,1.6),'trimming')
h.walk(1,(-7.4,-3.6),(6.4,-3.6),'frames')
h.walk(1,(1.6,1.0),(7.6,1.0),'master')
h.shot(0,0,2.2,'sales')
h.shot(0,1.0,-3.4,'looms')
h.shot(1,1.0,-3.4,'frames')
h.shot(1,6.4,2.4,'master')
h.save('carpet-house','carpet_house')
