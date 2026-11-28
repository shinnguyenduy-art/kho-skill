# Style sự thật KCN

Mẫu: `E:\Downloads\Hở tý là mất KCN.mp4`. Đầu vào: 1 file giọng đọc ElevenLabs (giọng "Cương") + nguồn hình (thư mục/zip clip KCN, ảnh đồ vật). Script: `vo_assets.py` → `vo_shots.py` → `vo_draft2.py` → fixmeta (đường dẫn trong script: `E:\agentcut-tools\vo\`).

- Nền trắng, canvas ratio "9:16". Chữ đen IN HOA Anton, giữa ngang y≈345, xuống dòng 78% bề ngang, mỗi dòng 1 câu/vế của giọng đọc (≤9 chữ); sửa chữ Whisper sai ("truyền"→"chuyền").
- Hình: clip trong khung bo góc **9:16** 792×1408 tại x144 y450 (bo 40), tắt tiếng; ảnh đồ vật giữa nền trắng có nảy lên.
- **Quy tắc 3S**: đổi cảnh mỗi 2–3,5 s khớp nghĩa câu; mỗi cảnh zoom chậm 1.0→1.06; không chuyển cảnh, không chớp trắng (bỏ 2 khung đầu khi render card).
- Chỉ giọng đọc, không nhạc (trừ khi anh muốn). Clip không khớp lời → hỏi anh dùng thế nào.
- Nguồn nhiều clip: `contact.py <folder> <out>` ra bảng ảnh đánh số, chọn theo từng câu, cho anh số clip để đổi.
- Project đang mở/anh đã xem → tạo project MỚI thay vì ghi đè.
