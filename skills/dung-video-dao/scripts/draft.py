"""Build an editable CapCut draft (cuts + nhay-text + sfx + music) for one clip.
usage: draft.py <id> [size_k]
"""
import sys, os, json, re, subprocess
sys.path.insert(0, "E:/agentcut-tools/py2")
import pycapcut as cc
from pycapcut import SEC, Timerange, KeyframeProperty as KP

vid = sys.argv[1]
SIZE_K = float(sys.argv[2]) if len(sys.argv) > 2 else 0.11   # CapCut size per pixel of line height
R = "E:/agentcut-tools"
DRAFTS = "E:/capcut/CapCut Drafts"
spec = json.load(open(f"{R}/specs/{vid}.json", encoding="utf-8"))
segs = json.load(open(f"{R}/out/{vid}.segs.json"))
cfg = json.load(open(f"{R}/specs/scenes.json", encoding="utf-8"))[vid]
us = lambda s: int(round(s * SEC))
dur = sum(b - a for a, b in segs)

def m(t):
    acc = 0
    for a, b in segs:
        if t < a: return acc
        if t <= b: return acc + t - a
        acc += b - a
    return dur

# voice gain to reach ~-14 LUFS (QC: max +9 dB)
lo, hi = segs[0][0], segs[-1][1]
o = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-ss", str(lo), "-to", str(hi), "-i", spec["src"],
                    "-vn", "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True, encoding="utf-8", errors="replace").stderr
I = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", o)[-1])
gain_db = max(-12, min(9, -14 - I))
vol = 10 ** (gain_db / 20)

name = f"{cfg['title']}"
folder = cc.DraftFolder(DRAFTS)
sf = folder.create_draft(name, 1080, 1920, 30, allow_replace=True)

# ---- video: tight cut pieces on the main track
sf.add_track(cc.TrackType.video, "video")
zooms = [m(l[2]) - 0.05 for sc in cfg["scenes"] for l in sc["lines"] if len(l) > 3 and l[3]]
mat = cc.VideoMaterial(spec["src"])
pos = 0.0
for a, b in segs:
    d = b - a
    seg = cc.VideoSegment(mat, Timerange(us(pos), us(d)), source_timerange=Timerange(us(a), us(d)), volume=vol)
    for z in zooms:  # zoom punch 1.0 -> 1.10 -> 1.0 (nhay-text zoom=true)
        if pos <= z < pos + d - 0.2:
            off = z - pos
            for t, v in ((off, 1.0), (off + 0.15, 1.10), (min(off + 0.65, d - 0.01), 1.10), (min(off + 0.9, d), 1.0)):
                seg.add_keyframe(KP.uniform_scale, us(t), v)
    sf.add_segment(seg, "video")
    pos += d

# ---- rep-comment hook (sample "1 tháng nhận 2 lần lương"): TikTok reply bubble from 0s until the
#      comment has been read, no top text meanwhile; replaces the old first hook scene
com = cfg.get("comment")
sfx = []
if com:
    sf.add_track(cc.TrackType.video, "binh luan", relative_index=1)
    until = m(com["until"])
    bseg = cc.VideoSegment(f"{R}/bubbles/{vid}.png", Timerange(0, us(until)))
    bseg.add_keyframe(KP.uniform_scale, 0, 0.9)
    bseg.add_keyframe(KP.uniform_scale, us(0.12), 1.0)
    sf.add_segment(bseg, "binh luan")
    sfx.append((0.0, False))
    # no top text while the bubble is up: drop scenes that start before the comment is read out
    cfg["scenes"] = [sc for sc in cfg["scenes"] if m(sc["lines"][0][2]) >= until - 0.05]

# ---- text scenes
YEL, WHI = (1.0, 0.824, 0.118), (1.0, 1.0, 1.0)
ST = {  # kind: font, px size, colour, italic, width factor
    "hook":   (cc.FontType.Montserrat, 125, WHI, False, 0.62),
    "head":   (cc.FontType.Anton, 200, YEL, False, 0.50),
    "detail": (cc.FontType.Montserrat, 108, WHI, True, 0.60),
    "line":   (cc.FontType.Montserrat, 108, YEL, True, 0.60),
    "punch":  (cc.FontType.Anton, 205, WHI, False, 0.50),
    "num":    (cc.FontType.Anton, 225, YEL, False, 0.50),
    "note":   (cc.FontType.Montserrat, 92, YEL, True, 0.60),
}
MAIN = {"hook", "head", "punch", "num"}
FACE = {"1898": (int(1920 * 0.04), int(1920 * 0.225))}
TOP = int(1920 * 0.09)
for i in range(5): sf.add_track(cc.TrackType.text, f"chu {i + 1}")
sf.add_track(cc.TrackType.text, "ghi chu")
for i, sc in enumerate(cfg["scenes"]):
    nxt = cfg["scenes"][i + 1]["lines"][0][2] if i + 1 < len(cfg["scenes"]) else None
    end = m(nxt) - 0.07 if nxt is not None else dur
    top, bottom = FACE.get(vid, (TOP, int(1920 * 0.27)))
    need = sum(int(min(ST[l[0]][1], 1000 / (len(l[1]) * ST[l[0]][4])) * 1.08) for l in sc["lines"] if l[0] != "note")
    shrink = min(1.0, (bottom - top) / max(1, need))
    y, row = top, 0
    for ln in sc["lines"]:
        kind, text = ln[0], ln[1]
        t0 = max(0, m(ln[2]) - 0.05)
        font, base, col, ital, k = ST[kind]
        fs = min(base, (420 if kind == "note" else 1000) / (len(text) * k))
        if kind != "note": fs *= shrink
        lh = fs * 1.08
        if kind == "note":
            cx, cy, track = 840, 1920 * 0.30 + lh / 2, "ghi chu"
        else:
            cx, cy, track = 540, y + lh / 2, f"chu {row + 1}"; y += lh; row += 1
        clip = cc.ClipSettings(transform_x=(cx - 540) / 540, transform_y=-(cy - 960) / 960)
        seg = cc.TextSegment(text, Timerange(us(t0), us(max(0.1, end - t0))), font=font,
                             style=cc.TextStyle(size=fs * SIZE_K, color=col, italic=ital, bold=True, align=1),
                             clip_settings=clip,
                             border=cc.TextBorder(color=(0, 0, 0), width=30),
                             shadow=cc.TextShadow(alpha=0.6, color=(0, 0, 0)))
        seg.add_keyframe(KP.uniform_scale, 0, 1.25)          # pop in
        seg.add_keyframe(KP.uniform_scale, us(0.14), 1.0)
        sf.add_segment(seg, track)
        sfx.append((t0, kind in MAIN))

# ---- sfx + music (nhay-text: 11091 main 0.45, pac sub 0.7, music 1107 at 0.06)
for t in ("sfx chu chinh A", "sfx chu chinh B", "sfx pac A", "sfx pac B", "nhac nen"):
    sf.add_track(cc.TrackType.audio, t)
main_m = cc.AudioMaterial(f"{R}/assets/chu-chinh.mp3"); sub_m = cc.AudioMaterial(f"{R}/assets/pac.mp3")
last = {"chu chinh A": -9, "chu chinh B": -9, "pac A": -9, "pac B": -9}
for t0, is_main in sfx:
    matx, base, v = (main_m, "chu chinh", 0.45) if is_main else (sub_m, "pac", 0.7)
    L = min(matx.duration / SEC, dur - t0)
    if L <= 0.05: continue
    tr = f"{base} A" if last[f"{base} A"] <= t0 else f"{base} B"
    if last[tr] > t0: continue
    sf.add_segment(cc.AudioSegment(matx, Timerange(us(t0), us(L)), volume=v), "sfx " + tr)
    last[tr] = t0 + L + 0.01
mus = cc.AudioMaterial(f"{R}/assets/nhac-1107.mp3")
sf.add_segment(cc.AudioSegment(mus, Timerange(0, us(min(dur, mus.duration / SEC))), volume=0.06), "nhac nen")
sf.save()
print("ok", vid, name, round(dur, 1), "gain", round(gain_db, 1), "dB")
