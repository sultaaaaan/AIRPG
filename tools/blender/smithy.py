"""Smithy 0002. Metres, local +Y towards the western street, the working yard is on +X."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import building_parts as kit
from building_parts import *

kit.begin(2)
W, D = 8.4, 6.45
TOP, PITCH = 7.07, .6
EAVE = 2.84
rubble = ['9c8a76','87796b','b09b80','75695f','a58d70','938478','bba98c']
slates = ['3a3b42','45464d','505157','33353d','5b5a5c','484542','3f444c']
copper = ['b5673a','c97b45','a65a34','d08a52']
patina = ['5d9683','6fa690','4f8475']
steel, pale, iron, rust = '8d99a3', 'c3ccd0', '35353c', '8a4a30'
leather, coal = '7a4128', '26242b'
fire = ['f0500c','ff8a1c','d92f08','ffb52e','f56a10']

def height(y):
    return TOP-PITCH*abs(y)

@contextmanager
def glow():
    saved=kit.section
    kit.section=saved+'Glow'
    yield
    kit.section=saved

def slab(x,y,z,w,d,h,c,angle=0):
    box(x,y,z,w,d,h,c,min(w,d,h)*.12,(0,0,angle))

def quad(poly,y,d,c):
    poly_xz(poly,y,d,c)

# ---------------------------------------------------------------- forge goods

def anvil(x,y,z,k=1,angle=0,c=steel,face=pale):
    # Horn towards local -X.
    with place((x,y,z),angle):
        box(0,0,.09*k,1.0*k,.56*k,.18*k,tint(c,.8),.03*k)
        loft([[(a*sx*k,b*sy*k,h*k) for sx,sy in [(-1,-1),(1,-1),(1,1),(-1,1)]]
              for h,a,b in [(.17,.42,.24),(.3,.25,.16),(.42,.25,.16),(.56,.48,.21),(.8,.52,.22)]],c)
        box(.17*k,0,.84*k,1.12*k,.47*k,.13*k,face,.02*k)
        rod((-.39*k,0,.77*k),(-1.06*k,0,.86*k),.2*k,c,10,.03*k)
        box(.6*k,0,.915*k,.09*k,.09*k,.012*k,ink)

def hammer(a,b,k,c=steel):
    # Handle from a to b, head at b across the handle in the XZ plane.
    a,b=Vector(a),Vector(b)
    rod(a,b,.034*k,honey,7,.026*k)
    v=(b-a).normalized()
    q=v.cross(Vector((0,1,0))).normalized()
    if q.length<.1:
        q=Vector((1,0,0))
    rod(b-q*.2*k,b+q*.12*k,.083*k,c,8)
    rod(b+q*.12*k,b+q*.24*k,.078*k,tint(c,.8),8,.03*k)
    for t in (-.2,-.15):
        rod(b+q*t*k,b+q*(t+.03)*k,.096*k,pale,8)

def tongs(x,y,z,length=.8,c=iron):
    # Hanging from the reins, jaws down.
    for s in (-1,1):
        line([(x+s*.075,y,z),(x+s*.045,y,z-length*.68),(x-s*.05,y,z-length*.8),(x-s*.015,y,z-length)],.016,c,5)
    bead(x,y+.015,z-length*.72,.034,brass,1,6)

def shoe(x,y,z,t=.15,c=steel):
    pts=[(x+t*.86*sin(a*pi/8)*(1.05 if abs(a)<5 else .94),y,z+t*1.08*cos(a*pi/8)) for a in range(-6,7,2)]
    line(pts,t*.19,c,4)

def sword(x,y,z,length=1.05,c=pale,grip=red,wide=.045):
    # Point down on the XZ plane.
    quad([(x-wide*.25,z),(x+wide*.25,z),(x+wide,z+.14),(x+wide,z+length),(x-wide,z+length),(x-wide,z+.14)],y,.026,c)
    box(x,y+.016,z+length*.56,wide*.45,.012,length*.78,steel)
    box(x,y,z+length+.02,.29,.06,.055,brass)
    rod((x,y,z+length+.04),(x,y,z+length+.24),.026,grip,6)
    bead(x,y,z+length+.27,.045,gold,1,6)

def grating(x,y,z,w,h,c=iron):
    for s in (-1,1):
        box(x+s*w/2,y,z+h/2,.06,.05,h+.06,c)
        box(x,y,z+h/2+s*h/2,w,.05,.06,c)
    for k in range(1,5):
        rod((x-w/2+k*w/5,y,z),(x-w/2+k*w/5,y,z+h+.16),.02,c,5)
        rod((x-w/2+k*w/5,y,z+h+.14),(x-w/2+k*w/5,y,z+h+.27),.04,brass,5,.004)
    for k in (1,2):
        box(x,y+.02,z+k*h/3,w,.03,.04,c)
    for sx in (-1,1):
        line([(x+sx*(.05+.1*(1-cos(a*pi/4))),y+.035,z+h/2+.13*sin(a*pi/4)) for a in range(8)],.016,brass,4)

def barrel(x,y,z=.07,t=.4,h=.9,water=None):
    with place((x,y,z)):
        loft([[(t*f*cos(k*pi/7),t*f*sin(k*pi/7),h*v) for k in range(14)]
              for v,f in [(0,.84),(.5,1),(1,.86)]],oak)
        for k in range(14):
            a=k*pi/7
            box(t*.985*cos(a),t*.985*sin(a),h*.5,.012,.03,h*.62,wood,0,(0,0,a))
        for v,f in [(.12,.9),(.36,.99),(.66,.99),(.9,.91)]:
            rod((0,0,h*v-.025),(0,0,h*v+.03),t*f+.018,iron,14)
        if water:
            rod((0,0,h),(0,0,h+.05),t*.89,honey,14)
            rod((0,0,h+.03),(0,0,h+.058),t*.76,water,14)

def stump(x,y,t=.44,h=.52):
    rod((x,y,.06),(x,y,h),t*1.1,wood,12,t)
    rod((x,y,h),(x,y,h+.025),t*.96,honey,12)
    rod((x,y,h+.02),(x,y,h+.03),t*.6,oak,12)
    for z in (.17,h-.12):
        rod((x,y,z),(x,y,z+.06),t*1.1,iron,12,t*1.09)

def heap(x,y,z,a,b,h,colors,n=60,size=.13):
    loft([[(x+a*f*cos(k*pi/6),y+b*f*sin(k*pi/6),z+h*v) for k in range(12)] for v,f in [(0,1),(.45,.74),(.88,.28)]],colors[0])
    for k in range(n):
        t=r.random()*2*pi
        f=sqrt(r.random())
        bead(x+a*f*cos(t),y+b*f*sin(t),z+h*(1-f)*.92+size*.3,size*r.uniform(.6,1.25),r.choice(colors),.8,5)

def firewood(x,y,z,length,rows,wide,along=True):
    # Split logs with pale ends, stacked in a pile.
    for j in range(rows):
        n=int(wide/.2)-(j%2)
        for k in range(n):
            u=(k-(n-1)/2)*.2
            t=r.uniform(.082,.1)
            a,b=((x-length/2,y+u,z+.1+j*.175),(x+length/2,y+u,z+.1+j*.175)) if along else ((x+u,y-length/2,z+.1+j*.175),(x+u,y+length/2,z+.1+j*.175))
            rod(a,b,t,r.choice([oak,'9a6743','75472d']),6)
            va,vb=Vector(a),Vector(b)
            e=(vb-va).normalized()*.012
            rod(va-e,vb+e,t*.74,r.choice(['d8a86c','c9955a']),6)

def cresset(x,y,z,k=1):
    # Iron fire basket.
    rod((x,y,z-.34*k),(x,y,z-.2*k),.05*k,iron,8,.17*k)
    for h,t in [(-.18,.19),(.02,.26),(.2,.31)]:
        rod((x,y,z+h*k-.02),(x,y,z+h*k+.025),t*k,iron,10)
    for j in range(8):
        a=j*pi/4
        rod((x+.18*k*cos(a),y+.18*k*sin(a),z-.18*k),(x+.33*k*cos(a),y+.33*k*sin(a),z+.31*k),.021*k,iron,5)
    with glow():
        rod((x,y,z+.1*k),(x,y,z+.24*k),.24*k,fire[2],9,.26*k)
        for j in range(8):
            a=j*2.4
            f=.17*k*(j%3)/2
            rod((x+f*cos(a),y+f*sin(a),z+.2*k),(x+f*.6*cos(a),y+f*.6*sin(a),z+(.5+.16*(j%3==0))*k),.09*k,fire[j%5],6,.008)

# ------------------------------------------------------------------- masonry

def free(z0,z1,half,holes):
    spans=[(-half,half)]
    for x,q,w,h in holes:
        a=w/2
        if z1<q-.1 or z0>q+h+.1:
            continue
        spring=q+h-a*.7
        if z0>spring:
            a*=sqrt(max(.05,1-((z0-spring)/(a*.7+.1))**2))
        out=[]
        for l,m in spans:
            if x+a+.1<=l or x-a-.1>=m:
                out.append((l,m))
                continue
            if x-a-.1>l:
                out.append((l,x-a-.1))
            if x+a+.1<m:
                out.append((x+a+.1,m))
        spans=out
    return spans

def masonry(length,holes,z0,z1,skip=0,gable=False):
    count=round((z1-z0)/.37)
    step=(z1-z0)/count
    for j in range(count):
        a=z0+j*step
        half=length/2
        if gable:
            half=min(half,(TOP-.2-a-step)/PITCH)
            if half<.3:
                continue
        gaps=holes+([(0,-.5,skip*2-.2,4)] if skip else [])
        for l,m in free(a,a+step,half,gaps):
            x=l
            while m-x>.09:
                w=min(m-x,r.uniform(.42,1.05))
                if m-x-w<.24:
                    w=m-x
                box(x+w/2,r.uniform(-.015,.035),a+step/2,w-.022,.22,step-.022,tint(r.choice(rubble),r.uniform(.86,1.12)*(1 if j or gable else .78)),.035)
                x+=w

def light_hole(x,z,w,h):
    # Leaded window with a ring of wedge stones and an iron guard.
    window(x,.05,z,w,h,False,False)
    a=w/2
    spring=z+h-a*.7
    for k in range(9):
        t=pi*(k+.5)/9
        box(x+(a+.17)*cos(t),.09,spring+(a*.7+.17)*sin(t),.24,.27,.27,tint('c4ab86',r.uniform(.88,1.1)),.025,(0,-t,0))
    for s in (-1,1):
        rod((x+s*a*.5,.27,z+.05),(x+s*a*.5,.27,z+h-.2),.019,iron,5)
    box(x,.27,z+h*.36,w,.03,.05,iron)

def post(x,z0,z1,braces=True,limit=99):
    box(x,.15,(z0+z1)/2,.29,.3,z1-z0,oak,.03)
    for z in (z0+.5,z1-.5):
        box(x,.17,z,.33,.32,.085,iron)
        for s in (-1,1):
            bead(x+s*.1,.335,z,.03,pale,1,5)
    if braces:
        for s in (-1,1):
            if abs(x+s*.6)<limit:
                beam(x,.17,z1-.82,x+s*.56,.17,z1-.14,.16,oak)

def wall(length,xs,posts,z=.95,w=1.32,h=1.78,skip=0):
    holes=[(x,z,w,h) for x in xs]
    if skip:
        for s in (-1,1):
            a=length/2-skip
            mid=s*(length/2+skip)/2
            with place((mid,0,0)):
                pierced_wall(a,-.15,.3,0,3.2,[(x-mid,q,u,v) for x,q,u,v in holes if x*s>0],'75695f')
    else:
        pierced_wall(length,-.15,.3,0,3.2,holes,'75695f')
    masonry(length,holes,0,3.12,skip)
    for x in xs:
        light_hole(x,z,w,h)
    for x in posts:
        post(x,.36,3.05,True,length/2)
        box(x,.12,.18,.5,.42,.38,tint('9b8b7a',.9),.04)
    box(0,.14,3.05,length+.3,.3,.26,wood,.025)

kit.section='Exterior0'
with place((0,D,0)):
    wall(2*W,[-6.85,-4.15,4.15,6.85],[-8.24,-5.5,-2.85,2.85,5.5,8.24],.98,1.4,1.72,1.7)
    box(0,-.15,2.87,3.4,.3,.66,'75695f')
    for s in (-1,1):
        # Gate piers of heavy blocks. The leaves are folded back against them.
        box(s*1.63,-.1,1.25,.14,.4,2.5,wood)
        for k in range(8):
            c=tint(r.choice(rubble),r.uniform(.9,1.12))
            t=.14 if k==0 else (.05 if k%2 else 0)
            box(s*(2.17+t/2),.62,.17+k*.335,.82+t,1.15+t,.33,c,.045)
        for k in range(5):
            box(s*1.655,.19+k*.226,1.28,.075,.217,2.3,tint('a34a2c',r.uniform(.9,1.1)),.012)
        for z in (.42,1.3,2.12):
            box(s*1.606,.64,z,.03,1.1,.12,iron)
            for k in range(4):
                bead(s*1.59,.22+k*.28,z,.033,pale,1,5)
        # Horseshoes nailed to the leaves and the piers.
        with place((s*1.6,.64,0),s*pi/2):
            shoe(0,0,1.7,.2,brass)
        with place((s*2.17,1.24,0)):
            shoe(0,0,1.95,.21,pale)
        # Fire baskets on iron arms.
        beam(s*2.6,1.0,2.5,s*3.08,1.0,2.2,.07,ink)
        rod((s*2.55,1.0,2.02),(s*3.1,1.0,2.02),.035,iron)
        cresset(s*3.1,1.0,2.36,1.15)
    box(0,1.02,2.93,5.5,.34,.44,oak,.035)
    for s in (-1,1):
        box(s*2.17,.55,2.93,.42,1.3,.44,wood,.03)
        for x in (.9,2.62):
            box(s*x,1.02,2.93,.12,.38,.48,iron)
    for k in range(-4,5):
        shoe(k*.27,1.21,2.93,.1,pale if k%2 else gold)
    box(0,.62,.06,3.2,1.25,.1,'8d8378',.02)
    # Wares outside: a wheel, a rail of tools, a water butt and one green tub.
    barrel(-5.5,.85,.08,.42,1.0,'4f8a96')
    pot(5.5,.82,.08,.46)
    bouquet(5.5,.82,.86,.48,24)
    for x,t in [(7.2,.68),(6.62,.5)]:
        with place((x,.62 if t>.6 else .84,0)):
            for k in range(16):
                a,b=k*pi/8,(k+1)*pi/8
                rod((t*cos(a),0,.08+t+t*sin(a)),(t*cos(b),0,.08+t+t*sin(b)),.052,iron,5)
                rod((t*.92*cos(a),0,.08+t+t*.92*sin(a)),(t*.92*cos(b),0,.08+t+t*.92*sin(b)),.052,honey,5)
            for k in range(8):
                rod((0,0,.08+t),(t*.9*cos(k*pi/4),0,.08+t+t*.9*sin(k*pi/4)),.034,oak,5)
            rod((0,-.1,.08+t),(0,.12,.08+t),.12,red,8)
    with place((-7.0,.62,0)):
        for s in (-1,1):
            box(s*.92,0,.72,.12,.14,1.4,oak)
            beam(s*.92,-.3,.1,s*.92,0,.9,.08)
        for z in (.45,1.3):
            box(0,0,z,1.95,.1,.1,honey)
        for k in range(4):
            u=(k-1.5)*.42
            if k%2:
                rod((u,.12,.1),(u,.1,1.55),.026,honey,6)
                quad([(u-.17,.12),(u+.17,.12),(u+.17,.46),(u-.17,.46)],.15,.04,steel)
            else:
                rod((u,.12,.4),(u,.1,1.72),.026,honey,6)
                for q in range(4):
                    rod((u+(q-1.5)*.1,.13,.1),(u+(q-1.5)*.1,.12,.42),.016,iron,5)
                box(u,.12,.42,.36,.04,.05,iron)
with place((0,-D,0),pi):
    wall(2*W,[-6.85,-4.4,4.15,6.85],[-8.24,-5.6,-2.85,2.85,5.5,8.24],1.02,1.3,1.65)
with place((-W,0,0),pi/2):
    wall(2*D,[-4.2,0,4.2],[-6.29,-2.1,2.1,6.29],1.15,1.3,1.5)
with place((W,0,0),-pi/2):
    # Tall workshop lights towards the yard.
    wall(2*D,[-4.72,-1.6,1.6,4.72],[-6.29,-3.16,0,3.16,6.29],.6,1.62,2.3)

# External chimney base.
def stack(z0,z1,w,d,y,course=.37):
    n=max(1,round((z1-z0)/course))
    h=(z1-z0)/n
    box(-1.2,y,(z0+z1)/2,w-.12,d-.12,z1-z0,'6d625a')
    for j in range(n):
        z=z0+(j+.5)*h
        q=j%2
        for s in (-1,1):
            m=max(2,round(w/.62))
            for k in range(m):
                a=-w/2+w*(k+.5)/m
                box(-1.2+a,y+s*(d/2-.09),z,w/m-.02,.24,h-.02,tint(r.choice(rubble),r.uniform(.84,1.12)),.032)
            box(-1.2+s*(w/2-.09),y,z,.24,d-.34 if q else d-.42,h-.02,tint(r.choice(rubble),r.uniform(.84,1.12)),.032)
stack(0,3.2,3.1,1.3,-D-.62)
# Weathered ash door at the back of the flue.
box(-1.2,-D-1.3,.72,.9,.08,.9,iron,.02)
for z in (.5,.95):
    box(-1.2,-D-1.35,z,1.0,.05,.08,rust)

# ---------------------------------------------------------------------- roof
kit.section='Roof'

def slating(x0,x1,ya,za,yb,zb,paint,step=.42):
    # Overlapping courses from the upper edge (ya, za) to the lower one (yb, zb).
    s=1 if yb>ya else -1
    run,fall=abs(yb-ya),za-zb
    sl=sqrt(run*run+fall*fall)
    pitch=atan2(fall,run)
    count=round(sl/step)
    m=Euler((-s*(pitch+.07),0,0)).to_matrix()
    for j in range(count):
        v=(j+.5)/count
        num=round((x1-x0)/.46)+j%2
        width=(x1-x0)/num
        for i in range(num):
            x=x0+(i+.5)*width
            k=width*.488
            t=sl/count*.62
            low=t*r.uniform(.9,1.12)
            pts=[(-k,-t),(k,-t),(k,low*.8),(k*.8,low),(-k*.86,low*.96),(-k,low*.75)]
            o=Vector((x,ya+(yb-ya)*v,za-fall*v+.075+r.uniform(-.016,.022)))
            loft([[m@Vector((a,b*s,h))+o for a,b in (pts if s==1 else pts[::-1])] for h in (-.05,.04)],tint(paint(x,v),r.uniform(.84,1.12)),shade=False)
    return pitch,sl

patches={1:[(-6.6,-4.3,.48,.78),(3.3,4.6,.2,.42),(5.6,7.7,.62,.86)],-1:[(-7.6,-5.7,.2,.5),(1.7,4.2,.55,.8),(5.9,7.2,.1,.3)]}
def dark(s):
    def paint(x,v):
        for k,(a,b,c,d) in enumerate(patches[s]):
            if a<x<b and c<v<d:
                return r.choice(copper if (k+(s>0))%2 else patina)
        return r.choice(slates)
    return paint
HALF=W+.48
OUT=(TOP-EAVE)/PITCH
for s in (-1,1):
    pitch=atan2(TOP-EAVE,OUT)
    sl=sqrt(OUT**2+(TOP-EAVE)**2)
    box(0,s*OUT/2,(TOP+EAVE)/2-.075,2*HALF,sl,.22,wood,0,(-s*pitch,0,0))
    slating(-HALF,HALF,0,TOP,s*OUT,EAVE,dark(s))
    box(0,s*OUT,EAVE-.1,2*HALF+.2,.28,.28,wood,.04)
    for x in (-HALF,HALF):
        beam(x,s*OUT,EAVE,x,0,TOP,.3,oak)
        for k in range(1,5):
            v=k/5
            box(x+(.16 if x>0 else -.16),s*OUT*v,TOP-(TOP-EAVE)*v,.04,.2,.36,iron,0,(-s*pitch,0,0))
    # Riveted copper sheets over old leaks.
    m=Euler((-s*pitch,0,0)).to_matrix()
    for x,v,w,h in ([(-2.7,.75,1.3,.95),(1.35,.42,1.0,1.2)] if s>0 else [(5.0,.55,1.2,1.0),(-4.6,.72,1.4,.9)]):
        o=Vector((x,s*OUT*v,TOP-(TOP-EAVE)*v+.17))
        box(*o,w,h,.05,r.choice(copper[:2]),.012,(-s*pitch,0,0))
        for a in (-1,0,1):
            for b in (-1,1):
                q=o+m@Vector((a*(w/2-.09),b*(h/2-.09),.035))
                bead(*q,.035,gold,1,5)
for k in range(30):
    x=-HALF+k*HALF/15
    rod((x,0,TOP+.1),(x+HALF/15,0,TOP+.1),.23,r.choice(copper+patina[:1]),10,.2)
    if k%5==0:
        rod((x,0,TOP+.1),(x+.09,0,TOP+.1),.26,patina[1],10)
# Stone gables with a timber king post.
for s in (-1,1):
    with place((s*W,0,0),-s*pi/2):
        hole=[(0,4.05,1.36,1.55)]
        for t in (-1,1):
            pts=[(.74*t,3.1),(6.4*t,3.1),(6.4*t,height(6.4)-.1),(.74*t,height(.74)-.1)]
            quad(pts if t>0 else pts[::-1],-.15,.3,'75695f')
        pierced_wall(1.48,-.15,.3,3.1,6.3,hole,'75695f')
        quad([(-.74,6.3),(.74,6.3),(.74,height(.74)-.1),(0,TOP-.1),(-.74,height(.74)-.1)],-.15,.3,'75695f')
        masonry(2*D,hole,3.2,6.9,0,True)
        light_hole(0,4.05,1.36,1.55)
        box(0,.17,3.24,2*D+.3,.32,.3,wood,.03)
        for t in (-1,1):
            post(t*2.9,3.36,height(2.9)-.2,False)
            beam(t*2.9,.2,3.5,t*1.15,.2,3.5+.02,.16)
            beam(t*5.2,.18,3.45,t*3.0,.18,4.62,.2)
        box(0,.18,6.0,1.9,.26,.22,wood,.02)
        box(0,.18,6.42,.24,.26,.72,oak)
    rod((s*HALF,0,TOP),(s*HALF,0,TOP+.95),.07,iron,8,.02)
    # Finial shaped like a spear head.
    loft([[(s*HALF+a*cos(k*pi/2),a*.35*sin(k*pi/2),TOP+h) for k in range(4)] for h,a in [(.75,.03),(.95,.17),(1.5,.01)]],brass)
# Attic boards seen through the gable lights.
box(0,0,3.22,2*W-.6,2*D-.3,.05,oak)

# Smoke vent with a copper cap and the light of the fire between the louvres.
with place((3.1,0,0)):
    box(0,0,6.95,3.7,2.5,.6,wood,.03)
    for x in (-1.7,0,1.7):
        for y in (-1.1,1.1):
            box(x,y,7.85,.22,.22,1.5,oak,.02)
            box(x,y,8.3,.26,.26,.08,iron)
    for t in (-1,1):
        for k in range(3):
            box(0,t*1.08,7.52+k*.36,3.3,.17,.05,honey,0,(-t*.35,0,0))
            box(t*1.67,0,7.52+k*.36,.17,2.0,.05,honey,0,(0,t*.35,0))
        box(0,t*1.1,7.27,3.6,.2,.16,oak)
    with glow():
        box(0,0,7.8,3.0,1.85,1.1,fire[4])
    saved=kit.lime
    kit.lime='6d625a'
    roof(2.1,1.5,8.58,1.0,copper,False)
    kit.lime=saved
    # Vane: hammer and arrow.
    rod((0,0,9.6),(0,0,10.75),.05,iron)
    bead(0,0,10.0,.13,gold)
    hammer((.75,0,10.55),(-.45,0,10.55),1.5,brass)

# Chimney with stepped shoulders and a glowing mouth.
CY=-D-.6
stack(3.2,4.6,3.1,1.34,CY)
box(-1.2,CY,4.68,3.3,1.55,.18,'c4ab86',.04)
stack(4.77,6.4,2.5,1.24,CY)
box(-1.2,CY,6.48,2.7,1.44,.18,'c4ab86',.04)
stack(6.57,9.5,1.95,1.2,CY)
for z in (7.5,8.7):
    box(-1.2,CY,z,2.02,1.27,.1,iron)
box(-1.2,CY,9.6,2.4,1.6,.22,'c4ab86',.05)
for s in (-1,1):
    box(-1.2+s*.86,CY,9.85,.24,1.3,.3,'8b7b6b',.03)
    box(-1.2,CY+s*.52,9.85,1.6,.24,.3,'8b7b6b',.03)
    for t in (-1,1):
        box(-1.2+s*.86,CY+t*.52,10.4,.15,.15,.85,iron)
with glow():
    box(-1.2,CY,9.95,1.42,.78,.2,fire[4])
    for k in range(9):
        bead(-1.2+r.uniform(-.6,.6),CY+r.uniform(-.28,.28),10.08,.13,r.choice(fire),1,5)
box(-1.2,CY,10.86,2.2,1.45,.12,copper[0],.03)
loft([[(-1.2+a*sx,CY+b*sy,z) for sx,sy in [(-1,-1),(1,-1),(1,1),(-1,1)]] for z,a,b in [(10.91,1.0,.64),(11.3,.12,.1)]],copper[1])

# The giant anvil over the gate with a hot bar and a hammer.
with place((0,D+.72,0)):
    box(0,.06,3.24,5.9,1.5,.2,'c4ab86',.04)
    box(0,.0,3.48,2.5,1.05,.32,'8b7b6b',.04)
    for s in (-1,1):
        box(s*2.35,.02,3.6,.66,.9,.55,'9b8b7a',.06)
        loft([[(s*2.35+a*sx,.02+a*1.2*sy,z) for sx,sy in [(-1,-1),(1,-1),(1,1),(-1,1)]] for z,a in [(3.86,.36),(4.25,.05)]],copper[1])
    anvil(.1,0,3.62,2.15,0,steel,pale)
    for s in (-1,1):
        box(.1+s*.86,.0,3.83,.12,1.27,.44,brass)
    with glow():
        box(.28,.12,5.67,1.75,.4,.2,fire[1])
        box(1.0,.12,5.67,.34,.42,.21,fire[0])
        for k in range(9):
            a=pi*(k+.5)/9
            rod((-.15+.5*cos(a),.5,5.72+.3*sin(a)),(-.15+1.0*cos(a),.62,5.72+.95*sin(a)),.05,fire[1+2*(k%2)],5,.008)
    # Hammer head rests on the bar, the handle leans on an iron prop.
    with place((-.15,.1,0)):
        box(0,0,6.12,.62,.6,.7,iron,.07)
        for z in (5.83,6.42):
            box(0,0,z,.68,.66,.13,brass,.03)
        rod((.2,0,6.12),(2.25,0,6.72),.105,honey,9,.13)
        for k in range(4):
            rod((1.55+k*.17,0,6.515+k*.05),(1.64+k*.17,0,6.541+k*.05),.142,red,9)
        rod((1.45,0,3.4),(1.45,0,6.42),.05,iron)
        rod((1.36,0,6.42),(1.54,0,6.47),.15,iron,9)

# ------------------------------------------------------------------ interior
kit.section='Room0'

def paving(x0,x1,y0,y1,step=.62):
    n=round((y1-y0)/step)
    h=(y1-y0)/n
    for j in range(n):
        x=x0
        while x1-x>.05:
            w=min(x1-x,r.uniform(.62,1.25))
            if x1-x-w<.3:
                w=x1-x
            box(x+w/2,y0+(j+.5)*h,.025,w-.02,h-.02,.08,tint(r.choice(['5f5650','6b605a','56504f','70645a']),r.uniform(.85,1.08)),.014)
            x+=w

def planks(x0,x1,y0,y1):
    n=round((x1-x0)/.36)
    w=(x1-x0)/n
    for k in range(n):
        y=y0
        while y1-y>.05:
            a=min(y1-y,r.uniform(1.6,3.4))
            box(x0+(k+.5)*w,y+a/2,.03,w-.012,a-.012,.08,tint('9a6841',r.uniform(.78,1.08)))
            y+=a

CUT=1.6
paving(-W+.2,W-.2,-D+.2,CUT)
paving(-4.3,4.3,CUT,D-.02)
planks(-W+.2,-4.3,CUT,D-.2)
planks(4.3,W-.2,CUT,D-.2)
# Low courses remain when the walls are cut away.
for y,x0,x1 in [(-D+.14,-W,W),(D-.14,-W,-1.6),(D-.14,1.6,W)]:
    n=round((x1-x0)/.8)
    for k in range(n):
        slab(x0+(k+.5)*(x1-x0)/n,y,.21,(x1-x0)/n-.015,.27,.42,tint(r.choice(rubble),r.uniform(.8,1.02)))
for x in (-W+.14,W-.14):
    for k in range(16):
        slab(x,-D+(k+.5)*2*D/16,.21,.27,2*D/16-.015,.42,tint(r.choice(rubble),r.uniform(.8,1.02)))

# Hearth, coal bed, hood.
FX=-1.2
for j in range(3):
    n=6
    for k in range(n):
        box(FX-1.75+3.5*(k+.5)/n,-3.98,.18+j*.27,3.5/n-.02,.3,.255,tint(r.choice(['94503a','a8603f','7f4431','b06f4a']),r.uniform(.9,1.1)),.03)
    for s in (-1,1):
        for k in range(4):
            box(FX+s*1.65,-6.05+(k+.5)*.5,.18+j*.27,.3,.48,.255,tint(r.choice(['94503a','a8603f','7f4431']),r.uniform(.9,1.1)),.03)
box(FX,-5.05,.45,3.2,2.1,.8,'5d4037')
for s in (-1,1):
    box(FX+s*1.64,-4.98,.93,.42,2.36,.16,'baa489',.035)
box(FX,-3.95,.93,3.7,.42,.16,'baa489',.035)
box(FX,-5.0,.87,2.9,1.8,.06,coal)
with glow():
    loft([[(FX+a*1.05*cos(k*pi/7),-4.85+a*.62*sin(k*pi/7),z) for k in range(14)] for z,a in [(.88,1),(.99,.7),(1.05,.2)]],fire[2],shade=False)
    for k in range(70):
        t,f=r.random()*2*pi,sqrt(r.random())
        bead(FX+f*1.0*cos(t),-4.85+f*.58*sin(t),.97+.11*(1-f),r.uniform(.07,.13),fire[3] if f<.35 else r.choice(fire),.8,5)
    for k in range(9):
        t=k*2.4
        f=.1*(k%4)
        rod((FX+f*2*cos(t),-4.95+f*sin(t),1.0),(FX+f*1.7*cos(t),-4.97+f*sin(t),1.42+.22*((k*5)%4)/2),.12,fire[k%5],6,.008)
for k in range(46):
    t=r.random()*2*pi
    f=r.uniform(1.0,1.3)
    bead(FX+max(-1.38,min(1.38,f*1.05*cos(t))),-4.93+max(-.8,min(.8,f*.72*sin(t))),.93,r.uniform(.06,.1),r.choice([coal,'3a363e','4a3a38']),.8,5)
# Bars heating in the fire.
for x,a in [(-.5,.1),(.1,-.12),(.5,.05)]:
    rod((FX+x,-3.5,1.1),(FX+x+a,-4.35,1.04),.032,iron,6)
    with glow():
        rod((FX+x+a,-4.35,1.04),(FX+x+a*1.3,-4.75,1.05),.036,fire[1],6)
# Back wall of the hearth and the copper hood behind the open half of the fire.
box(FX,-6.02,1.55,3.3,.24,1.4,'6d4a3c',.03)
for s in (-1,1):
    box(FX+s*1.5,-5.75,1.5,.28,.6,1.2,'94503a',.03)
loft([[(FX+a*sx,-6.12+b*(1 if sy>0 else 0),z) for sx,sy in [(-1,-1),(1,-1),(1,1),(-1,1)]] for z,a,b in [(2.0,1.72,1.02),(2.16,1.72,1.02),(2.95,.85,.62),(3.15,.85,.62)]],copper[0])
for z,a,b in [(2.08,1.75,1.05),(3.05,.88,.65)]:
    box(FX,-6.12+b/2,z,2*a,b,.1,iron,.01)
for k in range(9):
    bead(FX+(k-4)*.4,-5.04,2.08,.04,gold,1,5)
shoe(FX,-5.2,2.55,.22,gold)

# Twin leather bellows with a rocking pole.
for y,up in [(-5.55,.34),(-4.55,.16)]:
    with place((-4.35,y,0)):
        for s in (-1,1):
            for x in (-.85,.45):
                box(x,s*.36,.38,.1,.1,.68,wood)
        for x in (-.85,.45):
            box(x,0,.7,.12,.86,.1,oak)
        def leaf(z,tip,t,c,f=1):
            pts=[(1.0,.08),(.55,.24),(0,.42),(-.6,.44),(-.95,.3),(-1.05,.0)]
            ring=[(a*f,b*f) for a,b in pts]+[(a*f,-b*f) for a,b in pts[-2::-1]]
            rows=[]
            for h in (0,t):
                rows.append([(a,b,z+(tip-z)*(a+1.05)/2.05+h) for a,b in ring][::-1])
            loft(rows,c)
        leaf(.76,.8,.07,oak)
        for k in range(4):
            q=(k+.5)/4
            leaf(.83+up*q*1.15,.84+.03*q,up*.2,leather if k%2 else '8f4a30',.98-.05*(k%2))
        leaf(.83+up*1.2,.9,.05,'6b3022')
        leaf(.87+up*1.2,.94,.05,oak,.72)
        for x in (-.5,.05):
            box(x,0,.96+up*1.2*(1-(x+1.05)/2.05),.09,.5-.2*(x+.5),.04,iron)
        for k in range(5):
            a=-.85+k*.32
            for s in (-1,1):
                bead(a,s*(.36-.05*k),.91+up*1.2*(1-(a+1.05)/2.05),.035,brass,1,5)
        rod((.9,0,.87),(1.62,.0,.95),.1,brass,8,.05)
        rod((-1.0,0,.9+up*1.2),(-1.3,0,.95+up*1.2),.05,honey,7)
        rod((-1.2,0,.95+up*1.2),(-1.2,0,2.2),.018,iron,5)
for s in (-1,1):
    box(-5.55,-5.05+s*.98,1.15,.13,.13,2.2,oak,.015)
box(-5.55,-5.05,2.25,.16,2.2,.16,wood,.015)
rod((-5.55,-5.75,2.32),(-5.55,-3.5,2.12),.05,honey,8)
rod((-5.55,-3.55,2.12),(-5.55,-3.55,1.25),.022,'cea465',5)
rod((-5.65,-3.55,1.25),(-5.45,-3.55,1.25),.04,red,6)

# Anvils on stumps, each within a ring of radial brick.
def station(x,y,angle,c):
    for q,t in [(8,.75),(18,1.15)]:
        for k in range(18 if t<1 else 28):
            n=18 if t<1 else 28
            a=k*2*pi/n
            box(x+t*cos(a),y+t*sin(a),.045,.37,2*pi*t/n-.02,.09,tint(r.choice(['94503a','a8603f','7f4431']),r.uniform(.86,1.1)),0,(0,0,a))
    rod((x,y,.02),(x,y,.075),.6,'5d4037',16)
    stump(x,y)
    anvil(x,y,.55,.62,angle,c)
station(-2.75,-1.45,.25,steel)
station(1.55,-1.5,pi-.3,'76838e')
with place((1.55,-1.5,0),pi-.3):
    with glow():
        box(.05,.0,1.13,.46,.07,.05,fire[1])
        box(.32,.0,1.13,.14,.075,.055,fire[2])
    rod((-.18,0,1.13),(-.62,.1,1.15),.022,iron,5)
with place((-2.75,-1.45,0),.25):
    hammer((.55,.08,1.16),(.05,.06,1.18),.9,iron)
# Quench barrel, swage block and cone.
barrel(1.15,-4.75,.07,.46,.92,'3f7886')
for k in range(3):
    rod((1.0+k*.13,-4.75,.8),(.9+k*.2,-4.5+k*.05,1.62),.018,iron,5)
with place((2.35,-4.95,0)):
    stump(0,0,.36,.45)
    box(0,0,.62,.56,.56,.3,'5b6069',.03)
    for k in range(3):
        for q in range(3):
            rod(((k-1)*.17,(q-1)*.17,.765),((k-1)*.17,(q-1)*.17,.775),.055 if (k+q)%2 else .035,ink,6)
rod((3.25,-5.0,.06),(3.25,-5.0,1.15),.32,'6b737c',14,.03)
for z,t in [(.3,.27),(.62,.18)]:
    rod((3.25,-5.0,z),(3.25,-5.0,z+.045),t,brass,14)

def rack(length,z=1.75):
    for s in (-1,1):
        box(s*length/2,0,z/2,.12,.16,z,oak,.015)
        box(s*length/2,.1,.1,.14,.56,.1,wood)
    box(0,0,z,length+.2,.14,.13,wood,.015)
    box(0,0,z*.5,length,.08,.1,oak)
# Tongs and hammers stand by the north side of the fire and face the anvils.
with place((-4.7,-2.75,0),-pi/2):
    rack(1.7)
    for k in range(5):
        tongs((k-2)*.31,.12,1.68,.85+.12*(k%3),[iron,steel,rust][k%3])
with place((3.1,-6.05,0)):
    rack(2.0,1.9)
    for k in range(6):
        u=(k-2.5)*.32
        hammer((u,.13,.72),(u,.13,1.62+.1*(k%2)),.85+.25*(k%3)/2,[steel,iron,brass][k%3])

# Coal bin in the back corner, open towards the forge.
with place((6.75,-5.35,0)):
    for y in (-.8,.8):
        for z in (.2,.47,.74):
            box(0,y,z,2.7,.1,.25,tint(oak,r.uniform(.85,1.1)),.012)
    for z in (.2,.47,.74):
        box(1.3,0,z,.1,1.6,.25,tint(oak,r.uniform(.85,1.1)),.012)
    box(-1.3,0,.2,.1,1.6,.25,oak,.012)
    for x in (-1.3,1.3):
        for y in (-.8,.8):
            box(x,y,.52,.16,.16,.95,wood,.015)
            box(x,y,.9,.18,.18,.07,iron)
    heap(.05,0,.1,1.22,.72,.85,[coal,'34313a','454049','2f2c35'],110,.12)
    rod((-.95,.35,.45),(-.15,.1,1.45),.03,honey,6)
    quad([(-1.2,.25),(-.84,.25),(-.8,.6),(-1.16,.6)],.38,.04,steel)

# Workbench with two vices under the tall lights.
with place((7.5,-1.35,0),pi/2):
    table(0,0,4.5,1.0)
    box(0,-.44,1.0,4.5,.06,.18,oak)
    for x in (-1.55,1.5):
        box(x,.5,.86,.24,.2,.34,'5b6069',.02)
        box(x,.36,1.06,.3,.13,.24,steel,.02)
        box(x,.55,1.06,.3,.12,.24,steel,.02)
        rod((x,.5,.78),(x,.88,.78),.035,iron,6)
        rod((x-.17,.86,.78),(x+.17,.86,.78),.018,pale,5)
    box(1.5,.455,1.17,.2,.05,.22,brass)
    for k in range(5):
        x=-.95+k*.26
        rod((x,-.25,.95),(x+.03,.22,.95),.02+.005*(k%2),[steel,iron,rust][k%3],5)
        rod((x+.03,.22,.95),(x+.045,.38,.95),.034,[honey,red,honey][k%3],6)
    # Unfinished lock, helmet and a sheet of drawings.
    box(.65,.0,.932,.75,.5,.012,cream,0,(0,0,.15))
    shoe(.65,.0,.95,.01)
    with place((.65,.0,.95),.15):
        for a,b in [((-.25,-.1,0),(.22,-.1,0)),((-.25,.1,0),(.22,.1,0)),((-.05,-.16,0),(-.05,.16,0))]:
            rod(a,b,.009,blue,4)
    loft([[(-1.95+a*cos(k*pi/6),-.08+a*1.1*sin(k*pi/6),z) for k in range(12)] for z,a in [(.93,.22),(1.08,.23),(1.22,.17),(1.29,.05)]],steel)
    box(-1.95,-.08,1.22,.05,.4,.16,brass)
    rod((-1.95,-.08,.95),(-1.95,-.08,1.0),.245,brass,12)
    box(1.98,-.05,1.02,.42,.42,.18,wood,.02)
    for k in range(12):
        bead(1.98+r.uniform(-.15,.15),-.05+r.uniform(-.15,.15),1.13,.05,r.choice([pale,steel,brass]),1,5)
stool(6.35,-.55)
# Files and chisels stay in a floor rack by the bench.
barrel(6.2,-3.15,.07,.27,.6)
for k in range(8):
    a=k*pi/4
    rod((6.2+.08*cos(a),-3.15+.08*sin(a),.55),(6.2+.24*cos(a),-3.15+.24*sin(a),1.35+.1*(k%3)),.02,[iron,steel,rust][k%3],5)

# Finished work along the north wall faces the room.
with place((-7.85,-.75,0),-pi/2):
    # Sword rack.
    for s in (-1,0,1):
        box(s*1.45,-.08,.98,.13,.2,1.9,wood,.018)
        box(s*1.45,.12,.12,.16,.66,.13,oak,.015)
    box(0,-.16,.98,2.9,.05,1.75,'7b2734')
    for z in (.3,1.36):
        box(0,.06,z,3.05,.15,.11,honey,.015)
    box(0,-.05,1.94,3.15,.3,.12,oak,.02)
    for k in range(10):
        u=-1.23+k*.273
        if abs(u)<.09:
            continue
        sword(u,.17,.34,[1.08,1.2,.95][k%3],[pale,'dbe1e2'][k%2],[red,blue,'3f5a38',wine][k%4],[.045,.055,.05][k%3])
    crest(0,-.02,2.28,.32)
with place((-7.9,-4.15,0),-pi/2):
    # Horseshoes in four sizes and window gratings.
    box(-.55,-.12,1.08,1.7,.08,1.9,oak,.015)
    for z in (.2,1.05,1.98):
        box(-.55,-.05,z,1.82,.12,.1,wood,.012)
    for j in range(4):
        for k in range(5):
            shoe(-1.2+k*.325,-.01,.42+j*.4+(.06 if j>1 else 0),.125+.012*(j%3),[steel,pale,iron,brass][(j+k)%4])
    grating(1.05,-.03,.12,1.0,1.55)
    grating(1.35,.14,.1,.85,1.2,'4a4f58')
# Cuirass on a stand between the rack and the tool room.
with place((-6.1,.45,0),-.6):
    for k in range(3):
        a=k*2*pi/3
        rod((0,0,.42),(.36*cos(a),.36*sin(a),.09),.045,wood,6)
    rod((0,0,.3),(0,0,1.85),.05,wood,7)
    loft([[(a*cos(k*pi/7),b*sin(k*pi/7),z) for k in range(14)] for z,a,b in [(.78,.36,.27),(.98,.26,.2),(1.3,.34,.27),(1.52,.31,.21),(1.58,.13,.12)]],steel)
    for z,a in [(.8,.375),(.98,.275)]:
        rod((0,0,z),(0,0,z+.05),a*.92,brass,14)
    for s in (-1,1):
        loft([[(s*.36+a*cos(k*pi/4),a*sin(k*pi/4),z) for k in range(8)] for z,a in [(1.34,.2),(1.46,.17),(1.56,.05)]],pale)
    loft([[(a*cos(k*pi/5),a*1.1*sin(k*pi/5),z) for k in range(10)] for z,a in [(1.72,.16),(1.92,.17),(2.04,.1),(2.08,.02)]],steel)
    rod((0,-.1,2.04),(0,-.22,2.36),.06,red,7,.02)

# Tool room: a timber dado with an iron grille and a counter hatch.
def cage(x,y,length,angle,h=2.2,counter=False):
    with place((x,y,0),angle):
        n=max(2,round(length/1.35)+1)
        for k in range(n):
            u=-length/2+k*length/(n-1)
            box(u,0,h/2,.17,.17,h,wood,.018)
            box(u,0,h+.04,.21,.21,.08,iron)
        for k in range(round(length/.27)):
            u=-length/2+(k+.5)*length/round(length/.27)
            box(u,0,.5,length/round(length/.27)-.012,.09,.86,tint(oak,r.uniform(.84,1.12)))
            rod((u,0,1.0),(u,0,h-.1),.017,iron,5)
        for z,t in [(.1,.14),(.98,.13),(h-.06,.13)]:
            box(0,0,z,length,.15,t,honey if z==.98 else wood,.012)
        box(0,0,1.55,length,.04,.05,iron)
cage(-6.35,CUT,3.8,0)
cage(-4.35,5.05,2.4,pi/2)
# The grille door stands open against the hall side.
with place((-4.35,3.78,0),.0):
    with place((.0,0,0),-.25):
        for x in (.06,1.08):
            box(x,0,1.02,.08,.07,1.95,oak)
        for z in (.12,.98,1.95):
            box(.57,0,z,1.05,.07,.1,oak)
        for k in range(6):
            rod((.2+k*.15,0,.15),(.2+k*.15,0,1.93),.017,iron,5)
        box(1.0,.05,1.02,.14,.05,.22,brass)
# Shelves with sorted tools face the counter.
with place((-7.85,4.05,0),-pi/2):
    for x in (-1.85,-.62,.62,1.85):
        box(x,-.05,1.0,.1,.6,1.95,wood,.015)
    box(0,-.33,1.0,3.75,.05,1.9,'6a4630')
    for z in (.16,.76,1.36,1.96):
        box(0,-.05,z,3.85,.64,.08,honey,.012)
    for j in range(3):
        z=.2+j*.6
        for i in range(3):
            u=(i-1)*1.235
            if (i+j)%3==0:
                for k in range(3):
                    box(u+(k-1)*.36,.0,z+.14,.32,.46,.26,[red,blue,'8a6a34'][(k+j)%3],.02)
                    rod((u+(k-1)*.36-.05,.25,z+.15),(u+(k-1)*.36+.05,.25,z+.15),.024,brass,5)
            elif (i+j)%3==1:
                for k in range(4):
                    rod((u-.38+k*.25,-.2,z+.07),(u-.38+k*.25,.22,z+.07),.028,honey,6)
                    box(u-.38+k*.25,.12,z+.1,.17,.13,.14,[steel,iron][k%2],.02)
            else:
                for k in range(3):
                    barrel(u+(k-1)*.34,.02,z,.13,.3,[steel,brass,rust][k])
    for k in range(4):
        anvil(-1.35+k*.9,.0,2.0,.3,.2*k,[steel,iron][k%2])
table(-5.5,5.55,1.5,.95)
box(-5.75,5.55,.96,.5,.62,.07,wine,.012)
box(-5.75,5.55,1.0,.44,.56,.03,cream)
for k in range(4):
    rod((-5.2+k*.13,5.4,.94),(-5.2+k*.13,5.75,.94),.02,[steel,brass][k%2],5)
rod((-5.05,5.25,.93),(-5.05,5.25,1.12),.05,cream,7)
with glow():
    rod((-5.05,5.25,1.12),(-5.05,5.25,1.24),.028,fire[3],5,.004)

# Iron store: long bars lie on brackets, sheets and ingots stand on the floor.
cage(6.4,CUT,3.8,0,1.55)
with place((7.72,4.15,0),pi/2):
    for x in (-1.7,0,1.7):
        box(x,-.4,.95,.14,.14,1.85,wood,.015)
        for z in (.28,.78,1.28,1.78):
            box(x,-.02,z,.11,.8,.09,oak,.01)
            box(x,.37,z+.09,.11,.05,.12,iron)
    for j in range(4):
        for k in range(8-j//2):
            u=-.28+k*.085
            c=[[rust,'a35b38'],[iron,'4d525c'],[steel,'aab4ba'],['8f4e33','77412c']][j]
            length=[3.95,3.7,3.9,3.4][j]*r.uniform(.94,1)
            q=r.uniform(-.06,.06)
            box(q,u,.36+j*.5,length,.062,.062,tint(c[k%2],r.uniform(.85,1.12)))
            for s in (-1,1):
                box(q+s*(length/2-.05),u,.36+j*.5,.11,.068,.068,[red,blue,gold,cream][j])
for j in range(3):
    for k in range(3-j):
        for q in range(2):
            with place((5.3+q*.5,5.55+(k-(2-j)/2)*.34,.08+j*.2)):
                loft([[(a*sx,b*sy,z) for sx,sy in [(-1,-1),(1,-1),(1,1),(-1,1)]] for z,a,b in [(0,.23,.155),(.18,.18,.11)]],[steel,'76838e',pale][(j+k+q)%3])
for k in range(5):
    box(5.05+k*.075,2.1,.78,.035,.75,1.35-.1*(k%3),[steel,rust,'76838e',copper[0],iron][k],0,(0,.09,0))
# Handcart of coal by the gate.
with place((3.25,5.05,0),pi/2):
    box(0,0,.52,1.25,.85,.08,oak,.012)
    for s in (-1,1):
        box(0,s*.42,.7,1.25,.06,.34,tint(oak,1.1),.012)
        rod((-.6,s*.3,.52),(-1.35,s*.3,.72),.035,honey,6)
        box(-.5,s*.3,.28,.08,.08,.46,wood)
    for s in (-1,1):
        box(s*.61,0,.7,.06,.85,.34,oak,.012)
        for k in range(12):
            a,b=k*pi/6,(k+1)*pi/6
            rod((.35+.33*cos(a),s*.5,.4+.33*sin(a)),(.35+.33*cos(b),s*.5,.4+.33*sin(b)),.036,iron,5)
        for k in range(4):
            rod((.35-.3*cos(k*pi/4),s*.5,.4-.3*sin(k*pi/4)),(.35+.3*cos(k*pi/4),s*.5,.4+.3*sin(k*pi/4)),.024,honey,5)
    rod((.35,-.54,.4),(.35,.54,.4),.045,iron,6)
    heap(0,0,.55,.52,.34,.38,[coal,'34313a','454049'],34,.1)
# Crate of finished shields packed for the garrison.
with place((-3.15,5.45,0)):
    for z in (.2,.46):
        for s in (-1,1):
            box(0,s*.4,z,1.5,.07,.23,tint(honey,.9),.01)
            box(s*.72,0,z,.07,.8,.23,tint(honey,.9),.01)
    box(0,0,.12,1.45,.8,.06,oak)
    for k,c in enumerate([red,blue,brass]):
        x=-.45+k*.42
        rod((x,0,.62),(x+.12,0,.65),.42,wood,16,.4)
        rod((x+.12,0,.65),(x+.15,0,.657),.38,c,16)
        rod((x+.14,0,.655),(x+.25,0,.68),.13,pale,10,.05)
# Order board on the hall side of the store.
with place((3.1,2.2,0),-pi/2):
    for s in (-1,1):
        box(s*.55,0,.95,.1,.1,1.8,wood)
        box(s*.55,0,.1,.12,.6,.1,oak)
    box(0,.03,1.35,1.2,.07,.95,'c9a26c',.012)
    for k,(x,z,c) in enumerate([(-.35,1.6,cream),(.02,1.55,'e8d2a4'),(.36,1.6,cream),(-.3,1.18,'e8d2a4'),(.12,1.14,cream),(.42,1.2,'d98f5a')]):
        box(x,.075,z,.26,.012,.32,c,0,(0,.08*(-1)**k,0))
        bead(x,.09,z+.12,.025,red,1,5)
# Lanterns on real posts.
def pole(x,y,dx,dy):
    box(x,y,1.35,.14,.14,2.6,wood,.015)
    beam(x,y,2.55,x+dx,y+dy,2.55,.09,ink)
    beam(x,y,2.15,x+dx*.75,y+dy*.75,2.52,.07,oak)
    lantern(x+dx,y+dy,1.98,.9)
pole(-4.35,CUT,.55,0)
pole(4.5,CUT,-.55,0)
pole(5.2,-4.3,.0,.55)

# ---------------------------------------------------------------------- yard
kit.section='Yard'
for j in range(9):
    x=-W-.2+(j%2)*.2
    while x<W+.2:
        w=min(W+.4-x,r.uniform(.6,1.15))
        box(x+w/2,D+.26+j*.5,.036,w-.02,.48,.1,tint(r.choice(['8c847c','9d9385','7a746f','aa9d8a']),r.uniform(.85,1.1)),.018)
        x+=w
X0,X1=W-.02,W+8.7
for j in range(24):
    x=X0+(j%2)*.15
    while x<X1-.05:
        w=min(X1-x,r.uniform(.6,1.2))
        box(x+w/2,-D+.36+j*.51,.03,w-.02,.49,.09,tint(r.choice(['8a7f72','9a8c79','776f67','a3937b']),r.uniform(.84,1.1)))
        x+=w
# Low stone wall on the outer and rear sides, open to the street.
for x,y,n,turn in [(X1-.05,-.35,17,1),(X0+4.2,-D-.02,12,0)]:
    for j in range(2):
        for k in range(n):
            u=(k-(n-1)/2)*.7+(.12 if j else 0)
            w,d=(.36,.69) if turn else (.69,.36)
            box(x+(0 if turn else u),y+(u if turn else 0),.24+j*.36,w-.015,d-.015,.35,tint(r.choice(rubble),r.uniform(.85,1.1)),.035)
    if turn:
        box(x,y,.83,.46,n*.7+.1,.11,'c4ab86',.02)
    else:
        box(x,y,.83,n*.7+.1,.46,.11,'c4ab86',.02)

# Back lane strip: scrap iron, ash barrels and fuel by the rear wall.
for j in range(3):
    x=-W-.2+(j%2)*.25
    while x<W:
        w=min(W+.05-x,r.uniform(.6,1.2))
        if x+w<-2.8 or x>.4:
            box(x+w/2,-D-.36-j*.5,.03,w-.02,.48,.09,tint(r.choice(['8a7f72','9a8c79','776f67']),r.uniform(.84,1.08)))
        x+=w
for k in range(4):
    with place((-6.6,-D-.62,0)):
        box((k-1.5)*.95,.0,.6,.1,.6,1.1,wood)
for j in range(4):
    for k in range(13):
        rod((-7.95+k*.225,-D-.95,.2+j*.21),(-7.95+k*.225,-D-.32,.2+j*.21),.1,r.choice([oak,'9a6743','75472d']),6)
        rod((-7.95+k*.225,-D-.965,.2+j*.21),(-7.95+k*.225,-D-.94,.2+j*.21),.075,r.choice(['d8a86c','c9955a']),6)
barrel(1.4,-D-.75,.07,.42,.9)
heap(1.4,-D-.75,.9,.34,.34,.2,['a59d96','c0b8ae','8d857f'],16,.08)
barrel(2.35,-D-.7,.07,.38,.8)
with place((5.4,-D-.95,0)):
    heap(0,0,.07,1.3,.55,.45,[rust,'6d3c2c','4d525c'],40,.11)
    for k in range(16):
        x,y,a=r.uniform(-.9,.9),r.uniform(-.3,.3),r.random()*pi
        rod((x-.4*cos(a),y-.25*sin(a),.38),(x+.4*cos(a),y+.25*sin(a),.55+r.uniform(-.12,.2)),.03,r.choice([rust,iron,steel,'a35b38']),5)
    for k in range(3):
        shoe(-.5+k*.5,-.25,.6,.15,[rust,steel,iron][k])

# Shoeing shed.
SX0,SX1=10.3,16.4
for x in (SX0+.15,(SX0+SX1)/2,SX1-.15):
    box(x,-5.75,1.75,.22,.22,3.45,oak,.025)
    box(x,-2.75,1.4,.22,.22,2.75,oak,.025)
    beam(x,-5.75,3.4,x,-2.4,2.72,.18)
    beam(x,-2.75,2.0,x,-3.5,2.85,.12)
    for s in (-1,1):
        if SX0<x+s*.7<SX1:
            beam(x,-2.75,2.05,x+s*.62,-2.75,2.66,.13)
    box(x,-2.75,.14,.42,.42,.24,'9b8b7a',.03)
for y,z in [(-5.75,3.42),(-2.75,2.78)]:
    box((SX0+SX1)/2,y,z,SX1-SX0+.3,.2,.2,wood,.02)
box((SX0-.25+13.45)/2,-4.17,3.14,13.45-SX0+.25,3.85,.07,wood,0,(-atan2(.85,3.85),0,0))
MID=13.45
for k in range(6):
    x=MID+.35+k*.58
    beam(x,-6.05,3.5,x,-2.3,2.68,.11)
slating(MID,SX1+.3,-6.05,3.6,-4.9,3.35,lambda x,v: r.choice(copper if v<.3 else slates))
slating(SX0-.3,MID,-6.05,3.6,-2.28,2.77,lambda x,v: r.choice(patina if 11.2<x<12.5 and .3<v<.8 else copper if v<.11 else slates))
# Back boarding with ready shoes, farrier box and stocks for a horse.
for k in range(20):
    box(SX0+.3+k*.29,-5.86,1.35,.275,.06,2.3,tint(oak,r.uniform(.8,1.12)))
for j in range(2):
    for k in range(9):
        with place((SX0+.9+k*.55,-5.8,0)):
            shoe(0,0,1.45+j*.5,.16,[steel,pale,iron][(j+k)%3])
for x in (13.75,16.0):
    for y in (-4.55,-3.35):
        box(x,y,.85,.17,.17,1.6,wood,.02)
        rod((x,y,1.65),(x,y,1.75),.11,brass,8,.05)
for y in (-4.55,-3.35):
    for z in (.65,1.35):
        rod((13.65,y,z),(16.1,y,z),.06,honey,8)
box(16.0,-3.95,1.5,.14,1.2,.14,oak)
box(14.88,-3.95,.1,2.4,1.3,.1,'8a5c38',.01)
with place((12.4,-3.3,0),.5):
    box(0,0,.33,.62,.4,.42,red,.03)
    beam(-.25,0,.5,-.25,0,.95,.05)
    beam(.25,0,.5,.25,0,.95,.05)
    rod((-.3,0,.95),(.3,0,.95),.03,honey,6)
    hammer((.1,.1,.6),(-.18,.12,.72),.6)
anvil(11.1,-3.5,.5,.5,.4)
stump(11.1,-3.5,.36,.47)
# Hitching rail with rings and a stone trough.
for x in (10.6,12.9,15.2):
    box(x,-1.25,.62,.17,.17,1.2,wood,.02)
    bead(x,-1.25,1.26,.12,brass,1,7)
rod((10.45,-1.25,.98),(15.35,-1.25,.98),.075,honey,8)
for k in range(4):
    x=11.2+k*1.15
    line([(x+.1*cos(a*pi/4),-1.15,.84+.1*sin(a*pi/4)) for a in range(9)],.018,iron,5)
for k,c in enumerate([red,blue]):
    with place((11.75+k*2.3,-1.25,0)):
        rod((-.1,0,.98),(.1,0,.98),.095,c,8)
        line([(0,.09,.95),(.05,.16,.5),(.2,.2,.25)],.02,'cea465',5)
with place((13.0,-.2,0)):
    box(0,0,.34,2.7,.85,.5,'8b7b6b',.05)
    for s in (-1,1):
        box(0,s*.38,.62,2.8,.16,.16,'baa489',.03)
        box(s*1.32,0,.62,.17,.9,.16,'baa489',.03)
    box(0,0,.6,2.5,.62,.05,'5b9bab')
    for x,y in [(-.6,.1),(.5,-.12)]:
        box(x,y,.628,.42,.05,.008,'a5d0d3')
    with place((1.75,0,0)):
        box(0,0,.75,.2,.2,1.4,oak,.02)
        rod((0,0,1.1),(-.45,0,1.02),.045,iron,7)
        line([(0,0,1.45),(.25,0,1.6),(.6,0,1.3)],.035,iron,6)
# Grindstone with treadle and drip can.
with place((10.85,2.6,0),.25):
    for s in (-1,1):
        beam(-.72,s*.3,.08,-.1,s*.24,1.02,.12)
        beam(.72,s*.3,.08,.1,s*.24,1.02,.12)
        box(0,s*.3,.35,1.3,.09,.1,oak)
        box(0,s*.24,1.03,.4,.12,.13,iron)
    rod((0,-.13,1.03),(0,.13,1.03),.62,'c0b196',22)
    for s in (-1,1):
        rod((0,s*.14,1.03),(0,s*.15,1.03),.5,'d3c5a8',22)
    rod((0,-.5,1.03),(0,.42,1.03),.04,iron)
    line([(0,.42,1.03),(.24,.42,1.03),(.24,.62,1.03)],.03,iron)
    box(0,0,.3,1.1,.3,.24,wood,.02)
    box(0,0,.425,1.0,.2,.02,'5b9bab')
    box(-1.0,0,.55,.7,.42,.1,honey,.02)
    for s in (-1,1):
        rod((-1.2,s*.14,.08),(-1.1,s*.1,.52),.04,oak,6)
# Tyring plate: a wheel gets its hot iron tyre.
with place((13.35,2.85,0)):
    rod((0,0,.05),(0,0,.17),1.2,'5b6069',28)
    rod((0,0,.17),(0,0,.19),1.08,'474c55',28)
    for k in range(20):
        a,b=k*pi/10,(k+1)*pi/10
        rod((.74*cos(a),.74*sin(a),.29),(.74*cos(b),.74*sin(b),.29),.07,honey,6)
    for k in range(10):
        rod((0,0,.29),(.72*cos(k*pi/5),.72*sin(k*pi/5),.29),.04,oak,5)
    rod((0,0,.2),(0,0,.46),.15,red,10)
    rod((0,0,.46),(0,0,.5),.08,iron,8)
    with glow():
        for k in range(20):
            a,b=k*pi/10,(k+1)*pi/10
            rod((.86*cos(a),.86*sin(a),.3),(.86*cos(b),.86*sin(b),.3),.042,fire[(k//3)%3],5)
    for a in (.5,2.6,4.6):
        rod((.9*cos(a),.9*sin(a),.33),(1.65*cos(a),1.65*sin(a),.5),.025,iron,5)
# Coal pen and stacked wood by the outer wall.
with place((15.75,1.2,0)):
    for y in (-1.05,1.05):
        for z in (.22,.52,.82):
            box(0,y,z,1.9,.13,.28,tint(oak,r.uniform(.82,1.1)),.014)
        box(-.95,y,.55,.18,.18,1.1,wood,.02)
    box(.9,0,.52,.12,2.1,.88,oak)
    heap(0,0,.07,.88,.92,1.05,[coal,'34313a','454049','2f2c35'],110,.13)
firewood(15.9,4.15,.06,.95,6,2.4)
for y in (2.85,5.45):
    box(15.9,y,.75,.16,.12,1.4,wood)
box(15.9,4.15,1.32,1.25,2.8,.07,copper[1],.012,(0,.12,0))
with place((14.55,5.0,0)):
    stump(0,0,.38,.5)
    rod((.05,0,.62),(.62,.1,1.12),.03,honey,6)
    quad([(-.12,.5),(.08,.52),(.1,.78),(-.06,.74)],0,.05,steel)
# Yard lantern and greenery by the street edge.
box(10.0,5.35,1.45,.17,.17,2.8,wood,.02)
beam(10.0,5.35,2.72,10.55,5.35,2.72,.1,ink)
lantern(10.55,5.35,2.12)
pot(11.5,5.6,.08,.44)
bouquet(11.5,5.6,.84,.45,22)
kit.export('smithy.blend','smithy.glb')
