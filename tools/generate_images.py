"""Generate the theme images.

The output is byte-for-byte reproducible on Windows, macOS and Linux with the
pinned Pillow. Everything that used to vary between platforms is pinned here:

* noise: Image.effect_noise() uses the C library rand(), which differs between
  glibc, macOS and MSVC. grain() builds noise from seeded Mersenne Twister
  bytes (Python's random module is specified and identical everywhere).
* randomness: one explicit Random(SEED) instead of the shared global state,
  plus a separate seeded stream for every grain() call.
* floating point: the few values derived with pow() (libm, may differ in the
  last bit) are floored via floor_safe(), which refuses values too close to an
  integer boundary for the result to depend on the last bit.
* fonts: ImageFont.load_default(size) uses the TrueType font bundled inside
  Pillow instead of C:/Windows/Fonts files that only exist on Windows.
* PNG encoding: a single save_png() with no metadata or timestamps and the
  zlib Z_RLE strategy. The match-finding strategies (default, filtered, fixed)
  of Pillow's bundled zlib-ng produce different compressed bytes for identical
  pixels on Linux versus Windows/macOS, at every level except 0. Z_RLE does no
  hash-chain matching and gives identical bytes everywhere, at the cost of
  larger files (about 8.9 MB instead of 6.1 MB for ntp_bg.png).
"""
import math, os, random
from PIL import Image, ImageDraw, ImageFilter, ImageChops, ImageFont

SEED = 2077
rng = random.Random(SEED)
OUT = "theme/images"
os.makedirs(OUT, exist_ok=True)
os.makedirs("docs/screenshots", exist_ok=True)
Y = (252, 238, 9)

_grain_calls = 0


def grain(size, sigma=40):
    """Deterministic gaussian-like noise centred on 128 (replaces Image.effect_noise).

    Averages four uniform byte planes (sd about 37, mean 127.5) and rescales the
    deviation to roughly `sigma` using integer arithmetic only.
    """
    global _grain_calls
    _grain_calls += 1
    r = random.Random(f"{SEED}/grain/{_grain_calls}")
    n = size[0] * size[1]
    planes = [Image.frombytes("L", size, r.randbytes(n)) for _ in range(4)]
    a = ImageChops.add(planes[0], planes[1], scale=2.0)
    b = ImageChops.add(planes[2], planes[3], scale=2.0)
    g = ImageChops.add(a, b, scale=2.0)
    lut = [min(255, max(0, 128 + ((v - 128) * sigma) // 37)) for v in range(256)]
    return g.point(lut).convert("RGB")


def floor_safe(x):
    """int(x) for a pow()-derived float, valid only if the last bit cannot matter."""
    if 0 <= x < 1e-6:  # pow of a non-negative base is never negative: floor is 0
        return 0
    frac = x - math.floor(x)
    if min(frac, 1 - frac) < 1e-6:
        raise ValueError(f"{x!r} too close to an integer boundary for portable flooring")
    return math.floor(x)


def save_png(im, path):
    """Single place for PNG encoding: fixed options, no metadata, no timestamps."""
    im.save(path, format="PNG", compress_level=9, compress_type=3, optimize=False)  # 3 = Z_RLE

def overlay_noise(img, strength=0.12, sigma=50):
    n = grain(img.size, sigma)
    return Image.blend(img, ImageChops.multiply(img, n.point(lambda v: min(255, int(v*1.6)))), strength*4 if strength<0.25 else 1)

def hazard(w, h, stripe=34, c1=Y, c2=(12,12,8)):
    im = Image.new("RGB", (w, h), c2)
    d = ImageDraw.Draw(im)
    for x in range(-h, w + h, stripe * 2):
        d.polygon([(x, h), (x + stripe, h), (x + stripe + h, 0), (x + h, 0)], fill=c1)
    # wear
    n = grain((w, h), 60).point(lambda v: 255 if v > 150 else 0)
    dark = Image.new("RGB", (w, h), (20, 18, 6))
    mask = n.convert("L").point(lambda v: 90 if v else 0)
    im.paste(dark, (0, 0), mask)
    return im

# ---------- NTP background ----------
W, H = 3840, 1440
bg = Image.new("RGB", (W, H))
px = ImageDraw.Draw(bg)
for y in range(H):
    t = y / H
    k = t**2.2
    c = (9 + floor_safe(40 * k), 9 + floor_safe(36 * k), 6 + (2 * y) // H)
    px.line([(0, y), (W, y)], fill=c)

# yellow sun glow
glow = Image.new("RGB", (W, H), (0, 0, 0))
gd = ImageDraw.Draw(glow)
gd.ellipse([W//2 - 800, H - 1200, W//2 + 800, H + 100], fill=(190, 175, 5))
glow = glow.filter(ImageFilter.GaussianBlur(120))
bg = ImageChops.add(bg, glow)
# hard sun disc with cut lines
disc = Image.new("RGB", (W, H), (0, 0, 0))
dd = ImageDraw.Draw(disc)
cx, cy, r = W//2, H - 560, 420
dd.ellipse([cx - r, cy - r, cx + r, cy + r], fill=Y)
for i in range(14):
    yy = cy + 30 + i * 28
    dd.rectangle([cx - r - 5, yy, cx + r + 5, yy + 2 + i], fill=(0, 0, 0))
mask = disc.convert("L").point(lambda v: 255 if v > 5 else 0)
bg.paste(Image.blend(Image.new("RGB", (W, H), (0,0,0)), disc, 0.9), (0,0), mask)

# skyline layers
def skyline(base_y, hmin, hmax, wmin, wmax, color, windows=0.0, seed=0):
    rnd = random.Random(f"{SEED}/skyline/{seed}")
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    x = -20
    while x < W:
        bw = rnd.randint(wmin, wmax)
        bh = int(rnd.randint(hmin, hmax) * 1.7)
        d.rectangle([x, base_y - bh, x + bw, H], fill=color)
        if rnd.random() < 0.35:   # stepped top
            d.rectangle([x + bw//4, base_y - bh - rnd.randint(15, 60), x + bw*3//4, base_y - bh], fill=color)
        if rnd.random() < 0.3:    # antenna
            ax = x + bw//2
            d.rectangle([ax, base_y - bh - rnd.randint(40, 140), ax + 2, base_y - bh], fill=color)
        if windows:
            for wy in range(base_y - bh + 12, base_y - 10, 14):
                for wx in range(x + 8, x + bw - 8, 12):
                    if rnd.random() < windows:
                        col = Y + (255,) if rnd.random() < 0.8 else (0, 240, 255, 255)
                        d.rectangle([wx, wy, wx + 4, wy + 6], fill=col)
        x += bw + rnd.randint(0, 6)
    return layer

for base, hmin, hmax, wmin, wmax, col, win, seed in [
    (H - 120, 180, 430, 50, 120, (28, 26, 8, 255), 0.0, 1),
    (H - 80, 120, 340, 60, 150, (14, 14, 6, 255), 0.05, 2),
    (H - 30, 60, 220, 70, 170, (5, 5, 3, 255), 0.10, 3),
]:
    bg.paste(skyline(base, hmin, hmax, wmin, wmax, col, win, seed), (0, 0), skyline(base, hmin, hmax, wmin, wmax, col, win, seed))

# grid on top area (faint)
gl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
g = ImageDraw.Draw(gl)
for x in range(0, W, 96):
    g.line([(x, 0), (x, H)], fill=(252, 238, 9, 10))
for y in range(0, H, 96):
    g.line([(0, y), (W, y)], fill=(252, 238, 9, 10))
bg.paste(gl, (0, 0), gl)

# hazard band at the bottom
bg.paste(hazard(W, 44, 30), (0, H - 44))
# corner brackets
cb = ImageDraw.Draw(bg)
for (ax, ay, sx, sy) in [(40, 40, 1, 1), (W - 40, 40, -1, 1)]:
    cb.line([(ax, ay), (ax + 120*sx, ay)], fill=Y, width=4)
    cb.line([(ax, ay), (ax, ay + 120*sy)], fill=Y, width=4)
# tiny tech text
# Bundled font (no system fonts): identical glyphs on every platform.
f = ImageFont.load_default(28)
fb = ImageFont.load_default(40)
cb.text((60, 160), "SYS//NETRUNNER  ::  ICE BREAKER ONLINE", font=f, fill=(252, 238, 9))
cb.text((W - 560, 160), "NIGHT CITY  //  NO FUTURE", font=f, fill=(0, 240, 255))
cb.text((60, H - 120), "WAKE THE F*** UP", font=fb, fill=Y)

# chromatic glitch slices
for _ in range(5):
    y0 = rng.randint(300, H - 220)
    hh = rng.randint(4, 18)
    shift = rng.randint(-70, 70)
    strip = bg.crop((0, y0, W, y0 + hh))
    bg.paste(strip, (shift, y0))
    r, gch, b = strip.split()
    tint = Image.merge("RGB", (r.point(lambda v: v), b.point(lambda v: 0), b))
    bg.paste(ImageChops.add(bg.crop((0, y0, W, y0 + hh)), Image.merge("RGB", (Image.new("L", strip.size, 0), strip.split()[1].point(lambda v: v//3), strip.split()[1].point(lambda v: v//5)))), (shift + 8, y0))

# concrete grain + scanlines + vignette
n = grain((W, H), 40)
bg = ImageChops.add(bg, n.point(lambda v: max(0, v - 118) // 4))
sc = Image.new("RGBA", (W, H), (0, 0, 0, 0))
sd = ImageDraw.Draw(sc)
for y in range(0, H, 3):
    sd.line([(0, y), (W, y)], fill=(0, 0, 0, 55))
bg.paste(sc, (0, 0), sc)
vig = Image.new("L", (W, H), 0)
ImageDraw.Draw(vig).ellipse([-W*0.2, -H*0.3, W*1.2, H*1.3], fill=255)
vig = vig.filter(ImageFilter.GaussianBlur(180))
bg = Image.composite(bg, Image.new("RGB", (W, H), (0, 0, 0)), vig.point(lambda v: int(120 + v*0.53)))
save_png(bg, f"{OUT}/ntp_bg.png")

# ---------- frame (tab strip) ----------
FW, FH = 640, 120
fr = Image.new("RGB", (FW, FH), (11, 11, 8))
fr = ImageChops.add(fr, grain((FW, FH), 40).point(lambda v: max(0, v - 120)//3))
d = ImageDraw.Draw(fr)
for _ in range(40):   # scratches
    x = rng.randint(0, FW); y = rng.randint(0, FH)
    d.line([(x, y), (x + rng.randint(10, 60), y + rng.randint(-3, 3))], fill=(34, 32, 10), width=1)
for _ in range(6):    # glitch dashes
    x = rng.randint(0, FW - 60); y = rng.randint(0, FH - 10)
    d.rectangle([x, y, x + rng.randint(10, 50), y + 2], fill=(120, 112, 5))
fr.paste(hazard(FW, 6, 12), (0, FH - 6))
save_png(fr, f"{OUT}/frame.png")

# inactive tab bg
tb = Image.new("RGB", (FW, FH), (22, 21, 6))
tb = ImageChops.add(tb, grain((FW, FH), 40).point(lambda v: max(0, v - 118)//3))
save_png(tb, f"{OUT}/tab_bg.png")

# ---------- toolbar (yellow, worn) ----------
TW, TH = 640, 120
tl = Image.new("RGB", (TW, TH), Y)
nz = grain((TW, TH), 50)
tl = ImageChops.subtract(tl, nz.point(lambda v: max(0, v - 150) // 3))
tl = ImageChops.add(tl, nz.point(lambda v: max(0, 120 - v)//14))
d = ImageDraw.Draw(tl)
for _ in range(18):  # worn paint specks
    x = rng.randint(0, TW); y = rng.randint(0, TH)
    s = rng.randint(1, 3)
    d.rectangle([x, y, x + s, y + rng.randint(0, 2)], fill=(205, 192, 6))
for _ in range(14):   # scratches
    x = rng.randint(0, TW); y = rng.randint(0, TH)
    d.line([(x, y), (x + rng.randint(15, 90), y + rng.randint(-2, 2))], fill=(228, 214, 8), width=1)
save_png(tl, f"{OUT}/toolbar.png")
print("ok")

# ---------- fade the new tab image into the flat page colour ----------
# Chrome fills the space next to a theme background with ntp_background, so the
# edges of the image blend into it instead of showing as hard bars.
ntp = Image.open(f"{OUT}/ntp_bg.png").convert("RGB")
nw, nh = ntp.size
fade = 700
edge = Image.new("L", (nw, 1), 255)
ep = edge.load()
for x in range(fade):
    v = floor_safe(255 * (x / fade) ** 1.6)
    ep[x, 0] = v
    ep[nw - 1 - x, 0] = v
ntp = Image.composite(ntp, Image.new("RGB", (nw, nh), (11, 11, 8)), edge.resize((nw, nh)))
save_png(ntp, f"{OUT}/ntp_bg.png")
save_png(ntp.resize((1600, 600), Image.Resampling.LANCZOS), "docs/screenshots/new-tab-background.png")
