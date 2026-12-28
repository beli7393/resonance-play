#!/usr/bin/env python3
"""Browser tests for the guided Second game and the full game panel in play.html.

Checks:
  - Second game is locked until First game is done: on a fresh visit only
    "First game" is offered. With the First game flag set, "Second game" shows
    on the title screen next to "How to play" (and "First game" stays hidden).
  - Second game runs one fixed three-turn encounter: a mission card
    ("Signal Finish") explains that a mission adds one extra goal, prompts go
    Pick a card -> Set Harmony/Set Signal -> Play a hand -> Watch the threat,
    turn 3 needs Attune Signal, and a wrong Attune tap only nudges.
  - The summary keeps the same style: "Second game complete", a score line
    (Harmony 11, Dissonance 3, after 3 turns), the mission result line, and
    "Play free demo" plus "Back to title".
  - After the last guided game the "What the full game has" panel shows the
    mission count, 4 player co-op and the card count. Its one link button
    reads from PAYMENT_URL: hidden while PAYMENT_URL is empty (the panel still
    shows), visible with that href when PAYMENT_URL is set.
  - Once-only flags: First game and Second game each save their own flag,
    both offers stay hidden after reload, and Play free demo still works.
  - Guided games never change a real save or score: seeded resonance-streak and
    resonance-mission-bests keys stay byte for byte the same, only the guided
    game flags are added, and the demo HUD, daily texts, end screen and result
    panel never change.
  - Phone layouts 390 x 844 and 360 x 640 fit with no sideways scroll.

Run:  python3 tools/test_play_second_game.py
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

FIRST_FLAG = "resonance-demo-first-game"
SECOND_FLAG = "resonance-demo-second-game"
GOAL = "Hold Harmony above the threat until the round ends."
MISSION_NAME = "Signal Finish"
MISSION_RULE = "A mission adds one extra goal to the run. Meet it to complete the mission."
MISSION_OBJECTIVE = "Objective: Choose Attune Signal on the final turn, then hold Harmony above the threat."
MISSION_MET = "Mission complete: you chose Attune Signal on the final turn."
SEED_FIRST = "try { localStorage.setItem('resonance-demo-first-game', 'done'); } catch (e) {}"
SEED_SECOND = "try { localStorage.setItem('resonance-demo-second-game', 'done'); } catch (e) {}"
SEED_STREAK = '{"lastPlayed":"2026-12-27","current":3,"best":5}'
SEED_BESTS = '{"flash-finish":{"score":7,"turns":6}}'
SEED_SAVE = """
try {
  localStorage.setItem('resonance-demo-first-game', 'done');
  localStorage.setItem('resonance-streak', '%s');
  localStorage.setItem('resonance-mission-bests', '%s');
} catch (e) {}
""" % (SEED_STREAK, SEED_BESTS)
TURN_STEPS = [
    ("Step 1 of 4", "Pick a card"),
    ("Step 2 of 4", "Set Harmony"),
    ("Step 3 of 4", "Play a hand"),
    ("Step 4 of 4", "Watch the threat"),
]
FINAL_ATTUNE = ("Step 2 of 4", "Set Signal")
PAY_URL = "https://example.com/resonance-full"
PANEL_FACTS = (
    "What the full game has",
    "9 missions",
    "6 mission cards and 3 solo missions",
    "4 player co-op",
    "1 to 4 players at one table",
    "150 card faces",
    "90 base, 30 Deep Sky and 30 Aurora Wake",
)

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
  const link = q('#fg-full-link');
  return {
    vw: innerWidth, vh: innerHeight, scrollW: document.documentElement.scrollWidth, scrollY: window.scrollY,
    started: document.documentElement.classList.contains('demo-started'),
    ls: ls,
    focusId: active ? (active.id || active.tagName) : null,
    firstOffer: { vis: vis('#first-game-btn'), hidden: q('#first-game-btn').hidden, text: txt('#first-game-btn'), rect: rc(q('#first-game-btn')) },
    secondOffer: { vis: vis('#second-game-btn'), hidden: q('#second-game-btn').hidden, text: txt('#second-game-btn'), rect: rc(q('#second-game-btn')) },
    play: rc(q('#play-start-btn')), howto: rc(q('#howto-title-btn')),
    actionOrder: [...document.querySelectorAll('.play-hero-actions a, .play-hero-actions button')].map((e) => e.id),
    heroVis: vis(q('.play-hero')),
    panelVis: vis(panel), panel: rc(panel),
    shellVis: vis('#demo-shell'),
    topVis: vis(q('.fg-top')), top: rc(q('.fg-top')),
    kicker: txt('#fg-title'), goal: txt('#fg-goal'), turn: txt('#fg-turn'),
    skipVis: vis('#fg-skip'), skip: rc(q('#fg-skip')),
    mission: { vis: vis('#fg-mission'), rect: rc(q('#fg-mission')), text: q('#fg-mission').innerText, name: txt('#fg-mission-name'), rule: txt('#fg-mission-rule'), obj: txt('#fg-mission-obj') },
    harmony: txt('#fg-harmony'), threat: txt('#fg-threat'), note: txt('#fg-note'),
    prompt: { vis: vis(q('#fg-prompt')), rect: rc(q('#fg-prompt')), step: txt('#fg-step'), title: txt('#fg-prompt-title'), text: txt('#fg-prompt-text') },
    hand: [...document.querySelectorAll('#fg-hand .fg-card')].map((e) => ({
      name: e.querySelector('.card-name').textContent.trim(), picked: e.classList.contains('is-picked'),
      disabled: e.disabled, rect: rc(e) })),
    handChip: txt('#fg-hand-chip'),
    attuneVis: vis('#fg-attune'),
    attuneSig: rc(q('#fg-attune-signal')), attuneHar: rc(q('#fg-attune-harmony')),
    attuneSigDis: q('#fg-attune-signal').disabled, attuneHarDis: q('#fg-attune-harmony').disabled,
    attuneSigChosen: q('#fg-attune-signal').classList.contains('is-chosen'),
    attuneHarChosen: q('#fg-attune-harmony').classList.contains('is-chosen'),
    hint: { vis: vis('#fg-hint'), text: txt('#fg-hint') },
    playBtn: { vis: vis('#fg-play-btn'), rect: rc(q('#fg-play-btn')) },
    endBtn: { vis: vis('#fg-end-btn'), rect: rc(q('#fg-end-btn')) },
    log: { vis: vis('#fg-log'), text: q('#fg-log').innerText },
    done: { vis: vis('#fg-done'), text: q('#fg-done').innerText, rect: rc(q('#fg-done')) },
    doneKicker: txt('#fg-done-kicker'), doneTitle: txt('#fg-done-title'), doneText: txt('#fg-done-text'), doneNext: txt('#fg-done-next'),
    doneNextBtn: { vis: vis('#fg-next-game'), hidden: q('#fg-next-game').hidden, rect: rc(q('#fg-next-game')) },
    doneDemo: { vis: vis('#fg-play-demo'), rect: rc(q('#fg-play-demo')) },
    doneBack: { vis: vis('#fg-back-title'), rect: rc(q('#fg-back-title')) },
    full: { vis: vis('#fg-full'), hidden: q('#fg-full').hidden, rect: rc(q('#fg-full')), text: q('#fg-full').innerText, title: txt('#fg-full-title'),
      link: { vis: vis(link), hidden: link.hidden, href: link.getAttribute('href'), target: link.getAttribute('target'),
        rel: link.getAttribute('rel'), text: txt('#fg-full-link'), rect: rc(link) } },
    stageVis: vis('#fg-stage'), promptVis: vis('#fg-prompt'),
    endScreenVis: vis('#end-screen'), resultPanelVis: vis('#result-panel'),
    hud: { round: txt('#hud-round'), harmony: txt('#hud-harmony'), dis: txt('#hud-dissonance'),
      signal: q('#hud-signal') ? txt('#hud-signal') : '', roundLabel: txt('#hud-round-label') },
    pickCrew: q('#pick-crew').getAttribute('aria-pressed'), pickSolo: q('#pick-solo').getAttribute('aria-pressed'),
    pickerVis: vis('#family-picker'), buyBtnVis: vis('#buy-btn'), demoPlayBtnVis: vis('#play-btn'),
    daily: { task: txt('#daily-task'), streak: txt('#daily-streak'), best: txt('#daily-best'),
      status: txt('#daily-status'), resBest: txt('#res-best') },
  };
}"""


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):  # noqa: D401 - keep test output clean
        pass


class SecondGameTest(unittest.TestCase):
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
    def new_page(self, width, height, touch=False, seed=None, payment=None):
        ctx = self.browser.new_context(
            viewport={"width": width, "height": height}, is_mobile=touch, has_touch=touch
        )
        if seed:
            ctx.add_init_script(seed)
        page = ctx.new_page()
        page.set_default_timeout(20000)
        if payment is not None:
            body = 'var PAYMENT_URL = "%s";\n' % payment
            page.route(
                "**/payment-config.js",
                lambda route: route.fulfill(
                    status=200, content_type="application/javascript", body=body
                ),
            )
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

    def assert_no_side_scroll(self, s, where):
        self.assertLessEqual(
            s["scrollW"], s["vw"], f"{where}: page scrolls sideways ({s['scrollW']} > {s['vw']})"
        )

    def assert_inside_width(self, rect, width, where):
        self.assertGreaterEqual(rect["l"], -0.5, f"{where}: cut off on the left")
        self.assertLessEqual(rect["r"], width + 0.5, f"{where}: cut off on the right")

    def assert_demo_untouched(self, s, where, hud, daily, demo_visible=False):
        self.assertEqual(s["hud"], hud, f"{where}: the demo HUD changed")
        self.assertEqual(s["daily"], daily, f"{where}: the daily mission texts changed")
        self.assertFalse(s["endScreenVis"], f"{where}: the demo end screen showed")
        self.assertFalse(s["resultPanelVis"], f"{where}: the demo result panel showed")
        if not demo_visible:
            self.assertFalse(s["shellVis"], f"{where}: the demo shell should be hidden during Second game")

    def open_second(self, page, touch):
        self.press(page, "#second-game-btn", touch)
        page.wait_for_timeout(800)
        s = self.state(page)
        self.assertTrue(s["panelVis"], "Second game panel must show")
        return s

    def run_second_game(self, page, touch, check=None, picks=(1, 1, 1), nudge=True):
        """Play the whole three-turn guided game. check(state, where) runs at each step."""
        s = self.open_second(page, touch)
        if check:
            check(s, "open")
        seq = [(s["prompt"]["step"], s["prompt"]["title"])]
        self.assertEqual(s["prompt"]["title"], "Pick a card")
        expected_hands = (["Pulse", "Tune"], ["Pulse", "Tune", "Tune"], ["Pulse", "Slingshot", "Tune", "Tune"])
        for turn in range(3):
            hand = expected_hands[turn]
            self.assertEqual([c["name"] for c in s["hand"]], hand, f"turn {turn + 1} hand")
            page.tap('#fg-hand .fg-card[data-idx="%d"]' % picks[turn])
            page.wait_for_timeout(320)
            s = self.state(page)
            seq.append((s["prompt"]["step"], s["prompt"]["title"]))
            if check:
                check(s, f"t{turn + 1} attune")
            if nudge:
                wrong = "#fg-attune-signal" if turn < 2 else "#fg-attune-harmony"
                self.press(page, wrong, touch)
                page.wait_for_timeout(300)
                s = self.state(page)
                if check:
                    check(s, f"t{turn + 1} nudge")
            right = "#fg-attune-harmony" if turn < 2 else "#fg-attune-signal"
            self.press(page, right, touch)
            page.wait_for_timeout(320)
            s = self.state(page)
            seq.append((s["prompt"]["step"], s["prompt"]["title"]))
            if check:
                check(s, f"t{turn + 1} play")
            self.press(page, "#fg-play-btn", touch)
            page.wait_for_timeout(450)
            s = self.state(page)
            seq.append((s["prompt"]["step"], s["prompt"]["title"]))
            if check:
                check(s, f"t{turn + 1} watch")
            self.press(page, "#fg-end-btn", touch)
            page.wait_for_timeout(520)
            s = self.state(page)
            if turn < 2:
                seq.append((s["prompt"]["step"], s["prompt"]["title"]))
                if check:
                    check(s, f"t{turn + 2} pick")
            elif check:
                check(s, "done")
        return seq, s

    def finish_first_game(self, page, touch):
        """Play the whole two-turn First game and stop on its summary."""
        self.press(page, "#first-game-btn", touch)
        page.wait_for_timeout(800)
        for turn, pick in ((0, 1), (1, 0)):
            page.tap('#fg-hand .fg-card[data-idx="%d"]' % pick)
            page.wait_for_timeout(300)
            self.press(page, "#fg-attune-harmony", touch)
            page.wait_for_timeout(300)
            self.press(page, "#fg-play-btn", touch)
            page.wait_for_timeout(420)
            self.press(page, "#fg-end-btn", touch)
            page.wait_for_timeout(520)
        s = self.state(page)
        self.assertTrue(s["done"]["vis"], "First game summary must show")
        return s

    # ------------------------------------------------------------ tests
    def test_second_game_locked_until_first_game_done(self):
        for width, height, touch in ((390, 844, True), (360, 640, True), (1280, 720, False)):
            with self.subTest(size=f"{width}x{height}", state="fresh"):
                page, errors = self.new_page(width, height, touch=touch)
                s = self.state(page)
                self.assertTrue(s["firstOffer"]["vis"], "fresh visit offers First game")
                self.assertTrue(s["secondOffer"]["hidden"], "Second game must be locked on a fresh visit")
                self.assertFalse(s["secondOffer"]["vis"], "Second game must not show on a fresh visit")
                self.assertFalse(s["panelVis"])
                self.assert_no_side_scroll(s, "fresh title")
                self.assertEqual(errors, [])
            with self.subTest(size=f"{width}x{height}", state="second flag only"):
                page, errors = self.new_page(width, height, touch=touch, seed=SEED_SECOND)
                s = self.state(page)
                self.assertTrue(s["firstOffer"]["vis"], "First game is still offered")
                self.assertFalse(
                    s["secondOffer"]["vis"],
                    "Second game must stay locked when only its own flag is set",
                )
                self.assertTrue(s["secondOffer"]["hidden"])
                self.assertEqual(errors, [])
            with self.subTest(size=f"{width}x{height}", state="first flag done"):
                page, errors = self.new_page(width, height, touch=touch, seed=SEED_FIRST)
                s = self.state(page)
                self.assertFalse(s["firstOffer"]["vis"], "First game offer stays hidden")
                self.assertTrue(s["firstOffer"]["hidden"])
                self.assertTrue(s["secondOffer"]["vis"], "Second game unlocks after First game is done")
                self.assertFalse(s["secondOffer"]["hidden"])
                self.assertEqual(s["secondOffer"]["text"], "Second game")
                self.assertEqual(
                    s["actionOrder"],
                    ["play-start-btn", "first-game-btn", "second-game-btn", "howto-title-btn"],
                )
                btn, howto, play = s["secondOffer"]["rect"], s["howto"], s["play"]
                self.assertGreaterEqual(btn["h"], 44, "Second game button too small to tap")
                self.assert_inside_width(btn, width, "Second game button")
                self.assertEqual(btn["t"], howto["t"], "Second game and How to play share a row")
                self.assertLessEqual(btn["r"], howto["l"] + 0.5, "buttons must not overlap")
                self.assertLessEqual(btn["b"], height + 0.5, "Second game button must be on screen")
                if width > 640:
                    self.assertLess(btn["t"], play["b"], "Second game should be on the Play row on desktop")
                    self.assertGreater(btn["b"], play["t"])
                    self.assertGreaterEqual(btn["l"], play["r"] - 0.5)
                    self.assertGreaterEqual(howto["l"], btn["r"] - 0.5, "buttons must not overlap on desktop")
                else:
                    self.assertGreaterEqual(btn["t"], play["b"] - 0.5)
                    self.assertLessEqual(btn["t"] - play["b"], 16, "Second game sits right below Play")
                self.assertFalse(s["panelVis"])
                self.assertTrue(s["shellVis"], "the normal demo shell is unchanged on the title")
                self.assert_no_side_scroll(s, "title with Second game")
                self.assertEqual(errors, [])

    def test_second_game_three_turns_mission_objective(self):
        for width, height in ((390, 844), (360, 640)):
            with self.subTest(size=f"{width}x{height}"):
                page, errors = self.new_page(width, height, touch=True, seed=SEED_FIRST)
                before = self.state(page)
                self.assertTrue(before["secondOffer"]["vis"])
                hud, daily = before["hud"], before["daily"]

                def check(s, where):
                    self.assert_no_side_scroll(s, where)
                    self.assert_demo_untouched(s, where, hud, daily)
                    self.assertEqual(s["ls"].get(FIRST_FLAG), "done")
                    self.assertEqual(s["ls"].get(SECOND_FLAG), "done", f"{where}: second flag saved")
                    extra = sorted(k for k in s["ls"] if k not in (FIRST_FLAG, SECOND_FLAG))
                    self.assertEqual(extra, [], f"{where}: unexpected storage keys {extra}")

                s = self.open_second(page, True)
                self.assertTrue(s["started"])
                self.assertEqual(s["kicker"], "Second game")
                self.assertEqual(s["turn"], "Turn 1 of 3")
                self.assertEqual(s["goal"], GOAL)
                self.assertTrue(s["topVis"])
                self.assertTrue(s["skipVis"], "Skip shows during Second game")
                self.assertGreaterEqual(s["skip"]["h"], 44, "Skip too small to tap")
                # The mission card box teaches the new rule.
                self.assertTrue(s["mission"]["vis"], "mission card box must show")
                self.assertEqual(s["mission"]["name"], MISSION_NAME)
                self.assertEqual(s["mission"]["rule"], MISSION_RULE)
                self.assertEqual(s["mission"]["obj"], MISSION_OBJECTIVE)
                self.assertIn("one extra goal", s["mission"]["text"])
                self.assert_less_than(s["mission"]["rect"]["b"], s["prompt"]["rect"]["t"] + 0.5)
                self.assert_inside_width(s["mission"]["rect"], width, "mission box")
                self.assertTrue(s["mission"]["rect"]["h"] > 60)
                self.assertEqual(s["prompt"]["step"], "Step 1 of 4")
                self.assertEqual(s["prompt"]["title"], "Pick a card")
                self.assertEqual([c["name"] for c in s["hand"]], ["Pulse", "Tune"])
                self.assertEqual((s["harmony"], s["threat"]), ("0", "0"))
                self.assertFalse(s["done"]["vis"])
                self.assertFalse(s["full"]["vis"])
                self.assertTrue(s["full"]["hidden"], "full game panel stays hidden before the summary")
                check(s, "open")

                # Turn 1: Pulse and Tune, Attune Harmony, wrong Attune Signal only nudges.
                page.tap('#fg-hand .fg-card[data-idx="1"]')
                page.wait_for_timeout(320)
                s = self.state(page)
                self.assertEqual(s["prompt"]["step"], "Step 2 of 4")
                self.assertEqual(s["prompt"]["title"], "Set Harmony")
                self.assertEqual(s["handChip"], "Picked: Tune")
                self.assertTrue(s["attuneVis"])
                page.tap("#fg-attune-signal")
                page.wait_for_timeout(320)
                s = self.state(page)
                self.assertEqual(s["prompt"]["title"], "Set Harmony", "wrong Attune must not advance")
                self.assertEqual((s["harmony"], s["threat"]), ("0", "0"))
                self.assertTrue(s["hint"]["vis"], "wrong Attune shows a hint")
                self.assertIn("Tap Attune Harmony", s["hint"]["text"])
                self.assertIn("Turn 3 needs Attune Signal", s["hint"]["text"])
                self.assertFalse(s["attuneHarDis"], "Attune Harmony must stay tappable")
                page.tap("#fg-attune-harmony")
                page.wait_for_timeout(320)
                s = self.state(page)
                self.assertEqual(s["prompt"]["title"], "Play a hand")
                page.tap("#fg-play-btn")
                page.wait_for_timeout(450)
                s = self.state(page)
                self.assertEqual(s["prompt"]["title"], "Watch the threat")
                self.assertEqual((s["harmony"], s["threat"]), ("2", "0"))
                self.assertTrue(s["log"]["vis"])
                self.assertIn("Attune +1 Harmony", s["log"]["text"])
                self.assertIn("Afterburner +1 Signal", s["log"]["text"])
                self.assertIn("Hand total: +2 Harmony, +2 Signal.", s["log"]["text"])
                self.assert_no_side_scroll(s, "turn 1 watch")
                page.tap("#fg-end-btn")
                page.wait_for_timeout(520)
                s = self.state(page)
                self.assertEqual(s["turn"], "Turn 2 of 3")
                self.assertEqual((s["harmony"], s["threat"]), ("2", "1"))
                self.assertEqual(s["note"], "Round 1 held: Harmony 2 is above the threat 1.")
                self.assertEqual([c["name"] for c in s["hand"]], ["Pulse", "Tune", "Tune"])
                self.assertFalse(s["log"]["vis"])
                self.assertTrue(s["mission"]["vis"], "mission card stays visible during the run")
                check(s, "turn 2 pick")

                # Turn 2: Pulse and two Tune, Attune Harmony again.
                page.tap('#fg-hand .fg-card[data-idx="1"]')
                page.wait_for_timeout(320)
                s = self.state(page)
                self.assertEqual(s["prompt"]["title"], "Set Harmony")
                page.tap("#fg-attune-harmony")
                page.wait_for_timeout(320)
                page.tap("#fg-play-btn")
                page.wait_for_timeout(450)
                s = self.state(page)
                self.assertEqual(s["prompt"]["title"], "Watch the threat")
                self.assertEqual((s["harmony"], s["threat"]), ("6", "1"))
                self.assertIn("Resonance +1 Harmony", s["log"]["text"])
                self.assertIn("Hand total: +4 Harmony, +2 Signal.", s["log"]["text"])
                page.tap("#fg-end-btn")
                page.wait_for_timeout(520)
                s = self.state(page)
                self.assertEqual(s["turn"], "Turn 3 of 3")
                self.assertEqual((s["harmony"], s["threat"]), ("6", "2"))
                self.assertEqual(s["note"], "Round 2 held: Harmony 6 is above the threat 2.")
                self.assertEqual([c["name"] for c in s["hand"]], ["Pulse", "Slingshot", "Tune", "Tune"])
                self.assert_no_side_scroll(s, "turn 3 pick")
                check(s, "turn 3 pick")

                # Turn 3: the final hand has four cards and the mission needs Attune Signal.
                page.tap('#fg-hand .fg-card[data-idx="1"]')
                page.wait_for_timeout(320)
                s = self.state(page)
                self.assertEqual(s["prompt"]["step"], "Step 2 of 4")
                self.assertEqual(s["prompt"]["title"], "Set Signal")
                self.assertEqual(s["handChip"], "Picked: Slingshot")
                self.assertIn("Mission objective", s["prompt"]["text"])
                self.assertIn("Attune Signal", s["prompt"]["text"])
                page.tap("#fg-attune-harmony")
                page.wait_for_timeout(320)
                s = self.state(page)
                self.assertEqual(s["prompt"]["title"], "Set Signal", "wrong Attune must not advance")
                self.assertEqual((s["harmony"], s["threat"]), ("6", "2"))
                self.assertTrue(s["hint"]["vis"], "wrong Attune shows a hint")
                self.assertIn("Attune Signal", s["hint"]["text"])
                self.assertIn("mission objective", s["hint"]["text"].lower())
                self.assertFalse(s["attuneSigDis"], "Attune Signal must stay tappable")
                page.tap("#fg-attune-signal")
                page.wait_for_timeout(320)
                s = self.state(page)
                self.assertEqual(s["prompt"]["title"], "Play a hand")
                self.assertTrue(s["attuneSigChosen"])
                self.assertEqual(s["note"], "Signal set: your first card this turn gives +1 Signal.")
                self.assert_no_side_scroll(s, "turn 3 play")
                page.tap("#fg-play-btn")
                page.wait_for_timeout(480)
                s = self.state(page)
                self.assertEqual(s["prompt"]["title"], "Watch the threat")
                self.assertEqual((s["harmony"], s["threat"]), ("11", "2"))
                self.assertIn("Attune +1 Signal", s["log"]["text"])
                self.assertIn("Afterburner +1 Signal", s["log"]["text"])
                self.assertIn("Resonance +1 Harmony", s["log"]["text"])
                self.assertIn("Hand total: +5 Harmony, +4 Signal.", s["log"]["text"])
                self.assert_no_side_scroll(s, "turn 3 watch")
                page.tap("#fg-end-btn")
                page.wait_for_timeout(600)
                s = self.state(page)

                # Summary in the same style as First game.
                self.assertTrue(s["done"]["vis"], "Second game summary must show")
                self.assertFalse(s["promptVis"], "prompt hides on the summary")
                self.assertFalse(s["stageVis"], "stage hides on the summary")
                self.assertFalse(s["mission"]["vis"], "mission box hides on the summary")
                self.assertEqual((s["harmony"], s["threat"]), ("11", "3"))
                self.assertEqual(s["doneKicker"], "Second game complete")
                self.assertEqual(s["doneTitle"], "You held Harmony and met the mission.")
                self.assertEqual(s["doneText"], "Harmony 11, Dissonance 3, after 3 turns.")
                self.assertEqual(s["doneNext"], MISSION_MET)
                self.assertFalse(s["doneNextBtn"]["vis"], "no third guided game is offered")
                self.assertTrue(s["doneDemo"]["vis"], "Play free demo shows on the summary")
                self.assertTrue(s["doneBack"]["vis"], "Back to title shows on the summary")
                for key in ("doneDemo", "doneBack"):
                    r = s[key]["rect"]
                    self.assertGreaterEqual(r["h"], 44, f"{key} too small to tap")
                    self.assert_inside_width(r, width, key)
                self.assert_no_side_scroll(s, "summary")

                # The full game panel shows after the last guided game.
                self.assertTrue(s["full"]["vis"], "full game panel must show after Second game")
                self.assertFalse(s["full"]["hidden"])
                self.assertEqual(s["full"]["title"], PANEL_FACTS[0])
                for fact in PANEL_FACTS:
                    self.assertIn(fact, s["full"]["text"], "full game panel is missing: " + fact)
                self.assert_inside_width(s["full"]["rect"], width, "full game panel")
                self.assertTrue(s["full"]["link"]["hidden"], "link button stays hidden while PAYMENT_URL is empty")
                self.assertFalse(s["full"]["link"]["vis"], "link button must not show while PAYMENT_URL is empty")
                self.assertIsNone(s["full"]["link"]["href"], "hidden link button has no href")
                self.assertEqual(s["full"]["text"].count("Get the full game"), 0)
                self.assertEqual(s["ls"].get(SECOND_FLAG), "done", "finishing Second game saves its flag")
                check(s, "done")
                self.assertEqual(errors, [])

    def test_panel_link_button_reads_payment_url(self):
        for width, height in ((390, 844), (360, 640)):
            with self.subTest(size=f"{width}x{height}"):
                page, errors = self.new_page(width, height, touch=True, seed=SEED_FIRST, payment=PAY_URL)

                def check(s, where):
                    if where != "done":
                        self.assertTrue(s["mission"]["vis"], f"{where}: mission box shows")
                        self.assertTrue(s["full"]["hidden"], f"{where}: full game panel stays hidden during the game")

                _, s = self.run_second_game(page, True, check=check, nudge=False)
                self.assertTrue(s["done"]["vis"])
                self.assertTrue(s["full"]["vis"], "panel still shows when PAYMENT_URL is set")
                link = s["full"]["link"]
                self.assertTrue(link["vis"], "link button must show when PAYMENT_URL is set")
                self.assertFalse(link["hidden"])
                self.assertEqual(link["href"], PAY_URL, "link button reads PAYMENT_URL")
                self.assertEqual(link["target"], "_blank")
                self.assertEqual(link["rel"], "noopener")
                self.assertEqual(link["text"], "Get the full game")
                self.assertGreaterEqual(link["rect"]["h"], 44, "link button too small to tap")
                self.assert_inside_width(link["rect"], width, "link button")
                self.assertLessEqual(link["rect"]["t"], link["rect"]["b"])
                self.assertIn("Get the full game", s["full"]["text"])
                self.assert_no_side_scroll(s, "panel with link")
                self.assertEqual(s["ls"].get(SECOND_FLAG), "done")
                self.assertEqual(errors, [])

    def test_first_game_summary_opens_second_game_and_flags_once(self):
        page, errors = self.new_page(390, 844, touch=True)
        s = self.finish_first_game(page, True)
        self.assertEqual(s["doneKicker"], "First game complete")
        self.assertEqual(s["doneTitle"], "You held Harmony above the threat.")
        self.assertEqual(s["doneText"], "Harmony 6, Dissonance 2, after 2 turns.")
        self.assertTrue(s["doneNextBtn"]["vis"], "Play Second game shows on the First game summary")
        self.assertEqual(
            page.evaluate("() => document.getElementById('fg-next-game').textContent.trim()"),
            "Play Second game",
        )
        self.assertGreaterEqual(s["doneNextBtn"]["rect"]["h"], 44, "Play Second game too small to tap")
        self.assertFalse(s["full"]["vis"], "full game panel must not show after First game")
        self.assertEqual(s["ls"].get(FIRST_FLAG), "done")
        self.assertNotIn(SECOND_FLAG, s["ls"], "Second game flag is not saved until it opens")
        for key in ("doneNextBtn", "doneDemo", "doneBack"):
            r = s[key]["rect"]
            self.assert_inside_width(r, 390, key)
        self.assert_no_side_scroll(s, "first game summary")

        # Play Second game opens Second game at turn 1 of 3 with fresh state.
        page.tap("#fg-next-game")
        page.wait_for_timeout(800)
        s = self.state(page)
        self.assertTrue(s["panelVis"], "Second game opens from the First game summary")
        self.assertEqual(s["kicker"], "Second game")
        self.assertEqual(s["turn"], "Turn 1 of 3")
        self.assertEqual(s["prompt"]["title"], "Pick a card")
        self.assertEqual((s["harmony"], s["threat"]), ("0", "0"))
        self.assertTrue(s["mission"]["vis"])
        self.assertEqual(s["ls"].get(FIRST_FLAG), "done")
        self.assertEqual(s["ls"].get(SECOND_FLAG), "done", "opening Second game saves its flag")
        self.assertEqual(sorted(s["ls"].keys()), [FIRST_FLAG, SECOND_FLAG])
        self.assertTrue(
            page.evaluate("() => !!(document.activeElement && document.activeElement.classList.contains('fg-card'))"),
            "focus lands on the first hand card of Second game",
        )
        for c in s["hand"]:
            self.assertGreaterEqual(c["rect"]["t"], 0, "hand card must be in view when Second game opens from the First summary")
            self.assertLessEqual(c["rect"]["b"], 844 + 0.5, "hand card must be in view when Second game opens from the First summary")
        # Skip Second game: both guided offers are now hidden for good.
        page.tap("#fg-skip")
        page.wait_for_timeout(700)
        s = self.state(page)
        self.assertTrue(s["heroVis"], "Skip returns to the title")
        self.assertFalse(s["started"])
        self.assertFalse(s["panelVis"])
        self.assertTrue(s["shellVis"])
        self.assertFalse(s["firstOffer"]["vis"], "First game offer stays hidden")
        self.assertTrue(s["firstOffer"]["hidden"])
        self.assertFalse(s["secondOffer"]["vis"], "Second game offer hides after it is done")
        self.assertTrue(s["secondOffer"]["hidden"])
        self.assertTrue(s["howto"]["w"] > 0 and s["howto"]["h"] > 0, "How to play still shows")
        self.assertEqual(s["focusId"], "play-start-btn")
        self.assertFalse(s["endScreenVis"])
        self.assertEqual(sorted(s["ls"].keys()), [FIRST_FLAG, SECOND_FLAG])
        self.assert_no_side_scroll(s, "after skipping Second game")

        # Reload: both offers stay hidden, flags stay, How to play still opens.
        page.reload(wait_until="load")
        page.wait_for_selector('html[data-demo-ready="1"]', timeout=15000)
        page.wait_for_timeout(800)
        s = self.state(page)
        self.assertTrue(s["firstOffer"]["hidden"])
        self.assertTrue(s["secondOffer"]["hidden"])
        self.assertFalse(s["firstOffer"]["vis"] or s["secondOffer"]["vis"])
        self.assertEqual(sorted(s["ls"].keys()), [FIRST_FLAG, SECOND_FLAG])
        self.assertTrue(s["heroVis"])
        page.tap("#howto-title-btn")
        page.wait_for_timeout(300)
        self.assertTrue(
            page.evaluate("() => !document.getElementById('howto-overlay').hidden"),
            "How to play must still open from the title screen",
        )
        page.tap("#howto-close")
        page.wait_for_timeout(250)

        # Normal Play still opens the demo at the pickers, round 1 of 7.
        page.tap("#play-start-btn")
        page.wait_for_timeout(1100)
        s = self.state(page)
        self.assertTrue(s["started"])
        self.assertFalse(s["panelVis"])
        self.assertTrue(s["shellVis"])
        self.assertTrue(s["pickerVis"])
        self.assertEqual(s["hud"], {"round": "1", "harmony": "0", "dis": "0", "signal": "0", "roundLabel": "Round"})
        self.assertEqual((s["pickCrew"], s["pickSolo"]), ("true", "true"))
        self.assertFalse(s["endScreenVis"])
        self.assertEqual(errors, [])

        # A fresh context (another device) offers First game again, not Second.
        page2, errors2 = self.new_page(390, 844, touch=True)
        s2 = self.state(page2)
        self.assertTrue(s2["firstOffer"]["vis"], "a fresh visit offers First game again")
        self.assertFalse(s2["secondOffer"]["vis"], "a fresh visit does not offer Second game")
        self.assertNotIn(FIRST_FLAG, s2["ls"])
        self.assertEqual(errors2, [])

    def test_second_game_opens_at_panel_top_with_hand_in_view(self):
        for width, height in ((390, 844), (360, 640)):
            with self.subTest(size=f"{width}x{height}"):
                page, errors = self.new_page(width, height, touch=True)
                self.finish_first_game(page, True)
                page.tap("#fg-next-game")
                page.wait_for_timeout(800)
                s = self.state(page)
                self.assertEqual(s["kicker"], "Second game")
                self.assertEqual(s["turn"], "Turn 1 of 3")
                self.assertEqual(s["prompt"]["title"], "Pick a card")
                self.assertGreaterEqual(s["panel"]["t"], -0.5, "Second game panel must start in view")
                self.assertLessEqual(
                    s["panel"]["t"],
                    20,
                    f"{width}x{height}: Second game opens at the top of the panel, not under the display bar",
                )
                self.assertEqual([c["name"] for c in s["hand"]], ["Pulse", "Tune"])
                for c in s["hand"]:
                    self.assertGreaterEqual(c["rect"]["t"], 0, f"{width}x{height}: hand card in view")
                    self.assertLessEqual(c["rect"]["b"], height + 0.5, f"{width}x{height}: hand card in view")
                self.assert_no_side_scroll(s, "Second game open from the First summary")
                self.assertEqual(errors, [])

    def test_second_game_never_changes_real_save_or_score(self):
        page, errors = self.new_page(360, 640, touch=True, seed=SEED_SAVE)
        before = self.state(page)
        self.assertEqual(before["ls"].get("resonance-streak"), SEED_STREAK)
        self.assertEqual(before["ls"].get("resonance-mission-bests"), SEED_BESTS)
        self.assertEqual(
            sorted(before["ls"].keys()),
            ["resonance-demo-first-game", "resonance-mission-bests", "resonance-streak"],
        )
        hud, daily = before["hud"], before["daily"]
        expected_keys = [FIRST_FLAG, SECOND_FLAG, "resonance-mission-bests", "resonance-streak"]

        def check(s, where):
            self.assert_demo_untouched(s, where, hud, daily)
            self.assertEqual(s["ls"].get("resonance-streak"), SEED_STREAK, f"{where}: resonance-streak changed")
            self.assertEqual(s["ls"].get("resonance-mission-bests"), SEED_BESTS, f"{where}: mission bests changed")
            self.assertEqual(sorted(s["ls"].keys()), expected_keys, f"{where}: unexpected storage keys")

        seq, s = self.run_second_game(page, True, check=check)
        self.assertEqual(seq, TURN_STEPS + TURN_STEPS + TURN_STEPS[:1] + [FINAL_ATTUNE] + TURN_STEPS[2:])
        self.assertTrue(s["done"]["vis"])
        self.assertTrue(s["full"]["vis"])
        check(s, "done")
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
        self.assertEqual(sorted(after["ls"].keys()), expected_keys)
        self.assertEqual(after["daily"], daily)
        self.assertEqual(after["hud"], hud)
        self.assertTrue(after["heroVis"])
        self.assertTrue(after["secondOffer"]["hidden"])

        # Reload: the seeded save is read back and shown unchanged, no offers.
        page.reload(wait_until="load")
        page.wait_for_selector('html[data-demo-ready="1"]', timeout=15000)
        page.wait_for_timeout(900)
        s = self.state(page)
        self.assertEqual(s["ls"].get("resonance-streak"), SEED_STREAK)
        self.assertEqual(s["ls"].get("resonance-mission-bests"), SEED_BESTS)
        self.assertEqual(sorted(s["ls"].keys()), expected_keys)
        self.assertEqual(s["daily"], daily, "daily texts must be the same after reload")
        self.assertTrue(s["firstOffer"]["hidden"])
        self.assertTrue(s["secondOffer"]["hidden"])
        self.assertFalse(s["endScreenVis"])
        self.assert_no_side_scroll(s, "after reload")
        self.assertEqual(errors, [])

    def assert_less_than(self, a, b):
        self.assertLess(a, b)


if __name__ == "__main__":
    unittest.main(verbosity=2)
