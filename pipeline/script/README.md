# Script step

Turns an idea plus a channel profile into a script, caption and hashtags. Generic: all channel-specific rules come from `channels/<channel>/profile.md`.

On the free tier, writing is done by Claude in a session. Use `prompt.md` as the brief, then save the result:

    python3 pipeline/script/save_script.py <channel> <slug> result.json [--date YYYY-MM-DD]

`result.json` fields: `script` (spoken text), `caption`, `hashtags` (list), `idea` (optional source issue or text), `cast` (optional list of character names for the visuals step, first one narrates).

The tool validates against limits it reads from the profile (word range, caption length, hashtag count) and writes `output/<date>/<channel>-<slug>/` with `script.txt`, `caption.txt`, `hashtags.txt` and `meta.json`.

To swap in a paid model later, replace only the step that produces `result.json`.
