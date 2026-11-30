---
name: vlog-cut
description: Cut/dựng vlog từ nhiều clip quay thô (DJI .MP4/.LRF, iPhone .MOV, dọc hoặc ngang) thành bản dựng kể chuyện hoàn chỉnh - đọc hình + lời thoại (Whisper chạy trên máy), lên mạch hook → thân → kết, cắt đúng ranh giới chữ không mất tiếng, xuất mp4 + phụ đề .srt + project CapCut sửa tiếp được, có bản 9:16 cắt theo mặt người và làm mờ mặt khi cần. Dùng mỗi khi anh Duy gửi thư mục/loạt clip vlog và nói "cut vlog", "dựng vlog", "làm vlog từ mấy clip này", "check xem được mấy vlog", "vlog trải nghiệm…", "cho bản 9:16", "làm mờ mặt", kể cả khi chỉ dán đường dẫn clip. Không dùng cho video tuyển dụng dạng bản tin/rep comment/phỏng vấn (dùng dung-video-dao) hay chỉ thêm hiệu ứng cho video đã cắt (dùng vlog-cook).
---

# Cut vlog từ clip thô

Mục tiêu: từ đống clip quay thô, ra một vlog **kể chuyện bằng hình** mà người xem hiểu được, nghe trọn câu, kèm project CapCut để anh sửa tiếp. Hiệu ứng, chữ to, SFX là việc của `vlog-cook` sau đó.

## Bài học đã rút ra (vì sao quy trình như dưới)

- **Lời thoại quyết định chất lượng.** Lần đầu cắt chỉ theo hình, bản dựng giữ ~45% đoạn nói và cụt câu ở 7/16 cảnh, anh thấy "nhanh, mất trò chuyện". Phải có lời thoại trước khi chọn cảnh.
- **Không cắt giữa chữ.** Điểm cắt luôn kéo về ranh giới chữ (snap_cuts.py), đệm 0.15 s trước / 0.2 s sau.
- **Whisper hay bịa câu** ở đoạn im/nhạc ("Hãy subscribe cho kênh…", "Hẹn gặp lại các bạn trong những video tiếp theo") - script đã lọc, nhưng thấy câu lạ ở cuối clip hoặc bị nén vào < 0.5 s thì đừng tin.
- **ElevenLabs transcribe có thể lỗi "Flow not found"** - dùng Whisper trên máy (miễn phí, GPU RTX có sẵn).
- **Không bao giờ ghi đè/xoá project CapCut đã có** - anh có thể đang mở nó (đã từng xoá mất file khi CapCut đang mở). Luôn đặt tên mới.
- **Ưu tiên kể chuyện bằng hình**: hình khớp lời (nói món ăn thì thấy món ăn), có mở – phát triển – cao trào – kết.

## Công cụ

Scripts ở `~/.claude/skills/vlog-cut/scripts/` (gọi tắt `$S`). Chạy python hệ thống với `-I` (trừ transcribe dùng python của venv Whisper). Cần ffmpeg/ffprobe, numpy, opencv (≥4.8, có FaceDetectorYN), pillow. Project CapCut cần bộ AGENT CUT tại `E:/agentcut-tools` (pycapcut + fixmeta) và thư mục `E:/capcut/CapCut Drafts`.

Đặt mọi file làm việc trong một thư mục con cạnh clip, ví dụ `<thư mục clip>/_vlog/` (tx/ cho lời thoại, sheets/, file cut và bản dựng). Không ghi vào thư mục clip gốc ngoài thư mục con này.

## Quy trình

### 1. Đo và đọc hình (song song với bước 2)
```
python -I $S/overview.py <_vlog>/sheets <clip hoặc thư mục>... 
```
Xem **tất cả** ảnh `tong-quan_*.jpg`: mỗi clip quay gì, ở đâu, ai, chặng nào của chuyến đi. Chú ý giờ quay trong tên file để xếp thứ tự thời gian. Nếu anh chỉ gửi một phần clip trong thư mục, chỉ dùng các clip anh gửi.

### 2. Lấy lời thoại
```
python -I $S/setup_whisper.py            # lần đầu: in WHISPER_PY=...
<WHISPER_PY> -I $S/transcribe.py <_vlog>/tx <clip hoặc thư mục>...
python -I $S/overview.py <_vlog>/sheets <clip>... --tx <_vlog>/tx   # ra loi-thoai-tong.txt
```
Chạy nền (run_in_background) - ~1 phút xử lý mỗi 10–15 phút quay trên GPU. Đọc toàn bộ `loi-thoai-tong.txt`. Có thể grep câu đắt: "chưa bao giờ", "lần đầu", "kết thúc", "đẹp", giá tiền, cảm xúc.

### 3. Lên mạch truyện → cut.json
Viết `<_vlog>/cut.json`, mỗi phần tử một cảnh:
```json
{"phan": "HOOK", "doan": "mô tả + câu nói", "file": "E:/.../clip.MP4", "in": 4.9, "out": 15.9}
{"phan": "LÊN ĐƯỜNG", "doan": "Đường đèo (cảnh)", "file": "...", "in": 18, "out": 24, "broll": true, "vol": 0.4}
```
Nguyên tắc dựng:
- **Hook 5–20 s**: câu nói nêu chủ đề/thử thách (anh hay nói kiểu "series đến những nơi mình chưa từng đến") hoặc ghép 2–4 câu vui/đắt nhất + vài cảnh đẹp 2 s. Đừng để hook trùng nguyên văn câu kết.
- **Thân** theo thời gian thực của chuyến đi, chia chặng; mỗi chặng 1 hành động/1 câu chuyện rõ; nối chặng bằng cảnh đường/b-roll 3–6 s.
- **Giữ trọn câu trò chuyện có nội dung**; bỏ đoạn vấp, nói lặp, chửi thề, chuyện riêng tư không liên quan, đoạn chờ.
- **Kết**: đoạn anh nói lúc về/tổng kết (anh thường chỉ định clip kết) + nếu anh muốn "chạy cảnh" thì 20–30 s cảnh đẹp không lời, mờ dần.
- Độ dài: hỏi nếu chưa rõ; mặc định vlog ngắn dọc 2–4 phút, vlog du lịch ngang 6–8 phút (đủ chất liệu thì đừng ép ngắn mà mất lời).
- Video tuyển dụng: người lao động lộ mặt - nhắc anh xin phép trước khi đăng; chỉ làm mờ khi anh yêu cầu (bước 6).

Rồi chuẩn hoá theo chữ:
```
python -I $S/snap_cuts.py <_vlog>/cut.json <_vlog>/tx
```
Đọc lời in ra từng cảnh: câu có trọn không, có `<<< CẮT GIỮA CHỮ` không, tổng độ dài. Sửa in/out tay rồi chạy lại đến khi sạch.

### 4. Dựng + soát
```
python -I $S/render.py <_vlog>/cut.json <_vlog>/<tên>_ban-1.mp4 --size 1920x1080   # hoặc 1080x1920 nếu clip dọc
python -I $S/check_sheet.py <_vlog>/<tên>_ban-1.mp4 <_vlog>/_kiemtra.jpg
```
Render chạy nền nếu > 3 phút. Xem ảnh kiểm tra (đúng mạch, không khung đen/lệch), rồi xoá ảnh kiểm tra. Âm đã chuẩn -14 LUFS.

### 5. Phụ đề + project CapCut
```
python -I $S/make_subs.py <_vlog>/cut.json <_vlog>/tx <_vlog>/<tên>_phu-de --fix <_vlog>/fix.json
python $S/capcut_draft.py <_vlog>/cut.json "<Tên project>" --subs <_vlog>/<tên>_phu-de.json --size 1920x1080
```
`fix.json` sửa chữ Whisper nghe nhầm (tên riêng, địa danh: "Cà Nông"→"Canon", "Tâm Đảo"→"Tam Đảo", "giã quỳ"→"dã quỳ"…). Báo anh: tắt rồi mở lại CapCut để thấy project.

### 6. Tuỳ chọn
- **Bản 9:16 từ nguồn ngang**: `face_center.py cut.json` → sửa `cx` về 960 cho cảnh phong cảnh bị đẩy sát mép → `render.py ... --size 1080x1920 --vertical` → `capcut_draft.py ... --size 1080x1920 --vertical`. Báo anh: cảnh đông người sẽ mất người ở mép.
- **Làm mờ mặt** (chỉ khi anh yêu cầu): `blur_faces.py <clip> <a> <b> <out.mp4> --keep-red --debug <dir>`; soát ảnh debug, sửa bằng `--force`/`--box`; trong cut.json đổi `"file"` sang out.mp4, thêm `"offset": a`, giữ `"clip"` = tên clip gốc (để tra lời thoại). Rất chậm - báo anh trước thời gian; anh có thể bỏ giữa chừng.
- **Nhiều vlog từ một buổi quay**: chia theo lớp nội dung (vd. hành trình vs trò chuyện), mỗi vlog một cut.json riêng, không dùng chung giây quay.

## Bàn giao cho anh

Gửi mp4 bằng SendUserFile, rồi trả lời gồm: bảng mạch truyện (thời điểm – phần – nội dung/câu nói chính), tên project CapCut, file .srt, và **lưu ý thật**: chữ phụ đề có thể sai, chưa mở thử trong CapCut, cảnh nào bị bỏ và vì sao, ai lộ mặt. Bước tiếp gợi ý: cook bằng `vlog-cook`.
