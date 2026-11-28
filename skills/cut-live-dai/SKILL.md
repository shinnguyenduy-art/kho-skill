---
name: cut-live-dai
description: Cắt một buổi live dài tuyển dụng KCN (1–3 tiếng) thành nhiều clip ngắn 9:16, chia hạng A (đoạn liền mạch tốt nhất) và hạng B (chắp vá nhiều mảnh thành nội dung hoàn chỉnh có nghĩa), mỗi clip ra project CapCut chỉ có giọng đã cắt sát lời + B-roll từ kho E:\broll, không chữ, SFX, nhạc nền. Skill đồng bộ, ghép từ long-to-shorts + chon-doan-live + cat-sat-loi + ghep-broll + qc-ban-tin + earshot. Dùng khi anh Duy gửi video live dài và nói "cut live dài", "cắt live", "lọc clip từ buổi live", "băm live thành clip".
---

# Cut live dài: clip hạng A và B, cắt + B-roll (skill đồng bộ)

Từ **một buổi live dài**, ra **nhiều clip ngắn**, mỗi clip một **project CapCut** chỉ có **giọng đã cắt sát lời + B-roll** (không chữ nhảy, không phụ đề, không SFX, không nhạc nền). Clip chia hai hạng:
- **Hạng A**: đoạn liền mạch tốt nhất, tự đứng được. Làm trước, A01 là tốt nhất.
- **Hạng B (chắp vá)**: ghép các mảnh rải rác trong live thành **một nội dung hoàn chỉnh có nghĩa**.

Skill này chỉ điều phối thứ tự và chỗ dừng chờ anh. **Không chép lại luật của skill lẻ**: tới bước nào thì gọi skill đó bằng Skill tool và làm theo nó.

| Skill lẻ | Vai trong bộ |
|---|---|
| `long-to-shorts` | Máy dựng: Whisper lấy lời, đọc lời, khung 9:16 theo mặt người, cắt hàng loạt, project CapCut |
| `chon-doan-live` | Chọn đoạn và chia hạng A/B, ra `shorts.json` |
| `cat-sat-loi` | Luật cắt: bỏ nói dở, lặp, ậm ừ trong từng clip |
| `ghep-broll` | Chọn cảnh B-roll từ kho `E:\broll` cho từng clip |
| `qc-ban-tin` | Soát chỗ cắt, lời, mức giọng của từng clip |
| `earshot` | Nghe lại chỗ nối (nếu đã cài) |

Chữ nhảy, phụ đề cháy và SFX **không thuộc bộ này**; anh bảo thì gọi riêng. Trả lời anh Duy bằng tiếng Việt, xưng "em".

## Luật chung của bộ
- **Chạy theo thứ tự, dừng chờ anh ở 2 chỗ** (ghi ở dưới).
- **Không ghi đè project CapCut đã có** (anh có thể đang mở): `build_shorts.py` bỏ qua tên trùng. Tên project là `<Tiền tố> <ten>`, tiền tố do anh đặt hoặc lấy tên buổi live + ngày.
- **Mọi file làm việc** nằm trong `<thư mục video>/_shorts_<tên video>/`. Việc nặng (model, render) dùng ổ E.
- **Giữ nguyên con số, lương, thưởng, quyền lợi, địa điểm, điều kiện.** Tên em đoán phải báo lại.
- **Lệnh Python có tiếng Việt:** `python -X utf8 -I …`. Không dùng `-ac 1` để đo đỉnh âm thanh (cộng hai kênh, cao hơn thật 3 dB).
- Người lộ mặt (người xem, khách) và tên riêng người thật trong live: báo anh, không tự quyết.
- Whisper bịa câu ở chỗ im hoặc nhạc: đoạn có câu lạ ở chỗ lặng thì không chọn.

## Quy trình

### Bước 1. Lời của live (`long-to-shorts`)
1. Gọi `long-to-shorts` và làm bước lấy lời: `setup_whisper.py`, `transcribe.py` (chạy nền; live 1 giờ mất khoảng 5 phút trên card), `doc_loi.py` ra `loi/loi_XX.txt`.
2. Trong lúc chờ, hỏi anh **một lần** những thứ chưa rõ: công ty chính của buổi live, tên riêng hay bị nghe nhầm (làm `fix.json`), số lượng clip mong muốn, tiền tố tên project. Anh không trả lời thì dùng mặc định (lấy hết đoạn đủ tốt, 30–60 s).

### Bước 2. Chọn đoạn và chia hạng (`chon-doan-live`)
Gọi `chon-doan-live`: đọc **hết** lời, lập bảng mỏ nội dung theo chủ đề (kèm con số đã nghe để bắt mâu thuẫn), chọn **hạng A** rồi **hạng B**, ghi `shorts.json` (có `hang`, `dan_y`, `nguon`, `ghi_chu`).

### Bước 3. Cắt sát lời trong từng clip (`cat-sat-loi`)
1. Với từng clip, gọi `cat-sat-loi` trên lời của các cut: bỏ nói dở, lặp, ậm ừ bằng cách chia thành nhiều cut nhỏ. Hạng B thì **không đụng ranh giới giữa các mảnh**, chỉ làm sạch trong từng mảnh.
2. `python -X utf8 -I long-to-shorts/scripts/build_shorts.py shorts.json tx out --plan` kéo điểm cắt về ranh giới chữ và cho biết khung từng cut. Sau đó `python -X utf8 -I long-to-shorts/scripts/timeline.py shorts.json tx` in lời từng clip **theo timeline của clip**. Đọc lại như người xem lần đầu: câu đầu có giữ chân không, có cụt ý không, hạng B có chỗ phải đoán không.
3. **Dừng 1:** gửi anh **bảng kế hoạch** theo hạng (hạng, tên, hook, độ dài, câu mở đầu, đoạn gốc mm:ss). Hạng B thêm **dàn ý** và **từng mảnh với mốc gốc**, và **mâu thuẫn con số** nếu có (em chọn lần nào, vì sao). Chờ anh duyệt cách chọn trước khi làm B-roll.

### Bước 4. B-roll (`ghep-broll`)
1. Gọi `ghep-broll`, lập **bảng B-roll cho từng clip** từ lời theo timeline (`timeline.py --json`). Cảnh lấy từ kho `E:\broll`. Không đặt cảnh trong 2 giây đầu của clip. Trong cùng clip không dùng một cảnh hai lần; **hai clip liền nhau tránh trùng cảnh** (kho chỉ 118 clip, clip khác nhau được dùng lại cảnh).
2. **Dừng 2:** gửi bảng B-roll (gộp theo clip). Chờ anh duyệt. Chưa duyệt thì vẫn dựng bản chỉ có cắt, ghi rõ.
3. Cắt sẵn từng cảnh đã duyệt bằng `ghep-broll/scripts/prep_broll.py` và ghi vào từng clip trong `shorts.json` khối `"broll": [{"t":…, "len":…, "clip":"…"}]` (mốc theo timeline của clip).

### Bước 5. Dựng hàng loạt (`long-to-shorts`)
`python -X utf8 -I long-to-shorts/scripts/build_shorts.py shorts.json tx out --fix fix.json --no-burn --no-text --draft-gain --capcut "<Tiền tố>"` (chạy nền, 30–60 s mỗi clip).
- `--no-burn`: mp4 sạch, không phụ đề. `--no-text`: project CapCut chỉ có video + B-roll. `--draft-gain`: giọng trong project được đưa về -14 LUFS bằng volume.
- Ra: `<ten>.mp4` (9:16, -14 LUFS, đã loudnorm), project CapCut mỗi clip, `_kiem-tra.jpg`.
- **Hai kiểu project:** mặc định project tham chiếu **live gốc** và giữ từng cut để anh sửa điểm cắt trong CapCut; nhưng giọng live thu to có thể vỡ khi xuất. Thêm `--baked` thì project dùng **chính file mp4 đã dựng** (một đoạn video, đã -14 LUFS, đỉnh -1,5 dBTP): an toàn về âm thanh, **không sửa được điểm cắt trong CapCut**. Chưa biết live thu to hay vừa thì đo đỉnh trước (bước 6) rồi chọn; không chắc thì dùng `--baked`.
- Xem `_kiem-tra.jpg`: mặt có bị cắt, khung có đen không, cảnh nào khung `fit` (hai người, nền mờ chưa có trong CapCut). Sai khung thì ghi `layout`/`cx` vào cut đó, dựng lại bằng `--only` (tên project cũ đã có thì bị bỏ qua: dùng tiền tố mới hoặc nhờ anh xoá project cũ).

### Bước 6. Soát và nghe (`qc-ban-tin`, `earshot`)
1. Gọi `qc-ban-tin` các mục **không phụ thuộc chữ/SFX/nhạc** cho từng clip: chỗ cắt (cụt chữ, nghỉ cuối câu 0,22–0,35 s, giữa câu 0,08–0,2 s), lời (đọc lại bằng `timeline.py`), mức giọng. **Mức giọng:** đo mp4 và đo **đỉnh trong project** (volume sau `--draft-gain`) bằng `astats` trên file stereo; mp4 đã có -1,5 dBTP, còn project tham chiếu live gốc có thể vỡ nếu live thu to: gặp vậy thì dùng bản mp4 sạch hoặc làm bản limiter của live theo `qc-ban-tin`.
2. **Riêng hạng B:** các chỗ ghép phải **nghe liền mạch**: nghỉ giữa các mảnh 0,22–0,35 s, không còn từ nối lơ lửng, không tham chiếu ngược, **con số nhất quán** giữa các mảnh. **Soi `timeline.py`:** một từ lẻ ở đầu hoặc cuối mảnh (như "nhá", "nhé", "nữa") là từ của câu trước hoặc sau lọt vào do mốc Whisper lệch; chỉnh `in`/`out` của mảnh đó để bỏ từ ấy rồi chạy lại `--plan` (đã gặp khi thử: 3 từ lẻ trong clip B 15 giây).
3. Gọi `earshot` nghe chỗ nối nếu đã cài; chưa cài thì ghi "chưa nghe", chỉ báo số đo.
4. Lỗi thì sửa `shorts.json` rồi dựng lại clip đó (`--only`, tiền tố mới), soát lại **một lần**.

### Giao cho anh
- Gửi 1–3 clip tiêu biểu (ưu tiên A01, một clip B) bằng SendUserFile, không gửi cả chục file một lúc.
- Bảng theo hạng: tên – hook – độ dài – câu mở đầu – đoạn gốc – số cảnh B-roll – tên project CapCut. Báo anh **tắt rồi mở lại CapCut** để thấy project.
- **Nói thật:** tên riêng có thể sai chính tả (Whisper), clip nào khung `fit`, đoạn hay nào bị bỏ và vì sao, mâu thuẫn con số, ai lộ mặt cần xin phép, **chưa mở thử trong CapCut**, chưa nghe (nếu earshot chưa cài).
