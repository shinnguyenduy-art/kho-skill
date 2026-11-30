"""Làm mờ mặt người trong một đoạn clip (khi người trong clip xin không lộ mặt). CHỈ làm khi anh yêu cầu.
Chạy: python -I blur_faces.py <clip> <giây_bắt_đầu> <giây_kết_thúc> <out.mp4> [tuỳ chọn]
  --keep-red            giữ rõ mặt người mặc áo đỏ (đồng phục nhân viên Tri Thức Việt)
  --force a-b,c-d       trong các khoảng này làm mờ cả người áo đỏ (khi máy nhận nhầm)
  --box "a-b:x0,y0,x1,y1;..."  ô mờ cố định (toạ độ khung đầu ra) khi máy dò sót mặt
  --debug <thư_mục>     lưu khung mỗi 0.5 s để soát
Sau đó trong cut.json: đoạn dùng file này ghi "file": "<out.mp4>", "offset": <giây_bắt_đầu>, giữ "clip" = tên clip gốc.
Rất chậm (~2x thời lượng). Soát ảnh debug: mặt cần mờ có mờ hết không, mặt cần rõ có bị mờ nhầm không.
"""
import json, os, subprocess, sys
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import probe  # noqa: E402

src, t0, t1, out = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
arg = lambda k: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else None
keep_red = "--keep-red" in sys.argv
force = [tuple(map(float, r.split("-"))) for r in arg("--force").split(",")] if arg("--force") else []
boxes = []
if arg("--box"):
    for r in arg("--box").split(";"):
        tr, bx = r.split(":"); a, b = map(float, tr.split("-")); boxes.append((a, b, *map(int, bx.split(","))))
dbg = arg("--debug")
if dbg:
    os.makedirs(dbg, exist_ok=True)
_, W, H = probe(src)
FPS = 30
SW, SH = W // 2, H // 2
det = cv2.FaceDetectorYN.create(os.path.join(os.path.dirname(os.path.abspath(__file__)), "yunet.onnx"), "", (SW, SH), 0.6, 0.3, 5000)
rd = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", str(t0), "-t", str(t1 - t0), "-i", src, "-map", "0:v:0",
                       "-vf", f"scale={W}:{H},fps={FPS}", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
wr = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS),
                       "-i", "-", "-ss", str(t0), "-t", str(t1 - t0), "-i", src, "-map", "0:v", "-map", "1:a:0",
                       "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p",
                       "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", out], stdin=subprocess.PIPE)


def is_staff(fr, x, y, w, h):
    x0, x1 = max(0, int(x - 0.3 * w)), min(W, int(x + 1.3 * w))
    y0, y1 = max(0, int(y + 1.1 * h)), min(H, int(y + 2.6 * h))
    if x1 - x0 < 10 or y1 - y0 < 10:
        return False
    hsv = cv2.cvtColor(fr[y0:y1, x0:x1], cv2.COLOR_BGR2HSV)
    return (((hsv[..., 0] <= 8) | (hsv[..., 0] >= 170)) & (hsv[..., 1] > 120) & (hsv[..., 2] > 70)).mean() > 0.25


tracks, n, fsize = [], 0, W * H * 3
stats = {"frames": 0, "blurred": 0, "kept_red": 0}
while True:
    raw = rd.stdout.read(fsize)
    if len(raw) < fsize:
        break
    fr = np.frombuffer(raw, np.uint8).reshape(H, W, 3).copy()
    t = t0 + n / FPS
    _, faces = det.detect(cv2.resize(fr, (SW, SH)))
    for f in (faces if faces is not None else []):
        x, y, w, h = [v * 2 for v in f[:4]]
        if w < 14:
            continue
        if keep_red and not any(a <= t <= b for a, b in force) and is_staff(fr, x, y, w, h):
            stats["kept_red"] += 1
            tracks = [q for q in tracks if not (abs(q[0] + q[2] / 2 - (x + w / 2)) < w and abs(q[1] + q[3] / 2 - (y + h / 2)) < h)]
            continue
        best = next((q for q in tracks if abs(q[0] + q[2] / 2 - (x + w / 2)) < max(w, q[2]) and abs(q[1] + q[3] / 2 - (y + h / 2)) < max(h, q[3])), None)
        if best:
            best[:] = [0.5 * best[0] + 0.5 * x, 0.5 * best[1] + 0.5 * y, max(w, 0.8 * best[2]), max(h, 0.8 * best[3]), n]
        else:
            tracks.append([x, y, w, h, n])
    tracks = [q for q in tracks if n - q[4] <= int(0.4 * FPS)]
    fixed = [(x0 + (x1 - x0) * 0.155, y0 + (y1 - y0) * 0.17, (x1 - x0) / 1.9, (y1 - y0) / 1.9, n)
             for a, b, x0, y0, x1, y1 in boxes if a <= t <= b]
    for x, y, w, h, _ in tracks + fixed:
        x0, y0 = int(max(0, x - 0.45 * w)), int(max(0, y - 0.5 * h))
        x1, y1 = int(min(W, x + 1.45 * w)), int(min(H, y + 1.45 * h))
        if x1 - x0 < 4 or y1 - y0 < 4:
            continue
        roi = fr[y0:y1, x0:x1]
        k = max(15, (max(x1 - x0, y1 - y0) // 3) | 1)
        sm = cv2.resize(roi, (max(1, (x1 - x0) // 12), max(1, (y1 - y0) // 12)))
        bl = cv2.GaussianBlur(cv2.resize(sm, (x1 - x0, y1 - y0)), (k, k), 0)
        mask = np.zeros((y1 - y0, x1 - x0), np.float32)
        cv2.ellipse(mask, ((x1 - x0) // 2, (y1 - y0) // 2), ((x1 - x0) // 2, (y1 - y0) // 2), 0, 0, 360, 1.0, -1)
        mask = cv2.GaussianBlur(mask, (21, 21), 0)[..., None]
        fr[y0:y1, x0:x1] = (bl * mask + roi * (1 - mask)).astype(np.uint8)
        stats["blurred"] += 1
    if dbg and n % 15 == 0:
        cv2.imwrite(os.path.join(dbg, f"f{n // 15:04d}_{t:07.2f}.jpg"), cv2.resize(fr, (W // 4, H // 4)))
    wr.stdin.write(fr.tobytes())
    n += 1
stats["frames"] = n
wr.stdin.close(); wr.wait(); rd.wait()
print(json.dumps(stats))
