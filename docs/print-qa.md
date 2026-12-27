# Print-and-play QA and free demo design pass

Date: 2026-12-22. Scope: paid print-and-play PDFs, the free 5-page demo, the
free Book Two preview, the free demo page (`play.html`), and the home hero at
phone widths 360, 390 and 640 px.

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
  `learn.html`). Every claim holds, so no claim and no paid file changed. The
  ZIP sizes and SHA-256 fingerprints in the 23 December section above are
  unchanged.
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
