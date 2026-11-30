"""Tạo project CapCut từ cut.json (dùng thẳng file gốc) + phụ đề.
Chạy: python capcut_draft.py <cut.json> "<Tên project>" [--subs phu-de.json] [--size 1920x1080] [--vertical]
      [--sub-y 0.85] [--sub-size 6]
 - Cần bộ AGENT CUT trên máy: E:/agentcut-tools/py2 (pycapcut) và scripts/fixmeta.py (để CapCut 9.x nhận project).
 - KHÔNG ghi đè project đã có (CapCut có thể đang mở nó): tên trùng -> báo lỗi, đặt tên khác.
 - --vertical: nguồn ngang trên khung dọc, phóng kín chiều cao, dời ngang theo 'cx' (face_center.py).
 - Sau khi tạo: anh tắt rồi mở lại CapCut mới thấy project.
"""
import argparse, os, subprocess, sys
TOOLS = os.environ.get("AGENTCUT_TOOLS", "E:/agentcut-tools")
DRAFTS = os.environ.get("CAPCUT_DRAFTS", "E:/capcut/CapCut Drafts")
sys.path.insert(0, os.path.join(TOOLS, "py2"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import load_json  # noqa: E402
import pycapcut as cc  # noqa: E402
from pycapcut import SEC, Timerange  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("cut"); ap.add_argument("name"); ap.add_argument("--subs")
ap.add_argument("--size", default="1920x1080"); ap.add_argument("--vertical", action="store_true")
ap.add_argument("--sub-y", type=float); ap.add_argument("--sub-size", type=float)
a = ap.parse_args()
W, H = map(int, a.size.split("x"))
dest = os.path.join(DRAFTS, a.name)
if os.path.exists(dest):
    sys.exit(f"Đã có project '{a.name}' (có thể đang mở trong CapCut). Đặt tên khác, KHÔNG xoá project cũ.")
sub_y = a.sub_y if a.sub_y is not None else (0.72 if H > W else 0.88)
sub_size = a.sub_size if a.sub_size is not None else (6.5 if H > W else 5.5)
us = lambda s: int(round(s * SEC))

sf = cc.DraftFolder(DRAFTS).create_draft(a.name, W, H, 30, allow_replace=False)
sf.add_track(cc.TrackType.video, "video")
mats, pos = {}, 0.0
for c in load_json(a.cut):
    mat = mats.setdefault(c["file"], cc.VideoMaterial(c["file"]))
    d = round(c["out"] - c["in"], 3)
    extra = {}
    if a.vertical:
        s = 1920 / (1080 * 1080 / 1920)
        extra["clip_settings"] = cc.ClipSettings(scale_x=s, scale_y=s,
                                                 transform_x=-((c.get("cx", 960) - 960) / 1920 * 1080 * s) / 540)
    sf.add_segment(cc.VideoSegment(mat, Timerange(us(pos), us(d)), **extra,
                                   source_timerange=Timerange(us(c["in"] - c.get("offset", 0)), us(d)),
                                   volume=c.get("vol", 1.0)), "video")
    pos += d
if a.subs:
    subs = load_json(a.subs)
    sf.add_track(cc.TrackType.text, "phu de")
    clip = cc.ClipSettings(transform_x=0, transform_y=-(sub_y - 0.5) / 0.5)
    for s in subs:
        sf.add_segment(cc.TextSegment(s["text"], Timerange(us(s["start"]), us(max(0.1, s["end"] - s["start"]))),
                                      style=cc.TextStyle(size=sub_size, color=(1.0, 1.0, 1.0), bold=True, align=1),
                                      clip_settings=clip, border=cc.TextBorder(color=(0, 0, 0), width=25),
                                      shadow=cc.TextShadow(alpha=0.5, color=(0, 0, 0))), "phu de")
sf.save()
env = dict(os.environ, PYTHONIOENCODING="utf-8")
if os.path.normcase(os.path.abspath(DRAFTS)) == os.path.normcase(os.path.abspath("E:/capcut/CapCut Drafts")):
    subprocess.run([sys.executable, os.path.join(TOOLS, "scripts", "fixmeta.py"), a.name], check=True, env=env)
print(f"Đã tạo project CapCut '{a.name}': {len(mats)} file nguồn, {pos:.1f}s" + (f", {len(subs)} dòng phụ đề" if a.subs else ""))
