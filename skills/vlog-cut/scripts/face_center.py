"""Cho bản dọc 9:16 từ nguồn ngang: dò mặt trong từng đoạn, ghi 'cx' (tâm ngang, hệ 1920) vào cut.json.
Chạy: python -I face_center.py <cut.json>
Đoạn không thấy mặt -> cx=960 (cắt giữa). Mặt ở sát mép (<350 hoặc >1570) với cảnh phong cảnh nên sửa tay về 960.
"""
import os, subprocess, sys
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import load_json, proxy_of, save_json  # noqa: E402

cut_p = sys.argv[1]
det = cv2.FaceDetectorYN.create(os.path.join(os.path.dirname(os.path.abspath(__file__)), "yunet.onnx"), "", (640, 360), 0.6, 0.3, 5000)
cuts = load_json(cut_p)
for c in cuts:
    src = proxy_of(c["file"])
    off = c.get("offset", 0)
    cxs = []
    for t in np.linspace(c["in"] + 0.2, c["out"] - 0.2, 6):
        r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t - off:.2f}", "-i", src, "-frames:v", "1", "-vf", "scale=640:360",
                            "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True).stdout
        if len(r) != 640 * 360 * 3:
            continue
        _, f = det.detect(np.frombuffer(r, np.uint8).reshape(360, 640, 3))
        if f is None:
            continue
        area = sum(v[2] * v[3] for v in f)
        cxs.append(sum((v[0] + v[2] / 2) * v[2] * v[3] for v in f) / area * 3)
    c["cx"] = int(min(1616, max(304, np.median(cxs)))) if cxs else 960
    print(c.get("id"), os.path.basename(c["file"])[-12:], len(cxs), c["cx"], flush=True)
save_json(cuts, cut_p)
