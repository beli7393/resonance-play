#!/usr/bin/env python3
"""Build dist/resonance-demo-v60.zip from the v59 itch ZIP and the live files.

v60 holds the 31 December 2026 short-window layout fix (cache v60): windows
under 650 px tall keep the family and mode pickers clear of the sticky header
(or the top edge on phones), fold the guide and both Attune cards whole on the
first screen, and stacked 768 x 700 / 899 x 700 windows get the compact HUD so
the picker box starts 12 px under the header again. Same 37 files and order as
v59. index.html is the live play.html; sw.js is the live sw.js with play.html
changed to index.html (as in earlier ZIPs). Every other entry equals the repo
file of the same name.
"""
import hashlib
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
BASE = ROOT / "dist/resonance-demo-v59.zip"
DST = ROOT / "dist/resonance-demo-v60.zip"
STAMP = (2026, 12, 31, 0, 0, 0)

z59 = zipfile.ZipFile(BASE)
play = (ROOT / "play.html").read_bytes()
sw_live = (ROOT / "sw.js").read_bytes()
new_sw = sw_live.replace(b'"play.html"', b'"index.html"').replace(
    b"play.html and the files", b"index.html and the files"
)
assert b"play.html" not in new_sw, "sw.js still names play.html"
assert new_sw.count(b"index.html") == 4, new_sw.count(b"index.html")
assert b"resonance-offline-v60" in new_sw


def info_like(info, name):
    zi = zipfile.ZipInfo(name, date_time=STAMP)
    zi.compress_type = info.compress_type
    zi.create_system = info.create_system
    zi.external_attr = info.external_attr
    return zi


DST.parent.mkdir(parents=True, exist_ok=True)
with zipfile.ZipFile(DST, "w") as out:
    for info in z59.infolist():
        data = z59.read(info.filename)
        if info.filename == "index.html":
            data = play
        elif info.filename == "sw.js":
            data = new_sw
        out.writestr(info_like(info, info.filename), data)

z60 = zipfile.ZipFile(DST)
assert z60.testzip() is None
n59, n60 = z59.namelist(), z60.namelist()
assert len(n60) == 37 and n60 == n59, (len(n60),)
changed = [n for n in n60 if z59.read(n) != z60.read(n)]
print("entries:", len(n60), "changed:", changed)
assert changed == ["index.html", "sw.js"], changed
assert z60.read("index.html") == play
assert z60.read("sw.js") == new_sw
for name in n60:
    if name in ("index.html", "sw.js"):
        continue
    assert z60.read(name) == (ROOT / name).read_bytes(), name
sw = z60.read("sw.js")
print("index.html", len(play), hashlib.sha256(play).hexdigest())
print("sw.js", len(sw), hashlib.sha256(sw).hexdigest(), "cache v60:", sw.count(b"resonance-offline-v60"))
raw = DST.read_bytes()
print("zip", len(raw), hashlib.sha256(raw).hexdigest())
