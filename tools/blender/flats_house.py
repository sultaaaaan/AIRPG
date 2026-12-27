"""House 0004 with four flats. Metres, local +Y towards the street."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import building_parts as kit
from building_parts import *

kit.begin(4)
W, D = 6.6, 5.4
ENTRY = .79
milk, straw, dark, coral = 'f4e6c8', 'dfb95c', '3a2620', 'd9705a'
navy, sky, moss, plum, sun, rosy = '2f4f86', '6fa9b8', '5d8a4a', '7d466f', 'e8b13c', 'd98a94'
mint, pale = 'a9cf98', 'cbe3b6'
saffrons = ['eba24a','e8974c','f0ae58','e58c4a']
roses = ['dc8878','d67c74','e2957f','cf7470']
bricks = ['b06a50','bd7a5a','a35c47','c78c68']
# Every flat keeps one colour: shutters, letter box, cupboard door, mat and inner door.
FAMILY, FISHER, MUSIC, HERBS = sun, navy, plum, moss
FLATS = [FAMILY,FISHER,MUSIC,HERBS]
quilts = {FAMILY:[sun,coral,milk],FISHER:[navy,milk,sky],MUSIC:[plum,rosy,straw],HERBS:[moss,milk,'a5b65c']}

def slope(y):
    return 12.84-3.24*abs(y)/D

# ---------------------------------------------------------------- small shapes
# Lighter versions of the shared helpers: this house has many windows and flowers.
def bead(x,y,z,rad,c,ratio=1,n=6):
    kit.bead(x,y,z,rad,c,ratio,min(n,5) if rad<.12 else n)

def rod(a,b,t,c,n=8,end=None):
    kit.rod(a,b,t,c,min(n,5) if max(t,end or 0)<.045 else n,end)

def slim_arc(x,y,z,a,h,c,t=.075,n=12):
    # Square section without inner caps.
    loft([[(x+(a+u)*cos(pi*k/n),y+v,z+(h+u)*sin(pi*k/n)) for u,v in [(-t,-t),(t,-t),(t,t),(-t,t)]] for k in range(n+1)],c)
kit.arc=slim_arc

def bouquet(x,y,z,rad=.28,count=14):
    for k in range(max(3,round(count*.68))):
        a=k*2.4+r.uniform(-.4,.4)
        q=rad*sqrt((k+.4)/count)
        u,v,h=x+q*cos(a),y+q*sin(a),z+rad*r.uniform(.2,1.05)
        t=rad*r.uniform(.3,.46)
        rings=[[(u+f*t*cos(e*2*pi/5+a),v+f*t*sin(e*2*pi/5+a),h+t*w) for e in range(5)] for w,f in [(-.9,.45),(0,1),(.85,.5)]]
        mesh([p for ring in rings for p in ring],[(i*5+e,i*5+(e+1)%5,i*5+5+(e+1)%5,i*5+5+e) for i in range(2) for e in range(5)]+[tuple(range(10,15))],r.choice(leaves))
        if k%3==0:
            rod((u,v,h+t*.7),(u,v,h+t*1.25),t*.5,r.choice(["ffbe3d","fb7f67","f8d893","d9606a"]),4,t*.3)

def tube(path,rads,c,n=8):
    path=[Vector(p) for p in path]
    rings=[]
    for i,(p,t) in enumerate(zip(path,rads)):
        v=(path[min(i+1,len(path)-1)]-path[max(i-1,0)]).normalized()
        q=v.cross(Vector((1,0,0)) if abs(v.x)<.9 else Vector((0,0,1))).normalized()
        s=v.cross(q)
        rings.append([p+(q*cos(2*pi*k/n)+s*sin(2*pi*k/n))*t for k in range(n)])
    loft(rings,c)

def turned(x,y,z,s,prof,c,n=10):
    loft([[(x+s*a*cos(2*pi*k/n),y+s*a*sin(2*pi*k/n),z+s*h) for k in range(n)] for h,a in prof],c)

VASE=[(0,.24),(.3,.4),(.55,.42),(.75,.3),(.88,.17),(1,.24)]
def vase(x,y,z,h,c,c2=milk):
    turned(x,y,z,h,VASE,c)
    rod((x,y,z+h*.36),(x,y,z+h*.5),h*.425,c2,10)

def bowl(x,y,z,t,c,fill=milk):
    rod((x,y,z),(x,y,z+t*.55),t*.5,c,9,t)
    rod((x,y,z+t*.55),(x,y,z+t*.58),t*.84,fill,9)

def plate(x,y,z,c,t=.17):
    rod((x,y,z),(x,y,z+.025),t*.75,c,12,t)
    rod((x,y,z+.022),(x,y,z+.031),t*.7,milk,12)

def mug(x,y,z,c):
    rod((x,y,z),(x,y,z+.13),.055,c,7)
    rod((x,y,z+.13),(x,y,z+.134),.042,dark,7)

def cat(x,y,z,c,angle=0,asleep=False,s=1.0):
    # Looks towards local +Y.
    with place((x,y,z),angle):
        if asleep:
            loft([[(s*a*cos(k*pi/5),s*a*.8*sin(k*pi/5),s*h) for k in range(10)] for h,a in [(0,.2),(.08,.25),(.17,.18),(.21,.07)]],c)
            hy,hz=.17,.13
            tube([(-s*.2,-s*.08,.05),(-s*.26,s*.08,.05),(-s*.14,s*.24,.05)],[.045*s,.04*s,.025*s],tint(c,.8),6)
        else:
            tube([(0,-.09*s,0),(0,-.07*s,.13*s),(0,.02*s,.3*s),(0,.05*s,.38*s)],[.15*s,.17*s,.12*s,.07*s],c,8)
            for q in [-1,1]:
                rod((q*.06*s,.1*s,0),(q*.05*s,.06*s,.24*s),.035*s,tint(c,1.1),5)
            hy,hz=.09,.46
            tube([(0,-.2*s,.04),(.16*s,-.28*s,.05),(.26*s,-.18*s,.14*s)],[.04*s,.04*s,.025*s],tint(c,.8),6)
        bead(0,hy*s,hz*s,.11*s,c,.95,8)
        for q in [-1,1]:
            rod((q*.06*s,hy*s,(hz+.07)*s),(q*.075*s,hy*s,(hz+.18)*s),.042*s,c,4,.005)
            bead(q*.04*s,(hy+.095)*s,(hz+.015)*s,.016*s,'e8d34a' if not asleep else dark,1,5)
        bead(0,(hy+.1)*s,(hz-.03)*s,.03*s,milk,.8,5)

def fish(x,y,z,l,c,angle=0,up=False):
    # Flat fish in the XZ plane, head right or head up.
    with place((x,y,z),angle):
        pts=[(l*.5*cos(k*pi/6),l*.19*sin(k*pi/6)) for k in range(12)]
        tail=[(-l*.4,0),(-l*.68,l*.17),(-l*.6,0),(-l*.68,-l*.17)]
        eye=(l*.33,l*.05)
        turn=(lambda p:(-p[1],p[0])) if up else (lambda p:p)
        poly_xz([turn(p) for p in pts],0,l*.13,c)
        poly_xz([turn(p) for p in tail],0,l*.06,tint(c,.8))
        for t in [-1,1]:
            u,v=turn(eye)
            box(u,t*l*.07,v,l*.07,l*.02,l*.07,milk)
            u,v=turn((l*.12,0))
            box(u,t*l*.068,v,l*(.26 if up else .03),l*.02,l*(.03 if up else .26),tint(c,1.35))

def basket(x,y,z,t,c=None,h=.4):
    for k in range(3):
        rod((x,y,z+k*h/3),(x,y,z+(k+.96)*h/3),t*(.82+.06*k),'cea465' if k%2 else 'a97f45',11,t*(.88+.06*k))
    for k in range(6 if c else 0):
        a=k*2*pi/5
        q=0 if k==5 else t*.52
        bead(x+q*cos(a),y+q*sin(a),z+h*(1.02+.2*(k==5)),t*.4,tint(c,r.uniform(.85,1.15)),1,6)

def barrel(x,y,z,t,h,c=oak,top=None):
    loft([[(x+a*cos(k*pi/7),y+a*sin(k*pi/7),z+h*v) for k in range(14)] for v,a in [(0,t*.84),(.3,t),(.7,t),(1,t*.86)]],c)
    for v in [.16,.8]:
        rod((x,y,z+h*v),(x,y,z+h*(v+.08)),t*.97,ink,14)
    if top:
        rod((x,y,z+h),(x,y,z+h+.015),t*.75,top,14)

def tub(x,y,z,t,h,c=oak,seed=0):
    # Flower tub for street, balcony and yard.
    rod((x,y,z),(x,y,z+h),t*.8,c,10,t)
    rod((x,y,z+h*.62),(x,y,z+h*.8),t*.99,brass,10)
    bouquet(x,y,z+h*.85,t*1.05,int(16+t*20))

SHIRT=[(-.2,0),(-.5,-.16),(-.42,-.4),(-.26,-.3),(-.27,-.8),(.27,-.8),(.26,-.3),(.42,-.4),(.5,-.16),(.2,0)]
LEGS=[(-.25,0),(-.3,-.95),(-.06,-.95),(0,-.35),(.06,-.95),(.3,-.95),(.25,0)]
DRESS=[(-.16,0),(-.36,-.14),(-.3,-.32),(-.18,-.3),(-.42,-.98),(.42,-.98),(.18,-.3),(.3,-.32),(.36,-.14),(.16,0)]
SOCK=[(-.07,0),(-.07,-.3),(-.2,-.42),(-.14,-.5),(.07,-.42),(.07,0)]
def garment(kind,x,y,z,c,s=1.0):
    with place((x,y,z)):
        if kind=='sheet':
            for k in range(5):
                box((k-2)*.24*s,.03*(-1)**k,-.55*s,.245*s,.035,1.1*s,tint(c,1+.06*(-1)**k))
            for v in [.14,.24]:
                box(0,.005,-1.1*s+v,1.19*s,.105,.05,coral if c==milk else milk)
            return
        for q in ([-1,1] if kind=='sock' else [0]):
            poly=[(q*.13*s+u*s,v*s) for u,v in {'shirt':SHIRT,'legs':LEGS,'dress':DRESS,'sock':SOCK}[kind]]
            poly_xz(poly,0,.05,c)
        if kind=='shirt':
            box(0,.03,-.42*s,.04,.02,.7*s,milk if c!=milk else navy)
        if kind=='dress':
            box(0,0,-.3*s,.38*s,.07,.06,milk if c!=milk else coral)
        for q in [-1,1]:
            box(q*.15*s,0,.01,.03,.07,.12,honey)

def wash(a,b,items,sag=.18,s=1.0):
    # Line between two points with washing; items are (kind, colour).
    a,b=Vector(a),Vector(b)
    n=len(items)
    def at(t):
        return a.lerp(b,t)-Vector((0,0,sag*4*t*(1-t)))
    line([at(k/8) for k in range(9)],.016,milk,4)
    d=b-a
    for k,(kind,c) in enumerate(items):
        p=at((k+.7)/(n+.4))
        with place(p,atan2(d.y,d.x)):
            garment(kind,0,0,0,c,s)

# ---------------------------------------------------------------- shell
def elevation(length,j,holes,posts,skip=0):
    # holes: (x, w, h, base, shutters colour or None, glazed)
    z=3.2*j
    paint=pale if j else mint
    cut=[(x,z+q,w,h) for x,w,h,q,c,g in holes]
    if skip:
        for s in [-1,1]:
            mid=s*(length/2+skip)/2
            with place((mid,0,0)):
                pierced_wall(length/2-skip,-.15,.3,z,z+3.2,[(x-mid,q,w,h) for x,q,w,h in cut if x*s>0],paint)
    else:
        pierced_wall(length,-.15,.3,z,z+3.2,cut,paint)
    if not j:
        for row in range(3):
            n=round(length/.88)+row%2
            for i in range(n):
                x=length*((i+.5)/n-.5)
                if abs(x)>skip+.4 or not skip:
                    box(x,.05,.15+row*.275,length/n-.018,.23,.266,tint('b9ad98',r.uniform(.78,1.12)))
    for x,w,h,q,c,g in holes:
        if not g:
            continue
        kit.blue=c or navy
        kit.sea=milk
        window(x,.05,z+q,w,h,False,bool(c))
    for q,t,c in [(z+3.05,.24,wood),(z+(.12 if j else .9),.17,oak)]:
        if skip and q<2:
            continue
        box(0,.11,q,length+.1,.25,t,c,.02)
    for x in posts:
        box(x,.11,z+1.6,.21,.25,3.16,wood,.022)
        for s in [-1,1]:
            if abs(x+s*.6)<length/2 and abs(x+s*.6)>skip:
                beam(x,.12,z+2.36,x+s*.62,.12,z+2.97,.13)

def flowerbox(x,z,w,c,count=5):
    box(x,.36,z,w,.36,.3,c,.02)
    for s in [-1,1]:
        beam(x+s*w*.4,.06,z-.42,x+s*w*.4,.42,z-.14,.07)
    for k in range(count):
        bouquet(x+(k-(count-1)/2)*w/(count+.2),.38,z+.14,.2,9)

def ledge(x,z,w):
    box(x,.27,z,w,.34,.09,honey,.015)

def balcony(x,z,w,depth,c,pots):
    box(x,depth/2+.05,z,w,depth,.14,oak,.02)
    for k in range(round(w/.3)):
        box(x-w/2+(k+.5)*w/round(w/.3),depth/2+.06,z+.08,w/round(w/.3)-.02,depth-.02,.03,honey)
    n=max(2,round(w/1.6)+1)
    for k in range(n):
        u=x+(k/(n-1)-.5)*(w-.3)
        beam(u,.05,z-.85,u,depth-.12,z-.08,.14)
        beam(u,.1,z-.14,u,depth,z-.14,.13)
    for y0,x0,x1,y1 in [(depth,x-w/2,x+w/2,depth),(.12,x-w/2,x-w/2,depth),(.12,x+w/2,x+w/2,depth)]:
        beam(x0,y0,z+.98,x1,y1,z+.98,.11,c)
        beam(x0,y0,z+.2,x1,y1,z+.2,.08,oak)
        l=sqrt((x1-x0)**2+(y1-y0)**2)
        m=max(2,round(l/.24))
        for k in range(m):
            t=(k+.5)/m
            u,v=x0+(x1-x0)*t,y0+(y1-y0)*t
            box(u,v,z+.58,.13 if x1-x0>.1 else .04,.04 if x1-x0>.1 else .13,.74,c if k%2 else milk)
    for s in [-1,1]:
        box(x+s*w/2,depth,z+.6,.14,.14,1.14,wood,.02)
        bead(x+s*w/2,depth,z+1.25,.09,brass)
    for u in pots:
        bouquet(u,depth+.03,z+.95,.24,14)

side=[(-3.7,1.18,1.7),(-1.4,1.18,1.7),(1.4,1.18,1.7),(3.7,1.18,1.7)]
for j in range(3):
    kit.section='Exterior%d'%j
    front,rear=[(None,None),(FAMILY,FISHER),(MUSIC,HERBS)][j]
    # ---- yard side
    with place((0,-D,0),pi):
        if j:
            holes=[(s*x,1.26,1.78,.8,rear,True) for s in [-1,1] for x in (1.65,4.95)]
            elevation(2*W,j,holes,[-6.48,-3.3,0,3.3,6.48])
            for x in (-4.95,1.65):
                flowerbox(x,3.2*j+.52,1.7,rear)
        else:
            elevation(2*W,0,[(s*x,1.26,1.72,.98,None,True) for s in [-1,1] for x in (2.4,4.95)],[-6.48,-3.68,-1.0,1.0,3.68,6.48])
            # Closed yard door, decorative.
            box(0,.12,1.3,1.8,.12,2.6,wood)
            for k in range(7):
                box((k-3)*.235,.2,1.27,.222,.07,2.38,coral,.01)
            for h in [.42,2.1]:
                box(0,.25,h,1.6,.04,.12,ink)
            rod((.55,.25,1.2),(.55,.32,1.2),.07,brass,10)
            box(0,.45,.09,2.1,.8,.16,stone,.02)
            for k in range(6):
                bead(.05*(k-2.5),.29,1.72+.03*abs(k-2.5),.085,[moss,rosy][k%2],1,6)
        if j==1:
            # Fish drying under the fisher's windows.
            for s in [-1,1]:
                beam(s*1.05-1.6,.1,3.98,s*1.05-1.6,.75,3.98,.08)
            rod((-2.75,.72,4.0),(-.45,.72,4.0),.03,honey,6)
            for k in range(6):
                rod((-2.55+k*.38,.72,3.98),(-2.55+k*.38,.72,3.86),.01,milk,4)
                fish(-2.55+k*.38,.72,3.6,.42,[sky,'8fa3ad',coral][k%3],0,True)
    # ---- side walls
    for s in [-1,1]:
        with place((s*W,0,0),-s*pi/2):
            holes=[(x,w,h,.8 if j else .98,None,True) for x,w,h in side]
            elevation(2*D,j,holes,[-5.28,-2.55,0,2.55,5.28])
            if not j:
                continue
            # Street half belongs to the front flat, yard half to the rear one.
            for x in [-3.7,-1.4,1.4,3.7]:
                c=front if x*s<0 else rear
                if s>0 or x*s<0:
                    if (x<0)==(j==1):
                        flowerbox(x,3.2*j+.52,1.5,c,4)
                    else:
                        ledge(x,3.2*j+.68,1.6)
                        box(x,.46,3.2*j+.57,1.6,.03,.16,c)
            if s>0:
                if j==1:
                    cat(1.9,.3,3.93,'3b3436',.3)
                    fish(2.55,.3,5.3,1.25,navy)
                    box(2.55,.18,5.3,.12,.24,.12,brass)
                else:
                    cat(-3.4,.3,7.13,'d9873f',-.4)
                    cat(-3.95,.3,7.13,milk,0,True)
                    # Bunches of herbs dry between the herbalist's windows.
                    rod((.75,.42,9.02-.3),(4.35,.42,8.72),.03,honey,6)
                    for k in range(9):
                        x=.95+k*.4
                        rod((x,.42,8.7),(x,.42,8.5),.012,honey,4)
                        rod((x,.42,8.55),(x,.42,8.2),.045,r.choice([moss,'8aa04a',plum,'a8a35a']),6,.13)
            else:
                # Climbing roses on the stair side.
                for k in range(4):
                    x=(k-1.5)*.42+(-2.55 if j==1 else -2.3)
                    line([(x-.2+.12*(-1)**q,.3,3.2*(j-1)+(.4 if j==1 else 1.2)+q*.62) for q in range(6 if j==1 else 4)],.035,'6b5a34',5)
                for k in range(17 if j==1 else 9):
                    x=-2.5+r.uniform(-.75,.75)
                    z=r.uniform(.5,4.6) if j==1 else r.uniform(4.6,6.6)
                    bouquet(x,.3,z,.27,5)
    # ---- street
    with place((0,D,0)):
        if j==0:
            elevation(2*W,0,[(s*x,1.2,1.72,.98,None,True) for s in [-1,1] for x in (3.45,5.3)],[-6.48,-2.72,2.72,6.48],ENTRY)
            box(0,-.15,2.85,2*ENTRY,.3,.7,mint)
            for s in [-1,1]:
                box(s*(ENTRY+.1),.09,1.32,.2,.42,2.64,wood,.024)
                box(s*(ENTRY+.1),.14,.27,.3,.5,.54,stone,.03)
                # Door leaves folded back against the wall, each with a heart.
                for k in range(4):
                    box(s*(1.09+k*.2),.27,1.27,.192,.09,2.3,coral,.012)
                for z in [.42,2.06]:
                    box(s*1.39,.335,z,.78,.05,.11,ink)
                for q in [-1,1]:
                    bead(s*1.39+q*.075,.33,1.63,.1,milk,1,8)
                poly_xz([(s*1.39-.165,1.58),(s*1.39,1.36),(s*1.39+.165,1.58)],.37,.06,milk)
                box(s*1.39,.33,1.02,.5,.04,.32,sun)
            beam(1.95,.05,2.74,1.95,.62,2.74,.08,ink)
            lantern(1.95,.62,2.18)
            # Shallow tiled hood on brackets.
            for s in [-1,1]:
                beam(s*1.12,.1,2.35,s*1.12,.84,3.0,.12)
                beam(s*1.12,.1,2.98,s*1.12,.9,2.86,.12)
            for q in range(3):
                for k in range(8):
                    c=r.choice(saffrons if q else roses)
                    box((k-3.5+.25*(q%2))*.33,.2+q*.29,3.13-q*.1,.315,.36,.06,c,0,(-.33,0,0))
            box(0,.34,.075,1.9,.86,.09,stone,.014)
            # Letter boxes, one colour for each flat.
            box(2.36,.13,1.62,.12,.1,1.5,wood)
            for k,c in enumerate(FLATS):
                u,z=2.15+.43*(k%2),1.3+.56*(k//2)
                box(u,.3,z,.37,.27,.36,c,.02)
                box(u,.31,z+.21,.43,.35,.07,tint(c,.7),.01)
                box(u,.445,z+.07,.23,.02,.045,dark)
                rod((u,.44,z-.07),(u,.46,z-.07),.045,brass,8)
            box(2.6,.47,1.96,.17,.12,.2,milk,0,(0,.25,0))
            # Notice board on the other side.
            box(-2.32,.12,1.72,.95,.09,.95,oak,.02)
            for u,z,c in [(-2.55,1.95,milk),(-2.2,1.9,sun),(-2.5,1.52,rosy),(-2.12,1.5,milk),(-1.99,1.95,sky)]:
                box(u,.18,z,.22,.02,.28,c,0,(0,r.uniform(-.1,.1),0))
                bead(u,.2,z+.11,.02,red,1,5)
        else:
            if j==1:
                holes=[(-3.9,1.7,2.1,.55,None,False),(-.95,1.26,1.78,.8,front,True),(1.85,1.15,2.45,.12,front,True),(4.75,1.26,1.78,.8,front,True)]
                posts=[-6.48,.35,3.25,6.48]
            else:
                holes=[(-3.9,1.7,2.1,.55,None,False),(-.4,1.15,2.4,.12,front,True),(2.35,1.26,1.72,.8,front,True),(5.1,1.26,1.72,.8,front,True)]
                posts=[-6.48,1.0,3.72,6.48]
            elevation(2*W,j,holes,posts)
            # Bay window: this storey of the two-storey oriel.
            z=3.2*j
            top=3.2 if j==1 else 3.75
            with place((-3.9,.78,0)):
                kit.blue,kit.sea=front,milk
                pierced_wall(2.5,-.1,.2,z,z+top,[(0,z+.85,1.62,1.8)],milk)
                window(0,.0,z+.85,1.62,1.8,False,False)
                for s in [-1,1]:
                    with place((s*1.25,-.4,0),-s*pi/2):
                        pierced_wall(.8,-.1,.2,z,z+top,[(0,z+.85,.44,1.7)],milk)
                        window(0,-.04,z+.85,.44,1.7,False,False)
                    box(s*1.2,.03,z+top/2,.17,.2,top,wood,.02)
                for q in [.1,.62,3.0]:
                    box(0,.05,z+q,2.6,.2,.14,wood,.015)
                for k in range(6):
                    box((k-2.5)*.38,.07,z+.36,.3,.06,.36,[front,saffrons[0],front,roses[0]][k%4],.01)
                box(0,-.55,z+.52,2.2,.75,.12,honey,.015)
                for k in range(3):
                    box((k-1)*.6,-.6,z+.66,.5,.45,.14,quilts[front][k],.04)
                if j==1:
                    # Tapering corbel below.
                    loft([[(-a,-.8,zz),(-a,b,zz),(a,b,zz),(a,-.8,zz)] for zz,a,b in [(2.45,.5,-.6),(2.8,.95,-.2),(3.2,1.3,.05)]],oak)
                    bead(0,-.62,2.4,.16,brass)
            if j==1:
                balcony(3.3,3.34,4.7,.9,FAMILY,[1.4,4.0,5.2])
                wash((1.05,.95,5.35),(5.6,.95,5.35),[('dress',rosy),('sock',coral),('shirt',sky),('legs',navy),('sock',sun),('shirt',milk)],.12,.62)
                for x in [1.02,5.6]:
                    rod((x,.92,4.3),(x,.92,5.45),.04,oak,6)
                flowerbox(-.95,3.72,1.6,FAMILY)
                cat(2.9,.45,3.44,'8b8f96',.4,True,1.1)
            else:
                balcony(-.4,6.54,2.3,.85,MUSIC,[-1.2,.4])
                flowerbox(2.35,6.92,1.6,MUSIC)
                flowerbox(5.1,6.92,1.6,MUSIC)
                # Musicians' trade sign: a gold lute.
                with place((3.72,.32,7.9)):
                    tube([(0,0,-.55),(0,0,-.42),(0,0,-.1),(0,0,.2)],[.06,.26,.27,.07],'d0893a',10)
                    box(0,0,.5,.1,.08,.7,oak)
                    box(0,-.02,.9,.26,.07,.14,wood)
                    rod((0,.2,-.14),(0,.285,-.14),.09,dark,10)

def fade_roof(half,depth,z,rise):
    # Saffron eaves turn rose towards the ridge.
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
                f=v*1.3-.15+r.uniform(-.3,.3)
                c=r.choice(saffrons if f>.5 else roses)
                if r.random()<.035:
                    c='f6cf92'
                k=width*.49
                t=sl/count*.63
                pts=[(-k,-t),(k,-t),(k,t*.4),(.52*k,t),(-.52*k,t),(-k,t*.4)]
                p=Vector(((i+.5)*width-half,s*depth*v,z+rise*(1-v)+.077+r.uniform(-.014,.014)))
                q=[m@Vector((e,g*s,h))+p for h in [-.045,.04] for e,g in (pts if s==1 else pts[::-1])]
                mesh(q,[tuple(range(6,12))]+[(e,(e+1)%6,(e+1)%6+6,e+6) for e in ((1,2,3,4,5) if s==1 else (0,1,2,3,5))],tint(c,r.uniform(.92,1.06)),False)
        box(0,s*depth,z-.12,2*half+.21,.28,.29,wood,.04)
        for x in [-half,half]:
            beam(x,s*depth,z,x,0,z+rise,.24,milk)
    n=round(half*3.5)
    for i in range(n):
        a=half*2/n
        rod((-half+i*a,0,z+rise+.09),(-half+(i+1)*a,0,z+rise+.09),.204,saffrons[i%4] if i%3 else 'f6cf92',10,.174)
    for s in [-1,1]:
        with place((s*(half-.48),0,0),-s*pi/2):
            side_=depth-.27
            edge=z+rise-(rise+.12)*.74/side_
            for q in [-1,1]:
                pts=[(.74*q,z-.12),(side_*q,z-.12),(.74*q,edge)]
                poly_xz(pts if q>0 else pts[::-1],0,.22,milk)
            poly_xz([(-.74,edge),(.74,edge),(0,z+rise)],0,.22,milk)
            pierced_wall(1.48,0,.22,z-.12,edge,[(0,z+.5,1.24,1.6)],milk)
            window(0,.12,z+.5,1.24,1.6,False,False)
            box(0,.13,z,depth*2,.22,.26,wood)
            for x in [-3.9,-2.4,-.86,.86,2.4,3.9]:
                h=rise*(1-abs(x)/depth)
                box(x,.13,z+h*.5,.15,.18,h,wood)
            for q in [-1,1]:
                # Painted hearts in the gable.
                for e in [-1,1]:
                    rod((q*1.63+e*.13,.1,z+1.1),(q*1.63+e*.13,.17,z+1.1),.17,coral,10)
                poly_xz([(q*1.63-.29,z+1.03),(q*1.63,z+.66),(q*1.63+.29,z+1.03)],.135,.07,coral)

def stork(x,y,z,s,angle,head):
    # Looks towards local +Y. head: list of neck points after the breast.
    with place((x,y,z),angle):
        for q in [-1,1]:
            rod((q*.1*s,0,0),(q*.09*s,-.03*s,.42*s),.03*s,'d4483a',6)
            rod((q*.09*s,-.03*s,.4*s),(q*.09*s,.02*s,.82*s),.034*s,'d4483a',6)
            rod((q*.1*s,-.08*s,.02),(q*.1*s,.16*s,.02),.025*s,'d4483a',5)
        tube([(0,-.52*s,.82*s),(0,-.36*s,.88*s),(0,-.05*s,.96*s),(0,.24*s,1.06*s),(0,.38*s,1.15*s)],[.06*s,.19*s,.26*s,.21*s,.1*s],'fbf6ea',10)
        for q in [-1,1]:
            tube([(q*.2*s,.12*s,1.05*s),(q*.24*s,-.2*s,.98*s),(q*.16*s,-.5*s,.86*s),(q*.08*s,-.78*s,.76*s)],[.05*s,.13*s,.1*s,.02*s],'2a2830',7)
        neck=[(0,.34*s,1.12*s)]+[(0,a*s,b*s) for a,b in head]
        tube(neck,[.11*s,.075*s,.065*s,.1*s,.07*s][:len(neck)],'fbf6ea',8)
        a,b=Vector(neck[-2]),Vector(neck[-1])
        v=(b-a).normalized()
        rod(b,b+v*.52*s,.05*s,'e0533b',7,.012*s)
        for q in [-1,1]:
            p=(a+b)/2
            bead(q*.085*s,p.y,p.z,.022*s,dark,1,5)

kit.section='Roof'
fade_roof(W+.5,D+.6,9.24,3.6)
# Gable over the oriel, roofed in rose only.
back,front_=.9,D+1.2
with place((-3.9,(back+front_)/2,0),pi/2):
    roof((front_-back)/2,1.72,10.05,1.55,roses,False)
with place((-3.9,D+.78,0)):
    # Lunette with the four colours of the flats.
    for k in range(4):
        a0,a1=pi*k/4,pi*(k+1)/4
        poly_xz([(0,10.32)]+[(.62*cos(a0+(a1-a0)*q/3),10.32+.62*sin(a0+(a1-a0)*q/3)) for q in range(4)],-.27,.1,FLATS[k])
    for s in [-1,1]:
        box(s*1.17,-1.7,9.7,.16,3.4,.9,milk)
    rod((0,.5,11.55),(0,.5,12.35),.04,ink,6)
    # Weather vane: a note.
    rod((-.1,.5,12.1),(.16,.5,12.16),.12,gold,8)
    rod((.14,.5,12.1),(.14,.5,12.62),.03,gold,5)
    poly_xz([(.14,12.62),(.14,12.44),(.44,12.3),(.36,12.5)],.5,.04,gold)
# Dormers: street right, two in the yard slope.
for x,y,a in [(3.5,1,0),(-3.4,-1,pi),(1.2,-1,pi)]:
    with place((x,0,0),a):
        with place((0,3.35,0),pi/2):
            roof(2.1,1.35,10.95,1.1,saffrons,False)
        with place((0,4.92,0)):
            pierced_wall(2.05,-.1,.2,9.6,10.98,[(0,9.95,1.02,.96)],pale)
            kit.blue=coral
            window(0,.03,9.95,1.02,.96,False,False)
            for t in [-1,1]:
                box(t*1.0,.03,10.3,.16,.2,1.35,wood)
                box(t*.98,-1.2,10.4,.13,2.4,1.1,pale)
            box(0,.05,10.98,2.25,.22,.15,wood)
            if y>0:
                box(0,.3,9.83,1.5,.5,.09,honey,.015)
                cat(.45,.35,9.87,'5a5560',.5,False,1.15)
            for k in range(2 if y<0 else 1):
                bouquet(-.35+k*.6,.25,9.86,.2,9)
# Broad old chimney with the stork nest: the sign of the house.
with place((4.4,0,0)):
    for row in range(12):
        z=12.3+row*.2
        for s in [-1,1]:
            for k in range(4):
                box((k-1.5+.12*(-1)**row)*.36,s*.46,z,.35,.25,.19,tint(r.choice(bricks),r.uniform(.9,1.1)))
            for k in range(2):
                box(s*.68,(k-.5)*.36,z,.25,.34,.19,tint(r.choice(bricks),r.uniform(.9,1.1)))
    box(0,0,13.4,1.2,.8,2.3,'6e4638')
    for z,w,d,c in [(12.95,1.72,1.26,stone),(14.72,1.9,1.44,stone),(14.86,1.62,1.2,pale)]:
        box(0,0,z,w,d,.14,c,.02)
    # Cart wheel, then the ring of twigs.
    for k in range(4):
        box(0,0,15.02,2.5,.12,.09,oak,0,(0,0,k*pi/4))
    for k in range(20):
        a,b=k*pi/10,(k+1)*pi/10
        rod((1.22*cos(a),1.22*sin(a),15.05),(1.22*cos(b),1.22*sin(b),15.05),.07,wood,5)
    loft([[(a*cos(k*pi/8),a*sin(k*pi/8),z) for k in range(16)] for z,a in [(15.08,.85),(15.3,1.22),(15.62,1.3),(15.64,.95),(15.45,.7)]],'8a6a3e')
    for k in range(110):
        a=r.uniform(0,2*pi)
        t=r.uniform(1.05,1.36)
        z=r.uniform(15.15,15.7)
        b=a+r.choice([-1,1])*r.uniform(.35,.65)
        u=t+r.uniform(-.1,.14)
        rod((t*cos(a),t*sin(a),z),(u*cos(b),u*sin(b),z+r.uniform(-.1,.14)),.03,r.choice(['a88652','8c6b3d','c4a266','6f5330']),4,.018)
    # Parent stands in profile to the street, two chicks look over the edge.
    stork(.1,-.05,15.5,1.55,-pi/2+.35,[(.44,1.36),(.4,1.62),(.5,1.72),(.6,1.7)])
    for x,y,a in [(-.62,.35,.6),(-.55,-.4,2.4)]:
        with place((x,y,15.5),a):
            bead(0,0,.2,.24,'f3ecdd',1,8)
            tube([(0,.05,.3),(0,.12,.52),(0,.2,.6)],[.1,.09,.06],'f3ecdd',7)
            rod((0,.2,.6),(0,.42,.66),.045,'d9874a',6,.01)
# Kitchen flue with a clay pot.
with place((-1.6,-1.4,0)):
    for row in range(9):
        for k in range(4):
            with place((0,0,0),k*pi/2):
                box(.12*(-1)**row,.3,11.9+row*.19,.5,.2,.18,tint(r.choice(bricks),r.uniform(.9,1.1)))
    box(0,0,13.55,.95,.95,.12,stone,.02)
    rod((0,0,13.6),(0,0,14.15),.24,saffrons[1],10,.18)
    rod((0,0,14.15),(0,0,14.17),.13,ink,10)

# ---------------------------------------------------------------- interior helpers
def boards(j,x0,x1,y0,y1,c):
    n=round((y1-y0)/.36)
    for k in range(n):
        y=y0+(k+.5)*(y1-y0)/n
        x=max(x0,-W+2.2) if j and abs(y)<2.62 else x0
        while x<x1-.02:
            a=min(x1-x,r.uniform(2.0,4.2))
            box(x+a/2,y,.03,a-.01,(y1-y0)/n-.008,.074,tint(c,r.uniform(.82,1.08)))
            x+=a

def tilefloor(x0,x1,y0,y1,t,cs):
    n,m=round((x1-x0)/t),round((y1-y0)/t)
    for i in range(n):
        for k in range(m):
            box(x0+(i+.5)*(x1-x0)/n,y0+(k+.5)*(y1-y0)/m,.03,(x1-x0)/n-.014,(y1-y0)/m-.014,.074,tint(cs[(i+k)%len(cs)],r.uniform(.9,1.06)))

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

def wall(x0,x1,y,h,c=lime):
    kit.lime=c
    partition((x0+x1)/2,y,x1-x0,h)
    kit.lime=lime

def wall_y(x,y0,y1,h,c=lime):
    with place((x,0,0),pi/2):
        wall(y0,y1,0,h,c)

def bracket(x,y,h,dx=0,dy=.3):
    box(x,y,(h+2.75)/2,.11,.11,2.75-h,wood)
    beam(x,y,2.69,x+dx*1.25,y+dy*1.25,2.69,.08,ink)
    lantern(x+dx,y+dy,2.13)

def quilt(w,l,z,cs):
    a,b=max(3,round(w/.3)),max(4,round(l*.68/.3))
    for i in range(a):
        for k in range(b):
            box(((i+.5)/a-.5)*w,-l/2+.07+(k+.5)*l*.68/b,z,w/a-.01,l*.68/b-.01,.07,cs[(i+k*2)%len(cs)])

def bed(x,y,w,l,cs,angle=0,c=oak):
    # Head towards local +Y.
    with place((x,y,0),angle):
        box(0,0,.3,w,l,.24,c,.02)
        for s in [-1,1]:
            box(0,s*l/2,.45 if s<0 else .58,w+.1,.1,.72 if s<0 else 1.0,c,.025)
            for t in [-1,1]:
                bead(t*w/2,s*l/2,.86 if s<0 else 1.13,.07,honey)
        box(0,0,.48,w-.08,l-.12,.16,milk,.05)
        n=2 if w>1.3 else 1
        for k in range(n):
            box((k-(n-1)/2)*w*.46,l/2-.32,.61,w*.42 if n>1 else w*.7,.38,.14,'fff0d2',.05)
        quilt(w,l,.565,cs)

def bunk(x,y,cs,c,angle=0):
    with place((x,y,0),angle):
        w,l=.95,2.0
        for s in [-1,1]:
            for t in [-1,1]:
                box(s*w/2,t*l/2,.92,.1,.1,1.72,c,.015)
                bead(s*w/2,t*l/2,1.83,.07,brass)
        for z,q in [(.28,cs),(1.2,cs[1:]+cs[:1])]:
            box(0,0,z,w,l,.14,oak,.015)
            box(0,0,z+.14,w-.06,l-.08,.14,milk,.04)
            box(0,l/2-.28,z+.25,w*.66,.34,.12,'fff0d2',.04)
            quilt(w,l,z+.23,q)
            for s in [-1,1]:
                box(s*w/2,-.1 if s<0 else -.3,z+.35,.05,l-.2 if s<0 else 1.2,.1,c)
                box(0,s*l/2,z+.32,w,.05,.36,c)
        for s in [-1,1]:
            box(w/2+.05,.62+s*.17,.85,.05,.05,1.6,honey)
        for k in range(5):
            box(w/2+.05,.62,.25+k*.29,.05,.36,.05,honey)

def crib(x,y,cs,angle=0):
    with place((x,y,0),angle):
        w,l=1.15,.7
        box(0,0,.36,w,l,.1,milk)
        for i in range(4):
            box((i-1.5)*.21-.12,0,.46,.2,l-.1,.08,cs[i%len(cs)])
        box(w/2-.2,0,.48,.24,.42,.12,'fff0d2',.03)
        for s in [-1,1]:
            box(0,s*l/2,.8,w,.05,.06,honey)
            box(0,s*l/2,.3,w,.05,.06,honey)
            box(s*w/2,0,.55,.06,l,.62,cs[0],.01)
            for t in [-1,1]:
                box(s*w/2,t*l/2,.48,.08,.08,.9,oak)
            for k in range(7):
                box((k-3)*.145,s*l/2,.55,.025,.03,.5,honey)

def chest(x,y,c,angle=0,w=1.0):
    with place((x,y,0),angle):
        box(0,0,.32,w,.55,.5,c,.03)
        box(0,0,.62,w+.06,.6,.13,oak,.03)
        for s in [-1,1]:
            box(s*w*.32,0,.36,.07,.6,.6,ink)

def round_table(x,y,t,c):
    rod((x,y,.1),(x,y,.78),.11,oak,8)
    for a in range(3):
        beam(x,y,.3,x+t*.6*cos(a*2.1),y+t*.6*sin(a*2.1),.09,.1)
    rod((x,y,.78),(x,y,.86),t,honey,20)
    rod((x,y,.855),(x,y,.872),t*.84,c,20)
    rod((x,y,.87),(x,y,.878),t*.66,milk,20)

def round_rug(x,y,t,cs):
    for k,c in enumerate(cs):
        rod((x,y,.068),(x,y,.08+k*.006),t*(1-k/(len(cs)+.4)),c,24)

def seat(x,y,c,angle,w=.72):
    # Armchair or sofa facing local +Y.
    with place((x,y,0),angle):
        box(0,0,.36,w,.7,.24,c,.05)
        box(0,-.33,.72,w+.04,.17,.86,c,.05)
        for s in [-1,1]:
            box(s*(w/2+.02),.02,.5,.14,.72,.42,tint(c,.8),.04)
            for t in [-1,1]:
                box(s*(w/2-.03),t*.28,.15,.07,.07,.2,wood)
        n=round(w/.7)
        for k in range(n):
            box((k-(n-1)/2)*w/n,.04,.52,w/n-.16,.46,.1,[sun,milk,rosy][k%3],.04)

def fire(y=.42,z=.2):
    for k in range(3):
        rod((-.3+k*.05,y-.12+k*.12,z+.06*(k==1)),(.32,y-.1+k*.1,z+.06*(k==1)),.07,oak,7)
    old=kit.section
    kit.section=old+'Glow'
    for k in range(5):
        bead((k-2)*.12,y,z+.14+.05*(k%2),.1,glass,1.7,5)
    kit.section=old

def hearth(c):
    # Back at local y=0, opening towards +Y.
    for s in [-1,1]:
        for k in range(9):
            for q in range(2):
                box(s*.62,.2+q*.36,.18+k*.2,.36,.35,.19,r.choice(bricks))
    box(0,.05,1.0,.94,.1,1.7,dark)
    for k in range(6):
        box((k-2.5)*.27,.42,1.96,.26,.8,.3,r.choice(bricks))
    box(0,.44,2.16,1.8,.96,.12,honey,.02)
    for k in range(3):
        for q in range(2):
            for t in range(2):
                box((k-1+.12*(-1)**q)*.36,.24+t*.3,2.32+q*.2,.35,.29,.19,r.choice(bricks))
    box(0,.4,2.75,1.2,.7,.09,stone,.02)
    box(0,.4,2.8,.8,.36,.02,ink)
    box(0,.6,.1,1.8,.85,.08,stone,.02)
    fire()

def stove(c,c2):
    # Tiled heating and cooking stove, back at local y=0.
    box(0,.4,.17,1.4,.8,.22,stone,.02)
    box(0,.38,.65,1.24,.7,.78,c)
    for i in range(4):
        for k in range(2):
            box((i-1.5)*.3,.74,.5+k*.33,.28,.03,.3,c2 if (i+k)%2 else tint(c,1.15))
    box(0,.4,1.08,1.34,.8,.08,ink,.015)
    box(-.28,.12,1.6,.62,.32,1.0,c,.02)
    for k in range(3):
        box(-.28,.29,1.28+k*.3,.3,.02,.2,c2,0,(0,pi/4 if k%2 else 0,0))
    box(-.28,.12,2.14,.72,.42,.1,c2,.015)
    rod((-.28,.12,2.1),(-.28,.12,2.75),.11,ink,8)
    box(.3,.77,.52,.4,.05,.34,ink)
    old=kit.section
    kit.section=old+'Glow'
    box(.3,.8,.52,.26,.02,.18,glass)
    kit.section=old
    rod((.32,.46,1.12),(.32,.46,1.38),.2,c2,12,.22)
    rod((.32,.46,1.38),(.32,.46,1.42),.23,'8a8d92',12,.1)
    bead(.32,.46,1.44,.04,brass)

def worktop(w,c,c2=milk):
    box(0,.32,.44,w,.56,.76,c,.02)
    n=round(w/.6)
    for k in range(n):
        u=((k+.5)/n-.5)*w
        box(u,.61,.44,w/n-.08,.03,.6,tint(c,1.2))
        bead(u+.18,.65,.5,.03,brass)
    box(0,.32,.86,w+.08,.66,.09,honey,.02)

def shelf(w,rows,c,d=.42,pitch=.5):
    # rows: list of functions(x0,x1,z). Back at local y=0.
    h=.12+pitch*len(rows)
    for s in [-1,1]:
        box(s*w/2,d/2,h/2+.04,.08,d,h,c,.012)
    box(0,.03,h/2+.04,w,.04,h-.06,wood)
    for k in range(len(rows)+1):
        box(0,d/2,.12+k*pitch,w+(.1 if k==len(rows) else 0),d+.03,.055,honey)
    for k,f in enumerate(rows):
        f(-w/2+.08,w/2-.08,.15+k*pitch)

def books(x0,x1,z,cs=(coral,navy,moss,sun,plum,milk)):
    x=x0
    while x<x1-.09:
        t=r.uniform(.05,.1)
        h=r.uniform(.24,.36)
        box(x+t/2,.24,z+h/2,t-.006,.26,h,r.choice(cs))
        x+=t

def crocks(x0,x1,z,cs=(coral,sky,sun,milk)):
    n=int((x1-x0)/.27)
    for k in range(n):
        x=x0+(k+.5)*(x1-x0)/n
        if k%2:
            vase(x,.22,z,.28,cs[k%len(cs)],cs[(k+1)%len(cs)])
        else:
            for q in range(4):
                rod((x,.22,z+q*.04),(x,.22,z+q*.04+.032),.09,cs[(k+q)%len(cs)],8,.12)

def bottles(x0,x1,z,cs=(moss,sun,coral,sky,plum)):
    n=int((x1-x0)/.17)
    for k in range(n):
        x=x0+(k+.5)*(x1-x0)/n
        c=r.choice(cs)
        h=r.uniform(.16,.26)
        rod((x,.22,z),(x,.22,z+h),.06,c,7)
        rod((x,.22,z+h),(x,.22,z+h+.06),.025,honey,5)

def wardrobe(w,c,c2):
    box(0,.3,.95,w,.54,1.76,c,.03)
    box(0,.3,1.86,w+.12,.64,.12,honey,.03)
    for s in [-1,1]:
        box(s*w*.245,.58,.95,w*.45,.04,1.5,c2)
        rod((s*w*.245,.59,1.25),(s*w*.245,.62,1.25),.16,milk,10)
        rod((s*w*.245,.6,1.25),(s*w*.245,.64,1.25),.09,c,8)
        bead(s*.05,.63,.9,.035,brass)

def logs(x,y,z,n,m,l=.5,angle=0,t=.085):
    with place((x,y,z),angle):
        for k in range(m):
            for i in range(n-k%2):
                c=r.choice([oak,'9a6743','a8764a'])
                u,v=(i-(n-1-k%2)/2)*2*t,t*(1+1.76*k)
                rod((u,-l/2,v),(u,l/2,v),t*.97,c,6)
                poly_xz([(u+t*.7*cos(q*pi/3),v+t*.7*sin(q*pi/3)) for q in range(6)],l/2,.02,straw)

def boots(x,y,z,c,s=1.0,angle=0):
    with place((x,y,z),angle):
        for q in [-1,1]:
            box(q*.08*s,.03*s,.045*s,.1*s,.26*s,.09*s,c,.01)
            box(q*.08*s,-.05*s,.17*s,.1*s,.11*s,.2*s,c)

def coat(x,y,c,h=1.75,s=1.0):
    beam(x,y-.12,h,x,y+.05,h+.05,.04,brass)
    loft([[(x+.19*q*s*cos(k*pi/4),y+.1*q*sin(k*pi/4),h-(1-z)*s) for k in range(8)] for z,q in [(.1,1.15),(.65,.9),(.95,.35)]],c)
    rod((x,y,h-.4*s),(x,y,h-.34*s),.185*s,tint(c,.7),8)

def bench(x,y,w,c,angle=0,back=False):
    with place((x,y,0),angle):
        box(0,0,.48,w,.4,.08,c,.015)
        for s in [-1,1]:
            box(s*(w/2-.15),0,.24,.09,.34,.44,oak)
        if back:
            for z in [.72,.94]:
                box(0,-.2,z,w,.06,.14,c,.01)
            for s in [-1,1]:
                box(s*(w/2-.12),-.2,.7,.09,.07,.7,oak)

# ---------------------------------------------------------------- ground floor: hall, shared kitchen, shared parlour
kit.section='Room0'
tilefloor(-6.44,1.45,.05,5.26,.5,['f0e0ba','8fbd9f'])
tilefloor(-6.44,6.44,-5.26,.05,.55,['cf8058','dd9a6c','c97650'])
boards(0,1.45,6.44,.05,5.26,'a9713f')
sill(0)
stairs()
wall(-4.2,-1.75,0,2.1,pale)
wall(-.25,6.44,0,2.1,pale)
wall_y(1.45,.1,2.2,1.5,pale)
wall_y(1.45,3.75,5.25,1.5,pale)
runner(0,3.55,.075,1.25,2.9,coral)
# Hall: outdoor clothes and boots of seventeen people.
box(-2.98,.13,1.78,2.3,.06,.16,oak)
for k in range(7):
    coat(-3.98+k*.33,.28,[navy,coral,moss,plum,sun,sky,'8a6a52'][k],1.76,[1,1,.62,1,.55,.95,.7][k])
for k in range(7):
    boots(-3.95+k*.33,.3,.07,[dark,oak,coral,ink,sun,navy,wood][k],[1,1,.7,1,.6,1,.75][k])
box(.55,.13,1.78,1.5,.06,.16,oak)
for k in range(4):
    coat(.0+k*.36,.28,[milk,rosy,'6a7a8c',moss][k],1.76,[.6,.95,1,.7][k])
bench(1.1,1.35,1.4,sky,-pi/2)
for k,c in enumerate([straw,coral,navy]):
    rod((1.1,.9+k*.42,.52),(1.1,.9+k*.42,.545),.19,c,12)
    rod((1.1,.9+k*.42,.54),(1.1,.9+k*.42,.66),.11,c,10,.09)
# Street wall: shoe rack, plant, a pram and a sled.
with place((-2.35,5.05,0),pi):
    for z in [.16,.46]:
        box(0,.0,z,2.1,.36,.05,honey)
        for k in range(6):
            boots(-.87+k*.35,0,z+.03,r.choice([dark,coral,navy,sun,moss,oak]),r.choice([.6,.8,.95]))
    for s in [-1,1]:
        box(s*1.05,0,.33,.06,.36,.62,oak)
    box(0,0,.66,2.2,.42,.06,honey)
    cat(.55,0,.69,'d9873f',.2,True,1.15)
    vase(-.7,0,.69,.34,sky)
    bouquet(-.7,0,1.0,.16,8)
tub(1.05,4.85,.07,.27,.42,coral)
with place((-5.75,4.72,0),.12):
    # Pram of the family from the second storey.
    for s in [-1,1]:
        for t in [-1,1]:
            rod((s*.3,t*.28,.2),(s*.36,t*.28,.2),.19,oak,12)
    loft([[(-.3*f,-.45*f,z),(.3*f,-.45*f,z),(.3*f,.45*f,z),(-.3*f,.45*f,z)] for z,f in [(.32,.7),(.7,1)]],sun)
    box(0,.0,.7,.5,.8,.07,milk,.02)
    for k in range(4):
        a=.25+k*.36
        box(0,.42-.36*sin(a)*.4,.72+.34*sin(a),.62,.2,.05,[coral,milk][k%2],0,(a-pi/2,0,0))
    line([(-.28,-.42,.7),(-.28,-.75,.98),(.28,-.75,.98),(.28,-.42,.7)],.03,oak)
with place((-4.75,4.9,0)):
    for s in [-1,1]:
        beam(s*.18,.1,.1,s*.18,.3,1.05,.05,coral)
    for k in range(4):
        box(0,.13+k*.045,.3+k*.22,.5,.03,.13,honey,0,(-.2,0,0))
bracket(-1.75,0,2.1,-.3,.0)
bracket(1.45,2.2,1.5,0,.3)

# Kitchen: a long table laid by everybody with their own colour.
box(.6,-2.95,.84,4.9,1.02,.1,honey,.02)
for s in [-1,1]:
    box(.6+s*2.05,-2.95,.42,.14,.8,.78,oak,.015)
    bench(.6,-2.95+s*.83,4.5,[coral,sky][s>0])
box(.6,-2.95,.45,4.0,.1,.1,oak)
box(.6,-2.95,.897,4.92,.34,.012,milk)
for k in range(9):
    box(-1.7+k*.575,-2.95,.905,.12,.34,.008,coral)
for k in range(7):
    for s in [-1,1]:
        x=-1.45+k*.68
        plate(x,-2.95+s*.36,.89,FLATS[(k+(s>0)*2)%4],.15)
        if (k+s)%3:
            mug(x+.24,-2.95+s*.27,.89,FLATS[(k+1)%4])
rod((.6,-2.95,.9),(.6,-2.95,1.14),.25,'8a4e3e',14,.27)
rod((.6,-2.95,1.14),(.6,-2.95,1.15),.23,sun,14)
rod((.7,-2.9,1.1),(.86,-2.78,1.42),.022,honey,5)
for x,c in [(-.6,None),(1.95,'c0392b')]:
    if c:
        bowl(x,-2.95,.9,.22,sky)
        for k in range(5):
            bead(x+.1*cos(k*1.26),-2.95+.1*sin(k*1.26),1.05,.07,c if k%2 else moss)
    else:
        box(x,-2.95,.92,.6,.3,.04,oak)
        for k in range(3):
            box(x-.16+k*.15,-2.95,.99,.14,.2,.13,'d99a55',.05)
# Working side under the yard windows.
with place((-.0,-5.24,0)):
    with place((1.6,0,0)):
        worktop(5.6,sky)
    for x,c in [(-.8,sun),(3.6,coral)]:
        vase(x,.2,.91,.34,c)
    # Basin with water, pump, chopped greens, pan.
    box(.9,.34,.93,.95,.5,.1,stone,.02)
    box(.9,.34,.985,.78,.36,.02,'78b3c0')
    rod((.9,.12,.95),(.9,.12,1.42),.045,brass,7)
    rod((.9,.12,1.38),(.9,.34,1.32),.035,brass,6)
    box(2.15,.34,.925,.7,.4,.04,oak)
    for k in range(9):
        bead(2.15+r.uniform(-.28,.28),.34+r.uniform(-.14,.14),.97,.05,r.choice([moss,'8aa04a',coral,'e58c3a']),1,5)
    rod((3.0,.34,.91),(3.0,.34,1.0),.19,ink,12,.23)
    rod((3.0,.34,1.0),(3.0,.34,1.005),.19,sun,12)
    beam(3.2,.34,.98,3.6,.42,1.02,.05,oak)
    for k in range(4):
        plate(4.1,.32,.91+k*.04,FLATS[k],.2)
    basket(-.3,.34,.91,.22,moss,.24)
# Range below the big chimney and the cupboard with one door per flat.
with place((4.4,-.08,0),pi):
    hearth(pale)
    beam(-.42,.42,1.35,.42,.42,1.35,.05,ink)
    rod((0,.42,1.35),(0,.42,1.0),.018,ink,5)
    turned(0,.42,.66,.36,[(0,.4),(.3,.62),(.8,.58),(.9,.66)],'4a4650',12)
    crocks(-.8,-.6,2.2)
    vase(.72,.5,2.22,.3,coral)
with place((1.85,-.08,0),pi):
    box(0,.28,.85,2.7,.5,1.6,oak,.02)
    for k,c in enumerate(FLATS):
        box((k-1.5)*.66,.55,.86,.6,.05,1.4,c,.012)
        rod(((k-1.5)*.66,.56,1.15),((k-1.5)*.66,.6,1.15),.14,milk,10)
        bead((k-1.5)*.66+.22,.6,.8,.035,brass)
    box(0,.28,1.69,2.84,.6,.1,honey,.02)
    crocks(-1.3,1.3,1.74)
basket(5.95,-.45,.07,.33,'a87b4f',.42)
barrel(6.0,-1.5,.07,.36,.9,oak,'78b3c0')
barrel(5.95,-4.75,.07,.4,.85,oak,milk)
for y,c in [(-3.9,'c9ad7c'),(-3.15,'b99a68')]:
    loft([[(6.0+a*cos(k*pi/5),y+a*sin(k*pi/5),z) for k in range(10)] for z,a in [(.07,.27),(.3,.35),(.55,.28),(.68,.13),(.78,.2)]],c)
    rod((6.0,y,.66),(6.0,y,.7),.15,coral,8)
# Pantry corner behind the stairs, store and tubs below them.
with place((-6.42,-4.0,0),-pi/2):
    shelf(2.0,[crocks,bottles],oak,.45,.5)
    for k in range(3):
        bead(-.6+k*.55,.24,1.33,.2,['e08a3a','c9a24a','d9713a'][k],.75,9)
for k in range(3):
    barrel(-5.5+k*.72,-4.85,.07,.3,.68,[oak,'9a6743',wood][k],[milk,None,moss][k])
logs(-5.85,-1.35,.07,8,5,.75,pi/2)
with place((-4.95,-1.2,0)):
    rod((0,0,.07),(0,0,.42),.36,'8d9aa0',14,.42)
    rod((0,0,.4),(0,0,.43),.38,'a9d3dc',14)
    for k in range(5):
        bead(.2*cos(k*1.3),.2*sin(k*1.3),.45,.13,milk,1,6)
    box(.1,.3,.5,.4,.04,.7,honey,0,(.3,0,0))
bracket(-.25,0,2.1,.0,-.3)

# Parlour with the hearth everyone shares.
with place((4.4,.08,0)):
    hearth(pale)
    for x in [-.6,.62]:
        rod((x,.5,2.22),(x,.5,2.26),.09,brass,8)
        rod((x,.5,2.26),(x,.5,2.5),.035,milk,6)
round_rug(4.25,2.55,1.5,[coral,sun,milk,sky,milk,coral])
with place((2.4,.08,0)):
    shelf(1.5,[books,books,crocks,books],coral,.4,.46)
    cat(.3,.22,1.97,'3b3436',.2,True,1.1)
seat(5.95,2.45,moss,pi/2,.76)
seat(5.95,1.35,navy,pi/2-.2,.7)
seat(4.35,4.3,plum,pi,2.0)
for k in range(3):
    # Knitting left on the sofa and its ball on the rug.
    box(3.85,4.25,.6+k*.03,.4,.36,.03,[sun,coral,sun][k],0,(0,0,.2*k))
bead(3.6,3.3,.16,.1,sun,1,8)
line([(3.6,3.3,.1),(3.8,3.5,.1),(3.75,3.8,.1),(3.85,4.0,.55)],.012,sun,4)
with place((2.45,4.65,0)):
    box(0,0,.62,.72,.72,.07,oak,.015)
    rod((0,0,.08),(0,0,.6),.07,wood)
    rod((0,0,.07),(0,0,.12),.26,wood,10)
    for i in range(6):
        for k in range(6):
            box((i-2.5)*.1,(k-2.5)*.1,.662,.098,.098,.016,[milk,dark][(i+k)%2])
    for k in range(7):
        i,q=[(0,0),(1,3),(2,5),(4,4),(5,1),(3,2),(4,0)][k]
        rod(((i-2.5)*.1,(q-2.5)*.1,.67),((i-2.5)*.1,(q-2.5)*.1,.77),.03,[coral,'fff0d2'][k%2],6,.014)
stool(3.15,4.75)
stool(2.0,3.95)
with place((5.95,4.75,0)):
    # Globe-shaped lamp stand becomes a toy boat table for the children.
    box(0,0,.36,.8,.6,.5,sky,.03)
    loft([[(-.3*f,0,z),(-.15*f,-.12*f,z),(.2*f,-.12*f,z),(.34*f,0,z),(.2*f,.12*f,z),(-.15*f,.12*f,z)] for z,f in [(.62,.7),(.76,1)]],coral)
    rod((0,0,.74),(0,0,1.25),.02,oak,5)
    poly_xz([(.03,.82),(.3,.86),(.03,1.2)],0,.02,milk)

# ---------------------------------------------------------------- upper storeys: shared passage, two flats on each
def storey(j,front,rear,c):
    boards(j,-6.44,-2.82,-5.26,5.26,'9a6841')
    boards(1,-2.82,6.44,.03,5.26,c[0])
    boards(1,-2.82,6.44,-5.26,-.03,c[1])
    sill(j)
    wall(-2.75,6.44,0,2.1,milk)
    for y0,y1 in [(-5.2,-2.25),(-.95,.95),(2.25,5.2)]:
        wall_y(-2.82,y0,y1,1.5,milk)
    # Painted door frames, small double leaves and mats tell the flats apart.
    for s,q in [(1,front),(-1,rear)]:
        for y in (.95,2.25):
            box(-2.82,s*y,1.08,.26,.13,2.16,q,.015)
        box(-2.82,s*1.6,2.18,.28,1.5,.15,q,.015)
        for y in [.62,2.58]:
            box(-2.68,s*y,1.0,.06,.6,1.85,q,.01)
            box(-2.63,s*y,1.35,.02,.36,.5,tint(q,1.3))
            box(-2.63,s*y,.6,.02,.36,.6,tint(q,1.3))
        box(-3.55,s*1.6,.08,.7,1.0,.03,q)
        for y in [-.36,.36]:
            box(-3.55,s*1.6+y,.098,.66,.06,.01,milk)
    bracket(-2.82,.0,1.5,-.3,0)
    for s in [-1,1]:
        with place((4.4,s*.08,0),0 if s>0 else pi):
            q,q2=[(front,milk),(rear,milk)][s<0]
            stove(q,q2)

kit.section='Room1'
with place((0,0,3.2)):
    storey(1,FAMILY,FISHER,('b57f4a','8f7256'))
    stairs()
    # Passage: benches and shared things at both ends.
    bench(-4.0,4.88,1.7,coral,pi)
    basket(-4.55,4.88,.52,.2,milk,.24)
    boots(-3.6,4.75,.52,sun,.6)
    tub(-5.95,4.7,.07,.32,.5,navy)
    chest(-4.2,-4.88,moss,0,1.3)
    cat(-4.0,-4.85,.69,milk,.3,False,1.1)
    barrel(-5.9,-4.7,.07,.38,.85,oak,'78b3c0')
    rod((-5.35,-4.75,.07),(-5.35,-4.75,.4),.17,'8d9aa0',10,.21)

    # ---- the family with small children: 6 sleepers
    bunk(-2.1,4.1,[coral,milk,sky],FAMILY)
    with place((-1.55,.08,0)):
        wardrobe(1.4,'e2a94a','f3d08a')
        basket(.3,.3,1.93,.24,coral,.22)
    with place((.05,.08,0)):
        shelf(1.4,[lambda a,b,z:[bead(a+.15+k*.3,.24,z+.12,.12,[coral,sky,moss,sun][k],1,7) for k in range(4)],crocks],coral,.42,.48)
        # Wooden blocks and a doll on top.
        for k in range(4):
            box(-.5+k*.2,.22,1.23,.16,.16,.16,[sky,coral,sun,moss][k],0,(0,0,k*.4))
        rod((.45,.22,1.14),(.45,.22,1.36),.12,rosy,8,.05)
        bead(.45,.22,1.43,.08,'f0c8a0',1,7)
    with place((2.2,.08,0)):
        worktop(2.6,'e2a94a')
        for k in range(3):
            bowl(-1.0+k*.36,.32,.91,.14,[coral,sky,moss][k])
        rod((.35,.32,.91),(.35,.32,1.2),.17,sky,10,.15)
        for k in range(4):
            rod((.85+.17*(k%2),.25+.16*(k//2),.91),(.85+.17*(k%2),.25+.16*(k//2),1.09),.055,milk,7)
    for k in range(10):
        # Baby things on a line along the wall top.
        garment(['sock','shirt','sock','dress','legs'][k%5],-.75+k*.42,.24,1.98,[milk,coral,sun,rosy,sky][k%5] if k<9 else milk,.42)
    rod((-1.0,.24,1.99),(3.35,.24,1.99),.014,milk,4)
    round_table(.15,3.25,.72,coral)
    for k in range(5):
        a=k*2*pi/5+.3
        plate(.15+.47*cos(a),3.25+.47*sin(a),.88,[sun,sky,coral][k%3],.13)
        x,y=.15+1.02*cos(a),3.25+1.02*sin(a)
        if k%2:
            # High chair for a toddler.
            for q in range(4):
                b=a+pi/4+q*pi/2
                rod((x+.2*cos(b),y+.2*sin(b),.07),(x+.13*cos(b),y+.13*sin(b),.68),.03,honey,5)
            rod((x,y,.66),(x,y,.73),.2,[coral,sky][k//2%2],10)
        else:
            stool(x,y)
    vase(.15,3.25,.88,.26,sky)
    crib(-.75,4.85,[sun,milk])
    crib(.7,4.85,[sky,milk,rosy])
    wall_y(1.75,3.3,5.2,1.25,milk)
    bed(2.85,4.12,1.65,2.0,quilts[FAMILY],0,honey)
    round_rug(5.15,3.2,1.05,[sky,milk,sun,milk,coral])
    with place((5.15,3.2,0),.7):
        for s in [-1,1]:
            line([(-.42,s*.13,.2),(-.2,s*.13,.12),(.2,s*.13,.12),(.42,s*.13,.2)],.03,coral)
            for t in [-1,1]:
                rod((t*.2,s*.12,.14),(t*.15,s*.08,.47),.035,oak,6)
        box(0,0,.52,.54,.22,.22,milk,.05)
        beam(.2,0,.57,.36,0,.84,.13,milk)
        box(.44,0,.86,.26,.13,.14,milk,.03)
        box(-.02,0,.64,.24,.24,.04,coral)
        rod((-.27,0,.6),(-.42,0,.36),.04,dark,5,.02)
    for k in range(8):
        a=k*.8
        box(5.15+.78*cos(a),3.2+.78*sin(a),.18,.15,.15,.15,[coral,moss,navy,sun][k%4],0,(0,0,k))
    chest(5.85,4.85,sky,pi,.95)
    for k in range(3):
        bead(5.6+k*.24,4.85,.79,.12,[coral,sun,moss][k],1,7)
    box(4.35,4.9,.32,.55,.5,.5,honey,.03)
    vase(4.35,4.9,.57,.3,coral)
    bouquet(4.35,4.9,.84,.16,8)
    seat(6.0,.95,coral,pi/2+.5,.62)
    bracket(3.4,0,2.1,0,.32)

    # ---- the fisher's flat: 4 sleepers
    bunk(-2.1,-4.1,[navy,milk,coral],FISHER)
    # Net with floats along the partition.
    x0,x1=-2.3,.75
    for k in range(17):
        a=x0+k*(x1-x0)/16
        for t in [-1,1]:
            b=a+t*1.0
            e=min(x1,max(x0,b))
            f=(e-a)/(b-a)
            rod((a,-.17,1.95),(e,-.17,1.95-1.15*f),.011,'cdbb8c',3)
    rod((x0-.05,-.17,1.96),(x1+.05,-.17,1.96),.035,honey,6)
    for k in range(7):
        bead(x0+.2+k*.45,-.2,.86+.07*(-1)**k,.1,[coral,milk][k%2],1,7)
    fish(-1.55,-.24,1.5,.8,sky)
    fish(-.1,-.24,1.4,.95,coral,pi)
    with place((-.8,-.12,0),pi):
        # Low chest of tackle with coils of rope.
        box(0,.3,.34,2.4,.46,.52,navy,.02)
        box(0,.3,.63,2.5,.54,.08,honey,.02)
        for k in range(3):
            box((k-1)*.78,.54,.34,.68,.03,.38,sky)
            for q in range(3):
                rod(((k-1)*.78,.3,.67+q*.06),((k-1)*.78,.3,.725+q*.06),.2-.03*q,'cea465',10)
    with place((2.2,-.08,0),pi):
        worktop(2.4,FISHER)
        box(.4,.32,.925,.9,.42,.04,oak)
        for k in range(3):
            with place((.15+k*.26,.34,.965),pi/2):
                loft([[(.17*cos(q*pi/4),.06*sin(q*pi/4),z) for q in range(8)] for z in [0,.05]],[sky,'9fb0b8',coral][k])
                box(-.2,0,.03,.1,.13,.03,tint(sky,.8))
        bowl(-.5,.32,.91,.2,coral,sun)
        vase(-.95,.3,.91,.34,milk,navy)
    table(.35,-3.5,1.9,1.1)
    for x,y in [(-.2,-2.62),(.85,-2.62),(-.2,-4.4),(.9,-4.4)]:
        stool(x,y)
    # A ship model is being built on the table.
    with place((.45,-3.5,.94),.25):
        box(0,0,.06,.5,.2,.08,oak)
        loft([[(u*f,v*f,z) for u,v in [(-.5,0),(-.42,-.13),(.2,-.14),(.6,0),(.2,.14),(-.42,.13)]] for z,f in [(.08,.65),(.18,.9),(.3,1.05)]],coral)
        box(0,0,.31,.86,.2,.02,honey)
        for u,h in [(-.22,.72),(.18,.85)]:
            rod((u,0,.3),(u,0,.3+h),.016,oak,5)
            for k in range(2):
                box(u+.02,.0,.52+k*.26*h/.8,.02,.42-.1*k,.2,milk)
        rod((.5,0,.33),(.8,0,.45),.014,oak,5)
    plate(-.25,-3.2,.93,sky,.16)
    mug(-.3,-3.75,.93,navy)
    round_rug(.35,-3.5,1.0,[navy])
    # Bed built from an old boat.
    out=[]
    for k in range(24):
        a=2*pi*k/24
        out.append((.95*abs(cos(a))**.8*(1 if cos(a)>0 else -1),1.32*sin(a)))
    with place((3.1,-3.85,0)):
        loft([[(u*f,v*f,z) for u,v in out] for z,f in [(.08,.72),(.3,.9),(.62,1)]],navy)
        line([(u,v,.64) for u,v in out+out[:1]],.05,milk,6)
        line([(u*.985,v*.985,.46) for u,v in out+out[:1]],.035,coral,5)
        loft([[(u*.9,v*.9,z) for u,v in out] for z in [.6,.68]],milk)
        for q in [-1,1]:
            box(q*.36,-.82,.75,.6,.36,.14,'fff0d2',.05)
        for i in range(5):
            for k in range(5):
                u,v=(i-2)*.3,-.38+k*.3
                if abs(u)/.95+max(0,v-.4)/1.0<1.0:
                    box(u,v,.71,.29,.29,.06,[navy,milk,sky][(i+k*2)%3])
        rod((0,-1.3,.6),(0,-1.3,1.15),.05,oak,6)
        bead(0,-1.3,1.2,.09,brass)
    # Net mending corner.
    for y in [-4.9,-2.9]:
        beam(5.75,y,.08,5.95,y,1.25,.08)
        beam(6.2,y,.08,5.95,y,1.25,.08)
    rod((5.95,-5.0,1.26),(5.95,-2.8,1.26),.045,honey,6)
    for k in range(13):
        y=-4.85+k*.158
        for t in [-1,1]:
            e=min(-2.95,max(-4.85,y+t*.7))
            f=abs(e-y)/.7
            rod((5.97,y,1.28),(5.97+f*.3,e,1.28-f*1.1),.011,'d8c48e',3)
            rod((5.93,y,1.28),(5.93-f*.42,e,1.28-f*1.1),.011,'d8c48e',3)
    for k in range(4):
        bead(5.42,-4.7+k*.55,.16,.1,[coral,milk][k%2],1,7)
    stool(4.95,-3.4)
    basket(4.75,-4.6,.07,.36,None,.4)
    for k in range(5):
        fish(4.6+.09*k,-4.62+.05*(-1)**k,.56,.4,[sky,'9fb0b8',coral][k%3],.5*k,True)
    for k in range(2):
        # Oars behind the stove.
        rod((5.75+k*.25,-.2,.1),(5.85+k*.25,-.16,2.0),.035,honey,6)
        box(5.86+k*.25,-.16,2.05,.17,.05,.6,[coral,navy][k],.01)
    barrel(6.05,-.95,.07,.3,.62,oak,sky)
    bracket(1.0,0,2.1,0,-.32)

kit.section='Room2'
with place((0,0,6.4)):
    storey(2,MUSIC,HERBS,('a8704a','9c8258'))
    guard()
    seat(-3.95,4.7,sky,pi,1.5)
    tub(-5.9,4.65,.07,.36,.55,plum)
    with place((-4.1,-5.2,0)):
        shelf(1.7,[books,bottles],oak,.4,.46)
        vase(.5,.2,1.07,.32,plum)
    basket(-5.75,-4.6,.07,.38,milk,.45)
    basket(-5.05,-4.75,.07,.28,sky,.36)

    # ---- the musicians' flat: 3 sleepers
    bunk(-2.1,4.1,[plum,straw,rosy],MUSIC)
    with place((-1.45,.08,0)):
        shelf(1.5,[books,lambda a,b,z:[rod((a+.12+k*.2,.05,z+.1),(a+.12+k*.2,.42,z+.1),.08,[milk,'ead9ae'][k%2],8) for k in range(6)],books],plum,.42,.5)
        for q in range(4):
            box(-.35,.22,1.7+q*.015,.4,.3,.014,milk,0,(0,0,.12*q))
        bead(.35,.22,1.83,.15,'e9e0cc',1.2,8)
    with place((.55,.08,0)):
        box(0,.3,.46,1.7,.5,.78,'9b5f88',.02)
        for k in range(6):
            box((k%3-1)*.54,.56,.28+.36*(k//3),.5,.03,.31,rosy)
            bead((k%3-1)*.54,.59,.28+.36*(k//3),.03,brass)
        box(0,.3,.88,1.8,.58,.07,honey,.015)
        # Masks and a mandolin on the chest.
        for s in [-1,1]:
            rod((s*.5,.42,1.12),(s*.5,.46,1.12),.17,[sun,milk][s>0],12)
            for q in [-1,1]:
                box(s*.5+q*.06,.47,1.16,.05,.02,.04,dark)
            box(s*.5,.47,1.04,.12,.02,.025,coral)
        vase(0,.3,.92,.34,sun,plum)
    with place((2.55,.08,0)):
        worktop(1.7,MUSIC)
        plate(-.45,.32,.91,sun,.17)
        box(-.45,.32,1.0,.22,.14,.11,'d99a55',.04)
        mug(.05,.35,.91,coral)
        mug(.25,.25,.91,sky)
        vase(.6,.3,.91,.32,rosy)
    # Lutes on the wall above.
    for k,c in enumerate(['d08a3c','a34a35','e0b050']):
        x=-.25+k*.8
        with place((x+.1,.14,1.65)):
            tube([(0,0,-.32),(0,0,-.24),(0,0,-.05),(0,0,.12)],[.04,.15,.16,.05],c,8)
            box(0,0,.3,.06,.05,.42,wood)
            rod((0,.1,-.1),(0,.17,-.1),.05,dark,8)
    bed(-.45,4.12,.95,2.0,quilts[MUSIC])
    round_table(.45+.35,2.95,.5,plum)
    stool(1.35,3.6)
    stool(.2,2.5)
    plate(.8,2.95,.88,sun,.15)
    mug(1.02,3.1,.88,coral)
    round_rug(4.0,3.55,1.62,[plum,straw,rosy,milk,plum])
    # Harpsichord with a painted lid.
    with place((2.75,3.95,0),-pi/2):
        plan=[(-.5,-.95),(.5,-.95),(.5,-.3),(.32,.45),(.0,.95),(-.5,1.05)]
        loft([[(u,v,z) for u,v in plan] for z in [.62,.9]],coral)
        loft([[(u*.9,v*.92,z) for u,v in plan] for z in [.895,.91]],'f0d9a0')
        for k in range(12):
            rod((-.4+k*.06,-.55,.93),(-.4+k*.06,.85-.1*k,.93),.006,brass,3)
        box(0,-1.02,.72,1.0,.26,.12,plum,.01)
        for k in range(14):
            box(-.42+k*.065,-1.04,.79,.058,.2,.025,milk)
            if k%7 not in (2,6):
                box(-.388+k*.065,-.99,.81,.03,.12,.03,dark)
        for x,y in [(-.4,-.85),(.4,-.85),(-.4,.85)]:
            rod((x,y,.08),(x,y,.64),.05,wood,7)
        m=Euler((0,.95,0)).to_matrix()
        loft([[m@Vector((u+.5,v,h))+Vector((-.5,0,.93)) for u,v in plan] for h in [0,.035]],sky)
        loft([[m@Vector((u*.75+.5,v*.75,h))+Vector((-.5,0,.93)) for u,v in plan] for h in [.03,.045]],sun)
        rod((.3,.1,.9),(.08,.1,1.6),.02,oak,5)
        for k in range(2):
            box(-.12+k*.24,-.72,1.05,.22,.03,.3,milk,0,(-.3,0,0))
    stool(2.75-1.02-.42,4.35)
    # Harp.
    with place((4.35,4.55,0),.5):
        line([(-.42,0,.1),(-.45,0,1.75),(-.25,0,1.95),(0,0,1.8),(.25,0,1.62),(.5,0,1.7)],.06,gold,7)
        tube([(-.42,0,.14),(.05,0,.75),(.5,0,1.68)],[.15,.12,.06],'c98a3a',8)
        for k in range(9):
            t=(k+1)/10
            rod((-.42+.9*t,0,.16+1.5*t),(-.4+.86*t,0,1.86-.22*t),.007,milk,3)
    # Cello on a stand and drums.
    with place((5.55,3.05,0),-pi/2+.3):
        body=[(.0,.25),(.3,.32),(.34,.58),(.2,.78),(.27,1.02),(.13,1.2),(-.13,1.2),(-.27,1.02),(-.2,.78),(-.34,.58),(-.3,.32)]
        poly_xz(body[::1],0,.2,'b25a2c')
        for s in [-1,1]:
            box(s*.13,.105,.74,.03,.02,.24,dark)
        box(0,.11,.95,.07,.05,1.1,wood)
        box(0,0,1.55,.07,.07,.75,wood)
        bead(0,0,1.97,.09,'b25a2c')
        box(0,.14,.55,.2,.05,.05,honey)
        for s in [-1,1]:
            beam(s*.05,-.1,.6,s*.4,-.3,.08,.05)
        rod((.45,.1,.1),(.52,.05,1.1),.015,milk,4)
    for x,y,t,h,c in [(5.85,4.65,.42,.6,coral),(5.05,4.85,.27,.42,navy)]:
        rod((x,y,.07),(x,y,.07+h),t,c,16)
        rod((x,y,.07+h),(x,y,.1+h),t*.98,milk,16)
        for k in range(8):
            a=k*pi/4
            beam(x+t*cos(a),y+t*sin(a),.1,x+t*cos(a+.4),y+t*sin(a+.4),.05+h,.025,gold)
    for s in [-1,1]:
        rod((5.85+s*.05,4.65-.15,.72),(5.85-s*.25,4.65+.2,.74),.018,honey,5)
    # Music stands.
    for x,y,a in [(4.35,2.75,.2),(5.1,3.75,-.7)]:
        with place((x,y,0),a):
            for k in range(3):
                beam(0,0,.4,.25*cos(k*2.1),.25*sin(k*2.1),.08,.035,ink)
            rod((0,0,.35),(0,0,1.05),.022,ink,5)
            box(0,.03,1.18,.46,.03,.34,wood,0,(-.5,0,0))
            for q in [-1,1]:
                box(q*.11,.06,1.2,.2,.02,.27,milk,0,(-.5,0,0))
    logs(5.9,.4,.07,4,3,.5)
    bracket(3.5,0,2.1,0,.32)

    # ---- the herbalist's flat: 4 sleepers
    bunk(-2.1,-4.1,[moss,milk,sun],HERBS)
    with place((-1.0,-.08,0),pi):
        # Apothecary chest.
        box(0,.28,.72,2.6,.46,1.3,oak,.02)
        for i in range(8):
            for k in range(4):
                box((i-3.5)*.315,.52,.26+k*.3,.29,.04,.26,[honey,'c79a5a',moss,'d9c088'][(i*3+k*5)%4])
                bead((i-3.5)*.315,.55,.26+k*.3,.026,brass,1,5)
        box(0,.28,1.4,2.7,.54,.08,honey,.015)
        with place((0,.06,0)):
            bottles(-1.25,.2,1.44)
        # Scales.
        rod((.75,.28,1.44),(.75,.28,1.9),.025,brass,6)
        rod((.45,.28,1.86),(1.05,.28,1.86),.018,brass,5)
        for s in [-1,1]:
            rod((.75+s*.3,.28,1.86),(.75+s*.3,.28,1.62),.006,brass,3)
            rod((.75+s*.3,.28,1.58),(.75+s*.3,.28,1.62),.06,brass,10,.13)
    with place((2.1,-.08,0),pi):
        worktop(2.4,HERBS)
        for k in range(5):
            x=-.95+k*.3
            rod((x,.3,.91),(x,.3,1.06),.09,coral,8,.11)
            bouquet(x,.3,1.05,.12,6)
        bowl(.65,.32,.91,.19,milk,moss)
        rod((.65,.32,.98),(.82,.38,1.28),.035,stone,6)
    # Bundles of herbs hang from a pole beside the stove wall.
    rod((-2.5,-.62,2.32),(3.45,-.62,2.32),.04,honey,6)
    for x in [-2.4,.4,3.4]:
        box(x,-.32,2.32,.07,.62,.07,oak)
        box(x,0,2.25,.08,.08,.4,oak)
    for k in range(17):
        x=-2.2+k*.34
        c=r.choice(['6d8a45','8aa04a','a58ab0','c9b25a','4f7a4a','c97f86'])
        rod((x,-.62,2.3),(x,-.62,2.16),.012,honey,4)
        rod((x,-.62,2.2),(x,-.62,1.85),.04,c,6,.14)
        rod((x,-.62,2.14),(x,-.62,2.1),.065,coral if k%2 else milk,6)
    # Still and mortar on the work table.
    round_rug(.5,-3.45,1.35,[moss,'a5b65c',milk,moss])
    table(.5,-3.45,2.2,1.05)
    with place((-.1,-3.45,.93)):
        rod((0,0,0),(0,0,.12),.16,ink,9)
        turned(0,0,.12,.36,[(0,.3),(.35,.5),(.7,.32),(1,.13)],'c9713e',10)
        line([(0,0,.46),(.12,0,.56),(.4,0,.42),(.5,0,.2)],.03,'c9713e',6)
        rod((.5,0,0),(.5,0,.2),.08,'8fc0a0',8,.05)
    rod((.95,-3.25,.93),(.95,-3.25,1.12),.1,stone,10,.15)
    rod((.95,-3.25,1.08),(1.08,-3.15,1.32),.03,milk,6)
    box(1.1,-3.7,.945,.42,.32,.03,milk,0,(0,0,.2))
    box(1.2,-3.66,.965,.2,.28,.01,moss,0,(0,0,.2))
    for k in range(8):
        bead(.55+r.uniform(-.2,.2),-3.78+r.uniform(-.1,.1),.95,.05,r.choice([moss,'8aa04a',rosy,sun]),1,5)
    for x,y in [(.0,-2.6),(1.0,-2.6),(.5,-4.35)]:
        stool(x,y)
    # Grandmother and the herbalist sleep by the yard windows.
    bed(2.75,-4.12,1.0,2.0,[moss,rosy,milk],pi)
    bed(4.55,-4.12,1.0,2.0,quilts[HERBS],pi)
    box(3.65,-4.9,.32,.55,.5,.5,oak,.03)
    rod((3.65,-4.9,.57),(3.65,-4.9,.61),.1,brass,9)
    rod((3.65,-4.9,.61),(3.65,-4.9,.82),.035,milk,7)
    cat(4.5,-3.75,.61,'3b3436',2,True,1.2)
    # Indoor garden in the sunny corner.
    for k,(y,z) in enumerate([(-5.0,.55),(-4.45,.55),(-3.9,.55),(-3.3,.55),(-2.75,.55)]):
        rod((6.1,y,z),(6.1,y,z+.26),.14,[coral,sky,sun,rosy,milk][k],9,.19)
        bouquet(6.1,y,z+.24,.23+.06*(k%2),13)
    box(6.1,-3.88,.5,.5,2.6,.08,honey,.015)
    for y in [-5.0,-3.88,-2.75]:
        box(6.1,y,.27,.42,.08,.42,oak)
    barrel(5.85,-.55,.07,.28,.6,oak,'78b3c0')
    seat(5.9,-1.75,HERBS,pi/2+.35,.66)
    bracket(3.55,0,2.1,.0,-.32)

# ---------------------------------------------------------------- pavement and yard
kit.section='Yard'
def paving(x0,x1,y0,y1,t,c):
    m=max(1,round((y1-y0)/t))
    for j in range(m):
        y=y0+(j+.5)*(y1-y0)/m
        x=x0
        while x<x1-.02:
            a=min(x1-x,r.uniform(.7,1.05))
            if x1-x-a<.25:
                a=x1-x
            box(x+a/2,y,.045,a-.015,(y1-y0)/m-.015,.107,tint(c,r.uniform(.82,1.1)))
            x+=a

paving(-8.7,8.7,D,7.35,.48,'c8bca2')
for s in [-1,1]:
    a,b=sorted((s*W,s*8.7))
    paving(a,b,-D-1.3,D,.6,'c2b498')
paving(-W,W,-6.72,-D,.44,'c2b498')
# Flower beds below the side windows.
for s in [-1,1]:
    for y,l in [(2.6,4.2),(-2.6,4.2)]:
        box(s*7.0,y,.17,.62,l,.26,stone,.02)
        box(s*7.0,y,.3,.48,l-.14,.04,'6b4a35')
        for k in range(7):
            bouquet(s*7.0,y+(k-3)*l/7.4,.3,.24,8)
# Chalk hopscotch and a toy cart by the door.
for k,(u,v) in enumerate([(0,0),(.5,0),(1.0,-.25),(1.0,.25),(1.5,0),(2.0,-.25),(2.0,.25),(2.5,0)]):
    x,y=3.1+u,6.72+v
    for s in [-1,1]:
        box(x+s*.22,y,.104,.035,.46,.012,milk)
        box(x,y+s*.22,.104,.46,.035,.012,milk)
    box(x,y,.103,.17,.05,.012,[rosy,sun,sky][k%3],0,(0,0,k))
bench(-4.4,6.0,2.1,sky,0,True)
cat(-3.75,6.0,.52,'d9873f',.3,False,1.15)
box(-4.9,6.0,.56,.42,.34,.09,coral,.03)
tub(-6.2,6.05,.09,.45,.62)
tub(6.2,6.0,.09,.45,.62)
tub(2.05,5.95,.09,.24,.4,coral)
tub(-2.35,5.98,.09,.24,.4,sky)
with place((-7.75,6.4,0),.4):
    box(0,0,.36,.95,.55,.08,oak)
    for s in [-1,1]:
        box(0,s*.27,.5,.95,.05,.24,coral)
        box(s*.47,0,.5,.05,.55,.24,coral)
        for t in [-1,1]:
            rod((t*.32,s*.31,.24),(t*.32,s*.37,.24),.18,oak,10)
    bouquet(-.2,0,.45,.2,9)
    beam(.47,0,.35,1.0,0,.14,.05)

G='a8b468'
for i in range(14):
    for j in range(6):
        x,y=-8.05+i*1.24,-7.3-j*1.22
        box(x,y,.03,1.235,1.215,.09,tint(G,r.uniform(.88,1.1)))
box(0,-13.95,.03,17.36,.1,.09,G)
# Path from the yard door to the back gate, with a branch to the swings.
for k in range(16):
    box(r.uniform(-.12,.12),-7.0-k*.45,.085,r.uniform(1.15,1.5),.4,.07,tint('c8bca2',r.uniform(.85,1.1)),.015)
for k in range(6):
    box(1.3+k*.62,-9.0-.1*(k%2),.085,.52,.72,.07,tint('c8bca2',r.uniform(.85,1.1)),.015)
for k in range(110):
    x,y=r.uniform(-8.4,8.4),r.uniform(-13.7,-7)
    if abs(x)<1.1:
        continue
    if k%3==0:
        bead(x,y,.13,.055,r.choice([milk,rosy,sun]),1,5)
# Painted fence, open at the gate and beside the house.
def fence(x0,y0,x1,y1):
    l=sqrt((x1-x0)**2+(y1-y0)**2)
    n=round(l/.3)
    a=atan2(y1-y0,x1-x0)
    for z in [.35,.78]:
        beam(x0,y0,z,x1,y1,z,.08,oak)
    for k in range(n+1):
        t=k/n
        x,y=x0+(x1-x0)*t,y0+(y1-y0)*t
        h=1.0+.12*sin(k*1.1)
        with place((x,y,0),a):
            box(0,.05,h/2+.07,.17,.05,h,milk if k%4 else mint)
            rod((0,.05,h+.06),(0,.05,h+.17),.085,milk if k%4 else mint,4,.01)
for s in [-1,1]:
    fence(s*1.5,-13.75,s*8.55,-13.75)
    fence(s*8.55,-13.6,s*8.55,-9.0)
    box(s*1.42,-13.75,.8,.2,.2,1.6,wood,.02)
    bead(s*1.42,-13.75,1.68,.14,coral)

# Drying ground: two rows of washing.
for x in [-7.6,-2.2]:
    box(x,-8.85,1.25,.16,.16,2.4,oak,.02)
    box(x,-8.85,2.36,.14,1.7,.12,oak,.015)
    for t in [-1,1]:
        beam(x,-8.85+t*.6,2.32,x,-8.85,1.8,.09)
wash((-7.6,-8.1,2.4),(-2.2,-8.1,2.4),[('sheet',milk),('shirt',coral),('legs',navy),('dress',rosy),('sheet',sky)],.16)
wash((-7.6,-9.6,2.4),(-2.2,-9.6,2.4),[('shirt',milk),('sock',sun),('sheet',straw),('sock',coral),('shirt',moss),('legs',plum),('sock',sky)],.16)
basket(-5.0,-8.85,.08,.42,milk,.4)

# Vegetable beds.
for i,x in enumerate([-6.7,-4.1]):
    box(x,-12.0,.2,2.0,2.7,.3,oak,.02)
    box(x,-12.0,.34,1.82,2.52,.06,'5e4130')
    for a in range(4):
        for b in range(5):
            u,v=x+(a-1.5)*.46,-12.0+(b-2)*.5
            if i==0 and a%2:
                bead(u,v,.45,.17,'8fb05a',.8,7)
                bead(u,v,.52,.09,'c9d68a',.8,6)
            elif i==0:
                for q in range(3):
                    rod((u,v,.36),(u+.12*cos(q*2.1),v+.12*sin(q*2.1),.62),.03,'5f8f45',4,.004)
                bead(u,v,.38,.07,'e0803a',1,6)
            elif a%2:
                rod((u,v,.35),(u,v,1.0),.018,honey,4)
                for q in range(3):
                    bead(u+.06*(-1)**q,v,.5+q*.18,.1,'5f8f45',1,5)
                    bead(u-.09*(-1)**q,v+.05,.54+q*.18,.055,coral,1,5)
            else:
                bouquet(u,v,.33,.15,4)
# Scarecrow in a musician's hat.
rod((-5.4,-12.9,.07),(-5.4,-12.9,1.9),.05,oak,6)
garment('shirt',-5.4,-12.9,1.62,plum,1.0)
bead(-5.4,-12.9,1.82,.17,straw,1.1,8)
rod((-5.4,-12.9,1.94),(-5.4,-12.9,1.97),.32,sun,12)
rod((-5.4,-12.9,1.96),(-5.4,-12.9,2.15),.17,sun,10,.13)

# Swings and sandpit.
with place((5.3,-9.4,0)):
    for s in [-1,1]:
        for t in [-1,1]:
            beam(s*1.75,t*.75,.08,s*1.6,0,2.6,.14,[coral,sun][s>0])
        beam(s*1.68,-.4,1.2,s*1.68,.4,1.2,.09)
    rod((-1.8,0,2.6),(1.8,0,2.6),.09,oak,8)
    for x,a,c in [(-.72,.42,sky),(.72,-.2,sun)]:
        for s in [-1,1]:
            rod((x+s*.24,0,2.55),(x+s*.24,a,.72+a*a*.4),.018,milk,4)
        box(x,a,.7+a*a*.4,.62,.26,.06,c,.01)
for s in [-1,1]:
    box(3.55,-12.0+s*.95,.2,2.1,.14,.28,[coral,sky][s>0],.02)
    box(3.55+s*.98,-12.0,.2,.14,2.0,.28,[sun,moss][s>0],.02)
box(3.55,-12.0,.15,1.9,1.8,.16,'ecd39a')
for x,y,t in [(3.2,-12.3,.3),(3.75,-11.7,.22),(3.95,-12.4,.18)]:
    rod((x,y,.2),(x,y,.2+t*1.2),t,'e3c684',9,t*.7)
rod((3.2,-12.3,.55),(3.2,-12.3,.85),.012,oak,4)
box(3.28,-12.3,.8,.16,.02,.1,coral)
rod((4.05,-11.75,.23),(4.05,-11.75,.45),.1,sky,8,.13)
# Apple tree with a lantern and a bird house.
with place((7.1,-12.3,0)):
    tube([(0,0,.05),(.05,.05,.7),(-.05,0,1.5),(.08,.05,2.3)],[.32,.22,.18,.12],'6e4a30',9)
    for a in range(4):
        rod((0,0,1.6),(.75*cos(a*1.6),.75*sin(a*1.6),2.5),.09,'6e4a30',6,.05)
    for k in range(26):
        a=k*2.4
        t=1.15*sqrt((k+.5)/26)
        bead(t*cos(a),t*sin(a),2.75+.75*(1-t)+r.uniform(-.15,.3),.5,r.choice(['6d9a4a','7faa55','8fb560','5f8a42']),.9,8)
    for k in range(15):
        a=k*2.4
        bead(1.35*cos(a)*.95,1.35*sin(a)*.95,2.6+r.uniform(-.1,.6),.09,'d0402f',1,6)
# Woodshed against the house.
with place((-4.95,-6.05,0)):
    for x in [-1.35,1.35]:
        for y,h in [(-.45,1.55),(.45,2.0)]:
            box(x,y,h/2,.11,.11,h,oak)
    logs(0,0,.08,12,6,.75,0,.11)
    for k in range(9):
        box((k-4)*.34,0,1.86,.325,1.3,.06,r.choice(saffrons+roses),0,(.43,0,0))
# Grandparents' bench by the wall, rain barrel, fish rack, lantern.
bench(4.95,-6.05,2.2,coral,pi,True)
cat(5.6,-6.05,.52,'8b8f96',2.8,True,1.2)
basket(4.3,-6.05,.52,.17,plum,.18)
barrel(7.9,-5.9,.09,.42,1.0,oak,'78b3c0')
tub(1.55,-6.05,.09,.36,.5,sky)
tub(-1.55,-6.05,.09,.36,.5,sun)
box(1.75,-7.7,1.4,.16,.16,2.7,wood)
beam(1.75,-7.7,2.7,1.75,-8.1,2.7,.08,ink)
lantern(1.75,-8.1,2.14)
# Pulley line from the top flat to a tall pole at the gate.
rod((1.9,-13.3,.05),(1.9,-13.3,6.2),.1,oak,8,.07)
for k in range(5):
    rod((1.7,-13.3,1.2+k*.5),(2.1,-13.3,1.2+k*.5),.025,honey,5)
rod((1.82,-13.3,6.05),(1.98,-13.3,6.05),.14,coral,10)
for dz in [0,.22]:
    rod((1.9,-13.3,5.95+dz),(1.9,-D-.3,7.0+dz),.014,milk,4)
rod((1.9,-D,7.12),(1.9,-D-.4,7.12),.05,ink,6)
for k,(kind,c) in enumerate([('shirt',sun),('sheet',rosy),('legs',sky),('shirt',coral),('sheet',milk)]):
    y=-6.9-k*1.25
    with place((1.9,y,5.95+(y+13.3)/7.6*1.05),pi/2):
        garment(kind,0,0,0,c,.95)
kit.export('flats-house.blend','flats_house.glb')
