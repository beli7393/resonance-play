# Resonance demo: graphics and mechanics review, and first fix pass

Date: 30 December 2026
Live build reviewed: https://beli7393.github.io/resonance-play/ and /play.html
Base commit: `55c38a1` (28 December 2026, "Log the iPhone and Safari support deploy")
Files in this folder: before and after screenshots at 390x844 and 1920x1080, two metrics files, and `capture.py` (the script that made them).

## What I did

1. Played the live build in headless Chromium 161 at 390x844 (phone, touch on, iPhone user agent, 2x pixel density) and 1920x1080.
   - Every tap and click was a real browser tap or click, so focus rings and scroll positions match what a player sees.
   - Screens captured per size: home, play title, How to play, tutorial (pick, play, card log, done), a full solo CREW run to a win (rounds 1 to 7, both shop visits, round 2 and 3 starts, win screen) and a full run to a loss (round 1 wrong Attune, loss screen).
   - 48 screens per state (before and after). 16 screens per size and state are kept here.
   - 0 console errors and 0 failed requests before and after.
2. Scored the demo against what a 2026 phone game player expects.
3. Fixed the top three problems in `play.html`, with no new art, fonts or downloads.
4. Replayed the same script against the fixed build and ran the repo checks.

Screenshots: `before-390-*.png`, `after-390-*.png` (780x1688 PNG), `before-1920-*.jpg`, `after-1920-*.jpg` (1920x1080 JPG). The capture script saves PNG at 2x; the 1920 files here were resized to 1920x1080 and saved as JPG to keep this folder light.
Numbers in this file come from `before/metrics-before.json` and `after/metrics-after.json` (here: `metrics-before.json`, `metrics-after.json`). All y values are CSS pixels from the top of the screen.

## Scorecard (10 = best phone games of 2026)

| Area | Before | After | One line |
| --- | --- | --- | --- |
| First five seconds | 6.0 | 7.5 | Home is loud and clear. The play title holds up. The first demo screen on a phone was a rules page before the first tap. |
| Clarity of the goal | 8.0 | 8.0 | "Hold Harmony above the threat until the round ends" is plain, and the HUD shows 70 and 9 all game. |
| Feel of the core loop | 7.0 | 7.5 | Attune, play, buy is quick and tactile. The guided picks remove dead ends. |
| Feedback on every action | 6.0 | 8.0 | The why line and the chips are strong. A wrong Attune on a phone gave a red number and no words. The win and loss screens were covered by the HUD. |
| Readability of the HUD | 6.0 | 8.0 | Clean navy strip with clear colours. On phones it pinned 110 px of chrome all game, covered the end screen, and hid the coach. |
| Colour and type | 8.0 | 8.0 | Unbounded plus Instrument Sans, cream paper, navy HUD, gold, teal and pink accents. A real look, not a template. |
| Sound | 6.0 | 6.0 | Six short cues made in code, on by default, one switch. No music or room tone. |
| Reason to stay past the first minute | 7.0 | 8.0 | The 60 second promise is true, the shop choice starts in round 2, and two families plus a daily mission give a reason to replay. |
| **Overall** | **6.5** | **7.6** | |

## Screen by screen

### Home page, 390x844
Strong first screen. Header, a 121 px DISPLAY bar, the pill, the gold and white headline "SEAL THE VAULT. SURVIVE THE WAVE.", the pitch, and the gold "Play the free demo" button at 433-506. Below the fold the price chips (CREW $9, ARCHITECT $15, BROADCAST $25) and the table mock keep selling.
Score 8/10. It looks designed and it sells. One cost: the DISPLAY bar (Reduce motion, High contrast) sits above the offer and eats 14% of the first phone screen.

### Home page, 1920x1080
The best screen in the product. Nav, huge headline, the card fan and Vault Core panel on the right, price chips, link row, ticker strip. Score 9/10. No change needed.

### Play title (play.html hero), 390x844
The screen a cold visitor sees when they tap "Play free demo" on the home page, so it has to sell in one glance. It mostly does: dark station rings, "Free browser demo" pill at 412, the RESONANCE wordmark, the gold line "A 1-4 player co-op deck-builder", the gold "Play free demo" button at 550-614 and "First game" plus "How to play" at 623-671.
Score 7/10. Three costs:
- Header (65) plus DISPLAY bar (121) take 186 px before the hero. The top of the station art is hidden behind the switches.
- The hero runs to 896, so the bottom quarter of the first screen is empty dark art. The first screen ends in nothing.
- Three switches (Reduce motion, Sound, High contrast) take the same space as the main button.

### Play title, 1920x1080
Polished. The hero fills the screen, the buttons sit in a clear order, and the display switches sit in one row on the right. Score 8.5/10.

### How to play (overlay)
Cream panel on a dark scrim. Short sections, clear headings, scrolls inside the panel, closes with the X or Escape, returns focus. Score 8/10. No problem found.

### Tutorial: First game (both sizes)
A cream panel under a dark "FIRST GAME / TURN 1 OF 2 / Skip" header, one goal line, the Harmony and Dissonance numbers, one prompt, the two cards, one gold button. Two turns, then a done state with a gold "Play the demo" button. Score 8/10, the best teaching screen in the demo.
Small nits, not fixed: the cream panel is a hard cut from the dark hero, and "SHARE THE FREE DEMO" sits directly under the done state and competes with the "Play the demo" button.

### Demo, round 1, first view on a phone (before)
After tapping "Play free demo" the page lands at scrollY 890. From the top of the screen down:
- Choose family (CREW / ARCHITECT), Choose players (1 / 2) with the HOW TO PLAY pill sitting in the row gap (12-214).
- HUD (214-281), three-step row (281-325).
- "Card key" box (337-420, 83 px, 4 lines of rules text about bands, Signal cost, Resonance and Chain).
- "Round 1: Attune" heading and the first-turn guide (411-587 after the fix; 505-681 before).
- The two Attune cards at 693-824, 20 px above the bottom edge. The hand starts at 838, under the fold.

Score 4/10 for the first five seconds of the game. The gold GUIDED PICK badge helps, but a new player must pass a rules box to reach the first tap.
After the fix: the Card key waits until round 2 on phones. The Attune cards sit at 599-731, the "Your hand, 4 cards" header and the top of the first card row show at the bottom (hand zone starts at 745), and the full guide stays. Before, the hand zone started at 838, so only the top of its header showed.

### Core loop, rounds 1 to 7
- Attune: two cards, gold guided pick, one-line tip of what the turn needs.
- Play: a feedback card with chips ("+4 Harmony", "+4 Signal", "4 cards played") and a plain "Why:" line, then the card-by-card log.
- Buy: four Array cards, the target in gold, the other three dimmed, a "Guided buy" chip, and a gold button that names the card and the cost ("Buy Calm Waters for 4 Signal, end round").

Score 8/10. It is quick, readable and tactile, and every gain has a reason on screen.

### HUD and pinned chrome on phones (before)
The HUD itself is good: navy strip, gold Harmony, pink Dissonance, teal Signal, big numbers, small pips. The problems were in what pinned to the top of the screen:
- Round 1 pinned 110 px: the step row at 0-44 and the HUD at 44-110.
- The "after round 1" class was written to the hidden tutorial panel, not to the demo. So from round 2 to round 7 the step row stayed pinned too: 110 px of chrome on every screen, in every phase.
- After: the HUD pins at 0-66 and the steps under it at 66-110 in round 1 (the HUD comes first in the page). From round 2 on the steps scroll away and only the 66 px HUD pins. Round 2's Attune cards move up from 404-536 to 360-492.

### First-turn guide (before and after)
Before, on a phone the guide folded to one line after Play hand, then never left:
- Round 2 Attune: "Tip 3 of 4, Watch the station answer". Fair at the start of round 2, stale an action later.
- Round 2 Buy: still tip 3.
- Round 3 to round 7, in Attune and in Play: "Tip 4 of 4, End your turn" sat over screens where the player was not ending a turn.

After: round 2 Attune shows tip 3, round 2 Play hides the bar, round 2 Buy shows tip 4, and the guide retires from round 3. The full guide in round 1 is unchanged, and "Show tip" still opens it.

### Shop (the Array buy phase)
This is the demo's shop and upgrade screen. Four station cards with cost badges; the guided target is in gold, the rest are dimmed; the gold button names the card and the cost. On desktop the whole loop (feedback, hand played, Array, buy button) fits in one screen. Score 8/10.
One nit, still open: on phones the header above the played hand still reads "Your hand, 4 cards" while the box right below says "Hand played: 4 cards played."

### Win screen
Before:
- 390x844: the end screen starts at 65. "DEMO COMPLETE, SOLO WIN" sits at 83-106 and the title at 112-160. The pinned step row (21-65) and HUD (44-110) are painted over them. The kicker is gone and the HUD cuts the top of "You held the line."
- 1920x1080: the end screen starts at 73. The pinned step row (73-123) covers the kicker at 99-123.

Score 3/10 before, because the payoff screen is broken at both sizes and this is the screen that asks for the sale.
After: the end screen starts at the top on the phone (kicker 18-41, title 47-95) and at 73 on desktop, right under the header (kicker 99-123, title 131-205). The HUD and the steps scroll away. Score 8/10: big title, one plain result line, three stats (Rounds 7, Cards bought 6, Harmony reached 70/70), gold "Play again", How to play, Copy link.

### Loss
- Wrong Attune, round 1, on a phone (before): tapping "Attune Harmony" flashes Dissonance 1/9 and shakes the card, but the coach lands at 832-953 and its "Choose Attune Signal" button at 901-945, under the 844 px fold. The player gets a red number and no words, and must scroll to find out what happened. Score 3/10.
  After: the tap scrolls 40 px. The coach sits at 699-838 with the "Choose Attune Signal" button on its own line at 786-830, fully on screen, and both Attune cards are still in view (559-691). Score 8/10.
- Desktop wrong Attune: the coach and its button were already on screen before and after (coach 765-853, button 800-844). The scroll call does nothing there, and the button-on-its-own-line rule applies to phones only.
- Loss end screen: same overlap as the win screen before (end screen at 65 with the HUD over the kicker and title at 390; step row over the kicker at 1920). After: clean at both sizes (0-387 on the phone). "The wave hit the ring." plus "You lost: Dissonance reached 9 before Harmony reached 70." and three stats. Clear and fair. Score 8/10.

### Colour and type
8/10. Unbounded for display and Instrument Sans for body, on cream paper with a navy HUD and gold, teal and pink accents. Bands use colour, shape and a word (LOW, MID, HIGH), so colour is never the only signal. The look is consistent across home, demo, tutorial and end screens. It is dense on a phone (body 12 to 15 px, labels 10.5 to 11.5 px), but legible at 390.

### Sound
6/10. Six short Web Audio cues made in code: card pick, card play, Harmony gain, threat tick, win, loss. On by default, one switch in the DISPLAY bar, saved with the local save. No audio files are downloaded, so the first load stays small. What is missing: music or a quiet station hum. Between taps the demo is silent. A short looping bed would make it feel like a 2026 product, but it needs an audio decision from Dave, not a quick fix.

### Why a new player stays past the first minute
The demo is honest about its length: 7 guided rounds, about 60 seconds, and the guided picks mean nobody gets stuck. The shop opens a real choice at round 2. Two families and a daily mission give a reason to replay, and the end screen offers "Play again", "How to play" and the full game.
Before this pass, three things broke that promise on a phone: the first 30 seconds were a reading list, a wrong tap gave silent punishment, and the win screen was covered by the HUD. This pass removes those three.

## The three problems fixed

### 1. The HUD and step row covered the end screen, and the step row never left the phone
What I saw: the win and loss screens opened under the pinned HUD and step row at 390 and under the pinned step row at 1920. On phones the step row stayed pinned in every round, 110 px of chrome instead of 66 px from round 2.
Cause: `renderPhase`, `finishDemo` and `resetDemo` wrote the state classes (`is-after-round-1`, `is-result`, `is-handoff`) to `document.querySelector(".demo-shell")`. That is `#first-game`, the hidden tutorial panel, which comes first in the page. `#demo-shell` never got the classes. A second, older issue: on phones the HUD and the steps pinned in the opposite order to the page, so the HUD could cover the steps mid scroll.
Fix in `play.html`:
- The three functions now use `$("demo-shell")`.
- `scrollEndIntoView` offsets the end screen only for a pinned header. On phones the site header scrolls away, so the end screen now sits at the top of the screen.
- On phones 700 px tall or more, the HUD pins at the top (0-66) and the steps pin under it (66-110) in round 1. From round 2 the steps are static and only the 66 px HUD pins.
Proof: win end screen at 390: kicker 83-106, title 112-160 with HUD 44-110 and steps 21-65 on top (before) becomes kicker 18-41, title 47-95 with HUD and steps static above the screen (after). At 1920 the step row 73-123 no longer covers the kicker. Round 2 start at 390: steps static, HUD 0-66, Attune cards 360-492 (before 404-536).

### 2. A wrong Attune on a phone hid its own explanation
What I saw: after a wrong Attune tap in round 1, the coach text and the "Choose Attune Signal" button were under the fold (button at 901-945 on an 844 screen). The Dissonance number rose and flashed, but the words were invisible.
Cause: the wrong branch of `chooseAttune` built the coach and the button but never scrolled to them.
Fix in `play.html`: after the coach button is added, `revealAction(pick)` brings it on screen. On phones the button also sits on its own line under the coach text.
Proof: at 390 the coach button moves from 901-945 (off screen) to 786-830 (on screen) with the Attune cards still visible at 559-691. At 1920 the button stays on screen and reads as a separate action.

### 3. The first demo screen was a reading list, and the guide never retired
What I saw:
- Round 1 on a phone showed the 83 px Card key box above the phase heading, so the Attune cards sat at 693-824 with the hand off screen.
- The compact guide stayed on screen after round 1. It showed "Tip 4 of 4, End your turn" over Attune and Play from round 2 to round 7, and tip 3 during round 2 Play and Buy.
Fix in `play.html`:
- On phones 640 px wide or less, the Card key is hidden in round 1 and shown from round 2, when cards with Signal costs and Chain effects arrive.
- The compact guide follows the phase in round 2: tip 3 at Attune, hidden at Play, tip 4 at Buy. From round 3 it is hidden. Round 1 keeps the full guide, and "Show tip" still opens it.
Proof: round 1 first view at 390: Card key hidden, Attune cards 599-731, hand zone starts at 745 (header and top of the first card row visible); before: Card key 337-420, Attune cards 693-824, hand zone at 838 (only the top of its header shows). Round 3 Attune: guide hidden (before: "End your turn" bar at 323-375). Round 2 Attune: guide compact at 298-350 with the HUD at 0-66. Phase check in round 2: Attune shows tip 3, Play hides the bar, Buy shows tip 4.

### Files changed for the fixes
- `play.html`: 380,406 to 381,896 bytes (+1,490 B, +0.39%). Gzip -9: 78,995 to 79,574 bytes (+579 B). No new request, no new file in the demo load path.
- `sw.js`: cache `resonance-offline-v53` to `resonance-offline-v54`, same 32 files, so returning players get the new page.
- `tools/check_site.py`: the UNUSED asset check now skips `live/`, because dated review proof under `live/` is not linked from pages (same reason it already skipped `docs/` and `tools/`).

## Still open (not fixed in this pass)

1. Phone DISPLAY bar: three switches take 121 px at the top of the home and play title screens. A one-tap "Display" chip that opens the switches would give the hero that space back. It changes an accessibility path, so it needs a deliberate design and test pass.
2. Buy phase hand header: "Your hand, 4 cards" sits above "Hand played: 4 cards played." on phones. Rename or hide the header in the buy phase.
3. No music or room tone. Six short cues only.
4. "How to play" pill sits in the gap between the Choose family and Choose players rows. It works but looks parked in the wrong row.
5. The share block follows the tutorial done state directly and competes with "Play the demo".
6. Short phones (360x640): the pickers scroll off the top when the demo starts, and the HUD is not in compact mode there. The browser tests cover this size, but a dedicated pass would help.
7. itch: the itch demo ZIP is at v54 and embeds the 28 December `play.html` (380,406 B). It needs a new build (v55) from the new `play.html` and a fresh upload. I did not build or upload it. The itch page needs this update to get the three fixes.

## Checks run (30 December 2026, after the fixes)

- `python3 tools/check_site.py`: 2,050 checks, 0 errors.
- `python3 tools/test_check_site.py`: 46 tests, OK.
- Browser tests (Playwright Chromium 161, headless):
  - `tools/test_play_end_screen.py`: 7 tests, OK
  - `tools/test_play_first_game.py`: 5 tests, OK
  - `tools/test_play_howto_panel.py`: 7 tests, OK
  - `tools/test_play_second_game.py`: 6 tests, OK
  - `tools/test_play_sound.py`: 6 tests, OK
  - `tools/test_play_ios.py`: 6 tests, OK
  - 37 browser tests in total, all OK.
- Capture runs: 48 screens per state, 0 console errors, 0 failed requests.
- Not checked: the live GitHub Pages copy after the push (check the commit and the deployed page), the WebKit engine, and the itch build.

## First-load size

- Live `play.html` before, from the GitHub Pages response: 81,602 bytes compressed, 380,406 bytes decoded.
- After: `play.html` 381,896 bytes raw, 79,574 bytes with gzip -9 (before: 78,995). The delta is under 1 KB compressed.
- No new images, fonts, scripts or audio in the demo. The screenshots in this folder are not loaded by any page.
- The home page (`index.html`, about 851 KB first load) was not changed.

## Second pass (30 December 2026): phone Display chip, music bed, itch ZIP v55

Closed here: open items 1 (Display bar), 3 (music) and 7 (itch ZIP ready).

### Phone Display chip
- Before (`before-390-hero.png`, 390x844, DPR 1): header 0-65, Display bar 65-186 (121 px), hero 186-896. Pill 412-442, title 456-494, tagline 508-528, Play 550-614, First game and How to play 623-671. The hero bottom sat 52 px below the screen.
- After (`after-390-hero.png`, 390x844, DPR 1): header 0-65 with a 76 x 44 px Display chip at x 204-280, Display bar height 0, hero 65-844 (779 px, fills the screen). Pill 325-355, title 369-407, tagline 421-442, Play 464-527, First game and How to play 536-584. **Hero top: 186 to 65, up 121 px.**
- The chip opens a 366 x 172 px panel at 71-243 (`after-390-hero-display-open.png`) with the same three 44 px switches: Reduce motion 83-127, Sound 135-179, High contrast 187-231. A second tap, Escape (focus returns to the chip) or a tap outside closes it. Taps on the chip and its switches do not start audio.
- 360x640: chip 76 x 44 at x 180-256, hero 65-640, panel 71-243, no sideways scroll. 320x700: icon-only chip 44 x 44 at x 180-224, no sideways scroll. 640x900: same chip. 768x1024 and 1280x720: chip hidden, 45 px bar, hero 118 (unchanged). With 47/34 px safe-area insets at 390 and 360: chip 57-101, hero starts at 112 (header bottom), panel 118-290, buttons stay above the home bar. Framed 640x360: unchanged, hero 0-360, no chip or bar.

### Music bed
- One 8 s loop made in code at 8 kHz: four 2 s bars (C, A minor, F, G), a three-note soft pad per bar and one bell note (G4, E4, A4, G4) at 0.25 s. Buffer peak 0.502, RMS 0.143; first and last samples are 0, so the loop joins with no click. Gain 0.11 under the 0.7 master. One looping AudioBufferSourceNode with no stop time; about 17 ms to build on the first tap.
- Starts only in the first tap or key press after audio unlock; no AudioContext, buffer or loop exists before that. The existing Sound switch mutes cues and music together (music gain to 0 in 0.08 s; back to 0.11 in 0.6 s on Sound on), and the off choice survives reload.
- Added bytes: music code 3,038 B raw, 1,277 B gzip -9. Whole `play.html` change (Display chip, hero, music): +7,676 B raw, +2,043 B gzip -9 (79,490 to 81,533), well under the 20 KB gzip limit. No new file or request.

### Itch demo ZIP v55
- `dist/resonance-demo-v55.zip`, 629,652 B, SHA-256 `be6deba101a09249cd604d50d0a8f4cb8f1132feada0f7735f07225482a6ad98`, 37 files, same names and order as v54. `index.html` 389,572 B equals live `play.html` (SHA-256 `054b3d6e629da08f2001c5c02acd2be0f9fb9a20e593810d9292d99253552025`); `sw.js` 2,998 B (SHA-256 `dca2e0f24edc26458346ba7e8eaaadb70d0aa6f44db7a2c502c0dc90b2576c3f`, cache `resonance-offline-v55`, `index.html` x4, `play.html` x0); all other 35 entries equal the repo files; only `index.html` and `sw.js` differ from v54. Not uploaded: Dave uploads it as the HTML5 file, ticks "This file will be played in the browser", removes the old upload, saves.

### Checks (30 December 2026, second pass)
- `tools/check_site.py`: 2,050 checks, 0 errors (with `dist/` skipped in UNUSED).
- `tools/test_check_site.py`: 46 tests OK.
- Browser tests (Playwright Chromium 161, headless): first game 5, second game 6, end screen 7, How to play 7, sound 7 (adds the music bed test and the phone chip layout), iOS 6 = 38 tests OK. Extracted ZIP v55: sound 7 and iOS 6 OK.
- Not checked: real phones, real speakers, WebKit/Safari (the Playwright WebKit browser is not installed in this VM), the upload inside itch.io itself.

## Third pass (31 December 2026): short-phone compact HUD

Closed here: open item 6 (short phones).

- Cause: the compact HUD rules lived inside `@media (max-width: 640px) and (min-height: 700px)` together with the pinned rules, so phones under 700 px tall kept the full 127 px HUD (labels with hint words, the note line, 20 px numbers).
- Fix in `play.html`: the compact HUD look now sits in `@media (max-width: 640px)`; only the sticky and top rules stay in the 700 px query. No HTML, JavaScript, copy or rules change.
- 360 x 640 first view: picker label top -18 to 12 (whole), HUD 127 to 66 px (static, note line hidden), Attune cards 501 to 630 to 471 to 600 (whole), hand header 644 (off screen) to 614 (on screen). Play hand 472 to 518 after Attune, Buy 543 to 598 after Play hand. 375 x 667: Attune cards 472 to 601, hand header 615. 390 x 844: every value unchanged (HUD 214 to 281 sticky, Attune cards 599 to 731, hand header 745). Framed 640 x 360: compact HUD 0 to 66 static, Attune cards 231 to 339 whole. Safe insets 47/34 at 360 x 640: Attune cards 467 to 596, Play hand 519 to 565, Buy 535 to 590, all above the 606 home-bar line. 320 x 568: compact HUD 66 px, Attune cards whole, pickers still mostly above the top edge as before.
- `sw.js` cache `resonance-offline-v56`; new `tools/test_play_short_phone.py` (6 tests); ZIP v56 ready in `dist/resonance-demo-v56.zip` (629,736 B, SHA-256 `fdf11f21ee2fa5d749e08a5214e07ad6059ea19dac2ee9a4dd2578c2eb7c2dd7`). Report and before/after shots: `live/qa/short-phone-2026-12-31/`.
- Still open from the list above: items 2 (buy phase hand header), 4 (How to play pill between the pickers) and 5 (share block below the tutorial done state). The v56 ZIP needs Dave to upload it to itch; the live itch embed stays on v55 until then.

## Fourth pass (31 December 2026): buy hand header, How to play pill, tutorial share block, starter pack ZIP

Closed here: open items 2, 4 and 5, plus the starter pack ZIP. All items on the list are now closed (1 and 3 in the second pass, 6 in the third pass, 2, 4 and 5 here); item 7 (itch upload) is with Dave.

- Item 2, buy hand header: the `renderPhase` buy branch sets the hand zone header to `Played this turn` and the chip to `state.events.length` cards; Attune, Play cards and handoff keep `Your hand`, and round 2 Attune resets it. 360 x 640: header 55 to 73.3 (`Played this turn` / `4 cards`), box 79.3 to 201.1, Array 215.1 to 608.5, Buy 542.6 to 598.5, one line below the pinned step row. 375 x 667: 126.7 to 145. 390 x 844: 291.1 to 309.4. 1280 x 720: 415.2 to 434.9.
- Item 4, How to play pill: the pill moves out of `#mode-picker` into its own `.picker-help` row between the pickers inside a new `.picker-setup` wrapper. Phones: centered pill on a dashed rule, 94.6 to 128.6 x 129 to 231 at 360 x 640 (players label 132.6, buttons 155.6 to 218.3), 16 px clear of the players Selected badge; picker padding trimmed so the first view grows 12 px and the Attune cards stay whole (483.3 to 612.2; hand header top 626.2, was 614). 900 px and up: grid `1fr auto 1fr`, pickers 72 to 570.8 and 709.2 to 1208 at 1280 x 720 with the pill 584.8 to 695.2 x 103.7 to 137.7 centered; the family picker now clears the sticky header (top 84.6, was 39.6). 768 x 1024 keeps stacked rows with the pill row between them.
- Item 5, tutorial done share block: `fgRevealShare()` runs after `fgEnsure($("fg-done"))` in `fgEndRound` and scrolls so the done kicker lands at `safeTop + 10` when the share panel would sit below the fold. 360 x 640: y 71 to 205, kicker 10.5 to 31.6, buttons 176.6 to 340.6, share panel 390.6 to 607.5, `Copy demo invite` 544.5 to 590.5 (was panel 525 to 741, button 678 to 724 below the fold). 375 x 667: y 205, panel 390.6 to 585, button 522 to 568 (was 656 to 702, cut). 390 x 844 unchanged (y 71, button 685.3 to 731.3).
- Starter pack ZIP: `resonance-free-starter-pack.zip` rebuilt with the current A4 First Signal PDF (169,811 B, SHA-256 `b01f4023…`) in place of the old 169,273 B copy: 1,636,909 B, SHA-256 `0332ad5b61fc0120783186c52f5203e570def4ff7fe3a19be72413df0d9f0a9e`, 16 entries, names, order and metadata kept.
- `sw.js` cache `resonance-offline-v57`; new `tools/test_play_layout_fixes.py` (3 tests, 4 + 3 + 3 layouts); demo ZIP v57 ready in `dist/resonance-demo-v57.zip` (630,506 B, SHA-256 `1ba5cce4d856cf250388800ee309b532cce98bfe9503b292e8ce835f16dd9f89`). Report and before/after shots: `live/qa/layout-fixes-2026-12-31/`.
- Checks: `check_site.py` 2,050 checks, 0 errors; `test_check_site.py` 46 tests OK; browser tests (Chromium 161 headless): first game 5, second game 6, end screen 7, How to play 7, sound 7, iOS 6, short phone 6, layout fixes 3 = 47 tests OK; extracted ZIP v57: layout fixes 3 OK, short phone 6 OK.
- Left for Dave: upload `dist/resonance-demo-v57.zip` and the rebuilt `resonance-free-starter-pack.zip` to itch (the live embed stays on v55 and the live starter pack ZIP stays on the old copy until then); devlog 24 is still a draft; the live itch page keeps its current text. Not checked: WebKit/Safari, real phones, the live Pages copy after the push, 900 x 700 (family label 28 px better than the old stacked layout, outside the target sizes).

## Fifth pass (31 December 2026): short window 900 x 700

Closed here: the open note from the fourth pass (900 x 700 short window, family label under the sticky header).

- Cause: at 900 px wide the pickers sit side by side, but the full First turn guide card is 166 px tall, so at 700 px of height the Attune grid ended 40 px below the fold and `revealPickerTop()` scrolled the picker row 40 px up under the 73 px sticky header to keep both Attune cards whole (family picker top 51.5, label 51.5 to 67.7).
- Fix in `play.html`: `isShortPhone()` (`(max-width: 640px) and (max-height: 700px)`) becomes `isShortScreen()` (`(max-height: 700px)`, any width); it is used only for the starting `state.guideCompact`. On any screen 700 px tall or less the guide starts as its one-line bar (`Tip 1 of 4`, `Play a card`, `Show tip` 44 px), and `Show tip` still opens the full guide. No CSS, HTML, copy, rules or balance change.
- 900 x 700 after: y 609; header 0 to 73; family picker 85.5 to 157.7 (label 85.5 to 101.7; was 51.5 under the header), pill 104.6 to 138.6, players picker 78.7 to 164.4 (label 78.7 to 95); HUD 164.4 to 252.4; steps 252.4 to 302.4; card key 316.4 to 368.9; `Round 1: Attune` 380.9 to 430.8; guide bar 442.8 to 494.8 (52 px, was the 166.3 px card 408.8 to 575.1); Attune cards 504.8 to 607.7 whole (were 587.1 to 690); hand header 621.7 to 641.3 on screen (was 704 to 723.6, below the fold). Nothing sits under the header. After Attune Signal: y 815, Play hand 639.9 to 685.9 whole on screen. After Play hand: header `Played this turn` 375.0 to 394.6, Buy 638.2 to 684.2. Round 2: guide bar 306.0 to 358.0, Attune cards 368.0 to 470.9; `Show tip` opens the full guide 306.0 to 472.3 with the Attune cards 484.3 to 587.2 whole. First game tutorial done: y 61, kicker 248.5 to 269.6, share panel 506.3 to 627.2 (clear of the header).
- Nearby: 1280 x 700 now fits fully too (y 688, family 84.6 to 156.9, guide bar 430.3 to 482.3, Attune cards 492.3 to 597.5, hand header 611.5 to 631.1). Heights over 700 are unchanged (1024 x 768, 900 x 800, 1280 x 720, 1366 x 768, 1920 x 1080, 768 x 1024; full guide). 768 x 700 and 899 x 700 (stacked layout): the guide bar shows there too, labels clear of the header (83.7 and 97.3), Attune cards whole; the picker block's top padding still sits behind the header (box top 54.9 and 68.5).
- `sw.js` cache `resonance-offline-v58` (2,994 B, SHA-256 `530d91c3d52e2639e6abf36b5891f35c28eeab05927198c5bbe4d43e69f94614`); `play.html` 392,642 to 392,855 B (gzip -9 82,571 B, SHA-256 `07b8e110f366d46a20ea00846d417f13299d63549aa9a987ba8942e318ec27cf`); `tools/test_play_layout_fixes.py` gains `test_short_window_900x700_keeps_clear_of_the_header` (4 tests). Demo ZIP v58: `dist/resonance-demo-v58.zip` (630,596 B, SHA-256 `4ca755cdd6bb53f772f313d0905456ca747344c7f98963402be5b84d94856d48`), 37 files at the root, only `index.html` and `sw.js` differ from v57; v58 replaces v57 for the itch upload. Starter pack ZIP unchanged.
- Checks: `check_site.py` 2,050 checks, 0 errors; `test_check_site.py` 46 tests OK; browser tests (Chromium 161 headless): first game 5, second game 6, end screen 7, How to play 7, sound 7, iOS 6, short phone 6, layout fixes 4 = 48 tests OK; extracted ZIP v58: layout fixes 4 OK, short phone 6 OK. Report and shots: `live/qa/short-window-900x700-2026-12-31/`.
- Left for Dave: upload `dist/resonance-demo-v58.zip` (not v57) and the rebuilt `resonance-free-starter-pack.zip` to itch; devlog 24 is still a draft; the live itch page keeps its current text. Not checked: WebKit/Safari, real devices, the live Pages copy after the push, short windows under 650 px tall.

## Sixth pass (31 December 2026): tutorial share block quiet under the done buttons

Closed here: the unfixed half of open item 5 and the Tutorial nit on line 60 ("`SHARE THE FREE DEMO` sits directly under the done state and competes with the `Play the demo` button"). The fourth pass made the share block show on screen with the done state; this pass makes its visual weight match, so it no longer competes.

- Cause: the share block under the tutorial was still the normal dark gradient panel with a gold `.btn-primary` Copy demo invite button, the same gold fill as the gold Play Second game button (360 x 640: Play Second game 322 x 50 with a teal shadow; Copy demo invite 322 x 46 with a teal shadow and a gold glow). The First game done screen showed four large buttons in a column, two of them the same gold.
- Fix in `play.html` (CSS only, no HTML, JavaScript, copy, rule or balance change), keyed on the existing `html.first-game-open` class that `fgOpen()` adds and `fgClose()` removes: while a guided game (First game or Second game) is open, the share block under it is a quiet strip. Flat `#0B1428` panel (no radial gradients), padding 10 px 12 px 11 px on phones and 10 px 14 px 11 px on wide screens, 15 px radius, 3 px offset `rgba(242, 184, 75, .5)` shadow, 3 px top rail at 70% opacity; kicker pill 10.5 px with a transparent fill and a thin teal border; share line 13 px weight 600 `#C9D6EC` (contrast 12.5:1; was `clamp(15.5px, 1.6vw, 19px)` bold white); Copy demo invite transparent with white 13.5 px bold text, 1.5 px `rgba(255, 255, 255, .55)` border, no shadow and 44 px minimum height, still full width on phones; hover and press add only a faint white wash. The gold Play Second game and outline Play free demo buttons are untouched. High contrast mode keeps the quiet button high contrast as black fill, white text and white border. Leaving the guided game removes the class and the normal gradient panel with the gold button returns.
- 360 x 640 First game done: scroll y 205 (same); done kicker 10.5 to 31.6 and buttons 176.6 to 340.6 (same); share panel 390.6 to 607.5 (216.9 px) to 388.6 to 548.2 (159.6 px); share line 443.6 to 533.5 (15.5 px) to 429.6 to 484.2 (13 px); Copy demo invite 544.5 to 590.5 (46 px, `rgb(242, 184, 75)`) to 491.2 to 535.2 (44 px, `rgba(0, 0, 0, 0)`), box-shadow none and font 14 to 13.5 px. 375 x 667: panel 390.6 to 585.0 to 388.6 to 548.2, button 522.0 to 568.0 to 491.2 to 535.2. 390 x 844: panel 553.9 to 748.3 to 551.9 to 711.6, button 685.3 to 731.3 to 654.6 to 698.6. 900 x 700: panel 506.3 to 627.2 to 496.3 to 586.7, button 543.7 to 589.7 to 519.0 to 563.0. 1280 x 720: panel 511.5 to 642.6 (line 19 px) to 501.5 to 592.0 (line 13 px), button 554.1 to 600.1 to 524.3 to 568.3. Everything stays on screen at all five sizes; no sideways scroll; 0 console errors. Second game done at 360 x 640: panel 569.6 to 786.5 to 567.6 to 727.3, button 723.5 to 769.5 to 670.3 to 714.3, still below the fold as before. Back to title at 360 x 640: class removed, panel 215.4 to 432.3 (216.9 px), button 369.3 to 415.3 gold with its shadow and glow, gradient back, identical to v58.
- `sw.js` cache `resonance-offline-v59` (2,994 B, SHA-256 `cbad871efd172540cf6105d534a901e9c2c82d8f0282c100870db298df0c3ea9`); `play.html` 392,855 to 394,486 B (gzip -9 82,571 to 82,880 B, SHA-256 `624afbd2c898ce98bd158dddf4d66256dbe582ffe65e8fed7c3dc6dcc0140828`); `tools/test_play_layout_fixes.py` gains `test_tutorial_share_block_stays_quiet_under_the_done_buttons` (5 tests; fails on v58, passes on v59). Demo ZIP v59: `dist/resonance-demo-v59.zip` (630,905 B, SHA-256 `746348c031481954aef7be6eb0aaf70e371843f4efcfa67b140e10bdeb05817c`), 37 files at the root, only `index.html` and `sw.js` differ from v58; v59 replaces v58 for the itch upload. Starter pack ZIP unchanged. Report and shots: `live/qa/tutorial-share-2026-12-31/`.
- Checks: `check_site.py` 2,050 checks, 0 errors; `test_check_site.py` 46 tests OK; browser tests (Chromium 161 headless): first game 5, second game 6, end screen 7, How to play 7, sound 7, iOS 6, short phone 6, layout fixes 5 = 49 tests OK; extracted ZIP v59: layout fixes 5 OK, short phone 6 OK.
- Left for Dave: upload `dist/resonance-demo-v59.zip` (not v58) to itch; devlog 24 is still a draft; the live itch page keeps its current text. Not checked: WebKit/Safari, real devices, screen reader software, the live Pages copy after the push, short windows under 650 px tall, and the 768 x 700 / 899 x 700 stacked-layout picker top padding noted in the fifth pass (unchanged).

## Seventh pass (31 December 2026): short windows under 650 px tall

Closed here: the last layout note from the fifth and sixth passes ("short windows under 650 px tall, and the 768 x 700 / 899 x 700 stacked-layout picker top padding").

- Cause: short desktop and stacked windows used the full-height HUD (87.9 to 102.2 px) and the same picker, step and guide spacing as tall screens, so `revealPickerTop()` scrolled the picker block under the 73 px sticky header to keep both Attune cards on screen: the `CHOOSE FAMILY` label sat under the header at 1280 x 600 (box top 77.6), 1024 x 600 (61.5), 900 x 600 (67.5), 768 x 600 (-45.1, label -16.3) and 768 x 650 (4.9, label 33.7), and the hand header fell below the fold (604.5, 604.5, 603.7, 603.5, 653.5). At 768 x 700 and 899 x 700 the full HUD pushed the picker box top padding behind the header (54.9 and 68.5). At 360 x 600 the label was cut at the top edge (-2.2, box top -10.2) and the hand header was at 604.2.
- Fix in `play.html` (CSS only, no HTML, JavaScript, copy, rule or balance change): the compact HUD query becomes `@media (max-width: 640px), (max-width: 899px) and (max-height: 700px)`, so stacked windows 700 px tall or less get the 66.5 px compact HUD and the picker box starts 12 px under the header again. The round 1 Card key waits for round 2 (`display: none` until `.is-after-round-1`) at `(max-height: 650px) and (min-width: 641px)` and at `(max-height: 700px) and (min-width: 641px) and (max-width: 899px)`; it returns from the first Buy, and 900 x 700 keeps the round 1 key. New short-window rules close the gaps between the pickers, steps, guide and cards in three steps (650 px tall on any width above 640 px; 620 px and 580 px tall on stacked 641 to 899 px windows), and a phone rule trims the same gaps at 640 px wide and 620 px tall or less. Tap targets keep 44 px.
- 1024 x 600 after: scroll y 647 (was 665); header 0 to 73; family picker 84.5 to 152.8 (was 61.5 to 129.8 under the header); `Round 1: Attune` 311.1 to 364.1 (was 359.7 to 412.6); guide bar 370.1 to 422.1 (was 424.6 to 476.6); Attune cards 428.1 to 532 whole (were 486.6 to 590.5, cut); hand header 546.0 (was 604.5, below the fold); round 1 Card key hidden. 1280 x 600: family box top 84.6 (was 77.6), cards 427.8 to 533, hand header 547.0 (was 604.5). 900 x 600: family 85.5 (was 67.5), cards 423.3 to 526.2, hand header 540.2 (was 603.7). 768 x 600: family box top 84.9 (was -45.1), HUD 66.5 (was 102.2), cards 450.3 to 553.2, hand header 563.2 (was 603.5). 768 x 650: family box top 84.9 (was 4.9; label 107.7 to 124.0, was 33.7 under the header), cards 470.3 to 573.2 whole (were 536.6 to 639.5, cut), hand header 587.2 (was 653.5). 768 x 700: family box top 84.9 (was 54.9; label 113.7 to 130.0, was 83.7), HUD 66.5 (was 102.2), cards 516.3 to 619.2, hand header 633.2 (was 703.5, below the fold). 899 x 700: family box top 85.5 (was 68.5; label 114.3 to 130.6, was 97.3), cards 517.8 to 620.7, hand header 634.7 (was 699.2). 360 x 600: family box top 11.8 and label 17.8 to 34.8 (was -10.2 and -2.2, cut at the top), HUD 62.5 (was 66.5), cards 457.3 to 584.2 whole (were 461.3 to 590.2, cut), hand header 592.2 (was 604.2, below the fold). 768 x 568: cards 431.3 to 534.2 whole; 899 x 650: cards 471.8 to 574.7 whole; 640 x 600: label 33.0, cards 377.4 to 488.4, hand header 496.4. After Attune Signal, Play hand shows whole on screen at every checked size; the buy phase header `Played this turn` with the chip `4 cards` and the Buy button show whole; round 2 resets the header to `Your hand`, brings the Card key back, keeps the compact guide and opens Show tip with the cards whole. 360 x 640, 900 x 700, 1280 x 720 and 768 x 1024 are unchanged (full HUD, full guide, round 1 Card key where it showed before). No sideways scroll and 0 console errors at every size.
- `sw.js` cache `resonance-offline-v60` (2,994 B, SHA-256 `7f68e059882b5072b4573a412a6e36b2bfb7d4b5c58e3fe80b1dd08d12fcd3ce`); `play.html` 394,486 to 397,517 B (gzip -9 82,880 to 83,604 B, SHA-256 `657f23a7b24f7c10a795cd50f6d6d864af184c005c5396e4504e12672ea5db84`); `tools/test_play_layout_fixes.py` gains `test_short_windows_under_650_fit_like_phones` (6 tests; fails on v59 in 8 of 9 short sizes, passes on v60). Demo ZIP v60: `dist/resonance-demo-v60.zip` (631,633 B, SHA-256 `7694e407d78af1585643bf062f9f0f095b4c42094286095146596f70d34f1d1f`), 37 files at the root, only `index.html` and `sw.js` differ from v59; v60 replaces v59 for the itch upload. Starter pack ZIP unchanged. Report and before/after shots: `live/qa/short-windows-2026-12-31/`.
- Checks: `check_site.py` 2,050 checks, 0 errors; `test_check_site.py` 46 tests OK; browser tests (Chromium 161 headless): first game 5, second game 6, end screen 7, How to play 7, sound 7, iOS 6, short phone 6, layout fixes 6 = 50 tests OK; extracted ZIP v60: layout fixes 6 OK, short phone 6 OK.
- Left for Dave: upload `dist/resonance-demo-v60.zip` (not v59) to itch; devlog 24 is still a draft; the live itch page keeps its current text. Not fixed here: very short phones 360 x 568 and 320 x 568 still cut the family picker at the top (box top -14.2 and -64.8, labels -8.2 and -58.8), landscape windows 500 px tall or less without a frame, and heights under 568 px at 900 px wide and above. On short windows the phase heading can sit partly under the pinned step row after Attune or in round 2, as in v59; the action and cards stay clear. Not checked: WebKit/Safari, real devices, screen reader software, the live Pages copy after the push.

## Eighth pass (31 December 2026): family picker on 360 x 568 and 320 x 568

Closed here: the very short phone note from the seventh pass ("very short phones 360 x 568 and 320 x 568 still cut the family picker at the top").

- Problem: after Play free demo the page scrolled to the Attune cards (`revealPickerTop()` adds a second scroll when the cards do not fit with the picker at the top). At 360 x 568 the scroll was 790 px, the family picker box sat at -14.2 to 62.6 and the `CHOOSE FAMILY` title at -8.2 to 8.8. At 320 x 568 the scroll was 872 px, the family picker box sat at -64.8 to 27, the title at -58.8 to -41.7 and the card names at -26.7 to -12.9, so both family cards were off screen and could not be read or tapped. Shots: `live/qa/small-phone-picker-2026-12-31/before-360x568-first.png` and `before-320x568-first.png`.
- Fix in `play.html` (CSS only, no HTML, JavaScript, copy, rule, art or balance change): new `@media (max-width: 640px) and (max-height: 580px)` block closes up the family and player pickers, the HUD, the turn steps, the phase heading, the compact guide and both Attune cards so the whole first view fits at 568 px tall, with pick buttons at 46 px or taller. The picker title line-height drops to 1.3, the bar top padding to 4 px (family) and 1 px (players), and each bar gets a 12 px row gap so the `Selected` badge clears the title instead of overlapping it. Cards use 7 px top and 2 px bottom padding, 11.5 px names and 10.5 px sub text. A `@media (max-width: 359px) and (max-height: 580px)` step trims the 320 px cards to 7 px side padding and 10 px sub text so both family subs fit one line. HUD padding 3 px 13 px 4 px; turn steps padding 3 px top with 3 px 4 px items; turn area top 3 px; phase title 17 px with no top margin, phase bottom margin 3 px, description 12.5 px / 1.3 with 2 px top margin; compact guide bottom margin 3 px; Attune card padding 5 px 8 px, gap 1 px, badge padding 2 px 6 px, title 12 px, gain 11 px, description 11.5 px / 1.25; Attune panel bottom margin 6 px and hand zone top margin 6 px.
- 360 x 568 after: scroll y 764 (was 790); family picker 11.8 to 88.1 (was -14.2 to 62.6), title 15.8 to 29.8 (was -8.2 to 8.8), CREW and ARCHITECT cards 42.1 to 88.1, 1 PLAYER and 2 PLAYERS cards 149.4 to 200.8, Selected badge text 34.1 to 45.1 clear of the title, Attune cards 403.8 to 510.4 whole, hand header 516.4 to 534.7 on screen (was 566.2, 1.8 px visible). 320 x 568 after: scroll y 795 (was 872); family picker 12.2 to 88.5 (was -64.8 to 27), title 16.2 to 30.2 (was -58.8 to -41.7), cards 42.5 to 88.5 and 149.8 to 200, badge text 34.5 to 45.5 and 141.8 to 152.8, Attune cards 419.3 to 534 whole, hand header 540 to 558.3 on screen (was 565.8, 2.2 px visible). Every card is 46 px or taller at both sizes, no card text is clipped, no text blocks overlap, and the pickers, pill and HUD do not overlap. Tapping ARCHITECT, 2 PLAYERS, CREW and 1 PLAYER updates `aria-pressed`, moves the Selected badge and keeps the whole picker on screen. No sideways scroll and 0 console errors.
- Unchanged: 414 x 896 (family picker 11.7 to 90.5, title 20.7 to 34.7, Attune cards 611.3 to 742.7, hand header 756.7) and 1280 x 720 (family picker 84.6 to 156.9, title 85.6 to 98.6, Attune cards 590.1 to 695.3, hand header 709.3), the same numbers as v60. 360 x 600 and 360 x 640 are outside the new 580 px query and keep their v60 spacing.
- `sw.js` cache `resonance-offline-v61` (2,994 B, SHA-256 `63df1a1012d0a081326e973a2f7895c89dd79c27746598856cbb031d01c04aaf`); `play.html` 397,517 to 399,137 B (gzip -9 83,604 to 83,827 B, SHA-256 `f572bf7a0129d80f892eb70c81661a2e0acd0ca3b5c98a12c61b25100496ff6b`); new test `tools/test_play_small_phone_picker.py` (2 tests: fails on v60 at 360 x 568 and 320 x 568 with `family is cut at the top (-14.2)` and `(-64.8)`, passes on v61). Demo ZIP v61: `dist/resonance-demo-v61.zip` (631,965 B, SHA-256 `9bf48a864f116d44be24438d7a7921192c39c1fa6c7f2b4217e49307b0347467`), 37 files at the root, only `index.html` and `sw.js` differ from v60; v61 replaces v60 for the itch upload. Starter pack ZIP unchanged. Report and before/after shots: `live/qa/small-phone-picker-2026-12-31/`.
- Checks: `check_site.py` 2,050 checks, 0 errors; `test_check_site.py` 46 tests OK; browser tests (Chromium 161 headless): first game 5, second game 6, end screen 7, How to play 7, sound 7, iOS 6, short phone 6, layout fixes 6, small phone picker 2 = 52 tests OK; extracted ZIP v61: layout fixes 6 OK, short phone 6 OK, small phone picker 2 OK.
- Left for Dave: upload `dist/resonance-demo-v61.zip` (not v60) to itch; devlog 24 is still a draft; the live itch page keeps its current text. Not fixed here: landscape windows 500 px tall or less without a frame, heights under 568 px at 900 px wide and above, and the phase heading partly under the pinned step row on short windows after Attune or in round 2 (same as v59 and v60). Not checked: WebKit/Safari, real devices, screen reader software, the live Pages copy after the push.
