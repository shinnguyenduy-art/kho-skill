---
name: vlog-style-analyzer
description: Phân tích style dựng của một hoặc nhiều video mẫu (vlog, TikTok, Reels, video ngắn hay dài, dọc hay ngang) thành bảng style dùng lại được - nhịp cắt, jump cut, zoom, hook, khung hình, chữ/phụ đề, màu, hiệu ứng, âm lượng, nhạc và SFX - kèm so sánh khi có nhiều video. Dùng mỗi khi anh Duy gửi video mẫu và muốn "phân tích style", "xem video này dựng thế nào", "học theo style", "bắt chước cách edit", "so sánh 2 video", hoặc muốn làm style mới cho vlog-cook / agent-cut, kể cả khi không nói chữ "style".
---

# Phân tích style video mẫu

Mục tiêu: biến một video người khác đã dựng thành **bảng style** đủ cụ thể để dựng lại được (số đo + mô tả), không phải nhận xét chung chung kiểu "video cuốn, nhiều hiệu ứng".

Claude không xem video liền mạch như người được, nên phải ghép hai nguồn:
1. **Số đo tự động** (script) – chính xác về thời gian, nhịp, độ to; nhưng hay nhầm về ý nghĩa.
2. **Mắt nhìn ảnh ghép khung hình** – hiểu được chữ, màu, bố cục, cách quay; nhưng không đo được nhịp.

Kết luận chỉ chắc khi hai nguồn khớp nhau.

## Bước 1 – Đo

```bash
python -I ~/.claude/skills/vlog-style-analyzer/scripts/analyze_video.py "<video>" "<thư_mục_kết_quả>"
```

- Cần ffmpeg/ffprobe trong PATH, python có numpy, opencv, pillow. Video 4 phút mất khoảng 1–2 phút.
- Nhiều video: chạy song song, mỗi video một thư mục kết quả riêng.
- Tuỳ chọn: `--hook-sec 15` (số giây đầu xem dày 2 khung/giây), `--body-fps 0.5` (phần thân), `--fps` (độ dày khi đo chuyển động).
- Đặt thư mục kết quả trong thư mục làm việc của phiên (không phải thư mục chứa video gốc).

Kết quả: `summary.md` (đọc trước), `analysis.json` (số thô, dòng thời gian đầy đủ), `sheets/` (ảnh ghép có mốc giây), `cuts/` (khung trước | sau mỗi bước nhảy), `audio.mp3`.

## Bước 2 – Xem ảnh

- Xem **tất cả** sheet `hook` (đây là phần quyết định người xem có ở lại không).
- Phần thân: xem ít nhất 3 sheet rải đều đầu – giữa – cuối; video dài thì xem thêm chỗ bảng "Nhịp theo từng đoạn" có số bất thường.
- Xem vài ảnh trong `cuts/` để biết bước nhảy là cắt cảnh, jump cut hay zoom.

Khi xem, ghi lại: vị trí và kiểu chữ (to/nhỏ, hoa/thường, màu, viền, font có chân/không chân/viết tay, chữ ghim cố định hay chạy theo lời), đồ hoạ (khung viền, hình trong hình, sticker, icon), cách quay (selfie, POV, 0.5x, chân máy, xoá phông), màu (tự nhiên/ấm/lạnh/trầm), cấu trúc nội dung (hook → thân → kết, chia chương).

## Bước 3 – Đối chiếu và loại nhầm

Các nhầm hay gặp của script, phải kiểm bằng ảnh trước khi đưa vào bảng:
- **"Âm đập"** gồm cả nhịp nhạc, phụ âm giọng nói lẫn SFX thật → không được khẳng định có SFX chỉ từ con số. Ghi "chưa xác nhận" trừ khi đã nghe bằng earshot.
- **"Màu đỏ/vàng nổi bật"** có thể là áo, biển hiệu, màu chỉnh ấm, không phải chữ.
- **"Trắng đen"** có thể chỉ là cảnh trời trắng / sương mù nhạt màu; màn đen đã được tách riêng thành "MÀN ĐEN".
- **Lồng hình (dissolve)** script không đo được – chỉ thấy khi nhìn ảnh có 2 cảnh chồng mờ lên nhau.
- **Rung** có thể là tay cầm điện thoại tự nhiên, không phải hiệu ứng rung hậu kỳ.
- **Cắt cảnh** ở video nhiều chuyển động có thể là camera lia nhanh.
- Video tải về thường bị giảm độ phân giải: ghi rõ thông số là của bản tải về.

## Bước 4 – Lời thoại (tuỳ chọn)

Phụ đề cháy trên hình thường đủ để hiểu nội dung. Nếu anh cần toàn văn kèm mốc giây: dùng ElevenLabs `creative_transcribe_audio` với `audio.mp3` – **hỏi anh trước vì tốn credit**.

## Bước 5 – Viết bảng style

Viết tiếng Việt, dễ hiểu, lưu thành file `.md` trong thư mục làm việc rồi gửi cho anh. Mỗi video một phần, theo khung:

```
## Video – "<tên>"
**Thể loại:** … **Thông số:** khung, độ dài
### Nhịp dựng      (bảng: nhịp cắt trung vị, hook, thân bài lên xuống thế nào, zoom, chuyển cảnh)
### Khung hình & cách quay
### Chữ            (bảng: loại chữ → kiểu, vị trí, màu)
### Âm thanh       (bảng: LUFS, dải động, im lặng, đỉnh, âm đập – nói rõ cái gì chưa xác nhận)
### Công thức tóm tắt   (1 đoạn trích dẫn: hook → thân → kết, đủ để dựng lại)
```

Nhiều video → thêm bảng **So sánh nhanh** (mỗi hàng một tiêu chí) và dòng "Hợp với" (loại nội dung nào của anh nên dùng style đó).

Cuối file luôn có mục **Giới hạn của lần phân tích này**: cái gì chưa xác nhận, cái gì script nhầm đã loại.

Nhận xét những lỗi kỹ thuật thấy được (đỉnh âm > 0 dBFS dễ rè, chữ che mặt, …) vì anh sẽ dùng bảng để dựng thật.

## Bước 6 – Đề xuất dùng tiếp

Hỏi anh có muốn:
- Lưu style này thành một mục **Phong cách** mới trong skill `vlog-cook` (cùng cấu trúc Zoom / Chữ / Hiệu ứng / SFX như style đã duyệt), hoặc
- Tạo skill riêng cho style đó.

Không tự sửa skill khác khi anh chưa đồng ý.
