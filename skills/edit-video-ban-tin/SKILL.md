---
name: edit-video-ban-tin
description: Làm bản tin tuyển dụng (dạng 1, một người nói về công ty, thưởng, lương, ký túc, xe) từ clip thô ra project CapCut sửa tiếp được, tập trung vào CẮT SÁT LỜI và GHÉP B-ROLL - học style nếu có video mẫu, cắt sát lời, ghép B-roll từ kho E:\broll, soát QC phần cắt và giọng. Không làm chữ nhảy, SFX hay nhạc nền. Skill đồng bộ, ghép từ vlog-style-analyzer + dung-video-dao + cat-sat-loi + ghep-broll + qc-ban-tin + earshot. Dùng khi anh Duy gửi clip thô và nói "edit video bản tin", "dựng bản tin", "cắt và thêm B-roll", hoặc gửi video mẫu bản tin muốn dựng giống.
---

# Edit video bản tin: cắt + B-roll (skill đồng bộ)

Bản tin = **dạng 1** của `dung-video-dao`: một người nói về tuyển dụng, ra **project CapCut draft** đuôi `-Dao` hoặc `-Huyền`. Bản dựng chỉ có **giọng gốc đã cắt sát lời + B-roll**: **không chữ nhảy, không SFX, không nhạc nền**. Skill này chỉ điều phối thứ tự và chỗ dừng chờ anh. **Không chép lại luật của skill lẻ**: tới bước nào thì gọi skill đó bằng Skill tool và làm theo nó.

| Skill lẻ | Vai trong bộ |
|---|---|
| `vlog-style-analyzer` | Học style từ video mẫu (chỉ khi có mẫu) |
| `dung-video-dao` | Máy dựng: kiểm tra clip, chép lời, cắt thật, tạo draft CapCut, `fixmeta` |
| `cat-sat-loi` | Luật cắt: quyết định bỏ đoạn nào |
| `ghep-broll` | Chọn chỗ, cảnh và mốc B-roll từ kho `E:\broll` |
| `qc-ban-tin` | Soát phần cắt, lời và mức giọng; đặt tên |
| `earshot` | Nghe lại chỗ nối (nếu đã cài) |

Chữ nhảy (`nhay-text`) và SFX (`sfx-sang-tao`) vẫn còn trong kho nhưng **không thuộc bộ này**. Anh bảo thêm thì gọi riêng, không tự thêm.

Trả lời anh Duy bằng tiếng Việt, xưng "em".

## Luật chung của bộ
- **Chạy theo thứ tự, dừng chờ anh ở 3 chỗ** (ghi ở dưới).
- **Luật an toàn của `dung-video-dao` luôn giữ:** không tạo lại project anh đã sửa, kiểm tra `.locked`, sao lưu trước khi sửa, mọi thứ nặng để trên `E:\agentcut-tools`.
- **Giữ nguyên con số, lương, thưởng, quyền lợi, địa điểm, câu kêu gọi.** Tên em đoán (công ty, địa danh) phải báo lại.
- Nhiều clip: chốt clip nào thành video nào trước khi dựng.
- Giữ lại **mã video (id)** của từng clip qua các bước.
- **Clip đã dựng rồi** (đã có `specs/<id>.json`, `out/<id>.segs.json` hoặc project trong `E:\capcut\CapCut Drafts`): kiểm tra trước, **không ghi đè**. Làm bản mới dưới id khác (vd. `<id>t`) và tên project có tiền tố `TEST` hoặc khác hẳn. `draft.py` dùng `allow_replace=True`: tạo project trùng tên là **xoá project cũ**. Trước khi sửa `specs/scenes.json` (dùng chung cho mọi clip) phải sao lưu vào `E:\agentcut-tools\backup\`.
- **Project đang mở trong CapCut (`.locked`) thì không chạy gì lên nó** (`draft_plus.py`, `fixmeta.py`, `peak_fix.py`). Dựng sang tên khác hoặc nhờ anh về trang chủ.
- **Lệnh Python có tiếng Việt:** dùng `python -X utf8 -I …`. Cờ `-I` bỏ qua `PYTHONIOENCODING`.
- Mốc từ của Whisper có thể lệch 0,1–0,3 s so với tiếng thật: xác nhận mốc cắt bằng đường năng lượng (`en/<id>.json`) trước khi chốt.

## Quy trình

### Bước 0. Học style (chỉ khi có video mẫu)
1. Gọi `vlog-style-analyzer` với video mẫu.
2. Bảng style chỉ **bổ sung** (nhịp cắt, kiểu mở đầu), không thay luật của `cat-sat-loi` và `qc-ban-tin`.
3. **Dừng 1:** đưa bảng style vài dòng, hỏi áp dụng phần nào. Không có mẫu thì bỏ qua.

### Bước 1. Chuẩn bị clip (`dung-video-dao`)
Gọi `dung-video-dao`, chọn **dạng 1 / bản tin**, làm phần chuẩn bị: kiểm tra clip (độ dài, xoay, lệch tiếng), chép lời, đo năng lượng. Lời chép đã có trong `E:\agentcut-tools\tx\` hoặc `b<ngày>\tx\` thì dùng lại, đừng chép lại. Whisper bịa câu ở chỗ ồn thì chép lại đoạn đó theo skill đó.

### Bước 2. Cắt (`cat-sat-loi` rồi `dung-video-dao`)
1. Gọi `cat-sat-loi` trên lời chép, ra danh sách đoạn bỏ. Mốc cắt kiểm bằng đường năng lượng.
2. Đưa danh sách vào `dung-video-dao` (`scripts/cut.py`) để **cắt thật**, vá mốc nếu năng lượng cho thấy cắt vào chữ kế, rồi chạy QC lời (`qc_audio.py`: ghép tiếng bản cắt, chép lại, không mất chữ hay con số).
3. **Dừng 2:** gửi anh **lời đã cắt** (từng đoạn giữ kèm mốc), phần trăm đã bỏ, và chỗ em phân vân (nhất là các lần nói lại cả câu: em giữ lần nào, vì sao). Chờ anh duyệt cách cắt trước khi ghép B-roll.

### Bước 3. B-roll (`ghep-broll`)
1. Gọi `ghep-broll`, lập **bảng B-roll** từ lời đã cắt. Cảnh lấy từ kho `E:\broll`.
2. **Dừng 3:** gửi bảng (mốc, lời, clip và đoạn, cảnh, có cần ghi "Hình ảnh minh hoạ" không, và câu nào chưa có cảnh trong kho). Chờ anh duyệt. Anh chưa duyệt hoặc bảo bỏ B-roll thì vẫn dựng bản chỉ có cắt và ghi rõ trong báo cáo.
3. Cắt sẵn từng cảnh đã duyệt bằng `ghep-broll/scripts/prep_broll.py` (chuẩn hoá xoay, 1080×1920) và ghi `specs/broll_<id>.json` (`[{"t":…, "len":…, "clip":"…"}]`, mốc là thời gian trên timeline đã cắt).

### Bước 4. Tạo draft (`dung-video-dao`)
1. Tạo scenes rỗng cho id này (`"scenes": []`, `title` là tên project, khác mọi project đang có), rồi chạy:
   `CUT_ONLY=1 VOICE_DB=<dB, mặc định bỏ> python -X utf8 -I dung-video-dao/scripts/draft_plus.py <id>`
   `draft_plus.py` (nằm trong skill `dung-video-dao`) gói `draft.py`, chỉ giữ **track giọng đã cắt + track B-roll**. `VOICE_DB=<dB>` ép mức giọng; để trống thì `draft.py` tự đưa về -14 LUFS. **Đo đỉnh nguồn trước** (`astats` hoặc `ebur128=peak=true` trên file stereo, không dùng `-ac 1`): nếu ở -14 LUFS mà đỉnh vượt -1 dBFS thì làm bản limiter của nguồn theo `qc-ban-tin`, đặt `src` trong `specs/<id>.json` là bản đó và dựng với `VOICE_DB=0`. Chỉ dùng `VOICE_DB=-x` khi giọng nguồn chỉ hơi to (hạ cho tới khi đủ đỉnh làm giọng nhỏ hơn -15,5 LUFS thì không chấp nhận được).
2. **Luôn chạy `fixmeta.py "<tên project>"`.**
3. Đặt tên project theo hook mở đầu + đuôi `-Dao` hoặc `-Huyền`.

### Bước 5. Soát và nghe (`qc-ban-tin`, `earshot`)
1. Gọi `qc-ban-tin`, chỉ các mục **không phụ thuộc chữ/SFX/nhạc**: chỗ cắt (cụt chữ, hơi thở, nghỉ câu 0,22–0,35 s cuối câu và 0,08–0,2 s giữa câu), lời nói (sót nói dở, mất con số, mất hook), mức giọng (-14 ± 1,5 LUFS, đỉnh ≤ -1 dBFS), hình (nhảy tư thế ở chỗ cắt, B-roll hiển thị đúng chiều, hình–tiếng hết cùng lúc), rồi đặt tên theo hook. Bỏ qua mục chữ tóm ý, nhạc nền và SFX vì bản này không có.
2. Gọi `earshot` nghe file tiếng bản cắt (`E:\agentcut-tools\tmp\qc_<id>.wav`) nếu đã cài. Chưa cài thì ghi "chưa nghe", chỉ báo số đo.
3. Lỗi ở chỗ cắt thì sửa thẳng vào mốc rồi dựng lại draft (project do em tạo, anh chưa mở), soát lại **một lần**. Còn lỗi thì ghi vào báo cáo.

### Giao cho anh
Gửi bảng: tên project, thời lượng gốc → sau cắt, phần trăm đã bỏ, số cảnh B-roll và phần trăm thời lượng còn hình người nói. Báo cáo ngắn:
- tên em đoán chưa chắc đúng,
- kết quả soát QC (chỗ nối, mức giọng) và nghe tiếng,
- việc chưa kiểm tra.

Báo anh mở CapCut ở trang chủ để thấy project mới. Anh bảo sửa thì quay lại đúng bước (mốc cắt → bước 2, B-roll → bước 3), dựng lại sang bản mới nếu project cũ anh đã mở hoặc đã sửa.
