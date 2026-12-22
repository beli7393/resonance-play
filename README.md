# Resonance — print-and-play

**Live site: https://beli7393.github.io/resonance-play/**
**Play the free 60-second solo demo: https://beli7393.github.io/resonance-play/play.html**
**Learn to play in 60 seconds: https://beli7393.github.io/resonance-play/learn.html**
**Look inside the PDFs: https://beli7393.github.io/resonance-play/preview.html**
**Review and press kit (fact sheet, images, free demos): https://beli7393.github.io/resonance-play/review.html**
**Wholesale for game shops (prices, terms, order form, shelf talker): https://beli7393.github.io/resonance-play/shops.html**
**Order Resonance today (order form, paid tiers and wholesale copies): https://beli7393.github.io/resonance-play/order.html**
**Press and launch kit (press release, assets, ready-made posts): https://beli7393.github.io/resonance-play/press/launch-kit.html**
**Share kit (draft cards and posts for Discord, Bluesky and Reddit): https://beli7393.github.io/resonance-play/press/share-discord.jpg · https://beli7393.github.io/resonance-play/press/share-discord.txt · https://beli7393.github.io/resonance-play/press/share-bluesky.jpg · https://beli7393.github.io/resonance-play/press/share-bluesky.txt · https://beli7393.github.io/resonance-play/press/share-reddit.jpg · https://beli7393.github.io/resonance-play/press/share-reddit.txt**
**Launch pack (three post drafts, order page QR code and one-page sell sheet): https://beli7393.github.io/resonance-play/press/launch-pack.html · QR: https://beli7393.github.io/resonance-play/press/launch-pack-qr.svg · Sell sheet: https://beli7393.github.io/resonance-play/press/resonance-sell-sheet.pdf**
**After payment: https://beli7393.github.io/resonance-play/thank-you.html**
**Free 1-page quick start: https://beli7393.github.io/resonance-play/quick-start.pdf**
**Free First 10 Minutes sheet (A4): https://beli7393.github.io/resonance-play/first-10-minutes.pdf**
**Free First 10 Minutes sheet (US Letter): https://beli7393.github.io/resonance-play/first-10-minutes-letter.pdf**
**Free print settings card (A4): https://beli7393.github.io/resonance-play/print-settings-card.pdf**
**Free print settings card (US Letter): https://beli7393.github.io/resonance-play/print-settings-card-letter.pdf**
**Free two-player teach sheet (A4): https://beli7393.github.io/resonance-play/teach-sheet.pdf**
**Free two-player teach sheet (US Letter): https://beli7393.github.io/resonance-play/teach-sheet-letter.pdf**
**Free shop counter taster (A4): https://beli7393.github.io/resonance-play/resonance-shop-taster.pdf**
**Free shop counter taster (US Letter): https://beli7393.github.io/resonance-play/resonance-shop-taster-letter.pdf**
**Free shop flyer (A4): https://beli7393.github.io/resonance-play/resonance-shop-flyer.pdf**
**Free shop flyer (US Letter): https://beli7393.github.io/resonance-play/resonance-shop-flyer-letter.pdf**
**Wholesale order form (A4): https://beli7393.github.io/resonance-play/resonance-wholesale-order-form.pdf**
**Wholesale order form (US Letter): https://beli7393.github.io/resonance-play/resonance-wholesale-order-form-letter.pdf**
**Shelf talker (A6): https://beli7393.github.io/resonance-play/resonance-shelf-talker-a6.pdf**
**Shelf talker (A5): https://beli7393.github.io/resonance-play/resonance-shelf-talker-a5.pdf**
**Try 3 free cards (1 page PDF): https://beli7393.github.io/resonance-play/resonance-free-sampler.pdf**
**Free Starter Pack (A4): https://beli7393.github.io/resonance-play/resonance-starter-pack.pdf**
**Free Starter Pack (US Letter): https://beli7393.github.io/resonance-play/resonance-starter-pack-letter.pdf**
**Free one-page Starter rules summary (A4): https://beli7393.github.io/resonance-play/resonance-starter-rules-summary.pdf**
**Free one-page Starter rules summary (US Letter): https://beli7393.github.io/resonance-play/resonance-starter-rules-summary-letter.pdf**
**Free Campaign Book Two 2-page preview (A4): https://beli7393.github.io/resonance-play/resonance-campaign-book-two-preview.pdf**
**Free Campaign Book Two 2-page preview (US Letter): https://beli7393.github.io/resonance-play/resonance-campaign-book-two-preview-letter.pdf**

## What this repository is

The public Resonance site, served by GitHub Pages from the repository root on `main`.
No build step: the files here are the live site. Paid PDFs and tier ZIPs are not in
this repository; orders go by email (see `order.html`).

The site includes:

- `index.html`: home page, three paid packs (CREW $9, ARCHITECT $15, BROADCAST $25),
  free sampler, buyer FAQ, order by email block and launch-list signup.
- `play.html`: free 60-second browser solo demo with CREW and ARCHITECT paths, share
  result, signup and paid pack links. Also the "How to play in 5 minutes" block.
- `learn.html`: learn to play in 60 seconds.
- `preview.html`: look inside the PDFs and pack samples.
- `review.html`: review and press kit with the reviewer fact sheet and images under `review/`.
- `shops.html`: wholesale terms, order form and Start here path.
- `order.html` and `thank-you.html`: order form for paid tiers and wholesale boxes,
  next steps after payment, and the thank-you page.
- `press/launch-kit.html` and `press/launch-pack.html`: press release, asset pack ZIP,
  share kit, three draft posts, order QR code and sell sheet. Drafts only; nothing is
  posted without Dave's approval.
- Free print-and-play PDFs in the root (A4 and US Letter where offered): quick start,
  First 10 Minutes, print settings card, teach sheet, shop taster, shop flyer,
  wholesale order form, shelf talkers, how-to-play sheet and poster, 30-second video,
  Campaign Book Two preview, 3-card sampler, Starter Pack, Starter rules summary,
  and the First Signal and Deep Sky demos.
- `art/`, `previews/`, `fonts/`, `press/`, `review/`: local images, self-hosted fonts
  with OFL licences, and share assets.
- `payment-config.js`: one `PAYMENT_URL` value for the home page and order page.
  It stays empty, so the buttons use the email fallback.
- `sw.js`, `sitemap.xml`, `robots.txt`: offline cache for the home and demo pages,
  sitemap, and crawler rules.

## Orders, payment and signup

- Order email: mizeandmagic@outlook.com. Orders, payment references and support go
  to this inbox.
- With `PAYMENT_URL` empty, order buttons open a ready-made email. A reply gives a
  payment link, then the matching ZIP is emailed after payment:
  `Resonance_CREW_v1.0.zip`, `Resonance_ARCHITECT_v1.0.zip` or
  `Resonance_BROADCAST_v1.0.zip`.
- Paid files are not in this repository. Do not commit tier PDFs, tier ZIPs or
  order folders.
- The home page and demo end screen signup forms post to the existing Sendm8 form
  (launch list; optional welcome series opt-in on the home page).
- The wholesale tool is `tools/wholesale_order.py`. It checks a wholesale order,
  prints the reply email and copies the order files into one folder. See
  `docs/wholesale-run-2026-12-20.md`. It sends no email and takes no payment.

## Checks

Run from the repository root:

```bash
python3 tools/check_site.py
python3 tools/test_check_site.py
python3 tools/test_wholesale_order.py
```

- `tools/check_site.py` is stdlib only and uses no network. It checks required files,
  local links and anchors, external asset hosts, stylesheet URLs, the sitemap, the
  service worker cache list, `PAYMENT_URL`, the order page tiers and ZIP names, the
  launch kit ZIP contents, and that every published asset is used.
- `tools/test_check_site.py` runs the checker against the real site and against a
  small test site with injected faults.
- `tools/test_wholesale_order.py` needs ReportLab and PyMuPDF. Four copy tests are
  skipped when the paid `downloads/` folder is not present. Set
  `RESONANCE_DOWNLOADS_DIR` (or put `downloads/` next to this repository) to run them.

## Deploy

GitHub Pages serves this repository from the root of `main`. Push to a branch and
open a pull request; do not push straight to `main`. When the service worker cache
list changes, bump the `CACHE` version in `sw.js`.
