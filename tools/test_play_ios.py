#!/usr/bin/env python3
"""Browser tests for iPhone and Safari support in the free demo.

Run in WebKit (the Safari engine Playwright ships) and in Chromium:

  python3 tools/test_play_ios.py
  RESONANCE_PW_BROWSER=webkit python3 tools/test_play_ios.py

What this file checks:

  - the iPhone home-screen tags, the 180x180 icon, the manifest fields and
    the touch rules (no double-tap zoom, no page bounce)
  - safe-area insets: with a simulated 47 px notch and 34 px home bar, the
    header keeps its padding, and every hand card, button and link that is
    on screen during the First and Second game sits inside the safe area
  - audio unlock: the first tap starts one AudioContext, plays one silent
    one-sample unlock buffer, starts one quiet music loop, and the next taps
    play the named sounds
  - audio failure: if AudioContext throws, resume() rejects or AudioContext
    is missing, the demo still runs to the summary with no console error and
    no error text on screen
  - a home-screen style launch on the manifest start_url (play.html) renders
    edge to edge with the safe-area padding in place

A real iPhone is still needed to confirm the true full-screen launch, the
real notch and home bar, first-tap sound through the speaker and the bounce
feel. Playwright WebKit runs on Linux, not iOS.
"""
from __future__ import annotations

import functools
import http.server
import json
import struct
import sys
import threading
import unittest
import urllib.request
from pathlib import Path

try:
    from playwright.sync_api import sync_playwright
except ImportError as exc:  # pragma: no cover
    raise SystemExit(
        "playwright is not installed. Run: pip install playwright && "
        "python3 -m playwright install chromium webkit"
    ) from exc

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SITE = ROOT / "public" if (ROOT / "public" / "play.html").is_file() else ROOT

sys.path.insert(0, str(HERE))
import pw_browser  # noqa: E402

SAFE_TOP = 47
SAFE_BOTTOM = 34
IPHONE_UA = (
    "Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) "
    "AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1"
)
FIRST_FLAG = "resonance-demo-first-game"
SECOND_FLAG = "resonance-demo-second-game"
SOUND_KEY = "resonance-demo-sound"

# Spies on the real AudioContext: counts contexts, reads each state, and
# records every oscillator and buffer source the page schedules.
SPY_SCRIPT = r"""
(() => {
  window.__audio = { contexts: 0, events: [], last: null, states: [] };
  const Orig = window.AudioContext || window.webkitAudioContext;
  if (!Orig) return;
  class Spy extends Orig {
    constructor(...args) {
      super(...args);
      window.__audio.contexts++;
      window.__audio.last = this;
      window.__audio.states.push(this.state);
    }
    createOscillator() {
      const n = super.createOscillator();
      const rec = { kind: 'osc', type: null, f0: null, start: null };
      const sv = n.frequency.setValueAtTime.bind(n.frequency);
      n.frequency.setValueAtTime = function (v, t) { if (rec.f0 === null) rec.f0 = v; return sv(v, t); };
      const s = n.start.bind(n);
      n.start = function (w) { rec.start = w; rec.type = n.type; window.__audio.events.push(rec); return s(w); };
      return n;
    }
    createBufferSource() {
      const n = super.createBufferSource();
      const rec = { kind: 'noise', start: null, stop: null, bufferDuration: 0, loop: false };
      const s = n.start.bind(n);
      n.start = function (w) {
        rec.start = w;
        rec.bufferDuration = n.buffer ? n.buffer.duration : 0;
        rec.loop = !!n.loop;
        window.__audio.events.push(rec);
        return s(w);
      };
      const p = n.stop.bind(n);
      n.stop = function (w) { rec.stop = w; return p(w); };
      return n;
    }
  }
  window.AudioContext = Spy;
  window.webkitAudioContext = Spy;
})();
"""

STATE_JS = r"""() => {
  const rc = (e) => { if (!e) return null; const r = e.getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom]; };
  const q = (s) => document.querySelector(s);
  const H = innerHeight, W = innerWidth;
  const cs = getComputedStyle(document.documentElement);
  const safeTop = parseFloat(cs.getPropertyValue('--safe-top')) || 0;
  const safeBottom = parseFloat(cs.getPropertyValue('--safe-bottom')) || 0;
  const bad = [];
  document.querySelectorAll('#first-game button, #first-game a[href]').forEach((el) => {
    if (el.disabled || el.closest('[hidden]')) return;
    const r = el.getBoundingClientRect();
    if (r.width < 1 || r.height < 1) return;
    if (r.bottom <= 1 || r.top >= H - 1) return; // fully off screen
    const name = el.id || el.className;
    if (r.top < safeTop - 0.5) bad.push([name, 'top', Math.round(r.top), Math.round(r.bottom)]);
    if (r.bottom > H - safeBottom + 0.5) bad.push([name, 'bottom', Math.round(r.top), Math.round(r.bottom)]);
  });
  const focusEl = document.activeElement;
  const handCards = [...document.querySelectorAll('#fg-hand .fg-card')];
  return {
    sy: Math.round(scrollY), sw: document.documentElement.scrollWidth, W, H, safeTop, safeBottom,
    panel: rc(q('#first-game')), top: rc(q('.fg-top')), skip: rc(q('#fg-skip')), hand: handCards.map(rc),
    attuneS: rc(q('#fg-attune-signal')), attuneH: rc(q('#fg-attune-harmony')),
    playBtn: rc(q('#fg-play-btn')), endBtn: rc(q('#fg-end-btn')),
    done: rc(q('#fg-done')), demoBtn: rc(q('#fg-play-demo')), backBtn: rc(q('#fg-back-title')),
    nextBtn: rc(q('#fg-next-game')), full: rc(q('#fg-full')),
    kicker: q('#fg-title') ? q('#fg-title').textContent : '',
    turn: q('#fg-turn') ? q('#fg-turn').textContent : '',
    promptTitle: q('#fg-prompt-title') ? q('#fg-prompt-title').textContent : '',
    doneKicker: q('#fg-done-kicker') ? q('#fg-done-kicker').textContent : '',
    doneTitle: q('#fg-done-title') ? q('#fg-done-title').textContent : '',
    focus: focusEl ? (focusEl.id || focusEl.tagName) : null,
    focusRect: focusEl ? rc(focusEl) : null,
    bad
  };
}"""


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):  # noqa: D401 - keep test output clean
        pass


class IosSupportTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        handler = functools.partial(QuietHandler, directory=str(SITE))
        cls.server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
        cls.port = cls.server.server_address[1]
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()
        cls.base = f"http://127.0.0.1:{cls.port}"
        cls.url = cls.base + "/play.html"
        cls.pw = sync_playwright().start()
        cls.browser = pw_browser.launch(cls.pw)

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.pw.stop()
        cls.server.shutdown()
        cls.server.server_close()

    # ------------------------------------------------------------ helpers
    def new_page(self, width=390, height=844, seed=None, scripts=(), touch=True, ua=None):
        seed = seed or {}
        ctx = self.browser.new_context(
            viewport={"width": width, "height": height},
            is_mobile=touch,
            has_touch=touch,
            user_agent=ua,
        )
        if seed:
            items = json.dumps(seed)
            ctx.add_init_script(
                "(() => { try { const s = %s; for (const k in s) localStorage.setItem(k, s[k]); } catch (e) {} })();" % items
            )
        for script in scripts:
            ctx.add_init_script(script)
        page = ctx.new_page()
        page.set_default_timeout(20000)
        errors = []
        page.on("console", lambda m: errors.append(m.text[:200]) if m.type == "error" else None)
        page.on("pageerror", lambda e: errors.append("PAGEERROR " + str(e)[:200]))
        page.goto(self.url, wait_until="load")
        page.wait_for_selector('html[data-demo-ready="1"]', timeout=15000)
        page.evaluate("() => document.fonts.ready")
        page.wait_for_timeout(600)
        self.addCleanup(ctx.close)
        return page, errors

    @staticmethod
    def set_insets(page, top=SAFE_TOP, bottom=SAFE_BOTTOM):
        page.add_style_tag(content=":root { --safe-top: %dpx; --safe-bottom: %dpx; }" % (top, bottom))
        page.wait_for_timeout(120)

    @staticmethod
    def tap(page, selector, wait=450):
        page.tap(selector)
        page.wait_for_timeout(wait)

    @staticmethod
    def state(page):
        return page.evaluate(STATE_JS)

    @staticmethod
    def audio_state(page):
        return page.evaluate(
            """() => {
              const a = window.__audio;
              const isUnlock = (e) => !e.loop && e.kind === 'noise' && e.stop === null && e.bufferDuration <= 0.001;
              const unlockEv = a.events.filter(isUnlock);
              const musicEv = a.events.filter((e) => e.loop);
              const cueEv = a.events.filter((e) => !e.loop && !isUnlock(e));
              return {
                contexts: a.contexts,
                state: a.last ? a.last.state : null,
                unlock: unlockEv.length,
                unlockDur: unlockEv.map((e) => e.bufferDuration),
                music: musicEv.length,
                sounds: cueEv.length,
                picks: cueEv.filter((e) => e.kind === 'osc' && e.f0 === 700).length
              };
            }"""
        )

    def assert_rect_in_safe(self, rect, s, where, label="element"):
        self.assertIsNotNone(rect, f"{where}: {label} has no box")
        self.assertGreaterEqual(rect[1], s["safeTop"] - 0.5, f"{where}: {label} top {rect[1]:.1f} is under the top inset {s['safeTop']}")
        self.assertLessEqual(rect[3], s["H"] - s["safeBottom"] + 0.5, f"{where}: {label} bottom {rect[3]:.1f} is under the bottom inset {s['H'] - s['safeBottom']}")

    def assert_clear(self, s, where):
        self.assertEqual(s["bad"], [], f"{where}: enabled controls on screen cross a safe-area inset")
        self.assertLessEqual(s["sw"], s["W"], f"{where}: page scrolls sideways")
        self.assert_rect_in_safe(s["focusRect"], s, where, "focused control")

    # -------------------------------------------------------------- tests
    def test_ios_head_tags_touch_rules_and_manifest_fields(self):
        page, errors = self.new_page(390, 844)
        head = page.evaluate(
            """() => {
              const m = (sel) => { const e = document.querySelector(sel); return e ? e.getAttribute('content') || e.getAttribute('href') || '' : ''; };
              return {
                viewport: m('meta[name="viewport"]'),
                capable: m('meta[name="apple-mobile-web-app-capable"]'),
                mobileCapable: m('meta[name="mobile-web-app-capable"]'),
                bar: m('meta[name="apple-mobile-web-app-status-bar-style"]'),
                title: m('meta[name="apple-mobile-web-app-title"]'),
                theme: m('meta[name="theme-color"]'),
                icon: document.querySelector('link[rel="apple-touch-icon"]') ? {
                  href: document.querySelector('link[rel="apple-touch-icon"]').getAttribute('href'),
                  sizes: document.querySelector('link[rel="apple-touch-icon"]').getAttribute('sizes')
                } : null,
                manifest: m('link[rel="manifest"]'),
                htmlOverscroll: getComputedStyle(document.documentElement).overscrollBehaviorY,
                bodyOverscroll: getComputedStyle(document.body).overscrollBehaviorY,
                htmlTouch: getComputedStyle(document.documentElement).touchAction,
                bodyTouch: getComputedStyle(document.body).touchAction,
                varTop: getComputedStyle(document.documentElement).getPropertyValue('--safe-top').trim(),
                varBottom: getComputedStyle(document.documentElement).getPropertyValue('--safe-bottom').trim(),
                playTouch: getComputedStyle(document.getElementById('play-start-btn')).touchAction
              };
            }"""
        )
        self.assertIn("viewport-fit=cover", head["viewport"], "viewport must cover the notch area")
        self.assertEqual(head["capable"], "yes", "apple-mobile-web-app-capable must be yes")
        self.assertEqual(head["mobileCapable"], "yes", "mobile-web-app-capable must be yes")
        self.assertEqual(head["bar"], "black-translucent", "status bar style must let the page run full screen")
        self.assertEqual(head["title"], "Resonance", "home-screen name must be Resonance")
        self.assertEqual(head["theme"], "#070D1D", "theme-color must match the dark page")
        self.assertEqual(head["icon"], {"href": "icon-180.png", "sizes": "180x180"}, "apple-touch-icon must be the 180x180 icon")
        self.assertEqual(head["manifest"], "manifest.webmanifest")
        self.assertEqual(head["htmlOverscroll"], "none", "html must stop page bounce")
        self.assertEqual(head["bodyOverscroll"], "none", "body must stop page bounce")
        self.assertEqual(head["htmlTouch"], "manipulation", "html must stop double-tap zoom")
        self.assertEqual(head["bodyTouch"], "manipulation", "body must stop double-tap zoom")
        self.assertEqual(head["playTouch"], "manipulation", "buttons must stop double-tap zoom")

        # Manifest fields iOS reads for a home-screen launch, plus the real 180 icon.
        manifest = page.evaluate("async () => await (await fetch('manifest.webmanifest')).json()")
        self.assertEqual(manifest["name"], "Resonance free solo demo")
        self.assertEqual(manifest["short_name"], "Resonance")
        self.assertEqual(manifest["display"], "standalone", "manifest display must be standalone")
        self.assertEqual(manifest["theme_color"], "#070D1D", "manifest theme_color must be #070D1D")
        self.assertEqual(manifest["background_color"], "#070D1D")
        self.assertEqual(manifest["start_url"], "play.html")
        self.assertEqual(manifest["scope"], "./")
        icons = {i["src"]: i for i in manifest["icons"]}
        self.assertIn("icon-180.png", icons, "manifest must list the 180x180 icon")
        self.assertEqual(icons["icon-180.png"]["sizes"], "180x180")
        self.assertEqual(icons["icon-180.png"]["type"], "image/png")
        with urllib.request.urlopen(self.base + "/icon-180.png", timeout=20) as resp:
            data = resp.read()
        self.assertEqual(data[:8], b"\x89PNG\r\n\x1a\n", "icon-180.png must be a real PNG")
        w, h = struct.unpack(">II", data[16:24])
        self.assertEqual((w, h), (180, 180), "icon-180.png must be 180x180")

        # Guided game cards and buttons carry the touch rules too.
        page.tap("#first-game-btn")
        page.wait_for_timeout(700)
        rules = page.evaluate(
            """() => {
              const c = document.querySelector('#fg-hand .fg-card');
              const s = document.getElementById('fg-skip');
              return {card: getComputedStyle(c).touchAction, skip: getComputedStyle(s).touchAction,
                      userSelect: getComputedStyle(c).webkitUserSelect || getComputedStyle(c).userSelect};
            }"""
        )
        self.assertEqual(rules["card"], "manipulation", "hand cards must stop double-tap zoom")
        self.assertEqual(rules["skip"], "manipulation", "Skip must stop double-tap zoom")
        self.assertEqual(errors, [])

    def test_safe_area_vars_header_padding_and_title_buttons(self):
        for width, height in ((390, 844), (360, 640)):
            with self.subTest(size=f"{width}x{height}"):
                page, errors = self.new_page(width, height)
                self.set_insets(page)
                info = page.evaluate(
                    """() => {
                      const rc = (e) => { const r = e.getBoundingClientRect(); return {t: r.top, b: r.bottom, l: r.left, r: r.right}; };
                      const cs = getComputedStyle(document.documentElement);
                      const top = document.querySelector('.top');
                      const body = getComputedStyle(document.body);
                      return {
                        safeTop: cs.getPropertyValue('--safe-top').trim(),
                        safeBottom: cs.getPropertyValue('--safe-bottom').trim(),
                        padTop: cs.scrollPaddingTop, padBottom: cs.scrollPaddingBottom,
                        topPad: getComputedStyle(top).paddingTop,
                        topRect: rc(top), brand: rc(document.querySelector('.top .brand')),
                        bodyPadBottom: body.paddingBottom,
                        play: rc(document.getElementById('play-start-btn')),
                        howto: rc(document.getElementById('howto-title-btn'))
                      };
                    }"""
                )
                self.assertEqual(info["safeTop"], "%dpx" % SAFE_TOP)
                self.assertEqual(info["safeBottom"], "%dpx" % SAFE_BOTTOM)
                self.assertEqual(info["padTop"], "%dpx" % (SAFE_TOP + 8), "scroll-padding-top must keep focused items below the notch")
                self.assertEqual(info["padBottom"], "%dpx" % (SAFE_BOTTOM + 8), "scroll-padding-bottom must keep focused items above the home bar")
                self.assertEqual(info["topPad"], "%dpx" % SAFE_TOP, "the header must pad itself by the top inset")
                self.assertEqual(info["bodyPadBottom"], "%dpx" % SAFE_BOTTOM, "the page bottom must clear the home bar")
                self.assertLessEqual(info["topRect"]["t"], 0.5, "the dark header must reach the top edge")
                self.assertGreaterEqual(info["brand"]["t"], SAFE_TOP - 0.5, "the brand must sit below the notch")
                for name in ("play", "howto"):
                    r = info[name]
                    self.assertGreaterEqual(r["t"], SAFE_TOP - 0.5, f"title {name} button under the notch at {width}x{height}")
                    self.assertLessEqual(r["b"], height - SAFE_BOTTOM + 0.5, f"title {name} button under the home bar at {width}x{height}")
                self.assertEqual(errors, [])

    def _check_hand_pick(self, s, where, cards):
        self.assert_clear(s, where)
        self.assertEqual(len(s["hand"]), cards, f"{where}: hand card count")
        for i, rect in enumerate(s["hand"]):
            self.assert_rect_in_safe(rect, s, where, f"hand card {i + 1}")

    def _check_attune(self, s, where, which):
        self.assert_clear(s, where)
        self.assert_rect_in_safe(s["attuneS"], s, where, "Attune Signal")
        self.assert_rect_in_safe(s["attuneH"], s, where, "Attune Harmony")
        self.assertEqual(s["focus"], "fg-attune-" + which, f"{where}: focus on the right Attune button")

    def _check_button(self, s, where, key, focus):
        self.assert_clear(s, where)
        self.assert_rect_in_safe(s[key], s, where, key)
        self.assertEqual(s["focus"], focus, f"{where}: focus on {focus}")

    def _play_first(self, page, width, height):
        self.tap(page, "#first-game-btn", 800)
        s = self.state(page)
        self.assertEqual((s["kicker"], s["turn"], s["promptTitle"]), ("First game", "Turn 1 of 2", "Pick a card"))
        self.assertGreaterEqual(s["panel"][1], SAFE_TOP - 0.5, f"First game {width}x{height}: panel top under the notch")
        self.assert_rect_in_safe(s["skip"], s, f"First {width}x{height} open", "Skip")
        self._check_hand_pick(s, f"First {width}x{height} T1 pick", 2)
        self.tap(page, "#fg-hand .fg-card")
        self._check_attune(self.state(page), f"First {width}x{height} T1 attune", "harmony")
        self.tap(page, "#fg-attune-harmony")
        self._check_button(self.state(page), f"First {width}x{height} T1 play", "playBtn", "fg-play-btn")
        self.tap(page, "#fg-play-btn")
        self._check_button(self.state(page), f"First {width}x{height} T1 watch", "endBtn", "fg-end-btn")
        self.tap(page, "#fg-end-btn", 650)
        self._check_hand_pick(self.state(page), f"First {width}x{height} T2 pick", 2)
        self.tap(page, "#fg-hand .fg-card")
        self._check_attune(self.state(page), f"First {width}x{height} T2 attune", "harmony")
        self.tap(page, "#fg-attune-harmony")
        self._check_button(self.state(page), f"First {width}x{height} T2 play", "playBtn", "fg-play-btn")
        self.tap(page, "#fg-play-btn")
        self._check_button(self.state(page), f"First {width}x{height} T2 watch", "endBtn", "fg-end-btn")
        self.tap(page, "#fg-end-btn", 650)
        s = self.state(page)
        self.assertEqual(s["doneKicker"], "First game complete")
        self.assertEqual(s["doneTitle"], "You held Harmony above the threat.")
        self.assert_clear(s, f"First {width}x{height} summary")
        self.assert_rect_in_safe(s["demoBtn"], s, "First summary", "Play free demo")
        self.assert_rect_in_safe(s["backBtn"], s, "First summary", "Back to title")
        self.assert_rect_in_safe(s["nextBtn"], s, "First summary", "Play Second game")
        self.assertEqual(s["focus"], "fg-done-title")

    def _play_second(self, page, width, height):
        self.tap(page, "#second-game-btn", 800)
        s = self.state(page)
        self.assertEqual((s["kicker"], s["turn"], s["promptTitle"]), ("Second game", "Turn 1 of 3", "Pick a card"))
        self.assertGreaterEqual(s["panel"][1], SAFE_TOP - 0.5, f"Second game {width}x{height}: panel top under the notch")
        self.assert_rect_in_safe(s["skip"], s, f"Second {width}x{height} open", "Skip")
        self._check_hand_pick(s, f"Second {width}x{height} T1 pick", 2)
        self.tap(page, "#fg-hand .fg-card")
        self._check_attune(self.state(page), f"Second {width}x{height} T1 attune", "harmony")
        self.tap(page, "#fg-attune-harmony")
        self._check_button(self.state(page), f"Second {width}x{height} T1 play", "playBtn", "fg-play-btn")
        self.tap(page, "#fg-play-btn")
        self._check_button(self.state(page), f"Second {width}x{height} T1 watch", "endBtn", "fg-end-btn")
        self.tap(page, "#fg-end-btn", 650)
        self._check_hand_pick(self.state(page), f"Second {width}x{height} T2 pick", 3)
        self.tap(page, "#fg-hand .fg-card")
        self._check_attune(self.state(page), f"Second {width}x{height} T2 attune", "harmony")
        self.tap(page, "#fg-attune-harmony")
        self._check_button(self.state(page), f"Second {width}x{height} T2 play", "playBtn", "fg-play-btn")
        self.tap(page, "#fg-play-btn")
        self._check_button(self.state(page), f"Second {width}x{height} T2 watch", "endBtn", "fg-end-btn")
        self.tap(page, "#fg-end-btn", 650)
        self._check_hand_pick(self.state(page), f"Second {width}x{height} T3 pick", 4)
        self.tap(page, "#fg-hand .fg-card:nth-child(2)")
        self._check_attune(self.state(page), f"Second {width}x{height} T3 attune", "signal")
        self.tap(page, "#fg-attune-signal")
        self._check_button(self.state(page), f"Second {width}x{height} T3 play", "playBtn", "fg-play-btn")
        self.tap(page, "#fg-play-btn")
        self._check_button(self.state(page), f"Second {width}x{height} T3 watch", "endBtn", "fg-end-btn")
        self.tap(page, "#fg-end-btn", 650)
        s = self.state(page)
        self.assertEqual(s["doneKicker"], "Second game complete")
        self.assertEqual(s["doneTitle"], "You held Harmony and met the mission.")
        self.assert_clear(s, f"Second {width}x{height} summary")
        self.assert_rect_in_safe(s["demoBtn"], s, "Second summary", "Play free demo")
        self.assert_rect_in_safe(s["backBtn"], s, "Second summary", "Back to title")
        self.assert_rect_in_safe(s["full"], s, "Second summary", "full game panel")
        self.assert_rect_in_safe(s["done"], s, "Second summary", "summary block")
        self.assertEqual(s["focus"], "fg-done-title")

    def test_guided_games_keep_cards_and_buttons_out_of_insets(self):
        for width, height in ((390, 844), (360, 640)):
            with self.subTest(size=f"{width}x{height}", game="second"):
                page, errors = self.new_page(width, height, seed={FIRST_FLAG: "done"})
                self.set_insets(page)
                self._play_second(page, width, height)
                self.assertEqual(errors, [], f"Second game {width}x{height}")
            with self.subTest(size=f"{width}x{height}", game="first"):
                page, errors = self.new_page(width, height)
                self.set_insets(page)
                self._play_first(page, width, height)
                self.assertEqual(errors, [], f"First game {width}x{height}")

    def test_audio_unlocks_on_first_tap_and_plays_sounds(self):
        page, errors = self.new_page(390, 844, seed={FIRST_FLAG: "done"}, scripts=[SPY_SCRIPT])
        a = self.audio_state(page)
        self.assertEqual((a["contexts"], a["sounds"], a["unlock"], a["music"]), (0, 0, 0, 0), "no audio before the first tap")
        # The first tap anywhere (here Second game) starts audio for iOS.
        self.tap(page, "#second-game-btn", 350)
        page.wait_for_function("() => window.__audio.last && window.__audio.last.state === 'running'", timeout=5000)
        a = self.audio_state(page)
        self.assertEqual(a["contexts"], 1, "the first tap must start one AudioContext")
        self.assertEqual(a["unlock"], 1, "the first tap must play one silent unlock buffer")
        self.assertEqual(a["sounds"], 0, "opening the game plays no named sound")
        self.assertEqual(a["music"], 1, "the first tap must start one music loop")
        self.assertTrue(all(d <= 0.001 for d in a["unlockDur"]), "the unlock buffer must be one silent sample")
        self.assertEqual(a["state"], "running")
        # The next tap plays the card pick sound.
        self.tap(page, "#fg-hand .fg-card", 260)
        a = self.audio_state(page)
        self.assertEqual(a["picks"], 1, "tapping a hand card must play the pick sound")
        self.assertEqual((a["contexts"], a["unlock"]), (1, 1), "one context and one unlock buffer per visit")
        self.tap(page, "#fg-attune-harmony", 260)
        self.tap(page, "#fg-play-btn", 320)
        a = self.audio_state(page)
        self.assertEqual(a["picks"], 2, "Attune must play the pick sound too")
        self.assertGreaterEqual(a["sounds"], 4, "Play hand must add its play and Harmony sounds")
        self.assertEqual((a["contexts"], a["unlock"]), (1, 1))
        self.assertEqual(errors, [])

        # Sound off: no context on the first tap. Turning Sound on unlocks audio.
        page2, errors2 = self.new_page(
            390, 844, seed={FIRST_FLAG: "done", SOUND_KEY: "off"}, scripts=[SPY_SCRIPT]
        )
        self.tap(page2, "#second-game-btn", 400)
        a = self.audio_state(page2)
        self.assertEqual((a["contexts"], a["unlock"], a["sounds"], a["music"]), (0, 0, 0, 0), "Sound off must not start audio")
        page2.locator("#display-chip").scroll_into_view_if_needed()
        page2.wait_for_timeout(150)
        self.tap(page2, "#display-chip", 300)
        page2.locator("#sound-toggle").scroll_into_view_if_needed()
        page2.wait_for_timeout(150)
        self.tap(page2, "#sound-toggle", 350)
        page2.wait_for_function("() => window.__audio.last && window.__audio.last.state === 'running'", timeout=5000)
        a = self.audio_state(page2)
        self.assertEqual((a["contexts"], a["unlock"], a["sounds"]), (1, 1, 0), "turning Sound on must start and unlock audio")
        self.assertEqual(a["music"], 1, "turning Sound on must start the music loop")
        self.tap(page2, "#fg-hand .fg-card", 260)
        self.assertEqual(self.audio_state(page2)["picks"], 1, "sound must play after turning Sound on")
        self.assertEqual(errors2, [])

    def _play_first_to_summary(self, page):
        self.tap(page, "#first-game-btn", 800)
        for turn in (1, 2):
            self.tap(page, "#fg-hand .fg-card", 380)
            self.tap(page, "#fg-attune-harmony", 380)
            self.tap(page, "#fg-play-btn", 430)
            self.tap(page, "#fg-end-btn", 700)
        page.wait_for_timeout(300)

    def test_audio_failure_never_breaks_demo_or_shows_error(self):
        variants = {
            "constructor_throws": r"""
                (() => {
                  function Broken() { throw new Error('audio blocked'); }
                  window.AudioContext = Broken;
                  window.webkitAudioContext = Broken;
                })();
            """,
            "resume_rejects_and_nodes_throw": r"""
                (() => {
                  const Orig = window.AudioContext || window.webkitAudioContext;
                  if (!Orig) return;
                  class Bad extends Orig {
                    resume() { return Promise.reject(new Error('resume blocked')); }
                    createOscillator() { throw new Error('oscillator blocked'); }
                    createBufferSource() { throw new Error('buffer source blocked'); }
                  }
                  window.AudioContext = Bad;
                  window.webkitAudioContext = Bad;
                })();
            """,
            "no_audio_context": r"""
                (() => {
                  window.AudioContext = undefined;
                  window.webkitAudioContext = undefined;
                })();
            """,
        }
        for name, script in variants.items():
            with self.subTest(failure=name):
                page, errors = self.new_page(390, 844, scripts=[script])
                self._play_first_to_summary(page)
                s = self.state(page)
                self.assertEqual(s["doneKicker"], "First game complete", f"{name}: the game must still finish")
                self.assertEqual(s["doneTitle"], "You held Harmony above the threat.")
                self.assertEqual(s["turn"], "Turn 2 of 2")
                text = page.inner_text("#first-game").lower()
                for word in ("error", "audio", "failed", "undefined"):
                    self.assertNotIn(word, text, f"{name}: the panel must show no error text ({word})")
                self.assertEqual(page.evaluate("() => document.querySelectorAll('#first-game [role=\"alert\"], #first-game .error, #first-game .is-error').length"), 0)
                self.assertEqual(errors, [], f"{name}: audio failure must not log or throw an error")

    def test_home_screen_start_url_boots_demo_with_safe_area(self):
        page, errors = self.new_page(390, 844)
        manifest = page.evaluate("async () => await (await fetch('manifest.webmanifest')).json()")
        self.assertEqual(manifest["display"], "standalone")
        self.assertEqual(manifest["start_url"], "play.html")
        # Launch the manifest start_url in a fresh iPhone context, as a home-screen tap does.
        ctx = self.browser.new_context(
            viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True, user_agent=IPHONE_UA
        )
        pg = ctx.new_page()
        pg.set_default_timeout(20000)
        errs = []
        pg.on("console", lambda m: errs.append(m.text[:200]) if m.type == "error" else None)
        pg.on("pageerror", lambda e: errs.append("PAGEERROR " + str(e)[:200]))
        pg.goto(self.base + "/" + manifest["start_url"], wait_until="load")
        pg.wait_for_selector('html[data-demo-ready="1"]', timeout=15000)
        pg.evaluate("() => document.fonts.ready")
        pg.wait_for_timeout(600)
        self.addCleanup(ctx.close)
        self.set_insets(pg)
        info = pg.evaluate(
            """() => {
              const rc = (id) => { const r = document.getElementById(id).getBoundingClientRect(); return {t: r.top, b: r.bottom, l: r.left, r: r.right}; };
              const head = document.querySelector('.top').getBoundingClientRect();
              return {
                path: location.pathname, framed: document.documentElement.classList.contains('is-framed'),
                vw: innerWidth, vh: innerHeight, sw: document.documentElement.scrollWidth,
                head: {t: head.top, b: head.bottom, l: head.left, r: head.right},
                brand: document.querySelector('.top .brand').getBoundingClientRect().top,
                play: rc('play-start-btn'), howto: rc('howto-title-btn'),
                ua: navigator.userAgent, capable: (document.querySelector('meta[name="apple-mobile-web-app-capable"]') || {}).content
              };
            }"""
        )
        self.assertTrue(info["path"].endswith("/play.html"), "home-screen start_url must be play.html")
        self.assertFalse(info["framed"], "the start page must not be in embed mode")
        self.assertEqual((info["vw"], info["vh"]), (390, 844), "the start page must fill the screen")
        self.assertLessEqual(info["sw"], 390, "no sideways scroll on launch")
        self.assertIn("iPhone", info["ua"])
        self.assertEqual(info["capable"], "yes", "home-screen launch needs apple-mobile-web-app-capable")
        self.assertLessEqual(info["head"]["t"], 0.5, "the header must reach the top edge")
        self.assertLessEqual(info["head"]["l"], 0.5)
        self.assertGreaterEqual(info["head"]["r"], 389.5, "the header must span the full width")
        self.assertGreaterEqual(info["brand"], SAFE_TOP - 0.5, "the brand must sit below the notch")
        for name in ("play", "howto"):
            r = info[name]
            self.assertGreaterEqual(r["t"], SAFE_TOP - 0.5, f"{name} under the notch")
            self.assertLessEqual(r["b"], 844 - SAFE_BOTTOM + 0.5, f"{name} under the home bar")
        pg.tap("#play-start-btn")
        pg.wait_for_timeout(1200)
        self.assertTrue(pg.evaluate("() => document.documentElement.classList.contains('demo-started')"), "Play must start the demo from the launch page")
        self.assertEqual(pg.evaluate("() => document.getElementById('demo-shell').hidden"), False)
        self.assertEqual(pg.evaluate("() => document.getElementById('first-game').hidden"), True)
        self.assertEqual(errs, [])
        self.assertEqual(errors, [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
