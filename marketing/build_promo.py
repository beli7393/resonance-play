#!/usr/bin/env python3
"""Build the Resonance promo image pack with Pillow (free tool only).

Uses the real card art from the free First Signal demo in public/art/ and the
site fonts in public/fonts/. Outputs:

  marketing/resonance-square-1080x1080.jpg  Instagram / Gamefound feed
  marketing/resonance-og-1200x630.jpg       link preview (also copied to public/)
  marketing/resonance-story-1080x1920.jpg   Instagram / Facebook story

Fact sources (no other claims are used):
  "Cooperative sci-fi deck-builder", "1-4 players", "Print-and-play PDFs",
  "Free 5-page demo", "Full game from $9", "No box. No shipping.",
  "45-60 minutes (estimate)", "No dice" - all from public/index.html and the
  free First Signal demo rules (page 1).

Run from the project root with:  .venv/bin/python marketing/build_promo.py
Requires only Pillow.
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
ART = ROOT / "public" / "art"
FONT_DISPLAY = ROOT / "public" / "fonts" / "unbounded-latin.woff2"
FONT_SANS = ROOT / "public" / "fonts" / "instrument-sans-latin.woff2"
OUT = ROOT / "marketing"
PUBLIC = ROOT / "public"

S = 2  # supersampling factor

INK = (7, 13, 29)
INK_2 = (13, 23, 48)
NAVY = (11, 20, 40)
BLUE = (43, 103, 224)
VIOLET = (115, 80, 232)
MAGENTA = (196, 61, 142)
GOLD = (242, 184, 75)
GOLD_LIGHT = (255, 210, 122)
MINT = (99, 230, 210)
PAPER = (245, 239, 226)
PAPER_2 = (251, 247, 238)
TEXT_LIGHT = (216, 225, 242)
TEXT_MUTED = (159, 176, 199)
TEXT_DARK = (7, 13, 29)
TEXT_BODY = (62, 74, 96)

_font_cache = {}


def font(kind, size, weight=None):
    """Load a variable font at a design-pixel size, scaled for supersampling."""
    key = (kind, round(size * S), weight)
    if key in _font_cache:
        return _font_cache[key]
    path = FONT_DISPLAY if kind == "display" else FONT_SANS
    f = ImageFont.truetype(str(path), max(1, round(size * S)))
    if weight:
        try:
            f.set_variation_by_name(weight)
        except Exception:
            try:
                axes = f.get_variation_axes()
                if axes:
                    lo = axes[0]["minimum"]
                    hi = axes[0]["maximum"]
                    val = hi if weight in ("Black", "ExtraBold", "Bold") else (lo + hi) // 2
                    f.set_variation_by_axes([val])
            except Exception:
                pass
    _font_cache[key] = f
    return f


def text_width(text, kind, size, weight=None, tracking=0.0):
    f = font(kind, size, weight)
    if tracking:
        return sum(f.getlength(ch) for ch in text) / S + tracking * (len(text) - 1)
    return f.getlength(text) / S


def fit_size(text, kind, weight, max_size, max_width, tracking=0.0):
    size = max_size
    while size > 10 and text_width(text, kind, size, weight, tracking) > max_width:
        size -= 1
    return size


def composite_at(canvas, layer, x, y):
    x = int(round(x))
    y = int(round(y))
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(canvas.width, x + layer.width), min(canvas.height, y + layer.height)
    if x1 <= x0 or y1 <= y0:
        return
    crop = layer.crop((x0 - x, y0 - y, x1 - x, y1 - y))
    canvas.alpha_composite(crop, (x0, y0))


def make_canvas(w, h, glows, grid_step=70, grid_alpha=13, rings=None, seed=0):
    ww, hh = w * S, h * S
    # Soft colour glows, drawn small and blurred, then enlarged.
    small = Image.new("RGBA", (max(1, ww // 4), max(1, hh // 4)), INK + (255,))
    gl = Image.new("RGBA", small.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(gl)
    for cx, cy, rx, ry, col, alpha in glows:
        bbox = [(cx - rx) * S / 4, (cy - ry) * S / 4, (cx + rx) * S / 4, (cy + ry) * S / 4]
        gd.ellipse(bbox, fill=col + (alpha,))
    gl = gl.filter(ImageFilter.GaussianBlur(radius=max(10, small.width // 18)))
    small = Image.alpha_composite(small, gl)
    canvas = small.resize((ww, hh), Image.LANCZOS)

    # Fine grid.
    grid = Image.new("RGBA", (ww, hh), (0, 0, 0, 0))
    gdraw = ImageDraw.Draw(grid)
    step = grid_step * S
    for x in range(0, ww, step):
        gdraw.line([(x, 0), (x, hh)], fill=(255, 255, 255, grid_alpha), width=1)
    for y in range(0, hh, step):
        gdraw.line([(0, y), (ww, y)], fill=(255, 255, 255, grid_alpha), width=1)
    canvas = Image.alpha_composite(canvas, grid)

    if rings:
        for ring in rings:
            cx, cy, radii, colours, width, alpha = ring
            layer = Image.new("RGBA", (ww, hh), (0, 0, 0, 0))
            rd = ImageDraw.Draw(layer)
            for r, col in zip(radii, colours):
                bbox = [(cx - r) * S, (cy - r * 0.9) * S, (cx + r) * S, (cy + r * 0.9) * S]
                rd.ellipse(bbox, outline=col + (alpha,), width=max(1, round(width * S)))
            canvas = Image.alpha_composite(canvas, layer)
    return canvas


def draw_text(canvas, x, y, text, kind, size, weight, fill, anchor="ls", max_width=None):
    if max_width is not None:
        size = fit_size(text, kind, weight, size, max_width)
    f = font(kind, size, weight)
    ImageDraw.Draw(canvas).text((x * S, y * S), text, font=f, fill=fill, anchor=anchor)
    return size


def draw_tracked(canvas, x, y, text, kind, size, weight, fill, tracking=0.0, anchor="l"):
    f = font(kind, size, weight)
    widths = [f.getlength(ch) / S for ch in text]
    total = sum(widths) + tracking * max(0, len(text) - 1)
    if anchor == "m":
        x -= total / 2
    elif anchor == "r":
        x -= total
    d = ImageDraw.Draw(canvas)
    for ch, cw in zip(text, widths):
        d.text((x * S, y * S), ch, font=f, fill=fill, anchor="ls")
        x += cw + tracking
    return total


def rounded(canvas, box, radius, fill=None, outline=None, width=1.0):
    x0, y0, x1, y1 = [v * S for v in box]
    layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.rounded_rectangle(
        [x0, y0, x1, y1],
        radius=radius * S,
        fill=(fill + (255,)) if fill and len(fill) == 3 else fill,
        outline=(outline + (255,)) if outline and len(outline) == 3 else outline,
        width=max(1, round(width * S)),
    )
    canvas.alpha_composite(layer)


def pill(canvas, x, y, text, kind, size, weight, text_fill, fill=None, outline=None,
         pad_x=22, pad_y=12, tracking=0.0, anchor="l", height=None, radius=None):
    """Draw a rounded pill with centred text. x,y is the top-left (or top-centre/right)."""
    if tracking:
        f = font(kind, size, weight)
        tw = sum(f.getlength(ch) for ch in text) / S + tracking * (len(text) - 1)
    else:
        tw = text_width(text, kind, size, weight)
    f = font(kind, size, weight)
    # Use font metrics for a consistent optical height.
    asc, desc = f.getmetrics()
    th = (asc + desc) / S
    ph = height if height is not None else th + pad_y * 2
    pw = tw + pad_x * 2
    if anchor == "m":
        x0 = x - pw / 2
    elif anchor == "r":
        x0 = x - pw
    else:
        x0 = x
    y0 = y
    rounded(canvas, (x0, y0, x0 + pw, y0 + ph), radius if radius is not None else ph / 2,
            fill=fill, outline=outline, width=2)
    # Baseline that centres the capitals in the pill.
    bbox = f.getbbox("Hg")
    cap_mid = (bbox[1] + bbox[3]) / 2 / S
    baseline = y0 + ph / 2 - cap_mid + (asc / S - (asc + desc) / S / 2) * 0.0
    # Simpler and robust: anchor "mm" at the vertical centre, nudged for the font's own offset.
    ImageDraw.Draw(canvas).text((x0 * S + pw * S / 2, (y0 + ph / 2) * S - 1 * S),
                                text, font=f, fill=text_fill, anchor="mm")
    return pw, ph


def add_emblem(canvas, cx, cy, r):
    layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for rad, col, w in ((r, GOLD, r * 0.115), (r * 0.64, VIOLET, r * 0.115), (r * 0.28, BLUE, r * 0.2)):
        d.ellipse([(cx - rad) * S, (cy - rad) * S, (cx + rad) * S, (cy + rad) * S],
                  outline=col + (255,), width=max(2, round(w * S)))
    d.ellipse([(cx - r * 0.30) * S, (cy - r * 0.30) * S, (cx + r * 0.30) * S, (cy + r * 0.30) * S], fill=BLUE + (255,))
    d.ellipse([(cx - r * 0.11) * S, (cy - r * 0.11) * S, (cx + r * 0.11) * S, (cy + r * 0.11) * S], fill=(255, 255, 255, 255))
    d.ellipse([(cx - r * 0.8) * S, (cy - r * 0.8 - r * 0.6) * S, (cx - r * 0.4) * S, (cy - r * 0.8 - r * 0.2) * S], fill=GOLD + (255,))
    canvas.alpha_composite(layer)


def paste_card(canvas, name, width, cx, cy, angle, radius=18, shadow=True):
    path = ART / f"card-{name}.webp"
    card = Image.open(path).convert("RGBA")
    w = round(width * S)
    h = round(w * card.height / card.width)
    card = card.resize((w, h), Image.LANCZOS)
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, w - 1, h - 1], radius=round(radius * S), fill=255)
    card.putalpha(mask)
    # Soft edge highlight so the card reads against the dark background.
    edge = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(edge).rounded_rectangle([1, 1, w - 2, h - 2], radius=round(radius * S),
                                           outline=(255, 255, 255, 70), width=max(1, S))
    card = Image.alpha_composite(card, edge)
    rot = card.rotate(angle, resample=Image.BICUBIC, expand=True)
    x = round(cx * S - rot.width / 2)
    y = round(cy * S - rot.height / 2)
    if shadow:
        pad = 36 * S
        sh_layer = Image.new("RGBA", (rot.width + pad * 2, rot.height + pad * 2), (0, 0, 0, 0))
        alpha = rot.split()[3].point(lambda v: int(v * 0.55))
        black = Image.new("RGBA", rot.size, (0, 0, 0, 0))
        black.putalpha(alpha)
        sh_layer.paste(black, (pad, pad))
        sh_layer = sh_layer.filter(ImageFilter.GaussianBlur(11 * S))
        composite_at(canvas, sh_layer, x - pad + 2 * S, y - pad + 10 * S)
    composite_at(canvas, rot, x, y)


def save_jpg(canvas, w, h, path, quality=88):
    out = canvas.convert("RGB").resize((w, h), Image.LANCZOS)
    out.save(path, "JPEG", quality=quality, optimize=True, progressive=True, subsampling=0)
    return out.size


# ---------------------------------------------------------------------------
# 1. Square 1080 x 1080 - feed / hero
# ---------------------------------------------------------------------------
def build_square():
    W = H = 1080
    cv = make_canvas(
        W, H,
        glows=[
            (930, 120, 520, 470, VIOLET, 105),
            (100, 880, 480, 430, BLUE, 85),
            (620, 1010, 420, 300, MAGENTA, 45),
        ],
        grid_step=72,
        rings=[(720, 610, [240, 330, 420, 510], [GOLD, VIOLET, BLUE, MAGENTA], 2, 75)],
    )

    # Header eyebrow with the logo mark.
    add_emblem(cv, 88, 90, 28)
    draw_tracked(cv, 134, 84, "COOPERATIVE SCI-FI DECK-BUILDER", "sans", 22, "SemiBold", MINT, 2.4)
    draw_tracked(cv, 134, 112, "PRINT-AND-PLAY PDFs  ·  1–4 PLAYERS", "sans", 18, "Medium", TEXT_MUTED, 2.0)

    # Big title.
    title_size = fit_size("RESONANCE", "display", "Black", 132, 952)
    draw_text(cv, 60, 286, "RESONANCE", "display", title_size, "Black", (255, 255, 255), anchor="ls")
    draw_text(cv, 66, 340, "Print it. Play it. Win together.", "sans", 31, "Medium", TEXT_LIGHT, anchor="ls")

    # Real cards from the free First Signal demo, fanned like the site hero.
    paste_card(cv, "crew", 248, 288, 678, 15)
    paste_card(cv, "signal-drum", 268, 452, 630, 8)
    paste_card(cv, "echo-chamber", 278, 632, 604, 1)
    paste_card(cv, "phase-tuner", 272, 792, 642, -10)

    # Caption and calls to action.
    pill(cv, 540, 864, "Real cards from the free First Signal demo", "sans", 19, "SemiBold",
         (222, 231, 245), fill=(11, 20, 40), outline=(255, 255, 255, 60),
         pad_x=24, pad_y=12, anchor="m", height=46)

    pill(cv, 64, 944, "FREE 5-PAGE DEMO", "sans", 22, "Bold", TEXT_DARK, fill=GOLD,
         pad_x=26, pad_y=14, tracking=1.0, height=58)
    pill(cv, 380, 944, "FULL GAME FROM $9", "sans", 22, "Bold", (255, 255, 255), fill=None,
         outline=(255, 255, 255, 150), pad_x=26, pad_y=14, tracking=1.0, height=58)
    draw_text(cv, 1016, 984, "beli7393.github.io/resonance-play", "sans", 19, "Medium",
              TEXT_MUTED, anchor="rs")

    out = save_jpg(cv, W, H, OUT / "resonance-square-1080x1080.jpg", quality=88)
    print("square", out)


# ---------------------------------------------------------------------------
# 2. Link preview 1200 x 630 - og:image
# ---------------------------------------------------------------------------
def build_og():
    W, H = 1200, 630
    cv = make_canvas(
        W, H,
        glows=[
            (1080, 80, 480, 380, VIOLET, 108),
            (70, 570, 470, 360, BLUE, 82),
            (1010, 600, 360, 260, MAGENTA, 55),
        ],
        grid_step=64,
        rings=[(980, 345, [170, 240, 310], [GOLD, VIOLET, BLUE], 1.8, 70)],
    )

    add_emblem(cv, 84, 72, 22)
    draw_tracked(cv, 122, 67, "COOPERATIVE SCI-FI DECK-BUILDER", "sans", 18, "SemiBold", MINT, 2.0)
    draw_tracked(cv, 122, 91, "PRINT-AND-PLAY PDFs  ·  1–4 PLAYERS", "sans", 15, "Medium", TEXT_MUTED, 1.7)

    title_size = fit_size("RESONANCE", "display", "Black", 118, 760)
    draw_text(cv, 62, 226, "RESONANCE", "display", title_size, "Black", (255, 255, 255), anchor="ls")
    draw_text(cv, 66, 273, "Print it. Play it. Win together.", "sans", 26, "Medium", TEXT_LIGHT, anchor="ls")

    pill(cv, 64, 322, "FREE 5-PAGE DEMO", "sans", 19, "Bold", TEXT_DARK, fill=GOLD,
         pad_x=22, pad_y=12, tracking=0.8, height=48)
    pill(cv, 338, 322, "FULL GAME FROM $9", "sans", 19, "Bold", (255, 255, 255), fill=None,
         outline=(255, 255, 255, 150), pad_x=22, pad_y=12, tracking=0.8, height=48)

    draw_text(cv, 66, 418, "beli7393.github.io/resonance-play", "sans", 20, "Medium", TEXT_MUTED, anchor="ls")
    draw_text(cv, 66, 458, "Real cards from the free demo. No box. No shipping.", "sans", 18, "Medium", (170, 186, 210), anchor="ls")

    # Three-card fan on the right.
    paste_card(cv, "signal-drum", 204, 872, 405, 11)
    paste_card(cv, "echo-chamber", 218, 970, 345, 1)
    paste_card(cv, "phase-tuner", 208, 1040, 400, -10)

    out = save_jpg(cv, W, H, OUT / "resonance-og-1200x630.jpg", quality=88)
    # The site serves the same file from public/ for og:image.
    save_jpg(cv, W, H, PUBLIC / "resonance-og-1200x630.jpg", quality=88)
    print("og", out)


# ---------------------------------------------------------------------------
# 3. Story 1080 x 1920
# ---------------------------------------------------------------------------
def build_story():
    W, H = 1080, 1920
    cv = make_canvas(
        W, H,
        glows=[
            (900, 360, 560, 500, VIOLET, 108),
            (160, 960, 560, 520, BLUE, 84),
            (760, 1500, 500, 420, MAGENTA, 62),
            (180, 1800, 380, 300, GOLD, 32),
        ],
        grid_step=80,
        rings=[(540, 1000, [250, 340, 430, 520], [GOLD, VIOLET, BLUE, MAGENTA], 2, 70)],
    )

    # Keep the message inside the central story safe area.
    add_emblem(cv, 540, 228, 30)
    draw_tracked(cv, 540, 322, "COOPERATIVE SCI-FI DECK-BUILDER", "sans", 23, "SemiBold", MINT, 2.6, anchor="m")
    title_size = fit_size("RESONANCE", "display", "Black", 142, 928)
    draw_text(cv, 540, 478, "RESONANCE", "display", title_size, "Black", (255, 255, 255), anchor="ms")
    draw_text(cv, 540, 536, "Print-and-play PDFs  ·  1–4 players", "sans", 29, "Medium", TEXT_LIGHT, anchor="ms")

    # Card fan in the middle.
    paste_card(cv, "crew", 250, 290, 1040, 15)
    paste_card(cv, "signal-drum", 284, 455, 982, 8)
    paste_card(cv, "echo-chamber", 302, 638, 950, 0)
    paste_card(cv, "phase-tuner", 292, 808, 1004, -12)

    pill(cv, 540, 1268, "Real cards from the free First Signal demo", "sans", 20, "SemiBold",
         (222, 231, 245), fill=NAVY, outline=(255, 255, 255, 60),
         pad_x=26, pad_y=13, anchor="m", height=50)

    draw_tracked(cv, 540, 1368, "1–4 PLAYERS  ·  45–60 MIN (ESTIMATE)  ·  NO DICE", "sans", 20, "SemiBold",
                 TEXT_MUTED, 1.7, anchor="m")

    # Cream CTA card.
    box = (88, 1424, 992, 1628)
    rounded(cv, (box[0] + 8, box[1] + 8, box[2] + 8, box[3] + 8), 28, fill=BLUE)
    rounded(cv, box, 28, fill=PAPER_2, outline=INK, width=3)
    cta_size = fit_size("TRY THE FREE 5-PAGE DEMO", "display", "ExtraBold", 35, 780)
    draw_text(cv, 540, 1498, "TRY THE FREE 5-PAGE DEMO", "display", cta_size, "ExtraBold", INK, anchor="ms")
    draw_text(cv, 540, 1552, "beli7393.github.io/resonance-play", "sans", 29, "Bold", (30, 72, 168), anchor="ms")
    draw_text(cv, 540, 1598, "Full game from $9  ·  No box. No shipping.", "sans", 22, "Medium", TEXT_BODY, anchor="ms")

    out = save_jpg(cv, W, H, OUT / "resonance-story-1080x1920.jpg", quality=88)
    print("story", out)


def main():
    OUT.mkdir(exist_ok=True)
    build_square()
    build_og()
    build_story()


if __name__ == "__main__":
    main()
