---
name: ttv-news-content
description: Viết content cho video bản tin kênh Tri Thức Việt News (TTV NEWS) từ một video thực tế. Output gồm hook, tóm tắt sự việc, kịch bản edit theo mốc thời gian (chữ, B-roll, âm thanh), bản gọn, caption đăng bài và checklist. Dùng khi anh Duy gửi video và nhờ "viết content", "viết kịch bản", "làm hook/caption" cho page TTV News. Skill này chỉ viết chữ, không dựng video.
---

# Viết content bản tin TTV News

Chốt ngày 20/11/2026, từ video mẫu "Xử lý lái xe to tiếng với lao động" và bộ 6 video tham khảo kênh KBNB 18h30.

## Quy tắc cứng
1. **Chỉ viết chữ, không dựng video**, kể cả khi đã có khung và SFX trong máy. Khi anh nói rõ "edit", "dựng" thì hỏi anh dựng bằng công cụ nào trước khi làm (máy này chưa có skill dựng riêng cho TTV News).
2. **Không bịa sự việc.** Mọi câu trích dẫn, mọi kết luận phải có trong lời thoại video. Video chỉ có lời nói mà chưa chép lời được thì **dừng lại hỏi**, không đoán.
3. **Bảo vệ người thật**: không nêu tên, không lộ mặt người bị phản ánh hoặc xử lý. Cảnh minh hoạ (lấy từ kho, dàn dựng, làm bằng AI) phải ghi "Hình ảnh minh hoạ".
4. **Giọng kênh doanh nghiệp**: nghiêm túc, đứng về phía người lao động. Được dùng nhãn cảm xúc và chữ tô vàng, nhưng không đùa cợt người lao động, không hài đen.
5. Xưng "em", gọi "anh". Viết tiếng Việt có dấu, câu ngắn.

## Quy trình
1. **Đo video**: `ffprobe` lấy thời lượng và kích thước. Tạo ảnh ghép khung hình 1 khung/giây (`fps=1,scale=300:-1,tile=6x5`) để xem bối cảnh, số cảnh, chữ có sẵn trên video.
   - Bản ffmpeg trên máy bị crash khi dùng `drawtext` (lỗi fontconfig): không vẽ chữ bằng ffmpeg.
2. **Chép lời**: `python -I scripts/transcribe.py <video> -o loi.txt`. Đưa thẳng video: script tự tách âm và cộng độ lệch tiếng để mốc khớp video. Script chạy faster-whisper large-v3 trên card, bộ cài ở `E:\agentcut-tools` (dùng chung với dung-video-dao). Video 1–2 phút mất khoảng 1 phút.
   - Lời chép bằng máy có lỗi chính tả. Sửa theo ngữ cảnh (ví dụ "trừng mực" là "chuẩn mực", "Chi Thức Việt" là "Tri Thức Việt") và ghi rõ chỗ đã sửa hoặc chỗ còn đoán.
   - Dòng `[NGHI BỊA]` là câu Whisper hay tự bịa ở đoạn im: nghe lại, không trích.
   - Khoảng trống dài không ra chữ: đo `volumedetect` đoạn đó. Im thật (khoảng -40 dB trở xuống) thì ghi "đoạn im", không đoán lời.
3. **Xác định dạng video** (xem bảng dưới). Sự việc / phỏng vấn là dạng chính của skill này.
4. **Tóm tắt 5 ý**: bối cảnh, mâu thuẫn, phản ứng, kết luận, thông điệp. Ý phản ứng và ý thông điệp phải trích nguyên câu trong video.
5. **Viết 3 phương án hook**, đề xuất 1 phương án. Nếu anh đã đặt sẵn tiêu đề thì phương án 1 giữ nguyên tiêu đề đó.
6. **Gửi bản đầy đủ** theo `template.md`: hook, chuẩn bị, các lớp timeline, bảng mốc (gộp cả B-roll), đoạn giữ hình gốc, kết video, âm thanh, bản gọn, B-roll, xuất file, caption, checklist.
7. **Xuất file khi anh cần** (xem mục "Định dạng giao").

## Dạng video

| Dạng | Nhận biết | Nhịp edit |
|---|---|---|
| Sự việc / phỏng vấn | Camera cố định, người nói chuyện, xử lý vụ việc | Ít cắt, khoảng 1 cut mỗi 20–25 giây. Giữ âm gốc, chèn B-roll ở đoạn giải thích dài |
| Tình huống / skit KCN | Selfie dọc, 1 take dài | Nhạc funk ở hook và kết, lo-fi ở giữa |
| Góc Thắc Mắc / giới thiệu | Giọng đọc thuyết minh và B-roll | Cắt nhanh, khoảng 2,8 giây một cảnh, chữ từ khoá 2 tầng |

## Hook (0:00 → 4–6 giây)
- **Công thức:** [Nhãn 1–2 chữ + dấu hai chấm] + [Ai] + [làm gì] + [câu hỏi / cú lật, tô vàng].
- **Nhãn:** Căng thẳng: · Xử lý ngay: · Góc Thắc Mắc: · Hết hồn: · Bất ngờ: · Cảnh báo:
- **Câu lật:** …có thực sự đúng? · …camera nói gì? · …ai ngờ… · …và cái kết
- Dòng 1 chữ vàng đậm. Dòng 2 chữ trắng, cụm cuối tô vàng.
- Hình hook là chính video gốc, phóng to khoảng 115% và nhoè nhẹ, dùng khung `khung_full.png`.
- Âm hook giữ âm gốc. Chọn đoạn mở đầu sao cho câu nói đầu tiên đã gây tò mò.
- Ví dụ đã duyệt: **Căng thẳng:** Quát to vào mặt lao động của TTV, tài xế **có thực sự đúng?**

## Bảng mốc (lõi của kịch bản edit)
- Gồm 5 cột: Mốc | Lời thoại gốc | Chữ trên màn hình | B-roll | Âm thanh / hiệu ứng. Mốc tính theo video gốc.
- Hộp chữ vàng, chữ đen, đặt 1/3 dưới khung, ngay dưới tag nguồn, nảy vào kèm tiếng "pop". Mỗi video có 7–10 hộp.
- Chọn câu lên chữ theo thứ tự ưu tiên: lời phản ánh → câu chối hoặc câu biện minh → kết luận kiểm tra → **câu đắt nhất** → hình thức xử lý → câu cam kết cuối.
- **Hai đoạn bắt buộc giữ hình gốc**, không chèn B-roll: đoạn cao trào (hỏi qua hỏi lại) và câu đắt nhất.
- Tiếng trầm nhấn mạnh dùng tối đa 2 lần: ở câu kết luận và ở câu đắt nhất.
- Đoạn cao trào: phóng chậm từ 100% lên 110%, có thể bỏ nhạc 1–2 giây.

## Các lớp timeline (cố định)
Từ dưới lên:
- V1: video gốc, chạy suốt video
- V2: che mặt
- V3: B-roll, mỗi đoạn 3–4 giây
- V4: chữ
- V5: khung TTV
- A1: âm gốc, không bao giờ cắt
- A2: nhạc nền
- A3: SFX

Video gốc phải chiếm khoảng 80% thời lượng hình.

## B-roll
- 5–7 cảnh, chèn ở đoạn giải thích dài.
- Ưu tiên tự quay hoặc lấy kho của TTV (xe, đồng phục, khu công nghiệp).
- Kho miễn phí (Pexels, Pixabay, Mixkit) chỉ dùng cho cảnh trung tính: camera, ký giấy, vô lăng. Ghi kèm từ khoá tiếng Anh để tìm.
- B-roll quay ngang dùng bố cục nền mờ. Không dùng clip có logo hoặc biển số của công ty khác.

## Âm thanh và xuất file (cố định)
- Nhạc nền doanh nghiệp, giọng to hơn nhạc khoảng 10 LU.
- SFX: "pop" mỗi lần chữ hiện, "ding" ở ý kết luận, "vút" khi hết hook.
- Âm lượng -14 LUFS, đỉnh không quá -1 dBTP.
- Xuất 1080x1920, 30 fps, H.264 (crf khoảng 20), AAC 192k, bật faststart.

## Bản gọn
Đề xuất cắt đoạn lặp ý để còn khoảng 75–85% thời lượng. Nêu rõ mốc cắt, chữ nào cần dời lên và đoạn nào không được cắt.

## Caption
Gồm 6 phần theo thứ tự:
1. Dòng 1: tiêu đề VIẾT HOA, giống hook, thêm 1 emoji.
2. Đoạn 2–3 câu: chuyện gì xảy ra, người kia nói gì, công ty kiểm tra và xử lý ra sao.
3. 👉 Thông điệp TTV, đứng về phía người lao động.
4. 📌 Kết quả xử lý. 📌 Cam kết.
5. Câu hỏi kêu gọi comment kèm 👇
6. Hashtag: `#TriThucViet #TTVNews #KhuCongNghiep` cộng 2 hashtag theo chủ đề.

## Định dạng giao
- **Mặc định**: viết thẳng trong chat theo `template.md`.
- **Anh cần file đọc**: làm slide bằng Artifact type Slides. Mỗi bảng mốc 3 dòng một slide. Dùng font Be Vietnam Pro, màu đỏ `#C8141E`, vàng `#FFD600`, nền `#FBF8F4`. Đây là định dạng anh thích nhất ("Word khó nhìn").
- **Anh cần file Word**: chỉ làm khi anh nói rõ "Word" hoặc "docx".
- Mẫu điền cho người: `Mau_kich_ban_content_TTV_News.docx` trong thư mục skill.

## Tham khảo: công thức học từ KBNB 18h30 (kênh tin giải trí)
- Mở đầu 5–7 giây là thẻ caption có giọng đọc và nhạc meme. Khi vào clip gốc thì đổi hẳn nhạc theo nhãn cảm xúc. Cú chốt là đoạn to nhất video.
- Dùng được cho TTV: nhãn cảm xúc, cụm từ tô vàng, đổi nhạc khi vào clip gốc, đặt câu đắt nhất ở cao trào.
- **Không** dùng cho TTV: hài đen, meme chế giễu, chơi chữ về cái chết.
