# Handoff — оставшиеся этапы

Статус на 2026-11-14: **436 предметов**, SRD-манифест **418 covered / 0 pending**.
Закрыты S1, S2, S3a (Elemental Gem), T1, T2, T3. Этот файл — точка входа для
следующей сессии: что осталось, в каком порядке делать и где смотреть код.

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
| Призывы-предметы | `data/items/source/*.json` | `staff_of_the_python`, `bag_of_tricks` (8 зверей), `elemental_gem` (4 элементаля) |
| Превращения | `scripts/transformations/*.gd`, `data/transformations/*.tres` | `TransformationProfile`, `TransformationCatalog`, `TransformationService` |
| Звери Polymorph | `scripts/transformations/beast_*.gd`, `data/beasts/*.tres` | `BeastProfile`, `BeastCatalog`, 4 зверя |
| Предметы превращений | `data/items/source/consumables.json`, `magic_items.json` | gaseous form, growth/diminution, wand/scroll of polymorph |
| Бой | `scripts/combat/combat_manager.gd` | очередь, AI-ходы призывов, конец боя |
| Состояние существа | `scripts/creatures/creature.gd` | HP/КД, статусы, `transform_id`/`transform_beast`/`transform_time`, снимок Polymorph |
| Игрок | `scripts/player.gd` | скорость/КД/размер/атака/визуал под превращением, запрет атак и способностей |

Проверки: `validate_data` (436 предметов, 418 covered), `CombatFlowSmoke`,
`SummonSmoke`, `TransformationSmoke`, `UiSmoke`, `AbilitySmoke`,
`profile_io_smoke` — все зелёные. Генераторы идемпотентны.

## 2. Оставшиеся батчи

### S3b. Figurine of Wondrous Power

SRD 5.2 содержит **9 отдельных фигурок**:

- Bronze Griffon — грифон, до 6 часов;
- Ebony Fly — гигантская муха, до 12 часов;
- Golden Lions — пара львов, до 1 часа;
- Ivory Goats — три козьих фигурки (traveling / travail / terror);
- Marble Elephant — слон, до 24 часов;
- Obsidian Steed — кошмар, до 24 часов;
- Onyx Dog — мастиф, до 6 часов;
- Serpentine Owl — гигантская сова, до 8 часов;
- Silver Raven — ворон, до 12 часов.

Рекомендуемый первый срез:

1. Добавить 9 предметов в `data/items/source/magic_items.json`
   (`category: "magic_item"`, `subcategory: "wondrous"`, без настройки).
2. Для каждой фигурки — свой `summon`-профиль с фиксированным статблоком
   (`random_table` не нужен: тип существа задан предметом).
3. Использовать `SummonService` без изменений. `max_active: 1`, кроме Golden
   Lions (`max_active: 2`).
4. Заряды/перезарядку смоделировать упрощённо: `charges_max: 1`,
   `recharge: "dawn"`; реальные кулдауны SRD — дни, отдельного поля пока нет.
5. Спецэффекты (10% непослушания Obsidian Steed, Animal Messenger у Silver
   Raven, рога Ivory Goats) описать в `description`, но не механизировать.
6. Добавить 9 id в `magic_items_wondrous` манифеста.
7. Расширить `SummonSmoke` или сделать `FigurineSmoke`: использование создаёт
   ровно одного/двух союзников, предмет не расходуется, длинный отдых
   возвращает заряд.

Ожидаемые счётчики: **445 предметов**, **427 covered**.

### S3c. Bag of Beans

Сложнее остальных: d100-таблица эффектов, из которых только часть — призывы.

Рекомендуемый подход:

1. Не пытаться закрыть все 100 строк. Сделать честный срез:
   - 3d4 боба (можно `charges_max: 9` или отдельный счётчик);
   - посадка/полив боба тратит заряд;
   - поддержать 3–4 исхода: росток тоадстулов (data-only), призыв триента
     через `SummonService`, костёр (data-only), гигантский бобовый стебель
     (data-only);
   - остальные строки — в `description` как «пока без механики».
2. Для d100 нужен небольшой `RandomEffectTable` (JSON → Resource) или
   отдельный обработчик в `ItemEffectResolver`. Не смешивать с
   `SummonProfile` — таблица не только про призывы.
3. Добавить `bag_of_beans` в манифест.
4. Тест: боб тратится, выпадает один из поддержанных исходов, данные
   валидируются.

Если нужен полный d100 — лучше делать после мастера мира: часть исходов
требует сцен, объектов и решений мастера.

### M1. Мастер мира — серверный фундамент

Это следующий крупный этап после контента. Сначала — **дизайн-решения**, потом
код. Используй `godot-grill`, чтобы зафиксировать:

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

После M1:

- команды `spawn`, `despawn`, `summon`, `transform`, `fight`, `endfight`,
  `teleport`, `give`, `say`;
- история команд и понятные ошибки;
- список существ/призывов/боя;
- возможно, простая панель мастера.

### M3. Нарратор / LLM

Только после M1–M2. Нужны:

- контекст сцены и состояние боя;
- безопасный слой команд (LLM предлагает команду, сервер валидирует);
- журнал решений и откат;
- никаких прямых мутаций состояния из текста.

## 3. Рекомендуемый порядок

1. **S3b Figurine of Wondrous Power** — 9 предметов, минимальные изменения кода.
2. **S3c Bag of Beans** — новый random-effect слой, если нужен полный d100;
   иначе оставить data-only и идти к мастеру.
3. **M1 World master foundation** — дизайн через `godot-grill`, затем серверный
   API и smoke.
4. **M2 Console/UI**.
5. **M3 Narration/LLM**.

Не смешивать контент и мастер в одном коммите.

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
| `scenes/Game.tscn` | `Summons`, `SummonSpawner`, `SummonService` |
| `tools/*Smoke.tscn` | headless-проверки |

## 6. Известные ограничения

- Summons: Bag of Tricks использует только серую таблицу; ручного командования
  нет; элементали не летают; CR не фильтруется; посох не ломается после смерти
  удава; короткий отдых призывы не снимает.
- Polymorph: зверь выбирается случайно; CR игнорируется; у монстров меняются
  HP/КД/скорость, но AI-атака остаётся прежней; смерть в форме зверя убивает
  персонажа; выбора зверя игроком нет.
- T2: длительность `reduce` — 1 час, в SRD 1d4 часа.
- UI: жезл/свиток Polymorph применяются к цели только в бою через выбор цели.
- Мультиплеер: тесты headless, без реального второго peer'а.
- Счётчики: 436 предметов, 418 covered; при добавлении фигурок/бобов обновить
  README, decision-doc и оба handoff-файла.

## 7. Критерий готовности следующей сессии

- Выбран один батч (S3b, S3c или M1) и не смешан с другими.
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
