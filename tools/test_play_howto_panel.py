#!/usr/bin/env python3
"""Browser tests for the demo How to play panel in play.html.

Checks that the panel:
  - opens from the title screen button and from the player-count picker button
  - closes with its one Close button, Escape or a click on the dark backdrop
  - traps nothing: Tab and Shift+Tab leave the panel, and the page still scrolls
  - returns focus to the button that opened it
  - carries the screen-reader markup (role=dialog, aria-modal=false, labelled title)
  - lists four short rules, one line each, true to the game, with no value or
    rarity promises
  - fits 360 x 640 and 390 x 844 with no scrolling cut off

Run:  python3 tools/test_play_howto_panel.py
Needs: pip install playwright && python3 -m playwright install chromium
"""
from __future__ import annotations

import functools
import http.server
import sys
import threading
import unittest
from pathlib import Path

try:
    from playwright.sync_api import sync_playwright
except ImportError as exc:  # pragma: no cover
    raise SystemExit(
        "playwright is not installed. Run: pip install playwright && "
        "python3 -m playwright install chromium"
    ) from exc

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SITE = ROOT / "public" if (ROOT / "public" / "play.html").is_file() else ROOT

EXPECTED_RULES = (
    "Spend Signal to buy cards from the Array row.",
    "Cards work better together when you play the same band.",
    "The crew shares one goal.",
    "Win the mission before the threat reaches the end.",
)
BANNED_WORDS = (
    "rare", "value", "worth", "powerful", "best", "price", "$", "expensive",
    "guarantee", "investment", "resale", "legendary", "epic", "foil", "mint",
    "profit", "valuable",
)


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):  # noqa: D401 - keep test output clean
        pass


class HowToPanelTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        handler = functools.partial(QuietHandler, directory=str(SITE))
        cls.server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
        cls.port = cls.server.server_address[1]
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()
        cls.url = f"http://127.0.0.1:{cls.port}/play.html"
        cls.pw = sync_playwright().start()
        cls.browser = cls.pw.chromium.launch(
            headless=True, args=["--no-sandbox", "--disable-dev-shm-usage"]
        )

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.pw.stop()
        cls.server.shutdown()
        cls.server.server_close()

    # ------------------------------------------------------------ helpers
    def new_page(self, width, height, touch=False):
        ctx = self.browser.new_context(
            viewport={"width": width, "height": height},
            is_mobile=touch,
            has_touch=touch,
        )
        page = ctx.new_page()
        page.set_default_timeout(20000)
        errors = []
        page.on("console", lambda m: errors.append(m.text[:200]) if m.type == "error" else None)
        page.on("pageerror", lambda e: errors.append("PAGEERROR " + str(e)[:200]))
        page.goto(self.url, wait_until="load")
        page.wait_for_selector('html[data-demo-ready="1"]', timeout=15000)
        page.evaluate("() => document.fonts.ready")
        page.wait_for_timeout(900)
        self.addCleanup(ctx.close)
        return page, errors

    @staticmethod
    def state(page):
        return page.evaluate(
            """() => {
              const q = (s) => document.querySelector(s);
              const rc = (e) => { if (!e) return null; const b = e.getBoundingClientRect();
                return {t: b.top, b: b.bottom, l: b.left, r: b.right, w: b.width, h: b.height}; };
              const vis = (s) => { const e = q(s); if (!e) return false;
                const b = e.getBoundingClientRect(); const c = getComputedStyle(e);
                return !e.hidden && b.width > 0 && b.height > 0 && c.display !== 'none' && c.visibility !== 'hidden'; };
              const panel = q('#howto-panel');
              const overlay = q('#howto-overlay');
              const active = document.activeElement;
              return {
                vw: innerWidth, vh: innerHeight,
                pageScrollW: document.documentElement.scrollWidth,
                pageScrollY: Math.round(scrollY),
                started: document.documentElement.classList.contains('demo-started'),
                activeId: active ? (active.id || active.tagName) : null,
                activeInPanel: !!(panel && active && panel.contains(active)),
                overlayHidden: overlay ? overlay.hidden : null,
                panelVisible: vis('#howto-panel'),
                panel: rc(panel),
                panelScrollH: panel ? panel.scrollHeight : 0,
                panelClientH: panel ? panel.clientHeight : 0,
                panelScrollW: panel ? panel.scrollWidth : 0,
                panelClientW: panel ? panel.clientWidth : 0,
                panelRole: panel ? panel.getAttribute('role') : null,
                panelModal: panel ? panel.getAttribute('aria-modal') : null,
                panelLabelledBy: panel ? panel.getAttribute('aria-labelledby') : null,
                panelTitle: (q('#' + (panel ? panel.getAttribute('aria-labelledby') : '')) || {}).textContent || '',
                panelButtons: panel ? [...panel.querySelectorAll('button')].map((b) => b.innerText.trim()) : [],
                close: rc(q('#howto-close')),
                titleBtn: rc(q('#howto-title-btn')),
                pickerBtn: rc(q('#howto-picker-btn')),
                grid: rc(q('#attune-grid')),
                bodyOverflow: getComputedStyle(document.body).overflow,
                htmlOverflow: getComputedStyle(document.documentElement).overflow,
                bodyInert: document.body.hasAttribute('inert'),
                mainInert: !!(q('main') && q('main').hasAttribute('inert')),
                titleBtnAria: q('#howto-title-btn') ? {popup: q('#howto-title-btn').getAttribute('aria-haspopup'), controls: q('#howto-title-btn').getAttribute('aria-controls')} : null,
                pickerBtnAria: q('#howto-picker-btn') ? {popup: q('#howto-picker-btn').getAttribute('aria-haspopup'), controls: q('#howto-picker-btn').getAttribute('aria-controls')} : null,
              };
            }"""
        )

    @staticmethod
    def inside(rect, width, height):
        return (
            rect is not None
            and rect["t"] >= -0.5
            and rect["l"] >= -0.5
            and rect["b"] <= height + 0.5
            and rect["r"] <= width + 0.5
        )

    def assert_fits(self, page, width, height, where):
        s = self.state(page)
        self.assertTrue(s["panelVisible"], f"{where}: panel is not visible")
        self.assertEqual(s["overlayHidden"], False, f"{where}: overlay is still hidden")
        self.assertGreater(s["vw"], 0)
        self.assertEqual((s["vw"], s["vh"]), (width, height), f"{where}: viewport changed")
        for key in ("panel", "close"):
            self.assertTrue(
                self.inside(s[key], width, height),
                f"{where}: {key} is cut off: {s[key]} in {width}x{height}",
            )
        self.assertLessEqual(
            s["panelScrollH"], s["panelClientH"] + 1,
            f"{where}: panel needs inner scrolling ({s['panelScrollH']} > {s['panelClientH']})",
        )
        self.assertLessEqual(
            s["panelScrollW"], s["panelClientW"] + 1,
            f"{where}: panel scrolls sideways",
        )
        self.assertLessEqual(s["pageScrollW"], width, f"{where}: page scrolls sideways")
        self.assertGreaterEqual(s["close"]["h"], 44, f"{where}: Close button is too small to tap")
        self.assertTrue(self.inside(s["close"], width, height), f"{where}: Close button cut off")
        rules = page.evaluate(
            """() => {
              const p = document.getElementById('howto-panel').getBoundingClientRect();
              return [...document.querySelectorAll('.howto-rules li')].map((li) => {
                const b = li.getBoundingClientRect();
                return {text: li.innerText.replace(/\\s+/g, ' ').trim(),
                        inside: b.top >= p.top - 1 && b.bottom <= p.bottom + 1 && b.left >= p.left - 1 && b.right <= p.right + 1,
                        h: b.height, w: b.width};
              });
            }"""
        )
        self.assertEqual(len(rules), 4, f"{where}: expected 4 rule lines")
        for i, rule in enumerate(rules):
            self.assertTrue(rule["inside"], f"{where}: rule {i + 1} is outside the panel or cut off")
            self.assertGreater(rule["h"], 20, f"{where}: rule {i + 1} has no height")
            self.assertGreater(rule["w"], 100, f"{where}: rule {i + 1} has no width")
        self.assertEqual(s["activeId"], "howto-panel", f"{where}: focus did not move into the panel")
        return s

    def assert_closed_and_focus(self, page, opener_id, where):
        s = self.state(page)
        self.assertTrue(s["overlayHidden"], f"{where}: overlay is not hidden")
        self.assertFalse(s["panelVisible"], f"{where}: panel is still visible")
        self.assertEqual(s["activeId"], opener_id, f"{where}: focus did not return to the opener")
        # The panel is out of the page flow when closed.
        box = page.evaluate("() => { const p = document.getElementById('howto-panel'); const b = p.getBoundingClientRect(); return b.width + b.height; }")
        self.assertEqual(box, 0, f"{where}: closed panel still takes space")

    # -------------------------------------------------------------- tests
    def test_rules_copy_and_screen_reader_markup(self):
        page, errors = self.new_page(390, 844, touch=True)
        s = self.state(page)
        self.assertTrue(s["overlayHidden"], "panel must start closed")
        self.assertFalse(s["panelVisible"], "panel must start hidden")
        self.assertEqual(s["titleBtnAria"], {"popup": "dialog", "controls": "howto-panel"})
        self.assertEqual(s["pickerBtnAria"], {"popup": "dialog", "controls": "howto-panel"})
        page.tap("#howto-title-btn")
        page.wait_for_timeout(200)
        s = self.state(page)
        self.assertEqual(s["panelRole"], "dialog")
        self.assertEqual(s["panelModal"], "false", "panel must not claim to trap focus (aria-modal=false)")
        self.assertEqual(s["panelLabelledBy"], "howto-title")
        self.assertEqual(s["panelTitle"].strip(), "How to play")
        self.assertEqual(s["panelButtons"], ["Close"], "panel must have one clear close button")
        self.assertEqual(
            page.locator("#howto-close").evaluate("e => e.getAttribute('type')"), "button"
        )
        rules = page.evaluate(
            """() => [...document.querySelectorAll('.howto-rules li')].map((li) => {
                 const spans = li.querySelectorAll('span');
                 return {num: spans[0].textContent.trim(), text: spans[1].textContent.trim(), raw: li.textContent};
               })"""
        )
        self.assertEqual(len(rules), 4)
        for i, (rule, want) in enumerate(zip(rules, EXPECTED_RULES)):
            self.assertEqual(rule["num"], str(i + 1), f"rule {i + 1} number")
            self.assertEqual(rule["text"], want, f"rule {i + 1} text")
            self.assertEqual("".join(rule["raw"].split()), str(i + 1) + "".join(want.split()), f"rule {i + 1} line")
            self.assertTrue(rule["text"].endswith("."), f"rule {i + 1} must be one sentence")
            self.assertEqual(rule["text"].count("."), 1, f"rule {i + 1} must be one short line")
            self.assertNotIn("\n", rule["text"])
            self.assertLessEqual(len(rule["text"].split()), 13, f"rule {i + 1} is too long for one line")
        panel_text = page.inner_text("#howto-panel").lower()
        for word in BANNED_WORDS:
            self.assertNotIn(word, panel_text, f"panel must not promise value or rarity: {word!r}")
        # The rules match the demo data: win at 70 Harmony, lose at Dissonance 9,
        # the Array is a row of four face-up station cards, and Signal buys them.
        data = page.evaluate("() => JSON.parse(document.getElementById('demo-data').textContent)")
        self.assertEqual(data["goal"], 70)
        self.assertEqual(data["limit"], 9)
        self.assertEqual(page.inner_text("#array-title").strip(), "The Array")
        self.assertEqual(page.locator("#array-cards > *").count(), 4, "the Array row must show 4 cards")
        self.assertIn("signal", page.inner_text(".hud-signal").lower())
        self.assertIn("spend it at the array", page.inner_text(".hud-signal .hud-note").lower())
        buy_hint = data["families"]["crew"]["turns"][0]["buy_hint"]
        self.assertTrue(buy_hint.lower().startswith("spend ") and "signal on " in buy_hint.lower(), buy_hint)
        self.assertIn("signal", page.inner_text("#attune-signal").lower())
        self.assertEqual(errors, [])
        page.tap("#howto-close")

    def test_opens_from_title_button_and_returns_focus(self):
        for width, height in ((390, 844), (360, 640)):
            with self.subTest(size=f"{width}x{height}"):
                page, errors = self.new_page(width, height, touch=True)
                s = self.state(page)
                self.assertTrue(
                    self.inside(s["titleBtn"], width, height),
                    f"title How to play button not fully in view: {s['titleBtn']}",
                )
                self.assertGreaterEqual(s["titleBtn"]["h"], 44, "title button too small to tap")
                page.tap("#howto-title-btn")
                page.wait_for_timeout(250)
                self.assert_fits(page, width, height, f"title {width}x{height}")
                page.tap("#howto-close")
                page.wait_for_timeout(200)
                self.assert_closed_and_focus(page, "howto-title-btn", f"title {width}x{height}")
                self.assertEqual(errors, [])

    def test_opens_from_player_count_picker_and_returns_focus(self):
        for width, height in ((390, 844), (360, 640)):
            with self.subTest(size=f"{width}x{height}"):
                page, errors = self.new_page(width, height, touch=True)
                page.tap("#play-start-btn")
                page.wait_for_timeout(1100)
                s = self.state(page)
                self.assertTrue(s["started"], "Play must start the demo")
                before = page.evaluate(
                    "() => ({fam: document.getElementById('pick-crew').getAttribute('aria-pressed'), mode: document.getElementById('pick-solo').getAttribute('aria-pressed'), round: document.getElementById('hud-round').textContent, harmony: document.getElementById('hud-harmony').textContent, dis: document.getElementById('hud-dissonance').textContent})"
                )
                self.assertEqual(before["fam"], "true")
                self.assertEqual(before["mode"], "true")
                self.assertEqual((before["round"], before["harmony"], before["dis"]), ("1", "0", "0"))
                if not self.inside(s["pickerBtn"], width, height):
                    # On 360 x 640 the top of the picker bar can sit above the edge
                    # because the first Attune pick stays in view; scroll up to it.
                    page.locator("#howto-picker-btn").scroll_into_view_if_needed()
                    page.wait_for_timeout(200)
                page.tap("#howto-picker-btn")
                page.wait_for_timeout(250)
                self.assert_fits(page, width, height, f"picker {width}x{height}")
                page.tap("#howto-close")
                page.wait_for_timeout(200)
                self.assert_closed_and_focus(page, "howto-picker-btn", f"picker {width}x{height}")
                after = page.evaluate(
                    "() => ({fam: document.getElementById('pick-crew').getAttribute('aria-pressed'), mode: document.getElementById('pick-solo').getAttribute('aria-pressed'), round: document.getElementById('hud-round').textContent, harmony: document.getElementById('hud-harmony').textContent, dis: document.getElementById('hud-dissonance').textContent})"
                )
                self.assertEqual(before, after, "opening and closing How to play must not change the game")
                self.assertEqual(errors, [])

    def test_keyboard_enter_escape_and_no_focus_trap(self):
        page, errors = self.new_page(390, 844)
        # Title button: Enter opens, focus lands on the panel.
        page.focus("#howto-title-btn")
        page.keyboard.press("Enter")
        page.wait_for_timeout(250)
        s = self.assert_fits(page, 390, 844, "keyboard title")
        self.assertEqual(s["activeId"], "howto-panel")
        # Tab reaches the Close button, then leaves the panel (traps nothing).
        page.keyboard.press("Tab")
        self.assertEqual(self.state(page)["activeId"], "howto-close")
        page.keyboard.press("Tab")
        s = self.state(page)
        self.assertFalse(s["activeInPanel"], "Tab must leave the panel: focus is trapped")
        self.assertFalse(s["panelVisible"] is False, "panel must stay open while focus moves")
        # Shift+Tab from the panel goes back into the page, not around the panel.
        page.evaluate("() => document.getElementById('howto-panel').focus()")
        page.keyboard.press("Shift+Tab")
        s = self.state(page)
        self.assertFalse(s["activeInPanel"], "Shift+Tab must leave the panel: focus is trapped")
        # Escape closes and returns focus to the title button.
        page.keyboard.press("Escape")
        page.wait_for_timeout(200)
        self.assert_closed_and_focus(page, "howto-title-btn", "keyboard title Escape")
        # Space opens from title, Escape closes again.
        page.keyboard.press("Space")
        page.wait_for_timeout(250)
        self.assertTrue(self.state(page)["panelVisible"], "Space must open the panel")
        page.keyboard.press("Escape")
        page.wait_for_timeout(200)
        self.assert_closed_and_focus(page, "howto-title-btn", "keyboard title Space")
        # The page still scrolls while the panel is open and nothing is inert.
        page.evaluate("() => window.scrollTo(0, 0)")
        page.wait_for_timeout(150)
        page.focus("#howto-title-btn")
        page.keyboard.press("Enter")
        page.wait_for_timeout(250)
        s = self.state(page)
        for key in ("bodyOverflow", "htmlOverflow"):
            self.assertNotEqual(s[key], "hidden", f"{key} must not lock scrolling")
        self.assertFalse(s["bodyInert"] or s["mainInert"], "page content must not be inert")
        y0 = s["pageScrollY"]
        page.mouse.move(195, 700)
        page.mouse.wheel(0, 400)
        page.wait_for_timeout(300)
        y1 = self.state(page)["pageScrollY"]
        self.assertGreater(y1, y0, "the page must still scroll while the panel is open")
        # Escape closes and focus returns to the title button.
        page.keyboard.press("Escape")
        page.wait_for_timeout(200)
        self.assert_closed_and_focus(page, "howto-title-btn", "keyboard title after scroll")
        self.assertEqual(errors, [])

    def test_keyboard_on_picker_button(self):
        page, errors = self.new_page(390, 844)
        page.click("#play-start-btn")
        page.wait_for_timeout(1100)
        page.focus("#howto-picker-btn")
        page.keyboard.press("Enter")
        page.wait_for_timeout(250)
        s = self.assert_fits(page, 390, 844, "keyboard picker")
        self.assertEqual(s["activeId"], "howto-panel")
        page.keyboard.press("Tab")
        self.assertEqual(self.state(page)["activeId"], "howto-close")
        # Enter on the Close button closes and returns focus to the picker button.
        page.keyboard.press("Enter")
        page.wait_for_timeout(200)
        self.assert_closed_and_focus(page, "howto-picker-btn", "keyboard picker close")
        self.assertEqual(errors, [])

    def test_backdrop_click_closes_and_returns_focus(self):
        page, errors = self.new_page(390, 844, touch=True)
        page.tap("#howto-title-btn")
        page.wait_for_timeout(250)
        self.assertTrue(self.state(page)["panelVisible"])
        page.mouse.click(4, 4)
        page.wait_for_timeout(200)
        self.assert_closed_and_focus(page, "howto-title-btn", "backdrop click")
        self.assertEqual(errors, [])

    def test_play_while_panel_open_does_not_leave_it_stuck(self):
        page, errors = self.new_page(390, 844)
        page.focus("#howto-title-btn")
        page.keyboard.press("Enter")
        page.wait_for_timeout(250)
        self.assertTrue(self.state(page)["panelVisible"])
        # A keyboard user who tabs out to Play and presses Enter must not leave
        # the panel floating over the running demo.
        page.evaluate("() => document.getElementById('play-start-btn').click()")
        page.wait_for_timeout(400)
        s = self.state(page)
        self.assertTrue(s["started"], "Play must start the demo")
        self.assertTrue(s["overlayHidden"], "panel must close when the demo starts")
        self.assertGreaterEqual(s["pageScrollY"], 1, "Play must still scroll to the pickers")
        self.assertTrue(s["activeId"].startswith("pick-"), f"focus should land on a picker, got {s['activeId']}")
        self.assertEqual(errors, [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
