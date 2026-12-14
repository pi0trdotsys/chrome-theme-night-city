"""Sanity checks for the Chrome theme: manifest, referenced images, PNG validity and sizes.

--reproduce additionally runs tools/generate_images.py in a scratch directory and
requires every generated file to be byte-identical (SHA-256) to the committed one.
"""
import hashlib
import json
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent / "theme"
# Sane pixel bounds per image (width, height): max size Chrome handles well.
LIMITS = {
    "theme_frame": (4096, 1024),
    "theme_toolbar": (4096, 1024),
    "theme_tab_background": (4096, 1024),
    "theme_ntp_background": (4096, 2160),
}
REPO = ROOT.parent
GENERATED = [  # every file tools/generate_images.py writes, relative to the repo root
    "theme/images/frame.png",
    "theme/images/ntp_bg.png",
    "theme/images/tab_bg.png",
    "theme/images/toolbar.png",
    "docs/screenshots/new-tab-background.png",
]
errors = []


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def reproduce():
    """Regenerate into a temp dir and compare exact bytes with the committed images."""
    bad = []
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(
            [sys.executable, str(REPO / "tools" / "generate_images.py")],
            cwd=tmp, check=True,
        )
        for rel in GENERATED:
            want, got = sha256(REPO / rel), sha256(Path(tmp) / rel)
            status = "ok" if want == got else "MISMATCH"
            print(f"{status} {rel} committed={want[:16]} regenerated={got[:16]}")
            if want != got:
                bad.append(rel)
    if bad:
        print("ERROR: regenerated images differ from committed ones: " + ", ".join(bad))
        print("Run `python tools/generate_images.py` and commit the result.")
        sys.exit(1)
    print("reproducible OK")
    sys.exit(0)


if "--reproduce" in sys.argv:
    reproduce()

if "--dump" in sys.argv:  # print "file size mode" for every theme image
    for f in sorted((ROOT / "images").glob("*.png")):
        with Image.open(f) as im:
            print(f.name, im.size, im.mode)
    sys.exit(0)


def fail(msg):
    errors.append(msg)


m = json.loads((ROOT / "manifest.json").read_text(encoding="utf-8"))
if m.get("manifest_version") != 3:
    fail("manifest_version must be 3")
for key in ("name", "version"):
    if not str(m.get(key, "")).strip():
        fail(f"missing {key}")
theme = m.get("theme")
if not isinstance(theme, dict):
    fail("missing 'theme' object")
    theme = {}
for key, rel in theme.get("images", {}).items():
    p = ROOT / rel
    if not p.is_file():
        fail(f"{key}: {rel} does not exist")
        continue
    try:
        with Image.open(p) as im:
            im.verify()
        with Image.open(p) as im:
            im.load()
            w, h = im.size
            if im.format != "PNG":
                fail(f"{rel}: not a PNG")
            maxw, maxh = next((v for k, v in LIMITS.items() if key.startswith(k)), (4096, 2160))
            if not (0 < w <= maxw and 0 < h <= maxh):
                fail(f"{rel}: size {w}x{h} out of bounds {maxw}x{maxh}")
            print(f"ok {key}: {rel} {w}x{h} {im.mode}")
    except Exception as e:  # noqa: BLE001
        fail(f"{rel}: invalid image ({e})")

if errors:
    print("\n".join("ERROR: " + e for e in errors))
    sys.exit(1)
print("theme OK")
