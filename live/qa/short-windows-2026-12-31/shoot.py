#!/usr/bin/env python3
"""Capture the first demo view and round 1-2 states on short windows, before (v59) and after (v60).

Run from the repo root:  python3 live/qa/short-windows-2026-12-31/shoot.py
Writes before-*.png, after-*.png, metrics-before.json and metrics-after.json in this folder.
The "before" page is the v59 play.html from dist/resonance-demo-v59.zip (index.html);
the "after" page is the working tree play.html.
"""
from __future__ import annotations

import functools
import http.server
import json
import os
import tempfile
import threading
import zipfile
from pathlib import Path

from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
import sys  # noqa: E402

sys.path.insert(0, str(ROOT / "tools"))
import pw_browser  # noqa: E402

# name, width, height, touch, scale
SIZES = (
    ("1280x600", 1280, 600, False, 1),
    ("1024x600", 1024, 600, False, 1),
    ("900x600", 900, 600, False, 1),
    ("768x600", 768, 600, False, 1),
    ("768x650", 768, 650, False, 1),
    ("768x700", 768, 700, False, 1),
    ("360x600", 360, 600, True, 2),
    ("360x640", 360, 640, True, 2),
    ("900x700", 900, 700, False, 1),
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
    return {t: +b.top.toFixed(1), b: +b.bottom.toFixed(1), l: +b.left.toFixed(1), r: +b.right.toFixed(1), h: +b.height.toFixed(1)};
  };
  let barB = 0;
  for (const s of ['.top', '.hud', '#turn-steps']) {
    const e = q(s); if (!e) continue;
    const c = getComputedStyle(e); const b = e.getBoundingClientRect();
    if (c.position !== 'sticky' || c.display === 'none' || !b.height) continue;
    const top = parseFloat(c.top) || 0;
    if (b.top <= top + 1.5) barB = Math.max(barB, +b.bottom.toFixed(1));
  }
  const ck = q('.card-key');
  return {
    vw: innerWidth, vh: innerHeight, sw: document.documentElement.scrollWidth, sy: Math.round(scrollY), barB: barB,
    top: rc('.top'), family: rc('#family-picker'), familyLabel: rc('#family-picker .family-bar-label'),
    familyOpts: rc('#family-picker .family-options'), help: rc('.picker-help'), pill: rc('#howto-picker-btn'),
    mode: rc('#mode-picker'), modeLabel: rc('#mode-picker .family-bar-label'), hud: rc('.hud'), flow: rc('#turn-steps'),
    cardKey: ck && getComputedStyle(ck).display !== 'none' && ck.getBoundingClientRect().height > 0,
    phase: rc('.phase-head'), guide: rc('#first-turn-guide'), guideCompact: rc('#guide-compact'),
    guideOpen: rc('#guide-open'), grid: rc('#attune-grid'), handHead: rc('#hand-zone .zone-head'),
    handTitle: q('#hand-title') ? q('#hand-title').textContent.trim() : '',
    handChip: q('#hand-count') ? q('#hand-count').textContent.trim() : '',
    playBtn: rc('#play-btn'), buyBtn: rc('#buy-btn'), array: rc('#array-cards'), done: rc('#hand-done'),
    hudH: q('.hud') ? +q('.hud').getBoundingClientRect().height.toFixed(1) : null,
    guideH: q('#first-turn-guide') ? +q('#first-turn-guide').getBoundingClientRect().height.toFixed(1) : null,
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
    """A temp site folder with the v59 play.html and symlinks to every other repo entry."""
    tmp = Path(tempfile.mkdtemp(prefix="resonance-v59-"))
    with zipfile.ZipFile(ROOT / "dist/resonance-demo-v59.zip") as z:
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
            site = sites[label]
            handler = functools.partial(Quiet, directory=str(site))
            srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
            threading.Thread(target=srv.serve_forever, daemon=True).start()
            url = f"http://127.0.0.1:{srv.server_address[1]}/play.html"
            out[label] = {}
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
                press(page, "#play-start-btn", touch, 1000)
                rec = {"first": page.evaluate(MEASURE_JS), "errors": errors}
                page.screenshot(path=str(HERE / f"{label}-{name}-first.png"))
                if name in ("1024x600", "768x650", "360x600"):
                    press(page, "#attune-signal", touch, 600)
                    rec["attuned"] = page.evaluate(MEASURE_JS)
                    press(page, "#play-btn", touch, 700)
                    rec["played"] = page.evaluate(MEASURE_JS)
                    press(page, "#buy-btn", touch, 700)
                    rec["round2"] = page.evaluate(MEASURE_JS)
                    page.screenshot(path=str(HERE / f"{label}-{name}-round2.png"))
                    press(page, "#guide-open", touch, 500)
                    rec["tip"] = page.evaluate(MEASURE_JS)
                rec["errors"] = errors
                out[label][name] = rec
                ctx.close()
            srv.shutdown()
            srv.server_close()
        browser.close()
    for label in ("before", "after"):
        (HERE / f"metrics-{label}.json").write_text(json.dumps(out[label], indent=2) + "\n")
    for name, w, h, touch, sat in SIZES:
        for label in ("before", "after"):
            a = out[label][name]["first"]
            fam = a["family"] or {}
            lab = a["familyLabel"] or {}
            grid = a["grid"] or {}
            hand = a["handHead"] or {}
            print(f"{label:6s} {name:9s} sy {a['sy']:4d} head {a['top']['b'] if a['top'] else 0:4.1f} "
                  f"famT {fam.get('t')} labT {lab.get('t')} grid {grid.get('t')}-{grid.get('b')} handT {hand.get('t')} "
                  f"key {'Y' if a['cardKey'] else 'N'} guideH {a['guideH']} hudH {a['hudH']} err {len(out[label][name]['errors'])}")
            if name in ("1024x600", "768x650", "360x600"):
                r = out[label][name]
                print(f"       r2: sy {r['round2']['sy']} guide {r['round2']['guide']['t'] if r['round2']['guide'] else None}-"
                      f"{r['round2']['guide']['b'] if r['round2']['guide'] else None} grid {r['round2']['grid']['t']}-{r['round2']['grid']['b']} "
                      f"tipH {r['tip']['guideH']} tipGridB {r['tip']['grid']['b']}")


if __name__ == "__main__":
    main()
