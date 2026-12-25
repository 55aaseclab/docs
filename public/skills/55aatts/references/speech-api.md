# 55AA Speech API

Send JSON to \`POST /v1/tasks/cosyvoice3\`. Standalone requests go to
\`https://llm.55aaseclab.com\` with an \`audio\`-group key. The bundled
client automatically uses the trusted proxy when it runs inside a
managed Paseo workspace. Run \`speak.py --check\` to check audio access.
[Python client](../scripts/speak.py)

The gateway charges ¥1 per 10,000 Unicode characters of `input` at
acceptance and refunds terminal failures. Reference audio, the reference
transcript, delivery instructions, and WAV duration fall outside the meter.

## Parameters

| Field | Type | Required | Accepted value |
| --- | --- | --- | --- |
| `model` | string | Yes | `cosyvoice3` |
| `input` | string | Yes | Nonblank script, up to 1,000 Unicode code points |
| `voice` | string | No | `demo` (default) or `demo-alt`. Empty, `default`, and `alloy` select `demo`. For a reference request, omit the field or use `demo` or `default`. |
| `instructions` | string | No | Up to 300 Unicode code points describing delivery. For a reference request, supply exactly one of `instructions` and `reference_text`. |
| `reference_audio` | string | No | One WAV as standard Base64 text. See the [recording format](#reference-recording). |
| `reference_text` | string | No | The exact words in the reference recording, 1–300 Unicode code points. Requires `reference_audio`. |
| `response_format` | string | No | `wav` only |
| `speed` | number | No | `1` only, also the default. Use delivery instructions to request a different pace. |
| `stream_format` | string | No | `audio` only. Fetch the complete WAV after synthesis. |

Send UTF-8 JSON. Text fields trim surrounding whitespace and reject NUL
characters. Pace, intonation, and emphasis in `instructions` guide delivery.
Verify exact duration and word timing after synthesis.

```json
{
  "model": "cosyvoice3",
  "input": "点击预览，即可播放生成的旁白。",
  "voice": "demo",
  "instructions": "用自然的普通话说明，语速稍慢，句尾平稳收住。",
  "response_format": "wav",
  "speed": 1,
  "stream_format": "audio"
}
```

## Reference recording

- Use a clean 3–10 second clip of one voice you are authorized to use.
  Supply mono signed 16-bit PCM WAV at 16–48 kHz, with a maximum file size
  of 1 MiB before Base64 encoding.
- Pass the WAV as raw standard Base64 in `reference_audio` inside JSON.
  `speak.py --reference PATH` reads and encodes the WAV for you.
- Set `input` to the new words to synthesize. Set `reference_text` to the
  words already spoken in the recording, or set `instructions` to direct the
  performance of the new narration.
- Office retains the reference privately while the task is pending or
  running and clears the recording from its queue after the task ends.

Convert an existing clip locally if it needs the required WAV format. This
example keeps the first eight seconds. Choose the section where the speaker
is clearest.

```bash
ffmpeg -n -i recording.m4a -t 8 -ac 1 -ar 24000 -c:a pcm_s16le reference.wav
```

## Task status and WAV download

1. Save `task_id` from the accepted submission response.
2. Poll `GET /v1/tasks/{task_id}` with the same authenticated context. `status` shows
   whether the job is waiting (`NOT_START`, `SUBMITTED`, `QUEUED`) or running
   (`IN_PROGRESS`). On `FAILURE`, check `fail_reason` or Task Logs.
3. On `SUCCESS`, use `GET /v1/tasks/{task_id}/artifacts/audio/content` with
   your gateway key to download the WAV. The standalone artifact listing is at
   `GET /v1/tasks/{task_id}/artifacts`.

The WAV is 24 kHz mono 16-bit PCM. Download it within 24 hours of completion.
The worker continues if the client exits. Keep the task ID and run
`speak.py --task-id "$task_id" output.wav` to reconnect with the same account.
Tasks and results are also accessible from [Task Logs](https://llm.55aaseclab.com/usage-logs/task).
Convert to MP3, adjust playback speed, concatenate clips or align captions
locally as needed.

## Errors and retry

| HTTP status | What to check |
| --- | --- |
| `400` | Invalid request, fields, voice, recording format, speed, or text length. Correct the input before retrying. |
| `401` / `403` | Check the workspace audio permissions or the standalone `audio` key. |
| `404` | API path, model or task ID. Check which account submitted the task and when its result expired. |
| `413` | Body size. Check the 1 MiB reference limit and text limits. |
| `429` | Gateway rate limit or full queue. Office runs one synthesis at a time and accepts up to four waiting tasks. Follow `Retry-After` when present and retry after a delay within a bounded retry budget. |
| `502` / `503` / `504` | Synthesis failure, upstream unavailable, or timeout. Check service availability or use a shorter segment. A client timeout can leave a request running. |

The Office worker allows up to 60 minutes in the queue and 15 minutes for
synthesis. The Python client waits up to 90 minutes. If a submission
connection drops before returning the ID, check Task Logs before submitting
again. Reuse the ID after a client timeout, failed poll, or failed download.

## Capability coverage

| Feature | 55AA availability |
| --- | --- |
| Chinese or English speech generation | Public gateway, text to WAV |
| Voice selection and delivery control | Public gateway, two fixed reference voices and optional style instructions |
| Zero-shot voice cloning | Upload one authorized reference WAV with a matching transcript or delivery instructions. |
| Voice design | Unavailable through this deployment |
| Vocal separation from music or background | Unavailable through this deployment |
| Speaker separation | Unavailable through this deployment |
| Transcription, word timestamps, and SSE | Unavailable on this endpoint |

The CosyVoice website shares an audio allowance between speech generation,
vocal separation, and speaker separation. It also shares an allowance for
cloning and voice design. Those allowances apply to that website's product.
[CosyVoice pricing](https://cosyvoice.org/zh/pricing)
