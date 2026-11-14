# Handoff — новая сессия (2026-11-14)

Точка входа для следующей сессии. HEAD на момент подготовки: **`503beb4`**.
В SRD-манифесте **446 предметов / 428 covered / 0 pending**. Механизация
data-only предметов: **36 осталось**.

## Быстрый старт

```powershell
# Валидатор данных и базовые smoke-тесты
& 'H:\Godot\Godot_v4.7.2-stable_win64.exe\Godot_v4.7.2-stable_win64_console.exe' `
  --headless --path . --script res://tools/validate_data.gd

& 'H:\Godot\Godot_v4.7.2-stable_win64.exe\Godot_v4.7.2-stable_win64_console.exe' `
  --headless --path . res://tools/CombatFlowSmoke.tscn

& 'H:\Godot\Godot_v4.7.2-stable_win64.exe\Godot_v4.7.2-stable_win64_console.exe' `
  --headless --path . res://tools/TestArenaSmoke.tscn

& 'H:\Godot\Godot_v4.7.2-stable_win64.exe\Godot_v4.7.2-stable_win64_console.exe' `
  --headless --path . res://tools/UiSmoke.tscn
```

Полный набор smoke-тестов:

```text
CombatFlowSmoke, TestArenaSmoke, UiSmoke, AbilitySmoke,
TransformationSmoke, SummonSmoke, FigurineSmoke,
BagOfBeansSmoke, profile_io_smoke
```

Генератор после правок данных:

```powershell
& 'H:\Godot\Godot_v4.7.2-stable_win64.exe\Godot_v4.7.2-stable_win64_console.exe' `
  --headless --path . --script res://tools/generate_item_data.gd
```

Проверка идемпотентности — сравнить SHA256 всех `data/items/*.tres` до и после
повторного запуска генератора. В конце батча должно быть `IDEMPOTENT`.

## Что сделано в этой сессии

### Data-only батчи

| Батч | Предметы | Коммит |
|---|---|---|
| D1 | Wand of Wonder, Boots of Speed/Levitation, Ring of Warmth, `apply_to` | `5d04302` |
| D2 | Staff of Striking/Withering, Sword of Life Stealing/Sharpness, on-hit слой | `be6dd75` |
| D3 | Potion of Resistance, Oil of Sharpness/Slipperiness, Philter of Love, Potion of Vitality | `ac5c4cb` |
| D4 | Ring of Jumping, Ring of Feather Falling, Eyes of the Eagle, урон от падения | `b039930` |
| D4b | Вода, лазание, день/ночь, тёмное зрение, 8 предметов | `b7cb8d8` |
| D5 | Wand of Enemy/Magic Detection, Necklace of Adaptation, Rod of Alertness, Trident of Fish Command | `57f3bbe` |
| D6 | Adamantine/Mithral, Armor of Resistance/Vulnerability, Arrow-Catching/Missile/Spellguard, Ring of Evasion/Spell Turning | `96ae6fb`, `e861530` |
| D7 | Ring of Resistance, Rod of Resurrection, Ring of Animal Influence, Robe of the Archmagi, Ring of Djinni Summoning | `0d64c48` |
| D8 | Ring of Regeneration, Animated Shield, Dancing Sword | `503beb4` |

### Новые системы, которые уже есть

- Data-driven эффекты `ItemEffectResolver`: heal, damage, condition, flight,
  temp HP, invulnerability, haste, strength/jump/climb, resistance,
  status_immunity, weapon_bonus, clear_condition, water_breathing,
  detect_enemy, detect_magic, animated_shield, transform, spell-aliases,
  `apply_to: self`, `requires_kind`, `save_dc`/`save_ability`.
- `RandomEffectTable` (Bag of Beans, Wand of Wonder).
- `MagicProfile` passives: bonus damage, resistances, vulnerabilities,
  immunities, crit immunity, feather fall, climb/swim/water walking/breathing,
  darkvision, speed floor, unarmored AC, spell save DC, ranged AC/resistance,
  spell save advantage/turning, evasion, regeneration, on-hit properties.
- Движение: плавание, хождение по воде, утопление, лазание по стенам,
  падение и Feather Fall, прыжок, day/night и личный свет тёмного зрения.
- Бой: on-hit заряды, уязвимость/сопротивление, крит-иммунитет, реакции,
  ranged AC/урон, спасброски с преимуществом/Evasion.
- Предметы: анимированный щит, регенерация, призывы (джинн, танцующий меч),
  детекция врагов/магии, КС заклинаний.

## Осталось 36 data-only предметов

### Навыки, личность, защита разума (7)

`boots_of_elvenkind`, `gloves_of_thievery`, `helm_of_comprehending_languages`,
`hat_of_disguise`, `periapt_of_wound_closure`,
`amulet_of_proof_against_detection_and_location`, `ring_of_mind_shielding`.

Что нужно: проверки Скрытности/Ловкости рук, языки, маскировка, спасброски от
смерти, защита от divination/чтения мыслей.

### Физические объекты, еда и связь (6)

`rope_of_climbing`, `decanter_of_endless_water`, `bead_of_nourishment`,
`sending_stones`, `immovable_rod`, `wand_of_secrets`.

Что нужно: динамические объекты в мире (верёвка, вода, неподвижный стержень),
голод, сообщения между игроками, секретные двери/ловушки.

### Восприятие и скрытность (3)

`ring_of_x_ray_vision`, `lantern_of_revealing`, `potion_of_clairvoyance`.

Что нужно: «кто кого видит», рентген, развеивание невидимости в свете,
наблюдение/скраинг.

### Реакции и заклинания (1)

`rod_of_absorption` — учёт уровней поглощённых заклинаний.

### Оружие и броня (3)

`oathbow`, `ammunition_of_slaying`, `plate_armor_of_etherealness`.

Что нужно: состояние «поклявшийся враг», расход боеприпасов, эфирность.

### Артефакты и высокоуровневые (16)

`ring_of_shooting_stars`, `ring_of_elemental_command`,
`ring_of_spell_storing`, `ring_of_telekinesis`, `ring_of_three_wishes`,
`rod_of_security`, `staff_of_swarming_insects`, `wand_of_the_war_mage_plus_1`,
`wand_of_the_war_mage_plus_2`, `wand_of_the_war_mage_plus_3`, `dragon_orb`,
`talisman_of_pure_good`, `talisman_of_ultimate_evil`, `sphere_of_annihilation`,
`talisman_of_the_sphere`, `mysterious_deck`.

Что нужно: выбор режима/заклинаний, хранение заклинаний, «Желание»,
демиплан, разлом, карты, ауры, spell attack.

## Рекомендуемый следующий порядок

1. **D9a — навыки и смерть.** Активные проверки навыков (Скрытность,
   Ловкость рук, Восприятие, Атлетика) + death saves + Periapt of Wound
   Closure + Boots of Elvenkind + Gloves of Thievery.
2. **D9b — физические объекты.** `WaterVolume` уже есть: decanter может
   создавать воду. Затем верёвка, immovable rod, bead/sending stones,
   скрытые объекты для wand of secrets.
3. **D9c — восприятие.** Рентген, lantern of revealing, clairvoyance,
   mind shielding/amulet of proof.
4. **D10 — артефакты.** Ring of Shooting Stars, Elemental Command,
   Spell Storing, Three Wishes, dragon orb, talismans, sphere, deck.

Не смешивать батчи. Один батч — один коммит.

## Правила

1. Сначала данные и существующие примитивы; новый код — только если без него
   предмет нельзя честно механизировать.
2. Не обещать в `description` того, чего нет. Если часть эффекта не
   реализована, писать это прямо.
3. Для случайных таблиц — `random_effect` и `apply_to`.
4. После батча: генератор → `validate_data` → все smoke → идемпотентность →
   README/decision-doc/handoff → коммит.
5. UI-подсказки и описания должны совпадать с фактической механикой.

## Где что лежит

| Путь | Назначение |
|---|---|
| `data/items/source/*.json` | источники предметов |
| `data/items/*.tres` | 446 сгенерированных определений |
| `data/items/srd_manifest.json` | покрытие SRD |
| `tools/generate_item_data.gd` | JSON → `.tres` |
| `tools/validate_data.gd` | валидатор + smoke данных |
| `scripts/items/item_effect_resolver.gd` | все исполняемые эффекты |
| `scripts/items/magic_profile.gd` | пассивные свойства магии |
| `scripts/items/equipment_state.gd` | бонусы, сопротивления, слоты |
| `scripts/creatures/creature.gd` | статусы, спасброски, реакции |
| `scripts/player.gd` | движение, вода, лазание, КД, спасброски, регенерация |
| `scripts/world/water_volume.gd` | водоём |
| `scripts/world/day_night_cycle.gd` | солнце/темнота |
| `scenes/Game.tscn` | арена, вода, гора, day/night |
| `scenes/Player.tscn` | игрок и `DarkvisionLight` |
| `docs/decisions/2026-11-10-item-system.md` | архитектура предметов |
| `docs/plans/data-only-item-effects.md` | полный список батчей D1–D8 |

## Известные ограничения

- `Ring of Spell Turning` помечает отражение, но не перенаправляет эффект
  в кастера.
- `Shield of Missile Attraction` не реализует проклятие-притяжение.
- `Arrow-Catching Shield` не реализует реакцию-перехват по союзнику.
- Регенерация в прототипе раз в минуту, в SRD — раз в 10 минут.
- `Dancing Sword` — союзник-существо, а не объект с отдельной логикой.
- Есть только один тип воды и одна гора; вода не имеет течения/глубины.
- Нет проверок навыков, смерти через death saves, языков, голода и чата.
- `animate_shield` возвращает щит только если левая рука свободна.
- Мультиплеер проверяется headless, без реального второго peer'а.

## Если возвращаться к мастеру мира

М1 (серверный `WorldMasterService`) всё ещё не начат; см.
`docs/plans/remaining-stages.md`. Data-only предметы и мастер мира не должны
идти одним коммитом.
