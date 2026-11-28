# Đúc công thức: khung 5 câu

Mỗi câu trả lời ghi kèm **gốc**: tên mẫu và mốc (`m7 0:12`), hoặc "anh sửa dd/mm". Chỉ thấy ở 1 mẫu thì ghi "1 mẫu, cần xác nhận". Trả lời bằng con số, vị trí, câu nguyên văn; câu chung chung kiểu "hook cuốn hút" chưa phải công thức.

| # | Câu hỏi | Câu trả lời phải có |
|---|---|---|
| 1 | Mở đầu giữ người xem bằng gì? | mấy giây đầu, nhãn, câu lật, chữ trên hình (màu, mấy dòng), hình nền của hook, âm của hook |
| 2 | Thân video đi theo cấu trúc nào? | thứ tự ý, chỗ chèn chữ (bao nhiêu hộp, câu nào được lên chữ), chỗ chèn B-roll, nhịp cắt (giây/cảnh) |
| 3 | Cú chốt là gì? | câu đắt đặt ở đâu, xử lý hình và âm ở đó (zoom, bỏ nhạc, tiếng nhấn), kết video |
| 4 | Giọng văn: được làm gì, cấm làm gì? | xưng hô, độ dài câu, nhãn cảm xúc; điều cấm (đùa cợt ai, lộ ai, câu sáo) |
| 5 | Khán giả là ai, xem lúc nào, vì sao chia sẻ? | nhóm người xem, giờ và hoàn cảnh xem, lý do họ bình luận hoặc chia sẻ (thành câu hỏi cuối caption) |

Bảng cho mẫu kênh khác:

| Thấy ở mẫu | Gốc | Dùng cho kênh mình? | Vì sao |
|---|---|---|---|

## Ví dụ đã làm: TTV News (6 video KBNB 18h30 + 1 video TTV)
Bản đầy đủ nằm trong `~/.claude/skills/ttv-news-content/SKILL.md`. Dưới đây rút gọn để thấy độ cụ thể cần đạt.

1. **Mở đầu**: 0:00 → 4–6 giây. Công thức [Nhãn 1–2 chữ + dấu hai chấm] + [Ai] + [làm gì] + [câu hỏi / cú lật tô vàng]. Dòng 1 vàng đậm, dòng 2 trắng có cụm cuối tô vàng. Hình là chính video gốc phóng khoảng 115%, nhoè nhẹ. Giữ âm gốc, chọn đoạn mở mà câu đầu đã gây tò mò.
2. **Thân**: video gốc chiếm khoảng 80% thời lượng hình, khoảng 1 cut mỗi 20–25 giây. 7–10 hộp chữ vàng chữ đen ở 1/3 dưới, nảy vào kèm "pop". Thứ tự ưu tiên lên chữ: lời phản ánh → câu chối → kết luận kiểm tra → câu đắt nhất → hình thức xử lý → câu cam kết. B-roll 5–7 cảnh, mỗi cảnh 3–4 giây, chèn ở đoạn giải thích dài.
3. **Cú chốt**: câu đắt nhất giữ hình gốc, không chèn B-roll. Tiếng trầm nhấn tối đa 2 lần (câu kết luận, câu đắt). Đoạn cao trào phóng chậm 100% → 110%, có thể bỏ nhạc 1–2 giây.
4. **Giọng**: nghiêm túc, đứng về phía người lao động. Được dùng nhãn cảm xúc và chữ tô vàng. Không đùa cợt người lao động, không hài đen, không nêu tên hay lộ mặt người bị phản ánh.
5. **Khán giả**: người lao động khu công nghiệp; caption kết bằng câu hỏi gọi họ kể chuyện của mình ("Bạn từng gặp tình huống tương tự trên xe đưa đón chưa? Comment cho TTV biết nhé 👇"). Giờ xem chưa ghi trong skill TTV: lần sau hỏi anh.

Bảng KBNB 18h30 (kênh tin giải trí):

| Thấy ở mẫu | Dùng cho TTV? |
|---|---|
| Nhãn cảm xúc, cụm từ tô vàng | Dùng |
| Đổi hẳn nhạc khi vào clip gốc | Dùng |
| Câu đắt nhất đặt ở cao trào, đoạn to nhất | Dùng |
| Thẻ caption mở đầu có giọng đọc và nhạc meme | Không (kênh doanh nghiệp) |
| Hài đen, meme chế giễu, chơi chữ về cái chết | Không |

Ba lời sửa của anh khi duyệt bài thử, và chỗ chúng nằm trong skill:

| Anh nói | Thành quy tắc | Nằm ở |
|---|---|---|
| Chọn Hook 1 | Viết 3 phương án, đề xuất 1; anh đặt sẵn tiêu đề thì phương án 1 giữ nguyên | Quy trình bước 5, mục Hook |
| "Chỉ cần content, không edit" | Chỉ viết chữ, không dựng video | Quy tắc cứng 1 |
| "Kịch bản phải gồm cả kịch bản edit" | Bảng mốc 5 cột (lời, chữ, B-roll, âm thanh), các lớp timeline | Mục Bảng mốc, `template.md` |
