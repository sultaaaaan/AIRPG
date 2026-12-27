from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import building_parts as kit
from building_parts import *

kit.begin(19)
W,D = 8.40,6.45
FRONT_WINDOWS=[-6.98,-4.95,-2.95,3.04,5.72]

def wall(length,upper,front=0):
    z=3.2 if upper else 0
    bays=round(length/3.15)
    if front:
        openings=[(x-front,1.01,1.39,1.62) for x in FRONT_WINDOWS if x*front>0]
    else:
        openings=[(length*((i+.5)/bays-.5),z+(.73 if upper else .96),1.24,1.76)
                  for i in range(bays) if upper or i%2==0]
    pierced_wall(length,-.16,.31,z,z+3.2,openings,cream if upper else lime)
    if not upper:
        for row in range(3):
            count=round(length/.87)+row%2
            a=length/count
            for i in range(count):
                box(-length/2+(i+.5)*a,.04,.16+row*.267,a-.019,.22,.263,tint(stone,r.uniform(.68,1.14)),.033)
    for h in [.12,3.05]:
        box(0,.10,z+h,length+.11,.26,.24,wood,.024)
    for i in range(bays+1):
        x=length*(i/bays-.5)
        if front<0 and i==1:
            x=.72
        box(x,.11,z+1.6,.195,.23,3.15,wood,.025)
        if i<bays:
            xx=length*((i+.5)/bays-.5)
            for s in (-1,1):
                beam(xx+s*(length/bays*.5-.05),.125,z+2.08,xx+s*(length/bays*.5-.72),.135,z+2.97,.14)
            if not front and (upper or i%2==0):
                window(xx,.05,z+(.73 if upper else .96),1.24,1.76,upper and i%2==0)


kit.section='Roof'
roof(W+.58,D+.66,6.59,3.83,tiles)
# Tall projecting guild gable with a pair of smaller roof windows.
for x in [-5.57,0,5.57]:
    big=x==0
    half=2.51 if big else 1.28
    depth=3.61 if big else 2.1
    y=3.98 if big else 4.27
    z=8.82 if big else 8.18
    rise=2.25 if big else 1.25
    with place((x,y,0)):
        for sign in [-1,1]:
            box(sign*(half-.465),0,(z+6.25)/2,.18,2*depth-.95,z-6.25,lime)
        holes=[(u,6.99,.84,1.43) for u in [-1.09,0,1.09]] if big else [(0,7.1,.78,.89)]
        pierced_wall(2*half-.75,depth-.56,.19,6.25,z,holes,lime)
        box(0,depth-1.12,6.8 if big else 7.02,2*half-.78,1.32,.13,oak)
    with place((x,y,0),pi/2):
        roof(depth,half,z,rise,turq,False)
    with place((x,y+depth-.3,0)):
        box(0,0,z-.12,2*half-.53,.22,.22,wood,.03)
        for s in [-1,1]:
            box(s*(half-.43),0,(z+6.39)/2,.2,.21,z-6.25,wood)
            beam(s*(half-.12),.23,z-.08,0,.23,z+rise,.17,honey)
        if big:
            for u in [-1.09,0,1.09]:
                window(u,.08,6.99,.84,1.43,False,False)
            for s in [-1,1]:
                beam(s*1.86,.18,z,0,.18,z+1.73,.12)
                beam(s*1.88,.18,z,0,.18,z+.38,.12)
                beam(s*1.43,.1,6.6,s*1.74,-.72,5.93,.24)
            rod((0,.18,z+.85),(0,.35,z+.85),.62,blue,16)
            arc(0,.39,z+.85,.58,.58,brass,.048)
            arc(0,.39,z+.85,.58,-.58,brass,.048)
            crest(0,.38,z+.85,.61)
            rod((0,.26,z+rise-.12),(0,.26,z+rise+1.15),.094,brass,8,.015)
            bead(0,.26,z+rise+.47,.16,gold)
            box(0,0,6.56,4.56,.42,.33,wood,.04)
        else:
            window(0,.09,7.1,.78,.89,False,False)

for x,y,base in [(-6.85,-1.23,8.72),(6.68,-2.58,7.95)]:
    box(x,y,base+1.55,1.01,1.01,3.35,wood)
    for i in range(13):
        with place((x,y,base+.243*i),pi/2*(i%2)):
            for s in [-1,1]:
                for t in [-1,1]:
                    box(.279*s,.274*t,0,.548,.54,.235,r.choice(['945340','b16b50','c08462']),.024)
    for dz in [2.81,3.18]:
        box(x,y,base+dz,1.38,1.38,.21,stone,.035)
    for s in [-1,1]:
        rod((x+.28*s,y,base+3.26),(x+.28*s,y,base+3.9),.205,oak,9,.27)
        rod((x+.28*s,y,base+3.88),(x+.28*s,y,base+4.04),.291,ink,9)

for j in range(2):
    kit.section='Exterior'+str(j)
    y=D+.27*j
    with place((0,-y,0),pi):
        wall(W*2,j)
    for s in [-1,1]:
        with place((s*W,0,0),-s*pi/2):
            wall(y*2,j)
    with place((0,y,0)):
        if j:
            wall(W*2,True)
            for x in [-7.99,-6.2,-5,-3.3,-1.68,0,1.68,3.3,5,6.2,7.99]:
                box(x,0,3.12,.24,1.1,.24,oak,.025)
                beam(x,.43,3.07,x,-.59,2.42,.165,wood)
            box(0,.14,6.34,W*2+.55,.51,.27,oak,.027)
            box(0,.22,3.36,W*2+.51,.25,.084,honey)
        else:
            for s in [-1,1]:
                with place((s*(W+.93)*.5,0,0)):
                    wall(W-.93,0,s*(W+.93)*.5)
                box(s*.879,.015,1.13,.23,.38,2.28,wood,.02)
                for k in range(6):
                    box(s*1.06,.17,.198+k*.332,.34,.44,.318,tint(stone,r.uniform(.8,1.12)),.034)
                for k in range(6):
                    a=(k+.5)*pi/12
                    box(s*1.085*cos(a),.19,1.99+.89*sin(a),.326,.43,.258,stone,.02,(0,-a*s,0))
            box(0,-.1,2.92,2.07,.25,.56,wood)
            box(0,.24,2.96,.32,.5,.39,cream,.04)
            box(0,.12,.079,2.31,.86,.16,stone,.042)
            for x in [-1.58,1.58]:
                beam(x,0,2.61,x,.75,2.6,.076,ink)
                lantern(x,.65,2.04)
            # Bay windows facing the market; the left sill marks the game entrance.
            for x in FRONT_WINDOWS:
                window(x,.28,1.01,1.39,1.62,x==-6.98,False)
            box(-4.95,.51,.866,1.7,.42,.12,brass,.025)
kit.section='Door'
# Absolute coordinates. The entire panel is attached to the game shutter.
with place((0,D,0)):
    poly_xz([(-.819,0),(.819,0)]+[(.819*cos(pi*i/18),1.99+.82*sin(pi*i/18)) for i in range(19)],0,.18,wood)
    for i in range(-4,5):
        x=i*.172
        h=1.96+sqrt(.79**2-x*x)
        box(x,.109,h*.5,.163,.064,h,blue,.009)
    arc(0,.155,1.98,.79,.79,wood,.077)
    for h in [.41,1.66]:
        box(-.188,.156,h,1.17,.08,.139,ink,.018)
        for x in [-.63,-.35,.17]:
            bead(x,.212,h,.042,brass)
    rod((.48,.17,1.04),(.48,.25,1.04),.134,brass,10)
    arc(.48,.276,.94,.098,.1,gold,.023)
    arc(.48,.276,.94,.098,-.1,gold,.023)
    crest(0,.16,2.12,.47)

kit.section='Display'
def canopy(x,y,z,width):
    with place((x,y,z)):
        for s in [-1,1]:
            beam(s*width*.48,.02,z*-.47,s*width*.48,2.22,-.48,.075,ink)
        rod((-width/2,2.23,-.51),(width/2,2.23,-.51),.072,oak)
        for i in range(13):
            a=(i/13-.5)*width
            b=a+width/13
            color=red if i%2==0 else cream
            for k in range(7):
                u=k/7
                v=(k+1)/7
                def corner(t):
                    return (t*2.27,-.51*t-.19*sin(t*pi))
                y1,h1=corner(u)
                y2,h2=corner(v)
                box((a+b)/2,(y1+y2)/2,(h1+h2)/2,b-a+.004,sqrt((y2-y1)**2+(h2-h1)**2)+.012,.061,color,0,(atan2(h2-h1,y2-y1),0,0))
            poly_xz([(a,-.68)]+[((a+b)/2+(b-a)*.5*cos(pi-pi*k/8),-.68-.171*sin(pi*k/8)) for k in range(1,9)]+[(b,-.5),(a,-.5)],2.26,.062,color)
            box((a+b)/2,2.30,-.59,b-a,.028,.035,brass)
canopy(4.17,D+.3,2.91,4.92)
# Hanging sign reads in both directions down the alley.
with place((-2.24,D+1.39,0),-pi/2):
    box(.22,0,2.94,2.48,.105,.117,ink)
    arc(.57,0,2.96,.57,-.53,ink,.06)
    bead(-1.05,0,2.94,.118,brass)
    for s in [-1,1]:
        rod((s*.46,0,2.52),(s*.46,0,2.93),.028,brass)
    rod((0,-.084,2.06),(0,.084,2.06),.803,wood,12)
    for s in [-1,1]:
        rod((0,s*.087,2.06),(0,s*.126,2.06),.729,brass,12)
        rod((0,s*.13,2.06),(0,s*.16,2.06),.654,blue,12)
        crest(0,.179*s-.04,2.06,.73)
        for u in [-1,1]:
            bead(.43*u,.18*s,2.06,.059,cream)


def bolt(x,y,z,t,i,vertical=False):
    u=Vector((x,y,z))
    v=Vector((0,0,.72) if vertical else (0,.44,0))
    rod(u-v,u+v,t,cloth[i%8],12)
    rod(u-v*1.06,u+v*1.06,t*.38,wood,10)
    for k in [-.65,.65]:
        rod(u+v*k,u+v*(k+.12),t*1.048,brass,12)

table(3.72,D+1.1,3.69,1.08)
for i in range(6):
    x=2.35+i*.54
    c=cloth[i]
    box(x,D+1.65,.66,.51,.08,.7,c)
    for h in [.4,.48]:
        box(x,D+1.7,h,.51,.028,.028,cream)
    bolt(x,D+1.11,1.18,.242,i)
for x in [-7.7,6.98]:
    pot(x,D+.98,.083,.59)
    bouquet(x,D+.98,1.06,.58,35)
for i in range(4):
    x=-4.09+i*.48
    bolt(x,D+.72,.86+r.random()*.13,.22,(i+2)%8,True)
for z in [.4,.8]:
    box(-3.37,D+.97,z,2.03,.12,.14,wood,.018)
for s in [-1,1]:
    box(-3.37+s*.98,D+.67,.54,.14,.85,.9,oak)
# Vine trails on both corners, leaves in broken masses.
for s in [-1,1]:
    for j in range(3):
        last=(s*8.34,D+.49,6.25)
        for i in range(12+j*4):
            x=s*(8.31-.1*j-.085*i+.18*sin(.56*i))
            z=6.24-i*(.114+.042*j)
            p=(x,D+.58,z)
            rod(last,p,.026,wood,5)
            last=p
            for k in range(3):
                bead(x+r.uniform(-.22,.22),D+.59+r.random()*.21,z+r.uniform(-.19,.19),r.uniform(.13,.23),r.choice(leaves),.94,5)
    rod((s*8.35,D+.42,.21),(s*8.35,D+.42,6.5),.101,'6b5042')
    for z in range(1,7):
        rod((s*8.35,D+.42,z),(s*8.35,D+.42,z+.089),.13,brass)
# Local slabs bridge the old blockout road to the shop.
kit.section='Street'
for j in range(16):
    for i in range(29):
        x=(i-14)*.9+(j%2)*.43
        y=D+.23+j*.48
        box(x,y,.045,.896,.476,.109,tint(stone,r.uniform(.66,1.1)),.023)
for i in range(22):
    for s in [-1,1]:
        box(s*(W+.55),D-.39-i*.63,.055,1.05,.62,.1,stone,.029)


def shelving(x,y,i):
    with place((x,y,0)):
        box(0,-.36,1.24,2.92,.12,2.42,wood)
        for s in [-1,1]:
            box(s*1.39,0,1.24,.16,.94,2.47,oak,.023)
        for j in range(4):
            h=.22+j*.55
            box(0,0,h,2.93,.97,.115,honey,.02)
            if (j+i)%2:
                for k in range(5):
                    bolt((k-2)*.514,0,h+.273,.216,i+j+k)
            else:
                for k in range(3):
                    for u in range(3):
                        c=cloth[(i+k+u+j)%8]
                        box((k-1)*.85+r.uniform(-.05,.05),.02,h+.14+.145*u,.78,.86,.143,c,.042)
        box(0,0,2.46,3,1,.18,honey,.03)
        for k in [-1,1]:
            box(k*.65,.52,1.33,.25,.06,.127,brass,.015)

def floorboards(upper):
    for k in range(32):
        y=(k-15.5)*.393
        start=-W+.16
        if upper and abs(y)<2.58:
            start=-W+2.18
        while start<W-.19:
            length=min(W-.16-start,r.uniform(2.28,4.74))
            box(start+length/2,y,.028,length-.009,.39,.071,tint('95623f',r.uniform(.77,1.08)),.009)
            start+=length
    for s in (-1,1):
        box(s*(W-.13),0,.21,.27,D*2,.39,oak,.032)
        box(s*(W+.85)*.5,D-.13,.21,W-.85,.27,.4,oak,.035)
    box(0,-D+.16,.22,W*2,.29,.45,oak,.025)

kit.section='Room0'
floorboards(False)
runner(0,2.54,.088,2.77,5.56,red)
# Main cutting desk with ledger, shears and brass weighing pan.
table(1.63,-1.68,4.1,1.04)
box(1.63,-1.68,.49,3.8,.9,.75,wood,.045)
for i in range(6):
    box(.08+.618*i,-1.216,.492,.555,.068,.56,oak,.021)
    box(.08+.618*i,-1.17,.492,.45,.033,.46,honey,.014)
    bead(.08+.618*i,-1.132,.55,.061,brass)
for i in range(3):
    bolt(.06+.45*i,-1.72,1.15,.213,3+i)
box(1.94,-1.68,.935,.96,.86,.03,cream,0,(0,0,.12))
for i in range(6):
    box(1.9,-1.96+i*.109,.956,.65,.012,.007,oak)
for s in [-1,1]:
    rod((2.55+s*.09,-1.98,.95),(2.55-s*.09,-1.5,.95),.029,ink)
    for k in range(9):
        a=k*2*pi/9
        b=(k+1)*2*pi/9
        rod((2.55-s*.09+.08*cos(a),-1.45+.09*sin(a),.95),
            (2.55-s*.09+.08*cos(b),-1.45+.09*sin(b),.95),.016,brass,5)
rod((3.12,-1.7,.926),(3.12,-1.7,1.1),.225,brass)
rod((3.12,-1.7,1.1),(3.12,-1.7,1.26),.14,brass,12,.34)
stool(1.74,-2.74)
for i in range(3):
    shelving((i-1)*3.4,-D+.87,i*2)
partition(3.18,-3.65,5.78,2.52)
for i in range(6):
    x=1+i*.85
    box(x,-3.51,1.36,.75,.08,1.91,cloth[i])
    for j in [0,1]:
        box(x,-3.45,.54+j*.13,.75,.027,.049,cream)
    rod((x-.42,-3.47,2.31),(x+.42,-3.47,2.31),.065,brass)
box(4.94,-4.7,.6,1.25,1.18,1.1,oak,.034)
for i in [-1,1]:
    box(4.94+i*.42,-4.7,.62,.12,1.22,1.15,wood)
# A wall of samples and two low side cabinets.
for side in [-1,1]:
    with place((side*(W-.53),1.82,0),-side*pi/2):
        if side>0:
            for i in range(3):
                shelving((i-1)*3.13-1.11,0,i+3)
        else:
            for k in range(7):
                box(k*.52+.98,0,1.07,.48,.07,1.97,cloth[k])
                rod((k*.52+.73,0,2.08),(k*.52+1.23,0,2.08),.047,oak)
sx=-W+1.33
for k in range(18):
    h=.09+k*3.2/18
    y=2.31-k*4.8/18
    box(sx,y,h,1.64,.279,.183,honey,.022)
    box(sx,y,h+.096,.98,.275,.02,blue)
    for s in [-1,1]:
        box(sx+s*.456,y,h+.11,.041,.27,.012,brass)
    if k%2==0:
        rod((sx+.795,y,h),(sx+.795,y,h+.95),.052,oak)
        bead(sx+.795,y,h+.95,.073,brass)
beam(sx+.79,2.41,.966,sx+.79,-2.44,4.19,.12)
for x,y in [(-4.8,-5.15),(5.9,4.87)]:
    pot(x,y,.071,.58)
    bouquet(x,y,1.02,.58,27)
kit.section='Room1'
with place((0,0,3.2)):
    floorboards(True)
    runner(0,0,.086,1.5,8.2,blue)
    for s in [-1,1]:
        x=s*(W*.5+(.06 if s<0 else .55))
        c=red if s<0 else sea
        for t in [-1,1]:
            with place((s*1.05,t*(D-1.12)*.5,0),pi*.5):
                partition(0,0,D-2.72,2.32)
        y=-D+2.93
        box(x,y,.35,1.56,2.2,.52,wood,.04)
        box(x,y,.62,1.46,2.12,.26,cream,.07)
        box(x,y+.34,.78,1.49,1.4,.16,c,.046)
        for k in range(2):
            box(x,y+.68+k*.125,.869,1.48,.065,.02,brass)
        box(x,y-.735,.84,1.15,.54,.24,cream,.094)
        box(x,y-1.11,.75,1.63,.126,1.31,oak,.03)
        for t in [-1,1]:
            bead(x+t*.74,y-1.11,1.39,.118,brass)
        rug_color=wine if s>0 else '375252'
        runner(x,-.42,.08,2.05,2.03,rug_color)
        table(x,1.32,1.44,.8)
        stool(x,2.31)
        if s>0: rod((x,1.32,.93),(x,1.32,1.02),.285,cream,10,.31)
        for k in range(5 if s>0 else 0):
            bead(x+.14*cos(1.26*k),1.32+.14*sin(1.26*k),1.068,.083,cloth[k%3])
        box(x,D-1.08,.55,2.32,.92,.98,oak,.035)
        box(x,D-1.08,1.08,2.42,1.01,.18,slate,.04)
        for t in [-1,1]:
            pot(x+.52*t,D-1.08,1.17,.273)
    for k in range(11):
        rod((sx+.86,k*.48-2.4,.04),(sx+.86,k*.48-2.4,1.04),.067,oak)
    box(sx+.86,0,1.04,.16,4.99,.13,wood,.02)

# A seamstress and a bookkeeper live on opposite sides of the shared landing.
with place((0,0,3.2)):
    for s in (-1,1):
        x=s*(W*.5+(.06 if s<0 else .55))
        for u in (-1,1):
            box(x+u*.75,D-1.559,.55,.48,.07,.68,wood,.02)
            bead(x+u*.75,D-1.62,.75,.043,brass)
        for h in [.71,1.84]:
            box(s*1.05,-3.20,h,.216,3.98,.095,honey)
        for k in range(4):
            with place((s*1.05,-4.39+.73*k,1.32),pi/2):
                box(0,0,0,.63,.22,.93,oak,.031)
                box(0,0,0,.52,.24,.79,cloth[k+(2 if s<0 else 0)])
                for v in [-1,1]:
                    box(0,v*.13,0,.22,.03,.22,gold,0,(0,pi*.25,0))
        # A low trunk by the bed, with hammered brass straps.
        with place((x-s*1.62,-3.51,0)):
            box(0,0,.43,1.01,1.57,.77,wood,.034)
            box(0,0,.87,1.04,1.59,.18,honey,.038)
            for t in [-1,1]:
                box(0,t*.48,.54,1.09,.114,.9,ink,.021)
                bead(-s*.56,t*.48,.69,.044,brass)
            box(-s*.535,0,.77,.11,.24,.24,brass,.016)
        with place((x-s*1.46,4.85,0)):
            pot(0,0,.071,.42)
            bouquet(0,0,.746,.38,17)
        if s<0:
            for k in range(4):
                u=x-.48+.30*k
                rod((u,1.14,.92),(u,1.14,1.36),.097,cloth[k+2])
                for z in [.93,1.36]:
                    rod((u,1.14,z),(u,1.14,z+.038),.123,oak)
            box(x+.43,1.49,.94,.44,.45,.025,cream,0,(0,0,.13))
            for k in range(4):
                bolt(x+1.42,5.00+k*.32,.79,.155,k+1,True)
        else:
            for k in range(3):
                box(x+.44,1.23,.989+k*.104,.43,.63,.096,cloth[k+1],.017,(0,0,.08*k))
            rod((x-.53,1.12,.95),(x-.53,1.12,1.06),.12,brass)
            rod((x-.53,1.12,1.06),(x-.53,1.12,1.46),.056,cream)
            bead(x-.53,1.12,1.52,.048,gold,1.94)
kit.section='Room0'
for i in range(4):
    with place((-3.84+i*.71,-3.31,0)):
        bolt(0,0,.81,.245,6-i,True)
for k in range(5):
    box(4.94,-4.7,1.226+k*.128,.96,.83,.124,cloth[k],.024,(0,0,.06*k))


kit.export("cloth-shop.blend", "cloth_shop.glb")
