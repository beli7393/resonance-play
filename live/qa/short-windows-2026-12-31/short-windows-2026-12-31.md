# Short windows under 650 px tall, and the 768 x 700 / 899 x 700 stacked picker padding

Date: 31 December 2026
Base commit: `2e9e651` (31 December 2026, tutorial share block quiet under the done buttons)
Build: cache `resonance-offline-v60`
Files in this folder: `before-*.png` and `after-*.png` first-view shots at 1280 x 600, 1024 x 600, 900 x 600, 768 x 600, 768 x 650, 768 x 700, 360 x 600, 360 x 640 and 900 x 700 (1x PNG for desktop, 2x PNG for phones, Chromium 161 headless shell), `before-1024x600-round2.png` and `after-1024x600-round2.png`, `after-768x650-round2.png`, `after-360x600-round2.png`, `shoot.py`, `metrics-before.json`, `metrics-after.json`, `build-zip60.py` and this report. The before page is the v59 `play.html` from `dist/resonance-demo-v59.zip`; the after page is the v60 `play.html`.

## What was open

`live/review-2026-12-30/review.md`: the sixth pass ended with "Not checked: ... short windows under 650 px tall, and the 768 x 700 / 899 x 700 stacked-layout picker top padding noted in the fifth pass (unchanged)". The fifth pass noted: "768 x 700 and 899 x 700 (stacked layout): the guide bar shows there too, labels clear of the header (83.7 and 97.3), Attune cards whole; the picker block's top padding still sits behind the header (box top 54.9 and 68.5)."

Measured on v59 (Chromium 161):

- 1280 x 600: the family picker box top sits at 77.6, so its top padding and the `CHOOSE FAMILY` label sit behind the sticky header, and the page scrolls 7 px down; the hand header is at 604.5, below the 600 px fold.
- 1024 x 600: the family picker box top is 61.5 and the `CHOOSE FAMILY` label is under the 73 px header; the hand header is at 604.5, below the fold.
- 900 x 600: family picker box top 67.5, label under the header; hand header 603.7, below the fold.
- 768 x 600 and 768 x 650 (stacked layout): the sticky header covers the whole family picker; the box top is -45.1 at 600 and 4.9 at 650, the `CHOOSE FAMILY` label is at -16.3 and 33.7, and at 650 the hand header is at 653.5, below the fold.
- 768 x 700 and 899 x 700 (stacked layout): the full HUD is used, so the family picker box top is 54.9 and 68.5 and its top padding sits behind the header (labels at 83.7 and 97.3, just clear).
- 360 x 600: the `CHOOSE FAMILY` label is cut at the top edge (-2.2, box top -10.2) and the hand header is at 604.2, below the fold.
- 1024 x 600 after Start (before): the page scrolls 18 px past the header to fit the cards on screen, so the picker block slides under the header, and the extra round 1 Card key and spacing push the hand header below the fold.

## The change

CSS only in `play.html`. No HTML, JavaScript, copy, rules or balance change; no new file or request.

1. The compact HUD media query changes from `@media (max-width: 640px)` to `@media (max-width: 640px), (max-width: 899px) and (max-height: 700px)`. Stacked tablet-width windows 700 px tall or less get the compact HUD (66.5 px instead of 102.2 px), so the picker block keeps its full 12 px padding under the 73 px sticky header: 768 x 700 box top 54.9 to 84.9, 899 x 700 box top 68.5 to 85.5. 768 x 1024 and 900 x 700 are not matched and keep the full HUD.
2. New rule: the round 1 Card key waits until round 2 (`display: none` until `.is-after-round-1`) at `(max-height: 650px) and (min-width: 641px)`, and at `(max-height: 700px) and (min-width: 641px) and (max-width: 899px)` (stacked short windows, as on phones). It shows again from the first Buy on. 900 x 700 keeps the round 1 key (existing v58 test).
3. New `@media (max-height: 650px) and (min-width: 641px)`: `.family-bar` padding-top 6, `.picker-help` padding 2 px 20 px, `.family-bar.mode-bar` padding 4 px 20 px 6 px, `.flow` padding-top 8, `.turn-area` padding-top 8, `.phase-head` margin-bottom 6, `.first-turn-guide.is-compact` margin-bottom 6. The side-by-side pill at 900 px and wider keeps its own padding (`.picker-setup .picker-help { padding: 0 }` has higher specificity).
4. New `@media (max-height: 620px) and (min-width: 641px) and (max-width: 899px)`: `.shell-top` padding 8 px 20 px, `.family-bar` padding-top 4, `.picker-help` padding 2 px 20 px 0, `.family-btn` padding 6 px 12 px and min-height 46, `.flow li` padding 4 px 5 px, `.turn-area` padding-top 6, `.attune-panel` margin-bottom 10, `.zone` margin-top 10.
5. New `@media (max-height: 580px) and (min-width: 641px) and (max-width: 899px)`: HUD padding 6 px 13 px 7 px (not on the result screen), `.family-bar` padding-top 2, `.family-bar.mode-bar` padding-bottom 4, `.picker-help` padding-top 1, `.flow` padding-top 6, `.turn-area` padding-top 4, `.phase-head` margin-bottom 4, `.first-turn-guide.is-compact` margin-bottom 4 with padding 1 px top and bottom, `.attune-panel` margin-bottom 8, `.zone` margin-top 8.
6. New `@media (max-width: 640px) and (max-height: 620px)`: HUD padding 6 px 13 px 7 px (not on the result screen), `.family-bar` padding-top 6, `.picker-help` padding-top 2, `.family-bar.mode-bar` padding-top 2, `.flow` padding-top 7, `.turn-area` padding-top 8, `.phase-head` margin-bottom 6, `.first-turn-guide.is-compact` margin-bottom 6 with padding 1 px top and bottom, `.attune-btn` padding-top and bottom 8 (horizontal padding stays 8 px at 380 px and less), `.attune-panel` margin-bottom 8, `.zone` margin-top 8.

Tap targets stay at 44 px or more (the `Show tip` button stays 44 px; picker buttons grow taller, not shorter).

`play.html`: 394,486 B to 397,517 B (+3,031 B); gzip -9 82,880 B to 83,604 B (+724 B); SHA-256 `657f23a7b24f7c10a795cd50f6d6d864af184c005c5396e4504e12672ea5db84`.

## Numbers (CSS px from the top of the screen, Chromium 161 headless shell)

### First view after Play free demo

| Size | Item | Before (v59) | After (v60) |
| --- | --- | --- | --- |
| 1280 x 600 | Scroll y | 695 | 693 |
| | Family picker box top (label) | 77.6 (top padding 4.6 px under the header) | 84.6 (12 px under the header) |
| | Round 1: Attune heading | 356.7 to 411.3 | 309.2 to 363.8 |
| | Guide bar | 423.3 to 475.3 | 369.8 to 421.8 |
| | Attune cards | 485.3 to 590.5 | 427.8 to 533.0 |
| | Hand header | 604.5 (below fold) | 547.0 |
| | Round 1 Card key | shown | hidden until round 2 |
| 1024 x 600 | Scroll y | 665 | 647 |
| | Header | 0 to 73 | 0 to 73 |
| | Family picker box top (label) | 61.5 (label under header) | 84.5 (label 84.5 to 100.7) |
| | Round 1: Attune heading | 359.7 to 412.6 | 311.1 to 364.1 |
| | Guide bar | 424.6 to 476.6 | 370.1 to 422.1 |
| | Attune cards | 486.6 to 590.5 | 428.1 to 532.0 |
| | Hand header | 604.5 (below fold) | 546.0 |
| | Round 1 Card key | shown | hidden until round 2 |
| 900 x 600 | Scroll y | 627 | 614 |
| | Family picker box top | 67.5 (label under header) | 85.5 |
| | Attune cards | 486.8 to 589.7 | 423.3 to 526.2 |
| | Hand header | 603.7 (below fold) | 540.2 |
| 768 x 600 (stacked) | Scroll y | 758 | 618 |
| | Family picker box top (label) | -45.1 (-16.3, under header) | 84.9 (label 103.7 to 120.0) |
| | HUD height | 102.2 | 66.5 (compact) |
| | Attune cards | 486.6 to 589.5 | 450.3 to 553.2 |
| | Hand header | 603.5 (below fold) | 563.2 |
| 768 x 650 (stacked) | Scroll y | 708 | 628 |
| | Family picker box top (label) | 4.9 (33.7, under header) | 84.9 (label 107.7 to 124.0) |
| | HUD height | 102.2 | 66.5 (compact) |
| | Guide bar | 474.6 to 526.6 | 412.3 to 464.3 |
| | Attune cards | 536.6 to 639.5 (cut) | 470.3 to 573.2 |
| | Hand header | 653.5 (below fold) | 587.2 |
| 768 x 700 (stacked) | Scroll y | 658 | 628 |
| | Family picker box top (label) | 54.9 (padding behind header; label 83.7) | 84.9 (label 113.7 to 130.0) |
| | HUD height | 102.2 | 66.5 (compact) |
| | Attune cards | 586.6 to 689.5 | 516.3 to 619.2 |
| | Hand header | 703.5 (below fold) | 633.2 |
| 899 x 700 (stacked) | Family picker box top (label) | 68.5 (padding behind header; label 97.3) | 85.5 (label 114.3 to 130.6) |
| | Guide bar | 520.3 to 572.3 | 455.8 to 507.8 |
| | Attune cards | 582.3 to 685.2 | 517.8 to 620.7 |
| | Hand header | 699.2 (1 px on screen) | 634.7 to 654.3 |
| 360 x 600 (phone) | Scroll y | 786 | 764 |
| | Family picker box top (label) | -10.2 (-2.2, cut at top) | 11.8 (label 17.8 to 34.8) |
| | HUD height | 66.5 | 62.5 |
| | Round 1: Attune heading | 324.8 to 389.3 | 330.8 to 395.3 |
| | Guide bar | 399.3 to 451.3 | 401.3 to 451.3 (50 high) |
| | Attune cards | 461.3 to 590.2 | 457.3 to 584.2 |
| | Hand header | 604.2 (below fold) | 592.2 |

At every size above: no sideways scroll (`scrollWidth` equals the viewport), 0 console errors, nothing sits under the 73 px sticky header (or above the top edge on phones).

### Unchanged sizes (regression check)

| Size | Result |
| --- | --- |
| 360 x 640 | Same numbers as v59: scroll y 764, family box top 11.8 (label 19.8), HUD 66.5, Attune cards 483.3 to 612.2, hand header 626.2. |
| 900 x 700 | Same numbers as v59: scroll y 609, family 85.5, Attune cards 504.8 to 607.7, hand header 621.7; full HUD; round 1 Card key still shown. |
| 1280 x 720, 768 x 1024 | Full HUD (over 72 px), full guide (over 80 px, no compact bar), round 1 Card key shown. |

### Later phases (first view scroll positions, before and after)

| Size | State | Before (v59) | After (v60) |
| --- | --- | --- | --- |
| 1024 x 600 | After Attune Signal | phase 70.7 to 144.3, Play hand 539.7 to 585.7, scroll y 954 | phase 81.1 to 154.8, Play hand 540.1 to 586.1 whole, scroll y 877 |
| | After Play hand | hand header 278.4 to 298.1, Buy 520.8 to 566.8, pinned bars end 123 | hand header `Played this turn` 282.9 to 302.5, chip `4 cards`, Buy 525.3 to 571.3 whole, pinned bars end 117 |
| | Round 2 | guide 212.4 to 264.4, cards 274.4 to 378.3, hand header 392.3, Card key back, scroll y 954 | guide 281.4 to 333.4, cards 339.4 to 443.3 whole, hand header 457.3, Card key back, scroll y 877 |
| | Show tip open | guide 212.4 to 360.3 (147.8 high), cards 372.3 to 476.1 whole | guide 281.4 to 429.3 (147.8 high), cards 441.3 to 545.1 whole |
| 768 x 650 | Round 2 | guide 249.6 to 301.6, cards 311.6 to 414.5, scroll y 1050 | guide 314.2 to 366.2, cards 372.2 to 475.1, scroll y 905 |
| | Show tip open | cards bottom 530.8 | cards bottom 595.4 (whole, 10 px margin kept) |
| 360 x 600 | Round 2 | guide 249.3 to 301.9, cards 311.9 to 440.8, scroll y 1194 | guide 245.3 to 295.9, cards 301.9 to 428.8, scroll y 1178 |
| | Show tip open | cards bottom 582.8 | cards bottom 576.8 (whole) |

The new browser test checks these phases at all nine sizes: after Attune Signal, Play hand shows whole and clear of the pinned bars; after Play hand, the header reads `Played this turn` with the chip `4 cards`, and the header and Buy button show whole; after Buy, the header resets to `Your hand`, the Card key returns, the compact guide stays, both Attune cards show whole, and `Show tip` opens the full guide with the cards still whole.

## Tests

New test in `tools/test_play_layout_fixes.py`: `test_short_windows_under_650_fit_like_phones` (the file now has 6 tests). It runs 1280 x 600, 1024 x 600, 900 x 600, 768 x 600, 768 x 650, 768 x 700, 899 x 700 (mouse) and 640 x 600, 360 x 600 (touch), then 1280 x 720 and 768 x 1024 as tall-screen controls. It checks: no sideways scroll; the sticky header is about 73 px and nothing in the first view sits under it or past the top edge; on wide and stacked windows the family picker box starts 12 px under the header; the round 1 Card key is hidden on every short size; the guide starts folded (52 px or less, title `Play a card`, button `Show tip`, 34 px or taller); both Attune cards sit below the guide, show whole and keep the 10 px bottom margin; the hand header starts on screen and does not overlap the cards; Play hand, the buy header, Buy, round 2 and Show tip as listed above; 0 console errors. The tall-screen controls keep the full HUD, the full guide and the round 1 Card key.

The test fails on the v59 build in 8 of the 9 short sizes (640 x 600 already passed in v59), for example `1024x600: family sits under the header or past the top edge (61.5 < 73.0)` and `768x700: family picker box must start 12 px under the header (54.9)`, and passes on v60.

## Demo ZIP v60 (replaces v59 for the itch upload)

`dist/resonance-demo-v60.zip`: 631,633 B, SHA-256 `7694e407d78af1585643bf062f9f0f095b4c42094286095146596f70d34f1d1f`, 37 entries at the root (same names and order as v59), only `index.html` and `sw.js` differ. `index.html` 397,517 B equals `play.html` (SHA-256 `657f23a7b24f7c10a795cd50f6d6d864af184c005c5396e4504e12672ea5db84`). `sw.js` in the ZIP: 2,998 B, SHA-256 `f669f708f457ba480e178265848978e691a0ef33a1a932ed47b64cfb908281d8`, cache `resonance-offline-v60` x1, `index.html` x4, `play.html` x0. The v59 ZIP stays in `dist/` for the record but does not hold this change. `resonance-free-starter-pack.zip` is not changed.

## Checks run (31 December 2026)

- `python3 tools/check_site.py`: 2,050 checks, 0 errors, ALL CHECKS PASSED.
- `python3 tools/test_check_site.py`: 46 tests OK.
- Browser tests (Playwright Chromium 161 headless shell; WebKit is not installed in this VM): first game 5, second game 6, end screen 7, How to play 7, sound 7, iOS 6, short phone 6, layout fixes 6 (5 from v57 to v59 plus the new short-window test) = 50 tests OK.
- Extracted `dist/resonance-demo-v60.zip` (`index.html` copied to `play.html`, `tools/` copied in): `tools/test_play_layout_fixes.py` 6 tests OK, `tools/test_play_short_phone.py` 6 tests OK.
- `shoot.py`: nine sizes, before (v59) and after (v60), 0 console errors, no sideways scroll. Screenshots viewed: before and after at 1024 x 600, before and after at 768 x 650, before and after at 360 x 600, after at 768 x 700, after round 2 at 1024 x 600.

## Not checked and still open

- WebKit and Safari, real phones and tablets, real screen readers.
- The live GitHub Pages copy after the push.
- Very short phones 360 x 568 and 320 x 568: the family picker is still cut at the top (box top -14.2 and -64.8, labels -8.2 and -58.8; both Attune cards still show whole). Not fixed here; v59 had -16.2 and -66.8.
- Landscape windows 500 px tall or less and wider than 640 px without a frame (for example 640 x 360) were not re-measured; the landscape rules are not changed by this pass.
- On short windows the phase heading can sit partly under the pinned step row after Attune or in round 2 when the page scrolls to the next action. This is the same behaviour as v59 (for example 768 x 568 after Play hand: phase at 14.3 to 84 under bars that end at 109), not a regression; the action and cards stay clear.
- Heights under 568 px at 900 px wide and above (for example 1280 x 520) were not targeted and were not re-measured.
