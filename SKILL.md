---
name: sealed-letter
description: Maintain the Bangkok 2027 sealed letter and verify the time gate and paper animation locally.
---

# Maintaining The Sealed Letter

## Preserve the promise

- Keep the original timestamp with its explicit +07:00 offset. Use total hours and round the last partial second upward. Avoid persisted unlock flags.
- Check time before opening, after raising the envelope and after fetching the greeting. Keep the recipient's gesture mandatory. Neither the message nor the cats should be loaded while locked.
- Leave simulation behind both the Vite development flag and loopback hostname guard. Verify built JavaScript and a pre-midnight production visit with the QA parameter supplied. Check that pressing the seal plays the full timeline on either browser motion setting. Verify the explicit reduced-motion option and Escape separately.

## Paper and ink

Work from [PLAN.md](PLAN.md). Keep the first screen quiet. Adjust SVG clips, shadows and the illustration at the envelope's actual size. The stamp and grain are rendered offline as described in the [artwork notes](artwork/README.md). Rebuild them only when changing their sources.

The front and back faces of the envelope share an edge at the top. Mirror the reverse of the flap across its vertical centerline so the long edge stays attached. Keep the folded paper behind the pocket until it clears the rim. Keep the background filters on the envelope layers. Remove the temporary animations after settling to preserve crisp ink.

Keep the three folds aligned with the text groups. Verify Thai tones and ascenders near both creases. Preserve the signature’s clear space and exactly two cats. On short screens ensure the entire sheet can be reached by normal scrolling.

## Verification

Use the commands in [README.md](README.md). Run unit tests, rebuild, start both local servers, run Playwright and inspect the screenshots. Check the wax, flap, year turn, two folds, particle position and final typography. Test keyboard input and changing reduced motion during the animation. Refresh the handoff files and three separate local archives after a release.
