# Handoff — remaining magic items

Статус на 2026-11-14: **446 предметов**, SRD-манифест **428 covered / 0 pending**.
Все под-батчи SRD закрыты. Следующие крупные подсистемы — призывы и
превращения; для них подготовлен отдельный handoff:
`docs/plans/summons-and-transformations.md`. S1 (посох питона), S2 (Bag of
Tricks), S3a (Elemental Gem), S3b (Figurine of Wondrous Power), S3c (Bag of
Beans), T1 (Gaseous Form), T2 (Growth / Diminution) и T3 (Polymorph) закрыты;
следующая крупная задача — мастер мира. Крафт, отдых, экипировка,
использование, контейнеры, прочность и ремонт уже работают. Этот файл — точка
входа для новой сессии.

Оставшиеся этапы — в `docs/plans/remaining-stages.md`.
Текущая фаза — механизация data-only предметов; прогресс и батчи D1–D7 —
в `docs/plans/data-only-item-effects.md`.

## Как начать новую сессию

1. Открой проект и прочитай этот файл.
2. Проверь текущее состояние:

```bash
godot --headless --path . --script res://tools/validate_data.gd
godot --headless --path . res://tools/CombatFlowSmoke.tscn
godot --headless --path . res://tools/UiSmoke.tscn
```

3. Проверь, что в `srd_manifest.json` больше нет `pending`-батчей; сейчас их 0.
4. Для каждого батча: JSON → генератор → валидатор → smoke-тесты → коммит.
5. В конце закрой все pending-под-батчи.

## Где что лежит

| Путь | Назначение |
|---|---|
| `data/items/source/magic_items.json` | Основная масса магических предметов |
| `data/items/source/weapons.json` | Магическое оружие (категория `weapon`) |
| `data/items/source/armor.json` | Магическая броня и щиты (категория `armor`) |
| `data/items/source/consumables.json` | Зелья и свитки |
| `data/items/srd_manifest.json` | Покрытие SRD; здесь живёт `magic_items_remaining` |
| `data/items/SRD_LICENSE.md` | Атрибуция CC BY 4.0 |
| `tools/generate_item_data.gd` | JSON → `data/items/*.tres` |
| `tools/validate_data.gd` | Проверка определений и манифеста |
| `scripts/items/item_definition.gd` | Схема определения |
| `scripts/items/equipment_state.gd` | Бонусы, attunement, set-бонусы |
| `scripts/items/item_effect_resolver.gd` | `heal` / `damage` / `condition` |
| `scripts/player.gd` | Серверное использование, крафт, атака/урон |

## Правила категорий

- Кольца, амулеты, посохи, жезлы, чудесные предметы, артефакты, магические
  контейнеры → `category: "magic_item"`.
- Магическое оружие → `category: "weapon"` + `tags: ["magical"]` + `magic`.
- Магическая броня/щит → `category: "armor"` + `tags: ["magical"]` + `magic`.
- Зелья и свитки → `category: "consumable"`.

Подкатегории `magic_item`: `ring`, `amulet`, `staff`, `wand`, `rod`,
`wondrous`, `artifact`, `magic_container`.

## Как описывать механику

### Пассивный бонус

```json
"magic": {
  "requires_attunement": true,
  "charges_max": 0,
  "recharge": "none",
  "bonuses": [
    { "stat": "ac", "value": 1 },
    { "stat": "saving_throws", "value": 1 }
  ]
}
```

Поддерживаемые `stat`: `ac`, `attack`, `damage`, `saving_throws`, `ability`.
Условия: `always`, `unarmored`, `no_shield`, `set`.
`set` — установка характеристики (например, Сила 19); `total_bonus` его не
складывает, этим занимается `EquipmentState.ability_score_override`.

Сопротивления задаются отдельным массивом:

```json
"magic": {
  "requires_attunement": true,
  "charges_max": 0,
  "recharge": "none",
  "resistances": ["cold"],
  "bonuses": []
}
```

Поддерживаемые типы: `acid`, `bludgeoning`, `cold`, `fire`, `force`,
`lightning`, `necrotic`, `piercing`, `poison`, `psychic`, `radiant`,
`slashing`, `thunder`. Сопротивление работает только на надетом и настроенном
предмете; `PlayerCharacter.modify_incoming_damage` делит урон пополам, не
складываясь с яростью.

### Используемый предмет с зарядами

```json
"use": {
  "action": "action",
  "target": "creature",
  "range_ft": 60,
  "effects": [{ "type": "damage", "dice": "8d6", "damage_type": "fire" }],
  "consumes": false,
  "charges_cost": 1
},
"magic": {
  "requires_attunement": true,
  "charges_max": 7,
  "recharge": "dawn",
  "bonuses": []
}
```

Поддерживаемые эффекты: `heal`, `damage`, `condition` (`frightened`, `turned`,
`invisible`, `charmed`, `poisoned`, `restrained`, `paralyzed`, `stunned`),
`flight`, `temp_hp`, `invulnerability`, `haste`. Плюс `spell` — именованный
алиас, который разворачивается в эти же эффекты через `SpellEffectCatalog`. `target`: `self`,
`creature`, `none`. `point` пока не поддерживается. Спасброски, AoE и баффы не
моделируются — не обещай их в данных. У `damage` поле `damage_type` проходит в
`modify_incoming_damage`, поэтому сопротивления предметов работают и для
зелий/свитков.

Невидимость задаётся так:

```json
{
  "type": "condition",
  "condition": "invisible",
  "duration": 3600.0,
  "break_on_attack": true,
  "break_on_damage": true
}
```

`break_on_attack`/`break_on_damage` описывают источник: зелье снимается при
атаке и уроне, кольцо/плащ — нет. Невидимое существо скрывает модель и не
выбирается враждебным ИИ/целями, пока эффект активен.

Полёт задаётся эффектом:

```json
{ "type": "flight", "duration": 3600.0, "speed_ft": 30 }
```

`speed_ft` необязателен: без него используется скорость цели. В полёте Space
поднимает, Shift опускает, гравитация не действует.

Именованные заклинания:

```json
{ "type": "spell", "spell": "fear" }
{ "type": "spell", "spell": "fly", "speed_ft": 60 }
```

`SpellEffectCatalog` знает `fear`, `invisibility`, `fly`, `charm_person`,
`charm_monster`, `animal_friendship`, лечебные и уронные заклинания. Параметры
предмета (`duration`, `speed_ft`, `break_on_*`) накладываются поверх каталога.
Очарованное существо не выбирает очаровавшего его персонажа враждебной целью.

Бонусные кости урона магического оружия задаются на уровне предмета:

```json
"bonus_damage": { "dice": "2d6", "type": "fire" }
"bonus_damage": { "dice": "2d10", "type": "radiant", "vs": ["fiend", "undead"] }
```

`type` можно опустить — тогда используется тип урона оружия. `vs` ограничивает
бонус видами существ (`undead`, `fiend`, `dragon`, `giant` и другие из
`Creature.KIND_KEYS`). Критическое попадание удваивает кости бонуса.

Пассивные боевые свойства задаются в `magic`:

```json
"magic": {
  "requires_attunement": true,
  "charges_max": 0,
  "recharge": "none",
  "immunities": ["restrained", "paralyzed"],
  "attacker_disadvantage": true,
  "initiative_advantage": true,
  "bonuses": [{ "stat": "saving_throws", "value": 1 }]
}
```

### Расходник

```json
"use": {
  "action": "bonus",
  "target": "self",
  "effects": [{ "type": "heal", "dice": "2d4", "bonus": 2 }],
  "consumes": true
}
```

### Предмет без механики

Если эффект пока не реализован (полёт, невидимость, сопротивление, тёмное
зрение, преимущество), добавляй предмет с `description`, но без `use` и без
выдуманных бонусов. Лучше честно «пока без механики», чем неверная цифра.
При необходимости добавь новый тип эффекта в `ItemEffectResolver` отдельной
задачей.

## Порядок добавления батча

1. **Манифест.** Держи в `srd_manifest.json` отдельный под-батч на каждый заход.
   Сейчас pending-батчей нет. Если добавляешь новую партию — создай новый
   под-батч и не раздувай существующие.
2. **JSON.** Добавь предметы в нужный source-файл. `id` — стабильный snake_case,
   `name` — русский, `name_en` — английский.
3. **Генератор.**
   ```bash
   godot --headless --path . --script res://tools/generate_item_data.gd
   ```
4. **Манифест covered.** Перенеси готовые id в covered-под-батч; `validate_data`
   проверит, что они есть в `ItemDatabase`.
5. **Валидатор.**
   ```bash
   godot --headless --path . --script res://tools/validate_data.gd
   ```
6. **Smoke.**
   ```bash
   godot --headless --path . res://tools/CombatFlowSmoke.tscn
   godot --headless --path . res://tools/UiSmoke.tscn
   godot --headless --path . res://tools/AbilitySmoke.tscn
   godot --headless --path . --script res://tools/profile_io_smoke.gd
   ```
7. **Идемпотентность.** Повторный запуск генератора не должен менять `.tres`.
8. **Документация.** Обнови число предметов в `README.md` и
   `docs/decisions/2026-11-10-item-system.md`.
9. **Коммит.** Один батч — один коммит.

## Критерий готовности SRD

- В `srd_manifest.json` не осталось `pending`-батчей.
- Каждый covered id существует в `ItemDatabase`.
- Нет дублей id; генератор 0 ошибок.
- Все smoke-тесты зелёные.
- `README` и decision-doc показывают актуальное число предметов.

## Частые ошибки

- Забыть `armor`-профиль для `category: "armor"` или `weapon` для оружия —
  `ItemDefinition.validate()` упадёт.
- Поставить `max_stack > 1` оружию/броне/заряженному предмету — нельзя.
- Использовать `condition`, которого нет в `_condition_met` (`vs_ranged`,
  `min_level` пока не реализованы).
- Дать магическому предмету `requires_attunement: true`, но забыть, что бонусы
  тогда применяются только после короткого отдыха.
- Для магического оружия забыть `magic.bonuses` `attack`/`damage` — предмет
  будет просто обычным оружием.
- Для щита/брони ожидать, что `armor.magic_bonus` сам применится: сейчас бонус
  к КД задаётся через `magic.bonuses` (`stat: "ac"`).

## Рекомендуемые батчи

1. ✅ **Rings** — закрыто: 22 кольца SRD (21 добавлено, `ring_of_protection` был
   в ядре). Почти все data-only; `ring_of_the_ram` использует `damage` за 1 заряд.
2. ✅ **Wondrous** — закрыто: 30 предметов (плащи, сапоги, перчатки, очки,
   шлемы, подвески, верёвка, летающие предметы). Механику получили
   `periapt_of_health`, `circlet_of_blasting` и `pipes_of_haunting`; остальные
   data-only. Позже в тот же covered-батч добавлены 9 фигурок чудесной силы
   и сумка бобов (446 предметов, 428 covered).
3. ✅ **Weapons/armor** — закрыто: 30 предметов (Adamantine/Mithral, Elven Chain,
   Glamoured Studded Leather, Dragon Scale Mail, Dwarven Plate, Sentinel и
   Spellguard Shield, Flame Tongue, Frost Brand, Sun Blade, Dragon/Giant Slayer,
   Javelin of Lightning, Dagger of Venom, Berserker Axe, Holy Avenger, Oathbow
   и другие). Числовые +1/+2/+3 бонусы применяются; сопротивления работают у
   `boots_of_the_winterlands`, `brooch_of_shielding` и
   `armor_of_invulnerability`, остальные кости и ауры пока data-only.
4. ✅ **Wands/staves/rods** — закрыто: 28 предметов (7 стержней, 9 посохов,
   12 жезлов). Числовые бонусы, лечение/урон/испуг работают; Staff of Power,
   Staff of Striking, Staff of the Magi, Staff of the Woodlands, Staff of Thunder
   and Lightning, Staff of Withering и Rod of Lordly Might бьют как посох/булава.
5. ✅ **Potions/scrolls** — закрыто: 17 зелий/масел и 11 свитков. Свитки лечения
   и урона, `potion_of_poison`, `spell_scroll_heal`, невидимость и полёт
   работают через `ItemEffectResolver`; баффы и временные HP пока data-only.
6. ✅ **Artifacts/high-tier** — закрыто: 30 предметов. В SRD 5.2.1 только один
   artifact — `dragon_orb`; в батч также вошли оставшиеся легендарные/очень
   редкие предметы: Vorpal Sword, Hammer of Thunderbolts, Armor of
   Invulnerability, Robe of the Archmagi, Talisman-предметы, Sphere of
   Annihilation, Mysterious Deck и магические боеприпасы.

Не пытайся закрыть весь список за один заход: 20–30 предметов на батч
проверяются быстрее и не ломают существующие числа.

## После SRD

- ✅ **Сопротивления.** `magic.resistances` + `EquipmentState.has_resistance`;
  `damage_type` проходит от оружия и эффектов предметов в
  `PlayerCharacter.modify_incoming_damage`.
- ✅ **Невидимость.** `condition: invisible` с `break_on_attack`/`break_on_damage`;
  скрывает модель и исключает существо из враждебного таргетинга. Работает у
  Ring of Invisibility, Cloak of Invisibility и Potion of Invisibility.
- ✅ **Полёт.** `effect: flight` с `duration` и `speed_ft`; гравитация
  отключается, Space поднимает, Shift опускает. Работает у Potion of Flying,
  Winged Boots, Wings of Flying и Broom of Flying. Летающие призывы используют
  врождённый `fly_speed_ft` в статблоке и парят над землёй.
- ✅ **Заклинания и очарование.** `effect: spell` + `SpellEffectCatalog`;
  `condition: charmed` не даёт очарованному выбирать очаровавшего целью.
  Работает у Staff of Charming, Rod of Rulership и Potion of Animal Friendship.
- ✅ **Отравление и опутанность.** `poisoned` даёт помеху на атаки, `restrained`
  обнуляет движение и даёт преимущество атакующим. Работает у Potion of Poison
  и Wand of Web (`spell: web`).
- ✅ **Паралич и оглушение.** `paralyzed`/`stunned` отнимают действие, бонусное
  действие и движение; парализованную цель бьют критически в ближнем бою.
  Работает у Wand of Paralysis, Wand of Binding и Rod of Lordly Might.
- ✅ **Временные HP и баффы.** `temp_hp`, `invulnerability`, `haste`. Работают у
  Potion of Heroism (10 временных HP), Potion of Invulnerability (сопротивление
  всему урону) и Potion of Speed (двойная скорость и +2 КД).
- ✅ **Бонусные кости оружия.** `bonus_damage` с `dice`, `type` и `vs`. Работают
  Flame Tongue, Frost Brand, Vicious Weapon, Sword of Wounding, Holy Avenger,
  Dragon/Giant Slayer, Sun Blade, Mace of Disruption и Thunderous Greatclub.
- ✅ **Пассивные боевые свойства.** `immunities`, `attacker_disadvantage`,
  `initiative_advantage`. Работают Ring of Free Action, Cloak of Displacement,
  Stone of Good Luck, Sentinel Shield и Weapon of Warning.
- ✅ **Зелья силы великанов.** `strength_override` с `value` и `duration`.
  Шесть зелий устанавливают Силу 21/23/23/25/27/29 на 1 час.
- ✅ **Data-only батчи D1–D4.** D1: `boots_of_speed`, `boots_of_levitation`,
  `ring_of_warmth`, полная таблица `wand_of_wonder` и `apply_to: "self"` для
  случайных таблиц. D2: срабатывания при попадании (`staff_of_striking`,
  `staff_of_withering`, `sword_of_life_stealing`, `sword_of_sharpness`).
  D3: временные сопротивления, иммунитеты, бонус оружию, очарование и снятие
  отравления (`potion_of_resistance`, `oil_of_sharpness`,
  `oil_of_slipperiness`, `philter_of_love`, `potion_of_vitality`).
  D4: `ring_of_jumping`, `ring_of_feather_falling`, `eyes_of_the_eagle`
  и серверный урон от падения. D4b: вода/плавание, гора/лазание, день/ночь
  и тёмное зрение; закрыты `slippers_of_spider_climbing`,
  `gloves_of_swimming_and_climbing`, `ring_of_swimming`,
  `ring_of_water_walking`, `goggles_of_night`, `potion_of_climbing`,
  `potion_of_water_breathing`, `boots_of_striding_and_springing`.
  D5 (частично): `wand_of_enemy_detection`, `wand_of_magic_detection`,
  `necklace_of_adaptation`, `rod_of_alertness`, `trident_of_fish_command`.
  D6 (частично): `adamantine_chain_mail`, `mithral_chain_mail`,
  `armor_of_resistance`, `armor_of_vulnerability`, `arrow_catching_shield`,
  `shield_of_missile_attraction`, `spellguard_shield`, `ring_of_evasion`,
  `ring_of_spell_turning`, уязвимость и иммунитет к критам, реакции и
  спасброски от заклинаний. D7 (частично): `ring_of_resistance`,
  `rod_of_resurrection`, `ring_of_animal_influence`,
  `robe_of_the_archmagi`, `ring_of_djinni_summoning`. D8: `ring_of_regeneration`,
  `animated_shield`, `dancing_sword`. D9a: активные проверки навыков и
  спасброски от смерти; `boots_of_elvenkind`, `gloves_of_thievery`,
  `periapt_of_wound_closure`. Осталось 33 data-only магических
  предмета, разбитых на остатки D5–D7, D9b–D9c и D10 в
  `docs/plans/data-only-item-effects.md`.
- Дальше: добивать data-only предметы по плану, добавлять новые
  заклинания в каталог и балансировать существующие эффекты.
- Тесты: `validate_data.gd` проверяет данные сопротивлений, невидимость, полёт,
  spell-каталог и очарование; `CombatFlowSmoke` — интеграцию с игроком,
  настройкой, визуалом, физикой и таргетингом.
