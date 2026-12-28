#!/usr/bin/env python3
"""Choose the Playwright browser engine for the demo browser tests.

Every demo browser test calls launch(pw) from this file. By default it launches
Chromium. Set RESONANCE_PW_BROWSER=webkit to run the same tests in WebKit, the
Safari engine that ships with Playwright. WebKit launches without the
Chromium-only sandbox flags.

Run one test file in WebKit:  RESONANCE_PW_BROWSER=webkit python3 tools/test_play_sound.py
"""
from __future__ import annotations

import os

ENGINES = ("chromium", "webkit")


def engine_name() -> str:
    name = (os.environ.get("RESONANCE_PW_BROWSER") or "chromium").strip().lower()
    if name not in ENGINES:
        raise SystemExit("RESONANCE_PW_BROWSER must be chromium or webkit, got %r" % name)
    return name


def launch(pw):
    if engine_name() == "webkit":
        return pw.webkit.launch(headless=True)
    return pw.chromium.launch(headless=True, args=["--no-sandbox", "--disable-dev-shm-usage"])
