"""Hàm dùng chung cho các script vlog-cut."""
import json, os, re, subprocess, sys

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except Exception:
        pass

# câu Whisper hay bịa ở đoạn im lặng / nhạc -> bỏ khỏi lời thoại
HALLU = ("subscribe", "đăng ký kênh", "đăng kí cho kênh", "ủng hộ kênh", "theo dõi", "Hẹn gặp lại các bạn trong những video",
         "Ghiền Mì Gõ", "La La School", "lalaschool")
VIDEO_EXT = (".mp4", ".mov", ".mkv", ".m4v")


def stem(path):
    return os.path.splitext(os.path.basename(path))[0]


def list_videos(paths):
    """Nhận file hoặc thư mục, trả danh sách file video (bỏ .LRF proxy) sắp theo tên."""
    out = []
    for p in paths:
        if os.path.isdir(p):
            out += [os.path.join(p, f) for f in sorted(os.listdir(p)) if f.lower().endswith(VIDEO_EXT)]
        elif p.lower().endswith(VIDEO_EXT):
            out.append(p)
    return out


def proxy_of(path):
    """DJI có file .LRF (bản nhẹ) cạnh .MP4 -> dùng để đọc nhanh."""
    p = os.path.splitext(path)[0] + ".LRF"
    return p if os.path.exists(p) else path


def probe(path):
    """Trả (dài, rộng, cao) SAU khi xoay (iPhone .MOV lưu ngang + cờ xoay)."""
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                        "stream=width,height:stream_side_data=rotation:format=duration", "-of", "json", path],
                       capture_output=True, text=True, encoding="utf-8")
    d = json.loads(r.stdout)
    s = d["streams"][0]
    w, h = s["width"], s["height"]
    rot = 0
    for sd in s.get("side_data_list", []) or []:
        if "rotation" in sd:
            rot = int(sd["rotation"])
    if abs(rot) % 180 == 90:
        w, h = h, w
    return float(d["format"]["duration"]), w, h


def load_transcript(tx_dir, clip):
    p = os.path.join(tx_dir, clip + ".json")
    if not os.path.exists(p):
        return []
    return [s for s in json.load(open(p, encoding="utf-8")) if not any(b.lower() in s["text"].lower() for b in HALLU)]


def words(tx_dir, clip):
    return [w for s in load_transcript(tx_dir, clip) for w in s["words"]]


def clip_of(c):
    """Mã clip để tra lời thoại: 'clip' nếu có, không thì tên file gốc."""
    return c.get("clip") or stem(c["file"])


def mmss(t):
    m, s = divmod(t, 60)
    return f"{int(m)}:{s:04.1f}"


def load_json(p):
    return json.load(open(p, encoding="utf-8"))


def save_json(obj, p):
    json.dump(obj, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
