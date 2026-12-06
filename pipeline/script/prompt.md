Write a short-form video script for the channel below.

Channel profile:
{{profile}}

Idea:
{{idea}}

If the channel has a `comedy.md` next to its profile, read it and pass its checklist before returning the script.
Follow the profile exactly (tone, length, structure, off-topic filters).
Cast: pick 2 or 3 characters from channels/<channel>/cast.json that fit the idea (first one narrates), if the channel has a cast.
If the channel has a cast with voices (dialogue), return "lines": [{"who": "<character>", "text": "..."}] instead of "script". Keep each line short.
Return JSON only: {"script": "...", "caption": "...", "hashtags": ["#..."], "cast": ["name", "name"]}
