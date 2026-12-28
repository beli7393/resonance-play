#!/usr/bin/env python3
"""Browser tests for the guided First game in play.html.

Checks:
  - on a fresh visit, a "First game" button is offered on the title screen
    next to Play, and the guided panel is hidden
  - First game runs one fixed two-turn encounter with a tiny turn counter and
    the goal line "Hold Harmony above the threat until the round ends." at the
    top, and prompts in this order for each turn:
    Pick a card -> Set Harmony -> Play a hand -> Watch the threat
  - a wrong Attune tap only nudges; it never adds Dissonance or skips a step
  - Skip hides the offer for good (flag saved, survives reload), returns to
    the title, and the normal Play path still runs unchanged
  - finishing the game saves the flag, hides the offer, and both "Play free
    demo" and "Back to title" leave the demo in its normal fresh state
  - the guided game never changes a real save or the demo score: seeded
    resonance-streak and resonance-mission-bests keys stay byte for byte the
    same, only the first-game flag is added, and the demo HUD, daily texts,
    end screen and result panel never change
  - phone layouts 390 x 844 and 360 x 640 fit with no sideways scroll

Run:  python3 tools/test_play_first_game.py
Needs: pip install playwright && python3 -m playwright install chromium
"""
from __future__ import annotations

import functools
import http.server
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

GOAL = "Hold Harmony above the threat until the round ends."
FLAG = "resonance-demo-first-game"
TURN_STEPS = [
    ("Step 1 of 4", "Pick a card"),
    ("Step 2 of 4", "Set Harmony"),
    ("Step 3 of 4", "Play a hand"),
    ("Step 4 of 4", "Watch the threat"),
]
SEED_STREAK = '{"lastPlayed":"2026-12-27","current":3,"best":5}'
SEED_BESTS = '{"flash-finish":{"score":7,"turns":6}}'
SEED_SCRIPT = """
try {
  if (!localStorage.getItem('resonance-streak')) {
    localStorage.setItem('resonance-streak', '%s');
    localStorage.setItem('resonance-mission-bests', '%s');
  }
} catch (e) {}
""" % (SEED_STREAK, SEED_BESTS)

STATE_JS = r"""() => {
  const q = (s) => document.querySelector(s);
  const rc = (e) => { if (!e) return null; const b = e.getBoundingClientRect();
    return {t: b.top, b: b.bottom, l: b.left, r: b.right, w: b.width, h: b.height}; };
  const vis = (s) => { const e = typeof s === 'string' ? q(s) : s; if (!e) return false;
    const b = e.getBoundingClientRect(); const c = getComputedStyle(e);
    return !e.hidden && b.width > 0 && b.height > 0 && c.display !== 'none' && c.visibility !== 'hidden'; };
  const ls = {};
  for (let i = 0; i < localStorage.length; i++) { const k = localStorage.key(i); ls[k] = localStorage.getItem(k); }
  const txt = (s) => { const e = q(s); return e ? e.textContent.trim() : ''; };
  const active = document.activeElement;
  const panel = q('#first-game');
  return {
    vw: innerWidth, vh: innerHeight, scrollW: document.documentElement.scrollWidth,
    started: document.documentElement.classList.contains('demo-started'),
    ls: ls,
    focusId: active ? (active.id || active.tagName) : null,
    offer: { vis: vis('#first-game-btn'), hidden: q('#first-game-btn').hidden, text: txt('#first-game-btn'), rect: rc(q('#first-game-btn')) },
    secondOffer: { vis: vis('#second-game-btn'), hidden: q('#second-game-btn').hidden, text: txt('#second-game-btn') },
    play: rc(q('#play-start-btn')), howto: rc(q('#howto-title-btn')),
    actionOrder: [...document.querySelectorAll('.play-hero-actions a, .play-hero-actions button')].map((e) => e.id),
    heroVis: vis(q('.play-hero')),
    panelVis: vis(panel), panel: rc(panel),
    shellVis: vis('#demo-shell'),
    topVis: vis(q('.fg-top')), top: rc(q('.fg-top')),
    goal: { text: txt('#fg-goal'), rect: rc(q('#fg-goal')), vis: vis('#fg-goal') },
    turn: { text: txt('#fg-turn'), rect: rc(q('#fg-turn')), vis: vis(q('#fg-turn')), fs: parseFloat(getComputedStyle(q('#fg-turn')).fontSize) },
    skip: rc(q('#fg-skip')), skipVis: vis('#fg-skip'),
    prompt: { vis: vis(q('#fg-prompt')), rect: rc(q('#fg-prompt')), step: txt('#fg-step'), title: txt('#fg-prompt-title'), text: txt('#fg-prompt-text') },
    harmony: txt('#fg-harmony'), threat: txt('#fg-threat'), note: txt('#fg-note'),
    hand: [...document.querySelectorAll('#fg-hand .fg-card')].map((e) => ({
      name: e.querySelector('.card-name').textContent.trim(), picked: e.classList.contains('is-picked'),
      disabled: e.disabled, rect: rc(e) })),
    handChip: txt('#fg-hand-chip'),
    attuneVis: vis('#fg-attune'), attuneSig: rc(q('#fg-attune-signal')), attuneHar: rc(q('#fg-attune-harmony')),
    attuneHarChosen: q('#fg-attune-harmony').classList.contains('is-chosen'),
    attuneHarDis: q('#fg-attune-harmony').disabled,
    hint: { vis: vis('#fg-hint'), text: txt('#fg-hint') },
    playBtn: { vis: vis('#fg-play-btn'), rect: rc(q('#fg-play-btn')) },
    endBtn: { vis: vis('#fg-end-btn'), rect: rc(q('#fg-end-btn')) },
    log: { vis: vis('#fg-log'), text: q('#fg-log').innerText },
    done: { vis: vis('#fg-done'), text: q('#fg-done').innerText, rect: rc(q('#fg-done')) },
    doneKicker: txt('.fg-done-kicker'), doneTitle: txt('#fg-done-title'), doneText: txt('#fg-done-text'),
    doneDemo: rc(q('#fg-play-demo')), doneBack: rc(q('#fg-back-title')),
    stageVis: vis('#fg-stage'), promptVis: vis('#fg-prompt'),
    endScreenVis: vis('#end-screen'), resultPanelVis: vis('#result-panel'),
    hud: { round: txt('#hud-round'), harmony: txt('#hud-harmony'), dis: txt('#hud-dissonance'),
      signal: q('#hud-signal') ? txt('#hud-signal') : '', roundLabel: txt('#hud-round-label') },
    pickCrew: q('#pick-crew').getAttribute('aria-pressed'), pickSolo: q('#pick-solo').getAttribute('aria-pressed'),
    pickerVis: vis('#family-picker'),
    buyBtnVis: vis('#buy-btn'),
    demoPlayBtnVis: vis('#play-btn'),
    daily: { task: txt('#daily-task'), streak: txt('#daily-streak'), best: txt('#daily-best'),
      status: txt('#daily-status'), resBest: txt('#res-best') },
  };
}"""


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):  # noqa: D401 - keep test output clean
        pass


class FirstGameTest(unittest.TestCase):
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
    def new_page(self, width, height, touch=False, seed=False, reload=False):
        ctx = self.browser.new_context(
            viewport={"width": width, "height": height}, is_mobile=touch, has_touch=touch
        )
        if seed:
            ctx.add_init_script(SEED_SCRIPT)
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

    def state(self, page):
        return page.evaluate(STATE_JS)

    def prompt(self, page):
        return self.state(page)["prompt"]

    def assert_no_side_scroll(self, s, where):
        self.assertLessEqual(
            s["scrollW"], s["vw"], f"{where}: page scrolls sideways ({s['scrollW']} > {s['vw']})"
        )

    def assert_demo_untouched(self, s, where, hud, daily, demo_visible=False):
        self.assertEqual(s["hud"], hud, f"{where}: the demo HUD changed")
        self.assertEqual(s["daily"], daily, f"{where}: the daily mission texts changed")
        self.assertFalse(s["endScreenVis"], f"{where}: the demo end screen showed")
        self.assertFalse(s["resultPanelVis"], f"{where}: the demo result panel showed")
        if not demo_visible:
            self.assertFalse(s["shellVis"], f"{where}: the demo shell should be hidden during First game")

    def run_game(self, page, touch, check=None, pick_index=1):
        """Play the whole guided game. check(state, where) runs at each step."""
        self.press(page, "#first-game-btn", touch)
        page.wait_for_timeout(800)
        s = self.state(page)
        self.assertTrue(s["panelVis"], "First game panel must show")
        if check:
            check(s, "open")
        seq = [(s["prompt"]["step"], s["prompt"]["title"])]
        self.assertEqual(s["prompt"]["title"], "Pick a card")
        # turn 1
        page.tap('#fg-hand .fg-card[data-idx="%d"]' % pick_index)
        page.wait_for_timeout(320)
        s = self.state(page)
        seq.append((s["prompt"]["step"], s["prompt"]["title"]))
        if check:
            check(s, "t1 attune")
        if touch:
            page.tap("#fg-attune-harmony")
        else:
            page.click("#fg-attune-harmony")
        page.wait_for_timeout(320)
        s = self.state(page)
        seq.append((s["prompt"]["step"], s["prompt"]["title"]))
        if check:
            check(s, "t1 play")
        self.press(page, "#fg-play-btn", touch)
        page.wait_for_timeout(420)
        s = self.state(page)
        seq.append((s["prompt"]["step"], s["prompt"]["title"]))
        if check:
            check(s, "t1 watch")
        self.press(page, "#fg-end-btn", touch)
        page.wait_for_timeout(480)
        s = self.state(page)
        seq.append((s["prompt"]["step"], s["prompt"]["title"]))
        if check:
            check(s, "t2 pick")
        # turn 2
        page.tap('#fg-hand .fg-card[data-idx="0"]')
        page.wait_for_timeout(320)
        s = self.state(page)
        seq.append((s["prompt"]["step"], s["prompt"]["title"]))
        if check:
            check(s, "t2 attune")
        self.press(page, "#fg-attune-harmony", touch)
        page.wait_for_timeout(320)
        s = self.state(page)
        seq.append((s["prompt"]["step"], s["prompt"]["title"]))
        if check:
            check(s, "t2 play")
        self.press(page, "#fg-play-btn", touch)
        page.wait_for_timeout(420)
        s = self.state(page)
        seq.append((s["prompt"]["step"], s["prompt"]["title"]))
        if check:
            check(s, "t2 watch")
        self.press(page, "#fg-end-btn", touch)
        page.wait_for_timeout(480)
        s = self.state(page)
        if check:
            check(s, "done")
        return seq, s

    # ------------------------------------------------------------ tests
    def test_offer_shows_on_fresh_visit_next_to_play(self):
        for width, height, touch in ((390, 844, True), (360, 640, True), (1280, 720, False)):
            with self.subTest(size=f"{width}x{height}"):
                page, errors = self.new_page(width, height, touch=touch)
                s = self.state(page)
                self.assertNotIn(FLAG, s["ls"], "fresh visit must not have the first-game flag yet")
                self.assertTrue(s["offer"]["vis"], "First game button must show on a fresh visit")
                self.assertEqual(s["offer"]["text"], "First game")
                self.assertFalse(s["offer"]["hidden"])
                self.assertEqual(
                    s["actionOrder"],
                    ["play-start-btn", "first-game-btn", "second-game-btn", "howto-title-btn"],
                    "First game must sit next to Play, before How to play",
                )
                self.assertTrue(
                    s["secondOffer"]["hidden"],
                    "Second game must stay locked before First game is done",
                )
                self.assertFalse(s["secondOffer"]["vis"])
                btn, play, howto = s["offer"]["rect"], s["play"], s["howto"]
                self.assertGreaterEqual(btn["h"], 44, "First game button too small to tap")
                self.assertEqual(btn["t"], howto["t"], "First game and How to play should share a row")
                self.assertGreaterEqual(btn["l"], -0.5)
                self.assertLessEqual(btn["r"], width + 0.5)
                self.assertLessEqual(btn["b"], height + 0.5, "First game button must be on screen")
                if width > 640:
                    # Desktop: one row with Play, right beside it.
                    self.assertLess(btn["t"], play["b"], "First game should be on the Play row on desktop")
                    self.assertGreater(btn["b"], play["t"])
                    self.assertGreaterEqual(btn["l"], play["r"] - 0.5)
                    self.assertLessEqual(btn["l"] - play["r"], 24, "First game should sit close to Play")
                else:
                    # Phone: directly below Play, in the same action block.
                    self.assertGreaterEqual(btn["t"], play["b"] - 0.5)
                    self.assertLessEqual(btn["t"] - play["b"], 16, "First game should sit right below Play")
                    self.assertGreaterEqual(howto["l"], btn["r"] - 0.5, "buttons must not overlap")
                    self.assertLessEqual(howto["r"], width + 0.5)
                    self.assertLessEqual(howto["b"], height + 0.5)
                self.assert_no_side_scroll(s, "title")
                self.assertFalse(s["panelVis"], "First game panel must start hidden")
                self.assertTrue(s["shellVis"], "the normal demo shell is unchanged on the title screen")
                self.assertTrue(s["heroVis"])
                self.assertFalse(s["endScreenVis"])
                self.assertEqual(errors, [])
                # Tapping How to play still opens the rules panel from the title.
                page.tap("#howto-title-btn") if touch else page.click("#howto-title-btn")
                page.wait_for_timeout(300)
                self.assertTrue(
                    page.evaluate("() => !document.getElementById('howto-overlay').hidden"),
                    "How to play must still open from the title screen",
                )
                page.tap("#howto-close") if touch else page.click("#howto-close")
                page.wait_for_timeout(250)
                self.assertEqual(
                    self.state(page)["focusId"], "howto-title-btn", "focus must return to How to play"
                )

    def test_prompt_order_turn_counter_and_goal(self):
        for width, height in ((390, 844), (360, 640)):
            with self.subTest(size=f"{width}x{height}"):
                page, errors = self.new_page(width, height, touch=True)
                page.tap("#first-game-btn")
                page.wait_for_timeout(800)
                s = self.state(page)
                self.assertTrue(s["panelVis"])
                self.assertFalse(s["shellVis"], "the normal demo shell hides during First game")
                self.assertTrue(s["started"])
                # Top of the game: tiny turn counter and the one-line goal.
                self.assertTrue(s["topVis"])
                self.assertTrue(s["goal"]["vis"])
                self.assertEqual(s["goal"]["text"], GOAL)
                self.assertEqual(s["turn"]["text"], "Turn 1 of 2")
                self.assertTrue(s["turn"]["vis"])
                self.assertLessEqual(s["turn"]["fs"], 12, "turn counter must stay tiny")
                self.assertLess(s["goal"]["rect"]["t"], s["prompt"]["rect"]["t"], "goal line sits above the prompt")
                self.assertGreater(s["goal"]["rect"]["t"], s["top"]["t"])
                self.assertLessEqual(s["goal"]["rect"]["t"] - s["top"]["t"], 110, "goal line sits at the top")
                self.assertGreater(s["turn"]["rect"]["t"], s["top"]["t"] - 0.5)
                self.assertLessEqual(s["turn"]["rect"]["b"], s["goal"]["rect"]["t"] + 0.5)
                self.assertTrue(s["skipVis"], "Skip must show during First game")
                self.assertGreaterEqual(s["skip"]["h"], 44, "Skip too small to tap")
                self.assert_no_side_scroll(s, "open")
                self.assertEqual(s["prompt"]["step"], "Step 1 of 4")
                self.assertEqual(s["prompt"]["title"], "Pick a card")
                self.assertIn("Tune", s["prompt"]["text"])
                self.assertEqual([c["name"] for c in s["hand"]], ["Pulse", "Tune"])
                self.assertEqual((s["harmony"], s["threat"]), ("0", "0"))

                seq = [("Step 1 of 4", "Pick a card")]
                # Step 1: pick Tune (index 1). Pulse stays dimmed and disabled.
                page.tap('#fg-hand .fg-card[data-idx="1"]')
                page.wait_for_timeout(320)
                s = self.state(page)
                seq.append((s["prompt"]["step"], s["prompt"]["title"]))
                self.assertEqual(s["prompt"]["title"], "Set Harmony")
                self.assertTrue(s["prompt"]["vis"])
                self.assertEqual(s["handChip"], "Picked: Tune")
                self.assertTrue(s["hand"][1]["picked"])
                self.assertTrue(all(c["disabled"] for c in s["hand"]), "hand is locked after the pick")
                self.assertTrue(s["attuneVis"])
                self.assertFalse(s["playBtn"]["vis"])
                self.assertFalse(s["endBtn"]["vis"])
                self.assert_no_side_scroll(s, "attune")
                # Step 2: a wrong Attune tap only nudges. No Dissonance, no skip.
                page.tap("#fg-attune-signal")
                page.wait_for_timeout(350)
                s = self.state(page)
                self.assertEqual(s["prompt"]["title"], "Set Harmony", "wrong Attune must not advance")
                self.assertEqual((s["harmony"], s["threat"]), ("0", "0"), "wrong Attune must not add Dissonance")
                self.assertTrue(s["hint"]["vis"], "wrong Attune must show a hint")
                self.assertIn("Attune Harmony", s["hint"]["text"])
                self.assertFalse(s["attuneHarDis"], "Attune Harmony must still be tappable")
                self.assertTrue(s["attuneVis"])
                page.tap("#fg-attune-harmony")
                page.wait_for_timeout(320)
                s = self.state(page)
                seq.append((s["prompt"]["step"], s["prompt"]["title"]))
                self.assertEqual(s["prompt"]["title"], "Play a hand")
                self.assertTrue(s["playBtn"]["vis"], "Play hand button must show at step 3")
                self.assertGreaterEqual(s["playBtn"]["rect"]["h"], 44)
                self.assertFalse(s["attuneVis"], "Attune hides once Harmony is set")
                self.assertFalse(s["hint"]["vis"])
                self.assert_no_side_scroll(s, "play")
                # Step 3: Play hand resolves with real rules and shows the log.
                page.tap("#fg-play-btn")
                page.wait_for_timeout(450)
                s = self.state(page)
                seq.append((s["prompt"]["step"], s["prompt"]["title"]))
                self.assertEqual(s["prompt"]["title"], "Watch the threat")
                self.assertEqual((s["harmony"], s["threat"]), ("2", "0"))
                self.assertTrue(s["log"]["vis"], "hand log must show after Play hand")
                self.assertIn("Attune +1 Harmony", s["log"]["text"])
                self.assertIn("Afterburner +1 Signal", s["log"]["text"])
                self.assertTrue(s["endBtn"]["vis"], "End round button must show at step 4")
                self.assertGreaterEqual(s["endBtn"]["rect"]["h"], 44)
                self.assertFalse(s["playBtn"]["vis"])
                self.assert_no_side_scroll(s, "watch")
                # Step 4: End round moves the threat and starts turn 2.
                page.tap("#fg-end-btn")
                page.wait_for_timeout(500)
                s = self.state(page)
                seq.append((s["prompt"]["step"], s["prompt"]["title"]))
                self.assertEqual(s["turn"]["text"], "Turn 2 of 2")
                self.assertEqual((s["harmony"], s["threat"]), ("2", "1"))
                self.assertEqual(s["note"], "Round 1 held: Harmony 2 is above the threat 1.")
                self.assertEqual([c["name"] for c in s["hand"]], ["Tune", "Tune"])
                self.assertFalse(s["log"]["vis"], "the old hand log clears for turn 2")
                self.assertTrue(s["prompt"]["vis"])
                self.assertFalse(s["done"]["vis"])
                self.assert_no_side_scroll(s, "turn 2")
                # Turn 2: same four prompts.
                page.tap('#fg-hand .fg-card[data-idx="0"]')
                page.wait_for_timeout(320)
                s = self.state(page)
                seq.append((s["prompt"]["step"], s["prompt"]["title"]))
                self.assertEqual(s["prompt"]["title"], "Set Harmony")
                page.tap("#fg-attune-harmony")
                page.wait_for_timeout(320)
                s = self.state(page)
                seq.append((s["prompt"]["step"], s["prompt"]["title"]))
                self.assertEqual(s["prompt"]["title"], "Play a hand")
                page.tap("#fg-play-btn")
                page.wait_for_timeout(450)
                s = self.state(page)
                seq.append((s["prompt"]["step"], s["prompt"]["title"]))
                self.assertEqual(s["prompt"]["title"], "Watch the threat")
                self.assertEqual((s["harmony"], s["threat"]), ("6", "1"))
                self.assertIn("Resonance +1 Harmony", s["log"]["text"])
                self.assertIn("Attune +1 Harmony", s["log"]["text"])
                page.tap("#fg-end-btn")
                page.wait_for_timeout(550)
                s = self.state(page)
                # Done summary.
                self.assertTrue(s["done"]["vis"], "First game summary must show")
                self.assertFalse(s["promptVis"], "prompt hides on the summary")
                self.assertFalse(s["stageVis"], "stage hides on the summary")
                self.assertEqual(s["doneKicker"], "First game complete")
                self.assertEqual(s["doneTitle"], "You held Harmony above the threat.")
                self.assertEqual(s["doneText"], "Harmony 6, Dissonance 2, after 2 turns.")
                self.assertIn("Play free demo", s["done"]["text"])
                self.assertIn("Back to title", s["done"]["text"])
                for key in ("doneDemo", "doneBack"):
                    r = s[key]
                    self.assertGreaterEqual(r["h"], 44, f"{key} too small to tap")
                    self.assertGreaterEqual(r["t"], -0.5)
                    self.assertLessEqual(r["b"], height + 0.5, f"{key} cut off")
                    self.assertGreaterEqual(r["l"], -0.5)
                    self.assertLessEqual(r["r"], width + 0.5)
                self.assert_no_side_scroll(s, "done")
                self.assertEqual(
                    seq, TURN_STEPS + TURN_STEPS, "prompt order must be pick, Harmony, hand, threat, twice"
                )
                self.assertEqual(s["ls"].get(FLAG), "done", "finishing First game saves the flag")
                self.assertFalse(s["endScreenVis"], "First game must never show the demo end screen")
                self.assertFalse(s["resultPanelVis"], "First game must never show the demo result panel")
                self.assertEqual(s["hud"], {"round": "1", "harmony": "0", "dis": "0", "signal": "0", "roundLabel": "Round"})
                self.assertEqual(errors, [])

    def test_skip_hides_offer_for_good(self):
        page, errors = self.new_page(390, 844, touch=True)
        s = self.state(page)
        self.assertTrue(s["offer"]["vis"])
        page.tap("#first-game-btn")
        page.wait_for_timeout(700)
        self.assertTrue(self.state(page)["panelVis"])
        page.tap("#fg-skip")
        page.wait_for_timeout(700)
        s = self.state(page)
        self.assertTrue(s["heroVis"], "Skip returns to the title screen")
        self.assertFalse(s["started"])
        self.assertFalse(s["panelVis"], "Skip closes First game")
        self.assertTrue(s["shellVis"], "the normal demo shell is back")
        self.assertFalse(s["offer"]["vis"], "Skip hides the First game offer")
        self.assertTrue(s["offer"]["hidden"])
        self.assertEqual(s["ls"].get(FLAG), "done", "Skip saves the flag")
        self.assertEqual(sorted(s["ls"].keys()), [FLAG], "Skip must only write the first-game flag")
        self.assertEqual(s["focusId"], "play-start-btn", "focus returns to Play")
        self.assertTrue(s["play"]["t"] >= 0 and s["play"]["b"] <= 844)
        self.assertFalse(s["endScreenVis"])
        self.assert_no_side_scroll(s, "after skip")
        # Reload: the offer stays hidden, the flag stays saved, Play still works.
        page.reload(wait_until="load")
        page.wait_for_selector('html[data-demo-ready="1"]', timeout=15000)
        page.wait_for_timeout(800)
        s = self.state(page)
        self.assertFalse(s["offer"]["vis"], "offer must stay hidden after reload")
        self.assertTrue(s["offer"]["hidden"])
        self.assertEqual(s["ls"].get(FLAG), "done")
        self.assertTrue(s["heroVis"])
        # Normal Play path after Skip: picker, round 1, Attune, play hand.
        page.tap("#play-start-btn")
        page.wait_for_timeout(1100)
        s = self.state(page)
        self.assertTrue(s["started"])
        self.assertFalse(s["panelVis"], "First game must stay closed on the normal Play path")
        self.assertTrue(s["shellVis"])
        self.assertEqual(s["hud"]["round"], "1")
        self.assertEqual((s["hud"]["harmony"], s["hud"]["dis"]), ("0", "0"))
        self.assertEqual((s["pickCrew"], s["pickSolo"]), ("true", "true"))
        self.assertFalse(s["endScreenVis"])
        page.tap("#attune-signal")
        page.wait_for_timeout(500)
        self.assertTrue(self.state(page)["demoPlayBtnVis"], "round 1 Attune Signal advances the demo")
        page.tap("#play-btn")
        page.wait_for_timeout(800)
        s = self.state(page)
        self.assertEqual(s["hud"]["round"], "1")
        self.assertEqual(s["hud"]["dis"], "0")
        self.assertGreater(int(s["hud"]["harmony"]), 0, "round 1 hand adds Harmony")
        self.assertTrue(s["buyBtnVis"], "normal demo continues to Buy and end round")
        self.assertNotIn("first-game-open", page.evaluate("() => document.documentElement.className"))
        self.assertEqual(errors, [])
        # A fresh context (a fresh visit on another device) offers it again.
        page2, errors2 = self.new_page(390, 844, touch=True)
        s2 = self.state(page2)
        self.assertTrue(s2["offer"]["vis"], "a fresh visit must offer First game again")
        self.assertNotIn(FLAG, s2["ls"])
        self.assertEqual(errors2, [])

    def test_finish_actions_open_normal_demo_and_title(self):
        # Play free demo from the summary opens the normal demo at round 1, fresh.
        page, errors = self.new_page(390, 844, touch=True)
        seq, s = self.run_game(page, True)
        page.tap("#fg-play-demo")
        page.wait_for_timeout(1200)
        s = self.state(page)
        self.assertTrue(s["started"])
        self.assertFalse(s["panelVis"], "First game closes on Play free demo")
        self.assertTrue(s["shellVis"], "the normal demo shell shows")
        self.assertTrue(s["pickerVis"], "the normal demo starts at the crew and player pickers")
        self.assertEqual(s["hud"], {"round": "1", "harmony": "0", "dis": "0", "signal": "0", "roundLabel": "Round"})
        self.assertEqual((s["pickCrew"], s["pickSolo"]), ("true", "true"))
        self.assertFalse(s["endScreenVis"])
        self.assertFalse(s["resultPanelVis"])
        self.assertEqual(s["ls"].get(FLAG), "done")
        self.assertEqual(sorted(s["ls"].keys()), [FLAG], "First game writes only its own flag")
        self.assertNotIn("first-game-open", page.evaluate("() => document.documentElement.className"))
        self.assert_no_side_scroll(s, "after Play free demo")
        # The normal round 1 runs from the untouched demo state.
        page.tap("#attune-signal")
        page.wait_for_timeout(500)
        self.assertTrue(self.state(page)["demoPlayBtnVis"], "round 1 Attune Signal advances the demo")
        page.tap("#play-btn")
        page.wait_for_timeout(900)
        s = self.state(page)
        self.assertEqual(s["hud"]["round"], "1")
        self.assertEqual(s["hud"]["dis"], "0")
        self.assertGreater(int(s["hud"]["harmony"]), 0, "round 1 hand adds Harmony")
        self.assertTrue(s["buyBtnVis"], "normal demo continues to Buy and end round")
        self.assertFalse(s["panelVis"])
        self.assertFalse(s["endScreenVis"])
        self.assertEqual(errors, [])
        # Reload: returning visitor has no First game offer.
        page.reload(wait_until="load")
        page.wait_for_selector('html[data-demo-ready="1"]', timeout=15000)
        page.wait_for_timeout(800)
        s = self.state(page)
        self.assertTrue(s["offer"]["hidden"], "offer stays hidden after finishing First game")
        self.assertFalse(s["offer"]["vis"])
        self.assertEqual(sorted(s["ls"].keys()), [FLAG])

        # Back to title from the summary returns to the title with no offer.
        page3, errors3 = self.new_page(390, 844, touch=True)
        self.run_game(page3, True)
        page3.tap("#fg-back-title")
        page3.wait_for_timeout(700)
        s = self.state(page3)
        self.assertFalse(s["started"], "Back to title must show the title screen")
        self.assertTrue(s["heroVis"])
        self.assertFalse(s["panelVis"])
        self.assertTrue(s["shellVis"])
        self.assertTrue(s["offer"]["hidden"])
        self.assertFalse(s["offer"]["vis"])
        self.assertEqual(s["focusId"], "play-start-btn")
        self.assertFalse(s["endScreenVis"])
        self.assertEqual(sorted(s["ls"].keys()), [FLAG])
        self.assertEqual(errors3, [])

    def test_first_game_never_changes_real_save_or_score(self):
        page, errors = self.new_page(390, 844, touch=True, seed=True)
        before = self.state(page)
        self.assertEqual(before["ls"].get("resonance-streak"), SEED_STREAK)
        self.assertEqual(before["ls"].get("resonance-mission-bests"), SEED_BESTS)
        self.assertEqual(sorted(before["ls"].keys()), ["resonance-mission-bests", "resonance-streak"])
        hud, daily = before["hud"], before["daily"]

        def check(s, where):
            self.assert_demo_untouched(s, where, hud, daily)
            self.assertEqual(s["ls"].get("resonance-streak"), SEED_STREAK, f"{where}: resonance-streak changed")
            self.assertEqual(s["ls"].get("resonance-mission-bests"), SEED_BESTS, f"{where}: mission bests changed")
            self.assertEqual(s["ls"].get("resonance-mission-bests"), SEED_BESTS, f"{where}: mission bests changed")
            extra = sorted(k for k in s["ls"] if k not in ("resonance-streak", "resonance-mission-bests"))
            self.assertEqual(extra, [FLAG], f"{where}: unexpected storage keys {extra}")

        seq, s = self.run_game(page, True, check=check)
        self.assertEqual(seq, TURN_STEPS + TURN_STEPS)
        self.assertTrue(s["done"]["vis"])
        check(s, "done")
        self.assert_demo_untouched(s, "done", hud, daily)
        self.assertEqual(sorted(s["ls"].keys()), ["resonance-demo-first-game", "resonance-mission-bests", "resonance-streak"])
        self.assertEqual(s["ls"]["resonance-streak"], SEED_STREAK)
        self.assertEqual(s["ls"]["resonance-mission-bests"], SEED_BESTS)
        self.assertEqual(s["ls"][FLAG], "done")
        # The demo is still on its untouched fresh state: same HUD, pickers, daily texts.
        after = self.state(page)
        self.assertEqual(after["hud"], hud)
        self.assertEqual(after["daily"], daily)
        self.assertEqual((after["pickCrew"], after["pickSolo"]), ("true", "true"))
        self.assertFalse(after["endScreenVis"])
        self.assertFalse(after["resultPanelVis"])
        # Back to title keeps the seeded save exactly the same.
        page.tap("#fg-back-title")
        page.wait_for_timeout(700)
        after = self.state(page)
        self.assertEqual(after["ls"].get("resonance-streak"), SEED_STREAK)
        self.assertEqual(after["ls"].get("resonance-mission-bests"), SEED_BESTS)
        self.assertEqual(sorted(after["ls"].keys()), ["resonance-demo-first-game", "resonance-mission-bests", "resonance-streak"])
        self.assertEqual(after["daily"], daily)
        self.assertEqual(after["hud"], hud)
        # Reload: the seeded save is read back and shown unchanged, no offer.
        page.reload(wait_until="load")
        page.wait_for_selector('html[data-demo-ready="1"]', timeout=15000)
        page.wait_for_timeout(900)
        s = self.state(page)
        self.assertEqual(s["ls"].get("resonance-streak"), SEED_STREAK)
        self.assertEqual(s["ls"].get("resonance-mission-bests"), SEED_BESTS)
        self.assertEqual(sorted(s["ls"].keys()), ["resonance-demo-first-game", "resonance-mission-bests", "resonance-streak"])
        self.assertEqual(s["daily"], daily, "daily texts must be the same after reload")
        self.assertTrue(s["offer"]["hidden"])
        self.assertFalse(s["endScreenVis"])
        self.assertEqual(errors, [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
