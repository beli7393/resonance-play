#!/usr/bin/env python3
"""
Resonance - launch kit builder.

Builds the public launch kit files into public/press/:
  resonance-press-release.pdf
  resonance-press-release.txt
  resonance-launch-kit.zip

The asset pack ZIP holds web-size box art, board images, the logo, three
screenshots, the 30-second vertical video, the one-paragraph description,
the press release and the ready-made promo texts. It stays under 25 MB.

Free tools only: Python 3, ReportLab, Pillow, PyMuPDF, fontTools and FFmpeg
(from imageio-ffmpeg). Nothing is posted or sent anywhere.

Run:  .venv/bin/python promo/build_launch_kit.py
"""
import io
import os
import re
import shutil
import subprocess
import sys
import zipfile

from PIL import Image, ImageDraw, ImageFont
import pymupdf
from fontTools.ttLib import TTFont
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from reportlab.lib.colors import HexColor
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont as RLTTFont
from reportlab.platypus import (BaseDocTemplate, Frame, KeepTogether, PageTemplate,
                                Paragraph, Spacer)

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
PUBLIC = os.path.join(ROOT, "public")
OUT = os.path.join(PUBLIC, "press")

SITE = "https://beli7393.github.io/resonance-play/"
EMAIL = "mizeandmagic@outlook.com"
LAUNCH_URL = SITE + "press/launch-kit.html"

INK = "#070D1D"
PAPER = "#F7F3E8"
PAPER_2 = "#EFE8D8"
GOLD = "#F2B84B"
BLUE = "#2B67E0"
VIOLET = "#7350E8"
MAGENTA = "#C43D8E"
TEAL = "#178F82"
MUTED = "#4C586A"
LINE = "#DDD4C0"


def ensure_dir(path):
    os.makedirs(path, exist_ok=True)


# --------------------------------------------------------------------------- logo
def build_logo_svg(text, out_path):
    """Wordmark paths from the site's Unbounded font, so the SVG needs no font."""
    font = TTFont(os.path.join(PUBLIC, "fonts", "unbounded-latin.woff2"))
    glyphs = font.getGlyphSet()
    cmap = font.getBestCmap()
    hmtx = font["hmtx"]
    items = []
    x = 0
    for ch in text:
        gname = cmap[ord(ch)]
        items.append((gname, x))
        x += hmtx[gname][0]
    bp = BoundsPen(glyphs)
    for gname, gx in items:
        glyphs[gname].draw(TransformPen(bp, (1, 0, 0, -1, gx, 0)))
    x0, y0, x1, y1 = bp.bounds
    w = x1 - x0
    h = y1 - y0
    pad = 40
    paths = []
    for gname, gx in items:
        pen = SVGPathPen(glyphs, ntos=lambda v: ("%.1f" % v).rstrip("0").rstrip("."))
        glyphs[gname].draw(TransformPen(pen, (1, 0, 0, -1, gx, 0)))
        d = pen.getCommands()
        if d:
            paths.append(d)
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x:.1f} {y:.1f} {w:.1f} {h:.1f}" '
        'role="img" aria-label="Resonance logo">\n'
        '  <title>Resonance</title>\n'
        '  <g fill="{fill}" fill-rule="nonzero">\n'
        '{paths}\n'
        '  </g>\n'
        '</svg>\n'
    ).format(x=x0 - 0, y=y0, w=w, h=h, fill=GOLD,
             paths="\n".join('    <path d="%s"/>' % p for p in paths))
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(svg)
    return (w, h, pad)


def build_logo_png(out_path, w=1200, h=360):
    """Wide logo card on the site's dark background with the ring mark."""
    img = Image.new("RGB", (w, h), INK)
    d = ImageDraw.Draw(img)
    # Subtle dark gradient bands like the site hero.
    for y in range(h):
        t = y / float(h - 1)
        r = int(7 + 8 * t)
        g = int(13 + 8 * t)
        b = int(29 + 18 * t)
        d.line([(0, y), (w, y)], fill=(r, g, b))
    # Ring mark.
    cx, cy = 122, h // 2
    for rad, col, lw in ((62, GOLD, 9), (40, VIOLET, 9), (18, BLUE, 12)):
        d.ellipse([cx - rad, cy - rad, cx + rad, cy + rad], outline=col, width=lw)
    d.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], fill="#FFFFFF")
    d.ellipse([cx - 5, cy - 72, cx + 5, cy - 62], fill=GOLD)
    # Wordmark and subtitle in Barlow Condensed / Barlow.
    font_big = ImageFont.truetype(os.path.join(ROOT, "pack", "fonts", "BarlowCondensed-ExtraBold.ttf"), 156)
    font_small = ImageFont.truetype(os.path.join(ROOT, "pack", "fonts", "Barlow-SemiBold.ttf"), 30)
    d.text((224, 68), "RESONANCE", font=font_big, fill="#FFFFFF")
    d.text((230, 236), "COOPERATIVE SCI-FI DECK-BUILDER", font=font_small, fill=GOLD)
    img.save(out_path, "JPEG", quality=90, optimize=True)


# --------------------------------------------------------------------------- images
def fit_on_dark(src_path, out_path, size=(720, 1280), pad=28, quality=84):
    src = Image.open(src_path).convert("RGB")
    sw, sh = src.size
    max_w = size[0] - 2 * pad
    max_h = size[1] - 2 * pad
    scale = min(max_w / float(sw), max_h / float(sh))
    nw, nh = int(round(sw * scale)), int(round(sh * scale))
    src = src.resize((nw, nh), Image.LANCZOS)
    canvas = Image.new("RGB", size, INK)
    x = (size[0] - nw) // 2
    y = (size[1] - nh) // 2
    # Thin gold border and soft card look.
    d = ImageDraw.Draw(canvas)
    d.rectangle([x - 4, y - 4, x + nw + 3, y + nh + 3], outline=GOLD, width=3)
    canvas.paste(src, (x, y))
    canvas.save(out_path, "JPEG", quality=quality, optimize=True, progressive=True)


def build_images(assets_dir, tmp_dir):
    img_dir = os.path.join(assets_dir, "images")
    shot_dir = os.path.join(assets_dir, "screenshots")
    ensure_dir(img_dir)
    ensure_dir(shot_dir)
    ensure_dir(os.path.join(assets_dir, "logo"))

    # Web-size box art.
    shutil.copyfile(os.path.join(ROOT, "marketing", "resonance-square-1080x1080.jpg"),
                    os.path.join(img_dir, "box-art-1080x1080.jpg"))
    shutil.copyfile(os.path.join(PUBLIC, "resonance-og-1200x630.jpg"),
                    os.path.join(img_dir, "box-art-wide-1200x630.jpg"))

    # Board sheet: page 5 of the free First Signal demo (tiles and board sheet).
    pdf = pymupdf.open(os.path.join(PUBLIC, "Resonance_First_Signal_Starter_Pack.pdf"))
    page = pdf[4]
    pix = page.get_pixmap(dpi=150, alpha=False)
    sheet = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
    pdf.close()
    sheet.resize((1080, int(round(1080 * sheet.height / sheet.width))), Image.LANCZOS).save(
        os.path.join(img_dir, "board-sheet-1080x1528.jpg"), "JPEG", quality=85, optimize=True, progressive=True)
    sheet_path = os.path.join(tmp_dir, "board-sheet.jpg")
    sheet.save(sheet_path, "JPEG", quality=92)
    fit_on_dark(sheet_path, os.path.join(img_dir, "board-sheet-720x1280.jpg"))

    # Board turn diagram: the how-to-play poster, full frame and vertical card.
    poster = os.path.join(PUBLIC, "resonance-how-to-play-poster.jpg")
    pimg = Image.open(poster).convert("RGB")
    pimg.resize((1080, 608), Image.LANCZOS).save(
        os.path.join(img_dir, "board-turn-1080x608.jpg"), "JPEG", quality=85, optimize=True, progressive=True)
    fit_on_dark(poster, os.path.join(img_dir, "board-turn-720x1280.jpg"))

    # Three web-size screenshots.
    shots = (
        ("resonance-live-home-1080x1920.png", "screenshot-home-720x1280.jpg"),
        ("resonance-live-play-1080x1920.png", "screenshot-play-720x1280.jpg"),
        ("resonance-live-result-1080x1920.png", "screenshot-result-720x1280.jpg"),
    )
    for src, dst in shots:
        im = Image.open(os.path.join(ROOT, "marketing", src)).convert("RGB")
        im.resize((720, 1280), Image.LANCZOS).save(
            os.path.join(shot_dir, dst), "JPEG", quality=84, optimize=True, progressive=True)


# --------------------------------------------------------------------------- video
def build_video(out_path):
    try:
        import imageio_ffmpeg
        ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise SystemExit("ffmpeg not found: install imageio-ffmpeg in .venv")
    src = os.path.join(PUBLIC, "resonance-how-to-play-30s-1080p.mp4")
    ensure_dir(os.path.dirname(out_path))
    vf = (
        "[0:v]split=2[bgsrc][fgsrc];"
        "[bgsrc]scale=720:1280:force_original_aspect_ratio=increase,crop=720:1280,boxblur=24:2[bg];"
        "[fgsrc]scale=720:405:flags=lanczos[fg];"
        "[bg][fg]overlay=(W-w)/2:(H-h)/2,setsar=1,fps=30,format=yuv420p[v]"
    )
    cmd = [
        ffmpeg, "-y", "-hide_banner", "-loglevel", "error", "-i", src,
        "-filter_complex", vf, "-map", "[v]", "-an",
        "-c:v", "libx264", "-profile:v", "high", "-level", "4.0",
        "-preset", "veryfast", "-crf", "25", "-pix_fmt", "yuv420p",
        "-movflags", "+faststart", "-frames:v", "900", out_path,
    ]
    r = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if r.returncode != 0:
        raise SystemExit("ffmpeg failed: " + r.stderr.decode("utf-8", "replace"))


# --------------------------------------------------------------------------- press release PDF
def build_press_pdf(out_path):
    fonts_dir = os.path.join(ROOT, "pack", "fonts")
    reg = {
        "Barlow": "Barlow-Regular.ttf",
        "Barlow-Md": "Barlow-Medium.ttf",
        "Barlow-Sb": "Barlow-SemiBold.ttf",
        "Barlow-B": "Barlow-Bold.ttf",
        "BarlowC-X": "BarlowCondensed-ExtraBold.ttf",
    }
    for name, fn in reg.items():
        pdfmetrics.registerFont(RLTTFont(name, os.path.join(fonts_dir, fn)))
    pdfmetrics.registerFontFamily("Barlow", normal="Barlow", bold="Barlow-B",
                                  italic="Barlow", boldItalic="Barlow-B")
    pdfmetrics.registerFontFamily("Barlow-Md", normal="Barlow-Md", bold="Barlow-B",
                                  italic="Barlow-Md", boldItalic="Barlow-B")

    page_w, page_h = A4

    def on_page(c, doc, first=False):
        c.saveState()
        c.setFillColor(HexColor(PAPER))
        c.rect(0, 0, page_w, page_h, stroke=0, fill=1)
        if first:
            band_h = 56 * mm
            c.setFillColor(HexColor(INK))
            c.rect(0, page_h - band_h, page_w, band_h, stroke=0, fill=1)
            c.setFillColor(HexColor(BLUE))
            c.rect(0, page_h - band_h, 7 * mm, band_h, stroke=0, fill=1)
            c.setFillColor(HexColor(GOLD))
            c.setFont("BarlowC-X", 39)
            c.drawString(18 * mm, page_h - 20 * mm, "RESONANCE")
            c.setFont("Barlow-Sb", 8.5)
            c.setFillColor(HexColor("#C8D3E5"))
            c.drawString(18.6 * mm, page_h - 27.5 * mm, "COOPERATIVE SCI-FI DECK-BUILDER  ·  PRESS RELEASE")
            c.setFillColor(HexColor(GOLD))
            c.roundRect(page_w - 62 * mm, page_h - 24 * mm, 44 * mm, 9 * mm, 4.5 * mm, stroke=0, fill=1)
            c.setFillColor(HexColor(INK))
            c.setFont("Barlow-B", 8.5)
            c.drawCentredString(page_w - 40 * mm, page_h - 21 * mm, "20 DECEMBER 2026")
            c.setFillColor(HexColor("#FFFFFF"))
            c.setFont("Barlow-Md", 8.5)
            c.drawString(18.6 * mm, page_h - 38 * mm, "FOR IMMEDIATE RELEASE")
            c.setFillColor(HexColor("#B8C4DA"))
            c.setFont("Barlow", 8.5)
            c.drawString(18.6 * mm, page_h - 45 * mm, "Print-and-play game, out now in three packs. Free taster and demos.")
        else:
            band_h = 20 * mm
            c.setFillColor(HexColor(INK))
            c.rect(0, page_h - band_h, page_w, band_h, stroke=0, fill=1)
            c.setFillColor(HexColor(GOLD))
            c.setFont("BarlowC-X", 19)
            c.drawString(18 * mm, page_h - 13 * mm, "RESONANCE")
            c.setFillColor(HexColor("#B8C4DA"))
            c.setFont("Barlow-Md", 8.5)
            c.drawRightString(page_w - 18 * mm, page_h - 12.8 * mm, "PRESS RELEASE  ·  20 DECEMBER 2026")
        # Footer.
        c.setStrokeColor(HexColor(LINE))
        c.setLineWidth(0.6)
        c.line(18 * mm, 14 * mm, page_w - 18 * mm, 14 * mm)
        c.setFillColor(HexColor(MUTED))
        c.setFont("Barlow", 7.8)
        c.drawString(18 * mm, 9.5 * mm, "Contact: " + EMAIL + "  ·  " + SITE)
        c.drawRightString(page_w - 18 * mm, 9.5 * mm, "Page %d" % doc.page)
        c.restoreState()

    def first_page(c, doc):
        on_page(c, doc, True)

    def later_page(c, doc):
        on_page(c, doc, False)

    doc = BaseDocTemplate(
        out_path, pagesize=A4,
        leftMargin=18 * mm, rightMargin=18 * mm,
        topMargin=16 * mm, bottomMargin=18 * mm,
        title="Resonance press release: a cooperative sci-fi deck-builder you print at home",
        author="Resonance",
        subject="Press release for Resonance: three packs, free taster, launch kit and game shop wholesale terms.",
        keywords="Resonance, press release, print and play, deck-builder, launch kit",
    )
    first_frame = Frame(18 * mm, 18 * mm, page_w - 36 * mm, page_h - 56 * mm - 18 * mm,
                        id="first", leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
    later_frame = Frame(18 * mm, 18 * mm, page_w - 36 * mm, page_h - 20 * mm - 18 * mm,
                        id="later", leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
    doc.addPageTemplates([
        PageTemplate(id="first", frames=[first_frame], onPage=first_page),
        PageTemplate(id="later", frames=[later_frame], onPage=later_page),
    ])

    st_kicker = ParagraphStyle("kicker", fontName="Barlow-B", fontSize=8.2, leading=10,
                               textColor=HexColor(TEAL), spaceBefore=0, spaceAfter=3)
    st_h1 = ParagraphStyle("h1", fontName="Barlow-B", fontSize=20, leading=23,
                           textColor=HexColor(INK), spaceAfter=7)
    st_body = ParagraphStyle("body", fontName="Barlow", fontSize=9.3, leading=13.2,
                             textColor=HexColor("#263248"), spaceAfter=6, alignment=TA_LEFT)
    st_h2 = ParagraphStyle("h2", fontName="Barlow-B", fontSize=10.2, leading=12.5,
                           textColor=HexColor(INK), spaceBefore=9, spaceAfter=4)
    st_item = ParagraphStyle("item", fontName="Barlow", fontSize=9.1, leading=12.6,
                             textColor=HexColor("#263248"), spaceAfter=4, leftIndent=9,
                             bulletIndent=0)
    st_small = ParagraphStyle("small", fontName="Barlow", fontSize=8.1, leading=11,
                              textColor=HexColor(MUTED), spaceAfter=4)
    link = lambda url, label: '<link href="%s" color="#1B45A8"><u>%s</u></link>' % (url, label)

    story = [
        Spacer(1, 2),
        Paragraph("Resonance: a cooperative sci-fi deck-builder you print at home", st_h1),
        Paragraph(
            "Resonance is a cooperative sci-fi deck-builder for 1 to 4 players, sold as print-and-play "
            "PDFs in A4 and US Letter, Colour and Low-ink. Players tune Vesper Station, build Harmony and "
            "seal the Vault before the dissonance wave hits. There is no box and no shipping.", st_body),
        Paragraph("Three packs, out now (USD)", st_h2),
        Paragraph(
            "<b>CREW $9:</b> the complete base game. 90 card faces, 17-page rulebook (A4) or 18 (US Letter), "
            "4 crew boards, 4 tile sheets, tokens sheet, quick reference and a one-crew solo mode.", st_item),
        Paragraph(
            "<b>ARCHITECT $15:</b> everything in CREW, plus 24 blank card frames, 3 tile template sheets, "
            "6 editable SVG frames, 1 PNG card background and the 8-page Maker Guide (A4) or 9 (US Letter). "
            "It does not add new printed cards.", st_item),
        Paragraph(
            "<b>BROADCAST $25:</b> everything in ARCHITECT, plus the Deep Sky expansion (2 crews, "
            "18 station cards, 3 scenarios), the 5-page Designer's Notes and a group print licence for up to "
            "12 players and free library sessions. The Deep Sky scenarios are first drafts and have not been "
            "playtested at a table.", st_item),
        Paragraph("Free taster and demos", st_h2),
        Paragraph(
            "A free taster on one page gives the hook, one round of play and a worked four-card turn from "
            "the free First Signal demo. It comes in A4 and US Letter: " +
            link(SITE + "resonance-shop-taster.pdf", SITE + "resonance-shop-taster.pdf"), st_body),
        Paragraph(
            "Free demos also include a 60-second browser solo demo (" +
            link(SITE + "play.html", SITE + "play.html") + "), the 5-page First Signal demo (" +
            link(SITE + "Resonance_First_Signal_Starter_Pack.pdf", SITE + "Resonance_First_Signal_Starter_Pack.pdf") +
            "), a 6-page Deep Sky demo (" +
            link(SITE + "Resonance_DeepSky_Starter_Pack.pdf", SITE + "Resonance_DeepSky_Starter_Pack.pdf") +
            ") and a one-page 3-card sampler (" +
            link(SITE + "resonance-free-sampler.pdf", SITE + "resonance-free-sampler.pdf") + ").", st_body),
        Paragraph("Press and launch kit", st_h2),
        Paragraph(
            "The press and launch kit has this press release, an asset pack (box art, board images, logo, "
            "three screenshots, a 30-second vertical video and a one-paragraph description) and more links: " +
            link(LAUNCH_URL, LAUNCH_URL), st_body),
        Paragraph(
            "The review kit has a one-page fact sheet and three images: " +
            link(SITE + "review.html", SITE + "review.html"), st_body),
        Paragraph("For game shops", st_h2),
        Paragraph(
            "Game shops can stock Resonance through the Shops page: " +
            link(SITE + "shops.html", SITE + "shops.html") + ". Wholesale is 50% of listed retail on every "
            "tier: CREW $4.50, ARCHITECT $7.50 and BROADCAST $12.50 per copy. The minimum order is 10 copies, "
            "in any mix of tiers. Orders go by email to " + EMAIL + ". Each order includes a shop stock "
            "licence, print rights for in-store demo, a shelf talker, a counter taster and a licence note by "
            "email. Printed copies, shipping and online resale are not included. No income promise is made.", st_body),
        Paragraph("About Resonance", st_h2),
        Paragraph(
            "Resonance is designed by Dave. The live site, free demos and order details are at " +
            link(SITE, SITE) + ". A Gamefound campaign is planned and not open yet.", st_body),
        Spacer(1, 2),
        Paragraph("<b>Contact:</b> " + EMAIL, st_body),
    ]
    doc.build(story)


# --------------------------------------------------------------------------- asset pack
def copy_promo_files(assets_dir):
    promo_out = os.path.join(assets_dir, "promo")
    ensure_dir(promo_out)
    names = [
        "01-discord-with-link.md", "02-discord-no-link.md", "03-bluesky.md",
        "04-mastodon.md", "05-reddit-safe-comment.md", "06-print-and-play-forum-post.md",
    ]
    for n in names:
        shutil.copyfile(os.path.join(HERE, n), os.path.join(promo_out, n))
    shutil.copyfile(os.path.join(HERE, "press-release.txt"), os.path.join(assets_dir, "press-release.txt"))
    shutil.copyfile(os.path.join(OUT, "resonance-press-release.pdf"), os.path.join(assets_dir, "press-release.pdf"))
    shutil.copyfile(os.path.join(HERE, "asset-pack-description.txt"),
                    os.path.join(assets_dir, "description.txt"))


ASSET_README = """RESONANCE LAUNCH KIT ASSET PACK
Version 1.0, 20 December 2026
Live page: {launch}
Site: {site}

WHAT IS INSIDE
  description.txt             One-paragraph description of Resonance.
  images/box-art-1080x1080.jpg   Web-size box art, square.
  images/box-art-wide-1200x630.jpg  Web-size box art, wide link image.
  images/board-sheet-1080x1528.jpg  Board and tile sheet from the free First Signal demo.
  images/board-sheet-720x1280.jpg   The same sheet, vertical card for social posts.
  images/board-turn-1080x608.jpg    Turn diagram from the free how-to-play poster.
  images/board-turn-720x1280.jpg    Turn diagram, vertical card for social posts.
  logo/resonance-logo.svg     Wordmark logo, vector paths, gold on transparent.
  logo/resonance-logo-1200x360.jpg  Wide logo card on dark background.
  screenshots/screenshot-home-720x1280.jpg    Phone view of the home page.
  screenshots/screenshot-play-720x1280.jpg    Phone view of the free browser demo page.
  screenshots/screenshot-result-720x1280.jpg  Phone view of the demo result page.
  video/resonance-vertical-30s-720x1280.mp4   30-second vertical how-to-play video,
                            720x1280, H.264, no audio, captions on screen.
  press-release.pdf           Press release, A4.
  press-release.txt           Press release, plain text.
  promo/                      Ready-made posts for Discord (with link and no link),
                              Bluesky, Mastodon, Reddit and a BoardGameGeek forum post.
                              Each file names its place and the posting rule it follows.

FACTS TO KEEP TRUE
  Resonance is a cooperative sci-fi deck-builder for 1 to 4 players, 45 to 60 minutes
  (estimate), sold as print-and-play PDFs in A4 and US Letter, Colour and Low-ink.
  Packs in USD: CREW $9, ARCHITECT $15, BROADCAST $25.
  Free demos: 60-second browser demo, 5-page First Signal demo, 6-page Deep Sky demo
  and a free one-page counter taster.
  There is no box and no shipping. Do not promise income or sales.
  The Deep Sky scenarios are first drafts and have not been playtested at a table.
  The art is simple vector line work made in code. Balance numbers come from a computer
  simulation, not a large human playtest.

HOW TO USE
  You may use these images, video, logo and text to write about Resonance, link to
  the live page, or announce the game. Do not alter the images to add price tags,
  fake ratings, reviews or awards. Do not use them to promise income or sales.
  Credit "Resonance" and link to {site} where you can.

CONTACT
  {email}
"""


def build_zip(zip_path, assets_dir):
    readme = ASSET_README.format(launch=LAUNCH_URL, site=SITE, email=EMAIL)
    with open(os.path.join(assets_dir, "README.txt"), "w", encoding="utf-8") as f:
        f.write(readme)
    files = []
    for base, dirs, names in os.walk(assets_dir):
        dirs.sort()
        for n in sorted(names):
            full = os.path.join(base, n)
            files.append((full, os.path.relpath(full, assets_dir).replace(os.sep, "/")))
    ensure_dir(os.path.dirname(zip_path))
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for full, rel in files:
            z.write(full, "resonance-launch-kit/" + rel)
    return files


def main():
    ensure_dir(OUT)
    tmp = os.path.join(ROOT, "live", "qa", "launch-kit-2026-12-20", "build")
    ensure_dir(tmp)
    assets = os.path.join(tmp, "assets")
    if os.path.isdir(assets):
        shutil.rmtree(assets)
    ensure_dir(assets)

    # Press release plain text copy.
    shutil.copyfile(os.path.join(HERE, "press-release.txt"),
                    os.path.join(OUT, "resonance-press-release.txt"))
    # Press release PDF.
    pdf_path = os.path.join(OUT, "resonance-press-release.pdf")
    build_press_pdf(pdf_path)
    print("Built %s (%s bytes)" % (pdf_path, format(os.path.getsize(pdf_path), ",")))

    # Logo.
    logo_dir = os.path.join(assets, "logo")
    ensure_dir(logo_dir)
    build_logo_svg("RESONANCE", os.path.join(logo_dir, "resonance-logo.svg"))
    build_logo_png(os.path.join(logo_dir, "resonance-logo-1200x360.jpg"))

    # Images and screenshots.
    build_images(assets, tmp)

    # Vertical video.
    video_path = os.path.join(assets, "video", "resonance-vertical-30s-720x1280.mp4")
    build_video(video_path)
    print("Built %s (%s bytes)" % (video_path, format(os.path.getsize(video_path), ",")))

    # Promo texts and press release copies.
    copy_promo_files(assets)

    # ZIP.
    zip_path = os.path.join(OUT, "resonance-launch-kit.zip")
    files = build_zip(zip_path, assets)
    size = os.path.getsize(zip_path)
    print("Built %s (%s bytes, %d files)" % (zip_path, format(size, ","), len(files)))
    if size >= 25000000:
        raise SystemExit("Asset pack ZIP is too large: %d bytes" % size)


if __name__ == "__main__":
    main()
