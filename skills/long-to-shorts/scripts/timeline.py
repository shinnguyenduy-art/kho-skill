"""In lời của từng short THEO TIMELINE của short (giây tính từ đầu clip), để lập bảng B-roll và soát.
Dùng sau `build_shorts.py ... --plan` (shorts.json đã được kéo về ranh giới chữ).

usage: python -X utf8 -I timeline.py <shorts.json> <thư_mục_lời_thoại> [--only 01,03] [--json ra.json]
Mỗi short in:
  === 01_ten  (tổng 42.3s, 3 đoạn cắt: nối ở 11.2s, 30.5s)
  [  0.0s] câu nói ... (một dòng cho mỗi câu của Whisper nằm trong đoạn giữ)
--json: ghi {ten: {"dai": giây, "noi": [mốc nối], "cau": [{"t":..,"e":..,"text":..}]}} cho script khác.
"""
import argparse, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import load_json, load_transcript, stem  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("plan"); ap.add_argument("tx")
ap.add_argument("--only"); ap.add_argument("--json")
a = ap.parse_args()
plan = load_json(a.plan)
only = set(a.only.split(",")) if a.only else None
out = {}
for sh in plan["shorts"]:
    if only and not any(sh["ten"].startswith(o) for o in only):
        continue
    pos, joins, sents = 0.0, [], []
    for c in sh["cuts"]:
        f = c.get("file") or plan.get("video")
        d = c["out"] - c["in"]
        for s in load_transcript(a.tx, stem(f)):
            ws = [w for w in s["words"] if w["e"] > c["in"] and w["s"] < c["out"]]
            if not ws:
                continue
            t0 = pos + max(0.0, ws[0]["s"] - c["in"])
            t1 = pos + min(d, ws[-1]["e"] - c["in"])
            sents.append({"t": round(t0, 2), "e": round(t1, 2), "text": " ".join(w["w"].strip() for w in ws)})
        pos += d
        joins.append(round(pos, 2))
    joins = joins[:-1]
    out[sh["ten"]] = {"dai": round(pos, 2), "noi": joins, "cau": sents}
    print(f"\n=== {sh['ten']}" + (f" [hạng {sh['hang']}]" if sh.get("hang") else "") + f"  (tổng {pos:.1f}s, {len(sh['cuts'])} đoạn cắt" + (f": nối ở {', '.join(f'{j:.1f}s' for j in joins)}" if joins else "") + ")")
    for x in sents:
        print(f"[{x['t']:6.1f}s] {x['text']}")
if a.json:
    json.dump(out, open(a.json, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("\nđã ghi", a.json)
