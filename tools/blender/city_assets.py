"""The shared library of city things: one mesh per thing, used by every house.

Run headless in Blender 4.2 LTS after changing or adding an asset:
    blender -b --factory-startup --python-exit-code 1 --python tools/blender/city_assets.py
It writes assets/models/city/<name>.glb, catalog.json and README.md next to them, docs/art/city/city-assets.blend.
Houses then place an asset by name: kit.asset('barrel_open',x,y,z,tints=['3f7886']).

Floor centre is the pivot, +Y looks at the street or the room, as in building_parts.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
import building_parts as kit
from building_parts import *
import prop_shapes as props

ONE,TWO='@1','@2'
iron='34313a'
steel='8d99a3'
pale='c3ccd0'
ochre='d9a03c'
pine='c08f5a'
straw='d8b765'
milk='f7ebcd'
LIBRARY={}
SHELF=''
def thing(note,size,*tints,solid=True):
    # size: nominal width, depth and height. tints: colours used when a house names none.
    # solid: a house built with house_kit.py gives it a collision box.
    def keep(f):
        LIBRARY[f.__name__]=(f,note,size,tints,SHELF,solid)
        return f
    return keep

def hoop(x,y,z,rx,rz,c,t=.05,n=20):
    """Whole ring in the X-Z plane, arc draws only its upper half."""
    line([(x+rx*cos(k*2*pi/n),y,z+rz*sin(k*2*pi/n)) for k in range(n+1)],t,c,7)

def ring(t,z,n=12,x=0,y=0):
    return [(x+t*cos(2*pi*i/n),y+t*sin(2*pi*i/n),z) for i in range(n)]

# ---------------------------------------------------------------- openings and light
SHELF='Окна и свет'
def frames(name,note,w,h,shutters):
    def build():
        window_shape(0,0,0,w,h,shutters)
    build.__name__=name
    thing(note,(w,1,h),*(('23515a','347775') if shutters else ()),solid=False)(build)
frames('window_narrow','Арочное окно со ставнями, узкое',1.06,1.76,True)
frames('window_tall','Арочное окно со ставнями',1.27,1.79,True)
frames('window_wide','Арочное окно со ставнями, широкое',1.46,1.88,True)
frames('window_narrow_plain','Арочное окно без ставней, узкое',1.08,1.74,False)
frames('window_tall_plain','Арочное окно без ставней',1.22,1.74,False)
frames('window_wide_plain','Арочное окно без ставней, широкое',1.35,1.68,False)
frames('window_broad_plain','Большое окно мастерской без ставней',1.55,1.72,False)
frames('window_square_plain','Низкое окно без ставней',1.38,1.33,False)

@thing('Цветочный ящик под окно, ставится в точку окна',(1.24,.41,.35),solid=False)
def planter():
    box(0,.32,-.155,1.47,.41,.35,oak,.025)
    for s in (-1,1):
        box(s*.51,.54,-.15,.09,.06,.38,ink)
    for j in range(5):
        bouquet_shape((j-2)*.25,.34,.01,.22,10)

@thing('Подвесной фонарь, точка в центре стекла. Свет добавляет код дома',(.51,.51,.97),solid=False)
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
SHELF='Зелень'
@thing('Букет, 8 кустиков',(.56,.56,.45),solid=False)
def bouquet_small():
    bouquet_shape(0,0,0,.28,9)
@thing('Букет, 14 кустиков',(.56,.56,.45),solid=False)
def bouquet():
    bouquet_shape(0,0,0,.28,15)
@thing('Пышный букет, 26 кустиков',(.56,.56,.45),solid=False)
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
SHELF='Бочки, корзины, запасы'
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
SHELF='Мебель'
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
SHELF='Печи и инвентарь'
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

@thing('Меч остриём вниз в плоскости XZ: клинок, рукоять',(.09,.06,1.08),'c3ccd0','912736',solid=False)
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

# ---------------------------------------------------------------- second shelf
SHELF='Мебель'
@thing('Круглый стол, цвет салфетки',(1.5,1.5,.88),'d9705a')
def table_round():
    t=.75
    rod((0,0,.1),(0,0,.78),.11,oak,8)
    for a in range(3):
        beam(0,0,.3,t*.6*cos(a*2.1),t*.6*sin(a*2.1),.09,.1)
    rod((0,0,.78),(0,0,.86),t,honey,20)
    rod((0,0,.855),(0,0,.872),t*.84,ONE,20)
    rod((0,0,.87),(0,0,.878),t*.66,milk,20)

def padded(w):
    box(0,0,.36,w,.7,.24,ONE,.05)
    box(0,-.33,.72,w+.04,.17,.86,ONE,.05)
    for s in (-1,1):
        box(s*(w/2+.02),.02,.5,.14,.72,.42,tint(ONE,.8),.04)
        for t in (-1,1):
            box(s*(w/2-.03),t*.28,.15,.07,.07,.2,wood)
    n=round(w/.7)
    for k in range(n):
        box((k-(n-1)/2)*w/n,.04,.52,w/n-.16,.46,.1,TWO if k%2==0 else milk,.04)
@thing('Кресло, спинка у −Y: обивка, подушка',(.9,.75,1.15),'8f4a5c','d9a03c')
def armchair():
    padded(.72)
@thing('Диван, спинка у −Y: обивка, подушка',(1.68,.75,1.15),'5d8f96','d9a03c')
def sofa():
    padded(1.5)

@thing('Тумба у кровати',(.52,.46,.62))
def nightstand():
    box(0,0,.33,.48,.42,.5,oak,.02)
    box(0,0,.6,.54,.48,.05,honey,.01)
    for z in (.22,.44):
        box(0,.215,z,.38,.025,.18,honey)
        bead(0,.24,z,.022,brass,1,5)
@thing('Кухонный стол с дверцами, фасад у +Y: корпус, дверцы',(1.9,.68,.92),'35583f','8c9a4c')
def cupboard():
    box(0,0,.45,1.84,.58,.76,ONE,.02)
    box(0,0,.87,1.94,.68,.09,honey,.02)
    for k in range(3):
        u=(k-1)*.6
        box(u,.3,.45,.52,.03,.6,TWO)
        bead(u+.18,.34,.5,.028,brass,1,5)
@thing('Посудный буфет, фасад у +Y: корпус, дверцы',(1.6,.6,2.1),'b0402c','f4d59a')
def dresser():
    box(0,0,.5,1.5,.55,.84,ONE,.02)
    box(0,0,.95,1.62,.62,.07,honey,.015)
    for s in (-1,1):
        box(s*.37,.285,.5,.64,.03,.66,TWO)
        rod((s*.37,.29,.5),(s*.37,.32,.5),.15,ONE,10)
        box(s*.72,-.1,1.5,.07,.32,1.05,ONE)
    box(0,-.25,1.5,1.5,.04,1.05,wood)
    for k in range(2):
        z=1.0+k*.5
        if k:
            box(0,-.1,z-.03,1.44,.32,.05,honey)
        for q in range(5):
            u=(q-2)*.27
            rod((u,-.2,z+.17),(u,-.17,z+.17),.12,[milk,'5d8f96','d9a03c'][(q+k)%3],12)
            rod((u,-.02,z),(u,-.02,z+.13),.05,['b0402c',milk,'35583f'][(q+k)%3],7,.06)
    box(0,-.08,2.05,1.66,.42,.1,honey,.02)
@thing('Полка с посудой и банками, полки те же, что у shelf',(1.7,.42,1.75))
def shelf_jars():
    shelf()
    for k in range(3):
        for q in range(6):
            u=(q-2.5)*.25
            h=r.uniform(.17,.3)
            c=['b0402c','d9a03c','5d8f96','8c9a4c',cream,'8f4a5c'][(q*2+k)%6]
            z=.15+k*.545
            rod((u,.02,z),(u,.02,z+h),.085,c,8,.07)
            rod((u,.02,z+h),(u,.02,z+h+.035),.06,wood,7)
@thing('Книжный стеллаж, полки те же, что у shelf',(1.7,.42,1.75))
def shelf_books():
    shelf()
    for k in range(3):
        u=-.74
        while u<.66:
            t,h=r.uniform(.06,.11),r.uniform(.26,.4)
            box(u+t/2,0,.15+k*.545+h/2,t-.007,.27,h,r.choice(['b0402c','23515a','8c9a4c','d9a03c','8f4a5c',cream]))
            u+=t if r.random()<.88 else .2
@thing('Вешалка на стену с одеждой, стена у −Y, крючки на 1.6 м: две одежды',(1.7,.35,1.2),'35583f','8f4a5c',solid=False)
def coat_rack():
    box(0,.03,1.62,1.7,.06,.12,honey)
    for k in range(4):
        u=(k-1.5)*.42
        rod((u,.05,1.6),(u,.17,1.62),.02,brass,5)
        if k==3:
            loft([[(u+q*cos(a*pi/5),.13+q*sin(a*pi/5)*.5,z) for a in range(10)] for z,q in ((1.42,.23),(1.45,.22),(1.47,.12),(1.6,.09))],straw)
            continue
        loft([[(u+q*cos(a*pi/4),.15+.09*sin(a*pi/4),z) for a in range(8)] for z,q in ((.62+.12*(k%2),.2),(1.15,.17),(1.54,.09))],[ONE,TWO,'7a4128'][k])
@thing('Высокие часы, циферблат у +Y',(.66,.5,2.25))
def clock():
    box(0,0,1.0,.55,.42,1.9,oak,.02)
    box(0,.22,1.0,.32,.03,.8,wood)
    rod((0,.2,1.62),(0,.25,1.62),.19,cream,16)
    beam(0,.26,1.62,0,.26,1.76,.018,ink)
    beam(0,.26,1.62,.09,.26,1.66,.018,ink)
    rod((0,.24,.95),(0,.26,.95),.09,gold,12)
    poly_xz([(-.33,1.93),(.33,1.93),(0,2.22)],0,.48,honey)
@thing('Накрытый стол на четверых: кувшин, хлеб, тарелки и кружки. Ставится на столешницу',(1.7,.82,.3),'5d8f96',solid=False)
def supper():
    for s in (-1,1):
        for t in (-1,1):
            u,v=s*.48,t*.27
            rod((u,v,0),(u,v,.025),.12,ONE,12,.16)
            rod((u,v,.022),(u,v,.032),.11,milk,12)
            rod((u+.25,v,0),(u+.25,v,.13),.05,ONE,7)
            rod((u+.25,v,.13),(u+.25,v,.134),.038,wood,7)
    loft([ring(q,z,9,-.04) for z,q in ((0,.09),(.12,.13),(.22,.07),(.3,.08))],ONE)
    box(.2,0,.012,.34,.22,.024,honey)
    bead(.2,0,.075,.11,'c58a44',.6,8)
@thing('Круглый коврик: край, середина',(2.2,2.2,.04),'5d8f96','d9a03c',solid=False)
def rug_round():
    for k,(q,c) in enumerate(((1.1,ONE),(.88,cream),(.68,TWO),(.42,cream),(.24,ONE))):
        rod((0,0,0),(0,0,.012+k*.005),q,c,26)
@thing('Ковёр с ромбами и бахромой вдоль Y: поле, кайма',(1.5,2.6,.04),'912736','23515a',solid=False)
def rug():
    w,l=1.5,2.6
    box(0,0,.012,w,l,.024,ONE)
    for s in (-1,1):
        for f in (.08,.18):
            box(s*(w/2-f),0,.026,.037,l,.01,brass)
            box(0,s*(l/2-f),.027,w,.037,.01,brass)
        for k in range(17):
            box(-w/2+.045+k*.088,s*(l/2+.05),.01,.043,.12,.016,cream)
    for k in range(3):
        for q,(f,c) in enumerate(((.5,brass),(.41,TWO),(.27,cream),(.15,ONE))):
            box(0,(k-1)*.68,.03+q*.004,f,f,.008,c,0,(0,0,pi/4))

SHELF='Двери и ограды'
@thing('Дверь жилого дома, петли у −X, полотно вдоль X, накладки у +Y: полотно, филёнки',(1.0,.12,2.2),'23515a','d9a03c',solid=False)
def door():
    for k in range(5):
        box((k-2)*.198+.5,0,1.1,.19,.08,2.2,ONE,.012)
    for z in (.4,1.75):
        box(.45,.055,z,.86,.03,.1,ink)
    for z,h in ((.98,.7),):
        box(.5,.055,z+.1,.5,.03,h,TWO,.01)
        box(.5,.07,z+.1,.36,.025,h-.16,ONE,.01)
    rod((.88,.05,1.02),(.88,.12,1.02),.045,brass,8)
@thing('Створка ворот мастерской, петли у −X, накладки у +Y: доски, узор',(1.45,.14,2.45),'35583f','d9a03c',solid=False)
def gate_leaf():
    for k in range(6):
        box(.12+k*.241,0,1.225,.23,.09,2.45,ONE,.012)
    for z in (.4,2.05):
        box(.68,.065,z,1.36,.04,.13,ink)
        for u in (.12,.68,1.24):
            bead(u,.09,z,.035,brass,1,5)
    box(.725,.07,1.225,.72,.04,.72,TWO,0,(0,pi/4,0))
    box(.725,.085,1.225,.5,.04,.5,ONE,0,(0,pi/4,0))
    rod((.725,.09,1.225),(.725,.125,1.225),.13,TWO,8)
@thing('Секция забора 2 м вдоль X со столбом у −X: доски, верхушки',(2.0,.17,1.35),'b47544','ffda76')
def fence():
    box(-1,0,.65,.16,.16,1.3,wood,.018)
    bead(-1,0,1.36,.1,TWO,1,7)
    for z in (.36,.9):
        box(0,-.02,z,2,.07,.1,oak)
    for k in range(7):
        u=-.74+k*.26
        h=.92+.1*sin(k*1.05)
        box(u,.045,.1+h/2,.17,.045,h,tint(ONE,r.uniform(.84,1.0)))
        poly_xz([(u-.085,.1+h),(u+.085,.1+h),(u,.24+h)],.045,.045,TWO if k%3==0 else ONE)
@thing('Конец забора: столб с шаром',(.17,.17,1.4),'ffda76')
def fence_post():
    box(0,0,.65,.16,.16,1.3,wood,.018)
    bead(0,0,1.36,.1,ONE,1,7)

SHELF='Столярное дело'
@thing('Верстак с тисками и досками на нижней полке, тиски у +Y',(2.5,.95,.93))
def workbench():
    props.bench(0,0,2.5,.95,2)
@thing('Щит с инструментами на стену, стена у −Y',(3.75,.25,2.3),solid=False)
def tool_wall():
    props.tool_wall(0,0,3.75)
@thing('Рубанок, киянка и стружка. Ставится на верстак',(1.3,.6,.25),solid=False)
def joiner_kit():
    props.plane(-.35,0,0,.42,oak,.3)
    props.mallet(.35,.08,0,.8)
    props.shavings(0,0,.45,9,0)
@thing('Россыпь стружки на полу',(1.8,1.8,.1),solid=False)
def wood_shavings():
    props.shavings(0,0,.9,24,0)
@thing('Ножной токарный станок вдоль X',(2.9,1.0,1.5))
def lathe():
    props.lathe(0,0)
@thing('Козлы, перекладина вдоль Y',(.6,.9,.66))
def trestle():
    props.trestle(0,0,.6,0,.9)
@thing('Колыбель вдоль Y: корпус, бок с розетками',(.95,1.1,.85),'b47544','5d8f96')
def cradle():
    props.cradle(0,0,0,ONE,None,TWO)
@thing('Точильный круг с педалью',(1.1,.7,1.15))
def grindstone():
    for s in (-1,1):
        for t in (-1,1):
            beam(t*.5,s*.2,.06,t*.36,s*.17,.72,.09,oak)
        box(0,s*.17,.72,1.05,.08,.1,honey)
    rod((0,-.08,.74),(0,.08,.74),.4,'a7a194',20)
    rod((0,-.3,.74),(0,.3,.74),.03,ink,7)
    beam(0,.3,.74,.16,.3,.6,.04,ink)
    box(0,0,.34,.75,.26,.1,'5d8f96')
    box(0,.32,.12,.9,.16,.04,ochre,0,(0,.1,0))
@thing('Чурбак с железными обручами',(.88,.88,.55))
def stump():
    t,h=.44,.52
    rod((0,0,.06),(0,0,h),t*1.1,wood,12,t)
    rod((0,0,h),(0,0,h+.025),t*.96,honey,12)
    rod((0,0,h+.02),(0,0,h+.03),t*.6,oak,12)
    for z in (.17,h-.12):
        rod((0,0,z),(0,0,z+.06),t*1.1,iron,12,t*1.09)

@thing('Штабель брёвен вдоль X',(3.6,1.6,1.15))
def log_pile():
    for k,(y,z) in enumerate(((-.5,.27),(0,.27),(.5,.27),(-.25,.7),(.25,.7))):
        q=r.uniform(-.12,.12)
        props.log((-1.75+q,y,z),(1.75+q,y,z),.25)
    for s in (-1,1):
        for t in (-1,1):
            box(s*1.2,t*.82,.45,.1,.1,.8,oak)

SHELF='Ткачество'
DYES=['912736','c65a33','e2a443','784568','347775','637441','23515a']
@thing('Ткацкий станок, ткач сидит у +Y: ткань, полосы',(2.7,1.6,2.6),'912736','e2a443')
def loom():
    props.loom(0,0,ONE,TWO)
@thing('Красильный чан на кирпичном очаге, цвет краски',(2.1,2.1,1.25),'912736')
def vat():
    props.vat(0,0,ONE,True)
@thing('Красильный чан без очага, цвет краски',(2.0,2.0,1.25),'912736')
def vat_low():
    props.vat(0,0,ONE,False)
@thing('Сновальная мельница, цвет нити',(1.9,1.9,2.25),'c65a33')
def warping_mill():
    props.reel(0,0,ONE)
@thing('Стеллаж с мотками пряжи, моток к −Y',(2.92,.76,2.2))
def yarn_shelf():
    props.yarn_shelf(0,0,0,DYES)
@thing('Прялка, колесо вдоль X, цвет шерсти',(1.3,.5,1.35),'f4d59a')
def spinning_wheel():
    beam(-.55,0,.42,.5,0,.55,.14,oak)
    for u,v in ((-.5,.18),(-.5,-.18),(.45,0)):
        beam(u*.9,v*.5,.46,u*1.1,v*1.2,0,.06,honey)
    for s in (-1,1):
        beam(-.3,s*.09,.45,-.3,s*.09,.9,.05,honey)
    for k in range(16):
        a,b=k*pi/8,(k+1)*pi/8
        rod((-.3+.42*cos(a),0,.88+.42*sin(a)),(-.3+.42*cos(b),0,.88+.42*sin(b)),.032,oak,5)
    for k in range(4):
        a=k*pi/4
        rod((-.3-.41*cos(a),0,.88-.41*sin(a)),(-.3+.41*cos(a),0,.88+.41*sin(a)),.017,honey,5)
    rod((-.3,-.1,.88),(-.3,.1,.88),.06,brass,8)
    rod((.4,0,.5),(.4,0,1.15),.03,honey,6)
    bead(.4,0,1.2,.13,ONE,1.35,8)
    rod((.18,-.08,.82),(.18,.08,.82),.06,ONE,8)
@thing('Рулон ткани стоит торцом на полу, цвет',(.34,.34,1.2),'912736')
def cloth_roll():
    rod((0,0,.02),(0,0,1.12),.15,ONE,12)
    rod((0,0,0),(0,0,1.2),.05,wood,8)
    for z in (.22,.88):
        rod((0,0,z),(0,0,z+.06),.158,brass,12)
@thing('Стопка сложенной ткани: два цвета',(.85,.7,.56),'912736','e2a443')
def cloth_stack():
    for k in range(4):
        box(r.uniform(-.03,.03),r.uniform(-.03,.03),.07+k*.14,.8,.66,.135,ONE if k%2==0 else TWO,.035,(0,0,r.uniform(-.06,.06)))
    box(0,0,.3,.07,.7,.6,cream)

SHELF='Конюшня и двор'
@thing('Лошадь, морда к +Y, цвет масти',(.55,2.1,1.7),'8a5a3a')
def horse():
    # The game creature in its rest pose. Its coat is open, mane and hooves keep their own colours.
    before=set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(ROOT/'assets/models/creatures/horse.glb'))
    fresh=[o for o in bpy.data.objects if o not in before]
    body=next(o for o in fresh if o.type=='MESH' and len(o.data.vertices)>50 and o.data.color_attributes)
    data=body.data
    paint=data.color_attributes[0]
    corner=paint.domain=='CORNER'
    tone=[None]*len(data.vertices)
    for loop in data.loops:
        tone[loop.vertex_index]=tuple(paint.data[loop.index if corner else loop.vertex_index].color)[:3]
    tone=[t or (.1,.1,.1) for t in tone]
    tally={}
    for t in tone:
        key=tuple(round(q/(max(t)+1e-6),1) for q in t)
        tally[key]=tally.get(key,0)+1
    coat=max(tally,key=tally.get)
    top=sorted(max(t) for t in tone if tuple(round(q/(max(t)+1e-6),1) for q in t)==coat)
    top=top[int(len(top)*.9)]
    vs,fs,cs=kit.parts.setdefault(kit.section,([],[],[]))
    m=body.matrix_world
    low=min((m@v.co).z for v in data.vertices)
    for v,t in zip(data.vertices,tone):
        p=m@v.co
        vs.append((-p.x,-p.y,p.z-low))
        same=tuple(round(q/(max(t)+1e-6),1) for q in t)==coat
        f=min(1,max(t)/top)
        # The creature's bluish black mane would shine violet in daylight.
        cs.extend((f,f,f,0) if same else (*((.028,.016,.012) if t[2]>t[0] else t),1))
    fs.extend(list(q.vertices) for q in data.polygons)
    for o in fresh:
        bpy.data.objects.remove(o)
@thing('Кормушка с сеном, стена у −Y',(1.6,.7,1.25))
def manger():
    box(0,.05,.55,1.55,.6,.1,oak,.02)
    for s in (-1,1):
        box(s*.74,.05,.4,.1,.6,.8,wood,.015)
        box(0,.05+s*.3,.72,1.6,.07,.36,honey,.015)
    for k in range(9):
        bead((k-4)*.17,.05+.08*(-1)**k,.86,.19,tint(straw,r.uniform(.8,1.1)),.7,6)
    for k in range(16):
        a,u=r.random()*2*pi,r.uniform(-.7,.7)
        beam(u,.05,.92,u+.2*cos(a),.05+.2*sin(a),1.02+.1*(k%3),.022,'e8cb78')
@thing('Каменная поилка с водой',(1.8,.75,.72))
def trough():
    box(0,0,.3,1.8,.75,.56,stone,.05)
    for s in (-1,1):
        box(0,s*.32,.63,1.8,.12,.18,'baa489',.03)
        box(s*.84,0,.63,.12,.75,.18,'baa489',.03)
    box(0,0,.6,1.6,.54,.05,'7fb3bd')
@thing('Перегородка стойла вдоль Y, столб у +Y, цвет шара',(.2,3.0,1.75),'d69642')
def stall():
    for t in (-1,1):
        box(0,t*1.42,.85,.18,.18,1.7,wood,.02)
    bead(0,1.42,1.82,.13,ONE,1,8)
    for k in range(5):
        box(0,0,.22+k*.2,.08,2.7,.185,tint(honey,r.uniform(.82,1.08)),.01)
    box(0,0,1.18,.13,2.75,.08,oak)
    for k in range(9):
        rod((0,-1.2+k*.3,1.2),(0,-1.2+k*.3,1.56),.025,ink,5)
    box(0,0,1.58,.1,2.75,.07,oak)
@thing('Седло на козлах, цвет чепрака',(.75,1.0,1.25),'912736')
def saddle_stand():
    for t in (-1,1):
        for s in (-1,1):
            beam(s*.3,t*.35,0,0,t*.3,.8,.08,oak)
    rod((0,-.45,.82),(0,.45,.82),.1,honey,8)
    arch=lambda q,h,y:[(q*cos(pi*k/8),y,.55+h*sin(pi*k/8)) for k in range(9)]
    loft([arch(.36,.44,-.4),arch(.36,.42,.4)],ONE)
    loft([arch(.31,.56,-.28),arch(.3,.48,0),arch(.31,.55,.24)],'7a4128')
    rod((0,.24,1.05),(0,.29,1.22),.05,'5c3020',7)
    for s in (-1,1):
        beam(s*.33,0,.75,s*.36,0,.38,.03,ink)
        arc(s*.36,0,.24,.07,.12,steel,.015,6)
@thing('Сбруя на стене, стена у −Y, крючки на 1.75 м',(1.8,.3,1.3),solid=False)
def tack_wall():
    box(0,.03,1.75,1.8,.06,.13,honey)
    for k in range(4):
        u=(k-1.5)*.46
        rod((u,.05,1.74),(u,.18,1.76),.025,brass,5)
        w,h=(.13,.4) if k%2 else (.18,.27)
        c=['7a4128','5c3020'][k%2]
        line([(u+w*cos(2*pi*q/12),.12,1.72-h+h*sin(2*pi*q/12)) for q in range(13)],.035 if k%2==0 else .02,c,5)
        if k%2:
            beam(u-w,.12,1.3,u+w,.12,1.3,.03,c)
            bead(u,.14,1.12,.04,brass,1,5)
@thing('Курица, голова к +X, цвет',(.45,.3,.55),'c9773d',solid=False)
def hen():
    bead(0,0,.24,.16,ONE,.85,6)
    bead(.15,0,.4,.08,ONE,1.1,5)
    beam(-.1,0,.28,-.24,0,.42,.08,ONE)
    box(.16,0,.5,.07,.02,.06,'b8322c')
    beam(.21,0,.4,.28,0,.39,.03,'e2a13a')
    for s in (-1,1):
        rod((0,s*.05,.02),(0,s*.05,.14),.012,'d99a3a',4)
@thing('Гусь, голова к +X',(.8,.4,.8),solid=False)
def goose():
    bead(0,0,.32,.2,'f1ebdd',.8,7)
    beam(-.12,0,.36,-.36,0,.46,.13,'dcd5c6')
    beam(.14,0,.38,.24,0,.72,.08,'f1ebdd')
    bead(.27,0,.75,.075,'f1ebdd',1,5)
    beam(.3,0,.74,.44,0,.71,.05,'e08a35')
    for s in (-1,1):
        rod((0,s*.07,.02),(0,s*.07,.2),.016,'e08a35',4)

def plot(w,d):
    box(0,0,.14,w-.1,d-.1,.2,'5a4031')
    for s in (-1,1):
        box(0,s*(d/2-.04),.16,w,.09,.3,oak)
        box(s*(w/2-.04),0,.16,.09,d,.3,oak)
@thing('Грядка с капустой',(2.4,1.3,.5))
def garden_cabbage():
    plot(2.4,1.3)
    for i in range(5):
        for j in range(2):
            u,v=(i-2)*.45,(j-.5)*.55
            bead(u,v,.34,.2,r.choice(['8fb35e','a2bd6b','7d9f5e']),.7,6)
            bead(u,v,.43,.11,'c4d58c',.8,5)
@thing('Клумба: два цвета лепестков',(2.4,1.3,.65),'d9705a','f0c44c')
def garden_flowers():
    plot(2.4,1.3)
    for i in range(5):
        for j in range(2):
            u,v=(i-2)*.45+r.uniform(-.05,.05),(j-.5)*.55
            bead(u,v,.34,.2,r.choice(leaves[:3]),1.1,5)
            for q in range(3):
                bead(u+.13*cos(q*2.1+i),v+.13*sin(q*2.1+i),.53+.05*q,.075,ONE if (i+j)%2 else TWO,.8,5)
@thing('Кирпичная труба, основание на Z 0, верх на 2.6 м',(.95,.75,2.9),solid=False)
def chimney():
    for k in range(13):
        for q in (-1,1):
            box(q*.21,0,.1+k*.2,.41,.7,.188,tint(['94503a','ab6446','a0583c'][(k+q)%3],r.uniform(.85,1.12)))
    box(0,0,2.65,.98,.86,.14,stone,.03)
    for q in (-1,1):
        rod((q*.2,0,2.7),(q*.2,0,3.0),.13,'9c5638',10,.11)

SHELF='Игрушки и музыка'
@thing('Скрипка на стену, струны к +Y, цвет лака. Крупнее в k раз — виолончель или вывеска',(.42,.14,1.1),'b0602f',solid=False)
def violin():
    for z,t in ((.2,.2),(.52,.155)):
        rod((0,-.035,z),(0,.035,z),t,ONE,18)
        rod((0,.03,z),(0,.042,z),t*.9,tint(ONE,.86),18)
        rod((0,-.045,z),(0,-.03,z),t*1.05,'5c3020',18)
    box(0,0,.36,.21,.07,.3,ONE)
    for s in (-1,1):
        rod((s*.165,-.05,.375),(s*.165,.05,.375),.07,'5c3020',10)
        beam(s*.065,.045,.28,s*.095,.045,.43,.014,ink)
        for z in (.93,.99):
            rod((0,.02,z),(s*.09,.02,z),.017,ink,5)
    box(0,.05,.7,.05,.03,.52,ink)
    box(0,.052,.14,.07,.025,.18,ink)
    box(0,.07,.35,.11,.06,.02,honey)
    for k in range(4):
        rod(((k-1.5)*.02,.095,.35),((k-1.5)*.011,.072,.95),.004,cream,4)
        rod(((k-1.5)*.02,.095,.35),((k-1.5)*.012,.068,.2),.004,cream,4)
    box(0,.02,.97,.05,.05,.16,'5c3020')
    rod((-.035,.03,1.06),(.035,.03,1.06),.045,ONE,8)
@thing('Лошадка-качалка, голова к +X: масть, седло',(1.1,.4,1.05),'e6c48c','b0402c')
def rocking_horse():
    for s in (-1,1):
        line([(-.5,s*.16,.2),(-.25,s*.16,.1),(.1,s*.16,.08),(.35,s*.16,.12),(.55,s*.16,.24)],.028,TWO,5)
        for u in (-.25,.2):
            rod((u*1.2,s*.16,.1),(u,s*.1,.45),.035,ONE,6)
        bead(.5,s*.07,.95,.018,ink,1,5)
    box(0,0,.52,.62,.26,.24,ONE,.05)
    beam(.24,0,.56,.42,0,.9,.17,ONE)
    box(.52,0,.92,.3,.14,.16,ONE,.03)
    box(-.02,0,.65,.26,.3,.05,TWO)
    beam(.2,0,.72,.32,0,1.0,.06,'5c3020')
    beam(-.32,0,.58,-.48,0,.35,.06,'5c3020')
@thing('Игрушки: кубики, волчок, домик, утка. Ставятся на стол или полку',(1.2,.5,.35),solid=False)
def toys():
    for k,(x,y,z,c) in enumerate(((-.5,0,.06,'b0402c'),(-.37,.02,.06,'5d8f96'),(-.44,0,.18,'d9a03c'))):
        box(x,y,z,.115,.115,.115,c,.01,(0,0,.2*k))
    rod((-.15,.06,.02),(-.15,.06,.14),.02,honey,8,.1)
    rod((-.15,.06,.14),(-.15,.06,.17),.1,'8c9a4c',8,.03)
    rod((-.15,.06,.17),(-.15,.06,.25),.012,wood,5)
    box(.13,-.02,.1,.22,.18,.2,cream)
    poly_xz([(0,.2),(.26,.2),(.13,.34)],-.02,.22,'b0402c')
    box(.13,.08,.06,.06,.02,.12,'35583f')
    bead(.46,.02,.1,.09,'e2a443',.8,7)
    bead(.55,.02,.21,.055,'e2a443',1,6)
    box(.62,.02,.2,.06,.05,.02,'c65a33')
    for s in (-1,1):
        rod((.46,.02+s*.09,.05),(.46,.02+s*.12,.05),.05,'5d8f96',9)

SHELF='Ткачество'
def weft(w,l,at):
    # Pattern of a carpet, at(u,v,lift,du,dv,c,turned) lays one flat piece on it.
    at(0,0,0,w,l,ONE,0)
    for s in (-1,1):
        at(s*(w/2-.13),0,.012,.1,l,brass,0)
        at(0,s*(l/2-.13),.014,w,.1,brass,0)
        for k in range(round(l/.32)):
            at(s*(w/2-.3),(k+.5)*l/round(l/.32)-l/2,.014,.13,.13,TWO if k%2 else cream,1)
    n=max(2,round(l/1.15))
    for k in range(n):
        v=(k+.5)*(l-.5)/n-(l-.5)/2
        for q,(f,c) in enumerate(((.78,brass),(.66,TWO),(.42,cream),(.24,ONE))):
            at(0,v,.012+.007*q,f,f,c,1)
@thing('Большой ковёр на стену, стена у −Y, низ на 0: поле, узор',(2.2,.16,3.6),'912736','23515a',solid=False)
def carpet_hung():
    def at(u,v,lift,du,dv,c,turned):
        box(u,.04+lift,v+1.8,du,.03,dv,c,0,(0,pi/4 if turned else 0,0))
    weft(2.2,3.4,at)
    rod((-1.25,.05,3.52),(1.25,.05,3.52),.05,honey,8)
    for s in (-1,1):
        bead(s*1.3,.05,3.52,.08,brass)
    for k in range(20):
        box((k-9.5)*.11,.04,.04,.055,.025,.16,cream)
@thing('Большой ковёр на полу вдоль Y: поле, узор',(2.6,4.2,.05),'912736','23515a',solid=False)
def carpet():
    def at(u,v,lift,du,dv,c,turned):
        box(u,v,.012+lift*.6,du,dv,.022,c,0,(0,0,pi/4 if turned else 0))
    weft(2.6,4.0,at)
    for s in (-1,1):
        for k in range(24):
            box((k-11.5)*.109,s*2.06,.01,.055,.13,.018,cream)
@thing('Козлы с ковром, перекинутым через брус вдоль X: поле, узор',(2.5,1.0,1.55),'912736','23515a')
def carpet_rack():
    for s in (-1,1):
        for t in (-1,1):
            beam(s*1.2,t*.42,0,s*1.2,0,1.5,.1,oak)
        box(s*1.2,0,.4,.08,.6,.08,honey)
    rod((-1.3,0,1.5),(1.3,0,1.5),.07,honey,8)
    slope=.2
    for t in (-1,1):
        def at(u,v,lift,du,dv,c,turned):
            z=.88+v
            box(u,t*(.09+(1.55-z)*slope+lift),z,du,.03,dv,c,0,(Matrix.Rotation(t*slope,3,'X') @ Matrix.Rotation(pi/4 if turned else 0,3,'Y')).to_euler())
        at(0,0,0,2.1,1.3,ONE,0)
        for s in (-1,1):
            at(s*.93,0,.014,.1,1.3,brass,0)
        at(0,-.55,.014,2.1,.09,brass,0)
        for k in (-1,0,1):
            for q,(f,c) in enumerate(((.42,TWO),(.26,cream),(.13,ONE))):
                at(k*.6,-.02,.014+.007*q,f,f,c,1)
    box(0,0,1.57,2.1,.18,.05,ONE,.02)
@thing('Вертикальный ковровый станок, мастер сидит у +Y, ковёр готов наполовину: поле, узор',(2.7,.8,2.5),'912736','23515a')
def carpet_frame():
    for s in (-1,1):
        box(s*1.25,0,1.25,.17,.2,2.5,oak,.02)
        box(s*1.25,0,.08,.2,.8,.16,wood,.02)
    for z in (.3,2.35):
        rod((-1.35,0,z),(1.35,0,z),.11,honey,10)
    for k in range(34):
        rod(((k-16.5)*.066,.05,.3),((k-16.5)*.066,.05,2.35),.012,cream,4)
    box(0,.07,.8,2.2,.04,1.0,ONE)
    for s in (-1,1):
        box(s*1.0,.095,.8,.09,.02,1.0,brass)
    for k in (-1,0,1):
        for q,(f,c) in enumerate(((.46,TWO),(.3,cream),(.15,ONE))):
            box(k*.6,.1+.008*q,.82,f,.02,f,c,0,(0,pi/4,0))
    box(0,.1,1.33,2.2,.08,.06,oak)
    for k in range(9):
        c=['912736','e2a443','23515a','347775',cream][k%5]
        rod(((k-4)*.24,.12,2.12),((k-4)*.24,.12,2.0),.05,c,7)
        rod(((k-4)*.24,.1,2.0),((k-4)*.24,.09,1.45),.008,c,4)

SHELF='Столярное дело'
@thing('Баночки краски и кисти. Ставятся на стол или полку',(1.0,.4,.35),solid=False)
def paint_pots():
    for k,c in enumerate(('b0402c','d9a03c','23515a','f4e6c8','347775')):
        u,v=(k-2)*.2,.06*(-1)**k
        rod((u,v,0),(u,v,.14),.08,honey,9)
        rod((u,v,.14),(u,v,.15),.066,c,9)
    rod((.52,0,0),(.52,0,.16),.06,'9c5638',8,.07)
    for k in range(4):
        a=k*1.6
        rod((.52,0,.05),(.52+.07*cos(a),.07*sin(a),.36),.01,oak,4)
        bead(.52+.07*cos(a),.07*sin(a),.37,.02,('b0402c',ink,'d9a03c','23515a')[k],1.4,5)

SHELF='Конюшня и двор'
@thing('Приставная лестница, верх наклонён к −Y',(.6,.9,3.1),solid=False)
def ladder():
    for s in (-1,1):
        beam(s*.25,.4,0,s*.25,-.4,3.1,.08,honey)
    for k in range(9):
        z=.3+k*.32
        y=.4-.8*z/3.1
        rod((-.27,y,z),(.27,y,z),.028,oak,6)
@thing('Вилы, метла и лопата у стены, стена у −Y',(1.2,.35,1.8),solid=False)
def yard_tools():
    for k in range(3):
        u=(k-1)*.42
        rod((u,.25,.05 if k==1 else .4),(u+.05,.03,1.75),.024,honey,6)
    for q in range(3):
        rod((-.42+(q-1)*.08,.27,.42),(-.42+(q-1)*.1,.3,.05),.012,steel,5)
    beam(-.54,.27,.42,-.3,.27,.42,.03,steel)
    rod((0,.27,0),(0,.24,.4),.14,straw,9,.05)
    rod((0,.245,.3),(0,.24,.36),.075,'b0402c',9)
    box(.42,.28,.22,.24,.03,.36,steel,.01,(.1,0,0))
@thing('Тюк сена, перевязанный верёвкой',(1.1,.65,.6))
def hay_bale():
    box(0,0,.3,1.08,.62,.58,'d9b55d',.05)
    for k in range(26):
        x,y=r.uniform(-.5,.5),r.uniform(-.28,.28)
        a=r.uniform(-.5,.5)
        beam(x,y,.6,x+.22*cos(a),y+.22*sin(a),.605+.03*r.random(),.02,r.choice(['e8cb78','c79f47']))
        s=r.choice((-1,1))
        z=r.uniform(.08,.52)
        beam(x,s*.315,z,x+.2*cos(a),s*.325,min(.56,max(.04,z+.2*sin(a))),.02,r.choice(['e8cb78','c79f47']))
    for s in (-1,1):
        box(s*.28,0,.3,.035,.65,.61,'7a4128')

SHELF='Корабельное дело'
@thing('Модель парусника на подставке, нос к +X: корпус, паруса. Ставится на стол или полку',(1.0,.3,1.0),'8f5735','f4e6c8',solid=False)
def ship_model():
    for s in (-1,1):
        box(s*.18,0,.06,.05,.24,.12,oak)
    hull=[]
    for u,w,low,top in ((-.42,.1,.2,.42),(-.25,.13,.13,.36),(.05,.14,.11,.33),(.28,.09,.14,.36),(.45,.015,.27,.44)):
        hull.append([(u,-w,top),(u,-w*.75,(low+top)/2),(u,0,low),(u,w*.75,(low+top)/2),(u,w,top)])
    loft(hull,ONE)
    beam(.4,0,.42,.56,0,.52,.025,honey)
    for u,h in ((-.2,.8),(.12,.95)):
        rod((u,0,.3),(u,0,h),.014,honey,6)
        for q in (0,1):
            z=h-.13-q*.21
            box(u+.02,0,z,.02,.26+q*.08,.17,TWO)
        box(u-.03,0,h,.08,.01,.05,'b0402c')
@thing('Якорь у стены, стена у −Y',(.95,.3,1.5),solid=False)
def anchor():
    rod((0,.12,.12),(0,.12,1.25),.05,iron,8)
    arc(0,.12,1.36,.11,.11,iron,.03,10)
    box(0,.12,1.12,.7,.09,.09,oak,.02)
    pts=[(.42*sin(a),.12,.5-.42*cos(a)) for a in [(-1.35+k*2.7/10) for k in range(11)]]
    for a,b in zip(pts,pts[1:]):
        rod(a,b,.05,iron,7)
    for s in (-1,1):
        x,y,z=pts[-1] if s>0 else pts[0]
        beam(x-s*.1,.12,z-.04,x+s*.04,.12,z+.16,.13,iron)

SHELF='Литьё и часы'
def gear(x,y,z,t,c,n=12,d=.05):
    # Toothed wheel with its axle along Y.
    rod((x,y-d/2,z),(x,y+d/2,z),t*.86,c,18)
    rod((x,y-d*.7,z),(x,y+d*.7,z),t*.6,tint(c,.72),18)
    for k in range(3):
        a=k*pi/3
        beam(x-t*.7*cos(a),y+d*.55,z-t*.7*sin(a),x+t*.7*cos(a),y+d*.55,z+t*.7*sin(a),t*.13,c)
    for k in range(n):
        a=2*pi*k/n
        box(x+t*.92*cos(a),y,z+t*.92*sin(a),t*.22,d,t*2.1/n,c,0,(0,-a,0))
    rod((x,y-d,z),(x,y+d*1.4,z),t*.14,ink,8)
@thing('Колокол с коромыслом, цвет бронзы. Подвешивай с Z больше 0',(1.0,1.0,1.15),'c8862f')
def bell():
    loft([ring(q,z,16) for z,q in ((.02,.5),(.09,.49),(.2,.4),(.45,.31),(.7,.27),(.84,.22),(.92,.1))],ONE)
    for z,q in ((.13,.465),(.62,.293),(.74,.27)):
        rod((0,0,z),(0,0,z+.035),q,tint(ONE,1.25),16,q*.97)
    rod((0,0,.9),(0,0,1.05),.06,ONE,8)
    box(0,0,1.08,.62,.14,.13,oak,.02)
    for s in (-1,1):
        box(s*.2,0,1.08,.05,.16,.15,ink)
    bead(0,0,.04,.09,ink,1,7)
@thing('Литейная печь с куполом, устье и жёлоб у +Y',(2.3,2.5,2.35))
def furnace():
    box(0,-.15,.16,2.2,2.1,.3,stone,.03)
    for z in range(4):
        n=16
        for k in range(n):
            a=2*pi*(k+.5*(z%2))/n
            if z<3 and sin(a)>.86:
                continue
            box(.88*cos(a),-.15+.88*sin(a),.43+z*.23,.36,.24,.215,tint(['94503a','ab6446','a0583c'][(k+z)%3],r.uniform(.85,1.12)),.02,(0,0,a+pi/2))
    rod((0,-.15,.3),(0,-.15,1.2),.8,'5c3428',14)
    loft([[(q*cos(2*pi*k/14),-.15+q*sin(2*pi*k/14),z) for k in range(14)] for z,q in ((1.22,1.0),(1.5,.93),(1.8,.68),(1.98,.4))],'a0583c')
    for z,q in ((1.2,1.04),(1.62,.88)):
        rod((0,-.15,z),(0,-.15,z+.07),q,ink,18)
    rod((0,-.15,1.9),(0,-.15,2.35),.3,'5c3428',10,.26)
    box(0,.74,1.1,.95,.26,.16,stone,.03)
    for s in (-1,1):
        box(s*.42,.74,.67,.15,.28,.75,stone,.03)
    kit.section+='Glow'
    box(0,.74,.68,.68,.05,.68,glass)
    box(0,1.0,.385,.2,.42,.03,glass)
    kit.section=kit.section[:-4]
    box(0,1.0,.33,.34,.46,.08,iron)
    for s in (-1,1):
        box(s*.14,1.0,.4,.06,.46,.1,iron)
@thing('Подъёмная рама с лебёдкой и крюком вдоль X, крюк на 1.95 м',(2.9,1.4,2.75))
def hoist():
    for s in (-1,1):
        for t in (-1,1):
            beam(s*1.3,t*.6,0,s*1.2,0,2.6,.14,oak)
        box(s*1.27,0,.6,.1,.95,.1,honey)
    box(0,0,2.62,2.8,.2,.22,oak,.03)
    for s in (-1,1):
        rod((s*.08,0,2.42),(s*.08+.03,0,2.42),.14,honey,12)
    rod((0,0,2.5),(0,0,2.1),.022,'cea465',5)
    rod((.1,0,2.42),(1.24,0,1.1),.018,'cea465',5)
    rod((1.24,-.3,1.08),(1.24,.3,1.08),.11,honey,9)
    beam(1.24,.36,1.08,1.24,.36,1.4,.045,ink)
    arc(0,0,1.98,.07,.1,ink,.02,8)
@thing('Настенные часы с маятником, стена у −Y, низ на 0: корпус, крыша',(.62,.3,1.15),'23515a','d9a03c',solid=False)
def wall_clock():
    box(0,.1,.62,.44,.18,.62,ONE,.02)
    poly_xz([(-.33,.9),(.33,.9),(0,1.15)],.1,.26,TWO)
    rod((0,.18,.68),(0,.215,.68),.18,cream,14)
    beam(0,.225,.68,0,.225,.8,.016,ink)
    beam(0,.225,.68,.08,.225,.65,.016,ink)
    rod((0,.1,.32),(0,.1,.08),.012,brass,5)
    rod((0,.08,.07),(0,.12,.07),.07,gold,10)
    for s in (-1,1):
        rod((s*.14,.12,.32),(s*.14,.12,.18+.05*s),.008,ink,4)
        rod((s*.14,.12,.04+.05*s),(s*.14,.12,.19+.05*s),.03,'8f5735',6)
@thing('Башенный часовой механизм в раме, шестерни к +Y',(1.5,.85,1.7))
def clockwork():
    for s in (-1,1):
        for t in (-1,1):
            box(s*.68,t*.33,.82,.09,.09,1.64,ink,.01)
        box(s*.68,0,.12,.13,.8,.12,oak,.02)
    for z in (.3,1.6):
        for t in (-1,1):
            box(0,t*.33,z,1.4,.08,.08,ink)
    gear(-.2,.2,.78,.42,brass,16)
    gear(.36,.26,1.12,.24,'c8862f',10)
    gear(-.24,.1,1.3,.2,steel,9)
    gear(.36,.1,.58,.2,steel,9)
    rod((-.5,-.15,.78),(.5,-.15,.78),.16,honey,10)
    rod((.12,-.05,1.55),(.12,-.05,.42),.015,honey,5)
    rod((.12,-.09,.36),(.12,-.01,.36),.12,gold,12)
@thing('Шестерни, циферблат и инструменты часовщика. Ставятся на стол',(1.3,.5,.22),solid=False)
def clock_parts():
    for u,v,t,c in ((-.5,.05,.13,brass),(-.27,-.09,.09,steel),(-.2,.13,.07,'c8862f')):
        rod((u,v,.01),(u,v,.035),t*.85,c,12)
        for k in range(9):
            a=2*pi*k/9
            box(u+t*.92*cos(a),v+t*.92*sin(a),.022,t*.25,t*.24,.025,c,0,(0,0,a))
        rod((u,v,.03),(u,v,.05),t*.25,ink,6)
    rod((.1,0,.005),(.1,0,.03),.19,cream,16)
    beam(.1,0,.04,.1,.14,.04,.016,ink)
    beam(.1,0,.04,.2,-.04,.04,.016,ink)
    for k in range(3):
        beam(.38+k*.09,-.14,.02,.4+k*.09,.12,.02,.022,[honey,'b0402c',steel][k])
    rod((.68,.02,0),(.68,.02,.14),.055,brass,8,.03)
    rod((.68,.02,.14),(.68,.02,.2),.05,cream,8)
@thing('Штабель слитков, цвет металла',(.95,.62,.4),'c8862f')
def ingots():
    for z,n in ((0,4),(1,3),(2,2)):
        for k in range(n):
            u=(k-(n-1)/2)*.23
            box(u,0,.07+z*.125,.2,.56 if z%2==0 else .5,.115,tint(ONE,r.uniform(.8,1.15)),.025)

SHELF='Игрушки и музыка'
@thing('Марионетка на нитях, стена у −Y, низ на 0: одежда, шапка',(.6,.3,1.3),'b0402c','d9a03c',solid=False)
def puppet():
    for a in (0,pi/2):
        box(0,.14,1.27,.5,.05,.04,oak,0,(0,0,a*.35))
    for u,z in ((-.24,.62),(.24,.62),(0,.98)):
        rod((u,.14,1.26),(u,.14,z),.006,cream,4)
    loft([ring(q,z,8,0,.14) for z,q in ((.36,.16),(.5,.11),(.7,.1))],ONE)
    bead(0,.14,.82,.125,'e8b98a',1.05,9)
    loft([ring(q,z,8,0,.14) for z,q in ((.87,.13),(.93,.1),(1.06,.02))],TWO)
    bead(0,.14,1.07,.035,cream,1,6)
    for s in (-1,1):
        beam(s*.09,.14,.66,s*.24,.14,.6,.05,ONE)
        bead(s*.26,.14,.6,.04,'e8b98a',1,6)
        beam(s*.07,.14,.38,s*.09,.14,.1,.05,TWO)
        box(s*.1,.17,.06,.08,.16,.07,'5c3020',.01)
        bead(s*.045,.25,.85,.017,ink,1,5)
    bead(0,.265,.81,.025,'c4553f',1,5)
@thing('Кукольный театр: ширма со сценой, зрители у +Y: занавес, фронтон',(3.0,1.2,2.75),'b0402c','23515a')
def puppet_stage():
    box(0,-.1,.5,2.9,.9,1.0,TWO,.02)
    for k in range(5):
        box((k-2)*.56,.37,.5,.36,.04,.36,'d9a03c',0,(0,pi/4,0))
    box(0,.05,1.03,3.0,1.15,.08,honey,.02)
    box(0,-.5,1.75,2.7,.05,1.4,'9cc9bd')
    for u,z,t in ((-.6,1.5,.4),(.55,1.42,.5)):
        poly_xz([(u-t,1.08),(u+t,1.08),(u,z+.35)],-.45,.05,'637441')
    rod((.75,-.45,2.1),(.75,-.4,2.1),.16,gold,14)
    for s in (-1,1):
        box(s*1.4,.1,1.75,.14,.7,1.45,'d9a03c',.02)
        for k in range(4):
            rod((s*(.82+k*.15),.38,1.08),(s*(1.05+k*.09),.38,2.32),.09,tint(ONE,.8+.2*(k%2)),7,.06)
    for k in range(7):
        rod(((k-3)*.4,.44,2.38),((k-3)*.4,.44,2.1),.2,tint(ONE,.85+.15*(k%2)),7,.1)
    box(0,.1,2.42,3.0,.8,.12,'d9a03c',.02)
    poly_xz([(-1.4,2.48),(1.4,2.48),(.6,2.68),(0,2.78),(-.6,2.68)],.35,.1,TWO)
    rod((0,.4,2.6),(0,.44,2.6),.1,gold,10)
    for s,c in ((-1,'d9a03c'),(1,'784568')):
        loft([ring(q,z,7,s*.35) for z,q in ((1.08,.13),(1.4,.07))],c)
        bead(s*.35,0,1.5,.1,'e8b98a',1,8)
        loft([ring(q,z,7,s*.35) for z,q in ((1.55,.1),(1.72,.01))],ONE)

SHELF='Стекло'
glassy=['3f8f8a','c4553f','5b8fc0','e2a443','8c5a92','7fb069']
def flask(x,y,z,k,c,shape=0):
    if shape==0:
        p=((0,.075),(.1,.095),(.17,.04),(.27,.035),(.29,.05))
    elif shape==1:
        p=((0,.06),(.06,.1),(.14,.1),(.2,.07),(.26,.1))
    else:
        p=((0,.07),(.02,.03),(.12,.025),(.15,.08),(.25,.09))
    loft([[(x+k*q*cos(a*pi/4),y+k*q*sin(a*pi/4),z+k*v) for a in range(8)] for v,q in p],c)
@thing('Цветное стекло: бутыли, вазы, бокалы. Ставится на стол или полку',(1.2,.4,.4),solid=False)
def glassware():
    for k in range(7):
        flask((k-3)*.17,.07*(-1)**k,0,1.0+.3*((k*2)%3)/2,glassy[k%6],k%3)
@thing('Стеллаж с цветным стеклом, полки те же, что у shelf',(1.7,.42,1.75))
def shelf_glass():
    shelf()
    for k in range(3):
        for q in range(7):
            flask((q-3)*.215,.02,.15+k*.545,1.0+.25*((q+k)%3)/2,glassy[(q*5+k)%6],(q+k)%3)
@thing('Скамья стеклодува с трубкой и раскалённой каплей вдоль X',(2.0,.8,1.0))
def glass_bench():
    box(0,0,.5,1.5,.42,.08,honey,.015)
    for s in (-1,1):
        for t in (-1,1):
            beam(s*.62,t*.15,.48,s*.7,t*.24,0,.08,oak)
        box(s*.72,0,.7,.08,.62,.08,oak)
        box(s*.72,-.2,.58,.07,.07,.2,oak)
    rod((-.95,.18,.78),(.78,.18,.78),.025,steel,7)
    bead(.92,.18,.78,.13,'e8752f',1.15,9)
    box(-.2,-.05,.56,.3,.16,.04,steel,.01)
    rod((.3,-.08,.54),(.3,-.08,.66),.06,'5d8f96',8)

SHELF='Луки и стрелы'
def bow_shape(x,y,z,h,c,arrow=False):
    # Upright bow with its belly towards +X.
    p=[(x+.24*h*(1-(2*k/12-1)**2)-.03*h*(k in(0,12)),y,z+h*k/12) for k in range(13)]
    for k,(a,b) in enumerate(zip(p,p[1:])):
        rod(a,b,.022*h*(1.25-abs(k-5.5)/8),c if k not in(5,6) else ink,6)
    rod(p[0],p[-1],.005*h,cream,4)
@thing('Лук на стену, стена у −Y, низ на 0, цвет дерева. Крупнее в k раз — вывеска',(.45,.12,1.5),'b67a44',solid=False)
def bow():
    bow_shape(-.12,.06,0,1.5,ONE)
@thing('Стойка с шестью луками, лицо к +Y',(1.9,.55,1.75))
def bow_rack():
    for s in (-1,1):
        box(s*.9,0,.8,.09,.12,1.6,oak,.01)
        box(s*.9,0,.05,.11,.55,.1,wood,.01)
    for z in (.42,1.3):
        box(0,-.05,z,1.8,.07,.12,honey)
    for k in range(6):
        bow_shape(-.8+k*.3,.06,.12,1.4+.1*(k%2),['b67a44','855039','d8ab6a','7a4128','c99257','5c3020'][k])
@thing('Мишень на треноге, лицо к +Y: круг, центр',(1.2,.8,1.75),'b0402c','f4e6c8')
def target():
    for s in (-1,1):
        beam(s*.48,.12,0,s*.1,-.02,1.72,.08,oak)
    beam(0,-.5,0,0,-.05,1.6,.08,oak)
    rod((0,0,1.05),(0,.14,1.05),.58,straw,22)
    for k,(q,c) in enumerate(((.54,ONE),(.42,TWO),(.3,ONE),(.18,TWO),(.08,gold))):
        rod((0,.14,1.05),(0,.15+k*.006,1.05),q,c,22)
    for u,z in ((.1,1.12),(-.2,.95),(.05,.88)):
        rod((u,.15,z),(u+.02,.62,z+.05),.012,honey,5)
        box(u+.02,.6,z+.05,.07,.1,.015,'5d8f96')
        box(u+.02,.6,z+.05,.015,.1,.07,'5d8f96')
@thing('Бочонок со стрелами, цвет оперения',(.55,.55,1.15),'b0402c')
def arrow_barrel():
    rod((0,0,.02),(0,0,.55),.25,oak,10,.22)
    for z in (.1,.42):
        rod((0,0,z),(0,0,z+.05),.262,ink,10,.258)
    for k in range(9):
        a=k*2.4
        q=.05+.12*(k%3)/2
        u,v=q*cos(a),q*sin(a)
        rod((u,v,.5),(u*1.5,v*1.5,1.08),.011,honey,4)
        for t in (0,pi/2):
            box(u*1.45,v*1.45,1.03,.075,.012,.16,ONE if k%2 else cream,0,(0,0,t))
@thing('Стрелы, перья и наконечники. Ставятся на стол',(1.1,.5,.12),solid=False)
def fletcher_kit():
    for k in range(5):
        v=-.18+k*.07
        rod((-.45,v,.02),(.25,v+.02,.02),.011,honey,4)
        box(-.4,v,.03,.13,.045,.012,['b0402c',cream,'5d8f96','e2a443','637441'][k])
        rod((.25,v+.02,.02),(.33,v+.02,.02),.025,steel,5,.004)
    rod((.47,.08,0),(.47,.08,.1),.07,'9c5638',8,.08)
    for k in range(4):
        beam(.47,.08,.08,.47+.09*cos(k*1.6),.08+.09*sin(k*1.6),.25,.022,[cream,'5d8f96','b0402c',cream][k])

SHELF='Таверна'
@thing('Барная стойка с кранами и кружками, гости у +Y: панели, накладки',(2.8,.85,1.35),'35583f','d9a03c')
def bar():
    box(0,-.05,.5,2.7,.6,1.0,ONE,.02)
    for k in range(4):
        box((k-1.5)*.65,.27,.5,.4,.04,.4,TWO,0,(0,pi/4,0))
        box((k-1.5)*.65,.285,.5,.24,.04,.24,ONE,0,(0,pi/4,0))
    box(0,0,1.04,2.85,.85,.1,honey,.025)
    rod((-1.35,.36,.18),(1.35,.36,.18),.03,brass,7)
    for k in range(3):
        rod((-.95+k*.22,-.1,1.09),(-.95+k*.22,-.1,1.32),.03,brass,7)
        beam(-.95+k*.22,-.1,1.3,-.95+k*.22,.03,1.27,.035,brass)
    for k in range(4):
        mug(.05+k*.3,.1*(-1)**k,1.09)
def mug(x,y,z):
    rod((x,y,z),(x,y,z+.17),.075,oak,9)
    rod((x,y,z+.04),(x,y,z+.06),.08,brass,9)
    bead(x,y,z+.18,.075,cream,.55,7)
    arc(x+.1,y,z+.09,.04,.055,oak,.013,7)
@thing('Кружки, кувшин и сыр. Ставятся на стол',(1.0,.5,.32),solid=False)
def mugs():
    for u,v in ((-.38,.12),(-.12,-.15),(.38,.14)):
        mug(u,v,0)
    loft([ring(q,z,9,.05,.1) for z,q in ((0,.08),(.12,.12),(.22,.06),(.3,.075))],'5d8f96')
    rod((.34,-.15,0),(.34,-.15,.09),.14,'e2a443',10)
@thing('Три бочки с кранами на козлах, лицо к +Y',(2.4,.95,1.65))
def keg_rack():
    for z,us in ((.45,(-.6,.6)),(1.2,(0,))):
        for u in us:
            rod((u,-.42,z),(u,0,z),.36,oak,14,.41)
            rod((u,0,z),(u,.4,z),.41,oak,14,.36)
            for y in (-.34,.3):
                rod((u,y,z),(u,y+.06,z),.4,ink,14)
            rod((u,.4,z),(u,.415,z),.3,honey,14)
            rod((u,.4,z-.2),(u,.55,z-.2),.03,brass,7)
            box(u,.52,z-.14,.03,.03,.1,brass)
    for y in (-.25,.22):
        box(0,y,.06,2.4,.12,.12,wood,.01)
        for s in (-1,1):
            box(s*1.1,y,.2,.14,.12,.3,wood)
@thing('Камин с огнём, стена у −Y, цвет изразцов',(2.1,.9,2.4),'5d8f96')
def fireplace():
    box(0,0,.08,2.1,.9,.16,stone,.03)
    for s in (-1,1):
        for z in range(4):
            box(s*.78,-.05,.32+z*.3,.46,.7,.29,tint(stone,r.uniform(.84,1.1)),.03)
        rod((s*.78,.31,.85),(s*.78,.34,.85),.13,ONE,8)
    box(0,-.35,.7,1.2,.1,1.2,ink)
    box(0,.02,1.42,2.1,.86,.18,honey,.03)
    for k in range(6):
        box((k-2.5)*.3,.33,1.26,.27,.06,.16,ONE if k%2 else cream)
    loft([[(-a,-.4,z),(a,-.4,z),(a,b,z),(-a,b,z)] for z,a,b in ((1.5,.85,.25),(2.4,.45,-.05))],lime)
    for k,u in enumerate((-.25,.05,.3)):
        rod((u-.2,-.05,.24+.08*(k%2)),(u+.2,.12,.26),.07,wood,7)
    kit.section+='Glow'
    for u,h,t in ((-.22,.42,.13),(.02,.62,.17),(.25,.38,.12)):
        loft([ring(q,z,6,u,-.02) for z,q in ((.28,t),(.28+h*.45,t*.8),(.28+h,.01))],glass)
    kit.section=kit.section[:-4]
    for u,c in ((-.7,'b0402c'),(.0,brass),(.7,'35583f')):
        rod((u,0,1.51),(u,0,1.72),.06,c,8,.08)

SHELF='Алхимия'
@thing('Котёл на каменном очаге, цвет варева',(1.5,1.5,1.35),'7fb069')
def cauldron():
    for k in range(11):
        a=k*2*pi/11
        box(.6*cos(a),.6*sin(a),.13,.34,.22,.24,tint(stone,r.uniform(.8,1.1)),.04,(0,0,a+pi/2))
    for k in range(3):
        a=k*pi/3
        rod((-.42*cos(a),-.42*sin(a),.12),(.42*cos(a),.42*sin(a),.14),.06,wood,7)
        rod((.5*cos(a*2),.5*sin(a*2),.1),(.42*cos(a*2),.42*sin(a*2),.6),.04,ink,6)
    kit.section+='Glow'
    loft([ring(q,z,8) for z,q in ((.14,.26),(.28,.2),(.42,.02))],glass)
    kit.section=kit.section[:-4]
    loft([ring(q,z,14) for z,q in ((.38,.2),(.5,.46),(.75,.6),(1.0,.55),(1.1,.47),(1.17,.54))],'3a3a42')
    rod((0,0,1.17),(0,0,1.185),.47,ONE,14)
    for u,v,q in ((.15,.1,.1),(-.18,.06,.13),(.02,-.2,.08),(.25,-.12,.06)):
        bead(u,v,1.2,q,tint(ONE,1.25),.7,7)
    rod((-.1,.05,1.1),(-.42,.3,1.75),.028,honey,6)
@thing('Перегонный прибор: колбы, трубка, горелка. Ставится на стол, жидкости',(1.3,.45,.75),'7fb069','8c5a92',solid=False)
def alembic():
    flask(-.42,0,.22,2.0,ONE,0)
    for a in (0,2.1,4.2):
        rod((-.42+.14*cos(a),.14*sin(a),0),(-.42+.09*cos(a),.09*sin(a),.24),.012,ink,4)
    rod((-.42,0,0),(-.42,0,.08),.05,brass,8)
    bead(-.42,0,.13,.035,'e8752f',1.6,6)
    line([(-.42,0,.78),(-.3,0,.88),(-.05,0,.8),(.12,0,.5),(.16,0,.36)],.02,brass,6)
    flask(.18,0,0,1.6,TWO,1)
    rod((.52,.05,0),(.52,.05,.05),.14,oak,9)
    for k in range(3):
        a=k*2.1
        rod((.52+.07*cos(a),.05+.07*sin(a),.03),(.52+.07*cos(a),.05+.07*sin(a),.24),.03,('c4553f','e2a443','5b8fc0')[k],7)
    rod((.5,-.14,0),(.5,-.14,.1),.05,stone,8,.075)
    beam(.5,-.14,.08,.56,-.18,.2,.025,stone)
@thing('Пучки сушёных трав на жерди, стена у −Y, жердь на 1.75 м',(1.9,.3,.75),solid=False)
def herbs():
    rod((-.95,.13,1.75),(.95,.13,1.75),.03,oak,6)
    for k in range(7):
        u=(k-3)*.27
        c=['637441','8c9a4c','784568','59723f','d9a03c','8f4a5c','7fb069'][k]
        h=.38+.1*(k%3)/2
        rod((u,.13,1.74),(u,.13,1.6),.025,'cea465',5)
        loft([ring(q,z,7,u,.13) for z,q in ((1.62,.03),(1.62-h*.7,.12),(1.62-h,.05))],c)
        for q in range(3):
            bead(u+.07*cos(q*2.1),.13+.07*sin(q*2.1),1.62-h*.85,.045,tint(c,1.3),1,5)

SHELF='Шитьё и шляпы'
def hat_shape(x,y,z,c,band,kind=0,k=1):
    if kind==0:
        p=((0,.24),(.025,.25),(.03,.15),(.26,.165),(.27,.02))
    elif kind==1:
        p=((0,.33),(.025,.32),(.04,.14),(.13,.13),(.17,.05))
    else:
        p=((0,.28),(.03,.27),(.045,.14),(.25,.08),(.46,.01))
    loft([[(x+k*q*cos(a*pi/7),y+k*q*sin(a*pi/7),z+k*v) for a in range(14)] for v,q in p],c)
    rod((x,y,z+k*.035),(x,y,z+k*.085),k*.158 if kind==0 else k*.15,band,14,k*.158 if kind==0 else k*.138)
    if kind==1:
        beam(x+k*.13,y,z+k*.07,x+k*.3,y+k*.05,z+k*.3,k*.05,cream)
@thing('Цилиндр: шляпа, лента. Ставится на стол или полку, крупнее в k раз — вывеска',(.5,.5,.28),'2b3f63','d9a03c',solid=False)
def hat_top():
    hat_shape(0,0,0,ONE,TWO,0)
@thing('Широкополая шляпа с пером: шляпа, лента',(.66,.66,.32),'8f4a5c','d9a03c',solid=False)
def hat_wide():
    hat_shape(0,0,0,ONE,TWO,1)
@thing('Остроконечная шляпа волшебника: шляпа, лента',(.56,.56,.47),'784568','ffda76',solid=False)
def hat_pointed():
    hat_shape(0,0,0,ONE,TWO,2)
@thing('Напольная стойка с семью шляпами',(1.3,1.3,1.95))
def hat_stand():
    rod((0,0,0),(0,0,.08),.35,oak,12)
    rod((0,0,.05),(0,0,1.62),.05,honey,8)
    for k in range(6):
        a=k*pi/3
        z=.75+.5*(k%2)
        beam(0,0,z-.12,.42*cos(a),.42*sin(a),z,.04,oak)
        hat_shape(.45*cos(a),.45*sin(a),z,['912736','2b3f63','8c9a4c','d9a03c','784568','347775'][k],cream if k%2 else 'ffda76',k%3,.85)
    hat_shape(0,0,1.62,'c4553f','ffda76',0)
@thing('Портновский манекен: платье, пояс и кайма',(.75,.75,1.75),'347775','ffda76')
def mannequin():
    for a in range(3):
        beam(0,0,.18,.3*cos(a*2.1),.3*sin(a*2.1),.03,.05,oak)
    loft([ring(q,z,14) for z,q in ((.22,.37),(.3,.36),(.95,.15),(1.02,.14),(1.3,.21),(1.42,.17),(1.48,.07))],ONE)
    rod((0,0,.24),(0,0,.3),.375,TWO,14,.36)
    rod((0,0,.94),(0,0,1.02),.16,TWO,14)
    rod((0,0,1.46),(0,0,1.6),.06,'ead2a4',9)
    bead(0,0,1.65,.07,honey,1,8)
    for s in (-1,1):
        bead(s*.2,0,1.33,.1,ONE,1,7)
    for k in range(3):
        bead(0,.19-.01*k,1.12+k*.1,.02,TWO,1,5)
@thing('Вешало с платьями и плащами вдоль X',(2.2,.6,1.7))
def garment_rail():
    for s in (-1,1):
        box(s*1.05,0,.83,.07,.07,1.66,oak,.01)
        box(s*1.05,0,.05,.09,.6,.09,wood,.01)
    rod((-1.1,0,1.62),(1.1,0,1.62),.03,brass,8)
    for k in range(9):
        u=(k-4)*.22
        c=['912736','347775','e2a443','2b3f63','784568','8c9a4c','c4553f',cream,'5d8f96'][k]
        low=.35+.2*((k*2)%3)/2
        loft([[(u+w,-d,z),(u+w,d,z),(u-w,d,z),(u-w,-d,z)] for z,d,w in ((low,.27,.07),(1.1,.19,.06),(1.45,.22,.05),(1.55,.05,.03))],c)
        rod((u,0,1.54),(u,0,1.63),.01,ink,4)
        box(u,0,low+.05,.15,.55,.05,cream if k%2 else brass)
@thing('Ножницы, катушки, подушечка и отрез ткани. Ставятся на стол, цвет ткани',(1.3,.55,.2),'912736',solid=False)
def sewing_kit():
    box(-.35,0,.02,.6,.46,.04,ONE,.01,(0,0,.1))
    for k in range(4):
        u=.1+k*.13
        rod((u,.14,0),(u,.14,.02),.05,honey,8)
        rod((u,.14,.02),(u,.14,.12),.04,['e2a443','347775','c4553f',cream][k],8)
        rod((u,.14,.12),(u,.14,.14),.05,honey,8)
    for s in (-1,1):
        beam(.1,-.1-s*.05,.025,.45,-.1+s*.05,.03,.03,steel)
        rod((.05,-.1-s*.08,.015),(.05,-.1-s*.08,.035),.05,'b0402c',8)
    bead(.6,-.1,.05,.08,'b0402c',.75,8)
    for k in range(3):
        rod((.6+.03*k,-.1,.08),(.62+.05*k,-.08,.18),.005,steel,4)
@thing('Большое зеркало в раме на подставке, лицо к +Y, цвет рамы',(.95,.5,1.95),'d9a03c')
def mirror():
    for s in (-1,1):
        box(s*.38,0,.06,.09,.5,.1,oak,.02)
        box(s*.42,0,1.0,.09,.09,1.8,ONE,.02)
    for z in (.28,1.86):
        box(0,0,z,.88,.09,.1,ONE,.02)
    box(0,-.01,1.07,.76,.04,1.5,'b9dbe0')
    for u in (-.12,.02):
        beam(u-.15,.02,.75,u+.18,.02,1.35,.03,'e6f3f2')
    poly_xz([(-.3,1.9),(.3,1.9),(0,2.02)],0,.08,ONE)

SHELF='Пекарня'
def loaf(x,y,z,k,c='c98a45',long=False):
    q=1.9 if long else 1.15
    loft([[(x+k*q*u*cos(a*pi/5),y+k*.8*u*sin(a*pi/5),z+k*v) for a in range(10)] for v,u in ((0,.8),(.25,1),(.6,.85),(.85,.35))],c)
    for s in (-1,0,1):
        beam(x+s*k*.5*q-k*.12,y-k*.35,z+k*(.83 if s==0 else .7),x+s*k*.5*q+k*.12,y+k*.35,z+k*(.83 if s==0 else .7),k*.13,'f0d49a')
@thing('Хлебная печь с огнём, устье к +Y, цвет изразцов',(2.4,1.8,2.5),'c4553f')
def bread_oven():
    box(0,0,.42,2.4,1.8,.84,tint(stone,.9),.05)
    box(0,.05,.88,2.5,1.9,.1,'cdbfa6',.03)
    loft([[(1.12*q*cos(a*pi/9),-.05+.8*q*sin(a*pi/9),z) for a in range(18)] for z,q in ((.93,1),(1.4,.97),(1.75,.78),(1.98,.42),(2.03,.05))],'e4d3b4')
    box(-.0,-.55,2.1,.6,.5,.8,tint('a45a40',1),.03)
    for k in range(9):
        a=pi*(k+.5)/9
        box(.52*cos(a),.76,1.05+.48*sin(a),.2,.2,.17,ONE if k%2 else cream,.02,(0,pi/2-a,0))
    box(0,.72,1.18,.8,.1,.55,ink,.02)
    kit.section+='Glow'
    for k in range(3):
        rod((-.22+k*.22,.79,.97),(-.22+k*.22,.79,1.2+.09*(k%2)),.09,glass,6,.01)
    kit.section=kit.section[:-4]
    rod((-.75,.95,.3),(-.75,.95,2.0),.025,honey,6)
    box(-.75,.97,2.1,.32,.04,.42,honey,.03)
    for k in range(5):
        rod((.45+.16*(k%3),.72,.15+.13*(k//3)),(.45+.16*(k%3),1.0,.15+.13*(k//3)),.065,oak,7)
@thing('Корзина с хлебом: ткань',(.85,.65,.5),'c4553f')
def bread_basket():
    loft([[(.4*q*cos(a*pi/7),.3*q*sin(a*pi/7),z) for a in range(14)] for z,q in ((0,.75),(.05,.8),(.26,1.0),(.28,.88))],'c79a55')
    box(0,0,.24,.62,.44,.05,ONE,.02)
    for x,y,k in ((-.17,.05,.14),(.15,-.05,.15),(0,.12,.12),(.02,-.12,.12)):
        loaf(x,y,.26,k,('c98a45','b8743a','d9a05a')[int(k*100)%3])
    for x in (-.12,.1):
        rod((x,-.05,.2),(x*1.8,.12,.72),.04,'d9a05a',7,.03)
@thing('Полка с хлебом и пирогами, стена у −Y',(1.6,.5,1.95))
def shelf_bread():
    for s in (-1,1):
        box(s*.76,0,.97,.08,.46,1.94,oak,.02)
    box(0,-.21,.97,1.5,.04,1.9,wood)
    for j in range(4):
        z=.16+j*.5
        box(0,0,z,1.5,.46,.06,honey,.01)
        if j==3:
            break
        for k in range(3):
            loaf(-.47+k*.47,.02,z+.03,.15+.02*((j+k)%2),('c98a45','b8743a','d9a05a')[(j+k)%3],j==1)
    box(0,.0,1.93,1.7,.52,.08,oak,.02)
@thing('Торты и пирожные под стеклом не спрятаны, стоят на ножках. Ставятся на стол, крем',(1.3,.5,.5),'e59aa8','f4e6c8',solid=False)
def cakes():
    for x,h,q,a,b in ((-.42,.16,.2,ONE,TWO),(.05,.1,.23,TWO,ONE),(.46,.2,.16,'8a5a3a',cream)):
        rod((x,0,0),(x,0,.02),.1,'cfe0e2',12)
        rod((x,0,.02),(x,0,h),.025,'cfe0e2',8)
        rod((x,0,h),(x,0,h+.02),q+.05,'e6f3f2',16)
        rod((x,0,h+.02),(x,0,h+.13),q,a,16)
        rod((x,0,h+.13),(x,0,h+.17),q+.012,b,16)
        rod((x,0,h+.17),(x,0,h+.24),q*.62,a,14)
        for k in range(6):
            t=k*pi/3
            bead(x+q*.82*cos(t),q*.82*sin(t),h+.19,.03,'b0303c',1,6)
        bead(x,0,h+.27,.045,'b0303c',1,7)
@thing('Тесто, скалка, мука и формы. Ставятся на стол',(1.3,.6,.2),solid=False)
def baking_kit():
    loft([ring(q,z,12,-.35,0) for z,q in ((0,.2),(.07,.21),(.12,.12),(.13,.02))],'f2ddb0')
    rod((-.05,-.12,.05),(.5,.08,.05),.05,honey,9)
    for s,p in ((-1,(-.05,-.12)),(1,(.5,.08))):
        rod((*p,.05),(p[0]+s*.12,p[1]+s*.044,.05),.022,oak,7)
    bead(.45,-.17,.0,.13,'f7f0e2',.4,9)
    for k in range(4):
        rod((-.1+k*.13,.2,0),(-.1+k*.13,.2,.05),.05,'e8c787',8)

SHELF='Книги и карты'
@thing('Стопка книг. Ставится на стол или пол',(.45,.4,.4),'912736','347775',solid=False)
def book_stack():
    for k,(c,w,a) in enumerate(((ONE,.4,.05),(TWO,.36,-.15),('d9a03c',.38,.2),('2b3f63',.32,-.05),('8c9a4c',.28,.3))):
        z=.04+k*.075
        box(0,0,z,w,.28,.07,c,.008,(0,0,a))
        box(.012*cos(a),.012*sin(a),z,w-.03,.285,.045,cream,0,(0,0,a))
@thing('Раскрытая книга. Ставится на стол, обложка',(.62,.42,.1),'912736',solid=False)
def book_open():
    box(0,0,.012,.6,.4,.024,ONE,.005)
    for s in (-1,1):
        box(s*.145,0,.05,.28,.36,.03,cream,.005,(0,s*.12,0))
        for k in range(5):
            box(s*.145,.12-k*.058,.069,.2,.012,.004,'8b7a68',0,(0,s*.12,0))
@thing('Глобус на ножке, цвет моря',(.75,.75,1.25),'3f7fa0')
def globe():
    rod((0,0,0),(0,0,.07),.3,oak,12)
    rod((0,0,.07),(0,0,.5),.04,honey,8)
    hoop(0,0,.85,.38,.38,brass,.03,22)
    bead(0,0,.85,.33,ONE,1,14)
    for a,b,q in ((.3,.4,.15),(1.3,-.2,.18),(2.4,.5,.13),(3.4,0,.2),(4.6,.35,.15),(5.4,-.45,.12)):
        bead(.23*cos(a)*cos(b),.23*sin(a)*cos(b),.85+.23*sin(b),q*.82,'8c9a4c' if q<.17 else 'd9b45e',1,8)
@thing('Стеллаж с книгами от пола до двух метров, стена у −Y',(1.7,.45,2.25))
def book_wall():
    colours=('912736','347775','d9a03c','2b3f63','784568','8c9a4c','c4553f','5d8f96')
    for s in (-1,1):
        box(s*.81,0,1.1,.08,.42,2.2,oak,.02)
    box(0,-.19,1.1,1.6,.04,2.15,wood)
    for j in range(5):
        z=.1+j*.42
        box(0,0,z,1.58,.4,.05,honey,.01)
        x=-.75
        while x<.7:
            w=r.uniform(.08,.15)
            h=r.uniform(.24,.34)
            if r.random()<.1:
                x+=.12
                continue
            box(x+w/2,.02,z+.025+h/2,w-.008,.27,h,r.choice(colours),0)
            x+=w
    box(0,0,2.21,1.76,.48,.08,oak,.02)
@thing('Карта земель в раме, стена у −Y, низ на 1.0 м',(1.9,.1,1.25),solid=False)
def map_board():
    box(0,0,1.62,1.9,.06,1.25,oak,.02)
    box(0,.035,1.62,1.76,.03,1.11,'e8d3a0')
    for x,z,q,c in ((-.4,1.75,.3,'8c9a4c'),(-.15,1.55,.22,'8c9a4c'),(.45,1.5,.27,'d9a03c'),(.35,1.9,.16,'5d8f96')):
        rod((x,.045,z),(x,.062,z),q,c,9)
    line([(-.75,.07,1.3),(-.4,.07,1.6),(-.05,.07,1.62),(.3,.07,1.45),(.62,.07,1.75)],.014,'b0303c',5)
    for a in (0,pi/4):
        box(.68,.065,1.27,.2,.02,.03,ink,0,(0,a,0))
        box(.68,.065,1.27,.03,.02,.2,ink,0,(0,a,0))

SHELF='Чай и пряности'
@thing('Чайный ящик с росписью, крышка приоткрыта: дерево, узор',(.75,.6,.7),'347775','ffda76')
def tea_chest():
    box(0,0,.27,.72,.56,.54,ONE,.02)
    for s in (-1,1):
        box(s*.35,0,.27,.05,.6,.56,TWO,.01)
        rod((0,s*.28,.28),(0,s*.295,.28),.14,TWO,10)
        rod((0,s*.29,.28),(0,s*.303,.28),.08,ONE,8)
    box(0,0,.545,.6,.46,.03,'5a4a2c',0)
    box(0,-.24,.66,.72,.06,.34,ONE,.02,(-.35,0,0))
@thing('Открытые мешки с пряностями, четыре в ряд',(2.3,.65,.6))
def spice_sacks():
    for k,c in enumerate(('c4553f','e2a443','8c9a4c','7a4a2c')):
        x=-.84+k*.56
        loft([ring(q,z,12,x,0) for z,q in ((0,.22),(.12,.28),(.36,.26),(.44,.29),(.46,.23))],'cdb083')
        loft([ring(q,z,12,x,0) for z,q in ((.42,.24),(.5,.15),(.56,.02))],c)
    rod((-.28,.02,.46),(-.2,.16,.75),.02,honey,5)
@thing('Чайник. Ставится на стол, крупнее в k раз — вывеска: чайник, узор',(.6,.4,.42),'347775','ffda76',solid=False)
def teapot():
    loft([ring(q,z,16) for z,q in ((0,.1),(.03,.12),(.09,.17),(.18,.19),(.26,.15),(.29,.1))],ONE)
    rod((0,0,.13),(0,0,.17),.193,TWO,16)
    loft([ring(q,z,14) for z,q in ((.285,.11),(.32,.09),(.35,.02))],TWO)
    bead(0,0,.375,.03,ONE,1,8)
    line([(.15,0,.12),(.25,0,.16),(.29,0,.25),(.34,0,.3)],.035,ONE,8)
    line([(-.13,0,.25),(-.24,0,.28),(-.3,0,.2),(-.25,0,.11),(-.16,0,.09)],.022,ONE,7)
@thing('Весы с двумя чашами. Ставятся на стол',(.7,.3,.55),solid=False)
def scales():
    rod((0,0,0),(0,0,.04),.13,oak,12)
    rod((0,0,.04),(0,0,.5),.02,brass,8)
    beam(-.3,0,.47,.3,0,.5,.03,brass)
    for s,z in ((-1,.17),(1,.2)):
        for a in range(3):
            rod((s*.3,0,z+.29),(s*.3+.11*cos(a*2.1),.11*sin(a*2.1),z),.005,ink,4)
        loft([ring(q,z+v,12,s*.3,0) for v,q in ((-.04,.05),(0,.13),(.005,.11))],brass)
        bead(s*.3,0,z,.07,'c4553f' if s<0 else 'e2a443',.6,8)

SHELF='Ювелирное дело и школа'
def gem(x,y,z,k,c):
    loft([[(x+k*q*cos(a*pi/4),y+k*q*sin(a*pi/4),z+k*v) for a in range(8)] for v,q in ((0,.05),(.62,1),(.85,.7))],c)
@thing('Витрина с украшениями и камнями, стекло открыто спереди: дерево, подкладка',(1.9,.7,1.25),'784568','2b3f63')
def jewel_case():
    box(0,0,.4,1.86,.62,.8,ONE,.03)
    for s in (-1,1):
        box(s*.46,.32,.42,.7,.03,.5,tint(ONE,1.25),.02)
        rod((s*.46,.33,.42),(s*.46,.36,.42),.05,brass,8)
        for t in (-1,1):
            box(s*.91,t*.3,1.02,.04,.04,.4,brass,0)
    box(0,.02,.86,1.8,.56,.1,TWO,.02)
    box(0,0,1.22,1.88,.66,.04,brass,.01)
    for k in range(6):
        x=-.72+k*.29
        gem(x,.12,.92,.075,('c4553f','7fb069','5b8fc0','e2a443','784568','e6f3f2')[k])
    for k in range(3):
        hoop(-.55+k*.55,-.12,1.04,.1,.1,gold,.02,12)
        gem(-.55+k*.55,-.12,1.12,.05,('5b8fc0','c4553f','7fb069')[k])
@thing('Инструменты ювелира: лупа, кольца, камни, тиски. Ставятся на стол',(1.2,.5,.4),solid=False)
def jeweller_kit():
    box(-.3,0,.02,.55,.4,.04,'2b3f63',.01)
    for k in range(5):
        gem(-.5+k*.1,.06*(k%2),.04,.04,('c4553f','7fb069','5b8fc0','e2a443','784568')[k])
    for k in range(3):
        rod((-.45+k*.13,-.12,.04),(-.45+k*.13,-.12,.06),.035,gold,9)
    rod((.15,0,0),(.15,0,.04),.1,ink,10)
    beam(.15,0,.03,.22,.05,.32,.025,brass)
    hoop(.3,.05,.32,.09,.09,brass,.02,14)
    rod((.3,.045,.32),(.3,.055,.32),.08,'cfe6ea',12)
    box(.5,-.02,.1,.16,.12,.2,ink,.02)
    rod((.5,.04,.14),(.5,.2,.14),.02,steel,6)
    gem(.5,-.02,.2,.06,'c4553f')
@thing('Кованый сейф с колесом, дверца к +Y',(.95,.8,1.25),'46505a')
def strongbox():
    box(0,0,.66,.9,.7,1.18,ONE,.04)
    for s in (-1,1):
        for t in (-1,1):
            box(s*.36,t*.27,.05,.12,.12,.1,ink,.02)
        box(0,.36,.66+s*.42,.8,.04,.07,tint(ONE,.7),0)
        for k in range(4):
            bead(-.33+k*.22,.385,.66+s*.42,.025,brass,1,6)
    hoop(0,.41,.66,.17,.17,brass,.03,16)
    for a in (0,pi/3,2*pi/3):
        beam(-.16*cos(a),.41,.66-.16*sin(a),.16*cos(a),.41,.66+.16*sin(a),.025,brass)
@thing('Школьная парта со скамьёй, ученик смотрит в +Y, цвет скамьи',(1.35,1.1,.95),'347775')
def school_desk():
    for s in (-1,1):
        box(s*.55,.2,.36,.07,.5,.72,oak,.02)
        box(s*.55,-.32,.2,.07,.26,.4,oak,.02)
    box(0,.2,.75,1.3,.55,.06,honey,.02,(.1,0,0))
    box(0,-.32,.42,1.3,.3,.06,ONE,.02)
    box(-.3,.18,.795,.24,.3,.015,cream,0,(.1,0,.1))
    box(.3,.18,.8,.28,.2,.03,'2b3f63',.005,(.1,0,-.1))
    rod((0,.36,.76),(0,.36,.84),.035,ink,8)
@thing('Грифельная доска с буквами и мелом, лицо к +Y',(2.1,.6,1.95),solid=True)
def blackboard():
    for s in (-1,1):
        beam(s*.9,-.2,.03,s*.9,.02,1.9,.08,oak)
        beam(s*.9,.25,.03,s*.9,.02,1.3,.07,oak)
    box(0,.04,1.25,2.0,.07,1.2,oak,.02)
    box(0,.085,1.25,1.84,.02,1.04,'2f4a40')
    for k,x in enumerate((-.6,0,.6)):
        for q in ((-.12,.95,0,1.45),(.12,.95,0,1.45),(-.07,1.15,.07,1.15)) if k==0 else ((-.1,.95,-.1,1.45),(-.1,1.45,.1,1.45),(-.1,.95,.12,.95)) if k==1 else ((-.1,.95,-.1,1.45),(.12,.95,.12,1.45),(-.1,1.2,.12,1.2)):
            beam(x+q[0],.1,q[1],x+q[2],.1,q[3],.03,'f0f0e4')
    box(0,.13,.67,1.9,.12,.04,honey,.01)
    for k in range(3):
        rod((-.3+k*.2,.14,.7),(-.2+k*.2,.14,.7),.018,('f0f0e4','e59aa8','ffda76')[k],6)

# ---------------------------------------------------------------- build
def guide(listing):
    """README.md of the library, for people and for the agents who look for a ready thing."""
    say=lambda c:'#'+''.join('%02x'%round(255*v**(1/2.2)) for v in c)
    shelves={}
    for name,q in listing.items():
        shelves.setdefault(q['shelf'],[]).append((name,q))
    rows=['# Библиотека предметов города','',
        'Файл создаёт `tools/blender/city_assets.py`, вручную его не меняй. Правила работы — навык [airpg-city-assets](../../../.agents/skills/airpg-city-assets/SKILL.md).','',
        '- Папка моделей: `assets/models/city/`, один предмет — один файл `<имя>.glb`. Данные для программ — [catalog.json](catalog.json).',
        '- Картинка со всеми предметами: [city-assets.png](../../../docs/art/city/city-assets.png). Сцена Blender: `docs/art/city/city-assets.blend`.',
        '- Предметов: %d, треугольников на всю библиотеку: %d.'%(len(listing),sum(q['triangles'] for q in listing.values())),
        '- Размеры даны в метрах: ширина X × глубина Y × высота. Начало координат — центр предмета на полу, лицо к +Y, если в описании не сказано иначе. В Godot +Y генератора становится +Z.',
        '- Цвета в таблице можно заменить при расстановке, указаны обычные.','']
    for shelf,items in shelves.items():
        rows+=['## '+shelf,'','| Имя | Описание | Размер | Цвета | Треугольники |','|---|---|---|---|---|']
        for name,q in items:
            rows.append('| [`%s`](%s.glb) | %s | %s | %s | %d |'%(name,name,q['note'],' × '.join('%g'%v for v in q['size']),', '.join('`%s`'%say(c) for c in q['tints']) or '—',q['triangles']))
        rows.append('')
    (kit.CATALOG.parent/'README.md').write_text('\n'.join(rows),encoding='utf8',newline='\n')

def main():
    out=kit.CATALOG.parent
    out.mkdir(parents=True,exist_ok=True)
    begin(1)
    scene=bpy.context.scene.collection
    listing,objects={},[]
    x=y=deep=0
    for i,(name,(build,note,size,tints,shelf,firm)) in enumerate(LIBRARY.items()):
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
        listing[name]={'shelf':shelf,'note':note,'solid':firm,'size':list(size),'tints':[[round(v,4) for v in tint(c,1)] for c in tints],
            'triangles':sum(len(f)-2 for _,v in layers for f in v[1])}
    for obj in objects:
        bpy.ops.object.select_all(action='DESELECT')
        obj.select_set(True)
        kit.save_glb(out/(obj.name+'.glb'),True)
    kit.CATALOG.write_text(json.dumps(listing,ensure_ascii=False,indent=1),encoding='utf8')
    guide(listing)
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
