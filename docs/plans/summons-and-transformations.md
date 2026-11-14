# Handoff — summons and transformations

Статус на 2026-11-14: предметы SRD закрыты (**446 определений, 428 covered,
0 pending**), текущая `Game.tscn` — тестовый полигон механик. Скелет на спавне
убран; `CombatFlowSmoke` создаёт его сам. **S1, S2, S3a, S3b, S3c, T1, T2 и T3
закрыты**: `staff_of_the_python`, `bag_of_tricks`, `elemental_gem`, девять
фигурок и сумка бобов создают союзников через `SummonService`, зелья дают
газообразную форму/рост/уменьшение, жезл и свиток — полный Polymorph.

Оставшиеся этапы — в `docs/plans/remaining-stages.md`.

Проект — приключенческая RPG с мастером мира и игроками. Мастер пока не
реализуется: сначала доводятся механики. Поэтому призывы и превращения стоит
делать серверными сервисами, которые позже сможет использовать и мастер.

Этот файл — точка входа для следующей сессии. Две крупные подсистемы:
**призывы** и **превращения**. Их не надо делать одним заходом. Рекомендуемый
порядок — снизу вверх: сначала призывы, потом превращения.

## С чего начать новую сессию

1. Прочитай этот файл.
2. Прогони `validate_data.gd`, `CombatFlowSmoke`, `SummonSmoke` и
   `TransformationSmoke` — убедись, что база зелёная.
3. Все батчи S1–S2 и T1–T3 закрыты; следующая крупная задача — мастер мира и
   использование этих сервисов снаружи предметов.
4. Один батч — один коммит. После каждого батча — генератор, валидатор, smoke.

---

## 1. Что уже есть

| Слой | Файл | Что важно |
|---|---|---|
| Базовое существо | `scripts/creatures/creature.gd` | HP, КД, фракции, статусы, таргетинг, ходы, синхронизация статусов |
| Игрок | `scripts/player.gd` | Ввод, инвентарь, экипировка, атака, способности, полёт, использование предметов |
| Скелет | `scripts/world/undead_skeleton.gd` | Пример AI-существа: seek/flee, атака, смерть, лут |
| Бой | `scripts/combat/combat_manager.gd` | Инициатива, очередь, ходы, конец боя, синхронизация |
| Эффекты предметов | `scripts/items/item_effect_resolver.gd` | `heal`, `damage`, `condition`, `flight`, `temp_hp`, `invulnerability`, `haste`, `strength_override`, `spell` |
| Схема предмета | `scripts/items/item_definition.gd`, `magic_profile.gd` | Профили оружия/брони/использования/магии, сопротивления, бонусный урон, пассивные свойства |
| Генератор | `tools/generate_item_data.gd` | JSON → `data/items/*.tres` |
| Валидатор | `tools/validate_data.gd` | Данные + smoke-тесты |
| Тестовая сцена | `scenes/Game.tscn` | Полигон: игрок, сундуки, предметы, торговец, HUD |
| Спавн игроков | `Game/MultiplayerSpawner` → `Game/Players` | Сетевой спавн игроков |
| Призывы | `scripts/summons/*.gd`, `scenes/summons/SummonedBeast.tscn` | `SummonProfile`, `SummonService`, `SummonedCreature`, `Game/SummonSpawner` |
| Превращения | `scripts/transformations/*.gd`, `data/transformations/*.tres` | `TransformationProfile`, `TransformationCatalog`, `TransformationService` |

### Что уже поддерживают предметы

- числовые бонусы `ac`, `attack`, `damage`, `saving_throws`, `ability`;
- `set`-бонусы характеристик;
- сопротивления типам урона;
- `invisible`, `charmed`, `poisoned`, `restrained`, `paralyzed`, `stunned`;
- `flight`, `temp_hp`, `invulnerability`, `haste`, `strength_override`;
- `spell`-алиасы через `SpellEffectCatalog`;
- бонусные кости оружия;
- пассивные `immunities`, `attacker_disadvantage`, `initiative_advantage`;
- призыв союзников через `summon`-профиль: `staff_of_the_python`, `bag_of_tricks`,
  девять фигурок и триент из `bag_of_beans`;
- случайные таблицы предметов через `RandomEffectTable`: `bag_of_beans` бросает
  d100 и разрешает исходы текстом, эффектами или призывом;
- врождённый полёт призывов через `Creature.innate_fly_speed_ft` и
  `fly_speed_ft` в статблоке: фигурки и воздушный элементаль парят над землёй.

### Чего ещё нет

- ручного управления призывами игроком;
- полной механики остальных исходов Bag of Beans;
- полноценного мастера мира (это позже, после механик).

---

## 2. Призывы — рекомендуемая подсистема

### 2.1. Что хотим получить

Серверный сервис, который по использованию предмета создаёт существо-союзника,
держит его ограниченное время, добавляет в бой и корректно удаляет.

Первый вертикальный срез:

1. Игрок использует `staff_of_the_python`.
2. На сервере появляется гигантский удав рядом с игроком.
3. Удав — союзник игрока, ходит в бою, атакует ближайшего врага.
4. Через час (или при смерти) удав исчезает.
5. Пока удав жив, посох нельзя использовать повторно.
6. В мультиплеере удав виден всем.

### 2.2. Данные

Не хранить статы призыва в `ItemDefinition` целиком. Лучше отдельный
`SummonProfile` (Resource) или словарь `"summon"` в JSON, который генератор
превращает в ресурс.

Минимальный профиль:

```json
"summon": {
  "scene": "res://scenes/summons/SummonedBeast.tscn",
  "display_name": "Гигантский удав",
  "duration_sec": 3600,
  "max_active": 1,
  "faction": "players",
  "controllable": false,
  "despawn_on_death": true,
  "stats": {
    "max_hp": 60,
    "armor_class": 12,
    "speed_ft": 30,
    "attack_bonus": 6,
    "damage_dice": "2d6",
    "damage_bonus": 4,
    "damage_type": "piercing",
    "reach_ft": 5
  }
}
```

Для `bag_of_tricks` нужен ещё список вариантов:

```json
"summon": {
  "scene": "res://scenes/summons/SummonedBeast.tscn",
  "duration_sec": 3600,
  "max_active": 1,
  "random_table": [
    { "name": "Ласка", "max_hp": 9, "armor_class": 13, "damage_dice": "1d4", "damage_bonus": 2 },
    { "name": "Гигантская крыса", "max_hp": 7, "armor_class": 12, "damage_dice": "1d4", "damage_bonus": 2 }
  ]
}
```

Для первого прохода достаточно сцены-заглушки `SummonedBeast.tscn` с
`MeshInstance3D` + `CollisionShape3D` + `Label3D`, которая получает статы из
профиля. Уникальные модели/сцены — позже.

### 2.3. Новые классы и файлы

| Файл | Назначение |
|---|---|
| `scripts/summons/summon_profile.gd` | `Resource`: сцена, длительность, лимит, статы, таблица вариантов |
| `scripts/summons/summon_service.gd` | Серверный сервис: создать/удалить призыв, лимиты, владелец |
| `scripts/summons/summoned_creature.gd` | `extends Creature`: владелец, таймер, AI, смерть, деспавн |
| `scenes/summons/SummonedBeast.tscn` | Универсальная сцена призыва |
| `Game/Summons` | Новый `Node3D`-контейнер в `Game.tscn` |
| `SummonSpawner` | `MultiplayerSpawner` с `spawn_path = ../Summons` |

`SummonService` лучше сделать узлом в `Game.tscn` или автозагрузкой. Для
тестовой сцены достаточно узла `Game/SummonService`, чтобы не плодить глобальное
состояние.

S1 реализован именно так: `ItemDefinition.summon` хранит `SummonProfile`,
`PlayerCharacter._use_summon_item()` находит сервис по группе
`summon_service`, а `Game/SummonSpawner` реплицирует `SummonedBeast.tscn`
в `Game/Summons`. Проверка — `tools/SummonSmoke.tscn`.

### 2.4. Мультиплеер

Игроки уже спавнятся через `MultiplayerSpawner` под `Game/Players`. Для призывов
нужен второй спавнер:

- `Game/Summons` — контейнер;
- `Game/SummonSpawner` — `MultiplayerSpawner`, `spawn_path = NodePath("../Summons")`;
- на сервере `SummonService` вызывает `summon_spawner.spawn(payload)` или
  `spawn_function`;
- `spawn_function` инстанцирует `SummonedBeast.tscn`, применяет payload
  (имя, статы, владелец, длительность) и возвращает узел;
- клиенты получают только визуал/статы; сервер остаётся авторитетным.

Если `MultiplayerSpawner` окажется неудобен, альтернатива — обычный
`SummonService.spawn` + `rpc` создания на клиентах. Но тогда придётся вручную
следить за поздним подключением. Спавнер предпочтительнее.

### 2.5. Поведение в бою

`SummonedCreature.take_combat_turn(_combat)`:

1. Если владелец мёртв/исчез — деспавн.
2. Найти ближайшего врага владельца (или любого враждебного к фракции игроков).
3. Если враг в радиусе атаки — ударить.
4. Иначе — подойти (seek) и ударить, если хватает движения.
5. Конец хода.

Первый проход — авто-AI. Команды игрока (указать цель, «атакуй/стой») — потом.
Важно: призыв должен попадать в `creatures` группу и в очередь `CombatManager`,
иначе он не будет ходить.

### 2.6. Жизненный цикл

- `duration_sec` — серверный таймер; по истечении деспавн.
- Смерть призыва — деспавн, без лута и опыта.
- Владелец умер/вышел — призыв деспавнится.
- Длинный отдых — призывы снимаются, заряды «на рассвете» восстанавливаются
  (реализовано в S2).
- `max_active` — на владельца/предмет; у посоха — 1, у сумки — 3.
- Для `staff_of_the_python`: пока призыв жив, предмет нельзя использовать.
  Поломка/обезмагичивание посоха после смерти удава в S1 **не реализованы** —
  посох снова доступен, когда призыв исчез.

### 2.7. Предметы для батча

Уже есть в данных и реализовано:

- `staff_of_the_python` — один удав на 1 час, блокирует повторное использование.
- `bag_of_tricks` — 8 вариантов серой таблицы SRD 5.2, 3 заряда до рассвета,
  до 3 одновременных союзников; длинный отдых снимает их и возвращает заряды.
- `elemental_gem` — 4 варианта элементалей (воздух, вода, огонь, земля),
  расходуется при использовании.
- 9 фигурок чудесной силы — фиксированные статблоки, один заряд до рассвета,
  не расходуются; Golden Lions создают пару одним использованием.
- `bag_of_beans` — 9 зарядов, d100-таблица SRD; триент (11–20) создаётся через
  `SummonService`, остальные исходы сообщаются текстом; сажать можно только на
  земле.

Позже добавить (сейчас отсутствуют):

- `robe_of_useful_items`;
- `bag_of_devouring`.

### 2.8. Тесты

Расширить `CombatFlowSmoke` или сделать `SummonSmoke.tscn`:

- использование посоха создаёт ровно одного призыва;
- повторное использование блокируется;
- призыв есть в `combat.order` и ходит;
- призыв атакует врага;
- призыв исчезает по таймеру/смерти;
- призыв не оставляет лут;
- владелец умер — призыв исчез;
- `bag_of_tricks` тратит заряды, держит до трёх союзников и выбирает вариант;
- длинный отдых снимает призывы и возвращает заряды;
- данные `SummonProfile` валидируются в `validate_data`.
- `FigurineSmoke`: заряд до рассвета, переиспользование, пара Golden Lions и
  возврат заряда длинным отдыхом.
- `BagOfBeansSmoke`: бросок d100, триент, data-only исход, посадка только на
  земле и конечные заряды.

Мультиплеерный тест — по возможности отдельно (два peer'а), иначе проверить
payload/spawn-функцию без реальной сети.

---

## 3. Превращения — рекомендуемая подсистема

### 3.1. Не начинать с полного polymorph

Полный `Polymorph` заменяет статблок, отключает классовые способности, меняет
атаки, КД, HP и визуал. Это большой риск. Лучше идти тремя этапами:

1. **Gaseous Form** — простой статус: нельзя атаковать, полёт 10 фт,
   визуальная прозрачность/масштаб, длительность.
2. **Growth / Diminution** — размер, масштаб, бонус/штраф к урону, скорость.
3. **Polymorph** — полноценная замена статблока по каталогу зверей.

### 3.2. Модель данных

`TransformationProfile` (Resource):

```json
{
  "id": "gaseous_form",
  "display_name": "Газообразная форма",
  "duration_sec": 3600,
  "size": "medium",
  "scale": 0.8,
  "speed_ft": 10,
  "fly_speed_ft": 10,
  "can_attack": false,
  "ac_bonus": 0,
  "damage_multiplier": 0.0,
  "visual_alpha": 0.35,
  "end_on_damage": false
}
```

Для `growth`:

```json
{
  "id": "enlarge",
  "duration_sec": 600,
  "size": "large",
  "scale": 1.25,
  "speed_ft": 0,
  "can_attack": true,
  "damage_multiplier": 1.0,
  "damage_bonus_dice": "1d4"
}
```

Для `reduce` те же поля, `size: "small"`, `scale: 0.75` и
`damage_bonus_dice: "-1d4"`. Отрицательные кости вычитаются из урона оружия и
удваиваются на критическом попадании вместе с остальными костями.

Для `polymorph` нужен отдельный `BeastProfile` со статблоком и атакой; это
уже не просто модификатор. Реализовано: профиль `polymorph` (`polymorph: true`)
выбирает зверя из `BeastCatalog`, а `Creature` хранит снимок исходного
статблока и восстанавливает его при снятии.

### 3.3. Новые классы и файлы

| Файл | Назначение |
|---|---|
| `scripts/transformations/transformation_profile.gd` | Resource с параметрами превращения |
| `scripts/transformations/transformation_catalog.gd` | Поиск профиля по id |
| `scripts/transformations/transformation_service.gd` | Серверное применение/снятие, снимок состояния |
| `scripts/creatures/creature.gd` | Таймер, id трансформации, синхронизация |
| `scripts/player.gd` | Размер, скорость, КД, атака, визуал, запрет способностей |
| `scripts/items/item_effect_resolver.gd` | Новый эффект `transform` |

T1 реализован: профили лежат в `data/transformations/` и генерируются из
`data/transformations/source/transformations.json`; `Creature` хранит
`transform_id`/`transform_beast`/`transform_time`, `PlayerCharacter` применяет
скорость, КД, запреты и визуал. T3 использует `data/beasts/*.tres` через
`BeastCatalog` и заменяет базовый статблок со снимком для возврата. Проверка —
`tools/TransformationSmoke.tscn`.

### 3.4. Что меняется у игрока

- `resolved_size()` / размер для правил;
- `move_speed` и `speed_ft`;
- `armor_class` (через профиль);
- `body.scale` и прозрачность материала;
- `can_attack` и доступность способностей;
- оружие: либо запрет атаки, либо атака профиля (polymorph);
- восстановление исходных значений по окончании.

Состояние лучше хранить как `transform_id`, `transform_time` и снимок
необходимых полей. Не мутировать `CharacterDraft` и не сохранять превращение
в профиль персонажа.

### 3.5. Мультиплеер

Превращение — статус. Добавить в `_status_sync`:

- `transform_id: StringName`;
- `transform_time: float`.

Клиент по id загружает профиль из каталога и применяет визуал. Сервер
проверяет длительность и снятие.

### 3.6. Предметы и батчи

**Батч T1 — Gaseous Form** ✅

- `potion_of_gaseous_form`: `transform: gaseous_form`, 1 час.
- Нельзя атаковать и использовать способности; полёт 10 фт; визуал полупрозрачный.
- Тест: применить, проверить запрет атаки/полёт/снятие.

**Батч T2 — Growth / Diminution** ✅

- `potion_of_growth`: `transform: enlarge`, 10 минут, размер large, +1d4 к урону.
- `potion_of_diminution`: `transform: reduce`, 1 час, размер small, −1d4 к урону;
  предмет добавлен в SRD-манифест.
- Размер/масштаб, +1d4/−1d4 к урону оружия; скорость не меняется.
- Тест: размер, урон, снятие.

**Батч T3 — Polymorph** ✅

- `wand_of_polymorph`: 7 зарядов, 1 час, СЛ 15; `spell_scroll_polymorph` добавлен.
- Каталог зверей: волк, бурый медведь, гигантская обезьяна, тираннозавр.
- Полная замена HP/КД/скорости/размера/атаки, отключение способностей, возврат
  исходного статблока по окончании, смерти и длинному отдыху.
- Зверь выбирается случайно; ограничение CR и выбор зверя игроком пока не
  реализованы. Спасбросок СЛ 15 применяется к враждебной цели.

---

## 4. Рекомендуемый порядок работ

1. ✅ **S1. SummonService + SummonedBeast + staff_of_the_python.**
   Самый маленький вертикальный срез. Спавн, бой, таймер, деспавн.
2. ✅ **S2. Bag of Tricks.**
   Случайная таблица, 3 использования в день, несколько вариантов статов.
3. ✅ **S3. Дополнительные призывы.**
   Figurine, Elemental Gem, Bag of Beans — контент после отладки сервиса.
   Elemental Gem, Figurine и Bag of Beans закрыты.
4. ✅ **T1. Gaseous Form.**
   Простой статус без замены статблока.
5. ✅ **T2. Growth / Diminution.**
   Размер, масштаб, урон.
6. ✅ **T3. Polymorph.**
   Полный статблок; самый крупный и рискованный батч.

Не смешивать S1 и T1 в одном коммите: у них разные точки отказа (спавн/сеть
против статблока/визуала).

---

## 5. Решения, которые лучше принять до кода

| Вопрос | Рекомендация |
|---|---|
| Призыв управляется игроком? | Сначала авто-AI; ручное командование позже |
| Уникальные сцены или одна заглушка? | Одна `SummonedBeast.tscn` + статы из профиля |
| Призывы переживают бой? | Да, по таймеру; длинный отдых снимает |
| Полный polymorph сразу? | Нет; сначала gaseous/growth |
| Где хранить профили? | `scripts/summons/*.gd` / `scripts/transformations/*.gd` как Resource |
| Как синхронизировать? | `MultiplayerSpawner` для призывов, статус-словарь для превращений |

---

## 6. Файлы, которые точно изменятся

- `scenes/Game.tscn` — `Summons`, `SummonSpawner`, `SummonService`.
- `scripts/creatures/creature.gd` — таймеры трансформации, возможно база для призыва.
- `scripts/player.gd` — визуал/статы/атака при превращении, блокировка предмета при активном призыве.
- `scripts/combat/combat_manager.gd` — очередь призывов, конец боя.
- `scripts/items/item_effect_resolver.gd` — эффекты `summon` и `transform`.
- `scripts/items/item_definition.gd` / `magic_profile.gd` — поля `summon`/`transform`.
- `tools/generate_item_data.gd`, `tools/validate_data.gd`.
- `tools/combat_flow_smoke.gd` или новый `SummonSmoke.tscn`.
- `data/items/source/magic_items.json`, `consumables.json`.
- `data/items/srd_manifest.json` — новый covered-батч, если добавляются предметы.

---

## 7. Текущие команды

```powershell
# Godot не в PATH; используется полный путь
& 'H:\Godot\Godot_v4.7.2-stable_win64.exe\Godot_v4.7.2-stable_win64_console.exe' `
  --headless --path . --script res://tools/generate_item_data.gd

& 'H:\Godot\Godot_v4.7.2-stable_win64.exe\Godot_v4.7.2-stable_win64_console.exe' `
  --headless --path . --script res://tools/generate_transformation_data.gd

& 'H:\Godot\Godot_v4.7.2-stable_win64.exe\Godot_v4.7.2-stable_win64_console.exe' `
  --headless --path . --script res://tools/generate_beast_data.gd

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
$before = (Get-ChildItem data/items -Filter *.tres | Sort-Object Name |
  ForEach-Object { (Get-FileHash $_.FullName -Algorithm SHA256).Hash }) -join ","
# повторный запуск generate_item_data.gd
$after = (Get-ChildItem data/items -Filter *.tres | Sort-Object Name |
  ForEach-Object { (Get-FileHash $_.FullName -Algorithm SHA256).Hash }) -join ","
if ($before -eq $after) { "IDEMPOTENT" } else { "CHANGED" }
```

---

## 8. Критерий готовности призывов (S1 — закрыт)

- `staff_of_the_python` создаёт одного союзника.
- Призыв виден в мультиплеере (или хотя бы создаётся через спавнер).
- Призыв появляется в `CombatManager.order` и ходит.
- Призыв атакует врага и получает урон.
- Повторное использование посоха блокируется.
- По таймеру/смерти призыв исчезает без лута.
- `validate_data` и все smoke-тесты зелёные.

## 9. Критерий готовности превращений (T1 — закрыт)

- `potion_of_gaseous_form` накладывает превращение на 1 час.
- Нельзя атаковать; доступен полёт/парение.
- Визуал меняется у всех клиентов.
- По окончании/смерти/длинном отдыхе возвращаются исходные статы и вид.
- `validate_data` и все smoke-тесты зелёные.

---

## 10. После этого

Когда S1–S2 и T1–T2 будут готовы, можно возвращаться к мастеру мира:
ему понадобятся те же серверные сервисы — `SummonService`,
`TransformationService`, спавн существ и управление сценой. Поэтому
проектировать их лучше как отдельные серверные сервисы, а не как код внутри
предметов.
