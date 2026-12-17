# Resonance — print-and-play

**Live site: https://beli7393.github.io/resonance-play/**
**Look inside the PDFs: https://beli7393.github.io/resonance-play/preview.html**
**After payment: https://beli7393.github.io/resonance-play/thank-you.html**

Resonance: Base Game is a cooperative sci-fi deck-builder for 1–4 players, sold as print-ready PDFs. The live page has the game overview, the three packs ($9 CREW, $15 ARCHITECT, $25 BROADCAST), two free demos, the launch-list signup and the order path.

## Orders and payment

- **Order:** press **Buy** on a tier. With `PAYMENT_URL` empty, the button opens the order box and the buyer emails **belisarius7393@gmail.com** with the tier in the subject. With `PAYMENT_URL` set, the button opens the checkout link (one Stripe Payment Link with "Customers choose what to pay", or a PayPal link where the buyer enters the amount).
- **Order email:** **belisarius7393@gmail.com** — orders, payment references and support all go to this inbox.
- **After paying:** reply to the order email with your payment reference (the receipt number in your payment email, or the email address you used to pay) and your tier (CREW $9, ARCHITECT $15 or BROADCAST $25). The same step is on `thank-you.html`.
- **What Dave sends:** the matching prebuilt ZIP by email after payment, usually within 24 hours. With a Stripe link, Stripe shows Dave the buyer's email and amount (and keeps `client_reference_id=resonance-crew` / `resonance-architect` / `resonance-broadcast` / `resonance-support` on the Checkout Session/payment in the Dashboard); the buyer's reply confirms the payment reference and tier. With a PayPal link, Dave gets the payer email and amount from PayPal and the buyer's reply confirms the reference and tier.
- **Stripe account setup (for Dave):** set the Payment Link's After payment redirect to `https://beli7393.github.io/resonance-play/thank-you.html`, and turn on successful-payment emails in **Personal details → Communication preferences** (`https://dashboard.stripe.com/settings/user`). New Stripe accounts get one email after the first payment only.

This public repository holds only the public site files and the two free demo PDFs:

- `index.html` — the sales page
- `preview.html` — "Look inside" page: real rendered pages from the finished PDFs
- `thank-you.html` — after-payment step: asks the buyer to reply to the order email with their payment reference and tier
- `site.css` — shared styles (self-hosted fonts, responsive layout, motion); `thank-you.html` uses a small inline block for its panel
- `fonts/` — Unbounded and Instrument Sans (SIL OFL 1.1) plus licence files
- `art/` — four card images rendered from the free First Signal demo PDF for the home-page hero
- `preview-cover.jpg` — 1200 × 630 link-preview image used by the page metadata
- `previews/` — four preview JPEGs used by `preview.html`
- `robots.txt` — search-engine rules
- `sitemap.xml` — lists the home page and preview page
- `Resonance_First_Signal_Starter_Pack.pdf` — free First Signal demo (5 pages, A4)
- `Resonance_DeepSky_Starter_Pack.pdf` — free Deep Sky demo (6 pages, A4)
- `files/.gitkeep` — empty placeholder; no paid files are stored here

Paid files are not in this repository. The site is served by GitHub Pages from `main` (root folder). Checkout is order-by-email until `PAYMENT_URL` in `index.html` is set to a checkout link.
