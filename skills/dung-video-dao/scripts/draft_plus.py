"""draft.py của dung-video-dao + 2 phần thêm cho bộ edit-video-ban-tin:
  1) track B-roll từ specs/broll_<id>.json
  2) SFX đa dạng từ specs/sfxplan_<id>.json (do sfx-sang-tao/scripts/sfx_plan.py lập); không có file này thì giữ SFX mặc định
Script đọc draft.py gốc lúc chạy, thay đúng các khối rồi chạy: KHÔNG sửa draft.py gốc.

usage: python -X utf8 -I draft_plus.py <id> [size_k]
   env: VOICE_DB=-4.4  ép mức giọng (dB)   | CUT_ONLY=1  chỉ giọng + cắt + B-roll, không chữ/SFX/nhạc   | REPLACE=1  cho phép ghi đè project cùng tên do em tạo
specs/broll_<id>.json: [{"t": 8.8, "len": 2.0, "clip": "E:/agentcut-tools/broll_cut/x.mp4"}, ...]
   t, len = thời gian TRÊN TIMELINE đã cắt; clip = mp4 dọc 1080x1920 đã chuẩn hoá (ghep-broll/scripts/prep_broll.py)
Chạy xong vẫn phải: fixmeta.py "<tên project>", rồi qc-ban-tin/scripts/peak_fix.py.
"""
import sys, os, json

SRC = os.path.expanduser("~/.claude/skills/dung-video-dao/scripts/draft.py")
code = open(SRC, encoding="utf-8").read()
vid = sys.argv[1]
R = "E:/agentcut-tools"

# ---- rào an toàn: draft.py dùng allow_replace=True nên tạo trùng tên là XOÁ project cũ
_title = json.load(open(f"{R}/specs/scenes.json", encoding="utf-8"))[vid]["title"]
_dir = f"E:/capcut/CapCut Drafts/{_title}"
if os.path.exists(_dir + "/.locked"):
    sys.exit(f"DỪNG: project '{_title}' đang mở trong CapCut (.locked). Nhờ anh Menu -> Quay lại trang chủ, hoặc dùng tên khác.")
if os.path.isdir(_dir) and os.environ.get("REPLACE") != "1":
    sys.exit(f"DỪNG: đã có project '{_title}'. Chỉ ghi đè khi chắc là project em tự tạo và anh chưa sửa: đặt REPLACE=1. Không thì đổi title trong scenes.json.")

def swap(code, start_marker, end_marker, new):
    a = code.index(start_marker); b = code.index(end_marker, a)
    return code[:a] + new + code[b:]

# ---- 1) mức giọng ép tay (tuỳ chọn)
if os.environ.get("VOICE_DB"):
    mark = "gain_db = max(-12, min(9, -14 - I))"
    assert code.count(mark) == 1, "draft.py đã đổi: không tìm thấy dòng gain_db"
    code = code.replace(mark, f"gain_db = {float(os.environ['VOICE_DB'])}")

# ---- 2) B-roll
bp = f"{R}/specs/broll_{vid}.json"
if os.path.exists(bp):
    mark = "# ---- rep-comment hook"
    assert code.count(mark) == 1, "draft.py đã đổi: không tìm thấy khối rep-comment"
    block = f'''# ---- B-roll (edit-video-ban-tin/draft_plus.py)
_br = [b for b in json.load(open({bp!r}, encoding="utf-8")) if isinstance(b, dict) and b.get("clip")]
if _br:
    sf.add_track(cc.TrackType.video, "b-roll", relative_index=1)
    for _b in sorted(_br, key=lambda b: b["t"]):
        _m = cc.VideoMaterial(_b["clip"])
        sf.add_segment(cc.VideoSegment(_m, Timerange(us(_b["t"]), us(_b["len"])),
                                       source_timerange=Timerange(0, us(_b["len"])), volume=0.0), "b-roll")

'''
    code = code.replace(mark, block + mark)

# ---- 2b) CUT_ONLY=1: chỉ giọng + cắt + B-roll. Bỏ chữ nhảy, SFX và nhạc nền khỏi draft
if os.environ.get("CUT_ONLY") == "1":
    code = swap(code, "# ---- text scenes", "sf.save()", "")

# ---- 3) SFX đa dạng
sp = f"{R}/specs/sfxplan_{vid}.json"
if os.path.exists(sp) and os.environ.get("CUT_ONLY") != "1":
    new = f'''# ---- SFX đa dạng (sfx-sang-tao): mỗi sự kiện một file đã xử lý, xếp lên track đầu tiên còn trống
_plan = json.load(open({sp!r}, encoding="utf-8"))
_ends = []   # thời điểm kết thúc của từng track
for _e in sorted(_plan, key=lambda e: e["t"]):
    _mat = cc.AudioMaterial(_e["file"])
    _L = min(_mat.duration / SEC, dur - _e["t"])
    if _L <= 0.05: continue
    for _i, _end in enumerate(_ends):
        if _end <= _e["t"]: break
    else:
        _i = len(_ends); _ends.append(0.0); sf.add_track(cc.TrackType.audio, f"sfx {{_i + 1}}")
    sf.add_segment(cc.AudioSegment(_mat, Timerange(us(_e["t"]), us(_L)), volume=_e["vol"]), f"sfx {{_i + 1}}")
    _ends[_i] = _e["t"] + _L + 0.005
sf.add_track(cc.TrackType.audio, "nhac nen")
'''
    code = swap(code, "# ---- sfx + music", "mus = cc.AudioMaterial", new)

sys.argv = [SRC] + sys.argv[1:]
exec(compile(code, SRC, "exec"), {"__name__": "__main__", "__file__": SRC})
