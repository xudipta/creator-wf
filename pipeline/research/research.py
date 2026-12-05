#!/usr/bin/env python3
"""Find trending ideas inside a channel's domain, filtered by its profile.

Sources (free): Reddit top posts, Google Trends RSS. Settings come from the
"Research sources" section of channels/<channel>/profile.md.
Use --fixture DIR for offline runs (reddit-<sub>.json, trends.xml).
"""
import argparse, datetime, json, re, sys, urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
UA = "creator-wf-research/0.1"


def setting(profile, name):
    m = re.search(rf"^- {re.escape(name)}[^:]*:\s*(.+)$", profile, re.M)
    return [x.strip() for x in m.group(1).split(",") if x.strip()] if m else []


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=20) as r:
        return r.read().decode()


def reddit(sub, fixture):
    if fixture:
        f = Path(fixture) / f"reddit-{sub}.json"
        raw = f.read_text() if f.is_file() else None
    else:
        try:
            raw = get(f"https://www.reddit.com/r/{sub}/top.json?t=week&limit=25")
        except Exception as e:
            print(f"warn: reddit r/{sub} failed: {e}", file=sys.stderr)
            raw = None
    if not raw:
        return []
    return [{"title": c["data"]["title"], "source": f"reddit:r/{sub}",
             "url": "https://reddit.com" + c["data"].get("permalink", ""),
             "signal": c["data"].get("score", 0)}
            for c in json.loads(raw)["data"]["children"]]


def trends(geo, fixture):
    if fixture:
        f = Path(fixture) / "trends.xml"
        raw = f.read_text() if f.is_file() else None
    else:
        try:
            raw = get(f"https://trends.google.com/trending/rss?geo={geo}")
        except Exception as e:
            print(f"warn: google trends failed: {e}", file=sys.stderr)
            raw = None
    if not raw:
        return []
    return [{"title": i.findtext("title", ""), "source": "google-trends",
             "url": i.findtext("link", ""), "signal": 0}
            for i in ET.fromstring(raw).iter("item")]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("channel")
    ap.add_argument("--fixture")
    ap.add_argument("--date", default=datetime.date.today().isoformat())
    ap.add_argument("--top", type=int, default=15)
    a = ap.parse_args()

    pf = ROOT / "channels" / a.channel / "profile.md"
    if not pf.is_file():
        sys.exit(f"no profile for channel {a.channel!r}")
    profile = pf.read_text()
    subs = setting(profile, "Subreddits")
    geo = (setting(profile, "Trends geo") or ["US"])[0]
    good = [k.lower() for k in setting(profile, "Keywords")]
    bad = [k.lower() for k in setting(profile, "Blocked keywords")]

    items = [i for s in subs for i in reddit(s, a.fixture)]
    items += trends(geo, a.fixture)
    kept, dropped = [], 0
    for it in items:
        t = it["title"].lower()
        if any(re.search(rf"\b{re.escape(b)}\b", t) for b in bad):
            dropped += 1
            continue
        hits = sum(k in t for k in good)
        # Trends items only count when they match the domain; reddit items come from on-topic subs.
        if it["source"] == "google-trends" and not hits:
            dropped += 1
            continue
        it["score"] = hits * 1000 + it["signal"]
        kept.append(it)
    seen, uniq = set(), []
    for it in sorted(kept, key=lambda x: -x["score"]):
        if it["title"].lower() not in seen:
            seen.add(it["title"].lower())
            uniq.append(it)
    top = uniq[: a.top]

    out = ROOT / "output" / a.date / f"{a.channel}-research"
    out.mkdir(parents=True, exist_ok=True)
    (out / "candidates.json").write_text(json.dumps(top, indent=2) + "\n")
    lines = [f"# {a.channel} research, {a.date}", "", f"Kept {len(top)}, dropped {dropped} off-topic or blocked.", ""]
    lines += [f"{n}. {i['title']} ({i['source']}) {i['url']}" for n, i in enumerate(top, 1)]
    (out / "candidates.md").write_text("\n".join(lines) + "\n")
    print(f"Saved {out.relative_to(ROOT)} ({len(top)} candidates, {dropped} dropped)")


if __name__ == "__main__":
    main()
