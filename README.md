# The Sealed Letter · New Year 2027

[Open the letter on GitHub Pages](https://zerokungyt.github.io/sealed-letter-2027/)

A silent Thai New Year letter. Tap the red wax or focus it and press Enter or Space. Before Bangkok midnight, the sealed envelope slides down over 900 ms to uncover the gold year. The timer and circular arrow fade in. The arrow runs the same motion in reverse, all within one viewport. When the timer expires, tap the invitation or the envelope seal to open the letter.

A seal press plays the full animation. On devices that request reduced motion, choose **ลดการเคลื่อนไหว** before tapping to skip movement and fireworks. **เปิดภาพเคลื่อนไหว** restores the full sequence. Pressing Escape during the animation also skips it. The next visit starts fresh.

## Preview

| Address | Clock |
| --- | --- |
| [Built site](http://127.0.0.1:4173/) | Actual device time, Bangkok target |
| [Ten-second rehearsal](http://127.0.0.1:5173/?qa-seconds=10) | The clock waits for the first seal press, then runs for ten seconds. Returning to the envelope keeps the timer running. Refresh to reset. |
| [Midnight rehearsal](http://127.0.0.1:5173/?qa-seconds=0) | Tap the seal to play the full reveal |
| [After midnight](http://127.0.0.1:5173/?qa-seconds=-60) | Begins one minute past the target |

Refresh to start over. The development simulation runs only when Vite is in development mode on a loopback hostname. The production build has no simulation code. The optional parameter accepts signed whole seconds remaining, up to eight digits. An omitted or invalid value uses device time.

## Run

Use Node 22.12 or later and npm. From a clean checkout run `npm ci`, then `npm run dev`. For the production preview, run `npm test`, `npm run build` and `npm run preview` in another terminal. On Windows, `npm.cmd` also works. The original package identifier, npm scripts, relative Vite base and loopback ports remain in place. Use Ctrl+C to stop a server.

## Release

1. Build with `npm ci` and `npm run build`. Serve the contents of `dist/` or the extracted site ZIP at the root or a subdirectory of the static host.
2. Keep `index.html`, `assets/` and `licenses/` together. Serve HTML, JavaScript, CSS, WOFF2 and WebP over HTTPS with their correct MIME types. Revalidate HTML and keep the previous hashed assets available for visitors with an open page. The greeting module is loaded on demand.
3. Verify the seal, fonts and countdown on the intended origin. Keep development servers and private QA screenshots off the published site.

The public repository uses `main` for source and the root of `gh-pages` for the tested static build. Update the Pages branch with the contents of `dist/` and an empty `.nojekyll` after verifying each build. Changing only `main` does not deploy the site.

## Time and privacy

The target is **1 January 2027 at 00:00:00 in Asia/Bangkok**, equivalent to 31 December 2026 at 17:00:00 UTC. Timer values come from the absolute difference, rounded up to a whole second and clamped at zero. Hours are cumulative. A new visit always starts sealed. No unlock state is saved. The browser rechecks time on focus, visibility changes, page restoration and opening.

This static site relies on the device clock. Changing time zones leaves the instant intact. An inaccurate or deliberately advanced device clock can affect availability. The UI delays loading the message and art until a valid gesture. Anyone with the build files can still inspect them. Confidential, server-enforced release would require a trusted service.

## Browser verification

Run both servers as described above. Use Python 3.12 and installed Chrome, then run the following from the repository root.

```sh
python -m pip install -r tests/requirements.txt
python tests/browser.py
```

To use Playwright's bundled Chromium, install it with `python -m playwright install chromium` and set `CHROME_CHANNEL` to the empty string. The script writes screenshots and a run log under `.qa/letter/`. It changes only test-browser time. To capture the two real-time rehearsals on desktop and emulated phone, install `imageio-ffmpeg==0.8.2` alongside the test requirements and run `python tests/record.py`. The four silent MP4s go to `.qa/letter/`. See [TEST_RESULTS.md](TEST_RESULTS.md) for coverage and [tests/results.json](tests/results.json) for the saved run.

## Artwork and code

| Files | Responsibility |
| --- | --- |
| `src/clock.js`, `src/qa-clock.js` | Time calculations and isolated rehearsal |
| `index.html`, `src/style.css` | SVG paper cuts, wax button, keyboard controls, typography and folded sheet |
| `src/main.js`, `src/transition.js`, `src/reveal.js`, `src/fireworks.js` | Time gate, reversible envelope slide, synchronized CSS folds and short-lived canvas |
| `src/outlines.js`, `src/year.js` | Original year shapes, layered SVG bevels and final-digit turn |
| `src/letter.js`, `src/cats.webp`, `src/roses.svg` | Thai text, English signature and two cats flanked by red rose bouquets |
| `artwork/` | Original stamp artwork, offline lighting and paper generator, illustration provenance |

The seal is a relief rendered from an original SVG sprig. The cotton texture and seal are precomputed for phone performance. With the browser test dependencies installed, `python artwork/render.py` regenerates both WebPs locally. The [artwork notes](artwork/README.md) include the final image-generation prompt for the cats. No image of a complete envelope is used.

All fonts are bundled locally with SIL Open Font License notices for [Charm](public/licenses/charm.txt), [Pinyon Script](public/licenses/pinyon-script.txt), [Mrs Saint Delafield](public/licenses/mrs-saint-delafield.txt), [Cormorant Garamond](public/licenses/cormorant-garamond.txt) and [Noto Serif Thai](public/licenses/noto-serif-thai.txt).

Other handoff files include [GOAL.md](GOAL.md), [PLAN.md](PLAN.md), [SKILL.md](SKILL.md) and [CHECKPOINT.md](CHECKPOINT.md).
