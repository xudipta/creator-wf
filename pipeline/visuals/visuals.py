#!/usr/bin/env python3
"""Build a vertical kinetic-text video from a script and its narration (FFmpeg only).

    python3 pipeline/visuals/visuals.py output/<date>/<channel>-<slug>

Needs script.txt, voice.mp3 and meta.json in the folder. Style comes from the
"Visual settings" section of the channel profile. Writes video.mp4 (not committed:
videos go to cloud storage) and records video_seconds in meta.json.
"""
import argparse, array, importlib, json, math, re, subprocess, sys, tempfile, textwrap
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
FONTS = ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
         "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
         "/usr/share/fonts/truetype/freefont/FreeSansBold.ttf",
         "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
         "C:/Windows/Fonts/arialbd.ttf"]


def setting(profile, name, default):
    m = re.search(rf"^- {re.escape(name)}:\s*(.+)$", profile, re.M)
    return m.group(1).strip() if m else default


def chunks(text, max_words):
    """Split at punctuation, merge short pieces within a sentence, balance long ones."""
    pieces = re.split(r"(?<=[.!?,;:])\s+", " ".join(text.split()))
    merged = []
    for p in pieces:
        if merged and not re.search(r"[.!?]$", merged[-1]) and len((merged[-1] + " " + p).split()) <= max_words:
            merged[-1] += " " + p
        else:
            merged.append(p)
    out = []
    for p in merged:
        words = p.split()
        if not words:
            continue
        n = -(-len(words) // max_words)
        size = -(-len(words) // n)
        out += [" ".join(words[i:i + size]) for i in range(0, len(words), size)]
    return out


def envelope(audio, fps, n):
    """Per-frame narration loudness 0..1 from the audio file (fast attack, slow release)."""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(audio), "-ac", "1", "-ar", "8000", "-f", "s16le", "-"],
                         check=True, capture_output=True).stdout
    pcm = array.array("h")
    pcm.frombytes(raw[: len(raw) // 2 * 2])
    win = 8000 // fps
    rms = []
    for i in range(n):
        seg = pcm[i * win:(i + 1) * win]
        rms.append(math.sqrt(sum(x * x for x in seg) / len(seg)) if seg else 0.0)
    ref = sorted(rms)[int(len(rms) * 0.95)] or 1.0
    out, cur = [], 0.0
    for r in rms:
        v = min(1.0, r / ref)
        cur = v if v > cur else cur * 0.6 + v * 0.4
        out.append(cur)
    return out


def esc_path(p):
    return str(p).replace("\\", "/").replace(":", "\\:")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("folder")
    a = ap.parse_args()
    folder = Path(a.folder)
    for f in ("script.txt", "voice.mp3", "meta.json"):
        if not (folder / f).is_file():
            sys.exit(f"missing {f} in {folder} (run the earlier steps first)")
    meta = json.loads((folder / "meta.json").read_text())
    profile = (ROOT / "channels" / meta["channel"] / "profile.md").read_text()

    size = setting(profile, "Size", "1080x1920")
    bg, fg, accent = (setting(profile, k, d) for k, d in
                      (("Background", "0B0B10"), ("Text color", "F5F5F5"), ("Accent color", "FFC857")))
    fsize = int(setting(profile, "Font size", "84"))
    width = int(setting(profile, "Max line chars", "18"))
    per = int(setting(profile, "Chunk words", "8"))
    font = next((f for f in FONTS if Path(f).is_file()), None) or sys.exit("no usable bold font found in FONTS")

    style = setting(profile, "Background style", "flat")
    bg2 = setting(profile, "Background 2", bg)
    motion = setting(profile, "Background motion", "0.1")
    bar = setting(profile, "Progress bar", "no").lower() == "yes"
    char_name = setting(profile, "Character", "none")
    char_size = int(setting(profile, "Character size", "540"))
    names = meta.get("cast") or [n.strip() for n in setting(profile, "Cast", "").split(",") if n.strip()]
    specs = {}
    if char_name == "cast":
        cast_file = ROOT / "channels" / meta["channel"] / "cast.json"
        if not cast_file.is_file():
            sys.exit(f"profile sets Character: cast but {cast_file.relative_to(ROOT)} is missing")
        specs = json.loads(cast_file.read_text())
        unknown = [n for n in names if n not in specs]
        if not names or unknown:
            sys.exit(f"cast must name characters from cast.json {sorted(specs)}; got {names}")
        char_size = min(char_size, int(size.split("x")[0]) // len(names))

    parts = chunks((folder / "script.txt").read_text(), per)
    if not parts:
        sys.exit("script.txt is empty")
    total = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                  str(folder / "voice.mp3")], check=True, capture_output=True, text=True).stdout)
    tail = 0.6
    weights = [len(p.split()) for p in parts]
    scale = total / sum(weights)

    with tempfile.TemporaryDirectory() as tmp:
        filters, t, starts = [], 0.0, []
        for i, (part, w) in enumerate(zip(parts, weights)):
            start, end = t, t + w * scale if i < len(parts) - 1 else total + tail
            t = end
            starts.append(start)
            tf = Path(tmp) / f"c{i}.txt"
            tf.write_text(textwrap.fill(part, width))
            color = accent if i == 0 else fg
            filters.append(
                f"drawtext=fontfile='{esc_path(font)}':textfile='{esc_path(tf)}':fontsize={fsize}:fontcolor=0x{color}:"
                f"alpha='min(1,(t-{start:.3f})/0.25)':text_align=center:line_spacing=18:"
                f"x=(w-text_w)/2:y=(h-text_h)/2:enable='between(t,{start:.3f},{end:.3f})'")
        if bar:
            filters.append(f"drawbox=x=0:y=ih-16:w='iw*min(1,t/{total:.3f})':h=16:color=0x{accent}@0.9:t=fill")
        w_, h_ = size.split("x")
        dur = f"{total + tail:.3f}"
        if style == "gradient":
            source = (f"gradients=s={size}:r=30:d={dur}:c0={bg}:c1={bg2}:c2={bg}:nb_colors=3:"
                      f"x0=0:y0=0:x1={w_}:y1={h_}:speed={motion},vignette=PI/5,noise=alls=8:allf=t")
        else:
            source = f"color=c=0x{bg}:s={size}:r=30:d={dur}"
        out = folder / "video.mp4"
        tail_args = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "25", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", str(out)]
        fps = 30
        if char_name == "cast":
            char = importlib.import_module("characters.cast")
            n = math.ceil((total + tail) * fps)
            pulse = lambda x: max([math.exp(-(x - st) * 5) for st in starts if 0 <= x - st < 1.2] or [0.0])
            level = envelope(folder / "voice.mp3", fps, n)
            graph = (f"[0:v][2:v]overlay=x=(W-w)/2:y=H-h-40:shortest=1[b];[b]{','.join(filters)}[v]")
            err = Path(tmp) / "ffmpeg.log"
            cmd = ["ffmpeg", "-y", "-f", "lavfi", "-i", source, "-i", str(folder / "voice.mp3"),
                   "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{char_size * len(names)}x{char_size}", "-r", str(fps), "-i", "-",
                   "-filter_complex", graph, "-map", "[v]", "-map", "1:a"] + tail_args
            with open(err, "w") as ef:
                proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=ef)
                try:
                    for i in range(n):
                        proc.stdin.write(char.render_strip(specs, names, i / fps, level[i], char_size, pulse(i / fps)).tobytes())
                    proc.stdin.close()
                except BrokenPipeError:
                    pass
                code = proc.wait()
            if code:
                sys.exit("ffmpeg failed:\n" + err.read_text()[-800:])
        else:
            cmd = ["ffmpeg", "-y", "-f", "lavfi", "-i", source, "-i", str(folder / "voice.mp3"),
                   "-vf", ",".join(filters)] + tail_args
            r = subprocess.run(cmd, capture_output=True, text=True)
            if r.returncode:
                sys.exit("ffmpeg failed:\n" + r.stderr[-800:])

    meta.update({"video_seconds": round(total + tail, 2), "video_size": size, "chunks": len(parts), "cast": names if char_name == "cast" else []})
    (folder / "meta.json").write_text(json.dumps(meta, indent=2) + "\n")
    print(f"Saved {out} ({len(parts)} chunks, {total + tail:.1f}s, {size})")


if __name__ == "__main__":
    main()
