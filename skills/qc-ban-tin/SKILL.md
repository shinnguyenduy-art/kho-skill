---
name: qc-ban-tin
description: Soát chất lượng video bản tin / phỏng vấn tuyển dụng ngắn đã cắt sát lời, sau khi render - chỗ cắt (cụt chữ, hơi thở, nghỉ câu), lời nói (sót nói dở, mất con số, mất hook), âm thanh (-14 LUFS, giọng nổi hơn nhạc và tiếng động), hình, chữ tóm ý có cô đọng và không che mặt, rồi đặt tên file. Skill lẻ, tách từ plugin "QC-Bản Tin" của AGENT CUT. Dùng khi anh Duy nhờ "QC bản tin", "soát video này", "kiểm tra bản xuất", hoặc trước khi giao video.
---

# QC bản tin

Một việc: soát một bản đã cắt và đã có chữ, báo lỗi và **cách sửa**. Skill lẻ; trong bộ `edit-video-ban-tin` nó làm bước soát cuối.

**Claude không nghe được.** Quyết định dựa trên **số đo** (ffmpeg `ebur128`, `silencedetect`, `astats`), **hình sóng âm** quanh từng chỗ cắt, **lời chép lại** của bản xuất, và nhận xét tai nếu có skill `earshot`. Tin số đo và hình sóng hơn là đoán. Tai nói ổn mà số đo chỉ lệch nhẹ (dưới 40 ms) thì bỏ qua; tai và số đo cùng báo thì chắc chắn lỗi. Không chắc thì giữ cách sửa nhỏ, vì nới thêm tiếng không bao giờ làm mất chữ. **Không bỏ qua lỗi về con số.**

**Bản chỉ có cắt + B-roll (không chữ, SFX, nhạc):** làm mục 1, 2, 4, 6, 7 và phần giọng của mục 3 (độ to, đỉnh). Bỏ qua mục 5 (chữ) và các dòng nhạc/SFX của mục 3. Trên hình, thêm: B-roll hiển thị đúng chiều (vật liệu 1080×1920), tiếng gốc không bị B-roll cắt.

## Tiêu chuẩn (nhịp nhanh nhưng nghe tự nhiên như nói liền một hơi)

### 1. Chỗ cắt
- **Cụt đuôi / cụt đầu chữ:** chữ còn vang lúc bị cắt (số đo đuôi gần mức giọng, hình sóng còn cao sát điểm cắt) → lỗi thật, nới ra. Nếu ngay sau chỗ cắt là lần nói lại (chữ giống chữ sau) thì không phải cụt chữ mà là đã bỏ đúng lần nói dở → bỏ qua.
- **Cắt ngang hơi thở:** đoạn sau mở vào giữa tiếng hít vào → dời ra sau hơi thở.
- **Nghỉ cuối câu** (sau dấu chấm, chuyển ý) **0,22–0,35 s**; **nghỉ giữa câu 0,08–0,2 s**. Dính câu và nghỉ quá dài đều là lỗi.
- **Ậm ừ / âm kéo dài** không thành chữ trên 0,3 s → bỏ phần kéo dài.

### 2. Lời nói
- Còn sót câu nói dở, chữ lặp do vấp → bỏ.
- **Mất lời**, nhất là con số, lương, thưởng, quyền lợi, địa điểm → **chỉ báo, không tự thêm lại**. Chép lại có thể nghe sai tên riêng: Goertek / gô tẹc là một, đừng coi là mất lời.
- Kết video không cụt chữ cuối.
- **Mở đầu:** nếu bản gốc có câu hook (năng lượng cao + câu hỏi hoặc câu đúng chủ đề mà video trả lời) mà bản xuất mất → lỗi "Mất câu hook ở đầu", đưa câu đó lên đầu video. Giọng bình bình hỏi han, dẫn dắt, cảm thán không liên quan thì bỏ là đúng.

### 3. Âm thanh: giọng nói chính phải nổi nhất
- Độ to cả video quanh **-14 LUFS** (±1,5). Giọng nhỏ → tăng giọng, tối đa **+9 dB**.
- Nhạc nền nhỏ hơn giọng ít nhất **14 dB**. Lấn → hạ nhạc.
- Tiếng động (11091, "pác") không to hơn giọng quá **4 dB**. Át giọng → hạ tiếng động.
- Tiếng bụp ở điểm nối → báo.
- **Đỉnh cộng dồn:** `dung-video-dao` chỉ chọn mức giọng theo LUFS, không xét đỉnh. Dựng **mix thử** từ draft (giọng đã cắt × volume + SFX tại đúng mốc × volume + nhạc), đo đỉnh. Đỉnh quá **-1 dBFS** thì xuất ra sẽ vỡ tiếng. Cách sửa: **chỉ hạ tiếng động ở đúng chỗ trùng đỉnh giọng** (lặp từng bước nhỏ tới khi hết vượt), và hạ giọng nếu chính giọng đã sát 0 dBFS. Không hạ cả bộ SFX. Sửa trong `draft_content.json` của cả `draft_content.json` ngoài và `Timelines/*/`. Đã có sẵn `scripts/peak_fix.py` làm đúng việc này: `python -X utf8 -I scripts/peak_fix.py "<tên project>" out/<id>.segs.json "<video nguồn>" --voice-db -4.4` (thêm `--dry` để chỉ xem, không ghi). **Đo đúng:** đo độ to và đỉnh bằng `ffmpeg … ebur128=peak=true` / `astats` **trực tiếp trên file stereo**, hoặc trên bản trung bình hai kênh. **Không dùng `-ac 1`** để đo đỉnh: nó cộng hai kênh nên đỉnh đọc cao hơn thật 3 dB (đã làm em hạ giọng quá tay ở bản test đầu).
**Nguồn quá to** (điện thoại, đỉnh giải mã AAC vượt 0 dBFS khi đã ở -14 LUFS): làm **bản âm thanh đã limiter** của nguồn rồi dùng nó làm nguồn dựng:
`ffmpeg -i nguon.mp4 -c:v copy -af "volume=<dB để về -14 LUFS>,alimiter=limit=0.89:attack=3:release=50:level=0" -c:a pcm_s16le nguon_lim.mov`
(PCM, **không** mã hoá lại AAC vì AAC lại tạo đỉnh vượt). Đo lại bằng `astats`: đỉnh ≈ -1 dBFS ở -14 LUFS. Trong `specs/<id>.json` đặt `src` là file này và dựng với `VOICE_DB=0`. File gốc không bị đụng.
Giọng sát 0 dBFS thì hạ `--voice-db` (đã dùng -4,4 dB cho giọng nguồn quá to). Tạo lại draft thì phải chạy lại script này.
- Ba cách sửa này luôn giữ khi số đo cho thấy lỗi: giọng nghe rõ quan trọng hơn nhạc và tiếng động.

### 4. Hình
- Hình và tiếng phải hết cùng lúc.
- Nhảy hình mạnh ở chỗ cắt (người đổi tư thế rõ) → báo.
- Làn da bệt như sáp, mất chi tiết, lệch màu hoặc có viền quanh mặt → báo.

### 5. Chữ tóm ý (nếu video có)
- Mỗi dòng phải **cô đọng và đúng ý chính** của lời nói lúc nó hiện. Dòng chính 1–5 chữ, dòng phụ ≤ 6 chữ, hook ≤ 9 chữ.
- Lỗi cần sửa: dài dòng; chép nguyên câu nói (nhất là có "thì, là, mà, ạ, nhé, cái"); lạc ý; lặp dòng ngay trước; con số viết bằng chữ ("12 triệu", không "mười hai triệu"); sai so với lời nói.
- Cách sửa: viết gọn lại, giữ đúng con số và tên riêng, **không bịa** thêm. Dòng thừa (lặp, vô nghĩa) thì bỏ, nhưng **không bỏ dòng con số**. Dòng đã gọn và đúng ý thì không ghi, đừng sửa cho có.
- **Chữ không che mặt:** chữ che quá **12%** khuôn mặt (cả tóc, trán) thì đẩy cả cụm lên trên đầu người nói, nhỏ lại nếu cần. Mặt sát mép trên, không còn chỗ thì chỉ báo. Chữ nằm trên đầu, sát tóc nhưng không chạm mặt là đúng, đừng sửa.

### 6. Thừa / lặp còn sót (tự cắt)
Đọc lời bản xuất theo từng chữ, chỉ ra chỗ bước cắt còn sót:
- Nói dở rồi nói lại ("có ký túc-- … có ký túc xá") → bỏ lần dở, giữ lần trọn.
- Câu bỏ lửng không có lần nói lại → bỏ cụm dở nếu câu sau vẫn đủ ý.
- Cùng một câu nói hai lần liền → bỏ lần kém.
- Từ đệm, ậm ừ ("à", "ờ", "thì là") còn sót giữa câu.
- **Không bỏ:** đoạn có con số, tên công ty, quyền lợi (kể cả khi con số được nhắc lại để nhấn); câu hook mở đầu; lời chào kết, lời mời. Không chắc thì không cắt.

### 7. Đặt tên file (việc cuối, luôn làm)
Tên file = **câu hook mở đầu của bản xuất**, tức câu đầu tiên người xem nghe thấy (đọc lời bản xuất), giữ đúng lời người nói, bỏ từ đệm và chỗ vấp, tối đa **10 từ**, tiếng Việt có dấu, giữ con số. Không đặt theo chủ đề chung, không dấu câu, không ngày.
Ví dụ: bản mở bằng "Lương tháng này của anh em Goertek được 12 triệu đấy" → "Lương tháng này anh em Goertek được 12 triệu".

## Giới hạn tóm tắt
| Mục | Giá trị |
|---|---|
| Độ to | -14 LUFS ± 1,5 |
| Nghỉ cuối câu | 220–350 ms |
| Nghỉ giữa câu | 80–200 ms |
| Ậm ừ tối đa | 300 ms |
| Nhạc thấp hơn giọng | ≥ 14 dB |
| Tiếng động hơn giọng | ≤ 4 dB |
| Tăng giọng tối đa | +9 dB |
| Dời điểm cắt tối đa | 250 ms |

## Báo cáo
Bảng: mục | mốc | lỗi | cách sửa | đã sửa / chỉ báo. Cuối kèm tên file đề xuất và việc chưa kiểm tra được (ví dụ chưa có tai nghe, chưa dò mặt).
