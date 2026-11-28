---
name: chon-nhac-mood
description: Chọn nhạc nền hợp mood cho video cẩm nang, hướng dẫn, giải thích của anh Duy từ kho nhạc CapCut đã tải sẵn trên máy - quét và đo từng bài bằng số (nhịp, độ sáng, độ dồn, đoạn mở đầu), xếp hạng theo mood (dịu, ấm, sáng, gấp), đo mức to thật bằng LUFS rồi tính hệ số volume để nhạc nằm dưới giọng đọc hoặc đứng một mình đúng mức. Ra 3–8 bài đề cử để anh nghe và duyệt. Skill lẻ. Dùng khi anh Duy nói "chọn nhạc nền", "thêm nhạc mood cho video cẩm nang", "nhạc nào hợp video này", "chỉnh mức nhạc", hoặc là bước 4 của edit-video-cam-nang.
---

# Chọn nhạc mood

Một việc: **đề cử nhạc nền** hợp mood video và **tính mức to** cho từng bài. Skill lẻ; trong bộ `edit-video-cam-nang` nó làm bước 4. Skill này **không nghe được**: xếp hạng bằng số đo, nên anh nghe và quyết định cuối.

## Đầu vào / đầu ra
- Vào: **mood** anh muốn (hoặc em đề xuất theo kịch bản), **độ dài video** (giây, lấy từ `chia-kich-ban`), video **có hay không giọng đọc**.
- Ra: 3–8 bài đề cử kèm số đo, `music_pick.json` (có `volume_capcut` từng bài). Chờ anh nghe và duyệt.

## Bốn mood
| Mood | Số đo (nhịp, độ sáng, độ dồn) | Hợp với |
|---|---|---|
| `diu` | 60–95 bpm, tối, ít nhịp | cẩm nang cần nghe rõ lời và chữ, hướng dẫn từng bước |
| `am` | 70–105 bpm, sáng vừa, đều | tuyển dụng, quyền lợi, ký túc, câu chuyện tin cậy |
| `sang` | 100–135 bpm, sáng, đều | giới thiệu, mở đầu, lời khuyên vui |
| `gap` | 120–150 bpm, sáng, dồn | nhắc nhở, hạn chót, cảnh báo nhẹ |
Mood chọn theo **kịch bản**, không theo gu: hỏi anh khi hai mood đều hợp. Cẩm nang mặc định em đề xuất `diu` hoặc `am`.

## Quy trình
1. **Có catalog chưa?** Xem `E:\agentcut-tools\music_bank\catalog.json`. Chưa có thì quét (mục "Quét kho nhạc"). Quét xong dùng lại được cho mọi video.
2. Chạy xếp hạng:
   `python -X utf8 -I scripts/pick_music.py --mood am --target-sec 45 [--co-vo] --top 8`
   Script bỏ bài **ngắn hơn video 2 giây trở lên** (không lặp bài), xếp theo điểm (càng thấp càng hợp), **đo LUFS thật trên stereo** của từng bài đề cử và tính `volume_capcut`.
3. Kiểm tra `canh_bao` từng bài (đỉnh sau chỉnh vượt -1 dBFS; có thể có lời).
4. Gửi anh bảng đề cử (mục "Báo cáo"). **Dừng chờ anh nghe và duyệt.**
5. Anh chọn một bài: ghi `music.json` cho bước dựng (tên file trong cache, `bat_dau_s`, `fade_ra_s`, `volume_capcut`). Việc **gắn vào project CapCut** do bước dựng của `edit-video-cam-nang` làm, không làm ở đây.

## Mức to
- **Có giọng đọc:** nhạc nền nằm dưới giọng **ít nhất 12 LU**. Script đặt đích nhạc đứng một mình ở **-27 LUFS** (giọng khoảng -14 LUFS). Sau khi dựng, mức tổng của video vẫn phải **-14 LUFS** và đỉnh ≤ -1 dBFS: chạy `qc-ban-tin/scripts/peak_fix.py`.
- **Không giọng đọc:** nhạc là âm chính, đích **-14 LUFS**.
- `volume_capcut` là hệ số nhân trên file gốc (1,0 = giữ nguyên). Hệ số quá lớn (> 3) nghĩa là bài gốc rất nhỏ: nhắc anh, vì dễ nghe nhiễu.
- **Luôn có fade ra 1,5 s** cuối video (và có thể fade vào 0,5 s). Nhạc **không lặp**: bài phải đủ dài.
- Không đặt nhạc có **lời** dưới giọng đọc: lời bài hát tranh với lời người đọc.

## Quét kho nhạc
Nguồn: thư mục nhạc CapCut đã tải về máy: `%LOCALAPPDATA%\CapCut\User Data\Cache\music` (tên file là mã băm, khoảng 10.500 file, chừng 2.700 file ≥ 1 MB là nhạc dài).
1. `python -X utf8 -I scripts/scan_music.py` đo từng bài: độ dài, nhịp (bpm và độ chắc), độ sáng (centroid), độ động, số nốt nhấn mỗi giây, đoạn mở đầu lặng, và `voc_hint` (tỷ lệ năng lượng ở dải giọng nói). Mỗi bài khoảng 0,7 giây, **cả kho chừng 30 phút**, chạy tiếp được nếu bị ngắt. Chỉ **đọc** cache, không sửa.
2. Chạy nền khi anh đồng ý; lần đầu dùng skill thì báo anh trước vì mất thời gian.
- **Giấy phép:** nhạc trong cache thuộc thư viện CapCut, chỉ dùng trong project CapCut của anh. **Không chép nhạc ra ngoài, không đóng gói vào skill hay zip, không đưa lên GitHub.** File skill chỉ chứa script.

## Báo cáo gửi anh (để duyệt)
Bảng: **# – mã bài (rút gọn) – dài (s) – bpm – độ sáng – LUFS gốc – volume CapCut – cảnh báo**, kèm mood đã chọn, vì sao hợp kịch bản, và đường dẫn file để anh nghe thử (`%LOCALAPPDATA%\CapCut\...\music\<mã>`). Nói rõ: **chưa ai nghe**, xếp hạng chỉ theo số. Nếu catalog còn ít bài hợp thì nói thẳng.

## Giới hạn nói thật
- Em không nghe được. "Hợp mood" là số đo (nhịp, độ sáng, độ dồn) chứ chưa có ai nghe. earshot đã cài ở `E:\earshot` (từ 28/11/2026): trước khi gửi bảng đề cử, chạy `earshot describe` và `earshot measure --music` cho từng bài đề cử để có thêm gợi ý thể loại, mood, có giọng hát hay không, và đối chiếu nhịp. Mỗi lệnh cần đặt `EARSHOT_HOME=E:\earshot\hf` và dùng `E:\earshot\venv\Scripts\earshot.exe`. Các nhãn mood, thể loại của earshot là "unvalidated hints" (sai khoảng 1 trong 5 bài): vẫn phải để anh nghe.
- **Nhịp ước lượng có thể sai** (gấp đôi hoặc nửa), nhất là bài `bpm_conf` thấp (< 0,15). Đừng tin nhịp ở bài đó.
- **`voc_hint` chỉ là gợi ý yếu**: cao thì có thể có lời, nhưng nhạc cụ ở dải giữa cũng làm số cao. Anh nghe để chắc.
- Tên bài và nghệ sĩ không có trong cache (chỉ có mã băm): anh nhận ra bằng cách nghe.
- Chỉ quét 90 giây đầu mỗi bài; đoạn sau có thể khác.
