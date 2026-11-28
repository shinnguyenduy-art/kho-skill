# Mổ video 3 lớp: cách xem và lỗi hay gặp

## Chạy
```
python -I scripts/mo_video.py <thư mục kết quả> <video...> [--khong-loi] [--lam-lai]
```
- Khoảng 1 phút mỗi video. Chép lời nạp large-v3 một lần cho cả loạt, chạy trên card (bộ cài ở `E:\agentcut-tools`, dùng chung với dung-video-dao). Card đang bận thì script tự xếp hàng.
- Mỗi video: `hook.jpg`, `sheet_*.jpg`, `loi.txt`, `so_do.json`, `phieu.md`. Thư mục kết quả có `tong_hop.md` (bảng các video cho bước 1).
- Video đã mổ thì script bỏ qua, phiếu đã điền không bị ghi đè. `--lam-lai` xoá kết quả cũ của video đó rồi mổ lại.
- Cần số đo dựng chi tiết hơn (zoom, jump cut, màu, hiệu ứng): skill `vlog-style-analyzer`.

## Hình
- Xem **hết** `hook.jpg` và mọi `sheet_*.jpg`. Video dài hơn 3 phút: hook, mỗi phút 1 tấm, thêm tấm ở chỗ số đo lạ.
- Ghi vào phiếu:
  - Bố cục: selfie, chân máy, cận hay trung, khung viền, logo, tag nguồn, che mặt.
  - Chữ trên màn hình: vị trí (trên, giữa, 1/3 dưới), màu chữ và nền, mấy dòng, mấy chữ một dòng, chữ ghim hay chạy theo lời, hiện lúc nào.
  - B-roll: cảnh gì, dài bao lâu, chèn ở đoạn nào.
- Đọc chữ nhỏ: cắt khung gốc đúng giây đó rồi xem ảnh: `ffmpeg -v error -ss <giây> -i <video> -frames:v 1 <ra.png>`.
- Lỗi hay gặp:
  - "Bước nhảy hình" có thể là cắt thật, jump cut hoặc lia máy nhanh. Nhìn 2 ô liền kề trong sheet để biết.
  - Màu đỏ hoặc vàng nổi bật có thể là áo, biển hiệu, không phải chữ.
  - Video tải về thường bị giảm độ phân giải: ghi rõ thông số là của bản tải về.

## Lời
- Mốc trong `loi.txt` tính theo video gốc (script đã cộng độ lệch tiếng của clip iPhone).
- Sửa lỗi nghe nhầm theo ngữ cảnh và ghi rõ chỗ sửa. Hay gặp: "Chi Thức Việt", "chi thức viện", "Tri Đức Việt" = Tri Thức Việt; "lắc xe", "Luxe" = Luxshare; "GoTech", "Gotex" = Goertek; "ca đông", "Càn Đông" = Canon; "trừng mực" = chuẩn mực; "tăng cao" = tăng ca; "sơ sẻ" = suôn sẻ.
- Dòng `[NGHI BỊA]`: câu Whisper hay tự bịa ở đoạn im hoặc ồn ("Hãy subscribe cho kênh", "Ghiền Mì Gõ"). Nghe lại hoặc bỏ, không trích.
- Khoảng trống dài không có lời: xem `silences` trong `so_do.json`. Im thật thì ghi "đoạn im" (thường là chỗ chèn clip, B-roll hoặc nhạc), không đoán lời.
- Video không có lời (chỉ nhạc và chữ): lớp lời lấy từ chữ trên hình.
- Ghi cho mỗi mẫu: câu hook 0–5 giây, thứ tự ý, câu đắt, xưng hô, câu kêu gọi cuối.

## Âm thanh
- Lệnh `earshot` chạy được: `earshot timeline <video>` cho nhạc, SFX, chỗ đổi nhạc; `earshot describe <video> --start --end` cho một đoạn. Báo kèm số earshot đưa ra.
- Lệnh `earshot` không chạy: dùng `so_do.json`: `loudness` (LUFS, đỉnh, dải), `loudness_per_second`, `loudest` (đoạn to nhất), `jumps` (chỗ độ to vọt lên: nhạc vào, SFX hoặc câu hét). Ghi "nhạc/SFX chưa xác nhận bằng tai" và hỏi anh nếu công thức cần tên nhạc hay SFX.
- Cú chốt hay nằm ở đoạn to nhất (bài học từ KBNB 18h30): đối chiếu `loudest` với câu đắt.
