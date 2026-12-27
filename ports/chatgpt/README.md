# PixelBanana for ChatGPT · Unofficial community port

Based on [PixelBanana Skills by pkid9212](https://github.com/pkid9212/pixelbanana-skills/tree/acab8217c0d7454c0efe533ebc512aebda4132c2). The original Claude Code workflow, browser-driven Nano Banana generation, grid templates, pixel reconstruction and animation tools are the work of pkid9212. See the [original documentation](https://github.com/pkid9212/pixelbanana-skills#readme) and [MIT license](pixelbanana/LICENSE).

This independent port adapts the workflow for ChatGPT. It uses Google Flow, a local downloads watcher and Google Drive to move generated images from a desktop browser to a separate cloud workspace. Job IDs identify results. ChatGPT performs the orchestration using connected tools. The Python scripts alone do not control the browser.

## Setup for 0.1.0

Follow the [Windows setup guide](../../README.md#first-time-setup) from the repository root. The private installer generates an isolated skill directory and Bridge launcher. Never commit the configured copy. See [Flow instructions](pixelbanana/references/flow-backend.md) for job preparation, optional Outbox transfer and verification.

## Validation and limits

Two examples were tested on one setup with an existing Flow reference. The emerald chest scored 98.6% / 100% on the two grid axes. The violet potion scored 100% / 100% after one retry for clipping. Visually inspect margins even when grid checks pass. The [five-size comparison](../../README.md#potion-comparison) also used fresh canvases downloaded in Chrome. Direct sync attachment, animation via Flow and installation on another machine remain unverified.

Run `python -m unittest discover -s bridge -v` after installing dependencies for the offline regression suite. This does not exercise external services.

## Sprite sheet layout

For multi-frame generation, the animation tool keeps the lower-right corner of the source canvas clear of artwork. It uses existing space or shifts and wraps the frames. The default square spans 20% of the width and height (about 4% of the area before grid rounding). Set `--corner-percent` on `anim.py prep` to adjust the margin. If the mark overlaps a sprite, try a larger margin or split the sequence across canvases.

A six-pose request still produces six animation frames. The exported sheet and GIF do not include a placeholder for the reserved corner. This layout applies to animation preparation. The Flow Bridge still supports single icons.

## Attribution

Copyright (c) 2026 pkid9212. The original license is retained in full. This port is independently maintained and does not imply endorsement by the upstream author.

## Sample outputs

| Emerald chest | Magic potion |
| --- | --- |
| ![Emerald chest](examples/e2e_emerald_x8.png) | ![Magic potion](examples/magic_potion_x8.png) |
| [32×32 PNG](examples/e2e_emerald_32x32.png) | [32×32 PNG](examples/magic_potion_32x32.png) |

The previews are enlarged for inspection. Use the linked 1× PNGs for actual assets.
