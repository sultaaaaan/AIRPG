"""Builds assets/sfx/magic/ from the local "RPG Magic SFX 2" library.

    python tools/sounds/build.py [library folder]

Both folders are in .gitignore: the library is licensed and must not be pushed.
Every sound is mixed to mono, cut to its attack, faded out and brought to one
loudness, so the game only sets the balance between groups (FxSound.VOLUME).
Then let Godot import the result: godot --headless --path . --import
"""
import sys
import wave
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
LIBRARY = ROOT / "WOW.Sound.RPG.Magic.SFX.2.WAV-DECiBEL"
TARGET = ROOT / "assets" / "sfx" / "magic"
RATE = 44100
LOUDNESS_DB = -14.0  # loudest 50 ms
PEAK = 0.89

# name: (seconds before the peak at most, total seconds at most, source files)
# Several files are variants, picked at random. No "Cute", "Funny", "8_Bit".
SOUNDS = {
    "cast_fire": (0.12, 1.0, ["Fire_Spell_Cast", "Fire_Missile_Cast", "Fire_Gun_Charge"]),
    "hit_fire": (0.05, 1.2, ["Fire_Spell_Impact", "Fireball_Basic_Impact", "Fire_Gun_Fire_One_Shot_v2"]),
    "explosion": (0.10, 1.4, ["Fire_Missile_Impact", "Fire_Cannon_Bombs"]),
    "flames": (0.20, 1.4, ["Fire_Tornado_v1", "Fire_Tornado_v2"]),
    "cast_cold": (0.15, 1.0, ["Ice_Magic_Spell_Cast", "Ice_Simple_Spell_Cast"]),
    "hit_cold": (0.08, 1.0, ["Ice_Magic_Spell_Impact", "Ice_Simple_Spell_Impact"]),
    "frost_wave": (0.10, 1.5, ["Ice_Sword_Spell_Impact", "Ice_Crystal_Buff_Activate"]),
    "cast_lightning": (0.12, 0.8, ["Electric_Spell_Weapon_Charge_2", "Electric_Spell_Weapon_Attack_Swing_One_Shot_v1"]),
    "hit_lightning": (0.08, 0.7, ["Electric_Rain_Spell_Zaps_One_Shot_v1", "Electric_Rain_Spell_Zaps_One_Shot_v2", "Lightning_Sword_One_Shot_v1"]),
    "lightning_bolt": (0.06, 1.8, ["Electric_Rain_Spell_Impact", "Electric_Rain_Spell_Zaps_v1"]),
    "hit_thunder": (0.08, 1.4, ["S2_Big_End_Impact_2", "Dragon_Heaven_2_Ground_break", "S5_Low_Impact_4"]),
    "shatter": (0.06, 1.2, ["Plasma_Gravity_Strike-Rocks"]),
    "cast_liquid": (0.15, 1.0, ["Water_Simple_Spell_1_v1", "Water_Simple_Spell_1_v2"]),
    "hit_liquid": (0.05, 1.0, ["Water_Wave_Impact_1_v2", "Water_Wave_Impact_2_v2", "Water_Wave_Impact_2_v3"]),
    "spray": (0.10, 1.1, ["Wind_Small_Impact_1", "Wind_Small_Impact_2"]),
    "cast_dark": (0.15, 1.0, ["Hell_Sword_Strike_Cast_3", "Devil_Stab_Cast"]),
    "hit_dark": (0.15, 1.3, ["S5_Impact_Debuff", "S6_Debuff_3", "Devil_Stab_Impact_v2"]),
    "toll": (0.20, 2.4, ["S2_Small_End_Evil"]),
    "cast_holy": (0.15, 0.9, ["Magic_Ring_Cast", "S2_Medium_Cast_v3"]),
    "hit_holy": (0.10, 1.4, ["S5_Low_Impact_7", "S2_Medium_End_Impact_2_v2"]),
    "holy_fire": (0.12, 1.2, ["Fire_Power_Buff_Activate"]),
    "blessing": (0.25, 2.0, ["Heavenly_Positive_Buff"]),
    "holy_wave": (0.10, 1.8, ["S5_Low_Impact_2", "S5_Low_Impact_3"]),
    "cast_force": (0.10, 0.9, ["Dragon_Heaven_2_Shoot_v1", "Dragon_Heaven_2_Shoot_v3", "Dragon_Heaven_Shoot"]),
    "hit_force": (0.05, 0.9, ["S6_Impact_C1", "S6_Impact_C2", "Charging_Punch_One_Shot_v2"]),
    "missile": (0.08, 0.5, ["Magic_Combo_One_Shot_v1", "Magic_Combo_One_Shot_v3"]),
    "missile_hit": (0.06, 0.6, ["Subtle_Magic_Impact_1_v1", "Subtle_Magic_Impact_1_v2"]),
    "mind": (0.25, 1.5, ["S5_End_Debuff", "S5_Low_Cast_2_v2"]),
    "bind": (0.25, 2.2, ["S2_Large_End_Debuff_v1", "S2_Large_End_Debuff_v2"]),
    "cast_arcane": (0.20, 1.0, ["S5_Low_Cast_1_v1", "S5_Low_Cast_1_v3"]),
    "hit_arcane": (0.08, 1.0, ["Small_Magic_Impact_1", "Small_Magic_Impact_2", "Small_Magic_Impact_3"]),
    "heal": (0.30, 1.4, ["S6_Heal_1", "S6_Heal_2"]),
    "great_heal": (0.30, 2.0, ["S2_Medium_End_Revive"]),
    "drink": (0.40, 0.9, ["HP_potion"]),
    "vanish": (0.30, 1.4, ["Teleport_Side_Step"]),
    "wind": (0.25, 1.2, ["Wind_Whoosh_1", "Wind_Whoosh_2"]),
    "dash": (0.08, 0.4, ["Ground_Breaking_Strike_Jump_Swoosh"]),
    "breath": (0.30, 1.4, ["S6_Subtle_Buff_1"]),
    "surge": (0.25, 0.9, ["Ground_Breaking_Strike_Cast"]),
    "inspire": (0.30, 1.6, ["S2_Medium_End_Buff_1_P1"]),
    "flurry": (0.10, 0.9, ["Shaolin_Punch_Triple_Impact"]),
    "ward": (0.25, 1.1, ["Shield_Buff_v1", "Shield_Buff_v2"]),
    "mark": (0.20, 1.1, ["Plant_Spell_1", "Plant_Spell_2"]),
    "rage": (0.25, 1.8, ["Dragon_Heaven_Cast"]),
    "oath": (0.30, 1.2, ["Dragon_Heaven_2_Cast_Charging_v1"]),
    "smite": (0.05, 1.0, ["S6_Impact_C3_Heavier"]),
    "transform": (0.25, 1.7, ["Bamboo_Spell_Attack_2_Magic_Wind"]),
    "summon": (0.30, 1.9, ["Hell_Sword_Strike_Cast_2"]),
    "fizzle": (0.12, 0.6, ["Wind_Small_Impact_3", "Wind_Small_Impact_4"]),
    "swing": (0.10, 0.5, ["Sword_Swing_1", "Sword_Swing_2", "Sword_Swing_3", "Sword_Swing_5", "Subtle_Slash_2", "Subtle_Slash_3"]),
    "swing_heavy": (0.12, 0.6, ["Heavy_Whoosh_1", "Heavy_Whoosh_2", "Weapon_Whoosh_Low_1"]),
    "swing_quick": (0.05, 0.3, ["Natural_Whoosh_1", "Natural_Whoosh_2", "Natural_Whoosh_3"]),
    "shoot": (0.05, 0.4, ["Generic_Small_Whip_Impact_1", "Wing_Impact_3"]),
    "stick": (0.04, 0.4, ["Rock_Dirt_Impact_1_v1", "Rock_Dirt_Impact_1_v2"]),
    "hurt": (0.05, 0.5, ["Attack_Enemy_Impact_1", "Attack_Enemy_Impact_2", "Attack_Enemy_Impact_3", "Attack_Enemy_Impact_4", "Small_Impact_1", "Small_Impact_2"]),
    "critical": (0.05, 0.8, ["Attack_Enemy_Impact_5_heavy", "Attack_Enemy_Impact_6_heavy"]),
    "fall": (0.05, 0.5, ["Punch_Type_3_Natural_v1", "Punch_Type_3_Natural_v2", "Punch_Type_3_Natural_v3"]),
}


def read(path: Path) -> np.ndarray:
    with wave.open(str(path), "rb") as file:
        assert file.getsampwidth() == 2 and file.getframerate() == RATE, path
        data = np.frombuffer(file.readframes(file.getnframes()), "<i2")
        return data.reshape(-1, file.getnchannels()).mean(axis=1) / 32768.0


def shape(sound: np.ndarray, lead: float, longest: float) -> np.ndarray:
    window = np.ones(int(RATE * 0.05))
    power = np.convolve(sound**2, window / len(window), "same")
    first = np.nonzero(np.abs(sound) > np.abs(sound).max() * 0.02)[0][0]
    start = max(int(first), int(power.argmax()) - int(lead * RATE))
    sound = sound[start : start + int(longest * RATE)].copy()
    fade_in = min(int(0.004 * RATE), len(sound))
    fade_out = min(int(0.35 * RATE), len(sound) // 3)
    sound[:fade_in] *= np.linspace(0.0, 1.0, fade_in)
    sound[-fade_out:] *= np.linspace(1.0, 0.0, fade_out) ** 2
    gain = 10 ** (LOUDNESS_DB / 20.0) / np.sqrt(power.max())
    return sound * min(gain, PEAK / np.abs(sound).max())


def main() -> None:
    library = Path(sys.argv[1]) if len(sys.argv) > 1 else LIBRARY
    files = {path.stem: path for path in library.rglob("*.wav")}
    missing = [n for _, _, names in SOUNDS.values() for n in names if n not in files]
    if missing:
        sys.exit("Not in the library: " + ", ".join(missing))
    TARGET.mkdir(parents=True, exist_ok=True)
    built = set()
    for name, (lead, longest, sources) in SOUNDS.items():
        for index, source in enumerate(sources, 1):
            sound = shape(read(files[source]), lead, longest)
            path = TARGET / f"{name}_{index}.wav"
            with wave.open(str(path), "wb") as file:
                file.setnchannels(1)
                file.setsampwidth(2)
                file.setframerate(RATE)
                file.writeframes((sound * 32767).astype("<i2").tobytes())
            built.add(path.name)
    for old in TARGET.glob("*.wav"):
        if old.name not in built:
            old.unlink()
            old.with_suffix(".wav.import").unlink(missing_ok=True)
    print(f"{len(built)} files, {len(SOUNDS)} sounds -> {TARGET}")


if __name__ == "__main__":
    main()
