#!/usr/bin/env python3
"""
Tests for the Resonance launch kit checker.

Run:  .venv/bin/python tools/test_check_launch_kit.py
"""
import re
import shutil
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import check_launch_kit as C


class LaunchKitCheckerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result = C.run_checks(include_live=False)

    def test_real_kit_passes(self):
        self.assertEqual(self.result["errors"], [], self.result["errors"])
        self.assertGreater(self.result["checks"], 50)
        self.assertLess(self.result["zip_bytes"], 25000000)
        self.assertEqual(self.result["zip_files"], 22)

    def test_em_dash_and_en_dash_detected(self):
        self.assertEqual(C.find_dashes("Plain words only."), [])
        self.assertEqual(C.find_dashes("Bad \u2014 line"), ["em dash"])
        self.assertEqual(C.find_dashes("Bad \u2013 line"), ["en dash"])
        self.assertEqual(C.find_dashes("Both \u2014 and \u2013 here"), ["em dash", "en dash"])

    def test_broken_link_and_missing_anchor_detected(self):
        with tempfile.TemporaryDirectory() as td:
            d = Path(td)
            (d / "ok.pdf").write_bytes(b"%PDF-1.4 test")
            good = '<a href="ok.pdf">PDF</a> <a href="#main">Top</a><main id="main"></main>'
            self.assertEqual(C.html_target_issues(good, d), [])
            broken = '<a href="ok.pdf">PDF</a> <a href="missing.pdf">Missing</a> <a href="#nope">No</a>'
            issues = C.html_target_issues(broken, d)
            self.assertTrue(any("broken relative link" in i for i in issues), issues)
            self.assertTrue(any("missing anchor target #nope" in i for i in issues), issues)

    def test_short_post_limits_and_no_link(self):
        self.assertEqual(C.short_post_issues("A short true post about Resonance."), [])
        long_post = "Resonance " + ("word " * 70)
        self.assertTrue(any("under 280" in i for i in C.short_post_issues(long_post)))
        self.assertTrue(any("em dash" in i for i in C.short_post_issues("Bad \u2014 post")))
        self.assertTrue(any("promise" in i for i in C.short_post_issues("This game will earn money.")))
        self.assertEqual(C.no_link_issues("Link on request or in my profile."), [])
        self.assertTrue(C.no_link_issues("See https://beli7393.github.io/resonance-play/"))
        self.assertTrue(C.no_link_issues("Visit beli7393.github.io today"))
        # Real short posts are all under 280 characters.
        for name in C.PROMO_FILES[:4]:
            body = C.extract_post(C.read(C.PROMO / name))
            self.assertLess(len(body), 280, name)
            self.assertEqual(C.short_post_issues(body), [], name)

    def test_press_release_facts_and_pdf(self):
        txt = C.read(C.PROMO / "press-release.txt")
        self.assertEqual(C.press_facts_issues(txt), [])
        for missing in ("CREW $9", "ARCHITECT $15", "BROADCAST $25", "mizeandmagic@outlook.com"):
            broken = txt.replace(missing, "REMOVED")
            self.assertTrue(any("missing required fact" in i or "missing 'free taster'" in i
                                for i in C.press_facts_issues(broken)), missing)
        self.assertTrue(C.press_facts_issues(txt.replace("Shops page", "stock page").replace("shops page", "stock page")))
        self.assertTrue(C.press_facts_issues(txt + "\nBad \u2014 dash\n"))
        pdf_path = C.PRESS / "resonance-press-release.pdf"
        self.assertTrue(pdf_path.is_file())
        self.assertEqual(C.pdf_issues(pdf_path), [])

    def test_launch_plan_days_accounts_and_replies(self):
        plan = C.read(C.PROMO / "launch-plan-2026-12-20.md")
        self.assertEqual(C.plan_issues(plan), [])
        self.assertTrue(any("Day 14" in i for i in C.plan_issues(plan.replace("| Day 14 |", "| Day X |"))))
        self.assertTrue(any("Accounts Dave needs" in i for i in C.plan_issues(plan.replace("## Accounts Dave needs", "## Accounts"))))
        self.assertTrue(any("No account yet" in i for i in C.plan_issues(plan.replace("No account yet", "Has account"))))
        broken = re.sub(r"^\*\*([^*\n]+\?)\*\*\s*$", r"\1", plan, flags=re.M)
        self.assertTrue(any("question replies" in i for i in C.plan_issues(broken)))

    def test_description_one_paragraph(self):
        desc = C.read(C.PROMO / "asset-pack-description.txt")
        self.assertEqual(C.description_issues(desc), [])
        two = desc.rstrip() + "\n\nSecond paragraph here."
        self.assertTrue(any("one paragraph" in i for i in C.description_issues(two)))
        self.assertTrue(any("promise" in i for i in C.description_issues(desc + " This will earn money.")))
        self.assertTrue(any("em dash" in i for i in C.description_issues(desc + " \u2014 extra")))

    def test_zip_guards_and_video(self):
        zip_path = C.PRESS / "resonance-launch-kit.zip"
        self.assertEqual(C.zip_issues(zip_path), [])
        with tempfile.TemporaryDirectory() as td:
            bad = Path(td) / "bad.zip"
            with zipfile.ZipFile(zip_path) as src, zipfile.ZipFile(bad, "w", zipfile.ZIP_DEFLATED) as dst:
                for info in src.infolist():
                    data = src.read(info.filename)
                    if info.filename.endswith("description.txt"):
                        data = data.replace(b"Resonance is", b"Resonance \xe2\x80\x94 is")
                    if info.filename.endswith("press-release.pdf"):
                        data = b"not a valid paid file"
                    dst.writestr(info, data)
                    if info.filename.endswith("README.txt"):
                        dst.writestr("resonance-launch-kit/Resonance_CREW_v1.0.zip", b"fake paid zip")
            issues = C.zip_issues(bad)
            self.assertTrue(any("em dash" in i for i in issues), issues)
            self.assertTrue(any("paid or tier file" in i or "PAID" in i for i in issues), issues)
        # Size guard.
        self.assertLess(zip_path.stat().st_size, 25000000)

    def test_page_and_shops_link_guard(self):
        html = C.read(C.PRESS / "launch-kit.html")
        self.assertEqual(C.launch_page_issues(html), [])
        shops = C.read(C.PUBLIC / "shops.html")
        self.assertIsNone(C.shops_link_issue(shops))
        self.assertIsNotNone(C.shops_link_issue(shops.replace('href="press/launch-kit.html"', 'href="press/missing.html"')))
        self.assertIn('var PAYMENT_URL = "";', C.read(C.PUBLIC / "index.html"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
