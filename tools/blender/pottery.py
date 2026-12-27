"""Pottery workshop 0024 with two flats. Metres, local +Y towards the lane, kilns in the rear yard."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import building_parts as kit
from building_parts import *

kit.begin(24)
W, D = 8.4, 6.45
# Sand roof with terracotta courses, clay-pink plaster, burnt umber shutters with ochre braces.
kit.blue, kit.sea = '7c3a2c', 'd8a044'
terra, brick, umber, ochre = 'c0603a', '9c4a32', '7c3a2c', 'd8a044'
aqua, deep, leaf = '3f9a96', '2f6470', '7d9450'
wet, damp, dry, bisque = '86705f', 'a08c78', 'd9c8ab', 'df9560'
plaster, sand, straw = 'dda27a', 'f0d6a6', 'e2be62'
glazes = [aqua,ochre,brick,leaf,cream,'5b3426',deep]
fired = [terra,bisque,'ad5232','cf7a4a']
sandy = ['d9b26c','cfa45c','e2c07e','c79a55','d6ab69']
reds = ['b9583a','a94c33','c4653f']
RISE = 3.87
SLOPE = RISE/D
EAVE = 6.42-SLOPE*.6

def ring(t,z,n,x=0,y=0,squash=1):
    return [(x+t*cos(2*pi*k/n),y+t*squash*sin(2*pi*k/n),z) for k in range(n)]

def flat(pts,y,c):
    # Single painted face towards +Y. Points run CCW in XZ.
    mesh([(x,y,z) for x,z in pts],[tuple(range(len(pts)))],c,False)

def slab(x,y,z,w,d,h,c):
    # Paving block without the buried face.
    a,b,t=w/2,d/2,h/2
    mesh([(x+u*a,y+v*b,z+q*t) for q in (-1,1) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))],
         [(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],c)

def glow(f):
    saved=kit.section
    kit.section=saved+'Glow'
    f()
    kit.section=saved

# ---- pottery -------------------------------------------------------------
# Profiles as (height, radius) for a vessel one unit tall.
FORMS={
    'bowl':[(0,.34),(.08,.3),(.55,.72),(1,.92)],
    'cup':[(0,.3),(.5,.4),(1,.42)],
    'jar':[(0,.26),(.3,.43),(.62,.45),(.84,.3),(1,.35)],
    'jug':[(0,.24),(.28,.4),(.52,.38),(.76,.19),(1,.25)],
    'vase':[(0,.2),(.2,.29),(.48,.38),(.72,.2),(.86,.14),(1,.24)],
    'amphora':[(0,.11),(.18,.24),(.5,.34),(.72,.27),(.82,.12),(1,.17)],
    'bottle':[(0,.2),(.35,.27),(.58,.2),(.72,.08),(1,.1)],
    'pithos':[(0,.24),(.2,.38),(.55,.46),(.84,.33),(.9,.31),(1,.38)],
}
def ware(x,y,z,kind,t,c,band=None,n=7,handles=0,a=0):
    form=FORMS[kind]
    loft([ring(f*t,z+h*t,n,x,y) for h,f in form],c,False)
    h,f=form[-1]
    mesh(ring(f*t*.8,z+h*t+.006,n,x,y),[tuple(range(n))],tint(c,.42),False)
    if band:
        i=len(form)//2
        (h0,f0),(h1,f1)=form[i-1],form[i]
        loft([ring((f0+(f1-f0)*v+.012)*t+.004,z+(h0+(h1-h0)*v)*t,n,x,y) for v in (.45,.85)],band)
    for s in range(handles):
        b=a+s*pi
        hi,lo=(.86,.42) if kind in ('jug','amphora') else (.84,.5)
        q=max(v for _,v in form)*t
        p=[(q*.55,hi),(q*1.18,hi-.04),(q*1.28,(hi+lo)/2+.06),(q*.93,lo)]
        line([(x+u*cos(b),y+u*sin(b),z+v*t) for u,v in p],.05*t+.009,c,3)

def plate(x,y,z,t,c,mid,flat=True):
    # Lying on a shelf or hung on a wall facing local +Y.
    ends=((x,y,z),(x,y,z+.03)) if flat else ((x,y,z),(x,y+.035,z))
    up=(0,0,1) if flat else (0,1,0)
    for f,d,q in [(1,.035,c),(.72,.044,cream if c!=cream else ochre),(.42,.052,mid)]:
        rod((x,y,z),(x+up[0]*d,y+up[1]*d,z+up[2]*d),t*f,q,10 if f>.5 else 7)

def fish(x,y,z,t,c,s=1):
    for pts,q in [([(-.1,0),(.02,-.11),(.14,-.07),(.21,0),(.14,.07),(.02,.11)],c),([(-.21,-.11),(-.07,0),(-.21,.11)],c),
                  ([(.0,-.03),(.07,0),(.0,.06),(-.05,.03)],ochre)]:
        pts=[(x+s*u*t,z+v*t) for u,v in pts]
        flat(pts if s>0 else pts[::-1],y+(.022 if q==ochre else .015),q)
    box(x+s*.14*t,y+.02,z+.02*t,.03*t,.02,.03*t,ink)

def bird(x,y,z,t,c,s=1):
    for pts,q in [([(-.2,.03),(-.04,-.1),(.08,-.07),(.12,.05),(.2,.09),(.12,.14),(.04,.1),(0,.01)],c),([(-.1,0),(.04,-.04),(-.05,.14)],ochre)]:
        pts=[(x+s*u*t,z+v*t) for u,v in pts]
        flat(pts if s>0 else pts[::-1],y+(.022 if q==ochre else .015),q)
    box(x+s*.0*t,y,z-.13*t,.02*t,.02,.07*t,ink)

def tile_pic(x,y,z,t,k):
    # One painted tile of side t facing +Y.
    k%=4
    a=t/2-.01
    flat([(x-a,z-a),(x+a,z-a),(x+a,z+a),(x-a,z+a)],y+.03,cream if k%2==0 else [aqua,terra][k//2])
    if k==0:
        fish(x,y+.035,z,t*1.7,deep if int(x*3)%2 else aqua,1 if x<0 else -1)
    elif k==2:
        bird(x,y+.035,z-.01,t*1.75,brick,1 if x<0 else -1)
    else:
        for f,q,v in [(.32,ochre,.04),(.16,cream,.05)]:
            flat([(x-f*t,z),(x,z-f*t),(x+f*t,z),(x,z+f*t)],y+v,q)

def frieze(x0,x1,y,z,t=.46):
    n=round((x1-x0)/t)
    box((x0+x1)/2,y,z,x1-x0,.05,t,wood)
    for k in range(n):
        tile_pic(x0+(k+.5)*(x1-x0)/n,y,z,(x1-x0)/n,k)
    for v in [-1,1]:
        box((x0+x1)/2,y,z+v*(t/2+.03),x1-x0,.09,.06,umber)

# ---- shell ---------------------------------------------------------------
def elevation(length,j,holes,posts,skip=0,shutters=True,frieze_gap=None):
    z=3.2*j
    holes=[(x,z+q,w,h) for x,q,w,h in holes]
    paint=sand if j else plaster
    if skip:
        for s in [-1,1]:
            mid=s*(length/2+skip)/2
            with place((mid,0,0)):
                pierced_wall(length/2-skip,-.15,.3,z,z+3.2,[(x-mid,q,u,v) for x,q,u,v in holes if x*s>0],paint)
    else:
        pierced_wall(length,-.15,.3,z,z+3.2,holes,paint)
    if not j:
        # Plinth of rejected bricks: dark overfired ones among the red.
        for row in range(3):
            n=round(length/.56)+row%2
            for i in range(n):
                x=length*((i+.5)/n-.5)
                if not skip or abs(x)>skip+.3:
                    slab(x,.05,.15+row*.27,length/n-.02,.23,.255,tint(r.choice([brick,brick,terra,'7f4334','b98a5e']),r.uniform(.8,1.1)))
    for x,q,u,v in holes:
        window(x,.05,q,u,v,False,shutters)
        # Voussoirs in two clays, like the mouth of a kiln.
        a=u/2
        ht=v-a*.7
        for k in range(9):
            b=pi*(k+.5)/9
            box(x+(a+.17)*cos(b),.09,q+ht+(a*.7+.17)*sin(b),.2,.12,.2,[terra,cream][k%2],0,(0,-b,0))
    for q,t,c in [(z+3.05,.24,wood),(z+(.12 if j else .9),.17,oak)]:
        if skip and q<2:
            for s in [-1,1]:
                box(s*(length/2+skip+.2)/2,.11,q,length/2-skip-.2,.25,t,c,.02)
        else:
            box(0,.11,q,length+.1,.25,t,c,.02)
    if j:
        for a,b in ([(-length/2+.1,length/2-.1)] if not frieze_gap else [(-length/2+.1,-frieze_gap),(frieze_gap,length/2-.1)]):
            frieze(a,b,.02,3.68)
    for x in posts:
        box(x,.11,z+1.6,.21,.25,3.16,wood,.022)
        for s in [-1,1]:
            if skip<abs(x+s*.6)<length/2:
                beam(x,.12,z+2.36,x+s*.62,.12,z+2.97,.13)

def door_leaf(s):
    # Leaves folded against the wall: a jug in relief on each.
    for k in range(6):
        box(s*(1.98+k*.235),.3,1.29,.225,.09,2.36,umber)
    for z in [.36,2.2]:
        box(s*2.57,.365,z,1.42,.05,.13,ochre)
    for t in [-1,1]:
        box(s*2.57+t*.62,.365,1.28,.12,.05,1.75,ochre)
    pts=[(-.17,-.55),(.17,-.55),(.34,-.12),(.3,.16),(.13,.34),(.2,.55),(-.2,.55),(-.13,.34),(-.3,.16),(-.34,-.12)]
    poly_xz([(s*2.57+u,1.28+v) for u,v in pts],.375,.06,terra)
    box(s*2.57,.42,1.18,.56,.03,.1,cream)
    fish(s*2.57,.42,1.36,1.5,deep,-s)

GX=[4.62,7.05]
UX=[3.3,5.25,7.2]
for j in range(2):
    kit.section='Exterior%d'%j
    xs=[-6.95,-4.6,-2.3,0,2.3,4.6,6.95]
    ps=[-8.3,-5.77,-3.45,-1.15,1.15,3.45,5.77,8.3]
    with place((0,-D,0),pi):
        hs=[(x,.98 if not j else 1.0,1.24,1.8) for x in xs]
        if not j:
            # The yard door is kept shut; its place inside stays free.
            hs.pop(3)
        elevation(2*W,j,hs,ps,0,bool(j))
        if not j:
            for k in range(5):
                box((k-2)*.23,.1,1.2,.22,.12,2.2,umber,.01)
            for z in [.45,1.95]:
                box(0,.18,z,1.1,.05,.12,ink)
            for s in [-1,1]:
                box(s*.66,.1,1.22,.17,.24,2.3,oak,.02)
            box(0,.1,2.42,1.6,.26,.18,oak,.02)
            bead(.4,.21,1.15,.06,brass)
            box(0,.36,.07,1.5,.6,.14,stone,.02)
            frieze(-.62,.62,.1,2.72,.31)
    for s in [-1,1]:
        with place((s*W,0,0),-s*pi/2):
            elevation(2*D,j,[(x,1.0,1.12,1.68) for x in (-4.85,-1.65,1.65,4.85)],[-6.35,-3.25,0,3.25,6.35],0,bool(j))
    with place((0,D,0)):
        if j:
            elevation(2*W,1,[(s*x,1.0,1.04,1.72) for s in [-1,1] for x in UX],[s*x for s in [-1,1] for x in (2.1,4.28,6.23,8.3)],0,True,2.2)
            continue
        elevation(2*W,0,[(s*x,1.0,1.4,1.66) for s in [-1,1] for x in GX],[s*x for s in [-1,1] for x in (3.45,5.84,8.3)],1.55,False)
        box(0,-.15,2.85,3.1,.3,.7,plaster)
        for s in [-1,1]:
            # Gate posts of stacked glazed rings.
            box(s*1.7,.14,.2,.42,.56,.4,stone,.035)
            for k in range(9):
                rod((s*1.7,.16,.4+k*.256),(s*1.7,.16,.65+k*.256),.2-.012*(k%2),[terra,sand,aqua][k%3] if k%2==0 else brick,10)
            door_leaf(s)
            beam(s*2.0,.1,2.76,s*2.0,.62,2.76,.08,ink)
            lantern(s*2.0,.62,2.2)
        box(0,.34,.05,3.3,.9,.07,stone,.014)
        # Threshold mosaic of shards.
        for k in range(64):
            a=pi*r.random()
            t=1.35*sqrt(r.random())
            box(t*cos(a),.82+.72*t*sin(a),.105,r.uniform(.1,.2),r.uniform(.09,.16),.03,[terra,cream,aqua,ochre][int(t/.34)%4],0,(0,0,r.random()*3))

# ---- the sign: clay hands raise a vase on a wheel ------------------------
kit.section='Exterior1'
with place((0,D,0)):
    box(0,.04,4.95,4.0,.1,2.36,deep,.012)
    for k in range(24):
        a=2*pi*(k+.5)/24
        for t in range(2):
            q=1.02+t*.34
            if abs(q*1.3*cos(a))<1.88:
                box(q*1.3*cos(a),.12,4.98+q*.78*sin(a),.2,.05,.2,[ochre,aqua][(k+t)%2],0,(0,pi/4-a,0))
    for z in [3.77,6.1]:
        box(0,.12,z,4.1,.14,.12,ochre,.015)
    # Bracketed platform, underside at 2.95.
    box(0,.72,3.1,3.0,1.4,.16,oak,.02)
    frieze(-1.48,1.48,1.42,3.36,.37)
    for s in [-1,1]:
        box(s*1.42,.72,3.34,.14,1.36,.34,umber,.02)
        beam(s*1.3,.1,2.55,s*1.3,1.1,3.02,.15,wood)
    box(0,.7,3.36,2.74,1.3,.36,wood)
    with place((0,.74,0)):
        rod((0,0,3.54),(0,0,3.64),.36,wood,12)
        rod((0,0,3.64),(0,0,3.8),.7,honey,20)
        rod((0,0,3.68),(0,0,3.75),.72,ink,20)
        rod((0,0,3.8),(0,0,3.86),.5,wet,16)
        prof=[(3.86,.3),(4.0,.37),(4.25,.5),(4.55,.56),(4.85,.5),(5.1,.33),(5.32,.23),(5.55,.25),(5.7,.37)]
        loft([ring(t,z,18) for z,t in prof],terra)
        mesh(ring(.31,5.708,18),[tuple(range(18))],'5a2a1e',False)
        # Finger grooves and a painted band.
        for z,t in [(4.05,.41),(4.2,.485),(5.0,.42),(5.2,.295)]:
            loft([ring(t+.012,z+v,18) for v in (0,.035)],bisque)
        loft([ring(t+.014,z,18) for z,t in [(4.42,.532),(4.55,.56),(4.72,.532)]],cream)
        for k in range(12):
            a=2*pi*k/12
            box(.565*cos(a),.565*sin(a),4.57,.1,.1,.15,[aqua,brick][k%2],0,(0,0,a))
        clay='d9a06c'
        for s in [-1,1]:
            def at(b,t,z):
                return (s*t*cos(b),t*sin(b),z)
            up=.0 if s>0 else .34
            # Sleeve, forearm, palm, four bent fingers and a thumb.
            rod((s*1.92,-.72,4.0+up),(s*1.6,-.52,4.13+up),.31,umber,10,.27)
            rod((s*1.62,-.53,4.12+up),(s*1.56,-.49,4.145+up),.3,ochre,10)
            rod((s*1.62,-.54,4.12+up),(s*.86,-.2,4.42+up),.19,clay,10,.13)
            bead(s*.82,-.17,4.45+up,.17,clay,1.0,9)
            loft([[at(b,t,z+4.52+up) for t,z in [(.6,-.24),(.74,-.2),(.75,.2),(.6,.24)]] for b in (-.45,-.15,.2)],clay)
            for f in range(4):
                z=4.36+up+f*.125
                rr=.66 if z<4.8 else .58
                L=[.75,.95,1.0,.86][f]
                line([at(.12,rr+.03,z),at(.12+L*.4,rr,z+.02),at(.12+L*.75,rr-.02,z+.03),at(.12+L,rr-.05,z+.03)],.068,clay,7)
                bead(*at(.12+L,rr-.05,z+.03),.072,clay)
            line([at(-.1,.68,4.7+up),at(.15,.66,4.9+up),at(.42,.55,5.02+up)],.074,clay,7)

# ---- roof ----------------------------------------------------------------
def banded_roof(half,depth,z,rise):
    # Scalloped tiles laid in the bands of a painted pot.
    pitch=atan2(rise,depth)
    sl=sqrt(depth**2+rise**2)
    count=round(sl/.42)
    for s in (-1,1):
        box(0,s*depth/2,z+rise/2-.075,half*2,sl,.22,wood,0,(-s*pitch,0,0))
        m=Euler((-s*(pitch+.068),0,0)).to_matrix()
        for j in range(count):
            v=(j+.5)/count
            low=count-1-j
            num=round(half*2/.43)+j%2
            width=half*2/num
            for i in range(num):
                x=(i+.5)*width-half
                # From the eave: solid course, zigzag, then paired courses.
                wave=abs((i+(j%2)*.5)%8-4)
                if low in (0,7,8,14):
                    c=r.choice(reds)
                elif 2<=low<=5 and abs(wave-(low-1.5))<.75:
                    c=r.choice(reds)
                elif low==11 and i%4==0:
                    c='7c3a2c'
                else:
                    c=r.choice(sandy)
                k=width*.49
                t=sl/count*.61
                pts=[(-k,-t),(k,-t),(k,t*.55),(.62*k,t*.96),(0,t*1.12),(-.62*k,t*.96),(-k,t*.55)]
                cy=s*depth*v
                cz=z+rise*(1-v)+.077+r.uniform(-.014,.014)
                # Upper face and the exposed lower edges only.
                face=[m@Vector((a,b*s,h))+Vector((x,cy,cz)) for h in [-.045,.04] for a,b in pts]
                polys=[tuple(range(7,14))]+[(q,q+1,q+8,q+7) for q in range(1,6)]
                mesh(face,polys if s==1 else [f[::-1] for f in polys],tint(c,r.uniform(.88,1.08)),False)
        box(0,s*depth,z-.12,2*half+.21,.28,.29,wood,.04)
        for x in [-half,half]:
            beam(x,s*depth,z,x,0,z+rise,.24,umber)
    n=round(half*3)
    for i in range(n):
        a=half*2/n
        rod((-half+i*a,0,z+rise+.09),(-half+(i+1)*a,0,z+rise+.09),.21,reds[i%3],7,.18)
    for s in [-1,1]:
        with place((s*(half-.48),0,0),-s*pi/2):
            side=depth-.27
            edge=z+rise-(rise+.12)*.74/side
            for q in [-1,1]:
                pts=[(.74*q,z-.12),(side*q,z-.12),(.74*q,edge)]
                poly_xz(pts if q>0 else pts[::-1],0,.22,sand)
            poly_xz([(-.74,edge),(.74,edge),(0,z+rise)],0,.22,sand)
            pierced_wall(1.48,0,.22,z-.12,edge,[(0,z+.7,1.24,1.65)],sand)
            window(0,.25,z+.7,1.24,1.65)
            box(0,.13,z+.02,depth*2,.22,.26,wood)
            box(0,.13,z+.52,depth*1.78,.18,.14,wood)
            for x in [-4.6,-3.1,-1.62,1.62,3.1,4.6]:
                h=rise*(1-abs(x)/depth)
                box(x,.13,z+h*.5,.15,.18,h,wood)
            # Big show plates between the studs.
            for q in [-1,1]:
                plate(q*2.36,.13,z+1.35,.52,aqua,terra,False)
                plate(q*3.85,.13,z+1.0,.4,terra,deep,False)
            plate(0,.13,z+3.05,.4,ochre,brick,False)

kit.section='Roof'
banded_roof(W+.5,D+.6,EAVE,SLOPE*(D+.6))
PEAK=EAVE+SLOPE*(D+.6)
kinds=['jug','pithos','amphora','jar','vase','jug','bottle','pithos']
for s in [-1,1]:
    for k in range(8):
        x=s*(1.95+k*.93)
        i=(k*3+(s>0)*2)%8
        t=[.92,1.08][k%2]
        c=[terra,ochre,brick,aqua,bisque,'8a4a30','e7c98c',terra][(k+(s>0)*3)%8]
        rod((x,0,PEAK+.2),(x,0,PEAK+.33),.24,umber,8)
        ware(x,0,PEAK+.3,kinds[i],t,c,cream if c!='e7c98c' else brick,9,{'jug':1,'amphora':2}.get(kinds[i],0),pi/2 if k%2 else 0)
# Smoke louvre under a clay dome.
with place((0,0,0)):
    box(0,0,PEAK+.12,2.0,1.9,.75,umber,.02)
    for a in range(4):
        with place((0,0,0),a*pi/2):
            box(.83,.83,PEAK+1.0,.17,.17,1.2,oak)
            for k in range(5):
                box(0,.82,PEAK+.62+k*.2,1.55,.2,.05,honey,0,(-.6,0,0))
    box(0,0,PEAK+.98,1.36,1.36,.98,ink)
    box(0,0,PEAK+1.62,2.3,2.3,.14,oak,.03)
    prev=None
    for k in range(7):
        a0,a1=k*pi/2/7.6,(k+1)*pi/2/7.6
        z0=PEAK+1.68
        loft([ring(1.2*cos(a0),z0+1.15*sin(a0),16),ring(1.2*cos(a1)+.03,z0+1.15*sin(a1),16)],[terra,'d9b26c',reds[1]][k%3])
    ware(0,0,PEAK+2.72,'vase',.8,aqua,cream,10)
# Barrel dormers: the arch of a kiln mouth.
for s in [-1,1]:
    with place((s*4.75,5.55,0)):
        a,q,ht=.55,7.02,.73
        window(0,.03,q,2*a,ht+.7*a,False,False)
        spring=q+ht
        box(0,-.08,6.82,2.1,.2,.42,sand)
        for t in [-1,1]:
            box(t*.8,-.08,(q+spring)/2,.5,.2,ht,sand)
            box(t*.98,-1.25,7.2,.12,2.4,1.2,sand)
        inner=[(-a*cos(pi*k/12),spring+.7*a*sin(pi*k/12)) for k in range(13)]
        outer=[(-1.05*cos(pi*k/12),spring+1.05*sin(pi*k/12)) for k in range(13)]
        for k in range(12):
            poly_xz([inner[k],inner[k+1],outer[k+1],outer[k]],-.08,.2,sand)
            b=pi*(k+.5)/12
            box(-1.03*cos(b),.12,spring+1.03*sin(b),.24,.24,.27,[terra,cream][k%2],0,(0,b,0))
        for i in range(9):
            y0=.1-i*.4
            t=1.17-.012*(i%2)
            def arch(y,u):
                pts=[(u*cos(pi*k/10),spring+u*sin(pi*k/10)) for k in range(11)]+[(-(u-.1)*cos(pi*k/10),spring+(u-.1)*sin(pi*k/10)) for k in range(11)]
                return [(x,y,z) for x,z in pts]
            loft([arch(y0,t+.03),arch(y0-.42,t)],reds[i%3] if i%3!=1 else sandy[i%5])
        plate(0,.05,spring+.74,.17,aqua,terra,False)
# Chimney of the two tiled stoves.
with place((3.0,-1.3,0)):
    for k in range(9):
        box(0,0,8.6+k*.29,1.2+.1*(k==8),.86+.1*(k==8),.28,tint(brick,.85+.1*(k%3)),.015)
    for t in [-1,1]:
        rod((t*.3,0,11.0),(t*.3,0,11.65),.2,terra,10,.15)
        rod((t*.3,0,11.58),(t*.3,0,11.7),.19,ochre,10)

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
            slab(x+a/2,y,.03,a-.01,(y1-y0)/n-.008,.074,tint(c,r.uniform(.8,1.1)))
            x+=a

def pavers(x0,x1,y0,y1,c,a=.6,b=.3):
    n=round((y1-y0)/b)
    m=round((x1-x0)/a)
    for j in range(n):
        for i in range(m+j%2):
            lo=max(x0,x0+(i-.5*(j%2))*(x1-x0)/m)
            hi=min(x1,x0+(i+1-.5*(j%2))*(x1-x0)/m)
            slab((lo+hi)/2,y0+(j+.5)*(y1-y0)/n,.03,hi-lo-.014,(y1-y0)/n-.014,.074,tint(r.choice(c),r.uniform(.86,1.08)))

def splash(x,y,t,c=damp):
    m=9
    pts=[(x+t*r.uniform(.7,1.1)*cos(2*pi*k/m),y+t*r.uniform(.6,1)*sin(2*pi*k/m),.074) for k in range(m)]
    mesh(pts,[tuple(range(m))],c,False)
    for k in range(3):
        a=r.random()*6.28
        rod((x+t*1.35*cos(a),y+t*1.3*sin(a),.06),(x+t*1.35*cos(a),y+t*1.3*sin(a),.078),t*.13,c,6)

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
    box(x,y,z+.3,.1,.1,.75,wood)
    beam(x,y,z+.6,x+dx,y+dy,z+.6,.06,ink)
    lantern(x+dx,y+dy,z+.06,.8)

def post_lamp(x,y,dx,dy,h=2.5):
    box(x,y,h/2+.05,.13,.13,h,wood,.012)
    box(x,y,.1,.42,.42,.1,oak,.015)
    beam(x,y,h-.05,x+dx,y+dy,h-.05,.08)
    beam(x,y,h-.45,x+dx*.8,y+dy*.8,h-.06,.06)
    lantern(x+dx,y+dy,h-.6,.8)

def barrel(x,y,t=.34,h=.85,c=oak,fill=None):
    loft([ring(t*f,.07+z*h,12,x,y) for z,f in [(0,.82),(.5,1),(1,.84)]],c)
    for z,f in [(.18,.91),(.8,.93)]:
        rod((x,y,.07+z*h),(x,y,.11+z*h),t*f+.015,ink,12)
    if fill:
        rod((x,y,.07+h),(x,y,.085+h),t*.72,fill,12)

def bucket(x,y,z,c,t=.2):
    rod((x,y,z),(x,y,z+t*1.5),t*.78,honey,10,t)
    rod((x,y,z+t*.9),(x,y,z+t*1.05),t*.95,ink,10)
    rod((x,y,z+t*1.5),(x,y,z+t*1.52),t*.85,c,10)
    arc(x,y,z+t*1.45,t*.95,t*.9,ink,.012,6)

def rack(x,y,w,h,tiers,a,rows,depth=.46,back=True):
    # rows: (kind, size, colours, handles, band) for each shelf from below, the last stands on top.
    with place((x,y,0),a):
        for s in [-1,1]:
            for t in [-1,1]:
                box(s*(w/2-.04),t*(depth/2-.04),h/2+.05,.08,.08,h,oak)
        if back:
            for s in [-1,1]:
                beam(s*(w/2-.05),-depth/2+.03,.15,-s*(w/2-.05),-depth/2+.03,h,.05)
        for k in range(tiers+1):
            z=.16+k*(h-.16)/tiers
            box(0,0,z,w+.06,depth,.055,honey)
            if k<len(rows) and rows[k]:
                kind,t,cs,hd,band=rows[k]
                q=max(f for _,f in FORMS[kind])*t*2+.05
                n=int((w-.12)/q)
                for i in range(n):
                    if r.random()<.08:
                        continue
                    ware((i-(n-1)/2)*(w-.12)/n,r.uniform(-.03,.05),z+.028,kind,t*r.uniform(.93,1.05),cs[(i+k)%len(cs)],band if i%2 else None,7 if k==tiers else 6,hd,r.uniform(.6,2.4))

def row(x,y,z,length,kind,t,cs,n,handles=0,a=0,board=True,band=None):
    with place((x,y,0),a):
        if board:
            box(0,0,z+.02,length,.34,.04,'d9ae72')
        for k in range(n):
            ware(((k+.5)/n-.5)*length,0,z+.04,kind,t*r.uniform(.95,1.05),cs[k%len(cs)],band,7,handles,.9)

def wheel(x,y,stage,a=0):
    # Kick wheel. The potter sits on the local -Y side.
    with place((x,y,0),a):
        for s in [-1,1]:
            for t in [-.5,.5,-1.0]:
                box(s*.62,t,.4 if t>-1 else .3,.11,.11,.72 if t>-1 else .5,oak,.01)
            box(s*.62,-.25,.16,.1,1.55,.1,wood)
            box(s*.62,-.0,.74,.1,1.1,.1,wood)
            box(s*.62,-.78,.5,.1,.55,.08,wood)
        box(0,.5,.74,1.3,.12,.12,wood)
        rod((0,0,.2),(0,0,.32),.56,honey,18)
        rod((0,0,.22),(0,0,.3),.575,ink,18)
        for k in range(4):
            b=k*pi/4
            box(0,0,.33,1.0,.07,.03,oak,0,(0,0,b))
        rod((0,0,.3),(0,0,.86),.05,ink,8)
        # Splash tray open on the sides, so that the flywheel shows from above.
        box(0,.17,.78,.95,.78,.05,oak)
        for s in [-1,1]:
            box(s*.48,.17,.85,.05,.82,.16,honey)
        box(0,.57,.85,1.0,.05,.16,honey)
        rod((0,.0,.83),(0,.0,.89),.29,'a9a293',16)
        box(0,-.82,.58,1.24,.42,.08,honey,.02)
        box(0,-.82,.64,.6,.36,.06,[aqua,terra,leaf,ochre][stage],.03)
        rod((.33,.4,.81),(.33,.4,.94),.09,terra,8,.12)
        rod((.33,.4,.93),(.33,.4,.945),.1,'8fb3ae',8)
        bead(-.34,.4,.85,.07,straw,.7,6)
        box(-.2,.48,.83,.2,.03,.03,cream)
        z=.89
        if stage==0:
            loft([ring(t,z+h,12) for h,t in [(0,.24),(.1,.23),(.28,.13),(.36,.05)]],wet)
        elif stage==1:
            ware(0,0,z,'bowl',.3,wet,None,14)
        elif stage==2:
            loft([ring(t,z+h,14) for h,t in [(0,.19),(.05,.16),(.3,.15),(.5,.17),(.56,.2)]],wet)
            mesh(ring(.15,z+.565,14),[tuple(range(14))],'4a3b32',False)
            for h in [.12,.22,.34,.44]:
                loft([ring(.168,z+h+v,14) for v in (0,.02)],damp)
        else:
            ware(0,0,z,'pithos',.62,damp,cream,14,2)
        splash(-.75,.75,.17)
    
def straw_bed(x,y,z,w,d,n=26):
    for k in range(n):
        box(x+r.uniform(-.48,.48)*w,y+r.uniform(-.48,.48)*d,z+r.uniform(0,.04),r.uniform(.18,.34),.025,.02,tint(straw,r.uniform(.82,1.15)),0,(0,r.uniform(-.15,.15),r.random()*pi))

def crate(x,y,z,w,d,h,items,a=0):
    # Slatted crate with ware bedded in straw.
    with place((x,y,z),a):
        for s in [-1,1]:
            for k in range(3):
                box(0,s*d/2,(k+.5)*h/3,w,.04,h/3-.03,honey)
                box(s*w/2,0,(k+.5)*h/3,.04,d,h/3-.03,honey)
            for t in [-1,1]:
                box(s*(w/2+.01),t*(d/2+.01),h/2,.08,.08,h+.04,oak)
        box(0,0,h*.42,w-.04,d-.04,h*.8,'c39a45')
        straw_bed(0,0,h*.84,w,d,int(w*d*24))
        kind,t,cs,nx,ny,hd=items
        for i in range(nx):
            for j in range(ny):
                ware(((i+.5)/nx-.5)*(w-.1),((j+.5)/ny-.5)*(d-.08),h*.66,kind,t,cs[(i+j*2)%len(cs)],cream if (i+j)%2 else None,8,hd,r.random()*3)

def block(x,y,z,s,c=wet):
    box(x,y,z+s*.36,s,s*.8,s*.72,tint(c,r.uniform(.9,1.1)),.03)

def stairs():
    sx=-W+1.33
    for k in range(18):
        h=.09+k*3.2/18
        y=2.31-k*4.8/18
        box(sx,y,h,1.64,.279,.183,honey,.022)
        box(sx,y+.138,h-.02,1.5,.012,.12,[terra,cream,aqua][k%3])
        if k%2==0:
            rod((sx+.795,y,h),(sx+.795,y,h+.95),.05,oak,6)
    beam(sx+.79,2.41,.966,sx+.79,-2.44,4.19,.12)

def hung(x,y,z,n,step,s=1,t=.17):
    # Row of plates on a partition running along X, on its s side.
    with place((x,y,0),0 if s>0 else pi):
        box(0,.1,z-t-.03,n*step,.09,.04,honey)
        for k in range(n):
            plate((k-(n-1)/2)*step,.09,z,t,[aqua,terra,ochre,brick,cream][k%5],[terra,cream,deep,ochre,aqua][k%5],False)

# ---- ground floor --------------------------------------------------------
kit.section='Room0'
pavers(-W+.16,W-.16,-1.9,D-.16,['a58563','9a7a59','b0906d','8f7152'])
boards(0,-D+.16,-1.9,'8f6440')
sill(0)
stairs()
# Clay trodden into the paving on the way from the tub to the wheels.
for x,y,t in [(-3.5,2.6,.3),(-1.3,.7,.24),(1.7,3.3,.3),(4.0,3.1,.22),(6.1,3.0,.28),(-4.3,.05,.32),(.4,2.0,.2),(2.6,1.7,.24)]:
    splash(x,y,t,r.choice([damp,'b39a82',damp]))
for x,k in [(2.75,0),(4.9,1),(7.05,2)]:
    wheel(x,4.6,k)
wheel(-2.6,1.25,3)
# Fresh pieces under the lane windows.
for x,w in [(4.95,5.9),(-4.1,3.3)]:
    box(x,6.0,.42,w,.42,.07,honey,.015)
    box(x,6.0,.8,w,.42,.07,honey,.015)
    for k in range(4):
        box(x+(k/3-.5)*(w-.1),6.0,.42,.09,.38,.8,oak)
row(3.1,6.0,.83,1.8,'bowl',.2,[wet,damp],4)
row(5.0,6.0,.83,1.7,'jug',.36,[damp,wet],5,1)
row(6.95,6.0,.83,1.8,'cup',.2,[wet],8)
row(5.0,6.0,.45,5.4,'jar',.26,[damp,dry,dry],17)
row(-4.7,6.0,.83,1.8,'vase',.4,[dry,'e6d9c0'],5)
row(-3.2,6.0,.83,1.2,'bowl',.24,[dry],2)
row(-4.1,6.0,.45,3.0,'jar',.26,[dry],9)
# Clay tub with a paddle.
with place((-4.9,1.35,0)):
    for k in range(16):
        a=(k+.5)*pi/8
        box(.8*cos(a),.8*sin(a),.46,.09,.32,.8,tint(oak,r.uniform(.84,1.2)),0,(0,0,a))
    for z in [.25,.7]:
        for k in range(16):
            a=(k+.5)*pi/8
            box(.852*cos(a),.852*sin(a),z,.03,.345,.07,ink,0,(0,0,a))
    rod((0,0,.1),(0,0,.72),.76,wet,16)
    for k in range(7):
        a=k*2.4
        bead(.12*k*cos(a),.12*k*sin(a),.71,.2,r.choice([wet,damp,'79634f']),.45,7)
    rod((.2,.1,.6),(-.35,-.62,1.55),.035,honey,6)
    box(.22,.12,.72,.2,.05,.3,honey,0,(0,.3,.6))
# Clay chest: lid thrown back, cut blocks under a wet cloth.
with place((-5.15,-.95,0)):
    box(0,0,.42,1.6,1.3,.7,'a5663c',.02)
    for s in [-1,1]:
        box(s*.8,0,.44,.09,1.38,.78,wood,.01)
        box(0,s*.65,.8,1.7,.09,.09,wood)
        box(s*.45,.67,.42,.1,.03,.7,ink)
    box(0,-.72,1.18,1.64,.07,.72,'a5663c',.01,(.12,0,0))
    for i in range(4):
        for k in range(3):
            if (i,k)!=(3,2):
                block(-.57+i*.38,-.4+k*.4,.68,.34,[wet,damp,'936a50'][(i+k)%3])
    box(-.4,.2,1.0,.75,.86,.04,'c9d0b4',.015)
    box(-.4,.68,.82,.75,.05,.36,'c9d0b4',.015)
# Wedging table.
with place((-3.15,-1.4,0)):
    box(0,0,.42,1.9,.78,.6,stone,.03)
    box(0,0,.78,2.05,.88,.13,'d8cfba',.025)
    loft([[(-.45+t*cos(k*pi/5),t*.62*sin(k*pi/5),z) for k in range(10)] for z,t in [(.84,.27),(.94,.31),(1.05,.22),(1.09,.1)]],wet)
    block(.2,.12,.84,.3)
    block(.2,-.22,.84,.26,damp)
    for k in range(5):
        bead(.55+.17*(k%3),-.12+.22*(k//3),.92,.085,damp,.95,7)
    rod((-.1,.36,.87),(.55,.36,.87),.009,ink,4)
    for s in [-.1,.55]:
        rod((s,.29,.87),(s,.43,.87),.025,honey,6)
# Bagged grog and ash by the gate, a tall reject jar with canes.
for x,y,z,t in [(-7.75,5.7,.07,.32),(-7.1,5.75,.07,.3),(-7.45,5.15,.07,.31),(-7.45,5.55,.55,.28)]:
    loft([ring(t*f,z+h,9,x,y,.85) for h,f in [(0,.8),(.12,1),(.4,.92),(.5,.35),(.58,.45)]],r.choice(['cdb48a','bfa274','d8c198']))
    rod((x,y,z+.49),(x,y,z+.53),t*.4,brick,7)
ware(-2.05,5.9,.07,'pithos',.85,terra,cream,12,2)
for k in range(5):
    rod((-2.05,5.9,.6),(-2.05+.25*cos(k*1.3),5.9+.2*sin(k*1.3),1.35),.018,honey,4)
# Glazing table with coloured bowls.
with place((4.9,.75,0)):
    table(0,0,3.2,1.15)
    box(0,0,.93,3.0,.98,.02,'e6d6b4')
    for k in range(6):
        c=[aqua,ochre,brick,leaf,deep,'efe2bd'][k]
        x=-1.25+.36*k
        rod((x,-.28,.94),(x,-.28,1.07),.1,terra,10,.155)
        rod((x,-.28,1.06),(x,-.28,1.075),.135,c,10)
        rod((x+.05,-.26,1.07),(x+.13,-.1,1.27),.012,honey,4)
        if k%2:
            splash_c=c
            mesh([(x+.1+.07*cos(q),-.06+.05*sin(q),.945) for q in range(6)],[(0,1,2,3,4,5)],splash_c,False)
    plate(-1.2,.22,.94,.2,cream,aqua)
    plate(-.7,.24,.94,.2,cream,brick)
    ware(-.2,.22,.94,'jug',.34,bisque,aqua,10,1,.4)
    ware(.25,.25,.94,'vase',.42,aqua,cream,10)
    # Banding whirler with a half-glazed jar.
    rod((1.15,.05,.94),(1.15,.05,1.0),.24,'a9a293',14)
    ware(1.15,.05,1.0,'jar',.42,bisque,None,12)
    loft([ring(.42*f+.008,1.0+h*.42,12,1.15,.05) for h,f in [(.55,.448),(.62,.45),(.84,.3),(1,.35)]],aqua)
    for k in range(3):
        rod((.72+.05*k,.38,.955),(.78+.05*k,.1,.955),.01,[honey,wood,ochre][k],4)
stool(4.2,-.25)
stool(5.8,-.25)
stool(5.0,1.75)
# Glaze jars on the right wall and drying racks along the stores.
rack(7.98,.55,2.6,1.3,2,pi/2,[('jar',.42,glazes,0,cream),('jar',.36,glazes[::-1],0,None),('jug',.4,[aqua,ochre,brick],1,cream)],.44)
for k,x in enumerate([3.65,6.3]):
    rack(x,-1.62,2.45,1.45,3,0,[('jar',.32,[damp,dry],0,None),('bowl',.24,[dry,'e6d9c0'],0,None),('cup',.2,[dry,damp],0,None),
        [('jug',.44,[dry,damp,'e6d9c0'],1,None),('vase',.5,['e6d9c0',dry],0,None)][k]])
# Fuel for the kilns fills the low space under the flight.
for j in range(6):
    for k in range(6-j%2):
        rod((-8.0,-1.75+k*.19+(j%2)*.095,.17+j*.17),(-6.4,-1.75+k*.19+(j%2)*.095,.17+j*.17),.088,tint(r.choice([oak,'9a6743','7c5236']),r.uniform(.85,1.1)),6)
# Partitions of the two stores.
wall_x(-6.1,-1.95,-2.0)
wall_x(-.45,.75,-2.0)
wall_x(2.2,W-.2,-2.0)
wall_y(.15,-D+.2,-2.0)
arm(-.45,-1.95,2.0,0,.5)
arm(2.25,-1.95,2.0,0,.5)
arm(-6.0,-2.05,2.0,.05,-.5)
arm(5.4,-2.05,2.0,0,-.5)
post_lamp(1.55,.35,.45,0)
post_lamp(-3.75,2.45,0,.42)
hung(-3.2,-2.0,1.66,5,.42)
hung(4.6,-2.0,1.55,9,.46,-1,.2)
with place((.15,-4.6,0),-pi/2):
    hung(-.75,0,1.6,3,.46)
    # Packing ropes and a carrying yoke.
    for k in range(3):
        rod((.35+k*.42,.1,1.55),(.35+k*.42,.16,1.55),.17,'cea465',12)
        rod((.35+k*.42,.15,1.55),(.35+k*.42,.17,1.55),.09,wood,10)
    box(.7,.12,1.05,1.5,.07,.1,honey)
# Mosaic of reject tiles inside the gate.
with place((0,4.35,.074)):
    for t0,t1,n,cs in [(.98,1.2,20,[brick,cream]),(.78,.96,16,[aqua,deep])]:
        for k in range(n):
            a,b=2*pi*k/n+.02,2*pi*(k+1)/n-.02
            mesh([(t0*cos(a),t0*sin(a),0),(t1*cos(a),t1*sin(a),0),(t1*cos(b),t1*sin(b),0),(t0*cos(b),t0*sin(b),0)],[(0,1,2,3)],cs[k%2],False)
    mesh(ring(.75,0,16),[tuple(range(16))],'e8cf9f',False)
    for v,s,c in [(.27,1,terra),(-.27,-1,aqua)]:
        for pts in [[(-.3,0),(-.05,-.2),(.25,-.13),(.42,0),(.25,.13),(-.05,.2)],[(-.55,-.17),(-.25,0),(-.55,.17)]]:
            mesh([(s*x,v+s*y,.004) for x,y in pts],[tuple(range(len(pts)))],c,False)
# Tool store: shaping tools on a painted board.
with place((-4.0,-2.08,0),pi):
    box(0,.03,1.28,3.5,.06,1.2,leaf)
    for z in [.7,1.86]:
        box(0,.06,z,3.6,.09,.08,wood)
    for k in range(5):
        x=-1.55+k*.16
        rod((x,.1,1.45),(x,.1,1.72),.018,honey,5)
        arc(x,.1,1.72,.045,.09,ink,.009,5)
    for k in range(4):
        # Wooden ribs.
        poly_xz([(-.62+k*.27,1.42),(-.46+k*.27,1.5),(-.44+k*.27,1.66),(-.62+k*.27,1.74)],.09,.03,[honey,oak,'d9ae72',wood][k])
    for k in range(5):
        rod((-1.5+k*.2,.1,.86),(-1.5+k*.2,.1,1.24),.02,[terra,aqua,ochre,cream,brick][k],5)
        rod((-1.5+k*.2,.1,1.2),(-1.5+k*.2,.1,1.32),.035,'4a3428',5,.008)
    # Callipers and turning hoops.
    for s in [-1,1]:
        line([(.7,.1,1.75),(.7+s*.2,.1,1.5),(.7+s*.05,.1,1.24)],.018,'8d949a',5)
    for k in range(3):
        rod((1.2+k*.02,.08,1.45-k*.02),(1.2+k*.02,.12+k*.03,1.45-k*.02),.3-.07*k,[honey,oak,'d9ae72'][k],14)
    box(-.2,.12,.98,.7,.05,.16,'d9ae72')
box(-3.0,-5.8,.8,2.9,.72,.09,oak,.02)
for s in [-1,1]:
    box(-3.0+s*1.3,-5.8,.4,.12,.62,.72,wood)
box(-3.0,-5.8,.3,2.6,.56,.06,oak)
for k in range(5):
    # Two-part plaster moulds.
    box(-4.0+k*.5,-5.8,.47,.38,.42,.28,tint('eee6d6',r.uniform(.88,1.02)),.02)
    rod((-4.0+k*.5,-5.8,.6),(-4.0+k*.5,-5.8,.615),.11,'a89a84',8)
# Balance and weighed oxides.
with place((-3.7,-5.8,.845)):
    rod((0,0,0),(0,0,.04),.13,brass,10)
    rod((0,0,0),(0,0,.42),.02,brass,6)
    rod((-.28,0,.4),(.28,0,.36),.014,brass,5)
    for s,c in [(-1,aqua),(1,brick)]:
        rod((s*.28,0,.16-.02*s),(s*.28,0,.18-.02*s),.11,brass,10,.13)
        rod((s*.28,0,.18-.02*s),(s*.28,0,.23-.02*s),.08,c,8,.01)
for k in range(5):
    ware(-3.05+k*.27,-5.85,.845,'jar',.24,glazes[k],None,8)
box(-2.0,-5.72,.86,.36,.28,.03,cream)
box(-2.0,-5.72,.88,.24,.02,.01,brick)
# Glaze quern.
with place((-5.5,-5.35,0)):
    rod((0,0,.07),(0,0,.5),.5,stone,14,.46)
    rod((0,0,.5),(0,0,.58),.56,'8a8478',16)
    rod((0,0,.58),(0,0,.76),.4,'b5ad9d',16)
    rod((0,0,.76),(0,0,.77),.1,aqua,8)
    rod((.26,.1,.74),(.26,.1,1.05),.03,honey,6)
    for k in range(5):
        box(.48*cos(k*.35-.4),.48*sin(k*.35-.4),.59,.12,.1,.02,aqua)
for x,y,c in [(-7.75,-5.85,brick),(-6.95,-5.9,ochre),(-7.8,-5.05,aqua),(-7.8,-4.25,cream)]:
    barrel(x,y,.34,.7,oak,c)
    bead(x,y,.8,.2,c,.7,8)
rack(-7.98,-3.1,1.3,1.3,2,-pi/2,[('jar',.4,['eee6d6'],0,None),('bowl',.24,['eee6d6'],0,None),('pithos',.4,[terra,bisque],0,cream)],.4)
bucket(-5.9,-2.6,.07,'9fc0ba')
bucket(-5.45,-2.55,.07,wet)
# Sieves and spare wheel heads.
for k in range(3):
    rod((-.2,-2.7-k*.08,.42),(-.14,-2.7-k*.08,.42),.36-.03*k,[honey,oak,'d9ae72'][k],14)
rack(-.18,-4.2,1.7,1.4,2,pi/2,[('jar',.42,[brick,terra],0,ochre),('cup',.24,glazes,0,None),('jar',.36,glazes,0,cream)],.38)
runner(-1.15,-5.3,.09,.95,1.0,umber)
splash(-3.4,-4.2,.25,'a9824e')
# Store of fired ware.
for k,x in enumerate([4.15,6.75]):
    rack(x,-5.92,2.5,1.05,2,0,[('pithos',.4,fired,0,cream),[('bowl',.27,glazes,0,cream),('jar',.38,glazes,0,cream)][k],
        [('amphora',.5,fired,2,None),('jug',.46,fired,1,ochre)][k]],.5)
crate(3.65,-3.75,.07,1.35,.95,.62,('jug',.5,fired,3,2,1))
crate(5.55,-3.7,.07,1.4,1.0,.62,('pithos',.44,[terra,aqua,bisque],3,2,0),.08)
crate(4.6,-2.6,.07,1.5,.7,.5,('bowl',.26,glazes,3,1,0))
for k in range(3):
    ware(7.75,-2.65-k*.85,.07,'pithos',1.1-.12*(k%2),[terra,'ad5232',bisque][k],[cream,ochre,brick][k],12,2,pi/2)
straw_bed(2.6,-2.75,.075,1.3,.7,60)
straw_bed(4.6,-4.9,.075,4,.6,24)
loft([ring(t,h,10,2.75,-2.6,.8) for h,t in [(.07,.42),(.2,.36),(.34,.18),(.4,.05)]],'cfa650')
# Tally desk.
table(.85,-5.55,.95,.75)
box(.8,-5.5,.94,.5,.36,.04,umber)
box(.8,-5.5,.965,.46,.33,.02,cream)
for k in range(4):
    box(.8,-5.6+k*.07,.978,.34,.012,.005,ink)
ware(1.18,-5.7,.92,'cup',.14,deep,None,7)

# ---- first floor ---------------------------------------------------------
def chair(x,y,a,c,seat):
    # Back on the local -Y side, a painted plate in the backrest.
    with place((x,y,0),a):
        for s in [-1,1]:
            box(s*.2,.19,.25,.055,.055,.44,c)
            box(s*.2,-.2,.55,.055,.055,.98,c)
        rod((0,0,.45),(0,0,.52),.29,c,10)
        rod((0,0,.52),(0,0,.55),.24,seat,10)
        box(0,-.2,.68,.38,.03,.06,c)
        rod((0,-.225,.9),(0,-.175,.9),.2,c,12)
        rod((0,-.18,.9),(0,-.165,.9),.13,seat,10)

def bed(x,y,w,l,c,a,pat,frame='9a5b38'):
    # Head at local -Y. Rounded tiled headboard.
    with place((x,y,0),a):
        box(0,0,.3,w,l,.24,frame,.02)
        for s in [-1,1]:
            for t in [-1,1]:
                box(s*(w/2-.05),t*(l/2-.05),.33,.11,.11,.56,frame)
        pts=[(w/2*cos(pi*k/10),.72+.42*sin(pi*k/10)) for k in range(11)]
        poly_xz([(-w/2,.3),(w/2,.3)]+pts,-l/2+.05,.07,frame)
        n=5 if w<1.2 else 7
        for k in range(n):
            b=pi*(k+.5)/n
            box(.74*w/2*cos(b),-l/2+.1,.74+.28*sin(b),.14,.03,.14,[cream,pat][k%2],0,(0,pi/4,0))
        box(0,0,.47,w-.1,l-.14,.16,cream,.04)
        box(0,l*.13,.55,w-.03,l*.69,.13,c,.05)
        box(0,-l*.2,.6,w-.05,.2,.07,cream,.03)
        for k in range(3):
            box(0,l*(-.04+k*.16),.625,w-.12,.1,.012,pat)
            for i in range(int(w/.2)):
                box((i+.5)*.2-w/2+.04,l*(-.04+k*.16)+.1,.623,.07,.07,.01,cream,0,(0,0,pi/4))
        for s in ([-1,1] if w>1.2 else [0]):
            box(s*w*.24,-l/2+.3,.64,.54,.34,.15,'f7ebcd',.06)

def tiled_stove(x,y,a,c,h=1.9,w=1.35):
    # Painted tiles, arched firebox and a bench for sitting.
    with place((x,y,0),a):
        box(0,0,.16,w+.12,.95,.2,brick,.03)
        box(0,-.03,.8,w,.8,1.15,umber)
        n=round(w/.3)
        for i in range(n):
            for k in range(4):
                u=(i-(n-1)/2)*w/n
                if abs(u)<.28 and k<2:
                    continue
                tile_pic(u,.385,.38+k*.285,.285,k*2+i if c==aqua else k+i*3)
        for s in [-1,1]:
            for k in range(4):
                for i in range(2):
                    box(s*w/2,-.22+i*.38,.38+k*.285,.04,.36,.265,c if (i+k)%2 else cream)
        box(0,-.03,1.42,w+.1,.9,.1,terra,.02)
        box(0,-.14,1.42+(h-1.4)/2,w*.7,.5,h-1.4,c,.03)
        box(0,-.14,h,w*.78,.58,.08,terra,.02)
        box(0,.36,.5,.52,.05,.5,ink)
        for k in range(7):
            b=pi*(k+.5)/7
            box(.32*cos(b),.4,.62+.26*sin(b),.12,.06,.12,[terra,cream][k%2],0,(0,-b,0))
        glow(lambda:[rod((q*.11,.385,.3),(q*.12,.385,.52-.07*abs(q)),.075,['ff9a34','ffd05a'][q%2],5,.01) for q in (-1,0,1)])
        ware(w*.35,.18,1.47,'jug',.3,ochre,cream,9,1)
        ware(-w*.35,.18,1.47,'jar',.24,terra,None,9)

def wardrobe(x,y,a,c,w=1.25,h=1.95):
    with place((x,y,0),a):
        box(0,0,h/2+.05,w,.6,h-.1,c,.02)
        box(0,0,.12,w+.08,.66,.13,wood,.02)
        poly_xz([(-w/2-.06,h),(w/2+.06,h),(w/2,h+.12),(.2,h+.26),(-.2,h+.26),(-w/2,h+.12)],0,.66,terra)
        for s in [-1,1]:
            box(s*w/4,.31,h*.52,w*.44,.03,h*.76,cream)
            ware_flat=[(-.1,-.2),(.1,-.2),(.17,.0),(.06,.14),(.1,.24),(-.1,.24),(-.06,.14),(-.17,.0)]
            for z,q in [(h*.34,terra),(h*.7,aqua)]:
                poly_xz([(s*w/4+u,z+v) for u,v in ware_flat],.335,.03,q)
            bead(s*.05,.35,h*.5,.03,brass)

def chest(x,y,w,a,c):
    with place((x,y,0),a):
        box(0,0,.34,w,.6,.5,c,.02)
        box(0,0,.63,w+.06,.66,.09,oak,.02)
        for s in [-1,1]:
            box(s*w*.32,0,.64,.09,.69,.1,ochre)
        bird(-w*.12,.32,.34,1.3,cream)
        fish(w*.14,.32,.34,1.2,ochre)

def counter(x,y,w,a,c):
    with place((x,y,0),a):
        box(0,0,.44,w,.6,.76,c,.02)
        box(0,.02,.86,w+.08,.7,.1,'d8cfba',.02)
        n=round(w/.5)
        for k in range(n):
            box((k-(n-1)/2)*w/n,.31,.48,w/n-.07,.03,.56,cream)
            bead((k-(n-1)/2)*w/n+.14,.34,.5,.025,brass)

def flat_ware(x,y,z,n,step,cs=None):
    for k in range(n):
        c=(cs or glazes)[k%7]
        ware(x+(k-(n-1)/2)*step,y,z,['jar','cup','jug'][k%3],[.24,.16,.3][k%3],c,None,8,k%3//2)

def plant(x,y,t,c,z=.07):
    ware(x,y,z,'pithos',t*1.5,c,cream,10)
    bouquet(x,y,z+t*1.42,t*.9,20)

kit.section='Room1'
with place((0,0,3.2)):
    boards(1,-D+.16,D-.16,'a8754a')
    # Hearth floors of reject tiles.
    pavers(-2.5,3.0,.4,2.1,['c9794f','dcb482','bd6a45'],.42,.42)
    sill(1)
    sx=-W+1.33
    box(sx+.86,0,.94,.13,4.8,.11,honey,.02)
    for k in range(13):
        rod((sx+.86,-2.3+k*.383,.07),(sx+.86,-2.3+k*.383,.92),.045,oak,6)
    wall_y(-4.5,-D+.2,-4.0)
    wall_y(-4.5,-2.75,2.45)
    wall_y(-4.5,3.75,D-.2)
    wall_x(-4.4,W-.2,.3)
    wall_y(3.1,.4,2.3)
    wall_y(3.1,3.65,D-.2)
    wall_y(1.2,-D+.2,-4.15)
    wall_y(1.2,-2.8,.2)
    arm(-4.5,2.4,2.0,-.45,.05)
    arm(-4.5,-2.8,2.0,-.45,.05)
    arm(-4.45,3.8,2.0,.45,0)
    arm(3.1,3.7,2.0,.45,.0)
    arm(1.2,-2.85,2.0,-.45,0)
    arm(1.2,-4.1,2.0,.45,0)
    # Hall.
    runner(-5.35,0,.09,1.05,8.0,terra)
    box(-6.4,5.85,.42,2.6,.5,.09,oak,.02)
    for s in [-1,1]:
        box(-6.4+s*1.1,5.85,.22,.12,.42,.34,wood)
    for k in range(3):
        box(-7.2+k*.8,5.85,.5,.55,.42,.08,[aqua,ochre,brick][k],.03)
    for k in range(3):
        for s in [-1,1]:
            box(-7.0+k*.7+s*.09,5.75,.12,.12,.3,.12,[umber,'5b3426',deep][k],.03)
    plant(-7.9,4.95,.34,aqua)
    rack(-7.0,-5.92,2.2,1.2,2,0,[('jar',.36,fired,0,cream),('bowl',.26,glazes,0,None),('jug',.42,glazes,1,cream)],.44)
    plant(-5.05,-5.85,.32,terra)
    with place((-4.5,0,0),pi/2):
        hung(-.15,0,1.45,8,.52,1,.2)
        hung(-.9,0,1.5,4,.5,-1,.18)

    # Front flat: the master, the wife and two children.
    tiled_stove(1.75,.9,0,aqua,1.95,1.5)
    counter(-1.4,.75,2.7,0,leaf)
    rod((-2.2,.72,.86),(-2.2,.72,.95),.2,terra,12,.27)
    rod((-2.2,.72,.94),(-2.2,.72,.955),.23,'8fb3ae',12)
    flat_ware(-1.0,.65,.91,6,.26)
    for k in range(3):
        bead(-1.6+.16*k,.85,.97,.07,[brick,ochre,leaf][k])
    hung(-1.4,.3,1.6,6,.44,1,.18)
    rack(-4.12,1.55,1.4,1.45,3,-pi/2,[('jar',.36,fired,0,cream),('bowl',.22,glazes,0,cream),('cup',.18,glazes[::-1],0,None),('jug',.38,[aqua,brick,ochre],1,cream)],.4)
    with place((-1.0,4.85,0)):
        rod((0,0,.07),(0,0,.76),.1,oak,8)
        box(0,0,.12,.95,.12,.12,oak)
        box(0,0,.12,.12,.95,.12,oak)
        rod((0,0,.76),(0,0,.86),.86,honey,20)
        # Tiled top with a dinner for four.
        rod((0,0,.86),(0,0,.875),.76,aqua,20)
        rod((0,0,.875),(0,0,.885),.62,cream,20)
        for k in range(12):
            a=k*pi/6
            box(.69*cos(a),.69*sin(a),.88,.1,.1,.012,ochre,0,(0,0,a+pi/4))
        for k in range(4):
            a=k*pi/2+.4
            plate(.44*cos(a),.44*sin(a),.885,.14,terra,ochre)
        ware(0,0,.885,'jar',.26,brick,cream,10,2)
        ware(.02,.24,.885,'jug',.24,aqua,None,8,1)
        rod((-.2,-.05,.89),(-.2,-.05,.95),.11,'c98a45',8,.07)
    for k in range(4):
        a=k*pi/2+.4
        chair(-1.0+1.14*cos(a),4.85+1.05*sin(a),a+pi/2,[honey,oak,honey,'9a5b38'][k],[terra,aqua,ochre,brick][k])
    runner(.6,2.95,.09,2.6,.95,deep)
    plant(2.55,5.75,.4,ochre)
    chest(-3.75,5.75,1.1,pi,brick)
    box(-3.75,5.75,.72,.6,.4,.08,cream,.02)
    # Bedroom: parents by the wall, children by the lane windows.
    bed(7.05,1.6,1.65,2.15,brick,pi/2,ochre)
    wardrobe(4.0,.72,0,aqua)
    chest(5.35,.72,.95,0,terra)
    box(7.95,2.85,.32,.5,.5,.5,oak,.02)
    ware(7.95,2.85,.57,'cup',.18,cream,None,8)
    bed(7.6,4.95,.98,1.95,aqua,pi,cream)
    bed(3.85,5.05,.98,1.9,ochre,pi,brick)
    runner(5.7,4.75,.09,1.6,1.9,leaf)
    # Clay whistles and a horse on wheels.
    with place((5.55,4.6,0),.5):
        box(0,0,.27,.5,.2,.2,terra,.05)
        box(.26,0,.47,.14,.15,.36,terra,.04)
        box(.35,0,.62,.24,.13,.13,terra,.04)
        box(.16,0,.55,.05,.06,.34,cream)
        for s in [-1,1]:
            for t in [-1,1]:
                rod((s*.18,t*.12,.17),(s*.18,t*.16,.17),.08,ochre,8)
                box(s*.18,t*.07,.2,.07,.06,.16,terra)
    for k,c in enumerate([aqua,cream,brick]):
        with place((6.2+.18*k,5.35-.15*k,0),k):
            bead(0,0,.17,.09,c,.9)
            bead(.09,0,.27,.055,c)
            box(-.12,0,.19,.12,.07,.03,ochre)
    box(5.75,5.9,.42,1.7,.42,.7,sand,.02)
    box(5.75,5.9,.8,1.8,.48,.07,honey,.02)
    row(5.75,5.9,.83,1.5,'jar',.2,glazes,6,0,0,False)

    # Rear flat: an old tile painter with two apprentices.
    box(-1.55,-.62,.86,2.7,1.25,.09,honey,.02)
    for s in [-1,1]:
        box(-1.55+s*1.15,-.62,.44,.1,1.1,.74,oak)
    # A tile panel laid out on the table: two fish and birds round a tree.
    for i in range(6):
        for k in range(4):
            box(-2.35+i*.235,-1.0+k*.235,.92,.222,.222,.03,cream if (i,k) not in ((5,0),(5,1)) else bisque)
    with place((-1.76,-.65,.945)):
        def lay(pts,c,z=0):
            mesh([(u,v,z+.004) for u,v in pts],[tuple(range(len(pts)))],c,False)
        lay([(-.03,-.4),(.03,-.4),(.02,.1),(-.02,.1)],umber)
        for k in range(9):
            a=k*pi/8
            lay([(.24*cos(a)+.075*cos(q*pi/3),.12+.24*sin(a)+.075*sin(q*pi/3)) for q in range(6)],[leaf,aqua][k%2],.001)
        for s in [-1,1]:
            lay([(s*(.16+u),-.22+v) for u,v in [(0,0),(.12,-.08),(.28,-.03),(.38,-.1),(.38,.08),(.28,.03),(.12,.08)]],deep)
            lay([(s*(.4+u),.18+v) for u,v in [(0,0),(.1,-.07),(.2,.0),(.12,.1)]],brick)
        for k in range(5):
            lay([(-.5+k*.25+.05*cos(q*pi/2),-.38+.05*sin(q*pi/2)) for q in range(4)],ochre,.001)
    for k in range(5):
        x,y=-.72+.24*(k%2),-1.02+.2*k
        rod((x,y,.905),(x,y,.96),.06,terra,8,.085)
        rod((x,y,.955),(x,y,.965),.07,[deep,brick,ochre,leaf,aqua][k],8)
    ware(-.35,-.2,.905,'cup',.2,bisque,None,8)
    for k in range(4):
        rod((-.35,-.2,1.0),(-.35+.08*cos(k*1.6),-.2+.08*sin(k*1.6),1.3),.012,[honey,terra,aqua,wood][k],4)
    stool(-2.3,-1.75)
    stool(-1.0,-1.8)
    hung(5.6,.3,1.6,8,.5,-1,.2)
    with place((1.2,-1.35,0),-pi/2):
        # Woven hanging in the apprentices' room.
        box(0,.1,1.72,2.0,.06,.07,wood)
        for k in range(9):
            box((k-4)*.205,.1,1.2,.2,.04,1.0-.1*abs((k%2)),[deep,aqua,ochre,terra,cream][abs(k-4)])
    with place((1.2,-5.15,0),-pi/2):
        hung(0,0,1.5,3,.46,1,.18)
    with place((3.1,4.95,0),pi/2):
        hung(0,0,1.5,4,.5,1,.18)
    # Finished panels on the partition above the table.
    for x in [-2.6,-1.55,-.5]:
        with place((x,.3,0),pi):
            box(0,.09,1.5,.86,.05,.66,umber)
            for i in range(3):
                for k in range(2):
                    tile_pic((i-1)*.26,.12,1.37+k*.26,.26,(i+k*2+int(x*2))%4)
    tiled_stove(.35,-.4,pi,ochre,1.85,1.1)
    counter(-3.45,-5.85,1.8,0,terra)
    flat_ware(-3.45,-5.9,.91,5,.3)
    table(-1.0,-5.2,1.5,.95)
    plate(-1.35,-5.1,.92,.15,aqua,ochre)
    plate(-.65,-5.1,.92,.15,ochre,brick)
    plate(-1.0,-5.42,.92,.15,cream,aqua)
    ware(-1.0,-5.05,.92,'jug',.32,terra,cream,9,1)
    chair(-1.95,-5.2,-pi/2,oak,ochre)
    chair(-.02,-5.2,pi/2,honey,aqua)
    chair(-1.0,-5.98,0,honey,terra)
    runner(-1.6,-3.35,.09,2.7,1.05,brick)
    rack(-4.12,-.95,1.6,1.3,2,-pi/2,[('jar',.42,glazes,0,cream),('bowl',.24,fired,0,cream),('vase',.42,glazes[::-1],0,cream)],.4)
    for x,c,q in [(2.4,leaf,cream),(4.9,terra,aqua),(7.4,ochre,brick)]:
        bed(x,-5.08,1.0,2.05,c,0,q)
    for x in [3.65,6.15]:
        box(x,-5.85,.34,.55,.5,.54,oak,.02)
        box(x,-5.58,.4,.42,.03,.26,cream)
    ware(3.65,-5.85,.61,'jug',.28,aqua,cream,8,1)
    plant(6.15,-5.85,.17,terra,.61)
    wardrobe(2.35,-.15,pi,terra)
    chest(4.0,-.12,1.15,pi,deep)
    chest(5.5,-.12,1.15,pi,leaf)
    runner(4.9,-2.35,.09,3.2,1.5,aqua)
    # Washstand with a glazed basin.
    with place((7.4,-.15,0),pi):
        box(0,0,.78,1.2,.6,.09,'d8cfba',.02)
        for s in [-1,1]:
            box(s*.5,0,.42,.1,.52,.7,oak)
        rod((0,.02,.83),(0,.02,.95),.2,aqua,14,.29)
        rod((0,.02,.94),(0,.02,.955),.24,'a9ccd0',14)
        ware(.42,0,.83,'jug',.36,cream,aqua,9,1)
        ware(0,-.02,.1,'pithos',.52,terra,None,10)
        box(-.42,.05,.88,.26,.34,.1,cream,.02)

# ==== yard ================================================================
def flames(n,w,h):
    for k in range(n):
        u=((k+.5)/n-.5)*w
        g=h*r.uniform(.6,1)*(1.15-abs(u)/w)
        rod((u,r.uniform(-.08,.08),0),(u*.7,0,g),w/n*.75,['ff7a22','ffb03c','ffdf78'][k%3],6,.012)

def mouth(R,w,h,fire=True,ware_in=False):
    # Fire mouth on the +Y side of a kiln with radius R.
    box(0,R-.18,h*.5+.02,w+.62,.72,h+.3,brick,.03)
    a=w/2
    inner=[(a*cos(pi*k/8),h-a+a*sin(pi*k/8)) for k in range(9)]
    poly_xz([(-a,.12),(a,.12)]+inner,R+.19,.03,'2a1a18')
    for k in range(9):
        b=pi*(k+.5)/9
        box((a+.12)*cos(b),R+.2,h-a+(a+.12)*sin(b),.24,.16,.2,[terra,'d9a878'][k%2],0,(0,-b,0))
    for s in [-1,1]:
        for k in range(3):
            box(s*(a+.13),R+.2,.2+k*(h-a)/3,.24,.16,(h-a)/3-.02,[terra,'d9a878'][k%2])
    box(0,R+.42,.1,w+.7,.6,.12,stone,.02)
    if fire:
        with place((0,R+.25,.14)):
            glow(lambda:flames(7,w*.86,h*.8))
        for k in range(3):
            rod((-.2+.2*k,R+.2,.2),(-.28+.25*k,R+.75,.24),.06,wood,6)

def dome(x,y,R,H,a=0,fire=True):
    with place((x,y,0),a):
        n=18
        for k in range(18):
            b=2*pi*k/18
            box((R+.08)*cos(b),(R+.08)*sin(b),.2,.34,.6*R/1.7,.36,tint(r.choice([stone,'b89f80','948674']),r.uniform(.85,1.1)),0,(0,0,b))
        for k in range(10):
            a0,a1=k*pi/2/10.8,(k+1)*pi/2/10.8
            j=1+.012*(k%2)
            loft([ring(R*j*cos(a0),.3+H*sin(a0),n),ring(R*j*cos(a1),.3+H*sin(a1),n)],[terra,'b2603f','c97a52','a9573a'][k%4])
        for k in range(26):
            # Bricks showing through the worn clay coat.
            b,e=r.random()*2*pi,r.uniform(.1,.95)
            box(R*1.0*cos(e)*cos(b),R*1.0*cos(e)*sin(b),.3+H*sin(e),.1,.32,.13,tint(r.choice([brick,'d39a6a','8a4030']),r.uniform(.8,1.1)),0,(0,-e,b))
        rod((0,0,H+.18),(0,0,H+.85),.36,brick,12,.3)
        rod((0,0,H+.78),(0,0,H+.92),.38,ochre,12)
        rod((0,0,H+.92),(0,0,H+.93),.26,ink,10)
        mouth(R*.93,.85,1.25,fire)
        if not fire:
            # The cooled kiln is being unpacked.
            for k in range(3):
                ware(-.24+k*.24,R*.93+.33,.17,'jar',.34,fired[k],None,8)
        for s in [-1,1]:
            box(s*R*.72,R*.72,.55,.22,.22,.14,ink)

def bottle(x,y,R,H):
    with place((x,y,0)):
        n=20
        prof=[(0,R),(.1,R*1.0),(.22,R*.97),(.34,R*.87),(.46,R*.7),(.58,R*.5),(.7,R*.37),(.85,R*.31),(1,R*.28)]
        def at(v):
            for (a,p),(b,q) in zip(prof,prof[1:]):
                if v<=b:
                    return p+(q-p)*(v-a)/(b-a)
            return prof[-1][1]
        m=26
        for k in range(m):
            v0,v1=k/m,(k+1)/m
            c=['d6a765','c78f50'][k%2] if k in (7,8,16,17,22) else ['ad5a3c','b8653f','a25036','c06e46'][k%4]
            loft([ring(at(v0)*(1+.01*(k%2)),.1+H*v0,n),ring(at(v1)*(1+.01*(k%2)),.1+H*v1,n)],c)
        for k in range(52):
            v,b=r.uniform(.04,.96),r.random()*2*pi
            rad=at(v)
            box(rad*cos(b),rad*sin(b),.1+H*v,.09,.3,.12,tint(r.choice([brick,'d39a6a','7f3d2e']),r.uniform(.8,1.1)),0,(0,0,b))
        for v in [.05,.25,.66]:
            loft([ring(at(v)*1.035+.015,.1+H*v+u,n) for u in (0,.1)],ink)
        loft([ring(R*.36,.1+H*.985+u,n) for u in (0,.18)],ochre)
        mesh(ring(R*.25,.12+H*.985+.17,n),[tuple(range(n))],ink,False)
        mouth(R,1.15,1.75)
        with place((0,0,0),pi):
            mouth(R,1.0,1.5)
        # Spy hole with the glow of the firing.
        for s in [.95,-.95,pi-.95,pi+.95]:
            with place((0,0,0),s):
                rod((0,R*.95,1.55),(0,R+.06,1.55),.2,terra,10)
                glow(lambda:rod((0,R*.95,1.55),(0,R+.075,1.55),.12,'ffab3c',8))

kit.section='Yard'
for j in range(5):
    for i in range(22):
        x=(i-10.5)*.84+(j%2)*.4-.2
        slab(x,D+.24+j*.42,.045,.83,.41,.1,tint(r.choice([stone,stone,'b79d80']),r.uniform(.74,1.1)))
for j in range(20):
    for i in range(23):
        x,y=(i-11)*.82+(j%2)*.36-.18,-D-.3-j*.47
        c=r.choice([stone,'a8967c','b79d80','c08a66' if r.random()<.3 else stone])
        slab(x,y,.04,.81,.46,.1,tint(c,r.uniform(.74,1.08)))
# Lane side: goods waiting for the crockery shop.
for s in [-1,1]:
    ware(s*7.9,D+.75,.09,'pithos',1.25,terra if s<0 else 'ad5232',cream,14,2)
    bouquet(s*7.9,D+.75,1.32,.55,20)
with place((5.1,D+.92,0)):
    # Handcart with straw and jugs, its shafts along the lane.
    box(0,0,.62,2.0,.72,.09,oak,.02)
    for s in [-1,1]:
        box(0,s*.36,.8,2.0,.06,.28,honey)
        box(s*1.0,0,.8,.06,.76,.28,honey)
        for k in range(12):
            a,b=k*pi/6,(k+1)*pi/6
            rod((.35+.44*cos(a),s*.47,.53+.44*sin(a)),(.35+.44*cos(b),s*.47,.53+.44*sin(b)),.04,wood,5)
            if k%2==0:
                rod((.35,s*.47,.53),(.35+.42*cos(a),s*.47,.53+.42*sin(a)),.024,honey,4)
        rod((-1.0,s*.28,.62),(-1.95,s*.28,.72),.035,honey,6)
        box(-.85,s*.28,.34,.08,.08,.5,oak)
    rod((-1.85,-.32,.71),(-1.85,.32,.71),.035,wood,6)
    straw_bed(0,0,.76,1.9,.66,44)
    box(0,0,.7,1.9,.64,.1,'c39a45')
    for i in range(5):
        for k in range(2):
            ware(-.76+i*.38,-.16+k*.32,.72,['jug','jar'][k],[.52,.4][k],[terra,aqua,bisque,ochre,brick][(i+k*2)%5],cream,8,1-k,-pi/2)
with place((-5.3,D+.75,0)):
    box(0,0,.46,2.7,.46,.08,honey,.02)
    for s in [-1,1]:
        box(s*1.1,0,.25,.1,.4,.38,oak)
    for k in range(6):
        ware(-1.1+k*.44,0,.5,['jug','bowl','vase'][k%3],[.42,.22,.48][k%3],[bisque,aqua,terra,ochre,brick,bisque][k],cream,9,int(k%3==0),-.8)
# Kilns.
bottle(2.6,-12.4,2.15,7.4)
dome(-3.2,-12.3,1.65,2.0,pi+.22)
dome(7.3,-12.4,1.6,1.95,pi-.2,False)
for x,y in [(2.6,-9.3),(-2.8,-14.6)]:
    for k in range(16):
        a=r.random()*6.28
        t=r.uniform(.1,.7)
        box(x+t*cos(a),y+t*.6*sin(a),.1,.12,.09,.03,r.choice([ink,'5b4a44','8a4030']),0,(0,0,a))
# Drying shed with two tiers of boards.
with place((-7.6,-10.6,0)):
    for s in [-1,1]:
        for y in [-2.5,0,2.5]:
            h=2.5 if s>0 else 3.1
            box(s*1.35,y,h/2+.05,.17,.17,h,oak,.015)
            beam(s*1.35,y,h-.65,s*1.35,y+(.55 if y<2 else -.55),h-.05,.09)
        box(s*1.35,0,(2.5 if s>0 else 3.1)+.05,.18,5.5,.16,wood)
    for i in range(14):
        # Shingles shelter the outer boards, bare rafters let the sun in.
        y=-2.75+(i+.5)*5.5/14
        for k in range(2):
            u=-1.6+(k+.5)*.68
            box(u,y,3.28-.222*(u+1.6)+r.uniform(-.01,.02),.75,.385,.06,tint(r.choice([sandy[0],sandy[1],reds[0]] if (i+k)%5==0 else sandy),r.uniform(.8,1.05)),0,(0,.219,0))
    for k in range(6):
        beam(-1.65,-2.6+k*1.04,3.2,1.65,-2.6+k*1.04,2.46,.09,honey)
    for s in [-1,1]:
        for z in ([.5,1.15,1.8] if s<0 else [.5,1.15]):
            for t in [-.24,.24]:
                rod((s*.95+t,-2.6,z),(s*.95+t,2.6,z),.04,honey,4)
            for y in [-2.5,0,2.5]:
                box(s*.95,y,z-.07,.8,.08,.08,oak)
            for q in range(4):
                i=(q+int(z*3)+(s>0))%4
                kind,t,hd,n=[('bowl',.24,0,3),('jug',.4,1,4),('jar',.34,0,4),('vase',.44,0,4)][i]
                row(s*.95,-1.9+q*1.27,z+.04,1.16,kind,t,[[wet,damp],[dry,damp],[dry,'e6d9c0']][(q+int(z*2))%3],n,hd,pi/2)
# Clay pit with a timber edge.
with place((7.15,-9.0,0)):
    n=12
    for k in range(n):
        a,b=2*pi*k/n,2*pi*(k+1)/n
        beam(1.42*cos(a),1.15*sin(a),.17,1.42*cos(b),1.15*sin(b),.17,.22,oak)
        rod((1.44*cos(a),1.17*sin(a),.05),(1.44*cos(a),1.17*sin(a),.42),.09,wood,6)
    mesh([(1.36*cos(2*pi*k/14),1.1*sin(2*pi*k/14),.1) for k in range(14)],[tuple(range(14))],'6d5546',False)
    mesh([(.25+.7*cos(2*pi*k/11),-.15+.5*sin(2*pi*k/11),.112) for k in range(11)],[tuple(range(11))],'8d9a8c',False)
    for k in range(9):
        a=2.0+k*.32
        bead(.95*cos(a),.72*sin(a),.13,.24,r.choice([wet,'7a6150',damp]),.6,7)
    rod((-.5,.3,.12),(-.95,.75,1.35),.032,honey,6)
    box(-.47,.27,.24,.24,.05,.3,'8d949a',0,(.3,0,.7))
    bucket(1.05,1.35,.09,wet,.21)
# Barrow of clay.
with place((4.7,-8.45,0),2.7):
    loft([[(-.42,-.28,.42),(.42,-.24,.42),(.42,.24,.42),(-.42,.28,.42)],[(-.62,-.42,.82),(.62,-.36,.82),(.62,.36,.82),(-.62,.42,.82)]],'a5663c')
    for k in range(5):
        block(-.36+.36*(k%3),-.13+.27*(k//3),.7,.33)
    for s in [-1,1]:
        beam(.75,s*.12,.33,-1.25,s*.36,.62,.07)
        box(-.42,s*.3,.25,.07,.07,.4,oak)
    rod((.88,-.05,.3),(.88,.05,.3),.27,wood,14)
    rod((.88,-.06,.3),(.88,.06,.3),.08,brass,8)
# Split firewood against the back fence.
def wood_stack(x,y,length,rows):
    n=round(length/.2)
    for j in range(rows):
        for k in range(n-j%2):
            u=x+(k-(n-1)/2+.5*(j%2))*.2
            c=tint(r.choice([oak,'9a6743','7c5236']),r.uniform(.8,1.1))
            rod((u,y-.42,.19+j*.18),(u,y+.42,.19+j*.18),.094,c,5)
            rod((u,y+.42,.19+j*.18),(u,y+.43,.19+j*.18),.075,'dcb479',5)
    for s in [-1,1]:
        box(x+s*(length/2+.1),y,.62,.1,.5,1.15,wood)
wood_stack(-6.9,-15.1,3.6,5)
wood_stack(4.9,-15.35,1.6,3)
# Chopping block.
rod((-5.4,-9.0,.07),(-5.4,-9.0,.5),.33,oak,10)
rod((-5.4,-9.0,.5),(-5.4,-9.0,.51),.28,'dcb479',10)
rod((-5.32,-9.0,.52),(-4.95,-8.75,1.0),.028,honey,6)
box(-5.33,-9.0,.6,.24,.05,.15,'8d949a',0,(0,.5,.5))
# Shard heap.
loft([ring(t,h,10,8.35,-15.1,.8) for h,t in [(.06,.85),(.22,.68),(.4,.35),(.48,.08)]],'9c6a50')
for k in range(44):
    a,t=r.random()*6.28,.95*sqrt(r.random())
    box(8.35+t*cos(a)*.9,-15.1+t*.72*sin(a),.12+.42*(1-min(1,t)),r.uniform(.12,.28),r.uniform(.1,.2),.035,tint(r.choice(fired+glazes[:5]),r.uniform(.85,1.1)),0,(r.uniform(-.6,.6),r.uniform(-.6,.6),a))
# Fired jars cooling by the unpacked kiln, water butts by the house.
for k in range(5):
    ware(5.05+.42*(k%2),-9.9-k*.42,.09,['pithos','amphora','jug'][k%3],[.8,.9,.7][k%3],fired[k%4],cream if k%2 else None,10,[0,2,1][k%3])
for x in [-6.6,-5.85]:
    barrel(x,-7.05,.36,.95,oak,'8fb3ae')
for x in [2.2,3.05]:
    ware(x,-7.0,.09,'pithos',1.0,terra if x<3 else ochre,cream,12,2)
bouquet(2.2,-7.0,1.1,.42,22)
# Low fence with jars drying on the pales; two gaps lead out.
for x0,x1 in [(-9.2,-1.2),(.9,9.2)]:
    n=round((x1-x0)/.95)
    for k in range(n+1):
        x=x0+k*(x1-x0)/n
        box(x,-15.9,.6,.13,.13,1.15,oak)
        if k%2==0:
            ware(x,-15.9,1.12,['jug','jar','vase'][k//2%3],.42,[terra,aqua,bisque,ochre][k//2%4],None,8,int(k//2%3==0))
    for z in [.45,.9]:
        box((x0+x1)/2,-15.9,z,x1-x0,.07,.13,honey)
# Yard lamp on a post by the way to the kilns.
box(-.75,-9.6,1.4,.16,.16,2.7,wood,.015)
beam(-.75,-9.6,2.65,-.75,-9.1,2.65,.08)
lantern(-.75,-9.1,2.08)
kit.export('pottery.blend','pottery.glb')
