"""Vẽ ô "Trả lời bình luận của <tên>" kiểu TikTok lên PNG trong suốt 1080x1920.
Kích thước đo từ video mẫu "1 tháng nhận 2 lần lương-Dao.mp4": hộp trắng bo góc x 370-998, top 1138 (ngang ngực),
avatar tròn xám, dòng đầu xám Arial 27, bình luận đen Arial Bold 41 chữ thường, xuống dòng ~540 px.

usage: python -X utf8 -I bubble.py <ra.png> "<tên>" "<bình luận>" [--top 1138]
  --top : mép trên của hộp (px). Mặc định 1138. Mặt người cao/thấp khác thì chỉnh để hộp không che mặt.
Cần Windows fonts: C:/Windows/Fonts/arial.ttf và arialbd.ttf. Pillow: E:/agentcut-tools/py2 hoặc cài sẵn.
"""
import sys, argparse
sys.path.insert(0, "E:/agentcut-tools/py2")
from PIL import Image, ImageDraw, ImageFont

ap = argparse.ArgumentParser()
ap.add_argument("out"); ap.add_argument("name"); ap.add_argument("text")
ap.add_argument("--top", type=int, default=1138)
a = ap.parse_args()

fh = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 27)
fc = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 41)
X0, X1, TXT_X, WRAP, STEP = 370, 998, 452, 540, 47

lines, cur = [], ""
for w in a.text.split():
    t = (cur + " " + w).strip()
    if fc.getlength(t) <= WRAP: cur = t
    else: lines.append(cur); cur = w
lines.append(cur)

top = a.top
h = 30 + 30 + 6 + STEP * len(lines) + 20
img = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
d = ImageDraw.Draw(img)
d.rounded_rectangle((X0, top, X1, top + h), 22, fill=(255, 255, 255, 255))
d.polygon([(X0, top + h - 30), (X0 + 34, top + h), (X0, top + h + 22)], fill=(255, 255, 255, 255))   # đuôi nhọn
cx, cy, r = 412, top + 72, 23                                                                         # avatar
d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(205, 205, 210, 255))
d.ellipse((cx - 9, cy - 15, cx + 9, cy + 3), fill=(245, 245, 247, 255))
d.pieslice((cx - 17, cy + 2, cx + 17, cy + 34), 180, 360, fill=(245, 245, 247, 255))
d.text((TXT_X, top + 30), f"Trả lời bình luận của {a.name}", font=fh, fill=(120, 120, 128, 255))
y = top + 30 + 30 + 6
for ln in lines:
    d.text((TXT_X, y), ln, font=fc, fill=(22, 22, 24, 255)); y += STEP
img.save(a.out)
print(f"bubble {a.out}: {len(lines)} dòng, hộp y {top}-{top + h} ({100 * top / 1920:.0f}%-{100 * (top + h) / 1920:.0f}% chiều cao)")
