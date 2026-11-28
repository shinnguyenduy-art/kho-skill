---
name: edit-video-rep-cmt
description: Làm video rep comment (dạng 2, người nói trả lời một bình luận) từ clip thô ra project CapCut sửa tiếp được. Giống bản tin (cắt sát lời + ghép B-roll, không chữ nhảy, SFX hay nhạc nền) nhưng đầu video có hộp "Trả lời bình luận của <tên>" kiểu TikTok. Skill đồng bộ, ghép từ vlog-style-analyzer + dung-video-dao + cat-sat-loi + hop-comment + ghep-broll + qc-ban-tin + earshot. Dùng khi anh Duy gửi clip thô và nói "edit video rep cmt", "rep comment", "dạng 2", "làm hộp bình luận rồi cắt, thêm B-roll".
---

# Edit video rep comment: hộp comment + cắt + B-roll (skill đồng bộ)

Rep comment = **dạng 2** của `dung-video-dao` = bản tin (`edit-video-ban-tin`) **cộng hộp bình luận ở đầu video**. Ra **project CapCut draft** đuôi `-Dao` hoặc `-Huyền`, chỉ có **giọng gốc đã cắt sát lời + hộp comment + B-roll**: **không chữ nhảy, không SFX, không nhạc nền**. Skill này chỉ điều phối thứ tự và chỗ dừng chờ anh. **Không chép lại luật của skill lẻ**: tới bước nào thì gọi skill đó bằng Skill tool và làm theo nó.

| Skill lẻ | Vai trong bộ |
|---|---|
| `vlog-style-analyzer` | Học style từ video mẫu (chỉ khi có mẫu) |
| `dung-video-dao` | Máy dựng: kiểm tra clip, chép lời, cắt thật, tạo draft CapCut, `fixmeta` |
| `cat-sat-loi` | Luật cắt: quyết định bỏ đoạn nào |
| `hop-comment` | Hộp "Trả lời bình luận của <tên>": câu, tên, mốc tắt, PNG |
| `ghep-broll` | Chọn chỗ, cảnh và mốc B-roll từ kho `E:\broll` |
| `qc-ban-tin` | Soát phần cắt, lời, mức giọng; đặt tên |
| `earshot` | Nghe lại chỗ nối (nếu đã cài) |

Anh nói **"không cần comment"** thì làm bản tin (`edit-video-ban-tin`). Chữ nhảy và SFX không thuộc bộ này, anh bảo thì gọi riêng.

Trả lời anh Duy bằng tiếng Việt, xưng "em".

## Khác bản tin ở đâu
1. **Hộp comment** ở đầu: bước 3, do `hop-comment` làm.
2. **Câu người nói đọc bình luận ở đầu clip là hook: giữ.** Chỉ bỏ phần khởi động trước nó (nói với người quay, "quay chưa"…). Đừng để `cat-sat-loi` cắt mất câu bình luận.
3. **Không B-roll trong lúc hộp hiện** (từ giây 0 đến mốc `until`), và B-roll không phủ lên chỗ người nói chuyển từ đọc sang trả lời.
4. QC thêm các mục về hộp comment (xem bước 6).

## Luật chung của bộ
- **Chạy theo thứ tự, dừng chờ anh ở 3 chỗ** (ghi ở dưới).
- **Luật an toàn của `dung-video-dao` luôn giữ:** không tạo lại project anh đã sửa, kiểm tra `.locked`, sao lưu trước khi sửa, mọi thứ nặng để trên `E:\agentcut-tools`.
- **Giữ nguyên con số, lương, thưởng, quyền lợi, địa điểm, câu kêu gọi.** Tên em đoán hoặc em đặt (công ty, địa danh, **người bình luận**) phải báo lại.
- Nhiều clip: chốt clip nào thành video nào trước khi dựng. Giữ **mã video (id)** của từng clip qua các bước.
- **Clip đã dựng rồi** (đã có `specs/<id>.json`, `out/<id>.segs.json`, `bubbles/<id>.png` hoặc project trong `E:\capcut\CapCut Drafts`): kiểm tra trước, **không ghi đè**. Làm bản mới dưới id khác (vd. `<id>t`) và tên project có tiền tố `TEST`. `draft.py` dùng `allow_replace=True`: tạo trùng tên là **xoá project cũ**. Trước khi sửa `specs/scenes.json` (dùng chung cho mọi clip) sao lưu vào `E:\agentcut-tools\backup\`.
- **Project đang mở trong CapCut (`.locked`) thì không chạy gì lên nó.** Dựng sang tên khác hoặc nhờ anh về trang chủ.
- **Lệnh Python có tiếng Việt:** `python -X utf8 -I …`.
- Mốc từ của Whisper lệch 0,1–0,3 s so với tiếng thật: xác nhận mốc bằng đường năng lượng (`en/<id>.json`) trước khi chốt.

## Quy trình

### Bước 0. Học style (chỉ khi có video mẫu)
Gọi `vlog-style-analyzer`; bảng style chỉ **bổ sung** (nhịp cắt, kiểu mở đầu), không thay luật của `cat-sat-loi`, `hop-comment`, `qc-ban-tin`. **Dừng 1:** đưa bảng style vài dòng, hỏi áp dụng phần nào. Không có mẫu thì bỏ qua.

### Bước 1. Chuẩn bị clip (`dung-video-dao`)
Gọi `dung-video-dao`, chọn **dạng 2 / rep comment**, làm phần chuẩn bị: kiểm tra clip (độ dài, xoay, lệch tiếng), chép lời, đo năng lượng. Lời chép đã có thì dùng lại. Whisper bịa câu ở chỗ ồn thì chép lại đoạn đó.

### Bước 2. Cắt (`cat-sat-loi` rồi `dung-video-dao`)
1. Gọi `cat-sat-loi` trên lời chép, **với luật riêng: câu đọc bình luận ở đầu clip là hook, giữ**. Mốc cắt kiểm bằng đường năng lượng.
2. Đưa danh sách bỏ vào `dung-video-dao` (`scripts/cut.py`) để cắt thật, rồi QC lời (`qc_audio.py`): ghép tiếng bản cắt, chép lại, không mất chữ hay con số.

### Bước 3. Hộp comment (`hop-comment`)
Gọi `hop-comment` trên lời chép và đoạn đã giữ: chọn câu bình luận (nguyên văn từ lời đọc ở đầu), tên người bình luận, mốc `until`, vẽ `bubbles/<id>.png`, ghi `comment` vào `specs/scenes.json`, kiểm không che mặt.
**Dừng 2:** gửi anh gộp **cách cắt** (lời đã cắt từng đoạn kèm mốc, phần trăm đã bỏ, chỗ phân vân như lần nói lại em giữ lần nào) và **hộp comment** (tên em đặt hay anh đưa, nguyên văn câu bình luận, mốc `until`, ảnh ghép đã kiểm). Chờ anh duyệt trước khi ghép B-roll.

### Bước 4. B-roll (`ghep-broll`)
1. Gọi `ghep-broll`, lập **bảng B-roll** từ lời đã cắt. Cảnh lấy từ kho `E:\broll`. **Không đặt cảnh nào từ giây 0 đến `until`** (theo timeline đã cắt).
2. **Dừng 3:** gửi bảng (mốc, lời, clip và đoạn, cảnh, cảnh nào nên ghi "Hình ảnh minh hoạ", câu nào chưa có cảnh). Chờ anh duyệt. Chưa duyệt hoặc bảo bỏ thì vẫn dựng bản có hộp comment + cắt, ghi rõ.
3. Cắt sẵn từng cảnh đã duyệt bằng `ghep-broll/scripts/prep_broll.py` và ghi `specs/broll_<id>.json`.

### Bước 5. Tạo draft (`dung-video-dao`)
1. `CUT_ONLY=1 VOICE_DB=<dB, mặc định bỏ> python -X utf8 -I dung-video-dao/scripts/draft_plus.py <id>` (`scenes` của id này phải có `"scenes": []` và khối `comment`). Draft có **track giọng đã cắt + track B-roll + track hộp comment** (từ 0 s đến `until`). `VOICE_DB=<dB>` ép mức giọng; để trống thì `draft.py` tự đưa về -14 LUFS. **Đo đỉnh nguồn trước** (`astats` hoặc `ebur128=peak=true` trên file stereo, không dùng `-ac 1`): nếu ở -14 LUFS mà đỉnh vượt -1 dBFS thì làm bản limiter của nguồn theo `qc-ban-tin`, đặt `src` trong `specs/<id>.json` là bản đó và dựng với `VOICE_DB=0`. Chỉ dùng `VOICE_DB=-x` khi giọng nguồn chỉ hơi to (hạ cho tới khi đủ đỉnh làm giọng nhỏ hơn -15,5 LUFS thì không chấp nhận được). Script từ chối nếu project đang mở hoặc đã có project cùng tên (chỉ ghi đè khi `REPLACE=1`, cho project em tự tạo).
2. **Luôn chạy `fixmeta.py "<tên project>"`.**
3. Đặt tên project theo **câu hook** (câu bình luận hoặc câu mở đầu thật của người nói, ≤ 10 từ) + đuôi `-Dao` hoặc `-Huyền`.

### Bước 6. Soát và nghe (`qc-ban-tin`, `earshot`)
1. Gọi `qc-ban-tin` các mục **không phụ thuộc chữ/SFX/nhạc** (chỗ cắt, lời, mức giọng, hình, đặt tên). **Thêm các mục hộp comment:**
   - chữ trong hộp **khớp từng chữ** với lời người nói đọc (trừ chính tả đã sửa);
   - hộp **tắt đúng lúc** người nói đọc xong (không tắt giữa câu, không còn khi đã sang phần trả lời);
   - hộp **không che mặt** (ghép lên khung hình rồi xem);
   - **không B-roll** trong lúc hộp hiện.
2. Gọi `earshot` nghe file tiếng bản cắt nếu đã cài; chưa cài thì ghi "chưa nghe", chỉ báo số đo.
3. Lỗi ở chỗ cắt hoặc hộp thì sửa rồi dựng lại draft (project em tạo, anh chưa mở), soát lại **một lần**.

### Giao cho anh
Bảng: tên project, thời lượng gốc → sau cắt, phần trăm đã bỏ, hộp comment (tên, câu, thời gian hiện), số cảnh B-roll và phần trăm còn hình người nói. Báo cáo ngắn: tên em đặt, kết quả QC, việc chưa kiểm tra. Báo anh mở CapCut ở trang chủ. Anh bảo sửa thì quay lại đúng bước (câu hay tên bình luận → bước 3, mốc cắt → bước 2, B-roll → bước 4), dựng bản mới nếu project cũ anh đã mở hoặc đã sửa.
