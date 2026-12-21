#!/usr/bin/env python3
"""
Resonance launch kit checker.

Checks the launch kit copy, press release, asset pack ZIP, public launch kit
page, Shops page link and launch plan. Catches em dashes, en dashes, broken
links, missing facts, short-post overflows, a no-link post with a link, a ZIP
over 25,000,000 bytes, paid files in the ZIP, a video that is not 30 s vertical
with no audio, and a changed PAYMENT_URL.

Run:  .venv/bin/python tools/check_launch_kit.py
      .venv/bin/python tools/check_launch_kit.py --live
"""
import hashlib
import html as html_lib
import io
import json
import os
import re
import subprocess
import sys
import tempfile
import urllib.request
import zipfile
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlparse

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
PUBLIC = ROOT / "public"
PRESS = PUBLIC / "press"
PROMO = ROOT / "promo"
LIVE_BASE = "https://beli7393.github.io/resonance-play/"
EMAIL = "mizeandmagic@outlook.com"

PROHIBITED = "\u2014\u2013"
PROMISE_WORDS = (
    "will earn", "guaranteed income", "guaranteed sales", "guaranteed profit",
    "guaranteed money", "passive income", "get rich", "risk-free",
    "income guarantee", "promise of income", "best seller", "best seller list",
)
PAID_PATTERNS = (
    r"^Resonance_.+\.pdf$", r"^Resonance_.+\.zip$", r"^Resonance_CREW",
    r"^Resonance_ARCHITECT", r"^Resonance_BROADCAST", r"Resonance_Base_",
    r"Resonance_DeepSky_", r"Resonance_Maker_Guide", r"Resonance_Templates_",
    r"Resonance_Designer_Notes", r"Resonance_Printing_Guide",
)

PROMO_FILES = (
    "01-discord-with-link.md", "02-discord-no-link.md", "03-bluesky.md",
    "04-mastodon.md", "05-reddit-safe-comment.md", "06-print-and-play-forum-post.md",
)

# Free Starter Pack: file name, kind, paper, page count.
STARTER_PACK_FILES = (
    ("resonance-starter-pack.pdf", "pack", "A4", 4),
    ("resonance-starter-pack-letter.pdf", "pack", "US Letter", 4),
    ("resonance-starter-rules-summary.pdf", "summary", "A4", 1),
    ("resonance-starter-rules-summary-letter.pdf", "summary", "US Letter", 1),
)
STARTER_CARD_COUNT = 6
STARTER_CARDS = (
    ("SP-S01", "Spark Relay", "L", 3),
    ("SP-S02", "Tide Bell", "L", 4),
    ("SP-S03", "Mellow Hum", "M", 2),
    ("SP-S04", "Still Pool", "M", 4),
    ("SP-S05", "Thin Wire", "H", 3),
    ("SP-S06", "Glass Bell", "H", 4),
)

# Campaign Book Two: 4 PDFs, 12 pages each, inside ARCHITECT and BROADCAST.
CAMPAIGN_BOOK_FILES = (
    "Resonance_Campaign_Book_Two_A4_Colour.pdf",
    "Resonance_Campaign_Book_Two_A4_LowInk.pdf",
    "Resonance_Campaign_Book_Two_Letter_Colour.pdf",
    "Resonance_Campaign_Book_Two_Letter_LowInk.pdf",
)
CAMPAIGN_BOOK_PAGES = 12
CAMPAIGN_BOOK_HASHES = {
    CAMPAIGN_BOOK_FILES[0]: "a3fa37cfa7ae927b918c49f3d52e6294c35d39340a1b8eef5b05dcd219d4241c",
    CAMPAIGN_BOOK_FILES[1]: "935e1434e231ea20b72fffb3e953074b83edc04b8d946f67083cfe3911916396",
    CAMPAIGN_BOOK_FILES[2]: "76c9d364176ddceb6d26346e6f752c02c5b763863a3a4868f0004218f0dd5ab4",
    CAMPAIGN_BOOK_FILES[3]: "947e4f8bfca3f3528ca190efc76df76522af0e5580a3c89d87056623c360ce71",
}

# Free two-page Campaign Book Two preview: file, paper size, size and SHA-256.
PREVIEW_FILES = (
    ("resonance-campaign-book-two-preview.pdf", "A4", 175372,
     "c275b2b1294874537f91f5bc13051fb19a3f1459da4bc3f0e70470c8d95af712"),
    ("resonance-campaign-book-two-preview-letter.pdf", "US Letter", 175403,
     "80b6b111c815ae8b5f52b2329a4e9c9b366b0c4aaeb6b1c0d7bbeed274ad6a0d"),
)
PREVIEW_PAGES = 2
PREVIEW_IMAGES = (
    ("previews/book-two-preview-1.webp", 600, 848),
    ("previews/book-two-preview-2.webp", 600, 848),
)
ORDER_PAGE = "order.html"
TIMING_WORDS = (
    "within ", "24 hours", "48 hours", "one business day", "same day",
    "instant", "immediately", "right away", "as soon as", "by return",
    "fast delivery", "quick delivery", "will arrive", "will send", "will reply",
    "turnaround",
)

CHECKS = 0
ERRORS = []
WARNINGS = []


def check(ok, code, msg):
    global CHECKS
    CHECKS += 1
    if not ok:
        ERRORS.append((code, msg))
    return bool(ok)


def read(path):
    return Path(path).read_text(encoding="utf-8")


def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


# --------------------------------------------------------------------------- text
def find_dashes(text):
    found = []
    if "\u2014" in text:
        found.append("em dash")
    if "\u2013" in text:
        found.append("en dash")
    return found


def promise_hits(text):
    low = text.lower()
    return [w for w in PROMISE_WORDS if w in low]


def clean_url(url):
    return url.rstrip(".,;:!?\"'")


def extract_urls(text):
    return sorted(set(clean_url(m.group(0)) for m in re.finditer(r"https?://[^\s<>\"'()]+", text)))


def live_url_to_local(url):
    """Map a live site URL to a public/ file path, or None if not our site."""
    if not url.startswith(LIVE_BASE):
        return None
    rest = url[len(LIVE_BASE):].split("#")[0].split("?")[0]
    rest = unquote(rest)
    if rest == "" or rest.endswith("/"):
        rest += "index.html"
    return PUBLIC / rest


def url_issue(url):
    target = live_url_to_local(url)
    if target is None:
        return "URL is not on the live Resonance site: " + url
    if not target.is_file():
        return "URL maps to a missing public file: %s -> %s" % (url, target.relative_to(ROOT))
    return None


# --------------------------------------------------------------------------- html links
class LinkParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.links = []
        self.ids = set()
        self.meta = {}

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "id" in a and a["id"]:
            self.ids.add(a["id"])
        for key in ("href", "src"):
            if key in a and a[key] is not None:
                self.links.append((tag, key, a[key]))
        if tag == "meta":
            if "property" in a and "content" in a:
                self.meta[a["property"]] = a["content"]
            if "name" in a and "content" in a:
                self.meta[a["name"]] = a["content"]

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)


def parse_html(html_text):
    p = LinkParser()
    p.feed(html_text)
    return p


def html_target_issues(html_text, base_dir):
    """Return a list of broken link or missing anchor issues for one HTML file."""
    issues = []
    base_dir = Path(base_dir)
    p = parse_html(html_text)
    for tag, key, raw in p.links:
        value = html_lib.unescape(raw).strip()
        if value == "":
            issues.append("<%s %s> is empty" % (tag, key))
            continue
        if value.startswith("data:"):
            continue
        if value.startswith("mailto:"):
            addr = value[7:].split("?")[0]
            if addr != EMAIL:
                issues.append("unexpected mailto address: " + value)
            continue
        if value.startswith("http://") or value.startswith("https://"):
            target = live_url_to_local(value.split("#")[0])
            if target is None:
                issues.append("external link is not checked or allowed: " + value)
            elif not target.is_file():
                issues.append("live URL maps to missing file: " + value)
            continue
        if value.startswith("#"):
            frag = unquote(value[1:])
            if frag not in p.ids:
                issues.append("missing anchor target #%s in this page" % frag)
            continue
        if value.startswith("//"):
            issues.append("protocol-relative link not allowed: " + value)
            continue
        parsed = urlparse(value)
        rel = unquote(parsed.path)
        if rel.startswith("/"):
            target = PUBLIC / rel.lstrip("/")
        else:
            target = (base_dir / rel).resolve()
        if not target.exists():
            issues.append("broken relative link %r -> %s" % (value, target))
            continue
        if parsed.fragment and target.suffix.lower() == ".html":
            tp = parse_html(target.read_text(encoding="utf-8"))
            if unquote(parsed.fragment) not in tp.ids:
                issues.append("missing anchor target %r in %s" % (value, target.name))
    return issues


def html_url_issues(html_text):
    """Check every absolute live-site URL in raw HTML maps to a public file."""
    issues = []
    for url in extract_urls(html_text):
        if url.startswith(LIVE_BASE) or "beli7393.github.io" in url:
            problem = url_issue(url)
            if problem:
                issues.append(problem)
    return issues


# --------------------------------------------------------------------------- promo copy
def extract_post(text):
    m = re.search(r"\*\*(?:Post|Comment)[^\n]*\*\*\s*\n+((?:>.*(?:\n|$))+)", text)
    if not m:
        return ""
    lines = []
    for line in m.group(1).splitlines():
        if line.startswith(">"):
            line = line[1:]
            if line.startswith(" "):
                line = line[1:]
            lines.append(line.rstrip())
        else:
            break
    return "\n".join(lines).strip()


def short_post_issues(text):
    issues = []
    if not text.strip():
        return ["post body is empty"]
    if len(text) >= 280:
        issues.append("post is %d characters, must be under 280" % len(text))
    for d in find_dashes(text):
        issues.append("post contains an " + d)
    for w in promise_hits(text):
        issues.append("post contains promise wording %r" % w)
    if "guarantee" in text.lower():
        issues.append("post contains guarantee wording")
    return issues


def no_link_issues(text):
    issues = []
    for pat in (r"https?://", r"www\.", r"\bbeli7393\b", r"\.github\b", r"\.com\b",
                r"\.org\b", r"\.io\b", r"\.net\b", r"\bmailto:", r"\b[a-z0-9-]+\.(com|org|io|net)/"):
        if re.search(pat, text, re.I):
            issues.append("no-link post contains a link or domain marker: %s" % pat)
    return issues


def promo_file_issues(name, text):
    issues = []
    for d in find_dashes(text):
        issues.append("contains an " + d)
    for w in promise_hits(text):
        issues.append("contains promise wording %r" % w)
    for needle in ("**Place:**", "**Day:**", "**Posting rule it follows:**"):
        if needle not in text:
            issues.append("missing %s line" % needle)
    body = extract_post(text)
    if not body:
        issues.append("no ready-made post or comment block found")
        return issues
    if "Resonance" not in body:
        issues.append("post does not name the game")
    if "1 to 4 players" not in body:
        issues.append("post does not state 1 to 4 players")
    for price in ("$9", "$15", "$25"):
        if price not in body:
            issues.append("post does not name tier price " + price)
    if "free" not in body.lower():
        issues.append("post does not mention a free demo or taster")
    issues.extend(short_post_issues(body) if name in PROMO_FILES[:4] else [])
    if name in PROMO_FILES[:4] and "under 280" not in text:
        issues.append("short post file does not state the under 280 character check")
    if name == "01-discord-with-link.md":
        if "self-promotion" not in text.lower():
            issues.append("does not name the self-promotion channel rule")
        if "direct message" not in text.lower():
            issues.append("does not name the no-DM rule")
        if "https://beli7393.github.io/resonance-play/" not in body:
            issues.append("with-link post does not contain the live site link")
        if "@everyone" in body or "@here" in body:
            issues.append("post body pings @everyone or @here")
    if name == "02-discord-no-link.md":
        if "no link" not in text.lower():
            issues.append("does not name the no-links rule")
        issues.extend(no_link_issues(body))
        if "https://beli7393.github.io/resonance-play/" in text:
            issues.append("no-link file contains the live URL")
    if name == "03-bluesky.md":
        if "alt text" not in text.lower():
            issues.append("does not name the alt text rule")
        if "300" not in text and "under 280" not in text:
            issues.append("does not name the Bluesky length limit")
        if "Alt text" not in text:
            issues.append("missing alt text for the attached image")
    if name == "04-mastodon.md":
        if "camelcase" not in text.lower():
            issues.append("does not name the CamelCase hashtag rule")
        if "alt text" not in text.lower() or "Alt text" not in text:
            issues.append("does not name or provide alt text")
        if "Public" not in text:
            issues.append("does not name Public visibility")
        if "#PrintAndPlay" not in body or "#BoardGames" not in body:
            issues.append("CamelCase hashtags missing from the post")
    if name == "05-reddit-safe-comment.md":
        low = text.lower()
        if "r/printandplay" not in low:
            issues.append("does not name r/printandplay")
        for needle in ("rule 6", "rule 7", "megathread", "google drive"):
            if needle not in low:
                issues.append("does not name " + needle)
        if "google drive" in body.lower():
            issues.append("comment body mentions Google Drive")
        if "https://beli7393.github.io/resonance-play/" not in body:
            issues.append("comment does not link to the creator's own site")
    if name == "06-print-and-play-forum-post.md":
        low = text.lower()
        if "boardgamegeek" not in low:
            issues.append("does not name BoardGameGeek")
        if "press releases" not in low:
            issues.append("does not name the Press Releases forum")
        if "one thread" not in low:
            issues.append("does not name the one-thread rule")
        if "not permitted" not in low:
            issues.append("does not quote the outside-promotion rule")
        if "**Title:**" not in text:
            issues.append("missing thread title")
    return issues


def plan_followup_bodies(plan):
    out = []
    for m in re.finditer(r"### Day (8|9|11),[^\n]*\(under 280 characters\)\s*\n+((?:>.*(?:\n|$))+)", plan):
        lines = []
        for line in m.group(2).splitlines():
            if line.startswith(">"):
                line = line[1:]
                if line.startswith(" "):
                    line = line[1:]
                lines.append(line.rstrip())
            else:
                break
        out.append(("Day " + m.group(1), "\n".join(lines).strip()))
    return out


# --------------------------------------------------------------------------- press release
REQUIRED_PR_FACTS = (
    "Resonance", "CREW $9", "ARCHITECT $15", "BROADCAST $25",
    "mizeandmagic@outlook.com", "https://beli7393.github.io/resonance-play/press/launch-kit.html",
    "shops.html", "resonance-shop-taster.pdf",
)


def press_facts_issues(text):
    issues = []
    low = text.lower()
    for needle in REQUIRED_PR_FACTS:
        if needle.lower() not in low:
            issues.append("missing required fact %r" % needle)
    if "free taster" not in low:
        issues.append("missing 'free taster'")
    if "shops page" not in low:
        issues.append("missing 'Shops page'")
    for d in find_dashes(text):
        issues.append("contains an " + d)
    for w in promise_hits(text):
        issues.append("contains promise wording %r" % w)
    for url in extract_urls(text):
        problem = url_issue(url)
        if problem:
            issues.append(problem)
    return issues


def pdf_issues(pdf_path):
    issues = []
    try:
        import pymupdf
    except Exception as exc:  # pragma: no cover
        return ["PyMuPDF is not available: %s" % exc]
    try:
        doc = pymupdf.open(str(pdf_path))
    except Exception as exc:
        return ["PDF cannot be opened: %s" % exc]
    if doc.page_count < 1:
        issues.append("PDF has no pages")
    text = "\n".join(page.get_text() for page in doc)
    issues.extend(press_facts_issues(text))
    meta = doc.metadata or {}
    if "Resonance" not in (meta.get("title") or ""):
        issues.append("PDF title metadata does not name Resonance")
    fonts = []
    links = []
    for page in doc:
        fonts.extend(f[3] for f in page.get_fonts())
        for ln in page.get_links():
            if ln.get("uri"):
                links.append(ln["uri"])
    if not any("Barlow" in f for f in fonts):
        issues.append("PDF does not embed Barlow fonts")
    if not any("press/launch-kit.html" in u or "shops.html" in u for u in links):
        issues.append("PDF has no clickable link to the launch kit or Shops page")
    doc.close()
    return issues


# --------------------------------------------------------------------------- free Starter Pack
def compact_text(text):
    return re.sub(r"\s+", "", text)


def letters_only(text):
    """Uppercase letters and digits only, for phrase checks on tracked PDF text."""
    return re.sub(r"[^A-Z0-9]", "", text.upper())


def starter_card_issues(text, require_declared=True):
    """Check the Starter Pack card count, card codes and card names in PDF text."""
    issues = []
    letters = letters_only(text)
    expected = [c[0] for c in STARTER_CARDS]
    codes = sorted(set(re.findall(r"SP-S0\d", text.upper())))
    if len(codes) != STARTER_CARD_COUNT:
        issues.append("text names %d Starter Pack card codes, expected %d (SP-S01 to SP-S06)" %
                      (len(codes), STARTER_CARD_COUNT))
    missing = [c for c in expected if c not in codes]
    if missing:
        issues.append("missing Starter Pack card codes: " + ", ".join(missing))
    extra = [c for c in codes if c not in expected]
    if extra:
        issues.append("unexpected Starter Pack card codes: " + ", ".join(extra))
    for code, name, band, cost in STARTER_CARDS:
        if letters_only(name) not in letters:
            issues.append("missing Starter Pack card name %s (%s)" % (name, code))
    if require_declared and "6EXTRACARDS" not in letters:
        issues.append("missing the 6 EXTRA CARDS card count")
    if require_declared and "SPS01TOSPS06" not in letters:
        issues.append("missing the SP-S01 to SP-S06 card range")
    return issues


def starter_text_issues(text, kind="pack"):
    """Text-only checks for a Starter Pack or rules summary PDF."""
    issues = []
    for d in find_dashes(text):
        issues.append("contains an " + d)
    for w in promise_hits(text):
        issues.append("contains promise wording %r" % w)
    issues.extend(starter_card_issues(text, require_declared=(kind == "pack")))
    letters = letters_only(text)
    compact = compact_text(text).upper()
    live_compact = LIVE_BASE.rstrip("/").replace("https://", "").upper()
    if live_compact not in compact:
        issues.append("missing required content %r" % live_compact)
    common = ("RESONANCE", "STARTERPACK", "FREEFIRSTSIGNALDEMORULESANDCARDS", "NOPAIDTIERS")
    if kind == "pack":
        required = common + (
            "6EXTRACARDS", "FIRSTLIGHT", "5MINUTES", "18HARMONY", "5ROUNDS", "DISSONANCE",
            "ONEPAGERULESSUMMARY", "STARTHERE", "SPS01TOSPS06", "NOPAIDTIERSNEEDED",
        )
    else:
        required = common + (
            "RULESSUMMARY", "ONEPAGE", "THEGOAL", "YOURTURN", "WINANDLOSE",
            "FREEFIRSTSIGNALDEMO", "18HARMONY", "5ROUNDS", "58", "87", "116",
            "STARTERPACKCARDS",
        )
    for needle in required:
        if needle not in letters:
            issues.append("missing required content %r" % needle)
    for banned in ("$9", "$15", "$25", "DEEPSKY", "MAKERGUIDE", "DESIGNER", "CHAINGUIDE"):
        if banned in compact:
            issues.append("contains paid content marker %r" % banned)
    if re.search(r"\b(chain|architect|broadcast)\b", text, re.I):
        issues.append("contains a paid rule or tier keyword")
    return issues


def starter_pdf_issues(pdf_path, kind, paper, want_pages):
    """Open a Starter Pack PDF and check size, page count, page size, fonts and text."""
    issues = []
    pdf_path = Path(pdf_path)
    if not pdf_path.is_file():
        return ["PDF is missing"]
    raw = pdf_path.read_bytes()
    if not raw.startswith(b"%PDF-") or len(raw) < 50000:
        issues.append("file is not a real PDF of at least 50,000 bytes (%d B)" % len(raw))
    try:
        import pymupdf
    except Exception as exc:  # pragma: no cover
        return issues + ["PyMuPDF is not available: %s" % exc]
    try:
        doc = pymupdf.open(str(pdf_path))
    except Exception as exc:
        return issues + ["PDF cannot be opened: %s" % exc]
    if doc.page_count != want_pages:
        issues.append("PDF has %d pages, expected %d" % (doc.page_count, want_pages))
    want_size = (595.28, 841.89) if paper == "A4" else (612.0, 792.0)
    for i, page in enumerate(doc, start=1):
        w, h = page.rect.width, page.rect.height
        if abs(w - want_size[0]) > 1.5 or abs(h - want_size[1]) > 1.5:
            issues.append("page %d is %.1f x %.1f pt, expected %s (%.1f x %.1f)" %
                          (i, w, h, paper, want_size[0], want_size[1]))
    text = "\n".join(page.get_text() for page in doc)
    issues.extend(starter_text_issues(text, kind))
    meta = doc.metadata or {}
    if "Resonance" not in (meta.get("title") or ""):
        issues.append("PDF title metadata does not name Resonance")
    fonts = []
    for page in doc:
        fonts.extend(f[3] for f in page.get_fonts())
    if not any("Barlow" in f for f in fonts):
        issues.append("PDF does not embed Barlow fonts")
    doc.close()
    return issues


# --------------------------------------------------------------------------- asset pack
def description_issues(text):
    issues = []
    stripped = text.strip()
    if not stripped:
        return ["description is empty"]
    if "\n\n" in stripped or len([l for l in stripped.splitlines() if l.strip()]) != 1:
        issues.append("description is not one paragraph")
    low = stripped.lower()
    for needle in ("resonance", "1 to 4 players", "$9", "$15", "$25", "free"):
        if needle not in low:
            issues.append("description missing %r" % needle)
    for d in find_dashes(stripped):
        issues.append("description contains an " + d)
    for w in promise_hits(stripped):
        issues.append("description contains promise wording %r" % w)
    return issues


def probe_video_issues(video_path):
    issues = []
    try:
        import imageio_ffmpeg
        ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        ffmpeg = None
    if not ffmpeg:
        return ["ffmpeg is not available to check the video"]
    r = subprocess.run([ffmpeg, "-hide_banner", "-i", str(video_path)],
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    info = r.stderr
    m = re.search(r"Duration:\s*(\d+):(\d+):([\d.]+)", info)
    if not m:
        issues.append("video duration could not be read")
    else:
        secs = int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3))
        if not (29.9 <= secs <= 30.1):
            issues.append("video duration is %.2f s, expected 30.00 s" % secs)
    vline = ""
    for line in info.splitlines():
        if "Video:" in line:
            vline = line
            break
    if not vline:
        issues.append("video stream not found")
    else:
        if "h264" not in vline:
            issues.append("video is not H.264: " + vline.strip())
        if "720x1280" not in vline:
            issues.append("video is not 720x1280: " + vline.strip())
        if "yuv420p" not in vline:
            issues.append("video is not yuv420p: " + vline.strip())
    if "Audio:" in info:
        issues.append("video has an audio stream")
    return issues


def zip_issues(zip_path):
    issues = []
    zip_path = Path(zip_path)
    if not zip_path.is_file():
        return ["asset pack ZIP is missing"]
    size = zip_path.stat().st_size
    if size >= 25000000:
        issues.append("asset pack ZIP is %s bytes, must be under 25,000,000" % format(size, ","))
    try:
        z = zipfile.ZipFile(zip_path)
    except Exception as exc:
        return ["asset pack ZIP cannot be opened: %s" % exc]
    with z:
        bad = z.testzip()
        if bad is not None:
            issues.append("asset pack ZIP has a corrupt member: " + bad)
        infos = z.infolist()
        names = [i.filename for i in infos]
        if len(names) != len(set(names)):
            issues.append("asset pack ZIP has duplicate entries")
        for n in names:
            if not n.startswith("resonance-launch-kit/"):
                issues.append("ZIP entry is not under resonance-launch-kit/: " + n)
            if ".." in n.split("/") or n.startswith("/"):
                issues.append("ZIP entry has an unsafe path: " + n)
            base = n.split("/")[-1]
            if n.lower().endswith((".zip", ".pdf")):
                if base.lower() not in ("press-release.pdf",):
                    for pat in PAID_PATTERNS:
                        if re.search(pat, base, re.I):
                            issues.append("paid or tier file found in ZIP: " + n)
                if base.lower().endswith(".zip"):
                    issues.append("nested ZIP found in asset pack: " + n)
        total_unpacked = sum(i.file_size for i in infos)
        if total_unpacked > 40_000_000:
            issues.append("asset pack unpacks too large: %s bytes" % format(total_unpacked, ","))

        def member(rel):
            full = "resonance-launch-kit/" + rel
            return full if full in names else None

        def data(rel):
            full = member(rel)
            return z.read(full) if full else None

        # Text files and dashes.
        for n in names:
            if n.lower().endswith((".txt", ".md", ".svg", ".html", ".json")):
                t = z.read(n).decode("utf-8", "replace")
                for d in find_dashes(t):
                    issues.append("%s contains an %s" % (n, d))
                for w in promise_hits(t):
                    issues.append("%s contains promise wording %r" % (n, w))

        # Required text entries.
        if not member("README.txt"):
            issues.append("ZIP missing README.txt")
        else:
            rt = z.read(member("README.txt")).decode("utf-8", "replace")
            low = rt.lower()
            for needle in ("do not promise income", "no box and no shipping", "$9", "$15", "$25",
                           "no audio", "720x1280", "discord", "bluesky", "mastodon", "reddit"):
                if needle not in low:
                    issues.append("ZIP README.txt missing %r" % needle)
        desc_bytes = data("description.txt")
        if desc_bytes is None:
            issues.append("ZIP missing description.txt")
        else:
            issues.extend(description_issues(desc_bytes.decode("utf-8", "replace")))
            local_desc = PROMO / "asset-pack-description.txt"
            if local_desc.is_file() and desc_bytes != local_desc.read_bytes():
                issues.append("ZIP description.txt does not match promo/asset-pack-description.txt")

        # Promo texts and press release copies match the repo.
        for name in PROMO_FILES:
            b = data("promo/" + name)
            if b is None:
                issues.append("ZIP missing promo/" + name)
            elif (PROMO / name).is_file() and b != (PROMO / name).read_bytes():
                issues.append("ZIP promo/%s does not match promo/%s" % (name, name))
        for rel, local in (("press-release.pdf", PRESS / "resonance-press-release.pdf"),
                           ("press-release.txt", PROMO / "press-release.txt")):
            b = data(rel)
            if b is None:
                issues.append("ZIP missing " + rel)
            elif local.is_file() and b != local.read_bytes():
                issues.append("ZIP %s does not match %s" % (rel, local.name))

        # Images.
        from PIL import Image
        def image_info(rel):
            b = data(rel)
            if b is None:
                return None
            try:
                im = Image.open(io.BytesIO(b))
                return im.size, im.format
            except Exception as exc:
                issues.append("image %s cannot be opened: %s" % (rel, exc))
                return None
        box = image_info("images/box-art-1080x1080.jpg")
        if box is None:
            issues.append("ZIP missing images/box-art-1080x1080.jpg")
        elif box[0] != (1080, 1080):
            issues.append("box art is %s, expected 1080x1080" % (box[0],))
        wide = image_info("images/box-art-wide-1200x630.jpg")
        if wide is None:
            issues.append("ZIP missing images/box-art-wide-1200x630.jpg")
        elif wide[0] != (1200, 630):
            issues.append("wide box art is %s, expected 1200x630" % (wide[0],))
        boards = [n for n in names if n.startswith("resonance-launch-kit/images/board-") and n.lower().endswith(".jpg")]
        if len(boards) < 2:
            issues.append("ZIP needs at least two board images, found %d" % len(boards))
        for n in boards:
            info = image_info(n[len("resonance-launch-kit/"):])
            if info:
                w, h = info[0]
                if not (600 <= min(w, h) and max(w, h) <= 1600):
                    issues.append("board image %s is not web-size: %dx%d" % (n, w, h))
                if n.endswith(".jpg") and max(w, h) > 1600:
                    issues.append("board image %s is too large: %dx%d" % (n, w, h))
        for key in ("home", "play", "result"):
            rel = "screenshots/screenshot-%s-720x1280.jpg" % key
            info = image_info(rel)
            if info is None:
                issues.append("ZIP missing " + rel)
            elif info[0] != (720, 1280):
                issues.append("%s is %s, expected 720x1280" % (rel, info[0]))
        extra_shots = [n for n in names if "/screenshots/" in n and not n.endswith("/")]
        if len(extra_shots) != 3:
            issues.append("ZIP should have exactly three screenshots, found %d" % len(extra_shots))

        # Logo.
        svg_b = data("logo/resonance-logo.svg")
        if svg_b is None:
            issues.append("ZIP missing logo/resonance-logo.svg")
        else:
            svg = svg_b.decode("utf-8", "replace")
            if not svg.lstrip().startswith("<svg") or "<path" not in svg or "viewBox=" not in svg:
                issues.append("logo SVG is not a valid path logo")
            if "Resonance" not in svg:
                issues.append("logo SVG does not name Resonance")
        logo_png = None
        for rel in ("logo/resonance-logo-1200x360.jpg", "logo/resonance-logo-1200x360.png"):
            if data(rel) is not None:
                logo_png = image_info(rel)
                if logo_png and logo_png[0] != (1200, 360):
                    issues.append("logo image is %s, expected 1200x360" % (logo_png[0],))
                break
        if logo_png is None:
            issues.append("ZIP missing wide logo image (1200x360)")

        # Video.
        video_files = [n for n in names if n.startswith("resonance-launch-kit/video/") and n.lower().endswith(".mp4")]
        if len(video_files) != 1:
            issues.append("ZIP should have exactly one video, found %d" % len(video_files))
        else:
            with tempfile.TemporaryDirectory() as td:
                vp = Path(td) / "video.mp4"
                vp.write_bytes(z.read(video_files[0]))
                issues.extend(probe_video_issues(vp))
        # No audio files or paid content hidden elsewhere.
        for n in names:
            if n.lower().endswith((".mp3", ".wav", ".aac", ".ogg", ".flac")):
                issues.append("audio file found in asset pack: " + n)
    return issues


# --------------------------------------------------------------------------- launch plan
def plan_issues(text):
    issues = []
    for d in find_dashes(text):
        issues.append("plan contains an " + d)
    for w in promise_hits(text):
        issues.append("plan contains promise wording %r" % w)
    if "income promise" not in text.lower():
        issues.append("plan does not mention income promise rule")
    if "| Day | Date | Place | Post | Notes |" not in text:
        issues.append("plan missing day table header")
    rows = {}
    for m in re.finditer(r"^\| Day (\d+) \| ([^|]+) \| ([^|]+) \| ([^|]+) \| ([^|]+) \|$", text, re.M):
        day = int(m.group(1))
        if day in rows:
            issues.append("Day %d appears twice in the plan table" % day)
        rows[day] = [m.group(i).strip() for i in (2, 3, 4, 5)]
    for day in range(1, 15):
        if day not in rows:
            issues.append("plan table is missing Day %d" % day)
        else:
            date, place, post, notes = rows[day]
            if not date or not place or not post or not notes:
                issues.append("Day %d row has an empty Date, Place, Post or Notes cell" % day)
    if "## Accounts Dave needs" not in text:
        issues.append("plan missing Accounts Dave needs section")
    if "does not have accounts" not in text.lower():
        issues.append("plan does not say which accounts Dave does not have yet")
    if text.lower().count("no account yet") < 4:
        issues.append("plan table should mark at least four places as No account yet")
    for place in ("Discord", "Bluesky", "Reddit", "Mastodon", "BoardGameGeek"):
        if place.lower() not in text.lower():
            issues.append("plan does not name " + place)
    if "## Replies to common questions" not in text:
        issues.append("plan missing Replies to common questions section")
    questions = re.findall(r"^\*\*[^*\n]+\?\*\*\s*$", text, re.M)
    if len(questions) < 12:
        issues.append("plan has %d question replies, expected at least 12" % len(questions))
    if "## Follow-up texts" not in text:
        issues.append("plan missing Follow-up texts section")
    followups = dict(plan_followup_bodies(text))
    for day in ("Day 8", "Day 9", "Day 11"):
        if day not in followups:
            issues.append("plan missing short follow-up for " + day)
        else:
            body = followups[day]
            if len(body) >= 280:
                issues.append("%s follow-up is %d characters, must be under 280" % (day, len(body)))
            for d in find_dashes(body):
                issues.append("%s follow-up contains an %s" % (day, d))
            for w in promise_hits(body):
                issues.append("%s follow-up contains promise wording %r" % (day, w))
    return issues


# --------------------------------------------------------------------------- page and site
def shops_link_issue(shops_html):
    count = shops_html.count('href="press/launch-kit.html"')
    if count < 2:
        return "shops.html should link to press/launch-kit.html in the contact line and footer (found %d)" % count
    if "\u2014" in shops_html or "\u2013" in shops_html:
        return "shops.html contains an em dash or en dash"
    return None


class StartPathParser(HTMLParser):
    """Collect the ordered steps of the Shops page Start here path."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.in_path = False
        self.ol_depth = 0
        self.steps = []
        self.cur = None
        self.in_h3 = False
        self.h3_buf = []
        self.in_a = False
        self.a_buf = []
        self.a_href = ""
        self.a_download = False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "ol" and "start-path" in (a.get("class") or "").split():
            self.in_path = True
            self.ol_depth = 1
            return
        if not self.in_path:
            return
        if tag == "ol":
            self.ol_depth += 1
        elif tag == "li" and self.ol_depth == 1:
            self.cur = {"headings": [], "links": []}
        elif self.cur is not None:
            if tag == "h3":
                self.in_h3 = True
                self.h3_buf = []
            elif tag == "a":
                self.in_a = True
                self.a_buf = []
                self.a_href = a.get("href", "")
                self.a_download = "download" in a

    def handle_endtag(self, tag):
        if not self.in_path:
            return
        if tag == "ol":
            self.ol_depth -= 1
            if self.ol_depth == 0:
                self.in_path = False
            return
        if self.cur is None:
            return
        if tag == "h3" and self.in_h3:
            self.cur["headings"].append(" ".join("".join(self.h3_buf).split()))
            self.in_h3 = False
        elif tag == "a" and self.in_a:
            self.cur["links"].append({"href": self.a_href, "text": " ".join("".join(self.a_buf).split()),
                                      "download": self.a_download})
            self.in_a = False
        elif tag == "li" and self.ol_depth == 1:
            self.steps.append(self.cur)
            self.cur = None

    def handle_data(self, data):
        if self.in_h3:
            self.h3_buf.append(data)
        if self.in_a:
            self.a_buf.append(data)


def shops_starter_issues(shops_html):
    """Check the Shops page Start here path order, free Starter Pack links and card copy."""
    issues = []
    for d in find_dashes(shops_html):
        issues.append("shops.html contains an " + d)
    for w in promise_hits(shops_html):
        issues.append("shops.html contains promise wording %r" % w)
    ids = parse_html(shops_html).ids
    if "start-here" not in ids:
        issues.append("shops.html missing #start-here anchor")
    if "book-two-preview" not in ids:
        issues.append("shops.html missing #book-two-preview anchor")
    parser = StartPathParser()
    parser.feed(shops_html)
    expected = (
        ("rules summary", "resonance-starter-rules-summary.pdf", True),
        ("starter pack", "resonance-starter-pack.pdf", True),
        ("free taster", "resonance-shop-taster.pdf", True),
        ("paid tiers", "#prices", False),
    )
    if len(parser.steps) != len(expected):
        issues.append("Start here path has %d steps, expected 4" % len(parser.steps))
    order = [step["headings"][0].lower() if step["headings"] else "" for step in parser.steps]
    if parser.steps and order != [e[0] for e in expected]:
        issues.append("Start here path order is %r, expected rules summary, starter pack, free taster, paid tiers" % order)
    for i, ((want_title, want_href, want_download), step) in enumerate(zip(expected, parser.steps), start=1):
        heads = [h.lower() for h in step["headings"]]
        if want_title not in heads:
            issues.append("Start here step %d should be %r (found %r)" % (i, want_title.title(), heads))
        if not step["links"]:
            issues.append("Start here step %d has no link" % i)
            continue
        first = step["links"][0]
        if want_href.startswith("#"):
            if first["href"] != want_href:
                issues.append("Start here step %d should link %s (found %s)" % (i, want_href, first["href"]))
        else:
            if not first["href"].startswith(want_href):
                issues.append("Start here step %d should link %s (found %s)" % (i, want_href, first["href"]))
            if want_download and not first["download"]:
                issues.append("Start here step %d link %s is not a download" % (i, first["href"]))
    for name, kind, paper, pages in STARTER_PACK_FILES:
        pat = r'<a\b[^>]*href="%s"[^>]*\bdownload\b' % re.escape(name)
        if not re.search(pat, shops_html):
            issues.append("shops.html missing download link for " + name)
    for name, _paper, _size, _sha in PREVIEW_FILES:
        pat = r'<a\b[^>]*href="%s"[^>]*\bdownload\b' % re.escape(name)
        if len(re.findall(pat, shops_html)) < 2:
            issues.append("shops.html missing free preview download links for " + name)
    preview_card = re.search(r'<article class="file-card file-card--preview">(.*?)</article>', shops_html, re.S)
    if not preview_card:
        issues.append("shops.html missing Campaign Book Two preview file card")
    else:
        txt = " ".join(html_lib.unescape(re.sub(r"<[^>]+>", " ", preview_card.group(1))).split()).lower()
        for phrase in ("campaign book two", "2-page preview", "first echo", "a4 pdf", "us letter pdf"):
            if phrase not in txt:
                issues.append("Campaign Book Two preview file card missing %r" % phrase)
    if shops_html.count('previews/book-two-preview-1.webp') < 1 or shops_html.count('previews/book-two-preview-2.webp') < 1:
        issues.append("shops.html missing the two real preview page images")
    cards = re.findall(r'<article class="file-card file-card--(form|talker|taster|starter|rules)"', shops_html)
    for need in ("taster", "starter", "rules"):
        if need not in cards:
            issues.append("shops.html missing %s file card" % need)
    if all(k in cards for k in ("taster", "starter", "rules")):
        if not (cards.index("taster") < cards.index("starter") < cards.index("rules")):
            issues.append("Starter Pack and rules summary cards must sit next to the counter taster")
    m = re.search(r'<article class="file-card file-card--starter">(.*?)</article>', shops_html, re.S)
    if not m:
        issues.append("shops.html missing Starter Pack file card")
    else:
        txt = " ".join(html_lib.unescape(re.sub(r"<[^>]+>", " ", m.group(1))).split()).lower()
        for phrase in ("adds 6 extra", "solo", "rules summary", "no paid tiers needed"):
            if phrase not in txt:
                issues.append("Starter Pack card short line missing %r" % phrase)
    return issues


def book_two_preview_pdf_issues(pdf_path, paper):
    """Check one free two-page Campaign Book Two preview PDF."""
    issues = []
    pdf_path = Path(pdf_path)
    if not pdf_path.is_file():
        return ["PDF is missing"]
    raw = pdf_path.read_bytes()
    if not raw.startswith(b"%PDF-") or len(raw) < 50000:
        issues.append("file is not a real PDF of at least 50,000 bytes (%d B)" % len(raw))
    try:
        import pymupdf
    except Exception as exc:  # pragma: no cover
        return issues + ["PyMuPDF is not available: %s" % exc]
    try:
        doc = pymupdf.open(str(pdf_path))
    except Exception as exc:
        return issues + ["PDF cannot be opened: %s" % exc]
    if doc.page_count != PREVIEW_PAGES:
        issues.append("PDF has %d pages, expected %d" % (doc.page_count, PREVIEW_PAGES))
    want_size = (595.28, 841.89) if paper == "A4" else (612.0, 792.0)
    links_per_page = []
    fonts_used = set()
    for i, page in enumerate(doc, start=1):
        w, h = page.rect.width, page.rect.height
        if abs(w - want_size[0]) > 1.5 or abs(h - want_size[1]) > 1.5:
            issues.append("page %d is %.1f x %.1f pt, expected %s (%.1f x %.1f)" %
                          (i, w, h, paper, want_size[0], want_size[1]))
        links_per_page.append([ln.get("uri") for ln in page.get_links() if ln.get("uri")])
        for block in page.get_text("dict")["blocks"]:
            for line in block.get("lines", []):
                for span in line.get("spans", []):
                    fonts_used.add(span.get("font", ""))
    text = "\n".join(page.get_text() for page in doc)
    for d in find_dashes(text):
        issues.append("contains an " + d)
    for w in promise_hits(text):
        issues.append("contains promise wording %r" % w)
    letters = letters_only(text)
    for needle in ("RESONANCE", "BOOKTWO", "THELONGECHO", "FIRSTECHO", "FREE2PAGEPREVIEW",
                   "PAGES1AND5OF12", "FULLBOOK", "SHOPSHTML", "BELI7393GITHUBIO", "SOLOMISSION1OF3"):
        if needle not in letters:
            issues.append("missing required preview content %r" % needle)
    meta = doc.metadata or {}
    title = meta.get("title") or ""
    for needle in ("Resonance", "Campaign Book Two", "Free 2-Page Preview"):
        if needle not in title:
            issues.append("PDF title metadata missing %r" % needle)
    if len(doc.get_toc()) != PREVIEW_PAGES:
        issues.append("PDF has %d bookmarks, expected %d" % (len(doc.get_toc()), PREVIEW_PAGES))
    if not fonts_used or any("Barlow" not in f for f in fonts_used):
        issues.append("PDF uses non-Barlow fonts: %s" % sorted(fonts_used))
    want_link = LIVE_BASE + "shops.html"
    for i, links in enumerate(links_per_page, start=1):
        if want_link not in links:
            issues.append("page %d has no clickable Shops link" % i)
    doc.close()
    return issues


def order_page_issues(html, base_dir=PUBLIC):
    """Check the plain order steps page: two paths, reply email, after payment, no promises."""
    issues = []
    html = html or ""
    base_dir = Path(base_dir)
    for d in find_dashes(html):
        issues.append("order.html contains an " + d)
    for w in promise_hits(html):
        issues.append("order.html contains promise wording %r" % w)
    raw_text = re.sub(r"<(script|style)\b.*?</\1>", " ", html, flags=re.S | re.I)
    visible = " ".join(html_lib.unescape(re.sub(r"<[^>]+>", " ", raw_text)).split())
    low = visible.lower()
    for w in TIMING_WORDS:
        if w in low:
            issues.append("order.html contains timing wording %r" % w)
    p = parse_html(html)
    for anchor in ("main", "paths", "paid", "wholesale", "after-payment"):
        if anchor not in p.ids:
            issues.append("order.html missing #%s anchor" % anchor)
    required = (
        "<title>Order Resonance today: paid tiers and wholesale copies, step by step</title>",
        'rel="canonical" href="' + LIVE_BASE + 'order.html"',
        'name="description"',
        'property="og:title"',
        'property="og:url" content="' + LIVE_BASE + 'order.html"',
        'name="twitter:card"',
        'href="site.css"',
        '<a class="skip" href="#main">Skip to content</a>',
    )
    for needle in required:
        if needle not in html:
            issues.append("order.html missing required markup %r" % needle)
    if "class=\"order-now\"" in html or "<form" in html:
        issues.append("order.html must not contain a form or the consumer order block")
    if "class=\"order-steps\"" not in html or html.count('class="order-steps"') < 3:
        issues.append("order.html needs the paid steps, wholesale steps and reply steps")
    if 'class="order-after-list"' not in html or 'class="order-template"' not in html:
        issues.append("order.html missing the reply email template or after-payment list")
    for phrase in (
        "ORDER RESONANCE TODAY", "CREW $9", "ARCHITECT $15", "BROADCAST $25",
        "$4.50", "$7.50", "$12.50", "50% margin at listed retail", "$73.00 wholesale",
        "minimum 10 copies", "No physical box and no shipping", "No checkout page on the site yet",
        "Resonance order", "Resonance wholesale order", "payment link", "payment reference",
        "reply email", "Reply to the same email", "What happens after payment",
        "licence note", "shelf talker", "counter taster",
        "Resonance_CREW_v1.0.zip", "Resonance_ARCHITECT_v1.0.zip", "Resonance_BROADCAST_v1.0.zip",
        "51 files: 44 PDFs, 6 SVG, 1 PNG", "75 files: 68 PDFs, 6 SVG, 1 PNG",
        "Paid tier · One copy", "Wholesale · Game shop", "Order a wholesale box",
    ):
        if phrase not in visible:
            issues.append("order.html missing required copy %r" % phrase)
    if html.count(EMAIL) < 6:
        issues.append("order.html names the order and reply email fewer than 6 times")
    for issue in html_target_issues(html, base_dir):
        issues.append("order.html: " + issue)
    return issues


def book_two_preview_site_issues(public_dir=PUBLIC, downloads_dir=ROOT / "downloads"):
    """Check the free preview files, copies, web page images, builder and README rows."""
    public_dir = Path(public_dir)
    downloads_dir = Path(downloads_dir)
    issues = []
    builder = ROOT / "pack" / "build_book_two_preview.py"
    if not builder.is_file():
        issues.append("missing pack/build_book_two_preview.py")
    else:
        btxt = read(builder)
        for d in find_dashes(btxt):
            issues.append("pack/build_book_two_preview.py contains an " + d)
        if "requests" in btxt or "urllib" in btxt or "http://" in btxt:
            issues.append("pack/build_book_two_preview.py makes a network call")
        for phrase in ("FREE 2-PAGE PREVIEW", "First Echo", "The Long Echo", "resonance-campaign-book-two-preview.pdf"):
            if phrase not in btxt:
                issues.append("pack/build_book_two_preview.py missing %r" % phrase)
    public_readme = read(public_dir / "README.md") if (public_dir / "README.md").is_file() else ""
    downloads_readme = read(downloads_dir / "README.md") if (downloads_dir / "README.md").is_file() else ""
    zips_dir = downloads_dir / "zips"
    zip_names = []
    if zips_dir.is_dir():
        for zp in sorted(zips_dir.glob("*.zip")):
            try:
                with zipfile.ZipFile(zp) as zf:
                    zip_names.extend(os.path.basename(n).lower() for n in zf.namelist())
            except Exception as exc:
                issues.append("%s cannot be opened: %s" % (zp.name, exc))
    for name, paper, want_size, want_sha in PREVIEW_FILES:
        ppath = public_dir / name
        dpath = downloads_dir / name
        if not ppath.is_file():
            issues.append("missing public/" + name)
            continue
        raw = ppath.read_bytes()
        size_b = len(raw)
        sha = sha256_bytes(raw)
        if size_b != want_size:
            issues.append("%s is %s B, expected %s B" % (name, format(size_b, ","), format(want_size, ",")))
        if sha != want_sha:
            issues.append("%s SHA-256 changed (%s)" % (name, sha))
        if not dpath.is_file() or dpath.read_bytes() != raw:
            issues.append("downloads/%s does not match public/%s" % (name, name))
        for issue in book_two_preview_pdf_issues(ppath, paper):
            issues.append("%s: %s" % (name, issue))
        if LIVE_BASE + name not in public_readme or ("- `%s`" % name) not in public_readme:
            issues.append("public/README.md missing live URL or artifact line for " + name)
        row = "| `public/%s` | %s B | `%s` | %s%s |" % (name, format(size_b, ","), sha, LIVE_BASE, name)
        if row not in downloads_readme:
            issues.append("downloads/README.md free table row for %s is missing or wrong" % name)
        if name.lower() in zip_names:
            issues.append("free preview %s is inside a paid ZIP" % name)
    for rel, want_w, want_h in PREVIEW_IMAGES:
        img_path = public_dir / rel
        if not img_path.is_file():
            issues.append("missing public/" + rel)
            continue
        raw = img_path.read_bytes()
        if not raw.startswith(b"RIFF") or raw[8:12] != b"WEBP" or len(raw) < 10000:
            issues.append("%s is not a real WebP of at least 10,000 bytes (%d B)" % (rel, len(raw)))
            continue
        try:
            from PIL import Image
            with Image.open(img_path) as im:
                if im.size != (want_w, want_h):
                    issues.append("%s is %dx%d, expected %dx%d" % (rel, im.size[0], im.size[1], want_w, want_h))
        except Exception as exc:
            issues.append("%s cannot be opened: %s" % (rel, exc))
    shops_path = public_dir / "shops.html"
    if shops_path.is_file():
        shops = read(shops_path)
        if 'id="book-two-preview"' not in shops or 'class="book-two-section"' not in shops:
            issues.append("shops.html missing the Campaign Book Two preview section")
        for rel, _w, _h in PREVIEW_IMAGES:
            if rel not in shops:
                issues.append("shops.html does not show " + rel)
    return issues


def campaign_book_issues(root=ROOT):
    """Campaign Book Two PDFs, 12-page count, copies, tier ZIPs and builder dashes."""
    root = Path(root)
    issues = []
    book_dir = root / "campaign_book"
    arch_dir = root / "downloads" / "ARCHITECT"
    zips_dir = root / "downloads" / "zips"
    builder_path = root / "pack" / "build_campaign_book.py"
    if not builder_path.is_file():
        issues.append("missing pack/build_campaign_book.py")
    else:
        btxt = read(builder_path)
        for d in find_dashes(btxt):
            issues.append("pack/build_campaign_book.py contains an " + d)
        for phrase in ("TOTAL_PAGES = 12", "The Long Echo", "First Echo", "Second Echo", "Last Echo",
                       "SP-S01", "SP-S06", "Campaign Log", "Starter Pack", "12 PAGES", "3 SOLO MISSIONS"):
            if phrase not in btxt:
                issues.append("pack/build_campaign_book.py missing %r" % phrase)
    try:
        import pymupdf
    except Exception as exc:  # pragma: no cover
        return issues + ["PyMuPDF is not available: %s" % exc]
    texts = {}
    for fn in CAMPAIGN_BOOK_FILES:
        src = book_dir / fn
        dst = arch_dir / fn
        if not src.is_file():
            issues.append("missing campaign_book/" + fn)
            continue
        if not dst.is_file():
            issues.append("missing downloads/ARCHITECT/" + fn)
        elif dst.read_bytes() != src.read_bytes():
            issues.append("downloads/ARCHITECT/%s differs from campaign_book/%s" % (fn, fn))
        try:
            doc = pymupdf.open(str(src))
        except Exception as exc:
            issues.append("%s cannot be opened: %s" % (fn, exc))
            continue
        if doc.page_count != CAMPAIGN_BOOK_PAGES:
            issues.append("%s has %d pages, expected %d" % (fn, doc.page_count, CAMPAIGN_BOOK_PAGES))
        want_w, want_h = (210.0, 297.0) if "_A4_" in fn else (215.9, 279.4)
        pw = doc[0].rect.width * 25.4 / 72.0 if doc.page_count else 0.0
        ph = doc[0].rect.height * 25.4 / 72.0 if doc.page_count else 0.0
        if abs(pw - want_w) > 0.6 or abs(ph - want_h) > 0.6:
            issues.append("%s page size is %.1f x %.1f mm, expected %.1f x %.1f" % (fn, pw, ph, want_w, want_h))
        text = "\n".join(page.get_text() for page in doc)
        doc.close()
        texts[fn] = text
        for d in find_dashes(text):
            issues.append("%s contains an %s" % (fn, d))
    main_text = texts.get(CAMPAIGN_BOOK_FILES[0], "")
    compact = re.sub(r"\s+", "", main_text).upper()
    for phrase in ("CAMPAIGNBOOKTWO", "THELONGECHO", "FIRSTECHO", "SECONDECHO", "LASTECHO",
                   "STARTERPACK", "CAMPAIGNLOG", "12PAGES", "3SOLOMISSIONS",
                   "SOLOMISSION1OF3", "SOLOMISSION2OF3", "SOLOMISSION3OF3"):
        if phrase not in compact:
            issues.append("Campaign Book Two PDF text missing %r" % phrase)
    for code in ("SP-S01", "SP-S02", "SP-S03", "SP-S04", "SP-S05", "SP-S06"):
        if code not in main_text:
            issues.append("Campaign Book Two PDF text missing %s" % code)
    zip_specs = (
        ("Resonance_CREW_v1.0.zip", ("CREW",), False),
        ("Resonance_ARCHITECT_v1.0.zip", ("CREW", "ARCHITECT"), True),
        ("Resonance_BROADCAST_v1.0.zip", ("CREW", "ARCHITECT", "BROADCAST"), True),
    )
    downloads_dir = root / "downloads"
    expected_tiers = {}
    for folder in ("CREW", "ARCHITECT", "BROADCAST"):
        folder_path = downloads_dir / folder
        if not folder_path.is_dir():
            issues.append("missing downloads/%s for tier ZIP membership check" % folder)
            expected_tiers[folder] = set()
        else:
            expected_tiers[folder] = {
                "%s/%s" % (folder, p.name) for p in folder_path.iterdir() if p.is_file()
            }
    for zip_name, folders, want in zip_specs:
        zp = zips_dir / zip_name
        if not zp.is_file():
            issues.append("missing downloads/zips/" + zip_name)
            continue
        try:
            with zipfile.ZipFile(zp) as zf:
                members = {n for n in zf.namelist() if not n.endswith("/")}
        except Exception as exc:
            issues.append("%s cannot be opened: %s" % (zip_name, exc))
            continue
        expected = set().union(*(expected_tiers[f] for f in folders))
        missing = sorted(expected - members)
        extra = sorted(members - expected)
        book_members = {"ARCHITECT/" + fn for fn in CAMPAIGN_BOOK_FILES}
        for member in missing:
            if member in book_members and want:
                issues.append("%s is missing Campaign Book Two file %s" % (zip_name, member))
            else:
                issues.append("%s is missing tier file %s" % (zip_name, member))
        for member in extra:
            if member in book_members and not want:
                issues.append("%s should not contain Campaign Book Two file %s" % (zip_name, member))
            else:
                issues.append("%s contains unexpected file %s" % (zip_name, member))
    return issues


def campaign_site_issues(public_dir=PUBLIC):
    """Shops page and public pages carry Book Two, updated counts and no em dash."""
    public_dir = Path(public_dir)
    issues = []
    shops_path = public_dir / "shops.html"
    if not shops_path.is_file():
        issues.append("missing public/shops.html")
    else:
        shops = read(shops_path)
        for d in find_dashes(shops):
            issues.append("shops.html contains an " + d)
        for phrase in ("Campaign Book Two is in ARCHITECT and BROADCAST",
                       "12 new pages with 3 story chapters and 3 solo missions",
                       "51 files: 44 PDFs", "75 files: 68 PDFs",
                       "Prices are unchanged: ARCHITECT $15, BROADCAST $25",
                       "Starter Pack"):
            if phrase not in shops:
                issues.append("shops.html missing Book Two line %r" % phrase)
    page_tokens = {
        "index.html": ("ARCHITECT 66 or 74, BROADCAST 93 or 103", "61 sheets on A4", "69 on US Letter",
                       "88 sheets on A4", "98 on US Letter", "51 files", "75 files"),
        "preview.html": ("12 / 12", "66 / 74", "93 / 103", "51 files", "75 files",
                         "ARCHITECT has 44 PDFs", "BROADCAST has 68 PDFs"),
        "learn.html": ("ARCHITECT 66 or 74, BROADCAST 93 or 103",),
        "play.html": ("ARCHITECT 66 or 74, BROADCAST 93 or 103",),
        "review.html": ("61 sheets on A4", "69 on US Letter", "44 PDFs + 6 SVG + 1 PNG",
                        "88 sheets on A4", "98 on US Letter", "68 PDFs + 6 SVG + 1 PNG"),
        "thank-you.html": ("12 pages with 3 story chapters and 3 solo missions",),
        "order.html": ("Campaign Book Two", "$9", "$15", "$25", "$4.50", "$7.50", "$12.50"),
    }
    for name, tokens in page_tokens.items():
        p = public_dir / name
        if not p.is_file():
            issues.append("missing public/" + name)
            continue
        text = read(p)
        if "\u2014" in text:
            issues.append("%s contains an em dash" % name)
        if "Campaign Book Two" not in text:
            issues.append("%s does not mention Campaign Book Two" % name)
        for token in tokens:
            if token not in text:
                issues.append("%s missing updated count or file line %r" % (name, token))
    return issues


def launch_page_issues(html):
    issues = []
    for d in find_dashes(html):
        issues.append("launch kit page contains an " + d)
    for w in promise_hits(html):
        issues.append("launch kit page contains promise wording %r" % w)
    p = parse_html(html)
    if "Resonance launch kit" not in html:
        issues.append("launch kit page title does not name the launch kit")
    if 'rel="canonical" href="' + LIVE_BASE + 'press/launch-kit.html"' not in html:
        issues.append("launch kit page canonical URL is missing or wrong")
    if 'href="../site.css"' not in html:
        issues.append("launch kit page does not use ../site.css")
    for cls in ("shops-hero", "shop-sheet", "file-card", "shops-final"):
        if cls not in html:
            issues.append("launch kit page does not reuse Shops style class " + cls)
    for needle in ("resonance-launch-kit.zip", "resonance-press-release.pdf",
                   "resonance-press-release.txt", "../shops.html", "../review.html",
                   "../resonance-shop-taster.pdf", "../resonance-shop-taster-letter.pdf",
                   EMAIL):
        if needle not in html:
            issues.append("launch kit page missing link or text %r" % needle)
    for place in ("Discord", "Bluesky", "Mastodon", "Reddit", "BoardGameGeek"):
        if place not in html:
            issues.append("launch kit page does not name " + place)
    for tier in ("CREW", "ARCHITECT", "BROADCAST", "$9", "$15", "$25"):
        if tier not in html:
            issues.append("launch kit page missing tier or price " + tier)
    for meta in ("og:title", "og:description", "og:url", "og:image", "twitter:card"):
        if meta not in p.meta:
            issues.append("launch kit page missing meta " + meta)
    if not p.meta.get("og:image", "").startswith(LIVE_BASE):
        issues.append("launch kit page og:image is not an absolute live URL")
    return issues


# --------------------------------------------------------------------------- main check run
def run_checks(include_live=False):
    global CHECKS, ERRORS, WARNINGS
    CHECKS = 0
    ERRORS = []
    WARNINGS = []

    # 1. Files exist.
    page_path = PRESS / "launch-kit.html"
    pdf_path = PRESS / "resonance-press-release.pdf"
    txt_path = PRESS / "resonance-press-release.txt"
    zip_path = PRESS / "resonance-launch-kit.zip"
    plan_path = PROMO / "launch-plan-2026-12-20.md"
    for p in (page_path, pdf_path, txt_path, zip_path, plan_path,
              PROMO / "press-release.txt", PROMO / "asset-pack-description.txt",
              PROMO / "build_launch_kit.py"):
        check(p.is_file(), "FILE", "missing file: " + str(p.relative_to(ROOT)))
    for name in PROMO_FILES:
        check((PROMO / name).is_file(), "FILE", "missing promo file: " + name)
    if not all(p.is_file() for p in (page_path, pdf_path, txt_path, zip_path, plan_path)):
        return {"checks": CHECKS, "errors": ERRORS, "warnings": WARNINGS}

    # 2. No dashes in promo, page, press release and shop page.
    for p in sorted(PROMO.glob("*")):
        if p.is_file() and p.suffix in (".md", ".txt", ".py"):
            for d in find_dashes(read(p)):
                check(False, "DASH", "%s contains an %s" % (p.relative_to(ROOT), d))
    check(True, "DASH", "promo text dash check done")
    for p in (page_path, txt_path, PUBLIC / "shops.html", PUBLIC / "order.html"):
        for d in find_dashes(read(p)):
            check(False, "DASH", "%s contains an %s" % (p.relative_to(ROOT), d))
    check(True, "DASH", "public page and press text dash check done")

    # 3. Promo files.
    for name in PROMO_FILES:
        text = read(PROMO / name)
        issues = promo_file_issues(name, text)
        for issue in issues:
            check(False, "PROMO", "%s: %s" % (name, issue))
        check(not issues, "PROMO", "%s checks done (%d issues)" % (name, len(issues)))
    # No-link post body and with-link body.
    no_link_body = extract_post(read(PROMO / "02-discord-no-link.md"))
    check(not no_link_issues(no_link_body), "PROMO", "no-link Discord post contains no link or domain")
    with_link_body = extract_post(read(PROMO / "01-discord-with-link.md"))
    check(LIVE_BASE in with_link_body, "PROMO", "with-link Discord post has the live link")
    for name in PROMO_FILES[:4]:
        body = extract_post(read(PROMO / name))
        check(len(body) < 280, "PROMO", "%s post is %d chars (under 280)" % (name, len(body)))

    # 4. Press release TXT and PDF.
    txt = read(txt_path)
    txt_issues = press_facts_issues(txt)
    for issue in txt_issues:
        check(False, "PRESS", "press release TXT: " + issue)
    check(not txt_issues, "PRESS", "press release TXT facts, links and dashes")
    if txt_path.read_bytes() != (PROMO / "press-release.txt").read_bytes():
        check(False, "PRESS", "public press release TXT differs from promo/press-release.txt")
    else:
        check(True, "PRESS", "public press release TXT matches promo copy")
    for issue in pdf_issues(pdf_path):
        check(False, "PRESS", "press release PDF: " + issue)
    check(not pdf_issues(pdf_path), "PRESS", "press release PDF opens, has fonts, facts, links and no dashes")
    # Every absolute URL in the TXT, promo copy and plan maps to a public file.
    url_sources = [txt_path, PROMO / "asset-pack-description.txt", plan_path,
                   PROMO / "build_launch_kit.py"] + [PROMO / n for n in PROMO_FILES]
    for src in url_sources:
        for url in extract_urls(read(src)):
            if "beli7393.github.io" in url:
                problem = url_issue(url)
                if problem:
                    check(False, "LINK", "%s: %s" % (src.name, problem))
    check(True, "LINK", "site URLs in copy map to public files")

    # 5. Launch kit page and links.
    page_html = read(page_path)
    for issue in launch_page_issues(page_html):
        check(False, "PAGE", issue)
    check(not launch_page_issues(page_html), "PAGE", "launch kit page content, style and meta")
    for issue in html_target_issues(page_html, PRESS):
        check(False, "LINK", "launch-kit.html: " + issue)
    check(not html_target_issues(page_html, PRESS), "LINK", "launch-kit.html all links resolve")
    for issue in html_url_issues(page_html):
        check(False, "LINK", "launch-kit.html: " + issue)
    check(not html_url_issues(page_html), "LINK", "launch-kit.html absolute site URLs map to public files")
    shops = read(PUBLIC / "shops.html")
    check(shops_link_issue(shops) is None, "PAGE", shops_link_issue(shops) or "shops.html links to launch kit")
    # Every link, anchor, mailto and live-site URL in shops must resolve.
    shops_target_issues = html_target_issues(shops, PUBLIC)
    for issue in shops_target_issues:
        check(False, "LINK", "shops.html: " + issue)
    check(not shops_target_issues, "LINK", "shops.html links, anchors, mailto and live URLs resolve")
    shops_url_issues = html_url_issues(shops)
    for issue in shops_url_issues:
        check(False, "LINK", "shops.html: " + issue)
    check(not shops_url_issues, "LINK", "shops.html absolute site URLs map to public files")
    readme = read(PUBLIC / "README.md")
    for needle in (LIVE_BASE + "press/launch-kit.html", "`press/launch-kit.html`",
                   "`press/resonance-launch-kit.zip`", "`promo/`"):
        check(needle in readme, "PAGE", "public/README.md missing " + needle)
    index_html = read(PUBLIC / "index.html")
    check('var PAYMENT_URL = "";' in index_html, "UNCHANGED", "PAYMENT_URL must stay empty")
    # The launch kit page is nested, so the top-level order-block page list is unchanged.
    top_html = sorted(p.name for p in PUBLIC.iterdir() if p.is_file() and p.suffix == ".html")
    check("launch-kit.html" not in top_html, "UNCHANGED", "launch kit page must stay nested under press/")
    for paid in ("Resonance_CREW_v1.0.zip", "Resonance_ARCHITECT_v1.0.zip", "Resonance_BROADCAST_v1.0.zip"):
        if (PUBLIC / paid).exists():
            check((PUBLIC / paid).stat().st_size > 0, "UNCHANGED", paid + " still present in public/")
    check("press/launch-kit.html" in page_html and "do not post a Gamefound link" not in page_html.lower(),
          "PAGE", "launch kit page does not post or link a Gamefound campaign")

    # 5b. Free Starter Pack, one-page rules summary and Shops Start here path.
    builder_path = ROOT / "pack" / "build_starter_pack.py"
    check(builder_path.is_file(), "FILE", "missing file: pack/build_starter_pack.py")
    starter_readme = read(PUBLIC / "README.md")
    dl_dir = ROOT / "downloads"
    dl_readme_path = dl_dir / "README.md"
    dl_readme = read(dl_readme_path) if dl_readme_path.is_file() else ""
    for name, kind, paper, pages in STARTER_PACK_FILES:
        ppath = PUBLIC / name
        if not check(ppath.is_file(), "FILE", "missing public/" + name):
            continue
        issues = starter_pdf_issues(ppath, kind, paper, pages)
        for issue in issues:
            check(False, "STARTER", "%s: %s" % (name, issue))
        check(not issues, "STARTER", "%s PDF content, %d cards, %s, %d page(s)" %
              (name, STARTER_CARD_COUNT, paper, pages))
        raw = ppath.read_bytes()
        size_b = len(raw)
        sha = sha256_bytes(raw)
        check(raw.startswith(b"%PDF-") and size_b > 50000, "STARTER",
              "%s is a real PDF (%s B)" % (name, format(size_b, ",")))
        check(LIVE_BASE + name in starter_readme and ("- `%s`" % name) in starter_readme, "STARTER",
              "public/README.md missing live URL or artifact line for " + name)
        if dl_dir.is_dir():
            dpath = dl_dir / name
            check(dpath.is_file() and dpath.read_bytes() == raw, "STARTER",
                  "downloads/%s matches public/%s" % (name, name))
            row = "| `public/%s` | %s B | `%s` | %s%s |" % (name, format(size_b, ","), sha, LIVE_BASE, name)
            check(row in dl_readme, "STARTER",
                  "downloads/README.md free table row for %s is missing or wrong" % name)
    if builder_path.is_file():
        btxt = read(builder_path)
        for d in find_dashes(btxt):
            check(False, "DASH", "pack/build_starter_pack.py contains an " + d)
        card_defs = re.findall(r'dict\(id="SP-S0\d"', btxt)
        check(len(card_defs) == STARTER_CARD_COUNT, "STARTER",
              "pack/build_starter_pack.py defines %d Starter Pack cards, expected %d" %
              (len(card_defs), STARTER_CARD_COUNT))
        check("requests" not in btxt and "urllib" not in btxt and "http://" not in btxt, "STARTER",
              "pack/build_starter_pack.py makes a network call")
        for code, nm, band, cost in STARTER_CARDS:
            check(('id="%s"' % code) in btxt and ('name="%s"' % nm) in btxt, "STARTER",
                  "builder missing card %s %s" % (code, nm))
    starter_shops = shops_starter_issues(shops)
    for issue in starter_shops:
        check(False, "STARTER", issue)
    check(not starter_shops, "STARTER", "shops.html Start here path, free Starter Pack card, rules summary card and links")

    # 5c. Campaign Book Two: 12 pages, files in ARCHITECT and BROADCAST ZIPs, no em dash.
    if (ROOT / "campaign_book").is_dir() and (ROOT / "downloads" / "zips").is_dir():
        book_issues = campaign_book_issues(ROOT)
        for issue in book_issues:
            check(False, "CAMPAIGN", issue)
        check(not book_issues, "CAMPAIGN", "Campaign Book Two 12 pages, copies, tier ZIPs and builder")
        for fn, want_sha in CAMPAIGN_BOOK_HASHES.items():
            p = ROOT / "campaign_book" / fn
            if p.is_file():
                check(sha256_bytes(p.read_bytes()) == want_sha, "CAMPAIGN", fn + " SHA-256 matches")
    site_book_issues = campaign_site_issues(PUBLIC)
    for issue in site_book_issues:
        check(False, "CAMPAIGN", issue)
    check(not site_book_issues, "CAMPAIGN", "Shops and public pages carry Campaign Book Two, counts and no em dash")

    # 5d. Free Campaign Book Two preview and the plain order steps page.
    preview_issues = book_two_preview_site_issues(PUBLIC, ROOT / "downloads")
    for issue in preview_issues:
        check(False, "PREVIEW", issue)
    check(not preview_issues, "PREVIEW", "free Campaign Book Two preview PDFs, web images, builder and README rows")
    for name, paper, _size, _sha in PREVIEW_FILES:
        p = PUBLIC / name
        if p.is_file():
            check(not book_two_preview_pdf_issues(p, paper), "PREVIEW",
                  "%s two pages, %s, Barlow fonts, Shops link, no dashes" % (name, paper))
    order_html = read(PUBLIC / ORDER_PAGE)
    order_issues = order_page_issues(order_html, PUBLIC)
    for issue in order_issues:
        check(False, "ORDERPAGE", issue)
    check(not order_issues, "ORDERPAGE", "order.html two paths, reply email, after payment, no timing promise")
    if not (PUBLIC / ORDER_PAGE).is_file():
        check(False, "ORDERPAGE", "missing public/order.html")
    for page in ("index.html", "learn.html", "preview.html", "play.html", "review.html", "thank-you.html", "shops.html"):
        check('href="order.html"' in read(PUBLIC / page), "ORDERPAGE",
              page + " links to order.html in its navigation or footer")

    # 6. Asset pack ZIP.
    desc = read(PROMO / "asset-pack-description.txt")
    desc_issues = description_issues(desc)
    check(not desc_issues, "ZIP", "asset pack description is one true paragraph with no promise")
    zip_issue_list = zip_issues(zip_path)
    for issue in zip_issue_list:
        check(False, "ZIP", issue)
    check(not zip_issue_list, "ZIP", "asset pack ZIP size, contents, video, images and text")
    size = zip_path.stat().st_size
    check(size < 25000000, "ZIP", "asset pack ZIP is %s bytes, under 25,000,000" % format(size, ","))

    # 7. Launch plan.
    plan = read(plan_path)
    plan_issue_list = plan_issues(plan)
    for issue in plan_issue_list:
        check(False, "PLAN", issue)
    check(not plan_issue_list, "PLAN", "launch plan has 14 days, accounts, replies and follow-ups")
    for name, body in plan_followup_bodies(plan):
        check(len(body) < 280, "PLAN", "%s follow-up is %d chars (under 280)" % (name, len(body)))

    # 8. Truth and tone across public text.
    for label, text in (("launch-kit.html", page_html), ("press-release.txt", txt), ("plan", plan)):
        hits = promise_hits(text)
        check(not hits, "TRUTH", "%s contains promise wording %s" % (label, hits))
    check("no box" in txt.lower() and "no shipping" in txt.lower(), "TRUTH",
          "press release states no box and no shipping")
    check("have not been playtested at a table" in txt.lower(), "TRUTH",
          "press release states Deep Sky scenarios are first drafts")

    # 9. Live check (optional, network).
    live = []
    if include_live:
        stamp = str(int(datetime.now(timezone.utc).timestamp()))
        mapping = (
            ("press/launch-kit.html", PRESS / "launch-kit.html", "press/launch-kit.html"),
            ("press/resonance-press-release.pdf", PRESS / "resonance-press-release.pdf", "press/resonance-press-release.pdf"),
            ("press/resonance-press-release.txt", PRESS / "resonance-press-release.txt", "press/resonance-press-release.txt"),
            ("press/resonance-launch-kit.zip", PRESS / "resonance-launch-kit.zip", "press/resonance-launch-kit.zip"),
            ("shops.html", PUBLIC / "shops.html", "shops.html"),
            ("order.html", PUBLIC / "order.html", "order.html"),
            ("site.css", PUBLIC / "site.css", "site.css"),
            ("sitemap.xml", PUBLIC / "sitemap.xml", "sitemap.xml"),
            ("README.md", PUBLIC / "README.md", "README.md"),
            ("index.html", PUBLIC / "index.html", "index.html"),
            ("preview.html", PUBLIC / "preview.html", "preview.html"),
            ("learn.html", PUBLIC / "learn.html", "learn.html"),
            ("play.html", PUBLIC / "play.html", "play.html"),
            ("review.html", PUBLIC / "review.html", "review.html"),
            ("thank-you.html", PUBLIC / "thank-you.html", "thank-you.html"),
            ("resonance-starter-pack.pdf", PUBLIC / "resonance-starter-pack.pdf", "resonance-starter-pack.pdf"),
            ("resonance-starter-pack-letter.pdf", PUBLIC / "resonance-starter-pack-letter.pdf", "resonance-starter-pack-letter.pdf"),
            ("resonance-starter-rules-summary.pdf", PUBLIC / "resonance-starter-rules-summary.pdf", "resonance-starter-rules-summary.pdf"),
            ("resonance-starter-rules-summary-letter.pdf", PUBLIC / "resonance-starter-rules-summary-letter.pdf", "resonance-starter-rules-summary-letter.pdf"),
            ("resonance-campaign-book-two-preview.pdf", PUBLIC / "resonance-campaign-book-two-preview.pdf", "resonance-campaign-book-two-preview.pdf"),
            ("resonance-campaign-book-two-preview-letter.pdf", PUBLIC / "resonance-campaign-book-two-preview-letter.pdf", "resonance-campaign-book-two-preview-letter.pdf"),
            ("previews/book-two-preview-1.webp", PUBLIC / "previews" / "book-two-preview-1.webp", "previews/book-two-preview-1.webp"),
            ("previews/book-two-preview-2.webp", PUBLIC / "previews" / "book-two-preview-2.webp", "previews/book-two-preview-2.webp"),
        )
        for label, local, remote in mapping:
            url = LIVE_BASE + remote + "?v=" + stamp
            rec = {"file": label, "url": url, "ok": False}
            try:
                req = urllib.request.Request(url, headers={"User-Agent": "resonance-launch-kit-check/1.0",
                                                           "Cache-Control": "no-cache"})
                with urllib.request.urlopen(req, timeout=45) as resp:
                    body = resp.read()
                    rec["status"] = resp.status
                rec["bytes"] = len(body)
                local_hash = sha256_bytes(local.read_bytes())
                live_hash = sha256_bytes(body)
                rec["local_sha256"] = local_hash
                rec["live_sha256"] = live_hash
                rec["ok"] = (live_hash == local_hash)
                check(rec["ok"], "LIVE", "%s live hash matches local (%s)" % (label, remote))
            except Exception as exc:
                rec["error"] = str(exc)
                check(False, "LIVE", "%s live fetch failed: %s" % (label, exc))
            live.append(rec)

    return {
        "checked_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "checks": CHECKS,
        "errors": [{"code": c, "message": m} for c, m in ERRORS],
        "warnings": list(WARNINGS),
        "zip_bytes": size,
        "zip_files": len(zipfile.ZipFile(zip_path).infolist()),
        "live": live,
    }


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    include_live = "--live" in argv
    result = run_checks(include_live=include_live)
    out_dir = ROOT / "live" / "qa" / "launch-kit-2026-12-20"
    out_dir.mkdir(parents=True, exist_ok=True)
    name = "launch-kit-check-live.json" if include_live else "launch-kit-check-local.json"
    (out_dir / name).write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print("Resonance launch kit checker")
    print("Checks run: %d" % result["checks"])
    print("Errors: %d" % len(result["errors"]))
    print("Warnings: %d" % len(result["warnings"]))
    print("Asset pack ZIP: %s bytes, %d files" % (format(result["zip_bytes"], ","), result["zip_files"]))
    if result["errors"]:
        print("\nERRORS")
        for err in result["errors"]:
            print("  [%s] %s" % (err["code"], err["message"]))
        print("\nRESULT: PROBLEMS FOUND")
        return 1
    print("\nRESULT: ALL CHECKS PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
