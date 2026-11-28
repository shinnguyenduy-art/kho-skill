"""Dựng hàng loạt short 9:16 từ một video dài theo shorts.json.
Chạy: python -I build_shorts.py <shorts.json> <thư_mục_lời_thoại> <thư_mục_ra>
        [--only 01,03] [--no-burn] [--no-text] [--draft-gain] [--capcut "Tiền tố tên project"] [--fix fix.json] [--plan]

shorts.json:
{"video": "E:/podcast/tap12.mp4",                 # file mặc định cho mọi đoạn
 "shorts": [
   {"ten": "01_mua-nha-truoc-30", "hook": "Có nên mua nhà trước 30 tuổi?",
    "cuts": [{"in": 754.5, "out": 801.2},                       # có thể nhiều đoạn, ghép theo thứ tự
             {"in": 1203.0, "out": 1219.4, "layout": "fit"}]}  # layout: crop | fit | full (bỏ trống = tự chọn)
 ]}
 - Điểm cắt tự kéo về ranh giới chữ (đệm 0.15 s trước / 0.2 s sau).
 - Khung: nguồn dọc -> full; nguồn ngang 1 người -> crop theo mặt ('cx' hệ 1920);
   2 người xa nhau / không thấy mặt -> fit (cả khung ngang ở giữa, nền mờ). Ghi 'cx'/'layout' tay để ép.
 - --plan: chỉ in kế hoạch (lời từng short, độ dài, khung) và ghi lại shorts.json đã chuẩn hoá, không render.
 - Phụ đề cháy vào hình (mặc định) + .srt; 'hook' hiện chữ to ở trên suốt short.
 - --capcut: tạo thêm mỗi short một project CapCut (không ghi đè project cũ).
 - --no-text: project CapCut KHÔNG có track phụ đề và hook (chỉ video + B-roll).
 - --baked: project CapCut dùng chính file mp4 đã dựng (một đoạn video, đã -14 LUFS, đỉnh -1,5 dBTP) thay vì tham chiếu live gốc: an toàn về đỉnh âm thanh nhưng KHÔNG sửa được điểm cắt trong CapCut.
 - --draft-gain: project CapCut đưa mỗi short về --lufs (mặc định -14) bằng volume (đo từ đoạn đã ghép, trước loudnorm).
 - 'broll' (tuỳ chọn, trong mỗi short): [{"t": 8.8, "len": 1.8, "clip": "E:/agentcut-tools/broll_cut/x.mp4"}] mốc theo TIMELINE của short; thêm track 'b-roll' tắt tiếng trong project CapCut.
Ra: <thư_mục_ra>/<ten>.mp4, <ten>.srt, _kiem-tra.jpg (6 khung/short để soát khung hình).
"""
import argparse, os, shutil, subprocess, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import load_json, load_transcript, mmss, probe, proxy_of, save_json, stem  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("plan"); ap.add_argument("tx"); ap.add_argument("out")
ap.add_argument("--only"); ap.add_argument("--no-burn", action="store_true")
ap.add_argument("--no-text", action="store_true"); ap.add_argument("--draft-gain", action="store_true")
ap.add_argument("--baked", action="store_true")
ap.add_argument("--capcut"); ap.add_argument("--fix"); ap.add_argument("--plan-only", "--plan", action="store_true")
ap.add_argument("--words", type=int, default=5); ap.add_argument("--lufs", type=float, default=-14.0)
a = ap.parse_args()
W, H = 1080, 1920
os.makedirs(a.out, exist_ok=True)
plan = load_json(a.plan)
FIX = load_json(a.fix) if a.fix else []
only = set(a.only.split(",")) if a.only else None
_tx, _probe, _det = {}, {}, [None]
RAW = {}   # tên short -> LUFS của đoạn ghép trước loudnorm (cho --draft-gain)
OUT = {}   # tên short -> đường dẫn mp4 đã dựng (cho --baked)


def words(f):
    if f not in _tx:
        _tx[f] = load_transcript(a.tx, stem(f))
    return _tx[f]


def fx(t):
    for x, y in FIX:
        t = t.replace(x, y)
    return " ".join(t.split()).strip(" ,")


def snap(c):
    ws = [w for s in words(c["file"]) for w in s["words"]]
    inside = [w for w in ws if w["e"] > c["in"] and w["s"] < c["out"]]
    if inside:
        pre = [w for w in ws if w["e"] <= inside[0]["s"]]
        nxt = [w for w in ws if w["s"] >= inside[-1]["e"]]
        c["in"] = round(max(inside[0]["s"] - 0.15, (pre[-1]["e"] + 0.03) if pre else 0.0), 2)
        c["out"] = round(min(inside[-1]["e"] + 0.2, (nxt[0]["s"] - 0.03) if nxt else 1e9), 2)
    return " ".join(w["w"] for w in inside)


def faces(f, t):
    import cv2
    if _det[0] is None:
        try:
            cv2.utils.logging.setLogLevel(cv2.utils.logging.LOG_LEVEL_ERROR)
        except Exception:
            pass
        _det[0] = cv2.FaceDetectorYN.create(os.path.join(os.path.dirname(os.path.abspath(__file__)), "yunet.onnx"),
                                           "", (640, 360), 0.6, 0.3, 5000)
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.2f}", "-i", proxy_of(f), "-frames:v", "1", "-vf",
                        "scale=640:360", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True).stdout
    if len(r) != 640 * 360 * 3:
        return []
    _, fs = _det[0].detect(np.frombuffer(r, np.uint8).reshape(360, 640, 3))
    # bỏ mặt quá nhỏ (người xa / ảnh trên tường)
    return [((v[0] + v[2] / 2) * 3, v[2] * v[3]) for v in (fs if fs is not None else []) if v[3] > 30]


def frame(c):
    if c["file"] not in _probe:
        _probe[c["file"]] = probe(c["file"])
    _, w, h = _probe[c["file"]]
    if h >= w:
        c["layout"] = "full"
        return
    if c.get("layout") in ("fit", "full") or ("cx" in c and c.get("layout") == "crop"):
        return
    xs, n, multi = [], 0, 0
    for t in np.linspace(c["in"] + 0.3, c["out"] - 0.3, 6):
        fs = faces(c["file"], t)
        if not fs:
            continue
        n += 1
        big = max(s for _, s in fs)
        main = [x for x, s in fs if s > big * 0.35]
        if max(main) - min(main) > 560:   # 2 người xa nhau, không khung 9:16 nào chứa đủ
            multi += 1
        xs.append(sum(x * s for x, s in fs if s > big * 0.35) / sum(s for _, s in fs if s > big * 0.35))
    if c.get("layout") == "crop" or (n >= 3 and multi <= n // 3):
        c["layout"], c["cx"] = "crop", int(min(1616, max(304, np.median(xs)))) if xs else 960
    else:
        c["layout"] = "fit"


def vfilter(c):
    if c["layout"] == "crop":
        return (f"[0:v]scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2,"
                f"crop=608:1080:{int(c['cx'] - 304)}:0,scale={W}:{H}:flags=lanczos,fps=30,format=yuv420p[v]")
    if c["layout"] == "fit":
        return (f"[0:v]split[a][b];[a]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},"
                f"scale=270:480,boxblur=10:2,scale={W}:{H},eq=brightness=-0.08[bg];"
                f"[b]scale={W}:-2[fg];[bg][fg]overlay=0:(H-h)/2,fps=30,format=yuv420p[v]")
    return f"[0:v]scale={W}:{H}:force_original_aspect_ratio=decrease,pad={W}:{H}:(ow-iw)/2:(oh-ih)/2,fps=30,format=yuv420p[v]"


def subs_of(cuts):
    subs, pos = [], 0.0
    for c in cuts:
        for s in words(c["file"]):
            ws = [w for w in s["words"] if w["s"] >= c["in"] - 0.1 and w["e"] <= c["out"] + 0.15]
            line = []

            def flush():
                if line:
                    t = fx(" ".join(w["w"] for w in line))
                    if t:
                        st = pos + max(0, line[0]["s"] - c["in"])
                        en = pos + min(c["out"] - c["in"], line[-1]["e"] - c["in"] + 0.2)
                        subs.append({"start": round(st, 2), "end": round(max(en, st + 0.6), 2), "text": t})
                    line.clear()
            for w in ws:
                line.append(w)
                if len(line) >= a.words or w["w"][-1:] in "?.!,":
                    flush()
            flush()
        pos += c["out"] - c["in"]
    subs.sort(key=lambda s: s["start"])
    for i in range(len(subs) - 1):
        subs[i]["end"] = round(min(subs[i]["end"], subs[i + 1]["start"] - 0.02), 2)
    return [s for s in subs if s["end"] - s["start"] > 0.2], pos


def ts(t, ass=False):
    h, m, s = int(t // 3600), int(t % 3600 // 60), t % 60
    return f"{h}:{m:02d}:{s:05.2f}" if ass else "%02d:%02d:%02d,%03d" % (h, m, int(s), round((s % 1) * 1000) % 1000)


def write_ass(p, subs, hook, dur):
    esc = lambda t: t.replace("{", "(").replace("}", ")")
    ev = [f"Dialogue: 0,{ts(s['start'], 1)},{ts(s['end'], 1)},Sub,,0,0,0,,{esc(s['text'])}" for s in subs]
    if hook:
        ev.append(f"Dialogue: 1,{ts(0, 1)},{ts(dur, 1)},Hook,,0,0,0,,{esc(hook)}")
    open(p, "w", encoding="utf-8").write(
        "[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\nWrapStyle: 0\n\n[V4+ Styles]\n"
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, "
        "Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
        "Style: Sub,Arial,74,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,-1,0,0,0,100,100,0,0,1,6,2,2,70,70,440,1\n"
        "Style: Hook,Arial,70,&H0000E6FF,&H0000E6FF,&H00000000,&HB4000000,-1,0,0,0,100,100,0,0,3,18,0,8,80,80,250,1\n\n"
        "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n" + "\n".join(ev) + "\n")


def render(sh, cuts, subs, dur):
    tmp = os.path.abspath(os.path.join(a.out, "_tmp_" + sh["ten"]))
    shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp)
    parts = []
    for k, c in enumerate(cuts):
        d = round(c["out"] - c["in"], 3)
        last = k == len(cuts) - 1
        fo = 0.25 if last else 0.03
        part = os.path.join(tmp, f"p{k:02d}.mp4")
        cmd = ["ffmpeg", "-v", "error", "-y", "-ss", f"{c['in']:.3f}", "-i", c["file"], "-t", str(d),
               "-filter_complex", vfilter(c), "-map", "[v]", "-map", "0:a:0",
               "-af", f"volume={c.get('vol', 1.0)},afade=t=in:d=0.03,afade=t=out:st={max(0, d - fo):.3f}:d={fo},aresample=48000",
               "-c:v", "libx264", "-preset", "fast", "-crf", "20", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", part]
        r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
        if r.returncode:
            sys.exit(f"LỖI {sh['ten']} đoạn {k + 1}: {c}\n{r.stderr[-600:]}")
        parts.append(part)
    open(os.path.join(tmp, "list.txt"), "w", encoding="utf-8").writelines(f"file '{os.path.basename(p)}'\n" for p in parts)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", "list.txt", "-c", "copy", "raw.mp4"],
                   cwd=tmp, check=True)
    try:
        o = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", os.path.join(tmp, "raw.mp4"), "-vn", "-af", "ebur128", "-f", "null", "-"],
                           capture_output=True, text=True, encoding="utf-8", errors="replace").stderr
        import re
        RAW[sh["ten"]] = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", o)[-1])
    except Exception:
        pass
    out = os.path.abspath(os.path.join(a.out, sh["ten"] + ".mp4"))
    if a.no_burn:
        vargs = ["-c:v", "copy"]
    else:
        write_ass(os.path.join(tmp, "s.ass"), subs, sh.get("hook"), dur)
        vargs = ["-vf", "ass=s.ass", "-c:v", "libx264", "-preset", "fast", "-crf", "20"]
    # ass= dùng đường dẫn tương đối (cwd=tmp) để tránh lỗi dấu ':' của ổ đĩa Windows trong filter
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "raw.mp4", *vargs,
                    "-af", f"loudnorm=I={a.lufs}:TP=-1.5:LRA=11,aresample=48000", "-c:a", "aac", "-b:a", "192k",
                    "-movflags", "+faststart", out], cwd=tmp, check=True)
    shutil.rmtree(tmp, ignore_errors=True)
    OUT[sh["ten"]] = out
    return out


def capcut(sh, cuts, subs):
    tools = os.environ.get("AGENTCUT_TOOLS", "E:/agentcut-tools")
    drafts = os.environ.get("CAPCUT_DRAFTS", "E:/capcut/CapCut Drafts")
    sys.path.insert(0, os.path.join(tools, "py2"))
    try:
        import pycapcut as cc
        from pycapcut import SEC, Timerange
    except ImportError:
        print("  (bỏ qua CapCut: không thấy pycapcut ở", tools, ")"); return
    name = f"{a.capcut} {sh['ten']}"
    if os.path.exists(os.path.join(drafts, name)):
        print(f"  (bỏ qua CapCut: đã có project '{name}', không ghi đè)"); return
    us = lambda s: int(round(s * SEC))
    sf = cc.DraftFolder(drafts).create_draft(name, W, H, 30, allow_replace=False)
    sf.add_track(cc.TrackType.video, "video")
    g = 1.0
    if a.draft_gain and sh["ten"] in RAW:
        g = min(2.8, max(0.25, 10 ** ((a.lufs - RAW[sh["ten"]]) / 20)))
        print(f"  CapCut: giọng đưa về {a.lufs} LUFS bằng volume x{g:.2f} (thô {RAW[sh['ten']]:.1f} LUFS)")
    mats, pos = {}, 0.0
    if a.baked and sh["ten"] in OUT:
        g = 1.0
        d = round(sum(c["out"] - c["in"] for c in cuts), 3)
        sf.add_segment(cc.VideoSegment(cc.VideoMaterial(OUT[sh["ten"]]), Timerange(0, us(d)), source_timerange=Timerange(0, us(d)), volume=1.0), "video")
        pos = d
        cuts = []   # đã nướng sẵn: không thêm từng cut
    for c in cuts:
        mat = mats.setdefault(c["file"], cc.VideoMaterial(c["file"]))
        d = round(c["out"] - c["in"], 3)
        extra = {}
        if c["layout"] == "crop":
            s = 1920 / (1080 * 1080 / 1920)
            extra["clip_settings"] = cc.ClipSettings(scale_x=s, scale_y=s, transform_x=-((c["cx"] - 960) / 1920 * 1080 * s) / 540)
        sf.add_segment(cc.VideoSegment(mat, Timerange(us(pos), us(d)), **extra, source_timerange=Timerange(us(c["in"]), us(d)),
                                       volume=c.get("vol", 1.0) * g), "video")
        pos += d
    brs = [b for b in sh.get("broll", []) if b.get("clip")]
    if brs:   # B-roll: track video phụ nằm trên track chính, tắt tiếng; chữ (nếu có) tạo sau nên nằm trên cùng
        sf.add_track(cc.TrackType.video, "b-roll", relative_index=1)
        for b in sorted(brs, key=lambda b: b["t"]):
            sf.add_segment(cc.VideoSegment(cc.VideoMaterial(b["clip"]), Timerange(us(b["t"]), us(b["len"])),
                                           source_timerange=Timerange(0, us(b["len"])), volume=0.0), "b-roll")
    if a.no_text:
        sf.save()
        if os.path.normcase(os.path.abspath(drafts)) == os.path.normcase(os.path.abspath("E:/capcut/CapCut Drafts")):
            subprocess.run([sys.executable, os.path.join(tools, "scripts", "fixmeta.py"), name], check=True,
                           env=dict(os.environ, PYTHONIOENCODING="utf-8"))
        print(f"  CapCut: '{name}' (không chữ)" + (" (cảnh 'fit' chưa có nền mờ trong CapCut - thêm Nền > Làm mờ)" if any(c["layout"] == "fit" for c in cuts) else ""))
        return
    sf.add_track(cc.TrackType.text, "phu de")
    clip = cc.ClipSettings(transform_x=0, transform_y=-(0.72 - 0.5) / 0.5)
    for s in subs:
        sf.add_segment(cc.TextSegment(s["text"], Timerange(us(s["start"]), us(max(0.1, s["end"] - s["start"]))),
                                      style=cc.TextStyle(size=7, color=(1.0, 1.0, 1.0), bold=True, align=1),
                                      clip_settings=clip, border=cc.TextBorder(color=(0, 0, 0), width=25)), "phu de")
    if sh.get("hook"):
        sf.add_track(cc.TrackType.text, "hook")
        sf.add_segment(cc.TextSegment(sh["hook"], Timerange(0, us(pos)),
                                      style=cc.TextStyle(size=8, color=(1.0, 0.9, 0.0), bold=True, align=1),
                                      clip_settings=cc.ClipSettings(transform_y=0.7), border=cc.TextBorder(color=(0, 0, 0), width=30)), "hook")
    sf.save()
    if os.path.normcase(os.path.abspath(drafts)) == os.path.normcase(os.path.abspath("E:/capcut/CapCut Drafts")):
        subprocess.run([sys.executable, os.path.join(tools, "scripts", "fixmeta.py"), name], check=True,
                       env=dict(os.environ, PYTHONIOENCODING="utf-8"))
    print(f"  CapCut: '{name}'" + (" (cảnh 'fit' chưa có nền mờ trong CapCut - thêm Nền > Làm mờ)" if any(c["layout"] == "fit" for c in cuts) else ""))


def sheet(done):
    from PIL import Image, ImageDraw, ImageFont
    TW, TH, N = 108, 192, 6
    F = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 14) if os.path.exists("C:/Windows/Fonts/arialbd.ttf") else ImageFont.load_default()
    img = Image.new("RGB", (150 + N * TW, len(done) * (TH + 4)), (20, 20, 20))
    d = ImageDraw.Draw(img)
    for r, (name, p, dur) in enumerate(done):
        y = r * (TH + 4)
        d.text((4, y + 4), name[:18], fill=(255, 230, 0), font=F)
        d.text((4, y + 24), mmss(dur), fill=(120, 220, 255), font=F)
        for k in range(N):
            t = dur * (k + 0.5) / N
            b = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.2f}", "-i", p, "-frames:v", "1", "-vf", f"scale={TW}:{TH}",
                                "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
            if len(b) == TW * TH * 3:
                img.paste(Image.fromarray(np.frombuffer(b, np.uint8).reshape(TH, TW, 3)), (150 + k * TW, y))
    p = os.path.join(a.out, "_kiem-tra.jpg")
    img.save(p, quality=80)
    print("Ảnh soát:", p)


done = []
for sh in plan["shorts"]:
    if only and not any(sh["ten"].startswith(o) for o in only):
        continue
    cuts = sh["cuts"]
    print(f"\n=== {sh['ten']}" + (f" [hạng {sh['hang']}]" if sh.get("hang") else "") + f"  hook: {sh.get('hook', '')}", flush=True)
    for c in cuts:
        c.setdefault("file", plan.get("video"))
        txt = snap(c)
        frame(c)
        print(f"  {mmss(c['in']):>7}-{mmss(c['out']):>7} {c['out'] - c['in']:5.1f}s {c['layout']:<4}{c.get('cx', ''):>5} | {txt[:150]}")
    subs, dur = subs_of(cuts)
    warn = "  <<< NGẮN QUÁ" if dur < 15 else ("  <<< DÀI QUÁ (>90s)" if dur > 90 else "")
    print(f"  TỔNG {dur:.1f}s, {len(subs)} dòng phụ đề{warn}", flush=True)
    if a.plan_only:
        continue
    out = render(sh, cuts, subs, dur)
    srt = os.path.join(a.out, sh["ten"] + ".srt")
    open(srt, "w", encoding="utf-8").write("".join(f"{i + 1}\n{ts(s['start'])} --> {ts(s['end'])}\n{s['text']}\n\n" for i, s in enumerate(subs)))
    print("  ->", out, flush=True)
    if a.capcut:
        capcut(sh, cuts, subs)
    done.append((sh["ten"], out, dur))
save_json(plan, a.plan)
if done:
    sheet(done)
print("\nXONG", len(done), "short" if not a.plan_only else "(chỉ kế hoạch)")
