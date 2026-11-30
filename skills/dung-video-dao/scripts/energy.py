import sys, subprocess, json, numpy as np
# usage: energy.py video out.json  -> 20ms RMS dB envelope
f, out = sys.argv[1], sys.argv[2]
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-vn", "-ac", "1", "-ar", "16000",
                      "-af", "highpass=f=120,lowpass=f=5000", "-f", "s16le", "-"],
                     capture_output=True).stdout
a = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
hop = 320
n = len(a) // hop
rms = np.sqrt((a[:n * hop].reshape(n, hop) ** 2).mean(1) + 1e-10)
db = 20 * np.log10(rms)
json.dump({"hop": 0.02, "db": [round(float(x), 1) for x in db]}, open(out, "w"))
p = np.percentile(db, [10, 50, 90])
print(f, "p10/50/90", [round(float(x), 1) for x in p])
