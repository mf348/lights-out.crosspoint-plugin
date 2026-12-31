"""Draws the Lights Out sleep screens in pure black and white, so the reader's cover filter cannot change them.
usage: python tools/draw.py images <folder with NotoSans/ and NotoSerif/> [--x3] [name ...]   (needs numpy, scipy, Pillow)
480x800 for the Picco and X4, or with --x3 528x792 for the X3, recomposed for its width instead of stretched.
The fonts are in crosspoint-reader's lib/EpdFont/builtinFonts/source."""
import math, random, sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter, zoom
X3 = "--x3" in sys.argv
W, H, K = (528, 792, 3) if X3 else (480, 800, 3)
DX = (W - 480) // 2  # shifts what was placed on a 480 wide page to the middle of a wider one
OUT, FONTS, NAMES = sys.argv[1], sys.argv[2], [a for a in sys.argv[3:] if a != "--x3"]
def font(name, size): return ImageFont.truetype(f"{FONTS}/{name}.ttf", int(size * K))
SANS, SERIF = "NotoSans/NotoSans-Bold", "NotoSerif/NotoSerif-Bold"

class Art:
    """Draws in screen coordinates, moved by ox, oy, on a canvas 3x larger."""
    def __init__(s, bg=255, w=W, h=H, ox=0, oy=0):
        s.w, s.h, s.ox, s.oy = w, h, ox, oy; s.im = Image.new("L", (w * K, h * K), bg); s.d = ImageDraw.Draw(s.im)
    def sc(s, p): return [(v + (s.oy if i % 2 else s.ox)) * K for i, v in enumerate(p)]
    def pts(s, p): return [((x + s.ox) * K, (y + s.oy) * K) for x, y in p]
    def rect(s, x, y, w, h, fill=None, line=None, t=2, r=0):
        s.d.rounded_rectangle(s.sc((x, y, x + w, y + h)), r * K, fill, line, int(t * K) if line is not None else 0)
    def ell(s, cx, cy, rx, ry=None, fill=None, line=None, t=2):
        ry = rx if ry is None else ry
        s.d.ellipse(s.sc((cx - rx, cy - ry, cx + rx, cy + ry)), fill, line, int(t * K) if line is not None else 0)
    def line(s, pts, fill=0, t=2):
        s.d.line(s.pts(pts), fill, int(t * K), joint="curve")
        for x, y in (pts[0], pts[-1]): s.ell(x, y, t / 2, fill=fill)
    def poly(s, pts, fill): s.d.polygon(s.pts(pts), fill)
    def text(s, x, y, t, f, fill=0, anchor="lm"): s.d.text(((x + s.ox) * K, (y + s.oy) * K), t, fill, f, anchor=anchor)
    def fit(s, t, name, x, y, w, h, fill=0):
        """Lettering stretched to fill a box, as a wood-type printer would choose a width."""
        f = font(name, 200); b = f.getbbox(t); m = Image.new("L", (b[2] - b[0], b[3] - b[1])); ImageDraw.Draw(m).text((-b[0], -b[1]), t, 255, f)
        m = m.resize((int(w * K), int(h * K)), Image.LANCZOS); s.im.paste(fill, (int((x + s.ox) * K), int((y + s.oy) * K)), m)
    def small(s): return np.asarray(s.im.resize((s.w, s.h), Image.LANCZOS), float) / 255
def noise(rng, h, w, cell, octaves=5, fall=.5):
    out = np.zeros((h, w)); a = 1
    for _ in range(octaves):
        g = rng.standard_normal((int(h / cell) + 4, int(w / cell) + 4)); z = zoom(g, cell, order=3)[int(cell):, int(cell):]
        out += a * z[:h, :w]; a *= fall; cell = max(cell / 2, 1.5)
    return out / out.std()
def stipple(v):
    """Serpentine Floyd-Steinberg."""
    v = np.pad(np.clip(v, 0, 1).astype(float), ((0, 1), (1, 1))); h, w = v.shape
    for y in range(h - 1):
        xs = range(1, w - 1) if y % 2 == 0 else range(w - 2, 0, -1); s = 1 if y % 2 == 0 else -1
        for x in xs:
            o = v[y, x]; n = 1. if o > .5 else 0.; v[y, x] = n; e = o - n
            v[y, x + s] += e * .4375; v[y + 1, x - s] += e * .1875; v[y + 1, x] += e * .3125; v[y + 1, x + s] += e * .0625
    return v[:-1, 1:-1]
def save(name, v):
    Image.fromarray(((v > .5) * 255).astype("uint8")).convert("1", dither=0).save(f"{OUT}/lights-out-{name}{'-x3' if X3 else ''}.bmp")

def moon_tone(size, r, seed=11):
    rng = np.random.default_rng(seed); yy, xx = np.mgrid[:size, :size] - size / 2 + .5
    nx, ny = xx / r, yy / r; rr = nx**2 + ny**2; nz = np.sqrt(np.clip(1 - rr, 0, 1))
    maria = gaussian_filter(noise(rng, size, size, size / 4, 4), 2); height = noise(rng, size, size, 14, 4) * .25
    for _ in range(190):
        a, q = rng.uniform(0, 2 * math.pi), math.sqrt(rng.uniform(0, .93)); cx, cy = q * math.cos(a) * r, q * math.sin(a) * r
        cr = min(4 + rng.pareto(1.7) * 4, r * .15); fs = max(math.sqrt(1 - q * q), .3); ca, sa = math.cos(a), math.sin(a)
        u = ((xx - cx) * ca + (yy - cy) * sa) / fs; w = -(xx - cx) * sa + (yy - cy) * ca; d = np.hypot(u, w) / cr
        height += cr * .32 * (np.where(d < 1, d**2 - 1, 0) * .8 + np.exp(-((d - 1) / .22)**2) * .7)
    gy, gx = np.gradient(gaussian_filter(height, .7))
    L = np.array([-.72, -.38, .58]); shade = (nx - gx * .55) * L[0] + (ny - gy * .55) * L[1] + nz * L[2]
    albedo = .98 - .36 / (1 + np.exp(-(maria - .35) * 4))
    return np.where(rr < 1, np.clip(shade * 1.2, 0, 1)**.8 * albedo, 0), rr < 1

def moon():
    n = W - 40; t, m = moon_tone(n, 214 * W / 480); v = np.zeros((H, W)); rng = np.random.default_rng(3)
    for _ in range(170):
        x, y = rng.integers(4, W - 4), rng.integers(4, H - 4); v[y, x] = 1
        if rng.random() < .16: v[y - 1:y + 2, x] = 1; v[y, x - 1:x + 2] = 1
    y = (H - n) // 2; box = v[y:y + n, 20:20 + n]; box[m] = 0; box += stipple(t); save("moon", v)

def night_sea():
    a = Art(0); rng = random.Random(5); hz = 430
    for _ in range(90):
        a.ell(rng.uniform(5, W - 5), rng.uniform(5, 400), rng.choice((.7, .7, 1, 1.5)), fill=255)
    a.ell(W / 2, 235, 86, fill=0); a.ell(W / 2, 235, 74, fill=255)
    y, step = hz, 3.0
    while y < H:
        depth = (y - hz) / (H - hz); half = 30 + 125 * depth**.8; x = -20.
        while x < W:
            ln = rng.uniform(5, 14) * (1 + 3.2 * depth); near = math.exp(-((x + ln / 2 - W / 2) / half)**2)
            if rng.random() < near * .95 + .035:
                t = (1.1 + 2.6 * depth) * (.55 + .6 * near); a.poly([(x, y), (x + ln / 2, y - t / 2), (x + ln, y), (x + ln / 2, y + t / 2)], 255)
            x += ln * rng.uniform(.75, 1.5)
        y += step; step *= 1.034
    a.rect(0, hz - 1.5, W, 1.5, 255)
    # a small boat, dark against the glitter
    a.ox = DX
    a.poly([(244, 478), (338, 478), (322, 500), (260, 500)], 0); a.poly([(292, 372), (292, 470), (336, 470)], 255); a.poly([(285, 388), (285, 470), (250, 470)], 255)
    a.poly([(246, 476), (336, 476), (321, 497), (261, 497)], 255); a.poly([(252, 480), (330, 480), (319, 494), (263, 494)], 0)
    save("night-sea", a.small())

def mist():
    rng = np.random.default_rng(21); yy, xx = np.mgrid[:H, :W]; v = 1 - .14 * np.clip(1 - yy / 330, 0, 1)
    d = np.hypot(xx - 330 - DX, yy - 190); v[d < 52] = 1; ring = (d >= 52) & (d < 54); v[ring] = .2
    n = 7
    for i in range(n):
        f = i / (n - 1); base = 300 + 390 * f**.95; p = noise(rng, 8, W + 60, 170 - 60 * f, 6, .48)[4, :W]
        top = base - p * (44 - 8 * f)
        if i >= n - 2:  # conifers on the two nearest ridges
            r = random.Random(i); x = -5
            while x < W + 5:
                h = r.uniform(26, 62) * (.65 if i == n - 2 else 1); w = h * .24
                cx = int(min(max(x, 0), W - 1)); gy = base - p[cx] * (44 - 8 * f)
                for px in range(max(0, int(x - w)), min(W, int(x + w) + 1)):
                    q = abs(px - x) / w; top[px] = min(top[px], gy - h * (1 - q) + (6 * ((q * 5) % 1) if q > .1 else 0))
                x += r.uniform(7, 25)
        depth = np.clip((yy - top) / (150 - 40 * f), 0, 1); ink = .72 - .7 * f; tone = ink + (1 - ink) * (.8 - .55 * f) * depth
        v = np.where(yy >= top, tone if i < n - 1 else 0, v)
    save("mist", stipple(v))

def contours():
    rng = np.random.default_rng(8); f = noise(rng, H * K, W * K, 190 * K, 4, .36); f = gaussian_filter(f, 4)
    gy, gx = np.gradient(f); g = np.hypot(gx, gy) + 1e-9; v = np.ones_like(f); step = .16
    lake = f < -1.25; yy = np.mgrid[:H * K, :W * K][0]
    d = np.abs(f / step - np.round(f / step)) * step / g; idx = np.round(f / step) % 5 == 0
    v[(d < np.where(idx, 1.35, .62) * K) & ~lake] = 0
    v[lake & (yy % (7 * K) < 1.1 * K)] = 0; v[np.abs(f + 1.25) / g < 1.5 * K] = 0
    a = Art(); a.im = Image.fromarray((v * 255).astype("uint8")); a.d = ImageDraw.Draw(a.im)
    pk = np.where(g > 0, f, 0)[60 * K:-60 * K, 60 * K:-60 * K]; y, x = np.unravel_index(pk.argmax(), pk.shape); x, y = x / K + 60, y / K + 60
    a.ell(x, y, 16, fill=255); a.poly([(x, y - 9), (x + 9, y + 7), (x - 9, y + 7)], 0)
    save("contours", a.small())

def shelf_cat():
    a = Art(255); r = random.Random(14); rows = [192, 384, 576, 768]
    for ri, by in enumerate(rows):
        x = 14
        gap = (196 + DX, 452 + DX) if ri == 2 else None
        while x < W - 18:
            w = r.choice((20, 24, 28, 32, 38, 44)); h = r.randint(112, 158)
            if gap and x + w > gap[0] and x < gap[1]: x = gap[1]; gap = None; continue
            if x + w > W - 14: break
            y, st = by - h, r.randrange(6)
            a.rect(x, y, w - 2, h, 0 if st in (0, 1) else 255, 0, 2)
            ink = 255 if st in (0, 1) else 0
            if st == 0: [a.rect(x + 2, y + q, w - 6, 2, ink) for q in (12, 18, h - 22, h - 16)]
            if st == 1: a.rect(x + w / 2 - 6, y + 22, 10, h * .45, ink)
            if st == 2: a.rect(x, y + 14, w - 2, 14, 0); a.rect(x, by - 30, w - 2, 14, 0)
            if st == 3: [a.rect(x, y + q, w - 2, 1.4, ink) for q in range(6, h - 4, 6)]; a.rect(x + 4, y + 26, w - 10, 44, 255, 0, 1.5)
            if st == 4: a.rect(x + w / 2 - 3, y + 18, 4, h - 52, ink); a.ell(x + w / 2 - 1, by - 18, 5, fill=ink)
            if st == 5: [a.line([(x + 3, q), (x + w - 5, q - w + 8)], ink, 1.2) for q in range(y + w, by - 2, 7)]
            x += w
        a.rect(0, by, W, 11, 0); [a.rect(0, by + 13 + q, W, 1.2, 0) for q in (0, 4, 9)]
    # the cat, asleep in the gap on the third shelf
    b = 576; a.ox = DX
    a.ell(332, b - 44, 98, 44, fill=0); a.rect(240, b - 40, 182, 40, 0, r=20)
    a.ell(274, b - 34, 40, 33, fill=0); a.poly([(240, b - 44), (238, b - 86), (268, b - 62)], 0); a.poly([(280, b - 64), (308, b - 84), (310, b - 42)], 0)
    a.line([(406, b - 34), (426, b - 20), (418, b - 9), (380, b - 7), (322, b - 9)], 0, 15)
    a.line([(414, b - 16), (384, b - 17), (330, b - 18)], 255, 1.8)
    for cx in (259, 289): a.d.arc(a.sc((cx - 8, b - 42, cx + 8, b - 29)), 15, 165, 255, int(2.2 * K))
    a.poly([(270, b - 24), (278, b - 24), (274, b - 19)], 255)
    a.d.arc(a.sc((292, b - 78, 400, b + 14)), 205, 262, 255, int(1.8 * K))
    save("shelf-cat", a.small())

def cassette():
    a = Art(0, H, W, (H - 800) / 2, DX); a.rect(26, 22, 748, 436, 255, r=22); a.rect(34, 30, 732, 420, 255, 0, 3, r=16)
    for x, y in ((56, 52), (744, 52), (56, 428), (744, 428)): a.ell(x, y, 9, line=0, fill=255, t=2); a.line([(x - 4, y - 4), (x + 4, y + 4)], 0, 2)
    a.rect(84, 56, 632, 270, 255, 0, 3, r=10); a.rect(84, 56, 632, 26, 0, r=8)
    a.rect(104, 98, 44, 44, 0); a.text(126, 120, "B", font(SANS, 34), 255, "mm")
    a.text(166, 118, "Good night", font(SERIF, 38), 0); a.rect(164, 144, 530, 2, 0)
    [a.rect(84, y, 632, 7, 0) for y in (296, 308)]
    a.rect(190, 164, 420, 116, 0, r=58)
    for cx, wound in ((258, 0), (542, 1)):
        a.ell(cx, 222, 46, fill=255); a.ell(cx, 222, 38, line=0, t=3)
        for k in range(6):
            t = k * math.pi / 3 + .3 * wound; c, s = math.cos(t), math.sin(t); a.line([(cx + 25 * c, 222 + 25 * s), (cx + 35 * c, 222 + 35 * s)], 0, 7)
    # the window: all the tape has run onto the right-hand reel
    a.rect(330, 182, 140, 80, 255, r=4); a.im.paste(0, (0, 0), window(a, 542, 222, 176, (334, 186, 466, 258)))
    a.poly([(196, 450), (222, 350), (578, 350), (604, 450)], 255); a.line([(196, 448), (222, 350), (578, 350), (604, 448)], 0, 3)
    for x, q in ((262, 11), (330, 8), (470, 8), (538, 11)): a.ell(x, 410, q, fill=0)
    a.text(400, 384, "END OF SIDE", font(SANS, 17), 0, "mm")
    a.im = a.im.rotate(90, expand=True); a.w, a.h = W, H; save("cassette", a.small())
def window(a, cx, cy, r, box):
    m = Image.new("L", a.im.size, 0); ImageDraw.Draw(m).ellipse(a.sc((cx - r, cy - r, cx + r, cy + r)), 255)
    k = Image.new("L", a.im.size, 0); b = [int(v) for v in a.sc(box)]; k.paste(m.crop(b), b[:2]); return k

def last_train():
    a = Art(0, ox=DX); L, R = -20 - DX, 500 + DX
    def hollow(p): a.line(p, 255, 13); a.line(p, 0, 7)
    hollow([(L, 150), (190, 150), (330, 290), (R, 290)]); hollow([(400, -20), (400, 420), (300, 520), (L, 520)])
    hollow([(R, 610), (330, 610), (210, 730), (210, 820)])
    a.line([(96, 92), (96, 600), (150, 654), (150, 700)], 255, 19)
    f = font(SANS, 25)
    for y, t in ((92, "One more chapter"), (222, "One more page"), (352, "Just this bit"), (470, "Lights out")):
        a.ell(96, y, 17, fill=0, line=255, t=6); w = f.getlength(t) / K; a.rect(126, y - 20, w + 16, 40, 0); a.text(134, y, t, f, 255)
    a.ell(150, 700, 34, fill=0); a.ell(150, 700, 29, fill=255); a.ell(150, 700, 19, fill=0); a.ell(158, 695, 0.1, fill=0)
    a.ell(150, 700, 12, fill=255); a.ell(156, 696, 11, fill=0)
    g = font(SANS, 38); w = g.getlength("Good night") / K; a.rect(190, 672, w + 18, 56, 255); a.text(199, 699, "Good night", g, 0)
    save("last-train", a.small())

def front_page():
    e = (W - 480) // 3; w, m, end = W - 36, W / 2, H - 16  # e: what each of the three columns gains on a wider page
    a = Art(255); a.fit("The CrossPoint", SERIF, 18, 26, w, 72); a.rect(18, 108, w, 4, 0); a.rect(18, 115, w, 1.2, 0)
    a.text(18, 131, "Late edition", font(SERIF, 16)); a.text(W - 18, 131, "Good night", font(SERIF, 16), anchor="rm"); a.rect(18, 146, w, 1.2, 0)
    a.fit("READER ASLEEP", SERIF, 18, 162, w, 66); a.text(m, 254, "Book expected to resume where it stopped", font(SERIF, 19), 0, "mm")
    a.rect(18, 274, w, 1.2, 0); r = random.Random(4)
    def column(x, y0, y1, w):
        y = y0
        while y < y1:
            n = r.randint(6, 9)
            for i in range(n):
                if y >= y1: break
                ln = w * (r.uniform(.4, .8) if i == n - 1 else 1) - (12 if i == 0 else 0); a.rect(x + (12 if i == 0 else 0), y, ln, 2.6, 0); y += 8
    column(18, 290, end, 134 + e); a.rect(162 + e, 288, 1.2, end - 288, 0); top = 610 + 2 * e
    column(174 + e, top, end, 136 + e); a.rect(319 + 2 * e, top, 1.2, end - top, 0); column(328 + 2 * e, top, end, 134 + e)
    v = a.small(); n = 288 + 2 * e; t, _ = moon_tone(n - 16, 122 + e, 11); sky = np.zeros((n, n)); sky[8:-8, 8:-8] = t; v[290:290 + n, 174 + e:174 + e + n] = stipple(sky)
    b = Art(255); b.text(174 + e, 592 + 2 * e, "The moon, which was also up", font(SANS, 14)); v = np.minimum(v, b.small()); save("front-page", v)

def date_due():
    a = Art(255); [a.line([(x, -10), (x - 830, 820)], 0, 1.3) for x in range(0, W + 860, 9)]; a.ox = DX
    a.rect(52, 40, 376, 760, 0); a.rect(46, 34, 376, 780, 255, 0, 3)
    a.fit("DATE DUE", SANS, 84, 62, 300, 52); a.rect(46, 134, 376, 4, 0); a.rect(233, 134, 2, 680, 0)
    for y in range(182, 800, 46): a.rect(46, y, 376, 1.5, 0)
    rng = np.random.default_rng(6); r = random.Random(9); v = a.small(); f = font(SANS, 25)
    for i in range(17):
        col, row = (0, i) if i < 13 else (1, i - 13); s = Image.new("L", (190 * K, 60 * K), 0)
        ImageDraw.Draw(s).text((95 * K, 30 * K), "TOMORROW", 255, f, anchor="mm")
        s = s.rotate(r.uniform(-5, 5), Image.BICUBIC).resize((190, 60), Image.LANCZOS); s = np.asarray(s, float) / 255
        s = s * (gaussian_filter(rng.standard_normal(s.shape), 1.1) * 3.4 > -r.uniform(.9, 2.6)); x, y = DX + (45 if col == 0 else 233) + r.randint(-3, 3), 130 + row * 46 + r.randint(-4, 4)
        h = min(60, H - y); v[y:y + h, x:x + 190] = np.minimum(v[y:y + h, x:x + 190], 1 - s[:h])
    save("date-due", v)

def good_night():
    a = Art(0); q = (W - 48) / 432; at = lambda x: 24 + (x - 24) * q  # letters widen with the page
    for c, x in (("G", 24), ("O", 135), ("D", 357)): a.fit(c, SANS, at(x), 40, 99 * q, 250, 255)
    a.ell(at(295), 165, 50 * q, 125, fill=255); a.ell(at(306), 158, 36 * q, 106, fill=0)  # the second O is a crescent moon
    a.rect(0, 330, W, H - 330, 255); a.fit("NIGHT", SANS, 24, 366, W - 48, 300, 0)
    a.rect(24, 696, W - 48, 10, 0); a.text(W / 2, 742, "Until tomorrow", font(SANS, 30), 0, "mm"); save("good-night", a.small())

ALL = dict(moon=moon, sea=night_sea, mist=mist, contours=contours, cat=shelf_cat, cassette=cassette, train=last_train, page=front_page, due=date_due, night=good_night)
for n in NAMES or ALL: ALL[n]()
