# The Sealed Letter · Test results

**Passed on 31 December 2026** with Windows, Node 26.15.1, Vite 8.4.6, Python 3.12, Playwright 1.66.1, Pillow 13.0.0 and headless Chrome 159.0.8154.113.

| Check | Evidence |
| --- | --- |
| Unit tests | All 3 tests passed with `npm test`. Confirmed the UTC instant, the last millisecond, ceiling, zero floor, total hours and padding. |
| Production build | `npm run build` succeeded. The initial and letter JavaScript modules are separate. No WebGL engine, external fonts, audio or network service is required. |
| Browser suite | All 19 grouped checks passed. See the [machine-readable result](tests/results.json). No console errors, uncaught exceptions, HTTP errors or third-party requests occurred. |
| Before midnight | In Los Angeles, the production clock showed 49 h 10 min 03 s. At 1 ms before the target it still showed one second. Neither the greeting module nor the illustration was requested. Reload reset to the intact seal. |
| Tap-start rehearsal | The ten-second preview stayed at 10 during an 11-second idle period. The invitation appeared ten seconds after the first tap, even after a round trip to the envelope. Reload reset it to 10. |
| Local-only rehearsal | The built JavaScript contains no simulation parameter, clock module or loopback check. The built site ignored `?qa-seconds=0`. Development rehearsals covered before, at and after the target. |
| Exact midnight | At 17:00 UTC on 31 December 2026 all three numbers reached zero. The invitation replaced the timer. The letter required an explicit press. Moving time back during return kept it sealed. A Bangkok-time test also pressed the main seal at the target. |
| After midnight | Both immediate and 140-day-later visits started sealed and could open. Reloading with the clock returned to before the target restored the gate. |
| Input and focus | Tested mouse, emulated touch, Enter, Space, focus movement and the return arrow. Thirty extra click events during the return produced a single letter. |
| Sealed motion | Both desktop and phone runs measured the original envelope element moving down for 900 ms, the year rising, then the timer and button fading in. Checked the inverse timeline, original center position, a fixed URL, zero scroll offset and one viewport of document height. |
| Opening | Sampled live transform matrices for lift, wax release, flap rotation, extraction, year flip and both panels. Confirmed visible canvas pixels behind the letter, a blurred envelope, clear foreground and canvas cleanup. |
| Reduced motion | Verified full motion on a seal press under both browser settings. Tested the separate Thai motion button, keyboard-only instant transitions and opening, no fireworks after opting out, preference changes during movement, and Escape during the particle show. |
| Letter | Compared the heading, all nine Thai lines including the heart, and “by Lukinn”. Verified that the handwriting fonts loaded. Inspected the single two-cat print and sampled transparency, dark fur, cream fur and blue eyes. |
| Layout | All 14 viewports passed the horizontal bounds, timer, seal size, letter reachability and signature-clearance tests. Short landscape screens can scroll to the bottom of the portrait sheet. |

## Browser evidence

The rose update was checked in Chrome at 320 × 568, 390 × 844, 844 × 390 and 1440 × 900. Both bouquets decoded after the midnight gesture, framing the cats and clearing the signature. The check covered both a fresh page and a countdown using the previous entry script.

Four live Chrome recordings in the QA archive show the two journeys on desktop and emulated phone. The before-midnight clips include the complete reverse. The after-midnight clips start with a fresh seal press and continue through the fireworks to the final still letter. Chrome frame timestamps control playback. The recordings use the existing loopback rehearsal clock. The production gate was tested separately.

The production animated runs used 1440 × 900 with a mouse and 390 × 844 with mobile touch and 2× pixel density. Separate replays held specific animation frames to capture the wax, hinge, pocket, extraction, year flip and unfolding. The live journeys ran without pausing. The screenshot archive also includes the invitation, fireworks, still letter, reduced motion and selected narrow, tablet and landscape views.

| Shape | CSS viewports |
| --- | --- |
| Portrait | 320 × 568, 360 × 640, 375 × 667, 390 × 844, 430 × 932, 768 × 1024 |
| Short landscape | 568 × 320, 844 × 390, 930 × 520 |
| Larger landscape | 1024 × 768, 1280 × 640, 1366 × 768, 1440 × 900, 1920 × 1080 |

Test zones were America/Los_Angeles, Asia/Tokyo and Asia/Bangkok. Browser clocks and visibility events simulated time changes. No OS clock was changed. Physical phone performance, Safari and Firefox remain untested. Reproduce the checks using the [README](README.md).
