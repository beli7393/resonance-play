# Resonance itch.io store pack, 25 December 2026

**Update (27 December 2026):** the live itch page now uses the cover and six phone screenshots from `docs/launch-shots/` (alt text and sizes in `docs/launch/itch-store-2026-12-27.md`). For the HTML5 demo upload use `docs/launch/itch-store-2026-12-27/resonance-demo-v36.zip` (cache v36) instead of `resonance-demo-v22.zip`, which is the old 25 December build. Sections 1 to 3 below keep the 25 December files for reference.

**Status:** assets ready to upload by hand. Nothing was uploaded to itch.io, no account was used, no live page changed. `PAYMENT_URL` stays empty.

Assets: `docs/launch/itch-store-2026-12-25/` (same files in the workspace under `launch/itch-store-2026-12-25/`).
Download any file from GitHub: `https://github.com/beli7393/resonance-play/raw/main/docs/launch/itch-store-2026-12-25/<file>`

## 1. Cover image (630 x 500)

| File | Size | Bytes | SHA-256 |
| --- | --- | --- | --- |
| `resonance-itch-cover-630x500.png` | 630 x 500 PNG | 363,545 | `b374a9c5be0d32265c29730c09ab265306fe26d8330131a52ae016761bd9f75d` |

- Uses the home page hero art (`art/web-01-first-signal.jpg`, the Vesper station ring and ship), the game name RESONANCE in the site font, the line "Seal the vault. Survive the wave.", "Free 60-second browser demo and print-and-play PDFs.", chips "1-4 players / 7 guided turns / No signup", a gold "Play free in your browser" button, and two real card faces (Signal Drum, Echo Chamber).
- Under 1 MB. Ratio 630:500 (315:250), the size itch.io recommends.
- Alt text: `Resonance cover: RESONANCE, Seal the vault. Survive the wave., free 60-second browser demo and print-and-play PDFs, the Vesper station ring, and the Signal Drum and Echo Chamber cards.`

## 2. Screenshots (1280 x 720, live pages, in this order)

All four are real screenshots of the live site (https://beli7393.github.io/resonance-play/) taken on 25 December 2026 in headless Chromium at 1280 x 720, PNG, no browser bars, no phone frames. Screenshot 1 is taken at 88% browser zoom and screenshot 4 at 80% so the whole block fits in the frame. 0 console errors.

| Order | File | Bytes | What it shows | SHA-256 |
| --- | --- | --- | --- | --- |
| 1 | `resonance-itch-01-hero-cards-1280x720.png` | 717,579 | `play.html` hero: "TWO FAMILIES. ONE WATCH.", Start the demo button, the three pack price chips (CREW $9, ARCHITECT $15, BROADCAST $25) and the real card fan (Pulse, Signal Drum, Tune) | `e998c7ee44ad8d428b778b23654c3277812389314a61b3160bb7ee75eaba87a3` |
| 2 | `resonance-itch-02-turn-1280x720.png` | 234,211 | `play.html` round 2, Buy and end step: HUD (Harmony 9/70, Dissonance 1/9, Signal 4), chips "+5 Harmony, +4 Signal, 4 cards played", the Why line, the Array with the guided Low Tide buy and the gold Buy button | `60edafeae5c65a4573559b4638602eb7fe42234bf95fc1af264cbf9bda7f6790` |
| 3 | `resonance-itch-03-packs-1280x720.png` | 289,761 | `order.html` pack cards: CREW $9 (Beacon Array art), ARCHITECT $15 (template frame), BROADCAST $25 (Drift Sail art), exact counts, order buttons and "Look inside the PDFs" links | `74abf31e4f21e0d384aa667f77db1848d9c9e147c1c7b2e20d5410757da708b6` |
| 4 | `resonance-itch-04-order-form-1280x720.png` | 95,546 | `order.html` order form: "Start your order here.", BROADCAST $25 (one copy) selected, the selected pack line (79 files: 72 PDFs, 6 SVG, 1 PNG, `Resonance_BROADCAST_v1.0.zip`), name and email fields, notes field, gold "Open email with my order" button and the What happens next panel | `862652bcf87b35df04b72ce02057a5e760712515f18c8386cafbbee8893b5b3f` |

Alt text for the screenshot fields:
1. `Start screen of the free Resonance browser demo: the title Two families. One watch., a Start the demo button, the three pack prices CREW $9, ARCHITECT $15 and BROADCAST $25, and three real card faces.`
2. `Resonance demo, round 2, buy step: Harmony 9 of 70, Dissonance 1 of 9, Signal 4, chips for plus 5 Harmony and plus 4 Signal, four station cards in the Array with Low Tide highlighted, and a gold Buy Low Tide button.`
3. `Three Resonance print-and-play pack cards on a dark page: CREW $9 with Beacon Array art, ARCHITECT $15 with a card template frame, and BROADCAST $25 with Drift Sail art.`
4. `Resonance order form with BROADCAST $25 selected, the selected pack line, name and email fields, a gold Open email with my order button, and a What happens next panel.`

## 3. Browser demo ZIP for itch (HTML5)

| File | Bytes | SHA-256 | Files | Page |
| --- | --- | --- | --- | --- |
| `resonance-demo-v22.zip` | 945,819 | `8b69ca2d3f2ae10c017d86a5a83f7fa951ed18588e297b5d1873ddd343175af8` | 41 | `index.html` at the root |

- `index.html` is the live `play.html` (cache v22, 266,563 B) byte for byte.
- Contents: only the demo runtime files. `index.html`, `site.css`, `daily.js`, `a11y.js`, `analytics.js`, `play-order.js`, `sw.js`, `manifest.webmanifest`, two fonts, `icon-192.png`, `icon-512.png`, two manifest icon images, six sound files, four 240w card images (crew, signal drum, echo chamber, phase tuner), two hero card images (pulse, tune), four story images, 11 SVG panels. No docs, no QA, no paid file, no other page.
- Zip-only edits so the page name is `index.html`: in `sw.js` and `manifest.webmanifest` the name `play.html` is changed to `index.html` (offline cache list, offline fallback, manifest `id` and `start_url`). No other byte differs from the live files.
- Upload on itch.io: Kind of project = HTML5, upload this ZIP, tick "This file will be played in the browser". Embed size 1280 x 720 (or turn on the fullscreen button).
- Tested unzipped in a subfolder, as itch hosts it: 0 failed requests, 0 external requests, 0 console errors; Start -> Round 1 -> Buy step -> Round 2 works; card art, fonts and styles load; service worker registers and caches 36 files in `resonance-offline-v22`; phone 390 x 844 hero loads with no sideways scroll. `unzip -t` and `zipfile.testzip` OK.

## 4. Three starter PDFs to upload (one free sample for each pack)

All three are live now (HTTP 200 on 25 December 2026, bytes and SHA-256 match the live files). Upload them as $0 free downloads.

| Pack it samples | File (web root and `public/`) | Live URL | Pages | Bytes | SHA-256 |
| --- | --- | --- | --- | --- | --- |
| CREW | `public/Resonance_First_Signal_Starter_Pack.pdf` | https://beli7393.github.io/resonance-play/Resonance_First_Signal_Starter_Pack.pdf | 5 (A4) | 169,273 | `0547fb792e4a62eb16737f6e5a64888485fe18651dec55bc10ed1304bd7f3b42` |
| ARCHITECT | `public/resonance-campaign-book-two-preview.pdf` | https://beli7393.github.io/resonance-play/resonance-campaign-book-two-preview.pdf | 2 (A4) | 175,396 | `6f4bde807cd0ba0a9f91886a72bb9ea10a6b156f53d6b1b94f15fb149dfd31bf` |
| BROADCAST | `public/Resonance_DeepSky_Starter_Pack.pdf` | https://beli7393.github.io/resonance-play/Resonance_DeepSky_Starter_Pack.pdf | 6 (A4) | 169,159 | `26bdd110e292c36ee8e8dfba5b8ef0bc778565539f79492ab084754ca4bb54df` |

- **CREW sample:** First Signal starter pack, A4. 27 cards with crop marks (18 station, 9 crew starter), Vault Core and Array tile sheet, one page of rules. 1 to 4 players, 10 to 15 minutes.
- **ARCHITECT sample:** Campaign Book Two: The Long Echo, 2-page preview (real cover and the First Echo solo mission). Campaign Book Two ships in ARCHITECT and BROADCAST. This is the only free PDF that is ARCHITECT-tier content; the Maker Guide, the frames and the templates are paid files.
- **BROADCAST sample:** Deep Sky starter pack, A4. One scenario (The Quiet Drift), 2 crew starter sheets (Listener, Voyager), 9 Deep Sky station cards, 2 tile sheets, one page of rules.
- Other free PDFs already live if you want them on the page instead of or beside these three: First Signal US Letter (`Resonance_First_Signal_Starter_Pack_Letter.pdf`, 6 pages, 171,602 B), 3-card sampler (`resonance-free-sampler.pdf`, 1 page, 182,210 B), Starter Pack: First Light (`resonance-starter-pack.pdf`, 4 pages, 142,077 B), one-page rules summary (`resonance-starter-rules-summary.pdf`, 1 page, 105,145 B).
- Do not upload any ZIP from `downloads/`: those are the paid packs.

### Free game night kit (optional extra $0 upload, added 26 December 2026)

The free one-page Game Night Kit is live on the site now. It is free, so it can go on the itch page as a $0 upload if Dave has room; otherwise link it from the description.

| File (web root and `public/`) | Live URL | Pages | Bytes | SHA-256 |
| --- | --- | --- | --- | --- |
| `resonance-game-night-kit.pdf` | https://beli7393.github.io/resonance-play/resonance-game-night-kit.pdf | 1 (A4) | 85,613 | `8ca0f03087b07663f7e7742339ba6b2b7f0df6f24794465f2161bb1a325dc55c` |
| `resonance-game-night-kit-letter.pdf` | https://beli7393.github.io/resonance-play/resonance-game-night-kit-letter.pdf | 1 (US Letter) | 85,611 | `593f6a45923a819e222b7b2943a3853614e8e751ea918a4cdd57e30d2c05daa3` |

- Four-player setup in six steps, what to print, a table layout sketch and one line to the free browser demo (`beli7393.github.io/resonance-play/play.html`). No price, no paid content. Print at 100% on A4 or US Letter.

## 5. Page fields: players, play time, tags

- **Player count:** 1 (the browser demo is solo). The print-and-play PDFs on the page are for 1 to 4 players.
- **Play time:** about 1 minute for the browser demo (7 guided turns, about 60 seconds). First Signal starter PDF: 10 to 15 minutes. Full print-and-play game: about 45 to 60 minutes (estimate).
- **Tags (10, the itch.io maximum):** `print-and-play`, `pnp`, `board-game`, `card-game`, `deck-building`, `cooperative`, `sci-fi`, `solo`, `pdf`, `tabletop`.
- Kind of project: HTML5 (browser play). Genre: Strategy or Board Game, whichever itch offers. Pricing: free, no payments. Language: English.

## 6. Upload order

1. Create the project on itch.io (Dave only). Paste the title and short description from `launch/itch-2026-12-24.md` or the older `docs/launch/itch-page.md`.
2. Kind of project: HTML5. Upload `resonance-demo-v22.zip` as the playable file and tick "This file will be played in the browser".
3. Cover: upload `resonance-itch-cover-630x500.png`.
4. Screenshots: upload the four PNGs in order 01 to 04, with the alt text above.
5. Uploads: add the three starter PDFs from section 4, each at $0 / free. If the page has room, add the free game night kit (A4 and US Letter) at $0; otherwise link it from the description.
6. Tags: paste the 10 tags from section 5. Set players and play time text in the description.
7. Preview the page, then publish only when Dave says go.

No page content, cache version, price, paid file, account or post changed.
