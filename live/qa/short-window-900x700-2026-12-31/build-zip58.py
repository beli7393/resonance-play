#!/usr/bin/env python3
"""Build dist/resonance-demo-v58.zip from the v57 itch ZIP and the live files.

v58 holds the 31 December 2026 900 x 700 short-window fix (cache v58): on
screens 700 px tall or less of any width the First turn guide starts folded to
its one-line bar, so at 900 x 700 nothing sits under the sticky header and the
pickers, the guide and both Attune cards fit on screen.
Same 37 files and order as v57. index.html is the live play.html; sw.js is the
live sw.js with play.html changed to index.html (as in earlier ZIPs). Every
other entry equals the repo file of the same name.
"""
import hashlib
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
BASE = ROOT / "dist/resonance-demo-v57.zip"
DST = ROOT / "dist/resonance-demo-v58.zip"
STAMP = (2026, 12, 31, 0, 0, 0)

z57 = zipfile.ZipFile(BASE)
play = (ROOT / "play.html").read_bytes()
sw_live = (ROOT / "sw.js").read_bytes()
new_sw = sw_live.replace(b'"play.html"', b'"index.html"').replace(
    b"play.html and the files", b"index.html and the files"
)
assert b"play.html" not in new_sw, "sw.js still names play.html"
assert new_sw.count(b"index.html") == 4, new_sw.count(b"index.html")
assert b"resonance-offline-v58" in new_sw


def info_like(info, name):
    zi = zipfile.ZipInfo(name, date_time=STAMP)
    zi.compress_type = info.compress_type
    zi.create_system = info.create_system
    zi.external_attr = info.external_attr
    return zi


DST.parent.mkdir(parents=True, exist_ok=True)
with zipfile.ZipFile(DST, "w") as out:
    for info in z57.infolist():
        data = z57.read(info.filename)
        if info.filename == "index.html":
            data = play
        elif info.filename == "sw.js":
            data = new_sw
        out.writestr(info_like(info, info.filename), data)

z58 = zipfile.ZipFile(DST)
assert z58.testzip() is None
n57, n58 = z57.namelist(), z58.namelist()
assert len(n58) == 37 and n58 == n57, (len(n58),)
changed = [n for n in n58 if z57.read(n) != z58.read(n)]
print("entries:", len(n58), "changed:", changed)
assert changed == ["index.html", "sw.js"], changed
assert z58.read("index.html") == play
assert z58.read("sw.js") == new_sw
for name in n58:
    if name in ("index.html", "sw.js"):
        continue
    assert z58.read(name) == (ROOT / name).read_bytes(), name
sw = z58.read("sw.js")
print("index.html", len(play), hashlib.sha256(play).hexdigest())
print("sw.js", len(sw), hashlib.sha256(sw).hexdigest(), "cache v58:", sw.count(b"resonance-offline-v58"))
raw = DST.read_bytes()
print("zip", len(raw), hashlib.sha256(raw).hexdigest())
