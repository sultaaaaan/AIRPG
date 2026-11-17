class_name CharacterText
extends RefCounted
## Shared Russian labels for character data.
##
## Kept in one place so the creation screen, the lobby and the in-game HUD all
## name the same skill the same way. Ids themselves are never localised.

const SKILL_NAMES_RU := {
	&"acrobatics": "Акробатика",
	&"animal_handling": "Обращение с животными",
	&"arcana": "Магия",
	&"athletics": "Атлетика",
	&"deception": "Обман",
	&"history": "История",
	&"insight": "Проницательность",
	&"intimidation": "Запугивание",
	&"investigation": "Расследование",
	&"medicine": "Медицина",
	&"nature": "Природа",
	&"perception": "Восприятие",
	&"performance": "Выступление",
	&"persuasion": "Убеждение",
	&"religion": "Религия",
	&"sleight_of_hand": "Ловкость рук",
	&"stealth": "Скрытность",
	&"survival": "Выживание",
}


const LANGUAGE_NAMES_RU := {
	&"common": "Всеобщий",
	&"dwarvish": "Дварфийский",
	&"elvish": "Эльфийский",
	&"giant": "Великаний",
	&"gnomish": "Гномий",
	&"halfling": "Полуросликов",
	&"draconic": "Драконий",
	&"infernal": "Инфернальный",
	&"celestial": "Небесный",
	&"orc": "Орочий",
	&"abyssal": "Бездны",
	&"sylvan": "Сильван",
	&"undercommon": "Подземный",
	&"primordial": "Первичный",
	&"druidic": "Друидический",
	&"thieves_cant": "Воровской жаргон",
}


static func language_name(language: StringName) -> String:
	return str(LANGUAGE_NAMES_RU.get(language, String(language)))
