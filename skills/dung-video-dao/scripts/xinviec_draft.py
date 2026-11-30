"""Style xin việc: intercut two takes (I = interviewer cam 1979, C = candidate cam 1980)."""
import sys, json, glob, re, subprocess, os
sys.path.insert(0, "E:/agentcut-tools/py2")
import pycapcut as cc
from pycapcut import SEC, Timerange, KeyframeProperty as KP

R = "E:/agentcut-tools"; X = f"{R}/xv"
NAME = "Công ty có lương cứng không anh-Dao"
us = lambda s: int(round(s * SEC))
TAKE = {"I": "1979", "C": "1980"}
FACE = {"1979": (0.28, 0.48, 1.8), "1980": (0.52, 0.45, 1.6)}   # face x,y (0-1) and close-up scale
FIX = {"danh": "doanh", "rụt": "giục", "Thích": "Tri", "Nguyệt": "Thức Việt", "cao": "ca", "lượng": "lương"}

# (speaker, take-id, start, end, framing, hold-after, [cutaway (rel_start, take-id, src_start)])
L = [
    ("C", "1980", 1.32, 2.95, "wide", 0, []),
    ("I", "1979", 2.54, 4.00, "close", 0, []),
    ("C", "1980", 5.12, 7.40, "close", 0, []),
    ("I", "1979", 6.26, 8.40, "wide", 0, []),
    ("I", "1979", 19.90, 24.85, "close", 0, [(2.70, "1980", 9.8)]),
    ("C", "1980", 15.82, 17.15, "close", 0, []),
    ("I", "1979", 26.22, 27.95, "close", 0.5, []),
    ("C", "1980", 29.36, 30.75, "close", 0, []),
    ("I", "1979", 31.62, 35.85, "wide", 0, [(1.85, "1980", 46.2)]),
    ("I", "1979", 36.24, 41.20, "wide", 0, [(2.64, "1979", None)]),        # None = same take, close-up
    ("C", "1980", 59.30, 63.25, "close", 0, []),
    ("I", "1979", 46.12, 52.60, "wide", 0, [(3.86, "1979", None)]),
    ("C", "1980", 66.72, 69.00, "close", 0, []),
    ("I", "1979", 53.68, 57.05, "close", 0, []),
    ("I", "1979", 73.66, 76.60, "wide", 0, []),
    ("C", "1980", 74.52, 77.75, "close", 0, []),
    ("I", "1979", 80.72, 81.35, "close", 0, []),
    ("I", "1979", 81.72, 83.00, "wide", 0.5, []),
    ("C", "1980", 83.30, 84.35, "close", 0, []),
    ("I", "1979", 87.54, 89.60, "wide", 0, []),
]

words = {}
for t in ("1979", "1980"):
    d = json.load(open(glob.glob(f"{R}/tx/*_IMG_{t}.json")[0], encoding="utf-8"))
    words[t] = [dict(w, seg=i) for i, s in enumerate(d["segments"]) for w in s["words"]]

def gain(f):
    o = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", f, "-af", "ebur128", "-f", "null", "-"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace").stderr
    I = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", o)[-1]); return 10 ** (max(-12, min(9, -14 - I)) / 20)

for t in ("1979", "1980"):
    if not os.path.exists(f"{X}/{t}.wav"):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{X}/{t}.mp4", "-vn", "-ac", "2", "-ar", "48000", f"{X}/{t}.wav"], check=True)
VOL = {t: gain(f"{X}/{t}.wav") for t in ("1979", "1980")}

def clip(take, framing):
    if framing == "wide": return None
    fx, fy, s = FACE[take]
    return cc.ClipSettings(scale_x=s, scale_y=s, transform_x=-(fx - 0.5) * 2 * s, transform_y=(fy - 0.5) * 2 * s + 0.2)  # face lands ~40% from top

sf = cc.DraftFolder("E:/capcut/CapCut Drafts").create_draft(NAME, 1080, 1920, 30, allow_replace=True)
sf.add_track(cc.TrackType.video, "hinh"); sf.add_track(cc.TrackType.audio, "tieng")
sf.add_track(cc.TrackType.text, "sub")
VM = {t: cc.VideoMaterial(f"{X}/{t}.mp4") for t in ("1979", "1980")}
AM = {t: cc.AudioMaterial(f"{X}/{t}.wav") for t in ("1979", "1980")}
YEL, WHI = (0.95, 0.886, 0.106), (1.0, 1.0, 1.0)
pos = 0.0
subs = []
for spk, take, a, b, framing, hold, cuts in L:
    d = b - a + hold
    # audio of the line (plus room tone for the comic hold)
    sf.add_segment(cc.AudioSegment(AM[take], Timerange(us(pos), us(d)), source_timerange=Timerange(us(a), us(d)),
                                   volume=VOL[take]), "tieng")
    # video: main framing, then any cutaways (reaction shots / switch to close-up)
    marks = [(0.0, take, a, framing)] + [(rel, tk, (a + rel if ss is None else ss), "close")
                                         for rel, tk, ss in cuts] + [(d, None, None, None)]
    for (r0, tk, ss, fr), (r1, *_) in zip(marks, marks[1:]):
        seg = cc.VideoSegment(VM[tk], Timerange(us(pos + r0), us(r1 - r0)),
                              source_timerange=Timerange(us(ss), us(r1 - r0)), volume=0, clip_settings=clip(tk, fr))
        sf.add_segment(seg, "hinh")
    # subtitles: <=7 words per line, timed on the words, colour per speaker
    ws = [dict(w) for w in words[take] if w["s"] >= a - 0.02 and w["e"] <= b + 0.06]
    for w in ws: w["w"] = FIX.get(w["w"].strip(",.?"), w["w"])
    groups = []
    for sid in sorted({w["seg"] for w in ws}):           # one subtitle per spoken sentence
        g = [w for w in ws if w["seg"] == sid]
        cut = [i + 1 for i, w in enumerate(g[:-1]) if re.search(r"[,?!.]$", w["w"])]
        if len(g) > 7 and cut:                           # prefer splitting at punctuation
            parts = [g[:cut[0]], g[cut[0]:]]
        else:
            n = -(-len(g) // 7); k = -(-len(g) // n)     # else even parts of <=7 words
            parts = [g[i:i + k] for i in range(0, len(g), k)]
        if len(g) <= 7 and cut: parts = [g[:cut[0]], g[cut[0]:]] if len(g) > 4 else [g]
        for j, pt in enumerate(parts): pt[0]["first"] = (j == 0)
        groups += parts
    for gi, g in enumerate(groups):
        t0 = pos + max(0, g[0]["s"] - a)
        t1 = pos + (groups[gi + 1][0]["s"] - a if gi + 1 < len(groups) else min(b - a + 0.1, d))
        txt = " ".join(w["w"] for w in g).strip(" ,")
        for x, y in (("chị Tri Thức Việt", "Tri Thức Việt"), ("người sẽ", "người sếp"), ("được làm đây", "được làm ở đây")):
            txt = txt.replace(x, y)
        if g[0].get("first"): txt = txt[0].upper() + txt[1:]
        subs.append((t0, t1, txt, YEL if spk == "I" else WHI))
    pos += d

subs.sort()
for i, (t0, t1, txt, col) in enumerate(subs):
    if i + 1 < len(subs): t1 = min(t1, subs[i + 1][0])
    sf.add_segment(cc.TextSegment(txt, Timerange(us(t0), us(max(0.1, t1 - t0 - 0.02))),
                                  style=cc.TextStyle(size=6.0, color=col, bold=True, align=1),
                                  shadow=cc.TextShadow(alpha=0.5, color=(0, 0, 0)),
                                  clip_settings=cc.ClipSettings(transform_y=-(0.78 * 1920 - 960) / 960)), "sub")
sf.save()
print("ok", NAME, round(pos, 1), "lines", len(L), "subs", len(subs))
for s in subs: print(f"  {s[0]:6.2f} {'V' if s[3] == YEL else 'T'} {s[2]}")
