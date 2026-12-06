# Visuals step

Builds a vertical (1080x1920) video from `script.txt` and `voice.mp3` with FFmpeg only. No extra dependencies.

    python3 pipeline/visuals/visuals.py output/<date>/<channel>-<slug>

The script is split at punctuation into short text chunks. Each chunk is timed by its share of the words across the narration, fades in, and sits centered on the background. The first chunk (the hook) uses the accent colour.

Style (size, colours, font size, line width, words per chunk) comes from "Visual settings" in the channel profile.

`video.mp4` is gitignored: upload it to cloud storage and link it from the output folder. `meta.json` records `video_seconds`, `video_size` and `chunks`.

To swap in richer visuals later (animation, stock footage, a paid video model), replace this step. It only needs to produce `video.mp4` from the folder's script and audio.

## Characters

With `Character: cast` the profile's characters are drawn in the lower part of the frame. Characters are data: `channels/<channel>/cast.json` describes each one (see `channels/<channel>/characters.md` for the vocabulary) and `characters/cast.py` draws them. A new channel adds a `cast.json` and nothing else.

- `Cast:` in the profile is the default list. A video can override it with a `cast` list in its script JSON.
- The first character narrates: its mouth follows the narration loudness. The others react at each new line with a varied action (nod, tilt, hand to chin, shrug, lean in, surprise, laugh). The speaker gestures with its arms: it points, puts a hand to its chin, opens its hands, and beats the air in time with the narration.
- Everyone blinks, bobs and looks around on their own timing. Needs Pillow (`pip install pillow`).
- `Character: none` gives text only. `Character size` is the per-character size; it shrinks automatically so the cast fits the width.

## Scenes, props and sound effects

`Scene: kitchen` in the profile draws a backdrop (wall, window, clock, lamp, counter, floor) and a stage layer with props and the cast. Scenes are modules in `scenes/` (`STAGE_H`, `backdrop`, `draw_props`, `draw_emote`); add one for a new set. Without `Scene`, the plain gradient background is used.

Dialogue lines can drive the picture and sound:
- `fx`: `{"bowl": 0..1}` sets the food level (changes over half a second, with a shake). `fx_at` delays it by seconds.
- `emote`: `!`, `?`, `...` or `!?` pops up above the speaker.
- `sfx`: pop, crunch, ding, boing, sad, whoosh, thud, mixed under the voice (`sfx_at` delays it). They are synthesised in `sfx.py`, no downloads.
- `pause`: seconds of silence before the line (handled by the voice step).

## Remotion engine (optional)

Set `- Visuals engine: remotion` in a channel's Visual settings to render with Remotion (React) instead of Pillow.
It gives springs, squash and hop on every line, a camera push-in and punch on reactions, a lit kitchen set and
animated karaoke captions. Today it draws cats (`species: cat`) in the `kitchen` scene or on the gradient
background; other casts fall back to the Pillow renderer with a warning, as does a machine without Node.

- Needs Node 18+ and a Chromium. `npm install` runs automatically in `pipeline/visuals/remotion/` on first use
  (`node_modules/` is gitignored). A Chromium at `/opt/pw-browsers/chromium` or `REMOTION_BROWSER` is used if set.
- Render time is about 2 minutes for a 35 s video here (Pillow: under 1 minute).
- Remotion is free for individuals and small companies; check its licence before using it in a larger business.
