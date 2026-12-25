---
name: 55aaimagegen
description: Generate or edit raster images through the 55AA gateway (gpt-image-* models). Use whenever the user asks to create, generate, or edit an image, photo, illustration, sprite, mockup, texture, or transparent-background cutout. Universal skill — works in any harness (Codex CLI, OpenCode, WorkBuddy, or any agent with shell access). It locates the 55AA API key automatically; never ask for OPENAI_API_KEY.
---

# 55AA Image Generation

Image generation and editing via the 55AA gateway. The instruction set is
synced from OpenAI's official `imagegen` skill; execution is dependency-free
(curl + python3), so it works in any harness.

- Models (7): `gpt-image-2` (default), `gpt-image-1`, `gpt-image-1.5`,
  `gpt-image-2.5-flare`, `gpt-image-2.5-sunburst`, `gpt-image-2.6-flare`,
  `gpt-image-2.6-sunburst`.

Reference files (read when needed, keep the folder structure on install):
- `references/prompting.md` — prompting principles shared by all requests
- `references/sample-prompts.md` — copy/paste prompt recipes and asset-type templates
- `references/image-api.md` — full parameter reference for both endpoints

## 0. Check the environment

Run the bundled client with Python 3.9+ and curl from the skill directory.

\`\`\`bash
python3 scripts/image-request.py --check
\`\`\`

The client uses the managed Paseo identity when \`AA55_API_KEY\` is
\`paseo-local\` and \`AA55_GATEWAY_BASE_URL\` is exactly
\`http://127.0.0.1:6769\`. In a standalone environment it uses the public
55AA gateway. It checks \`AA55_API_KEY\`, \`55AA_API_KEY\`, then Codex (Python
3.11+), OpenCode, and Claude Code configurations tied to that gateway.
For WorkBuddy and other agents, set a 55AA key in your local environment.
Keep credentials out of conversation and command arguments. Pass
\`--model\` to check a specific model. The check queries model access
without generating an image.

## 1. Generate

Write a JSON file with the requested model, prompt, and settings. Use the
bundled client to submit it and decode the base64 image to a new file.

\`\`\`bash
mkdir -p output/imagegen
python3 scripts/image-request.py --generate request.json \
  | python3 -c 'import base64,json,sys; data=json.load(sys.stdin)["data"]; open(sys.argv[1],"xb").write(base64.b64decode(data[0]["b64_json"]))' output/imagegen/draft.png
\`\`\`

Example \`request.json\`:

\`\`\`json
{"model":"gpt-image-2","prompt":"A rainy city street at dusk","size":"1536x1024"}
\`\`\`

## 2. Edit (image + instruction)

\`\`\`bash
mkdir -p output/imagegen
python3 scripts/image-request.py --edit --model gpt-image-2 \
  --field 'prompt=Keep the framing and change the sky to blue hour.' \
  --image input.png \
  | python3 -c 'import base64,json,sys; data=json.load(sys.stdin)["data"]; open(sys.argv[1],"xb").write(base64.b64decode(data[0]["b64_json"]))' output/imagegen/edit.png
\`\`\`

Repeat \`--image\` for up to 16 inputs under 50 MB each and use
\`--mask PATH\` for a mask if needed. Use \`--field name=value\` for
additional multipart options. Select an output filename matching the
requested format. For multiple outputs, save every image in \`data\`.
[Image API parameters](references/image-api.md)

## 3. Decision tree

Two separate questions:

1. **Intent:** is this a new image (generate) or a modification of an existing
   one (edit)? Images provided only as style/composition/mood references mean
   generate-with-references; images to be modified mean edit.
2. **Execution strategy:** one asset, or many assets/variants?
   - Many distinct assets: one call per asset (distinct prompts).
   - Variants of one prompt: single call with `n`.
   - "Batch" alone never implies any special mode.

## 4. Workflow

1. Decide intent: generate or edit.
2. Decide whether the output is preview-only or project-bound.
3. Decide execution strategy: single call vs repeated calls vs `n` variants.
4. Collect inputs up front: prompt(s), exact text (verbatim), constraints and
   avoid-list, and any input images.
5. Label every input image by index and role (edit target / style reference /
   compositing input).
6. For edits on local files, inspect the image first (view it in conversation
   or read its dimensions) before writing the instruction.
7. Build the prompt as a labeled spec (see `references/prompting.md`); augment
   generic prompts only per the specificity policy.
8. Pick model (default `gpt-image-2`), size, and quality (see
   `references/image-api.md`).
9. Call the endpoint; decode `b64_json` to a file.
10. Validate the output: subject, style, composition, text accuracy,
    invariants/avoid items.
11. Iterate with a single targeted change, then re-check.
12. For project-bound assets, save into the workspace and update any consuming
    code or references. Report the saved path(s), the final prompt, and the
    model used.

## 5. Hard rules

- Default model stays `gpt-image-2`; never switch models silently — ask first.
- Confirm with the user before generating more than 2 images in one turn.
- Final assets go into the workspace (or the path the user names), never only
  in a temp directory; report every saved path.
- Never overwrite an existing asset unless asked; create `name-v2.png` siblings.
- If a request fails, report the client error and the missing output.
- Transparent backgrounds: `gpt-image-2` does not support
  `background=transparent`; for true transparency ask the user before switching
  to `gpt-image-1.5` with `background=transparent` and `png`/`webp` output.
- If a request fails because an option is unsupported, retry without that
  option only when the user does not require it; otherwise explain the
  tradeoff and ask.
