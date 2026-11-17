# Handoff — новая сессия (2026-11-14)

Точка входа для следующей сессии. HEAD — коммит **D10c**. В SRD-манифесте
**446 предметов / 428 covered / 0 pending**. Механизация data-only предметов:
**0 осталось** (D9a–D9c2, D10a, D10b и D10c закрыты). Дальний бой R1 закрыт:
оружие, боеприпасы и три дальнобойных заклинания.

**M1 (мастер мира) закрыт 2026-11-14.** Этапы B (52 монстра, CR 0–5), C
(режим мастера), D (23 заклинания 0–3 круга, заклинания монстров),
E (сохранение сессии), F (туман войны) и G (энкаунтеры, триггеры, диалоги)
закрыты. **Прокачка обучения закрыта 2026-11-15**: способности и заклинания
открываются выборами при повышении уровня, подготовка удалена.

Этап H (mobile / touch) **вычеркнут из текущего плана** — к нему не
возвращаемся, пока не будет отдельного решения. **D9b–D9c2 и D10a закрыты
2026-11-17**: физические предметы, еда, послания, восприятие, защита разума,
языки, маскировка и часть артефактов механизированы. Следующая работа —
**D10b закрыт 2026-11-17** (сфера, талисманы, телекинез, хранение заклинаний,
убежище), **D10c закрыт 2026-11-17** (поглощение, клятвенный лук, боеприпас
убийства, доспех эфирности). Очередь data-only предметов пуста; один батч —
один коммит, не смешивать с мастером и монстрами.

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
BagOfBeansSmoke, D9bSmoke, D9b2Smoke, D9cSmoke, D9c2Smoke, D10aSmoke, D10bSmoke,
D10cSmoke, WorldMasterSmoke, MonsterSmoke, MasterUiSmoke,
SpellSmoke, SessionSaveSmoke, VisibilitySmoke, EncounterSmoke, DialogueSmoke, profile_io_smoke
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
| D9a | Активные проверки навыков, death saves, Boots of Elvenkind, Gloves of Thievery, Periapt of Wound Closure | `175010d` |
| R1 | Дальний бой: normal/long, помеха, боеприпасы, метательное, снаряды; Fire Bolt, Eldritch Blast, Magic Missile | этот батч |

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
- Навыки и смерть (D9a): `PlayerCharacter.roll_skill_check` (характеристика,
  мастерство, бонусы предметов, преимущество/помеха), `SkillChallenge` на
  арене (E), `magic.skill_bonuses`/`skill_advantages`/`death_save_floor`,
  спасброски от смерти с состоянием «при смерти», стабилизацией и
  синхронизацией `_death_state_sync`.
- Дальний бой (R1): `attack_mode_for` (melee/thrown/ranged/long/out),
  `range_normal`/`range_long`, помеха на дальней дистанции, расход
  боеприпасов и метательного оружия, `play_projectile`, атаки заклинаниями
  `SPELL_ATTACK`/`AUTO_DAMAGE`, `at_will`, расход ячеек в AbilityComponent.
  Новые способности: Fire Bolt (волшебник), Eldritch Blast (колдун),
  Magic Missile (чародей).
- Мастер мира (M1): `WorldMasterService` и `MasterCommand` в сцене `Game`;
  серверные операции `spawn`, `despawn`, `possess`, `release`, `attack`,
  `teleport`, `give`, `fight`, `endfight`, `note`, `list`; `Creature.master_controlled`
  останавливает AI на ходу существа; `PlayerCharacter.master_teleport_at`.
- Монстры (B1–B4): `MonsterDefinition`/`MonsterAction`/`MonsterTrait`,
  `MonsterCatalog`, `MonsterCreature`, `AIProfile`; JSON → `.tres` генератор,
  `validate_monster_data`, `MonsterSmoke`; 51 вид CR 0–5, сопротивления,
  мультиатака, Pack Tactics, дальний AI, снаряды, боеприпасы, регенерация и
  полёт.
- Режим мастера (C): `MasterPanel`, свободная камера, палитра 51 монстра,
  инспектор с заметкой, панель боя, `control_locked`; `MasterUiSmoke`.
- Заклинания (D1–D4): `SpellDefinition`/`SpellCatalog`/`SpellAdapter`,
  `SpellArea`, `SpellTemplate`, `data/spells`, генератор и валидатор,
  `SpellSmoke`, `SpellPanel`; 23 заклинания 0–3 круга, ячейки из
  `AbilityComponent`, upcast, спасброски, лечение, условия, концентрация,
  площади, мультицель и заклинания монстров (жрец).
- Обучение (2026-11-15): `scripts/character/learning.gd` — стартовый набор
  1 уровня (способности с `min_level <= 1`, все заговоры, первые два
  заклинания 1 круга) и 2 выбора за каждый уровень после 1-го. Выборы
  валидируются на сервере (`Learning.validate`), хранятся в payload как
  `learn_abilities`/`learn_spells`/`learning_bonus`; старые сейвы получают всё
  доступное уровню. Подготовка заклинаний и чекбоксы `SpellPanel` удалены:
  выученное кастуется сразу. Решения:
  `docs/decisions/2026-11-15-ability-spell-progression.md`; покрытие —
  `AbilitySmoke`, `SpellSmoke`, `SessionSaveSmoke`.
- Сессия (E): `SessionSaveService`, снимок персонажей (включая обучение)/
  мира/предметов/сундуков и заметок мастера; кнопки в Esc-меню; версия
  формата; `SessionSaveSmoke`.
- Туман войны (F): `VisibilityService`, дистанция/линия взгляда/невидимость,
  укрытие для дальних атак, режим мастера и `reveal`/`hide`;
  `VisibilitySmoke`.
- Энкаунтеры/диалоги (G): `EncounterDefinition`/`EncounterService`,
  `DialogueDefinition`/`DialogueService`/`DialoguePanel`/`DialogueNpc`,
  панель мастера со стартом/сбросом; `EncounterSmoke`, `DialogueSmoke`.
- Физические предметы (D9b, 2026-11-17): `Rope of Climbing` даёт лазание,
  `Decanter of Endless Water` создаёт `WaterVolume` через новый
  `Game.spawn_water_volume`, `Immovable Rod` фиксируется в воздухе
  (`Game.toggle_immovable_rod`), `Wand of Secrets` раскрывает скрытые тайники
  (`LootChest.hidden`/`reveal`, группа `secret_objects`). Новые эффекты
  `create_water`, `immovable_rod`, `detect_secret`; `D9bSmoke`.
- Еда и послания (D9b2, 2026-11-17): `PlayerCharacter.food_days` (0–7),
  эффект `nourish` у бус и рационов, длинный отдых тратит день и без еды
  запрещён (`no_food`). `SendingStonePanel` и `request_sending_message`:
  текст до 280 символов всем игрокам, 1 заряд до рассвета, в бою нельзя.
  `food_days` сохраняется в сейве; история сообщений — нет. `D9b2Smoke`.
- Восприятие и разум (D9c, 2026-11-17): эффекты `x_ray_vision`,
  `reveal_invisible`, `clairvoyance`; `VisibilityService` учитывает рентген,
  ауру проявления и бонус обзора; `MagicProfile.divination_blocked` скрывает
  магию носителя от `detect_magic`. `D9cSmoke`.
- Языки и маскировка (D9c2, 2026-11-17): `DialogueDefinition.language`,
  `derived.languages`, `PlayerCharacter.understands_language`; шлем понимания
  языков открывает эльфийский диалог `ElvenWanderer`, шляпа маскировки меняет
  имя на «Неизвестный» (`magic.disguise_self`). `D9c2Smoke`.
- Артефакты A (D10a, 2026-11-17): `bonuses: spell_attack` у трёх жезлов;
  `ring_of_shooting_stars` (4d6 огня за 2 заряда), `ring_of_elemental_command`
  (сопротивление огню), `ring_of_three_wishes` и `mysterious_deck` через
  `random_effect`, `staff_of_swarming_insects` и `dragon_orb` через призывы.
  `D10aSmoke`.
- Артефакты B (D10b, 2026-11-17): кольцо хранения заклинаний с панелью
  `stored_spells`, телекинез через `Creature.force_move`, убежище стержня как
  длинный отдых, талисманы с `destroy` (спасбросок Ловкости СЛ 20), сфера
  аннигиляции как серверный объект (8d10 силой) и талисман сферы
  (`sphere_control_advantage`). `D10bSmoke`.
- Последние data-only (D10c, 2026-11-17): `rod_of_absorption` с
  `absorbed_levels` и `try_absorb_spell`; `oathbow` с заклятым врагом,
  +3d6 и помехой другому оружию; `ammunition_of_slaying` (+6d10 силой по
  драконам); `plate_armor_of_etherealness` с 10-минутной эфирностью.
  `D10cSmoke`. Решения: `docs/decisions/2026-11-17-remaining-data-items.md`.

## Очередь data-only предметов — ✅ закрыта

### Навыки, личность, защита разума — ✅ закрыто (D9a/D9c/D9c2)

`boots_of_elvenkind`, `gloves_of_thievery`, `periapt_of_wound_closure`,
`amulet_of_proof_against_detection_and_location`, `ring_of_mind_shielding`,
`helm_of_comprehending_languages` и `hat_of_disguise` механизированы.

### Физические объекты, еда и связь — ✅ закрыто (D9b/D9b2)

`rope_of_climbing`, `decanter_of_endless_water`, `immovable_rod`,
`wand_of_secrets`, `bead_of_nourishment` и `sending_stones` механизированы;
`rations` теперь тоже еда. Решения:
`docs/decisions/2026-11-17-physical-item-objects.md` и
`docs/decisions/2026-11-17-food-and-messages.md`.

### Восприятие и скрытность — ✅ закрыто (D9c)

`ring_of_x_ray_vision`, `lantern_of_revealing`, `potion_of_clairvoyance`
механизированы. `ring_of_mind_shielding` и
`amulet_of_proof_against_detection_and_location` закрывают защиту разума.
Решения: `docs/decisions/2026-11-17-perception-mind.md`.

### Реакции и заклинания — ✅ закрыто (D10c)

`rod_of_absorption` — учёт уровней поглощённых заклинаний и превращение запаса
во временную ячейку.

### Оружие и броня — ✅ закрыто (D10c)

`oathbow`, `ammunition_of_slaying`, `plate_armor_of_etherealness`.

### Артефакты — ✅ закрыто (D10a/D10b)

D10a: `wand_of_the_war_mage_plus_1/2/3`, `ring_of_shooting_stars`,
`ring_of_elemental_command`, `ring_of_three_wishes`,
`staff_of_swarming_insects`, `dragon_orb`, `mysterious_deck`.

D10b: `ring_of_spell_storing`, `ring_of_telekinesis`, `rod_of_security`,
`talisman_of_pure_good`, `talisman_of_ultimate_evil`, `sphere_of_annihilation`,
`talisman_of_the_sphere`. Решения: `docs/decisions/2026-11-17-artifacts-b.md`.

Ограничения D10b: кольцо работает только вне боя и хранит заклинания
носителя; телекинез двигает только существ по земле; стержень не открывает
отдельную сцену; мировоззрение не моделируется; сфера живёт только в текущей
сцене и не разрушает рельеф.

## Рекомендуемый следующий порядок

Порядок крупных этапов задаёт `docs/plans/2026-11-14-vision-roadmap.md`.

1. ~~**H — mobile / touch.**~~ **Вычеркнут**: не делать, пока не будет
   отдельного решения.
2. ~~**D10b — остальные артефакты.**~~ **Закрыт 2026-11-17.**
3. ~~**Четыре data-only предмета.**~~ **D10c закрыт 2026-11-17.**
4. **I — LLM-помощник (опционально).**

Очередь data-only предметов пуста. Дальше — только крупные этапы; один батч —
один коммит, не смешивать с мастером и монстрами.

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
| `scripts/character/learning.gd` | правила обучения, стартовый набор, валидация выборов |
| `scripts/creatures/creature.gd` | статусы, спасброски, реакции |
| `scripts/player.gd` | движение, вода, лазание, КД, спасброски, регенерация |
| `scripts/world/water_volume.gd` | водоём |
| `scripts/world/loot_chest.gd` | сундуки, скрытые тайники (`hidden`/`reveal`) |
| `tools/d9b_smoke.gd` | smoke D9b: верёвка, вода, стержень, тайник |
| `tools/d9b2_smoke.gd` | smoke D9b2: еда, длинный отдых, камни посланий |
| `tools/d9c_smoke.gd` | smoke D9c: рентген, фонарь, ясновидение, защита разума |
| `tools/d9c2_smoke.gd` | smoke D9c2: язык диалога, шлем, маскировка |
| `tools/d10a_smoke.gd` | smoke D10a: жезлы, кольца, посох, шар, колода |
| `tools/d10b_smoke.gd` | smoke D10b: хранение, телекинез, убежище, талисманы, сфера |
| `tools/d10c_smoke.gd` | smoke D10c: поглощение, клятва, боеприпас, эфирность |
| `scripts/ui/sending_stone_panel.gd` | окно Камней посланий |
| `scripts/ui/spell_storing_panel.gd` | окно Кольца хранения заклинаний |
| `scripts/world/sphere_of_annihilation.gd` | объект Сферы аннигиляции |
| `scripts/world/day_night_cycle.gd` | солнце/темнота |
| `scripts/world/skill_challenge.gd` | интерактивная проверка навыка (E) |
| `scenes/SkillChallenge.tscn` | визуал проверки |
| `scenes/Game.tscn` | арена, вода, гора, day/night, 4 проверки |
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
- D9b: вода из графина и стержень живут только в текущей сцене и не попадают
  в сейв; у воды нет течения и глубины, у стержня нет предела веса; жезл
  секретов раскрывает только скрытые сундуки, но не двери и ловушки.
- D9b2: голод моделируется только через дни провизии и длинный отдых; у камней
  посланий нет парности, дальности и ответа, а история сообщений не сохраняется.
  В бою камни не работают; текст ограничен 280 символами.
- D9c: рентген не учитывает толщину стен и не вызывает истощение; фонарь не
  требует масла и яркого света; ясновидение — это бонус обзора, а не сенсор в
  другой точке; защита разума блокирует только `detect_magic`, а не чтение
  мыслей, наблюдение или поиск местоположения; таймеры эффектов не показываются
  в HUD.
- D9c2: языки важны только в диалогах; письменные тексты, книги и проверки
  языков не моделируются. Маскировка меняет только имя на «Неизвестный» —
  внешность, распознавание и приватное имя для разных игроков не моделируются.
- D10a: у жезлов нет игнорирования укрытия; кольцо стихий — только огонь;
  «Желание» ограничено четырьмя исходами; у посоха нет облака насекомых;
  драконий шар только призывает дракона; у колоды механизирована часть карт,
  остальные дают текст.
- D10b: кольцо хранения работает вне боя, хранит только заклинания носителя и
  не сохраняет областные заклинания; телекинез двигает лишь существ по земле;
  стержень безопасности даёт отдых на месте без отдельной сцены и других
  существ; талисманы не проверяют мировоззрение; сфера не разрушает рельеф,
  не сохраняется и управляется только «вперёд».
- D10c: стержень поглощения не передаётся, не берёт области и не даёт выбрать
  круг ячейки; клятва не ждёт рассвета и не сохраняется в сейве; боеприпас
  убийства существует только против драконов; эфирность не проходит сквозь
  стены и не переносит на отдельный план.
- Есть только один тип воды и одна гора; вода не имеет течения/глубины.
- Нет языков, маскировки, голода, чата и divination/чтения мыслей.
- Спасброски от смерти — прототип: стабилизированный персонаж приходит в себя
  через 30 с (в SRD 1d4 часа), а лечение от костей хитов не удваивается.
- `SkillChallenge` — четыре проверки на арене; награда фиксированная, а не
  таблица лута. Активные проверки пока не встроены в другие системы.
- Дальний бой: loading, укрытие, стрельба в упор без помехи и магические
  боеприпасы не моделируются; снаряд — только визуальный трассер; у монстров
  дальнобойных атак нет.
- `animate_shield` возвращает щит только если левая рука свободна.
- Обучение: нет ресспека, рангов способностей и отдельных таблиц known по
  классам; снять можно только выбор, сделанный в открытой панели повышения
  уровня. Доступность заклинания ограничена максимальным кругом класса.
- Мультиплеер проверяется headless, без реального второго peer'а.

## Мастер мира

M1 закрыт 2026-11-14: `scripts/master/`, `WorldMasterSmoke`, решения
`docs/decisions/2026-11-14-world-master-m1.md`. Следующие шаги — B (монстры),
затем C (панели мастера) по `docs/plans/2026-11-14-vision-roadmap.md`.
Data-only предметы и мастер не идут одним коммитом.
