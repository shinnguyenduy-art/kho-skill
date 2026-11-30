"""Sáng tạo: street pickup (1984/1989/1985) -> one-angle job interview (1982), style xin việc subs."""
import sys, json, glob, re, subprocess
sys.path.insert(0, "E:/agentcut-tools/py2")
import pycapcut as cc
from pycapcut import SEC, Timerange, KeyframeProperty as KP

R = "E:/agentcut-tools"; X = f"{R}/story2"
MODE = sys.argv[1]   # "interview" (1982 only) or "street" (1984/1985/1989)
NAME = {"interview": "Chồng ghen không cho làm công ty có sếp đẹp trai-Dao",
        "street": "Các anh có biết đường đến Tri Thức Việt-Dao"}[MODE]
HOOK = {"interview": "CHỒNG GHEN\nKHÔNG CHO LÀM CHỖ\nCÓ SẾP ĐẸP TRAI???",
        "street": "ĐI XIN VIỆC\nMÀ KHÔNG BIẾT ĐƯỜNG?"}[MODE]
HOOK_LEN = {"interview": 4.85, "street": 4.0}[MODE]
us = lambda s: int(round(s * SEC))
FACE = {"1982I": (0.41, 0.53, 1.8), "1982C": (0.78, 0.50, 1.5)}
# (speaker I/C/None, take, start, end, framing, hold, subtitle text or None)
L = [
    (None, "1984", 3.6, 7.0, "wide", 0, None),
    (None, "1984", 7.0, 9.6, "wide", 0, None),
    ("I", "1989", 3.55, 5.40, "wide", 0, "Ê! Đứng lại!"),
    (None, "1984", 9.6, 10.15, "wide", 0, None),
    ("C", "1985", 0.95, 2.75, "wide", 0.3, "Các anh có biết đường đến Tri Thức Việt?"),
    (None, "1984", 11.9, 13.9, "wide", 0, None),
    ("C", "1982", 2.0, 4.45, "wide", 0, "Anh ơi, chồng em ghen quá"),
    ("C", "1982", 4.45, 6.85, "1982C", 0, "không cho em làm công ty nào mà có ông sếp đẹp trai"),
    ("C", "1982", 8.9, 12.05, "wide", 0, "Thế nên hôm nay anh ấy quyết định cho em vào đây làm việc"),
    (None, "1982", 12.05, 13.3, "1982I", 0, None),
    ("C", "1982", 15.9, 17.5, "wide", 0, "Em nói thế anh có hiểu không?"),
    ("I", "1982", 18.1, 19.45, "1982I", 0.5, "Ừ, cũng sơ sơ"),
    ("C", "1982", 22.0, 23.8, "wide", 0, "Thế lương bên này thế nào anh nhỉ?"),
    ("I", "1982", 24.3, 29.25, "1982I", 0, "Thử việc 5 triệu, chưa tính tăng ca, phụ cấp, KPI nhé"),
    ("I", "1982", 29.25, 31.5, "wide", 0, "Làm được thì làm, mang hồ sơ đây phỏng vấn"),
    ("C", "1982", 31.8, 32.85, "1982C", 0, "Thấp thế à?"),
    ("I", "1982", 32.9, 37.0, "1982I", 0, "Thấp gì mà thấp! Cả KPI, tăng ca tháng cũng 15-20 triệu"),
    ("I", "1982", 37.0, 41.3, "wide", 0, "Mùa cao điểm 20-30 triệu là chuyện bình thường"),
    ("I", "1982", 41.3, 43.4, "1982I", 0.3, "Làm sales nó thế. Làm được thì làm nhé"),
]

def gain(f):
    o = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", f, "-af", "ebur128", "-f", "null", "-"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace").stderr
    return 10 ** (max(-12, min(9, -14 - float(re.findall(r"I:\s+(-?[\d.]+) LUFS", o)[-1]))) / 20)
L = [x for x in L if (x[1] == '1982') == (MODE == 'interview')]
TAKES = sorted({x[1] for x in L})
VOL = {t: gain(f"{X}/{t}.mp4") for t in TAKES}

def clip(fr):
    if fr == "wide": return None
    fx, fy, s = FACE[fr]
    lim = s - 1
    tx = max(-lim, min(lim, -(fx - 0.5) * 2 * s)); ty = max(-lim, min(lim, (fy - 0.5) * 2 * s + 0.2))
    return cc.ClipSettings(scale_x=s, scale_y=s, transform_x=tx, transform_y=ty)

sf = cc.DraftFolder("E:/capcut/CapCut Drafts").create_draft(NAME, 1080, 1920, 30, allow_replace=True)
sf.add_track(cc.TrackType.video, "hinh"); sf.add_track(cc.TrackType.text, "sub"); sf.add_track(cc.TrackType.text, "hook")
VM = {t: cc.VideoMaterial(f"{X}/{t}.mp4") for t in TAKES}
YEL, WHI = (0.95, 0.886, 0.106), (1.0, 1.0, 1.0)
pos, street_end = 0.0, 0.0
for spk, t, a, b, fr, hold, txt in L:
    d = b - a + hold
    sf.add_segment(cc.VideoSegment(VM[t], Timerange(us(pos), us(d)), source_timerange=Timerange(us(a), us(d)),
                                   volume=VOL[t], clip_settings=clip(fr)), "hinh")
    if txt:
        sf.add_segment(cc.TextSegment(txt, Timerange(us(pos + 0.05), us(b - a - 0.08)),
                                      style=cc.TextStyle(size=6.2, color=YEL if spk == "I" else WHI, bold=True, align=1,
                                                         auto_wrapping=True, max_line_width=0.8),
                                      shadow=cc.TextShadow(alpha=0.6, color=(0, 0, 0)),
                                      border=cc.TextBorder(color=(0, 0, 0), width=15),
                                      clip_settings=cc.ClipSettings(transform_y=-(0.78 * 1920 - 960) / 960)), "sub")
    pos += d
    if t != "1982": street_end = pos
hk = cc.TextSegment(HOOK, Timerange(0, us(HOOK_LEN)), font=cc.FontType.Anton,
                    style=cc.TextStyle(size=11, color=(1.0, 0.824, 0.118), bold=True, align=1),
                    border=cc.TextBorder(color=(0, 0, 0), width=35),
                    clip_settings=cc.ClipSettings(transform_y=(960 - 0.17 * 1920) / 960))
hk.add_keyframe(KP.uniform_scale, 0, 1.25); hk.add_keyframe(KP.uniform_scale, us(0.15), 1.0)
sf.add_segment(hk, "hook")
sf.save()
print("ok", NAME, round(pos, 1), "pieces", len(L))
