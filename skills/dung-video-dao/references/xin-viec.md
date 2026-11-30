# Style xin việc

Mẫu: `E:\Downloads\Download (5).mp4` (phân tích ở `E:\agentcut-tools\ref3`). Tiểu phẩm phỏng vấn xin việc hài: người phỏng vấn đưa thử thách/câu vô lý, ứng viên đáp tỉnh → câu chốt; mở thẳng vào câu đùa đầu, kết bằng phản ứng + câu chốt.

- **2 góc / 2 lần quay** (vd 1979 quay người phỏng vấn, 1980 quay ứng viên): `xinviec_draft.py` — mỗi câu lấy từ lần quay có mặt người nói, dùng tiếng của chính lần đó (khớp khẩu hình); câu dài chèn cảnh phản ứng không lời của người kia; bỏ các lần nói đi nói lại.
- **1 góc**: `story2_draft.py interview` — xen cảnh rộng với khung cận (scale 1.5–1.8, tx/ty tính từ vị trí mặt, kẹp ≤ s−1 để không lộ viền).
- Đổi cảnh 1–3 s; giữ 0,3–0,5 s im lặng trước câu chốt ("Anh đùa em đấy à", "Ừ, cũng sơ sơ").
- Phụ đề: đủ lời, 1 dòng ≤7 chữ (chia theo câu, ưu tiên ngắt ở dấu câu, chỉ viết hoa đầu câu), chữ đậm nhỏ, bóng mờ, y≈78%; **người phỏng vấn VÀNG (#F2E21B), ứng viên TRẮNG**. Có thể thêm hook vàng Anton trên cùng vài giây đầu.
- Không zoom nhấn, không SFX, không nhạc. KHÔNG tự chỉnh màu (anh muốn màu gốc).
- Logo góc phải: chỉ thêm khi anh đưa file logo.
