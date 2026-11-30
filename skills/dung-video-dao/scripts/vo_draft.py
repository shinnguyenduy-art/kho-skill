"""Voiceover storytelling draft in the 'Hở tý là mất KCN' layout."""
import sys, json, re, subprocess
sys.path.insert(0, "E:/agentcut-tools/py2")
import pycapcut as cc
from pycapcut import SEC, Timerange, KeyframeProperty as KP

R = "E:/agentcut-tools/vo"
NAME = "Những món đồ dễ mất nhất khu công nghiệp phần 2-Dao"
us = lambda s: int(round(s * SEC))
vo = json.load(open(f"{R}/vo1.json", encoding="utf-8"))
VO = f"{R}/vo1.mp3"
DUR = vo["duration"]

# ---- caption chunks: split each VO sentence at , . ? and keep <= 9 words
FIX = {"truyền": "chuyền"}
chunks = []
for s in vo["segments"]:
    ws = [dict(w, w=FIX.get(w["w"].strip(",."), w["w"])) for w in s["words"]]
    groups, cur = [], []
    for i, w in enumerate(ws):            # split a sentence at its commas / full stops
        cur.append(w)
        if re.search(r"[,.?!]$", w["w"]) or i == len(ws) - 1:
            groups.append(cur); cur = []
    merged = []
    for g in groups:                       # glue tiny pieces (<3 words) onto the previous one
        if merged and (len(g) < 3 or len(merged[-1]) < 3) and len(merged[-1]) + len(g) <= 9:
            merged[-1] += g
        else:
            merged.append(g)
    for g in merged:                       # long pieces -> halves
        while len(g) > 9:
            k = (len(g) + 1) // 2; chunks.append(g[:k]); g = g[k:]
        chunks.append(g)
caps = []
for i, c in enumerate(chunks):
    t0 = c[0]["s"]; t1 = chunks[i + 1][0]["s"] if i + 1 < len(chunks) else DUR
    txt = " ".join(w["w"] for w in c).strip(" ,.").upper()
    caps.append((t0, t1, txt))
caps[0] = (0.0, caps[0][1], caps[0][2])

# ---- visuals (VO time ranges)
V = [  # (start, end, asset, source_start)
    (0.00, 2.22, f"{R}/cards/IMG_1870.mp4", 14.5),
    (2.22, 18.32, f"{R}/cards/but.png", None),
    (18.32, 37.20, f"{R}/cards/bangdinh.png", None),
    (37.20, 45.04, f"{R}/cards/IMG_1870.mp4", 0.5),
    (45.04, 53.38, f"{R}/cards/IMG_1871.mp4", 0.0),
    (53.38, 59.32, f"{R}/cards/IMG_1870.mp4", 8.5),
    (59.32, 64.70, f"{R}/cards/IMG_1871.mp4", 8.34),
    (64.70, DUR, f"{R}/cards/IMG_1871.mp4", 13.70),
]
sent_starts = [s["start"] for s in vo["segments"]]

o = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", VO, "-af", "ebur128", "-f", "null", "-"],
                   capture_output=True, text=True, encoding="utf-8", errors="replace").stderr
I = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", o)[-1])
vol = 10 ** (max(-12, min(9, -14 - I)) / 20)

sf = cc.DraftFolder("E:/capcut/CapCut Drafts").create_draft(NAME, 1080, 1920, 30, allow_replace=True)
sf.add_track(cc.TrackType.video, "hinh")
mats = {}
for a, b, f, ss in V:
    mat = mats.setdefault(f, cc.VideoMaterial(f))
    d = b - a
    if ss is None:
        seg = cc.VideoSegment(mat, Timerange(us(a), us(d)))
        # pop on every new sentence while the product image is up + slow push-in
        for st in sent_starts:
            if a - 0.01 <= st < b - 0.3:
                seg.add_keyframe(KP.uniform_scale, us(st - a), 1.12)
                seg.add_keyframe(KP.uniform_scale, us(st - a + 0.15), 1.0)
    else:
        d = min(d, mat.duration / SEC - ss - 0.02)
        seg = cc.VideoSegment(mat, Timerange(us(a), us(d)), source_timerange=Timerange(us(ss), us(d)), volume=0)
    sf.add_segment(seg, "hinh")

sf.add_track(cc.TrackType.text, "chu")
for t0, t1, txt in caps:
    seg = cc.TextSegment(txt, Timerange(us(t0), us(max(0.2, t1 - t0 - 0.02))), font=cc.FontType.Anton,
                         style=cc.TextStyle(size=7.0, color=(0.05, 0.05, 0.05), bold=True, align=1,
                                            auto_wrapping=True, max_line_width=0.78),
                         clip_settings=cc.ClipSettings(transform_y=-(345 - 960) / 960))
    sf.add_segment(seg, "chu")

sf.add_track(cc.TrackType.audio, "giong doc")
vm = cc.AudioMaterial(VO)
sf.add_segment(cc.AudioSegment(vm, Timerange(0, vm.duration), volume=vol), "giong doc")
sf.save()
print("ok", NAME, round(DUR, 1), "captions", len(caps), "vol", round(vol, 2))
for c in caps: print(f"  {c[0]:6.2f} {c[2]}")
