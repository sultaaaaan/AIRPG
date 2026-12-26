"""Edits of real CC0 takes. No oscillator, noise or artificial ambience.

Rows in a cue are separate performances. A row can layer several regions
of recordings, e.g. the cork, a sip, then a swallow from a different take.
All times are seconds in the edited source files, not the original uploads.
"""
import wave
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent / "recorded"
RATE = 32000


def cut(source, start=0, length=1, speed=1, gain=1, at=0):
    return source, start, length, speed, gain, at


def cloth(i, gain=.45, at=0, speed=1):
    return cut(495390, (.09, 1.48, 2.86, 4.03, 5.13, 6.23)[i % 6], .47, speed, gain, at)


def metal(i, gain, at):
    return cut((326800, 326848)[i % 2], 0, .45, .75 + .04 * i, gain, at)


def blow(speed=1, gain=1, at=0):
    return cut("punch", 0, .4, speed, gain, at)


def body(i, gain=1, at=0):
    return cut((346692, 346694, 346695)[i % 3], (.44, .43, .59)[i % 3], .57, 1, gain, at)


def wood(i, gain=1, at=0):
    return cut(79391, (.07, 1.48, 2.98, 4.66)[i % 4], .42, 1, gain, at)


def crack(i, gain=1, at=0):
    return cut(249811, (.58, 1.09, 2.65, 3.46)[i % 4], .6, .87, gain, at)


def bottle(i):
    cork = cut(434143, (.22, 2.28, 3.68, 6.62)[i], .29, 1, .65)
    sip = cut(271456, (0, 1.12, 2.57, 3.12)[i], .61, 1, .59, .21)
    return cork, sip, cut(320139, 1.05, .49, .96, .8, .57), cut(416288, .215, .42, .92, .054, .97)


TAKES = {
    "swing": [(cut(src, speed=.94), cloth(i, .27), metal(i, .064, .08))
              for i, src in enumerate((59992, 59990, 60002, 60005, 60013, 60009))],
    "swing_heavy": [(cut(src, speed=.72), cloth(i, .58, speed=.83), metal(i, .105, .13))
                    for i, src in enumerate((60024, 60002, 60013))],
    "swing_quick": [(cut(src, speed=1.18), cloth(i, .34, speed=1.32))
                    for i, src in enumerate((59995, 60005, 59990, 60009))],
    "shoot": [
        (cut(394185, .069), cut(394181, 0, .35, .93, .29, .065)),
        (cut(394180), cut(394185, .071, .29, .85, .41, .013)),
        (cut(249160, .038), cut(394181, 0, .37, 1.11, .22, .14)),
    ],
    "stick": [(cut(534945, .04, .42, pitch), wood(i, .58, .024))
              for i, pitch in enumerate((1, .92, 1.08))],
    "hurt": [(blow(),), (blow(.93), body(0, .33)), (blow(1.05), cloth(3, .19))],
    "critical": [(blow(.85), body(i, .65), crack(i, .21, .045)) for i in range(3)],
    "flurry": [(blow(1.09, .76), blow(.99, .88, pause), blow(.88, 1, .32), cloth(i, .32))
               for i, pause in enumerate((.135, .15, .164))],
    "blood": [(cut(148972, .143, .48, rate), body(i, .66, .05))
              for i, rate in enumerate((.81, .94, .86, 1.03))],
    "bones": [(crack(i), cut(478238, t, 1, 1.24, .58, .09))
              for i, t in enumerate((.14, 1.49, 3.11))],
    "fall": [(body(i), wood(i, .47, .1), cloth(i, .22)) for i in range(3)],
    "wing": [(cut(120107, .46, .32),), (cut(414671, .59, .41),),
             (cut(240469, .1, .41), cut(120107, 1.16, .32, .94, .71)),
             (cut(153277, .31, .42), cut(120107, .23, .27, .91, .68))],
    "air": [(cut(337692, t, 2.25),) for t in (.16, 2.65, 5.12)],
    "drink": [bottle(i) for i in range(4)],
    "breath": [(cut(202271, start, 1.09),) for start in (.51, 2.03, 3.53)]
              + [(cut(398944, .12, 1.55),)],
    "dash": [(cloth(i, 1), cut(59992, 0, .35, 1.07, .4)) for i in (1, 4)],
    "surge": [(cloth(i, .65), cut(430627, t, .43, 1, 1, .05))
              for i, t in enumerate((.09, .59))],
    "ward": [(cloth(i), metal(i, .43, .09), wood(i, .69, .07)) for i in (1, 2)],
    "rage": [(cut(396048, .29, 2.2, pitch), cut(337167, start, 1.66, .92, .72, .17))
             for pitch, start in ((.92, 2.7), (1.05, 5.8))],
    "moan": [(cut(166124, .27, 1.71, .85),), (cut(166124, 1.68, 2, .91),),
             (cut(377337, 5.93, 1.96, .66),), (cut(396048, .43, 1.94, .85),)],
    "growl": [(cut(337167, t, 1.04, .89),) for t in (.18, 2.84, 4.02, 6.58)],
    "rattle": [(crack(i), cut(257926, .23, .37, pitch, .49, .24))
               for i, pitch in enumerate((.9, .81, 1.09, .94))],
    "wail": [(cut(377337, .57, 2.45, .89),), (cut(377337, 9.55, 2.8, .85),),
             (cut(155315, 2.33, 1.68, .72),), (cut(394732, .27, 1.97, .84),)],
}


def render(name, index, rng):
    layers = []
    for src, start, duration, pitch, gain, offset in TAKES[name][index]:
        path = ROOT / "punch.wav" if src == "punch" else ROOT / "field" / f"{src}.wav"
        with wave.open(str(path), "rb") as f:
            assert f.getnchannels() == 1 and f.getsampwidth() == 2
            rate = f.getframerate()
            f.setpos(round(start * rate))
            x = np.frombuffer(f.readframes(round(duration * rate)), "<i2") / 32768.
        step = pitch * rate / RATE
        x = np.interp(np.arange(0, len(x) - 1, step), np.arange(len(x)), x)
        # Preserve the leading edge of contacts. Air and voices breathe in slowly.
        slow = name in ("air", "growl", "wail", "moan", "rage", "breath")
        attack = .34 if name == "air" else .074 if slow else .0025
        release = .67 if name == "air" else .21 if slow else .075
        for side, fade in ((x, attack), (x[::-1], release)):
            n = min(len(x)//3, round(fade * RATE * rng.uniform(.82, 1.16)))
            side[:n] *= np.sin(np.linspace(0, np.pi / 2, n)) ** 2
        # Match layers by their loudest 40 ms, not a single sample.
        n = RATE // 25
        power = np.cumsum(np.pad(x*x, (n, n)))
        rms = np.sqrt(max(power[n:] - power[:-n]) / n)
        if rms < 1e-5:
            raise ValueError(f"Empty {name} take from {path}")
        layers.append((round(offset * RATE), x * gain / rms))
    y = np.zeros(max(start + len(x) for start, x in layers))
    for start, x in layers:
        y[start:start+len(x)] += x
    # Compress only the highest peaks (glass, wood, bone cracks).
    n = RATE // 20
    power = np.cumsum(np.pad(y*y, (n, n)))
    y *= .195 / np.sqrt(max(power[n:] - power[:-n]) / n)
    peaks = abs(y) > .61
    y[peaks] = np.sign(y[peaks]) * (.61 + .27 * np.tanh((abs(y[peaks]) - .61) / .27))
    return y
