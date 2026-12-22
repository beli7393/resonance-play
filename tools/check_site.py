#!/usr/bin/env python3
"""Resonance public site checker.

Checks the files GitHub Pages serves from this repository root.
Stdlib only. No network calls and no writes.

Run: python3 tools/check_site.py
"""
from __future__ import annotations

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
    "thank-you.html",
    "site.css",
    "sw.js",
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
    "resonance-free-sampler.pdf",
    "resonance-starter-pack.pdf",
    "resonance-starter-pack-letter.pdf",
    "resonance-starter-rules-summary.pdf",
    "resonance-starter-rules-summary-letter.pdf",
    "resonance-campaign-book-two-preview.pdf",
    "resonance-campaign-book-two-preview-letter.pdf",
    "resonance-how-to-play.pdf",
    "resonance-how-to-play-letter.pdf",
    "resonance-how-to-play-poster.jpg",
    "resonance-how-to-play-30s-1080p.mp4",
    "resonance-og-1200x630.jpg",
    "preview-cover.jpg",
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


class PageParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.refs: list[tuple[str, str, str]] = []
        self.ids: set[str] = set()
        self.has_title = False
        self.has_description = False
        self.has_site_css = False

    def handle_starttag(self, tag: str, attrs) -> None:
        d = {k: (v or "") for k, v in attrs}
        if d.get("id"):
            self.ids.add(d["id"])
        if tag == "a" and d.get("name"):
            self.ids.add(d["name"])
        if tag == "title":
            self.has_title = True
        if tag == "meta" and d.get("name") == "description" and d.get("content"):
            self.has_description = True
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
    check(len(html_files) >= 10, "PAGES", "expected 10 HTML pages, found %d" % len(html_files))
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
    for name in ("site.css", "sw.js", "sitemap.xml", "payment-config.js"):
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

    # 5. Sitemap.
    locs = re.findall(r"<loc>\s*([^<]+?)\s*</loc>", texts.get("sitemap.xml", ""))
    check(len(locs) >= 7, "SITEMAP", "sitemap.xml has fewer than 7 entries")
    seen: set[str] = set()
    for loc in locs:
        target = site_target(loc)
        if target is None:
            check(False, "SITEMAP", "sitemap URL is outside the live site: " + loc)
            continue
        seen.add(target)
        check((root / target).is_file(), "SITEMAP", "sitemap URL points to a missing file: " + loc)
    for page in ("index.html", "play.html", "order.html", "shops.html"):
        check(page in seen, "SITEMAP", "sitemap.xml is missing " + page)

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

    # 7. Payment link stays one empty value in one place.
    pay = texts.get("payment-config.js", "")
    values = re.findall(r'var\s+PAYMENT_URL\s*=\s*"([^"]*)"\s*;', pay)
    check(len(values) == 1, "PAYMENT", "payment-config.js must set PAYMENT_URL exactly once")
    if values:
        check(values[0] == "", "PAYMENT", "PAYMENT_URL must stay empty (order-by-email fallback)")
    for page in ("index.html", "order.html"):
        check('src="payment-config.js"' in texts.get(page, ""), "PAYMENT", page + " does not load payment-config.js")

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
    ):
        check(needle in order, "ORDER", "order.html is missing: " + needle)
    for page in ORDER_PAGES:
        html = texts.get(page, "")
        check('href="order.html"' in html or 'href="../order.html"' in html, "ORDER", page + " has no link to order.html")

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
        if rel.startswith((".git/", "tools/", "docs/")):
            continue
        if path.suffix.lower() not in ASSET_SUFFIXES:
            continue
        if path.name in corpus:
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
