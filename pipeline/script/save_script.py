#!/usr/bin/env python3
"""Validate a generated script against the channel profile and save it under output/."""
import argparse, datetime, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SFX_NAMES = {"pop", "crunch", "ding", "boing", "sad", "whoosh", "thud"}  # keep in step with pipeline/visuals/sfx.py


def limit(profile, pattern, default):
    m = re.search(pattern, profile)
    return tuple(int(x) for x in m.groups()) if m else default


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("channel")
    ap.add_argument("slug")
    ap.add_argument("result")
    ap.add_argument("--date", default=datetime.date.today().isoformat())
    a = ap.parse_args()

    if not re.fullmatch(r"[a-z0-9-]+", a.slug):
        sys.exit("slug must be lowercase letters, digits and hyphens")
    profile_path = ROOT / "channels" / a.channel / "profile.md"
    if not profile_path.is_file():
        sys.exit(f"no profile for channel {a.channel!r}")
    profile = profile_path.read_text()
    data = json.loads(Path(a.result).read_text())

    lo, hi = limit(profile, r"(\d+) to (\d+) spoken words", (0, 10**6))
    (cap_max,) = limit(profile, r"max (\d+) characters", (10**6,))
    h_lo, h_hi = limit(profile, r"(\d+) to (\d+) total", (0, 10**6))
    errors = []
    lines = data.get("lines")
    if lines is not None:
        cast_file = ROOT / "channels" / a.channel / "cast.json"
        known = set(json.loads(cast_file.read_text())) if cast_file.is_file() else set()
        if not isinstance(lines, list) or not lines:
            errors.append("lines must be a non-empty list of {who, text}")
            lines = []
        for i, ln in enumerate(lines, 1):
            if not isinstance(ln, dict) or not str(ln.get("text", "")).strip() or not ln.get("who"):
                errors.append(f"line {i} needs who and text")
            elif known and ln["who"] not in known:
                errors.append(f"line {i}: unknown character {ln['who']!r} (known: {sorted(known)})")
            if isinstance(ln, dict):
                if "pause" in ln and not (isinstance(ln["pause"], (int, float)) and 0 <= ln["pause"] <= 2):
                    errors.append(f"line {i}: pause must be a number of seconds from 0 to 2")
                if "sfx" in ln and ln["sfx"] not in SFX_NAMES:
                    errors.append(f"line {i}: unknown sfx {ln['sfx']!r} (known: {sorted(SFX_NAMES)})")
                if "emote" in ln and ln["emote"] not in ("!", "?", "...", "!?"):
                    errors.append(f"line {i}: emote must be one of ! ? ... !?")
                if "fx" in ln and not (isinstance(ln["fx"], dict) and all(isinstance(v, (int, float)) and 0 <= v <= 1 for v in ln["fx"].values())):
                    errors.append(f"line {i}: fx must be a mapping of name to a number from 0 to 1")
        data["script"] = " ".join(str(ln.get("text", "")).strip() for ln in lines if isinstance(ln, dict))
    words = len(data.get("script", "").split())
    if not lo <= words <= hi:
        errors.append(f"script has {words} words, expected {lo} to {hi}")
    if not data.get("caption") or len(data["caption"]) > cap_max:
        errors.append(f"caption missing or over {cap_max} characters")
    tags = data.get("hashtags", [])
    if not h_lo <= len(tags) <= h_hi or not all(t.startswith("#") for t in tags):
        errors.append(f"need {h_lo} to {h_hi} hashtags starting with #")
    required = set(re.findall(r"`(#\w+)`", profile))
    if required - set(tags):
        errors.append(f"missing required hashtags: {sorted(required - set(tags))}")
    if errors:
        sys.exit("Validation failed:\n- " + "\n- ".join(errors))

    out = ROOT / "output" / a.date / f"{a.channel}-{a.slug}"
    out.mkdir(parents=True, exist_ok=True)
    (out / "script.txt").write_text(data["script"].strip() + "\n")
    (out / "caption.txt").write_text(data["caption"].strip() + "\n")
    (out / "hashtags.txt").write_text(" ".join(tags) + "\n")
    if lines:
        (out / "lines.json").write_text(json.dumps(lines, indent=2) + "\n")
        speakers = list(dict.fromkeys(ln["who"] for ln in lines))
        data["cast"] = list(dict.fromkeys(list(data.get("cast") or []) + speakers)) if data.get("cast") else speakers
    meta = {"channel": a.channel, "slug": a.slug, "date": a.date, "words": words, "idea": data.get("idea", "")}
    if isinstance(data.get("cast"), list) and data["cast"]:
        meta["cast"] = [str(c) for c in data["cast"]]
    (out / "meta.json").write_text(json.dumps(meta, indent=2) + "\n")
    print(f"Saved {out.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
