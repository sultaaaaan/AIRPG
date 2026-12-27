from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import building_parts as kit
from building_parts import *

kit.begin(20)
W,D = 6.6,5.4

# Madder shutters, buttery limewash and a pair of tiled attic gables.
kit.blue,kit.sea = '872f39','b45445'
saffron='d18a35'
plaster=['d6a574','f2cf9a','ffe0af']
kit.section='Roof'
roof(W+.5,D+.48,9.75,3.19,turq)
for side in [-1,1]:
    with place((side*3.95,D-1.1,0),pi/2):
        roof(1.66,1.63,10.08,1.54,tiles,False)
    with place((side*3.95,D+.1,0)):
        # Round attic vents set against the solid dormer end.
        for y,rad,c in [(.14,.51,wood),(.19,.427,honey),(.21,.35,ink)]:
            rod((0,y-.06,10.58),(0,y,10.58),rad,c,16)
        for j in range(-2,3):
            box(0,.24,10.58+j*.115,.61-abs(j)*.065,.06,.057,oak)
        for s in [-1,1]:
            beam(0,.43,11.59,s*1.64,.43,10.06,.18,wood)
        bead(0,.43,11.8,.15,brass,1.6)
    with place((side*4.78,-1.47,0)):
        box(0,0,12.42,.96,.84,2.9,stone,.03)
        for j in range(8):
            for i in [-1,1]:
                box(.241*i,.42,11.98+j*.236,.467,.08,.216,r.choice(['af5035','c96c45','ce8551']),.02)
        for z,c in [(13.72,wood),(13.91,stone)]:
            box(0,0,z,1.22,1.08,.19,c,.03)
        for x in [-.27,.27]:
            rod((x,0,14),(x,0,14.43),.19,'9e4228',10,.23)
            rod((x,0,14.43),(x,0,14.45),.17,ink,10)

def elevation(length,j,front=False):
    bays=5 if length>12 else 3
    step=length/bays
    openings=[]
    for i in range(bays):
        x=step*(i-bays//2)
        if front and i==bays//2:
            if j:
                openings.append((0,.16,1.4,2.53))
            continue
        openings.append((x,.82 if j else .95,1.27,1.79))
    if front and not j:
        for s in [-1,1]:
            mid=s*(W+.8)/2
            with place((mid,0,0)):
                pierced_wall(W-.8,-.15,.3,0,3.2,[(x-mid,z,w,h) for x,z,w,h in openings if x*s>0],plaster[j])
        box(0,-.15,2.91,1.6,.3,.58,plaster[0])
    else:
        pierced_wall(length,-.15,.3,0,3.2,openings,plaster[j])
    for x,z,w,h in openings:
        window(x,.047,z,w,h,front and abs(x)>4 and j!=1,abs(x)>.1 or not front)
    if not j:
        for row in range(3):
            n=round(length/.84)+row%2
            for i in range(n):
                x=length*((i+.5)/n-.5)
                if not front or abs(x)>1.22:
                    box(x,.06,.15+row*.269,length/n-.018,.27,.26,tint(stone,r.uniform(.7,1.15)),.03)
    for z,t,c in [(3.035,.24,wood),(3.19,.09,honey)]:
        box(0,.12,z,length+.3,.36,t,c,.018)
    for i in range(bays+1):
        x=step*i-length/2
        box(x,.09,1.6,.2,.27,3.2,wood,.019)
        for s in [-1,1]:
            if 0<=i+(s-1)//2<bays:
                beam(x,.116,2.06,x+s*.71,.116,2.96,.15)
        if front:
            box(x,.25,2.92,.26,.38,.31,oak,.025)
            bead(x,.463,2.92,.069,brass)
    if front and not j:
        for s in [-1,1]:
            for i in range(7):
                box(s*.99,.1,.17+i*.336,.38,.5,.327,tint('d0aa7a',r.uniform(.83,1.09)),.036)
            box(s*.739,-.84,1.23,.11,1.6,2.44,blue,.02)
            for z in [.38,2.05]:
                box(s*.66,-.84,z,.067,1.54,.12,ink)
            beam(s*1.32,.17,2.78,s*1.32,1.04,2.78,.12)
            lantern(s*1.32,.92,2.15)
        box(0,.03,2.51,2.02,.45,.27,oak,.02)
        for i in range(9):
            box((i-4)*.212,.254,2.51,.135,.044,.135,brass,0,(0,pi/4,0))
        box(0,.38,.085,2.01,.84,.1,'d9c09e',.018)

def gallery(j):
    for i in range(8):
        box(0,.19*i+.12,-.075,4.56,.185,.15,oak,.01)
    for x in [-2.16,-.81,.81,2.16]:
        beam(x,.15,-.94,x,1.35,-.17,.175)
        box(x,.79,-.21,.21,1.67,.22,wood,.018)
        box(x,1.48,.47,.161,.17,1.21,wood,.018)
        bead(x,1.48,1.17,.119,honey,1.4)
    for z in [.18,.94]:
        box(0,1.49,z,4.54,.19,.124,oak,.012)
        for s in [-1,1]:
            box(s*2.16,.78,z,.138,1.48,.124,oak)
            for k in range(5):
                box(s*2.16,.3+k*.23,.56,.082,.082,.8,wood)
    for i in range(-8,9):
        x=i*.25
        box(x,1.48,.56,.072,.094,.78,wood)
        box(x,1.48,.56,.163,.106,.163,honey,0,(0,pi/4,0))
    for s in [-1,1]:
        box(s*1.46,1.64,.86,1.27,.38,.34,oak,.024)
        for i in [-1,1]:
            box(s*1.46+i*.47,1.84,.86,.08,.07,.37,ink)
        for k in range(6):
            bouquet(s*1.46+(k-2.5)*.2,1.66,1.03,.244,9)
    # A woven throw over the rail, with a contrasting woven border and fringe.
    c=[blue,saffron][j-1]
    box(0,1.49,1.025,1.14,.29,.054,c,.02)
    for i in range(18):
        x=(i-8.5)*.063
        y=1.66+.04*sin(i*1.2)
        box(x,y,.49,.068,.062,1.08,c)
        for z in [.04,.17,.77,.9]:
            box(x,y+.035,z,.067,.012,.05,cream)
        rod((x,y,-.04),(x,y,-.16),.016,cream,4)
    box(0,1.75,.47,.41,.032,.41,cream,0,(0,pi/4,0))
    box(0,1.77,.47,.27,.032,.27,red,0,(0,pi/4,0))

for j in range(3):
    kit.section='Exterior'+str(j)
    with place((0,D,3.2*j)):
        elevation(W*2,j,True)
        if j:
            gallery(j)
    with place((0,-D,3.2*j),pi):
        elevation(W*2,j)
    for s in [-1,1]:
        with place((s*W,0,3.2*j),-s*pi/2):
            elevation(D*2,j)
kit.section='Exterior0'
for s in [-1,1]:
    for i in range(21):
        t=i/20
        x=s*(W-.23-.65*t*t+.17*sin(i*.73))
        bouquet(x,D+.36,.5+4.54*t,.36,8)
    pot(s*(W-.35),D+.41,.1,.39)


def floor(j):
    for i in range(28):
        y=(i-13.5)*.38
        start=-W+.1+(2.1 if j and abs(y)<2.47 else 0)
        while start<W-.11:
            size=min(W-.1-start,r.uniform(2.1,4.2))
            box(start+size/2,y,.028,size-.008,.377,.067,tint('a06a44',r.uniform(.81,1.08)),.008)
            start+=size
    for s in [-1,1]:
        box(s*(W-.13),0,.22,.27,D*2,.41,oak,.02)
        box(s*(W+.82)/2,D-.14,.22,W-.82,.26,.42,oak,.02)
    box(0,-D+.14,.22,W*2,.28,.42,oak,.02)
    x=-W+1.33
    if j<2:
        for k in range(18):
            z=(k+1)*3.2/18
            y=2.4-(k+.5)*4.8/18
            box(x,y,z-.095,1.76,.265,.19,oak)
            box(x,y,z,1.8,.283,.052,honey,.01)
            if k%2==0:
                rod((x+.81,y,z),(x+.81,y,z+.86),.047,wood)
        beam(x+.81,2.39,.95,x+.81,-2.4,4.15,.12)
    else:
        for k in range(17):
            box(x+.86,(k-8)*.29,.5,.075,.94/12,.96,wood)
        box(x+.86,0,.98,.14,4.83,.1,honey)
    runner(0,.1,.086,1.56,7.45,[blue,red,'49654c'][j])

def bowl(x,y,z,c):
    rod((x,y,z),(x,y,z+.125),.095,c,10,.178)
    rod((x,y,z+.126),(x,y,z+.132),.146,'c37628',10)
    rod((x+.13,y,z+.13),(x+.26,y+.1,z+.226),.016,honey,6)

def stove(x,y):
    with place((x,y,0)):
        box(0,0,.52,2.29,.9,.93,wood,.02)
        for i in range(4):
            for k in range(3):
                box((i-1.5)*.569,.45,.24+.294*k,.553,.086,.277,r.choice(['a95637','bf744e','d68757']),.02)
        box(0,.51,.51,.76,.06,.59,ink,.03)
        for i in range(6):
            box((i-2.5)*.109,.55,.49,.045,.04,.36,'df6b26')
        box(0,0,1.01,2.39,.97,.106,slate,.027)
        for k in [-1,1]:
            u=k*.54
            bead(u,.05,1.32,.326,ink,.88,12)
            rod((u,.05,1.52),(u,.05,1.61),.322,brass,12,.179)
            bead(u,.05,1.65,.068,wood)
            for s in [-1,1]:
                box(u+.32*s,.05,1.39,.21,.074,.066,brass)
        box(0,-.37,1.85,2.37,.19,.107,oak,.016)
        for i in range(7):
            u=(i-3)*.31
            c=r.choice([blue,cream,sea,red])
            rod((u,-.32,1.91),(u,-.32,2.16),.108,c,9,.13)
            rod((u,-.32,2.16),(u,-.32,2.21),.133,brass)

def flat(s,j):
    x=s*(W*.5+(.06 if s<0 else .55))
    c=[red,blue,'75507c','537043'][(j-1)*2+(s+1)//2]
    for t in [-1,1]:
        with place((s*1.05,t*(D-1.12)*.5,0),pi*.5):
            partition(0,0,D-2.72,2.32)
    with place((s*1.23,-2.19,0),-s*pi/2):
        hanging(0,0,2.19,c)
    with place((s*.875,2.19,0),s*pi/2):
        hanging(0,0,2.19,c)
    with place((x,-D+2.93,0)):
        box(0,0,.35,1.56,2.2,.52,wood,.04)
        box(0,0,.62,1.46,2.12,.26,cream,.07)
        box(0,.34,.78,1.49,1.4,.16,c,.046)
        for k in range(3):
            box(0,.63+k*.125,.869,1.48,.05,.02,brass)
        for t in [-1,1]:
            box(.33*t,-.723,.84,.622,.55,.24,'ffe3ae',.092,(0,0,t*.09))
            box(t*.74,-1.11,.8,.115,.14,1.46,oak,.018)
            bead(t*.74,-1.11,1.58,.116,brass)
        box(0,-1.11,.75,1.59,.126,1.31,oak,.03)
        for k in range(6):
            box((k-2.5)*.213,-1.028,1.14,.184,.04,.34,honey,.01)
    with place((x,D-1.08,0),pi):
        stove(0,0)
    table(x,1.32,1.44,.8)
    runner(x,-.23,.089,1.73,1.45,c)
    stool(x,.65)
    with place((x,1.32,.93)):
        if j==1 and s<0:
            for i in range(4):
                u=(i-1.5)*.297
                rod((u,0,0),(u,0,.36),.106,cloth[i])
                for z in [0,.36]:
                    rod((u,0,z),(u,0,z+.031),.13,oak)
        elif j==1:
            for k in range(4):
                box(.26,0,.055+k*.106,.53,.61,.104,cloth[k+2],.016,(0,0,.09*k))
            box(-.35,0,.03,.46,.47,.037,cream)
        elif s<0:
            pot(.29,0,0,.215)
            bouquet(.29,0,.38,.29,18)
            bowl(-.29,0,0,cream)
        else:
            for k in range(8):
                for l in range(6):
                    box((k-3.5)*.096,(l-2.5)*.096,.017,.096,.096,.034,cream if (k+l)%2 else wood)
                    if l in (0,5) and k%2:
                        bead((k-3.5)*.096,(l-2.5)*.096,.094,.047,red if l else blue,1.6)

def hanging(x,y,z,c):
    rod((x-.89,y,z),(x+.89,y,z),.04,brass)
    for k in range(11):
        u=x+(k-5)*.128
        off=y+.036*cos(k*1.7)
        box(u,off,z-.6,.133,.065,1.19,c if abs(k)<5 else honey)
        for h in [.16,1.06]:
            box(u,off+.04,z-h,.132,.022,.049,cream)
        rod((u,off,z-1.18),(u,off,z-1.31),.018,brass)
    for i,col in enumerate([brass,cream,c]):
        box(x,y+.11+i*.025,z-.6,.53-i*.135,.029,.53-i*.135,col,0,(0,pi/4,0))

def pantry():
    box(0,-.34,1.12,2.82,.12,2.1,wood)
    for s in [-1,1]:
        box(1.39*s,0,1.14,.13,.76,2.2,oak,.02)
    for j in range(4):
        z=.22+j*.62
        box(0,0,z,2.92,.78,.106,honey,.015)
        if j==3:
            for x in [-.93,.93]:
                pot(x,0,z,.216)
                bouquet(x,0,z+.378,.26,12)
        else:
            for k in range(6):
                x=(k-2.5)*.432
                t=r.uniform(.136,.19)
                bead(x,0,z+t*1.57,t,r.choice([sea,blue,cream,'b55236']),1.48,10)
                rod((x,0,z+t*2.63),(x,0,z+t*3.01),t*.76,brass,10)
                rod((x,0,z+t*3.01),(x,0,z+t*3.14),t*.55,oak,10)

def common():
    with place((-2.66,-4.71,0)):
        pantry()
    with place((5.9,-.77,0),pi/2):
        pantry()
    with place((-2.51,4.62,0),pi):
        box(0,0,.48,2.18,.84,.82,wood,.04)
        box(0,0,.91,2.27,.89,.14,honey,.026)
        for k in range(4):
            box(-.45,0,1.04+k*.108,.81,.69,.105,cloth[4-k],.024,(0,0,k*.066))
        pot(.57,0,.98,.26)
        bouquet(.57,0,1.41,.36,24)
    hanging(3.81,2.65,2.16,red)
    with place((3.81,2.27,0),pi):
        hanging(0,0,2.16,blue)
    runner(-2.59,.39,.09,1.64,3.02,'864134')

    stove(2.8,-D+.94)
    table(2.8,-1.4,2.92,1.22)
    box(2.8,-1.4,.934,.64,1.24,.02,blue)
    for s in [-1,1]:
        y=-1.4+s*1.15
        box(2.85,y,.47,2.5,.47,.12,honey,.02)
        for t in [-1,1]:
            box(2.85+t*.99,y,.25,.12,.41,.46,wood)
        for k in range(3):
            bowl(1.92+k*.88,-1.4+s*.36,.954,cream)
    for i in range(6):
        bead(2.4+i*.148,-1.4,1.057,.113,r.choice([red,saffron,'a2aa46']))
    partition(3.8,2.46,5.29,2.3)
    with place((3.4,3.78,0)):
        for s in [-1,1]:
            box(s*1.13,-.51,1.31,.164,.2,2.54,oak,.02)
            box(s*1.13,.73,.5,.15,.15,.92,wood)
            beam(s*1.13,.71,.34,s*1.13,-.51,1.64,.119)
        for z,y in [(2.47,-.51),(.96,-.51),(.86,.76)]:
            rod((-1.27,y,z),(1.27,y,z),.103,honey,10)
        for i in range(41):
            x=(i-20)*.048
            rod((x,-.51,1),(x,-.51,2.46),.014,cream if i%4 else saffron,4)
        for k in range(12):
            box(0,-.47,1.02+k*.051,1.97,.037,.05,blue if k%5 else cream)
        for i in range(9):
            box((i-4)*.216,.11,.98,.216,1.29,.047,blue if abs(i)!=3 else saffron)
            box((i-4)*.216,.797,.65,.216,.052,.66,blue if abs(i)!=3 else saffron)

for j in range(3):
    kit.section='Room'+str(j)
    with place((0,0,3.2*j)):
        floor(j)
        if j:
            for s in [-1,1]:
                flat(s,j)
        else:
            common()
# Stone setts continue the street to the back wall of the cloth shop.
kit.section='Street'
for k in range(32):
    for i in range(20):
        box((i-9.5)*.89+(k%2)*.414,D+.25+.487*k,.04,.883,.479,.105,
            tint(stone,r.uniform(.66,1.08)*(.78 if k in (8,9,23,24) else 1)),.022)
kit.export("weavers-house.blend","weavers_house.glb")
