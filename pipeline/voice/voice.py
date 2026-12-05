#!/usr/bin/env python3
"""Generate narration for a saved script with a free, swappable TTS engine.

    python3 pipeline/voice/voice.py output/<date>/<channel>-<slug> [--engine NAME]

Reads script.txt and meta.json from the output folder, voice settings from the
channel profile, writes voice.mp3 and records engine and duration in meta.json.
Engines: kokoro (local neural, recommended), edge (edge-tts, natural, needs network), piper (local neural, needs
PIPER_MODEL path), espeak (offline, robotic). Add an engine by adding a function
to ENGINES.
"""
import argparse, json, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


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
    samples, rate = Kokoro(str(model), str(voices)).create(text_file.read_text(), voice=voice, speed=speed / 100, lang="en-us")
    soundfile.write(str(wav), samples, rate, format="WAV")


def espeak(text_file, wav, voice, speed):
    exe = shutil.which("espeak-ng") or _missing("espeak-ng not installed")
    run([exe, "-v", voice, "-s", str(int(175 * speed / 100)), "-f", str(text_file), "-w", str(wav)])


ENGINES = {"kokoro": kokoro, "edge": edge, "piper": piper, "espeak": espeak}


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

    with tempfile.TemporaryDirectory() as tmp:
        raw = Path(tmp) / "raw"
        used = None
        for engine, voice in plan:
            if engine not in ENGINES:
                print(f"warn: unknown engine {engine!r}", file=sys.stderr)
                continue
            try:
                ENGINES[engine](script, raw, voice, speed)
                used = (engine, voice)
                break
            except (subprocess.CalledProcessError, RuntimeError) as e:
                err = getattr(e, "stderr", b"") or str(e)
                print(f"warn: engine {engine} failed: {str(err).strip()[:200]}", file=sys.stderr)
        if not used:
            sys.exit("all voice engines failed")
        out = folder / "voice.mp3"
        run(["ffmpeg", "-y", "-i", str(raw), "-ar", "44100", "-ac", "1", str(out)])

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
