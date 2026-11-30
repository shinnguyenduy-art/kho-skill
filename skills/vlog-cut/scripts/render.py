"""Dựng video từ cut.json: cắt chính xác, ghép, chuẩn âm lượng -14 LUFS.
Chạy: python -I render.py <cut.json> <out.mp4> [--size 1920x1080 | 1080x1920] [--vertical] [--fadeout 2]
 - --size theo khung ĐẦU RA. Nguồn cùng hướng thì giữ nguyên (nguồn lệch tỉ lệ thì thêm viền đen).
 - --vertical: nguồn ngang -> khung dọc, cắt 608x1080 quanh 'cx' của từng đoạn (chạy face_center.py trước).
 - Âm: fade 30 ms ở mối nối có lời, 0.15 s ở cảnh; 'vol' từng đoạn; đoạn cuối mờ dần hình + tiếng.
"""
import argparse, os, shutil, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import load_json  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("cut"); ap.add_argument("out")
ap.add_argument("--size", default="1920x1080"); ap.add_argument("--vertical", action="store_true")
ap.add_argument("--fadeout", type=float, default=2.0); ap.add_argument("--preset", default="fast")
ap.add_argument("--lufs", type=float, default=-14.0)
a = ap.parse_args()
W, H = a.size.split("x")
cuts = load_json(a.cut)
tmp = os.path.join(os.path.dirname(os.path.abspath(a.out)), "_tmp_render")
shutil.rmtree(tmp, ignore_errors=True)
os.makedirs(tmp)
parts = []
for k, c in enumerate(cuts):
    d = round(c["out"] - c["in"], 3)
    last = k == len(cuts) - 1
    fi = 0.15 if c.get("broll") else 0.03
    fo = a.fadeout if last else fi
    if a.vertical:
        cx = c.get("cx", 960)
        vf = f"scale=1920:1080,crop=608:1080:{int(cx - 304)}:0,scale={W}:{H}:flags=lanczos"
    else:
        vf = f"scale={W}:{H}:force_original_aspect_ratio=decrease,pad={W}:{H}:(ow-iw)/2:(oh-ih)/2"
    vf += ",fps=30,format=yuv420p"
    if last:
        vf += f",fade=t=out:st={max(0, d - a.fadeout):.3f}:d={a.fadeout}"
    part = os.path.join(tmp, f"p{k:03d}.mp4")
    cmd = ["ffmpeg", "-v", "error", "-y", "-ss", f"{c['in'] - c.get('offset', 0):.3f}", "-i", c["file"], "-t", str(d),
           "-map", "0:v:0", "-map", "0:a:0", "-vf", vf,
           "-af", f"volume={c.get('vol', 1.0)},afade=t=in:d={fi},afade=t=out:st={max(0, d - fo):.3f}:d={fo},aresample=48000",
           "-c:v", "libx264", "-preset", a.preset, "-crf", "19", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", part]
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode:
        sys.exit(f"LỖI đoạn {k + 1}: {c}\n{r.stderr[-600:]}")
    parts.append(part)
    print(f"{k + 1:>3}/{len(cuts)}", flush=True)
lst = os.path.join(tmp, "list.txt")
open(lst, "w", encoding="utf-8").writelines(f"file '{p}'\n" for p in parts)
raw = os.path.join(tmp, "raw.mp4")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", raw], check=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-c:v", "copy",
                "-af", f"loudnorm=I={a.lufs}:TP=-1.5:LRA=11,aresample=48000", "-c:a", "aac", "-b:a", "192k",
                "-movflags", "+faststart", a.out], check=True)
shutil.rmtree(tmp, ignore_errors=True)
r = subprocess.run(["ffmpeg", "-v", "info", "-i", a.out, "-af", "ebur128=peak=true", "-f", "null", "-"],
                   capture_output=True, text=True, encoding="utf-8", errors="replace").stderr
import re  # noqa: E402
I = re.findall(r"I:\s+(-?[\d.]+) LUFS", r); P = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", r)
print("Xong:", a.out, "| âm lượng", I[-1] if I else "?", "LUFS, đỉnh", P[-1] if P else "?", "dBFS")
