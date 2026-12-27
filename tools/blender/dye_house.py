"""Dye house 0018. Metres, local +Y towards the eastern street."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import building_parts as kit
from building_parts import *

kit.begin(18)
W, D = 8.4, 6.45
ENTRY = 1.1
# Woad-green shutters under a plum roof, copper on every cap.
kit.blue, kit.sea = '5a6e3c', '8c9d4c'
copper, patina = 'c26f42', '6b9682'
plums = ['4a2b45','573150','40283f','63395a','4e2f50','5a3448']
coppers = ['b8683f','a75c3a','c47a4c','9c5838',patina]
bricks = ['94503a','ab6446','85452f','b5714e']
madder, woad, weld = 'b3303a', '2f5f96', 'e3b53a'
# Ten baths of the house, warm to cold.
rainbow = ['b3303a','cf5630','e08a33',weld,'a3ab45','55834a','2f8580',woad,'4b4a8c','8a4a86']
RISE = 3.87
WALL = 6.4

def hue(t):
    return rainbow[round(t*9)%10]

def height(y):
    return WALL+RISE*(1-abs(y)/D)

class Stained(list):
    """Palette that follows the tile order of roof() and spreads spilled dye over it."""
    def __init__(self, base, half, depth, rise, spots):
        super().__init__(base)
        self.base=base[0]
        def walk():
            count=round(sqrt(depth**2+rise**2)/.415)
            for s in (-1,1):
                for j in range(count):
                    num=round(half*2/.43)+j%2
                    for i in range(num):
                        yield s,(i+.5)*half*2/num-half,(j+.5)/count
        self.tiles=walk()
        self.spots=spots
    def __getitem__(self, k):
        tile=next(self.tiles,None)
        if tile:
            s,x,v=tile
            for side,u,q,rad,c in self.spots:
                # Round at the top, a trailing drip down the slope.
                fall=(v-q)*8.2
                if side==s and ((x-u)/rad)**2+(fall/(rad*(2.2 if fall>0 else .9)))**2<r.uniform(.45,1.25):
                    return tuple(.62*p+.38*q for p,q in zip(tint(c,1),tint(self.base,1)))
        return super().__getitem__(k)

def cloth(x,y,z,w,length,c,dip=None,fold=.045,n=8):
    """Hanging sheet whose dye fades towards the hem, coloured per vertex."""
    dip=dip or c
    phase=r.random()*6
    def ring(h):
        q=(z-h)/length
        front=[]
        for k in range(n+1):
            u=w*(k/n-.5)
            front.append((x+u,y+fold*(.35+q)*sin(k*2.3+phase),h))
        return [(a,b-.018,h) for a,b,h in front]+[(a,b+.018,h) for a,b,h in front[::-1]]
    a,b=tint(c,1),tint(dip,1)
    rows=6
    loft([ring(z-length*(1-k/rows)) for k in range(rows+1)],c,False,False)
    size=2*(n+1)
    colors=parts[kit.section][2]
    start=len(colors)-4*size*(rows+1)
    for k in range(rows+1):
        t=min(1,max(0,(1-k/rows-.3)/.55))
        for q in range(size):
            shade=1+.07*sin((q if q<=n else 2*n+1-q)*2.3+phase)
            colors[start+4*(k*size+q):start+4*(k*size+q)+3]=[min(1,(u+(v-u)*t)*shade) for u,v in zip(a,b)]

def disc(x,y,z,rad,c,n=14,t=.012):
    rod((x,y,z),(x,y,z+t),rad,c,n)

def roll(x,y,z,t,c,length=1.0):
    rod((x,y-length/2,z),(x,y+length/2,z),t,c,10)
    rod((x,y-length/2-.05,z),(x,y+length/2+.05,z),t*.33,wood,6)
    rod((x,y-.05,z),(x,y+.05,z),t+.01,cream,10)

def leaf(x,y,z,size,angle,c,rib=gold):
    pts=[(0,0),(.1,.1),(.24,.42),(.25,.66),(.14,.88),(0,1.05),(-.14,.88),(-.25,.66),(-.24,.42),(-.1,.1)]
    turn=lambda u,v:(x+size*(u*cos(angle)-v*sin(angle)),z+size*(u*sin(angle)+v*cos(angle)))
    poly_xz([turn(*p) for p in pts],y,.06,c)
    def vein(a,b,t):
        (u,v),(p,q)=turn(*a),turn(*b)
        rod((u,y+.04,v),(p,y+.04,q),t,rib,5)
    vein((0,-.12),(0,.95),.02*size+.008)
    for k in range(3):
        for s in [-1,1]:
            vein((0,.25+k*.2),(s*.17,.4+k*.2),.012*size+.004)

def emblem(x,y,z,t):
    """Woad leaves above a madder root."""
    for yy,a,c in [(0,1,wood),(.05,.94,copper),(.1,.82,'f3dfb2')]:
        rod((x,y+yy-.05,z),(x,y+yy+.05,z),a*t,c,28)
    for k in range(16):
        a=k*pi/8
        bead(x+.88*t*cos(a),y+.11,z+.88*t*sin(a),.045*t,gold,1,5)
    leaf(x,y+.19,z-.08*t,.72*t,0,woad)
    for s in [-1,1]:
        leaf(x-s*.02*t,y+.17,z-.1*t,.64*t,s*.95,'3f7a52')
    for path in [[(0,-.05),(.04,-.3),(-.05,-.5),(.02,-.74)],[(.02,-.2),(.2,-.36),(.26,-.56)],
                 [(0,-.22),(-.2,-.34),(-.31,-.52)],[(.02,-.42),(.13,-.56),(.12,-.7)]]:
        for k,(a,b) in enumerate(zip(path,path[1:])):
            rod((x+a[0]*t,y+.18,z+a[1]*t),(x+b[0]*t,y+.18,z+b[1]*t),(.062-.014*k)*t,madder,6,(.05-.014*k)*t)

def brickwork(x,y,w,d,z0,z1,step=.21):
    """Brick courses on all four sides around a dark core."""
    box(x,y,(z0+z1)/2,w-.05,d-.05,z1-z0,'7b4535')
    rows=round((z1-z0)/step)
    h=(z1-z0)/rows
    for j in range(rows):
        z=z0+(j+.5)*h
        for along,across,turned in [(w,d,False),(d,w,True)]:
            n=max(2,round(along/.44))
            for s in [-1,1]:
                for k in range(n):
                    u=((k+.5)/n-.5)*along
                    size=along/n-.02
                    c=tint(bricks[r.randrange(4)],r.uniform(.85,1.12))
                    if turned:
                        box(x+s*across/2,y+u,z,.06,size,h-.02,c)
                    else:
                        box(x+u,y+s*across/2,z,size,.06,h-.02,c)

def elevation(length,j,xs,posts,w=1.42,h=1.84,skip=0,doors=False,sill_z=None,shutters=True):
    z=3.2*j
    base=z+(sill_z or (.82 if j else .98))
    holes=[(x,base,w,h) for x in xs]
    paint='f0d3a4' if j else 'c98f78'
    if skip:
        for s in [-1,1]:
            mid=s*(length/2+skip)/2
            with place((mid,0,0)):
                pierced_wall(length/2-skip,-.15,.3,z,z+3.2,[(x-mid,q,u,v) for x,q,u,v in holes if x*s>0],paint)
    else:
        pierced_wall(length,-.15,.3,z,z+3.2,holes,paint)
    if not j:
        for row in range(3):
            n=round(length/.8)+row%2
            for i in range(n):
                x=length*((i+.5)/n-.5)
                if abs(x)>skip+.36 or not skip:
                    box(x,.05,.15+row*.275,length/n-.018,.23,.266,tint('b3a08f',r.uniform(.7,1.12)),.03)
        # A few bare bricks where the plaster has worn away.
        for k in range(round(length/2.1)):
            x=r.uniform(-length/2+.6,length/2-.6)
            if all(abs(x-u)>w/2+.75 for u in xs) and abs(x)>skip+1.6:
                for q in range(5):
                    box(x+r.uniform(-.2,.2),.01,1.2+q*.14,.3,.05,.12,r.choice(bricks))
    for x,q,u,v in holes:
        window(x,.05,q,u,v,False,shutters)
    for q,t,c in [(z+3.05,.24,wood),(z+(.12 if j else .9),.17,oak)]:
        if not (skip and q<2):
            box(0,.11,q,length+.1,.25,t,c,.02)
    for x in posts:
        box(x,.11,z+1.6,.21,.25,3.16,wood,.022)
        bead(x,.26,z+2.93,.06,copper)
        for s in [-1,1]:
            if skip+.4<abs(x+s*.6)<length/2:
                beam(x,.12,z+2.4,x+s*.56,.12,z+2.97,.12)

# Walls. The bay at x=4.2 of the rear wall carries the chimney, x=-4.2 the woodpile.
bays=[-8.28,-5.6,-2.8,0,2.8,5.6,8.28]
for j in range(2):
    kit.section='Exterior%d'%j
    with place((0,-D,0),pi):
        elevation(2*W,j,[-7,-1.4,1.4,7]+([4.2] if j else []),bays,1.42,1.95)
    for s in [-1,1]:
        with place((s*W,0,0),-s*pi/2):
            elevation(2*D,j,[-4.8,-1.6,1.6,4.8],[-6.3,-3.2,0,3.2,6.3],1.42,1.95)
kit.section='Exterior0'
with place((0,D,0)):
    elevation(2*W,0,[s*x for s in [-1,1] for x in (3.75,6.7)],[s*x for s in [-1,1] for x in (2.5,5.22,8.28)],1.42,1.75,ENTRY)
    box(0,-.15,2.85,2*ENTRY,.3,.7,'c98f78')
    for s in [-1,1]:
        box(s*(ENTRY+.12),.09,1.32,.24,.42,2.64,wood,.024)
        box(s*(ENTRY+.12),.14,.27,.36,.5,.54,stone,.035)
        for k in range(4):
            box(s*(ENTRY+.36+k*.24),.27,1.27,.228,.09,2.34,kit.blue,.012)
        for z in [.42,2.06]:
            box(s*(ENTRY+.72),.335,z,.96,.05,.13,copper)
        beam(s*(ENTRY+.34),.335,.55,s*(ENTRY+1.1),.335,1.94,.085,kit.sea)
        leaf(s*(ENTRY+.72),.4,.95,.62,0,cream,copper)
    box(0,.09,2.63,2*ENTRY+.7,.5,.28,wood,.026)
    for k in range(-4,5):
        box(k*.27,.35,2.63,.1,.035,.1,copper,0,(0,pi/4,0))
    box(0,.34,.075,2*ENTRY+.3,.86,.09,stone,.014)
    # Posts below the drying gallery.
    for s in [-1,1]:
        for x in (2.5,5.4,8.2):
            box(s*x,1.35,.17,.42,.42,.34,stone,.04)
            box(s*x,1.35,1.64,.2,.2,2.75,wood,.02)
            beam(s*x,1.35,2.35,s*x,.1,3.0,.12,oak)
            for t in [-1,1]:
                if x*s*1.0+t*.6>-8.4 and x*s+t*.6<8.4:
                    beam(s*x,1.35,2.35,s*x+t*.62,1.35,2.97,.12,oak)
        beam(s*2.5,1.4,2.66,s*2.5,1.85,2.66,.08,ink)
        lantern(s*2.5,1.82,2.1,1)
        pot(s*7.75,2.05,.08,.42)
        bouquet(s*7.75,2.05,.78,.44,20)
    # Barrows of plants waiting beneath the gallery.
    for s,c in [(-1,weld),(1,madder)]:
        for k in range(3):
            rod((s*(3.3+k*.6),.72,.09),(s*(3.3+k*.6),.72,.6),.22,honey if k%2 else 'a97f45',10,.27)
            for q in range(5):
                a=q*2*pi/5
                bead(s*(3.3+k*.6)+.13*cos(a),.72+.13*sin(a),.66,.12,[c,'6b7f42','d9a64a'][k],1,5)
# Chimney breast grows out of the rear wall.
kit.section='Exterior0'
brickwork(4.2,-D-.36,2.1,.72,0,3.2)
box(4.2,-D-.4,.2,2.4,.95,.4,stone,.04)
kit.section='Exterior1'
brickwork(4.2,-D-.36,1.7,.72,3.2,6.0)
box(4.2,-D-.36,3.25,2.2,.8,.16,'baa489',.03)

# Open gallery with ten long cloths.
with place((0,D,0)):
    elevation(2*W,1,[s*x for s in [-1,1] for x in (1.75,4.2,7)],[s*x for s in [-1,1] for x in (2.8,5.6,8.28)],1.2,1.6,0,False,.82,False)
    for k in range(6):
        box((k-2.5)*.22,.04,4.35,.21,.1,2.12,kit.blue,.012)
    for x in [-.73,.73]:
        box(x,.06,4.35,.16,.2,2.25,wood,.015)
    box(0,.06,5.48,1.7,.2,.16,wood,.015)
    for z in [3.7,5.0]:
        box(0,.11,z,1.2,.04,.09,copper)
    for k in range(5):
        box(0,.22+k*.29,3.22,2*W+.1,.28,.07,tint('a87750',r.uniform(.85,1.1)),.01)
    for y in [.55,1.35]:
        box(0,y,3.08,2*W+.2,.18,.2,wood,.02)
    for z,t in [(4.18,.11),(3.42,.08)]:
        box(0,1.38,z,2*W,.12,t,honey,.015)
        for s in [-1,1]:
            box(s*(W-.05),.75,z,.1,1.25,t,honey,.015)
    for k in range(57):
        x=(k-28)*.294
        box(x,1.38,3.8,.055,.055,.72,oak)
    for s in [-1,1]:
        for k in range(4):
            box(s*(W-.05),.25+k*.28,3.8,.055,.055,.72,oak)
        for x in (1.25,2.8,5.6,8.25):
            box(s*x,1.38,4.2,.16,.16,2.05,wood,.018)
            beam(s*x,1.4,4.55,s*x,1.74,4.92,.09,oak)
    box(0,1.38,5.2,2*W+.1,.18,.17,wood,.02)
    for s in [-1,1]:
        rod((s*1.05,1.74,4.95),(s*8.5,1.74,4.95),.055,honey,8)
        for k in range(5):
            i=5+k if s>0 else 4-k
            c=rainbow[i]
            x=s*(2.0+k*1.4)
            cloth(x,1.76,4.99,1.06,1.86-.16*((k*3+i)%3),c,tint(c,.72) if i%3==1 else 'f1ddb0',.05)
            box(x,1.75,4.98,1.08,.17,.07,tint(c,1.1),.02)
        # Shingled canopy just under the hems.
        for row in range(2):
            for k in range(18):
                box(s*(2.78+k*.325),1.6+row*.3,3.03-row*.13,.31,.36,.05,tint('b98350',r.uniform(.74,1.1)),0,(-.42,0,0))
        beam(s*2.65,1.4,2.98,s*2.65,2.0,2.76,.09)
        beam(s*8.42,1.4,2.98,s*8.42,2.0,2.76,.09)
    emblem(0,1.56,4.12,.88)

kit.section='Roof'
half,deep=W+.5,D+.6
climb=RISE*deep/D
spots=[(1,-6.6,.22,1.15,'8f3044'),(1,-2.5,.5,.8,'c77a35'),(1,2.0,.14,1.0,'35628e'),(1,7.0,.5,1.0,'3f7d6b'),
       (1,3.3,.68,.55,'a8923d'),(1,-7.6,.74,.5,'35628e'),(-1,-5.9,.3,1.1,'3f7d6b'),(-1,-1.2,.42,1.2,'c77a35'),(-1,7.0,.2,1.1,'8f3044'),(-1,1.8,.62,.7,'35628e')]
roof(half,deep,WALL-RISE*.6/D,climb,Stained(plums,half,deep,climb,spots))
# Lean-to over the gallery.
with place((0,D,0)):
    pitch=atan2(.63,1.6)
    box(0,1.15,5.31,2*W+.7,1.72,.12,wood,0,(-pitch,0,0))
    for row in range(4):
        n=42+row%2
        for k in range(n):
            x=((k+.5)/n-.5)*(2*W+.8)
            y=.55+row*.42
            c=r.choice(plums) if r.random()>.1 else r.choice(['8f3044','35628e','c77a35'])
            box(x,y,5.86-.394*y+.05,(2*W+.8)/n-.012,.5,.06,tint(c,r.uniform(.95,1.3)),0,(-pitch-.06,0,0))
    box(0,1.98,5.06,2*W+.85,.09,.14,copper,.02)
    for s in [-1,1]:
        beam(s*(W+.36),.3,5.74,s*(W+.36),1.98,5.08,.16,oak)
# Copper lucarnes.
for s in [-1,1]:
    with place((s*5.1,0,0)):
        with place((0,3.1,0),pi/2):
            roof(1.95,1.32,8.45,1.12,coppers,False)
        with place((0,4.7,0)):
            pierced_wall(2.0,-.1,.2,7.15,8.55,[(0,7.62,1.0,.92)],'f0d3a4')
            window(0,.03,7.62,1.0,.92,False,False)
            for t in [-1,1]:
                box(t*.96,.03,7.85,.16,.2,1.4,wood)
                box(t*.93,-.9,7.95,.13,1.8,1.2,'c98f78')
                beam(t*1.3,.38,8.42,0,.38,9.62,.14)
            box(0,.05,8.5,2.2,.24,.16,wood)
# One long steam louvre along the ridge.
with place((-1.9,0,0)):
    box(0,0,10.2,4.6,1.7,.7,wood,.02)
    box(0,0,10.95,4.0,1.1,.95,ink)
    for x in [-2.15,-.72,.72,2.15]:
        for y in [-.72,.72]:
            box(x,y,11.0,.15,.15,1.0,oak)
    for t in [-1,1]:
        for k in range(5):
            box(0,t*.68,10.66+k*.18,4.3,.2,.045,honey,0,(-t*.6,0,0))
            box(t*2.12,0,10.66+k*.18,.2,1.35,.045,honey,0,(0,t*.6,0))
    roof(2.6,1.2,11.48,.78,coppers,False)
    for s in [-1,1]:
        rod((s*2.5,0,12.2),(s*2.5,0,12.85),.05,copper,6,.015)
# Tall stack with a copper hood.
brickwork(4.2,-D-.36,1.25,.72,6.0,12.1)
for z,g in [(6.1,.3),(9.6,.14),(11.9,.2),(12.12,.32)]:
    box(4.2,-D-.36,z,1.25+g,.72+g,.16,'b98b70' if z<12 else 'baa489',.03)
for x in [-.5,.5]:
    for y in [-.27,.27]:
        rod((4.2+x,-D-.36+y,12.15),(4.2+x,-D-.36+y,12.75),.045,ink,6)
def cone(z,a,b,h,c):
    loft([[(4.2+u*a*q,-D-.36+v*b*q,z+t) for u,v in [(-1,-1),(1,-1),(1,1),(-1,1)]] for t,q in [(0,1),(.1,1),(h*.55,.55),(h,.12)]],c)
cone(12.7,.95,.68,.95,copper)
rod((4.2,-D-.36,13.5),(4.2,-D-.36,14.1),.04,copper,6)
bead(4.2,-D-.36,13.75,.11,gold)
leaf(4.2,-D-.36,14.0,.55,-.5,patina,copper)

def sill(j):
    for s in [-1,1]:
        box(s*(W-.14),0,.21,.28,2*D,.42,wood,.02)
        if not j:
            box(s*(W+ENTRY)/2,D-.14,.21,W-ENTRY,.28,.42,wood,.02)
    if j:
        box(0,D-.14,.21,2*W,.28,.42,wood,.02)
    box(0,-D+.14,.21,2*W,.28,.42,wood,.02)

def boards(x0,x1,j,c='9a6841'):
    n=round((2*D-.32)/.41)
    for k in range(n):
        y=-D+.16+(k+.5)*(2*D-.32)/n
        x=-W+2.2 if j and abs(y)<2.62 else x0
        while x<x1-.05:
            a=min(x1-x,r.uniform(1.6,4.2))
            box(x+a/2,y,.03,a-.01,(2*D-.32)/n-.008,.074,tint(c,r.uniform(.78,1.09)))
            x+=a

def bath(x,y,c,l=2.6,w=1.7):
    """Rectangular stone bath with liquor, a paddle and a cloth over the rim."""
    with place((x,y,0)):
        box(0,0,.3,w-.2,l-.2,.5,'6f6860')
        for row in range(2):
            for s in [-1,1]:
                n=4+row
                for k in range(n):
                    box(s*(w/2-.12),l*((k+.5)/n-.5),.25+row*.32,.24,l/n-.014,.31,tint('aca093',r.uniform(.74,1.08)),.03)
                n=2+row
                for k in range(n):
                    box((w-.48)*((k+.5)/n-.5),s*(l/2-.12),.25+row*.32,(w-.48)/n-.012,.24,.31,tint('aca093',r.uniform(.74,1.08)),.03)
        for s in [-1,1]:
            box(s*(w/2-.13),0,.78,.32,l+.08,.12,tint('cfc0aa',r.uniform(.93,1.05)),.03)
            box(0,s*(l/2-.13),.78,w-.58,.32,.12,tint('cfc0aa',r.uniform(.93,1.05)),.03)
            # Dye runs over the outer face.
            for k in range(4):
                h=r.uniform(.18,.5)
                box(s*(w/2+.012),(k-1.5)*.55+r.uniform(-.12,.12),.72-h/2,.02,r.uniform(.07,.16),h,c)
        box(0,0,.66,w-.5,l-.5,.05,c)
        for k in range(4):
            disc(r.uniform(-.28,.28),r.uniform(-.75,.75),.68+k*.002,r.uniform(.12,.3),tint(c,[1.35,.8,1.2,.7][k]),12)
        # Cloth rising out of the bath over the aisle side.
        t=r.uniform(-.5,.3)
        box(-w/2+.42,t,.72,.34,.72,.04,tint(c,1.25),.01,(0,-.32,0))
        box(-w/2+.1,t,.86,.42,.72,.04,tint(c,1.3),.01)
        box(-w/2-.09,t,.6,.05,.72,.5,tint(c,1.3),.01)
        rod((-.1,t+.95,.64),(.35,t+1.25,1.9),.04,honey,7)
        box(-.1,t+.95,.66,.26,.06,.2,honey)

def puddle(x,y,c,t=.4):
    for k in range(4):
        a=r.random()*2*pi
        disc(x+cos(a)*t*.6*(k>0),y+sin(a)*t*.6*(k>0),.069+k*.0015,t*(1 if k==0 else r.uniform(.3,.6)),tint(c,r.uniform(.9,1.2)),10,.006)

def jar(x,y,z,c,t=.115):
    rod((x,y,z),(x,y,z+.25),t,tint(c,r.uniform(.9,1.15)),8,t*.95)
    rod((x,y,z+.25),(x,y,z+.3),t*.8,cream,8)
    rod((x,y,z+.3),(x,y,z+.33),t*.86,tint(c,1.35),8)

def bowl(x,y,z,c,t=.2):
    rod((x,y,z),(x,y,z+.12),t*.6,oak,10,t)
    rod((x,y,z+.1),(x,y,z+.2),t*.86,c,10,t*.12)

def mortar(x,y,z,c,t=.17):
    rod((x,y,z),(x,y,z+.06),t*.75,stone,10)
    rod((x,y,z+.06),(x,y,z+.32),t*.6,'c9bba6',10,t)
    disc(x,y,z+.3,t*.8,c,10,.025)
    rod((x+.02,y,z+.3),(x+.17,y+.08,z+.58),.035,honey,6,.05)

def herb(x,y,z,c,length=.55):
    rod((x,y,z),(x,y,z-.2),.022,'8b7a46',5,.07)
    rod((x,y,z-.13),(x,y,z-.18),.055,cream,6)
    for k in range(6):
        a=k*pi/3
        bead(x+.09*cos(a),y+.09*sin(a),z-.32-.05*(k%3),.085,tint('7d8a4b' if k%2 else c,r.uniform(.85,1.15)),1.7,5)
    bead(x,y,z-length,.1,c,1.6,5)

def sack(x,y,c,t=.34):
    loft([[(x+t*f*cos(k*pi/5),y+t*f*sin(k*pi/5),z) for k in range(10)] for z,f in [(.07,.8),(.2,1.04),(.5,.98),(.62,.8),(.68,.9)]],'c9a876')
    rod((x,y,.62),(x,y,.8),t*.8,c,10,t*.2)

def basket(x,y,c,t=.36):
    for k in range(4):
        rod((x,y,.07+k*.12),(x,y,.185+k*.12),t*(.8+.06*k),'cea465' if k%2 else 'a97f45',12,t*(.85+.06*k))
    for k in range(7):
        a=k*2*pi/6
        q=0 if k==6 else t*.56
        bead(x+q*cos(a),y+q*sin(a),.6+.1*(k==6),t*.4,tint(c,r.uniform(.85,1.2)),1,6)

kit.section='Room0'
boards(-W+.16,1.5,0,'96694a')
box(1.56,0,.04,.12,2*D-.3,.09,'8b8377',.01)
for j in range(16):
    y=-D+.16+(j+.5)*(2*D-.32)/16
    for k in range(9):
        a=(W-.16-1.62)/9
        box(1.62+(k+.5)*a,y,.03,a-.014,(2*D-.32)/16-.014,.075,tint('a59b8e',r.uniform(.74,1.06)))
sill(0)
runner(0,2.9,.09,1.5,4.2,'7a3f63')
# Three great baths below the yard windows.
for y,c in [(4.65,madder),(1.6,weld),(-1.45,woad)]:
    bath(7.12,y,c)
    puddle(5.85,y+.5,c,.3)
    puddle(5.5,y-.7,tint(c,.85),.2)
# Rinsing channel and winch. The cloth dips between two drums.
with place((3.3,.3,0)):
    for s in [-1,1]:
        for k in range(8):
            box(s*.5,(k-3.5)*.84,.29,.18,.83,.5,tint('b3a797',r.uniform(.78,1.08)),.03)
        box(0,s*3.33,.29,1.18,.2,.5,tint('b3a797',.92),.03)
    box(0,0,.13,.9,6.5,.16,slate)
    box(0,0,.37,.84,6.5,.05,'6fa9b5')
    for k in range(9):
        box(r.uniform(-.15,.15),(k-4)*.72,.4,r.uniform(.3,.6),.05,.012,'b9dce0')
    for y in [-1.75,2.0]:
        for s in [-1,1]:
            box(s*.72,y,1.06,.16,.18,2.05,oak,.018)
            beam(s*.72,y-.5,.1,s*.72,y,.9,.1)
            beam(s*.72,y+.5,.1,s*.72,y,.9,.1)
        box(0,y,2.13,1.7,.16,.13,wood,.018)
        rod((-.95,y,1.72),(.95,y,1.72),.05,ink,8)
        rod((-.56,y,1.72),(.56,y,1.72),.2,honey,12)
        rod((-.42,y,1.72),(.42,y,1.72),.25,madder,14)
        # Crank wheel on the aisle side.
        for k in range(10):
            a,b=k*pi/5,(k+1)*pi/5
            rod((-.93,y+.42*cos(a),1.72+.42*sin(a)),(-.93,y+.42*cos(b),1.72+.42*sin(b)),.035,copper,5)
            if k%2==0:
                rod((-.93,y,1.72),(-.93,y+.42*cos(a),1.72+.42*sin(a)),.024,oak,5)
    path=[(-1.75,1.95),(-1.3,1.55),(-.8,1.02),(-.35,.6),(.12,.43),(.6,.6),(1.05,1.02),(1.55,1.55),(2.0,1.95)]
    for k,((a,b),(u,v)) in enumerate(zip(path,path[1:])):
        c=tuple(p+(q-p)*k/7 for p,q in zip(tint('f1ddb0',1),tint(madder,1)))
        beamlen=sqrt((u-a)**2+(v-b)**2)
        box(0,(a+u)/2,(b+v)/2,.8,beamlen+.04,.035,c,0,(atan2(v-b,u-a),0,0))
# Water arrives through a copper spout in the front wall.
box(3.3,5.2,.5,.5,.5,.95,'b3a797',.04)
rod((3.3,5.2,.95),(3.3,5.2,1.5),.07,copper,8)
line([(3.3,5.2,1.5),(3.3,4.8,1.55),(3.3,4.2,1.2),(3.3,3.72,.75)],.065,copper,8)
beam(3.3,5.2,1.35,3.3,5.75,1.7,.06,honey)
# Copper boiler on the hearth.
with place((4.2,-D+.3,0)):
    brickwork(0,.85,2.7,1.7,.05,.42)
    box(0,.85,.46,2.8,1.8,.09,'baa489',.03)
    for s in [-1,1]:
        brickwork(s*1.12,.3,.4,.6,.5,2.0)
    box(0,.3,2.08,2.75,.72,.2,wood,.03)
    loft([[(u*a,.28+v*b,z) for u,v in [(-1,-1),(1,-1),(1,1),(-1,1)]] for z,a,b in [(2.18,1.28,.32),(2.7,.75,.3),(3.05,.6,.28)]],'a86549')
    box(0,.68,2.08,2.5,.05,.12,copper)
    for k in range(9):
        a=k*2*pi/9
        rod((.5*cos(a),1.0+.5*sin(a),.55),(.1*cos(a),1.0+.1*sin(a),.68),.07,r.choice([oak,wood]),6)
    kit.section='Room0Glow'
    for k in range(9):
        a=k*2.4
        bead(.42*cos(a)*(k%3+1)/3,1.0+.42*sin(a)*(k%3+1)/3,.6,.12,['ff7a2a','ffb347','ff9a3a'][k%3],1.3,5)
    kit.section='Room0'
    for k in range(3):
        a=k*2*pi/3+.5
        rod((.66*cos(a),1+.66*sin(a),.5),(.56*cos(a),1+.56*sin(a),1.0),.05,ink,6)
    loft([[(q*cos(k*pi/9),1+q*sin(k*pi/9),z) for k in range(18)] for z,q in [(.78,.3),(.88,.55),(1.1,.68),(1.42,.7),(1.52,.62),(1.58,.72),(1.63,.72)]],copper)
    disc(0,1,1.625,.62,'5d3a78',18,.02)
    for k in range(3):
        disc(.2*cos(k*2.1),1+.2*sin(k*2.1),1.645,.16,'8a5aa8',10,.01)
    for s in [-1,1]:
        arc(s*.74,1,1.36,.1,.16,gold,.03,6)
    rod((.15,1.15,1.6),(.62,1.62,2.35),.04,honey,7)
# Firewood, mordant jars and a coal bucket by the hearth.
for row in range(4):
    for k in range(6-row):
        rod((6.55+(k+row*.5)*.25,-6.05,.19+row*.21),(6.55+(k+row*.5)*.25,-4.95,.19+row*.21),.115,tint(r.choice([oak,'9a6743','a97a50']),r.uniform(.85,1.1)),7)
for k,c in enumerate([cream,'d6cfc0',patina]):
    pot(7.75-.02*k,-3.55-.55*(k%2),.07,.32) if k<2 else pot(7.0,-3.65,.07,.3)
    disc(*[(7.75,-3.55),(7.73,-4.1),(7.0,-3.65)][k],.57,.2,c,10)
# Stepped rack: every jar stands clear for the eye, sorted red to violet.
with place((-4.2,-D+.3,0)):
    for t in range(4):
        y=.98-t*.27
        z=.42+t*.46
        box(0,y,z,2.75,.29,.07,honey,.012)
        box(0,y+.13,z-.23,2.7,.04,.42,oak)
        for k in range(10):
            jar((k-4.5)*.265,y,z+.035,hue(k/9))
    for s in [-1,1]:
        for t in range(4):
            box(s*1.4,.98-t*.27,(.45+t*.46)/2+.04,.09,.29,.45+t*.46,wood)
# Weighing table: scales, copper measures and mortars.
table(-3.55,-.1,2.9,1.35)
with place((-3.55,-.1,.92)):
    rod((-.85,.1,0),(-.85,.1,.05),.2,wood,12)
    rod((-.85,.1,.05),(-.85,.1,.82),.03,gold,8)
    bead(-.85,.1,.86,.055,gold)
    beam(-1.3,.1,.74,-.4,.1,.78,.045,gold)
    for s in [-1,1]:
        x=-.85+s*.45
        z=.3 if s<0 else .34
        for t in [-1,1]:
            rod((x,.1,.76),(x+t*.16,.1,z),.008,ink,4)
        rod((x,.1,z-.05),(x,.1,z),.1,gold,12,.2)
        rod((x,.1,z-.01),(x,.1,z+.09),.13,madder if s<0 else brass,8,.03 if s<0 else .1)
    for k in range(5):
        t=.065+.022*k
        rod((-.2+k*.23,.42,0),(-.2+k*.23,.42,.1+.05*k),t,copper,10)
        disc(-.2+k*.23,.42,.1+.05*k,t*.8,hue(k/5),10)
    for k,c in enumerate([madder,weld,woad]):
        mortar(-.05+k*.46,-.02,0,c)
        bowl(-1.1+k*.46,-.43,0,['8a4a86','55834a','cf5630'][k],.17)
    box(.62,-.42,.02,.62,.4,.035,cream,.005,(0,0,.1))
    for k in range(4):
        box(.5,-.53+k*.075,.042,.3,.018,.006,ink,0,(0,0,.1))
        box(.8,-.5+k*.085,.042,.1,.06,.006,hue(k/3))
stool(-3.9,-1.35)
stool(-2.7,1.15)
# Dried plants hang on a rack along the front wall over open sacks.
with place((-5.0,D-.75,0)):
    for x in [-2.8,0,2.6]:
        box(x,.1,1.2,.13,.13,2.36,oak,.015)
        beam(x,.1,1.95,x,-.28,2.3,.08)
    for y in [-.28,.1]:
        rod((-2.95,y,2.34),(2.75,y,2.34),.045,honey,7)
    kinds=['c9a83e','a8434a','d9843a','6d7f9a','b98a9a']
    for y in [-.28,.1]:
        for k in range(13):
            x=-2.6+k*.42
            if min(abs(x-q) for q in (-2.8,0,2.6))>.12:
                herb(x,y,2.32,kinds[(k//2+(y>0))%5],r.uniform(.5,.68))
    for k in range(6):
        x=-2.45+k*.92
        (sack if k%2 else basket)(x,.1,[weld,madder,'d9843a','6b7f42',woad,'8a4a86'][k])
# Wet goods wait in the front right corner.
box(5.0,D-.7,.42,1.3,.62,.09,honey,.02)
for s in [-1,1]:
    box(5.0+s*.5,D-.7,.21,.1,.5,.4,oak)
for k in range(3):
    box(5.0,D-.7,.53+k*.13,.98-.06*k,.5,.13,[woad,'2f8580',weld][k],.03)
basket(1.95,D-.75,madder,.4)
# Buckets on the walk between bench and hearth.
for x,y,c in [(-1.75,-5.75,woad),(-.95,-5.85,weld),(1.9,-5.6,'8a4a86')]:
    rod((x,y,.07),(x,y,.5),.22,oak,12,.28)
    rod((x,y,.36),(x,y,.42),.275,copper,12)
    disc(x,y,.495,.25,c,12)
    arc(x,y,.48,.27,.24,ink,.018,8)
for x,y,c in [(1.0,-3.4,'8a4a86'),(-1.2,-4.4,weld),(2.1,-4.6,madder),(1.9,4.4,woad)]:
    puddle(x,y,c,.24)
# Lamps on real supports.
def arm(x,y,z=2.62):
    lantern(x,y,z-.56)
beam(-.1,-D+.05,2.62,-.1,-D+.75,2.62,.08,ink)
arm(-.1,-D+.7)
box(5.75,-3.35,1.3,.13,.13,2.5,oak,.015)
box(5.75,-3.35,.1,.5,.5,.1,wood,.02)
beam(5.75,-3.35,2.5,5.35,-3.35,2.5,.07,ink)
arm(5.38,-3.35,2.5)
box(-1.75,-1.1,1.3,.13,.13,2.5,oak,.015)
box(-1.75,-1.1,.1,.42,.42,.1,wood,.02)
beam(-1.75,-1.1,2.5,-2.2,-1.1,2.5,.07,ink)
arm(-2.17,-1.1,2.5)
# Stairs follow the collision ramp.
sx=-W+1.33
for k in range(18):
    h=.09+k*3.2/18
    y=2.31-k*4.8/18
    box(sx,y,h,1.64,.279,.183,honey,.022)
    if k%2==0:
        rod((sx+.795,y,h),(sx+.795,y,h+.95),.052,oak)
        bead(sx+.795,y,h+.95,.073,copper)
beam(sx+.79,2.41,.966,sx+.79,-2.44,4.19,.12)

def tenter(x,y,c,d,wide=2.9,deep=1.35):
    """Cloth stretched flat on hooks, readable from above."""
    with place((x,y,0)):
        for s in [-1,1]:
            for t in [-1,1]:
                box(s*(wide/2-.05),t*(deep/2-.05),.45,.11,.11,.82,oak,.012)
            box(s*(wide/2-.05),0,.9,.12,deep+.1,.1,wood,.012)
            box(0,s*(deep/2-.05),.9,wide+.1,.12,.1,wood,.012)
            box(s*(wide/2-.05),0,.25,.07,deep-.2,.07,oak)
        for k in range(9):
            a=(wide-.36)/9
            box((k-4)*a,0,.915,a,deep-.32,.03,c if k%2 else d)
        # Resist-dyed rings.
        for k in range(3):
            for q,col in [(.33,cream),(.25,c),(.16,cream),(.08,d)]:
                disc((k-1)*.82,0,.932+(.33-q)*.03,q,col,14,.006)
        for k in range(14):
            for s in [-1,1]:
                rod(((k-6.5)*.19,s*(deep/2-.17),.93),((k-6.5)*.19,s*(deep/2-.04),.96),.011,brass,4)

def shelf(x,y,angle,i,wide=2.7):
    """Folded lengths in colour order, tall rolls on top."""
    with place((x,y,0),angle):
        for s in [-1,0,1]:
            box(s*wide/2,0,.92,.1,.66,1.75,oak,.015)
        box(0,-.31,.92,wide,.05,1.75,wood)
        for j in range(4):
            box(0,0,.14+j*.55,wide+.1,.68,.08,honey,.012)
            if j<3:
                for k in range(6):
                    u=(k-2.5)*(wide-.3)/6+(.05 if k>2 else -.05)
                    c=rainbow[(i+k+j*2)%10]
                    for q in range(3):
                        box(u,.02,.24+j*.55+q*.115,(wide-.5)/6,.54,.105,tint(c,1.15-.17*q),.02)
        for k in range(7):
            roll((k-3)*.36,0,1.96,.15,rainbow[(i+k)%10],.62)

kit.section='Room1'
with place((0,0,3.2)):
    boards(-W+.16,W-.16,1)
    sill(1)
    box(sx+.86,0,.94,.13,4.8,.11,honey,.02)
    for k in range(13):
        rod((sx+.86,-2.3+k*.383,.07),(sx+.86,-2.3+k*.383,.92),.045,oak)
    # Partition with a wide passage between drying loft and cloth store.
    for s in [-1,1]:
        with place((2.0,s*3.85,0),pi/2):
            partition(0,0,4.9,2.1)
    runner(-.6,0,.09,1.5,7.2,'3f5f7a')
    # Drying loft.
    tenter(-3.6,-.75,madder,'e6a06a')
    tenter(-3.6,-5.2,woad,'8fb6c4')
    # A-frames with draped lengths by the gallery door.
    for i,(x,y) in enumerate([(-3.6,-3.0),(-3.6,1.35)]):
        with place((x,y,0)):
            for s in [-1,1]:
                beam(s*1.35,-.42,.07,s*1.35,0,1.55,.09,oak)
                beam(s*1.35,.42,.07,s*1.35,0,1.55,.09,oak)
            rod((-1.5,0,1.57),(1.5,0,1.57),.05,honey,8)
            for k in range(3):
                c=rainbow[(3+i*4+k)%10]
                for s in [-1,1]:
                    box((k-1)*.86,s*.2,1.03,.76,.035,1.12,tint(c,1+.1*s),.008,(s*.29,0,0))
                    box((k-1)*.86,s*.338,.56,.765,.05,.07,cream,0,(s*.29,0,0))
                rod(((k-1)*.86-.38,0,1.58),((k-1)*.86+.38,0,1.58),.075,c,8)
    # Sample table with a colour wheel, swatches and the recipe book.
    table(-3.7,4.55,3.5,1.4)
    with place((-3.7,4.55,.92)):
        disc(-1.05,0,0,.6,wood,24,.03)
        for k in range(10):
            a0,a1=k*pi/5+.03,(k+1)*pi/5-.03
            mesh([(-1.05+q*cos(a),q*sin(a),.045) for q,a in [(.2,a0),(.55,a0),(.57,(a0+a1)/2),(.55,a1),(.2,a1)]],[(0,1,2,3,4)],rainbow[k],False)
        disc(-1.05,0,.03,.15,cream,12,.025)
        for k in range(10):
            for q in range(4):
                box(-.18+k*.158,.45-q*.2,.012,.14,.17,.022,tint(rainbow[k],.65+.28*q))
        for s in [-1,1]:
            box(.55+s*.19,-.46,.03,.37,.3,.05,cream,.01,(0,s*.1,0))
        for k in range(4):
            box(.36,-.55+k*.06,.066,.22,.014,.005,ink,0,(0,-.1,0))
            box(.74,-.55+k*.06,.066,.12,.04,.005,hue(k/3),0,(0,.1,0))
        jar(1.5,.35,0,woad)
        jar(1.52,.05,0,madder)
        jar(1.5,-.25,0,weld)
    stool(-4.3,3.4)
    stool(-2.9,3.45)
    # Hooks with swatch ribbons beside the rear passage.
    with place((1.86,-3.85,0),pi/2):
        box(0,.05,1.85,4.2,.08,.1,honey,.012)
        for k in range(10):
            cloth((k-4.5)*.42,.13,1.84,.34,1.25,rainbow[k],tint(rainbow[k],1.6),.02,4)
    with place((1.86,3.85,0),pi/2):
        box(0,.05,1.85,4.2,.08,.1,honey,.012)
        for k in range(6):
            x=(k-2.5)*.7
            for q in range(3):
                herb(x+(q-1)*.17,.14,1.85,['c9a83e','a8434a','6d7f9a'][(k+q)%3],.5)
    basket(.95,-5.6,weld,.4)
    basket(.9,5.6,madder,.4)
    basket(.1,5.7,woad,.36)
    # Cloth store.
    shelf(2.45,-3.95,-pi/2,0)
    shelf(2.45,3.95,-pi/2,5)
    shelf(5.1,-D+.7,0,3,3.0)
    for i,(x,y) in enumerate([(7.25,-3.0),(7.25,1.0),(7.25,4.6)]):
        # Bales on slatted pallets.
        for k in range(5):
            box(x,y+(k-2)*.4,.13,1.45,.3,.08,oak)
        for t in range(2 if i else 3):
            for s in [-1,1]:
                c=rainbow[(i*3+t*2+(s>0)*4)%10]
                box(x,y+s*.5,.37+t*.4,1.3-.08*t,.94,.39,c,.08)
                box(x-.3,y+s*.5,.37+t*.4,.06,.96,.41,cream)
                box(x+.3,y+s*.5,.37+t*.4,.06,.96,.41,cream)
        if i:
            for k in range(3):
                roll(x-.34+k*.34,y,1.12,.16,rainbow[(i*4+k*3)%10],1.2)
    # Upright rolls in a crate, like brushes in a cup.
    with place((4.95,3.95,0)):
        box(0,0,.12,1.3,1.6,.1,wood,.02)
        for s in [-1,1]:
            box(s*.62,0,.38,.08,1.6,.5,honey,.015)
            box(0,s*.77,.38,1.3,.08,.5,honey,.015)
        for a in range(3):
            for b in range(4):
                x,y,h=(a-1)*.38,(b-1.5)*.36,r.uniform(1.0,1.4)
                c=rainbow[(a*4+b)%10]
                rod((x,y,.17),(x+r.uniform(-.04,.04),y,h),.155,c,10)
                rod((x,y,h-.01),(x,y,h+.05),.055,wood,6)
    # Tally desk by the passage.
    table(5.0,-.6,1.7,.9)
    box(4.75,-.6,.945,.6,.42,.04,cream,.006,(0,0,.08))
    for k in range(5):
        box(4.7,-.74+k*.065,.968,.36,.014,.004,ink,0,(0,0,.08))
    jar(5.55,-.4,.92,ink,.08)
    roll(5.3,-.72,1.03,.1,madder,.5)
    stool(5.0,.55)
    # Standing lamps.
    for x,y,s in [(1.55,-1.25,-1),(2.45,1.25,1),(-1.45,5.75,-1)]:
        box(x,y,1.3,.12,.12,2.5,oak,.015)
        box(x,y,.1,.4,.4,.1,wood,.02)
        beam(x,y,2.5,x+s*.4,y,2.5,.07,ink)
        arm(x+s*.38,y,2.5)

kit.section='Yard'
def paving(x0,x1,y0,y1,c,a=.92,b=.49):
    rows=round((y1-y0)/b)
    b=(y1-y0)/rows
    for j in range(rows):
        x=x0-(j%2)*a/2
        while x<x1-.02:
            left,right=max(x,x0),min(x+a,x1)
            if right-left>.05:
                box((left+right)/2,y0+(j+.5)*b,.04,right-left-.012,b-.012,.1,tint(c,r.uniform(.72,1.1)))
            x+=a
paving(-9.2,9.2,D+.02,D+3.5,stone)
paving(W+.1,17.3,-6.4,D,'aa9683')
paving(-9.2,17.3,-9.4,-6.5,'a08d7c',1.1,.6)
def dyer_bed(x,y,kind):
    with place((x,y,0)):
        for s in [-1,1]:
            box(0,s*.85,.28,3.4,.1,.48,honey,.02)
            box(s*1.65,0,.28,.1,1.7,.48,honey,.02)
            for t in [-1,1]:
                box(s*1.65,t*.85,.34,.16,.16,.62,oak,.02)
        box(0,0,.27,3.2,1.6,.36,'5b3f33')
        for i in range(7):
            for j in range(3):
                u,v=(i-3)*.45+r.uniform(-.06,.06),(j-1)*.5+r.uniform(-.05,.05)
                if kind=='woad':
                    # Blue-green rosettes with yellow sprays.
                    for k in range(5):
                        a=k*2*pi/5+i
                        rod((u,v,.45),(u+.2*cos(a),v+.2*sin(a),.66),.06,tint('4f8078',r.uniform(.85,1.2)),5,.02)
                    if (i+j)%2:
                        rod((u,v,.45),(u,v,.95),.015,'7d9a4a',4)
                        bead(u,v,1.0,.1,'f0d24a',.8,5)
                elif kind=='madder':
                    # Low tangled stems with red berries.
                    for k in range(3):
                        a=k*2.1+i
                        bead(u+.13*cos(a),v+.13*sin(a),.58+.07*(k%2),.15,tint('3f6b3a',r.uniform(.85,1.2)),.8,5)
                    bead(u+.1,v+.08,.75,.05,'d23b3b',1,5)
                    bead(u-.1,v-.04,.76,.05,'b3303a',1,5)
                elif kind=='weld':
                    # Tall yellow-green spikes.
                    bead(u,v,.52,.14,'6f8a3c',.7,5)
                    h=r.uniform(.95,1.3)
                    rod((u,v,.5),(u+.03,v,h),.075,'c4c04a',6,.02)
                else:
                    # Safflower heads.
                    rod((u,v,.45),(u,v,.85),.02,'6b7f42',4)
                    bead(u,v,.62,.12,'6b8a45',1,5)
                    bead(u,v,.9,.1,'ee7f2c' if (i+j)%3 else 'd9482e',.9,6)
        # Name board with a painted leaf.
        box(1.35,.98,.55,.05,.05,.7,oak)
        box(1.35,1.0,.88,.42,.05,.3,cream,.01)
        leaf(1.35,1.05,.77,.2,0,{'woad':woad,'madder':madder,'weld':weld,'saffron':'ee7f2c'}[kind],wood)
for (x,y),kind in zip([(11.85,5.0),(15.45,5.0),(11.85,2.3),(15.45,2.3)],['woad','saffron','madder','weld']):
    dyer_bed(x,y,kind)
# Three rows of drying cloth, warm, green and blue.
for i,y in enumerate([-.3,-2.5,-4.7]):
    for x in [10.45,13.55,16.65]:
        box(x,y,1.4,.17,.17,2.75,oak,.018)
        for s in [-1,1]:
            beam(x,y+s*.5,.1,x,y,.95,.09)
        bead(x,y,2.85,.11,copper)
    rod((10.3,y,2.62),(16.8,y,2.62),.055,honey,8)
    for k in range(4):
        x=[11.25,12.75,14.35,15.85][k]
        c=[[madder,'cf5630','d9843a','8f3044'],['a3ab45',weld,'55834a','2f8580'],[woad,'4b4a8c','7fa8bd','8a4a86']][i][k]
        cloth(x,y,2.66,1.28,r.uniform(1.7,2.1),c,[None,'f1ddb0',tint(c,.6)][(k+i)%3],.06,9)
        box(x,y,2.66,1.3,.17,.06,tint(c,1.12),.015)
        if (k+i)%2:
            # Resist rings on both faces.
            for q,col in [(.36,cream),(.27,c),(.17,cream)]:
                rod((x,y-.1-(.36-q)*.05,1.75),(x,y+.1+(.36-q)*.05,1.75),q,col,16)
# Low fence with an open gate on the street side.
def fence(x0,y0,x1,y1):
    n=max(1,round(sqrt((x1-x0)**2+(y1-y0)**2)/1.5))
    for k in range(n+1):
        x,y=x0+(x1-x0)*k/n,y0+(y1-y0)*k/n
        box(x,y,.62,.16,.16,1.15,wood,.02)
        box(x,y,1.22,.22,.22,.07,copper,.015)
    for z in [.4,.88]:
        beam(x0,y0,z,x1,y1,z,.09,oak)
    m=max(1,round(sqrt((x1-x0)**2+(y1-y0)**2)/.3))
    for k in range(m):
        t=(k+.5)/m
        box(x0+(x1-x0)*t,y0+(y1-y0)*t,.62,.07,.07,.85,honey)
fence(10.1,D-.1,17.2,D-.1)
fence(17.2,D-.1,17.2,-6.3)
box(10.1,D-.1,1.35,.18,.18,2.6,wood,.02)
beam(10.1,D-.1,2.55,9.65,D-.1,2.55,.08,ink)
lantern(9.67,D-.1,1.98)
# Woodpile in the blind bay of the rear wall.
with place((-4.2,-D-.75,0)):
    for s in [-1,1]:
        box(s*1.35,-.35,.95,.13,.13,1.8,oak)
        box(s*1.35,.45,1.05,.13,.13,2.0,oak)
    for row in range(6):
        for k in range(10-row%2):
            x=-1.14+(k+.5*(row%2))*.253
            rod((x,-.36,.21+row*.215),(x,.45,.21+row*.215),.115,tint(r.choice([oak,'9a6743','a97a50']),r.uniform(.8,1.12)),7)
            rod((x,-.37,.21+row*.215),(x,-.355,.21+row*.215),.085,'d9b07a',7)
    for k in range(8):
        box((k-3.5)*.38,.05,2.0,.365,1.3,.06,tint('8a5a49',r.uniform(.8,1.1)),0,(.2,0,0))
# Stone rinsing tank, rain butt and buckets behind the house.
with place((0,-8.25,0)):
    for s in [-1,1]:
        box(s*1.1,0,.38,.24,1.3,.62,'b3a797',.04)
        box(0,s*.55,.38,2.0,.22,.62,'a69a8a',.04)
    box(0,0,.52,2.0,.95,.05,'6fa9b5')
    for k in range(3):
        cloth((k-1)*.55,.7,.74,.42,.5,rainbow[[0,3,7][k]],None,.02,4)
        box((k-1)*.55,.55,.73,.42,.34,.04,rainbow[[0,3,7][k]])
for x in [6.4,7.4]:
    rod((x,-7.05,.09),(x,-7.05,.95),.36,oak,14,.36)
    for z in [.25,.75]:
        rod((x,-7.05,z),(x,-7.05,z+.07),.385,copper,14)
    disc(x,-7.05,.95,.31,[woad,'6fa9b5'][x>7],14)
pot(-7.6,-7.15,.08,.5)
bouquet(-7.6,-7.15,.9,.5,20)
kit.export('dye-house.blend','dye_house.glb')
