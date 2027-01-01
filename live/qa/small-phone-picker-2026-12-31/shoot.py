#!/usr/bin/env python3
"""Capture the first demo view on small phones before (v60) and after (v61).

Run from the repo root:  python3 live/qa/small-phone-picker-2026-12-31/shoot.py
Writes before-*.png, after-*.png, metrics-before.json and metrics-after.json in
this folder. The "before" page is the v60 play.html from
dist/resonance-demo-v60.zip (index.html); the "after" page is the working tree
play.html. Phones use DPR 2, desktop DPR 1, Chromium 161 headless shell.
"""
from __future__ import annotations

import functools
import http.server
import json
import os
import sys
import tempfile
import threading
import zipfile
from pathlib import Path

from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import pw_browser  # noqa: E402

# name, width, height, touch, scale
SIZES = (
    ("360x568", 360, 568, True, 2),
    ("320x568", 320, 568, True, 2),
    ("414x896", 414, 896, True, 2),
    ("1280x720", 1280, 720, False, 1),
)
PICKED_SIZES = ("360x568", "320x568")

MEASURE_JS = r"""
() => {
  const q = (s) => document.querySelector(s);
  const rc = (s) => {
    const e = typeof s === 'string' ? q(s) : s;
    if (!e) return null;
    const b = e.getBoundingClientRect();
    const c = getComputedStyle(e);
    if (e.hidden || c.display === 'none' || c.visibility === 'hidden' || (!b.width && !b.height)) return null;
    return {t: +b.top.toFixed(1), b: +b.bottom.toFixed(1), l: +b.left.toFixed(1), r: +b.right.toFixed(1), h: +b.height.toFixed(1)};
  };
  const tr = (s) => {
    const e = typeof s === 'string' ? q(s) : s;
    if (!e) return null;
    const r = document.createRange();
    r.selectNodeContents(e);
    const b = r.getBoundingClientRect();
    return {t: +b.top.toFixed(1), b: +b.bottom.toFixed(1), l: +b.left.toFixed(1), r: +b.right.toFixed(1)};
  };
  const card = (id) => {
    const e = q('#' + id);
    const badge = e.querySelector('.family-picked');
    const shown = getComputedStyle(badge).display !== 'none';
    return {
      box: rc(e), name: rc(e.querySelector('.family-name')), nameText: tr(e.querySelector('.family-name')),
      sub: rc(e.querySelector('.family-sub')), subText: tr(e.querySelector('.family-sub')),
      badge: shown ? rc(badge) : null, badgeText: shown ? tr(badge) : null,
      pressed: e.getAttribute('aria-pressed'),
    };
  };
  return {
    vw: innerWidth, vh: innerHeight, sw: document.documentElement.scrollWidth, sy: Math.round(scrollY),
    top: rc('.top'), family: rc('#family-picker'), familyLabel: rc('#family-picker .family-bar-label'),
    familyLabelText: tr('#family-picker .family-bar-label'), familyOpts: rc('#family-picker .family-options'),
    help: rc('.picker-help'), pill: rc('#howto-picker-btn'),
    mode: rc('#mode-picker'), modeLabel: rc('#mode-picker .family-bar-label'),
    modeLabelText: tr('#mode-picker .family-bar-label'), modeOpts: rc('#mode-picker .family-options'),
    hud: rc('.hud'), flow: rc('#turn-steps'), phase: rc('.phase-head'), guide: rc('#first-turn-guide'),
    grid: rc('#attune-grid'), handHead: rc('#hand-zone .zone-head'),
    cards: {crew: card('pick-crew'), architect: card('pick-architect'), solo: card('pick-solo'), duo: card('pick-duo')},
  };
}
"""


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def press(page, sel, touch, wait=450):
    (page.tap if touch else page.click)(sel)
    page.wait_for_timeout(wait)


def before_site():
    """A temp site folder with the v60 play.html and symlinks to other repo entries."""
    tmp = Path(tempfile.mkdtemp(prefix="resonance-v60-"))
    with zipfile.ZipFile(ROOT / "dist/resonance-demo-v60.zip") as z:
        (tmp / "play.html").write_bytes(z.read("index.html"))
    for entry in ROOT.iterdir():
        if entry.name in ("play.html", "public", "live", "dist"):
            continue
        os.symlink(entry, tmp / entry.name)
    return tmp


def main():
    sites = {"before": before_site(), "after": ROOT}
    out = {}
    with sync_playwright() as pw:
        browser = pw_browser.launch(pw)
        for label in ("before", "after"):
            handler = functools.partial(Quiet, directory=str(sites[label]))
            srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
            threading.Thread(target=srv.serve_forever, daemon=True).start()
            url = f"http://127.0.0.1:{srv.server_address[1]}/play.html"
            out[label] = {}
            for name, w, h, touch, scale in SIZES:
                ctx = browser.new_context(
                    viewport={"width": w, "height": h}, is_mobile=touch, has_touch=touch,
                    device_scale_factor=scale,
                )
                page = ctx.new_page()
                page.set_default_timeout(20000)
                errors = []
                page.on("console", lambda m: errors.append(m.text[:200]) if m.type == "error" else None)
                page.on("pageerror", lambda e: errors.append("PAGEERROR " + str(e)[:200]))
                page.goto(url, wait_until="load")
                page.wait_for_selector('html[data-demo-ready="1"]', timeout=15000)
                page.evaluate("() => document.fonts.ready")
                page.wait_for_timeout(550)
                press(page, "#play-start-btn", touch, 1000)
                rec = {"first": page.evaluate(MEASURE_JS)}
                page.screenshot(path=str(HERE / f"{label}-{name}-first.png"))
                if label == "after" and name in PICKED_SIZES:
                    press(page, "#pick-architect", touch, 450)
                    press(page, "#pick-duo", touch, 450)
                    rec["picked"] = page.evaluate(MEASURE_JS)
                    page.screenshot(path=str(HERE / f"after-{name}-picked.png"))
                rec["errors"] = errors
                out[label][name] = rec
                ctx.close()
            srv.shutdown()
            srv.server_close()
        browser.close()
    for label in ("before", "after"):
        (HERE / f"metrics-{label}.json").write_text(json.dumps(out[label], indent=2) + "\n")
    for name, w, h, touch, scale in SIZES:
        for label in ("before", "after"):
            a = out[label][name]["first"]
            fam = a["family"] or {}
            lab = a["familyLabelText"] or {}
            mode = a["mode"] or {}
            mopt = a["modeOpts"] or {}
            grid = a["grid"] or {}
            hand = a["handHead"] or {}
            print(f"{label:6s} {name:9s} sy {a['sy']:4d} fam {fam.get('t')}-{fam.get('b')} "
                  f"label {lab.get('t')}-{lab.get('b')} modeEnd {mode.get('b')} "
                  f"grid {grid.get('t')}-{grid.get('b')} handT {hand.get('t')} err {len(out[label][name]['errors'])}")
            for key in ("crew", "architect", "solo", "duo"):
                c = a["cards"][key]
                print(f"       {key:9s} card {c['box']['t']}-{c['box']['b']} name {c['name']['t']}-{c['name']['b']} "
                      f"sub {c['sub']['t']}-{c['sub']['b']} badge {c['badgeText']}")
            if label == "after" and name in PICKED_SIZES:
                p = out[label][name]["picked"]
                print(f"       picked: sy {p['sy']} fam {p['family']['t']}-{p['family']['b']} "
                      f"mode {p['mode']['t']}-{p['mode']['b']} "
                      f"crew {p['cards']['crew']['pressed']} arch {p['cards']['architect']['pressed']} "
                      f"solo {p['cards']['solo']['pressed']} duo {p['cards']['duo']['pressed']}")


if __name__ == "__main__":
    main()
