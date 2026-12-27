"""Warehouse 0021. Metres, local +Y towards the eastern gate."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import building_parts as kit
from building_parts import *

kit.begin(21)
W, D = 6.6, 5.4
rope = 'cea465'
ash = 'baa489'
indigo = '264465'
pine = 'bd7e46'
goods = [cream,sea,red,'d79532',indigo,'966089','81965b']

def roll(x,y,z,a,c,length=.94):
    for v,t,col in [(0,a,c),(.02,a*.74,tint(c,.73)),(.035,a*.56,c),(.046,a*.24,wood)]:
        rod((x,y-length/2,z),(x,y+length/2+v,z),t,col,12)
    for s in [-1,1]:
        u=y+s*length*.29
        rod((x,u-.035,z),(x,u+.035,z),a+.008,rope,12)

def crate(x,y,z,n):
    with place((x,y,z)):
        box(0,0,.59,1.19,1.09,1.03,oak)
        for k in range(5):
            u=(k-2)*.231
            box(u,0,1.099,.224,1.14,.067,tint(pine,r.uniform(.76,1.15)),.012)
            for s in [-1,1]:
                box(u,s*.553,.59,.22,.048,.96,pine)
        for s in [-1,1]:
            for h in [.13,1.032]:
                box(0,s*.579,h,1.25,.067,.118,honey,.012)
                box(s*.593,0,h,.071,1.14,.118,honey)
            beam(s*.602,-.51,.2,s*.602,.51,.98,.083,honey)
            for t in [-1,1]:
                box(s*.49,t*.599,.58,.09,.049,1.08,ink)
                for h in [.15,1.02]:
                    bead(s*.49,t*.634,h,.032,brass)
            box(s*.49,0,1.138,.09,1.2,.036,ink)
        beam(-.42,.612,.21,.42,.612,.967,.107,honey)
        box(.224,.636,.792,.34,.034,.265,cream)
        box(.224,.664,.792,.134,.021,.134,goods[(n%5)+1],0,(0,pi/4,0))
        if n%3==0:
            box(0,0,1.153,.32,.34,.031,indigo,0,(0,0,pi/4))
            box(0,0,1.177,.2,.2,.028,brass,0,(0,0,pi/4))

def barrel(x,y,z):
    with place((x,y,z)):
        shape=[(.04,.38),(.26,.426),(.6,.46),(.95,.426),(1.17,.38)]
        loft([[(a*cos(i*pi/8),a*sin(i*pi/8),h) for i in range(16)] for h,a in shape],oak)
        for i in range(16):
            line([(a*cos(i*pi/8),a*sin(i*pi/8),h) for h,a in shape],.012,wood,4)
        for h,a in [(.09,.407),(.33,.45),(.83,.45),(1.08,.407)]:
            rod((0,0,h),(0,0,h+.068),a,ink,16)
        rod((0,0,1.17),(0,0,1.18),.335,honey,16)
        rod((.16,0,1.18),(.16,0,1.21),.055,wood)

def wall(length,bays):
    step=length/bays
    holes=[((i+.5)*step-length/2,1.42,1.39,1.33) for i in range(bays)]
    pierced_wall(length,-.15,.3,0,3.27,holes,'e1c08e')
    for i in range(5):
        count=round(length/.86)+i%2
        w=length/count
        for k in range(count):
            box((k+.5)*w-length/2,.041,.14+.261*i,w-.015,.185,.252,
                tint(ash,r.uniform(.71,1.18)),.024)
    for x,z,w,h in holes:
        window(x,.061,z,w,h,False,False)
        for s in [-1,1]:
            beam(x+s*(step*.5-.05),.107,1.58,x+s*.65,.107,3.09,.137)
    for i in range(bays+1):
        x=i*step-length/2
        box(x,.117,1.65,.196,.224,3.2,wood,.017)
        box(x,.144,.296,.34,.36,.55,stone,.028)
        box(x,.145,2.945,.265,.33,.264,oak)
        bead(x,.325,2.94,.061,brass)
    for z in [1.29,3.09]:
        box(0,.11,z,length+.09,.22,.19,wood,.018)

def opening(a):
    box(0,-.14,2.884,2*a,.29,.77,oak)
    for s in [-1,1]:
        box(s*(a+.075),.081,1.34,.215,.39,2.67,wood,.02)
        box(s*(a+.075),.12,.276,.37,.53,.52,ash,.03)
        for z in [.62,2.19]:
            box(s*(a+.075),.1,z,.25,.42,.111,ink)
            bead(s*(a+.075),.33,z,.05,brass)
        # Open leaves folded against the inside.
        for i in range(6):
            box(s*(a-.084),-(i+.5)*a/6,1.26,.135,a/6-.012,2.4,blue,.013)
        for z in [.38,1.92]:
            box(s*(a-.155),-a/2,z,.064,a,.127,ink)
        beam(s*(a-.155),-.16,.51,s*(a-.155),-a+.16,1.85,.074,sea)
    box(0,.03,2.645,2*a+.62,.52,.28,wood,.027)
    box(0,.22,2.794,2*a+.63,.22,.06,honey)
    box(0,.34,.082,2*a,.8,.087,stone,.014)
    for k in range(-4,5):
        box(k*.257,.303,2.65,.098,.029,.098,brass,0,(0,pi/4,0))

kit.section='Exterior0'
with place((0,-D,0),pi):
    wall(2*W,5)
with place((W,0,0),-pi/2):
    wall(2*D,4)
with place((-W,0,0),pi/2):
    with place((-1.55,0,0)):
        wall(7.7,3)
    with place((3.6,0,0)):
        opening(1.3)
    box(5.15,-.14,1.62,.5,.3,3.24,oak)
    beam(1.94,0,2.9,1.94,.87,2.9,.117)
    lantern(1.94,.79,2.31)
with place((0,D,0)):
    opening(1.55)
    for s in [-1,1]:
        with place((s*4.075,0,0)):
            wall(5.05,2)
        beam(s*1.96,.14,2.89,s*1.96,.87,2.89,.117)
        lantern(s*1.96,.79,2.31)
    # Striped canvas over the receiving bench.
    for i in range(11):
        x=2.475+.37*i
        c=indigo if i%2==0 else cream
        for j in range(6):
            y=.21+j*.344
            box(x,y,3.021-.46*y+.055*y*y,.37,.371,.061,c,0,(-.43+.092*j,0,0))
        poly_xz([(x-.184,2.31),(x,2.18),(x+.184,2.31),(x+.184,2.343),(x-.184,2.343)],2.09,.054,c)
    for x in [2.32,6.34]:
        beam(x,.16,1.54,x,1.97,2.29,.092,wood)
    beam(2.2,2.032,2.264,6.45,2.032,2.264,.08,wood)
    table(4.34,1.11,3.56,1.06)
    for k in range(7):
        roll(3.03+k*.424,1.13,1.152,.204,goods[k])
    for k in range(3):
        roll(3.24+k*.424,1.13,1.504,.203,goods[k+2])
    crate(-3.14,.96,.078,2)
    for i in range(3):
        roll(-3.52+i*.38,.965,1.412,.18,goods[i])
    barrel(-4.58,.88,.078)
    barrel(-5.5,1.29,.078)

kit.section='Roof'
roof(W+.49,D+.61,3.34,3.14,tiles)
# Hoist tower intersects the main slope, with a timber loading hatch.
with place((0,D-1.53,0),pi/2):
    roof(2.59,2.25,4.44,2.12,turq,False)
with place((0,D+.53,0)):
    box(0,0,3.805,3.94,.3,1.34,wood)
    for s in [-1,1]:
        box(s*1.88,-1.21,3.88,.19,2.64,1.17,oak)
        for k in range(6):
            box(s*(.154+k*.297),.189,3.843,.282,.102,1.22,blue,.011)
        for z in [3.37,4.27]:
            box(s*.927,.255,z,1.76,.088,.107,ink)
        beam(s*.26,.278,3.43,s*1.61,.278,4.22,.102,sea)
        beam(s*2.17,.59,4.405,0,.59,6.54,.224,wood)
        beam(s*1.89,.25,3.02,s*1.89,.25,4.58,.21)
        beam(s*1.84,-.62,2.25,s*1.84,.49,3.197,.194)
    box(0,.15,3.168,4.26,.96,.233,wood,.017)
    box(0,.187,4.512,4.25,.345,.204,wood,.017)
    for i in range(14):
        box((i-6.5)*.282,.646,3.166,.145,.05,.145,brass,0,(0,pi/4,0))
    for y,a,c in [(.24,.776,wood),(.35,.693,brass),(.42,.61,indigo)]:
        rod((0,y-.141,5.34),(0,y,5.34),a,c,24)
    # Gilded scales above the hatch.
    rod((0,.47,4.98),(0,.47,5.77),.043,gold)
    beam(-.416,.47,5.53,.416,.47,5.53,.056,gold)
    for s in [-1,1]:
        x=s*.32
        for t in [-1,1]:
            rod((x,.47,5.53),(x+t*.174,.47,5.182),.018,gold,5)
        rod((x,.47,5.072),(x,.47,5.182),.064,brass,10,.194)
    box(0,1.132,4.495,.25,3.68,.275,oak,.017)
    for y in [.68,2.07,2.833]:
        box(0,y,4.495,.283,.125,.313,ink)
    beam(0,.49,3.496,0,2.09,4.432,.161)
    rod((-.18,2.65,4.268),(.18,2.65,4.268),.312,ink,16)
    for s in [-1,1]:
        rod((s*.181,2.65,4.268),(s*.221,2.65,4.268),.245,brass,12)
        bead(s*.224,2.65,4.268,.092,wood)
        rod((0,2.65+s*.249,4.26),(0,2.65+s*.066,3.22),.034,rope)
    bead(0,2.65,3.18,.118,brass)
    line([(0,2.65,3.16),(0,2.65,2.96),(.112,2.65,2.85),(.245,2.65,2.88),(.283,2.65,3.031)],.048,ink)


kit.section='Room0'
for k in range(27):
    y=(k-13)*.39
    x=-6.51
    while x<6.48:
        a=min(6.51-x,r.uniform(2.1,4.38))
        box(x+a/2,y,.03,a-.01,.381,.077,tint('986544',r.uniform(.76,1.1)),.008)
        x+=a
for s in [-1,1]:
    box(s*4.075,D-.15,.21,5.05,.28,.41,wood)
    for k in range(13):
        box(s*1.232,-4.67+k*.763,.077,.084,.47,.016,rope)
box(0,-D+.15,.21,2*W,.28,.41,wood)
box(W-.15,0,.21,.28,2*D,.41,wood)
box(-W+.15,-1.55,.21,.28,7.7,.41,wood)
for i in range(3):
    for k in range(4):
        x,y=-W+1.25+i*1.52,-3.44+k*1.59
        n=i*4+k
        if n in [2,4,9,11]:
            for q in range(3):
                box(x,y,.272+q*.35,1.18,1.11,.347,goods[(n+q)%7],.086)
            for s in [-1,1]:
                box(x+s*.33,y,.613,.064,1.139,1.072,rope)
            box(x,y,1.159,1.19,.06,.041,rope)
        else:
            crate(x,y,0,n)
# Weighing room with a low counter window, docket board and ledger.
with place((2.01,-4.15,0),pi/2):
    partition(0,0,2.1,2.34)
    # Tally board facing the aisle.
    box(0,.132,1.42,1.48,.12,1.234,oak,.02)
    box(0,.21,1.42,1.34,.055,1.12,indigo)
    for k in range(3):
        x=(k-1)*.423
        box(x,.249,1.446,.35,.044,.82,cream,.012)
        for j in range(5):
            box(x,.274,1.344+.086*j,.236-.024*((j+k)%3),.018,.029,oak)
        bead(x,.293,1.157,.074,red)
        bead(x,.293,1.804,.035,brass)
with place((4.23,-.84,0)):
    partition(0,0,4.44,1.07)
    for x in [-2.14,0,2.14]:
        box(x,0,1.73,.144,.17,1.28,wood)
    box(0,0,2.34,4.54,.19,.155,wood)
    box(0,0,1.111,4.58,.42,.101,honey,.02)
    for s in [-1,1]:
        beam(s*2.14,0,1.786,s*1.664,0,2.32,.094)
        box(s*1.096,0,2.346,.65,.228,.191,blue,.014)
        box(s*1.096,.135,2.346,.116,.042,.116,gold,0,(0,pi/4,0))
    for i in range(4):
        box(-1.632+i*.395,.112,.645,.296,.034,.439,cream,0,(0,.06*i,0))
        bead(-1.632+i*.395,.143,.77,.043,red)
table(4.5,-2.91,2.54,1.22)
with place((4.5,-3.03,.93)):
    rod((0,0,0),(0,0,.125),.25,ink,12,.144)
    rod((0,0,.106),(0,0,1.32),.079,brass,10,.04)
    bead(0,0,1.314,.094,gold)
    beam(-.84,0,1.131,.84,0,1.131,.083,brass)
    for s in [-1,1]:
        x=s*.692
        rod((x,0,.288),(x,0,.38),.178,brass,16,.299)
        for k in range(3):
            a=k*2*pi/3
            rod((x+.294*cos(a),.294*sin(a),.386),(x,0,1.149),.013,ink,5)
        if s<0:
            roll(x,0,.521,.135,red,.436)
        else:
            for k in [-1,0,1]:
                rod((x+.151*k,0,.376),(x+.151*k,0,.61-.052*k),.067,slate)
    box(-.15,.483,.042,.673,.353,.071,red,.012)
    for s in [-1,1]:
        box(-.15+s*.161,.483,.091,.303,.317,.038,cream)
        for k in range(5):
            box(-.15+s*.161,.39+.046*k,.114,.212,.014,.012,oak)
    for i in range(3):
        rod((.719+i*.154,.433,0),(.719+i*.154,.433,.076+.052*i),.073,gold,10)
stool(4.54,-4.02)
runner(4.53,-2.006,.086,2.32,.948,indigo)
with place((4.58,2.72,0)):
    for s in [-1,1]:
        box(s*1.389,0,1.112,.16,.83,2.16,wood,.016)
    for j in range(4):
        box(0,0,.219+j*.639,2.94,.84,.108,oak,.017)
        if j<3:
            for k in range(5):
                roll((k-2)*.511,0,.551+j*.639,.245,goods[(j*2+k)%7],.808)

kit.section='Yard'
for j in range(14):
    for i in range(23):
        x=(i-13)*.864+(j%2)*.412
        box(x,D+.268+j*.513,.046,.855,.507,.104,tint(stone,r.uniform(.71,1.13)),.02)
with place((-W-6.3,-3,0)):
    for j in range(28):
        for i in range(13):
            box((i-6)*.963,-5.75+j*.507,.04,.955,.5,.103,
                tint('aa9683',r.uniform(.72,1.09)),.012)
    for i in range(7):
        box((i+.5)*.9,8.12,.039,.883,.547,.104,ash,.02)
    for s in [-1,1]:
        for k in range(4):
            box(s*5.75,-5.57+.68*k,.64,.203,.216,1.234,oak,.018)
        for z in [.41,.93]:
            box(s*5.75,-4.5,z,.19,2.41,.16,honey)
        pot(s*4.72,-4.62,.082,.62)
        for k in range(5):
            bouquet(s*4.72,-4.62,1.13,.55,14)
    for j in range(3):
        for k in range(2):
            crate(-4+k*1.39,1.5*j-2,0,j+k)
    # Cart wheels are separate rims, spokes, iron tyres and hubs.
    with place((2,1,0)):
        for k in range(11):
            box((k-5)*.189,0,.851,.18,3.62,.184,honey,.018)
        for t in [-1,1]:
            y=t*1.24
            rod((-1.33,y,.674),(1.33,y,.674),.114,ink)
            for s in [-1,1]:
                x=1.12*s
                rod((x-.16,y,.674),(x+.16,y,.674),.146,brass)
                for k in range(16):
                    a,b=k*pi/8,(k+1)*pi/8
                    def rim(angle,rad):
                        return (x,y+rad*cos(angle),.674+rad*sin(angle))
                    rod(rim(a,.534),rim(b,.534),.076,oak)
                    rod(rim(a,.601),rim(b,.601),.038,ink)
                    if k%2==0:
                        rod((x,y,.674),rim(a,.55),.042,honey,6)
        for s in [-1,1]:
            box(.852*s,2.59,.738,.143,3.11,.151,oak,.017)
            crate(0,s*.8,.942,2)
            for t in [-1,1]:
                line([(t*1.05,s*.57,1.48),(t*.61,s*.57,2.141),
                      (0,s*.57,2.141)],.036,rope)
            for i in range(5):
                y=3.72+i*.066
                rod((s*.852,y,.738),(s*.852,y+.047,.738),.11,rope,8)
            for k in range(3):
                box(s*.991,0,1.07+k*.225,.11,3.6,.189,blue,.012)
            for k in [-1,0,1]:
                box(s*1.033,k*1.66,1.27,.104,.121,.967,wood)
                bead(s*1.103,k*1.66,1.53,.044,brass)
    box(4.7,4,1.43,.167,.167,2.81,wood)
    beam(4.7,4,2.84,4.02,4,2.84,.133)
    lantern(4.14,4,2.29)
kit.export('cloth-warehouse.blend','cloth_warehouse.glb')
