---
name: tao-skill-content
description: Tạo skill viết content cho một kênh hoặc dạng video mới từ video mẫu, theo đúng 6 bước đã làm ra ttv-news-content - gom 3–6 video mẫu, mổ 3 lớp (hình, lời, âm thanh), đúc công thức 5 câu, làm thử 1 bài thật cho anh duyệt, đóng skill 4 file, làm slide + mẫu Word + zip. Dùng khi anh Duy đưa video mẫu (kênh mình hoặc kênh làm tốt) và nói "làm skill content cho kênh…", "tạo skill content", "học công thức content từ mấy video này", "đúc công thức", "đóng thành skill", kể cả khi chỉ dán thư mục video và nói muốn làm content giống kênh đó. Cũng dùng khi anh nói "thêm vào skill" để sửa một skill content đã có. Viết content cho một video cụ thể thì dùng skill content của kênh đó (vd ttv-news-content); chỉ phân tích style dựng thì dùng vlog-style-analyzer.
---

# Tạo skill content từ video mẫu

Đi đúng 6 bước đã làm ra `ttv-news-content` (bản đã đóng ở `~/.claude/skills/ttv-news-content`: đọc để thấy đích đến). Mỗi bước kết thúc ở **Xong khi**: chưa đạt thì chưa sang bước sau. Xong mỗi bước, báo anh 1–2 dòng.

## Quy tắc cứng
1. **Mọi quy tắc có gốc**: một mẫu kèm mốc giây (`m7 0:12`) hoặc một lời sửa của anh (`anh sửa 20/11`). Chỉ thấy ở 1 mẫu thì ghi "1 mẫu, cần xác nhận". Lời chưa chép được thì dừng lại hỏi.
2. **Bước 4 là cổng duyệt.** Gửi bài thử xong thì dừng chờ. Anh nói "duyệt", "ok", "chốt" rồi mới đóng skill.
3. **Mỗi lời sửa của anh thành một quy tắc** trong skill, ghi gần nguyên văn kèm ngày.
4. **Mẫu kênh khác chỉ để học cách làm**: lấy cấu trúc, nhịp, công thức. Logo, tên kênh, câu chữ và nội dung của họ để lại.
5. **Đồ nặng để ở ổ E**: `E:\agentcut-tools\skill-lab\<tên tạm>\` (ảnh, lời chép, bài thử, bản nháp skill). Ổ C từng đầy.
6. Xưng "em", gọi "anh". Tiếng Việt có dấu, câu ngắn.

## Bước 1. Gom mẫu (3–6 video)
- Gồm video kênh mình và vài video kênh làm tốt cùng mảng. Cần **ít nhất 3 video cùng dạng** mới thấy khuôn chung. Mẫu phải là file trên máy; anh gửi link thì nhờ anh tải về.
- Hỏi gộp một lần những gì anh chưa nói và mẫu không cho biết (logo TikTok trên mẫu đã nói nền tảng; khi đó ghi giả định, không hỏi). Câu 2 và 3 là hai chỗ anh đã phải sửa khi làm TTV News:
  1. Kênh nào, đăng ở đâu, dạng video nào, khán giả là ai?
  2. Skill chỉ viết chữ hay dựng luôn?
  3. Kịch bản có cần phần edit theo mốc (chữ, B-roll, âm thanh) không?
  4. Video thật nào để làm thử ở bước 4?
- Lập bảng mẫu `| # | File | Kênh | Nhà / tham khảo | Dạng | Dài |` (lấy từ `tong_hop.md` sau bước 2). Mẫu lẫn nhiều dạng thì chia nhóm và hỏi anh làm dạng nào trước.
- **Xong khi**: bảng có từ 3 video cùng dạng (hoặc anh đồng ý làm với ít hơn, ghi "công thức yếu, ít mẫu" vào bước 3) và 4 câu trên đã có câu trả lời.

## Bước 2. Mổ video 3 lớp
```
python -I scripts/mo_video.py E:\agentcut-tools\skill-lab\<tên tạm>\mo <video1> <video2> ...
```
Mỗi video ra ảnh hook (10 giây đầu, 2 khung/giây), ảnh ghép cả video (1 khung/giây, có mốc giây), lời chép `loi.txt`, số đo `so_do.json` và **phiếu mổ** `phieu.md` đã điền sẵn số đo. Điền nốt phiếu cho từng mẫu:

| Lớp | Lấy ra | Từ đâu |
|---|---|---|
| Hình | bố cục, khung, chữ trên màn hình, nhịp cắt, B-roll | `hook.jpg`, mọi `sheet_*.jpg`, số bước nhảy hình |
| Lời | nội dung, câu hook, câu đắt, giọng văn | `loi.txt` (sửa lỗi nghe nhầm, ghi chỗ đoán) |
| Âm thanh | nhạc, SFX, lúc đổi nhạc, độ to, cú chốt | earshot nếu chạy được; không thì `so_do.json` và ghi "chưa nghe" |

Cách xem từng lớp và các lỗi đo hay gặp: `references/mo-video.md`.
- **Xong khi**: mọi mẫu có phiếu mổ đủ 3 lớp, mỗi ý có mốc giây, câu trích chép từ `loi.txt`.

## Bước 3. Đúc công thức
Trả lời đủ 5 câu, mỗi câu dẫn gốc từ ít nhất 2 mẫu:
1. Mở đầu giữ người xem bằng gì? (hook, nhãn, câu lật)
2. Thân video đi theo cấu trúc nào? (thứ tự ý, chỗ chèn chữ, B-roll)
3. Cú chốt là gì? (câu đắt, meme, nhạc dồn lên)
4. Giọng văn: được làm gì, cấm làm gì?
5. Khán giả là ai, xem lúc nào, vì sao họ chia sẻ?

Có mẫu kênh khác thì thêm bảng **dùng được / không dùng**. Khung trả lời và ví dụ TTV News (độ cụ thể cần đạt): `references/cong-thuc.md`. Lưu vào `<tên tạm>\cong_thuc.md`.
- **Xong khi**: 5 câu đều trả lời cụ thể (con số, vị trí, mốc giây, câu nguyên văn) và câu nào cũng có gốc.

## Bước 4. Làm thử 1 bài thật, anh duyệt
- Mổ video thật bằng `mo_video.py`, rồi áp công thức: viết đúng thứ mà skill sau này sẽ giao, theo phạm vi anh chốt ở bước 1. Có 3 phương án hook, đề xuất 1.
- Gửi anh trong một tin: công thức rút gọn (mỗi câu 1–2 dòng) và bài thử. Lưu bài thử vào `<tên tạm>\bai_thu.md`. Kết bằng lời mời anh duyệt hoặc sửa thẳng vào bài, rồi dừng chờ.
- Mỗi lời sửa: sửa bài, gửi lại phần đã sửa, ghi vào **sổ sửa** `<tên tạm>\so_sua.md`: `| # | Anh nói (nguyên văn) | Thành quy tắc | Vào mục nào |`.
- Lần TTV News anh sửa 3 điểm: chọn Hook 1; "Chỉ cần content, không edit"; "Kịch bản phải gồm cả kịch bản edit". Bước này quan trọng nhất: skill chỉ tốt bằng số lời sửa đã ghi vào.
- **Xong khi**: anh duyệt bài và sổ sửa có đủ mọi lời sửa.

## Bước 5. Đóng skill 4 file
Hỏi anh tên skill (chữ thường không dấu, gạch nối, vd `tiktok-tuyen-dung-content`). Dựng từ khung `assets/khung-skill/` (đổi `SKILL-mau.md` thành `SKILL.md`) vào `<tên tạm>\<tên skill>\`:

| File | Nội dung |
|---|---|
| `SKILL.md` | description · quy tắc cứng · quy trình · công thức từng phần · định dạng giao |
| `template.md` | mẫu có ô `{...}` để AI điền |
| `example.md` | nguyên văn bài anh đã duyệt ở bước 4 |
| `scripts/` | công cụ đã chạy được trên máy (chép `scripts/transcribe.py` của skill này sang), kèm ghi chú lỗi đã gặp |

Cách viết từng file và cách kiểm tra: `references/dong-goi.md`. Cài: chép thư mục vào `~/.claude/skills/<tên skill>` (đã có thư mục trùng tên thì hỏi anh trước).
- **Xong khi**: description chứa đúng các câu anh hay nói; mọi dòng trong sổ sửa đã nằm trong skill; `example.md` là bài đã duyệt; skill đã cài.

## Bước 6. Bản cho người và đóng gói
- Slide tóm tắt công thức cho team (Artifact type Slides); anh tải PDF từ slide.
- Mẫu Word điền tay dựng từ `template.md` (skill `anthropic-skills:docx`).
- `README.txt` hướng dẫn cài (khung trong `assets/khung-skill/`).
- Zip: `python -I scripts/dong_goi.py <thư mục skill> <pdf> <docx> --out E:\agentcut-tools\<tên skill>-skill.zip`.

Chi tiết slide, Word, README: `references/dong-goi.md`.
- **Xong khi**: zip có đủ skill + PDF + Word + README (đối chiếu danh sách script in ra); đưa anh đường dẫn zip và link slide.

## Giữ skill tốt dần ("thêm vào skill")
Sau mỗi lần dùng một skill content mà anh phải sửa bài, anh nói "thêm vào skill":
1. Tìm đúng mục trong skill đó (hook, bảng mốc, caption…). Sửa hoặc thêm một dòng ở đúng mục, ghi gần nguyên văn lời anh kèm ngày. Các mục khác giữ nguyên từng chữ.
2. Quy tắc mới vênh với `example.md` hoặc `template.md` thì sửa luôn chỗ vênh cho khớp.
3. Báo anh: dòng cũ → dòng mới, ở file nào. Skill có zip, slide hoặc PDF thì nhắc anh đóng lại zip (`dong_goi.py`) và sửa slide.
