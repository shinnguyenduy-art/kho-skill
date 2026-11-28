"""Đóng gói một skill thành file zip để gửi team hoặc cài máy khác.

Chạy (python hệ thống, nhớ -I):
    python -I dong_goi.py <thư mục skill> [file kèm ...] --out <file.zip>

- Zip có một thư mục gốc mang tên skill. File kèm (PDF, mẫu Word, README) nằm cạnh SKILL.md trong thư mục đó;
  file kèm trùng tên với file đã có trong skill thì bỏ qua.
- Bỏ qua evals/, __pycache__/, .git/, thư mục *-workspace, file .pyc và file khoá của Word (~$*).
- In danh sách file trong zip để đối chiếu với README.
"""
import argparse
import os
import sys
import zipfile

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass

SKIP_DIRS = {"evals", "__pycache__", ".git"}


def main():
    ap = argparse.ArgumentParser(description="Đóng gói skill thành zip")
    ap.add_argument("skill", help="thư mục skill (có SKILL.md)")
    ap.add_argument("extra", nargs="*", help="file kèm: PDF, mẫu Word, README...")
    ap.add_argument("--out", required=True, help="file zip ra")
    a = ap.parse_args()

    skill = os.path.abspath(a.skill)
    name = os.path.basename(skill.rstrip("\\/"))
    if not os.path.isfile(os.path.join(skill, "SKILL.md")):
        sys.exit(f"Không thấy SKILL.md trong {skill}")
    out = os.path.abspath(a.out)
    os.makedirs(os.path.dirname(out), exist_ok=True)

    names = set()
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for root, dirs, files in os.walk(skill):
            dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS and not d.endswith("-workspace"))
            for f in sorted(files):
                if f.endswith(".pyc") or f.startswith("~$"):
                    continue
                path = os.path.join(root, f)
                if os.path.abspath(path) == out:
                    continue
                arc = f"{name}/{os.path.relpath(path, skill).replace(os.sep, '/')}"
                z.write(path, arc)
                names.add(arc)
        for e in a.extra:
            if not os.path.isfile(e):
                sys.exit(f"Không thấy file kèm: {e}")
            arc = f"{name}/{os.path.basename(e)}"
            if arc in names:
                print(f"Bỏ qua file kèm trùng tên: {os.path.basename(e)}")
                continue
            z.write(e, arc)
            names.add(arc)

    with zipfile.ZipFile(out) as z:
        infos = z.infolist()
        for i in infos:
            print(f"{i.file_size:>10,}  {i.filename}")
    print(f"\n{len(infos)} file -> {out} ({os.path.getsize(out) / 1e6:.2f} MB)")


if __name__ == "__main__":
    main()
