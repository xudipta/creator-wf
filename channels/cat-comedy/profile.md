# Channel profile: cat-comedy

Platforms: Instagram Reels and YouTube Shorts. Language: English only.

## Audience
General cat lovers and adults who like humour. Gentle, relatable family-sitcom comedy.

## Rules
- Original cartoon cats only. Do NOT use the owner's real cats, real footage or real people.
- No politics, religion, celebrities, brands or real individuals. Nothing cruel to animals.
- Comedy comes from cat behaviour seen through a family sitcom: 3am zoomies, knocking things off tables, boxes, the red dot, the vet, the empty food bowl that is "basically empty", ignoring a very expensive bed.

## Tone
Warm, quick, silly. The family loves each other and still fails at everything. Jokes land on character: Biscuit schemes and fails, Pepper is unimpressed, Noodle causes chaos, Waffles falls asleep then says something strangely wise.

## Format
- Length: 20 to 40 seconds, 40 to 80 spoken words. Dialogue between 2 to 3 cats; each line is short.
- Structure: hook line in the first 2 seconds, setup, escalation (rule of three), a punchline, ideally a short tag after it.
- Lines are written per speaker: `{"who": "biscuit", "text": "..."}`. Keep lines under about 15 words.
- No filler openers. No call to action except an optional question for the viewer.

## Comedy rules
Full rulebook and pass/fail checklist: `channels/cat-comedy/comedy.md`. Read it first and run the checklist before showing a script.

- Show the joke, do not explain it. If the picture can do the gag (bowl empties, emote pops up, sound effect), use `fx`, `emote` or `sfx` on the line instead of describing it in words.
- One premise, one escalation, one punchline. Cut anything that does not make the punchline land.
- Open on the problem in the first line. No setup chatter.
- Rule of three: two similar beats, the third breaks the pattern.
- Specific beats generic: "three in the morning" beats "at night".
- Use `pause` (0.4 to 0.8 seconds) right before the punchline and after a big reaction. Silence is the comic timing.
- End on a short flat reaction line (Pepper), or a callback to the first line. Do not add a moral.
- Line options: `pause` (silence before the line, seconds), `fx` ({"bowl": 0 to 1} food level in the kitchen scene), `emote` ("!", "?", "..." or "!?" above the speaker), `sfx` (pop, crunch, ding, boing, sad, whoosh, thud).

## Voice
Each cat has its own consistent Kokoro voice, set in `cast.json` and never changed between episodes.

## Visuals
Warm cosy backdrop, the cast drawn as cartoon cats in the lower half of the frame, big word-by-word captions in the middle. The cat who is speaking gestures; the others react.

## Research topics
Everyday cat behaviour and cat-owner situations, trending cat memes and sounds (themes only, never copy the audio or clips), seasonal moments (holidays, new year, summer heat, moving house).

## Off-topic (filter out)
Politics and elections, religion, celebrity gossip, news events, medical or pet-health advice, products and brands, anything with real animals or people.

## Hashtags
3 to 5 total. Always include `#cats` and `#shorts`. Others from the episode, for example #catcomedy or #catsofinstagram.

## Caption
One line, max 100 characters, a joke or hook in the same warm tone.

## Research sources
Machine-read by `pipeline/research/research.py`. One line each, comma separated.

- Subreddits: cats, catmemes, CatAdvice, Catswithjobs, Catloaf
- Trends geo: US
- Keywords (on-topic, boosts score): cat, kitten, meow, zoomies, litter, catnip, purr, tabby, scratch, nap, box, treat, vet
- Blocked keywords (drop the item): election, trump, biden, war, religion, god, celebrity, covid, vaccine, stock, crypto, surgery, illness, died

## Voice settings
Machine-read by `pipeline/voice/voice.py`. Each cat's own voice and speed are in `cast.json`; these are the defaults.

- Engine: kokoro
- Fallback engine: espeak
- Voice: am_michael
- Fallback voice: en-us+m3
- Speed: 100

## Visual settings
Machine-read by `pipeline/visuals/visuals.py`. Colours are hex without `#`.

- Size: 1080x1920
- Background: 1E1410
- Background 2: 8A4A22
- Background style: gradient
- Background motion: 0.12
- Progress bar: yes
- Text color: FFF4E6
- Accent color: FFB347
- Font size: 84
- Chunk words: 8
- Visuals engine: remotion
- Scene: kitchen
- Character: cast
- Cast: biscuit, pepper
- Character size: 540

## Posting
Machine-read by `pipeline/package/package.py`. The owner posts each video by hand on every platform listed.

- Platforms: instagram, youtube
