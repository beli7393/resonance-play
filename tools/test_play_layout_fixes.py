#!/usr/bin/env python3
"""Browser tests for the three layout fixes in the free demo (play.html).

1. Buy phase hand header: after Play hand the hand zone header reads
   "Played this turn" with the played card count, not "Your hand, 4 cards"
   above "Hand played: 4 cards played." The header stays on screen, clear of
   the pinned bars, and does not overlap the played-hand box or the Array.
2. How to play pill: it sits between the two pickers, centered on a dashed
   rule on phones (360 x 640, 375 x 667, 390 x 844), and between the two
   side-by-side pickers on a wide screen (1280 x 720). It is not part of
   either picker row and does not overlap the Selected badges. It still opens
   the rules panel and returns focus to itself.
3. Tutorial done: when First game ends, the done heading, its buttons and the
   whole Share the free demo block show on screen together at 360 x 640,
   375 x 667 and 390 x 844. The share block sits below the tutorial panel.
4. Short window (900 x 700): nothing in the first view sits under the sticky
   header. The guide starts folded to its one-line bar on short screens, so
   the two pickers, the HUD, the guide and both Attune cards fit without
   scrolling a picker under the header. Play hand, the buy phase header, the
   Buy button, round 2 and Show tip stay clear of the header and the pinned
   bars.
5. Tutorial share block: while a guided game is open (First game or Second
   game), the share block under the tutorial is a quiet strip. Its button is
   not gold, has no glow and reads as secondary next to the gold Play Second
   game button, while keeping a 44 px tap target and readable text (contrast
   7:1 or better). Back on the title screen the share block is the normal dark
   panel with the gold Copy demo invite button again.
6. Short windows under 650 px tall (1280, 1024 and 900 x 600; 768 x 600, 650
   and 700; 899 x 700; 640 and 360 x 600): the pickers stay clear of the
   sticky header (or the top edge on phones), the round 1 Card key waits for
   round 2 (top to 650 px on wide windows, top to 700 px on stacked 641 to
   899 px windows, as on phones), the guide starts folded, both Attune cards
   stay whole and the hand header starts on screen. Play hand, the buy phase
   header, the Buy button, round 2 and Show tip stay clear and whole. Tall
   screens (1280 x 720, 768 x 1024) keep the full HUD, the full guide and the
   round 1 Card key.

Run:  python3 tools/test_play_layout_fixes.py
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

PHONES = ((360, 640), (375, 667), (390, 844))

STATE_JS = r"""
() => {
  const q = (s) => document.querySelector(s);
  const rc = (s) => {
    const e = typeof s === 'string' ? q(s) : s;
    if (!e) return null;
    const b = e.getBoundingClientRect();
    const c = getComputedStyle(e);
    if (e.hidden || c.display === 'none' || c.visibility === 'hidden' || (!b.width && !b.height)) return null;
    return {t: b.top, b: b.bottom, l: b.left, r: b.right, w: b.width, h: b.height};
  };
  const vis = (s) => rc(s) !== null;
  const txt = (s) => { const e = q(s); return e ? e.textContent.trim().replace(/\s+/g, ' ') : ''; };
  const stickyBottom = () => {
    let bottom = 0;
    for (const s of ['.top', '.hud', '#turn-steps']) {
      const e = q(s);
      if (!e) continue;
      const c = getComputedStyle(e);
      const b = e.getBoundingClientRect();
      if (c.position !== 'sticky' || c.display === 'none' || !b.height) continue;
      const top = parseFloat(c.top) || 0;
      if (b.top <= top + 1.5) bottom = Math.max(bottom, b.bottom);
    }
    return bottom;
  };
  const badges = [...document.querySelectorAll('.family-btn.is-active .family-picked')]
    .map((e) => rc(e)).filter(Boolean);
  // DOM order: family picker, then the help pill, then the mode picker.
  const fam = q('#family-picker'), pill = q('#howto-picker-btn'), mode = q('#mode-picker');
  const follows = (a, b) => !!(a.compareDocumentPosition(b) & Node.DOCUMENT_POSITION_FOLLOWING);
  return {
    vw: innerWidth, vh: innerHeight, sw: document.documentElement.scrollWidth, sy: Math.round(scrollY),
    started: document.documentElement.classList.contains('demo-started'),
    order: { famBeforePill: follows(fam, pill), pillBeforeMode: follows(pill, mode),
             pillInHelp: !!(pill.closest('.picker-help')), helpAfterFam: follows(fam, q('.picker-help')),
             modeAfterHelp: follows(q('.picker-help'), mode) },
    family: rc('#family-picker'), familyLabel: rc('#family-picker .family-bar-label'), familyOpts: rc('#family-picker .family-options'),
    help: rc('.picker-help'), pill: rc('#howto-picker-btn'), pillText: txt('#howto-picker-btn'), badges: badges,
    mode: rc('#mode-picker'), modeLabel: rc('#mode-picker .family-bar-label'), modeOpts: rc('#mode-picker .family-options'),
    hud: rc('.hud'), flow: rc('#turn-steps'), grid: rc('#attune-grid'),
    top: rc('.top'), cardKey: rc('.card-key'), phase: rc('.phase-head'),
    guide: rc('#first-turn-guide'), guideCompact: rc('#guide-compact'), guideOpenBtn: rc('#guide-open'),
    guideCompactTitle: txt('#guide-compact-title'), guideOpenText: txt('#guide-open'),
    picked: { fam: q('#pick-crew').getAttribute('aria-pressed'), mode: q('#pick-solo').getAttribute('aria-pressed'),
              round: txt('#hud-round'), harmony: txt('#hud-harmony'), dis: txt('#hud-dissonance') },
    overlayHidden: q('#howto-overlay').hidden, focusId: document.activeElement ? (document.activeElement.id || document.activeElement.tagName) : null,
    barBottom: stickyBottom(),
    handHead: rc('#hand-zone .zone-head'), handTitle: rc('#hand-title'), handChip: rc('#hand-count'),
    handTitleText: txt('#hand-title'), handChipText: txt('#hand-count'), handText: txt('#hand-done'),
    handCardsVis: vis('#hand-cards'), handDone: rc('#hand-done'),
    arrayZone: rc('#array-zone'), arrayCards: rc('#array-cards'), buyBtn: rc('#buy-btn'), playBtn: rc('#play-btn'),
    // tutorial
    fg: rc('#first-game'), fgDone: rc('#fg-done'), fgKicker: rc('#fg-done-kicker'), fgTitle: rc('#fg-done-title'),
    fgText: rc('#fg-done-text'), fgActions: rc('.fg-done-actions'), fgNextGame: rc('#fg-next-game'),
    fgPlayDemo: rc('#fg-play-demo'), fgBack: rc('#fg-back-title'), fgDoneTitle: txt('#fg-done-title'),
    shareHidden: q('#share-invite').hidden, sharePanel: rc('.share-invite-panel'), shareKicker: rc('#share-invite .kicker'),
    shareLine: rc('#share-invite-title'), shareBtn: rc('#share-invite-btn'), shareBtnText: txt('#share-invite-btn'),
    shareFeedback: txt('#share-invite-feedback'), shareFallbackVis: vis('#share-invite-fallback'),
    shareText: q('#share-invite-text') ? q('#share-invite-text').value : '',
    rootClass: document.documentElement.className,
    css: {
      shareBtn: q('#share-invite-btn') ? (() => { const c = getComputedStyle(q('#share-invite-btn')); return {
        bg: c.backgroundColor, color: c.color, shadow: c.boxShadow, border: c.borderTopColor,
        borderW: c.borderTopWidth, fontSize: parseFloat(c.fontSize), fontWeight: c.fontWeight,
        radius: c.borderTopLeftRadius, width: parseFloat(c.width), height: parseFloat(c.height) }; })() : null,
      sharePanel: q('.share-invite-panel') ? (() => { const c = getComputedStyle(q('.share-invite-panel')); return {
        bg: c.backgroundColor, image: c.backgroundImage, shadow: c.boxShadow, padding: c.padding,
        radius: c.borderTopLeftRadius }; })() : null,
      shareLine: q('#share-invite-title') ? (() => { const c = getComputedStyle(q('#share-invite-title')); return {
        color: c.color, fontSize: parseFloat(c.fontSize), fontWeight: c.fontWeight }; })() : null,
      nextGame: q('#fg-next-game') ? (() => { const c = getComputedStyle(q('#fg-next-game')); return {
        bg: c.backgroundColor, color: c.color, shadow: c.boxShadow, fontSize: parseFloat(c.fontSize) }; })() : null,
      playDemo: q('#fg-play-demo') ? (() => { const c = getComputedStyle(q('#fg-play-demo')); return {
        bg: c.backgroundColor, color: c.color, shadow: c.boxShadow }; })() : null,
    },
  };
}
"""

GOLD = "rgb(242, 184, 75)"


def _lum(rgb):
    """WCAG relative luminance of an 'rgb(r, g, b)' colour string."""
    vals = [float(v) / 255 for v in rgb[rgb.index("(") + 1:rgb.index(")")].split(",")[:3]]
    lin = [v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4 for v in vals]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def _contrast(fg, bg):
    a, b = sorted((_lum(fg), _lum(bg)), reverse=True)
    return (a + 0.05) / (b + 0.05)


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):  # noqa: D401 - keep test output clean
        pass


class LayoutFixesTest(unittest.TestCase):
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

    def play_tutorial(self, page, touch=True):
        """Play the two-turn guided First game to its done state."""
        self.press(page, "#first-game-btn", touch, 800)
        for pick in ("1", "0"):
            if touch:
                page.tap('#fg-hand .fg-card[data-idx="%s"]' % pick)
                page.wait_for_timeout(320)
            else:
                self.press(page, '#fg-hand .fg-card[data-idx="%s"]' % pick, False, 320)
            self.press(page, "#fg-attune-harmony", touch, 320)
            self.press(page, "#fg-play-btn", touch, 420)
            self.press(page, "#fg-end-btn", touch, 560)
        page.wait_for_timeout(350)

    def play_second_game(self, page, touch=True):
        """From the First game done state, play the three-turn Second game to its done state."""
        self.press(page, "#fg-next-game", touch, 800)
        for turn in range(3):
            if touch:
                page.tap('#fg-hand .fg-card[data-idx="1"]')
                page.wait_for_timeout(320)
            else:
                self.press(page, '#fg-hand .fg-card[data-idx="1"]', False, 320)
            self.press(page, "#fg-attune-harmony" if turn < 2 else "#fg-attune-signal", touch, 320)
            self.press(page, "#fg-play-btn", touch, 450)
            self.press(page, "#fg-end-btn", touch, 620)
        page.wait_for_timeout(600)

    def assert_no_side_scroll(self, s, width, where):
        self.assertLessEqual(s["sw"], width, f"{where}: page scrolls sideways ({s['sw']} > {width})")

    @staticmethod
    def overlaps(a, b, pad=0.5):
        return a["l"] < b["r"] - pad and a["r"] > b["l"] + pad and a["t"] < b["b"] - pad and a["b"] > b["t"] + pad

    def assert_inside(self, rect, width, height, where, key):
        self.assertIsNotNone(rect, f"{where}: {key} is not shown")
        self.assertGreaterEqual(rect["t"], -0.5, f"{where}: {key} is cut at the top ({rect['t']:.1f})")
        self.assertLessEqual(rect["b"], height + 0.5, f"{where}: {key} is cut at the bottom ({rect['b']:.1f} > {height})")
        self.assertGreaterEqual(rect["l"], -0.5, f"{where}: {key} starts off the left edge")
        self.assertLessEqual(rect["r"], width + 0.5, f"{where}: {key} ends past the right edge")

    # -------------------------------------------------------------- tests
    def test_howto_pill_sits_between_the_pickers(self):
        for width, height in PHONES:
            with self.subTest(size=f"{width}x{height}"):
                page, errors = self.new_page(width, height)
                s = self.start(page)
                where = f"{width}x{height}"
                self.assert_no_side_scroll(s, width, where)
                self.assertEqual(
                    s["order"],
                    {"famBeforePill": True, "pillBeforeMode": True, "pillInHelp": True,
                     "helpAfterFam": True, "modeAfterHelp": True},
                    f"{where}: the How to play pill must sit between the two pickers",
                )
                self.assertEqual(s["pillText"], "How to play")
                for key in ("family", "help", "pill", "mode", "familyOpts", "modeOpts"):
                    self.assertIsNotNone(s[key], f"{where}: {key} is not shown")
                # Stacked phone layout: family picker, then the pill row, then the players picker.
                self.assertLessEqual(s["family"]["b"], s["help"]["t"] + 0.5, f"{where}: help row overlaps the family picker")
                self.assertGreaterEqual(s["pill"]["t"], s["help"]["t"] - 0.5, f"{where}: pill sits above its row")
                self.assertLessEqual(s["pill"]["b"], s["help"]["b"] + 0.5, f"{where}: pill spills below its row")
                self.assertGreaterEqual(s["pill"]["t"], s["familyOpts"]["b"] - 0.5, f"{where}: pill overlaps the family buttons")
                self.assertLessEqual(s["pill"]["b"], s["modeOpts"]["t"] + 0.5, f"{where}: pill overlaps the player buttons")
                self.assertLessEqual(s["help"]["b"], s["mode"]["t"] + 0.5, f"{where}: help row overlaps the players picker")
                self.assertEqual(s["modeLabel"]["l"], s["familyLabel"]["l"], f"{where}: picker labels are not aligned")
                self.assertEqual(s["modeOpts"]["l"], s["familyOpts"]["l"], f"{where}: picker buttons are not aligned")
                # Centered between the two pickers, clear of the Selected badges.
                center = (s["pill"]["l"] + s["pill"]["r"]) / 2
                self.assertAlmostEqual(center, width / 2, delta=1.5, msg=f"{where}: pill is not centered ({center:.1f})")
                self.assertGreaterEqual(s["pill"]["h"], 34, f"{where}: pill is too small to tap")
                self.assertGreaterEqual(len(s["badges"]), 2, f"{where}: the Selected badges must show")
                for badge in s["badges"]:
                    self.assertFalse(
                        self.overlaps(badge, s["pill"]),
                        f"{where}: pill overlaps a Selected badge ({badge} vs {s['pill']})",
                    )
                # The pill still opens the rules panel and returns focus; the picks stay put.
                before = s["picked"]
                self.press(page, "#howto-picker-btn", True, 300)
                s = self.state(page)
                self.assertFalse(s["overlayHidden"], f"{where}: How to play must open from the pill")
                self.press(page, "#howto-close", True, 250)
                s = self.state(page)
                self.assertTrue(s["overlayHidden"], f"{where}: How to play must close")
                self.assertEqual(s["focusId"], "howto-picker-btn", f"{where}: focus must return to the pill")
                self.assertEqual(s["picked"], before, f"{where}: opening How to play must not change the picks")
                self.assertEqual(errors, [], f"{where}: console or page errors")

        # Wide screen: the two pickers sit side by side and the pill sits between them.
        with self.subTest(size="1280x720"):
            width, height = 1280, 720
            page, errors = self.new_page(width, height, touch=False)
            s = self.start(page, touch=False)
            where = "1280x720"
            self.assertEqual(s["order"]["pillInHelp"], True)
            self.assertIsNotNone(s["pill"])
            self.assertLessEqual(s["family"]["r"], s["pill"]["l"] + 0.5, f"{where}: pill overlaps the family picker")
            self.assertGreaterEqual(s["pill"]["r"], s["family"]["r"] - 0.5)
            self.assertLessEqual(s["pill"]["r"], s["mode"]["l"] + 0.5, f"{where}: pill overlaps the players picker")
            self.assertAlmostEqual(
                (s["pill"]["t"] + s["pill"]["b"]) / 2,
                (s["family"]["t"] + s["family"]["b"]) / 2,
                delta=1.5,
                msg=f"{where}: pill is not centered on the picker row",
            )
            self.assertAlmostEqual(
                s["familyOpts"]["w"], s["modeOpts"]["w"], delta=1.0,
                msg=f"{where}: the two pickers must have the same width",
            )
            self.assertAlmostEqual(
                (s["family"]["l"] + s["mode"]["r"]) / 2, width / 2, delta=1.5,
                msg=f"{where}: the two pickers must sit level either side of the pill",
            )
            self.assertAlmostEqual(
                (s["pill"]["l"] + s["pill"]["r"]) / 2, width / 2, delta=1.5,
                msg=f"{where}: pill is not centered between the pickers",
            )
            # The first view still fits under the sticky header.
            self.assertGreaterEqual(s["family"]["t"], 73 - 0.5, f"{where}: family picker is under the header")
            self.assertLessEqual(s["grid"]["b"], height + 0.5, f"{where}: Attune cards are cut off at 1280 x 720")
            self.assertEqual(errors, [], f"{where}: console or page errors")

    def test_buy_phase_hand_header_is_renamed_and_clear(self):
        for width, height in PHONES:
            with self.subTest(size=f"{width}x{height}"):
                page, errors = self.new_page(width, height)
                where = f"{width}x{height}"
                s = self.start(page)
                # Attune phase: the hand header names the hand that is still in play.
                self.assertEqual(s["handTitleText"], "Your hand", f"{where}: Attune header changed")
                self.assertEqual(s["handChipText"], "4 cards", f"{where}: Attune hand count changed")
                self.assertTrue(s["handCardsVis"], f"{where}: hand cards must show in Attune")
                self.press(page, "#attune-signal", True, 420)
                self.press(page, "#play-btn", True, 600)
                s = self.state(page)
                # Buy phase: the hand is played, so the header says what it is now.
                self.assertEqual(s["handTitleText"], "Played this turn", f"{where}: buy header must be renamed")
                self.assertEqual(s["handChipText"], "4 cards", f"{where}: buy chip must count the played cards")
                self.assertFalse(s["handCardsVis"], f"{where}: hand cards must be hidden in Buy")
                self.assertIn("Hand played: 4 cards played.", s["handText"])
                # The header stays on screen, below any pinned bar.
                self.assertIsNotNone(s["handHead"], f"{where}: buy hand header is not shown")
                self.assert_inside(s["handHead"], width, height, where, "hand header")
                self.assertGreaterEqual(
                    s["handHead"]["t"], s["barBottom"] - 0.5,
                    f"{where}: buy hand header sits under a pinned bar ({s['handHead']['t']:.1f} < {s['barBottom']:.1f})",
                )
                # One line, title clear of the count chip.
                self.assertLessEqual(s["handHead"]["h"], 26, f"{where}: buy hand header wraps")
                self.assertLessEqual(s["handTitle"]["r"], s["handChip"]["l"] + 0.5, f"{where}: header text overlaps the chip")
                # No collision with the played-hand box or the Array.
                self.assertIsNotNone(s["handDone"], f"{where}: Hand played box missing")
                self.assertLessEqual(s["handHead"]["b"], s["handDone"]["t"] + 0.5, f"{where}: header overlaps the Hand played box")
                self.assertLessEqual(s["handDone"]["b"], s["arrayZone"]["t"] + 0.5, f"{where}: Hand played box overlaps the Array")
                self.assertLessEqual(s["arrayZone"]["t"], s["arrayCards"]["t"] + 0.5)
                self.assertLessEqual(s["arrayCards"]["b"], s["buyBtn"]["t"] + 0.5, f"{where}: Array cards overlap the Buy button")
                self.assert_inside(s["buyBtn"], width, height, where, "Buy button")
                # Next round: the header goes back to the live hand.
                self.press(page, "#buy-btn", True, 500)
                s = self.state(page)
                self.assertEqual(s["handTitleText"], "Your hand", f"{where}: round 2 Attune must reset the header")
                self.assertTrue(s["handCardsVis"], f"{where}: round 2 hand cards must show")
                self.assertEqual(errors, [], f"{where}: console or page errors")

    def test_tutorial_done_shows_the_share_block(self):
        for width, height in PHONES:
            with self.subTest(size=f"{width}x{height}"):
                page, errors = self.new_page(width, height)
                where = f"{width}x{height}"
                self.play_tutorial(page)
                s = self.state(page)
                self.assert_no_side_scroll(s, width, where)
                self.assertEqual(s["fgDoneTitle"], "You held Harmony above the threat.", f"{where}: tutorial done title")
                # Done heading, summary and all three buttons stay on screen.
                for key in ("fgKicker", "fgTitle", "fgText", "fgActions", "fgNextGame", "fgPlayDemo", "fgBack"):
                    self.assert_inside(s[key], width, height, where, key)
                self.assertGreaterEqual(s["fgKicker"]["t"], 0, f"{where}: done heading scrolled off the top")
                self.assertLessEqual(
                    s["fgNextGame"]["b"], s["fgPlayDemo"]["t"] + 0.5,
                    f"{where}: the Second game button must lead, above Play free demo",
                )
                # The share block sits below the tutorial panel and shows whole.
                self.assertFalse(s["shareHidden"], f"{where}: share block is hidden at done")
                self.assertIsNotNone(s["sharePanel"], f"{where}: share block is not shown")
                self.assertGreaterEqual(
                    s["sharePanel"]["t"], s["fg"]["b"] - 0.5,
                    f"{where}: share block overlaps the tutorial panel",
                )
                self.assertGreaterEqual(
                    s["sharePanel"]["t"], s["fgActions"]["b"] + 8,
                    f"{where}: share block must sit below the tutorial buttons",
                )
                for key in ("sharePanel", "shareKicker", "shareLine", "shareBtn"):
                    self.assert_inside(s[key], width, height, where, key)
                self.assertLessEqual(s["shareKicker"]["b"], s["shareLine"]["t"] + 0.5, f"{where}: share kicker overlaps its line")
                self.assertLessEqual(s["shareLine"]["b"], s["shareBtn"]["t"] + 0.5, f"{where}: share line overlaps its button")
                self.assertGreaterEqual(s["shareBtn"]["h"], 44, f"{where}: share button is too small to tap")
                self.assertEqual(s["shareBtnText"], "Copy demo invite")
                self.assertLessEqual(s["shareBtn"]["b"], height - 12 + 0.5, f"{where}: share button has no bottom margin")
                # Copy demo invite works from this spot (copies, or shows the selectable text).
                self.press(page, "#share-invite-btn", True, 350)
                s = self.state(page)
                self.assertTrue(
                    s["shareFeedback"] != "" or s["shareFallbackVis"] or "resonance" in s["shareText"].lower(),
                    f"{where}: Copy demo invite gave no response",
                )
                self.assertEqual(errors, [], f"{where}: console or page errors")

    def test_tutorial_share_block_stays_quiet_under_the_done_buttons(self):
        for width, height in PHONES + ((1280, 720), (900, 700)):
            touch = width <= 640
            with self.subTest(size=f"{width}x{height}"):
                page, errors = self.new_page(width, height, touch=touch)
                where = f"{width}x{height}"
                self.play_tutorial(page, touch)
                s = self.state(page)
                # A guided game is open, so the share block under it is the quiet strip.
                self.assertIn("first-game-open", s["rootClass"].split(), f"{where}: tutorial state class missing")
                self.assertEqual(s["css"]["nextGame"]["bg"], GOLD, f"{where}: Play Second game must stay the gold primary")
                btn, panel, line = s["css"]["shareBtn"], s["css"]["sharePanel"], s["css"]["shareLine"]
                self.assertNotEqual(btn["bg"], GOLD, f"{where}: share button still has the primary gold fill")
                self.assertEqual(btn["bg"], "rgba(0, 0, 0, 0)", f"{where}: quiet share button must be unfilled")
                self.assertEqual(btn["color"], "rgb(255, 255, 255)", f"{where}: quiet share button text")
                self.assertEqual(btn["shadow"], "none", f"{where}: quiet share button keeps its glow")
                self.assertLess(
                    btn["fontSize"], s["css"]["nextGame"]["fontSize"],
                    f"{where}: quiet share button text is as large as the primary button",
                )
                self.assertGreaterEqual(int(btn["fontWeight"]), 600, f"{where}: quiet share button must stay bold")
                self.assertNotEqual(s["css"]["playDemo"]["bg"], GOLD, f"{where}: Play free demo must stay the outline button")
                # Still a real tap target, and the quiet line stays readable on the flat navy strip.
                self.assertGreaterEqual(btn["height"], 44, f"{where}: quiet share button is too small to tap")
                self.assertEqual(panel["image"], "none", f"{where}: quiet share panel keeps its gradient")
                self.assertIn("rgb(11, 20, 40)", panel["bg"], f"{where}: quiet share panel background")
                self.assertGreaterEqual(_contrast(line["color"], panel["bg"]), 7.0, f"{where}: share line contrast")
                self.assertGreaterEqual(_contrast(btn["color"], panel["bg"]), 7.0, f"{where}: share button contrast")
                self.assertLessEqual(line["fontSize"], 13.5, f"{where}: quiet share line must be smaller")
                # The quiet strip still shows whole on screen with the done panel.
                self.assert_inside(s["sharePanel"], width, height, where, "quiet share panel")
                self.assert_inside(s["shareBtn"], width, height, where, "quiet share button")
                self.assertGreaterEqual(s["sharePanel"]["t"], s["fgActions"]["b"] + 8)
                # Back on the title screen the share block is the normal gold panel again.
                self.press(page, "#fg-back-title", touch, 700)
                s = self.state(page)
                self.assertNotIn("first-game-open", s["rootClass"].split(), f"{where}: tutorial state class not cleared")
                self.assertEqual(s["css"]["shareBtn"]["bg"], GOLD, f"{where}: share button must be gold again on the title screen")
                self.assertNotEqual(s["css"]["shareBtn"]["shadow"], "none", f"{where}: share button glow must return on the title screen")
                self.assertNotEqual(s["css"]["sharePanel"]["image"], "none", f"{where}: share panel gradient must return on the title screen")
                self.assertEqual(errors, [], f"{where}: console or page errors")

        # Second game done at 360 x 640: the share block stays quiet under the full game panel too.
        with self.subTest(size="360x640 second game"):
            page, errors = self.new_page(360, 640)
            self.play_tutorial(page)
            self.play_second_game(page)
            s = self.state(page)
            self.assertIn("first-game-open", s["rootClass"].split(), "second game: tutorial state class missing")
            self.assertEqual(s["css"]["shareBtn"]["bg"], "rgba(0, 0, 0, 0)", "second game: share button must stay unfilled")
            self.assertEqual(s["css"]["shareBtn"]["shadow"], "none", "second game: share button must stay quiet")
            self.assertTrue(s["shareHidden"] is False, "second game: share block must stay on the page")
            self.assertEqual(errors, [], "second game: console or page errors")

    def test_short_window_900x700_keeps_clear_of_the_header(self):
        width, height = 900, 700
        where = "900x700"
        page, errors = self.new_page(width, height, touch=False)
        s = self.start(page, touch=False)
        self.assert_no_side_scroll(s, width, where)
        # The sticky header is in place on a 900 px wide window.
        self.assertIsNotNone(s["top"], f"{where}: header is not shown")
        head_b = s["top"]["b"]
        self.assertGreaterEqual(head_b, 70, f"{where}: sticky header must be about 73 px")
        # Nothing in the first view sits under the header, and nothing is below the fold.
        for key in ("family", "familyLabel", "familyOpts", "help", "pill", "mode", "modeLabel", "modeOpts",
                    "hud", "flow", "cardKey", "phase", "guide", "guideCompact"):
            self.assertIsNotNone(s[key], f"{where}: {key} is not shown")
            self.assertGreaterEqual(
                s[key]["t"], head_b - 0.5,
                f"{where}: {key} sits under the header ({s[key]['t']:.1f} < {head_b:.1f})",
            )
            self.assertLessEqual(s[key]["t"], height, f"{where}: {key} is below the fold")
        # Side by side, the pill between the pickers, the family picker 12 px under the header.
        self.assertLessEqual(s["family"]["r"], s["pill"]["l"] + 0.5, f"{where}: pill overlaps the family picker")
        self.assertLessEqual(s["pill"]["r"], s["mode"]["l"] + 0.5, f"{where}: pill overlaps the players picker")
        self.assertGreaterEqual(s["family"]["t"], head_b + 11, f"{where}: family picker must start 12 px under the header")
        self.assertGreaterEqual(s["mode"]["t"], head_b, f"{where}: players picker sits under the header")
        self.assertGreaterEqual(s["hud"]["t"], s["mode"]["b"] - 0.5, f"{where}: HUD overlaps the pickers")
        self.assertGreaterEqual(s["hud"]["t"], s["family"]["b"] - 0.5, f"{where}: HUD overlaps the family picker")
        self.assertGreaterEqual(s["flow"]["t"], s["hud"]["b"] - 0.5, f"{where}: turn steps overlap the HUD")
        self.assertGreaterEqual(s["phase"]["t"], s["cardKey"]["b"] - 0.5, f"{where}: phase heading overlaps the card key")
        self.assertGreaterEqual(s["guide"]["t"], s["phase"]["b"] - 0.5, f"{where}: guide overlaps the phase heading")
        # The guide starts as the one-line bar on a short window; Show tip is there.
        self.assertIsNotNone(s["guideCompact"], f"{where}: the one-line guide must show on a short window")
        self.assertLessEqual(s["guide"]["h"], 60, f"{where}: guide must start folded ({s['guide']['h']:.1f} px)")
        self.assertEqual(s["guideCompactTitle"], "Play a card")
        self.assertEqual(s["guideOpenText"], "Show tip")
        self.assertGreaterEqual(s["guideOpenBtn"]["h"], 34, f"{where}: Show tip is too small to click")
        # Both Attune cards fit whole with the 10 px bottom margin, and the hand header shows.
        self.assertGreaterEqual(s["grid"]["t"], s["guide"]["b"] - 0.5, f"{where}: Attune cards overlap the guide")
        self.assert_inside(s["grid"], width, height, where, "Attune cards")
        self.assertLessEqual(s["grid"]["b"], height - 10 + 0.5, f"{where}: Attune cards are cut at the bottom")
        self.assert_inside(s["handHead"], width, height, where, "hand header")
        self.assertGreaterEqual(s["handHead"]["t"], s["grid"]["b"] + 8, f"{where}: hand header overlaps the Attune cards")
        # After Attune Signal: Play hand and the hand cards show whole, clear of the pinned bars.
        self.press(page, "#attune-signal", False, 500)
        s = self.state(page)
        self.assertIsNotNone(s["playBtn"], f"{where}: Play hand must show after Attune")
        self.assertGreaterEqual(s["phase"]["t"], s["flow"]["b"] - 0.5, f"{where}: phase heading sits under the pinned bars")
        self.assertGreaterEqual(s["phase"]["t"], head_b - 0.5, f"{where}: phase heading sits under the header")
        self.assertGreaterEqual(s["playBtn"]["t"], head_b - 0.5, f"{where}: Play hand sits under the header")
        self.assert_inside(s["playBtn"], width, height, where, "Play hand")
        self.assert_inside(s["handHead"], width, height, where, "hand header after Attune")
        # After Play hand: the buy phase header and the Buy button stay clear too.
        self.press(page, "#play-btn", False, 650)
        s = self.state(page)
        self.assertEqual(s["handTitleText"], "Played this turn")
        self.assertEqual(s["handChipText"], "4 cards")
        self.assertGreaterEqual(s["handHead"]["t"], max(head_b, s["flow"]["b"]) - 0.5, f"{where}: buy hand header sits under a pinned bar")
        self.assert_inside(s["handHead"], width, height, where, "buy hand header")
        self.assert_inside(s["buyBtn"], width, height, where, "Buy button")
        self.assertGreaterEqual(s["arrayZone"]["t"], s["handDone"]["b"] - 0.5, f"{where}: Array overlaps the Hand played box")
        # Round 2 keeps the one-line guide; Show tip opens the full guide below the header and
        # the Attune cards still fit whole.
        self.press(page, "#buy-btn", False, 650)
        s = self.state(page)
        self.assertEqual(s["handTitleText"], "Your hand", f"{where}: round 2 must reset the header")
        self.assertIsNotNone(s["guideCompact"], f"{where}: round 2 must keep the one-line guide")
        self.assertGreaterEqual(s["guide"]["t"], max(head_b, s["flow"]["b"]) - 0.5, f"{where}: round 2 guide sits under a pinned bar")
        self.assert_inside(s["grid"], width, height, where, "round 2 Attune cards")
        self.press(page, "#guide-open", False, 400)
        s = self.state(page)
        self.assertIsNone(s["guideCompact"], f"{where}: Show tip must open the full guide")
        self.assertGreater(s["guide"]["h"], 80, f"{where}: Show tip must open the full guide")
        self.assertGreaterEqual(s["guide"]["t"], max(head_b, s["flow"]["b"]) - 0.5, f"{where}: opened guide sits under a pinned bar")
        self.assert_inside(s["guide"], width, height, where, "opened guide")
        self.assertLessEqual(s["grid"]["b"], height - 10 + 0.5, f"{where}: Attune cards cut off with the guide open")
        self.assertLessEqual(s["grid"]["b"], height + 0.5, f"{where}: Attune cards off screen with the guide open")
        self.assertEqual(errors, [], f"{where}: console or page errors")


    def test_short_windows_under_650_fit_like_phones(self):
        cases = (
            (1280, 600, False), (1024, 600, False), (900, 600, False),
            (768, 600, False), (768, 650, False), (768, 700, False), (899, 700, False),
            (640, 600, True), (360, 600, True),
        )
        for width, height, touch in cases:
            with self.subTest(size=f"{width}x{height}"):
                page, errors = self.new_page(width, height, touch=touch)
                where = f"{width}x{height}"
                s = self.start(page, touch)
                self.assert_no_side_scroll(s, width, where)
                head_b = 0.0
                if width > 640:
                    self.assertIsNotNone(s["top"], f"{where}: header is not shown")
                    head_b = s["top"]["b"]
                    self.assertGreaterEqual(head_b, 70, f"{where}: sticky header must be about 73 px")
                # Nothing in the first view sits under the sticky header or past the top edge.
                for key in ("family", "familyLabel", "familyOpts", "help", "pill", "mode", "modeLabel",
                            "modeOpts", "hud", "flow", "phase", "guide", "guideCompact"):
                    self.assertIsNotNone(s[key], f"{where}: {key} is not shown")
                    self.assertGreaterEqual(
                        s[key]["t"], head_b - 0.5,
                        f"{where}: {key} sits under the header or past the top edge ({s[key]['t']:.1f} < {head_b:.1f})",
                    )
                    self.assertLessEqual(s[key]["t"], height, f"{where}: {key} is below the fold")
                if width > 640:
                    self.assertGreaterEqual(
                        s["family"]["t"], head_b + 11,
                        f"{where}: family picker box must start 12 px under the header ({s['family']['t']:.1f})",
                    )
                # The round 1 Card key waits for round 2 on every short size.
                self.assertIsNone(s["cardKey"], f"{where}: the round 1 Card key must wait until round 2")
                # The guide starts folded to its one-line bar.
                self.assertIsNotNone(s["guideCompact"], f"{where}: the one-line guide must show")
                self.assertLessEqual(s["guide"]["h"], 60, f"{where}: guide must start folded ({s['guide']['h']:.1f} px)")
                self.assertEqual(s["guideCompactTitle"], "Play a card")
                self.assertEqual(s["guideOpenText"], "Show tip")
                self.assertGreaterEqual(s["guideOpenBtn"]["h"], 34, f"{where}: Show tip is too small to tap")
                # Both Attune cards fit whole with the 10 px bottom margin, and the hand header shows.
                self.assertGreaterEqual(s["grid"]["t"], s["guide"]["b"] - 0.5, f"{where}: Attune cards overlap the guide")
                self.assert_inside(s["grid"], width, height, where, "Attune cards")
                self.assertLessEqual(s["grid"]["b"], height - 10 + 0.5, f"{where}: Attune cards are cut at the bottom")
                self.assertIsNotNone(s["handHead"], f"{where}: the hand header is not shown")
                self.assertLess(s["handHead"]["t"], height - 4, f"{where}: the hand header starts below the fold ({s['handHead']['t']:.1f})")
                self.assertLessEqual(s["handHead"]["t"], s["grid"]["b"] + 14 + 0.5, f"{where}: hand header overlaps the Attune cards")
                self.assertGreater(s["handHead"]["t"], s["grid"]["b"], f"{where}: hand header overlaps the Attune cards")
                # After Attune Signal: the Play hand button shows whole, clear of the pinned bars.
                self.press(page, "#attune-signal", touch, 550)
                s = self.state(page)
                self.assertIsNotNone(s["playBtn"], f"{where}: Play hand must show after Attune")
                self.assertGreaterEqual(s["playBtn"]["t"], s["barBottom"] - 0.5, f"{where}: Play hand sits under a pinned bar")
                self.assert_inside(s["playBtn"], width, height, where, "Play hand")
                # After Play hand: the buy phase header and the Buy button stay clear and whole.
                self.press(page, "#play-btn", touch, 650)
                s = self.state(page)
                self.assertEqual(s["handTitleText"], "Played this turn", f"{where}: buy header must be renamed")
                self.assertEqual(s["handChipText"], "4 cards", f"{where}: buy chip must count the played cards")
                self.assertGreaterEqual(s["handHead"]["t"], s["barBottom"] - 0.5, f"{where}: buy hand header sits under a pinned bar")
                self.assert_inside(s["handHead"], width, height, where, "buy hand header")
                self.assertGreaterEqual(s["buyBtn"]["t"], s["barBottom"] - 0.5, f"{where}: Buy sits under a pinned bar")
                self.assert_inside(s["buyBtn"], width, height, where, "Buy button")
                # Round 2: the header resets, the Card key returns, the compact guide stays and
                # both Attune cards show whole; Show tip opens the full guide with the cards still whole.
                self.press(page, "#buy-btn", touch, 650)
                s = self.state(page)
                self.assertEqual(s["handTitleText"], "Your hand", f"{where}: round 2 must reset the header")
                self.assertIsNotNone(s["guideCompact"], f"{where}: round 2 must keep the one-line guide")
                self.assertIsNotNone(s["cardKey"], f"{where}: the Card key must show from round 2")
                self.assertGreaterEqual(
                    s["guide"]["t"], max(head_b, s["barBottom"]) - 0.5,
                    f"{where}: round 2 guide sits under a pinned bar",
                )
                self.assertGreaterEqual(s["grid"]["t"], s["guide"]["b"] - 0.5, f"{where}: round 2 Attune cards overlap the guide")
                self.assert_inside(s["grid"], width, height, where, "round 2 Attune cards")
                self.assertLessEqual(s["grid"]["b"], height - 10 + 0.5, f"{where}: round 2 Attune cards are cut at the bottom")
                self.assert_inside(s["handHead"], width, height, where, "round 2 hand header")
                self.press(page, "#guide-open", touch, 450)
                s = self.state(page)
                self.assertIsNone(s["guideCompact"], f"{where}: Show tip must open the full guide")
                self.assertGreater(s["guide"]["h"], 80, f"{where}: Show tip must open the full guide")
                self.assertGreaterEqual(s["guide"]["t"], max(head_b, s["barBottom"]) - 0.5, f"{where}: opened guide sits under a pinned bar")
                self.assert_inside(s["guide"], width, height, where, "opened guide")
                self.assertLessEqual(s["grid"]["b"], height - 10 + 0.5, f"{where}: Attune cards cut off with the guide open")
                self.assertEqual(errors, [], f"{where}: console or page errors")

        # Tall screens keep the full HUD, the full guide and the round 1 Card key.
        for width, height, touch in ((1280, 720, False), (768, 1024, True)):
            with self.subTest(size=f"{width}x{height} tall"):
                page, errors = self.new_page(width, height, touch=touch)
                s = self.start(page, touch)
                where = f"{width}x{height}"
                self.assertIsNotNone(s["cardKey"], f"{where}: tall screens keep the round 1 Card key")
                self.assertGreater(s["hud"]["h"], 72, f"{where}: tall screens keep the full HUD ({s['hud']['h']:.1f} px)")
                self.assertIsNone(s["guideCompact"], f"{where}: tall screens keep the full guide")
                self.assertGreater(s["guide"]["h"], 80, f"{where}: tall screens keep the full guide")
                self.assertEqual(errors, [], f"{where}: console or page errors")


if __name__ == "__main__":
    unittest.main(verbosity=2)
