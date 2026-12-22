#!/usr/bin/env python3
"""Tests for tools/wholesale_order.py.

Run:  .venv/bin/python tools/test_wholesale_order.py

Covers: the $73.00 example order (4 CREW, 4 ARCHITECT, 2 BROADCAST), reply
email words, licence note text and PDF, exact file list and total size, tier
file selection for a single-tier order, minimum failure, made-up tier,
non-whole and negative counts, bad input fields, and refusal to overwrite an
existing output folder. Uses the real paid files in downloads/ for the copy
tests and temporary output folders. Sends no email and takes no payment.
"""

from __future__ import annotations

import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import pymupdf

TOOLS = Path(__file__).resolve().parent
ROOT = TOOLS.parent
TOOL = TOOLS / "wholesale_order.py"
PYTHON = str(ROOT / ".venv" / "bin" / "python")
if not Path(PYTHON).exists():
    PYTHON = sys.executable
DOWNLOADS = ROOT / "downloads"

TIER_ORDER = ("CREW", "ARCHITECT", "BROADCAST")
ZIPS = {
    "CREW": "Resonance_CREW_v1.0.zip",
    "ARCHITECT": "Resonance_ARCHITECT_v1.0.zip",
    "BROADCAST": "Resonance_BROADCAST_v1.0.zip",
}
SHOP_PRINT_FILES = (
    "resonance-shelf-talker-a6.pdf",
    "resonance-shelf-talker-a5.pdf",
    "resonance-shop-taster.pdf",
    "resonance-shop-taster-letter.pdf",
)
FILE_RE = re.compile(r"^- (.+) \(([\d,]+) bytes\)$")
TOTAL_RE = re.compile(r"^Total folder size: ([\d,]+) bytes \((\d+) files\)$")


def run_tool(*args: str, env_extra: dict[str, str] | None = None):
    env = os.environ.copy()
    env.pop("RESONANCE_DOWNLOADS_DIR", None)
    if env_extra:
        env.update(env_extra)
    return subprocess.run(
        [PYTHON, str(TOOL), *args],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
        check=False,
        timeout=180,
        env=env,
    )


def parse_file_list(stdout: str) -> tuple[dict[str, int], tuple[int, int] | None]:
    files: dict[str, int] = {}
    total: tuple[int, int] | None = None
    for line in stdout.splitlines():
        match = FILE_RE.match(line)
        if match:
            files[match.group(1)] = int(match.group(2).replace(",", ""))
            continue
        total_match = TOTAL_RE.match(line)
        if total_match:
            total = (
                int(total_match.group(1).replace(",", "")),
                int(total_match.group(2)),
            )
    return files, total


def source_files_for(tiers: tuple[str, ...]) -> dict[str, Path]:
    folders: list[str] = []
    for tier in tiers:
        if tier == "CREW":
            wanted = ("CREW",)
        elif tier == "ARCHITECT":
            wanted = ("CREW", "ARCHITECT")
        else:
            wanted = ("CREW", "ARCHITECT", "BROADCAST")
        for folder in wanted:
            if folder not in folders:
                folders.append(folder)
    sources: dict[str, Path] = {}
    for folder in folders:
        for path in sorted((DOWNLOADS / folder).glob("*.pdf")):
            sources[path.name] = path
    for tier in tiers:
        sources[ZIPS[tier]] = DOWNLOADS / "zips" / ZIPS[tier]
    for name in SHOP_PRINT_FILES:
        sources[name] = DOWNLOADS / name
    return sources


class WholesaleOrderTests(unittest.TestCase):
    @unittest.skipUnless(DOWNLOADS.is_dir(), "paid files are not in this repo")
    def test_example_order(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = Path(tmp) / "vesper-games-2026-12-20"
            result = run_tool(
                "--shop",
                "Vesper Games",
                "--email",
                "orders@vesper.example",
                "--date",
                "2026-12-20",
                "--out",
                str(out_dir),
                "CREW=4",
                "ARCHITECT=4",
                "BROADCAST=2",
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stderr, "")
            stdout = result.stdout

            self.assertIn("Shop: Vesper Games <orders@vesper.example>", stdout)
            self.assertIn("Order: 4 CREW, 4 ARCHITECT, 2 BROADCAST = 10 copies", stdout)
            self.assertIn("Wholesale total: $73.00 USD", stdout)
            self.assertIn("To: orders@vesper.example", stdout)
            self.assertIn(
                "Subject: Resonance wholesale order: total $73.00 USD", stdout
            )
            self.assertIn("Hello Vesper Games,", stdout)
            self.assertIn(
                "Thank you for your wholesale order. Your total is $73.00 USD for "
                "10 copies:",
                stdout,
            )
            self.assertIn("- 4 CREW at $4.50 each: $18.00", stdout)
            self.assertIn("- 4 ARCHITECT at $7.50 each: $30.00", stdout)
            self.assertIn("- 2 BROADCAST at $12.50 each: $25.00", stdout)
            self.assertIn(
                "This uses the 50% wholesale price on every tier. Your order meets "
                "the 10 copy minimum.",
                stdout,
            )
            self.assertIn("A payment link follows in my next email.", stdout)
            self.assertIn(
                "After payment, I will email the tier PDFs, your licence note, the "
                "shelf talker and the counter taster.",
                stdout,
            )
            self.assertNotIn("\u2014", stdout)
            self.assertNotIn("\u2013", stdout)

            sources = source_files_for(TIER_ORDER)
            self.assertEqual(len(sources), 75)
            expected_names = set(sources) | {"licence-note.pdf", "licence-note.txt"}
            self.assertEqual(len(expected_names), 77)
            actual_names = {path.name for path in out_dir.iterdir()}
            self.assertEqual(actual_names, expected_names)
            self.assertFalse(
                any(
                    path.suffix.lower() in {".svg", ".png"}
                    for path in out_dir.iterdir()
                )
            )
            for name, source in sources.items():
                self.assertEqual(
                    (out_dir / name).read_bytes(), source.read_bytes(), name
                )

            files, total = parse_file_list(stdout)
            self.assertEqual(
                files, {path.name: path.stat().st_size for path in out_dir.iterdir()}
            )
            self.assertIsNotNone(total)
            expected_total = sum(path.stat().st_size for path in out_dir.iterdir())
            self.assertEqual(total, (expected_total, 77))
            self.assertIn(
                f"Files ready to attach (77 files, {expected_total:,} bytes):", stdout
            )
            for name, size in files.items():
                self.assertIn(f"- {name} ({size:,} bytes)", stdout)
            self.assertLess(expected_total, 25_000_000)

            licence_text = (out_dir / "licence-note.txt").read_text(encoding="utf-8")
            for needle in (
                "Shop: Vesper Games",
                "Shop email: orders@vesper.example",
                "Licence date: 2026-12-20",
                "Order: 10 wholesale copies",
                "CREW: 4 copies at $4.50 each = $18.00",
                "ARCHITECT: 4 copies at $7.50 each = $30.00",
                "BROADCAST: 2 copies at $12.50 each = $25.00",
                "Wholesale total: $73.00 USD",
                "FILES ALLOWED",
                "CREW tier: 28 PDFs (complete base game).",
                (
                    "ARCHITECT tier: CREW tier files plus 16 PDFs, 6 editable SVG "
                    "files and 1 PNG. Includes Campaign Book Two (4 PDFs)."
                ),
                "BROADCAST tier: CREW and ARCHITECT tier files (including Campaign Book Two) plus 24 PDFs",
                "No other Resonance tier files are allowed under this licence.",
                (
                    "One extra demo copy of each tier ordered is allowed for in-store "
                    "demonstration only (CREW: 1, ARCHITECT: 1, BROADCAST: 1)."
                ),
                "Demo copies are not for sale.",
                "No printing by Resonance. No printed copies",
                "No shipping from Resonance.",
                "No online resale.",
                "No income promise or sales guarantee is made.",
                "mizeandmagic@outlook.com",
            ):
                self.assertIn(needle, licence_text)
            self.assertNotIn("\u2014", licence_text)
            self.assertNotIn("\u2013", licence_text)
            for banned in ("guaranteed income", "you will earn", "risk free"):
                self.assertNotIn(banned, licence_text.lower())

            with pymupdf.open(out_dir / "licence-note.pdf") as doc:
                self.assertEqual(doc.page_count, 1)
                self.assertIn("Vesper Games", doc.metadata.get("title", ""))
                self.assertNotIn("\u2014", doc.metadata.get("subject", ""))
                self.assertNotIn("\u2013", doc.metadata.get("subject", ""))
                pdf_text = "\n".join(page.get_text() for page in doc)
                pdf_fonts = {font[3] for page in doc for font in page.get_fonts()}
            self.assertTrue(any("Barlow" in name for name in pdf_fonts), pdf_fonts)
            squashed = " ".join(pdf_text.split())
            for needle in (
                "Vesper Games",
                "orders@vesper.example",
                "2026-12-20",
                "10 wholesale copies",
                "$73.00 USD",
                "CREW: 4 copies.",
                "ARCHITECT: 4 copies.",
                "BROADCAST: 2 copies.",
                "FILES ALLOWED",
                "No other Resonance tier files are allowed under this licence.",
                "One extra demo copy of each tier ordered",
                "Demo copies are not for sale.",
                "No printing by Resonance",
                "No shipping from Resonance",
                "No online resale",
                "No income promise or sales guarantee is made.",
            ):
                self.assertIn(needle, squashed)
            self.assertNotIn("\u2014", pdf_text)
            self.assertNotIn("\u2013", pdf_text)

    @unittest.skipUnless(DOWNLOADS.is_dir(), "paid files are not in this repo")
    def test_single_tier_order_copies_only_its_zip(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = Path(tmp) / "architect-order"
            result = run_tool(
                "--shop",
                "Orbit Books",
                "--email",
                "buying@orbit.example",
                "--date",
                "2026-12-20",
                "--out",
                str(out_dir),
                "ARCHITECT=10",
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("Wholesale total: $75.00 USD", result.stdout)
            self.assertIn("- 10 ARCHITECT at $7.50 each: $75.00", result.stdout)

            sources = source_files_for(("ARCHITECT",))
            expected_names = set(sources) | {"licence-note.pdf", "licence-note.txt"}
            actual_names = {path.name for path in out_dir.iterdir()}
            self.assertEqual(actual_names, expected_names)
            self.assertEqual(len(actual_names), 51)
            self.assertIn(ZIPS["ARCHITECT"], actual_names)
            self.assertNotIn(ZIPS["CREW"], actual_names)
            self.assertNotIn(ZIPS["BROADCAST"], actual_names)
            self.assertFalse(
                any(
                    path.suffix.lower() in {".svg", ".png"}
                    for path in out_dir.iterdir()
                )
            )
            self.assertFalse(
                any("BROADCAST" in path.name for path in out_dir.iterdir())
            )

            licence_text = (out_dir / "licence-note.txt").read_text(encoding="utf-8")
            self.assertIn("Order: 10 wholesale copies", licence_text)
            self.assertIn("ARCHITECT: 10 copies at $7.50 each = $75.00", licence_text)
            self.assertNotIn("CREW: 4 copies", licence_text)
            self.assertIn("(ARCHITECT: 1)", licence_text)
            self.assertNotIn("(CREW: 1", licence_text)
            self.assertNotIn("(BROADCAST: 1", licence_text)

    def test_minimum_order_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = Path(tmp) / "below-minimum"
            result = run_tool(
                "--shop",
                "Vesper Games",
                "--email",
                "orders@vesper.example",
                "--out",
                str(out_dir),
                "CREW=4",
                "ARCHITECT=4",
                "BROADCAST=1",
            )
            self.assertEqual(result.returncode, 2)
            self.assertEqual(result.stdout, "")
            self.assertEqual(
                result.stderr.strip(),
                "Minimum order is 10 copies. This order has 9 copies.",
            )
            self.assertFalse(out_dir.exists())
            self.assertEqual(list(Path(tmp).iterdir()), [])

    def test_made_up_tier_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = Path(tmp) / "bad-tier"
            result = run_tool(
                "--shop",
                "Vesper Games",
                "--email",
                "orders@vesper.example",
                "--out",
                str(out_dir),
                "CREW=4",
                "ARCHITECT=4",
                "SIDEREAL=2",
            )
            self.assertEqual(result.returncode, 2)
            self.assertEqual(result.stdout, "")
            self.assertEqual(
                result.stderr.strip(),
                'Tier "SIDEREAL" does not exist. Use CREW, ARCHITECT or BROADCAST.',
            )
            self.assertFalse(out_dir.exists())

    def test_counts_must_be_whole_and_not_negative(self) -> None:
        cases = (
            (
                ("CREW=4.5", "ARCHITECT=4", "BROADCAST=2"),
                "Count for CREW must be a whole number.",
            ),
            (
                ("CREW=four", "ARCHITECT=4", "BROADCAST=2"),
                "Count for CREW must be a whole number.",
            ),
            (
                ("CREW=4", "ARCHITECT=4", "BROADCAST=-1"),
                "Count for BROADCAST cannot be negative.",
            ),
        )
        with tempfile.TemporaryDirectory() as tmp:
            for counts, message in cases:
                with self.subTest(counts=counts):
                    out_dir = Path(tmp) / ("bad-" + counts[0].replace("=", "-"))
                    result = run_tool(
                        "--shop",
                        "Vesper Games",
                        "--email",
                        "orders@vesper.example",
                        "--out",
                        str(out_dir),
                        *counts,
                    )
                    self.assertEqual(result.returncode, 2)
                    self.assertEqual(result.stdout, "")
                    self.assertEqual(result.stderr.strip(), message)
                    self.assertFalse(out_dir.exists())

    def test_bad_input_fields_reported_in_plain_words(self) -> None:
        cases = (
            (
                ("--shop", "", "--email", "orders@vesper.example", "CREW=10"),
                "Shop name is empty.",
            ),
            (
                ("--shop", "Vesper Games", "--email", "not-an-email", "CREW=10"),
                "Shop email is not valid: not-an-email",
            ),
            (
                ("--shop", "Vesper Games", "--email", "orders@vesper.example"),
                (
                    "Enter at least one tier count, for example CREW=4 ARCHITECT=4 "
                    "BROADCAST=2."
                ),
            ),
            (
                (
                    "--shop",
                    "Vesper Games",
                    "--email",
                    "orders@vesper.example",
                    "CREW=5",
                    "CREW=5",
                ),
                "Tier CREW is listed more than once.",
            ),
            (
                (
                    "--shop",
                    "Vesper Games",
                    "--email",
                    "orders@vesper.example",
                    "CREW",
                ),
                (
                    "Could not read 'CREW'. Write each tier as TIER=COUNT, for "
                    "example CREW=4."
                ),
            ),
        )
        with tempfile.TemporaryDirectory() as tmp:
            for index, (args, message) in enumerate(cases):
                with self.subTest(message=message):
                    out_dir = Path(tmp) / f"bad-input-{index}"
                    result = run_tool(*args, "--out", str(out_dir))
                    self.assertEqual(result.returncode, 2)
                    self.assertEqual(result.stdout, "")
                    self.assertEqual(result.stderr.strip(), message)
                    self.assertFalse(out_dir.exists())

    @unittest.skipUnless(DOWNLOADS.is_dir(), "paid files are not in this repo")
    def test_existing_output_folder_refused(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = Path(tmp) / "already-there"
            out_dir.mkdir()
            result = run_tool(
                "--shop",
                "Vesper Games",
                "--email",
                "orders@vesper.example",
                "--out",
                str(out_dir),
                "CREW=10",
            )
            self.assertEqual(result.returncode, 1)
            self.assertEqual(result.stdout, "")
            self.assertIn("Output folder already exists:", result.stderr)
            self.assertEqual(list(out_dir.iterdir()), [])
            self.assertEqual(
                sorted(path.name for path in Path(tmp).iterdir()), ["already-there"]
            )

    def test_missing_source_files_reported_in_plain_words(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            downloads = Path(tmp) / "downloads"
            downloads.mkdir()
            out_dir = Path(tmp) / "missing-source"
            result = run_tool(
                "--shop",
                "Vesper Games",
                "--email",
                "orders@vesper.example",
                "--out",
                str(out_dir),
                "CREW=10",
                env_extra={"RESONANCE_DOWNLOADS_DIR": str(downloads)},
            )
            self.assertEqual(result.returncode, 1)
            self.assertEqual(result.stdout, "")
            self.assertIn("Missing tier folder:", result.stderr)
            self.assertFalse(out_dir.exists())
            self.assertEqual(
                sorted(path.name for path in Path(tmp).iterdir()), ["downloads"]
            )


if __name__ == "__main__":
    unittest.main(verbosity=2)
