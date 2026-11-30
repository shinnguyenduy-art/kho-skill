"""Mổ video mẫu 3 lớp (hình, lời, âm thanh) cho skill tao-skill-content.

Chạy (python hệ thống, nhớ -I):
    python -I mo_video.py <thư_mục_kết_quả> <video> [video ...] [--khong-loi] [--lam-lai]

Mỗi video ra <thư_mục_kết_quả>/<tên video>/:
    hook.jpg       10 giây đầu, 2 khung/giây, có mốc giây
    sheet_01.jpg…  cả video, 1 khung/giây, 30 ô một tấm, có mốc giây
    loi.txt        lời chép [m:ss.s - m:ss.s], mốc theo video; dòng [NGHI BỊA] phải nghe lại
    so_do.json     số đo: khung, thời lượng, bước nhảy hình, độ to, độ to từng giây, đoạn im
    phieu.md       phiếu mổ: số đo điền sẵn, chỗ trống cho 3 lớp (đã có thì không ghi đè)
Thư mục kết quả có thêm tong_hop.md: bảng mọi video đã mổ (dán vào bảng mẫu ở bước 1).

Ghi chú:
- ffmpeg trên máy này crash khi dùng drawtext (lỗi fontconfig), nên mốc giây vẽ bằng Pillow.
- Video đã mổ (có so_do.json) thì bỏ qua; --lam-lai xoá kết quả cũ của video đó rồi mổ lại.
- Chép lời dùng transcribe.py cùng thư mục: nạp large-v3 một lần cho cả loạt, giữ card đến khi xong.
- "Bước nhảy hình" (scene > 0,3) có thể là cắt thật, jump cut hoặc lia máy nhanh: xem ảnh để phân biệt.
- Độ to từng giây = độ to tức thời lớn nhất trong giây đó (LUFS, cửa sổ 0,4 s). Chỗ vọt lên thường là nhạc vào,
  SFX hoặc câu hét.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass
sys.dont_write_bytecode = True  # không để __pycache__ trong thư mục skill

from PIL import Image, ImageDraw, ImageFont  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
TMP_ROOT = "E:/agentcut-tools/tmp" if os.path.isdir("E:/agentcut-tools") else None  # ổ C hay đầy
HOOK_SEC = 10


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")


def mmss(t, dec=False):
    t = max(0.0, t)
    return f"{int(t // 60)}:{t % 60:04.1f}" if dec else f"{int(t // 60)}:{int(t % 60):02d}"


def probe(path):
    r = run(["ffprobe", "-v", "error", "-show_entries",
             "format=duration,size:stream=codec_type,width,height,avg_frame_rate:stream_side_data=rotation",
             "-of", "json", path])
    j = json.loads(r.stdout or "{}")
    streams = j.get("streams", [])
    v = next((s for s in streams if s.get("codec_type") == "video"), {})
    rot = 0
    for sd in v.get("side_data_list") or []:
        if "rotation" in sd:
            rot = int(float(sd["rotation"]))
    w, h = v.get("width", 0), v.get("height", 0)
    if abs(rot) == 90:
        w, h = h, w
    num, _, den = (v.get("avg_frame_rate") or "0/1").partition("/")
    try:
        fps = round(float(num) / float(den or 1), 2)
    except (ValueError, ZeroDivisionError):
        fps = 0
    fmt = j.get("format", {})
    return {"width": w, "height": h, "fps": fps, "duration": round(float(fmt.get("duration") or 0), 2),
            "size_mb": round(int(fmt.get("size") or 0) / 1e6, 1),
            "has_video": bool(v), "has_audio": any(s.get("codec_type") == "audio" for s in streams)}


def grab(path, fps, folder, seconds=None, width=240):
    os.makedirs(folder, exist_ok=True)
    cmd = ["ffmpeg", "-v", "error", "-y"]
    if seconds:
        cmd += ["-t", f"{seconds}"]
    cmd += ["-i", path, "-vf", f"fps={fps},scale={width}:-2", "-q:v", "4", os.path.join(folder, "f_%05d.jpg")]
    run(cmd)
    return sorted(os.path.join(folder, f) for f in os.listdir(folder) if f.endswith(".jpg"))


def load_font(size):
    for name in ("arialbd.ttf", "arial.ttf", "C:/Windows/Fonts/arialbd.ttf", "DejaVuSans-Bold.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default()


def make_sheets(frames, step, cols, rows, name_for, dec=False):
    """Ghép khung thành ảnh lưới có mốc giây ở góc mỗi ô; trả về danh sách file."""
    if not frames:
        return []
    with Image.open(frames[0]) as im0:
        cw, ch = im0.size
    font = load_font(max(14, cw // 9))
    per, outs = cols * rows, []
    for k in range(0, len(frames), per):
        chunk = frames[k:k + per]
        sheet = Image.new("RGB", (cols * cw, ((len(chunk) + cols - 1) // cols) * ch), "black")
        draw = ImageDraw.Draw(sheet)
        for i, fp in enumerate(chunk):
            x, y = (i % cols) * cw, (i // cols) * ch
            with Image.open(fp) as im:
                sheet.paste(im.convert("RGB").resize((cw, ch)), (x, y))
            label = mmss((k + i) * step, dec)
            left, top, right, bottom = draw.textbbox((0, 0), label, font=font)
            draw.rectangle([x, y, x + (right - left) + 8, y + (bottom - top) + 8], fill="black")
            draw.text((x + 4 - left, y + 4 - top), label, font=font, fill="yellow")
        out = name_for(len(outs))
        sheet.save(out, quality=88)
        outs.append(out)
    return outs


def scene_cuts(path, thr=0.3):
    r = run(["ffmpeg", "-v", "info", "-i", path, "-an", "-vf",
             f"scale=320:-2,select='gt(scene,{thr})',showinfo", "-f", "null", "-"])
    return [round(float(x), 2) for x in re.findall(r"pts_time:\s*([\d.]+)", r.stderr)]


def audio_stats(path, duration):
    """Một lượt ffmpeg: đoạn im (dưới -40 dB, từ 0,6 s) và độ to EBU R128."""
    r = run(["ffmpeg", "-nostats", "-v", "info", "-i", path, "-vn", "-af",
             "silencedetect=noise=-40dB:d=0.6,ebur128=peak=true", "-f", "null", "-"])
    err = r.stderr
    per = {}
    for t, m in re.findall(r"\bt:\s*([\d.]+)\s+TARGET:\S+\s+LUFS\s+M:\s*(-?[\d.]+)", err):
        sec = int(float(t))
        per[sec] = max(per.get(sec, -120.0), float(m))
    curve = [round(per.get(s, -120.0), 1) for s in range(int(duration) + 1)]

    def last(pattern):
        found = re.findall(pattern, err)
        return float(found[-1]) if found else None

    loud = {"integrated_lufs": last(r"Integrated loudness:\s*\n\s*I:\s*(-?[\d.]+)"),
            "range_lu": last(r"Loudness range:\s*\n\s*LRA:\s*([\d.]+)"),
            "true_peak_dbtp": last(r"True peak:\s*\n\s*Peak:\s*(-?[\d.]+)")}
    starts = [float(x) for x in re.findall(r"silence_start:\s*(-?[\d.]+)", err)]
    ends = [float(x) for x in re.findall(r"silence_end:\s*([\d.]+)", err)]
    if len(starts) > len(ends):
        ends.append(duration)
    silences = [[round(max(0.0, a), 1), round(b, 1)] for a, b in zip(starts, ends)]
    return loud, curve, silences


def loudest(curve, n=3, gap=3):
    picked = []
    for i in sorted(range(len(curve)), key=lambda k: curve[k], reverse=True):
        if curve[i] <= -60 or len(picked) == n:
            break
        if all(abs(i - j) >= gap for j in picked):
            picked.append(i)
    return sorted(picked)


def jumps(curve, rise=8.0):
    out = []
    for i in range(2, len(curve)):
        base = (curve[i - 1] + curve[i - 2]) / 2
        if curve[i] - base >= rise and curve[i] > -40 and (not out or i - out[-1] > 2):
            out.append(i)
    return out[:8]


def measure(video, folder):
    info = probe(video)
    if info["has_video"]:
        tmp = tempfile.mkdtemp(prefix="mo_", dir=TMP_ROOT)
        try:
            hook = grab(video, 2, os.path.join(tmp, "hook"), seconds=min(HOOK_SEC, info["duration"] or HOOK_SEC))
            make_sheets(hook, 0.5, 5, 4,
                        lambda i: os.path.join(folder, "hook.jpg" if i == 0 else f"hook_{i + 1}.jpg"), dec=True)
            body = grab(video, 1, os.path.join(tmp, "body"))
            make_sheets(body, 1.0, 6, 5, lambda i: os.path.join(folder, f"sheet_{i + 1:02d}.jpg"))
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
    cuts = scene_cuts(video) if info["has_video"] else []
    loud, curve, silences = audio_stats(video, info["duration"]) if info["has_audio"] else ({}, [], [])
    dur = info["duration"] or 1
    meas = dict(info, file=os.path.abspath(video),
                cuts=cuts, shots=len(cuts) + 1,
                avg_shot_sec=round(dur / (len(cuts) + 1), 1),
                cuts_per_min=round(len(cuts) / dur * 60, 1),
                loudness=loud, loudness_per_second=curve,
                loudest=loudest(curve), jumps=jumps(curve), silences=silences)
    with open(os.path.join(folder, "so_do.json"), "w", encoding="utf-8") as f:
        json.dump(meas, f, ensure_ascii=False, indent=1)
    return meas


def transcribe_all(jobs):
    """jobs: [(video, loi.txt)]. Nạp model một lần, giữ card cả loạt. Trả về ghi chú lỗi ('' nếu ổn)."""
    if HERE not in sys.path:
        sys.path.insert(0, HERE)
    try:
        import transcribe as T
    except BaseException as e:  # thiếu bộ cài thì transcribe.py gọi sys.exit
        return f"Chưa chép lời được: {e}"
    lock = T.lock_gpu()
    try:
        chep = T.Chep()
        for video, out in jobs:
            try:
                audio, off = T.load_audio(video)
                lines, nghi = T.to_lines(chep(audio), off)
            except KeyboardInterrupt:
                raise
            except BaseException as e:
                with open(out, "w", encoding="utf-8") as f:
                    f.write(f"# chưa chép lời được: {e}\n")
                print(f"  lời {os.path.basename(video)}: LỖI {e}", flush=True)
                continue
            with open(out, "w", encoding="utf-8") as f:
                f.write("\n".join(lines) + "\n")
            print(f"  lời {os.path.basename(video)}: {len(lines)} đoạn, {nghi} nghi bịa, lệch tiếng {off:+.2f} s",
                  flush=True)
    finally:
        lock.close()
    return ""


def fmt_times(ts, limit=12):
    if not ts:
        return "không có"
    shown = ", ".join(mmss(t) for t in ts[:limit])
    return shown + (f" … (+{len(ts) - limit})" if len(ts) > limit else "")


def loi_stats(path):
    if not os.path.exists(path):
        return "chưa chép"
    with open(path, encoding="utf-8") as f:
        lines = [x for x in f.read().splitlines() if x.strip()]
    if lines and lines[0].startswith("#"):
        return lines[0].lstrip("# ")
    nghi = sum("[NGHI BỊA]" in x for x in lines)
    return f"{len(lines)} đoạn" + (f", {nghi} dòng nghi bịa" if nghi else "")


def write_card(folder, m):
    path = os.path.join(folder, "phieu.md")
    if os.path.exists(path):  # phiếu đã điền thì giữ nguyên
        return
    loud = m.get("loudness") or {}
    huong = "dọc" if m["height"] > m["width"] else "ngang"
    loud_line = (f"{loud.get('integrated_lufs')} LUFS, đỉnh {loud.get('true_peak_dbtp')} dBTP, "
                 f"dải {loud.get('range_lu')} LU" if loud else "không có tiếng")
    curve = m.get("loudness_per_second") or []
    to_nhat = ", ".join(f"{mmss(s)} ({curve[s]} LUFS)" for s in m.get("loudest", [])) or "không rõ"
    sil = ", ".join(f"{mmss(a)}–{mmss(b)}" for a, b in m.get("silences", [])[:10]) or "không có"
    card = f"""# Phiếu mổ: {os.path.basename(folder)}

- File: `{m['file']}`
- Khung: {m['width']}x{m['height']} ({huong}), {m['fps']} fps, dài {mmss(m['duration'])} ({m['size_mb']} MB)
- Bước nhảy hình (scene > 0,3): {len(m['cuts'])} lần, trung bình {m['avg_shot_sec']} giây/cảnh, {m['cuts_per_min']} lần/phút. Mốc: {fmt_times(m['cuts'])}
- Độ to: {loud_line}. To nhất: {to_nhat}. Độ to vọt lên: {fmt_times(m.get('jumps', []))}
- Đoạn im (dưới -40 dB, từ 0,6 giây): {sil}
- Lời: `loi.txt` ({loi_stats(os.path.join(folder, 'loi.txt'))})
- Ảnh: `hook.jpg` (10 giây đầu, 2 khung/giây), `sheet_*.jpg` (1 khung/giây)

## Hình
- Bố cục, khung, logo, tag nguồn, che mặt:
- Chữ trên màn hình (vị trí, màu, mấy dòng, mấy chữ, hiện lúc nào):
- Nhịp cắt, B-roll, zoom:

## Lời
- Hook 0–5 giây (nguyên văn + chữ trên hình):
- Thứ tự ý:
- Câu đắt (nguyên văn + mốc):
- Giọng, xưng hô, câu kêu gọi cuối:

## Âm thanh
- Nhạc nền (có/không, đổi lúc nào):
- SFX (ghi "chưa xác nhận" nếu chưa nghe bằng earshot):
- Cú chốt (đoạn to nhất có trùng câu đắt không):
"""
    with open(path, "w", encoding="utf-8") as f:
        f.write(card)


def write_summary(out):
    rows = []
    for name in sorted(os.listdir(out)):
        p = os.path.join(out, name, "so_do.json")
        if not os.path.exists(p):
            continue
        with open(p, encoding="utf-8") as f:
            m = json.load(f)
        lufs = (m.get("loudness") or {}).get("integrated_lufs")
        rows.append(f"| {name} | {m['width']}x{m['height']} | {mmss(m['duration'])} | {m['cuts_per_min']} | "
                    f"{lufs if lufs is not None else '–'} | {loi_stats(os.path.join(out, name, 'loi.txt'))} |")
    table = ("| Video | Khung | Dài | Bước nhảy/phút | LUFS | Lời |\n|---|---|---|---|---|---|\n"
             + "\n".join(rows) + "\n")
    with open(os.path.join(out, "tong_hop.md"), "w", encoding="utf-8") as f:
        f.write("# Tổng hợp video đã mổ\n\n" + table)
    print("\n" + table)


def same_file(meas_path, video):
    with open(meas_path, encoding="utf-8") as f:
        old = json.load(f).get("file", "")
    return os.path.normcase(old) == os.path.normcase(os.path.abspath(video))


def main():
    ap = argparse.ArgumentParser(description="Mổ video mẫu 3 lớp: hình, lời, âm thanh")
    ap.add_argument("out", help="thư mục kết quả")
    ap.add_argument("videos", nargs="+")
    ap.add_argument("--khong-loi", action="store_true", help="bỏ qua chép lời")
    ap.add_argument("--lam-lai", action="store_true", help="xoá kết quả cũ rồi mổ lại")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    done, jobs, used = [], [], set()
    for video in a.videos:
        if not os.path.isfile(video):
            print(f"Không thấy file: {video}", file=sys.stderr)
            continue
        name = os.path.splitext(os.path.basename(video))[0]
        folder = os.path.join(a.out, name)
        meas_path = os.path.join(folder, "so_do.json")
        if folder in used or (os.path.exists(meas_path) and not same_file(meas_path, video)):
            # trùng tên với video khác (vd hai file cùng tên mau.mp4): thêm tên thư mục cha
            parent = os.path.basename(os.path.dirname(os.path.abspath(video))) or "video"
            name = f"{parent}_{name}"
            folder = os.path.join(a.out, name)
            meas_path = os.path.join(folder, "so_do.json")
        used.add(folder)
        if os.path.exists(meas_path) and not a.lam_lai:
            with open(meas_path, encoding="utf-8") as f:
                meas = json.load(f)
            print(f"Đã mổ rồi, bỏ qua đo: {name}", flush=True)
        else:
            if a.lam_lai and os.path.isdir(folder):
                shutil.rmtree(folder)
            os.makedirs(folder, exist_ok=True)
            print(f"Mổ {name} ...", flush=True)
            meas = measure(video, folder)
        done.append((folder, meas))
        loi = os.path.join(folder, "loi.txt")
        if not a.khong_loi and meas.get("has_audio") and not os.path.exists(loi):
            jobs.append((video, loi))
    if jobs:
        note = transcribe_all(jobs)
        if note:
            print(note, file=sys.stderr)
    for folder, meas in done:
        write_card(folder, meas)
    write_summary(a.out)


if __name__ == "__main__":
    main()
