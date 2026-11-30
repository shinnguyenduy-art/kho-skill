---
name: viet-kich-ban
description: Viết kịch bản video ngắn cho kênh tuyển dụng KCN của anh Duy từ công thức đã học (bảng DNA video mẫu, insight đối tượng, bảng sự thật công ty) - hook trong 3 giây, các nhịp, câu chốt, chữ trên hình, gợi ý B-roll, SFX, nhạc, kèm SRT để lên project; mỗi hướng kèm giả thuyết có thể thua. Skill lẻ. Dùng khi anh Duy nói "viết kịch bản", "viết kịch bản theo công thức này", "lên kịch bản video về ...", hoặc là bước 5 của viet-kich-ban-tu-video-mau.
---

# Viết kịch bản

Một việc: viết kịch bản đủ để quay và dựng, từ **công thức đã học** và **sự thật công ty**. Skill lẻ; trong bộ `viet-kich-ban-tu-video-mau` nó làm bước 5. Nạp `copywriting` và `social` khi viết; hook cho rep comment dùng `viet-cau-hook` (khi đã có).

## Đầu vào
- **Công thức nhóm** (`cong-thuc/<nhóm>.md` trong `viet-kich-ban-tu-video-mau`) hoặc bảng DNA và hướng đã chọn.
- **Insight đối tượng** đã duyệt.
- **Bảng sự thật công ty** đã duyệt (lương, thưởng, ứng lương, ký túc, xe, ăn, điều kiện, **điểm yếu**, điều không được nói). Chưa có thì **hỏi**, không lấy số từ video cũ (có thể hết hạn).
- Chủ đề, dạng video (bản tin, rep comment, phỏng vấn, cẩm nang, kể chuyện), độ dài mục tiêu (mặc định 30–60 giây).

## Luật viết
1. **Số liệu chỉ từ bảng sự thật anh duyệt.** Không số bịa, không lời chứng thực giả, không hứa điều công ty chưa cam kết. Điểm yếu lớn (lương, giờ làm, phí) thì **hỏi anh** trước khi viết.
2. **Hook trong 3 giây**: ba lớp cùng lúc (hình, lời, chữ). Hook phải **cụ thể** (địa danh, nghề cũ, hoàn cảnh, mốc như Tết) và qua bài kiểm tra 3 câu của `copywriting`: hình dung được, kiểm chứng được, đối thủ không viết y câu này.
3. **Một vòng hở** trong hook hoặc nhịp đầu để giữ xem tới cuối; **câu chốt** là câu người xem muốn gửi hoặc gắn thẻ bạn, kèm kêu gọi nhẹ nếu cần.
4. **Giọng của kênh:** gần gũi, ngắn, có ví dụ cụ thể, tự giễu nhẹ khi hợp. Không "POV:", không câu tự hỏi tự đáp, không danh sách phủ định, không gạch ngang dài (xem dấu hiệu AI trong `copywriting`).
5. **Học cấu trúc, không sao chép:** không lấy lời, hình, nhân vật, tên kênh của video mẫu.
6. **Bình luận trong video rep comment là bình luận dựng** (anh đã chốt): gắn nhãn "dựng"; chỉ viết câu hỏi, nghi ngờ, hoàn cảnh; không viết lời chứng thực kết quả; không nhắc tên thật công ty khác hay người cụ thể.
7. Video có người thật phải theo luật của `phong-van-thuc-te` (xin phép, đủ 18 tuổi, không dựng lời người thật).

## Đầu ra (một file `.md` + SRT)
1. **Tóm tắt một dòng:** video nói gì, cho ai, kỳ vọng gì.
2. **Bảng nhịp** (mỗi dòng một nhịp):

| Giây | Lời (VO hoặc người nói) | Chữ trên hình | Hình, B-roll (thư mục `E:\broll`) | SFX | Nhạc |
|---|---|---|---|---|---|

3. **Hook** 3–5 phương án, kiểu, và **vòng hở**.
4. **SRT** của lời (để lên project).
5. **Giả thuyết có thể thua**, ví dụ "tỷ lệ chia sẻ/view ≥ X% so với video thường của kênh" hoặc "giữ chân giây 3 cao hơn mẫu hiện tại", nêu số liệu cần để đối chiếu.
6. **Kiểm tra cuối:** mỗi con số khớp bảng sự thật; qua 3 câu hỏi `copywriting`; không dấu hiệu AI; điều chưa chắc ghi `[CẦN: …]`.

## Báo cáo gửi anh
Gửi file kịch bản, nói rõ phần nào **dựa trên số đo thật**, phần nào là **giả thuyết**, chỗ nào `[CẦN: …]`. **Dừng chờ anh duyệt** trước khi quay hoặc dựng.
