"""Вальрош · эскиз 06. Python 3.10+, Shapely. Для --png нужен Playwright с Chrome."""
from pathlib import Path
from math import cos, sin, pi, hypot, radians
import csv, json, random, sys
from html import escape

OUT=Path(__file__).parent.resolve()
AREAS=['Венец','Кузнечный край','Лесные дворы','Под сводами','Нижняя гавань']
COLORS=['#d7b36b','#b67456','#839369','#aa8795','#649caa']
# Порядок внутри сектора от центра к стене, затем по часовой стрелке.
DATA="""Недостроенный собор|1 0|Церковь, храмовый суд с обрядом истины и госпиталь в боковом приделе
Святыня рощи|1 0|Древняя часовня, двор с деревьями
Ратуша|2 4|Дом совета старших домов, приём горожан, зал заседаний и комнаты служителей
Дом Водре|3 18|Семейный зал, жильё родни и прислуги
Дом соборных служителей|3 15|Жильё лекарей, служителей и писцов
Архив присяг|2 4|Хранилище грамот, столы переписчиков
Дом Морель|3 17|Жильё, хозяйственный двор, гостиная
Дом каноников|2 14|Трапезная и кельи
Малый банк|1 0|Касса и хранилище денег и вещей
Дом д’Орм|3 18|Жильё, зал прошений, контора
Дом стражи и казармы|2 6|Караул внутренней стены, приём жалоб, оружейная и общая спальня стражников
Дом Лаваль|3 16|Большая кухня, жилые покои
Ризница|1 0|Хранение облачений и реликвариев
Дом смотрителей святыни|2 9|Мастерская свечей, жильё
Обозный амбар|2 0|Приёмка грузов, сухие склады
Дом пробирщика|2 7|Лаборатория, жильё
Весовая соли|1 0|Весы и сухой склад
Дом смотрителей рынка|2 4|Квартира, хранение навесов и торговых столов
Литейная пряжек|2 6|Горн во дворе, жилые комнаты
Дом резчиков печатей|2 9|Верстаки, семейные покои
Мастерская замков|2 8|Слесарная, жильё
Двор подмастерьев|3 19|Общая кухня и наёмные комнаты
Караул Полевых ворот|2 5|Досмотр, стол записи грузов, сменная комната
Двор возчиков|2 11|Конторка, койки, двор повозок
Конюшня обозов|1 0|Стойла и сбруя
Дом конюхов|2 7|Кухня, кладовая, жильё
Дом семей возчиков|3 10|Две квартиры и общий двор
Кузница|2 8|Один мастер — кузнец, оружейник и кожевник. Оружие, доспехи, кожаное снаряжение и ремонт
Палата мер|2 3|Сверка гирь, образцы тканей
Дом переписчиков|2 6|Жильё, столы для копирования бумаг
Дом писцов|3 14|Переписка договоров, квартиры
Каменотёсный двор|2 8|Навесы, жильё мастеров
Дом кровельщиков|2 12|Запас сланца, две семьи
Гончарня|2 7|Сушильня, печь во дворе
Лавка медника|2 9|Посуда, ремонт котлов, жильё
Двор вдов чеканщиков|3 21|Небольшие квартиры и общая кухня
Соляной амбар|1 0|Сухие лари, выдача партий
Склад рудных проб|1 0|Ячейки образцов, стойка приёма
Дом рудокопов|3 20|Сменные койки, умывальня
Трактир «Второй молот»|2 7|Пивная и жилой чердак
Дом угольщика|2 6|Семейная кухня, кладовая, жильё
Очаг углежогов|2 12|Склад топлива, комнаты двух семей
Парк святой Одилии|0 0|Общественный сад с аллеей, скамьями и фонтаном 044. Вход со Среднего кольца
Фонтан в парке|0 0|Каменная чаша у южного входа в парк 043. Вода для украшения сада
Дом лекарских учеников|3 15|Классы и общая спальня
Гильдия авантюристов|2 12|Доска заданий, контракты на чудовищ, сбор отрядов, спальни членов гильдии
Дом следопытов|2 9|Карты троп, кладовая, жильё
Дом лесных рабочих|2 6|Дровник и жилые комнаты
Швейня плащей|2 9|Шитьё и жилые комнаты
Двор лесных семей|3 20|Квартиры и дровники
Смоляной склад|1 0|Закрытые бочки, двор приёмки
Плотничий навес|1 0|Пилы, верстаки, запас балок
Дом бондарей|2 11|Сборка бочек и две семьи
Жильё пильщиков|3 18|Комнаты по сменам
Дом лесничего|2 6|Учёт делянок, жильё
Караул Лесных ворот|2 5|Проверка путников, комната дозора
Магическая лавка|2 8|Один торговец — маг, торговец реликвиями, алхимик и аптекарь. Магические товары, реликвии, зелья и аптека
Стекольная лавка|2 7|Сборка окон, жильё
Книжная лавка «На полях»|2 6|Продажа книг, карт и рукописей, ремонт переплётов, жильё книготорговца
Двор звероловов|2 12|Склад снаряжения, жилой верх
Дом изгнанных колдунов|2 7|Жильё и рабочая комната
Дом золотошвей|3 16|Шитьё облачений, квартиры
Дом семей проводников|3 8|Кухня и жилые комнаты
Зал наёмных проводников|2 6|Приём заказов, карты и койки
Прачечная улицы|2 8|Котлы, сушильная, квартира
Склад лесных припасов|1 0|Поленницы и инструменты
Дом охотничьих семей|3 19|Кухня и три квартиры
Мастерская силков|2 6|Плетение сетей и жильё
Караульная сторожка|1 2|Пункт смены дозора, комната отдыха
Сторожка восточного спуска|2 5|Дежурная и квартира
Галерея паломников|2 5|Приём, трапезная, кухня
Центральный рынок под сводами|1 0|Торговые ряды, скупка и продажа товаров, торговая дружина на рынке
Палата уличных выборов|2 2|Счётная комната, собрания
Пекарня общего двора|2 9|Две печи и жильё
Арена «Медный круг»|0 0|Открытое ристалище для поединков, места зрителей и стол приёма ставок у входа
Лавка восковых свечей|2 7|Литьё свечей и квартира
Таверна «Под аркой»|3 10|Главная таверна. Еда, слухи, аренда комнат на верхних этажах, жильё хозяев
Дом старосты колодца|2 6|Инструменты и жильё
Хлебный амбар|1 0|Зерновые закрома, выдача по договорам
Хранилище провизии|1 0|Солонина и масло, платные ячейки
Дом у весов|3 20|Жильё рыночных носильщиков
Двор разносчиков|2 10|Хранение ручных тележек, две квартиры
Сырная лавка|2 7|Погреб и семейная кухня
Дом у моря|3 18|Квартиры и сушильная галерея
Дом могильщиков|2 8|Приём семей, инструменты
Погребальная часовня|1 0|Отпевание и спуск на ярусы кладбища
Дом каменных надписей|2 6|Резьба по плитам и жильё
Приют на паперти|3 22|Кухня, спальни, комнаты воспитателей
Дом швей|2 11|Починка одежды, две квартиры
Лавка скупщика краденого|2 6|Гильдия воров. В лавке подержанных вещей скупщик принимает краденое и знакомит с гильдией. В задней комнате проходят встречи
Общая баня|1 2|Парная, мойка, сторожка
Двор бедных семей|3 24|Комнаты и общая печь
Жильё лестничных носильщиков|3 19|Жилые клети и дровники
Дом канатчиков|2 10|Витьё верёвок и квартиры
Жильё портовых вдов|3 17|Общие кухни и жилые клети
Лавка пирожника|2 8|Очаг, прилавок, жильё
Двор у обрыва|3 20|Три квартиры и кладовая
Дом смотрителя спуска|2 5|Ключи от складов, жильё
Дом лоцманов|2 8|Лоции, жильё
Портовая контора|2 3|Регистрация груза, приём документов
Склад леса|1 0|Приёмка досок и балок
Склад смолы|1 0|Бочки, отдельный двор
Дом судовых плотников|2 12|Ремонт деталей и жильё
Канатный склад|1 0|Канаты, блоки, сети
Дом парусных мастеров|2 11|Раскрой парусины, жильё
Весы у канала|1 0|Проверка соли и руды
Соляной пакгауз|1 0|Запас соли для судов
Общежитие грузчиков|3 20|Койки и кухня
Дом портовых грузчиков|3 9|Жилые комнаты и общая кухня
Мастерская малых судов|1 0|Стапель под крышей и снасти
Дом конопатчиков|2 9|Смолёная пакля и жильё
Торговый зал улова|1 0|Рыбные ряды и разделка
Рыбная коптильня|1 0|Очаги и сушильные рамы
Дом рыбаков|3 21|Три семьи и сети
Харчевня «Слабый огонь»|2 7|Похлёбка, столы и жильё
Лавка крючков|2 6|Снасти, квартира
Двор лодочников|2 13|Ремонт вёсел и жилой верх
Дом смотрителей мостов|2 7|Лебёдки, мастерская, квартира
Пристанская богадельня|2 14|Спальни и трапезная
Сигнальная башня|3 4|Огонь гавани, запас масла, комната вахты
Стрельбище у Лесных ворот|0 0|Тренировки воинов и состязания по стрельбе. Три дорожки, линия стрелков, мишени у земляного вала
Кабак «Ржавый якорь»|2 8|Пивная для моряков, койки на верхнем этаже
Дом сетевязов|2 9|Плетение и починка сетей, две семьи
Солильня|1 0|Чаны рассола, бочки с сельдью
Дом ныряльщиков|2 6|Снасти для подъёма грузов, жильё
Ночлежка моряков|2 12|Койки для приезжих, общий очаг
Якорная кузница|2 5|Якоря, цепи и крючья, жильё мастера
Дом бочаров гавани|2 7|Бочки под рыбу и смолу, жильё
Жиротопня|1 0|Котлы, ворвань и ламповое масло
Дом перевозчиков|2 8|Лодочная переправа, две семьи
Лавка заморских вещей|2 5|Товар с кораблей, жильё торговца
Угольный сарай|1 0|Уголь для маяка и кузницы
Дом рыбных торговок|2 9|Корзины, прилавки, две семьи
Сетной сарай|1 0|Сети, поплавки и верёвки артелей
Портомойня|2 6|Корыта, сушильня, жильё прачек
Дом корзинщиков|2 7|Лоза, корзины и верши, жильё
Дом ловцов угрей|2 6|Верши, коптильный очаг, жильё
Дом китобоев|2 8|Гарпуны, кость и жильё артели
Ледник|1 0|Лёд с гор под соломой, хранение улова
Дом канатных прядильщиц|2 7|Прядение пеньки, жильё
Лавка моряка|2 5|Одежда, ножи и припасы в дорогу
Дом юнг|2 10|Общая спальня и учебная комната
Лодочный сарай|1 0|Лодки на зиму, вёсла и доски"""

rng=random.Random(28)
rows=DATA.splitlines()
assert len(rows)==143
buildings=[]; shapes=[]; roads=[]; streets=[]; overlays=[]
def xy(r,a):
    t=radians(a)
    return (750+1.14*r*cos(t),565+r*sin(t))
def arc(r,a,b):
    return [xy(r,a+(b-a)*i/90) for i in range(91)]
def pts(path):
    return ' '.join(f'{x:.2f},{y:.2f}' for x,y in path)
def add(s): shapes.append(s)
def line(p,c,w,extra=''):
    add(f'<polyline points="{pts(p)}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linejoin="round" {extra}/>')
def label(x,y,t,size=17,col='#dfcbaa',extra=''):
    add(f'<text x="{x}" y="{y}" font-size="{size}" fill="{col}" {extra}>{escape(t)}</text>')
def ring(x,y,r,c,stroke='none',width=1):
    add(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}" stroke="{stroke}" stroke-width="{width}"/>')
def street(name,p,w=23):
    roads.append((p,w))
    if name not in streets:streets.append(name)
    line(p,'#211f1b',w+5)
    line(p,'#8c7c62',w)
    line(p,'#645744',w-3)
    line(p,'#aa987b',1,'stroke-dasharray="3 8"')
walls=[]
def wall(p,w):
    walls.append((p,w))
    line(p,'#181917',w+7);line(p,'#bfa87e',w);line(p,'#63594c',w-3)
    line(p,'#bfa87e',w-3,'stroke-dasharray="2 9"')
def textpath(p,text,sz=15):
    n='s'+str(len(shapes))
    add(f'<path id="{n}" fill="none" d="M{pts(p)}"/><text font-size="{sz}" fill="#fff0ca" stroke="#473c30" stroke-width="3" paint-order="stroke" letter-spacing="1"><textPath href="#{n}" startOffset="50%">{text}</textPath></text>')
add("""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1500 1490" id="plan" font-family="Georgia,serif" text-anchor="middle">
<defs>
<pattern id="sea" width="68" height="32" patternUnits="userSpaceOnUse"><path d="M0 8h25m12 16h18" stroke="#709295" opacity=".23"/></pattern>
<pattern id="stone" width="16" height="16" patternUnits="userSpaceOnUse"><path d="M0 16L16 0" stroke="#eed59c" stroke-width=".7" opacity=".09"/></pattern>
</defs>
<rect width="1500" height="1490" fill="#222825"/>""")
for _ in range(1050):
    x=rng.randrange(0,1500);y=rng.randrange(0,1140)
    if hypot((x-750)/1.14,y-565)>540:
        if x>920 or y>600:
            ring(x,y,rng.randrange(4,14),rng.choice(['#393b30','#414536','#2e372c','#4c432e']),'#242821')
        else:line([(x,y),(x+15,y-7)],'#434235',1)
for j in range(5):
    p=arc(536+j*7,0,180)
    line(p,'#84705b',1.6)
for j in range(3):
    a=180+j*120
    add(f'<polygon points="{pts(arc(524,a,a+120)+arc(202,a+120,a))}" fill="{COLORS[j+1]}" opacity=".19"/>')
add('<ellipse cx="750" cy="565" rx="226" ry="198" fill="#514734"/>')
add('<ellipse cx="750" cy="565" rx="602" ry="529" fill="url(#stone)"/>')
for k in range(520):
    r=rng.randint(205,514);a=rng.uniform(0,360)
    line(arc(r,a,a+2)[::9],'#716650',.7)
add('<rect y="1132" width="1500" height="358" fill="#172f36"/><rect y="1132" width="1500" height="358" fill="url(#sea)"/>')
add('<path d="M110 1133H1390V1397H1010V1161H950V1397H550V1161H490V1397H110Z" fill="#374547" stroke="#b4a380" stroke-width="4"/>')
for x in [170,370,555,945,1130,1330]:
    line([(x,1399),(x,1450)],'#b79870',24);line([(x,1399),(x,1450)],'#5d4b35',21,'stroke-dasharray="4 2"')
for x in [520,980]:
    for y in [1226,1334]:line([(x-23,y),(x+23,y)],'#1e3840',18)
for a,b in [(182,358),(2,55),(125,178)]:
    wall(arc(530,a,b),16)
    for t in range(a+5,b-2,15):
        x,y=xy(530,t);ring(x,y,12,'#776752','#c7ab79',3);ring(x,y,5,'#332f29')
for a in [0,180]:wall(arc(198,a+5,a+175),12)
for r,name in [(152,'Кольцо святыни'),(300,'Среднее кольцо'),(421,'Внешнее кольцо')]:
    street(name,arc(r,0,360),25)
spokes=['Полевой тракт','Улица кузнецов','Улица следопытов','Лесной тракт','Спуск соли','Спуск сетей']
for j,name in enumerate(spokes):
    a=180+j*60
    start=152 if j in (0,3) else 210
    end=620 if j in (0,3) else 530
    p=[xy(start,a),xy(end,a)]
    street(name,p,24)
    textpath([xy(r,a) for r in ([310,520] if cos(radians(a))>0 else [520,310])],name,14)
for a in [0,180]:
    for r in [198,530]:
        x,y=xy(r,a)
        for s in [-1,1]:
            add(f'<rect x="{x-13}" y="{y+s*24-10}" width="26" height="20" rx="2" fill="#967854" stroke="#ead1a3" stroke-width="3"/>')
stairs=[]
stair_roads=[]
quay_roads=[]
for j,a in enumerate([480,420]):
    x,y=xy(530,a)
    name=spokes[5-j]
    dock=459 if not j else 1041
    side=1 if j==0 else -1
    stairs.append(dict(x=x,y=y,dock=dock,side=side))
    # Over the meadow to the edge, then two narrow flights along the rock with a turn between them.
    street(name,[(x,y),(x,1119)],14)
    stair_roads.append(len(roads))
    street(name,[(x,1130),(x+side*74,1130),(x+side*74,1143.6),(x+side*2,1143.6)],13)
    end=x+side*152
    quay_roads.append(len(roads))
    street('Верхний причал',[(x+side*2,1143.6),(x+side*2,1157),(end,1157)],9)
    for i in range(9,67,4):
        u=x+side*i
        for top in [1124,1137.6]:line([(u,top),(u,top+12)],'#d5c19b',1.6)
    street('Верхний причал',[(dock,1157),(dock,1250)],18)
    add(f'<rect x="{x-7}" y="1123" width="14" height="14" fill="#958464" stroke="#e1ceaa" stroke-width="2"/>')
# Quays follow the old shore, only the bridges and the docks hold them in place.
QUAYS=[[(112,1250),(175,1255),(250,1247),(330,1254),(410,1247),(459,1250),(556,1250),(620,1255),(700,1246),(788,1250),(860,1255),(944,1250),(1041,1250),(1110,1245),(1190,1254),(1270,1246),(1388,1250)],
    [(112,1370),(190,1376),(280,1371),(360,1377),(484,1368),(556,1368),(640,1376),(730,1371),(830,1377),(944,1368),(1016,1368),(1100,1377),(1200,1371),(1300,1369),(1388,1368)]]
for y,name,path in [(1250,'Набережная весов',QUAYS[0]),(1368,'Рыбная набережная',QUAYS[1])]:
    street(name,path,20)
    for x in [520,980]:
        line([(x-36,y),(x+36,y)],'#cfa86f',27)
        line([(x-35,y),(x+35,y)],'#6a5843',24,'stroke-dasharray="5 2"')
for x in [135,1365]:street('Причальный проезд',[(x,1250),(x,1368)],18)
for r,a,b,t in [(152,215,325,'КОЛЬЦО СВЯТЫНИ'),(300,226,314,'СРЕДНЕЕ КОЛЬЦО'),(421,185,235,'КУЗНЕЧНЫЙ КРАЙ'),(421,305,354,'ЛЕСНЫЕ ДВОРЫ'),(421,113,67,'ПОД СВОДАМИ'),(421,168,132,'ВНЕШНЕЕ КОЛЬЦО')]:
    textpath(arc(r+(-5 if a<b else 5),a,b),t,16)
for x,y,t in [(91,505,'Полевые'),(1399,505,'Лесные')]:
    label(x,y,t,18);label(x,y+23,'ворота',17)
for x,y,t in [(172,62,'ПОЛЯ И ВЕТРЯКИ'),(1306,64,'ЧЁРНЫЙ ЛЕС'),(1280,995,'К РУДНИКАМ'),(208,997,'К ПРИЧАЛАМ')]:
    label(x,y,t,17,'#d7c7a5','letter-spacing="2" stroke="#252923" stroke-width="5" paint-order="stroke"')
label(750,1442,'М О Р С К О Й   З А Л И В',21,'#b1c8c6')
label(750,1471,'НИЖНЯЯ ГАВАНЬ    /    ОГНИ ВДАЛИ',14,'#8bafaf')
for x,name in [(520,'Сетей'),(980,'Соли')]:
    label(x,1309,'Канал '+name,13,'#c6d3d1')
label(750,1256,'НАБЕРЕЖНАЯ ВЕСОВ',15)
label(750,1374,'РЫБНАЯ НАБЕРЕЖНАЯ',15)
label(750,640,'ВЕНЕЦ',15)
lift=(750,1106)
street('Подъёмный двор',[(750,986),(750,1065),(750,1082),(750,1095)],18)
quay_roads.append(len(roads))
street('Грузовой проезд',[(750,1101),(750,1126),(788,1148),(788,1250)],14)
add('<g id="lift"><title>Грузовой подъёмник · 21 м · F в Godot</title><rect x="737" y="1094" width="26" height="24" fill="#372616" stroke="#ffc675" stroke-width="3"/><path d="M741 1098l18 16m0-16l-18 16" stroke="#ffc675" stroke-width="2"/></g>')
label(870,1105,'Грузовой подъёмник',16,'#ffe2ac','stroke="#24231d" stroke-width="4" paint-order="stroke"')
label(1218,1083,'Спуск соли',17)
label(292,1083,'Спуск сетей',17)
wells=[xy(395,a) for a in [30,90,150,210,270,330]]+[(750,497),(750,1148)]
# The training field is reached from outside the eastern gate.
street('Дорога к стрельбищу',[(1449,565),(1449,445),(1421,420)],14)
sites={43,44,75,121}
garden=arc(276,306,339)+arc(218,339,306)
def disc(x,y,r):
    return [(x+r*cos(i*pi/24),y+r*sin(i*pi/24)) for i in range(48)]
def place_site(i,x,y):
    if i==43:return garden,xy(276,314)
    if i==44:return disc(x,y,15),xy(266,330)
    if i==75:return disc(x,y,34),(x,y-34)
    return [(1374,212),(1468,212),(1468,420),(1374,420)],(1421,420)
def site_art(i,x,y,points,entry):
    add(f'<g class="house outdoor" id="b{i}" data-id="{i}"><title>{rows[i-1].split("|")[0]}</title>')
    if i==43:
        add(f'<polygon class="roof" points="{pts(points)}" fill="#495a32" stroke="#aba16a" stroke-width="3"/>')
        line(arc(248,308,337),'#d6b889',6)
        for a in [314,330]:line([xy(248,a),xy(286,a)],'#d6b889',6)
        for r in [229,266]:
            for a in range(308,339,4):
                if r>260 and a in [312,316,328,332]:continue
                u,v=xy(r,a)
                ring(u,v,9,'#2e391d')
                ring(u-2,v-2,7,['#b58437','#788240','#8c5824'][a%3])
        for a in (319,324,335):line(arc(236,a-1,a+1),'#ebcb88',3)
    elif i==44:
        ring(x,y,15,'#408393','#f1e1b9',3)
        ring(x,y,11,'#246072','#c1dad6',2)
    elif i==75:
        ring(x,y,34,'#743f32','#d39861',3)
        ring(x,y,22,'#b9653f','#ffe0a1',2)
        for j in range(14):
            t=j*pi/7
            line([(x+r*cos(t),y+r*sin(t)) for r in [24,32]],'#d6a971',3)
        line([(x,y-34),(x,y-21)],'#efdcad',10)
    else:
        add(f'<polygon class="roof" points="{pts(points)}" fill="#46452e" stroke="#d7b97e" stroke-width="3"/>')
        line([(1380,231),(1462,231)],'#95734b',16)
        for z in [1394,1421,1448]:
            line([(z,250),(z,375)],'#bdb080',2,'stroke-dasharray="6 5"')
            for r,c in [(10,'#f0d39e'),(7,'#923e30'),(4,'#f0d39e')]:ring(z,249,r,c)
        line([(1379,375),(1463,375)],'#ead4a4',4)
        label(x,190,'Стрельбище',17)
    if i in (44,75):add(f'<circle class="roof" cx="{x}" cy="{y}" r="{15 if i==44 else 34}" fill="transparent"/>')
    label(x,y+5,f'{i:03}',14,'#fff7d8','font-family="Arial" font-weight="bold" stroke="#1b201d" stroke-width="3" paint-order="stroke"')
    add('</g>')
label(65,950,'С',20)
add('<path d="M65 961l-13 45 13-11 13 11Z" fill="#d1b581"/>')
# Контуры зданий, цвет кровли по району, светлая метка со стороны входа.
def house(x,y,w,h,deg,street_name,num,door=1):
    ident=len(buildings)+1
    if ident==9: w,h=33,27
    area=2 if ident==121 else 4 if ident>121 else 0 if ident<=14 else 1+(ident-15)//28
    name,stats,rooms=rows[ident-1].split('|')
    floors,people=map(int,stats.split())
    a=radians(deg)
    def loc(u,v):return (round(x+u*cos(a)-v*sin(a),2),round(y+u*sin(a)+v*cos(a),2))
    corners=[loc(u*w/2,v*h/2) for u,v in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    front=loc(0,door*h/2)
    color=COLORS[area];addr=f'{street_name}, {num}'
    if ident in sites:
        corners,front=place_site(ident,x,y)
        site_art(ident,x,y,corners,front)
    buildings.append(dict(id=ident,name=name,area=AREAS[area],address=addr,floors=floors,people=people,rooms=rooms,x=round(x),y=round(y),polygon=corners,entry=front,kind="Открытое место" if ident in sites else "Здание"))
    if ident in sites:return
    add(f'<g class="house" id="b{ident}" data-id="{ident}" transform="translate({x:.2f} {y:.2f})"><title>{ident:03} · {name} · {addr}</title><g transform="rotate({deg:.3f})">')
    add(f'<rect x="{-w/2+2}" y="{-h/2+4}" width="{w}" height="{h}" fill="#201c19" stroke="#151716" stroke-width="4"/>')
    add(f'<rect class="roof" x="{-w/2}" y="{-h/2}" width="{w}" height="{h}" fill="{color}" stroke="#1c1e1c" stroke-width="2"/>')
    add(f'<path d="M{-w/2} {-h/2}L{-w*.26} 0H{w*.26}L{w/2} {-h/2}Z" fill="#ffefd2" opacity=".24"/><path d="M{-w/2} {h/2}L{-w*.26} 0H{w*.26}L{w/2} {h/2}Z" fill="#201e18" opacity=".22"/>')
    add(f'<path d="M-7 {door*h/2}h14" stroke="#fff1bd" stroke-width="5"/></g>')
    add(f'<text y="6" font-size="17" font-family="Arial" font-weight="bold" fill="#fff9e6" stroke="#29221e" stroke-width="4" paint-order="stroke">{ident:03}</text></g>')
house(719,565,104,55,0,'Соборная площадь',1)
house(814,565,51,41,0,'Соборная площадь',2)
for i in range(12):
    a=195+i*30
    house(*xy(107,a),45,34,a-90,'Кольцо святыни',i+1)
for sector in range(6):
    for r,count,street_name,door in [(248,3,'Среднее кольцо',1),(355,5,'Среднее кольцо',-1),(476,6,'Внешнее кольцо',-1)]:
        for k in range(count):
            a=180+60*sector+60*(k+.5)/count+rng.uniform(-.56,.56)
            if k in [0,count-1]:a+=(1 if k==0 else -1)*1.45
            ident=len(buildings)+1
            x,y=xy(r+rng.uniform(-3,3),a)
            num=2*(sector*count+k)+ (1 if door==1 else 2)
            if r==476:num//=2
            if ident in (15,43,46,72,86):w,h=64,46
            else:w,h=rng.randint(43,55),rng.randint(32,43)
            house(x,y,w,h,a-90+rng.uniform(-4,4),street_name,num,door)
# The lower harbour. Houses crowd along crooked quays, wynds run between them and up to the cliff.
from shapely.geometry import Polygon,LineString,Point,box
LANES=[('Подскальный ряд',[(135,1250),(141,1196),(152,1174),(220,1170),(318,1174),(400,1169),(459,1172)],11),
    ('Подскальный ряд',[(600,1157),(608,1166),(660,1175),(740,1170),(788,1173),(860,1170),(892,1166),(900,1157)],11),
    ('Подскальный ряд',[(1041,1172),(1110,1169),(1205,1174),(1290,1170),(1348,1175),(1361,1198),(1365,1250)],11),
    ('Сетной проулок',[(316,1172),(322,1215),(314,1251)],10),
    ('Сетной проулок',[(319,1253),(313,1290),(323,1330),(317,1373)],10),
    ('Бочарный проулок',[(692,1247),(686,1290),(696,1330),(690,1373)],10),
    ('Соляной проулок',[(1206,1174),(1200,1210),(1207,1252)],10),
    ('Проулок вдов',[(1138,1248),(1144,1290),(1135,1330),(1141,1374)],10)]
for name,path,wide in LANES:
    line(path,'#211f1b',wide+3);line(path,'#8c7c62',wide);line(path,'#645744',wide-2)
WIDE={100:63,107:63,108:63,111:63,118:63,119:63}
SMALL={122:(50,37),123:(44,34),124:(40,32),125:(42,33),126:(50,36),127:(38,33),128:(42,34),129:(40,32),130:(44,34),131:(42,33),132:(40,32),
    133:(46,34),134:(44,33),135:(44,34),136:(40,33),137:(40,32),138:(46,36),139:(40,33),140:(44,34),141:(42,33),142:(46,36),143:(50,38)}
# West to east: from, to, quay, side of it (-1 behind, 1 before), houses.
ROWS=[(152,308,0,-1,[100,99]),(328,446,0,-1,[122,101]),(572,778,0,-1,[102,103,104]),(797,946,0,-1,[105,106]),
    (1054,1194,0,-1,[107,108]),(1213,1346,0,-1,[109,126]),
    (147,308,0,1,[110,133,123]),(328,486,0,1,[111,128,132]),(554,680,0,1,[115,135]),(700,946,0,1,[114,130,118,124]),
    (1014,1131,0,1,[119,141]),(1150,1262,0,1,[138,142]),
    (147,308,1,-1,[112,125,136]),(328,486,1,-1,[113,127,134]),(554,682,1,-1,[117,116]),(845,946,1,-1,[137,129]),
    (1014,1130,1,-1,[143,140]),(1148,1262,1,-1,[139,131])]
dice=random.Random(77)
degs=[rng.uniform(-2,2) for _ in range(22)]
def footprint(x,y,w,h,deg):
    a=radians(deg)
    return Polygon([(x+u*w/2*cos(a)-v*h/2*sin(a),y+u*w/2*sin(a)+v*h/2*cos(a)) for u,v in [(-1,-1),(1,-1),(1,1),(-1,1)]])
port={120:(1292,1317,53,41,degs[21])}
ways=[LineString(p).buffer(w/2) for p,w in roads if max(y for x,y in p)>1132]+[LineString(p).buffer(w/2) for n,p,w in LANES]
ways+=[box(x-32,1161,x+32,1397) for x in (520,980)]
built=[footprint(*port[120])]
def level(q,x):
    p=QUAYS[q]
    return next(a[1]+(b[1]-a[1])*(x-a[0])/(b[0]-a[0]) for a,b in zip(p,p[1:]) if a[0]<=x<=b[0])
for start,end,q,side,ids in ROWS:
    sizes=[SMALL.get(i) or (WIDE.get(i,53),41) for i in ids]
    spare=end-start-sum(w for w,h in sizes)
    for attempt in range(60000):
        cuts=sorted(dice.uniform(0,spare) for _ in ids)
        made=[];x=start;last=0
        ease=min(1,attempt/20000)
        for (w,h),c in zip(sizes,cuts):
            x+=c-last;last=c
            deg=dice.uniform(-6.5,6.5)*(1-.6*ease)
            m=x+w/2
            y=level(q,m)+side*(10+dice.uniform(3.2,6 if side>0 else 12-6*ease)+h/2)
            made.append((m,y,w,h,deg+(180 if side>0 else 0)));x+=w
        shapes_=[footprint(*k) for k in made]
        if all(k.distance(o)>=2.6 for i,k in enumerate(shapes_) for o in built+shapes_[:i]) and all(k.distance(o)>=2.2 for k in shapes_ for o in ways):break
    else:raise SystemExit(f'no room for {ids}')
    built+=shapes_
    port.update({i:(round(x,1),round(y,1),w,h,round(deg,2)) for i,(x,y,w,h,deg) in zip(ids,made)})
numbers={}
address={}
for q in (0,1):
    for i,(start,end,*k) in sorted(((i,(p[0],0)) for i,p in port.items()),key=lambda k:k[1]):
        if (1 if any(i in r[4] and r[2]==1 for r in ROWS) or i==120 else 0)!=q:continue
        numbers[q]=numbers.get(q,0)+1
        address[i]=(['Набережная весов','Рыбная набережная'][q],numbers[q])
for i in range(99,121):house(*port[i],*address[i])
house(1421,316,94,208,0,'Дорога к стрельбищу',1)
for i in range(122,144):house(*port[i],*address[i])
# The lanes come last, so the numbers of all other roads stay.
for name,path,wide in LANES:
    quay_roads.append(len(roads));roads.append((path,wide))
assert len(buildings)==143 and len({b['address'] for b in buildings})==143
lamps=[xy(r,a) for r,angles in [(173,[7,95,173,270]),(283,[6,56,84,98,125,177,231,310,333]),(401,[4,56,104,125,175,243,307])] for a in angles]
# Lamps of the harbour stand at the free place nearest to these.
ways=[LineString(p).buffer(w/2) for p,w in roads if max(y for x,y in p)>1132]+[box(x-30,1161,x+30,1397) for x in (520,980)]
for y in (1238,1362):
    for x in (174,318,480,564,692,840,936,1024,1140,1206,1330):
        spots=[(x+a,y+b) for a in range(-44,45,3) for b in range(-16,27,3)]
        spots=[p for p in spots if all(k.distance(Point(p))>7 for k in built) and all(hypot(p[0]-b['entry'][0],(p[1]-b['entry'][1])*.7)>11 for b in buildings) and all(k.distance(Point(p))>1.2 for k in ways) and all(hypot(p[0]-q[0],p[1]-q[1])>40 for q in lamps[-8:])]
        if spots:lamps.append(min(spots,key=lambda p:hypot(p[0]-x,p[1]-y)))
lamps.extend([(527,1134),(973,1134),(1430,468),(120,546),(1381,546)])
add('<g id="water" pointer-events="none">')
for i,(x,y) in enumerate(wells,1):
    ring(x,y,10,'#173c4a','#90d9e8',3);ring(x,y,4,'#90d9e8')
add('</g><g id="lights" pointer-events="none">')
for x,y in lamps:
    ring(x,y,11,'#ecad443b')
    ring(x,y,5,'#ffce6e','#502d14',1.8)
add('</g>')
route=[xy(530,180)]+arc(300,180,0)+[xy(530,0)]
distance=round(.33*sum(hypot(b[0]-a[0],b[1]-a[1]) for a,b in zip(route,route[1:])))
add(f'<polyline id="route" points="{pts(route)}" fill="none" stroke="#ffe39e" stroke-width="7" stroke-dasharray="13 7" visibility="hidden" pointer-events="none"/>')
add('</svg>')
svg=''.join(shapes)
population=sum(b['people'] for b in buildings)
print(population,distance)
# Grow each footprint conservatively to reserve a private lot. Leave public
# passages, lamps, water, retaining walls and adjacent properties free.
from shapely.geometry import Polygon,LineString,Point,box
from shapely.ops import unary_union
exclusions=unary_union([LineString(p).buffer(w/2) for p,w in roads+walls]+
    [Point(p).buffer(10) for p in wells]+[Point(p).buffer(5) for p in lamps]+
    [Polygon(b['polygon']) for b in buildings if not b['floors']]+
    [box(x-30,1161,x+30,1397) for x in (520,980)])
lots=[]
for b in buildings:
    if not b['floors']:continue
    base=Polygon(b['polygon'])
    other=min(base.distance(Polygon(c['polygon'])) for c in buildings if c!=b)
    offset=min(8,other*.32,base.distance(exclusions)*.64)
    plot=base.buffer(offset,join_style=2)
    assert not plot.intersects(exclusions),b['id']
    assert not any(plot.intersects(l) for l in lots)
    lots.append(plot)
    b['lot']=list(plot.exterior.coords)[:-1]
    b['sqm']=round(plot.area*.33**2)
layer='<g id="lots" visibility="hidden" pointer-events="none">'+''.join(
    f'<polygon points="{pts(list(l.exterior.coords))}" fill="#e0bf7430" stroke="#ffdd96" stroke-width="2" stroke-dasharray="5 3"/>' for l in lots)+'</g>'
svg=svg.replace('</svg>',layer+'</svg>')
if '--check' in sys.argv:
    from shapely.geometry import Polygon,LineString,Point
    from shapely.ops import unary_union
    polys=[Polygon(b['polygon']) for b in buildings]
    blocks=unary_union(polys)
    assert 1==len(getattr(unary_union([LineString(path).buffer(width/2) for path,width in roads]),'geoms',[1]))
    for point in wells:assert blocks.distance(Point(point))>10,point
    for point in lamps:assert blocks.distance(Point(point))>5,point
    assert polys[42].contains(polys[43])
    print(len(lamps),'lights',len(wells),'wells')
    for j,poly in enumerate(polys):
        for k,other in enumerate(polys[:j]):
            if (j,k)==(43,42):continue
            assert not poly.intersects(other),('overlap',j+1,k+1)
        for k,(path,width) in enumerate(roads):
            if j==120 and k==23:continue
            assert poly.distance(LineString(path))>=width/2,('road',j+1,k)
layout=dict(scale=.33,buildings=buildings,roads=roads,walls=walls,route=route,
    lift=lift,stairs=stairs,stair_roads=stair_roads,quay_roads=quay_roads,lights=lamps,wells=wells)
(OUT.parents[2]/'data'/'valroche.json').write_text(json.dumps(layout,ensure_ascii=False,separators=(',',':')),encoding='utf8')
def output(ext):return OUT/('valroche.'+ext)
output('svg').write_text(svg,encoding='utf8')
with output('csv').open('w',encoding='utf-8-sig',newline='') as f:
    writer=csv.writer(f,delimiter=';')
    writer.writerow(['№','Здание','Район','Адрес','Этажи','Жители','Внутри','X схемы','Y схемы','Контур на схеме','Вход на схеме','Тип','Граница участка','Участок м²'])
    for b in buildings:writer.writerow((b | {'lot':b.get('lot',''),'sqm':b.get('sqm','')}).values())

page="""<!doctype html><html lang="ru"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Вальрош · План и адресная книга</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#151918;color:#eee2c8;font:15px/1.44 system-ui}header,main{max-width:1610px;margin:auto;padding:20px 3%}header{display:flex;align-items:center;gap:20px;justify-content:space-between;border-bottom:1px solid #534d3e}h1,h2,p{margin:0}h1,h2{font:normal 36px Georgia}h2{font-size:24px}small,.muted{color:#b7b6a9;font-size:13px}header small{letter-spacing:2px;color:#d6b77d}strong{color:#f2cc8e}main{display:grid;grid-template-columns:minmax(0,1fr) minmax(310px,28%);gap:22px}#surface{background:#222825;border:1px solid #78664a;overflow:hidden}#plan{width:100%;height:auto;display:block;touch-action:none;cursor:grab;user-select:none}#plan:active{cursor:grabbing}.house{cursor:pointer}.house:hover .roof,.house.active .roof{stroke:#fff3a6;stroke-width:6;fill:#c08a37}.house.fade{opacity:.19}aside{display:flex;flex-direction:column;gap:13px}button,input,select{background:#232927;border:1px solid #655e4c;color:inherit;border-radius:5px;padding:9px 12px;font:inherit;min-height:41px;min-width:0}button{cursor:pointer}button:hover,button[aria-pressed=true]{background:#4c402e;border-color:#d2b277}input,select{width:100%}.row{display:flex;gap:7px;flex-wrap:wrap;margin:0 0 12px}#list{overflow:auto;max-height:48vh;border-top:1px solid #514a39}#list button{display:flex;gap:10px;align-items:baseline;text-align:left;width:100%;border:0;border-bottom:1px solid #3e4138;border-radius:0}#list b{font:15px monospace;color:#e7c387}#list small{display:block}#info{padding:17px;border:1px solid #62533a;background:#272923;min-height:151px}#info h2{margin:7px 0}#legend{display:flex;gap:10px 18px;flex-wrap:wrap;margin:12px 0}#legend i{display:inline-block;width:12px;height:12px;margin-right:6px}#legend span{font-size:14px}a{color:#e7c387}#note{font-size:13px;color:#c6b697;margin-top:10px}@media(max-width:820px){main{grid-template-columns:1fr}header{display:block}h1{font-size:28px}header,main{padding:14px}#list{max-height:360px}#legend{gap:6px 12px}}
.outdoor.active .roof,.outdoor:hover .roof{stroke:#ffe995;stroke-width:5;fill-opacity:.24}#lightSwitch[aria-pressed=true]{color:#ffd38a}#waterSwitch[aria-pressed=true]{color:#a8e5f1}
</style>
<header><div><small>AIRPG   /   ЭСКИЗ 06</small><h1>Вальрош над заливом</h1></div><p>5 районов　·　139 зданий　·　__PEOPLE__ жителей<br><small>Рабочая планировка. Названия и числа предложены для обсуждения.</small></p></header>
<main><section>
<div class="row"><button id="plus" aria-label="Увеличить">＋</button><button id="minus" aria-label="Уменьшить">−</button><button id="reset">Весь город</button><button id="walk" aria-pressed="false">Путь через рынок</button><button id="docks">Порт</button></div>
<div class="row"><button id="lotSwitch" aria-pressed="false">Участки</button><button id="public">Новые места</button><button id="waterSwitch" aria-pressed="true">◉ Колодцы · __WATER__</button><button id="lightSwitch" aria-pressed="true">✦ Фонари · __LIGHTS__</button></div>
<div id="surface">__SVG__</div>
<div id="legend"></div><p class="muted">Светлая черта на доме обозначает вход. Голубое кольцо — общий колодец, янтарный огонь — фонарь. Север сверху. Масштаб ориентировочный.</p>
<p id="note">Выбери дом на карте или в списке. Масштаб меняется колёсиком и кнопками, карту можно перетаскивать.</p>
</section><aside>
<div id="info" aria-live="polite"></div>
<input id="query" type="search" placeholder="Номер, улица, ремесло, помещение" aria-label="Поиск по домам">
<select id="area" aria-label="Район или услуги"><option value="">Все районы</option><option value="services">7 главных мест для игрока</option><option value="public">Новые места</option></select>
<div class="muted" id="count" aria-live="polite"></div>
<div id="list"></div>
<div class="row"><a href="valroche.csv" download>Ведомость CSV</a> · <a href="valroche.svg">План SVG</a></div>
</aside></main>
<script>
const data=__DATA__,names=__NAMES__,colors=__COLORS__
const $=id=>document.getElementById(id),svg=$('plan'),pad=i=>('00'+i).slice(-3)
let width=1500,cx=750,cy=745,chosen=0,drag=null
function view(x,y,w){
width=Math.min(1500,Math.max(220,w))
cx=Math.min(1500-width/2,Math.max(width/2,x))
cy=Math.min(1490-width*149/300,Math.max(width*149/300,y))
svg.setAttribute('viewBox',[cx-width/2,cy-width*149/300,width,width*149/150].join(' '))
}
function select(i,center){
if(chosen)$('b'+chosen).classList.remove('active')
chosen=i
const b=data[i-1]
$('b'+i).classList.add('active')
$('info').innerHTML='<strong>№ '+pad(i)+' · '+b.area+'</strong><h2>'+b.name+'</h2><p>'+b.address+'</p><p class="muted">'+(b.floors?'Этажей '+b.floors+' · Жителей '+b.people+' · Участок ≈ '+b.sqm+' м²':b.kind)+'</p><p>'+b.rooms+'</p>'
if(center)view(b.x,b.y,Math.min(width,650))
}
function norm(x){return x.toLowerCase().trim().replaceAll('ё','е')}
function filter(){
let text=norm($('query').value),area=$('area').value,n=0,p=0,houses=0
$('list').replaceChildren()
for(const b of data){
const match=(area==='public'?[3,11,43,44,59,75,90,121].includes(b.id):area==='services'?[1,9,28,46,57,72,77].includes(b.id):!area||area===b.area)&&(!text||(/^[0-9]+$/.test(text)?b.id===+text:norm([b.name,b.address,b.rooms,b.area].join(' ')).includes(text)))
$('b'+b.id).classList.toggle('fade',!match)
if(!match)continue
n++;p+=b.people;if(b.floors)houses++
const btn=document.createElement('button')
btn.innerHTML='<b>'+pad(b.id)+'</b><span>'+b.name+'<small>'+b.address+'</small></span>'
btn.onclick=()=>select(b.id,true)
$('list').append(btn)
}
$('count').textContent='Зданий '+houses+' · Открытых мест '+(n-houses)+' · Жителей '+p
}
names.forEach((name,i)=>{
$('area').add(new Option(name,name))
$('legend').insertAdjacentHTML('beforeend','<span><i style="background:'+colors[i]+'"></i>'+name+'</span>')
})
$('query').oninput=$('area').onchange=filter
function toggleLayer(id,visible){
$(id).setAttribute('visibility',visible?'visible':'hidden')
$(id==='lots'?'lotSwitch':id==='water'?'waterSwitch':'lightSwitch').setAttribute('aria-pressed',String(visible))
}
for(const [id,btn] of [['lots','lotSwitch'],['water','waterSwitch'],['lights','lightSwitch']]){
$(btn).onclick=()=>toggleLayer(id,$(btn).getAttribute('aria-pressed')!=='true')
}
$('public').onclick=()=>{view(750,745,1500);$('query').value='';$('area').value='public';route(false);filter();select(43,false)}
$('plus').onclick=()=>view(cx,cy,width*.7)
$('minus').onclick=()=>view(cx,cy,width/.7)
$('reset').onclick=()=>{toggleLayer('lots',false);toggleLayer('water',true);toggleLayer('lights',true);view(750,745,1500);$('query').value=$('area').value='';filter();if(chosen)$('b'+chosen).classList.remove('active');chosen=0;intro();route(false)}
$('docks').onclick=()=>{view(750,1310,1320);$('area').value=names[4];$('query').value='';filter();select(100,false)}
function route(on){
$('route').setAttribute('visibility',on?'visible':'hidden')
$('walk').setAttribute('aria-pressed',String(on))
$('note').textContent=on?'Полевые ворота → Среднее кольцо → рынок № 072 → Лесные ворота. Примерно __DIST__ м при 0,33 м на единицу плана. При 2 м/с около 4 мин 13 с.':'Выбери дом на карте или в списке. Масштаб меняется колёсиком и кнопками, карту можно перетаскивать.'
if(on){view(750,745,1500);$('area').value=$('query').value='';filter();select(72,false)}
}
$('walk').onclick=()=>route($('walk').getAttribute('aria-pressed')!=='true')
svg.addEventListener('wheel',e=>{e.preventDefault();const rect=svg.getBoundingClientRect(),w=Math.min(1500,Math.max(220,width*(e.deltaY>0?1.2:1/1.2)))
view(cx+(e.clientX-rect.left-rect.width/2)*(width-w)/rect.width,cy+(e.clientY-rect.top-rect.height/2)*(width-w)/rect.width,w)},{passive:false})
svg.onpointerdown=e=>{drag={x:e.clientX,y:e.clientY,cx,cy,id:e.target.closest('.house')?.dataset.id};svg.setPointerCapture(e.pointerId)}
svg.onpointermove=e=>{if(!drag)return;let k=width/svg.getBoundingClientRect().width;view(drag.cx+(drag.x-e.clientX)*k,drag.cy+(drag.y-e.clientY)*k,width)}
svg.onpointerup=e=>{if(drag&&drag.id&&Math.hypot(e.clientX-drag.x,e.clientY-drag.y)<5){let n=+drag.id;if($('b'+n).classList.contains('fade')){$('query').value=$('area').value='';filter()}select(n,false)}drag=null}
svg.onpointercancel=()=>drag=null
function intro(){$('info').innerHTML='<strong>Адресная книга</strong><h2>От собора к причалам</h2><p>Внутри второй стены — старшие дома и святыня. Выбери «7 главных мест для игрока» в списке районов, чтобы найти услуги.</p>'}
intro();filter()
if(location.hash==='#lots')toggleLayer('lots',true)
if(location.hash==='#public')$('public').click()
if(location.hash==='#services'){$('area').value='services';filter();select(72,false)}
if(/^#b[0-9]+$/.test(location.hash)&&data[+location.hash.slice(2)-1])select(+location.hash.slice(2),true)
</script></html>"""
for key,value in [('PEOPLE',str(population)),('LIGHTS',str(len(lamps))),('WATER',str(len(wells))),('SVG',svg),('DATA',json.dumps(buildings,ensure_ascii=False)),('NAMES',json.dumps(AREAS,ensure_ascii=False)),('COLORS',json.dumps(COLORS)),('DIST',str(distance))]:
    page=page.replace('__'+key+'__',value)
output('html').write_text(page,encoding='utf8')
doc=OUT.parents[1]/'plans'/'valroche.md'
marker='## Ведомость всех строений и открытых мест'
if doc.exists() and marker in doc.read_text(encoding='utf8'):
    lines=[doc.read_text(encoding='utf8').split(marker)[0].rstrip(),'',marker,'',
           'Номер открывает карточку на карте. Размеры комнат и состав домохозяйств остаются открытыми.']
    for area in AREAS:
        lines+=['','### '+area,'','| № | Название | Адрес | Этажей | Жителей | Назначение |','|---|---|---|---:|---:|---|']
        for b in buildings:
            if b['area']==area:
                lines.append('| [{id:03}](../art/city/valroche.html#b{id}) | {name} | {address} | {floors} | {people} | {rooms} |'.format(**{**b,'floors':b['floors'] or '—'}))
    doc.write_text(chr(10).join(lines)+chr(10),encoding='utf8')
if '--png' in sys.argv:
    from playwright.sync_api import sync_playwright
    with sync_playwright() as engine:
        browser=engine.chromium.launch(channel='chrome',headless=True)
        tab=browser.new_page(viewport={'width':1500,'height':1490},device_scale_factor=2)
        tab.goto(output('svg').as_uri())
        tab.locator('svg').screenshot(path=str(output('png')))
        browser.close()

