"""Dung project CapCut cho video cam nang: hinh B-roll + chu + nhac (+ giong doc neu co).
Khong dung draft.py cua dung-video-dao (draft do danh cho video nguoi noi). Chi dung pycapcut.

usage: python -X utf8 -I cam_nang_draft.py <spec.json>      (REPLACE=1 de ghi de project TEST do em tu tao)
spec.json:
{"ten": "TEST cam nang giay to-Dao", "co_vo": false, "vo": null,
 "nhac": {"file": "<ma bai hoac duong dan>", "volume": 0.25, "bat_dau_s": 0, "fade_ra_s": 1.5},
 "y": [{"t": 0.0, "len": 2.6, "vai": "hook", "chu": "Di KCN can mang gi?", "clip": null},
       {"t": 2.6, "len": 3.0, "vai": "muc",  "chu": "GIAY TO", "clip": "E:/agentcut-tools/broll_cut/x.mp4"}]}
- t, len: giay tren timeline. clip: mp4 doc 1080x1920 da chuan hoa (ghep-broll/scripts/prep_broll.py) hoac null (nen tron).
- vai: hook | muc | y | num | punch | chot   (kieu chu rut tu nhay-text: Anton vang cho muc/num, Montserrat trang cho y/hook/chot)
Chay xong van phai: fixmeta.py "<ten project>", roi qc-ban-tin/scripts/peak_fix.py neu co giong doc.
"""
import sys, os, json, re, subprocess, glob
sys.path.insert(0, "E:/agentcut-tools/py2")
import pycapcut as cc
from pycapcut import SEC, Timerange, KeyframeProperty as KP

R = "E:/agentcut-tools"
DRAFTS = "E:/capcut/CapCut Drafts"
CACHE = os.path.join(os.environ.get("LOCALAPPDATA", ""), "CapCut", "User Data", "Cache", "music")
spec = json.load(open(sys.argv[1], encoding="utf-8-sig"))   # chap nhan ca file co BOM (PowerShell 5.1 hay them BOM)
us = lambda s: int(round(s * SEC))
name = spec["ten"]
ys = sorted(spec["y"], key=lambda y: y["t"])
dur = max(y["t"] + y["len"] for y in ys)

# ---- rao an toan: khong de len project co san, khong cham project dang mo
d = f"{DRAFTS}/{name}"
if os.path.exists(d + "/.locked"):
    sys.exit(f"DUNG: project '{name}' dang mo trong CapCut (.locked). Dung ten khac hoac nho anh ve trang chu.")
if os.path.isdir(d) and os.environ.get("REPLACE") != "1":
    sys.exit(f"DUNG: da co project '{name}'. Doi ten, hoac chi dat REPLACE=1 khi chac la project TEST em tu tao.")
for y in ys:
    if y.get("clip") and not os.path.exists(y["clip"]):
        sys.exit("DUNG: khong thay clip " + y["clip"])

# ---- nen tron cho cac y khong co hinh (tao mot lan)
bg = f"{R}/bg/cam_nang_nen.png"
if not os.path.exists(bg):
    from PIL import Image
    os.makedirs(os.path.dirname(bg), exist_ok=True)
    w, h = 1080, 1920
    im = Image.new("RGB", (w, h))
    px = im.load()
    for yy in range(h):
        k = yy / h
        c = (int(14 + 10 * k), int(32 + 22 * k), int(52 + 30 * k))
        for xx in range(w):
            px[xx, yy] = c
    im.save(bg)

def lufs(path):
    o = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-vn", "-af", "ebur128", "-f", "null", "-"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace").stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", o)[-1])

folder = cc.DraftFolder(DRAFTS)
sf = folder.create_draft(name, 1080, 1920, 30, allow_replace=(os.environ.get("REPLACE") == "1"))

# ---- hinh: nen tron suot video, B-roll de len tren
sf.add_track(cc.TrackType.video, "nen")
sf.add_segment(cc.VideoSegment(bg, Timerange(0, us(dur))), "nen")
sf.add_track(cc.TrackType.video, "b-roll", relative_index=1)
for y in ys:
    if y.get("clip"):
        m = cc.VideoMaterial(y["clip"])
        L = min(y["len"], m.duration / SEC)
        sf.add_segment(cc.VideoSegment(m, Timerange(us(y["t"]), us(L)), source_timerange=Timerange(0, us(L)), volume=0.0), "b-roll")

# ---- chu
YEL, WHI = (1.0, 0.824, 0.118), (1.0, 1.0, 1.0)
ST = {  # vai: font, co chu px, mau, nghieng, he so rong
    "hook":  (cc.FontType.Montserrat, 125, WHI, False, 0.62),
    "muc":   (cc.FontType.Anton, 200, YEL, False, 0.50),
    "y":     (cc.FontType.Montserrat, 108, WHI, True, 0.60),
    "num":   (cc.FontType.Anton, 225, YEL, False, 0.50),
    "punch": (cc.FontType.Anton, 205, WHI, False, 0.50),
    "chot":  (cc.FontType.Montserrat, 125, WHI, False, 0.62),
}
SIZE_K = 0.11
sf.add_track(cc.TrackType.text, "chu")
for y in ys:
    if not y.get("chu"):
        continue
    font, base, col, ital, k = ST[y["vai"]]
    fs = min(base, 1000 / (len(y["chu"]) * k))
    cy = 1920 * (0.72 if y.get("clip") else 0.45)   # co hinh: chu o ba duoi, khong che canh; khong hinh: giua man
    clip = cc.ClipSettings(transform_x=0.0, transform_y=-(cy - 960) / 960)
    t0 = max(0.0, y["t"] - 0.03)
    seg = cc.TextSegment(y["chu"], Timerange(us(t0), us(max(0.1, y["t"] + y["len"] - t0 - 0.05))), font=font,
                         style=cc.TextStyle(size=fs * SIZE_K, color=col, italic=ital, bold=True, align=1),
                         clip_settings=clip, border=cc.TextBorder(color=(0, 0, 0), width=30),
                         shadow=cc.TextShadow(alpha=0.6, color=(0, 0, 0)))
    seg.add_keyframe(KP.uniform_scale, 0, 1.25)
    seg.add_keyframe(KP.uniform_scale, us(0.14), 1.0)
    sf.add_segment(seg, "chu")

# ---- giong doc (neu co): dua ve -14 LUFS
if spec.get("co_vo") and spec.get("vo"):
    gain = max(-12, min(9, -14 - lufs(spec["vo"])))
    vm = cc.AudioMaterial(spec["vo"])
    sf.add_track(cc.TrackType.audio, "giong doc")
    sf.add_segment(cc.AudioSegment(vm, Timerange(0, us(min(dur, vm.duration / SEC))), volume=10 ** (gain / 20)), "giong doc")
    print("giong doc gain", round(gain, 1), "dB")

# ---- nhac nen: khong lap, co fade ra
nh = spec.get("nhac")
if nh:
    f = nh["file"] if os.path.isabs(nh["file"]) else os.path.join(CACHE, nh["file"])
    if not os.path.exists(f):
        g = glob.glob(os.path.join(CACHE, nh["file"] + "*"))
        f = g[0] if g else f
    mm = cc.AudioMaterial(f)
    b0 = float(nh.get("bat_dau_s", 0))
    if mm.duration / SEC < b0 + dur:
        sys.exit(f"DUNG: bai nhac chi dai {mm.duration / SEC:.1f}s, can {b0 + dur:.1f}s (khong lap nhac).")
    sf.add_track(cc.TrackType.audio, "nhac nen")
    ms = cc.AudioSegment(mm, Timerange(0, us(dur)), source_timerange=Timerange(us(b0), us(dur)), volume=float(nh["volume"]))
    ms.add_fade(us(0.5), us(float(nh.get("fade_ra_s", 1.5))))
    sf.add_segment(ms, "nhac nen")

sf.save()
print("ok", name, "dai", round(dur, 1), "s,", len(ys), "y,", sum(1 for y in ys if y.get("clip")), "canh B-roll")
