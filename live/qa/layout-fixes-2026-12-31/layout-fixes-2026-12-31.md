# Layout fixes: buy hand header, How to play pill, tutorial done share block, starter pack ZIP

Date: 31 December 2026
Base commit: `f01d8fa` (31 December 2026, short-phone compact HUD, cache v56)
Build: cache `resonance-offline-v57`
Files in this folder: `before-*.png` and `after-*.png` shots (2x PNG, Chromium 161 headless): first view, round 1 Buy phase and First game done at 360 x 640, 375 x 667 and 390 x 844, plus the first view at 1280 x 720 and 768 x 1024 (and `after-1280x720-tut-done.png`). `build-starter-pack.py` rebuilds the starter pack ZIP, `build-zip57.py` rebuilds the demo ZIP, and this report.

## What was open

`live/review-2026-12-30/review.md`, "Still open":

- Item 2: "Buy phase hand header: `Your hand, 4 cards` sits above `Hand played: 4 cards played.` on phones. Rename or hide the header in the buy phase."
- Item 4: "`How to play` pill sits in the gap between the Choose family and Choose players rows. It works but looks parked in the wrong row."
- Item 5: "The share block follows the tutorial done state directly and competes with `Play the demo`."

Plus the starter pack ZIP: `resonance-free-starter-pack.zip` still held the old First Signal A4 PDF (169,273 B, SHA-256 `0547fb79…`) instead of the rebuilt one (169,811 B, SHA-256 `b01f4023403e6bd126510fd040831aebeb159c951bb03dc4b969fae17a129173`).

## The changes

All in `play.html` unless noted. No rules, balance, copy or price change.

1. Buy phase hand header. In `renderPhase`, the buy branch now sets the hand zone header to `Played this turn` and the chip to the number of cards played (`state.events.length` + `card` / `cards`). The Attune, Play cards and handoff phases keep `Your hand` and the hand count. Round 2 Attune resets the header.
2. How to play pill. The pill moves out of `#mode-picker` into its own `.picker-help` row between the two pickers, inside a new `.picker-setup` wrapper (family picker, help row, players picker in that order).
   - Phones (up to 640 px wide): the help row is a centered row between the pickers with a dashed rule either side (`::before` / `::after`), padding `4px 13px 0`, pill 102 x 34 px centered on the screen. Picker padding is trimmed so the first view grows only 12 px (family bar `10px 13px 0` to `8px 13px 0` with row-gap 6 px, mode bar `7px 13px 10px` to `4px 13px 8px`).
   - Wide screens (`@media (min-width: 900px)`): `.picker-setup` is a three-column grid (`1fr auto 1fr`, column-gap 14 px, padding `12px 20px 0`): family picker on the left, pill in the middle, players picker on the right, both pickers the same width with the pill centered on their row. `.picker-setup .family-options { flex: none; }` keeps the option rows at their natural height inside the column pickers. This also fixes an older wide-screen issue: at 1280 x 720 the stacked pickers used to sit under the 73 px sticky header and pushed the family picker top to 39.6. Tablet widths 641 to 899 px keep the stacked rows with the pill row between them.
3. Tutorial done share block. New `fgRevealShare()` runs after `fgEnsure($("fg-done"))` in `fgEndRound` (done branch). If the share panel bottom is below `innerHeight - safeBottom - 12`, the page scrolls so the done kicker lands at `safeTop + 10`, and never further than needed. The share block stays where it was in the page (below the tutorial panel); the done state now brings it on screen together with the done heading and all three buttons: `Play Second game`, `Play free demo`, `Back to title`.
4. Starter pack ZIP rebuilt by `build-starter-pack.py`: only `resonance-free-starter-pack/first-signal-demo-a4.pdf` is replaced with the current `Resonance_First_Signal_Starter_Pack.pdf` (169,811 B, SHA-256 `b01f4023…`). All 16 names and their order, the fixed entry time (27 December 2026 00:00), deflate compression and the external attributes are kept. ZIP: 1,635,881 to 1,636,909 B, SHA-256 `0332ad5b61fc0120783186c52f5203e570def4ff7fe3a19be72413df0d9f0a9e`, `testzip()` None, every other entry equals the repo copy. No paid file is in the ZIP.

`sw.js`: cache `resonance-offline-v56` to `resonance-offline-v57` (2,994 B, SHA-256 `11a49c1eeffbf6afb94574d6a30d4bca0ed371a9cc5996a39f8c6973554b1e40`, same 32 files).

## Numbers (CSS px from the top of the screen, Chromium 161 headless)

### Item 1: buy phase hand header (after Attune card then Play hand, round 1)

| Size | Before | After |
| --- | --- | --- |
| 360 x 640 | header `Your hand` / `4 cards` at 55 to 73, box `Hand played: 4 cards played.` at 79 to 201 | header `Played this turn` / `4 cards` at 55 to 73.3, box 79.3 to 201.1, Array 215.1 to 608.5, Buy 542.6 to 598.5 (all on screen) |
| 375 x 667 | `Your hand` / `4 cards` at 128 to 146 | `Played this turn` / `4 cards` at 126.7 to 145, box 151 to 253.2, Buy 594.7 to 650.5 (all on screen) |
| 390 x 844 | `Your hand` / `4 cards` at 291 to 309 | `Played this turn` / `4 cards` at 291.1 to 309.4, box 315.4 to 417.7, Buy 763.1 to 819 (all on screen) |
| 1280 x 720 | (not captured) | `Played this turn` / `4 cards` at 415.2 to 434.9, box 442.9 to 506, Array cards 547.6 to 637.6, Buy 657.6 to 703.6 |

At every size the header is one line, the title ends before the chip starts (at 360: title ends 158.6, chip starts 281.5), the header top sits below the pinned step row (43 px at 360 x 640, 110 px at 390 x 844), the header bottom is above the box top, and the box bottom is above the Array top (14 px gap at 360). `Your hand` and the 4 hand cards return in round 2 Attune at every size.

### Item 2: How to play pill between the pickers, first view after Play

| Size | Before | After |
| --- | --- | --- |
| 360 x 640 | pill 102 to 136, x 149 to 252, inside the players picker row beside `CHOOSE PLAYERS`; family picker 12 to 95, players 95 to 214 | family 11.8 to 90.6, help row 90.6 to 128.6 with pill 94.6 to 128.6 x 129 to 231 (centered on 180), players 128.6 to 226.3 (label 132.6, buttons 155.6 to 218.3); Selected badges 94.7 to 178 x 31.8 to 50.3 and 94.7 to 178 x 144.6 to 163.1, clear of the pill |
| 375 x 667 | pill 102 to 136 x 149 to 252, inside the players picker | family 12.1 to 90.9, help row 90.9 to 128.9, pill 94.9 to 128.9 x 136.5 to 238.5 (centered on 187.5), players 128.9 to 226.6; badges clear of the pill |
| 390 x 844 | pill 101 to 135 x 155 to 266, inside the players picker | family 11.6 to 90.4, help row 90.4 to 128.4, pill 94.4 to 128.4 x 139.8 to 250.2 (centered on 195), players 128.4 to 226.1; badges clear of the pill |
| 1280 x 720 | stacked: family 52 to 1228 x 39.6 to 101.6 (label under the 73 px sticky header), pill 194.7 to 305.2 x 117.6 to 151.6 inside the players picker (101.6 to 171.6) | side by side: family 72 to 570.8 x 84.6 to 156.9, pill 584.8 to 695.2 x 103.7 to 137.7 (centered on 640, vertically centered on the picker row), players 709.2 to 1208 x 84.6 to 156.9; badges 235.5 to 318.9 and 872.8 to 956.1, clear of the pill; HUD 156.9 to 252.2, hand header 709.3 to 728.9 |
| 768 x 1024 | pill inside the players picker (168.7 to 279.2 x 169.6 to 203.6) | family 84.9 to 146.9, help row 146.9 to 192.9, pill 152.9 to 186.9 x 328.8 to 439.2, players 192.9 to 262.9; player badge 189.9 to 208.3 (top 3 px clear of the pill) |
| 1920 x 1080 | stacked | family 392 to 890.8, pill 904.8 to 1015.2 x 103.7 to 137.7, players 1029.2 to 1528, row 84.6 to 156.9 |

On the phone first view the collapsible guide and both Attune cards stay whole: 360 x 640 Attune cards 483.3 to 612.2, hand header top 626.2 (was 614; the 12 px the help row adds puts the last 4 px of the header below the fold, and the v56 short-phone test still passes). 375 x 667 Attune cards 483.7 to 612.6, hand header top 626.6. 390 x 844 unchanged: Attune cards 611.1 to 742.6, hand header top 756.6.

The pill opens the How to play panel and closing returns focus to it at 360 x 640, 375 x 667 and 390 x 844; the picks stay CREW and 1 PLAYER and round 1 has no score change.

Wide-screen note: at 900 x 700 (short window, 900 px wide) the stacked-height math of the picker column is taller than the old stacked rows (mode label wraps to two lines at 335 px column width), so `revealPickerTop()` scrolls about 40 px and the family label sits at 45, partly under the 73 px header. The old stacked layout was 47 px taller there and cut more. 900 x 700 is not a target size; 1280 x 720, 1366 x 768, 1920 x 1080 and 768 x 1024 all fit with the picker top clear of the header (1280 x 720: 84.6).

### Item 3: tutorial done with the share block, after the two-turn First game

| Size | Before | After |
| --- | --- | --- |
| 360 x 640 | no extra scroll (y 71): kicker 144 to 166, actions 311 to 475, share panel 525 to 741 (cut at 640), `Copy demo invite` 678 to 724 (fully below the fold) | y 205: kicker 10.5 to 31.6, title 38.6 to 87.3, text 94.3 to 116.1, `Play Second game` 176.6 to 226.6, `Play free demo` 235.6 to 283.6, `Back to title` 292.6 to 340.6, share panel 390.6 to 607.5, share kicker 410.6 to 435.6, share line 443.6 to 533.5, `Copy demo invite` 544.5 to 590.5 (all on screen; next block starts 611.5) |
| 375 x 667 | y 71: share panel 525 to 719 (cut), `Copy demo invite` 656 to 702 (11 px visible at the bottom edge) | y 205: kicker 10.5, buttons 176.6 to 340.6, share panel 390.6 to 585, `Copy demo invite` 522 to 568 (all on screen; next block starts 589) |
| 390 x 844 | y 71: already fitted: panel 554 to 748, button 685 to 731 | unchanged: y 71, kicker 168.8, buttons 334.9 to 498.9, panel 553.9 to 748.3, button 685.3 to 731.3 |
| 1280 x 720 | (not captured) | y 61: kicker 248.5, title 276.6, actions 379.5 to 429.5, share panel 511.5 to 642.6, `Copy demo invite` 554.1 to 600.1 x 1047 to 1206 |

The share panel sits 50 px below the last tutorial button at 360 x 640 (340.6 to 390.6) and stays below the tutorial panel at every size. Tapping `Copy demo invite` at this spot either copies or shows the selectable invite text, with no console errors and no sideways scroll.

## Starter pack ZIP check (31 December 2026)

- `resonance-free-starter-pack.zip`: 1,636,909 B (was 1,635,881 B, +1,028 B), SHA-256 `0332ad5b61fc0120783186c52f5203e570def4ff7fe3a19be72413df0d9f0a9e`.
- 16 entries under `resonance-free-starter-pack/`, same names and order as before, `testzip()` None.
- `first-signal-demo-a4.pdf` in the ZIP: 169,811 B, SHA-256 `b01f4023403e6bd126510fd040831aebeb159c951bb03dc4b969fae17a129173`, byte-for-byte equal to `Resonance_First_Signal_Starter_Pack.pdf` in the repo (was the old 169,273 B file `0547fb79…`).
- The other 15 entries (letter First Signal PDF, First 10 Minutes sheets, First Light, Deep Sky, sampler, quick-start, how-to-play, teach sheet, game night kit, START-HERE.txt) equal their repo copies.

## Demo ZIP v57 (itch build)

`dist/resonance-demo-v57.zip`: 630,506 B, SHA-256 `1ba5cce4d856cf250388800ee309b532cce98bfe9503b292e8ce835f16dd9f89`, 37 entries, same names and order as v56; only `index.html` and `sw.js` differ. `index.html` 392,642 B equals `play.html` (SHA-256 `c9dcc19c0f29eeead56d9e3d74ebce49d290f6636d4a1cc7818638aa4339d6c3`). `sw.js` in the ZIP: 2,998 B, SHA-256 `6f1558a1b190c205172a74a1c404d35ef108d4f90d6b660931563b32acc45f78`, cache `resonance-offline-v57` x1, `index.html` x4, `play.html` x0. Not uploaded here.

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
  - `tools/test_play_short_phone.py`: 6 tests OK
  - new `tools/test_play_layout_fixes.py`: 3 tests OK, covering 4 + 3 + 3 layouts:
    1. `test_howto_pill_sits_between_the_pickers`: 360 x 640, 375 x 667, 390 x 844 and 1280 x 720. DOM order (family picker, help row, players picker), pill inside its own row and centered, stacked order with no overlap of pickers or Selected badges, opens and closes the rules panel with focus returned, picks unchanged; on 1280 x 720 side-by-side columns of equal width with the pill centered between them and the first view under the header.
    2. `test_buy_phase_hand_header_is_renamed_and_clear`: 360 x 640, 375 x 667, 390 x 844. Attune `Your hand` / `4 cards`; buy `Played this turn` / `4 cards`, hand cards hidden, `Hand played: 4 cards played.` box; header one line on screen, below pinned bars, above the box, box above the Array, Array above the Buy button on screen; round 2 resets to `Your hand`.
    3. `test_tutorial_done_shows_the_share_block`: 360 x 640, 375 x 667, 390 x 844. Done kicker, title, text and three buttons on screen; share panel below the tutorial panel and buttons, kicker, line and `Copy demo invite` on screen with a 44 px button and a bottom margin; `Copy demo invite` gives a response; no console errors, no sideways scroll.
  - 47 browser tests in total, all OK.
- Extracted `dist/resonance-demo-v57.zip` (`index.html` copied to `play.html`, `tools/` copied in): `tools/test_play_layout_fixes.py` 3 tests OK, `tools/test_play_short_phone.py` 6 tests OK.

## Not checked

- WebKit and Safari (not installed in this VM), real phones, real iPhone safe-area insets with the new help row, and the live GitHub Pages copy after the push.
- The upload inside itch.io: Dave uploads `dist/resonance-demo-v57.zip` and the rebuilt `resonance-free-starter-pack.zip`.
- 900 x 700 (short, 900 px wide window): family label 45 under the 73 px header, 28 px better than the old stacked layout there and outside the target sizes.
