"""Chép lời tiếng Việt có mốc theo video, bằng faster-whisper large-v3 chạy trên card (bộ cài ở E:/agentcut-tools,
dùng chung với dung-video-dao).

Cách dùng (python hệ thống, nhớ -I):
    python -I transcribe.py <video hoặc .wav> [-o loi.txt] [--model large-v3]

Mỗi dòng: [m:ss.s - m:ss.s] lời. Mốc tính theo video gốc. Không có -o thì in ra màn hình.

Ghi chú:
- Đưa thẳng video: script tự tách âm mono 16 kHz (file tạm ở E:/agentcut-tools/tmp vì ổ C hay đầy) và cộng độ lệch
  khi tiếng bắt đầu muộn hơn hình (clip iPhone hay lệch khoảng 0,5 s), để mốc khớp với video.
- Dòng bắt đầu bằng [NGHI BỊA] là câu Whisper hay tự bịa ở đoạn im hoặc ồn ("Hãy subscribe cho kênh", "Ghiền Mì Gõ",
  "La La School"...): nghe lại, không trích.
- Nhiều tiến trình chạy cùng lúc thì xếp hàng dùng card (khoá E:/agentcut-tools/tmp/whisper.lock) để khỏi tràn bộ nhớ card.
- Card lỗi thì tự chuyển sang CPU (int8), chậm hơn nhiều.
- Model mặc định large-v3 (đã tải ở E:/agentcut-tools/models). Model khác phải tải thêm hàng GB: hỏi anh trước.
- Nên dùng -o thay cho "> loi.txt": PowerShell có thể đổi bảng mã khi chuyển hướng.
- Dùng như thư viện (mo_video.py): lock_gpu() giữ card cả loạt, Chep() nạp model một lần, load_audio() và to_lines()
  cho từng file.
"""
import argparse
import glob
import json
import msvcrt
import os
import re
import subprocess
import sys
import tempfile
import time
import wave

ROOT = "E:/agentcut-tools"
LIBS = ROOT + "/py"
MODELS = ROOT + "/models"
TMP = ROOT + "/tmp"

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")  # python -I bỏ qua PYTHONIOENCODING
    except (AttributeError, ValueError):
        pass

if not os.path.isdir(LIBS):
    sys.exit(f"Không thấy bộ chép lời ở {LIBS} (faster-whisper + thư viện CUDA). Hỏi anh trước khi cài lại.")
sys.path.insert(0, LIBS)
for _d in glob.glob(LIBS + "/nvidia/*/bin"):
    os.add_dll_directory(_d)
    os.environ["PATH"] = _d + os.pathsep + os.environ["PATH"]
os.environ.setdefault("HF_HOME", MODELS)

import numpy as np  # noqa: E402  (lấy bản trong LIBS cho khớp faster-whisper)
from faster_whisper import WhisperModel  # noqa: E402

NGHI_BIA = re.compile(
    r"subscribe|đăng ký kênh|ghiền mì gõ|la la school|hẹn gặp lại các bạn|cảm ơn các bạn đã (theo dõi|xem)", re.I)


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")


def audio_offset(path):
    """Số giây tiếng bắt đầu muộn hơn hình (0 nếu file không có hình)."""
    r = run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,start_time", "-of", "json", path])
    start = {}
    for s in json.loads(r.stdout or "{}").get("streams", []):
        kind = s.get("codec_type")
        if kind in ("audio", "video") and kind not in start:
            try:
                start[kind] = float(s.get("start_time") or 0)
            except ValueError:
                start[kind] = 0.0
    return start["audio"] - start["video"] if len(start) == 2 else 0.0


def read_wav(path):
    with wave.open(path) as w:
        if w.getnchannels() != 1 or w.getframerate() != 16000 or w.getsampwidth() != 2:
            return None
        return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768


def load_audio(path):
    """Trả về (âm thanh mono 16 kHz, độ lệch tiếng so với hình)."""
    if path.lower().endswith(".wav"):
        audio = read_wav(path)
        if audio is not None:
            return audio, 0.0
    os.makedirs(TMP, exist_ok=True)
    fd, tmp = tempfile.mkstemp(suffix=".wav", dir=TMP)
    os.close(fd)
    try:
        r = run(["ffmpeg", "-v", "error", "-y", "-i", path, "-vn", "-ac", "1", "-ar", "16000", "-c:a", "pcm_s16le", tmp])
        if r.returncode != 0:
            sys.exit(f"ffmpeg không tách được âm: {r.stderr.strip()[:300]}")
        return read_wav(tmp), audio_offset(path)
    finally:
        os.remove(tmp)


def lock_gpu():
    """Giữ card cho tới khi đóng file trả về; tiến trình khác phải chờ."""
    os.makedirs(TMP, exist_ok=True)
    f = open(TMP + "/whisper.lock", "a+")
    waited = False
    while True:
        try:
            f.seek(0)
            msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
            return f
        except OSError:
            if not waited:
                print("# Card đang bận chép lời khác, xếp hàng chờ...", file=sys.stderr, flush=True)
                waited = True
            time.sleep(2)


class Chep:
    """Nạp model một lần rồi chép nhiều file. Card lỗi thì tự chuyển CPU."""

    def __init__(self, size="large-v3"):
        self.size, self.model, self.device = size, None, None

    def _load(self, device):
        kind = "float16" if device == "cuda" else "int8"
        self.model = WhisperModel(self.size, device=device, compute_type=kind, download_root=MODELS)
        self.device = device

    def __call__(self, audio):
        if self.model is None:
            try:
                self._load("cuda")
            except Exception as e:  # thiếu thư viện CUDA, tràn bộ nhớ card...
                print(f"# Card lỗi ({str(e)[:120]}), chạy CPU, sẽ chậm...", file=sys.stderr, flush=True)
                self._load("cpu")
        try:
            segs, _ = self.model.transcribe(audio, language="vi", beam_size=5, vad_filter=True,
                                            condition_on_previous_text=False)
            return list(segs)
        except Exception as e:
            if self.device != "cuda":
                raise
            print(f"# Card lỗi khi chép ({str(e)[:120]}), chạy lại bằng CPU...", file=sys.stderr, flush=True)
            self._load("cpu")
            return self(audio)


def mmss(t):
    return f"{int(t // 60)}:{t % 60:04.1f}"


def to_lines(segs, off=0.0):
    """Trả về (các dòng "[m:ss.s - m:ss.s] lời", số dòng nghi bịa)."""
    lines, nghi = [], 0
    for s in segs:
        text = s.text.strip()
        flag = ""
        if NGHI_BIA.search(text):
            flag, nghi = "[NGHI BỊA] ", nghi + 1
        lines.append(f"[{mmss(s.start + off)} - {mmss(s.end + off)}] {flag}{text}")
    return lines, nghi


def main():
    ap = argparse.ArgumentParser(description="Chép lời tiếng Việt có mốc theo video")
    ap.add_argument("media", help="video hoặc file .wav")
    ap.add_argument("-o", "--out", help="file lời ra (UTF-8); bỏ trống thì in ra màn hình")
    ap.add_argument("--model", default="large-v3")
    a = ap.parse_args()
    audio, off = load_audio(a.media)
    lock = lock_gpu()
    try:
        chep = Chep(a.model)
        segs = chep(audio)
    finally:
        lock.close()
    lines, nghi = to_lines(segs, off)
    text = "\n".join(lines) + "\n"
    if a.out:
        with open(a.out, "w", encoding="utf-8") as f:
            f.write(text)
    else:
        sys.stdout.write(text)
    device = "card" if chep.device == "cuda" else "CPU"
    print(f"# Xong: {len(lines)} đoạn, chạy {device}, model {a.model}, lệch tiếng {off:+.2f} s, {nghi} dòng nghi bịa",
          file=sys.stderr)


if __name__ == "__main__":
    main()
