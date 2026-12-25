# 55AA Speech API

Send an authenticated JSON request to
`POST https://llm.55aaseclab.com/v1/audio/speech` using a 55AA gateway key
with access to `cosyvoice3`. The bundled
[Python client](../scripts/speak.py) handles authentication and saves the result.

## Parameters

| Field | Type | Required | Accepted value |
| --- | --- | --- | --- |
| `model` | string | Yes | `cosyvoice3` |
| `input` | string | Yes | Nonblank script, up to 1,000 Unicode code points |
| `voice` | string | No | `demo` (default) or `demo-alt`. Empty, `default`, and `alloy` select `demo`. The Python client exposes the two canonical names. |
| `instructions` | string | No | Up to 300 Unicode code points describing delivery. Omit for the voice's default delivery. |
| `response_format` | string | No | `wav` only |
| `speed` | number | No | `1` only, also the default. Use delivery instructions to request a different pace. |
| `stream_format` | string | No | `audio` only. The response is a complete WAV after synthesis. |

Send UTF-8 JSON. The Office service limits the JSON request body to 16 KiB.
Both text fields trim surrounding whitespace and reject NUL characters.
Pace, intonation, and emphasis in `instructions` guide delivery. Exact
duration and word timing require verification or alignment after synthesis.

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

A successful request returns `200` and binary `audio/wav` data, encoded as
24 kHz mono 16-bit PCM. Any conversion to MP3, changes to playback speed,
concatenation, or transcript alignment happen on the client.

## Errors and retry

| HTTP status | What to check |
| --- | --- |
| `400` | Invalid request, fields, voice, format, speed, or text length. Correct the input before retrying. |
| `401` / `403` | Gateway credential and model access. Reuse the authorized gateway configuration. |
| `404` | API path and model name. |
| `413` | Body size. Split the script. |
| `429` | Gateway rate limit or busy Office worker. The worker accepts one synthesis at a time, with no inference queue. Follow `Retry-After` when present and retry after a delay within a bounded retry budget. |
| `502` / `503` / `504` | Synthesis failure, upstream unavailable, or timeout. Check service availability or use a shorter segment. A client timeout can leave a request running. |

The Office worker's single-job deadline is 540 seconds. The Python client
allows 600 seconds for the HTTPS operation. Gateways or clients may end a
connection earlier. A terminated connection does not provide a task ID.

## Capability coverage

| Feature | 55AA availability |
| --- | --- |
| Chinese or English speech generation | Public gateway, text to WAV |
| Voice selection and delivery control | Public gateway, two fixed reference voices and optional style instructions |
| Zero-shot cloning from a new recording | Office local `speak` CLI with an authorized reference recording. No upload or custom voice resource on the gateway. |
| Voice design | Unavailable through this deployment |
| Vocal separation from music or background | Unavailable through this deployment |
| Speaker separation | Unavailable through this deployment |
| Transcription, word timestamps, and SSE | Unavailable on this endpoint |

The CosyVoice website shares an audio allowance between speech generation,
vocal separation, and speaker separation. It also shares an allowance for
cloning and voice design. Those allowances apply to that website's product.
[CosyVoice pricing](https://cosyvoice.org/zh/pricing)
