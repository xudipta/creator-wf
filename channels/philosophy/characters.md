# Philosophy cast

Original characters, drawn by code from `cast.json`. Pick two or three per video with a `cast` list in the script JSON, for example `"cast": ["sir-poddar", "zed"]`. The first one narrates (its mouth follows the voice and it gestures with its arms); the others react to each new line with a varied action: nod, head tilt, hand to chin, shrug, lean in, surprise or laugh.

| Name | Role | Look | Use when |
|---|---|---|---|
| sir-poddar | Narrator, the deadpan professor | Bald with side tufts, round glasses, big moustache, teal jacket, bow tie | Default narrator. Classic paradoxes and thought experiments |
| zed | The skeptic | Spiky hair, yellow hoodie, one eyebrow always raised, smirk | Contrarian takes, "actually..." angles |
| nova | The dreamer | Purple bob, big starry eyes, freckles, pink scarf | Meaning, time, identity, big feelings |
| bean | The naive one | Small green round head, dot eyes, worried brows | Simple, almost childish questions |

To add a character, add an entry to `cast.json` (fields: skin, head, hair, hair_color, eyes, brows, brow_color, mouth, body_color, collar, body, accessories, accent, rim). Supported values:
- head: oval, round. hair: none, tufts, spiky, bob. eyes: round, big, dot. brows: flat, skeptic, soft, worried. mouth: line, smirk.
- accessories: glasses, mustache, bowtie, scarf, hood, freckles.
