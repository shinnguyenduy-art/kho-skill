"""Draw a TikTok-style 'Trả lời bình luận của <name>' bubble on a transparent 1080x1920 PNG.
Layout measured from the sample '1 tháng nhận 2 lần lương-Dao.mp4':
box x 368-998, top ~1138, radius ~22; avatar circle at (412,1212) r 24; header grey ~30px;
comment bold black ~46px, wrap width ~540px, line step ~52px.
usage: bubble.py out.png "<name>" "<comment>"
"""
import sys
sys.path.insert(0, "E:/agentcut-tools/py2")
from PIL import Image, ImageDraw, ImageFont

out, name, text = sys.argv[1], sys.argv[2], sys.argv[3]
F = "E:/agentcut-tools/fonts/"
fh = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 27)
fc = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 41)
X0, X1, TXT_X, WRAP, STEP = 370, 998, 452, 540, 47

lines, cur = [], ""
for w in text.split():
    t = (cur + " " + w).strip()
    if fc.getlength(t) <= WRAP: cur = t
    else: lines.append(cur); cur = w
lines.append(cur)

top = 1138
h = 30 + 30 + 6 + STEP * len(lines) + 20
img = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
d = ImageDraw.Draw(img)
d.rounded_rectangle((X0, top, X1, top + h), 22, fill=(255, 255, 255, 255))
d.polygon([(X0, top + h - 30), (X0 + 34, top + h), (X0, top + h + 22)], fill=(255, 255, 255, 255))  # bubble tail
cx, cy, r = 412, top + 72, 23                                                            # avatar
d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(205, 205, 210, 255))
d.ellipse((cx - 9, cy - 15, cx + 9, cy + 3), fill=(245, 245, 247, 255))
d.pieslice((cx - 17, cy + 2, cx + 17, cy + 34), 180, 360, fill=(245, 245, 247, 255))
d.text((TXT_X, top + 30), f"Trả lời bình luận của {name}", font=fh, fill=(120, 120, 128, 255))
y = top + 30 + 30 + 6
for ln in lines:
    d.text((TXT_X, y), ln, font=fc, fill=(22, 22, 24, 255)); y += STEP
img.save(out)
print("bubble", out, len(lines), "lines")
