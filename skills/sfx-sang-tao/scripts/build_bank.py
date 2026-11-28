"""Lập kho SFX đa dạng từ thư mục cache nhạc/âm thanh của CapCut trên máy anh Duy.
CapCut tải hiệu ứng về %LOCALAPPDATA%\\CapCut\\User Data\\Cache\\music (tên file là mã băm, không có tên).
Script quét, đo đặc tính từng file ngắn (<= 4 s), phân loại gần đúng theo số đo, rồi xuất:
  E:/agentcut-tools/sfx_bank/catalog_raw.json   đặc tính từng file
  E:/agentcut-tools/sfx_bank/catalog_kind.json  chia theo loại: pop, whoosh, ding, hit, riser
Phân loại bằng số đo, KHÔNG phải nghe: phải xem phổ (spectrogram) hoặc nghe thử trước khi dùng.
Bước chọn: đưa danh sách tên file đã duyệt vào bank.json (xem SKILL.md), rồi chạy với --pick.

usage:
  python -X utf8 -I build_bank.py scan            # quét + phân loại (vài phút, dùng 8 luồng)
  python -X utf8 -I build_bank.py pick bank_picks.json   # chép các file đã chọn vào sfx_bank/files, ghi bank.json
bank_picks.json: {"pop": ["<mã>.mp3", ...], "whoosh": [...], "ding": [...], "hit": [...], "riser": [...]}

Giấy phép: âm thanh trong cache thuộc thư viện của CapCut, chỉ dùng trong project CapCut của anh.
KHÔNG đóng gói chúng vào file skill để chia sẻ.
"""
import os, sys, json, subprocess, shutil
import numpy as np
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.expandvars(r"%LOCALAPPDATA%\CapCut\User Data\Cache\music")
OUT = "E:/agentcut-tools/sfx_bank"
SR = 22050

def probe(f):
    try:
        o = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                            os.path.join(ROOT, f)], capture_output=True, text=True, timeout=20).stdout.strip()
        return f, float(o)
    except Exception:
        return f, None

def feat(item):
    f, d = item
    try:
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(ROOT, f), "-ac", "1", "-ar", str(SR),
                              "-f", "f32le", "-"], capture_output=True, timeout=30).stdout
        x = np.frombuffer(raw, np.float32)
        if len(x) < 512 or np.abs(x).max() < 1e-4: return None
        hop = int(SR * 0.01); n = len(x) // hop
        env = np.sqrt((x[:n * hop].reshape(n, hop) ** 2).mean(1) + 1e-12)
        edb = 20 * np.log10(env + 1e-9); top = edb.max(); ip = int(np.argmax(edb))
        att = int(np.argmax(edb >= top - 3)) * 0.01
        below = np.where(edb[ip:] < top - 20)[0]
        dec = (below[0] if len(below) else n - ip) * 0.01
        a, b = max(0, ip - 5), min(n, ip + 40)
        seg = x[a * hop:b * hop]; S = np.abs(np.fft.rfft(seg * np.hanning(len(seg)))) + 1e-9
        fr = np.fft.rfftfreq(len(seg), 1 / SR)
        t3 = max(1, n // 3)
        return dict(file=f, dur=round(d, 2), peak=round(20 * np.log10(float(np.abs(x).max())), 1), loud=round(float(top), 1),
                    att=round(att, 2), dec=round(dec, 2), cen=round(float((S * fr).sum() / S.sum())),
                    flat=round(float(np.exp(np.log(S).mean()) / S.mean()), 3),
                    trend=round(float(edb[-t3:].mean() - edb[:t3].mean()), 1),
                    act=round(float((edb > top - 30).sum() * 0.01), 2), ton=round(float(S.max() / S.mean()), 1),
                    tail_db=round(float(edb[-3:].mean() - top), 1))
    except Exception:
        return None

def kind(c):
    d, att, dec, cen, flat, ton, trend, act, loud, tail = (c[k] for k in ("dur", "att", "dec", "cen", "flat", "ton", "trend", "act", "loud", "tail_db"))
    if loud < -38 or (tail > -12 and d > 0.5): return None
    if d >= 1.0 and trend >= 6 and att >= 0.4 and flat > 0.05: return "riser"
    if d <= 0.7 and att <= 0.04 and dec <= 0.3 and cen >= 800: return "pop"
    if ton >= 30 and flat < 0.08 and dec >= 0.5 and cen >= 1200 and d <= 3.5: return "ding"
    if flat >= 0.12 and 0.35 <= d <= 2.2 and act >= 0.3 and att >= 0.06 and cen >= 900: return "whoosh"
    if cen <= 1300 and att <= 0.04 and 0.3 <= dec <= 2.6 and flat < 0.25: return "hit"
    return None

def scan():
    os.makedirs(OUT, exist_ok=True)
    files = [f for f in os.listdir(ROOT) if f.lower().endswith(".mp3") and os.path.getsize(os.path.join(ROOT, f)) < 260_000]
    print("mp3 < 260KB:", len(files), flush=True)
    with ThreadPoolExecutor(8) as ex: durs = list(ex.map(probe, files))
    short = [(f, d) for f, d in durs if d is not None and 0.05 <= d <= 4.0]
    print("<= 4s:", len(short), flush=True)
    with ThreadPoolExecutor(8) as ex: res = [r for r in ex.map(feat, short) if r]
    json.dump(res, open(OUT + "/catalog_raw.json", "w"))
    by = {}
    for c in res:
        k = kind(c)
        if k: c["kind"] = k; by.setdefault(k, []).append(c)
    json.dump(by, open(OUT + "/catalog_kind.json", "w"))
    print({k: len(v) for k, v in by.items()}, "trên", len(res))

def pick(path):
    picks = json.load(open(path, encoding="utf-8"))
    os.makedirs(OUT + "/files", exist_ok=True)
    bank = {}
    for k, names in picks.items():
        bank[k] = []
        for i, n in enumerate(names, 1):
            dst = f"{OUT}/files/{k}_{i:02d}.mp3"
            shutil.copy2(os.path.join(ROOT, n), dst)
            bank[k].append(dst)
    json.dump(bank, open(OUT + "/bank.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print({k: len(v) for k, v in bank.items()}, "-> bank.json")

if __name__ == "__main__":
    if len(sys.argv) >= 2 and sys.argv[1] == "scan": scan()
    elif len(sys.argv) >= 3 and sys.argv[1] == "pick": pick(sys.argv[2])
    else: sys.exit(__doc__)
