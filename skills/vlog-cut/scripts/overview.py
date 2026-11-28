"""Bảng tổng quan: mỗi clip một hàng N khung rải đều (có mốc giây, giờ quay, độ dài) + file lời thoại gộp.
Chạy: python -I overview.py <thư_mục_ra> <file hoặc thư mục>... [--n 10] [--tx <thư_mục_lời_thoại>]
Ra: <thư_mục_ra>/tong-quan_XX.jpg (6–10 clip mỗi ảnh) và loi-thoai-tong.txt nếu có --tx.
"""
import argparse, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import list_videos, load_transcript, probe, proxy_of, stem  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("out"); ap.add_argument("inputs", nargs="+")
ap.add_argument("--n", type=int, default=10); ap.add_argument("--tx")
a = ap.parse_args()
os.makedirs(a.out, exist_ok=True)
F = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 15) if os.path.exists("C:/Windows/Fonts/arialbd.ttf") else ImageFont.load_default()
files = list_videos(a.inputs)
rows, lines = [], []
for f in files:
    dur, w, h = probe(f)
    TW, TH = (213, 120) if w >= h else (108, 192)
    LAB = 110
    row = Image.new("RGB", (LAB + a.n * TW, TH + 18), (20, 20, 20))
    dr = ImageDraw.Draw(row)
    dr.text((3, 3), stem(f)[-14:], fill=(255, 230, 0), font=F)
    dr.text((3, 24), f"{int(dur // 60)}:{int(dur % 60):02d}", fill=(120, 220, 255), font=F)
    src = proxy_of(f)
    for k in range(a.n):
        t = dur * (k + 0.5) / a.n
        r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.2f}", "-i", src, "-frames:v", "1", "-vf",
                            f"scale={TW}:{TH}:force_original_aspect_ratio=decrease,pad={TW}:{TH}:(ow-iw)/2:(oh-ih)/2",
                            "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
        if len(r) == TW * TH * 3:
            row.paste(Image.fromarray(np.frombuffer(r, np.uint8).reshape(TH, TW, 3)), (LAB + k * TW, 18))
        dr.text((LAB + k * TW + 3, 1), f"{int(t // 60)}:{int(t % 60):02d}", fill=(255, 230, 0), font=F)
    rows.append(row)
    if a.tx:
        lines.append(f"##### {stem(f)} ({int(dur // 60)}:{int(dur % 60):02d})")
        lines += [f"{s['start']:7.1f}-{s['end']:7.1f} {s['text']}" for s in load_transcript(a.tx, stem(f))]
per = 10 if rows and rows[0].height < 160 else 6
for i in range(0, len(rows), per):
    g = rows[i:i + per]
    img = Image.new("RGB", (max(r.width for r in g), sum(r.height for r in g)))
    y = 0
    for r in g:
        img.paste(r, (0, y)); y += r.height
    img.save(os.path.join(a.out, f"tong-quan_{i // per + 1:02d}.jpg"), quality=80)
if a.tx:
    open(os.path.join(a.out, "loi-thoai-tong.txt"), "w", encoding="utf-8").write("\n".join(lines))
print("Xong:", len(files), "clip ->", a.out)
