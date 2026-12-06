"""Remotion renderer for the visuals step (optional, `Visuals engine: remotion` in the channel profile).

Python prepares a props.json (timing, cast, loudness, scene events) and Remotion (React) draws every frame:
cats with springs and squash, kitchen set, bowl, emotes, camera punches and karaoke captions. The silent
video is then muxed with the voice (plus sound effects) by FFmpeg. Returns False when it cannot run so the
caller can fall back to the Pillow renderer.
"""
import json, os, shutil, subprocess, sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parent / "remotion"
SUPPORTED_SCENES = {"kitchen", "none"}


def available():
    if not shutil.which("node") or not shutil.which("npx"):
        return "node/npx not found"
    if not (PROJECT / "node_modules" / "remotion").is_dir():
        r = subprocess.run(["npm", "install", "--no-audit", "--no-fund"], cwd=PROJECT, capture_output=True, text=True)
        if r.returncode:
            return "npm install failed: " + r.stderr[-300:]
    return None


def browser_args():
    exe = os.environ.get("REMOTION_BROWSER") or next((p for p in ("/opt/pw-browsers/chromium",) if Path(p).exists()), None)
    return [f"--browser-executable={exe}"] if exe else []


def render(folder, audio, timing, specs, names, levels, size, fps, frames, theme, scene, tail_dir):
    """Render folder/video.mp4. Returns None on success or a reason string for the caller to report."""
    why = available()
    if why:
        return why
    if scene not in SUPPORTED_SCENES:
        return f"scene '{scene}' has no Remotion version"
    odd = [n for n in names if specs[n].get("species") != "cat"]
    if odd:
        return f"Remotion engine only draws cats so far (not {odd})"
    w, h = (int(v) for v in size.split("x"))
    chunks = [{"text": c["text"], "start": c["start"], "end": c["end"], "who": c.get("who"), "words": c["words"]} for c in timing]
    fx = [{"t": c["start"] + c.get("fx_at", 0.0), "key": k, "value": v} for c in timing for k, v in (c.get("fx") or {}).items()]
    emotes = [{"t": c["start"], "who": c.get("who"), "glyph": c["emote"]} for c in timing if c.get("emote")]
    sfx = [{"t": c["start"] + c.get("sfx_at", 0.0), "name": c["sfx"]} for c in timing if c.get("sfx")]
    props = {"width": w, "height": h, "fps": fps, "frames": frames, "scene": scene, "theme": theme, "names": names,
             "cast": {n: specs[n] for n in names}, "chunks": chunks, "levels": [round(v, 3) for v in levels],
             "fx": fx, "emotes": emotes, "sfx": sfx}
    pj, silent = Path(tail_dir) / "props.json", Path(tail_dir) / "silent.mp4"
    pj.write_text(json.dumps(props))
    cmd = ["npx", "remotion", "render", "src/index.jsx", "Main", str(silent), f"--props={pj}", "--log=error",
           "--crf=22", "--concurrency=" + os.environ.get("REMOTION_CONCURRENCY", "4"), *browser_args()]
    r = subprocess.run(cmd, cwd=PROJECT, capture_output=True, text=True)
    if r.returncode or not silent.is_file():
        return "remotion render failed: " + (r.stderr or r.stdout)[-600:]
    r = subprocess.run(["ffmpeg", "-y", "-i", str(silent), "-i", str(audio), "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                        "-c:a", "aac", "-shortest", str(Path(folder) / "video.mp4")], capture_output=True, text=True)
    if r.returncode:
        return "ffmpeg mux failed: " + r.stderr[-400:]
    return None
