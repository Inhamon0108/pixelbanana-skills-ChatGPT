# PixelBanana for ChatGPT · Unofficial community port

Based on [PixelBanana Skills by pkid9212](https://github.com/pkid9212/pixelbanana-skills/tree/acab8217c0d7454c0efe533ebc512aebda4132c2). The original Claude Code workflow, browser-driven Nano Banana generation, grid templates, pixel reconstruction and animation tools are the work of pkid9212. See the [original documentation](https://github.com/pkid9212/pixelbanana-skills#readme) and [MIT license](pixelbanana/LICENSE).

This independent port adapts the workflow for ChatGPT with AI-assisted development. It uses Google Flow, a local downloads watcher and Google Drive to move generated images from a desktop browser to a separate cloud workspace. Job IDs identify results. ChatGPT performs the orchestration using connected tools. The Python scripts alone do not control the browser.

## Experimental setup

1. Use Python 3.11+ and run `python -m pip install -r pixelbanana/scripts/pixelbanana/lab/requirements.txt` in the processing environment. The desktop bridge uses the standard library.
2. Create a private Drive folder named `PixelBanana-Flow-Inbox` and sync it with Drive for desktop. Connect the appropriate Drive account and local browser to ChatGPT. Sign in to Flow and prepare a 2048×2048 reference with 16-pixel cells and a centered 32-cell target as described in [the workflow](pixelbanana/references/flow-backend.md).
3. Replace both URL placeholders in a **private copy only** of the workflow. Add the configured pixelbanana folder to a compatible skill environment. Keep private copies outside the public checkout.
4. From this directory run `python bridge/bridge.py --inbox "G:\My Drive\PixelBanana-Flow-Inbox" --prefix "PixelBanana-"` on the desktop, substituting the real synced path. Use `--source` if downloads go elsewhere. Keep it running. All completed matching images, including older files in the source folder, may be copied. Use a dedicated download folder if possible.
5. Request a 32×32 magic potion with PixelBanana. Check model and displayed cost before generation. The workflow stops if zero credits cannot be confirmed. Quotas and availability depend on the account.

## Validation and limits

Two examples were tested on one setup with an existing Flow reference. The emerald chest scored 98.6% / 100% on the two grid axes. The violet potion scored 100% / 100% after one retry for clipping. Visually inspect margins even when grid checks pass. Fresh reference upload, animation via Flow and independent installation on another machine remain unverified.

Run `python -m unittest discover -s bridge -v` for the local file-filter test. This does not exercise external services.

## Attribution

Copyright (c) 2026 pkid9212. The original license is retained in full. This port is independently maintained and does not imply endorsement by the upstream author.

## Sample outputs

| Emerald chest | Magic potion |
| --- | --- |
| ![Emerald chest](examples/e2e_emerald_x8.png) | ![Magic potion](examples/magic_potion_x8.png) |
| [32×32 PNG](examples/e2e_emerald_32x32.png) | [32×32 PNG](examples/magic_potion_32x32.png) |

The previews are enlarged for inspection. Use the linked 1× PNGs for actual assets.
