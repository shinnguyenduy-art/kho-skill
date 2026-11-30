"""Chuẩn hoá danh sách cắt theo lời thoại: kéo điểm vào/ra về đúng ranh giới chữ, không cắt giữa chữ,
đánh số id, in lời từng đoạn + tổng độ dài. Ghi đè file cut.
Chạy: python -I snap_cuts.py <cut.json> <thư_mục_lời_thoại> [--no-snap]
cut.json = [{phan, doan, file, in, out, broll?, vol?, clip?, offset?, cx?}]
 - Đoạn có lời: in/out được kéo về sát chữ đầu/cuối (đệm 0.15 s trước, 0.2 s sau, không lấn chữ bên cạnh).
 - broll=true: giữ nguyên in/out (cảnh không lời, thường vol 0.3–0.6).
Cảnh báo <<< nếu còn chữ bị cắt dở.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import clip_of, load_json, mmss, save_json, words  # noqa: E402

cut_p, tx = sys.argv[1], sys.argv[2]
snap = "--no-snap" not in sys.argv
cuts = load_json(cut_p)
cache, tot = {}, 0.0
for i, c in enumerate(cuts, 1):
    c["id"] = i
    if not c.get("broll"):
        ws = cache.setdefault(clip_of(c), words(tx, clip_of(c)))
        inside = [w for w in ws if w["e"] > c["in"] and w["s"] < c["out"]]
        if snap and inside:
            pre = [w for w in ws if w["e"] <= inside[0]["s"]]
            nxt = [w for w in ws if w["s"] >= inside[-1]["e"]]
            c["in"] = round(max(inside[0]["s"] - 0.15, (pre[-1]["e"] + 0.03) if pre else 0.0), 2)
            c["out"] = round(min(inside[-1]["e"] + 0.2, (nxt[0]["s"] - 0.03) if nxt else 1e9), 2)
        bad = [w["w"] for w in ws if (w["s"] < c["in"] < w["e"] - 0.05) or (w["s"] + 0.05 < c["out"] < w["e"])]
        txt = " ".join(w["w"] for w in inside) + (f"   <<< CẮT GIỮA CHỮ {bad}" if bad else "")
    else:
        txt = "(cảnh)"
    d = c["out"] - c["in"]
    print(f"{i:>3} {mmss(tot):>7} {c.get('phan', ''):<10.10} {clip_of(c)[-8:]:>8} {c['in']:8.2f}-{c['out']:8.2f} {d:5.1f}s | {txt[:170]}")
    tot += d
save_json(cuts, cut_p)
print("TỔNG", mmss(tot), f"({tot:.1f}s)")
