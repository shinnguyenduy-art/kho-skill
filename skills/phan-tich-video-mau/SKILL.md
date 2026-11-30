---
name: phan-tich-video-mau
description: Phân tích một video mẫu (file anh Duy đã tải về) thành bảng DNA dùng lại được - cấu trúc và nhịp, hook 3 giây đầu, lời và SRT, chữ trên hình, hình, SFX, nhạc nền, mức to - bằng khung hình, đếm cú cắt, chép lời Whisper, và earshot (số đo, gợi ý chưa kiểm chứng). Skill lẻ. Dùng khi anh Duy gửi video mẫu và nói "phân tích video này", "học cấu trúc video win", "xem video này làm sao mà lên", hoặc là bước 2 của viet-kich-ban-tu-video-mau.
---

# Phân tích video mẫu (bảng DNA)

Một việc: biến một video mẫu thành **bảng DNA** để skill viết kịch bản học. Skill lẻ; trong bộ `viet-kich-ban-tu-video-mau` nó làm bước 2.

## Luật
- Video mẫu **anh tải về và gửi đường dẫn file**. Em không tải từ nền tảng.
- Video của kênh khác: **chỉ học cấu trúc và nhịp**, không sao chép lời, hình, nhân vật, tên kênh.
- Cảnh quay người thật ở nơi công cộng, kể cả cảnh nhấn thân hình: **được phân tích và học** (cách quay, nhịp, khung hình, góc). Luật xin phép và đủ 18 tuổi trong `phong-van-thuc-te` vẫn áp cho **video do mình quay**.
- Báo cáo luôn ghi: em đã **xem/nghe ở mức nào** (khung hình mỗi 2 giây, SRT, số đo earshot) và **chưa** (chưa nghe nhạc, chưa xem từng giây).

## Cách chạy
`python -X utf8 -I scripts/phan_tich_mau.py "<file video>" <id> [--khung 26]`
Ra `E:\agentcut-tools\mau\<id>\`: `report.json` (số đo), `sheet.jpg` (bảng khung hình), `lines.srt` (lời có mốc), `tx.json`, `earshot_measure.txt`, `earshot_describe.txt`, `dna.md` (bộ xương số đo). Mất khoảng 2 phút cho video 1 phút (Whisper và earshot).
Sau đó **xem `sheet.jpg` và đọc `lines.srt`**, điền phần nhận xét của `dna.md`.

## Các lớp cần điền (mỗi lớp một dòng kèm bằng chứng)
| Lớp | Câu hỏi |
|---|---|
| **Cấu trúc, nhịp** | Mấy nhịp? Mỗi nhịp bao lâu? Có phần "ngoặt"? Số chữ mỗi giây khi nói? |
| **Hook (0–3 giây)** | Hình gì, lời gì, chữ gì xuất hiện cùng lúc? Chủ đề nêu ở giây nào? |
| **Lời và SRT** | Giọng gì (người thật, giọng tổng hợp), câu ngắn hay dài, có số hay ví dụ cụ thể không? |
| **Chữ trên hình** | Bao nhiêu, vị trí, kiểu, có nhấn từ khoá không? |
| **Hình** | Quay thật hay hoạt hình? Cắt mỗi bao lâu? Có nhân vật lặp lại? |
| **SFX** | Có không? (earshot đo số sự kiện; không có thì ghi "không nổi bật") |
| **Nhạc** | Nhịp, giọng nhạc, mức to so với giọng. **Earshot không tách nhạc khỏi giọng**: ghi "gợi ý, chưa nghe" |
| **Mức to** | LUFS, LRA, đỉnh; so với -14 LUFS của kênh |
| **Câu chốt** | Kết bằng gì (câu vui, kêu gọi, câu để gắn thẻ)? |

## Hai cách đọc cho chắc
1. **So cặp cùng chủ đề:** có video cùng chủ đề nhưng ít view thì phân tích cả hai và chỉ ra điểm khác (ví dụ chủ đề giống nhưng cách kể khác).
2. **Dò lỗi Whisper:** Whisper nghe sai tên riêng và từ lạ (ví dụ "full" thành "phun"), hay bịa ở chỗ im lặng. Đọc SRT bằng mắt trước khi tin.

## Báo cáo gửi anh
Bảng DNA đầy đủ + 3–5 điều "video này làm đúng" + 2–3 điều "chưa rõ vì sao nó thắng". **Dừng chờ anh sửa chỗ em đọc sai.**

## Giới hạn nói thật
- Cú cắt tự đếm **bỏ sót** các cảnh gần giống nhau (video mẫu đếm 8 cú nhưng nhìn thấy khoảng 2 giây một cảnh): lấy nhịp từ khung hình, không chỉ từ số đếm.
- Earshot cho tag và mood là **gợi ý chưa kiểm chứng** (sai khoảng 1/5). Anh nghe duyệt cuối.
- Không đọc được chữ trên hình bằng máy: em đọc trực tiếp từ khung hình, có thể sót chữ nhỏ hoặc chữ chạy nhanh.
