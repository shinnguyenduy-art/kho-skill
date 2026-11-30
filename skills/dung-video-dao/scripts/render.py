import sys, json, subprocess
# usage: render.py spec.json  -> out/<name>_cut.mp4 (cut + loudness -14 LUFS, 1080x1920 30fps)
spec = json.load(open(sys.argv[1], encoding="utf-8"))
segs = json.load(open(spec["out"] + ".segs.json"))
parts, labels = [], ""
for i, (a, b) in enumerate(segs):
    d = b - a
    parts.append(f"[0:v]trim={a}:{b},setpts=PTS-STARTPTS[v{i}]")
    parts.append(f"[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.012,"
                 f"afade=t=out:st={max(0, d - 0.012):.3f}:d=0.012[a{i}]")
    labels += f"[v{i}][a{i}]"
parts.append(f"{labels}concat=n={len(segs)}:v=1:a=1[vc][ac]")
parts.append("[vc]fps=30,scale=1080:1920:flags=lanczos,setsar=1[vo]")
parts.append("[ac]loudnorm=I=-14:TP=-1.0:LRA=9,aresample=48000[ao]")
out = spec["out"] + "_cut.mp4"
cmd = ["ffmpeg", "-v", "error", "-y", "-i", spec["src"], "-filter_complex", ";".join(parts),
       "-map", "[vo]", "-map", "[ao]", "-c:v", "libx264", "-preset", "medium", "-crf", "17",
       "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out]
subprocess.run(cmd, check=True)
print("ok", out)
