# Package step

Last step. Checks an output folder and writes what the owner reviews.

    python3 pipeline/package/package.py output/<date>/<channel>-<slug> --issue 12 --video-url <cloud link>

- Writes `REVIEW.md` (script, caption, hashtags, facts, problems) and, with `--issue`, `issue-comment.md`.
- Writes a ready-to-paste `post-<platform>.txt` per platform listed under `Platforms` in the profile (youtube, instagram, x) and repeats them in `REVIEW.md`. X text is trimmed to 280 characters by dropping trailing hashtags.
- Sets `status` to `ready` or `blocked` in `meta.json`. Exit code 1 means blocked.
- Blocked when: a file is missing, the voice engine was the fallback, narration is outside the profile's length range, or video and audio lengths differ.
- Upload `video.mp4` to cloud storage first and pass the link. Videos stay out of git.
- Posting the comment on the issue is done afterwards, for example `gh api repos/<owner>/<repo>/issues/<n>/comments -F body=@<folder>/issue-comment.md`.
