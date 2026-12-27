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
| `scripts/visuals/` | `visual_catalog.gd` сопоставляет модели, оружие и цвета. `creature_visual.gd` и `prop_visual.gd` отвечают за отображение. `fx_catalog.gd` подбирает эффект и цвета заклинанию, способности и предмету, `fx_effect.gd` проигрывает его, `fx_shot.gd` ведёт снаряд. `fx_sound.gd` подбирает им звук, держит громкость групп и не даёт копиям звука накладываться. `move_sound.gd` озвучивает шаги, плавание, полёт и голоса нежити. Вода звучит из `scripts/world/water_volume.gd`. Запуск для всех игроков — `launch_spell_fx()` и `show_fx()` в `scripts/creatures/creature.gd`. |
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
| `assets/` | Тема интерфейса, атласы `portraits.png` и `relics.png`, резервная иллюстрация `knight.png`. |
| `assets/actions/` | Иконки нижней панели по идентификатору команды, навыка или заклинания. Заряды и время восстановления рисует `ability_bar.gd`. |
| `assets/items/` | `assets/items/icons/<id>.png` — иконки предметов по идентификатору каталога. `assets/items/slots/` — значки пустой экипировки и неопознанного предмета. |
| `assets/materials/` | Материалы и шейдеры существ, исчезновения, огня и объектов. |
| `assets/models/` | 3D-модели GLB. В `assets/models/creatures/` — персонажи и существа, в `assets/models/weapons/` — оружие и снаряды, в `assets/models/world/` — окружение. |
| `assets/models/custom/` | Приоритетные замены моделей по имени файла. [Требования к моделям и анимациям](assets/models/custom/README.md). |
| `assets/vfx/` | Сцены и шейдеры боевых эффектов из наборов Binbun (CC0, см. `assets/vfx/LICENSE.txt`), взмах оружия `swing.tscn`. Цвета и размер задаёт `scripts/visuals/fx_catalog.gd`. |
| `assets/sfx/magic/` | 204 монофайла WAV для 70 видов звуков из `docs/sounds.md`. Варианты выбирает `scripts/visuals/fx_sound.gd`. Шина `SFX` с лимитером задана в `default_bus_layout.tres`. |
| `assets/objects/` | Пустой каталог в локальном дереве. |
| `tools/` | Генераторы `generate_*.gd`, проверки данных `validate_*.gd`, сценарии тестов `*_smoke.gd` и их сцены `*Smoke.tscn`. Тесты с автозагрузками запускай как сцены, например `godot --headless --path . res://tools/UiSmoke.tscn`. |
| `tools/sounds/` | `synth.py` собирает банк, монтирует шаги и воду, синтезирует магию. `recordings.py` монтирует остальные естественные эффекты из записей CC0. Исходники в `tools/sounds/recorded/` и `tools/sounds/recorded/field/`, авторы и лицензии в `tools/sounds/recorded/LICENSE.txt`. `mixer.gd` завершает воспроизведение перед выходом из тестов. |
| `tools/blender/` | Python-скрипты генерации моделей существ, оружия и мира в Blender. Точка входа — `build.py`. |
| `docs/` | Проектная документация. `docs/art/` — заметки об иконках. `docs/decisions/` — принятые решения по системам. `docs/plans/` — планы и оставшиеся работы. `docs/sounds.md` — имена звуков, которые знает игра. Сверяй планы с текущим кодом. |
| [Склад полотна 0021](tools/blender/cloth_warehouse.py) | Генератор склада для квартала ткачей создаёт [сцену Blender](docs/art/city/cloth-warehouse.blend) и [GLB](assets/models/world/cloth_warehouse.glb). Общие детали берёт из [building_parts.py](tools/blender/building_parts.py). Кадры `docs/art/city/cloth-warehouse-*.png` перечислены в плане города. |
| `.agents/skills/airpg-art-style/` | Навык и утверждённые референсы для портретов, иконок и интерфейса AIRPG. Точка входа — [SKILL.md](.agents/skills/airpg-art-style/SKILL.md), подключение — через `AGENTS.md`. |

## Сохранения и локальные файлы

- Godot хранит данные игрока вне репозитория. Персонаж — `user://character.json`, инвентари — `user://inventories/`, сессии — `user://sessions/`. За инвентарь отвечает `scripts/items/inventory_persistence.gd`.
- `.codex/` и `.claude/` содержат локальные настройки и навыки. `.claude/worktrees/` — отдельные рабочие деревья Git. У каждого своя версия карты до объединения веток.
- `.git/`, `.godot/`, `__pycache__/` — служебные данные. `.uid` и `.import` — метаданные Godot. Пустые локальные каталоги редактора `export_templates/`, `feature_profiles/`, `script_templates/`, `text_editor_themes/` не содержат игровой логики.
