"""Swap the burned-in hook header of a finished reel (tripod talking head, static wall behind the header band).

The old header is removed by filling its glyph pixels (text + outline + shadow) from a clean plate of the wall
(temporal median of later talking-head frames), then the new wording is drawn in the same style
(Helvetica Neue Bold, white, black outline, soft shadow), calibrated on the old header's own size and line spacing.
"""
import subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1080, 1920
BAND = (150, 620)          # header rows searched
FONT = ("/System/Library/Fonts/HelveticaNeue.ttc", 1)


def frame_at(path, t):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", path, "-frames:v", "1", "-f", "rawvideo",
                          "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(H, W, 3)


def plate_and_mask(path, dur, t_hdr=(0.5, 1.5, 2.5, 3.5), plate_from=12.0):
    y0, y1 = BAND
    ts = np.arange(plate_from, dur - 0.5, 1.3)
    stack = np.stack([frame_at(path, t)[y0:y1].astype(np.int16) for t in ts])
    plate = np.median(stack, 0).astype(np.int16)
    hdr = np.stack([frame_at(path, t)[y0:y1].astype(np.int16) for t in t_hdr])
    white = (hdr.min(3) > 228).all(0) & (plate.min(2) < 225)          # the white letter fill, in every header frame
    diff = np.abs(hdr - plate).max(3).min(0)                            # differs from the wall in every header frame
    zone = np.array(Image.fromarray((white * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(27))) > 0   # outline + shadow reach
    core = np.array(Image.fromarray((white * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(13))) > 0
    mask = core | (zone & (diff > 9))
    mask = np.array(Image.fromarray((mask * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5))) > 0
    return plate.astype(np.uint8), mask, white


def text_rows(mask):
    rows = np.where(mask.any(1))[0]
    groups, start = [], rows[0]
    for a, b in zip(rows[:-1], rows[1:]):
        if b - a > 6:
            groups.append((start, a)); start = b
    groups.append((start, rows[-1]))
    return groups


def render(lines, size, centers_y, stroke=5, shadow=(4, 5), blur=6):
    font = ImageFont.truetype(FONT[0], size, index=FONT[1])
    img = Image.new("RGBA", (W, BAND[1] - BAND[0]), (0, 0, 0, 0))
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d, ds = ImageDraw.Draw(img), ImageDraw.Draw(sh)
    for txt, cy in zip(lines, centers_y):
        bb = d.textbbox((0, 0), txt, font=font, anchor="ls")
        w = bb[2] - bb[0]
        x = (W - w) / 2
        y = cy
        ds.text((x + shadow[0], y + shadow[1]), txt, font=font, anchor="ls", fill=(0, 0, 0, 170), stroke_width=stroke,
                stroke_fill=(0, 0, 0, 170))
        d.text((x, y), txt, font=font, anchor="ls", fill=(255, 255, 255, 255), stroke_width=stroke, stroke_fill=(0, 0, 0, 255))
    sh = sh.filter(ImageFilter.GaussianBlur(blur))
    return Image.alpha_composite(sh, img)


def line_width(txt, size, stroke=5):
    font = ImageFont.truetype(FONT[0], size, index=FONT[1])
    bb = ImageDraw.Draw(Image.new("L", (10, 10))).textbbox((0, 0), txt, font=font, stroke_width=stroke)
    return bb[2] - bb[0]


def calibrate(old_lines, white):
    """font size whose widest old line matches the widest white-fill line; centres of each line."""
    mask = white
    groups = text_rows(mask)
    widths = []
    for a, b in groups:
        cols = np.where(mask[a:b + 1].any(0))[0]
        widths.append(cols[-1] - cols[0])
    i = int(np.argmax([line_width(t, 60, 0) for t in old_lines]))
    target = max(widths)
    size = 60
    for s in range(30, 120):
        if line_width(old_lines[i], s, 0) >= target:
            size = s; break
    font = ImageFont.truetype(FONT[0], size, index=FONT[1])
    cap = -ImageDraw.Draw(Image.new("L", (10, 10))).textbbox((0, 0), "H", font=font, anchor="ls")[1]
    baselines = [a + cap for a, b in groups]          # line tops (caps/ascenders) + cap height
    return size, baselines, groups


def patch(frame, plate, mask, overlay, gain_match=True):
    y0, y1 = BAND
    band = frame[y0:y1].astype(np.float32)
    p = plate.astype(np.float32)
    if gain_match:
        ok = ~mask
        g = (band[ok].mean(0) + 1) / (p[ok].mean(0) + 1)
        p = np.clip(p * g, 0, 255)
    soft = np.array(Image.fromarray((mask * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2))).astype(np.float32)[..., None] / 255
    out = band * (1 - soft) + p * soft
    if overlay is not None:
        o = np.asarray(overlay).astype(np.float32)
        a = o[..., 3:4] / 255
        out = out * (1 - a) + o[..., :3] * a
    f = frame.copy()
    f[y0:y1] = np.clip(out, 0, 255).astype(np.uint8)
    return f


def is_talking_head(frame, plate, mask, thr=22):
    y0, y1 = BAND
    d = np.abs(frame[y0:y1].astype(np.int16) - plate.astype(np.int16)).mean(2)
    return float(np.median(d[~mask])) < thr


def has_text(frame, plate, mask):
    y0, y1 = BAND
    d = np.abs(frame[y0:y1].astype(np.int16) - plate.astype(np.int16)).max(2)
    return float((d[mask] > 40).mean()) > 0.35
