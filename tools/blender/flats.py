"""Ready flats of four for the upper floor of a 13.2 by 10.8 m house from house_kit.py. Two plans, own colours."""
from house_kit import *

def flat_a(h,j,a,b,c,milk='f4e6c8'):
    """Living room in front, two bedrooms behind. a, b, c: main, second and accent colour."""
    kit.section='Room%d'%j
    with place((0,0,3.2*j)):
        h.wall_x(-1.75,3.05,-.95)
        h.wall_x(4.35,6.4,-.95)
        h.wall_y(1.3,-5.2,-.95)
        asset('dresser',-1.2,-.55,size=(1.4,.55,None),tints=[a,milk])
        asset('cupboard',2.05,-.5,tints=[a,b])
        asset('stove_small',5.4,-.85,tints=[b,milk])
        asset('table_round',1.6,2.8,tints=[c])
        asset('supper',1.6,2.8,.88,k=.75,tints=[b])
        for q in (0,pi/2,pi,-pi/2):
            asset('chair',1.6-1.15*sin(q),2.8+1.15*cos(q),0,q+pi,tints=[(a,c)[q in (0,pi)]])
        asset('rug_round',1.6,2.8,.07,k=1.2,tints=[a,c])
        asset('sofa',5.85,3.0,0,pi/2,tints=[c,b])
        asset('shelf_books',5.5,4.95,0,pi)
        asset('clock',3.9,4.95,0,pi)
        asset('chest',-1.6,4.85,0,pi,tints=[a])
        asset('coat_rack',-3.4,5.05,0,pi,tints=[a,c])
        asset('bed_double',-.75,-4.1,tints=[a,milk])
        for s in (-1,1):
            asset('nightstand',-.75+s*1.25,-4.9)
        asset('wardrobe',-3.55,-4.9,tints=[c,milk])
        asset('rug',-.9,-2.4,.07,pi/2,size=(1.1,2.2,None),tints=[b,c])
        asset('bed_single',2.05,-4.15,tints=[c,milk])
        asset('bed_single',5.75,-4.15,tints=[b,c])
        asset('nightstand',3.0,-4.9)
        asset('toys',3.9,-3.1,.09,.5)
        h.arm(1.3,-1.4,-.45,0)
        h.arm(3.05,-.95,0,-.45)
        h.arm(-1.75,-.95,-.4,.2)
        asset('post_lamp',4.5,1.0,0,pi)
    h.walk(j,(-3.2,3.8),(-.3,1.1),'living')
    h.walk(j,(-3.0,3.5),(-2.9,-3.0),'parents')
    h.walk(j,(3.7,.5),(3.7,-2.4),'children')
    h.shot(j,-.4,1.1,'living')

def flat_b(h,j,a,b,c,milk='f4e6c8'):
    """Kitchen behind, living corner in front, bedrooms on the right."""
    kit.section='Room%d'%j
    with place((0,0,3.2*j)):
        h.wall_y(1.1,.9,5.2)
        h.wall_x(1.1,3.0,-1.2)
        h.wall_x(4.3,6.4,-1.2)
        h.wall_y(1.1,-5.2,-1.2)
        asset('stove_kitchen',-1.4,-4.7,size=(2.2,None,None))
        asset('cupboard',-3.5,-4.85,tints=[a,b])
        asset('table',-1.6,-1.9,size=(2.0,1.0,None))
        asset('supper',-1.6,-1.9,.92,k=.9,tints=[c])
        for s in (-1,1):
            asset('chair',-2.1,-1.9+s*.95,0,pi if s>0 else 0,tints=[a])
            asset('chair',-1.1,-1.9+s*.95,0,pi if s>0 else 0,tints=[c])
        asset('dresser',.75,-3.3,0,pi/2,tints=[b,milk])
        asset('rug',-1.7,3.1,.07,pi/2,tints=[b,c])
        asset('sofa',-1.7,4.75,0,pi,tints=[a,c])
        asset('armchair',.45,3.4,0,pi/2,tints=[c,b])
        asset('chest',-3.4,4.85,0,pi,tints=[b])
        asset('bed_double',5.25,1.9,0,pi/2,tints=[a,milk])
        asset('nightstand',6.0,.55,0,pi/2)
        asset('wardrobe',2.1,4.85,0,pi,tints=[b,milk])
        asset('rug',3.0,2.0,.07,tints=[c,b],size=(1.2,2.4,None))
        asset('shelf_books',4.4,4.95,0,pi)
        asset('bed_bunk',5.8,-3.9,tints=[c,milk])
        asset('rug_round',3.6,-3.2,.07,k=.85,tints=[a,c])
        asset('toys',3.6,-3.3,.09,.4)
        asset('chest',2.2,-4.8,tints=[a])
        h.arm(1.1,.9,-.45,0)
        h.arm(1.1,-1.2,-.45,0)
        h.arm(4.3,-1.2,0,-.45)
        asset('post_lamp',3.0,.3)
    h.walk(j,(-3.6,3.4),(-.2,.1),'living')
    h.walk(j,(0,-.1),(2.2,-.1),'parents')
    h.walk(j,(3.65,-.3),(3.65,-2.6),'children')
    h.shot(j,-.4,.2,'living')

def flat_c(h,j,cx,front,a,b,c,milk='f4e6c8'):
    """Flat of four, 10.5 by 7.6 m, for a deep house with a corridor along X. It lies between Y .95 and 8.5,
    on the other side of the corridor when front is False. The door is at cx."""
    s=1 if front else -1
    kit.section='Room%d'%j
    with place((cx,0,3.2*j),0 if front else pi):
        h.wall_x(-5.25,-.7,.95)
        h.wall_x(.7,5.25,.95)
        for u,v in ((.95,1.85),(3.2,5.2),(6.5,8.5)):
            h.wall_y(1.7,u,v)
        h.wall_x(1.7,5.2,4.5)
        asset('stove_small',-4.35,7.7,0,pi,tints=[b,milk])
        asset('cupboard',-2.5,8.1,0,pi,tints=[a,b])
        asset('dresser',-.5,8.1,0,pi,tints=[c,milk])
        asset('rug_round',-2.4,4.7,.07,k=1.1,tints=[a,c])
        asset('table_round',-2.4,4.7,tints=[c])
        asset('supper',-2.4,4.7,.88,k=.75,tints=[a])
        for q in (0,pi/2,pi,-pi/2):
            asset('chair',-2.4-1.15*sin(q),4.7+1.15*cos(q),0,q+pi,tints=[(a,b)[q in (0,pi)]])
        asset('sofa',-4.65,2.6,0,-pi/2,tints=[a,c])
        asset('shelf_books',-2.4,1.3)
        asset('bed_bunk',3.85,3.72,0,pi/2,tints=[c,milk])
        asset('toys',4.2,1.75,.07,.3)
        asset('bed_double',3.9,7.35,0,pi/2,tints=[a,milk])
        asset('wardrobe',4.1,4.98,tints=[b,milk])
        h.arm(1.7,3.2,-.45,0)
        h.arm(1.7,6.5,.45,0)
        h.arm(-.7,.95,0,.45)
    p=lambda u,v:(cx+s*u,s*v)
    h.walk(j,p(0,0),p(0,2.5),'flat %d %d'%(cx,s))
    h.walk(j,p(0,2.5),p(3.4,2.5),'children %d %d'%(cx,s))
    h.walk(j,p(.3,2.5),p(.3,5.85),'living %d %d'%(cx,s))
    h.walk(j,p(.3,5.85),p(3.1,5.85),'parents %d %d'%(cx,s))

def flat_d(h,j,cx,front,a,b,c,milk='f4e6c8',five=False,left=4.1,off=0):
    """Flat of four or five, 8.35 by 6.4 m, for a house 15 m deep with a corridor along X.
    It lies between Y .95 and 7.35, on the other side of the corridor when front is False. The door is at cx.
    left is the distance from the door to the wall of the living room, off moves the flat away from the corridor."""
    s=1 if front else -1
    t=-2.2+(4.1-left)*.7
    kit.section='Room%d'%j
    with place((cx,s*off,3.2*j),0 if front else pi):
        h.wall_x(-left,-.65,.95)
        h.wall_x(.65,4.1,.95)
        for u,v in ((.95,1.25),(2.6,4.2),(5.4,7.3)):
            h.wall_y(.95,u,v)
        h.wall_x(.95,4.1,4.0)
        asset('stove_small',.9-left,6.5,0,pi,tints=[b,milk])
        asset('cupboard',-1.45+(4.1-left)*.25,6.95,0,pi,tints=[a,b],size=(1.7,None,None))
        asset('dresser',.15,6.95,0,pi,tints=[c,milk],size=(1.2,None,None))
        asset('rug_round',t,4.2,.07,k=.95,tints=[a,c])
        asset('table_round',t,4.2,tints=[c],k=.9)
        asset('supper',t,4.2,.8,k=.68,tints=[a])
        for q in (0,pi/2,pi,-pi/2):
            asset('chair',t-1.05*sin(q),4.2+1.05*cos(q),0,q+pi,tints=[(a,b)[q in (0,pi)]])
        asset('sofa',.55-left,2.1,0,-pi/2,tints=[a,c])
        asset('shelf_books',-1.9+(4.1-left)*.4,1.3)
        asset('bed_bunk',2.75,3.25,0,pi/2,tints=[c,milk])
        if five:
            asset('cradle',-.0,5.9,0,pi/2,tints=[c])
        asset('toys',3.6,1.6,.07,.3)
        asset('bed_double',2.85,6.2,0,pi/2,tints=[a,milk])
        asset('wardrobe',3.4,4.46,tints=[b,milk])
        h.arm(.95,3.3,-.45,0)
        h.arm(.95,5.9,.45,0)
        h.arm(-.65,.95,0,.45)
    p=lambda u,v:(cx+s*u,s*(v+off))
    h.walk(j,(cx,0),p(0,1.92),'flat %d %d %d'%(j,cx,s))
    h.walk(j,p(0,1.92),p(2.4,1.92),'children %d %d %d'%(j,cx,s))
    h.walk(j,p(.1,1.92),p(.1,4.8),'living %d %d %d'%(j,cx,s))
    h.walk(j,p(.1,4.8),p(2.0,4.8),'parents %d %d %d'%(j,cx,s))

def four_flats(h,j,looks):
    """Corridor and four flats on an upper floor of a 21 by 15 m house."""
    h.room(j,'a77a50')
    for k,(cx,front) in enumerate(((-2.25,True),(6.1,True),(-2.25,False),(6.1,False))):
        flat_d(h,j,cx,front,*looks[k])
    with place((0,0,3.2*j)):
        for s in (-1,1):
            for x in (-6.4,1.92):
                h.wall_y(x,min(s*.95,s*7.3),max(s*.95,s*7.3))
        asset('bench',9.9,0,0,pi/2,tints=[looks[0][0]])
        asset('rug',-4.3,0,.07,tints=[looks[1][0],looks[1][1]],k=.8)
        h.arm(-6.4,.95,-.45,0)
        h.arm(1.92,.95,0,-.42)
        h.arm(8.4,-.95,0,.42)
    h.walk(j,(-7.3,-3.5),(-7.3,3.6),'landing %d'%j)
    h.walk(j,(-7.3,0),(8.6,0),'corridor %d'%j)

def side_flat(h,front,w,way,a,b,c,milk='f4e6c8'):
    """Flat of three on the upper floor of a 16.8 by 12.9 m house, two of them share the floor.
    The wall between them is at w, way is the line from the door to the bedrooms, both measured towards the outer wall."""
    s=1 if front else -1
    kit.section='Room1'
    def put(name,x,y,q=0,z=0,**more):
        asset(name,x,s*y,z,q if front else pi-q,**more)
    def wall(x,u,v):
        h.wall_y(x,min(s*u,s*v),max(s*u,s*v))
    with place((0,0,3.2)):
        wall(-4.3,w,way-.65)
        wall(-4.3,way+.65,6.25)
        for u,v in ((w,way-.6),(way+.6,4.0),(5.2,6.25)):
            wall(2.6,u,v)
        h.wall_x(2.6,8.2,s*3.1)
        put('stove_small',-3.4,5.45,pi,tints=[b,milk])
        put('cupboard',-1.7,5.88,pi,tints=[a,b])
        put('dresser',.2,5.9,pi,tints=[c,milk])
        put('rug_round',-1.2,3.76,z=.07,tints=[a,c])
        put('table_round',-1.2,3.76,tints=[c])
        put('supper',-1.2,3.76,z=.88,k=.75,tints=[a])
        for q in (0,2.1,-2.1):
            put('chair',-1.2-1.1*sin(q),3.76+1.1*cos(q),q+pi,tints=[a])
        put('sofa',-1.7,w+.48,tints=[a,c])
        put('shelf_books',-3.42,w+.32)
        put('bed_single',6.9,w+.72,pi/2,tints=[c,milk])
        put('wardrobe',4.2,w+.42,tints=[a,milk])
        put('table_small',7.6,2.4,pi/2,size=(1.2,.7,None))
        put('toys',4.8,2.5,z=.07)
        put('bed_double',6.9,4.8,pi/2,tints=[a,milk])
        put('chest',4.6,3.6,tints=[b])
        put('armchair',4.2,5.7,pi,tints=[c,a])
        h.arm(-4.3,s*(way+.65),.45,0)
        h.arm(2.6,s*(way+.7),-.45,0)
        h.arm(2.6,s*5.3,.45,0)
        h.arm(2.6,s*(way-.65),.45,0)
    p=lambda x,y:(x,s*y)
    h.walk(1,p(-5.4,way),p(1.6,way),'flat %d'%s)
    h.walk(1,p(1.6,way),p(5.0,way),'child %d'%s)
    h.walk(1,p(1.6,way),p(1.6,4.6),'living %d'%s)
    h.walk(1,p(1.6,4.6),p(5.2,4.6),'parents %d'%s)
