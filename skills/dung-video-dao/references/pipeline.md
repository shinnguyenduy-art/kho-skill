# Bộ công cụ & lỗi đã gặp

Gốc: `E:\agentcut-tools` (bản sao script trong skill này ở `scripts/`, nhưng script dùng đường dẫn tuyệt đối tới E:).
- `py/` faster-whisper + CUDA libs (RTX 3050, model large-v3 ở `models/`). Chạy: `PYTHONIOENCODING=utf-8 TMP=E:/agentcut-tools/tmp python -I scripts/transcribe.py <out_dir> <file...>`
- `py2/` pycapcut 0.0.4 + Pillow (`sys.path.insert(0,"E:/agentcut-tools/py2")`).
- `tx/` lời (json: segments→words w/s/e), `en/` năng lượng 20 ms (`energy.py <video> <out.json>`), `specs/<id>.json` (src, tx, en, keep, drop, out), `specs/scenes.json` (màn chữ nhảy + "comment" cho dạng 2), `out/<id>.segs.json` (đoạn giữ).
- Script: transcribe, energy, cut (luật cắt sát lời: pad 60/90 ms, nghỉ cuối câu 0,28 s, giữa câu 0,14 s, không cắt vào tiếng còn vang, nối chữ liền kề), retx/splice_tx (chép lại 1 đoạn), qc_audio, contact (bảng ảnh), draft (bản tin/rep comment/phỏng vấn), bubble (ô bình luận), xinviec_draft (2 góc), story2_draft (1 góc + sáng tạo ngắn), story_draft (phóng sự), duet_draft, vo_assets/vo_shots/vo_draft2 (sự thật KCN), fixmeta, inspect_draft.
- Font: `fonts/` Anton, Be Vietnam Pro (CapCut không có Be Vietnam Pro → Montserrat). Âm: `assets/` chu-chinh (11091), pac, nhac-1107.
- Plugin gốc (luật chi tiết): `plugins/` trong skill = cat-sat-loi 1.1.5, nhay-text 1.0.0, QC-Ban-Tin 1.1.1 (giải nén .agentcut là zip, đọc manifest.json).

## Lỗi đã gặp → cách xử lý
- pycapcut dùng chung 1 draft_id cho mọi draft và thiếu `Timelines/` → CapCut không mở → luôn `fixmeta.py`.
- ffmpeg in đường dẫn có dấu → `subprocess(..., encoding="utf-8", errors="replace")`.
- Python in tiếng Việt lỗi cp1252 → `PYTHONIOENCODING=utf-8`.
- `create_draft(allow_replace=True)` = xóa thư mục → chỉ dùng cho project em vừa tạo và anh chưa mở.
- File render qua overlay nền trắng: khung đầu trắng → `trim=start_frame=2` (tránh "chớp trắng").
- Clip iPhone 1920×1080 rotation -90: chuyển `scale=1080:1920` trước khi đưa vào pycapcut.
- Một số clip có audio start_time 0,56 s → mọi mốc lệch → chuẩn hóa trước.
- Phụ đề trùng nhau → mỗi dòng kết thúc trước dòng sau; sửa chữ nghe nhầm ở mức từng chữ trước khi chia dòng.
- Thao tác CapCut bằng computer-use: HoloDock/HoloToast/Zalo hay chiếm cửa sổ → `open_application CapCut` trước; về trang chủ: Menu (87,13) → "Quay lại trang chủ".
