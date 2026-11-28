import os, sys, glob, subprocess
PY = "E:/agentcut-tools/py"; sys.path.insert(0, PY)
for d in glob.glob(PY + "/nvidia/*/bin"):
    os.add_dll_directory(d); os.environ["PATH"] = d + os.pathsep + os.environ["PATH"]
from faster_whisper import WhisperModel
m = WhisperModel("large-v3", device="cuda", compute_type="float16", download_root="E:/agentcut-tools/models")
# args: file start end [file start end ...]
a = sys.argv[1:]
for i in range(0, len(a), 3):
    f, s, e = a[i], float(a[i + 1]), float(a[i + 2])
    wav = "E:/agentcut-tools/tmp/clip.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(s), "-to", str(e), "-i", f, "-ac", "1", "-ar", "16000", wav])
    segs, _ = m.transcribe(wav, language="vi", word_timestamps=True, beam_size=5,
                           initial_prompt="Goertek tuyển công nhân, thưởng 10 triệu, ký túc xá, xe đưa đón.")
    print("==", os.path.basename(f)[-8:], s, e)
    for sg in segs:
        print(" ", " ".join(f"{w.word.strip()}[{w.start + s:.2f}-{w.end + s:.2f}]" for w in sg.words))
