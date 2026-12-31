# Short-phone first view: compact HUD on every phone width

Date: 31 December 2026
Base commit: `d2d6732` (30 December 2026, devlog 24, itch page text, First Signal A4 PDF rebuild)
Build: cache `resonance-offline-v56`
Files in this folder: `before-360x640-start.png`, `after-360x640-start.png`, `after-375x667-start.png`, `after-390x844-start.png`, `after-360x640-r1-attuned.png`, `after-frame640x360-start.png` (all 2x PNG), `build-zip56.py` and this report.

## What was open

`live/review-2026-12-30/review.md`, "Still open", item 6: "Short phones (360x640): the pickers scroll off the top when the demo starts, and the HUD is not in compact mode there."

Cause: the compact HUD styles in `play.html` sat inside `@media (max-width: 640px) and (min-height: 700px)`, together with the sticky (pinned) rules. Phones under 700 px tall therefore got the full 127 px HUD: labels with their hint words, the "Earn it, then spend it at the Array." note line, and 20 px numbers. At 360 x 640 the extra 61 px pushed the Attune grid down, so `revealPickerTop()` scrolled 30 px more to keep both Attune cards whole, which cut the "CHOOSE FAMILY" label off the top edge and left the hand header below the fold.

## The change

One CSS split in `play.html`. No HTML, JavaScript, rules, copy or balance change.

- `@media (max-width: 640px)`: the compact HUD look now applies on every phone width (padding `8px 13px 9px`, gap 10 px, 2 px ink borders, 10.5 px labels with the hint words hidden, 19 px numbers, note line hidden, 6 px meter and pips).
- `@media (max-width: 640px) and (min-height: 700px)`: only the pinned rules stay here (`position: sticky` with `top`, the handoff and after-round-1 top values, and the steps bar top at `calc(66px + var(--safe-top))`).

So on phones under 700 px tall the HUD is compact but stays in the page flow (not pinned), as it was before; on phones 700 px tall or more nothing changes. Desktop and tablet (over 640 px wide) keep the full HUD with its note line.

`sw.js`: cache `resonance-offline-v55` to `resonance-offline-v56`. Same 32 files.

## Numbers (CSS px from the top of the screen, Chromium 161 headless)

### 360 x 640, first view after tapping Play free demo

| Element | Before | After |
| --- | --- | --- |
| `CHOOSE FAMILY` label top | cut (picker top -18, bottom 65) | 12 (picker 12 to 95, whole) |
| Choose players picker | 65 to 184 | 95 to 214 |
| HUD | 184 to 311 (127 px tall, note line shown, static) | 214 to 281 (66 px tall, note line hidden, static) |
| Turn steps (sticky) | 311 to 354 | 281 to 324 |
| Round 1 heading | 365 to 429 | 335 to 399 |
| First turn guide (one-line bar) | 439 to 491 | 409 to 461 |
| Attune cards | 501 to 630 | 471 to 600 (whole, 40 px above the bottom edge) |
| Your hand header | 644 (below the fold) | 614 (on screen; first card row starts under it) |
| Sideways scroll | none | none |

After Attune Signal at 360 x 640: Play hand 472 to 518 (on screen, under the step bar at 0 to 43). After Play hand: Buy 543 to 598 (on screen). Round 2 Attune: one-line guide 253 to 298, Attune cards 312 to 441, hand header 455. End screen: kicker 16 to 39, title 45 to 91, Play again 236 to 288.

### 375 x 667 (iPhone SE 2 and 3), first view after Play

Picker 12 to 95, players 95 to 215, HUD 215 to 281 (66 px, static), steps 281 to 324, heading 335 to 400, guide 410 to 462, Attune cards 472 to 601 (whole), hand header 615 (on screen). After Attune: Play hand 585 to 631. After Play hand: Buy 596 to 651.

### 390 x 844 (tall phone), unchanged

Picker 12 to 94, players 94 to 214, HUD 214 to 281 (66 px, sticky), steps 281 to 325, heading 337 to 401, full guide 411 to 587, Attune cards 599 to 731, hand header 745. After Attune: HUD pinned 0 to 66, steps pinned 66 to 110, Play hand 779 to 825. Every value equals the 30 December review numbers.

### Safe areas at 360 x 640 (47 px top, 34 px bottom, set with `--safe-top` / `--safe-bottom`)

First view: picker label top 8, Attune cards 467 to 596 (above the 606 home-bar line), hand header 610. After Attune: step bar pins at 47, Play hand 519 to 565 (above 606). After Play hand: Buy 535 to 590 (above 606).

### Frame 640 x 360 (itch embed and home page box)

`is-framed` is true. The frame HUD is now compact too (66 px, static) because the phone width rule no longer needs 700 px of height. First view: HUD 0 to 66, steps 66 to 109, heading 119 to 161, guide 169 to 221, Attune cards 231 to 339 (whole), hand header 353. After Attune: Play hand 289 to 335. After Play hand: Buy 298 to 344. End screen 59 to 336 (existing test still passes).

### 320 x 568 (smallest phones)

The HUD is now compact (66 px) and the Attune cards still fit whole (412 to 558). The pickers are still scrolled mostly above the top edge to keep both Attune cards on screen, as before. This size is outside the project's 360 x 640 and 390 x 844 targets; no further change.

### Wide screens, unchanged

768 x 1024: HUD 102 px, note line shown, static. 1280 x 720: HUD 95 px, note line shown, static.

## Checks run (31 December 2026)

- `python3 tools/check_site.py`: 2,050 checks, 0 errors, ALL CHECKS PASSED.
- `python3 tools/test_check_site.py`: 46 tests OK.
- Browser tests (Playwright Chromium 161 headless shell; WebKit is not installed in this VM):
  - `tools/test_play_first_game.py`: 5 tests OK
  - `tools/test_play_second_game.py`: 6 tests OK
  - `tools/test_play_end_screen.py`: 7 tests OK
  - `tools/test_play_howto_panel.py`: 7 tests OK
  - `tools/test_play_sound.py`: 7 tests OK
  - `tools/test_play_ios.py`: 6 tests OK
  - new `tools/test_play_short_phone.py`: 6 tests OK (first view at 360 x 640 and 375 x 667, round 1 and 2 flow and end screen at 360 x 640, safe-area insets at 360 x 640, pinned compact HUD at 390 x 844, full HUD at 768 x 1024 and 1280 x 720, framed 640 x 360)
  - 44 browser tests in total, all OK.
- Extracted `dist/resonance-demo-v56.zip`: `tools/test_play_short_phone.py` 6 tests OK (index.html copied to play.html for the test server, as in earlier ZIP checks).
- Capture runs at 320 x 568, 360 x 640, 375 x 667, 390 x 844, 360 x 640 and 390 x 844 with safe-area insets, 640 x 360 frame, 768 x 1024 and 1280 x 720: every run reached the win end screen, 0 console errors, 0 page errors.
- Not checked: WebKit or Safari (not installed here), real phones, the live GitHub Pages copy after the push, the upload inside itch.io itself.

## Files changed

- `play.html`: 389,572 to 389,789 B (+217 B). gzip -9: 81,533 to 81,616 B (+83 B). SHA-256 `380e4bccf7c96e27ba3e26321ae12eb82c8c6b87771235b1e83dd41f6fa8cccc`.
- `sw.js`: 2,994 B, cache `resonance-offline-v56`, SHA-256 `0afd3c166ac40a5919e5ec53513b4bd010aa3caa9d9f6ab5be79f72074884f05`.
- `tools/test_play_short_phone.py`: new, 6 tests.
- `dist/resonance-demo-v56.zip`: 629,736 B, SHA-256 `fdf11f21ee2fa5d749e08a5214e07ad6059ea19dac2ee9a4dd2578c2eb7c2dd7`, 37 files, same names and order as v55; only `index.html` and `sw.js` differ. Not uploaded: Dave uploads it as the HTML5 file, ticks "This file will be played in the browser", deletes the old upload, saves.
- `README.md`, `HOSTING.md`, `docs/launch/itch-page.md`, `live/review-2026-12-30/review.md`: dated note for this pass. No change to the itch page text, no devlog post, no price, no paid file, no `PAYMENT_URL`.

## Still open from the 30 December review

Items 2 (buy phase hand header "Your hand, 4 cards" above "Hand played: 4 cards played."), 4 ("How to play" pill in the gap between the picker rows) and 5 (share block below the tutorial done state) are unchanged.
