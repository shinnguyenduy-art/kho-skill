"""Index a folder of clips: duration/size + a mid frame each, tiled into labelled contact sheets."""
import sys, os, glob, json, subprocess
sys.path.insert(0, "E:/agentcut-tools/py2")
from PIL import Image, ImageDraw, ImageFont
src, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
files = sorted(glob.glob(os.path.join(src, "*.mp4")))
idx = []
for i, f in enumerate(files):
    p = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                   "stream=width,height:format=duration", "-of", "json", f],
                                  capture_output=True, text=True).stdout)
    d = float(p["format"]["duration"]); w, h = p["streams"][0]["width"], p["streams"][0]["height"]
    jp = f"{out}/{i:03d}.jpg"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(d * 0.4), "-i", f, "-frames:v", "1",
                    "-vf", "scale=144:256:force_original_aspect_ratio=decrease,pad=144:256:(ow-iw)/2:(oh-ih)/2", jp])
    idx.append({"i": i, "file": f, "dur": round(d, 2), "w": w, "h": h})
json.dump(idx, open(f"{out}/index.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
font = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 22)
per = 40
for s in range(0, len(idx), per):
    sheet = Image.new("RGB", (10 * 144, 4 * 256), "white")
    for k, it in enumerate(idx[s:s + per]):
        try: im = Image.open(f"{out}/{it['i']:03d}.jpg")
        except Exception: continue
        x, y = (k % 10) * 144, (k // 10) * 256
        sheet.paste(im, (x, y))
        ImageDraw.Draw(sheet).text((x + 4, y + 2), f"{it['i']} {it['dur']:.0f}s", font=font, fill="yellow",
                                   stroke_width=3, stroke_fill="black")
    sheet.save(f"{out}/sheet_{s // per}.jpg")
print(len(idx), "clips")
