#!/usr/bin/env python3
"""
Tests for the Resonance launch kit checker.

Run:  .venv/bin/python tools/test_check_launch_kit.py
"""
import importlib.util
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

    def test_starter_pack_pdfs_cards_and_page_counts(self):
        for name, kind, paper, pages in C.STARTER_PACK_FILES:
            path = C.PUBLIC / name
            self.assertTrue(path.is_file(), name)
            self.assertEqual(C.starter_pdf_issues(path, kind, paper, pages), [], name)
        import pymupdf
        doc = pymupdf.open(str(C.PUBLIC / "resonance-starter-pack.pdf"))
        txt = "\n".join(page.get_text() for page in doc)
        doc.close()
        self.assertEqual(C.starter_card_issues(txt), [])
        self.assertEqual(C.starter_text_issues(txt, "pack"), [])
        # Missing one card code must fail the card count.
        missing = txt.replace("SP-S06", "SP-S0X")
        issues = C.starter_text_issues(missing, "pack")
        self.assertTrue(any("card codes" in i for i in issues), issues)
        self.assertTrue(any("SP-S06" in i for i in issues), issues)
        # Missing the declared card count must fail.
        no_count = re.sub(r"6\s*(?:E\s*X\s*T\s*R\s*A\s*C\s*A\s*R\s*D\s*S|EXTRA\s+CARDS)", "", txt, flags=re.I)
        issues = C.starter_text_issues(no_count, "pack")
        self.assertTrue(any("6 EXTRA CARDS" in i for i in issues), issues)
        # A synthetic text with zero cards fails too.
        self.assertTrue(any("0 Starter Pack card codes" in i for i in C.starter_card_issues("Starter Pack")))
        # Em dash and paid markers fail.
        self.assertTrue(any("em dash" in i for i in C.starter_text_issues(txt + "\nBad \u2014 line", "pack")))
        paid_issues = C.starter_text_issues(txt + "\nARCHITECT $15", "pack")
        self.assertTrue(any("paid" in i or "tier" in i for i in paid_issues), paid_issues)
        # Rules summary is one page and lists all 6 cards.
        ds = pymupdf.open(str(C.PUBLIC / "resonance-starter-rules-summary.pdf"))
        self.assertEqual(ds.page_count, 1)
        stxt = ds[0].get_text()
        ds.close()
        self.assertEqual(C.starter_card_issues(stxt, require_declared=False), [])
        broken_st = stxt.replace("SP-S03", "SP-S0X")
        self.assertTrue(any("card codes" in i for i in C.starter_card_issues(broken_st, require_declared=False)))
        self.assertTrue(any("em dash" in i for i in C.starter_text_issues(stxt + "\n\u2014", "summary")))

    def test_shops_start_path_starter_cards_and_broken_links(self):
        shops = C.read(C.PUBLIC / "shops.html")
        self.assertEqual(C.shops_starter_issues(shops), [])
        self.assertEqual(C.html_target_issues(shops, C.PUBLIC), [])
        self.assertEqual(C.html_url_issues(shops), [])
        # Start here order: rules summary, starter pack, free taster, paid tiers.
        parser = C.StartPathParser()
        parser.feed(shops)
        self.assertEqual([s["headings"][0] for s in parser.steps],
                         ["Rules summary", "Starter Pack", "Free taster", "Paid tiers"])
        swapped = shops.replace("<h3>Starter Pack</h3>", "<h3>Free taster</h3>", 1)
        issues = C.shops_starter_issues(swapped)
        self.assertTrue(any("order" in i for i in issues), issues)
        # A broken Starter Pack link fails as a broken link and as a missing download.
        broken = shops.replace('href="resonance-starter-pack.pdf" download',
                               'href="resonance-starter-missing.pdf" download')
        link_issues = C.html_target_issues(broken, C.PUBLIC)
        self.assertTrue(any("broken relative link" in i and "resonance-starter-missing.pdf" in i for i in link_issues), link_issues)
        starter_issues = C.shops_starter_issues(broken)
        self.assertTrue(any("download link for resonance-starter-pack.pdf" in i for i in starter_issues), starter_issues)
        # Missing the paired Starter Pack free card fails.
        no_card = shops.replace('<article class="file-card file-card--starter">', '<article class="file-card">')
        self.assertTrue(any("Starter Pack file card" in i for i in C.shops_starter_issues(no_card)))
        # An em dash in the Shops page fails both the page guard and the Starter Pack check.
        dashed = shops.replace("Start here", "Start here \u2014", 1)
        self.assertIsNotNone(C.shops_link_issue(dashed))
        self.assertTrue(any("em dash" in i for i in C.shops_starter_issues(dashed)))
        self.assertIn('href="resonance-starter-rules-summary.pdf" download', shops)
        self.assertIn('href="resonance-starter-rules-summary-letter.pdf" download', shops)
        self.assertIn('href="resonance-starter-pack.pdf" download', shops)
        self.assertIn('href="resonance-starter-pack-letter.pdf" download', shops)

    @staticmethod
    def _book_pdf(path, pages=12, extra_text="", letter=False):
        import pymupdf
        doc = pymupdf.open()
        w, h = (612, 792) if letter else (595.2756, 841.8898)
        lines = (
            "CAMPAIGN BOOK TWO", "THE LONG ECHO", "12 PAGES", "3 SOLO MISSIONS",
            "FIRST ECHO", "SECOND ECHO", "LAST ECHO", "STARTER PACK", "CAMPAIGN LOG",
            "SOLO MISSION 1 OF 3", "SOLO MISSION 2 OF 3", "SOLO MISSION 3 OF 3",
            "SP-S01 SP-S02 SP-S03 SP-S04 SP-S05 SP-S06",
        )
        font = str(C.ROOT / "pack" / "fonts" / "Barlow-Regular.ttf")
        for i in range(pages):
            page = doc.new_page(width=w, height=h)
            page.insert_font(fontname="Barlow", fontfile=font)
            if i == 0:
                for n, line in enumerate(lines):
                    page.insert_text((30, 40 + n * 14), line, fontsize=8, fontname="Barlow")
                if extra_text:
                    page.insert_text((30, 280), extra_text, fontsize=8, fontname="Barlow")
        doc.save(str(path))
        doc.close()

    @classmethod
    def _book_root(cls, d):
        (d / "pack").mkdir(parents=True, exist_ok=True)
        (d / "pack" / "build_campaign_book.py").write_text(
            'TOTAL_PAGES = 12\n"The Long Echo" "First Echo" "Second Echo" "Last Echo"\n'
            '"SP-S01" "SP-S06" "Campaign Log" "Starter Pack" "12 PAGES" "3 SOLO MISSIONS"\n',
            encoding="utf-8")
        (d / "campaign_book").mkdir(parents=True, exist_ok=True)
        (d / "downloads" / "ARCHITECT").mkdir(parents=True, exist_ok=True)
        (d / "downloads" / "zips").mkdir(parents=True, exist_ok=True)
        (d / "downloads" / "CREW").mkdir(parents=True, exist_ok=True)
        (d / "downloads" / "BROADCAST").mkdir(parents=True, exist_ok=True)
        (d / "downloads" / "CREW" / "crew-base.pdf").write_bytes(b"%PDF-1.4\n")
        (d / "downloads" / "ARCHITECT" / "architect-extra.pdf").write_bytes(b"%PDF-1.4\n")
        (d / "downloads" / "BROADCAST" / "broadcast-extra.pdf").write_bytes(b"%PDF-1.4\n")
        for fn in C.CAMPAIGN_BOOK_FILES:
            letter = "_Letter_" in fn
            cls._book_pdf(d / "campaign_book" / fn, letter=letter)
            shutil.copy(d / "campaign_book" / fn, d / "downloads" / "ARCHITECT" / fn)
        cls._write_tier_zips(d)
        return d

    @staticmethod
    def _write_tier_zips(d, drop=None):
        zips = d / "downloads" / "zips"
        members = {
            "Resonance_CREW_v1.0.zip": ("CREW",),
            "Resonance_ARCHITECT_v1.0.zip": ("CREW", "ARCHITECT"),
            "Resonance_BROADCAST_v1.0.zip": ("CREW", "ARCHITECT", "BROADCAST"),
        }
        for name, folders in members.items():
            with zipfile.ZipFile(zips / name, "w") as zf:
                for folder in folders:
                    for path in sorted((d / "downloads" / folder).iterdir()):
                        if path.is_file() and drop != (name, folder + "/" + path.name):
                            zf.writestr(folder + "/" + path.name, path.read_bytes())

    def test_campaign_book_page_count_zip_member_and_em_dash(self):
        with tempfile.TemporaryDirectory() as td:
            d = self._book_root(Path(td))
            self.assertEqual(C.campaign_book_issues(d), [])
            # Wrong page count fails.
            fn = C.CAMPAIGN_BOOK_FILES[0]
            self._book_pdf(d / "campaign_book" / fn, pages=11)
            shutil.copy(d / "campaign_book" / fn, d / "downloads" / "ARCHITECT" / fn)
            issues = C.campaign_book_issues(d)
            self.assertTrue(any("has 11 pages, expected 12" in i for i in issues), issues)
            # Restore, then drop one Book Two file from the ARCHITECT ZIP.
            self._book_pdf(d / "campaign_book" / fn)
            shutil.copy(d / "campaign_book" / fn, d / "downloads" / "ARCHITECT" / fn)
            self._write_tier_zips(d, drop=("Resonance_ARCHITECT_v1.0.zip", "ARCHITECT/" + fn))
            issues = C.campaign_book_issues(d)
            self.assertTrue(any("Resonance_ARCHITECT_v1.0.zip is missing Campaign Book Two file" in i
                                for i in issues), issues)
            # Drop one Book Two file from the BROADCAST ZIP too.
            self._write_tier_zips(d, drop=("Resonance_BROADCAST_v1.0.zip", "ARCHITECT/" + fn))
            issues = C.campaign_book_issues(d)
            self.assertTrue(any("Resonance_BROADCAST_v1.0.zip is missing Campaign Book Two file" in i
                                for i in issues), issues)
            # A missing non-book required file also fails.
            self._write_tier_zips(d, drop=("Resonance_ARCHITECT_v1.0.zip", "ARCHITECT/architect-extra.pdf"))
            issues = C.campaign_book_issues(d)
            self.assertTrue(any("Resonance_ARCHITECT_v1.0.zip is missing tier file "
                                "ARCHITECT/architect-extra.pdf" in i for i in issues), issues)
            # Em dash inside a Book Two PDF fails.
            self._write_tier_zips(d)
            self._book_pdf(d / "campaign_book" / fn, extra_text="Bad \u2014 line")
            shutil.copy(d / "campaign_book" / fn, d / "downloads" / "ARCHITECT" / fn)
            issues = C.campaign_book_issues(d)
            self.assertTrue(any("contains an em dash" in i for i in issues), issues)
            # Em dash in the builder fails.
            self._book_pdf(d / "campaign_book" / fn)
            shutil.copy(d / "campaign_book" / fn, d / "downloads" / "ARCHITECT" / fn)
            b = d / "pack" / "build_campaign_book.py"
            b.write_text(b.read_text(encoding="utf-8") + "# bad \u2014 line\n", encoding="utf-8")
            issues = C.campaign_book_issues(d)
            self.assertTrue(any("build_campaign_book.py contains an em dash" in i for i in issues), issues)

    def test_campaign_site_counts_and_em_dash(self):
        self.assertEqual(C.campaign_site_issues(C.PUBLIC), [])
        with tempfile.TemporaryDirectory() as td:
            d = Path(td)
            for name in ("shops.html", "order.html", "index.html", "preview.html", "learn.html",
                         "play.html", "review.html", "thank-you.html"):
                shutil.copy(C.PUBLIC / name, d / name)
            self.assertEqual(C.campaign_site_issues(d), [])
            p = d / "shops.html"
            p.write_text(p.read_text(encoding="utf-8").replace("Start here", "Start here \u2014", 1),
                         encoding="utf-8")
            issues = C.campaign_site_issues(d)
            self.assertTrue(any("shops.html contains an em dash" in i for i in issues), issues)
            shutil.copy(C.PUBLIC / "shops.html", p)
            old = d / "index.html"
            old.write_text(old.read_text(encoding="utf-8").replace("66 or 74", "54 or 62"),
                           encoding="utf-8")
            issues = C.campaign_site_issues(d)
            self.assertTrue(any("index.html missing updated count" in i for i in issues), issues)

    def test_pdf_checker_fails_page_count_zip_and_dash(self):
        spec = importlib.util.spec_from_file_location("res_check_pdfs", C.ROOT / "pack" / "check_pdfs.py")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        with tempfile.TemporaryDirectory() as td:
            d = self._book_root(Path(td))
            book_dir = d / "campaign_book"
            arch_dir = d / "downloads" / "ARCHITECT"
            zips_dir = d / "downloads" / "zips"
            self.assertEqual(mod.campaign_package_issues(book_dir, arch_dir, zips_dir, []), [])
            # page count is checked by check_pdf
            fn = C.CAMPAIGN_BOOK_FILES[0]
            bad = d / "Resonance_Campaign_Book_Two_A4_Colour.pdf"
            self._book_pdf(bad, pages=11)
            res = mod.check_pdf(str(bad), "campaign_book/bad11.pdf", "campaign_book")
            self.assertTrue(any("page count 11, expected 12" in e for e in res["errs"]), res["errs"])
            # missing tier ZIP member
            self._write_tier_zips(d, drop=("Resonance_ARCHITECT_v1.0.zip", "ARCHITECT/" + fn))
            errs = mod.campaign_package_issues(book_dir, arch_dir, zips_dir, [])
            self.assertTrue(any("missing Campaign Book Two file" in e for e in errs), errs)
            # missing non-book tier file also fails
            self._write_tier_zips(d, drop=("Resonance_ARCHITECT_v1.0.zip", "CREW/crew-base.pdf"))
            errs = mod.campaign_package_issues(book_dir, arch_dir, zips_dir, [])
            self.assertTrue(any("missing tier file CREW/crew-base.pdf" in e for e in errs), errs)
            # em dash in a changed public file
            bad_html = d / "shops.html"
            bad_html.write_text("Bad \u2014 line", encoding="utf-8")
            self._write_tier_zips(d)
            errs = mod.campaign_package_issues(book_dir, arch_dir, zips_dir, [bad_html])
            self.assertTrue(any("contains an em dash" in e for e in errs), errs)

    def test_book_two_preview_pdfs_web_images_and_shops_card(self):
        for name, paper, _size, _sha in C.PREVIEW_FILES:
            self.assertEqual(C.book_two_preview_pdf_issues(C.PUBLIC / name, paper), [], name)
            self.assertIn('href="%s" download' % name, C.read(C.PUBLIC / "shops.html"))
        self.assertEqual(C.book_two_preview_site_issues(C.PUBLIC, C.ROOT / "downloads"), [])
        with tempfile.TemporaryDirectory() as td:
            bad = Path(td) / "one-page-preview.pdf"
            import pymupdf
            doc = pymupdf.open(str(C.PUBLIC / "resonance-campaign-book-two-preview.pdf"))
            doc.select([0])
            doc.save(str(bad))
            doc.close()
            issues = C.book_two_preview_pdf_issues(bad, "A4")
            self.assertTrue(any("has 1 pages, expected 2" in i for i in issues), issues)
            dashed = Path(td) / "dashed-preview.pdf"
            doc = pymupdf.open(str(C.PUBLIC / "resonance-campaign-book-two-preview.pdf"))
            doc[0].insert_text((40, 50), "Bad \u2014 line", fontsize=8, fontname="Barlow",
                               fontfile=str(C.ROOT / "pack/fonts/Barlow-Regular.ttf"))
            doc.save(str(dashed))
            doc.close()
            issues = C.book_two_preview_pdf_issues(dashed, "A4")
            self.assertTrue(any("em dash" in i for i in issues), issues)
        shops = C.read(C.PUBLIC / "shops.html")
        no_card = shops.replace('<article class="file-card file-card--preview">', '<article class="file-card">')
        self.assertTrue(any("preview file card" in i for i in C.shops_starter_issues(no_card)),
                        C.shops_starter_issues(no_card))
        no_anchor = shops.replace('id="book-two-preview"', 'id="preview"', 1)
        self.assertTrue(any("book-two-preview" in i for i in C.shops_starter_issues(no_anchor)),
                        C.shops_starter_issues(no_anchor))
        no_link = shops.replace('href="resonance-campaign-book-two-preview.pdf" download',
                                'href="resonance-campaign-missing.pdf" download')
        self.assertTrue(any("preview download links" in i for i in C.shops_starter_issues(no_link)),
                        C.shops_starter_issues(no_link))

    def test_order_page_steps_email_after_payment_and_timing(self):
        order_html = C.read(C.PUBLIC / "order.html")
        self.assertEqual(C.order_page_issues(order_html, C.PUBLIC), [])
        self.assertEqual(C.html_target_issues(order_html, C.PUBLIC), [])
        self.assertEqual(C.html_url_issues(order_html), [])
        for page in ("index.html", "learn.html", "preview.html", "play.html", "review.html",
                     "thank-you.html", "shops.html"):
            self.assertIn('href="order.html"', C.read(C.PUBLIC / page), page)
        missing_email = order_html.replace("mizeandmagic@outlook.com", "wrong@example.com")
        issues = C.order_page_issues(missing_email, C.PUBLIC)
        self.assertTrue(any("order and reply email" in i for i in issues) or
                        any("unexpected mailto address" in i for i in issues), issues)
        timed = order_html.replace("We match the payment and email your files.",
                                   "We match the payment and email your files within 24 hours.")
        issues = C.order_page_issues(timed, C.PUBLIC)
        self.assertTrue(any("timing wording" in i for i in issues), issues)
        dashed = order_html.replace("ORDER RESONANCE TODAY", "ORDER RESONANCE TODAY \u2014", 1)
        self.assertTrue(any("em dash" in i for i in C.order_page_issues(dashed, C.PUBLIC)))
        no_after = order_html.replace('id="after-payment"', 'id="after"', 1)
        self.assertTrue(any("#after-payment" in i for i in C.order_page_issues(no_after, C.PUBLIC)))


if __name__ == "__main__":
    unittest.main(verbosity=2)
