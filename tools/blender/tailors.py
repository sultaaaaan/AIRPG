"""House 0660: tailors below, three families above. Metres, local +Y towards the western alley."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from flats import *

red,navy,sun,teal,milk,plum,moss,rose='912736','2b4a6b','e2a443','347775','f4e6c8','784568','8c9a4c','c4553f'
W,D=12.75,8.7
patches=['a8433e','3d6b86','d99b45','4f8a7f','e3cfa0','84557a','8a9a52','c56a4a']
def quilt(x,y):
    """Patchwork of the roof with light seams."""
    u,v=(x+40)/1.75,y*4.5+(0 if y>=0 else 40)
    if u%1<.13:
        return milk
    i,j=int(u),int(v)
    return patches[(i*3+j*5+i*j)%8]
h=House(660,W,D,2,('c9a27a','f0dfba'),(sun,red),quilt,(navy,'5d8f96'),entry=1.3,orbit=46,focus=5.4,overhang=1.1)
h.wall('front',0,[(s*x,.95,1.3,1.72) for s in (-1,1) for x in (3.9,6.4,8.9,11.4)],[s*x for s in (-1,1) for x in (2.65,5.15,7.65,10.15,12.45)],skip=1.3,shutters=False,planters=(0,3,4,7))
h.wall('front',1,[(s*x,.86,1.06,1.76) for s in (-1,1) for x in (5.2,7.6,10.0,11.7)],[s*x for s in (-1,1) for x in (4.2,6.4,8.8,12.45)],planters=(0,1,2,4,5,6))
h.bays('back',0,9,1.3,1.72,.95,shutters=False)
h.bays('back',1,9,1.06,1.74,.86)
for q in ('left','right'):
    h.bays(q,0,6,1.22,1.72,.95,shutters=False)
    h.bays(q,1,6,1.06,1.74,.86)
h.doorway('gate_leaf',(red,sun))
kit.section='Exterior1'
with h.side('front'):
    # Open shears, two spools and a thread that runs to a great needle.
    zc=4.72
    box(0,.05,zc,7.7,.1,2.5,navy,.02)
    for s in (-1,1):
        box(0,.13,zc+s*1.27,7.8,.16,.13,sun,.02)
        box(s*3.86,.13,zc,.14,.16,2.6,sun,.02)
        a=(-.55*s,.3,zc-.35)
        beam(-.1*s,.3,zc-.12,1.0*s,.3,zc+1.02,.24,'aeb9be')
        beam(-.05*s,.38,zc-.08,.95*s,.38,zc+.98,.07,'dfe6e6')
        beam(.05*s,.3,zc,-.45*s,.3,zc-.5,.17,red)
        hoop(-.62*s,.3,zc-.72,.27,.27,red,.075,16)
        x=s*2.85
        rod((x,.45,zc-.85),(x,.45,zc-.7),.5,honey,16)
        rod((x,.45,zc-.7),(x,.45,zc+.45),.38,(teal,rose)[s>0],16)
        for k in range(6):
            rod((x,.45,zc-.62+k*.18),(x,.45,zc-.56+k*.18),.4,tint((teal,rose)[s>0],1.2),16)
        rod((x,.45,zc+.45),(x,.45,zc+.6),.5,honey,16)
    rod((0,.24,zc),(0,.46,zc),.13,gold,12)
    rod((-1.9,.42,zc-1.05),(-1.5,.42,zc+1.05),.045,'dfe6e6',8,.012)
    arc(-1.92,.42,zc-1.12,.05,.1,'dfe6e6',.02,8)
    line([(-2.5,.5,zc-.1),(-2.3,.5,zc-.6),(-2.05,.5,zc-1.0),(-1.92,.5,zc-1.12)],.025,teal,5)
    line([(2.45,.5,zc+.1),(2.1,.5,zc-.5),(1.8,.5,zc-.2),(1.5,.5,zc-.75)],.025,rose,5)
    for x,z,c in ((1.75,zc+.75,sun),(-1.05,zc+.1,rose),(1.45,zc-.95,teal)):
        rod((x,.1,z),(x,.2,z),.2,c,14)
        for k in range(4):
            q=k*pi/2+.78
            bead(x+.07*cos(q),.21,z+.07*sin(q),.025,ink,1,5)
    for s in (-1,1):
        lantern(s*4.35,.8,5.72)
        beam(s*4.3,.05,6.08,s*4.35,.85,6.08,.07,ink)
h.roof()
for x in (-8.4,-2.8,2.8,8.4):
    h.dormer(x,1.1,[navy,'36597b','24405c'])
for x in (-6.0,0,6.0):
    h.dormer(x,1.1,[navy,'36597b','24405c'],back=True)
h.chimney(10.6,-1.8)
h.chimney(-9.6,-1.8)
h.paving(4,'b0a08c',back=5.4)

kit.section='Yard'
for s in (-1,1):
    pot(s*3.3,D+.62,.09,.32)
    bouquet(s*3.3,D+.62,.62,.34,20)
    asset('bench',s*7.6,D+.55,.09,tints=[red])
for k,c in enumerate((red,teal,sun,plum)):
    # Washed cloth dries behind the house.
    x=-8.2+k*2.7
    for s in (-1,1):
        box(x+s*1.1,-D-3.6,1.1,.1,.1,2.2,oak)
    rod((x-1.1,-D-3.6,2.15),(x+1.1,-D-3.6,2.15),.02,'cea465',5)
    box(x,-D-3.6,1.4,1.7,.04,1.5,c)
    box(x,-D-3.57,.9,1.7,.03,.12,milk)
    kit.solid_box(x,-D-3.6,0,2.4,.3,2.2)
asset('barrel_open',4.2,-D-1.0,.05)
asset('barrel_open',5.1,-D-1.0,.05)
asset('cart',7.4,-D-3.6,.05,tints=[red])
asset('crate',9.6,-D-1.2,.05,.1)
asset('woodpile',-6.5,-D-1.0,.05)
asset('post_lamp',3.4,-D-3.4,.05)
asset('tree_apple',-W-3.2,-3)
asset('bush',-W-.9,4)

# ---- ground floor: shop in front, cutting and sewing behind
h.room(0,'b28256')
h.stairs(0,gold)
h.wall_x(-9.0,-1.4,-.4)
h.wall_x(1.4,12.5,-.4)
asset('carpet',0,4.4,.07,tints=[red,navy])
gowns=((teal,gold),(red,milk),(plum,gold),(navy,sun),(moss,milk),(rose,gold),(sun,navy),('5d8f96',milk))
for k,(x,y) in enumerate(((-2.7,7.4),(-4.1,7.4),(2.7,7.4),(4.1,7.4),(-2.8,1.2),(2.8,1.2))):
    asset('mannequin',x,y,.07,tints=gowns[k])
for x,y in ((-6.0,3.1),(-6.0,4.9),(9.2,2.2),(9.2,3.8)):
    asset('garment_rail',x,y)
asset('table_long',5.8,4.4)
asset('cloth_stack',4.8,4.4,.92,k=.75,tints=[red,milk])
asset('cloth_stack',5.8,4.4,.92,k=.75,tints=[teal,sun])
asset('sewing_kit',6.8,4.4,.92,tints=[plum])
asset('chair',5.8,5.5,0,pi,tints=[navy])
asset('mirror',-8.4,7.4,0,-pi*.75)
asset('mirror',11.6,7.4,0,pi*.75)
asset('sofa',8.6,8.05,0,pi,tints=[navy,sun])
asset('clock',6.6,8.15,0,pi)
asset('shelf',-6.2,8.2,0,pi)
for k in range(2):
    for s in (-1,1):
        asset('cloth_stack',-6.2+s*.4,8.18,.7+k*.545,pi,k=.6,tints=[(red,teal,sun,plum)[k*2+(s>0)],milk])
asset('coat_rack',-4.8,-.28,0,0,tints=[red,teal])
for k in range(8):
    asset('cloth_roll',4.4+k*.55,.05,.07,tints=[(red,teal,sun,plum,navy,rose,moss,milk)[k]])
asset('hat_stand',11.6,.9)
asset('post_lamp',-2.2,4.2,0,pi)
asset('post_lamp',2.6,5.2)
for k,x in enumerate((-6.4,-3.4,3.4,6.4)):
    # Cutting tables with pieces of cloth.
    asset('table',x,-4.0,size=(2.4,1.1,None))
    asset('rug' if k%2 else 'cloth_stack',x-(.0 if k%2 else .6),-4.0,.925,pi/2 if k%2 else 0,size=(.9,1.6,None) if k%2 else None,k=1 if k%2 else .8,tints=[(red,teal,sun,plum)[k],milk])
    asset('sewing_kit',x+.35,-4.0,.94,k=.8,tints=[(teal,sun,rose,navy)[k]])
    asset('stool',x-.5,-2.95)
    asset('stool',x+.5,-5.05)
for k,x in enumerate((-7.0,-4.4,4.4,7.0)):
    asset('mannequin',x,-7.6,.07,tints=gowns[7-k])
asset('garment_rail',-2.2,-7.9)
asset('garment_rail',2.4,-7.9)
asset('yarn_shelf',10.8,-.95)
asset('yarn_shelf',-5.2,-.95)
asset('spinning_wheel',10.4,-3.2,0,.3)
asset('stool',10.4,-4.0)
asset('stove_tiled',11.9,-6.0,0,pi/2,tints=[navy],size=(None,.85,1.7))
asset('chest',9.6,-8.1,tints=[red])
asset('cloth_stack',11.2,-8.0,tints=[navy,milk])
h.arm(-1.4,-.4,0,-.5)
h.arm(1.4,-.4,0,-.5)
h.arm(-8.8,-.4,0,.5)
h.arm(8.6,-.4,0,-.5)
asset('post_lamp',.9,-5.6)

# ---- upper floor: corridor, three flats and a linen room
h.room(1,'a77a50')
flat_c(h,1,-3.35,True,teal,navy,sun)
flat_c(h,1,7.25,True,red,plum,sun)
flat_c(h,1,-3.35,False,plum,moss,rose)
with place((0,0,3.2)):
    h.wall_y(-8.65,.95,8.5)
    h.wall_y(-8.65,-8.5,-.95)
    h.wall_y(1.95,.95,8.5)
    h.wall_y(1.95,-8.5,-.95)
    h.wall_x(1.95,6.55,-.95)
    h.wall_x(7.95,12.5,-.95)
    for k,x in enumerate((3.4,5.4)):
        asset('shelf',x,-1.35,0,pi)
        for q in range(2):
            for s in (-1,1):
                asset('cloth_stack',x+s*.4,-1.33,.7+q*.545,pi,k=.6,tints=[patches[(k*4+q*2+(s>0))%8],milk])
    asset('garment_rail',4.4,-7.6)
    asset('garment_rail',4.4,-5.6)
    for k in range(9):
        asset('cloth_roll',12.2,-2.0-k*.55,.07,tints=[patches[k%8]])
    asset('table_long',8.0,-7.6)
    asset('cloth_stack',7.2,-7.6,.92,k=.8,tints=[teal,milk])
    asset('sewing_kit',8.6,-7.6,.92,tints=[red])
    asset('chest',10.0,-1.35,0,pi,tints=[navy])
    asset('mannequin',11.4,-7.9,.07,tints=gowns[1])
    asset('bench',12.1,0,0,pi/2,tints=[red])
    asset('coat_rack',-9.7,8.4,0,pi,tints=[navy,red])
    for x in (-6.5,4.6,10.4):
        h.arm(x,.95,0,-.42)
    h.arm(-8.65,.95,-.4,0)
    h.arm(7.95,-.95,0,-.45)
h.walk(0,(0,6.8),(0,-3.6),'hall')
h.walk(0,(0,6.2),(-10.6,6.1),'to stairs')
h.walk(0,(0,-2.1),(9.0,-2.1),'sewing')
h.walk(0,(0,-6.4),(-9.8,-6.4),'rear aisle')
h.walk(0,(0,-6.4),(9.8,-6.4),'rear aisle right')
h.walk(1,(-9.65,-3.6),(-9.65,3.8),'landing')
h.walk(1,(-9.6,0),(11.0,0),'corridor')
h.walk(1,(7.25,0),(7.25,-4.4),'linen')
h.shot(0,0,3.2,'shop')
h.shot(0,.2,-3.4,'sewing')
h.shot(1,-3.35,2.5,'flat')
h.shot(1,7.25,-3.6,'linen')
h.save('tailors','tailors')
