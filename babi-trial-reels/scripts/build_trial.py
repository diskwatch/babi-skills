"""Build one Instagram trial reel from Babi's FINISHED MP4 (no Final Cut needed).

usage: build_trial.py <job.json>
job: {"final": mp4, "out": mp4, "dur": s,
      "zoom": 1.0, "zoom_cy": 0.45, "grade": "warm"|"cool"|null, "extend_frames": 8,
      "header": null | {"old": [lines], "new": [lines], "plate_from": 12},
      "audio": "orig" | {"dialogue": wav, "pops_from_final": true, "song": mp3, "song_in": s|null,
                         "ref_song": mp3, "ref_in": s, "ref_db": dB, "song_trim_db": 0}}
"""
import json, subprocess, sys
import numpy as np

sys.path.insert(0, __file__.rsplit("/", 1)[0])
import header_patch as hp

SR = 48000
FPS = 30
POP = "/Volumes/Babi's 2TB/Babiontherun/Fall26/Media/Vlogs/Dec 9 Yap Reels/Sound/Pop.mp3"


def load(path, start=0.0, dur=None, ch=1):
    cmd = ["ffmpeg", "-v", "error", "-ss", f"{start:.4f}"]
    if dur:
        cmd += ["-t", f"{dur:.4f}"]
    cmd += ["-i", path, "-map", "0:a:0", "-ac", str(ch), "-ar", str(SR), "-f", "f32le", "-"]
    a = np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, dtype=np.float32).copy()
    return a.reshape(-1, ch) if ch > 1 else a


def rms_db(x):
    return 20 * np.log10(np.sqrt(np.mean(np.square(x))) + 1e-12)


def song_start(path):
    a = load(path, 0, 90)
    s = np.array([rms_db(a[i:i + SR]) for i in range(0, len(a) - SR, SR)])
    target = np.percentile(s, 90) - 8
    for i, v in enumerate(s):
        if v >= target:
            return float(min(i, 40))
    return 0.0


def find_pops(final, n):
    ref = load(POP, 0.997, 0.12)
    fin = load(final)[:n]
    nf = 1 << (len(fin) + len(ref)).bit_length()
    c = np.fft.irfft(np.fft.rfft(fin, nf) * np.conj(np.fft.rfft(ref, nf)), nf)[: len(fin) - len(ref)]
    e = np.sqrt(np.convolve(fin ** 2, np.ones(len(ref)), "valid")[: len(c)]) + 1e-9
    c = c / e / np.linalg.norm(ref)
    out, i = [], 0
    while i < len(c):
        if c[i] > 0.55:
            j = i + int(np.argmax(c[i:i + SR // 4]))
            out.append((j / SR, float(c[j])))
            i = j + SR // 2
        else:
            i += 1
    return out


def build_audio(job, n_out, wav_out):
    a = job["audio"]
    fade = 0.4
    if a == "orig":
        st = load(job["final"], ch=2)
        st = st[:n_out] if len(st) >= n_out else np.pad(st, ((0, n_out - len(st)), (0, 0)))
        n_src = min(int(job["dur"] * SR), n_out)
        k = int(fade * SR)
        st[n_src - k:n_src] *= np.linspace(1, 0, k)[:, None]
        st[n_src:] = 0
        mix = st
        info = {"audio": "his original mix, faded over the last 0.4 s"}
    else:
        d = load(a["dialogue"])
        d = np.pad(d, (0, max(0, n_out - len(d))))[:n_out]
        mix = np.stack([d, d], 1)
        pops = find_pops(job["final"], int(job["dur"] * SR)) if a.get("pops_from_final") else []
        pop = load(POP, 0.997, 0.12, ch=2) * (10 ** (-16 / 20))
        for t, _ in pops:
            i = int(t * SR)
            m = min(len(pop), n_out - i)
            if m > 0:
                mix[i:i + m] += pop[:m]
        # song level: same loudness as the song he used, at the volume he set
        ref = load(a["ref_song"], a["ref_in"], job["dur"]) * (10 ** (a["ref_db"] / 20))
        s_in = a.get("song_in")
        if s_in is None:
            s_in = song_start(a["song"])
        sng = load(a["song"], s_in, n_out / SR + 1, ch=2)[:n_out]
        sng = np.pad(sng, ((0, max(0, n_out - len(sng))), (0, 0)))
        g = rms_db(ref) - rms_db(sng.mean(1)) + a.get("song_trim_db", 0)
        sng *= 10 ** (g / 20)
        k = int(1.5 * SR)
        sng[n_out - k:] *= np.linspace(1, 0, k)[:, None]
        mix += sng
        info = {"audio": "rebuilt dialogue + new song", "song": a["song"].split("/")[-1], "song_in": s_in,
                "song_gain_db": round(g, 1), "pops": [round(t, 2) for t, _ in pops]}
    peak = float(np.abs(mix).max())
    if peak > 0.97:
        mix *= 0.97 / peak
        info["peak_scaled"] = round(peak, 3)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_s16le", wav_out],
                   input=mix.astype(np.float32).tobytes(), check=True)
    return info


def main(job_path):
    job = json.load(open(job_path))
    dur = job["dur"]
    nfr = int(round(dur * FPS))
    ext = int(job.get("extend_frames", 0))
    n_out = int(round((nfr + ext) / FPS * SR))
    wav = job["out"][:-4] + ".wav"
    info = build_audio(job, n_out, wav)

    vf = []
    z = job.get("zoom", 1.0)
    if z and z != 1.0:
        cy = job.get("zoom_cy", 0.45)
        vf.append(f"crop=iw/{z}:ih/{z}:(iw-iw/{z})/2:(ih-ih/{z})*{cy},scale=1080:1920:flags=lanczos")
    if job.get("grade") == "warm":
        vf.append("eq=saturation=1.05:contrast=1.02,colorbalance=rm=0.02:bm=-0.02")
    elif job.get("grade") == "cool":
        vf.append("eq=saturation=0.97:brightness=0.01,colorbalance=rm=-0.015:bm=0.015")
    if ext:
        vf.append(f"tpad=stop_mode=clone:stop_duration={ext / FPS:.4f}")
    vf.append("format=yuv420p")
    enc = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", str(FPS), "-i", "-",
           "-i", wav, "-map", "0:v", "-map", "1:a", "-vf", ",".join(vf), "-c:v", "libx264", "-preset", "slow", "-crf", "16",
           "-profile:v", "high", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
           "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", job["out"]]
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", job["final"], "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                           stdout=subprocess.PIPE)
    pe = subprocess.Popen(enc, stdin=subprocess.PIPE)
    hdr = job.get("header")
    patched, flagged = 0, []
    if hdr:
        plate, mask, white = hp.plate_and_mask(job["final"], dur, plate_from=hdr.get("plate_from", 12))
        size, bl, _ = hp.calibrate(hdr["old"], white)
        ov = hp.render(hdr["new"], size, bl)
        y0, y1 = hp.BAND
    fsz = 1080 * 1920 * 3
    i = 0
    header_on = True
    while True:
        buf = dec.stdout.read(fsz)
        if len(buf) < fsz:
            break
        if hdr and header_on and i < 25 * FPS:
            f = np.frombuffer(buf, np.uint8).reshape(1920, 1080, 3)
            band = f[y0:y1]
            present = float((band[white].min(1) > 228).mean()) > 0.8
            if present:
                if hp.is_talking_head(f, plate, mask):
                    buf = hp.patch(f, plate, mask, ov).tobytes(); patched += 1
                else:
                    flagged.append(round(i / FPS, 2))
            elif i > FPS:
                header_on = False
        pe.stdin.write(buf)
        i += 1
    pe.stdin.close(); pe.wait(); dec.wait()
    info.update(frames=i, out_frames=i + ext, header_patched_frames=patched, header_on_broll=flagged)
    json.dump(info, open(job["out"][:-4] + ".json", "w"), indent=1, default=float)
    print(json.dumps(info, default=float))


if __name__ == "__main__":
    main(sys.argv[1])
