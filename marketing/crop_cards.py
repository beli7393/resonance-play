#!/usr/bin/env python3
"""Crop the real Pulse and Tune card faces for the Learn to Play page.

Source: page 2 (card sheet) of the free First Signal demo PDF.
Card grid: 3 x 3 cards, each 63 x 88 mm, 4 mm gutter, 6.5 mm left margin,
12.5 mm top margin. Pulse is column 0, row 0. Tune is column 1, row 1.

Outputs (420 x 587 WebP):
  public/art/card-pulse.webp
  public/art/card-tune.webp

Run from the project root:  .venv/bin/python marketing/crop_cards.py
Requires PyMuPDF and Pillow (both free).
"""
import io
from pathlib import Path

import pymupdf
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
PDF = ROOT / "pack" / "Resonance_First_Signal_Starter_Pack.pdf"
OUT = ROOT / "public" / "art"

MM = 72 / 25.4
CARD_W, CARD_H = 63 * MM, 88 * MM
GUTTER = 4 * MM
LEFT, TOP = 6.5 * MM, 12.5 * MM
TARGET = (420, 587)


def crop_card(page, col, row):
    x0 = LEFT + col * (CARD_W + GUTTER)
    y0 = TOP + row * (CARD_H + GUTTER)
    rect = pymupdf.Rect(x0, y0, x0 + CARD_W, y0 + CARD_H)
    zoom = TARGET[0] / rect.width
    pix = page.get_pixmap(matrix=pymupdf.Matrix(zoom, zoom), clip=rect, alpha=False)
    img = Image.open(io.BytesIO(pix.tobytes("png"))).convert("RGB")
    return img.resize(TARGET, Image.LANCZOS)


def main():
    doc = pymupdf.open(PDF)
    page = doc[1]
    for name, col, row in (("pulse", 0, 0), ("tune", 1, 1)):
        img = crop_card(page, col, row)
        out = OUT / f"card-{name}.webp"
        img.save(out, "WEBP", quality=88, method=6)
        print(out.relative_to(ROOT), img.size, out.stat().st_size, "bytes")


if __name__ == "__main__":
    main()
