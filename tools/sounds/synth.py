"""Synthesizes every game sound into assets/sfx/magic/. Needs only numpy.

    python tools/sounds/synth.py [target folder]

Layers combine procedural sound and foley from recorded/ (see LICENSE.txt). The seed comes from the file name, so
the same code always gives the same files. Balance is in FxSound.VOLUME.

The fireball blast, explosion(), sets the tone of the game: dark and low, with
a rumble under heavy sounds. deepen() brings the other recipes to it.
"""
import sys
import wave
import zlib
from pathlib import Path

import numpy as np

TARGET = Path(__file__).resolve().parents[2] / "assets" / "sfx" / "magic"
RECORDED = Path(__file__).resolve().parent / "recorded"
RATE = 32000  # nothing above 16 kHz matters here
LOUDNESS_DB = -14.0  # loudest 50 ms
PEAK = 0.89
LOOP_BLEND = 1.0
SOUNDS = {}


def sound(variants, seconds, lower=1.0, dark=0, rumble=0.0, loop=False):
    """Registers a recipe; it gets a random generator and returns samples.

    lower: pitch factor; the recipe also gets slower by it.
    dark: hertz above which the sound fades out, 0 leaves it as it is.
    rumble: loudness of the low roll that follows the peak.
    loop: the end blends into the start; the recipe gives LOOP_BLEND s more.
    """
    def add(recipe):
        SOUNDS[recipe.__name__] = (variants, seconds, recipe, (lower, dark, rumble), loop)
        return recipe
    return add


# --- building blocks ---------------------------------------------------------

def clock(seconds):
    return np.arange(int(seconds * RATE)) / RATE


def env(seconds, attack, decay, hold=0.0):
    t = clock(seconds)
    rise = np.minimum(t / max(attack, 1e-4), 1.0) ** 1.5
    return rise * np.exp(-np.maximum(t - attack - hold, 0.0) / decay)


def glide(seconds, *points):
    """Frequency over time through (second, hertz) points, even in octaves."""
    times, values = zip(*points)
    return np.exp(np.interp(clock(seconds), times, np.log(values)))


def loud(x):
    window = int(RATE * 0.05)
    total = np.cumsum(np.pad(x**2, (window, window)))
    return np.sqrt((total[window:] - total[:-window]).max() / window) + 1e-9


def mix(*layers):
    """(loudness, start second, samples); layers are levelled first."""
    size = max(int(at * RATE) + len(x) for _, at, x in layers)
    out = np.zeros(size)
    for gain, at, x in layers:
        first = int(at * RATE)
        out[first : first + len(x)] += x * gain / loud(x)
    return out


def band(x, low, high, slope=2):
    """Soft band-pass; slope 2 is about 12 dB per octave."""
    f = np.fft.rfftfreq(len(x), 1 / RATE)
    f[0] = 1e-3
    gain = 1 / np.sqrt(1 + (low / f) ** (2 * slope)) / np.sqrt(1 + (f / high) ** (2 * slope))
    return np.fft.irfft(np.fft.rfft(x) * gain, len(x))


def noise(r, seconds, low, high, slope=2):
    return band(r.standard_normal(int(seconds * RATE)), low, high, slope)


def sweep(r, seconds, centre, width):
    """Noise whose band follows the centre frequency; width in octaves."""
    size, hop = 1024, 256
    n = int(seconds * RATE)
    white = r.standard_normal(n + 2 * size)
    out = np.zeros(n + 2 * size)
    window = np.hanning(size)
    octave = np.log2(np.maximum(np.fft.rfftfreq(size, 1 / RATE), 20.0))
    for first in range(0, n + size, hop):
        now = np.log2(centre[min(max(first - size // 2, 0), n - 1)])
        shape = np.exp(-0.5 * ((octave - now) / width) ** 2)
        part = np.fft.irfft(np.fft.rfft(white[first : first + size] * window) * shape, size)
        out[first : first + size] += part * window
    return out[size : size + n]


def sine(frequency, phase=0.0):
    return np.sin(2 * np.pi * np.cumsum(frequency) / RATE + phase)


def boom(seconds, high, low, drop, decay, attack=0.003):
    """Drum-like body: the pitch falls while the sound fades."""
    pitch = low + (high - low) * np.exp(-clock(seconds) / drop)
    return np.tanh(1.6 * sine(pitch) * env(seconds, attack, decay))


def ring(r, seconds, pitches, decay, attack=0.002, bright=0.7):
    """Struck metal, glass or stone: partials, the high ones die first."""
    out = np.zeros(int(seconds * RATE))
    for index, pitch in enumerate(pitches):
        fade = decay * (pitches[0] / pitch) ** 0.6
        wobble = pitch * (1 + r.uniform(-0.006, 0.006))
        tone = sine(np.full(len(out), wobble), r.uniform(0, 6.28))
        out += tone * env(seconds, attack, fade) * bright**index
    return out


def pad(r, seconds, notes, partials, tilt, vibrato=0.004):
    """Slowly beating chord. tilt: how fast the upper partials weaken."""
    t = clock(seconds)
    out = np.zeros(len(t))
    for note in notes:
        for detune in (-0.005, 0.0, 0.006):
            wave_ = 1 + detune + vibrato * np.sin(2 * np.pi * r.uniform(3.5, 6) * t + r.uniform(0, 6))
            base = np.cumsum(note * wave_) / RATE * 2 * np.pi + r.uniform(0, 6.28)
            for k in range(1, partials + 1):
                if note * k < 12000:
                    out += np.sin(k * base + r.uniform(0, 6.28)) / k**tilt
    return out


def choir(x):
    """Vowel resonances turn a pad into something like voices."""
    return band(x, 480, 760, 3) + 0.6 * band(x, 950, 1300, 3) + 0.25 * band(x, 2300, 2900, 3)


def grains(r, seconds, count, low, high, length, spread=1.0):
    """Many tiny clicks: crackle, splinters, grit. spread > 1 crowds the start."""
    out = np.zeros(int(seconds * RATE) + RATE // 4)
    for at in r.random(count) ** spread * seconds:
        size = r.uniform(0.4, 1.6) * length
        n = int(size * 5 * RATE)
        pitch = np.exp(r.uniform(np.log(low), np.log(high)))
        t = np.arange(n) / RATE
        grain = np.sin(2 * np.pi * pitch * t + r.uniform(0, 6.28)) * np.exp(-t / size)
        grain *= 1 + 0.8 * r.standard_normal(n)
        first = int(at * RATE)
        n = min(n, len(out) - first)
        out[first : first + n] += grain[:n] * r.uniform(0.2, 1.0) ** 2
    return out[: int(seconds * RATE)]


def arc(r, seconds, low, high, step=0.004):
    """Electric arc: a harsh wave whose pitch jumps at random, with gaps."""
    n = int(seconds * RATE)
    size = int(step * RATE)
    steps = n // size + 2
    pitch = np.exp(np.repeat(r.uniform(np.log(low), np.log(high), steps), size)[:n])
    gate = np.repeat((r.random(steps) < 0.8) * r.uniform(0.3, 1.0, steps), size)[:n]
    gate = np.convolve(gate, np.ones(60) / 60, "same")
    phase = np.cumsum(pitch) / RATE % 1.0
    return (2 * phase - 1 + 0.5 * r.standard_normal(n)) * gate


def drops(r, seconds, count, low, high, spread=1.0):
    """Bubbles: short tones that slide up."""
    out = np.zeros(int(seconds * RATE) + RATE // 4)
    for at in r.random(count) ** spread * seconds:
        fade = r.uniform(0.012, 0.045)
        pitch = np.exp(r.uniform(np.log(low), np.log(high)))
        t = np.arange(int(fade * 5 * RATE)) / RATE
        blip = np.sin(2 * np.pi * pitch * (t + 4.0 * t**2)) * np.exp(-t / fade)
        blip *= np.minimum(t / 0.002, 1.0) * r.uniform(0.3, 1.0)
        first = int(at * RATE)
        n = min(len(blip), len(out) - first)
        out[first : first + n] += blip[:n]
    return out[: int(seconds * RATE)]


def hall(r, x, seconds, wet, high=5000, low=120):
    """Reverb: the sound smeared over fading noise."""
    tail = noise(r, seconds * 1.5, low, high, 1) * np.exp(-clock(seconds * 1.5) * 3 / seconds)
    size = len(x) + len(tail)
    echo = np.fft.irfft(np.fft.rfft(x, size) * np.fft.rfft(tail, size), size)
    return np.pad(x, (0, len(tail))) / loud(x) + echo * wet / loud(echo)


def warm(x, amount):
    return np.tanh(x / loud(x) * amount)


def about(r, value, part=0.08):
    return value * r.uniform(1 - part, 1 + part)


def thud(r, seconds, pitch, decay):
    p = about(r, pitch)
    return boom(seconds, p * 2.6, p, 0.025, decay)


def smack(r, seconds, low, high, decay):
    return noise(r, seconds, low, high) * env(seconds, 0.001, decay)


def whoosh(r, seconds, peak, low, top, end, width, fade):
    """Air cut by something: the pitch rises to the peak and falls after it."""
    line = glide(seconds, (0, about(r, low)), (peak, about(r, top)), (seconds, about(r, end)))
    return sweep(r, seconds, line, width) * env(seconds, peak, fade)


# --- fire --------------------------------------------------------------------

def blaze(r, seconds, attack, decay, hold=0.0):
    """Roaring flame: noise that flutters, with crackle on top."""
    flutter = 1 + 0.6 * band(r.standard_normal(int(seconds * RATE)), 4, 22) * 40
    return noise(r, seconds, 90, 700, 1) * np.clip(flutter, 0.15, 2.2) * env(seconds, attack, decay, hold)


@sound(3, 1.1, 0.76, 1500, 0.35)
def cast_fire(r):
    return mix(
        (0.75, 0, boom(0.9, 130, 55, 0.12, 0.28, 0.05)),
        (0.7, 0, blaze(r, 0.95, 0.08, 0.22, 0.1)),
        (0.35, 0, whoosh(r, 0.9, 0.1, 500, 3200, 900, 0.8, 0.16)),
        (0.3, 0.03, grains(r, 0.8, 70, 1500, 7000, 0.0015, 1.6)),
    )


@sound(3, 1.35, 0.8, 1200, 0.6)
def hit_fire(r):
    return hall(r, warm(mix(
        (1.0, 0, thud(r, 0.9, 52, 0.17)),
        (0.6, 0, blaze(r, 1.2, 0.015, 0.28)),
        (0.35, 0, smack(r, 0.3, 400, 3500, 0.04)),
        (0.2, 0.03, grains(r, 0.9, 90, 1200, 6500, 0.002, 2.0)),
    ), 1.2), 0.5, 0.2, 2500)


@sound(3, 2.95)
def explosion(r):
    return hall(r, warm(mix(
        (1.1, 0, thud(r, 1.3, 44, 0.3)),
        (0.5, 0.06, thud(r, 1.2, 36, 0.35)),
        (0.7, 0, noise(r, 1.4, 60, 420, 1) * env(1.4, 0.02, 0.32)),
        (0.35, 0, smack(r, 0.4, 500, 4000, 0.05)),
        (0.2, 0.1, grains(r, 1.0, 80, 400, 4000, 0.004, 1.8)),
    ), 1.8), 0.9, 0.3, 1500, 50)


@sound(2, 1.6, 0.72, 1100, 0.45)
def flames(r):
    return mix(
        (0.95, 0, blaze(r, 1.4, 0.15, 0.3, 0.6)),
        (0.65, 0, whoosh(r, 1.4, 0.25, 250, 850, 300, 0.7, 0.55)),
        (0.5, 0, noise(r, 1.4, 45, 170) * env(1.4, 0.2, 0.3, 0.55)),
        (0.18, 0.05, grains(r, 1.2, 130, 1200, 6000, 0.0015)),
    )


@sound(2, 1.4, 0.8, 1500, 0.6)
def holy_fire(r):
    fifth = pad(r, 1.2, [147, 220, 294], 5, 1.4) * env(1.2, 0.1, 0.35)
    return hall(r, mix(
        (1.0, 0, thud(r, 1.0, 58, 0.26)),
        (0.45, 0, blaze(r, 1.2, 0.09, 0.25, 0.1)),
        (0.3, 0, fifth),
        (0.15, 0, whoosh(r, 1.0, 0.12, 900, 4000, 1500, 0.7, 0.18)),
    ), 0.7, 0.2, 3000)


# --- cold --------------------------------------------------------------------

ICE = np.array([1, 1.41, 2.09, 2.56, 3.33, 4.18, 5.43])


def splinters(r, seconds, count, spread=1.8):
    return grains(r, seconds, count, 2200, 9500, 0.006, spread)


@sound(2, 0.95, 0.7, 2200, 0.0)
def cast_cold(r):
    return hall(r, mix(
        (0.5, 0, boom(0.7, 95, 62, 0.2, 0.2, 0.08)),
        (0.8, 0, whoosh(r, 0.8, 0.14, 300, 900, 380, 0.7, 0.2)),
        (0.3, 0, ring(r, 0.8, about(r, 620) * ICE, 0.25, 0.09, 0.8)),
        (0.3, 0, whoosh(r, 0.8, 0.12, 2500, 6000, 3000, 0.6, 0.16)),
    ), 0.5, 0.25, 7000)


@sound(3, 1.15, 0.74, 2400, 0.4)
def hit_cold(r):
    return hall(r, mix(
        (1.0, 0, thud(r, 0.6, 66, 0.12)),
        (0.45, 0, smack(r, 0.4, 250, 1800, 0.05)),
        (0.45, 0, splinters(r, 0.7, 60, 2.6)),
        (0.3, 0, ring(r, 0.8, about(r, 780) * ICE, 0.16, 0.001, 0.85)),
    ), 0.6, 0.2, 7000)


@sound(2, 1.7, 0.72, 2000, 0.6)
def frost_wave(r):
    return hall(r, mix(
        (0.9, 0, thud(r, 1.2, 60, 0.24)),
        (0.75, 0, whoosh(r, 1.5, 0.08, 500, 700, 220, 0.8, 0.45)),
        (0.4, 0.02, splinters(r, 1.3, 130, 1.5)),
        (0.25, 0, whoosh(r, 1.4, 0.1, 3000, 6500, 2500, 0.7, 0.35)),
    ), 0.9, 0.25, 7000)


# --- lightning and thunder ---------------------------------------------------

@sound(2, 0.85, 0.72, 2600, 0.25)
def cast_lightning(r):
    build = arc(r, 0.75, 70, 900) * env(0.75, 0.1, 0.16, 0.05)
    return mix(
        (0.6, 0, boom(0.7, 120, 60, 0.15, 0.2, 0.06)),
        (0.55, 0, band(build, 150, 9000, 1)),
        (0.4, 0, band(build, 4000, 14000)),
        (0.3, 0, whoosh(r, 0.7, 0.1, 400, 1600, 700, 0.6, 0.12)),
    )


@sound(3, 0.6, 0.72, 3000, 0.35)
def hit_lightning(r):
    zap = arc(r, 0.45, 90, 1800, 0.003) * env(0.45, 0.004, 0.08, 0.07)
    return mix(
        (0.7, 0, thud(r, 0.4, 72, 0.09)),
        (0.8, 0, band(zap, 300, 6000, 1)),
        (0.3, 0, band(zap, 5000, 15000)),
        (0.3, 0, grains(r, 0.35, 45, 1500, 9000, 0.0015, 1.8)),
    )


@sound(2, 2.75, 0.74, 2600, 0.75)
def lightning_bolt(r):
    zap = arc(r, 1.5, 60, 1500, 0.004) * env(1.5, 0.004, 0.35, 0.65)
    return hall(r, warm(mix(
        (0.9, 0, thud(r, 1.4, 48, 0.4)),
        (0.4, 0.02, noise(r, 1.4, 60, 350, 1) * env(1.4, 0.02, 0.45)),
        (0.65, 0, band(zap, 300, 7000, 1)),
        (0.45, 0, band(zap, 5500, 15000)),
        (0.7, 0, smack(r, 0.3, 1500, 12000, 0.03)),
    ), 1.2), 1.0, 0.25, 5000)


@sound(3, 2.65, 0.84, 1000, 0.85)
def hit_thunder(r):
    roll = noise(r, 1.3, 45, 260, 1) * np.clip(1 + 30 * band(r.standard_normal(int(1.3 * RATE)), 3, 11), 0.2, 2)
    return hall(r, warm(mix(
        (0.9, 0, thud(r, 1.0, 50, 0.2)),
        (0.6, 0.03, roll * env(1.3, 0.03, 0.35)),
        (0.6, 0, smack(r, 0.4, 500, 6000, 0.035)),
    ), 1.5), 1.0, 0.2, 3000, 60)


@sound(2, 2.05, 0.8, 1400, 0.7)
def shatter(r):
    return hall(r, warm(mix(
        (1.2, 0, thud(r, 0.7, 62, 0.075)),
        (0.4, 0, smack(r, 0.3, 500, 5000, 0.03)),
        (0.3, 0.04, grains(r, 1.0, 110, 250, 3500, 0.007, 2.2)),
    ), 1.6), 0.7, 0.08, 3000)


# --- acid and poison ---------------------------------------------------------

@sound(2, 1.1, 0.7, 1300, 0.0)
def cast_liquid(r):
    return mix(
        (0.55, 0, boom(0.9, 90, 130, 0.3, 0.25, 0.1)),
        (0.7, 0, drops(r, 0.75, 34, 220, 1100)),
        (0.6, 0, whoosh(r, 1.0, 0.16, 350, 900, 500, 0.8, 0.22)),
        (0.2, 0, noise(r, 1.0, 3000, 9000) * env(1.0, 0.12, 0.2)),
    )


@sound(3, 0.95, 0.72, 1100, 0.3)
def hit_liquid(r):
    return mix(
        (0.9, 0, thud(r, 0.6, 85, 0.11)),
        (0.6, 0, sweep(r, 0.8, glide(0.8, (0, 1900), (0.15, 800), (0.8, 350)), 0.8) * env(0.8, 0.003, 0.14)),
        (0.5, 0.03, drops(r, 0.55, 24, 250, 1500, 1.6)),
        (0.2, 0.01, noise(r, 0.7, 2500, 8000) * env(0.7, 0.01, 0.13)),
    )


@sound(2, 1.15, 0.7, 1300, 0.2)
def spray(r):
    return mix(
        (0.4, 0, noise(r, 1.05, 50, 180) * env(1.05, 0.1, 0.3, 0.1)),
        (0.8, 0, whoosh(r, 1.05, 0.1, 350, 620, 280, 0.8, 0.4)),
        (0.3, 0, noise(r, 1.05, 1500, 6500) * env(1.05, 0.05, 0.22, 0.25)),
        (0.35, 0.05, drops(r, 0.8, 26, 300, 1200)),
    )


# --- darkness ----------------------------------------------------------------

def dread(r, seconds, root):
    """Minor second and tritone over a low drone."""
    return pad(r, seconds, [root, root * 1.06, root * 1.414], 9, 1.3, 0.008)


@sound(2, 1.2, 0.74, 900, 0.45)
def cast_dark(r):
    return hall(r, mix(
        (0.55, 0, boom(1.0, 45, 78, 0.3, 0.35, 0.1)),
        (0.6, 0, dread(r, 1.0, about(r, 139)) * env(1.0, 0.13, 0.3, 0.1)),
        (0.6, 0, whoosh(r, 1.0, 0.15, 300, 950, 350, 0.6, 0.28)),
    ), 0.6, 0.25, 2500)


@sound(3, 1.35, 0.8, 900, 0.65)
def hit_dark(r):
    return hall(r, warm(mix(
        (0.85, 0, thud(r, 1.0, 46, 0.26)),
        (0.6, 0, dread(r, 1.0, about(r, 117)) * env(1.0, 0.04, 0.28)),
        (0.5, 0, whoosh(r, 0.9, 0.06, 2600, 1300, 300, 0.7, 0.16)),
    ), 1.3), 0.7, 0.25, 2500)


@sound(2, 2.6, 0.84, 1300, 0.4)
def toll(r):
    # A cracked bell: minor third partial and a slow beat between two bodies.
    root = about(r, 98, 0.03)
    bell = ring(r, 2.4, root * np.array([1, 1.012, 2, 2.4, 3.0, 4.05, 5.4]), 1.5, 0.004, 0.62)
    return hall(r, mix(
        (0.8, 0, bell),
        (0.55, 0, band(bell, 180, 1500)),
        (0.25, 0, boom(2.2, 75, 49, 0.1, 0.9, 0.02)),
        (0.45, 0, dread(r, 2.4, root * 1.5) * env(2.4, 0.4, 0.8, 0.6)),
    ), 1.4, 0.3, 2200, 120)


@sound(2, 2.1, 0.78, 1100, 0.5)
def bind(r):
    seconds = 2.1
    pull = sine(glide(seconds, (0, 210), (0.3, 120), (seconds, 72))) * env(seconds, 0.15, 0.6, 0.6)
    links = ring(r, 0.5, about(r, 540) * np.array([1, 1.52, 2.31, 3.37, 4.6]), 0.09)
    return hall(r, mix(
        (0.4, 0, pull),
        (0.75, 0, dread(r, seconds, 165) * env(seconds, 0.2, 0.7, 0.9)),
        (0.65, 0, whoosh(r, seconds, 0.25, 250, 900, 260, 0.6, 0.7)),
        (0.25, 0.12, links), (0.22, 0.3, links), (0.18, 0.52, links),
    ), 0.9, 0.25, 2500)


@sound(2, 1.5, 0.75, 1100, 0.4)
def mind(r):
    seconds = 1.3
    t = clock(seconds)
    warp = 1 + 0.35 * np.sin(2 * np.pi * 7 * t + r.uniform(0, 6)) * np.exp(-t * 1.5)
    tone = np.sin(2 * np.pi * np.cumsum(about(r, 175) * warp) / RATE + 2.5 * sine(np.full(len(t), 61.0)))
    return hall(r, mix(
        (0.6, 0, boom(seconds, 110, 58, 0.2, 0.5, 0.15)),
        (0.7, 0, band(tone, 100, 2500) * env(seconds, 0.2, 0.35, 0.2)),
        (0.65, 0, whoosh(r, seconds, 0.25, 500, 1700, 500, 0.5, 0.35)),
    ), 0.8, 0.3, 3500)


# --- light, healing and blessings --------------------------------------------

def shine(r, seconds, chord, attack, decay, hold=0.0):
    """High, still, glassy chord."""
    return pad(r, seconds, chord, 3, 2.0, 0.003) * env(seconds, attack, decay, hold)


def low_hum(seconds, pitch, attack, decay, hold=0.0):
    return sine(np.full(int(seconds * RATE), float(pitch))) * env(seconds, attack, decay, hold)


@sound(2, 1.0, 0.72, 1900, 0.25)
def cast_holy(r):
    voices = choir(pad(r, 0.85, [220, 330, 440], 14, 0.8)) * env(0.85, 0.13, 0.22, 0.08)
    return hall(r, mix(
        (0.8, 0, boom(0.8, 90, 73, 0.2, 0.25, 0.11)),
        (0.55, 0, voices),
        (0.5, 0, whoosh(r, 0.8, 0.14, 1800, 6000, 2800, 0.8, 0.18)),
    ), 0.6, 0.25, 6000)


@sound(3, 1.5, 0.72, 1900, 0.55)
def hit_holy(r):
    root = about(r, 196, 0.04)
    return hall(r, mix(
        (0.7, 0, thud(r, 1.0, 65, 0.22)),
        (0.6, 0, choir(pad(r, 1.3, [root, root * 1.5, root * 2], 14, 0.8)) * env(1.3, 0.03, 0.4)),
        (0.6, 0, ring(r, 1.3, root * np.array([6, 8.02, 12.1, 16.3]), 0.5, 0.002, 0.7)),
        (0.5, 0, smack(r, 0.5, 900, 6500, 0.08)),
    ), 0.9, 0.3, 6000)


@sound(2, 1.9, 0.76, 1500, 0.7)
def holy_wave(r):
    return hall(r, warm(mix(
        (0.85, 0, thud(r, 1.4, 55, 0.35)),
        (0.6, 0, choir(pad(r, 1.6, [147, 220, 294], 16, 0.8)) * env(1.6, 0.06, 0.5, 0.1)),
        (0.6, 0, whoosh(r, 1.6, 0.08, 900, 600, 170, 0.8, 0.5)),
    ), 1.1), 1.0, 0.25, 4000)


@sound(2, 2.1, 0.67, 2000, 0.25)
def blessing(r):
    return hall(r, mix(
        (0.95, 0, low_hum(1.8, 73.4, 0.25, 0.4, 0.1)),
        (0.4, 0, choir(pad(r, 1.9, [220, 294, 440], 14, 0.8)) * env(1.9, 0.25, 0.45, 0.15)),
        (0.4, 0.03, shine(r, 1.8, [1760, 2637, 3520], 0.22, 0.45, 0.1)),
        (0.5, 0, whoosh(r, 1.8, 0.27, 2500, 7500, 4000, 0.6, 0.4)),
    ), 1.1, 0.3, 9000)


@sound(2, 1.5, 0.62, 1800, 0.0)
def heal(r):
    root = about(r, 587, 0.02)
    climb = [
        (0.4, 0.09 * step, ring(r, 0.8, [root * part, root * part * 2.0], 0.22, 0.03, 0.4))
        for step, part in enumerate((2, 3, 4, 6))
    ]
    return hall(r, mix(
        (0.45, 0, low_hum(1.3, root / 8, 0.25, 0.35)),
        (0.35, 0, choir(pad(r, 1.35, [root / 2, root * 0.75, root], 8, 0.8)) * env(1.35, 0.26, 0.35, 0.1)),
        (0.45, 0, shine(r, 1.35, [root * 4, root * 6], 0.26, 0.3, 0.15)),
        *climb,
        (0.3, 0, whoosh(r, 1.35, 0.28, 1500, 4500, 2500, 0.5, 0.3)),
    ), 0.8, 0.3, 8000)


@sound(2, 2.0, 0.6, 2000, 0.25)
def great_heal(r):
    return hall(r, mix(
        (0.35, 0, low_hum(1.7, 110, 0.3, 0.4)),
        (0.35, 0, choir(pad(r, 1.8, [220, 330, 440, 660], 14, 0.8)) * env(1.8, 0.28, 0.45, 0.2)),
        (0.5, 0, shine(r, 1.8, [2637, 3520, 5274], 0.3, 0.45, 0.2)),
        (0.7, 0, whoosh(r, 1.8, 0.32, 3000, 9000, 6000, 0.6, 0.6)),
    ), 1.1, 0.35, 12000)


@sound(2, 0.95, 0.68, 1500, 0.0)
def drink(r):
    out = [(0.55, 0, noise(r, 0.9, 2500, 6000) * env(0.9, 0.3, 0.16))]
    for index, at in enumerate((0.0, 0.17, 0.34)):
        pitch = about(r, 330 + 70 * index)
        gulp = sine(glide(0.14, (0, pitch), (0.05, pitch * 0.7), (0.14, pitch * 2.0))) * env(0.14, 0.015, 0.035)
        out.append((0.4 + 0.1 * index, at, gulp))
    out.append((0.65, 0.0, drops(r, 0.6, 30, 1200, 3600)))
    out.append((0.35, 0.33, ring(r, 0.5, [2350.0, 3525.0], 0.12, 0.02)))
    return mix(*out)


@sound(2, 1.7, 0.7, 1700, 0.0)
def inspire(r):
    # Plucked open fifths, like a lute in a hall.
    out = []
    for index, note in enumerate((147, 220, 294, 440)):
        pluck = ring(r, 1.4, note * np.arange(1, 13), 0.55, 0.002, 0.78)
        out.append((0.45 + 0.1 * index, 0.09 * index, pluck))
    out.append((0.35, 0, choir(pad(r, 1.5, [294, 440], 12, 0.8)) * env(1.5, 0.3, 0.4, 0.2)))
    out.append((0.4, 0, whoosh(r, 1.5, 0.3, 2500, 7000, 4000, 0.6, 0.35)))
    return hall(r, mix(*out), 0.9, 0.3, 7000)


# --- force and arcane --------------------------------------------------------

@sound(3, 1.05, 0.78, 1300, 0.45)
def cast_force(r):
    return hall(r, warm(mix(
        (0.8, 0, boom(0.9, 190, 52, 0.09, 0.27, 0.02)),
        (0.65, 0, sweep(r, 0.9, glide(0.9, (0, 1500), (0.2, 600), (0.9, 250)), 0.7) * env(0.9, 0.05, 0.25)),
        (0.4, 0, whoosh(r, 0.7, 0.08, 1500, 4500, 1800, 0.6, 0.12)),
    ), 1.2), 0.6, 0.2, 3500)


@sound(3, 0.85, 0.8, 1400, 0.55)
def hit_force(r):
    return hall(r, warm(mix(
        (0.85, 0, thud(r, 0.6, 62, 0.13)),
        (0.6, 0, smack(r, 0.4, 300, 2200, 0.06)),
        (0.45, 0, smack(r, 0.3, 3500, 11000, 0.06)),
        (0.45, 0, ring(r, 0.6, about(r, 330) * np.array([1, 1.5, 2.67, 3.9]), 0.14)),
    ), 1.3), 0.4, 0.2, 5000)


@sound(3, 0.55, 0.72, 1500, 0.0)
def missile(r):
    pitch = about(r, 520)
    dart = sine(glide(0.45, (0, pitch * 0.6), (0.07, pitch * 2.1), (0.45, pitch * 0.8)))
    return mix(
        (0.6, 0, boom(0.4, 150, 80, 0.05, 0.09, 0.02)),
        (0.2, 0, dart * env(0.45, 0.05, 0.08)),
        (0.6, 0, whoosh(r, 0.5, 0.06, 700, 1700, 600, 0.7, 0.13)),
        (0.2, 0, whoosh(r, 0.4, 0.05, 3000, 6500, 3000, 0.5, 0.07)),
    )


@sound(3, 0.7, 0.74, 1200, 0.25)
def missile_hit(r):
    return hall(r, mix(
        (0.6, 0, thud(r, 0.4, 95, 0.07)),
        (0.8, 0, ring(r, 0.55, about(r, 290) * np.array([1, 1.34, 2.2, 3.1]), 0.14, 0.004, 0.55)),
        (0.55, 0, smack(r, 0.3, 400, 3000, 0.04)),
    ), 0.4, 0.2, 3000)


@sound(3, 1.0, 0.74, 1500, 0.0)
def cast_arcane(r):
    root = about(r, 185, 0.05)
    swell = pad(r, 0.85, [root, root * 1.5, root * 2.25], 8, 1.0, 0.01) * env(0.85, 0.18, 0.17, 0.05)
    return hall(r, mix(
        (0.35, 0, boom(0.8, 60, 85, 0.3, 0.2, 0.15)),
        (0.65, 0, swell),
        (0.75, 0, whoosh(r, 0.85, 0.2, 350, 1300, 600, 0.55, 0.18)),
        (0.12, 0, whoosh(r, 0.8, 0.2, 2500, 5000, 2500, 0.5, 0.15)),
    ), 0.6, 0.2, 5000)


@sound(3, 1.1, 0.8, 1300, 0.5)
def hit_arcane(r):
    return hall(r, mix(
        (0.9, 0, thud(r, 0.9, 58, 0.15)),
        (0.6, 0, ring(r, 0.8, about(r, 210) * np.array([1, 1.5, 2.25, 3.4]), 0.2, 0.004, 0.5)),
        (0.45, 0, smack(r, 0.4, 500, 4000, 0.06)),
    ), 0.6, 0.18, 3500)


# --- class abilities ---------------------------------------------------------

@sound(2, 1.5, 0.7, 1300, 0.25)
def vanish(r):
    line = glide(1.35, (0, 260), (0.3, 1500), (1.35, 380))
    away = sine(glide(1.35, (0, 220), (0.3, 640), (1.35, 160))) * env(1.35, 0.28, 0.35)
    return hall(r, mix(
        (0.9, 0, sweep(r, 1.35, line, 0.6) * env(1.35, 0.28, 0.35, 0.1)),
        (0.45, 0, away),
        (0.4, 0, boom(1.2, 70, 100, 0.3, 0.35, 0.2)),
    ), 1.0, 0.3, 4000)


@sound(3, 1.3, 0.74, 900, 0.25)
def wind(r):
    return mix(
        (0.5, 0, noise(r, 1.15, 40, 160) * env(1.15, 0.22, 0.25, 0.05)),
        (1.0, 0, whoosh(r, 1.15, 0.25, 190, 480, 200, 0.75, 0.28)),
        (0.25, 0, whoosh(r, 1.15, 0.27, 900, 2200, 800, 0.6, 0.2)),
    )


@sound(2, 0.42, 0.85, 900, 0.0)
def dash(r):
    return mix(
        (1.0, 0, boom(0.38, 150, 75, 0.06, 0.08, 0.025)),
        (0.6, 0, whoosh(r, 0.38, 0.04, 200, 420, 150, 0.7, 0.07)),
    )


@sound(2, 1.5, 0.85, 900, 0.2)
def breath(r):
    lungs = choir(noise(r, 1.35, 150, 5000, 1)) * env(1.35, 0.32, 0.22)
    return mix(
        (1.0, 0, boom(1.3, 62, 88, 0.4, 0.28, 0.25)),
        (0.3, 0, pad(r, 1.35, [131, 196], 5, 1.4) * env(1.35, 0.3, 0.3)),
        (0.22, 0, lungs),
        (0.1, 0, noise(r, 1.35, 3000, 9000) * env(1.35, 0.3, 0.2)),
    )


@sound(2, 0.6, 0.72, 1200, 0.3)
def surge(r):
    rise = pad(r, 0.5, [220, 330], 8, 0.9) * env(0.5, 0.2, 0.06)
    return mix(
        (0.3, 0, thud(r, 0.4, 95, 0.09)),
        (0.8, 0, whoosh(r, 0.5, 0.22, 350, 1350, 700, 0.6, 0.07)),
        (0.6, 0, rise),
    )


def sample(name, pitch=1.0):
    with wave.open(str(RECORDED / (name + ".wav")), "rb") as file:
        step = file.getframerate() / RATE * pitch
        x = np.frombuffer(file.readframes(file.getnframes()), "<i2") / 32768.0
    x = band(x, 5, 14000 / max(step, 1.0))
    return np.interp(np.arange(0, len(x) - 1, step), np.arange(len(x)), x)


@sound(1, 0.65)
def flurry(r):
    return mix((0.75, 0, sample("punch", 1.08)), (0.8, 0.14, sample("punch", 1.0)), (1.0, 0.31, sample("punch", 0.88)))


@sound(2, 1.2, 0.68, 1700, 0.35)
def ward(r):
    root = about(r, 262, 0.05)
    plate = ring(r, 1.0, root * np.array([1, 1.51, 2.02, 3.35, 5.1, 8.3, 13.0, 19.0]), 0.24, 0.006, 0.78)
    return hall(r, mix(
        (0.45, 0, thud(r, 0.6, 72, 0.13)),
        (0.95, 0.05, plate),
        (0.35, 0, whoosh(r, 0.9, 0.12, 1500, 5000, 2500, 0.8, 0.14)),
    ), 0.7, 0.2, 8000)


@sound(2, 1.25, 0.78, 1200, 0.35)
def mark(r):
    return hall(r, mix(
        (0.95, 0, boom(1.0, 105, 64, 0.12, 0.25, 0.08)),
        (0.4, 0, grains(r, 0.8, 60, 250, 1800, 0.01, 1.4)),
        (0.35, 0, whoosh(r, 1.1, 0.18, 300, 800, 300, 0.7, 0.25)),
        (0.3, 0, whoosh(r, 1.0, 0.18, 3000, 6000, 3500, 0.8, 0.2)),
    ), 0.6, 0.15, 5000)


@sound(2, 2.35, 0.88, 700, 0.7)
def rage(r):
    seconds = 1.6
    growl = pad(r, seconds, [46, 69], 12, 0.9, 0.02) * (1 + 0.6 * sine(np.full(int(seconds * RATE), 27.0)))
    return hall(r, warm(mix(
        (1.1, 0, boom(seconds, 95, 47, 0.3, 0.5, 0.18)),
        (0.5, 0, band(growl, 60, 420) * env(seconds, 0.25, 0.35, 0.25)),
        (0.3, 0, noise(r, seconds, 70, 260, 1) * env(seconds, 0.25, 0.4)),
    ), 1.2), 0.8, 0.15, 900, 40)


@sound(2, 1.4, 0.72, 1700, 0.5)
def oath(r):
    return hall(r, mix(
        (0.8, 0, low_hum(1.2, 65.4, 0.28, 0.35, 0.25)),
        (0.4, 0, choir(pad(r, 1.2, [131, 196, 262], 18, 0.8)) * env(1.2, 0.28, 0.35, 0.2)),
        (0.28, 0, ring(r, 1.2, np.array([1310, 1965, 2620, 3930]), 0.7, 0.2, 0.8)),
        (0.6, 0, whoosh(r, 1.2, 0.3, 2000, 7500, 6000, 0.6, 0.45)),
    ), 0.7, 0.2, 9000)


@sound(2, 1.95, 0.8, 1600, 0.8)
def smite(r):
    return hall(r, warm(mix(
        (1.05, 0, thud(r, 1.0, 54, 0.2)),
        (0.6, 0, smack(r, 0.5, 5000, 13000, 0.12)),
        (0.5, 0, ring(r, 0.9, about(r, 440) * np.array([1, 1.5, 2.76, 5.4]), 0.25)),
        (0.35, 0, smack(r, 0.2, 400, 2500, 0.03)),
    ), 1.4), 0.6, 0.15, 6000)


@sound(2, 1.85, 0.74, 1200, 0.5)
def transform(r):
    bones = grains(r, 0.9, 26, 300, 1500, 0.012, 1.2)
    beast = band(pad(r, 1.6, [73, 78], 14, 0.7, 0.03), 120, 1100) * env(1.6, 0.3, 0.35, 0.1)
    return hall(r, mix(
        (0.6, 0, boom(1.5, 55, 90, 0.4, 0.4, 0.2)),
        (0.85, 0, whoosh(r, 1.65, 0.27, 500, 1500, 700, 0.7, 0.45)),
        (0.35, 0, bones),
        (0.35, 0.05, beast),
        (0.2, 0, whoosh(r, 1.6, 0.3, 3000, 5000, 2500, 0.6, 0.3)),
    ), 0.8, 0.2, 5000)


@sound(2, 1.8, 0.9, 700, 0.8)
def summon(r):
    return hall(r, warm(mix(
        (1.1, 0, boom(1.5, 38, 66, 0.5, 0.42, 0.28)),
        (0.35, 0, dread(r, 1.5, 130) * env(1.5, 0.3, 0.4, 0.1)),
        (0.25, 0, whoosh(r, 1.5, 0.32, 250, 900, 300, 0.6, 0.35)),
    ), 1.1), 0.9, 0.15, 1500, 40)


# --- weapons and bodies ------------------------------------------------------

@sound(3, 0.65, 0.72, 1100, 0.0)
def fizzle(r):
    return mix(
        (0.35, 0, noise(r, 0.6, 50, 180) * env(0.6, 0.11, 0.1)),
        (0.9, 0, whoosh(r, 0.6, 0.12, 280, 430, 180, 0.65, 0.13)),
        (0.4, 0, noise(r, 0.6, 1800, 9000, 1) * env(0.6, 0.1, 0.09)),
        (0.2, 0.05, grains(r, 0.4, 24, 1500, 6000, 0.002)),
    )


@sound(6, 0.55, 0.7, 1300, 0.0)
def swing(r):
    steel = ring(r, 0.45, about(r, 1900, 0.15) * np.array([1, 1.47, 2.09, 2.9]), 0.12, 0.05, 0.8)
    return mix(
        (0.6, 0, noise(r, 0.5, 50, 190) * env(0.5, 0.07, 0.06)),
        (0.9, 0, whoosh(r, 0.5, about(r, 0.09, 0.2), 350, about(r, 1100, 0.25), 350, 0.85, 0.14)),
        (0.4, 0, whoosh(r, 0.5, 0.1, 2500, about(r, 6000, 0.2), 2500, 0.6, 0.08)),
        (0.1, 0.02, steel),
    )


@sound(3, 0.4, 0.82, 800, 0.0)
def swing_heavy(r):
    return mix(
        (0.7, 0, boom(0.34, 70, 110, 0.1, 0.06, 0.08)),
        (0.9, 0, whoosh(r, 0.34, 0.09, 130, 360, 140, 0.7, 0.06)),
    )


@sound(4, 0.2, 0.78, 900, 0.0)
def swing_quick(r):
    return mix(
        (0.5, 0, boom(0.18, 210, 110, 0.03, 0.03, 0.02)),
        (0.9, 0, whoosh(r, 0.18, 0.03, 350, about(r, 720, 0.2), 300, 0.6, 0.035)),
    )


@sound(3, 0.42, 0.74, 1400, 0.0)
def shoot(r):
    note = about(r, 205)
    string = ring(r, 0.35, note * np.array([1, 2.01, 3.03, 4.08, 5.1, 6.2]), 0.095, 0.001, 0.85)
    return mix(
        (1.05, 0, string),
        (0.5, 0, smack(r, 0.1, 900, 4500, 0.012)),
        (0.7, 0.01, whoosh(r, 0.36, 0.04, 700, 1500, 600, 0.7, 0.07)),
    )


@sound(3, 0.42, 0.76, 1300, 0.0)
def stick(r):
    return mix(
        (1.0, 0, thud(r, 0.3, 95, 0.025)),
        (0.4, 0, ring(r, 0.35, about(r, 420) * np.array([1, 1.7, 2.9, 4.4]), 0.03, 0.001, 0.8)),
        (0.45, 0, smack(r, 0.2, 1200, 7000, 0.012)),
        (0.2, 0.02, grains(r, 0.3, 35, 1200, 7000, 0.003, 1.8)),
    )


@sound(1, 0.29)
def hurt(r):
    # FxSound changes the pitch a little on every hit.
    return sample("punch")


@sound(1, 0.56)
def critical(r):
    # The same punch, heavier, with a second push into the body.
    return mix((1.0, 0, sample("punch", 0.88)), (0.5, 0.06, sample("punch", 0.8)))


def spatter(r, seconds, count, low, high, first=0.0):
    """Wet drops hitting the ground: tiny bursts of noise, never a tone."""
    out = np.zeros(int(seconds * RATE))
    for at in first + r.random(count) ** 1.7 * (seconds - first - 0.05):
        size = r.uniform(0.003, 0.011)
        n = int(size * 5 * RATE)
        drop = band(r.standard_normal(n + 64), low, about(r, high, 0.4))[:n]
        drop *= np.minimum(np.arange(n) / (0.001 * RATE), 1) * np.exp(-np.arange(n) / RATE / size)
        start = int(at * RATE)
        n = min(n, len(out) - start)
        out[start : start + n] += drop[:n] * r.uniform(0.2, 1.0) ** 2
    return out


@sound(4, 0.5, 1.0, 1700)
def blood(r):
    # A quick wet burst, then drops rain down.
    seconds = 0.5
    jet = sweep(r, seconds, glide(seconds, (0, about(r, 2600, 0.15)), (0.1, 1300), (seconds, 700)), 0.9)
    lumps = np.clip(1 + 35 * band(r.standard_normal(len(jet)), 25, 110), 0.05, 3)
    return mix(
        (0.8, 0, noise(r, seconds, 600, 5000, 1) * env(seconds, 0.001, 0.018)),
        (0.9, 0.004, jet * lumps * env(seconds, 0.004, 0.055)),
        (0.8, 0, noise(r, seconds, 130, 520, 1) * env(seconds, 0.003, 0.035)),
        (0.5, 0, spatter(r, seconds, 34, 500, 3500, 0.05)),
    )


@sound(3, 1.13, 1.0, 2400)
def bones(r):
    # A skeleton comes apart: dry pieces knock together and roll away.
    out = [(0.5, 0, noise(r, 0.3, 400, 3500, 1) * env(0.3, 0.001, 0.015))]
    for at in np.sort(r.random(15) ** 1.6 * 0.6):
        pitch = np.exp(r.uniform(np.log(750), np.log(2100)))
        piece = ring(r, 0.09, pitch * np.array([1, 1.63, 2.71]), 0.009, 0.001, 0.7)
        out.append((r.uniform(0.35, 0.8) * (1 - at), at, piece))
    out.append((0.25, 0.02, grains(r, 0.6, 50, 1200, 5000, 0.002, 1.5)))
    return mix(*out)


@sound(3, 0.91, 1.0, 900)
def fall(r):
    # Straw, leaves or stone settle; no knock, it would sound like a drum.
    return mix(
        (0.8, 0, noise(r, 0.5, 90, 420, 1) * env(0.5, 0.015, 0.06)),
        (0.5, 0.02, noise(r, 0.45, 600, 2600, 1) * env(0.45, 0.03, 0.09)),
        (0.3, 0.03, grains(r, 0.4, 60, 700, 3000, 0.003, 1.4)),
    )


# --- moving about -------------------------------------------------------------

def rustle(r, seconds, count, low, high, shape):
    """Blades of grass brush past: hundreds of soft, overlapping breaths of
    noise. Each one swells and fades, so none is heard as a click."""
    n = int(seconds * RATE)
    out = np.zeros(n)
    chance = np.maximum(shape, 0) / np.sum(np.maximum(shape, 0))
    for middle in r.choice(n, count, p=chance):
        size = int(r.uniform(0.006, 0.022) * RATE)
        centre = np.exp(r.uniform(np.log(low), np.log(high)))
        blade = band(r.standard_normal(size + 256), centre * 0.6, centre * 1.6, 2)[:size]
        blade *= np.hanning(size) * r.uniform(0.2, 1.0) / loud(blade)
        first = max(0, middle - size // 2)
        part = blade[: n - first]
        out[first : first + len(part)] += part
    return out


@sound(12, 0.24, 1.0, 1700)
def step(r):
    # A foot sinks into grass: the heel presses, the sole rolls over it.
    seconds = 0.24
    t = clock(seconds)
    roll = about(r, 0.085, 0.2)
    shape = np.exp(-(((t - 0.04) / 0.02) ** 2)) + r.uniform(0.45, 0.8) * np.exp(-(((t - roll) / 0.032) ** 2))
    return mix(
        (1.0, 0, rustle(r, seconds, 260, 450, 1700, shape)),
        (0.35, 0, noise(r, seconds, 350, 1500, 1) * shape),
    )


@sound(4, 0.4, 1.0, 1800)
def step_water(r):
    return mix(
        (0.8, 0, whoosh(r, 0.4, 0.05, 500, 1100, 500, 0.9, 0.07)),
        (0.5, 0, noise(r, 0.3, 120, 500, 1) * env(0.3, 0.01, 0.04)),
        (0.45, 0.04, spatter(r, 0.34, 16, 500, 2800)),
    )


def gurgle(r, seconds, groups, low, high):
    """Air escapes under water: bubbles in short runs, each run climbing."""
    out = np.zeros(int(seconds * RATE))
    for at in np.sort(r.random(groups)) * (seconds - 0.3):
        pitch = np.exp(r.uniform(np.log(low), np.log(high)))
        for _ in range(r.integers(3, 7)):
            fade = r.uniform(0.018, 0.04) * (low / pitch) ** 0.3
            t = clock(min(fade * 5, 0.2))
            wobble = 2 * np.pi * pitch * (t + r.uniform(2, 5) * t**2)
            blip = np.sin(wobble) * np.minimum(t / 0.005, 1) * np.exp(-t / fade) * r.uniform(0.4, 1)
            first = int(at * RATE)
            n = min(len(blip), len(out) - first)
            if n <= 0:
                break
            out[first : first + n] += blip[:n]
            at += r.uniform(0.025, 0.07)
            pitch *= r.uniform(0.95, 1.22)
    return out


@sound(6, 1.2, 1.0, 1900)
def stroke(r):
    # A hand slaps in, water folds over it, bubbles rise, drops fall back.
    seconds = 1.2
    n = int(seconds * RATE)
    fold = whoosh(r, seconds, about(r, 0.2, 0.2), 350, about(r, 950, 0.2), 380, 1.0, 0.13)
    lumps = np.clip(1 + 60 * band(r.standard_normal(n), 9, 28), 0.05, 2.6)
    return mix(
        (0.45, 0, noise(r, 0.4, 250, 1500, 1) * env(0.4, 0.012, 0.045)),
        (0.7, 0.03, fold * lumps),
        (0.75, 0.12, gurgle(r, 1.0, 4, 230, 620)),
        (0.4, 0.15, drops(r, 0.95, 12, 500, 1300, 1.3)),
        (0.35, 0.2, spatter(r, 0.95, 26, 500, 2800)),
    )


@sound(3, 1.45, 1.0, 1700)
def splash(r):
    # A body falls into water.
    seconds = 1.1
    burst = sweep(r, seconds, glide(seconds, (0, 1700), (0.2, 800), (seconds, 400)), 1.0)
    return mix(
        (1.0, 0, burst * env(seconds, 0.01, 0.14)),
        (0.7, 0.02, noise(r, 1.0, 70, 320, 1) * env(1.0, 0.02, 0.13)),
        (0.45, 0.12, spatter(r, 0.95, 60, 500, 3000)),
        (0.55, 0.2, gurgle(r, 0.9, 5, 180, 560)),
    )


@sound(4, 0.4, 1.0, 900)
def wing(r):
    flap = whoosh(r, 0.4, 0.09, 140, about(r, 380, 0.15), 160, 0.8, 0.07)
    cloth = np.clip(1 + 40 * band(r.standard_normal(len(flap)), 20, 60), 0.3, 2)
    return mix((1.0, 0, flap * cloth), (0.3, 0.02, whoosh(r, 0.36, 0.08, 700, 1500, 700, 0.7, 0.05)))


@sound(3, 2.2, 1.0, 900)
def air(r):
    # Wind around a hero who flies by magic; the next copy overlaps this one.
    gust = glide(2.2, (0, 230), (about(r, 1.0, 0.15), about(r, 460, 0.15)), (2.2, 240))
    shape = np.sin(np.linspace(0, np.pi, int(2.2 * RATE)))
    return mix((1.0, 0, sweep(r, 2.2, gust, 0.7) * shape), (0.35, 0, noise(r, 2.2, 50, 170) * shape))


# --- places ------------------------------------------------------------------

@sound(1, 10.0, 1.0, 1300, 0.0, True)
def water(r):
    # Small waves lap at the shore.
    seconds = 11.0
    n = int(seconds * RATE)
    swell = np.clip(0.9 + 120 * band(r.standard_normal(n), 0.15, 0.6), 0.2, 2.0)
    ripple = np.clip(1 + 40 * band(r.standard_normal(n), 2, 7), 0.3, 1.9)
    return mix(
        (0.7, 0, noise(r, seconds, 140, 620, 1) * swell),
        (0.45, 0, noise(r, seconds, 600, 1900, 1) * swell * ripple),
        (0.3, 0, drops(r, seconds, 34, 220, 620)),
    )


# --- the undead --------------------------------------------------------------

def throat(r, seconds, pitch, rough, vowels):
    """A dead voice: an unsteady, creaking tone and breath through a mouth.

    vowels: (first resonance, second resonance) at the start and at the end.
    """
    n = int(seconds * RATE)
    shake = 1 + 1.6 * band(r.standard_normal(n), 2, 9) * 2 + rough * band(r.standard_normal(n), 25, 70)
    phase = np.cumsum(pitch * np.clip(shake, 0.6, 1.5)) / RATE
    creak = 2 * (phase % 1.0) - 1 + 0.6 * (2 * (phase / 2 % 1.0) - 1)
    source = creak + 0.5 * r.standard_normal(n)
    (a1, a2), (b1, b2) = vowels
    turn = np.linspace(0, 1, n)
    first = band(source, a1 * 0.8, a1 * 1.25, 3) + 0.5 * band(source, a2 * 0.85, a2 * 1.2, 3)
    last = band(source, b1 * 0.8, b1 * 1.25, 3) + 0.5 * band(source, b2 * 0.85, b2 * 1.2, 3)
    return first * (1 - turn) + last * turn


@sound(4, 1.9, 1.0, 1100)
def moan(r):
    base = about(r, 82, 0.12)
    line = glide(1.7, (0, base * 0.9), (0.5, base * 1.15), (1.7, base * 0.72))
    voice = throat(r, 1.7, line, 3.0, ((430, 980), (310, 720))) * env(1.7, 0.3, 0.35, 0.45)
    return hall(r, mix((1.0, 0, voice), (0.2, 0, noise(r, 1.7, 300, 1600, 1) * env(1.7, 0.4, 0.4, 0.3))), 0.8, 0.2, 1500)


@sound(4, 0.9, 1.0, 1300)
def growl(r):
    base = about(r, 68, 0.12)
    line = glide(0.8, (0, base), (0.15, base * 1.5), (0.8, base * 0.8))
    voice = throat(r, 0.8, line, 9.0, ((520, 1150), (380, 820))) * env(0.8, 0.05, 0.16, 0.2)
    return hall(r, warm(mix((1.0, 0, voice), (0.3, 0, noise(r, 0.8, 90, 500, 1) * env(0.8, 0.05, 0.2))), 1.3), 0.5, 0.15, 1500)


@sound(4, 0.9, 1.0, 1700)
def rattle(r):
    # Dry joints and a breath through an empty jaw.
    out = [(0.4, 0.1, noise(r, 0.75, 500, 1700, 1) * env(0.75, 0.2, 0.14))]
    at = 0.0
    while at < 0.55:
        pitch = np.exp(r.uniform(np.log(600), np.log(1500)))
        piece = ring(r, 0.07, pitch * np.array([1, 1.63, 2.71]), 0.006, 0.001, 0.6)
        out.append((r.uniform(0.3, 0.75), at, piece))
        at += r.uniform(0.03, 0.095)
    return mix(*out)


@sound(4, 2.2, 1.0, 1500)
def wail(r):
    base = about(r, 250, 0.1)
    line = glide(1.9, (0, base * 0.85), (0.6, base * 1.2), (1.9, base * 0.7))
    tremor = 1 + 0.02 * np.sin(2 * np.pi * 5.2 * clock(1.9))
    shape = env(1.9, 0.5, 0.4, 0.3)
    voice = sine(line * tremor) + 0.4 * sine(line * 1.505)
    return hall(r, mix(
        (0.45, 0, voice * shape),
        (0.9, 0, sweep(r, 1.9, line * 2.4, 0.35) * shape),
        (0.35, 0, noise(r, 1.9, 60, 220) * shape),
    ), 1.3, 0.45, 2000)


# --- common tone --------------------------------------------------------------

def deepen(r, x, seconds, lower, dark, rumble):
    if lower != 1.0:
        x = band(x, 20, 14000 * lower)
        x = np.interp(np.arange(0, len(x) - 1, lower), np.arange(len(x)), x)
    if dark:
        x = band(x, 20, dark, 1)
    if rumble:
        window = int(RATE * 0.05)
        peak = np.convolve(x**2, np.ones(window), "same").argmax() / RATE
        start = max(peak - 0.03, 0.0)
        length = max(seconds - start, 0.3)
        roll = mix(
            (0.7, 0, noise(r, length, 60, 420, 1) * env(length, 0.03, length * 0.25)),
            (0.5, 0.04, thud(r, length, 42, length * 0.25)),
        )
        x = warm(mix((1.0, 0, x), (rumble, start, hall(r, roll, 0.6, 0.25, 1200, 50))), 1.2)
    return x


# --- close detail and outdoor reflections -------------------------------------

# Layers are (source, gain relative to the recipe, time in seconds, playback rate).
# Keep the transient of a projectile separate from the heavier impact.
FOLEY = {
    "swing": [("brush", .28, .035, 1.65), ("steel", .12, .09, 1.3)],
    "swing_heavy": [("axe", .95, 0, 1.3), ("cloth", .23, .03, 1.6)],
    "swing_quick": [("cloth", .35, 0, 2.4)],
    "shoot": [("snap", .2, 0, 1.22), ("brush", .21, .015, 1.9)],
    "stick": [("wood", .96, 0, 1.13)],
    "critical": [("rock", .38, .015, 1.7), ("snap", .3, 0, .8)],
    "flurry": [("cloth", .27, .03, 1.7), ("snap", .24, .31, 1.15)],
    "step": [("boot", .45, .012, 1.3), ("brush", .25, .022, 2.2)],
    "step_water": [("slop", 1.45, 0, 1.3)],
    "stroke": [("swish", 1.1, 0, 1), ("paddle", .48, .12, 1.4)],
    "splash": [("plunge", 1.5, 0, 1), ("lap", .5, .08, 1.65)],
    "wing": [("cloth", 1, 0, 1.3)],
    "air": [("brush", .12, .75, .56)],
    "blood": [("squelch", 1.35, 0, .87)],
    "bones": [("clatter", 1.4, 0, 1.45)],
    "fall": [("rock", 1, 0, 1.54), ("wood", .42, .045, .8)],
    "vanish": [("exhale", .41, .035, 1.2)],
    "moan": [("groan", 1.7, 0, 1)],
    "growl": [("snarl", 1.8, 0, 1.23)],
    "rattle": [("teeth", 1.3, 0, 1.35)],
    "wail": [("howl", 1.5, 0, 1.16)],
    "cast_fire": [("axe", .48, .005, 1.23), ("sizzle", .15, .06, 1.6)],
    "cast_cold": [("shards", .44, .06, 1.54)],
    "cast_lightning": [("voltage", .65, 0, 1.88)],
    "cast_liquid": [("bubbles", .59, .04, 1.8)],
    "cast_dark": [("groan", .3, 0, .72)],
    "cast_holy": [("steel", .18, .12, 1.36)],
    "cast_force": [("axe", .44, 0, 1.42)],
    "cast_arcane": [("exhale", .2, .05, 1.83)],
    "missile": [("brush", .28, .02, 2.1)],
    "missile_hit": [("snap", .37, 0, 1.7)],
    "hit_fire": [("blast", .5, 0, 1.63), ("crackle", .24, .075, 1.22)],
    "hit_cold": [("shards", 1.05, 0, 1.14)],
    "hit_lightning": [("voltage", .95, 0, 1.57)],
    "hit_liquid": [("squelch", .85, 0, 1.2), ("sizzle", .5, .03, 1.55)],
    "hit_dark": [("snarl", .52, .03, .78)],
    "hit_holy": [("steel", .36, .024, .88)],
    "hit_force": [("rock", .48, 0, 1.8)],
    "hit_arcane": [("shards", .42, .03, 1.43)],
    "mind": [("howl", .32, 0, 1.9)],
    "fizzle": [("sizzle", .32, .05, 1.84)],
    "explosion": [("blast", 1.5, 0, 1), ("crackle", .3, .19, .93)],
    "hit_thunder": [("thunder", 1.6, 0, 1.12)],
    "lightning_bolt": [("voltage", 1, 0, 1.45), ("thunder", 1.32, .085, 1.08)],
    "shatter": [("rock", .85, 0, 1.13), ("shards", 1.2, .024, .86)],
    "flames": [("burst", .78, .012, .95), ("crackle", .45, .29, 1.23)],
    "frost_wave": [("shards", .59, .03, .78), ("brush", .32, .14, .65)],
    "spray": [("paddle", .5, 0, 1.61), ("sizzle", .65, .085, 1.4)],
    "holy_fire": [("burst", .42, .01, 1.46)],
    "toll": [("steel", .65, 0, .49)],
    "bind": [("clatter", .45, .13, .92)],
    "blessing": [("steel", .12, .24, 1.24)],
    "wind": [("cloth", .32, .04, .75)],
    "heal": [("bubbles", .18, .04, 1.8)],
    "great_heal": [("exhale", .22, .06, .78)],
    "drink": [("gulp", .78, .11, .84), ("bubbles", .41, 0, 1.64)],
    "summon": [("rock", .68, .18, .84)],
    "breath": [("exhale", 1.12, .145, .92)],
    "surge": [("axe", .65, 0, 1.38)],
    "inspire": [("steel", .12, .04, 1.62)],
    "dash": [("cloth", .82, 0, 1.68)],
    "ward": [("steel", .52, 0, 1.08)],
    "mark": [("snap", .35, .056, 1.53)],
    "rage": [("roar", 1.1, 0, .94)],
    "oath": [("steel", .44, .08, .78)],
    "smite": [("steel", .48, .01, .93), ("thunder", 1.08, .025, 1.5)],
    "holy_wave": [("blast", .6, .095, 1.29)],
    "transform": [("clatter", .42, .11, 1.15), ("snarl", .7, .25, .88)],
}

# Fundamental in Hz, pressure wave onset, strength. Leave healing and movement light.
POWER = {
    "explosion": (43, 0, 1.08), "hit_thunder": (48, 0, .95),
    "lightning_bolt": (52, .065, .85), "shatter": (56, 0, .78),
    "smite": (51, 0, .98), "holy_wave": (58, .14, .76),
    "rage": (46, .1, .74), "summon": (43, .25, .75),
    "transform": (54, .21, .66), "frost_wave": (61, .11, .56),
    "flames": (58, .065, .58), "holy_fire": (59, .04, .63),
}


def pressure(r, seconds, fundamental):
    # A short compression front followed by turbulent air and a detuned low
    # resonance. Its upper harmonics keep the impact audible on small speakers.
    t = clock(seconds)
    f = about(r, fundamental, .06)
    phase = 2 * np.pi * f * (t + .032 * (1 - np.exp(-t / .021)))
    body = np.sin(phase) + .38 * np.sin(phase * 2.015) + .19 * np.sin(phase * 3.02)
    body *= env(seconds, .008, .36)
    roll = noise(r, seconds, 38, 136, 3) * env(seconds, .05, .61)
    roll *= 1 + .32 * np.sin(t * about(r, 28, .3)) + .2 * np.sin(t * 17)
    wavefront = smack(r, .18, 180, 4900, .017)
    return mix((1, 0, body), (.72, .01, roll), (.46, 0, wavefront),
               (.22, r.uniform(.072, .131), band(wavefront, 130, 900)))


def design(r, name, x, seconds):
    if name == "hurt":
        return x
    layers = [(1, 0, x)]
    if name == "water":
        # The final crossfade spans a second. Leave room for it on both sides.
        for at in (1.1, 3.45, 5.9, 8.1):
            layers.append((r.uniform(.36, .58), at, sample("lap", r.uniform(1.1, 1.45))))
    for source, gain, start, pitch in FOLEY.get(name, ()):
        layers.append((about(r, gain, .12), start, sample(source, about(r, pitch, .1))))
    if name in POWER:
        hz, start, weight = POWER[name]
        layers.append((weight, start, pressure(r, seconds, hz)))
    return mix(*layers)


# --- files -------------------------------------------------------------------

def finish(x, seconds, loop):
    x = band(x, 32, 14000)
    if loop:
        blend = int(LOOP_BLEND * RATE)
        n = int(seconds * RATE)
        part = np.linspace(0, np.pi / 2, blend)
        x[:blend] = x[:blend] * np.sin(part) + x[n : n + blend] * np.cos(part)
        x = x[:n]
    else:
        x = faded(x[: int(seconds * RATE)], seconds)
    # Soft peaks first, or a sharp attack would keep the rest quiet.
    level = 10 ** (LOUDNESS_DB / 20)
    for _ in range(4):
        x = x * level / loud(x)
        x = PEAK * np.tanh(x / PEAK)
    return x


def faded(x, seconds):
    fade_in, fade_out = int(0.002 * RATE), int(min(0.35, seconds / 3) * RATE)
    x[:fade_in] *= np.linspace(0, 1, fade_in)
    x[-fade_out:] *= np.linspace(1, 0, fade_out) ** 1.5
    return x


def main():
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else TARGET
    target.mkdir(parents=True, exist_ok=True)
    built = 0
    for name, (variants, seconds, recipe, tone, loop) in SOUNDS.items():
        for index in range(1, variants + 1):
            path = target / f"{name}_{index}.wav"
            r = np.random.default_rng(zlib.crc32(path.stem.encode()))
            x = deepen(r, recipe(r), seconds, *tone)
            x = finish(design(r, name, x, seconds), seconds, loop)
            with wave.open(str(path), "wb") as file:
                file.setnchannels(1)
                file.setsampwidth(2)
                file.setframerate(RATE)
                file.writeframes((x * 32767).astype("<i2").tobytes())
            built += 1
    print(f"{built} files, {len(SOUNDS)} sounds -> {target}")


if __name__ == "__main__":
    main()
