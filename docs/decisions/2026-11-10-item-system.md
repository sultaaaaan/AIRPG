# Система предметов — решения и план

Статус: **фазы 1–5b (контейнеры, крафт, прочность, торговля и сохранение
инвентаря) выполнены; SRD 1b закрыт — оружие, броня, снаряжение, инструменты,
товары, транспорт и магия (ядро + extended + кольца + wondrous + оружие/броня +
жезлы/посохи/стержни + зелья/свитки + артефакты/легендарные предметы)**:
данные, экземпляры, `uid`, экипировка, отдых, настройка, использование, вес,
валюта, лут, контейнеры, крафт, ремонт, торговля и persist инвентаря.
Незакрытых под-батчей SRD нет. Документ фиксирует модель, формат данных, порядок
миграции и критерии готовности.

## Что есть сейчас

| Слой | Файл | Ограничение |
|---|---|---|
| Каталог | `scripts/items/item_catalog.gd` | Фасад над `ItemDatabase`; старые списки — fallback для неизвестных id |
| Оружие | `scripts/character/weapon_table.gd` | Фасад над `WeaponProfile`; `WEAPONS` остаётся fallback |
| Определения | `scripts/items/item_database.gd`, `data/items/*.tres` | 446 предметов из JSON; экземпляры, uid, заряды и использование работают |
| Крафт | `scripts/crafting/crafting_catalog.gd`, `data/recipes/recipes.json` | Рецепты, инструменты, проверка материалов и места |
| Использование | `scripts/items/item_effect_resolver.gd` | heal/damage/condition; расход предмета или заряда; идентификация |
| Случайные эффекты | `scripts/items/random_effect_table.gd`, `random_effect_entry.gd` | `bag_of_beans`: d100, текст, эффекты и призыв |
| Экономика | `scripts/items/item_format.gd`, `inventory.gd` | `balance_cp`, вес, грузоподъёмность, стоимость, лут-таблица |
| Инвентарь | `scripts/items/inventory.gd` | `Array[ItemInstance]`, uid, payload v2, заряды, прочность и состояние |
| Экипировка | `scripts/player.gd` (`EquipmentState`) | Слоты хранят `uid`; двуручное оружие, требования и бонусы проверяются |
| Стартовое снаряжение | `scripts/data/equipment_entry.gd` | `item_id + display_name + quantity` |
| Сеть | `player.gd`, `world/loot_chest.gd` | Сервер уже авторитетен для подбора, сундуков и экипировки |
| Восстановление | `rest/rest_controller.gd`, `player.gd` | Короткий/длинный отдых, лагерь, настройка; Hit Dice отложены |

Фаза 1 выполнена: `ItemTypes`, `ItemDefinition` и профили, `ItemDatabase`,
JSON-источники и генератор. `ItemCatalog` и `WeaponTable` читают определения.
Фаза 2 добавила `ItemInstance`, инвентарь v2 и перенос предметов по `uid`.
Фаза 3 вынесла экипировку в `EquipmentState` и проверяет двуручность,
требования и бонусы. Фаза 3b добавила отдых, лагерь и настройку. Фаза 4 —
использование расходников, эффекты, заряды, идентификация и событийная
прочность. Числа оружия и КД существующего снаряжения сохранены — это проверяют `validate_data.gd` и
smoke-тесты.

Главная проблема: `item_id` одновременно означает тип предмета и его состояние.
Из-за этого нельзя добавить заряды, прочность, настройку, идентификацию или
несколько разных экземпляров одного предмета, не переписывая инвентарь.

## Решения

| Решение | Выбор | Почему | Пересмотреть когда |
|---|---|---|---|
| Разделение данных | `ItemDefinition` (тип) + `ItemInstance` (экземпляр) + `EquipmentState` (слоты) | Один тип может иметь много экземпляров с разным состоянием | появятся предметы без экземпляров (валюта в кошельке) |
| Хранение определений | JSON-источник + генератор `.tres` + `ItemDatabase` | Массово править сотни предметов удобнее в JSON; `.tres` даёт инспектор и типизацию в рантайме | редактор перестанет быть основным инструментом |
| Формат экземпляра | `ItemInstance extends RefCounted`, на провод и в сейв — плоский `Dictionary` | Типизированный рантайм без риска шарить `Resource`; RPC и JSON остаются простыми | понадобится хранить экземпляры как ресурсы |
| Идентичность | `uid: int`, выдаётся сервером | Ссылки на предметы не ломаются при перестановке и объединении стеков | появится постоянное хранилище между матчами |
| Категория | Одна базовая категория + `subcategory` + `tags` | Магический длинный меч — это `WEAPON` + `magical`, а не две категории | теги начнут противоречить друг другу |
| Магические предметы | `MAGIC_ITEM` только для колец, амулетов, посохов, жезлов, чудесных предметов и артефактов | Магическое оружие/броня остаются в своих базовых категориях | понадобится отдельный реестр артефактов |
| Слоты | Расширить текущие 11 до 12 (`BELT`), `CHEST = ARMOR`, `BACK = CLOAK` | Сохраняет существующий UI и добавляет пояс из спеки | появится слот амуниции или рук |
| Экипировка | Ссылка на экземпляр в рюкзаке, отдельного контейнера нет | Уже так работает; не нужно перекладывать предметы и проверять вместимость | экипировка станет отдельным хранилищем |
| Двуручное оружие | Занимает `MAIN_HAND`, при занятом `OFF_HAND` сервер отклоняет экипировку | Явный отказ понятнее молчаливого снятия щита | понадобится авто-снятие |
| Настройка (attunement) | Максимум 3; только по завершении короткого отдыха | Настройка — часть отдыха, а не бесплатное действие в бою | появится отдых с другим таймингом |
| Отдых | Короткий 60 с и длинный 180 с вне боя; длинный — в лагере и один раз за матч | Даёт настройке и восстановлению ресурсов понятную точку во времени | длительности или условия арены изменятся |
| Расходники | `use`-профиль + серверный `ItemEffectResolver` | Использование проходит те же проверки, что способности | эффектов станет больше, чем у способностей |
| Владение | `requirements` в определении, проверка на сервере | Клиент не должен решать, можно ли экипировать | появятся классовые/расовые ограничения сложнее тегов |
| Валюта | Единый кошелёк `balance_cp`; монеты-предметы не хранят деньги | Один источник правды для торговли, сундуков и лута | понадобится физический вес монет |
| Контейнеры | Обычные `GEAR`-предметы до фазы 5; сундуки — отдельные инвентари | Не плодим полурабочие вложенные сумки | понадобятся магические сумки с содержимым |
| Иконки | Мастер 128×128; показ 96/48/44/32; путь + fallback | Единая метрика до начала рисования арта | появится hi-DPI или другой масштаб UI |
| Магические бонусы | Список `{stat, value, condition, source}`; сумма после проверки условий | Условные бонусы и дубликаты нельзя свести к одному числу | появятся сложные состояния и сопротивления |
| Вес | Поле `weight_lb` в определении; грузоподъёмность STR×15 | Данные готовы; штрафы скорости и вариант encumbrance не включены | включим вариант encumbrance |
| Контент | Полный SRD 5.2: снаряжение + магические предметы | Соответствует цели «полный список» | лицензия или состав SRD изменятся |

## Целевая архитектура

```
UI (inventory_panel, nearby_panel, loot_chest)
        │ читает / шлёт намерения
        ▼
Player ── Inventory (Array[ItemInstance]) ── EquipmentState (slot → uid)
        │                                        │
        │ RPC: uid + слот                        │ агрегация AC/бонусов
        ▼                                        ▼
Server-проверки ──────────────────────────── ItemEffectResolver
        │
        ▼
ItemDatabase (id → ItemDefinition) ← data/items/*.tres ← JSON + генератор
```

### 1. `ItemDefinition` — тип предмета

`scripts/items/item_definition.gd`, вложенные профили — отдельные `Resource`:
`WeaponProfile`, `ArmorProfile`, `ItemUseProfile`, `MagicProfile`,
`ItemRequirements`.

```gdscript
class_name ItemDefinition
extends Resource

@export var id: StringName
@export var display_name: String          # русское имя для UI
@export var display_name_en: String       # стабильная ссылка на SRD
@export var description: String           # краткая механика, не копия текста SRD
@export var category: int                 # ItemTypes.Category
@export var subcategory: StringName
@export var tags: Array[StringName] = []
@export var rarity: int                   # ItemTypes.Rarity
@export var weight_lb: float = 0.0
@export var value_cp: int = 0
@export var max_stack: int = 1
@export var equip_slots: Array[int] = []
@export var requirements: ItemRequirements
@export var weapon: WeaponProfile
@export var armor: ArmorProfile
@export var use: ItemUseProfile
@export var magic: MagicProfile
@export var icon_path: String            # res://assets/items/icons/<id>.png; может быть пустым
```

Правила:

- `max_stack = 1` для всего, что имеет экземплярное состояние: оружие, броня,
  заряженные и настраиваемые предметы.
- `equip_slots` пуст для расходников, материалов, квестовых предметов.
- `weapon`/`armor`/`use`/`magic` заполняются только для своей категории;
  валидатор запрещает лишние профили.
- `value_cp` — целое в динарах (1 динар = 1 МП из правил).
- `weight_lb` — вес одной единицы; общий вес стека считается как `weight_lb × qty`.

### 2. `ItemInstance` — конкретная вещь

`scripts/items/item_instance.gd`, `RefCounted`. На провод и в сейв уходит
`to_dict()`; обратно — `from_dict()`. Ключи короткие, чтобы не раздувать RPC.

```gdscript
class_name ItemInstance
extends RefCounted

var uid: int = 0
var def_id: StringName = &""
var quantity: int = 1
var charges: int = -1          # -1 = у предмета нет зарядов
var durability: int = -1       # -1 = прочность не отслеживается
var condition: int = 0         # NORMAL / DAMAGED / BROKEN
var identified: bool = true
var bound_to: int = 0          # peer id или 0
var custom_name: String = ""   # имя для неопознанного предмета
```

Сериализация:

```json
{"uid": 1042, "def": "potion_of_healing", "qty": 2, "charges": -1,
 "dur": -1, "cond": 0, "ident": true, "bind": 0, "name": ""}
```

Стекование:

- Только при совпадении `def_id`, `condition`, `charges`, `identified`,
  `bound_to`, `custom_name` и `max_stack > 1`.
- Новый экземпляр получает новый `uid`; при объединении остаётся `uid`
  существующего стека.
- Разделение стека создаёт новый `uid` на сервере.
- `quantity = 0` удаляет экземпляр из инвентаря.

### 3. `Inventory`

`scripts/items/inventory.gd` переходит с `Array[Dictionary]` на
`Array[ItemInstance]`, API остаётся контрактным:

| Метод | Возврат | Контракт |
|---|---|---|
| `add_item(def, qty)` | `int` | Остаток, который не поместился |
| `add_instance(instance)` | `int` | Остаток; используется для лута с состоянием |
| `remove_uid(uid, qty)` | `int` | Сколько реально снято |
| `remove_item(def_id, qty)` | `int` | Совместимость: снимает с любых стеков |
| `find_uid(uid)` | `ItemInstance` | `null`, если нет |
| `get_item_count(def_id)` | `int` | Сумма по стекам |
| `to_payload()` | `Dictionary` | `version: 2`, `balance_cp`, `slots: [dict]` |
| `apply_payload(data)` | — | Принимает v2 и импортирует v1 |

`MAX_SLOTS = 40` сохраняется. Кошелёк — одно целое `balance_cp`; в текущем коде
это поле называется `gold` и переименовывается при миграции пейлоада. Монеты,
самоцветы и произведения искусства остаются `CURRENCY`-определениями для лута,
но не дублируют баланс кошелька.

### 4. `EquipmentState`

Новый `scripts/items/equipment_state.gd`. Выносит логику из `player.gd`;
`Player` хранит один `EquipmentState` и делегирует ему.

```gdscript
var slots: Dictionary = {}      # ItemTypes.Slot -> uid
var attuned: Array[int] = []    # максимум 3 uid

func can_equip(instance, slot, actor) -> EquipResult
func equip(instance, slot) -> EquipResult
func unequip(slot) -> void
func equipped(slot) -> ItemInstance
func total_bonus(stat: StringName) -> int
func armor_class(base: Dictionary) -> int
```

Проверки `can_equip`:

1. Экземпляр принадлежит инвентарю актора.
2. `slot in def.equip_slots`.
3. Выполнены `requirements`: владение, сила, класс, вид, уровень.
4. Двуручный предмет в `MAIN_HAND` требует пустой `OFF_HAND`.
5. Предмет в `OFF_HAND` требует, чтобы в `MAIN_HAND` не было двуручного.
6. Кольца — в любой из двух слотов; настройка на две копии одного `def_id`
   запрещена.
7. `condition != BROKEN`; расходник не экипируется.
8. `requires_attunement` не блокирует экипировку, но без настройки бонусы
   магического профиля не применяются.

`EquipResult` — `{ok: bool, reason: StringName}`; причина уходит клиенту для
подсказки, но решение всегда принимает сервер.

### 5. `ItemDatabase`

`scripts/items/item_database.gd`, по образцу `ClassRepository`:

- `load_all() -> Array[ItemDefinition]` — сканирует `res://data/items/*.tres`,
  кэширует.
- `find(id) -> ItemDefinition` — `null`, если id неизвестен.
- `has(id) -> bool`.
- `clear_cache()` — после перегенерации.
- Ошибка загрузки или дубликат id — `push_error` и запись в отчёт валидатора.

`ItemCatalog` и `WeaponTable` на фазе 1 становятся фасадами:

- `ItemCatalog.category/equip_slots_for/stack_size/describe` читают
  `ItemDatabase`; для неизвестного id — прежнее поведение и предупреждение.
- `WeaponTable.get_weapon` собирает словарь из `WeaponProfile`; сигнатура
  сохраняется, чтобы бой не менялся.
- После миграции UI и `Player` старые статические списки удаляются.

## Классификация

### `ItemTypes`

`scripts/items/item_types.gd` — единственный источник констант: `Category`,
`Rarity`, `Slot`, `Condition`, `UseAction`, `UseTarget`, `Recharge`.
Для JSON нужны стабильные строковые ключи (`weapon`, `main_hand`, `very_rare`);
`to_key()`/`from_key()` держат соответствие, генератор отвергает неизвестный
ключ. В `Slot` входят `NONE` и `BELT`; числовые значения enum не сохраняются
на диск и не уходят по сети — только ключи.

### Категории (ровно одна на предмет)

| Категория | Подкатегории |
|---|---|
| `WEAPON` | `simple_melee`, `simple_ranged`, `martial_melee`, `martial_ranged`, `ammunition` |
| `ARMOR` | `light`, `medium`, `heavy`, `shield` |
| `CONSUMABLE` | `potion`, `elixir`, `spell_scroll`, `poison`, `explosive`, `food`, `drink` |
| `MAGIC_ITEM` | `ring`, `amulet`, `staff`, `wand`, `rod`, `wondrous`, `artifact`, `magic_container` |
| `GEAR` | `tool`, `kit`, `light_source`, `camping`, `container`, `climbing`, `lock`, `trap`, `focus`, `spell_component`, `instrument`, `gaming_set`, `book`, `document`, `mount`, `vehicle_land`, `vehicle_water`, `pack`, `misc_gear` |
| `CLOTHING` | `everyday`, `traveler`, `robe`, `footwear`, `gloves`, `cloak`, `headwear`, `jewelry` |
| `MATERIAL` | `ore`, `metal`, `gem`, `wood`, `cloth`, `leather`, `herb`, `monster_part`, `alchemy` |
| `CURRENCY` | `coin`, `gem`, `art_object`, `trade_bar` |
| `QUEST` | `key`, `letter`, `map`, `relic`, `plot_artifact`, `evidence` |
| `MISC` | `trade_good`, `art`, `household`, `other` |

Правило для магического оружия и брони: категория остаётся `WEAPON`/`ARMOR`,
магичность выражается `tags: ["magical"]`, `rarity` и `magic`-профилем.
`MAGIC_ITEM` — только для предметов, у которых нет другой базовой категории.

### Независимые классификаторы

| Классификатор | Где живёт | Примечание |
|---|---|---|
| Редкость | определение | `COMMON … ARTIFACT`; у немагических обычно `COMMON` |
| Вес | определение | `weight_lb` на единицу |
| Стоимость | определение | `value_cp` |
| Размер | определение | `TINY … HUGE`, для будущих контейнеров и лута |
| Магический статус | определение | `magical` — тег; согласуется с `rarity` валидатором |
| Состояние | экземпляр | `NORMAL / DAMAGED / BROKEN` |
| Привязка | экземпляр + политика в определении | `bound_to`; `binds_on_pickup` в `magic`-профиле |
| Расходуемость | определение | `use.consumes`, `max_stack`, `charges` |
| Владение | определение | `requirements.proficiency` |
| Ограничения | определение | класс, вид, уровень, alignment; сервер проверяет |

### Теги (пересекающиеся признаки)

`magical`, `consumable`, `equippable`, `stackable`, `ammunition`, `focus`,
`spell_scroll`, `document`, `container`, `quest`, `trade_good`, `food`,
`drink`, `poison`, `explosive`, `instrument`, `tool`, `two_handed`,
`finesse`, `light`, `heavy`, `reach`, `thrown`, `loading`, `versatile`.

Важное различие: `spell_scroll` — расходуемый магический предмет с эффектом
заклинания; `document` — обычный носитель информации без `use`-профиля.

### Слоты

| Слот | Что можно | Совместимость со спекой |
|---|---|---|
| `HEAD` | шлем, шляпа | Head |
| `NECKLACE` | амулет, ожерелье | Neck |
| `CLOAK` | плащ | Back |
| `ARMOR` | доспех | Chest |
| `CLOTHING` | одежда, роба | Chest (второй слой) |
| `GLOVES` | перчатки | Hands |
| `BOOTS` | сапоги | Feet |
| `RING_1`, `RING_2` | кольца | Ring 1/2 |
| `BELT` | пояс | Belt (новый) |
| `MAIN_HAND` | оружие, посох, фокус | Main Hand |
| `OFF_HAND` | щит, одноручное оружие | Off Hand |

`ARMOR` и `CLOTHING` — разные слоты: доспех не вытесняет одежду, как и сейчас.
Амуниция не экипируется и остаётся в рюкзаке.

## Профили

### `WeaponProfile`

```gdscript
@export var damage: String = "1d8"          # формат NdM
@export var damage_type: StringName          # slashing / piercing / bludgeoning
@export var properties: Array[StringName] = []
@export var versatile_damage: String = ""
@export var range_normal_ft: int = 5
@export var range_long_ft: int = 0
@export var reach_ft: int = 5
@export var ammunition_id: StringName = &""
@export var mastery: StringName = &""        # 2024: cleave, graze, nick, push, sap, slow, topple, vex
```

`range_ft` переводится в мировые единицы существующим множителем `0.2`.
`WeaponTable` перестаёт быть источником правды, но сохраняет сигнатуры.

### `ArmorProfile`

`armor_type`, `base_ac`, `dex_cap` (`-1` = без предела), `strength_req`,
`stealth_disadvantage`, `don_time`, `doff_time`, `magic_bonus`.

`ItemCatalog.armor_class` переносится в `EquipmentState.armor_class`; формула
не меняется, чтобы КД существующих персонажей остался прежним.

### `ItemUseProfile`

```gdscript
@export var action: int = 0                  # ACTION / BONUS / REACTION / FREE
@export var target: int = 0                  # SELF / CREATURE / POINT / NONE
@export var effects: Array[Dictionary] = []  # [{type: "heal", dice: "2d4", bonus: 2}]
@export var consumes: bool = true
@export var charges_cost: int = 0
@export var spell_level: int = 0
@export var save_dc: int = 0
```

Эффекты — структурированные словари, не строковый DSL: их проще валидировать,
сериализовать и расширять. `ItemEffectResolver` на сервере применяет
`heal`, `damage`, `condition`, `buff`; позже сюда же переезжает общий код
эффектов способностей.

### `ItemEffectResolver`

`scripts/items/item_effect_resolver.gd`, только сервер. Вход:
`actor`, `instance`, `definition`, `target`; выход — словарь результата для
рассылки и журнала боя. Бросает кости на сервере, проверяет дистанцию и
состояние цели, применяет эффекты по порядку. Расход предмета или заряда —
только после успешного применения. Неизвестный `type` эффекта — ошибка
валидатора, а не молчаливый пропуск.

### `MagicProfile`

`requires_attunement`, `attunement_by` (класс/тег), `charges_max`,
`recharge` (`DAWN / SHORT_REST / NONE`), `binds_on_pickup`, `cursed`,
`bonuses` (`ac`, `attack`, `damage`, `saving_throws`), `activated_effects`.
Пассивные поля предметов D1–D9a: сопротивления/уязвимости/иммунитеты,
`crit_immunity`, `on_hit_*`, движение и зрение, `regeneration_*`,
`skill_bonuses` (бонусы к активным проверкам), `skill_advantages`
(преимущество на проверки) и `death_save_floor` (Periapt of Wound Closure).

До фазы 3b заряды восстанавливаются при старте матча и возрождении; после неё
источником восстановления становится `recharge` и отдых.

### `ItemRequirements`

`proficiency: Array[StringName]`, `strength`, `class_ids`, `species_ids`,
`level`, `alignment`. Пустое поле = без ограничения. Проверка только на сервере.

### `RandomEffectTable`

`RandomEffectTable` / `RandomEffectEntry` — встроенная в `ItemDefinition`
таблица случайных исходов. Поля: `dice` (`1d100`), `fallback_text`, `entries`;
строка — `min_roll`, `max_roll`, `text`, `effects`, `summon` (`SummonProfile`).
Валидатор проверяет формат костей, границы 1..faces, непустой текст и
пересечения диапазонов. `Player._use_random_effect_item` бросает кость,
применяет эффекты через `ItemEffectResolver` и при необходимости зовёт
`SummonService`. Таблица не смешивается с `SummonProfile`: призыв — только
один из возможных исходов. Первое применение — `bag_of_beans` (12 строк SRD,
триент-призыв). `use.requires_ground` запрещает посадку боба в воздухе.

### Бонусы и суммирование

`BonusEntry` — небольшая `Resource` (или словарь в `MagicProfile`): `stat`
(`ac`, `attack`, `damage`, `saving_throws`, `ability`), `value`, `condition`,
`source` (`def_id`). `EquipmentState`:

1. Собирает бонусы только с экипированных и настроенных предметов.
2. Отбрасывает невыполненные условия: `always`, `unarmored`, `no_shield`,
   `vs_ranged`, `min_level`.
3. Суммирует бонусы от разных `source`; две копии одного `def_id` нельзя
   настроить, поэтому дубля нет.
4. Применяет ограничения формулы КД последними (например, предел ЛОВ).
5. Не хранит посчитанный КД в предмете или экземпляре.

Для прототипа достаточно `always`; условия добавляются вместе с первым
предметом, который их требует.

## Отдых и настройка

Отдых — серверная подсистема, потому что от него зависят настройка, заряды,
ячейки и Hit Dice. В бою отдых невозможен.

### Состояния и таймеры

`RestController` живёт на игроке; состояние `NONE / SHORT / LONG`, оставшееся
время считает сервер.

| Отдых | Длительность | Где | Ограничения | Что даёт |
|---|---|---|---|---|
| Короткий | 60 с | вне боя | нет врагов в радиусе 12; стоять на месте | настройка, заряды `SHORT_REST`, ячейки пакта, трата Hit Dice |
| Длинный | 180 с | зона лагеря | один раз за матч; вне боя; нет врагов | полное HP, все ячейки, заряды `DAWN`/`LONG_REST`, половина Hit Dice |

Длительности — игровая абстракция, а не реальные часы D&D; они настраиваются
константами. Завершение длинного отдыха выставляет `long_rest_used`;
прерывание его не расходует.

Прерывают отдых: урон, начало боя, движение дальше 0.5 юнита, атака,
способность или использование предмета, разрыв соединения. Отмена не даёт
никаких эффектов. Решение всегда принимает сервер.

### Настройка

- Игрок отмечает предметы во время отдыха; сервер применяет их при завершении
  короткого отдыха.
- Максимум 3; нельзя настроиться на две копии одного `def_id`.
- Предмет должен быть в инвентаре, идентифицирован и требовать настройки.
- Проклятый предмет раскрывается в момент завершения настройки.
- Без настройки магические бонусы предмета не применяются, но экипировать его
  можно.
- Мгновенной настройки вне отдыха нет.

### Ресурсы

- Короткий отдых: заряды с `recharge = SHORT_REST`, ячейки пакта, трата Hit
  Dice (лечение `hit_die + модификатор Телосложения` за каждую), очередь
  настройки.
- Длинный отдых: полное HP, все ячейки заклинаний, заряды `DAWN` и
  `LONG_REST`, половина максимума Hit Dice (минимум 1), снятие истощения и
  временных баффов.
- Текущее восстановление при возрождении сохраняется до фазы 3b; после неё
  возрождение не считается отдыхом для настройки.

### UI и сеть

- Клиент шлёт `request_rest(kind)`, `request_cancel_rest`, `request_attune(uid)`.
- Сервер проверяет условия и рассылает `{state, kind, remaining, can_cancel}`.
- Клиент показывает полосу прогресса, кнопку отмены и причину, почему длинный
  отдых недоступен (бой, враги рядом, уже использован, не в лагере).
- Завершение применяет эффекты и синхронизирует инвентарь, экипировку и
  способности.

## Формат данных и генератор

```
data/items/source/weapons.json
data/items/source/armor.json
data/items/source/clothing.json
data/items/source/gear.json
data/items/source/tools.json
data/items/source/consumables.json
data/items/source/magic_items.json
data/items/source/trade_goods.json
data/items/source/vehicles.json
data/items/srd_manifest.json          # что именно покрываем
data/items/SRD_LICENSE.md             # атрибуция CC BY 4.0
data/items/*.tres                     # сгенерированные определения
```

Пример источника:

```json
{
  "id": "longsword",
  "name": "Длинный меч",
  "name_en": "Longsword",
  "category": "weapon",
  "subcategory": "martial_melee",
  "tags": [],
  "rarity": "common",
  "weight_lb": 3.0,
  "value_cp": 1500,
  "max_stack": 1,
  "equip_slots": ["main_hand", "off_hand"],
  "requirements": {"proficiency": ["martial"]},
  "weapon": {
    "damage": "1d8",
    "damage_type": "slashing",
    "properties": ["versatile"],
    "versatile_damage": "1d10",
    "mastery": "sap",
    "range_normal_ft": 5
  }
}
```

```json
{
  "id": "potion_of_healing",
  "name": "Зелье лечения",
  "name_en": "Potion of Healing",
  "category": "consumable",
  "subcategory": "potion",
  "tags": ["magical", "consumable"],
  "rarity": "common",
  "weight_lb": 0.5,
  "value_cp": 5000,
  "max_stack": 20,
  "use": {
    "action": "bonus",
    "target": "self",
    "effects": [{"type": "heal", "dice": "2d4", "bonus": 2}],
    "consumes": true
  }
}
```

Генератор `tools/generate_item_data.gd`:

1. Читает все JSON из `source/`, собирает записи и проверяет уникальность `id`.
2. Валидирует обязательные поля, enum-значения, формат `NdM`, совместимость
   категории и профилей, непустые `equip_slots` у экипировки.
3. Собирает `ItemDefinition` с вложенными ресурсами и сохраняет
   `res://data/items/<id>.tres`.
4. Печатает отчёт: сколько записей, сколько ошибок; код возврата `1` при ошибке.
5. Идемпотентен: повторный запуск без изменений JSON не меняет `.tres`.

Отдельный `tools/validate_item_data.gd` (или расширение `validate_data.gd`)
проверяет рантайм-загрузку: каждый стартовый `EquipmentEntry.item_id` из
классов и предысторий находится в `ItemDatabase`; каждый слот экипировки
допустим для своего определения; нет дубликатов; `magical` согласован с
`rarity`; `max_stack = 1` у всего с экземплярным состоянием.

### Полный SRD

- Источник — SRD 5.2 (2024): глава Equipment и магические предметы.
- `srd_manifest.json` перечисляет `name_en` всех покрываемых записей;
  валидатор сверяет манифест с определениями и падает при пропуске.
- В JSON попадает краткая механика, а не дословный текст SRD; атрибуция —
  в `SRD_LICENSE.md`.
- Вне SRD (например, часть магических предметов и названия вроде beholder)
  в манифест не входит.
- Русские имена курируются вручную; `name_en` остаётся стабильным ключом.
- Объём — несколько сотен записей, поэтому генератор и валидатор обязательны
  до ручного наполнения.

### Метрики иконок

Каноническая спецификация — `docs/art/item-icons.md`; машиночитаемые числа —
`data/items/icon_metrics.json`. Кратко: мастер 128×128 с безопасной зоной
112×112; показ 96/48/44/32; слот сетки 64×48, слот экипировки 145×52.
Константы — `scripts/ui/item_icon.gd` (`MASTER_SIZE`, `GRID_SIZE`,
`EQUIPMENT_SIZE`, `DETAIL_SIZE`, `COMPACT_SIZE`).

Мастер 128 px даёт 0.75× для карточки и 0.375× для сетки; отдельные `@2x`
варианты не нужны. Если появится hi-DPI, мастер перерисовывается в 256 px, а
метрики отображения не меняются.

В определении хранится `icon_path`, а не `Texture2D`: `ItemDatabase` грузит все
определения сразу, и ссылки на текстуры загрузили бы весь арт в память.
`ItemIconCache` загружает иконку при первом показе, кэширует её, а при
отсутствии файла один раз пишет предупреждение и отдаёт заглушку.

## Сеть и авторитет

Клиент шлёт только намерение и `uid`; сервер отвечает результатом.

| Намерение | Клиент → сервер | Сервер проверяет | Рассылка |
|---|---|---|---|
| Экипировать | `uid`, слот | владение экземпляром, `equip_slots`, требования, двуручность, состояние | `_equipment_sync` |
| Снять | слот | слот занят | `_equipment_sync` |
| Начать отдых | `kind` | жив, вне боя, нет врагов в радиусе 12; для длинного — лагерь и `long_rest_used` | состояние отдыха |
| Отменить отдых | — | отдых активен | состояние отдыха |
| Использовать | `uid`, цель | владение, action economy, заряды/расход, дистанция, эффект | результат + инвентарь + состояние |
| Настроиться | `uid` | идёт короткий отдых, предмет в инвентаре, `requires_attunement`, лимит 3, нет дубликата | `_equipment_sync` |
| Переложить | `uid`, `qty`, контейнер | владение, дистанция, вместимость | оба инвентаря |
| Выбросить | `uid`, `qty` | владение | земля + инвентарь |
| Идентифицировать | `uid` | эффект/серверное событие | экземпляр |

Пейлоады:

```gdscript
# инвентарь
{"version": 2, "balance_cp": 25, "slots": [instance_dict, ...]}
# экипировка
{"version": 2, "slots": {"main_hand": 1042, "armor": 1007}, "attuned": [1042]}
```

`apply_payload` принимает `version: 1` (`gold`, `id`, `display_name`,
`quantity`) и создаёт экземпляры с новыми `uid`: это нужно для старых сейвов и
для постепенной миграции. Поле `gold` читается как `balance_cp`; после
миграции остаётся только новое имя. `uid` живёт в пределах матча; при старте сервер начинает
нумерацию заново, потому что рантайм-инвентарь пока не сохраняется на диск.

## План миграции

### Фаза 0 — решения (этот документ)

Готово, когда план подтверждён. Код не меняется.

### Фаза 1 — данные без изменения поведения

**Выполнено.** 446 определений покрывают текущие id.

- Добавлены `item_types.gd`, `item_definition.gd` и профили, `item_database.gd`.
- JSON-источники и генератор; сгенерированы `.tres` для 446 текущих id.
- `ItemCatalog` и `WeaponTable` читают `ItemDatabase`; старые таблицы остались
  fallback для неизвестных id.
- `validate_data.gd` проверяет определения, стартовые id и совпадение
  `WeaponTable` с прежними числами.

Критерий: все существующие headless-тесты проходят; экран инвентаря и бой
работают как раньше; список id совпадает со старым.

### Фаза 1b — наполнение SRD

**Батчи 1–4i выполнены: оружие, броня, снаряжение, инструменты, товары,
транспорт и магия (ядро + extended + кольца + wondrous + оружие/броня +
жезлы/посохи/стержни + зелья/свитки + артефакты/легендарные предметы).
Все под-батчи SRD закрыты.**

- `data/items/srd_manifest.json` фиксирует покрытие: **40** оружий и боеприпасов,
  **12** доспехов и щитов, **79** позиций снаряжения, **42** инструмента,
  **10** торговых товаров, **24** позиции транспорта/упряжи и **218** магических
  предметов — всего 428 записей.
- Магия: +1/+2/+3 оружие, броня и щиты, наручи защиты, сумки хранения, жезлы
  магических снарядов/огня/молний, посохи лечения/огня/холода, обруч интеллекта,
  рукавицы силы огра, пояс силы великана, зелья лечения, свитки, кольца SRD,
  wondrous-предметы, магические оружия/доспехи, жезлы/посохи/стержни,
  17 зелий/масел с 11 свитками, девять фигурок чудесной силы, сумка бобов,
  а также Dragon Orb и оставшиеся легендарные
  предметы (Vorpal Sword, Hammer of Thunderbolts, Armor of Invulnerability,
  Robe of the Archmagi, Talisman-предметы, Sphere of Annihilation и другие).
- Числовые бонусы, лечение, урон, испуг и set-бонусы применяются. Также
  работают невидимость, полёт, сопротивления, временные HP, баффы, заклинания-
  алиасы и случайные таблицы (`random_effect`, включая `Wand of Wonder`).
  Эффект может явно целиться в пользователя через `apply_to: "self"`.
  Оставшиеся data-only предметы и батчи D2–D7 перечислены в
  `docs/plans/data-only-item-effects.md`; поглощение, реакции, выбор формы и
  часть утилит всё ещё не моделируются.
- `EquipmentState.total_bonus` применяет бонусы без настройки, если предмет их
  не требует; `attack_bonus()` и `damage_modifier()` учитывают магическое оружие.
- `EquipmentState.ability_score_override` реализует set-бонусы вроде «Сила 19»
  и «Сила 20» у Thunderous Greatclub.
- `data/items/SRD_LICENSE.md` содержит атрибуцию CC BY 4.0.
- `validate_data` проверяет, что каждая covered-запись манифеста есть в
  `ItemDatabase`; генератор идемпотентен для 446 `.tres`.

Критерий батча: каждая covered-запись манифеста имеет определение; стартовые id
резолвятся; числа legacy-оружия не изменились.

### Фаза 2 — экземпляры в инвентаре

**Выполнено.**

- `ItemInstance` хранит `uid`, количество, заряды, прочность, состояние,
  идентификацию, привязку и пользовательское имя.
- `Inventory` хранит `Array[ItemInstance]`; API `add_item` сохранён, добавлены
  `add_instance`, `take_uid`, `remove_uid`, `find_uid`.
- Пейлоад v2: `{version: 2, balance_cp, slots: [instance_dict]}`. Импорт v1
  (`id`, `display_name`, `quantity`) остаётся.
- Стартовые uid детерминированы на всех пирах
  (`PLAYER_UID_BASE + peer_id * PLAYER_UID_STRIDE`); серверные предметы
  используют отдельный диапазон и общий счётчик, сбрасываемый в
  `Game._enter_tree`.
- Подбор, сундуки и выброс переносят конкретный экземпляр по `uid`; частичный
  перенос сохраняет остаток и состояние.

Критерий: подбор/сундук/выброс работают; одинаковые предметы с разным
состоянием не слипаются; стек делится и объединяется корректно.

### Фаза 3 — экипировка

**Выполнено.**

- `EquipmentState` вынесен из `player.gd`; слоты хранят `uid`, а `Player`
  кэширует def id и оружейные словари для боя и UI.
- Проверяются слот, владение, сила, класс/вид/уровень, состояние и двуручность.
- Двуручное оружие в `MAIN_HAND` требует пустой `OFF_HAND`; щит или второе
  оружие нельзя надеть, пока занята вторая рука.
- `EquipmentState` хранит `attuned` и лимит 3; бонусы применяются только к
  надетым и настроенным предметам.
- Пейлоад v2 (`slot → uid`, `attuned`); v1-пейлоад импортируется.
- UI шлёт `uid`, показывает причину отказа и помечает надетый экземпляр точкой.

Критерий: матрица экипировки покрыта тестами; КД существующего снаряжения не
изменился; двуручное оружие блокирует вторую руку; лимит настройки хранится, но
применяется в фазе 3b.

### Фаза 3b — отдых и настройка

**Выполнено.**

- `RestController`: короткий отдых 60 с, длинный 180 с, `long_rest_used`,
  серверный таймер и клиентский payload `{state, remaining_ms, pending}`.
- Старт блокируют: смерть, бой, враги в радиусе 12, уже идущий отдых; длинный
  отдых дополнительно требует лагерь и доступен один раз за матч.
- Прерывают отдых: урон, движение дальше 0.5 юнита, начало боя, атака,
  способность, смерть.
- Короткий отдых: восстанавливает не-заклинательные способности и перезарядки,
  заряды предметов с `recharge = SHORT_REST`, применяет очередь настройки.
- Длинный отдых: полное HP, все ячейки и способности, заряды `DAWN`/
  `LONG_REST`, снимает статусы.
- Настройка: очередь во время короткого отдыха, максимум 3, без дублей;
  применяется при завершении. Прерывание очередь очищает.
- UI: кнопки отдыха, полоса прогресса, отмена, причины отказа, кнопка
  «Настроиться» в карточке предмета.
- Маркер лагеря — круг и подпись «ЛАГЕРЬ» в арене.
- Hit Dice пока не моделируются: короткий отдых не лечит, длинный восстанавливает
  HP полностью.

Критерий: короткий отдых настраивает предмет и восстанавливает
`SHORT_REST`-заряды; длинный — один раз за матч в лагере; урон, движение и бой
прерывают отдых; настройка без отдыха невозможна; лимит 3 соблюдается.

### Фаза 4 — использование и магия

**Выполнено.**

- `ItemEffectResolver` применяет структурированные эффекты `heal`, `damage` и
  `condition` (`frightened`/`turned`/`invisible`); кости бросает сервер.
- Невидимость: `apply_invisible(duration, break_on_attack, break_on_damage)`.
  Кольцо и плащ переживают атаку/урон, зелье снимается при любом из событий.
  Невидимое существо скрывает модель и не выбирается враждебным таргетингом.
- Полёт: `apply_flight(duration, speed_ft)` для временного статуса. Гравитация
  отключается, Space поднимает, Shift опускает; окончание статуса возвращает
  обычное падение. `Creature.innate_fly_speed_ft` задаёт врождённый полёт
  существ: призыв с `fly_speed_ft` в статблоке сам набирает высоту, парит над
  полом и летит к цели.
- `spell` — именованный алиас: `SpellEffectCatalog` разворачивает `fear`,
  `invisibility`, `fly`, `charm_*`, лечебные и уронные заклинания в обычные
  эффекты. Параметры предмета переопределяют каталог.
- Очарование: `apply_charmed(duration, source)`; очарованное существо не
  выбирает источник враждебной целью. Работает у Staff of Charming, Rod of
  Rulership и Potion of Animal Friendship.
- Отравление и опутанность: `apply_poisoned`/`apply_restrained`. Отравление
  даёт помеху на атаки; опутанность обнуляет движение в бою и даёт преимущество
  атакующим. Работает у Potion of Poison и Wand of Web.
- Паралич и оглушение: `apply_paralyzed`/`apply_stunned`. Оба статуса отнимают
  действие, бонусное действие и движение; парализованную цель бьют критически
  в ближнем бою. Работает у Wand of Paralysis, Wand of Binding и Rod of Lordly
  Might.
- Временные HP и баффы: `apply_temp_hp`, `apply_invulnerability`,
  `apply_haste`. Временные HP поглощают урон до основных; неуязвимость делит
  весь урон пополам; ускорение удваивает скорость и даёт +2 КД. Работает у
  Potion of Heroism, Potion of Invulnerability и Potion of Speed.
- Бонусные кости оружия: `MagicProfile.bonus_damage_*` + `weapon_bonus_damage`.
  Поддерживаются `dice`, `type` и `vs` (вид существа); криты удваивают кости.
  Урон бонуса проходит сопротивление отдельно от базового урона оружия.
- Срабатывания при попадании: `MagicProfile.on_hit_effects`,
  `on_hit_trigger` (`hit`/`crit`), `on_hit_charge_cost` и
  `on_hit_max_charges`. `PlayerCharacter._apply_weapon_on_hit` складывает
  урон в основной пакет удара, тратит заряды и отправляет не-урон эффекты
  (временные HP, состояния) через `ItemEffectResolver`. Работает у Staff of
  Striking/Withering, Sword of Life Stealing и Sword of Sharpness.
- Временные баффы: `Creature.timed_resistances`, `timed_immunities` и
  `timed_weapon_*` с синхронизацией в `_status_sync`. Эффекты `resistance`,
  `status_immunity`, `weapon_bonus` и `clear_condition` работают у Potion of
  Resistance, Oil of Sharpness, Oil of Slipperiness и Potion of Vitality.
  `condition` поддерживает `source: "target"` для Philter of Love и
  необязательный спасбросок `save_dc`/`save_ability`. Иммунитеты к состояниям
  проверяются в `apply_*` всех статусов, а не только у `restrained`/`paralyzed`.
- Движение: `jump` и `Creature.jump_multiplier` (Ring of Jumping). Урон от
  падения считает `PlayerCharacter._apply_fall_damage` (`1d6` за 10 футов,
  максимум `20d6`); клиент отправляет скорость приземления, сервер применяет
  урон. `magic.feather_fall` отменяет его. `passive_perception` пересчитывается
  из `magic.bonuses` при смене экипировки (Eyes of the Eagle).
- Защита: `MagicProfile.vulnerabilities` удваивает урон, `crit_immunity`
  отменяет критические попадания (Adamantine), а `is_crit_immune` проверяется
  в атаках игрока, скелета и призывов. `EquipmentState.has_vulnerability`
  и `has_crit_immunity` работают только для надетых и настроенных предметов.
- Окружение: `WaterVolume` отвечает на «точка внутри» и высоту поверхности;
  `PlayerCharacter` включает плавание, хождение по воде, лазание по стенам и
  утопление. `DayNightCycle` вращает солнце и меняет ambient/фон, а
  `darkvision_ft` (видовое + `magic.darkvision_bonus_ft`) управляет личным
  `OmniLight3D`. Лазание требует `climb_speed_ft`, который приходит из
  `magic.climb_speed_*` или временного эффекта `climb`.
- Детекция: `detect_enemy` использует `find_nearest_hostile(..., true)` и
  сообщает дистанцию; `detect_magic` сканирует инвентари существ и
  `ItemPickup` на земле. `condition` понимает `requires_kind` (Trident of Fish
  Command), а `save_dc`/`save_ability` уже применяются к состояниям.
- Высокоуровневые: `MagicProfile.unarmored_ac_base` даёт Robe of the Archmagi
  КД 15 + Ловкость без доспеха; `spell_save_dc` из `magic.bonuses`
  прибавляется в `spell_save_dc_for`. `Rod of Resurrection` использует
  `spell: heal`, а `Ring of Djinni Summoning` — обычный `summon`-профиль
  с джинном на 1 час и одним зарядом в день.
- Реакции и спасброски: `Creature.reaction_available` сбрасывается в начале
  хода; `armor_class_against(ranged)` и третий аргумент
  `modify_incoming_damage(..., ranged)` различают дальнобойные атаки.
  `roll_saving_throw` в Player добавляет бонусы `saving_throws`, преимущество
  от Spellguard/Ring of Spell Turning и Evasion (Dex) с тратой заряда.
  Эффекты `spell` помечают развёрнутые состояния `_from_spell`, чтобы
  спасброски от заклинаний работали и для свитков/жезлов.
- Регенерация и анимированные предметы: `magic.regeneration_dice` /
  `regeneration_interval_sec` тикают в `_process` сервера и лечат через
  `receive_heal`. `Creature.timed_ac_bonus_*` даёт временный КД.
  `PlayerCharacter.animate_shield` снимает щит из левой руки, вешает бонус КД
  и возвращает щит по истечении времени; `dancing_sword` использует обычный
  `summon`-профиль с парящим мечом.
- Дальний бой (R1): `WeaponProfile.range_normal_ft`/`range_long_ft` и
  `ammunition_id` превращаются `WeaponTable` в `range_normal`, `range_long`,
  `thrown` и `ammunition`. `PlayerCharacter.attack_mode_for` выбирает
  `melee`/`thrown`/`ranged`/`long`/`out`; дальняя дистанция даёт помеху,
  выстрел тратит боеприпас, бросок тратит сам предмет. Визуал —
  `play_projectile` RPC. Атаки заклинаниями идут через
  `AbilityData.EffectKind.SPELL_ATTACK`/`AUTO_DAMAGE`, `spell_attack_bonus`
  и `at_will`; ячейку тратит `AbilityComponent` для любой способности с
  `spell_slot_level`, а не только для Smite.
- Навыки и смерть (D9a): `MagicProfile.skill_bonuses` и `skill_advantages`
  дают бонус/преимущество на активные проверки; `EquipmentState.skill_bonus`,
  `has_skill_advantage` и `has_stealth_disadvantage` собирают их с надетых
  предметов. `PlayerCharacter.roll_skill_check` возвращает d20, бонус, итог,
  преимущество/помеху и успех. `SkillChallenge` — интерактивный объект на E
  с проверкой, Сл и необязательной наградой; четыре стоят на арене.
  `Creature._handle_zero_hp` — виртуальный хук: монстры умирают сразу, игрок
  входит в состояние «при смерти». `apply_death_save` реализует успех на 10+,
  двойной провал на 1 и возврат 1 HP на 20; `magic.death_save_floor` (Periapt
  of Wound Closure) поднимает броски 9 и ниже до 10. Три успеха стабилизируют,
  три провала убивают; состояние синхронизируется `_death_state_sync`.
- Пассивные свойства: `MagicProfile.immunities`, `attacker_disadvantage`,
  `initiative_advantage`; `EquipmentState` собирает их с надетых и настроенных
  предметов. Инициатива с преимуществом учитывается CombatManager.
- Зелья силы великанов: `apply_strength_override(value, duration)` временно
  устанавливает Силу; `ability_modifier_for` берёт максимум из базового,
  предметного и временного значения.
- `damage_type` из оружия и эффектов предметов проходит в
  `PlayerCharacter.modify_incoming_damage`. `EquipmentState.has_resistance`
  собирает `magic.resistances` с надетых и настроенных предметов; сопротивление
  делит урон пополам и не складывается с яростью.
- `Player.use_item` проверяет владение, идентификацию, состояние, дистанцию,
  заряды и цель, затем расходует предмет или заряд.
- `CombatManager.request_item` проводит использование через action economy:
  действие, бонусное действие или свободное; цель проверяется по дистанции.
- UI: кнопка «Использовать» для расходников и заряженных предметов; для
  предметов с целью выбирается цель ЛКМ в бою.
- Добавлены зелье лечения, свиток лечения, алхимический огонь и жезл лечения
  (3 заряда, восстановление на рассвете). Всего 446 определений.
- Идентификация: неизвестный экземпляр показывает `custom_name`, скрывает
  описание и может быть опознан кнопкой «Опознать»; прототип не требует
  действия или предмета.

Критерий: зелье лечит и расходуется; свиток применяет эффект и исчезает;
жезл тратит заряд; нельзя использовать предмет мёртвым или вне своего хода.

### Фаза 5a — вес, валюта и лут

**Выполнено.**

- Кошелёк хранится в `balance_cp`; единственная валюта — динары,
  1 динар = 1 МП из правил (1 СП = 10, 1 ГП = 100). Стартовое золото
  переводится в динары, UI и подсказки показывают только их.
- `Inventory.total_weight()` и `ItemInstance.total_weight()` считают вес стеков;
  `Player.carrying_capacity()` = Сила × 15.
- Сервер не принимает предмет, если после добавления вес превысит
  грузоподъёмность; предмет остаётся в сундуке или на земле.
- UI показывает занятый и максимальный вес, а также вес и стоимость предмета.
- `LootTable` делает взвешенный бросок; скелет при смерти роняет зелье,
  алхимический огонь или стрелы.
- Штрафы скорости за encumbrance пока не включены.

Критерий: вес и стоимость считаются по экземплярам; перегруз не даёт подобрать
предмет; лут скелета появляется на земле; монеты форматируются без потери
точности.

### Фаза 5b — контейнеры, крафт, прочность и торговля

**Выполнено.**

- `ContainerProfile.slots_bonus` расширяет рюкзак: база 40 слотов, наборы +6,
  кошель +2, колчан +1, рюкзак +10, сумка хранения +20.
- `Inventory` хранит `capacity`; `Player._recalculate_capacity()` пересчитывает
  её после добавления, удаления и синхронизации.
- Сундуки остаются на базовых 40 слотах; контейнеры в них не расширяют чужой
  инвентарь.
- UI показывает «Слоты: занято / всего»; удаление сумки может уменьшить
  вместимость, уже лежащие предметы не выбрасываются.
- Крафт: `CraftingCatalog` читает `data/recipes/recipes.json`, проверяет
  инструмент, материалы, вес и место; рецепты — зелье лечения, антитоксин и
  алхимический огонь. Кнопки крафта в левой панели инвентаря.
- Прочность событийная, без постоянного износа: natural 1 изнашивает оружие,
  критическое попадание — броню или щит. `Damaged` даёт −1 к атаке/КД,
  `Broken` нельзя использовать; ремонт — кузнечные инструменты + железо или
  кожевенные инструменты + лён, вне боя.
- Торговля: `Merchant` у лагеря, серверный сток, покупка по `value_cp`,
  продажа за 50%; проверяются дистанция, деньги, вес, место и остаток.
- Сохранение инвентаря: `InventoryPersistence` пишет inventory + equipment +
  `balance_cp` в `user://inventories/<hash(nickname)>.json` на сервере,
  каждые 5 секунд и при выходе; при спавне состояние загружается и
  рассылается клиентам. Содержимое сундуков и предметы на земле не сохраняются.

Критерий контейнеров: добавление рюкзака увеличивает число слотов, удаление
возвращает базу, а переполнение по слотам/весу отклоняется сервером.
Критерий крафта: материалы и инструмент проверяются сервером, при успехе
материалы тратятся, результат появляется в рюкзаке.
Критерий прочности: natural 1 изнашивает оружие, критическое попадание — броню;
`Damaged` даёт штраф, `Broken` блокирует использование; ремонт восстанавливает
прочность и тратит материал.
Критерий торговли: покупка списывает деньги и уменьшает сток, продажа добавляет
деньги и возвращает предмет; перегруз и нехватка места отклоняются.
Критерий сохранения: инвентарь, экипировка и кошелёк переживают рестарт
сервера; повреждённый файл игнорируется.

## Тесты

| Проверка | Где |
|---|---|
| Валидность всех определений и манифеста SRD | `tools/validate_data.gd` / `tools/validate_item_data.gd` |
| SRD manifest: covered-записи существуют | `validate_data.gd` |
| Каждый стартовый id резолвится | `validate_data.gd` |
| 446 определений и совпадение `WeaponTable` с legacy-числами | `validate_data.gd` |
| Идемпотентность генератора | прогон дважды, `git diff --exit-code` |
| Стеки: слияние, разделение, разное состояние | `validate_data.gd` |
| Экземпляры: uid, перенос, split, v1/v2 payload | `validate_data.gd` |
| Экипировка: слоты, двуручное, кольца, требования, бонусы | `validate_data.gd` |
| Серверные отказы: чужой `uid`, издалека, без владения | `item_smoke.gd` |
| Использование: расход, заряды, эффект, action economy | `CombatFlowSmoke` |
| Идентификация неизвестного экземпляра | `CombatFlowSmoke` |
| Вес, стоимость, грузоподъёмность и лут | `validate_data.gd` / `CombatFlowSmoke` |
| Контейнеры: бонус слотов и пересчёт вместимости | `validate_data.gd` / `CombatFlowSmoke` |
| Крафт: каталог, материалы, инструмент и результат | `validate_data.gd` / `CombatFlowSmoke` |
| Прочность: пороги, штраф, broken и ремонт | `validate_data.gd` / `CombatFlowSmoke` |
| Торговля: цены, покупка, продажа, сток | `validate_data.gd` / `CombatFlowSmoke` |
| Сохранение инвентаря и экипировки | `validate_data.gd` |
| Совместимость v1-пейлоада | `item_smoke.gd` |
| Отдых: старт, отмена, прерывание уроном/движением/боем | `validate_data.gd` / `CombatFlowSmoke` |
| Длинный отдых: лагерь, один раз за матч | `CombatFlowSmoke` |
| Настройка только по короткому отдыху, лимит 3 | `validate_data.gd` / `CombatFlowSmoke` |
| Иконки: fallback при отсутствии файла | `UiSmoke` |
| Регрессия UI/боя | `UiSmoke`, `CombatFlowSmoke`, `AbilitySmoke` |
| Фигурки: заряд до рассвета, переиспользование, пара львов | `validate_data.gd` / `FigurineSmoke` |
| Bag of Beans: d100, триент, посадка и конечные заряды | `validate_data.gd` / `BagOfBeansSmoke` |

## Риски

- **Незакоммиченные правки.** `player.gd`, `inventory_panel.gd`, `game.gd` уже
  изменены. Фазы 2–3b трогают те же файлы; начинать их только после коммита
  текущей работы.
- **Объём SRD.** Сотни записей и длинные описания. Без генератора и манифеста
  покрытие быстро рассинхронизируется; тексты держим краткими.
- **Лицензия.** SRD 5.2 распространяется по CC BY 4.0; нужна атрибуция и
  отказ от не-SRD контента. Это не юридическая консультация.
- **Сеть.** Смена формата инвентаря ломает совместимость; версия в пейлоаде и
  импорт v1 обязательны.
- **UI.** Панель рассчитана на `{id, display_name, quantity}`; после фазы 2
  нужен слой представления `uid → ItemInstance → ItemDefinition`, иначе
  отображение unknown-id станет нормой.
- **Производительность.** Сотни `.tres` загружаются один раз и кэшируются;
  каталог не должен сканироваться на каждый кадр или клик. Иконки грузятся
  лениво через `ItemIconCache`, иначе весь арт окажется в памяти вместе с
  каталогом.
- **Отдых как эксплойт.** В арене можно отойти и восстановиться. Лагерь,
  ограничение «один длинный отдых за матч» и проверка врагов в радиусе 12
  сдерживают это, но тайминги придётся настраивать после первых плейтестов.
- **Тайминги отдыха.** 60 и 180 секунд — стартовая гипотеза; при коротких
  матчах длинный отдых может оказаться бесполезным, при долгих — обязательным.
  Длительности вынести в константы, а не в код игрока.

## Следующий шаг

SRD 1b закрыт: 446 определений, 428 covered, pending нет. Дальше — мастер мира
по `docs/plans/remaining-stages.md`; сопротивления, невидимость, полёт,
заклинания, фигурки и сумка бобов уже реализованы.
