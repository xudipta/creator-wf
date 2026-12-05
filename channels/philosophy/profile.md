# Channel profile: philosophy

Channel name: Sir Poddar Thoughts (same name on every platform).
Platforms: YouTube Shorts, Instagram Reels and X. Language: English.

## Audience
Adults who enjoy humour and big questions. No philosophy background needed.

## Tone
Deadpan absurdist. Calm, dry delivery of ridiculous ideas, treated with total seriousness. Never wink at the audience, never explain the joke.

## Format
- Length: 30 to 45 seconds, 70 to 110 spoken words.
- Line 1 is the hook: a claim or question that makes people stop scrolling.
- Structure: hook, escalation (2 to 3 steps of "logic"), a flat punchline or unsettling closing line.
- Short sentences. No filler openers such as "Hey guys". No call to action except an optional closing question.

## Voice
One consistent natural-sounding generated voice for every video (calm, low pace, neutral English). Do not change it between videos. Settings are in "Voice settings" below.

## Visuals
Simple: large kinetic text on a dark background, one accent colour, minimal motion. No stock footage, no faces, no real people.

## Research topics
Everyday absurdities, thought experiments, paradoxes, classic philosophical questions (free will, identity, time, meaning, ethics) reframed through mundane situations, and trending topics only where they connect to those themes.

## Off-topic (filter out)
Politics and elections, religion mockery, celebrity gossip, news events, medical or financial advice, anything about real individuals, anything needing real footage.

## Hashtags
3 to 5 total. Always include `#philosophy` and `#shorts`. Others from the video topic.

## Caption
One line, max 100 characters, in the same deadpan tone.

## Research sources
Machine-read by `pipeline/research/research.py`. One line each, comma separated.

- Subreddits: philosophy, Showerthoughts, askphilosophy, PhilosophyMemes
- Trends geo: US
- Keywords (on-topic, boosts score): paradox, free will, consciousness, identity, time, meaning, ethics, existence, reality, thought experiment, why do, what if
- Blocked keywords (drop the item): election, trump, biden, war, religion, god, celebrity, covid, vaccine, stock, crypto

## Voice settings
Machine-read by `pipeline/voice/voice.py`.

- Engine: kokoro
- Fallback engine: espeak
- Voice: am_michael
- Fallback voice: en-us+m3
- Speed: 95

## Visual settings
Machine-read by `pipeline/visuals/visuals.py`. Colours are hex without `#`.

- Size: 1080x1920
- Background: 0B0B10
- Background 2: 3A2380
- Background style: gradient
- Background motion: 0.12
- Progress bar: yes
- Character: cast
- Cast: sir-poddar, zed
- Character size: 540
- Text color: F5F5F5
- Accent color: FFC857
- Font size: 84
- Chunk words: 10

## Posting
Machine-read by `pipeline/package/package.py`. The owner posts each video by hand on every platform listed.

- Platforms: youtube, instagram, x
