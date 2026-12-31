# Tutorial share block: quiet under the done buttons

Date: 31 December 2026
Base commit: `76d7917` (31 December 2026, three draft social posts for the v58 demo)
Build: cache `resonance-offline-v59`
Files in this folder: `before-*.png` and `after-*.png` shots (2x PNG for phones, 1x for desktop, Chromium 161 headless shell): First game done at 360 x 640, 375 x 667, 390 x 844, 900 x 700 and 1280 x 720, Second game done at 360 x 640, the share block back on the title screen at 360 x 640 (`*-share-normal.png`), plus `after-360x640-tut-done-high-contrast.png`, `after-1280x720-tut-done-hover.png`, `shoot.py`, `metrics-before.json`, `metrics-after.json`, `build-zip59.py` and this report.

## What was open

`live/review-2026-12-30/review.md`, "Still open" item 5: "The share block follows the tutorial done state directly and competes with `Play the demo`." The same file, screen by screen, Tutorial: "Small nits, not fixed: the cream panel is a hard cut from the dark hero, and `SHARE THE FREE DEMO` sits directly under the done state and competes with the `Play the demo` button."

The v57 pass closed the below-the-fold half of item 5: `fgRevealShare()` scrolls so the done heading, the three buttons and the whole share block show on screen together at 360 x 640. The share block itself did not change. It stayed the full dark panel with a gold `.btn-primary` Copy demo invite button: the same gold, the same rounded pill shape and almost the same size as the gold Play Second game button (360 x 640: Play Second game 322 x 50 with a teal shadow; Copy demo invite 322 x 46 with a teal shadow and a gold glow). The first screen after the First game therefore showed four large buttons in a column, two of them the same gold, so the share prompt read as a second primary action.

## The change

One CSS-only change in `play.html`. No HTML, JavaScript, copy, rules or balance change. It keys on the existing `html.first-game-open` class that `fgOpen()` adds and `fgClose()` removes, so it applies for the First game and the Second game.

- While a guided game is open, the share block under it is a quiet strip: flat `#0B1428` panel (no radial gradients), padding 10 px 12 px 11 px on phones and 10 px 14 px 11 px on wide screens, 15 px radius, 3 px offset `rgba(242, 184, 75, .5)` shadow, 3 px top rail at 70% opacity; section padding 10 px top.
- The kicker pill shrinks to 10.5 px, transparent fill, 1 px `rgba(99, 230, 210, .3)` border, same `#BFE9E2` text.
- The share line drops from `clamp(15.5px, 1.6vw, 19px)` weight 700 white to 13 px weight 600 `#C9D6EC` (contrast 12.5:1 on the navy strip).
- `Copy demo invite` loses the gold fill, the glow and the offset shadow: transparent background, white 13.5 px bold text, 1.5 px `rgba(255, 255, 255, .55)` border, 44 px minimum height, still full width on phones. Hover and press add only a faint white wash (`rgba(255, 255, 255, .1)`), no lift, no shadow.
- The gold Play Second game and the outline Play free demo buttons in the cream done panel are untouched.
- High contrast mode (`html[data-contrast="high"]`): the quiet button stays high contrast as black fill, white text, white border; the panel renders black.
- Leaving the guided game (Back to title, Play free demo, Skip) removes `first-game-open`, so the share block returns to the normal dark gradient panel with the gold button.

`play.html`: 392,855 B to 394,486 B (+1,631 B); gzip -9 82,571 B to 82,880 B (+309 B); SHA-256 `624afbd2c898ce98bd158dddf4d66256dbe582ffe65e8fed7c3dc6dcc0140828`. No new file or request.

## Numbers (CSS px from the top of the screen, Chromium 161 headless shell)

### First game done state

| Size | Item | Before (v58) | After (v59) |
| --- | --- | --- | --- |
| 360 x 640 | Scroll y | 205 | 205 |
| | Done kicker / buttons | 10.5 to 31.6 / 176.6 to 340.6 | 10.5 to 31.6 / 176.6 to 340.6 |
| | Share panel | 390.6 to 607.5 (216.9 high) | 388.6 to 548.2 (159.6 high) |
| | Share kicker | 410.6 to 435.6 (25 high) | 406.5 to 425.6 (19.1 high) |
| | Share line | 443.6 to 533.5 (15.5 px, 3 lines) | 429.6 to 484.2 (13 px, 3 lines) |
| | Copy demo invite | 544.5 to 590.5 (46 high), gold | 491.2 to 535.2 (44 high), unfilled |
| 375 x 667 | Scroll y | 205 | 205 |
| | Share panel | 390.6 to 585.0 (194.4 high) | 388.6 to 548.2 (159.6 high) |
| | Share line | 443.6 to 511.0 | 429.6 to 484.2 |
| | Copy demo invite | 522.0 to 568.0 (46 high), gold | 491.2 to 535.2 (44 high), unfilled |
| 390 x 844 | Scroll y | 71 | 71 |
| | Share panel | 553.9 to 748.3 (194.4 high) | 551.9 to 711.6 (159.6 high) |
| | Share line | 606.9 to 674.3 (15.5 px) | 593.0 to 647.6 (13 px) |
| | Copy demo invite | 685.3 to 731.3 (46 high), gold | 654.6 to 698.6 (44 high), unfilled |
| 900 x 700 | Scroll y | 61 | 61 |
| | Share panel | 506.3 to 627.2 (120.9 high) | 496.3 to 586.7 (90.4 high) |
| | Share line | 562.3 to 607.2 (15.5 px) | 537.3 to 573.7 (13 px) |
| | Copy demo invite | 543.7 to 589.7 (46 high), gold, right column | 519.0 to 563.0 (44 high), unfilled, right column |
| 1280 x 720 | Scroll y | 61 | 61 |
| | Share panel | 511.5 to 642.6 (131.1 high) | 501.5 to 592.0 (90.4 high) |
| | Share line | 567.5 to 622.6 (19 px) | 542.6 to 579.0 (13 px) |
| | Copy demo invite | 554.1 to 600.1 (46 high), gold | 524.3 to 568.3 (44 high), unfilled |

At all five sizes the done heading, the three done buttons, the quiet share strip and its button stay on screen (bottom edge 640, 667, 844, 700 and 720), there is no sideways scroll (`scrollWidth` equals the viewport at every size) and there are 0 console errors.

### Second game done, 360 x 640

Share panel 569.6 to 786.5 (216.9 high) to 567.6 to 727.3 (159.6 high); Copy demo invite 723.5 to 769.5 gold to 670.3 to 714.3 unfilled. The share block stays below the fold there, as it was in v58, and it is quiet when scrolled into view.

### Back on the title screen, 360 x 640

After Back to title the root has no `first-game-open` class and the page returns to the title. Scrolled to the share block: panel 215.4 to 432.3 (216.9 high), Copy demo invite 369.3 to 415.3 (46 high), fill `rgb(242, 184, 75)`, shadow `rgb(14, 142, 130) 4px 4px 0px 0px, rgba(242, 184, 75, 0.22) 0px 0px 22px 0px`, gradient background, share line 15.5 px. Identical to v58 (`before-360x640-share-normal.png` equals `after-360x640-share-normal.png`).

### Computed styles (360 x 640, First game done)

| Part | Before (v58) | After (v59) |
| --- | --- | --- |
| Share panel background | 4 radial gradients on `rgb(11, 20, 40)` | `rgb(11, 20, 40)`, no gradient |
| Share panel shadow | `6px 6px 0 rgb(242, 184, 75)` + 20 px glow | `3px 3px 0 rgba(242, 184, 75, 0.5)` |
| Share panel padding / radius | 15 px / 22 px | 10 px top, 11 px bottom, 12 px sides / 15 px |
| Kicker | 12 px, `rgba(99, 230, 210, 0.12)` fill | 10.5 px, transparent fill, 1 px teal border |
| Share line | 15.5 px, weight 700, `rgb(255, 255, 255)` | 13 px, weight 600, `rgb(201, 214, 236)` |
| Copy demo invite fill | `rgb(242, 184, 75)` (same as Play Second game) | `rgba(0, 0, 0, 0)` |
| Copy demo invite text | `rgb(7, 13, 29)`, 14 px, weight 700 | `rgb(255, 255, 255)`, 13.5 px, weight 700 |
| Copy demo invite border | 2 px gold | 1.5 px `rgba(255, 255, 255, 0.55)` |
| Copy demo invite shadow | `4px 4px 0 rgb(14, 142, 130)` + 22 px gold glow | `none` |
| Copy demo invite min height | 46 px | 44 px |

Checks in the probe, not in an image diff: high contrast at 360 x 640 gives Copy demo invite a black fill, white text and a white border, the panel black and the kicker `rgb(140, 255, 234)` (`after-360x640-tut-done-high-contrast.png`); desktop hover at 1280 x 720 gives a `rgba(255, 255, 255, 0.1)` fill, no shadow and no transform (`after-1280x720-tut-done-hover.png`).

## Tests

New test in `tools/test_play_layout_fixes.py`: `test_tutorial_share_block_stays_quiet_under_the_done_buttons` (the file now has 5 tests). It plays the First game to done at 360 x 640, 375 x 667 and 390 x 844 (touch) and at 900 x 700 and 1280 x 720 (mouse), then checks: `first-game-open` is set; Play Second game stays gold; Play free demo stays outline; Copy demo invite is unfilled (`rgba(0, 0, 0, 0)`), white text, bold, no shadow and a smaller font than the primary button; it is at least 44 px tall; the panel is flat `rgb(11, 20, 40)`; the share line is 13.5 px or less; the share line and the button text reach 7:1 contrast or better on the panel (measured 12.5:1 and 18.4:1); the quiet strip and its button show whole on screen below the done buttons. After Back to title it checks that the class is cleared and that the gold fill, the glow and the panel gradient are back. At 360 x 640 it also plays the Second game to done and checks the share block is still quiet and still on the page. The test fails on the v58 build in all six subtests (for example `360x640: share button still has the primary gold fill`) and passes on v59.

## Demo ZIP v59 (replaces v58 for the itch upload)

`dist/resonance-demo-v59.zip`: 630,905 B, SHA-256 `746348c031481954aef7be6eb0aaf70e371843f4efcfa67b140e10bdeb05817c`, 37 entries at the root (same names and order as v58), only `index.html` and `sw.js` differ. `index.html` 394,486 B equals `play.html` (SHA-256 `624afbd2c898ce98bd158dddf4d66256dbe582ffe65e8fed7c3dc6dcc0140828`). `sw.js` in the ZIP: 2,998 B, SHA-256 `ce58b99b8efddd35a7a87198f56b4512af811db8eda17dd722a427e88e6fb2c6`, cache `resonance-offline-v59` x1, `index.html` x4, `play.html` x0. The v58 ZIP stays in `dist/` for the record but does not hold this change. `resonance-free-starter-pack.zip` is not changed.

## Checks run (31 December 2026)

- `python3 tools/check_site.py`: 2,050 checks, 0 errors, ALL CHECKS PASSED.
- `python3 tools/test_check_site.py`: 46 tests OK.
- Browser tests (Playwright Chromium 161 headless shell; WebKit is not installed in this VM): first game 5, second game 6, end screen 7, How to play 7, sound 7, iOS 6, short phone 6, layout fixes 5 (4 from v58 plus the new share block test) = 49 tests OK.
- Extracted `dist/resonance-demo-v59.zip` (`index.html` copied to `play.html`, `tools/` copied in): `tools/test_play_layout_fixes.py` 5 tests OK, `tools/test_play_short_phone.py` 6 tests OK.
- `shoot.py before` and `shoot.py after`: five sizes each, 0 console errors, no sideways scroll.

## Not checked

- WebKit and Safari, real phones, real screen readers.
- The live GitHub Pages copy after the push.
- High contrast and hover were checked with computed styles and two screenshots only; the whole high-contrast page was not walked again.
