# Family picker on very short phones: 360 x 568 and 320 x 568

Date: 31 December 2026
Base commit: `11e4d40` (31 December 2026, short windows under 650 px tall)
Build: cache `resonance-offline-v61`
Files in this folder: `before-360x568-first.png`, `after-360x568-first.png`, `before-320x568-first.png`, `after-320x568-first.png`, `after-360x568-picked.png`, `after-320x568-picked.png` (after tapping ARCHITECT and 2 PLAYERS), `before-414x896-first.png`, `after-414x896-first.png`, `before-1280x720-first.png`, `after-1280x720-first.png` (1x PNG for desktop, 2x PNG for phones, Chromium 161 headless shell), `shoot.py`, `metrics-before.json`, `metrics-after.json`, `build-zip61.py` and this report. The before page is the v60 `play.html` from `dist/resonance-demo-v60.zip`; the after page is the v61 `play.html`.

## The problem (shown first)

On 360 x 568 and 320 x 568, after Play free demo the page scrolls to the Attune cards (`revealPickerTop()` adds a second scroll when the cards do not fit with the picker at the top). The scroll pushes the family picker off the top of the screen:

| Size | Item | Before (v60) |
| --- | --- | --- |
| 360 x 568 | Scroll y | 790 |
| | Family picker box | -14.2 to 62.6 (cut at the top) |
| | `CHOOSE FAMILY` label text | -8.2 to 8.8 (half cut) |
| | CREW and ARCHITECT cards | 14.8 to 62.6 (top borders cut), names 23.8 to 37.6 |
| | Players picker, HUD, Attune cards | 98.6 to 194.3, 194.3 to 256.8, 431.3 to 558.2 |
| 320 x 568 | Scroll y | 872 |
| | Family picker box | -64.8 to 27 (almost all off screen) |
| | `CHOOSE FAMILY` label text | -58.8 to -41.7 (off screen) |
| | CREW and ARCHITECT cards | -35.7 to 27, names -26.7 to -12.9 (off screen) |
| | Players picker, HUD, Attune cards | 63 to 158.7, 158.7 to 221.1, 414.4 to 557.8 |

The before shots are `before-360x568-first.png` and `before-320x568-first.png`: the title and the top of the family cards are missing, and at 320 x 568 both family cards are off screen, so the family picker cannot be read or tapped.

## The change

CSS only in `play.html`. No HTML, JavaScript, copy, rules, art or balance change; no new file or request.

1. New `@media (max-width: 640px) and (max-height: 580px)` block, after the 620 px phone rules:
   - Pickers: `.family-bar` padding-top 4 px, row-gap 12 px; `.family-bar-label` line-height 1.3; `.family-btn` padding 7 px 8 px 2 px with gap 0; `.family-name` 11.5 px; `.family-sub` 10.5 px / 1.2; `.picker-help` padding-top 0; `.family-bar.mode-bar` padding 1 px 13 px 4 px with row-gap 12 px. The 12 px row gap keeps the Selected badge clear of the picker title. Pick buttons keep the 46 px min-height.
   - Status and round 1 blocks: HUD padding 3 px 13 px 4 px; `.flow` padding-top 3 px and `.flow li` padding 3 px 4 px; `.turn-area` padding-top 3 px; `.phase-title` 17 px with margin-top 0; `.phase-head` margin-bottom 3 px; `.phase-desc` 12.5 px / 1.3 with margin-top 2 px; `.first-turn-guide.is-compact` margin-bottom 3 px; `.attune-btn` padding 5 px 8 px and gap 1 px; `.attune-badge` padding 2 px 6 px and margin-bottom 1 px; `.attune-title` 12 px; `.attune-gain` 11 px / 1.15; `.attune-desc` 11.5 px / 1.25 with margin-top 1 px; `.attune-panel` margin-bottom 6 px; `.zone` margin-top 6 px.
2. New `@media (max-width: 359px) and (max-height: 580px)` block: `.family-btn` padding 7 px 7 px 2 px and `.family-sub` 10 px, so at 320 px both family sub lines fit on one line each.

`play.html`: 397,517 B to 399,137 B (+1,620 B); gzip -9 83,604 B to 83,827 B (+223 B); SHA-256 `f572bf7a0129d80f892eb70c81661a2e0acd0ca3b5c98a12c61b25100496ff6b`.

## Numbers after (CSS px from the top of the screen, Chromium 161 headless shell)

### First view after Play free demo

| Size | Item | Before (v60) | After (v61) |
| --- | --- | --- | --- |
| 360 x 568 | Scroll y | 790 | 764 |
| | Family picker box | -14.2 to 62.6 | 11.8 to 88.1 |
| | `CHOOSE FAMILY` title (text) | -8.2 to 8.8 | 15.8 to 29.8 |
| | CREW card (name) | 14.8 to 62.6 (23.8 to 37.6) | 42.1 to 88.1 (51.1 to 64.3) |
| | ARCHITECT card (name) | 14.8 to 62.6 (23.8 to 37.6) | 42.1 to 88.1 (51.1 to 64.3) |
| | CREW Selected badge text | 6.8 to 17.8 | 34.1 to 45.1 (clear of the title) |
| | `CHOOSE PLAYERS` title | 100.6 to 117.6 | 123.1 to 137.4 |
| | 1 PLAYER and 2 PLAYERS cards | 123.6 to 186.3 | 149.4 to 200.8 |
| | Players picker bottom / HUD bottom / steps bottom | 194.3 / 256.8 / 296.8 | 204.8 / 261.3 / 291.3 |
| | Attune cards | 431.3 to 558.2 | 403.8 to 510.4 (whole) |
| | Hand header top | 566.2 (1.8 px visible) | 516.4 (on screen; header 516.4 to 534.7) |
| 320 x 568 | Scroll y | 872 | 795 |
| | Family picker box | -64.8 to 27 | 12.2 to 88.5 |
| | `CHOOSE FAMILY` title (text) | -58.8 to -41.7 | 16.2 to 30.2 |
| | CREW card (name) | -35.7 to 27 (-26.7 to -12.9) | 42.5 to 88.5 (51.5 to 64.8) |
| | ARCHITECT card (name) | -35.7 to 27 (-26.7 to -12.9) | 42.5 to 88.5 (51.5 to 64.8) |
| | CREW Selected badge text | -43.7 to -32.7 | 34.5 to 45.5 (clear of the title) |
| | `CHOOSE PLAYERS` title | 65 to 82 | 123.5 to 137.8 |
| | 1 PLAYER and 2 PLAYERS cards | 88 to 150.7 | 149.8 to 200 |
| | Players picker bottom / HUD bottom / steps bottom | 158.7 / 221.1 / 261.1 | 204 / 260.5 / 290.5 |
| | Attune cards | 414.4 to 557.8 | 419.3 to 534 (whole) |
| | Hand header top | 565.8 (2.2 px visible) | 540 (on screen; header 540 to 558.3) |

At both sizes: no sideways scroll (`scrollWidth` equals the viewport), 0 console errors, the family cards are 46 px tall, the player cards are 51.4 px at 360 x 568 and 50.2 px at 320 x 568, the Selected badge box starts above the title text (31.1 vs 29.8 at 360; 31.5 vs 30.2 at 320), no card text is clipped, and no text blocks overlap.

### Picked state (tap ARCHITECT, then 2 PLAYERS)

| Size | Result |
| --- | --- |
| 360 x 568 | Scroll y 787; family picker 12.3 to 88.6, players picker 122.6 to 205.3; `pick-architect` and `pick-duo` pressed true, `pick-crew` and `pick-solo` false; ARCHITECT and 2 PLAYERS show the Selected badge; all four cards stay whole on screen (`after-360x568-picked.png`). |
| 320 x 568 | Scroll y 819; family picker 11.8 to 88.1, players picker 122.1 to 203.6; same picks; all four cards stay whole on screen (`after-320x568-picked.png`). |

The browser test also taps CREW and 1 PLAYER to switch back and checks the state and the whole picker after each tap.

### Regression sizes (unchanged)

| Size | Result |
| --- | --- |
| 414 x 896 | Same numbers as v60: scroll y 752, family picker 11.7 to 90.5 (title 20.7 to 34.7), CREW/ARCHITECT cards 42.8 to 90.5, players cards 155.5 to 218.2, Attune cards 611.3 to 742.7 whole, hand header 756.7. |
| 1280 x 720 | Same numbers as v60: scroll y 688, family picker 84.6 to 156.9 (title 85.6 to 98.6), pill 584.8 to 695.2 beside the two pickers, Attune cards 590.1 to 695.3 whole, hand header 709.3. |

The new 580 px height query does not match 360 x 640, 360 x 600, 414 x 896, 768 x 1024 or 1280 x 720, so those layouts keep their v60 rules.

## Tests

New `tools/test_play_small_phone_picker.py` (2 browser tests):

- `test_small_phone_pickers_show_whole_and_are_tappable` at 360 x 568 and 320 x 568 checks: no sideways scroll; the family picker, players picker, both titles, the How to play pill and all four cards sit whole on screen; each card is 44 px or taller and wider than 44 px; the name and sub text stay inside their card and do not overlap; the Selected badge text does not overlap the title, name or sub text; the badge box clears the title and the card name; cards do not overlap each other or the other picker; the Attune cards are whole and the hand header starts on screen; tapping ARCHITECT, 2 PLAYERS, CREW and 1 PLAYER updates `aria-pressed`, moves the Selected badge and keeps the whole picker on screen; 0 console errors.
- `test_tall_phone_and_desktop_keep_the_picker_whole` checks 414 x 896 and 1280 x 720: pickers, titles, badges and cards whole, cards 44 px or taller, Attune cards whole with their 10 px bottom margin, tapping ARCHITECT works, 0 console errors.

The new test fails on the v60 build at both small sizes (`360x568: family is cut at the top (-14.2)` and `320x568: family is cut at the top (-64.8)`) and passes on v61.

## Demo ZIP v61 (replaces v60 for the itch upload)

`dist/resonance-demo-v61.zip`: 631,965 B, SHA-256 `9bf48a864f116d44be24438d7a7921192c39c1fa6c7f2b4217e49307b0347467`, 37 entries at the root (same names and order as v60), only `index.html` and `sw.js` differ. `index.html` 399,137 B equals `play.html` (SHA-256 `f572bf7a0129d80f892eb70c81661a2e0acd0ca3b5c98a12c61b25100496ff6b`). `sw.js` in the ZIP: 2,998 B, SHA-256 `f4e5a2797bea67885f8d78d700d19905c0c8d091c577bb8826784ec1239e60fa`, cache `resonance-offline-v61` x1, `index.html` x4, `play.html` x0. The v60 ZIP stays in `dist/` for the record but does not hold this change. `resonance-free-starter-pack.zip` is not changed.

## Checks run (31 December 2026)

- `python3 tools/check_site.py`: 2,050 checks, 0 errors, ALL CHECKS PASSED.
- `python3 tools/test_check_site.py`: 46 tests OK.
- Browser tests (Playwright Chromium 161 headless shell; WebKit is not installed in this VM): first game 5, second game 6, end screen 7, How to play 7, sound 7, iOS 6, short phone 6, layout fixes 6, small phone picker 2 = 52 tests OK.
- Extracted `dist/resonance-demo-v61.zip` (`index.html` copied to `play.html`, `tools/` copied in): `tools/test_play_layout_fixes.py` 6 tests OK, `tools/test_play_short_phone.py` 6 tests OK, `tools/test_play_small_phone_picker.py` 2 tests OK.
- `shoot.py`: four sizes, before (v60) and after (v61), 0 console errors, no sideways scroll. Screenshots viewed: before and after at 360 x 568, before and after at 320 x 568, after picked at 360 x 568 and 320 x 568, after at 414 x 896 and 1280 x 720.

## Not checked and still open

- WebKit and Safari, real phones and tablets, real screen readers.
- The live GitHub Pages copy after the push.
- Landscape windows 500 px tall or less and wider than 640 px without a frame (for example 640 x 360) were not changed by this pass.
- Heights under 568 px at 900 px wide and above (for example 1280 x 520) were not targeted and were not re-measured.
- On short windows the phase heading can sit partly under the pinned step row after Attune or in round 2 when the page scrolls to the next action. This is the same behaviour as v59 and v60; the action and cards stay clear.
