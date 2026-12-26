# Звуки игры

В игре 70 видов звуков и 204 варианта WAV в `assets/sfx/magic/`. Номер в конце имени обозначает вариант. Все файлы моно, 32 кГц, PCM 16 бит. Вода в пруду зациклена на 15 секунд с двухсекундным перекрытием.

`python tools/sounds/synth.py` пересобирает банк из процедурных слоёв и исходников в `tools/sounds/recorded/`. Для отдельной копии передай каталог последним аргументом. Нужен NumPy. После пересборки импортируй файлы в Godot.

Для 28 групп (103 файла) используются только записи CC0. Источники, авторы и ссылки перечислены в `tools/sounds/recorded/LICENSE.txt`. Шаги и воду монтирует `field_clip()` из `synth.py`. Оружие, попадания, падения, крылья, воздух, голоса нежити, дыхание, питьё и физические умения монтирует `tools/sounds/recordings.py`. Каждая строка `TAKES` задаёт варианты из отдельных фрагментов записей. В основе озвучки сражений есть шумовой дубляж, например взмахи бамбуковой палки и столкновение металлических предметов.

Остальные 42 группы (101 файл) относятся к магии. `signature()` добавляет звуковой акцент стихии, `POWER` управляет низкочастотным откликом. Синтез и сэмплы Sound используются только в этой ветке. Референс для разделения фаз и тембров — [WOW Sound RPG Magic](https://wowsound.com/p/rpg-magic-sound-effects-pack/). Аудио из демонстрации не используется.

В `move_sound.gd` гребок идёт от кисти у поверхности воды. Скорость записи весла постоянна, атака 85–110 мс. Шаги следуют анимации, скорость записи меняется в пределах ±2% от базовой для существа.

В `synth.py` таблица `FOLEY` задаёт сэмплы, их уровень, задержку и скорость. Таблица `POWER` управляет низким гулом и ударной волной мощных способностей. Громкость в игре задаёт `FxSound.VOLUME` в `scripts/visuals/fx_sound.gd`. На общей шине SFX стоит лимитер.

## Оружие и попадания

- `hurt_1.wav` … `hurt_3.wav` — попадание по телу
- `critical_1.wav` … `critical_3.wav` — критическое попадание
- `flurry_1.wav` … `flurry_3.wav` — шквал ударов монаха
- `swing_1.wav` … `swing_6.wav` — взмах обычным оружием, а также укол
- `swing_heavy_1.wav` … `swing_heavy_3.wav` — взмах тяжёлым оружием
- `swing_quick_1.wav` … `swing_quick_4.wav` — удар кулаком, когтями или укус, бросок оружия или склянки
- `shoot_1.wav` … `shoot_3.wav` — выстрел из лука или арбалета
- `stick_1.wav` … `stick_3.wav` — стрела или болт воткнулись, гибель танцующего меча

## Смерть

- `blood_1.wav` … `blood_4.wav` — смерть живого существа
- `bones_1.wav` … `bones_3.wav` — смерть скелета
- `fall_1.wav` … `fall_3.wav` — смерть шатающейся кучи, падение манекена
- `vanish_1.wav`, `vanish_2.wav` — смерть призрака, привидения, тени смерти или джинна, заклинание невидимости

## Движение

- `step_1.wav` … `step_12.wav` — шаг, бег
- `step_water_1.wav` … `step_water_4.wav` — шаг по мелководью
- `stroke_1.wav` … `stroke_6.wav` — гребок при плавании
- `splash_1.wav` … `splash_3.wav` — вход в воду, падение в воду
- `wing_1.wav` … `wing_4.wav` — взмах крыльев
- `air_1.wav` … `air_3.wav` — полёт героя

## Окружение

- `water_1.wav` — вода в пруду

## Нежить

- `moan_1.wav` … `moan_4.wav` — стон зомби или умертвия
- `growl_1.wav` … `growl_4.wav` — рычание упыря или порождения вампира, атака зомби или умертвия
- `rattle_1.wav` … `rattle_4.wav` — голос скелета
- `wail_1.wav` … `wail_4.wav` — вой призрака, привидения или тени смерти

## Начало заклинания, вылет снаряда

- `cast_fire_1.wav` … `cast_fire_3.wav` — огонь
- `cast_cold_1.wav`, `cast_cold_2.wav` — холод
- `cast_lightning_1.wav`, `cast_lightning_2.wav` — молния
- `cast_liquid_1.wav`, `cast_liquid_2.wav` — кислота или яд
- `cast_dark_1.wav`, `cast_dark_2.wav` — некротическая магия
- `cast_holy_1.wav`, `cast_holy_2.wav` — свет
- `cast_force_1.wav` … `cast_force_3.wav` — силовая магия или гром
- `cast_arcane_1.wav` … `cast_arcane_3.wav` — магия без стихии, психическая или природная
- `missile_1.wav` … `missile_3.wav` — вылет волшебной стрелы

## Попадание заклинания

- `hit_fire_1.wav` … `hit_fire_3.wav` — огонь, разбитая склянка с огнём
- `hit_cold_1.wav` … `hit_cold_3.wav` — холод
- `hit_lightning_1.wav` … `hit_lightning_3.wav` — молния
- `hit_liquid_1.wav` … `hit_liquid_3.wav` — кислота или яд
- `hit_dark_1.wav` … `hit_dark_3.wav` — некротическая магия
- `hit_holy_1.wav` … `hit_holy_3.wav` — свет
- `hit_force_1.wav` … `hit_force_3.wav` — силовая магия
- `hit_arcane_1.wav` … `hit_arcane_3.wav` — магия без стихии
- `hit_thunder_1.wav` … `hit_thunder_3.wav` — гром
- `missile_hit_1.wav` … `missile_hit_3.wav` — попадание волшебной стрелы
- `mind_1.wav`, `mind_2.wav` — психическая магия, очарование
- `fizzle_1.wav` … `fizzle_3.wav` — промах заклинанием

## Отдельные заклинания и зелья

- `explosion_1.wav` … `explosion_3.wav` — огненный шар, взрыв
- `flames_1.wav`, `flames_2.wav` — горящие руки
- `spray_1.wav`, `spray_2.wav` — ядовитые брызги
- `frost_wave_1.wav`, `frost_wave_2.wav` — конус холода, посох холода
- `lightning_bolt_1.wav`, `lightning_bolt_2.wav` — молния, бьющая по линии
- `shatter_1.wav`, `shatter_2.wav` — заклинание «Дребезги»
- `holy_fire_1.wav`, `holy_fire_2.wav` — священное пламя
- `toll_1.wav`, `toll_2.wav` — погребальный звон, испуг
- `bind_1.wav`, `bind_2.wav` — удержание, паутина
- `blessing_1.wav`, `blessing_2.wav` — наставление
- `wind_1.wav` … `wind_3.wav` — заклинание полёта и магия воздуха
- `heal_1.wav`, `heal_2.wav` — лечение
- `great_heal_1.wav`, `great_heal_2.wav` — большое лечение
- `drink_1.wav` … `drink_4.wav` — выпито зелье
- `summon_1.wav`, `summon_2.wav` — призыв существа

## Умения классов

- `breath_1.wav` … `breath_4.wav` — второе дыхание
- `surge_1.wav`, `surge_2.wav` — всплеск действий
- `inspire_1.wav`, `inspire_2.wav` — вдохновение барда
- `dash_1.wav`, `dash_2.wav` — хитрое действие
- `ward_1.wav`, `ward_2.wav` — оборона монаха
- `mark_1.wav`, `mark_2.wav` — метка охотника
- `rage_1.wav`, `rage_2.wav` — ярость
- `oath_1.wav`, `oath_2.wav` — кара паладина, подготовка
- `smite_1.wav`, `smite_2.wav` — кара паладина, попадание
- `holy_wave_1.wav`, `holy_wave_2.wav` — изгнание нежити, отвращение врагов
- `transform_1.wav`, `transform_2.wav` — дикий облик, превращение
