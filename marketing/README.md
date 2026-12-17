# Resonance promo image pack

Free, ready-to-post images for Instagram, Reddit and Gamefound. Built with Pillow only from the real card art in the free First Signal demo. No paid tools, no stock art, no fake claims.

## Files

| File | Size | Use |
|---|---|---|
| `resonance-square-1080x1080.jpg` | 1080 × 1080 | Instagram feed, Reddit image post, Gamefound update / gallery |
| `resonance-og-1200x630.jpg` | 1200 × 630 | Link preview for shared links. Same file is served at `public/resonance-og-1200x630.jpg` and set as the home page `og:image` |
| `resonance-story-1080x1920.jpg` | 1080 × 1920 | Instagram / Facebook story (9:16) |
| `build_promo.py` | — | Generator script (Pillow 13.0.0) |
| `crop_cards.py` | — | Crops the real Pulse and Tune card faces from the demo PDF for the Learn to Play page (PyMuPDF + Pillow) |

All three images are RGB JPEG, under 260 KB each.

## What is in the images

- **Real card faces** cropped from page 2 of `pack/Resonance_First_Signal_Starter_Pack.pdf`: Crew Card (Vesper Station), Signal Drum, Echo Chamber, Phase Tuner, Pulse and Tune. No card face is drawn or invented.
- **Site fonts**: Unbounded (display) and Instrument Sans (text), SIL OFL 1.1, from `public/fonts/`.
- **Palette and orbit rings** match `public/site.css`.

## Claims used (all checked against the site and demo rules)

- Cooperative sci-fi deck-builder
- Print-and-play PDFs · 1–4 players
- Free 5-page demo
- Full game from $9
- No box. No shipping.
- Real cards from the free First Signal demo
- 45–60 min (estimate) · no dice (story image only)
- "Print it. Play it. Win together." (the game is cooperative: players win or lose together)

No sales counts, ratings, awards, review quotes, delivery dates or "best" claims are used.

## Alt text (for posting)

- **Square**: "Resonance promo graphic: cooperative sci-fi deck-builder, print-and-play PDFs for 1–4 players. Real cards from the free First Signal demo: Crew Card, Signal Drum, Echo Chamber and Phase Tuner. Free 5-page demo. Full game from $9. beli7393.github.io/resonance-play"
- **Link preview**: "Resonance: cooperative sci-fi deck-builder. Real cards from the free First Signal demo, free 5-page demo, full game from $9."
- **Story**: "Resonance story graphic: print-and-play PDFs for 1–4 players, 45–60 minutes (estimate), no dice. Real cards from the free First Signal demo. Try the free 5-page demo at beli7393.github.io/resonance-play. Full game from $9, no box, no shipping."

## Suggested post text

**Instagram / Reddit (short):**
> Resonance is a cooperative sci-fi deck-builder for 1–4 players, sold as print-and-play PDFs. Print at home, no box, no shipping. Try the free 5-page demo, or get the full game from $9. Learn to play in 60 seconds: https://beli7393.github.io/resonance-play/learn.html

**Gamefound update (short):**
> The free First Signal demo is live: 5 pages, real cards, one short turn example. Print it, play it, and tell us what you think. Free demo and learn-to-play page: https://beli7393.github.io/resonance-play/

## Rebuild

From the project root:

```bash
.venv/bin/python marketing/crop_cards.py
.venv/bin/python marketing/build_promo.py
```

`crop_cards.py` reads page 2 of `pack/Resonance_First_Signal_Starter_Pack.pdf` and writes `public/art/card-pulse.webp` and `public/art/card-tune.webp` (420 × 587). `build_promo.py` reads `public/art/*.webp` and `public/fonts/*.woff2`, writes the three JPEGs here, and copies the 1200 × 630 image to `public/resonance-og-1200x630.jpg`. Keep that public copy in sync with this folder.

## Posting notes

- **Story safe zones**: the main text and cards sit in the middle; the bottom ~290 px is dark on purpose so the Instagram reply bar and link sticker do not cover the offer box.
- **Link previews**: after changing `og:image`, social sites may keep an old cached preview. Use each site's post inspector / debugger to refresh it.
- **Reddit**: upload the square image directly (do not hotlink). Put the demo link in the post body or first comment if the subreddit removes link posts.
- **Gamefound**: use the square image for updates and the 1200 × 630 image for the project summary / external links.
