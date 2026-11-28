---
name: nhay-text
description: Luật chữ tóm ý nhảy theo lời nói cho video bản tin / phỏng vấn tuyển dụng / rep comment - màn chữ trên đầu người nói (tiêu đề vàng in hoa, chi tiết trắng nghiêng, hook gõ chữ, câu chốt, con số to), zoom nhấn ý mạnh, tiếng pop cho chữ chính, "pác" cho chữ phụ, nhạc nền 1107. Skill lẻ, tách từ plugin "Nhảy text" của AGENT CUT, kèm 3 file âm thanh. Dùng khi anh Duy nhờ "làm chữ nhảy", "chữ tóm ý", "thêm chữ lên video bản tin".
---

# Chữ nhảy (chữ tóm ý)

Một việc: đọc lời chép, **chỉ phần nằm trong đoạn giữ sau khi cắt**, và chia thành các **màn chữ** hiện phía trên đầu người nói. Ra file `scenes` để dựng, không tự dựng video. Skill lẻ; trong bộ `edit-video-ban-tin` nó làm bước chữ.

## Loại dòng (kind)
| kind | Kiểu | Ví dụ |
|---|---|---|
| `hook` | Câu hỏi mở màn, TRẮNG, gõ từng chữ, Viết Hoa Đầu Từ, ngắn | "Tại Sao?" |
| `head` | TIÊU ĐỀ VÀNG IN HOA, 1–3 chữ | "CÔNG VIỆC", "XUỐNG LÀM...", "CÔNG KHAI" |
| `detail` | Chi tiết TRẮNG nhỏ nghiêng dưới tiêu đề, 1–5 chữ | "Kí Túc", "Xe Đón", "Thoải mái" |
| `line` | Dòng VÀNG nhỏ nghiêng: câu song song xếp chồng, dòng dẫn trước câu chốt | "Ý chí khác nhau!", "mới vào được 1 hôm..." |
| `punch` | CÂU CHỐT TRẮNG IN HOA to, có "!" | "CHẠY MẤT DÉP!" |
| `num` | CON SỐ VÀNG to | "Thưởng 10tr", "Thu nhập = 12-16tr" |
| `note` | Ghi chú VÀNG nhỏ cạnh người nói cho con số trong câu hỏi | "6-7 năm?", "1 tháng?" |

## Luật
1. **Dày:** gần như lúc nào cũng có chữ, khoảng **85%** thời lượng có màn chữ. Không có phụ đề chạy.
2. **Tóm ý, không chép nguyên lời.** Rút thành cụm ngắn, "tr" cho triệu, dùng "=", "...", "!": "do con người thôi!", "Thu nhập = 12-16tr".
3. **Một màn = tiêu đề + chi tiết.** Một `head` rồi 1–3 `detail` hiện lần lượt đúng lúc nói (XUỐNG LÀM... → Kí Túc → Xe Đón).
4. **Câu song song xếp chồng:** mỗi lần người nói thêm một vế giống nhau thì thêm một `line` ("Ý chí khác nhau!" → "Động lực khác nhau!" → "Trách Nhiệm khác nhau!").
5. **Hook hỏi đầu video:** câu hỏi mở màn → `hook`; con số trong câu hỏi → `note`.
6. **Chốt câu:** `line` dẫn rồi `punch` ("mới vào được 1 hôm..." → "CHẠY MẤT DÉP!").
7. **Con số, lương, thưởng, quyền lợi luôn có chữ**, viết bằng chữ số ("12 triệu", không "mười hai triệu").
8. **Zoom nhấn** chỉ ở 3–5 dòng mạnh nhất cả video: vế song song thứ ba, từ khoá chốt, con số lương / thưởng lớn.
9. Mỗi dòng ≤ 40 ký tự, mỗi màn ≤ 5 dòng, không lặp cùng một chữ ở hai màn liền nhau, **không bịa** thông tin ngoài lời nói, giữ đúng tên công ty, địa danh.
10. **Cô đọng:** dòng chính (`head`/`punch`/`num`) 1–5 chữ; dòng phụ ≤ 6 chữ; hook ≤ 9 chữ. Người xem liếc 1 giây là hiểu.

## Ví dụ (lời đã cắt → màn chữ)
- "Tại sao có người làm Goertek đến 6-7 năm mà có người chỉ trụ được 1 tháng" → `hook` "Tại Sao?" (ở 'tại'), `note` "6-7 năm?" (ở 'sáu'), `note` "1 tháng?" (ở 'một').
- "có người vào làm một hôm đã chạy mất dép rồi" → `line` "mới vào được 1 hôm...", `punch` "CHẠY MẤT DÉP!".
- "nó là công khai rõ ràng minh bạch rồi" → `head` "CÔNG KHAI" (zoom), `head` "RÕ RÀNG", `head` "MINH BẠCH".
- "xuống làm có ký túc, có xe đưa đón" → `head` "XUỐNG LÀM...", `detail` "Kí Túc", `detail` "Xe Đón".
- "đang được thưởng mười triệu, thu nhập bình quân mười hai đến mười sáu triệu" → `num` "Thưởng 10tr" (zoom), `num` "Thu nhập = 12-16tr" (zoom).

## Định dạng file ra (`scenes`)
Mốc tính theo **video gốc** (cùng đồng hồ với lời chép Whisper), đơn vị giây. `scripts/draft.py` tự đổi sang thời gian của bản đã cắt. Chỉ đặt mốc ở từ nằm trong đoạn **giữ**; mốc rơi vào đoạn đã bỏ sẽ bị dồn về đầu đoạn kế. Trường `end` của màn không được dùng: màn tắt ngay trước khi màn sau hiện (màn cuối tắt ở hết video). `title` là **tên project CapCut**, nên đặt khác tên mọi project đang có, vì `draft.py` xoá thư mục cùng tên rồi tạo lại.
```json
{"title": "Cứ nghĩ cuối năm là hết việc",
 "scenes": [
  {"end": 4.74,  "lines": [["hook", "Cuối Năm Hết Việc?", 1.32]]},
  {"end": 17.18, "lines": [["head", "HỖ TRỢ", 14.64], ["detail", "Kí Túc", 15.04], ["detail", "Xe Đón", 15.72]]},
  {"end": 29.22, "lines": [["num", "Thu nhập = 13-15tr", 27.72, true]]}
 ]}
```
Mỗi dòng: `[kind, chữ, mốc hiện]`, phần tử thứ 4 `true` = zoom. `end` là lúc cả màn tắt. Skill `dung-video-dao` (`scripts/draft.py`) đọc đúng định dạng này.

## Kiểu chữ và âm thanh
- Màu vàng `#FFD21E`, trắng `#FFFFFF`. Chữ lớn dùng **Anton**, chữ nhỏ dùng **Be Vietnam Pro** (CapCut không có Be Vietnam Pro thì dùng Montserrat).
- Vị trí: trên đầu người nói, khoảng **9%** từ mép trên khung. Selfie cận mặt thì dồn lên 4–22%.
- **Âm thanh** (thư mục `assets/` của skill này):
  - `chu-chinh.mp3` (tiếng 11091) cho chữ chính, âm lượng **0,45**.
  - `pac.mp3` ("pác") cho chữ phụ, âm lượng **0,7**.
  - `nhac-1107.mp3` nhạc nền, âm lượng **0,06**.
