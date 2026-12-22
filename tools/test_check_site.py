#!/usr/bin/env python3
"""Tests for tools/check_site.py.

Run:  python3 tools/test_check_site.py
"""

from __future__ import annotations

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


def make_zip(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(path, "w") as archive:
        for name in ZIP_FILES:
            archive.writestr(name, b"x")


def page(prefix: str, extra: str = "") -> str:
    return (
        '<!doctype html><html><head><title>Resonance</title>'
        '<meta name="description" content="Resonance test page">'
        '<link rel="stylesheet" href="' + prefix + 'site.css"></head>'
        '<body><main id="main"><a href="#main">Top</a>'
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
        if rel == "order.html":
            extra += "CREW $9 ARCHITECT $15 BROADCAST $25 " + C.EMAIL
            extra += " Resonance_CREW_v1.0.zip Resonance_ARCHITECT_v1.0.zip Resonance_BROADCAST_v1.0.zip "
            extra += ' id="order-form" id="after-payment" '
        if rel in ("index.html", "order.html"):
            extra += '<script src="%spayment-config.js"></script>' % depth
        (root / rel).write_text(page(depth, extra), encoding="utf-8")
    (root / "site.css").write_text(
        '@font-face { src: url("fonts/unbounded-latin.woff2") format("woff2"); }\nbody { color: #000; }\n'
        '@media (max-width: 640px) { .hero-actions .btn { width: 100%; } }\n',
        encoding="utf-8",
    )
    (root / "sw.js").write_text(
        'var CACHE = "resonance-offline-v1";\n'
        'var CORE = ["./", "index.html", "site.css", "order.html", "play.html"];\n',
        encoding="utf-8",
    )
    (root / "sitemap.xml").write_text(
        '<?xml version="1.0"?><urlset>'
        + "".join(
            "<url><loc>%s%s</loc></url>" % (C.SITE, p)
            for p in ("", "play.html", "order.html", "shops.html", "learn.html", "preview.html", "review.html")
        )
        + "</urlset>",
        encoding="utf-8",
    )
    (root / "payment-config.js").write_text('var PAYMENT_URL = "";\n', encoding="utf-8")
    (root / "robots.txt").write_text("User-agent: *\n", encoding="utf-8")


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

    def test_synthetic_site_passes(self) -> None:
        result = self.run_check()
        self.assertEqual(result["errors"], [])
        self.assertGreater(result["checks"], 100)

    def test_real_site_passes(self) -> None:
        result = C.run_checks(C.ROOT)
        self.assertEqual(result["errors"], [])
        self.assertGreater(result["checks"], 500)

    def test_broken_link_and_anchor_detected(self) -> None:
        path = self.root / "index.html"
        path.write_text(
            path.read_text(encoding="utf-8").replace(
                "</main>", '<a href="missing.pdf">x</a><a href="#nope">y</a></main>'
            ),
            encoding="utf-8",
        )
        result = self.run_check()
        messages = " ".join(error["message"] for error in result["errors"])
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
        messages = " ".join(error["message"] for error in result["errors"])
        self.assertIn("EXTERNAL", self.codes(result))
        self.assertIn("cdn.example.com", messages)
        self.assertIn("@import", messages)

    def test_missing_page_and_sitemap_detected(self) -> None:
        (self.root / "play.html").unlink()
        result = self.run_check()
        messages = " ".join(error["message"] for error in result["errors"])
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
        messages = " ".join(error["message"] for error in result["errors"])
        self.assertIn("SW", self.codes(result))
        self.assertIn("art/nope.webp", messages)

    def test_payment_url_must_stay_empty(self) -> None:
        (self.root / "payment-config.js").write_text(
            'var PAYMENT_URL = "https://ko-fi.com/shop";\n', encoding="utf-8"
        )
        result = self.run_check()
        self.assertIn("PAYMENT", self.codes(result))

    def test_order_tiers_detected(self) -> None:
        path = self.root / "order.html"
        path.write_text(path.read_text(encoding="utf-8").replace("ARCHITECT $15", "ARCHITECT"), encoding="utf-8")
        result = self.run_check()
        messages = " ".join(error["message"] for error in result["errors"])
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
        messages = " ".join(error["message"] for error in result["errors"])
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
        messages = " ".join(error["message"] for error in result["errors"])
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
        messages = " ".join(error["message"] for error in result["errors"])
        self.assertIn("HERO-PHONE", self.codes(result))
        self.assertIn("nowrap", messages)
        self.assertIn("shrinkable columns", messages)
        self.assertIn("stacked full width", messages)

    def test_unused_asset_detected(self) -> None:
        (self.root / "art").mkdir(exist_ok=True)
        (self.root / "art" / "unused.webp").write_bytes(b"x")
        result = self.run_check()
        messages = " ".join(error["message"] for error in result["errors"])
        self.assertIn("UNUSED", self.codes(result))
        self.assertIn("art/unused.webp", messages)


if __name__ == "__main__":
    unittest.main(verbosity=2)
