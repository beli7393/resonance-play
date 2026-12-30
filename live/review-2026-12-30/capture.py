#!/usr/bin/env python3
"""Play the Resonance demo in headless Chromium at 390x844 and 1920x1080.

Uses real clicks (desktop) and real taps (phone context) so focus rings and
scrolling match what a player sees. Captures every screen (title, how to play,
tutorial, full run, shop, win, loss) plus layout and first-load metrics.

  python3 .review-scratch/play.py BASE_URL OUT_DIR LABEL [only390|only1920]
"""
import asyncio
import json
import os
import sys
from playwright.async_api import async_playwright

BASE = sys.argv[1].rstrip("/") + "/"
OUT = sys.argv[2]
LABEL = sys.argv[3] if len(sys.argv) > 3 else "before"
ONLY = sys.argv[4] if len(sys.argv) > 4 else ""

PHONE_UA = ("Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 "
            "(KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1")
CREW_GUIDED = ["signal"] * 6 + ["harmony"]
# Full set kept for the review folder (the rest are extras for my own checks).
KEEP = {
    "title-home", "title-play", "howto",
    "tutorial-pick", "tutorial-attune", "tutorial-log", "tutorial-done",
    "demo-r1-attune", "demo-r1-play", "demo-r1-shop", "demo-r2-next",
    "demo-r3-play", "demo-r4-shop", "demo-r7-play", "demo-win-end",
    "loss-r1-wrong", "loss-end",
}

os.makedirs(OUT, exist_ok=True)


def vp_list():
    out = [("390", {"width": 390, "height": 844}, True), ("1920", {"width": 1920, "height": 1080}, False)]
    if ONLY == "only390":
        return [out[0]]
    if ONLY == "only1920":
        return [out[1]]
    return out


async def snap(page, name, touch, keep_all=False):
    await page.wait_for_timeout(520)
    await page.screenshot(path=os.path.join(OUT, f"{LABEL}-{name}.png"))


async def rect(page, sel):
    return await page.evaluate(
        """(sel) => { const e = document.querySelector(sel); if (!e) return null;
           const r = e.getBoundingClientRect(); const cs = getComputedStyle(e);
           if (cs.display === 'none' || cs.visibility === 'hidden' || e.hidden || (!r.width && !r.height)) return null;
           return {top: Math.round(r.top), bottom: Math.round(r.bottom), left: Math.round(r.left),
                   right: Math.round(r.right), w: Math.round(r.width), h: Math.round(r.height),
                   pos: cs.position}; }""", sel)


async def page_state(page):
    return await page.evaluate(
        """() => ({scrollY: Math.round(scrollY), innerH: innerHeight, innerW: innerWidth,
           docH: document.documentElement.scrollHeight, docW: document.documentElement.scrollWidth,
           active: document.activeElement ? (document.activeElement.id || document.activeElement.tagName) : '',
           title: document.title, url: location.href})""")


async def tap(page, sel, touch):
    """Tap or click like a player: the element must be on screen or Playwright scrolls to it."""
    loc = page.locator(sel).first
    await loc.scroll_into_view_if_needed()
    if touch:
        await loc.tap()
    else:
        await loc.click()
    await page.wait_for_timeout(220)


async def tap_selector_text(page, text, touch):
    loc = page.get_by_text(text, exact=False).first
    await loc.scroll_into_view_if_needed()
    if touch:
        await loc.tap()
    else:
        await loc.click()
    await page.wait_for_timeout(220)


async def wait_ready(page):
    await page.wait_for_function("document.documentElement.getAttribute('data-demo-ready') === '1'", timeout=30000)
    await page.wait_for_timeout(700)


async def collect_load(page):
    return await page.evaluate(
        """() => { const nav = performance.getEntriesByType('navigation')[0] || {};
           const res = performance.getEntriesByType('resource').map(r => ({name: r.name.replace(location.origin + '/', '').split('?')[0], bytes: r.transferSize || 0, decoded: r.decodedBodySize || 0}));
           const total = (nav.transferSize || 0) + res.reduce((a, r) => a + r.bytes, 0);
           return {docBytes: nav.transferSize || 0, docDecoded: nav.decodedBodySize || 0, resources: res, totalTransfer: total,
                   elementCount: document.querySelectorAll('*').length, imgCount: document.images.length}; }""")


async def measure_title(page, tag, metrics):
    m = {}
    m["header"] = await rect(page, "header.top")
    m["a11y"] = await rect(page, ".a11y-bar")
    m["hero"] = await rect(page, ".play-hero")
    m["hero_pill"] = await rect(page, ".play-hero .eyebrow")
    m["hero_title"] = await rect(page, ".play-title")
    m["hero_tagline"] = await rect(page, ".play-tagline")
    m["cta"] = await rect(page, "#play-start-btn")
    m["first_game_btn"] = await rect(page, "#first-game-btn")
    m["howto_btn"] = await rect(page, "#howto-title-btn")
    metrics[tag] = m


async def measure_game(page, tag, metrics, buttons):
    m = {"state": await page_state(page)}
    for b in buttons:
        m[b] = await rect(page, b)
    for s in (".hud", "#turn-steps", "#first-turn-guide", "#turn-feedback", "#card-key", ".phase-head", "#coach", "#coach-pick", ".fg-top", "#fg-done", "#fg-done-title", "#end-screen", "#end-kicker", "#end-title", "#end-result", "#end-play-again", "#attune-grid", "#hand-zone"):
        m[s] = await rect(page, s)
    for s, key in (("#turn-steps", "flowPos"), (".hud", "hudPos"), ("#turn-steps", "flowTop"), (".hud", "hudTop")):
        m[key] = await page.evaluate(
            """(s) => { const e = document.querySelector(s); if (!e) return null; const cs = getComputedStyle(e); const r = e.getBoundingClientRect(); return [cs.position, Math.round(r.top), Math.round(r.bottom)]; }""", s)
    m["phase_title"] = await page.evaluate("document.getElementById('phase-title') ? document.getElementById('phase-title').textContent : ''")
    m["guide_hidden"] = await page.evaluate("document.getElementById('first-turn-guide') ? (document.getElementById('first-turn-guide').hidden || getComputedStyle(document.getElementById('first-turn-guide')).display === 'none') : null")
    m["guide_compact_title"] = await page.evaluate("document.getElementById('guide-compact-title') ? document.getElementById('guide-compact-title').textContent : ''")
    m["demo_shell_class"] = await page.evaluate("document.getElementById('demo-shell') ? document.getElementById('demo-shell').className : ''")
    metrics[tag] = m
    return m


async def run_viewport(browser, name, vp, mobile, results):
    metrics = {}
    logs = []
    ctx = await browser.new_context(
        viewport=vp, device_scale_factor=2, is_mobile=mobile, has_touch=mobile,
        user_agent=(PHONE_UA if mobile else None), reduced_motion="no-preference")
    page = await ctx.new_page()
    page.on("console", lambda m: logs.append({"vp": name, "type": m.type, "text": m.text[:300]}) if m.type in ("error",) else None)
    page.on("pageerror", lambda e: logs.append({"vp": name, "type": "pageerror", "text": str(e)[:400]}))
    page.on("requestfailed", lambda r: logs.append({"vp": name, "type": "requestfailed", "text": r.url[:200]}))

    # ---------- 1. Root home page (authoritative entry) ----------
    await page.goto(BASE + "?cb=" + LABEL + name, wait_until="load", timeout=60000)
    await page.wait_for_timeout(1200)
    await page.screenshot(path=os.path.join(OUT, f"{LABEL}-{name}-title-home.png"))
    metrics[f"{name}-home"] = {
        "state": await page_state(page),
        "header": await rect(page, "header.top"),
        "a11y": await rect(page, ".a11y-bar"),
        "pill": await page.evaluate("(() => { const e = document.querySelector('.hero .eyebrow, .hero-pill, .kicker-pill'); if (!e) return null; const r = e.getBoundingClientRect(); return {top: Math.round(r.top), bottom: Math.round(r.bottom), h: Math.round(r.height)}; })()"),
        "h1": await rect(page, "h1"),
        "hero_cta": await page.evaluate(
            """() => { const a = [...document.querySelectorAll('a')].find(x => /Play the free demo/i.test(x.textContent));
               if (!a) return null; const r = a.getBoundingClientRect(); return {top: Math.round(r.top), bottom: Math.round(r.bottom), text: a.textContent.trim().replace(/\\s+/g,' ').slice(0,80), href: a.getAttribute('href')}; }"""),
        "load": await collect_load(page),
    }

    # ---------- 2. Play page title ----------
    await page.goto(BASE + "play.html?cb=" + LABEL + name, wait_until="load", timeout=60000)
    await wait_ready(page)
    await snap(page, f"{name}-title-play", mobile)
    await measure_title(page, f"{name}-title-play", metrics)
    metrics[f"{name}-title-play"]["docH"] = await page.evaluate("document.documentElement.scrollHeight")
    metrics[f"{name}-title-play"]["load"] = await collect_load(page)

    # How to play panel
    await tap(page, "#howto-title-btn", mobile)
    await snap(page, f"{name}-howto", mobile)
    metrics[f"{name}-howto"] = {"panel": await rect(page, "#howto-panel"), "state": await page_state(page)}
    await tap(page, "#howto-close", mobile)

    # ---------- 3. Tutorial: First game (2 turns) ----------
    await page.evaluate("window.scrollTo(0,0)")
    await page.wait_for_timeout(200)
    await tap(page, "#first-game-btn", mobile)
    await snap(page, f"{name}-tutorial-pick", mobile)
    await measure_game(page, f"{name}-tutorial-pick", metrics, ["#fg-play-btn", "#fg-goal"])
    # Turn 1: pick Tune (second card), Attune Harmony, Play hand, End round
    await tap(page, "#fg-hand .fg-card:nth-child(2)", mobile)
    await snap(page, f"{name}-tutorial-attune", mobile)
    await tap(page, "#fg-attune-harmony", mobile)
    await snap(page, f"{name}-tutorial-play", mobile)
    await tap(page, "#fg-play-btn", mobile)
    await snap(page, f"{name}-tutorial-log", mobile)
    await measure_game(page, f"{name}-tutorial-log", metrics, ["#fg-play-btn", "#fg-end-btn"])
    await tap(page, "#fg-end-btn", mobile)
    await tap(page, "#fg-hand .fg-card:nth-child(1)", mobile)
    await tap(page, "#fg-attune-harmony", mobile)
    await tap(page, "#fg-play-btn", mobile)
    await tap(page, "#fg-end-btn", mobile)
    await snap(page, f"{name}-tutorial-done", mobile)
    metrics[f"{name}-tutorial-done"] = {"state": await page_state(page), "done": await rect(page, "#fg-done"),
                                        "title": await rect(page, "#fg-done-title"), "share": await rect(page, "#share-invite"),
                                        "active": await page.evaluate("document.activeElement.id")}

    # ---------- 4. Full solo CREW run to a win ----------
    await tap(page, "#fg-play-demo", mobile)
    await snap(page, f"{name}-demo-r1-attune", mobile)
    await measure_game(page, f"{name}-demo-r1-attune", metrics, ["#attune-harmony", "#attune-signal", "#play-btn", "#buy-btn"])

    for r in range(1, 8):
        guided = CREW_GUIDED[r - 1]
        await tap(page, "#attune-" + guided, mobile)
        if r in (1, 2, 3, 7):
            await snap(page, f"{name}-demo-r{r}-play", mobile)
        if r == 1:
            await measure_game(page, f"{name}-demo-r1-play", metrics, ["#play-btn", "#buy-btn", "#attune-harmony", "#attune-signal"])
        await tap(page, "#play-btn", mobile)
        if r == 7:
            await snap(page, f"{name}-demo-win-end", mobile)
            m = await measure_game(page, f"{name}-demo-win-end", metrics, ["#end-play-again", "#buy-btn"])
            m.update({"kicker": await page.evaluate("document.getElementById('end-kicker').textContent"),
                      "title": await page.evaluate("document.getElementById('end-title').textContent"),
                      "result": await page.evaluate("document.getElementById('end-result').textContent")})
            break
        if r in (1, 4, 6):
            await snap(page, f"{name}-demo-r{r}-shop", mobile)
        if r == 1:
            await measure_game(page, f"{name}-demo-r1-shop", metrics, ["#buy-btn", "#play-btn"])
        await tap(page, "#buy-btn", mobile)
        if r in (1, 2, 4, 6):
            await snap(page, f"{name}-demo-r{r + 1}-next", mobile)
        if r == 1:
            await measure_game(page, f"{name}-demo-r2-attune", metrics, ["#attune-harmony", "#attune-signal", "#play-btn", "#buy-btn"])
        if r == 2:
            await measure_game(page, f"{name}-demo-r3-attune", metrics, ["#attune-harmony", "#attune-signal", "#play-btn"])
    await ctx.close()

    # ---------- 5. Loss run (fresh context) ----------
    ctx = await browser.new_context(
        viewport=vp, device_scale_factor=2, is_mobile=mobile, has_touch=mobile,
        user_agent=(PHONE_UA if mobile else None), reduced_motion="no-preference")
    page = await ctx.new_page()
    page.on("console", lambda m: logs.append({"vp": name, "type": m.type, "text": m.text[:300]}) if m.type in ("error",) else None)
    page.on("pageerror", lambda e: logs.append({"vp": name, "type": "pageerror", "text": str(e)[:400]}))
    await page.goto(BASE + "play.html?cb=" + LABEL + name + "loss", wait_until="load", timeout=60000)
    await wait_ready(page)
    await tap(page, "#play-start-btn", mobile)
    await snap(page, f"{name}-loss-start", mobile)
    for r in range(1, 8):
        guided = CREW_GUIDED[r - 1]
        wrong = "harmony" if guided == "signal" else "signal"
        await tap(page, "#attune-" + wrong, mobile)
        if r == 1:
            await snap(page, f"{name}-loss-r1-wrong", mobile)
            await measure_game(page, f"{name}-loss-r1-wrong", metrics, ["#coach", "#coach-pick", "#attune-harmony", "#attune-signal"])
            metrics[f"{name}-loss-r1-wrong"]["coach_text"] = await page.evaluate("document.getElementById('coach').textContent")
            metrics[f"{name}-loss-r1-wrong"]["dissonance"] = await page.evaluate("document.getElementById('hud-dissonance').textContent")
        end_visible = await page.evaluate("!document.getElementById('end-screen').hidden")
        if end_visible:
            await snap(page, f"{name}-loss-end", mobile)
            m = await measure_game(page, f"{name}-loss-end", metrics, ["#end-play-again"])
            m.update({"kicker": await page.evaluate("document.getElementById('end-kicker').textContent"),
                      "title": await page.evaluate("document.getElementById('end-title').textContent"),
                      "result": await page.evaluate("document.getElementById('end-result').textContent"),
                      "round": r})
            break
        await tap(page, "#coach-pick", mobile)
        await tap(page, "#play-btn", mobile)
        await tap(page, "#buy-btn", mobile)
    await ctx.close()
    return metrics, logs


async def main():
    results = {"base": BASE, "label": LABEL, "metrics": {}, "logs": []}
    async with async_playwright() as pw:
        browser = await pw.chromium.launch(headless=True, args=["--no-sandbox", "--disable-dev-shm-usage"])
        for name, vp, mobile in vp_list():
            m, logs = await run_viewport(browser, name, vp, mobile, results)
            results["metrics"].update(m)
            results["logs"].extend(logs)
        await browser.close()
    path = os.path.join(OUT, f"metrics-{LABEL}.json")
    if os.path.exists(path):
        try:
            old = json.load(open(path, encoding="utf-8"))
            oldm = old.get("metrics", {})
            oldm.update(results["metrics"])
            results["metrics"] = oldm
            results["logs"] = (old.get("logs", []) + results["logs"])[:400]
        except Exception:
            pass
    with open(path, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=1)
    errs = [l for l in results["logs"] if l["type"] in ("error", "pageerror", "requestfailed")]
    shots = [x for x in os.listdir(OUT) if x.startswith(LABEL + "-")]
    print("saved", path, "shots", len(shots), "errors", len(errs))
    for l in errs[:15]:
        print("  ", l)

asyncio.run(main())
