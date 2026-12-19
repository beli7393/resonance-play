# Resonance — print-and-play

**Live site: https://beli7393.github.io/resonance-play/**
**Play the free 60-second solo demo: https://beli7393.github.io/resonance-play/play.html**
**Learn to play in 60 seconds: https://beli7393.github.io/resonance-play/learn.html**
**Look inside the PDFs: https://beli7393.github.io/resonance-play/preview.html**
**Review and press kit (fact sheet, images, free demos): https://beli7393.github.io/resonance-play/review.html**
**After payment: https://beli7393.github.io/resonance-play/thank-you.html**
**Free 1-page quick start: https://beli7393.github.io/resonance-play/quick-start.pdf**
**Free First 10 Minutes sheet (A4): https://beli7393.github.io/resonance-play/first-10-minutes.pdf**
**Free First 10 Minutes sheet (US Letter): https://beli7393.github.io/resonance-play/first-10-minutes-letter.pdf**
**Try 3 free cards (1 page PDF): https://beli7393.github.io/resonance-play/resonance-free-sampler.pdf**

Resonance: Base Game is a cooperative sci-fi deck-builder for 1–4 players, sold as print-ready PDFs. The base rulebook includes a one-page one-crew solo mode (70 Harmony, Attune each turn, existing cards only). The live page has the game overview, the three packs ($9 CREW, $15 ARCHITECT, $25 BROADCAST), two free demos, a short FAQ, the launch-list signup and the order path. The home page also has a bolder hero with four real demo cards, price chips for CREW $9, ARCHITECT $15 and BROADCAST $25, a free sampler sticker, a "How it plays in 60 seconds" row with real Pulse and Tune cards, sample card art on each tier card, and one name for the ARCHITECT guide: Maker Guide. The free browser solo demo (`play.html`) starts with a short "How to play in 5 minutes" print-and-play block (print the free 3-card sampler or First Signal starter pack at 100% on US Letter or A4, cut the cards, read one card aloud, take turns, reach the crew goal together) with two buttons: open the free sampler PDF and email an order for CREW $9. It then teaches the one-crew solo mode in 7 guided turns (about 60 seconds) with a picker for CREW or ARCHITECT: CREW uses real Helmsman cards, and ARCHITECT uses real Astronomer cards from the full card set (the ARCHITECT pack adds blank templates and the Maker Guide to the full card set, not new printed cards). At the end it shows the score, a one-line result to copy or share, and a free 1080 × 1080 share image drawn in the browser, plus a launch-list signup and a link to the paid packs; no signup is needed to play or share. The Learn to Play page shows the goal, real cards and a 3-step turn example, with the hero on the first phone screen and the lesson and pack tiers below, with links to the browser demo and the free quick-start sheet. The quick-start sheet (1 page, A4) teaches setup and the first turn, includes the solo line, and points to the free demos, the paid packs and the launch list; the home demo section and the Learn to Play page both link to it. The free First 10 Minutes sheet (1 page, A4 and US Letter versions) is a teach-along for a new player: print and cut, setup, goal, first turn, a worked opening hand, win and lose, and a finish step; the home demo section links to both paper sizes next to the quick-start link. The free 3-card sampler (1 page, US Letter + A4) shows three real cards from First Signal (Pulse, Echo Chamber and Tune) with a short how-to-play strip in plain words; the home demo section links to it. The launch-list signup has an optional second checkbox for the free 4-email welcome series; the stored signup records the choice and time, and no welcome email is sent yet.

## Orders and payment

- **Order:** press **Email an order** on a tier. With `PAYMENT_URL` empty, the button opens the buyer's email app with a ready-made message to **mizeandmagic@outlook.com**: the subject names the tier and price (for example `Resonance order - CREW ($9)`), and the body asks for that pack and has blank lines for name and order details. You get a reply with a payment link, then the PDFs by email after payment. With `PAYMENT_URL` set, the button says **Buy** and opens the checkout link (one Stripe Payment Link with "Customers choose what to pay", or a PayPal link where the buyer enters the amount).
- **Order email:** **mizeandmagic@outlook.com**. Orders, payment references and support all go to this inbox.
- **After paying:** reply to the order email with your payment reference (the receipt number in your payment email, or the email address you used to pay) and your tier (CREW $9, ARCHITECT $15 or BROADCAST $25). The same step is on `thank-you.html`.
- **Buyer FAQ:** the How to order block on home, learn, preview and play has a 6-question Buyer FAQ (what arrives and how fast, paper and printer, pages per pack, cards not cut, file help, and how to ask a question). Every order button has a plain "Right after you pay" line: reply to the order email with your payment reference and tier, and Dave emails the ZIP with the paid PDF files. No delivery time is posted.
- **What Dave sends:** the matching prebuilt ZIP by email after payment. With a Stripe link, Stripe shows Dave the buyer's email and amount (and keeps `client_reference_id=resonance-crew` / `resonance-architect` / `resonance-broadcast` / `resonance-support` on the Checkout Session/payment in the Dashboard); the buyer's reply confirms the payment reference and tier. With a PayPal link, Dave gets the payer email and amount from PayPal and the buyer's reply confirms the reference and tier.
- **Stripe account setup (for Dave):** set the Payment Link's After payment redirect to `https://beli7393.github.io/resonance-play/thank-you.html`, and turn on successful-payment emails in **Personal details → Communication preferences** (`https://dashboard.stripe.com/settings/user`). New Stripe accounts get one email after the first payment only.
- **Signup form:** the home page signup posts to sendm8. The email field joins the launch list (one message when the campaign opens + one reminder before it closes). An optional second checkbox opts in to the free 4-email welcome series; the stored signup records `launch_list`, `welcome_opt_in`, `welcome_consent` and `welcome_consent_at_utc`. No welcome email is sent yet. The demo end screen posts to the same sendm8 form for the launch list only (`welcome_opt_in=no`, `welcome_consent=No`).

This public repository holds only the public site files, the three free demo PDFs, the free quick-start sheet, the free First 10 Minutes teaching sheet (A4 and US Letter) and the free 3-card sampler:

- `index.html` — the sales page (with `og:image` and description meta tags for shared links), including the "How it plays in 60 seconds" card row, the "Inside the packs" section with real sample cards, counts and print format for CREW, ARCHITECT and BROADCAST, sample card art on each tier card, and a short FAQ with 6 common buyer questions
- `play.html` — print-and-play starter block "How to play in 5 minutes" (five plain steps, print at 100% on US Letter or A4, start button for the free sampler PDF, links to the A4 and US Letter starter pack files, order email button for CREW $9), then the free 60-second browser solo demo: pick CREW (Helmsman) or ARCHITECT (Astronomer), 7 guided turns with real cards, score, copy/share result line, free 1080 × 1080 share image, launch-list signup and paid-pack link; fits a 360 px phone screen
- `learn.html` — short Learn to Play page: goal, real card images, a 3-step turn example and pack tiers; the hero fits the first phone screen
- `preview.html`: "Look inside" page: both free demos, the base game contact sheet, one real sample page from each paid pack (CREW rulebook, ARCHITECT card frames, Deep Sky cards) and a side-by-side table of exact contents and A4 / US Letter page counts for CREW, ARCHITECT and BROADCAST
- `review.html`: review and press kit page: one-page fact sheet, three images, free demo links, exact pack facts and honest notes
- `review/`: one-page fact sheet PDF and three review images (1080 × 1080, 1080 × 1920 and 1600 × 600 JPEGs)
- `thank-you.html` — after-payment step: asks the buyer to reply to the order email with their payment reference and tier
- `site.css` — shared styles (self-hosted fonts, responsive layout, motion); `play.html`, `learn.html` and `thank-you.html` add small inline blocks
- `fonts/` — Unbounded and Instrument Sans (SIL OFL 1.1) plus licence files
- `art/` — card images: six rendered from the free First Signal demo PDF (four for the home-page hero, plus Pulse and Tune for the home-page plays row and the Learn to Play page) and nine sample card images from the paid packs for the home page "Inside the packs" section
- `resonance-og-1200x630.jpg` — 1200 × 630 link-preview image set as the home page `og:image` and `twitter:image`
- `preview-cover.jpg` — 1200 × 630 link-preview image used by the preview page
- `previews/` — responsive JPEG and WebP preview pages used by `preview.html`: the free demos, the base game contact sheet and one sample page from each paid pack (`pack-sample-crew`, `pack-sample-architect`, `pack-sample-broadcast`)
- `robots.txt` — search-engine rules
- `sitemap.xml` — lists the home page, preview page, Learn to Play page, browser demo and review kit
- `quick-start.pdf` — free one-page quick-start sheet (A4): goal, setup, first turn, bands, solo line, free demos, paid packs and launch list
- `first-10-minutes.pdf` — free one-page First 10 Minutes teaching sheet for the free First Signal demo (A4): print and cut, setup, goal, first turn, worked opening hand, win and lose, finish step and quick-start link
- `first-10-minutes-letter.pdf` — free one-page First 10 Minutes teaching sheet, US Letter version
- `resonance-free-sampler.pdf` - free one-page US Letter + A4 sampler: 3 real cards (Pulse, Echo Chamber and Tune) and a short how-to-play strip in plain words
- `Resonance_First_Signal_Starter_Pack.pdf` — free First Signal demo (5 pages, A4)
- `Resonance_First_Signal_Starter_Pack_Letter.pdf` — free First Signal demo, US Letter version (6 pages)
- `Resonance_DeepSky_Starter_Pack.pdf` — free Deep Sky demo (6 pages, A4)
- `files/.gitkeep` — empty placeholder; no paid files are stored here

Paid files are not in this repository. The site is served by GitHub Pages from `main` (root folder). Checkout is order-by-email until `PAYMENT_URL` in `index.html` is set to a checkout link.
