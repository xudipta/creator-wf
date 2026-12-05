# Voice step

Turns `script.txt` into `voice.mp3` and records the engine and duration in `meta.json`.

    python3 pipeline/voice/voice.py output/<date>/<channel>-<slug> [--engine edge|piper|espeak]

Engine, voice and speed come from the channel's "Voice settings" in `profile.md`, so every video in a channel uses the same voice.

| Engine | Quality | Needs |
|---|---|---|
| edge | natural, free | `pip install edge-tts`, network access to Microsoft's TTS service |
| piper | natural, local | `pip install piper-tts`, a downloaded `.onnx` voice model (`PIPER_MODEL` or `Voice`) |
| espeak | robotic | `espeak-ng` (apt). Offline, used for fallback and tests |

If the main engine fails, the fallback engine runs and the tool warns. Do not publish a fallback-voice video: re-run with the main engine first.

To add an engine, add a function to `ENGINES` in `voice.py`. A paid voice (for example ElevenLabs) would be one more function.
