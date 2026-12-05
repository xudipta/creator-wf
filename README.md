# Short-Form Content Studio

An idea-to-video pipeline for YouTube Shorts and Instagram Reels. You file an idea as a GitHub issue, the pipeline researches what is trending in that channel's domain, writes the script, generates narration and visuals, and saves a ready-to-review package. You review it quickly and upload it.

## Channels

| Channel | Platforms | Content |
|---|---|---|
| cat-comedy | Instagram, YouTube Shorts | Animated comedy stories with a recurring cat family |
| cat-infographics | Instagram, YouTube Shorts | Short informative cat facts in infographic style |
| philosophy (Sir Poddar Thoughts) | YouTube Shorts, Instagram Reels, X | Absurd ideas and philosophical points of view, with a consistent generated voice |

All content is in English, aimed at adults and general cat lovers who enjoy humour.

## How it works

1. Open an issue with a channel label (for example `philosophy`) describing the idea.
2. The pipeline researches trends within that channel's domain only.
3. It writes the script, caption and hashtags in the channel's voice.
4. It generates narration with a free text-to-speech voice.
5. It builds the video with code and FFmpeg.
6. Results are saved in `output/` and the issue gets a comment when they are ready.
7. You review, approve by adding a label, and upload by hand.

Once a week, a batch run generates seven days of scripts per channel so the daily review stays short.

## Repo layout

- `channels/` has one folder per channel, each with a `profile.md` (tone, voice, visual style, research topics). The cat channel also has `characters.md`.
- `pipeline/` holds the generic steps: research, script, voice, visuals, package.
- `output/` holds each day's results, one folder per video.

To add a new domain, add a new folder under `channels/` with a profile. Nothing else changes.

## Principles

- Free tools only for now, with every step swappable so paid tools can be added later.
- Human review before anything is posted.
- Large video files live in cloud storage and are linked from the repo.

## Roadmap

1. Philosophy channel pipeline
2. Cat infographics
3. Animated cat family
4. Optional: automatic uploading through the YouTube and Instagram APIs
5. Optional: paid tools for higher-quality voice and video

## Making a video

1. Open an issue with the **Video idea** template, channel `philosophy`.
2. Start a Claude Code session on this repo and say: `Make the video for issue #N`.
3. Claude follows "Running the pipeline" in `CLAUDE.md`: script, Kokoro voice, video, package check, PR, comment.
4. Review `REVIEW.md` and the video, add the `approved` label, upload by hand.

One command does everything after the script is written: `python3 pipeline/run.py <channel> <slug> result.json --issue N`.

## Working with Claude Code

`CLAUDE.md` holds the project brief. Claude Code reads it automatically at the start of every session, so a new session already knows the decisions made here.
