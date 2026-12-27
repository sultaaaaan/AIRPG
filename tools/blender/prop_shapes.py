"""Shapes of joiner's and weaver's things shared by the asset library and the house generators."""
from building_parts import *

pine,moss,madder,ochre,sky='35583f','8c9a4c','b0402c','d9a03c','5d8f96'
woods=['d8ab6a','b67a44','e3c18a','8f5735','c99257','a4663c']
pale,steel,bark='e6c48c','8d949a','5c4030'
rope='cea465'

def rosette(x,y,z,t,c=ochre,mid=madder):
    rod((x,y-.02,z),(x,y+.03,z),t,c,12)
    for k in range(6):
        a=k*pi/3
        poly_xz([(x+t*.2*cos(a-.9),z+t*.2*sin(a-.9)),(x+t*.86*cos(a),z+t*.86*sin(a)),(x+t*.2*cos(a+.9),z+t*.2*sin(a+.9))],y+.045,.03,mid)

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

def log(a,b,t):
    a,b=Vector(a),Vector(b)
    v=(b-a).normalized()*.03
    rod(a,b,t,tint(bark,r.uniform(.85,1.2)),10,t*.95)
    rod(a-v,b+v,t*.86,pale,10)
    rod(a-v*1.3,b+v*1.3,t*.45,honey,8)

def trestle(x,y,h,a=0,w=.9):
    with place((x,y,0),a):
        box(0,0,h,.13,w,.12,oak,.012)
        for s in [-1,1]:
            for t in [-1,1]:
                beam(t*.26,s*w*.36,.04,0,s*w*.36,h,.08,honey)
            box(0,s*w*.36,h*.42,.34,.05,.07,oak)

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

def sheet(x,y,z,w,d,a=0):
    # Shop drawing with ink lines.
    with place((x,y,z),a):
        box(0,0,0,w,d,.012,'f3e3b8')
        for k in range(4):
            box(0,(k-1.5)*d*.2,.009,w*(.75-.13*(k%2)),.014,.006,blue)
        box(-w*.2,0,.009,.014,d*.7,.006,madder)

def loom(x,y,a,b):
    with place((x,y,0)):
        for s in [-1,1]:
            box(s*1.15,-.55,1.32,.17,.2,2.56,oak,.02)
            box(s*1.15,.72,.5,.16,.17,.94,wood,.015)
            box(s*1.15,.08,.42,.13,1.3,.15,wood)
            beam(s*1.15,.7,.36,s*1.15,-.55,1.66,.115)
            for z in [.96,2.47]:
                rod((s*1.24,-.55,z),(s*1.34,-.55,z),.17,brass,10)
        for z,yy in [(2.47,-.55),(.96,-.55),(.88,.74)]:
            rod((-1.26,yy,z),(1.26,yy,z),.105,honey,10)
        for k in range(37):
            u=(k-18)*.054
            rod((u,-.55,1),(u,-.55,2.46),.015,cream if k%4 else b,4)
        # Beater and heddle bars.
        for z in [1.62,1.9]:
            box(0,-.42,z,2.12,.07,.07,wood)
        for k in range(12):
            box((k-5.5)*.176,.1,.985,.176,1.3,.05,a if k%4 else b)
            box((k-5.5)*.176,.8,.66,.176,.055,.64,a if k%4 else b)
        for k in range(3):
            box(0,.24+k*.17,1.014,2.0,.045,.012,cream if k!=1 else brass)
        box(.42,.5,1.05,.36,.1,.07,honey,.03)
        rod((.31,.5,1.09),(.53,.5,1.09),.045,b,8)

def vat(x,y,c,stone_base=True):
    with place((x,y,0)):
        if stone_base:
            for row in range(2):
                for k in range(14):
                    a=(k+.5*(row%2))*2*pi/14
                    box(.93*cos(a),.93*sin(a),.17+row*.225,.24,.42,.215,r.choice(['94503a','ab6446','85452f']),.02,(0,0,a))
        rod((0,0,.46 if stone_base else .06),(0,0,1.2),.88,oak,20,.95)
        for k in range(20):
            a=(k+.5)*pi/10
            box(.945*cos(a),.945*sin(a),.84,.09,.272,.76,tint(oak,r.uniform(.84,1.2)),.012,(0,0,a))
        for z in [.62,1.08]:
            for k in range(20):
                a=(k+.5)*pi/10
                box(1.0*cos(a),1.0*sin(a),z,.035,.32,.085,ink,0,(0,0,a))
        rod((0,0,1.2),(0,0,1.235),.89,c,20)
        for f,q in [(.62,1.25),(.32,.9)]:
            rod((.1,-.08,1.232),(.1,-.08,1.236+.004*f),f,tint(c,q),16)
        rod((.38,.1,1.1),(.72,.52,2.3),.045,honey,7)
        # Half a cloth is pulled over the rim.
        box(-.3,.97,.98,.62,.05,.5,tint(c,1.12),.01)
        box(-.3,.8,1.245,.62,.38,.04,tint(c,1.12),.01)

def yarn_shelf(x,y,i,dye):
    with place((x,y,0)):
        for s in [-1,0,1]:
            box(s*1.4,0,1.12,.12,.74,2.2,oak,.018)
        box(0,.34,1.12,2.8,.06,2.16,wood)
        for j in range(4):
            box(0,0,.17+j*.66,2.92,.76,.1,honey,.015)
            if j==3:
                continue
            for s in [-1,1]:
                c=dye[(i+j*2+(s>0))%7]
                for k in range(4):
                    for q in range(2):
                        rod((s*.7+(k-1.5)*.29,-.31,.37+j*.66+q*.23),(s*.7+(k-1.5)*.29,.29,.37+j*.66+q*.23),.128,tint(c,r.uniform(.84,1.2)),8)

def reel(x,y,c):
    # Upright warping mill with a spiral of warp thread.
    with place((x,y,0)):
        rod((0,0,.07),(0,0,2.25),.075,wood)
        for a in [0,pi/2]:
            box(0,0,.12,1.9,.17,.14,oak,.02,(0,0,a))
        for k in range(8):
            a=k*pi/4
            rod((.8*cos(a),.8*sin(a),.33),(.8*cos(a),.8*sin(a),2.05),.045,honey,6)
            for z in [.38,2.0]:
                rod((0,0,z),(.82*cos(a),.82*sin(a),z),.035,oak,5)
        for k in range(88):
            a,b=k*pi/4,(k+1)*pi/4
            z=.5+k*.0155
            rod((.84*cos(a),.84*sin(a),z),(.84*cos(b),.84*sin(b),z+.0155),.04,c if (k//8)%3 else cream,5)

def skein(x,y,z,c,length=.72,t=.1):
    # Two hanging strands tied near the lower end.
    for s in [-1,1]:
        rod((x+s*t*.62,y,z),(x+s*t*.5,y,z-length),t,tint(c,1+.09*s),7,t*.72)
    rod((x,y,z-length*.73),(x,y,z-length*.66),t*1.55,cream,8)

def roll(x,y,z,t,c,length=1.0):
    rod((x,y-length/2,z),(x,y+length/2,z),t,c,12)
    rod((x,y-length/2-.05,z),(x,y+length/2+.05,z),t*.33,wood,8)
    rod((x,y-.05,z),(x,y+.05,z),t+.01,rope,12)

