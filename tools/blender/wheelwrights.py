"""Wheelwrights and coopers 0009. Metres, local +Y towards the lane."""
from pathlib import Path
from contextlib import contextmanager
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import building_parts as kit
from building_parts import *

kit.begin(9)
W, D = 8.4, 6.45
# Madder shutters and cart paint under a mossy shingle roof with amber patches.
madder, sun, teal, leaf, ivory = '9c3029', 'd9982c', '2c666b', '587338', 'f0dcae'
kit.blue, kit.sea, kit.lime = madder, sun, 'e3c08a'
ash, fresh, iron, brick = 'd2a468', 'dfb87c', '34313a', '94503a'
paint = [madder,sun,teal,ivory,leaf]
moss = ['4a5a34','566739','3f4e2f','627243','4f5f3d','6b7748']
amber = ['c98222','d8962f','b9701f','dea13f']
TOP, OVER = 7.07, .6
RISE = 3.87*(D+OVER)/D
EAVE = TOP-RISE

def slope(y):
    return TOP-.6*abs(y)

@contextmanager
def pose(p=(0,0,0),x=0,y=0,z=0):
    saved=kit.transform
    kit.transform=saved @ Matrix.Translation(p) @ Euler((x,y,z)).to_matrix().to_4x4()
    yield
    kit.transform=saved

@contextmanager
def part(suffix):
    saved=kit.section
    kit.section=saved+suffix
    yield
    kit.section=saved

FRONT=-pi/2   # pose(x=FRONT) turns the local Z axis towards the lane.

def ring(R,inner,t,c,n=20,a=0,b=2*pi,z=0):
    full=b-a>6.28
    rows=[[(u*cos(q),u*sin(q),z+v) for u,v in [(R,t/2),(R,-t/2),(inner,-t/2),(inner,t/2)]]
          for q in (a+(b-a)*k/n for k in range(n+1))]
    loft(rows,c,not full)

def wheel(R,c=ash,spoke=None,n=10,tyre=True,marks=None,seg=20,hub=None):
    # Axis along local Z, centred on the origin.
    spoke=spoke or c
    t=R*.13
    ring(R,R*.85,t,c,seg)
    if tyre:
        ring(R*1.035,R,t*1.12,iron,seg)
    for k in range(n):
        q=2*pi*(k+.5)/n
        s=spoke if isinstance(spoke,str) else spoke[k%len(spoke)]
        rod((R*.13*cos(q),R*.13*sin(q),0),(R*.87*cos(q),R*.87*sin(q),0),R*.05,s,4,R*.036)
        if marks:
            q+=pi/n
            box(R*.925*cos(q),R*.925*sin(q),t*.5,R*.09,R*.2,.02,marks[k%len(marks)],0,(0,0,q))
    rod((0,0,-R*.17),(0,0,R*.2),R*.17,hub or c,10,R*.14)
    for z in [-.1,.1]:
        rod((0,0,R*z-.015),(0,0,R*z+.015),R*.185,iron if not marks else brass,10)
    rod((0,0,R*.2),(0,0,R*.24),R*.07,iron,8)

def bulge(v,k=.17):
    return 1-k*(2*v-1)**2

def cask(R,H,c=honey,n=14,hoop=iron,lids=True,k=.17,rows=(.05,.24,.76,.95)):
    # Closed barrel along local Z from the origin.
    zs=[0,.2,.5,.8,1]
    for i in range(n):
        a,b=2*pi*i/n,2*pi*(i+1)/n
        pts=[(R*bulge(v,k)*cos(q),R*bulge(v,k)*sin(q),v*H) for v in zs for q in (a,b)]
        mesh(pts,[(2*j,2*j+1,2*j+3,2*j+2) for j in range(4)],tint(c,r.uniform(.8,1.15)))
    for v in rows:
        h=.035/H*(1.2 if H>.6 else .8)
        loft([[(R*bulge(u,k)*1.025*cos(2*pi*i/n),R*bulge(u,k)*1.025*sin(2*pi*i/n),u*H) for i in range(n)] for u in (v-h,v+h)],hoop,False,False)
    if lids:
        for v in (.035,.965):
            rod((0,0,v*H-.012),(0,0,v*H+.012),R*bulge(v,k)*.97,tint(c,1.12),n)
        for j in (-1,0,1):
            box(j*R*.42,0,.965*H+.014,.012,R*1.35,.006,wood)

def staved(R,H,f,c=fresh,n=16,hoops=()):
    # Open barrel with thick separate staves; f(v) is the radius at height v.
    zs=[0,.3,.6,1]
    for i in range(n):
        q=2*pi*i/n
        e=2*pi*R/n*.45
        rings=[]
        for v in zs:
            u=R*f(v)
            wd=min(e,pi*u/n*.97)
            rings.append([((u+dx)*cos(q)-dy*sin(q),(u+dx)*sin(q)+dy*cos(q),v*H) for dx,dy in [(-.03,-wd),(.0,-wd),(.0,wd),(-.03,wd)]])
        loft(rings,tint(c,r.uniform(.8,1.12)))
    for v,col in hoops:
        with pose((0,0,v*H)):
            ring(R*f(v)+.028,R*f(v)-.005,.055,col,n)

def lying(x,y,z,R,H,c=honey,**kw):
    with pose((x,y-H/2,z),FRONT):
        cask(R,H,c,**kw)

def rosette(x,y,z,t,c,heart=sun,n=6):
    for k in range(n):
        q=2*pi*k/n
        rod((x+t*.62*cos(q),y,z+t*.62*sin(q)),(x+t*.62*cos(q),y+.02,z+t*.62*sin(q)),t*.36,c,6)
    rod((x,y,z),(x,y+.035,z),t*.36,heart,8)

def sprig(x,y,z,s,size=1):
    # Painted curl of leaves for doors and wagons.
    line([(x+s*.05*k*size,y,z+size*(.11*k-.012*k*k)) for k in range(5)],.013,leaf,4)
    for k in range(1,5):
        for t in (-1,1):
            u,v=x+s*.05*k*size,z+size*(.11*k-.012*k*k)
            poly_xz([(u,v-.03*size),(u+.075*size*abs(t)*.6,v+.02*size),(u,v+.09*size),(u-.045*size,v+.02*size)],y+.01,.014,leaf)
        break
    rosette(x+s*.2*size,y,z+.29*size,.08*size,ivory,sun,5)

def garland(a,b,sag,n,sizes,y):
    pts=[(a[0]+(b[0]-a[0])*k/n,y,a[1]+(b[1]-a[1])*k/n-sag*4*(k/n)*(1-k/n)) for k in range(n+1)]
    line(pts,.016,'cea465',4)
    for k in range(1,n):
        R=sizes[k%len(sizes)]
        with pose((pts[k][0],y+.02*(-1)**k,pts[k][2]-R),FRONT):
            ring(R,R*.8,.04,paint[k%5],14)

def spread(length,n):
    step=length/n
    return [(i+.5)*step-length/2 for i in range(n)],[i*step-length/2 for i in range(n+1)]

def elevation(length,xs,posts,w=1.3,h=1.98,skip=0):
    base=.88
    wall='e9c690'
    holes=[(x,base,w,h) for x in xs]
    if skip:
        for s in [-1,1]:
            mid=s*(length/2+skip)/2
            with place((mid,0,0)):
                pierced_wall(length/2-skip,-.15,.3,0,3.2,[(x-mid,q,u,v) for x,q,u,v in holes if x*s>0],wall)
    else:
        pierced_wall(length,-.15,.3,0,3.2,holes,wall)
    # Stone footing and a barrel-stave wainscot held by iron hoops.
    n=round(length/.8)
    for i in range(n):
        x=length*((i+.5)/n-.5)
        if abs(x)>skip+.4 or not skip:
            box(x,.06,.14,length/n-.018,.25,.27,tint(stone,r.uniform(.7,1.12)),.03)
    n=round(length/.2)
    for i in range(n):
        x=length*((i+.5)/n-.5)
        if abs(x)>skip+.3 or not skip:
            box(x,.035,.545,length/n-.012,.1,.55,tint(r.choice([oak,honey,oak,'9a6743']),r.uniform(.8,1.12)))
    spans=[(-length/2,length/2)] if not skip else [(-length/2,-skip-.25),(skip+.25,length/2)]
    for a,b in spans:
        for z in (.38,.72):
            box((a+b)/2,.095,z,b-a,.03,.055,iron)
        box((a+b)/2,.1,3.05,b-a,.24,.24,wood,.02)
    for x in xs:
        window(x,.05,base,w,h,False,True)
    for x in posts:
        box(x,.11,1.6,.2,.24,3.16,wood,.022)
        bead(x,.25,2.6,.05,brass)

# ---- outside ----
kit.section='Exterior0'
with place((0,-D,0),pi):
    xs,ps=spread(2*W,6)
    elevation(2*W,xs,ps)
with place((W,0,0),-pi/2):
    xs,ps=spread(2*D,4)
    elevation(2*D,xs,ps)
with place((-W,0,0),pi/2):
    elevation(2*D,[-4.5,1.2,4.6],[-6.4,-3.0,-.35,2.9,6.4])
    # Tyres hang on the blind wall behind the boiler.
    for x,z,R in [(-1.68,1.95,.62),(-1.68,1.95,.46),(-1.68,1.95,.31)]:
        with pose((x,.17,z),FRONT):
            ring(R,R-.045,.07,iron if R!=.46 else madder,20)
    for k in (-1,0,1):
        rod((-1.68+k*.46,.05,2.55-.13*abs(k)),(-1.68+k*.46,.27,2.58-.13*abs(k)),.03,honey,6)
with place((0,D,0)):
    elevation(2*W,[s*x for s in [-1,1] for x in (4.8,7.12)],[s*x for s in [-1,1] for x in (3.56,5.96,8.27)],1.2,1.98,1.55)
    box(0,-.15,2.85,3.1,.3,.7,'e9c690')
    box(0,.1,2.63,3.9,.36,.26,wood,.026)
    for k in range(-6,7):
        box(k*.27,.29,2.63,.1,.03,.1,sun if k%2 else ivory,0,(0,pi/4,0))
    box(0,.3,.075,3.3,.76,.09,stone,.014)
    for s in [-1,1]:
        box(s*1.66,.08,1.3,.22,.38,2.56,wood,.024)
        box(s*1.66,.13,.25,.36,.5,.5,stone,.035)
        # Painted leaf: a gold wheel, corner flowers and a dog-tooth border.
        cx=s*2.6
        for k in range(7):
            box(s*(1.93+k*.225),.24,1.27,.217,.08,2.34,madder if k%2 else 'a8382e',.01)
        for z in (.18,2.36):
            box(cx,.295,z,1.56,.035,.1,sun)
        for x in (s*1.86,s*3.34):
            box(x,.295,1.27,.08,.035,2.2,sun)
        for z in (.36,2.18):
            for k in range(8):
                box(s*(1.98+k*.177),.29,z,.08,.03,.08,teal if k%2 else ivory,0,(0,pi/4,0))
        with pose((cx,.31,1.27),FRONT):
            ring(.6,.5,.05,teal,24)
            ring(.65,.6,.04,sun,24)
            for k in range(8):
                q=k*pi/4
                rod((0,0,0),(.52*cos(q),.52*sin(q),0),.032,sun if k%2 else ivory,4)
        rosette(cx,.31,1.27,.23,ivory,madder,8)
        for t in (-1,1):
            for z in (.62,1.9):
                rosette(cx+t*.53,.29,z,.12,teal if z<1 else ivory,sun,6)
                sprig(cx+t*.3,.29,z-.13,-t,.55)
        beam(s*1.9,.05,2.72,s*1.9,.42,2.72,.08,ink)
        lantern(s*1.9,.42,2.16,1)
        # Painted hoops swing under the eaves.
        garland((s*3.5,2.62),(s*6.0,2.62),.13,8,[.12,.18,.14,.21],.87)
        garland((s*6.0,2.62),(s*8.6,2.62),.13,8,[.18,.12,.21,.14],.87)
        # Small casks under the windows.
        for x in (4.8,7.12):
            for k in (-1,0,1):
                with place((s*x+k*.62,.52,.08)):
                    if k==0:
                        cask(.33,.5,'9c6a3c',12,brass,False)
                        rod((0,0,.4),(0,0,.44),.28,'4a3524',12)
                        bouquet(0,0,.42,.36,18)
                    elif (k+int(x))%2==0:
                        cask(.25,.6,honey,12,[teal,madder][s>0])
                    else:
                        with pose((0,-.02,.36),FRONT-.22):
                            wheel(.36,[sun,madder,teal,leaf][(int(x)+k+s)%4],ivory,8,True,None,14)

# ---- roof ----
def patch(x0,y0,cols,rows,s=1,base=None):
    # Amber repair: overlapping shingles nailed over the old course.
    pitch=atan2(RISE,D+OVER)
    for j in range(rows):
        for i in range(cols):
            if r.random()<.14 and i in (0,cols-1):
                continue
            x=x0+(i-(cols-1)/2+.5*(j%2)-.25)*.42
            y=y0+(j-(rows-1)/2)*.35
            box(x,s*y,slope(y)+.175+r.uniform(0,.02),.4,.47,.05,r.choice(amber),0,(-s*(pitch+.05),0,0))

kit.section='Roof'
roof(W+.5,D+OVER,EAVE,RISE,moss)
for x,y,c,n,s in [(-6.9,2.0,4,4,1),(-3.6,2.6,3,3,1),(7.4,3.4,3,4,1),(3.7,1.5,4,3,1),(-7.6,5.4,3,3,1),(4.1,5.9,3,2,1),(6.6,.95,3,2,1),
                  (-6.4,4.6,4,4,-1),(-.3,2.6,5,4,-1),(6.6,3.0,4,5,-1),(1.0,5.5,4,3,-1),(-5.9,1.6,3,2,-1)]:
    patch(x,y,c,n,s)
for k in range(34):
    y=r.uniform(.6,6.8)
    s=r.choice([-1,1])
    x=r.uniform(-8.6,8.6)
    if s>0 and abs(x)<3.6: continue
    bead(x,s*y,slope(y)+.13,r.uniform(.1,.19),r.choice(leaves[1:]),.45,6)
# Front gable with the great wheel.
back,front=.6,D+.9
GZ,GR,GH=4.05,2.6,3.3
with place((0,(back+front)/2,0),pi/2):
    roof((front-back)/2,GH,GZ,GR,moss,False)
with place((0,D+.28,0)):
    side=[(s*2.2,3.18,.84,.86) for s in (-1,1)]
    pierced_wall(5.9,-.1,.24,2.95,4.0,side,'e9c690')
    for x,z,w,h in side:
        window(x,.05,z,w,h,False,False)
    for s in [-1,1]:
        box(s*2.86,-1.35,3.6,.2,2.7,1.2,'e9c690')
        box(s*2.88,.06,3.55,.24,.28,1.2,wood,.02)
        beam(s*3.28,.66,GZ-.02,0,.66,GZ+GR,.2,madder)
        for k in range(1,9):
            box(s*3.28*(1-k/9),.775,GZ+GR*k/9,.09,.03,.09,sun,0,(0,pi/4,0))
        beam(s*2.88,.05,3.2,s*2.88,.6,3.95,.15,oak)
    box(0,.1,4.02,6.0,.32,.2,wood,.024)
    box(0,.12,3.07,6.0,.3,.2,wood,.024)
    # Carved bearing block and the sign itself.
    CZ=4.72
    with pose((0,.4,CZ),FRONT):
        ring(1.32,1.08,.17,madder,36)
        ring(1.38,1.32,.2,iron,36)
        ring(1.1,1.06,.2,sun,36)
        for k in range(12):
            q=(k+.5)*pi/6
            c=[sun,ivory,teal][k%3]
            rod((.2*cos(q),.2*sin(q),0),(1.1*cos(q),1.1*sin(q),0),.085,c,6,.05)
            for u in (.5,.86):
                rod((u*cos(q),u*sin(q),0),((u+.06)*cos(q),(u+.06)*sin(q),0),.088,madder,6)
            q=k*pi/6
            box(1.2*cos(q),1.2*sin(q),.09,.13,.13,.03,ivory if k%2 else sun,0,(0,0,q+pi/4))
        rod((0,0,-.25),(0,0,.24),.33,teal,16,.26)
        for z in (-.02,.16):
            rod((0,0,z),(0,0,z+.05),.33,sun,16)
        rod((0,0,.24),(0,0,.3),.12,sun,10,.07)
    for k in range(8):
        q=k*pi/4
        bead(.19*cos(q),.66,CZ+.19*sin(q),.04,ivory)
    garland((-2.95,3.42),(-.02,3.32),.24,9,[.12,.16,.13,.18],.66)
    garland((.02,3.32),(2.95,3.42),.24,9,[.16,.12,.18,.13],.66)
rod((0,front-.1,GZ+GR),(0,front-.1,GZ+GR+.75),.07,ink,8,.02)
bead(0,front-.1,GZ+GR+.42,.13,sun)

def barrel_dormer(x,c):
    R,H=.9,3.1
    y0,cz=2.65,4.52
    with pose((x,y0,cz),FRONT):
        cask(R,H,c,18,iron,False,.09,(.06,.4,.72,.955))
        ring(R*.93,R*.68,.1,oak,20,0,2*pi,H-.05)
        ring(R*.7,R*.63,.13,sun,20,0,2*pi,H-.05)
        with part('Glass'):
            mesh([(R*.65*cos(k*pi/10),R*.65*sin(k*pi/10),H-.06) for k in range(20)],[tuple(range(20))],'c6e1ee',False)
        for k in range(8):
            q=k*pi/4
            rod((0,0,H-.03),(R*.65*cos(q),R*.65*sin(q),H-.03),.026,madder,5)
        rod((0,0,H-.06),(0,0,H+.02),.12,sun,10)
        rod((0,0,.9),(0,0,.95),R*.93,'4a3524',14)
    # Cradle blocks and a tap.
    for s in (-1,1):
        box(x+s*.62,y0+H-.18,3.86,.3,.3,.5,wood,.02,(0,s*.5,0))
    box(x,y0+H+.02,3.6,1.5,.16,.14,oak,.02)
    rod((x,y0+H-.05,3.8),(x,y0+H+.24,3.8),.05,brass,8)
    rod((x,y0+H+.17,3.8),(x,y0+H+.17,3.98),.028,brass,6)

for s in (-1,1):
    barrel_dormer(s*5.9,'9c6236' if s>0 else 'a56c3c')
    with place((0,0,0),pi):
        barrel_dormer(s*3.5,'a56c3c' if s>0 else '9c6236')
# Smoke cask astride the ridge: open staves around a dark core.
with place((4.3,0,6.75)):
    for s in (-1,1):
        box(0,s*.42,.15,1.9,.22,.44,wood,.03)
        box(s*.62,0,.36,.22,1.5,.2,wood,.03)
    with place((0,0,.42)):
        rod((0,0,.05),(0,0,1.45),.5,'2b211f',12)
        staved(.8,1.5,lambda v:bulge(v,.2),'9c6236',13,[(.08,iron),(.36,iron),(.7,iron),(.94,iron)])
        for j in range(6):
            a,b=1.12*(1-j/6.4),1.12*(1-(j+1)/6.4)
            n=16-2*(j//2)
            for k in range(n):
                q=2*pi*(k+.5*(j%2))/n
                e=pi*a/n*.94
                pts=[]
                for u,z,f in [(a+.06,1.42+j*.17,1),(b,1.42+(j+1)*.17,b/a)]:
                    pts.append([(u*cos(q)-t*e*f*sin(q),u*sin(q)+t*e*f*cos(q),z+h) for t,h in [(-1,0),(1,0),(1,.05),(-1,.05)]])
                loft(pts,r.choice(amber),True,False)
        rod((0,0,2.4),(0,0,3.35),.045,ink)
        bead(0,0,2.6,.13,sun)
        with pose((0,0,3.15),FRONT,0,0):
            wheel(.36,madder,sun,8,False,[ivory],16)
# Boiler chimney with a hoop of iron and a stepped crown.
CX,CY=-7.35,-1.6
def bricks(x,y,z0,z1,w,d):
    n=round((z1-z0)/.17)
    for j in range(n):
        z=z0+(j+.5)*(z1-z0)/n
        for s in (-1,1):
            for k in range(2):
                q=(k-.5)*w/2+(.06 if j%2 else -.06)
                box(x+q,y+s*d*.36,z,w/2-.02,d*.27,(z1-z0)/n-.02,tint(brick,r.uniform(.75,1.2)))
            box(x+s*w*.39,y,z,w*.2,d*.5,(z1-z0)/n-.02,tint(brick,r.uniform(.75,1.2)))
    box(x,y,(z0+z1)/2,w*.86,d*.84,z1-z0-.02,'cbb194')
bricks(CX,CY,3.1,8.0,.86,.86)
for z,t,c in [(6.35,1.14,stone),(8.03,1.1,stone),(8.16,.96,brick),(7.4,.93,iron)]:
    box(CX,CY,z,t,t,.13,c,.02)
for a in (-.2,.2):
    rod((CX,CY+a,8.2),(CX,CY+a,8.62),.15,'a9573a',10,.12)

# ---- inside ----
def boards(x0,x1,y0,y1,c='9a6841'):
    n=round((y1-y0)/.36)
    for k in range(n):
        y=y0+(k+.5)*(y1-y0)/n
        x=x0
        while x<x1-.05:
            a=min(x1-x,r.uniform(2.0,4.4))
            box(x+a/2,y,.03,a-.012,(y1-y0)/n-.01,.074,tint(c,r.uniform(.76,1.1)))
            x+=a

def wall(x0,y0,x1,y1,h=2.0):
    # Low partition with posts at both ends.
    a=abs(x1-x0)>abs(y1-y0)
    l=max(abs(x1-x0),abs(y1-y0))
    with place(((x0+x1)/2,(y0+y1)/2,0),0 if a else pi/2):
        partition(0,0,l,h)

def plank_stack(x,y,length,n,layers,c=fresh,axis=0,z=.1,w=.17,t=.055):
    # Air-dried staves, alternate layers crossed.
    with place((x,y,z),axis):
        for j in range(layers):
            if j%2:
                for s in (-1,0,1):
                    box(s*length*.42,0,j*t+t/2,.07,n*w,t*.9,oak)
            else:
                for k in range(n):
                    box(r.uniform(-.03,.03),(k-(n-1)/2)*w,j*t+t/2,length,w*.9,t*.9,tint(c,r.uniform(.8,1.12)))

def shavings(x,y,n,spread_=.7):
    for k in range(n):
        q=r.random()*pi
        u,v=x+r.gauss(0,.5)*spread_,y+r.gauss(0,.5)*spread_
        box(u,v,.083+.004*(k%4),r.uniform(.1,.22),.045,.02,r.choice([fresh,ivory,'e6c48c']),0,(0,r.uniform(-.2,.2),q))

def mallet(x,y,z,q=0):
    with place((x,y,z),q):
        rod((-.22,0,.05),(.1,0,.05),.018,oak,5)
        rod((.1,-.1,.05),(.1,.1,.05),.055,honey,8)

def horse(x,y,q,c=honey):
    # Cooper's shaving horse with a clamped stave.
    with place((x,y,0),q):
        box(0,0,.5,1.5,.24,.09,c,.02)
        for u in (-.6,.6):
            for s in (-1,1):
                beam(u,s*.07,.48,u*1.08,s*.26,.09,.065,oak)
        box(.28,0,.66,.75,.2,.05,oak,0,(0,-.28,0))
        box(.3,0,.72,.08,.08,.75,wood)
        box(.3,0,1.06,.13,.34,.12,wood,.02)
        box(.35,0,.79,1.0,.12,.035,fresh,0,(0,-.28,0))
        box(-.45,0,.57,.4,.3,.05,madder,.02)

kit.section='Room0'
boards(-W+.2,W-.2,-D+.2,D-.2)
box(0,D-.1,.035,3.1,.32,.075,stone)
# Flagstones under the boiler and the tyring platform.
for x0,x1,y0,y1 in [(-8.1,-3.55,-1.95,.0),(2.3,5.35,2.85,6.15)]:
    m,n=round((x1-x0)/.62),round((y1-y0)/.46)
    for j in range(n):
        for i in range(m):
            box(x0+(i+.5)*(x1-x0)/m,y0+(j+.5)*(y1-y0)/n,.045,(x1-x0)/m-.016,(y1-y0)/n-.016,.08,tint('9c8f80',r.uniform(.74,1.08)))
# Felloe patterns and painted samples hang on the store partition.
for y,z,R,c,t in [(-2.55,1.25,.42,teal,sun),(-.15,1.3,.5,madder,ivory)]:
    with pose((4.27,y,z),0,-pi/2,0):
        wheel(R,c,t,8,True,[ivory,sun],16)
box(4.29,-1.38,1.72,.05,1.3,.08,wood)
for k in range(4):
    with pose((4.26,-1.86+k*.32,1.1),0,-pi/2,0):
        ring(.62-.04*k,.52-.04*k,.03,[ash,fresh,honey,ash][k],8,-.55,.55)
box(4.29,-5.3,1.5,.05,1.1,.08,wood)
for k in range(3):
    box(4.27,-5.65+k*.35,1.05,.02,.26,.8,'9aa3a8')
    box(4.26,-5.65+k*.35,1.48,.06,.3,.09,[madder,sun,teal][k])
box(-3.52,-2.6,1.45,.05,.7,.08,wood)
for k in range(2):
    rod((-3.55,-2.78+k*.34,.8),(-3.55,-2.78+k*.34,1.5),.025,honey,5)
    box(-3.56,-2.74+k*.34,1.5,.05,.24,.15,'7d8790')
for s in [-1,1]:
    box(s*(W-.14),0,.21,.28,2*D,.42,wood,.02)
    box(s*(W+1.56)/2,D-.14,.21,W-1.56,.28,.42,wood,.02)
box(0,-D+.14,.21,2*W,.28,.42,wood,.02)
wall(-W+.25,-2.05,-3.4,-2.05)
wall(-3.4,-D+.25,-3.4,-4.6)
wall(-3.4,-3.1,-3.4,-2.0)
wall(4.4,-D+.25,4.4,-4.6)
wall(4.4,-3.1,4.4,.75)
wall(4.4,.7,W-.25,.7)
for x in (-3.4,4.4):
    # Painted wheel boards name the two stores.
    with pose((x,-3.12,2.3),0,0,0):
        with pose((0,0,0),FRONT):
            ring(.26,.2,.07,sun if x<0 else teal,16)
            for k in range(4):
                box(0,0,0,.44,.05,.05,madder,0,(0,0,k*pi/4))
# Full-size setting-out drawing in chalk on the boards.
with place((0,1.0,.072)):
    for R in (.95,.82,.17):
        ring(R,R-.03,.012,ivory,36)
    for k in range(12):
        q=k*pi/6
        box(.5*cos(q),.5*sin(q),0,.64,.018,.012,ivory,0,(0,0,q))
    rod((.55,-.62,.02),(1.0,-.1,.02),.02,sun,5)
# Two free posts carry lanterns.
for s in (-1,1):
    x=s*2.1
    box(x,1.55,1.55,.2,.2,3.0,wood,.02)
    box(x,1.55,.14,.34,.34,.18,stone,.03)
    beam(x,1.6,2.72,x,2.0,2.72,.08,ink)
    beam(x,1.62,2.3,x,1.93,2.68,.06,oak)
    lantern(x,2.0,2.18)
    for z in (1.5,1.75):
        with pose((x,1.67,z),FRONT):
            ring(.17,.14,.03,paint[(s>0)+int(z*4)%3],12)

# The unfinished cart on trestles.
with place((0,-2.15,0)):
    for x in (-1.15,1.15):
        box(x,0,.62,.14,1.7,.13,oak,.02)
        for s in (-1,1):
            beam(x-.24,s*.62,.08,x,s*.55,.62,.08)
            beam(x+.24,s*.62,.08,x,s*.55,.62,.08)
    for s in (-1,1):
        box(.35,s*.5,.77,4.2,.11,.16,fresh,.02)
        box(0,s*.78,1.0,3.1,.09,.12,fresh,.02)
    for k in range(6):
        box(-1.45+k*.58,0,.88,.1,1.7,.09,ash,.01)
    for k in range(9):
        # Planks laid on half of the bed only.
        box(-.95,(k-4)*.17,.95,1.25+.12*(k%3),.158,.04,tint(fresh,r.uniform(.85,1.1)))
    for s in (-1,1):
        for k in range(6):
            if s>0 and k>3: continue
            rod((-1.45+k*.58,s*.78,1.0),(-1.45+k*.58,s*.88,1.5),.032,ash,6)
        box(-.05 if s<0 else -.62,s*.89,1.52,3.15 if s<0 else 2.0,.07,.09,madder,.02)
    box(-1.56,0,1.25,.06,1.55,.5,madder,.015)
    for k in (-1,0,1):
        rosette(-1.53+0*k,0,1.25,.01,ivory)
    # Axles, the first wheel fitted, a second one waiting.
    for x in (-.9,1.0):
        rod((x,-1.06,.72),(x,1.06,.72),.055,iron,8)
    with pose((-.9,-.98,.72),FRONT):
        wheel(.62,sun,madder,10,True,[teal,ivory],20,teal)
    with pose((1.0,-.98,.72),FRONT):
        wheel(.62,ash,fresh,10,True)
    with pose((-.9,.98,.72),FRONT):
        wheel(.62,ash,fresh,10,True)
    mallet(-.5,.1,.97,.6)
    box(.55,.2,.98,.5,.07,.05,oak)
    rod((1.05,.35,.93),(1.4,-.2,.93),.024,iron,6)
shavings(.6,-.95,26,1.3)

# Steam box, boiler and rim bender.
with place((0,-1.52,0)):
    for x in (-6.0,-4.35):
        for s in (-1,1):
            beam(x-.2,s*.2,.08,x,s*.14,.86,.08)
            beam(x+.2,s*.2,.08,x,s*.14,.86,.08)
    box(-5.2,0,1.1,2.5,.46,.46,'8a5a35',.02)
    for x in (-6.2,-5.5,-4.8,-4.15):
        box(x,0,1.1,.07,.5,.5,iron)
    for k in range(3):
        for q in range(2):
            box(-3.93,(k-1)*.13,1.0+q*.17,.42-.06*k,.07,.08,fresh)
    box(-3.95,0,1.42,.32,.44,.05,oak,0,(0,.35,0))
bricks(CX,CY,.07,.9,1.05,.92)
bricks(CX,CY,1.5,3.1,.7,.7)
box(CX,CY,3.1,.74,.74,.05,brick)
box(CX,CY,3.12,.4,.4,.04,'2b211f')
rod((CX,CY+.05,.9),(CX,CY+.05,1.5),.44,'b5653a',16,.3)
rod((CX,CY+.05,1.16),(CX,CY+.05,1.2),.45,brass,16,.44)
line([(CX+.3,CY+.1,1.36),(CX+.62,CY+.1,1.36),(CX+.95,CY+.08,1.2)],.06,'b5653a',8)
box(CX,CY+.44,.4,.46,.05,.42,'241a1a')
with part('Glow'):
    for k in range(5):
        bead(CX-.16+k*.08,CY+.47,.27+.05*(k%2),.075,'ff9a3c',1.5,6)
for k in range(5):
    rod((CX-.42+.17*(k%4),-.92,.14+.13*(k//4)),(CX-.36+.17*(k%4),-.62,.14+.13*(k//4)),.065,oak,7)

with place((-5.3,.82,0)):
    for x in (-1.0,1.0):
        for s in (-1,1):
            box(x,s*.5,.38,.17,.17,.66,wood,.02)
        box(x,0,.2,.13,1.0,.13,oak)
    box(0,0,.77,2.4,1.36,.16,oak,.03)
    # Semicircular former with a steamed felloe drawn around it.
    with pose((-.15,-.42,.85)):
        ring(.72,.0,.2,'7a4b2c',18,0,pi,.1)
        ring(.83,.725,.12,fresh,18,-.0,pi,.11)
        ring(.855,.83,.13,iron,18,0,pi,.11)
        for s in (-1,1):
            box(s*.78,-.13,.11,.1,.3,.12,fresh)
        for k in range(5):
            q=pi*(k+.5)/5
            rod((.93*cos(q),.93*sin(q)*.98,0),(.93*cos(q),.93*sin(q)*.98,.27),.035,iron,7)
        rod((0,0,.18),(0,0,.36),.08,brass,8)
        rod((-.06,.1,.3),(.92,.5,.33),.035,honey,7)
    # Windlass that pulls the strap.
    with pose((1.32,0,.92),FRONT):
        rod((0,0,-.5),(0,0,.5),.1,honey,10)
        for k in range(4):
            q=k*pi/2+.4
            rod((0,0,.52),(.42*cos(q),.42*sin(q),.52),.03,oak,6)
        for k in range(5):
            rod((0,0,-.2+k*.06),(0,0,-.16+k*.06),.12,'cea465',10)
    for s in (-1,1):
        box(1.32,s*.42,.45,.16,.13,.95,wood,.02)
shavings(-4.6,1.8,14)

# Coopers' corner.
splay=lambda v:1.36-.5*v**.7
with place((-3.15,4.75,.07)):
    staved(.5,.95,splay,fresh,18,[(.97,madder),(.72,iron)])
    rod((0,0,.02),(0,0,.2),.2,iron,10,.26)
    with part('Glow'):
        for k in range(7):
            q=k*2*pi/7
            bead(.13*cos(q),.13*sin(q),.24+.05*(k%2),.08,'ff9a3c',1.4,6)
with place((-4.75,4.95,.07)):
    # Raised staves: the ring is still missing five of them.
    for k in range(13):
        q=.2+k*2*pi/18
        with pose((.5*cos(q),.5*sin(q),.45),0,0,q):
            box(0,0,0,.035,.16,.9,tint(fresh,r.uniform(.8,1.12)),0,(0,-.05,0))
    with pose((0,0,.72)):
        ring(.56,.53,.05,iron,18)
    with pose((0,0,.08)):
        ring(.6,.565,.05,sun,18)
    for k in range(3):
        box(.62+.05*k,-.75+.06*k,.05+.04*k,.14,.9,.035,fresh,0,(0,0,.5+.2*k))
with place((-6.2,4.85,.07)):
    cask(.46,1.0,honey,16,iron,False)
    rod((0,0,.8),(0,0,.83),.4,oak,16)
    with pose((0,0,.99)):
        ring(.42,.36,.05,fresh,16)
    box(.05,0,1.04,1.0,.09,.05,oak,0,(0,0,.5))
    mallet(.1,.05,1.06,.5)
for j,(x,z) in enumerate([(-7.68,.42),(-7.68,1.09)]):
    lying(x,5.45,z,.34,.8,'a8703e',hoop=[iron,madder][j%2])
lying(-7.03,5.45,.42,.34,.8,'9c6236',hoop=teal)
# Hoop pegs under the west window, a horse and buckets.
box(-7.95,2.75,1.25,.1,1.9,.14,wood,.015)
for k in range(4):
    y=2.05+k*.47
    rod((-7.95,y,1.28),(-7.6,y,1.33),.03,honey,6)
    for q in range(3):
        R=.42-.07*((k+q)%3)
        with pose((-7.85+q*.09,y,1.3-R+.03),0,pi/2,0):
            ring(R,R-.035,.04,paint[(k*2+q)%5] if q%2 else iron,16)
horse(-5.7,3.55,0)
shavings(-5.4,3.2,24,1.4)
for k in range(3):
    with place((-1.95-.03*k,4.55+.48*k,.07)):
        loft([[(a*cos(q*pi/6),a*sin(q*pi/6),z) for q in range(12)] for z,a in [(0,.17),(.36,.22),(.36,.19),(.05,.15)]],[honey,ash,oak][k],False)
        rod((0,0,.03),(0,0,.05),.16,wood,12)
        for z in (.09,.28):
            rod((0,0,z),(0,0,z+.03),.186+.1*z,[madder,teal,sun][k],12)
        arc(0,0,.33,.2,.2,iron,.012,8)

# Tyring platform with a wheel locked down on it.
with place((3.85,4.25,0)):
    for k in range(16):
        q=(k+.5)*pi/8
        box(1.06*cos(q),1.06*sin(q),.12,.3,.41,.2,tint(stone,r.uniform(.72,1.1)),.03,(0,0,q))
    rod((0,0,.08),(0,0,.25),1.0,'4a4650',28)
    ring(1.0,.9,.03,'5f5a63',28,0,2*pi,.26)
    with pose((0,0,.37)):
        wheel(.78,ash,fresh,12,False,None,24)
        ring(.84,.785,.12,'b5432a',24)
    rod((0,0,.4),(0,0,.78),.035,iron,8)
    rod((-.18,0,.72),(.18,0,.72),.03,brass,6)
    for s in (-1,1):
        rod((.7,s*.06,.47),(1.5,s*.16-.3,.62),.025,iron,6)
for k in range(2):
    with place((2.35,5.35+.45*k,.07)):
        cask(.21,.38,'8a5a35',12,iron,False)
        rod((0,0,.3),(0,0,.32),.18,'4f8a94',12)
# Wheel stool: spokes being driven into a hub.
with place((6.55,4.5,0)):
    for k in range(3):
        q=k*2*pi/3+.3
        beam(.5*cos(q),.5*sin(q),.08,.28*cos(q),.28*sin(q),.6,.09,oak)
    ring(.4,.2,.1,honey,14,0,2*pi,.62)
    rod((0,0,.5),(0,0,.95),.17,ash,12,.14)
    for z in (.6,.86):
        rod((0,0,z),(0,0,z+.04),.18,iron,12)
    for k in range(12):
        q=k*pi/6
        if k in (3,4):
            continue
        rod((.14*cos(q),.14*sin(q),.76),(.78*cos(q),.78*sin(q),.76),.043,tint(fresh,r.uniform(.85,1.1)),5,.03)
    for a in (0,1.05,2.1):
        ring(.88,.76,.09,ash,6,a-.3-.5,a+.45-.3-.5,.76)
stool(5.35,5.65)
mallet(6.0,5.72,.07,.3)
shavings(6.4,3.4,16)
# Ranks of finished wheels leaning on the store wall and hung on the east side.
for x,dy,R,c,s,m in [(5.12,0,.58,madder,ivory,[sun]),(6.12,0,.42,teal,sun,[ivory]),(7.25,0,.66,ash,fresh,None),(5.68,.17,.3,sun,madder,[teal,ivory]),(6.62,.17,.34,leaf,ivory,[sun])]:
    with pose((x,1.02+dy+R*.13,.09+R),FRONT-.14):
        wheel(R,c,s,10 if R>.4 else 8,True,m,18)
box(6.3,1.02,.12,3.5,.12,.1,oak)
for y,z,R,c,s in [(2.75,1.35,.55,sun,teal),(3.95,1.05,.4,madder,sun),(5.6,1.15,.6,teal,ivory)]:
    with pose((7.98,y,z),0,-pi/2,0):
        wheel(R,c,s,10,True,[ivory],18)
    rod((8.1,y,z+.02),(7.8,y,z+.04),.035,iron,6)

# Rear benches: joinery on the left, cart painting on the right.
table(-1.25,-5.65,3.3,.85)
with place((-1.25,-5.65,.92)):
    for k in range(3):
        with pose((-1.15+.1*k,.1-.12*k,.04+.07*k)):
            ring(.6,.47,.065,tint(ash,.9+.1*k),7,pi*.3,pi*.75)
    with pose((.05,.02,.12)):
        rod((0,-.25,0),(0,.25,0),.12,ash,10)
        for s in (-1,1):
            rod((0,s*.2-.02,0),(0,s*.2+.02,0),.13,iron,10)
    box(.65,.1,.04,.5,.09,.08,honey,.02)
    box(.68,.1,.11,.08,.05,.1,wood)
    mallet(1.15,-.1,0,1)
    box(1.35,.45,-.14,.36,.16,.22,wood,.02)
    rod((1.35,.4,-.14),(1.35,.66,-.14),.03,iron,6)
shavings(-1.2,-4.8,18,1.1)
table(2.55,-5.65,2.6,.85)
for k in range(7):
    with place((1.5+k*.23,-5.8+.13*(k%2),.92)):
        rod((0,0,0),(0,0,.16),.085,['b98d5b','8c5c3b'][k%2],9)
        rod((0,0,.16),(0,0,.175),.07,paint[k%5],9)
        rod((.02,0,.14),(.07,.03,.36),.011,honey,4)
box(3.25,-5.55,.95,.8,.55,.05,teal,.01)
for k in (-1,0,1):
    with pose((3.25+k*.25,-5.55,.98),pi/2):
        rosette(0,0,0,.1,ivory if k else sun,madder,6)
# A tailboard dries on an easel.
with pose((3.8,-4.95,.62),.0,0,-.5):
    for s in (-1,1):
        beam(s*.3,-.25,-.54,s*.12,0,.62,.05,oak)
    box(0,.06,.18,.95,.05,.6,madder,.015)
    box(0,.09,.45,.95,.02,.05,sun)
    box(0,.09,-.09,.95,.02,.05,sun)
    rosette(0,.09,.18,.18,ivory,sun,8)
    for s in (-1,1):
        rosette(s*.34,.09,.18,.09,teal,ivory,6)
box(.55,-D+.36,1.35,.7,.09,1.3,wood,.015)
for k in range(4):
    with pose((.35+.13*k,-D+.43,1.5+.1*(k%2)),FRONT):
        ring(.16,.13,.03,paint[k],12)

# Tool room.
with place((-5.75,-D+.36,0)):
    for z in (1.0,1.55):
        box(0,.02,z,1.0,.08,.12,wood)
    box(0,-.02,1.35,1.25,.05,1.5,oak,.01)
    for k in range(5):
        x=(k-2)*.22
        rod((x,.1,.75),(x,.1,1.6),.02,honey,5)
        if k%2:
            box(x+.05,.11,1.65,.2,.035,.14,'7d8790',.01)
        else:
            rod((x-.08,.11,1.68),(x+.08,.11,1.68),.05,iron,7)
box(-7.75,-4.3,.55,.62,3.3,.95,'7a4b2c',.02)
box(-7.73,-4.3,1.05,.72,3.4,.07,honey,.015)
for k in range(6):
    for j in range(2):
        box(-7.425,-5.65+k*.54,.35+.4*j,.03,.48,.34,[oak,madder,teal][(k+j)%3],.01)
        bead(-7.4,-5.65+k*.54,.35+.4*j,.03,brass)
for k in range(9):
    y=-5.75+k*.36
    if k%3==0:
        box(-7.75,y,1.13,.42,.1,.09,honey,.02)
        box(-7.7,y,1.2,.08,.06,.09,wood)
    elif k%3==1:
        rod((-7.95,y,1.11),(-7.65,y+.05,1.11),.025,honey,5)
        box(-7.55,y+.06,1.11,.2,.05,.02,'9aa3a8')
    else:
        # Drawknife.
        rod((-7.75,y-.13,1.11),(-7.75,y+.13,1.11),.02,'9aa3a8',5)
        for s in (-1,1):
            rod((-7.75,y+s*.13,1.11),(-7.58,y+s*.14,1.11),.022,madder,5)
with place((-5.55,-5.0,0)):
    # Treadle grindstone.
    for s in (-1,1):
        for t in (-1,1):
            beam(t*.42,s*.24,.08,t*.3,s*.2,.72,.08)
        box(0,s*.2,.72,1.0,.09,.1,oak,.015)
    with pose((0,0,.78),FRONT):
        rod((0,0,-.08),(0,0,.08),.42,'b7ab95',20)
        rod((0,0,-.3),(0,0,.36),.035,iron,7)
    box(0,0,.3,.9,.3,.12,'5b93a0')
    line([(0,.34,.78),(.15,.4,.9),(.15,.5,.9)],.025,iron,6)
with place((-4.1,-5.55,.07)):
    box(0,0,.27,.95,.6,.5,teal,.03)
    box(0,-.28,.75,.95,.09,.55,teal,.03,(.25,0,0))
    for s in (-1,1):
        box(s*.3,.31,.27,.07,.03,.5,brass)
    for k in range(5):
        rod((-.32+k*.16,-.15,.54),(-.3+k*.16,.2,.57),.022,[honey,madder][k%2],5)
with place((-6.1,-2.42,0)):
    # Trestle saw rack, blades up.
    box(0,0,.3,2.6,.36,.1,oak,.015)
    for s in (-1,1):
        box(s*1.2,0,.45,.1,.4,.8,wood)
    for k in range(5):
        x=-.9+k*.45
        box(x,.02,.75,.36,.02,.8,'9aa3a8')
        box(x,.02,1.2,.42,.06,.09,[madder,teal,sun][k%3],.01)
        box(x,.02,.36,.42,.06,.09,honey,.01)
lantern(-3.4,-2.0,2.75) if False else None
for x,y in [(-3.4,-4.7),(4.4,-4.7)]:
    box(x,y,2.4,.12,.12,1.2,wood)
    beam(x,y,2.95,x+(-.5 if x<0 else .5),y,2.95,.07,ink)
    lantern(x+(-.5 if x<0 else .5),y,2.4)

# Store of staves, spokes, hubs and felloes.
for j in range(3):
    # Pigeonholes hold spoke bundles, butt ends out.
    box(7.72,-2.5,.14+j*.62,.75,5.2,.08,oak,.012)
for k in range(6):
    box(7.72,-5.1+k*1.04,.78,.75,.08,1.5,wood)
for j in range(2):
    for k in range(5):
        y=-4.58+k*1.04
        kind=(k+j*2)%3
        for q in range(12):
            u,v=y+((q%4)-1.5)*.21,.27+j*.62+(q//4)*.15
            if kind==0:
                rod((8.0,u,v),(7.3+r.uniform(-.05,.03),u,v),.06,tint(fresh,r.uniform(.78,1.12)),6)
            elif kind==1:
                box(7.66+r.uniform(-.03,.03),u,v,.74,.18,.11,tint(ash,r.uniform(.78,1.1)))
            elif q<8:
                rod((7.95,u,v+.03),(7.42,u,v+.03),.09,tint('b98d5b',r.uniform(.8,1.1)),8)
for k in range(4):
    # On top: hubs and nested felloes seen from above.
    with place((7.7,-4.6+k*1.35,1.42)):
        if k%2:
            for q in range(3):
                rod((0,-.3+q*.3,0),(0,-.3+q*.3,.3),.12,ash,10,.1)
                rod((0,-.3+q*.3,.2),(0,-.3+q*.3,.24),.125,iron,10)
        else:
            for q in range(3):
                with pose((.3,0,.05+.07*q)):
                    ring(.62,.5,.06,tint(ash,.85+.12*q),8,pi*.7,pi*1.3)
for y,c in [(-2.35,fresh),(-1.15,ash),(.05,fresh)]:
    plank_stack(4.98,y,.95,4,15,c,pi/2,.09,.18,.062)
plank_stack(5.05,-5.6,.95,5,11,ash,0,.09,.17,.062)
with place((6.35,-5.6,.07)):
    cask(.36,.6,'8a5a35',14,iron,False)
    for k in range(9):
        q=k*2.4
        rod((.05*k**.5*cos(q)*1.6,.05*k**.5*sin(q)*1.6,.1),(.09*k**.5*cos(q)*1.2,.09*k**.5*sin(q)*1.2,1.05),.03,fresh,5)
with place((6.3,.28,.07)):
    for k in range(4):
        box((k-1.5)*.32,0,.25,.29,.5,.5,[madder,sun,teal,leaf][k],.02)
        box((k-1.5)*.32,0,.51,.22,.42,.02,'3a2a22')
        for q in range(4):
            bead((k-1.5)*.32+(q%2-.5)*.1,(q//2-.5)*.18,.53,.05,[iron,brass][k%2],1,5)

# ---- yard ----
kit.section='Yard'
for j in range(4):
    for i in range(20):
        x=-8.3+(i+.5)*.88+(j%2)*.0
        box(x,D+.255+j*.483,.045,.87,.477,.107,tint(stone,r.uniform(.7,1.12)),.02)
# Packed earth without joints, wheel ruts and a loose cobbled path.
for j in range(14):
    x=-16.9
    while x<-8.42:
        w=min(-8.41-x,r.uniform(1.1,2.6))
        box(x+w/2,-5.8+j,.035,w,1.0,.09,tint('a98a62',r.uniform(.94,1.05)))
        x+=w
for s in (-1,1):
    pts=[(-12+s*.62,7.5),(-12+s*.62,3.2),(-12.1+s*.7,.6),(-12.6+s*.8,-1.4)]
    for (u,v),(x,y) in zip(pts,pts[1:]):
        box((u+x)/2,(v+y)/2,.079,.2,sqrt((x-u)**2+(y-v)**2)+.05,.012,'86694a',0,(0,0,atan2(y-v,x-u)-pi/2))
for k in range(95):
    x,y=-12+r.gauss(0,.52),r.uniform(-.6,7.4)
    if abs(x+12)>1.15 or .5<abs(x+12)<.76:
        continue
    t=r.uniform(.13,.23)
    q=r.random()*pi
    rod((x,y,.06),(x,y,.1),t,tint(stone,r.uniform(.72,1.12)),7,t*.8)
for k in range(46):
    # Weeds gather along the fence and the house.
    x,y=r.choice([(r.uniform(-16.6,-14),7.35),(-16.55,r.uniform(3.4,7.2)),(r.uniform(-16.4,-8.8),-6.0),(-8.6,r.uniform(-6,7)),(-16.55,r.uniform(-6,-1.2))])
    bead(x+r.uniform(-.1,.1),y+r.uniform(-.08,.08),.12,r.uniform(.06,.14),r.choice(leaves),1.1,5)
shavings(-10.7,1.0,26,1.0)
# Fence of barrel staves with a half-wheel arch over the passage.
def fence(x0,y0,x1,y1):
    l=sqrt((x1-x0)**2+(y1-y0)**2)
    n=max(1,round(l/2.1))
    with place((x0,y0,0),atan2(y1-y0,x1-x0)):
        for k in range(n+1):
            box(l*k/n,0,.62,.17,.17,1.2,wood,.02)
            bead(l*k/n,0,1.28,.11,[madder,sun][k%2])
        for z in (.36,.88):
            box(l/2,0,z,l,.07,.09,oak)
        m=round(l/.21)
        for k in range(m):
            x=(k+.5)*l/m
            if min(abs(x-l*q/n) for q in range(n+1))<.12:
                continue
            h=.86+.14*cos(k*2*pi/10)
            box(x,.055,.1+h/2,.15,.035,h,tint(r.choice([honey,oak,ash]),r.uniform(.8,1.1)))
fence(-16.8,7.6,-13.45,7.6)
fence(-10.55,7.6,-8.65,7.6)
fence(-16.8,3.2,-16.8,7.6)
fence(-16.8,-6.2,-16.8,-1.0)
fence(-16.6,-6.25,-8.7,-6.25)
for s in (-1,1):
    box(-12.0+s*1.4,7.6,1.2,.24,.24,2.3,wood,.025)
    box(-12.0+s*1.4,7.6,.2,.42,.42,.36,stone,.03)
    with pose((-12.0+s*1.4,7.74,1.35),FRONT):
        wheel(.24,sun,madder,8,False,None,12)
with pose((-12.0,7.6,2.3),FRONT):
    # Local Y points down after the turn, so the upper half runs from pi to 2 pi.
    ring(1.52,1.3,.2,madder,24,pi,2*pi)
    ring(1.58,1.52,.23,iron,24,pi,2*pi)
    for k in range(7):
        q=pi+k*pi/6
        rod((.28*cos(q),.28*sin(q),0),(1.32*cos(q),1.32*sin(q),0),.045,[sun,ivory][k%2],5)
    ring(.32,.0,.24,teal,12,pi,2*pi)
box(-12.0,7.6,2.32,3.1,.2,.14,wood,.02)
lantern(-12.0,7.6,1.86+.15) if False else None

# The finished wagon: painted body under a barrel top.
with place((-13.1,-2.9,0)):
    for x,R in ((-1.25,.72),(1.3,.55)):
        rod((x,-1.0,R+.08),(x,1.0,R+.08),.06,iron,8)
        for s in (-1,1):
            with pose((x,s*1.02,R+.08),s*FRONT):
                wheel(R,sun,madder,12,True,[teal,ivory],24,teal)
        box(x,0,.86+(.06 if R>.6 else 0),.2,1.5,.3,oak,.02)
    box(0,0,1.12,4.0,1.62,.16,wood,.02)
    # Flared sides.
    loft([[(x*2.0,y*a,z) for x,y in [(-1,-1),(1,-1),(1,1),(-1,1)]] for z,a in [(1.18,.72),(1.95,.98)]],madder)
    for s in (-1,1):
        for z,a,c in [(1.24,.76,sun),(1.92,.99,sun)]:
            box(0,s*a,z,4.05,.05,.08,c)
        for k in range(5):
            box(-2.0+k,s*.89,1.58,.07,.06,.78,sun,0,(-s*.33,0,0))
        for k in range(4):
            with pose((-1.5+k,s*.895,1.57),0 if s>0 else 0,0,0 if s>0 else pi):
                with pose((0,0,0),-.33):
                    box(0,-.005,0,.72,.03,.5,teal if k%2 else leaf)
                    rosette(0,.015,0,.16,ivory,sun,8)
                    for t in (-1,1):
                        rosette(t*.27,.015,.13,.05,sun,madder,5)
    # Canvas bows.
    bays=10
    for k in range(bays):
        a,b=-2.25+4.5*k/bays,-2.25+4.5*(k+1)/bays
        arcs=[[(x,1.06*cos(q*pi/12),1.95+1.1*sin(q*pi/12)) for q in range(13)] for x in (a,b)]
        m=arcs[0]+arcs[1]
        mesh(m,[(q,q+13,q+14,q+1) for q in range(12)],[ivory,'d9b36a',ivory,leaf][k%4] if k not in (0,bays-1) else madder)
    for x in (-2.25,2.25,0):
        line([(x,1.08*cos(q*pi/12),1.95+1.13*sin(q*pi/12)) for q in range(13)],.045,honey,5)
    for s in (-1,1):
        poly=[(1.0*cos(q*pi/10),1.95+1.03*sin(q*pi/10)) for q in range(11)]
        with place((s*1.98,0,0),-s*pi/2):
            poly_xz([(x,z) for x,z in poly],0,.06,'c8913f')
            if s>0:
                box(0,.05,1.95,.62,.05,1.45,teal,.01)
                box(0,.09,1.95,.5,.03,.05,sun)
                rosette(0,.085,2.3,.16,ivory,madder,8)
                rosette(0,.085,1.55,.13,sun,madder,6)
            else:
                rod((0,.02,2.35),(0,.07,2.35),.34,sun,16)
                rod((0,.05,2.35),(0,.09,2.35),.27,'5f93a0',16)
                box(0,.1,2.35,.54,.03,.04,wood)
                box(0,.1,2.35,.04,.03,.54,wood)
    # Steps and shafts.
    for k in range(3):
        box(2.3+k*.24,0,.92-k*.28,.26,.62,.06,honey,.01)
    for s in (-1,1):
        beam(2.15,s*.33,1.0,2.95,s*.33,.12,.07,oak)
        beam(-1.9,s*.4,1.0,-3.35,s*.42,.2,.09,madder)
# Heating fire: a tyre lies in a ring of coals.
with place((-14.3,3.4,0)):
    for k in range(18):
        q=k*pi/9
        box(1.28*cos(q),1.28*sin(q),.17,.32,.4,.24,tint(stone,r.uniform(.6,.95)),.05,(0,0,q))
    rod((0,0,.06),(0,0,.12),1.18,'2f2726',24)
    for k in range(20):
        q=k*2*pi/20+.1
        rod((.78*cos(q)-.13*sin(q),.78*sin(q)+.13*cos(q),.16),(.92*cos(q+.25),.92*sin(q+.25),.24),.055,r.choice(['4a3028','5d3a28',oak]),6)
    with pose((0,0,.33)):
        ring(.88,.82,.1,'c4482a',28)
    with part('Glow'):
        for k in range(18):
            q=k*2*pi/18
            bead(.84*cos(q),.84*sin(q),.2,r.uniform(.07,.12),r.choice(['ff9a3c','ffb84e','ff7a2c']),1.5,6)
    for k in range(5):
        q=k*1.25
        bead(.35*cos(q),.35*sin(q),.14,.13,'5b5150',.5,6)
    for s in (-1,1):
        rod((1.0,s*.3,.42),(2.0,s*.22+.2,.12),.03,iron,6)
with place((-15.95,5.3,.08)):
    cask(.36,.62,'8a5a35',14,iron,False)
    rod((0,0,.52),(0,0,.54),.32,'4f8a94',14)
# Barrel pyramid beside the house.
for j,row in enumerate([3,2,1]):
    for k in range(row):
        lying(-9.35-.76*(k+j/2),5.75 if j<2 else 5.75,.48+j*.64,.38,1.0,r.choice([honey,'9c6236','a8703e']),n=16,hoop=[iron,madder,sun][(k+j)%3])
for x in (-8.92,-11.25):
    box(x,5.75,.16,.14,1.0,.2,wood,.02,(0,0,0))
# Logs with pale ends.
for j,row in enumerate([4,3,2]):
    for k in range(row):
        y=-5.75+(k+j/2)*.5-.05
        z=.33+j*.42
        x=-14.7+r.uniform(-.12,.12)
        rod((x-1.6,y,z),(x+1.6,y,z),.24,r.choice(['6d4a30','7a5538','5f4430']),10,.22)
        for s in (-1,1):
            rod((x+s*1.6,y,z),(x+s*1.62,y,z),.2,fresh,10)
            rod((x+s*1.62,y,z),(x+s*1.63,y,z),.11,ash,8)
# Bent rims nested on bearers and a rack of them against the wall.
for q in range(2):
    with place((-9.55-.03*q,-4.55+q*2.0,0)):
        for s in (-1,1):
            box(0,s*.5,.12,1.2,.12,.12,wood)
        for j in range(7):
            with pose((.42,0,.22+j*.09),0,0,r.uniform(-.05,.05)):
                ring(.95-.04*(j%2),.83-.04*(j%2),.08,tint(ash,r.uniform(.8,1.12)),12,pi*.5,pi*1.5)
                if j%2==0:
                    ring(.66,.55,.08,tint(fresh,r.uniform(.8,1.1)),10,pi*.5,pi*1.5)
        with pose((.1,0,.88)):
            wheel(.42,[madder,teal][q],sun,8,True,[ivory],16)
plank_stack(-9.6,1.15,1.5,4,13,fresh,pi/2,.12,.2,.07)
# Rear strip: spare wheels and tyres.
for k,(x,R) in enumerate([(-5.6,.5),(-2.8,.42),(0,.55),(2.85,.45),(5.6,.52)]):
    with pose((x,-D-.36,.05+R),pi/2+.16):
        wheel(R,[ash,sun,madder,ash,teal][k],[fresh,madder,ivory,fresh,sun][k],10,True,None,16)
for s in (-1,1):
    with place((s*7.7+.0,-D-.55,.03)):
        cask(.36,.75,'7a5236',14,iron,False)
        rod((0,0,.64),(0,0,.66),.31,'4f8a94',14)
# Yard lamp by the fire.
with place((-16.2,1.6,0)):
    box(0,0,1.45,.16,.16,2.8,wood,.02)
    box(0,0,.15,.36,.36,.26,stone,.03)
    beam(0,0,2.75,.5,0,2.75,.08,ink)
    beam(0,0,2.3,.42,0,2.7,.06,oak)
    lantern(.5,0,2.2)
kit.export('wheelwrights.blend','wheelwrights.glb')
