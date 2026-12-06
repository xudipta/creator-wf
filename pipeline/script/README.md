# Script step

Turns an idea plus a channel profile into a script, caption and hashtags. Generic: all channel-specific rules come from `channels/<channel>/profile.md`.

On the free tier, writing is done by Claude in a session. Use `prompt.md` as the brief, then save the result:

    python3 pipeline/script/save_script.py <channel> <slug> result.json [--date YYYY-MM-DD]

`result.json` fields: `script` (spoken text), `caption`, `hashtags` (list), `idea` (optional source issue or text), `cast` (optional list of character names for the visuals step, first one narrates).

The tool validates against limits it reads from the profile (word range, caption length, hashtag count) and writes `output/<date>/<channel>-<slug>/` with `script.txt`, `caption.txt`, `hashtags.txt` and `meta.json`.

To swap in a paid model later, replace only the step that produces `result.json`.

## Dialogue

Instead of `script`, a result can carry `lines`: `[{"who": "biscuit", "text": "..."}]`. `who` must be a character in the channel's `cast.json`. The step writes `lines.json`, sets `script.txt` to the joined text (so the word-count check still applies) and fills `cast` from the speakers. The voice step then uses each character's own voice and speed from `cast.json` (kokoro engine), and the visuals step lets the speaking character gesture while the others react. Captions take the speaker's `caption` colour.

Each line may also carry `pause`, `fx`, `fx_at`, `emote`, `sfx`, `sfx_at` (see `pipeline/visuals/README.md`). They are validated here.
