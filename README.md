# pixelbanana-skills-ChatGPT · 0.1.0 (private review)

This is an unofficial port of [PixelBanana Skills by pkid9212](https://github.com/pkid9212/pixelbanana-skills). The original author did not co-develop or endorse this port.

[Upstream revision](https://github.com/pkid9212/pixelbanana-skills/tree/acab8217c0d7454c0efe533ebc512aebda4132c2) · [Original MIT license](LICENSE) · [Installation notes and examples](ports/chatgpt/README.md)

## Usage guide

The tested workflow creates **one transparent 32×32 icon from an existing Google Flow reference**. ChatGPT controls Flow in Chrome, a desktop script called the Bridge copies the downloaded image to Google Drive, and ChatGPT retrieves the matching file and reconstructs the sprite pixel by pixel.

### Quick start

If you have already set up the skill, make sure Chrome, Google Drive for desktop, and the Bridge are running on your PC. Then ask ChatGPT:

> Use PixelBanana to make a 32×32 magic potion. Draw a round glass bottle filled with violet liquid and sealed with a cork. Give me a transparent PNG and an 8× preview.

Use the [32×32 PNG](ports/chatgpt/examples/magic_potion_32x32.png) in your game. Check the [8× preview](ports/chatgpt/examples/magic_potion_x8.png) for clipped edges. Both the cork and the bottom of the bottle should be visible.

![An enlarged pixel art potion bottle with a cork, a gold collar, and violet liquid](ports/chatgpt/examples/magic_potion_x8.png)

### First-time setup

These instructions cover Windows. Run the PowerShell commands from the repository root.

1. **Connect ChatGPT to your tools.** Your ChatGPT environment needs to support personal skills, Python execution, control of Chrome on your PC, and read access to Google Drive. Sign in to Google Flow in Chrome. Before each generation, the skill checks that Flow shows Nano Banana 3, 2K resolution, a square aspect ratio, and a cost of 0 credits. It stops if it cannot confirm all four settings.
2. **Create a private inbox.** In Google Drive, create a folder named `PixelBanana-Flow-Inbox`. Confirm that you can open it in File Explorer through Google Drive for desktop. The skill uses the folder’s web URL. The Bridge uses its local path.
3. **Choose a reference image.** In Flow, open the editor for a 2048×2048 image with a solid magenta background. The icon should fit inside the central 32×32 cells, with each cell measuring 16×16 image pixels. If you need a reference, follow the instructions below before continuing.
4. **Prepare a private installation.** Copy [config.example.json](ports/chatgpt/config.example.json) outside the repository. Set the Chrome downloads folder, local inbox path, private Drive folder URL and Flow editor URL. Use plain URLs without query strings or fragments. Leave `outbox_url` empty for the tested 32×32 reference workflow. Run these commands once, editing the copy before the second command.

```powershell
Copy-Item -NoClobber .\ports\chatgpt\config.example.json "$HOME\pixelbanana.local.json"
# Edit the private JSON file before continuing.
python .\ports\chatgpt\configure.py "$HOME\pixelbanana.local.json" "$HOME\PixelBanana-0.1.0"
```

Register the generated `pixelbanana` directory as a personal skill in ChatGPT. Keep the configured copy private. The installer refuses to overwrite an existing destination. It creates a launcher and does not change Windows startup settings. See the [workflow](ports/chatgpt/pixelbanana/references/flow-backend.md) for the individual job steps.

**Experimental fresh templates.** Create a private subfolder named `Outbox` inside the Drive inbox, wait for desktop sync and put its web URL in `outbox_url` before setup. The skill prepares a job-specific canvas and uses Drive for desktop to make it available to the browser file chooser. This requires a browser connection with access to the synced path. The Drive round trip was verified. Attaching the file in Flow on a second device remains unverified. Use the manual reference instructions below if needed.

<details>
<summary>Create your first Flow reference image</summary>

Use Python 3.11 or later to prepare a canvas and prompt. Install the same dependencies in the environment that reconstructs the sprite. A PC running only the Bridge needs no third-party Python packages.

```powershell
$env:PIXELBANANA_LAB = (Resolve-Path ".\ports\chatgpt\pixelbanana\scripts\pixelbanana\lab").Path
$env:PIXELBANANA_WORK = Join-Path $env:TEMP "pixelbanana-first-icon"
python -m pip install -r "$env:PIXELBANANA_LAB\requirements.txt"
python "$env:PIXELBANANA_LAB\tools\gemini_pixel.py" prep first_icon 32 "a small violet potion bottle" --kind object
```

In Flow, attach the PNG listed under `canvas` and paste the contents of the text file listed under `prompt`. Check the model and cost before generating one image. Confirm that the potion has replaced the sample axe and that the background is solid magenta. Use the resulting image’s editor URL in step 4.

This initial upload is manual. We have yet to verify the full setup on a fresh machine.

</details>

### Start the Bridge

Skip this step if the Bridge is already running. Otherwise run `python "$HOME\PixelBanana-0.1.0\start.py"` in PowerShell after setup. Use the following command only as an alternative to that launcher. Replace the example paths with your Chrome download folder and local Drive inbox. Both folders must already exist.

```powershell
$downloads = Join-Path $HOME "Downloads"
$inbox = "G:\My Drive\PixelBanana-Flow-Inbox"
python .\ports\chatgpt\bridge\bridge.py --source "$downloads" --inbox "$inbox" --prefix "PixelBanana-"
```

When the terminal displays `Watching` and `Copying only`, leave it open and try the potion prompt above. Press Ctrl+C to stop a Bridge you started manually.

> **File privacy** — The Bridge can also copy existing PNG, WebP, and JPEG files whose names start with `PixelBanana-`. Use a dedicated download folder to avoid copying unrelated images. The Bridge leaves the original files in place.

### Troubleshooting

| Symptom | What to check |
|---|---|
| Generation does not start | Check the Chrome connection, Flow sign-in, editor URL, selected model, and displayed credit cost. |
| The inbox stays empty after download | Check the filename prefix, Chrome’s actual download folder, the Bridge’s `Copied` log, and Drive sync status. |
| No matching result appears within 120 seconds | Verify the inbox URL and job ID. Do not substitute the most recent file. |
| The sprite passes the grid check but looks cropped | Inspect the preview and request a smaller drawing. For example, “Redraw the entire bottle, including the cork and outline, within the center 26×26 cells.” |

## Attribution and scope

**Original work by pkid9212.** PixelBanana uses Claude Code to control Chrome, upload canvases to Gemini, and download the results. The original project provides grid generation, pixel reconstruction, palette cleanup, and animation tools.

**ChatGPT port.** ChatGPT and the desktop PC use separate file systems. This port gives each Flow download a job-specific filename. The Bridge copies it to Drive, where ChatGPT checks the job ID and confirms that the file ID is new. We used AI tools during development.

This review copy includes adapted upstream code. Before proposing changes upstream, we plan to ask whether the maintainer prefers a small patch that reuses the existing engine or a separately maintained port.

## Test results and limitations

We generated two transparent 32×32 PNGs on one machine using an existing Flow reference.

| Icon | Horizontal grid alignment | Vertical grid alignment | Retries |
|---|---:|---:|---:|
| Emerald treasure chest | 98.6% | 100% | 0 |
| Violet potion | 100% | 100% | 1 |

The first potion passed the earlier automated checks, but the drawing was 34 cells tall and the cork was clipped. Visual inspection caught the problem. One retry produced the complete bottle.

Version 0.1.0 checks the original frame geometry in `info.json` before accepting the cropped PNG. Replaying the first potion now rejects 14 cells outside the target. The corrected potion and the full-width chest pass. Collision filenames with a 12-digit hexadecimal hash suffix now match the correct job.

### Reproduce the offline checks

After installing the Python dependencies above, run `python -m unittest discover -s ports/chatgpt/bridge -v` from the repository root. The tests include setup, filename collisions, quality checks and synthetic grid round trips at 16, 32, 64 and 128 pixels. They do not call Flow or Drive. Only 32×32 has been tested with live generation.

Flow displayed 0 credits for each request. Availability and limits depend on the account. We have yet to verify automatic uploads of new grid templates, setup on a second PC, or animation generation through Flow.

The Bridge source in this repository comes from our research workspace. We have not verified that it matches the separately installed desktop executable or its startup configuration.

[Related projects and review checklist](REVIEW.md)
