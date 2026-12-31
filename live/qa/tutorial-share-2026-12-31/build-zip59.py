#!/usr/bin/env python3
"""Build dist/resonance-demo-v59.zip from the v58 itch ZIP and the live files.

v59 holds the 31 December 2026 tutorial share block fix (cache v59): while a
guided game (First game or Second game) is open, the share block under the
tutorial is a quiet strip with an unfilled Copy demo invite button, so it no
longer competes with the gold Play Second game and Play free demo buttons.
Same 37 files and order as v58. index.html is the live play.html; sw.js is the
live sw.js with play.html changed to index.html (as in earlier ZIPs). Every
other entry equals the repo file of the same name.
"""
import hashlib
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
BASE = ROOT / "dist/resonance-demo-v58.zip"
DST = ROOT / "dist/resonance-demo-v59.zip"
STAMP = (2026, 12, 31, 0, 0, 0)

z58 = zipfile.ZipFile(BASE)
play = (ROOT / "play.html").read_bytes()
sw_live = (ROOT / "sw.js").read_bytes()
new_sw = sw_live.replace(b'"play.html"', b'"index.html"').replace(
    b"play.html and the files", b"index.html and the files"
)
assert b"play.html" not in new_sw, "sw.js still names play.html"
assert new_sw.count(b"index.html") == 4, new_sw.count(b"index.html")
assert b"resonance-offline-v59" in new_sw


def info_like(info, name):
    zi = zipfile.ZipInfo(name, date_time=STAMP)
    zi.compress_type = info.compress_type
    zi.create_system = info.create_system
    zi.external_attr = info.external_attr
    return zi


DST.parent.mkdir(parents=True, exist_ok=True)
with zipfile.ZipFile(DST, "w") as out:
    for info in z58.infolist():
        data = z58.read(info.filename)
        if info.filename == "index.html":
            data = play
        elif info.filename == "sw.js":
            data = new_sw
        out.writestr(info_like(info, info.filename), data)

z59 = zipfile.ZipFile(DST)
assert z59.testzip() is None
n58, n59 = z58.namelist(), z59.namelist()
assert len(n59) == 37 and n59 == n58, (len(n59),)
changed = [n for n in n59 if z58.read(n) != z59.read(n)]
print("entries:", len(n59), "changed:", changed)
assert changed == ["index.html", "sw.js"], changed
assert z59.read("index.html") == play
assert z59.read("sw.js") == new_sw
for name in n59:
    if name in ("index.html", "sw.js"):
        continue
    assert z59.read(name) == (ROOT / name).read_bytes(), name
sw = z59.read("sw.js")
print("index.html", len(play), hashlib.sha256(play).hexdigest())
print("sw.js", len(sw), hashlib.sha256(sw).hexdigest(), "cache v59:", sw.count(b"resonance-offline-v59"))
raw = DST.read_bytes()
print("zip", len(raw), hashlib.sha256(raw).hexdigest())
