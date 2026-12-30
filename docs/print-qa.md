# Print-and-play QA and free demo design pass

Date: 2026-12-22. Scope: paid print-and-play PDFs, the free 5-page demo, the
free Book Two preview, the free demo page (`play.html`), and the home hero at
phone widths 360, 390 and 640 px.

## Update, 30 December 2026 (free First Signal A4 PDF rebuilt)

- Scope: the free 5-page First Signal demo, A4 (`Resonance_First_Signal_Starter_Pack.pdf`).
  The US Letter companion was not rebuilt and stays at 6 pages, 171,602 B.
- Built from the current `pack/build_pack.py` and `pack/fonts/` in a scratch copy
  outside the repo, with the 23 December free-demo print fixes applied: 1.0 mm
  card bleed on paper, header band and strip, 3.6 mm gutter, rounded rules band
  with inset stars and wave, sheet header, footer and accent rule inside the
  5 mm margin, dark 0.55 pt crop marks with a 1.5 pt white halo, tile sheet
  inside the margin and the footer text `US LETTER: USE THE LETTER FILE`.
- Result: 5 pages A4 (210 x 297 mm), 169,811 B, SHA-256
  `b01f4023403e6bd126510fd040831aebeb159c951bb03dc4b969fae17a129173`.
  At 100 dpi all 5 rendered pages match the 23 December live copy with 0
  differing pixels, and every text span sits at the same place.
- Card text check (scratch copy of the checker, not in the repo): 27 cards on
  pages 2 to 4. Every text span is inside its card trim rect (63 x 88 mm); no
  cut or missing spans. Header names stop before the BASIC pill or the cost
  circle; effects sit inside the 22 to 42.5 mm zone; flavour text sits between
  the divider and the footer; crew card steps end above the goal box and the
  goal box text is inside the box. Each card sheet has 9 paper rects of
  65 x 90 mm (1 mm bleed). On page 5, 58 text spans are inside the 2 vault
  tiles. All 6 used fonts are embedded; every text span is at least 5.0 mm
  from the page edge.
- Rendered pages 2, 3 and 4 were viewed at 130 dpi: card names, effects,
  flavour lines and footers are inside the cards; nothing is cut off.
- Not checked: nothing was printed on paper and no physical printer was used.

## Update, 23 December 2026 (Aurora Wake and paid print-quality audit)

- Aurora Wake mini expansion added to BROADCAST at no price change: 4 new PDFs
  (24 new station cards and 6 new mission cards, A4 and US Letter, Colour and
  Low-ink). BROADCAST is now 72 PDFs, 6 SVG and 1 PNG (79 files); the full set
  across all three tiers is 72 PDFs and 410 pages.
- Current paid totals: CREW 28 PDFs / 172 pages (40 A4 / 46 US Letter);
  ARCHITECT 44 PDFs / 280 pages (66 / 74); BROADCAST 72 PDFs / 410 pages
  (97 / 108).
- Every paid PDF (72 PDFs, 410 pages) passes `tools/check_print_quality.py`:
  0 raster images in the PDFs, template PNG at 300 dpi, text and art at least
  6.0 mm inside every cut line (minimum text 6.11 mm, art 6.30 mm, token text
  6.13 mm), crop marks at least 3.70 mm from the page edge, and exact tier
  contents. `tools/check_print_ready.py` also passes with 0 problems.
- 44 paid PDFs were fixed with layout-only changes (no art, wording or price
  changes): card faces, quick-reference cards, tiles, tokens, crew boards,
  Aurora mission cards, and US Letter landscape card pages for Deep Sky and
  template cards. Full audit notes are kept in the build repo at
  `live/qa/print-quality-2026-12-23.txt`.
- No paid ZIP, paid PDF or buyer file is hosted in this public repository.
  Buyers receive the corrected ZIP by email after payment.
- Corrected paid ZIP sizes and SHA-256 fingerprints (23 December 2026):
  - `Resonance_CREW_v1.0.zip`: 3,142,717 bytes, `f92be41c061e6b99160fad892ccade9fd7e08486ab96c26fbe4d6b755ef6652e`
  - `Resonance_ARCHITECT_v1.0.zip`: 4,839,549 bytes, `c5112d0a479560eb216ffcf5475e0bad407df81e15c8a38687ee7541dce118ee`
  - `Resonance_BROADCAST_v1.0.zip`: 7,774,345 bytes, `2dfc4abebde16349a1de83d072d93852d03c51dcc63235329630f360d5a92939`

## Update, 27 December 2026 (paid packs vs fact sheet audit)

- The three paid ZIPs were opened and counted against the reviewer fact sheet
  and the matching site pages (`index.html`, `review.html`, `preview.html`,
  `learn.html`). Every claim held. At this audit no claim and no paid file
  changed; the ZIP sizes and SHA-256 fingerprints in the 23 December section
  above stood until the home-printer rebuild later on 27 December 2026 (see
  the next update).
- Files in the ZIPs: CREW 28 files (28 PDFs); ARCHITECT 51 files (44 PDFs,
  6 SVG, 1 PNG); BROADCAST 79 files (72 PDFs, 6 SVG, 1 PNG).
- Sheets for one copy, with the Printing Guide on its own line:
  - CREW: 35 sheets A4, 41 sheets US Letter, plus the 5-page Printing Guide.
    With the guide: 40 pages A4, 46 pages US Letter. All four variants
    together: 172 pages.
  - ARCHITECT: 61 sheets A4, 69 sheets US Letter, plus the 5-page Printing
    Guide. With the guide: 66 pages A4, 74 pages US Letter. All four variants
    together: 280 pages.
  - BROADCAST: 92 sheets A4, 103 sheets US Letter, plus the 5-page Printing
    Guide. With the guide: 97 pages A4, 108 pages US Letter. All four variants
    together: 410 pages.
- Counting rule: sheets are the page count of the Colour files in that paper
  size, with the Printing Guide kept separate because the site says "plus the
  5-page printing guide". Low-ink files have the same page count as the Colour
  files for every document in every ZIP. Every page is A4 (210 x 297 mm) or
  US Letter (215.9 x 279.4 mm). The US Letter files for Base Cards, Templates
  Cards, Aurora Cards and Deep Sky Cards are landscape (279.4 x 215.9 mm),
  which is still US Letter paper. Colour and Low-ink files have the same
  orientation.
- Campaign Book Two is inside the ARCHITECT ZIP and the BROADCAST ZIP: 4 PDFs
  in the `ARCHITECT/` folder (A4 and US Letter, Colour and Low-ink), 12 pages
  in each variant. It is not in the CREW ZIP. The page text has CHAPTER 1, 2
  and 3 OF 3, SOLO MISSION 1, 2 and 3 OF 3, and the Campaign Log sheet on
  page 10.
- Aurora Wake is inside the BROADCAST ZIP only: 4 PDFs in the `BROADCAST/`
  folder, 4 pages A4 and 5 pages US Letter (Colour and Low-ink). It has 30
  card faces: AW-01 to AW-24 (24 station cards) and AW-M1 to AW-M6 (6 mission
  cards). The sheet header reads "24 CARDS + 6 MISSIONS".
- Card faces counted from the sheet headers: Base Cards 90 (36 station, 48
  crew starter, 6 write-in blanks) on 10 A4 sheets (9 faces each) or 15 US
  Letter sheets (6 faces each); Deep Sky Cards 30 (18 station, 8 crew, 4
  write-in blanks) on 4 A4 sheets or 5 US Letter sheets; Templates Cards 24
  frames (12 station, 6 crew, 6 basic) on 3 A4 sheets or 4 US Letter sheets.
- Each ZIP passed `zipfile.testzip()`, and every member was byte-identical to
  the file in the build tree `downloads/` source folder. The audit script and
  report are kept in the build repo at `live/qa/audit_paid_packs.py` and
  `live/qa/paid-packs-vs-fact-sheet-2026-12-27.md`.
- Print quality and licence terms were not part of this audit; see the
  23 December section above for print quality.

## Update, 27 December 2026 (home-printer check: bleed, margins, small text, colour)

- Scope: all 72 paid PDFs (410 pages) measured against home inkjet and laser
  printer limits: page size A4 or US Letter; 5.0 mm printable margin from
  every page edge; 1.0 mm bleed past every cut line on full-bleed art; no
  text under 7.0 pt; opaque DeviceRGB colour only. Script:
  `live/qa/audit_home_print.py`; full report with every file and page:
  `live/qa/home-print-2026-12-27.md` (build repo). No page was printed on
  paper.
- PASS, page size: 410 of 410 pages. 194 A4 (210 x 297 mm), 58 US Letter
  landscape (279.4 x 215.9 mm), 158 US Letter portrait (215.9 x 279.4 mm).
- PASS, colour: every fill and stroke is opaque DeviceRGB with components
  0 to 1 (34,414 `rg` and 15,990 `RG` operators). No Separation, DeviceN,
  ICC, Indexed, Pattern, Shading, ExtGState, transparency, overprint, group
  transparency or raster image in any file.
- FIXED, printable margin: 36 sheet PDFs had text inside 5.0 mm of a page
  edge. Sheet top header lines sat 4.66 to 5.00 mm from the top edge, and
  the rotated right-edge label `SHEET n OF m` sat 3.38 mm from the right
  edge on `Resonance_Templates_Cards_Letter_*` (all 4 pages) and 3.76 mm on
  `Resonance_DeepSky_Cards_Letter_*` (all 5 pages). The second-line offset
  sign was reversed in `pack/build_templates.py` and
  `pack/build_expansion.py`, so the label now moves inward; top header
  baselines moved down 0.6 to 1.1 mm. After rebuild: 0 text spans under
  5.0 mm in 72 files; smallest text margin 5.06 mm (Aurora Wake A4 cards
  and Base token sheets). The rotated labels now sit 12.2 mm (Templates)
  and 12.6 mm (Deep Sky) from the right edge.
- FIXED, bleed: 40 sheet PDFs (cards, tiles, crew boards, quick-reference
  cards), 804 trimmed pieces, 3,184 of 3,184 cut-line sides had art that
  stopped exactly on the cut line (0.00 mm). The card paper background,
  header band and rule; the tile shell fill; the quick-reference background,
  band and rule; and the Aurora mission background and band now run 1.0 mm
  past every cut line they fill (`BLEED = 1.0` in
  `pack/build_base_game.py`, used by `pack/build_expansion.py`,
  `pack/build_templates.py` and `pack/build_aurora.py`). After rebuild:
  3,184 of 3,184 sides measure 1.00 mm. Gaps between pieces are 4.0 mm or
  more (5.0 mm for quick reference), so pieces do not overlap.
- Correction to the Method section and the 23 December update, which mention
  card bleed: the 23 December files had 0.00 mm bleed on every trimmed sheet,
  all 40 sheet PDFs and not only cards. The rebuilt files now have 1.0 mm
  bleed on all four cut-line sides of cards, tiles, crew boards and
  quick-reference cards.
- REBUILT: 40 PDFs (16 Base in CREW, 8 Templates in ARCHITECT, 12 Deep Sky
  and 4 Aurora Wake in BROADCAST). 32 PDFs (tokens, rulebooks, guides,
  notes, campaign book) are unchanged. File counts, sheet counts, pages,
  card faces, assets and prices are unchanged.
- REBUILT: paid ZIP sizes and SHA-256 fingerprints. These replace the
  23 December values in the updates above and in `docs/launch/itch-page.md`:
  - `Resonance_CREW_v1.0.zip`: 3,145,632 bytes, `977a82c78f1ec6083dec5bc56011225436f5845f23cbb0a31ea3116db480fbf7`
  - `Resonance_ARCHITECT_v1.0.zip`: 4,843,484 bytes, `acdcc66f503cb5bda48ff61fd01ad89171d57dab4890a96f8f9b461fca6c4fba`
  - `Resonance_BROADCAST_v1.0.zip`: 7,780,612 bytes, `44a004f8463346415074290060db910a78accbb7d2c06980d5bb111695c39f69`
- REPORTED, not fixed, text under 7.0 pt: all 72 paid PDFs carry spans
  under 7.0 pt, smallest 3.5 pt (COST, CREW and NO COST prompts on template
  card frames; LOW / MID / HIGH 3.7 pt; FLAVOUR 4.6 pt; other template
  prompts 5.0 to 5.6 pt). Token labels are 4.4 to 4.8 pt; card sheet and
  footer lines 4.6 to 6.8 pt; card band, code and footer labels 5.2 to
  6.2 pt. Body text: card rules 7.4 pt; tile and crew board text 6.7 to
  6.9 pt; template tile notes 6.2 to 6.8 pt; Aurora mission HOW TO PLAY
  text 6.2 pt and closing note 5.3 pt; Campaign Book Two table notes and
  short instructions 5.9 to 6.9 pt and log labels 4.5 to 5.4 pt;
  `Base_Rulebook` page 5 sample card image 3.81 to 5.03 pt. Rulebook, guide
  and notes body prose is 8.2 pt or more, with page headers and footers
  6.0 to 6.6 pt. Sentence-like spans under 7.0 pt appear in 32 of 72 files.
  Raising these sizes changes the page design, so the files and pages are
  listed in the report and the sizes are not changed.
- REPORTED, not fixed, token disc bleed: the 8 token PDFs (228 discs) are
  cut on the printed outside ring. The fill and the 1 pt ring end on that
  ring, so bleed outside it is 0.00 mm. Disc gaps are 1.0 to 2.0 mm, so a
  1.0 mm halo would touch or overlap neighbouring discs and needs a new
  token sheet layout.
- REPORTED, not fixed, page-edge art: Deep Sky Rulebook Colour cover
  (page 1, 210 x 138 mm navy field) and back band (page 12 A4 / 13 Letter,
  210 x 46 mm), and Low-ink edge bars (pages 1 and 12 A4 / 13 Letter, 1.8 to
  3.2 mm tall) run to the sheet edge. A home printer leaves a white border
  and clips the excess; no text is inside 5.0 mm on these pages (smallest
  page text margin 7.36 mm). The page background tint on every sheet is
  also edge to edge by design.
- REPORTED, not fixed, crop marks on A4 sheets: 3.70 mm (cards), 4.20 mm
  (tiles and crew boards) and 4.70 mm (quick reference) from the page edge,
  outside the 5.0 mm zone. Marks must sit outside the trim to guide the
  cutter. US Letter sheets keep marks at 6.2 mm or more.
- Checks after the rebuild: `tools/check_print_quality.py` PASS (72 PDFs,
  3 tiers, 0 problems; cut-safe text 6.11 mm, art 6.30 mm, token text
  6.13 mm); `tools/check_print_ready.py` PASS (0 problems);
  `live/qa/audit_paid_packs.py` all claims match with the new ZIP sizes
  and hashes; `tools/test_order_bundle.py` OK (3 tests);
  `live/qa/audit_home_print.py` reports 0 failures on page size, colour,
  bleed and text margin.
- Not checked: nothing was printed on paper and no physical printer was
  used. Colour was read from PDF operators, not ink coverage.

## Update, 27 December 2026 (buyer download links for the rebuilt ZIPs)

- Where a buyer downloads: the live order form (`order.html`) and the
  other order-by-email blocks send no download link. They open an email
  to mizeandmagic@outlook.com and say the ZIP for the tier comes by
  email after payment; `thank-you.html` repeats that line. No paid ZIP
  URL appears in any live page. The private fulfillment template
  (`launch/07-fulfillment-email.md`, not in the public repo) had only
  placeholders (`[DELIVERY LINE]`, `[PRIVATE ZIP LINK]`). Nothing was
  hosted.
- Now hosted: each rebuilt ZIP has a private buyer-only download link
  in the owner's OneDrive, in its own single-file folder, shared as a
  view link (anyone with the link, not listed, no sign-in needed). The
  three links and the ready delivery lines are in
  `launch/07-fulfillment-email.md` and `downloads/README.md` (workspace
  only); they are not printed in this public document.
- Fresh download check, 27 December 2026: each link was opened in a
  clean headless browser session with no account or cookies. Each page
  showed only its own tier file, and each download matched the recorded
  size and SHA-256 byte for byte, passed `unzip -t` and is byte-identical
  to its `downloads/zips/` copy:
  - CREW: 3,145,632 B, `977a82c78f1ec6083dec5bc56011225436f5845f23cbb0a31ea3116db480fbf7`
  - ARCHITECT: 4,843,484 B, `acdcc66f503cb5bda48ff61fd01ad89171d57dab4890a96f8f9b461fca6c4fba`
  - BROADCAST: 7,780,612 B, `44a004f8463346415074290060db910a78accbb7d2c06980d5bb111695c39f69`
  An earlier set of three links, where the OneDrive page listed the
  other two ZIP names in the same folder, was revoked; those links now
  return "This link has been removed."
- Not checked: no order email was sent and no payment was made. The
  order form and the buyer pages were not changed. Wholesale files have
  no hosted link; attach them or share a private link.

## Update, 27 December 2026 (wholesale download links)

- Where a wholesale order downloads: the public wholesale order form
  (`resonance-wholesale-order-form.pdf`) and order page still send no
  download link; they say the files come by email after payment. The
  public wholesale reply template (`docs/launch/order-replies.md`, reply
  5) carries no download link before payment; its delivery line now says
  private download links for the tier ZIPs are emailed after payment.
- Now hosted: each rebuilt tier ZIP also has a private wholesale-only
  download link in the owner's OneDrive, in its own single-file folder
  (`Resonance wholesale CREW download`, `Resonance wholesale ARCHITECT
  download`, `Resonance wholesale BROADCAST download`), separate from
  the buyer links. The same three tier ZIPs cover any wholesale order
  of 10, 25, 50 or more copies in any mix. The three links and the
  wholesale delivery lines are in `launch/07-fulfillment-email.md` and
  `downloads/README.md` (workspace only); they are not printed in this
  public document, in the public wholesale order form or in any public
  reply template.
- Fresh download check, 27 December 2026: each wholesale link was opened
  in a clean headless browser session with no account or cookies. Each
  page showed only its own tier file, and each download matched the
  recorded size and SHA-256 byte for byte, passed `unzip -t` and is
  byte-identical to its `downloads/zips/` copy:
  - CREW: 3,145,632 B, `977a82c78f1ec6083dec5bc56011225436f5845f23cbb0a31ea3116db480fbf7`
  - ARCHITECT: 4,843,484 B, `acdcc66f503cb5bda48ff61fd01ad89171d57dab4890a96f8f9b461fca6c4fba`
  - BROADCAST: 7,780,612 B, `44a004f8463346415074290060db910a78accbb7d2c06980d5bb111695c39f69`
- Wholesale order check: `tools/wholesale_order.py` built example
  25-copy (10 CREW, 10 ARCHITECT, 5 BROADCAST; $182.50) and 50-copy
  (20 CREW, 20 ARCHITECT, 10 BROADCAST; $365.00) orders with exit 0;
  both copied the same three tier ZIPs with the hashes above.
- Not checked: no shop order email was sent and no payment was made.
  The public wholesale order form PDF and the public reply templates
  were not given any private URL.

## Method

- Paid PDFs: all three paid ZIPs were unpacked into a scratch copy outside the
  repo and checked with `tools/check_print_ready.py` from the build tree. Each
  PDF was opened, its page count compared with the manifest, and every page
  checked for embedded fonts, text and art margins, blank pages, card trim size
  (63.00 x 88.00 mm) from crop marks, 1.0 mm card bleed, cut guides and
  overlaps. Blank-page and replacement-glyph scans were also run.
- Free PDFs: the free 5-page demo (A4 and US Letter) and the Book Two preview
  (A4 and US Letter) were rebuilt from fixed copies of their builders and run
  through the same print-readiness checks, including card trim, bleed and crop
  marks for the demo card sheets.
- No paid PDF defect was found, so no paid PDF or ZIP changed.

## Paid bundle results (22 December 2026 snapshot)

Snapshot from 22 December 2026, before the Aurora Wake expansion was added on
23 December 2026. Current totals and ZIP hashes are in the update above.

The bundles are cumulative: ARCHITECT includes the CREW files, and BROADCAST
includes CREW and ARCHITECT. There are 68 unique PDFs across the three ZIPs.

| Bundle | ZIP | PDFs | Pages | Result |
| --- | --- | ---: | ---: | --- |
| CREW | `Resonance_CREW_v1.0.zip` | 28 | 172 | PASS, 0 problems |
| ARCHITECT | `Resonance_ARCHITECT_v1.0.zip` | 44 | 280 | PASS, 0 problems |
| BROADCAST | `Resonance_BROADCAST_v1.0.zip` | 68 | 392 | PASS, 0 problems |

All 68 unique PDFs:

- 68 opened; page counts matched the manifest; 392 pages total.
- 0 blank pages, 0 missing or non-embedded fonts, 0 cut-off art, 0 text
  collisions.
- 6 embedded fonts, 0 non-embedded.
- Minimum text edge margin 5.26 mm; minimum visible art clearance 5.08 mm
  (minimum allowed 5.00 mm).
- 576 cards measured from crop marks: 63.00 to 63.00 mm wide and 88.00 to
  88.00 mm tall; 576 of 576 cards have 1.0 mm bleed on all four sides.
- Cut guides: 5,472 crop-mark segments and 736 token tick segments; minimum halo
  edge clearance 5.09 mm; 0 old pale marks.
- Card sheets place vector art and text only; all paper sizes are A4 or US
  Letter (34 A4, 28 Letter portrait, 6 Letter landscape documents).

## Free PDF results

| File | Pages | Min text margin | Min art clearance | Fonts | Result |
| --- | ---: | ---: | ---: | --- | --- |
| `Resonance_First_Signal_Starter_Pack.pdf` (A4) | 5 | 5.39 mm | 5.25 mm | 6 embedded, 0 non-embedded | PASS |
| `Resonance_First_Signal_Starter_Pack_Letter.pdf` (US Letter) | 6 | 6.16 mm | 5.59 mm | 6 embedded, 0 non-embedded | PASS |
| `resonance-campaign-book-two-preview.pdf` (A4) | 2 | 5.16 mm | 5.08 mm | 6 embedded, 0 non-embedded | PASS |
| `resonance-campaign-book-two-preview-letter.pdf` (US Letter) | 2 | 5.16 mm | 5.08 mm | 6 embedded, 0 non-embedded | PASS |

- Demo card sheets: 27 of 27 cards measure 63.00 x 88.00 mm with 1.0 mm bleed;
  232 dark crop marks with halos per PDF; 0 old pale marks; 0 overlaps.
- The US Letter demo has 6 pages by design: 1 portrait rules page, 4 landscape
  card sheets and 1 portrait tile sheet.
- Book Two preview: 2 pages, 0 problems; rebuilt preview WebP images match the
  new PDFs.

## What was fixed

Paid bundles: nothing was broken, so nothing changed.

Free 5-page demo (`pack/build_pack.py` builder):

- Added 1.0 mm card bleed on the paper base and card header bands.
- Set the card grid gutter to the paid 3.6 mm standard and replaced the old
  pale cut marks with the standard dark crop marks and white halos.
- Moved card headers, footers and accent rules inside the 5 mm margin.
- Inset the rules page header band by 6 mm and moved the stars and wave line
  inside the page margin; removed the extra full-width band on the US Letter
  rules page.
- Moved tile sheet headers inside the margin and moved US Letter rotated tile
  labels inside the page edge; Letter tiles are stacked at 0.99 scale.

Free Book Two preview (`pack/build_book_two_preview.py` builder):

- Narrowed the side tab to 7 mm and moved its outer edge 7.5 mm from the page
  edge so it no longer touches book text.
- Raised the footer baseline to 5.9 mm from the bottom edge.
- Moved the page-2 flag to 7.35 mm from the top edge and set it to 6.2 pt.

The rebuilt free PDFs and preview WebP images replace the old files in this
repo. Builders were fixed in a scratch copy; the workspace builder files were
not edited.

## `play.html` second visual pass

- Hero now matches the home hero: RESONANCE lockup with TWO FAMILIES. / ONE
  WATCH., a Free demo / Solo mode edition label, amber and mint palette, the
  standard button shadows and a fan of three cards that fits at desktop and
  mid widths without covering card text.
- Added the home-style bundle chips: CREW $9, ARCHITECT $15 and BROADCAST $25,
  each linking to `index.html#tiers`. The hero ghost button, meta link, nav CTA
  ("Bundles & buy"), mobile menu CTA and quick-5 panel also link to the bundles;
  the result and recap links now read "See the bundles from $9". "Look inside"
  links to `preview.html`.
- Replaced leftover violet and magenta decoration with amber, mint and teal
  across the share invite, score card, rules recap, quick-5 panel and footer.
- Demo markup, IDs and JavaScript were left intact. Checked with headless
  Chrome at 1440, 1024, 390 and 360 px: no horizontal overflow, start button
  scrolls to the demo, mobile menu opens, console errors 0.

## Home hero at 360, 390 and 640 px

- Before: at 360 and 390 px the second hook line wrapped badly as
  "SURVIVE THE" / "WAVE." with the edition label crowding beside it. At 640 px
  it already fit on two lines.
- Fix: mobile hook font `clamp(24px, 7vw, 38px)`, `white-space: nowrap` on the
  hook's second line, a 16 px rounded eyebrow for small phones, and 6 px top
  spacing on the edition label.
- After: 360 px hook is 25.2 px and fits on one line; 390 px hook is 27.3 px
  and fits on one line; 640 px hook stays 38 px on two lines. Bundle chips fit
  three across at all three widths, and hero buttons stack full width below
  640 px. The eyebrow wraps to two lines at 360/390 inside a rounded box; it
  stays one line at 640 px.
- `tools/check_site.py` now checks all three widths statically (19 checks):
  hook fit and nowrap guard, three shrinkable bundle columns, ARCHITECT chip
  label fit, full-width buttons and eyebrow handling. `tools/test_check_site.py`
  has two new regression tests.

## Checks

- `python3 tools/check_site.py`: 883 checks, 0 errors.
- `python3 tools/test_check_site.py`: 12 tests, all pass.
- `PAYMENT_URL` remains empty in `payment-config.js`.
