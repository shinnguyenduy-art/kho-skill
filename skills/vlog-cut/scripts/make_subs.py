"""Phụ đề theo timeline bản dựng (từ lời thoại Whisper), ra <tên>.json (cho CapCut) và <tên>.srt.
Chạy: python -I make_subs.py <cut.json> <thư_mục_lời_thoại> <tên_ra_không_đuôi> [--fix fix.json] [--words 7]
fix.json = [["chữ sai", "chữ đúng"], ...] (sửa tên riêng Whisper nghe nhầm; chuỗi rỗng = xoá cụm).
Mỗi dòng tối đa N chữ, ngắt ở dấu câu; bỏ dòng < 0.25 s.
"""
import argparse, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import clip_of, load_json, load_transcript, save_json  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("cut"); ap.add_argument("tx"); ap.add_argument("out")
ap.add_argument("--fix"); ap.add_argument("--words", type=int, default=7)
a = ap.parse_args()
FIX = load_json(a.fix) if a.fix else []


def fx(t):
    for x, y in FIX:
        t = t.replace(x, y)
    return " ".join(t.split()).strip(" ,")


cuts = load_json(a.cut)
subs, pos = [], 0.0
for c in cuts:
    if not c.get("broll"):
        for s in load_transcript(a.tx, clip_of(c)):
            ws = [w for w in s["words"] if w["s"] >= c["in"] - 0.1 and w["e"] <= c["out"] + 0.15]
            line = []

            def flush():
                if not line:
                    return
                t = fx(" ".join(w["w"] for w in line))
                if t:
                    st = pos + max(0, line[0]["s"] - c["in"])
                    en = pos + min(c["out"] - c["in"], line[-1]["e"] - c["in"] + 0.2)
                    subs.append({"start": round(st, 2), "end": round(max(en, st + 0.7), 2), "text": t})
                line.clear()
            for w in ws:
                line.append(w)
                if len(line) >= a.words or w["w"][-1:] in "?.!,":
                    flush()
            flush()
    pos += c["out"] - c["in"]
subs.sort(key=lambda s: s["start"])
for i in range(len(subs) - 1):
    subs[i]["end"] = round(min(subs[i]["end"], subs[i + 1]["start"] - 0.02), 2)
subs = [s for s in subs if s["end"] - s["start"] > 0.25]
save_json(subs, a.out + ".json")
f = lambda t: "%02d:%02d:%02d,%03d" % (t // 3600, t % 3600 // 60, int(t % 60), round((t % 1) * 1000) % 1000)
open(a.out + ".srt", "w", encoding="utf-8").write(
    "".join(f"{i + 1}\n{f(s['start'])} --> {f(s['end'])}\n{s['text']}\n\n" for i, s in enumerate(subs)))
print(len(subs), "dòng ->", a.out + ".srt")
