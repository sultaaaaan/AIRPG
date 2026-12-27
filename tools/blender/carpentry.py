"""Carpenter's workshop 0008 with two flats. Metres, local +Y towards the western street."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import building_parts as kit
from building_parts import *

kit.begin(8)
W, D = 8.4, 6.45
# Weathered honey shakes, sage plaster, pine-green shutters and red carving.
kit.blue, kit.sea = '35583f', '8c9a4c'
pine, moss, madder, ochre, sky = '35583f', '8c9a4c', 'b0402c', 'd9a03c', '5d8f96'
sage, plaster = 'b7b585', 'ecd4a2'
shakes = ['94795a','82705a','a78557','726858','b08a58','877866','9a7d5c']
woods = ['d8ab6a','b67a44','e3c18a','8f5735','c99257','a4663c']
pale, steel, bark = 'e6c48c', '8d949a', '5c4030'
RISE = 3.87
SLOPE = RISE/D
O = .6
EAVE = 6.42-SLOPE*O

def top(y):
    return 6.42+RISE*(1-abs(y)/D)

# ---- carving -------------------------------------------------------------
def rosette(x,y,z,t,c=ochre,mid=madder):
    rod((x,y-.02,z),(x,y+.03,z),t,c,12)
    for k in range(6):
        a=k*pi/3
        poly_xz([(x+t*.2*cos(a-.9),z+t*.2*sin(a-.9)),(x+t*.86*cos(a),z+t*.86*sin(a)),(x+t*.2*cos(a+.9),z+t*.2*sin(a+.9))],y+.045,.03,mid)

def carved_beam(x0,x1,y,z,c=madder,step=.3):
    n=max(1,round((x1-x0)/step))
    a=(x1-x0)/n
    for k in range(n):
        x=x0+(k+.5)*a
        poly_xz([(x-a*.46,z),(x,z-.2),(x+a*.46,z)],y,.05,c if k%2 else ochre)

def horse(s,z,t,c):
    # Ridge finial: a horse head looking outwards.
    pts=[(-.12,0),(.16,0),(.2,.42),(.52,.34),(.56,.5),(.26,.82),(.16,1.0),(.08,.84),(-.1,.55)]
    pts=[(s*x*t,z+v*t) for x,v in pts]
    return pts if s>0 else pts[::-1]

def barge(depth,z,rise,c=oak,teeth=madder,head=True):
    # Carved board in the local XZ plane. Local +Y looks outwards.
    pitch=atan2(rise,depth)
    sl=sqrt(depth**2+rise**2)
    n=round(sl/.34)
    for s in [-1,1]:
        box(s*depth/2,0,z+rise/2+.02,sl+.1,.1,.36,c,.015,(0,s*pitch,0))
        for k in range(n):
            v=(k+.5)/n
            x,h=s*depth*v,z+rise*(1-v)-.2
            a=.15
            poly_xz([(x-a,h+a*rise/depth*s),(x,h-.26),(x+a,h-a*rise/depth*s)],0,.07,teeth if k%2 else ochre)
            if k%3==1:
                rosette(x,.07,h+.22,.135)
        if head:
            poly_xz(horse(s,z+rise+.02,.95,None),.02+.07*s,.08,c)
            bead(s*.27,.1+.07*s,z+rise+.72,.045,gold)
    rosette(0,.13,z+rise-.02,.27)

# ---- shake roof ----------------------------------------------------------
def shake_plane(x0,x1,y0,z0,y1,z1):
    """Split shakes from the eave (y0,z0) to the top edge (y1,z1)."""
    dy,dz=y1-y0,z1-z0
    sl=sqrt(dy**2+dz**2)
    ang=atan2(dz,dy) if dy>0 else -atan2(dz,-dy)
    box((x0+x1)/2,(y0+y1)/2,(z0+z1)/2-.09,x1-x0,sl,.18,wood,0,(ang,0,0))
    n=max(1,round(sl/.42))
    lean=.075 if dy>0 else -.075
    for j in range(n):
        v=(j+.5)/n
        x=x0
        while x<x1-.05:
            w=min(r.uniform(.2,.38),x1-x)
            if x1-x-w<.1:
                w=x1-x
            off=r.uniform(-.05,.05)/sl
            box(x+w/2,y0+dy*(v+off),z0+dz*(v+off)+.055+r.uniform(-.012,.016),w-.014,sl/n*1.25,.05,
                tint(r.choice(shakes),r.uniform(.8,1.12)),0,(ang-lean,0,r.uniform(-.018,.018)))
            x+=w

def shake_roof(half,depth,z,rise):
    for s in [-1,1]:
        shake_plane(-half,half,s*depth,z,0,z+rise)
        box(0,s*depth,z-.13,2*half,.2,.24,wood,.03)
    pitch=atan2(rise,depth)
    n=round(half*2/1.1)
    for s in [-1,1]:
        for k in range(n):
            box(-half+(k+.5)*2*half/n,s*.15,z+rise+.09-.06*0,2*half/n-.012,.42,.06,tint('84694a',r.uniform(.85,1.15)),0,(-s*pitch,0,0))

# ---- walls ---------------------------------------------------------------
def elevation(length,j,holes,posts,skip=0,shutters=True,paint=None):
    z=3.2*j
    holes=[(x,z+q,w,h) for x,q,w,h in holes]
    paint=paint or (plaster if j else sage)
    if skip:
        for s in [-1,1]:
            mid=s*(length/2+skip)/2
            with place((mid,0,0)):
                pierced_wall(length/2-skip,-.15,.3,z,z+3.2,[(x-mid,q,u,v) for x,q,u,v in holes if x*s>0],paint)
    else:
        pierced_wall(length,-.15,.3,z,z+3.2,holes,paint)
    if not j:
        for row in range(3):
            n=round(length/.82)+row%2
            for i in range(n):
                x=length*((i+.5)/n-.5)
                if not skip or abs(x)>skip+.4:
                    box(x,.05,.15+row*.275,length/n-.018,.23,.266,tint('a39a86',r.uniform(.72,1.12)),.03)
    for x,q,u,v in holes:
        window(x,.05,q,u,v,False,shutters)
        # Carved lintel over each window.
        box(x,.17,q+v+.09,u+.36,.12,.1,oak,.012)
        rosette(x,.25,q+v+.08,.105)
    for q,t,c in [(z+3.05,.24,wood),(z+(.12 if j else .9),.17,oak)]:
        if skip and q<2:
            for s in [-1,1]:
                box(s*(length/2+skip+.3)/2,.11,q,length/2-skip-.3,.25,t,c,.02)
        else:
            box(0,.11,q,length+.1,.25,t,c,.02)
    if j:
        carved_beam(-length/2,length/2,.25,z+.04)
    for x in posts:
        box(x,.11,z+1.6,.21,.25,3.16,wood,.022)
        for q in [1.35,1.62]:
            box(x,.25,z+q,.13,.04,.13,ochre if j else madder,0,(0,pi/4,0))
        for s in [-1,1]:
            if skip<abs(x+s*.6)<length/2:
                beam(x,.12,z+2.36,x+s*.62,.12,z+2.97,.13)

# ---- workshop things -----------------------------------------------------
def curl(x,y,z,t,c=pale):
    # One wood shaving: a thin ribbon rolled into a spiral.
    a0=r.random()*2*pi
    h=t*r.uniform(.5,.9)
    n=7
    ring=[]
    for k in range(n+1):
        a=k*1.05
        q=t*(1-.09*k)
        ring.append((q*cos(a)*.8,t+q*sin(a)))
    with place((x,y,z),a0):
        pts=[(u,v*h,w) for u,w in ring for v in (-1,1)]
        faces=[(2*k,2*k+1,2*k+3,2*k+2) for k in range(n)]
        mesh(pts,faces+[f[::-1] for f in faces],tint(c,r.uniform(.85,1.1)),False)

def shavings(x,y,rad,n,z=.07):
    for k in range(n):
        a,q=r.random()*2*pi,rad*sqrt(r.random())
        curl(x+q*cos(a),y+q*sin(a),z,r.uniform(.045,.1),r.choice(['f0cf92','e0a860',honey]))

def plane(x,y,z,t,c=honey,angle=0):
    # Bench plane, length t. Scaled up it is the sign of the house.
    with place((x,y,z),angle):
        e=.02*t if t>1 else 0
        box(-.27*t,0,.13*t,.46*t,.24*t,.26*t,c,e)
        box(.27*t,0,.13*t,.46*t,.24*t,.26*t,c,e)
        for s in [-1,1]:
            box(0,s*.095*t,.13*t,.1*t,.05*t,.26*t,c)
        box(0,0,.02*t,t,.25*t,.04*t,wood)
        box(-.035*t,0,.28*t,.035*t,.15*t,.42*t,steel,0,(0,-.62,0))
        box(-.075*t,0,.25*t,.07*t,.13*t,.3*t,madder,0,(0,-.62,0))
        poly_xz([(-.47*t,.25*t),(-.28*t,.25*t),(-.3*t,.36*t),(-.25*t,.45*t),(-.32*t,.53*t),(-.42*t,.47*t),(-.41*t,.36*t)],0,.08*t,oak)
        rod((.38*t,0,.24*t),(.38*t,0,.36*t),.04*t,oak,8)
        bead(.38*t,0,.41*t,.075*t,oak)

def square(x,z,t,y,c=ochre):
    box(x,y,z+t/2,.13*t,.09,t,c,.012)
    box(x+t*.32,y,z+.065*t,.77*t,.09,.13*t,c,.012)
    for k in range(1,8):
        box(x+.04*t,y+.05,z+t*(.15+k*.1),.045*t,.02,.016*t,wood)

def saw(x,y,z,t,angle=0):
    with place((x,y,z),angle):
        poly_xz([(-.5*t,-.02*t),(.32*t,-.12*t),(.32*t,.12*t),(-.5*t,.06*t)],0,.02,steel)
        poly_xz([(.3*t,-.13*t),(.5*t,-.1*t),(.5*t,.11*t),(.3*t,.13*t)],0,.05,madder)

def mallet(x,y,z,a=0):
    with place((x,y,z),a):
        rod((-.3,0,.05),(.1,0,.05),.022,honey,6)
        box(.16,0,.07,.14,.26,.14,oak,.012)

def bench(x,y,w,d,i=0,angle=0):
    # Joiner's bench with a tool well, a front vice and dog holes.
    with place((x,y,0),angle):
        box(0,.09,.86,w,d-.18,.13,honey,.02)
        box(0,-d/2+.1,.83,w,.2,.05,oak)
        box(0,-d/2+.01,.88,w,.04,.12,oak)
        for s in [-1,1]:
            for t in [-1,1]:
                box(s*(w/2-.22),t*(d/2-.14),.42,.14,.14,.8,oak,.015)
            box(s*(w/2-.22),0,.2,.1,d-.3,.12,wood)
        box(0,0,.28,w-.5,d-.3,.05,oak)
        box(-w/2+.4,d/2+.07,.79,.62,.1,.26,oak,.02)
        rod((-w/2+.4,d/2-.05,.74),(-w/2+.4,d/2+.3,.74),.035,wood,8)
        rod((-w/2+.2,d/2+.28,.74),(-w/2+.6,d/2+.28,.74),.02,honey,6)
        for k in range(6):
            box(w/2-.25-k*.2,d/2-.12,.928,.05,.05,.012,wood)
        # Stock kept on the lower shelf.
        for k in range(4):
            box(-.1,(k-1.5)*.13,.34+.05*(k%2),w-.9-.2*(k%3),.12,.06,woods[(k+i)%6])

def tool_wall(x,y,w):
    # Tools sorted by outline on a painted board. Faces +Y.
    with place((x,y,0)):
        box(0,.09,1.62,w,.05,1.2,pine,.01)
        for z in [1.0,2.24]:
            box(0,.12,z,w+.1,.12,.09,honey,.012)
        u=-w/2+.4
        for k in range(3):
            saw(u+.1,.15,2.02-k*.24,.8-.09*k)
        u+=.85
        for k in range(6):          # chisels
            rod((u+k*.13,.15,1.98),(u+k*.13,.15,1.76),.03,[madder,ochre][k%2],6)
            box(u+k*.13,.15,1.6,.035+.008*k,.015,.32,steel)
        for k in range(4):          # hammers
            v=u+.05+k*.2
            rod((v,.15,1.08),(v,.15,1.38),.018,honey,5)
            box(v,.15,1.38,.16,.07,.07,ink)
        u+=1.05
        square(u,1.5,.55,.15)
        rod((u+.55,.15,1.6),(u+.3,.15,1.1),.018,brass,5)
        rod((u+.55,.15,1.6),(u+.8,.15,1.1),.018,brass,5)
        bead(u+.55,.15,1.61,.05,brass)
        u+=1.05
        for k in range(3):          # braces
            v=u+k*.36
            line([(v,.16,2.1),(v,.16,1.95),(v+.13,.16,1.9),(v+.13,.16,1.7),(v,.16,1.65),(v,.16,1.4)],.02,ink,5)
            bead(v,.16,2.12,.055,honey)
        for k in range(3):
            rod((u-.05+k*.3,.13,1.23),(u+.15+k*.3,.13,1.23),.075,[rope,madder,rope][k],8)

rope='cea465'
def chair(x,y,a=0,c=honey,seat=madder,raw=False):
    # Back side is local -Y.
    with place((x,y,0),a):
        for s in [-1,1]:
            box(s*.2,.19,.23,.055,.055,.46,c)
            box(s*.2,-.2,.52,.055,.055,1.04,c)
            box(s*.2,0,.2,.04,.4,.04,c)
        box(0,0,.47,.5,.48,.06,c,.012)
        if not raw:
            box(0,.01,.515,.42,.4,.04,seat,.012)
        for z in [.68,.8]:
            box(0,-.2,z,.38,.03,.06,c)
        poly_xz([(-.25,.92),(.25,.92),(.25,1.04),(.1,1.14),(-.1,1.14),(-.25,1.04)],-.2,.05,c)
        if not raw:
            rosette(0,-.17,1.02,.07)

def chest(x,y,w=1.2,a=0,c=sky):
    with place((x,y,0),a):
        box(0,0,.34,w,.62,.54,c,.02)
        box(0,0,.09,w+.06,.68,.1,oak,.015)
        rings=[[(u,.33*cos(q*pi/6),.62+.24*sin(q*pi/6)) for q in range(7)] for u in [w/2+.02,-w/2-.02]]
        loft(rings,c)
        for s in [-1,1]:
            loft([[(s*w*.3+u,.345*cos(q*pi/6),.62+.255*sin(q*pi/6)) for q in range(7)] for u in [.05,-.05]],ochre)
            box(s*w*.3,.32,.35,.1,.03,.5,ochre)
            rosette(s*w*.02+s*w*.13,.33,.37,.1,cream,madder)
        box(0,.34,.6,.14,.05,.16,brass)

def log(a,b,t):
    a,b=Vector(a),Vector(b)
    v=(b-a).normalized()*.03
    rod(a,b,t,tint(bark,r.uniform(.85,1.2)),10,t*.95)
    rod(a-v,b+v,t*.86,pale,10)
    rod(a-v*1.3,b+v*1.3,t*.45,honey,8)

def boards_stack(x,y,length,cols,rows,z=.1,a=0,w=.24,c=None):
    # Boards dried on cross stickers.
    with place((x,y,0),a):
        for k in range(rows):
            h=z+.08+k*.13
            for s in [-1,0,1]:
                box(s*length*.4,0,h-.055,.07,cols*w,.045,wood)
            for q in range(cols):
                e=r.uniform(-.1,.1)
                box(e,(q-(cols-1)/2)*w,h,length-.15,w-.02,.075,tint(c or r.choice(woods),r.uniform(.88,1.12)))

def trestle(x,y,h,a=0,w=.9):
    with place((x,y,0),a):
        box(0,0,h,.13,w,.12,oak,.012)
        for s in [-1,1]:
            for t in [-1,1]:
                beam(t*.26,s*w*.36,.04,0,s*w*.36,h,.08,honey)
            box(0,s*w*.36,h*.42,.34,.05,.07,oak)

def ship_wheel(x,y,z,t,missing=(1,2)):
    # Lies flat. Two handles are not turned yet.
    with place((x,y,z)):
        for k in range(24):
            a,b=k*pi/12,(k+1)*pi/12
            for q,c,h in [(.72,honey,.1),(.62,oak,.07)]:
                rod((t*q*cos(a),t*q*sin(a),h/2),(t*q*cos(b),t*q*sin(b),h/2),h/2*1.1,c,5)
        rod((0,0,0),(0,0,.16),t*.2,oak,14)
        rod((0,0,.16),(0,0,.19),t*.13,brass,12)
        for k in range(8):
            a=k*pi/4
            rod((t*.18*cos(a),t*.18*sin(a),.06),(t*.72*cos(a),t*.72*sin(a),.06),.04,woods[k%2],7)
            if k not in missing:
                rod((t*.74*cos(a),t*.74*sin(a),.06),(t*cos(a),t*sin(a),.06),.032,madder if k==6 else honey,7,.05)

def lathe(x,y):
    # Treadle lathe: bed, headstock, flywheel, crank and board pedal.
    with place((x,y,0)):
        for s in [-1,1]:
            for t in [-1,1]:
                beam(s*1.05,t*.36,.05,s*.98,t*.17,.86,.12,oak)
            box(s*1.0,0,.3,.11,.55,.11,wood)
            box(0,s*.16,.88,2.5,.13,.17,honey,.02)
        box(-.92,0,1.16,.3,.42,.46,oak,.025)
        box(.82,0,1.14,.24,.38,.42,oak,.025)
        rod((.7,0,1.2),(1.12,0,1.2),.04,ink,8)
        rod((1.12,-.12,1.2),(1.12,.12,1.2),.02,ink,6)
        for a,b,p,q in [(-.77,-.6,.05,.07),(-.6,-.4,.12,.12),(-.4,-.3,.07,.05),(-.3,0,.06,.13),(0,.25,.13,.06),(.25,.34,.1,.1),(.34,.6,.05,.09),(.6,.7,.07,.04)]:
            rod((a,0,1.2),(b,0,1.2),p,pale,10,q)
        rod((-.45,.3,1.16),(.4,.3,1.16),.03,ink,6)
        for u in [-.3,.25]:
            rod((u,.3,.96),(u,.3,1.16),.022,ink,5)
        rod((.05,.3,1.2),(.18,.72,1.3),.022,madder,6)
        # Wheel under the headstock, belt over its rim.
        for k in range(20):
            a,b=k*pi/10,(k+1)*pi/10
            rod((-1.3,.4*cos(a),.56+.42*sin(a)),(-1.3,.4*cos(b),.56+.42*sin(b)),.05,madder,6)
        for k in range(4):
            a=k*pi/4
            rod((-1.3,.4*cos(a),.56+.42*sin(a)),(-1.3,-.4*cos(a),.56-.42*sin(a)),.025,oak,5)
        rod((-1.42,0,.56),(-.98,0,.56),.04,ink,7)
        rod((-1.3,0,1.2),(-1.05,0,1.2),.12,oak,10)
        for s in [-1,1]:
            rod((-1.3,s*.42,.62),(-1.3,s*.13,1.22),.014,ink,4)
        box(-.1,.32,.16,2.0,.34,.05,ochre,0,(.18,0,0))
        rod((-1.05,.24,.18),(-1.05,.05,.52),.022,ink,5)

def cradle(x,y,a=0,c=honey,cloth_c=None,done=None):
    with place((x,y,0),a):
        for s in [-1,1]:
            line([(-.42,s*.42,.18),(-.22,s*.42,.08),(0,s*.42,.05),(.22,s*.42,.08),(.42,s*.42,.18)],.035,oak,6)
            poly_xz([(-.24,.14),(.24,.14),(.36,.62),(.2,.84 if s<0 else .66),(-.2,.84 if s<0 else .66),(-.36,.62)],s*.5,.06,c)
            beam(s*.24,-.5,.17,s*.24,.5,.17,.06,c)
            box(s*.3,0,.4,.05,1.0,.44,done if done and s>0 else c,0,(0,s*.24,0))
            if done and s>0:
                with place((s*.36,0,0),-pi/2):
                    for q in [-.28,0,.28]:
                        rosette(q,.0,.42,.12)
            rosette(0,s*.53 if s>0 else -.45,.45,.13)
        box(0,0,.2,.46,.96,.05,oak)
        if cloth_c:
            box(0,.1,.36,.46,.72,.2,cloth_c,.06)
            box(0,-.34,.42,.38,.22,.14,cream,.05)

def barrel(x,y,t=.34,h=.85,c=oak,fill=None):
    loft([[(x+t*f*cos(k*pi/7),y+t*f*sin(k*pi/7),.06+z*h) for k in range(14)] for z,f in [(0,.82),(.5,1),(1,.84)]],c)
    for z,f in [(.18,.91),(.8,.93)]:
        rod((x,y,.06+z*h),(x,y,.1+z*h),t*f+.015,ink,14)
    if fill:
        rod((x,y,.06+h),(x,y,.075+h),t*.74,fill,14)

def shelf(x,y,w,h,tiers,a=0,c=oak,depth=.42):
    # Open shelf. Yields nothing: tier z = .12+i*step.
    with place((x,y,0),a):
        for s in [-1,1]:
            box(s*(w/2-.04),0,h/2+.03,.08,depth,h,c,.012)
        box(0,-depth/2+.03,h/2+.03,w,.04,h,wood)
        for k in range(tiers+1):
            box(0,0,.12+k*(h-.12)/tiers,w,depth,.06,honey)

def bed(x,y,w,l,c,a=0,h=.42,frame=oak,pattern=None):
    # Head at local -Y.
    with place((x,y,0),a):
        box(0,0,h*.62,w,l,.2,frame,.02)
        for s in [-1,1]:
            for t in [-1,1]:
                box(s*(w/2-.05),t*(l/2-.05),.36+(.16 if t<0 else 0),.11,.11,.72+(.32 if t<0 else 0),frame,.012)
                bead(s*(w/2-.05),t*(l/2-.05),.78+(.32 if t<0 else 0),.075,ochre)
        poly_xz([(-w/2+.06,.3),(w/2-.06,.3),(w/2-.06,.82),(w*.2,1.02),(-w*.2,1.02),(-w/2+.06,.82)],-l/2+.05,.06,frame)
        rosette(0,-l/2+.09,.86,.12)
        box(0,l/2-.05,.42,w-.1,.06,.36,frame)
        box(0,0,h+.02,w-.12,l-.16,.18,cream,.05)
        box(0,l*.13,h+.1,w-.04,l*.68,.14,c,.05)
        box(0,-l*.2,h+.15,w-.06,.2,.08,cream,.03)
        for s in ([-1,1] if w>1.2 else [0]):
            box(s*w*.24,-l/2+.3,h+.18,.56,.34,.15,'f7ebcd',.06)
        if pattern:
            for i in range(round(w/.3)):
                for j in range(4):
                    if (i+j)%2:
                        box((i+.5)*.3-w/2+.02,-l*.02+j*.3,h+.175,.27,.27,.012,pattern[(i+j*2)%len(pattern)])

def stove(x,y,c,h=2.0,a=0):
    # Tiled stove with an open firebox.
    with place((x,y,0),a):
        box(0,0,.14,1.24,.94,.24,stone,.03)
        for z in range(3):
            for k in range(4):
                box((k-1.5)*.275,0,.44+z*.28,.265,.78,.268,tint(c,r.uniform(.84,1.14)),.02)
        box(0,0,1.12,1.2,.88,.1,cream,.02)
        for z in range(int((h-1.2)/.26)):
            for k in range(3):
                box((k-1)*.27,-.08,1.3+z*.26,.26,.56,.25,tint(c,r.uniform(.84,1.14)),.02)
        box(0,-.08,h-.0,.94,.66,.1,cream,.02)
        box(0,.4,.5,.46,.04,.34,ink)
        saved=kit.section
        kit.section=saved+'Glow'
        box(0,.425,.44,.34,.02,.16,glass)
        kit.section=saved
        for s in [-1,1]:
            box(s*.25,.42,.5,.05,.05,.4,brass)

def post_lamp(x,y,h=2.5,s=1,axis='x'):
    # Freestanding post with a braced arm.
    box(x,y,h/2+.05,.13,.13,h,wood,.012)
    box(x,y,.08,.42,.42,.1,oak,.015)
    u,v=(s*.42,0) if axis=='x' else (0,s*.42)
    beam(x,y,h-.05,x+u,y+v,h-.05,.08)
    beam(x,y,h-.45,x+u*.8,y+v*.8,h-.06,.06)
    lantern(x+u,y+v,h-.6,.8)

def jars(x,y,z,n,step=.2):
    for k in range(n):
        c=[madder,ochre,sky,moss,cream,oak][(k+int(abs(x)*7))%6]
        h=r.uniform(.14,.24)
        rod((x+(k-(n-1)/2)*step,y,z),(x+(k-(n-1)/2)*step,y,z+h),.07,c,8,.06)
        rod((x+(k-(n-1)/2)*step,y,z+h),(x+(k-(n-1)/2)*step,y,z+h+.03),.05,wood,7)

def sheet(x,y,z,w,d,a=0):
    # Shop drawing with ink lines.
    with place((x,y,z),a):
        box(0,0,0,w,d,.012,'f3e3b8')
        for k in range(4):
            box(0,(k-1.5)*d*.2,.009,w*(.75-.13*(k%2)),.014,.006,blue)
        box(-w*.2,0,.009,.014,d*.7,.006,madder)

def ship_model(x,y,z,t):
    with place((x,y,z)):
        loft([[(u*t,v*t*.16,h*t) for u,v,h in [(-.5,-w,q),(.3,-w,q),(.62,0,q+.04),(.3,w,q),(-.5,w,q)]] for q,w in [(.08,.35),(.2,.9),(.3,1)]],oak)
        box(0,0,.03*t,.5*t,.12*t,.06*t,wood)
        for u,h in [(-.22,.9),(.16,1.05)]:
            rod((u*t,0,.28*t),(u*t,0,h*t),.018*t,honey,5)
            poly_xz([((u-.02)*t,.42*t),((u+.3)*t,.46*t),((u+.02)*t,(h-.06)*t)],0,.012,cream)

# ==== shell ===============================================================
UX=[3.1,5.25,7.3]
for j in range(2):
    kit.section='Exterior%d'%j
    # Yard side: tall lights for the benches and the drawing table.
    xs=[-6.95,-4.6,-2.3,0,2.3,4.6,6.95]
    ps=[-8.3,-5.77,-3.45,-1.15,1.15,3.45,5.77,8.3]
    with place((0,-D,0),pi):
        elevation(2*W,j,[(x,.98 if not j else .8,1.24,1.86 if not j else 1.98) for x in xs],ps,0,False)
    for s in [-1,1]:
        with place((s*W,0,0),-s*pi/2):
            elevation(2*D,j,[(x,1.02 if not j else .84,1.12,1.68) for x in (-4.85,-1.65,1.65,4.85)],[-6.35,-3.25,0,3.25,6.35])
    with place((0,D,0)):
        if j:
            elevation(2*W,1,[(s*x,.82,1.06,1.78) for s in [-1,1] for x in UX],[s*x for s in [-1,1] for x in (1.98,4.18,6.28,8.3)])
            # Sign: a great plane rides on the hood, the square stands behind it.
            box(0,.03,4.86,3.7,.12,2.5,pine,.015)
            for z in [3.68,6.0]:
                box(0,.13,z,3.7,.12,.12,ochre,.015)
            for s in [-1,1]:
                box(s*1.8,.13,4.86,.12,.12,2.4,ochre,.015)
            square(-.95,3.95,1.85,.2,gold)
            for k in range(8):
                a=.35+k*.33
                box(.82+.62*cos(a),.12,5.12+.62*sin(a),.13,.04,.13,[madder,ochre][k%2],0,(0,pi/4,0))
            continue
        elevation(2*W,0,[(s*x,1.0,1.3,1.62) for s in [-1,1] for x in (4.62,7.05)],[s*x for s in [-1,1] for x in (3.4,5.84,8.3)],1.55,False)
        box(0,-.15,2.85,3.1,.3,.7,sage)
        for s in [-1,1]:
            box(s*1.68,.1,1.35,.28,.42,2.7,oak,.03)
            for k in range(5):
                box(s*1.68,.33,.62+k*.42,.17,.05,.17,[madder,ochre][k%2],0,(0,pi/4,0))
            box(s*1.7,.14,.2,.42,.56,.4,stone,.035)
            # Swing leaves folded back against the wall.
            for k in range(6):
                box(s*(1.98+k*.235),.3,1.29,.225,.09,2.36,pine,.012)
            for z in [.4,2.12]:
                box(s*2.57,.37,z,1.42,.05,.13,ink)
            box(s*2.57,.37,1.26,.82,.05,.82,moss,0,(0,pi/4,0))
            rosette(s*2.57,.42,1.26,.36)
            for z in [.62,1.9]:
                for t in [-1,1]:
                    rosette(s*2.57+t*.5,.375,z,.1)
            # Turned porch posts carry the hood.
            x=s*2.25
            box(x,1.55,.2,.36,.36,.4,stone,.03)
            loft([[(x+t*cos(k*pi/5),1.55+t*sin(k*pi/5),z) for k in range(10)] for z,t in
                  [(.4,.15),(.62,.15),(.68,.1),(1.0,.17),(1.35,.11),(1.9,.13),(2.0,.18),(2.1,.18),(2.16,.11),(2.75,.12)]],honey)
            for z in [.64,2.04]:
                rod((x,1.55,z-.03),(x,1.55,z+.03),.19,madder,10)
            beam(x,1.55,2.3,s*1.6,1.55,2.85,.12,oak)
            beam(x,.1,2.9,x,1.75,2.9,.17,wood)
            beam(s*2.25,1.55,2.66,s*2.62,1.72,2.66,.07,ink)
            lantern(s*2.62,1.72,2.1)
        box(0,1.55,2.93,5.1,.2,.24,oak,.02)
        carved_beam(-2.5,2.5,1.68,2.84)
        for k in range(7):
            rosette((k-3)*.68,1.67,2.94,.09)
        shake_plane(-2.65,2.65,1.95,3.02,.12,3.62)
        box(0,.34,.05,3.3,.9,.07,stone,.014)
kit.section='Exterior1'
with place((0,D,0)):
    for s in [-1,1]:
        box(s*.95,.95,3.55,.16,1.1,.5,wood,.02)
    plane(.15,1.0,3.8,2.7,honey)
    # The shaving that leaves the plane.
    pts=[]
    for k in range(20):
        a=k*.42
        q=.5-.019*k
        pts.append((.5+q*sin(a),5.05-q*cos(a)))
    for (a,b),(c,d) in zip(pts,pts[1:]):
        L=sqrt((c-a)**2+(d-b)**2)
        box((a+c)/2,1.0,(b+d)/2,L+.03,.42,.035,pale,0,(0,-atan2(d-b,c-a),0))

# ==== roof ================================================================
kit.section='Roof'
HALF=W+.55
DEPTH=D+O
R1=RISE*DEPTH/D
shake_roof(HALF,DEPTH,EAVE,R1)
for s in [-1,1]:
    with place((s*(W+.01),0,0),-s*pi/2):
        side=D-.02
        z0=6.3
        edge=top(side*.12)-.2
        def under(x): return top(x)-.16
        for t in [-1,1]:
            pts=[(.8*t,z0),(side*t,z0),(side*t,under(side)),(.8*t,under(.8))]
            poly_xz(pts if t>0 else pts[::-1],-.11,.22,plaster)
        e=under(.8)
        poly_xz([(-.8,e),(.8,e),(0,under(0))],-.11,.22,plaster)
        pierced_wall(1.6,-.11,.22,z0,e,[(0,6.72,1.2,1.7)],plaster)
        window(0,.05,6.72,1.2,1.7,True,True)
        box(0,.09,6.38,2*D,.24,.26,wood,.02)
        carved_beam(-D+.1,D-.1,.22,6.26)
        for x in [1.45,3.0,4.5]:
            for t in [-1,1]:
                h=under(x)
                box(t*x,.05,(6.5+h)/2,.17,.2,h-6.5,wood)
                if x<4:
                    beam(t*(x+.08),.07,6.55,t*(x+1.4),.07,min(under(x+1.4),7.6)-.1,.13,oak)
        box(0,.06,8.66,3.4,.2,.17,wood)
        for x in [-.5,0,.5]:
            rosette(x,.05,9.05 if x else 9.3,.2)
    with place((s*(HALF+.04),0,0),-s*pi/2):
        barge(DEPTH,EAVE,R1)
# Hoist gable with a carved sun.
GX,GD,GZ,GR=5.25,2.95,7.72,2.45
front=D+.95
with place((GX,(front+.15)/2,0),pi/2):
    shake_roof((front-.15)/2,GD+.25,GZ-.2,GR+.2)
with place((GX,D+.22,0)):
    pierced_wall(5.7,-.12,.24,6.3,GZ,[(x,6.62,1.06,1.0) for x in (-1.75,1.75)]+[(0,6.55,1.3,1.1)],plaster)
    for x in (-1.75,1.75):
        window(x,.05,6.62,1.06,1.0,False,False)
    window(0,.05,6.55,1.3,1.1,False,False)
    for s in [-1,1]:
        box(s*2.76,-1.4,7.0,.18,2.8,1.5,plaster)
        box(s*2.78,.05,7.0,.24,.26,1.5,wood,.02)
        box(s*.95,.06,7.0,.16,.22,1.4,wood,.02)
    box(0,.1,6.36,5.9,.34,.24,wood,.024)
    box(0,.1,GZ,5.8,.34,.2,wood,.024)
    carved_beam(-2.8,2.8,.29,6.28)
    poly_xz([(-2.8,GZ),(2.8,GZ),(0,GZ+GR-.12)],-.06,.12,wood)
    n=22
    def edge_pt(a,f=.93):
        t=f/(abs(cos(a))/2.72+sin(a)/(GR-.2))
        return t*cos(a),GZ+.1+t*sin(a)
    for k in range(n):
        a,b=k*pi/n,(k+1)*pi/n
        poly_xz([(0,GZ+.1),edge_pt(a),edge_pt(b)],.05+.03*(k%2),.1,[ochre,madder,'e8c57e',pine][k%4])
    for f,c,y in [(.62,oak,.15),(.5,gold,.18)]:
        poly_xz([(f*cos(k*pi/14),GZ+.1+f*sin(k*pi/14)) for k in range(15)],y,.1,c)
    # Hoist for boards that go to the attic.
    box(0,.55,GZ+1.45,.2,1.7,.22,wood,.02)
    beam(0,.15,GZ+.9,0,.95,GZ+1.38,.13,oak)
    rod((-.06,1.25,GZ+1.2),(.06,1.25,GZ+1.2),.17,honey,12)
    rod((0,1.25,GZ+1.2),(0,1.25,GZ+1.4),.03,ink,5)
with place((GX,front+.05,0)):
    barge(GD+.25,GZ-.2,GR+.2,honey)
# Long shed dormer on the left half.
SX=-4.35
with place((SX,0,0)):
    y=4.95
    z0,z1=top(y)-.25,8.3
    with place((0,y,0)):
        pierced_wall(4.7,-.1,.2,z0,z1,[(x,7.42,1.0,.78) for x in (-1.5,0,1.5)],plaster)
        for x in (-1.5,0,1.5):
            window(x,.03,7.42,1.0,.78,False,False)
        for x in (-2.28,-.75,.75,2.28):
            box(x,.05,7.75,.16,.2,1.15,wood)
        box(0,.06,8.24,4.8,.22,.18,wood)
        box(0,-1.0,z0+.55,4.5,1.9,.04,wood,0,(-atan2(RISE,D),0,0))
    for s in [-1,1]:
        pts=[(y,z0),(y,8.36),(1.55,9.26)]
        # Cheeks close the wedge between both roof planes.
        a=[(s*2.28,v,h) for v,h in pts]
        b=[(s*2.42,v,h) for v,h in pts]
        loft([a,b] if s<0 else [b[::-1],a[::-1]],plaster)
    shake_plane(-2.75,2.75,5.36,8.3,1.05,9.6)
    box(0,5.36,8.22,5.5,.1,.16,madder,.015)
# Smoke louvre in two tiers.
with place((-.35,0,0)):
    box(0,0,10.35,2.3,1.9,.6,wood,.02)
    for z,a,b in [(10.95,.95,.75),(12.45,.5,.45)]:
        for s in [-1,1]:
            for t in [-1,1]:
                box(s*a,t*b,z,.15,.15,1.0,oak)
            for k in range(5):
                box(0,s*b,z-.38+k*.17,2*a,.2,.04,honey,0,(-s*.6,0,0))
                box(s*a,0,z-.38+k*.17,.2,2*b,.04,honey,0,(0,s*.6,0))
        box(0,0,z,1.6*a,1.6*b,.9,ink)
    for z,a,b,h in [(11.42,1.4,1.15,.75),(12.9,.85,.75,.85)]:
        shake_roof(a,b,z,h)
        for s in [-1,1]:
            t=s*(a-.3)
            poly=[(-b+.12,z),(b-.12,z),(0,z+h-.05)]
            with place((t,0,0),-s*pi/2):
                poly_xz(poly,0,.08,pine)
                rosette(0,.05,z+h*.36,.15)
    rod((0,0,13.7),(0,0,14.75),.045,ink)
    bead(0,0,14.0,.12,gold)
    # Saw-shaped vane.
    pts=[(-.75,14.42),(.35,14.3)]
    poly_xz([(-.75,14.4),(.4,14.28),(.4,14.62),(-.75,14.52)],0,.04,steel)
    poly_xz([(.38,14.24),(.7,14.3),(.7,14.6),(.38,14.66)],0,.07,madder)
    for k in range(7):
        poly_xz([(-.7+k*.15,14.4-.0157*k),(-.62+k*.15,14.31-.0157*k),(-.55+k*.15,14.39-.0157*k)],0,.04,steel)
for x,y,h in [(-6.6,-3.4,10.4),(3.4,-1.9,11.4)]:
    z0=top(y)-.4
    n=round((h-z0)/.2)
    for k in range(n):
        z=z0+(k+.5)*(h-z0)/n
        for q in [-1,1]:
            box(x+q*.21+.0*(k%2),y,z,.4,.72,(h-z0)/n-.012,tint(['94503a','ab6446','a0583c'][(k+q)%3],r.uniform(.85,1.12)),0)
    box(x,y,h+.05,1.02,.92,.14,stone,.03)
    for q in [-1,1]:
        rod((x+q*.2,y,h+.1),(x+q*.2,y,h+.42),.13,'9c5638',10,.11)

# ==== interiors ===========================================================
def boards(j,y0,y1,c,x0=-W+.16,x1=W-.16,wide=.4):
    n=round((y1-y0)/wide)
    for k in range(n):
        y=y0+(k+.5)*(y1-y0)/n
        x=x0
        if j and abs(y)<2.62:
            x=max(x0,-W+2.2)
        while x<x1-.02:
            a=min(x1-x,r.uniform(1.9,4.2))
            box(x+a/2,y,.03,a-.01,(y1-y0)/n-.008,.074,tint(c,r.uniform(.8,1.1)),.008)
            x+=a

def sill(j):
    for s in [-1,1]:
        box(s*(W-.14),0,.21,.28,2*D,.42,wood,.02)
        if not j:
            box(s*(W+1.56)/2,D-.14,.21,W-1.56,.28,.42,wood,.02)
    if j:
        box(0,D-.14,.21,2*W,.28,.42,wood,.02)
    box(0,-D+.14,.21,2*W,.28,.42,wood,.02)

def wall_x(x0,x1,y,h=2.0):
    partition((x0+x1)/2,y,x1-x0,h)
def wall_y(x,y0,y1,h=2.0):
    with place((x,(y0+y1)/2,0),pi/2):
        partition(0,0,y1-y0,h)

def arm(x,y,z,dx,dy):
    # Lantern arm on a partition top.
    box(x,y,z+.3,.1,.1,.75,wood)
    beam(x,y,z+.6,x+dx,y+dy,z+.6,.06,ink)
    lantern(x+dx,y+dy,z+.06)

kit.section='Room0'
boards(0,-D+.16,D-.16,'b28a58')
sill(0)
# Tool store and board store behind the shop.
wall_x(-5.6,-1.6,-1.8)
wall_x(-.1,1.2,-1.8)
wall_x(2.8,8.1,-1.8)
wall_y(.6,-6.15,-1.88)
# The tool wall screens the stairs and faces the benches.
wall_y(-5.78,-1.7,2.35,2.3)
with place((-5.78,.33,0),-pi/2):
    tool_wall(0,0,3.75)
with place((-5.12,.33,0),-pi/2):
    bench(0,0,3.3,.86,0)
    plane(.75,.05,.93,.42,oak,.2)
    plane(-.75,.0,.93,.32,honey,-.3)
    mallet(.1,.1,.93,.5)
    shavings(0,0,.6,10,.93)
shavings(-4.1,.3,.8,32)
with place((-2.95,.4,0),-pi/2):
    # A carved panel in progress.
    bench(0,0,2.5,.95,2)
    box(.2,0,.965,1.35,.6,.07,pale,.012)
    for k in range(3):
        with place((-.25+k*.45,0,1.0)):
            rod((0,0,0),(0,0,.03),.17,[ochre,madder,honey][k],10)
            for q in range(6):
                bead(.09*cos(q*pi/3),.09*sin(q*pi/3),.04,.045,[madder,ochre,pale][k],.6,5)
    for k in range(4):
        rod((1.03+k*.05,-.2,.95),(1.0+k*.05,.1,.95),.018,[madder,ochre][k%2],5)
    mallet(-1.0,-.1,.93,1.2)
shavings(-2.1,.6,.5,14)
# Assembly table with the ship's wheel.
box(3.6,2.4,.66,2.2,1.9,.1,honey,.02)
for s in [-1,1]:
    trestle(3.6+s*.7,2.4,.56,0,1.6)
ship_wheel(3.6,2.4,.72,1.0)
for k in range(2):
    rod((4.45+.0*k,3.1-k*.13,.75),(4.62,3.24-k*.13,.75),.03,pale,7,.045)
rod((2.75,1.65,.71),(2.75,1.65,.9),.09,ochre,9)
rod((2.75,1.65,.9),(2.8,1.7,1.12),.014,oak,5)
shavings(3.5,3.6,.6,12)
lathe(5.9,-1.0)
shavings(5.8,-.3,.95,42)
for k in range(5):
    rod((7.75,-1.5+.0*k+k*.13,.08),(7.95,-1.5+k*.13,1.25),.045,[pale,honey][k%2],7,.03)
# Cradle ordered for the flat upstairs, with paint pots.
cradle(6.7,2.4,.25,honey,None,sky)
for k,c in enumerate([madder,sky,ochre]):
    rod((7.55,2.0+k*.27,.07),(7.55,2.0+k*.27,.27),.1,oak,9)
    rod((7.55,2.0+k*.27,.27),(7.55,2.0+k*.27,.285),.085,c,9)
# Glue stove, drawing desk and offcuts in the lit front corner.
stove(7.35,5.35,moss,1.35,-pi/2)
for k in range(2):
    rod((7.0,5.1+k*.45,1.18),(7.0,5.1+k*.45,1.42),.13,[ink,brass][k],10,.15)
table(3.6,5.55,2.0,.8)
sheet(3.4,5.55,.93,.95,.6,.1)
sheet(4.2,5.6,.935,.5,.55,-.2)
for k in range(3):
    rod((2.8,5.4+k*.12,.96),(3.0,5.75+k*.05,.96),.04,'f3e3b8',7)
stool(3.7,4.75)
barrel(5.6,5.65,.34,.75,oak,wood)
for k in range(7):
    a=k*.9
    rod((5.6+.14*cos(a),5.65+.14*sin(a),.75),(5.6+.3*cos(a),5.65+.3*sin(a),1.45+.1*(k%3)),.03,woods[k%6],6)
# Finished furniture shown behind the left window.
with place((-7.68,5.4,0),-pi/2):
    box(0,0,1.0,1.25,.7,1.9,pine,.025)
    box(0,0,1.98,1.4,.82,.12,ochre,.02)
    box(0,0,.12,1.36,.78,.14,oak,.02)
    for s in [-1,1]:
        box(s*.3,.36,1.02,.52,.04,1.55,moss,.01)
        rosette(s*.3,.39,1.35,.17)
        rosette(s*.3,.39,.7,.17,cream,madder)
        bead(s*.07,.41,1.0,.03,gold)
for k,(c,q) in enumerate([(honey,madder),(oak,sky),(pale,ochre)]):
    chair(-5.95+k*.72,5.75,.12*(k-1),c,q)
with place((-3.1,5.65,0)):
    # Round table and turned bowls.
    rod((0,0,.7),(0,0,.77),.5,oak,20)
    rod((0,0,.07),(0,0,.7),.09,honey,9)
    for k in range(3):
        a=k*2*pi/3
        beam(0,0,.3,.36*cos(a),.36*sin(a),.09,.07,honey)
    for k in range(3):
        a=k*2.1
        rod((.24*cos(a),.24*sin(a),.77),(.24*cos(a),.24*sin(a),.88),.07,woods[k],10,.14)
# Tool store.
shelf(-3.15,-5.85,2.2,1.75,3)
for t in range(3):
    for k in range(4):
        if t<2:
            plane(-3.9+k*.5,-5.8,.16+t*.545,.38,woods[(k+t*2)%6],pi/2+.0)
        else:
            jars(-3.9+k*.5,-5.8,1.25,2,.2)
# Drawers for nails and hinges.
with place((-5.3,-5.05,0),-pi/2):
    box(0,0,.72,2.1,.5,1.32,oak,.02)
    box(0,0,1.42,2.2,.58,.09,honey,.015)
    for i in range(7):
        for j in range(5):
            box((i-3)*.29,.26,.22+j*.25,.265,.05,.225,woods[(i*3+j*2)%5],0)
            bead((i-3)*.29,.3,.22+j*.25,.022,brass,1,5)
    jars(-.4,0,1.47,4)
    ship_model(.6,0,1.47,.6)
# Treadle grindstone.
with place((-2.6,-4.2,0),.4):
    for s in [-1,1]:
        for t in [-1,1]:
            beam(t*.5,s*.2,.06,t*.36,s*.17,.72,.09,oak)
        box(0,s*.17,.72,1.05,.08,.1,honey)
    rod((0,-.08,.74),(0,.08,.74),.4,'a7a194',20)
    rod((0,-.3,.74),(0,.3,.74),.03,ink,7)
    beam(0,.3,.74,.16,.3,.6,.04,ink)
    box(0,0,.34,.75,.26,.1,sky)
    box(0,.32,.12,.9,.16,.04,ochre,0,(0,.1,0))
barrel(-7.55,-5.7,.36,.85,oak,ochre)
barrel(-6.8,-5.75,.32,.7,honey,wood)
with place((-.65,-5.8,0)):
    # Sawdust sacks and a broom.
    for k in range(2):
        loft([[(k*.55+t*cos(q*pi/5),t*sin(q*pi/5),z) for q in range(10)] for z,t in [(.07,.2),(.25,.27),(.5,.24),(.66,.11),(.74,.16)]],[rope,'b99763'][k])
        rod((k*.55,0,.64),(k*.55,0,.68),.13,madder,8)
# Frame clamps, templates and a pit saw hang towards the board store.
with place((.6,-3.95,0),-pi/2):
    for z in [1.0,1.82]:
        box(0,.12,z,3.2,.08,.08,honey)
    for k in range(4):
        u=.15+k*.4
        line([(u-.14,.18,1.86),(u-.14,.18,1.15),(u+.14,.18,1.15),(u+.14,.18,1.86)],.03,[madder,oak,pine,honey][k],5)
    saw(-.9,.18,1.6,1.3)
    square(-1.35,1.02,.45,.18)
    poly_xz([(-.8,1.05),(-.2,1.05),(-.3,1.2),(-.5,1.24),(-.6,1.4),(-.75,1.4)],.17,.03,pale)
# Board store.
for x in [3.3,5.4,7.5]:
    for y in [-5.95,-4.95]:
        box(x,y,.95,.13,.13,1.86,wood,.012)
    for z in [.32,.92,1.5]:
        box(x,-5.45,z,.12,1.1,.1,oak)
for t,z in enumerate([.3,.9,1.48]):
    for k in range(4):
        for q in range(2 if t==2 else 3):
            L=r.uniform(4.2,4.8)
            box(5.45+r.uniform(-.1,.1),-5.83+k*.255,z+.1+q*.085,L,.24,.072,tint(woods[(t*2+k//2)%6],r.uniform(.86,1.12)))
for k in range(9):
    y=-4.25+k*.24
    h=1.9-.13*(k%3)
    box(7.86-.09*(k%2),y,h/2+.06,.06,.22,h,woods[(k*2)%6],0,(0,-.09,0))
trestle(4.0,-3.3,.6,0,.75)
trestle(5.9,-3.3,.6,0,.75)
for k in range(3):
    box(4.95,-3.55+k*.25,.71+.0*k,2.9,.235,.08,[pale,woods[1],pale][k])
saw(5.1,-3.05,.95,.8,.1)
for k in range(5):
    log((1.0+.34*(k%3)+.17*(k//3),-6.05,.23+.29*(k//3)),(1.0+.34*(k%3)+.17*(k//3),-5.0,.23+.29*(k//3)),.16)
shavings(4.4,-2.5,.6,12)
arm(-1.7,-1.8,2.05,0,.5)
arm(5.0,-1.8,1.95,0,-.45)
arm(-.0,-1.8,1.95,0,-.5)
post_lamp(1.95,4.4,2.5,1)
# Stairs follow the collision ramp.
sx=-W+1.33
for k in range(18):
    h=.09+k*3.2/18
    y=2.31-k*4.8/18
    box(sx,y,h,1.64,.279,.183,honey,.022)
    if k%2==0:
        loft([[(sx+.795+t*cos(q*pi/4),y+t*sin(q*pi/4),h+z) for q in range(8)] for z,t in [(.09,.05),(.3,.035),(.5,.065),(.7,.035),(.95,.05)]],oak)
        bead(sx+.795,y,h+.99,.066,madder)
beam(sx+.79,2.41,.966,sx+.79,-2.44,4.19,.12)
# Board offcuts below the high end of the flight.
boards_stack(sx-.05,-1.5,1.4,4,6,.08,pi/2)

kit.section='Room1'
with place((0,0,3.2)):
    boards(1,-D+.16,D-.16,'9c6c43')
    sill(1)
    box(sx+.86,0,.94,.13,4.8,.11,honey,.02)
    for k in range(13):
        y=-2.3+k*.383
        loft([[(sx+.86+t*cos(q*pi/4),y+t*sin(q*pi/4),z) for q in range(8)] for z,t in [(.07,.05),(.28,.03),(.48,.06),(.7,.03),(.9,.045)]],oak)
    # Landing.
    wall_y(-4.5,-6.15,-4.2)
    wall_y(-4.5,-2.8,2.6)
    wall_y(-4.5,4.0,6.15)
    def hanging(x,y,z,w,h,c,pal):
        # Woven panel facing +X.
        with place((x+.1,y,z),-pi/2):
            box(0,.03,0,w,.03,h,c)
            rod((-w/2-.1,.06,h/2),(w/2+.1,.06,h/2),.03,honey,6)
            for q in range(3):
                for t,col in [(1,pal[0]),(.6,pal[1])]:
                    box((q-1)*w*.31,.05+.012*(1-t),0,w*.19*t,.02,w*.19*t,col,0,(0,pi/4,0))
            for e in [-1,1]:
                box(0,.05,e*h*.4,w,.02,.04,pal[0])
            for q in range(round(w/.12)):
                box(-w/2+.06+q*.12,.03,-h/2-.05,.05,.02,.1,pal[0])
    wall_x(-4.42,8.1,0)
    runner(-5.35,0,.075,1.05,5.6,pine)
    box(-6.2,5.7,.46,2.2,.45,.08,honey,.012)
    for s in [-1,1]:
        box(-6.2+s*.95,5.7,.24,.08,.4,.4,oak)
    for k in range(4):
        for s in [-1,1]:
            box(-6.95+k*.45+s*.07,5.72,.13,.1,.26,.12,[ink,madder,oak,pine][k],.02)
    pot(-7.75,5.65,.07,.3)
    bouquet(-7.75,5.65,.6,.32,16)
    chest(-6.9,-5.75,1.3,0,madder)
    arm(-4.5,.3,1.95,-.5,0)

    # --- Flat of the master: a family of four, warm and painted. ---
    wall_y(3.2,.08,2.2)
    wall_y(3.2,3.9,6.15)
    runner(-.6,2.35,.075,1.5,2.5,madder)
    stove(2.35,.65,sky,1.95)
    box(-2.6,.5,.48,2.5,.7,.82,pine,.02)
    box(-2.6,.5,.92,2.62,.8,.07,pale,.015)
    for k in range(4):
        box(-3.5+k*.6,.86,.5,.52,.03,.62,moss)
        bead(-3.3+k*.6,.89,.6,.028,gold)
    pot(-3.5,.5,.95,.13)
    box(-2.7,.5,.98,.6,.36,.05,oak)
    for k in range(3):
        bead(-2.85+k*.16,.5,1.06,.08,[madder,moss,'e2a443'][k])
    rod((-1.75,.5,.95),(-1.75,.5,1.14),.17,brass,12,.19)
    box(-2.6,.18,1.62,2.5,.24,.06,honey)
    for k in range(9):
        rod((-3.6+k*.25,.13,1.77),(-3.6+k*.25,.16,1.77),.11,[cream,sky,cream,madder][k%4],12)
    # Painted dresser faces the room.
    barrel(.5,.5,.27,.62,oak,cream)
    barrel(-.15,.5,.3,.45,honey,madder)
    with place((-4.1,1.72,0),-pi/2):
      with place((-.35,-.4,0)):
        box(.35,.4,.95,1.5,.55,1.75,madder,.02)
        box(.35,.4,1.87,1.64,.66,.1,ochre,.02)
        for s in [-1,1]:
            box(.35+s*.37,.69,.95,.62,.04,1.4,cream,.01)
            rosette(.35+s*.37,.72,1.25,.2,ochre,madder)
            rosette(.35+s*.37,.72,.7,.2,sky,cream)
    table(-.7,5.0,2.3,1.0)
    box(-.7,5.0,.93,2.0,.42,.02,cream)
    for k in range(9):
        box(-1.58+k*.22,5.0,.942,.12,.12,.01,madder,0,(0,0,pi/4))
    for s in [-1,1]:
        for u in [-.65,.15,.8]:
            rod((-.7+u,5.0+s*.34,.925),(-.7+u,5.0+s*.34,.95),.14,[ochre,cream][s>0],12)
    pot(-.75,5.0,.95,.13)
    bouquet(-.75,5.0,1.15,.17,10)
    for k,(u,c,q) in enumerate([(-1.45,honey,madder),(-.65,oak,pine),(.1,pale,madder)]):
        chair(u,4.15,0,c,q)
    box(-.7,5.88,.46,2.2,.34,.08,honey,.015)
    for s in [-1,1]:
        box(-.7+s*.9,5.88,.25,.09,.3,.4,oak)
    chair(.95,5.0,pi/2,honey,sky)
    # Master's chest and a tall clock by the hall wall.
    with place((-4.15,5.45,0),-pi/2):
        box(0,0,1.0,.55,.45,1.9,oak,.02)
        box(0,.24,1.05,.34,.03,.8,wood)
        rod((0,.22,1.62),(0,.27,1.62),.19,cream,16)
        rod((0,.27,1.62),(0,.28,1.75),.012,ink,4)
        rod((0,.27,1.0),(0,.29,1.0),.09,gold,12)
        poly_xz([(-.33,1.93),(.33,1.93),(0,2.2)],0,.5,honey)
    shelf(2.3,5.8,1.3,1.5,3,pi)
    for t in range(3):
        jars(2.3,5.8,.15+t*.46,5,.22)
    # Bedroom.
    hanging(3.2,1.3,1.35,1.3,.8,pine,(ochre,cream))
    hanging(3.2,5.1,1.45,1.5,.75,madder,(cream,sky))
    hanging(2.6,-5.2,1.35,1.2,.8,slate,(sky,cream))
    boards_c=[madder,cream,ochre,pine]
    bed(6.5,1.25,1.8,2.15,madder,0,.44,honey,boards_c)
    for s in [-1,1]:
        box(6.5+s*1.2,.45,.35,.5,.45,.56,oak,.02)
    rod((7.7,.45,.63),(7.7,.45,.83),.045,cream,8)
    pot(5.3,.45,.63,.1)
    chest(4.1,.55,1.2,0,pine)
    bed(7.35,4.9,1.0,1.95,sky,pi,.38,pale,[cream,sky])
    bed(4.45,5.55,.95,1.85,ochre,pi/2,.38,pale,[cream,ochre])
    runner(5.6,3.15,.075,1.8,1.0,pine)
    # Rocking horse.
    with place((6.1,4.3,0),2.4):
        for s in [-1,1]:
            line([(-.5,s*.16,.2),(-.25,s*.16,.1),(.1,s*.16,.08),(.35,s*.16,.12),(.55,s*.16,.24)],.028,madder,5)
            for u in [-.25,.2]:
                rod((u*1.2,s*.16,.1),(u,s*.1,.45),.035,pale,6)
        box(0,0,.52,.62,.26,.24,pale,.05)
        beam(.24,0,.56,.42,0,.9,.17,pale)
        box(.52,0,.92,.3,.14,.16,pale,.03)
        box(-.02,0,.65,.26,.3,.05,sky)
        beam(.2,0,.72,.32,0,1.0,.06,madder)
        beam(-.32,0,.58,-.48,0,.35,.06,madder)
    arm(3.2,1.9,1.95,.45,0)
    arm(-1.0,0,1.95,0,.45)

    # --- Flat of three journeymen: plain, blue-green, full of ship work. ---
    wall_y(2.6,-6.15,-4.25)
    wall_y(2.6,-2.75,-.08)
    # Iron stove and its log basket.
    with place((-3.8,-5.55,0)):
        rod((0,0,.07),(0,0,.12),.5,stone,14)
        rod((0,0,.2),(0,0,.95),.34,ink,12,.3)
        rod((0,0,.95),(0,0,1.0),.36,slate,12)
        rod((0,0,1.0),(0,0,2.5),.085,ink,8)
        rod((-.13,0,1.0),(-.13,0,1.15),.1,brass,10)
        for k in range(3):
            rod((.6,-.25+k*.2,.15),(.95,-.25+k*.2,.15),.08,bark,7)
    # Drawing table under the tall window.
    with place((-.9,-5.45,0)):
        box(0,0,.95,2.3,1.05,.07,pale,.012,(-.16,0,0))
        for s in [-1,1]:
            box(s*.95,0,.48,.1,.8,.1,oak)
            for t in [-1,1]:
                box(s*.95,t*.33,.47,.09,.09,.86,oak)
        with place((0,0,0)):
            box(-.35,0,1.0,1.2,.78,.012,'9fc0bd',0,(-.16,0,0))
            for q,(u,v,w,d) in enumerate([(-.35,.0,.95,.02),(-.35,.2,.7,.02),(-.35,-.2,.8,.02),(-.7,0,.02,.5),(0,0,.02,.5)]):
                box(u,v,1.01-v*.16,w,d,.012,cream,0,(-.16,0,0))
            box(.62,0,1.0,.6,.7,.012,'f3e3b8',0,(-.16,0,0))
            box(.62,.1,.995,.4,.03,.015,madder,0,(-.16,0,.4))
    stool(-.9,-4.4)
    shelf(1.6,-5.8,1.5,1.55,2)
    ship_model(1.6,-5.8,1.64,.85)
    ship_model(1.3,-5.75,.17,.5)
    for k in range(8):
        h=r.uniform(.25,.4)
        box(1.05+k*.09,-5.8,.9+h/2,.075,.26,h,[pine,madder,sky,ochre,ink][k%5])
    for k in range(3):
        rod((1.95+k*.1,-6.0,.94),(1.95+k*.1,-5.6,.94),.05,'f3e3b8',7)
    # Round table with cards, bread and three mugs.
    with place((-1.0,-1.75,0)):
        rod((0,0,.72),(0,0,.8),.66,oak,20)
        rod((0,0,.07),(0,0,.72),.11,wood,9)
        box(0,0,.11,.9,.14,.1,wood)
        box(0,0,.11,.14,.9,.1,wood)
        bead(.05,.1,.88,.17,'c58a44',.55,9)
        for k in range(3):
            a=k*2.1+.5
            rod((.42*cos(a),.42*sin(a),.8),(.42*cos(a),.42*sin(a),.95),.06,[slate,madder,sky][k],9)
        for k in range(5):
            box(-.2+.09*k,-.22+.04*k,.806+.003*k,.1,.15,.006,cream,0,(0,0,k*.4))
    for k in range(3):
        a=k*2.1+.5
        with place((-1.0+1.0*cos(a),-1.75+.95*sin(a),0)):
            stool(0,0)
    runner(.9,-3.5,.075,2.0,1.0,sky)
    # A fiddle and coats on the wall that faces the window.
    with place((-4.4,-1.6,0),-pi/2):
        box(0,.03,1.6,1.6,.06,.12,honey)
        for k in range(3):
            rod((-.5+k*.5,.05,1.6),(-.5+k*.5,.18,1.6),.022,brass,5)
            loft([[(-.5+k*.5+q*f*cos(a*pi/4),.17+.09*sin(a*pi/4),z) for a in range(8)] for z,f,q in [(.7,1,.22),(1.2,1,.18),(1.56,1,.1)]],[slate,pine,oak][k])
    # Fiddle, coiled ropes and a chart by the hammock.
    with place((2.7,-1.4,0),-pi/2):
        box(0,.03,1.72,2.2,.06,.1,honey)
        for z,t in [(1.0,.17),(1.24,.14)]:
            rod((-.7,.04,z),(-.7,.13,z),t,'b0602f',12)
        box(-.7,.13,1.5,.05,.04,.55,wood)
        for q,c in [(0,rope),(.38,'b99763')]:
            for k in range(10):
                a,b=k*pi/5,(k+1)*pi/5
                rod((q+.14*cos(a),.1,1.42+.26*sin(a)),(q+.14*cos(b),.1,1.42+.26*sin(b)),.035,c,5)
        box(.85,.05,1.35,.5,.03,.6,'f3e3b8')
        for k in range(3):
            box(.85+.05*k,.075,1.2+.14*k,.32-.06*k,.01,.03,[sky,madder,blue][k],0,(0,.3*k,0))
    # Two plain beds and a hammock slung between posts.
    bed(4.0,-5.05,1.0,2.0,pine,0,.38,oak,[moss,pine])
    bed(6.0,-5.05,1.0,2.0,slate,0,.38,oak,[sky,cream])
    chest(5.0,-5.8,.7,0,oak)
    chest(7.55,-5.7,.95,0,sky)
    for x in [4.2,7.6]:
        box(x,-1.35,.85,.14,.14,1.6,wood,.015)
        box(x,-1.35,.11,.6,.6,.1,oak,.015)
        for t in [-1,1]:
            beam(x,-1.35+t*.26,.14,x,-1.35,.7,.07,oak)
    n=12
    span=2.6
    def hang(u): return .62+.62*(2*u/span)**2
    for k in range(n):
        u0,u1=-span/2+k*span/n,-span/2+(k+1)*span/n
        for q in range(4):
            v=(q-1.5)*.24
            dz=.09*(abs(q-1.5)-.5)
            z0,z1=hang(u0)+dz,hang(u1)+dz
            box(5.9+(u0+u1)/2,-1.35+v,(z0+z1)/2,sqrt((u1-u0)**2+(z1-z0)**2)+.02,.235,.04,[sky,cream][k%2] if q in(1,2) else madder,0,(0,-atan2(z1-z0,u1-u0),0))
    for s in [-1,1]:
        for q in range(4):
            rod((5.9+s*1.3,-1.35+(q-1.5)*.24,hang(1.3)),(5.9+s*1.68,-1.35,1.5),.014,rope,4)
    box(5.0,-1.35,.98,.42,.44,.12,cream,.05,(0,.5,0))
    # Sea chest used as a table, boots, a plane for sharpening.
    box(7.4,-2.7,.4,.8,.55,.6,oak,.02)
    plane(7.4,-2.7,.7,.36,honey,.5)
    arm(2.6,-2.55,1.95,.45,0)
    arm(1.4,0,1.95,0,-.5)

# ==== yard ================================================================
kit.section='Yard'
for j in range(6):
    n=20
    for i in range(n):
        x=(i+.5+(j%2)*.4-.2)*2*(W+.5)/n-(W+.5)
        box(x,D+.3+j*.5,.045,.87,.49,.105,tint('b3a78f',r.uniform(.72,1.12)),.018)
# Boards for sale by the left window.
boards_stack(-6.0,D+.85,3.9,4,5,.12,0,.25)
box(-7.0,D+.85,.86,.5,.3,.05,cream)
# Painted chest and finished chairs flank the gate.
chest(-3.35,D+1.0,1.35,0,sky)
bouquet(-3.35,D+1.02,.86,.22,12)
for k,(x,y,a,c,q) in enumerate([(3.35,.85,.15,honey,madder),(4.15,.9,-.1,oak,pine),(4.95,.8,.1,pale,sky)]):
    chair(x,D+y,a,c,q)
chair(4.55,D+1.55,.35,honey,ochre)
# Log on trestles with a two-man saw halfway through.
with place((6.2,D+2.35,0),.06):
    for s in [-1,1]:
        with place((s*1.0,0,0)):
            for t in [-1,1]:
                beam(-.0,t*.5,.08,0,-t*.38,1.12,.11,oak)
            box(0,0,.28,.09,.8,.09,honey)
    box(0,0,.5,2.0,.08,.09,wood)
    log((-1.85,0,.93),(1.75,0,.93),.28)
    with place((-.35,0,0),pi/2):
        poly_xz([(-1.0,.98),(-.5,.9),(0,.87),(.5,.9),(1.0,.98),(1.0,1.16),(-1.0,1.16)],0,.035,steel)
        for k in range(17):
            u=-.96+k*.12
            b=.87+.11*u*u
            poly_xz([(u-.05,b+.01),(u,b-.06),(u+.05,b+.01)],0,.035,steel)
        for s in [-1,1]:
            rod((s*.97,0,1.05),(s*.97,0,1.5),.035,madder,8)
    for k in range(3):
        rod((-.35,.2*(k-1),.09),(-.35,.2*(k-1),.12+.08*(k==1)),.36,pale,9,.08)
shavings(5.8,D+2.35,.75,24,.1)
for s in [-1,1]:
    pot(s*(W+.05),D+.55,.09,.38)
    bouquet(s*(W+.05),D+.55,.72,.42,24)
# Working yard: beaten earth, chips and seasoning piles.
for j in range(6):
    for i in range(16):
        box((i-7.5)*1.1,-D-.3-j*.55,.035,1.09,.54,.09,tint('b39a72',r.uniform(.84,1.08)))
shavings(.6,-8.35,1.5,34,.085)
def pile(x,y,length,a=0,rows=8):
    with place((x,y,0),a):
        for s in [-1,1]:
            for t in [-1,1]:
                box(s*length*.4,t*.72,1.05,.13,.13,2.0,wood,.012)
        boards_stack(0,0,length,5,rows,.14,0,.24)
        shake_plane(-length/2-.1,length/2+.1,1.1,1.86,-1.1,2.36)
pile(5.7,-8.7,4.2)
with place((-5.6,-8.8,0)):
    for k in range(10):
        row=0 if k<4 else (1 if k<7 else 2)
        q=[0,1,2,3,0,1,2,0,1][min(k,8)]
        if k==9:
            continue
        log((-1.9,(q-1.5+row*.5)*.5,.33+row*.42),(1.9+r.uniform(-.2,.2),(q-1.5+row*.5)*.5,.33+row*.42),.24)
    for s in [-1,1]:
        for t in [-1,1]:
            box(s*1.3,t*1.05,.5,.1,.1,.9,oak)
# Chopping block, adze and a tar kettle.
log((.0,-9.0,.08),(.0,-9.0,.62),.32)
rod((.05,-9.0,.95),(.5,-8.8,1.12),.025,honey,6)
box(.02,-9.0,.76,.08,.2,.24,steel)
for k in range(9):
    a=k*.7
    rod((1.2+.35*cos(a),-8.6+.35*sin(a),.13),(1.2+.62*cos(a),-8.6+.62*sin(a),.13),.06,r.choice(woods),6)
barrel(-2.2,-7.25,.42,1.0,oak,'5b93a0')
# Side lanes: mast timber on the right, firewood on the left.
for i in range(9):
    for j in range(3):
        box(W+.75+j*1.05,-4.6+i*1.1,.035,1.04,1.09,.09,tint('b39a72',r.uniform(.84,1.08)))
with place((W+2.1,-.4,0),pi/2):
    for s in [-1,1]:
        trestle(s*2.6,0,.62,0,1.2)
    log((-3.9,-.28,.86),(4.0,-.28,.86),.21)
    rod((-3.6,.28,.86),(3.9,.28,.86),.2,pale,8,.13)
    for k in range(4):
        rod((-2.4+k*1.5,.28,.86),(-2.3+k*1.5,.28,.86),.215-.012*k,madder,8)
shavings(W+2.1,.4,1.3,26,.085)
for k in range(33):
    row=k//11
    rod((-W-.95,-3.6+(k%11)*.24+row*.05,.16+row*.21),(-W-.35,-3.6+(k%11)*.24+row*.05,.16+row*.21),.105,r.choice([bark,oak,'9a6743']),7)
for y in [-3.85,-.9]:
    box(-W-.65,y,.45,.5,.1,.9,wood)
total=sum(sum(len(f)-2 for f in p[1]) for p in kit.parts.values())
print('carpentry.glb total triangles',total)
kit.export('carpentry.blend','carpentry.glb')
