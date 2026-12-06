#!/usr/bin/env python3
"""Build a vertical kinetic-text video from a script and its narration (FFmpeg only).

    python3 pipeline/visuals/visuals.py output/<date>/<channel>-<slug>

Needs script.txt, voice.mp3 and meta.json in the folder. Style comes from the
"Visual settings" section of the channel profile. Writes video.mp4 (not committed:
videos go to cloud storage) and records video_seconds in meta.json.
"""
import argparse, array, importlib, json, math, re, subprocess, sys, tempfile
from PIL import Image
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "pipeline"))
import textsplit  # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parent))
FONTS = ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
         "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
         "/usr/share/fonts/truetype/freefont/FreeSansBold.ttf",
         "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
         "C:/Windows/Fonts/arialbd.ttf"]


def setting(profile, name, default):
    m = re.search(rf"^- {re.escape(name)}:\s*(.+)$", profile, re.M)
    return m.group(1).strip() if m else default


FONT_FAMILY = {"DejaVuSans-Bold": "DejaVu Sans", "LiberationSans-Bold": "Liberation Sans",
               "FreeSansBold": "FreeSans", "Arial Bold": "Arial", "arialbd": "Arial"}


def ass_color(hex_rgb, alpha="00"):
    r, g, b = hex_rgb[0:2], hex_rgb[2:4], hex_rgb[4:6]
    return f"&H{alpha}{b}{g}{r}&"


def ass_time(sec):
    cs = int(round(sec * 100))
    return f"{cs // 360000}:{cs // 6000 % 60:02d}:{cs // 100 % 60:02d}.{cs % 100:02d}"


def build_ass(timing, total, size, family, fsize, fg, accent, y, colors=None):
    """Captions as ASS: each chunk pops in, unspoken words are dim, each word lights up as it is spoken."""
    w, h = size.split("x")
    out = ["[Script Info]", "ScriptType: v4.00+", f"PlayResX: {w}", f"PlayResY: {h}", "WrapStyle: 0", "",
           "[V4+ Styles]",
           "Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,"
           "StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding",
           f"Style: Cap,{family},{fsize},{ass_color(fg)},{ass_color(fg, '99')},&H00000000&,&H80000000&,-1,0,0,0,100,100,0,0,1,3,0,5,70,70,0,1",
           "", "[Events]", "Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text"]
    for i, c in enumerate(timing):
        end = timing[i + 1]["start"] if i + 1 < len(timing) else total + 0.5
        bounds = [c["start"]] + [wd["end"] for wd in c["words"]]
        tags = ""
        for j, wd in enumerate(c["words"]):
            cs = max(1, int(round(bounds[j + 1] * 100)) - int(round(bounds[j] * 100)))
            tags += f"{{\\k{cs}}}{wd['w']} "
        who_color = (colors or {}).get(c.get("who"))
        if who_color:
            hook = f"\\1c{ass_color(who_color)}\\2c{ass_color(who_color)}"
        else:
            hook = f"\\1c{ass_color(accent)}" if i == 0 else ""
        pop = f"\\an5\\pos({int(w) // 2},{y})\\fad(90,60)\\fscx88\\fscy88\\t(0,160,\\fscx100\\fscy100){hook}"
        out.append(f"Dialogue: 0,{ass_time(c['start'])},{ass_time(end)},Cap,,0,0,0,,{{{pop}}}{tags.strip()}")
    return "\n".join(out) + "\n"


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
    per = int(setting(profile, "Chunk words", "8"))
    font = next((f for f in FONTS if Path(f).is_file()), None) or sys.exit("no usable bold font found in FONTS")

    style = setting(profile, "Background style", "flat")
    bg2 = setting(profile, "Background 2", bg)
    motion = setting(profile, "Background motion", "0.1")
    bar = setting(profile, "Progress bar", "no").lower() == "yes"
    scene_name = setting(profile, "Scene", "none")
    caption_pct = int(setting(profile, "Caption position", "45"))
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

    tf = folder / "timing.json"
    if tf.is_file():
        timing = json.loads(tf.read_text())["chunks"]
    else:
        print("warn: no timing.json, estimating caption timing", file=sys.stderr)
        parts = textsplit.chunks((folder / "script.txt").read_text(), per)
        total_est = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                          str(folder / "voice.mp3")], check=True, capture_output=True, text=True).stdout)
        timing = textsplit.estimated_timing(parts, total_est)
    if not timing:
        sys.exit("script.txt is empty")
    total = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                  str(folder / "voice.mp3")], check=True, capture_output=True, text=True).stdout)
    tail = 0.6
    starts = [c["start"] for c in timing]
    caption_colors = {n: sp["caption"] for n, sp in specs.items() if sp.get("caption")}
    bad = sorted({c["who"] for c in timing if c.get("who") and char_name == "cast" and c["who"] not in names})
    if bad:
        sys.exit(f"speakers {bad} are not in the cast {names}")
    family = FONT_FAMILY.get(Path(font).stem, "DejaVu Sans")

    engine = setting(profile, "Visuals engine", "pillow").lower()
    if engine == "remotion" and char_name == "cast":
        import remotion_engine
        fps = 30
        frames = math.ceil((total + tail) * fps)
        with tempfile.TemporaryDirectory() as tmp:
            audio = folder / "voice.mp3"
            sfx_events = [(c["start"] + c.get("sfx_at", 0.0), c["sfx"]) for c in timing if c.get("sfx")]
            if sfx_events:
                import sfx
                audio = sfx.mix(audio, sfx_events, Path(tmp) / "mix.wav")
            theme = {"bg": bg, "bg2": setting(profile, "Background 2", bg), "fg": fg, "accent": accent,
                     "fontSize": fsize, "captionPct": caption_pct, "bar": bar, "motion": float(setting(profile, "Background motion", "0.1"))}
            why = remotion_engine.render(folder, audio, timing, specs, names, envelope(folder / "voice.mp3", fps, frames),
                                         size, fps, frames, theme, scene_name, tmp)
        if not why:
            meta.update({"video_seconds": round(total + tail, 2), "video_size": size, "chunks": len(timing), "cast": names, "engine": "remotion"})
            (folder / "meta.json").write_text(json.dumps(meta, indent=2) + "\n")
            print(f"Saved {folder / 'video.mp4'} ({len(timing)} chunks, {total + tail:.1f}s, {size}, remotion)")
            return
        print(f"warn: Remotion engine unavailable ({why}); using the Pillow renderer", file=sys.stderr)

    with tempfile.TemporaryDirectory() as tmp:
        ass = Path(tmp) / "captions.ass"
        ass.write_text(build_ass(timing, total, size, family, fsize, fg, accent, int(size.split("x")[1]) * caption_pct // 100, caption_colors))
        filters = [f"subtitles=filename='{esc_path(ass)}':fontsdir='{esc_path(Path(font).parent)}'"]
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
            W, H = (int(v) for v in size.split("x"))
            n = math.ceil((total + tail) * fps)
            scene = importlib.import_module(f"scenes.{scene_name}") if scene_name != "none" else None

            def beat_at(x):
                idx = max([k for k, st in enumerate(starts) if st <= x] or [0])
                nxt = starts[idx + 1] if idx + 1 < len(starts) else total
                return {"idx": idx, "since": max(0.0, x - starts[idx]), "dur": max(0.3, nxt - starts[idx]),
                        "speaker": timing[idx].get("who")}

            fx_events = sorted((c["start"] + c.get("fx_at", 0.0), k, v) for c in timing for k, v in (c.get("fx") or {}).items())
            emotes = [(c["start"], c.get("who"), c["emote"]) for c in timing if c.get("emote")]
            sfx_events = [(c["start"] + c.get("sfx_at", 0.0), c["sfx"]) for c in timing if c.get("sfx")]

            def state_at(x):
                st = {}
                for key in {k for _, k, _ in fx_events}:
                    evs = [(s_, v) for s_, k, v in fx_events if k == key]
                    value = old = evs[0][1] if evs[0][0] < 0.05 else 1.0
                    for s_, v in evs:
                        if x < s_:
                            break
                        value, old = old + (v - old) * min(1.0, (x - s_) / 0.5), v
                        if key == "bowl" and x - s_ < 0.5:
                            st["bowl_shake"] = 1.0
                    st[key] = value
                return st

            def frame(i):
                x = i / fps
                strip = char.render_strip(specs, names, x, level[i], char_size, beat_at(x))
                if not scene:
                    return strip
                stage = Image.new("RGBA", (W, scene.STAGE_H), (0, 0, 0, 0))
                scene.draw_props(stage, x, state_at(x))
                x0, y0 = (W - strip.size[0]) // 2, scene.STAGE_H - char_size - 10
                stage.alpha_composite(strip, (x0, y0))
                for st_, who, glyph in emotes:
                    if who in names and 0 <= x - st_ <= 1.1:
                        scene.draw_emote(stage, x0 + names.index(who) * char_size + char_size // 2, y0 - 10, glyph, x - st_, font)
                return stage

            level = envelope(folder / "voice.mp3", fps, n)
            audio = folder / "voice.mp3"
            if sfx_events:
                import sfx
                audio = sfx.mix(folder / "voice.mp3", sfx_events, Path(tmp) / "mix.wav")
            first = frame(0)
            if scene:
                bg_png = Path(tmp) / "bg.png"
                scene.backdrop(W, H).save(bg_png)
                src = ["-loop", "1", "-framerate", str(fps), "-t", dur, "-i", str(bg_png)]
                graph = f"[0:v][2:v]overlay=x=0:y=H-h:shortest=1[b];[b]{','.join(filters)}[v]"
            else:
                src = ["-f", "lavfi", "-i", source]
                graph = f"[0:v][2:v]overlay=x=(W-w)/2:y=H-h-40:shortest=1[b];[b]{','.join(filters)}[v]"
            err = Path(tmp) / "ffmpeg.log"
            cmd = ["ffmpeg", "-y", *src, "-i", str(audio),
                   "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{first.size[0]}x{first.size[1]}", "-r", str(fps), "-i", "-",
                   "-filter_complex", graph, "-map", "[v]", "-map", "1:a"] + tail_args
            with open(err, "w") as ef:
                proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=ef)
                try:
                    for i in range(n):
                        proc.stdin.write((first if i == 0 else frame(i)).tobytes())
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

    meta.update({"video_seconds": round(total + tail, 2), "video_size": size, "chunks": len(timing), "cast": names if char_name == "cast" else []})
    (folder / "meta.json").write_text(json.dumps(meta, indent=2) + "\n")
    print(f"Saved {out} ({len(timing)} chunks, {total + tail:.1f}s, {size})")


if __name__ == "__main__":
    main()
