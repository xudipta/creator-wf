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

3. **philosophy** (YouTube Shorts, Instagram Reels and X, same video on all three)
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
3. **cat-comedy** last: character animation is the hardest part. Design the cat family once as vector art, then animate it with code. (The owner asked to start it early, after philosophy: the Whiskerton family, with a voice per cat and dialogue scripts. See `channels/cat-comedy/`.)

## Repo rules (apply to every change, including docs)

Every change follows this flow, no exceptions. Do not commit straight to `main`.

1. **Issue first.** Create a GitHub issue describing the change before touching any files. Use the matching channel label (`cat-comedy`, `cat-infographics`, `philosophy`) when the work belongs to a channel, otherwise `chore` or a GitHub default label.
2. **Branch.** Create a branch from the latest `main` named `<type>/<channel-or-area>/<issue-number>-<short-slug>`.
   - `type` is one of `feat`, `fix`, `docs`, `chore`, `refactor`.
   - The middle part is the channel (`philosophy`, `cat-comedy`, `cat-infographics`) or an area (`pipeline`, `ci`, `repo`). Skip it only when nothing fits.
   - Lowercase, hyphens only, slug under about five words, and it must describe the change.
   - Examples: `feat/philosophy/12-voice-step`, `fix/pipeline/15-tts-timeout`, `docs/repo/1-repo-rules`, `chore/ci/8-add-lint`.
   - Never use vague names such as `test`, `update`, `changes` or `branch1`.
   - If the environment assigns a branch name (for example a `claude/...` branch in a cloud session), use it, and make the PR title carry the descriptive part.
3. **Pull request.** Open a PR into `main` with the repo PR template. The description must contain `Closes #<issue>`. The PR title starts with the type, for example `feat: add philosophy voice step`.
4. **CI must pass.** Wait for all checks to be green. If CI fails, fix it with a new commit on the same branch. Never skip, disable or weaken a check to get green.
5. **Squash-merge** the PR once CI passes. The squash commit title is the PR title.
6. **Delete the branch** after merging (remote and local). GitHub auto-delete is enabled, so confirm it is gone and run `git branch -d` locally. Then sync local `main`.

Other rules:
- One issue and one PR per logical change. Keep PRs small.
- Weekly batch output and daily video packages also go through a PR, labelled with their channel.
- Never commit secrets or large video files.
- Do not ask again about these rules. If a rule blocks the work, say so and ask one short question.

## Running the pipeline (when asked "make the video for issue #N")

Follow the repo rules above. The idea issue already exists, so skip creating a new one.

1. Read the issue. Its channel label picks `channels/<channel>/`. Read that `profile.md`.
2. Setup check: run `bash pipeline/voice/get_kokoro.sh` if `models/kokoro/` is empty. Without Kokoro the voice falls back to robotic espeak and packaging blocks. Then `apt-get install -y espeak-ng` and `pip install pillow` if missing.
3. Optional research: `python3 pipeline/research/research.py <channel>`. If the network blocks it, say so and continue from the issue's idea.
4. Write `result.json` yourself using `pipeline/script/prompt.md` and the profile: `{"script","caption","hashtags","idea"}`. Keep it inside the profile's limits.
5. Branch `feat/<channel>/<issue>-<slug>`, then run:
   `python3 pipeline/run.py <channel> <slug> result.json --issue <N>`
6. If packaging reports `blocked`, fix the cause (usually missing Kokoro) and re-run. Do not publish a blocked video.
7. Send `video.mp4` to the owner (it is gitignored). Commit the text outputs under `output/`, open the PR with `Closes #<N>`, merge when CI is green, and post `issue-comment.md` on the issue.
8. The owner uploads the video to cloud storage, adds `approved`, and posts it by hand.

## Working agreements

- Start by proposing the smallest working version of the next step, then build it.
- Prefer plain, readable scripts (Python or Node) and keep dependencies free.
- Do not add paid services without asking.
- When a decision is missing, ask one short question rather than guessing.
