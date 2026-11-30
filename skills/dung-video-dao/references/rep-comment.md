# Dạng 2 — Rep comment

= Dạng 1 (ban-tin.md) + ô **"Trả lời bình luận của <tên>"** kiểu TikTok, mẫu `D:\file ok\21-8\1 tháng nhận 2 lần lương-Dao.mp4`.

- Ô hiện từ 0 s đến lúc đọc xong câu bình luận; trong lúc đó KHÔNG có chữ nhảy phía trên (draft.py tự bỏ các màn bắt đầu trước `until`).
- Vẽ bằng `bubble.py out.png "<tên>" "<bình luận>"`: hộp trắng bo góc x 370–998, top 1138 (ngang ngực, không che mặt), đuôi nhọn góc dưới trái, avatar tròn xám, dòng đầu xám Arial 27, bình luận đen Arial Bold 41 chữ thường, xuống dòng ~540 px.
- Câu bình luận lấy từ lời thật trong clip (câu hook người nói đọc, hoặc câu trong clip bên cạnh). Tên người bình luận tự đặt, nói rõ với anh.
- scenes.json[id]["comment"] = {"name","text","until"(giây nguồn)}.
- Anh nói "không cần comment" → làm dạng 1.
