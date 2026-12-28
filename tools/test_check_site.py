#!/usr/bin/env python3
"""Tests for tools/check_site.py.

Run:  python3 tools/test_check_site.py
"""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import check_site as C

SITE = C.ROOT / "public" if (C.ROOT / "public" / "daily.js").is_file() else C.ROOT

ZIP_NAME = "press/resonance-launch-kit.zip"
ZIP_FILES = (
    "resonance-launch-kit/README.txt",
    "resonance-launch-kit/press-release.pdf",
    "resonance-launch-kit/press-release.txt",
    "resonance-launch-kit/description.txt",
    "resonance-launch-kit/images/box.jpg",
    "resonance-launch-kit/screenshots/home.jpg",
    "resonance-launch-kit/video/clip.mp4",
    "resonance-launch-kit/promo/post.md",
)
SITEMAP_PAGES = (
    "",
    "play.html",
    "order.html",
    "shops.html",
    "learn.html",
    "preview.html",
    "review.html",
    "press/launch-kit.html",
    "press/launch-pack.html",
    "terms.html",
)
TERMS_FIXTURE = (
    "<h1>What you get, and how refunds work</h1>"
    "<p>You get a download link by email for print-and-play PDF files. You print them at home or at a print shop.</p>"
    "<p>Email mizeandmagic@outlook.com for any order problem.</p>"
    "<p>If a file is wrong or will not open, we send a new file or a fixed download link, or a refund.</p>"
    "<p>CREW, $9: 28 PDFs. ARCHITECT, $15: 51 files, 44 PDFs. BROADCAST, $25: 79 files, 72 PDFs.</p>"
)
MANIFEST_FIXTURE = json.dumps(
    {
        "name": "Resonance free solo demo",
        "short_name": "Resonance",
        "start_url": "play.html",
        "scope": "./",
        "display": "standalone",
        "theme_color": "#070D1D",
        "icons": [
            {"src": src, "sizes": "%dx%d" % (w, h), "type": mime, "purpose": "any"}
            for src, (w, h, mime) in C.MANIFEST_ICONS.items()
        ],
    },
    indent=2,
)
A11Y_JS_FIXTURE = (
    'var MOTION_KEY = "resonance-reduce-motion";\n'
    'var CONTRAST_KEY = "resonance-high-contrast";\n'
    'var root = document.documentElement;\n'
    'var saved = localStorage.getItem(MOTION_KEY); localStorage.setItem(CONTRAST_KEY, "1");\n'
    'root.setAttribute("data-reduce-motion", "false"); root.setAttribute("data-contrast", "normal");\n'
    '// aria-checked prefers-reduced-motion\n'
    'window.ResonanceA11y = { motionOff: function () { return false; } };\n'
)
A11Y_BAR = (
    '<div class="a11y-bar" role="region" aria-label="Display settings">'
    '<div class="a11y-switches">'
    '<button type="button" class="a11y-switch" id="motion-toggle" role="switch" aria-checked="false" data-a11y-switch="motion">Reduce motion</button>'
    '<button type="button" class="a11y-switch" id="contrast-toggle" role="switch" aria-checked="false" data-a11y-switch="contrast">High contrast</button>'
    '</div></div>'
)
PRINT_GUIDE_FIXTURE = (
    '<section class="section print-guide" id="how-to-print" aria-labelledby="how-to-print-title">'
    '<p class="kicker">How to print</p><h2 id="how-to-print-title">Print it at home in a few minutes</h2>'
    '<ul class="print-guide-list">'
    '<li><strong>Paper size</strong>Use A4 or US Letter.</li>'
    '<li><strong>Print on one side</strong>Print single-sided. Do not use double-sided printing.</li>'
    '<li><strong>Card stock</strong>Use card stock for cards and tiles.</li>'
    '<li><strong>Print at 100% scale</strong>Set 100%. Turn off "Fit to page" and "Shrink to fit". Cards should be 63 x 88 mm.</li>'
    '<li><strong>Home printers are fine</strong>Any home printer works.</li>'
    '</ul></section>'
)
DAILY_JS_FIXTURE = (
    'var STREAK_KEY = "resonance-streak";\n'
    'var MISSION_BEST_KEY = "resonance-mission-bests";\n'
    'var THEME_IDS = ["speed", "defence", "combo", "risk"];\n'
    'var THEMES = [{ id: "speed", label: "Speed" }, { id: "defence", label: "Defence" }, { id: "combo", label: "Combo" }, { id: "risk", label: "Risk" }];\n'
    'var STARTER_MISSIONS = [\n'
    '  { id: "flash-finish", title: "Flash Finish", task: "Win.", theme: "speed", starter: true, family: null, finalAttune: null },\n'
    '  { id: "signal-finish", title: "Signal Finish", task: "Win.", theme: "speed", starter: true, family: null, finalAttune: "signal" },\n'
    '  { id: "helmsman-dash", title: "Helmsman Dash", task: "Win.", theme: "speed", starter: true, family: "crew", finalAttune: null },\n'
    '  { id: "architect-watch", title: "Astronomer Watch", task: "Win.", theme: "defence", starter: true, family: "architect", finalAttune: null },\n'
    '  { id: "crew-watch", title: "Helmsman Watch", task: "Win.", theme: "defence", starter: true, family: "crew", finalAttune: null },\n'
    '  { id: "hold-line", title: "Hold the Line", task: "Win.", theme: "defence", starter: true, family: null, finalAttune: null },\n'
    '  { id: "twin-current", title: "Twin Current", task: "Win.", theme: "combo", starter: true, family: "crew", finalAttune: null },\n'
    '  { id: "star-lattice", title: "Star Lattice", task: "Win.", theme: "combo", starter: true, family: "architect", finalAttune: null },\n'
    '  { id: "deep-chain", title: "Deep Chain", task: "Win.", theme: "combo", starter: true, family: null, finalAttune: null },\n'
    '  { id: "harmony-finish", title: "Harmony Finish", task: "Win.", theme: "risk", starter: true, family: null, finalAttune: "harmony" },\n'
    '  { id: "calm-nerves", title: "Calm Nerves", task: "Win.", theme: "risk", starter: true, family: "crew", finalAttune: "harmony" },\n'
    '  { id: "narrow-edge", title: "Narrow Edge", task: "Win.", theme: "risk", starter: true, family: "architect", finalAttune: "signal" }\n'
    '];\n'
    'var STARTER_MISSION_IDS = ["flash-finish", "signal-finish", "helmsman-dash", "architect-watch", "crew-watch", "hold-line", "twin-current", "star-lattice", "deep-chain", "harmony-finish", "calm-nerves", "narrow-edge"];\n'
    'var FREE_DEMO_CARD_CODES = ["H1", "B01"];\n'
    'function guardStarterMission(candidate) {\n'
    '  if (STARTER_MISSION_IDS.indexOf(candidate) === -1) return null;\n'
    '  return missionUsesPaidContent(candidate) ? null : candidate;\n'
    '  }\n'
    'function missionUsesPaidContent(mission) { return !!mission && mission.starter === true; }\n'
    'function missionForDate(dateKey) { return STARTER_MISSIONS[dateSeed(dateKey) % STARTER_MISSION_IDS.length]; }\n'
    '// Math.imul evaluateMission recordPlay displayStreak lastPlayed countdownText formatDateLabel\n'
    '// themeForDate sanitizeMissionBests readMissionBests writeMissionBests recordMissionBest formatMissionBest blueskyShareText discordShareText\n'
)
DAILY_HTML = (
    '<section class="daily-mission" id="daily-mission" aria-labelledby="daily-title">'
    '<span id="daily-number">1 of 12</span> <span id="daily-theme">Speed week</span>'
    '<time id="daily-date" datetime=""></time><h2 id="daily-title">Daily</h2>'
    '<p id="daily-task">Win as CREW.</p><span id="daily-status">Free starter mission</span>'
    '<span id="daily-countdown"></span><p id="daily-streak"></p>'
    '<p class="daily-best" id="daily-best">Personal best: none yet.</p>'
    '<p id="daily-return"></p>'
    '<a class="btn btn-outline btn-sm" id="share-bluesky-btn" href="https://bsky.app/intent/compose?text=" target="_blank" rel="noopener">Share on Bluesky</a>'
    '<button class="btn btn-outline btn-sm" id="share-discord-btn" type="button">Copy Discord text</button>'
    '</section>'
    '<p class="daily-result" id="res-daily"></p>'
    '<p class="result-best" id="res-best">Personal best: none yet.</p>'
)
NEXT_HTML = (
    '<section class="next-step" id="next-step" aria-labelledby="next-step-title">'
    '<div class="next-step-copy"><p class="kicker">Next step</p>'
    '<h3 id="next-step-title">Print the free demo, or get the full game.</h3>'
    '<p class="next-step-played">You played 7 guided rounds of the solo demo: one crew, real cards, goal 70 Harmony.</p>'
    '<p class="next-step-print-free">Free print game: First Signal, 5 pages, 1 to 4 players, 10 to 15 minutes. Rules, cards and tiles to cut.</p>'
    '<p class="next-step-get">The full game PDFs include the cards, crew boards, tiles, tokens and rulebook to print at home.</p></div>'
    '<div class="next-step-action">'
    '<a class="btn btn-primary next-step-link" id="next-step-print" href="https://beli7393.github.io/resonance-play/Resonance_First_Signal_Starter_Pack.pdf" target="_blank" rel="noopener">Print the free First Signal game (5&nbsp;pages)</a>'
    '<a class="btn btn-outline next-step-link" id="next-step-order" href="https://beli7393.github.io/resonance-play/order.html">Order the print-and-play game</a>'
    '<p class="next-step-free">The browser demo and First Signal are both free.</p></div></section>'
)
ANALYTICS_JS_FIXTURE = (
    'var GA_MEASUREMENT_ID = "";\n'
    '// home_view demo_start demo_finish daily_band_seen share_clicked bundle_card_seen order_page_open order_form_submitted itch_link_clicked\n'
    '// https://www.googletagmanager.com/gtag/js?id=\n'
    '// send_page_view: false allow_google_signals: false allow_ad_personalization_signals: false requestIdleCallback\n'
    '// BLOCKED_KEYS addEventListener("load" itch.io window.gtag("event", name, params)\n'
)
MEASURE_MD_TEXT = """# Measure Resonance

## First 30 days
home_view demo_start demo_finish daily_band_seen share_clicked bundle_card_seen order_page_open order_form_submitted itch_link_clicked

## What a good week looks like
Good.

## Read the demo drop-off
Compare demo_start and demo_finish.

## Cookies and privacy
Yes, cookies are set. _ga and _ga_<ID>.
No personal data is sent.

## Turn it off
Change one line: `var GA_MEASUREMENT_ID = "";`
Read numbers at analytics.google.com under Reports -> Engagement -> Events.
"""
NODE = shutil.which("node")
PRESS_KIT_TEXT = """# Resonance press kit

## What is Resonance?

Resonance is a cooperative sci-fi deck-builder for 1 to 4 players. You print the cards, boards and rulebook at home. Tune Vesper Station, build Harmony and seal the vault before the wave hits. There is no box and no shipping.

## Facts

- CREW $9, ARCHITECT $15, BROADCAST $25.
- Free demos: First Signal and Deep Sky. Play: https://beli7393.github.io/resonance-play/play.html
- Screenshots: previews/first-signal-cards-1200.jpg, previews/base-game-pages-1200.jpg, previews/deepsky-demo-pages-1200.jpg.
- Share images: resonance-og-1200x630.jpg, resonance-demo-1200x630.jpg, resonance-bundle-crew-1200x630.jpg, resonance-bundle-architect-1200x630.jpg, resonance-bundle-broadcast-1200x630.jpg.
- Contact: mizeandmagic@outlook.com
"""
FREE_LISTINGS_TEXT = """# Resonance listings

## Ready-to-paste Discord post

text

## itch.io draft body

text

## Three free places to list it

All three need no fee and no card.

### 1. itch.io

text

### 2. BoardGameGeek

text

### 3. PnPFinder

text

Links: https://beli7393.github.io/resonance-play/play.html and https://beli7393.github.io/resonance-play/order.html
"""
PAYMENT_OPTIONS_TEXT = """# Free payment options

Three routes with no monthly fee: Ko-fi Shop, PayPal.Me link and Venmo business profile.

## 1. Ko-fi Shop

5% fee. Digital files are automatic. https://ko-fi.com/pricing

## 2. PayPal.Me link

2.99% fee. No automatic delivery. https://www.paypal.com/us/business/paypal-business-fees

## 3. Venmo business profile

1.9% + $0.10 fee. US only. https://venmo.com/legal/fees

## My pick

I would pick the Ko-fi Shop. It sends digital files automatically.
"""


def jpeg_stub(width: int = 1200, height: int = 630) -> bytes:
    """Tiny byte string with JPEG SOI and SOF0 markers that carries a size."""
    return (
        b"\xff\xd8\xff\xc0\x00\x11\x08"
        + height.to_bytes(2, "big")
        + width.to_bytes(2, "big")
        + b"\x03\x01\x11\x00\x02\x11\x01\x03\x11\x01\xff\xd9"
    )


def png_stub(width: int = 192, height: int = 192) -> bytes:
    """Tiny byte string with a PNG signature and IHDR chunk that carries a size."""
    ihdr = (
        width.to_bytes(4, "big")
        + height.to_bytes(4, "big")
        + b"\x08\x06\x00\x00\x00"
    )
    return (
        b"\x89PNG\r\n\x1a\n"
        + len(ihdr).to_bytes(4, "big")
        + b"IHDR"
        + ihdr
        + b"\x00\x00\x00\x00"
    )


def make_zip(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(path, "w") as archive:
        for name in ZIP_FILES:
            archive.writestr(name, b"x")


def page(prefix: str, rel: str, extra: str = "") -> str:
    title = "Resonance test page: %s title" % rel
    desc = (
        "Resonance test page description for %s. It has enough words to pass the real description check."
        % rel
    )
    canonical = C.SITE if rel == "index.html" else C.SITE + rel
    img = C.PAGE_SHARE_BY_PAGE.get(rel, C.PAGE_SHARE_IMAGE)
    alt = "Resonance test share card for %s with real cards and price." % rel
    robots = '<meta name="robots" content="noindex">' if rel == "thank-you.html" else ""
    head_extra = ""
    if rel == "index.html":
        ld = {
            "@context": "https://schema.org",
            "@graph": [
                {"@type": "WebPage", "url": canonical, "name": title, "description": desc},
                {
                    "@type": "Game",
                    "name": "Resonance",
                    "sameAs": ["https://mizeandmagic.itch.io/resonance-free-demo"],
                    "offers": [
                        {"@type": "Offer", "price": str(price), "priceCurrency": "USD", "url": C.SITE + "order.html"}
                        for price in (9, 15, 25)
                    ],
                },
            ],
        }
        head_extra += '<script type="application/ld+json">' + json.dumps(ld) + "</script>"
    if rel in ("index.html", "order.html"):
        head_extra += '<script src="' + prefix + 'analytics.js" defer></script>'
    if rel in ("index.html", "play.html"):
        head_extra += '<style>html[data-reduce-motion="true"] { scroll-behavior: auto; } html[data-contrast="high"] { background: #fff; }'
        if rel == "play.html":
            head_extra += (
                ' .daily-mission { background: #070D1D; }'
                ' .daily-best { color: #BFE9E2; }'
                ' .result-best { color: #1F2430; }'
                ' html[data-contrast="high"] .daily-mission { background: #000 !important; }'
                ' html[data-contrast="high"] .daily-result { background: #000 !important; }'
                ' html[data-contrast="high"] .daily-best { color: #FFE066 !important; }'
                ' html[data-contrast="high"] .result-best { color: #1F2430 !important; }'
            )
        head_extra += '</style>'
        if rel == "play.html":
            head_extra += '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">'
            head_extra += '<meta name="theme-color" content="#070D1D">'
            head_extra += '<meta name="apple-mobile-web-app-capable" content="yes">'
            head_extra += '<meta name="mobile-web-app-capable" content="yes">'
            head_extra += '<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">'
            head_extra += '<meta name="apple-mobile-web-app-title" content="Resonance">'
            head_extra += '<link rel="apple-touch-icon" sizes="180x180" href="' + prefix + 'icon-180.png">'
            head_extra += '<script src="' + prefix + 'payment-config.js"></script>'
            head_extra += '<script src="' + prefix + 'daily.js" defer></script>'
        head_extra += '<script src="' + prefix + 'a11y.js"></script>'
    return (
        "<!doctype html><html><head><title>" + title + "</title>"
        '<meta name="description" content="' + desc + '">'
        + robots
        + '<link rel="canonical" href="' + canonical + '">'
        '<link rel="manifest" href="' + prefix + 'manifest.webmanifest">'
        '<meta property="og:type" content="website">'
        '<meta property="og:site_name" content="Resonance">'
        '<meta property="og:title" content="' + title + '">'
        '<meta property="og:description" content="' + desc + '">'
        '<meta property="og:url" content="' + canonical + '">'
        '<meta property="og:image" content="' + C.SITE + img + '">'
        '<meta property="og:image:type" content="image/jpeg">'
        '<meta property="og:image:width" content="1200">'
        '<meta property="og:image:height" content="630">'
        '<meta property="og:image:alt" content="' + alt + '">'
        '<meta name="twitter:card" content="summary_large_image">'
        '<meta name="twitter:title" content="' + title + '">'
        '<meta name="twitter:description" content="' + desc + '">'
        '<meta name="twitter:image" content="' + C.SITE + img + '">'
        '<meta name="twitter:image:alt" content="' + alt + '">'
        '<link rel="stylesheet" href="' + prefix + 'site.css">'
        + head_extra
        + '</head>'
        '<body>' + (A11Y_BAR if rel in ("index.html", "play.html") else "")
        + '<main id="main"><a href="#main">Top</a>'
        '<a href="' + prefix + 'index.html">Home</a>'
        '<a href="' + prefix + 'order.html">Order</a>'
        + extra
        + "</main><footer><a href=\"" + prefix + "terms.html\">Terms and refunds</a></footer></body></html>"
    )


def make_site(root: Path) -> None:
    assets = []
    for rel in C.REQUIRED:
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        if path.suffix == ".html":
            continue
        if rel == ZIP_NAME:
            make_zip(path)
        elif rel == "a11y.js":
            path.write_text(A11Y_JS_FIXTURE, encoding="utf-8")
        elif rel == "daily.js":
            path.write_text(DAILY_JS_FIXTURE, encoding="utf-8")
        elif rel == "analytics.js":
            path.write_text(ANALYTICS_JS_FIXTURE, encoding="utf-8")
        elif rel == "manifest.webmanifest":
            path.write_text(MANIFEST_FIXTURE, encoding="utf-8")
        elif rel == "resonance-itch-cover-630x500.jpg":
            path.write_bytes(jpeg_stub(630, 500))
        elif rel in ("icon-180.png", "icon-192.png", "icon-512.png"):
            w, h = C.MANIFEST_ICONS[rel][:2]
            path.write_bytes(png_stub(w, h))
        elif rel in C.SHARE_IMAGES or rel in ("preview-cover.jpg",) + C.PAGE_SHARE_IMAGES:
            path.write_bytes(jpeg_stub())
        else:
            path.write_bytes(b"x")
        if path.suffix.lower() in C.ASSET_SUFFIXES and rel != ZIP_NAME:
            assets.append(rel)
    links = "".join('<a href="%s">file</a>' % rel for rel in assets)
    for rel in C.REQUIRED:
        if not rel.endswith(".html"):
            continue
        depth = "../" if rel.startswith("press/") else ""
        extra = links if rel == "index.html" else ""
        if rel == "press/launch-kit.html":
            extra = '<a href="resonance-launch-kit.zip">ZIP</a>'
            extra += "".join(
                '<img src="../%s" width="1200" height="630" alt="Resonance test share card %s.">'
                % (name, name)
                for name in C.SHARE_IMAGES
            )
        if rel == "index.html":
            extra += (
                '<span id="tiers"></span>'
                '<section class="hero"><p class="eyebrow"><span class="dot"></span>Cooperative</p>'
                '<span class="hero-tier hero-tier--crew"><span>CREW</span><strong>$9</strong></span>'
                '<span class="hero-tier hero-tier--architect"><span>ARCHITECT</span><strong>$15</strong></span>'
                '<span class="hero-tier hero-tier--broadcast"><span>BROADCAST</span><strong>$25</strong></span>'
                '<div class="hero-actions"><a class="btn" href="#tiers">Play</a></div></section>'
                "home_view bundle_card_seen order_form_submitted "
                "<style>\n"
                ".hero .hero-hook > span { display: block; white-space: nowrap; }\n"
                ".hero .eyebrow { border-radius: 999px; }\n"
                "@media (max-width: 640px) {\n"
                "  .hero .hero-hook { font-size: clamp(24px, 7vw, 38px); }\n"
                "  .hero-tiers { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 8px; }\n"
                "  .hero-tier { min-width: 0; }\n"
                "  .hero-tier span { font-size: 10px; letter-spacing: .08em; }\n"
                "}\n"
                "@media (max-width: 520px) {\n"
                "  .hero .eyebrow { border-radius: 16px; }\n"
                "}\n"
                "</style>"
            )
        if rel == "play.html":
            extra += DAILY_HTML + NEXT_HTML + " demo_start demo_finish daily_band_seen share_clicked "
            extra += 'What the full game has id="fg-full" id="fg-full-link" window.PAYMENT_URL '
            extra += (
                '<style>:root { --safe-top: env(safe-area-inset-top, 0px); --safe-bottom: env(safe-area-inset-bottom, 0px); '
                '--safe-left: env(safe-area-inset-left, 0px); --safe-right: env(safe-area-inset-right, 0px); } '
                'html, body { overscroll-behavior: none; touch-action: manipulation; } '
                '.top { padding-top: var(--safe-top); } .pad { padding-bottom: var(--safe-bottom); }</style>'
            )
            extra += '<script src="play-order.js" defer></script>'
            extra += (
                '<script>(function () { var s = document.createElement("script"); '
                's.src = "analytics.js"; s.onload = function () { '
                'document.dispatchEvent(new Event("resonance:analytics-loaded")); }; '
                'window.addEventListener("load", function () { '
                'if (window.requestIdleCallback) window.requestIdleCallback(function () {}); }); '
                'document.addEventListener("pointerdown", function () {}); })();</script>'
            )
            extra += (
                '<script>(function () { if (!("serviceWorker" in navigator)) return; '
                'window.addEventListener("load", function () { '
                'navigator.serviceWorker.register("sw.js").catch(function () {}); }); })();</script>'
            )
            extra += '<script id="demo-data" type="application/json">{"cards":{"H1":{},"B01":{}}}</script>'
            extra += (
                '<script>/* ResonanceDaily daily.missionForDate daily.evaluateMission daily.recordPlay '
                'daily.countdownText daily.streakText daily.themeForDate daily.readMissionBests '
                'daily.recordMissionBest daily.writeMissionBests daily.formatMissionBest '
                'daily.blueskyShareText daily.discordShareText */\n'
                'function updateBlueskyShareLink() { return "https://bsky.app/intent/compose?text="; }\n'
                'function shareLineText() {\n'
                '  return state.win.missionTitle + formatDateLabel;\n'
                '  }\n'
                'function renderShareImage() {\n'
                '  return state.win.missionTitle + state.win.missionPassed;\n'
                '  }\n'
                '</script>'
            )
        if rel == "order.html":
            extra += "CREW $9 ARCHITECT $15 BROADCAST $25 " + C.EMAIL
            extra += " Resonance_CREW_v1.0.zip Resonance_ARCHITECT_v1.0.zip Resonance_BROADCAST_v1.0.zip "
            extra += ' id="order-form" id="after-payment" '
            extra += "The buyer pays on the provider's page. If the provider page does not load. "
            extra += '<section class="order-email-bar" id="order-email"> id="order-pay-online" id="order-pay-online-link" order_page_open order_form_submitted '
        if rel in C.PRINT_GUIDE_PAGES:
            extra += PRINT_GUIDE_FIXTURE
        if rel == "terms.html":
            extra += TERMS_FIXTURE
        if rel in ("index.html", "order.html"):
            extra += '<script src="%spayment-config.js"></script>' % depth
        (root / rel).write_text(page(depth, rel, extra), encoding="utf-8")
    (root / "site.css").write_text(
        '@font-face { src: url("fonts/unbounded-latin.woff2") format("woff2"); }\nbody { color: #000; }\n'
        '@media (max-width: 640px) { .hero-actions .btn { width: 100%; } }\n'
        'html[data-reduce-motion="true"] { scroll-behavior: auto; }\n'
        'html[data-contrast="high"] { --gold: #FFE066; --mint: #8CFFEA; }\n'
        '.a11y-switch { min-height: 44px; }\n.a11y-switches { gap: 8px; }\n',
        encoding="utf-8",
    )
    (root / "sw.js").write_text(
        'var CACHE = "resonance-offline-v10";\n'
        'var CORE = ["play.html", "site.css", "daily.js", "a11y.js", "analytics.js", "play-order.js", "payment-config.js", "manifest.webmanifest", '
        '"fonts/unbounded-latin.woff2", "fonts/instrument-sans-latin.woff2", "icon-180.png", "icon-192.png", "icon-512.png"];\n'
        'function isDemoPath(rel) { return CORE.indexOf(rel) !== -1; }\n'
        'self.addEventListener("install", function (event) { event.waitUntil(caches.open(CACHE).then(function (cache) { return cache.addAll(CORE); })); });\n'
        'self.addEventListener("fetch", function (event) {\n'
        '  var rel = new URL(event.request.url).pathname;\n'
        '  if (!isDemoPath(rel)) return;\n'
        '  caches.open(CACHE).then(function (cache) { cache.put(rel, copy); });\n'
        '});\n',
        encoding="utf-8",
    )
    (root / "sitemap.xml").write_text(
        '<?xml version="1.0"?><urlset>'
        + "".join(
            "<url><loc>%s%s</loc><lastmod>2026-12-22</lastmod></url>" % (C.SITE, p)
            for p in SITEMAP_PAGES
        )
        + "</urlset>",
        encoding="utf-8",
    )
    (root / "payment-config.js").write_text('var PAYMENT_URL = "";\n', encoding="utf-8")
    (root / "robots.txt").write_text(
        "User-agent: *\nAllow: /\nDisallow: /thank-you.html\n\nSitemap: " + C.SITE + "sitemap.xml\n",
        encoding="utf-8",
    )
    docs = root / "docs/launch"
    docs.mkdir(parents=True, exist_ok=True)
    (docs / "press-kit.md").write_text(PRESS_KIT_TEXT, encoding="utf-8")
    (docs / "free-listings.md").write_text(FREE_LISTINGS_TEXT, encoding="utf-8")
    (docs / "payment-options.md").write_text(PAYMENT_OPTIONS_TEXT, encoding="utf-8")
    (docs / "measure.md").write_text(MEASURE_MD_TEXT, encoding="utf-8")


class CheckSiteTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        make_site(self.root)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def run_check(self) -> dict:
        return C.run_checks(self.root)

    def codes(self, result: dict) -> set[str]:
        return {error["code"] for error in result["errors"]}

    def messages(self, result: dict) -> str:
        return " ".join(error["message"] for error in result["errors"])

    def fresh_check(self, mutate) -> tuple[set[str], str]:
        self._tmp.cleanup()
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        make_site(self.root)
        mutate(self.root)
        result = C.run_checks(self.root)
        return self.codes(result), self.messages(result)

    def run_daily_js(self, script: str) -> dict:
        if not NODE:
            self.fail("Node is required for the daily mission logic tests")
        program = "const daily = require(" + json.dumps(str(SITE / "daily.js")) + ");\n" + script
        proc = subprocess.run([NODE, "-e", program], capture_output=True, text=True, timeout=20)
        if proc.returncode != 0:
            self.fail("daily.js logic script failed:\n" + (proc.stderr or proc.stdout))
        return json.loads(proc.stdout.strip().splitlines()[-1])

    def test_synthetic_site_passes(self) -> None:
        result = self.run_check()
        self.assertEqual(result["errors"], [])
        self.assertGreater(result["checks"], 150)

    def test_broken_link_and_anchor_detected(self) -> None:
        path = self.root / "index.html"
        path.write_text(
            path.read_text(encoding="utf-8").replace(
                "</main>", '<a href="missing.pdf">x</a><a href="#nope">y</a></main>'
            ),
            encoding="utf-8",
        )
        result = self.run_check()
        messages = self.messages(result)
        self.assertIn("LINK", self.codes(result))
        self.assertIn("ANCHOR", self.codes(result))
        self.assertIn("missing.pdf", messages)
        self.assertIn("#nope", messages)

    def test_external_script_and_css_blocked(self) -> None:
        path = self.root / "index.html"
        path.write_text(
            path.read_text(encoding="utf-8").replace(
                "</body>", '<script src="https://cdn.example.com/a.js"></script></body>'
            ),
            encoding="utf-8",
        )
        css = self.root / "site.css"
        css.write_text(css.read_text(encoding="utf-8") + '@import "other.css";\n', encoding="utf-8")
        result = self.run_check()
        messages = self.messages(result)
        self.assertIn("EXTERNAL", self.codes(result))
        self.assertIn("cdn.example.com", messages)
        self.assertIn("@import", messages)

    def test_missing_page_and_sitemap_detected(self) -> None:
        (self.root / "play.html").unlink()
        result = self.run_check()
        messages = self.messages(result)
        self.assertIn("MISSING", self.codes(result))
        self.assertIn("SITEMAP", self.codes(result))
        self.assertIn("play.html", messages)


    def test_payment_url_must_stay_empty(self) -> None:
        (self.root / "payment-config.js").write_text(
            'var PAYMENT_URL = "https://ko-fi.com/shop";\n', encoding="utf-8"
        )
        result = self.run_check()
        self.assertIn("PAYMENT", self.codes(result))

    def test_play_payment_config_checked(self) -> None:
        path = self.root / "play.html"
        text = path.read_text(encoding="utf-8")
        path.write_text(
            text.replace('<script src="payment-config.js"></script>', "", 1), encoding="utf-8"
        )
        result = self.run_check()
        self.assertIn("PAYMENT", self.codes(result))
        self.assertIn("play.html does not load payment-config.js", self.messages(result))

    def test_play_second_payment_value_detected(self) -> None:
        path = self.root / "play.html"
        text = path.read_text(encoding="utf-8")
        path.write_text(
            text.replace(
                "window.PAYMENT_URL",
                'window.PAYMENT_URL; var PAYMENT_URL = "https://ko-fi.com/shop"; //',
                1,
            ),
            encoding="utf-8",
        )
        result = self.run_check()
        self.assertIn("PAYMENT", self.codes(result))
        self.assertIn("play.html has a second PAYMENT_URL value", self.messages(result))

    def test_payment_options_doc_missing_pick_detected(self) -> None:
        path = self.root / "docs/launch/payment-options.md"
        path.write_text(
            path.read_text(encoding="utf-8").replace("I would pick the Ko-fi Shop.", "Pick one."),
            encoding="utf-8",
        )
        result = self.run_check()
        self.assertIn("DOCS", self.codes(result))
        self.assertIn("I would pick the Ko-fi Shop.", self.messages(result))

    def test_order_provider_fallback_detected(self) -> None:
        path = self.root / "order.html"
        path.write_text(
            path.read_text(encoding="utf-8").replace(
                "If the provider page does not load", "If the payment page is slow"
            ),
            encoding="utf-8",
        )
        result = self.run_check()
        self.assertIn("ORDER", self.codes(result))
        self.assertIn("If the provider page does not load", self.messages(result))

    def test_order_tiers_detected(self) -> None:
        path = self.root / "order.html"
        path.write_text(path.read_text(encoding="utf-8").replace("ARCHITECT $15", "ARCHITECT"), encoding="utf-8")
        result = self.run_check()
        messages = self.messages(result)
        self.assertIn("ORDER", self.codes(result))
        self.assertIn("ARCHITECT $15", messages)

    def test_next_step_panel_checked(self) -> None:
        def drop_panel(root):
            path = root / "play.html"
            path.write_text(path.read_text(encoding="utf-8").replace(NEXT_HTML, ""), encoding="utf-8")

        codes, messages = self.fresh_check(drop_panel)
        self.assertIn("NEXT", codes)
        self.assertIn("next-step result panel", messages)

    def test_next_step_price_and_third_link_detected(self) -> None:
        def mutate(root):
            path = root / "play.html"
            text = path.read_text(encoding="utf-8")
            text = text.replace(
                '<p class="next-step-free">The browser demo and First Signal are both free.</p>',
                '<a href="https://beli7393.github.io/resonance-play/order.html">Buy</a>'
                '<p class="next-step-free">The browser demo and First Signal are both free. Packs from $9.</p>',
            )
            path.write_text(text, encoding="utf-8")

        codes, messages = self.fresh_check(mutate)
        self.assertIn("NEXT", codes)
        self.assertIn("exactly two links", messages)
        self.assertIn("must not show a price", messages)

    def test_next_step_print_link_needs_new_tab(self) -> None:
        def mutate(root):
            path = root / "play.html"
            text = path.read_text(encoding="utf-8")
            text = text.replace(
                'Resonance_First_Signal_Starter_Pack.pdf" target="_blank" rel="noopener"',
                'Resonance_First_Signal_Starter_Pack.pdf" download',
            )
            path.write_text(text, encoding="utf-8")

        codes, messages = self.fresh_check(mutate)
        self.assertIn("NEXT", codes)
        self.assertIn("must open in a new tab", messages)
        self.assertIn("must not be a forced download", messages)

    def test_zip_members_detected(self) -> None:
        zip_path = self.root / ZIP_NAME
        with zipfile.ZipFile(zip_path) as archive:
            kept = {n: archive.read(n) for n in archive.namelist() if n != "resonance-launch-kit/README.txt"}
        with zipfile.ZipFile(zip_path, "w") as archive:
            for name, data in kept.items():
                archive.writestr(name, data)
        result = self.run_check()
        messages = self.messages(result)
        self.assertIn("ZIP", self.codes(result))
        self.assertIn("README.txt", messages)

    def test_hero_phone_rules_detected(self) -> None:
        def wrap_hook(root):
            path = root / "index.html"
            path.write_text(
                path.read_text(encoding="utf-8").replace(
                    "font-size: clamp(24px, 7vw, 38px);", "font-size: clamp(26px, 8.4vw, 38px);"
                ),
                encoding="utf-8",
            )
        codes, messages = self.fresh_check(wrap_hook)
        self.assertIn("HERO-PHONE", codes)
        self.assertIn("360 px", messages)
        self.assertIn("390 px", messages)
        self.assertNotIn("640 px", messages)

        def chip_and_stack(root):
            path = root / "index.html"
            text = path.read_text(encoding="utf-8")
            text = text.replace("white-space: nowrap;", "")
            text = text.replace("min-width: 0;", "")
            path.write_text(text, encoding="utf-8")
            css = root / "site.css"
            css.write_text(
                css.read_text(encoding="utf-8").replace(".hero-actions .btn { width: 100%; }", ""),
                encoding="utf-8",
            )
        codes, messages = self.fresh_check(chip_and_stack)
        self.assertIn("HERO-PHONE", codes)
        self.assertIn("nowrap", messages)
        self.assertIn("shrinkable columns", messages)
        self.assertIn("stacked full width", messages)

    def test_unused_asset_detected(self) -> None:
        (self.root / "art").mkdir(exist_ok=True)
        (self.root / "art" / "unused.webp").write_bytes(b"x")
        result = self.run_check()
        messages = self.messages(result)
        self.assertIn("UNUSED", self.codes(result))
        self.assertIn("art/unused.webp", messages)

    def test_social_meta_mismatch_detected(self) -> None:
        path = self.root / "index.html"
        text = path.read_text(encoding="utf-8")
        old = '<meta property="og:title" content="Resonance test page: index.html title">'
        self.assertIn(old, text)
        path.write_text(text.replace(old, '<meta property="og:title" content="Wrong share title">'), encoding="utf-8")
        result = self.run_check()
        messages = self.messages(result)
        self.assertIn("SOCIAL", self.codes(result))
        self.assertIn("og:title does not match", messages)

    def test_title_checks_detected(self) -> None:
        def short_title(root):
            index = root / "index.html"
            text = index.read_text(encoding="utf-8")
            old_title = "<title>Resonance test page: index.html title</title>"
            text = text.replace(old_title, "<title>Short</title>")
            text = text.replace('content="Resonance test page: index.html title"', 'content="Short"')
            index.write_text(text, encoding="utf-8")

        def duplicate_title(root):
            index_title = "Resonance test page: index.html title"
            learn = root / "learn.html"
            text = learn.read_text(encoding="utf-8")
            text = text.replace("Resonance test page: learn.html title", index_title)
            learn.write_text(text, encoding="utf-8")

        cases = ((short_title, "title length"), (duplicate_title, "duplicate title"))
        for mutate, message in cases:
            with self.subTest(message=message):
                codes, messages = self.fresh_check(mutate)
                self.assertIn("TITLE", codes)
                self.assertIn(message, messages)

    def test_jsonld_checks_detected(self) -> None:
        def bad_context(root):
            index = root / "index.html"
            text = index.read_text(encoding="utf-8")
            text = text.replace('"@context": "https://schema.org"', '"@context": "https://example.com"', 1)
            index.write_text(text, encoding="utf-8")

        def broken_json(root):
            index = root / "index.html"
            text = index.read_text(encoding="utf-8")
            text = text.replace('<script type="application/ld+json">', '<script type="application/ld+json">{', 1)
            index.write_text(text, encoding="utf-8")

        def drop_block(root):
            index = root / "index.html"
            text = index.read_text(encoding="utf-8")
            start = text.index('<script type="application/ld+json">')
            end = text.index("</script>", start) + len("</script>")
            index.write_text(text[:start] + text[end:], encoding="utf-8")

        def wrong_price(root):
            index = root / "index.html"
            text = index.read_text(encoding="utf-8")
            text = text.replace('"price": "9"', '"price": "12"', 1)
            index.write_text(text, encoding="utf-8")

        cases = (
            (bad_context, "@context must be https://schema.org"),
            (broken_json, "not valid JSON"),
            (drop_block, "needs one JSON-LD block"),
            (wrong_price, "offers must list the three pack prices"),
        )
        for mutate, message in cases:
            with self.subTest(message=message):
                codes, messages = self.fresh_check(mutate)
                self.assertIn("JSONLD", codes)
                self.assertIn(message, messages)

    def test_share_image_size_detected(self) -> None:
        for name in ("resonance-bundle-crew-1200x630.jpg",) + C.PAGE_SHARE_IMAGES:
            with self.subTest(name=name):
                def mutate(root, name=name):
                    (root / name).write_bytes(jpeg_stub(600, 315))
                codes, messages = self.fresh_check(mutate)
                self.assertIn("SHARE", codes)
                self.assertIn(name, messages)
                self.assertIn("1200 x 630", messages)

    def test_page_share_image_over_200kb_detected(self) -> None:
        for name in C.PAGE_SHARE_IMAGES:
            with self.subTest(name=name):
                def mutate(root, name=name):
                    (root / name).write_bytes(jpeg_stub() + b"0" * 200001)
                codes, messages = self.fresh_check(mutate)
                self.assertIn("SHARE", codes)
                self.assertIn(name, messages)
                self.assertIn("200 KB", messages)

    def test_share_image_wrong_page_detected(self) -> None:
        for rel in ("index.html", "play.html", "order.html"):
            with self.subTest(rel=rel):
                def mutate(root, rel=rel):
                    page_path = root / rel
                    text = page_path.read_text(encoding="utf-8")
                    want = C.PAGE_SHARE_BY_PAGE[rel]
                    self.assertIn(want, text)
                    page_path.write_text(text.replace(want, C.PAGE_SHARE_IMAGE), encoding="utf-8")
                codes, messages = self.fresh_check(mutate)
                self.assertIn("SHARE", codes)
                self.assertIn(rel + ": og:image should be", messages)

    def test_print_guide_missing_detected(self) -> None:
        index = self.root / "index.html"
        text = index.read_text(encoding="utf-8")
        self.assertIn(PRINT_GUIDE_FIXTURE, text)
        index.write_text(text.replace(PRINT_GUIDE_FIXTURE, ""), encoding="utf-8")
        result = self.run_check()
        messages = self.messages(result)
        self.assertIn("PRINT", self.codes(result))
        self.assertIn("index.html: expected one How to print section", messages)

    def test_print_guide_too_long_detected(self) -> None:
        index = self.root / "index.html"
        text = index.read_text(encoding="utf-8")
        old = "<li><strong>Home printers are fine</strong>Any home printer works.</li>"
        self.assertIn(old, text)
        new = "<li><strong>Home printers are fine</strong>Any home printer works." + " word" * 200 + "</li>"
        index.write_text(text.replace(old, new), encoding="utf-8")
        result = self.run_check()
        messages = self.messages(result)
        self.assertIn("PRINT", self.codes(result))
        self.assertIn("must be under 200 words", messages)

    def test_share_image_missing_from_launch_kit_detected(self) -> None:
        kit = self.root / "press" / "launch-kit.html"
        text = kit.read_text(encoding="utf-8")
        name = "resonance-bundle-broadcast-1200x630.jpg"
        old = '<img src="../%s" width="1200" height="630" alt="Resonance test share card %s.">' % (name, name)
        self.assertIn(old, text)
        new = '<img src="../preview-cover.jpg" width="1200" height="630" alt="Resonance test share card preview.">'
        kit.write_text(text.replace(old, new), encoding="utf-8")
        result = self.run_check()
        messages = self.messages(result)
        self.assertIn("SHARE", self.codes(result))
        self.assertIn("does not show share image " + name, messages)

    def test_manifest_checks_detected(self) -> None:
        def missing_link(root):
            index = root / "index.html"
            text = index.read_text(encoding="utf-8")
            index.write_text(text.replace('<link rel="manifest" href="manifest.webmanifest">', ""), encoding="utf-8")

        def invalid_json(root):
            (root / "manifest.webmanifest").write_text("{not json", encoding="utf-8")

        def icon_wrong_size(root):
            (root / "icon-192.png").write_bytes(png_stub(180, 180))

        def icon_missing(root):
            (root / "icon-512.png").unlink()

        cases = (
            (missing_link, "index.html: missing manifest link"),
            (invalid_json, "manifest.webmanifest is not valid JSON"),
            (icon_wrong_size, "manifest icon icon-192.png must be a real 192x192 image"),
            (icon_missing, "manifest icon is missing (HTTP 404): icon-512.png"),
        )
        for mutate, message in cases:
            with self.subTest(message=message):
                codes, messages = self.fresh_check(mutate)
                self.assertIn("PWA", codes)
                self.assertIn(message, messages)

    def test_ios_checks_detected(self) -> None:
        def no_viewport_fit(root):
            play = root / "play.html"
            text = play.read_text(encoding="utf-8")
            play.write_text(text.replace(", viewport-fit=cover", ""), encoding="utf-8")

        def no_apple_icon(root):
            play = root / "play.html"
            text = play.read_text(encoding="utf-8")
            play.write_text(text.replace('<link rel="apple-touch-icon" sizes="180x180" href="icon-180.png">', ""), encoding="utf-8")

        def no_apple_capable(root):
            play = root / "play.html"
            text = play.read_text(encoding="utf-8")
            play.write_text(text.replace('<meta name="apple-mobile-web-app-capable" content="yes">', ""), encoding="utf-8")

        def no_safe_top(root):
            play = root / "play.html"
            text = play.read_text(encoding="utf-8")
            play.write_text(text.replace("--safe-top: env(safe-area-inset-top, 0px); ", ""), encoding="utf-8")

        def no_overscroll(root):
            play = root / "play.html"
            text = play.read_text(encoding="utf-8")
            play.write_text(text.replace("overscroll-behavior: none; touch-action", "touch-action"), encoding="utf-8")

        def icon_180_wrong_size(root):
            (root / "icon-180.png").write_bytes(png_stub(192, 192))

        def icon_180_not_cached(root):
            sw = root / "sw.js"
            text = sw.read_text(encoding="utf-8")
            sw.write_text(text.replace('"icon-180.png", ', ""), encoding="utf-8")

        cases = (
            (no_viewport_fit, "IOS", "play.html viewport must include viewport-fit=cover for the safe-area insets"),
            (no_apple_icon, "IOS", "play.html must link the 180x180 home-screen icon icon-180.png"),
            (no_apple_capable, "IOS", "play.html is missing its iPhone home-screen tag: apple-mobile-web-app-capable=yes"),
            (no_safe_top, "IOS", "play.html styles must read env(safe-area-inset-top)"),
            (no_overscroll, "IOS", "play.html styles must stop page bounce with overscroll-behavior: none"),
            (icon_180_wrong_size, "PWA", "manifest icon icon-180.png must be a real 180x180 image"),
            (icon_180_not_cached, "SW", "sw.js CORE list must include icon-180.png"),
        )
        for mutate, code, message in cases:
            with self.subTest(message=message):
                codes, messages = self.fresh_check(mutate)
                self.assertIn(code, codes)
                self.assertIn(message, messages)

    def test_sw_core_entries_detected(self) -> None:
        def missing_file(root):
            sw = root / "sw.js"
            sw.write_text(
                sw.read_text(encoding="utf-8").replace('"play.html"', '"play.html", "art/nope.webp"'),
                encoding="utf-8",
            )

        def paid_path(root):
            sw = root / "sw.js"
            sw.write_text(
                sw.read_text(encoding="utf-8").replace(
                    '"play.html"',
                    '"play.html", "downloads/CREW/Resonance_Base_Rulebook.pdf", "order.html"',
                ),
                encoding="utf-8",
            )

        def non_demo_page(root):
            sw = root / "sw.js"
            sw.write_text(
                sw.read_text(encoding="utf-8").replace('"site.css"', '"site.css", "index.html"'),
                encoding="utf-8",
            )

        cases = (
            (missing_file, ("art/nope.webp",)),
            (paid_path, (
                "sw.js CORE list must not hold a paid path or download page",
                "downloads/CREW/Resonance_Base_Rulebook.pdf",
                "order.html",
            )),
            (non_demo_page, ("sw.js CORE list must hold only demo files: index.html",)),
        )
        for mutate, needles in cases:
            with self.subTest(needles=needles):
                codes, messages = self.fresh_check(mutate)
                self.assertIn("SW", codes)
                for needle in needles:
                    self.assertIn(needle, messages)

    def test_sw_guard_missing_detected(self) -> None:
        play = self.root / "play.html"
        text = play.read_text(encoding="utf-8")
        self.assertIn('if (!("serviceWorker" in navigator)) return;', text)
        play.write_text(text.replace('if (!("serviceWorker" in navigator)) return;', ""), encoding="utf-8")
        result = self.run_check()
        messages = self.messages(result)
        self.assertIn("SW", self.codes(result))
        self.assertIn("play.html must register sw.js only behind a serviceWorker guard", messages)

    def test_play_daily_blocking_detected(self) -> None:
        play = self.root / "play.html"
        text = play.read_text(encoding="utf-8")
        self.assertIn('<script src="daily.js" defer></script>', text)
        play.write_text(
            text.replace('<script src="daily.js" defer></script>', '<script src="daily.js"></script>'),
            encoding="utf-8",
        )
        result = self.run_check()
        self.assertIn("DAILY", self.codes(result))
        self.assertIn("play.html: does not load daily.js", self.messages(result))

    def test_play_late_analytics_missing_detected(self) -> None:
        play = self.root / "play.html"
        text = play.read_text(encoding="utf-8")
        self.assertIn('s.src = "analytics.js"', text)
        play.write_text(text.replace('s.src = "analytics.js"', 's.src = "other.js"'), encoding="utf-8")
        result = self.run_check()
        self.assertIn("ANALYTICS", self.codes(result))
        self.assertIn("play.html: must load analytics.js after the first turn", self.messages(result))

    def test_terms_checks_detected(self) -> None:
        def missing_footer_link(root):
            index = root / "index.html"
            text = index.read_text(encoding="utf-8")
            index.write_text(text.replace('<a href="terms.html">Terms and refunds</a>', ""), encoding="utf-8")

        def missing_refund(root):
            terms = root / "terms.html"
            text = terms.read_text(encoding="utf-8")
            terms.write_text(
                text.replace("we send a new file or a fixed download link, or a refund", "we reply by email"),
                encoding="utf-8",
            )

        def em_dash(root):
            terms = root / "terms.html"
            text = terms.read_text(encoding="utf-8")
            terms.write_text(text.replace("What you get,", "What you get \u2014"), encoding="utf-8")

        cases = (
            (missing_footer_link, "footer has no link to terms.html"),
            (missing_refund, "terms.html is missing plain buyer facts"),
            (em_dash, "em dash or en dash"),
        )
        for mutate, message in cases:
            with self.subTest(message=message):
                codes, messages = self.fresh_check(mutate)
                self.assertIn("TERMS", codes)
                self.assertIn(message, messages)

    def test_robots_and_noindex_sitemap_detected(self) -> None:
        robots = self.root / "robots.txt"
        robots.write_text(
            robots.read_text(encoding="utf-8").replace("Sitemap: " + C.SITE + "sitemap.xml", ""),
            encoding="utf-8",
        )
        sitemap = self.root / "sitemap.xml"
        sitemap.write_text(
            sitemap.read_text(encoding="utf-8").replace(
                C.SITE + "press/launch-kit.html", C.SITE + "thank-you.html"
            ),
            encoding="utf-8",
        )
        result = self.run_check()
        messages = self.messages(result)
        self.assertIn("ROBOTS", self.codes(result))
        self.assertIn("SITEMAP", self.codes(result))
        self.assertIn("Sitemap line", messages)
        self.assertIn("must not list noindex page: thank-you.html", messages)
        self.assertIn("sitemap.xml is missing press/launch-kit.html", messages)

    def test_press_kit_word_count_detected(self) -> None:
        press_kit = self.root / "docs" / "launch" / "press-kit.md"
        text = press_kit.read_text(encoding="utf-8")
        press_kit.write_text(text.replace("There is no box and no shipping.", "There is no box."), encoding="utf-8")
        result = self.run_check()
        messages = self.messages(result)
        self.assertIn("DOCS", self.codes(result))
        self.assertIn("exactly 40 words", messages)

    def test_missing_listing_doc_detected(self) -> None:
        (self.root / "docs" / "launch" / "free-listings.md").unlink()
        result = self.run_check()
        messages = self.messages(result)
        self.assertIn("DOCS", self.codes(result))
        self.assertIn("missing launch doc: docs/launch/free-listings.md", messages)

    def test_a11y_switch_checks_detected(self) -> None:
        def motion_removed(root):
            path = root / "index.html"
            text = path.read_text(encoding="utf-8")
            old = (
                '<button type="button" class="a11y-switch" id="motion-toggle" role="switch" '
                'aria-checked="false" data-a11y-switch="motion">Reduce motion</button>'
            )
            path.write_text(text.replace(old, ""), encoding="utf-8")

        def contrast_role(root):
            path = root / "play.html"
            text = path.read_text(encoding="utf-8")
            old = 'id="contrast-toggle" role="switch" aria-checked="false"'
            path.write_text(text.replace(old, 'id="contrast-toggle" aria-checked="false"'), encoding="utf-8")

        cases = (
            (motion_removed, ("motion-toggle", "Reduce motion")),
            (contrast_role, ("contrast-toggle", "High contrast")),
        )
        for mutate, needles in cases:
            with self.subTest(needles=needles):
                codes, messages = self.fresh_check(mutate)
                self.assertIn("A11Y", codes)
                for needle in needles:
                    self.assertIn(needle, messages)

    def test_a11y_supporting_rules_detected(self) -> None:
        def script_and_css(root):
            play = root / "play.html"
            text = play.read_text(encoding="utf-8")
            play.write_text(text.replace('<script src="a11y.js"></script>', ""), encoding="utf-8")
            css = root / "site.css"
            css.write_text(
                css.read_text(encoding="utf-8").replace('html[data-contrast="high"] { --gold: #FFE066; --mint: #8CFFEA; }\n', ""),
                encoding="utf-8",
            )

        def storage_key(root):
            path = root / "a11y.js"
            text = path.read_text(encoding="utf-8")
            path.write_text(text.replace("resonance-reduce-motion", "motion"), encoding="utf-8")

        def touch_size(root):
            css = root / "site.css"
            text = css.read_text(encoding="utf-8")
            text = text.replace(".a11y-switch { min-height: 44px; }", ".a11y-switch { min-height: 30px; }")
            text = text.replace(".a11y-switches { gap: 8px; }", ".a11y-switches { gap: 2px; }")
            css.write_text(text, encoding="utf-8")

        def sw_and_tokens(root):
            sw = root / "sw.js"
            text = sw.read_text(encoding="utf-8")
            sw.write_text(text.replace('"a11y.js", ', ""), encoding="utf-8")
            css = root / "site.css"
            text = css.read_text(encoding="utf-8")
            css.write_text(text.replace("--gold: #FFE066; --mint: #8CFFEA;", "--gold: #EEE; --mint: #EEE;"), encoding="utf-8")

        cases = (
            (script_and_css, (
                "play.html: does not load a11y.js",
                "site.css: missing html[data-contrast=\"high\"] CSS rules",
            )),
            (storage_key, ("Reduce motion storage key",)),
            (touch_size, ("at least 44px high", "8px gap")),
            (sw_and_tokens, (
                "sw.js CORE list must include a11y.js",
                "amber token must stay #FFE066",
                "mint token must stay #8CFFEA",
            )),
        )
        for mutate, needles in cases:
            with self.subTest(needles=needles):
                codes, messages = self.fresh_check(mutate)
                self.assertIn("A11Y", codes)
                for needle in needles:
                    self.assertIn(needle, messages)


    def test_daily_seed_shared_and_bounded(self) -> None:
        out = self.run_daily_js("""
          const seeded = [];
          for (let i = 0; i < 366; i++) {
            const key = new Date(Date.UTC(2026, 0, 1 + i)).toISOString().slice(0, 10);
            const m = daily.missionForDate(key);
            seeded.push(m && m.id);
          }
          const invalid = ["2026-02-30", "today", "2026-12-22?mission=deepsky", "", null].map(daily.missionForDate);
          const guardInjected = daily.guardStarterMission({ id: "crew-watch", starter: true, family: "crew", finalAttune: null, cards: ["S14"] });
          const guardUnknown = daily.guardStarterMission({ id: "deepsky-watch", starter: true, family: "crew", finalAttune: null });
          const paidFlags = [
            daily.missionUsesPaidContent({ id: "x", title: "Deep Sky", task: "x", starter: true, family: null, finalAttune: null }),
            daily.missionUsesPaidContent({ id: "x", title: "x", task: "x", starter: false, family: null, finalAttune: null }),
            daily.missionUsesPaidContent({ id: "x", title: "x", task: "x", starter: true, family: "broadcast", finalAttune: null }),
            daily.missionUsesPaidContent({ id: "x", title: "x", task: "x", starter: true, family: null, finalAttune: null, pack: "broadcast" }),
            daily.missionUsesPaidContent({ id: "x", title: "x", task: "x", starter: true, family: null, finalAttune: null, unlock: ["D01"] })
          ];
          const frozen = Object.isFrozen(daily.STARTER_MISSIONS) && Object.isFrozen(daily.STARTER_MISSIONS[0]);
          let pushFailed = false;
          try { daily.STARTER_MISSIONS.push({ id: "paid" }); } catch (e) { pushFailed = true; }
          const byId = id => daily.STARTER_MISSIONS.find(m => m.id === id);
          const base = { win: true, family: "crew", finalAttune: "signal", harmony: 70, dissonance: 6, score: 3, rounds: 7, bought: 6, chains: 22, finalTurnCards: 10, finalTurnHarmony: 26 };
          console.log(JSON.stringify({
            known: [20, 21, 22, 23].map(d => daily.missionForDate("2026-12-" + d).id),
            seedKnown: daily.dateSeed("2026-12-22"),
            seedRepeat: daily.dateSeed("2026-12-22") === daily.dateSeed("2026-12-22"),
            seedDiffers: daily.dateSeed("2026-12-22") !== daily.dateSeed("2026-12-23"),
            repeatSame: daily.missionForDate("2026-12-22").id === daily.missionForDate("2026-12-22").id,
            allowed: daily.STARTER_MISSION_IDS,
            allAllowed: seeded.every(id => daily.STARTER_MISSION_IDS.includes(id)),
            coversAll: daily.STARTER_MISSION_IDS.every(id => seeded.includes(id)),
            invalid: invalid,
            guardInjected: guardInjected,
            guardUnknown: guardUnknown,
            paidFlags: paidFlags,
            frozen: frozen,
            pushFailed: pushFailed,
            countAfterPush: daily.STARTER_MISSIONS.length,
            evalCrewPass: daily.evaluateMission(byId("crew-watch"), base),
            evalCrewFail: daily.evaluateMission(byId("crew-watch"), { ...base, family: "architect" }),
            evalHarmonyPass: daily.evaluateMission(byId("harmony-finish"), { ...base, finalAttune: "harmony" }),
            evalHarmonyFail: daily.evaluateMission(byId("harmony-finish"), base),
            evalLowHarmony: daily.evaluateMission(byId("crew-watch"), { ...base, harmony: 69 }),
            evalPaidMission: daily.evaluateMission({ id: "deepsky-watch", starter: true, family: "crew", finalAttune: null, title: "Deep Sky", task: "x" }, base),
            freeCards: daily.FREE_DEMO_CARD_CODES.length,
            paidCardInGuard: daily.FREE_DEMO_CARD_CODES.some(c => /^D[0-9]/.test(c))
          }));
        """)
        self.assertEqual(out["known"], ["helmsman-dash", "architect-watch", "crew-watch", "hold-line"])
        self.assertEqual(out["seedKnown"], 1176776296)
        self.assertTrue(out["seedRepeat"])
        self.assertTrue(out["seedDiffers"])
        self.assertTrue(out["repeatSame"])
        self.assertEqual(out["allowed"], ["flash-finish", "signal-finish", "helmsman-dash", "architect-watch", "crew-watch", "hold-line", "twin-current", "star-lattice", "deep-chain", "harmony-finish", "calm-nerves", "narrow-edge"])
        self.assertTrue(out["allAllowed"])
        self.assertTrue(out["coversAll"])
        self.assertEqual(out["invalid"], [None, None, None, None, None])
        self.assertIsNone(out["guardInjected"])
        self.assertIsNone(out["guardUnknown"])
        self.assertEqual(out["paidFlags"], [True, True, True, True, True])
        self.assertTrue(out["frozen"])
        self.assertTrue(out["pushFailed"])
        self.assertEqual(out["countAfterPush"], 12)
        self.assertTrue(out["evalCrewPass"])
        self.assertFalse(out["evalCrewFail"])
        self.assertTrue(out["evalHarmonyPass"])
        self.assertFalse(out["evalHarmonyFail"])
        self.assertFalse(out["evalLowHarmony"])
        self.assertFalse(out["evalPaidMission"])
        self.assertEqual(out["freeCards"], 23)
        self.assertFalse(out["paidCardInGuard"])

    def test_daily_streak_save_and_reset(self) -> None:
        out = self.run_daily_js("""
          let saved = {};
          const mem = {
            getItem(k) { return Object.prototype.hasOwnProperty.call(saved, k) ? saved[k] : null; },
            setItem(k, v) { saved[k] = String(v); }
          };
          function use(record) {
            saved = {};
            if (record !== undefined) saved[daily.STREAK_KEY] = JSON.stringify(record);
          }
          use();
          const fresh = daily.readStreak(mem);
          const yesterdayFresh = daily.recordPlay(fresh, "2026-12-21");
          const today1 = daily.recordPlay(fresh, "2026-12-22");
          const same = daily.recordPlay(today1, "2026-12-22");
          const next1 = daily.recordPlay(same, "2026-12-23");
          const next2 = daily.recordPlay(next1, "2026-12-24");
          const alive = daily.displayStreak({ lastPlayed: "2026-12-24", current: 3, best: 5 }, "2026-12-25");
          const broken = daily.displayStreak({ lastPlayed: "2026-12-24", current: 3, best: 5 }, "2026-12-26");
          const reset = daily.recordPlay({ lastPlayed: "2026-12-24", current: 3, best: 5 }, "2026-12-26");
          const futureDisplay = daily.displayStreak({ lastPlayed: "2026-12-28", current: 2, best: 4 }, "2026-12-22");
          const futureRecord = daily.recordPlay({ lastPlayed: "2026-12-28", current: 2, best: 4 }, "2026-12-22");
          const dst = daily.recordPlay({ lastPlayed: "2026-03-08", current: 1, best: 1 }, "2026-03-09");
          use({ lastPlayed: "not-a-date", current: 7, best: 9 });
          const badDate = daily.readStreak(mem);
          saved = { [daily.STREAK_KEY]: "{bad json" };
          const badJson = daily.readStreak(mem);
          use({ lastPlayed: "2026-12-21", current: -2, best: "x" });
          const badCounts = daily.readStreak(mem);
          use();
          const written = daily.writeStreak(mem, next2);
          const readBack = daily.readStreak(mem);
          const storageAfterWrite = saved[daily.STREAK_KEY];
          const throwing = { getItem() { throw new Error("blocked"); }, setItem() { throw new Error("blocked"); } };
          const throwRead = daily.readStreak(throwing);
          const throwWrite = daily.writeStreak(throwing, next2);
          console.log(JSON.stringify({
            key: daily.STREAK_KEY,
            fresh: fresh,
            emptyText: daily.streakText(fresh, "2026-12-22"),
            yesterdayFresh: yesterdayFresh,
            yesterdayAlive: daily.displayStreak(yesterdayFresh, "2026-12-22"),
            today1: today1,
            same: same,
            next1: next1,
            next2: next2,
            alive: alive,
            broken: broken,
            reset: reset,
            futureDisplay: futureDisplay,
            futureRecord: futureRecord,
            dst: dst,
            badDate: badDate,
            badJson: badJson,
            badCounts: badCounts,
            written: written,
            readBack: readBack,
            storageAfterWrite: storageAfterWrite,
            throwRead: throwRead,
            throwWrite: throwWrite,
            textNext2: daily.streakText(next2, "2026-12-24"),
            textBroken: daily.streakText({ lastPlayed: "2026-12-24", current: 3, best: 5 }, "2026-12-26"),
            textYesterday: daily.streakText(yesterdayFresh, "2026-12-22"),
            countdown: [
              daily.countdownText(new Date(2026, 11, 21, 23, 59, 59)),
              daily.countdownText(new Date(2026, 11, 22, 0, 0, 0))
            ],
            dateLabel: daily.formatDateLabel("2026-12-21"),
            yesterdayDay: daily.dateKeyFromDate(new Date(2026, 11, 21, 23, 59, 50)),
            yesterdayMission: daily.missionForDate("2026-12-21").id
          }));
        """)
        self.assertEqual(out["key"], "resonance-streak")
        self.assertEqual(out["fresh"], {"lastPlayed": None, "current": 0, "best": 0})
        self.assertEqual(out["emptyText"], "Days played in a row: 0 · Best streak: 0 days")
        self.assertEqual(out["yesterdayFresh"], {"lastPlayed": "2026-12-21", "current": 1, "best": 1})
        self.assertEqual(out["yesterdayAlive"], {"lastPlayed": "2026-12-21", "current": 1, "best": 1})
        self.assertEqual(out["today1"], {"lastPlayed": "2026-12-22", "current": 1, "best": 1})
        self.assertEqual(out["same"], {"lastPlayed": "2026-12-22", "current": 1, "best": 1})
        self.assertEqual(out["next1"], {"lastPlayed": "2026-12-23", "current": 2, "best": 2})
        self.assertEqual(out["next2"], {"lastPlayed": "2026-12-24", "current": 3, "best": 3})
        self.assertEqual(out["alive"], {"lastPlayed": "2026-12-24", "current": 3, "best": 5})
        self.assertEqual(out["broken"], {"lastPlayed": "2026-12-24", "current": 0, "best": 5})
        self.assertEqual(out["reset"], {"lastPlayed": "2026-12-26", "current": 1, "best": 5})
        self.assertEqual(out["futureDisplay"], {"lastPlayed": "2026-12-28", "current": 0, "best": 4})
        self.assertEqual(out["futureRecord"], {"lastPlayed": "2026-12-22", "current": 1, "best": 4})
        self.assertEqual(out["dst"], {"lastPlayed": "2026-03-09", "current": 2, "best": 2})
        self.assertEqual(out["badDate"], {"lastPlayed": None, "current": 0, "best": 9})
        self.assertEqual(out["badJson"], {"lastPlayed": None, "current": 0, "best": 0})
        self.assertEqual(out["badCounts"], {"lastPlayed": "2026-12-21", "current": 1, "best": 1})
        self.assertEqual(out["written"], out["next2"])
        self.assertEqual(out["readBack"], out["next2"])
        self.assertEqual(json.loads(out["storageAfterWrite"]), out["next2"])
        self.assertEqual(out["throwRead"], {"lastPlayed": None, "current": 0, "best": 0})
        self.assertEqual(out["throwWrite"], out["next2"])
        self.assertEqual(out["textNext2"], "Days played in a row: 3 · Best streak: 3 days")
        self.assertEqual(out["textBroken"], "Days played in a row: 0 · Best streak: 5 days")
        self.assertEqual(out["textYesterday"], "Days played in a row: 1 · Best streak: 1 day")
        self.assertEqual(out["countdown"], ["Next daily mission in 00:00:01", "Next daily mission in 23:59:59"])
        self.assertEqual(out["dateLabel"], "21 Dec 2026")
        self.assertEqual(out["yesterdayDay"], "2026-12-21")
        self.assertEqual(out["yesterdayMission"], "architect-watch")

    def test_daily_page_guards_detected(self) -> None:
        def markup(root):
            play = root / "play.html"
            text = play.read_text(encoding="utf-8")
            text = text.replace('<script src="daily.js" defer></script>', "")
            text = text.replace('<time id="daily-date"', '<time')
            text = text.replace('<p class="daily-result" id="res-daily"></p>', "")
            text = text.replace("state.win.missionPassed", "state.win.score")
            play.write_text(text, encoding="utf-8")
            sw = root / "sw.js"
            sw.write_text(sw.read_text(encoding="utf-8").replace('"daily.js", ', ""), encoding="utf-8")

        def seed(root):
            path = root / "daily.js"
            text = path.read_text(encoding="utf-8")
            text = text.replace("Math.imul", "Math.floor")
            text = text.replace('var FREE_DEMO_CARD_CODES = ["H1", "B01"];', 'var FREE_DEMO_CARD_CODES = ["H1", "B01", "D01"];')
            text = text.replace("STARTER_MISSION_IDS.indexOf(candidate) === -1", "false")
            path.write_text(text, encoding="utf-8")

        def streak(root):
            path = root / "daily.js"
            text = path.read_text(encoding="utf-8")
            text = text.replace('var STREAK_KEY = "resonance-streak";', 'var STREAK_KEY = "streak";')
            text = text.replace("countdownText", "clockText")
            path.write_text(text, encoding="utf-8")
            play = root / "play.html"
            text = play.read_text(encoding="utf-8")
            text = text.replace("daily.countdownText", "clockText").replace("daily.recordPlay", "savePlay")
            text = text.replace('<span id="daily-countdown"></span>', '<span id="countdown"></span>')
            play.write_text(text, encoding="utf-8")

        def theme(root):
            play = root / "play.html"
            text = play.read_text(encoding="utf-8")
            for needle in ('id="daily-theme"', 'id="daily-best"', 'id="res-best"', 'id="share-bluesky-btn"', 'id="share-discord-btn"'):
                text = text.replace(needle, needle.replace('id="', 'id="x-', 1))
            for token in ("daily.themeForDate", "daily.readMissionBests", "daily.recordMissionBest", "daily.writeMissionBests", "daily.formatMissionBest", "daily.blueskyShareText", "daily.discordShareText"):
                text = text.replace(token, token.split(".")[1] + "Gone")
            text = text.replace(' target="_blank" rel="noopener"', ' target="_self"')
            play.write_text(text, encoding="utf-8")
            path = root / "daily.js"
            dtext = path.read_text(encoding="utf-8")
            dtext = dtext.replace("blueskyShareText", "bskyGone").replace("discordShareText", "chatGone")
            path.write_text(dtext, encoding="utf-8")

        cases = (
            (markup, (
                "play.html: does not load daily.js",
                "missing daily date",
                "missing result daily mission line",
                "renderShareImage must include the daily mission result",
                "sw.js CORE list must include daily.js",
            )),
            (seed, (
                "missing the date seed hash",
                "FREE_DEMO_CARD_CODES must match the free demo cards exactly",
                "guardStarterMission must enforce both",
            )),
            (streak, (
                "missing the streak storage key",
                "missing the daily countdown function",
                "missing daily countdown",
                "missing streak saving (daily.recordPlay)",
            )),
            (theme, (
                "missing daily theme label",
                "missing daily personal best",
                "missing result personal best",
                "missing Bluesky share button",
                "missing Discord share button",
                "Bluesky share button must open a new tab",
                "Bluesky share text function",
                "Discord share text function",
            )),
        )
        for mutate, needles in cases:
            with self.subTest(needles=needles):
                codes, messages = self.fresh_check(mutate)
                self.assertIn("DAILY", codes)
                for needle in needles:
                    self.assertIn(needle, messages)

    def test_daily_new_missions_cannot_require_paid_card_or_pack(self) -> None:
        out = self.run_daily_js("""
          const outcomes = [
            { win: true, family: "crew", finalAttune: "signal", harmony: 70, dissonance: 6, score: 3, rounds: 7, bought: 6, chains: 22, finalTurnCards: 10, finalTurnHarmony: 26,
              cards: ["A1","A2","B01","B02","H1","H2","S03","S05","S06","S07","S09","S11","S12","S13","S14","S15","S17","S19","S22","S32","S33","S34","S36"] },
            { win: true, family: "crew", finalAttune: "harmony", harmony: 70, dissonance: 6, score: 3, rounds: 7, bought: 6, chains: 21, finalTurnCards: 9, finalTurnHarmony: 26,
              cards: ["A1","A2","B01","B02","H1","H2","S03","S05","S06","S07","S09","S11","S12","S13","S14","S15","S17","S19","S22","S32","S33","S34","S36"] },
            { win: true, family: "architect", finalAttune: "signal", harmony: 70, dissonance: 6, score: 3, rounds: 7, bought: 6, chains: 25, finalTurnCards: 10, finalTurnHarmony: 19,
              cards: ["A1","A2","B01","B02","H1","H2","S03","S05","S06","S07","S09","S11","S12","S13","S14","S15","S17","S19","S22","S32","S33","S34","S36"] },
            { win: true, family: "architect", finalAttune: "harmony", harmony: 70, dissonance: 6, score: 3, rounds: 7, bought: 6, chains: 24, finalTurnCards: 9, finalTurnHarmony: 19,
              cards: ["A1","A2","B01","B02","H1","H2","S03","S05","S06","S07","S09","S11","S12","S13","S14","S15","S17","S19","S22","S32","S33","S34","S36"] }
          ];
          const themeCounts = {};
          const allowedKeys = ["id", "title", "task", "starter", "theme", "family", "finalAttune", "minFinalTurnCards", "minFinalTurnHarmony", "minChains", "maxDissonance"];
          const summaries = daily.STARTER_MISSIONS.map(m => {
            themeCounts[m.theme] = (themeCounts[m.theme] || 0) + 1;
            return {
              id: m.id,
              theme: m.theme,
              free: !daily.missionUsesPaidContent(m),
              guarded: !!daily.guardStarterMission(m),
              keysAllowed: Object.keys(m).every(k => allowedKeys.includes(k)),
              cleanText: !/broadcast|deep\s*sky|paid|pack|campaign|template|unlock/i.test([m.id, m.title, m.task].join(" ")),
              reachable: outcomes.some(o => daily.evaluateMission(m, o))
            };
          });
          const outcomesOnFreeCards = outcomes.every(o => o.cards.every(c => daily.FREE_DEMO_CARD_CODES.includes(c)));
          const base = daily.STARTER_MISSIONS[0];
          const injected = [
            Object.assign({}, base, { cards: ["D01"] }),
            Object.assign({}, base, { pack: "broadcast" }),
            Object.assign({}, base, { unlock: ["D01"] }),
            Object.assign({}, base, { minCards: 1 })
          ].map(m => daily.missionUsesPaidContent(m) && daily.guardStarterMission(m) === null);
          console.log(JSON.stringify({
            poolSize: daily.STARTER_MISSIONS.length,
            ids: daily.STARTER_MISSIONS.map(m => m.id),
            themeIds: daily.THEME_IDS,
            themeCounts: themeCounts,
            summaries: summaries,
            outcomesOnFreeCards: outcomesOnFreeCards,
            freeCardCount: daily.FREE_DEMO_CARD_CODES.length,
            injected: injected,
            poolVersion: daily.POOL_VERSION
          }));
        """)
        self.assertEqual(out["poolSize"], 12)
        self.assertEqual(len(set(out["ids"])), 12)
        self.assertEqual(out["themeIds"], ["speed", "defence", "combo", "risk"])
        self.assertEqual(out["themeCounts"], {"speed": 3, "defence": 3, "combo": 3, "risk": 3})
        self.assertTrue({"crew-watch", "architect-watch", "signal-finish", "harmony-finish"}.issubset(set(out["ids"])))
        for summary in out["summaries"]:
            self.assertTrue(summary["free"], summary["id"])
            self.assertTrue(summary["guarded"], summary["id"])
            self.assertTrue(summary["keysAllowed"], summary["id"])
            self.assertTrue(summary["cleanText"], summary["id"])
            self.assertTrue(summary["reachable"], summary["id"])
        self.assertTrue(out["outcomesOnFreeCards"])
        self.assertEqual(out["freeCardCount"], 23)
        self.assertEqual(out["injected"], [True, True, True, True])
        self.assertEqual(out["poolVersion"], 2)

    def test_daily_personal_best_saved_per_mission(self) -> None:
        out = self.run_daily_js("""
          let saved = {};
          const mem = {
            getItem(k) { return Object.prototype.hasOwnProperty.call(saved, k) ? saved[k] : null; },
            setItem(k, v) { saved[k] = String(v); }
          };
          function setSaved(obj) {
            saved = {};
            Object.keys(obj).forEach(k => { saved[k] = typeof obj[k] === "string" ? obj[k] : JSON.stringify(obj[k]); });
          }
          setSaved({});
          const key = daily.MISSION_BEST_KEY;
          const fresh = daily.readMissionBests(mem);
          const first = daily.writeMissionBests(mem, daily.recordMissionBest(fresh, "crew-watch", { score: 3, rounds: 7 }));
          const keysAfterFirstWrite = Object.keys(saved).sort();
          const firstStored = saved[key];
          const readFirst = daily.readMissionBests(mem);
          const improved = daily.recordMissionBest(readFirst, "crew-watch", { score: 4, rounds: 9 });
          const fewer = daily.recordMissionBest(improved, "crew-watch", { score: 2, rounds: 6 });
          const tie = daily.recordMissionBest(fewer, "crew-watch", { score: 4, rounds: 6 });
          const other = daily.recordMissionBest(tie, "flash-finish", { score: 5, rounds: 7 });
          const unknown = daily.recordMissionBest(other, "paid-mission", { score: 9, rounds: 1 });
          const badResult = daily.recordMissionBest(other, "crew-watch", { score: "x", rounds: 5 });
          setSaved({
            [key]: {
              "crew-watch": { score: 5, turns: 8 },
              "not-a-mission": { score: 9, turns: 1 },
              "flash-finish": { score: "x", turns: 2 },
              "deep-chain": { score: 4, turns: 0 }
            },
            "resonance-streak": { lastPlayed: "2026-12-21", current: 3, best: 5 }
          });
          const beforeStreak = saved["resonance-streak"];
          const sanitized = daily.readMissionBests(mem);
          const writtenSanitized = daily.writeMissionBests(mem, sanitized);
          const afterStreak = saved["resonance-streak"];
          const readSanitized = JSON.parse(saved[key]);
          saved = { [key]: "{bad json" };
          const badJson = daily.readMissionBests(mem);
          const throwing = { getItem() { throw new Error("blocked"); }, setItem() { throw new Error("blocked"); } };
          const throwRead = daily.readMissionBests(throwing);
          const throwWrite = daily.writeMissionBests(throwing, first);
          console.log(JSON.stringify({
            key: key,
            separateKey: key !== daily.STREAK_KEY,
            fresh: fresh,
            first: first,
            keysAfterFirstWrite: keysAfterFirstWrite,
            firstStored: firstStored,
            readFirst: readFirst,
            improved: improved,
            fewer: fewer,
            tie: tie,
            other: other,
            unknown: unknown,
            badResult: badResult,
            sanitized: sanitized,
            writtenSanitized: writtenSanitized,
            beforeStreak: beforeStreak,
            afterStreak: afterStreak,
            readSanitized: readSanitized,
            badJson: badJson,
            throwRead: throwRead,
            throwWrite: throwWrite,
            textNone: daily.formatMissionBest(null, 9),
            textFirst: daily.formatMissionBest({ score: 3, turns: 7 }, 9),
            textTie: daily.formatMissionBest(tie["crew-watch"], 9),
            textOneTurn: daily.formatMissionBest({ score: 9, turns: 1 }, 9)
          }));
        """)
        self.assertEqual(out["key"], "resonance-mission-bests")
        self.assertTrue(out["separateKey"])
        self.assertEqual(out["fresh"], {})
        self.assertEqual(out["first"], {"crew-watch": {"score": 3, "turns": 7}})
        self.assertEqual(out["keysAfterFirstWrite"], ["resonance-mission-bests"])
        self.assertEqual(json.loads(out["firstStored"]), out["first"])
        self.assertEqual(out["readFirst"], out["first"])
        self.assertEqual(out["improved"], {"crew-watch": {"score": 4, "turns": 7}})
        self.assertEqual(out["fewer"], {"crew-watch": {"score": 4, "turns": 6}})
        self.assertEqual(out["tie"], {"crew-watch": {"score": 4, "turns": 6}})
        self.assertEqual(out["other"], {"crew-watch": {"score": 4, "turns": 6}, "flash-finish": {"score": 5, "turns": 7}})
        self.assertEqual(out["unknown"], out["other"])
        self.assertEqual(out["badResult"], out["other"])
        self.assertEqual(out["sanitized"], {"crew-watch": {"score": 5, "turns": 8}})
        self.assertEqual(out["writtenSanitized"], {"crew-watch": {"score": 5, "turns": 8}})
        self.assertEqual(out["beforeStreak"], out["afterStreak"])
        self.assertEqual(out["readSanitized"], out["sanitized"])
        self.assertEqual(out["badJson"], {})
        self.assertEqual(out["throwRead"], {})
        self.assertEqual(out["throwWrite"], out["first"])
        self.assertEqual(out["textNone"], "Personal best: none yet.")
        self.assertEqual(out["textFirst"], "Personal best: 3/9 score · 7 turns")
        self.assertEqual(out["textTie"], "Personal best: 4/9 score · 6 turns")
        self.assertEqual(out["textOneTurn"], "Personal best: 9/9 score · 1 turn")

    def test_daily_bluesky_and_discord_share_text(self) -> None:
        out = self.run_daily_js("""
          const url = "https://beli7393.github.io/resonance-play/play.html";
          const pass = {
            score: 3, scoreMax: 9, crewName: "Helmsman", familyLabel: "CREW",
            harmony: 70, harmonyGoal: 70, dissonance: 6, dissonanceLimit: 9, rounds: 7,
            missionTitle: "Helmsman Watch", missionPassed: true, dateLabel: "22 Dec 2026",
            streakCurrent: 4, streakBest: 7
          };
          const fail = {
            score: 1, scoreMax: 9, crewName: "Astronomer", familyLabel: "ARCHITECT",
            harmony: 70, harmonyGoal: 70, dissonance: 8, dissonanceLimit: 9, rounds: 7,
            missionTitle: "Astronomer Watch", missionPassed: false, dateLabel: "21 Dec 2026",
            streakCurrent: 1, streakBest: 2
          };
          const noMission = {
            score: 3, scoreMax: 9, crewName: "Helmsman", familyLabel: "CREW",
            harmony: 70, harmonyGoal: 70, dissonance: 6, dissonanceLimit: 9, rounds: 7,
            missionTitle: "", missionPassed: undefined, dateLabel: "",
            streakCurrent: null, streakBest: null
          };
          const invalid = [null, {}, { score: 3 }, "x"].map(x => [daily.blueskyShareText(x, url), daily.discordShareText(x, url)]);
          const badUrl = [daily.blueskyShareText(pass, "javascript:alert(1)"), daily.discordShareText(pass, "")];
          console.log(JSON.stringify({
            bluePass: daily.blueskyShareText(pass, url),
            blueFail: daily.blueskyShareText(fail, url),
            blueLong: daily.blueskyShareText(Object.assign({}, fail, { streakCurrent: 365, streakBest: 999 }), url),
            blueNoMission: daily.blueskyShareText(noMission, url),
            discordPass: daily.discordShareText(pass, url),
            discordFail: daily.discordShareText(fail, url),
            discordNoMission: daily.discordShareText(noMission, url),
            invalid: invalid,
            badUrl: badUrl
          }));
        """)
        blue_pass = out["bluePass"]
        blue_fail = out["blueFail"]
        self.assertLessEqual(len(blue_pass), 300)
        self.assertLessEqual(len(blue_fail), 300)
        self.assertLessEqual(len(out["blueLong"]), 300)
        self.assertIn("https://beli7393.github.io/resonance-play/play.html", blue_pass)
        self.assertIn("https://beli7393.github.io/resonance-play/play.html", blue_fail)
        self.assertIn("https://beli7393.github.io/resonance-play/play.html", out["blueLong"])
        for piece in ("3/9", "Helmsman", "CREW", "70 Harmony", "6 Dissonance", "7 rounds", "Helmsman Watch", "PASSED", "4 days in a row, best 7"):
            self.assertIn(piece, blue_pass)
        for piece in ("1/9", "Astronomer", "ARCHITECT", "8 Dissonance", "NOT PASSED", "1 day in a row, best 2"):
            self.assertIn(piece, blue_fail)
        self.assertNotEqual(blue_pass, blue_fail)
        self.assertNotIn("Daily starter mission", out["blueNoMission"])
        self.assertNotIn("Streak", out["blueNoMission"])
        self.assertIn("3/9", out["blueNoMission"])
        discord_pass = out["discordPass"]
        discord_fail = out["discordFail"]
        self.assertTrue(discord_pass.startswith("**Resonance free solo demo**"))
        self.assertIn("Score: **3/9**", discord_pass)
        self.assertIn("Daily starter mission (22 Dec 2026): **Helmsman Watch - PASSED**", discord_pass)
        self.assertIn("Streak: 4 days in a row (best 7)", discord_pass)
        self.assertTrue(discord_fail.startswith("**Resonance free solo demo**"))
        self.assertIn("Score: **1/9**", discord_fail)
        self.assertIn("**Astronomer Watch - NOT PASSED**", discord_fail)
        self.assertIn("Streak: 1 day in a row (best 2)", discord_fail)
        self.assertNotEqual(discord_pass, discord_fail)
        self.assertGreaterEqual(discord_pass.count("\n"), 3)
        self.assertNotIn("Daily starter mission", out["discordNoMission"])
        self.assertNotIn("Streak", out["discordNoMission"])
        self.assertIn("https://beli7393.github.io/resonance-play/play.html", discord_pass)
        for pair in out["invalid"]:
            self.assertEqual(pair, ["", ""])
        self.assertEqual(out["badUrl"], ["", ""])
        low = " ".join([blue_pass, blue_fail, out["blueLong"], discord_pass, discord_fail, out["blueNoMission"], out["discordNoMission"]]).lower()
        for word in ("hurry", "last chance", "limited time", "act now", "today only", "don't miss", "dont miss", "before it ends", "buy", "purchase", "paid"):
            self.assertNotIn(word, low)

    def test_analytics_guard_checks_detected(self) -> None:
        def missing_event_and_defer(root):
            path = root / "analytics.js"
            path.write_text(path.read_text(encoding="utf-8").replace("demo_finish", "demo_gone"), encoding="utf-8")
            index = root / "index.html"
            index.write_text(
                index.read_text(encoding="utf-8").replace(
                    '<script src="analytics.js" defer></script>',
                    '<script src="analytics.js"></script>',
                ),
                encoding="utf-8",
            )

        def bad_id_and_external_script(root):
            path = root / "analytics.js"
            path.write_text(
                path.read_text(encoding="utf-8").replace(
                    'var GA_MEASUREMENT_ID = "";', 'var GA_MEASUREMENT_ID = "not-a-ga-id";'
                ),
                encoding="utf-8",
            )
            play = root / "play.html"
            play.write_text(
                play.read_text(encoding="utf-8").replace(
                    "</head>", '<script src="https://cdn.example.com/bad.js"></script></head>'
                ),
                encoding="utf-8",
            )

        cases = (
            (missing_event_and_defer, (
                "missing event: demo_finish",
                "must load analytics.js with defer",
            )),
            (bad_id_and_external_script, (
                "GA_MEASUREMENT_ID must be empty or a G- Measurement ID",
                "must not add another external script",
            )),
        )
        for mutate, needles in cases:
            with self.subTest(needles=needles):
                codes, messages = self.fresh_check(mutate)
                self.assertIn("ANALYTICS", codes)
                for needle in needles:
                    self.assertIn(needle, messages)

    def test_measure_doc_missing_cookie_and_off_switch_detected(self) -> None:
        path = self.root / "docs/launch/measure.md"
        text = path.read_text(encoding="utf-8")
        text = text.replace("Cookies and privacy", "Privacy").replace("cookies are set", "storage").replace('GA_MEASUREMENT_ID = ""', "GA_MEASUREMENT_ID")
        path.write_text(text, encoding="utf-8")
        result = self.run_check()
        messages = self.messages(result)
        self.assertIn("MEASURE", self.codes(result))
        self.assertIn("cookies explanation", messages)
        self.assertIn("one-line off switch", messages)

    def test_analytics_js_loader_and_privacy_block(self) -> None:
        if not NODE:
            self.fail("Node is required for the analytics loader test")
        real = json.dumps(str(SITE / "analytics.js"))
        script = r"""
const fs = require("fs");
const vm = require("vm");
const src = fs.readFileSync(SOURCE, "utf8").replace('var GA_MEASUREMENT_ID = "";', 'var GA_MEASUREMENT_ID = "' + process.env.GA_TEST_ID + '";');
function boot(id) {
  const queue = [];
  const scripts = [];
  const listeners = {};
  const window = {
    dataLayer: queue,
    location: { href: "https://beli7393.github.io/resonance-play/index.html" },
    setTimeout: function (fn) { fn(); },
    requestIdleCallback: function (fn) { fn(); },
    addEventListener: function (name, fn) { listeners[name] = fn; }
  };
  const document = {
    readyState: "interactive",
    createElement: function () { return {}; },
    head: { appendChild: function (s) { scripts.push(s); } },
    documentElement: { appendChild: function (s) { scripts.push(s); } },
    addEventListener: function () {}
  };
  window.window = window;
  window.document = document;
  const code = id === null ? fs.readFileSync(SOURCE, "utf8") : src;
  vm.runInNewContext(code, { window: window, document: document, URL: URL, console: console });
  return { window: window, queue: queue, scripts: scripts, listeners: listeners };
}
const off = boot(null);
off.window.ResonanceAnalytics.track("home_view", {});
if (off.listeners.load) off.listeners.load();
const on = boot(process.env.GA_TEST_ID);
on.listeners.load();
on.window.ResonanceAnalytics.track("demo_finish", { family: "crew", score: 3, rounds: 7, mission_passed: true, email: "x@example.com", name: "Test" });
on.window.ResonanceAnalytics.track("home_view", {});
on.window.ResonanceAnalytics.track("not_an_event", {});
function clean(args) { try { return Array.from(args); } catch (e) { return args; } }
console.log(JSON.stringify({
  offEnabled: off.window.ResonanceAnalytics.enabled,
  offCalls: off.queue.length,
  offScripts: off.scripts.length,
  onEnabled: on.window.ResonanceAnalytics.enabled,
  onScripts: on.scripts.map(function (s) { return { src: s.src, async: s.async }; }),
  onCalls: on.queue.map(clean),
  events: on.window.ResonanceAnalytics.events
}));
"""
        import os

        results = {}
        env = dict(os.environ, GA_TEST_ID="G-TEST123456")
        proc = subprocess.run(
            [NODE, "-e", "const SOURCE = " + real + ";\n" + script],
            capture_output=True,
            text=True,
            timeout=20,
            env=env,
        )
        if proc.returncode != 0:
            self.fail("analytics.js script failed:\n" + (proc.stderr or proc.stdout))
        out = json.loads(proc.stdout.strip().splitlines()[-1])
        self.assertFalse(out["offEnabled"])
        self.assertEqual(out["offCalls"], 0)
        self.assertEqual(out["offScripts"], 0)
        self.assertTrue(out["onEnabled"])
        self.assertEqual(len(out["onScripts"]), 1)
        self.assertEqual(out["onScripts"][0]["src"], "https://www.googletagmanager.com/gtag/js?id=G-TEST123456")
        self.assertTrue(out["onScripts"][0]["async"])
        calls = out["onCalls"]
        self.assertEqual(calls[0][0], "js")
        self.assertEqual(calls[1][0], "config")
        self.assertEqual(calls[1][1], "G-TEST123456")
        self.assertFalse(calls[1][2]["send_page_view"])
        self.assertFalse(calls[1][2]["allow_ad_personalization_signals"])
        finish = calls[2]
        self.assertEqual(finish[0], "event")
        self.assertEqual(finish[1], "demo_finish")
        self.assertEqual(finish[2], {"family": "crew", "score": 3, "rounds": 7, "mission_passed": True})
        self.assertEqual(calls[3][1], "home_view")
        self.assertEqual(len(calls), 4)

if __name__ == "__main__":
    unittest.main(verbosity=2)
