#!/usr/bin/env python3
"""Resonance public site checker.

Checks the files GitHub Pages serves from this repository root.
Stdlib only. No network calls and no writes.

Run: python3 tools/check_site.py
"""
from __future__ import annotations

import html as html_lib
import json
import re
import sys
import zipfile
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://beli7393.github.io/resonance-play/"
EMAIL = "mizeandmagic@outlook.com"
MAX_ZIP_BYTES = 25_000_000

REQUIRED = (
    "index.html",
    "learn.html",
    "order.html",
    "play.html",
    "preview.html",
    "review.html",
    "shops.html",
    "terms.html",
    "thank-you.html",
    "a11y.js",
    "daily.js",
    "analytics.js",
    "play-order.js",
    "site.css",
    "sw.js",
    "manifest.webmanifest",
    "icon-180.png",
    "icon-192.png",
    "icon-512.png",
    "resonance-itch-cover-630x500.jpg",
    "sitemap.xml",
    "payment-config.js",
    "robots.txt",
    "press/launch-kit.html",
    "press/launch-pack.html",
    "press/launch-pack-qr.svg",
    "press/resonance-launch-kit.zip",
    "press/resonance-press-release.pdf",
    "press/resonance-press-release.txt",
    "press/resonance-sell-sheet.pdf",
    "press/share-bluesky.jpg",
    "press/share-bluesky.txt",
    "press/share-discord.jpg",
    "press/share-discord.txt",
    "press/share-reddit.jpg",
    "press/share-reddit.txt",
    "fonts/unbounded-latin.woff2",
    "fonts/instrument-sans-latin.woff2",
    "fonts/OFL-Unbounded.txt",
    "fonts/OFL-InstrumentSans.txt",
    "quick-start.pdf",
    "first-10-minutes.pdf",
    "first-10-minutes-letter.pdf",
    "print-settings-card.pdf",
    "print-settings-card-letter.pdf",
    "teach-sheet.pdf",
    "teach-sheet-letter.pdf",
    "resonance-game-night-kit.pdf",
    "resonance-game-night-kit-letter.pdf",
    "resonance-free-sampler.pdf",
    "resonance-starter-pack.pdf",
    "resonance-starter-pack-letter.pdf",
    "resonance-starter-rules-summary.pdf",
    "resonance-starter-rules-summary-letter.pdf",
    "resonance-campaign-book-two-preview.pdf",
    "resonance-campaign-book-two-preview-letter.pdf",
    "resonance-free-starter-pack.zip",
    "resonance-how-to-play.pdf",
    "resonance-how-to-play-letter.pdf",
    "resonance-how-to-play-poster.jpg",
    "resonance-how-to-play-30s-1080p.mp4",
    "resonance-og-1200x630.jpg",
    "resonance-demo-1200x630.jpg",
    "resonance-bundle-crew-1200x630.jpg",
    "resonance-bundle-architect-1200x630.jpg",
    "resonance-bundle-broadcast-1200x630.jpg",
    "preview-cover.jpg",
    "resonance-share-1200x630.jpg",
    "resonance-share-home-1200x630.jpg",
    "resonance-share-demo-1200x630.jpg",
    "resonance-share-packs-1200x630.jpg",
    "resonance-shelf-talker-a5.pdf",
    "resonance-shelf-talker-a6.pdf",
    "resonance-shop-flyer.pdf",
    "resonance-shop-flyer-letter.pdf",
    "resonance-shop-taster.pdf",
    "resonance-shop-taster-letter.pdf",
    "resonance-wholesale-order-form.pdf",
    "resonance-wholesale-order-form-letter.pdf",
    "Resonance_First_Signal_Starter_Pack.pdf",
    "Resonance_First_Signal_Starter_Pack_Letter.pdf",
    "Resonance_DeepSky_Starter_Pack.pdf",
)

ASSET_SUFFIXES = (".pdf", ".jpg", ".jpeg", ".png", ".webp", ".svg", ".mp4", ".zip", ".woff2")
ZIP_MEMBERS = (
    "resonance-launch-kit/README.txt",
    "resonance-launch-kit/press-release.pdf",
    "resonance-launch-kit/press-release.txt",
    "resonance-launch-kit/description.txt",
)
ZIP_PREFIXES = (
    "resonance-launch-kit/images/",
    "resonance-launch-kit/screenshots/",
    "resonance-launch-kit/video/",
    "resonance-launch-kit/promo/",
)
ORDER_PAGES = ("index.html", "learn.html", "preview.html", "play.html", "review.html", "shops.html", "thank-you.html")
SHARE_IMAGES = (
    "resonance-og-1200x630.jpg",
    "resonance-demo-1200x630.jpg",
    "resonance-bundle-crew-1200x630.jpg",
    "resonance-bundle-architect-1200x630.jpg",
    "resonance-bundle-broadcast-1200x630.jpg",
)
SHARE_SIZE = (1200, 630)
PAGE_SHARE_IMAGE = "resonance-share-1200x630.jpg"
PAGE_SHARE_BY_PAGE = {
    "index.html": "resonance-share-home-1200x630.jpg",
    "play.html": "resonance-share-demo-1200x630.jpg",
    "order.html": "resonance-share-packs-1200x630.jpg",
}
PAGE_SHARE_IMAGES = (PAGE_SHARE_IMAGE,) + tuple(PAGE_SHARE_BY_PAGE.values())
SHARE_MAX_BYTES = 200000
PRINT_GUIDE_PAGES = ("index.html", "learn.html", "preview.html", "play.html", "review.html", "shops.html", "order.html")
# Required by the site/README but deliberately kept as legacy downloads.
KEPT_ASSETS = (
    "preview-cover.jpg",
    "resonance-how-to-play-30s-1080p.mp4",
    "resonance-how-to-play-poster.jpg",
)
TERMS_PAGE = "terms.html"
TERMS_PHRASES = (
    "download link by email",
    "print-and-play PDF files",
    "print them at home",
    "mizeandmagic@outlook.com",
    "refund",
    "new file or a fixed download link",
    "CREW, $9",
    "28 PDFs",
    "ARCHITECT, $15",
    "51 files",
    "44 PDFs",
    "BROADCAST, $25",
    "79 files",
    "72 PDFs",
)
MANIFEST_FILE = "manifest.webmanifest"
MANIFEST_ICONS = {
    "resonance-share-1200x630.jpg": (1200, 630, "image/jpeg"),
    "resonance-itch-cover-630x500.jpg": (630, 500, "image/jpeg"),
    "icon-180.png": (180, 180, "image/png"),
    "icon-192.png": (192, 192, "image/png"),
    "icon-512.png": (512, 512, "image/png"),
}
DEMO_CORE_ALLOWED = (
    "play.html",
    "site.css",
    "daily.js",
    "a11y.js",
    "analytics.js",
    "play-order.js",
    "payment-config.js",
    "manifest.webmanifest",
    "fonts/unbounded-latin.woff2",
    "fonts/instrument-sans-latin.woff2",
    "icon-180.png",
    "icon-192.png",
    "icon-512.png",
    "audio/station-loop.ogg",
    "audio/station-loop.mp3",
    "audio/card-click.ogg",
    "audio/card-click.mp3",
    "audio/dissonance-rise.ogg",
    "audio/dissonance-rise.mp3",
    "art/card-crew-240.webp",
    "art/card-signal-drum-240.webp",
    "art/card-echo-chamber-240.webp",
    "art/card-phase-tuner-240.webp",
    "art/web-01-first-signal-card.webp",
    "art/web-02-deep-sky-960.webp",
    "art/web-03-crew-deck-960.webp",
    "art/web-04-ring-damage-960.webp",
    "art/panel-vesper-station.svg",
    "art/panel-first-signal.svg",
    "art/panel-dissonance-wave.svg",
    "art/panel-station-table.svg",
    "art/panel-crew-listening.svg",
    "art/panel-wave-hull.svg",
    "art/panel-card-harmony.svg",
    "art/panel-vesper-exterior.svg",
    "art/panel-listening-array.svg",
    "art/panel-crew-silhouette.svg",
    "art/panel-wave-approach.svg",
    "art/panel-harmony-moment.svg",
    "art/panel-empty-sky.svg",
)
SW_CORE_REQUIRED = (
    "play.html",
    "site.css",
    "daily.js",
    "a11y.js",
    "analytics.js",
    "payment-config.js",
    "fonts/unbounded-latin.woff2",
    "fonts/instrument-sans-latin.woff2",
    "icon-180.png",
)
SW_PAID_PATH_HINTS = (
    "downloads/", "base_game/", "expansion/", "templates/", "campaign_book/",
    "print_guide/", "pack/", "resonance_crew", "resonance_architect",
    "resonance_broadcast", "resonance_base_", "resonance_deepsky_",
    "resonance_templates_", "resonance_campaign_book", "resonance_aurora_",
    "resonance_designer_notes", "resonance_printing_guide", ".pdf", ".zip",
    "order.html", "shops.html", "thank-you.html", "terms.html",
    "index.html", "learn.html", "preview.html", "review.html",
)
TITLE_LEN = (20, 75)
DESC_LEN = (50, 320)
LAUNCH_DOCS = ("docs/launch/press-kit.md", "docs/launch/free-listings.md", "docs/launch/payment-options.md", "docs/launch/measure.md")


def jpeg_size(path: Path) -> tuple[int, int] | None:
    """Return (width, height) from a JPEG SOF marker, or None. Stdlib only."""
    try:
        data = path.read_bytes()
    except OSError:
        return None
    if len(data) < 4 or data[:2] != b"\xff\xd8":
        return None
    i = 2
    n = len(data)
    while i + 4 <= n:
        if data[i] != 0xFF:
            i += 1
            continue
        while i < n and data[i] == 0xFF:
            i += 1
        if i >= n:
            break
        marker = data[i]
        i += 1
        if marker in (0xD8, 0xD9, 0x01) or 0xD0 <= marker <= 0xD7:
            continue
        if marker == 0xDA or i + 2 > n:
            break
        seglen = int.from_bytes(data[i:i + 2], "big")
        if seglen < 2:
            break
        if marker in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
            if i + 7 > n:
                break
            height = int.from_bytes(data[i + 3:i + 5], "big")
            width = int.from_bytes(data[i + 5:i + 7], "big")
            return (width, height)
        i += seglen
    return None


def png_size(path: Path) -> tuple[int, int] | None:
    """Return (width, height) from a PNG IHDR chunk, or None. Stdlib only."""
    try:
        data = path.read_bytes()
    except OSError:
        return None
    if len(data) < 24 or data[:8] != b"\x89PNG\r\n\x1a\n" or data[12:16] != b"IHDR":
        return None
    width = int.from_bytes(data[16:20], "big")
    height = int.from_bytes(data[20:24], "big")
    return (width, height)


class PageParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.refs: list[tuple[str, str, str]] = []
        self.ids: set[str] = set()
        self.has_title = False
        self.has_description = False
        self.has_site_css = False
        self.title_parts: list[str] = []
        self.in_title = False
        self.description = ""
        self.canonical = ""
        self.robots = ""
        self.meta: dict[str, str] = {}
        self.meta_dupes: list[str] = []

    def handle_data(self, data: str) -> None:
        if self.in_title:
            self.title_parts.append(data)

    def handle_endtag(self, tag: str) -> None:
        if tag == "title":
            self.in_title = False

    def handle_starttag(self, tag: str, attrs) -> None:
        d = {k: (v or "") for k, v in attrs}
        if d.get("id"):
            self.ids.add(d["id"])
        if tag == "a" and d.get("name"):
            self.ids.add(d["name"])
        if tag == "title":
            self.has_title = True
            self.in_title = True
        if tag == "meta":
            key = (d.get("property") or d.get("name") or "").strip().lower()
            content = (d.get("content") or "").strip()
            if key:
                if key in self.meta and self.meta[key] != content:
                    self.meta_dupes.append(key)
                self.meta[key] = content
            if key == "description" and content:
                self.has_description = True
                self.description = content
            if key == "robots":
                self.robots = content
        if tag == "link" and "canonical" in d.get("rel", "").split():
            self.canonical = (d.get("href") or "").strip()
        if tag == "link" and "stylesheet" in d.get("rel", "").split():
            href = d.get("href", "")
            self.refs.append((tag, "href", href))
            name = href.split("?")[0].split("#")[0]
            if name == "site.css" or name.endswith("/site.css"):
                self.has_site_css = True
        for key in ("href", "src", "poster", "data-src"):
            value = d.get(key)
            if not value:
                continue
            if tag == "link" and key == "href" and "stylesheet" in d.get("rel", "").split():
                continue
            self.refs.append((tag, key, value))
        for part in d.get("srcset", "").split(","):
            url = part.strip().split(" ")[0]
            if url:
                self.refs.append((tag, "srcset", url))


def normalise(base: str, ref: str) -> str:
    joined = (base + "/" + ref) if base else ref
    parts: list[str] = []
    for part in joined.split("/"):
        if part in ("", "."):
            continue
        if part == "..":
            if parts:
                parts.pop()
            continue
        parts.append(part)
    return "/".join(parts)


def site_target(url: str) -> str | None:
    if not url.startswith(SITE):
        return None
    rest = url[len(SITE):].split("#")[0].split("?")[0]
    if "%" in rest or "{" in rest or "$" in rest or "<" in rest:
        return None
    rest = unquote(rest)
    if rest.endswith("/"):
        rest += "index.html"
    return rest or "index.html"


def run_checks(root: Path | str = ROOT) -> dict:
    root = Path(root)
    checks = 0
    errors: list[dict[str, str]] = []

    def check(ok: bool, code: str, message: str) -> bool:
        nonlocal checks
        checks += 1
        if not ok:
            errors.append({"code": code, "message": message})
        return ok

    def read(rel: str) -> str:
        return (root / rel).read_text(encoding="utf-8", errors="replace")

    # 1. Required files.
    for rel in REQUIRED:
        check((root / rel).is_file(), "MISSING", "missing required file: " + rel)

    # 2. Parse every page.
    html_files = sorted(
        p.relative_to(root).as_posix()
        for p in list(root.glob("*.html")) + list(root.glob("press/*.html"))
        if p.is_file()
    )
    check(len(html_files) >= 11, "PAGES", "expected 11 HTML pages, found %d" % len(html_files))
    texts: dict[str, str] = {}
    parsed: dict[str, PageParser] = {}
    for rel in html_files:
        html = read(rel)
        texts[rel] = html
        parser = PageParser()
        parser.feed(html)
        parsed[rel] = parser
        check(parser.has_title, "PAGE", rel + ": missing <title>")
        check(parser.has_description, "PAGE", rel + ": missing meta description")
        check(parser.has_site_css, "PAGE", rel + ": does not load site.css")
    for name in ("site.css", "sw.js", "manifest.webmanifest", "sitemap.xml", "payment-config.js"):
        if (root / name).is_file():
            texts[name] = read(name)

    # 3. Local links, anchors and embedded assets on every page.
    for rel in html_files:
        html = texts[rel]
        parser = parsed[rel]
        base = str(Path(rel).parent).replace("\\", "/")
        if base == ".":
            base = ""
        for tag, key, url in parser.refs:
            if not url or url.startswith(("#", "mailto:", "tel:", "data:", "javascript:")):
                continue
            if url.startswith(("http://", "https://", "//")):
                target = site_target(url)
                if target is not None:
                    check((root / target).is_file(), "LINK", "%s: site URL points to a missing file: %s" % (rel, url))
                elif tag in ("script", "img", "iframe", "link", "source", "video", "audio"):
                    check(False, "EXTERNAL", "%s: external %s %s: %s" % (rel, tag, key, url))
                continue
            path = unquote(url.split("#")[0].split("?")[0])
            if not path:
                continue
            target = normalise(base, path)
            check((root / target).is_file(), "LINK", "%s: broken %s: %s" % (rel, key, url))
        for match in re.finditer(re.escape(SITE) + r"[A-Za-z0-9_./%#?=&+\-]*", html):
            url = match.group(0).rstrip(".,;)")
            target = site_target(url)
            if target is not None:
                check((root / target).is_file(), "LINK", "%s: site URL points to a missing file: %s" % (rel, url))
        for match in re.finditer(r'href="([^"#]*)#([^"]+)"', html):
            raw, anchor = match.group(1), unquote(match.group(2))
            if raw.startswith(("http://", "https://", "mailto:", "tel:")):
                target = site_target(raw)
                if target is None:
                    continue
            elif raw:
                target = normalise(base, unquote(raw.split("?")[0]))
            else:
                target = rel
            if target in parsed:
                check(anchor in parsed[target].ids, "ANCHOR", "%s: missing anchor #%s in %s" % (rel, anchor, target))

    # 4. Stylesheet urls and imports.
    css = texts.get("site.css", "")
    for match in re.finditer(r"""url\(\s*(?:"([^"]*)"|'([^']*)'|([^)\s]+))""", css):
        url = (match.group(1) or match.group(2) or match.group(3) or "").strip()
        if url.startswith("data:") or url.startswith("#"):
            continue
        if url.startswith(("http://", "https://", "//")):
            check(False, "EXTERNAL", "site.css: external url(): " + url)
            continue
        check((root / unquote(url)).is_file(), "LINK", "site.css: missing url(): " + url)
    check("@import" not in css, "EXTERNAL", "site.css: @import is not allowed")

    # 5. Sitemap and robots.txt.
    sitemap_xml = texts.get("sitemap.xml", "")
    locs = re.findall(r"<loc>\s*([^<]+?)\s*</loc>", sitemap_xml)
    check(len(locs) >= 10, "SITEMAP", "sitemap.xml has fewer than 10 entries")
    check(len(locs) == len(set(locs)), "SITEMAP", "sitemap.xml has duplicate URLs")
    lastmods = re.findall(r"<lastmod>\s*([^<]+?)\s*</lastmod>", sitemap_xml)
    check(len(lastmods) == len(locs), "SITEMAP", "every sitemap URL needs one lastmod date")
    for date in lastmods:
        check(re.fullmatch(r"\d{4}-\d{2}-\d{2}", date) is not None, "SITEMAP", "bad sitemap lastmod date: " + date)
    seen: set[str] = set()
    for loc in locs:
        target = site_target(loc)
        if target is None:
            check(False, "SITEMAP", "sitemap URL is outside the live site: " + loc)
            continue
        if target in seen:
            check(False, "SITEMAP", "sitemap lists the same file twice: " + loc)
        seen.add(target)
        check((root / target).is_file(), "SITEMAP", "sitemap URL points to a missing file: " + loc)
    for page in (
        "index.html",
        "play.html",
        "order.html",
        "shops.html",
        "learn.html",
        "preview.html",
        "review.html",
        "press/launch-kit.html",
        "press/launch-pack.html",
        "terms.html",
    ):
        check(page in seen, "SITEMAP", "sitemap.xml is missing " + page)
    robots = read("robots.txt") if (root / "robots.txt").is_file() else ""
    check(re.search(r"(?mi)^User-agent:\s*\*\s*$", robots) is not None, "ROBOTS", "robots.txt has no User-agent: *")
    check(re.search(r"(?mi)^Allow:\s*/\s*$", robots) is not None, "ROBOTS", "robots.txt does not have Allow: /")
    check(
        re.search(r"(?mi)^Sitemap:\s*" + re.escape(SITE + "sitemap.xml") + r"\s*$", robots) is not None,
        "ROBOTS",
        "robots.txt has no Sitemap line for the live sitemap",
    )
    check(
        re.search(r"(?mi)^Disallow:\s*/thank-you\.html\s*$", robots) is not None,
        "ROBOTS",
        "robots.txt should disallow /thank-you.html",
    )

    # 6. Service worker cache list.
    sw = texts.get("sw.js", "")
    check(re.search(r'var CACHE = "resonance-offline-v\d+";', sw) is not None, "SW", "sw.js cache name is missing or malformed")
    core_match = re.search(r"var CORE = \[(.*?)\];", sw, re.S)
    if check(core_match is not None, "SW", "sw.js CORE list is missing"):
        core = re.findall(r'"([^"]*)"', core_match.group(1))
        check(len(core) >= 5, "SW", "sw.js CORE list is too short")
        for item in core:
            if item in ("", "./", "/"):
                continue
            check((root / item.lstrip("./")).is_file(), "SW", "sw.js CORE file is missing: " + item)
        paid_core = [item for item in core if any(h.lower() in item.lower() for h in SW_PAID_PATH_HINTS)]
        check(not paid_core, "SW", "sw.js CORE list must not hold a paid path or download page: " + ", ".join(paid_core))
        extra_core = [item for item in core if item not in DEMO_CORE_ALLOWED]
        check(not extra_core, "SW", "sw.js CORE list must hold only demo files: " + ", ".join(extra_core))
        for item in SW_CORE_REQUIRED:
            check(item in core, "SW", "sw.js CORE list must include " + item)
    check(sw.strip() != "", "SW", "sw.js is empty (HTTP 200 would have no script)")
    check((root / "sw.js").suffix == ".js", "SW", "sw.js must keep the .js suffix so it returns HTTP 200 with a JavaScript content type")
    check('self.addEventListener("install"' in sw and 'self.addEventListener("fetch"' in sw, "SW", "sw.js must handle install and fetch")
    check("cache.addAll(CORE)" in sw, "SW", "sw.js must cache only the CORE demo list")
    check("cache.put(" in sw and "cache.put(rel," in sw and sw.count("cache.put(") == 1, "SW", "sw.js must only cache demo paths")
    check("if (!isDemoPath(rel)) return;" in sw, "SW", "sw.js fetch handler must return early for files outside the demo list")
    play_html = texts.get("play.html", "")
    check(
        'if (!("serviceWorker" in navigator)) return;' in play_html
        and 'navigator.serviceWorker.register("sw.js").catch(function () {});' in play_html,
        "SW",
        "play.html must register sw.js only behind a serviceWorker guard and catch errors",
    )
    check("serviceWorker.register" not in texts.get("index.html", ""), "SW", "index.html must not register the demo-only service worker")

    # 6b. Web app manifest for the free demo, linked from every page, with real icon files.
    raw_manifest = texts.get("manifest.webmanifest", "")
    manifest = None
    try:
        manifest = json.loads(raw_manifest)
    except (ValueError, TypeError) as exc:
        check(False, "PWA", "manifest.webmanifest is not valid JSON: " + str(exc))
    if check(isinstance(manifest, dict), "PWA", "manifest.webmanifest must be a JSON object"):
        for key in ("name", "short_name", "start_url", "scope", "display"):
            check(bool(str(manifest.get(key, "")).strip()), "PWA", "manifest.webmanifest is missing " + key)
        check(manifest.get("start_url") == "play.html", "PWA", "manifest.webmanifest start_url must be play.html")
        check(manifest.get("scope") == "./", "PWA", "manifest.webmanifest scope must be ./")
        check(manifest.get("display") == "standalone", "PWA", "manifest.webmanifest display must be standalone")
        check(manifest.get("theme_color") == "#070D1D", "PWA", "manifest.webmanifest theme_color must be #070D1D")
        icons = manifest.get("icons")
        if check(isinstance(icons, list), "PWA", "manifest.webmanifest icons must be a list"):
            by_src = {}
            for icon in icons:
                if isinstance(icon, dict):
                    by_src[str(icon.get("src", ""))] = icon
            for src, (w, h, mime) in MANIFEST_ICONS.items():
                icon = by_src.get(src)
                label = "%s (%dx%d)" % (src, w, h)
                if not check(icon is not None, "PWA", "manifest.webmanifest is missing icon " + label):
                    continue
                check(icon.get("sizes") == "%dx%d" % (w, h), "PWA", "manifest icon %s has wrong sizes: %s" % (src, icon.get("sizes")))
                check(icon.get("type") == mime, "PWA", "manifest icon %s has wrong type: %s" % (src, icon.get("type")))
                path = root / src
                if not check(path.is_file(), "PWA", "manifest icon is missing (HTTP 404): " + src):
                    continue
                size = png_size(path) if path.suffix.lower() == ".png" else jpeg_size(path)
                check(size == (w, h), "PWA", "manifest icon %s must be a real %dx%d image, got %s" % (src, w, h, size))
    for rel in html_files:
        prefix = "../" if rel.startswith("press/") else ""
        check(
            '<link rel="manifest" href="' + prefix + 'manifest.webmanifest">' in texts.get(rel, ""),
            "PWA",
            rel + ": missing manifest link",
        )

    # 6c. iPhone and Safari: home-screen tags, 180 icon, safe-area insets and touch rules.
    ios_head = texts.get("play.html", "")
    check(
        '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">' in ios_head,
        "IOS",
        "play.html viewport must include viewport-fit=cover for the safe-area insets",
    )
    for name, content in (
        ("apple-mobile-web-app-capable", "yes"),
        ("mobile-web-app-capable", "yes"),
        ("apple-mobile-web-app-status-bar-style", "black-translucent"),
        ("apple-mobile-web-app-title", "Resonance"),
    ):
        check(
            '<meta name="' + name + '" content="' + content + '">' in ios_head,
            "IOS",
            "play.html is missing its iPhone home-screen tag: " + name + "=" + content,
        )
    check(
        '<link rel="apple-touch-icon" sizes="180x180" href="icon-180.png">' in ios_head,
        "IOS",
        "play.html must link the 180x180 home-screen icon icon-180.png",
    )
    check(
        '<meta name="theme-color" content="#070D1D">' in ios_head,
        "IOS",
        "play.html is missing its theme-color #070D1D",
    )
    play_css = "\n".join(re.findall(r"<style[^>]*>(.*?)</style>", ios_head, re.S | re.I))
    for side in ("top", "bottom", "left", "right"):
        check(
            "env(safe-area-inset-" + side in play_css,
            "IOS",
            "play.html styles must read env(safe-area-inset-" + side + ")",
        )
    for var in ("--safe-top", "--safe-bottom"):
        check(
            "var(" + var in play_css and var + ":" in play_css,
            "IOS",
            "play.html styles must define and use " + var,
        )
    check(
        re.search(r"overscroll-behavior:\s*none", play_css) is not None,
        "IOS",
        "play.html styles must stop page bounce with overscroll-behavior: none",
    )
    check(
        re.search(r"touch-action:\s*manipulation", play_css) is not None,
        "IOS",
        "play.html styles must stop double-tap zoom with touch-action: manipulation",
    )
    check(
        "isDemoPath" in sw and '"icon-180.png"' in sw,
        "IOS",
        "sw.js CORE must cache icon-180.png for the home-screen launch",
    )

    # 7. Payment link stays one empty value in one place.
    pay = texts.get("payment-config.js", "")
    values = re.findall(r'var\s+PAYMENT_URL\s*=\s*"([^"]*)"\s*;', pay)
    check(len(values) == 1, "PAYMENT", "payment-config.js must set PAYMENT_URL exactly once")
    if values:
        check(values[0] == "", "PAYMENT", "PAYMENT_URL must stay empty (order-by-email fallback)")
    for page in ("index.html", "order.html"):
        check('src="payment-config.js"' in texts.get(page, ""), "PAYMENT", page + " does not load payment-config.js")
    play = texts.get("play.html", "")
    check('src="payment-config.js"' in play, "PAYMENT", "play.html does not load payment-config.js")
    check(
        re.search(r"var\s+PAYMENT_URL\s*=\s*[\"']", play) is None,
        "PAYMENT",
        "play.html has a second PAYMENT_URL value; keep the one value in payment-config.js",
    )
    check("window.PAYMENT_URL" in play, "PAYMENT", "play.html does not read PAYMENT_URL")
    if 'src="payment-config.js"' in play and "window.PAYMENT_URL" in play:
        check(
            play.index('src="payment-config.js"') < play.index("window.PAYMENT_URL"),
            "PAYMENT",
            "play.html loads payment-config.js after it reads window.PAYMENT_URL",
        )
    for needle, label in (
        ('id="fg-full"', "full game panel"),
        ('id="fg-full-link"', "full game link button"),
        ("What the full game has", "full game panel heading"),
    ):
        check(needle in play, "PAYMENT", "play.html is missing its " + label + ": " + needle)

    # 8. Order page keeps all three tiers, ZIP names and the order form.
    order = texts.get("order.html", "")
    for needle in (
        "CREW $9",
        "ARCHITECT $15",
        "BROADCAST $25",
        "Resonance_CREW_v1.0.zip",
        "Resonance_ARCHITECT_v1.0.zip",
        "Resonance_BROADCAST_v1.0.zip",
        EMAIL,
        'id="order-form"',
        'id="after-payment"',
        'id="order-pay-online"',
        'id="order-pay-online-link"',
        'id="order-email"',
        '<section class="order-email-bar" id="order-email"',
        "The buyer pays on the provider's page.",
        "If the provider page does not load",
    ):
        check(needle in order, "ORDER", "order.html is missing: " + needle)
    for page in ORDER_PAGES:
        html = texts.get(page, "")
        check('href="order.html"' in html or 'href="../order.html"' in html, "ORDER", page + " has no link to order.html")

    # 8b. Demo result next step: two short, honest links: the free print game and the live order page.
    m_next = re.search(r'<section class="next-step"[^>]*>.*?</section>', texts.get("play.html", ""), re.S)
    if check(m_next is not None, "NEXT", "play.html is missing the next-step result panel"):
        next_html = m_next.group(0)
        check(
            'id="next-step"' in next_html and 'aria-labelledby="next-step-title"' in next_html,
            "NEXT",
            "next-step panel needs id=next-step and aria-labelledby=next-step-title",
        )
        check('id="next-step-title"' in next_html, "NEXT", "next-step panel needs its heading title id")
        next_links = re.findall(r"<a\b[^>]*>", next_html)
        check(len(next_links) == 2, "NEXT", "next-step panel must hold exactly two links, found %d" % len(next_links))
        order_links = [a for a in next_links if 'href="' + SITE + 'order.html"' in a]
        print_links = [a for a in next_links if 'href="' + SITE + 'Resonance_First_Signal_Starter_Pack.pdf"' in a]
        check(
            len(order_links) == 1,
            "NEXT",
            "next-step panel needs one order link to the live order page " + SITE + "order.html",
        )
        check(
            len(print_links) == 1,
            "NEXT",
            "next-step panel needs one free print link to the live A4 First Signal PDF " + SITE + "Resonance_First_Signal_Starter_Pack.pdf",
        )
        for a in order_links:
            check("download" not in a, "NEXT", "next-step order link must not be a download")
        for a in print_links:
            check("download" not in a, "NEXT", "next-step print link must not be a forced download")
            check(
                'target="_blank"' in a and 'rel="noopener"' in a,
                "NEXT",
                "next-step print link must open in a new tab with rel=noopener",
            )
        next_text = " ".join(html_lib.unescape(re.sub(r"<[^>]+>", " ", next_html)).split())
        for needle, label in (
            ("Print the free demo, or get the full game.", "print-or-order heading"),
            ("You played 7 guided rounds of the solo demo", "what the player just played"),
            ("Free print game: First Signal, 5 pages, 1 to 4 players, 10 to 15 minutes.", "what the free print game is"),
            ("The full game PDFs include the cards, crew boards, tiles, tokens and rulebook to print at home.", "what the player gets"),
            ("Print the free First Signal game (5 pages)", "free print link text"),
            ("Order the print-and-play game", "order link text"),
            ("The browser demo and First Signal are both free.", "free files line"),
        ):
            check(needle in next_text, "NEXT", "next-step panel is missing the " + label + ": " + needle)
        next_low = next_text.lower()
        for banned, label in (
            ("$", "price"),
            ("\u20ac", "price"),
            ("\u00a3", "price"),
            ("value", "value claim"),
            ("discount", "discount claim"),
            ("best", "value claim"),
        ):
            check(banned not in next_low, "NEXT", "next-step panel must not show a " + label)
        for line in re.findall(r"<(?:p|h3|a)\b[^>]*>(.*?)</(?:p|h3|a)>", next_html, re.S):
            words = re.findall(r"[A-Za-z0-9]+(?:[-'][A-Za-z0-9]+)*", html_lib.unescape(re.sub(r"<[^>]+>", " ", line)))
            check(
                len(words) < 25,
                "NEXT",
                "next-step line must be under 25 words, found %d: %s" % (len(words), " ".join(words)[:60]),
            )

    # 9. Launch kit ZIP.
    zip_path = root / "press/resonance-launch-kit.zip"
    if check(zip_path.is_file(), "ZIP", "missing press/resonance-launch-kit.zip"):
        check(zip_path.stat().st_size < MAX_ZIP_BYTES, "ZIP", "asset pack ZIP is 25 MB or larger")
        names: list[str] = []
        try:
            with zipfile.ZipFile(zip_path) as archive:
                bad = archive.testzip()
                names = archive.namelist()
        except zipfile.BadZipFile as exc:
            check(False, "ZIP", "asset pack ZIP does not open: " + str(exc))
        else:
            check(bad is None, "ZIP", "asset pack ZIP has a corrupt member: " + str(bad))
            for member in ZIP_MEMBERS:
                check(member in names, "ZIP", "asset pack ZIP is missing " + member)
            for prefix in ZIP_PREFIXES:
                check(any(n.startswith(prefix) for n in names), "ZIP", "asset pack ZIP has no files under " + prefix)
            unsafe = [n for n in names if n.startswith("/") or ".." in Path(n).parts]
            check(not unsafe, "ZIP", "asset pack ZIP has unsafe member paths: " + ", ".join(unsafe[:3]))

    # 10. Every published asset is used by a page, stylesheet or script.
    corpus = "\n".join(texts.values())
    unused = []
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(root).as_posix()
        # tools/ and docs/ are build and review material. live/ holds dated
        # review and QA proof (screenshots, notes) and dist/ holds the itch
        # demo ZIP: neither is linked from pages.
        if rel.startswith((".git/", "tools/", "docs/", "live/", "dist/")):
            continue
        if path.suffix.lower() not in ASSET_SUFFIXES:
            continue
        if path.name in corpus or rel in KEPT_ASSETS:
            continue
        unused.append(rel)
    check(not unused, "UNUSED", "unused assets: " + ", ".join(unused))

    # 11. Home hero at phone widths (360, 390, 640 px).
    # Static checks on HTML and CSS: no browser is needed. Widths use
    # conservative glyph estimates for Unbounded and Instrument Sans.
    index_html = texts.get("index.html", "")
    inline_css = "\n".join(re.findall(r"<style[^>]*>(.*?)</style>", index_html, re.S | re.I))
    home_css = inline_css + "\n" + css

    def media_blocks(source: str, width: int) -> str:
        chunks = []
        for m in re.finditer(r"@media\s*\(\s*max-width\s*:\s*(\d+)px\s*\)\s*\{", source):
            if int(m.group(1)) < width:
                continue
            depth = 1
            i = m.end()
            while i < len(source) and depth:
                if source[i] == "{":
                    depth += 1
                elif source[i] == "}":
                    depth -= 1
                i += 1
            chunks.append(source[m.end():i - 1])
        return "\n".join(chunks)

    def active_css(width: int) -> str:
        return home_css + "\n" + media_blocks(home_css, width)

    def rule_bodies(source: str, selector: str) -> list[str]:
        pattern = r"(?:^|[}{])\s*" + re.escape(selector) + r"\s*\{([^}]*)\}"
        return re.findall(pattern, source, re.S)

    def last_prop(source: str, selector: str, prop: str) -> str:
        value = ""
        for body in rule_bodies(source, selector):
            for m in re.finditer(r"(?:^|;)\s*" + re.escape(prop) + r"\s*:\s*([^;]+)", body):
                value = m.group(1).strip()
        return value

    def px_value(value: str, width: int) -> float:
        m = re.match(r"clamp\(\s*([\d.]+)px\s*,\s*([\d.]+)vw\s*,\s*([\d.]+)px\s*\)", value)
        if m:
            low, vw, high = (float(x) for x in m.groups())
            return max(low, min(vw * width / 100.0, high))
        m = re.match(r"([\d.]+)px$", value)
        return float(m.group(1)) if m else 0.0

    hero_tiers_ok = all(
        needle in index_html
        for needle in ("hero-tier--crew", "hero-tier--architect", "hero-tier--broadcast", "$9", "$15", "$25")
    )
    check(
        hero_tiers_ok,
        "HERO-PHONE",
        "index.html hero is missing one of the three bundle chips (CREW $9, ARCHITECT $15, BROADCAST $25)",
    )
    for width in (360, 390, 640):
        source = active_css(width)
        avail = width - 36.0  # .wrap has 18 px side padding at phone widths
        font_px = px_value(last_prop(source, ".hero .hero-hook", "font-size"), width)
        hook_px = 17 * 0.70 * font_px  # "SURVIVE THE WAVE." with letter-spacing
        check(
            font_px > 0 and hook_px <= avail,
            "HERO-PHONE",
            "index.html hero at %d px: hook line does not fit on one line "
            "(font %.1f px, estimated %.0f px > %.0f px available)" % (width, font_px, hook_px, avail),
        )
        check(
            "nowrap" in last_prop(source, ".hero .hero-hook > span", "white-space"),
            "HERO-PHONE",
            "index.html hero at %d px: .hero .hero-hook > span has no white-space: nowrap guard" % width,
        )
        tiers_css = " ".join(rule_bodies(source, ".hero-tiers"))
        chip_css = " ".join(rule_bodies(source, ".hero-tier"))
        check(
            "repeat(3, minmax(0, 1fr))" in tiers_css and "min-width: 0" in chip_css,
            "HERO-PHONE",
            "index.html hero at %d px: bundle chips are not three equal shrinkable columns" % width,
        )
        chip_font = px_value(last_prop(source, ".hero-tier span", "font-size"), width)
        ls_m = re.match(r"([\d.]+)em$", last_prop(source, ".hero-tier span", "letter-spacing"))
        ls_em = float(ls_m.group(1)) if ls_m else 0.0
        label_px = 9 * (0.72 + ls_em) * chip_font  # "ARCHITECT" in Unbounded 600
        chip_inner = (width - 36.0 - 16.0) / 3.0 - 18.0 - 2.0
        check(
            chip_font > 0 and label_px <= chip_inner,
            "HERO-PHONE",
            "index.html hero at %d px: ARCHITECT chip label overflows its column "
            "(estimated %.0f px > %.0f px)" % (width, label_px, chip_inner),
        )
        actions_ok = any("width: 100%" in body for body in rule_bodies(source, ".hero-actions .btn"))
        check(
            actions_ok,
            "HERO-PHONE",
            "index.html hero at %d px: hero buttons are not stacked full width" % width,
        )
        if width < 520:
            radius_raw = last_prop(source, ".hero .eyebrow", "border-radius")
            radius_m = re.match(r"([\d.]+)px$", radius_raw)
            radius_ok = radius_m is not None and float(radius_m.group(1)) <= 20.0
            check(
                radius_ok,
                "HERO-PHONE",
                "index.html hero at %d px: wrapped eyebrow has no small border-radius (got %s)"
                % (width, radius_raw or "unset"),
            )
        else:
            eyebrow_px = 91 * 0.50 * 12.0 + 22.0
            check(
                eyebrow_px <= avail,
                "HERO-PHONE",
                "index.html hero at %d px: eyebrow text does not fit on one line" % width,
            )

    # 12. Real, unique titles and descriptions, and matching Open Graph / Twitter tags.
    title_seen: dict[str, str] = {}
    desc_seen: dict[str, str] = {}
    social_keys = (
        "og:type", "og:site_name", "og:title", "og:description", "og:url", "og:image",
        "og:image:type", "og:image:width", "og:image:height", "og:image:alt",
        "twitter:card", "twitter:title", "twitter:description", "twitter:image", "twitter:image:alt",
    )
    for rel in html_files:
        p = parsed[rel]
        title = " ".join("".join(p.title_parts).split())
        desc = " ".join(p.description.split())
        check(
            TITLE_LEN[0] <= len(title) <= TITLE_LEN[1],
            "TITLE",
            "%s: title length %d is outside %d to %d characters: %r" % (rel, len(title), TITLE_LEN[0], TITLE_LEN[1], title),
        )
        check(
            DESC_LEN[0] <= len(desc) <= DESC_LEN[1],
            "TITLE",
            "%s: meta description length %d is outside %d to %d characters" % (rel, len(desc), DESC_LEN[0], DESC_LEN[1]),
        )
        check(title.lower() not in ("untitled", "home", "page", "resonance"), "TITLE", rel + ": title is not a real page title")
        if title in title_seen:
            check(False, "TITLE", "%s: duplicate title also used by %s" % (rel, title_seen[title]))
        else:
            title_seen[title] = rel
        if desc in desc_seen:
            check(False, "TITLE", "%s: duplicate meta description also used by %s" % (rel, desc_seen[desc]))
        else:
            desc_seen[desc] = rel
        meta = p.meta
        for key in social_keys:
            check(bool(meta.get(key, "").strip()), "SOCIAL", "%s: missing %s meta tag" % (rel, key))
        check(meta.get("og:title", "") == title, "SOCIAL", rel + ": og:title does not match <title>")
        check(meta.get("twitter:title", "") == title, "SOCIAL", rel + ": twitter:title does not match <title>")
        check(meta.get("og:description", "") == desc, "SOCIAL", rel + ": og:description does not match meta description")
        check(meta.get("twitter:description", "") == desc, "SOCIAL", rel + ": twitter:description does not match meta description")
        check(meta.get("twitter:card", "") == "summary_large_image", "SOCIAL", rel + ": twitter:card is not summary_large_image")
        check(p.canonical.startswith(SITE), "SOCIAL", rel + ": canonical link is missing or outside the live site")
        check(meta.get("og:url", "") == p.canonical, "SOCIAL", rel + ": og:url does not match canonical")
        check(meta.get("og:image", "") == meta.get("twitter:image", ""), "SOCIAL", rel + ": og:image and twitter:image differ")
        alt = meta.get("og:image:alt", "").strip()
        check(
            alt == meta.get("twitter:image:alt", "").strip() and len(alt) >= 20,
            "SOCIAL",
            rel + ": og:image:alt and twitter:image:alt must match and be descriptive",
        )
        check(meta.get("og:image:type", "") == "image/jpeg", "SOCIAL", rel + ": og:image:type is not image/jpeg")
        check(
            meta.get("og:image:width", "") == "1200" and meta.get("og:image:height", "") == "630",
            "SOCIAL",
            rel + ": og:image:width/height are not 1200/630",
        )
        img = meta.get("og:image", "")
        target = site_target(img)
        if check(target is not None, "SOCIAL", rel + ": og:image is not an absolute live-site URL: " + img):
            check((root / target).is_file(), "SOCIAL", rel + ": og:image points to a missing file: " + img)
        check(not p.meta_dupes, "SOCIAL", rel + ": duplicate meta tags with different values: " + ", ".join(sorted(set(p.meta_dupes))))

    # 12b. Structured data (JSON-LD): any block must parse, and the home page must
    # describe the page and the game with the three real pack prices.
    ld_re = re.compile(r'<script type="application/ld\+json">(.*?)</script>', re.S)
    for rel in html_files:
        for raw in ld_re.findall(texts.get(rel, "")):
            try:
                data = json.loads(raw)
            except ValueError:
                check(False, "JSONLD", rel + ": JSON-LD block is not valid JSON")
                continue
            check(
                isinstance(data, dict) and data.get("@context") == "https://schema.org",
                "JSONLD",
                rel + ": JSON-LD @context must be https://schema.org",
            )
            graph = data.get("@graph") if isinstance(data, dict) else None
            if check(
                isinstance(graph, list) and len(graph) > 0,
                "JSONLD",
                rel + ": JSON-LD needs a non-empty @graph list",
            ):
                for node in graph:
                    check(
                        isinstance(node, dict) and bool(node.get("@type")),
                        "JSONLD",
                        rel + ": every JSON-LD node needs an @type",
                    )
    home_ld = ld_re.findall(texts.get("index.html", ""))
    if check(len(home_ld) == 1, "JSONLD", "index.html needs one JSON-LD block"):
        try:
            home_data = json.loads(home_ld[0])
        except ValueError:
            home_data = {}
        nodes: dict[str, dict] = {}
        if isinstance(home_data, dict) and isinstance(home_data.get("@graph"), list):
            for node in home_data["@graph"]:
                if isinstance(node, dict) and isinstance(node.get("@type"), str):
                    nodes[node["@type"]] = node
        web = nodes.get("WebPage", {})
        game = nodes.get("Game", {})
        page = parsed["index.html"]
        home_title = " ".join("".join(page.title_parts).split())
        home_desc = " ".join(page.description.split())
        check(
            web.get("url") == page.canonical,
            "JSONLD",
            "index.html JSON-LD WebPage url must match the canonical URL",
        )
        check(
            web.get("name") == home_title,
            "JSONLD",
            "index.html JSON-LD WebPage name must match the title",
        )
        check(
            web.get("description") == home_desc,
            "JSONLD",
            "index.html JSON-LD WebPage description must match the meta description",
        )
        check(
            game.get("name") == "Resonance",
            "JSONLD",
            "index.html JSON-LD needs a Game node named Resonance",
        )
        same_as = game.get("sameAs")
        check(
            isinstance(same_as, list) and "https://mizeandmagic.itch.io/resonance-free-demo" in same_as,
            "JSONLD",
            "index.html JSON-LD Game sameAs must list the itch.io page",
        )
        offers = [o for o in game.get("offers", []) if isinstance(o, dict)] if isinstance(game.get("offers"), list) else []
        check(
            sorted(str(o.get("price")) for o in offers) == ["15", "25", "9"] and len(offers) == 3,
            "JSONLD",
            "index.html JSON-LD Game offers must list the three pack prices 9, 15 and 25 USD",
        )
        check(
            bool(offers) and all(
                o.get("priceCurrency") == "USD" and o.get("url") == SITE + "order.html" for o in offers
            ),
            "JSONLD",
            "index.html JSON-LD offers must be in USD and link to order.html",
        )

    # 13. Share images are real 1200 x 630 JPEGs; home, demo and order each use their own
    # card and every other page uses the default site share card. Page cards stay under 200 KB.
    for rel in SHARE_IMAGES + ("preview-cover.jpg",) + PAGE_SHARE_IMAGES:
        path = root / rel
        if not check(path.is_file(), "SHARE", "missing share image: " + rel):
            continue
        size = jpeg_size(path)
        check(size == SHARE_SIZE, "SHARE", "%s: expected a 1200 x 630 JPEG, got %s" % (rel, size))
        if rel in PAGE_SHARE_IMAGES:
            nbytes = path.stat().st_size
            check(
                nbytes < SHARE_MAX_BYTES,
                "SHARE",
                "%s: share image is %d bytes, over the 200 KB limit" % (rel, nbytes),
            )
    for rel in html_files:
        want = PAGE_SHARE_BY_PAGE.get(rel, PAGE_SHARE_IMAGE)
        got = parsed[rel].meta.get("og:image", "")
        check(
            got == SITE + want,
            "SHARE",
            "%s: og:image should be %s%s, got %s" % (rel, SITE, want, got),
        )
    launch_kit = texts.get("press/launch-kit.html", "")
    for name in SHARE_IMAGES:
        check('src="../' + name + '"' in launch_kit, "SHARE", "press/launch-kit.html does not show share image " + name)

    # 13b. Every download page has one short, plain How to print guide.
    print_needles = (
        "paper size", "a4", "us letter", "single-sided", "double-sided", "card stock",
        "100%", "fit to page", "shrink to fit", "63 x 88 mm", "home printer",
    )
    for rel in PRINT_GUIDE_PAGES:
        doc = texts.get(rel, "")
        found = re.findall(r'<section\b[^>]*class="[^"]*\bprint-guide\b[^"]*"[^>]*>(.*?)</section>', doc, re.S | re.I)
        if check(
            len(found) == 1 and 'id="how-to-print"' in doc,
            "PRINT",
            "%s: expected one How to print section with id how-to-print (class print-guide), found %d" % (rel, len(found)),
        ):
            plain = html_lib.unescape(" ".join(re.sub(r"<[^>]+>", " ", found[0]).split()))
            words = re.findall(r"[A-Za-z0-9]+(?:[-'][A-Za-z0-9]+)*", plain)
            check(len(words) < 200, "PRINT", "%s: How to print section must be under 200 words, found %d" % (rel, len(words)))
            lower = plain.lower()
            missing = [needle for needle in print_needles if needle not in lower]
            check(not missing, "PRINT", "%s: How to print section is missing plain facts: %s" % (rel, ", ".join(missing)))

    # 13c. Plain terms and refunds page, linked in the footer of every page.
    for rel in html_files:
        doc = texts.get(rel, "")
        footer = doc[doc.rfind("<footer"):] if "<footer" in doc else ""
        want = "../terms.html" if rel.startswith("press/") else "terms.html"
        check(
            'href="' + want + '"' in footer,
            "TERMS",
            "%s: footer has no link to %s" % (rel, want),
        )
    terms_html = texts.get(TERMS_PAGE, "")
    if check(bool(terms_html), "TERMS", "missing terms.html"):
        terms_body = re.sub(r"<(script|style)\b.*?</\1>", " ", terms_html, flags=re.S)
        terms_text = html_lib.unescape(" ".join(re.sub(r"<[^>]+>", " ", terms_body).split()))
        terms_low = terms_text.lower()
        missing_terms = [p for p in TERMS_PHRASES if p.lower() not in terms_low]
        check(not missing_terms, "TERMS", "terms.html is missing plain buyer facts: " + ", ".join(missing_terms))
        check("\u2014" not in terms_html and "\u2013" not in terms_html, "TERMS", "terms.html contains an em dash or en dash")
        check(terms_html.count("<h1") == 1, "TERMS", "terms.html needs exactly one h1")
        for bad in ("profit", "income", "guaranteed", "grade"):
            check(not re.search(r"(?i)\b" + bad + r"\b", terms_text), "TERMS", "terms.html must not promise %s" % bad)

    # 14. Launch docs: press kit, free listings draft and payment options.
    for doc in LAUNCH_DOCS:
        check((root / doc).is_file(), "DOCS", "missing launch doc: " + doc)
    press_kit_path = root / "docs/launch/press-kit.md"
    if press_kit_path.is_file():
        pk = press_kit_path.read_text(encoding="utf-8", errors="replace")
        for needle in (
            EMAIL,
            SITE + "play.html",
            "first-signal-cards-1200.jpg",
            "base-game-pages-1200.jpg",
            "deepsky-demo-pages-1200.jpg",
            "$9",
            "$15",
            "$25",
            "First Signal",
            "Deep Sky",
        ):
            check(needle in pk, "DOCS", "press-kit.md is missing: " + needle)
        for name in SHARE_IMAGES:
            check(name in pk, "DOCS", "press-kit.md does not list share image: " + name)
        m = re.search(r"^##\s+What is Resonance\?\s*$(.*?)(?=^##\s|\Z)", pk, re.M | re.S)
        if check(m is not None, "DOCS", "press-kit.md has no '## What is Resonance?' section"):
            words = re.findall(r"[A-Za-z0-9]+(?:[-\u2019'][A-Za-z0-9]+)*", m.group(1))
            check(len(words) == 40, "DOCS", "press-kit.md 'What is Resonance?' must be exactly 40 words, found %d" % len(words))
    listings_path = root / "docs/launch/free-listings.md"
    if listings_path.is_file():
        fl = listings_path.read_text(encoding="utf-8", errors="replace")
        for needle in (
            "## Ready-to-paste Discord post",
            "## itch.io draft body",
            "### 1. itch.io",
            "### 2. BoardGameGeek",
            "### 3. PnPFinder",
            SITE + "play.html",
            SITE + "order.html",
            "no fee and no card",
        ):
            check(needle in fl, "DOCS", "free-listings.md is missing: " + needle)
    payment_path = root / "docs/launch/payment-options.md"
    if payment_path.is_file():
        po = payment_path.read_text(encoding="utf-8", errors="replace")
        for needle in (
            "## 1. Ko-fi Shop",
            "## 2. PayPal.Me link",
            "## 3. Venmo business profile",
            "## My pick",
            "I would pick the Ko-fi Shop.",
            "no monthly fee",
            "5%",
            "2.99%",
            "1.9% + $0.10",
            "automatic",
            "ko-fi.com/pricing",
            "paypal.com/us/business/paypal-business-fees",
            "venmo.com/legal/fees",
        ):
            check(needle in po, "DOCS", "payment-options.md is missing: " + needle)

    # 16. Accessibility switches: Reduce motion and High contrast.
    a11y_js = read("a11y.js") if (root / "a11y.js").is_file() else ""
    for needle, label in (
        ("resonance-reduce-motion", "Reduce motion storage key"),
        ("resonance-high-contrast", "High contrast storage key"),
        ("localStorage", "localStorage save/restore"),
        ("data-reduce-motion", "data-reduce-motion attribute"),
        ("data-contrast", "data-contrast attribute"),
        ("ResonanceA11y", "ResonanceA11y API"),
        ("motionOff", "motionOff helper"),
        ("prefers-reduced-motion", "prefers-reduced-motion default"),
        ("aria-checked", "aria-checked switch state"),
    ):
        check(needle in a11y_js, "A11Y", "a11y.js is missing the %s" % label)
    for page in ("index.html", "play.html"):
        html = texts.get(page, "")
        check(
            re.search(r'<script\s+src="a11y\.js"\s*>\s*</script>', html) is not None,
            "A11Y",
            page + ": does not load a11y.js",
        )
        bar = re.search(r'<div\b[^>]*class="a11y-bar"[^>]*>', html)
        check(
            bar is not None and 'role="region"' in bar.group(0) and 'aria-label="Display settings"' in bar.group(0),
            "A11Y",
            page + ": missing the Display settings landmark bar",
        )
        for sw_id, kind, label in (
            ("motion-toggle", "motion", "Reduce motion"),
            ("contrast-toggle", "contrast", "High contrast"),
        ):
            m = re.search(r'<button\b[^>]*id="%s"[^>]*>' % sw_id, html)
            ok = False
            if m:
                tag = m.group(0)
                ok = all(
                    attr in tag
                    for attr in (
                        'type="button"',
                        'role="switch"',
                        'aria-checked="false"',
                        'data-a11y-switch="%s"' % kind,
                    )
                )
            check(ok, "A11Y", page + ": missing the %s switch button (id=%s)" % (label, sw_id))
            check(
                html.count('data-a11y-switch="%s"' % kind) == 1,
                "A11Y",
                page + ": expected exactly one %s switch" % label,
            )
        check(
            'id="motion-toggle"' in html and 'id="contrast-toggle"' in html
            and html.find('id="motion-toggle"') < html.find('id="contrast-toggle"'),
            "A11Y",
            page + ": Reduce motion switch must come before High contrast switch",
        )
    play_html = texts.get("play.html", "")
    play_inline_css = "\n".join(re.findall(r"<style[^>]*>(.*?)</style>", play_html, re.S | re.I))
    for rel, source in (("site.css", css), ("index.html", inline_css), ("play.html", play_inline_css)):
        check(
            'html[data-reduce-motion="true"]' in source,
            "A11Y",
            rel + ': missing html[data-reduce-motion="true"] CSS rules',
        )
        check(
            'html[data-contrast="high"]' in source,
            "A11Y",
            rel + ': missing html[data-contrast="high"] CSS rules',
        )
    check(
        re.search(r"\.a11y-switch\s*\{[^}]*min-height:\s*44px", css, re.S) is not None,
        "A11Y",
        "site.css: .a11y-switch must be at least 44px high",
    )
    check(
        re.search(r"\.a11y-switches\s*\{[^}]*gap:\s*8px", css, re.S) is not None,
        "A11Y",
        "site.css: .a11y-switches needs an 8px gap",
    )
    sw_core_match = re.search(r"var CORE = \[(.*?)\];", sw, re.S)
    sw_core = re.findall(r'"([^"]*)"', sw_core_match.group(1)) if sw_core_match else []
    check("a11y.js" in sw_core, "A11Y", "sw.js CORE list must include a11y.js")
    hc_tokens = re.search(r'html\[data-contrast="high"\]\s*\{(.*?)\}', css, re.S)
    hc_block = hc_tokens.group(1) if hc_tokens else ""
    check("--gold: #FFE066" in hc_block, "A11Y", "high contrast amber token must stay #FFE066")
    check("--mint: #8CFFEA" in hc_block, "A11Y", "high contrast mint token must stay #8CFFEA")

    # 17. Daily starter mission and device streak.
    daily_js = read("daily.js") if (root / "daily.js").is_file() else ""
    for needle, label in (
        ('STREAK_KEY = "resonance-streak"', "streak storage key"),
        ('MISSION_BEST_KEY = "resonance-mission-bests"', "mission best storage key"),
        ("THEME_IDS", "weekly theme list"),
        ("THEMES", "weekly theme labels"),
        ("STARTER_MISSIONS", "starter mission list"),
        ("STARTER_MISSION_IDS", "starter mission allowlist"),
        ("guardStarterMission", "starter mission guard"),
        ("missionUsesPaidContent", "paid-content guard"),
        ("FREE_DEMO_CARD_CODES", "free demo card allowlist"),
        ("Math.imul", "date seed hash"),
        ("themeForDate", "theme date lookup"),
        ("missionForDate", "date mission lookup"),
        ("evaluateMission", "mission evaluation"),
        ("sanitizeMissionBests", "mission best validation"),
        ("readMissionBests", "mission best reader"),
        ("writeMissionBests", "mission best writer"),
        ("recordMissionBest", "mission best record function"),
        ("formatMissionBest", "mission best display function"),
        ("blueskyShareText", "Bluesky share text function"),
        ("discordShareText", "Discord share text function"),
        ("recordPlay", "streak record function"),
        ("displayStreak", "streak display function"),
        ("lastPlayed", "streak last-played field"),
        ("countdownText", "daily countdown function"),
        ("formatDateLabel", "daily date label function"),
    ):
        check(needle in daily_js, "DAILY", "daily.js is missing the %s" % label)
    for banned, reason in (
        ("Math.random", "must not use a random seed"),
        ("location.search", "must not read a seed from the URL"),
        ("URLSearchParams", "must not read a seed from the URL"),
        ("fetch(", "must not fetch paid content"),
    ):
        check(banned not in daily_js, "DAILY", "daily.js %s: %s" % (reason, banned))
    themes_match = re.search(r"THEME_IDS\s*=\s*\[(.*?)\];", daily_js, re.S)
    theme_ids = re.findall(r'"([^"]+)"', themes_match.group(1)) if themes_match else []
    check(
        theme_ids == ["speed", "defence", "combo", "risk"],
        "DAILY",
        "daily.js weekly themes must be speed, defence, combo and risk in order",
    )
    ids_match = re.search(r"STARTER_MISSION_IDS\s*=\s*\[(.*?)\];", daily_js, re.S)
    mission_ids = re.findall(r'"([^"]+)"', ids_match.group(1)) if ids_match else []
    check(len(mission_ids) == 12, "DAILY", "starter mission allowlist must hold 12 missions (3 per theme)")
    missions_match = re.search(r"STARTER_MISSIONS\s*=\s*\[(.*?)\];", daily_js, re.S)
    missions_block = missions_match.group(1) if missions_match else ""
    mission_objects = re.findall(r'id:\s*"([^"]+)"', missions_block)
    check(
        bool(mission_ids) and sorted(mission_objects) == sorted(mission_ids),
        "DAILY",
        "daily.js STARTER_MISSIONS must match STARTER_MISSION_IDS exactly",
    )
    check(
        bool(mission_ids) and missions_block.count("starter: true") == len(mission_ids),
        "DAILY",
        "every daily starter mission must be marked starter: true",
    )
    mission_themes = re.findall(r'theme:\s*"([^"]+)"', missions_block)
    theme_counts = {theme: mission_themes.count(theme) for theme in theme_ids}
    check(
        len(mission_themes) == len(mission_ids) and bool(theme_ids) and all(theme_counts.get(theme) == 3 for theme in theme_ids),
        "DAILY",
        "each weekly theme (speed, defence, combo, risk) must have 3 starter missions",
    )
    guard_match = re.search(r"function guardStarterMission\(.*?\n  \}", daily_js, re.S)
    guard_body = guard_match.group(0) if guard_match else ""
    check(
        "STARTER_MISSION_IDS.indexOf" in guard_body and "missionUsesPaidContent" in guard_body,
        "DAILY",
        "guardStarterMission must enforce both the allowlist and the paid-content guard",
    )
    demo_match = re.search(r'<script id="demo-data" type="application/json">(.*?)</script>', play_html, re.S)
    if check(demo_match is not None, "DAILY", "play.html is missing its demo-data JSON"):
        try:
            demo_data = json.loads(demo_match.group(1))
        except ValueError:
            check(False, "DAILY", "play.html demo-data JSON does not parse")
            demo_data = {}
        demo_codes = set((demo_data.get("cards") or {}).keys())
        guard_codes_match = re.search(r"FREE_DEMO_CARD_CODES\s*=\s*\[(.*?)\];", daily_js, re.S)
        guard_codes = set(re.findall(r'"([^"]+)"', guard_codes_match.group(1))) if guard_codes_match else set()
        check(
            bool(guard_codes) and guard_codes == demo_codes,
            "DAILY",
            "daily.js FREE_DEMO_CARD_CODES must match the free demo cards exactly",
        )
    check(
        re.search(r'<script\s+src="daily\.js"\s+defer>\s*</script>', play_html) is not None,
        "DAILY",
        "play.html: does not load daily.js",
    )
    for needle, label in (
        ('id="daily-mission"', "daily mission block"),
        ('id="daily-number"', "daily mission number"),
        ('id="daily-theme"', "daily theme label"),
        ('id="daily-date"', "daily date"),
        ('id="daily-title"', "daily mission title"),
        ('id="daily-task"', "daily mission task"),
        ('id="daily-countdown"', "daily countdown"),
        ('id="daily-streak"', "daily streak"),
        ('id="daily-best"', "daily personal best"),
        ('id="daily-return"', "return-tomorrow line"),
        ('id="res-daily"', "result daily mission line"),
        ('id="res-best"', "result personal best"),
        ('id="share-bluesky-btn"', "Bluesky share button"),
        ('id="share-discord-btn"', "Discord share button"),
    ):
        check(needle in play_html, "DAILY", "play.html: missing %s (%s)" % (label, needle))
    check("ResonanceDaily" in play_html, "DAILY", "play.html: does not use the ResonanceDaily helper")
    for token, label in (
        ("daily.themeForDate", "daily theme update"),
        ("daily.missionForDate", "mission date lookup"),
        ("daily.evaluateMission", "mission result check"),
        ("daily.readMissionBests", "personal best read"),
        ("daily.recordMissionBest", "personal best record"),
        ("daily.writeMissionBests", "personal best saving"),
        ("daily.formatMissionBest", "personal best display"),
        ("daily.blueskyShareText", "Bluesky share text"),
        ("daily.discordShareText", "Discord share text"),
        ("daily.recordPlay", "streak saving"),
        ("daily.countdownText", "countdown update"),
        ("daily.streakText", "streak display"),
    ):
        check(token in play_html, "DAILY", "play.html: missing %s (%s)" % (label, token))
    bluesky_btn = re.search(r'<a[^>]*id="share-bluesky-btn"[^>]*>', play_html)
    check(
        bluesky_btn is not None
        and 'target="_blank"' in bluesky_btn.group(0)
        and 'rel="noopener"' in bluesky_btn.group(0),
        "DAILY",
        "play.html: Bluesky share button must open a new tab with rel=noopener",
    )
    check(
        "https://bsky.app/intent/compose?text=" in play_html,
        "DAILY",
        "play.html: missing Bluesky compose link",
    )
    check(
        re.search(r'<button[^>]*id="share-discord-btn"[^>]*>', play_html) is not None,
        "DAILY",
        "play.html: Discord share control must be a button",
    )
    check(
        '"https://bsky.app/intent/compose?text="' in play_html or "https://bsky.app/intent/compose?text=" in play_html,
        "DAILY",
        "play.html: missing Bluesky compose URL",
    )
    share_fn = re.search(r"function shareLineText\(\)\s*\{(.*?)\n  \}", play_html, re.S)
    check(
        share_fn is not None
        and "state.win.missionTitle" in share_fn.group(1)
        and "formatDateLabel" in share_fn.group(1),
        "DAILY",
        "shareLineText must include the daily mission result and date",
    )
    image_fn = re.search(r"function renderShareImage\(\)\s*\{(.*?)\n  \}", play_html, re.S)
    check(
        image_fn is not None
        and "state.win.missionTitle" in image_fn.group(1)
        and "state.win.missionPassed" in image_fn.group(1),
        "DAILY",
        "renderShareImage must include the daily mission result",
    )
    check(".daily-mission" in play_inline_css, "DAILY", "play.html: missing daily mission styles")
    check(
        ".daily-best" in play_inline_css and ".result-best" in play_inline_css,
        "DAILY",
        "play.html: missing personal best styles",
    )
    check(
        'html[data-contrast="high"] .daily-mission' in play_inline_css,
        "DAILY",
        "play.html: missing high contrast daily mission styles",
    )
    check(
        'html[data-contrast="high"] .daily-result' in play_inline_css,
        "DAILY",
        "play.html: missing high contrast daily result styles",
    )
    check(
        'html[data-contrast="high"] .daily-best' in play_inline_css
        and 'html[data-contrast="high"] .result-best' in play_inline_css,
        "DAILY",
        "play.html: missing high contrast personal best styles",
    )
    sw_daily_match = re.search(r"var CORE = \[(.*?)\];", sw, re.S)
    sw_daily_core = re.findall(r'"([^"]*)"', sw_daily_match.group(1)) if sw_daily_match else []
    check("daily.js" in sw_daily_core, "DAILY", "sw.js CORE list must include daily.js")

    # 15. Sitemap lists every indexable page and no noindex page.
    indexable = {rel for rel in html_files if "noindex" not in parsed[rel].robots.lower()}
    for rel in sorted(indexable):
        check(rel in seen, "SITEMAP", "sitemap.xml is missing indexable page: " + rel)
    for rel in sorted(set(html_files) - indexable):
        check(rel not in seen, "SITEMAP", "sitemap.xml must not list noindex page: " + rel)
    check("thank-you.html" in html_files and "noindex" in parsed["thank-you.html"].robots.lower(), "SITEMAP", "thank-you.html must stay noindex")
    check("thank-you.html" not in seen, "SITEMAP", "sitemap.xml must not list thank-you.html")

    # 18. Light Google Analytics events and measure doc.
    analytics_js = read("analytics.js") if (root / "analytics.js").is_file() else ""
    ga_events = (
        "home_view",
        "demo_start",
        "demo_finish",
        "daily_band_seen",
        "share_clicked",
        "bundle_card_seen",
        "order_page_open",
        "order_form_submitted",
        "itch_link_clicked",
    )
    for event_name in ga_events:
        check(event_name in analytics_js, "ANALYTICS", "analytics.js is missing event: " + event_name)
    check(
        "https://www.googletagmanager.com/gtag/js?id=" in analytics_js,
        "ANALYTICS",
        "analytics.js must load the Google tag from googletagmanager.com",
    )
    ga_urls = re.findall(r"https?://[^\s\"']+", analytics_js)
    check(
        all(url.startswith("https://www.googletagmanager.com/gtag/js?id=") for url in ga_urls),
        "ANALYTICS",
        "analytics.js must only call https://www.googletagmanager.com/gtag/js?id=",
    )
    ga_id_match = re.search(r'var\s+GA_MEASUREMENT_ID\s*=\s*"([^"]*)"\s*;', analytics_js)
    check(ga_id_match is not None, "ANALYTICS", "analytics.js must set GA_MEASUREMENT_ID once")
    if ga_id_match:
        ga_id = ga_id_match.group(1)
        check(
            ga_id == "" or re.fullmatch(r"G-[A-Za-z0-9]{6,}", ga_id) is not None,
            "ANALYTICS",
            "GA_MEASUREMENT_ID must be empty or a G- Measurement ID",
        )
    for needle, label in (
        ("send_page_view: false", "manual page views"),
        ("allow_google_signals: false", "Google signals off"),
        ("allow_ad_personalization_signals: false", "ad personalization off"),
        ("requestIdleCallback", "idle loading"),
        ('addEventListener("load"', "load wait"),
        ("BLOCKED_KEYS", "personal data key block"),
        ("itch.io", "itch link check"),
    ):
        check(needle in analytics_js, "ANALYTICS", "analytics.js is missing " + label)
    check("localStorage" not in analytics_js and "document.cookie" not in analytics_js, "ANALYTICS", "analytics.js must not store data itself")
    for page in ("index.html", "order.html"):
        html = texts.get(page, "")
        check(
            re.search(r'<script\s+src="analytics\.js"\s+defer>\s*</script>', html) is not None,
            "ANALYTICS",
            page + ": must load analytics.js with defer",
        )
        check(len(re.findall(r'<script\s+src="analytics\.js"\s+defer>\s*</script>', html)) == 1, "ANALYTICS", page + ": must load analytics.js exactly once")
    play_html = texts.get("play.html", "")
    check(
        's.src = "analytics.js"' in play_html
        and '"resonance:analytics-loaded"' in play_html
        and "requestIdleCallback" in play_html
        and '"pointerdown"' in play_html,
        "ANALYTICS",
        "play.html: must load analytics.js after the first turn",
    )
    check(
        play_html.count('s.src = "analytics.js"') == 1
        and re.search(r'<script\s+src="analytics\.js"\s+defer>\s*</script>', play_html) is None,
        "ANALYTICS",
        "play.html: must load analytics.js after the first turn exactly once",
    )
    for page in ("index.html", "play.html", "order.html"):
        html = texts.get(page, "")
        check(
            re.search(r'<script[^>]+src="https?://(?!www\.googletagmanager\.com/)', html) is None,
            "ANALYTICS",
            page + ": must not add another external script",
        )
    page_hooks = (
        ("index.html", "home_view"),
        ("index.html", "bundle_card_seen"),
        ("index.html", "order_form_submitted"),
        ("play.html", "demo_start"),
        ("play.html", "demo_finish"),
        ("play.html", "daily_band_seen"),
        ("play.html", "share_clicked"),
        ("order.html", "order_page_open"),
        ("order.html", "order_form_submitted"),
    )
    for page, event_name in page_hooks:
        check(event_name in texts.get(page, ""), "ANALYTICS", "%s: missing %s hook" % (page, event_name))
    for call in re.findall(r'ResonanceAnalytics\.track\([^;]*?\);', " ".join(texts.get(p, "") for p in ("index.html", "play.html", "order.html", "analytics.js")), re.S):
        lowered = call.lower()
        for banned in ("email", "address", "notes", "phone"):
            check(banned not in lowered, "ANALYTICS", "analytics event call must not send " + banned)
    sw_core_match = re.search(r"var CORE = \[(.*?)\];", sw, re.S)
    sw_core = re.findall(r'"([^"]*)"', sw_core_match.group(1)) if sw_core_match else []
    check("analytics.js" in sw_core, "ANALYTICS", "sw.js CORE list must include analytics.js")
    measure_path = root / "docs/launch/measure.md"
    if check(measure_path.is_file(), "MEASURE", "missing docs/launch/measure.md"):
        measure = measure_path.read_text(encoding="utf-8", errors="replace")
        for needle in ga_events:
            check(needle in measure, "MEASURE", "measure.md is missing event: " + needle)
        for needle, label in (
            ("First 30 days", "first 30 days section"),
            ("What a good week looks like", "good week section"),
            ("demo drop-off", "demo drop-off section"),
            ("Cookies and privacy", "cookies section"),
            ("cookies", "cookies explanation"),
            ("_ga", "cookie names"),
            ('GA_MEASUREMENT_ID = ""', "one-line off switch"),
            ("analytics.google.com", "where to read numbers"),
            ("Reports -> Engagement -> Events", "GA reports path"),
            ("No personal data", "no personal data note"),
        ):
            check(needle in measure, "MEASURE", "measure.md is missing " + label)
        check("—" not in measure, "MEASURE", "measure.md must not use em dashes")

    return {"checks": checks, "errors": errors}


def main() -> int:
    result = run_checks(ROOT)
    print("Resonance public site checker")
    print("Checks run: %d" % result["checks"])
    print("Errors: %d" % len(result["errors"]))
    if result["errors"]:
        print("\nERRORS")
        for error in result["errors"]:
            print("  [%s] %s" % (error["code"], error["message"]))
        print("\nRESULT: PROBLEMS FOUND")
        return 1
    print("\nRESULT: ALL CHECKS PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
