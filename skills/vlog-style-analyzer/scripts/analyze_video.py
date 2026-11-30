"""Đo một video mẫu để phân tích style dựng.

Cách chạy:
    python -I analyze_video.py <video> <thư_mục_kết_quả> [--fps 10] [--sheet-fps 2]

Kết quả trong thư mục:
    summary.md        tóm tắt số đo + dòng thời gian sự kiện (đọc file này trước)
    analysis.json     toàn bộ số liệu thô
    sheets/sheet_XX.jpg  ảnh ghép khung hình có ghi mốc giây (xem để thấy chữ, đồ hoạ, màu)
    cuts/cut_XX_<t>.jpg  khung hình ngay trước/sau mỗi điểm cắt
    audio.mp3         âm thanh tách riêng (dùng khi cần lấy lời thoại)

Chỉ cần ffmpeg/ffprobe trong PATH và python có numpy, opencv, pillow.
"""
import argparse, json, os, re, subprocess, sys, math

import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont

sys.stdout.reconfigure(encoding="utf-8")


def run(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, **kw)


def probe(path):
    r = run(["ffprobe", "-v", "error", "-show_entries",
             "format=duration:stream=codec_type,width,height,r_frame_rate,sample_rate,channels",
             "-of", "json", path])
    d = json.loads(r.stdout)
    v = next(s for s in d["streams"] if s["codec_type"] == "video")
    a = next((s for s in d["streams"] if s["codec_type"] == "audio"), None)
    num, den = v["r_frame_rate"].split("/")
    return {
        "duration": float(d["format"]["duration"]),
        "width": int(v["width"]), "height": int(v["height"]),
        "fps": round(float(num) / float(den), 3),
        "has_audio": a is not None,
    }


def read_frames(path, fps, w, h):
    """Giải mã video thành mảng RGB nhỏ ở fps cố định."""
    cmd = ["ffmpeg", "-v", "error", "-i", path, "-vf", f"fps={fps},scale={w}:{h}",
           "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    raw = run(cmd).stdout
    n = len(raw) // (w * h * 3)
    return np.frombuffer(raw[: n * w * h * 3], np.uint8).reshape(n, h, w, 3)


def scene_cuts(path, thr):
    r = run(["ffmpeg", "-v", "info", "-i", path, "-vf",
             f"select='gt(scene,{thr})',showinfo", "-an", "-f", "null", "-"], text=True,
            encoding="utf-8", errors="replace")
    return [round(float(m), 2) for m in re.findall(r"pts_time:([\d.]+)", r.stderr)]


def frame_stats(frames):
    out = []
    for f in frames:
        hsv = cv2.cvtColor(f, cv2.COLOR_RGB2HSV)
        lum = float(f.mean())
        sat = float(hsv[..., 1].mean())
        # chữ/khối vàng kiểu (255,214,0): hue 20-35 (thang 0-180), bão hoà và sáng cao
        yel = float(((hsv[..., 0] >= 18) & (hsv[..., 0] <= 34) & (hsv[..., 1] > 150) & (hsv[..., 2] > 200)).mean())
        red = float((((hsv[..., 0] <= 6) | (hsv[..., 0] >= 172)) & (hsv[..., 1] > 160) & (hsv[..., 2] > 150)).mean())
        white = float(((f.min(axis=2) > 235)).mean())
        out.append({"lum": lum, "sat": sat, "yellow": yel, "red": red, "white": white})
    return out


def detect_flashes(stats, fps):
    lum = np.array([s["lum"] for s in stats])
    ev = []
    for i in range(1, len(lum) - 1):
        base = min(lum[max(0, i - 3):i].min(), lum[i + 1:i + 4].min()) if i + 1 < len(lum) else lum[i - 1]
        if lum[i] - base > 45 and lum[i] >= lum[i - 1] and lum[i] >= lum[i + 1]:
            ev.append(round(i / fps, 2))
    return ev


def detect_bw(stats, fps):
    sat = np.array([s["sat"] for s in stats])
    lum = np.array([s["lum"] for s in stats])
    med = float(np.median(sat))
    segs, start = [], None
    for i, v in enumerate(sat):
        # khung gần đen (màn đen tiêu đề) cũng có độ bão hoà thấp: không tính là trắng đen
        low = v < max(12, med * 0.25) and lum[i] > 35
        if low and start is None:
            start = i
        if (not low or i == len(sat) - 1) and start is not None:
            end = i if not low else i + 1
            if end - start >= max(2, int(0.3 * fps)):
                segs.append([round(start / fps, 2), round(end / fps, 2)])
            start = None
    return segs


_ORB = None


def pair_transform(g1, g2):
    """Tỉ lệ phóng + dịch chuyển giữa 2 khung xám. Trả None nếu không khớp được (cảnh khác hẳn)."""
    global _ORB
    _ORB = _ORB or cv2.ORB_create(800)
    k1, d1 = _ORB.detectAndCompute(g1, None)
    k2, d2 = _ORB.detectAndCompute(g2, None)
    if d1 is None or d2 is None or len(k1) < 20 or len(k2) < 20:
        return None
    m = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True).match(d1, d2)
    if len(m) < 15:
        return None
    p1 = np.float32([k1[x.queryIdx].pt for x in m]); p2 = np.float32([k2[x.trainIdx].pt for x in m])
    M, inl = cv2.estimateAffinePartial2D(p1, p2, method=cv2.RANSAC, ransacReprojThreshold=3)
    if M is None or inl.sum() < 12 or inl.sum() < 0.25 * len(m):
        return None
    return {"scale": round(math.hypot(M[0, 0], M[1, 0]), 4), "dx": round(float(M[0, 2]), 1),
            "dy": round(float(M[1, 2]), 1)}


def motion(frames, fps, jumps):
    """Chuyển động giữa các khung liền nhau, bỏ qua các bước nhảy (cắt/punch) đã phân loại riêng."""
    gray = [cv2.cvtColor(f, cv2.COLOR_RGB2GRAY) for f in frames]
    jump_idx = {int(round(j["t"] * fps)) for j in jumps}
    res = []
    for i in range(1, len(gray)):
        if i in jump_idx:
            res.append(None); continue
        r = pair_transform(gray[i - 1], gray[i])
        res.append(dict(t=round(i / fps, 2), **r) if r else None)
    return res


def classify_jumps(frames, fps, cuts):
    """Tìm mọi bước nhảy hình (cắt cảnh của ffmpeg + đỉnh chênh lệch khung) rồi phân loại:
    cut = sang cảnh khác hẳn; jump-cut = cùng khung hình, nhảy thời gian; punch-in/out = zoom tức thì."""
    gray = [cv2.cvtColor(f, cv2.COLOR_RGB2GRAY) for f in frames]
    diff = np.array([0.0] + [float(cv2.absdiff(gray[i], gray[i - 1]).mean()) for i in range(1, len(gray))])
    med = float(np.median(diff[1:])) if len(diff) > 1 else 0
    cand = {int(round(c * fps)) for c in cuts}
    for i in range(1, len(diff) - 1):
        loc = diff[max(1, i - 5):i + 6]
        if diff[i] > max(3 * med, 6) and diff[i] == loc.max() and diff[i] > 2 * np.median(loc):
            cand.add(i)
    out = []
    for i in sorted(cand):
        if i < 1 or i >= len(gray):
            continue
        r = pair_transform(gray[i - 1], gray[i])
        t = round(i / fps, 2)
        if r is None:
            out.append({"t": t, "kind": "cut"})
        elif r["scale"] > 1.04:
            out.append({"t": t, "kind": "punch-in", "scale": r["scale"]})
        elif r["scale"] < 0.96:
            out.append({"t": t, "kind": "punch-out", "scale": r["scale"]})
        elif math.hypot(r["dx"], r["dy"]) > 8 or diff[i] > 4 * med:
            out.append({"t": t, "kind": "jump-cut"})
    # gộp sự kiện sát nhau (< 0.15 s)
    merged = []
    for e in out:
        if merged and e["t"] - merged[-1]["t"] < 0.15:
            continue
        merged.append(e)
    return merged


def zoom_events(mot, fps, cuts, duration):
    """Gom chuyển động thành sự kiện: punch (nhảy zoom đột ngột), whip (zoom nhanh có nhoè), push (đẩy chậm), shake (rung)."""
    ev = []
    # đẩy chậm: trong mỗi cảnh, tích luỹ tỉ lệ qua cửa sổ 1.5 s, mỗi bước nhỏ
    bounds = [0.0] + cuts + [duration]
    for a, b in zip(bounds[:-1], bounds[1:]):
        seg = [m for m in mot if m and a < m["t"] < b and abs(m["scale"] - 1) <= 0.05]
        if len(seg) < 5:
            continue
        cum, st = 1.0, None
        run_start = seg[0]["t"]; acc = 1.0
        for m in seg:
            if (m["scale"] - 1) * (acc - 1) < 0 or abs(m["scale"] - 1) < 0.002:
                if abs(acc - 1) > 0.06:
                    ev.append({"t": run_start, "type": "push-in" if acc > 1 else "pull-out",
                               "until": m["t"], "total_scale": round(acc, 3)})
                acc, run_start = 1.0, m["t"]
            acc *= m["scale"]
        if abs(acc - 1) > 0.06:
            ev.append({"t": run_start, "type": "push-in" if acc > 1 else "pull-out",
                       "until": seg[-1]["t"], "total_scale": round(acc, 3)})
    # rung: dịch chuyển đổi dấu liên tục với biên độ lớn
    xs = [(m["t"], m["dx"], m["dy"]) for m in mot if m]
    for j in range(2, len(xs)):
        (t0, x0, y0), (t1, x1, y1), (t2, x2, y2) = xs[j - 2], xs[j - 1], xs[j]
        big = lambda x, y: math.hypot(x, y) > 6
        if big(x1, y1) and big(x2, y2) and (x1 * x2 + y1 * y2) < 0:
            if not ev or ev[-1]["type"] != "shake" or t2 - ev[-1]["t"] > 0.6:
                ev.append({"t": t1, "type": "shake"})
    return sorted(ev, key=lambda e: e["t"])


def audio_analysis(path, outdir, has_audio):
    if not has_audio:
        return {}
    run(["ffmpeg", "-v", "error", "-y", "-i", path, "-vn", "-ac", "1", "-b:a", "96k",
         os.path.join(outdir, "audio.mp3")])
    r = run(["ffmpeg", "-v", "info", "-i", path, "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"],
            text=True, encoding="utf-8", errors="replace")
    txt = r.stderr
    def grab(pat):
        m = re.findall(pat, txt)
        return float(m[-1]) if m else None
    summary = {
        "integrated_lufs": grab(r"I:\s+(-?[\d.]+) LUFS"),
        "lra_lu": grab(r"LRA:\s+(-?[\d.]+) LU"),
        "true_peak_dbfs": grab(r"Peak:\s+(-?[\d.]+) dBFS"),
    }
    # mức âm lượng từng 0.1s (momentary)
    mom = [(float(t), float(m)) for t, m in re.findall(r"t:\s*([\d.]+)\s+TARGET.*?M:\s*(-?[\d.]+)", txt)]
    # dò âm "đập" (SFX/nhịp) bằng spectral flux trên PCM 16 kHz
    pcm = np.frombuffer(run(["ffmpeg", "-v", "error", "-i", path, "-vn", "-ac", "1", "-ar", "16000",
                              "-f", "s16le", "-"]).stdout, np.int16).astype(np.float32) / 32768
    hop, win = 160, 1024
    onsets = []
    if len(pcm) > win:
        n = (len(pcm) - win) // hop
        idx = np.arange(win)[None, :] + hop * np.arange(n)[:, None]
        spec = np.abs(np.fft.rfft(pcm[idx] * np.hanning(win), axis=1))
        hi = spec[:, 128:]  # > 2 kHz: tiếng click, pop, whoosh, ding nổi rõ hơn giọng
        flux = np.maximum(np.diff(np.log1p(hi), axis=0), 0).sum(axis=1)
        flux = np.convolve(flux, np.ones(3) / 3, "same")
        thr = np.median(flux) + 4 * (np.median(np.abs(flux - np.median(flux))) * 1.4826)
        last = -1
        for i in range(1, len(flux) - 1):
            if flux[i] > thr and flux[i] >= flux[i - 1] and flux[i] >= flux[i + 1]:
                t = (i + 1) * hop / 16000
                if t - last > 0.15:
                    onsets.append({"t": round(t, 2), "strength": round(float(flux[i] / thr), 2)})
                    last = t
        # đoạn im lặng (> 0.35 s dưới -45 dBFS)
        rms = np.sqrt((pcm[: len(pcm) // 1600 * 1600].reshape(-1, 1600) ** 2).mean(axis=1) + 1e-12)
        db = 20 * np.log10(rms)
        sil, st = [], None
        for i, v in enumerate(db):
            if v < -45 and st is None: st = i
            if (v >= -45 or i == len(db) - 1) and st is not None:
                if i - st >= 4: sil.append([round(st * 0.1, 1), round(i * 0.1, 1)])
                st = None
        summary["silences"] = sil
    summary["onsets"] = onsets
    summary["momentary"] = [[round(t, 1), m] for t, m in mom[::5]]  # mỗi 0.5 s
    return summary


def font(sz):
    for p in ["C:/Windows/Fonts/arialbd.ttf", "C:/Windows/Fonts/arial.ttf",
              "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
              "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]:
        if os.path.exists(p):
            return ImageFont.truetype(p, sz)
    return ImageFont.load_default()


def contact_sheets(path, outdir, hook_fps, body_fps, hook_sec, duration, aspect):
    """Ảnh ghép: đoạn hook dày (hook_fps), phần thân thưa hơn (body_fps)."""
    os.makedirs(os.path.join(outdir, "sheets"), exist_ok=True)
    vertical = aspect < 1
    cols, rows = (5, 3) if vertical else (3, 4)
    tw = 216 if vertical else 400
    th = int(round(tw / aspect / 2) * 2)
    times = list(np.arange(0, min(hook_sec, duration), 1 / hook_fps))
    times += list(np.arange(hook_sec, duration, 1 / body_fps)) if duration > hook_sec else []
    f = font(20)
    per = cols * rows
    paths = []
    allfr = {}
    for fps_, t0, t1 in [(hook_fps, 0, min(hook_sec, duration)), (body_fps, hook_sec, duration)]:
        if t1 <= t0:
            continue
        cmd = ["ffmpeg", "-v", "error", "-ss", str(t0), "-t", str(t1 - t0), "-i", path, "-vf",
               f"fps={fps_},scale={tw}:{th}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
        raw = run(cmd).stdout
        n = len(raw) // (tw * th * 3)
        arr = np.frombuffer(raw[: n * tw * th * 3], np.uint8).reshape(n, th, tw, 3)
        for k in range(n):
            allfr[round(t0 + k / fps_, 2)] = arr[k]
    keys = sorted(allfr)
    for s in range(0, len(keys), per):
        img = Image.new("RGB", (cols * tw, rows * (th + 26)), (20, 20, 20))
        d = ImageDraw.Draw(img)
        for k, t in enumerate(keys[s:s + per]):
            x, y = (k % cols) * tw, (k // cols) * (th + 26)
            img.paste(Image.fromarray(allfr[t]), (x, y + 26))
            mm, ss = divmod(t, 60)
            d.text((x + 5, y + 2), f"{int(mm)}:{ss:04.1f}", fill=(255, 230, 0), font=f)
        tag = "hook" if keys[s] < hook_sec else "body"
        p = os.path.join(outdir, "sheets", f"sheet_{s // per + 1:02d}_{tag}_{keys[s]:.0f}s.jpg")
        img.save(p, quality=80)
        paths.append(p)
    return paths


def cut_frames(path, outdir, cuts, aspect, limit=24):
    """Cặp khung trước/sau cho các bước nhảy (tối đa `limit`, ưu tiên rải đều)."""
    os.makedirs(os.path.join(outdir, "cuts"), exist_ok=True)
    out = []
    w = 216 if aspect < 1 else 384
    h = int(round(w / aspect / 2) * 2)
    if len(cuts) > limit:
        cuts = [cuts[int(i * len(cuts) / limit)] for i in range(limit)]
    for i, c in enumerate(cuts, 1):
        pair = []
        for t in (max(0, c - 0.08), c + 0.05):
            r = run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", path, "-frames:v", "1",
                     "-vf", f"scale={w}:{h}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"])
            if len(r.stdout) == w * h * 3:
                pair.append(Image.fromarray(np.frombuffer(r.stdout, np.uint8).reshape(h, w, 3)))
        if len(pair) == 2:
            img = Image.new("RGB", (w * 2 + 6, h), (255, 0, 0))
            img.paste(pair[0], (0, 0)); img.paste(pair[1], (w + 6, 0))
            p = os.path.join(outdir, "cuts", f"cut_{i:02d}_{c:.2f}s.jpg")
            img.save(p, quality=80); out.append(p)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video"); ap.add_argument("outdir")
    ap.add_argument("--fps", type=float, default=0, help="fps phân tích (mặc định 10, video > 90s dùng 6)")
    ap.add_argument("--hook-sec", type=float, default=15, help="số giây đầu coi là hook, xem dày hơn")
    ap.add_argument("--hook-fps", type=float, default=2)
    ap.add_argument("--body-fps", type=float, default=0, help="mặc định: 0.5 nếu video > 60s, ngược lại 2")
    ap.add_argument("--scene", type=float, default=0.3)
    a = ap.parse_args()
    os.makedirs(a.outdir, exist_ok=True)

    info = probe(a.video)
    dur = info["duration"]
    aspect = info["width"] / info["height"]
    fps = a.fps or (6 if dur > 90 else 10)
    body_fps = a.body_fps or (0.5 if dur > 60 else 2)
    aw, ah = (360, int(round(360 / aspect / 2) * 2)) if aspect < 1 else (640, int(round(640 / aspect / 2) * 2))
    print("Đang đo:", os.path.basename(a.video), info, flush=True)

    ffcuts = [c for c in scene_cuts(a.video, a.scene) if 0.15 < c < dur - 0.15]
    frames = read_frames(a.video, fps, aw, ah)
    stats = frame_stats(frames)
    flashes = detect_flashes(stats, fps)
    bw = detect_bw(stats, fps)
    jumps = classify_jumps(frames, fps, ffcuts)
    mot = motion(frames, fps, jumps)
    cuts = [j["t"] for j in jumps if j["kind"] in ("cut", "jump-cut")]
    zooms = zoom_events(mot, fps, cuts, dur)
    audio = audio_analysis(a.video, a.outdir, info["has_audio"])
    sheets = contact_sheets(a.video, a.outdir, a.hook_fps, body_fps, a.hook_sec, dur, aspect)
    cutimgs = cut_frames(a.video, a.outdir, [j["t"] for j in jumps], aspect)

    shots = [round(b - x, 2) for x, b in zip([0] + cuts, cuts + [dur])]
    yellow_frames = [round(i / fps, 1) for i, s in enumerate(stats) if s["yellow"] > 0.004]
    red_frames = [round(i / fps, 1) for i, s in enumerate(stats) if s["red"] > 0.006]

    res = {"info": info, "analysis_fps": fps, "jumps": jumps, "shot_lengths": shots, "flashes": flashes,
           "bw_segments": bw, "zoom_events": zooms, "audio": audio, "yellow_frames": yellow_frames,
           "red_frames": red_frames, "sheets": sheets, "cut_images": cutimgs}
    with open(os.path.join(a.outdir, "analysis.json"), "w", encoding="utf-8") as fh:
        json.dump(res, fh, ensure_ascii=False, indent=1)

    def ranges(ts, gap=0.5):
        if not ts:
            return []
        out, s, p = [], ts[0], ts[0]
        for t in ts[1:]:
            if t - p > gap:
                out.append((s, p)); s = t
            p = t
        out.append((s, p))
        return out

    def mmss(t):
        m, s = divmod(t, 60)
        return f"{int(m)}:{s:04.1f}"

    names = {"cut": "CẮT CẢNH", "jump-cut": "JUMP CUT", "punch-in": "ZOOM VÀO TỨC THÌ",
             "punch-out": "ZOOM RA TỨC THÌ", "push-in": "ĐẨY ZOOM CHẬM", "pull-out": "KÉO ZOOM RA CHẬM",
             "shake": "RUNG"}
    ev = [(j["t"], names[j["kind"]], f"x{j['scale']}" if "scale" in j else "") for j in jumps]
    ev += [(t, "CHỚP SÁNG", "") for t in flashes]
    ev += [(s, "TRẮNG ĐEN", f"đến {mmss(e)}") for s, e in bw]
    lums = np.array([s["lum"] for s in stats])
    black = [round(i / fps, 1) for i, v in enumerate(lums) if v < 12]
    ev += [(s, "MÀN ĐEN", f"đến {mmss(e)}") for s, e in ranges(black, gap=0.3) if e - s >= 0.3]
    ev += [(z["t"], names[z["type"]], f"x{z['total_scale']} đến {mmss(z['until'])}" if "total_scale" in z else "")
           for z in zooms]
    ev += [(o["t"], "ÂM ĐẬP", f"mạnh {o['strength']}") for o in audio.get("onsets", [])]
    ev.sort()

    def cnt(k):
        return sum(1 for j in jumps if j["kind"] == k)

    visual = len(jumps) + len(flashes)
    n_on = len(audio.get("onsets", []))
    L = [f"# Số đo video: {os.path.basename(a.video)}", "",
         f"- Khung hình: {info['width']}x{info['height']} ({'dọc' if aspect < 1 else 'ngang'}), "
         f"{info['fps']} fps, dài {mmss(dur)}",
         f"- Bước nhảy hình: {len(jumps)} = cắt cảnh {cnt('cut')}, jump cut {cnt('jump-cut')}, "
         f"zoom vào tức thì {cnt('punch-in')}, zoom ra tức thì {cnt('punch-out')}",
         f"- Độ dài đoạn giữa 2 lần cắt: trung bình {np.mean(shots):.2f}s, trung vị {np.median(shots):.2f}s, "
         f"ngắn nhất {min(shots):.2f}s, dài nhất {max(shots):.2f}s",
         f"- Nhịp thay đổi hình (cắt + zoom tức thì + chớp): {visual / dur * 10:.1f} lần / 10 giây",
         "- Chuyển động chậm: " + ", ".join(f"{names[k]} {sum(1 for z in zooms if z['type'] == k)}"
                                           for k in ["push-in", "pull-out", "shake"]),
         f"- Chớp sáng: {len(flashes)}; đoạn trắng đen: {len(bw)}",
         f"- Màu vàng nổi bật (hay là chữ/khối nhấn): {len(ranges(yellow_frames))} đoạn, "
         f"phủ {len(yellow_frames) / max(1, len(stats)) * 100:.0f}% thời lượng",
         f"- Màu đỏ nổi bật: {len(ranges(red_frames))} đoạn, "
         f"phủ {len(red_frames) / max(1, len(stats)) * 100:.0f}% thời lượng",
         ]
    if audio:
        L += [f"- Âm thanh: tổng {audio.get('integrated_lufs')} LUFS, dải động {audio.get('lra_lu')} LU, "
              f"đỉnh {audio.get('true_peak_dbfs')} dBFS",
              f"- Âm đập (ứng viên SFX/nhịp, dải > 2 kHz): {n_on} lần = {n_on / dur * 10:.1f} lần / 10 giây",
              f"- Đoạn im lặng > 0.4s: {len(audio.get('silences', []))}"]

    step = 10 if dur <= 90 else 30
    L += ["", f"## Nhịp theo từng {step} giây", "",
          "| Đoạn | Bước nhảy hình | Chớp | Âm đập | Vàng (% khung) | Âm lượng TB (LUFS) |",
          "|---|---|---|---|---|---|"]
    mom = audio.get("momentary", [])
    for s0 in np.arange(0, dur, step):
        s1 = min(dur, s0 + step)

        def inn(t):
            return s0 <= t < s1
        yel = sum(1 for t in yellow_frames if inn(t)) / max(1, (s1 - s0) * fps) * 100
        ms = [m for t, m in mom if inn(t) and m > -70]
        loud = f"{np.mean(ms):.1f}" if ms else "–"
        L.append(f"| {mmss(s0)}–{mmss(s1)} | {sum(1 for j in jumps if inn(j['t']))} | "
                 f"{sum(1 for t in flashes if inn(t))} | "
                 f"{sum(1 for o in audio.get('onsets', []) if inn(o['t']))} | {yel:.0f}% | {loud} |")

    lim = a.hook_sec if dur > 60 else dur
    title = f"hook {int(lim)} giây đầu" if dur > 60 else "cả video"
    L += ["", f"## Dòng thời gian chi tiết ({title}; đầy đủ trong analysis.json)", "",
          "| Thời điểm | Sự kiện | Chi tiết |", "|---|---|---|"]
    L += [f"| {mmss(t)} | {k} | {x} |" for t, k, x in ev if t <= lim]
    L += ["", "## Ảnh để xem", ""] + [f"- {os.path.relpath(p, a.outdir)}" for p in sheets + cutimgs]
    L += ["", "Lưu ý: số đo là ước lượng tự động. Zoom/rung đo bằng so khớp điểm ảnh nên có thể nhầm khi "
          "camera di chuyển nhiều; 'âm đập' gồm cả SFX lẫn phụ âm mạnh trong giọng nói. "
          "Đối chiếu với ảnh ghép trước khi kết luận."]
    with open(os.path.join(a.outdir, "summary.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(L))
    print("Xong:", os.path.join(a.outdir, "summary.md"))


if __name__ == "__main__":
    main()
