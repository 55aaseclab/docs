---
name: 55aavideogen
description: Produce and verify edited videos with HyperFrames, local GSAP, Three.js, Matter.js, Apache ECharts, FFmpeg, and 55aatts. Use for narrated explainers, product or developer demos, data reports, briefings, subtitles, and mixed 3D, physics, or chart scenes.
---

# 55AA Video Generation

Turn a brief into an editable HyperFrames project and a verified MP4. Use the
tools each scene needs. A clean interface capture or chart can carry a whole
scene.

## 0. Check the environment

Run the bundled tool check before creating a project. It detects the
managed Paseo environment and checks the local commands used for rendering
and verification.

\`\`\`bash
python3 scripts/check-environment.py
\`\`\`

For narration to be generated, locate the installed \`55aatts\` client and
pass \`--speech /path/to/55aatts/scripts/speak.py\`. If the brief calls for
new generated images, pass \`--image /path/to/55aaimagegen/scripts/image-request.py\`.
Each check uses the current session and creates no billable tasks. Audio
already provided as a file only needs local media tools. If the narration
check fails, report the specific blocker before promising a narrated
export. Continue with a visual preview if the brief allows one.

## 1. Establish the edit

Identify the audience, intended takeaway, runtime, canvas, language, and
deliverables. Default to 1920×1080 at 30 fps for landscape and 1080×1920
for vertical. Write a shot list with one idea per shot, an on-screen action
or evidence, the spoken line, and any asset or data source. Caption the spoken
lines from the same script. Label synthetic data and simulated product UI.
Use the matching scene recipe, or combine recipes when the brief calls for
multiple visual treatments. [Scene recipes](references/scene-recipes.md)

## 2. Set up the project

Work in the requested project directory. In a hosted Paseo workspace, run
`55aa-video-assets .` to stage the installed browser libraries. For a
standalone environment, use the project-local vendor distribution files. Keep assets, fonts, and footage local and project-relative.
Retain the brief and the scene timing alongside the editable HTML/CSS/JS.
[HyperFrames and visual libraries](references/hyperframes.md)

## 3. Make narration and time the captions

For requested narration, read the installed `55aatts` skill and use its
`speak.py` with an `audio`-group 55AA API key. Use one natural voice per
language and synthesize short, meaningful cues in order. Keep originals and
task IDs. Set cue and scene times from actual WAV durations, including any
intentional pauses. Deliver a UTF-8 SRT and render open captions when
requested. Use the supplied narration for a recording-led edit and check
cue boundaries against its audio.
[Narration, captions, and export](references/narration-and-export.md)

## 4. Build the frame and motion

Use HyperFrames for composition and time, GSAP for choreographed motion,
Three.js for spatial scenes, Matter.js for bounded physical interactions,
and ECharts for data. Keep typography, alignment, and pacing consistent.
Show viewers where to look before a UI change, build one chart argument at a
time, and keep small text and subtitles out of visually busy layers.
Drive animated state from the requested frame time so a jump or repeat seek
reproduces the same frame. [HyperFrames and visual libraries](references/hyperframes.md)

## 5. Inspect and render

Run `hyperframes check` and take snapshots at scene boundaries, chart reveals,
caption changes, and the end card. Read the frames, fix clipping and competing
motion, then render an MP4 with a single worker in a bounded workspace.
Play the result and use FFprobe and FFmpeg to check dimensions, duration,
codecs, and the presence and clarity of the requested audio. Deliver the
MP4, subtitle file when applicable, and the editable project. Report the
export paths and any missing verification. [Export checks](references/narration-and-export.md)

Use the mixed-library acceptance prompt as a complete example.
[Sample prompts](references/sample-prompts.md)
