#!/usr/bin/env python3
"""Build dist/resonance-demo-v57.zip from the v56 itch ZIP and the live files.

v57 holds the 31 December 2026 layout pass (cache v57): the buy-phase hand
header reads "Played this turn", the How to play pill sits between the two
pickers, and the demo share block shows on screen when the tutorial ends.
Same 37 files and order as v56. index.html is the live play.html; sw.js is the
live sw.js with play.html changed to index.html (as in earlier ZIPs). Every
other entry equals the repo file of the same name.
"""
import hashlib
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
BASE = ROOT / "dist/resonance-demo-v56.zip"
DST = ROOT / "dist/resonance-demo-v57.zip"
STAMP = (2026, 12, 31, 0, 0, 0)

z56 = zipfile.ZipFile(BASE)
play = (ROOT / "play.html").read_bytes()
sw_live = (ROOT / "sw.js").read_bytes()
new_sw = sw_live.replace(b'"play.html"', b'"index.html"').replace(
    b"play.html and the files", b"index.html and the files"
)
assert b"play.html" not in new_sw, "sw.js still names play.html"
assert new_sw.count(b"index.html") == 4, new_sw.count(b"index.html")
assert b"resonance-offline-v57" in new_sw


def info_like(info, name):
    zi = zipfile.ZipInfo(name, date_time=STAMP)
    zi.compress_type = info.compress_type
    zi.create_system = info.create_system
    zi.external_attr = info.external_attr
    return zi


DST.parent.mkdir(parents=True, exist_ok=True)
with zipfile.ZipFile(DST, "w") as out:
    for info in z56.infolist():
        data = z56.read(info.filename)
        if info.filename == "index.html":
            data = play
        elif info.filename == "sw.js":
            data = new_sw
        out.writestr(info_like(info, info.filename), data)

z57 = zipfile.ZipFile(DST)
assert z57.testzip() is None
n56, n57 = z56.namelist(), z57.namelist()
assert len(n57) == 37 and n57 == n56, (len(n57),)
changed = [n for n in n57 if z56.read(n) != z57.read(n)]
print("entries:", len(n57), "changed:", changed)
assert changed == ["index.html", "sw.js"], changed
assert z57.read("index.html") == play
assert z57.read("sw.js") == new_sw
for name in n57:
    if name in ("index.html", "sw.js"):
        continue
    assert z57.read(name) == (ROOT / name).read_bytes(), name
sw = z57.read("sw.js")
print("index.html", len(play), hashlib.sha256(play).hexdigest())
print("sw.js", len(sw), hashlib.sha256(sw).hexdigest(), "cache v57:", sw.count(b"resonance-offline-v57"))
raw = DST.read_bytes()
print("zip", len(raw), hashlib.sha256(raw).hexdigest())
