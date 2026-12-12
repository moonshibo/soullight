"""Original score and synthesized effects for Soul Light."""

import io
import math
import random
import sys
import wave
from array import array
from dataclasses import dataclass
from pathlib import Path

import pygame

RATE = 22050
ASSETS = Path(getattr(sys, "_MEIPASS", Path(__file__).parent)) / "assets"


@dataclass(frozen=True)
class Voice:
    root: int
    partials: tuple
    attack: float
    decay: float
    echo: float
    beat: float


FELT = Voice(57, ((2.002, .34), (3.006, .15), (4.014, .055)), .014, .93, .32, .80)
WORLDS = (
    FELT,
    Voice(54, ((2.006, .16), (3.98, .064)), .021, .85, .39, .78),
    Voice(55, ((2.002, .42), (3.005, .18)), .012, 1.04, .24, .86),
    Voice(60, ((2.001, .21), (3.003, .08)), .032, .82, .34, .72),
    Voice(52, ((2.003, .31), (3.009, .09)), .035, .76, .44, .94),
)
BELL = Voice(57, ((2.004, .08), (3.99, .032)), .012, 2.25, .33, .8)


def _write_wav(target, samples):
    with wave.open(target, "wb") as wav:
        wav.setparams((1, 2, RATE, 0, "NONE", "not compressed"))
        if isinstance(samples, bytearray):
            wav.writeframes(samples)
            return
        pcm = array("h", (round(max(-1, min(1, value)) * 32767) for value in samples))
        if sys.byteorder != "little":
            pcm.byteswap()
        wav.writeframes(pcm.tobytes())


def _mix_key(samples, at, note, gain, duration, voice, *, decay=None):
    phase = math.tau * 440 * 2 ** ((note - 69) / 12) / RATE
    start = round(at * RATE)
    delay = round(voice.echo * RATE)
    decay = decay or voice.decay
    for i in range(min(round(duration * RATE), len(samples) - start)):
        age = i / RATE
        attack = min(1, age / voice.attack)
        release = min(1, (duration - age) / min(.5, duration * .4))
        envelope = gain * attack * (2 - attack) * release**2 * math.exp(-decay * age)
        angle = phase * i
        tone = .78 * math.sin(angle) + .22 * math.sin(angle * 1.0016)
        upper = sum(strength * math.sin(ratio * angle) for ratio, strength in voice.partials)
        value = envelope * (tone + upper * math.exp(-2.7 * age))
        index = start + i
        samples[index] += value
        if index + delay < len(samples):
            samples[index + delay] += value * (.35 if voice == BELL else .12)
        if voice == BELL and index + 2 * delay < len(samples):
            samples[index + 2 * delay] += value * .14


# Bass and four right-hand tones, in semitones relative to the world's tonic.
CHORDS = (
    (-12, -5, 0, 3, 7), (-16, -9, -4, 0, 3), (-9, -2, 3, 7, 10),
    (-14, -7, -2, 2, 5), (-19, -12, -5, 0, 2), (-7, 0, 5, 8, 12),
)
PROGRESSIONS = (
    (0, 1, 2, 3, 5, 1, 4, 0), (0, 4, 1, 5, 0, 2, 3, 4),
    (0, 2, 1, 3, 0, 5, 1, 4), (0, 1, 5, 2, 3, 1, 2, 4),
    (0, 5, 4, 0, 1, 5, 3, 4),
)
# Phrases leave room for the delayed answer. Negative slots are rests.
ROLLS = ((0, 1, 2, 3, 4, 3, 2, -1), (0, 2, 3, 4, 2, 3, -1, -1),
         (0, 1, 3, 2, 4, -1, 3, 2), (0, -1, 2, 3, -1, 4, -1, -1))


def _score(world=0, *, title=False, restored=False, answer=False):
    # Python 3.12's PCM operations let us reuse sampled keys during offline rendering.
    import audioop

    voice = WORLDS[world]
    beat = .8 if title else voice.beat
    bars = 31 if answer else (100 if title else 48)
    rng = random.Random(907 + world * 13 + 79 * title + 53 * answer)
    mix = bytearray(2 * round(bars * 4 * beat * RATE))
    keys = {}

    def play(at, interval, gain, instrument):
        note = voice.root + interval
        key = (instrument, note)
        if key not in keys:
            length = 3 if instrument == BELL else 5
            sound = array("f", [0]) * (length * RATE)
            _mix_key(sound, 0, note, .5, length, instrument)
            keys[key] = array("h", (round(value * 32767) for value in sound)).tobytes()
        data = audioop.mul(keys[key], 2, gain * 2)
        index = 2 * (round(at * RATE) % (len(mix) // 2))
        # Carry the release across the seam even when it spans the last bar.
        while data:
            count = min(len(data), len(mix) - index)
            mix[index:index + count] = audioop.add(mix[index:index + count], data[:count], 2)
            data = data[count:]
            index = 0

    order = PROGRESSIONS[world]
    for bar in range(bars):
        start = bar * 4 * beat
        if answer:
            # These suspended notes work over the entire progression. The
            # 31-bar cycle moves against both the 48- and 100-bar piano parts.
            if bar in (1, 4, 8, 13, 15, 20, 24, 29):
                play(start + 1.5 * beat, rng.choice((7, 12, 14)), .021, BELL)
                if bar % 2:
                    play(start + 2.5 * beat, 12 if bar % 3 else 7, .013, BELL)
            continue
        rise = math.sin(math.pi * bar / (bars - 1)) ** 2
        phrase, step = divmod(bar, 8)
        chord = CHORDS[order[step]]
        if step in (2, 5) and phrase % 3 == 1:
            chord = CHORDS[5 if step == 2 else 2]
        roll = ROLLS[(phrase + step + world) % len(ROLLS)]
        for pulse, slot in enumerate(roll):
            if slot < 0 or (pulse % 2 and rng.random() > .38 + .62 * rise):
                continue
            if step == 7 and pulse > 3:
                break
            gain = (.063 if pulse == 0 else .038) * (.76 + .4 * rise)
            play(start + pulse * beat / 2 + rng.uniform(.002, .022),
                 chord[slot], gain * rng.uniform(.81, 1.09), voice)
        if step in (0, 3, 6) or rise > .36:
            high = chord[3 if step % 2 else 4] + 12
            play(start + beat * .5, high, .034 + .021 * rise, BELL if world == 1 else voice)
            if rise > .18 or restored:
                play(start + beat * 2, chord[2] + 12, .032, voice)
            if rise > .64 and step % 2 == 0:
                play(start + beat * 3, high + (5 if world == 3 else 0), .021, BELL)
        if restored and step in (1, 4, 7):
            play(start + beat, chord[4] + 12, .031, BELL)
    return mix


BED_NAMES = ("title", "exploration", "restoration", "world_2", "world_3", "world_4", "world_5")
WORLD_CUES = ("node", "loading", "welcome", "burst", "fragment", "lantern",
              "soul", "success", "footstep", "jump", "return")


def render_assets(transition_seconds=1.35):
    ASSETS.mkdir(exist_ok=True)
    for name in BED_NAMES:
        world = int(name[-1]) - 1 if name.startswith("world_") else 0
        _write_wav(str(ASSETS / f"{name}.wav"),
                   _score(world, title=name == "title", restored=name == "restoration"))
        if name != "restoration":
            _write_wav(str(ASSETS / f"{name}_bells.wav"),
                       _score(world, title=name == "title", answer=True))
    _write_wav(str(ASSETS / "forest_night.wav"), _forest_night())
    render_cues(transition_seconds)


def render_cues(transition_seconds):
    effects = ASSETS / "effects"
    effects.mkdir(exist_ok=True)
    _write_wav(str(effects / "menu.wav"), _cue_samples("menu"))
    for world in range(len(WORLDS)):
        for kind in WORLD_CUES:
            _write_wav(str(effects / f"{world}_{kind}.wav"),
                       _cue_samples(kind, world, transition_seconds))


def _forest_night():
    """A quiet, continuous rainfall texture made from smoothed noise."""
    length = 24
    rng = random.Random(181)
    samples = array("f", [0]) * (length * RATE)
    water = 0.0
    for i in range(len(samples)):
        water += (rng.uniform(-1, 1) - water) * .025
        fade = min(1, i / RATE, (len(samples) - 1 - i) / RATE)
        samples[i] = water * (.012 + .005 * math.sin(math.tau * i / (8 * RATE))) * fade**2
    return samples


def load_beds():
    return {path.stem: pygame.mixer.Sound(str(path)) for path in ASSETS.glob("*.wav")}


def cue(kind, world=0, transition_seconds=1.35):
    filename = "menu.wav" if kind == "menu" else f"{world}_{kind}.wav"
    path = ASSETS / "effects" / filename
    if path.exists():
        sound = pygame.mixer.Sound(str(path))
        if kind != "loading" or abs(sound.get_length() - transition_seconds) < .001:
            return sound
    stream = io.BytesIO()
    _write_wav(stream, _cue_samples(kind, world, transition_seconds))
    stream.seek(0)
    return pygame.mixer.Sound(file=stream)


def _cue_samples(kind, world=0, transition_seconds=1.35):
    voice = WORLDS[world]
    descent = (
        ((0, 19), (.24, 15), (.50, 12), (.72, 7)),
        ((0, 24), (.19, 19), (.46, 14), (.68, 12)),
        ((0, 15), (.33, 12), (.61, 7), (.75, 3)),
        ((0, 24), (.16, 22), (.36, 19), (.64, 15)),
        ((0, 12), (.29, 7), (.56, 3), (.73, 0)),
    )
    # Each event has its own contour and timing in beats of the cue.
    patterns = {
        "menu": (.19, .025, ((0, 7),)),
        "node": (.38, .051, ((0, 3), (.28, 7))),
        "loading": (transition_seconds, .069, descent[world]),
        "welcome": (2.15, .065, ((0, 19), (.09, 0), (.20, 7), (.34, 12))),
        "burst": (.72, .068, ((0, -12), (.09, 0), (.2, 7))),
        "fragment": (.63, .059, ((0, 7), (.26, 15))),
        "lantern": (1.16, .069, ((0, -5), (.12, 0), (.25, 7), (.38, 12))),
        "soul": (1.4, .067, ((0, 3), (.16, 10), (.33, 12))),
        "success": (1.72, .075, ((0, 0), (.12, 7), (.26, 12), (.4, 19))),
        "footstep": (.16, .039, ((0, -20), (.28, -24))),
        "jump": (.29, .049, ((0, -9), (.22, 0))),
        "return": (.65, .05, ((0, 7), (.24, 0), (.43, -12))),
    }
    duration, gain, notes = patterns[kind]
    samples = array("f", [0]) * round(duration * RATE)
    for i, (offset, interval) in enumerate(notes):
        at = offset * duration
        key_voice = BELL if kind in ("loading", "welcome", "fragment", "soul") and i == 0 else voice
        _mix_key(samples, at, voice.root + interval, gain * .83**i,
                 duration - at, key_voice, decay=13 if kind == "footstep" else 2.5)
    # End the reflection as gently as the dry voice.
    fade = min(round(RATE * .08), len(samples))
    for i in range(fade):
        samples[-i - 1] *= (i / fade) ** 2
    return samples


if __name__ == "__main__":
    render_assets()

