"""Tiny synthesised sound effects (pure Python, 24 kHz mono) and a mixer.

Names: pop, crunch, ding, boing, sad, whoosh, thud. Used by script lines with "sfx".
"""
import array, math, random, subprocess, wave

RATE = 24000


def _env(i, n, attack=0.005, power=3.0):
    a = int(RATE * attack)
    return (i / a if i < a else (1 - (i - a) / max(1, n - a)) ** power)


def pop():
    n = int(RATE * .1)
    return [math.sin(2 * math.pi * (900 - 600 * i / n) * i / RATE) * _env(i, n) for i in range(n)]


def crunch():
    rnd, out = random.Random(7), []
    for burst in range(3):
        n = int(RATE * .07)
        out += [rnd.uniform(-1, 1) * _env(i, n, .002, 2) * .8 for i in range(n)]
        out += [0.0] * int(RATE * .05)
    return out


def ding():
    n = int(RATE * .6)
    return [(math.sin(2 * math.pi * 1320 * i / RATE) + .4 * math.sin(2 * math.pi * 1980 * i / RATE)) * _env(i, n, .003, 2.5) * .6 for i in range(n)]


def boing():
    n = int(RATE * .45)
    return [math.sin(2 * math.pi * (260 - 120 * i / n + 40 * math.sin(i / RATE * 60)) * i / RATE) * _env(i, n, .004, 1.5) for i in range(n)]


def sad():
    out = []
    for f in (330, 311, 294, 262):
        n = int(RATE * (.28 if f != 262 else .6))
        out += [(math.sin(2 * math.pi * f * i / RATE) + .3 * math.sin(2 * math.pi * 2 * f * i / RATE)) * _env(i, n, .02, 1.2) * .6 for i in range(n)]
    return out


def whoosh():
    rnd, n = random.Random(3), int(RATE * .3)
    return [rnd.uniform(-1, 1) * math.sin(math.pi * i / n) ** 2 * .5 for i in range(n)]


def thud():
    n = int(RATE * .22)
    return [math.sin(2 * math.pi * (130 - 70 * i / n) * i / RATE) * _env(i, n, .002, 2) for i in range(n)]


SOUNDS = {"pop": pop, "crunch": crunch, "ding": ding, "boing": boing, "sad": sad, "whoosh": whoosh, "thud": thud}


def mix(voice_mp3, events, out_wav, gain=0.32):
    """Decode the voice and add sound effects at (seconds, name) events; write a 24 kHz mono wav."""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(voice_mp3), "-ar", str(RATE), "-ac", "1", "-f", "s16le", "-"],
                         check=True, capture_output=True).stdout
    pcm = array.array("h")
    pcm.frombytes(raw[: len(raw) // 2 * 2])
    for at, name in events:
        if name not in SOUNDS:
            raise ValueError(f"unknown sfx {name!r}; known: {sorted(SOUNDS)}")
        start = int(at * RATE)
        for i, v in enumerate(SOUNDS[name]()):
            j = start + i
            if 0 <= j < len(pcm):
                pcm[j] = max(-32768, min(32767, int(pcm[j] + v * gain * 32767)))
    with wave.open(str(out_wav), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(pcm.tobytes())
    return out_wav
