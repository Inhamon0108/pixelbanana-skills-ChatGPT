# Changelog

## 0.1.0

This community port builds on [pkid9212’s PixelBanana Skills](https://github.com/pkid9212/pixelbanana-skills/tree/acab8217c0d7454c0efe533ebc512aebda4132c2). The upstream project supplies the grid templates, pixel reader, palette processing and animation tools.

- Prepare single icons at 16, 32, 64, 128 and 256 pixels per side. Reuse an existing reference only at 32 pixels.
- Transfer a fresh canvas through a private Drive Outbox and Chrome. Match the downloaded result to a unique job and exclude incomplete or duplicate files.
- Validate the original download, reconstruct the PNG and check alignment, transparency and pre-crop bounds with one completion command.
- Preserve blue-violet highlights on 128-pixel Flow icons during background removal and edge cleanup.
- Check local setup, generate a private installation and run offline tests without Flow credentials.

See the [five-size comparison and test notes](README.md#potion-comparison) for live results and limits. The workflow requires a connected browser and Drive. No standalone MCP server is included.
