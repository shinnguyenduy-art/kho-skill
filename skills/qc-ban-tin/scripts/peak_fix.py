"""Dựng mix thử từ một draft CapCut bản tin rồi sửa đỉnh âm thanh.
Giọng (đã cắt) x volume + SFX tại đúng mốc x volume + nhạc nền -> đo đỉnh.
Đỉnh vượt -1 dBFS thì hạ riêng các tiếng động trùng đỉnh (lặp từng bước nhỏ), ghi lại vào
draft_content.json ngoài và Timelines/*/draft_content.json.

usage: python -X utf8 -I peak_fix.py "<tên project>" <segs.json> <video nguồn> [--voice-db -4.4] [--limit 0.89] [--dry]
  --voice-db : chỉnh volume giọng (dB, mặc định giữ nguyên volume đang có trong draft)
Cần ffmpeg trong PATH. Đỉnh đo trên trung bình hai kênh (đúng đỉnh từng kênh khi L≈R); KHÔNG dùng -ac 1 để đo đỉnh vì nó cộng hai kênh và cao hơn 3 dB. Assets SFX/nhạc lấy ở E:/agentcut-tools/assets.
"""
import sys, json, glob, os, subprocess, argparse
import numpy as np

ap = argparse.ArgumentParser()
ap.add_argument("project"); ap.add_argument("segs"); ap.add_argument("src")
ap.add_argument("--voice-db", type=float, default=None)
ap.add_argument("--limit", type=float, default=0.89)   # -1 dBFS
ap.add_argument("--dry", action="store_true")
a = ap.parse_args()

SR = 48000
R = "E:/agentcut-tools"
base = f"E:/capcut/CapCut Drafts/{a.project}"
if os.path.exists(base + "/.locked") and not a.dry:
    sys.exit("DỪNG: project đang mở trong CapCut (.locked). Sửa file lúc CapCut đang mở có thể bị ghi đè hoặc hỏng. Nhờ anh về trang chủ trước.")
files = [base + "/draft_content.json"] + glob.glob(base + "/Timelines/*/draft_content.json")
d = json.load(open(files[-1], encoding="utf-8"))

def dec(path, ss=None, to=None):
    cmd = ["ffmpeg", "-v", "error"]
    if ss is not None: cmd += ["-ss", str(ss)]
    if to is not None: cmd += ["-to", str(to)]
    cmd += ["-i", path, "-vn", "-af", "aformat=channel_layouts=stereo,pan=mono|c0=0.5*c0+0.5*c1", "-ar", str(SR), "-f", "f32le", "-"]   # trung bình 2 kênh: -ac 1 cộng kênh, đỉnh ảo cao hơn 3 dB
    return np.frombuffer(subprocess.run(cmd, capture_output=True).stdout, dtype=np.float32)

segs = json.load(open(a.segs))
vsegs = [s for t in d["tracks"] if t.get("name") == "video" for s in t["segments"]]
vol = vsegs[0]["volume"] if a.voice_db is None else 10 ** (a.voice_db / 20)
voice = np.concatenate([dec(a.src, s0, s1) for s0, s1 in segs]) * vol
mus = np.zeros_like(voice)
mats = {m["id"]: m.get("path", "") for m in d["materials"].get("audios", [])}
_cache = {}
def sig_of(path):
    if path not in _cache: _cache[path] = dec(path)
    return _cache[path]
ev = []
for t in d["tracks"]:
    nm = t.get("name", "")
    if t["type"] != "audio": continue
    for s in t["segments"]:
        st = s["target_timerange"]["start"]
        if nm.startswith("sfx"):
            ev.append(dict(nm=nm, us=st, vol=s["volume"], sig=sig_of(mats[s["material_id"]]), f=1.0))
        elif "nhac" in nm:
            mu = sig_of(mats[s["material_id"]]); n = min(len(mu), len(mus)); mus[:n] += mu[:n] * s["volume"]
vm = voice + mus
def render():
    m = vm.copy()
    for e in ev:
        i = int(e["us"] / 1e6 * SR); n = min(len(e["sig"]), len(m) - i)
        if n > 0: m[i:i + n] += e["sig"][:n] * e["vol"] * e["f"]
    return m
for it in range(600):
    m = render(); pk = float(np.abs(m).max())
    if pk <= a.limit: break
    t = int(np.argmax(np.abs(m))) / SR
    cover = [e for e in ev if e["us"] / 1e6 <= t <= e["us"] / 1e6 + len(e["sig"]) / SR]
    if not cover: print(f"đỉnh do giọng/nhạc tại {t:.2f}s, không do SFX: dừng"); break
    for e in cover: e["f"] *= 0.93
print(f"voice vol {vol:.4f}; đỉnh mix {pk:.3f} = {20*np.log10(pk):.1f} dBFS sau {it} vòng")
low = [(round(e["us"] / 1e6, 2), e["nm"].replace("sfx ", ""), round(e["f"], 2)) for e in ev if e["f"] < 0.97]
print("SFX đã hạ:", low)
if a.dry: sys.exit(0)
fm = {(e["nm"], e["us"]): e["f"] for e in ev}
for fp in files:
    dd = json.load(open(fp, encoding="utf-8"))
    for t in dd["tracks"]:
        nm = t.get("name", "")
        for s in t["segments"]:
            k = (nm, s["target_timerange"]["start"])
            if nm == "video" and t["type"] == "video": s["volume"] = vol
            elif k in fm: s["volume"] = round(s["volume"] * fm[k], 4)
    json.dump(dd, open(fp, "w", encoding="utf-8"), ensure_ascii=False)
print("đã ghi", len(files), "file draft")
