# Resonance itch.io demo refresh, 27 December 2026

**Update (27 December 2026, v44 ZIP ready to upload; site at cache v43):** `docs/launch/itch-store-2026-12-27/resonance-demo-v44.zip` (957,576 B, SHA-256 `2635572b44f346a0cf69538a41189f8e5eb122a674f94415c2370015d2761bad`) holds the v43 site build. Not uploaded yet: the live itch page still plays upload `22019105` (v41, with the 20 px cut strip at the top). Upload steps and checks are in section 10.

**Update (27 December 2026, v41 upload live; site at cache v43):** Dave uploaded `resonance-demo-v41.zip` to itch.io and deleted the v40 upload. Checked on 27 December 2026: the live page embeds upload `22019105` (`https://html-classic.itch.zone/html/22019105/index.html?v=1798367497`); the frame `index.html` is 323,851 B with `landFramedStart` and the hero lead; the frame `sw.js` is 3,127 B with cache `resonance-offline-v41`; uploads `22018540` and `22014181` are gone. The live site demo is now cache `resonance-offline-v42`: tapping `ARCHITECT` or `2 PLAYERS` keeps the pickers and the first Attune cards in view (new section 8). No new ZIP this turn: build v42 is the first build after the v41 ZIP and the fix is small, so the itch page keeps v41 until a change worth telling a player about lands or the third build. Build v43 (new section 9) is the second build after the ZIP: the framed demo now opens on a clean block edge, and the itch embed keeps v41 for now.

**Update (27 December 2026, upload live):** Dave uploaded `resonance-demo-v36.zip` to itch.io, set it to play in the browser, removed the old v22 upload and saved. Checked on 27 December 2026: the live page embeds upload `22014181` (`https://html-classic.itch.zone/html/22014181/index.html?v=1798359049`, HTTP 200, `index.html` 321,460 B, 6 `result-comic` hits, comic shop line present); embed `sw.js` is 3,127 B with cache `resonance-offline-v36`. The steps under "Dave must do" are done. Devlog 3 draft about these changes: `docs/launch/devlog-3-2026-12-27.md`.

**Status:** file ready to upload by hand. Nothing was uploaded to itch.io or changed on the itch page, the site or the repo by this sheet. `PAYMENT_URL` stays empty. No price or paid file changed.

**Short version for Dave:** the live itch page already shows the new 27 December cover and six phone screenshots. Its embedded browser demo is still the 25 December build (cache v22). Upload `resonance-demo-v36.zip` from `docs/launch/itch-store-2026-12-27/` to the itch.io project to bring the embedded demo up to the live site demo (cache v36).

## What the live itch page shows now (checked 27 December 2026)

- Page: https://mizeandmagic.itch.io/resonance-free-demo (HTTP 200).
- Cover: the original image from the page is 1260 x 1000, 1,073,525 B, the same bytes as `docs/launch-shots/resonance-itch-cover-1260x1000.png`.
- Screenshots: the page has six, 780 x 1688, the same sizes as the six phone screenshots in `docs/launch-shots/` (for example 395,116 B and 689,951 B match shot 05 and shot 04).
- Embedded HTML5 demo: still built from 25 December `resonance-demo-v22.zip`. The hosted file `https://html-classic.itch.zone/html/21918151/index.html` is 266,650 B and its `sw.js` has cache `resonance-offline-v22` (3,006 B) with no comic shop line. The live site demo is cache v36 (`play.html` 321,373 B).

## 1. New HTML5 demo ZIP

| File | Files | Bytes | SHA-256 |
| --- | --- | --- | --- |
| `docs/launch/itch-store-2026-12-27/resonance-demo-v36.zip` | 41 | 956,655 | `8b8c730ca28b31ee7f92e226bc9dc1e79f6c8ba5a1d43204478dcd1e815e1328` |
| `docs/launch/itch-store-2026-12-27/SHA256SUMS` | 1 line | 89 | `c787407f3c46ce23d01f0335b7caae3b66bda18416dcbe1206808bfa3836a11d` |

Download the ZIP from GitHub: `https://github.com/beli7393/resonance-play/raw/main/docs/launch/itch-store-2026-12-27/resonance-demo-v36.zip`

- `index.html` at the root is the live `play.html` byte for byte: 321,373 B, SHA-256 `098ab3e56b40108b28f7d9d4351641b1c6dd5734861ff53671a8bfc55f0bcca0`, cache v36.
- Same 41-file set and layout as the 25 December `resonance-demo-v22.zip`: the 36 files in the `sw.js` CORE list, `sw.js` itself, `art/card-pulse-180.webp`, `art/card-tune-180.webp`, `resonance-share-1200x630.jpg` and `resonance-itch-cover-630x500.jpg`. No docs, no QA files, no paid file, no other page.
- Zip-only patch: the page name `play.html` is changed to `index.html` in `sw.js` (4 places, 3,123 B to 3,127 B) and in `manifest.webmanifest` (2 places, 924 B). The `sw.js` root branch stays network first with a cached `index.html` fallback. No other byte differs from the live files.
- Newer than v22: the loss path, hot seat fixes, daily replay state, home frame opening at the game, share image fix, the phone review fixes (pacing, handoff, tap targets, contrast, guide, share preview fold, Packs fold, invite card, restart confirm, sound off by default, hand card marks, result footer labels) and the eBay comic shop line at the end of the result panel. Every change is listed in `HOSTING.md`.

## 2. Cover and screenshots (`docs/launch-shots/`)

These seven files are the page art. The live itch page already uses them as of 27 December 2026.

| File | Size | Bytes | SHA-256 |
| --- | --- | --- | --- |
| `resonance-itch-cover-1260x1000.png` | 1260 x 1000 PNG | 1,073,525 | `64196dba8a477015db69713380aff91e798049f6ac8eb8ff2dbe7a0a20d76cbf` |
| `resonance-phone-01-attune-780x1688.png` | 780 x 1688 PNG | 603,762 | `00202bb2859b2ea4a9b1e9f6c17fc6edfe73952fa3251cd378907e292a3cb161` |
| `resonance-phone-02-play-hand-780x1688.png` | 780 x 1688 PNG | 581,137 | `19cb7da62cbc54e35f9b26850f1afc945671dc08992efe005decbc2dc864e8bb` |
| `resonance-phone-03-buy-and-end-780x1688.png` | 780 x 1688 PNG | 585,225 | `54ad97d98545d98cc040fb28384b9a4b4f3265cf97c97c6bdb927dbdf7be9e8f` |
| `resonance-phone-04-round-5-story-780x1688.png` | 780 x 1688 PNG | 689,951 | `ec4e8a4c11554987108918f2153351f6b0e4ccdf32be164aee4ff32073c0af61` |
| `resonance-phone-05-result-win-780x1688.png` | 780 x 1688 PNG | 395,116 | `4469f3d067a84a4195ec8d5717d93155510624a6bf16ca929f5b6cfc21c72b5d` |
| `resonance-phone-06-share-and-next-780x1688.png` | 780 x 1688 PNG | 360,280 | `23a4a9ca62942071abf9d26f13bfac25883fc7d0894235b2230e2dacf5acf70d` |

Alt text for the image fields:

- Cover: `Resonance itch cover on a navy starfield: RESONANCE, Seal the vault. Survive the wave., co-op deck-builder 1 to 4 players, Free 7-turn browser demo, 45-60 min, PDFs from $9 (CREW, ARCHITECT, BROADCAST), and two real phone screens from the free browser demo: Round 5 with the story panel The wave hits the hull, and the win result You held the line.`
- Screenshot 1: `Free Resonance browser demo on a phone, Round 1: Attune. Step row with Attune active, Harmony 0 of 70, Dissonance 0 of 9, Signal 0, first turn guide tip 1 of 4 Play a card, guided pick Attune Signal and Attune Harmony, and a hand of four cards: Pulse, Tune, Tune, Pulse, above the Play hand button.`
- Screenshot 2: `Round 1: Play your hand. Step row with Play cards active, the Attuned to Signal note, the first turn guide, the hand Pulse, Tune, Tune, Pulse, the gold Play hand button, and the top of The Array with the guided buy Calm Waters.`
- Screenshot 3: `Round 1: Buy, then end the round. Harmony 4 of 70, Signal 4, chips +4 Harmony, +4 Signal and 4 cards played, the Why line, compact first turn guide bar Tip 2 of 4, the hand played note, The Array with Calm Waters, Master Clock, Low Tide and Final Note, and the button Buy Calm Waters for 4 Signal, end round.`
- Screenshot 4: `Round 5 of the Resonance demo: Harmony 31 of 70, Dissonance 4 of 9, compact guide bar Tip 4 of 4 End your turn, the story panel Demo story, After round 4: The wave hits the hull, Attune Signal and Attune Harmony choices, a hand of Pulse, Thruster Burn and two Tune cards, Play hand, and The Array with Filter Hum and Master Clock.`
- Screenshot 5: `Win result: Demo complete, Solo win. You held the line. Harmony reached 70 on round 7 before Dissonance reached 9. Daily starter mission 6 of 12, 26 Dec 2026: Hold the Line, PASSED. Final score 3 of 9, New best, Harmony 70 of 70, Dissonance at win 6 of 9, Rounds 7, Station cards bought 6, and the top of the Share your result box.`
- Screenshot 6: `End of the Resonance result screen: Share your result box with its share line, Copy result, Share result, Share on Bluesky, Copy Discord text, Download square image and Preview share image, then Play ARCHITECT, Play again, the quick-start PDF link, folds for Order full game, Launch updates, Packs from $9 and Invite a friend, and the line Comics from the same shop: Mize&Magic sells comics on eBay.`

## 3. Upload steps for Dave (itch.io)

1. Sign in to itch.io and open https://mizeandmagic.itch.io/resonance-free-demo. Choose Edit game, then Uploads.
2. Download `resonance-demo-v36.zip` with the GitHub raw link above and check its SHA-256 against `8b8c730ca28b31ee7f92e226bc9dc1e79f6c8ba5a1d43204478dcd1e815e1328` (optional: `sha256sum -c SHA256SUMS`).
3. Upload the ZIP as an HTML5 file and tick "This file will be played in the browser". Keep the embed size at 1280 x 720, or fullscreen as now.
4. Open the embedded demo on the itch page and play 7 guided turns. The end screen must show the win result and, as its last line, `Comics from the same shop: Mize&Magic sells comics on eBay`. That line is not in the old v22 build, so it proves the new ZIP is live.
5. After the new upload works, remove the old HTML5 upload (v22) if itch lists both. Save the game.
6. Cover and screenshots: already on the page as of 27 December 2026. Nothing to change.

## 4. Checks (ZIP extracted in a subfolder, `index.html` at the root)

- `zipfile.testzip()` and `unzip -t`: no errors. 41 files. Every entry compared byte for byte to the live repo files: `index.html` equals `play.html`; `sw.js` and `manifest.webmanifest` equal the live files with only `play.html` changed to `index.html`; all other 38 files are identical. All 26 local asset references in `index.html` are in the ZIP.
- Headless Chromium, desktop 1280 x 720 and phone 390 x 844 at 2x, fresh contexts, local server:
  - Title and page heading load; Unbounded and Instrument Sans load; Sound starts `Sound off` with 0 audio requests; the comic line is hidden while the demo runs.
  - Service worker scope `/resonance-demo/`, cache `resonance-offline-v36`, 36 entries including `index.html`.
  - Full guided solo CREW run on desktop and on phone ending in the win: `You held the line.`, Harmony 70 / 70, Dissonance 6 / 9, Rounds 7, Station cards bought 6, score 3 / 9, share line filled, share preview image generated (1,206,938 characters), comic line as the last block of the result panel with `href="https://www.ebay.com/usr/mizemagic"`, `target="_blank"`, `rel="noopener"`.
  - 0 external requests, 0 failed requests, 0 console errors, 0 page errors (desktop 23 requests, phone 20).
  - Offline: reload serves the game from the cache (service worker controller true, Round 1: Attune), and the directory URL `/resonance-demo/` also loads from the cache offline.
  - Phone: `scrollWidth` 390 at load and at the win result (no sideways scroll). The comic line is 11 px, visible, 324 px wide, 16 px high.
- Screenshots: `live/qa/itch-demo-v36-phone-round1.png` (phone Round 1: Attune at the game shell) and `live/qa/itch-demo-v36-phone-result.png` (phone win result top). Both viewed.
- Not tested: the upload inside itch.io itself (needs Dave's account), real phones, Safari and iOS.

## 5. Files in this job

- New: `docs/launch/itch-store-2026-12-27/resonance-demo-v36.zip`, `docs/launch/itch-store-2026-12-27/SHA256SUMS`, `docs/launch/itch-store-2026-12-27.md`.
- Updated: `docs/launch/itch-store-2026-12-25.md` (update note at the top), `docs/launch/itch-page.md` (update note at the top), `HOSTING.md`.
- Unchanged: `play.html`, `sw.js`, `README.md`, `payment-config.js` (`PAYMENT_URL = ""`), all prices and all paid files. No change to the itch page itself.

Full QA report: `live/qa/itch-demo-v36-2026-12-27.md` (workspace, not deployed).

## 6. v40 refresh (27 December 2026)

| File | Files | Bytes | SHA-256 |
| --- | --- | --- | --- |
| `docs/launch/itch-store-2026-12-27/resonance-demo-v40.zip` | 41 | 956,971 | `948804421ab0c6545bcdf92e1981ddbc07208ede2c71882f5b3f0366b77838fa` |
| `docs/launch/itch-store-2026-12-27/SHA256SUMS` | 2 lines | 178 | `1dd849a8725f9a7bc095fa1b4407369239c1760c921a03787dd4366ddde44249` |

Download: `https://github.com/beli7393/resonance-play/raw/main/docs/launch/itch-store-2026-12-27/resonance-demo-v40.zip`

- Built like v36: same 41-file set, sorted names, timestamp 27 December 2026 00:00:00, file mode 0644. The builder first rebuilt the v36 ZIP byte for byte from the v36 entries (SHA-256 `8b8c730ca28b31ee7f92e226bc9dc1e79f6c8ba5a1d43204478dcd1e815e1328`, equal to the original), then built v40 from the live files.
- `index.html` at the root is the live `play.html` byte for byte: 323,013 B, SHA-256 `9cbc17794e8f3c26b945e07b3a43b56ba18cc7d5d4e9cfddad5986e3a9d653ac`.
- Zip-only patch: `play.html` changed to `index.html` in `sw.js` (4 places, 3,123 B to 3,127 B, cache `resonance-offline-v40`) and in `manifest.webmanifest` (2 places, 922 B to 924 B). The other 38 files equal the live files.
- New since v36: the hero lead and edition badge name solo or 2 players; `Start the demo` lands on the pickers; the `revealPickerTop()` fold fix keeps the Attune cards in view at 320 x 700 (545 to 690 px) and 844 x 390 landscape (288 to 380 px); cache v37 to v40.
- Checks (ZIP extracted in a subfolder, local server, headless Chromium):
  - `zipfile.testzip()`: no errors. 41 files. Every entry compared byte for byte with the live repo files; only the three zip-patched entries differ from the repo file names, as above.
  - Desktop 1280 x 720 and phone 390 x 844 at 2x: service worker controller true, scope `/resonance-demo/`, cache `resonance-offline-v40` with 36 entries including `index.html` and no `play.html`.
  - Full guided solo CREW run on desktop and phone ends in the win: `You held the line.`, Harmony 70 / 70, Dissonance at win 6 / 9, Rounds 7, Station cards bought 6, score 3 / 9.
  - 0 external requests, 0 failed requests, 0 console errors, 0 page errors (desktop 23 requests, phone 20).
  - Offline reload serves the game from the cache (controller true, `Round 1: Attune`). Phone `scrollWidth` 390 at the win result (no sideways scroll).
  - After `Start the demo` on phone 390 x 844: pickers 12 to 202 px, Attune cards 680 to 811 px. Inside the ZIP at 320 x 700: Attune cards 545 to 690 px (in view). At 844 x 390: Attune cards 288 to 380 px (in view). 0 errors, no sideways scroll.
- Not tested: the upload inside itch.io itself (needs Dave's account), real phones, Safari and iOS.
- Upload steps: upload `resonance-demo-v40.zip` from `docs/launch/itch-store-2026-12-27/` as an HTML5 file, tick "This file will be played in the browser", remove the v36 upload if itch lists both, save. Check the embedded demo shows the hero lead `solo or 2 players on one device` and, after `Start the demo`, the `Choose family` and `Choose players` pickers above `Round 1: Attune`.

Full QA report: `live/qa/itch-v40-2026-12-27.md` (workspace, not deployed).

## 7. v41 refresh (27 December 2026)

| File | Files | Bytes | SHA-256 |
| --- | --- | --- | --- |
| `docs/launch/itch-store-2026-12-27/resonance-demo-v41.zip` | 41 | 957,168 | `da056e986d356065f3a45c694800d85c1b587220e66ddbe3c3c8e869e10fee92` |
| `docs/launch/itch-store-2026-12-27/SHA256SUMS` | 3 lines | 267 | `fa85604221e3b5ff51b6fb9fbac8144a7bbc8ac489adfa2735c4942eabde09f2` |

Download: `https://github.com/beli7393/resonance-play/raw/main/docs/launch/itch-store-2026-12-27/resonance-demo-v41.zip`

- Built like v40: same 41-file set, sorted names, timestamp 27 December 2026 00:00:00, file mode 0644. The builder first rebuilt the v36 ZIP byte for byte from the v36 entries, then built v41 from the live files.
- `index.html` at the root is the live `play.html` byte for byte: 323,764 B, SHA-256 `fef14e43205198d8e4f7334d1cf21ea3a85d6db6050c171ef70ed3219e891a9e`.
- Zip-only patch: `play.html` changed to `index.html` in `sw.js` (4 places, 3,123 B to 3,127 B, cache `resonance-offline-v41`) and in `manifest.webmanifest` (2 places, 922 B to 924 B). The other 38 files equal the live files.
- New since v40: `landFramedStart()` runs once on load when the page sits in a frame (the home page `Play right here` box and the itch.io embed) and calls `revealPickerTop()`. The frame now opens on the pickers and the first Attune cards instead of the game shell top.
- Checks (ZIP extracted in a subfolder, local server, headless Chromium):
  - `zipfile.testzip()`: no errors. 41 files. Every entry compared byte for byte with the live files; only the two zip-patched entries differ from the repo file names, as above.
  - Unframed desktop 1280 x 720 and phone 390 x 844 at 2x: service worker controller true, cache `resonance-offline-v41` with 36 entries including `index.html` and no `play.html`. Full guided solo CREW run on both ends in the win: `You held the line.`, Harmony 70 / 70, Dissonance at win 6 / 9, Rounds 7, Station cards bought 6. Offline reload serves the game from the cache. 0 external requests, 0 failed requests, 0 console errors, 0 page errors.
  - Framed 640 x 360 (the itch.io embed size): lands at scroll 308 px; Attune cards 242 to 350 px in view (550 to 658 px at the shell top before), guide 180 to 232, Round 1 heading 132 to 151, card key 73 to 122, turn steps 20 to 64. One full turn works: `Play your hand`, `Buy, then end the round`, `Round 2: Attune`.
  - Framed 1280 x 720: lands at scroll 86 px; pickers 12 to 144 px, Attune cards 577 to 682 px (before: 663 to 768 px, bottom 48 px below the 720 px frame). Framed 900 x 506: Attune cards 393 to 496 px in view.
  - Home page frame (real `index.html`, `Load the demo here`): 1280 x 900 desktop, frame 1096 x 700: pickers 12 to 144 px, Attune cards 574 to 679 px (before: 660 to 765 px, bottom cut). Phone 390 x 844, frame 338 x 589: Attune cards 434 to 579 px (before: 812 to 957 px). Phone 360 x 640, frame 308 x 478: Attune cards 307 to 468 px (before: 862 to 1023 px). 0 errors, no sideways scroll.
  - Unframed start landing unchanged at 390 x 844 (pickers 12 to 202 px, Attune cards 680 to 811 px), 360 x 800, 320 x 700, 844 x 390, 375 x 667, 768 x 1024 and 1280 x 900.
- Not tested: the upload inside itch.io itself (needs Dave's account), real phones, Safari and iOS.
- Upload steps: to bring the itch frame to the same start, upload `resonance-demo-v41.zip` from `docs/launch/itch-store-2026-12-27/` as an HTML5 file, tick "This file will be played in the browser", remove the v40 upload if itch lists both, save.

QA report: `live/qa/framed-start-2026-12-27.md` (workspace, not deployed).

## 8. After the v41 upload: cache v42 on the site, no new ZIP (27 December 2026)

- itch.io live: upload `22019105`, frame `index.html` equals the v41 ZIP `index.html` plus itch's `htmlgame.js` tag (323,851 B), frame `sw.js` 3,127 B with cache `resonance-offline-v41`. Uploads `22018540` and `22014181` are gone.
- Site change (cache `resonance-offline-v42`): `selectFamily()` and `selectMode()` in `play.html` now call `revealPickerTop()` after the reset and the focus. Before, at 390 x 844 tapping `ARCHITECT` left the Attune cards 763 to 895 (bottom 51 px below the fold), at 375 x 667 tapping `2 PLAYERS` left them 572 to 701 (bottom 34 px below) and at 320 x 700 tapping `2 PLAYERS` left them 588 to 734 (bottom 34 px below). After: 390 x 844 cards 699 to 830 after `ARCHITECT` and 698 to 830 after `2 PLAYERS`; 375 x 667 cards 528 to 657 after both; 320 x 700 cards 544 to 690 and 545 to 690; 360 x 800 cards 661 to 790; 1280 x 900 unchanged at 650 to 755. Start landing unchanged at every size. In the framed 640 x 360 demo, picking `2 PLAYERS` from the pickers now lands on the Attune cards (243 to 350) and the hot seat turn runs to `Player 2 · Turn 2: Attune`.
- No new ZIP this turn. ZIP batches: v41 ZIP shipped with build v41. Build v42 is build 1 of 3 after it, and the picker fix is small (not a "tell a player" change). Next ZIP when a tellable change lands, or at the third build (v44) at the latest.
- QA report: `live/qa/picker-keep-attune-2026-12-27.md` (workspace, not deployed).

## 9. After the v42 picker fix: cache v43 on the site, framed demo opens on a clean block edge (27 December 2026)

- itch.io live (checked 27 December 2026, same as section 8): upload `22019105`, frame `index.html` 323,851 B with `landFramedStart`, frame `sw.js` 3,127 B with cache `resonance-offline-v41`. On a real render of the live itch page at 1280 x 900 (frame 640 x 360) the demo lands at scroll 308 px: the bottom 20 px of the status bar are cut at the top edge and show the clipped word fragment `Array.` above the turn steps. It is a cosmetic blemish; the Attune cards 242 to 350 are in view and the demo plays.
- Site change (cache `resonance-offline-v43`): `landFramedStart()` in `play.html` now calls a new `tidyFramedTop()`. It walks the stacked blocks (`.shell-top`, `#family-picker`, `#mode-picker`, `.hud`, `#turn-steps`, `#card-key`, `.phase-head`, `#first-turn-guide`, `#attune-grid`). If the first block on screen is cut at the top edge, the page scrolls on so the next block starts at the top, but only when the bottom of the Attune cards still fits in the frame. A block that already starts at the top, such as the sticky turn steps at 308 x 478, is left alone.
- Framed landings after the change (headless Chromium, iframe wrappers, 15 sizes): 640 x 360 scroll 328 px, turn steps 0 to 44, card key 53 to 102, Round 1 heading 110 to 152, guide 160 to 212, Attune cards 222 to 330; 338 x 589 scroll 402 px, status bar 0 to 126, cards 410 to 555; 308 x 478 unchanged (sticky turn steps 0 to 43, cards 307 to 468); 1280 x 720 and 1096 x 700 scroll 98 px, pickers 0 to 132, cards 565 to 670 and 562 to 667; 1440 x 800 same as 1280 x 720; 1024 x 600 and 375 x 620 status bar at 0; 800 x 450 and 900 x 506 turn steps at 0, cards 320 to 412 and 369 to 472; 720 x 405 and 844 x 390 card key at 0, cards 261 to 368 and 245 to 337; 1000 x 650 and 1366 x 657 player picker at 0, cards 513 to 616 and 503 to 608; 412 x 732 player picker at 0, cards 585 to 716.
- At every one of the 15 sizes no block is cut at the top edge, the Attune cards are in view, there is no sideways scroll and there are no console or page errors. One round of real taps in each size runs to Round 2 with the cards in view. Unframed Start landing unchanged at 390 x 844 (1772), 360 x 800 (1828), 320 x 700 (2009), 844 x 390 (1338), 375 x 667 (1839), 768 x 1024 (1467) and 1280 x 900 (1440).
- Picker taps and the 2 player hot seat in the framed 640 x 360 and 338 x 589 wrappers still work: `2 PLAYERS` lands with the Attune cards 243 to 350 and 433 to 579, the handoff button shows, and the next turn runs to `Player 2 · Turn 2: Attune`.
- Correction to section 8: uploads `22018540` (v40, 323,100 B) and `22014181` (v36, 321,460 B) still answer HTTP 200 at their `html-classic.itch.zone` URLs on 27 December 2026. The live page embeds only `22019105`; the word "gone" in section 8 was wrong.
- No new ZIP this turn. ZIP batches: v41 ZIP shipped with build v41. Build v42 was build 1 of 3, build v43 is build 2 of 3. This fix is polish and not a "tell a player" change, so itch keeps v41 (with the 20 px strip) until the next ZIP, at the third build (v44) or sooner if a tellable change lands. That ZIP will bring the itch embed to cache v43.
- Not tested: the upload inside itch.io itself (needs Dave's account), real phones, Safari and iOS.
- QA report: `live/qa/framed-clean-top-2026-12-27.md` (workspace, not deployed).

## 10. Itch demo ZIP v44 with the v43 build (27 December 2026)

- File: `docs/launch/itch-store-2026-12-27/resonance-demo-v44.zip`, 957,576 B, SHA-256 `2635572b44f346a0cf69538a41189f8e5eb122a674f94415c2370015d2761bad`. Download: https://github.com/beli7393/resonance-play/raw/main/docs/launch/itch-store-2026-12-27/resonance-demo-v44.zip (Pages copy: https://beli7393.github.io/resonance-play/docs/launch/itch-store-2026-12-27/resonance-demo-v44.zip).
- 41 files, the same names and order as v41. `zipfile.testzip()` returns None. Every entry equals the live file at commit `131f5410ef3387c569213ed1e4741a9ebb27f96e` byte for byte (40 entries checked), except `index.html`, `sw.js` and `manifest.webmanifest` which follow the zip patch rule below. Differs from v41 in 2 entries only: `index.html` (325,528 B, the live `play.html` at cache v43, SHA-256 `612a5e6336119ab57c3327f4b9395b57d9b5d95272ecabba2ac008079c9358ae`) and `sw.js` (3,127 B: live `sw.js` with `play.html` changed to `index.html` in 4 places, cache `resonance-offline-v43`). `manifest.webmanifest` (924 B, 2 places) is unchanged from v41. `SHA256SUMS` in the ZIP folder now lists v36, v40, v41 and v44.
- Served from a local static server and played in headless Chromium from the extracted ZIP: desktop 1280 x 720 and phone 390 x 844 both full guided solo wins (`You held the line.`, Harmony 70 / 70, Dissonance at win 6 / 9, Rounds 7, Station cards bought 6), service worker controller true, cache `resonance-offline-v43` with 36 entries including `index.html` and no `play.html`, offline reload serves the game from the cache, 0 external requests, 0 failed requests, 0 console errors, 0 page errors. 320 x 700 and 844 x 390: Attune cards in view, no sideways scroll, 0 errors. Framed 640 x 360 wrapper: scroll 328 px, turn steps 0 to 44, guide 160 to 212, Attune cards 222 to 330, no block cut at the top edge.
- What changes on itch after the upload: the embed starts on the turn steps bar with no cut strip (v41 showed the bottom 20 px of the status bar with the clipped `Array.` fragment). It also picks up what landed since v41: the pickers keep the Attune cards in view after ARCHITECT or 2 PLAYERS (v42) and the framed start tidy (v43).
- Upload by Dave (needs the itch account): itch.io, the Resonance project, Edit, upload `resonance-demo-v44.zip` as an HTML5 file, tick "This file will be played in the browser", remove the old demo upload if itch lists both, save. Then check the page: the frame URL should change from upload `22019105` to the new upload id, frame `sw.js` 3,127 B with cache `resonance-offline-v43`, and the frame `index.html` should read about 325,615 B (zip `index.html` 325,528 B plus itch's `htmlgame.js` tag, as with v41).
- Not tested: the upload inside itch.io itself. Live itch check on 27 December 2026 (before the upload): page 200, embeds upload `22019105` (`index.html?v=1798367497`), frame `index.html` 323,851 B with 3 `landFramedStart` hits and no `tidyFramedTop`, frame `sw.js` 3,127 B cache `resonance-offline-v41`, frame 640 x 360 at scroll 308 with the 20 px cut strip and Attune cards 242 to 350.

## 11. Live after Dave's uploads: v44 embed and 15-PDF starter pack (27 December 2026)

- Live itch page checked 27 December 2026: page 200. The embed now plays upload `22022101` (`index.html?v=1798371728`). Frame `index.html` is 325,615 B, SHA-256 `5c338da8c43988139c2e302ab3162116a2108d31890e2b85d5af36e487e0848e` (zip `index.html` 325,528 B plus itch's `htmlgame.js` tag), with 3 `landFramedStart` hits and 2 `tidyFramedTop` hits. Frame `sw.js` is 3,127 B, SHA-256 `7795b223e96fbd6fcd7743c5956868d1e84ee20ace127c9161703f0d25ff790a`, cache `resonance-offline-v43`. The old upload `22019105` (v41) no longer shows on the page but still answers 200 when opened by direct URL, the same as `22018540` and `22014181`.
- Live itch page render at 1280 x 720 in headless Chromium: the frame (640 x 360) opens at scroll 328 px, phase `Round 1: Attune`, first-turn guide 160 to 212, Attune cards 222 to 330, same as the tested v44 ZIP. No cut strip at the top edge; screenshot `live/qa/itch-live-desktop-2026-12-27.png` (workspace).
- Live itch page text (checked 27 December 2026): the Full description says `15 free pdfs` once and `First 10 Minutes` once, and the starter pack line reads `starter pack zip: 15 free pdfs in one download plus a start-here sheet, including a First 10 Minutes teach-along for the free First Signal demo`. The downloads list shows `resonance-free-starter-pack.zip`. The file size on itch was not checked (a download needs an itch session).
- Not checked: the bytes inside the itch upload files, the starter pack download from itch, and play on a real phone or in Safari.
- After this check the site moved to cache `resonance-offline-v44` (section 12 below). Itch plays cache v43, so itch is 1 build behind.

## 12. Site build cache v44 after the v44 upload: free print link in the result next step (27 December 2026)

- `play.html` 326,101 B, SHA-256 `0fbe451c6520c19316606d8f916653f53a1d4bf732afaedab413937848e33c9d`; `sw.js` 3,123 B, SHA-256 `969f3ae69cf2a445e22b94d0e7269cef7e220341dd1b998a1bd991f5c8017d5f`, cache `resonance-offline-v44`. Commit `96edefb89942a25fc22ab5273a65078466670348` (workflow `52104675046`).
- The demo result Next step panel now leads with the free print game (`Print the free First Signal game (5 pages)`, live A4 PDF in a new tab) above `Order the print-and-play game`, and the footer says `Starter pack ZIP (15 PDFs)` and `Free quick-start sheet for the full game (1 page PDF)`.
- The itch embed still plays upload `22022101` (`index.html` 325,615 B, cache `resonance-offline-v43`), so itch is 1 build behind. The next demo ZIP (v45) with this build waits for 3 builds on the site as usual; cut it sooner only if the itch result screen needs the free print link before then.

## 13. Itch demo ZIP v45 with the v44 build (27 December 2026)

- File: `docs/launch/itch-store-2026-12-27/resonance-demo-v45.zip`, 957,776 B, SHA-256 `3a2ada69c26b1e053eb701715d9ec53585bf8b811eb1e744fa5bbc77e85f50a6`. Download: https://github.com/beli7393/resonance-play/raw/main/docs/launch/itch-store-2026-12-27/resonance-demo-v45.zip (Pages copy: https://beli7393.github.io/resonance-play/docs/launch/itch-store-2026-12-27/resonance-demo-v45.zip).
- 41 files, the same names and order as v44. `zipfile.testzip()` returns None. It holds the live v44 build: `index.html` 326,101 B equals live `play.html` (SHA-256 `0fbe451c6520c19316606d8f916653f53a1d4bf732afaedab413937848e33c9d`); `sw.js` 3,127 B with `play.html` changed to `index.html` in 4 places and cache `resonance-offline-v44`; `manifest.webmanifest` 924 B, unchanged from v44. Differs from v44 in 2 entries only (`index.html` 325,528 to 326,101 B, `sw.js` cache v43 to v44); the other 38 entries are byte-equal to v44. `SHA256SUMS` in the ZIP folder now lists v36, v40, v41, v44 and v45.
- Served from a local static server and played in headless Chromium from the extracted ZIP: desktop 1280 x 720 and phone 390 x 844 full guided solo wins (Harmony 70 / 70, Dissonance at win 6 / 9, Rounds 7, Station cards bought 6), service worker controller true, cache `resonance-offline-v44` with 36 entries including `index.html` and no `play.html`, offline reload serves the game from the cache, 0 external requests, 0 failed requests, 0 console errors, 0 page errors. 320 x 700 and 844 x 390: Attune cards in view, no sideways scroll, 0 errors. Framed 640 x 360 wrapper: scroll 328, turn steps 0 to 44, card key 53 to 102, guide 160 to 212, Attune cards 222 to 330, nothing cut. Framed run to the result: `You held the line.`, print link 254 x 61 px (`target="_blank"`, `rel="noopener"`), order link 254 x 46 px with `target="_top"`, fold summary `Next step  Print free or order`, 0 errors. Screenshot `live/qa/zip45-framed-640x360.png`.
- What changes on itch after the upload: the result screen Next step panel leads with the free gold link `Print the free First Signal game (5 pages)` above `Order the print-and-play game`, the phone fold summary reads `Print free or order`, and stale labels are fixed (`Starter pack ZIP (15 PDFs)`, `Free quick-start sheet for the full game (1 page PDF)`).
- Upload by Dave (needs the itch account): itch.io, the Resonance project, Edit, upload `resonance-demo-v45.zip` as an HTML5 file, tick "This file will be played in the browser", remove the old upload (`22022101`, v44 ZIP) if itch lists both, save. Then check the page: a new upload id, frame `index.html` about 326,188 B (zip 326,101 B plus itch's `htmlgame.js` tag), frame `sw.js` 3,127 B with cache `resonance-offline-v44`, frame opens at scroll 328 on the turn steps bar.
- Not tested: the upload inside itch.io itself. Live itch check on 27 December 2026 (before this upload): page 200, embeds upload `22022101` (v44 ZIP, cache `resonance-offline-v43`).
- Not in this ZIP: the `learn.html` free print-and-play box (a site page, not part of the demo build). Report: `live/qa/itch-zip-v45-2026-12-27.md` (workspace).

## 14. Live after Dave's upload: v45 embed with the free print link (27 December 2026)

- Dave uploaded `resonance-demo-v45.zip` as the browser-played file and deleted the v44 upload. Checked 27 December 2026 on https://mizeandmagic.itch.io/resonance-free-demo: page 200; the page embeds one upload, `22023601` (`https://html-classic.itch.zone/html/22023601/index.html?v=1798373571`), and no other `html/` path. Old upload `22022101` is gone from the page; its direct URL still answers 200, as other removed uploads do.
- Frame `index.html`: 326,188 B, SHA-256 `011738dc4fea5c7e85e33060118b5bbcc1723d886e564ff35387d11e16e802a6` (zip v45 `index.html` 326,101 B plus itch's 87 B `htmlgame.js` tag). It holds `Print the free First Signal game`, `next-step-print` in 4 places, `tidyFramedTop` in 2 and `landFramedStart` in 3.
- Frame `sw.js`: 3,127 B, SHA-256 `8ce5e2f4f9e051954cb65313a7d1b0818a042f28e1799b067cbfb92f46cf60f4` (the zip v45 file), cache `resonance-offline-v44`, `index.html` in 4 places, `play.html` in 0.
- Page description: still says 15 free pdfs, First 10 Minutes and the starter pack ZIP (`resonance-free-starter-pack.zip` in 3 links).
- Headless Chromium render of the live page at 1280 x 900: the embed is 640 x 360 and opens at scroll 328 with turn steps 0 to 44, guide 160 to 212, Attune cards 222 to 330, phase `Round 1: Attune`. A guided run inside the embed reached the result: `You held the line.`, kicker `Demo complete · Solo win`, the Next step fold closed with summary `Next step  Print free or order`, print link `Print the free First Signal game (5 pages)` 254 x 61 px with `target="_blank"` and `rel="noopener"`, order link `Order the print-and-play game` 254 x 46 px with `target="_top"`, no sideways scroll, 0 console errors, 0 page errors. Screenshot `live/qa/itch-live-v45-result-2026-12-27.png` (viewed: the fold row `NEXT STEP / Print free or order` shows under the Play again button, above Launch list, Paid packs and Share demo).
- Not tested: the tap on the print link opening the live PDF in a new tab (link attributes and the live PDF 200 only), real phones, Safari or iOS. itch now matches the site build (both cache `resonance-offline-v44`).
- Next ZIP (v46) waits for 3 builds on the site after v44, or sooner only if a change is worth telling a player about.

## 15. Result free print CTA in first view, cache v45, and itch demo ZIP v46 (27 December 2026)

What was wrong: the v44/v45 Next step panel (free print and order) was not in the first result screen on phones or in the itch embed. Measured on live `play.html` before the fix (guided solo run, headless Chromium, 27 December 2026):

- Phone 390 x 844: result title at 112 to 153, Share your result box at 570 to 959, footer buttons at 969 to 1107, Next step fold row at 1117 to 1177 (below the 844 px viewport, fold closed, after the share box). 375 x 667 and 360 x 640 were the same or worse (fold row at 1137 to 1196 and 1135 to 1198).
- Live itch embed 640 x 360 (upload `22023601`): after the guided run the frame scroll is 373 and the Next step fold row is at 875 to 921, about 515 px below the 360 px frame bottom. The player sees the result title, the mission boxes and the top of the score boxes only.
- Desktop 1280 x 720: Next step panel open, top at 867 (147 px below the 720 px viewport). Left as it is: title and score first, open panel right below.

The fix in `play.html` (327,883 B, SHA-256 `1e831f988564b5aff80bc0ec21a417c502a3268f15375420c3c4d74d74af6898`, workspace `public/play.html`):

1. Phone layout (`@media (max-width: 640px)`): the Next step fold is now first after the score summary: `.result-more--next { order: 3; grid-column: 1 / -1; }`; `#share-box` order 4, `.result-foot` order 5 (signup 6, packs 7, invite 8, comic 9 unchanged).
2. New `bringNextStepIntoView()` called right after `scrollResultIntoView()` at the result: when the Next step fold is closed and its row is not fully in the viewport, it opens the fold and scrolls the panel into view (whole fold if it fits, else the gold print button with a margin). Tall layouts (fold open) return at once, so desktop is unchanged.
3. New framed short-viewport CSS (`@media (max-height: 500px)` with `html.is-framed`): inside the opened Next step panel the lines `next-step-played`, `next-step-get` and `next-step-free` are hidden, so the panel fits one 360 px frame.
4. `sw.js` cache name `resonance-offline-v44` to `resonance-offline-v45` (3,123 B, SHA-256 `a55108318cac91e76c479a7cd8960ee7fb786047db6cc261c511a79ff2eee032`); CORE list unchanged.

Measured after the fix (local `public/`, headless Chromium, guided solo win, 27 December 2026):

- Framed 640 x 360 (iframe wrap of play.html, like the itch embed): fold open, fold 6 to 325, summary 8 to 55, gold print button 208 to 254, order button 263 to 309, all inside the frame; 0 console errors. Screenshot `live/qa/fix-framed640-after.png` (viewed).
- Phone 390 x 844: fold closed, Next step row at 568 to 614 (fully in the first screen, above Share your result at 640 to 1030); 0 console errors. Screenshot `live/qa/fix-phone390-after.png` (viewed).
- Phone 360 x 640: fold closed, row at 585 to 632 (in view). Screenshot `live/qa/fix-phone360-after.png` (viewed).
- Desktop 1280 x 720: identical to live before the fix (scroll 1730, result title at 131 to 207, fold at 867 to 1116). Screenshot `live/qa/fix-desk1280-after.png` (viewed).
- Phone landscape 844 x 390: fold was closed with no visible row; now it opens and the print button is in view at 320 to 368.
- Home page frame (`#play-here`): desktop frame 1098 x 702 unchanged; phone frame 340 x 591 shows the closed Next step row at 538 to 584 in view. Screenshots `live/qa/fix-home-frame-desk.png`, `live/qa/fix-home-frame-phone.png` (viewed).

Itch demo ZIP v46: `resonance-demo-v46.zip` (958,213 B, SHA-256 `e70ad91649b65e6fd88f62e232643b4e6c2e3f5548af91a543a8225f1caea34a`), 41 files, same names and order as v45; `index.html` 327,883 B (equals live `play.html`), `sw.js` 3,127 B (cache `resonance-offline-v45`, `index.html` x4, `play.html` x0), manifest unchanged; only `index.html` and `sw.js` differ from v45. Extracted ZIP in an iframe at 640 x 360: same framed result as above; `index.html` at 390 x 844: same phone result. `SHA256SUMS` in the folder now lists v46.

- Not tested: the upload inside itch.io itself (Dave: upload v46 as the HTML5 file, tick "This file will be played in the browser", delete the old upload); real phones, Safari or iOS.

## 16. Demo title screen, first screen on the free demo, cache v46, and itch demo ZIP v47 (27 December 2026)

What changed: the first screen of `play.html` is now a title screen for the free demo. The old hero (eyebrow, `TWO FAMILIES. ONE WATCH.`, lead paragraph, 4 fact chips, the `Start the demo` button, the `See the bundles from $9` button, the card fan, 3 bundle chips, meta links and hero note) is replaced by:

1. One pill: `Free browser demo`.
2. One large `RESONANCE` title in Unbounded 900, sized to fill the width on a phone (42.9 px at 390 x 844, 70.4 px at 640 wide, 112 px on desktop) in white with the blue, purple and magenta stacked shadow.
3. One line: `A 1-4 player co-op deck-builder` in gold.
4. One button: `Play free demo` with the play triangle and the line `7 guided turns · about 60 seconds`. It is the only link or button in the hero.

The hero keeps the starfield overlay, the orbit rings and the `art/panel-vesper-exterior.svg` banner. No new image, font, script or other dependency was added. `public/play.html` went from 327,883 B to 321,290 B (SHA-256 `1bb14268908519ca28d6d757ef819df55b93da557cb351029760afe283b62517`) because the old hero markup and its styles are gone. The `@media (max-width: 380px)` rule that set the title to 30 px is gone too, so the title fills the width at 320 to 380 px.

Play behavior:

- The `Play free demo` link keeps `href="#game"` as the no-script fallback. The page script takes the click, adds `html.demo-started` (hides `.play-hero`) and runs the new `startDemo()`, which lands on the crew and player pickers with the Attune cards in view (`revealPickerTop()`; in a frame also `tidyFramedTop()`).
- The older click handler for `a[href="#game"]` (used by other in-page links) now returns at once for `#play-start-btn`. Before this, it scrolled and moved focus before the title screen hid, and the browser smooth scroll ended at the top of the page.
- In a frame (home page `#play-here` box and itch.io embed) `.play-hero` is no longer hidden on load: the framed demo opens on the title screen at scroll 0 in a compact layout (no header or display bar; hero 640 x 360, title 72.96 px at 640 wide). `landFramedStart()` is removed; Play does the landing.
- `play.html#game` still skips the title screen and opens on the pickers.
- `public/sw.js` cache name `resonance-offline-v45` to `resonance-offline-v46` (3,123 B, SHA-256 `5cf4dd741b6c64549a83011c76dd30d2756db8553a7ac33a8369ae808ede60f8`); CORE list unchanged.

Checks (local `public/`, headless Chromium 161, touch at 390 x 844, 27 December 2026):

- Phone 390 x 844: header 0 to 65, display bar 65 to 134, hero 134 to 844. Pill 388 to 418, title 432 to 471 (Unbounded 900 42.9 px, 334 px wide in a 334 px content box), tagline 485 to 505, button 527 to 590 (334 x 63). 1 control in the hero. No sideways scroll. 0 console errors. Screenshots `live/qa/demo-title-390x844-2026-12-27.png`, `live/qa/demo-title-zip47-390x844-2026-12-27.png` (viewed).
- Title stays on one line with no sideways scroll at 320 x 700 (36 px, 279 px wide in 296 px), 360 x 800 (39.6 px, 306 px wide), 375 x 667 (41.25 px, 320 px wide), 430 x 932 (47.3 px, 364 px wide), 640 x 900 (70.4 px, 545 px wide) and 1024 x 768 / 1280 x 720 (112 px, 865 px wide).
- After Play at 390 x 844: scroll 838, Choose family 12 to 95, Choose players 95 to 201, Attune Signal and Attune Harmony 680 to 811 (in view). Tap Attune Signal: feedback `Attuned to Signal`, phase `Play your hand`, Play hand button visible. 0 console errors. Screenshot `live/qa/demo-started-390x844-2026-12-27.png` (viewed).
- Framed 640 x 360 (iframe wrap of play.html, like the itch embed): hero 0 to 360, title 116 to 182 (72.96 px), tagline 192 to 214, button 228 to 282 (262 x 54), 1 control, scroll 0, no sideways scroll. After Play: scroll 328, turn steps at the top edge, Attune Signal and Attune Harmony 222 to 330. Screenshots `live/qa/demo-title-frame-640x360-2026-12-27.png`, `live/qa/demo-started-frame-640x360-2026-12-27.png`, `live/qa/demo-title-zip47-frame-640x360-2026-12-27.png`, `live/qa/demo-started-zip47-frame-640x360-2026-12-27.png` (viewed).
- Home page frame (`#play-here`): desktop 1098 x 702 and phone 340 x 591 both open on the title screen (desktop title 278 to 357, tagline 367 to 393, button 407 to 461; phone title 249 to 284, tagline 294 to 310, button 324 to 379). Play lands on the game (desktop frame scroll 98, grid 562 to 667; phone frame scroll 402, grid 410 to 555). 0 console errors. Screenshot `live/qa/demo-title-home-frame-2026-12-27.png` (viewed).
- Desktop 1280 x 720: header 0 to 73, display bar 73 to 118, hero 118 to 720; title 322 to 422, tagline 442 to 474, button 502 to 570 (291 x 68). After Play: scroll 721, pickers 40 to 172, grid 605 to 710. Screenshot `live/qa/demo-title-1280x720-2026-12-27.png` (viewed).
- `play.html#game` at 390 x 844 opens on the pickers (scroll 838, picker 12 to 95, grid 680 to 811).
- `tools/check_site.py` 2,021 checks, 0 errors; `tools/test_check_site.py` 43 tests OK (run on the live tree with the new `play.html` and `sw.js`).

Itch demo ZIP v47: `resonance-demo-v47.zip` (957,137 B, SHA-256 `aaad7d4561a73b2bf3649922cfef4f93a406c65754428bfda17bd028106e31e6`), 41 files, same names and order as v46; `index.html` 321,290 B (equals `public/play.html`), `sw.js` 3,127 B (SHA-256 `3adf80c9efae7858acc65b659498687364b07d2dec92adf90f6c069e6265e235`, cache `resonance-offline-v46`, `index.html` x4, `play.html` x0), manifest unchanged; only `index.html` and `sw.js` differ from v46. Checks on the extracted ZIP: `index.html` at 390 x 844 shows the title screen (title 432 to 471, tagline 485 to 505, button 527 to 590), Play lands at picker 12 to 95 and grid 680 to 811, Attune works, service worker cache `resonance-offline-v46`; the 640 x 360 wrap opens on the title screen (title 116 to 182, tagline 192 to 214, button 228 to 282) and Play lands with Attune Signal and Attune Harmony 222 to 330; 0 console errors. `SHA256SUMS` in the folder now lists v47.

- Not tested: the upload inside itch.io itself (Dave: upload v47 as the HTML5 file, tick "This file will be played in the browser", delete the old upload); real phones, Safari or iOS. The live itch page still plays v46 (upload 22027527) until then.

## 17. Picker polish: selected state, keyboard and touch, focus handoff, cache v47, and itch demo ZIP v48 (27 December 2026)

What changed in `public/play.html` (321,290 B to 324,323 B, SHA-256 `ce5b497b0ab759a8874fcfe3f621451dc45ef75bd2f11ef249304bd25c3e8daf`):

1. Selected picker state: each of the four picker buttons (`#pick-crew`, `#pick-architect`, `#pick-solo`, `#pick-duo`) now carries a `<span class="family-picked" aria-hidden="true">Selected</span>` badge. The selected button shows a dark ink card, a gold border with a 2 px gold ring, a gold name and a gold `Selected` pill with a CSS check mark at the top right corner (83 x 18 px). The badge is absolutely positioned, so the picker heights do not change (`Choose family` 83 px and `Choose players` 107 px at 390 x 844). The unselected button stays white. No new image, font, script or other dependency was added. `aria-pressed` stays on the buttons.
2. Title screen Play: `.play-hero .play-start:focus-visible` adds a 4 px white ring and an 8 px gold halo. Play (`#play-start-btn`) works by touch and by Enter. After Play, `startDemo()` now moves focus to the selected picker control with `preventScroll: true` instead of leaving focus on `<body>` when the title screen hides. When the crew picker sits above the fold on a short screen (360 x 640), focus goes to the selected player-count control, which is in view.
3. Picker keyboard: Enter and Space pick the focused button. The arrow keys (Left, Right, Up, Down) now move to the other button in the same picker and select it. After a pick, focus stays on the picked button, including when a switch is cancelled in the confirm prompt. Both pickers keep `role="group"` and `aria-pressed`.
4. High contrast mode: the selected picker gets a `#FFE066` border and the `Selected` pill gets a `#FFE066` fill with black text.
5. `public/sw.js` cache name `resonance-offline-v46` to `resonance-offline-v47` (3,123 B, SHA-256 `854759734983cdca07ef17ec62047d63e3795ab048fdfa46cdd9590375445cee`); the CORE list is unchanged.

Checks (local `public/` and extracted ZIP, headless Chromium 161, 27 December 2026):

- Phone 390 x 844, touch: Play lands at scroll 838 with `Choose family` 12 to 95, `Choose players` 95 to 201 and the Attune cards 680 to 811 (same as v47), focus on `pick-crew`. The CREW badge sits at 36 to 54 and the 1 PLAYER badge at 117 to 135; both clear the names (name top 57 and 138). Tap ARCHITECT: focus `pick-architect`, `aria-pressed` swaps, scroll stays 838. Tap 2 PLAYERS: focus `pick-duo`, Attune cards 699 to 830 (in view). 0 console errors. Screenshots `live/qa/picker-390-after-play-2026-12-27.png`, `live/qa/picker-390-architect-2026-12-27.png`, `live/qa/picker-390-duo-2026-12-27.png` (viewed).
- Keyboard 390 x 844: focus on Play shows the white 4 px ring and the gold halo. Enter lands at scroll 838 with focus on `pick-crew` and a blue 3 px focus ring on the selected card. Space on ARCHITECT selects it and keeps focus. Enter on 2 PLAYERS selects it and keeps focus. Arrow Right from CREW selects ARCHITECT. At 360 x 640, Enter on Play lands with focus on `pick-solo` at scroll 962. At 1280 x 720, Enter lands with focus on `pick-crew` and Arrow Right selects ARCHITECT. Screenshots `live/qa/picker-1280-play-focus-2026-12-27.png`, `live/qa/picker-1280-after-enter-2026-12-27.png`, `live/qa/picker-1280-arrow-architect-2026-12-27.png` (viewed).
- Phone width 360: no sideways scroll at 360 x 640 or 360 x 800 (`scrollWidth` 360), and the `Selected` badge ends at 337 px, inside the 360 px viewport. At 360 x 640 the scroll after Play is the same as v47 (the crew picker above the fold, the player picker and the Attune cards in view). Screenshot `live/qa/picker-360x640-after-play-2026-12-27.png` (viewed).
- Framed 640 x 360: after Play, scroll 328 and Attune Signal and Attune Harmony 222 to 330 (same as v47); focus goes to `pick-solo` because the pickers are above the fold. Screenshot `live/qa/picker-frame640x360-2026-12-27.png` (viewed).
- `tools/check_site.py` 2,021 checks, 0 errors; `tools/test_check_site.py` 43 tests OK.

Itch demo ZIP v48: `resonance-demo-v48.zip` (957,739 B, SHA-256 `6b3803a898f69c31f84c7f64ed362c705c5ac4e4ff98c66d38a4440a85a56794`), 41 files, same names and order as v47; `index.html` 324,323 B (equals `public/play.html`), `sw.js` 3,127 B (SHA-256 `118400ef826f89759ae54b55961c3c6d3cd11b1fabb838c0dd41aa79937b6632`, cache `resonance-offline-v47`, `index.html` x4, `play.html` x0), manifest unchanged; only `index.html` and `sw.js` differ from v47. Extracted ZIP checks: 390 x 844 touch (title screen first, Play to pickers 12 to 201 with focus on `pick-crew`, ARCHITECT and 2 PLAYERS taps keep focus, cache `resonance-offline-v47` with 36 entries, 0 console errors; screenshot `live/qa/picker-zip48-390x844-2026-12-27.png`, viewed); 360 x 640 (no sideways scroll, focus `pick-solo` after Play, 2 PLAYERS keeps focus, 0 errors; screenshot `live/qa/picker-zip48-360x640-2026-12-27.png`, viewed); 640 x 360 frame (scroll 328, Attune cards 222 to 330, 0 errors; screenshot `live/qa/picker-zip48-frame-640x360-2026-12-27.png`, viewed). `SHA256SUMS` in the folder now lists v48. Download the ZIP from GitHub: `https://github.com/beli7393/resonance-play/raw/main/docs/launch/itch-store-2026-12-27/resonance-demo-v48.zip`.

Link check on live files (27 December 2026, before this deploy): the demo page has 25 file links, including the 5 free download files (sampler PDF, First Signal A4 and US Letter PDFs, starter pack ZIP and quick-start PDF) and the scripts, fonts, icons, manifest, share image and art. All 25 returned HTTP 200 with the same SHA-256 as the repo files. The public docs (`HOSTING.md`, `README.md`, `docs/**`, `press/*.txt`) have 72 download file links (64 on the live site and 8 raw GitHub files; the `itch-store-2026-12-25/<file>` row is a folder pattern, not a link). All 72 returned HTTP 200 with the same SHA-256 as the repo files. 0 broken download links. All 18 docs page links, 10 demo page links and the repo link returned HTTP 200. No buyer or wholesale link is public: 0 hits for the 6 private OneDrive links (3 buyer and 3 wholesale), their 12 item IDs and 6 link tokens, and for other cloud-storage file links in every file of the public repo tree and in 19 live site pages and docs. No paid ZIP (CREW, ARCHITECT, BROADCAST) is in the public tree, and `PAYMENT_URL` stays empty. The new raw link to `resonance-demo-v48.zip` in this section was checked live after the deploy (see `HOSTING.md`). External pages that block scripted requests (the eBay shop link on the demo returns 403, as do Reddit, BoardGameGeek, itch.io account pages, PayPal, Ko-fi help and one Google Form link in the docs) are not download links and were not checked in a browser.

- Not tested: the upload inside itch.io itself (Dave: upload v48 as the HTML5 file, tick "This file will be played in the browser", delete the old upload); real phones, Safari or iOS. The live itch page now plays v47 (upload 22044070, frame cache `resonance-offline-v46`) until then.

## 18. How to play panel, cache v48 and itch demo ZIP v49 (28 December 2026)

What changed in `play.html` (324,323 B to 333,094 B, SHA-256 `8a8f8ea9cbf4a9262d54a941ab09820be2c7ee4db4ba2a24fc0bdafd4fd35700`):

- **How to play button on the demo title screen** (`#howto-title-btn`, a ghost button under `Play free demo`) and **on the player-count picker** (`#howto-picker-btn` in the `Choose players` bar, in the label row so the player buttons keep their place).
- **One rules panel** (`#howto-panel`, `role="dialog"`, `aria-modal="false"`, `aria-labelledby="howto-title"`, `tabindex="-1"`): the `Before your first pick` kicker, the `How to play` heading, four numbered rule lines in the demo card look, and one gold `Close` button (`#howto-close`). No new image, font, script or dependency.
- **Four rules, one line each** (checked against the base rulebook):
  1. `Spend Signal to buy cards from the Array row.` (The brief's draft line was `Pick one card each turn from the row.` The rulebook says: `You may buy several cards if you can pay for them.` Signal is what pays, and the demo buys one guided card from the row on rounds 1 to 6.)
  2. `Cards work better together when you play the same band.` (The brief's draft line was `Cards give skills that work together.` The rulebook says: `Cards work better together when you play cards of the same band in the same turn.` Cards give Signal, Harmony, card draw or Dampeners, and same-band cards trigger Resonance and Chain.)
  3. `The crew shares one goal.` (Brief wording. One shared Harmony total; all players win or lose together.)
  4. `Win the mission before the threat reaches the end.` (Brief wording. In the demo and solo rules: win at 70 Harmony before Dissonance reaches 9.)
- No promise about value or rarity anywhere in the panel. The test checks for hype words.
- **Open and close**: tap or click the button, or press Enter or Space on it. Focus moves to `#howto-panel`. `Close`, `Escape` or a click on the dark backdrop hides the panel and returns focus to the button that opened it (`#howto-title-btn` or `#howto-picker-btn`).
- **Traps nothing**: Tab and Shift+Tab move freely out of the panel, the page is not inert and still scrolls, and no body scroll lock is used. If Play starts while the panel is open (a keyboard user who tabs out to Play), `startDemo()` closes the panel so it cannot float over the running demo.
- **Fits 360 x 640 and 390 x 844**: at 390 x 844 the panel is 362 x 405 px (219 to 625), rules 311 to 547, `Close` 326 x 48 px (560 to 608), scrollHeight = clientHeight = 397. At 360 x 640 the panel is 332 x 383 px (129 to 511), `Close` 302 x 48 px (448 to 496), scrollHeight = clientHeight = 375. In a 640 x 360 framed embed (itch.io style) compact styles make the panel 420 x 288 px with no inner scroll. No sideways scroll at 360 or 390.
- **Layout around the new buttons**: at 390 x 844 the title screen has `Play free demo` 340 x 63 (498 to 562) and `How to play` 340 x 48 (571 to 619) inside the hero; after Play the pickers are 12 to 95 and 95 to 214, the picker `How to play` pill is 110 x 34 (102 to 136), and the Attune cards are 693 to 824 (all in view). At 1280 x 720 the desktop `Choose players` bar stays one row (70 px tall, pill 110 x 34). At 360 x 640 the title `How to play` button is 336 x 48 (467 to 515); after Play the `Choose players` top row sits 22 px above the edge (as the label row already did) because the first Attune pick stays in view; scroll up 34 px to reach the picker button.
- **High contrast**: panel and buttons get black, white and `#FFE066` styles.
- `sw.js`: cache `resonance-offline-v47` to `resonance-offline-v48` (3,123 B, SHA-256 `3cec30bc021627d3f00691d4a27fc9df92f3530705cc0ba5fbd22dba66569bc2`). Game balance, cards, goals, turns and scoring are unchanged.

Tests (new, committed: `tools/test_play_howto_panel.py`, 7 browser tests):

- runs `play.html` in headless Chromium at 390 x 844 and 360 x 640 (touch) and 390 x 844 (keyboard) on a local server.
- checks the four rules word for word, one sentence each, no value or rarity words, and that they match the demo data (goal 70, limit 9, four Array cards, Signal buys).
- checks the panel opens from the title button and from the player-count picker button, closes with the one `Close` button, `Escape` and the backdrop, and returns focus to the button that opened it.
- checks it traps nothing: Tab and Shift+Tab leave the panel, focus can move outside, the page still scrolls while open, body and main are not inert or scroll-locked, and Play while open does not leave the panel stuck.
- checks the screen-reader markup: `role="dialog"`, `aria-modal="false"`, `aria-labelledby="howto-title"` with the `How to play` heading, one `Close` button, `aria-haspopup="dialog"` and `aria-controls="howto-panel"` on both openers, and the panel hidden when closed.
- checks fit with no cut-off and no inner scroll at 360 x 640 and 390 x 844 from both openers, and checks the picker fit at 390 x 844 (Attune cards in view).

Test results (28 December 2026):

- `tools/check_site.py`: 2,021 checks, 0 errors.
- `tools/test_check_site.py`: 43 tests OK.
- `tools/test_play_howto_panel.py`: 7 tests OK (workspace, live tree after checkout, and extracted ZIP v49).
- Local Playwright Chromium 161 also checked 1280 x 720 desktop (panel 420 x 387, `Close` 384 x 48, no inner scroll) and a framed 640 x 360 embed (panel 420 x 288, no inner scroll, 0 console errors). Screenshots in `live/qa/` (workspace, viewed): `howto-title-390x844-2026-12-28.png`, `howto-panel-title-390x844-2026-12-28.png`, `howto-picker-390x844-2026-12-28.png`, `howto-panel-picker-390x844-2026-12-28.png`, `howto-panel-picker-360x640-2026-12-28.png`, `howto-panel-title-360x640-2026-12-28.png`, `howto-title-360x640-2026-12-28.png`, `howto-afterplay-360x640-2026-12-28.png`, `howto-title-frame-640x360-2026-12-28.png`, `howto-panel-frame-640x360-2026-12-28.png`, `howto-panel-1280x720-2026-12-28.png`.

Itch demo ZIP v49: `resonance-demo-v49.zip` (959,387 B, SHA-256 `449622322be668e7347013521e6c0e6a2d19779cb0579193cd22468a02f625fb`), 41 files, same names and order as v48; `index.html` 333,094 B (equals `public/play.html`, SHA-256 `8a8f8ea9cbf4a9262d54a941ab09820be2c7ee4db4ba2a24fc0bdafd4fd35700`), `sw.js` 3,127 B (SHA-256 `5bae568d84b043012782883a527e2ff7f00a1a9ed77243c3b44a6518b41c1fa2`, cache `resonance-offline-v48`, `index.html` x4, `play.html` x0), manifest unchanged; only `index.html` and `sw.js` differ from v48. Extracted ZIP: cache `resonance-offline-v48` with 36 entries, panel opens and closes from both places, focus returns to both openers, 0 console errors, and the 7 browser tests pass on the extracted ZIP. `SHA256SUMS` now lists v49. Download: `https://github.com/beli7393/resonance-play/raw/main/docs/launch/itch-store-2026-12-27/resonance-demo-v49.zip`.

- Not tested: the upload inside itch.io itself (Dave: upload v49 as the HTML5 file, tick "This file will be played in the browser", delete the old upload); real phones, Safari or iOS.

## 19. Demo end screen, cache v49 and itch demo ZIP v50 (28 December 2026)

What changed in `play.html` (333,094 B, SHA-256 `8a8f8ea9cbf4a9262d54a941ab09820be2c7ee4db4ba2a24fc0bdafd4fd35700` to 334,322 B, SHA-256 `67c824a521c68cbdcd7133284fcbfca50570b9e761175746711078cfaf0bfb65`):

- **One clear end screen** (`#end-screen`, inside the demo shell, `aria-labelledby="end-title"`), shown when the guided demo mission ends, for a win or a loss, solo or 2 players (hot seat). It keeps the existing look: the same demo card, `result-main` kicker and heading styles, the small wave mark, the same gold primary button and outlined button. The old `#result-panel` markup, share buttons and daily hooks stay in the page for `tools/check_site.py` and old scripts, but the old panel stays hidden, so only one end screen is ever visible. No new image, font, script or dependency. Game rules and balance are unchanged: cards, goals (70 Harmony, 9 Dissonance), turns and scoring are the same.
- **Result in one line**: a kicker (`Demo complete · Solo win`, `Demo over · Solo loss`, `Demo complete · Hot seat win`, `Demo over · Hot seat loss`), a short heading (win: the family `result_title`, `You held the line.` for CREW or `You read the wave.` for ARCHITECT; loss: `The wave hit the ring.`), and one sentence with the numbers:
  - solo win: `You won: Harmony reached 70 before Dissonance reached 9.`
  - solo loss: `You lost: Dissonance reached 9 with Harmony at 31.`
  - hot seat win: `Both players won: Harmony reached 70 before Dissonance reached 9.`
  - hot seat loss: `Both players lost: Dissonance reached 9 with Harmony at 31.`
- **Three short stats** (`<dl id="end-stats">`, three compact cards like the HUD):
  - `Rounds`: rounds played. Solo is the round number at the finish (a full guided solo win is 7). For 2 players it is the turn count divided by 2 and rounded up, so 7 turns show `4` rounds.
  - `Cards bought`: cards bought in this run (`state.bought`; the guided win buys one card on rounds 1 to 6, so `6`).
  - `Harmony reached`: `Harmony / goal`, for example `70 / 70` or `31 / 70`.
- **Controls**: a gold `Play again` button (`#end-play-again`), a text-style `How to play` link (`#end-howto-btn`, a button styled like a link, `aria-haspopup="dialog"`, `aria-controls="howto-panel"`) that opens the same rules panel added in section 18, and an outlined `Copy link` button (`#end-copy-link`). No other control, link or share target sits on the end screen.
- **Copy link**: copies `SHARE_URL`, the demo page URL `https://beli7393.github.io/resonance-play/play.html`, with `navigator.clipboard.writeText`. If the clipboard API is missing or blocked, it falls back to a hidden textarea copy (`legacyCopyText`). On success it shows `Copied` in `#end-copy-note` (`role="status"`, `aria-live="polite"`, 18 px reserved so the card does not jump); the note clears after 4 seconds or when the next run starts. If both copy paths fail it shows `Copy failed`. No social login, no share dialog, no posting, no external call.
- **Play again**: plays the click sound and calls `resetDemo({ focus: true, daily: ... })`. The end screen hides, the Copied note clears, and a fresh run starts at round 1 with Harmony 0 and Dissonance 0. The chosen family and player count stay: solo stays 1 player (round 1, `ROUND`), hot seat stays 2 players (turn 1, `Player 1's turn`, and the pass-device screen still appears after Player 1). Focus lands on `#attune-signal`.
- **Keyboard and screen reader**:
  - When the run ends, focus moves to the heading `#end-title` (`<h2 tabindex="-1">`), with scroll set so the end screen top sits under the header (or at the top in a frame).
  - Tab order: `Play again`, `How to play`, `Copy link`, then the next page control outside the end screen. Focus is not trapped. Enter or Space on each control works.
  - The live region `#status-live` reads the result, the three stats and `Press Play again to play once more.`
  - `How to play` opens the panel with focus on `#howto-panel`. `Escape`, the `Close` button or a backdrop click hides it and returns focus to `#end-howto-btn`. The end screen stays behind the panel and the run stats do not change.
  - `Copy link` shows `Copied` in the polite status note, so a screen reader hears it without moving focus.
- **Fit and layout** (local Playwright Chromium 161, 28 December 2026, fresh context per size, 0 console errors, no sideways scroll):
  - 390 x 844 solo win: end screen 65 to 446 (381 tall), Rounds 7, Cards bought 6, Harmony reached 70 / 70, `Play again` 324 x 52 (309 to 361), `How to play` 86 x 44 (369 to 413), `Copy link` 92 x 44 (369 to 413), note 413 to 431, focus `end-title`.
  - 360 x 640 solo win: end screen 65 to 436 (371 tall, 332 wide), `Play again` 310 x 52 (301 to 353), `How to play` and `Copy link` 361 to 405, note 405 to 423.
  - 360 x 640 solo loss: end screen 65 to 436, kicker `Demo over · Solo loss`, heading `The wave hit the ring.`, Rounds 5, Cards bought 4, Harmony reached 31 / 70.
  - 390 x 844 hot seat win: Rounds 4, Cards bought 6, Harmony reached 70 / 70, kicker `Demo complete · Hot seat win`.
  - 1280 x 720: end screen 73 to 489 (1,176 wide), content column 720 wide centered (280 to 1,000), `Play again` 360 x 54 (337 to 391), `How to play` 89 x 44, `Copy link` 100 x 44, note 447 to 465.
  - 640 x 360 embed frame: end screen 59 to 336; with the `Copied` note 59 to 353; `Play again` 235 to 279, note 325 to 342. Fits with all controls.
  - High contrast: stat cards turn black with yellow values; `Play again` and `Copy link` turn yellow with black text; readable at 390 x 844.
- `sw.js`: cache `resonance-offline-v48` to `resonance-offline-v49` (3,123 B, SHA-256 `1d6ad8d2207d6e520774cf57454b61e73fd5f7f50318ab95c1976a6f989a4284`).

Tests (new, committed: `tools/test_play_end_screen.py`, 7 browser tests, headless Chromium on a local server):

- `test_win_solo_shows_end_screen_and_stats_match_the_run` (390 x 844 touch): guided solo win ends on round 7 with 6 buys and 70 Harmony; the end screen shows the kicker, heading and one-line result; stats equal the HUD round, the clicks counted and the HUD Harmony (`7`, `6`, `70 / 70`); only the three controls are present; no `a` element and no social or share words on the end screen; old share controls stay hidden; focus is on `end-title`; the live region reads the result and stats.
- `test_loss_solo_shows_end_screen_and_stats_match_the_run` (360 x 640 touch): five wrong Attunes lose on round 5 with 4 buys and 31 Harmony; loss kicker, heading and result line; stats `5`, `4`, `31 / 70`; fits 360 x 640 with no cut-off; focus on `end-title`.
- `test_play_again_restarts_solo_with_one_player`: Enter on `Play again` hides the end screen, keeps 1 player (`aria-pressed`), resets round to 1 (`ROUND`), Harmony 0, Dissonance 0, keeps the title screen closed, lands focus on `#attune-signal`, and round 1 plays normally.
- `test_duo_win_end_screen_and_play_again_keeps_two_players` (390 x 844 touch): 7 turns of hot seat play make `Rounds 4`, `Cards bought 6`, `70 / 70`, result `Both players won: ...`; `Play again` keeps 2 players (turn 1, `Player 1's turn`, `TURN`) and the next run still hands off to Player 2.
- `test_how_to_play_link_opens_panel_and_keyboard_order`: Tab from the heading walks `Play again`, `How to play`, `Copy link`, then leaves the end screen; Enter on `How to play` opens the panel with the four rules word for word and focus on `#howto-panel`; `Escape` and `Close` (after Tab to it) hide it, return focus to `#end-howto-btn`, keep the end screen visible and leave the stats unchanged.
- `test_copy_link_copies_demo_url_and_shows_copied` (360 x 640 touch, clipboard granted): touch on `How to play` opens the panel and `Close` returns focus to the link; tap `Copy link` puts exactly `https://beli7393.github.io/resonance-play/play.html` on the clipboard and shows `Copied` inside the viewport with the card still fitting; the note clears by itself within 4 seconds; Enter on `Copy link` copies again; with `navigator.clipboard.writeText` forced to reject, the fallback still shows `Copied`.
- `test_end_screen_fits_in_640x360_embed_frame`: the itch.io style 640 x 360 frame keeps the end screen and the `Copied` note inside the frame.

Test results (28 December 2026):

- `tools/check_site.py`: 2,021 checks, 0 errors.
- `tools/test_check_site.py`: 43 tests OK.
- `tools/test_play_end_screen.py`: 7 tests OK (workspace, live-layout tree, and extracted ZIP v50).
- `tools/test_play_howto_panel.py`: 7 tests OK (workspace, live-layout tree, and extracted ZIP v50).
- Local Playwright checks also covered the blocked-clipboard fallback, the Tab order after the end screen, 1280 x 720, the 640 x 360 frame with the Copied note, and high contrast. Screenshots in `live/qa/` (workspace, viewed): `end-probe-win-390x844.png`, `end-probe-copied-390x844.png`, `end-probe-loss-360x640.png`, `end-probe-duo-390x844.png`, `end-probe-win-360x640.png`, `end-probe-howto-390x844.png`, `end-probe-desktop-1280x720.png`, `end-probe-highcontrast-390x844.png`, `end-probe-frame-640x360.png`, `end-probe-copied-fallback-390x844.png`, `end-probe-frame-copied-640x360.png`.

Itch demo ZIP v50: `resonance-demo-v50.zip` (959,623 B, SHA-256 `a66707d3b6cb3ad25e61dfd058825a855346919d44afefedc1c7f6f0fdc0c79d`), 41 files, same names and order as v49; `index.html` 334,322 B (equals `public/play.html`, SHA-256 `67c824a521c68cbdcd7133284fcbfca50570b9e761175746711078cfaf0bfb65`), `sw.js` 3,127 B (SHA-256 `42e35d6e1632485a92ae5b1de39e76d7f3097a4fc4ae2be829cb63da44236b88`, cache `resonance-offline-v49`, `index.html` x4, `play.html` x0), manifest unchanged from v49 (`id` and `start_url` are `index.html`); only `index.html` and `sw.js` differ from v49. Extracted ZIP: cache `resonance-offline-v49` with 36 entries, solo win played on `index.html` shows the end screen (`7`, `6`, `70 / 70`, focus `end-title`, 0 console errors), and both browser test files pass (7 + 7 tests) on the extracted ZIP. `SHA256SUMS` now lists v50. Download: `https://github.com/beli7393/resonance-play/raw/main/docs/launch/itch-store-2026-12-27/resonance-demo-v50.zip`.

- Not tested: the upload inside itch.io itself (Dave: upload v50 as the HTML5 file, tick "This file will be played in the browser", delete the old upload); real phones, Safari or iOS; screen reader software (markup, focus and live regions were checked in Chromium only).

## 20. Demo sound layer, Sound switch, cache v50 and itch demo ZIP v51 (28 December 2026)

What changed in `play.html` (334,322 B, SHA-256 `67c824a521c68cbdcd7133284fcbfca50570b9e761175746711078cfaf0bfb65` to 334,833 B, SHA-256 `5d0334808bb88453ecad9ff2f6676b70cf31c5855f944f91b7521ae6a2d82dc2`):

- **Sound made in code**: a small `Sound` module (Web Audio API) replaces the old HTMLAudio player. It uses oscillators and one 0.15 s noise buffer built once from `Math.random()`. No audio file, no download, no external script. The 6 old `audio/*` files stay in `public/audio/` because `tools/check_site.py` lists them, but the demo page no longer references them: no `<audio>` element, no audio request, and `sw.js` no longer precaches them. Game rules and balance are unchanged: cards, goals (70 Harmony, 9 Dissonance), turns and scoring are the same.
- **Six short sounds** (all scheduled on the AudioContext clock and stopped at an exact time, so each one ends when scheduled):
  - card pick: triangle wave 700 to 990 Hz, 70 ms. Plays on an Attune card tap (right or wrong tap) and on the guided buy from the Array row.
  - card play: white noise burst through a band-pass filter at 1,500 Hz (Q 1.1), 110 ms. Plays when a hand is played.
  - Harmony gain: sine wave 523.25 to 783.99 Hz (C5 to G5), 140 ms. Plays when playing a hand raises Harmony, before the win or loss check.
  - threat tick: triangle wave 150 to 98 Hz, 135 ms. Plays when a wrong Attune raises Dissonance and when Dissonance ticks up at the end of a round. It replaces the old low tone.
  - win: three triangle notes 659.25, 783.99 and 1046.5 Hz (E5, G5, C6), staggered at 0, 20 and 40 ms; all three stop by 145 ms. Plays once on a won end screen.
  - loss: triangle wave 392 to 196 Hz (G4 to G3), 140 ms. Plays once on a lost end screen.
  - Every sound ends under 150 ms (longest: win at 145 ms). The longest node graph is the win (3 oscillators and 3 gains); play is one noise source, one filter and one gain; the other four are one oscillator and one gain. All connect to a master gain of 0.7. `window.ResonanceSound = { play(name), isOn() }` exposes the layer for the CPU test.
- **Audio starts only after the first tap**: no `AudioContext` exists on page load. The first `pointerdown`, `touchstart`, `keydown` or `click` creates one context and resumes it. A tap on the Sound switch while it is off wakes audio only when it turns sound on. A sound call before the first tap does nothing.
- **Sound switch in the Display settings row** (`#sound-toggle`, in `.a11y-bar`, next to `Reduce motion`, before `High contrast`): a `role="switch"` button labelled `Sound`, with `aria-checked`. It uses the existing `.a11y-switch` look, so the 44 px tap height, the gold checked look and high contrast mode apply without new CSS for the switch. It starts on for a fresh visit (nothing is saved yet). The choice lives in local save under `resonance-demo-sound` as `on` or `off`; a saved `off` is respected on the next visit, and reload keeps the choice. Turning it off mutes every sound and creates no AudioContext; turning it on starts audio, and the next sound plays. Enter and Space toggle the switch. In an embed frame the Display bar stays hidden as before, and Sound stays on by default there.
- **Old HUD sound button removed**: the small `Sound off` button in the top HUD, its `.shell-mute` CSS (including the mobile rule) and the old hidden credit line were removed. `#sound-toggle` is the only sound control on the page. `a11y.js` is unchanged.
- **Fit** (local Playwright Chromium 161, 28 December 2026, 0 console errors, no sideways scroll; rects are top to bottom, then x to x):
  - 390 x 844 touch: settings bar 65 to 186 (390 x 121); switch box 89 to 185; `Reduce motion` 200 x 44 at x 18 to 218 and `Sound` 147 x 44 at x 226 to 372 on row 1 (both 89 to 133); `High contrast` 354 x 44 at x 18 to 372 on row 2 (141 to 185); `Play free demo` 340 x 63 (550 to 614) and `How to play` 340 x 48 (623 to 671) stay in view; scrollWidth 390 of 390.
  - 360 x 640 touch: settings bar 65 to 186 (360 x 121); switch box 89 to 185; `Reduce motion` 185 x 44 at x 18 to 203 and `Sound` 132 x 44 at x 211 to 342 on row 1; `High contrast` 324 x 44 at x 18 to 342 on row 2 (141 to 185); `Play free demo` 336 x 63 (446 to 510) and `How to play` 336 x 48 (519 to 567) stay in view; scrollWidth 360 of 360.
  - 1280 x 720: settings bar 73 to 118; switch box 73 to 117 at x 818 to 1,230; all three switches stay on one row on the right (`Reduce motion` 153 x 44, `Sound` 100 x 44 at x 979 to 1,079, `High contrast` 143 x 44); `Play free demo` 291 x 68 (502 to 570) and `How to play` 131 x 52 (510 to 562).
- `sw.js`: cache `resonance-offline-v49` to `resonance-offline-v50` (2,953 B, SHA-256 `dd5b8bb7d88da817a5c372ebe5c63f282229a4fa26c6451ffc51fecdb8b4ae9b`); CORE now has 30 entries (the 6 `audio/*` entries were removed; `SW_CORE_REQUIRED` in `tools/check_site.py` does not list audio files).

Tests (new, committed: `tools/test_play_sound.py`, 6 browser tests, headless Chromium on a local server, 0 console errors in every test):

- `test_switch_sits_next_to_reduce_motion_on_by_default_and_fits` (390 x 844 and 360 x 640 touch): the switch row sits in the Display bar on the title screen; exactly one `#sound-toggle`; the old HUD sound button and label are gone; the three switches are `motion-toggle`, `sound-toggle`, `contrast-toggle` with labels `Reduce motion`, `Sound`, `High contrast`, all `role="switch"`, each 44 px or taller, inside the row and the viewport, with no overlap; Sound sits right after Reduce motion and starts on while nothing is saved yet; Play free demo and How to play stay in view; no sideways scroll; no AudioContext, sound, `<audio>` element or audio file request before the first tap.
- `test_no_audio_context_before_first_tap_then_starts_after_it`: on touch, a fresh load makes no context; a direct `ResonanceSound.play('pick')` before any tap stays silent and still makes no context; the first tap on `Play free demo` makes exactly one context (state `running`) and plays no sound; the next Attune tap plays one pick sound and the context count stays 1. On keyboard, Enter on `Play free demo` starts the one context, and Enter on Attune plays the pick sound.
- `test_sounds_fire_on_the_right_events_win` (390 x 844 touch, guided solo win): every Attune tap plays exactly one pick (70 ms); every Play hand plays play then Harmony (110 ms, 140 ms) and raises HUD Harmony; every Buy plays pick then threat (70 ms, 135 ms) and raises HUD Dissonance by 1; the winning Play hand plays play, Harmony and win (3 notes, 145 ms); totals 13 pick, 7 play, 7 harmony, 6 threat, 1 win, 0 loss; every sound ends under 150 ms and uses at most 3 oscillators; one AudioContext; no `<audio>` element; no audio file request.
- `test_loss_plays_pick_threat_and_loss_not_win` (360 x 640 touch, solo loss on round 5): each wrong Attune plays pick then threat; the losing wrong Attune plays pick, threat and loss (140 ms); totals 13 pick, 4 play, 4 harmony, 9 threat, 0 win, 1 loss; every sound ends under 150 ms.
- `test_toggle_mutes_all_sounds_and_off_choice_survives_reload`: Enter turns Sound off and saves `off` with no AudioContext; Space turns it on (saves `on`, one context, no sound from the switch); Enter turns it off again; after reload the switch still reads off and a full muted solo win makes no AudioContext and no sound while the end screen still appears; turning Sound on from the end screen starts audio and the next run plays pick on its first Attune tap; after another reload the switch still reads on, makes no context before the first tap, and plays pick after the first tap.
- `test_sound_layer_cpu_and_tiny_node_graph`: one call per sound creates the exact tiny graph (pick, harmony, threat and loss: 1 oscillator and 1 gain; play: 1 noise source, 1 filter and 1 gain; win: 3 oscillators and 3 gains); in-page timing of 40 `ResonanceSound.play(name)` calls per run, best of two runs after warm-up, is under 1 ms per sound for all six sounds; every sound scheduled during the timing loop still ends under 150 ms.

Test results (28 December 2026):

- `tools/check_site.py`: 2,015 checks, 0 errors. The count is 6 lower than section 19 because check_site checks each file in the `sw.js` CORE list and the 6 `audio/*` entries were removed; no check was removed or weakened.
- `tools/test_check_site.py`: 43 tests OK.
- `tools/test_play_sound.py`: 6 tests OK (local live-layout tree and extracted ZIP v51).
- `tools/test_play_end_screen.py`: 7 tests OK (regression, live-layout tree and extracted ZIP v51).
- `tools/test_play_howto_panel.py`: 7 tests OK (regression, live-layout tree and extracted ZIP v51).
- Measured in the page (local Chromium 161, 28 December 2026): a solo win schedules 13 pick, 7 play, 7 harmony, 6 threat and 1 win sound; the longest sound is the win at 145 ms; a solo loss schedules 13 pick, 4 play, 4 harmony, 9 threat and 1 loss; 12 timed runs of 40 `ResonanceSound.play(name)` calls each averaged 0.013 to 0.188 ms per sound (best run per sound 0.013 to 0.05 ms). Before any tap the context count is 0; with Sound off a full run keeps it at 0.
- Screenshots in `live/qa/` (workspace, viewed): `sound-bar-390x844.png`, `sound-bar-360x640.png`.

Itch demo ZIP v51: `resonance-demo-v51.zip` (601,227 B, SHA-256 `76c5279f46f99b34ed8fc70742e919a35c14468dbca4b13d08e08492d89dc094`), 35 files (v50's 41 files minus the 6 `audio/*` files), same names and order as v50; `index.html` 334,833 B (equals `public/play.html`, SHA-256 `5d0334808bb88453ecad9ff2f6676b70cf31c5855f944f91b7521ae6a2d82dc2`), `sw.js` 2,957 B (SHA-256 `e19854be635dcbc82b50cb17083aa0886041c6454494d64dc57ba9a4fd51142c`, cache `resonance-offline-v50`, `index.html` x4, `play.html` x0, 30 CORE entries), manifest unchanged from v50 (`id` and `start_url` are `index.html`); only `index.html` and `sw.js` differ from v50. Extracted ZIP: cache `resonance-offline-v50` with 30 entries (no `audio/` entry), an offline reload on `index.html` boots the demo with Sound on by default, no audio requests, 0 console errors, and all three browser test files pass on the extracted ZIP (6 + 7 + 7 tests). `SHA256SUMS` now lists v51. Download: `https://github.com/beli7393/resonance-play/raw/main/docs/launch/itch-store-2026-12-27/resonance-demo-v51.zip`.

- Not tested: the audio output itself was not heard (headless Chromium runs with `--mute-audio`, so no sound played through speakers or headphones; the tests check the scheduled oscillators, frequencies, start and stop times, mute behavior and node counts on the real AudioContext rather than what a person hears); the upload inside itch.io itself (Dave: upload v51 as the HTML5 file, tick "This file will be played in the browser", delete the old upload); real phones, Safari or iOS; screen reader software (switch markup was checked in Chromium only).

## 21. Guided First game, cache v51 and itch demo ZIP v52 (28 December 2026)

What changed in `play.html` (334,833 B, SHA-256 `5d0334808bb88453ecad9ff2f6676b70cf31c5855f944f91b7521ae6a2d82dc2` to 362,892 B, SHA-256 `7f73cf7e7734d1d092843f9ca88254efd4587bb72509f2badd8d5976020171e3`):

- **First game button on the title screen** (`#first-game-btn`, text `First game`): it sits in a new `.play-hero-more` row directly after `Play free demo` and before `How to play`, so the action order is Play, First game, How to play. On desktop all three buttons share one row and First game sits 14 px right of Play. On phones First game and How to play share one row directly below Play and split the width (164 px each at 390 x 844, 162 px each at 360 x 640), so Play stays the one full-width primary action. It is a gold-outlined ghost button (`.play-first`). When the flag is saved the button carries `hidden` (`[hidden] { display: none !important }` in `site.css`), and How to play grows back to the full 340 / 336 px row.
- **One fixed two-turn encounter** in a new panel `#first-game` (`.demo-shell.first-game`, inside `#game .wrap` before `#demo-shell`; the demo shell is hidden while First game is open and shown again on close). Top bar (`.fg-top`, dark, with the 3 px teal, mint and gold strip): a `First game` pill (`#fg-title`), a tiny 11 px turn counter `#fg-turn` (`Turn 1 of 2`, `Turn 2 of 2`) and `Skip` (`#fg-skip`, 44 px pill). Goal line `#fg-goal`: `Hold Harmony above the threat until the round ends.` Score boxes (`Harmony` and `Dissonance`, with `the threat` under Dissonance), a status note (`#fg-note`), a prompt box (`#fg-step` `Step N of 4`, `#fg-prompt-title`, `#fg-prompt-text`), a hand of real card buttons (`.fg-card`, same look as the demo cards, `FREE` cost), the two Attune buttons (reusing `.attune-btn` looks), `Play hand` (`#fg-play-btn`) and `End round` (`#fg-end-btn`), a `This hand` log (`#fg-log`) and a summary (`#fg-done`). Every prompt is one tap, and focus moves to the next control. A hidden `#fg-live` status line announces each step and nudge.
- **Prompt order**: `Pick a card` (step 1 of 4: tap a hand card; the picked card plays first and gets the gold ring, the other card dims and locks) then `Set Harmony` (step 2: tap `Attune Harmony`; a tap on `Attune Signal` only nudges with a hint, adds no Dissonance and does not advance) then `Play a hand` (step 3: `Play hand` resolves the hand and shows the log) then `Watch the threat` (step 4: `End round` moves Dissonance up 1) then turn 2 repeats the same four prompts, then the summary.
- **Fixed cards, real rules, no balance change**: turn 1 hand is Pulse (`B01`, LOW, +1 Signal) and Tune (`B02`, HIGH, +1 Harmony); turn 2 hand is Tune and Tune. The resolution uses the demo card data and the same rules: Attune Harmony gives the first card +1 Harmony, Resonance gives a second card of the same band +1 Harmony, and Helmsman Afterburner gives the first Low card +1 Signal. Turn 1 gives +2 Harmony and +2 Signal whichever card is picked first. Turn 2 gives +4 Harmony (base, Attune, base, Resonance). Dissonance goes 0 to 1 at the end of turn 1 and 1 to 2 at the end of turn 2. Summary: `First game complete`, `You held Harmony above the threat.`, `Harmony 6, Dissonance 2, after 2 turns.`, one next-step line (`Next: the free demo has 7 rounds and 70 Harmony to reach. Signal buys station cards there.`), then `Play free demo` (`#fg-play-demo`, opens the normal demo through `startDemo(false)` at the pickers, round 1 of 7) and `Back to title` (`#fg-back-title`).
- **Skip and the once-only flag**: `Skip` closes First game, removes `demo-started`, returns to the title and puts focus on `Play free demo`. The flag is local save key `resonance-demo-first-game` = `done`; it is saved as soon as First game opens, so closing, finishing or skipping all hide the offer on the next visit (`#first-game-btn` gets `hidden` on load when the flag is present). A fresh browser or device sees the offer once.
- **Real saves and scores are never touched**: First game keeps its own state in `fg` (turn, step, picked card, Attune, Harmony, Dissonance, log). It never calls `finishDemo`, `daily.writeStreak`, `daily.writeMissionBest` or analytics, never reads or writes the demo `state`, the daily keys `resonance-streak` and `resonance-mission-bests` or the score, and writes only `resonance-demo-first-game`. The normal `Play free demo` path (`#play-start-btn` to `startDemo(false)`) is unchanged, and the old `#result-panel` markup and hooks stay for `tools/check_site.py`.
- **Sound**: First game uses the existing sound layer (`pick` on card pick and Attune, `play` plus `harmony` on Play hand, `threat` on End round, `win` on the summary) and respects the Sound switch. No new sound and no balance change.
- **Fit** (local Playwright Chromium 161, 28 December 2026, 0 console errors, no sideways scroll; rects top to bottom, then x to x):
  - title 390 x 844 touch: `Play free demo` 340 x 63 (550 to 614); `First game` 164 x 48 at x 25 to 189 (623 to 671); `How to play` 164 x 48 at x 201 to 365 (623 to 671); scrollWidth 390 of 390.
  - title 360 x 640 touch: `Play free demo` 336 x 63 (446 to 510); `First game` 162 x 48 at x 12 to 174 (519 to 567); `How to play` 162 x 48 at x 186 to 348 (519 to 567); scrollWidth 360 of 360.
  - title 1280 x 720: `Play free demo` 291 x 68 at x 353 to 644 (502 to 570); `First game` 125 x 52 at x 658 to 783 (510 to 562); `How to play` 131 x 52 at x 797 to 928 (510 to 562).
  - First game 390 x 844 touch (scroll 192): panel 354 x 445 (10 to 455), top bar 12 to 101, turn counter 11 px, goal line 72 to 90 on one line, prompt 196 to 312, hand cards 158 x 85 (349 to 434), Attune cards 159 x 108 (472 to 580), `Play hand` and `End round` 326 x 46 (438 to 484), summary buttons 326 x 50 and 326 x 48 (335 to 385 and 394 to 442).
  - First game 360 x 640 touch (scroll 192): panel 336 x 463 (10 to 473), top bar 12 to 120, goal line wraps to two lines (72 to 109), prompt 214 to 330, hand cards 149 x 85 (368 to 452), Attune cards 150 x 105 (490 to 595), `Play hand` 308 x 46 (477 to 523), `End round` 308 x 46 (460 to 506), summary buttons 308 x 50 and 308 x 48 (336 to 386 and 395 to 443).
  - First game 1280 x 720 (scroll 0): panel 1180 wide (83 to 536), body 720 wide centred, prompt 720 x 104 (276 to 380), hand cards 210 x 90 (420 to 510).
- `sw.js`: cache `resonance-offline-v50` to `resonance-offline-v51` (2,953 B, SHA-256 `8b9bf0ee29515e2c4b1c7b47d801329cd4353fddbaee8464552504898b327810`); CORE unchanged at 30 entries.

Tests (new, committed: `tools/test_play_first_game.py`, 5 browser tests, headless Chromium on a local server, 0 console errors in every test):

- `test_offer_shows_on_fresh_visit_next_to_play` (390 x 844 and 360 x 640 touch, 1280 x 720 click): on a fresh visit `#first-game-btn` shows with text `First game`, the action order is `play-start-btn`, `first-game-btn`, `howto-title-btn`; the button is 44 px or taller, inside the viewport, does not overlap How to play, sits directly below Play on phones (9 px gap) and on the Play row 14 px right of it on desktop; the First game panel starts hidden and the demo shell is unchanged; no sideways scroll; `How to play` still opens from the title and focus returns to it.
- `test_prompt_order_turn_counter_and_goal` (390 x 844 and 360 x 640): the goal line is exactly `Hold Harmony above the threat until the round ends.` at the top of the panel, the turn counter reads `Turn 1 of 2` at 12 px or smaller and sits above the goal; the prompt order is `Pick a card` (step 1 of 4), `Set Harmony` (2), `Play a hand` (3), `Watch the threat` (4), then the same four again on turn 2 (`Turn 2 of 2`); a tap on `Attune Signal` at step 2 keeps the prompt, shows a hint that names Attune Harmony, adds no Dissonance and leaves Attune Harmony tappable; the hand locks after the pick; the log shows `Attune +1 Harmony` and `Afterburner +1 Signal` on turn 1 and `Resonance +1 Harmony` on turn 2; Harmony and Dissonance read 0 / 0, 2 / 0, 2 / 1, 6 / 1 and 6 / 2; the summary shows `First game complete`, `You held Harmony above the threat.`, `Harmony 6, Dissonance 2, after 2 turns.` and both buttons fit and are 44 px or taller; the flag is saved; the demo end screen and result panel never show; demo HUD stays round 1, Harmony 0, Dissonance 0.
- `test_skip_hides_offer_for_good`: Skip returns to the title, hides the offer, saves only `resonance-demo-first-game` = `done`, focuses `Play free demo`; after reload the offer stays hidden and Play still opens the normal pickers at round 1; `Attune Signal` then `Play hand` advances round 1 to the Buy step (0 Dissonance, Harmony above 0); a fresh context offers First game again.
- `test_finish_actions_open_normal_demo_and_title`: after the summary `Play free demo` closes First game, shows the demo shell at the pickers (round 1, Harmony 0, Dissonance 0, CREW solo selected), only the flag is saved, normal round 1 runs from the untouched demo state, and after reload the offer stays hidden; `Back to title` returns to the title with no offer, focus on Play, and only the flag saved.
- `test_first_game_never_changes_real_save_or_score`: with a seeded real save (`resonance-streak` = `{"lastPlayed":"2026-12-27","current":3,"best":5}` and `resonance-mission-bests` = `{"flash-finish":{"score":7,"turns":6}}`), at every step of the guided game and after the summary: the two seeded keys stay byte for byte the same, only `resonance-demo-first-game` is added, the demo HUD, daily texts, daily task and status do not change, the demo shell stays hidden, and the end screen and result panel never show; Back to title and reload keep the seeded save the same.

Test results (28 December 2026):

- `tools/check_site.py`: 2,015 checks, 0 errors (same count as section 20; no check removed or weakened).
- `tools/test_check_site.py`: 43 tests OK.
- `tools/test_play_first_game.py`: 5 tests OK (local live-layout tree and extracted ZIP v52).
- `tools/test_play_sound.py`: 6 tests OK (regression, live-layout tree and extracted ZIP v52).
- `tools/test_play_end_screen.py`: 7 tests OK (regression, live-layout tree and extracted ZIP v52).
- `tools/test_play_howto_panel.py`: 7 tests OK (regression, live-layout tree and extracted ZIP v52).
- Screenshots in `live/qa/` (workspace, viewed): `first-game-live-title-390x844-2026-12-28.png`, `first-game-live-title-360x640-2026-12-28.png`, `first-game-live-open-390x844-2026-12-28.png`, `first-game-live-attune-390x844-2026-12-28.png`, `first-game-live-watch-360x640-2026-12-28.png`, `first-game-live-done-390x844-2026-12-28.png`, `first-game-live-done-360x640-2026-12-28.png`, `first-game-live-returning-390x844-2026-12-28.png`.

Itch demo ZIP v52: `resonance-demo-v52.zip` (606,688 B, SHA-256 `ca808e6e706e50f75207fad4e843977ecf3cc22e8dfaf345f536e312cb31d85d`), 35 files, same names and order as v51; `index.html` 362,892 B (equals `public/play.html`, SHA-256 `7f73cf7e7734d1d092843f9ca88254efd4587bb72509f2badd8d5976020171e3`), `sw.js` 2,957 B (SHA-256 `22c6f11cad3baa09bf919946bf76070ff90894d7f505d3e3c702c7bcffc268ec`, cache `resonance-offline-v51`, `index.html` x4, `play.html` x0, 30 CORE entries), manifest unchanged from v51; only `index.html` and `sw.js` differ from v51. Extracted ZIP: cache `resonance-offline-v51` with 30 entries (no `audio/` entry), an offline reload on `index.html` boots the title, First game runs offline to `Harmony 6, Dissonance 2, after 2 turns.` with only the flag saved, `Play free demo` opens the demo at round 1, an online reload hides the offer, no audio requests, 0 console errors, and all four browser test files pass on the extracted ZIP (5 + 6 + 7 + 7 tests).

- Not tested: the upload inside itch.io itself (Dave: upload v52 as the HTML5 file, tick "This file will be played in the browser", delete the old upload); real phones, Safari or iOS; screen reader software (focus, the live region and the tab order were checked in Chromium only); the audio output itself (headless Chromium runs muted).
