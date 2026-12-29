# AIRPG · Карта проекта

Общая карта для разработчиков, Codex и Claude. Пути даны от корня проекта Godot 4.7 (`res://`). [README](README.md) описывает управление, правила и команды запуска тестов. [AGENTS.md](AGENTS.md) задаёт порядок обновления карты, [CLAUDE.md](CLAUDE.md) подключает её для Claude.

## Откуда начинается игра

| Задача | Где искать |
|---|---|
| Настройки, ввод, масштаб окна, автозагрузки, тема | [project.godot](project.godot). Значок приложения — `icon.svg`. |
| Запуск и лобби | `scenes/MainMenu.tscn` → `scripts/main_menu.gd`. Подключение, создание сервера, выбор карты, список игроков и старт матча. |
| Сеть | Автозагрузка `scripts/network_manager.gd` — ENet, подключение, обмен персонажами и переход между лобби и игрой. |
| Настройки графики | Автозагрузка `scripts/graphics_settings.gd` — пресеты, отдельные настройки, файл `user://graphics.cfg`. Окно `scripts/ui/graphics_panel.gd` открывают лобби и меню паузы. К карте применяет `scripts/visuals/map_graphics.gd`, в Вальроше ещё `valroche_air.gd` и `valroche_detail.gd`. Новую настройку добавь в `PRESETS` и `ROWS`. Проверка — `tools/GraphicsSmoke.tscn`, пресет для замеров — аргумент `graphics=low`. |
| Герой | `scenes/CharacterCreation.tscn` → `scripts/ui/character_creation.gd` → `scripts/character/character_draft.gd`. Автозагрузка `scripts/player_profile.gd` хранит выбранного героя. |
| Игровой мир | `scenes/Game.tscn` → `scripts/game.gd`. Здесь связаны мир, игроки, камера, службы, HUD и панели. Меню паузы — `scripts/pause_menu.gd`. |
| Управление и действия | `scenes/Player.tscn` → `scripts/player.gd`. Перемещение, запросы действий, применение характеристик и синхронизация состояния игрока. |

## Сцены и игровая логика

В `scenes/` лежат сцены Godot, в `scripts/` — код GDScript. Для объекта мира сначала проверь его узел в `Game.tscn`, затем прикреплённый скрипт.

| Каталог | Содержимое и связи |
|---|---|
| `scenes/` | Основные экраны, игрок и объекты мира. Здесь же NPC, торговец, сундук, добыча, источники света, манекен и проверки навыков. |
| `scenes/monsters/` | Общая сцена монстра `Monster.tscn`. Характеристики вида выбираются по данным. |
| `scenes/summons/` | Сцена призванного зверя `SummonedBeast.tscn`. |
| `scenes/visuals/` | Визуальные сцены стрелы и болта. |
| `scripts/` | Скрипты верхнего уровня перечислены в разделе запуска. Вложенные папки разделены по игровым системам. |
| `scripts/character/` | Создание и проверка героя, выбор навыков, обучение, развитие по уровням и таблица оружия. |
| `scripts/data/` | Типы ресурсов и загрузчики классов, подклассов, предысторий, видов, особенностей, вариантов выбора и монстров. Сами записи лежат в `data/`. |
| `scripts/creatures/` | `creature.gd` — общие хиты, состояния и боевые действия. Здесь же поведение монстров и профили ИИ. |
| `scripts/combat/` | `combat_manager.gd` управляет раундами и очередью. Рядом расчёт выстрелов, полёт стрел и бегство. |
| `scripts/abilities/` | Описания, каталог и компонент способностей, их заряды и восстановление. |
| `scripts/spells/` | Каталог и определения заклинаний, области действия, шаблоны и преобразование заклинаний в способности. |
| `scripts/items/` | `item_database.gd` и `item_catalog.gd` — поиск предметов. `item_instance.gd` — экземпляр. `inventory.gd` и `equipment_state.gd` — хранение и экипировка. Здесь же эффекты, требования, добыча, форматирование и сохранение. |
| `scripts/crafting/` | Загрузка рецептов через `crafting_catalog.gd`. Действия игрока ищи в `scripts/player.gd`. |
| `scripts/rest/` | Контроллер короткого и долгого отдыха. |
| `scripts/world/` | Интерактивные объекты, торговля, NPC, проверки навыков, вода, рельеф, время суток, освещение, видимость и скрытие препятствий. |
| `scripts/dialogues/` | Каталог диалогов, узлы, ответы и `dialogue_service.gd`. Начало разговора — `scripts/world/dialogue_npc.gd`. |
| `scripts/encounters/` | Определения встреч, размещение участников и служба запуска встреч. |
| `scripts/master/` | Команды мастера и их исполнение в `world_master_service.gd`. |
| `scripts/session/` | `session_save_service.gd` сохраняет и восстанавливает игровую сессию. |
| `scripts/summons/` | Профили, служба призыва и поведение призванных существ. |
| `scripts/transformations/` | Профили и каталоги зверей и превращений, применение и завершение эффектов. |
| `scripts/visuals/` | `visual_catalog.gd` сопоставляет модели, оружие и цвета. Для героя и героини `creature_visual.gd` обновляет крепления на костях, `armor.gd` строит одежду и доспехи из поверхностей атласа, `jewelry.gd` — украшения, `weapons.gd` — варианты оружия и щитов по ID предмета. Проверка — `tools/EquipmentVisualSmoke.tscn`. `creature_visual.gd` и `prop_visual.gd` отвечают за отображение. `fx_catalog.gd` подбирает эффект и цвета заклинанию, способности и предмету, `fx_effect.gd` проигрывает его, `fx_shot.gd` ведёт снаряд. `fx_sound.gd` подбирает им звук, держит громкость групп и не даёт копиям звука накладываться. `move_sound.gd` озвучивает шаги, плавание, полёт и голоса нежити. Вода звучит из `scripts/world/water_volume.gd`. Запуск для всех игроков — `launch_spell_fx()` и `show_fx()` в `scripts/creatures/creature.gd`. |
| `scripts/ui/` | Игровые панели и экраны. Часть узлов создаётся кодом при запуске. Подробности ниже. |

## Где менять интерфейс

Имена скриптов ниже относятся к `scripts/ui/`. Для статической разметки проверь также соответствующую сцену. Например, `inventory_panel.gd` заново строит содержимое панели в `_build_ui()`.

| Экран | Файлы |
|---|---|
| Оформление и лобби | `dusk.gd` рисует фон. `gothic_art.gd` выбирает портреты, иконки и цвета редкости, формирует подсказки предметов. Общая тема — `assets/dusk.tres`. Кнопки лобби — `scripts/main_menu.gd`. |
| Герой | `character_creation.gd`, `level_up_panel.gd` |
| Инвентарь, торговля и добыча | `inventory_panel.gd` — вкладки «Инвентарь» и «Персонаж», меню ПКМ, быстрые действия и перетаскивание. Отдельное окно справа для добычи, сундука или торговца. `nearby_panel.gd` — быстрый подбор при закрытом инвентаре. |
| Бой | `combat_hud.gd` — портрет, хиты, эффекты и очередь. `ability_bar.gd` — нижняя панель действий с кнопками отмены и завершения хода. `combat_log_panel.gd` — журнал. `ranged_aim.gd` — прицел. |
| Магия и сообщения | `spell_panel.gd`, `spell_storing_panel.gd`, `sending_stone_panel.gd` |
| Разговоры, подсказки, режим мастера | `dialogue_panel.gd`, `hint_plate.gd`, `master_panel.gd` |

## Данные и генерация

В `data/` лежит игровой контент. Для строк с `source/` меняй исходный JSON и запускай соответствующий генератор из `tools/`. Он записывает ресурсы `.tres` в родительский каталог. Ручные изменения этих ресурсов могут быть перезаписаны.

| Каталог | Назначение и источник |
|---|---|
| `data/abilities/` | Ресурсы классовых способностей. |
| `data/backgrounds/`, `data/classes/`, `data/subclasses/`, `data/species/` | Предыстории, классы, подклассы и виды. Исходные генераторы — `generate_background_data.gd`, `generate_class_data.gd`, `generate_subclass_data.gd`, `generate_species_data.gd`. Особенности уровней меняет отдельно `generate_level_features.gd`. |
| `data/beasts/` | Звери для превращений. `data/beasts/source/` → `generate_beast_data.gd`. |
| `data/transformations/` | Формы и эффекты превращений. `data/transformations/source/` → `generate_transformation_data.gd`. |
| `data/dialogues/` | Реплики и варианты ответов. `data/dialogues/source/` → `generate_dialogue_data.gd`. |
| `data/encounters/` | Сценарии встреч. `data/encounters/source/` → `generate_encounter_data.gd`. |
| `data/items/` | Определения предметов. `data/items/source/` содержит JSON по категориям → `generate_item_data.gd`. |
| `data/monsters/` | Характеристики и действия монстров. `data/monsters/source/` сгруппирован по опасности → `generate_monster_data.gd`. |
| `data/spells/` | Заклинания. `data/spells/source/` → `generate_spell_data.gd`. |
| `data/recipes/` | Рецепты крафта в `recipes.json`. |

## Графика, инструменты и документация

| Каталог | Содержимое |
|---|---|
| `assets/` | Тема интерфейса, парные портреты классов `heroes.png` (4 × 6, мужской и женский рядом), портреты NPC `portraits.png`, атлас предметов `relics.png`, резервная иллюстрация `knight.png`. |
| `assets/actions/` | Иконки нижней панели по идентификатору команды, навыка или заклинания. Заряды и время восстановления рисует `ability_bar.gd`. |
| `assets/items/` | `assets/items/icons/<id>.png` — иконки предметов по идентификатору каталога. `assets/items/slots/` — значки пустой экипировки и неопознанного предмета. |
| `assets/materials/` | Материалы и шейдеры существ, оружия, исчезновения и огня. `creature_body.gdshaderinc` кладёт рисунок общего атласа на цвет слота, материал даёт `CastleAtlas.dress()`. |
| `assets/models/` | 3D-модели GLB. В `assets/models/creatures/` — персонажи и существа, в `assets/models/weapons/` — оружие и снаряды, в `assets/models/world/` — предметы игровой карты из [props.py](tools/castle/props.py), манекен из `tools/blender/world.py`. |
| `assets/models/custom/` | Приоритетные замены моделей по имени файла. [Требования к моделям и анимациям](assets/models/custom/README.md). |
| `assets/vfx/` | Сцены и шейдеры боевых эффектов из наборов Binbun (CC0, см. `assets/vfx/LICENSE.txt`), взмах оружия `swing.tscn`. Цвета и размер задаёт `scripts/visuals/fx_catalog.gd`. |
| `assets/sfx/magic/` | 204 монофайла WAV для 70 видов звуков из `docs/sounds.md`. Варианты выбирает `scripts/visuals/fx_sound.gd`. Шина `SFX` с лимитером задана в `default_bus_layout.tres`. |
| `assets/objects/` | Пустой каталог в локальном дереве. |
| `tools/` | Генераторы `generate_*.gd`, проверки данных `validate_*.gd`, сценарии тестов `*_smoke.gd` и их сцены `*Smoke.tscn`. Тесты с автозагрузками запускай как сцены, например `godot --headless --path . res://tools/UiSmoke.tscn`. |
| `tools/sounds/` | `synth.py` собирает банк, монтирует шаги и воду, синтезирует магию. `recordings.py` монтирует остальные естественные эффекты из записей CC0. Исходники в `tools/sounds/recorded/` и `tools/sounds/recorded/field/`, авторы и лицензии в `tools/sounds/recorded/LICENSE.txt`. `mixer.gd` завершает воспроизведение перед выходом из тестов. |
| `tools/blender/` | Python-скрипты моделей существ, оружия и манекена в Blender. Точка входа — `build.py`, там же `MODEL_LOOKS`: какая поверхность атласа у какого слота. `kit.py` — сборщик, приглушение цветов `grim()`, износ и упаковка UV. `biped.py` — тело, голова, одежда. В `heroes.py` заданы `hero.glb` и `heroine.glb`: общий костюм и группы классов (`Vest`, `Robe`, `Tabard`, `Shoulders`, `Cowl`, `Mantle`, `Harness`, `Beads`). Что носит класс и какого цвета, задаёт `CLASS_LOOK` в `scripts/visuals/visual_catalog.gd`. При сборке с `--preview` для героев выводятся также ракурсы лица. В игре `creature_visual.gd` переключает позу каждой кисти при смене оружия. |
| [tools/ModelShots.tscn](tools/ModelShots.tscn) | Снимки персонажей, оружия и снаряжения листами. Аргументы описаны в начале `tools/model_shots.gd`. |
| `docs/` | Проектная документация. `docs/art/` — заметки об иконках. `docs/decisions/` — принятые решения по системам. `docs/plans/` — планы и оставшиеся работы. `docs/sounds.md` — имена звуков, которые знает игра. Сверяй планы с текущим кодом. |
| [airpg-gothic-style](.agents/skills/airpg-gothic-style/SKILL.md) | Навык с единым стилем трёхмерного мира «мрачное готическое средневековье»: эталоны, атлас, сборка, проверка. Для Claude подключён через `.claude/skills/airpg-gothic-style/`. |
| [Игровая карта](scripts/world/arena_scenery.gd) | Узел `Scenery` в `Game.tscn` ставит окружение `assets/castle/arena.glb` (стены, ворота, часовня, лагерь, деревья) из [arena.py](tools/castle/arena.py). Земля с истоптанными местами — `scripts/world/ground_with_basin.gd`, список `worn` повторён в `arena.py`. Вода — `assets/castle/water.gdshader`. Свет суток — `scripts/world/day_night_cycle.gd`. SSAO, мягкие тени солнца и луны, MSAA и TAA включает `scripts/visuals/map_graphics.gd`, не выше того, что выбрал игрок. Для полигона его настраивает `scripts/game.gd` (группа `Arena Graphics`), для замка `castle.gd`, для Вальроша — `valroche.gd` и `valroche_game.gd`. Окна вокруг героя в `scripts/world/arena_scenery.gd` и `scripts/world/occluder_fade.gd` сохраняют тени через `assets/castle/castle.gdshaderinc` в проходе теней. Проверка — `tools/TestArenaSmoke.tscn`. Кадры снимает [ArenaShots.tscn](tools/ArenaShots.tscn), готовые — `docs/art/castle/arena-*.png`. |
| [scenes/Castle.tscn](scenes/Castle.tscn) | Отдельная карта «Разрушенный замок» на базе Game. [Управление, камера и свет](scripts/world/castle.gd): сохранения с префиксом `castle_`, встречи арены выключены, F4 показывает весь замок. [Материалы и частицы](scripts/world/castle_map.gd). Модель, шейдеры и текстуры — `assets/castle/`. [Проверка и съёмка](tools/castle_smoke.gd): аргументы сцены `castle-check` и `castle-shot=<папка>`. |
| `tools/castle/` | Генераторы замка: `textures.py` рисует текстуры, `kit.py` хранит общие детали и экспорт для новых моделей, `props.py` собирает предметы игровой карты, `arena.py` её окружение, `post_import.gd` и `lods.gd` при импорте дают моделям `assets/castle/city/` свои LOD (новой модели укажи `import_script/path`), `build.py` с формами из `shapes.py` собирает в Blender `assets/castle/castle.glb` и [сцену Blender](docs/art/castle/castle.blend). Кадры [замка](docs/art/castle/castle-view.png) и [двора](docs/art/castle/castle-yard.png) лежат в `docs/art/castle/`, каталог исключён из импорта через `.gdignore`. |
| [scenes/Valroche.tscn](scenes/Valroche.tscn) | Самостоятельный макет малого города. [Управление, проверка и съёмка](scripts/world/valroche.gd), [рельеф и застройка](scripts/world/valroche_map.gd) по [данным плана](data/valroche.json), [обе стены и ворота](scripts/world/valroche_wall.gd), [дома](scripts/world/valroche_houses.gd) из моделей `assets/castle/city/`, которые собирают [city_wall.py](tools/castle/city_wall.py), [city_cliff.py](tools/castle/city_cliff.py), [city_street.py](tools/castle/city_street.py), [city_houses.py](tools/castle/city_houses.py), [city_landmarks.py](tools/castle/city_landmarks.py) и [city_yard.py](tools/castle/city_yard.py), комнаты назначает [city_rooms.py](tools/castle/city_rooms.py) с записью в [valroche_rooms.json](data/valroche_rooms.json), высоты земли под парком, ареной и стрельбищем для `city_yard.py` пишет в [valroche_ground.json](data/valroche_ground.json) аргумент `valroche-ground`, мебель из [city_things.py](tools/castle/city_things.py) лежит в `assets/castle/city/things/`, [жители и распорядок дня](scripts/world/valroche_people.gd) по [профессиям](data/valroche_people.json) и [именам](data/valroche_names.json), [места людей в порту](scripts/world/valroche_port_spots.gd), [скала порта с хижинами, пещерами и мостками](scripts/world/valroche_rocks.gd), [предметы улиц](scripts/world/valroche_streets.gd), [гавань с сетями, грузами, судами и причалами](scripts/world/valroche_harbour.gd), [деревья и огороды](scripts/world/valroche_green.gd), [экономия на том, чего не видно](scripts/world/valroche_detail.gd): тени мелочи вдали, земля кусками, шейдер с окном только рядом с героем, [грузовой подъёмник](scripts/world/valroche_lift.gd) с двумя станциями и проверкой цикла доставки. Воздух города — [valroche_air.gd](scripts/world/valroche_air.gd), общий для макета и карты игры: [огонь](scripts/world/valroche_fire.gd), [дым и искры](scripts/world/valroche_smoke.gd), [объёмный туман](scripts/world/valroche_fog.gd) с аргументами `low-fog` и `no-fog`, [брызги, мухи, мошкара и светлячки](scripts/world/valroche_life.gd), шейдеры `fire`, `smoke`, `fog`, `spray`, `swarm` в `assets/castle/`. Аргументы после `--` для проверки маршрутов `valroche-check`, входов и лестниц `valroche-rooms`, столкновений в домах `valroche-solid`, суток жителей `valroche-people`, частоты кадров `valroche-fps` или съёмки `valroche-shot=<папка>`, отдельные кадры — `only=gate,wall,house-23`, свой вид — `view=<имя>:x,y,z,x,y,z`, пауза для частиц и тумана — `settle=30`. [Виды и управление](docs/plans/valroche.md#макет-в-godot). |
| [scenes/ValrocheGame.tscn](scenes/ValrocheGame.tscn) | Вальрош как карта игры на базе Game, выбирается в лобби (`MAPS` в `scripts/network_manager.gd`). [Сцена](scripts/world/valroche_game.gd): появление за воротами, общий час, окно в крышах, отдых в тавернах, сохранения с префиксом `valroche_`. [Разговоры](scripts/world/valroche_talk.gd) и [лавки](scripts/world/valroche_shop.gd) по [репликам и товарам](data/valroche_talk.json). [Проверка и съёмка](tools/valroche_game_smoke.gd): `town-check`, `town-fps` и `town-shot=<папка>`. |
| [scenes/CastleHouse.tscn](scenes/CastleHouse.tscn) | Дом бедной семьи с двором в стиле замка, внутренней отделки пока нет. [Сцена](scripts/world/castle_house.gd) расширяет управление и свет замка, [материалы, свет и дым](scripts/world/castle_house_map.gd) — `CastleMap`. Сохранения с префиксом `castle_house_`. Модель `assets/castle/house.glb` создаёт [house.py](tools/castle/house.py) вместе со [сценой Blender](docs/art/castle/house.blend). [Проверка и съёмка](tools/castle_house_smoke.gd): аргументы сцены `house-check` и `house-shot=<папка>`. Кадры `docs/art/castle/house-*.png`. |
| `assets/castle/atlas/` | Единый атлас стиля для всех новых моделей. Список слоёв и видов — [atlas.json](assets/castle/atlas/atlas.json), только дополняется в конец. Собирает [atlas.py](tools/castle/atlas.py) из `assets/castle/textures/`, которые рисует [textures.py](tools/castle/textures.py). Материал даёт [castle_atlas.gd](scripts/world/castle_atlas.gd). Номер вида хранится в UV2 модели. `atlas.gdshader` открывает окно вокруг героя, `atlas_solid.gdshader` то же без окна и дешевле, общий код в `atlas.gdshaderinc`. После смены текстур запусти `atlas.py` снова. |
| [docs/plans/city.md](docs/plans/city.md) | Мир AIRPG и малый город. Актуальный замысел, решения по лору и планировке, журнал и архив В3. [Техническое задание и отчёт Claude по прототипу](docs/plans/city-claude.md). |
| [Берега Внутреннего моря](docs/plans/valroche-world.md) | Проект окружающих держав, культур, торговых путей, последней войны и её последствий для жителей Вальроша. |
| [История Вальроша](docs/plans/valroche-history.md) | Проект летописи, власти и выборов, связи городских фракций, авторские тайны и пример местного конфликта. Подтверждённый канон хранится в [плане города](docs/plans/city.md). |
| [Проект малого города](docs/plans/valroche.md) | Улицы, здания и открытые места, адресная книга, слои колодцев и фонарей. [Вид с залива](docs/art/city/valroche-view.png) — отдельная иллюстрация по эскизу 01. [Генератор](docs/art/city/valroche.py) создаёт [интерактивный план](docs/art/city/valroche.html), [SVG](docs/art/city/valroche.svg), [CSV](docs/art/city/valroche.csv) и обновляет ведомость зданий и открытых мест в конце документа. Для генерации участков и [данных макета](data/valroche.json) нужен Shapely. Опция `--check` проверяет геометрию, `--png` создаёт [обзор](docs/art/city/valroche.png) через Playwright и Chrome. |
| [docs/art/city/](docs/art/city/) | Архив географии прежнего города. Для вариантов a/b/c/c2 и выбранной основы c3 файлы `*-plan.svg` задают план сверху, `*-plan.png` — его экспорт, `*-view.png` — иллюстрация. [Генплан районов](docs/art/city/c3-districts.png) и [история застройки с разрезом](docs/art/city/c3-section.png) имеют одноимённые исходники SVG. [Уличная сеть](docs/art/city/c3-streets.html) — интерактивная карта, рядом исходник `c3-streets.svg`, общий PNG и фрагменты запада, востока и порта. [Здания и дворы](docs/art/city/c3-buildings.html) — интерактивная карта с поиском, рядом [ведомость](docs/art/city/c3-buildings.csv), SVG, PNG и фрагмент квартала у канала. [Службы города](docs/art/city/c3-services.html) — пять слоёв и сценарии на основе застройки В3. [Ночной вид](docs/art/city/c3-services-night.png). [Подземелья](docs/art/city/c3-underground.html) — пять слоёв, поиск подвалов и маршруты между входами. [Общий вид подземелий](docs/art/city/c3-underground-preview.png). [Архитектура](docs/art/city/c3-architecture.html) — три интерактивных образца домов, [двор](docs/art/city/c3-architecture-preview.png) и [разрез](docs/art/city/c3-architecture-cut.png). Промпты в `prompts.md`. Архивный снимок В3 — `data/city_v3.json`. Архитектурные образцы сделаны в прежнем стиле и задают только размеры. Каталог исключён из импорта Godot через `.gdignore`. |
| `.agents/skills/airpg-art-style/` | Навык и утверждённые референсы для портретов, иконок и интерфейса AIRPG. Точка входа — [SKILL.md](.agents/skills/airpg-art-style/SKILL.md), подключение — через `AGENTS.md`. |

## Сохранения и локальные файлы

- Godot хранит данные игрока вне репозитория. Персонаж — `user://character.json`, инвентари — `user://inventories/`, сессии — `user://sessions/`, настройки графики — `user://graphics.cfg`. За инвентарь отвечает `scripts/items/inventory_persistence.gd`.
- `.codex/` и `.claude/` содержат локальные настройки и навыки. `.claude/worktrees/` — отдельные рабочие деревья Git. У каждого своя версия карты до объединения веток.
- `.git/`, `.godot/`, `__pycache__/` — служебные данные. `.uid` и `.import` — метаданные Godot. Пустые локальные каталоги редактора `export_templates/`, `feature_profiles/`, `script_templates/`, `text_editor_themes/` не содержат игровой логики.
