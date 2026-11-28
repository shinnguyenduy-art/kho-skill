---
name: chia-kich-ban
description: Chia kịch bản video cẩm nang (hoặc video hướng dẫn, giải thích) của anh Duy thành các ý nhỏ theo mục, mỗi ý gắn vai chữ (hook, tiêu đề, ý chính, con số, câu chốt), chữ gợi ý trên hình, từ khoá tìm B-roll và thời lượng ước tính, cho cả hai trường hợp không giọng đọc (nhịp theo chữ) và có giọng đọc ElevenLabs (nhịp theo VO). Ra bảng để anh duyệt và file kich_ban_chia.json cho các bước sau. Skill lẻ. Dùng khi anh Duy đưa kịch bản và nói "chia kịch bản", "chia ý", "lên nhịp video cẩm nang", "kịch bản này dựng được bao lâu", hoặc là bước 1 của edit-video-cam-nang.
---

# Chia kịch bản

Một việc: đọc kịch bản và **chia thành các ý nhỏ có thời lượng**, để các bước sau (B-roll, chữ, nhạc) bám theo. Skill lẻ; trong bộ `edit-video-cam-nang` nó làm bước 1. Skill này **không viết lại kịch bản, không bịa thêm nội dung**.

## Đầu vào / đầu ra
- Vào: kịch bản (file hoặc anh dán), chia sẵn theo mục hay chưa. Anh nói rõ **có giọng đọc hay không**, độ dài mục tiêu, tỉ lệ khung (mặc định 9:16, 1080×1920).
- Ra: **bảng chia ý** để anh duyệt, rồi file `kich_ban_chia.json` (xem "Định dạng").

## Luật chia ý
1. **Mỗi ý một thông tin.** Một ý là một việc người xem cần nhận được (một bước, một con số, một lưu ý). Câu chứa hai thông tin thì tách; hai câu cùng một thông tin thì gộp.
2. **Câu dài tách ở ranh giới tự nhiên:** trên 25 chữ thì tách ở dấu phẩy hoặc từ nối ("rồi", "sau đó", "còn"). Câu dưới 4 chữ gộp vào ý kề bên, trừ câu hook và câu chốt.
3. **Giữ nguyên nội dung và con số** của kịch bản. Không đổi lương, thưởng, điều kiện, thứ tự bước. Mơ hồ hoặc mâu thuẫn thì **hỏi anh**, không tự chọn.
4. **Giữ thứ tự kịch bản.** Không đảo ý cho hay hơn; muốn đảo thì đề xuất trong bảng và chờ anh duyệt.
5. **Chia theo mục.** Cẩm nang thường có mục (ví dụ: giấy tờ cần mang, quy trình, quyền lợi). Mỗi mục có một ý `muc` (tiêu đề mục) rồi các ý con. Kịch bản chưa chia mục thì tự nhóm theo chủ đề và ghi rõ để anh sửa.
6. **Ý đầu là hook:** ≤ 3 giây, là câu đắt nhất hoặc câu hỏi người xem đang có. Câu đắt nằm giữa kịch bản thì đề xuất đưa lên đầu và **hỏi anh**, không tự đảo.
7. **Ý cuối là chốt:** kêu gọi hoặc câu kết. Không treo ("thì", "nhưng mà").

## Vai của từng ý (để bước chữ và nhạc dùng)
| Vai | Là gì | Chữ trên hình |
|---|---|---|
| `hook` | câu mở đầu | tối đa 8 chữ, viết như người xem tự hỏi |
| `muc` | tiêu đề một mục | 2–5 chữ |
| `y` | ý chính của mục | ≤ 8 chữ, cô đọng, không chép nguyên câu |
| `num` | con số, mốc, giá | chính con số kèm đơn vị |
| `punch` | câu nhấn, lưu ý quan trọng | ≤ 8 chữ |
| `chot` | câu kết, kêu gọi | ≤ 8 chữ |
Chữ gợi ý là **đề xuất**; bước chữ (`nhay-text`) duyệt lại. Không bịa điều kịch bản không nói.

## Thời lượng
**Không giọng đọc** (nhịp theo chữ): mỗi ý hiện đủ để đọc hết chữ trên hình.
- `dai_giay = max(2.2, 1.0 + số_chữ_trên_hình / 3.5)`, hoặc kéo dài tới **4,5 giây** cho ý có con số. Không ý nào dưới 2,2 s hay trên 5 s; ý nào cần dài hơn thì tách.
- `hook` 2,2–3 s.

**Có giọng đọc ElevenLabs:** nhịp **theo VO**.
- Chưa có file VO: ước `dai_giay = số_chữ_lời / 3.6` (tiếng Việt đọc rõ, khoảng 3,6 chữ/giây) và ghi rõ **"ước, chưa đo"**.
- Có file VO: chạy Whisper lấy mốc từng từ (`dung-video-dao/scripts/transcribe.py`), khớp từng ý với mốc thật, **dùng số đo, bỏ số ước**. Giữ khoảng nghỉ đầu và cuối của VO như đã có.

**Tổng thời lượng:** cộng cả video, so với độ dài mục tiêu. Mặc định 30–60 giây, tối đa 90 giây. Quá dài thì **đề xuất ý nào gộp hoặc bỏ**, chờ anh duyệt, không tự cắt nội dung.

## Gợi ý hình (cho `ghep-broll`)
Mỗi ý ghi `broll`:
- `can_hinh`: ý này có thứ **nhìn thấy được** không (ký túc, xe đưa đón, ăn uống, check-in…). Ý trừu tượng (lời khuyên, con số) thì `khong`: để chữ và nền làm việc.
- `tu_khoa`: 1–3 từ khoá khớp thư mục kho `E:\broll` (xem bảng thư mục trong `ghep-broll`). Không có thư mục tương ứng thì ghi "chưa có cảnh".
- Video cẩm nang **không có người nói trên hình**, nên hook và câu chốt cũng dùng hình nếu có cảnh hợp, còn không thì nền trơn. (Luật "không phủ B-roll lên hook và chốt" của `ghep-broll` chỉ áp cho bản tin có người nói.)

## Báo cáo gửi anh (để duyệt)
Bảng, mỗi dòng một ý:

| # | Mục | Vai | Nội dung kịch bản (nguyên văn) | Chữ gợi ý | Hình? / từ khoá | Giây |
|---|---|---|---|---|---|---|

Cuối bảng nói rõ: **tổng thời lượng và so với mục tiêu**, ý nào là **ước chưa đo**, chỗ nào kịch bản **mơ hồ hoặc mâu thuẫn** (kèm câu hỏi), và đề xuất đảo hoặc gộp nếu có. **Dừng chờ anh duyệt cách chia** trước khi sang `ghep-broll`.

## Định dạng `kich_ban_chia.json`
```json
{"kich_ban": "cam-nang-giay-to.txt", "co_vo": false, "ty_le": "9:16", "muc_tieu_giay": 45,
 "y": [
  {"id": 1, "muc": "Mở đầu", "vai": "hook", "loi": "Đi làm KCN cần mang gì?",
   "chu": "Đi KCN cần mang gì?", "can_hinh": false, "tu_khoa": [], "dai_giay": 2.6, "do": "uoc"},
  {"id": 2, "muc": "Giấy tờ", "vai": "muc", "loi": "Trước hết là giấy tờ.",
   "chu": "GIẤY TỜ", "can_hinh": true, "tu_khoa": ["ho so", "check-in"], "dai_giay": 2.4, "do": "uoc"}
 ],
 "tong_giay": 47.8, "ghi_chu": ["ý 7: kịch bản nói 'thưởng 7 triệu', chưa rõ có 'rưỡi' không: hỏi anh"]}
```
`do` là `uoc` (ước) hoặc `do` (đã đo từ VO). `muc_tieu_giay` lấy từ anh, không tự đặt.

## Việc em không làm
- Không viết lại, rút gọn hay "làm hay" kịch bản của anh.
- Không tự đảo thứ tự, không tự bỏ ý để cho vừa thời lượng.
- Không tự tìm B-roll hay chọn nhạc (đó là việc của `ghep-broll` và `chon-nhac-mood`).
