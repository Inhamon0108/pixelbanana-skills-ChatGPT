---
name: pixelbanana
description: Generate exact-size pixel art PNG game assets (8–256 pixels or 512), icons, characters, props, and sprite sheets with animated GIFs using Nano Banana 3 via the user's Flow/Drive Inbox backend or ChatGPT image generation and grid-aware pixel reconstruction. Use when asked for PixelBanana, 픽셀바나나, 도트 이미지, 픽셀 아트, sprite sheets, walk/run/attack/jump/idle animations, or game-ready 1x sprites with specified pixel dimensions.
---

# PixelBanana for ChatGPT · 0.1.0

Use the bundled original PixelBanana grid renderer, pixel reader, palette cleanup, and animation packer, with two generator backends. Use Nano Banana 3 via the user's existing Google Flow and Drive Inbox Bridge as the default for single transparent props/icons at 16, 32, 64, 128 and 256 pixels; use the built-in image generation tool when the user explicitly requests GPT image. Both share the same grid-aware reader. The GPT path needs no Gemini account, browser extension, API key, or downloads-folder automation. The original tools retain their filenames and some Gemini-specific diagnostic text.

## Setup

Resolve the installed directory containing this SKILL.md as SKILL_DIR. In a writable workspace, set absolute paths (reuse the same WORK for all stages of a job; choose unique job names, lowercase letters/digits/underscores):

```bash
PB="$SKILL_DIR/scripts/pixelbanana/lab"
ANIM="$SKILL_DIR/scripts/pixelbanana-anim/lab"
export PIXELBANANA_WORK="$PWD/pixelbanana-work"
export PIXELBANANA_LAB="$PB"
export PYTHONDONTWRITEBYTECODE=1
python -c 'import numpy,PIL,scipy'
```

If dependencies are missing, install from "$PB/requirements.txt" when allowed; otherwise explain the blocker. Use explicit image paths. Never edit or write run outputs inside the installed skill. Reserve magenta #FF00FF for the temporary key background, not foreground art.

## Select generation backend

- For ordinary 32×32 single-prop/icon requests, default to Nano Banana 3. Read [Flow backend](references/flow-backend.md) and execute the actual browser→Drive→reader workflow, not just provide a prompt. It uses the user's existing subscription and checks 0 credits before generation. Require a live UI, unique new inbox file, and quality gate.
- For 16, 64, 128 or 256 pixel single props, default to Nano Banana 3. Read [Flow backend](references/flow-backend.md) and use a fresh canvas only if the upload is verified. Other Flow layouts are unsupported in this version. Do not silently switch to GPT image. If the default Flow path is unavailable or the request exceeds its validated scope, state the limitation and ask before switching generators.
- For explicitly requested GPT image, follow the built-in path below. Use the same prep/read, grid inspection, retry, and delivery rules for both backends.

## Standard image generation (GPT backend)

1. Run prep to create the checkerboard reference and prompt. Open the actual canvas with the image viewing tool before passing it to the built-in image-generation edit tool. Use the printed canvas path as the reference image and the entire printed prompt, plus: "Preserve the square canvas dimensions, crop, placement and cell-grid scale. Return the full canvas edge to edge, not a zoomed-in sprite." Treat the supplied image as a layout/edit target. For this intermediate, request opaque output: the key background is intentional. Do not request the final 1x dimensions in the tool; the reader creates them.
2. Locate and verify the actual generated image file using the image tool output or its documented generated-image location (for example workspace/generated_images or the environment's default imagegen directory); use an absolute path. Do not guess paths or download random files. If the image cannot be accessed locally, ask for the generated file to be attached.
3. Run read with --image and inspect the final preview and JSON metadata. Do not represent a merely pixel-looking or downsampled preview as grid-validated art. Check requested dimensions, nonempty content, no sample/mannequin residue, alignment, palette, transparent background (unless scene requested), and no unintended cropping.
4. On off-grid, split cells, missing content, or drift, retry generation once with the same canvas and a targeted correction. For 129–256 try the fix flow below. If the result still fails, report the specific quality issue; an explicitly labeled draft is acceptable, not a claim of validation. An exact N×N PNG can still be useful even if the original generated image is OFF GRID; distinguish output dimensions from source-grid fidelity.
5. Save the final 1x PNG and separately named nearest-neighbor preview to the user's requested destination or Library according to the available file-delivery instructions. For a project, also keep the asset in the project workspace if available. Report dimensions, grid verdict and color count.

## Single sprite

Required: size N and subject. Support N=8–256 or exactly 512. Default to 32 for icons/props, 64 for characters when unspecified. Default kind object for props, character for side-view characters, front for front-view characters; free for unconstrained subject/scenes.

```bash
python "$PB/tools/gemini_pixel.py" prep chest_32 32 "a wooden treasure chest with gold trim" --kind object
python "$PB/tools/gemini_pixel.py" read chest_32 --image /absolute/generated.png
```

Read from "$PIXELBANANA_WORK/out/gemini/pixel/chest_32/": the 1x PNG, preview, result.json, info.json. Accept only if size matches, grid_ok is true, split==1, on_grid values are at least 0.9, and the visual checks pass. For 129+ inspect even clumping: both axes above 0.62 indicates likely 2x2 clumps. Avoid passing --force to bypass failures.

Options: --exemplar auto (default axe in target), proven (alternate bundled samples beside target), none, or an existing 1x PNG to match the user's style. --place swap|beside. Use the actual subject in the prompt, not the example axe. For full opaque scenery use --kind free, --exemplar none, and adapt prompt to fill the entire image with no key-color backdrop; verify opacity and framing.

### 129–256 and 512

For an off-grid larger sprite (not 2x2 clumping), run:
```bash
python "$PB/tools/tile512.py" fix chest_256
```
Pass BOTH printed reference images, in order, to built-in image generation with the printed prompt; then run the printed read command with --image /absolute/generated.png appended.

For 512, prep job with N=512, which creates job_256. Generate its image; then run:
```bash
python "$PB/tools/tile512.py" next job --image /absolute/generated.png
```
Generate from the two printed references and prompt for each tile and repeat next with each corresponding output. If a tile fails, use show job to regenerate its current canvas; never force acceptance. Inspect seam quality and exact 512x512 output. Explain this needs multiple image generations. Each tile must keep at least 98% outline match; review printed on_grid scores and reject low-quality tiles before delivering. For full scene 512 use --kind free and set "kind":"scene" in job.json after first next, then show job to regenerate the first tile prompt. Do not claim 512 finished before the merged output exists.

## Multiple sprites or poses in one generated image

- On every multi-frame source canvas, keep the bottom-right square clear of artwork. By default its side is 20% of each canvas dimension, rounded up to whole cells. This is a conservative margin for the visible Gemini mark. Adjust it to the observed mark when needed. Single icons and tiles of a continuous scene are unaffected.
- Keep natural gaps first. Shift or wrap the frames before adding space. If a grid still cannot fit, split the poses across canvases with the same reference and scale. Preserve the requested count and order. Never sacrifice the last pose.
- Include the reserved area in the generation prompt. Ask for plain background there, with no body parts, props, shadows, text or effects. Check the returned image before extraction. If the mark overlaps a sprite, regenerate with more clearance. Preserve the source image and attribution.
- Pack only the requested frames into the final sheet and GIF. The source margin is not an extra animation frame.

## Sprite animation

Use an original or user-provided character. If absent, first generate a grid-validated 32–64-cell character sprite. If a user provides a non-pixel illustration, generate a pixel version when fidelity matters. For transparent 1x reference, use directly or normalize:
```bash
python "$ANIM/tools/anim.py" ref hero /absolute/hero.png
python "$ANIM/tools/anim.py" prep hero_walk "$PIXELBANANA_WORK/ref/hero.png" --action walk --frames 4 --subject "knight in blue armor"
python "$ANIM/tools/anim.py" read hero_walk --image /absolute/generated.png
```
Between prep and read generate via the selected backend within its supported scope; for GPT use the Standard image generation instructions using the canvas and prompt with reference frame plus posed mannequins. Supported actions walk (4/6/8), run (4–8), idle (2–4), attack, jump, walk-front, walk-back (4 each). --poses allows custom stand, walk1–4, atk1–4, idle1–2, jump1–4, cycle<n>_<k>, run<n>_<k>, fwalk1–4, bwalk1–4 with optional _L. --height 32–64 for reference normalization, --left to mirror side view, --corner-percent on prep to set the source margin (default 20, use 0 only for a known mark-free source), --cols to wrap sheet, --ms for GIF timing, --no-align and --no-snap if requested.

Read "$PIXELBANANA_WORK/out/anim/hero_walk/": sheet PNG, numbered 1x frame PNGs, GIF, check PNG, sheet.json. Confirm all intended frames exist and are nonempty, grid_ok and on_grid >=0.9, character matches reference (silhouette IoU >=0.6 is only a minimum diagnostic, not proof), no residual gray mannequins, no frame clipping, consistent colors and grounded foot line except airborne actions. Inspect contact sheet and motion. Return sheet, GIF, individual frames if requested, and frame size/count/timing. Retain transparency and use nearest-neighbor previews.

## Provenance and limits

Adapted from https://github.com/pkid9212/pixelbanana-skills at commit acab8217c0d7454c0efe533ebc512aebda4132c2 (MIT; LICENSE included). This port adapts the original animation layout to reserve space for a corner mark. The generator may not respect the grid; validate rather than guarantee artistic fidelity. Do not remove watermarks or hide attribution. For Nano Banana 3 use only the authorized visible Flow UI and configured Drive inbox described in the Flow backend reference; never bypass authentication, limits, or costs.
