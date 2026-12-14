"""Sanity checks for the Chrome theme: manifest, referenced images, PNG validity and sizes."""
import json
import sys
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
errors = []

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
