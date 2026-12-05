# CLAUDE.md

This file is the project brief. Read it at the start of every session. It records decisions already made with the owner (Sudipta), so do not re-ask them.

## Goal

Build an automated-but-reviewed content pipeline that turns ideas (GitHub issues) into short-form videos (YouTube Shorts and Instagram Reels). The owner reviews and uploads manually for now. Automatic posting is a later phase.

## Channels

Each channel is a self-contained profile. The pipeline code is generic and must not hard-code anything about cats or philosophy.

1. **cat-comedy** (Instagram Reels, YouTube Shorts)
   - Animated comedy stories with a recurring family of cat characters.
   - Audience: general cat lovers and adults who like humour.
   - Language: English only.
   - Do NOT use the owner's real cats or real footage.

2. **cat-infographics** (same accounts as cat-comedy, or separate, undecided)
   - Informative infographic-style short videos about cats.
   - Audience and language as above.

3. **philosophy** (YouTube Shorts, separate channel)
   - The owner's viewpoints, absurd philosophical ideas, and philosophical POVs in short form.
   - Delivered as a consistent, natural-sounding generated voice over simple visuals or text.
   - Tone should be consistent across videos (set in the channel profile).

## Constraints

- **Free tier only for now.** Use free tools: free text-to-speech, code-based animation, FFmpeg, free trend sources (Google Trends, YouTube search, Reddit).
- **Keep every step swappable** (research, script, voice, visuals, packaging) so paid tools can be dropped in later without a rewrite. Keep an eye out for paid options when quality matters (voice, video generation).
- **Scalable design:** adding a new domain should mean adding one new folder under `channels/` and nothing else.
- **Cadence:** one video per day per channel to start.
- **Human review:** the owner spends a couple of minutes a day reviewing, approves by adding a label, and uploads by hand.
- **Stay on topic:** trend research must stay inside the channel's domain. Filter out anything off-topic using the channel profile.
- Calling an AI model from GitHub Actions usually needs a paid API key, so on the free tier generation runs from Claude Code sessions (including the mobile app), and results are committed to the repo.

## Repo structure

```
channels/
  cat-comedy/
    profile.md        # tone, voice, visual style, research topics
    characters.md     # the cat family: names, personalities, looks
  cat-infographics/
    profile.md
  philosophy/
    profile.md
pipeline/
  research/           # find trends within a channel's domain
  script/             # write script, caption, hashtags in channel voice
  voice/              # text-to-speech narration
  visuals/            # code-based animation / slides, FFmpeg assembly
  package/            # final files plus metadata
output/
  YYYY-MM-DD/
    <channel>-<slug>/ # script, caption, hashtags, audio, video link
```

Large video files do not belong in git. Store them in cloud storage (for example Google Drive) and link them from the output folder.

## Workflow

1. The owner opens a GitHub issue with a channel label (for example `philosophy`) and an idea.
2. Research: find what is trending inside that channel's domain, filtered by the channel profile.
3. Script: write script, caption and hashtags in the channel's voice.
4. Voice: generate narration with free text-to-speech.
5. Visuals: build the video with code and FFmpeg.
6. Save everything under `output/` and comment on the issue that it is ready.
7. Weekly: generate seven days of scripts per channel in one batch, so daily review stays short.
8. The owner approves with a label and uploads manually.

## Build order

1. **philosophy** first: narration over text and simple visuals is the easiest to automate.
2. **cat-infographics** second.
3. **cat-comedy** last: character animation is the hardest part. Design the cat family once as vector art, then animate it with code.

## Working agreements

- Start by proposing the smallest working version of the next step, then build it.
- Prefer plain, readable scripts (Python or Node) and keep dependencies free.
- Do not add paid services without asking.
- When a decision is missing, ask one short question rather than guessing.
