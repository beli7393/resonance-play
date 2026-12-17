#!/usr/bin/env python3
"""One-time publishing helper: patch the live HTML files for the Learn page.

Applies the same edits as the local public/ copies:
  index.html     new description + og/twitter tags, hero Learn link, nav + menu links
  preview.html   nav + menu Learn link
  thank-you.html nav + menu Learn link

Run from the repo root:  python marketing/patch_site.py [dir]
"""
import sys
from pathlib import Path

ROOT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(".")

INDEX = [
    (
        '<meta name="description" content="Resonance is a cooperative deck-building game for 1–4 players, delivered as print-ready PDFs. Print at home. Try the free demo, or buy a pack from $9.">',
        '<meta name="description" content="Resonance is a cooperative sci-fi deck-builder for 1–4 players, sold as print-ready PDFs. Print at home. Try the free 5-page demo, or buy a pack from $9.">',
    ),
    (
        '<meta property="og:description" content="Cooperative sci-fi deck-builder for 1–4 players, delivered as print-ready PDFs. Free 5-page demo. Packs from $9.">\n'
        '<meta property="og:url" content="https://beli7393.github.io/resonance-play/">\n'
        '<meta property="og:image" content="https://beli7393.github.io/resonance-play/preview-cover.jpg">\n'
        '<meta property="og:image:width" content="1200">\n'
        '<meta property="og:image:height" content="630">\n'
        '<meta property="og:image:alt" content="Resonance print-and-play cover with sample pages and station cards">\n'
        '<meta name="twitter:card" content="summary_large_image">\n'
        '<meta name="twitter:title" content="Resonance — a cooperative sci-fi deck-builder, print-and-play">\n'
        '<meta name="twitter:description" content="Cooperative deck-builder for 1–4 players, delivered as print-ready PDFs. Free 5-page demo. Packs from $9.">\n'
        '<meta name="twitter:image" content="https://beli7393.github.io/resonance-play/preview-cover.jpg">',
        '<meta property="og:description" content="Cooperative sci-fi deck-builder for 1–4 players, sold as print-ready PDFs. Free 5-page demo. Full game from $9.">\n'
        '<meta property="og:url" content="https://beli7393.github.io/resonance-play/">\n'
        '<meta property="og:image" content="https://beli7393.github.io/resonance-play/resonance-og-1200x630.jpg">\n'
        '<meta property="og:image:type" content="image/jpeg">\n'
        '<meta property="og:image:width" content="1200">\n'
        '<meta property="og:image:height" content="630">\n'
        '<meta property="og:image:alt" content="Resonance: cooperative sci-fi deck-builder. Real cards from the free First Signal demo, free 5-page demo, full game from $9.">\n'
        '<meta name="twitter:card" content="summary_large_image">\n'
        '<meta name="twitter:title" content="Resonance — a cooperative sci-fi deck-builder, print-and-play">\n'
        '<meta name="twitter:description" content="Cooperative sci-fi deck-builder for 1–4 players, sold as print-ready PDFs. Free 5-page demo. Full game from $9.">\n'
        '<meta name="twitter:image" content="https://beli7393.github.io/resonance-play/resonance-og-1200x630.jpg">\n'
        '<meta name="twitter:image:alt" content="Resonance: cooperative sci-fi deck-builder with real cards from the free demo.">',
    ),
    (
        '<link rel="stylesheet" href="site.css">\n<!--',
        '<link rel="stylesheet" href="site.css">\n'
        '<style>\n'
        '/* Home-only helpers: hero Learn link and tighter nav on narrow desktops. */\n'
        '.hero .meta { flex-wrap: wrap; row-gap: 4px; }\n'
        '.hero .meta .hero-learn { color: var(--gold); font-weight: 700; text-decoration: underline; text-underline-offset: 3px; }\n'
        '.hero .meta .hero-learn:hover { color: #FFD27A; }\n'
        '@media (min-width: 901px) and (max-width: 1120px) {\n'
        '  .top nav { gap: 14px; }\n'
        '  .top nav a { font-size: 14px; }\n'
        '}\n'
        '</style>\n'
        '<!--',
    ),
    (
        '      <a class="nav-link" href="#game">The game</a>\n      <a class="nav-link" href="#tiers">Tiers &amp; buy</a>',
        '      <a class="nav-link" href="#game">The game</a>\n      <a class="nav-link" href="learn.html">Learn to play</a>\n      <a class="nav-link" href="#tiers">Tiers &amp; buy</a>',
    ),
    (
        '          <a href="#game">The game</a>\n          <a href="#tiers">Tiers &amp; buy</a>',
        '          <a href="#game">The game</a>\n          <a href="learn.html">Learn to play</a>\n          <a href="#tiers">Tiers &amp; buy</a>',
    ),
    (
        '<p class="meta">No box. No shipping. Get the PDFs, print at home, play tonight.</p>',
        '<p class="meta"><span>No box. No shipping. Get the PDFs.</span> <a class="hero-learn" href="learn.html">Learn to play →</a></p>',
    ),
]

PREVIEW = [
    (
        '    <nav aria-label="Preview pages">\n      <a class="nav-link" href="index.html#tiers">Tiers &amp; buy</a>',
        '    <nav aria-label="Preview pages">\n      <a class="nav-link" href="learn.html">Learn to play</a>\n      <a class="nav-link" href="index.html#tiers">Tiers &amp; buy</a>',
    ),
    (
        '        <div class="mobile-menu-panel">\n          <a href="index.html#tiers">Tiers &amp; buy</a>',
        '        <div class="mobile-menu-panel">\n          <a href="learn.html">Learn to play</a>\n          <a href="index.html#tiers">Tiers &amp; buy</a>',
    ),
]

THANKYOU = [
    (
        '    <nav aria-label="Order help">\n      <a class="nav-link" href="index.html#tiers">Tiers &amp; buy</a>',
        '    <nav aria-label="Order help">\n      <a class="nav-link" href="learn.html">Learn to play</a>\n      <a class="nav-link" href="index.html#tiers">Tiers &amp; buy</a>',
    ),
    (
        '        <div class="mobile-menu-panel">\n          <a href="index.html#tiers">Tiers &amp; buy</a>',
        '        <div class="mobile-menu-panel">\n          <a href="learn.html">Learn to play</a>\n          <a href="index.html#tiers">Tiers &amp; buy</a>',
    ),
]


def patch(name, pairs):
    path = ROOT / name
    text = path.read_text(encoding="utf-8")
    for old, new in pairs:
        count = text.count(old)
        if count != 1:
            raise SystemExit(f"{name}: expected 1 match, found {count}: {old[:70]!r}")
        text = text.replace(old, new, 1)
    path.write_text(text, encoding="utf-8")
    print(f"{name}: patched ({len(text.encode('utf-8'))} bytes)")


def main():
    patch("index.html", INDEX)
    patch("preview.html", PREVIEW)
    patch("thank-you.html", THANKYOU)


if __name__ == "__main__":
    main()
