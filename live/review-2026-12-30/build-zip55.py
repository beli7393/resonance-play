#!/usr/bin/env python3
"""Build dist/resonance-demo-v55.zip from the v54 itch ZIP and the live files.

v55 holds the 30 December 2026 build (cache v55): the phone Display chip, the
hero at the header edge, and the quiet music bed. Same 37 files and order as
v54. index.html is the live play.html; sw.js is the live sw.js with play.html
changed to index.html (as in earlier ZIPs). Every other entry equals the repo
file of the same name.
"""
import hashlib
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "docs/launch/itch-store-2026-12-27/resonance-demo-v54.zip"
DST = ROOT / "dist/resonance-demo-v55.zip"
STAMP = (2026, 12, 30, 0, 0, 0)

z54 = zipfile.ZipFile(BASE)
play = (ROOT / "play.html").read_bytes()
sw_live = (ROOT / "sw.js").read_bytes()
new_sw = sw_live.replace(b'"play.html"', b'"index.html"').replace(
    b"play.html and the files", b"index.html and the files"
)
assert b"play.html" not in new_sw, "sw.js still names play.html"
assert new_sw.count(b"index.html") == 4, new_sw.count(b"index.html")
assert b'resonance-offline-v55' in new_sw


def info_like(info, name):
    zi = zipfile.ZipInfo(name, date_time=STAMP)
    zi.compress_type = info.compress_type
    zi.create_system = info.create_system
    zi.external_attr = info.external_attr
    return zi


DST.parent.mkdir(parents=True, exist_ok=True)
with zipfile.ZipFile(DST, "w") as out:
    for info in z54.infolist():
        data = z54.read(info.filename)
        if info.filename == "index.html":
            data = play
        elif info.filename == "sw.js":
            data = new_sw
        out.writestr(info_like(info, info.filename), data)

z55 = zipfile.ZipFile(DST)
assert z55.testzip() is None
n54, n55 = z54.namelist(), z55.namelist()
assert len(n55) == 37 and n55 == n54, (len(n55),)
changed = [n for n in n55 if z54.read(n) != z55.read(n)]
print("entries:", len(n55), "changed:", changed)
assert changed == ["index.html", "sw.js"], changed
assert z55.read("index.html") == play
assert z55.read("sw.js") == new_sw
for name in n55:
    if name in ("index.html", "sw.js"):
        continue
    assert z55.read(name) == (ROOT / name).read_bytes(), name
sw = z55.read("sw.js")
print("index.html", len(play), hashlib.sha256(play).hexdigest())
print("sw.js", len(sw), hashlib.sha256(sw).hexdigest(), "cache v55:", sw.count(b"resonance-offline-v55"))
raw = DST.read_bytes()
print("zip", len(raw), hashlib.sha256(raw).hexdigest())
print("FILES")
for info in z55.infolist():
    d = z55.read(info.filename)
    print("%-34s %8d  %s" % (info.filename, len(d), hashlib.sha256(d).hexdigest()[:16]))
