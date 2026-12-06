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
- Length: 20 to 40 seconds, 50 to 100 spoken words. Dialogue between 2 to 3 cats; each line is short.
- Structure: hook line in the first 2 seconds, setup, escalation (rule of three), a punchline, ideally a short tag after it.
- Lines are written per speaker: `{"who": "biscuit", "text": "..."}`. Keep lines under about 15 words.
- No filler openers. No call to action except an optional question for the viewer.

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
- Character: cast
- Cast: biscuit, pepper
- Character size: 540

## Posting
Machine-read by `pipeline/package/package.py`. The owner posts each video by hand on every platform listed.

- Platforms: instagram, youtube
