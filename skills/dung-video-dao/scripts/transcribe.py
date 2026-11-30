import os, sys, json, glob
PY = "E:/agentcut-tools/py"
sys.path.insert(0, PY)
for d in glob.glob(PY + "/nvidia/*/bin"):
    os.add_dll_directory(d)
    os.environ["PATH"] = d + os.pathsep + os.environ["PATH"]
os.environ["HF_HOME"] = "E:/agentcut-tools/models"
from faster_whisper import WhisperModel

out_dir = sys.argv[1]; files = sys.argv[2:]
os.makedirs(out_dir, exist_ok=True)
model = WhisperModel("large-v3", device="cuda", compute_type="float16",
                     download_root="E:/agentcut-tools/models")
for f in files:
    name = os.path.splitext(os.path.basename(f))[0]
    out = os.path.join(out_dir, name + ".json")
    if os.path.exists(out):
        continue
    segs, info = model.transcribe(f, language="vi", word_timestamps=True,
                                  vad_filter=False, beam_size=5,
                                  condition_on_previous_text=False)
    data = []
    for s in segs:
        data.append({"start": s.start, "end": s.end, "text": s.text.strip(),
                     "words": [{"w": w.word.strip(), "s": round(w.start, 3),
                                "e": round(w.end, 3), "p": round(w.probability, 2)}
                               for w in (s.words or [])]})
    json.dump({"file": f, "duration": info.duration, "segments": data},
              open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("done", name, round(info.duration, 1), flush=True)
