"""Biến lời thoại Whisper của video dài thành file đọc được để chọn đoạn cắt short.
Chạy: python -I doc_loi.py <thư_mục_lời_thoại> <video> <thư_mục_ra> [--phut 20]
Ra: <thư_mục_ra>/loi_01.txt, loi_02.txt... mỗi file ~20 phút video, mỗi dòng:
    [12:34.5 | 754.5-760.1] câu nói
Khoảng lặng >= 2 s được đánh dấu "-- lặng 3.4s --" (thường là chỗ đổi chủ đề / ranh giới short tự nhiên).
Đọc HẾT các file này trước khi chọn short.
"""
import argparse, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import load_transcript, mmss, probe, stem  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("tx"); ap.add_argument("video"); ap.add_argument("out")
ap.add_argument("--phut", type=float, default=20)
a = ap.parse_args()
os.makedirs(a.out, exist_ok=True)
segs = load_transcript(a.tx, stem(a.video))
if not segs:
    sys.exit("Chưa có lời thoại cho " + stem(a.video) + " (chạy transcribe.py trước)")
dur = probe(a.video)[0]
parts, cur, part_end, prev_end = [], [], a.phut * 60, 0.0
for s in segs:
    if s["start"] >= part_end:
        parts.append(cur); cur = []
        while s["start"] >= part_end:
            part_end += a.phut * 60
    gap = s["start"] - prev_end
    if gap >= 2:
        cur.append(f"        -- lặng {gap:.1f}s --")
    cur.append(f"[{mmss(s['start']):>7} | {s['start']:.1f}-{s['end']:.1f}] {s['text']}")
    prev_end = s["end"]
parts.append(cur)
for i, p in enumerate(parts, 1):
    head = f"##### {stem(a.video)} – phần {i}/{len(parts)} (video dài {mmss(dur)})"
    open(os.path.join(a.out, f"loi_{i:02d}.txt"), "w", encoding="utf-8").write(head + "\n" + "\n".join(p) + "\n")
print(f"{len(segs)} câu, video {mmss(dur)} -> {len(parts)} file loi_XX.txt trong {a.out}")
