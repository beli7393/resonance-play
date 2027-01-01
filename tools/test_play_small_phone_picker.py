#!/usr/bin/env python3
"""Browser tests for the family and player pickers on very short phones (play.html).

At 360 x 568 and 320 x 568 the game opens on the pickers. Before cache v61 the
page scrolled past the picker to fit the Attune cards, so the family picker was
cut at the top (360 x 568: box top -14.2, label -8.2; 320 x 568: box top -64.8,
label -58.8, card names -26.7) and the family cards could not be read or
tapped. This test checks:
1. 360 x 568 and 320 x 568: the family picker, the players picker and every
   card (its name, sub text and Selected badge) sit fully inside the screen;
   each card is at least 44 px tall and 44 px wide; no text is clipped inside a
   card; no text blocks overlap each other or the picker title; the pickers do
   not overlap each other, the How to play pill or the HUD; both Attune cards
   are whole and the hand header starts on screen; each family and player card
   can be tapped and updates the pick without hiding the picker.
2. 414 x 896 and 1280 x 720 keep the whole picker and first view.

Run:  python3 tools/test_play_small_phone_picker.py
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

sys.path.insert(0, str(HERE))
import pw_browser  # noqa: E402

STATE_JS = r"""
() => {
  const q = (s) => document.querySelector(s);
  const box = (e) => {
    if (typeof e === 'string') e = q(e);
    if (!e) return null;
    const b = e.getBoundingClientRect();
    const c = getComputedStyle(e);
    if (e.hidden || c.display === 'none' || c.visibility === 'hidden' || (!b.width && !b.height)) return null;
    return {t: b.top, b: b.bottom, l: b.left, r: b.right, w: b.width, h: b.height};
  };
  const textRect = (e) => {
    const r = document.createRange();
    r.selectNodeContents(e);
    const b = r.getBoundingClientRect();
    return {t: b.top, b: b.bottom, l: b.left, r: b.right, w: b.width, h: b.height};
  };
  const card = (id) => {
    const e = q('#' + id);
    const badge = e.querySelector('.family-picked');
    const name = e.querySelector('.family-name');
    const sub = e.querySelector('.family-sub');
    const badgeShown = getComputedStyle(badge).display !== 'none';
    return {
      box: box(e), name: box(name), nameText: textRect(name), sub: box(sub), subText: textRect(sub),
      badge: box(badge), badgeText: badgeShown ? textRect(badge) : null, badgeShown,
      nameStr: name.textContent.trim(), subStr: sub.textContent.trim(), badgeStr: badge.textContent.trim(),
      pressed: e.getAttribute('aria-pressed'),
    };
  };
  return {
    vw: innerWidth, vh: innerHeight, sw: document.documentElement.scrollWidth, sy: Math.round(scrollY),
    started: document.documentElement.classList.contains('demo-started'),
    family: box('#family-picker'), familyLabel: box('#family-picker .family-bar-label'),
    familyLabelText: textRect(q('#family-picker .family-bar-label')),
    familyOpts: box('#family-picker .family-options'),
    mode: box('#mode-picker'), modeLabel: box('#mode-picker .family-bar-label'),
    modeLabelText: textRect(q('#mode-picker .family-bar-label')),
    modeOpts: box('#mode-picker .family-options'),
    help: box('.picker-help'), pill: box('#howto-picker-btn'),
    hud: box('.hud'), flow: box('#turn-steps'), top: box('.top'),
    grid: box('#attune-grid'), handHead: box('#hand-zone .zone-head'),
    cards: {
      crew: card('pick-crew'), architect: card('pick-architect'),
      solo: card('pick-solo'), duo: card('pick-duo'),
    },
  };
}
"""


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):  # noqa: D401 - keep test output clean
        pass


class SmallPhonePickerTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        handler = functools.partial(QuietHandler, directory=str(SITE))
        cls.server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
        cls.port = cls.server.server_address[1]
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()
        cls.url = f"http://127.0.0.1:{cls.port}/play.html"
        cls.pw = sync_playwright().start()
        cls.browser = pw_browser.launch(cls.pw)

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.pw.stop()
        cls.server.shutdown()
        cls.server.server_close()

    # ------------------------------------------------------------ helpers
    def new_page(self, width, height, touch=True):
        ctx = self.browser.new_context(
            viewport={"width": width, "height": height}, is_mobile=touch, has_touch=touch
        )
        page = ctx.new_page()
        page.set_default_timeout(20000)
        errors = []
        page.on("console", lambda m: errors.append(m.text[:200]) if m.type == "error" else None)
        page.on("pageerror", lambda e: errors.append("PAGEERROR " + str(e)[:200]))
        page.goto(self.url, wait_until="load")
        page.wait_for_selector('html[data-demo-ready="1"]', timeout=15000)
        page.evaluate("() => document.fonts.ready")
        page.wait_for_timeout(550)
        self.addCleanup(ctx.close)
        return page, errors

    @staticmethod
    def press(page, selector, touch=True, wait=350):
        if touch:
            page.tap(selector)
        else:
            page.click(selector)
        page.wait_for_timeout(wait)

    @staticmethod
    def state(page):
        return page.evaluate(STATE_JS)

    def start(self, page, touch=True):
        self.press(page, "#play-start-btn", touch, 1000)
        s = self.state(page)
        self.assertTrue(s["started"], "Play must start the demo")
        return s

    @staticmethod
    def overlaps(a, b, pad=0.5):
        return (
            a["l"] < b["r"] - pad and a["r"] > b["l"] + pad
            and a["t"] < b["b"] - pad and a["b"] > b["t"] + pad
        )

    def assert_inside(self, rect, width, height, where, key):
        self.assertIsNotNone(rect, f"{where}: {key} is not shown")
        self.assertGreaterEqual(rect["t"], -0.5, f"{where}: {key} is cut at the top ({rect['t']:.1f})")
        self.assertLessEqual(rect["b"], height + 0.5, f"{where}: {key} is cut at the bottom ({rect['b']:.1f} > {height})")
        self.assertGreaterEqual(rect["l"], -0.5, f"{where}: {key} starts off the left edge")
        self.assertLessEqual(rect["r"], width + 0.5, f"{where}: {key} ends past the right edge")

    def assert_in_box(self, inner, outer, where, key):
        self.assertIsNotNone(inner, f"{where}: {key} is not shown")
        self.assertGreaterEqual(inner["t"], outer["t"] - 0.5, f"{where}: {key} spills above its card")
        self.assertLessEqual(inner["b"], outer["b"] + 0.5, f"{where}: {key} spills below its card")
        self.assertGreaterEqual(inner["l"], outer["l"] - 0.5, f"{where}: {key} spills left of its card")
        self.assertLessEqual(inner["r"], outer["r"] + 0.5, f"{where}: {key} spills right of its card")

    def assert_picker_whole(self, s, width, height, where, first_view=True):
        self.assertLessEqual(s["sw"], width, f"{where}: page scrolls sideways ({s['sw']} > {width})")
        head_b = 0.0
        if width > 640:
            self.assertIsNotNone(s["top"], f"{where}: header is not shown")
            head_b = s["top"]["b"]
            self.assertGreaterEqual(head_b, 70, f"{where}: sticky header must be about 73 px")
        # Both picker bars and their titles sit whole on screen, clear of the header.
        for key in ("family", "familyLabel", "familyOpts", "help", "pill", "mode", "modeLabel", "modeOpts"):
            self.assert_inside(s[key], width, height, where, key)
            if key in ("family", "familyLabel", "familyOpts"):
                self.assertGreaterEqual(s[key]["t"], head_b - 0.5, f"{where}: {key} sits under the header")
        self.assertGreaterEqual(s["family"]["t"], head_b + 11 if width > 640 else 8,
                                f"{where}: family picker box must start clear of the header/top edge")
        self.assertGreaterEqual(s["familyLabelText"]["t"], head_b, f"{where}: family title sits under the header")
        self.assertGreaterEqual(s["modeLabelText"]["t"], head_b, f"{where}: player title sits under the header")
        self.assert_in_box(s["familyLabelText"], s["family"], where, "family title")
        self.assert_in_box(s["modeLabelText"], s["mode"], where, "players title")
        # The titles sit above their own cards.
        self.assertLessEqual(s["familyLabelText"]["b"], s["familyOpts"]["t"] + 0.5,
                             f"{where}: family title overlaps the family cards")
        self.assertLessEqual(s["modeLabelText"]["b"], s["modeOpts"]["t"] + 0.5,
                             f"{where}: players title overlaps the player cards")
        if width <= 640:
            # Phones stack the family picker, the pill row and the players picker.
            self.assertLessEqual(s["family"]["b"], s["help"]["t"] + 0.5, f"{where}: help row overlaps the family picker")
            self.assertLessEqual(s["pill"]["b"], s["mode"]["t"] + 0.5, f"{where}: How to play pill overlaps the players picker")
            self.assertGreaterEqual(s["pill"]["t"], s["familyOpts"]["b"] - 0.5,
                                    f"{where}: How to play pill overlaps the family cards")
            self.assertLessEqual(s["help"]["b"], s["mode"]["t"] + 0.5, f"{where}: help row overlaps the players picker")
        else:
            # Wide screens put the two pickers side by side with the pill between them.
            self.assertLessEqual(s["family"]["r"], s["pill"]["l"] + 0.5, f"{where}: pill overlaps the family picker")
            self.assertLessEqual(s["pill"]["r"], s["mode"]["l"] + 0.5, f"{where}: pill overlaps the players picker")
            self.assertAlmostEqual(
                (s["pill"]["t"] + s["pill"]["b"]) / 2, (s["family"]["t"] + s["family"]["b"]) / 2,
                delta=2.0, msg=f"{where}: pill is not centered on the picker row",
            )
            self.assertAlmostEqual(
                s["familyOpts"]["t"], s["modeOpts"]["t"], delta=1.0,
                msg=f"{where}: the two pickers are not level",
            )
        self.assertLessEqual(s["mode"]["b"], s["hud"]["t"] + 0.5, f"{where}: players picker overlaps the HUD")
        self.assertLessEqual(s["hud"]["b"], s["flow"]["t"] + 0.5, f"{where}: HUD overlaps the turn steps")
        self.assertGreaterEqual(s["pill"]["h"], 34, f"{where}: How to play pill is too small to tap")
        self.assertGreaterEqual(s["pill"]["w"], 44, f"{where}: How to play pill is too narrow to tap")
        # Every card is whole, tappable, keeps its own text unclipped, and its text does
        # not overlap other text or leave its card.
        expect = {"crew": ("CREW", "Helmsman"), "architect": ("ARCHITECT", "Astronomer"),
                  "solo": ("1 PLAYER", "Solo"), "duo": ("2 PLAYERS", "Hot seat")}
        seen = {}
        for key in ("crew", "architect", "solo", "duo"):
            c = s["cards"][key]
            cw = f"{where} {key}"
            self.assertIsNotNone(c["box"], f"{cw}: card is not shown")
            self.assert_inside(c["box"], width, height, cw, "card")
            self.assertGreaterEqual(c["box"]["h"], 44, f"{cw}: card is too short to tap ({c['box']['h']:.1f})")
            self.assertGreaterEqual(c["box"]["w"], 44, f"{cw}: card is too narrow to tap ({c['box']['w']:.1f})")
            self.assertEqual(c["nameStr"], expect[key][0], f"{cw}: card name changed")
            self.assertTrue(c["subStr"].startswith(expect[key][1]), f"{cw}: card sub text changed")
            self.assert_in_box(c["name"], c["box"], cw, "name")
            self.assert_in_box(c["nameText"], c["box"], cw, "name text")
            self.assert_in_box(c["sub"], c["box"], cw, "sub text block")
            self.assert_in_box(c["subText"], c["box"], cw, "sub text")
            self.assertLessEqual(c["name"]["b"], c["sub"]["t"] + 0.5, f"{cw}: name overlaps its sub text")
            self.assertGreaterEqual(c["nameText"]["t"], c["box"]["t"], f"{cw}: name text starts above the card")
            self.assertGreaterEqual(c["subText"]["t"], c["nameText"]["b"] - 1.0, f"{cw}: sub text overlaps the name")
            # The Selected badge shows on the picked card only, clear of every text block.
            lbl = s["familyLabelText"] if key in ("crew", "architect") else s["modeLabelText"]
            bar = s["family"] if key in ("crew", "architect") else s["mode"]
            if c["badgeShown"]:
                self.assertEqual(c["badgeStr"], "Selected", f"{cw}: badge text changed")
                self.assert_inside(c["badge"], width, height, cw, "Selected badge")
                self.assert_inside(c["badgeText"], width, height, cw, "Selected badge text")
                self.assertGreaterEqual(c["badge"]["t"], bar["t"] - 0.5, f"{cw}: badge sits above its picker")
                self.assertLessEqual(c["badge"]["b"], c["box"]["t"] + 0.5 + 8,
                                     f"{cw}: badge sits too far inside the card")
                if height <= 580:
                    self.assertGreaterEqual(c["badge"]["t"], lbl["b"] - 0.5,
                                            f"{cw}: Selected badge overlaps the picker title")
                for nm, other in (("title", lbl), ("name", c["nameText"]), ("sub", c["subText"])):
                    self.assertFalse(self.overlaps(c["badgeText"], other, pad=0.5),
                                     f"{cw}: Selected badge text overlaps the {nm}")
                self.assertFalse(self.overlaps(c["badge"], c["name"], pad=0.5),
                                 f"{cw}: Selected badge overlaps the name")
                self.assertFalse(self.overlaps(c["badge"], c["sub"], pad=0.5),
                                 f"{cw}: Selected badge overlaps the sub text")
            else:
                self.assertIsNone(c["badge"], f"{cw}: Selected badge must stay hidden on an unpicked card")
            seen[key] = c
        self.assertLessEqual(seen["crew"]["box"]["r"], seen["architect"]["box"]["l"] - 0.5,
                             f"{where}: family cards overlap each other")
        self.assertLessEqual(seen["solo"]["box"]["r"], seen["duo"]["box"]["l"] - 0.5,
                             f"{where}: player cards overlap each other")
        for a, b in (("crew", "solo"), ("architect", "duo"), ("crew", "duo"), ("architect", "solo")):
            self.assertFalse(self.overlaps(seen[a]["box"], seen[b]["box"]),
                             f"{where}: {a} card overlaps {b} card")
        # The first view still holds the Attune cards and the start of the hand.
        if first_view:
            self.assert_inside(s["grid"], width, height, where, "Attune cards")
            self.assertIsNotNone(s["handHead"], f"{where}: the hand header is not shown")
            self.assertLess(s["handHead"]["t"], height - 4, f"{where}: the hand header starts below the fold")
            self.assertGreaterEqual(s["handHead"]["t"], s["grid"]["b"] - 0.5, f"{where}: hand header overlaps the Attune cards")

    # -------------------------------------------------------------- tests
    def test_small_phone_pickers_show_whole_and_are_tappable(self):
        for width, height in ((360, 568), (320, 568)):
            with self.subTest(size=f"{width}x{height}"):
                page, errors = self.new_page(width, height)
                where = f"{width}x{height}"
                s = self.start(page)
                self.assert_picker_whole(s, width, height, where)
                # The picked badges mark CREW and 1 PLAYER at the start.
                self.assertEqual(s["cards"]["crew"]["pressed"], "true")
                self.assertEqual(s["cards"]["architect"]["pressed"], "false")
                self.assertEqual(s["cards"]["solo"]["pressed"], "true")
                self.assertEqual(s["cards"]["duo"]["pressed"], "false")
                self.assertTrue(s["cards"]["crew"]["badgeShown"], f"{where}: CREW must show Selected")
                self.assertTrue(s["cards"]["solo"]["badgeShown"], f"{where}: 1 PLAYER must show Selected")
                # Tap each alternative card: the pick changes and the picker stays whole.
                self.press(page, "#pick-architect", True, 400)
                s = self.state(page)
                self.assertEqual(s["cards"]["architect"]["pressed"], "true", f"{where}: ARCHITECT tap did not pick")
                self.assertEqual(s["cards"]["crew"]["pressed"], "false", f"{where}: CREW must unpick")
                self.assertTrue(s["cards"]["architect"]["badgeShown"], f"{where}: ARCHITECT must show Selected")
                self.assertIsNone(s["cards"]["crew"]["badge"], f"{where}: CREW badge must hide")
                self.assert_picker_whole(s, width, height, f"{where} after ARCHITECT", first_view=False)
                self.press(page, "#pick-duo", True, 400)
                s = self.state(page)
                self.assertEqual(s["cards"]["duo"]["pressed"], "true", f"{where}: 2 PLAYERS tap did not pick")
                self.assertEqual(s["cards"]["solo"]["pressed"], "false", f"{where}: 1 PLAYER must unpick")
                self.assertTrue(s["cards"]["duo"]["badgeShown"], f"{where}: 2 PLAYERS must show Selected")
                self.assertIsNone(s["cards"]["solo"]["badge"], f"{where}: 1 PLAYER badge must hide")
                self.assert_picker_whole(s, width, height, f"{where} after 2 PLAYERS", first_view=False)
                self.press(page, "#pick-crew", True, 400)
                s = self.state(page)
                self.assertEqual(s["cards"]["crew"]["pressed"], "true", f"{where}: CREW tap did not pick back")
                self.assertEqual(s["cards"]["architect"]["pressed"], "false", f"{where}: ARCHITECT must unpick")
                self.assert_picker_whole(s, width, height, f"{where} back to CREW", first_view=False)
                self.press(page, "#pick-solo", True, 400)
                s = self.state(page)
                self.assertEqual(s["cards"]["solo"]["pressed"], "true", f"{where}: 1 PLAYER tap did not pick back")
                self.assertEqual(s["cards"]["duo"]["pressed"], "false", f"{where}: 2 PLAYERS must unpick")
                self.assert_picker_whole(s, width, height, f"{where} back to 1 PLAYER", first_view=False)
                self.assertEqual(errors, [], f"{where}: console or page errors")

    def test_tall_phone_and_desktop_keep_the_picker_whole(self):
        for width, height, touch in ((414, 896, True), (1280, 720, False)):
            with self.subTest(size=f"{width}x{height}"):
                page, errors = self.new_page(width, height, touch=touch)
                where = f"{width}x{height}"
                s = self.start(page, touch)
                self.assert_picker_whole(s, width, height, where)
                self.assertEqual(s["cards"]["crew"]["pressed"], "true")
                self.assertEqual(s["cards"]["solo"]["pressed"], "true")
                self.assertGreaterEqual(s["grid"]["t"], 0, f"{where}: Attune cards start off screen")
                self.assertLessEqual(s["grid"]["b"], height - 10 + 0.5, f"{where}: Attune cards are cut at the bottom")
                self.press(page, "#pick-architect", touch, 400)
                s = self.state(page)
                self.assertEqual(s["cards"]["architect"]["pressed"], "true", f"{where}: ARCHITECT tap did not pick")
                self.assert_picker_whole(s, width, height, f"{where} after ARCHITECT", first_view=False)
                self.assertEqual(errors, [], f"{where}: console or page errors")


if __name__ == "__main__":
    unittest.main(verbosity=2)
