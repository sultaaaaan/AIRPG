"""House 0659: bakery below, nine flats on three floors. Metres, local +Y towards the north-eastern street."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from flats import *

crust,berry,milk,mint,sun,navy,plum='b8743a','b8435a','f4e6c8','6aa896','e2a443','2b4a6b','784568'
W,D=10.5,7.5
def icing(x,y):
    """Gingerbread with icing that runs from the ridge and along the eaves."""
    v=abs(y)
    if v<.2+.1*sin(x*2.1)+.06*sin(x*4.7+1) or v>.93:
        return r.choice(['f6ecd6','fff6e4'])
    return r.choice([berry,mint,sun]) if r.random()<.05 else r.choice(['a9683a','9b5c33','b57444','8f5530'])
h=House(659,W,D,3,('e6b98a','f3dfc0'),(berry,sun),icing,(berry,'d6788a'),focus=6.6,overhang=1.5)
h.wall('front',0,[(s*x,.95,1.3,1.72) for s in (-1,1) for x in (3.2,5.7,8.4)],[s*x for s in (-1,1) for x in (1.95,4.45,7.0,10.2)],skip=.79,shutters=False,planters=(0,2,3,5))
h.wall('front',1,[(s*x,.86,1.06,1.76) for s in (-1,1) for x in (4.0,6.2,8.6)],[s*x for s in (-1,1) for x in (2.9,5.1,7.4,10.2)],planters=(0,2,3,5))
h.wall('front',2,[(s*x,.86,1.06,1.7) for s in (-1,1) for x in (1.3,4.0,6.2,8.6)],[s*x for s in (-1,1) for x in (2.65,5.1,7.4,10.2)],planters=(0,1,2,3,4,5,6,7))
for j in range(3):
    h.bays('back',j,8,1.1,1.72,.9,shutters=j>0)
    for q in ('left','right'):
        h.bays(q,j,5,1.1,1.72,.9,shutters=j>0)
h.doorway('door',(berry,sun))
kit.section='Exterior1'
with h.side('front'):
    # A great pretzel with salt between two sheaves of wheat.
    zc=4.78
    box(0,.05,zc,5.2,.1,2.35,'5b3a2a',.02)
    for s in (-1,1):
        box(0,.13,zc+s*1.2,5.3,.16,.13,sun,.02)
        box(s*2.6,.13,zc,.14,.16,2.45,sun,.02)
        pts=[(0,.45,zc-.75),(s*.45,.45,zc-.72),(s*.95,.45,zc-.35),(s*1.15,.45,zc+.2),(s*.95,.45,zc+.7),(s*.55,.45,zc+.82),(s*.15,.45,zc+.5),(-s*.1,.5,zc+.0),(-s*.4,.55,zc-.45),(-s*.62,.55,zc-.68)]
        line(pts,.19,crust,10)
        for k,(x,y,z) in enumerate(pts[1:-1]):
            for q in (-.07,.08):
                bead(x+q,y+.17,z+q*.7,.04,'fff6e4',1,5)
        for k in range(7):
            u=s*(1.65+.12*k)
            rod((s*2.0,.25,zc-.95),(u,.25,zc+.45),.022,sun,5)
            for q in range(4):
                bead(u+s*.02*q,.27,zc+.42+q*.13,.075,('e2a443','d08f35')[q%2],1.3,6)
        rod((s*2.0-.22,.3,zc-.3),(s*2.0+.22,.3,zc-.3),.1,berry,8)
        lantern(s*3.05,.8,5.8)
        beam(s*3.0,.05,6.16,s*3.05,.85,6.16,.07,ink)
    # Icing under the eaves.
    for k in range(34):
        x=-W+.3+k*(2*W-.6)/33
        q=.16+.12*((k*5)%4)/3
        loft([ring(v,z,8,x,.42) for z,v in ((h.top-.12,.17),(h.top-.12-q,.13),(h.top-.12-q*1.8,.02))],'fff6e4')
h.roof()
for x in (-6.6,0,6.6):
    h.dormer(x,1.05,[berry,'c9566c','a33a50'])
for x in (-4.0,4.0):
    h.dormer(x,1.05,[berry,'c9566c','a33a50'],back=True)
h.chimney(8.4,-1.6)
h.chimney(-7.6,-1.6)
h.paving(5,'c0ab90',back=4.2)

kit.section='Yard'
for s in (-1,1):
    pot(s*1.95,D+.62,.09,.32)
    bouquet(s*1.95,D+.62,.62,.34,20)
asset('table',-5.0,D+1.0,.09,size=(2.2,.9,None))
asset('bread_basket',-5.5,D+1.0,1.0,tints=[berry])
asset('bread_basket',-4.5,D+1.0,1.0,tints=[mint])
asset('bench_back',5.4,D+.8,.09,tints=[berry])
asset('street_lamp',9.6,D+2.3,.05,pi)
asset('woodpile',-6.4,-D-.9,.05)
asset('woodpile',-3.6,-D-.9,.05)
asset('barrel_open',4.0,-D-.9,.05)
asset('cart',6.8,-D-2.6,.05,tints=[berry])
asset('sack',1.0,-D-.8,.05)
asset('sack',1.8,-D-.8,.05)
asset('tree_apple',-W-3.0,-2)
asset('garden_flowers',W+1.2,3.0,0,pi/2,tints=[berry,sun])
asset('garden_flowers',W+1.2,-.4,0,pi/2,tints=[mint,milk])
asset('bush',W+1.0,-4.2)

# ---- ground floor: shop and bakehouse in front, a family of five behind
h.room(0,'b98a5e',slabs=(1.0,7.3,'c9b8a0'))
h.stairs(0,sun)
h.wall_x(-6.4,-1.3,.95)
h.wall_x(1.3,4.6,.95)
h.wall_y(4.6,.95,2.9)
h.wall_y(4.6,5.4,7.3)
asset('bar',2.6,2.7,size=(2.6,None,None))
asset('cakes',2.6,2.7,1.12,tints=['e59aa8',milk])
asset('shelf_bread',2.2,1.3)
asset('shelf_bread',3.75,1.3)
asset('table',-3.4,2.9,size=(2.4,.95,None))
asset('bread_basket',-4.0,2.9,.92,tints=[berry])
asset('bread_basket',-3.0,2.9,.92,tints=[mint])
asset('shelf_bread',-2.2,1.3)
asset('shelf_bread',-4.6,1.3)
asset('table_round',-3.6,5.7,k=.85,tints=[berry])
asset('cakes',-3.6,5.7,.76,k=.55,tints=[milk,berry])
for s in (-1,1):
    asset('chair',-3.6+s*1.0,5.7,0,-s*pi/2,tints=[mint])
asset('post_lamp',1.5,5.9)
asset('bread_oven',8.6,1.95,tints=[berry])
asset('table_long',7.6,6.6)
asset('baking_kit',6.8,6.6,.92)
asset('baking_kit',8.3,6.6,.92)
asset('sack',9.9,4.2)
asset('sack',9.9,5.0)
asset('sack',9.9,5.8)
asset('barrel_open',5.3,1.6,tints=[milk])
asset('shelf_jars',6.35,1.3,size=(1.2,None,None))
h.arm(4.6,2.9,.45,0)
h.arm(4.6,5.4,-.45,0)
h.arm(-1.3,.95,0,.45)
h.arm(1.3,.95,0,-.42)
flat_d(h,0,-2.25,False,mint,berry,sun,five=True)
kit.section='Room0'
h.wall_y(-6.4,-7.3,-.95)
h.wall_y(1.92,-7.3,-.95)
# Flour store behind the bakehouse.
h.wall_x(1.92,5.4,-.95)
h.wall_x(6.8,10.3,-.95)
for k in range(5):
    asset('sack',2.6+k*.8,-6.8)
    asset('sack',3.0+k*.8,-6.05)
asset('crate',9.4,-6.4)
asset('crate',9.4,-5.1)
asset('barrel',9.6,-3.7)
asset('barrel',9.6,-2.8)
asset('shelf_jars',3.4,-1.35,0,pi)
asset('woodpile',2.4,-3.6,0,pi/2,size=(2.2,.7,None))
h.arm(6.8,-.95,0,-.45)
four_flats(h,1,[(berry,mint,sun),(navy,sun,mint),(plum,sun,berry),(mint,berry,navy)])
four_flats(h,2,[(sun,navy,berry),(plum,mint,sun),(navy,berry,mint),(berry,plum,sun)])
h.walk(0,(0,5.6),(0,0),'hall')
h.walk(0,(0,4.2),(-9.1,4.2),'to stairs')
h.walk(0,(0,4.2),(7.6,4.2),'bakehouse')
h.walk(0,(-7.3,-3.6),(-7.3,0),'back landing')
h.walk(0,(-7.3,0),(6.1,0),'corridor 0')
h.walk(0,(6.1,0),(6.1,-4.4),'store')
h.shot(0,.2,4.2,'shop')
h.shot(0,7.0,4.2,'bakehouse')
h.shot(1,-2.25,1.9,'flat')
h.save('bakery','bakery')
