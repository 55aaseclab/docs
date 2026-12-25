---
name: 55aatts
description: Turn text into spoken narration, voice-over, or a WAV file through the 55AA gateway's CosyVoice3 model. Use for Chinese or English speech, including narration for videos and slides.
---

# 55AA text to speech

Use model `cosyvoice3` at `POST https://llm.55aaseclab.com/v1/audio/speech`.
Choose `demo` by default or `demo-alt` when the user requests the alternate
voice. Put the words to speak in `input`. Put delivery directions, such as
a calm pace or a conversational tone, in the optional `instructions` field.
Use these two voices and send text only. Save the response as 24 kHz mono WAV.

## Synthesize

Use [scripts/speak.py](scripts/speak.py) with Python 3.9 or later. Save the
user's text in a UTF-8 file. Each call accepts one piece of up to 1,000 Unicode
scalar values. Keep wording and punctuation intact when the user supplies
a script.

```bash
python3 /path/to/55aatts/scripts/speak.py narration.txt voice.wav \
  --voice demo --instructions "Read clearly at a steady pace."
```

Omit `--instructions` when no delivery direction is needed. The command
reports the saved path and measured audio duration. Use a new output name if
an asset already exists.

The script checks `AA55_API_KEY` and `55AA_API_KEY`, then the gateway-specific
Codex, OpenCode, and Claude Code configurations. Python 3.11 or later is
required for automatic Codex TOML discovery. For other tools, reuse a
credential from a configuration explicitly tied to
`https://llm.55aaseclab.com` by providing it in the local environment.
Keep credentials out of chat, commands, and output. If the current
tool contains only an injected Paseo placeholder or has no usable 55AA
credential, ask the user to set `AA55_API_KEY` locally.

## Produce longer narration

- Break the script at paragraph or scene boundaries. Split any oversized
  paragraph at sentence boundaries. Keep the voice and directions consistent.
- Send one request at a time and validate each WAV before continuing. If the
  service returns HTTP 429, wait for any `Retry-After` interval and retry
  once the previous request has finished.
- For video, use the WAV durations to place scene cuts and subtitle spans.
  Accumulate the exact WAV frame counts at 24 kHz and include any intentional
  silence between clips. Keep the segment files or concatenate them in order
  as the project requires.
