---
name: edit-video-phong-van
description: Làm video phỏng vấn công nhân thực tế (dạng 3) từ clip thô ra project CapCut sửa tiếp được - kiểm tra luật phỏng vấn (xin phép, 18 tuổi, lời nhạy cảm), cắt sát lời giữ nguyên câu hỏi và đáp, hỏi anh chọn lớp hiệu ứng (chữ theo cặp hỏi đáp, zoom và SFX, B-roll, nhạc nền), dựng draft, soát mức giọng và đặt tên. Skill đồng bộ, ghép từ phong-van-thuc-te + cat-sat-loi + ghep-broll + nhay-text + sfx-sang-tao + chon-nhac-mood + dung-video-dao + qc-ban-tin + earshot. Dùng khi anh Duy gửi clip phỏng vấn công nhân và nói "edit video phỏng vấn", "dựng phỏng vấn", "dạng 3", "dựng clip phỏng vấn này".
---

# Edit video phỏng vấn công nhân (skill đồng bộ)

Phỏng vấn = **dạng 3** của `dung-video-dao`: một người hỏi, một công nhân trả lời, ngoài hiện trường, khoảng 45–120 giây, ra **project CapCut draft** đuôi `-Dao` hoặc `-Huyền`. Skill này chỉ điều phối thứ tự và chỗ dừng chờ anh. **Không chép lại luật của skill lẻ**: tới bước nào thì gọi skill đó bằng Skill tool và làm theo nó, trừ chỗ ghi "**khác**".

| Skill / công cụ | Vai trong bộ |
|---|---|
| `phong-van-thuc-te` | Luật cứng (xin phép, 18+, lời người thật), thang câu hỏi, hook, lớp hiệu ứng |
| `dung-video-dao` | Máy dựng: chuẩn hoá clip, chép lời, `cut.py`, `draft.py`/`draft_plus.py`, `fixmeta.py` |
| `cat-sat-loi` | Luật cắt: bỏ ậm ừ, nói dở, câu hỏi bị nhắc lại; giữ mọi câu hỏi, câu đáp, con số |
| `nhay-text` | Luật chữ (hook là câu hỏi, chi tiết là câu trả lời, số to, nhấn cho câu đắt) |
| `ghep-broll` | Cảnh minh hoạ từ kho `E:\broll` (nếu anh chọn lớp B-roll) |
| `sfx-sang-tao` | SFX đa dạng thay pop/"pác" mặc định (nếu anh muốn) |
| `chon-nhac-mood` | Nhạc nền theo mood (nếu anh muốn thay nhạc 1107) |
| `qc-ban-tin` | Soát chỗ cắt, lời, mức giọng; đặt tên |
| `earshot` | Nghe và đo (nếu đã cài ở `E:\earshot`) |

Trả lời anh Duy bằng tiếng Việt, xưng "em".

## Luật chung của bộ
- **Chạy theo thứ tự, dừng chờ anh ở 5 chỗ** (ghi ở dưới). Chưa duyệt thì không sang bước sau.
- **Luật cứng của `phong-van-thuc-te` đứng trên mọi thứ:** chưa có xác nhận xin phép quay và **đủ 18 tuổi** thì báo anh trước khi đăng (không phải lý do dừng dựng thử, nhưng phải ghi vào báo cáo); lời tố cáo công ty khác, lời nhạy cảm: hỏi anh. **Không cắt làm sai nghĩa**, giữ nguyên con số và thứ tự.
- **Chữ chỉ lấy lời đã kiểm chứng:** không đặt tên công ty khi Whisper nghe không chắc; con số chỉ khi người nói nói rõ. Lời quyền lợi của công ty (xe đưa về, thưởng, ký túc) cần **khớp thông tin công ty anh cung cấp** trước khi đăng.
- **Luật an toàn của `dung-video-dao`:** không tạo lại project anh đã sửa, kiểm tra `.locked`, mọi thứ nặng ở `E:\agentcut-tools`. `draft.py` có `allow_replace=True`: tạo trùng tên là xoá project cũ.
- **Clip đã dựng rồi:** làm id mới có đuôi chữ (`<id>t`, `<id>u`) và tên project có tiền tố `TEST` khi thử. **`specs\scenes.json` dùng chung cho mọi clip: sao lưu vào `E:\agentcut-tools\backup\<giờ>\` trước khi sửa** và kiểm các mục cũ không đổi sau khi ghi.
- Lệnh Python có tiếng Việt: `python -X utf8 -I …`. Đo mức to dùng stereo, **không `-ac 1`**. Nhạc chỉ dùng trong project CapCut của anh, **không chép ra ngoài, không đưa lên GitHub**.

## Quy trình

### Bước 0. Hỏi đủ trước khi làm (một lần, tối đa 3 câu kèm mặc định)
- Clip nào thành video nào (nhiều clip: chốt trước). Công ty và thông tin công ty (nếu đã có từ `phong-van-thuc-te`).
- **Lớp hiệu ứng muốn lấy** (bảng trong `phong-van-thuc-te`): A chữ, B zoom và SFX, C B-roll, D nhạc, E hiệu ứng vui (làm tay). Mặc định em đề xuất A + B + C + D.
- Đuôi tên project (`-Dao` hay `-Huyền`).
Có video mẫu muốn dựng giống thì gọi `vlog-style-analyzer` trước, bảng style chỉ bổ sung.

### Bước 1. Chuẩn bị clip và kiểm tra luật (`dung-video-dao`, `phong-van-thuc-te`)
1. `ffprobe`: độ dài, xoay, **audio start_time**. Clip phone 1920×1080 kèm cờ xoay -90 thì **chuẩn hoá** sang mp4 1080×1920, 30 fps, `aresample=async=1:first_pts=0`, đặt ở `E:\agentcut-tools\d<ngày>\v\<id>.mp4`.
2. Chép lời Whisper (`scripts/transcribe.py`), đo năng lượng (`scripts/energy.py`). **Whisper hay bịa "Hãy subscribe cho kênh…" ở chỗ im, nhất là cuối clip**: loại đoạn đó, chép lại nếu cần (`splice_tx.py`).
3. **Đối chiếu thang câu hỏi** của `phong-van-thuc-te`: clip phủ chặng nào, thiếu chặng nào (việc cũ, vì sao chọn công ty, thu nhập, ký túc, lo lắng, đồ phát, câu chúc kết). Kiểm tra: có câu hỏi tuổi chưa, có lời xin phép chưa, có lời nhạy cảm hay tố cáo không, con số có mâu thuẫn không.
**Dừng 1:** gửi anh bảng: độ dài, chặng đã phủ và còn thiếu, hook gợi ý từ **lời thật trong clip** (kiểu "vật được phát", "câu đắt đưa lên đầu", khen vui, chào thẳng), các điểm luật cần anh quyết (tuổi, xin phép, lời nhạy cảm). Chờ anh duyệt và chọn lớp hiệu ứng.

### Bước 2. Cắt (`cat-sat-loi` rồi `dung-video-dao`)
1. Gọi `cat-sat-loi` trên lời chép: bỏ ậm ừ, nói dở, **câu hỏi bị nhắc lại giống câu trả lời**, đoạn khởi động ("em hỏi mấy câu thôi") và đoạn sang người khác ở cuối clip. **Giữ mọi câu hỏi, câu đáp, con số, thứ tự.** Mốc cắt kiểm bằng đường năng lượng (mốc Whisper lệch 0,1–0,3 s).
2. Nếu clip cần limiter (nguồn -13,8 LUFS và đỉnh sát 0 dBFS): làm bản limiter theo `qc-ban-tin` (`alimiter` + PCM `.mov`), `src` trong spec là bản đó, dựng với `VOICE_DB=0`.
3. Ghi `specs\<id>.json` (`name`, `src`, `tx`, `en`, `out`, `keep`, `drop`), chạy `cut.py`, rồi `qc_audio.py`: ghép tiếng bản cắt, chép lại, không mất chữ hay con số.
**Dừng 2:** gửi anh **lời đã cắt** (từng đoạn giữ, mốc), phần trăm đã bỏ, chỗ phân vân (ví dụ hai con số mâu thuẫn, em giữ lần nào), đoạn nào có thể thiếu chữ ở chỗ nối. Chờ anh duyệt cách cắt.

### Bước 3. Chữ (`nhay-text`), khi anh chọn lớp A
Lấy luật chữ của `nhay-text`, **khác với bản tin:**
- Mỗi cặp hỏi đáp một màn: **hook = câu hỏi** (ngắn), **detail = câu trả lời**, **num = con số** (zoom), **punch = câu đắt**. Tối đa 8 chữ một dòng.
- Viết vào `specs\scenes.json[<id>]` (`title`, `scenes`): mốc chữ tính theo **video gốc**, không theo video đã cắt.
- Chữ lấy từ lời thật; câu nào lời Whisper chưa chắc thì **không đặt chữ**, ghi vào báo cáo.
**Dừng 3:** gửi bảng chữ từng màn (mốc, kiểu, nội dung). Chờ anh duyệt.

### Bước 4. B-roll, nhạc, SFX (lớp C, D, B nâng cao)
- **B-roll (`ghep-broll`):** chỉ khi người nói nhắc thứ nhìn thấy được và có thư mục trong `E:\broll` (xe đưa đón, ký túc, ăn uống…). Giữ hình người nói **≥ 65%** thời lượng, B-roll 2–4 giây, đúng chỗ nói từ khoá. Mỗi cảnh xem lại khung hình, chuẩn hoá bằng `prep_broll.py`, ghi `specs\broll_<id>.json` (mốc **trên timeline đã cắt**).
- **Nhạc:** mặc định nhạc 1107 của `draft.py`. Muốn nhạc mood thì gọi `chon-nhac-mood` (anh nghe chọn bài); `draft_plus.py` chưa tự thay nhạc, nên **báo anh** nếu cần đổi bằng tay.
- **SFX:** mặc định pop/"pác" của `draft.py`; muốn đa dạng thì `sfx-sang-tao` (ra `sfxplan_<id>.json`).
**Dừng 4:** gửi bảng B-roll (mốc, lời, clip, mô tả cảnh), và lựa chọn nhạc, SFX. Chờ anh duyệt.

### Bước 5. Dựng draft và soát (`dung-video-dao`, `qc-ban-tin`, `earshot`)
1. Dựng: `VOICE_DB=0 python -X utf8 -I dung-video-dao/scripts/draft_plus.py <id>` (**không** đặt `CUT_ONLY=1` khi anh muốn chữ, pop, nhạc). **Luôn** `fixmeta.py "<tên project>"`.
2. Tên project: câu đáng nhớ nhất của người được phỏng vấn + đuôi `-Dao` hoặc `-Huyền` (câu hỏi mở đầu thường quá chung); khi thử thì tiền tố `TEST`.
3. Soát bằng `qc-ban-tin`: chỗ cắt, lời (không mất con số, tên công ty), mức giọng -14 ± 1,5 LUFS, đỉnh ≤ -1 dBFS; nhạc dưới giọng ≥ 12 LU. Có `earshot` thì nghe tiếng bản cắt; chưa thì ghi "chưa nghe".
4. Lỗi ở chỗ cắt thì sửa mốc rồi dựng lại sang bản mới (project do em tạo, anh chưa mở), soát lại **một lần**.
**Dừng 5 (giao anh):** tên project, thời lượng gốc → sau cắt, số màn chữ, số cảnh B-roll, nhạc và SFX đã dùng. Báo cáo ngắn: tên em đoán chưa chắc, **lời quyền lợi cần đối chiếu**, các điều chưa có (xin phép, 18+, câu chúc kết), và việc chưa kiểm tra (chưa mở trong CapCut, chưa nghe).

Báo anh mở CapCut ở trang chủ để thấy project mới. Anh bảo sửa thì quay lại đúng bước (cắt → 2, chữ → 3, hình hoặc nhạc → 4), dựng sang bản mới nếu project cũ anh đã mở hay sửa.

## Đã chạy thử thế nào
- Chạy trọn bộ bước 1–5 trên clip `IMG_2544.MOV` (29/11/2026, 65,5 giây, một cảnh liền, người hỏi nam): ra `TEST phong van … -Dao` (cắt trơn) và `TEST2 phong van … -Dao` (15 dòng chữ, 7 pop/"pác", zoom ở số, 1 cảnh B-roll xe, nhạc 1107), 47,3 giây, 1080×1920, giọng -14 LUFS đỉnh -1 dBFS. Anh đã xem TEST2 và duyệt.
- **Chưa thử:** nhánh nhạc `chon-nhac-mood` và `sfx-sang-tao` trong phỏng vấn; clip nhiều cảnh cắt; nhiều người hỏi; video mẫu kiểu Xanh SM (nhiều hiệu ứng vui).
- **Chưa tự động:** hiệu ứng meme, lửa, glitch (lớp E) anh thêm tay trong CapCut; chữ dài hơn một dòng chưa tự xuống dòng.
