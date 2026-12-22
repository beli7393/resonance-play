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
DAILY_JS_FIXTURE = (
    'var STREAK_KEY = "resonance-streak";\n'
    'var STARTER_MISSIONS = [\n'
    '  {\n'
    '    id: "crew-watch",\n'
    '    title: "Helmsman Watch",\n'
    '    task: "Win as CREW (Helmsman) with 70 Harmony.",\n'
    '    starter: true,\n'
    '    family: "crew",\n'
    '    finalAttune: null\n'
    '  },\n'
    '  {\n'
    '    id: "architect-watch",\n'
    '    title: "Astronomer Watch",\n'
    '    task: "Win as ARCHITECT (Astronomer) with 70 Harmony.",\n'
    '    starter: true,\n'
    '    family: "architect",\n'
    '    finalAttune: null\n'
    '  }\n'
    '];\n'
    'var STARTER_MISSION_IDS = ["crew-watch", "architect-watch"];\n'
    'var FREE_DEMO_CARD_CODES = ["H1", "B01"];\n'
    'function guardStarterMission(candidate) {\n'
    '  if (STARTER_MISSION_IDS.indexOf(candidate) === -1) return null;\n'
    '  return missionUsesPaidContent(candidate) ? null : candidate;\n'
    '  }\n'
    'function missionUsesPaidContent(mission) { return !!mission && mission.starter === true; }\n'
    'function missionForDate(dateKey) { return STARTER_MISSIONS[dateSeed(dateKey) % STARTER_MISSION_IDS.length]; }\n'
    '// Math.imul evaluateMission recordPlay displayStreak lastPlayed countdownText formatDateLabel\n'
)
DAILY_HTML = (
    '<section class="daily-mission" id="daily-mission" aria-labelledby="daily-title">'
    '<time id="daily-date" datetime=""></time><h2 id="daily-title">Daily</h2>'
    '<p id="daily-task">Win as CREW.</p><span id="daily-status">Free starter mission</span>'
    '<span id="daily-countdown"></span><p id="daily-streak"></p><p id="daily-return"></p></section>'
    '<p class="daily-result" id="res-daily"></p>'
)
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
    if rel == "index.html":
        img = "resonance-og-1200x630.jpg"
    elif rel == "play.html":
        img = "resonance-demo-1200x630.jpg"
    elif rel == "preview.html":
        img = "preview-cover.jpg"
    else:
        img = "resonance-og-1200x630.jpg"
    alt = "Resonance test share card for %s with real cards and price." % rel
    robots = '<meta name="robots" content="noindex">' if rel == "thank-you.html" else ""
    head_extra = ""
    if rel in ("index.html", "play.html"):
        head_extra = '<style>html[data-reduce-motion="true"] { scroll-behavior: auto; } html[data-contrast="high"] { background: #fff; }'
        if rel == "play.html":
            head_extra += (
                ' .daily-mission { background: #070D1D; }'
                ' html[data-contrast="high"] .daily-mission { background: #000 !important; }'
                ' html[data-contrast="high"] .daily-result { background: #000 !important; }'
            )
        head_extra += '</style>'
        if rel == "play.html":
            head_extra += '<script src="' + prefix + 'daily.js"></script>'
        head_extra += '<script src="' + prefix + 'a11y.js"></script>'
    return (
        "<!doctype html><html><head><title>" + title + "</title>"
        '<meta name="description" content="' + desc + '">'
        + robots
        + '<link rel="canonical" href="' + canonical + '">'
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
        + "</main></body></html>"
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
        elif rel in C.SHARE_IMAGES or rel == "preview-cover.jpg":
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
            extra += DAILY_HTML
            extra += '<script id="demo-data" type="application/json">{"cards":{"H1":{},"B01":{}}}</script>'
            extra += (
                '<script>/* ResonanceDaily daily.missionForDate daily.evaluateMission daily.recordPlay '
                'daily.countdownText daily.streakText */\n'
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
            extra += '<section class="order-email-bar" id="order-email"> id="order-pay-online" id="order-pay-online-link" '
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
        'var CACHE = "resonance-offline-v1";\n'
        'var CORE = ["./", "a11y.js", "daily.js", "index.html", "site.css", "order.html", "play.html"];\n',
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

    def run_daily_js(self, script: str) -> dict:
        if not NODE:
            self.fail("Node is required for the daily mission logic tests")
        program = "const daily = require(" + json.dumps(str(Path(C.ROOT) / "daily.js")) + ");\n" + script
        proc = subprocess.run([NODE, "-e", program], capture_output=True, text=True, timeout=20)
        if proc.returncode != 0:
            self.fail("daily.js logic script failed:\n" + (proc.stderr or proc.stdout))
        return json.loads(proc.stdout.strip().splitlines()[-1])

    def test_synthetic_site_passes(self) -> None:
        result = self.run_check()
        self.assertEqual(result["errors"], [])
        self.assertGreater(result["checks"], 150)

    def test_real_site_passes(self) -> None:
        result = C.run_checks(C.ROOT)
        self.assertEqual(result["errors"], [])
        self.assertGreater(result["checks"], 1000)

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

    def test_service_worker_core_detected(self) -> None:
        sw = self.root / "sw.js"
        sw.write_text(
            sw.read_text(encoding="utf-8").replace('"play.html"', '"play.html", "art/nope.webp"'),
            encoding="utf-8",
        )
        result = self.run_check()
        messages = self.messages(result)
        self.assertIn("SW", self.codes(result))
        self.assertIn("art/nope.webp", messages)

    def test_payment_url_must_stay_empty(self) -> None:
        (self.root / "payment-config.js").write_text(
            'var PAYMENT_URL = "https://ko-fi.com/shop";\n', encoding="utf-8"
        )
        result = self.run_check()
        self.assertIn("PAYMENT", self.codes(result))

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

    def test_hero_phone_hook_wrap_detected(self) -> None:
        path = self.root / "index.html"
        path.write_text(
            path.read_text(encoding="utf-8").replace(
                "font-size: clamp(24px, 7vw, 38px);", "font-size: clamp(26px, 8.4vw, 38px);"
            ),
            encoding="utf-8",
        )
        result = self.run_check()
        messages = self.messages(result)
        self.assertIn("HERO-PHONE", self.codes(result))
        self.assertIn("360 px", messages)
        self.assertIn("390 px", messages)
        self.assertNotIn("640 px", messages)

    def test_hero_phone_chip_and_stack_rules_detected(self) -> None:
        path = self.root / "index.html"
        text = path.read_text(encoding="utf-8")
        text = text.replace("white-space: nowrap;", "")
        text = text.replace("min-width: 0;", "")
        path.write_text(text, encoding="utf-8")
        css = self.root / "site.css"
        css.write_text(
            css.read_text(encoding="utf-8").replace(".hero-actions .btn { width: 100%; }", ""),
            encoding="utf-8",
        )
        result = self.run_check()
        messages = self.messages(result)
        self.assertIn("HERO-PHONE", self.codes(result))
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

    def test_short_title_detected(self) -> None:
        index = self.root / "index.html"
        text = index.read_text(encoding="utf-8")
        old_title = "<title>Resonance test page: index.html title</title>"
        self.assertIn(old_title, text)
        text = text.replace(old_title, "<title>Short</title>")
        text = text.replace('content="Resonance test page: index.html title"', 'content="Short"')
        index.write_text(text, encoding="utf-8")
        result = self.run_check()
        messages = self.messages(result)
        self.assertIn("TITLE", self.codes(result))
        self.assertIn("title length", messages)

    def test_duplicate_title_detected(self) -> None:
        index_title = "Resonance test page: index.html title"
        learn = self.root / "learn.html"
        text = learn.read_text(encoding="utf-8")
        self.assertIn("Resonance test page: learn.html title", text)
        text = text.replace("Resonance test page: learn.html title", index_title)
        learn.write_text(text, encoding="utf-8")
        result = self.run_check()
        messages = self.messages(result)
        self.assertIn("TITLE", self.codes(result))
        self.assertIn("duplicate title", messages)

    def test_share_image_size_detected(self) -> None:
        (self.root / "resonance-bundle-crew-1200x630.jpg").write_bytes(jpeg_stub(600, 315))
        result = self.run_check()
        messages = self.messages(result)
        self.assertIn("SHARE", self.codes(result))
        self.assertIn("resonance-bundle-crew-1200x630.jpg", messages)
        self.assertIn("1200 x 630", messages)

    def test_share_image_wrong_page_detected(self) -> None:
        play = self.root / "play.html"
        text = play.read_text(encoding="utf-8")
        self.assertIn("resonance-demo-1200x630.jpg", text)
        play.write_text(text.replace("resonance-demo-1200x630.jpg", "resonance-og-1200x630.jpg"), encoding="utf-8")
        result = self.run_check()
        messages = self.messages(result)
        self.assertIn("SHARE", self.codes(result))
        self.assertIn("play.html: og:image should be", messages)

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

    def test_a11y_motion_switch_removed_detected(self) -> None:
        path = self.root / "index.html"
        text = path.read_text(encoding="utf-8")
        old = (
            '<button type="button" class="a11y-switch" id="motion-toggle" role="switch" '
            'aria-checked="false" data-a11y-switch="motion">Reduce motion</button>'
        )
        self.assertIn(old, text)
        path.write_text(text.replace(old, ""), encoding="utf-8")
        result = self.run_check()
        messages = self.messages(result)
        self.assertIn("A11Y", self.codes(result))
        self.assertIn("motion-toggle", messages)
        self.assertIn("Reduce motion", messages)

    def test_a11y_contrast_switch_role_detected(self) -> None:
        path = self.root / "play.html"
        text = path.read_text(encoding="utf-8")
        old = 'id="contrast-toggle" role="switch" aria-checked="false"'
        self.assertIn(old, text)
        path.write_text(text.replace(old, 'id="contrast-toggle" aria-checked="false"'), encoding="utf-8")
        result = self.run_check()
        messages = self.messages(result)
        self.assertIn("A11Y", self.codes(result))
        self.assertIn("contrast-toggle", messages)
        self.assertIn("High contrast", messages)

    def test_a11y_script_and_css_rules_detected(self) -> None:
        play = self.root / "play.html"
        text = play.read_text(encoding="utf-8")
        self.assertIn('<script src="a11y.js"></script>', text)
        play.write_text(text.replace('<script src="a11y.js"></script>', ""), encoding="utf-8")
        css = self.root / "site.css"
        css.write_text(
            css.read_text(encoding="utf-8").replace('html[data-contrast="high"] { --gold: #FFE066; --mint: #8CFFEA; }\n', ""),
            encoding="utf-8",
        )
        result = self.run_check()
        messages = self.messages(result)
        self.assertIn("A11Y", self.codes(result))
        self.assertIn("play.html: does not load a11y.js", messages)
        self.assertIn("site.css: missing html[data-contrast=\"high\"] CSS rules", messages)

    def test_a11y_storage_keys_detected(self) -> None:
        path = self.root / "a11y.js"
        text = path.read_text(encoding="utf-8")
        self.assertIn("resonance-reduce-motion", text)
        path.write_text(text.replace("resonance-reduce-motion", "motion"), encoding="utf-8")
        result = self.run_check()
        messages = self.messages(result)
        self.assertIn("A11Y", self.codes(result))
        self.assertIn("Reduce motion storage key", messages)

    def test_a11y_switch_touch_size_detected(self) -> None:
        css = self.root / "site.css"
        text = css.read_text(encoding="utf-8")
        self.assertIn(".a11y-switch { min-height: 44px; }", text)
        text = text.replace(".a11y-switch { min-height: 44px; }", ".a11y-switch { min-height: 30px; }")
        text = text.replace(".a11y-switches { gap: 8px; }", ".a11y-switches { gap: 2px; }")
        css.write_text(text, encoding="utf-8")
        result = self.run_check()
        messages = self.messages(result)
        self.assertIn("A11Y", self.codes(result))
        self.assertIn("at least 44px high", messages)
        self.assertIn("8px gap", messages)

    def test_a11y_service_worker_and_high_contrast_tokens_detected(self) -> None:
        sw = self.root / "sw.js"
        text = sw.read_text(encoding="utf-8")
        self.assertIn('"a11y.js"', text)
        sw.write_text(text.replace('"a11y.js", ', ""), encoding="utf-8")
        css = self.root / "site.css"
        text = css.read_text(encoding="utf-8")
        css.write_text(text.replace("--gold: #FFE066; --mint: #8CFFEA;", "--gold: #EEE; --mint: #EEE;"), encoding="utf-8")
        result = self.run_check()
        messages = self.messages(result)
        self.assertIn("A11Y", self.codes(result))
        self.assertIn("sw.js CORE list must include a11y.js", messages)
        self.assertIn("amber token must stay #FFE066", messages)
        self.assertIn("mint token must stay #8CFFEA", messages)


    def test_daily_seed_shared_and_bounded(self) -> None:
        out = self.run_daily_js("""
          const seeded = [];
          for (let d = 1; d <= 31; d++) {
            const m = daily.missionForDate("2026-12-" + String(d).padStart(2, "0"));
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
            evalCrewPass: daily.evaluateMission(daily.missionForDate("2026-12-22"), { win: true, family: "crew", finalAttune: "signal", harmony: 70 }),
            evalCrewFail: daily.evaluateMission(daily.missionForDate("2026-12-22"), { win: true, family: "architect", finalAttune: "signal", harmony: 70 }),
            evalHarmonyPass: daily.evaluateMission(daily.missionForDate("2026-12-23"), { win: true, family: "crew", finalAttune: "harmony", harmony: 70 }),
            evalHarmonyFail: daily.evaluateMission(daily.missionForDate("2026-12-23"), { win: true, family: "crew", finalAttune: "signal", harmony: 70 }),
            evalLowHarmony: daily.evaluateMission(daily.missionForDate("2026-12-22"), { win: true, family: "crew", finalAttune: "signal", harmony: 69 }),
            evalPaidMission: daily.evaluateMission({ id: "deepsky-watch", starter: true, family: "crew", finalAttune: null, title: "Deep Sky", task: "x" }, { win: true, family: "crew", finalAttune: "signal", harmony: 70 }),
            freeCards: daily.FREE_DEMO_CARD_CODES.length,
            paidCardInGuard: daily.FREE_DEMO_CARD_CODES.some(c => /^D[0-9]/.test(c))
          }));
        """)
        self.assertEqual(out["known"], ["signal-finish", "architect-watch", "crew-watch", "harmony-finish"])
        self.assertEqual(out["seedKnown"], 1176776296)
        self.assertTrue(out["seedRepeat"])
        self.assertTrue(out["seedDiffers"])
        self.assertTrue(out["repeatSame"])
        self.assertEqual(out["allowed"], ["crew-watch", "architect-watch", "signal-finish", "harmony-finish"])
        self.assertTrue(out["allAllowed"])
        self.assertTrue(out["coversAll"])
        self.assertEqual(out["invalid"], [None, None, None, None, None])
        self.assertIsNone(out["guardInjected"])
        self.assertIsNone(out["guardUnknown"])
        self.assertEqual(out["paidFlags"], [True, True, True, True, True])
        self.assertTrue(out["frozen"])
        self.assertTrue(out["pushFailed"])
        self.assertEqual(out["countAfterPush"], 4)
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

    def test_daily_yesterday_with_no_saved_state(self) -> None:
        out = self.run_daily_js("""
          let saved = {};
          const mem = {
            getItem(k) { return Object.prototype.hasOwnProperty.call(saved, k) ? saved[k] : null; },
            setItem(k, v) { saved[k] = String(v); }
          };
          const yesterday = daily.dateKeyFromDate(new Date(2026, 11, 21, 23, 59, 50));
          const mission = daily.missionForDate(yesterday);
          const before = daily.readStreak(mem);
          const after = daily.writeStreak(mem, daily.recordPlay(before, yesterday));
          console.log(JSON.stringify({
            yesterday: yesterday,
            mission: mission && mission.id,
            before: before,
            beforeText: daily.streakText(before, yesterday),
            after: after,
            stored: saved[daily.STREAK_KEY],
            countdown: daily.countdownText(new Date(2026, 11, 21, 23, 59, 50)),
            todayDisplay: daily.displayStreak(after, "2026-12-22")
          }));
        """)
        self.assertEqual(out["yesterday"], "2026-12-21")
        self.assertEqual(out["mission"], "architect-watch")
        self.assertEqual(out["before"], {"lastPlayed": None, "current": 0, "best": 0})
        self.assertEqual(out["beforeText"], "Days played in a row: 0 · Best streak: 0 days")
        self.assertEqual(out["after"], {"lastPlayed": "2026-12-21", "current": 1, "best": 1})
        self.assertEqual(json.loads(out["stored"]), out["after"])
        self.assertEqual(out["countdown"], "Next daily mission in 00:00:10")
        self.assertEqual(out["todayDisplay"], {"lastPlayed": "2026-12-21", "current": 1, "best": 1})

    def test_daily_markup_script_and_share_detected(self) -> None:
        play = self.root / "play.html"
        text = play.read_text(encoding="utf-8")
        self.assertIn('<script src="daily.js"></script>', text)
        text = text.replace('<script src="daily.js"></script>', "")
        text = text.replace('<time id="daily-date"', '<time')
        text = text.replace('<p class="daily-result" id="res-daily"></p>', "")
        text = text.replace("state.win.missionPassed", "state.win.score")
        play.write_text(text, encoding="utf-8")
        sw = self.root / "sw.js"
        sw.write_text(sw.read_text(encoding="utf-8").replace('"daily.js", ', ""), encoding="utf-8")
        result = self.run_check()
        messages = self.messages(result)
        self.assertIn("DAILY", self.codes(result))
        self.assertIn("play.html: does not load daily.js", messages)
        self.assertIn("missing daily date", messages)
        self.assertIn("missing result daily mission line", messages)
        self.assertIn("renderShareImage must include the daily mission result", messages)
        self.assertIn("sw.js CORE list must include daily.js", messages)

    def test_daily_seed_and_paid_guard_detected(self) -> None:
        path = self.root / "daily.js"
        text = path.read_text(encoding="utf-8")
        self.assertIn("Math.imul", text)
        self.assertIn("STARTER_MISSION_IDS.indexOf(candidate) === -1", text)
        text = text.replace("Math.imul", "Math.floor")
        text = text.replace('var FREE_DEMO_CARD_CODES = ["H1", "B01"];', 'var FREE_DEMO_CARD_CODES = ["H1", "B01", "D01"];')
        text = text.replace("STARTER_MISSION_IDS.indexOf(candidate) === -1", "false")
        path.write_text(text, encoding="utf-8")
        result = self.run_check()
        messages = self.messages(result)
        self.assertIn("DAILY", self.codes(result))
        self.assertIn("missing the date seed hash", messages)
        self.assertIn("FREE_DEMO_CARD_CODES must match the free demo cards exactly", messages)
        self.assertIn("guardStarterMission must enforce both", messages)

    def test_daily_streak_and_countdown_checks_detected(self) -> None:
        path = self.root / "daily.js"
        text = path.read_text(encoding="utf-8")
        self.assertIn('STREAK_KEY = "resonance-streak"', text)
        text = text.replace('var STREAK_KEY = "resonance-streak";', 'var STREAK_KEY = "streak";')
        text = text.replace("countdownText", "clockText")
        path.write_text(text, encoding="utf-8")
        play = self.root / "play.html"
        text = play.read_text(encoding="utf-8")
        text = text.replace("daily.countdownText", "clockText").replace("daily.recordPlay", "savePlay")
        text = text.replace('<span id="daily-countdown"></span>', '<span id="countdown"></span>')
        play.write_text(text, encoding="utf-8")
        result = self.run_check()
        messages = self.messages(result)
        self.assertIn("DAILY", self.codes(result))
        self.assertIn("missing the streak storage key", messages)
        self.assertIn("missing the daily countdown function", messages)
        self.assertIn("missing daily countdown", messages)
        self.assertIn("missing streak saving (daily.recordPlay)", messages)

if __name__ == "__main__":
    unittest.main(verbosity=2)
