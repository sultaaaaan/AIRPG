# Handoff — data-only effects of items

Статус на 2026-11-14: батчи **D1–D4b, D8 и D9a** закрыты, **D5–D7** закрыты частично. Готовы реакции, дальнобойная защита, спасброски от заклинаний, регенерация, анимированные предметы, активные проверки навыков и спасброски от смерти. В SRD-манифесте по-прежнему
**446 предметов / 428 covered / 0 pending**; работа идёт не над новым контентом,
а над механикой уже существующих предметов.

## Что считается data-only

Предмет, у которого есть `description`, но нет ни одного исполняемого слоя:
`use.effects`, `random_effect`, `summon`, `container`, `bonus_damage` или
пассивных полей `magic` (`bonuses`, `resistances`, `immunities`,
`attacker_disadvantage`, `initiative_advantage`, `activated_effects`).
Описание такого предмета обычно заканчивается словами «Механика пока не
реализована».

Сейчас таких магических предметов **33**. Обычное оружие и броня без магии в
этот счёт не входят: у них механика задаётся профилями `weapon`/`armor`.
`mithral_chain_mail` тоже считается закрытым: его свойства уже заданы
`ArmorProfile`.

## D1 — закрыто: предметы на существующих примитивах

- `boots_of_speed` — `haste` на 10 минут, 1 заряд, восстановление на рассвете.
- `boots_of_levitation` — `flight` на 10 минут, без зарядов.
- `ring_of_warmth` — пассивное сопротивление холоду (`magic.resistances`).
- `wand_of_wonder` — полная таблица d100 через `random_effect`: 7 зарядов,
  цель в 120 футах. Механизированы огненный шар, молния, психический урон,
  самоцветы, оглушение, невидимость, опутанность, `enlarge` и `reduce`;
  остальные строки сообщают текст. Строки, которые бьют по пользователю,
  используют `apply_to: "self"`.
- `ItemEffectResolver` получил необязательный ключ эффекта `apply_to`:
  `"self"` направляет эффект на пользователя, значение по умолчанию — цель.
- `PlayerCharacter._use_random_effect_item` теперь передаёт выбранную цель;
  Bag of Beans (цель `self`) не изменился.

Проверки: `validate_data` (таблица и `apply_to`), `BagOfBeansSmoke`,
`CombatFlowSmoke`, `UiSmoke`, `TestArenaSmoke`.

## Что осталось

Порядок — рекомендация, не обязательство. Один батч — один коммит.

### D2. Срабатывания при попадании — ✅ частично закрыто

Сделано: `staff_of_striking` (до 3 зарядов по +1d6 силой; пока тратится максимум
доступных, выбора количества нет), `staff_of_withering`
(1 заряд за +2d10 некротического), `sword_of_life_stealing` (+15 некротического
и 15 временных HP на естественной 20), `sword_of_sharpness` (+14 рубящего на
естественной 20).

Общий слой: `MagicProfile.on_hit_effects`, `on_hit_trigger`, `on_hit_charge_cost`,
`on_hit_max_charges`, `on_hit_charge_dice`; сборка урона и трата зарядов —
в `PlayerCharacter._apply_weapon_on_hit`.

Отложено:

- `oathbow` — нужно состояние «поклявшийся враг» на экземпляре предмета;
- `ammunition_of_slaying` — в игре пока нет расхода боеприпасов и выбора их типа;
- `dancing_sword` — нужен отдельный управляемый призыв оружия.

### D3. Временные баффы и сопротивления — ✅ частично закрыто

Сделано:

- `potion_of_resistance` — `resistance` на 1 час; в прототипе тип фиксирован
  (огонь).
- `oil_of_sharpness` — `weapon_bonus` +3 к атаке и урону на 1 минуту.
- `oil_of_slipperiness` — `status_immunity` к `restrained` на 8 часов.
- `philter_of_love` — очарование пьющего выбранным существом на 1 час
  (`source: "target"` + `apply_to: "self"`); задержка 10 минут не моделируется.
- `potion_of_vitality` — `clear_condition` для отравления; истощение и Hit Dice
  не моделируются.

Новый слой: `Creature.timed_resistances`, `timed_immunities`,
`timed_weapon_*`, синхронизация в `_status_sync`; эффекты `resistance`,
`status_immunity`, `weapon_bonus`, `clear_condition`; опциональные
`save_dc`/`save_ability` и `source` у `condition`.

Позже закрыто в D4b: `potion_of_water_breathing` и `potion_of_climbing`.

### D4. Движение и восприятие — ✅ частично закрыто

Сделано:

- `ring_of_jumping` — эффект `jump`: множитель прыжка x3 на 1 минуту.
- `ring_of_feather_falling` — пассивный `magic.feather_fall`; новый серверный
  урон от падения (`1d6` за каждые 10 футов, максимум `20d6`) полностью
  отменяется.
- `eyes_of_the_eagle` — `+5` к пассивному Восприятию через
  `magic.bonuses.stat = passive_perception`; число пересчитывается при смене
  экипировки.

Новый слой: `Creature.jump_multiplier`, `jump_boost_time`, урон от падения в
`PlayerCharacter._apply_fall_damage` с клиентским запросом на сервер,
`EquipmentState.has_feather_fall`, бонус `passive_perception`.

### D4b. Окружение и восприятие — ✅ закрыто

Сделано:

- Вода: `WaterVolume` на карте (`Game.tscn`, бассейн 10×3×10). Плавание с
  погружением/всплытием, скорость плавания, дыхание под водой и утопление
  после 60 секунд без воздуха.
- Гора: `Mountain` + `Peak` на карте. Лазание по вертикальным стенам, удерживая
  прыжок/Shift; скорость лазания задаётся снаряжением и зельями.
- Смена дня и ночи: `DayNightCycle` (180 с на цикл) вращает солнце и меняет
  ambient/фон. `is_dark()` включает тёмное зрение.
- `slippers_of_spider_climbing`, `gloves_of_swimming_and_climbing`,
  `ring_of_swimming`, `ring_of_water_walking`, `goggles_of_night`,
  `potion_of_climbing`, `potion_of_water_breathing`,
  `boots_of_striding_and_springing` — переведены в рабочую механику.
- `goggles_of_night` и видовое тёмное зрение складываются; игрок получает
  персональный `OmniLight3D`, который включается только в темноте.

Осталось от восприятия:

- `boots_of_elvenkind`, `gloves_of_thievery` — закрыты в D9a.
- `eyes_of_the_eagle` (активная проверка Восприятия) — пассивное Восприятие
  уже работает; активные проверки появились в D9a, отдельный бонус к ним
  пока не нужен.

### D5. Утилита, поиск и детекция — ✅ частично закрыто

Сделано:

- `wand_of_enemy_detection` — новый эффект `detect_enemy`: находит ближайшего
  враждебного в радиусе 60 футов, включая невидимых.
- `wand_of_magic_detection` — новый эффект `detect_magic`: перечисляет
  магические предметы на существах и на земле в 60 футах.
- `necklace_of_adaptation` — `magic.water_breathing`; преимущество на
  спасброски от отравления пока не моделируется.
- `rod_of_alertness` — преимущество на инициативу и +5 к пассивному
  Восприятию; аура +1 к КД и спасброскам пока не моделируется.
- `trident_of_fish_command` — 3 заряда, `spell: animal_friendship` со
  спасброском СЛ 15 и новым фильтром `requires_kind: beast`.

Новый слой: `detect_enemy`, `detect_magic`, `requires_kind` у эффектов
состояния, необязательный `include_invisible` в `find_nearest_hostile`.

Отложено:

- `ring_of_telekinesis` — закрыт позже в D10b вместе с остальными артефактами.

### D6. Защита и реакции — ✅ частично закрыто

Сделано:

- `adamantine_chain_mail` — `magic.crit_immunity`; критические попадания по
  носителю становятся обычными во всех трёх путях атаки (игрок, скелет, призыв).
- `mithral_chain_mail` — уже работал через `ArmorProfile` (нет требования Силы
  и помехи на Скрытность); описание приведено в порядок.
- `armor_of_resistance` — сопротивление огню (тип фиксирован в прототипе).
- `armor_of_vulnerability` — сопротивление рубящему и уязвимость к дробящему и
  колющему; сопротивление и уязвимость взаимно гасятся, уязвимость удваивает
  урон.
- `arrow_catching_shield` — `+2` к КД против дальнобойных атак.
- `shield_of_missile_attraction` — сопротивление урону от дальнобойного оружия.
- `spellguard_shield` — преимущество на спасброски от заклинаний.
- `ring_of_evasion` — реакция: проваленный спасбросок Ловкости заменяется
  успехом за 1 заряд.
- `ring_of_spell_turning` — преимущество на спасброски от заклинаний и флаг
  отражения при успехе на 10+.

Новый слой: `MagicProfile.vulnerabilities`, `crit_immunity`, `ac_vs_ranged`,
`ranged_damage_resistance`, `spell_save_advantage`, `spell_turning`, `evasion`;
`Creature.reaction_available`/`consume_reaction`, `armor_class_against(ranged)`,
`modify_incoming_damage(..., ranged)`, `roll_saving_throw(...)`; у Player —
бонусы спасбросков от экипировки и уклонение.

Отложено (закрыто позже):

- `rod_of_absorption` — закрыт в D10c;
- `animated_shield`, `plate_armor_of_etherealness` — закрыты эффектами
  `animated_shield` и `etherealness`.

### D7. Высокоуровневые предметы — ✅ частично закрыто

Сделано:

- `ring_of_resistance` — сопротивление огню (тип фиксирован в прототипе).
- `rod_of_resurrection` — «Лечение» за 1 из 5 зарядов; «Воскрешение» пока не
  моделируется.
- `ring_of_animal_influence` — «Дружба с животными» (СЛ 13) на зверя; «Страх»
  и «Разговор с животными» пока не моделируются.
- `robe_of_the_archmagi` — без доспеха КД 15 + Ловкость и +2 к КС заклинаний;
  преимущество на спасброски от магии и +2 к атаке заклинаний пока не
  моделируются.
- `ring_of_djinni_summoning` — призывает джинна (161 HP, КД 17, полёт 90) на
  1 час; 1 заряд в день, концентрация и 24-часовой кулдаун упрощены.

Осталось:

- `ring_of_shooting_stars`, `ring_of_elemental_command`,
  `ring_of_spell_storing`, `ring_of_three_wishes` — выбор режима/заклинаний;
- `rod_of_security`, `staff_of_swarming_insects`, `dragon_orb`,
  `talisman_of_pure_good`, `talisman_of_ultimate_evil`,
  `sphere_of_annihilation`, `talisman_of_the_sphere`, `mysterious_deck` —
  большие отдельные срезы (демиплан, разлом, карты, ауры);
- `armor_of_resistance` уже закрыт в D6.

### D8. Регенерация и анимированные предметы — ✅ закрыто

Сделано:

- `ring_of_regeneration` — пассивно лечит `1d6` HP раз в минуту (в SRD — раз в
  10 минут), пока есть хотя бы 1 HP.
- `animated_shield` — бонусным действием освобождает левую руку, сохраняя
  бонус щита к КД на 1 минуту; по окончании щит возвращается в руку.
- `dancing_sword` — бонусным действием 1 раз в день создаёт парящий меч-союзник
  (17 HP, КД 17, полёт 30, атака +5, 1d8+3) на 1 минуту.

Новый слой: `MagicProfile.regeneration_*`, `Creature.timed_ac_bonus_*`,
`PlayerCharacter.animate_shield`/`_restore_animated_shield`, эффект
`animated_shield`.

### D9a. Навыки и смерть — ✅ закрыто

Сделано:

- Активные проверки навыков: `PlayerCharacter.roll_skill_check(skill, dc, rng)`
  складывает модификатор характеристики/мастерства, бонусы экипировки,
  преимущество и помеху. Помеху дают отравление, опутанность и шумная броня
  (`ArmorProfile.stealth_disadvantage`).
- `SkillChallenge` (`scripts/world/skill_challenge.gd`,
  `scenes/SkillChallenge.tscn`) — интерактивный объект с проверкой, Сл и
  наградой. На арене четыре проверки: Восприятие, Ловкость рук, Атлетика и
  Скрытность; взаимодействие — **E**.
- `boots_of_elvenkind` — `magic.skill_advantages: ["stealth"]`.
- `gloves_of_thievery` — `magic.skill_bonuses: {"sleight_of_hand": 5}`.
- `periapt_of_wound_closure` — `magic.death_save_floor: 10`: при смерти бросок
  9 и ниже считается 10. Удвоение лечения от костей хитов не моделируется.
- Спасброски от смерти: 0 HP переводит игрока в состояние «при смерти»;
  10+ — успех, 1 — два провала, 20 — возвращает 1 HP. Три успеха
  стабилизируют, три провала убивают. В бою бросок идёт в начале хода, вне боя
  — раз в 6 секунд; стабилизированный персонаж приходит в себя через 30 секунд
  (в SRD — 1d4 часа). При смерти нельзя атаковать, использовать способности и
  предметы.

Новый слой: `MagicProfile.skill_bonuses`, `skill_advantages`,
`death_save_floor`; `EquipmentState.skill_bonus`, `has_skill_advantage`,
`has_stealth_disadvantage`, `death_save_floor`; `Creature._handle_zero_hp`
(виртуальный хук); `PlayerCharacter` — навыки, состояние смерти, синхронизация
`_death_state_sync`.

Проверки: `validate_data` (`_smoke_skills_and_death`), `TestArenaSmoke`
(четыре проверки, бонусы предметов, спасбросок от смерти), полный набор smoke.

### D9b. Физические объекты — ✅ закрыто

Сделано в D9b:

- `rope_of_climbing` — `use` с эффектом `climb` (скорость лазания = скорость
  ходьбы на 1 час). Ползущая верёвка, узлы и предел веса не моделируются.
- `decanter_of_endless_water` — новый эффект `create_water`: перед персонажем
  появляется `WaterVolume` 15×10×15 футов. Течение, глубина и гейзер не
  моделируются; вода не сохраняется в сейве.
- `immovable_rod` — новый эффект `immovable_rod`: стержень фиксируется в
  воздухе перед персонажем (`StaticBody3D`, на него можно встать); повторное
  использование освобождает его. Предел веса не моделируется.
- `wand_of_secrets` — новый эффект `detect_secret`: раскрывает скрытые тайники
  в радиусе 60 футов. В арене появился скрытый сундук `SecretCache`
  (`LootChest.hidden`), который виден и интерактивен только после раскрытия.
  Скрытые двери и ловушки не моделируются.
- Новый слой: эффекты `create_water`/`immovable_rod`/`detect_secret`;
  `Game.spawn_water_volume`, `Game.toggle_immovable_rod`;
  `LootChest.hidden`/`reveal()` и группа `secret_objects`.

Сделано в D9b2 (2026-11-17):

- `bead_of_nourishment` и `rations` — эффект `nourish`: +1 день провизии
  (`PlayerCharacter.food_days`, 0–7). Длинный отдых тратит день и без еды
  недоступен (`no_food`).
- `sending_stones` — 1 заряд на рассвете; открывает `SendingStonePanel` и
  отправляет текст до 280 символов всем игрокам. Парность, дальность и ответ
  не моделируются.
- Проверки: `D9b2Smoke`, проверки в `validate_data` и `SessionSaveSmoke`.

Проверки D9b: `validate_data` (`_smoke_physical_item_objects`), `D9bSmoke`
(верёвка, вода, стержень, скрытый тайник), полный набор smoke.

### D9c. Восприятие и защита разума — ✅ закрыто

Сделано:

- `ring_of_x_ray_vision` — эффект `x_ray_vision`: 1 минута, существа видны
  сквозь стены в радиусе 30 футов. Толщина камня, спасбросок Телосложения и
  истощение не моделируются.
- `lantern_of_revealing` — эффект `reveal_invisible`: 1 час, невидимые существа
  в радиусе 30 футов видны носителю. Масло и яркий свет не моделируются.
- `potion_of_clairvoyance` — эффект `clairvoyance`: обзор +60 футов на 10 минут
  без концентрации. Сенсор в другом месте не моделируется.
- `ring_of_mind_shielding`, `amulet_of_proof_against_detection_and_location` —
  `magic.divination_blocked`: `detect_magic` не видит магию носителя. Чтение
  мыслей, определение лжи, наблюдение и поиск местоположения не моделируются.
- Новый слой: `VisibilityService` учитывает рентген, ауру проявления и бонус
  обзора; `MagicProfile.divination_blocked`, `EquipmentState.divination_blocked`,
  `Creature.is_divination_blocked`.

Проверки: `validate_data` (`_smoke_perception_items`), `D9cSmoke`
(стена/рентген, невидимость/фонарь, дальний обзор, кольца и амулет).

Сделано в D9c2:

- `helm_of_comprehending_languages` — `magic.comprehend_languages`: пока надет,
  персонаж понимает все языки в диалогах. Языком теперь обладает
  `DialogueDefinition.language`; незнакомый текст заменяется пометкой.
- `hat_of_disguise` — `magic.disguise_self`: имя персонажа становится
  «Неизвестный», включая 3D-подпись. Внешность не меняется.
- Новый NPC `ElvenWanderer` на арене говорит на эльфийском и даёт зелье
  невидимости; без шлема диалог непонятен.
- Проверки: `D9c2Smoke`, проверки в `validate_data`.

### D10. Артефакты — ✅ закрыто (D10a/D10b)

Сделано в D10a:

- `wand_of_the_war_mage_plus_1/2/3` — `bonuses: spell_attack`; атаки
  заклинаниями учитывают бонус. Игнорирование укрытия не моделируется.
- `ring_of_shooting_stars` — 2 заряда за 4d6 огня по цели в 60 фт; остальные
  режимы кольца не моделируются.
- `ring_of_elemental_command` — вариант огня: `magic.resistances: ["fire"]`;
  повелевание элементалями не моделируется.
- `ring_of_three_wishes` — 3 заряда, `random_effect` 1d4: лечение, полёт,
  неуязвимость или Сила 25; настоящее «Желание» не моделируется.
- `staff_of_swarming_insects` — 4 заряда призывают двух гигантских ос на час;
  облако насекомых не моделируется.
- `dragon_orb` — 1 заряд призывает дракона-союзника на час; наблюдение и
  управление драконом не моделируются.
- `mysterious_deck` — d20: 20 карт; урон, лечение, страх, Сила, неуязвимость,
  временные HP и союзник механизированы, остальные карты дают текст.
- Проверки: `_smoke_artifacts` в `validate_data`, `D10aSmoke`.

Сделано в D10b:

- `ring_of_spell_storing` — до 5 уровней; `stored_spells` на экземпляре,
  панель `SpellStoringPanel`. Вложение тратит ячейку, сотворение — нет;
  только вне боя, областные заклинания не сохраняются.
- `ring_of_telekinesis` — эффект `telekinesis`: спасбросок Силы СЛ 15 или
  перемещение на 30 фт от носителя. Предметы не двигаются.
- `rod_of_security` — эффект `shelter`: длинный отдых без еды и лагеря, один
  заряд, перезарядка на длинном отдыхе. Отдельной сцены демиплана нет.
- `talisman_of_pure_good` / `talisman_of_ultimate_evil` — +2 к атакам
  заклинаниями и эффект `destroy`: спасбросок Ловкости СЛ 20, помеха для
  исчадий/нежити или небожителей. Мировоззрение не моделируется.
- `sphere_of_annihilation` — `AnnihilationSphere` в сцене: 8d10 силой при
  касании, управление проверкой Интеллекта (Магия) СЛ 25, провал — 1d10 фт
  в случайную сторону.
- `talisman_of_the_sphere` — `magic.sphere_control_advantage`: преимущество
  на проверку и +10 фт за каждые 5 сверх СЛ.
- Проверки: расширенный `_smoke_artifacts` в `validate_data`, `D10bSmoke`.
- Решения: `docs/decisions/2026-11-17-artifacts-b.md`.

### D10c. Последние data-only предметы — ✅ закрыто

- `rod_of_absorption` — `ItemInstance.absorbed_levels`; реакция
  `try_absorb_spell` поглощает необластное заклинание, нацеленное на носителя.
  Действием запас превращается в одну временную ячейку (2 уровня за круг,
  максимум 5). `AbilityComponent.grant_temporary_slot` исчезает на отдыхе.
- `oathbow` — первая атака из лука делает цель заклятым врагом: преимущество,
  +3d6 колющего и игнорирование укрытия; другое оружие — с помехой. Клятва
  снимается смертью врага и не сохраняется в сейве.
- `ammunition_of_slaying` — вариант против драконов: автоматически заменяет
  стрелу, +6d10 силой со спасброском Телосложения СЛ 17 (половина) и
  расходуется при выстреле.
- `plate_armor_of_etherealness` — эффект `etherealness` на 10 минут: невидимость,
  запрет атак/способностей и иммунитет к урону; только на надетом доспехе.
  Стены и Эфирный план не моделируются.
- Проверки: `_smoke_remaining_items` в `validate_data`, `D10cSmoke`.
- Решения: `docs/decisions/2026-11-17-remaining-data-items.md`.

## Правила батча

1. Сначала данные и существующие примитивы; новый код — только если без него
   предмет нельзя честно механизировать.
2. Не обещать в `description` того, чего нет. Если часть эффекта не
   реализована, писать это прямо.
3. Для случайных таблиц использовать `random_effect` и `apply_to`.
4. После батча: генератор → `validate_data` → smoke → идемпотентность → доки.
5. Не смешивать data-only с мастером мира и новым SRD-контентом.

## Команды

```powershell
& 'H:\Godot\Godot_v4.7.2-stable_win64.exe\Godot_v4.7.2-stable_win64_console.exe' `
  --headless --path . --script res://tools/generate_item_data.gd

& 'H:\Godot\Godot_v4.7.2-stable_win64.exe\Godot_v4.7.2-stable_win64_console.exe' `
  --headless --path . --script res://tools/validate_data.gd

& 'H:\Godot\Godot_v4.7.2-stable_win64.exe\Godot_v4.7.2-stable_win64_console.exe' `
  --headless --path . res://tools/BagOfBeansSmoke.tscn

& 'H:\Godot\Godot_v4.7.2-stable_win64.exe\Godot_v4.7.2-stable_win64_console.exe' `
  --headless --path . res://tools/CombatFlowSmoke.tscn

& 'H:\Godot\Godot_v4.7.2-stable_win64.exe\Godot_v4.7.2-stable_win64_console.exe' `
  --headless --path . res://tools/UiSmoke.tscn

& 'H:\Godot\Godot_v4.7.2-stable_win64.exe\Godot_v4.7.2-stable_win64_console.exe' `
  --headless --path . res://tools/TestArenaSmoke.tscn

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
```

## Ссылки

- `docs/decisions/2026-11-10-item-system.md` — схема предметов и эффектов.
- `docs/plans/remaining-magic-items.md` — SRD-батчи и правила контента.
- `scripts/items/item_effect_resolver.gd` — исполняемые эффекты.
- `scripts/items/random_effect_table.gd` — таблицы d100.
- `scripts/items/magic_profile.gd` — пассивные поля магических предметов.
