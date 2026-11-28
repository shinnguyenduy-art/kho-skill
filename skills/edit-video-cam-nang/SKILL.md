---
name: edit-video-cam-nang
description: Làm video cẩm nang (hướng dẫn, giải thích, danh sách việc cần biết cho lao động KCN) từ KỊCH BẢN ra project CapCut sửa tiếp được - chia kịch bản thành các ý, ghép B-roll từ kho E:\broll, thêm chữ cho từng ý, chọn nhạc nền hợp mood và chỉnh mức nhạc, dựng draft, soát. Chạy được hai kiểu - không giọng đọc (nhịp theo chữ) hoặc có giọng đọc ElevenLabs (hình và chữ bám theo VO). Skill đồng bộ, ghép từ chia-kich-ban + ghep-broll + nhay-text + chon-nhac-mood + dung-video-dao + qc-ban-tin + earshot. Dùng khi anh Duy gửi kịch bản và nói "edit video cẩm nang", "làm video cẩm nang", "dựng cẩm nang từ kịch bản này", "có kịch bản và giọng đọc rồi dựng đi".
---

# Edit video cẩm nang: kịch bản → hình + chữ + nhạc (skill đồng bộ)

Khác bản tin: **không có người nói trên hình**. Đầu vào là **kịch bản** (kèm giọng đọc ElevenLabs nếu có); hình là **B-roll**, chữ là **chữ trên hình**, có **nhạc nền**. Ra **project CapCut draft** sửa tiếp được. Skill này chỉ điều phối thứ tự và chỗ dừng chờ anh. **Không chép lại luật của skill lẻ**: tới bước nào thì gọi skill đó bằng Skill tool và làm theo nó, trừ những chỗ ghi "**khác với bản tin**" bên dưới.

| Skill / công cụ | Vai trong bộ |
|---|---|
| `chia-kich-ban` | Chia kịch bản thành ý, vai chữ, thời lượng |
| `ghep-broll` | Chọn cảnh từ kho `E:\broll`, lập bảng B-roll |
| `nhay-text` | Luật chữ (kiểu, màu, cỡ, vai) |
| `chon-nhac-mood` | Chọn nhạc và tính mức volume |
| `dung-video-dao` | Chép lời có mốc từ VO (`transcribe.py`), `fixmeta.py`, luật an toàn |
| `scripts/cam_nang_draft.py` (trong skill này) | Dựng draft: nền, B-roll, chữ, nhạc, VO |
| `qc-ban-tin` | Soát mức giọng và đặt tên (chỉ mục còn dùng được) |
| `earshot` | Nghe và đo nhạc đề cử, và tiếng bản xuất nếu có |

Trả lời anh Duy bằng tiếng Việt, xưng "em".

## Luật chung của bộ
- **Chạy theo thứ tự, dừng chờ anh ở 5 chỗ** (ghi ở dưới). Chưa duyệt thì không sang bước sau.
- **Không viết lại, không rút gọn kịch bản của anh.** Con số, lương, thưởng, điều kiện giữ nguyên; mơ hồ hoặc mâu thuẫn thì hỏi.
- **Luật an toàn của `dung-video-dao` luôn giữ:** không tạo lại project anh đã sửa, kiểm tra `.locked`, sao lưu trước khi sửa `specs/scenes.json`, mọi thứ nặng để trên `E:\agentcut-tools`. `cam_nang_draft.py` **từ chối** nếu project đang mở hoặc đã có (chỉ `REPLACE=1` khi chắc là project `TEST` em tự tạo).
- **Project thử có tiền tố `TEST`**; xoá project test chỉ khi anh đồng ý.
- **Âm nhạc:** chỉ dùng nhạc trong cache CapCut của anh, gắn vào project, **không chép ra ngoài, không đóng gói, không đưa lên GitHub**.
- Lệnh Python có tiếng Việt: `python -X utf8 -I …`. Đo mức to dùng stereo, **không `-ac 1`**.
- Giữ **mã video (id)** của kịch bản qua các bước; spec của bộ này là `E:\agentcut-tools\specs\cn_<id>.json`.

## Quy trình

### Bước 0. Hỏi đủ trước khi làm (một lần, tối đa 3 câu kèm mặc định)
Kịch bản đâu; **có giọng đọc không** (file VO); độ dài mục tiêu (mặc định 30–60 giây); mood nhạc (mặc định em đề xuất theo kịch bản); đuôi tên project (`-Dao` hay `-Huyền`). Có video mẫu muốn dựng giống thì gọi `vlog-style-analyzer` trước, bảng style chỉ bổ sung.

### Bước 1. Chia kịch bản (`chia-kich-ban`)
Gọi `chia-kich-ban`: ra bảng ý (vai, chữ gợi ý, hình hay không, giây). Có VO thì chép lời VO bằng `dung-video-dao/scripts/transcribe.py` và để **số đo thay số ước**.
**Dừng 1:** gửi bảng chia ý. Chờ anh duyệt cách chia.

### Bước 2. B-roll (`ghep-broll`)
Gọi `ghep-broll`, nhưng **khác với bản tin** (không có người nói):
- Đầu vào là **ý của kịch bản**, không phải lời đã cắt. Mốc vào–ra là mốc của ý.
- **Không có luật "người nói ≥ 65%"** và không có "giữ mặt 2 giây đầu". Ý nào nhìn thấy được (ký túc, xe đưa đón, ăn uống, check-in…) thì ưu tiên có cảnh; ý trừu tượng (con số, lời khuyên) để **nền trơn**.
- Mỗi cảnh **không ngắn hơn ý** hoặc dùng cảnh dài nhất có thể (2–4 giây là đoạn lấy từ clip); ý dài hơn 4,5 giây thì ghép tối đa 2 cảnh liền nhau.
- Mọi luật còn lại của `ghep-broll` giữ nguyên: nguồn **chỉ** là kho `E:\broll`, không dùng thư mục 11 (TikTok), thư mục 01 và 02 chỉ khi nhắc Trung Thu, không dùng cảnh làm hiểu sai con số, không dùng hai lần một clip, tắt tiếng B-roll.
- Chuẩn hoá từng cảnh đã duyệt bằng `ghep-broll/scripts/prep_broll.py` (1080×1920, ra `E:\agentcut-tools\broll_cut\`).
**Dừng 2:** gửi bảng B-roll (ý, mốc, clip và đoạn, mô tả cảnh, ý nào để nền trơn). Chờ anh duyệt.

### Bước 3. Chữ (`nhay-text`)
Gọi `nhay-text` để lấy **luật chữ** (tiêu đề vàng in hoa, ý chính trắng, số to, câu chốt), nhưng **khác với bản tin**:
- Chữ đặt **ở ba dưới màn hình** khi có B-roll (không che cảnh) và **giữa màn hình** khi là nền trơn, không phải trên đầu người nói.
- **Không tiếng pop, không "pác", không nhạc 1107** của `nhay-text` (không SFX). Zoom nhấn chỉ khi anh bảo.
- Mỗi chữ hiện **ít nhất 2,2 giây** để đọc kịp; không quá 8 chữ một màn.
Chữ lấy từ cột "chữ gợi ý" đã duyệt ở bước 1; sửa lại theo luật nếu cần và ghi những chỗ đổi.
**Dừng 3:** gửi bảng chữ từng ý (vai, chữ, kiểu, thời lượng hiện). Chờ anh duyệt.

### Bước 4. Nhạc (`chon-nhac-mood`)
Gọi `chon-nhac-mood` với mood và độ dài video; có giọng đọc thì thêm `--co-vo`. Chạy `earshot describe` và `earshot measure --music` trên các bài đề cử để thêm gợi ý (có giọng hát không, thể loại). Gửi bảng đề cử kèm mức volume.
**Dừng 4:** anh **nghe thử và chọn một bài** (file nằm trong cache CapCut, đường dẫn có trong bảng). Chờ anh duyệt. Em **chưa nghe** nhạc: nói rõ trong báo cáo.

### Bước 5. Dựng draft và soát
1. Viết `E:\agentcut-tools\specs\cn_<id>.json` từ các bảng đã duyệt (xem mẫu ở đầu `scripts/cam_nang_draft.py`): tên project, `co_vo` và đường dẫn VO, nhạc (`file`, `volume_capcut`, `bat_dau_s`, `fade_ra_s`), từng ý (`t`, `len`, `vai`, `chu`, `clip`).
   - Không VO: `t` và `len` lấy từ thời lượng đã duyệt.
   - Có VO: `t` và `len` lấy từ **mốc từ của VO** (số đo); video dài bằng VO.
2. Dựng: `python -X utf8 -I scripts/cam_nang_draft.py E:\agentcut-tools\specs\cn_<id>.json`, rồi **luôn** `dung-video-dao/scripts/fixmeta.py "<tên project>"`. Script tạo: track `nen` (nền trơn), `b-roll`, `chu`, `nhac nen` (có fade ra) và `giong doc` (đưa về -14 LUFS) nếu có VO.
3. Soát bằng `qc-ban-tin`, chỉ mục còn dùng: mức giọng (-14 ± 1,5 LUFS), nhạc dưới giọng ≥ 12 LU, đỉnh ≤ -1 dBFS (có VO thì chạy `peak_fix.py`), đặt tên. Soát thêm của bản này: chữ hiện đủ 2,2 s, chữ không che cảnh quan trọng, bài nhạc đủ dài, tổng thời lượng so với mục tiêu.
4. Đặt tên project theo hook mở đầu + đuôi `-Dao` hoặc `-Huyền` (project thử thì thêm tiền tố `TEST`).
**Dừng 5 (giao anh):** tên project, thời lượng, số cảnh B-roll và số ý nền trơn, mood và bài nhạc, mức volume. Nói rõ **chưa kiểm tra**: chưa mở project trong CapCut (không xem được hình thật), chưa nghe nhạc và chưa nghe tiếng bản xuất.

Báo anh mở CapCut ở trang chủ để thấy project mới. Anh bảo sửa thì quay lại đúng bước (chia ý → 1, hình → 2, chữ → 3, nhạc → 4), dựng sang bản mới nếu project cũ anh đã mở hoặc đã sửa.

## Giới hạn nói thật (đã thử thế nào)
- `cam_nang_draft.py` đã dựng thử một project `TEST` từ kịch bản giả (6 ý, 3 cảnh B-roll, 1 bài nhạc): file draft ra đủ 4 track, nền và B-roll 1080×1920, nhạc có fade, volume đúng. **Chưa mở project trong CapCut** nên chưa biết hình thật, vị trí chữ và độ rõ chữ trên cảnh.
- **Chưa chạy với kịch bản thật và giọng đọc thật.** Nhánh có VO chưa thử.
- Em không nghe được nhạc và tiếng; mood là số đo cộng gợi ý của earshot, anh duyệt cuối.
- Chữ dài hơn 1 dòng chưa tự xuống dòng: giữ chữ ngắn (≤ 8 chữ) hoặc sửa tay trong CapCut.
