# Visuals step

Builds a vertical (1080x1920) video from `script.txt` and `voice.mp3` with FFmpeg only. No extra dependencies.

    python3 pipeline/visuals/visuals.py output/<date>/<channel>-<slug>

The script is split at punctuation into short text chunks. Each chunk is timed by its share of the words across the narration, fades in, and sits centered on the background. The first chunk (the hook) uses the accent colour.

Style (size, colours, font size, line width, words per chunk) comes from "Visual settings" in the channel profile.

`video.mp4` is gitignored: upload it to cloud storage and link it from the output folder. `meta.json` records `video_seconds`, `video_size` and `chunks`.

To swap in richer visuals later (animation, stock footage, a paid video model), replace this step. It only needs to produce `video.mp4` from the folder's script and audio.
