---
name: 55aatts
description: Generate Chinese or English narration, voice-over, and WAV speech using CosyVoice 3 through the 55AA gateway. Use a built-in voice or an authorized reference recording for videos, slides, demos, and standalone spoken audio.
---

# 55AA text to speech

Submit a speech task through the 55AA gateway with \`POST /v1/tasks/cosyvoice3\`.
When the job completes, download its 24 kHz mono PCM WAV. Read the references
for the current task and preserve their relative paths when installing the skill.

- [Speech API](references/speech-api.md) covers parameters, errors, and features.
- [Prompting](references/prompting.md) covers delivery and long scripts.
- [Sample prompts](references/sample-prompts.md) provides ready-to-use recipes.

## 0. Check the environment and audio access

Use Python 3.9 or later. Run this check in the current agent session before
submitting narration. It queries access to CosyVoice 3 without sending or
billing a speech task.

\`\`\`bash
python3 scripts/speak.py --check
\`\`\`

The managed Paseo workspace supplies \`AA55_API_KEY=paseo-local\` and
\`AA55_GATEWAY_BASE_URL=http://127.0.0.1:6769\`. With that pair, the script
uses the workspace identity and the account's audio permissions.

For standalone use, create a 55AA key in the \`audio\` group and set
\`AA55_API_KEY\` locally. The client checks \`AA55_API_KEY\`, \`55AA_API_KEY\`,
then 55AA configurations for Codex, OpenCode, and Claude Code. Codex TOML
discovery requires Python 3.11 or later. Keep keys out of chat and logs.

## 1. Prepare the script and choose a voice

Save the spoken words as UTF-8 text. Preserve supplied wording and punctuation.
Use `demo` as the default or `demo-alt` for the second reference voice. When
voice choice matters, audition the same short passage with each voice, in order.
Use optional delivery instructions for tone, pacing, and emphasis.

For a custom voice, use an authorized 3–10 second mono PCM16 WAV reference.
Provide either the exact words spoken in the reference or delivery directions
for the new narration. See the [reference requirements](references/speech-api.md#reference-recording).

## 2. Submit a task and collect the WAV

Run from the installed skill directory or use the absolute path to
`scripts/speak.py`. Choose a new output path for each take.

```bash
python3 scripts/speak.py narration.txt output/voice.wav \
  --voice demo --instructions "Use a calm, conversational delivery."
```

Generate new narration with a reference recording and its transcript.

```bash
python3 scripts/speak.py narration.txt output/custom-voice.wav \
  --reference reference.wav --reference-text "The exact words in the recording."
```

Each request accepts up to 1,000 Unicode characters of script and 300 of
instructions. Omit `--instructions` for the voice's default delivery.
The gateway charges ¥1 per 10,000 input characters. The script prints the
task ID as soon as the gateway accepts the request, then waits and downloads
the WAV. You can view the task in [Task Logs](https://llm.55aaseclab.com/usage-logs/task).

## 3. Generate longer narration in order

Split at scene or paragraph boundaries. Split oversized paragraphs at complete
sentences. Use the same voice and delivery instructions for each segment.
Send one request at a time and save each WAV separately. For a busy worker,
honor the indicated delay when available and use bounded retries. If the
submission response was lost, check Task Logs before making another submission.
If you already have the task ID, resume waiting or download with the same account.

```bash
python3 scripts/speak.py --task-id "$task_id" output/voice.wav
```

## 4. Verify and hand over the result

The script checks that the WAV is readable, complete, and contains nonempty
24 kHz mono PCM16 audio. Listen for omissions, pronunciation, and consistent
delivery when playback is available. Use new filenames for new takes.
For videos, align each scene and subtitle cue using the generated audio and
count any inserted silence. Report the saved paths, selected voice, and
measured durations. Use the requested workspace path for final assets.
