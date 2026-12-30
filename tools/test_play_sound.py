#!/usr/bin/env python3
"""Browser tests for the demo sound layer in play.html.

The sound layer is made in code: oscillators, one short noise buffer for the
cues and one 8 s looping music buffer, no audio files and no network. This
test spies on the real AudioContext (wrapping its constructor and node
methods) to check what the page schedules:

  - desktop keeps the Display settings bar with the Sound switch next to
    Reduce motion; a phone shows one small Display chip in the header that
    opens the same three switches, and the hero starts at the header edge
  - the Sound switch starts on, and every switch fits 360 x 640 and 390 x 844
  - no AudioContext is made before the first tap or key press; the first tap
    starts it (and a Sound.play call before any tap does nothing); taps on the
    Display chip or its motion and contrast switches do not start audio
  - a quiet 8 s music loop starts on the first tap, loops once under the
    cues, stays low, and follows the Sound switch (mute and unmute)
  - sounds fire on the right events: Attune card tap and guided buy = card
    pick, Play hand = card play, a Harmony gain = Harmony chime, a Dissonance
    rise = threat tick, and the end screen = win or loss
  - every cue lasts under 150 ms and uses at most 3 oscillators
  - the toggle mutes all sounds, an off choice survives a reload, and turning
    it back on brings sounds back
  - the sound layer costs under 1 ms of JavaScript CPU per sound (measured in
    the page with performance.now around 40 calls per sound)
  - no <audio> element is made and no audio file is requested

Run:  python3 tools/test_play_sound.py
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

SOUND_KEY = "resonance-demo-sound"
SOUND_NAMES = ("pick", "play", "harmony", "threat", "win", "loss")
MAX_SOUND_SECONDS = 0.150
MAX_CPU_MS = 1.0

# Wraps the real AudioContext so the test can read every context, oscillator
# start/stop time, frequency ramp and noise buffer the page schedules.
SPY_SCRIPT = r"""
(() => {
  window.__audio = { contexts: 0, events: [], oscs: 0, noises: 0, gains: 0, filters: 0, last: null, loop: null, loopGain: null };
  const Orig = window.AudioContext || window.webkitAudioContext;
  if (!Orig) return;
  function trackParam(param, rec, key) {
    ['setValueAtTime', 'linearRampToValueAtTime', 'exponentialRampToValueAtTime'].forEach((m) => {
      const orig = param[m].bind(param);
      param[m] = function (value, time) { rec[key].push([m, value, time]); return orig(value, time); };
    });
  }
  class SpyAudioContext extends Orig {
    constructor(...args) {
      super(...args);
      window.__audio.contexts++;
      window.__audio.last = this;
    }
    createOscillator() {
      window.__audio.oscs++;
      const n = super.createOscillator();
      const rec = { kind: 'osc', type: null, start: null, stop: null, freq: [] };
      trackParam(n.frequency, rec, 'freq');
      const s = n.start.bind(n);
      n.start = function (w) { rec.start = w; rec.type = n.type; window.__audio.events.push(rec); return s(w); };
      const p = n.stop.bind(n);
      n.stop = function (w) { rec.stop = w; return p(w); };
      return n;
    }
    createBufferSource() {
      window.__audio.noises++;
      const n = super.createBufferSource();
      const rec = { kind: 'noise', start: null, stop: null, bufferDuration: 0, loop: false };
      let dest = null;
      const c = n.connect.bind(n);
      n.connect = function (d) { dest = d; return c(d); };
      const s = n.start.bind(n);
      n.start = function (w) {
        rec.start = w;
        rec.loop = !!n.loop;
        rec.bufferDuration = n.buffer ? n.buffer.duration : 0;
        if (rec.loop && n.buffer) {
          const d = n.buffer.getChannelData(0);
          let peak = 0, sum = 0;
          for (let i = 0; i < d.length; i++) { const v = Math.abs(d[i]); if (v > peak) peak = v; sum += d[i] * d[i]; }
          rec.peak = peak; rec.rms = Math.sqrt(sum / d.length);
          rec.first = d[0]; rec.last = d[d.length - 1];
          window.__audio.loop = rec;
          window.__audio.loopGain = dest;
        }
        window.__audio.events.push(rec);
        return s(w);
      };
      const p = n.stop.bind(n);
      n.stop = function (w) { rec.stop = w; return p(w); };
      return n;
    }
    createGain() { window.__audio.gains++; return super.createGain(); }
    createBiquadFilter() { window.__audio.filters++; return super.createBiquadFilter(); }
  }
  window.AudioContext = SpyAudioContext;
  window.webkitAudioContext = SpyAudioContext;
})();
"""

LAYOUT_JS = r"""() => {
  const rc = (e) => { if (!e) return null; const r = e.getBoundingClientRect();
    return { t: r.top, b: r.bottom, l: r.left, r: r.right, w: r.width, h: r.height }; };
  const bar = document.querySelector('.a11y-bar');
  const box = bar ? bar.querySelector('.a11y-switches') : null;
  const chip = document.getElementById('display-chip');
  const seen = (e) => !!e && getComputedStyle(e).display !== 'none' && getComputedStyle(e).visibility !== 'hidden' && e.getBoundingClientRect().width > 0 && e.getBoundingClientRect().height > 0;
  const sws = [...document.querySelectorAll('.a11y-switch')].map((b) => ({
    id: b.id,
    text: b.innerText.replace(/\s+/g, ' ').trim(),
    role: b.getAttribute('role'),
    checked: b.getAttribute('aria-checked'),
    tag: b.tagName,
    inBar: !!b.closest('.a11y-bar'),
    inSwitches: !!box && b.parentElement === box,
    visible: seen(b),
    rect: rc(b)
  }));
  const toggle = document.getElementById('sound-toggle');
  return {
    vw: innerWidth, vh: innerHeight, scrollY: Math.round(scrollY),
    scrollW: document.documentElement.scrollWidth,
    bar: rc(bar), switches: rc(box), sws,
    barOpen: !!bar && bar.classList.contains('is-open'),
    switchesVisible: seen(box),
    chip: rc(chip), chipVisible: seen(chip),
    chipExpanded: chip ? chip.getAttribute('aria-expanded') : null,
    header: rc(document.querySelector('header.top')),
    brand: rc(document.querySelector('.top .brand')),
    menu: rc(document.querySelector('details.mobile-menu > summary')),
    hero: rc(document.querySelector('.play-hero')),
    toggleCount: document.querySelectorAll('#sound-toggle').length,
    togglePrev: toggle && toggle.previousElementSibling ? toggle.previousElementSibling.id : null,
    hudSound: !!document.querySelector('.shell-top #sound-toggle, .shell-mute, #sound-toggle-text'),
    start: rc(document.getElementById('play-start-btn')),
    howto: rc(document.getElementById('howto-title-btn')),
  };
}"""


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):  # noqa: D401 - keep test output clean
        pass


class SoundLayerTest(unittest.TestCase):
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
    def new_page(self, width, height, touch=False):
        ctx = self.browser.new_context(
            viewport={"width": width, "height": height},
            is_mobile=touch,
            has_touch=touch,
        )
        ctx.add_init_script(SPY_SCRIPT)
        page = ctx.new_page()
        page.set_default_timeout(20000)
        errors = []
        requests = []
        page.on("console", lambda m: errors.append(m.text[:200]) if m.type == "error" else None)
        page.on("pageerror", lambda e: errors.append("PAGEERROR " + str(e)[:200]))
        page.on("request", lambda r: requests.append(r.url))
        page.goto(self.url, wait_until="load")
        page.wait_for_selector('html[data-demo-ready="1"]', timeout=15000)
        page.evaluate("() => document.fonts.ready")
        page.wait_for_timeout(700)
        self.addCleanup(ctx.close)
        return page, errors, requests

    @staticmethod
    def reload(page):
        page.reload(wait_until="load")
        page.wait_for_selector('html[data-demo-ready="1"]', timeout=15000)
        page.evaluate("() => document.fonts.ready")
        page.wait_for_timeout(700)

    @staticmethod
    def audio(page):
        # "events" counts real cue sounds only. "music" counts looping music
        # sources. "unlock" counts the one-sample silent buffer that the first
        # tap plays to unlock iOS audio output.
        return page.evaluate(
            "() => { const ev = window.__audio.events;"
            " const isUnlock = (e) => e.kind === 'noise' && !e.loop && e.bufferDuration <= 0.001;"
            " const unlock = ev.filter(isUnlock);"
            " const music = ev.filter((e) => e.loop);"
            " const cues = ev.filter((e) => !e.loop && !isUnlock(e));"
            " return {contexts: window.__audio.contexts, events: cues.length,"
            " music: music.length, unlock: unlock.length,"
            " last: window.__audio.last ? window.__audio.last.state : null}; }"
        )

    @staticmethod
    def music(page):
        """State of the looping music source and its volume gain (or None)."""
        return page.evaluate(
            "() => { const r = window.__audio.loop; if (!r) return null;"
            " const g = window.__audio.loopGain && window.__audio.loopGain.gain;"
            " return {loop: r.loop, duration: r.bufferDuration, start: r.start, stop: r.stop,"
            " peak: r.peak, rms: r.rms, first: r.first, last: r.last,"
            " gain: g ? g.value : null}; }"
        )

    @staticmethod
    def sounds(page):
        """Turn the spied AudioContext calls into a list of named sounds.

        Oscillators and noise sources that stop at the same time belong to one
        sound (the win chord is three notes with the same stop time).
        """
        events = page.evaluate("() => window.__audio.events")
        # The music loop is not a cue. Drop it and the one-sample silent iOS
        # unlock buffer; neither is a named sound.
        events = [ev for ev in events if not ev.get("loop")]
        events = [ev for ev in events if not (ev["kind"] == "noise" and ev["stop"] is None and ev.get("bufferDuration", 1) <= 0.001)]
        for ev in events:
            if ev["start"] is None or ev["stop"] is None:
                raise AssertionError("audio node was never started and stopped: %r" % (ev,))
        events = sorted(events, key=lambda e: (e["stop"], e["start"]))
        groups = []
        for ev in events:
            if groups and abs(ev["stop"] - groups[-1]["stop"]) < 1e-4:
                groups[-1]["events"].append(ev)
            else:
                groups.append({"stop": ev["stop"], "events": [ev]})
        out = []
        for grp in groups:
            evs = grp["events"]
            start = min(e["start"] for e in evs)
            stop = max(e["stop"] for e in evs)
            name = "?"
            if any(e["kind"] == "noise" for e in evs):
                name = "play"
            elif len(evs) == 3 and all(e["kind"] == "osc" and e["type"] == "triangle" for e in evs):
                name = "win"
            elif len(evs) == 1 and evs[0]["kind"] == "osc":
                e = evs[0]
                f0 = e["freq"][0][1] if e["freq"] else None
                if e["type"] == "sine":
                    name = "harmony"
                elif f0 == 700:
                    name = "pick"
                elif f0 == 150:
                    name = "threat"
                elif f0 == 392:
                    name = "loss"
            out.append({
                "name": name,
                "dur": stop - start,
                "nodes": len(evs),
                "start": start,
                "buffer_dur": max(e.get("bufferDuration", 0) for e in evs),
            })
        out.sort(key=lambda s: s["start"])
        return out

    @staticmethod
    def inside(r, width, height):
        return (
            r is not None
            and r["t"] >= -0.5
            and r["l"] >= -0.5
            and r["b"] <= height + 0.5
            and r["r"] <= width + 0.5
        )

    @staticmethod
    def inside_box(inner, outer):
        return (
            inner["t"] >= outer["t"] - 0.5
            and inner["b"] <= outer["b"] + 0.5
            and inner["l"] >= outer["l"] - 0.5
            and inner["r"] <= outer["r"] + 0.5
        )

    @staticmethod
    def overlap(a, b):
        return not (a["r"] <= b["l"] + 0.5 or b["r"] <= a["l"] + 0.5 or a["b"] <= b["t"] + 0.5 or b["b"] <= a["t"] + 0.5)

    @staticmethod
    def toggle_checked(page):
        return page.get_attribute("#sound-toggle", "aria-checked")

    @staticmethod
    def saved(page):
        return page.evaluate("(k) => window.localStorage.getItem(k)", SOUND_KEY)

    # -------------------------------------------------------------- tests
    def test_switch_sits_next_to_reduce_motion_on_by_default_and_fits(self):
        # Desktop 1280 x 720: the full Display bar shows as before, no chip.
        page, errors, requests = self.new_page(1280, 720, touch=False)
        s = page.evaluate(LAYOUT_JS)
        self.assertFalse(s["chipVisible"], "the phone Display chip must stay hidden on desktop")
        self.assertTrue(s["bar"] and s["bar"]["h"] > 0 and self.inside(s["bar"], 1280, 720), "settings bar must show on the desktop title screen")
        self.assertTrue(s["switchesVisible"] and self.inside_box(s["switches"], s["bar"]), "switch row must sit in the bar")
        self.assertLessEqual(s["hero"]["t"], s["bar"]["b"] + 1, "the hero starts below the desktop bar")
        self.assertEqual(s["toggleCount"], 1, "expected exactly one sound switch")
        self.assertFalse(s["hudSound"], "the old HUD sound button and its label must be gone")
        self.assertEqual([b["id"] for b in s["sws"]], ["motion-toggle", "sound-toggle", "contrast-toggle"])
        self.assertEqual([b["text"] for b in s["sws"]], ["Reduce motion", "Sound", "High contrast"])
        self.assertEqual([b["role"] for b in s["sws"]], ["switch", "switch", "switch"])
        self.assertEqual([b["checked"] for b in s["sws"]], ["false", "true", "false"], "Sound must start on")
        self.assertEqual(s["togglePrev"], "motion-toggle", "Sound must sit next to Reduce motion")
        for b in s["sws"]:
            self.assertEqual(b["tag"], "BUTTON")
            self.assertTrue(b["inBar"] and b["inSwitches"], f"{b['id']} must sit in the Display settings row")
            self.assertTrue(b["visible"] and self.inside(b["rect"], 1280, 720), f"{b['id']} is cut off: {b['rect']}")
            self.assertTrue(self.inside_box(b["rect"], s["switches"]), f"{b['id']} leaves the switch row")
            self.assertGreaterEqual(b["rect"]["h"], 44, f"{b['id']} is too small to tap")
        for i in range(len(s["sws"])):
            for j in range(i + 1, len(s["sws"])):
                self.assertFalse(
                    self.overlap(s["sws"][i]["rect"], s["sws"][j]["rect"]),
                    f"{s['sws'][i]['id']} overlaps {s['sws'][j]['id']}",
                )
        self.assertEqual(errors, [])

        # Phones: one small Display chip in the header, the bar takes no height
        # (the hero starts at the header edge), and the panel opens on tap.
        for width, height in ((390, 844), (360, 640)):
            with self.subTest(size=f"{width}x{height}"):
                page, errors, requests = self.new_page(width, height, touch=True)
                s = page.evaluate(LAYOUT_JS)
                self.assertTrue(s["chipVisible"], "the Display chip must show in the phone header")
                self.assertTrue(self.inside(s["chip"], width, height), "the Display chip must be on screen")
                self.assertGreaterEqual(s["chip"]["h"], 44, "the Display chip must be 44 px or more to tap")
                self.assertFalse(self.overlap(s["chip"], s["brand"]), "the Display chip must not cover the brand")
                self.assertFalse(self.overlap(s["chip"], s["menu"]), "the Display chip must not cover the Menu button")
                self.assertEqual(s["chipExpanded"], "false")
                self.assertFalse(s["barOpen"], "the Display panel starts closed")
                self.assertFalse(s["switchesVisible"], "the phone switches stay in the closed panel")
                self.assertLessEqual(s["bar"]["h"], 0.5, "the phone Display bar must take no height")
                self.assertLessEqual(abs(s["hero"]["t"] - s["header"]["b"]), 0.5, "the hero must start at the header bottom, not 121 px lower")
                self.assertLessEqual(s["scrollW"], width, "page scrolls sideways")
                # On by default: nothing is saved yet and no audio exists before the first tap.
                self.assertEqual(self.toggle_checked(page), "true")
                self.assertIsNone(self.saved(page), "a fresh visit must not save a choice yet")
                a = self.audio(page)
                self.assertEqual((a["contexts"], a["events"], a["music"]), (0, 0, 0), "no audio context or sound before the first tap")
                page.tap("#display-chip")
                page.wait_for_timeout(300)
                o = page.evaluate(LAYOUT_JS)
                self.assertTrue(o["barOpen"], "tapping the Display chip must open the panel")
                self.assertEqual(o["chipExpanded"], "true")
                self.assertTrue(o["switchesVisible"], "the three switches must show in the open panel")
                self.assertTrue(self.inside(o["switches"], width, height), f"the Display panel is cut off: {o['switches']}")
                self.assertEqual([b["id"] for b in o["sws"]], ["motion-toggle", "sound-toggle", "contrast-toggle"])
                self.assertEqual([b["text"] for b in o["sws"]], ["Reduce motion", "Sound", "High contrast"])
                self.assertEqual([b["role"] for b in o["sws"]], ["switch", "switch", "switch"])
                self.assertEqual([b["checked"] for b in o["sws"]], ["false", "true", "false"], "Sound must start on")
                self.assertEqual(o["togglePrev"], "motion-toggle", "Sound must sit next to Reduce motion")
                for b in o["sws"]:
                    self.assertEqual(b["tag"], "BUTTON")
                    self.assertTrue(b["inBar"] and b["inSwitches"], f"{b['id']} must sit in the Display settings panel")
                    self.assertTrue(b["visible"] and self.inside(b["rect"], width, height), f"{b['id']} is cut off: {b['rect']}")
                    self.assertTrue(self.inside_box(b["rect"], o["switches"]), f"{b['id']} leaves the switch panel")
                    self.assertGreaterEqual(b["rect"]["h"], 44, f"{b['id']} is too small to tap")
                for i in range(len(o["sws"])):
                    for j in range(i + 1, len(o["sws"])):
                        self.assertFalse(
                            self.overlap(o["sws"][i]["rect"], o["sws"][j]["rect"]),
                            f"{o['sws'][i]['id']} overlaps {o['sws'][j]['id']}",
                        )
                self.assertLessEqual(o["scrollW"], width, "page scrolls sideways with the panel open")
                self.assertTrue(self.inside(o["start"], width, height), "Play free demo must stay in view")
                self.assertTrue(self.inside(o["howto"], width, height), "How to play must stay in view")
                page.tap("#display-chip")
                page.wait_for_timeout(250)
                c = page.evaluate(LAYOUT_JS)
                self.assertFalse(c["barOpen"], "a second tap on the chip closes the panel")
                self.assertEqual(c["chipExpanded"], "false")
                self.assertFalse(c["switchesVisible"])
                a = self.audio(page)
                self.assertEqual((a["contexts"], a["events"], a["music"]), (0, 0, 0), "the Display chip must not start audio")
                self.assertEqual(page.evaluate("() => document.querySelectorAll('audio').length"), 0)
                bad = [u for u in requests if "/audio/" in u or u.endswith(".mp3") or u.endswith(".ogg")]
                self.assertEqual(bad, [], "the page must not request audio files")
                self.assertEqual(errors, [])

    def test_no_audio_context_before_first_tap_then_starts_after_it(self):
        # Touch: nothing exists on load, a direct play call does nothing, the
        # first tap makes one context, and Attune then plays its card pick.
        page, errors, requests = self.new_page(390, 844, touch=True)
        page.wait_for_timeout(600)
        a = self.audio(page)
        self.assertEqual((a["contexts"], a["events"], a["last"]), (0, 0, None), "no context before the first tap")
        self.assertEqual(page.evaluate("() => typeof window.ResonanceSound"), "object")
        self.assertTrue(page.evaluate("() => window.ResonanceSound.isOn()"), "sound must start on")
        page.evaluate("() => window.ResonanceSound.play('pick')")
        page.wait_for_timeout(150)
        a = self.audio(page)
        self.assertEqual((a["contexts"], a["events"]), (0, 0), "a sound before any tap must stay silent")
        page.tap("#play-start-btn")
        page.wait_for_timeout(350)
        a = self.audio(page)
        self.assertEqual(a["contexts"], 1, "the first tap must start one AudioContext")
        self.assertEqual(a["events"], 0, "starting the demo itself plays no sound")
        self.assertEqual(a["unlock"], 1, "the first tap must play one silent unlock buffer for iOS")
        self.assertEqual(a["music"], 1, "the first tap must start one music loop")
        page.wait_for_function("() => window.__audio.last && window.__audio.last.state === 'running'", timeout=5000)
        page.tap("#attune-signal")
        page.wait_for_timeout(220)
        self.assertEqual([s["name"] for s in self.sounds(page)], ["pick"])
        self.assertEqual(self.audio(page)["contexts"], 1, "only one AudioContext for the whole run")
        self.assertEqual(self.audio(page)["music"], 1, "a cue must not start another music loop")
        bad = [u for u in requests if "/audio/" in u or u.endswith(".mp3") or u.endswith(".ogg")]
        self.assertEqual(bad, [])
        self.assertEqual(errors, [])

        # Keyboard: Enter on Play is also a first gesture and starts audio.
        page2, errors2, _ = self.new_page(390, 844, touch=False)
        self.assertEqual(self.audio(page2)["contexts"], 0, "no context on load (keyboard page)")
        page2.focus("#play-start-btn")
        page2.keyboard.press("Enter")
        page2.wait_for_timeout(800)
        self.assertTrue(page2.evaluate("() => document.documentElement.classList.contains('demo-started')"))
        a2 = self.audio(page2)
        self.assertEqual(a2["contexts"], 1, "a key press on Play must start audio")
        self.assertEqual(a2["events"], 0)
        self.assertEqual(a2["unlock"], 1, "a key press must play the silent unlock buffer too")
        self.assertEqual(a2["music"], 1, "a key press on Play must start the music loop too")
        page2.wait_for_function("() => window.__audio.last && window.__audio.last.state === 'running'", timeout=5000)
        page2.focus("#attune-signal")
        page2.keyboard.press("Enter")
        page2.wait_for_timeout(220)
        self.assertEqual([s["name"] for s in self.sounds(page2)], ["pick"], "Enter on Attune must play the pick sound")
        self.assertEqual(errors2, [])

    def test_sounds_fire_on_the_right_events_win(self):
        page, errors, requests = self.new_page(390, 844, touch=True)
        self.assertEqual(self.audio(page)["contexts"], 0)
        page.tap("#play-start-btn")
        page.wait_for_timeout(1300)
        self.assertEqual(self.audio(page)["contexts"], 1)
        seen = [0]

        def step(action, wait_ms):
            action()
            page.wait_for_timeout(wait_ms)
            all_s = self.sounds(page)
            new = all_s[seen[0]:]
            seen[0] = len(all_s)
            return new

        plays_with_harmony = 0
        for rnd in range(1, 8):
            h_before = int(page.inner_text("#hud-harmony").strip())
            d_before = int(page.inner_text("#hud-dissonance").strip())
            self.assertEqual(int(page.inner_text("#hud-round").strip()), rnd)
            new = step(lambda: page.tap("#attune-harmony" if rnd == 7 else "#attune-signal"), 200)
            self.assertEqual([x["name"] for x in new], ["pick"], f"round {rnd}: Attune card tap")
            self.assertAlmostEqual(new[0]["dur"], 0.07, delta=0.005)
            self.assertEqual(new[0]["nodes"], 1)
            new = step(lambda: page.tap("#play-btn"), 300)
            self.assertGreater(int(page.inner_text("#hud-harmony").strip()), h_before, f"round {rnd}: Play hand gains Harmony")
            plays_with_harmony += 1
            if page.is_visible("#end-screen"):
                self.assertEqual([x["name"] for x in new], ["play", "harmony", "win"], "winning Play hand")
                self.assertEqual(new[0]["nodes"], 1)
                self.assertEqual(new[1]["nodes"], 1)
                self.assertEqual(new[2]["nodes"], 3, "win is a three-note chord")
                break
            self.assertEqual([x["name"] for x in new], ["play", "harmony"], f"round {rnd}: Play hand")
            self.assertAlmostEqual(new[0]["dur"], 0.11, delta=0.006)
            self.assertAlmostEqual(new[1]["dur"], 0.14, delta=0.006)
            self.assertGreaterEqual(new[0]["buffer_dur"], 0.10, "play uses a short noise buffer")
            self.assertLessEqual(new[0]["buffer_dur"], MAX_SOUND_SECONDS)
            new = step(lambda: page.tap("#buy-btn"), 300)
            self.assertEqual(int(page.inner_text("#hud-dissonance").strip()), d_before + 1, f"round {rnd}: Buy ends the round and Dissonance ticks up")
            self.assertEqual([x["name"] for x in new], ["pick", "threat"], f"round {rnd}: Buy card and threat tick")
            self.assertAlmostEqual(new[0]["dur"], 0.07, delta=0.005)
            self.assertAlmostEqual(new[1]["dur"], 0.135, delta=0.006)
        page.wait_for_timeout(450)
        self.assertTrue(page.is_visible("#end-screen"), "the guided line must end on the end screen")
        self.assertEqual(plays_with_harmony, 7)
        all_s = self.sounds(page)
        counts = {k: sum(1 for x in all_s if x["name"] == k) for k in SOUND_NAMES}
        self.assertEqual(counts, {"pick": 13, "play": 7, "harmony": 7, "threat": 6, "win": 1, "loss": 0})
        for x in all_s:
            self.assertIn(x["name"], SOUND_NAMES, f"unknown sound: {x}")
            self.assertLess(x["dur"], MAX_SOUND_SECONDS, f"{x['name']} ran {x['dur']:.3f} s")
            self.assertLessEqual(x["nodes"], 3, f"{x['name']} uses too many oscillators: {x['nodes']}")
        self.assertEqual(self.audio(page)["contexts"], 1)
        self.assertEqual(self.audio(page)["music"], 1, "one music loop for the whole run")
        self.assertEqual(page.evaluate("() => document.querySelectorAll('audio').length"), 0, "no <audio> element may be made")
        bad = [u for u in requests if "/audio/" in u or u.endswith(".mp3") or u.endswith(".ogg")]
        self.assertEqual(bad, [], "no audio file may be requested")
        self.assertEqual(errors, [])

    def test_loss_plays_pick_threat_and_loss_not_win(self):
        page, errors, _ = self.new_page(360, 640, touch=True)
        page.tap("#play-start-btn")
        page.wait_for_timeout(1300)
        seen = [0]

        def step(action, wait_ms):
            action()
            page.wait_for_timeout(wait_ms)
            all_s = self.sounds(page)
            new = all_s[seen[0]:]
            seen[0] = len(all_s)
            return new

        for rnd in range(1, 8):
            d_before = int(page.inner_text("#hud-dissonance").strip())
            new = step(lambda: page.tap("#attune-harmony"), 230)  # wrong Attune for CREW
            names = [x["name"] for x in new]
            self.assertEqual(int(page.inner_text("#hud-dissonance").strip()), min(9, d_before + 1), f"round {rnd}: wrong Attune raises Dissonance")
            if "loss" in names:
                self.assertEqual(names, ["pick", "threat", "loss"], "losing Attune tap")
                self.assertAlmostEqual(new[2]["dur"], 0.14, delta=0.006)
                break
            self.assertEqual(names, ["pick", "threat"], f"round {rnd}: wrong Attune tap")
            new = step(lambda: page.tap("#attune-signal"), 200)
            self.assertEqual([x["name"] for x in new], ["pick"], f"round {rnd}: correct Attune tap")
            h_before = int(page.inner_text("#hud-harmony").strip())
            new = step(lambda: page.tap("#play-btn"), 300)
            self.assertEqual([x["name"] for x in new], ["play", "harmony"], f"round {rnd}: Play hand")
            self.assertGreater(int(page.inner_text("#hud-harmony").strip()), h_before)
            new = step(lambda: page.tap("#buy-btn"), 300)
            self.assertEqual([x["name"] for x in new], ["pick", "threat"], f"round {rnd}: Buy ends the round and Dissonance ticks up")
        page.wait_for_timeout(450)
        self.assertTrue(page.is_visible("#end-screen"), "the loss must end on the end screen")
        all_s = self.sounds(page)
        counts = {k: sum(1 for x in all_s if x["name"] == k) for k in SOUND_NAMES}
        self.assertEqual(counts, {"pick": 13, "play": 4, "harmony": 4, "threat": 9, "win": 0, "loss": 1})
        for x in all_s:
            self.assertLess(x["dur"], MAX_SOUND_SECONDS, f"{x['name']} ran {x['dur']:.3f} s")
        self.assertEqual(self.audio(page)["music"], 1, "one music loop for the whole loss run")
        self.assertEqual(errors, [])

    @staticmethod
    def open_display(page, touch):
        """Open the phone Display chip when it shows; desktop needs nothing."""
        shown = page.evaluate(
            "() => { const c = document.getElementById('display-chip');"
            " return !!c && getComputedStyle(c).display !== 'none' && c.getBoundingClientRect().width > 0; }"
        )
        if shown and not page.evaluate("() => document.querySelector('.a11y-bar').classList.contains('is-open')"):
            if touch:
                page.tap("#display-chip")
            else:
                page.click("#display-chip")
            page.wait_for_timeout(250)

    def test_toggle_mutes_all_sounds_and_off_choice_survives_reload(self):
        page, errors, _ = self.new_page(390, 844, touch=False)
        self.assertEqual(self.toggle_checked(page), "true")
        self.assertIsNone(self.saved(page))
        self.assertEqual(self.audio(page)["contexts"], 0)
        # Open the Display chip (no audio), then Enter turns Sound off with no context made.
        self.open_display(page, touch=False)
        page.focus("#sound-toggle")
        page.keyboard.press("Enter")
        page.wait_for_timeout(180)
        self.assertEqual(self.toggle_checked(page), "false", "Enter on the switch must turn Sound off")
        self.assertEqual(self.saved(page), "off", "the off choice must be saved")
        a = self.audio(page)
        self.assertEqual((a["contexts"], a["events"], a["music"]), (0, 0, 0), "turning Sound off must not start audio")
        # Space turns it on (one context and the music loop), Enter turns it off
        # again and the music gain drops to zero.
        page.keyboard.press("Space")
        page.wait_for_timeout(900)
        self.assertEqual(self.toggle_checked(page), "true", "Space on the switch must turn Sound on")
        self.assertEqual(self.saved(page), "on")
        a = self.audio(page)
        self.assertEqual(a["contexts"], 1, "turning Sound on must start audio")
        self.assertEqual((a["events"], a["music"]), (0, 1), "the switch plays no cue but starts the music loop")
        m = self.music(page)
        self.assertTrue(m["loop"])
        self.assertGreater(m["gain"], 0.05, "music must be audible after the fade in")
        page.keyboard.press("Enter")
        page.wait_for_timeout(300)
        self.assertEqual(self.toggle_checked(page), "false")
        self.assertEqual(self.saved(page), "off")
        self.assertLessEqual(self.music(page)["gain"], 0.001, "Sound off must mute the music loop")
        # Reload: the saved off choice stays, the panel is closed, and a full run stays silent.
        self.reload(page)
        self.assertEqual(self.toggle_checked(page), "false", "the off choice must survive a reload")
        self.assertEqual(self.saved(page), "off")
        self.assertFalse(page.evaluate("() => document.querySelector('.a11y-bar').classList.contains('is-open')"), "the Display panel starts closed after reload")
        a = self.audio(page)
        self.assertEqual((a["contexts"], a["events"], a["music"]), (0, 0, 0), "no context before the first tap after reload")
        page.click("#play-start-btn")
        page.wait_for_timeout(1200)
        for i in range(1, 8):
            page.click("#attune-harmony" if i == 7 else "#attune-signal")
            page.wait_for_timeout(150)
            page.click("#play-btn")
            page.wait_for_timeout(270)
            if page.is_visible("#end-screen"):
                break
            page.click("#buy-btn")
            page.wait_for_timeout(270)
        page.wait_for_timeout(500)
        self.assertTrue(page.is_visible("#end-screen"), "the muted run must still finish")
        a = self.audio(page)
        self.assertEqual(a["contexts"], 0, "no AudioContext may be made while Sound is off")
        self.assertEqual((a["music"], self.sounds(page)), (0, []), "Sound off must mute every cue and the music in a full run")
        # Turn Sound on from the end screen: open the chip, tap Sound; audio and music start.
        page.locator("#display-chip").scroll_into_view_if_needed()
        page.wait_for_timeout(200)
        self.open_display(page, touch=False)
        page.click("#sound-toggle")
        page.wait_for_timeout(900)
        self.assertEqual(self.toggle_checked(page), "true")
        self.assertEqual(self.saved(page), "on")
        a = self.audio(page)
        self.assertEqual((a["contexts"], a["events"], a["music"]), (1, 0, 1), "turning Sound on must start audio and the music loop")
        self.assertGreater(self.music(page)["gain"], 0.05, "turning Sound on must unmute the music loop")
        page.click("#display-chip")
        page.wait_for_timeout(200)
        page.click("#end-play-again")
        page.wait_for_timeout(900)
        page.click("#attune-signal")
        page.wait_for_timeout(220)
        self.assertEqual([x["name"] for x in self.sounds(page)], ["pick"], "sound must play again after turning Sound on")
        self.assertEqual(self.audio(page)["music"], 1, "the same single music loop keeps playing")
        # Reload with the saved on choice: starts on, still silent until the first tap.
        self.reload(page)
        self.assertEqual(self.toggle_checked(page), "true", "the on choice must survive a reload")
        self.assertEqual(self.saved(page), "on")
        a = self.audio(page)
        self.assertEqual((a["contexts"], a["events"], a["music"]), (0, 0, 0), "no context before the first tap after reload")
        page.click("#play-start-btn")
        page.wait_for_timeout(1500)
        a = self.audio(page)
        self.assertEqual((a["contexts"], a["music"]), (1, 1))
        page.click("#attune-signal")
        page.wait_for_timeout(220)
        self.assertEqual([x["name"] for x in self.sounds(page)], ["pick"])
        self.assertEqual(errors, [])

    def test_music_bed_is_one_quiet_loop_that_follows_sound(self):
        page, errors, requests = self.new_page(390, 844, touch=True)
        # Nothing exists before the first tap.
        a = self.audio(page)
        self.assertEqual((a["contexts"], a["events"], a["music"]), (0, 0, 0), "no audio before the first tap")
        # Opening the Display panel and changing Reduce motion and High contrast
        # is not a game tap: no AudioContext and no music start.
        page.tap("#display-chip")
        page.wait_for_timeout(300)
        page.tap("#motion-toggle")
        page.wait_for_timeout(200)
        page.tap("#contrast-toggle")
        page.wait_for_timeout(200)
        page.tap("#contrast-toggle")
        page.wait_for_timeout(200)
        page.tap("#motion-toggle")
        page.wait_for_timeout(200)
        page.tap("#display-chip")
        page.wait_for_timeout(250)
        a = self.audio(page)
        self.assertEqual((a["contexts"], a["events"], a["music"]), (0, 0, 0), "Display options must not start audio")
        # First real tap: one context, one unlock buffer, one looping music source, no cue.
        page.tap("#play-start-btn")
        page.wait_for_timeout(1600)
        page.wait_for_function("() => window.__audio.last && window.__audio.last.state === 'running'", timeout=5000)
        a = self.audio(page)
        self.assertEqual((a["contexts"], a["unlock"], a["events"], a["music"]), (1, 1, 0, 1), "the first tap starts one music loop and no cue")
        m = self.music(page)
        self.assertTrue(m["loop"], "the music source must loop")
        self.assertAlmostEqual(m["duration"], 8.0, delta=0.01, msg="one short 8 s loop")
        self.assertIsNone(m["stop"], "the music loop is not scheduled to stop")
        self.assertLess(abs(m["first"]), 0.001, "the loop starts at silence")
        self.assertLess(abs(m["last"]), 0.001, "the loop ends at silence, so the join has no click")
        self.assertGreater(m["peak"], 0.05)
        self.assertLess(m["peak"], 0.6, "the music buffer must stay quiet")
        self.assertLess(m["rms"], 0.25, "the music buffer must stay quiet")
        self.assertGreater(m["gain"], 0.05, "music must be audible after the fade in")
        self.assertLessEqual(m["gain"], 0.2, "music volume must stay low under the cues")
        # The six cues play over the same single loop.
        page.tap("#attune-signal")
        page.wait_for_timeout(230)
        self.assertEqual([s["name"] for s in self.sounds(page)], ["pick"])
        a = self.audio(page)
        self.assertEqual((a["contexts"], a["music"]), (1, 1), "a cue must not start another music loop")
        # Mute with the existing Sound switch (inside the phone Display panel).
        page.evaluate("() => scrollTo(0, 0)")
        page.wait_for_timeout(300)
        page.tap("#display-chip")
        page.wait_for_timeout(300)
        page.tap("#sound-toggle")
        page.wait_for_timeout(300)
        self.assertEqual(self.toggle_checked(page), "false")
        self.assertLessEqual(self.music(page)["gain"], 0.001, "Sound off must mute the music loop")
        self.assertEqual(self.audio(page)["contexts"], 1, "muting must not make a new AudioContext")
        # While Sound is off, the turn's cues stay silent and the loop stays muted.
        page.tap("#display-chip")
        page.wait_for_timeout(250)
        before = len(self.sounds(page))
        page.locator("#play-btn").scroll_into_view_if_needed()
        page.tap("#play-btn")
        page.wait_for_timeout(300)
        page.tap("#buy-btn")
        page.wait_for_timeout(300)
        self.assertEqual(len(self.sounds(page)), before, "Sound off must mute the cues too")
        self.assertLessEqual(self.music(page)["gain"], 0.001, "the loop stays muted while Sound is off")
        self.assertEqual(int(page.inner_text("#hud-round").strip()), 2, "the muted turn must still move to round 2")
        # Unmute: the same loop ramps back up and cues work again.
        page.evaluate("() => scrollTo(0, 0)")
        page.wait_for_timeout(300)
        page.tap("#display-chip")
        page.wait_for_timeout(300)
        page.tap("#sound-toggle")
        page.wait_for_timeout(900)
        self.assertEqual(self.toggle_checked(page), "true")
        self.assertGreater(self.music(page)["gain"], 0.05, "Sound on must unmute the same music loop")
        a = self.audio(page)
        self.assertEqual((a["contexts"], a["music"]), (1, 1), "unmuting must reuse the one loop and context")
        page.tap("#display-chip")
        page.wait_for_timeout(250)
        page.tap("#attune-signal")
        page.wait_for_timeout(230)
        self.assertEqual(self.sounds(page)[-1]["name"], "pick", "cues must play again after unmuting")
        bad = [u for u in requests if "/audio/" in u or u.endswith(".mp3") or u.endswith(".ogg")]
        self.assertEqual(bad, [], "the music bed must not request an audio file")
        self.assertEqual(page.evaluate("() => document.querySelectorAll('audio').length"), 0, "no <audio> element")
        self.assertEqual(errors, [])

    def test_sound_layer_cpu_and_tiny_node_graph(self):
        page, errors, _ = self.new_page(390, 844, touch=True)
        page.tap("#play-start-btn")
        page.wait_for_timeout(900)
        nodes = page.evaluate(
            """() => {
              const A = window.__audio;
              const out = {};
              for (const n of ['pick', 'play', 'harmony', 'threat', 'win', 'loss']) {
                A.events.length = 0;
                const b = { o: A.oscs, no: A.noises, g: A.gains, f: A.filters };
                window.ResonanceSound.play(n);
                out[n] = { osc: A.oscs - b.o, noise: A.noises - b.no, gain: A.gains - b.g, filter: A.filters - b.f };
              }
              return out;
            }"""
        )
        one_osc = {"osc": 1, "noise": 0, "gain": 1, "filter": 0}
        for name in ("pick", "harmony", "threat", "loss"):
            self.assertEqual(nodes[name], one_osc, f"{name} must be one oscillator and one gain")
        self.assertEqual(nodes["play"], {"osc": 0, "noise": 1, "gain": 1, "filter": 1}, "play must be one noise source, one filter and one gain")
        self.assertEqual(nodes["win"], {"osc": 3, "noise": 0, "gain": 3, "filter": 0}, "win must be three short notes")
        # JavaScript CPU per sound: warm up, pause, then 40 calls per sound, twice.
        timing = page.evaluate(
            """async () => {
              const names = ['pick', 'play', 'harmony', 'threat', 'win', 'loss'];
              const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
              const out = {};
              for (const n of names) {
                for (let i = 0; i < 8; i++) window.ResonanceSound.play(n);
                await sleep(220);
                const runs = [];
                for (let k = 0; k < 2; k++) {
                  const t0 = performance.now();
                  for (let i = 0; i < 40; i++) window.ResonanceSound.play(n);
                  runs.push((performance.now() - t0) / 40);
                }
                out[n] = Math.min(runs[0], runs[1]);
              }
              return out;
            }"""
        )
        for name in SOUND_NAMES:
            self.assertLess(
                timing[name], MAX_CPU_MS,
                f"{name} costs {timing[name]:.3f} ms of CPU per sound (must be under {MAX_CPU_MS} ms)",
            )
        # Every sound created during the timing loop is still short.
        all_s = self.sounds(page)
        self.assertGreater(len(all_s), 0)
        for x in all_s:
            self.assertLess(x["dur"], MAX_SOUND_SECONDS, f"{x['name']} ran {x['dur']:.3f} s")
        self.assertEqual(page.evaluate("() => document.querySelectorAll('audio').length"), 0)
        self.assertEqual(errors, [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
