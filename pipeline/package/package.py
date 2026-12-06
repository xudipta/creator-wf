#!/usr/bin/env python3
"""Check a finished output folder and write the review package.

    python3 pipeline/package/package.py output/<date>/<channel>-<slug> [--issue N] [--video-url URL]

Writes REVIEW.md (what the owner reads in a couple of minutes) and, with --issue,
issue-comment.md. Exits 1 if the video is not publishable. No network access:
posting the comment and uploading the video are separate steps.
"""
import argparse, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REQUIRED = ["script.txt", "caption.txt", "hashtags.txt", "meta.json", "voice.mp3", "video.mp4"]


def setting(profile, name, default=None):
    m = re.search(rf"^- {re.escape(name)}:\s*(.+)$", profile, re.M)
    return m.group(1).strip() if m else default


def read_text(folder, name):
    f = folder / name
    return f.read_text().strip() if f.is_file() else ""


def post_youtube(caption, tags):
    title = caption if len(caption) <= 100 else caption[:97] + "..."
    return f"TITLE:\n{title}\n\nDESCRIPTION:\n{caption}\n\n{tags}", None


def post_instagram(caption, tags):
    return f"{caption}\n\n{tags}", None


def post_x(caption, tags):
    text = f"{caption}\n\n{tags}"
    if len(text) > 280:  # drop hashtags from the end until it fits
        keep = tags.split()
        while keep and len(f"{caption}\n\n{' '.join(keep)}") > 280:
            keep.pop()
        text = f"{caption}\n\n{' '.join(keep)}".strip()
    return text, (None if len(text) <= 280 else "caption alone is over 280 characters")


POSTERS = {"youtube": post_youtube, "instagram": post_instagram, "x": post_x}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("folder")
    ap.add_argument("--issue", type=int)
    ap.add_argument("--video-url", help="cloud storage link to video.mp4")
    a = ap.parse_args()

    folder = Path(a.folder)
    missing = [f for f in REQUIRED if not (folder / f).is_file()]
    if not (folder / "meta.json").is_file():
        sys.exit(f"missing meta.json in {folder}")
    meta = json.loads((folder / "meta.json").read_text())
    if a.video_url:
        meta["video_url"] = a.video_url
    if a.issue:
        meta["issue"] = a.issue
    profile = (ROOT / "channels" / meta["channel"] / "profile.md").read_text()

    problems, notes = [f"missing {f}" for f in missing], []
    main_engine = setting(profile, "Engine")
    if meta.get("voice_engine") and main_engine and meta["voice_engine"] != main_engine:
        problems.append(f"voice engine was {meta['voice_engine']}, profile requires {main_engine}")
    rng = re.search(r"(\d+) to (\d+) seconds", profile)
    secs = meta.get("voice_seconds")
    if rng and secs is not None and not int(rng.group(1)) <= secs <= int(rng.group(2)):
        problems.append(f"narration is {secs}s, expected {rng.group(1)} to {rng.group(2)}s")
    if secs is not None and meta.get("video_seconds") is not None and abs(meta["video_seconds"] - secs) > 1.5:
        problems.append("video and narration lengths differ by more than 1.5s")
    if not meta.get("video_url"):
        notes.append("Video not uploaded to cloud storage yet: no link recorded (use --video-url).")

    caption, tags = read_text(folder, "caption.txt"), read_text(folder, "hashtags.txt")
    posts = {}
    for plat in [x.strip() for x in setting(profile, "Platforms", "youtube").split(",") if x.strip()]:
        if plat not in POSTERS:
            problems.append(f"unknown platform {plat!r} in profile (known: {', '.join(POSTERS)})")
            continue
        text, issue = POSTERS[plat](caption, tags)
        posts[plat] = text
        if issue:
            problems.append(f"{plat}: {issue}")
        (folder / f"post-{plat}.txt").write_text(text + "\n")

    status = "blocked" if problems else "ready"
    meta["status"] = status
    (folder / "meta.json").write_text(json.dumps(meta, indent=2) + "\n")

    read = lambda f: (folder / f).read_text().strip() if (folder / f).is_file() else "(missing)"
    if (folder / "lines.json").is_file():  # dialogue: show who says what
        script_text = "\n".join(f"**{ln['who']}:** {ln['text']}" for ln in json.loads((folder / "lines.json").read_text()))
    else:
        script_text = read("script.txt")
    review = [f"# Review: {meta['channel']} / {meta['slug']}", "",
              f"Status: **{status}**", ""]
    if problems:
        review += ["## Problems (fix before upload)"] + [f"- {p}" for p in problems] + [""]
    if notes:
        review += ["## Notes"] + [f"- {n}" for n in notes] + [""]
    review += ["## Script", "", script_text, "", "## Caption", "", read("caption.txt"), "",
               "## Hashtags", "", read("hashtags.txt"), "", "## Details", "",
               f"- Date: {meta.get('date', '?')}",
               f"- Words: {meta.get('words', '?')}",
               f"- Voice: {meta.get('voice_engine', '?')} / {meta.get('voice', '?')}, {secs}s",
               f"- Video: {meta.get('video_size', '?')}, {meta.get('video_seconds', '?')}s",
               f"- Video link: {meta.get('video_url', 'not set')}",
               f"- Source idea: {('#' + str(meta['issue'])) if meta.get('issue') else (meta.get('idea') or 'n/a')}", "",
               "## Posts (copy and paste)", ""]
    for plat, text in posts.items():
        review += [f"### {plat}", "", "```", text, "```", ""]
    review += ["## To publish", "",
               "1. Watch the video. 2. Add the `approved` label to the issue. 3. Upload the same video file to each platform above with its text, then add `uploaded`.", ""]
    (folder / "REVIEW.md").write_text("\n".join(review))

    if a.issue:
        c = [f"Package for `{meta['channel']}/{meta['slug']}` is **{status}**.", ""]
        if problems:
            c += ["Blocked by:"] + [f"- {p}" for p in problems]
        else:
            c += [f"- Review file: `{folder.as_posix()}/REVIEW.md`", f"- Video: {meta.get('video_url', 'not uploaded yet')}",
                  "", "Add the `approved` label when happy, then upload."]
        (folder / "issue-comment.md").write_text("\n".join(c) + "\n")

    print(f"{folder}: {status}" + "".join(f"\n  - {p}" for p in problems))
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
