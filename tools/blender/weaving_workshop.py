"""Weaving and dye workshop 0001. Metres, local +Y towards the northern street."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import building_parts as kit
from building_parts import *
from prop_shapes import skein, roll

kit.begin(1)
W, D = 15.0, 10.2
# Saffron shutters under an indigo roof. Terracotta marks the gables.
kit.blue, kit.sea = 'b0622b', 'd9923f'
saffron, indigo, plum, moss = 'd98f2f', '2b4a70', '6b4672', '6f7d44'
night = ['2f4059','394f6c','445f7c','2a3850','506d86','3a4a66']
dye = [red,'c65a33',saffron,moss,sea,indigo,plum]
rope = 'cea465'
def loom(x,y,i):
    asset('loom',x,y,tints=[dye[i%7],dye[(i*3+2)%7]])
    stool(x+.1,y+1.42)
    asset('basket_full',x-.95,y+1.33,.03,k=.72,tints=[dye[(i+2)%7]])
def vat(x,y,c,stone_base=True):
    asset('vat' if stone_base else 'vat_low',x,y,tints=[c])
def reel(x,y,c):
    asset('warping_mill',x,y,tints=[c])
def yarn_shelf(x,y,i):
    asset('yarn_shelf',x,y)
RISE = 4.66
EAVE = 6.14

def slope(y):
    return 10.8-4.4*abs(y)/D

def drop(x,y,z,t,c):
    loft([[(x+t*f*cos(k*pi/5),y+.035*f*0+v,z+t*f*sin(k*pi/5)) for k in range(10)] for v,f in [(0,1),(.05,1),(.08,.6)]][::-1],c)
    poly_xz([(x-t*.8,z+t*.55),(x+t*.8,z+t*.55),(x,z+t*2.1)],y+.03,.07,c)

def elevation(length,j,xs,posts,w=1.46,h=1.88,shutters=True,skip=0):
    z=3.2*j
    base=z+(.8 if j else .98)
    holes=[(x,base,w,h) for x in xs]
    if skip:
        for s in [-1,1]:
            a=length/2-skip
            mid=s*(length/2+skip)/2
            with place((mid,0,0)):
                pierced_wall(a,-.15,.3,z,z+3.2,[(x-mid,q,u,v) for x,q,u,v in holes if x*s>0],'dca26f')
    else:
        pierced_wall(length,-.15,.3,z,z+3.2,holes,'f1d09c' if j else 'dca26f')
    if not j:
        for row in range(3):
            n=round(length/.92)+row%2
            for i in range(n):
                x=length*((i+.5)/n-.5)
                if abs(x)>skip+.4 or not skip:
                    box(x,.05,.15+row*.275,length/n-.018,.23,.266,tint(stone,r.uniform(.7,1.14)),.03)
    for x,q,u,v in holes:
        window(x,.05,q,u,v,False,shutters)
    for q,t,c in [(z+3.05,.24,wood),(z+(.12 if j else .9),.17,oak)]:
        if skip and q<2:
            continue
        box(0,.11,q,length+.1,.25,t,c,.02)
    for x in posts:
        box(x,.11,z+1.6,.21,.25,3.16,wood,.022)
        bead(x,.26,z+2.93,.06,brass)
        for s in [-1,1]:
            if abs(x+s*.6)<length/2 and abs(x+s*.6)>skip:
                beam(x,.12,z+2.36,x+s*.62,.12,z+2.97,.13)

def spread(length,n):
    step=length/n
    return [(i+.5)*step-length/2 for i in range(n)],[i*step-length/2 for i in range(n+1)]

for j in range(2):
    kit.section='Exterior%d'%j
    xs,ps=spread(2*W,8)
    with place((0,-D,0),pi):
        elevation(2*W,j,xs,ps)
    xs,ps=spread(2*D,5)
    for s in [-1,1]:
        with place((s*W,0,0),-s*pi/2):
            elevation(2*D,j,xs,ps)
    with place((0,D,0)):
        if j:
            xs=[s*x for s in [-1,1] for x in (5.35,8.95,12.6)]
            ps=[s*x for s in [-1,1] for x in (3.55,7.15,10.75,14.88)]
            elevation(2*W,1,xs+[-1.15,1.15],ps)
            continue
        xs=[s*x for s in [-1,1] for x in (5.35,8.95,12.6)]
        ps=[s*x for s in [-1,1] for x in (3.55,7.15,10.75,14.88)]
        elevation(2*W,0,xs,ps,1.6,1.72,False,1.55)
        # Carriage-wide entrance with painted leaves folded against the wall.
        box(0,-.15,2.85,3.1,.3,.7,'dca26f')
        for s in [-1,1]:
            box(s*1.66,.09,1.32,.24,.42,2.64,wood,.024)
            box(s*1.66,.14,.27,.4,.55,.54,stone,.035)
            for k in range(6):
                box(s*(1.96+k*.24),.27,1.27,.228,.09,2.34,blue,.012)
            for z in [.42,2.06]:
                box(s*2.56,.335,z,1.46,.05,.13,ink)
                for k in range(4):
                    bead(s*(1.99+k*.38),.37,z,.037,brass)
            beam(s*1.94,.335,.55,s*3.18,.335,1.94,.085,sea)
            for k in range(3):
                drop(s*(2.14+.42*k),.36,1.2,.13,[red,saffron,sea][k])
            beam(s*1.9,.05,2.72,s*1.9,.42,2.72,.08,ink)
            lantern(s*1.9,.42,2.16)
        box(0,.09,2.63,3.9,.52,.28,wood,.026)
        for k in range(-6,7):
            box(k*.272,.36,2.63,.11,.035,.11,brass,0,(0,pi/4,0))
        box(0,.34,.075,3.3,.86,.09,stone,.014)
        # Drying poles: the seven dyes of the house repeat along the street.
        for s in [-1,1]:
            for x in [3.55,7.15,10.75,14.5]:
                beam(s*x,.1,3.42,s*x,1.12,3.42,.13,oak)
                beam(s*x,.1,2.86,s*x,.92,3.37,.1)
            rod((s*3.3,1.02,3.52),(s*14.75,1.02,3.52),.055,honey,8)
            for k in range(28):
                x=3.82+k*.385
                if min(abs(x-p) for p in (7.15,10.75))>.14:
                    skein(s*x,1.02,3.55,dye[(k//4)%7],r.uniform(.6,.78),.088)
        for s in [-1,1]:
            pot(s*(W-.7),1.32,.08,.6)
            bouquet(s*(W-.7),1.32,1.07,.6,32)

def bracket(x,z):
    # Post on the partition top that carries a lantern over the aisle.
    box(x,0,z+.32,.1,.1,1.3,wood)
    beam(x,0,z+.72,x,.25,z+.72,.07,ink)
    lantern(x,.25,z)

kit.section='Roof'
roof(W+.5,D+.6,EAVE,RISE,night)
# Guild gable above the entrance.
back,front=.42,D+.78
with place((0,(back+front)/2,0),pi/2):
    roof((front-back)/2,3.55,8.02,2.55,tiles,False)
with place((0,D+.28,0)):
    pierced_wall(6.2,-.1,.24,6.3,8.1,[(x,6.62,1.36,1.32) for x in [-1.72,0,1.72]],'f1d09c')
    for x in [-1.72,0,1.72]:
        window(x,.05,6.62,1.36,1.32,False,False)
    for s in [-1,1]:
        box(s*3.0,-2.4,7.2,.2,4.8,1.85,'dca26f')
        box(s*3.02,.05,7.2,.26,.28,1.9,wood,.02)
        box(s*.86,.05,7.2,.17,.22,1.8,wood,.02)
        beam(s*3.5,.62,7.98,0,.62,10.62,.22)
        beam(s*3.02,.05,6.5,s*3.02,.6,7.9,.17,oak)
        beam(s*3.0,.08,8.1,s*1.05,.08,9.6,.15)
    for z,t in [(6.4,.28),(8.08,.24)]:
        box(0,.1,z,6.5,.36,t,wood,.024)
    for k in range(-10,11):
        box(k*.29,.3,6.4,.12,.04,.12,brass,0,(0,pi/4,0))
    for y,a,c in [(.3,.94,wood),(.38,.86,brass),(.44,.76,'243c5c')]:
        rod((0,y-.24,9.02),(0,y,9.02),a,c,24)
    # Plank floor and stored cloth seen through the gable lights.
    box(0,-2.5,slope(D-2.2)+.2,5.7,4.5,.06,oak,0,(-atan2(4.4,D),0,0))
    for k in range(9):
        roll((k-4)*.58,-.95,7.1,.2,dye[k%7],.9)
    # A shuttle over three drops of dye.
    poly_xz([(-.6,9.3),(-.3,9.19),(.3,9.19),(.6,9.3),(.3,9.41),(-.3,9.41)],.48,.07,gold)
    box(0,.53,9.3,.36,.04,.09,red)
    for k in range(3):
        drop((k-1)*.38,.46,8.72-.14*(k==1),.13,[red,saffron,sea][k])
    bead(0,.62,10.86,.16,gold,1.5)
for s in [-1,1]:
    # Attic dormers.
    with place((s*8.95,0,0)):
        with place((0,5.35,0),pi/2):
            roof(3.0,1.5,8.42,1.28,tiles,False)
        with place((0,8.02,0)):
            pierced_wall(2.4,-.1,.2,7.1,8.5,[(0,7.46,1.08,.98)],'f1d09c')
            window(0,.03,7.46,1.08,.98,False,False)
            for t in [-1,1]:
                box(t*1.15,.03,7.85,.18,.2,1.4,wood)
                box(t*1.13,-1.4,7.85,.14,2.8,1.4,'dca26f')
                beam(t*1.48,.34,8.38,0,.34,9.72,.15)
            box(0,.05,8.42,2.6,.24,.17,wood)
    # Louvred smoke vents of the dye house straddle the ridge.
    with place((s*5.5,0,0)):
        box(0,0,10.7,2.5,1.75,.5,wood,.02)
        for x in [-1.12,0,1.12]:
            for y in [-.78,.78]:
                box(x,y,11.42,.16,.16,1.2,oak)
        for t in [-1,1]:
            for k in range(6):
                box(0,t*.74,10.99+k*.17,2.2,.2,.045,honey,0,(-t*.6,0,0))
                box(t*1.1,0,10.99+k*.17,.2,1.5,.045,honey,0,(0,t*.6,0))
        box(0,0,11.4,1.9,1.2,1.0,ink)
        roof(1.62,1.24,11.98,.92,turq,False)
        rod((0,0,12.9),(0,0,13.75),.05,ink)
        bead(0,0,13.2,.13,gold)
        # Weather vane shaped like a needle with a pennon.
        rod((-.5,0,13.6),(.55,0,13.6),.032,brass,6,.01)
        poly_xz([(-.5,13.6),(-.12,13.42),(-.12,13.78)],0,.04,red)

def boards(j,y0,y1):
    n=round((y1-y0)/.41)
    for k in range(n):
        y=y0+(k+.5)*(y1-y0)/n
        x=-W+.16
        if j and abs(y)<2.62:
            x=-W+2.2
        while x<W-.18:
            a=min(W-.16-x,r.uniform(2.6,5.2))
            box(x+a/2,y,.03,a-.01,(y1-y0)/n-.008,.074,tint('9a6841',r.uniform(.78,1.09)),.008)
            x+=a

def sill(j):
    for s in [-1,1]:
        box(s*(W-.14),0,.21,.28,2*D,.42,wood,.02)
        if j:
            continue
        box(s*(W+1.56)/2,D-.14,.21,W-1.56,.28,.42,wood,.02)
    if j:
        box(0,D-.14,.21,2*W,.28,.42,wood,.02)
    box(0,-D+.14,.21,2*W,.28,.42,wood,.02)

def shears(x,y,z):
    for s in [-1,1]:
        rod((x+s*.09,y-.27,z),(x-s*.07,y+.2,z),.027,ink)
        for k in range(8):
            a,b=k*pi/4,(k+1)*pi/4
            rod((x-s*.09+.08*cos(a),y+.27+.09*sin(a),z),(x-s*.09+.08*cos(b),y+.27+.09*sin(b),z),.017,brass,5)

def basket(x,y,c,t=.42):
    asset('basket_full',x,y,.07,size=(t*2,t*2,.56),tints=[c])

def screen(x,i,wet):
    # Partition with work on both sides.
    partition(x,0,10.4,2.2)
    for s in [-1,1]:
        for k in range(4):
            box(x+(k-1.5)*2.6,0,1.16,.13,.21,2.1,wood)
        box(x,s*.13,1.82,10.0,.1,.1,honey)
        for k in range(20):
            u=x+(k-9.5)*.5
            if min(abs(u-x-(q-1.5)*2.6) for q in range(4))<.16:
                continue
            skein(u,s*.2,1.84,dye[(k//3+i+(s>0)*3)%7],r.uniform(.68,.98),.085)

kit.section='Room0'
boards(0,-D+.16,.1)
for j in range(15):
    y=.1+(j+.5)*(D-.26)/15
    n=30
    for k in range(n):
        box((k+.5)*(2*W-.32)/n-W+.16+(j%2)*.0,y,.03,(2*W-.32)/n-.014,(D-.26)/15-.014,.075,tint('9c978c',r.uniform(.72,1.08)),.014)
sill(0)
runner(0,-1.5,.09,2.3,5.4,indigo)
for s in [-1,1]:
    for k in range(3):
        x=s*(4.1+3.52*k)
        loom(x,-3.6,k+3*(s>0))
        vat(x,4.4,dye[[0,2,5,6,4,1][k+3*(s>0)]])
        # Firewood and a drain next to every hearth.
        for q in range(3):
            rod((x+s*1.3-.2,4.1+q*.17,.14),(x+s*1.3+.25,4.13+q*.17,.14),.078,r.choice([oak,'9a6743']),7)
    screen(s*7,int(s>0)*2,False)
    bracket(s*7,2.54)
    # Dyed cloth over the drain channel.
    box(s*7.6,7.2,.072,10.6,.34,.03,slate)
    for x in [2.55,7.62,12.65]:
        box(s*x,7.2,1.42,.15,.15,2.78,oak,.015)
        beam(s*x,6.68,.11,s*x,7.2,1.0,.09)
        beam(s*x,7.72,.11,s*x,7.2,1.0,.09)
    rod((s*2.4,7.2,2.76),(s*12.8,7.2,2.76),.07,honey,8)
    for k in range(8):
        x=s*(3.2+k*1.22+(.3 if k>3 else 0))
        c=dye[(k+(s>0)*4)%7]
        for q in range(4):
            box(x+(q-1.5)*.24,7.2+.035*(-1)**q,1.86,.24,.05,1.72,tint(c,1+.07*(-1)**q),.012)
        box(x,7.2,2.79,.98,.23,.07,c,.02)
        box(x,7.25,1.07,.97,.08,.07,cream)
    # Mordant jars and a rinsing trough in the front corners.
    with place((s*13.3,8.9,0)):
        box(0,0,.43,2.2,.9,.76,stone,.04)
        box(0,0,.82,1.9,.64,.05,'5b93a0')
        for q in [-1,1]:
            box(q*1.02,0,.86,.17,.94,.1,'baa489',.02)
            box(0,q*.4,.86,2.2,.13,.1,'baa489',.02)
    for q in range(3):
        pot(s*(13.95-.02*q),7.4-q*.86,.07,.35)
        rod((s*(13.95-.02*q),7.4-q*.86,.62),(s*(13.95-.02*q),7.4-q*.86,.645),.26,[saffron,red,indigo][q],12)
    reel(s*7.62,-7.45,dye[1 if s<0 else 4])
    for x in [4.05,11.3]:
        table(s*x,-8.95,2.5,1.0)
        for q in range(6):
            u=s*x+(q-2.5)*.37
            rod((u,-8.95,.93),(u,-8.95,1.31),.055,honey,7)
            rod((u,-8.95,1.0),(u,-8.95,1.24),.13,dye[(q+int(x))%7],9)
        basket(s*x-1.0,-7.95,dye[(int(x)+3)%7])
        basket(s*x+.1,-7.85,dye[(int(x)+5)%7],.36)
lantern(0,-D+.64,2.55)
beam(0,-D+.1,3.0,0,-D+.7,3.0,.08,ink)
# Stairs follow the collision ramp.
sx=-W+1.33
for k in range(18):
    h=.09+k*3.2/18
    y=2.31-k*4.8/18
    box(sx,y,h,1.64,.279,.183,honey,.022)
    if k%2==0:
        rod((sx+.795,y,h),(sx+.795,y,h+.95),.052,oak)
        bead(sx+.795,y,h+.95,.073,brass)
beam(sx+.79,2.41,.966,sx+.79,-2.44,4.19,.12)

kit.section='Room1'
with place((0,0,3.2)):
    boards(1,-D+.16,D-.16)
    sill(1)
    runner(0,0,.09,2.0,9.4,red)
    lantern(0,-D+.64,2.55)
    beam(0,-D+.1,3.0,0,-D+.7,3.0,.08,ink)
    # Stair guard.
    box(sx+.86,0,.94,.13,4.8,.11,honey,.02)
    for k in range(13):
        rod((sx+.86,-2.3+k*.383,.07),(sx+.86,-2.3+k*.383,.92),.045,oak)
    for s in [-1,1]:
        screen(s*7,3+int(s>0),False)
        bracket(s*7,2.54)
        for k in range(3):
            x=s*(4.1+3.52*k)
            i=k+3*(s>0)
            c=dye[(i*2+1)%7]
            table(x,-3.6,2.65,1.32)
            box(x-.2,-3.6,.94,1.9,1.12,.035,c,.008)
            box(x-.2,-2.99,.75,1.9,.045,.4,c)
            for q in range(3):
                box(x-.75+q*.52,-3.6,.967,.4,.7,.014,cream,0,(0,0,.09*(q-1)))
                box(x-.75+q*.52,-3.6,.979,.24,.36,.012,c,0,(0,0,.09*(q-1)))
            shears(x+.96,-3.55,.95)
            roll(x+.55,-3.95,1.09,.13,dye[(i+4)%7],.52)
            stool(x+.2,-2.35)
            yarn_shelf(x,4.4,i)
        # Finished garments on forms by the rear lights.
        for k in range(3):
            with place((s*(4.1+3.52*k),-7.9,0)):
                c=dye[(k*2+(s>0)*3)%7]
                for q in range(3):
                    a=q*2*pi/3
                    rod((0,0,.36),(.36*cos(a),.36*sin(a),.08),.045,wood,6)
                rod((0,0,.3),(0,0,.9),.05,wood)
                loft([[(a*cos(q*pi/7),b*sin(q*pi/7),z) for q in range(14)] for z,a,b in
                      [(.44,.5,.42),(.98,.27,.21),(1.4,.35,.24),(1.62,.3,.19),(1.7,.1,.1)]],c)
                for z,a in [(.47,.51),(1.0,.285)]:
                    loft([[(a*cos(q*pi/7),a*.83*sin(q*pi/7),z+h) for q in range(14)] for h in [0,.07]],gold)
                rod((0,0,1.68),(0,0,1.84),.085,honey)
                bead(0,0,1.88,.1,honey)
        # Baled cloth ready for the warehouse.
        for k in range(3):
            x=s*(4.6+3.6*k)
            for q in range(3):
                box(x,7.9,.27+q*.35,1.7,1.2,.34,dye[(k+q*2+(s>0))%7],.08)
            for t in [-1,1]:
                box(x+t*.48,7.9,.62,.07,1.23,1.07,rope)
            box(x,7.9,1.16,1.72,.06,.03,rope)
            roll(x-.3,7.9,1.33,.16,dye[(k+5)%7])
            roll(x+.1,7.9,1.33,.16,dye[(k+1)%7])

kit.section='Yard'
for j in range(9):
    for i in range(37):
        x=(i-18)*.9+(j%2)*.42
        box(x,D+.25+j*.487,.045,.89,.479,.107,tint(stone,r.uniform(.7,1.12)),.02)
with place((W+6.3,-3,0)):
    for j in range(28):
        for i in range(13):
            box((i-6)*.963,-5.75+j*.507,.04,.955,.5,.103,tint('aa9683',r.uniform(.72,1.09)),.012)
    for s in [-1,1]:
        for k in range(4):
            box(s*5.75,-5.57+.68*k,.64,.203,.216,1.234,oak,.018)
        for z in [.41,.93]:
            box(s*5.75,-4.5,z,.19,2.41,.16,honey)
        pot(s*4.72,-4.62,.082,.62)
        bouquet(s*4.72,-4.62,1.13,.6,34)
        box(s*4,-2.4,1.68,.21,.21,3.34,oak,.02)
        beam(s*4,-2.4,2.5,s*3.3,-2.4,3.2,.12)
        for t in [-1,1]:
            beam(s*4,-2.4+t*.62,.1,s*4,-2.4,1.1,.1)
    rod((-4.3,-2.4,3.23),(4.3,-2.4,3.23),.075,honey,8)
    for i in range(6):
        x=-3.18+i*1.25
        c=dye[(i*2)%7]
        for q in range(5):
            box(x+(q-2)*.21,-2.4+.04*(-1)**q,2.3,.212,.05,1.86,tint(c,1+.08*(-1)**q),.012)
        box(x,-2.4,3.25,1.08,.25,.08,c,.02)
        for z in [1.52,1.66]:
            box(x,-2.33,z,1.05,.05,.05,cream if i%2 else saffron)
    for i in range(3):
        vat(i*3-3,2,dye[[0,2,5][i]],False)
    for k in range(3):
        basket(-4.6+k*.1,3.6+k*.95,dye[k*2],.4)
    box(4.7,4,1.4,.167,.167,2.8,wood)
    rod((4.7,4,2.8),(4.7,4,3.06),.1,ink,8,.03)
    lantern(4.7,4.0,2.52)
kit.export('weaving-workshop.blend','weaving_workshop.glb')
