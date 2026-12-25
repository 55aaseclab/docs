---
name: 55aatts
description: Generate Chinese or English narration, voice-over, and WAV speech from text using CosyVoice 3 through the 55AA gateway. Use for video, slides, demos, and standalone spoken audio.
---

# 55AA text to speech

Use `cosyvoice3` at `POST https://llm.55aaseclab.com/v1/audio/speech`.
The gateway returns 24 kHz mono PCM WAV. Read the references for the current
task and preserve their relative paths when installing the skill.

- [Speech API](references/speech-api.md) covers parameters, errors, and features.
- [Prompting](references/prompting.md) covers delivery and long scripts.
- [Sample prompts](references/sample-prompts.md) provides ready-to-use recipes.

## 0. Locate the 55AA API key

Run [speak.py](scripts/speak.py) with Python 3.9 or later. It checks
`AA55_API_KEY`, `55AA_API_KEY`, then gateway-specific Codex, OpenCode, and
Claude Code configurations, in that order. Codex TOML discovery requires
Python 3.11 or later. An injected `paseo-local` placeholder cannot authorize
the speech API. If discovery fails, ask the user to set an existing gateway
key in their local environment. Keep the key out of chat, commands, and logs.

## 1. Prepare the script and choose a voice

Save the spoken words as UTF-8 text. Preserve supplied wording and punctuation.
Use `demo` as the default or `demo-alt` for the second reference voice. When
voice choice matters, audition the same short passage with each voice, in order.
Use optional delivery instructions for tone, pacing, and emphasis.

## 2. Generate one WAV

Run from the installed skill directory or use the absolute path to
`scripts/speak.py`. Choose a new output path for each take.

```bash
python3 scripts/speak.py narration.txt output/voice.wav \
  --voice demo --instructions "Use a calm, conversational delivery."
```

Each request accepts up to 1,000 Unicode characters of script and 300 of
instructions. Omit `--instructions` for the voice's default delivery. If the
specific feature requires an upload, cloning a custom voice, separation, or
voice design, check the capability table before making a request.

## 3. Generate longer narration in order

Split at scene or paragraph boundaries. Split oversized paragraphs at complete
sentences. Use the same voice and delivery instructions for each segment.
Send one request at a time and save each WAV separately. For a busy worker,
honor the indicated delay when available and use bounded retries. Check the
error before resubmitting if a connection timed out.

## 4. Verify and hand over the result

The script checks that the WAV is readable, complete, and contains nonempty
24 kHz mono audio. Listen for omissions, pronunciation, and consistent delivery
when playback is available. Use new filenames to regenerate individual takes.
For videos, align each scene and subtitle cue using the generated audio and
count any inserted silence. Report the saved paths, selected voice, and
measured durations. Use the requested workspace path for final assets.
