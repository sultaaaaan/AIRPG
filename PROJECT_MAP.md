# AIRPG · Карта проекта

Общая карта для разработчиков, Codex и Claude. Пути даны от корня проекта Godot 4.7 (`res://`). [README](README.md) описывает управление, правила и команды запуска тестов. [AGENTS.md](AGENTS.md) задаёт порядок обновления карты, [CLAUDE.md](CLAUDE.md) подключает её для Claude.

## Откуда начинается игра

| Задача | Где искать |
|---|---|
| Настройки, ввод, масштаб окна, автозагрузки, тема | [project.godot](project.godot). Значок приложения — `icon.svg`. |
| Запуск и лобби | `scenes/MainMenu.tscn` → `scripts/main_menu.gd`. Подключение, создание сервера, список игроков и старт матча. |
| Сеть | Автозагрузка `scripts/network_manager.gd` — ENet, подключение, обмен персонажами и переход между лобби и игрой. |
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
| `scripts/visuals/` | `visual_catalog.gd` сопоставляет модели, оружие и цвета. Для героя и героини `creature_visual.gd` обновляет крепления на костях, `armor.gd` строит одежду и доспехи, `jewelry.gd` — украшения, `weapons.gd` — варианты оружия и щитов по ID предмета. Проверка — `tools/EquipmentVisualSmoke.tscn`. `creature_visual.gd` и `prop_visual.gd` отвечают за отображение. `fx_catalog.gd` подбирает эффект и цвета заклинанию, способности и предмету, `fx_effect.gd` проигрывает его, `fx_shot.gd` ведёт снаряд. `fx_sound.gd` подбирает им звук, держит громкость групп и не даёт копиям звука накладываться. `move_sound.gd` озвучивает шаги, плавание, полёт и голоса нежити. Вода звучит из `scripts/world/water_volume.gd`. Запуск для всех игроков — `launch_spell_fx()` и `show_fx()` в `scripts/creatures/creature.gd`. |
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
| `assets/materials/` | Материалы и шейдеры существ, исчезновения, огня и объектов. В игровой сцене узел ArenaCamera/PixelOutline через `scripts/world/pixel_outline.gd` подключает `assets/materials/pixel_outline.gdshader` и пикселизирует непрозрачную сцену в Forward+ до отрисовки надписей Label3D. Размер пикселя задаёт `pixel_size`. |
| `assets/models/` | 3D-модели GLB. В `assets/models/creatures/` — персонажи и существа, в `assets/models/weapons/` — оружие и снаряды, в `assets/models/world/` — окружение. |
| `assets/models/city/` | Библиотека предметов для домов города: по одному GLB на предмет, [каталог с описаниями](assets/models/city/README.md) и `catalog.json` для программ. Источник — [city_assets.py](tools/blender/city_assets.py) с формами из [prop_shapes.py](tools/blender/prop_shapes.py), он же пишет каталог, [сцену Blender](docs/art/city/city-assets.blend) и [лист](docs/art/city/city-assets.png). Дома хранят только места предметов, копии ставит [building_sections.gd](scripts/world/building_sections.gd) через [city_asset.gd](scripts/world/city_asset.gd). Перекраска — `assets/materials/city_asset.gdshader`. Правила в навыке [airpg-city-assets](.agents/skills/airpg-city-assets/SKILL.md), для Claude он подключён через `.claude/skills/airpg-city-assets/`. |
| `assets/models/custom/` | Приоритетные замены моделей по имени файла. [Требования к моделям и анимациям](assets/models/custom/README.md). |
| `assets/vfx/` | Сцены и шейдеры боевых эффектов из наборов Binbun (CC0, см. `assets/vfx/LICENSE.txt`), взмах оружия `swing.tscn`. Цвета и размер задаёт `scripts/visuals/fx_catalog.gd`. |
| `assets/sfx/magic/` | 204 монофайла WAV для 70 видов звуков из `docs/sounds.md`. Варианты выбирает `scripts/visuals/fx_sound.gd`. Шина `SFX` с лимитером задана в `default_bus_layout.tres`. |
| `assets/objects/` | Пустой каталог в локальном дереве. |
| `tools/` | Генераторы `generate_*.gd`, проверки данных `validate_*.gd`, сценарии тестов `*_smoke.gd` и их сцены `*Smoke.tscn`. Тесты с автозагрузками запускай как сцены, например `godot --headless --path . res://tools/UiSmoke.tscn`. |
| `tools/sounds/` | `synth.py` собирает банк, монтирует шаги и воду, синтезирует магию. `recordings.py` монтирует остальные естественные эффекты из записей CC0. Исходники в `tools/sounds/recorded/` и `tools/sounds/recorded/field/`, авторы и лицензии в `tools/sounds/recorded/LICENSE.txt`. `mixer.gd` завершает воспроизведение перед выходом из тестов. |
| `tools/blender/` | Python-скрипты генерации моделей существ, оружия и мира в Blender. Точка входа — `build.py`. В `heroes.py` по [референсу воинов](docs/art/fighter-reference.png) заданы базовые модели `assets/models/creatures/hero.glb` и `assets/models/creatures/heroine.glb`. При сборке с `--preview` для обеих моделей выводятся также ракурсы лица. В игре `creature_visual.gd` переключает позу каждой кисти при смене оружия. Цвета и пропорции классов задаёт `CLASS_LOOK` в `scripts/visuals/visual_catalog.gd`. |
| `docs/` | Проектная документация. `docs/art/` — заметки об иконках. `docs/decisions/` — принятые решения по системам. `docs/plans/` — планы и оставшиеся работы. `docs/sounds.md` — имена звуков, которые знает игра. Сверяй планы с текущим кодом. |
| [Дом ткачей 0020](tools/blender/weavers_house.py) | Генератор жилого дома для квартала ткачей создаёт [сцену Blender](docs/art/city/weavers-house.blend) и [GLB](assets/models/world/weavers_house.glb). [Общие детали и экспорт](tools/blender/building_parts.py) и [монтаж секций](scripts/world/building_sections.gd) используются также лавкой 0019. Дом подключён в [weavers_map.gd](scripts/world/weavers_map.gd). |
| [Склад полотна 0021](tools/blender/cloth_warehouse.py) | Генератор склада для квартала ткачей создаёт [сцену Blender](docs/art/city/cloth-warehouse.blend) и [GLB](assets/models/world/cloth_warehouse.glb). Общие детали берёт из [building_parts.py](tools/blender/building_parts.py). Кадры `docs/art/city/cloth-warehouse-*.png` перечислены в плане города. |
| [Ткацкая мастерская 0001](tools/blender/weaving_workshop.py) | Генератор мастерской с красильней создаёт [сцену Blender](docs/art/city/weaving-workshop.blend) и [GLB](assets/models/world/weaving_workshop.glb). Тела мебели добавляет [weavers_map.gd](scripts/world/weavers_map.gd). Кадры `docs/art/city/weaving-workshop-*.png` перечислены в плане города. |
| [Дома 0013, 0008, 0018, 0002, 0004, 0014, 0024, 0009](scripts/world/houses/) | Лавка посуды, столярная, красильня, кузница, дом с квартирами, оружейная кузница, гончарная и тележная мастерские. В [quarter_house.gd](scripts/world/houses/quarter_house.gd) общий каркас тел, света и проверочных маршрутов, в `house_NNNN.gd` обстановка дома. Модели `crockery_shop`, `carpentry`, `dye_house`, `smithy`, `flats_house`, `armoury`, `pottery`, `wheelwrights` создают одноимённые генераторы в `tools/blender/`. Дворы и переулки между домами — [quarter_yards.gd](scripts/world/houses/quarter_yards.gd) и модель `quarter_yards` из [генератора](tools/blender/quarter_yards.py). Список домов — `LATER` в [weavers_map.gd](scripts/world/weavers_map.gd). [Проверка домов](tools/house_check.gd) и [замер нагрузки](tools/weavers_bench.gd) запускаются аргументами сцены квартала. |
| [Дома 0005, 0010, 0022, 0026, 0011, 0012, 0647, 0661, 0663, 0664, 0662, 0660, 0659, 0680, 0679, 0673](tools/blender/house_kit.py) | Скрипичный мастер, ковровщики, корабельный резчик, конюшня, колокольный мастер, кукольный театр, таверна, стеклодув, мастер луков, алхимик, шляпник, портные, пекарня, книжная лавка, чайный склад, ювелир. Готовые квартиры для верхнего этажа — `tools/blender/flats.py`. Общий каркас `tools/blender/house_kit.py` строит дом и пишет в GLB тела, свет и маршруты, их читает [quarter_house.gd](scripts/world/houses/quarter_house.gd). Модели `violin_maker`, `carpet_house`, `carver`, `stable`, `bell_foundry`, `puppet_theatre`, `tavern`, `glass_blower`, `bowyer`, `alchemist`, `hatter`, `tailors`, `bakery`, `bookshop`, `tea_store`, `jeweller` создают одноимённые генераторы в `tools/blender/`. |
| [Лавка тканей 0019](tools/blender/cloth_shop.py) | Генератор эталонного здания в Blender создаёт [редактируемую сцену](docs/art/city/cloth-shop.blend) и [игровую модель](assets/models/world/cloth_shop.glb). После импорта [cloth_shop.gd](scripts/world/cloth_shop.gd) монтирует секции в квартале ткачей. Кадры `docs/art/city/cloth-shop-*.png` перечислены в плане города. |
| [scenes/WeaversQuarter.tscn](scenes/WeaversQuarter.tscn) | Квартал ткачей В3. [Управление и осмотр](scripts/world/weavers_quarter.gd) расширяют контроллер города. [Сборка домов и дворов](scripts/world/weavers_map.gd) заменяет объёмы 0001, 0019–0021 в этой сцене. [Проверка и съёмка](tools/weavers_smoke.gd), кадры `docs/art/city/c3-weavers-*.png` перечислены в плане города. |
| [scenes/CityPrototype.tscn](scenes/CityPrototype.tscn) | Отдельная сцена города В3 на базе Game. [Управление и тестовые сохранения](scripts/world/city_prototype.gd) с префиксом `city_v3_` в `user://sessions/`. [Сборка мира](scripts/world/city_map.gd) при запуске из [снимка планов](data/city_v3.json). [Проверки](tools/city_smoke.gd), команды в плане города. [Общий вид](docs/art/city/c3-godot.png) и [лавка](docs/art/city/c3-godot-shop.png). |
| [scenes/Castle.tscn](scenes/Castle.tscn) | Отдельная карта «Разрушенный замок» в стиле тёмной готики на базе Game. Стиль города и навык airpg-art-style на неё не распространяются. [Управление, камера и свет](scripts/world/castle.gd): сохранения с префиксом `castle_`, встречи арены выключены, F4 показывает весь замок. [Материалы и частицы](scripts/world/castle_map.gd). Модель, шейдеры и текстуры — `assets/castle/`. [Проверка и съёмка](tools/castle_smoke.gd): аргументы сцены `castle-check` и `castle-shot=<папка>`. |
| `tools/castle/` | Генераторы замка: `textures.py` рисует текстуры, `build.py` с формами из `shapes.py` собирает в Blender `assets/castle/castle.glb` и [сцену Blender](docs/art/castle/castle.blend). Кадры [замка](docs/art/castle/castle-view.png) и [двора](docs/art/castle/castle-yard.png) лежат в `docs/art/castle/`, каталог исключён из импорта через `.gdignore`. |
| [scenes/CastleHouse.tscn](scenes/CastleHouse.tscn) | Дом бедной семьи с двором в стиле замка, внутренней отделки пока нет. [Сцена](scripts/world/castle_house.gd) расширяет управление и свет замка, [материалы, свет и дым](scripts/world/castle_house_map.gd) — `CastleMap`. Сохранения с префиксом `castle_house_`. Модель `assets/castle/house.glb` создаёт [house.py](tools/castle/house.py) вместе со [сценой Blender](docs/art/castle/house.blend). [Проверка и съёмка](tools/castle_house_smoke.gd): аргументы сцены `house-check` и `house-shot=<папка>`. Кадры `docs/art/castle/house-*.png`. |
| `assets/castle/atlas/` | Атлас стиля замка для новых построек: камень, плиты, черепица, дерево, кора, ткань, скала в одном материале. Собирает [atlas.py](tools/castle/atlas.py) из `assets/castle/textures/`, материал даёт [castle_atlas.gd](scripts/world/castle_atlas.gd). Номер вида из `KINDS` хранится в UV2 модели, оттенки берутся из `CastleMap.STONE`. После смены текстур замка запусти `atlas.py` снова. |
| [docs/plans/city.md](docs/plans/city.md) | Город AIRPG. Ответы на опросник, рабочая концепция, этапы проектирования и реализации, проверки и журнал для продолжения работы. [Техническое задание и отчёт Claude по прототипу](docs/plans/city-claude.md). |
| [docs/art/city/](docs/art/city/) | География города. Для вариантов a/b/c/c2 и выбранной основы c3 файлы `*-plan.svg` задают план сверху, `*-plan.png` — его экспорт, `*-view.png` — иллюстрация. [Генплан районов](docs/art/city/c3-districts.png) и [история застройки с разрезом](docs/art/city/c3-section.png) имеют одноимённые исходники SVG. [Уличная сеть](docs/art/city/c3-streets.html) — интерактивная карта, рядом исходник `c3-streets.svg`, общий PNG и фрагменты запада, востока и порта. [Здания и дворы](docs/art/city/c3-buildings.html) — интерактивная карта с поиском, рядом [ведомость](docs/art/city/c3-buildings.csv), SVG, PNG и фрагмент квартала у канала. [Службы города](docs/art/city/c3-services.html) — пять слоёв и сценарии на основе застройки В3. [Ночной вид](docs/art/city/c3-services-night.png). [Подземелья](docs/art/city/c3-underground.html) — пять слоёв, поиск подвалов и маршруты между входами. [Общий вид подземелий](docs/art/city/c3-underground-preview.png). [Архитектура](docs/art/city/c3-architecture.html) — три интерактивных образца домов, [двор](docs/art/city/c3-architecture-preview.png) и [разрез](docs/art/city/c3-architecture-cut.png). Промпты в `prompts.md`. Каталог исключён из импорта Godot через `.gdignore`. |
| [airpg-house-signs](.agents/skills/airpg-house-signs/SKILL.md) | Навык о вывесках: ремесло дома показывает вывеска, больших предметов на крыше нет. Для Claude подключён через `.claude/skills/airpg-house-signs/`. |
| [airpg-blender-buildings](.agents/skills/airpg-blender-buildings/SKILL.md) | Проектный навык моделирования зданий в Blender и проверки в Godot. В `agents/openai.yaml` внутри навыка хранится описание для интерфейса. Подключён через `AGENTS.md`. |
| `.agents/skills/airpg-art-style/` | Навык и утверждённые референсы для портретов, иконок и интерфейса AIRPG. Точка входа — [SKILL.md](.agents/skills/airpg-art-style/SKILL.md), подключение — через `AGENTS.md`. |

## Сохранения и локальные файлы

- Godot хранит данные игрока вне репозитория. Персонаж — `user://character.json`, инвентари — `user://inventories/`, сессии — `user://sessions/`. За инвентарь отвечает `scripts/items/inventory_persistence.gd`.
- `.codex/` и `.claude/` содержат локальные настройки и навыки. `.claude/worktrees/` — отдельные рабочие деревья Git. У каждого своя версия карты до объединения веток.
- `.git/`, `.godot/`, `__pycache__/` — служебные данные. `.uid` и `.import` — метаданные Godot. Пустые локальные каталоги редактора `export_templates/`, `feature_profiles/`, `script_templates/`, `text_editor_themes/` не содержат игровой логики.
