"""Spotify-style 'now playing' cards (grad-year songs reel, Dec 15 2026).
One transparent 1080x1920 PNG per person, card already placed (x, y = top-left in px).
Card look copied from the maria.wendt reference: music-video still on top, tinted bottom,
'Switch to video' pill, small album art + title + artist, (+) icon, progress bar, ~8 px white border.
Usage: python3 make_cards.py  (reads PLAN below via import from build.py)"""
import subprocess, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D = os.path.dirname(os.path.abspath(__file__))
SF = "/System/Library/Fonts/SFNS.ttf"
def sf(size, w="Bold"):
    f = ImageFont.truetype(SF, size)
    try: f.set_variation_by_name(w)
    except Exception: pass
    return f

K = 2  # supersample
CW, CH, B = 430, 500, 8          # card size in output px, white border

def mv_frame(key, t):
    out = f"{D}/Cards/mv_{key}.png"
    if not os.path.exists(out):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", f"{D}/MV/{key}.mp4", "-frames:v", "1", out], check=True)
    return Image.open(out).convert("RGB")

def trim_bars(im):
    """drop letterbox bars (black or white rows)"""
    g = im.convert("L"); w, h = g.size
    rows = [sum(g.crop((0, y, w, y + 1)).getdata()) / w for y in range(h)]
    top = next(y for y in range(h) if 12 < rows[y] < 243)
    bot = next(y for y in range(h - 1, 0, -1) if 12 < rows[y] < 243)
    return im.crop((0, top, w, bot + 1))

def card(key, title, artist, t_mv, pos_s="0:01", dur_s="3:20"):
    W, H, b = CW * K, CH * K, B * K
    iw, ih = W - 2 * b, H - 2 * b
    c = Image.new("RGB", (W, H), "white")
    inner = Image.new("RGB", (iw, ih))
    fr = trim_bars(mv_frame(key, t_mv))
    vh = int(ih * 0.80)                       # video fills the top 80 %
    s = max(iw / fr.width, vh / fr.height)
    fr = fr.resize((int(fr.width * s), int(fr.height * s)), Image.LANCZOS)
    fr = fr.crop(((fr.width - iw) // 2, (fr.height - vh) // 2, (fr.width - iw) // 2 + iw, (fr.height - vh) // 2 + vh))
    # tint = darkened average colour of the frame's bottom strip
    avg = fr.crop((0, vh - 40, iw, vh)).resize((1, 1), Image.BOX).getpixel((0, 0))
    tint = tuple(int(v * 0.45) for v in avg)
    inner.paste(Image.new("RGB", (iw, ih), tint))
    inner.paste(fr, (0, 0))
    # gradient from video into tint over the lower 35 % of the video
    grad = Image.new("L", (1, ih), 0)
    g0, g1 = int(vh * 0.55), vh
    for y in range(ih):
        grad.putpixel((0, y), 0 if y < g0 else 255 if y >= g1 else int(255 * ((y - g0) / (g1 - g0)) ** 1.3))
    inner.paste(Image.new("RGB", (iw, ih), tint), (0, 0), grad.resize((iw, ih)))
    d = ImageDraw.Draw(inner)
    # 'Switch to video' pill
    pf = sf(13 * K, "Semibold"); txt = "Switch to video"
    tw = d.textlength(txt, font=pf); px, py = 22 * K, int(ih * 0.705)
    d.rounded_rectangle((px, py, px + tw + 50 * K, py + 30 * K), radius=15 * K, fill=(0, 0, 0, 255) if False else tuple(int(v * 0.6) for v in tint))
    ix, iy = px + 12 * K, py + 8 * K
    d.rounded_rectangle((ix, iy, ix + 16 * K, iy + 14 * K), radius=2 * K, outline="white", width=int(1.6 * K))
    d.polygon([(ix + 6 * K, iy + 4 * K), (ix + 6 * K, iy + 10 * K), (ix + 11 * K, iy + 7 * K)], fill="white")
    d.text((ix + 22 * K, py + 15 * K), txt, font=pf, fill="white", anchor="lm")
    # art + title + artist
    ay = py + 44 * K; asz = 48 * K
    art = Image.open(f"{D}/Cards/art/{key}.jpg").convert("RGB").resize((asz, asz), Image.LANCZOS)
    m = Image.new("L", (asz, asz), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, asz, asz), radius=4 * K, fill=255)
    inner.paste(art, (px, ay), m)
    tf = sf(21 * K, "Bold"); af = sf(15 * K, "Regular")
    tx = px + asz + 14 * K; maxw = iw - tx - 60 * K
    t = title
    while d.textlength(t, font=tf) > maxw and len(t) > 4: t = t[:-2].rstrip() + "…" if not t.endswith("…") else t[:-2] + "…"
    d.text((tx, ay + 2 * K), t, font=tf, fill="white")
    d.text((tx, ay + 28 * K), artist, font=af, fill=(200, 200, 200))
    # (+) icon
    cx, cy, r = iw - 36 * K, ay + 22 * K, 13 * K
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline="white", width=int(1.8 * K))
    d.line((cx - 6 * K, cy, cx + 6 * K, cy), fill="white", width=int(1.8 * K))
    d.line((cx, cy - 6 * K, cx, cy + 6 * K), fill="white", width=int(1.8 * K))
    # progress bar
    by = ay + asz + 20 * K
    d.line((px, by, iw - px, by), fill=(255, 255, 255, 90) if False else tuple(min(255, v + 70) for v in tint), width=3 * K)
    d.line((px, by, px + 6 * K, by), fill="white", width=3 * K)
    d.ellipse((px - 6 * K + 6 * K, by - 6 * K, px + 6 * K + 6 * K, by + 6 * K), fill="white")
    sm = sf(10 * K, "Regular")
    d.text((px, by + 9 * K), pos_s, font=sm, fill=(190, 190, 190))
    d.text((iw - px, by + 9 * K), dur_s, font=sm, fill=(190, 190, 190), anchor="ra")
    c.paste(inner, (b, b))
    return c.resize((CW, CH), Image.LANCZOS)

def place(cardimg, x, y, out):
    full = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
    sh = Image.new("RGBA", (CW + 40, CH + 40), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rectangle((20, 20, CW + 20, CH + 20), fill=(0, 0, 0, 90))
    full.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)), (x - 20, y - 14))
    full.alpha_composite(cardimg.convert("RGBA"), (x, y))
    full.save(out)
