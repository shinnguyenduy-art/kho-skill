---
name: chon-doan-live
description: Chọn đoạn từ lời chép của một buổi live dài tuyển dụng KCN (1–3 tiếng) để làm clip ngắn, chia hai hạng - hạng A là những đoạn liền mạch tốt nhất, tự đứng được; hạng B là clip chắp vá, ghép các mảnh rải rác trong live thành một nội dung hoàn chỉnh có nghĩa. Ra shorts.json cho long-to-shorts. Skill lẻ. Dùng khi anh Duy nhờ "chọn đoạn hay trong live", "cut live dài", "lọc đoạn tuyển dụng", "ghép các đoạn thành clip hoàn chỉnh", hoặc sau khi đã có lời chép của buổi live.
---

# Chọn đoạn từ live dài (hạng A và hạng B)

Một việc: đọc **toàn bộ lời chép** của buổi live và quyết định **cắt những clip nào**, chia hai hạng. Không tự dựng video. Skill lẻ; trong bộ `cut-live-dai` nó làm bước chọn.

## Hai hạng
| | **Hạng A** | **Hạng B (chắp vá)** |
|---|---|---|
| Là gì | Đoạn **liền mạch** hay nhất trong live, tự đứng được một mình | Clip ghép từ **nhiều mảnh rải rác** trong live thành **một nội dung hoàn chỉnh có nghĩa** |
| Khi nào | Người nói đã nói trọn một ý, có hook, có thông tin cụ thể | Một chủ đề được nói **rải rác nhiều lần** (quyền lợi, quy trình, điều kiện), hoặc đoạn hay bị cụt, lủng củng, bị ngắt giữa chừng |
| Cách cắt | 1 đoạn, tối đa 3 cut nhỏ **trong cùng một chỗ** (bỏ ậm ừ, nói dở) | 3–8 mảnh từ **các chỗ khác nhau**, xếp theo dàn ý |
| Độ dài | 30–60 s, tối đa 90 s | 30–75 s |
| Tên | `A01_slug`, `A02_slug`… | `B01_slug`, `B02_slug`… |
| Ưu tiên | **Làm trước, xếp theo độ mạnh**: A01 là clip tốt nhất | Chỉ làm khi ghép ra nghĩa; ít mà chắc |

5 clip tốt hơn 15 clip cụt. Không ép đủ số lượng.

## Đầu vào / đầu ra
- Vào: `loi/loi_XX.txt` (từ `long-to-shorts/scripts/doc_loi.py`, mỗi dòng `[mm:ss | giây] câu`, `-- lặng --` đánh dấu chỗ đổi chủ đề). Anh nói rõ số clip, độ dài, công ty chính của buổi live thì theo đó.
- Ra: `shorts.json` đúng định dạng của `long-to-shorts`, thêm các trường `hang`, `dan_y` (hạng B), `nguon` (mốc gốc từng mảnh).

## Cách đọc live (tránh "rác" của live)
Đọc **hết** lời, từ đầu tới cuối. Trong lúc đọc, ghi vào một bảng nháp **mỏ nội dung theo chủ đề**: công ty, lương, thưởng, phụ cấp, ký túc, xe đưa đón, ăn uống, quy trình phỏng vấn, điều kiện (tuổi, giấy tờ, sức khoẻ), giờ làm, câu hỏi của người xem. Mỗi mục kèm mốc phút và **con số đã nghe**. Bảng này dùng để chọn hạng A và ghép hạng B, và để **phát hiện con số khác nhau giữa các lần nói**.

Bỏ qua, không chọn:
- chào hỏi đầu live, đọc tên người mới vào, "ai mới vào nhớ bấm theo dõi", xin like và chia sẻ;
- chờ người vào, nói về mic, mạng, bình luận trôi nhanh;
- đọc bình luận mà không trả lời, hoặc trả lời lủng củng;
- chuyện riêng không liên quan tuyển dụng;
- đoạn Whisper bịa ở chỗ im, đoạn nhạc.
Đoạn có **người khác chen vào, hai người nói chồng** thì bỏ hoặc chỉ lấy phần một người nói rõ.

## Hạng A: tiêu chí
Một đoạn là hạng A khi **đủ cả**:
1. **Tự hiểu được**, không cần nghe phần trước ("như anh vừa nói", "cái này", "bạn hỏi" mà không rõ thì không phải A).
2. **Liền mạch**: một chỗ trong live, các cut nhỏ cách nhau dưới 60 s và chỉ để bỏ ậm ừ, nói dở, lạc đề.
3. **Có hook 1–3 giây đầu**: câu đắt nhất mở đầu. Câu đắt nằm giữa thì được đưa lên làm cut đầu (2–6 s) rồi tới phần đủ, nhưng không lặp nguyên câu.
4. Có **ít nhất một thứ cụ thể**: con số lương, thưởng, điều kiện, quyền lợi; hoặc cặp hỏi–đáp có quan điểm; hoặc câu chuyện có mở–nút–kết.
5. **Kết ở câu chốt**, không treo "thì…", "nhưng mà…".
Xếp hạng A theo độ mạnh (thông tin cụ thể + hook + trọn ý). A01 là tốt nhất.

## Hạng B: luật chắp vá
1. **Dàn ý trước, ghép sau.** Viết `dan_y`: một câu "clip này nói gì" và vai từng mảnh: `mở`, `thân` (có thể nhiều), `kết`. Mảnh nào không có vai thì bỏ.
2. **Mỗi mảnh là một câu hoặc ý trọn**; điểm nối ở **ranh giới câu**. Không để "và", "nhưng", "cho nên", "thì" lơ lửng đầu hay cuối mảnh.
3. **Bỏ mọi tham chiếu ngược** mà mảnh trước không còn: "như anh nói ở trên", "cái đó", "bạn vừa hỏi", "đúng rồi nha".
4. **Thứ tự theo logic của người xem** (mở → thân → kết), không nhất thiết theo thời gian trong live, nhưng **không làm đổi nghĩa**.
5. **Con số và điều kiện phải nhất quán.** So các lần nói trong bảng nháp. Hai lần nói khác nhau (ví dụ thưởng 7 triệu rưỡi rồi 8 triệu): **không trộn**. Dùng lần người nói chắc chắn và mới nhất, hoặc bỏ con số đó, và **ghi vào `ghi_chu`** để anh kiểm.
6. **Không lặp ý**: hai mảnh cùng ý thì lấy mảnh rõ hơn.
7. **3–8 mảnh**, mỗi mảnh ≥ 3 giây, **cùng một người nói**. Khung hình nhảy giữa các mảnh (jump cut) chấp nhận được.
8. **Không dùng lại câu đã nằm trong clip hạng A** nếu còn mảnh khác thay được.
9. **Soi từ lẻ ở điểm nối.** In `timeline.py` và tìm mảnh có **một từ lẻ ở đầu hoặc cuối** ("nhá", "nhé", "nữa"): đó là từ của câu trước hoặc sau lọt vào do mốc Whisper lệch. Dịch `in` về sau hoặc `out` về trước cho hết từ lẻ, chạy lại `--plan`. Hạng A cũng soi nhưng hạng B bị nặng hơn vì nghe rõ ở chỗ ghép.
10. **Đọc lại như người xem lần đầu** bằng `long-to-shorts/scripts/timeline.py`: có hiểu trọn không, có chỗ phải đoán không, có câu nào nghe như đang nói với ai khác không. Phải đoán thì bỏ mảnh hoặc sửa dàn ý.
11. Ghi `nguon`: mốc gốc (mm:ss) của từng mảnh, để anh đối chiếu.

## Hook và tên
- `hook` = ý chính của clip, **≤ 8 chữ**, viết như câu người xem tự hỏi ("Canon còn nhận thưởng cuối năm?"). Không bịa điều live không nói. Trong bộ không chữ, `hook` **dùng để đặt tên project CapCut**, không hiện trên hình.
- `ten` = hạng + số thứ tự + slug không dấu: `A01_canon-thuong-cuoi-nam`, `B02_quyen-loi-ky-tuc`.

## Định dạng `shorts.json`
```json
{"video": "E:/live/live1.mp4",
 "shorts": [
  {"ten": "A01_canon-thuong-cuoi-nam", "hang": "A", "hook": "Canon còn nhận thưởng cuối năm?",
   "cuts": [{"in": 812.4, "out": 816.9}, {"in": 820.1, "out": 861.2}]},
  {"ten": "B01_quyen-loi-ky-tuc", "hang": "B", "hook": "Ký túc Canon có gì?",
   "dan_y": "Quyền lợi ký túc: mở bằng ký túc miễn phí, thân là điện nước và tiện nghi, kết là cách đăng ký",
   "nguon": ["12:05 ký túc miễn phí", "47:30 điện nước", "83:10 cách đăng ký"],
   "ghi_chu": "tiền điện: lần 1 nói 'miễn phí', lần 2 'hỗ trợ 50%': em dùng lần 2 hay bỏ? anh kiểm",
   "cuts": [{"in": 725.0, "out": 731.2}, {"in": 2850.3, "out": 2862.0}, {"in": 4990.2, "out": 5001.6}]}
 ]}
```
`in`/`out` lấy từ số giây trong `loi_XX.txt`. Các trường mới (`hang`, `dan_y`, `nguon`, `ghi_chu`) `build_shorts.py` bỏ qua, chỉ để lưu.

## Báo cáo gửi anh (để duyệt)
Bảng: **hạng – tên – hook – độ dài – câu mở đầu – đoạn gốc (mm:ss)**; hạng B thêm **dàn ý** và các mảnh. Nói rõ: những đoạn hay bị bỏ và vì sao, con số nào mâu thuẫn trong live, clip nào cần anh kiểm kỹ. Chờ anh duyệt trước khi dựng.
