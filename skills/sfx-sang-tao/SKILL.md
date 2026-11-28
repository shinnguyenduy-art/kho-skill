---
name: sfx-sang-tao
description: Làm SFX đa dạng thay cho bộ tiếng cố định (pop 11091 và "pác") của bản tin - chọn tiếng theo vai của từng dòng chữ và từng cú chuyển (pop, ding, hit trầm cùng nhịp zoom, riser dẫn vào con số, whoosh cho B-roll và chỗ nối), xoay vòng nhiều file, đổi cao độ và độ to nhẹ mỗi lần để không lặp. Lấy tiếng từ kho âm thanh CapCut đã tải sẵn trên máy anh Duy. Skill lẻ. Dùng khi anh Duy nói "SFX nhàm", "đẩy sound lên", "sáng tạo sound", "đa dạng hiệu ứng âm thanh" cho video bản tin.
---

# SFX sáng tạo

Một việc: lập **kế hoạch SFX** (mỗi sự kiện: mốc, tiếng, cao độ, độ to) cho một bản tin và chuẩn bị file âm thanh từng sự kiện. Skill lẻ; trong bộ `edit-video-ban-tin` nó thay phần tiếng cố định của `nhay-text`. Skill này **không nghe được**: chọn tiếng bằng số đo và phổ âm, nên anh nghe và gạt bỏ tiếng nào không hợp.

## Vì sao khác bộ cũ
`nhay-text` dùng đúng 2 tiếng cho mọi dòng chữ (11091 cho chữ chính, "pác" cho chữ phụ), lặp lại 20 lần trong một video. Bản này:
- tiếng đổi **theo vai** của chữ và của cú dựng, không theo "chính/phụ";
- mỗi loại có **nhiều file**, xoay vòng và **không bao giờ dùng lại file vừa dùng**;
- mỗi lần **đổi cao độ** và **lệch độ to** một chút, nên cùng một file nghe khác nhau;
- có **riser** dẫn vào con số lớn và **hit trầm** đúng nhịp zoom, chứ không chỉ pop.

## Bản đồ vai → tiếng
| Vai | Loại tiếng | Độ to* | Ghi chú |
|---|---|---|---|
| `hook` (chữ mở đầu) | whoosh ngắn ≤ 0,6 s | 0,22 | rất nhẹ để không che câu mở đầu |
| `head` | pop | 0,45 | cao độ −1…+2 bán cung |
| `detail` / `line` / `note` | pop nhỏ, cao hơn | 0,30 / 0,30 / 0,25 | cao độ +2…+5, càng phụ càng cao và nhỏ |
| `punch` | hit trầm | 0,45 | |
| `num` | ding / chuông | 0,38 | cao độ −2…+2 |
| `num` có zoom | **riser** 0,9 s kết thúc đúng lúc số hiện + ding + **hit** trầm | 0,28 / 0,38 / 0,40 | riser lấy đoạn cuối để cú lên đỉnh rơi vào mốc |
| B-roll vào | whoosh | 0,36 | vào trước mốc 0,12 s |
| B-roll ra | pop mềm | 0,26 | |
| chỗ nối (jump cut) | swish nhẹ | 0,20 | bỏ nếu sát sự kiện khác (< 0,35 s) |
\* hệ số `volume` trong draft, trên file đã chuẩn hoá đỉnh -3 dBFS, trước khi lệch ±1,5 dB ngẫu nhiên.

## Quy trình
1. **Có kho tiếng chưa?** Xem `E:\agentcut-tools\sfx_bank\bank.json`. Chưa có thì lập (mục "Kho tiếng").
2. Có `specs/scenes.json[<id>]` (từ `nhay-text`), `out/<id>.segs.json` (từ bước cắt) và, nếu có B-roll, `specs/broll_<id>.json`.
3. `python -X utf8 -I scripts/sfx_plan.py <id> --broll specs/broll_<id>.json`: ra `specs/sfxplan_<id>.json` và các file `sfx_bank/render/<id>/ev_XX_<vai>.wav`. Script in số sự kiện, số lần mỗi loại và số file khác nhau đã dùng.
4. Dựng draft bằng `dung-video-dao/scripts/draft_plus.py` (tự đọc kế hoạch này), rồi `fixmeta.py`, rồi `qc-ban-tin/scripts/peak_fix.py` để đỉnh âm thanh không vỡ.
5. Báo anh: số sự kiện, từng loại dùng bao nhiêu file, và **dặn anh nghe**. Anh bảo tiếng nào không hợp thì đổi (xem "Chỉnh").

## Luật giữ giọng nổi
- Mật độ khoảng **1–1,5 sự kiện mỗi giây** là trần. Dày hơn thì bỏ pop của `note`/`detail` trước.
- Không đặt tiếng dài (whoosh, riser) đè lên **chữ đầu tiên** của câu hook.
- Sau khi dựng, SFX phải **thấp hơn giọng ít nhất 7 LU** và đỉnh mix ≤ -1 dBFS (`peak_fix.py`). Riser dưới giọng là rủi ro che chữ: nếu nghe thấy che chữ thì hạ riser hoặc bỏ.

## Kho tiếng
Nguồn: thư mục tiếng CapCut đã tải về máy (`%LOCALAPPDATA%\CapCut\User Data\Cache\music`, tên file là mã băm).
1. `python -X utf8 -I scripts/build_bank.py scan` đo đặc tính mọi file ngắn (≤ 4 s) và phân loại gần đúng thành pop, whoosh, ding, hit, riser. Mất vài phút.
2. **Phân loại bằng số đo, không chắc.** Lấy mẫu từng loại, vẽ phổ âm (spectrogram) để xem hình dạng (whoosh = dải nhiễu quét; ding = vạch hài hoà tắt dần; hit = cú trầm) và **loại các file có vạch nhạc cụ, bíp lặp, giai điệu**. Rồi **anh nghe thử** những file em chọn.
3. Ghi danh sách đã duyệt vào `bank_picks.json` (`{"pop": ["<mã>.mp3", ...], ...}`) rồi `build_bank.py pick bank_picks.json`: chép vào `sfx_bank/files/` và ghi `bank.json`.
- Bản đang dùng (28/11/2026): 8 whoosh, 8 pop, 5 ding, 5 hit, 4 riser, chọn từ 1.502 file ngắn. Mỗi loại cần **ít nhất 4–5 file** thì xoay vòng mới đỡ lặp.
- **Giấy phép:** âm thanh trong cache thuộc thư viện CapCut, chỉ dùng trong project CapCut của anh. Không đóng gói vào file skill để chia sẻ (file skill chỉ chứa script, không chứa âm thanh).

## Chỉnh
- Đổi độ to, cao độ, độ dài một vai: sửa bảng `ROLE` ở đầu `scripts/sfx_plan.py`.
- Một tiếng cụ thể nghe dở: xoá file đó khỏi `bank.json` (và `sfx_bank/files/`), chạy lại `sfx_plan.py`.
- Muốn cách sắp xếp khác (không lặp): thêm `--seed N`.
- Ra kế hoạch xong vẫn phải dựng lại draft (`draft_plus.py`); project đang mở trong CapCut thì **không ghi đè**, dựng sang tên khác.

## Giới hạn nói thật
- Em không nghe được: "tiếng hợp" là do số đo và hình phổ, **chưa có ai nghe**. Anh là người duyệt cuối.
- Pitch đổi bằng nội suy, đổi luôn tốc độ: ±5 bán cung ở tiếng ngắn thì ổn, ở ding dài hơn ±2 sẽ nghe lạ.
- Kế hoạch không biết **nội dung** lời nói, chỉ biết vai của chữ. Chỗ nào cần tiếng đặc biệt (câu đùa, câu cảnh báo) anh nói em thêm tay.
