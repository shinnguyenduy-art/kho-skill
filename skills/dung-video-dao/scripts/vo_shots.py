"""3-second-rule shot list for the voiceover video: render each shot as a 9:16 rounded card on white."""
import os, json, subprocess
R = "E:/agentcut-tools/vo"
idx = {it["i"]: it for it in json.load(open(f"{R}/sheets/index.json", encoding="utf-8"))}
CX, CY, CW, CH = 144, 450, 792, 1408
DL = "C:/Users/Long/Downloads"
# (vo_start, vo_end, source) ; source = clip index | "but"/"bangdinh" image | ("IMG_1870", start)
SHOTS = [
    (0.00, 2.22, 117), (2.22, 4.76, "but"), (4.76, 7.52, 92), (7.52, 9.22, 84), (9.22, 11.54, 82),
    (11.54, 13.14, 93), (13.14, 15.62, 81), (15.62, 18.32, "but"),
    (18.32, 21.58, "bangdinh"), (21.58, 24.22, 111), (24.22, 26.50, 114), (26.50, 28.44, 112),
    (28.44, 32.26, 1), (32.26, 34.66, 2), (34.66, 37.20, "bangdinh"),
    (37.20, 39.48, 110), (39.48, 42.92, 76), (42.92, 45.10, 78), (45.10, 46.94, ("IMG_1870", 1.0)),
    (46.94, 50.58, ("IMG_1871", 9.1)), (50.58, 53.38, 116), (53.38, 55.94, 100), (55.94, 59.32, 101),
    (59.32, 61.14, 64), (61.14, 64.70, 85), (64.70, 66.82, 115), (66.82, 69.02, 113), (69.02, 70.93, 90),
]
os.makedirs(f"{R}/shots", exist_ok=True)
out = []
for n, (a, b, s) in enumerate(SHOTS):
    d = b - a
    if isinstance(s, str):
        out.append({"a": a, "b": b, "file": f"{R}/cards/{s}.png", "img": True}); continue
    if isinstance(s, tuple):
        src, ss = f"{DL}/{s[0]}.MOV", s[1]
    else:
        it = idx[s]; src = it["file"]
        ss = max(0.5, min(it["dur"] * 0.25, it["dur"] - d - 0.3))
    o = f"{R}/shots/{n:02d}.mp4"
    fc = (f"[0:v]scale={CW}:{CH}:force_original_aspect_ratio=increase,crop={CW}:{CH},format=rgba[v];"
          f"[2:v]format=gray[mk];[v][mk]alphamerge[c];[1:v][c]overlay={CX}:{CY}:shortest=1,fps=30,trim=start_frame=2,setpts=PTS-STARTPTS,format=yuv420p[o]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{ss:.2f}", "-t", f"{d + 0.4:.2f}", "-i", src,
                    "-loop", "1", "-i", f"{R}/cards/white.png", "-i", f"{R}/cards/mask.png",
                    "-filter_complex", fc, "-map", "[o]", "-an", "-c:v", "libx264", "-crf", "18",
                    "-preset", "fast", o], check=True)
    out.append({"a": a, "b": b, "file": o, "img": False})
    print(n, s, f"{d:.2f}s")
json.dump(out, open(f"{R}/shots/shots.json", "w", encoding="utf-8"), indent=1)
