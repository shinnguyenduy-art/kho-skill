"""QC: render only the audio of the cut and re-transcribe it, print transcript for comparison.
usage: qc_audio.py <id> [<id> ...]"""
import os, sys, glob, json, subprocess
PY = "E:/agentcut-tools/py"; sys.path.insert(0, PY)
for d in glob.glob(PY + "/nvidia/*/bin"):
    os.add_dll_directory(d); os.environ["PATH"] = d + os.pathsep + os.environ["PATH"]
from faster_whisper import WhisperModel
R = "E:/agentcut-tools"
m = WhisperModel("large-v3", device="cuda", compute_type="float16", download_root=f"{R}/models")
for vid in sys.argv[1:]:
    spec = json.load(open(f"{R}/specs/{vid}.json", encoding="utf-8"))
    segs = json.load(open(f"{R}/out/{vid}.segs.json"))
    parts = [f"[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS[a{i}]" for i, (a, b) in enumerate(segs)]
    fc = ";".join(parts) + ";" + "".join(f"[a{i}]" for i in range(len(segs))) + f"concat=n={len(segs)}:v=0:a=1[o]"
    wav = f"{R}/tmp/qc_{vid}.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", spec["src"], "-filter_complex", fc, "-map", "[o]",
                    "-ac", "1", "-ar", "16000", wav], check=True)
    out, _ = m.transcribe(wav, language="vi", beam_size=5, vad_filter=True)
    print(f"===== {vid} QC")
    for s in out: print(f"[{s.start:6.2f}] {s.text.strip()}")
