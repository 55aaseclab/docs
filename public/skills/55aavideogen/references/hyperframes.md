# HyperFrames and visual libraries

## Prepare local assets

Run from the composition root in a hosted Paseo workspace.

```sh
55aa-video-assets .
```

The command stages browser distributions in `assets/vendor/`. A project
elsewhere can copy the same distributions from pinned packages. Preserve both
Three.js modules together, since its entry imports the core file by relative
path. Embed classic browser scripts before constructing the timeline.

```html
<script src="./assets/vendor/gsap.min.js"></script>
<script src="./assets/vendor/matter.min.js"></script>
<script src="./assets/vendor/echarts.min.js"></script>
<script type="module">
  import * as THREE from "./assets/vendor/three.module.min.js";
  // Use THREE only in scenes that need a spatial layer.
</script>
```

Use project-local fonts for a portable export. A local Noto Sans CJK font
works for Chinese text when available in the workspace. Confirm rendered
glyphs, line weights, and caption width when the frame is downscaled.

## Compose with one clock

Put the entry at `index.html`. Give the root `data-composition-id`,
`data-start`, `data-duration`, `data-width`, and `data-height`. Timed elements
use `data-start` and `data-duration` in seconds within their composition.
Use `data-track-index` for the Studio lanes and CSS `z-index` for paint order.
Audio is a separate timed clip. For a nested scene in `compositions/`, use
matching IDs on its mount, its root, and its registered GSAP timeline.
See the installed runtime contract with `hyperframes docs compositions`,
`hyperframes docs data-attributes`, and `hyperframes docs gsap`.

```html
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <style>
    body { margin: 0; }
    #main {
      position: relative;
      width: 1920px;
      height: 1080px;
      overflow: hidden;
      background: #14222d;
      color: #fcf9f2;
    }
    #title {
      position: absolute;
      left: 120px;
      top: 160px;
      font: 700 96px/1.1 system-ui, sans-serif;
    }
  </style>
</head>
<body>
  <div id="main" data-composition-id="main" data-start="0"
       data-duration="4" data-width="1920" data-height="1080">
    <h1 id="title" class="clip" data-start="0" data-duration="4"
        data-track-index="1">The four steps of a render</h1>
  </div>
  <script src="./assets/vendor/gsap.min.js"></script>
  <script>
    const timeline = gsap.timeline({ paused: true });
    timeline.fromTo("#title", { opacity: 0.94, y: 8 },
                    { opacity: 1, y: 0, duration: 0.55, ease: "power2.out" }, 0.15);
    window.__timelines ??= {};
    window.__timelines.main = timeline;
  </script>
</body>
</html>
```

## Choose a library for each scene

### GSAP for the edit

Use one paused timeline per composition. Register it after building its
tweens, including any initialization after fonts are ready. Set first and
last states explicitly and use absolute offsets in seconds. On a later
`fromTo`, use `immediateRender: false` when early application of its starting
state would cover other content. Inspect the few frames around each cut.

### Three.js for spatial context

Build a small scene whose meaning reads under a single camera move. Reuse
geometry, materials, and textures, then render the scene at explicit seek time.
Keep WebGL separate from text and charts. Limit device pixel ratio and use
fixed dimensions for repeatable renders. Initialize once outside the seek
handler. A composed frame must finish drawing before the capture proceeds.

```js
function drawAt(seconds) {
  ring.rotation.y = seconds * 0.4;
  renderer.render(scene, camera);
}
window.addEventListener("hf-seek", (event) => drawAt(event.detail.time));
drawAt(0);
```

For asynchronous asset loads, register a readiness promise early and resolve
it once local assets and the renderer are ready. For a draw that needs async
work on seek, call `event.detail.waitUntil(promise)` inside the handler.
Prefer `--no-browser-gpu` for repeatable Chromium software rendering in the
hosted container. Confirm WebGL frames by snapshot before a long render.

### Matter.js for an interaction

Use a few bodies to show a specific relationship, such as tasks filling the
next free slot. Set fixed starting positions and fixed step size. Precompute
short traces with `Matter.Engine.update(engine, 1000 / 60)`. Capture only
the positions and angles the shot needs, then read or interpolate those
transforms from the scene's seek time. Keep the visual world separate from
the live physics engine at render time, so backward seeks and repeated frames
show the same state. Disable real-time runners.

### Apache ECharts for evidence

Use real units, readable tick labels, the same scale across comparable
series, and a source or synthetic-data label. Initialize with a fixed
container size and `animation: false`. Keep the chart static while GSAP
reveals a callout or animate a small progress value driven by explicit seek
time. Avoid interactions, timers, and real-time easing in the chart.
Confirm the chart at presentation size with subtitles enabled.

Derive animated state from absolute time or from a precomputed trace. Keep
wall-clock time, global random state, and autonomous drawing loops out of
render-time animation. The example repository is a reference for tool
selection and local assets. Use the installed CLI for the current commands.
[Reference repository](https://github.com/yumizyg/Hyperframes-Video-Generation-Skills)
