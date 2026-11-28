"""Lập kế hoạch SFX đa dạng cho một bản tin: chọn tiếng theo VAI của từng dòng chữ / cú chuyển, xoay vòng
giữa nhiều file trong kho, đổi cao độ và độ to một chút mỗi lần, rồi cắt-chuẩn hoá từng sự kiện ra wav riêng.

usage: python -X utf8 -I sfx_plan.py <id> [--broll specs/broll_<id>.json] [--seed N]
đọc : E:/agentcut-tools/specs/scenes.json[<id>], out/<id>.segs.json, sfx_bank/bank.json
ghi : E:/agentcut-tools/sfx_bank/render/<id>/ev_XX_<loai>.wav  và  specs/sfxplan_<id>.json
Mốc trong specs/broll_<id>.json là thời gian TRÊN TIMELINE đã cắt: [[vào, dài], ...]
"""
import sys, os, json, random, wave, subprocess, argparse
import numpy as np

ap = argparse.ArgumentParser()
ap.add_argument("vid"); ap.add_argument("--broll", default=None); ap.add_argument("--seed", type=int, default=None)
a = ap.parse_args()
R = "E:/agentcut-tools"; SR = 44100
vid = a.vid
segs = json.load(open(f"{R}/out/{vid}.segs.json"))
cfg = json.load(open(f"{R}/specs/scenes.json", encoding="utf-8"))[vid]
bank = json.load(open(f"{R}/sfx_bank/bank.json", encoding="utf-8"))
broll = json.load(open(a.broll)) if a.broll and os.path.exists(a.broll) else []
broll = [((b["t"], b["len"]) if isinstance(b, dict) else (b[0], b[1])) for b in broll]
rnd = random.Random(a.seed if a.seed is not None else sum(map(ord, vid)))

def m(t):  # thời gian video gốc -> timeline đã cắt (giống draft.py)
    acc = 0.0
    for s, e in segs:
        if t < s: return acc
        if t <= e: return acc + t - s
        acc += e - s
    return acc
dur = sum(e - s for s, e in segs)

# ---- vai -> (loại, độ to, cao độ cho phép (bán cung), dài tối đa s)
ROLE = {
    "hook":   ("whoosh", 0.22, (0, 0), 0.6),
    "head":   ("pop",    0.45, (-1, 2), 0.5),
    "detail": ("pop",    0.30, (2, 3), 0.4),
    "line":   ("pop",    0.30, (3, 4), 0.4),
    "note":   ("pop",    0.25, (4, 5), 0.35),
    "punch":  ("hit",    0.45, (-2, 0), 1.2),
    "num":    ("ding",   0.38, (-2, 2), 1.8),
    "zoom":   ("hit",    0.40, (-3, -1), 1.0),
    "riser":  ("riser",  0.28, (0, 0), 0.9),
    "b_in":   ("whoosh", 0.36, (0, 0), 1.0),
    "b_out":  ("pop",    0.26, (0, 2), 0.35),
    "cut":    ("whoosh", 0.20, (1, 3), 0.7),
}
# vòng xoay không lặp file liền kề
pools = {k: list(v) for k, v in bank.items()}
last_used = {}
def take(kind):
    pool = pools[kind]
    cands = [f for f in pool if f != last_used.get(kind)] or pool
    f = rnd.choice(cands); last_used[kind] = f
    return f

def read(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True).stdout
    return np.frombuffer(raw, np.float32).copy()

def render(role, idx, tail_only=False):
    kind, vol, (p0, p1), maxlen = ROLE[role]
    f = take(kind); x = read(f)
    semis = rnd.uniform(p0, p1) if p1 > p0 else float(p0)
    ratio = 2 ** (semis / 12)
    if abs(ratio - 1) > 1e-3:   # đổi cao độ (kèm đổi tốc độ nhẹ) bằng nội suy
        pos = np.arange(0, len(x) - 1, ratio); x = np.interp(pos, np.arange(len(x)), x).astype(np.float32)
    n = int(maxlen * SR)
    if tail_only:      # riser: lấy đoạn cuối để cú lên đỉnh rơi đúng vào mốc
        x = x[-n:]
    else:
        x = x[:n]
    # cắt khoảng lặng đầu (ngưỡng -45 dB) để mốc rơi đúng vào cú đánh
    thr = np.abs(x).max() * 10 ** (-45 / 20); nz = np.where(np.abs(x) > thr)[0]
    if len(nz) and not tail_only: x = x[nz[0]:]
    fo = int(0.04 * SR); fi = int((0.12 if tail_only else 0.003) * SR)
    if len(x) > fo: x[-fo:] *= np.linspace(1, 0, fo)
    if len(x) > fi: x[:fi] *= np.linspace(0, 1, fi)
    pk = float(np.abs(x).max()) or 1.0
    x = x / pk * 10 ** (-3 / 20)            # chuẩn hoá đỉnh -3 dBFS, độ to đặt ở volume trong draft
    gain_db = rnd.uniform(-1.5, 1.0)         # lệch độ to nhẹ cho đỡ máy móc
    out_dir = f"{R}/sfx_bank/render/{vid}"; os.makedirs(out_dir, exist_ok=True)
    path = f"{out_dir}/ev_{idx:02d}_{role}.wav"
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())
    return dict(file=path, src=os.path.basename(f), semis=round(semis, 1), vol=round(vol * 10 ** (gain_db / 20), 3),
                len=round(len(x) / SR, 2), kind=kind, role=role)

ev = []
def add(t, role, **kw):
    t = max(0.0, min(t, dur - 0.1))
    ev.append(dict(t=round(t, 3), **render(role, len(ev) + 1, **kw)))

# ---- chữ nhảy
for sc in cfg["scenes"]:
    for ln in sc["lines"]:
        kind_, text, src_t = ln[0], ln[1], ln[2]
        zoom = len(ln) > 3 and ln[3]
        t0 = max(0.0, m(src_t) - 0.05)
        if kind_ == "num" and zoom and t0 - 0.9 >= 0.3:
            add(t0 - 0.9, "riser", tail_only=True)       # cú lên đỉnh rơi vào đúng lúc số hiện
        add(t0, kind_ if kind_ in ROLE else "detail")
        if zoom: add(t0, "zoom")                         # cú đánh trầm cùng nhịp zoom
# ---- B-roll vào / ra
for t0, L in broll:
    add(t0 - 0.12, "b_in"); add(t0 + L, "b_out")
# ---- chỗ nối (jump cut): swish nhẹ, bỏ nếu sát một sự kiện khác
pos = 0.0
for s, e in segs[:-1]:
    pos += e - s
    if all(abs(pos - x["t"]) > 0.35 for x in ev): add(pos - 0.15, "cut")
ev.sort(key=lambda x: x["t"])
json.dump(ev, open(f"{R}/specs/sfxplan_{vid}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

by = {}
for x in ev: by.setdefault(x["kind"], []).append(x["src"])
print(f"{len(ev)} sự kiện / {dur:.1f}s ({len(ev)/dur:.1f} sự kiện mỗi giây)")
for k, v in by.items(): print(f"  {k}: {len(v)} lần, {len(set(v))} file khác nhau")
