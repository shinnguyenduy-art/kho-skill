---
name: dung-video-dao
description: Dựng video ngắn tiếng Việt cho kênh tuyển dụng KCN (Tri Thức Việt) thành project CapCut draft có thể sửa tiếp, theo các kiểu anh Duy đã duyệt - bản tin (dạng 1), rep comment (dạng 2), phỏng vấn (dạng 3), style sự thật KCN, style xin việc, style duet, skill sáng tạo. Use when the user gives .MOV/.mp4 clips (or an ElevenLabs voiceover) and says "cut", "dựng", "dạng 1/2/3", "bản tin", "rep comment", "phỏng vấn", "sự thật KCN", "xin việc", "duet", "sáng tạo", "học style mới", or asks to edit/cut/add text/hook to a CapCut project.
---

# Dựng video "-Dao" (CapCut draft)

Mọi video ra **project CapCut draft** (không xuất mp4 cứng) trong `E:\capcut\CapCut Drafts`, tên kết thúc bằng **đuôi theo người nói**: `-Dao` (mặc định, clip của Dao) hoặc `-Huyền` (thư mục/clip "Huyền"); clip để theo thư mục ("bản tin Dao", "bản tin Huyền", "phỏng vấn") thì mỗi clip 1 video, kiểu theo tên thư mục, khung 1080×1920 (9:16), giọng ~-14 LUFS. Trả lời anh Duy bằng tiếng Việt, xưng "em".

## Chọn kiểu
| Anh nói | Đọc file |
|---|---|
| dạng 1 / bản tin | references/ban-tin.md |
| dạng 2 / rep comment | references/rep-comment.md |
| dạng 3 / phỏng vấn | references/phong-van.md |
| style sự thật KCN (có file ElevenLabs) | references/su-that-kcn.md |
| style xin việc (tiểu phẩm phỏng vấn hài, 1 hoặc 2 góc) | references/xin-viec.md |
| style duet (selfie + lớp phủ) | references/duet.md |
| sáng tạo (clip thô, không kịch bản) | references/sang-tao.md |
| học style mới (gửi video mẫu) | references/hoc-style.md |
Không rõ kiểu nào → hỏi một câu. Nhiều clip: hỏi/khẳng định clip nào thành video nào trước khi dựng ("3 clip là 1 video" ≠ "mỗi clip 1 video").

## Quy trình chung (mọi kiểu) — chi tiết trong references/pipeline.md
1. Kiểm tra clip: `ffprobe` thời lượng, xoay (-90 → chuyển 1080×1920 mp4), **audio start_time ≠ 0 thì lệch tiếng** → tạo mp4 `aresample=async=1:first_pts=0` rồi mới chép lời.
2. Chép lời Whisper (`scripts/transcribe.py`), đo năng lượng (`scripts/energy.py`), bảng ảnh xem nhanh khi nhiều clip (`scripts/contact.py`).
3. Whisper hay **bịa "Hãy subscribe cho kênh…/Ghiền Mì Gõ/La La School"** khi tiếng nhỏ/ồn/hết lời → chép lại đoạn đó (`scripts/splice_tx.py`, có lọc ồn + VAD + initial_prompt ngữ cảnh).
4. Quyết định chỗ cắt theo luật của kiểu → cắt (`scripts/cut.py`, có chặn cắt vào chỗ còn tiếng nói).
5. **QC lời**: ghép tiếng bản cắt rồi chép lại (`scripts/qc_audio.py`) — không mất chữ, con số, tên công ty.
6. Tạo draft (script theo kiểu) rồi **luôn chạy `scripts/fixmeta.py "<tên>"`** (draft_id riêng + thư mục Timelines, thiếu là CapCut không mở được).
7. Báo anh: bảng project/thời lượng/chỗ cắt, chữ em đoán (tên công ty, địa danh), việc chưa kiểm tra.

## Luật an toàn
- **Không tạo lại project anh đã sửa.** Trước khi ghi: xem `.locked` (đang mở) và `tm_draft_modified` trong `%LOCALAPPDATA%\CapCut\User Data\Projects\com.lveditor.draft\root_meta_info.json`. Đã sửa → sao lưu vào `E:\agentcut-tools\backup\<giờ>` rồi sửa thẳng JSON (`Timelines/*/draft_content.json` và `draft_content.json`). Đang mở → nhờ anh "Menu → Quay lại trang chủ".
- File media đang được CapCut giữ thì không ghi đè được → render bản mới bên cạnh, đợi anh về trang chủ rồi đổi tên.
- Màu: không tự chỉnh màu file gốc trừ khi anh bảo; bộ lọc anh thêm trong CapCut là của anh.
- Ổ C từng đầy: mọi thứ nặng (model, pip, tmp, render) để trên `E:\agentcut-tools`.
- Video tải về (TikTok…) chỉ học cách dựng, không chép logo/tên kênh người khác. Người ngoài lộ mặt trong chuyện tranh chấp → nhắc làm mờ, lời lẽ trung lập.
