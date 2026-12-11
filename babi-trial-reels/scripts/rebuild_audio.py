"""Rebuild the dialogue track of a finished reel (Babi's final MP4) from its source clips, so the song can be swapped.

usage: rebuild_audio.py <export.fcpxml> "<project name>" <final.mp4> <song.mp3> <song_in_s> <out_dir>

1. spine pieces (source clip, source start, duration, timeline offset) from his Final Cut export
2. each piece placed in the final's audio by cross-correlation (he may have trimmed after the export)
3. least squares: final ~= a*dialogue + b*song  -> fit quality + gains
writes <out_dir>/dialogue.wav (48k mono, gain a applied) and fit.json
"""
import json, re, subprocess, sys, urllib.parse
from fractions import Fraction as F
import numpy as np

SR = 48000


def T(s):
    return float(F((s or "0s").rstrip("s")))


def load(path, start=None, dur=None, sr=SR):
    cmd = ["ffmpeg", "-v", "error"]
    if start is not None:
        cmd += ["-ss", f"{max(0, start):.4f}"]
    if dur is not None:
        cmd += ["-t", f"{dur:.4f}"]
    cmd += ["-i", path, "-map", "0:a:0", "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, dtype=np.float32).copy()


def spine(xml, project):
    x = open(xml).read()
    assets = {m.group(1): urllib.parse.unquote(m.group(2)[7:]) for m in
              re.finditer(r'<asset id="([^"]+)"[^>]*>\s*<media-rep[^>]*src="([^"]+)"', x)}
    p = x[x.index(f'<project name="{project}"'):]
    p = p[:p.index("</project>")]
    sp = re.search(r"<spine>(.*)</spine>", p, re.S).group(1)
    out, depth = [], 0
    for m in re.finditer(r"<(/?)(asset-clip|clip|gap|title|video|audio|ref-clip)\b([^>]*?)(/?)>", sp):
        close, tag, a, selfc = m.groups()
        if close:
            depth -= 1
            continue
        if depth == 0 and tag == "asset-clip":
            g = lambda k: (re.search(" " + k + r'="([^"]*)"', a) or [None, None])[1]
            out.append(dict(src=assets[g("ref")], start=T(g("start")), dur=T(g("duration")), off=T(g("offset"))))
        if not selfc:
            depth += 1
    return out


def xcorr_lag(ref, sig):
    """lag (samples) where ref best matches inside sig (normalised cross-correlation via FFT)."""
    n = len(sig) + len(ref)
    nf = 1 << (n - 1).bit_length()
    c = np.fft.irfft(np.fft.rfft(sig, nf) * np.conj(np.fft.rfft(ref, nf)), nf)[: len(sig) - len(ref) + 1]
    e = np.sqrt(np.convolve(sig ** 2, np.ones(len(ref)), "valid")) + 1e-9
    c = c / e / (np.linalg.norm(ref) + 1e-9)
    k = int(np.argmax(c))
    return k, float(c[k])


def main(xml, project, final, song, song_in, out_dir):
    import os
    os.makedirs(out_dir, exist_ok=True)
    fin = load(final)
    N = len(fin)
    dlg = np.zeros(N, np.float32)
    places = []
    for pc in spine(xml, project):
        src = load(pc["src"], pc["start"], pc["dur"])
        search0 = max(0.0, pc["off"] - 3.0)
        win = fin[int(search0 * SR): int(min(N / SR, pc["off"] + pc["dur"] + 3.0) * SR)]
        if len(win) <= len(src):
            src = src[: max(1, len(win) - SR)]
        k, score = xcorr_lag(src, win)
        t0 = search0 + k / SR
        places.append(dict(t0=round(t0, 4), dur=round(len(src) / SR, 4), score=round(score, 3), src=pc["src"].split("/")[-1],
                           start=pc["start"], planned=pc["off"]))
    places.sort(key=lambda p: p["t0"])
    # overlaps (he trimmed a piece after the export): end each piece where the next begins
    for i, p in enumerate(places):
        a = int(p["t0"] * SR)
        n = int(p["dur"] * SR)
        if i + 1 < len(places):
            n = min(n, int(places[i + 1]["t0"] * SR) - a)
        src = load([q for q in spine(xml, project) if q["src"].endswith(p["src"]) and abs(q["start"] - p["start"]) < 1e-6][0]["src"],
                   p["start"], n / SR)
        n = min(n, len(src), N - a)
        if n > 0:
            dlg[a:a + n] = src[:n]
    sng = load(song, song_in, N / SR + 1)[:N]
    if len(sng) < N:
        sng = np.pad(sng, (0, N - len(sng)))
    A = np.stack([dlg, sng], 1)
    coef, *_ = np.linalg.lstsq(A, fin, rcond=None)
    res = fin - A @ coef
    r2 = 1 - float(np.sum(res ** 2) / np.sum((fin - fin.mean()) ** 2))
    # dialogue-only fit too (tells how much of the final the song explains)
    c1 = float(np.dot(dlg, fin) / (np.dot(dlg, dlg) + 1e-9))
    r2d = 1 - float(np.sum((fin - c1 * dlg) ** 2) / np.sum((fin - fin.mean()) ** 2))
    out = (coef[0] * dlg).astype(np.float32)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", f"{out_dir}/dialogue.wav"],
                   input=out.tobytes(), check=True)
    rs = (res).astype(np.float32)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", f"{out_dir}/residual.wav"],
                   input=rs.tobytes(), check=True)
    song_rms = float(np.sqrt(np.mean((coef[1] * sng) ** 2)))
    fit = dict(project=project, a=float(coef[0]), b=float(coef[1]), r2=r2, r2_dialogue_only=r2d,
               song_rms_db=20 * np.log10(song_rms + 1e-12), residual_rms_db=20 * np.log10(np.sqrt(np.mean(res ** 2)) + 1e-12),
               final_rms_db=20 * np.log10(np.sqrt(np.mean(fin ** 2)) + 1e-12), pieces=places)
    json.dump(fit, open(f"{out_dir}/fit.json", "w"), indent=1, default=float)
    print(json.dumps({k: v for k, v in fit.items() if k != "pieces"}, default=float))
    for p in places:
        print(f"  {p['src']} src {p['start']:7.2f}  planned {p['planned']:6.2f} -> {p['t0']:6.2f}  score {p['score']}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], float(sys.argv[5]), sys.argv[6])
