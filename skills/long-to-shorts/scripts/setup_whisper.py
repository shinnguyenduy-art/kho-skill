"""Cài Whisper chạy trên máy (một lần). Tạo venv ở %LOCALAPPDATA%/vlog-cut/whisper-venv.
Chạy: python setup_whisper.py      -> in ra đường dẫn python của venv
Có GPU NVIDIA thì chạy GPU (nhanh), không có thì tự chuyển CPU.
"""
import os, subprocess, sys, venv
try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

base = os.path.join(os.environ.get("LOCALAPPDATA", os.path.expanduser("~")), "vlog-cut", "whisper-venv")
py = os.path.join(base, "Scripts" if os.name == "nt" else "bin", "python.exe" if os.name == "nt" else "python")
if not os.path.exists(py):
    print("Tạo venv:", base, flush=True)
    venv.create(base, with_pip=True)
r = subprocess.run([py, "-c", "import faster_whisper"], capture_output=True)
if r.returncode:
    print("Cài faster-whisper + thư viện CUDA (vài phút)...", flush=True)
    subprocess.run([py, "-m", "pip", "install", "-q", "faster-whisper", "nvidia-cublas-cu12", "nvidia-cudnn-cu12==9.*"], check=True)
print("WHISPER_PY=" + py)
