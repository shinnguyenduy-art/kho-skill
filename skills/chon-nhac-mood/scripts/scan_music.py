"""Quet kho nhac CapCut tren may anh Duy, do dac tinh bang so, ghi catalog.json.

Chi DOC cache CapCut, khong ghi vao do. Ket qua: E:\\agentcut-tools\\music_bank\\catalog.json
Chay:  python -X utf8 -I scan_music.py [--limit N] [--min-mb 1.0] [--out DIR]
Chay lai se tiep tuc (bo qua file da do).
Khong nghe duoc: moi dac tinh la so do, chua ai nghe. 'voc_hint' chi la goi y yeu.
"""
import argparse, glob, json, os, shutil, subprocess, sys
import numpy as np

SR = 22050
HOP = 512
CACHE = os.path.join(os.environ.get("LOCALAPPDATA", ""), "CapCut", "User Data", "Cache", "music")


def find_tool(name):
    p = shutil.which(name)
    if p:
        return p
    pat = os.path.join(os.environ.get("LOCALAPPDATA", ""), "Microsoft", "WinGet", "Packages", "Gyan.FFmpeg*", "*", "bin", name + ".exe")
    g = glob.glob(pat)
    if g:
        return g[0]
    sys.exit("khong thay " + name)


FFMPEG, FFPROBE = find_tool("ffmpeg"), find_tool("ffprobe")


def duration(path):
    r = subprocess.run([FFPROBE, "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                       capture_output=True, text=True)
    try:
        return float(r.stdout.strip())
    except ValueError:
        return 0.0


def decode(path, secs=90):
    """Giai ma stereo -> mono bang TRUNG BINH hai kenh (khong cong, tranh +3 dB)."""
    r = subprocess.run([FFMPEG, "-v", "error", "-i", path, "-t", str(secs), "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"],
                       capture_output=True)
    a = np.frombuffer(r.stdout, dtype=np.float32)
    if a.size < SR * 5:
        return None
    a = a[: a.size // 2 * 2].reshape(-1, 2)
    return a.mean(axis=1)


def features(x):
    n = x.size // HOP
    fr = x[: n * HOP].reshape(n, HOP)
    rms = np.sqrt((fr ** 2).mean(axis=1) + 1e-12)
    db = 20 * np.log10(rms + 1e-9)
    gate = db > (np.percentile(db, 95) - 35)
    if gate.sum() < 20:
        return None
    # do sang (centroid) theo khung 4096
    w = np.hanning(2048)
    cs = []
    for i in range(0, x.size - 2048, 4096):
        sp = np.abs(np.fft.rfft(x[i:i + 2048] * w))
        if sp.sum() > 1e-6:
            cs.append((np.arange(sp.size) * SR / 2048 * sp).sum() / sp.sum())
    cen = float(np.median(cs)) if cs else 0.0
    # nhip: bao nang luong -> tu tuong quan
    env = np.maximum(0, np.diff(np.log1p(rms * 50)))
    env = env[: int(60 * SR / HOP)]
    env = env - env.mean()
    ac = np.fft.irfft(np.abs(np.fft.rfft(env, 2 * env.size)) ** 2)[: env.size]
    fps = SR / HOP
    lo, hi = int(fps * 60 / 180), int(fps * 60 / 60)
    seg = ac[lo:hi]
    bpm, conf = 0.0, 0.0
    if seg.size and ac[0] > 0:
        k = int(seg.argmax())
        bpm, conf = 60 * fps / (lo + k), float(seg[k] / ac[0])
        while bpm > 150:
            bpm /= 2
        while 0 < bpm < 65:
            bpm *= 2
    # day nghe: dai 300-3400 Hz / tong (goi y co loi, yeu)
    sp = np.abs(np.fft.rfft(x[: min(x.size, SR * 30)])) ** 2
    fq = np.fft.rfftfreq(min(x.size, SR * 30), 1 / SR)
    voc = float(sp[(fq >= 300) & (fq <= 3400)].sum() / (sp.sum() + 1e-12))
    # doan dau lang: bao lau moi len muc binh thuong
    med = np.median(db[gate])
    up = np.where(db > med - 6)[0]
    intro = float(up[0] * HOP / SR) if up.size else 0.0
    return {
        "rms_db": round(float(db[gate].mean()), 1),
        "dyn_db": round(float(db[gate].std()), 1),
        "centroid_hz": round(cen),
        "bpm": round(bpm, 1), "bpm_conf": round(conf, 2),
        "onset_per_s": round(float((env > env.std() * 1.5).sum() / (env.size / fps)), 2),
        "intro_s": round(intro, 1),
        "voc_hint": round(voc, 2),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--min-mb", type=float, default=1.0, help="chi quet file lon hon (bo tieng ngan)")
    ap.add_argument("--out", default=r"E:\agentcut-tools\music_bank")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    cat_path = os.path.join(a.out, "catalog.json")
    cat = json.load(open(cat_path, encoding="utf-8")) if os.path.exists(cat_path) else {}
    files = sorted(f for f in glob.glob(os.path.join(CACHE, "*")) if os.path.isfile(f)
                   and os.path.getsize(f) >= a.min_mb * 1024 * 1024)
    todo = [f for f in files if os.path.basename(f) not in cat]
    if a.limit:
        todo = todo[: a.limit]
    print(f"cache: {len(files)} file >= {a.min_mb} MB, da do {len(cat)}, se do {len(todo)}")
    for i, f in enumerate(todo, 1):
        name = os.path.basename(f)
        d = duration(f)
        if d < 45:
            cat[name] = {"dur": round(d, 1), "bo": "ngan"}
        else:
            x = decode(f)
            ft = features(x) if x is not None else None
            cat[name] = ({"dur": round(d, 1), **ft} if ft else {"dur": round(d, 1), "bo": "khong-do-duoc"})
        if i % 25 == 0 or i == len(todo):
            json.dump(cat, open(cat_path, "w", encoding="utf-8"), ensure_ascii=False)
            print(f"  {i}/{len(todo)}", flush=True)
    json.dump(cat, open(cat_path, "w", encoding="utf-8"), ensure_ascii=False)
    ok = [v for v in cat.values() if "bpm" in v]
    print(f"xong. catalog: {len(cat)} file, dung duoc {len(ok)}  ->  {cat_path}")


if __name__ == "__main__":
    main()
