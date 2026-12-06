# Voice step

Turns `script.txt` into `voice.mp3` and records the engine and duration in `meta.json`.

    python3 pipeline/voice/voice.py output/<date>/<channel>-<slug> [--engine edge|piper|espeak]

Engine, voice and speed come from the channel's "Voice settings" in `profile.md`, so every video in a channel uses the same voice.

| Engine | Quality | Needs |
|---|---|---|
| kokoro | natural, local, free (recommended) | `pipeline/voice/get_kokoro.sh` downloads about 350 MB of model files into `models/kokoro/` (gitignored) and installs `kokoro-onnx`. Voices: `am_michael`, `am_adam`, `bm_george`, `bm_lewis` and more |
| edge | natural, free | `pip install edge-tts`, network access to Microsoft's TTS service |
| piper | natural, local | `pip install piper-tts`, a downloaded `.onnx` voice model (`PIPER_MODEL` or `Voice`) |
| espeak | robotic | `espeak-ng` (apt). Offline, used for fallback and tests |

If the main engine fails, the fallback engine runs and the tool warns. Do not publish a fallback-voice video: re-run with the main engine first.

To add an engine, add a function to `ENGINES` in `voice.py`. A paid voice (for example ElevenLabs) would be one more function.

## Dialogue

If the folder has `lines.json`, every line is spoken by its character. With the kokoro engine, each speaker uses `voice` and `speed` from the channel's `cast.json`; other engines use the profile voice. `timing.json` records `who` for each chunk, with a short extra pause when the speaker changes.
