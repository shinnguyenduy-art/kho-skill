"""Phan tich mot video mau (file anh Duy tai ve) thanh bo so do + khung hinh + SRT + so do am thanh.
Chi DOC file nguon, khong sua. Ket qua: E:\\agentcut-tools\\mau\\<id>\\

usage: python -X utf8 -I phan_tich_mau.py <video> <id> [--khung 26] [--no-whisper] [--no-earshot]
Ra: report.json, sheet.jpg (bang khung hinh), lines.srt, tx.json, earshot_measure.txt, earshot_describe.txt, dna.md (bo xuong so do)
Khong nghe/xem duoc nhu nguoi: hinh doc qua sheet.jpg (em xem anh), am thanh qua so do + earshot (goi y chua kiem chung).
"""
import argparse, glob, json, os, re, shutil, subprocess, sys
from PIL import Image

OUT_ROOT = r"E:\agentcut-tools\mau"
SKILLS = os.path.expanduser("~/.claude/skills")
EARSHOT = r"E:\earshot\venv\Scripts\earshot.exe"


def tool(name):
    p = shutil.which(name)
    if p:
        return p
    g = glob.glob(os.path.join(os.environ.get("LOCALAPPDATA", ""), "Microsoft", "WinGet", "Packages", "Gyan.FFmpeg*", "*", "bin", name + ".exe"))
    if g:
        return g[0]
    sys.exit("khong thay " + name)


FFMPEG, FFPROBE = tool("ffmpeg"), tool("ffprobe")


def run(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", **kw)


def ts(t):
    h, r = divmod(int(t * 1000), 3600000)
    m, r = divmod(r, 60000)
    s, ms = divmod(r, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("id")
    ap.add_argument("--khung", type=int, default=26)
    ap.add_argument("--no-whisper", action="store_true")
    ap.add_argument("--no-earshot", action="store_true")
    a = ap.parse_args()
    if not os.path.exists(a.video):
        sys.exit("khong thay file: " + a.video)
    out = os.path.join(OUT_ROOT, a.id)
    os.makedirs(os.path.join(out, "fr"), exist_ok=True)
    rep = {"id": a.id, "nguon": a.video}

    # 1) thong tin
    j = json.loads(run([FFPROBE, "-v", "error", "-show_streams", "-show_format", "-of", "json", a.video]).stdout)
    v = next(s for s in j["streams"] if s["codec_type"] == "video")
    au = next((s for s in j["streams"] if s["codec_type"] == "audio"), None)
    dur = float(j["format"]["duration"])
    rot = 0
    for sd in v.get("side_data_list", []) or []:
        rot = sd.get("rotation", rot)
    rep.update(dai_giay=round(dur, 2), rong=v["width"], cao=v["height"], xoay=rot, fps=v.get("r_frame_rate"),
               co_am_thanh=bool(au), dung_luong_mb=round(os.path.getsize(a.video) / 1048576, 1))

    # 2) bang khung hinh
    fps = a.khung / dur
    for f in glob.glob(os.path.join(out, "fr", "*.jpg")):
        os.remove(f)
    run([FFMPEG, "-v", "error", "-y", "-i", a.video, "-vf", f"fps={fps:.5f},scale=216:-1", "-q:v", "5", os.path.join(out, "fr", "f_%02d.jpg")])
    fr = sorted(os.listdir(os.path.join(out, "fr")))
    cols, W, H = 9, 216, 384
    rows = (len(fr) + cols - 1) // cols
    im = Image.new("RGB", (cols * W, rows * H), (20, 20, 20))
    for i, n in enumerate(fr):
        im.paste(Image.open(os.path.join(out, "fr", n)).convert("RGB").resize((W, H)), ((i % cols) * W, (i // cols) * H))
    im.save(os.path.join(out, "sheet.jpg"), quality=80)
    rep["khung_hinh"] = {"so_khung": len(fr), "moi_khung_giay": round(dur / max(1, len(fr)), 2)}

    # 3) cu cat (scene change)
    r = run([FFMPEG, "-i", a.video, "-vf", "select='gt(scene,0.30)',showinfo", "-an", "-f", "null", "-"])
    cuts = [round(float(x), 1) for x in re.findall(r"pts_time:([\d.]+)", r.stderr)]
    rep["cat_canh"] = {"so_cu_cat_ro": len(cuts), "moc": cuts, "ghi_chu": "chi bat cu cat thay doi manh; cac canh gan giong nhau co the khong duoc dem, doc them sheet.jpg"}

    # 4) muc to (stereo that, khong -ac 1)
    if au:
        t = run([FFMPEG, "-hide_banner", "-nostats", "-i", a.video, "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"]).stderr
        g = lambda p: (re.findall(p, t) or [None])[-1]
        rep["am_thanh"] = {"lufs": g(r"I:\s+(-?[\d.]+) LUFS"), "lra": g(r"LRA:\s+(-?[\d.]+) LU"), "dinh_dbfs": g(r"Peak:\s+(-?[\d.]+) dBFS"),
                           "chuan": "-14 LUFS la muc video cua kenh; thap hon nhieu thi nghe nho"}

    # 5) loi + SRT
    segs = []
    if au and not a.no_whisper:
        wavd = os.path.join(out, "aud")
        os.makedirs(wavd, exist_ok=True)
        wav = os.path.join(wavd, a.id + ".wav")
        run([FFMPEG, "-v", "error", "-y", "-i", a.video, "-vn", "-af", "pan=mono|c0=0.5*c0+0.5*c1", "-ar", "16000", wav])
        tr = os.path.join(SKILLS, "dung-video-dao", "scripts", "transcribe.py")
        run([sys.executable, "-X", "utf8", "-I", tr, os.path.join(out, "tx"), wav])
        tj = os.path.join(out, "tx", a.id + ".json")
        if os.path.exists(tj):
            shutil.copy(tj, os.path.join(out, "tx.json"))
            segs = json.load(open(tj, encoding="utf-8"))["segments"]
            with open(os.path.join(out, "lines.srt"), "w", encoding="utf-8") as f:
                for i, s in enumerate(segs, 1):
                    f.write(f"{i}\n{ts(s['start'])} --> {ts(s['end'])}\n{s['text']}\n\n")
            words = sum(len(s["text"].split()) for s in segs)
            speech = sum(s["end"] - s["start"] for s in segs)
            hook = " ".join(s["text"] for s in segs if s["start"] < 3.3)
            rep["loi"] = {"so_doan": len(segs), "so_chu": words, "chu_moi_giay_noi": round(words / max(speech, 0.1), 2),
                          "ty_le_co_loi": round(speech / dur, 2), "hook_3_giay": hook,
                          "canh_bao": "Whisper hay bia 'Hay subscribe cho kenh...' o cho im va nghe sai ten rieng: kiem tra doan cuoi va ten"}

    # 6) earshot
    if au and not a.no_earshot and os.path.exists(EARSHOT):
        env = dict(os.environ, EARSHOT_HOME=r"E:\earshot\hf", EARSHOT_THREADS="3", HF_HUB_DISABLE_SYMLINKS_WARNING="1")
        for cmd, fn in (("measure", "earshot_measure.txt"), ("describe", "earshot_describe.txt")):
            args = [EARSHOT, cmd, a.video] + (["--music"] if cmd == "measure" else [])
            r = subprocess.run(args, capture_output=True, text=True, encoding="utf-8", errors="replace", env=env)
            open(os.path.join(out, fn), "w", encoding="utf-8").write(r.stdout)
        rep["earshot"] = "xem earshot_measure.txt, earshot_describe.txt (nhan mood, the loai chi la goi y chua kiem chung)"

    json.dump(rep, open(os.path.join(out, "report.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    # 7) bo xuong dna.md
    c = rep["cat_canh"]
    md = [f"# DNA: {a.id}", "", f"- Nguon: `{a.video}`", f"- Dai {rep['dai_giay']} s, {rep['rong']}x{rep['cao']} (xoay {rep['xoay']}), {rep['dung_luong_mb']} MB",
          f"- Cu cat ro: {c['so_cu_cat_ro']} (khoang 1 cu / {dur / max(1, c['so_cu_cat_ro']):.1f} s); khung hinh doc them tu `sheet.jpg`"]
    if "am_thanh" in rep:
        m = rep["am_thanh"]
        md.append(f"- Am thanh: {m['lufs']} LUFS, LRA {m['lra']} LU, dinh {m['dinh_dbfs']} dBFS")
    if "loi" in rep:
        l = rep["loi"]
        md += [f"- Loi: {l['so_doan']} doan, {l['chu_moi_giay_noi']} chu/giay khi noi, {int(l['ty_le_co_loi'] * 100)}% thoi luong co loi", f"- Hook 3 giay dau: {l['hook_3_giay']}"]
    md += ["", "## Em doc them (dien tay sau khi xem sheet.jpg va dong SRT)",
           "| Lop | Nhan xet |", "|---|---|", "| Cau truc / nhip | |", "| Hook (hinh, loi, chu) | |", "| Chu tren hinh | |",
           "| Hinh | |", "| SFX | |", "| Nhac | |", "| Cau chot | |"]
    open(os.path.join(out, "dna.md"), "w", encoding="utf-8").write("\n".join(md))
    print(json.dumps({k: rep[k] for k in rep if k not in ("cat_canh",)}, ensure_ascii=False, indent=1))
    print("ra:", out)


if __name__ == "__main__":
    main()
