"""Ảnh kiểm tra bản dựng: một khung mỗi N giây, có mốc thời gian. Xem ảnh này trước khi gửi anh.
Chạy: python -I check_sheet.py <video.mp4> <ảnh_ra.jpg> [--every 6]
"""
import argparse, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import probe  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("video"); ap.add_argument("out"); ap.add_argument("--every", type=float, default=0)
a = ap.parse_args()
dur, w, h = probe(a.video)
step = a.every or max(4, round(dur / 60))
TW, TH, COLS = (240, 135, 8) if w >= h else (135, 240, 13)
F = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 16) if os.path.exists("C:/Windows/Fonts/arialbd.ttf") else ImageFont.load_default()
ts = list(np.arange(1, dur, step))
img = Image.new("RGB", (COLS * TW, ((len(ts) + COLS - 1) // COLS) * (TH + 18)), (20, 20, 20))
d = ImageDraw.Draw(img)
for k, t in enumerate(ts):
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.2f}", "-i", a.video, "-frames:v", "1", "-vf", f"scale={TW}:{TH}",
                        "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    x, y = (k % COLS) * TW, (k // COLS) * (TH + 18)
    if len(r) == TW * TH * 3:
        img.paste(Image.fromarray(np.frombuffer(r, np.uint8).reshape(TH, TW, 3)), (x, y + 18))
    d.text((x + 3, y + 1), f"{int(t // 60)}:{int(t % 60):02d}", fill=(255, 230, 0), font=F)
img.save(a.out, quality=80)
print("Xong:", a.out)
