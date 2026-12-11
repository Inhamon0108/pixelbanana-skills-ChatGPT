# Pre-publication review for 0.1.0

Keep this repository private pending owner approval. No release, issue or pull request is required to run the checks.

## Evidence

- Google Flow generated a potion at each of the five documented sizes. Chrome downloaded the fresh canvases for four sizes. The 32-pixel job reused an editor reference.
- Offline replay of the five original downloads matched the five PNGs in this repository pixel for pixel. The reader rejected the clipped 32-pixel attempt and the first 128-pixel attempt with doubled cells. Replay used local fixture listings and did not submit new jobs.
- The installation test creates a blank temporary directory, runs the installer, prepares a canvas with the installed copy and checks a local transfer with the bundled watcher. This does not exercise Windows permissions or cloud sync.

## Remaining checks

- [ ] On a second Windows PC, follow the README from a clean checkout. Check the local configuration and confirm the launcher copies one matching test PNG while leaving unrelated downloads alone.
- [ ] Register the private copy. Test a fresh canvas in download mode, confirm the 0-credit display, then compare the received PNG and the visual result. Record any manual steps. Keep sync mode experimental until tested.
- [ ] Review licenses, samples, repository history and screenshots for private identifiers before making anything public. Do not include this planning file or any private installation in an upstream contribution.
- [ ] Obtain owner approval before contacting the maintainer or publishing. Keep any upstream contribution limited to the agreed scope.

## Suggested message to the maintainer

Hi pkid9212, thank you for sharing PixelBanana’s grid reconstruction and browser workflow. I adapted those tools for ChatGPT using Google Flow and a private Drive folder to retrieve each result by job ID. I tested single icons at five sizes. Would you welcome a separate, optional ChatGPT port with setup instructions and offline tests, or would you prefer that I maintain it independently?
