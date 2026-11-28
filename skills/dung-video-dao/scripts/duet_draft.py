"""Style duet: selfie main + PiP overlay (bottom-left) + yellow '*hook???' caption."""
import sys, json, re, subprocess
sys.path.insert(0, "E:/agentcut-tools/py2")
import pycapcut as cc
from pycapcut import SEC, Timerange, KeyframeProperty as KP

R = "E:/agentcut-tools"
NAME = "Mọi người dễ dàng tin tưởng một người mới quen-Dao"
MAIN, OVL = f"{R}/duet/main.mp4", f"{R}/duet/overlay.mp4"
HOOK = "*Mất gần 7 triệu vì cho mượn điện thoại???"
us = lambda s: int(round(s * SEC))
segs = json.load(open(f"{R}/out/1971.segs.json"))
segs[0][0] = 0.55                                   # drop leading silence
LISTEN = segs[1]                                    # main is silent here -> overlay audio plays
OVL_TALK = (0.42, 0.42 + (LISTEN[1] - LISTEN[0]))   # overlay's story, same length as the block

def gain(f):
    o = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", f, "-af", "ebur128", "-f", "null", "-"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace").stderr
    return 10 ** (max(-12, min(9, -14 - float(re.findall(r"I:\s+(-?[\d.]+) LUFS", o)[-1]))) / 20)
gm, go = gain(MAIN), gain(OVL)

sf = cc.DraftFolder("E:/capcut/CapCut Drafts").create_draft(NAME, 1080, 1920, 30)
sf.add_track(cc.TrackType.video, "chinh")
sf.add_track(cc.TrackType.video, "duet", relative_index=1)
sf.add_track(cc.TrackType.text, "hook")
vm, vo = cc.VideoMaterial(MAIN), cc.VideoMaterial(OVL)

pos, t_listen = 0.0, None
for a, b in segs:
    d = b - a
    listening = (a, b) == tuple(LISTEN)
    if listening: t_listen = pos
    sf.add_segment(cc.VideoSegment(vm, Timerange(us(pos), us(d)), source_timerange=Timerange(us(a), us(d)),
                                   volume=0 if listening else gm), "chinh")
    pos += d
total = pos

# PiP: ~37% size, bottom-left, square corners
S = 0.37
pip = lambda: cc.ClipSettings(scale_x=S, scale_y=S, transform_x=(224 - 540) / 540, transform_y=-(1525 - 960) / 960)
PIP_END = t_listen + (LISTEN[1] - LISTEN[0]) + 12.0   # keep the inset ~12 s into the commentary
plan = [  # (timeline start, timeline end, overlay source start, with audio)
    (0.0, t_listen, 30.3, False),                                   # hook: boss talking, muted
    (t_listen, t_listen + (LISTEN[1] - LISTEN[0]), OVL_TALK[0], True),  # the story, with its sound
    (t_listen + (LISTEN[1] - LISTEN[0]), PIP_END, OVL_TALK[1], False),  # keeps talking, muted
]
for a, b, ss, snd in plan:
    seg = cc.VideoSegment(vo, Timerange(us(a), us(b - a)), source_timerange=Timerange(us(ss), us(b - a)),
                          volume=go if snd else 0, clip_settings=pip())
    if a == 0.0:
        seg.add_keyframe(KP.alpha, 0, 0.0); seg.add_keyframe(KP.alpha, us(0.2), 1.0)
    sf.add_segment(seg, "duet")

# yellow hook caption to the right of the inset, chest height
sf.add_segment(cc.TextSegment(HOOK, Timerange(0, us(t_listen + 2.5)), font=cc.FontType.Nunito,
                              style=cc.TextStyle(size=7.0, color=(0.96, 0.90, 0.16), bold=True, align=1,
                                                 auto_wrapping=True, max_line_width=0.55),
                              border=cc.TextBorder(color=(0.1, 0.1, 0.1), width=18),
                              clip_settings=cc.ClipSettings(transform_x=(760 - 540) / 540,
                                                            transform_y=-(0.73 * 1920 - 960) / 960)), "hook")
sf.save()
print("ok", NAME, round(total, 1), "listen at", round(t_listen, 2), "pip until", round(PIP_END, 1),
      "gain main/ovl", round(gm, 2), round(go, 2))
