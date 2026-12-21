#!/usr/bin/env python3
"""
Resonance - free Starter Pack (First Light).

Builds four free files (byte-identical copies in public/ and downloads/):
  public/resonance-starter-pack.pdf               (A4, 4 pages)
  public/resonance-starter-pack-letter.pdf        (US Letter, 4 pages)
  public/resonance-starter-rules-summary.pdf      (A4, 1 page)
  public/resonance-starter-rules-summary-letter.pdf (US Letter, 1 page)

The Starter Pack adds 6 extra station cards (SP-S01 to SP-S06), a 5-minute
solo teaching mission called First Light, and the one-page rules summary.
Every card uses only the free First Signal demo rules: Signal, Harmony, Draw
and Resonance by band. No paid tier content is needed or included.
No em dash or en dash in any text. Free tools only: Python 3 + ReportLab.
Run:  .venv/bin/python pack/build_starter_pack.py
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
if HERE not in sys.path:
    sys.path.insert(0, HERE)

from reportlab.pdfgen import canvas as rl_canvas
from reportlab.lib.units import mm
from reportlab.lib.enums import TA_CENTER
from reportlab.pdfbase import pdfmetrics
from reportlab.platypus import Paragraph

import build_pack as SP
import base_art

X, Y = SP.X, SP.Y
H = SP.H
INK = SP.INK
PAPER = SP.PAPER
PAPER_TINT = SP.PAPER_TINT
LINE_SOFT = SP.LINE_SOFT
MUTED = SP.MUTED
TEAL = SP.TEAL
TEAL_D = SP.TEAL_D
TEAL_L = SP.TEAL_L
GOLD = SP.GOLD
GOLD_D = SP.GOLD_D
GOLD_L = SP.GOLD_L
VIOLET = SP.VIOLET
CORAL = SP.CORAL
WHITE = H("#FFFFFF")
CODEX = H("#25334B")

PAGE_W, PAGE_H = SP.PAGE_W, SP.PAGE_H
LETTER_W, LETTER_H = SP.LETTER_W, SP.LETTER_H

LIVE_TEXT = "beli7393.github.io/resonance-play"

PUBLIC = os.path.join(ROOT, "public")
DOWNLOADS = os.path.join(ROOT, "downloads")
OUT_PACK_A4 = "resonance-starter-pack.pdf"
OUT_PACK_LETTER = "resonance-starter-pack-letter.pdf"
OUT_SUM_A4 = "resonance-starter-rules-summary.pdf"
OUT_SUM_LETTER = "resonance-starter-rules-summary-letter.pdf"

TOTAL_PACK_PAGES = 4
STARTER_PACK_CARDS = 6

# 6 extra station cards. Only free First Signal demo mechanics are used:
# Signal, Harmony, Draw and the band Resonance rule. No Chain, no crew powers.
STARTER_CARDS = [
    dict(id="SP-S01", name="Spark Relay", band="L", cost=3, art="coil",
         effect=SP.SIG("+1 Signal.") + " " + SP.DRW("Draw 1 card."),
         flavor="A small spark keeps the signal moving."),
    dict(id="SP-S02", name="Tide Bell", band="L", cost=4, art="ripple",
         effect=SP.SIG("+1 Signal.") + " " + SP.HAR("+1 Harmony.") + " " + SP.DRW("Draw 1 card."),
         flavor="One low note rolls in with the tide."),
    dict(id="SP-S03", name="Mellow Hum", band="M", cost=2, art="note",
         effect=SP.HAR("+1 Harmony."),
         flavor="A quiet mid note steadies the room."),
    dict(id="SP-S04", name="Still Pool", band="M", cost=4, art="calm",
         effect=SP.HAR("+1 Harmony.") + " " + SP.DRW("Draw 2 cards."),
         flavor="Let the water settle. See what surfaces."),
    dict(id="SP-S05", name="Thin Wire", band="H", cost=3, art="wire",
         effect=SP.HAR("+1 Harmony.") + " " + SP.DRW("Draw 1 card."),
         flavor="A single high line, pulled tight."),
    dict(id="SP-S06", name="Glass Bell", band="H", cost=4, art="bell",
         effect=SP.HAR("+3 Harmony."),
         flavor="One clean strike. Three bright echoes."),
]

ART = dict(SP.ART)
ART.update(base_art.NEW)

BODY = SP.pstyle("sp_body", "Barlow", 8.7, 11.4, CODEX)
BODY_C = SP.pstyle("sp_body_c", "Barlow", 8.3, 10.8, CODEX, TA_CENTER)
SMALL = SP.pstyle("sp_small", "Barlow", 7.9, 10.2, H("#3A4860"))
SMALL_C = SP.pstyle("sp_small_c", "Barlow", 7.4, 9.6, H("#4A5870"), TA_CENTER)
STEP = SP.pstyle("sp_step", "Barlow", 8.4, 11.0, CODEX)
TINY = SP.pstyle("sp_tiny", "Barlow", 7.1, 9.1, H("#4A5870"))
LEAD = SP.pstyle("sp_lead", "Barlow", 9.0, 11.8, CODEX)


# --------------------------------------------------------------------------- helpers
def page_bg(c, w=PAGE_W, h=PAGE_H):
    c.setFillColor(PAPER)
    c.rect(0, 0, w * mm, h * mm, stroke=0, fill=1)


def rule(c, x0, y, x1, color=LINE_SOFT, lw=0.6):
    c.saveState()
    c.setStrokeColor(color)
    c.setLineWidth(lw)
    c.line(X(x0), Y(y), X(x1), Y(y))
    c.restoreState()


def para_mm(c, html, style, x, ytop, w):
    return SP.para(c, html, style, X(x), Y(ytop), w * mm) / mm


def pheight(c, html, style, w):
    p = Paragraph(html, style)
    _, h = p.wrapOn(c, w * mm, 1000)
    return h / mm


def rounded_box(c, x, y, w, h, fill=WHITE, stroke=INK, lw=1.4, r=2.6):
    c.saveState()
    if fill is not None:
        c.setFillColor(fill)
    if stroke is not None:
        c.setStrokeColor(stroke)
    c.setLineWidth(lw)
    c.roundRect(X(x), Y(y), w * mm, h * mm, r * mm,
                stroke=1 if stroke is not None else 0,
                fill=1 if fill is not None else 0)
    c.restoreState()


def shadow_box(c, x, y, w, h, accent, fill=WHITE, stroke=INK, lw=1.4, r=2.6, off=2.4):
    c.saveState()
    c.setFillColor(accent)
    c.roundRect(X(x + off), Y(y - off), w * mm, h * mm, r * mm, stroke=0, fill=1)
    c.restoreState()
    rounded_box(c, x, y, w, h, fill=fill, stroke=stroke, lw=lw, r=r)


def section_head(c, x, ytop, w, text, accent=TEAL, size=10.6):
    c.saveState()
    c.setFillColor(accent)
    c.rect(X(x), Y(ytop - 3.1), 2.3 * mm, 2.3 * mm, stroke=0, fill=1)
    c.restoreState()
    SP.tracked(c, X(x + 3.8), Y(ytop - 2.3), text, "BarlowC-B", size, INK, 1.05)
    rule(c, x, ytop - 4.8, x + w, LINE_SOFT, 0.55)
    return ytop - 7.2


def number_disc(c, x, ycenter, n, accent=TEAL, r=2.1, fs=7.3):
    c.saveState()
    c.setFillColor(accent)
    c.circle(X(x), Y(ycenter), r * mm, stroke=0, fill=1)
    c.setFillColor(WHITE)
    c.setFont("Barlow-B", fs)
    c.drawCentredString(X(x), Y(ycenter) - fs * 0.34, str(n))
    c.restoreState()


def numbered_item(c, x, ytop, w, num, html, style=STEP, accent=TEAL, gap=6.6):
    number_disc(c, x + 2.3, ytop - 2.0, num, accent)
    h = para_mm(c, html, style, x + gap, ytop, w - gap)
    return ytop - h


def bullet_item(c, x, ytop, w, html, style=SMALL, accent=TEAL, gap=4.1):
    c.saveState()
    c.setFillColor(accent)
    c.circle(X(x + 1.2), Y(ytop) - 1.4 * mm, 0.58 * mm, stroke=0, fill=1)
    c.restoreState()
    h = para_mm(c, html, style, x + gap, ytop, w - gap)
    return ytop - h


def stars(c, pts):
    for sx, sy, rr in pts:
        c.setFillColor(H("#5F7CA6"))
        c.circle(X(sx), Y(sy), rr * mm, stroke=0, fill=1)


def rings(c, ex, ey, radii=(17.0, 12.0, 7.0), alpha=None):
    cols = (SP.mix(INK, TEAL_L, 0.55), GOLD_L, TEAL_L)
    for rad, col in zip(radii, cols):
        c.saveState()
        c.setStrokeColor(col)
        c.setLineWidth(0.8)
        c.circle(X(ex), Y(ey), rad * mm, stroke=1, fill=0)
        c.restoreState()
    import math
    for ang, col, rr in ((90, GOLD_L, 1.05), (210, TEAL_L, 1.05), (330, WHITE, 0.95)):
        a = math.radians(ang)
        c.setFillColor(col)
        c.circle(X(ex + radii[1] * math.cos(a)), Y(ey + radii[1] * math.sin(a)), rr * mm, stroke=0, fill=1)
    c.setFillColor(WHITE)
    c.circle(X(ex), Y(ey), 1.35 * mm, stroke=0, fill=1)


def footer(c, page_label, paper_label, right_text=None, y_rule=15.0, y_text=9.2):
    rule(c, 12, y_rule, 198, LINE_SOFT, 0.55)
    SP.tracked(c, X(12), Y(y_text),
               f"{page_label}  ·  PRINT AT 100% ON {paper_label}  ·  CARD 63 \u00d7 88 MM",
               "Barlow-Sb", 5.8, MUTED, 0.95)
    SP.tracked(c, X(198), Y(y_text), right_text or f"STARTER PACK  ·  {LIVE_TEXT}",
               "Barlow-Sb", 5.8, MUTED, 0.95, align="r")


def header_band(c, band_bottom, label, title, subtitle, pill=None, ring_pos=(176.5, 257.0)):
    c.setFillColor(INK)
    c.rect(0, Y(band_bottom), PAGE_W * mm, (PAGE_H - band_bottom) * mm, stroke=0, fill=1)
    stars(c, ((118, 287, 0.42), (131, 276, 0.3), (142, 290, 0.36), (126, 262, 0.3),
              (147, 268, 0.27), (112, 273, 0.25), (203, 291, 0.33), (8, 233, 0.3),
              (64, 230.5, 0.26), (152, 285, 0.24)))
    rings(c, ring_pos[0], ring_pos[1])
    SP.tracked(c, X(13.5), Y(283.0), label, "Barlow-B", 7.0, TEAL_L, 1.55)
    SP.tracked(c, X(12.4), Y(265.0), title, "BarlowC-X", 35.5, WHITE, 2.2)
    SP.tracked(c, X(14.0), Y(254.5), subtitle, "Barlow-Md", 9.6, GOLD_L, 0.3)
    if pill:
        text, px, py, pw = pill
        c.saveState()
        c.setStrokeColor(SP.mix(INK, WHITE, 0.45))
        c.setLineWidth(0.75)
        c.roundRect(X(px), Y(py), pw * mm, 7.2 * mm, 3.6 * mm, stroke=1, fill=0)
        c.restoreState()
        SP.tracked(c, X(px + pw / 2.0), Y(py + 2.55), text, "Barlow-B", 6.6, WHITE, 1.45, align="c")
    pts = SP.sine(0, PAGE_W, band_bottom + 2.8, 1.45, 9.0, 0.4, n=260)
    SP.poly(c, [(X(x), Y(y)) for x, y in pts], SP.mix(INK, TEAL_L, 0.5), 0.7, cap=0)


# --------------------------------------------------------------------------- card sheet
def draw_starter_card(c, bx, by, card):
    band = SP.BAND[card["band"]]
    c.saveState()
    c.setFillColor(PAPER)
    c.rect(bx, by, SP.CW * mm, SP.CH * mm, stroke=0, fill=1)

    c.setFillColor(band)
    c.rect(bx, by + (SP.CH - 17) * mm, SP.CW * mm, 17 * mm, stroke=0, fill=1)
    c.setFillColor(SP.mix(band, INK, 0.22))
    c.rect(bx, by + (SP.CH - 17.7) * mm, SP.CW * mm, 0.7 * mm, stroke=0, fill=1)

    SP.tracked(c, bx + 4.3 * mm, by + (SP.CH - 7.0) * mm, card["name"], "BarlowC-B", 14.2, WHITE, 0.25)
    SP.tracked(c, bx + 4.4 * mm, by + (SP.CH - 12.6) * mm, SP.BAND_NAME[card["band"]], "Barlow-Sb", 6.1,
               SP.mix(WHITE, band, 0.14), 1.25)

    ccx, ccy, cr = bx + 54.3 * mm, by + (SP.CH - 8.7) * mm, 4.75 * mm
    c.setFillColor(INK)
    c.circle(ccx, ccy, cr, stroke=0, fill=1)
    c.setStrokeColor(SP.mix(WHITE, band, 0.10))
    c.setLineWidth(0.8)
    c.circle(ccx, ccy, cr, stroke=1, fill=0)
    num = str(card["cost"])
    tw = pdfmetrics.stringWidth(num, "BarlowC-X", 15.5)
    c.setFillColor(WHITE)
    c.setFont("BarlowC-X", 15.5)
    c.drawString(ccx - tw / 2.0, ccy - 2.15 * mm, num)

    ax, ay, aw, ah = bx + 4 * mm, by + 45 * mm, 55 * mm, 24 * mm
    panel = SP.mix(PAPER, band, 0.11)
    c.setFillColor(panel)
    c.roundRect(ax, ay, aw, ah, 1.4 * mm, stroke=0, fill=1)
    SP._clip_rect(c, ax, ay, 55, 24)
    ART[card["art"]](c, ax, ay, band, panel)
    c.restoreState()
    c.saveState()
    c.setStrokeColor(SP.mix(panel, band, 0.38))
    c.setLineWidth(0.6)
    c.roundRect(ax, ay, aw, ah, 1.4 * mm, stroke=1, fill=0)
    c.restoreState()

    p = Paragraph(card["effect"], SP.ST_EFFECT)
    _, ph = p.wrapOn(c, 55 * mm, 1000)
    zone_b, zone_t = 22.0, 42.5
    top_mm = zone_t - max((zone_t - zone_b - ph / mm) / 2.0, 0.0)
    p.drawOn(c, bx + 4 * mm, by + top_mm * mm - ph)

    SP.poly(c, [(bx + 17 * mm, by + 20.6 * mm), (bx + 46 * mm, by + 20.6 * mm)],
            SP.mix(PAPER, band, 0.35), 0.55, cap=0)
    SP.para(c, card["flavor"], SP.ST_FLAVOR, bx + 5 * mm, by + 19.1 * mm, 53 * mm)

    SP.tracked(c, bx + 4.3 * mm, by + 6.1 * mm, "STARTER PACK  ·  " + card["id"], "Barlow-Sb", 5.4,
               MUTED, 0.55)
    active = {"L": 0, "M": 1, "H": 2}[card["band"]]
    for i in range(3):
        col = band if i == active else H("#DED5C2")
        c.setFillColor(col)
        c.circle(bx + (51.9 + i * 2.45) * mm, by + 6.4 * mm, 0.78 * mm, stroke=0, fill=1)
    c.restoreState()


def cards_sheet(c, pw, ph, paper_label, page_no=TOTAL_PACK_PAGES):
    c.setPageSize((pw * mm, ph * mm))
    page_bg(c, pw, ph)
    cols, rows, gut = 3, 2, 5.6
    grid_w = cols * SP.CW + (cols - 1) * gut
    grid_h = rows * SP.CH + (rows - 1) * gut
    gx = (pw - grid_w) / 2.0
    gy = (ph - grid_h) / 2.0 - 3.0
    grid_r = gx + grid_w
    # header
    SP.tracked(c, X(gx), Y(ph - 9.0), "RESONANCE  ·  STARTER PACK", "Barlow-B", 7.6, INK, 1.65)
    SP.tracked(c, X(grid_r), Y(ph - 9.0), "6 EXTRA CARDS  ·  SP-S01 TO SP-S06", "Barlow-Sb", 7.0, MUTED, 1.2, align="r")
    SP.tracked(c, X(gx), Y(ph - 17.5),
               "CUT THESE 6 CARDS  ·  ADD THEM TO THE 9 FREE FIRST SIGNAL STATION CARDS  ·  SHUFFLE ALL 15",
               "Barlow-B", 6.7, TEAL_D, 1.05)
    rule(c, gx, ph - 21.3, grid_r, LINE_SOFT, 0.55)
    # cards
    assert len(STARTER_CARDS) == STARTER_PACK_CARDS
    for i, card in enumerate(STARTER_CARDS):
        col = i % cols
        row = i // cols
        cx = gx + col * (SP.CW + gut)
        cy = gy + (rows - 1 - row) * (SP.CH + gut)
        draw_starter_card(c, X(cx), Y(cy), card)
        SP.crop_marks(c, cx, cy, SP.CW, SP.CH, off=0.85, ln=2.1, col=H("#56647A"), lw=0.4)
    # footer
    rule(c, gx, 13.2, grid_r, LINE_SOFT, 0.55)
    SP.tracked(c, X(gx), Y(8.0),
               f"PAGE {page_no} OF {TOTAL_PACK_PAGES}  ·  PRINT AT 100% ON {paper_label}  ·  CARD 63 \u00d7 88 MM  ·  CUT ALONG THE CROP MARKS",
               "Barlow-Sb", 5.7, MUTED, 0.85)
    SP.tracked(c, X(grid_r), Y(8.0), LIVE_TEXT, "Barlow-Sb", 5.7, MUTED, 0.85, align="r")


# --------------------------------------------------------------------------- page 1: cover
def cover_page(c, paper_label="A4"):
    page_bg(c)
    header_band(c, 208.0,
                "COOPERATIVE DECK-BUILDING  ·  1 PLAYER  ·  ABOUT 5 MINUTES  ·  FREE",
                "STARTER PACK", "FIRST LIGHT",
                pill=None, ring_pos=(176.0, 255.0))
    # three feature pills in the header
    pills = (("6 EXTRA CARDS", 14.0, 35.0), ("5-MINUTE SOLO MISSION", 52.0, 56.0),
             ("1-PAGE RULES SUMMARY", 111.0, 54.0))
    for text, px, pw in pills:
        c.saveState()
        c.setStrokeColor(SP.mix(INK, WHITE, 0.48))
        c.setLineWidth(0.7)
        c.roundRect(X(px), Y(219.5), pw * mm, 6.8 * mm, 3.4 * mm, stroke=1, fill=0)
        c.restoreState()
        SP.tracked(c, X(px + pw / 2.0), Y(221.8), text, "Barlow-B", 6.0, WHITE, 1.15, align="c")

    # what this pack adds (left column)
    x, w = 12.0, 108.0
    y = section_head(c, x, 198.0, w, "WHAT THIS PACK ADDS")
    items = [
        ("SIX EXTRA STATION CARDS (SP-S01 TO SP-S06).",
         " Cut them out from page 2 and shuffle them into the 9 free First Signal station cards. "
         "They use only the rules you already have."),
        ("SOLO TEACHING MISSION: FIRST LIGHT.",
         " One player, one crew, about 5 minutes. Five rounds, 18 Harmony to win, plus a worked first turn "
         "and a round log on page 3."),
        ("ONE-PAGE RULES SUMMARY.",
         " Every rule for the free First Signal demo and the Starter Pack on one sheet. It is page 4 and "
         "a separate download."),
    ]
    for i, (lead, body) in enumerate(items, start=1):
        accent = (TEAL, GOLD, VIOLET)[i - 1]
        number_disc(c, x + 2.4, y - 2.1, i, accent, r=2.2, fs=7.6)
        html = f"<b>{lead}</b>{body}"
        h = para_mm(c, html, LEAD, x + 6.8, y, w - 6.8)
        y -= h + 4.6

    # what you need (right column)
    bx, bw = 126.0, 72.0
    bh = 65.0
    by = 198.0 - bh
    shadow_box(c, bx, by, bw, bh, GOLD, fill=WHITE, stroke=INK, lw=1.5, r=2.8, off=2.6)
    SP.tracked(c, X(bx + 4.2), Y(192.6), "WHAT YOU NEED", "BarlowC-B", 10.2, INK, 1.05)
    rule(c, bx + 4.2, 189.6, bx + bw - 4.2, LINE_SOFT, 0.5)
    needs = (
        "Free First Signal demo (rules, cards and tiles)",
        "The 6 extra cards, cut from page 2",
        "One crew deck: 4 Pulse and 4 Tune",
        "2 markers (coins or a pencil)",
        "Scissors and a pencil",
    )
    ny = 185.4
    for item in needs:
        ny = bullet_item(c, bx + 4.6, ny, bw - 8.8, item, SMALL, accent=TEAL, gap=3.8) - 1.1
    rounded_box(c, bx + 4.0, by + 4.0, bw - 8.0, 14.6, fill=H("#FBF0D6"), stroke=H("#E0B257"), lw=0.7, r=1.8)
    para_mm(c, "<b>NO PAID TIERS NEEDED.</b> Only free First Signal demo rules and cards are used.",
            SMALL, bx + 6.4, by + 15.7, bw - 12.8)

    # start here panel
    px0, px1 = 12.0, 198.0
    ptop, pbot = 128.0, 39.0
    rounded_box(c, px0, pbot, px1 - px0, ptop - pbot, fill=PAPER_TINT, stroke=LINE_SOFT, lw=0.8, r=3.2)
    SP.tracked(c, X(px0 + 5.0), Y(ptop - 7.6), "START HERE", "BarlowC-X", 13.5, INK, 1.65)
    SP.tracked(c, X(px1 - 5.0), Y(ptop - 7.2), "NEW TO RESONANCE? FOLLOW THESE FOUR STEPS.",
               "Barlow-Sb", 6.4, TEAL_D, 1.1, align="r")
    rule(c, px0 + 5.0, ptop - 10.2, px1 - 5.0, LINE_SOFT, 0.55)

    steps = (
        ("RULES SUMMARY", TEAL, "Rules PDF  ·  page 4",
         "Read the one-page rules summary. It is page 4, or the separate rules summary PDF."),
        ("THE 6 CARDS", GOLD, "Cut out  ·  SP-S01 to SP-S06",
         "Print page 2 at 100% and cut out the 6 extra cards. Add them to the free First Signal station deck."),
        ("FIRST LIGHT", VIOLET, "Solo  ·  5 minutes",
         "Play First Light on page 3. One crew, 5 rounds, 18 Harmony to win. About 5 minutes."),
        ("NEXT", CORAL, "Free taster  ·  paid tiers",
         "Try the free taster and the free First Signal demo. Paid tiers are on the Shops page."),
    )
    inner_l, inner_r = px0 + 5.0, px1 - 5.0
    gap = 5.4
    bwid = (inner_r - inner_l - gap * 3) / 4.0
    btop, bbot = ptop - 15.0, pbot + 5.0
    for i, (kick, accent, tag, text) in enumerate(steps):
        bx = inner_l + i * (bwid + gap)
        # shadow, white card
        c.saveState()
        c.setFillColor(accent)
        c.roundRect(X(bx + 1.9), Y(bbot - 1.9), bwid * mm, (btop - bbot) * mm, 2.4 * mm, stroke=0, fill=1)
        c.restoreState()
        rounded_box(c, bx, bbot, bwid, btop - bbot, fill=WHITE, stroke=INK, lw=1.25, r=2.4)
        number_disc(c, bx + 6.5, btop - 7.5, i + 1, accent, r=3.4, fs=10.5)
        SP.tracked(c, X(bx + 11.4), Y(btop - 8.8), kick, "BarlowC-B", 9.3, INK, 0.8)
        para_mm(c, text, SMALL, bx + 3.4, btop - 15.6, bwid - 6.8)
        # small bottom tag to anchor the card
        rule(c, bx + 3.4, bbot + 7.6, bx + bwid - 3.4, LINE_SOFT, 0.45)
        SP.tracked(c, X(bx + 3.4), Y(bbot + 4.0), tag.upper(), "Barlow-B", 5.5, accent, 0.8)
        if i < 3:
            SP.chevron(c, X(bx + bwid + gap / 2.0 - 0.6), Y((btop + bbot) / 2.0), 1.35, MUTED)

    # footer
    rule(c, 12, 14.2, 198, LINE_SOFT, 0.55)
    cover_foot = (f"PAGE 1 OF {TOTAL_PACK_PAGES}  ·  PRINT AT 100% ON A4  ·  US LETTER: USE THE LETTER FILE"
                  if paper_label == "A4" else f"PAGE 1 OF {TOTAL_PACK_PAGES}  ·  PRINT AT 100% ON US LETTER")
    SP.tracked(c, X(12), Y(8.9), cover_foot,
               "Barlow-Sb", 5.8, MUTED, 0.95)
    SP.tracked(c, X(198), Y(8.9), f"FREE STARTER PACK  ·  {LIVE_TEXT}", "Barlow-Sb", 5.8, MUTED, 0.95, align="r")


# --------------------------------------------------------------------------- page 3: mission
def mission_page(c, paper_label="A4"):
    page_bg(c)
    c.setFillColor(INK)
    band_bottom = 247.0
    c.rect(0, Y(band_bottom), PAGE_W * mm, (PAGE_H - band_bottom) * mm, stroke=0, fill=1)
    stars(c, ((118, 288, 0.4), (131, 278, 0.28), (140, 291, 0.34), (126, 265, 0.27),
              (146, 271, 0.24), (109, 274, 0.24), (203, 291, 0.33), (64, 231, 0.25)))
    rings(c, 177.0, 273.0, radii=(17.0, 12.0, 7.0))
    # big goal number over a clean pill on the right
    SP.tracked(c, X(13.5), Y(282.5), "RESONANCE  ·  STARTER PACK  ·  SOLO TEACHING MISSION",
               "Barlow-B", 7.0, TEAL_L, 1.45)
    SP.tracked(c, X(12.4), Y(265.2), "FIRST LIGHT", "BarlowC-X", 32.0, WHITE, 2.1)
    SP.tracked(c, X(13.8), Y(254.5), "One player. One crew. About 5 minutes.",
               "Barlow-Md", 9.6, GOLD_L, 0.25)

    # right goal stat card
    rounded_box(c, 148.0, 253.0, 46.0, 26.0, fill=SP.INK_2,
                stroke=SP.mix(INK, WHITE, 0.35), lw=0.75, r=2.4)
    c.setFillColor(WHITE)
    c.setFont("BarlowC-X", 21.0)
    c.drawCentredString(X(171.0), Y(271.0), "18")
    SP.tracked(c, X(171.0), Y(264.7), "HARMONY TO WIN", "Barlow-B", 5.9, GOLD_L, 1.15, align="c")
    SP.tracked(c, X(171.0), Y(258.0), "5 ROUNDS  ·  DISSONANCE 5", "Barlow-Sb", 5.4, H("#C8D3E5"), 0.8, align="c")

    pts = SP.sine(0, PAGE_W, band_bottom + 2.8, 1.45, 9.0, 0.4, n=260)
    SP.poly(c, [(X(x), Y(y)) for x, y in pts], SP.mix(INK, TEAL_L, 0.5), 0.7, cap=0)

    # left column
    lx, lw = 12.0, 90.0
    y = section_head(c, lx, 237.5, lw, "SETUP")
    setup = (
        "Use the 9 station cards from the free First Signal demo. Shuffle in the 6 Starter Pack cards, for 15 station cards total.",
        "Shuffle the 15 station cards. Turn over 3 into the 3 Array slots. Keep the rest face down as the station deck.",
        "Take one crew deck: 4 Pulse and 4 Tune. Shuffle it and draw 4 cards. You play one crew.",
        "Put a marker on 0 Harmony and 0 Dissonance. Keep a pencil for the round log.",
    )
    for i, text in enumerate(setup, start=1):
        y = numbered_item(c, lx, y, lw, i, text, BODY) - 2.5

    y -= 0.8
    y = section_head(c, lx, y, lw, "HOW TO WIN", accent=GOLD)
    win_html = ("Reach <b>18 Harmony</b> to win. You have <b>5 rounds</b>. At the end of each round "
                "Dissonance goes up 1. If Dissonance reaches 5, the wave hits and you lose. "
                "<b>Dampener Field</b> moves Dissonance back 1 and buys you more time.")
    wh = pheight(c, win_html, BODY, lw - 7.2)
    box_h = wh + 8.6
    rounded_box(c, lx, y - box_h, lw, box_h, fill=H("#FBF0D6"), stroke=H("#E0B257"), lw=0.75, r=2.0)
    para_mm(c, win_html, BODY, lx + 3.6, y - 4.1, lw - 7.2)
    y -= box_h + 5.0

    y = section_head(c, lx, y, lw, "YOUR TURN")
    turn = (
        "Play any cards you want, one at a time. Do what each card says. If you play a second card of the same band this turn, gain <b>+1 Harmony</b> (Resonance).",
        "Spend Signal at any time to buy face-up Array cards. Pay the cost, put the card in your discard, and refill the slot from the station deck.",
        "End your turn: discard your hand and played cards. Draw 4 new cards. Unspent Signal is lost.",
        "End the round: move Dissonance up 1, then start the next round.",
    )
    for i, text in enumerate(turn, start=1):
        y = numbered_item(c, lx, y, lw, i, text, BODY, accent=SP.BAND["M"]) - 2.2

    # after the mission callout directly under the left column
    after_top = y - 3.0
    after_h = 25.5
    rounded_box(c, lx, after_top - after_h, lw, after_h, fill=WHITE, stroke=INK, lw=1.1, r=2.2)
    SP.tracked(c, X(lx + 4.0), Y(after_top - 5.4), "AFTER THE MISSION", "BarlowC-B", 8.8, VIOLET, 1.0)
    para_mm(c, "Win or lose, you have now played the free First Signal demo. Next, try the free taster. "
               "Then use the full First Signal demo for games with up to 4 players. Paid tiers are on the Shops page.",
            SMALL, lx + 4.0, after_top - 9.0, lw - 8.0)

    # right column
    rx, rw = 108.0, 90.0
    y = section_head(c, rx, 237.5, rw, "FIRST TURN EXAMPLE", accent=SP.BAND["L"])
    example = (
        "Say your first hand is 2 Pulse (Low) and 2 Tune (High). Play them in this order:",
    )
    ex_rows = (
        ("Pulse (Low):", " +1 Signal."),
        ("Second Pulse (Low):", " +1 Signal and +1 Resonance Harmony."),
        ("Tune (High):", " +1 Harmony."),
        ("Second Tune (High):", " +1 Harmony and +1 Resonance Harmony."),
    )
    # measure box
    ex_h = 5.0 + pheight(c, example[0], SMALL, rw - 8.2) + 2.0
    for lead, rest in ex_rows:
        ex_h += 4.25
    ex_h += 9.0 + pheight(c, "<b>With 2 Signal you may buy a 2-cost Array card.</b> Bought cards go to your discard and refill the slot.", TINY, rw - 8.2) + 4.0
    rounded_box(c, rx, y - ex_h, rw, ex_h, fill=WHITE, stroke=SP.mix(PAPER, SP.BAND["L"], 0.45), lw=1.0, r=2.2)
    ey = y - 4.2
    ey -= para_mm(c, example[0], SMALL, rx + 4.1, ey, rw - 8.2) + 1.5
    for lead, rest in ex_rows:
        c.saveState()
        c.setFillColor(SP.BAND["L"])
        c.circle(X(rx + 5.3), Y(ey) - 1.35 * mm, 0.55 * mm, stroke=0, fill=1)
        c.restoreState()
        para_mm(c, f"<b>{lead}</b>{rest}", SMALL, rx + 8.0, ey, rw - 12.0)
        ey -= 4.25
    # total bar
    c.saveState()
    c.setFillColor(H("#EAF1FF"))
    c.roundRect(X(rx + 3.6), Y(ey - 6.2), (rw - 7.2) * mm, 6.2 * mm, 1.3 * mm, stroke=0, fill=1)
    c.restoreState()
    SP.tracked(c, X(rx + 6.2), Y(ey - 4.45), "TURN TOTAL: 2 SIGNAL, 4 HARMONY", "Barlow-B", 7.0,
               SP.mix(SP.BAND["L"], INK, 0.35), 0.85)
    ey -= 8.6
    para_mm(c, "<b>With 2 Signal you may buy a 2-cost Array card.</b> Bought cards go to your discard and refill the slot.",
            TINY, rx + 4.1, ey, rw - 8.2)
    y = y - ex_h - 5.0

    y = section_head(c, rx, y, rw, "ROUND LOG", accent=VIOLET)
    # table
    col_w = (21.0, 39.0, 30.0)
    row_h = 6.3
    tx = rx
    ty = y
    total_w = sum(col_w)
    # header
    c.saveState()
    c.setFillColor(INK)
    c.roundRect(X(tx), Y(ty - row_h), total_w * mm, row_h * mm, 1.0 * mm, stroke=0, fill=1)
    c.restoreState()
    heads = ("ROUND", "HARMONY", "DISSONANCE")
    cx = tx
    for cw, head in zip(col_w, heads):
        SP.tracked(c, X(cx + cw / 2.0), Y(ty - 4.15), head, "Barlow-B", 5.8, WHITE, 0.8, align="c")
        cx += cw
    ty -= row_h
    for r in range(1, 6):
        c.saveState()
        c.setFillColor(WHITE if r % 2 else PAPER_TINT)
        c.setStrokeColor(LINE_SOFT)
        c.setLineWidth(0.45)
        c.rect(X(tx), Y(ty - row_h), total_w * mm, row_h * mm, stroke=1, fill=1)
        c.restoreState()
        # dividers
        c.saveState()
        c.setStrokeColor(LINE_SOFT)
        c.setLineWidth(0.45)
        for dv in (tx + col_w[0], tx + col_w[0] + col_w[1]):
            c.line(X(dv), Y(ty), X(dv), Y(ty - row_h))
        c.restoreState()
        c.setFillColor(INK)
        c.setFont("Barlow-B", 8.0)
        c.drawCentredString(X(tx + col_w[0] / 2.0), Y(ty - 4.15), str(r))
        c.setFillColor(H("#5A677C"))
        c.setFont("Barlow-Sb", 8.0)
        c.drawCentredString(X(tx + col_w[0] + col_w[1] / 2.0), Y(ty - 4.15), "____")
        c.setFillColor(CORAL)
        c.drawCentredString(X(tx + col_w[0] + col_w[1] + col_w[2] / 2.0), Y(ty - 4.15), str(r))
        ty -= row_h
    ty -= 2.8
    ty -= para_mm(c, "Write Harmony after your turn. At round end Dissonance goes up 1. "
                     "If Dampener Field is played, erase and write the new number.",
                  TINY, rx, ty, rw)
    y = ty - 4.2

    y = section_head(c, rx, y, rw, "TIPS", accent=TEAL)
    for html in (
        "<b>Signal first.</b> Low cards build Signal. Spend it before your turn ends.",
        "<b>Match bands.</b> A second card of the same band adds +1 Harmony. Two Tune cards give 3 Harmony in total.",
        "<b>Draw early.</b> Play draw cards first to see more options. Bought cards join your deck after the next shuffle.",
    ):
        y = bullet_item(c, rx, y, rw, html, SMALL, accent=TEAL, gap=4.0) - 1.6

    footer(c, f"PAGE 3 OF {TOTAL_PACK_PAGES}", paper_label, right_text=f"STARTER PACK  ·  {LIVE_TEXT}")


# --------------------------------------------------------------------------- rules summary
def mini_card_rows(c, x, ytop, w):
    rows = (
        ("SP-S01", "Spark Relay", "Low, cost 3: +1 Signal, Draw 1."),
        ("SP-S02", "Tide Bell", "Low, cost 4: +1 Signal, +1 Harmony, Draw 1."),
        ("SP-S03", "Mellow Hum", "Mid, cost 2: +1 Harmony."),
        ("SP-S04", "Still Pool", "Mid, cost 4: +1 Harmony, Draw 2."),
        ("SP-S05", "Thin Wire", "High, cost 3: +1 Harmony, Draw 1."),
        ("SP-S06", "Glass Bell", "High, cost 4: +3 Harmony."),
    )
    y = ytop
    for code, name, text in rows:
        c.saveState()
        c.setFillColor(WHITE)
        c.setStrokeColor(LINE_SOFT)
        c.setLineWidth(0.5)
        c.roundRect(X(x), Y(y - 5.0), w * mm, 5.0 * mm, 1.0 * mm, stroke=1, fill=1)
        c.restoreState()
        band_col = SP.BAND["L"] if code in ("SP-S01", "SP-S02") else (SP.BAND["M"] if code in ("SP-S03", "SP-S04") else SP.BAND["H"])
        c.setFillColor(band_col)
        c.roundRect(X(x + 1.0), Y(y - 4.1), 1.2 * mm, 3.2 * mm, 0.5 * mm, stroke=0, fill=1)
        para_mm(c, f"<b>{code}  {name}</b>  {text}", TINY, x + 3.4, y - 0.85, w - 4.6)
        y -= 5.7
    return y


def rules_summary_page(c, page_label, total_label, paper_label):
    """One-page rules summary drawn on an A4 canvas. Shared by page 4 and the standalone PDF."""
    page_bg(c)
    header_band(c, 249.0,
                "RESONANCE  ·  FREE FIRST SIGNAL DEMO + STARTER PACK",
                "RULES SUMMARY", "One page. Keep it on the table.",
                pill=("1 PAGE  ·  PRINT AT 100%", 143.0, 255.0, 51.0), ring_pos=(174.0, 276.0))

    lx, lw = 12.0, 90.0
    rx, rw = 108.0, 90.0
    TOP = 238.0

    # -------- left column
    y = section_head(c, lx, TOP, lw, "THE GOAL", accent=GOLD)
    goal_h = 39.0
    rounded_box(c, lx, y - goal_h, lw, goal_h, fill=H("#FBF0D6"), stroke=H("#E0B257"), lw=0.75, r=2.0)
    para_mm(c, "Reach the crew goal in <b>Harmony</b> before <b>Dissonance</b> reaches 7.",
            SMALL, lx + 4.4, y - 3.8, lw - 8.8)
    for num, cap, cx in (("58", "1 to 2 players", lx + 18.0), ("87", "3 players", lx + 45.0), ("116", "4 players", lx + 72.0)):
        c.setFillColor(INK)
        c.setFont("BarlowC-X", 18.5)
        c.drawCentredString(X(cx), Y(y - 17.4), num)
        SP.tracked(c, X(cx), Y(y - 20.9), cap, "Barlow-Sb", 6.2, H("#4A5870"), 0, align="c")
    rule(c, lx + 4.0, y - 24.2, lx + lw - 4.0, H("#E0B257"), 0.55)
    para_mm(c, "<b>Solo full demo:</b> play two crews, one after the other. Use the 58 goal. "
               "<b>First Light:</b> one crew, 18 Harmony before Dissonance reaches 5, 5 rounds max.",
            TINY, lx + 4.4, y - 26.2, lw - 8.8)
    y -= goal_h + 4.6

    y = section_head(c, lx, y, lw, "SETUP")
    setup = (
        "Shuffle the station deck. First Signal uses the 9 demo cards. With the Starter Pack, add the 6 extra cards (15 total).",
        "Reveal 3 station cards into the 3 Array slots. Keep the rest face down as the station deck.",
        "Each player takes 4 Pulse (Low, +1 Signal) and 4 Tune (High, +1 Harmony), shuffles and draws 4.",
        "Put markers on 0 Harmony and 0 Dissonance. Place your crew card in front of you.",
    )
    for i, text in enumerate(setup, start=1):
        y = numbered_item(c, lx, y, lw, i, text, BODY) - 1.9

    y -= 0.4
    y = section_head(c, lx, y, lw, "THE ARRAY", accent=SP.BAND["L"])
    y -= para_mm(c, "3 face-up cards. Buy with Signal at any time. A bought card goes to your discard pile and its slot "
                    "refills from the station deck, if a card is left. Unspent Signal is lost at the end of your turn.",
                 BODY, lx, y, lw)
    y -= 3.2

    y = section_head(c, lx, y, lw, "STARTER PACK CARDS  ·  6 EXTRA", accent=VIOLET)
    y = mini_card_rows(c, lx, y, lw)
    left_end = y

    # -------- right column
    y = section_head(c, rx, TOP, rw, "YOUR TURN")
    turn = (
        "Play any number of cards from your hand, face up, one at a time. Do what each card says. Stop at any time.",
        "Resonance: when a card matches the band of a card already face up this turn (Low, Mid or High), gain <b>+1 Harmony</b>. Every card after the first of its band adds +1.",
        "Buy cards at any time: spend Signal to buy face-up Array cards, up to your total Signal. Put each bought card in your discard and refill its slot. Unspent Signal is lost at the end of your turn.",
        "End your turn: put your hand and played cards in your discard, then draw 4. If your deck is empty, shuffle your discard to make a new deck.",
    )
    for i, text in enumerate(turn, start=1):
        y = numbered_item(c, rx, y, rw, i, text, BODY) - 1.9
    y -= para_mm(c, "<b>End of the round:</b> move Dissonance up 1. When every player has had one turn, the round ends.",
                 BODY, rx, y, rw)
    y -= 3.4

    y = section_head(c, rx, y, rw, "WIN AND LOSE", accent=CORAL)
    win_html = ("<b>Win:</b> as soon as Harmony reaches the goal, you win at once. "
                "<b>Lose:</b> if Dissonance reaches 7 (5 in First Light), the wave hits and you lose. "
                "<b>Dampener Field</b> moves Dissonance back 1 and buys more time.")
    wh = pheight(c, win_html, BODY, rw - 7.2)
    rounded_box(c, rx, y - wh - 7.0, rw, wh + 7.0, fill=H("#FDECEF"), stroke=H("#E7A3B2"), lw=0.7, r=2.0)
    para_mm(c, win_html, BODY, rx + 3.6, y - 3.4, rw - 7.2)
    y -= wh + 7.0 + 4.6

    y = section_head(c, rx, y, rw, "RESONANCE EXAMPLE", accent=TEAL)
    ex_html = ("Play Pulse (Low), Tune (High), then Tune again. The second Tune matches High, so it adds "
               "<b>+1 Harmony</b>. This turn: <b>+1 Signal and +3 Harmony</b>.")
    y -= para_mm(c, ex_html, BODY, rx, y, rw) + 3.4

    y = section_head(c, rx, y, rw, "QUICK KEY", accent=SP.BAND["M"])
    for html in (
        "<b>Cost:</b> top-left number. Spend Signal to buy the card from the Array.",
        "<b>Bands:</b> Low blue, Mid violet, High magenta. Matching bands in one turn give Resonance.",
        "<b>Signal</b> buys cards and does not carry over. <b>Harmony</b> is your score. <b>Draw N</b> draws N cards. "
        "<b>Dissonance back 1</b> lowers the wave.",
    ):
        y = bullet_item(c, rx, y, rw, html, SMALL, accent=SP.BAND["M"], gap=4.0) - 1.3

    # free-only note at bottom right
    if y > 30.0:
        note_h = 12.4
        rounded_box(c, rx, y - note_h, rw, note_h, fill=PAPER_TINT, stroke=LINE_SOFT, lw=0.7, r=1.8)
        para_mm(c, "<b>FREE ONLY.</b> Uses only free First Signal demo rules and cards. No paid tiers are needed.",
                SMALL, rx + 3.6, y - 3.4, rw - 7.2)
        y -= note_h
    right_end = y

    # next-steps strip across the bottom
    strip_top = min(left_end, right_end) - 5.2
    strip_h = 15.6
    if strip_top - strip_h >= 19.0:
        rounded_box(c, lx, strip_top - strip_h, 186.0, strip_h, fill=PAPER_TINT, stroke=LINE_SOFT, lw=0.75, r=2.2)
        SP.tracked(c, X(lx + 5.0), Y(strip_top - 5.5), "NEXT STEPS", "BarlowC-B", 8.8, INK, 1.0)
        para_mm(c, "<b>Starter Pack:</b> 6 cards + First Light mission   >   <b>Free taster</b>   >   <b>Paid tiers</b> on the Shops page.",
                SMALL, lx + 37.0, strip_top - 3.4, 144.0)
        SP.tracked(c, X(lx + 5.0), Y(strip_top - strip_h + 3.4),
                   f"Shops page: {LIVE_TEXT}/shops.html", "Barlow-Sb", 5.8, MUTED, 0.8)

    # footer
    rule(c, 12, 14.2, 198, LINE_SOFT, 0.55)
    left_foot = f"{page_label}  ·  PRINT AT 100% ON {paper_label}  ·  US LETTER: USE THE LETTER FILE" if paper_label == "A4" else f"{page_label}  ·  PRINT AT 100% ON US LETTER"
    SP.tracked(c, X(12), Y(8.9), left_foot, "Barlow-Sb", 5.8, MUTED, 0.9)
    SP.tracked(c, X(198), Y(8.9), f"FREE STARTER PACK RULES  ·  {LIVE_TEXT}", "Barlow-Sb", 5.8, MUTED, 0.9, align="r")


# --------------------------------------------------------------------------- page builders / outputs
def draw_scaled_letter(c, fn, band_bottom, **kwargs):
    c.setPageSize((LETTER_W * mm, LETTER_H * mm))
    page_bg(c, LETTER_W, LETTER_H)
    s = min(LETTER_W / PAGE_W, LETTER_H / PAGE_H)
    c.setFillColor(INK)
    c.rect(0, Y(band_bottom * s), LETTER_W * mm, (LETTER_H - band_bottom * s) * mm, stroke=0, fill=1)
    c.saveState()
    c.translate((LETTER_W - PAGE_W * s) / 2.0 * mm, (LETTER_H - PAGE_H * s) / 2.0 * mm)
    c.scale(s, s)
    fn(c, **kwargs)
    c.restoreState()


def build_pack(a4_path, letter_path):
    for path in (a4_path, letter_path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
    # A4
    c = rl_canvas.Canvas(a4_path, pagesize=(PAGE_W * mm, PAGE_H * mm))
    c.setTitle("Resonance: Starter Pack (First Light) - Free 6 Cards, Solo Mission and Rules Summary")
    c.setAuthor("Resonance")
    c.setSubject("Free Starter Pack: 6 extra station cards, a 5-minute solo teaching mission (First Light) and a one-page rules summary. Uses only free First Signal demo rules. A4.")
    c.setKeywords("Resonance, free starter pack, First Light, solo mission, print and play, A4")
    c.setCreator("pack/build_starter_pack.py (Python + ReportLab, free tools)")
    cover_page(c)
    c.bookmarkPage("cover")
    c.addOutlineEntry("1. Starter Pack cover and Start here", "cover", level=0)
    c.showPage()
    cards_sheet(c, PAGE_W, PAGE_H, "A4", 2)
    c.bookmarkPage("cards")
    c.addOutlineEntry("2. Six extra cards", "cards", level=0)
    c.showPage()
    mission_page(c)
    c.bookmarkPage("mission")
    c.addOutlineEntry("3. First Light solo mission", "mission", level=0)
    c.showPage()
    rules_summary_page(c, f"PAGE 4 OF {TOTAL_PACK_PAGES}", "4", "A4")
    c.bookmarkPage("rules")
    c.addOutlineEntry("4. One-page rules summary", "rules", level=0)
    c.showPage()
    c.save()
    print("Wrote", os.path.relpath(a4_path, ROOT))

    # US Letter
    c = rl_canvas.Canvas(letter_path, pagesize=(LETTER_W * mm, LETTER_H * mm))
    c.setTitle("Resonance: Starter Pack (First Light) - Free 6 Cards, Solo Mission and Rules Summary (US Letter)")
    c.setAuthor("Resonance")
    c.setSubject("Free Starter Pack: 6 extra station cards, a 5-minute solo teaching mission (First Light) and a one-page rules summary. Uses only free First Signal demo rules. US Letter.")
    c.setKeywords("Resonance, free starter pack, First Light, solo mission, print and play, US Letter")
    c.setCreator("pack/build_starter_pack.py (Python + ReportLab, free tools)")
    draw_scaled_letter(c, cover_page, 208.0, paper_label="US LETTER")
    c.bookmarkPage("cover")
    c.addOutlineEntry("1. Starter Pack cover and Start here", "cover", level=0)
    c.showPage()
    cards_sheet(c, LETTER_W, LETTER_H, "US LETTER", 2)
    c.bookmarkPage("cards")
    c.addOutlineEntry("2. Six extra cards", "cards", level=0)
    c.showPage()
    draw_scaled_letter(c, mission_page, 247.0, paper_label="US LETTER")
    c.bookmarkPage("mission")
    c.addOutlineEntry("3. First Light solo mission", "mission", level=0)
    c.showPage()
    draw_scaled_letter(c, rules_summary_page, 249.0, page_label=f"PAGE 4 OF {TOTAL_PACK_PAGES}", total_label="4", paper_label="US Letter")
    c.bookmarkPage("rules")
    c.addOutlineEntry("4. One-page rules summary", "rules", level=0)
    c.showPage()
    c.save()
    print("Wrote", os.path.relpath(letter_path, ROOT))


def build_summary(a4_path, letter_path):
    for path in (a4_path, letter_path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
    c = rl_canvas.Canvas(a4_path, pagesize=(PAGE_W * mm, PAGE_H * mm))
    c.setTitle("Resonance: Free Starter Pack Rules Summary - One Page (A4)")
    c.setAuthor("Resonance")
    c.setSubject("Free one-page rules summary for the Resonance First Signal demo and Starter Pack. A4.")
    c.setKeywords("Resonance, rules summary, First Signal, Starter Pack, one page, A4")
    c.setCreator("pack/build_starter_pack.py (Python + ReportLab, free tools)")
    rules_summary_page(c, "PAGE 1 OF 1", "1", "A4")
    c.showPage()
    c.save()
    print("Wrote", os.path.relpath(a4_path, ROOT))

    c = rl_canvas.Canvas(letter_path, pagesize=(LETTER_W * mm, LETTER_H * mm))
    c.setTitle("Resonance: Free Starter Pack Rules Summary - One Page (US Letter)")
    c.setAuthor("Resonance")
    c.setSubject("Free one-page rules summary for the Resonance First Signal demo and Starter Pack. US Letter.")
    c.setKeywords("Resonance, rules summary, First Signal, Starter Pack, one page, US Letter")
    c.setCreator("pack/build_starter_pack.py (Python + ReportLab, free tools)")
    draw_scaled_letter(c, rules_summary_page, 249.0, page_label="PAGE 1 OF 1", total_label="1", paper_label="US Letter")
    c.showPage()
    c.save()
    print("Wrote", os.path.relpath(letter_path, ROOT))


def main():
    build_pack(os.path.join(PUBLIC, OUT_PACK_A4), os.path.join(PUBLIC, OUT_PACK_LETTER))
    build_summary(os.path.join(PUBLIC, OUT_SUM_A4), os.path.join(PUBLIC, OUT_SUM_LETTER))
    for name in (OUT_PACK_A4, OUT_PACK_LETTER, OUT_SUM_A4, OUT_SUM_LETTER):
        src = os.path.join(PUBLIC, name)
        dst = os.path.join(DOWNLOADS, name)
        os.makedirs(DOWNLOADS, exist_ok=True)
        shutil.copyfile(src, dst)
    print("Copied 4 free files to downloads/ and public/.")


if __name__ == "__main__":
    main()
