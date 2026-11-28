"""Nhay-text pass: ASS text scenes + zoom punches + SFX + music, then QC loudness.
usage: final.py <id> <out_dir> <date>
"""
import sys, json, subprocess, os
vid, out_dir, date = sys.argv[1], sys.argv[2], sys.argv[3]
R = "E:/agentcut-tools"
spec = json.load(open(f"{R}/specs/{vid}.json", encoding="utf-8"))
segs = json.load(open(spec["out"].replace("out/", f"{R}/out/") + ".segs.json"))
cfg = json.load(open(f"{R}/specs/scenes.json", encoding="utf-8"))[vid]
cut = f"{R}/out/{vid}_cut.mp4"
dur = sum(b - a for a, b in segs)

def m(t):  # source time -> cut time
    acc = 0
    for a, b in segs:
        if t < a: return acc
        if t <= b: return acc + t - a
        acc += b - a
    return dur

YEL, WHI = "&H001ED2FF", "&H00FFFFFF"   # #FFD21E, white (ASS is BGR)
ST = {  # kind: font, size, colour, italic, line height
    "hook":   ("Be Vietnam Pro ExtraBold", 125, WHI, 0, 0.62),
    "head":   ("Anton", 200, YEL, 0, 0.50),
    "detail": ("Be Vietnam Pro", 108, WHI, 1, 0.60),
    "line":   ("Be Vietnam Pro", 108, YEL, 1, 0.60),
    "punch":  ("Anton", 205, WHI, 0, 0.50),
    "num":    ("Anton", 225, YEL, 0, 0.50),
    "note":   ("Be Vietnam Pro", 92, YEL, 1, 0.60),
}
MAIN = {"hook", "head", "punch", "num"}
hdr = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
"""
for k, (f, s, c, it, _) in ST.items():
    hdr += f"Style: {k},{f},{s},{c},&H000000FF,&H00000000,&H64000000,1,{it},0,0,100,100,0,0,1,7,4,8,40,40,0,1\n"
hdr += "\n[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"

def ts(t):
    t = max(0, t); h = int(t // 3600); mi = int(t % 3600 // 60); s = t % 60
    return f"{h}:{mi:02d}:{s:05.2f}"

ev, sfx, zooms = [], [], []
TOP = int(1920 * 0.09)
FACE = {"1898": (int(1920 * 0.04), int(1920 * 0.225))}  # selfie: face starts ~24% down
for i, sc in enumerate(cfg["scenes"]):
    end = min(m(sc["end"]), dur)
    nxt = cfg["scenes"][i + 1]["lines"][0][2] if i + 1 < len(cfg["scenes"]) else None
    if nxt is not None: end = m(nxt) - 0.02   # hold until the next scene: text stays dense
    # QC textFace: keep the whole block above the speaker's head (scale the scene down if needed)
    top, bottom = FACE.get(vid, (TOP, int(1920 * 0.27)))
    need = 0
    for ln in sc["lines"]:
        if ln[0] == "note": continue
        b, k = ST[ln[0]][1], ST[ln[0]][4]
        need += int(min(b, 1000 / (len(ln[1]) * k)) * 1.08)
    shrink = min(1.0, (bottom - top) / max(1, need))
    y = top
    for ln in sc["lines"]:
        kind, text, t0 = ln[0], ln[1], m(ln[2]); zoom = len(ln) > 3 and ln[3]
        t0 = max(0, t0 - 0.05)
        base, k = ST[kind][1], ST[kind][4]
        fs = int(min(base, (420 if kind == "note" else 1000) / (len(text) * k)))
        if kind != "note": fs = int(fs * shrink)
        lh = int(fs * 1.08)
        if kind == "note":
            pos = f"\\an8\\fs{fs}\\pos(840,{int(1920*0.30)})"
        else:
            pos = f"\\an8\\fs{fs}\\pos(540,{y})"; y += lh
        pop = "\\fad(60,80)\\fscx125\\fscy125\\t(0,140,\\fscx100\\fscy100)"
        if kind == "hook":  # typewriter
            step = min(0.045, 0.5 / max(1, len(text)))
            for c in range(1, len(text) + 1):
                a = t0 + (c - 1) * step
                b = t0 + c * step if c < len(text) else end
                vis = text[:c] + "{\\alpha&HFF&}" + text[c:]
                ev.append(f"Dialogue: 0,{ts(a)},{ts(b)},hook,,0,0,0,,{{{pos}}}{vis}")
        else:
            ev.append(f"Dialogue: 0,{ts(t0)},{ts(end)},{kind},,0,0,0,,{{{pos}{pop}}}{text}")
        sfx.append((t0, "main" if kind in MAIN else "sub"))
        if zoom: zooms.append(t0)

ass = f"{R}/out/{vid}.ass"
open(ass, "w", encoding="utf-8-sig").write(hdr + "\n".join(ev) + "\n")

# zoom punch: ease in 0.15s to 1.10, hold, ease out by 0.9s
zexpr = "1" + "".join(
    f"+0.10*between(t,{z:.3f},{z+0.9:.3f})*min(1,min((t-{z:.3f})/0.15,({z+0.9:.3f}-t)/0.25))"
    for z in zooms)
ass_e = ass.replace(":", "\\:"); fd_e = (R + "/fonts").replace(":", "\\:")
vf = (f"[0:v]scale=w='trunc(1080*({zexpr})/2)*2':h='trunc(1920*({zexpr})/2)*2':eval=frame,"
      f"crop=1080:1920:'(in_w-1080)/2':'(in_h-1920)*0.35',"
      f"ass='{ass_e}':fontsdir='{fd_e}'[vo]")
inputs = ["-i", cut, "-stream_loop", "-1", "-i", f"{R}/assets/nhac-1107.mp3",
          "-i", f"{R}/assets/chu-chinh.mp3", "-i", f"{R}/assets/pac.mp3"]
af, mix = [], ["[0:a]"]
af.append(f"[1:a]atrim=0:{dur:.3f},volume=0.06,afade=t=out:st={max(0,dur-1):.3f}:d=1[mu]"); mix.append("[mu]")
mains = [t for t, k in sfx if k == "main"]; subs = [t for t, k in sfx if k == "sub"]
for src, lst, vol, tag in ((2, mains, 0.45, "m"), (3, subs, 0.7, "s")):
    if not lst: continue
    af.append(f"[{src}:a]asplit={len(lst)}" + "".join(f"[{tag}{i}]" for i in range(len(lst))))
    for i, t in enumerate(lst):
        af.append(f"[{tag}{i}]volume={vol},adelay={int(t*1000)}:all=1[{tag}d{i}]"); mix.append(f"[{tag}d{i}]")
af.append("".join(mix) + f"amix=inputs={len(mix)}:normalize=0:duration=first,"
          "loudnorm=I=-14:TP=-1.0:LRA=9,aresample=48000[ao]")
os.makedirs(out_dir, exist_ok=True)
name = f"{cfg['title']}_Cắt sát lời_{date}.mp4"
out = os.path.join(out_dir, name)
cmd = ["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", vf + ";" + ";".join(af),
       "-map", "[vo]", "-map", "[ao]", "-t", f"{dur:.3f}", "-c:v", "libx264", "-preset", "medium",
       "-crf", "17", "-pix_fmt", "yuv420p", "-r", "30", "-c:a", "aac", "-b:a", "192k",
       "-movflags", "+faststart", out]
subprocess.run(cmd, check=True)
print("ok", vid, round(dur, 1), "zooms", len(zooms), "sfx", len(sfx), out)
