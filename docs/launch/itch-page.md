# Resonance: itch.io page sheet and asset pack

*Update (31 December 2026, short window 900 x 700 fix, cache v58, demo ZIP v58 ready):* the First turn guide now starts as its one-line bar on any screen 700 px tall or less (`isShortScreen()`), so the 900 x 700 short desktop window fits on the first view. Before, the full guide pushed the Attune cards 40 px below the fold and the page scrolled the picker row under the sticky header; the `CHOOSE FAMILY` label sat at 51.5 under the 73 px header. Now at 900 x 700 the family picker sits at 85.5 to 157.7, the players picker at 78.7 to 164.4, the How to play pill at 104.6 to 138.6, the guide bar at 442.8 to 494.8, both Attune cards at 504.8 to 607.7 whole and the Your hand header at 621.7 to 641.3. `Show tip` still opens the full guide. 1280 x 700 fits fully too; heights over 700, phones and tablets are unchanged. No CSS, HTML, rules, copy, balance or itch page text change. `sw.js` cache is `resonance-offline-v58`. Dave: upload `dist/resonance-demo-v58.zip` (630,596 B, SHA-256 `4ca755cdd6bb53f772f313d0905456ca747344c7f98963402be5b84d94856d48`) instead of v57 as the HTML5 file, tick "This file will be played in the browser", delete the old upload, save; the rebuilt `resonance-free-starter-pack.zip` note below is unchanged. Tests: `tools/check_site.py` 2,050 checks, 0 errors; `tools/test_check_site.py` 46 tests OK; 48 Chromium browser tests OK (WebKit not installed here). Report: `live/qa/short-window-900x700-2026-12-31/short-window-900x700-2026-12-31.md`. No devlog post and no live itch page change.

*Update (31 December 2026, layout fixes, cache v57, demo ZIP v57 ready):* three layout fixes in the free demo. (1) The buy phase hand header now reads `Played this turn` with the played card count instead of `Your hand, 4 cards` above `Hand played: 4 cards played.`, and stays on screen at 360 x 640, 375 x 667 and 390 x 844. (2) The `How to play` pill now has its own centered row between the pickers, on a dashed rule on phones, and sits between the two side-by-side pickers on screens 900 px wide and up; it no longer looks like part of the players picker. (3) When the First game ends, the done heading, its buttons and the whole `Share the free demo` block show on screen together at 360 x 640 and 375 x 667; before, the share button sat below the fold. No rules, copy, balance or itch page text change. `sw.js` cache is `resonance-offline-v57`. The rebuilt `resonance-free-starter-pack.zip` now holds the current A4 First Signal PDF (169,811 B, SHA-256 `b01f4023…`): 1,636,909 B, SHA-256 `0332ad5b…`. Dave: upload `dist/resonance-demo-v57.zip` (630,506 B, SHA-256 `1ba5cce4d856cf250388800ee309b532cce98bfe9503b292e8ce835f16dd9f89`) as the HTML5 file, tick "This file will be played in the browser", delete the old upload, save; and re-upload `resonance-free-starter-pack.zip` in place of the older copy. Tests: `tools/check_site.py` 2,050 checks, 0 errors; `tools/test_check_site.py` 46 tests OK; 47 Chromium browser tests OK (WebKit not installed here). Report: `live/qa/layout-fixes-2026-12-31/layout-fixes-2026-12-31.md`. No devlog post and no live itch page change.

*Update (31 December 2026, short-phone compact HUD, cache v56, demo ZIP v56 ready):* the free demo now uses the compact HUD on every phone width. On phones under 700 px tall the HUD sits in the page flow (not pinned), so at 360 x 640 the first view after tapping Play shows the whole Choose family label, both pickers, a 66 px HUD, the one-line guide, both Attune cards whole and the Your hand header on screen; the 127 px HUD and the cut picker label are gone. 375 x 667 fits the same way. Phones 700 px tall or more (390 x 844) are unchanged, and desktop and tablet keep the full HUD. The framed 640 x 360 embed also gets the compact HUD. No rules, copy, balance or itch page text change. `sw.js` cache is `resonance-offline-v56`. The Short and Full descriptions below need no change for this build. Dave: upload `dist/resonance-demo-v56.zip` (629,736 B, SHA-256 `fdf11f21ee2fa5d749e08a5214e07ad6059ea19dac2ee9a4dd2578c2eb7c2dd7`) as the HTML5 file, tick "This file will be played in the browser", delete the old upload, save. Tests: `tools/check_site.py` 2,050 checks, 0 errors; `tools/test_check_site.py` 46 tests OK; 44 Chromium browser tests OK (WebKit not installed here). Report: `live/qa/short-phone-2026-12-31/short-phone-2026-12-31.md`. No devlog post and no live itch page change.

*Update (30 December 2026, devlog 24, page text for the free demo only, First Signal A4 PDF rebuilt):* new `docs/devlog-24.md` for the live v55 build: the phone display switches moved behind one `Display` chip so the title screen starts 121 px higher (186 to 65 px at 390x844), and a quiet 8 s music bed made in code plays under the six short sounds, started on the first tap and muted by the same Sound switch. Title `a higher title screen and a quiet music bed`, body 204 words. Draft only: Dave posts it from the mizeandmagic account. The Short description and the Full description below are rewritten to name only what a player can do today: the browser demo in a phone browser and the First Signal print-and-play demo. They drop the prices, the three packs, the order path, the full game, dates, the campaign line and the extra PDFs and ZIP. The live itch page keeps its current text until Dave pastes the two fields. `Resonance_First_Signal_Starter_Pack.pdf` (A4) is rebuilt from the current `pack/build_pack.py` and fonts with the 23 December print fixes: 5 pages A4, 169,811 B, SHA-256 `b01f4023403e6bd126510fd040831aebeb159c951bb03dc4b969fae17a129173`; all 27 cards checked with no cut text; renders match the earlier live copy. The US Letter file is unchanged (6 pages). Devlog note and upload size updated below. No game code, `sw.js`, cache, store page, store price, Slide City or itch.io change.

*Update (30 December 2026, phone Display chip, music bed, cache v55, demo ZIP v55 ready):* the free demo now has one small `Display` chip in the phone header instead of the 121 px Display bar, so the title hero starts at the header edge (65 px at 390x844 instead of 186 px) and fills the first phone screen; the chip opens the same Reduce motion, Sound and High contrast switches. A quiet 8 s music loop made in code now plays under the six cues, at low volume, starting only after the first tap and muted by the same Sound switch. It also carries the 30 December fixes: end screens no longer open under the pinned step row and HUD, a wrong Attune scrolls its coach into view on phones, and the phone first turn drops the Card key until round 2. `sw.js` cache is `resonance-offline-v55`. Tests: `tools/check_site.py` 2,050 checks, 0 errors; `tools/test_check_site.py` 46 tests OK; 6 browser test files, 38 tests OK in Chromium (WebKit not installed here). Dave: upload `dist/resonance-demo-v55.zip` (629,652 B, SHA-256 `be6deba101a09249cd604d50d0a8f4cb8f1132feada0f7735f07225482a6ad98`) as the HTML5 file, tick "This file will be played in the browser", delete the old upload, save. Details: `docs/launch/itch-store-2026-12-27.md`, section 24, and `live/review-2026-12-30/review.md`.

*Update (28 December 2026, iPhone and Safari support, cache v53, demo ZIP v54 ready):* the free demo now works on iPhone and Safari, not only Chrome. Head tags add `viewport-fit=cover`, the Apple home-screen tags and a 180 x 180 `icon-180.png` apple-touch-icon, and the manifest lists that icon next to the existing name, short name, standalone display, theme colour and black background. The play page uses the top and bottom safe-area insets for the header, the game panel, sticky bars, buttons and the How to play panel, turns off page bounce (`overscroll-behavior: none`) and keeps `touch-action: manipulation` so a tap does not start a double-tap zoom. Sound starts on the first tap: the audio context resumes and plays one tiny silent unlock buffer, later taps retry resume, and every audio call is wrapped so audio failure never breaks the demo and shows no error. A short-phone layout keeps the title buttons, hand cards and Skip above the bottom inset on 360 x 640. All browser tests now run in Chromium and WebKit (the Safari engine Playwright ships) at 390 x 844 and 360 x 640: First game 5, Second game 6, sound 6, end screen 7, How to play 7 and the new iPhone test 6 all pass in both engines. `tools/check_site.py` passes 2,050 checks with 0 errors and `tools/test_check_site.py` passes 46 tests; both cover the new iOS tags, insets, icon and cache. The site is at cache `resonance-offline-v53` (32 cached files, adds `icon-180.png`). Dave: upload `resonance-demo-v54.zip` (627,030 B, SHA-256 `a88bf04bfbff93fa7114f019ec83077588ce0633ae8c9f6c8fd0cae979f6031a`) from `docs/launch/itch-store-2026-12-27/` as the HTML5 file, tick "This file will be played in the browser", delete the old upload, save. Only a real iPhone can confirm the true full-screen home-screen launch, the real notch and home-bar margins, audible first-tap sound and Safari's double-tap feel. Details: `docs/launch/itch-store-2026-12-27.md`, section 23.

*Update (28 December 2026, guided Second game, full game panel, cache v52, demo ZIP v53 ready):* the free demo now has a `Second game` after the `First game`. It unlocks only after First game is done: a fresh visit still offers only `First game` on the title screen. Second game is a short guided three-turn encounter that teaches one new rule, mission objectives. Both guided games open at the top of the game panel with the hand cards in view, also when Second game starts from the First game summary. A mission card at the top reads `Signal Finish` and says: `A mission adds one extra goal to the run. Meet it to complete the mission.` The objective is `Choose Attune Signal on the final turn, then hold Harmony above the threat.` The prompts are one tap each (`Pick a card`, `Set Harmony` or `Set Signal`, `Play a hand`, `Watch the threat`), and a wrong Attune tap only shows a hint. The summary keeps the First game style: `Second game complete`, `You held Harmony and met the mission.`, Harmony 11, Dissonance 3, after 3 turns, then `Play free demo` or `Back to title`. After the last guided game a short `What the full game has` panel shows three facts: `9 missions` (6 mission cards and 3 solo missions), `4 player co-op` (1 to 4 players at one table) and `150 card faces` (90 base, 30 Deep Sky and 30 Aurora Wake). Its one link button `Get the full game` reads from `PAYMENT_URL`. While `PAYMENT_URL` is empty the button stays hidden and the panel still shows. `PAYMENT_URL` stays empty. Each guided game keeps its own once-only local flag. Free Play, saves, scores, daily texts and the end screen are unchanged. The site is at cache `resonance-offline-v52`. Dave: upload `resonance-demo-v53.zip` (609,501 B, SHA-256 `daf8d042d2eea906992cd64d6f2c5a1d034adb9310477bb200b0019314e6024e`, 36 files, now includes `payment-config.js`) from `docs/launch/itch-store-2026-12-27/` as the HTML5 file, tick "This file will be played in the browser", delete the old upload, save. Details: `docs/launch/itch-store-2026-12-27.md`, section 22.

*Update (28 December 2026, guided First game, cache v51, demo ZIP v52 ready):* a fresh visit to the free demo now offers a `First game` button on the title screen next to `Play free demo`. It opens a short guided two-turn encounter with a tiny turn counter (`Turn 1 of 2`) and one goal line at the top of the game: `Hold Harmony above the threat until the round ends.` The game asks for one tap at a time: pick a card, set Harmony, play a hand, then watch the threat. A wrong Attune tap only shows a hint and adds nothing. `Skip` returns to the title at any time. The game ends with `You held Harmony above the threat.`, Harmony 6, Dissonance 2 after 2 turns, then offers `Play free demo` or `Back to title`. It uses the real card, Attune and Resonance rules, changes no rules or balance, and never changes a real save or score. A local flag means the offer shows once only. The normal `Play free demo` path is unchanged. The site is at cache `resonance-offline-v51`. Dave: upload `resonance-demo-v52.zip` (606,688 B, SHA-256 `ca808e6e706e50f75207fad4e843977ecf3cc22e8dfaf345f536e312cb31d85d`) from `docs/launch/itch-store-2026-12-27/` as the HTML5 file, tick "This file will be played in the browser", delete the old upload, save. Details: `docs/launch/itch-store-2026-12-27.md`, section 21.

*Update (28 December 2026, demo sound layer, cache v50, demo ZIP v51 ready):* the free demo now has six short sounds made in code with the Web Audio API: oscillators and one short noise burst, no audio files and no downloads. A card pick gives a quick rising click when you tap an Attune card or buy a card. Playing a hand gives a soft noise brush, and each Harmony gain adds a short rising chime. A wrong Attune or a round-end Dissonance tick gives a low threat tick. The end screen plays a three-note win chord or a falling loss tone. Every sound ends within 145 ms. A new `Sound` switch sits in the Display settings bar next to `Reduce motion`. It starts on, keeps your choice in local save, and mutes every sound when off. Audio starts only after your first tap or key press. Game rules and balance are unchanged. The site is at cache `resonance-offline-v50`. Dave: upload `resonance-demo-v51.zip` (601,227 B, SHA-256 `76c5279f46f99b34ed8fc70742e919a35c14468dbca4b13d08e08492d89dc094`) from `docs/launch/itch-store-2026-12-27/` as the HTML5 file, tick "This file will be played in the browser", delete the old upload, save. Details: `docs/launch/itch-store-2026-12-27.md`, section 20.

*Update (28 December 2026, demo end screen, cache v49, demo ZIP v50 ready):* the free demo now ends on one clear end screen for a win or a loss. It shows a kicker (`Demo complete · Solo win`, `Demo over · Solo loss`, `Demo complete · Hot seat win` or `Demo over · Hot seat loss`), a short heading (`You held the line.` or `The wave hit the ring.`), the result in one line (`You won: Harmony reached 70 before Dissonance reached 9.`, `You lost: Dissonance reached 9 with Harmony at 31.`, `Both players won: ...` or `Both players lost: ...`), three short stats (`Rounds`, `Cards bought`, `Harmony reached`, for example `7`, `6`, `70 / 70`), a gold `Play again` button, a `How to play` link that opens the existing rules panel, and an outlined `Copy link` button that copies `https://beli7393.github.io/resonance-play/play.html` and shows `Copied` for 4 seconds. There are no social logins, no share targets and no posting on the end screen. `Play again` restarts with the same player count (solo or 2 players). The screen keeps the existing look, fits 360 x 640 and 390 x 844 with no cut-off, and works with keyboard and screen reader (focus moves to the heading, Tab reaches each control, and the result and stats are read aloud). Game rules and balance are unchanged. The site is at cache `resonance-offline-v49`. Dave: upload `resonance-demo-v50.zip` (959,623 B, SHA-256 `a66707d3b6cb3ad25e61dfd058825a855346919d44afefedc1c7f6f0fdc0c79d`) from `docs/launch/itch-store-2026-12-27/` as the HTML5 file, tick "This file will be played in the browser", delete the old upload, save. Details: `docs/launch/itch-store-2026-12-27.md`, section 19.

*Update (28 December 2026, How to play panel, cache v48, demo ZIP v49 ready):* the free demo now has a `How to play` button on the title screen (under `Play free demo`) and in the `Choose players` picker. It opens a short panel with four one-line rules before the first pick: `Spend Signal to buy cards from the Array row.`, `Cards work better together when you play the same band.`, `The crew shares one goal.` and `Win the mission before the threat reaches the end.` One gold `Close` button, `Escape` or a backdrop click closes it, and focus returns to the button that opened it. The panel traps no focus and fits 360 x 640 and 390 x 844 with no inner scroll. The site is at cache `resonance-offline-v48`. Dave: upload `resonance-demo-v49.zip` (959,387 B, SHA-256 `449622322be668e7347013521e6c0e6a2d19779cb0579193cd22468a02f625fb`) from `docs/launch/itch-store-2026-12-27/` as the HTML5 file, tick "This file will be played in the browser", delete the old upload, save. Details: `docs/launch/itch-store-2026-12-27.md`, section 18.

*Update (27 December 2026, picker polish, cache v47, demo ZIP v48 ready):* the demo pickers now show the selected choice clearly: a dark card, a gold ring and a gold `Selected` badge with a check mark. Both pickers get this: `Choose family` (CREW or ARCHITECT) and `Choose players` (1 PLAYER or 2 PLAYERS). The `Play free demo` button has a white and gold focus ring for keyboard use, and Play moves focus to the selected picker control instead of dropping it. Enter or Space picks a choice, and the arrow keys switch to the other choice in the same picker. Focus stays on the picked control. The layout is unchanged at 390 x 844 and works at 360 px wide. The site is at cache `resonance-offline-v47`. The link check found all 25 file links on the demo and all 72 download links in the public docs live (HTTP 200, same bytes as the repo), and no buyer or wholesale link in public files. Dave: upload `resonance-demo-v48.zip` (957,739 B, SHA-256 `6b3803a898f69c31f84c7f64ed362c705c5ac4e4ff98c66d38a4440a85a56794`) from `docs/launch/itch-store-2026-12-27/` as the HTML5 file, tick "This file will be played in the browser", delete the old upload, save. Details: `docs/launch/itch-store-2026-12-27.md`, section 17.

*Update (27 December 2026, demo title screen, cache v46, demo ZIP v47 ready):* the free demo now opens on a title screen: the `RESONANCE` title, the line `A 1-4 player co-op deck-builder`, and one gold `Play free demo` button. Play hides the title screen and lands on the crew and player choices with the Attune cards in view. The home page demo frame and the itch.io embed open on the same title screen. The site is at cache `resonance-offline-v46`. Dave: upload `resonance-demo-v47.zip` (957,137 B, SHA-256 `aaad7d4561a73b2bf3649922cfef4f93a406c65754428bfda17bd028106e31e6`) from `docs/launch/itch-store-2026-12-27/` as the HTML5 file, tick "This file will be played in the browser", delete the old upload, save. Details: `docs/launch/itch-store-2026-12-27.md`, section 16.

*Update (27 December 2026, paid ZIPs rebuilt for home printing):* the 40 sheet PDFs (cards, tiles, crew boards, quick-reference cards) now carry 1.0 mm bleed past every cut line, and sheet headers and the rotated US Letter sheet label sit inside the 5.0 mm printable margin. New paid ZIP sizes and SHA-256 fingerprints are in the Core game uploads table below: CREW 3,145,632 B `977a82c78f1ec6083dec5bc56011225436f5845f23cbb0a31ea3116db480fbf7`, ARCHITECT 4,843,484 B `acdcc66f503cb5bda48ff61fd01ad89171d57dab4890a96f8f9b461fca6c4fba`, BROADCAST 7,780,612 B `44a004f8463346415074290060db910a78accbb7d2c06980d5bb111695c39f69`. File counts, sheet counts, pages and prices are unchanged.

**Update (27 December 2026, reviewers page live):** the public reviewers page is live at https://beli7393.github.io/resonance-play/press/reviewers.html. It puts the fact sheet, the free browser demo, the free First Signal print file, the 15-PDF starter pack, the free BROADCAST review copy request line and 3 press images on one page. The Full description below lists it under "more links".

**Update (27 December 2026, devlog 4 live and demo ZIP v46 ready; site at cache v45):** Dave posted the fourth itch.io devlog, "print first signal free: the starter pack, the teach-along and the print link": https://mizeandmagic.itch.io/resonance-free-demo/devlog/1919995/print-first-signal-free-the-starter-pack-the-teach-along-and-the-print-link (title and body as written in `docs/launch/devlog-4-2026-12-27.md`; body text only, the lead image did not attach). Live: HTTP 200 checked 27 December 2026; the itch devlog index lists all 4 posts, this post first. Site now at cache `resonance-offline-v45`: `play.html` (327,883 B, SHA-256 `1e831f988564b5aff80bc0ec21a417c502a3268f15375420c3c4d74d74af6898`) shows the Next step fold in the first result screen on phones (it sits right under the score boxes, before Share your result) and, in a short frame such as the itch embed (640 x 360), opens the Next step fold and scrolls the panel with the gold print button into view. Dave: upload `resonance-demo-v46.zip` (958,213 B, SHA-256 `e70ad91649b65e6fd88f62e232643b4e6c2e3f5548af91a543a8225f1caea34a`) from `docs/launch/itch-store-2026-12-27/` as the HTML5 file, tick "This file will be played in the browser", and delete the old upload.

**Update (27 December 2026, devlog 4 draft):** new draft `docs/launch/devlog-4-2026-12-27.md` (title `print first signal free: the starter pack, the teach-along and the print link`, body 234 words, title and body together 247) for the free print path: the 15-PDF starter pack upload `22022115`, the First 10 Minutes teach-along and the free print link on the demo result screen. Lead image: `docs/launch-shots/resonance-devlog4-lead-1280x720.png` (1280 x 720 PNG, 478,778 B, SHA-256 `a113aeff3d3a0a4808b4823743380e20b8ceb0fa7080befd36ebf87fe57c0ff5`). Not posted; Dave posts it from the mizeandmagic account, then the post URL goes in the devlog table below.

**Update (27 December 2026, v45 live on itch; site at cache v44):** Dave uploaded `resonance-demo-v45.zip` and deleted the v44 upload. Checked 27 December 2026: the page embeds upload `22023601` (frame `index.html` 326,188 B with `Print the free First Signal game`; frame `sw.js` 3,127 B, cache `resonance-offline-v44`), opens at scroll 328 on the turn steps bar, and a guided run inside the embed reaches `You held the line.` with the Next step fold `Print free or order` (print link 254 x 61 px in a new tab, order link 254 x 46 px). itch now matches the site build (cache v44). Details: `docs/launch/itch-store-2026-12-27.md` section 14.

**Update (27 December 2026, v45 demo ZIP ready; site at cache v44):** the site is at cache `resonance-offline-v44` and the demo result Next step panel now leads with the free print link `Print the free First Signal game (5 pages)`. Dave: upload `resonance-demo-v45.zip` (957,776 B, SHA-256 `3a2ada69c26b1e053eb701715d9ec53585bf8b811eb1e744fa5bbc77e85f50a6`) from `docs/launch/itch-store-2026-12-27/` as the HTML5 file, tick "This file will be played in the browser", remove the old upload (`22022101`, v44 ZIP) if itch lists both, save. Then check the page: frame `index.html` about 326,188 B (zip 326,101 B plus itch's tag), frame `sw.js` 3,127 B with cache `resonance-offline-v44`, frame opens at scroll 328 with no cut strip. The Full description below needs no change. See section 13 of `docs/launch/itch-store-2026-12-27.md`. Also new on the site only: `learn.html` has a free print-and-play box with First Signal, First 10 Minutes and the 15-PDF starter pack ZIP.

**Update (27 December 2026, v44 and 15-PDF starter pack live on itch; site at cache v44):** Dave uploaded `resonance-demo-v44.zip` and replaced the starter pack with the 15-PDF copy. Checked 27 December 2026 on the live page: the embed plays upload `22022101` (frame 640 x 360 opens at scroll 328 with `tidyFramedTop`, cache `resonance-offline-v43`, no cut strip) and the description names 15 free pdfs and the First 10 Minutes sheet. The site is now at cache `resonance-offline-v44`: the demo result Next step panel leads with a free gold link `Print the free First Signal game (5 pages)` (live A4 PDF, new tab) above `Order the print-and-play game`, the phone fold summary reads `Print free or order`, and the result footer says `Starter pack ZIP (15 PDFs)` and `Free quick-start sheet for the full game (1 page PDF)`. The Full description below needs no change for this build. The next demo ZIP (v45) waits for 3 builds on the site as usual.

**Update (27 December 2026, v44 demo ZIP ready and starter pack refreshed):** the site is at cache `resonance-offline-v43` (the framed demo opens on a clean block edge). Dave: upload `resonance-demo-v44.zip` (957,576 B, SHA-256 `2635572b44f346a0cf69538a41189f8e5eb122a674f94415c2370015d2761bad`) from `docs/launch/itch-store-2026-12-27/` as the HTML5 file, tick "This file will be played in the browser", remove the old demo upload if itch lists both, save. The v44 ZIP holds the v43 build, so the itch embed loses the 20 px cut strip at the top (see section 10 of `docs/launch/itch-store-2026-12-27.md`). Also new: `resonance-free-starter-pack.zip` now holds 15 free PDFs (1,635,881 B, SHA-256 `1536ab3140b8f35d90392651b17b7a2a5faef6939347e28989d25f75c50ef04e`): it adds the First 10 Minutes teach-along for First Signal (A4 and US Letter) and a START-HERE sheet that opens with the first printed game. Re-upload it to itch when you upload the demo ZIP. The Full description below is updated for the next paste (15 free pdfs, First 10 Minutes). The live itch page still plays upload `22019105` (v41) until then.

**Update (27 December 2026, v41 live on itch; site at cache v42):** Dave uploaded `resonance-demo-v41.zip` to the itch page and deleted the v40 upload. Checked 27 December 2026: the page plays upload `22019105` (frame `index.html` 323,851 B with `landFramedStart` and the hero lead; frame `sw.js` 3,127 B with cache `resonance-offline-v41`); the page embeds only that upload (the direct URLs for `22018540` and `22014181` still answer 200, see section 9 of `docs/launch/itch-store-2026-12-27.md`). The live site demo is now cache `resonance-offline-v42`: tapping `ARCHITECT` or `2 PLAYERS` keeps the pickers and the first Attune cards in view. No new itch ZIP this turn; the itch page keeps v41 until the next ZIP. Source sheet: `docs/launch/itch-store-2026-12-27.md`.

**Update (27 December 2026, starter pack uploaded and tags set):** Dave uploaded `resonance-free-starter-pack.zip` to the itch page as a free file; the page shows it in the downloads list (1.3 MB, checked 27 December 2026). The page tags now read `board-game, card-game, co-op, deck-building, print-and-play, science-fiction, short, singleplayer, two-player, tabletop` (solo-rpg removed, two-player added). Dave pasted the new description the same day: the live text now says hot seat, 2 players on one device, a win or loss result, the wrong Attune loss screen and the starter pack ZIP line (checked live 27 December 2026), so the live page matches the Full description below.

**Update (27 December 2026, free starter pack):** a new free ZIP, `resonance-free-starter-pack.zip` (1,447,517 B, SHA-256 `5c9035d53e227d902a23967f63c262bb7f3d3c77808b7ac96baebc626d0c6374`), holds 13 free PDFs in one download with a `START-HERE.txt` sheet. It is live at https://beli7393.github.io/resonance-play/resonance-free-starter-pack.zip and is listed in the Full description and in the extra free files table below. Dave uploaded it to the itch page on 27 December 2026 (see the block above).

**Update (27 December 2026, devlog 3):** Dave posted the third itch.io devlog, "A loss screen, phone fixes and a comic shop line": https://mizeandmagic.itch.io/resonance-free-demo/devlog/1919045/a-loss-screen-phone-fixes-and-a-comic-shop-line (title and body as written in `docs/launch/devlog-3-2026-12-27.md`, no image). Live: HTTP 200 checked 27 December 2026; the itch devlog index and RSS feed list all 3 posts, this post first. All three posts are listed under "Devlog posts on itch.io" below.

**Update (27 December 2026):** the live itch page shows the 27 December cover and six phone screenshots in `docs/launch-shots/`, and the refreshed HTML5 demo file is `docs/launch/itch-store-2026-12-27/resonance-demo-v36.zip` (cache v36). Earlier 25 December assets and notes below stay for reference. Details: `docs/launch/itch-store-2026-12-27.md`.


**Update (25 December 2026):** new store assets are in `docs/launch/itch-store-2026-12-25/` and the sheet is `docs/launch/itch-store-2026-12-25.md`: a 630 x 500 cover, four 1280 x 720 screenshots (demo hero, a turn in progress, pack cards, order form) and `resonance-demo-v22.zip` for HTML5 browser play. Where this older sheet differs (cover, screenshots, no browser demo ZIP, upload list), use the 25 December pack.

**Update (25 December 2026, how-to-play block):** the page is live at https://mizeandmagic.itch.io/resonance-free-demo (checked 25 December 2026). The Full description block below now has the same `how to play in 60 seconds` section, placed after `play free first` and before `the three packs (usd)`. To add it to the live page, paste that section into the Description field on itch.io (Edit game, Description) at the same spot. The live page keeps its current text until someone with the account saves the change.

**Update (26 December 2026, game night kit):** a new free one-page PDF, the Game Night Kit, is live on the site in A4 and US Letter: 4-player setup in six steps, what to print, a table layout sketch and the free browser demo link. It is free, so it can go on itch.io as a $0 file if Dave has room in the upload list; otherwise link it from the description. The Full description, the Prices table and the extra free PDFs table below now list it. Nothing was uploaded to itch.io.

**Status:** Draft ready to upload by hand. Nothing was posted, uploaded, signed up for or paid for. No itch.io account exists for this project. `PAYMENT_URL` in `payment-config.js` stays empty and `main` is unchanged. Dave approves and uploads every item himself.

**Prepared:** 22 December 2026. Facts, prices and links match the live site, `docs/launch/press-kit.md`, `docs/launch/free-listings.md`, the real demo at `play.html` and the built files. No em dashes. No claims that are not backed by the files or the live pages.

## itch.io image rules used (checked 22 December 2026)

- Cover: ratio 315:250, minimum 315 x 250, recommended 630 x 500. This pack uses one 630 x 500 PNG.
- Screenshots: any size, and itch recommends 3 to 5. This pack uses five 1920 x 1080 PNGs.
- Animated images: GIF is accepted for covers and screenshots. This pack uses one 1280 x 720 GIF of the demo's first two turns, 7 frames, looped.
- Formats accepted: JPG, PNG and GIF. PNG keeps the small UI text sharp.
- Image size: itch help pages do not state a numeric cap. Community guides report about 3 MB per image. Every file here is under 3 MB; the largest is the GIF at 819,776 bytes.
- Trailer field: itch accepts only YouTube, Vimeo or SketchFab links, not a direct webm upload. The GIF is the moving preview. If Dave wants a trailer, host the video on one of those three and paste the link.
- No browser chrome, no phone frames, no site header or footer in any image. All five screenshots and all 7 GIF frames come from real turns of the free browser demo (`play.html`, CREW path, Helmsman). Screenshot 5 comes from the real win result after round 7.

## Page fields (ready to paste)

### Title

`Resonance: a cooperative sci-fi deck-builder, print-and-play`

### Short description

`Free demo of a co-op sci-fi deck-builder: print and play at home, or play in a phone browser.`

### Full description (lowercase voice)

```text
resonance is a cooperative sci-fi deck-builder for 1 to 4 players. you print the cards, tiles and rules at home, or you play the demo in a phone browser.

players tune vesper station, build harmony and seal the vault before the dissonance wave hits. you all win or lose together.

play the free browser demo
- 7 guided turns, about 60 seconds. solo or 2 players on one device (hot seat). pick crew or architect.
- each turn starts with one attune pick: +1 signal or +1 harmony on your first card. a wrong attune raises dissonance.
- play cards from your hand. when a card matches a band already played this turn (low, mid or high), add +1 harmony. that is resonance.
- spend signal to buy face-up station cards from the array. bought cards go to your discard pile.
- end your turn: discard your hand and played cards, then draw 4. after every player has had one turn, dissonance goes up 1.
- reach 70 harmony before dissonance reaches 9. if dissonance reaches 9, the run ends on a loss screen.
- first game: a guided two-turn run, one tap at a time. second game: a guided three-turn run with a mission card, unlocked after first game.
- how to play button: four one-line rules before your first pick.
- the end screen shows your result, with play again and a copy link button.
- display settings sit behind one small chip in the phone header: reduce motion, sound and high contrast. sound starts on your first tap, with short card sounds and a quiet music bed. sound off mutes both, and your choice is remembered.
- no signup: https://beli7393.github.io/resonance-play/play.html

print and play at home
- first signal print-and-play demo: 5 pages on a4 (6 on us letter). one page of rules, 18 crew cards, 9 station cards and one sheet with 2 vault tiles.
- 1 to 4 players, 10 to 15 minutes. cards are 63 x 88 mm with crop marks. reach 58 harmony with 1 or 2 players, 87 with 3, 116 with 4, before dissonance reaches 7.
- print at 100% (actual size). a4 pdf: https://beli7393.github.io/resonance-play/Resonance_First_Signal_Starter_Pack.pdf
- us letter pdf: https://beli7393.github.io/resonance-play/Resonance_First_Signal_Starter_Pack_Letter.pdf

more links
home: https://beli7393.github.io/resonance-play/
contact: mizeandmagic@outlook.com
```

### Tags (itch allows up to 10)

`board-game, card-game, co-op, deck-building, print-and-play, science-fiction, short, singleplayer, two-player, tabletop`

Live on the itch page (checked 27 December 2026): these 10 tags. The page shows the labels Card Game, Board Game, Co-op, Deck Building, Print & Play, Sci-fi, Short, Singleplayer, Tabletop and Two Player. `solo-rpg` was removed and `two-player` was added.

### Classification and genre

- Kind: downloadable game, tabletop board game, digital print-and-play.
- Genre: Board Game or Tabletop, whichever itch.io offers as the closest match.
- Players: 1 to 4. Play time: about 45 to 60 minutes (estimate). Cards: 63 x 88 mm. Language: English.
- Age: all ages. No adult content.
- Contact and support: mizeandmagic@outlook.com.

## Prices

| Item | Price (USD) | What it is |
| --- | --- | --- |
| Free browser demo | $0 | 7-turn solo demo at https://beli7393.github.io/resonance-play/play.html, no signup |
| Free demo PDFs | $0 | First Signal (A4 and US Letter), Deep Sky demo (A4), Starter Pack: First Light (A4 and US Letter), 3-card sampler, quick-start sheet, game night kit (A4 and US Letter) and the other free sheets listed below |
| CREW | $9 | Complete base game. 28 PDFs |
| ARCHITECT | $15 | CREW plus templates, 6 SVG frames, 1 PNG background, Maker Guide and Campaign Book Two. 51 files: 44 PDFs, 6 SVG, 1 PNG |
| BROADCAST | $25 | ARCHITECT plus Deep Sky expansion, Aurora Wake mini expansion, Designer's Notes and group print licence. 79 files: 72 PDFs, 6 SVG, 1 PNG |

Do not publish prices, upload the paid ZIPs as live paid files or open an itch.io checkout until Dave approves. On the site, payment stays email-only and `PAYMENT_URL` stays empty.

## Asset pack: `docs/launch/itch-assets/`

| File | Dimensions | Format | Exact size (bytes) | Use on itch.io |
| --- | --- | --- | --- | --- |
| `resonance-itch-cover-630x500.png` | 630 x 500 | PNG | 225,598 | Cover. Title RESONANCE, hook SEAL THE VAULT. SURVIVE THE WAVE., PDFs from $9, real station cards |
| `resonance-itch-01-attune-1920x1080.png` | 1920 x 1080 | PNG | 379,842 | Screenshot 1: Round 1, Attune, guided pick Attune Signal |
| `resonance-itch-02-play-1920x1080.png` | 1920 x 1080 | PNG | 364,106 | Screenshot 2: Round 1, Play your hand, Play hand highlighted |
| `resonance-itch-03-buy-1920x1080.png` | 1920 x 1080 | PNG | 330,036 | Screenshot 3: Round 1, Buy, then end the round, card-by-card log |
| `resonance-itch-04-round-4-1920x1080.png` | 1920 x 1080 | PNG | 374,287 | Screenshot 4: Round 4, Attune, Harmony 17, Dissonance 3 |
| `resonance-itch-05-result-1920x1080.png` | 1920 x 1080 | PNG | 338,293 | Screenshot 5: win result, You held the line, score 3/9, 70 Harmony, 6 Dissonance |
| `resonance-itch-demo-first-turns.gif` | 1280 x 720 | GIF | 819,776 | Animated screenshot: Round 1 Attune, Play, Buy, Round 2 Attune, Play, Buy, then Round 3 Attune. 7 frames, about 11.6 seconds, loops. Frame 1 is a readable still |

All seven files are under 3 MB. No phone frames, no browser bars, no site navigation. The five PNG screenshots use 1920 x 1080 at 1x; the GIF is downscaled from the same 1920 x 1080 captures to 1280 x 720 to keep it small.

**Alt text for the image fields (optional but ready):**
- Cover: `Resonance cover: RESONANCE, SEAL THE VAULT. SURVIVE THE WAVE., PDFs from $9, with the Signal Drum, Echo Chamber and Phase Tuner cards.`
- Screenshots 1 to 5: `Resonance free browser demo at Round 1 Attune`, `Round 1 Play your hand`, `Round 1 Buy and end the round`, `Round 4 Attune with Harmony 17 and Dissonance 3`, `Win result: You held the line, 70 Harmony, 6 Dissonance, 7 rounds`.
- GIF: `Animated preview of the first two turns of the Resonance browser demo: Attune, Play hand, Buy, then round 2.`

## Upload files and sizes

### Core game uploads (10 files: 7 free PDFs and 3 paid ZIPs)

Keep the page free until Dave approves. On free demo uploads, tick the itch.io box that marks the file as a free demo download.

| File | Exact size (bytes) | Price | Notes |
| --- | --- | --- | --- |
| `Resonance_First_Signal_Starter_Pack.pdf` | 169,811 | $0 | First Signal demo, A4, live at repository root. Rebuilt 30 December 2026 from the current builder sources with the 23 December print fixes: same 5 pages, same look |
| `Resonance_First_Signal_Starter_Pack_Letter.pdf` | 171,602 | $0 | First Signal demo, US Letter, live at repository root |
| `Resonance_DeepSky_Starter_Pack.pdf` | 169,159 | $0 | Deep Sky demo, The Quiet Drift, A4, live at repository root |
| `resonance-starter-pack.pdf` | 142,077 | $0 | Starter Pack: First Light, A4, live at repository root |
| `resonance-starter-pack-letter.pdf` | 142,127 | $0 | Starter Pack: First Light, US Letter, live at repository root |
| `resonance-free-sampler.pdf` | 182,210 | $0 | 3-card sampler, live at repository root |
| `quick-start.pdf` | 102,837 | $0 | Quick-start sheet, live at repository root |
| `Resonance_CREW_v1.0.zip` | 3,145,632 | $9 | 28 PDFs. Built file in `downloads/zips/` |
| `Resonance_ARCHITECT_v1.0.zip` | 4,843,484 | $15 | 44 PDFs, 6 SVG, 1 PNG (51 files). Built file in `downloads/zips/` |
| `Resonance_BROADCAST_v1.0.zip` | 7,780,612 | $25 | 72 PDFs, 6 SVG, 1 PNG (79 files). Built file in `downloads/zips/` |

Built ZIP fingerprints (SHA-256):
- `Resonance_CREW_v1.0.zip`: `977a82c78f1ec6083dec5bc56011225436f5845f23cbb0a31ea3116db480fbf7`
- `Resonance_ARCHITECT_v1.0.zip`: `acdcc66f503cb5bda48ff61fd01ad89171d57dab4890a96f8f9b461fca6c4fba`
- `Resonance_BROADCAST_v1.0.zip`: `44a004f8463346415074290060db910a78accbb7d2c06980d5bb111695c39f69`

The 3 paid ZIPs are not in the git repository; they are in the build output folder `downloads/zips/`. The 7 free PDFs are in the repository root and already live on the site.

### Extra free PDFs and the starter pack ZIP to link in the description (or upload if itch allows more than 10 files)

These are already live free files. Link them with the site home page, or upload them too if Dave's account has room. The new free game night kit (A4 and US Letter) is free and can go up as a $0 upload if there is room; otherwise link it from the description. The free starter pack ZIP holds 15 free PDFs in one download with a `START-HERE.txt` sheet (1,636,909 B, 1.64 MB; holds the current A4 First Signal PDF, 169,811 B); Dave uploaded the first 13-PDF version to the itch page on 27 December 2026 and the page shows it in the downloads (1.3 MB). Re-upload the refreshed ZIP with the v57 demo ZIP. Do not drop the 3 paid ZIPs to make room for these unless Dave chooses a link-out paid model.

| File | Exact size (bytes) | Live URL |
| --- | --- | --- |
| `resonance-free-starter-pack.zip` | 1,636,909 | https://beli7393.github.io/resonance-play/resonance-free-starter-pack.zip |
| `resonance-game-night-kit.pdf` | 85,613 | https://beli7393.github.io/resonance-play/resonance-game-night-kit.pdf |
| `resonance-game-night-kit-letter.pdf` | 85,611 | https://beli7393.github.io/resonance-play/resonance-game-night-kit-letter.pdf |
| `resonance-starter-rules-summary.pdf` | 105,145 | https://beli7393.github.io/resonance-play/resonance-starter-rules-summary.pdf |
| `resonance-starter-rules-summary-letter.pdf` | 105,176 | https://beli7393.github.io/resonance-play/resonance-starter-rules-summary-letter.pdf |
| `teach-sheet.pdf` | 101,263 | https://beli7393.github.io/resonance-play/teach-sheet.pdf |
| `teach-sheet-letter.pdf` | 101,298 | https://beli7393.github.io/resonance-play/teach-sheet-letter.pdf |
| `print-settings-card.pdf` | 98,820 | https://beli7393.github.io/resonance-play/print-settings-card.pdf |
| `print-settings-card-letter.pdf` | 98,823 | https://beli7393.github.io/resonance-play/print-settings-card-letter.pdf |
| `resonance-campaign-book-two-preview.pdf` | 175,396 | https://beli7393.github.io/resonance-play/resonance-campaign-book-two-preview.pdf |
| `resonance-campaign-book-two-preview-letter.pdf` | 175,442 | https://beli7393.github.io/resonance-play/resonance-campaign-book-two-preview-letter.pdf |

## Devlog posts on itch.io

| Post | Posted | Link | Draft and notes |
| --- | --- | --- | --- |
| 1. Resonance is live: a free browser demo and three free starter PDFs | 25 December 2026 | https://mizeandmagic.itch.io/resonance-free-demo/devlog/1912021/resonance-is-live-a-free-browser-demo-and-three-free-starter-pdfs | `docs/launch/devlog-2026-12-25.md`. Live, HTTP 200 checked 25 December 2026. |
| 2. Two players on one device, a pack table and a free game night kit | 25 December 2026 | https://mizeandmagic.itch.io/resonance-free-demo/devlog/1912414/two-players-on-one-device-a-pack-table-and-a-free-game-night-kit | `docs/launch/devlog-2-2026-12-25.md`. Live, HTTP 200 checked 25 December 2026. |
| 3. A loss screen, phone fixes and a comic shop line | 27 December 2026 | https://mizeandmagic.itch.io/resonance-free-demo/devlog/1919045/a-loss-screen-phone-fixes-and-a-comic-shop-line | `docs/launch/devlog-3-2026-12-27.md`. Posted by Dave with the title and body as written, no image. Live, HTTP 200 checked 27 December 2026; listed first in the itch devlog index and RSS feed. |
| 4. Print first signal free: the starter pack, the teach-along and the print link | 27 December 2026 | https://mizeandmagic.itch.io/resonance-free-demo/devlog/1919995/print-first-signal-free-the-starter-pack-the-teach-along-and-the-print-link | `docs/launch/devlog-4-2026-12-27.md`. Posted by Dave with the title and body as written; body text only, the lead image did not attach. Live, HTTP 200 checked 27 December 2026; listed first in the itch devlog index. |

- Draft, not posted: `docs/devlog-24.md` (30 December 2026, v55: higher phone title screen and quiet music bed), title `a higher title screen and a quiet music bed`, body 204 words. Add the post URL and the posting date here after Dave posts it.
- Devlog index: https://mizeandmagic.itch.io/resonance-free-demo/devlog (HTTP 200, lists posts newest first).
- Optional: add `devlogs: https://mizeandmagic.itch.io/resonance-free-demo/devlog` under `more links` in the itch description. The live description (checked 27 December 2026) has no devlog link.

## Dave must fill on itch.io himself

1. **Account and project:** create or sign in to an itch.io account, make a new project at https://itch.io/game/new, and choose the project URL slug.
2. **Visibility:** keep the page private or draft until you approve it. itch.io has no approval queue; pages stay private until you make them public.
3. **Cover, screenshots and GIF:** upload the 7 files from `docs/launch/itch-assets/` to the cover and screenshot fields. Pick the GIF as one of the screenshots or as the cover if you want motion; the cover PNG is the safe still choice.
4. **Game files:** upload the 7 free PDFs and the 3 paid ZIPs listed above. Check the free-demo box on the free uploads, or set their price to $0. Copy the paid ZIPs from `downloads/zips/` and check the SHA-256 lines above. If the account has room, also add the free game night kit (A4 and US Letter) at $0; otherwise link it from the description.
5. **Price and checkout:** set the page and the free demo uploads to free or no payment needed. Decide whether this one page sells the 3 ZIPs at $9, $15 and $25 or stays a free demo page with paid bundles by email or a later itch checkout. Selling or taking donations needs an itch payout method (PayPal, Stripe or itch payouts), tax details and your refund terms. Do not make paid files live until you approve that. Keep `PAYMENT_URL` empty on the site.
6. **Classification, genre and metadata:** pick Downloadable Game and the closest tabletop or board game genre, set players 1 to 4, English, and all-ages content. Paste the 10 tags from the Tags section.
7. **AI disclosure:** itch.io asks whether generative AI was used to make the game or its assets. Answer it yourself, truthfully, for the game, art, text and tools used.
8. **Credits, contact and support:** set Dave as designer and credits owner, contact email mizeandmagic@outlook.com, and your support or refund note. Include the free browser demo link and the reviewers page link in the description.
9. **Trailer (optional):** the trailer field accepts only YouTube, Vimeo or SketchFab links. A direct webm upload is not supported. Leave it empty, or host the 30-second video on one of those three and paste the link.
10. **Upload limits and publishing:** new accounts can have lower upload limits and a lower file count. If itch rejects the 10 core uploads, upload the 3 paid ZIPs and the 3 main free PDFs first and link the rest. Press Publish only when you are ready, and check the live page yourself after it goes public.
