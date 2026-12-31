#!/usr/bin/env python3
"""Browser tests for the short-phone game layout in the free demo (play.html).

The game status strip (the HUD) is compact on every phone width (640 px or
less): no note line, small labels, 19 px numbers. On phones under 700 px tall
it stays in the page flow, so the pickers, the first Attune cards and the
hand header fit the first screen at 360 x 640 and 375 x 667. On taller phones
(390 x 844) the same compact HUD still pins under the top edge with the turn
steps. Desktop and tablet keep the full HUD with its note line.

Run:  python3 tools/test_play_short_phone.py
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

GUIDED = ["signal"] * 6 + ["harmony"]
SAFE_TOP = 47
SAFE_BOTTOM = 34
COMPACT_HUD_MAX = 72

STATE_JS = r"""
() => {
  const q = (s) => document.querySelector(s);
  const rc = (s) => {
    const e = typeof s === "string" ? q(s) : s;
    if (!e) return null;
    const b = e.getBoundingClientRect();
    if (!b.width && !b.height) return null;
    return {t: b.top, b: b.bottom, l: b.left, r: b.right, w: b.width, h: b.height};
  };
  const cs = (s) => getComputedStyle(q(s));
  const vis = (s) => {
    const e = q(s);
    if (!e) return false;
    const b = e.getBoundingClientRect();
    const c = getComputedStyle(e);
    return !e.hidden && b.width > 0 && b.height > 0 && c.display !== "none" && c.visibility !== "hidden";
  };
  const hud = q(".hud");
  const flow = q("#turn-steps");
  const hand = q("#hand-zone .zone-head");
  return {
    vw: innerWidth, vh: innerHeight,
    sw: document.documentElement.scrollWidth,
    sy: Math.round(scrollY),
    started: document.documentElement.classList.contains("demo-started"),
    framed: document.documentElement.classList.contains("is-framed"),
    picker: rc("#family-picker"),
    pickerLabel: rc("#family-picker .family-bar-label"),
    mode: rc("#mode-picker"),
    grid: rc("#attune-grid"),
    hand: rc("#hand-zone"),
    handHead: hand && hand.getBoundingClientRect().height ? rc(hand) : null,
    hud: rc(hud),
    hudPos: cs(".hud").position,
    hudNote: cs(".hud-note").display,
    hudLabelFs: parseFloat(cs(".hud-label").fontSize),
    flow: rc(flow),
    flowPos: cs("#turn-steps").position,
    flowTop: parseFloat(cs("#turn-steps").top) || 0,
    guide: rc("#first-turn-guide"),
    guideCompact: vis("#guide-compact"),
    playBtn: rc("#play-btn"),
    buyBtn: rc("#buy-btn"),
    endVisible: vis("#end-screen"),
    end: rc("#end-screen"),
    kicker: rc("#end-kicker"),
    title: rc("#end-title"),
    again: rc("#end-play-again"),
  };
}
"""


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):  # noqa: D401 - keep test output clean
        pass


class ShortPhoneLayoutTest(unittest.TestCase):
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
    def new_page(self, width, height, touch=True, insets=None):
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
        page.wait_for_timeout(700)
        if insets:
            page.add_style_tag(
                content=":root { --safe-top: %dpx; --safe-bottom: %dpx; }" % insets
            )
            page.wait_for_timeout(150)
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

    def play_round(self, page, attune, touch=True):
        """Attune, play the hand, then buy and end the round (or finish on 7)."""
        self.press(page, "#attune-" + attune, touch, 380)
        self.press(page, "#play-btn", touch, 380)
        if page.evaluate("() => !document.getElementById('end-screen').hidden"):
            return
        self.press(page, "#buy-btn", touch, 380)

    def assert_compact_hud(self, s, where):
        self.assertIsNotNone(s["hud"], f"{where}: the HUD has no box")
        self.assertLessEqual(
            s["hud"]["h"], COMPACT_HUD_MAX,
            f"{where}: the phone HUD must stay compact (height {s['hud']['h']})",
        )
        self.assertEqual(s["hudNote"], "none", f"{where}: the HUD note line must be hidden on phones")
        self.assertLessEqual(s["hudLabelFs"], 11, f"{where}: HUD labels must stay small on phones")

    def assert_no_side_scroll(self, s, width, where):
        self.assertLessEqual(s["sw"], width, f"{where}: page scrolls sideways ({s['sw']} > {width})")

    def assert_short_phone_first_view(self, s, width, height, where):
        self.assert_compact_hud(s, where)
        self.assertEqual(s["hudPos"], "static", f"{where}: the HUD must not pin on a short phone")
        self.assertEqual(s["flowPos"], "sticky", f"{where}: the turn steps still pin on phones")
        self.assert_no_side_scroll(s, width, where)
        # The picker title and both pickers are whole at the top of the screen.
        self.assertIsNotNone(s["pickerLabel"], f"{where}: Choose family label is missing")
        self.assertGreaterEqual(
            s["pickerLabel"]["t"], -0.5,
            f"{where}: the picker title is cut off at the top ({s['pickerLabel']})",
        )
        self.assertGreaterEqual(s["picker"]["t"], -0.5, f"{where}: the family picker is cut at the top")
        self.assertLessEqual(s["mode"]["b"], s["hud"]["t"] + 0.5, f"{where}: the player picker overlaps the HUD")
        # Both Attune cards are whole and the hand header starts on screen.
        self.assertGreaterEqual(s["grid"]["t"], 0, f"{where}: the Attune cards start off screen")
        self.assertLessEqual(
            s["grid"]["b"], height + 0.5,
            f"{where}: the Attune cards are cut off at the bottom ({s['grid']['b']:.0f} > {height})",
        )
        self.assertIsNotNone(s["handHead"], f"{where}: the hand header is not shown")
        self.assertLess(
            s["handHead"]["t"], height - 4,
            f"{where}: the hand header sits below the fold ({s['handHead']['t']:.0f})",
        )
        self.assertGreaterEqual(s["handHead"]["w"], 20, f"{where}: the hand header has no width")

    # -------------------------------------------------------------- tests
    def test_short_phone_first_view_fits_pickers_attune_cards_and_hand_header(self):
        for width, height in ((360, 640), (375, 667)):
            with self.subTest(size=f"{width}x{height}"):
                page, errors = self.new_page(width, height)
                s = self.state(page)
                self.assertFalse(s["started"], "the title screen shows first")
                s = self.start(page)
                self.assert_short_phone_first_view(s, width, height, f"{width}x{height} start")
                # The Attune pick is a real tap from this first view, with no scroll.
                self.press(page, "#attune-signal", True, 420)
                s = self.state(page)
                self.assertIsNotNone(s["playBtn"], "Play hand must show after Attune")
                self.assertGreaterEqual(s["playBtn"]["t"], s["flow"]["b"] - 0.5, "Play hand is under the step bar")
                self.assertLessEqual(
                    s["playBtn"]["b"], height + 0.5,
                    f"{width}x{height}: Play hand is cut off at the bottom after Attune ({s['playBtn']['b']:.0f})",
                )
                self.assertEqual(errors, [], f"{width}x{height}: console or page errors")
                self.assert_no_side_scroll(s, width, f"{width}x{height} after Attune")

    def test_short_phone_round_flow_and_end_screen_keep_the_next_control_in_view(self):
        page, errors = self.new_page(360, 640)
        self.start(page)
        self.press(page, "#attune-signal", True, 420)
        s = self.state(page)
        self.assertIsNotNone(s["playBtn"], "Play hand must show after Attune")
        self.assertGreaterEqual(s["playBtn"]["t"], s["flow"]["b"] - 0.5, "Play hand is under the step bar")
        self.assertLessEqual(s["playBtn"]["b"], 640 - 16 + 0.5, "Play hand is cut off at 360 x 640")
        self.press(page, "#play-btn", True, 420)
        s = self.state(page)
        self.assertIsNotNone(s["buyBtn"], "the Buy button must show after Play hand")
        self.assertGreaterEqual(s["buyBtn"]["t"], s["flow"]["b"] - 0.5, "Buy is under the step bar")
        self.assertLessEqual(s["buyBtn"]["b"], 640 - 16 + 0.5, "Buy is cut off at 360 x 640")
        self.press(page, "#buy-btn", True, 500)
        # Round 2 Attune: the compact guide, both Attune cards and the hand header show.
        s = self.state(page)
        self.assertTrue(s["guideCompact"], "the one-line guide shows in round 2 Attune")
        self.assertGreaterEqual(s["grid"]["t"], 0, "round 2 Attune cards start off screen")
        self.assertLessEqual(s["grid"]["b"], 640 + 0.5, "round 2 Attune cards are cut off at 360 x 640")
        self.assertIsNotNone(s["handHead"], "the hand header shows in round 2 Attune")
        # Finish the guided run: rounds 2 to 7.
        for i in range(1, 7):
            self.play_round(page, GUIDED[i])
            if self.state(page)["endVisible"]:
                break
        page.wait_for_timeout(400)
        s = self.state(page)
        self.assertTrue(s["endVisible"], "the end screen must open after round 7")
        self.assertIsNotNone(s["end"], "the end screen has no box")
        self.assertGreaterEqual(s["kicker"]["t"], -0.5, "the end kicker is cut off at the top")
        self.assertGreaterEqual(s["title"]["t"], s["kicker"]["b"] - 0.5, "the end title overlaps the kicker")
        self.assertLessEqual(s["title"]["b"], 640 + 0.5, "the end title is cut off")
        self.assertGreaterEqual(s["again"]["t"], 0, "Play again starts off screen")
        self.assertLessEqual(s["again"]["b"], 640 + 0.5, "Play again is cut off at 360 x 640")
        self.assertEqual(errors, [])

    def test_short_phone_safe_area_insets_keep_controls_clear(self):
        width, height = 360, 640
        page, errors = self.new_page(width, height, insets=(SAFE_TOP, SAFE_BOTTOM))
        s = self.start(page)
        self.assert_compact_hud(s, "360x640 insets")
        self.assert_no_side_scroll(s, width, "360x640 insets")
        self.assertGreaterEqual(s["pickerLabel"]["t"], -0.5, "picker title cut at the top with insets")
        self.assertLessEqual(
            s["grid"]["b"], height - SAFE_BOTTOM + 0.5,
            "Attune cards sit under the home bar with insets",
        )
        self.press(page, "#attune-signal", True, 420)
        s = self.state(page)
        self.assertEqual(s["flowPos"], "sticky", "the step bar pins with insets")
        self.assertAlmostEqual(s["flow"]["t"], SAFE_TOP, delta=1.0, msg="step bar must pin below the notch")
        self.assertGreaterEqual(s["playBtn"]["t"], s["flow"]["b"] - 0.5, "Play hand is under the pinned steps")
        self.assertLessEqual(
            s["playBtn"]["b"], height - SAFE_BOTTOM + 0.5,
            "Play hand sits under the home bar with insets",
        )
        self.press(page, "#play-btn", True, 420)
        s = self.state(page)
        self.assertGreaterEqual(s["buyBtn"]["t"], s["flow"]["b"] - 0.5, "Buy is under the pinned steps")
        self.assertLessEqual(
            s["buyBtn"]["b"], height - SAFE_BOTTOM + 0.5,
            "Buy sits under the home bar with insets",
        )
        self.assertEqual(errors, [])

    def test_tall_phone_keeps_pinned_compact_hud(self):
        width, height = 390, 844
        page, errors = self.new_page(width, height)
        s = self.start(page)
        self.assert_compact_hud(s, "390x844")
        self.assertEqual(s["hudPos"], "sticky", "the compact HUD pins on a tall phone")
        self.assert_no_side_scroll(s, width, "390x844")
        self.assertGreaterEqual(s["picker"]["t"], -0.5, "the family picker is cut at the top at 390 x 844")
        self.assertLessEqual(s["grid"]["b"], height + 0.5, "the Attune cards are cut off at 390 x 844")
        self.assertIsNotNone(s["handHead"], "the hand header shows at 390 x 844")
        self.assertLess(s["handHead"]["t"], height, "the hand header sits below the fold at 390 x 844")
        # After Attune the HUD pins at the top and the steps pin right under it.
        self.press(page, "#attune-signal", True, 420)
        s = self.state(page)
        self.assertEqual(s["hudPos"], "sticky", "the HUD must still pin after Attune")
        self.assertAlmostEqual(s["hud"]["t"], 0, delta=1.0, msg="pinned HUD must sit at the top edge")
        self.assertEqual(s["flowPos"], "sticky", "the steps pin under the HUD in round 1")
        self.assertAlmostEqual(
            s["flow"]["t"], s["hud"]["b"], delta=1.5, msg="the steps must sit right under the pinned HUD"
        )
        self.assertLessEqual(s["playBtn"]["b"], height - 16 + 0.5, "Play hand is cut off at 390 x 844")
        self.press(page, "#play-btn", True, 420)
        s = self.state(page)
        self.assertLessEqual(s["buyBtn"]["b"], height - 16 + 0.5, "Buy is cut off at 390 x 844")
        self.assertEqual(errors, [])

    def test_desktop_and_tablet_keep_the_full_hud(self):
        for width, height, touch in ((1280, 720, False), (768, 1024, True)):
            with self.subTest(size=f"{width}x{height}"):
                page, errors = self.new_page(width, height, touch=touch)
                s = self.start(page, touch)
                self.assertIsNotNone(s["hud"], "the HUD has no box")
                self.assertEqual(s["hudPos"], "static", "the HUD must not pin on wide screens")
                self.assertNotEqual(s["hudNote"], "none", "the HUD note line must show on wide screens")
                self.assertGreater(s["hud"]["h"], COMPACT_HUD_MAX, "wide screens keep the full HUD")
                self.assert_no_side_scroll(s, width, f"{width}x{height}")
                self.assertEqual(errors, [])

    def test_framed_640x360_is_compact_and_fits_the_first_view(self):
        ctx = self.browser.new_context(viewport={"width": 660, "height": 380})
        page = ctx.new_page()
        page.set_default_timeout(20000)
        errors = []
        page.on("console", lambda m: errors.append(m.text[:200]) if m.type == "error" else None)
        page.on("pageerror", lambda e: errors.append("PAGEERROR " + str(e)[:200]))
        page.set_content(
            f'<html><body style="margin:0;background:#222"><iframe src="{self.url}" '
            'width="640" height="360" style="border:0;display:block;margin:10px"></iframe></body></html>'
        )
        page.wait_for_timeout(1500)
        frame = [f for f in page.frames if "play.html" in f.url][0]
        frame.wait_for_selector('html[data-demo-ready="1"]', timeout=15000)
        frame.evaluate("() => document.fonts.ready")
        page.wait_for_timeout(700)
        self.assertTrue(frame.evaluate("() => document.documentElement.classList.contains('is-framed')"))
        frame.click("#play-start-btn")
        page.wait_for_timeout(900)
        s = self.state(frame)
        self.assertEqual((s["vw"], s["vh"]), (640, 360), "the frame viewport changed")
        self.assert_compact_hud(s, "frame 640x360")
        self.assertEqual(s["hudPos"], "static", "the frame HUD must not pin")
        self.assert_no_side_scroll(s, 640, "frame 640x360")
        self.assertGreaterEqual(s["grid"]["t"], 0, "frame: the Attune cards start off screen")
        self.assertLessEqual(s["grid"]["b"], 360 + 0.5, "frame: the Attune cards are cut off at the bottom")
        frame.click("#attune-signal")
        page.wait_for_timeout(500)
        s = self.state(frame)
        self.assertIsNotNone(s["playBtn"], "frame: Play hand must show after Attune")
        self.assertGreaterEqual(s["playBtn"]["t"], -0.5, "frame: Play hand starts off screen")
        self.assertLessEqual(s["playBtn"]["b"], 360 + 0.5, "frame: Play hand is cut off")
        frame.click("#play-btn")
        page.wait_for_timeout(500)
        s = self.state(frame)
        self.assertIsNotNone(s["buyBtn"], "frame: Buy must show after Play hand")
        self.assertGreaterEqual(s["buyBtn"]["t"], -0.5, "frame: Buy starts off screen")
        self.assertLessEqual(s["buyBtn"]["b"], 360 + 0.5, "frame: Buy is cut off")
        self.assertEqual(errors, [])
        ctx.close()


if __name__ == "__main__":
    unittest.main(verbosity=2)
