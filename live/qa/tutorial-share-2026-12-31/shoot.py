#!/usr/bin/env python3
"""Capture the First game done state and its share block, before and after.

Run from the repo root:  python3 live/qa/tutorial-share-2026-12-31/shoot.py before
                         python3 live/qa/tutorial-share-2026-12-31/shoot.py after
Writes <label>-<size>-*.png and metrics-<label>.json in this folder.
"""
from __future__ import annotations

import functools
import http.server
import json
import sys
import threading
from pathlib import Path

from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import pw_browser  # noqa: E402

SIZES = (
    ("360x640", 360, 640, True, 2),
    ("375x667", 375, 667, True, 2),
    ("390x844", 390, 844, True, 2),
    ("900x700", 900, 700, False, 1),
    ("1280x720", 1280, 720, False, 1),
)

MEASURE_JS = r"""
() => {
  const q = (s) => document.querySelector(s);
  const rc = (s) => {
    const e = typeof s === 'string' ? q(s) : s;
    if (!e) return null;
    const b = e.getBoundingClientRect();
    const c = getComputedStyle(e);
    if (e.hidden || c.display === 'none' || c.visibility === 'hidden' || (!b.width && !b.height)) return null;
    return {t: +b.top.toFixed(1), b: +b.bottom.toFixed(1), l: +b.left.toFixed(1), r: +b.right.toFixed(1),
            w: +b.width.toFixed(1), h: +b.height.toFixed(1)};
  };
  const st = (s, props) => {
    const e = typeof s === 'string' ? q(s) : s;
    if (!e) return null;
    const c = getComputedStyle(e);
    const out = {};
    for (const p of props) out[p] = c[p];
    return out;
  };
  const txt = (s) => { const e = q(s); return e ? e.textContent.trim().replace(/\s+/g, ' ') : ''; };
  const BTN = ['backgroundColor', 'backgroundImage', 'color', 'borderTopColor', 'borderTopWidth',
               'boxShadow', 'fontSize', 'fontWeight', 'borderRadius', 'minHeight'];
  return {
    vw: innerWidth, vh: innerHeight, sw: document.documentElement.scrollWidth, sy: Math.round(scrollY),
    rootClass: document.documentElement.className,
    fgKicker: rc('#fg-done-kicker'), fgTitle: rc('#fg-done-title'), fgText: rc('#fg-done-text'),
    fgNext: rc('#fg-done-next'), fgActions: rc('.fg-done-actions'),
    nextGame: rc('#fg-next-game'), playDemo: rc('#fg-play-demo'), backTitle: rc('#fg-back-title'),
    fgPanel: rc('#fg-done'),
    doneTitle: txt('#fg-done-title'), doneNext: txt('#fg-done-next'),
    nextGameText: txt('#fg-next-game'), playDemoText: txt('#fg-play-demo'),
    shareHidden: q('#share-invite').hidden,
    shareSection: rc('#share-invite'), sharePanel: rc('.share-invite-panel'),
    shareKicker: rc('#share-invite .kicker'), shareLine: rc('#share-invite-title'), shareBtn: rc('#share-invite-btn'),
    shareFeedback: txt('#share-invite-feedback'),
    shareText: q('#share-invite-text') ? q('#share-invite-text').value : '',
    shareKickerText: txt('#share-invite .kicker'), shareLineText: txt('#share-invite-title'), shareBtnText: txt('#share-invite-btn'),
    css: {
      nextGame: st('#fg-next-game', BTN), playDemo: st('#fg-play-demo', BTN), backTitle: st('#fg-back-title', BTN),
      shareBtn: st('#share-invite-btn', BTN),
      sharePanel: st('.share-invite-panel', ['backgroundColor', 'backgroundImage', 'boxShadow', 'paddingTop',
                  'paddingBottom', 'paddingLeft', 'borderRadius', 'borderTopWidth', 'borderTopColor']),
      shareKicker: st('#share-invite .kicker', ['fontSize', 'paddingTop', 'paddingBottom', 'backgroundColor',
                    'borderTopColor', 'color']),
      shareLine: st('#share-invite-title', ['fontSize', 'fontWeight', 'lineHeight', 'color']),
    },
  };
}
"""


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def press(page, sel, touch=True, wait=350):
    if touch:
        page.tap(sel)
    else:
        page.click(sel)
    page.wait_for_timeout(wait)


def first_game(page, touch):
    press(page, "#first-game-btn", touch, 800)
    for pick in ("1", "0"):
        press(page, '#fg-hand .fg-card[data-idx="%s"]' % pick, touch, 320)
        press(page, "#fg-attune-harmony", touch, 320)
        press(page, "#fg-play-btn", touch, 420)
        press(page, "#fg-end-btn", touch, 560)
    page.wait_for_timeout(700)


def second_game(page, touch):
    press(page, "#fg-next-game", touch, 800)
    for turn in range(3):
        press(page, '#fg-hand .fg-card[data-idx="1"]', touch, 320)
        press(page, "#fg-attune-harmony" if turn < 2 else "#fg-attune-signal", touch, 320)
        press(page, "#fg-play-btn", touch, 450)
        press(page, "#fg-end-btn", touch, 620)
    page.wait_for_timeout(700)


def main():
    label = sys.argv[1] if len(sys.argv) > 1 else "after"
    if label not in ("before", "after"):
        raise SystemExit("label must be before or after")
    handler = functools.partial(Quiet, directory=str(ROOT))
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{srv.server_address[1]}/play.html"
    out = {}
    with sync_playwright() as pw:
        browser = pw_browser.launch(pw)
        for name, w, h, touch, scale in SIZES:
            ctx = browser.new_context(viewport={"width": w, "height": h}, is_mobile=touch, has_touch=touch,
                                      device_scale_factor=scale)
            page = ctx.new_page()
            page.set_default_timeout(20000)
            errors = []
            page.on("console", lambda m: errors.append(m.text[:200]) if m.type == "error" else None)
            page.on("pageerror", lambda e: errors.append("PAGEERROR " + str(e)[:200]))
            page.goto(url, wait_until="load")
            page.wait_for_selector('html[data-demo-ready="1"]', timeout=15000)
            page.evaluate("() => document.fonts.ready")
            page.wait_for_timeout(550)
            first_game(page, touch)
            rec = {"first_done": page.evaluate(MEASURE_JS), "errors": errors}
            page.screenshot(path=str(HERE / f"{label}-{name}-tut-done.png"))
            if name == "360x640":
                second_game(page, touch)
                rec["second_done"] = page.evaluate(MEASURE_JS)
                page.screenshot(path=str(HERE / f"{label}-{name}-tut2-done.png"))
                press(page, "#fg-back-title", touch, 700)
                rec["after_back"] = page.evaluate(MEASURE_JS)
                page.locator("#share-invite").scroll_into_view_if_needed()
                page.wait_for_timeout(400)
                rec["after_back_scrolled"] = page.evaluate(MEASURE_JS)
                page.screenshot(path=str(HERE / f"{label}-{name}-share-normal.png"))
            rec["errors"] = errors
            out[name] = rec
            ctx.close()
        browser.close()
    srv.shutdown()
    srv.server_close()
    (HERE / f"metrics-{label}.json").write_text(json.dumps(out, indent=2) + "\n")
    for name, rec in out.items():
        a = rec["first_done"]
        print(f"{name}: sy {a['sy']} kicker {a['fgKicker']['t']}-{a['fgKicker']['b']} "
              f"actions {a['fgActions']['t']}-{a['fgActions']['b']} panel {a['sharePanel']['t']}-{a['sharePanel']['b']} "
              f"line {a['shareLine']['t']}-{a['shareLine']['b']} btn {a['shareBtn']['t']}-{a['shareBtn']['b']} "
              f"btnH {a['shareBtn']['h']} btnBg {a['css']['shareBtn']['backgroundColor']} "
              f"nextBg {a['css']['nextGame']['backgroundColor']} err {len(rec['errors'])}")
        if "second_done" in rec:
            b = rec["second_done"]
            print(f"  2nd: sy {b['sy']} kicker {b['fgKicker']['t']}-{b['fgKicker']['b']} "
                  f"panel {b['sharePanel']['t']}-{b['sharePanel']['b']} btn {b['shareBtn']['t']}-{b['shareBtn']['b']} "
                  f"btnBg {b['css']['shareBtn']['backgroundColor']}")
            c = rec["after_back_scrolled"]
            print(f"  back: rootClass '{c['rootClass']}' sharePanel {c['sharePanel']['t']}-{c['sharePanel']['b']} "
                  f"btnBg {c['css']['shareBtn']['backgroundColor']} shadow {c['css']['shareBtn']['boxShadow'][:40]}")


if __name__ == "__main__":
    main()
