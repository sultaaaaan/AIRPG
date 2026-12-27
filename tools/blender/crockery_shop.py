"""Crockery shop 0013 with two flats. Metres, local +Y towards the northern street."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import building_parts as kit
from building_parts import *

kit.begin(13)
W, D = 6.6, 5.4
ENTRY = 1.2
# Clay-red shutters, cobalt painting on cream, bottle-green and honey glaze.
kit.blue, kit.sea = 'a34a35', 'd8903c'
cobalt, aqua, clay, moss, plum, amber = '2f4f8f', '3f8f8a', 'b5583a', '587f45', '74486c', 'd9962f'
milk, straw, dark = 'f1e3c2', 'dfb95c', '3a2620'
glaze = [cobalt, aqua, amber, clay, moss, plum, milk]
greens = ['2f5a3c','3b6b45','467a4c','2a5138','53854f','366347']
honeys = ['d9962f','e3a63c','c98527','dd9d3b']
bricks = ['94503a','ab6446','85452f','b0704c']
GROUND, UPPER = 'dba47e', 'f3e2bd'

def slope(y):
    return 12.84-3.24*abs(y)/D

# ---------------------------------------------------------------- crockery
def turned(x,y,z,s,prof,cols,n=9,flat=1,cap=dark):
    rings=[[(x+s*a*cos(2*pi*k/n),y+s*a*flat*sin(2*pi*k/n),z+s*h) for k in range(n)] for h,a in prof]
    for i in range(len(rings)-1):
        loft(rings[i:i+2],cols[i%len(cols)],False,False)
    mesh(rings[-1],[tuple(range(n))],cap,False)

JUG=[(0,.27),(.05,.29),(.22,.41),(.42,.45),(.6,.4),(.8,.2),(1,.26),(.9,.17)]
VASE=[(0,.24),(.3,.4),(.55,.42),(.75,.3),(.88,.17),(1,.24),(.92,.16)]
BOWL=[(0,.42),(.1,.45),(.36,.84),(.62,1),(.6,.9),(.24,.55)]

def jug(x,y,z,h,c,c2=milk,n=8,a=0):
    turned(x,y,z,h,JUG,[c,c,c2,c,c,c,c],n)
    p=[(.2,.9),(.47,.84),(.4,.46)] if n<8 else [(.2,.9),(.44,.88),(.5,.62),(.4,.46)]
    line([(x+h*u*cos(a),y+h*u*sin(a),z+h*v) for u,v in p],h*.045,c,4)

def vase(x,y,z,h,c,c2=milk,n=8):
    turned(x,y,z,h,VASE,[c,c2,c,c,c2,c],n)

def bowl(x,y,z,rad,c,c2=milk,n=9):
    turned(x,y,z,rad,BOWL,[c,c,c2,c2,c2],n,1,c2)

def stack(x,y,z,rad,count,c,c2=milk):
    for k in range(count):
        # Open rims: only the top plate needs a face.
        loft([[(x+q*cos(i*pi/4),y+q*sin(i*pi/4),z+k*.036+e) for i in range(8)] for e,q in [(0,rad*.72),(.036,rad)]],c if k%2 else c2,False,False)
    rod((x,y,z+count*.036-.02),(x,y,z+count*.036-.004),rad*.98,c2,8)
    rod((x,y,z+count*.036-.004),(x,y,z+count*.036+.003),rad*.55,c,8)

def mug(x,y,z,c,h=.14,a=0):
    rod((x,y,z),(x,y,z+h),h*.42,c,6,h*.48)
    rod((x,y,z+h),(x,y,z+h+.004),h*.38,dark,6)
    box(x+h*.62*cos(a),y+h*.62*sin(a),z+h*.5,h*.4,.025,h*.55,c,0,(0,0,a))

def dish(x,y,z,rad,c,c2=milk,c3=amber,petals=0,n=10):
    # Painted plate seen from +Y.
    rod((x,y,z),(x,y+.035,z),rad*.8,c,n,rad)
    rod((x,y+.03,z),(x,y+.044,z),rad*.76,c2,n)
    rod((x,y+.04,z),(x,y+.055,z),rad*(.24 if petals else .4),c3,8)
    for k in range(petals):
        a=2*pi*k/petals
        rod((x+rad*.5*cos(a),y+.04,z+rad*.5*sin(a)),(x+rad*.5*cos(a),y+.052,z+rad*.5*sin(a)),rad*.15,c,4)

def served(x,y,z,c,rad=.17):
    rod((x,y,z),(x,y,z+.025),rad*.75,c,12,rad)
    rod((x,y,z+.022),(x,y,z+.03),rad*.72,milk,12)
    rod((x,y,z+.028),(x,y,z+.034),rad*.3,c,8)

def ware(kind,x0,x1,y,z,c,c2=milk,size=1):
    # One shelf row between x0 and x1.
    step={'jug':.34,'vase':.3,'bowl':.38,'stack':.42,'dish':.4,'mug':.21}[kind]*size
    n=max(1,int((x1-x0)/step))
    for k in range(n):
        x=x0+(k+.5)*(x1-x0)/n
        q=c if k%3 else c2
        q2=c2 if k%3 else c
        if kind=='jug':
            jug(x,y,z,.37*size*r.uniform(.86,1.05),q,q2,7,r.uniform(-.6,.6))
        elif kind=='vase':
            vase(x,y,z,.36*size*r.uniform(.8,1.08),q,q2,7)
        elif kind=='bowl':
            for i in range(2):
                bowl(x,y,z+i*.07*size,.155*size,q,q2,8)
        elif kind=='stack':
            stack(x,y,z,.18*size,r.randint(4,8),q,q2)
        elif kind=='dish':
            dish(x,y-.1,z+.185*size,.18*size,q,q2,r.choice([amber,clay,moss]))
        else:
            for i in [-1,1]:
                mug(x,y+i*.09,z,q,.14*size,r.uniform(0,6))

def rack(x,y,w,rows,angle=0,depth=.46,pitch=.52,top=None,base=.12,back=True):
    # rows: (kind, colour, second colour), listed from the bottom.
    with place((x,y,0),angle):
        h=base+pitch*len(rows)
        for s in [-1,1]:
            box(s*w/2,0,h/2+.04,.08,depth,h,oak,.012)
        if back:
            box(0,-depth/2+.02,h/2+.04,w,.04,h-.06,wood)
        for k in range(len(rows)+1):
            box(0,0,base+k*pitch,w+(.12 if k==len(rows) else 0),depth+.04,.055,honey,.01)
        for k,row in enumerate(rows):
            ware(row[0],-w/2+.07,w/2-.07,.02,base+k*pitch+.03,*row[1:])
        if top:
            ware(top[0],-w/2+.1,w/2-.1,0,h+.03,*top[1:])

def crate(x,y,z,w=.9,d=.7,h=.55,items=0,angle=0,lid=False):
    with place((x,y,z),angle):
        for s in [-1,1]:
            for k in range(2):
                q=h*(.27+.5*k)
                box(0,s*d/2,q,w,.045,h*.4,tint(honey,r.uniform(.8,1.1)))
                box(s*w/2,0,q,.045,d,h*.4,tint(honey,r.uniform(.8,1.1)))
            for t in [-1,1]:
                box(s*(w/2-.05),t*(d/2-.05),h/2,.09,.09,h,oak)
        if lid:
            for k in range(4):
                box(0,(k-1.5)*d/4,h+.02,w+.05,d/4-.012,.045,tint(honey,r.uniform(.82,1.1)))
            for s in [-1,1]:
                box(s*w*.3,0,h+.055,.09,d,.03,oak)
            return
        box(0,0,h*.42,w-.05,d-.05,h*.74,straw)
        for k in range(9):
            box(r.uniform(-.42,.42)*w,r.uniform(-.42,.42)*d,h*r.uniform(.8,.96),r.uniform(.18,.36),.022,.02,
                tint(straw,r.uniform(.8,1.2)),0,(r.uniform(-.3,.3),r.uniform(-.3,.3),r.uniform(0,3)))
        for k in range(items):
            u=(k-(items-1)/2)*w/(items+.4)
            c=r.choice(glaze)
            if k%2:
                bowl(u,r.uniform(-.1,.1)*d,h*.72,.16,c,amber if c==milk else milk)
            else:
                jug(u,r.uniform(-.12,.12)*d,h*.6,.42,c,cobalt if c==milk else milk,9,r.uniform(0,6))

def great_jar(x,y,z,h,c,c2=milk,plant=False):
    prof=[(0,.25),(.07,.27),(.3,.42),(.36,.43),(.55,.42),(.61,.4),(.82,.26),(.9,.3),(.86,.22)]
    turned(x,y,z,h,prof,[c,c,c2,c,c2,c,c,c],13)
    for k in range(6):
        a=k*pi/3
        bead(x+.425*h*cos(a),y+.425*h*sin(a),z+.45*h,h*.045,c2,1,5)
    if plant:
        bouquet(x,y,z+h*.86,.42*h,26)

# ---------------------------------------------------------------- shell
def frieze(length,z):
    n=round(length/.36)
    for i in range(n):
        x=((i+.5)/n-.5)*length
        c,q=[(cobalt,milk),(milk,cobalt),(amber,cobalt),(milk,clay)][i%4]
        box(x,.03,z,length/n-.02,.07,.31,c)
        box(x,.072,z,.155,.03,.155,q,0,(0,pi/4,0))

def elevation(length,j,holes,posts,shutters=True,skip=0,plates=()):
    # holes: (x, w, h) of this storey.
    z=3.2*j
    base=z+(.8 if j else .98)
    paint=UPPER if j else GROUND
    if skip:
        for s in [-1,1]:
            mid=s*(length/2+skip)/2
            with place((mid,0,0)):
                pierced_wall(length/2-skip,-.15,.3,z,z+3.2,[(x-mid,base,w,h) for x,w,h in holes if x*s>0],paint)
    else:
        pierced_wall(length,-.15,.3,z,z+3.2,[(x,base,w,h) for x,w,h in holes],paint)
    if j:
        frieze(length,z+.4)
    else:
        for row in range(3):
            n=round(length/.88)+row%2
            for i in range(n):
                x=length*((i+.5)/n-.5)
                if abs(x)>skip+.4 or not skip:
                    box(x,.05,.15+row*.275,length/n-.018,.23,.266,tint(stone,r.uniform(.72,1.12)))
    for x,w,h in holes:
        window(x,.05,base,w,h,False,shutters)
    for q,t,c in [(z+3.05,.24,wood),(z+(.12 if j else .9),.17,oak)]:
        if skip and q<2:
            continue
        box(0,.11,q,length+.1,.25,t,c,.02)
    for x in posts:
        box(x,.11,z+1.6,.21,.25,3.16,wood,.022)
        if not plates:
            for s in [-1,1]:
                if abs(x+s*.6)<length/2 and abs(x+s*.6)>skip:
                    beam(x,.12,z+2.36,x+s*.62,.12,z+2.97,.13)
    for k,(x,h,rad) in enumerate(plates):
        c=[cobalt,clay,aqua,amber,moss][k%5]
        dish(x,.0,z+h,rad,c,milk,cobalt if c==amber else amber,6)

plain=[(s*x,1.32,1.78) for s in [-1,1] for x in (1.65,4.95)]
posts4=[-6.48,-3.3,0,3.3,6.48]
hung=[(m+s*1.13,h,.31) for m in (-4.95,-1.65,1.65,4.95) for s in [-1,1] for h in (1.18,2.02)]
for j in range(3):
    kit.section='Exterior%d'%j
    with place((0,-D,0),pi):
        if j:
            elevation(2*W,j,plain,posts4,j==2,0,hung if j==1 else ())
        else:
            elevation(2*W,0,[(s*x,1.3,1.72) for s in [-1,1] for x in (2.4,4.95)],[-6.48,-3.68,-1.12,1.12,3.68,6.48])
            # Closed loading door to the yard, decorative.
            box(0,.12,1.3,2.0,.12,2.6,wood)
            for k in range(8):
                box((k-3.5)*.235,.2,1.27,.222,.07,2.38,'a34a35',.01)
            for h in [.42,2.1]:
                box(0,.25,h,1.85,.04,.12,ink)
            box(0,.26,1.27,.05,.05,2.38,dark)
            for s in [-1,1]:
                rod((s*.17,.25,1.2),(s*.17,.31,1.2),.075,brass,10)
            box(0,.34,.09,2.3,.75,.16,stone,.02)
    for s in [-1,1]:
        with place((s*W,0,0),-s*pi/2):
            xs=[-3.6,0] if s>0 else [-3.6,0,3.6]
            elevation(2*D,j,[(x,1.32,1.78) for x in xs],[-5.28,-1.8,1.8,5.28])
            if s>0:
                # Blind bay in front of the chimney carries one large dish.
                dish(3.55,.0,3.2*j+1.75,.72,[clay,cobalt,moss][j],milk,amber,8,20)
    with place((0,D,0)):
        if j:
            elevation(2*W,j,plain,posts4,j==2,0,hung if j==1 else ())
            continue
        elevation(2*W,0,[(s*4.4,2.5,1.85) for s in [-1,1]],[-6.48,-2.72,2.72,6.48],False,ENTRY)
        box(0,-.15,2.85,2*ENTRY,.3,.7,GROUND)
        for s in [-1,1]:
            box(s*(ENTRY+.1),.09,1.32,.22,.42,2.64,wood,.024)
            box(s*(ENTRY+.1),.14,.27,.36,.55,.54,stone,.035)
            for k in range(5):
                box(s*(1.42+k*.232),.27,1.27,.222,.09,2.34,'366347',.012)
            for z in [.42,2.06]:
                box(s*1.88,.335,z,1.14,.05,.12,ink)
            dish(s*1.88,.32,1.25,.42,cobalt,milk,amber,6,16)
            beam(s*1.42,.05,2.82,s*1.42,.75,2.82,.08,ink)
            lantern(s*1.42,.75,2.26)
        box(0,.09,2.63,3.0,.52,.28,wood,.026)
        for k in range(-3,4):
            dish(k*.38,.35,2.63,.12,[cobalt,clay,moss][k%3],milk,amber)
        box(0,.34,.075,2.6,.86,.09,stone,.014)
        # Striped awnings over stepped stands with goods.
        for s in [-1,1]:
            with place((s*4.42,0,0)):
                for k in range(11):
                    x=(k-5)*.325
                    c=[milk,'4c7c52'][k%2]
                    box(x,.88,2.76,.325,1.56,.05,c,0,(-.36,0,0))
                    rod((x,1.6,2.42),(x,1.65,2.42),.162,c,10)
                rod((-1.8,1.6,2.49),(1.8,1.6,2.49),.045,oak,6)
                for t in [-1,1]:
                    beam(t*1.72,.15,1.95,t*1.72,1.55,2.45,.08)
                for t,h,y in [(0,.36,1.02),(1,.72,.6)]:
                    box(0,y,h,2.7,.44,.07,honey,.012)
                    box(0,y+.19,h/2+.02,2.6,.04,h-.08,oak)
                for t in [-1,1]:
                    box(t*1.3,.8,.2,.07,.85,.36,oak)
                    box(t*1.3,.6,.52,.07,.44,.36,oak)
                if s<0:
                    ware('jug',-1.3,1.3,.6,.755,cobalt,milk,1.05)
                    ware('stack',-1.3,1.3,1.02,.395,amber,milk,1.1)
                else:
                    ware('vase',-1.3,1.3,.6,.755,clay,amber,1.05)
                    ware('bowl',-1.3,1.3,1.02,.395,aqua,milk,1.1)

def glazed_roof(half,depth,z,rise):
    # Rounded tiles. A honey lattice runs over the green glaze.
    pitch=atan2(rise,depth)
    sl=sqrt(depth**2+rise**2)
    count=round(sl/.41)
    for s in (-1,1):
        box(0,s*depth/2,z+rise/2-.075,half*2,sl,.22,wood,0,(-s*pitch,0,0))
        m=Euler((-s*(pitch+.068),0,0)).to_matrix()
        for j in range(count):
            v=(j+.5)/count
            num=33+j%2
            width=half*2/num
            for i in range(num):
                u=i+.5-num/2
                a,b=round(u+(j-8)*.5)%8,round(u-(j-8)*.5)%8
                if a==0 or b==0 or j in (0,count-1):
                    c=r.choice(honeys)
                elif a==4 and b==4:
                    c=clay
                elif abs(a-4)+abs(b-4)<=1:
                    c='e8c878'
                else:
                    c=r.choice(greens)
                k=width*.49
                t=sl/count*.63
                pts=[(-k,-t),(k,-t),(k,t*.4),(.52*k,t),(-.52*k,t),(-k,t*.4)]
                p=Vector(((i+.5)*width-half,s*depth*v,z+rise*(1-v)+.077+r.uniform(-.014,.014)))
                # The underside lies on the roof boards, so it has no face.
                q=[m@Vector((e,f*s,h))+p for h in [-.045,.04] for e,f in (pts if s==1 else pts[::-1])]
                mesh(q,[tuple(range(6,12))]+[(e,(e+1)%6,(e+1)%6+6,e+6) for e in range(6)],tint(c,r.uniform(.9,1.08)),False)
        box(0,s*depth,z-.12,2*half+.21,.28,.29,wood,.04)
        for x in [-half,half]:
            beam(x,s*depth,z,x,0,z+rise,.24,oak)
    n=round(half*3.5)
    for i in range(n):
        a=half*2/n
        rod((-half+i*a,0,z+rise+.09),(-half+(i+1)*a,0,z+rise+.09),.204,honeys[i%4] if i%3==0 else greens[i%6],10,.174)
    for s in [-1,1]:
        with place((s*(half-.48),0,0),-s*pi/2):
            side=depth-.27
            edge=z+rise-(rise+.12)*.74/side
            for q in [-1,1]:
                pts=[(.74*q,z-.12),(side*q,z-.12),(.74*q,edge)]
                poly_xz(pts if q>0 else pts[::-1],0,.22,UPPER)
            poly_xz([(-.74,edge),(.74,edge),(0,z+rise)],0,.22,UPPER)
            pierced_wall(1.48,0,.22,z-.12,edge,[(0,z+.5,1.24,1.6)],UPPER)
            window(0,.12,z+.5,1.24,1.6,False,False)
            box(0,.13,z,depth*2,.22,.26,wood)
            for x in [-3.9,-2.75,-.86,.86,2.75,3.9]:
                h=rise*(1-abs(x)/depth)
                box(x,.13,z+h*.5,.15,.18,h,wood)
            for q in [-1,1]:
                dish(q*1.8,.1,z+.85,.45,[cobalt,clay][q>0],milk,amber,6,16)
        # Ridge ends carry stacked jars.
        with place((s*(half-.1),0,z+rise+.2)):
            turned(0,0,0,1.0,VASE,[moss,amber,moss,moss,amber,moss],12)
            rod((0,0,.95),(0,0,1.25),.1,amber,8,.02)

kit.section='Roof'
glazed_roof(W+.5,D+.6,9.24,3.6)
# Honey-tiled gable with the great painted jug above the entrance.
back,front=.35,D+.78
with place((0,(back+front)/2,0),pi/2):
    roof((front-back)/2,2.75,10.5,2.15,honeys,False)
with place((0,D+.28,0)):
    pierced_wall(4.5,-.1,.24,9.4,10.55,[(s*1.62,9.62,.84,.86) for s in [-1,1]],UPPER)
    for s in [-1,1]:
        window(s*1.62,.05,9.62,.84,.86,False,False)
        box(s*2.17,-1.15,9.98,.16,2.3,1.2,UPPER)
        box(s*2.2,.05,9.98,.2,.26,1.2,wood,.02)
        beam(s*.32,-.15,8.62,s*.32,.78,9.38,.14,oak)
    box(0,.1,10.5,4.9,.3,.2,wood,.02)
    box(0,-1.15,slope(D-.85)+.2,4.2,2.5,.06,oak,0,(-atan2(3.24,D),0,0))
    for s in [-1,1]:
        jug(s*1.62,-.45,9.75,.55,cobalt if s>0 else clay,milk)
    box(0,.42,9.43,2.3,1.2,.13,honey,.02)
    h=2.2
    y0=.52
    z0=9.5
    turned(0,y0,z0,h,[(0,.27),(.05,.29),(.12,.35),(.17,.375),(.3,.44),(.42,.45),(.54,.425),(.6,.4),(.65,.37),(.8,.2),(.84,.195),(.97,.25),(1,.26),(.9,.17)],
        [cobalt,cobalt,amber,milk,milk,milk,milk,amber,cobalt,cobalt,milk,cobalt,cobalt],28,.62)
    line([(h*u,y0,z0+h*v) for u,v in [(.2,.92),(.36,.95),(.5,.84),(.52,.68),(.41,.5)]],.085,cobalt,8)
    # Spout.
    rod((-.38,y0,z0+h*.86),(-.74,y0,z0+h*1.0),.17,cobalt,10,.12)
    def on(x,z):
        f=(z-z0)/h
        a=.45-abs(f-.4)*.12
        return y0+.62*sqrt(max(.01,(h*a)**2-x*x))
    def spot(x,z,rad,c,n=10,lift=.03):
        y=on(x,z)
        rod((x,y-.1,z),(x,y+lift,z),rad,c,n)
    zc=z0+h*.4
    for k in range(8):
        a=k*pi/4
        spot(.27*cos(a),zc+.27*sin(a),.125,cobalt)
    spot(0,zc,.17,amber,14,.06)
    for s in [-1,1]:
        for q,e in [(.5,.12),(.62,-.06),(.5,-.24)]:
            spot(s*q,zc+e,.075,moss if e else clay,8)
# Rear gable with a large dish, seen from the usual game camera.
with place((0,0,0),pi):
    with place((0,3.6,0),pi/2):
        roof(2.1,1.75,10.25,1.42,honeys,False)
    box(0,5.12,9.9,2.9,.2,.9,UPPER)
    for s in [-1,1]:
        box(s*1.4,4.3,9.95,.14,1.7,.8,UPPER)
        box(s*1.42,5.2,9.95,.17,.2,.9,wood)
    box(0,5.28,10.22,3.2,.24,.17,wood)
    dish(0,5.46,10.58,.6,cobalt,milk,amber,8,24)
# Bottle-kiln chimney.
with place((5.05,-3.3,0)):
    prof=[(10.3,.98),(11.7,.98),(12.5,.84),(13.3,.55),(14.0,.42),(14.9,.4)]
    def width(z):
        for (a,p),(b,q) in zip(prof,prof[1:]):
            if z<=b:
                return p+(q-p)*(z-a)/(b-a)
        return .4
    loft([[(a*.93*cos(k*pi/8),a*.93*sin(k*pi/8),z) for k in range(16)] for z,a in prof],'6e3b2b')
    for row in range(23):
        z=10.4+row*.2
        a=width(z)
        n=max(9,round(a*15))
        for k in range(n):
            t=(k+.5*(row%2))*2*pi/n
            c=r.choice(honeys) if row in (7,20) else moss if row in (8,21) else r.choice(bricks)
            box(a*.96*cos(t),a*.96*sin(t),z,.15,a*2*pi/n-.018,.182,c,0,(0,0,t))
    for z,a in [(11.75,1.08),(14.95,.52)]:
        rod((0,0,z),(0,0,z+.12),a,stone,16)
    rod((0,0,15.06),(0,0,15.08),.32,ink,14)

# ---------------------------------------------------------------- interior helpers
def boards(j,x0,x1,y0,y1,c='9a6841'):
    n=round((y1-y0)/.36)
    for k in range(n):
        y=y0+(k+.5)*(y1-y0)/n
        x=max(x0,-W+2.2) if j and abs(y)<2.62 else x0
        while x<x1-.02:
            a=min(x1-x,r.uniform(2.0,4.2))
            box(x+a/2,y,.03,a-.01,(y1-y0)/n-.008,.074,tint(c,r.uniform(.78,1.09)))
            x+=a

def sill(j):
    for s in [-1,1]:
        box(s*(W-.14),0,.21,.28,2*D,.42,wood,.02)
        if not j:
            box(s*(W+ENTRY)/2,D-.14,.21,W-ENTRY,.28,.42,wood,.02)
    if j:
        box(0,D-.14,.21,2*W,.28,.42,wood,.02)
    box(0,-D+.14,.21,2*W,.28,.42,wood,.02)

sx=-W+1.33
def stairs():
    for k in range(18):
        h=.09+k*3.2/18
        y=2.31-k*4.8/18
        box(sx,y,h,1.64,.279,.183,honey,.022)
        if k%2==0:
            rod((sx+.795,y,h),(sx+.795,y,h+.95),.05,oak)
    beam(sx+.79,2.41,.966,sx+.79,-2.44,4.19,.12)

def guard():
    box(sx+.86,0,.94,.13,4.8,.11,honey,.02)
    for k in range(13):
        rod((sx+.86,-2.3+k*.383,.07),(sx+.86,-2.3+k*.383,.92),.045,oak)

def wall_y(x,y0,y1,h=2.1):
    with place((x,(y0+y1)/2,0),pi/2):
        partition(0,0,y1-y0,h)

def bracket(x,y,h,dx=0,dy=.3):
    # Post on a partition top, or on the floor when h is zero.
    box(x,y,(h+3.0)/2,.11,.11,3.0-h,wood)
    beam(x,y,2.94,x+dx*1.25,y+dy*1.25,2.94,.08,ink)
    lantern(x+dx,y+dy,2.38)

def bed(x,y,w,l,cs,angle=0):
    # Head towards local +Y.
    with place((x,y,0),angle):
        box(0,0,.3,w,l,.24,oak,.02)
        for s in [-1,1]:
            box(0,s*l/2,.45 if s<0 else .58,w+.1,.1,.72 if s<0 else 1.0,wood,.025)
            for t in [-1,1]:
                bead(t*w/2,s*l/2,.86 if s<0 else 1.13,.07,honey)
        box(0,0,.48,w-.08,l-.12,.16,milk,.05)
        n=2 if w>1.3 else 1
        for k in range(n):
            box((k-(n-1)/2)*w*.46,l/2-.32,.61,w*.42 if n>1 else w*.7,.38,.14,'fff0d2',.05)
        a,b=max(3,round(w/.32)),max(4,round(l*.68/.32))
        for i in range(a):
            for k in range(b):
                box(((i+.5)/a-.5)*w,-l/2+.09+(k+.5)*l*.68/b,.565,w/a-.01,l*.68/b-.01,.07,cs[(i+k*2)%len(cs)])

def chest(x,y,c,angle=0,w=1.0):
    with place((x,y,0),angle):
        box(0,0,.32,w,.55,.5,c,.03)
        box(0,0,.62,w+.06,.6,.13,oak,.03)
        for s in [-1,1]:
            box(s*w*.32,0,.36,.07,.6,.6,ink)
        dish(0,.27,.34,.13,milk,cobalt,amber)

def round_table(x,y,rad,c=None):
    rod((x,y,.1),(x,y,.78),.11,oak,8)
    for a in range(3):
        beam(x,y,.3,x+rad*.6*cos(a*2.1),y+rad*.6*sin(a*2.1),.09,.1)
    rod((x,y,.78),(x,y,.86),rad,honey,20)
    if c:
        rod((x,y,.855),(x,y,.872),rad*.86,c,20)
        rod((x,y,.87),(x,y,.878),rad*.7,milk,20)

def round_rug(x,y,rad,cs):
    for k,c in enumerate(cs):
        rod((x,y,.068),(x,y,.08+k*.006),rad*(1-k/(len(cs)+.4)),c,28)

def armchair(x,y,c,angle):
    with place((x,y,0),angle):
        box(0,0,.36,.72,.7,.24,c,.05)
        box(0,-.33,.72,.76,.17,.86,c,.05)
        for s in [-1,1]:
            box(s*.38,.02,.5,.14,.72,.42,tint(c,.8),.04)
            for t in [-1,1]:
                box(s*.33,t*.28,.15,.07,.07,.2,wood)
        box(0,.04,.52,.46,.42,.1,amber,.04)

def fireplace():
    # Back at local y=0, hearth towards +Y.
    for s in [-1,1]:
        for k in range(9):
            for q in range(2):
                box(s*.6,.2+q*.36,.18+k*.2,.36,.35,.19,r.choice(bricks))
    box(0,.05,1.0,.9,.1,1.7,'3a2620')
    for k in range(6):
        box((k-2.5)*.26,.42,1.96,.25,.82,.3,r.choice(bricks))
    box(0,.44,2.16,1.75,.98,.12,honey,.02)
    box(0,.75,.1,1.7,.8,.08,stone,.02)
    for k in range(3):
        rod((-.3+k*.05,.3+k*.12,.2+.06*(k==1)),(.32,.32+k*.1,.2+.06*(k==1)),.07,oak,7)
    old=kit.section
    kit.section=old+'Glow'
    for k in range(5):
        bead((k-2)*.12,.42,.34+.05*(k%2),.1,glass,1.7,5)
    kit.section=old
    beam(-.42,.42,1.35,.42,.42,1.35,.05,ink)
    rod((0,.42,1.35),(0,.42,1.0),.018,ink,5)
    turned(0,.42,.66,.36,[(0,.4),(.3,.62),(.8,.58),(.9,.66),(.8,.52)],['4a4650'],12)

def tiled_stove():
    box(0,.4,.2,1.5,.8,.3,stone,.03)
    box(0,.4,.95,1.3,.7,1.2,milk)
    box(0,.38,1.85,1.0,.56,.6,milk)
    for i in range(4):
        for k in range(4):
            c=[cobalt,aqua][(i+k)%2]
            box((i-1.5)*.32,.76,.5+k*.3,.3,.03,.28,c)
            box((i-1.5)*.32,.78,.5+k*.3,.12,.02,.12,milk,0,(0,pi/4,0))
    for i in range(3):
        for k in range(2):
            box((i-1)*.32,.67,1.72+k*.29,.3,.03,.27,amber if (i+k)%2 else cobalt)
    box(0,.4,1.56,1.42,.82,.09,aqua,.02)
    box(0,.38,2.19,1.14,.7,.1,aqua,.02)
    box(0,.8,.62,.5,.05,.42,ink)
    old=kit.section
    kit.section=old+'Glow'
    box(0,.83,.62,.34,.02,.22,glass)
    kit.section=old

def worktop(x,y,w,c):
    box(x,y,.44,w,.6,.76,c,.02)
    n=round(w/.62)
    for k in range(n):
        u=x+((k+.5)/n-.5)*w
        box(u,y+.31,.44,w/n-.08,.03,.6,tint(c,1.2))
        bead(u+.18,y+.35,.5,.03,brass)
    box(x,y,.86,w+.1,.68,.09,honey,.02)

# ---------------------------------------------------------------- ground floor
kit.section='Room0'
nx,ny=22,12
for i in range(nx):
    for k in range(ny):
        c=['c9774f','e6c896'][(i+k)%2]
        box(-6.44+(i+.5)*12.88/nx,-1.95+(k+.5)*7.2/ny,.03,12.88/nx-.014,7.2/ny-.014,.074,tint(c,r.uniform(.88,1.07)))
boards(0,-6.44,6.44,-5.26,-1.95)
sill(0)
stairs()
runner(-.05,2.9,.075,1.7,3.2,'366347')
# Window displays are low, so light passes over them.
for s,kinds in [(-1,[('stack',cobalt),('jug',amber)]),(1,[('bowl',clay),('vase',aqua)])]:
    with place((s*4.1,4.86,0)):
        box(0,0,.36,3.9,.56,.58,oak,.02)
        box(0,0,.68,4.0,.62,.07,honey,.015)
        box(0,.14,.86,3.9,.28,.3,wood)
        ware(kinds[0][0],-1.85,1.85,-.15,.715,kinds[0][1])
        ware(kinds[1][0],-1.85,1.85,.14,1.01,kinds[1][1],milk,.9)
# Island rack, both faces stocked.
for a,rows in [(0,[('stack',aqua),('jug',cobalt),('mug',clay)]),(pi,[('bowl',amber),('vase',moss),('stack',clay)])]:
    with place((-2.45,.1,0),pi/2):
        with place((0,0,0),a):
            rack(0,.24,2.7,rows,0,.46,.44)
with place((-2.45,.1,0),pi/2):
    for k in range(3):
        great_jar((k-1)*.92,0,1.47,.62,[cobalt,amber,aqua][k],[milk,clay,milk][k])
# Counter with the till, wrapping paper and a set being packed.
box(3.0,.4,.46,3.4,.62,.82,'366347',.02)
box(3.0,.4,.92,3.56,.76,.1,honey,.025)
for k in range(6):
    dish(1.6+k*.56,.7,.48,.21,milk,[cobalt,clay,amber][k%3],milk,0)
served(1.7,.45,.97,cobalt,.2)
stack(2.15,.42,.97,.19,7,amber)
box(2.85,.4,.985,.62,.46,.014,'ead3a0',0,(0,0,.12))
bowl(2.85,.4,.995,.17,aqua)
box(3.65,.38,1.02,.44,.34,.1,wood,.02)
for k in range(5):
    rod((3.5+k*.07,.38,1.07),(3.5+k*.07,.38,1.09),.032,gold,7)
box(4.2,.4,.985,.34,.44,.02,milk)
rod((4.36,.55,.97),(4.36,.55,1.05),.05,ink,7)
rod((4.36,.55,1.04),(4.44,.6,1.32),.013,milk,4)
stool(3.1,-.45)
# Stock behind the counter and in the pantry, back to back.
partition(3.3,-2.1,6.2,1.62)
rack(2.0,-1.8,2.7,[('dish',cobalt),('jug',moss),('bowl',clay)],0,.42,.5,('vase',aqua,milk))
rack(4.85,-1.8,2.7,[('stack',amber),('dish',clay),('mug',aqua)],0,.42,.5,('stack',clay))
rack(1.8,-2.44,2.7,[('jug',clay),('stack',cobalt),('bowl',amber)],pi,.44,.5,('jug',amber,cobalt))
rack(4.6,-2.44,2.5,[('stack',milk,aqua),('vase',cobalt),('stack',clay)],pi,.44,.5,('bowl',cobalt))
bracket(.32,-2.1,1.62,0,.3)
# Wall rack and a laid table for customers.
rack(6.05,3.05,2.6,[('jug',cobalt,amber),('dish',clay),('vase',aqua,milk)],pi/2,.44,.54,('stack',cobalt))
round_table(3.65,2.75,.82,cobalt)
for k in range(5):
    a=k*2*pi/5
    served(3.65+.52*cos(a),2.75+.52*sin(a),.88,[cobalt,clay][k%2],.18)
jug(3.65,2.75,.88,.42,amber,cobalt,12)
for x,y,h,c in [(5.95,1.25,1.05,aqua),(1.6,4.75,.95,clay),(-1.65,4.75,1.05,cobalt)]:
    great_jar(x,y,.07,h,c,amber if c==cobalt else milk,c==aqua)
# Pantry: crates packed in straw.
for x,z,n,lid in [(1.0,.07,0,True),(1.0,.68,3,False),(2.05,.07,3,False),(3.1,.07,0,True),(3.1,.68,2,False),(4.15,.07,3,False)]:
    crate(x,-4.78,z,.96,.74,.56,n,r.uniform(-.04,.04),lid)
for k in range(9):
    # Loose straw on the pantry floor.
    box(r.uniform(-2.2,3.8),r.uniform(-4.1,-3.0),.08,.36,.03,.02,tint(straw,r.uniform(.8,1.1)),0,(0,0,r.uniform(0,3)))
with place((W-.3,-3.55,0),pi/2):
    fireplace()
    great_jar(.55,.4,2.2,.5,cobalt)
    stack(-.35,.4,2.22,.2,6,clay)
table(-3.6,-4.72,2.4,.82)
crate(-3.95,-4.72,.93,.85,.58,.34,3)
stack(-3.1,-4.8,.93,.18,8,cobalt)
box(-2.72,-4.6,1.0,.3,.4,.14,straw,.05)
rod((-2.72,-4.62,1.09),(-2.72,-4.62,1.2),.09,'cea465',9)
for k in range(2):
    crate(-5.75,-4.72,.07+k*.55,.9,.76,.5,0 if not k else 3,0,not k)
# Straw bales under the high part of the stairs.
for k in range(2):
    box(-5.45,-1.65+k*.85,.35,1.1,.78,.56,straw,.05)
    for t in [-1,1]:
        box(-5.45+t*.3,-1.65+k*.85,.35,.05,.8,.58,oak)

# ---------------------------------------------------------------- first flat: a family of four
kit.section='Room1'
with place((0,0,3.2)):
    boards(1,-6.44,6.44,-5.26,5.26,'a5703f')
    sill(1)
    stairs()
    guard()
    wall_y(-2.82,-5.2,-.75)
    wall_y(-2.82,.75,5.2)
    bracket(-2.82,-.85,2.1,.3,0)
    # Hall: coats, a bench and boots.
    for y,c in [(2.0,clay),(2.5,cobalt),(3.0,moss),(-3.0,plum)]:
        beam(-2.9,y,1.72,-3.08,y,1.76,.05,brass)
        loft([[(-3.03+.1*q*cos(k*pi/4),y+.2*q*sin(k*pi/4),z) for k in range(8)] for z,q in [(.85,1.15),(1.4,.9),(1.68,.35)]],c)
    chest(-4.2,4.9,moss,pi)
    great_jar(-5.9,4.75,.07,.95,amber,cobalt,True)
    chest(-4.1,-4.88,clay,0,1.2)
    runner(-3.65,0,.075,1.05,3.0,cobalt)
    # Kitchen.
    with place((W-.3,-3.55,0),pi/2):
        fireplace()
        ware('jug',-.75,.75,.45,2.22,cobalt)
    worktop(3.1,-4.9,3.6,'a34a35')
    stack(1.65,-4.9,.905,.18,6,cobalt)
    bowl(2.2,-4.85,.905,.24,amber)
    for k in range(5):
        bead(2.2+.1*cos(k*1.26),-4.85+.1*sin(k*1.26),1.03,.075,'c0392b' if k%2 else moss)
    box(2.95,-4.88,.93,.6,.36,.04,oak,.01)
    box(2.95,-4.88,.99,.36,.16,.12,'d99a55',.05)
    jug(3.6,-4.95,.905,.36,moss)
    rod((4.35,-4.88,.9),(4.35,-4.88,1.08),.2,'8a6a52',12)
    rod((4.35,-4.88,1.08),(4.35,-4.88,1.1),.16,'c05a3a',12)
    rack(-2.5,-3.6,2.3,[('stack',amber),('jug',clay),('mug',cobalt)],-pi/2,.42,.5,('bowl',moss))
    round_rug(.9,-2.35,1.75,[clay,amber,milk,clay])
    table(.9,-2.35,2.0,1.1)
    box(.9,-2.35,.927,.5,1.12,.014,milk)
    for s in [-1,1]:
        for t in [-1,1]:
            stool(.9+s*.52,-2.35+t*.98)
            served(.9+s*.55,-2.35+t*.32,.93,cobalt if s>0 else clay)
            mug(.9+s*.85,-2.35+t*.36,.93,amber,.13)
    bowl(.9,-2.35,.935,.22,moss)
    # Low screens separate two sleeping rooms.
    partition(-1.55,1.35,2.3,1.25)
    partition(3.75,1.35,5.1,1.25)
    bracket(1.3,1.35,1.25,0,.3)
    for k in range(6):
        jug(2.0+k*.75,1.35,1.34,.3,glaze[k],milk if k!=6 else cobalt)
    wall_y(1.32,3.2,5.2,1.25)
    # Children.
    bed(-2.12,4.1,.92,1.95,[amber,clay,milk])
    bed(.72,4.1,.92,1.95,[aqua,milk,cobalt])
    box(-.7,4.85,.32,1.0,.5,.5,'a34a35',.03)
    for k in range(3):
        box(-.98+k*.24,4.85,.66,.18,.18,.18,glaze[k],0,(0,0,k*.5))
    round_rug(-.7,2.75,.85,[moss,milk,amber])
    # Rocking horse and blocks.
    with place((-1.35,2.4,0),.5):
        for s in [-1,1]:
            line([(-.42,s*.13,.2),(-.2,s*.13,.1),(.2,s*.13,.1),(.42,s*.13,.2)],.03,clay)
            for t in [-1,1]:
                rod((t*.2,s*.12,.12),(t*.15,s*.08,.45),.035,oak,6)
        box(0,0,.5,.52,.2,.2,honey,.05)
        beam(.2,0,.55,.36,0,.82,.13,honey)
        box(.43,0,.84,.24,.12,.13,honey,.03)
        box(-.02,0,.61,.22,.22,.04,clay)
    for k in range(4):
        box(-.55+.21*k,2.75+.13*(-1)**k,.17,.15,.15,.15,glaze[k+1],0,(0,0,k))
    # Parents.
    bed(3.6,4.05,1.7,2.05,[cobalt,milk,clay,amber])
    runner(3.6,2.35,.075,2.0,.9,moss)
    with place((6.0,3.3,0),pi/2):
        box(0,0,.95,1.5,.56,1.76,'366347',.03)
        box(0,0,1.86,1.62,.66,.12,honey,.03)
        for s in [-1,1]:
            box(s*.37,.29,.95,.66,.04,1.5,'53854f')
            dish(s*.37,.3,1.2,.2,milk,cobalt,amber)
        great_jar(.35,0,1.92,.42,clay)
        crate(-.35,0,1.92,.6,.45,.3,0,0,True)
    for x in [2.35,4.85]:
        box(x,4.85,.32,.45,.45,.5,oak,.03)
    vase(2.35,4.85,.57,.36,cobalt)
    bouquet(2.35,4.85,.92,.17,9)
    rod((4.85,4.85,.57),(4.85,4.85,.61),.1,brass,9)
    rod((4.85,4.85,.61),(4.85,4.85,.8),.035,milk,7)

# ---------------------------------------------------------------- second flat: the plate painter, a grandmother, an apprentice
kit.section='Room2'
with place((0,0,6.4)):
    boards(2,-6.44,6.44,-5.26,5.26,'8c6a4c')
    sill(2)
    guard()
    wall_y(-2.82,-5.2,-1.6)
    bracket(-2.82,-1.7,2.1,.3,0)
    # Apprentice under the front window beside the stairwell.
    bed(-5.7,4.02,.95,2.0,[moss,amber,moss,clay])
    chest(-4.35,4.9,cobalt,pi)
    box(-5.7,2.78,.09,.9,.36,.03,clay)
    # Landing corner: clay in tubs and a plant.
    great_jar(-5.9,-4.75,.07,.95,clay,milk,True)
    for k in range(2):
        rod((-4.9+k*.85,-4.8,.07),(-4.9+k*.85,-4.8,.52),.33,oak,14,.37)
        rod((-4.9+k*.85,-4.8,.36),(-4.9+k*.85,-4.8,.42),.375,brass,14)
        bead(-4.9+k*.85,-4.8,.5,.3,['b9774f','d8c7ab'][k],.6,9)
    # Painter's workshop.
    table(1.0,4.72,4.2,.82)
    for k in range(5):
        x=-.7+k*.68
        served(x,4.6+.05*(-1)**k,.93,glaze[k],.21)
        for q in range(5):
            a=q*2*pi/5
            rod((x+.1*cos(a),4.6+.05*(-1)**k+.1*sin(a),.955),(x+.1*cos(a),4.6+.05*(-1)**k+.1*sin(a),.966),.026,glaze[(k+2)%5],5)
    for k in range(6):
        rod((-.85+k*.2,5.0,.92),(-.85+k*.2,5.0,1.02),.07,milk,8)
        rod((-.85+k*.2,5.0,1.02),(-.85+k*.2,5.0,1.026),.058,glaze[k],8)
    vase(.75,4.98,.92,.26,clay)
    for k in range(5):
        rod((.75,4.98,1.1),(.75+.09*cos(k*1.3),4.98+.09*sin(k*1.3),1.42),.012,honey,4,.02)
    jug(2.75,4.8,.92,.5,milk,cobalt,14)
    stool(.2,3.85)
    stool(2.2,3.85)
    # Banding wheel with an unfinished vase.
    with place((4.1,4.6,0)):
        for a in range(3):
            beam(0,0,.6,.34*cos(a*2.1),.34*sin(a*2.1),.08,.07)
        rod((0,0,.5),(0,0,.86),.06,ink)
        rod((0,0,.86),(0,0,.91),.34,oak,16)
        vase(0,0,.91,.62,milk,cobalt,14)
    rack(6.03,3.45,2.9,[('stack',milk,clay),('dish',cobalt),('dish',amber),('jug',milk,aqua)],pi/2,.46,.45,('vase',milk,cobalt))
    box(1.0,3.75,.074,4.4,1.1,.014,'cdb88f')
    for k in range(9):
        # Paint drips on the floor cloth.
        x,y=r.uniform(-.9,2.9),r.uniform(3.35,4.15)
        rod((x,y,.08),(x,y,.085),r.uniform(.04,.09),glaze[k%6],7)
    bracket(3.35,4.95,0,0,-.3)
    # Shared table and rug.
    round_rug(.6,.55,1.75,[cobalt,milk,aqua,milk,cobalt])
    round_table(.6,.55,.74)
    for k in range(3):
        a=k*2*pi/3+.5
        served(.6+.44*cos(a),.55+.44*sin(a),.863,[amber,moss,clay][k],.17)
        stool(.6+1.12*cos(a),.55+1.12*sin(a))
    # Teapot.
    turned(.6,.55,.863,.26,[(0,.3),(.35,.5),(.7,.36),(.78,.2)],[aqua,milk,aqua],10)
    bead(.6,.55,1.09,.035,amber)
    rod((.7,.55,.94),(.83,.55,1.04),.03,aqua,6,.018)
    # Grandmother keeps the warm corner by the tiled stove.
    with place((W-.3,-3.55,0),pi/2):
        tiled_stove()
        jug(-.2,.38,2.24,.36,clay)
        bowl(.25,.38,2.24,.16,amber)
    bed(3.1,-4.62,1.0,2.05,[plum,milk,amber,clay],pi/2)
    armchair(4.55,-1.0,plum,2.5)
    round_rug(4.2,-1.55,.95,[amber,plum,milk])
    with place((3.45,-.75,0)):
        rod((0,0,.07),(0,0,.36),.2,'cea465',10,.26)
        for k,c in enumerate([clay,cobalt,milk]):
            bead(.11*cos(k*2.1),.11*sin(k*2.1),.42,.11,c)
    chest(6.0,-1.35,moss,pi/2)
    # Kitchen corner.
    worktop(6.0-.02,.85,.6,'4c7c52')
    with place((5.98,.85,0),pi/2):
        worktop(0,0,1.5,'4c7c52')
        stack(-.45,0,.905,.17,6,clay)
        jug(.1,0,.905,.34,cobalt)
        bowl(.5,0,.905,.17,moss)
    # The painter sleeps behind a folding screen.
    bed(-1.95,-4.1,1.15,2.05,[aqua,cobalt,milk],pi)
    for k in range(4):
        with place((-.55+.5*k*.96,-2.72+.1*(k%2),0),.38*(-1)**k):
            box(0,0,.68,.5,.05,1.2,milk)
            for h in [.1,1.28]:
                box(0,0,h,.54,.08,.08,wood)
            for s in [-1,1]:
                box(s*.25,0,.7,.05,.08,1.26,wood)
            for s in [-1,1]:
                rod((0,s*.03,.75),(0,s*.045,.75),.15,[cobalt,clay][k%2],10)
                rod((0,s*.04,.75),(0,s*.055,.75),.07,amber,8)
    # Books and pattern rolls on a low case along the rear wall.
    box(.3,-4.95,.42,2.0,.42,.7,oak,.02)
    box(.3,-4.95,.8,2.1,.5,.07,honey,.015)
    for k in range(9):
        box(-.55+k*.1,-4.95,1.0,.085,.3,.32-.05*(k%3),glaze[k%6])
    for k in range(4):
        rod((.55+k*.16,-5.1,.9),(.55+k*.16,-4.75,.9),.07,milk if k%2 else straw,8)
    great_jar(1.55,-4.85,.07,.9,aqua,milk,True)

# ---------------------------------------------------------------- street and yard
kit.section='Yard'
for j in range(7):
    n=17
    for i in range(n):
        x=(i-8)*.88+(j%2)*.42
        box(x,D+.5+j*.487,.045,.87,.479,.107,tint('b8a98f',r.uniform(.74,1.12)))
# Threshold mosaic made of broken plates.
for ring in range(1,7):
    n=ring*5
    for k in range(n):
        a=pi*(k+.5)/n
        if ring<6 or k%2==0:
            box(ring*.24*cos(a),D+.86+ring*.24*sin(a),.105,.2,.2,.02,
                [amber,cobalt,milk,aqua,cobalt,clay][ring-1] if (k+ring)%4 else milk,0,(0,0,a))
for s in [-1,1]:
    great_jar(s*6.75,D+.95,.09,1.25,cobalt if s>0 else clay,milk,True)
    great_jar(s*2.42,D+.72,.09,.72,amber if s>0 else aqua,cobalt if s>0 else milk,True)
for s in [-1,1]:
    for j in range(12):
        box(s*(W+.55),-4.9+j*.9,.04,.9,.88,.1,tint(stone,r.uniform(.72,1.1)))
with place((0,-D-1.6,0)):
    for j in range(6):
        for i in range(16):
            box((i-7.5)*.88,1.3-j*.52,.04,.868,.508,.1,tint('ab9a80',r.uniform(.74,1.1)))
    # Low fence, open in the middle for carts.
    for s in [-1,1]:
        for k in range(4):
            box(s*(3.1+k*1.25),-1.42,.5,.14,.14,.95,oak)
        for h in [.38,.76]:
            box(s*4.97,-1.42,h,3.8,.07,.13,honey)
        for k in range(3):
            box(s*6.9,.9-k*1.1,.5,.14,.14,.95,oak)
        for h in [.38,.76]:
            box(s*6.9,-.25,h,.07,2.4,.13,honey)
        for k in range(4):
            # Jars dry upside down on the fence posts.
            turned(s*(3.1+k*1.25),-1.42,1.42,.42,[(0,.2),(-.12,.18),(-.4,.42),(-.7,.38),(-1,.3)],[glaze[(k+3*(s>0))%6],milk],9)
            mesh([(s*(3.1+k*1.25)+.084*cos(q*pi/4),-1.42+.084*sin(q*pi/4),1.42) for q in range(8)],[tuple(range(8))],clay,False)
    # Large storage jars.
    for k in range(5):
        great_jar(-6.15+k*.93,.72,.09,[1.2,.95,1.3,1.0,1.15][k],[aqua,clay,moss,amber,cobalt][k],[milk,amber,milk,cobalt,amber][k])
    # Crates waiting for the shop.
    for x,y,z,n,lid in [(1.75,.75,.09,0,True),(1.75,.75,.7,3,False),(2.8,.7,.09,3,False),(-1.95,-.55,.09,2,False)]:
        crate(x,y,z,.98,.78,.56,n,r.uniform(-.1,.1),lid)
    # Handcart loaded with straw and pots.
    with place((4.9,-.15,0),.12):
        box(0,0,.72,2.1,1.05,.1,oak,.02)
        for s in [-1,1]:
            box(0,s*.53,.92,2.1,.06,.3,honey)
            box(s*1.04,0,.92,.06,1.05,.3,honey)
            beam(.9,s*.42,.72,2.0,s*.36,.82,.08)
            line([(-.15+.5*cos(k*pi/7),s*.68,.55+.5*sin(k*pi/7)) for k in range(15)],.05,wood,6)
            for k in range(4):
                a=k*pi/4
                rod((-.15-.47*cos(a),s*.68,.55-.47*sin(a)),(-.15+.47*cos(a),s*.68,.55+.47*sin(a)),.03,honey,5)
            rod((-.15,s*.6,.55),(-.15,s*.78,.55),.1,ink,9)
        rod((-.15,-.7,.55),(-.15,.7,.55),.045,ink,7)
        box(.85,0,.36,.09,.09,.65,wood)
        box(0,0,.9,1.95,.95,.26,straw,.05)
        for k in range(18):
            box(r.uniform(-.85,.85),r.uniform(-.4,.4),1.05,.34,.025,.02,tint(straw,r.uniform(.8,1.2)),0,(0,r.uniform(-.3,.3),r.uniform(0,3)))
        for k in range(4):
            jug(-.72+k*.48,.18*(-1)**k,.98,.56,[cobalt,clay,milk,moss][k],[milk,milk,cobalt,amber][k],10,k)
        stack(.2,.3,1.03,.2,6,aqua)
    # Yard lantern.
    box(-1.55,.9,1.4,.15,.15,2.7,wood)
    beam(-1.55,.9,2.7,-1.55,.4,2.7,.08,ink)
    lantern(-1.55,.45,2.14)
kit.export('crockery-shop.blend','crockery_shop.glb')
