#!/usr/bin/env python3
"""Build dist/resonance-demo-v61.zip from the v60 itch ZIP and the live files.

v61 holds the 31 December 2026 small-phone picker fix (cache v61): at 360 x 568
and 320 x 568 the whole family and player pickers stay on screen and tappable,
with the title clear of the Selected badge, and the Attune cards and hand
header still fit under them. Same 37 files and order as v60. index.html is the
live play.html; sw.js is the live sw.js with play.html changed to index.html
(as in earlier ZIPs). Every other entry equals the repo file of the same name.
"""
import hashlib
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
BASE = ROOT / "dist/resonance-demo-v60.zip"
DST = ROOT / "dist/resonance-demo-v61.zip"
STAMP = (2026, 12, 31, 0, 0, 0)

z60 = zipfile.ZipFile(BASE)
play = (ROOT / "play.html").read_bytes()
sw_live = (ROOT / "sw.js").read_bytes()
new_sw = sw_live.replace(b'"play.html"', b'"index.html"').replace(
    b"play.html and the files", b"index.html and the files"
)
assert b"play.html" not in new_sw, "sw.js still names play.html"
assert new_sw.count(b"index.html") == 4, new_sw.count(b"index.html")
assert b"resonance-offline-v61" in new_sw


def info_like(info, name):
    zi = zipfile.ZipInfo(name, date_time=STAMP)
    zi.compress_type = info.compress_type
    zi.create_system = info.create_system
    zi.external_attr = info.external_attr
    return zi


DST.parent.mkdir(parents=True, exist_ok=True)
with zipfile.ZipFile(DST, "w") as out:
    for info in z60.infolist():
        data = z60.read(info.filename)
        if info.filename == "index.html":
            data = play
        elif info.filename == "sw.js":
            data = new_sw
        out.writestr(info_like(info, info.filename), data)

z61 = zipfile.ZipFile(DST)
assert z61.testzip() is None
n60, n61 = z60.namelist(), z61.namelist()
assert len(n61) == 37 and n61 == n60, (len(n61),)
changed = [n for n in n61 if z60.read(n) != z61.read(n)]
print("entries:", len(n61), "changed:", changed)
assert changed == ["index.html", "sw.js"], changed
assert z61.read("index.html") == play
assert z61.read("sw.js") == new_sw
for name in n61:
    if name in ("index.html", "sw.js"):
        continue
    assert z61.read(name) == (ROOT / name).read_bytes(), name
sw = z61.read("sw.js")
print("index.html", len(play), hashlib.sha256(play).hexdigest())
print("sw.js", len(sw), hashlib.sha256(sw).hexdigest(), "cache v61:", sw.count(b"resonance-offline-v61"))
raw = DST.read_bytes()
print("zip", len(raw), hashlib.sha256(raw).hexdigest())
