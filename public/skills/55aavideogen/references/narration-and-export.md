# Narration, captions, and export

## Time the edit from audio

1. Write a short line per cue in the spoken language. Keep narration,
   caption text, and translation as linked records. Treat a bilingual
   deliverable as two speech tracks or two exports when both languages are
   requested, so their cues can follow the actual audio independently.
2. Run the installed `55aatts` script on the cue text. Reuse its task ID to
   retrieve an accepted clip after an interruption. Managed Paseo uses its
   workspace identity. For standalone use, load an `audio`-group key in
   the local environment.
   Reuse the same voice and delivery for a coherent track.
   [55aatts instructions](https://docs.55aaseclab.com/skills/55aatts/SKILL.md)
3. Measure each WAV. Begin the next cue at the previous cue's measured end
   plus any intentional pause, or use the exact designed position when it
   begins later. A 48,000-sample 24 kHz clip lasts two seconds. With 250 ms
   of silence, the following cue starts 2.25 seconds after the first starts.
   Keep sample precision until the export rounds to frames or milliseconds.
4. Use those times for the audio clips, visible caption cues, and UTF-8 SRT.
   Add a beat for visual comprehension after a complex point. For precise
   word highlights, obtain actual alignment from the recorded audio.
   Keep captions to one or two legible lines over a stable backing and check
   the framing at the target crop. Hold a spoken conclusion through its end.

```sh
python3 /path/to/55aatts/scripts/speak.py narration/intro.txt audio/intro.wav \
  --voice demo --instructions "Read clearly at a measured conversational pace."
ffprobe -v error -select_streams a:0 \
  -show_entries stream=sample_rate,duration_ts,time_base,duration \
  -of json audio/intro.wav
```

```html
<audio id="voice-intro" class="clip" src="./audio/intro.wav" data-start="0"
       data-duration="2" data-track-index="2" data-volume="1"></audio>
```

The example timing assumes a measured two-second WAV. Set the actual clip
duration before rendering. Keep narration foregrounded. Match cue levels
and avoid clipping at cuts. The default examples use voice or silence.

## Run the visual gate

```sh
mkdir -p renders/review
hyperframes check --no-browser-gpu --at-transitions --max-transition-samples 40
hyperframes snapshot --no-browser-gpu --frames 5 --output renders/review
hyperframes render --no-browser-gpu --low-memory-mode --workers 1 \
  --fps 30 --quality delivery --output renders/final.mp4
```

Use `snapshot --at 0.3,2.2,5.8 --no-end` for exact scene-specific checks;
replace the sample times with times from the current composition. Resolve
runtime, layout, contrast, and cut errors. Inspect the densest chart frame,
subtitle changes, and the final frame. On a limited workspace, use a draft
render of the difficult scene before the delivery pass and keep one worker.
Turn visual assets into local media before capture. Keep the export
reproducible from the source without fetching live web pages.

## Verify the media

```sh
ffprobe -v error -show_entries \
  'stream=codec_name,codec_type,width,height,r_frame_rate,channels,pix_fmt:format=duration' \
  -of json renders/final.mp4
ffmpeg -hide_banner -v error -i renders/final.mp4 -f null -
```

Verify expected resolution, frame rate, and runtime. For a broadly playable
MP4 expect H.264 with `yuv420p` video and AAC when narration is present.
Inspect frames and listen throughout the final cut. Confirm that the last word
and caption finish before the cut and that chapter, close-up, and transition
timings still match the shot list. Keep the working audio and SRT alongside
the final MP4. Retain scene source, local assets, and the data used to build
each chart.
