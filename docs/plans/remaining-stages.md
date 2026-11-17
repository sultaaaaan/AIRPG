# Handoff — оставшиеся этапы

Актуальный handoff новой сессии: `docs/plans/2026-11-14-next-session.md`.
Видение игры и порядок крупных этапов: `docs/plans/2026-11-14-vision-roadmap.md`
(раздел 3 этого файла — историческая рекомендация, источник истины — roadmap).

Статус на 2026-11-17: **446 предметов**, SRD-манифест **428 covered / 0 pending**.
Закрыты S1, S2, S3a (Elemental Gem), S3b (Figurine of Wondrous Power),
S3c (Bag of Beans), T1, T2, T3. Идёт механизация data-only предметов:
батчи D1–D4b закрыты (включая воду, лазание, день/ночь и тёмное зрение),
D5–D7 закрыты частично (детекция, защита брони, реакции, спасброски от
заклинаний, высокоуровневые предметы), D8 закрыт (регенерация, анимированный
щит, танцующий меч), D9a закрыт (навыки, смерть), R1 закрыт (дальний бой и
дальнобойные заклинания); остальные батчи и список предметов — в
`docs/plans/data-only-item-effects.md`. Этапы B–G закрыты, прокачка обучения
закрыта 2026-11-15, D9b–D10c закрыты 2026-11-17 (физические предметы, еда,
послания, восприятие, защита разума, языки, маскировка, все артефакты и
последние data-only предметы).
Этап H (mobile) вычеркнут из плана. Этот файл — точка входа для следующей
сессии: что осталось, в каком порядке делать и где смотреть код.

## Быстрый старт новой сессии

1. Прочитай этот файл, затем `docs/decisions/2026-11-10-item-system.md` и
   `docs/plans/summons-and-transformations.md`.
2. Прогони базу:
   ```powershell
   & 'H:\Godot\Godot_v4.7.2-stable_win64.exe\Godot_v4.7.2-stable_win64_console.exe' `
     --headless --path . --script res://tools/validate_data.gd

   & 'H:\Godot\Godot_v4.7.2-stable_win64.exe\Godot_v4.7.2-stable_win64_console.exe' `
     --headless --path . res://tools/CombatFlowSmoke.tscn

   & 'H:\Godot\Godot_v4.7.2-stable_win64.exe\Godot_v4.7.2-stable_win64_console.exe' `
     --headless --path . res://tools/SummonSmoke.tscn

   & 'H:\Godot\Godot_v4.7.2-stable_win64.exe\Godot_v4.7.2-stable_win64_console.exe' `
     --headless --path . res://tools/TransformationSmoke.tscn
   ```
3. Выбери следующий батч из раздела 3. Один батч — один коммит.
4. После каждого батча: генераторы → `validate_data` → smoke-тесты → коммит.

## 1. Что уже работает

| Подсистема | Где | Что важно |
|---|---|---|
| Призывы | `scripts/summons/*.gd`, `scenes/summons/SummonedBeast.tscn` | `SummonProfile`, `SummonService`, `SummonedCreature`, `Game/SummonSpawner` |
| Призывы-предметы | `data/items/source/*.json` | `staff_of_the_python`, `bag_of_tricks` (8 зверей), `elemental_gem` (4 элементаля), 9 фигурок, `bag_of_beans` |
| Превращения | `scripts/transformations/*.gd`, `data/transformations/*.tres` | `TransformationProfile`, `TransformationCatalog`, `TransformationService` |
| Звери Polymorph | `scripts/transformations/beast_*.gd`, `data/beasts/*.tres` | `BeastProfile`, `BeastCatalog`, 4 зверя |
| Предметы превращений | `data/items/source/consumables.json`, `magic_items.json` | gaseous form, growth/diminution, wand/scroll of polymorph |
| Бой | `scripts/combat/combat_manager.gd` | очередь, AI-ходы призывов, конец боя |
| Состояние существа | `scripts/creatures/creature.gd` | HP/КД, статусы, `transform_id`/`transform_beast`/`transform_time`, снимок Polymorph |
| Игрок | `scripts/player.gd` | скорость/КД/размер/атака/визуал под превращением, запрет атак и способностей, дальний бой |
| Способности | `scripts/abilities/*.gd`, `data/abilities/*.tres` | 10 способностей, включая дальнобойные Fire Bolt, Eldritch Blast, Magic Missile |
| Прокачка | `scripts/character/learning.gd`, `scripts/ui/level_up_panel.gd` | Стартовый набор 1 уровня + 2 выбора за уровень; серверная валидация; см. `docs/decisions/2026-11-15-ability-spell-progression.md` |
| Физические предметы | `scripts/items/item_effect_resolver.gd`, `scripts/game.gd`, `scripts/world/loot_chest.gd`, `scripts/ui/sending_stone_panel.gd` | Верёвка, графин воды, стержень, жезл секретов, еда и камни посланий; `D9bSmoke`, `D9b2Smoke`; см. `docs/decisions/2026-11-17-*.md` |
| Восприятие и разум | `scripts/world/visibility_service.gd`, `scripts/player.gd`, `scripts/items/magic_profile.gd` | Рентген, фонарь проявления, ясновидение, защита от прорицания, языки и маскировка; `D9cSmoke`, `D9c2Smoke`; см. `docs/decisions/2026-11-17-perception-mind.md` и `...-languages-disguise.md` |
| Артефакты | `data/items/source/magic_items.json`, `scripts/items/item_effect_resolver.gd`, `scripts/ui/spell_storing_panel.gd`, `scripts/world/sphere_of_annihilation.gd` | Жезлы, кольца, посох, драконий шар, колода, хранение заклинаний, телекинез, убежище, талисманы и сфера; `D10aSmoke`, `D10bSmoke`; см. `docs/decisions/2026-11-17-artifacts-a.md` и `...-artifacts-b.md` |
| Последние data-only | `scripts/player.gd`, `scripts/items/item_instance.gd`, `scripts/items/magic_profile.gd` | Поглощение заклинаний, клятвенный лук, боеприпас убийства, доспех эфирности; `D10cSmoke`; см. `docs/decisions/2026-11-17-remaining-data-items.md` |
| Тестовая арена | `scenes/Game.tscn`, `scenes/TrainingDummy.tscn` | манекен 60 HP / КД 13 с респавном через 3 с; HUD-кнопка «Повысить уровень» |

Проверки: `validate_data` (446 предметов, 428 covered), `CombatFlowSmoke`,
`SummonSmoke`, `FigurineSmoke`, `BagOfBeansSmoke`, `D9bSmoke`, `D9b2Smoke`,
`D9cSmoke`, `D9c2Smoke`, `D10aSmoke`, `D10bSmoke`, `D10cSmoke`, `TestArenaSmoke`, `TransformationSmoke`,
`UiSmoke`, `AbilitySmoke`, `profile_io_smoke` — все зелёные. Генераторы
идемпотентны.

## 2. Батчи: закрытые и оставшиеся

### Прокачка обучения — ✅ закрыто 2026-11-15

Классовые способности и заклинания больше не выдаются автоматически: на
1 уровне персонаж получает способности с `min_level <= 1`, все заговоры и
первые два заклинания 1 круга; каждый уровень после 1-го даёт 2 выбора на
новые способности/заклинания. Подготовка заклинаний удалена.

- Правила и валидация: `scripts/character/learning.gd`
  (`pick_allowance`, `starter_ability_ids`, `starter_spell_ids`,
  `validate`, миграция старых payload через `learning_bonus`).
- Хранение: `learn_abilities`, `learn_spells`, `learning_bonus` в payload;
  переживает RPC, сейв сессии и `user://character.json`.
- UI: секция «Обучение» в `LevelUpPanel`, отмена только свежих выборов;
  `SpellPanel` показывает изученные заклинания и выбор круга ячейки.
- Сервер не доверяет клиенту: `learning_bonus` берётся из сохранённого
  персонажа, `Learning.validate` перепроверяет каждый выбор.
- Проверки: `AbilitySmoke`, `SpellSmoke`, `SessionSaveSmoke`, `validate_data`.
- Решения: `docs/decisions/2026-11-15-ability-spell-progression.md`.

Ограничения: нет ресспека, рангов и отдельных таблиц known по классам;
доступность ограничена максимальным кругом класса.

### D9b. Физические объекты, еда и связь — ✅ закрыто 2026-11-17

D9b:

- `rope_of_climbing` — эффект `climb` (лазание со скоростью ходьбы, 1 час).
- `decanter_of_endless_water` — эффект `create_water`: `Game.spawn_water_volume`
  создаёт `WaterVolume` 15×10×15 футов; `PlayerCharacter` уже умеет плавать.
- `immovable_rod` — эффект `immovable_rod`: `Game.toggle_immovable_rod`
  фиксирует/освобождает `StaticBody3D` в воздухе; на стержень можно встать.
- `wand_of_secrets` — эффект `detect_secret` за 1 заряд раскрывает скрытые
  объекты в 60 фт; `LootChest.hidden`/`reveal`, группа `secret_objects`,
  скрытый сундук `SecretCache` в `Game.tscn`.

D9b2:

- `bead_of_nourishment` и `rations` — эффект `nourish`: +1 день провизии
  (`PlayerCharacter.food_days`, 0–7). Длинный отдых тратит день и без еды
  недоступен (`no_food`); `food_days` сохраняется в сейве.
- `sending_stones` — 1 заряд до рассвета; `SendingStonePanel` открывает окно
  с историей, сервер рассылает текст до 280 символов всем игрокам. В бою
  камни не работают; история сообщений не сохраняется.

Проверки: `_smoke_physical_item_objects` в `validate_data`, `D9bSmoke`,
`D9b2Smoke`, `SessionSaveSmoke` (дни провизии).

Ограничения: вода и стержень не сохраняются в сейве; у воды нет течения и
глубины; у стержня нет предела веса; жезл не видит скрытые двери и ловушки;
голод вне длинного отдыха не моделируется; у камней нет парности, дальности
и ответа.

### D9c. Восприятие и защита разума — ✅ закрыто 2026-11-17

- `ring_of_x_ray_vision` — эффект `x_ray_vision`: существа сквозь стены в 30 фт
  на 1 минуту; без спасброска и истощения.
- `lantern_of_revealing` — эффект `reveal_invisible`: невидимые в 30 фт на час;
  без масла и яркого света.
- `potion_of_clairvoyance` — эффект `clairvoyance`: обзор +60 фт на 10 минут;
  сенсор в другой точке не моделируется.
- `ring_of_mind_shielding`, `amulet_of_proof...` — `divination_blocked`:
  `detect_magic` не видит магию носителя; чтение мыслей/наблюдение/поиск
  местоположения не моделируются.
- `VisibilityService` учитывает рентген, ауру проявления и бонус обзора;
  `D9cSmoke`.

D9c2:

- `helm_of_comprehending_languages` — `magic.comprehend_languages`: понимает все
  языки в диалогах. У `DialogueDefinition` появилось поле `language`; новый NPC
  `ElvenWanderer` говорит на эльфийском.
- `hat_of_disguise` — `magic.disguise_self`: имя персонажа становится
  «Неизвестный», включая 3D-подпись. Внешность не моделируется.
- Проверки: `D9c2Smoke`.

Ограничения: языки важны только в диалогах, письменные тексты и проверки языков
не моделируются; маскировка не меняет внешность и не даёт приватного имени.
Таймеры эффектов не показываются в HUD.

### S3b. Figurine of Wondrous Power — ✅ закрыто

9 фигурок добавлены в `magic_items.json` и `magic_items_wondrous`; каждая —
`magic_item` / `wondrous`, без настройки, с фиксированным `summon.stats`:

- Bronze Griffon — 6 ч, HP 59, КД 12;
- Ebony Fly — 12 ч, HP 19, КД 11;
- Golden Lions — 1 ч, пара львов (HP 26, КД 12);
- Ivory Goats — 3 ч, боевая форма «козёл ужаса» (HP 39, КД 11);
- Marble Elephant — 24 ч, HP 76, КД 12;
- Obsidian Steed — 24 ч, HP 68, КД 13;
- Onyx Dog — 6 ч, HP 5, КД 12;
- Serpentine Owl — 8 ч, HP 19, КД 12;
- Silver Raven — 12 ч, HP 1, КД 12.

Решения реализации:

- `SummonProfile.spawn_count` (по умолчанию 1) задаёт число существ за одно
  использование; у Golden Lions — 2, `max_active: 2`. `SummonService` не менялся:
  игрок вызывает `request_summon` нужное число раз, а при частичном отказе
  откатывает уже созданных союзников.
- Заряды упрощены до SRD-«до следующего рассвета»: `charges_max: 1`,
  `recharge: "dawn"`, `use.charges_cost: 1`, `consumes: false`. Реальные
  кулдауны SRD в днях записаны в `description`, но не механизированы.
- Ivory Goats: в SRD три формы (travelling / travail / terror), но выбор формы
  игроком пока не моделируется. Механизирована только боевая форма; остальные
  описаны в `description`.
- Полёт не моделируется: грифон, муха, сова и ворон двигаются по земле со
  скоростью полёта. Спецэффекты (10% непослушания Obsidian Steed, Animal
  Messenger у Silver Raven, чутьё Onyx Dog) — только в `description`.
- Проверка: `FigurineSmoke` — переиспользование, один заряд, пара львов,
  лимит `max_active`, возврат заряда длинным отдыхом; `validate_data` проверяет
  все 9 статблоков и конфигурацию зарядов.

### S3c. Bag of Beans — ✅ закрыто

- `bag_of_beans`: 9 зарядов (`charges_max: 9`, `recharge: "none"`), посадка
  только на земле (`use.requires_ground`). Бобы — конечный ресурс, отдых их не
  восстанавливает.
- `RandomEffectTable` / `RandomEffectEntry` — новый data-слой, встроенный в
  `ItemDefinition.random_effect`; 12 строк SRD покрывают 1–100, диапазоны
  проверяются на пересечения.
- Механизирован триент (11–20) через `SummonService`: 138 HP, КД 16, 3d6+4,
  бессрочный союзник, `max_active: 1`. Остальные исходы сообщаются текстом.
- `BagOfBeansSmoke`: боб тратится, триент создаётся, data-only исход
  возвращает текст, в воздухе посадка запрещена, длинный отдых бобы не
  восстанавливает.
- Полный d100 с объектами, сценами и спасбросками — после мастера мира.

### M1. Мастер мира — серверный фундамент

**Закрыт 2026-11-14.** Код: `scripts/master/`, сцена: `Game.tscn`
(`MasterSpawner`, `MasterSpawns`, `WorldMasterService`), smoke:
`tools/WorldMasterSmoke.tscn`, решения:
`docs/decisions/2026-11-14-world-master-m1.md`. Команды: `spawn`, `despawn`,
`possess`, `release`, `attack`, `teleport`, `give`, `fight`, `endfight`,
`note`, `list`, `help`.

| Вопрос | Рекомендация |
|---|---|
| Кто такой мастер сейчас? | Серверный API + консоль/команды; LLM-нарратор позже |
| Кто авторитетен? | Только сервер; клиенты шлют запросы |
| Первый срез | `WorldMasterService`: spawn/despawn, summon, transform, start/end combat, teleport, give item |
| UI | Отладочная консоль команд, не полноценный DM-экран |
| Права | peer 1 / host |
| Сохранение | нет в первом срезе |
| Сцены | не редактировать в M1, только существа и бой |

Предлагаемые файлы:

- `scripts/master/world_master_service.gd` — серверные операции;
- `scripts/master/master_command.gd` — разбор команд;
- `tools/WorldMasterSmoke.tscn` — проверка прав, спавна, призыва, превращения,
  старта/конца боя и ошибок;
- `docs/decisions/<date>-world-master.md` — зафиксированные решения.

Сервис должен переиспользовать:

- `SummonService.request_summon(...)` / `despawn_for_owner(...)`;
- `TransformationService.apply(...)` / `remove(...)`;
- `CombatManager.start_combat(...)` / `end_combat()`;
- `ItemDatabase`, `BeastCatalog`, `TransformationCatalog`;
- `Game.spawn_dropped_item(...)` и `Game/Players`/`Game/Summons`.

Критерий M1: команда мастера создаёт существо, запускает бой, накладывает
превращение и убирает существо; клиент не может вызвать мастерские операции
напрямую; smoke зелёный.

### M2. Мастер мира — консоль и сцена

**Закрыто 2026-11-14 этапом C:** `MasterPanel` — палитра спавна, инспектор,
панель боя, заметки и лог; команды при этом остаются доступны через
`WorldMasterService`.

- команды `spawn`, `despawn`, `summon`, `transform`, `fight`, `endfight`,
  `teleport`, `give`, `say`;
- история команд и понятные ошибки;
- список существ/призывов/боя;
- возможно, простая панель мастера.

### D10. Артефакты — ✅ закрыто (D10a/D10b)

D10a:

- Три `wand_of_the_war_mage_plus_*` — бонус `spell_attack` к атакам
  заклинаниями.
- `ring_of_shooting_stars` — 4d6 огня за 2 заряда.
- `ring_of_elemental_command` — сопротивление огню (вариант огня).
- `ring_of_three_wishes` — ограниченное «Желание» из четырёх исходов.
- `staff_of_swarming_insects` — пара гигантских ос на час за 4 заряда.
- `dragon_orb` — дракон-союзник на час за 1 заряд.
- `mysterious_deck` — d20 с механизированными и текстовыми картами.
- `D10aSmoke` + `_smoke_artifacts`.

D10b:

- `ring_of_spell_storing` — до 5 уровней, `stored_spells` и
  `SpellStoringPanel`; вложение тратит ячейку, сотворение — нет.
- `ring_of_telekinesis` — толчок на 30 фт, спасбросок Силы СЛ 15.
- `rod_of_security` — длинный отдых без еды и лагеря, одна заряда.
- `talisman_of_pure_good` / `talisman_of_ultimate_evil` — +2 к атакам
  заклинаниями и `destroy` со спасброском Ловкости СЛ 20.
- `sphere_of_annihilation` + `talisman_of_the_sphere` — серверный объект
  сферы, 8d10 силой, проверка Интеллекта (Магия) СЛ 25, преимущество и
  дополнительная дистанция талисмана.
- `D10bSmoke`; решения — `docs/decisions/2026-11-17-artifacts-b.md`.

Ограничения: кольцо вне боя и только для заклинаний носителя; телекинез
двигает только существ; убежище без отдельной сцены; мировоззрение не
моделируется; сфера не сохраняется и не разрушает рельеф.

D10c (последние data-only):

- `rod_of_absorption` — уровни поглощённых заклинаний и временная ячейка за
  2 уровня запаса; реакция на необластные заклинания.
- `oathbow` — заклятый враг, преимущество, +3d6 и помеха другому оружию.
- `ammunition_of_slaying` — вариант против драконов, +6d10 силой.
- `plate_armor_of_etherealness` — 10 минут эфирности без атак и урона.
- `D10cSmoke`; решения — `docs/decisions/2026-11-17-remaining-data-items.md`.

Ограничения D10c: стержень не передаётся и не даёт выбрать круг; клятва не
ждёт рассвета и не сохраняется; боеприпас только против драконов; эфирность
не проходит сквозь стены.

### M3. Нарратор / LLM

Только после M1–M2. Нужны:

- контекст сцены и состояние боя;
- безопасный слой команд (LLM предлагает команду, сервер валидирует);
- журнал решений и откат;
- никаких прямых мутаций состояния из текста.

## 3. Рекомендуемый порядок

1. ~~**D10b — остальные артефакты.**~~ **Закрыт 2026-11-17.**
2. ~~**Четыре оставшихся data-only предмета.**~~ **D10c закрыт 2026-11-17.**
3. **I — LLM-помощник** (опционально, вне v1.0).

~~**H — mobile / touch**~~ — вычеркнут из текущего плана: не делать, пока не
будет отдельного решения.

Этапы B–G и прокачка обучения закрыты; M2/M3 закрыты как C и будущий I
соответственно. Не смешивать контент и мастер в одном коммите.

## 4. Команды

```powershell
# Генераторы
& 'H:\Godot\Godot_v4.7.2-stable_win64.exe\Godot_v4.7.2-stable_win64_console.exe' `
  --headless --path . --script res://tools/generate_item_data.gd

& 'H:\Godot\Godot_v4.7.2-stable_win64.exe\Godot_v4.7.2-stable_win64_console.exe' `
  --headless --path . --script res://tools/generate_transformation_data.gd

& 'H:\Godot\Godot_v4.7.2-stable_win64.exe\Godot_v4.7.2-stable_win64_console.exe' `
  --headless --path . --script res://tools/generate_beast_data.gd

# Валидатор и smoke
& 'H:\Godot\Godot_v4.7.2-stable_win64.exe\Godot_v4.7.2-stable_win64_console.exe' `
  --headless --path . --script res://tools/validate_data.gd

& 'H:\Godot\Godot_v4.7.2-stable_win64.exe\Godot_v4.7.2-stable_win64_console.exe' `
  --headless --path . res://tools/CombatFlowSmoke.tscn

& 'H:\Godot\Godot_v4.7.2-stable_win64.exe\Godot_v4.7.2-stable_win64_console.exe' `
  --headless --path . res://tools/SummonSmoke.tscn

& 'H:\Godot\Godot_v4.7.2-stable_win64.exe\Godot_v4.7.2-stable_win64_console.exe' `
  --headless --path . res://tools/FigurineSmoke.tscn

& 'H:\Godot\Godot_v4.7.2-stable_win64.exe\Godot_v4.7.2-stable_win64_console.exe' `
  --headless --path . res://tools/BagOfBeansSmoke.tscn

& 'H:\Godot\Godot_v4.7.2-stable_win64.exe\Godot_v4.7.2-stable_win64_console.exe' `
  --headless --path . res://tools/D9bSmoke.tscn

& 'H:\Godot\Godot_v4.7.2-stable_win64.exe\Godot_v4.7.2-stable_win64_console.exe' `
  --headless --path . res://tools/D9b2Smoke.tscn

& 'H:\Godot\Godot_v4.7.2-stable_win64.exe\Godot_v4.7.2-stable_win64_console.exe' `
  --headless --path . res://tools/D9cSmoke.tscn

& 'H:\Godot\Godot_v4.7.2-stable_win64.exe\Godot_v4.7.2-stable_win64_console.exe' `
  --headless --path . res://tools/D9c2Smoke.tscn

& 'H:\Godot\Godot_v4.7.2-stable_win64.exe\Godot_v4.7.2-stable_win64_console.exe' `
  --headless --path . res://tools/D10aSmoke.tscn

& 'H:\Godot\Godot_v4.7.2-stable_win64.exe\Godot_v4.7.2-stable_win64_console.exe' `
  --headless --path . res://tools/D10bSmoke.tscn

& 'H:\Godot\Godot_v4.7.2-stable_win64.exe\Godot_v4.7.2-stable_win64_console.exe' `
  --headless --path . res://tools/D10cSmoke.tscn

& 'H:\Godot\Godot_v4.7.2-stable_win64.exe\Godot_v4.7.2-stable_win64_console.exe' `
  --headless --path . res://tools/TestArenaSmoke.tscn

& 'H:\Godot\Godot_v4.7.2-stable_win64.exe\Godot_v4.7.2-stable_win64_console.exe' `
  --headless --path . res://tools/TransformationSmoke.tscn

& 'H:\Godot\Godot_v4.7.2-stable_win64.exe\Godot_v4.7.2-stable_win64_console.exe' `
  --headless --path . res://tools/UiSmoke.tscn

& 'H:\Godot\Godot_v4.7.2-stable_win64.exe\Godot_v4.7.2-stable_win64_console.exe' `
  --headless --path . res://tools/AbilitySmoke.tscn

& 'H:\Godot\Godot_v4.7.2-stable_win64.exe\Godot_v4.7.2-stable_win64_console.exe' `
  --headless --path . --script res://tools/profile_io_smoke.gd
```

Проверка идемпотентности:

```powershell
$before = (Get-ChildItem data/items,data/transformations,data/beasts -Filter *.tres |
  Sort-Object FullName | ForEach-Object { (Get-FileHash $_.FullName -Algorithm SHA256).Hash }) -join ","
# повторно запустить три генератора
$after = (Get-ChildItem data/items,data/transformations,data/beasts -Filter *.tres |
  Sort-Object FullName | ForEach-Object { (Get-FileHash $_.FullName -Algorithm SHA256).Hash }) -join ","
if ($before -eq $after) { "IDEMPOTENT" } else { "CHANGED" }
```

## 5. Где что лежит

| Путь | Назначение |
|---|---|
| `data/items/source/magic_items.json` | магические предметы, включая призывы |
| `data/items/source/consumables.json` | зелья и свитки |
| `data/items/srd_manifest.json` | покрытие SRD, счётчики covered |
| `data/transformations/source/transformations.json` | профили превращений |
| `data/beasts/source/beasts.json` | звери для Polymorph |
| `scripts/summons/` | SummonService и SummonedCreature |
| `scripts/transformations/` | TransformationService, каталоги, BeastProfile |
| `scripts/items/item_effect_resolver.gd` | эффекты `summon`/`transform` |
| `scripts/player.gd` | статы/атака/визуал игрока под превращением |
| `scripts/creatures/creature.gd` | состояние превращения и снимок Polymorph |
| `scripts/combat/combat_manager.gd` | бой, очередь, проверка атак |
| `scenes/Game.tscn` | `Summons`, `SummonSpawner`, `SummonService`, `TrainingDummy` |
| `scenes/TrainingDummy.tscn` | пассивная мишень для тестовой арены |
| `tools/*Smoke.tscn` | headless-проверки |

## 6. Известные ограничения

- Summons: Bag of Tricks использует только серую таблицу; ручного командования
  нет; CR не фильтруется; посох не ломается после смерти удава; короткий отдых
  призывы не снимает. Летающие призывы парят на фиксированной высоте и не
  учитывают вертикальную дистанцию при атаке.
- Polymorph: зверь выбирается случайно; CR игнорируется; у монстров меняются
  HP/КД/скорость, но AI-атака остаётся прежней; смерть в форме зверя убивает
  персонажа; выбора зверя игроком нет.
- T2: длительность `reduce` — 1 час, в SRD 1d4 часа.
- UI: жезл/свиток Polymorph применяются к цели только в бою через выбор цели.
- Мультиплеер: тесты headless, без реального второго peer'а.
- D9b: вода из графина и неподвижный стержень не сохраняются в сейве сессии;
  у воды нет течения и глубины; у стержня нет предела веса; жезл секретов
  раскрывает только скрытые сундуки.
- D9b2: голод моделируется только через дни провизии и длинный отдых; у камней
  посланий нет парности, дальности и ответа, история сообщений не сохраняется,
  в бою камни не работают.
- D10a: у жезлов нет игнорирования укрытия; кольцо стихий — только огонь;
  «Желание» ограничено четырьмя исходами; у посоха нет облака насекомых;
  драконий шар только призывает дракона; у колоды механизирована часть карт.
- Счётчики: 446 предметов, 428 covered; при добавлении контента обновить
  README, decision-doc и оба handoff-файла.
- Bag of Beans: из d100 механизирован только триент; остальные исходы —
  текст без объектов, сцен, спасбросков и визуала. Задержка «через минуту» и
  случайные 3d4 заменены мгновенным эффектом и фиксированными 9 зарядами.
- Фигурки: реальные кулдауны в днях и спецэффекты не механизированы;
  у Ivory Goats поддержана только боевая форма terror; выбор формы/варианта
  игроком отсутствует; Golden Lions создают пару одним использованием.
  Летающие фигурки (грифон, муха, сова, ворон, кошмар) парят над землёй,
  наземные (львы, козёл, слон, пёс) остаются на земле.

## 7. Критерий готовности следующей сессии

- Выбран один батч (M1) и не смешан с другими.
- Данные сгенерированы, `validate_data` зелёный.
- Новый smoke (или расширенный существующий) проверяет вертикальный срез.
- Все старые smoke-тесты зелёные.
- Генераторы идемпотентны.
- Счётчики в README и docs обновлены.
- Один батч — один коммит.

## 8. Ссылки

- `docs/plans/summons-and-transformations.md` — история S1–S2 и T1–T3,
  детали профилей и ограничений.
- `docs/plans/remaining-magic-items.md` — правила батчей предметов и SRD.
- `docs/decisions/2026-11-10-item-system.md` — архитектура предметов.
- `README.md` — команды, структура, текущие ограничения.
