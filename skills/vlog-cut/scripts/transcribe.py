"""Lấy lời thoại có mốc từng chữ cho nhiều clip (Whisper large-v3, tiếng Việt).
Chạy bằng python của venv Whisper (xem setup_whisper.py):
    <WHISPER_PY> -I transcribe.py <thư_mục_lời_thoại> <file hoặc thư mục>...
Ghi <thư_mục_lời_thoại>/<tên file>.json = [{start,end,text,words:[{w,s,e}]}]. Clip đã có json thì bỏ qua.
Dùng file .LRF (proxy DJI) nếu có cho nhanh.
"""
import glob, json, os, site, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import list_videos, proxy_of, stem  # noqa: E402

for sp in site.getsitepackages():
    for d in glob.glob(os.path.join(sp, "nvidia", "*", "bin")):
        os.add_dll_directory(d)
        os.environ["PATH"] = d + os.pathsep + os.environ["PATH"]
from faster_whisper import WhisperModel  # noqa: E402

out_dir = sys.argv[1]
files = list_videos(sys.argv[2:])
os.makedirs(out_dir, exist_ok=True)
try:
    m = WhisperModel("large-v3", device="cuda", compute_type="int8_float16")
except Exception as e:
    print("Không dùng được GPU, chạy CPU (chậm):", e, flush=True)
    m = WhisperModel("large-v3", device="cpu", compute_type="int8")
tmp = tempfile.mkdtemp()
for f in files:
    o = os.path.join(out_dir, stem(f) + ".json")
    if os.path.exists(o):
        continue
    wav = os.path.join(tmp, "a.wav")
    r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", proxy_of(f), "-map", "0:a:0", "-vn", "-ac", "1", "-ar", "16000", wav])
    if r.returncode:
        print(stem(f), "không có tiếng", flush=True)
        json.dump([], open(o, "w", encoding="utf-8"))
        continue
    segs, _ = m.transcribe(wav, language="vi", word_timestamps=True, vad_filter=True, beam_size=5,
                           condition_on_previous_text=False)
    res = [{"start": round(s.start, 2), "end": round(s.end, 2), "text": s.text.strip(),
            "words": [{"w": w.word.strip(), "s": round(w.start, 2), "e": round(w.end, 2)} for w in (s.words or [])]}
           for s in segs]
    json.dump(res, open(o, "w", encoding="utf-8"), ensure_ascii=False)
    print(stem(f), len(res), "câu", flush=True)
print("XONG", flush=True)
