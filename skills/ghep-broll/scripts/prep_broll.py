"""Cắt sẵn một cảnh B-roll từ kho E:/broll thành mp4 dọc 1080x1920 đã chuẩn hoá xoay.
Lý do: nhiều clip điện thoại lưu 1280x720 kèm cờ xoay. pycapcut đọc kích thước thô (ngang) nên CapCut
hiển thị sai. Bản cắt sẵn không còn cờ xoay. File gốc trong kho KHÔNG bị đụng.

usage: python -X utf8 -I prep_broll.py <tên_ra> "<đường dẫn clip trong kho, tương đối với E:/broll>" <bắt_đầu_s> <dài_s>
ra:    E:/agentcut-tools/broll_cut/<tên_ra>.mp4  (dài = dài_s + 0,2 s đệm, không tiếng)
"""
import sys, os, subprocess

name, rel, ss, d = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4])
src = rel if os.path.isabs(rel) else "E:/broll/" + rel
out_dir = "E:/agentcut-tools/broll_cut"
os.makedirs(out_dir, exist_ok=True)
out = f"{out_dir}/{name}.mp4"
r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(ss), "-i", src, "-t", str(d + 0.2),
                    "-vf", "scale=1080:1920:flags=lanczos,fps=30", "-an", "-c:v", "libx264", "-crf", "18",
                    "-preset", "medium", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out],
                   capture_output=True, text=True, encoding="utf-8", errors="replace")
if r.returncode:
    sys.exit("ffmpeg lỗi: " + r.stderr[:300])
p = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,duration",
                    "-of", "csv=p=0", out], capture_output=True, text=True).stdout.strip()
print(out, p)
