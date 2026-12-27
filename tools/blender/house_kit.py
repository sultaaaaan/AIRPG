"""Frame of a timber house for new city houses. Metres, local +Y towards the street, Z up.

    h=House(5,6.6,5.4,2,paint=('efc9a0','f3e0b8'),accent=('b0402c','d9a03c'),tiles=turq,shutters=('23515a','347775'))
    h.front(...); h.sides(...); h.roof(); h.room(0); h.stairs(0); ...; h.save('violin-maker','violin_maker')

Things come from the library through asset(). Every solid thing, partition and lamp also goes into the
plan inside the GLB, so Godot gets bodies and lights without a hand written list. Walks given with
walk() are checked here against those bodies before the game is started.
The stairs run along the left wall between Y 2.4 and Y -2.4 and need X below -W+2.3 free up to |Y| 3.6.
"""
import building_parts as kit
from building_parts import *

H=3.2
def hoop(x,y,z,rx,rz,c,t=.05,n=20):
    """Whole ring in the X-Z plane, arc draws only its upper half."""
    line([(x+rx*cos(k*2*pi/n),y,z+rz*sin(k*2*pi/n)) for k in range(n+1)],t,c,7)

def ring(t,z,n=12,x=0,y=0):
    return [(x+t*cos(2*pi*i/n),y+t*sin(2*pi*i/n),z) for i in range(n)]

class House:
    def __init__(self,seed,W,D,levels,paint,accent,tiles,shutters,entry=.79,orbit=31.2,focus=None,overhang=0,overhang_floor=0):
        kit.begin(seed)
        self.W,self.D,self.levels,self.paint,self.accent,self.tiles,self.entry=W,D,levels,paint,accent,tiles,entry
        self.rise=min(4.4,D*.6)
        self.top=H*levels
        kit.blue,kit.sea=shutters
        kit.lime=paint[-1]
        kit.plan.update(bodies={},lights={},routes=[],shots=[],entry=entry,orbit=orbit,
            focus_height=focus or 1.6*levels+1.8,overhang=overhang,overhang_floor=overhang_floor)

    # ---- outside ---------------------------------------------------------
    def side(self,name):
        W,D=self.W,self.D
        return place(*{'front':((0,D,0),0),'back':((0,-D,0),pi),'right':((W,0,0),-pi/2),'left':((-W,0,0),pi/2)}[name])

    def wall(self,name,j,holes,posts,skip=0,shutters=True,planters=(),stone_to=.92):
        """One storey of one side. holes: (x, sill, width, height) from the floor of the storey."""
        length=2*(self.W if name in ('front','back') else self.D)
        z=H*j
        paint=self.paint[min(j,len(self.paint)-1)]
        a,b=self.accent
        kit.section='Exterior%d'%j
        holes=[(x,z+q,w,h) for x,q,w,h in holes]
        with self.side(name):
            if skip:
                for s in (-1,1):
                    mid=s*(length/2+skip)/2
                    with place((mid,0,0)):
                        pierced_wall(length/2-skip,-.15,.3,z,z+H,[(x-mid,q,u,v) for x,q,u,v in holes if x*s>0],paint)
                box(0,-.15,z+2.85,2*skip,.3,.7,paint)
            else:
                pierced_wall(length,-.15,.3,z,z+H,holes,paint)
            if not j:
                for row in range(3):
                    n=round(length/.82)+row%2
                    for i in range(n):
                        x=length*((i+.5)/n-.5)
                        if abs(x)>skip+.4 or not skip:
                            box(x,.05,.15+row*.275,length/n-.018,.23,.266,tint('a39a86',r.uniform(.72,1.12)),.03)
            for k,(x,q,u,v) in enumerate(holes):
                window(x,.05,q,u,v,k in planters,shutters)
                box(x,.17,q+v+.09,u+.36,.12,.1,oak,.012)
                box(x,.24,q+v+.09,.17,.05,.17,b,0,(0,pi/4,0))
            for q,t,c in ((z+3.05,.24,wood),(z+(.12 if j else stone_to),.17,oak)):
                if skip and q<2:
                    for s in (-1,1):
                        box(s*(length/2+skip+.3)/2,.11,q,length/2-skip-.3,.25,t,c,.02)
                else:
                    box(0,.11,q,length+.1,.25,t,c,.02)
            if j:
                n=round(length/.34)
                for k in range(n):
                    x=((k+.5)/n-.5)*length
                    t=length/n*.46
                    poly_xz([(x-t,z+.04),(x,z-.15),(x+t,z+.04)],.25,.05,a if k%2 else b)
            for x in posts:
                box(x,.11,z+1.6,.21,.25,3.16,wood,.022)
                for q in (1.35,1.62):
                    box(x,.25,z+q,.13,.04,.13,a if (q<1.5)==(j%2==0) else b,0,(0,pi/4,0))
                for s in (-1,1):
                    if skip<abs(x+s*.6)<length/2:
                        beam(x,.12,z+2.36,x+s*.62,.12,z+2.97,.13)

    def bays(self,name,j,n,w=1.12,h=1.68,sill=.95,**more):
        """Even row of n windows with a post between them."""
        L=2*(self.W if name in ('front','back') else self.D)-.5
        self.wall(name,j,[((k+.5)*L/n-L/2,sill,w,h) for k in range(n)],[k*L/n-L/2 for k in range(n+1)],**more)

    def doorway(self,leaf='door',tints=()):
        """Open leaves folded against the wall, jambs, lintel, step and two lanterns."""
        e=self.entry
        a,b=self.accent
        kit.section='Exterior0'
        with self.side('front'):
            wide=catalog[leaf]['size'][0]
            for s in (-1,1):
                box(s*(e+.12),.1,1.3,.24,.4,2.6,oak,.03)
                for k in range(5):
                    box(s*(e+.12),.32,.6+k*.42,.15,.05,.15,(a,b)[k%2],0,(0,pi/4,0))
                box(s*(e+.14),.14,.2,.4,.52,.4,stone,.035)
                lantern(s*(e+.62),.62,2.62)
                beam(s*(e+.62),.05,3.02,s*(e+.62),.72,3.02,.07,ink)
            leaves_=(-1,1) if leaf=='gate_leaf' else (1,)
            for s in leaves_:
                # Pivot at the jamb, so a mirrored leaf is the same thing turned over by half a turn.
                x=e+.3 if s>0 else -e-.3-wide
                asset(leaf,x,.36,.08,tints=tints,size=(None,None,2.4))
            box(0,.16,2.62,2*e+.7,.36,.2,oak,.02)
            box(0,.34,.05,2*e+.5,.9,.07,stone,.014)

    def roof(self,tiles=None,over=.5,detail=True):
        kit.section='Roof'
        slope=self.rise/self.D
        kit.roof(self.W+.48,self.D+over,self.top-slope*over+.06,slope*(self.D+over),tiles or self.tiles,detail)
    def height(self,y):
        return self.top+self.rise*(1-abs(y)/self.D)
    def chimney(self,x,y):
        kit.section='Roof'
        asset('chimney',x,y,self.height(y)-.5)
    def dormer(self,x,a=1.1,tiles=None,y=None,tall=1.45,back=False):
        """Gable dormer with one window, a is half of its width."""
        kit.section='Roof'
        y=self.D-.75 if y is None else y
        with place((0,0,0),pi if back else 0):
            z0=self.height(y)-.25
            zt=z0+tall+.25
            deep=min(y-.2,(zt+a*.8-z0)*self.D/self.rise)
            with place((x,y,0)):
                pierced_wall(2*a,-.1,.2,z0,zt,[(0,z0+.42,min(1.22,2*a-.6),tall-.2)],self.paint[-1])
                window(0,.02,z0+.42,min(1.22,2*a-.6),tall-.2,False,False)
                for s in (-1,1):
                    box(s*a,.03,(z0+zt)/2,.17,.24,zt-z0,wood,.02)
                    box(s*(a-.06),-deep/2,(z0+zt)/2,.1,deep,zt-z0,self.paint[-1])
                box(0,.05,zt,2*a+.2,.26,.17,wood,.02)
            with place((x,y-deep/2+.12,0),pi/2):
                kit.roof(deep/2+.45,a+.24,zt-.02,a*.92,tiles or self.tiles,False)

    def paving(self,rows=5,c='b3a78f',back=0,side=0,earth='b39a72'):
        """Stone slabs along the street, beaten earth behind and at the right side."""
        kit.section='Yard'
        W,D=self.W,self.D
        for j in range(rows):
            n=round(W*2.4)
            for i in range(n):
                x=(i+.5+(j%2)*.4-.2)*2*(W+.5)/n-(W+.5)
                box(x,D+.3+j*.5,.045,2*(W+.5)/n-.02,.49,.105,tint(c,r.uniform(.72,1.12)),.018)
        for j in range(round(back/.6)):
            n=round((2*W+1)/1.1)
            for i in range(n):
                box((i+.5)*(2*W+1)/n-W-.5,-D-.35-j*.6,.03,(2*W+1)/n-.02,.59,.08,tint(earth,r.uniform(.84,1.08)))
        for i in range(round(side/1.1)):
            n=round((2*D+back)/1.1)
            for j in range(n):
                box(W+.85+i*1.1,D-(j+.5)*(2*D+back)/n,.03,1.09,(2*D+back)/n-.02,.08,tint(earth,r.uniform(.84,1.08)))

    # ---- inside ----------------------------------------------------------
    def board(self,w,t,c,frame):
        """Signboard over the entrance of a one storey house, it stands on the edge of the roof.
        Returns the height of its middle, draw the picture in front of Y .3 inside side('front')."""
        z=self.top+.42+t/2
        with self.side('front'):
            for s in (-1,1):
                beam(s*w*.36,.12,z-t/2-.75,s*w*.36,.12,z+t/2-.1,.13,oak)
                beam(s*w*.36,.1,z+t*.25,s*w*.36,-1.0,z+t*.1,.09,oak)
                box(s*w/2,.22,z,.14,.18,t+.14,frame,.02)
                box(0,.22,z+s*t/2,w+.14,.18,.14,frame,.02)
                bead(s*w/2,.22,z+t/2+.14,.11,gold,1,8)
            box(0,.2,z,w,.1,t,c,.02)
        return z

    def room(self,j,c='b28a58',slabs=None):
        """Floor and sills. slabs=(y0,y1,colour) lays stone in that strip instead of boards."""
        kit.section='Room%d'%j
        W,D=self.W,self.D
        with place((0,0,H*j)):
            n=round((2*D-.32)/.4)
            for k in range(n):
                y=-D+.16+(k+.5)*(2*D-.32)/n
                stone_row=slabs and slabs[0]<y<slabs[1]
                x=-W+2.2 if j and abs(y)<2.62 else -W+.16
                while x<W-.18:
                    a=min(W-.16-x,r.uniform(.5,.95) if stone_row else r.uniform(1.9,4.2))
                    box(x+a/2,y,.03,a-.012,(2*D-.32)/n-.01,.074,tint(slabs[2] if stone_row else c,r.uniform(.8,1.1)),.008)
                    x+=a
            for s in (-1,1):
                box(s*(W-.14),0,.21,.28,2*D,.42,wood,.02)
                if not j:
                    box(s*(W+self.entry)/2,D-.14,.21,W-self.entry,.28,.42,wood,.02)
            if j:
                box(0,D-.14,.21,2*W,.28,.42,wood,.02)
            box(0,-D+.14,.21,2*W,.28,.42,wood,.02)

    def stairs(self,j,knob=None):
        kit.section='Room%d'%j
        sx=-self.W+1.33
        def baluster(x,y,z,h=.95):
            loft([[(x+t*cos(q*pi/3),y+t*sin(q*pi/3),z+h*u) for q in range(6)] for u,t in ((0,.05),(.3,.034),(.52,.062),(.75,.034),(1,.05))],oak)
        with place((0,0,H*j)):
            for k in range(18):
                h=.09+k*H/18
                y=2.31-k*4.8/18
                box(sx,y,h,1.64,.279,.183,honey,.022)
                if k%2==0:
                    baluster(sx+.795,y,h+.09,.86)
            beam(sx+.79,2.41,.966,sx+.79,-2.44,4.19,.12)
            bead(sx+.79,2.41,1.12,.1,knob or self.accent[1])
        kit.section='Room%d'%(j+1)
        with place((0,0,H*(j+1))):
            box(sx+.86,0,.94,.13,4.8,.11,honey,.02)
            for k in range(13):
                baluster(sx+.86,-2.3+k*.383,.05,.86)
        kit.section='Room%d'%j

    def wall_x(self,x0,x1,y,h=2.0):
        partition((x0+x1)/2,y,x1-x0,h)
        kit.solid_box((x0+x1)/2,y,0,x1-x0,.2,h)
    def wall_y(self,x,y0,y1,h=2.0):
        with place((x,(y0+y1)/2,0),pi/2):
            partition(0,0,y1-y0,h)
            kit.solid_box(0,0,0,y1-y0,.2,h)
    def arm(self,x,y,dx,dy,z=2.0):
        """Lantern on an arm above a partition."""
        box(x,y,z+.3,.1,.1,.75,wood)
        beam(x,y,z+.6,x+dx,y+dy,z+.6,.06,ink)
        lantern(x+dx,y+dy,z+.06)

    # ---- checks and output -----------------------------------------------
    def walk(self,j,a,b,label):
        kit.plan['routes'].append([a[0],H*j,a[1],b[0],b[1],label])
    def shot(self,j,x,y,label):
        kit.plan['shots'].append([x,H*j,y,label])
    def save(self,blend,glb):
        body=.42
        def blocked(j,a,b):
            hits=[]
            rows=kit.plan['bodies'].get('Room%d'%j,[])
            if not j:
                rows=rows+[q for k,v in kit.plan['bodies'].items() if not k.startswith('Room') for q in v]
            for q in rows:
                if q[1]-q[4]/2>H*j+1.7:
                    continue
                c,s=cos(q[6]),sin(q[6])
                for i in range(41):
                    x,y=a[0]+(b[0]-a[0])*i/40-q[0],a[1]+(b[1]-a[1])*i/40-q[2]
                    if abs(x*c-y*s)<q[3]/2+body and abs(x*s+y*c)<q[5]/2+body:
                        hits.append([round(v,2) for v in q])
                        break
            return hits
        W,D=self.W,self.D
        tests=[(round(q[1]/H),(q[0],q[2]),(q[3],q[4]),q[5]) for q in kit.plan['routes']]
        tests.append((0,(0,D+2.2),(0,D-2.2),'door'))
        for j in range(self.levels):
            tests.append((j,(0,0),(0,.01),'centre %d'%j))
            if self.levels>1:
                tests+=[(j,(-W+1.33,3.17),(-W+1.33,3.0),'stairs %d front'%j),(j,(-W+1.33,-3.15),(-W+1.33,-3.0),'stairs %d back'%j)]
        for j,a,b,label in tests:
            for q in blocked(j,a,b):
                print('line BLOCKED',label,'by body',q)
        for name,rows in kit.plan['bodies'].items():
            if name.startswith('Room'):
                for q in rows:
                    c,s=abs(cos(q[6])),abs(sin(q[6]))
                    if abs(q[0])+(q[3]*c+q[5]*s)/2>W-.19 or abs(q[2])+(q[3]*s+q[5]*c)/2>D-.19:
                        print('line in the outer wall',name,[round(v,2) for v in q])
        kit.export(blend+'.blend',glb+'.glb')
