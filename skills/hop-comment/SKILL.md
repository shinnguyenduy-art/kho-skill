---
name: hop-comment
description: Làm hộp "Trả lời bình luận của <tên>" kiểu TikTok ở đầu video rep comment - chọn câu bình luận từ lời người nói đọc ở đầu clip, đặt tên người bình luận, tính mốc ô tắt (until), vẽ PNG trong suốt 1080×1920 và ghi vào specs/scenes.json. Skill lẻ, tách từ phần dạng 2 của dung-video-dao. Dùng khi anh Duy nhờ "làm hộp comment", "rep comment", "thêm ô trả lời bình luận", "dạng 2".
---

# Hộp comment (rep comment)

Một việc: làm ô **"Trả lời bình luận của <tên>"** hiện từ giây 0 đến lúc người nói đọc xong câu bình luận. Skill lẻ; trong bộ `edit-video-rep-cmt` nó chạy sau bước cắt. Anh nói "không cần comment" thì không dùng skill này, làm bản tin (`edit-video-ban-tin`).

## Đầu vào / đầu ra
- Vào: lời chép (có mốc theo từ), danh sách đoạn giữ sau khi cắt (`out/<id>.segs.json`), id video.
- Ra: `E:\agentcut-tools\bubbles\<id>.png` và khối `comment` trong `specs/scenes.json[<id>]`:
  `"comment": {"name": "Lan Anh", "text": "còn một tháng nữa Tết rồi Goertek vẫn chưa nghỉ hả anh", "until": 6.9}`
  `until` là **giây trong video gốc** (cùng đồng hồ với lời chép); `draft.py` tự đổi sang timeline đã cắt.

## Chọn câu bình luận
- Câu bình luận là **câu người nói đọc lại ở đầu clip** (trong mẫu của anh, người nói đọc bình luận rồi mới trả lời). Lấy **nguyên văn từ lời chép**, không bịa. Ví dụ đã làm: "còn một tháng nữa Tết rồi Goertek vẫn chưa nghỉ hả anh", "cuối năm là hết việc rồi không có công việc để làm đâu".
- Sửa chính tả theo ngữ cảnh (Whisper hay nghe sai tên công ty: "GoTex", "gô tẹc" là Goertek). Chữ **thường**, không dấu chấm cuối, giữ "ạ", "hả anh".
- Dài khoảng **8–15 từ**, tối đa **3 dòng** trong hộp (xuống dòng ở ~540 px). Dài hơn thì rút cho gọn nhưng **giữ đúng ý và mọi tên riêng, con số**.
- Clip không có câu nào đọc bình luận ở đầu: **hỏi anh** câu bình luận. Không tự nghĩ ra.

## Tên người bình luận
- Anh đưa tên thì dùng.
- Không có thì **tự đặt một tên mạng xã hội thường gặp** ("Lan Anh", "Tuấn 9x", "Mai Phương") và **nói rõ với anh là em đặt**.
- Không dùng tên người thật bị nhắc trong video, và không dùng tên một người có thật mà anh không đưa.

## Mốc `until`
- `until` = lúc **từ cuối của câu bình luận kết thúc** (lấy theo đường năng lượng, không tin mốc `e` của Whisper), cộng tối đa 0,1 s.
- Phải **nằm trong đoạn giữ** và là chỗ người nói chuyển từ đọc sang trả lời.
- Trong lúc hộp hiện, **không có chữ nhảy phía trên** (draft tự bỏ các màn chữ bắt đầu trước `until`) và **không B-roll**.

## Vẽ và kiểm
1. `python -X utf8 -I scripts/bubble.py E:/agentcut-tools/bubbles/<id>.png "<tên>" "<bình luận>" [--top 1138]`. Hộp trắng bo góc x 370–998, **top 1138 (ngang ngực)**, đuôi nhọn góc dưới trái, avatar tròn xám, dòng đầu xám Arial 27, bình luận đen Arial Bold 41.
2. **Kiểm không che mặt:** ghép PNG lên khung hình ở giây 0,5 của bản cắt (`ffmpeg … overlay`) rồi xem. Hộp phải nằm dưới cằm người nói. Mặt thấp hơn bình thường thì tăng `--top`; hộp 2–3 dòng cao 180–275 px nên dư chỗ phía dưới.
3. Ghi khối `comment` vào `specs/scenes.json[<id>]` (sao lưu file trước, `scenes.json` dùng chung cho mọi clip).
4. Báo anh: **tên (em đặt hay anh đưa), nguyên văn câu bình luận, mốc `until`**, và ảnh ghép đã kiểm.

## Nhớ khi ghép với các skill khác
- `cat-sat-loi`: câu bình luận người nói đọc ở đầu là **hook, giữ**; chỉ bỏ phần khởi động trước nó.
- `ghep-broll`: không phủ B-roll lên khoảng 0 → `until` (tính theo timeline đã cắt).
- `draft.py` hiện ô từ 0 s, nảy nhẹ 0,9 → 1,0 trong 0,12 s, rồi tắt ở `until`.
