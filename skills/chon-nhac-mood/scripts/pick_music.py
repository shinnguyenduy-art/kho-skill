"""Xep hang nhac theo mood tu catalog.json, do muc to that, tinh he so volume cho CapCut.

Chay:  python -X utf8 -I pick_music.py --mood am --target-sec 45 [--co-vo] [--top 8] [--out FILE]
Doc cache CapCut (chi doc), khong chep nhac ra ngoai, khong dong goi.
Khong nghe duoc: thu hang la theo so do. Anh nghe va duyet cuoi.
"""
import argparse, glob, json, math, os, re, shutil, subprocess, sys

CACHE = os.path.join(os.environ.get("LOCALAPPDATA", ""), "CapCut", "User Data", "Cache", "music")
BANK = r"E:\agentcut-tools\music_bank"

# ho so mood: (bpm_min, bpm_max, centroid_toi_da, dyn_toi_da, onset_toi_da, mo_ta)
MOOD = {
    "diu": (60, 95, 1800, 4.5, 3.0, "diu, nen, it nhip: cam nang can nghe ro loi va chu"),
    "am": (70, 105, 2300, 5.5, 4.0, "am, tin cay: tuyen dung, quyen loi, ky tuc"),
    "sang": (100, 135, 4200, 6.5, 6.0, "tuoi sang, nang dong: gioi thieu, mo dau, loi khuyen vui"),
    "gap": (120, 150, 5200, 7.5, 8.0, "gap, don: nhac nho, deadline, canh bao nhe"),
}


# tam mood: (bpm, do sang Hz) va so not nhan/giay mong muon
CENTER = {"diu": (80, 1200), "am": (88, 1700), "sang": (115, 2800), "gap": (132, 3200)}
OC = {"diu": 2.0, "am": 3.0, "sang": 4.0, "gap": 5.5}


def tool(name):
    p = shutil.which(name)
    if p:
        return p
    g = glob.glob(os.path.join(os.environ.get("LOCALAPPDATA", ""), "Microsoft", "WinGet", "Packages", "Gyan.FFmpeg*", "*", "bin", name + ".exe"))
    if g:
        return g[0]
    sys.exit("khong thay " + name)


FFMPEG = tool("ffmpeg")


def lufs(path, secs=90):
    """Do muc to tich hop (LUFS) tren stereo that, KHONG ep mono."""
    r = subprocess.run([FFMPEG, "-nostats", "-t", str(secs), "-i", path, "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True)
    t = r.stderr
    i = re.findall(r"I:\s+(-?\d+\.\d+) LUFS", t)
    p = re.findall(r"Peak:\s+(-?\d+\.\d+) dBFS", t)
    return (float(i[-1]) if i else None), (float(p[-1]) if p else None)


def score(v, prof, mood):
    bmin, bmax, cmax, dmax, omax, _ = prof
    s = 0.0
    b = v["bpm"]
    if b < bmin:
        s += (bmin - b) / 15
    elif b > bmax:
        s += (b - bmax) / 15
    if v["centroid_hz"] > cmax:
        s += (v["centroid_hz"] - cmax) / 800
    if v["dyn_db"] > dmax:
        s += (v["dyn_db"] - dmax) / 2
    if v["onset_per_s"] > omax:
        s += (v["onset_per_s"] - omax) / 2
    # gan tam mood hon thi diem thap hon (tranh hang loat bai cung 0 diem)
    bc, cc = CENTER[mood]
    s += abs(b - bc) / 40 + abs(v["centroid_hz"] - cc) / 3000 + abs(v["onset_per_s"] - OC[mood]) / 12
    if v["centroid_hz"] < 400:
        s += 1.5                                # qua toi: tieng tram hoac nhieu, khong phai nhac nen
    if v["dyn_db"] < 1.0:
        s += 1.0                                # phang lì: giong am thanh moi truong hon nhac
    s += max(0, v["voc_hint"] - 0.78) * 6      # nhieu nang luong dai giong noi: de co loi
    s += max(0, 0.15 - v["bpm_conf"]) * 3      # nhip khong ro
    s += max(0, v["intro_s"] - 4) / 4          # mo dau lang qua lau
    return round(s, 2)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mood", required=True, choices=sorted(MOOD))
    ap.add_argument("--target-sec", type=float, required=True, help="do dai video; bai phai dai hon it nhat 2 giay")
    ap.add_argument("--co-vo", action="store_true", help="video co giong doc: nhac nen thap hon giong >= 12 LU")
    ap.add_argument("--top", type=int, default=8)
    ap.add_argument("--bank", default=BANK, help="thu muc co catalog.json")
    ap.add_argument("--out", default="")
    a = ap.parse_args()
    a.out = a.out or os.path.join(a.bank, "music_pick.json")
    cat = json.load(open(os.path.join(a.bank, "catalog.json"), encoding="utf-8"))
    prof = MOOD[a.mood]
    cand = []
    for name, v in cat.items():
        if "bpm" not in v or v["dur"] < a.target_sec + 2:
            continue
        cand.append((score(v, prof, a.mood), name, v))
    cand.sort(key=lambda t: t[0])
    print(f"mood '{a.mood}': {prof[5]}")
    print(f"{len(cand)} bai du dai (>= {a.target_sec + 2:.0f} s), lay {a.top} bai diem thap nhat\n")
    # muc dich: co giong -> nhac dung mot minh o -27 LUFS (thap hon giong -14 khoang 13 LU); khong giong -> -14
    target = -27.0 if a.co_vo else -14.0
    picks = []
    for sc, name, v in cand[: a.top]:
        path = os.path.join(CACHE, name)
        l, pk = lufs(path)
        if l is None:
            continue
        gain = target - l
        vol = round(10 ** (gain / 20), 3)
        # cua so nghe chi gioi han bang dinh: bao neu he so lam dinh vuot -1 dBFS
        peak_after = (pk + gain) if pk is not None else None
        picks.append({
            "file": name, "diem": sc, "dai_giay": v["dur"], "bpm": v["bpm"], "do_sang_hz": v["centroid_hz"],
            "dyn_db": v["dyn_db"], "voc_hint": v["voc_hint"], "dau_lang_s": v["intro_s"],
            "lufs_goc": l, "dinh_goc_dbfs": pk, "lufs_dich": target, "volume_capcut": vol,
            "bat_dau_s": 0, "fade_ra_s": 1.5,
            "canh_bao": ([] if peak_after is None or peak_after <= -1 else ["dinh sau chinh vuot -1 dBFS"])
                        + (["co the co loi (voc_hint cao): anh nghe"] if v["voc_hint"] > 0.85 else []),
        })
        print(f"  {name[:14]}..  diem {sc:5.2f}  {v['dur']:6.1f}s  {v['bpm']:5.1f} bpm  "
              f"sang {v['centroid_hz']:4d} Hz  goc {l:6.1f} LUFS  -> volume {vol}")
    json.dump({"mood": a.mood, "target_sec": a.target_sec, "co_vo": a.co_vo, "luu_y": "chua ai nghe; anh duyet cuoi",
               "picks": picks}, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"\nghi {len(picks)} bai vao {a.out}")


if __name__ == "__main__":
    main()
