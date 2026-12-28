#!/usr/bin/env python3
"""Browser tests for the demo end screen in play.html.

Checks that after the guided mission ends (win or lose):
  - one clear end screen shows (the old result panel stays hidden) with the
    result in one line, three stats (rounds, cards bought, Harmony reached),
    a Play again button, a How to play link and a Copy link button
  - the stats match the run (clicks made and the HUD at the finish)
  - Play again restarts with the same player count (solo or 2 players)
  - How to play opens the existing rules panel and focus returns to the link
  - Copy link copies the demo page URL, shows a short "Copied" note, and
    posts nothing (no social login, no share targets, no links)
  - keyboard order works and nothing is trapped
  - the end screen fits 360 x 640 and 390 x 844 with no cut-off, and also fits
    the 640 x 360 embed frame

Run:  python3 tools/test_play_end_screen.py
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

DEMO_URL = "https://beli7393.github.io/resonance-play/play.html"
EXPECTED_RULES = (
    "Spend Signal to buy cards from the Array row.",
    "Cards work better together when you play the same band.",
    "The crew shares one goal.",
    "Win the mission before the threat reaches the end.",
)
EXPECTED_BUTTONS = ["Play again", "How to play", "Copy link"]
BANNED_SOCIAL_WORDS = (
    "bluesky", "discord", "share", "sign in", "log in", "login", "sign up",
    "post", "tweet", "facebook", "twitter", "instagram", "reddit", "mastodon",
)


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):  # noqa: D401 - keep test output clean
        pass


class EndScreenTest(unittest.TestCase):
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
    # WebKit in Playwright has no clipboard permission to grant, and it blocks
    # clipboard reads. There the test records what the page hands to
    # navigator.clipboard.writeText. Chromium reads the real clipboard.
    CLIP_SPY = r"""
    (() => {
      window.__copiedText = "";
      try {
        const orig = navigator.clipboard.writeText.bind(navigator.clipboard);
        navigator.clipboard.writeText = (t) => { window.__copiedText = String(t); return orig(t); };
      } catch (e) {}
    })();
    """

    @staticmethod
    def read_clip(page):
        if pw_browser.engine_name() == "webkit":
            return page.evaluate("() => window.__copiedText || ''")
        return page.evaluate("async () => await navigator.clipboard.readText()")

    def new_page(self, width, height, touch=False, clipboard=False):
        webkit = pw_browser.engine_name() == "webkit"
        ctx = self.browser.new_context(
            viewport={"width": width, "height": height},
            is_mobile=touch,
            has_touch=touch,
            permissions=["clipboard-read", "clipboard-write"] if clipboard and not webkit else [],
        )
        if clipboard and webkit:
            ctx.add_init_script(self.CLIP_SPY)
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
    def press(page, selector, touch):
        if touch:
            page.tap(selector)
        else:
            page.click(selector)

    def start_demo(self, page, touch):
        self.press(page, "#play-start-btn", touch)
        page.wait_for_timeout(1000)

    @staticmethod
    def demo_limits(page):
        data = page.evaluate("() => JSON.parse(document.getElementById('demo-data').textContent)")
        return data["goal"], data["limit"]

    @staticmethod
    def state(page):
        return page.evaluate(
            r"""() => {
              const q = (s) => document.querySelector(s);
              const rc = (e) => { if (!e) return null; const b = e.getBoundingClientRect();
                return {t: b.top, b: b.bottom, l: b.left, r: b.right, w: b.width, h: b.height}; };
              const vis = (s) => { const e = typeof s === 'string' ? q(s) : s; if (!e) return false;
                const b = e.getBoundingClientRect(); const c = getComputedStyle(e);
                return !e.hidden && b.width > 0 && b.height > 0 && c.display !== 'none' && c.visibility !== 'hidden'; };
              const end = q('#end-screen');
              const active = document.activeElement;
              const note = q('#end-copy-note');
              const howtoBtn = q('#end-howto-btn');
              const stats = [...document.querySelectorAll('#end-stats > div')].map((d) => {
                const dt = d.querySelector('dt'), dd = d.querySelector('dd');
                return {label: dt.innerText.replace(/\s+/g, ' ').trim(), value: dd.textContent.trim(),
                        shown: dd.innerText.replace(/\s+/g, ' ').trim(), box: rc(d),
                        ddScroll: dd.scrollWidth, ddClient: dd.clientWidth};
              });
              return {
                vw: innerWidth, vh: innerHeight, scrollY: Math.round(scrollY),
                pageScrollW: document.documentElement.scrollWidth,
                started: document.documentElement.classList.contains('demo-started'),
                endVisible: vis(end), resultVisible: vis('#result-panel'),
                gameLiveVisible: vis('#game-live'), gameHidden: q('#game-live').hidden,
                endHidden: end ? end.hidden : null,
                resultHidden: q('#result-panel') ? q('#result-panel').hidden : null,
                end: rc(end), kicker: rc(q('#end-kicker')), title: rc(q('#end-title')),
                result: rc(q('#end-result')),
                kickerText: q('#end-kicker').textContent.trim(),
                titleText: q('#end-title').textContent.trim(),
                resultText: q('#end-result').textContent.trim(),
                stats, again: rc(q('#end-play-again')), howto: rc(howtoBtn),
                copy: rc(q('#end-copy-link')), note: rc(note),
                noteText: note.textContent, noteRole: note.getAttribute('role'),
                noteLive: note.getAttribute('aria-live'),
                againText: q('#end-play-again').textContent.trim(),
                howtoText: howtoBtn.textContent.trim(),
                copyText: q('#end-copy-link').textContent.trim(),
                activeId: active ? (active.id || active.tagName) : null,
                activeInEnd: !!(end && active && end.contains(active)),
                endLabelledBy: end ? end.getAttribute('aria-labelledby') : null,
                titleTag: q('#end-title') ? q('#end-title').tagName : null,
                titleTabIndex: q('#end-title') ? q('#end-title').getAttribute('tabindex') : null,
                endLinks: end ? end.querySelectorAll('a').length : 0,
                endButtons: end ? [...end.querySelectorAll('button')].map((b) => b.textContent.trim()) : [],
                howtoAria: howtoBtn ? {
                  haspopup: howtoBtn.getAttribute('aria-haspopup'),
                  controls: howtoBtn.getAttribute('aria-controls'),
                  type: howtoBtn.getAttribute('type')
                } : null,
                againType: q('#end-play-again') ? q('#end-play-again').getAttribute('type') : null,
                copyType: q('#end-copy-link') ? q('#end-copy-link').getAttribute('type') : null,
                statusLive: q('#status-live') ? q('#status-live').textContent : '',
                overlayHidden: q('#howto-overlay') ? q('#howto-overlay').hidden : null,
                panelVisible: vis('#howto-panel'),
                panelRole: q('#howto-panel') ? q('#howto-panel').getAttribute('role') : null,
                panelModal: q('#howto-panel') ? q('#howto-panel').getAttribute('aria-modal') : null,
                panelLabelledBy: q('#howto-panel') ? q('#howto-panel').getAttribute('aria-labelledby') : null,
                panelTitle: q('#howto-title') ? q('#howto-title').textContent.trim() : '',
                rules: [...document.querySelectorAll('.howto-rules li')].map((li) => li.querySelectorAll('span')[1].textContent.trim()),
                oldControls: ['#share-btn', '#share-bluesky-btn', '#share-discord-btn', '#share-copy-btn',
                              '#replay-btn', '#other-family-btn', '#result-share-invite-btn']
                              .map((s) => ({s, vis: vis(s)})),
                pickSolo: q('#pick-solo') ? q('#pick-solo').getAttribute('aria-pressed') : null,
                pickDuo: q('#pick-duo') ? q('#pick-duo').getAttribute('aria-pressed') : null,
                roundLabel: q('#hud-round-label').innerText.trim(),
                hudRound: q('#hud-round').textContent.trim(),
                hudHarmony: q('#hud-harmony').textContent.trim(),
                hudDissonance: q('#hud-dissonance').textContent.trim(),
                activePlayerHidden: q('#active-player').hidden,
                activePlayerText: q('#active-player').textContent.trim(),
                handoffVisible: vis('#handoff-btn'),
                handoffTitle: q('#handoff-title') ? q('#handoff-title').textContent.trim() : '',
                gridVisible: vis('#attune-grid'),
                titleScroll: q('#end-title') ? [q('#end-title').scrollWidth, q('#end-title').clientWidth] : null,
                resultScroll: q('#end-result') ? [q('#end-result').scrollWidth, q('#end-result').clientWidth] : null,
                endText: end ? end.innerText : '',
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

    @staticmethod
    def inside_box(inner, outer):
        return (
            inner["t"] >= outer["t"] - 0.5
            and inner["b"] <= outer["b"] + 0.5
            and inner["l"] >= outer["l"] - 0.5
            and inner["r"] <= outer["r"] + 0.5
        )

    def assert_fits(self, page, width, height, where):
        s = self.state(page)
        self.assertTrue(s["endVisible"], f"{where}: end screen is not visible")
        self.assertFalse(s["resultVisible"], f"{where}: the old result panel must stay hidden")
        self.assertFalse(s["gameLiveVisible"], f"{where}: the game area must be hidden")
        self.assertEqual((s["vw"], s["vh"]), (width, height), f"{where}: viewport changed")
        self.assertLessEqual(s["pageScrollW"], width, f"{where}: page scrolls sideways")
        for key in ("end", "kicker", "title", "result", "again", "howto", "copy", "note"):
            self.assertTrue(
                self.inside(s[key], width, height),
                f"{where}: {key} is cut off: {s[key]} in {width}x{height}",
            )
        self.assertEqual(len(s["stats"]), 3, f"{where}: expected three stats")
        for i, st in enumerate(s["stats"]):
            self.assertTrue(
                self.inside(st["box"], width, height),
                f"{where}: stat {i + 1} is cut off: {st['box']}",
            )
            self.assertTrue(
                self.inside_box(st["box"], s["end"]),
                f"{where}: stat {i + 1} sits outside the end screen",
            )
            self.assertLessEqual(
                st["ddScroll"], st["ddClient"] + 1,
                f"{where}: stat {i + 1} value is clipped ({st['ddScroll']} > {st['ddClient']})",
            )
            self.assertGreater(st["box"]["w"], 60, f"{where}: stat {i + 1} has no width")
        for key, label in (("again", "Play again"), ("howto", "How to play"), ("copy", "Copy link")):
            self.assertGreaterEqual(s[key]["h"], 44, f"{where}: {label} is too small to tap")
            self.assertGreater(s[key]["w"], 40, f"{where}: {label} has no width")
            self.assertTrue(self.inside_box(s[key], s["end"]), f"{where}: {label} sits outside the end screen")
        self.assertGreaterEqual(s["again"]["w"], width * 0.6 if width <= 400 else 200, f"{where}: Play again is too narrow")
        self.assertLessEqual(s["titleScroll"][0], s["titleScroll"][1] + 1, f"{where}: title text is clipped")
        self.assertLessEqual(s["resultScroll"][0], s["resultScroll"][1] + 1, f"{where}: result line is clipped")
        return s

    def assert_only_end_screen(self, s, where):
        # One end screen, with exactly the listed controls and no social or share targets.
        self.assertEqual(s["endLinks"], 0, f"{where}: end screen must not hold links")
        self.assertEqual(s["endButtons"], EXPECTED_BUTTONS, f"{where}: end screen buttons")
        self.assertEqual(s["againText"], "Play again")
        self.assertEqual(s["howtoText"], "How to play")
        self.assertEqual(s["copyText"], "Copy link")
        low = s["endText"].lower()
        for word in BANNED_SOCIAL_WORDS:
            self.assertNotIn(word, low, f"{where}: end screen text must not mention {word!r}")
        for item in s["oldControls"]:
            self.assertFalse(item["vis"], f"{where}: old share control must not show: {item['s']}")
        self.assertEqual(s["endLabelledBy"], "end-title", f"{where}: section must be labelled by its title")
        self.assertEqual(s["titleTag"], "H2", f"{where}: result title must be a heading")
        self.assertEqual(s["titleTabIndex"], "-1", f"{where}: heading must take focus when the run ends")
        self.assertEqual(s["noteRole"], "status", f"{where}: Copied note needs role=status")
        self.assertEqual(s["noteLive"], "polite", f"{where}: Copied note needs aria-live=polite")
        self.assertEqual(s["howtoAria"], {"haspopup": "dialog", "controls": "howto-panel", "type": "button"})
        self.assertEqual(s["againType"], "button")
        self.assertEqual(s["copyType"], "button")

    def assert_stats(self, s, rounds, bought, harmony, goal, where):
        labels = [st["label"] for st in s["stats"]]
        self.assertEqual(labels, ["ROUNDS", "CARDS BOUGHT", "HARMONY REACHED"], f"{where}: stat labels")
        values = [st["value"] for st in s["stats"]]
        self.assertEqual(values, [str(rounds), str(bought), f"{harmony} / {goal}"], f"{where}: stat values")
        self.assertEqual([st["shown"] for st in s["stats"]], values, f"{where}: stat shown text")

    # ------------------------------------------------------- play helpers
    def play_solo_win(self, page, touch):
        """Play the guided CREW solo line to a win. Returns what the run did."""
        goal, limit = self.demo_limits(page)
        buys = 0
        rounds_seen = None
        for i in range(1, 8):
            r = int(page.inner_text("#hud-round").strip())
            self.press(page, "#attune-harmony" if i == 7 else "#attune-signal", touch)
            page.wait_for_timeout(140)
            self.press(page, "#play-btn", touch)
            page.wait_for_timeout(240)
            if page.is_visible("#end-screen"):
                rounds_seen = r
                break
            self.press(page, "#buy-btn", touch)
            page.wait_for_timeout(240)
            buys += 1
        page.wait_for_timeout(350)
        return {
            "goal": goal, "limit": limit, "rounds": rounds_seen, "buys": buys,
            "harmony": int(page.inner_text("#hud-harmony").strip()),
            "dissonance": int(page.inner_text("#hud-dissonance").strip()),
        }

    def play_solo_loss(self, page, touch):
        """Pick the wrong Attune each round as CREW until Dissonance reaches the limit."""
        goal, limit = self.demo_limits(page)
        buys = 0
        wrongs = 0
        rounds_seen = None
        for _ in range(1, 8):
            r = int(page.inner_text("#hud-round").strip())
            self.press(page, "#attune-harmony", touch)  # wrong: CREW needs Signal here
            page.wait_for_timeout(170)
            wrongs += 1
            if page.is_visible("#end-screen"):
                rounds_seen = r
                break
            self.press(page, "#attune-signal", touch)
            page.wait_for_timeout(140)
            self.press(page, "#play-btn", touch)
            page.wait_for_timeout(240)
            if page.is_visible("#end-screen"):
                rounds_seen = r
                break
            self.press(page, "#buy-btn", touch)
            page.wait_for_timeout(240)
            buys += 1
        page.wait_for_timeout(350)
        return {
            "goal": goal, "limit": limit, "rounds": rounds_seen, "buys": buys, "wrongs": wrongs,
            "harmony": int(page.inner_text("#hud-harmony").strip()),
            "dissonance": int(page.inner_text("#hud-dissonance").strip()),
        }

    def play_duo_win(self, page, touch):
        """Switch to 2 players (hot seat) and play the guided line to a win."""
        goal, limit = self.demo_limits(page)
        self.press(page, "#pick-duo", touch)
        page.wait_for_timeout(500)
        buys = 0
        turns = 0
        for i in range(1, 8):
            turns += 1
            self.press(page, "#attune-harmony" if i == 7 else "#attune-signal", touch)
            page.wait_for_timeout(160)
            self.press(page, "#play-btn", touch)
            page.wait_for_timeout(260)
            if page.is_visible("#end-screen"):
                break
            self.press(page, "#buy-btn", touch)
            page.wait_for_timeout(260)
            buys += 1
            if page.is_visible("#handoff-btn"):
                self.press(page, "#handoff-btn", touch)
                page.wait_for_timeout(260)
        page.wait_for_timeout(350)
        return {
            "goal": goal, "limit": limit, "turns": turns, "rounds": (turns + 1) // 2,
            "buys": buys,
            "harmony": int(page.inner_text("#hud-harmony").strip()),
            "dissonance": int(page.inner_text("#hud-dissonance").strip()),
        }

    # -------------------------------------------------------------- tests
    def test_win_solo_shows_end_screen_and_stats_match_the_run(self):
        page, errors = self.new_page(390, 844, touch=True)
        self.start_demo(page, True)
        run = self.play_solo_win(page, True)
        self.assertEqual(run["rounds"], 7, "guided solo win should end on round 7")
        self.assertEqual(run["buys"], 6, "guided solo win buys one card on rounds 1 to 6")
        self.assertEqual(run["harmony"], run["goal"], "guided solo win should reach the goal")
        self.assertLess(run["dissonance"], run["limit"])
        s = self.assert_fits(page, 390, 844, "solo win 390x844")
        self.assert_only_end_screen(s, "solo win")
        self.assertEqual(s["kickerText"], "Demo complete · Solo win")
        self.assertEqual(s["titleText"], "You held the line.")
        self.assertEqual(
            s["resultText"],
            f"You won: Harmony reached {run['harmony']} before Dissonance reached {run['limit']}.",
        )
        # The result is one line: one sentence, no line break in the text.
        self.assertTrue(s["resultText"].endswith("."))
        self.assertEqual(s["resultText"].count("."), 1, "result must be one short sentence")
        self.assertNotIn("\n", s["resultText"])
        # Stats match the run: rounds seen in the HUD, buys clicked, Harmony on the HUD.
        self.assert_stats(s, run["rounds"], run["buys"], run["harmony"], run["goal"], "solo win")
        # Screen reader and keyboard focus.
        self.assertEqual(s["activeId"], "end-title", "focus must move to the result heading")
        for part in ("You won", "Rounds: 7", "Cards bought: 6", "Harmony reached: 70"):
            self.assertIn(part, s["statusLive"], f"live region must read the result ({part})")
        self.assertEqual(errors, [])

    def test_loss_solo_shows_end_screen_and_stats_match_the_run(self):
        page, errors = self.new_page(360, 640, touch=True)
        self.start_demo(page, True)
        run = self.play_solo_loss(page, True)
        self.assertEqual(run["rounds"], 5, "five wrong Attunes should end the run on round 5")
        self.assertEqual(run["buys"], 4, "four rounds were finished before the loss")
        self.assertEqual(run["dissonance"], run["limit"], "loss happens at the Dissonance limit")
        self.assertLess(run["harmony"], run["goal"])
        s = self.assert_fits(page, 360, 640, "solo loss 360x640")
        self.assert_only_end_screen(s, "solo loss")
        self.assertEqual(s["kickerText"], "Demo over · Solo loss")
        self.assertEqual(s["titleText"], "The wave hit the ring.")
        self.assertEqual(
            s["resultText"],
            f"You lost: Dissonance reached {run['limit']} with Harmony at {run['harmony']}.",
        )
        self.assertTrue(s["resultText"].endswith("."))
        self.assertEqual(s["resultText"].count("."), 1, "result must be one short sentence")
        self.assert_stats(s, run["rounds"], run["buys"], run["harmony"], run["goal"], "solo loss")
        self.assertEqual(s["activeId"], "end-title")
        self.assertIn("You lost", s["statusLive"])
        self.assertEqual(errors, [])

    def test_play_again_restarts_solo_with_one_player(self):
        page, errors = self.new_page(390, 844)
        self.start_demo(page, False)
        run = self.play_solo_win(page, False)
        s = self.state(page)
        self.assertTrue(s["endVisible"])
        self.assert_stats(s, run["rounds"], run["buys"], run["harmony"], run["goal"], "solo before again")
        # Keyboard: Enter on Play again starts a fresh run.
        page.focus("#end-play-again")
        page.keyboard.press("Enter")
        page.wait_for_timeout(800)
        s = self.state(page)
        self.assertTrue(s["endHidden"], "end screen must hide after Play again")
        self.assertFalse(s["endVisible"])
        self.assertFalse(s["resultVisible"], "old result panel must stay hidden")
        self.assertTrue(s["gameLiveVisible"], "game area must show again")
        self.assertEqual(s["pickSolo"], "true", "Play again must keep 1 player")
        self.assertEqual(s["pickDuo"], "false")
        self.assertEqual(s["roundLabel"], "ROUND")
        self.assertEqual(s["hudRound"], "1")
        self.assertEqual(s["hudHarmony"], "0")
        self.assertEqual(s["hudDissonance"], "0")
        self.assertTrue(s["gridVisible"], "Attune cards must show again")
        self.assertTrue(s["started"], "the title screen must stay closed")
        self.assertEqual(s["activeId"], "attune-signal", "focus must land on the first Attune choice")
        # The fresh run plays on.
        page.click("#attune-signal")
        page.wait_for_timeout(150)
        page.click("#play-btn")
        page.wait_for_timeout(300)
        s = self.state(page)
        self.assertFalse(s["endVisible"])
        self.assertGreater(int(s["hudHarmony"]), 0, "round 1 of the new run must play normally")
        self.assertEqual(errors, [])

    def test_duo_win_end_screen_and_play_again_keeps_two_players(self):
        page, errors = self.new_page(390, 844, touch=True)
        self.start_demo(page, True)
        run = self.play_duo_win(page, True)
        self.assertEqual(run["turns"], 7, "guided hot seat win ends on turn 7")
        self.assertEqual(run["rounds"], 4, "seven turns make four rounds for two players")
        self.assertEqual(run["buys"], 6)
        self.assertEqual(run["harmony"], run["goal"])
        s = self.assert_fits(page, 390, 844, "duo win 390x844")
        self.assert_only_end_screen(s, "duo win")
        self.assertEqual(s["kickerText"], "Demo complete · Hot seat win")
        self.assertEqual(s["titleText"], "You held the line.")
        self.assertEqual(
            s["resultText"],
            f"Both players won: Harmony reached {run['harmony']} before Dissonance reached {run['limit']}.",
        )
        self.assert_stats(s, run["rounds"], run["buys"], run["harmony"], run["goal"], "duo win")
        # Play again keeps 2 players and restarts at turn 1 with Player 1.
        self.press(page, "#end-play-again", True)
        page.wait_for_timeout(800)
        s = self.state(page)
        self.assertTrue(s["endHidden"])
        self.assertFalse(s["endVisible"])
        self.assertEqual(s["pickDuo"], "true", "Play again must keep 2 players")
        self.assertEqual(s["pickSolo"], "false")
        self.assertEqual(s["roundLabel"], "TURN")
        self.assertEqual(s["hudRound"], "1")
        self.assertEqual(s["hudHarmony"], "0")
        self.assertEqual(s["hudDissonance"], "0")
        self.assertFalse(s["activePlayerHidden"], "hot seat turn tag must show again")
        self.assertEqual(s["activePlayerText"], "Player 1's turn")
        self.assertEqual(s["activeId"], "attune-signal")
        # A fresh hot seat run still passes the device after Player 1's turn.
        self.press(page, "#attune-signal", True)
        page.wait_for_timeout(160)
        self.press(page, "#play-btn", True)
        page.wait_for_timeout(260)
        self.press(page, "#buy-btn", True)
        page.wait_for_timeout(300)
        s = self.state(page)
        self.assertTrue(s["handoffVisible"], "two-player run must still hand off after Player 1")
        self.assertEqual(s["handoffTitle"], "Pass the device to Player 2")
        self.press(page, "#handoff-btn", True)
        page.wait_for_timeout(300)
        s = self.state(page)
        self.assertEqual(s["activePlayerText"], "Player 2's turn")
        self.assertEqual(s["hudRound"], "2")
        self.assertEqual(s["pickDuo"], "true")
        self.assertEqual(errors, [])

    def test_how_to_play_link_opens_panel_and_keyboard_order(self):
        page, errors = self.new_page(390, 844)
        self.start_demo(page, False)
        run = self.play_solo_loss(page, False)
        s = self.state(page)
        self.assertTrue(s["endVisible"])
        self.assert_only_end_screen(s, "before howto")
        before_stats = [(st["label"], st["value"]) for st in s["stats"]]
        self.assertEqual(before_stats, [("ROUNDS", str(run["rounds"])), ("CARDS BOUGHT", str(run["buys"])), ("HARMONY REACHED", f"{run['harmony']} / {run['goal']}")])
        # Focus starts on the result heading. Tab walks the three controls, then leaves.
        self.assertEqual(s["activeId"], "end-title")
        order = []
        for _ in range(4):
            page.keyboard.press("Tab")
            order.append(self.state(page))
        self.assertEqual(order[0]["activeId"], "end-play-again")
        self.assertEqual(order[1]["activeId"], "end-howto-btn")
        self.assertEqual(order[2]["activeId"], "end-copy-link")
        self.assertFalse(order[3]["activeInEnd"], "Tab must leave the end screen: focus is trapped")
        self.assertTrue(order[3]["endVisible"], "the end screen must stay visible while focus moves on")
        # Enter on How to play opens the existing panel.
        page.focus("#end-howto-btn")
        page.keyboard.press("Enter")
        page.wait_for_timeout(300)
        s = self.state(page)
        self.assertFalse(s["overlayHidden"], "How to play must open the panel")
        self.assertTrue(s["panelVisible"])
        self.assertEqual(s["activeId"], "howto-panel", "focus must move into the panel")
        self.assertEqual(s["panelRole"], "dialog")
        self.assertEqual(s["panelModal"], "false")
        self.assertEqual(s["panelLabelledBy"], "howto-title")
        self.assertEqual(s["panelTitle"], "How to play")
        self.assertEqual(tuple(s["rules"]), EXPECTED_RULES)
        self.assertTrue(s["endVisible"], "the end screen stays behind the panel")
        # Escape closes it and focus returns to the How to play link on the end screen.
        page.keyboard.press("Escape")
        page.wait_for_timeout(250)
        s = self.state(page)
        self.assertTrue(s["overlayHidden"])
        self.assertFalse(s["panelVisible"])
        self.assertEqual(s["activeId"], "end-howto-btn", "focus must return to the How to play link")
        self.assertTrue(s["endVisible"])
        self.assertEqual([(st["label"], st["value"]) for st in s["stats"]], before_stats, "opening the panel must not change the run")
        # Tab to Close and press Enter: also closes and returns focus to the link.
        page.focus("#end-howto-btn")
        page.keyboard.press("Enter")
        page.wait_for_timeout(300)
        self.assertTrue(self.state(page)["panelVisible"])
        page.keyboard.press("Tab")
        self.assertEqual(self.state(page)["activeId"], "howto-close")
        page.keyboard.press("Enter")
        page.wait_for_timeout(250)
        s = self.state(page)
        self.assertTrue(s["overlayHidden"])
        self.assertEqual(s["activeId"], "end-howto-btn")
        self.assertEqual(errors, [])

    def test_copy_link_copies_demo_url_and_shows_copied(self):
        page, errors = self.new_page(360, 640, touch=True, clipboard=True)
        self.start_demo(page, True)
        run = self.play_solo_loss(page, True)
        s = self.assert_fits(page, 360, 640, "copy 360x640 before")
        self.assertEqual(s["noteText"], "", "Copied note must start empty")
        before_stats = [(st["label"], st["value"]) for st in s["stats"]]
        # Touch: How to play opens the panel from the end screen too, Close returns focus.
        page.tap("#end-howto-btn")
        page.wait_for_timeout(300)
        s = self.state(page)
        self.assertTrue(s["panelVisible"])
        self.assertEqual(s["activeId"], "howto-panel")
        page.tap("#howto-close")
        page.wait_for_timeout(250)
        s = self.state(page)
        self.assertFalse(s["panelVisible"])
        self.assertEqual(s["activeId"], "end-howto-btn", "focus must return to the How to play link")
        self.assertTrue(s["endVisible"])
        # Copy link: copies the demo page URL and shows the short note.
        page.tap("#end-copy-link")
        page.wait_for_timeout(350)
        s = self.assert_fits(page, 360, 640, "copy 360x640 after")
        self.assertEqual(s["noteText"], "Copied", "Copy link must show the short Copied note")
        self.assertTrue(self.inside(s["note"], 360, 640))
        self.assertGreater(s["note"]["h"], 0, "Copied note must be visible")
        clip = self.read_clip(page)
        self.assertEqual(clip, DEMO_URL, "Copy link must copy the demo page URL")
        self.assertEqual([(st["label"], st["value"]) for st in s["stats"]], before_stats)
        self.assert_only_end_screen(s, "after copy")
        # The note clears itself after a short time.
        page.wait_for_function(
            "() => document.getElementById('end-copy-note').textContent === ''", timeout=6000
        )
        self.assertEqual(self.state(page)["noteText"], "")
        # Keyboard: Enter on Copy link copies the same URL and shows the note again.
        page.focus("#end-copy-link")
        page.keyboard.press("Enter")
        page.wait_for_timeout(350)
        self.assertEqual(self.state(page)["noteText"], "Copied")
        self.assertEqual(self.read_clip(page), DEMO_URL)
        # If the clipboard API is blocked, the fallback copy still works and says Copied.
        page.evaluate("() => { navigator.clipboard.writeText = () => Promise.reject(new Error('blocked')); }")
        page.tap("#end-copy-link")
        page.wait_for_timeout(350)
        self.assertEqual(self.state(page)["noteText"], "Copied", "blocked clipboard must fall back to copy")
        self.assertEqual([(st["label"], st["value"]) for st in self.state(page)["stats"]], before_stats)
        self.assertEqual(errors, [])

    def test_end_screen_fits_in_640x360_embed_frame(self):
        ctx = self.browser.new_context(
            viewport={"width": 660, "height": 380},
            permissions=["clipboard-read", "clipboard-write"] if pw_browser.engine_name() == "chromium" else [],
        )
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
        page.wait_for_timeout(800)
        self.assertTrue(frame.evaluate("() => document.documentElement.classList.contains('is-framed')"))
        frame.click("#play-start-btn")
        page.wait_for_timeout(1100)
        run = self.play_solo_win(frame, False)
        s = self.assert_fits(frame, 640, 360, "framed 640x360")
        self.assert_only_end_screen(s, "framed")
        self.assert_stats(s, run["rounds"], run["buys"], run["harmony"], run["goal"], "framed")
        frame.click("#end-copy-link")
        page.wait_for_timeout(350)
        s = self.assert_fits(frame, 640, 360, "framed 640x360 copied")
        self.assertEqual(s["noteText"], "Copied", "Copy link in the frame must show the Copied note")
        self.assertEqual(errors, [])
        ctx.close()


if __name__ == "__main__":
    unittest.main(verbosity=2)
