"""Pre-render white-background assets in the 'Hở tý là mất KCN' layout (1080x1920):
- cards/<clip>.mp4 : portrait clip cropped to a 1020x1360 rounded card at y=450, muted, white bg
- cards/<img>.png  : product image centred on white
"""
import sys, subprocess, os
sys.path.insert(0, "E:/agentcut-tools/py2")
from PIL import Image, ImageDraw
R = "E:/agentcut-tools/vo"
os.makedirs(f"{R}/cards", exist_ok=True)
W, H, CX, CY, CW, CH, RAD = 1080, 1920, 144, 450, 792, 1408, 40

# rounded mask (white = keep) and white canvas
m = Image.new("L", (CW, CH), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, CW - 1, CH - 1), RAD, fill=255)
m.save(f"{R}/cards/mask.png")
Image.new("RGB", (W, H), (255, 255, 255)).save(f"{R}/cards/white.png")

for clip in ("IMG_1870", "IMG_1871"):
    src = f"C:/Users/Long/Downloads/{clip}.MOV"
    fc = (f"[0:v]scale={CW}:-2,crop={CW}:{CH}:0:(ih-{CH})/2,format=rgba[v];"
          f"[2:v]format=gray[mk];[v][mk]alphamerge[c];"
          f"[1:v][c]overlay={CX}:{CY}:shortest=1,fps=30,format=yuv420p[o]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-loop", "1", "-i", f"{R}/cards/white.png",
                    "-i", f"{R}/cards/mask.png", "-filter_complex", fc, "-map", "[o]", "-an",
                    "-c:v", "libx264", "-crf", "17", "-preset", "medium", f"{R}/cards/{clip}.mp4"], check=True)
    print("card", clip)

for name, f, w in (("but", "img/but.png", 640), ("bangdinh", "img/bangdinh.jpg", 760)):
    im = Image.open(f"{R}/{f}").convert("RGBA")
    im = im.resize((w, int(im.height * w / im.width)), Image.LANCZOS)
    can = Image.new("RGB", (W, H), (255, 255, 255))
    can.paste(im, ((W - im.width) // 2, 1000 - im.height // 2), im)
    can.save(f"{R}/cards/{name}.png")
    print("img", name, im.size)
