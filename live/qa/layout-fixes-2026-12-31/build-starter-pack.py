#!/usr/bin/env python3
"""Rebuild resonance-free-starter-pack.zip with the current First Signal A4 PDF.

The 30 December 2026 rebuild of Resonance_First_Signal_Starter_Pack.pdf (5
pages A4, 169,811 B) was not copied into the free starter pack ZIP, so the ZIP
still held the earlier A4 file (169,273 B). This script keeps every other
entry byte for byte and the same 16 names, order and fixed time (27 December
2026 00:00), and swaps only first-signal-demo-a4.pdf for the current A4 PDF.
"""
import hashlib
import os
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
ZIP = ROOT / "resonance-free-starter-pack.zip"
A4 = ROOT / "Resonance_First_Signal_Starter_Pack.pdf"
ENTRY = "resonance-free-starter-pack/first-signal-demo-a4.pdf"
TMP = ROOT / "resonance-free-starter-pack.zip.new"

before_bytes = ZIP.read_bytes()
before_sha = hashlib.sha256(before_bytes).hexdigest()
a4 = A4.read_bytes()
print("old zip", len(before_bytes), before_sha)
print("new A4", len(a4), hashlib.sha256(a4).hexdigest())

z = zipfile.ZipFile(ZIP)
old = z.read(ENTRY)
print("old A4 in zip", len(old), hashlib.sha256(old).hexdigest())
assert old != a4

with zipfile.ZipFile(TMP, "w") as out:
    for info in z.infolist():
        data = a4 if info.filename == ENTRY else z.read(info.filename)
        zi = zipfile.ZipInfo(info.filename, date_time=info.date_time)
        zi.compress_type = info.compress_type
        zi.create_system = info.create_system
        zi.external_attr = info.external_attr
        zi.comment = info.comment
        out.writestr(zi, data)
z.close()
os.replace(TMP, ZIP)

new_bytes = ZIP.read_bytes()
new_sha = hashlib.sha256(new_bytes).hexdigest()
zn = zipfile.ZipFile(ZIP)
zo = zipfile.ZipFile(__import__("io").BytesIO(before_bytes))
assert zn.testzip() is None
names_new = zn.namelist()
names_old = zo.namelist()
assert len(names_new) == 16 and names_new == names_old
changed = [n for n in names_new if zn.read(n) != zo.read(n)]
print("entries:", len(names_new), "changed:", changed)
assert changed == [ENTRY], changed
assert zn.read(ENTRY) == a4
for n in names_new:
    if n != ENTRY:
        assert zn.read(n) == zo.read(n), n
    info = zn.getinfo(n)
    assert info.date_time == (2026, 12, 27, 0, 0, 0), (n, info.date_time)
    assert info.compress_type == zipfile.ZIP_DEFLATED, n
    assert info.external_attr == 0o151000000, (n, oct(info.external_attr))
print("new zip", len(new_bytes), new_sha, "delta", len(new_bytes) - len(before_bytes))
print("FILES")
for info in zn.infolist():
    d = zn.read(info.filename)
    print("%-58s %8d  %s" % (info.filename, len(d), hashlib.sha256(d).hexdigest()))
