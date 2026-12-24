#!/usr/bin/env python3
"""Resonance wholesale order fulfilment tool (offline, local, free tools only).

Takes one shop order, checks it against the wholesale terms, works out the
50% wholesale total, prints a short reply email, writes a licence note as text
and PDF, and copies the tier PDFs, tier ZIPs, shelf talkers and tasters into
one folder for that order. It prints the exact file list and total size.

Usage:
  .venv/bin/python tools/wholesale_order.py \\
      --shop "Vesper Games" --email orders@vesper.example \\
      --date 2026-12-20 --out orders/wholesale/vesper-games-2026-12-20 \\
      CREW=4 ARCHITECT=4 BROADCAST=2

Tiers (USD, 50% of listed retail):
  CREW       $4.50 each (listed retail $9.00)
  ARCHITECT  $7.50 each (listed retail $15.00)
  BROADCAST  $12.50 each (listed retail $25.00)

Terms:
  * Minimum order 10 copies, mix any tiers.
  * Counts must be whole numbers and tiers must be CREW, ARCHITECT or BROADCAST.
  * One wholesale copy is one customer copy of one tier.
  * One extra demo copy of each ordered tier is allowed for in-store demo.
  * No printed copies, no shipping and no online resale.
  * No income promise.

What goes in the order folder:
  * All tier PDFs for the tiers ordered (one copy of each PDF, no loose SVG or PNG).
  * The prebuilt ZIP for each tier ordered.
  * Shelf talker A6 and A5, and counter taster A4 and US Letter.
  * licence-note.txt and licence-note.pdf.

The tool makes no network call, sends no email, takes no payment and changes
no source file. It copies the paid files without editing them. Exit codes:
0 = order folder ready, 1 = missing or bad source file or output problem,
2 = order input does not meet the terms.
"""

from __future__ import annotations

import argparse
import datetime as dt
import os
import re
import shutil
import sys
import tempfile
import zipfile
from dataclasses import dataclass
from pathlib import Path
from xml.sax.saxutils import escape as xml_escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFError, TTFont
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DOWNLOADS = ROOT / "downloads"
DEFAULT_ORDERS_DIR = ROOT / "orders" / "wholesale"
FONT_DIR = ROOT / "pack" / "fonts"
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
COUNT_RE = re.compile(r"^[+-]?\d+$")
HELP_EMAIL = "mizeandmagic@outlook.com"
SHOPS_URL = "https://beli7393.github.io/resonance-play/shops.html"
MIN_COPIES = 10
MAX_SHOP_NAME = 80
MAX_EMAIL = 120
DASHES = ("\u2014", "\u2013")

TIER_ORDER = ("CREW", "ARCHITECT", "BROADCAST")
TIERS = {
    "CREW": {
        "wholesale_cents": 450,
        "retail_cents": 900,
        "zip": "Resonance_CREW_v1.0.zip",
        "folders": ("CREW",),
        "licence": "CREW tier: 28 PDFs (complete base game).",
    },
    "ARCHITECT": {
        "wholesale_cents": 750,
        "retail_cents": 1500,
        "zip": "Resonance_ARCHITECT_v1.0.zip",
        "folders": ("CREW", "ARCHITECT"),
        "licence": (
            "ARCHITECT tier: CREW tier files plus 16 PDFs, 6 editable SVG files and "
            "1 PNG. Includes Campaign Book Two (4 PDFs)."
        ),
    },
    "BROADCAST": {
        "wholesale_cents": 1250,
        "retail_cents": 2500,
        "zip": "Resonance_BROADCAST_v1.0.zip",
        "folders": ("CREW", "ARCHITECT", "BROADCAST"),
        "licence": (
            "BROADCAST tier: CREW and ARCHITECT tier files (including Campaign Book "
            "Two) plus 28 PDFs (Deep Sky, Aurora Wake mini expansion and Designer's "
            "Notes)."
        ),
    },
}
SHOP_PRINT_FILES = (
    "resonance-shelf-talker-a6.pdf",
    "resonance-shelf-talker-a5.pdf",
    "resonance-shop-taster.pdf",
    "resonance-shop-taster-letter.pdf",
)
LICENCE_TERMS = (
    (
        "One wholesale copy is one customer copy of one tier. The shop may supply "
        "exactly the copies listed above to customers in its shop, as the tier PDFs "
        "by email or as printed copies."
    ),
    "No extra copies beyond the counts listed above.",
    (
        "No printing by Resonance. No printed copies, boxes, paper, card stock, "
        "printing, cutting or shipping are included. All files arrive by email. Any "
        "customer copies or demo copies that the shop prints are at the shop's own cost."
    ),
    "No shipping from Resonance. All files arrive by email.",
    (
        "No online resale. The shop must not sell, share or post the PDFs or ZIPs "
        "online, on marketplaces or outside its shop."
    ),
    "No exclusive rights or territory protection.",
    (
        "The shop sets its own retail price. No income promise or sales guarantee is "
        "made. The margin on the Shops page is not a promise of sales."
    ),
)


class WholesaleOrderError(Exception):
    """Base error for a wholesale order that cannot be filled."""


class OrderInputError(WholesaleOrderError):
    """The order does not meet the terms. Carries plain messages."""

    def __init__(self, messages: list[str]) -> None:
        super().__init__("\n".join(messages))
        self.messages = messages


class OrderFileError(WholesaleOrderError):
    """A source file is missing or bad, or the output folder cannot be used."""


@dataclass(frozen=True)
class Order:
    shop: str
    email: str
    date: str
    counts: dict[str, int]

    @property
    def ordered_tiers(self) -> tuple[str, ...]:
        return tuple(tier for tier in TIER_ORDER if self.counts.get(tier, 0) > 0)

    @property
    def total_copies(self) -> int:
        return sum(self.counts.values())

    @property
    def total_cents(self) -> int:
        return sum(
            self.counts[tier] * TIERS[tier]["wholesale_cents"]
            for tier in self.ordered_tiers
        )


@dataclass(frozen=True)
class OrderResult:
    order: Order
    out_dir: Path
    reply_email: str
    files: tuple[tuple[str, int], ...]
    total_bytes: int


def money(cents: int) -> str:
    return f"${cents / 100:,.2f}"


def has_forbidden_dash(text: str) -> bool:
    return any(dash in text for dash in DASHES)


def clean_shop_name(raw: str) -> tuple[str, list[str]]:
    text = " ".join((raw or "").split())
    problems: list[str] = []
    if not text:
        problems.append("Shop name is empty.")
    elif len(text) > MAX_SHOP_NAME:
        problems.append(f"Shop name is too long (maximum {MAX_SHOP_NAME} characters).")
    elif any(ord(ch) < 32 for ch in text):
        problems.append("Shop name contains a control character.")
    elif has_forbidden_dash(text):
        problems.append(
            "Shop name contains an em dash or en dash. Use a hyphen instead."
        )
    return text, problems


def clean_email(raw: str) -> tuple[str, list[str]]:
    text = (raw or "").strip()
    problems: list[str] = []
    if not text:
        problems.append("Shop email is empty.")
    elif len(text) > MAX_EMAIL:
        problems.append(f"Shop email is too long (maximum {MAX_EMAIL} characters).")
    elif has_forbidden_dash(text) or not EMAIL_RE.match(text):
        problems.append(f"Shop email is not valid: {text}")
    return text, problems


def clean_date(raw: str | None) -> tuple[str, list[str]]:
    if raw is None or not str(raw).strip():
        return dt.date.today().isoformat(), []
    text = str(raw).strip()
    try:
        parsed = dt.date.fromisoformat(text)
    except ValueError:
        return text, [f"Date is not valid: {text}. Use YYYY-MM-DD."]
    return parsed.isoformat(), []


def parse_counts(entries: list[str]) -> tuple[dict[str, int], list[str]]:
    counts: dict[str, int] = {}
    problems: list[str] = []
    if not entries:
        problems.append(
            "Enter at least one tier count, for example CREW=4 ARCHITECT=4 BROADCAST=2."
        )
        return counts, problems
    for entry in entries:
        text = entry.strip()
        if "=" not in text:
            problems.append(
                f"Could not read {entry!r}. Write each tier as TIER=COUNT, for example CREW=4."
            )
            continue
        tier_raw, count_raw = text.split("=", 1)
        tier = tier_raw.strip().upper()
        count_text = count_raw.strip()
        if tier not in TIERS:
            problems.append(
                f'Tier "{tier_raw.strip()}" does not exist. '
                "Use CREW, ARCHITECT or BROADCAST."
            )
            continue
        if tier in counts:
            problems.append(f"Tier {tier} is listed more than once.")
            continue
        if not COUNT_RE.fullmatch(count_text):
            problems.append(f"Count for {tier} must be a whole number.")
            continue
        value = int(count_text)
        if value < 0:
            problems.append(f"Count for {tier} cannot be negative.")
            continue
        counts[tier] = value
    return counts, problems


def validate_order(
    shop_raw: str,
    email_raw: str,
    entries: list[str],
    date_raw: str | None = None,
) -> Order:
    shop, problems = clean_shop_name(shop_raw)
    email, email_problems = clean_email(email_raw)
    date, date_problems = clean_date(date_raw)
    counts, count_problems = parse_counts(entries)
    problems.extend(email_problems)
    problems.extend(date_problems)
    problems.extend(count_problems)
    if not problems:
        total = sum(counts.values())
        if total < MIN_COPIES:
            problems.append(
                f"Minimum order is {MIN_COPIES} copies. This order has {total} copies."
            )
    if problems:
        raise OrderInputError(problems)
    return Order(shop=shop, email=email, date=date, counts=counts)


def line_items(order: Order) -> list[tuple[str, int, int, int]]:
    return [
        (
            tier,
            order.counts[tier],
            TIERS[tier]["wholesale_cents"],
            order.counts[tier] * TIERS[tier]["wholesale_cents"],
        )
        for tier in order.ordered_tiers
    ]


def order_summary(order: Order) -> str:
    return ", ".join(f"{order.counts[tier]} {tier}" for tier in order.ordered_tiers)


def reply_email(order: Order) -> str:
    lines = [
        f"To: {order.email}",
        f"Subject: Resonance wholesale order: total {money(order.total_cents)} USD",
        "",
        f"Hello {order.shop},",
        "",
        (
            "Thank you for your wholesale order. Your total is "
            f"{money(order.total_cents)} USD for {order.total_copies} copies:"
        ),
    ]
    for tier, count, unit_cents, line_cents in line_items(order):
        lines.append(
            f"- {count} {tier} at {money(unit_cents)} each: {money(line_cents)}"
        )
    lines.extend(
        [
            "",
            (
                "This uses the 50% wholesale price on every tier. "
                f"Your order meets the {MIN_COPIES} copy minimum."
            ),
            "",
            (
                "A payment link follows in my next email. Please wait for that link "
                "before you pay. After payment, I will email the tier PDFs, your licence "
                "note, the shelf talker and the counter taster."
            ),
            "",
            "Thank you,",
            "Resonance",
        ]
    )
    text = "\n".join(lines) + "\n"
    if has_forbidden_dash(text):
        raise WholesaleOrderError("Reply email text contains an em dash or en dash.")
    return text


def demo_copies_line(order: Order) -> str:
    copies = ", ".join(f"{tier}: 1" for tier in order.ordered_tiers)
    return (
        "One extra demo copy of each tier ordered is allowed for in-store "
        f"demonstration only ({copies}). Demo copies are not for sale. Free First "
        "Signal demo copies may also be printed for your tables."
    )


def licence_note_text(order: Order) -> str:
    lines = [
        "RESONANCE",
        "WHOLESALE STOCK LICENCE",
        "",
        f"Shop: {order.shop}",
        f"Shop email: {order.email}",
        f"Licence date: {order.date}",
        f"Order: {order.total_copies} wholesale copies",
    ]
    for tier, count, unit_cents, line_cents in line_items(order):
        lines.append(
            f"  {tier}: {count} copies at {money(unit_cents)} each = {money(line_cents)}"
        )
    lines.extend(
        [
            f"Wholesale total: {money(order.total_cents)} USD",
            "",
            "FILES ALLOWED",
            (
                "The shop may supply the copies it ordered to customers in its shop using "
                "only the tier files listed here:"
            ),
        ]
    )
    for tier in order.ordered_tiers:
        cfg = TIERS[tier]
        lines.append(
            f"- {tier}: {order.counts[tier]} copies. Allowed files: {cfg['licence']} "
            f"ZIP: {cfg['zip']}."
        )
    lines.extend(
        [
            "No other Resonance tier files are allowed under this licence.",
            "",
            "DEMO COPIES",
            demo_copies_line(order),
            "",
            "LICENCE TERMS",
        ]
    )
    for number, term in enumerate(LICENCE_TERMS, start=1):
        lines.append(f"{number}. {term}")
    lines.extend(
        [
            "",
            f"Questions about this licence: {HELP_EMAIL}",
            f"Shops page: {SHOPS_URL}",
        ]
    )
    text = "\n".join(lines) + "\n"
    if has_forbidden_dash(text):
        raise WholesaleOrderError("Licence note text contains an em dash or en dash.")
    return text


def register_fonts() -> dict[str, str]:
    """Register Barlow fonts when present; fall back to built-in PDF fonts."""
    candidates = {
        "Barlow": "Barlow-Regular.ttf",
        "Barlow-Md": "Barlow-Medium.ttf",
        "Barlow-Sb": "Barlow-SemiBold.ttf",
        "Barlow-B": "Barlow-Bold.ttf",
        "BarlowC-B": "BarlowCondensed-Bold.ttf",
        "BarlowC-X": "BarlowCondensed-ExtraBold.ttf",
    }
    try:
        for font_name, filename in candidates.items():
            path = FONT_DIR / filename
            if not path.is_file():
                raise FileNotFoundError(filename)
            if font_name not in pdfmetrics.getRegisteredFontNames():
                pdfmetrics.registerFont(TTFont(font_name, str(path)))
        pdfmetrics.registerFontFamily(
            "Barlow",
            normal="Barlow",
            bold="Barlow-B",
            italic="Barlow",
            boldItalic="Barlow-B",
        )
        for alias in ("Barlow-Md", "Barlow-Sb", "Barlow-B", "BarlowC-B", "BarlowC-X"):
            pdfmetrics.registerFontFamily(
                alias, normal=alias, bold=alias, italic=alias, boldItalic=alias
            )
        return {
            "regular": "Barlow",
            "medium": "Barlow-Md",
            "semibold": "Barlow-Sb",
            "bold": "Barlow-B",
            "cond_bold": "BarlowC-B",
            "cond_x": "BarlowC-X",
        }
    except (OSError, TTFError, ValueError):
        return {
            "regular": "Helvetica",
            "medium": "Helvetica",
            "semibold": "Helvetica-Bold",
            "bold": "Helvetica-Bold",
            "cond_bold": "Helvetica-Bold",
            "cond_x": "Helvetica-Bold",
        }


def build_licence_pdf(order: Order, path: Path) -> None:
    """Write the one-page licence note PDF with embedded Barlow fonts."""
    fonts = register_fonts()
    ink = colors.HexColor("#070D1D")
    gold = colors.HexColor("#F2B84B")
    teal = colors.HexColor("#0B7F78")
    muted = colors.HexColor("#5A677C")
    paper = colors.HexColor("#FAF6EC")
    line_color = colors.HexColor("#D8CFBC")
    white = colors.HexColor("#FFFFFF")

    body = ParagraphStyle(
        "body",
        fontName=fonts["regular"],
        fontSize=9.8,
        leading=13.6,
        textColor=ink,
        spaceAfter=3,
    )
    small = ParagraphStyle(
        "small",
        fontName=fonts["regular"],
        fontSize=8.2,
        leading=11.2,
        textColor=muted,
    )
    label = ParagraphStyle(
        "label",
        fontName=fonts["semibold"],
        fontSize=7.6,
        leading=10,
        textColor=muted,
    )
    value = ParagraphStyle(
        "value",
        fontName=fonts["semibold"],
        fontSize=10,
        leading=13,
        textColor=ink,
    )
    section = ParagraphStyle(
        "section",
        fontName=fonts["cond_bold"],
        fontSize=10.2,
        leading=12,
        textColor=teal,
        spaceBefore=8,
        spaceAfter=3,
    )
    term_style = ParagraphStyle(
        "term",
        fontName=fonts["regular"],
        fontSize=9.3,
        leading=12.8,
        leftIndent=13,
        firstLineIndent=-13,
        textColor=ink,
        spaceAfter=2.4,
    )
    table_head = ParagraphStyle(
        "thead",
        fontName=fonts["cond_bold"],
        fontSize=8.2,
        leading=10,
        textColor=muted,
    )
    table_cell = ParagraphStyle(
        "tcell",
        fontName=fonts["semibold"],
        fontSize=9.2,
        leading=12,
        textColor=ink,
    )
    table_total = ParagraphStyle(
        "ttotal",
        fontName=fonts["bold"],
        fontSize=9.4,
        leading=12,
        textColor=ink,
    )
    brand_style = ParagraphStyle(
        "brand", fontName=fonts["semibold"], fontSize=8.4, leading=10.4, textColor=gold
    )
    title_style = ParagraphStyle(
        "title",
        fontName=fonts["cond_x"],
        fontSize=20,
        leading=22,
        textColor=white,
    )

    page_width, _ = A4
    margin = 17 * mm
    content_width = page_width - 2 * margin

    header = Table(
        [
            [
                [
                    Paragraph("RESONANCE", brand_style),
                    Spacer(1, 1.5),
                    Paragraph("WHOLESALE STOCK LICENCE", title_style),
                ]
            ]
        ],
        colWidths=[content_width],
    )
    header.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), ink),
                ("LEFTPADDING", (0, 0), (-1, -1), 12),
                ("RIGHTPADDING", (0, 0), (-1, -1), 12),
                ("TOPPADDING", (0, 0), (-1, -1), 10),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
            ]
        )
    )

    details = Table(
        [
            [
                Paragraph("SHOP", label),
                Paragraph(xml_escape(order.shop), value),
                Paragraph("LICENCE DATE", label),
                Paragraph(xml_escape(order.date), value),
            ],
            [
                Paragraph("SHOP EMAIL", label),
                Paragraph(xml_escape(order.email), value),
                Paragraph("WHOLESALE TOTAL", label),
                Paragraph(f"{money(order.total_cents)} USD", value),
            ],
            [
                Paragraph("ORDER", label),
                Paragraph(f"{order.total_copies} wholesale copies", value),
                Paragraph("PRICE BASIS", label),
                Paragraph("50% of listed retail", value),
            ],
        ],
        colWidths=[
            content_width * 0.14,
            content_width * 0.42,
            content_width * 0.19,
            content_width * 0.25,
        ],
    )
    details.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), paper),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("LEFTPADDING", (0, 0), (-1, -1), 8),
                ("RIGHTPADDING", (0, 0), (-1, -1), 6),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
                ("LINEBELOW", (0, 0), (-1, -1), 0.4, line_color),
            ]
        )
    )

    order_rows = [
        [
            Paragraph("TIER", table_head),
            Paragraph("COPIES", table_head),
            Paragraph("WHOLESALE EACH", table_head),
            Paragraph("LINE TOTAL", table_head),
        ]
    ]
    for tier, count, unit_cents, line_cents in line_items(order):
        order_rows.append(
            [
                Paragraph(tier, table_cell),
                Paragraph(str(count), table_cell),
                Paragraph(money(unit_cents), table_cell),
                Paragraph(money(line_cents), table_cell),
            ]
        )
    order_rows.append(
        [
            Paragraph("TOTAL", table_total),
            Paragraph(str(order.total_copies), table_total),
            Paragraph("", table_total),
            Paragraph(f"{money(order.total_cents)} USD", table_total),
        ]
    )
    order_table = Table(
        order_rows,
        colWidths=[
            content_width * 0.28,
            content_width * 0.18,
            content_width * 0.26,
            content_width * 0.28,
        ],
    )
    order_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), paper),
                ("LINEBELOW", (0, 0), (-1, 0), 0.6, ink),
                ("LINEBELOW", (0, 1), (-1, -1), 0.3, line_color),
                ("LINEABOVE", (0, -1), (-1, -1), 0.8, ink),
                ("ALIGN", (1, 0), (-1, -1), "RIGHT"),
                ("LEFTPADDING", (0, 0), (-1, -1), 6),
                ("RIGHTPADDING", (0, 0), (-1, -1), 6),
                ("TOPPADDING", (0, 0), (-1, -1), 4),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ]
        )
    )

    story = [
        header,
        Spacer(1, 8),
        details,
        Paragraph("COPIES ORDERED", section),
        order_table,
        Paragraph("FILES ALLOWED", section),
        Paragraph(
            "The shop may supply the copies it ordered to customers in its shop using "
            "only the tier files listed here:",
            body,
        ),
    ]
    for tier in order.ordered_tiers:
        cfg = TIERS[tier]
        story.append(
            Paragraph(
                f"<b>{tier}: {order.counts[tier]} copies.</b> {xml_escape(cfg['licence'])} "
                f"ZIP: {xml_escape(cfg['zip'])}.",
                body,
            )
        )
    story.extend(
        [
            Paragraph(
                "No other Resonance tier files are allowed under this licence.", body
            ),
            Paragraph("DEMO COPIES", section),
            Paragraph(demo_copies_line(order), body),
            Paragraph("LICENCE TERMS", section),
        ]
    )
    for number, term in enumerate(LICENCE_TERMS, start=1):
        story.append(Paragraph(f"{number}. {term}", term_style))
    story.extend(
        [
            Spacer(1, 8),
            Paragraph(
                f"Questions about this licence: {HELP_EMAIL}. "
                f"Shops page: {xml_escape(SHOPS_URL)}",
                small,
            ),
        ]
    )

    doc = SimpleDocTemplate(
        str(path),
        pagesize=A4,
        leftMargin=margin,
        rightMargin=margin,
        topMargin=14 * mm,
        bottomMargin=13 * mm,
        title=f"Resonance wholesale stock licence - {order.shop}",
        author="Resonance",
        subject=(
            f"Wholesale stock licence for {order.shop}: {order.total_copies} copies, "
            f"{money(order.total_cents)} USD. No income promise."
        ),
    )
    doc.build(story)


def shop_slug(shop: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", shop.lower()).strip("-")
    return slug or "shop"


def source_plan(order: Order, downloads_dir: Path) -> dict[str, Path]:
    """Return the source file path for each name to copy into the order folder."""
    copies: dict[str, Path] = {}
    for tier in order.ordered_tiers:
        cfg = TIERS[tier]
        for folder in cfg["folders"]:
            folder_path = downloads_dir / folder
            if not folder_path.is_dir():
                raise OrderFileError(f"Missing tier folder: {folder_path}")
            pdfs = sorted(
                path
                for path in folder_path.iterdir()
                if path.is_file() and path.suffix.lower() == ".pdf"
            )
            if not pdfs:
                raise OrderFileError(f"No tier PDFs found in: {folder_path}")
            for path in pdfs:
                previous = copies.get(path.name)
                if previous is not None and previous != path:
                    raise OrderFileError(
                        f"Two tier files have the same name: {path.name}"
                    )
                copies[path.name] = path
    for tier in order.ordered_tiers:
        zip_path = downloads_dir / "zips" / TIERS[tier]["zip"]
        copies[zip_path.name] = zip_path
    for name in SHOP_PRINT_FILES:
        preferred = downloads_dir / name
        copies[name] = preferred if preferred.is_file() else ROOT / "public" / name
    return copies


def validate_sources(copies: dict[str, Path]) -> None:
    for path in copies.values():
        if not path.is_file():
            raise OrderFileError(f"Missing source file: {path}")
        if path.suffix.lower() == ".pdf":
            with path.open("rb") as handle:
                if handle.read(5) != b"%PDF-":
                    raise OrderFileError(f"Not a PDF file: {path}")
        elif path.suffix.lower() == ".zip":
            if not zipfile.is_zipfile(path):
                raise OrderFileError(f"Not a ZIP file: {path}")
            try:
                with zipfile.ZipFile(path) as archive:
                    bad = archive.testzip()
            except zipfile.BadZipFile as exc:
                raise OrderFileError(f"Bad ZIP file: {path} ({exc})") from exc
            if bad is not None:
                raise OrderFileError(f"Bad file inside ZIP: {path} ({bad})")


def build_order(
    shop: str,
    email: str,
    entries: list[str],
    out_dir: Path,
    date_raw: str | None = None,
    downloads_dir: Path | None = None,
) -> OrderResult:
    order = validate_order(shop, email, entries, date_raw)
    downloads = downloads_dir or DEFAULT_DOWNLOADS
    copies = source_plan(order, downloads)
    validate_sources(copies)
    target = out_dir
    if target.exists():
        raise OrderFileError(f"Output folder already exists: {target}")
    parent = target.parent
    parent.mkdir(parents=True, exist_ok=True)
    tmp_path = Path(tempfile.mkdtemp(prefix=".wholesale-order-", dir=parent))
    try:
        for name, source in sorted(copies.items()):
            shutil.copyfile(source, tmp_path / name)
        note_text = licence_note_text(order)
        (tmp_path / "licence-note.txt").write_text(
            note_text, encoding="utf-8", newline="\n"
        )
        build_licence_pdf(order, tmp_path / "licence-note.pdf")
        reply_text = reply_email(order)
        files = tuple(
            sorted(
                (path.name, path.stat().st_size)
                for path in tmp_path.iterdir()
                if path.is_file()
            )
        )
        total_bytes = sum(size for _, size in files)
        tmp_path.rename(target)
    except Exception:
        shutil.rmtree(tmp_path, ignore_errors=True)
        raise
    return OrderResult(
        order=order,
        out_dir=target,
        reply_email=reply_text,
        files=files,
        total_bytes=total_bytes,
    )


def format_result(result: OrderResult) -> str:
    order = result.order
    lines = [
        "Resonance wholesale order ready.",
        f"Shop: {order.shop} <{order.email}>",
        f"Order: {order_summary(order)} = {order.total_copies} copies",
        f"Wholesale total: {money(order.total_cents)} USD",
        "",
        "----- REPLY EMAIL -----",
        result.reply_email.rstrip("\n"),
        "----- END REPLY EMAIL -----",
        "",
        f"Output folder: {result.out_dir}",
        (
            f"Files ready to attach ({len(result.files)} files, "
            f"{result.total_bytes:,} bytes):"
        ),
    ]
    for name, size in result.files:
        lines.append(f"- {name} ({size:,} bytes)")
    lines.append(
        f"Total folder size: {result.total_bytes:,} bytes ({len(result.files)} files)"
    )
    return "\n".join(lines)


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Check one Resonance wholesale order, print the reply email, write the "
            "licence note and copy the order files into one folder."
        ),
        epilog=(
            "Tiers: CREW $4.50, ARCHITECT $7.50, BROADCAST $12.50 (wholesale, 50% of "
            "listed retail). Minimum 10 copies, mix any tiers."
        ),
    )
    parser.add_argument("--shop", required=True, help="Shop name from the order")
    parser.add_argument(
        "--email", required=True, help="Shop email address from the order"
    )
    parser.add_argument(
        "--out",
        default="",
        help=(
            "New folder for this order. Default: orders/wholesale/<shop-slug>-<date>"
        ),
    )
    parser.add_argument(
        "--date",
        default="",
        help="Licence date as YYYY-MM-DD. Default: today.",
    )
    parser.add_argument(
        "counts",
        nargs="*",
        metavar="TIER=COUNT",
        help="Copies per tier, for example CREW=4 ARCHITECT=4 BROADCAST=2",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    try:
        order = validate_order(args.shop, args.email, args.counts, args.date)
        if args.out:
            out_dir = Path(args.out)
        else:
            out_dir = DEFAULT_ORDERS_DIR / f"{shop_slug(order.shop)}-{order.date}"
        downloads_env = os.environ.get("RESONANCE_DOWNLOADS_DIR")
        downloads = Path(downloads_env) if downloads_env else DEFAULT_DOWNLOADS
        result = build_order(
            shop=args.shop,
            email=args.email,
            entries=args.counts,
            out_dir=out_dir,
            date_raw=args.date,
            downloads_dir=downloads,
        )
    except OrderInputError as exc:
        for message in exc.messages:
            print(message, file=sys.stderr)
        return 2
    except OrderFileError as exc:
        print(str(exc), file=sys.stderr)
        return 1
    print(format_result(result))
    return 0


if __name__ == "__main__":
    sys.exit(main())
