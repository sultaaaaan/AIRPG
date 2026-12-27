"""Armoury 0014: armourers and bladesmiths. Metres, local +Y towards the narrow lane, training yard on +X."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import building_parts as kit
from building_parts import *

kit.begin(14)
W, D = 8.4, 6.45
RISE = D*.6
TOP = 6.4+RISE
ROOF_D = D+.6
EAVE = 6.4-RISE*.6/D
GAP = 2.6
kit.blue, kit.sea = '6f2233', '8a3144'
kit.lime = 'e6c48f'
wines = ['5a1c2c','6b2334','74283a','4c1826','822f40','661f33']
steels = ['8796a3','9aa8b2','74838f','a9b5bc']
steel, pale, iron = '7b8b98', 'a9b7c0', '383a44'
navy, scarlet, gules, azure, vert, sable = '27466b', 'c23a2c', 'a32a33', '2f6496', '4d7444', '2f2a35'
sand, ashlar = 'c4a173', ['cdb08a','bd9d78','d6bd97','b3946f']
leather, coal = '7a4128', '26242b'
fire = ['f0500c','ff8a1c','d92f08','ffb52e','f56a10']

@contextmanager
def glow():
    saved=kit.section
    kit.section=saved+'Glow'
    yield
    kit.section=saved

# ------------------------------------------------------------ heraldry, arms
HEATER=[(-.8,1),(-.84,.1),(-.68,-.42),(-.38,-.85),(0,-1.18),(.38,-.85),(.68,-.42),(.84,.1),(.8,1)]

def clip(poly,a,b,c):
    # Keeps the part where a*x + b*z >= c.
    out=[]
    for p,q in zip(poly,poly[1:]+poly[:1]):
        u,v=a*p[0]+b*p[1]-c,a*q[0]+b*q[1]-c
        if u>=0:
            out.append(p)
        if u*v<0:
            t=u/(u-v)
            out.append((p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t))
    return out

ARMS=[(gules,'d9a441','chevron','star'),(azure,'eddcae','quarter','cross'),('d9a441',sable,'bend','tower'),(vert,'eddcae','pale','sword'),
      ('eddcae',gules,'cross',None),(sable,'d9a441','chevron','moon'),(azure,'d9a441','bend','star'),(gules,'eddcae','quarter','sword'),
      ('eddcae',azure,'pale','tower'),('d9a441',gules,'fess','moon'),(vert,'d9a441','cross',None),('6b4672','eddcae','fess','star')]

def shield(x,y,z,k,i,trim=None):
    a,b,kind,charge=ARMS[i%len(ARMS)]
    def lay(poly,d,t,c,f=1):
        if len(poly)>2:
            poly_xz([(x+u*k*f,z+v*k*f) for u,v in poly],y+d*k,t*k,c)
    lay(HEATER,.05,.14,trim or (pale if i%2 else gold),1.13)
    lay(HEATER,.12,.12,a)
    if kind=='pale':
        lay(clip(HEATER,1,0,0),.16,.1,b)
    elif kind=='bend':
        lay(clip(clip(HEATER,1,1,-.3),-1,-1,-.3),.16,.1,b)
    elif kind=='fess':
        lay(clip(clip(HEATER,0,1,-.12),0,-1,-.42),.16,.1,b)
    elif kind=='quarter':
        lay(clip(clip(HEATER,1,0,0),0,1,.05),.16,.1,b)
        lay(clip(clip(HEATER,-1,0,0),0,-1,-.05),.16,.1,b)
    elif kind=='cross':
        lay(clip(clip(HEATER,1,0,-.17),-1,0,-.17),.16,.1,b)
        lay(clip(clip(HEATER,0,1,.0),0,-1,-.34),.165,.1,b)
    elif kind=='chevron':
        for s in (-1,1):
            half=clip(HEATER,s,0,0)
            lay(clip(clip(half,s*.8,1,-.18),-s*.8,-1,-.52),.16,.1,b)
    c=gold if kind in ('chevron','bend','fess') and a!='d9a441' else pale
    y2,h=y+.235*k,z+(.62 if kind in ('chevron','fess') else 0)*k
    if charge=='star':
        for q in range(3):
            box(x,y2,h,.44*k,.05*k,.13*k,c,0,(0,q*pi/3,0))
    elif charge=='cross':
        for q in (-1,1):
            box(x+q*.4*k,y2,z+q*.5*k,.09*k,.05*k,.42*k,c)
            box(x+q*.4*k,y2,z+q*.5*k,.3*k,.05*k,.09*k,c)
    elif charge=='tower':
        box(x,y2,z-.05*k,.36*k,.06*k,.62*k,c)
        for q in (-1,0,1):
            box(x+q*.19*k,y2,z+.36*k,.13*k,.06*k,.24*k,c)
    elif charge=='moon':
        rod((x,y2-.04*k,h),(x,y2,h),.21*k,c,10)
        rod((x+.1*k,y2-.02*k,h+.04*k),(x+.1*k,y2+.02*k,h+.04*k),.16*k,a,10)
    elif charge=='sword':
        box(x,y2,z,.09*k,.05*k,1.2*k,c)
        box(x,y2,z+.32*k,.44*k,.06*k,.1*k,c)
    if k>.4:
        for u,v in HEATER[::2]:
            bead(x+u*k*1.06,y+.13*k,z+v*k*1.06,.05*k,iron,1,5)

def ring(a,b,z,n,point=0):
    return [(a*cos(2*pi*i/n),b*sin(2*pi*i/n)+point*max(0,sin(2*pi*i/n))**4,z) for i in range(n)]

def shell(rows,c):
    # Open sheet through rows of points.
    n=len(rows[0])
    faces=[(i*n+j,i*n+j+1,(i+1)*n+j+1,(i+1)*n+j) for i in range(len(rows)-1) for j in range(n-1)]
    mesh([p for row in rows for p in row],faces,c)

def front(a,b,z,n,point=0):
    return [(a*cos(t),b*sin(t)+point*max(0,sin(t))**3,z) for t in [pi*(-.06+1.12*i/n) for i in range(n+1)]]

def helm(k,n=12,c=steel,trim=brass,depth=1.,big=False):
    # Closed helmet with a pointed visor. The base stands on z = 0.
    q=depth
    def R(a,b,z,p=0):
        return ring(a*k,b*k*q,z*k,n,p*k*q)
    loft([R(.8,.74,0),R(.84,.8,.12),R(.6,.6,.36),R(.58,.6,.46)],tint(c,.86))
    loft([R(.62,.66,.44),R(.74,.8,.75),R(.78,.85,1.15),R(.76,.83,1.5),R(.63,.7,1.83),R(.39,.44,2.07),R(.09,.12,2.2)],c)
    loft([R(.845,.8,.1),R(.86,.815,.15),R(.845,.8,.2)],trim)
    m=n if big else n//2
    def V(rows,col):
        shell([front(a*k,b*k*q,z*k,m,p*k*q) for a,b,z,p in rows],col)
    V([(.7,.76,.5,.05),(.84,.9,.78,.24),(.88,.94,1.16,.14)],pale)
    V([(.885,.945,1.12,.15),(.885,.945,1.2,.15)],trim)
    V([(.81,.88,1.18,.07),(.81,.88,1.38,.07)],ink)
    V([(.885,.945,1.36,.12),(.885,.945,1.43,.12)],trim)
    V([(.875,.935,1.42,.1),(.82,.88,1.66,.04),(.76,.82,1.72,0)],pale)
    for s in (-1,1):
        rod((s*.8*k,0,1.27*k),(s*.96*k,0,1.27*k),.16*k,trim,10)
        rod((s*.96*k,0,1.27*k),(s*1.0*k,0,1.27*k),.08*k,gules,8)
    pts=[(0,.86,1.5),(0,.74,1.86),(0,.44,2.13),(0,0,2.25),(0,-.44,2.13),(0,-.74,1.86),(0,-.86,1.4)]
    line([(x,y*k*q,z*k) for x,y,z in pts],.07*k,trim,6)
    if big:
        # Breaths, rivets and an engraved cross band.
        for s in (-1,1):
            for j in range(3):
                for i in range(3):
                    t=pi/2-s*(.3+.2*i)
                    z=.72+.13*j
                    a,b,p=.855,.915,.21
                    bead(a*k*cos(t),(b*sin(t)+p*sin(t)**3)*k*q+.012,z*k,.042*k,ink,1,6)
        for i in range(-4,5):
            t=pi/2-i*.3
            bead(.86*k*cos(t),(.92*sin(t)+.07*sin(t)**3)*k*q,1.55*k,.04*k,gold,1,6)
        for i in range(n):
            t=2*pi*i/n
            bead(.72*k*cos(t),.7*k*q*sin(t),.25*k,.04*k,gold,1,5)
        rod((0,1.12*k*q,.8*k),(0,1.09*k*q,1.12*k),.035*k,trim,5)

def feather(x,y,z,angle,length,width,c,lean=.1,curl=.75,n=12):
    # Soft plume that leaves the socket at an angle and bends down.
    rings=[]
    side=1 if angle>=0 else -1
    pts=[]
    for i in range(n+1):
        t=i/n
        pts.append(Vector((x+length*(sin(angle)*t+side*.22*curl*t*t),y+lean*sin(t*pi*.7),z+length*(cos(angle)*t*1.12-curl*.62*t**3))))
    for i,p in enumerate(pts):
        a=pts[min(i+1,n)]-pts[max(i-1,0)]
        m=Vector((a.z,0,-a.x)).normalized()
        w=width*max(.1,sin(pi*(.1+.84*i/n)))*(1 if i%2 else .8)
        rings.append([p-m*w,p+Vector((0,.05,0)),p+m*w,p-Vector((0,.05,0))])
    loft(rings[::-1],c)

def tuft(x,y,z,k,colors):
    # Small plume for the armour stands.
    for i,a in enumerate((-1.0,.95,-.45,.4,0)):
        feather(x,y-.02*i,z,a,k*(1 if abs(a)>.6 else 1.15),k*.2,colors[i%len(colors)],.02,.8,5)

def sword(x,y,z,length=1.05,c=pale,grip=gules,wide=.045,up=False):
    s=-1 if up else 1
    pts=[(-.25*wide,0),(.25*wide,0),(wide,.14),(wide,length),(-wide,length),(-wide,.14)]
    pts=[(x+u,z+s*v) for u,v in pts]
    poly_xz(pts if s>0 else pts[::-1],y,.026,c)
    box(x,y+.016,z+s*length*.56,wide*.45,.012,length*.78,'7b8a96')
    box(x,y,z+s*(length+.02),.29,.06,.055,brass)
    rod((x,y,z+s*(length+.04)),(x,y,z+s*(length+.24)),.026,grip,6)
    bead(x,y,z+s*(length+.27),.045,gold,1,6)

def halberd(x,y,z,h,kind,c):
    rod((x,y,z),(x,y,z+h),.028,c,6)
    if kind%3==0:
        poly_xz([(x+.02,z+h-.42),(x+.3,z+h-.5),(x+.34,z+h-.2),(x+.02,z+h-.24)],y,.035,pale)
        poly_xz([(x-.22,z+h-.32),(x-.02,z+h-.38),(x-.02,z+h-.26)],y,.035,steel)
    if kind%3==1:
        box(x,y,z+h-.12,.3,.04,.05,brass)
        for k in range(4):
            box(x+.16,y,z+h-.5+k*.07,.3-.03*k,.02,.068,[gules,'e8c55e'][k%2])
    loft([[(x+a*cos(q*pi/2),y+.4*a*sin(q*pi/2),z+h+v) for q in range(4)] for v,a in [(-.03,.03),(.1,.075),(.36,.004)]],pale)

def armour(x,y,a,c,trim,plumes,z=.07,legs=True):
    # Full harness on a wooden cross.
    with place((x,y,z),a):
        rod((0,0,0),(0,0,.07),.36,wood,10)
        rod((0,0,.05),(0,0,1.62),.045,oak,6)
        if legs:
            for s in (-1,1):
                loft([[(s*.13+u*cos(q*pi/4),.02+u*sin(q*pi/4),v) for q in range(8)] for v,u in [(.1,.075),(.38,.095),(.5,.07),(.56,.1),(.84,.115)]],c)
                box(s*.13,.09,.11,.13,.3,.09,pale,.03)
                rod((s*.13,.05,.5),(s*.13,.13,.52),.075,trim,7)
        loft([[(u*cos(q*pi/6),w*sin(q*pi/6),v) for q in range(12)] for v,u,w in [(.72,.33,.25),(.92,.24,.18),(1.2,.33,.25),(1.42,.31,.2),(1.5,.13,.12)]],pale)
        for v,u,w in [(.72,.345,.26),(.9,.255,.19)]:
            loft([[(u*cos(q*pi/6),w*sin(q*pi/6),v+h) for q in range(12)] for h in (0,.05)],trim)
        box(0,.235,1.16,.045,.04,.44,trim,0,(-.1,0,0))
        for s in (-1,1):
            for j,(u,h) in enumerate([(.4,1.4),(.44,1.32)]):
                loft([[(s*u+t*cos(q*pi/4),t*1.05*sin(q*pi/4),h+v) for q in range(8)] for v,t in [(-.1,.17),(.02,.165),(.1,.07)]],c if j else pale)
            rod((s*.46,0,1.28),(s*.5,.05,.98),.075,c,7,.062)
            rod((s*.5,.05,.98),(s*.43,.18,.74),.065,pale,7,.075)
            bead(s*.5,.04,.98,.085,trim,1,6)
        with place((0,0,1.48)):
            helm(.215,10,c,trim)
        tuft(0,-.03,1.94,.36,plumes)

# ------------------------------------------------------------ outer walls
def grille(x,z,w,h,plain):
    # Bowed wrought iron guard with spear heads. Other walls carry flat bars.
    if plain:
        for k in range(4):
            box(x-w*.36+k*w*.24,.32,z+h/2-.03,.035,.035,h-.06,iron)
        for q in (z+.1,z+.88):
            box(x,.32,q,w*1.05,.035,.05,iron)
            for s in (-1,1):
                box(x+s*w*.5,.18,q,.045,.3,.045,iron)
        return
    for k in range(5):
        u=x-w*.44+k*w*.22
        line([(u,.32,z+.02),(u,.52,z+.26),(u,.44,z+.6),(u,.32,z+.86),(u,.32,z+h-.12)],.021,iron,5)
        rod((u,.32,z+h-.14),(u,.32,z+h+.08),.045,brass,5,.004)
    for q,y in [(z+.03,.32),(z+.3,.51),(z+.88,.32),(z+h-.2,.32)]:
        box(x,y,q,w*.98,.035,.05,iron)
    for s in (-1,1):
        line([(x+s*(.12+.1*cos(a*pi/4)),.345,z+1.1+.13*sin(a*pi/4)) for a in range(9)],.017,brass,4)
        for q in (z+.03,z+.88):
            box(x+s*w*.47,.18,q,.045,.3,.045,iron)

def elevation(length,j,xs,posts,w=1.32,h=1.76,skip=0,planters=(),plain=True):
    z=3.2*j
    base=z+(.82 if j else .98)
    holes=[(x,base,w,h) for x in xs]
    paint='edcf9c' if j else 'c58e62'
    fine=0 if plain else 1
    if skip:
        for s in (-1,1):
            a=length/2-skip
            mid=s*(length/2+skip)/2
            with place((mid,0,0)):
                pierced_wall(a,-.15,.3,z,z+3.2,[(x-mid,q,u,v) for x,q,u,v in holes if x*s>0],paint)
    else:
        pierced_wall(length,-.15,.3,z,z+3.2,holes,paint)
    for i,(x,q,u,v) in enumerate(holes):
        window(x,.05,q,u,v,j>0 and x in planters,bool(j))
        if j:
            # Gold lozenges on the wine shutters.
            for s in (-1,1):
                for t in (.62,):
                    box(x+s*(u/2+.27),.2,q+t,.27,.04,.27,gold,0,(0,pi/4,0))
        else:
            grille(x,q,u,v,plain)
            for k in range(7):
                t=pi*(k+.5)/7
                sp=q+v-u*.35
                box(x+(u/2+.15)*cos(t),.07,sp+(u*.35+.15)*sin(t),.21,.2,.29,tint(r.choice(ashlar),r.uniform(.92,1.12)),.02*fine,(0,-t,0))
    if j:
        for x in posts:
            box(x,.11,z+1.6,.2,.24,3.14,wood,.02)
        ends=sorted(posts)
        for a,b in zip(ends,ends[1:]):
            # Crossed braces under the lights repeat the lozenge of the roof.
            if b-a<4.5:
                for u,v in ((a,b),(b,a)):
                    beam(u,.08,z+.24,v,.08,z+.72,.1,oak)
    else:
        for x in posts:
            for k in range(9):
                t=.62 if k%2 else .46
                lim=length/2+.02
                l,m=max(-lim,x-t/2),min(lim,x+t/2)
                box((l+m)/2,.06,.18+k*.335,m-l,.2,.318,tint(r.choice(ashlar),r.uniform(.9,1.1)),.026*fine)
        n=round(length/.9)
        for row in range(2):
            for i in range(n):
                x=length*((i+.5)/n-.5)
                if not skip or abs(x)>skip+.35:
                    box(x,.05,.17+row*.33,length/n-.016,.24,.318,tint(r.choice(['8d8079','7b7070','9c8d82']),r.uniform(.85,1.1)),.03*fine)
    for q,t,c in [(z+3.06,.24,wood),(z+(.12 if j else .86),.16,oak if j else 'd6bd97')]:
        if skip and q<2:
            for s in (-1,1):
                box(s*(length/2+skip+.3)/2,.1,q,length/2-skip-.3,.24,t,c,.02)
        else:
            box(0,.11,q,length+.1,.26,t,c,.02)

for j in range(2):
    kit.section='Exterior%d'%j
    with place((0,-D,0),pi):
        elevation(2*W,j,[-6.2,-2.1,2.1,6.2],[-8.28,-4.15,0,4.15,8.28],planters=(-2.1,))
    with place((-W,0,0),pi/2):
        elevation(2*D,j,[-4.3,0,4.3],[-6.33,-2.15,2.15,6.33],planters=(0,))
    with place((W,0,0),-pi/2):
        elevation(2*D,j,[-4.0,3.0,5.0],[-6.33,-1.5,1.9,4.0,6.33],1.2,1.7,planters=(-4.0,))
    with place((0,D,0)):
        if j:
            elevation(2*W,1,[-6.85,-4.25,4.25,6.85],[-8.28,-5.55,-2.75,2.75,5.55,8.28],1.3,1.76,planters=(-6.85,6.85),plain=False)
        else:
            elevation(2*W,0,[-6.85,-4.3,4.3,6.85],[-8.2,-5.58,5.58,8.2],1.3,1.72,1.55,plain=False)

kit.section='Exterior0'
with place((W,0,0),-pi/2):
    # Breast of the forge: brick courses with an iron tie shaped like a sword.
    for k in range(9):
        for i in range(5):
            box(.1+(i-2)*.56+(.12 if k%2 else -.12),.17,.2+k*.345,.54,.34,.325,tint(r.choice(['93483a','a65642','7f3c33']),r.uniform(.9,1.1)),.025)
    sword(.1,.4,.75,1.7,iron,iron,.07)
with place((0,D,0)):
    box(0,-.15,2.85,3.1,.3,.7,'c58e62')
    for s in (-1,1):
        box(s*1.66,.06,1.3,.24,.42,2.6,wood,.024)
        box(s*1.68,.12,.27,.42,.52,.54,'9c8d82',.035)
        # Iron-bound leaves, folded back against the wall.
        for k in range(5):
            box(s*(1.96+k*.25),.25,1.27,.236,.09,2.34,tint(navy,r.uniform(.92,1.1)),.012)
        for z in (.36,1.27,2.18):
            box(s*2.46,.315,z,1.26,.05,.13,iron)
            for k in range(4):
                bead(s*(1.98+k*.32),.35,z,.04,pale,1,5)
        shield(s*2.46,.33,1.42,.42,0 if s<0 else 5)
        # Lantern arm with a scroll.
        beam(s*3.28,.05,2.72,s*3.28,.62,2.72,.07,iron)
        beam(s*3.28,.05,2.3,s*3.28,.48,2.7,.045,iron)
        lantern(s*3.28,.62,2.14)
    box(0,.3,.075,3.4,.8,.09,'9c8d82',.014)
    # Pavise shields and spears for sale beside the gate.
    for s in (-1,1):
        with place((s*5.58,.42,0)):
            box(0,0,.12,1.0,.42,.12,wood,.015)
            box(0,.0,1.3,1.0,.08,.09,oak)
            for t in (-1,1):
                box(t*.47,0,.7,.08,.1,1.25,oak)
            for k in range(3):
                halberd((k-1)*.3,.09,.18,2.1+.12*(k==1),k+(s>0),[honey,gules,honey][k])
            shield(0,.2,.72,.36,3 if s<0 else 6)
    # Tubs in front of the outer windows.
    for s in (-1,1):
        pot(s*7.75,.62,.08,.42)
        bouquet(s*7.75,.62,.78,.44,24)

kit.section='Exterior1'
with place((0,D,0)):
    # Coats of arms along the whole front.
    for s in (-1,1):
        for k in range(6):
            shield(s*(2.98+k*.98),.3,3.22,.36,k*2+(s>0))
    # Deep blue hanging with stars behind the helmet.
    box(0,.03,4.75,4.3,.1,2.9,navy,.02)
    for s in (-1,1):
        box(s*2.1,.1,4.75,.13,.1,2.9,gold)
        for k in range(4):
            for u in (1.45,1.82):
                if u<1.5 or k%2:
                    for q in range(3):
                        box(s*u,.1,3.8+k*.68+(u<1.5)*.3,.2,.04,.05,gold,0,(0,q*pi/3,0))
    # Stone shelf on brackets carries the sign.
    box(0,.72,3.06,4.9,1.46,.2,'d6bd97',.04)
    box(0,.7,2.9,4.6,1.3,.16,'b3946f',.03)
    for s in (-1,1):
        for x in (1.95,.7):
            beam(s*x,.08,2.78,s*x,1.25,2.86,.2,oak)
    for k in range(13):
        box((k-6)*.36,1.46,3.06,.13,.04,.13,gold,0,(0,pi/4,0))
    with place((0,.72,3.16)):
        box(0,-.02,.07,2.5,1.2,.14,gules,.04)
        for s in (-1,1):
            box(s*1.2,-.02,.1,.1,1.24,.18,gold,.02)
        with place((0,0,.12)):
            helm(1.27,24,steel,brass,.6,True)
        # Socket and the great plume.
        rod((0,-.12,2.86),(0,-.12,3.12),.16,brass,10,.21)
        rod((0,-.12,3.08),(0,-.12,3.16),.24,gules,10)
        hues=[scarlet,'e8a02f','2f86a0','efe0b8',gules,'e06a2c','5f8f4a']
        for k in range(11):
            a=(k-5)*.27
            feather(0,-.34,3.05,a,2.3-.09*abs(k-5),.3,hues[k%7],.06,.5)
        for k in range(9):
            a=(k-4)*.31
            feather(0,-.17,3.05,a,1.7,.26,hues[(k*3+2)%7],.12,.62)
        for k in range(7):
            a=(k-3)*.36
            feather(0,-.02,3.05,a,1.12,.2,hues[(k*2+1)%7],.18,.85)
    # Low iron rail with spear heads and two braziers of flowers.
    for s in (-1,1):
        for k in range(4):
            u=s*(1.5+k*.28)
            rod((u,1.36,3.16),(u,1.36,3.62),.022,iron,5)
            rod((u,1.36,3.6),(u,1.36,3.78),.045,brass,5,.004)
        box(s*1.92,1.36,3.5,.95,.035,.05,iron)
        pot(s*2.0,.62,3.16,.24)
        bouquet(s*2.0,.62,3.55,.3,12)

# ------------------------------------------------------------ roof
kit.section='Roof'
def lozenges(h,e):
    # Distance in half tiles and courses from the nearest lozenge centre.
    m=min(abs(h-16*k) for k in range(-2,3))+e
    if m in (6,8):
        return r.choice(steels)
    return 'd0a043' if m<=2 else r.choice(wines)

def cover(half,depth,z,rise,colour,units,gap=0):
    pitch=atan2(rise,depth)
    sl=sqrt(depth**2+rise**2)
    count=round(sl/.4)//2*2+1
    for s in (-1,1):
        spans=[(-half,half,1.)]
        if gap and s>0:
            spans=[(-half,-gap,1.),(gap,half,1.),(-gap,gap,(D-.02)/depth)]
        for a,b,f in spans:
            box((a+b)/2,s*depth*f/2,z+rise*(1-f/2)-.075,b-a,sl*f,.22,wood,0,(-s*pitch,0,0))
            if f==1:
                box((a+b)/2,s*depth,z-.12,b-a+.1,.26,.28,wood,.04)
        # Courses alternate by exactly half a tile, so diagonals stay straight.
        middle=count//2
        for j in range(count):
            v=(j+.5)/count
            unit_x=half/units
            for h in range(-units,units+1):
                if (h+j-middle)%2:
                    continue
                left,right=max(-half,(h-1)*unit_x),min(half,(h+1)*unit_x)
                x=(left+right)/2
                if gap and s>0 and abs(x)<gap-.1 and v*depth>D-.15:
                    continue
                k=(right-left)*.49
                t=sl/count*.61
                pts=[(-k,-t),(k,-t),(k,t*.45),(0,t*1.15),(-k,t*.45)]
                m=Euler((-s*(pitch+.068),0,0)).to_matrix()
                o=Vector((x,s*depth*v,z+rise*(1-v)+.077+r.uniform(-.014,.016)))
                rows=[[m@Vector((a,b*s,q))+o for a,b in (pts if s==1 else pts[::-1])] for q in (-.045,.04)]
                # The hidden underside is left out.
                mesh(rows[0]+rows[1],[[5,6,7,8,9]]+[(q,(q+1)%5,(q+1)%5+5,q+5) for q in range(5)],tint(colour(h,abs(j-middle)),r.uniform(.87,1.1)),False)
        for x in (-half,half):
            beam(x,s*depth,z,x,0,z+rise,.25,oak)
    n=round(half*3)
    for i in range(n):
        a=half*2/n
        rod((-half+i*a,0,z+rise+.09),(-half+(i+1)*a,0,z+rise+.09),.2,steels[i%3] if i%4 else brass,9,.175)

cover(W+.5,ROOF_D,EAVE,TOP-EAVE,lozenges,40,GAP)
for s in (-1,1):
    with place((s*W,0,0),-s*pi/2):
        # Gable with a light, crossed timbers and a coat of arms.
        def edge(x):
            return TOP-.6*abs(x)-.12
        for t in (-1,1):
            pts=[(.75*t,6.3),(D*t,6.3),(D*t,edge(D)),(.75*t,edge(.75))]
            poly_xz(pts if t>0 else pts[::-1],-.15,.3,'edcf9c')
        pierced_wall(1.5,-.15,.3,6.3,9.0,[(0,6.95,1.24,1.6)],'edcf9c')
        poly_xz([(-.75,9.0),(.75,9.0),(.75,edge(.75)),(0,TOP-.12),(-.75,edge(.75))],-.15,.3,'edcf9c')
        window(0,.05,6.95,1.24,1.6,False,True)
        box(0,.12,6.42,2*D+.1,.28,.26,wood,.02)
        for t in (-1,1):
            for x in (1.5,3.1,4.7):
                box(t*x,.1,(6.5+edge(x))/2,.18,.22,edge(x)-6.5,wood)
            beam(t*1.5,.08,6.6,t*3.1,.08,edge(3.1)-.1,.13,oak)
            beam(t*3.1,.08,6.6,t*1.5,.08,edge(3.1)-.1,.13,oak)
            beam(t*3.1,.08,6.55,t*4.7,.08,edge(4.7)-.05,.13,oak)
        shield(0,.15,9.3,.38,4 if s>0 else 1)
        # Spear finial with a pennon.
    rod((s*(W+.5),0,TOP-.3),(s*(W+.5),0,TOP+1.3),.06,iron,8,.035)
    loft([[(s*(W+.5)+a*cos(k*pi/2),.4*a*sin(k*pi/2),TOP+h) for k in range(4)] for h,a in [(1.25,.03),(1.5,.17),(2.1,.01)]],pale)
    for k in range(5):
        box(s*(W+.5)-.14-k*.17,0,TOP+1.02-.02*k,.18,.03,.42-.08*k,[gules,gold][k%2])

# Stepped stone front above the sign.
with place((0,D,0)):
    pierced_wall(5.2,-.1,.34,6.3,7.75,[(s*2.02,6.62,.78,.98) for s in (-1,1)],sand)
    for s in (-1,1):
        window(s*2.02,.08,6.62,.78,.98,False,False)
        for k in range(4):
            box(s*(2.55-.05*(k%2)),.0,6.45+k*.34,.3+.1*(k%2),.46,.325,tint(ashlar[k%4],1.05),.03)
    steps=[(2.6,7.75),(2.02,8.45),(1.46,9.15),(.9,9.85),(.42,10.5)]
    for i,(a,z) in enumerate(steps):
        if i:
            low=steps[i-1][1]
            box(0,-.1,(z+low)/2,2*a,.34,z-low,sand)
            for s in (-1,1):
                for q in (0,1):
                    box(s*(a-.16-.05*q),-.08,low+.17+q*.35,.34+.1*q,.4,.33,tint(ashlar[(i+q)%4],1.05),.025)
        b=steps[i+1][0] if i<4 else 0
        for s in (-1,1):
            box(s*(a+b)/2 if b else s*.24,-.08,z+.07,a-b+.12 if b else .48,.54,.15,'e2cda6',.03)
            if b:
                x=s*(a-.12)
                rod((x,-.08,z+.13),(x,-.08,z+.24),.12,'b3946f',8)
                bead(x,-.08,z+.36,.15,pale if i%2 else gold,1,8)
    helmpts=[(-.18,10.58),(.18,10.58),(.1,10.9),(0,11.5),(-.1,10.9)]
    poly_xz(helmpts,-.08,.16,pale)
    # Crossed swords in gold high above the plume.
    for s in (-1,1):
        beam(s*.62,.12,8.62,-s*.5,.12,9.85,.09,pale)
        beam(s*.62,.13,8.94,s*.32,.13,8.7,.085,gold)
        bead(s*.7,.13,8.54,.09,gold)
    shield(0,.12,9.5,.3,0)
for s in (-1,1):
    box(s*2.42,5.2,6.9,.26,2.4,1.1,'edcf9c')
with place((0,(D-.15+.7)/2,0),pi/2):
    half,depth,z,rise=(D-.15-.7)/2,2.68,7.12,2.2
    cover(half,depth,z,rise,lambda h,e: r.choice(wines),12)

# Smoke vents: brick drums under steel kettle hats.
def vent(x,y,k,hot):
    base=TOP-.6*abs(y)-.5
    with place((x,y,0)):
        n=round(1.7*k/.27)
        for j in range(n):
            for q in range(4):
                with place((0,0,0),q*pi/2):
                    for i in range(3):
                        box((i-1)*.42*k+(.06 if j%2 else -.06),.56*k,base+.13+j*.27,.41*k,.24,.255,tint(steels[(i+j)%3] if j%4==3 else r.choice(['93483a','a65642','7f3c33']),r.uniform(.9,1.1)),.018)
        z=base+n*.27
        box(0,0,z-.5,1.0*k,1.0*k,1.0,'5a3029')
        box(0,0,z+.05,1.62*k,1.62*k,.14,'d6bd97',.03)
        for a in (-1,1):
            for b in (-1,1):
                box(a*.58*k,b*.58*k,z+.45*k,.2*k,.2*k,.72*k,iron,.02)
            for q in range(3):
                box(0,a*.6*k,z+(.26+q*.2)*k,1.0*k,.14*k,.045,steel,0,(-a*.6,0,0))
                box(a*.6*k,0,z+(.26+q*.2)*k,.14*k,1.0*k,.045,steel,0,(0,a*.6,0))
        if hot:
            with glow():
                box(0,0,z+.42*k,.9*k,.9*k,.56*k,fire[4])
        else:
            box(0,0,z+.42*k,.9*k,.9*k,.6*k,ink)
        z+=.8*k
        loft([ring(t*k,t*k,z+h*k,16) for h,t in [(0,1.22),(.07,1.24),(.2,.86),(.24,.76)]],steel)
        loft([ring(t*k,t*k,z+h*k,16) for h,t in [(.24,.74),(.62,.68),(.95,.46),(1.12,.12)]],pale)
        rod((0,0,z+.26*k),(0,0,z+.36*k),.77*k,brass,16)
        for i in range(12):
            bead(1.02*k*cos(i*pi/6),1.02*k*sin(i*pi/6),z+.17*k,.05*k,gold,1,5)
        for q in range(4):
            with place((0,0,0),q*pi/2):
                line([(0,.75*k,z+.3*k),(0,.69*k,z+.62*k),(0,.47*k,z+.96*k),(0,0,z+1.14*k)],.045*k,brass,5)
        rod((0,0,z+1.1*k),(0,0,z+1.34*k),.1*k,gold,8,.04*k)
        return z+1.34*k
top=vent(6.95,-.1,1.12,True)
rod((6.95,-.1,top-.1),(6.95,-.1,top+1.2),.035,iron,6)
poly_xz([(6.3,top+.62),(7.6,top+.7),(7.6,top+.78),(6.3,top+.86),(6.12,top+.74)],-.1,.05,gold)
bead(6.95,-.1,top+1.2,.09,gold)
vent(-3.1,-1.3,.7,False)

# ------------------------------------------------------------ shared furniture
def planks(j,y0,y1,c,x0=-W+.16,x1=W-.16,wide=.4):
    n=round((y1-y0)/wide)
    for k in range(n):
        y=y0+(k+.5)*(y1-y0)/n
        x=x0
        if j and abs(y)<2.62:
            x=max(x0,-W+2.2)
        while x<x1-.02:
            a=min(x1-x,r.uniform(1.9,4.2))
            box(x+a/2,y,.03,a-.01,(y1-y0)/n-.008,.074,tint(c,r.uniform(.8,1.1)))
            x+=a

def sill(j):
    for s in (-1,1):
        box(s*(W-.14),0,.21,.28,2*D,.42,wood if j else 'b3946f',.02)
        if not j:
            box(s*(W+1.56)/2,D-.14,.21,W-1.56,.28,.42,'b3946f',.02)
    if j:
        box(0,D-.14,.21,2*W,.28,.42,wood,.02)
    box(0,-D+.14,.21,2*W,.28,.42,wood if j else 'b3946f',.02)

def wall_x(x0,x1,y,h=2.0):
    partition((x0+x1)/2,y,x1-x0,h)

def wall_y(x,y0,y1,h=2.0):
    with place((x,(y0+y1)/2,0),pi/2):
        partition(0,0,y1-y0,h)

def arm(x,y,z,dx,dy):
    box(x,y,z+.3,.1,.1,.75,wood)
    beam(x,y,z+.6,x+dx,y+dy,z+.6,.06,iron)
    lantern(x+dx,y+dy,z+.06)

def post_lamp(x,y,h=2.6,dx=.42,dy=0):
    box(x,y,h/2+.05,.13,.13,h,wood,.012)
    box(x,y,.1,.42,.42,.12,oak,.015)
    beam(x,y,h-.05,x+dx,y+dy,h-.05,.08)
    beam(x,y,h-.45,x+dx*.8,y+dy*.8,h-.06,.06)
    lantern(x+dx,y+dy,h-.6,.8)

def barrel(x,y,t=.36,h=.86,fill=None,z=.07):
    with place((x,y,z)):
        loft([ring(t*f,t*f,h*v,12) for v,f in [(0,.84),(.5,1),(1,.86)]],oak)
        for v,f in [(.12,.9),(.36,.99),(.66,.99),(.9,.91)]:
            rod((0,0,h*v-.022),(0,0,h*v+.028),t*f+.018,iron,12)
        if fill:
            rod((0,0,h),(0,0,h+.05),t*.89,honey,12)
            rod((0,0,h+.03),(0,0,h+.058),t*.74,fill,12)

def chair(x,y,a=0,seat=gules):
    with place((x,y,0),a):
        for s in (-1,1):
            box(s*.2,.19,.23,.055,.055,.46,honey)
            box(s*.2,-.2,.52,.055,.055,1.04,honey)
        box(0,0,.47,.5,.48,.06,honey,.012)
        box(0,.01,.515,.42,.4,.04,seat,.012)
        box(0,-.2,.7,.38,.03,.06,honey)
        poly_xz([(-.25,.88),(.25,.88),(.25,1.04),(0,1.18),(-.25,1.04)],-.2,.05,honey)

def chest(x,y,w=1.2,a=0,c=navy):
    with place((x,y,0),a):
        box(0,0,.34,w,.62,.54,c,.02)
        box(0,0,.09,w+.06,.68,.1,oak,.015)
        loft([[(u,.33*cos(q*pi/6),.62+.24*sin(q*pi/6)) for q in range(7)] for u in (w/2+.02,-w/2-.02)],c)
        for s in (-1,1):
            loft([[(s*w*.3+u,.345*cos(q*pi/6),.62+.255*sin(q*pi/6)) for q in range(7)] for u in (.05,-.05)],brass)
            box(s*w*.3,.32,.35,.1,.03,.5,brass)
        box(0,.34,.6,.14,.05,.16,gold)

def bed(x,y,w,l,c,a=0,lozenge=gold,i=0):
    # Head at local -Y.
    with place((x,y,0),a):
        box(0,0,.26,w,l,.2,oak,.02)
        for s in (-1,1):
            for t in (-1,1):
                box(s*(w/2-.05),t*(l/2-.05),.36+(.16 if t<0 else 0),.11,.11,.72+(.32 if t<0 else 0),oak,.012)
                bead(s*(w/2-.05),t*(l/2-.05),.8+(.32 if t<0 else 0),.075,pale)
        poly_xz([(-w/2+.06,.3),(w/2-.06,.3),(w/2-.06,.85),(0,1.12),(-w/2+.06,.85)],-l/2+.05,.06,oak)
        shield(0,-l/2+.09,.82,.15,i)
        box(0,l/2-.05,.42,w-.1,.06,.36,oak)
        box(0,0,.44,w-.12,l-.16,.18,cream,.05)
        box(0,l*.13,.52,w-.04,l*.68,.14,c,.05)
        box(0,-l*.2,.57,w-.06,.2,.08,cream,.03)
        for s in ((-1,1) if w>1.2 else (0,)):
            box(s*w*.24,-l/2+.3,.6,.56,.34,.15,'f7ebcd',.06)
        for q in range(3):
            for s in ((-1,1) if w>1.2 else (0,)):
                box(s*w*.24,-l*.02+q*l*.2,.595,.3,.3,.012,lozenge,0,(0,0,pi/4))
                box(s*w*.24,-l*.02+q*l*.2,.602,.15,.15,.012,c,0,(0,0,pi/4))

def shelf(x,y,w,h,tiers,a=0,depth=.42):
    with place((x,y,0),a):
        for s in (-1,1):
            box(s*w/2,0,h/2+.05,.09,depth,h,wood,.012)
        box(0,-depth/2+.03,h/2+.05,w,.05,h,tint(wood,1.15))
        for k in range(tiers+1):
            box(0,0,.12+k*(h-.1)/tiers,w+.06,depth,.07,oak,.01)

def tongs(x,y,z,length=.8,c=iron):
    for s in (-1,1):
        line([(x+s*.075,y,z),(x+s*.045,y,z-length*.68),(x-s*.05,y,z-length*.8),(x-s*.015,y,z-length)],.017,c,5)
    bead(x,y+.015,z-length*.72,.034,brass,1,6)

def hammer(x,y,z,k,c=steel,handle=honey):
    # Hangs head up on a wall, along +Y normal.
    rod((x,y,z-.6*k),(x,y,z),.026*k,handle,6)
    box(x,y,z,.34*k,.12*k,.14*k,c,.02)
    rod((x+.17*k,y,z),(x+.27*k,y,z),.055*k,pale,7,.02*k)

def stump(x,y,t=.36,h=.55):
    rod((x,y,.05),(x,y,h),t*1.1,wood,12,t)
    rod((x,y,h),(x,y,h+.025),t*.95,honey,12)
    for z in (.17,h-.12):
        rod((x,y,z),(x,y,z+.055),t*1.1,iron,12,t*1.09)

def anvil(x,y,z,k=.6,angle=0):
    with place((x,y,z),angle):
        box(0,0,.09*k,1.0*k,.56*k,.18*k,tint(steel,.75),.03*k)
        loft([[(a*sx*k,b*sy*k,h*k) for sx,sy in [(-1,-1),(1,-1),(1,1),(-1,1)]] for h,a,b in [(.17,.42,.24),(.35,.25,.16),(.56,.48,.21),(.8,.52,.22)]],steel)
        box(.17*k,0,.84*k,1.12*k,.47*k,.13*k,pale,.02*k)
        rod((-.39*k,0,.77*k),(-1.06*k,0,.86*k),.2*k,steel,10,.03*k)

def cuirass(x,y,z,k=1,c=pale,trim=brass,a=0):
    with place((x,y,z),a):
        loft([ring(u*k,w*k,v*k,12) for v,u,w in [(0,.33,.25),(.2,.24,.18),(.48,.33,.25),(.7,.31,.2),(.78,.14,.12)]],c)
        for v,u,w in [(0,.345,.26),(.18,.255,.19)]:
            loft([ring(u*k,w*k,(v+h)*k,12) for h in (0,.05)],trim)

def gauntlet(x,y,z,a=0,c=pale):
    with place((x,y,z),a):
        rod((0,-.14,.07),(0,.05,.07),.1,c,8,.06)
        box(0,.12,.06,.14,.15,.09,steel,.02)
        for k in range(4):
            box((k-1.5)*.037,.23,.055,.031,.1,.06,c)

def mail(x,y,z,k,flat=True,c=steel):
    # Mail shirt spread on a bench: staggered rings on dark cloth.
    with place((x,y,z)):
        for px,py,w,d in [(0,-.05,.74,1.02),(-.53,.28,.36,.34),(.53,.28,.36,.34)]:
            box(px*k,py*k,.02,w*k,d*k,.04,iron,.01)
        for j in range(12):
            for i in range(-7,8):
                u,v=(i+.5*(j%2))*.096,-.5+j*.085
                if abs(u)>(.7 if v>.12 else .36) or (v>.36 and abs(u)<.12):
                    continue
                box(u*k,v*k,.047,.062*k,.062*k,.02,[steel,pale,'b7c2c9'][(i+j)%3],0,(0,0,pi/4))
        for s in (-1,1):
            for u in range(8):
                box((u-3.5)*.094*k,-.56*k,.047,.06*k,.05*k,.02,brass)

def ringlet(x,y,z,t,c):
    line([(x+t*cos(a*pi/3),y+t*sin(a*pi/3),z) for a in range(7)],t*.24,c,4)

# ------------------------------------------------------------ ground floor
kit.section='Room0'
n0,m0=26,13
for j in range(m0):
    for i in range(n0):
        w,h=(2*W-.3)/n0,(D+2.15)/m0
        c=['b98e62','a8794f'][(i+j)%2]
        x,y=-W+.15+(i+.5)*w,-2.15+(j+.5)*h
        if (i//2+j//2)%5==0 and (i+j)%2:
            c='7f8a92'
        box(x,y,.03,w-.014,h-.014,.075,tint(c,r.uniform(.86,1.1)))
planks(0,-D+.16,-2.15,'8f6240')
sill(0)
runner(0,4.1,.075,1.9,2.7,gules)

# Wall of shields behind the show armour.
wall_x(-6.1,-4.72,-2.2)
wall_x(-3.3,2.15,-2.2,2.55)
wall_x(3.6,8.1,-2.2)
box(-.57,-2.09,1.4,5.2,.05,2.2,'5b2230')
for z in (.35,2.42):
    box(-.57,-2.05,z,5.3,.09,.1,gold,.01)
for k in range(7):
    shield(-2.9+k*.78,-2.05,2.0,.29,k*5+1)
for k in range(8):
    shield(-3.0+k*.7,-2.05,1.22,.25,k*7+2)
box(-.57,-1.42,.12,5.3,1.0,.18,wood,.03)
box(-.57,-1.42,.22,5.1,.86,.04,gules)
for k,(c,t,p) in enumerate([(steel,brass,[scarlet,gold]),('4b5663',gold,['efe0b8',azure]),(pale,gules,[gules,'e8a02f']),('6d7f8f',brass,['5f8f4a',cream])]):
    armour(-2.55+k*1.32,-1.42,(k-1.5)*-.08,c,t,p,.23)

# Mail bench: shirt, rings in bowls, mandrel and pliers.
with place((-2.95,1.1,0)):
    table(0,0,2.7,1.0)
    mail(-.62,.0,.925,.86)
    for k,(x,y,c) in enumerate([(.28,.24,pale),(.62,.27,brass),(.3,-.22,steel)]):
        rod((x,y,.92),(x,y,1.0),.12,oak,10,.16)
        rod((x,y,.985),(x,y,1.005),.135,iron,10)
        for q in range(6):
            ringlet(x+.07*cos(q),y+.07*sin(q),1.02,.035,c)
    rod((1.05,-.32,.99),(1.05,.36,.99),.045,honey,8)
    for k in range(9):
        rod((1.05,-.2+k*.045,.99),(1.05,-.18+k*.045,.99),.062,pale,8)
    for q in range(8):
        ringlet(.62+.09*(q%4),-.3+.11*(q//4),.935,.04,[pale,brass][q%2])
    for y in (-.05,.06):
        rod((.55,y,.94),(.86,.01-y*.3,.94),.018,gules,5)
stool(-3.5,2.05)
stool(-2.3,.22)

# Swords stand beside the stair.
with place((-5.75,.05,0),-pi/2):
    for s in (-1,0,1):
        box(s*1.45,-.08,.98,.13,.2,1.9,wood,.018)
        box(s*1.45,.1,.12,.16,.56,.13,oak,.015)
    box(0,-.16,.98,2.9,.05,1.75,navy)
    for z in (.3,1.36):
        box(0,.06,z,3.05,.15,.11,honey,.015)
    box(0,-.05,1.94,3.15,.32,.12,oak,.02)
    for k in range(11):
        u=-1.3+k*.26
        if abs(u)>.09:
            sword(u,.17,.34,[1.08,1.2,.95][k%3],[pale,'dbe1e2'][k%2],[gules,azure,vert,'d9a441'][k%4],[.045,.06,.05][k%3])
    for k in range(4):
        with place(((k-1.5)*.72,-.05,2.0)):
            helm(.15,10,[steel,pale,'4b5663',steel][k],[brass,gules][k%2])

# Counter for orders.
with place((-4.1,4.75,0)):
    box(0,0,.45,2.9,.68,.82,wood,.02)
    box(0,0,.92,3.1,.86,.11,honey,.025)
    for k in range(4):
        box((k-1.5)*.71,-.36,.48,.62,.05,.62,oak,.012)
        with place(((k-1.5)*.71,-.385,0),pi):
            shield(0,0,.52,.21,k*2+1)
    box(-.9,.0,.99,.62,.46,.04,leather,.01)
    for s in (-1,1):
        box(-.9+s*.145,.0,1.02,.27,.4,.025,cream,0,(0,-s*.06,0))
        for q in range(4):
            box(-.9+s*.145,-.12+q*.08,1.04,.19,.018,.006,ink)
    box(.05,0,1.02,.86,.3,.08,gules,.03)
    with place((.42,0,1.08),pi/2):
        rod((0,0,0),(0,.62,0),.028,pale,4,.006)
        box(0,.0,0,.24,.05,.05,gold)
        rod((0,-.02,0),(0,-.18,0),.024,navy,6)
    rod((.95,.0,.97),(.95,.0,1.4),.022,brass,6)
    rod((.68,.0,1.38),(1.22,.0,1.38),.015,brass,5)
    for s in (-1,1):
        rod((.95+s*.26,.0,1.1),(.95+s*.26,.0,1.37),.007,brass,4)
        rod((.95+s*.26,.0,1.07),(.95+s*.26,.0,1.11),.06,gold,8,.11)
    for q in range(5):
        rod((1.3+.05*(q%2),-.22+.06*q,.975),(1.3+.05*(q%2),-.22+.06*q,.995+.02*(q%3)),.035,gold,7)
stool(-3.7,5.6)
shelf(-7.75,5.2,1.5,1.7,3,-pi/2)
for j in range(3):
    for k in range(3):
        with place((-7.72,4.75+k*.45,.2+j*.53)):
            if j==1:
                box(0,0,.12,.3,.32,.2,[gules,navy,vert][k],.02)
            else:
                helm(.17,10,[pale,steel,'4b5663'][k],[gules,brass][j//2])
chest(-6.35,5.75,1.05,pi,gules)

# Grindstone with a treadle, water trough and sparks.
with place((3.35,4.75,0)):
    for s in (-1,1):
        beam(-.62,s*.3,.08,0,s*.3,.95,.12,oak)
        beam(.62,s*.3,.08,0,s*.3,.95,.12,oak)
        box(0,s*.3,.3,1.1,.09,.1,wood)
    rod((0,-.1,.85),(0,.12,.85),.56,'b9b0a0',24)
    rod((0,-.105,.85),(0,.125,.85),.4,'9d9486',20)
    rod((0,-.12,.85),(0,.14,.85),.16,gules,12)
    rod((0,-.55,.85),(0,.55,.85),.04,iron,8)
    line([(0,.55,.85),(0,.55,1.12),(0,.75,1.12)],.03,iron,6)
    box(0,0,.27,1.0,.34,.14,wood,.02)
    box(0,0,.345,.9,.26,.02,'5b93a0')
    rod((-.1,0,1.46),(.75,0,1.5),.032,pale,4,.01)
    rod((-.1,0,1.46),(-.32,0,1.45),.03,navy,6)
    beam(.75,.32,.1,.75,.32,.3,.05)
    box(-1.05,0,.45,.5,.4,.08,honey,.02)
    for s in (-1,1):
        box(-1.05+s*.18,0,.23,.06,.34,.4,oak)

# Polishing bench by the yard windows.
with place((7.5,4.65,0),pi/2):
    table(0,0,2.7,1.0)
    for k,(x,c) in enumerate([(-.95,'6e5a50'),(-.38,steel),(.2,pale)]):
        with place((x,.0,.92),-.25*k):
            helm(.21,12,c,[iron,iron,gold][k])
    tuft(.2,-.03,1.39,.34,[scarlet,cream])
    gauntlet(.68,.05,.92,.3)
    gauntlet(.95,-.02,.92,-.2)
    box(.75,-.3,.94,.5,.24,.04,'e8a02f',.015,(0,0,.2))
    rod((1.15,.25,.92),(1.15,.25,1.12),.07,vert,8,.045)
    rod((-.6,.38,.94),(.3,.4,.94),.022,pale,4)
barrel(5.55,5.65,.32,.72)
for k in range(9):
    a=k*2*pi/9
    with place((5.55+.12*cos(a),5.65+.12*sin(a),0)):
        rod((0,0,.7),(.16*cos(a),.16*sin(a),1.45),.02,pale,4)
        rod((.16*cos(a),.16*sin(a),1.45),(.2*cos(a),.2*sin(a),1.62),.026,[gules,navy,brass][k%3],6)

# Forge with a hood against the yard wall.
with place((8.1,-.1,0),pi/2):
    for j in range(3):
        for k in range(5):
            box((k-2)*.6+(.1 if j%2 else -.05),1.98,.18+j*.27,.58,.26,.255,tint(r.choice(ashlar),r.uniform(.8,1)),.03)
        for s in (-1,1):
            for k in range(4):
                box(s*1.42,.3+k*.48,.18+j*.27,.26,.46,.255,tint(r.choice(ashlar),r.uniform(.8,1)),.03)
    box(0,1.0,.45,2.7,1.9,.8,'5d4037')
    for s in (-1,1):
        box(s*1.42,1.05,.94,.36,2.2,.16,'d6bd97',.03)
    box(0,2.0,.94,3.2,.3,.16,'d6bd97',.03)
    box(0,.95,.88,2.5,1.8,.07,coal)
    with glow():
        with place((0,1.0,0)):
            loft([ring(a*.95,a*.6,z,14) for z,a in [(.9,1),(1.0,.7),(1.06,.2)]],fire[2],shade=False)
            for k in range(54):
                t,f=r.random()*2*pi,sqrt(r.random())
                bead(f*.9*cos(t),f*.56*sin(t),.98+.1*(1-f),r.uniform(.07,.12),fire[3] if f<.35 else r.choice(fire),.8,5)
            for k in range(8):
                t,f=k*2.4,.1*(k%4)
                rod((f*2*cos(t),f*sin(t)-.1,1.0),(f*1.6*cos(t),f*sin(t)-.12,1.4+.2*((k*5)%4)/2),.11,fire[k%5],6,.008)
    for k in range(34):
        t=r.random()*2*pi
        bead(max(-1.2,min(1.2,1.15*cos(t))),1.0+.74*sin(t),.95,r.uniform(.06,.1),r.choice([coal,'3a363e']),.8,5)
    box(0,.12,1.5,2.9,.24,1.3,'93483a',.03)
    for s in (-1,1):
        rod((s*1.36,1.05,1.0),(s*1.36,1.05,2.05),.07,iron,8)
        bead(s*1.36,1.05,1.05,.11,brass)
    def tier(z,a,b):
        return [(a*sx,.02+b*(1 if sy>0 else 0),z) for sx,sy in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    loft([tier(2.02,1.55,1.2),tier(2.18,1.55,1.2),tier(2.95,.75,.8),tier(3.15,.75,.8)],'51657a')
    for z,a,b in [(2.1,1.58,1.23),(3.05,.78,.83)]:
        box(0,.02+b/2,z,2*a,b,.1,brass,.01)
    shield(0,1.03,2.55,.26,0)
    # Blades heating in the coals.
    for x,a in [(-.45,.1),(.35,-.1)]:
        rod((x,2.35,1.12),(x+a,1.6,1.06),.03,iron,6)
        with glow():
            rod((x+a,1.6,1.06),(x+a*1.4,1.1,1.07),.035,fire[1],5)
# Bellows feed the fire from the street side.
with place((7.3,2.55,0),-pi/2):
    for s in (-1,1):
        for x in (-.55,.4):
            box(x,s*.34,.4,.1,.1,.72,wood)
    def leaf(z,tip,t,c,f=1):
        pts=[(.85,.08),(.45,.26),(0,.42),(-.45,.42),(-.7,.28),(-.76,0)]
        rim=[(a*f,b*f) for a,b in pts]+[(a*f,-b*f) for a,b in pts[-2::-1]]
        loft([[(a,b,z+(tip-z)*(a+.76)/1.61+h) for a,b in rim][::-1] for h in (0,t)],c)
    leaf(.76,.86,.07,oak)
    for k in range(4):
        q=(k+.5)/4
        leaf(.83+.34*q,.9+.03*q,.07,leather if k%2 else gules,.98-.05*(k%2))
    leaf(1.22,.97,.05,oak)
    for x in (-.4,.1):
        box(x,0,1.24-.13*(x+.4),.09,.7-.5*(x+.4),.03,brass)
    rod((-.7,0,1.25),(-1.05,0,1.4),.04,honey,7)
# Anvil and doming stake in front of the forge.
for x,y in [(4.6,-.35),(4.75,1.35)]:
    for k in range(18):
        a=k*pi/9
        box(x+.62*cos(a),y+.62*sin(a),.05,.3,.2,.09,tint(r.choice(['93483a','7f3c33','a65642']),r.uniform(.86,1.1)),0,(0,0,a))
    stump(x,y)
anvil(4.6,-.35,.57,.6,.35)
with place((4.6,-.35,0),.35):
    with glow():
        rod((-.1,0,1.13),(.62,0,1.13),.034,fire[1],4,.012)
    rod((-.1,0,1.13),(-.45,0,1.15),.022,iron,5)
rod((4.75,1.35,.55),(4.75,1.35,.95),.06,iron,8)
cuirass(4.75,1.35,.72,.92,pale,steel,.5)
barrel(5.5,-1.6,.34,.8,'3f7886')
arm(3.68,-2.2,2.0,0,.42)
arm(-4.8,-2.2,2.0,0,.42)
post_lamp(1.95,5.75,2.6,.4,-.1)

# Tool room.
wall_y(.62,-6.15,-2.28)
with place((-5.0,-5.98,0)):
    box(0,0,1.2,2.9,.07,1.7,'a87445',.012)
    for s in (-1,1):
        box(s*1.45,0,1.05,.1,.13,2.1,wood)
    for z in (.4,1.24,2.06):
        box(0,.05,z,3.0,.09,.08,wood)
    for k in range(6):
        hammer(-1.15+k*.46,.1,1.92,.95+.2*(k%2),[steel,iron,brass][k%3],[honey,gules][k%2])
    for k in range(6):
        tongs(-1.15+k*.46,.1,1.15,.68,[iron,steel][k%2])
shelf(-2.05,-5.85,2.3,1.75,3)
for j in range(3):
    for k in range(5):
        with place((-2.9+k*.43,-5.82,.2+j*.55)):
            q=(j*2+k)%4
            if q==0:
                loft([ring(a,a,z,10) for z,a in [(0,.15),(.12,.15),(.24,.09),(.27,.02)]],[steel,'c9a06a'][j%2])
            elif q==1:
                rod((0,-.12,.08),(0,.14,.08),.08,[gules,leather,navy][j],8)
            elif q==2:
                box(0,0,.12,.3,.28,.22,[oak,honey][j%2],.02)
            else:
                rod((0,0,0),(0,0,.24),.11,[vert,brass,azure][j],9,.08)
with place((-1.25,-3.15,0)):
    table(0,0,2.3,.95)
    # Paper pattern of a harness beside sheet cuttings.
    box(-.45,0,.93,1.0,.7,.014,cream,0,(0,0,.07))
    for pts in [[(-.7,-.2),(-.5,-.24),(-.42,.0),(-.5,.2),(-.72,.16),(-.7,-.2)],[(-.3,-.2),(-.1,-.2),(-.1,.18),(-.3,.22),(-.3,-.2)]]:
        line([(a,b,.945) for a,b in pts],.011,azure,4)
    for k in range(3):
        box(.45+.13*k,-.1+.12*k,.935+.012*k,.42,.3,.014,[pale,steel,brass][k],0,(0,0,.5*k))
    for y in (-.28,-.2):
        rod((.72,y,.95),(1.05,-.48-y,.95),.022,iron,5)
stool(-1.7,-4.15)
chest(-7.35,-5.72,1.2,0,vert)
stump(-7.4,-4.4,.32,.5)
for k in range(5):
    a=k*2*pi/5
    rod((-7.4+.15*cos(a),-4.4+.15*sin(a),.5),(-7.4+.17*cos(a),-4.4+.17*sin(a),.8+.07*k),.025,steel,6)
    bead(-7.4+.17*cos(a),-4.4+.17*sin(a),.86+.07*k,[.09,.07,.1,.06,.08][k],pale,.8,7)
runner(-4.0,-4.0,.075,.95,1.9,navy)

# Metal and leather store.
with place((5.35,-5.75,0)):
    box(0,0,.12,3.4,.75,.12,wood,.02)
    for k in range(6):
        box((k-2.5)*.64,0,.75,.08,.7,1.3,oak,.01)
        if k<5:
            for q in range(3):
                box((k-2)*.64+(q-1)*.15,.02,.72+.05*q,.035,.64,1.08+.1*((k+q)%3),[steel,pale,'6e7f8c','b5673a',brass][(k+(q==1))%5],0,(0,.05*(q-1),0))
    box(0,-.33,1.42,3.4,.09,.1,wood)
with place((7.72,-3.9,0),pi/2):
    for s in (-1,0,1):
        box(s*.85,-.12,.95,.1,.1,1.85,oak)
        for z in (.35,.85,1.35):
            box(s*.85,.08,z,.09,.42,.07,wood)
    for j in range(3):
        for k in range(5):
            rod((-1.1,-.04+k*.075,.43+j*.5),(1.1,-.04+k*.075,.43+j*.5),.03,[iron,steel,brass][j],5)
with place((1.6,-5.45,0)):
    for s in (-1,1):
        box(0,s*.6,.4,1.4,.09,.7,oak,.012)
        box(s*.7,0,.4,.09,1.2,.7,oak,.012)
        for t in (-1,1):
            box(s*.7,t*.6,.45,.14,.14,.85,wood,.012)
    loft([ring(.62*f,.52*f,z,10) for z,f in [(.1,1),(.62,.9),(.86,.3)]],coal)
    for k in range(60):
        t,f=r.random()*2*pi,sqrt(r.random())
        bead(.6*f*cos(t),.5*f*sin(t),.6+.28*(1-f),r.uniform(.06,.12),r.choice([coal,'34313a','454049']),.8,5)
with place((5.6,-2.75,0)):
    # Hides on a pole rack.
    for s in (-1,1):
        box(s*1.25,0,.62,.1,.1,1.15,oak)
        box(s*1.25,0,.1,.12,.6,.1,wood)
    rod((-1.35,0,1.16),(1.35,0,1.16),.05,honey,7)
    for k in range(5):
        c=[leather,gules,'b07a45',navy,'5a3324'][k]
        for s in (-1,1):
            box(-.96+k*.48,s*.1,.83-.05*(k%2),.43,.045,.66,c,.015,(s*.12,0,0))
        box(-.96+k*.48,0,1.2,.43,.22,.05,c,.015)
barrel(1.2,-3.0,.32,.75,brass)
runner(2.9,-4.1,.075,.95,1.6,vert)

# Stairs follow the collision ramp.
sx=-W+1.33
for k in range(18):
    h=.09+k*3.2/18
    y=2.31-k*4.8/18
    box(sx,y,h,1.64,.279,.183,honey,.022)
    if k%2==0:
        rod((sx+.795,y,h),(sx+.795,y,h+.95),.03,iron,6)
        rod((sx+.795,y,h+.95),(sx+.795,y,h+1.12),.05,brass,5,.004)
beam(sx+.79,2.41,.966,sx+.79,-2.44,4.19,.1)

# ------------------------------------------------------------ flats
kit.section='Room1'
with place((0,0,3.2)):
    planks(1,-D+.16,-1.2,'8a5b3c')
    planks(1,-1.2,D-.16,'a87349')
    sill(1)
    gx=sx+.86
    box(gx,0,.94,.12,4.8,.1,honey,.02)
    for k in range(17):
        rod((gx,-2.3+k*.2875,.07),(gx,-2.3+k*.2875,.92),.026,iron,5)
    # Hall wall with two doors, divider, bedroom wall.
    wall_y(-4.7,-6.15,-4.05)
    wall_y(-4.7,-2.6,2.6)
    wall_y(-4.7,4.15,6.15)
    wall_x(-4.62,8.1,-1.2)
    wall_y(2.5,-1.12,2.6)
    wall_y(2.5,4.15,6.15)
    # Chimney breast warms both flats.
    for j in range(7):
        for s in (-1,1):
            box(7.62,-.1+s*.38,.2+j*.3,.92,.74,.285,tint(r.choice(['93483a','a65642','7f3c33']),r.uniform(.9,1.1)),.025)
    box(7.6,-.1,2.18,1.05,1.65,.14,'d6bd97',.03)
    runner(-5.45,0,.075,.95,7.6,navy)
    arm(-4.7,-2.75,2.0,-.42,0)
    arm(-4.7,2.6,2.0,-.42,0)
    # Hall: cloaks and boots by the front light.
    box(-6.6,5.85,.42,2.2,.42,.08,honey,.02)
    for s in (-1,1):
        box(-6.6+s*.95,5.85,.22,.09,.36,.36,oak)
        for t in (-1,1):
            box(-6.6+s*.4+t*.1,5.85,.16,.13,.3,.18,leather,.04)
    chest(-7.45,-5.75,1.1,0,gules)

    # Master's living room.
    runner(-1.2,1.35,.075,2.7,1.9,'35586b')
    with place((-1.2,1.35,0)):
        table(0,0,1.7,1.05)
        box(0,0,.93,.5,1.1,.02,gules)
        for s in (-1,1):
            box(0,s*.5,.945,.5,.06,.012,gold)
        rod((0,0,.94),(0,0,1.0),.2,brass,12,.24)
        for q in range(5):
            bead(.1*cos(q*1.257),.1*sin(q*1.257),1.05,.075,[scarlet,'e8a02f',vert][q%3],1,7)
        for s in (-1,1):
            for t in (-1,1):
                rod((s*.55,t*.28,.92),(s*.55,t*.28,.945),.14,cream,12)
                rod((s*.55,t*.28,.945),(s*.55,t*.28,.95),.09,azure,10)
            rod((s*.33,.0,.92),(s*.33,.0,1.07),.045,pale,7,.055)
    chair(-2.4,1.35,-pi/2)
    chair(0,1.35,pi/2)
    chair(-1.55,.45,0,vert)
    chair(-.85,.45,0,vert)
    # Tiled stove, dresser and washing stand on the divider.
    with place((-3.4,-.62,0)):
        box(0,0,.14,1.5,.94,.24,'9c8d82',.03)
        for z in range(3):
            for k in range(5):
                box((k-2)*.28,0,.4+z*.27,.27,.8,.258,tint([azure,'eddcae'][(k+z)%2],r.uniform(.9,1.08)),.018)
        box(0,0,1.1,1.52,.92,.1,iron,.02)
        box(.35,-.12,1.62,.62,.56,1.0,tint(azure,.95),.03)
        box(.35,-.12,2.14,.74,.68,.1,'eddcae',.02)
        shield(.35,.18,1.7,.2,2)
        box(-.05,.41,.46,.5,.04,.34,ink)
        with glow():
            box(-.05,.43,.4,.36,.02,.16,fire[1])
        rod((-.4,.05,1.15),(-.4,.05,1.36),.19,brass,12,.21)
        rod((-.4,.05,1.355),(-.4,.05,1.37),.17,'c65a33',12)
    shelf(1.35,-.88,1.7,1.7,3)
    for j in range(3):
        for k in range(4):
            u=.73+k*.41
            if (j+k)%2:
                with place((u,-.82,.2+j*.54)):
                    loft([[(.15*cos(q*pi/5),.03,.16+.15*sin(q*pi/5)) for q in range(10)],[(.15*cos(q*pi/5),0,.16+.15*sin(q*pi/5)) for q in range(10)]],[azure,cream,gules][j])
            else:
                rod((u,-.82,.19+j*.54),(u,-.82,.42+j*.54),.09,[vert,brass,'e8a02f'][j],9,.06)
    with place((-1.5,-1.1,0)):
        # Ancestral sword on the wall between stove and dresser.
        shield(0,0,1.55,.3,0)
        for s in (-1,1):
            beam(s*.5,.09,1.05,-s*.42,.09,2.0,.06,pale)
            bead(s*.54,.1,1.0,.06,gold)
    box(-1.45,-.72,.42,1.5,.55,.08,honey,.02)
    for s in (-1,1):
        box(-1.45+s*.6,-.72,.21,.09,.46,.4,oak)
    box(-1.45,-.72,.5,1.4,.48,.09,gules,.04)
    runner(-1.1,3.35,.075,4.6,.95,vert)
    # Play corner and the wife's writing desk at the street windows.
    with place((-.2,5.45,0)):
        table(0,0,1.9,.85)
        box(-.4,0,.93,.42,.32,.012,cream,0,(0,0,.1))
        box(.15,.05,.96,.36,.26,.07,navy,.01)
        box(.17,.05,1.03,.32,.24,.06,gules,.01)
        rod((.68,.1,.92),(.68,.1,1.05),.05,ink,7)
        rod((.68,.1,1.03),(.8,.12,1.34),.012,cream,4,.03)
    chair(-.3,4.72,0,azure)
    with place((-3.6,5.2,0),.5):
        # Toy destrier on wheels with a tiny shield.
        for s in (-1,1):
            for t in (-1,1):
                rod((s*.28,t*.16,.13),(s*.28,t*.2,.13),.1,gules,9)
                rod((s*.24,t*.1,.14),(s*.2,t*.08,.42),.04,cream,6)
        box(0,0,.13,.8,.32,.05,oak)
        rod((-.27,0,.5),(.25,0,.52),.14,cream,8)
        rod((.2,0,.55),(.42,0,.86),.1,cream,8,.075)
        rod((.36,0,.86),(.6,0,.76),.075,cream,8,.05)
        for k in range(4):
            bead(.2+.06*k,0,.72+.07*k,.05,gules,1,5)
        box(-.02,0,.58,.3,.32,.1,azure,.03)
    for k in range(3):
        box(-2.65+.27*k,5.75-.1*(k%2),.18,.23,.23,.23,[gules,'e8a02f',azure][k],.02,(0,0,.3*k))
    pot(1.95,5.6,.07,.36)
    bouquet(1.95,5.6,.68,.42,22)
    arm(2.5,2.6,2.0,-.42,0)

    # Bedroom: parents and two children.
    runner(5.4,2.55,.075,3.4,1.3,gules)
    bed(4.9,.12,1.85,2.25,gules,0,gold,0)
    for s in (-1,1):
        box(4.9+s*1.25,-.7,.33,.5,.45,.56,oak,.02)
    rod((3.65,-.7,.61),(3.65,-.7,.83),.05,brass,7)
    with glow():
        rod((3.65,-.7,.83),(3.65,-.7,.95),.035,glass,6,.005)
    rod((6.15,-.7,.61),(6.15,-.7,.8),.09,azure,9,.06)
    bouquet(6.15,-.7,.8,.16,7)
    bed(7.45,4.95,.98,1.9,azure,pi,'eddcae',3)
    bed(5.6,4.95,.98,1.9,vert,pi,gold,6)
    # Wooden sword and a child's shield between the beds.
    with place((6.52,5.95,0),pi):
        shield(0,0,.55,.26,10)
    with place((3.1,5.45,0),-pi/2):
        box(0,0,1.0,1.2,.6,1.9,navy,.03)
        for s in (-1,1):
            box(s*.29,.31,1.02,.52,.05,1.6,tint(navy,1.25),.012)
            for z in (.6,1.4):
                box(s*.29,.34,z,.24,.03,.24,gold,0,(0,pi/4,0))
        box(0,0,1.98,1.32,.72,.1,gold,.02)
        for k in range(3):
            box((k-1)*.36,0,2.12,.33,.4,.18,[cream,gules,vert][k],.05)
    chest(7.55,1.55,1.1,pi/2,vert)
    arm(2.5,4.1,2.0,.42,0)

    # Room of the three journeymen.
    runner(1.6,-3.2,.075,8.6,.9,'5b3a56')
    for k,x in enumerate((1.2,3.6,6.0)):
        bed(x,-5.05,1.0,2.0,[gules,'d0a043',azure][k],0,[gold,gules,cream][k],k*3+1)
        chest(x+1.18,-5.75,.85,0,[navy,vert,gules][k])
    with place((-1.9,-5.0,0)):
        table(0,0,1.6,1.0)
        rod((-.35,.1,.92),(-.35,.1,1.1),.07,honey,8)
        rod((.45,-.2,.92),(.45,-.2,1.1),.07,honey,8)
        box(0,.05,.935,.55,.55,.03,cream,.005)
        for i in range(4):
            for j in range(4):
                if (i+j)%2:
                    box((i-1.5)*.13,.05+(j-1.5)*.13,.955,.13,.13,.012,gules)
        for i in range(5):
            bead(-.2+.13*(i%4),-.1+.13*(i%3),1.0,.04,[ink,pale][i%2],1.2,6)
        rod((.55,.28,.92),(.55,.28,1.02),.15,vert,10,.18)
    chair(-1.9,-5.75,0,navy)
    chair(-3.05,-5.0,-pi/2,navy)
    chair(-.75,-5.0,pi/2,navy)
    # Practice weapons on the divider.
    with place((2.6,-1.42,0),pi):
        for s in (-1,1):
            box(s*1.35,0,.95,.11,.2,1.8,wood)
        for z in (.35,1.3):
            box(0,.03,z,2.8,.14,.1,honey,.012)
        for k in range(8):
            u=-1.1+k*.31
            sword(u,.13,.4,.9,['c9955a','d8a86c'][k%2],[gules,navy][k%2],.05)
    armour(5.35,-1.95,pi,'6e7f8c',brass,[azure,cream],.07)
    with place((-2.6,-1.62,0),pi):
        table(0,0,2.2,.7)
        for k in range(4):
            box(-.75+k*.4,0,.97,.3,.26,.1+.05*(k%2),[gules,cream,vert,azure][k],.03)
        rod((.95,0,.92),(.95,0,1.02),.17,brass,12,.22)
    with place((7.7,-2.6,0),pi/2):
        for s in (-1,1):
            box(s*.6,0,.6,.08,.08,1.2,oak)
        rod((-.7,0,1.18),(.7,0,1.18),.035,honey,6)
        for k in range(3):
            box((k-1)*.4,0,.88,.34,.12,.6,[cream,gules,navy][k],.03)
    arm(.4,-1.2,2.0,0,-.42)

# ------------------------------------------------------------ yard
kit.section='Yard'
def flags(x0,x1,y0,y1,colors,z=.045,step=.5):
    n=max(1,round((y1-y0)/step))
    h=(y1-y0)/n
    for j in range(n):
        x=x0
        while x1-x>.05:
            w=min(x1-x,r.uniform(.6,1.15))
            if x1-x-w<.3:
                w=x1-x
            box(x+w/2,y0+(j+.5)*h,z,w-.014,h-.014,.1,tint(r.choice(colors),r.uniform(.86,1.1)))
            x+=w
flags(-9.3,16.95,D+.02,8.55,['9c8d86','8b7d7b','aa9a8c','7f7577'])
flags(-9.3,-8.45,-7.5,D,['9c8d86','8b7d7b','aa9a8c'],.035)
flags(-8.4,8.45,-7.5,-6.5,['9c8d86','8b7d7b','aa9a8c'],.035)
flags(8.45,16.95,-6.35,D,['b89a72','a98a64','c2a57d'],.03,.6)
YX,YY=12.9,.55
# Sparring ring: pale sand, stones and a painted lozenge.
rod((YX,YY,.06),(YX,YY,.1),2.75,'d9bd86',28)
for k in range(28):
    a=k*pi/14
    box(YX+2.8*cos(a),YY+2.8*sin(a),.11,.3,.6,.15,[gules,'e2cda6'][k%2],.03,(0,0,a))
for a,b in [((0,1.5),(1.5,0)),((1.5,0),(0,-1.5)),((0,-1.5),(-1.5,0)),((-1.5,0),(0,1.5))]:
    beam(YX+a[0],YY+a[1],.1,YX+b[0],YY+b[1],.1,.05,'8a4038')

def dummy(x,y,a,i):
    with place((x,y,.05),a):
        for q in (0,pi/2):
            box(0,0,.08,1.0,.14,.12,wood,.015,(0,0,q+.78))
        rod((0,0,.08),(0,0,1.9),.075,oak,8)
        rod((-.72,0,1.42),(.72,0,1.42),.06,oak,8)
        loft([ring(u,w,v,12) for v,u,w in [(.72,.2,.17),(.9,.3,.24),(1.3,.33,.25),(1.5,.2,.17)]],'d8b25e')
        for z in (.8,1.05,1.32):
            loft([ring(.33 if z>1 else .26,.26 if z>1 else .21,z+h,12) for h in (0,.05)],leather)
        for s in (-1,1):
            rod((s*.3,0,1.42),(s*.6,0,1.42),.12,'d8b25e',8,.1)
            for k in range(5):
                rod((s*.6,0,1.42),(s*.78,.07*cos(k*1.26),1.42+.07*sin(k*1.26)),.02,'e6c878',4)
        with place((.72,.1,0)):
            shield(0,0,1.36,.33,i)
        if i%2:
            cuirass(0,0,.76,1.06,steel,brass)
            with place((0,0,1.54)):
                helm(.22,10,'6e7f8c',brass)
            tuft(0,-.03,2.0,.34,[gules,gold])
        else:
            bead(0,0,1.76,.2,'d8b25e',1.05,9)
            loft([ring(t,t,h,12) for h,t in [(1.86,.36),(1.9,.35),(1.95,.2),(2.08,.17),(2.12,.06)]],iron)
        # Cuts and a blade stuck in the straw.
        for z in (.95,1.2):
            rod((-.12,.255,z),(.14,.27,z+.1),.012,ink,4)
dummy(YX-1.15,YY-.9,.35,2)
dummy(YX+1.25,YY-.75,-.3,5)
# Target against the rear fence.
with place((14.9,-5.3,0)):
    for s in (-1,1):
        beam(s*.75,.15,.08,s*.3,0,2.1,.11,oak)
    beam(0,-.75,.08,0,0,1.95,.11,oak)
    for t,c,y in [(.82,'d8b25e',.0),(.78,cream,.12),(.6,azure,.14),(.42,gules,.16),(.22,gold,.18)]:
        rod((0,y-.1,1.25),(0,y+.06,1.25),t,c,20)
    for x,z in [(.1,1.32),(-.3,1.1),(.42,1.5)]:
        rod((x,.2,z),(x+.04,.85,z+.07),.016,honey,5)
        box(x+.04,.82,z+.07,.12,.14,.02,scarlet)
        box(x+.04,.82,z+.07,.02,.14,.12,scarlet)
# Rack of shafts by the fence, quench barrel and grind bucket near the wall.
with place((16.3,3.9,0),pi/2):
    for s in (-1,1):
        box(s*1.35,0,.8,.13,.16,1.55,oak,.015)
        box(s*1.35,0,.12,.15,.7,.13,wood)
    for z in (.35,1.45):
        box(0,0,z,2.8,.14,.11,honey,.015)
    for k in range(9):
        halberd(-1.15+k*.288,.11,.12,2.2+.16*(k%3),k,[honey,gules,honey,navy][k%4])
barrel(9.2,2.7,.46,.95,'3f7886')
rod((9.1,2.6,.8),(9.3,2.35,1.75),.022,iron,5)
rod((9.35,2.75,.85),(9.55,2.95,1.6),.02,pale,4)
barrel(9.15,3.75,.33,.75)
# Woodpile under a lean-to with a shingled roof.
with place((9.35,-3.7,0)):
    for y in (-1.55,1.55):
        box(.55,y,.95,.13,.13,1.85,oak)
        box(-.6,y,1.15,.13,.13,2.25,oak)
        beam(-.7,y,2.3,.95,y,1.78,.12)
    for j in range(6):
        for k in range(15-(j%2)):
            y=(k-(14-(j%2))/2)*.2
            rod((-.55,y,.17+j*.175),(.45,y,.17+j*.175),.09,r.choice([oak,'9a6743','75472d']),6)
            rod((.45,y,.17+j*.175),(.462,y,.17+j*.175),.07,r.choice(['d8a86c','c9955a']),6)
    for j in range(4):
        for k in range(8):
            box(-.5+j*.42,(k-3.5)*.44,2.33-j*.133,.46,.43,.06,tint(r.choice(wines),r.uniform(.9,1.1)),0,(0,.305,0))
stump(10.9,-4.6,.36,.5)
rod((10.75,-4.6,.55),(11.35,-4.6,1.05),.03,honey,6)
poly_xz([(10.6,.5),(10.85,.48),(10.9,.68),(10.68,.72)],-4.6,.07,steel)
# Fence with spear pales and a gate towards the lane.
def fence(x0,y0,x1,y1):
    v=Vector((x1-x0,y1-y0,0))
    with place(((x0+x1)/2,(y0+y1)/2,0),atan2(v.y,v.x)):
        l=v.length
        n=max(1,round(l/2.0))
        for k in range(n+1):
            box(-l/2+k*l/n,0,.62,.17,.17,1.2,wood,.018)
            bead(-l/2+k*l/n,0,1.3,.1,pale,1,7)
        for z in (.38,.92):
            box(0,0,z,l,.09,.1,oak)
        m=round(l/.27)
        for k in range(m):
            u=-l/2+(k+.5)*l/m
            box(u,.06,.62,.1,.05,1.0,tint(gules if k%4==0 else honey,r.uniform(.9,1.1)))
            poly_xz([(u-.05,1.12),(u+.05,1.12),(u,1.26)],.06,.05,gold if k%4==0 else honey)
fence(9.0,7.7,10.6,7.7)
fence(12.6,7.7,16.8,7.7)
fence(16.8,7.7,16.8,-6.25)
fence(16.8,-6.25,8.7,-6.25)
for x in (10.6,12.6):
    box(x,7.7,1.5,.22,.22,2.95,oak,.02)
    rod((x,7.7,2.97),(x,7.7,3.35),.11,brass,6,.004)
    with place((x,7.7,0)):
        shield(0,.12,1.75,.3,7 if x<11 else 9)
beam(10.6,7.7,2.8,12.6,7.7,2.8,.15)
lantern(11.6,7.7,2.22)
# Pennants on a line over the ring.
for x,y in [(9.0,6.0),(16.5,-3.2)]:
    rod((x,y,.05),(x,y,3.4),.065,oak,7,.045)
    bead(x,y,3.45,.1,gold)
pts=[Vector((9.0,6.0,3.3)).lerp(Vector((16.5,-3.2,3.3)),k/16)-Vector((0,0,.9*(1-((k-8)/8)**2)*.6)) for k in range(17)]
line(pts,.014,'cea465',4)
for k,p in enumerate(pts[1:-1]):
    c=[gules,gold,azure,cream,vert][k%5]
    a=atan2(-9.2,7.5)
    with place((p.x,p.y,0),a):
        poly_xz([(-.2,p.z),(0,p.z-.46),(.2,p.z)],0,.02,c)
# Bench, water butt and tub for those who wait their turn.
with place((15.6,6.6,0)):
    box(0,0,.48,1.7,.42,.09,honey,.02)
    for s in (-1,1):
        box(s*.65,0,.25,.1,.36,.42,oak)
    with place((-.4,0,.52)):
        helm(.19,10,pale,gules)
    box(.35,0,.56,.5,.34,.08,navy,.03)
pot(13.3,6.9,.07,.45)
bouquet(13.3,6.9,.85,.48,26)
# Rear: scrap plates and a ladder of blanks.
for k in range(4):
    box(-5.5+k*.33,-7.05,.45+.04*(k%2),.5,.05,.75,[steel,'8a4a30',iron,'6e7f8c'][k],0,(.25,.2*(k-1.5),0))
barrel(3.0,-7.0,.34,.8)
kit.export('armoury.blend','armoury.glb')
