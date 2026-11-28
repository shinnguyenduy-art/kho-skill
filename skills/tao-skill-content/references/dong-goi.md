# Đóng skill và bản cho người

## SKILL.md của skill mới
Khung: `assets/khung-skill/SKILL-mau.md` (chép sang thành `SKILL.md`).
- **description**: skill làm gì, cho kênh nào, đầu vào là gì, giao ra gì, phạm vi (chỉ viết chữ hay dựng). Chứa đúng các câu anh hay nói trong chat ("viết content", "làm hook", "viết kịch bản"…) để AI tự gọi skill đúng lúc. Dưới khoảng 100 chữ.
- Dưới tiêu đề: "Chốt ngày …, từ video … và … video tham khảo …".
- **Quy tắc cứng** ngay đầu file, đánh số: phạm vi, không bịa, bảo vệ người thật, giọng kênh, rồi các dòng trong sổ sửa.
- **Quy trình** đánh số, mỗi bước một việc, có lệnh chạy script.
- **Công thức**: mỗi phần (hook, thân, cú chốt, caption…) một mục riêng có ví dụ đã duyệt, để sửa mục này không đụng mục khác.
- **Định dạng giao**: mặc định viết trong chat theo `template.md`; cần file đọc thì slide; Word chỉ khi anh nói "Word" hoặc "docx".
- Mục cuối "Tham khảo: công thức học từ <kênh>": bảng dùng được / không dùng.

## template.md
- Giữ đúng thứ tự các phần của bài anh đã duyệt. Chỗ cần điền viết `{...}` kèm gợi ý ngắn.
- Mục cuối: kiểm tra trước khi đăng.

## example.md
- Dán nguyên bài anh đã duyệt sau các lần sửa. Giữ nguyên câu chữ: AI học giọng từ chính bài này.

## scripts/
- Chép `scripts/transcribe.py` của skill này sang (chép lời có mốc theo video). Thêm script khác chỉ khi bước 4 đã dùng thật.
- Đầu mỗi script ghi cách chạy và lỗi đã gặp trên máy (vd ffmpeg crash khi dùng `drawtext`; `python -I` bỏ qua `PYTHONIOENCODING`).

## Kiểm tra trước khi cài
- Đọc lại skill như người mới: làm đúng các bước thì có ra được bài giống `example.md` không?
- Từng dòng trong sổ sửa đã có trong skill.
- Muốn chắc hơn: dùng skill `anthropic-skills:skill-creator` để chạy thử 2–3 tình huống, chấm điểm và tối ưu description. Hỏi anh trước vì tốn thời gian và lượt dùng.

## Cài
- Chép thư mục vào `~/.claude/skills/<tên skill>`. Trùng tên thì hỏi anh trước. Phiên sau tự thấy skill.

## Slide cho team
- Tạo bằng Artifact type Slides (gọi `quickstart` với intent `slides`). Gồm 1 slide quy trình, mỗi câu của công thức 1 slide, 1 slide điều cấm, 1 slide ví dụ đã duyệt. Bảng dài thì 3 dòng một slide.
- Font và màu theo kênh. TTV: Be Vietnam Pro, đỏ `#C8141E`, vàng `#FFD600`, nền `#FBF8F4`. Anh thích đọc slide hơn Word ("Word khó nhìn").
- Anh tải PDF từ slide, đặt tên `Cong_thuc_content_<Kenh>.pdf`.

## Mẫu Word
- Dùng skill `anthropic-skills:docx`, dựng từ `template.md`: mỗi ô `{...}` thành ô trống để người điền tay. Đặt tên `Mau_kich_ban_content_<Kenh>.docx`.

## README.txt và zip
- README theo `assets/khung-skill/README.txt`: cách cài, danh sách file, link slide.
- `python -I scripts/dong_goi.py <thư mục skill> <pdf> <docx> --out E:\agentcut-tools\<tên skill>-skill.zip`. Zip bỏ qua `evals/` và file tạm. Đối chiếu danh sách script in ra với README.
