# Cat comedy cast: the Whiskerton family

Four original cartoon cats, drawn by code from `cast.json`. Voices are Kokoro voices set per character. Pick 2 or 3 per episode; the cat who speaks a line gestures, the others react. These are not the owner's real cats.

| Name | Role | Look | Voice | Comic engine |
|---|---|---|---|---|
| biscuit | Dad | Orange tabby, amber eyes, blue sweater, one eyebrow always up | am_eric | Overconfident schemes that backfire; always hungry |
| pepper | Mum | Grey, green eyes, purple jumper, collar with a bell | af_nicole | Calm, competent, unimpressed. Delivers the dry punchline |
| noodle | The kitten | White calico with dark patch, blue eyes, pink hoodie | af_nova (fast) | Chaos, volume, breaks things, takes everything literally |
| waffles | Gramps | Fluffy cream, round glasses, brown cardigan | bm_fable (slow) | Falls asleep mid-sentence, then says something unsettlingly wise |

## Running gags
- Biscuit announces a plan with total confidence; Pepper asks one question that ends it.
- Noodle is always "not involved".
- Waffles wakes up only to say the last line.
- "The bowl is basically empty" (it is half full).

## Adding a cat
Add an entry to `cast.json`. Cat fields: `species` ("cat"), `ears` ("cat"), `muzzle`, `inner_ear`, `iris` (eye colour), `eyes: "slit"`, `mouth: "cat"`, `patch_color` (for `patch`), `voice`, `speed`. Accessories for cats: `whiskers`, `stripes` (tabby), `patch` (calico), `tail`, `collar`, plus `glasses`, `bowtie` and the others shared with other casts.
