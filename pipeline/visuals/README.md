# Visuals step

Builds a vertical (1080x1920) video from `script.txt` and `voice.mp3` with FFmpeg only. No extra dependencies.

    python3 pipeline/visuals/visuals.py output/<date>/<channel>-<slug>

The script is split at punctuation into short text chunks. Each chunk is timed by its share of the words across the narration, fades in, and sits centered on the background. The first chunk (the hook) uses the accent colour.

Style (size, colours, font size, line width, words per chunk) comes from "Visual settings" in the channel profile.

`video.mp4` is gitignored: upload it to cloud storage and link it from the output folder. `meta.json` records `video_seconds`, `video_size` and `chunks`.

To swap in richer visuals later (animation, stock footage, a paid video model), replace this step. It only needs to produce `video.mp4` from the folder's script and audio.

## Character

If the profile sets `Character: thinker`, a code-drawn character is overlaid in the lower part of the frame. It bobs, blinks, looks around and moves its mouth in time with the narration loudness, with floating thought bubbles. Needs Pillow (`pip install pillow`).

Characters are modules in `characters/` exposing `draw(t, level, size, colors)`. Add one (for example the cat family) and select it with `Character: <module name>`. Set `Character: none` for text only. Related settings: `Character size`, `Character body`, `Character glow`.
