"""Re-transcribe [start, end) of a clip with boosted audio + VAD and splice it into its tx JSON.
usage: splice_tx.py <id> <start> <end>"""
import os, sys, glob, json, subprocess
PY = "E:/agentcut-tools/py"; sys.path.insert(0, PY)
for d in glob.glob(PY + "/nvidia/*/bin"):
    os.add_dll_directory(d); os.environ["PATH"] = d + os.pathsep + os.environ["PATH"]
from faster_whisper import WhisperModel
vid, a, b = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
txp = glob.glob(f"E:/agentcut-tools/tx/*_IMG_{vid}.json")[0]
tx = json.load(open(txp, encoding="utf-8"))
wav = "E:/agentcut-tools/tmp/splice.wav"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(a), "-to", str(b), "-i", tx["file"], "-vn", "-ac", "1",
                "-ar", "16000", "-af", "highpass=f=100,loudnorm=I=-16", wav], check=True)
m = WhisperModel("large-v3", device="cuda", compute_type="float16", download_root="E:/agentcut-tools/models")
segs, _ = m.transcribe(wav, language="vi", word_timestamps=True, beam_size=5, vad_filter=True)
new = [{"start": s.start + a, "end": s.end + a, "text": s.text.strip(),
        "words": [{"w": w.word.strip(), "s": round(w.start + a, 3), "e": round(w.end + a, 3), "p": round(w.probability, 2)}
                  for w in s.words]} for s in segs]
keep = [s for s in tx["segments"] if s["end"] <= a or s["start"] >= b]
tx["segments"] = sorted(keep + new, key=lambda s: s["start"])
json.dump(tx, open(txp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for s in new: print(f"[{s['start']:.2f}-{s['end']:.2f}] {s['text']}")
