# The Sealed Letter · Release checkpoint

**31 December 2026 · Production build and browser review**

## Original site

The original local workspace started with an uncommitted Vite project on `master`. This checkpoint belongs to the local history. The public repository starts with the completed letter. The complete original source, lockfile, handoff files and test suite were committed locally before the redesign as `ec4546e056690225fc3e8902d429c742fcf19ee2`. To inspect the old site without replacing work, use `git show ec4546e:README.md` or export a copy with `git archive -o release/original-checkpoint.zip ec4546e`. The earlier Midnight Cinema release archives remain in place.

## New build

The envelope replaces the skyline and dashboard. A CSS hinge, SVG cuts, original embossed wax artwork and a timed three-panel sheet replace the WebGL scene. The original numeral paths still form the countdown year and the small 2026 to 2027 turn on the folded letter. The final illustration is part of the signed page. The reference photograph was unavailable in this workspace and chat, so the folds and seal follow the written brief.

The timestamp, loopback preview ports, Vite relative build base and static deployment workflow remain intact. The rehearsal clock is stripped from production. The browser opens only on an eligible press and fetches the greeting module at that point. The static build trusts device time and does not provide server-side secrecy.

## Handoff

- [README](README.md) contains the preview links, build steps, local clock and deployment instructions.
- [Test results](TEST_RESULTS.md) include the scope and limits of browser verification.
- [Artwork notes](artwork/README.md) record the original wax relief and generated illustration.
- The local release directory holds separate `Sealed-Letter-2027-v2` site, source and QA ZIPs. The v2 transition keeps the original seal, envelope and letter artwork. Its live MP4 recordings are in the QA ZIP. The previous archives remain available. The site ZIP contains the deployable files at its root. The QA archive includes the open greeting.

The public delivery uses [Zerokungyt/sealed-letter-2027](https://github.com/Zerokungyt/sealed-letter-2027) and [GitHub Pages](https://zerokungyt.github.io/sealed-letter-2027/). The `gh-pages` branch serves the tested build. The previews and archives mentioned above are local artifacts from earlier iterations.
