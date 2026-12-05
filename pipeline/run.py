#!/usr/bin/env python3
"""Run the whole pipeline for one video from a generated script.

    python3 pipeline/run.py <channel> <slug> <result.json> [--issue N] [--date YYYY-MM-DD]
                            [--video-url URL] [--voice-engine NAME] [--research]

result.json is the script step's input: {"script", "caption", "hashtags", "idea"}.
Steps: [research] -> script -> voice -> visuals -> package. Stops at the first failure.
Writing result.json is the one step that needs a model, so a Claude session does it first.
"""
import argparse, datetime, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent


def step(name, cmd, ok=(0,)):
    print(f"\n== {name}")
    code = subprocess.run([sys.executable, *map(str, cmd)]).returncode
    if code not in ok:
        sys.exit(f"{name} failed (exit {code}); fix it and re-run")
    return code


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("channel")
    ap.add_argument("slug")
    ap.add_argument("result")
    ap.add_argument("--issue", type=int)
    ap.add_argument("--date", default=datetime.date.today().isoformat())
    ap.add_argument("--video-url")
    ap.add_argument("--voice-engine")
    ap.add_argument("--research", action="store_true", help="also refresh research candidates first")
    a = ap.parse_args()

    folder = ROOT / "output" / a.date / f"{a.channel}-{a.slug}"
    if a.research:
        step("research", [HERE / "research" / "research.py", a.channel, "--date", a.date])
    step("script", [HERE / "script" / "save_script.py", a.channel, a.slug, a.result, "--date", a.date])
    voice = [HERE / "voice" / "voice.py", folder] + (["--engine", a.voice_engine] if a.voice_engine else [])
    step("voice", voice)
    step("visuals", [HERE / "visuals" / "visuals.py", folder])
    pkg = [HERE / "package" / "package.py", folder]
    if a.issue:
        pkg += ["--issue", a.issue]
    if a.video_url:
        pkg += ["--video-url", a.video_url]
    code = step("package", pkg, ok=(0, 1))
    print(f"\nFolder: {folder.relative_to(ROOT)}")
    print(f"Review: {(folder / 'REVIEW.md').relative_to(ROOT)}")
    sys.exit(code)


if __name__ == "__main__":
    main()
