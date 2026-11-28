"""Real-life story cut: pieces from 1974 (dispute) + 1976 (paying back), full white subs, yellow hook on top."""
import sys, json, glob, re, subprocess, os
sys.path.insert(0, "E:/agentcut-tools/py2")
import pycapcut as cc
from pycapcut import SEC, Timerange, KeyframeProperty as KP

R = "E:/agentcut-tools"; X = f"{R}/story"; os.makedirs(X, exist_ok=True)
NAME = "Trên app 13 nghìn mà xuống đến đây hết 90-Dao"
HOOK = "APP BÁO 13 NGHÌN\nĐẾN NƠI THU 90 NGHÌN?"
SRC = {t: glob.glob(f"E:/tháng 11/19-11/*_IMG_{t}.MOV")[0] for t in ("1974", "1976")}
us = lambda s: int(round(s * SEC))
P = [  # (take, start, end)
    ("1974", 134.75, 136.55), ("1974", 137.65, 139.50),
    ("1974", 217.68, 228.20),
    ("1974", 231.60, 235.75), ("1974", 236.80, 238.35),
    ("1974", 273.60, 277.30), ("1974", 277.75, 283.60),
    ("1974", 296.00, 299.60), ("1974", 299.70, 303.30),
    ("1976", 1.25, 3.32), ("1976", 5.25, 6.20), ("1976", 11.55, 13.75),
    ("1976", 14.55, 22.35), ("1976", 30.45, 34.20), ("1976", 40.25, 43.85),
    ("1976", 44.75, 47.70), ("1976", 48.25, 50.30),
]
FIX = [("trở đến", "chở đến"), ("tài chế", "tài xế"), ("bỗi", "bởi"), ("viên quan", "Viên Quan"),
       ("của bản", "của bạn"), ("tính ăn nữa", "tính nữa"), ("13 .000", "13.000")]

for t, f in SRC.items():   # portrait 1080x1920 copies (sources are rotated 1920x1080)
    if not os.path.exists(f"{X}/{t}.mp4"):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f, "-vf", "scale=1080:1920,fps=30", "-c:v", "libx264",
                        "-crf", "17", "-preset", "fast", "-c:a", "aac", "-b:a", "192k", f"{X}/{t}.mp4"], check=True)

def gain(f):
    o = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", f, "-af", "ebur128", "-f", "null", "-"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace").stderr
    return 10 ** (max(-12, min(9, -14 - float(re.findall(r"I:\s+(-?[\d.]+) LUFS", o)[-1]))) / 20)
VOL = {t: gain(f"{X}/{t}.mp4") for t in SRC}
words = {}
for t in SRC:
    d = json.load(open(glob.glob(f"{R}/tx/*_IMG_{t}.json")[0], encoding="utf-8"))
    words[t] = [dict(w, seg=i) for i, s in enumerate(d["segments"]) for w in s["words"]]

sf = cc.DraftFolder("E:/capcut/CapCut Drafts").create_draft(NAME, 1080, 1920, 30, allow_replace=True)
sf.add_track(cc.TrackType.video, "hinh"); sf.add_track(cc.TrackType.text, "sub"); sf.add_track(cc.TrackType.text, "hook")
VM = {t: cc.VideoMaterial(f"{X}/{t}.mp4") for t in SRC}
pos, subs, flip = 0.0, [], False
for t, a, b in P:
    d = b - a
    # alternate 1.0 / 1.12 framing so jump cuts read as a new angle
    cs = cc.ClipSettings(scale_x=1.12, scale_y=1.12, transform_y=0.06) if flip else None
    sf.add_segment(cc.VideoSegment(VM[t], Timerange(us(pos), us(d)), source_timerange=Timerange(us(a), us(d)),
                                   volume=VOL[t], clip_settings=cs), "hinh")
    flip = not flip
    ws = [dict(w) for w in words[t] if w["s"] >= a - 0.05 and w["e"] <= b + 0.1 and w["s"] < b - 0.08]
    WF = {"chế": "xế", "viên": "Viên", "quan": "Quan", "bản": "bạn", "trở": "chở", "bỗi": "bởi", "13": "13", ".000": ".000"}
    for j, w in enumerate(ws):
        w["w"] = WF.get(w["w"], w["w"])
    ws = [w for j, w in enumerate(ws) if not (w["w"] == "ăn" and j and ws[j - 1]["w"] == "tính")]
    for sid in sorted({w["seg"] for w in ws}):
        g = [w for w in ws if w["seg"] == sid]
        n = -(-len(g) // 7); k = -(-len(g) // n)
        for i in range(0, len(g), k):
            c = g[i:i + k]
            txt = " ".join(w["w"] for w in c).strip(" ,")
            for x, y in FIX: txt = txt.replace(x, y)
            if i == 0: txt = txt[0].upper() + txt[1:]
            subs.append([pos + max(0, c[0]["s"] - a), txt])
    subs.append([pos + d, None])
    pos += d
subs.sort(key=lambda s: s[0])
for i, (t0, txt) in enumerate(subs):
    if txt is None: continue
    t1 = subs[i + 1][0] if i + 1 < len(subs) else pos
    if t1 - t0 < 0.15: continue
    sf.add_segment(cc.TextSegment(txt, Timerange(us(t0), us(t1 - t0 - 0.02)),
                                  style=cc.TextStyle(size=6.5, color=(1, 1, 1), bold=True, align=1,
                                                     auto_wrapping=True, max_line_width=0.8),
                                  border=cc.TextBorder(color=(0, 0, 0), width=25),
                                  clip_settings=cc.ClipSettings(transform_y=-(0.78 * 1920 - 960) / 960)), "sub")
hk = cc.TextSegment(HOOK, Timerange(0, us(P[1][2] - P[0][1] + (P[0][2] - P[0][1]) * 0 + 0.3)), font=cc.FontType.Anton,
                    style=cc.TextStyle(size=13, color=(1.0, 0.824, 0.118), bold=True, align=1),
                    border=cc.TextBorder(color=(0, 0, 0), width=35),
                    clip_settings=cc.ClipSettings(transform_y=(960 - 0.16 * 1920) / 960))
hk.add_keyframe(KP.uniform_scale, 0, 1.25); hk.add_keyframe(KP.uniform_scale, us(0.15), 1.0)
sf.add_segment(hk, "hook")
sf.save()
print("ok", NAME, round(pos, 1), "pieces", len(P), "subs", sum(1 for s in subs if s[1]))
for t0, txt in subs:
    if txt: print(f"  {t0:6.2f} {txt}")
