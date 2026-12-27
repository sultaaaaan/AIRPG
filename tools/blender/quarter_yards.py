"""Shared courts, lanes and greenery between the houses of the weavers' quarter.
Run headless in Blender 4.2 LTS. X east, Y south, Z up, origin V3 1768 / 1296 at ground level.
Collision boxes of scripts/world/houses/quarter_yards.gd follow the calls of body().
"""
from pathlib import Path
from math import sin, cos, pi, hypot, atan2
import json, os, sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import building_parts as kit
from building_parts import box, rod, line, bead, beam, loft, mesh, place, tint, pot, lantern, bouquet, stool
from building_parts import wood, oak, honey, ink, brass, gold, cream, blue, sea, red, wine, leaves
from mathutils import Vector

kit.begin(4096)
r=kit.r
WEST,SOUTH,EAST,NORTH=-72,45.5,116,-48

# ---------------------------------------------------------------- plan
HOUSES=[
    [(67.15,-25.92),(37.25,-28.27),(38.85,-48.68),(68.75,-46.33)],
    [(-17.55,-29.6),(-17.55,-12.8),(-30.45,-12.8),(-30.45,-29.6)],
    [(-52.04,-25),(-51.56,-11.8),(-62.36,-11.4),(-62.84,-24.6)],
    [(88.63,-26.34),(86.55,-9.66),(73.77,-11.26),(75.85,-27.94)],
    [(96.55,-8.6),(96.55,-25.4),(109.45,-25.4),(109.45,-8.6)],
    [(44.2,-4.67),(31,-3.93),(30.4,-14.73),(43.6,-15.47)],
    [(27.83,2.89),(44.35,5.99),(41.97,18.71),(25.45,15.61)],
    [(-81.29,27.8),(-81.81,11),(-68.91,10.6),(-68.39,27.4)],
    [(-20.37,28.34),(-18.81,11.66),(-6.03,12.86),(-7.59,29.54)],
    [(-45.3,29.1),(-45.3,15.9),(-34.5,15.9),(-34.5,29.1)],
    [(82.81,31.7),(83.79,18.5),(94.59,19.3),(93.61,32.5)],
    [(38.74,36.93),(22.23,33.79),(24.66,21.07),(41.17,24.21)],
    [(130,-36.5),(130,-15.5),(115,-15.5),(115,-36.5)],
    [(127.74,28.38),(114.66,27.41),(115.46,16.62),(128.54,17.59)]]
TAKEN=[
    [(68.77,-25.47),(24.7,-28.92),(26.67,-54),(70.73,-50.54)],
    [(-15.9,-30),(-15.9,-12.35),(-34.95,-12.35),(-34.95,-30)],
    [(-17.3,-12.35),(-17.3,-3.9),(-29.95,-3.9),(-29.95,-12.35)],
    [(-43.54,-27.51),(-42.88,-9.92),(-64.27,-9.13),(-64.92,-26.72)],
    [(92.19,-26.9),(89.91,-8.64),(70.66,-11.05),(72.94,-29.31)],
    [(85.24,-9.22),(84.9,-6.45),(73.29,-7.9),(73.63,-10.68)],
    [(95.4,0),(95.4,-26.4),(111.4,-26.4),(111.4,0)],
    [(45.36,-1.54),(29.89,-.68),(28.91,-18.31),(44.39,-19.17)],
    [(27.06,1.6),(53.01,6.46),(50.02,22.39),(24.08,17.52)],
    [(-84.21,28.74),(-84.78,10.45),(-65.44,9.84),(-64.87,28.13)],
    [(-84.78,10.45),(-85.04,2.15),(-69.2,1.66),(-68.94,9.95)],
    [(-21.87,32.89),(-19.39,6.48),(2.11,8.5),(-.36,34.91)],
    [(-45.66,31.4),(-45.66,13.19),(-18.91,13.19),(-18.91,31.4)],
    [(78.31,43.94),(80.36,16.24),(101.89,17.84),(99.84,45.53)],
    [(37.94,46.48),(19.47,42.96),(24.08,18.79),(42.54,22.31)],
    # Working yards of houses 20 and 19, which reach south of their survey plots.
    [(-49.1,29.2),(-36.7,29.2),(-36.7,41.6),(-49.1,41.6)],
    [(-24.1,28.6),(-12,29.7),(-11.1,41.3),(-23.2,40.2)]]
DOORS=[(53.8,-47.5),(-30.4,-21.2),(-62.6,-18),(74.8,-19.6),(109.4,-17),(115,-26),(37,-15.1),(33.7,17.2),
    (-68.7,19),(-6.8,21.2),(-34.5,22.5),(94.1,25.9),(32.9,22.7)]

def area(p):
    return sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(p,p[1:]+p[:1]))/2
def ccw(p):
    return list(p) if area(p)>0 else list(p)[::-1]
def half(p,a,b,keep):
    # The part of a convex polygon to the left (keep=1) or right (keep=-1) of a line.
    out=[]
    f=lambda q:keep*((b[0]-a[0])*(q[1]-a[1])-(b[1]-a[1])*(q[0]-a[0]))
    for q,s in zip(p,p[1:]+p[:1]):
        u,v=f(q),f(s)
        if u>=0:
            out.append(q)
        if u*v<0:
            t=u/(u-v)
            out.append((q[0]+(s[0]-q[0])*t,q[1]+(s[1]-q[1])*t))
    return out
def apart(p,q):
    return (max(a[0] for a in p)<=min(a[0] for a in q) or max(a[0] for a in q)<=min(a[0] for a in p)
        or max(a[1] for a in p)<=min(a[1] for a in q) or max(a[1] for a in q)<=min(a[1] for a in p))
def minus(p,holes,least=.012):
    todo=[ccw(p)]
    for q in holes:
        rest=[]
        for piece in todo:
            if apart(piece,q):
                rest.append(piece)
                continue
            for a,b in zip(q,q[1:]+q[:1]):
                out=half(piece,a,b,-1)
                if len(out)>2 and area(out)>least:
                    rest.append(out)
                piece=half(piece,a,b,1)
                if len(piece)<3:
                    break
        todo=rest
    return todo
def within(p,q):
    for a,b in zip(q,q[1:]+q[:1]):
        p=half(p,a,b,1)
        if len(p)<3:
            return []
    return p
HOUSES=[ccw(p) for p in HOUSES]
TAKEN=[ccw(p) for p in TAKEN]
FIELD=ccw([(WEST,NORTH),(EAST,NORTH),(EAST,SOUTH),(WEST,SOUTH)])
def strip(a,b,w,extra=0):
    L=hypot(b[0]-a[0],b[1]-a[1])
    u=((b[0]-a[0])/L,(b[1]-a[1])/L)
    f=lambda s,t:(a[0]+u[0]*s-u[1]*t,a[1]+u[1]*s+u[0]*t)
    return f,L,ccw([f(-extra,-w/2),f(L+extra,-w/2),f(L+extra,w/2),f(-extra,w/2)])

def sec(x):
    kit.section='West' if x<-2 else ('East' if x>66 else 'Centre')
def raw(points,polys,colors):
    # Shared vertices with their own pigments, for soft ground.
    vs,fs,cs=kit.parts.setdefault(kit.section,([],[],[]))
    i=len(vs)
    for p,c in zip(points,colors):
        vs.append((p[0],-p[1],p[2]))
        cs.extend((*c,1))
    fs.extend([i+j for j in reversed(q)] for q in polys)
def slab(p,top,c,low=.05):
    n=len(p)
    sec(sum(q[0] for q in p)/n)
    mesh([(x,y,low) for x,y in p]+[(x,y,top) for x,y in p],
        [list(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],c,False)
def sheet(p,z,c):
    sec(sum(q[0] for q in p)/len(p))
    raw([(*q,z) for q in p],[list(range(len(p)))],[tint(c,1)]*len(p))
def noise(x,y,seed=0):
    def h(i,j):
        v=sin(i*127.1+j*311.7+seed*74.7)*43758.5453
        return v-int(v//1)
    i,j=int(x//1),int(y//1)
    u,v=x-i,y-j
    u,v=u*u*(3-2*u),v*v*(3-2*v)
    return (h(i,j)*(1-u)+h(i+1,j)*u)*(1-v)+(h(i,j+1)*(1-u)+h(i+1,j+1)*u)*v

# ---------------------------------------------------------------- collisions and self check
bodies=[]
corridors=[]
def body(x,y,w,d,h,angle=0,z=0):
    p=kit.transform @ Vector((x,y,z+h/2))
    a=kit.transform.to_euler().z+angle
    bodies.append([round(p.x,2),round(p.z,2),round(p.y,2),round(w,2),round(h,2),round(d,2),round(-a,3)])

# ---------------------------------------------------------------- ground
def ground():
    bare=(.333,.475,.369)
    greens=[tint(c,1) for c in ('6f8c4b','86a053','5d7f4b','a0a95b')]
    step=2
    def color(x,y):
        n=noise(x/9,y/9)
        m=noise(x/3.1,y/3.1,3)
        q=noise(x/19,y/19,7)
        c=[greens[0][k]*(1-n)+greens[1][k]*n for k in range(3)]
        c=[c[k]*(1-.6*m)+greens[2][k]*.6*m for k in range(3)]
        f=max(0,q-.62)*1.9
        c=[c[k]*(1-f)+greens[3][k]*f for k in range(3)]
        e=min(x-WEST,EAST-x,(SOUTH-y),(y-NORTH)*2)/5
        e=max(0,min(1,e))
        return [bare[k]*(1-e)+c[k]*e for k in range(3)]
    nx,ny=round((EAST-WEST)/step),round((SOUTH-NORTH)/step)
    for i in range(nx):
        for j in range(ny):
            x0,x1=[WEST+(EAST-WEST)*k/nx for k in (i,i+1)]
            y0,y1=[NORTH+(SOUTH-NORTH)*k/ny for k in (j,j+1)]
            for p in minus([(x0,y0),(x1,y0),(x1,y1),(x0,y1)],HOUSES,.0001):
                sec((x0+x1)/2)
                raw([(*q,.02) for q in p],[list(range(len(p)))],[color(*q) for q in p])
ground()

# ---------------------------------------------------------------- paving
greys=['9b9187','a99d8f','8c8580','b3a795','96897c']
warm=['b59a7c','c3a685','a88a70','b8906f','cbb08d']
rosy=['a8715a','b98367','98634f','bd8d6c','a47a62']
cool=['80868d','929598','747b85','a09f9b','8a8f8b']
ROADS=[ # start, end, width, style, colours
    ((5,-60),(-4,54),6,'street',greys),
    ((-67.7,-49.9),(-63.5,54),4,'fan',warm),
    ((62.6,54),(75,-54.3),4,'fan',cool),
    ((152,15.2),(67.7,9.8),4,'setts',warm),
    ((1.5,-15.9),(71,-19.7),2,'herring',rosy),
    ((-.8,13.3),(65.8,26.3),2,'flags',warm),
    ((1,-9.3),(-65.8,-3.8),2,'cobble',greys),
    ((-33.3,-6.4),(-33,-54.7),2,'mossy',cool),
    ((-31.7,-6.6),(-31.7,54),2,'mossy',greys),
    ((112.1,-51.3),(112.3,12.7),2,'cobble',cool),
    ((94.8,54),(97.9,11.7),2,'flags',greys),
    # The way round the yard of the smithy.
    ((-37.6,-7.2),(-37.6,-1.4),2,'detour',rosy),
    ((-38.6,-2.4),(-12.4,-2.4),2,'detour',rosy),
    ((-13.4,-1.4),(-13.4,-9),2,'detour',rosy)]
RECTS=[strip(a,b,w)[2] for a,b,w,_,_ in ROADS]
paths=[]
def inset(p,g):
    # Shrink towards the middle, which is enough for near-square stones.
    x=sum(q[0] for q in p)/len(p)
    y=sum(q[1] for q in p)/len(p)
    return [(q[0]+(x-q[0])*min(.4,g/max(.05,abs(q[0]-x))),q[1]+(y-q[1])*min(.4,g/max(.05,abs(q[1]-y)))) for q in p]
def pave(k):
    a,b,w,style,palette=ROADS[k]
    f,L,rect=strip(a,b,w)
    holes=TAKEN+RECTS[:k]
    n=max(1,round(L/8))
    for i in range(n):
        q=ccw([f(L*i/n,-w/2),f(L*(i+1)/n,-w/2),f(L*(i+1)/n,w/2),f(L*i/n,w/2)])
        for p in minus(q,holes):
            p=within(p,FIELD)
            if p:
                sheet(p,.064,'5f7345' if style=='mossy' else '6d5f55')
    def stone(p,c,top=.088,g=.018,wob=.008):
        p=[f(*q) for q in inset(p,g)]
        if not all(WEST<q[0]<EAST and NORTH<q[1]<SOUTH for q in p):
            return
        for piece in minus(p,holes,.02):
            slab(piece,top+r.uniform(-wob,wob),tint(c,r.uniform(.88,1.09)))
    edge=w/2-(.24 if w>2 else .16)
    # Kerb and, on wider roads, a sunken gutter with an iron grate now and then.
    others=[q for i,q in enumerate(RECTS) if i!=k]
    if style!='mossy':
        for s in (-1,1):
            t=0
            while t<L:
                d=min(L-t,r.uniform(.85,1.35))+.001
                p=[f(*q) for q in inset([(t,s*edge),(t+d,s*edge),(t+d,s*w/2),(t,s*w/2)],.014)]
                if all(WEST<q[0]<EAST and NORTH<q[1]<SOUTH for q in p):
                    for piece in minus(p,TAKEN+others+[c[2] for c in paths],.03):
                        slab(piece,.118,tint(r.choice(palette),r.uniform(1.02,1.16)))
                t+=d
    if w>2:
        for s in (-1,1):
            t=0
            while t<L:
                d=.62
                lo,hi=sorted((s*edge,s*(edge-.26)))
                stone([(t,lo),(t+d,lo),(t+d,hi),(t,hi)],'6f6a68',.072,.016,.002)
                t+=d
            for j in range(int(L/14)):
                t=5+j*14+s*2
                x,y=f(t,s*(edge-.13))
                if WEST<x<EAST and NORTH<y<SOUTH and not any(within([(x-.3,y-.3),(x+.3,y-.3),(x+.3,y+.3),(x-.3,y+.3)],q) for q in holes):
                    sec(x)
                    with place((x,y,0),atan2(b[1]-a[1],b[0]-a[0])):
                        for m in range(5):
                            box((m-2)*.1,0,.085,.045,.24,.03,ink)
                        for m in (-1,1):
                            box(0,m*.12,.087,.5,.035,.034,ink)
        edge-=.26
    if style=='herring':
        s=.3
        for i in range(int(L/s)+4):
            for j in range(-8,9):
                # Pairs of upright and lying bricks step diagonally.
                m=(i-j)%4
                x,y=i*s-.6,j*s
                p=[(x,y),(x+2*s,y),(x+2*s,y+s),(x,y+s)] if m==0 else [(x,y),(x+s,y),(x+s,y+2*s),(x,y+2*s)] if m==2 else None
                if p:
                    p=within(ccw(p),[(0,-edge),(L,-edge),(L,edge),(0,edge)])
                    if p and area(p)>.01:
                        stone(p,r.choice(palette),.086,.012,.005)
        return
    t=0
    row=0
    while t<L:
        if style=='street':
            d=.72
            # Two smooth cart tracks between smaller setts.
            cuts=[-edge,-1.75,-.95,-.32,.32,.95,1.75,edge]
            for j in range(7):
                y0,y1=cuts[j],cuts[j+1]
                if j in (1,2,4,5) and j%3!=2:
                    if row%2==0:
                        stone([(t,y0),(t+2*d,y0),(t+2*d,y1),(t,y1)],r.choice(['b7aa98','c2b29c','aba091']),.094)
                else:
                    off=(j%2)*.3
                    stone([(t+off,y0),(t+off+d,y0),(t+off+d,y1),(t+off,y1)],r.choice(palette))
        elif style in ('fan','setts'):
            d=.6 if style=='fan' else .68
            n=6 if style=='fan' else 5
            bow=.42 if style=='fan' else 0
            for j in range(n):
                y0,y1=[-edge+2*edge*m/n for m in (j,j+1)]
                g=[t-bow*(y/edge)**2 for y in (y0,y1)]
                off=(j%2)*.3 if style=='setts' else 0
                stone([(g[0]+off,y0),(g[0]+d+off,y0),(g[1]+d+off,y1),(g[1]+off,y1)],
                    r.choice(palette) if row%9 else 'd2bd97')
        elif style=='cobble':
            d=.46
            n=4
            for j in range(n):
                def grid(i,m):
                    e=0 if m in (0,n) else .09
                    return (i*d+.08*sin(i*7.1+m*13.7),-edge+2*edge*m/n+e*sin(i*5.3+m*3.1))
                stone([grid(row,j),grid(row+1,j),grid(row+1,j+1),grid(row,j+1)],r.choice(palette),.09,.026,.012)
        elif style=='mossy':
            d=r.uniform(.72,1.02)
            c=r.uniform(-.35,.35)
            for y0,y1 in ((-.98,c),(c,.98)):
                j=[r.uniform(-.07,.07) for _ in range(4)]
                stone([(t+j[0],y0+.04),(t+d+j[1],y0+.07+j[0]),(t+d+j[2],y1),(t+j[3],y1+j[1])],r.choice(palette),.09,.06,.01)
        else:
            d=r.uniform(.55,.8) if style=='flags' else .56
            cuts=[-edge,r.uniform(-.45,-.15),r.uniform(.2,.5),edge] if row%2 else [-edge,r.uniform(-.1,.2),edge]
            if style=='detour':
                cuts=[-edge,0,edge] if row%2 else [-edge,-edge*.5,edge*.5,edge]
            for y0,y1 in zip(cuts,cuts[1:]):
                stone([(t,y0),(t+d,y0),(t+d,y1),(t,y1)],r.choice(palette) if style!='detour' or row%6 else 'e0c08c')
        t+=d
        row+=1

def tuft(x,y,h=.24,c=None,z=.02,n=4):
    sec(x)
    pts,fs,cs=[],[],[]
    low=tint(c or r.choice(['5b7a3d','6d8a45','7f9a4b','93ab55']),.86)
    for i in range(n):
        a=r.random()*2*pi
        w=.028+.03*r.random()
        u,v=x+.05*cos(a),y+.05*sin(a)
        k=len(pts)
        pts+=[(u-w*sin(a),v+w*cos(a),z),(u+w*sin(a),v-w*cos(a),z),(u+h*.45*cos(a),v+h*.45*sin(a),z+h*r.uniform(.7,1.1))]
        fs.append((k,k+1,k+2))
        cs+=[low,low,tuple(1.5*q for q in low)]
    raw(pts,fs,cs)

# Garden paths: trodden sand with irregular flagstones. They only touch lanes and plots.
SOIL=TAKEN+RECTS
def path(a,b,w=1.6,palette=warm,stones=True):
    corridors.append((a,b,w))
    paths.append(strip(a,b,w))
def draw_path(k):
    f,L,rect=paths[k]
    w=PATHS[k][2]
    palette=PATHS[k][3]
    z=.034+.0009*k
    n=max(1,round(L/3))
    pts=[]
    for i in range(n+1):
        for s in (-1,1):
            pts.append((L*i/n,s*(w/2+(.12*sin(i*2.7+s+k) if 0<i<n else 0))))
    for i in range(n):
        q=ccw([f(*pts[2*i]),f(*pts[2*i+2]),f(*pts[2*i+3]),f(*pts[2*i+1])])
        for p in minus(q,SOIL):
            sheet(p,z,'b79a70')
    t=.4
    side=0
    while t<L-.1:
        cols=2 if w>1.3 else 1
        for j in range(cols):
            y=(j-.5*(cols-1))*w*.46+r.uniform(-.06,.06)
            u=t+(j*.34)
            m=r.choice((5,6))
            ph=r.random()*6
            rad=.35*r.uniform(.86,1.1)
            p=[f(u+rad*1.12*cos(ph+2*pi*i/m)*r.uniform(.88,1.06),y+rad*sin(ph+2*pi*i/m)) for i in range(m)]
            if any(hypot(p[0][0]-c[0],p[0][1]-c[1])<c[2]+.4 for c in PLAZAS):
                continue
            q=minus(p,SOIL)
            if len(q)==1 and len(q[0])==m:
                slab(ccw(p),.078+r.uniform(-.008,.008),tint(r.choice(palette),r.uniform(.94,1.1)),.03)
        t+=.76
    for _ in range(int(L*1.5)):
        x,y=f(r.random()*L,r.choice((-1,1))*(w/2+r.uniform(-.04,.12)))
        if free(x,y,.1) and all(hypot(x-c[0],y-c[1])>c[2]+.1 for c in PLAZAS):
            tuft(x,y,.2)

PATHS=[]
def lane(a,b,w=1.6,palette=warm):
    PATHS.append((a,b,w,palette))
    path(a,b,w)
PLAZAS=[]
def plaza(x,y,rad,palette,inner=0,accent=None,ring=.56):
    PLAZAS.append((x,y,rad))
    sec(x)
    n=40
    raw([(x+rad*cos(2*pi*i/n),y+rad*sin(2*pi*i/n),.057) for i in range(n)],[list(range(n))],[tint('75675a',1)]*n)
    rings=max(1,round((rad-inner)/ring))
    for j in range(rings):
        a,b=[inner+(rad-inner)*q/rings for q in (j,j+1)]
        m=max(5,round(pi*(a+b)/.78))
        for i in range(m):
            ph=[2*pi*(i+q+j*.37)/m for q in (.025,.975)]
            p=[(x+q*cos(h),y+q*sin(h)) for q,h in ((b-.02,ph[0]),(b-.02,ph[1]),(a+.02,ph[1]),(a+.02,ph[0]))]
            c=accent if accent and j==rings-1 and i%2==0 else r.choice(palette)
            slab(ccw(p),(.102 if j==rings-1 else .088)+r.uniform(-.006,.006),tint(c,r.uniform(.92,1.08)))

def free(x,y,gap=.0,houses=True):
    q=[(x-gap-.01,y-gap-.01),(x+gap+.01,y-gap-.01),(x+gap+.01,y+gap+.01),(x-gap-.01,y+gap+.01)]
    if not (WEST+.5<x<EAST-.5 and NORTH+.5<y<SOUTH-.5):
        return False
    if any(not apart(q,h) and within(q,h) for h in TAKEN+RECTS):
        return False
    return True
KEEP=[(-61.5,39.8,-56,42),(-59.6,36,-57.6,40.8),(97,-34.4,110,-31),(76.8,-34.9,91.8,-31),(80.8,2.2,84.4,3.4),(70.2,41.8,75,42.8)]
def clear(x,y,gap=.2):
    # Free of lanes, plots, garden paths, small squares and furniture.
    if not free(x,y,gap) or any(within([(x-gap,y-gap),(x+gap,y-gap),(x+gap,y+gap),(x-gap,y+gap)],p[2]) for p in paths):
        return False
    if any(hypot(x-a,y-b)<c+gap for a,b,c in PLAZAS):
        return False
    if any(a-gap<x<c+gap and b-gap<y<d+gap for a,b,c,d in KEEP):
        return False
    return not any(abs(x-b[0])<b[3]/2+b[5]*.3+gap and abs(y-b[2])<b[5]/2+b[3]*.3+gap for b in bodies)

# ---------------------------------------------------------------- plants
def bush(x,y,size=.6,c=None,flower=None,solid=False):
    sec(kit.transform.translation.x+x)
    c=c or r.choice(leaves[:3])
    for k in range(4):
        a=k*2.1+r.random()
        d=size*(.0 if k==0 else .55)
        q=size*(.72 if k==0 else r.uniform(.42,.56))
        bead(x+d*cos(a),y+d*sin(a),.02+q*.86,q,tint(c,r.uniform(.86,1.16)),1.0 if k else 1.2,6 if k==0 else 5)
    if flower:
        for k in range(8):
            a=k*2.4
            d=size*(.25+.6*k/8)
            bloom(x+d*cos(a),y+d*sin(a),size*(1.45-.7*k/8),r.choice(flower),.085)
    if solid:
        body(x,y,size*1.4,size*1.4,1.0)
def bloom(x,y,z,c,s=.07):
    mesh([(x+s,y,z),(x,y+s,z),(x-s,y,z),(x,y-s,z),(x,y,z+s*.9),(x,y,z-s*.6)],
        [(0,1,4),(1,2,4),(2,3,4),(3,0,4),(1,0,5),(2,1,5),(3,2,5),(0,3,5)],c,False)
def flowers(x,y,rx,ry,n,colors):
    for _ in range(n):
        a=r.random()*2*pi
        d=r.random()**.5
        u,v=x+rx*d*cos(a),y+ry*d*sin(a)
        p=kit.transform @ Vector((u,v,0))
        h=r.uniform(.2,.4)
        tuft(p.x,p.y,h*.9,n=3)
        sec(p.x)
        bloom(u,v,h+.05,r.choice(colors),r.uniform(.055,.085))
def crown(x,y,z,rad,height,colors,n=15,sides=7):
    for i in range(n):
        v=1-2*(i+.5)/n
        a=i*2.39996
        q=(1-v*v)**.5
        s=rad*r.uniform(.42,.54)
        c=tint(r.choice(colors),.86+.2*(v+1)/2)
        bead(x+(rad-s*.6)*q*cos(a),y+(rad-s*.6)*q*sin(a),z+height*.5*(1+.78*v),s,c,.86,sides)
    bead(x,y,z+height*.5,rad*.72,colors[0],height/rad*.45,sides)
def trunk(x,y,h,t,c,lean=.1):
    rings=[]
    for z,f in ((0,1.65),(.22,1.12),(h*.5,.86),(h,.66)):
        rings.append([(x+lean*z/h+t*f*cos(2*pi*i/7),y+t*f*sin(2*pi*i/7),z) for i in range(7)])
    loft(rings,c)
    body(x,y,max(.5,t*2.2),max(.5,t*2.2),2)
def apple(x,y,scale=1,fruit='c0392f',tones=('5d7f3c','77944a','8da552')):
    sec(x)
    trunk(x,y,1.75*scale,.16*scale,'6b4733')
    for a in (0,2.1,4.2):
        rod((x,y,1.3*scale),(x+.8*scale*cos(a),y+.8*scale*sin(a),2.3*scale),.09*scale,'6b4733',5,.05)
    crown(x,y,1.75*scale,1.75*scale,2.2*scale,tones,13)
    for k in range(13):
        a=k*2.4
        v=-.2+k/13
        q=(1-v*v)**.5
        bloom(x+1.66*scale*q*cos(a),y+1.66*scale*q*sin(a),(2.9+v*1.12)*scale,fruit,.12 if fruit!='f6c9cf' else .16)
def plum(x,y,scale=1):
    apple(x,y,scale,'f6e3dc',('d98a99','e6a4ac','c77789'))
def birch(x,y,scale=1):
    sec(x)
    h=4.1*scale
    trunk(x,y,h,.13*scale,'e3dccb',.16)
    for k in range(9):
        z=.4+k*.38*scale
        a=k*2.1
        box(x+.16*z/h+.1*cos(a),y+.1*sin(a),z,.12,.12,.05,'4a4340')
    for z,q in ((2.5,.95),(3.35,1.2),(4.3,1.02),(5.1,.62)):
        for k in range(4):
            a=k*pi/2+z
            bead(x+.16+q*.55*cos(a)*scale,y+q*.55*sin(a)*scale,z*scale,q*.62*scale,r.choice(['a9b65a','93a84e','bcc169']),1.05,6)
def cypress(x,y,h=3.4):
    sec(x)
    rod((x,y,0),(x,y,.6),.09,wood,5)
    loft([[(x+q*cos(2*pi*i/8),y+q*sin(2*pi*i/8),.35+z*h) for i in range(8)]
        for z,q in ((0,.3),(.12,.5),(.4,.46),(.7,.28),(.98,.04))],'3f6547')
    for k in range(10):
        a=k*2.4
        z=.1+k*.075
        q=.46*(1-z*.75)
        bead(x+q*cos(a),y+q*sin(a),.4+z*h,.2,r.choice(['4b7250','3a5c43','5b8056']),1.7,5)
    body(x,y,.8,.8,2)
def linden(x,y):
    sec(x)
    trunk(x,y,3.3,.5,'70503a',.0)
    for a in range(5):
        a=a*2*pi/5+.3
        rod((x,y,2.6),(x+1.9*cos(a),y+1.9*sin(a),4.3),.24,'70503a',6,.12)
        rod((x+.4*cos(a),y+.4*sin(a),.3),(x+1.0*cos(a),y+1.0*sin(a),.03),.18,'604432',5,.07)
    crown(x,y,3.4,3.7,3.9,('5a8042','6f9449','88a64f','9fb257'),30,8)
    for k in range(26):
        a=k*2.4
        v=-.1+k/26
        q=(1-min(1,v)**2)**.5
        bloom(x+3.6*q*cos(a),y+3.6*q*sin(a),5.4+v*1.9,'ecd985',.15)

# ---------------------------------------------------------------- furniture
def post(x,y,h,t=.13,c=wood,cap=True):
    box(x,y,h/2,t,t,h,c)
    if cap:
        box(x,y,h+.03,t+.06,t+.06,.07,honey)
def lamp(x,y,angle=0):
    # Cast-iron arm on an oak post, stone foot below.
    sec(x)
    with place((x,y,0),angle):
        box(0,0,.14,.42,.42,.28,'8b8177',.04)
        box(0,0,1.35,.15,.15,2.5,wood,.02)
        beam(0,0,2.5,.62,0,2.62,.08,ink)
        beam(0,0,2.05,.4,0,2.53,.06,ink)
        box(0,0,2.64,.24,.24,.1,brass)
        lantern(.56,0,2.05,.8)
        body(0,0,.3,.3,2.4)
        p=kit.transform @ Vector((.56,0,2.0))
        LAMPS.append((round(p.x,2),2.0,round(p.y,2)))
LAMPS=[]
def bench(x,y,angle=0,back=True,w=1.8,c=honey):
    sec(x)
    with place((x,y,0),angle):
        for s in (-1,1):
            box(s*(w/2-.2),0,.22,.12,.4,.44,'8b8177')
        for k in range(3):
            box(0,(k-1)*.15,.47,w,.13,.06,c)
        if back:
            for s in (-1,1):
                box(s*(w/2-.2),-.25,.68,.09,.07,.56,wood)
            for k in range(2):
                box(0,-.21,.72+k*.18,w,.05,.13,c)
        body(0,-.03,w,.55,.9 if back else .5)
def fence(a,b,h=.72,c='b98a5b',step=.34,solid=True):
    L=hypot(b[0]-a[0],b[1]-a[1])
    sec((a[0]+b[0])/2)
    with place((a[0],a[1],0),atan2(b[1]-a[1],b[0]-a[0])):
        n=max(1,round(L/step))
        for i in range(n+1):
            big=i%6==0 or i==n
            x=L*i/n
            box(x,0,(h+.12 if big else h*r.uniform(.9,1.03))/2,.11 if big else .075,.09 if big else .035,h+.12 if big else h,wood if big else c)
        for z in (.25,.55):
            box(L/2,-.035,h*z*1.3,L,.04,.07,wood)
        if solid:
            body(L/2,0,L,.14,1.0)
def bed(x,y,w,d,crop,angle=0,c='815b3e'):
    sec(x)
    with place((x,y,0),angle):
        box(0,0,.14,w-.1,d-.1,.2,'5a4031')
        for s in (-1,1):
            box(0,s*(d/2-.04),.16,w,.09,.3,c)
            box(s*(w/2-.04),0,.16,.09,d,.3,c)
        nx,ny=max(1,round(w/.5)),max(1,round(d/.5))
        for i in range(nx):
            for j in range(ny):
                u,v=(i+.5)*(w-.25)/nx-(w-.25)/2,(j+.5)*(d-.25)/ny-(d-.25)/2
                u+=r.uniform(-.06,.06)
                if crop=='cabbage':
                    bead(u,v,.34,.2,r.choice(['8fb35e','a2bd6b','7d9f5e']),.7,6)
                    bead(u,v,.43,.11,'c4d58c',.8,5)
                elif crop=='carrot':
                    p=kit.transform @ Vector((u,v,0))
                    tuft(p.x,p.y,.36,'5e9142',.24,5)
                    bloom(u,v,.26,'d9772f',.07)
                elif crop=='pumpkin':
                    if (i+j)%2==0:
                        bead(u,v,.4,.23,r.choice(['d9802e','e39b3b','c96a2a']),.75,8)
                        rod((u,v,.54),(u+.03,v,.66),.03,'6b7a3a',4)
                    else:
                        bead(u,v,.3,.22,'5f8143',.5,5)
                elif crop=='beans':
                    if j%2 or ny==1:
                        rod((u-.15,v,.2),(u,v,1.5),.022,honey,4)
                        rod((u+.15,v,.2),(u,v,1.5),.022,honey,4)
                        for k in range(3):
                            bead(u+r.uniform(-.1,.1),v,.45+k*.36,.17,r.choice(leaves[:3]),1.2,5)
                        bloom(u,v+.12,1.1,'c5402f',.07)
                else:
                    bead(u,v,.34,.19,r.choice(leaves[:3]),1.1,5)
                    bloom(u,v,.58,crop,.12)
                    bloom(u+.15,v+.1,.48,crop,.085)
        body(0,0,w,d,.6)
def barrel(x,y,h=.85,t=.34,water=False):
    sec(kit.transform.translation.x+x)
    loft([[(x+q*t*cos(2*pi*i/9),y+q*t*sin(2*pi*i/9),z*h) for i in range(9)] for z,q in ((0,.84),(.5,1),(1,.84))],oak)
    for z,q in ((.18,.93),(.8,.94)):
        rod((x,y,z*h),(x,y,z*h+.05),t*q+.015,ink,9)
    if water:
        rod((x,y,h),(x,y,h+.012),t*.74,'6fa7b0',9)
    body(x,y,t*1.8,t*1.8,h)
def logs(x,y,w,angle=0,rows=4,d=.95,cover=None):
    sec(x)
    with place((x,y,0),angle):
        q=.115
        for j in range(rows):
            n=int(w/(q*2))-j%2
            for i in range(n):
                u=(i-(n-1)/2)*q*2
                z=.12+q+j*q*1.76
                rod((u,-d/2,z),(u,d/2+r.uniform(-.05,.05),z),q*.96,r.choice(['8a5d3e','a0704a','76503a','c19a68']),6)
        for s in (-1,1):
            box(s*(w/2-.02),d*.3,.5,.09,.09,1.0,wood)
            box(s*(w/2-.02),-d*.3,.5,.09,.09,1.0,wood)
            box(0,s*d*.3,.06,w,.12,.12,wood)
        if cover:
            for i in range(5):
                box((i-2)*w/5,0,.32+rows*q*1.76,w/5-.03,d+.3,.05,tint(cover,r.uniform(.9,1.1)),0,(.06,0,0))
        body(0,0,w,d,1.05)
def boards(x,y,w,angle=0,rows=6,c=None):
    sec(x)
    with place((x,y,0),angle):
        for s in (-1,0,1):
            box(s*w*.38,0,.09,.16,1.25,.18,wood)
        for j in range(rows):
            for i in range(4):
                box(r.uniform(-.06,.06),(i-1.5)*.3,.23+j*.15,w,.27,.06,r.choice(['d0a36c','c08f5a','dfb884','b7834f']))
            if j<rows-1:
                for s in (-1,1):
                    box(s*w*.38,0,.30+j*.15,.07,1.2,.08,wood)
        body(0,0,w,1.25,.25+rows*.15)
def canopy(w,d,h,rise,palette,posts=True):
    # Small gabled cover, ridge along X.
    if posts:
        for s in (-1,1):
            for t in (-1,1):
                box(s*(w/2-.12),t*(d/2-.12),h/2,.13,.13,h,wood)
        for t in (-1,1):
            box(0,t*(d/2-.12),h,w,.13,.13,oak)
    n=5
    for t in (-1,1):
        L=hypot(d/2+.2,rise)
        a=atan2(rise,d/2+.2)
        box(0,t*(d/4+.1),h+rise/2+.05,w+.3,L,.06,wood,0,(-t*a,0,0))
        for j in range(n):
            m=round((w+.4)/.36)
            f=(j+.5)/n
            for i in range(m):
                box(-(w+.4)/2+(i+.5)*(w+.4)/m,t*(d/2+.2)*f,h+.1+rise*(1-f)+.02,(w+.4)/m-.02,L/n*1.16,.05,
                    tint(r.choice(palette),r.uniform(.88,1.1)),0,(-t*(a-.08),0,0))
    box(0,0,h+rise+.13,w+.46,.16,.12,honey)
def pots(x,y,n=3,colors=('b5633f','4f8580','d1a24a','8c4a55')):
    sec(x)
    for k in range(n):
        a=k*2.3
        u,v=x+.36*cos(a)*(k>0),y+.36*sin(a)*(k>0)
        s=r.uniform(.8,1.15)*(1.2 if k==0 else .8)
        loft([[(u+q*s*cos(2*pi*i/8),v+q*s*sin(2*pi*i/8),z*s) for i in range(8)]
            for z,q in ((.02,.15),(.22,.25),(.42,.21),(.5,.24))],r.choice(colors))
        bouquet(u,v,.46*s,.22*s,7)
def sheet_line(a,b,cloths,h=2.05):
    sec(a[0])
    L=hypot(b[0]-a[0],b[1]-a[1])
    with place((a[0],a[1],0),atan2(b[1]-a[1],b[0]-a[0])):
        for x in (0,L):
            post(x,0,h+.08,.12)
            body(x,0,.22,.22,2)
            for s in (-1,1):
                beam(x,s*.42,.04,x,0,.75,.07,wood)
        rod((0,0,h),(L,0,h-.02),.016,cream,4)
        x=.35
        for w,c,d in cloths:
            # Two folds catch the light differently.
            for k in range(3):
                q=.09*(1 if k%2 else -1)
                u0,u1=x+w*k/3,x+w*(k+1)/3
                for face in (0,1):
                    p=[(u0,q,h-d),(u1,-q,h-d),(u1,-q*.2,h),(u0,q*.2,h)]
                    mesh(p,[(0,1,2,3)] if face==0 else [(3,2,1,0)],c,False) if face==0 else None
            for u in (x+.06,x+w-.06):
                box(u,0,h+.02,.035,.06,.13,honey)
            x+=w+.22
def crate(x,y,s=.7,angle=0,c='b98a5b',z=0):
    sec(x)
    with place((x,y,z),angle):
        box(0,0,s/2,s,s,s,c)
        for t in (-1,1):
            for q in (.1,.9):
                box(0,t*s/2,s*q,s+.05,.05,.09,wood)
            box(t*s*.44,s/2,s/2,.08,.06,s,wood)
            box(t*s*.44,-s/2,s/2,.08,.06,s,wood)
        body(0,0,s,s,s)
def hen(x,y,angle,c):
    sec(x)
    with place((x,y,0),angle):
        bead(0,0,.24,.16,c,.85,6)
        bead(.15,0,.4,.08,c,1.1,5)
        beam(-.1,0,.28,-.24,0,.42,.08,c)
        bloom(.16,0,.5,'b8322c',.04)
        bloom(.25,0,.4,'e2a13a',.03)
        for s in (-1,1):
            rod((0,s*.05,.02),(0,s*.05,.14),.012,'d99a3a',4)

# ---------------------------------------------------------------- squares and landmarks
def well(x,y):
    plaza(x,y,3.5,cool,1.05,'c9a66f')
    sec(x)
    n=14
    for j in range(3):
        for i in range(n):
            a=[2*pi*(i+q+.5*(j%2))/n for q in (.02,.98)]
            z=.06+j*.27
            pts=[(x+q*cos(h),y+q*sin(h)) for q,h in ((1.12,a[0]),(1.12,a[1]),(.82,a[1]),(.82,a[0]))]
            loft([[(*p,z) for p in pts],[(*p,z+.255) for p in pts]],r.choice(cool+greys))
    for i in range(n):
        a=[2*pi*(i+q)/n for q in (.01,.99)]
        pts=[(x+q*cos(h),y+q*sin(h)) for q,h in ((1.24,a[0]),(1.24,a[1]),(.76,a[1]),(.76,a[0]))]
        loft([[(*p,.87) for p in pts],[(*p,.98) for p in pts]],r.choice(['c9b48f','d6c39b']))
    rod((x,y,.3),(x,y,.36),.84,'3f7f8d',14)
    body(x,y,2.2,2.2,1)
    with place((x,y,0)):
        for s in (-1,1):
            box(s*1.3,0,1.3,.18,.18,2.6,wood)
            beam(s*1.3,0,1.9,s*.8,0,2.5,.1,oak)
            body(s*1.38,0,.3,.3,2.4)
        with place((0,0,0)):
            canopy(2.6,1.5,2.5,.62,kit.turq,False)
        rod((-1.3,0,1.72),(1.3,0,1.72),.12,honey,8)
        rod((1.36,0,1.72),(1.62,0,1.72),.05,ink,6)
        rod((1.6,0,1.72),(1.6,.3,1.5),.035,ink,5)
        for k in range(5):
            rod((-.2+k*.09,0,1.72),(-.13+k*.09,0,1.72),.15,cream,8)
        rod((.1,0,1.6),(.1,0,1.24),.02,cream,4)
        rod((.1,0,1.0),(.1,0,1.24),.13,oak,8,.17)
    barrel(x-1.9,y+1.2,.45,.3,True)
    sec(x)
    for dx,dy in ((1.75,1.5),(2.15,1.15)):
        rod((x+dx,y+dy,.09),(x+dx,y+dy,.42),.15,oak,8,.2)
        rod((x+dx,y+dy,.4),(x+dx,y+dy,.425),.17,'6fa7b0',8)

def tree_seat(x,y):
    plaza(x,y,3.5,warm,1.2,'8f5a48')
    linden(x,y)
    for i in range(10):
        a=[2*pi*(i+q)/10 for q in (.015,.985)]
        for lo,hi in ((1.15,1.42),(1.45,1.74)):
            pts=[(x+q*cos(h),y+q*sin(h)) for q,h in ((hi,a[0]),(hi,a[1]),(lo,a[1]),(lo,a[0]))]
            loft([[(*p,.45) for p in pts],[(*p,.52) for p in pts]],r.choice([honey,'c58a55']))
        m=2*pi*i/10
        rod((x+1.45*cos(m),y+1.45*sin(m),.06),(x+1.45*cos(m),y+1.45*sin(m),.45),.07,wood,5)
    body(x,y,3.2,1.5,.6)
    body(x,y,1.5,3.2,.6)
    body(x,y,2.5,2.5,.6)

def wash_house(x,y):
    # Two stone troughs in a row under a tiled cover, copper boiler beside them.
    sec(x)
    for i in range(8):
        for j in range(5):
            slab([(x-2.6+i*.66,y-1.7+j*.7),(x-1.97+i*.66,y-1.7+j*.7),(x-1.97+i*.66,y-1.03+j*.7),(x-2.6+i*.66,y-1.03+j*.7)],.085,r.choice(cool))
    with place((x,y,0)):
        for s in (-1,1):
            u=s*1.12
            for t in (-1,1):
                box(u,t*.5,.42,2.0,.16,.66,'b9ab95')
                box(u+t*.93,0,.42,.16,.9,.66,'c7b9a0')
            box(u,0,.3,1.75,.88,.4,'77a9ac' if s<0 else '8fb7bd')
            for k in range(4):
                bead(u+r.uniform(-.6,.6),r.uniform(-.25,.25),.52,.1,'e8efe6',.5,6)
            box(u,.42,.86,.55,.05,.62,honey,0,(-.5,0,0))
            for k in range(4):
                box(u,.47-.05*k,.72+.09*k,.5,.03,.03,wood,0,(-.5,0,0))
        body(0,0,4.3,1.2,.85)
        with place((0,-.35,0)):
            canopy(4.7,2.1,2.15,.55,['a95b42','bb6c4a','984c3b','c67d52'])
            for s in (-1,1):
                for t in (-1,1):
                    body(s*2.23,t*.93,.2,.2,2)
        # Folded linen on the shelf.
        for k,c in enumerate((cream,'86a7b8','c9685a',cream,'d9a64a')):
            box(-1.6+k*.8,-1.05,1.05,.5,.34,.16,c,.02)
        box(0,-1.05,.94,4.3,.42,.06,honey)
def boiler(x,y):
    sec(x)
    for i in range(9):
        a=2*pi*i/9
        box(x+.55*cos(a),y+.55*sin(a),.25,.34,.3,.42,r.choice(greys),0,(0,0,a))
    rod((x,y,.12),(x,y,.3),.4,'3a2c2b',8)
    for k in range(3):
        bloom(x+.2*cos(k*2),y+.2*sin(k*2),.34,'f0913a',.12)
    rod((x,y,.42),(x,y,.98),.4,'c07442',10,.55)
    rod((x,y,.95),(x,y,1.0),.6,brass,10)
    rod((x,y,.99),(x,y,1.01),.5,'a9c9cb',10)
    rod((x+.2,y,.9),(x+.55,y-.1,1.6),.03,honey,5)
    body(x,y,1.3,1.3,1)

def dovecote(x,y):
    sec(x)
    with place((x,y,0)):
        for s in (-1,1):
            for t in (-1,1):
                beam(s*.62,t*.62,0,s*.36,t*.36,2.1,.15,wood)
        for z in (.8,1.6):
            box(0,.5,z,1.0,.08,.09,oak)
            box(0,-.5,z,1.0,.08,.09,oak)
        rings=[]
        for z,q in ((2.0,.85),(2.12,.98),(3.35,.92)):
            rings.append([(q*cos(2*pi*(i+.5)/8),q*sin(2*pi*(i+.5)/8),z) for i in range(8)])
        loft(rings,'ecd3a4')
        for i in range(8):
            a=2*pi*(i+.5)/8
            rod((.95*cos(a),.95*sin(a),2.05),(.92*cos(a),.92*sin(a),3.38),.045,wood,4)
        for z in (2.4,2.92):
            for i in range(8):
                a=2*pi*i/8
                with place((.86*cos(a),.86*sin(a),z),a-pi/2):
                    box(0,.02,.1,.2,.08,.24,ink)
                    box(0,.12,-.06,.38,.24,.05,honey)
        for j in range(4):
            q=1.32*(1-j/4)+.05
            for i in range(12):
                a=[2*pi*(i+m+.5*(j%2))/12 for m in (.02,.98)]
                q1=q-.4
                pts=[(q*cos(a[0]),q*sin(a[0]),3.32+j*.33),(q*cos(a[1]),q*sin(a[1]),3.32+j*.33),
                    (max(.02,q1)*cos(a[1]),max(.02,q1)*sin(a[1]),3.7+j*.33),(max(.02,q1)*cos(a[0]),max(.02,q1)*sin(a[0]),3.7+j*.33)]
                mesh(pts,[(0,1,2,3)],r.choice(['a14d62','8a3f58','b56273']),False)
        rod((0,0,4.6),(0,0,5.0),.05,ink,6,.02)
        bead(0,0,4.95,.1,gold)
        body(0,0,1.5,1.5,2)
        for u,v,z,a in ((1.0,.2,2.52,0),(-.2,1.02,3.04,1.6),(.5,1.25,.0,.7),(1.6,.8,.0,2.6),(1.2,1.7,0,4),(-1.05,.3,2.52,3),(-.9,1.5,0,1)):
            with place((u,v,z),a):
                bead(0,0,.14,.11,'eee6d8',.8,6)
                bead(.11,0,.25,.06,'d9d3cc',1,5)
                beam(-.08,0,.15,-.24,0,.13,.07,'c9c3c0')

def rose_arch(x,y,angle,c,w=2.1):
    # The opening is along local Y.
    sec(x)
    with place((x,y,0),angle):
        for t in (-.35,.35):
            for s in (-1,1):
                box(s*w/2,t,1.0,.09,.09,2.0,'e6d3aa')
            for k in range(8):
                a0,a1=[pi*q/8 for q in (k,k+1)]
                beam(w/2*cos(a0),t,2.0+.5*sin(a0),w/2*cos(a1),t,2.0+.5*sin(a1),.08,'e6d3aa')
        for s in (-1,1):
            for z in (.45,.95,1.45):
                box(s*w/2,0,z,.05,.7,.05,'e6d3aa')
            body(s*w/2,0,.3,.9,2)
        for k in range(24):
            f=k/23
            if f<.33 or f>.67:
                s=1 if f<.33 else -1
                z=(f if s>0 else 1-f)/.33*2.0
                u=s*(w/2+.05)
            else:
                a=pi*(f-.33)/.34
                u,z=(w/2+.03)*cos(a),2.03+.52*sin(a)
            v=r.uniform(-.3,.3)
            bead(u,v,z+.05,r.uniform(.17,.25),r.choice(leaves[:3]),1,5)
            bloom(u*1.08,v+.18,z+.18,r.choice(c),.12)
            if k%2:
                bloom(u*1.06,v-.16,z+.22,r.choice(c),.1)

def shrine(x,y):
    # Faces south.
    plaza(x,y+1.6,2.3,cool,0,'d2b06d')
    sec(x)
    with place((x,y,0)):
        box(0,0,.16,2.1,1.5,.3,'9c9287',.05)
        box(0,0,.42,1.7,1.15,.26,'b3a796',.04)
        for s in (-1,1):
            box(s*.62,0,1.2,.22,.8,1.3,'c8bba3',.03)
        box(0,-.32,1.2,1.1,.16,1.3,'39657a')
        with place((0,0,0)):
            canopy(1.75,1.2,1.85,.62,['3b6a72','477b80','2f5a66'],False)
        # Figure of the patron with a spindle.
        loft([[(q*cos(2*pi*i/8),q*sin(2*pi*i/8),z) for i in range(8)] for z,q in ((.55,.24),(.8,.17),(1.05,.19),(1.2,.07))],'e8dcc3')
        bead(0,0,1.32,.1,'e8dcc3',1.15,8)
        rod((0,-.2,1.32),(0,-.17,1.32),.22,gold,12)
        rod((.2,.05,.85),(.2,.05,1.25),.025,brass,5)
        rod((.2,.05,1.0),(.2,.05,1.12),.06,red,6,.03)
        for k in range(5):
            u=(k-2)*.32
            rod((u,.5,.55),(u,.5,.62+.05*(k%3)),.045,cream,6)
            kit.section+='Glow'
            bloom(u,.5,.7+.05*(k%3),kit.glass,.05)
            sec(x)
        for s in (-1,1):
            pot(s*1.0,.75,.05,.17)
            bouquet(s*1.0,.75,.33,.24,9)
        body(0,0,2.1,1.5,2)

def fountain(x,y):
    # Basin covered with crockery shards from shop 13.
    plaza(x,y,2.7,warm,1.1,'4f8580')
    sec(x)
    glaze=['3d7f86','d9a441','b4513c','e9dcb8','5c8f56','2f5673','8c4a6a']
    n=16
    for i in range(n):
        a=[2*pi*(i+q)/n for q in (0,1)]
        for lo,hi,z0,z1,c in ((.92,1.12,.05,.55,'cdbb98'),(.86,1.2,.55,.64,'ded0ae')):
            pts=[(x+q*cos(h),y+q*sin(h)) for q,h in ((hi,a[0]),(hi,a[1]),(lo,a[1]),(lo,a[0]))]
            loft([[(*p,z0) for p in pts],[(*p,z1) for p in pts]],c)
        for j in range(3):
            m=a[0]+(.2+.3*j)*2*pi/n
            box(x+1.13*cos(m),y+1.13*sin(m),.17+.14*((i+j)%3),.05,.11,.11,r.choice(glaze),0,(0,0,m))
            box(x+1.03*cos(m),y+1.03*sin(m),.645,.13,.1,.025,r.choice(glaze),0,(0,0,m+.4))
    rod((x,y,.3),(x,y,.44),.93,'5fa3ad',16)
    for z,q in ((.3,.17),(.62,.13)):
        rod((x,y,z),(x,y,z+.4),q,'cdbb98',8)
    rod((x,y,.98),(x,y,1.12),.2,'3d7f86',12,.52)
    rod((x,y,1.1),(x,y,1.13),.46,'86bcc2',12)
    loft([[(x+q*cos(2*pi*i/9),y+q*sin(2*pi*i/9),z) for i in range(9)] for z,q in ((1.1,.1),(1.28,.21),(1.44,.16),(1.52,.08),(1.62,.13))],'d9a441')
    for k in range(6):
        a=k*pi/3+.2
        line([(x+.44*cos(a),y+.44*sin(a),1.12),(x+.6*cos(a),y+.6*sin(a),1.0),(x+.68*cos(a),y+.68*sin(a),.45)],.022,'bfe0e2',4)
    body(x,y,2.2,2.2,.7)
    body(x,y,.8,.8,1.6)

def game_table(x,y):
    plaza(x,y,2.5,greys,0,'a4604a')
    sec(x)
    rod((x,y,.08),(x,y,.72),.2,'8b8177',8,.15)
    rod((x,y,.7),(x,y,.8),.72,'c9b48f',14)
    for i in range(6):
        for j in range(6):
            box(x+(i-2.5)*.14,y+(j-2.5)*.14,.807,.138,.138,.016,'5b3a33' if (i+j)%2 else 'ecd9ad')
    for i,j,c in ((0,0,ink),(2,0,ink),(3,1,ink),(5,0,ink),(1,4,cream),(2,3,cream),(4,5,cream),(5,4,cream),(0,5,cream)):
        rod((x+(i-2.5)*.14,y+(j-2.5)*.14,.81),(x+(i-2.5)*.14,y+(j-2.5)*.14,.96),.045,c,6,.02)
    body(x,y,1.3,1.3,.85)
    for a in (0,pi/2,pi,3*pi/2):
        u,v=x+1.25*cos(a),y+1.25*sin(a)
        rod((u,v,.08),(u,v,.47),.17,oak,8,.24)
        rod((u,v,.47),(u,v,.53),.27,r.choice([red,blue,'d89137']),9)
        body(u,v,.45,.45,.5)

def playground(x,y):
    # Swings, a seesaw, a sandpit with a castle and stepping stumps.
    sec(x)
    with place((x-2.9,y+1.2,0)):
        for s in (-1,1):
            beam(s*1.6,-.75,0,s*1.45,0,2.2,.13,wood)
            beam(s*1.6,.75,0,s*1.45,0,2.2,.13,wood)
            body(s*1.55,0,.3,1.5,2)
        rod((-1.75,0,2.2),(1.75,0,2.2),.085,honey,7)
        for u,c,q in ((-.7,red,.0),(.7,blue,.38)):
            for s in (-1,1):
                rod((u+s*.22,0,2.15),(u+s*.22,q,.52+q*.2),.016,cream,4)
            box(u,q,.5+q*.2,.55,.24,.05,c)
        for u in (-.7,.7):
            sheet([(x-2.9+u-.4,y+.6),(x-2.9+u+.4,y+.6),(x-2.9+u+.4,y+1.8),(x-2.9+u-.4,y+1.8)],.03,'b79a70')
    sec(x)
    with place((x+1.9,y-1.7,0),.25):
        rod((0,-.25,.3),(0,.25,.3),.28,oak,9)
        box(0,0,.62,3.1,.3,.08,'d89137',0,(0,.13,0))
        for s in (-1,1):
            rod((s*1.2,-.18,.86-s*.15),(s*1.2,.18,.86-s*.15),.025,ink,5)
            box(s*1.42,0,.68-s*.18,.3,.32,.05,red)
        body(0,0,3.0,.45,.7)
    with place((x+1.6,y+2.6,0)):
        for s in (-1,1):
            box(0,s*1.2,.16,2.8,.18,.3,'8f5f3f')
            box(s*1.32,0,.16,.18,2.4,.3,'8f5f3f')
        box(0,0,.09,2.5,2.25,.12,'e3c78c')
        for u,v,q in ((-.4,-.3,.34),(.1,-.45,.24),(-.1,.1,.24)):
            rod((u,v,.14),(u,v,.14+q*1.4),q*.62,'d2b071',7,q*.48)
        rod((-.4,-.3,.6),(-.4,-.3,.95),.012,ink,4)
        box(-.29,-.3,.88,.2,.02,.13,red)
        rod((.75,.55,.14),(.75,.55,.36),.1,blue,8,.14)
        beam(.3,.7,.18,.7,.85,.22,.05,honey)
        for s in (-1,1):
            body(0,s*1.2,2.8,.2,.5)
            body(s*1.32,0,.2,2.4,.5)
    sec(x)
    for k in range(6):
        u,v=x-4+k*.62,y+3.7+.35*sin(k*1.5)
        h=.2+.12*(k%3)
        rod((u,v,0),(u,v,h),.23,'76503a',8)
        rod((u,v,h),(u,v,h+.02),.2,'d2a874',8)
    bead(x+.2,y+.3,.16,.15,red,1,8)

def pond(x,y,rx,ry):
    sec(x)
    n=22
    ring=lambda q:[(x+rx*q*cos(2*pi*i/n)*(1+.09*sin(i*1.7)),y+ry*q*sin(2*pi*i/n)*(1+.1*cos(i*2.1))) for i in range(n)]
    raw([(*p,.05) for p in ring(1)],[list(range(n))],[tint('4f8f97',1)]*n)
    raw([(*p,.055) for p in ring(.68)],[list(range(n))],[tint('3b7a89',1)]*n)
    for i,(u,v) in enumerate(ring(1.06)):
        s=r.uniform(.2,.36)
        bead(u,v,.09,s,r.choice(greys+cool),.5,6)
        if i%3==0:
            for k in range(3):
                tuft(u+r.uniform(-.2,.2),v+r.uniform(-.2,.2),.75,'6d8a45',n=5)
            sec(x)
            rod((u,v,.1),(u+.05,v,.95),.014,'7f9a4b',4)
            rod((u+.05,v,.8),(u+.06,v,1.02),.04,'7a4a30',5)
    for u,v in ((-.5,.3),(-.3,.42),(.45,-.35),(.55,.2)):
        rod((x+rx*u,y+ry*v,.056),(x+rx*u,y+ry*v,.075),.2,'7ba04e',8)
        bloom(x+rx*u,y+ry*v,.12,'f2c9d2',.09)
    body(x,y,rx*1.7,ry*1.7,.6)
def goose(x,y,a,swim=False):
    sec(x)
    with place((x,y,-.1 if swim else 0),a):
        bead(0,0,.32,.2,'f1ebdd',.8,7)
        beam(-.12,0,.36,-.36,0,.46,.13,'dcd5c6')
        beam(.14,0,.38,.24,0,.72,.08,'f1ebdd')
        bead(.27,0,.75,.075,'f1ebdd',1,5)
        beam(.3,0,.74,.44,0,.71,.05,'e08a35')
        if not swim:
            for s in (-1,1):
                rod((0,s*.07,.02),(0,s*.07,.2),.016,'e08a35',4)
def hive(x,y,c='d9ab55'):
    sec(x)
    box(x,y,.3,.62,.62,.07,oak)
    for s in (-1,1):
        for t in (-1,1):
            box(x+s*.24,y+t*.24,.13,.07,.07,.28,wood)
    for j in range(6):
        z=.34+j*.115
        q=.31*(1-(j/6.4)**2)**.5
        rod((x,y,z),(x,y,z+.12),q,tint(c,1-.07*(j%2)),10,q*.94)
    box(x,y+.3,.42,.13,.07,.08,ink)
    body(x,y,.65,.65,1)
def hay(x,y,s=1):
    sec(x)
    loft([[(x+q*s*cos(2*pi*i/11)*(1+.05*sin(3*i)),y+q*s*sin(2*pi*i/11),z*s) for i in range(11)]
        for z,q in ((0,1.0),(.5,1.16),(1.1,.92),(1.65,.42),(1.9,.08))],'d9b55d')
    for k in range(34):
        a=k*2.4
        z=.15+1.5*k/34
        q=1.16*(1-(z/2)**2)**.6
        beam(x+q*s*cos(a),y+q*s*sin(a),z*s,x+(q+.08)*s*cos(a+.2),y+(q+.08)*s*sin(a+.2),(z-.28)*s,.045,r.choice(['e8cb78','c79f47']))
    rod((x,y,1.7*s),(x,y,2.15*s),.035,wood,5)
    body(x,y,1.8*s,1.8*s,1.6)
def signpost(x,y,arms):
    sec(x)
    box(x,y,.1,.4,.4,.2,'8b8177')
    post(x,y,2.05,.14)
    for k,(a,c) in enumerate(arms):
        with place((x,y,1.85-k*.28),a):
            kit.poly_xz([(.02,-.1),(.78,-.1),(.95,0),(.78,.1),(.02,.1)],.09,.05,c)
            box(.42,.12,0,.5,.012,.035,cream)
    body(x,y,.3,.3,2)
def cart(x,y,angle,load=None):
    sec(x)
    with place((x,y,0),angle):
        for s in (-1,1):
            v=s*.72
            n=12
            for i in range(n):
                a0,a1=[2*pi*(i+q)/n for q in (0,1)]
                beam(.55*cos(a0),v,.6+.55*sin(a0),.55*cos(a1),v,.6+.55*sin(a1),.09,wood)
            for i in range(4):
                a=pi*i/4
                beam(-.52*cos(a),v,.6-.52*sin(a),.52*cos(a),v,.6+.52*sin(a),.06,honey)
            rod((0,v-.1,.6),(0,v+.1,.6),.12,brass,7)
            box(.0,s*.55,1.0,2.4,.06,.36,'b98a5b')
            beam(1.1,s*.42,.72,2.6,s*.36,.32,.09,oak)
        rod((0,-.72,.6),(0,.72,.6),.05,ink,6)
        for i in range(5):
            box(0,(i-2)*.22,.78,2.4,.2,.06,oak)
        for s in (-1,1):
            box(s*1.18,0,.98,.06,1.1,.34,'a8764b')
        if load:
            for k in range(9):
                bead(r.uniform(-.85,.85),r.uniform(-.3,.3),1.05+.1*(k%3),.27,r.choice(load),.8,6)
        body(0,0,2.5,1.6,1.2)
def wheel(x,y,angle,lean=.25,c=honey):
    sec(x)
    with place((x,y,0),angle):
        n=12
        f=lambda q,a:(q*cos(a),-lean*(.6+q*sin(a)),.6+q*sin(a))
        for i in range(n):
            beam(*f(.56,2*pi*i/n),*f(.56,2*pi*(i+1)/n),.1,c)
        for i in range(8):
            beam(*f(.08,pi*i/4),*f(.53,pi*i/4),.055,oak)
        bead(0,-lean*.6,.62,.12,brass,1,6)
def boat(x,y,angle,upturned,c):
    sec(x)
    with place((x,y,0),angle):
        # Hull sections along X as (x, half beam, sheer).
        sec_=[(-1.9,.42,.62),(-1.2,.68,.54),(0,.8,.5),(1.2,.6,.56),(2.05,.05,.74)]
        base=.42
        rings=[]
        for u,b,h in sec_:
            prof=[(-b,h),(-b*.86,h*.42),(-b*.35,.05),(b*.35,.05),(b*.86,h*.42),(b,h)]
            rings.append([(u,v,base+(.62-z if upturned else z)) for v,z in prof])
        for i in range(4):
            for j in range(5):
                p=[rings[i][j],rings[i+1][j],rings[i+1][j+1],rings[i][j+1]]
                cc=tint(c if j in (0,4) else 'b98a5b',r.uniform(.94,1.06))
                mesh(p,[(0,1,2,3)],cc,False)
        for j in (0,5):
            for i in range(4):
                beam(*rings[i][j],*rings[i+1][j],.075,wood)
        for i in (0,):
            mesh(rings[0],[tuple(range(6))],c,False)
        if upturned:
            beam(-1.9,0,base+.6,2.0,0,base+.6,.09,wood)
        else:
            for u in (-1.0,.1,1.0):
                box(u,0,base+.42,.24,1.25 if u<1 else .95,.05,honey)
            for s in (-1,1):
                beam(-1.2,s*.25,base+.5,1.3,s*.18,base+.56,.05,'d9ae74')
        for u in (-1.15,1.05):
            for s in (-1,1):
                beam(u,s*.62,0,u,s*.3,base,.1,wood)
            box(u,0,base-.02,.12,1.3,.1,oak)
        body(0,0,4,1.6,1.1)
def bollard(x,y):
    sec(x)
    rod((x,y,0),(x,y,.7),.15,'5a4a44',8,.13)
    rod((x,y,.7),(x,y,.82),.19,ink,8)
    for k in range(3):
        rod((x,y,.3+k*.07),(x,y,.36+k*.07),.18,'d8bc84',8)
    body(x,y,.4,.4,.8)
def rope(x,y,s=.4,z=.02):
    sec(x)
    for k in range(3):
        n=9
        q=s*(1-.12*k)
        for i in range(n):
            a=[2*pi*(i+m)/n for m in (0,1)]
            rod((x+q*cos(a[0]),y+q*sin(a[0]),z+.05+k*.085),(x+q*cos(a[1]),y+q*sin(a[1]),z+.05+k*.085),.045,'d8bc84',4)
def bleaching(x,y,w,d,angle,c):
    # Linen pegged out on the grass.
    sec(x)
    with place((x,y,0),angle):
        n=6
        for i in range(n):
            u0,u1=[-w/2+w*q/n for q in (i,i+1)]
            z0,z1=[.1+.035*(q%2) for q in (i,i+1)]
            mesh([(u0,-d/2,z0),(u1,-d/2,z1),(u1,d/2,z1),(u0,d/2,z0)],[(0,1,2,3)],tint(c,1+.04*(i%2)),False)
        for s in (-1,1):
            box(0,s*(d/2-.09),.128,w,.045,.02,r.choice([red,blue]))
            for t in (-1,0,1):
                rod((t*w*.48,s*(d/2+.07),0),(t*w*.48,s*(d/2+.07),.27),.025,wood,4)

def scarecrow(x,y):
    sec(x)
    post(x,y,1.7,.09,wood,False)
    box(x,y,1.35,1.5,.08,.08,wood)
    loft([[(x+q*cos(2*pi*i/7),y+q*.6*sin(2*pi*i/7),z) for i in range(7)] for z,q in ((.75,.36),(1.1,.26),(1.45,.22))],'8a4d3c')
    for s in (-1,1):
        box(x+s*.45,y,1.33,.5,.2,.22,'8a4d3c')
        for k in range(3):
            beam(x+s*.7,y+(k-1)*.05,1.33,x+s*.88,y+(k-1)*.1,1.2,.03,'e0bd66')
    bead(x,y,1.66,.17,'e3c88f',1,7)
    rod((x,y,1.74),(x,y,1.78),.34,'d0a24c',10)
    rod((x,y,1.76),(x,y,1.98),.19,'d0a24c',8,.1)
    body(x,y,.35,.35,1.7)
def coop(x,y):
    sec(x)
    with place((x,y,0)):
        for s in (-1,1):
            for t in (-1,1):
                box(s*.8,t*.5,.25,.1,.1,.5,wood)
        for k in range(8):
            box(-.84+k*.24,0,.86,.225,1.15,.78,r.choice(['c98f55','b97f4a','d8a263']))
        box(.35,.6,.8,.38,.04,.5,ink)
        box(.35,1.0,.3,.34,1.0,.05,honey,0,(-.55,0,0))
        with place((0,0,0)):
            canopy(2.0,1.3,1.22,.5,['c9a04e','b98b3f','d8b566'],False)
        body(0,0,1.9,1.3,1.5)
def hammock(a,b,c):
    sec(a[0])
    n=8
    d=Vector((b[0]-a[0],b[1]-a[1],0))
    v=Vector((-d.y,d.x,0)).normalized()
    f=lambda t:Vector((a[0],a[1],0))+d*t+Vector((0,0,1.35-.85*(1-(2*t-1)**2)))
    w=lambda t:.04+.42*(1-(2*t-1)**2)
    for i in range(n):
        t0,t1=.12+.76*i/n,.12+.76*(i+1)/n
        mesh([f(t0)-v*w(t0),f(t1)-v*w(t1),f(t1)+v*w(t1),f(t0)+v*w(t0)],[(0,1,2,3)],c if i%2 else cream,False)
    rod(f(0),f(.12),.02,cream,4)
    rod(f(.88),f(1),.02,cream,4)
    m=f(.5)
    body(m.x,m.y,d.length*.7,.8,.8,atan2(d.y,d.x))

# ---------------------------------------------------------------- layout: garden paths first
lane((-65,-37),(-34.2,-37))                    # north of house 4
lane((-50,-37),(-50,-27.6),1.4,cool)
lane((-36.2,-7.4),(-36.2,-31),1.5,cool)        # laundry
lane((-36.2,-31),(-34,-31),1.5,cool)
lane((-32,-40),(1,-40),1.6,cool)               # north of the smithy
lane((-9,-19),(-.8,-19),1.5)                   # shrine
lane((-9,-19),(-9,-9.3),1.5)
lane((-63.6,4),(-32.6,4),1.8)                  # rose garden
lane((-48.5,4),(-50.6,31),1.5)
lane((-50.6,31),(-50.6,45),1.5)
lane((-62.6,31),(-50.6,31),1.5)
lane((-30.8,6),(-24,6),1.5,cool)               # game table
lane((-24,6),(-24,-1.5),1.5,cool)
lane((-30.8,35),(-24,35),1.5)
lane((6,-36),(24.6,-36),1.6)                   # dye garden
lane((14.5,-36),(14.5,-17.4),1.6)
lane((37,-24),(37,-18.6),1.8,cool)             # fountain
lane((3.2,.6),(28,.6),2.0)                     # passage between 13 and 14
lane((28,.6),(46,1.9),2.0)
lane((46,1.9),(56,-6),1.8)
lane((14,.6),(14,15.6),1.6)
lane((56,-6),(56,-18.2),1.6,cool)
lane((56,-6),(68,-6),1.6,cool)
lane((56,-6),(58,24.4),1.6)
lane((52,24),(52,45),1.5)                      # south of 24
lane((52,34),(63,34),1.5)
lane((.4,30),(21.6,30),1.5)                    # hay meadow
lane((10,15.8),(10,45),1.5)
lane((74.6,-37),(111.4,-37),1.6)               # bleaching field
lane((93.8,-37),(92.4,4.6),1.5,cool)
lane((70.6,4.6),(92.4,4.6),1.6)                # timber yard
lane((92.4,4.6),(92.4,9.8),1.6)
lane((67.6,26),(79.4,26),1.6,cool)             # boats
lane((106,14.2),(106,45),1.5,cool)
for k in range(len(ROADS)):
    pave(k)
for k in range(len(PATHS)):
    pass

# --- West
wash_house(-39.9,-14.5)
boiler(-41.6,-10.6)
barrel(-38.3,-10.4,.7,.3,True)
sheet_line((-42.3,-19.8),(-37.7,-19.8),[(1.1,cream,1.25),(.9,'c9685a',1.0),(1.3,'86a7b8',1.35)])
sheet_line((-42.5,-23.4),(-37.7,-23.4),[(1.4,'d9a64a',1.2),(.7,cream,.8),(.7,cream,.85),(.9,'775079',1.15)])
crate(-38.2,-17.6,.55,.3)
dovecote(-41.3,-32.3)
for i,crop in enumerate(('cabbage','carrot','beans','pumpkin')):
    bed(-61.8+i*3.0,-32.6,2.3,2.6,crop)
bed(-46.8,-32.3,2.2,2.8,'cabbage')
fence((-63.4,-35.4),(-51.4,-35.4))
for x,y,s in ((-60.5,-41,1.02),(-54.3,-40.6,.93),(-47.6,-41.4,1.05),(-40.6,-41,.97)):
    apple(x,y,s)
barrel(-51.5,-29.6,.8,.32,True)
bench(-44.6,-38.5,0)
crate(-57.2,-39.2,.5,.2)
logs(-27.6,-34.2,3.6,0,5,1.0,'8a8f8b')
logs(-23.0,-34.0,2.8,0,4,1.0)
coop(-11.5,-34.6)
fence((-15.4,-32.2),(-7.4,-32.2))
fence((-15.4,-37.4),(-15.4,-32.2))
fence((-7.4,-37.4),(-7.4,-32.2))
fence((-15.4,-37.4),(-12.2,-37.4))
fence((-10.6,-37.4),(-7.4,-37.4))
for x,y,a,c in ((-13.6,-35.6,.5,'c9773d'),(-9.2,-34,2.4,'efe3cc'),(-10,-36.2,4,'8b4a33'),(-13.8,-33.4,5.4,'efe3cc'),(-8.6,-35.6,1,'c9773d')):
    hen(x,y,a,c)
for x,y in ((-28,-44.6),(-23.6,-43.6),(-18.4,-45),(-11,-44.2),(-5.4,-45)):
    birch(x,y,r.uniform(.9,1.06))
bench(-15,-41.6,0)
shrine(-9,-22)
cypress(-11.7,-23.7)
cypress(-6.3,-23.7,3.7)
for s in (-1,1):
    flowers(-9+s*3.5,-19.8,.8,1.6,22,['f2ead4','d8b6dc','f0c44c'])
bench(-11.1,-13.6,-pi/2)
flowers(-4.8,-14,2.4,2.6,60,['d8563f','f0c44c','f2ead4','7a86c4'])
plum(-5.0,-12.2,.86)
signpost(-39.9,-2.9,[(0,'c99a5a'),(-pi/2,'5b8a86')])
signpost(-11.3,-3.9,[(pi,'c99a5a'),(-pi/2,'5b8a86')])
rose_arch(-60.4,4,pi/2,['d8506a','f0a6b2','f5e6d4'],2.3)
rose_arch(-35.6,4,pi/2,['e8b04a','f5e6d4','d8743f'],2.3)
plaza(-48.5,4,2.6,warm,0,'a4604a')
with place((-48.5,4,0)):
    rod((0,0,.09),(0,0,.28),.5,'b3a796',8,.42)
    rod((0,0,.28),(0,0,.95),.2,'cdbf9f',8,.16)
    rod((0,0,.95),(0,0,1.03),.44,brass,14)
    mesh([(-.02,.3,1.04),(.02,-.22,1.04),(0,-.22,1.36)],[(0,1,2)],ink,False)
    for k in range(8):
        a=k*pi/4
        box(.35*cos(a),.35*sin(a),1.035,.08,.03,.015,ink,0,(0,0,a))
    body(0,0,.9,.9,1.1)
for x,y,a in ((-55.8,2.1,0),(-41.8,2.1,0)):
    bench(x,y,a)
for x,y,rx,ry,c in ((-52.6,.6,2.4,.7,['d8506a','f0a6b2']),(-44.8,.6,2.2,.7,['e8b04a','f5e6d4']),(-53.8,7,2.6,.8,['7a86c4','d8b6dc','f2ead4']),(-41.6,6.6,2.6,.7,['d8506a','f5e6d4','e8b04a'])):
    flowers(x,y,rx,ry,34,c)
apple(-57.4,14.2,1.05,'e0a23a')
apple(-53.2,17.9,.96)
apple(-58.6,21.6,1.0)
hammock((-57.4,14.2),(-53.2,17.9),'c9685a')
plum(-39.4,10.7,.86)
barrel(-59.8,17.4,.5,.3)
bed(-55.6,25.6,3.2,1.6,'e2a13a')
bed(-60.2,26.6,2.2,2.4,'9a6bb0')
bed(-53.0,28.4,2.2,1.2,'d8563f')
playground(-56.2,37.2)
bench(-54.6,32.5,0)
game_table(-24,6)
plum(-28,11.2,.85)
bench(-26.8,2.1,.25)
barrel(-21.6,2.4,.8,.34)
pots(-20.8,3.2,3)
cart(-27.2,38.2,.25,['d9b55d','e8cb78','c79f47'])
logs(-28.0,42.2,2.6,.1,4)
birch(-8.6,41.2,.95)
crate(-9.4,36.8,.7,.2)
crate(-8.4,37.6,.55,.7)
for y in (33.6,37.6,42.6):
    bush(-34.7,y,.55,None,['f0c44c','d8506a'])
# --- Centre
plaza(14.5,-36,2.5,warm,0,'a4604a')
hive(14.5,-36,'e2b45c')
dyes=[('b8423a','madder'),('d9b23a','weld'),('4c69a8','woad'),('d9772f','safflower'),('8a5a9a','alkanet'),('d9b23a','weld'),('b8423a','madder'),('4c69a8','woad')]
for q in range(8):
    # Eight wedges, kept off the four walks.
    a0,a1=q*pi/4,(q+1)*pi/4
    gap=lambda rad:1.0/rad
    lo,hi=2.95,6.5
    e0=(gap(lo),gap(hi)) if q%2==0 else (.05/lo*3,.05/hi*3)
    e1=(gap(lo),gap(hi)) if q%2 else (.05/lo*3,.05/hi*3)
    p=[(14.5+R*cos(a),-36+R*sin(a)) for R,a in ((lo,a0+e0[0]),(hi,a0+e0[1]),(hi,(a0+a1)/2),(hi,a1-e1[1]),(lo,a1-e1[0]))]
    p=ccw(p)
    slab(p,.17,'5a4031',.02)
    sec(14.5)
    for u,v in zip(p,p[1:]+p[:1]):
        beam(*u,.13,*v,.13,.17,'8b8177')
    c=dyes[q][0]
    for R in (3.55,4.35,5.15,5.95):
        lo_,hi_=a0+(1.25/R if q%2==0 else .3/R),a1-(1.25/R if q%2 else .3/R)
        m=max(1,int((hi_-lo_)*R/.5))
        for i in range(m):
            a=lo_+(hi_-lo_)*(i+.5)/m
            u,v=14.5+R*cos(a),-36+R*sin(a)
            bead(u,v,.32,.2,leaves[(q+1)%3],1.1,5)
            bloom(u,v,.6,c,.13)
            bloom(u+.14,v+.1,.5,c,.1)
    m=(a0+a1)/2
    body(14.5+4.8*cos(m),-36+4.8*sin(m),2.9,1.6,.5,m)
for x,y in ((8.6,-45.4),(10.2,-45.9),(11.8,-45.3)):
    hive(x,y)
plum(20.2,-45.2,1.0)
bench(8.6,-27.2,0)
bench(11.8,-27.2,0)
flowers(8.6,-23.2,2.6,2.0,46,['f2ead4','7a86c4','f0c44c'])
apple(19.6,-24.4,.95,'e0a23a')
fountain(37,-24.2)
bench(33.6,-23.4,-pi/2)
bench(40.4,-23.4,pi/2)
sheet_line((26.6,-23.4),(31.0,-23.2),[(.45,'b8423a',.95),(.45,'d9b23a',1.0),(.45,'4c69a8',.9),(.45,'8a5a9a',1.0),(.45,'488276',.95)],1.95)
pots(33.4,-20.6,4)
pots(40.8,-20.9,4)
plum(56,-22.9,.95)
birch(63.8,-23.6,.9)
flowers(48.6,-22.6,3.6,1.6,64,['d8506a','f5e6d4','e8b04a'])
bench(52.2,-21.4,0)
pots(60.2,-21.4,3)
tree_seat(14,9)
pond(17.6,-8.6,3.0,2.1)
goose(16.8,-8.8,.5,True)
goose(18.6,-8.2,2.6,True)
goose(21.6,-7.4,3.6)
goose(20.6,-5.6,4.4)
goose(13.4,-6.6,.4)
apple(8.4,-6.4,1.0)
apple(25.4,-6.6,.9,'e0a23a')
bench(11.4,-2.2,0)
pots(24.6,-2.4,4)
pots(27.2,-12.6,5)
flowers(8,-12.2,2.8,1.4,50,['d8563f','f0c44c','f2ead4'])
flowers(6.4,7.6,1.8,3.0,44,['7a86c4','f2ead4','d8b6dc'])
flowers(21.2,6.6,1.8,2.4,34,['f0c44c','d8563f'])
signpost(4.9,-1.2,[(0,'b8423a'),(pi/2,'5b8a86')])
well(56,-6)
bench(52.5,-10.6,0)
bench(60.6,-9.4,.4)
pots(49,-12.8,4)
apple(49.6,-15.2+4.4,.9)
flowers(62,-13.6,2.6,2.0,46,['d8506a','f0a6b2','f2ead4'])
bed(62.6,3.6,3.4,2.0,'pumpkin')
bed(62.2,-1.6,3.2,1.5,'cabbage')
apple(62.8,11.6,1.0)
apple(61.6,18.4,.95,'e0a23a')
logs(54.7,12.4,3.4,pi/2-.04,5,.9,'8f5a48')
logs(54.0,17.6,2.8,pi/2+.1,4,.9)
bush(50.4,3.2,.6,None,['f0c44c'])
bush(48.8,-3.6,.6,None,['d8506a'])
# Clay yard of the pottery and a kitchen garden.
sec(46)
for k in range(3):
    y=28.6+k*2.1
    with place((47.4,y,0)):
        for s in (-1,1):
            box(s*1.1,0,.3,.1,.6,.6,wood)
        box(0,0,.63,2.9,.62,.07,honey)
        for i in range(6):
            pot(-1.15+i*.46,.0,.67,.17) if k==1 else loft([[(-1.15+i*.46+q*cos(2*pi*m/8),q*sin(2*pi*m/8),.67+z) for m in range(8)] for z,q in ((0,.09),(.16,.17),(.3,.12),(.36,.15))],['c98a62','b9744f','d9a274'][(i+k)%3])
        body(0,0,2.9,.65,1)
loft([[(46.6+q*cos(2*pi*i/9),38.4+q*.8*sin(2*pi*i/9),z) for i in range(9)] for z,q in ((0,1.5),(.45,1.15),(.85,.55),(1.0,.15))],'a9694c')
body(46.6,38.4,2.3,1.9,.9)
beam(47.9,38.8,.05,47.2,38.5,1.4,.05,honey)
box(47.94,38.82,.14,.26,.05,.3,ink)
barrel(48.9,36.6,.7,.34,True)
crate(45.2,42,.7,.2)
crate(46.3,42.6,.6,-.3)
for i,crop in enumerate(('carrot','cabbage','beans')):
    bed(55.6+i*2.7,38.6,2.1,3.2,crop)
bed(56.9,43,4.4,1.4,'pumpkin')
scarecrow(60.9,42.6)
apple(57.2,30.2,.92)
hay(61.0,30.6,.62)
birch(4.6,23.4,.95)
birch(15.2,24.6,1.0)
hay(4.6,37.4,1.05)
hay(7.2,41.6,.8)
flowers(5.2,26.6,2.6,1.6,44,['f2ead4','d8563f','7a86c4'])
flowers(14.8,41,2.4,2.4,40,['f0c44c','f2ead4'])
fence((12.2,32.4),(18,32.4))
fence((12.2,37.6),(18,37.6))
fence((12.2,32.4),(12.2,34))
fence((12.2,35.6),(12.2,37.6))
fence((18,32.4),(18,37.6))
for x,y,a,c in ((14.2,34.6,.4,'eee3cd'),(16.4,35.8,2.7,'8b6b55')):
    # Goats.
    sec(x)
    with place((x,y,0),a):
        box(0,0,.55,.8,.34,.36,c,.08)
        box(.52,0,.82,.28,.18,.2,c,.04)
        beam(.36,0,.66,.48,0,.86,.15,c)
        for s in (-1,1):
            for t in (-1,1):
                box(s*.28,t*.11,.2,.08,.08,.4,'5a463c')
            beam(.46,s*.06,.92,.34,s*.12,1.14,.04,'d9c49a')
        body(0,0,1.1,.4,.9)
bush(3.6,31.8,.5)
# --- East
boards(74.6,-1.6,3.6,0,7)
boards(79.2,-1.7,3.6,0,5)
logs(76.6,1.8,3.0,0,3,1.0)
sec(84)
with place((84.6,.4,0)):
    for s in (-1,1):
        for t in (-1,1):
            beam(s*.8,t*.42,0,s*.8,-t*.2,.98,.09,wood)
    rod((-1.4,0,.88),(1.4,0,.88),.2,'a0704a',9)
    for s in (-1,1):
        rod((s*1.4,0,.88),(s*1.41,0,.88),.17,'e0ba82',9)
    box(.35,0,1.08,.03,1.0,.16,'b9bcc0')
    for t in (-1,1):
        box(.35,t*.56,1.12,.06,.06,.36,honey)
    body(0,0,2.8,.9,1.1)
for k in range(40):
    x,y=84.6+r.uniform(-1.4,1.8),.6+r.uniform(-.9,1.2)
    box(x,y,.035,.12,.07,.02,r.choice(['e8c88e','d9ae74']),0,(0,0,r.random()*3))
cart(88.6,.2,pi*.5)
for k in range(3):
    wheel(81.6+k*.95,2.9,.1*k,.22,[honey,red,honey][k])
body(82.6,2.8,3.0,.4,1)
apple(104,5.2,.95)
bench(100,3.4,0)
flowers(107.6,4.2,1.8,1.6,34,['f0c44c','d8563f'])
barrel(97.2,2.4,.85)
bush(73.4,7.6,.45,None,['d8506a'])
bush(80.2,7.8,.45,None,['f2ead4'])
bush(86.6,8.0,.45,None,['f0c44c'])
bleaching(80.6,-34,7.0,1.2,.03,'f1e8d3')
bleaching(80.8,-32.1,7.0,1.2,.0,'d8b0a4')
bleaching(89.0,-33.6,4.6,1.1,-.04,'a9c2c9')
bleaching(89.0,-31.8,4.6,1.1,.03,'f1e8d3')
crate(84.8,-30.6,.5,.4)
for x,y in ((79.4,-41.6),(86.2,-42.4),(99.6,-41.8),(107.4,-42.2)):
    apple(x,y,r.uniform(.94,1.06),r.choice(['c0392f','e0a23a']))
hay(93.2,-43.4,.95)
bench(82.6,-38.8,0)
# Skittles lawn.
sheet([(97.4,-34),(109.4,-34),(109.4,-31.4),(97.4,-31.4)],.03,'c2a676')
sec(103)
for s in (-34.05,-31.35):
    box(103.4,s,.09,12.1,.12,.18,oak)
for i,j in ((0,0),(1,-1),(1,1),(2,-2),(2,0),(2,2),(3,-1),(3,1),(4,0)):
    x,y=106.2+i*.42,-32.7+j*.26
    loft([[(x+q*cos(2*pi*m/7),y+q*sin(2*pi*m/7),z) for m in range(7)] for z,q in ((.03,.07),(.22,.11),(.42,.05),(.52,.075),(.6,.03))],'ecdcb6')
    rod((x,y,.4),(x,y,.44),.062,red,7)
for x,y,c in ((98.4,-33.1,'8a4d3c'),(98.7,-32.4,blue),(102.2,-32.9,'8a4d3c')):
    bead(x,y,.2,.16,c,1,9)
bench(100.4,-30.2,pi)
bench(103.4,-30.2,pi)
apple(73.6,19.4,.95,'a5a44c',('7f9a52','93aa5c','6c8a4a'))
boat(74.4,30.2,.18,True,'3f7480')
boat(73.4,35.0,-.12,False,'a4483d')
bollard(70.4,38.6)
bollard(76.4,38.8)
rope(71.6,39.0)
rope(75.0,22.8,.36)
crate(76.8,23.6,.75,.15)
crate(75.9,23.2,.6,.5)
barrel(77.4,21.8,.8)
sec(73)
with place((72.6,42.2,0)):
    for s in (-2,0,2):
        post(s,0,1.9,.11)
        body(s,0,.2,.2,1.9)
    rod((-2,0,1.82),(2,0,1.82),.04,honey,5)
    for i in range(17):
        rod((-1.92+i*.24,.02,1.8),(-1.92+i*.24+.12*sin(i),.12,.55),.011,'cbb68a',3)
    for j in range(6):
        rod((-1.92,.03+j*.015,1.6-j*.2),(1.92,.03+j*.015,1.56-j*.2),.011,'cbb68a',3)
    for i in range(6):
        bead(-1.7+i*.68,.13,.55,.08,'c9683d',1,5)
birch(110.2,30.6,1.0)
bench(108.4,22.4,pi/2)
flowers(109.6,18.6,1.8,1.6,34,['7a86c4','f2ead4'])
boards(110.4,38.6,3.2,.06,4)
flowers(104.0,33,1.0,4.5,44,['f0c44c','f2ead4','d8563f'])
for y in (17.4,24.4,41.6):
    bush(104.1,y,.5,None,['d8b6dc'])
# --- Lanterns
for x,y,a in ((-62.4,-35.2,pi),(-34.5,-.7,-pi/2),(-10.9,-6.4,pi),(-11.6,-19.8,0),(-62.3,1.6,0),(-51.9,29.6,0),(4.7,2.3,0),
    (13.1,-28.4,pi),(40.4,-26,pi),(54.2,-1.2,0),(53.4,26.6,pi),(91.0,2.8,0),(76.2,-35.4,0),(71.6,24.4,0)):
    lamp(x,y,a)
for k in range(len(PATHS)):
    draw_path(k)

# --- Loose greenery wherever nothing else stands
def patch(x,y,rad,c,z):
    # Flat brush-stroke of clover or longer grass, clipped by everything paved.
    n=11
    ph=r.random()*6
    q=[(x+rad*(1+.2*sin(3*a+ph)+.12*sin(5*a))*cos(a),y+rad*.72*(1+.2*sin(3*a+ph)+.12*cos(4*a))*sin(a)) for a in [2*pi*i/n for i in range(n)]]
    if all(WEST+3<u<EAST-3 and NORTH+1<v<SOUTH-1 for u,v in q):
        # Slightly concave outlines are cut as a fan of triangles.
        for u,v in zip(q,q[1:]+q[:1]):
            for t in minus([(x,y),u,v],TAKEN+RECTS,.02):
                sheet(t,z,c)
for k in range(170):
    x,y=r.uniform(WEST+3,EAST-3),r.uniform(NORTH+2,SOUTH-2)
    if clear(x,y,.6):
        c=r.choice(['5f8246','678b49','9fae5a','8aa550','56794a','a9b364'])
        rad=r.uniform(.9,2.4)
        patch(x,y,rad,c,.024+.00003*k)
        for _ in range(int(rad*7)):
            a,d=r.random()*6.3,rad*r.random()**.5
            u,v=x+d*cos(a),y+.7*d*sin(a)
            if clear(u,v,.15):
                tuft(u,v,r.uniform(.3,.5),r.choice([c,'7f9a4b']),n=5)
def rosette(x,y,s,c):
    sec(x)
    pts,fs,cs=[],[],[]
    low=tint(c,.75)
    top=tint(c,1.2)
    ph=r.random()*6
    for i in range(6):
        a=ph+i*pi/3
        k=len(pts)
        for d,w,z in ((.05,0,.04),(.6,.24,.24),(1.05,0,.12),(.6,-.24,.24)):
            pts.append((x+s*(d*cos(a)-w*sin(a)),y+s*(d*sin(a)+w*cos(a)),.02+s*z*1.6))
            cs.append(low if d<.1 else top)
        fs.append((k,k+1,k+2,k+3))
    raw(pts,fs,cs)
count=0
while count<130:
    x,y=r.uniform(WEST+2,EAST-2),r.uniform(NORTH+1.5,SOUTH-1)
    if clear(x,y,.75) and noise(x/5,y/5,11)>.48 and all(hypot(x-a,y-b)>3.4 for a,b in DOORS):
        bush(x,y,r.uniform(.38,.68),None,r.choice([None,['f0c44c'],['d8506a','f0a6b2'],['f2ead4'],['b18ac4'],['e58a48']]))
        count+=1
        # Broad leaves gather round the shrubs.
        for _ in range(4):
            a=r.random()*6.3
            u,v=x+.95*cos(a),y+.95*sin(a)
            if clear(u,v,.25):
                rosette(u,v,r.uniform(.28,.42),r.choice(['6c9350','86a65a','4f7a52','9bb060']))
count=0
while count<2000:
    x,y=r.uniform(WEST+1,EAST-1),r.uniform(NORTH+1,SOUTH-1)
    if clear(x,y,.12) and noise(x/3.4,y/3.4,5)>.42:
        tuft(x,y,r.uniform(.16,.34),n=3)
        count+=1
count=0
while count<1700:
    # Wild flowers grow in drifts.
    x,y=r.uniform(WEST+1,EAST-1),r.uniform(NORTH+1,SOUTH-1)
    n=noise(x/3.6,y/3.6,21)
    if n>.66 and clear(x,y,.12):
        sec(x)
        bloom(x,y,r.uniform(.14,.3),['f2ead4','f0c44c','b18ac4','e58a78'][int(noise(x/9,y/9,8)*3.99)],r.uniform(.06,.09))
        count+=1
for k,(a,b,w,style,_) in enumerate(ROADS):
    # Grass between the slabs, mostly by the kerb.
    f,L,rect=strip(a,b,w)
    for _ in range(int(L*(2.2 if style=='mossy' else .7))):
        x,y=f(r.random()*L,r.choice((-1,1))*(w/2-r.uniform(-.06,.2 if style!='mossy' else .95)))
        if WEST<x<EAST and NORTH<y<SOUTH and not any(within([(x-.05,y-.05),(x+.05,y-.05),(x+.05,y+.05),(x-.05,y+.05)],q) for q in TAKEN+RECTS[:k]):
            tuft(x,y,r.uniform(.14,.24),z=.06,n=3)
for k in range(60):
    x,y=r.uniform(WEST+2,EAST-2),r.uniform(NORTH+2,SOUTH-2)
    if clear(x,y,.4):
        sec(x)
        bead(x,y,.1,r.uniform(.14,.34),r.choice(greys),.7,6)

# ---------------------------------------------------------------- self check, optional dump of bodies
def inside(p,q,gap=0):
    return all((b[0]-a[0])*(p[1]-a[1])-(b[1]-a[1])*(p[0]-a[0])>gap*hypot(b[0]-a[0],b[1]-a[1]) for a,b in zip(q,q[1:]+q[:1]))
seen={}
for name,(vs,_,_) in kit.parts.items():
    for x,y,z in vs:
        y=-y
        what=None
        if .3<z:
            if any(inside((x,y),q,.03) for q in TAKEN):
                what='plot'
            elif z<2.4 and any(inside((x,y),q,.12) for q in RECTS):
                what='road'
            elif any(hypot(x-a,y-b)<3 for a,b in DOORS):
                what='door'
            elif z<2 and any(inside((x,y),p[2],.15) for p in paths):
                what='path'
        if what:
            key=(what,round(x/2)*2,round(y/2)*2)
            seen[key]=max(seen.get(key,0),round(z,1))
        # Would it stand between the camera and a hero walking on a lane or path?
        if z>1.2:
            s=(x,y-(z-1)/1.44)
            if s[1]<y-1.2 and (any(inside(s,q,.4) for q in RECTS) or any(inside(s,p[2],.4) for p in paths)):
                key=('hides',round(x/2)*2,round(y/2)*2)
                seen[key]=max(seen.get(key,0),round(z,1))
for key in sorted(seen):
    print('line check',key,seen[key])
print('line lamps',len(LAMPS),'bodies',len(bodies))
if 'YARDS_BODIES' in os.environ:
    Path(os.environ['YARDS_BODIES']).write_text(json.dumps({'bodies':bodies,'lamps':LAMPS}))
tri=sum(len(q)-2 for v in kit.parts.values() for q in v[1])
print('line triangles',tri)
kit.export('quarter-yards.blend','quarter_yards.glb')
