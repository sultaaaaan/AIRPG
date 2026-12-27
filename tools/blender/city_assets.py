"""The shared library of city things: one mesh per thing, used by every house.

Run headless in Blender 4.2 LTS after changing or adding an asset:
    blender -b --factory-startup --python-exit-code 1 --python tools/blender/city_assets.py
It writes assets/models/city/<name>.glb, catalog.json next to them and docs/art/city/city-assets.blend.
Houses then place an asset by name: kit.asset('barrel_open',x,y,z,tints=['3f7886']).

Floor centre is the pivot, +Y looks at the street or the room, as in building_parts.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
import building_parts as kit
from building_parts import *

ONE,TWO='@1','@2'
iron='34313a'
steel='8d99a3'
pale='c3ccd0'
ochre='d9a03c'
pine='c08f5a'
straw='d8b765'
milk='f7ebcd'
LIBRARY={}
def thing(note,size,*tints):
    # size: nominal width, depth and height. tints: colours used when a house names none.
    def keep(f):
        LIBRARY[f.__name__]=(f,note,size,tints)
        return f
    return keep

def ring(t,z,n=12,x=0,y=0):
    return [(x+t*cos(2*pi*i/n),y+t*sin(2*pi*i/n),z) for i in range(n)]

# ---------------------------------------------------------------- openings and light
def frames(name,note,w,h,shutters):
    def build():
        window_shape(0,0,0,w,h,shutters)
    build.__name__=name
    thing(note,(w,1,h),*(('23515a','347775') if shutters else ()))(build)
frames('window_narrow','Арочное окно со ставнями, узкое',1.06,1.76,True)
frames('window_tall','Арочное окно со ставнями',1.27,1.79,True)
frames('window_wide','Арочное окно со ставнями, широкое',1.46,1.88,True)
frames('window_narrow_plain','Арочное окно без ставней, узкое',1.08,1.74,False)
frames('window_tall_plain','Арочное окно без ставней',1.22,1.74,False)
frames('window_wide_plain','Арочное окно без ставней, широкое',1.35,1.68,False)
frames('window_broad_plain','Большое окно мастерской без ставней',1.55,1.72,False)
frames('window_square_plain','Низкое окно без ставней',1.38,1.33,False)

@thing('Цветочный ящик под окно, ставится в точку окна',(1.24,.41,.35))
def planter():
    box(0,.32,-.155,1.47,.41,.35,oak,.025)
    for s in (-1,1):
        box(s*.51,.54,-.15,.09,.06,.38,ink)
    for j in range(5):
        bouquet_shape((j-2)*.25,.34,.01,.22,10)

@thing('Подвесной фонарь, точка в центре стекла. Свет добавляет код дома',(.51,.51,.97))
def lantern():
    lantern_shape(0,0,0)

@thing('Фонарь на столбе с кронштейном вдоль +X',(.42,.42,2.5))
def post_lamp():
    box(0,0,1.3,.13,.13,2.5,wood,.012)
    box(0,0,.08,.42,.42,.1,oak,.015)
    beam(0,0,2.45,.42,0,2.45,.08)
    beam(0,0,2.05,.34,0,2.44,.06)
    lantern_shape(.42,0,1.9,.8)

@thing('Уличный фонарь на каменном основании, кронштейн вдоль +X',(.42,.42,2.7))
def street_lamp():
    box(0,0,.14,.42,.42,.28,'8b8177',.04)
    box(0,0,1.35,.15,.15,2.5,wood,.02)
    beam(0,0,2.5,.62,0,2.62,.08,ink)
    beam(0,0,2.05,.4,0,2.53,.06,ink)
    box(0,0,2.64,.24,.24,.1,brass)
    lantern_shape(.56,0,2.05,.8)

# ---------------------------------------------------------------- greenery
@thing('Букет, 8 кустиков',(.56,.56,.45))
def bouquet_small():
    bouquet_shape(0,0,0,.28,9)
@thing('Букет, 14 кустиков',(.56,.56,.45))
def bouquet():
    bouquet_shape(0,0,0,.28,15)
@thing('Пышный букет, 26 кустиков',(.56,.56,.45))
def bouquet_large():
    bouquet_shape(0,0,0,.28,25)

@thing('Куст с цветами: листва, цветы',(1.2,1.2,1.0),'59723f','f0c44c')
def bush():
    for k in range(4):
        a=k*2.1+.4
        d=0 if k==0 else .33
        q=.43 if k==0 else .3
        bead(d*cos(a),d*sin(a),.02+q*.86,q,tint(ONE,r.uniform(.86,1.0)),1.0 if k else 1.2,6 if k==0 else 5)
    for k in range(8):
        a=k*2.4
        d=.15+.36*k/8
        x,y,z=d*cos(a),d*sin(a),.87-.42*k/8
        t=.085
        mesh([(x+t,y,z),(x,y+t,z),(x-t,y,z),(x,y-t,z),(x,y,z+t*.9),(x,y,z-t*.6)],
            [(0,1,4),(1,2,4),(2,3,4),(3,0,4),(1,0,5),(2,1,5),(3,2,5),(0,3,5)],TWO,False)

def trunk(h,t,c,lean=.1):
    loft([[(lean*z/h+q[0],q[1],z) for q in ring(t*f,0,7)] for z,f in ((0,1.65),(.22,1.12),(h*.5,.86),(h,.66))],c)

def crown(z,rad,height,colors,n=13,sides=7):
    for i in range(n):
        v=1-2*(i+.5)/n
        a=i*2.39996
        q=(1-v*v)**.5
        s=rad*r.uniform(.42,.54)
        bead((rad-s*.6)*q*cos(a),(rad-s*.6)*q*sin(a),z+height*.5*(1+.78*v),s,tint(r.choice(colors),.86+.2*(v+1)/2),.86,sides)
    bead(0,0,z+height*.5,rad*.72,colors[0],height/rad*.45,sides)

def orchard(tones,s):
    trunk(1.75,.16,'6b4733')
    for a in (0,2.1,4.2):
        rod((0,0,1.3),(.8*cos(a),.8*sin(a),2.3),.09,'6b4733',5,.05)
    crown(1.75,1.75,2.2,tones)
    for k in range(13):
        a=k*2.4
        v=-.2+k/13
        q=(1-v*v)**.5
        x,y,z=1.66*q*cos(a),1.66*q*sin(a),2.9+v*1.12
        mesh([(x+s,y,z),(x,y+s,z),(x-s,y,z),(x,y-s,z),(x,y,z+s*.9),(x,y,z-s*.6)],
            [(0,1,4),(1,2,4),(2,3,4),(3,0,4),(1,0,5),(2,1,5),(3,2,5),(0,3,5)],ONE,False)

@thing('Плодовое дерево, цвет плодов',(3.5,3.5,3.95),'c0392f')
def tree_apple():
    orchard(('5d7f3c','77944a','8da552'),.12)
@thing('Цветущая слива, цвет лепестков',(3.5,3.5,3.95),'f6e3dc')
def tree_blossom():
    orchard(('d98a99','e6a4ac','c77789'),.12)

@thing('Берёза',(2.6,2.6,5.7))
def tree_birch():
    trunk(4.1,.13,'e3dccb',.16)
    for k in range(9):
        z=.4+k*.38
        a=k*2.1
        box(.16*z/4.1+.1*cos(a),.1*sin(a),z,.12,.12,.05,'4a4340')
    for z,q in ((2.5,.95),(3.35,1.2),(4.3,1.02),(5.1,.62)):
        for k in range(4):
            a=k*pi/2+z
            bead(.16+q*.55*cos(a),q*.55*sin(a),z,q*.62,r.choice(['a9b65a','93a84e','bcc169']),1.05,6)

@thing('Кипарис',(1,1,3.4))
def tree_cypress():
    rod((0,0,0),(0,0,.6),.09,wood,5)
    loft([ring(q,.35+z*3.4,8) for z,q in ((0,.3),(.12,.5),(.4,.46),(.7,.28),(.98,.04))],'3f6547')
    for k in range(10):
        a=k*2.4
        z=.1+k*.075
        q=.46*(1-z*.75)
        bead(q*cos(a),q*sin(a),.4+z*3.4,.2,r.choice(['4b7250','3a5c43','5b8056']),1.7,5)

@thing('Стог сена',(2.3,2.3,1.9))
def haystack():
    loft([[(x*(1+.05*sin(3*i)),y,z) for i,(x,y,z) in enumerate(ring(q,z,11))]
        for z,q in ((0,1.0),(.5,1.16),(1.1,.92),(1.65,.42),(1.9,.08))],'d9b55d')
    for k in range(34):
        a=k*2.4
        z=.15+1.5*k/34
        q=1.16*(1-(z/2)**2)**.6
        beam(q*cos(a),q*sin(a),z,(q+.08)*cos(a+.2),(q+.08)*sin(a+.2),z-.28,.045,r.choice(['e8cb78','c79f47']))
    rod((0,0,1.7),(0,0,2.15),.035,wood,5)

# ---------------------------------------------------------------- vessels and stores
def cask():
    # Bulging staves, four hoops.
    loft([ring(.4*f,.92*v,14) for v,f in ((0,.84),(.25,.96),(.5,1),(.75,.96),(1,.86))],oak)
    for k in range(14):
        a=(k+.5)*pi/7
        box(.392*cos(a),.392*sin(a),.46,.012,.026,.57,wood,0,(0,0,a))
    for v,f in ((.1,.9),(.33,.985),(.66,.985),(.9,.91)):
        rod((0,0,.92*v-.023),(0,0,.92*v+.027),.4*f+.018,iron,14)
@thing('Бочка закрытая',(.8,.8,.92))
def barrel():
    cask()
    rod((0,0,.92),(0,0,.93),.31,honey,14)
    for k in (-1,0,1):
        box(k*.16,0,.932,.012,.52,.006,wood)
    rod((.13,0,.93),(.13,0,.96),.045,wood)
@thing('Бочка открытая, цвет содержимого',(.8,.8,.92),'3f7886')
def barrel_open():
    cask()
    rod((0,0,.92),(0,0,.965),.356,honey,14)
    rod((0,0,.945),(0,0,.972),.305,ONE,14)

@thing('Ведро с дужкой, цвет содержимого',(.4,.4,.3),'8fb3ae')
def bucket():
    rod((0,0,0),(0,0,.3),.156,honey,10,.2)
    for z,t in ((.06,.172),(.2,.194)):
        rod((0,0,z),(0,0,z+.03),t,ink,10)
    rod((0,0,.3),(0,0,.304),.17,ONE,10)
    arc(0,0,.29,.19,.18,ink,.012,6)

@thing('Глиняный горшок с медными поясами',(.8,.8,.65))
def pot():
    pot_shape(0,0,0,.4)

def weave():
    for k in range(4):
        rod((0,0,k*.12),(0,0,k*.12+.115),.4*(.8+.06*k),'cea465' if k%2 else 'a97f45',12,.4*(.85+.06*k))
@thing('Корзина пустая',(.8,.8,.48))
def basket():
    weave()
    rod((0,0,.45),(0,0,.478),.35,'6e4f30',12)
@thing('Корзина с клубками или плодами, цвет содержимого',(.8,.8,.48),'912736')
def basket_full():
    weave()
    for k in range(7):
        a=k*2*pi/6
        q=0 if k==6 else .224
        bead(q*cos(a),q*sin(a),.53+.1*(k==6),.16,tint(ONE,r.uniform(.82,1.0)),1,6)

@thing('Мешок, цвет завязанного верха',(.7,.7,.75),'c9a876')
def sack():
    loft([ring(.34*f,z,10) for z,f in ((0,.8),(.13,1.04),(.43,.98),(.55,.8),(.61,.9))],'c9a876')
    rod((0,0,.55),(0,0,.73),.27,ONE,10,.07)

@thing('Большой кованый ящик, цвет клейма',(1.25,1.2,1.17),'912736')
def crate():
    box(0,0,.59,1.19,1.09,1.03,oak)
    for k in range(5):
        u=(k-2)*.231
        box(u,0,1.099,.224,1.14,.067,tint(pine,r.uniform(.76,1.15)),.012)
        for s in (-1,1):
            box(u,s*.553,.59,.22,.048,.96,pine)
    for s in (-1,1):
        for h in (.13,1.032):
            box(0,s*.579,h,1.25,.067,.118,honey,.012)
            box(s*.593,0,h,.071,1.14,.118,honey)
        beam(s*.602,-.51,.2,s*.602,.51,.98,.083,honey)
        for t in (-1,1):
            box(s*.49,t*.599,.58,.09,.049,1.08,ink)
            for h in (.15,1.02):
                bead(s*.49,t*.634,h,.032,brass)
        box(s*.49,0,1.138,.09,1.2,.036,ink)
    beam(-.42,.612,.21,.42,.612,.967,.107,honey)
    box(.224,.636,.792,.34,.034,.265,cream)
    box(.224,.664,.792,.134,.021,.134,ONE,0,(0,pi/4,0))

def slats():
    for s in (-1,1):
        for k in range(2):
            q=.56*(.27+.5*k)
            box(0,s*.37,q,.96,.045,.224,tint(honey,r.uniform(.8,1.1)))
            box(s*.48,0,q,.045,.74,.224,tint(honey,r.uniform(.8,1.1)))
        for t in (-1,1):
            box(s*.43,t*.32,.28,.09,.09,.56,oak)
@thing('Лёгкий ящик с крышкой',(.96,.74,.56))
def box_closed():
    slats()
    for k in range(4):
        box(0,(k-1.5)*.185,.58,1.01,.173,.045,tint(honey,r.uniform(.82,1.1)))
    for s in (-1,1):
        box(s*.29,0,.615,.09,.74,.03,oak)
@thing('Лёгкий ящик с соломой, открытый',(.96,.74,.56))
def box_open():
    slats()
    box(0,0,.235,.91,.69,.414,straw)
    for k in range(9):
        box(r.uniform(-.38,.38),r.uniform(-.27,.27),r.uniform(.45,.52),r.uniform(.18,.34),.022,.02,
            tint(straw,r.uniform(.8,1.2)),0,(r.uniform(-.3,.3),r.uniform(-.3,.3),r.uniform(0,3)))

@thing('Поленница',(2.4,.9,1.0))
def woodpile():
    for j in range(5):
        for k in range(12-j%2):
            u=(k-(11-j%2)/2)*.2
            t=r.uniform(.086,.1)
            y=r.uniform(-.03,.03)
            c=tint(r.choice([oak,'9a6743','7c5236']),r.uniform(.85,1.1))
            rod((u,y-.43,.1+j*.18),(u,y+.43,.1+j*.18),t,c,6)
            rod((u,y-.44,.1+j*.18),(u,y+.44,.1+j*.18),t*.74,r.choice(['d8a86c','c9955a','dcb479']),6)

@thing('Штабель досок на прокладках',(3.0,1.2,.85))
def lumber():
    for j in range(6):
        for s in (-1,0,1):
            box(s*1.2,0,.04+j*.14,.08,1.18,.06,wood)
        for i in range(5):
            box(r.uniform(-.06,.06),(i-2)*.24,.1+j*.14,2.88,.22,.075,tint(r.choice(['d0a36c','c08f5a','dfb884','b7834f']),r.uniform(.9,1.08)))

# ---------------------------------------------------------------- furniture
def board(w,d):
    table_shape(0,0,w,d)
@thing('Стол малый',(1.5,.95,.92))
def table_small():
    board(1.5,.95)
@thing('Стол',(2.3,1.0,.92))
def table():
    board(2.3,1.0)
@thing('Стол длинный',(3.6,1.08,.92))
def table_long():
    board(3.6,1.08)

@thing('Табурет на трёх ножках',(.7,.7,.65))
def stool():
    stool_shape(0,0)

@thing('Стул, спинка у −Y, цвет сиденья',(.5,.5,1.14),'912736')
def chair():
    for s in (-1,1):
        box(s*.2,.19,.23,.055,.055,.46,honey)
        box(s*.2,-.2,.52,.055,.055,1.04,honey)
        box(s*.2,0,.2,.04,.4,.04,honey)
    box(0,0,.47,.5,.48,.06,honey,.012)
    box(0,.01,.515,.42,.4,.04,ONE,.012)
    for z in (.68,.8):
        box(0,-.2,z,.38,.03,.06,honey)
    poly_xz([(-.25,.92),(.25,.92),(.25,1.04),(.1,1.14),(-.1,1.14),(-.25,1.04)],-.2,.05,honey)
    rod((0,-.18,1.03),(0,-.165,1.03),.06,ONE,6)

@thing('Лавка, цвет сиденья',(1.7,.4,.52),'b47544')
def bench():
    box(0,0,.48,1.7,.4,.08,ONE,.015)
    for s in (-1,1):
        box(s*.7,0,.24,.09,.34,.44,oak)
    box(0,0,.2,1.36,.06,.08,oak)
@thing('Садовая скамья, спинка у −Y, цвет досок',(1.8,.55,1.0),'b47544')
def bench_back():
    for s in (-1,1):
        box(s*.7,0,.22,.12,.4,.44,'8b8177')
        box(s*.7,-.25,.68,.09,.07,.56,wood)
    for k in range(3):
        box(0,(k-1)*.15,.47,1.8,.13,.06,ONE)
    for k in range(2):
        box(0,-.21,.72+k*.18,1.8,.05,.13,ONE)

def bedding(w,l):
    h=.42
    box(0,0,h*.62,w,l,.2,oak,.02)
    for s in (-1,1):
        for t in (-1,1):
            u=.32 if t<0 else 0
            box(s*(w/2-.05),t*(l/2-.05),.36+u/2,.11,.11,.72+u,oak,.012)
            bead(s*(w/2-.05),t*(l/2-.05),.78+u,.075,ochre)
    poly_xz([(-w/2+.06,.3),(w/2-.06,.3),(w/2-.06,.82),(w*.2,1.02),(-w*.2,1.02),(-w/2+.06,.82)],-l/2+.05,.06,oak)
    rod((0,-l/2+.08,.84),(0,-l/2+.1,.84),.12,TWO,8)
    rod((0,-l/2+.09,.84),(0,-l/2+.112,.84),.05,ONE,8)
    box(0,l/2-.05,.42,w-.1,.06,.36,oak)
    box(0,0,h+.02,w-.12,l-.16,.18,cream,.05)
    box(0,l*.13,h+.1,w-.04,l*.68,.14,ONE,.05)
    box(0,-l*.2,h+.15,w-.06,.2,.08,cream,.03)
    for s in ((-1,1) if w>1.2 else (0,)):
        box(s*w*.24,-l/2+.3,h+.18,.56,.34,.15,milk,.06)
    n=round(w/.3)
    for i in range(n):
        for j in range(4):
            if (i+j)%2:
                box((i+.5)*.3-n*.15,-l*.02+j*.3,h+.175,.27,.27,.012,TWO)
@thing('Кровать односпальная, изголовье у −Y: одеяло, узор',(1.0,2.0,1.1),'347775','f4d59a')
def bed_single():
    bedding(1.0,2.0)
@thing('Кровать двуспальная, изголовье у −Y: одеяло, узор',(1.8,2.15,1.1),'912736','f4d59a')
def bed_double():
    bedding(1.8,2.15)

@thing('Двухъярусная кровать, подушки у +Y, лестница у +X: каркас, одеяла',(.95,2.0,1.85),'e8b13c','d9705a')
def bed_bunk():
    w,l=.95,2.0
    for s in (-1,1):
        for t in (-1,1):
            box(s*w/2,t*l/2,.92,.1,.1,1.72,ONE,.015)
            bead(s*w/2,t*l/2,1.83,.07,brass)
    for z in (.28,1.2):
        box(0,0,z,w,l,.14,oak,.015)
        box(0,0,z+.14,w-.06,l-.08,.14,milk,.04)
        box(0,l/2-.28,z+.25,w*.66,.34,.12,'fff0d2',.04)
        for i in range(3):
            for k in range(4):
                box((i-1)*w/3,-l/2+.17+k*.34,z+.23,w/3-.01,.33,.07,TWO if (i+k)%2 else milk)
        for s in (-1,1):
            box(s*w/2,-.1 if s<0 else -.3,z+.35,.05,l-.2 if s<0 else 1.2,.1,ONE)
            box(0,s*l/2,z+.32,w,.05,.36,ONE)
    for s in (-1,1):
        box(w/2+.05,.62+s*.17,.85,.05,.05,1.6,honey)
    for k in range(5):
        box(w/2+.05,.62,.25+k*.29,.05,.36,.05,honey)

@thing('Сундук с выпуклой крышкой, замок у +Y, цвет',(1.1,.62,.86),'5d8f96')
def chest():
    w=1.1
    box(0,0,.34,w,.62,.54,ONE,.02)
    box(0,0,.09,w+.06,.68,.1,oak,.015)
    lid=lambda q,z,us:[[(u,q*cos(k*pi/6),.62+z*sin(k*pi/6)) for k in range(7)] for u in us]
    loft(lid(.33,.24,(w/2+.02,-w/2-.02)),ONE)
    for s in (-1,1):
        loft(lid(.345,.255,(s*w*.3+.05,s*w*.3-.05)),ochre)
        box(s*w*.3,.32,.35,.1,.03,.5,ochre)
    box(0,.34,.6,.14,.05,.16,brass)

@thing('Шкаф, дверцы у +Y: корпус, дверцы',(1.3,.6,2.0),'e2a94a','f3d08a')
def wardrobe():
    w=1.3
    box(0,0,.95,w,.54,1.76,ONE,.03)
    box(0,0,.1,w+.06,.6,.12,wood,.02)
    box(0,0,1.86,w+.12,.64,.12,honey,.03)
    poly_xz([(-w/2,1.92),(w/2,1.92),(.2,2.08),(-.2,2.08)],0,.5,honey)
    for s in (-1,1):
        box(s*w*.245,.28,.95,w*.45,.04,1.5,TWO)
        rod((s*w*.245,.29,1.25),(s*w*.245,.32,1.25),.16,milk,10)
        rod((s*w*.245,.3,1.25),(s*w*.245,.34,1.25),.09,ONE,8)
        bead(s*.05,.33,.9,.035,brass)

@thing('Стеллаж на три полки, полки на .12, .67, 1.21 и 1.75 м, задник у −Y',(1.7,.42,1.75))
def shelf():
    w,h=1.7,1.75
    for s in (-1,1):
        box(s*(w/2-.04),0,h/2+.03,.08,.42,h,oak,.012)
    box(0,-.18,h/2+.03,w,.04,h,wood)
    for k in range(4):
        box(0,0,.12+k*(h-.12)/3,w,.42,.06,honey)

# ---------------------------------------------------------------- hearths and tools
@thing('Изразцовая печь, топка у +Y, цвет изразцов',(1.24,.94,1.95),'5d8f96')
def stove_tiled():
    h=1.95
    box(0,0,.14,1.24,.94,.24,stone,.03)
    for z in range(3):
        for k in range(4):
            box((k-1.5)*.275,0,.44+z*.28,.265,.78,.268,tint(ONE,r.uniform(.78,1.0)),.02)
    box(0,0,1.12,1.2,.88,.1,cream,.02)
    for z in range(3):
        for k in range(3):
            box((k-1)*.27,-.08,1.3+z*.26,.26,.56,.25,tint(ONE,r.uniform(.78,1.0)),.02)
    box(0,-.08,h,.94,.66,.1,cream,.02)
    box(0,.4,.5,.46,.04,.34,ink)
    kit.section+='Glow'
    box(0,.425,.44,.34,.02,.16,glass)
    kit.section=kit.section[:-4]
    for s in (-1,1):
        box(s*.25,.42,.5,.05,.05,.4,brass)

@thing('Кухонная плита с котлами и полкой, фасад у +Y',(2.39,.97,2.2))
def stove_kitchen():
    box(0,0,.52,2.29,.9,.93,wood,.02)
    for i in range(4):
        for k in range(3):
            box((i-1.5)*.569,.45,.24+.294*k,.553,.086,.277,r.choice(['a95637','bf744e','d68757']),.02)
    box(0,.51,.51,.76,.06,.59,ink,.03)
    for i in range(6):
        box((i-2.5)*.109,.55,.49,.045,.04,.36,'df6b26')
    box(0,0,1.01,2.39,.97,.106,slate,.027)
    for k in (-1,1):
        u=k*.54
        bead(u,.05,1.32,.326,ink,.88,12)
        rod((u,.05,1.52),(u,.05,1.61),.322,brass,12,.179)
        bead(u,.05,1.65,.068,wood)
        for s in (-1,1):
            box(u+.32*s,.05,1.39,.21,.074,.066,brass)
    box(0,-.37,1.85,2.37,.19,.107,oak,.016)
    for i in range(7):
        u=(i-3)*.31
        rod((u,-.32,1.91),(u,-.32,2.16),.108,['23515a',cream,'347775',red][i%4],9,.13)
        rod((u,-.32,2.16),(u,-.32,2.21),.133,brass)

@thing('Печь с плитой и чайником, задник на оси Y=0: корпус, изразцы',(1.4,.8,2.75),'5d8a4a','f4e6c8')
def stove_small():
    box(0,.4,.17,1.4,.8,.22,stone,.02)
    box(0,.38,.65,1.24,.7,.78,ONE)
    for i in range(4):
        for k in range(2):
            box((i-1.5)*.3,.74,.5+k*.33,.28,.03,.3,TWO if (i+k)%2 else ONE)
    box(0,.4,1.08,1.34,.8,.08,ink,.015)
    box(-.28,.12,1.6,.62,.32,1.0,ONE,.02)
    for k in range(3):
        box(-.28,.29,1.28+k*.3,.3,.02,.2,TWO,0,(0,pi/4 if k%2 else 0,0))
    box(-.28,.12,2.14,.72,.42,.1,TWO,.015)
    rod((-.28,.12,2.1),(-.28,.12,2.75),.11,ink,8)
    box(.3,.77,.52,.4,.05,.34,ink)
    kit.section+='Glow'
    box(.3,.8,.52,.26,.02,.18,glass)
    kit.section=kit.section[:-4]
    rod((.32,.46,1.12),(.32,.46,1.38),.2,TWO,12,.22)
    rod((.32,.46,1.38),(.32,.46,1.42),.23,'8a8d92',12,.1)
    bead(.32,.46,1.44,.04,brass)

@thing('Наковальня, рог к −X, длина основания 1 м',(1.0,.56,.92))
def anvil():
    box(0,0,.09,1.0,.56,.18,tint(steel,.8),.03)
    loft([[(a*sx,b*sy,h) for sx,sy in ((-1,-1),(1,-1),(1,1),(-1,1))]
          for h,a,b in ((.17,.42,.24),(.3,.25,.16),(.42,.25,.16),(.56,.48,.21),(.8,.52,.22))],steel)
    box(.17,0,.84,1.12,.47,.13,pale,.02)
    rod((-.39,0,.77),(-1.06,0,.86),.2,steel,10,.03)
    box(.6,0,.915,.09,.09,.012,ink)

@thing('Меч остриём вниз в плоскости XZ: клинок, рукоять',(.09,.06,1.08),'c3ccd0','912736')
def sword():
    w,l=.045,1.08
    poly_xz([(-w*.25,0),(w*.25,0),(w,.14),(w,l),(-w,l),(-w,.14)],0,.026,ONE)
    box(0,.016,l*.56,w*.45,.012,l*.78,steel)
    box(0,0,l+.02,.29,.06,.055,brass)
    rod((0,0,l+.04),(0,0,l+.24),.026,TWO,6)
    bead(0,0,l+.27,.045,gold,1,6)

@thing('Колесо стоит на ободе, ось вдоль Y: обод, спицы',(1.24,.3,1.24),'b47544','f0dcae')
def wheel():
    R=.6
    def hoop(a,b,t,c,n=20):
        flat=lambda q,y:[(x,y,z+R*1.035) for x,z,_ in ring(q,0,n)]
        loft([flat(a,t/2),flat(a,-t/2),flat(b,-t/2),flat(b,t/2),flat(a,t/2)],c,False)
    hoop(R,R*.85,R*.13,ONE)
    hoop(R*1.035,R,R*.146,iron)
    for k in range(10):
        q=pi*(k+.5)/5
        rod((R*.13*cos(q),0,R*1.035+R*.13*sin(q)),(R*.87*cos(q),0,R*1.035+R*.87*sin(q)),R*.05,TWO,4,R*.036)
    rod((0,-R*.2,R*1.035),(0,R*.2,R*1.035),R*.17,ONE,10)
    for y in (-.13,.13):
        rod((0,R*y-.015,R*1.035),(0,R*y+.015,R*1.035),R*.185,iron,10)

@thing('Двухколёсная тележка, оглобли к +X, цвет колёс',(2.5,1.6,1.2),'502921')
def cart():
    for s in (-1,1):
        v=s*.72
        for i in range(12):
            a,b=[2*pi*(i+q)/12 for q in (0,1)]
            beam(.55*cos(a),v,.6+.55*sin(a),.55*cos(b),v,.6+.55*sin(b),.09,ONE)
        for i in range(4):
            a=pi*i/4
            beam(-.52*cos(a),v,.6-.52*sin(a),.52*cos(a),v,.6+.52*sin(a),.06,honey)
        rod((0,v-.1,.6),(0,v+.1,.6),.12,brass,7)
        box(0,s*.55,1.0,2.4,.06,.36,'b98a5b')
        beam(1.1,s*.42,.72,2.6,s*.36,.32,.09,oak)
        box(s*1.18,0,.98,.06,1.1,.34,'a8764b')
    rod((0,-.72,.6),(0,.72,.6),.05,ink,6)
    for i in range(5):
        box(0,(i-2)*.22,.78,2.4,.2,.06,oak)

# ---------------------------------------------------------------- build
def main():
    out=kit.CATALOG.parent
    out.mkdir(parents=True,exist_ok=True)
    begin(1)
    scene=bpy.context.scene.collection
    listing,objects={},[]
    x=y=deep=0
    for i,(name,(build,note,size,tints)) in enumerate(LIBRARY.items()):
        # Each asset has its own seed, so adding one never changes the others.
        r.seed(name)
        kit.parts.clear()
        kit.section='Main'
        if name.startswith('window_') and tints:
            kit.blue,kit.sea=ONE,TWO
        build()
        kit.blue,kit.sea='23515a','347775'
        layers=[(key[4:],kit.parts[key]) for key in sorted(kit.parts)]
        data=solid(name,layers)
        # What the editor shows: the same pigments with the usual tints filled in.
        shown=data.color_attributes.new(name='Preview',type='FLOAT_COLOR',domain='POINT')
        values=[]
        for _,(_,_,cs) in layers:
            for q in range(0,len(cs),4):
                dye=1 if cs[q+3]==1 or not tints else tint(tints[1 if cs[q+3] else 0],1)
                values.extend((*(cs[q+j]*(1 if dye==1 else dye[j]) for j in range(3)),1))
        shown.data.foreach_set('color',values)
        data.color_attributes.active_color=shown
        # The exporter drops vertex alpha, so UV.x tells the shader whose pigment it is.
        owner=[cs[q+3] for _,(_,_,cs) in layers for q in range(0,len(cs),4)]
        marks=data.uv_layers.new(name='Owner')
        marks.data.foreach_set('uv',[v for loop in data.loops for v in (owner[loop.vertex_index],0)])
        obj=bpy.data.objects.new(name,data)
        scene.objects.link(obj)
        objects.append(obj)
        listing[name]={'note':note,'size':list(size),'tints':[[round(v,4) for v in tint(c,1)] for c in tints],
            'triangles':sum(len(f)-2 for _,v in layers for f in v[1])}
    for obj in objects:
        bpy.ops.object.select_all(action='DESELECT')
        obj.select_set(True)
        kit.save_glb(out/(obj.name+'.glb'),True)
    kit.CATALOG.write_text(json.dumps(listing,ensure_ascii=False,indent=1),encoding='utf8')
    # Lay the shelf out for people who open the scene, small things in front, names below.
    label=bpy.data.materials.new('Label')
    label.diffuse_color=(.05,.04,.06,1)
    rows,x=[[]],0
    for obj in sorted(objects,key=lambda q:q.dimensions.z):
        reach=2*max(abs(v.co.x) for v in obj.data.vertices)
        w=max(1.75,reach+.5)
        if x+w>23:
            rows.append([])
            x=0
        rows[-1].append((obj,x+w/2))
        x+=w
    y=0
    for row in rows:
        y+=max(max(q.dimensions.y for q,_ in row)/2+.5,.9)
        for obj,x in row:
            low=min(v.co.z for v in obj.data.vertices)
            obj.location=(x-11.5,y,-min(0,low))
            font=bpy.data.curves.new(obj.name+' label','FONT')
            font.body=obj.name
            font.size=.23
            font.align_x='CENTER'
            font.materials.append(label)
            text=bpy.data.objects.new(obj.name+' label',font)
            text.location=(x-11.5,y+min(-.5,min(v.co.y for v in obj.data.vertices)*(.35 if obj.name.startswith('tree_') else 1)-.3),.01)
            scene.objects.link(text)
        y+=max(max(q.dimensions.y for q,_ in row)/2,.5)+max(q.dimensions.z for q,_ in row)*.75
    # Contact sheet.
    look=bpy.data.cameras.new('Sheet')
    look.type='ORTHO'
    eye=bpy.data.objects.new('Sheet',look)
    tilt=.72
    eye.location=(0,y/2-30*sin(tilt),30*cos(tilt)+.3)
    eye.rotation_euler=(tilt,0,0)
    scene.objects.link(eye)
    view=bpy.context.scene
    view.camera=eye
    view.render.engine='BLENDER_WORKBENCH'
    view.display.shading.light='STUDIO'
    view.display.shading.color_type='VERTEX'
    view.display.shading.show_cavity=True
    view.display.shading.show_shadows=True
    view.display.shading.show_object_outline=True
    view.display.shading.background_type='VIEWPORT'
    view.display.shading.background_color=(.62,.68,.52)
    view.view_settings.view_transform='Standard'
    view.view_settings.exposure=1.1
    view.render.resolution_x=2400
    view.render.resolution_y=round(100*(y*cos(tilt)+1.6))
    look.ortho_scale=max(view.render.resolution_x,view.render.resolution_y)/100
    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'docs/art/city/city-assets.blend'),compress=True)
    if '--no-sheet' not in sys.argv:
        view.render.filepath=str(ROOT/'docs/art/city/city-assets.png')
        bpy.ops.render.render(write_still=True)
    print('line assets',len(listing),'triangles',sum(v['triangles'] for v in listing.values()))
if __name__=='__main__':
    main()
