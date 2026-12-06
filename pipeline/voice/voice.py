#!/usr/bin/env python3
"""Generate narration for a saved script with a free, swappable TTS engine.

    python3 pipeline/voice/voice.py output/<date>/<channel>-<slug> [--engine NAME]

Reads script.txt and meta.json from the output folder, voice settings from the
channel profile. Each caption chunk is synthesised separately so timing is exact:
writes voice.mp3, timing.json (chunk and word times) and records engine and duration in meta.json.
Engines: kokoro (local neural, recommended), edge (edge-tts, natural, needs network), piper (local neural, needs
PIPER_MODEL path), espeak (offline, robotic). Add an engine by adding a function
to ENGINES.
"""
import argparse, json, os, re, shutil, subprocess, sys, tempfile, wave
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "pipeline"))
import textsplit  # noqa: E402


def setting(profile, name, default=None):
    m = re.search(rf"^- {re.escape(name)}:\s*(.+)$", profile, re.M)
    return m.group(1).strip() if m else default


def _missing(msg):
    raise RuntimeError(msg)


def run(cmd, **kw):
    subprocess.run(cmd, check=True, capture_output=True, **kw)


def edge(text_file, wav, voice, speed):
    exe = shutil.which("edge-tts") or _missing("edge-tts not installed (pip install edge-tts)")
    run([exe, "--voice", voice, f"--rate={speed - 100:+d}%", "--file", str(text_file), "--write-media", str(wav)])


def piper(text_file, wav, voice, speed):
    model = os.environ.get("PIPER_MODEL") or voice
    if not Path(model).is_file():
        raise RuntimeError("set PIPER_MODEL (or Voice) to a downloaded .onnx model file")
    exe = shutil.which("piper") or _missing("piper not installed (pip install piper-tts)")
    run([exe, "-m", model, "--length-scale", f"{100 / speed:.2f}", "-f", str(wav)], input=text_file.read_bytes())


_CACHE = {}


def kokoro(text_file, wav, voice, speed):
    try:
        import soundfile
        from kokoro_onnx import Kokoro
    except ImportError:
        raise RuntimeError("kokoro not installed: run pipeline/voice/get_kokoro.sh")
    d = Path(os.environ.get("KOKORO_MODEL_DIR") or ROOT / "models" / "kokoro")
    model, voices = d / "kokoro-v1.0.onnx", d / "voices-v1.0.bin"
    if not (model.is_file() and voices.is_file()):
        raise RuntimeError(f"kokoro model files missing in {d}: run pipeline/voice/get_kokoro.sh")
    if "k" not in _CACHE:
        _CACHE["k"] = Kokoro(str(model), str(voices))
    samples, rate = _CACHE["k"].create(text_file.read_text(), voice=voice, speed=speed / 100, lang="en-us")
    soundfile.write(str(wav), samples, rate, format="WAV")


def espeak(text_file, wav, voice, speed):
    exe = shutil.which("espeak-ng") or _missing("espeak-ng not installed")
    run([exe, "-v", voice, "-s", str(int(175 * speed / 100)), "-f", str(text_file), "-w", str(wav)])


ENGINES = {"kokoro": kokoro, "edge": edge, "piper": piper, "espeak": espeak}


def synth_chunks(engine, voice, parts, speed, tmp, whos=None, cast=None):
    """Synthesise every caption chunk on its own, as 24 kHz mono wav files.
    With the kokoro engine each speaker uses the voice and speed from the channel's cast.json."""
    wavs = []
    for i, part in enumerate(parts):
        text_file, raw, wav = tmp / f"p{i}.txt", tmp / f"p{i}.raw", tmp / f"p{i}.wav"
        text_file.write_text(part)
        v, sp = voice, speed
        who = whos[i] if whos else None
        if who and engine == "kokoro" and cast.get(who, {}).get("voice"):
            v, sp = cast[who]["voice"], int(round(speed * cast[who].get("speed", 1.0)))
        ENGINES[engine](text_file, raw, v, sp)
        run(["ffmpeg", "-y", "-i", str(raw), "-ar", "24000", "-ac", "1", "-c:a", "pcm_s16le", str(wav)])
        wavs.append(wav)
    return wavs


def join_chunks(parts, wavs, out_path, whos=None, extras=None):
    """Concatenate chunk audio with natural pauses; return the file and exact chunk/word times."""
    rate, pcm, t, timing = 24000, bytearray(), 0.0, []
    for i, (part, wav) in enumerate(zip(parts, wavs)):
        with wave.open(str(wav)) as w:
            data, n = w.readframes(w.getnframes()), w.getnframes()
        dur = n / rate
        lead = float((extras[i] or {}).get("pause", 0)) if extras else 0.0
        if lead:  # comic beat of silence before this line
            pcm += b"\x00\x00" * int(rate * lead)
            t += lead
        item = {"text": part, "start": round(t, 3), "end": round(t + dur, 3),
                "words": textsplit.word_times(part, t, t + dur)}
        if extras and extras[i]:
            item.update({k: v for k, v in extras[i].items() if k != "pause"})
        if whos and whos[i]:
            item["who"] = whos[i]
        timing.append(item)
        gap = textsplit.gap_after(part) if i < len(parts) - 1 else 0.0
        if whos and i < len(parts) - 1 and whos[i + 1] != whos[i]:
            gap = max(gap, 0.28)  # a beat when the speaker changes
        pcm += data + b"\x00\x00" * int(rate * gap)
        t += dur + gap
    with wave.open(str(out_path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(bytes(pcm))
    return out_path, timing


def duration(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                         check=True, capture_output=True, text=True).stdout
    return round(float(out), 2)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("folder")
    ap.add_argument("--engine", help="force one engine, no fallback")
    a = ap.parse_args()

    folder = Path(a.folder)
    script, meta_path = folder / "script.txt", folder / "meta.json"
    if not script.is_file() or not meta_path.is_file():
        sys.exit("folder needs script.txt and meta.json (run the script step first)")
    meta = json.loads(meta_path.read_text())
    profile = (ROOT / "channels" / meta["channel"] / "profile.md").read_text()

    speed = int(setting(profile, "Speed", "100"))
    main_pair = (setting(profile, "Engine"), setting(profile, "Voice"))
    fb_pair = (setting(profile, "Fallback engine"), setting(profile, "Fallback voice"))
    if a.engine:
        plan = [fb_pair if a.engine == fb_pair[0] else (a.engine, main_pair[1])]
    else:
        plan = [p for p in (main_pair, fb_pair) if p[0]]

    per = int(setting(profile, "Chunk words", "8"))
    lines_file, cast_file = folder / "lines.json", ROOT / "channels" / meta["channel"] / "cast.json"
    cast = json.loads(cast_file.read_text()) if cast_file.is_file() else {}
    if lines_file.is_file():  # dialogue: every caption chunk remembers who says it
        spoken = []
        for ln in json.loads(lines_file.read_text()):
            extras = {k: ln[k] for k in ("pause", "fx", "fx_at", "emote", "sfx", "sfx_at") if k in ln}
            for n, c in enumerate(textsplit.chunks(ln["text"], per)):
                spoken.append((ln["who"], c, extras if n == 0 else {}))  # effects fire on a line's first chunk
    else:
        spoken = [(None, c, {}) for c in textsplit.chunks(script.read_text(), per)]
    parts = [c for _, c, _ in spoken]
    whos = [w for w, _, _ in spoken]
    extras_list = [e for _, _, e in spoken]
    if not parts:
        sys.exit("script.txt is empty")

    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        used, wavs = None, []
        for engine, voice in plan:
            if engine not in ENGINES:
                print(f"warn: unknown engine {engine!r}", file=sys.stderr)
                continue
            try:
                wavs = synth_chunks(engine, voice, parts, speed, tmp, whos, cast)
                used = (engine, voice)
                break
            except (subprocess.CalledProcessError, RuntimeError) as e:
                err = getattr(e, "stderr", b"") or str(e)
                print(f"warn: engine {engine} failed: {str(err).strip()[:200]}", file=sys.stderr)
        if not used:
            sys.exit("all voice engines failed")
        joined, timing = join_chunks(parts, wavs, tmp / "all.wav", whos, extras_list)
        out = folder / "voice.mp3"
        run(["ffmpeg", "-y", "-i", str(joined), "-ar", "44100", "-ac", "1", str(out)])
    (folder / "timing.json").write_text(json.dumps({"chunks": timing}, indent=1) + "\n")

    secs = duration(out)
    meta.update({"voice_engine": used[0], "voice": used[1], "voice_seconds": secs})
    meta_path.write_text(json.dumps(meta, indent=2) + "\n")
    lo_hi = re.search(r"(\d+) to (\d+) seconds", profile)
    if lo_hi and not int(lo_hi.group(1)) <= secs <= int(lo_hi.group(2)):
        print(f"warn: {secs}s is outside the profile's {lo_hi.group(1)} to {lo_hi.group(2)} second range", file=sys.stderr)
    if used[0] != plan[0][0]:
        print(f"warn: used fallback engine {used[0]}; re-run with the main engine before publishing", file=sys.stderr)
    print(f"Saved {out.relative_to(ROOT) if out.is_relative_to(ROOT) else out} ({used[0]}, {secs}s)")


if __name__ == "__main__":
    main()
