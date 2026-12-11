# pixelbanana-skills-ChatGPT

**Version 0.1.0** · [Windows setup](#first-time-setup) · [Test results](#test-results) · [Troubleshooting](#troubleshooting) · [MIT license](LICENSE)

Create a **32×32 transparent game icon** from a ChatGPT prompt. Google Flow draws the image with Nano Banana 3. PixelBanana reads the result one grid cell at a time to produce a PNG at the requested size.

This is an unofficial ChatGPT port of [PixelBanana Skills by pkid9212](https://github.com/pkid9212/pixelbanana-skills). It uses Google Drive to transfer images between your desktop and ChatGPT.

| Emerald treasure chest | Violet potion |
|:---:|:---:|
| ![Green treasure chest with gold trim](ports/chatgpt/examples/e2e_emerald_x8.png) | ![Round glass bottle filled with violet liquid](ports/chatgpt/examples/magic_potion_x8.png) |
| [32×32 PNG](ports/chatgpt/examples/e2e_emerald_32x32.png) · [8× preview](ports/chatgpt/examples/e2e_emerald_x8.png) | [32×32 PNG](ports/chatgpt/examples/magic_potion_32x32.png) · [8× preview](ports/chatgpt/examples/magic_potion_x8.png) |

## Quick start

Once you’ve completed [Windows setup](#first-time-setup), keep Chrome, Google Drive for desktop, and the Bridge running. Try this prompt in ChatGPT.

> Use PixelBanana to make a 32×32 magic potion. Draw a round glass bottle filled with violet liquid and sealed with a cork. Give me a transparent PNG and an 8× preview.

Use the 32×32 PNG in your game. Inspect the enlarged preview to make sure the outline is continuous and both the cork and the base of the bottle are visible.

**What works today**

The live workflow has been tested with single 32×32 icons and an existing Flow reference. Other sizes and automatic attachment of new canvases are [experimental](#experimental-canvas-transfer).

## How it works

1. **Prepare the grid.** PixelBanana assigns a unique job ID and prepares a canvas and prompt. For the tested 32×32 workflow, ChatGPT reuses a matching reference in Flow.
2. **Generate in Chrome.** ChatGPT checks that Flow shows Nano Banana 3, 2K, a square aspect ratio, and 0 credits. If it cannot confirm all four settings, the workflow stops. Otherwise it requests the image and downloads the original under a job-specific name.
3. **Retrieve the right file.** A Python script called the Bridge copies completed downloads to a private Drive inbox. ChatGPT checks the job ID and looks for a single new Drive file. If multiple files match, it stops rather than guessing.
4. **Reconstruct and inspect.** PixelBanana reads the grid, checks for artwork outside the frame, and exports the transparent sprite. ChatGPT inspects the preview and can retry once with a corrected prompt.

The Flow workflow uses your signed-in browser session and requires no separate Gemini API key. Flow displayed 0 credits during our tests. Availability and usage limits depend on your account.

## First-time setup

Run the PowerShell commands from the repository root. Start with an existing 32×32 reference if you have one.

### 1. Check the requirements

- A ChatGPT environment with personal skills, Python execution, control of Chrome on your PC, and Google Drive read access.
- Chrome signed in to Google Flow and Google Drive for desktop running on the same PC.
- Python 3.11 or later. The Bridge uses only the standard library. Canvas preparation and sprite reconstruction also require NumPy, Pillow, and SciPy.

Install the dependencies wherever you run the pixel tools.

```powershell
python -m pip install -r .\ports\chatgpt\pixelbanana\scripts\pixelbanana\lab\requirements.txt
```

### 2. Set up the inbox and reference

Create a private folder named `PixelBanana-Flow-Inbox` in Google Drive. Open it in File Explorer and note both the local folder path and the folder’s web URL.

In Flow, open the editor for a 2048×2048 image with a solid magenta background. The icon should fit inside the central 32×32 cells of a 128×128 grid. Each cell measures 16×16 image pixels. Save the editor URL.

<details>
<summary>Create your first reference if you don’t have one</summary>

```powershell
$env:PIXELBANANA_LAB = (Resolve-Path ".\ports\chatgpt\pixelbanana\scripts\pixelbanana\lab").Path
$env:PIXELBANANA_WORK = Join-Path $env:TEMP "pixelbanana-first-icon"
python "$env:PIXELBANANA_LAB\tools\gemini_pixel.py" prep first_icon 32 "a small violet potion bottle" --kind object
```

Attach the PNG listed under `canvas` in Flow. Paste the contents of the file listed under `prompt`. Confirm the model, resolution, aspect ratio, and credit cost before generating. Check that the potion replaces the sample axe and that the background is solid magenta. Save the resulting image’s editor URL.

This first upload is manual.

</details>

### 3. Configure your private copy

Copy [config.example.json](ports/chatgpt/config.example.json) outside the repository and open it for editing. The commands below preserve an existing configuration.

```powershell
$config = Join-Path $HOME "pixelbanana.local.json"
if (-not (Test-Path $config)) {
    Copy-Item .\ports\chatgpt\config.example.json $config
}
notepad $config
```

| Setting | Value |
|---|---|
| `downloads` | The folder where Chrome saves Flow images |
| `inbox` | The local path to `PixelBanana-Flow-Inbox` in File Explorer |
| `inbox_url` | The private Drive folder’s web URL |
| `editor_url` | The Flow reference image’s editor URL |
| `outbox_url` | Leave empty for the tested 32×32 workflow |

Use forward slashes in Windows paths inside JSON, such as `G:/My Drive/PixelBanana-Flow-Inbox`. Remove query strings and fragments from URLs. The downloads folder and inbox must already exist and must not be nested inside each other.

Save the file and run the installer.

```powershell
python .\ports\chatgpt\configure.py "$HOME\pixelbanana.local.json" "$HOME\PixelBanana-0.1.0"
```

Register the generated `pixelbanana` folder as a personal skill in ChatGPT. Keep the configuration file and generated folder private. The installer creates a launcher, leaves Windows startup settings unchanged, and refuses to overwrite an existing destination.

### 4. Start the Bridge

> **Privacy** — The Bridge can copy existing PNG, WebP, and JPEG files with names beginning with `PixelBanana-`. Use a dedicated download folder to avoid transferring unrelated images. The original files stay on your PC.

Skip this step if the Bridge is already running. Otherwise, start it with the launcher.

```powershell
python "$HOME\PixelBanana-0.1.0\start.py"
```

When you see `Watching` and `Copying only`, leave the terminal open and try the [quick start](#quick-start). Press Ctrl+C to stop a Bridge you started manually.

<details>
<summary>Run the Bridge directly without the launcher</summary>

Adjust both paths to match your PC. Run only one Bridge for the same pair of folders.

```powershell
$downloads = Join-Path $HOME "Downloads"
$inbox = "G:\My Drive\PixelBanana-Flow-Inbox"
python .\ports\chatgpt\bridge\bridge.py --source "$downloads" --inbox "$inbox" --prefix "PixelBanana-"
```

</details>

## Experimental canvas transfer

For a fresh canvas, create an `Outbox` subfolder inside the private Drive inbox. Wait for desktop sync, then set `outbox_url` to the subfolder’s web URL before running setup. This route requires Drive write access and a browser connection that can select files from the synced desktop path.

We uploaded a prepared canvas to Drive and verified that the downloaded copy matched the original byte for byte. **Automatic attachment in Flow remains unverified.** The 16×16, 64×64, and 128×128 workflows require this step. See the [Flow workflow](ports/chatgpt/pixelbanana/references/flow-backend.md) for details.

## Test results

We generated both icons on one machine using an existing Flow reference.

| Icon | Horizontal grid alignment | Vertical grid alignment | Retries |
|---|---:|---:|---:|
| Emerald treasure chest | 98.6% | 100% | 0 |
| Violet potion | 100% | 100% | 1 |

The first potion was 34 cells tall. Its cork was clipped even though the grid aligned correctly. Version 0.1.0 checks the original frame geometry in `info.json` before accepting the PNG. When we replayed that result, the check detected 14 cells outside the target. The corrected potion and the full-width chest both passed.

### Run the offline tests

```powershell
python -m unittest discover -s ports/chatgpt/bridge -v
```

All 10 tests passed during development. They cover setup, file filtering, duplicate handling, collision filenames, download integrity, clipping, and synthetic grid reconstruction at 16, 32, 64, and 128 pixels. The tests make no requests to Flow or Drive.

We have not verified installation on a second PC or animation generation through Flow. The desktop used for live testing had a separately installed Bridge. Its executable and startup settings have not been compared with the bundled source.

## Troubleshooting

| Symptom | What to check |
|---|---|
| Generation does not start | Check the Chrome connection, Flow sign-in, editor URL, selected model, and displayed credit cost. |
| The inbox stays empty after download | Check the filename prefix, Chrome’s actual download folder, the Bridge’s `Copied` log, and Drive sync status. |
| No matching result appears within 120 seconds | Verify the inbox URL and job ID. Do not substitute the most recent file. |
| The sprite passes the grid check but looks cropped | Inspect the preview and request a smaller drawing. For example, “Redraw the entire bottle, including the cork and outline, within the center 26×26 cells.” |

## Credits and license

[pkid9212](https://github.com/pkid9212/pixelbanana-skills) created the original Claude Code and Gemini browser workflow, checkerboard canvases, grid reconstruction, palette cleanup, and animation tools. This port adapts that work for ChatGPT and adds the Google Flow workflow, Drive Bridge, job matching, and additional validation. Development included assistance from ChatGPT and Codex.

This community port is independently maintained and does not imply endorsement by the original author.

[Upstream revision](https://github.com/pkid9212/pixelbanana-skills/tree/acab8217c0d7454c0efe533ebc512aebda4132c2) · [MIT license](LICENSE) · Copyright (c) 2026 pkid9212
