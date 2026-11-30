---
name: long-to-shorts
description: Cắt một video dài (podcast, nói chuyện, phỏng vấn ngồi, livestream, talkshow 20 phút – 3 tiếng) thành nhiều clip ngắn 9:16 cho TikTok/Reels/Shorts hàng loạt - Whisper đọc lời trên máy, chọn các đoạn có ý trọn vẹn và hook mạnh, cắt đúng ranh giới chữ, tự khung theo mặt người (2 người thì để khung ngang trên nền mờ), cháy phụ đề + tiêu đề hook, xuất mp4 + .srt + project CapCut. Dùng mỗi khi anh Duy gửi một video dài và nói "cắt short", "cắt ra nhiều clip", "làm TikTok từ podcast", "cắt highlight", "lọc đoạn hay", "băm video", "chia nhỏ video", "làm reels từ buổi live", "được mấy clip ngắn", kể cả khi chỉ dán đường dẫn một file dài. Không dùng để dựng một vlog từ nhiều clip quay thô (dùng vlog-cut) hay video tuyển dụng dạng bản tin/rep comment/phỏng vấn KCN (dùng dung-video-dao).
---

# Cắt video dài thành nhiều short

Mục tiêu: từ một video nói chuyện dài, ra **nhiều short đứng được một mình** - người lướt TikTok chưa xem bản gốc vẫn hiểu, bị giữ lại ở 3 giây đầu, và nghe trọn ý. Số lượng chỉ có ý nghĩa khi từng clip đều xem được; 5 clip tốt hơn 15 clip cụt.

## Vì sao làm theo cách này

- **Chọn đoạn bằng lời, không bằng hình.** Podcast gần như cùng một khung suốt buổi; giá trị nằm ở câu nói. Phải đọc hết lời thoại rồi mới chọn.
- **Không cắt giữa chữ.** Script tự kéo điểm cắt về ranh giới chữ. Đầu short nên bắt đầu ở đầu câu, cuối short kết ở cuối ý (không treo "thì…", "nhưng mà…").
- **Whisper hay bịa câu** ở đoạn im/nhạc ("Hãy subscribe cho kênh…") - script đã lọc phần lớn, gặp câu lạ ở đoạn lặng thì đừng chọn.
- **Khung 9:16 từ nguồn ngang:** một người → cắt dọc theo mặt; hai người ngồi xa nhau → không khung dọc nào chứa đủ, nên để cả khung ngang ở giữa trên nền mờ (layout `fit`). Script tự chọn, nhưng soát lại bằng ảnh.
- **Không ghi đè project CapCut đã có** (anh có thể đang mở). Tên trùng thì script bỏ qua.

## Công cụ

Scripts ở `~/.claude/skills/long-to-shorts/scripts/` (gọi tắt `$S`). Python hệ thống chạy với `-I`; riêng transcribe dùng python của venv Whisper (chung với vlog-cut, đã cài sẵn ở `%LOCALAPPDATA%/vlog-cut/whisper-venv`). Cần ffmpeg (có libass), numpy, opencv ≥4.8, pillow. CapCut cần `E:/agentcut-tools` (pycapcut + fixmeta) và `E:/capcut/CapCut Drafts`.

Mọi file làm việc đặt trong thư mục con cạnh video: `<thư mục video>/_shorts_<tên video>/` (tx/, loi/, shorts.json, các short). Không ghi gì khác vào thư mục gốc.

## Quy trình

### 1. Lấy lời thoại (chạy nền)
```
python -I $S/setup_whisper.py                 # in WHISPER_PY=... (đã cài thì in ngay)
<WHISPER_PY> -I $S/transcribe.py <_shorts>/tx <video>
python -I $S/doc_loi.py <_shorts>/tx <video> <_shorts>/loi
```
GPU RTX 3050: khoảng 1 phút xử lý cho 10–15 phút video - video 1 tiếng mất ~5 phút, chạy `run_in_background`. Trong lúc chờ, hỏi anh những gì chưa rõ (xem bước 2).

### 2. Hỏi nhanh nếu anh chưa nói
- Muốn khoảng bao nhiêu clip, dài bao lâu? Mặc định: **30–60 s**, lấy tất cả đoạn đủ tốt (thường 1 clip / 5–8 phút podcast).
- Có cháy phụ đề không? Mặc định có. Có cần project CapCut không? Mặc định có nếu máy có bộ AGENT CUT.
- Tên riêng / thương hiệu hay bị nghe nhầm (để làm `fix.json`).

Không hỏi lại những gì anh đã nói. Không có câu trả lời thì dùng mặc định.

### 3. Đọc hết lời thoại → chọn short
Đọc **toàn bộ** `loi/loi_XX.txt` (mỗi file ~20 phút). Đánh dấu `-- lặng --` thường là chỗ đổi chủ đề.

Một đoạn đáng làm short khi có ít nhất một trong các thứ sau, và **tự hiểu được không cần ngữ cảnh trước đó**:
- một câu hỏi rõ + câu trả lời có quan điểm ("Có nên…?" → "Theo mình là không, vì…")
- câu chuyện có mở – nút – kết (kể chuyện thật, thất bại, bước ngoặt)
- con số, sự thật gây bất ngờ, lời khuyên cụ thể làm theo được
- câu nói gắt / tranh cãi / hài - cảm xúc thật

Cách ghép:
- **Hook 1–3 s đầu là quan trọng nhất.** Mở bằng câu đắt nhất của đoạn. Nếu câu đắt nằm giữa đoạn, được phép đưa nó lên đầu làm cut thứ nhất (2–6 s), rồi đến phần đầy đủ - nhưng đừng lặp nguyên câu đó hai lần sát nhau.
- Bỏ phần rào đón, "ờ, à, thì là", câu lạc đề, đoạn hỏi lại MC dài dòng - bằng cách chia thành nhiều cut nhỏ trong cùng một short.
- Kết ở câu chốt ý, không kết lơ lửng.
- Hai short không dùng chung một câu nói.
- `hook` = dòng tiêu đề hiện trên đầu clip suốt short: ngắn (≤ 8 chữ), nói đúng ý short, viết như câu người xem tự hỏi ("Lương 10 triệu có mua nổi nhà?"). Không bịa điều video không nói.

Viết `<_shorts>/shorts.json` (đặt tên `ten` có số thứ tự + slug, ví dụ `03_bo-viec-nha-nuoc`):
```json
{"video": "E:/podcast/tap12.mp4",
 "shorts": [
  {"ten": "01_mua-nha-truoc-30", "hook": "Có nên mua nhà trước 30?",
   "cuts": [{"in": 812.4, "out": 816.9}, {"in": 754.5, "out": 801.2}]}
 ]}
```
`in`/`out` lấy từ số giây trong `loi_XX.txt`. Tuỳ chọn mỗi cut: `"layout": "crop" | "fit" | "full"`, `"cx": 700` (tâm ngang hệ 1920 khi crop), `"vol": 0.8`, `"file"` nếu khác video mặc định.

### 4. Soát kế hoạch
```
python -I $S/build_shorts.py <_shorts>/shorts.json <_shorts>/tx <_shorts> --plan
```
In lời từng cut (đã kéo về ranh giới chữ), độ dài, khung tự chọn. Đọc lại như người xem lần đầu: câu đầu có giữ chân không, có cụt ý không, có `<<< NGẮN QUÁ / DÀI QUÁ` không. Sửa shorts.json, chạy lại đến khi ổn.

### 5. Dựng hàng loạt (chạy nền)
```
python -I $S/build_shorts.py <_shorts>/shorts.json <_shorts>/tx <_shorts> --fix <_shorts>/fix.json --capcut "<Tên tập>"
```
- `fix.json` = `[["chữ sai", "chữ đúng"], ...]` - sửa tên riêng Whisper nghe nhầm. Không có thì bỏ `--fix`.
- `--no-burn`: không cháy phụ đề (anh tự làm chữ trong CapCut). `--only 01,04`: dựng lại vài short.
- ~30–60 s mỗi short. Âm lượng đã chuẩn -14 LUFS.

Xem `_kiem-tra.jpg` (6 khung mỗi short): mặt có bị cắt mất, khung có đen, phụ đề có che mặt, hook có tràn không. Cảnh sai khung → ghi `layout`/`cx` tay vào cut đó, dựng lại bằng `--only`. Xoá ảnh soát sau khi xong.

## Bàn giao cho anh

Gửi 1–3 short tiêu biểu bằng SendUserFile (không gửi cả chục file một lúc), rồi trả lời gồm:
- bảng: số – tên – độ dài – hook – câu mở đầu – đoạn gốc (mm:ss)
- thư mục chứa tất cả short + .srt, tên các project CapCut (báo anh tắt rồi mở lại CapCut để thấy)
- **lưu ý thật**: phụ đề có thể sai chính tả tên riêng, short nào khung `fit` (hai người), đoạn hay nào bị bỏ và vì sao, có ai lộ mặt cần xin phép không, chưa mở thử trong CapCut.
