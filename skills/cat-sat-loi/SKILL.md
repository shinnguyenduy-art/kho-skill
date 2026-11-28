---
name: cat-sat-loi
description: Luật cắt sát lời cho video ngắn tiếng Việt (bản tin, phỏng vấn thực tế, rep comment) - mở thẳng vào câu thật đầu tiên, bỏ câu nói dở rồi nói lại, từ lặp do vấp, ậm ừ, cụm bỏ lửng, giữ nguyên con số và thứ tự. Skill lẻ, tách từ plugin "Cắt sát lời" của AGENT CUT. Dùng khi anh Duy đưa lời chép có mốc thời gian và nhờ "cắt sát lời", "bỏ chỗ nói dở", "cắt gọn bản tin", hoặc hỏi một đoạn nên giữ hay bỏ.
---

# Cắt sát lời

Một việc: từ **lời chép có mốc thời gian** của một clip, quyết định **bỏ đoạn nào**. Chỉ ra danh sách đoạn bỏ, không tự dựng video. Skill lẻ, dùng một mình được; trong bộ `edit-video-ban-tin` nó làm bước cắt.

## Đầu vào / đầu ra
- Vào: lời chép theo từ có mốc `w/s/e` (Whisper). Có thêm số đo năng lượng (độ to, lên xuống giọng) thì dùng. Có nghe được (skill `earshot`) thì dùng nhận xét tai.
- Ra: danh sách đoạn **bỏ**, mỗi đoạn gồm mốc đầu, mốc cuối, **loại** (`mo_dau_tu`, `noi_do`, `lap`, `lac_de`) và một dòng lý do. Cuối kèm tổng phần trăm đã bỏ.

## Luật
**0. Dùng cả số đo và tai, không chỉ chữ.** Tai báo "nói dở", "vấp", "ậm ừ", "chen ngang" thì bỏ dù chữ trông bình thường. Tai báo HOOK, hoặc giọng cao ở câu hỏi đầu video thì giữ. Lên xuống giọng từ ×1,3 trở lên là câu được nhấn. Người hỏi đứng xa máy thường nhỏ hơn nhưng vẫn có thể là hook, đừng chỉ nhìn độ to.

**1. Mở đầu (`mo_dau_tu`, bắt buộc quyết định).** Chỉ ra từ đầu của câu thật đầu tiên và bỏ hết phần khởi động trước nó: câu hỏi chơi, câu trêu, "nói gì đây", "quay chưa", nói với người quay, câu giao việc ("em sẽ đưa cho anh…"), tiếng cảm thán ("uầy", "ơ kìa"). Video mở ngay vào câu có nội dung thật của người nói chính.
Hook hay trò chuyện:
- Năng lượng cao + câu hỏi hoặc câu nêu đúng chủ đề mà phần sau trả lời → **hook, giữ**.
- Năng lượng cao nhưng chỉ cảm thán, trêu đùa → bỏ.
- Giọng bình bình hỏi han, dẫn dắt, giao việc → bỏ.
- Giọng bình bình nhưng là câu hỏi đúng chủ đề → giữ câu hỏi, chỉ bỏ phần dẫn lủng củng quanh nó.
Mạnh tay ở phần đầu, phân vân thì bỏ. Luật giữ con số **không** bảo vệ phần khởi động: câu hỏi chơi có nhắc tiền, lương vẫn bỏ nếu người nói chính trả lời lại ngay.
- Ví dụ giữ: "Cuối năm người ta hay cắt giảm nhân sự, tại sao bên mình lại tuyển tiếp?" → mở từ "cuối".
- Ví dụ bỏ: "(người hỏi) …bỏ ra được bao nhiêu anh tính cho em cái. (người nói chính) Cứ nói đi về… cứ nói làm từ giờ đến Tết mang về hai ba mươi triệu" → mở từ "cứ nói làm từ giờ".

**2. Nói dở rồi nói lại (`noi_do`).** Cụm nói dở mà NGAY SAU được nói lại đầy đủ hơn thì bỏ cụm nói dở.
- Lần nói lại **nối tiếp** phần dẫn: giữ phần dẫn. "nếu tăng ca thì chúng ta chỉ ăn thêm bữa phụ, ăn thêm bữa sáng…" → chỉ bỏ "ăn thêm bữa phụ" lần đầu.
- Lần nói lại **bắt đầu lại cả câu**: bỏ luôn phần dẫn, không để từ nối lơ lửng. "…tại vì đang có thưởng như này mà hai chị em à quên, lúc này đang có thưởng như này…" → bỏ cả "tại vì đang có thưởng như này mà hai chị em à quên".
- "dừng hoạt động và trả lại cho chủ, và trả lại cho bên chủ" → bỏ "và trả lại cho chủ".
- "cố gắng khắc phục hết, khắc phục sớm nhất có thể" → bỏ "khắc phục hết".
- **Rà hết lời, không chỉ phần đầu.** Cứ 2–5 chữ liền nhau được nói lại ngay sau (giữa hay cuối video) là một chỗ nói dở, mỗi chỗ có một mục bỏ.

**3. Lặp (`lap`).** Từ hoặc cụm ngắn lặp do vấp ("trực tiếp trực tiếp") → bỏ lần đầu. Từ đệm đứng một mình giữa câu ("ờ", "à", "ừm", "thì là") → bỏ (`lac_de`).

**4. Lạc đề (`lac_de`).**
- Câu chen ngang không có thông tin (nói với người bên cạnh, chuyện ngoài lề).
- Cụm cụt bỏ lửng, không nói lại mà chuyển câu khác: "…2 tháng nữa nhá mọi người. Đi làm, hiện tại thì đang có các công việc…" → bỏ "Đi làm".
- Câu nói dở được nói lại bằng **chữ khác** cùng ý: "Để các bạn có thể được lên xe, để có thể đưa đón các bạn đi làm" → bỏ "Để các bạn có thể được lên xe".
Nói lại gần y nguyên chữ cũ thì dùng `noi_do`; nói lại bằng chữ khác hoặc bỏ lửng thì dùng `lac_de`. Không dùng `lac_de` cho câu có con số, lương, quyền lợi, câu trả lời hay ý mới.

## Nói trọn nhiều lần (retake)
Khi người nói **nói cả câu trọn 2–3 lần nguyên văn** (quay lại cho tốt hơn): giữ **một** lần, bỏ các lần còn lại, và **báo anh chọn lần nào** vì chữ chỉ có "tiếng" mới phân biệt được.
- Mặc định giữ lần **nói lại sau cùng** (thường là bản được chủ ý làm tốt hơn), trừ khi lần trước **đủ chữ hơn** (ví dụ có thêm "lên đến" trước con số).
- Số đo năng lượng giống nhau (chênh dưới 1 dB) thì không đủ để chọn: nói rõ là chưa chắc.
- Lần nói dở bỏ lửng đứng trước lần trọn thì bỏ như `noi_do`.

## Mốc từ phải kiểm bằng năng lượng
Mốc `w/s/e` của Whisper có thể lệch 0,1–0,3 s so với tiếng thật (từ đầu sau khoảng lặng thường được ghi sớm; từ cuối câu hay bị kéo dài sang từ kế). Trước khi chốt điểm cắt, **đọc đường năng lượng 20 ms** quanh điểm đó:
- Điểm cắt cuối đoạn phải nằm **sau chỗ giọng tắt**, nhưng **trước chỗ từ kế của lần bị bỏ bắt đầu**. Nếu hai từ liền nhau không có khoảng lặng, cắt ở chỗ lõm nhỏ nhất giữa hai từ, không theo mốc `e` của Whisper.
- Điểm cắt đầu đoạn đặt khoảng 60 ms trước chỗ giọng bắt đầu thật, không để dư khoảng lặng dài ở đầu video.
- Sau khi cắt, đo khoảng lặng ở mỗi chỗ nối: cuối câu 0,22–0,35 s, giữa câu 0,08–0,2 s; thiếu thì nới điểm cắt vào chỗ lặng (không quá 250 ms).

## Tuyệt đối
- Không đảo thứ tự câu.
- Không bỏ câu nối thêm ý mới.
- Không bỏ con số, lương, thưởng, quyền lợi, địa điểm, điều kiện, câu kêu gọi, câu trả lời.
- Thường chỉ bỏ khoảng **20–35%** lời, trần **45%**. Quá trần thì xem lại, giữ bớt.
- Không chắc thì giữ. Không có gì cần bỏ thì trả danh sách rỗng.

## Thông số khi cắt thật
Đệm đầu 60 ms, đệm cuối 90 ms. Nghỉ cuối câu giữ 0,22–0,35 s, giữa câu 0,08–0,2 s, khoảng lặng trên 0,3 s thì rút. Kết thúc ngay sau chữ cuối. Không cắt vào chỗ chữ còn vang.
Trong máy anh đã có `scripts/cut.py` của skill `dung-video-dao` làm đúng các thông số này: đưa danh sách bỏ vào đó để cắt thật.
