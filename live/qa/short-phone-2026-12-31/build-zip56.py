#!/usr/bin/env python3
"""Build dist/resonance-demo-v56.zip from the v55 itch ZIP and the live files.

v56 holds the 31 December 2026 build (cache v56): the compact HUD on every
phone width, so the pickers, the first Attune cards and the hand header fit
the first screen at 360 x 640 and 375 x 667; the pinned HUD and steps stay on
phones 700 px tall or more. Same 37 files and order as v55. index.html is the
live play.html; sw.js is the live sw.js with play.html changed to index.html
(as in earlier ZIPs). Every other entry equals the repo file of the same name.
"""
import hashlib
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
BASE = ROOT / "dist/resonance-demo-v55.zip"
DST = ROOT / "dist/resonance-demo-v56.zip"
STAMP = (2026, 12, 31, 0, 0, 0)

z55 = zipfile.ZipFile(BASE)
play = (ROOT / "play.html").read_bytes()
sw_live = (ROOT / "sw.js").read_bytes()
new_sw = sw_live.replace(b'"play.html"', b'"index.html"').replace(
    b"play.html and the files", b"index.html and the files"
)
assert b"play.html" not in new_sw, "sw.js still names play.html"
assert new_sw.count(b"index.html") == 4, new_sw.count(b"index.html")
assert b'resonance-offline-v56' in new_sw


def info_like(info, name):
    zi = zipfile.ZipInfo(name, date_time=STAMP)
    zi.compress_type = info.compress_type
    zi.create_system = info.create_system
    zi.external_attr = info.external_attr
    return zi


DST.parent.mkdir(parents=True, exist_ok=True)
with zipfile.ZipFile(DST, "w") as out:
    for info in z55.infolist():
        data = z55.read(info.filename)
        if info.filename == "index.html":
            data = play
        elif info.filename == "sw.js":
            data = new_sw
        out.writestr(info_like(info, info.filename), data)

z56 = zipfile.ZipFile(DST)
assert z56.testzip() is None
n55, n56 = z55.namelist(), z56.namelist()
assert len(n56) == 37 and n56 == n55, (len(n56),)
changed = [n for n in n56 if z55.read(n) != z56.read(n)]
print("entries:", len(n56), "changed:", changed)
assert changed == ["index.html", "sw.js"], changed
assert z56.read("index.html") == play
assert z56.read("sw.js") == new_sw
for name in n56:
    if name in ("index.html", "sw.js"):
        continue
    assert z56.read(name) == (ROOT / name).read_bytes(), name
sw = z56.read("sw.js")
print("index.html", len(play), hashlib.sha256(play).hexdigest())
print("sw.js", len(sw), hashlib.sha256(sw).hexdigest(), "cache v56:", sw.count(b"resonance-offline-v56"))
raw = DST.read_bytes()
print("zip", len(raw), hashlib.sha256(raw).hexdigest())
print("FILES")
for info in z56.infolist():
    d = z56.read(info.filename)
    print("%-34s %8d  %s" % (info.filename, len(d), hashlib.sha256(d).hexdigest()[:16]))
