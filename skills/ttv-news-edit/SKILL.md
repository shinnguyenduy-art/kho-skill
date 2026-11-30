---
name: ttv-news-edit
description: Dựng / edit video dọc theo style kênh Tri Thức Việt News (TTV NEWS) — khung đỏ "Tri Thức Việt · NEW UPDATE" ở hook, logo TTV NEWS, thanh "ngày đăng", chữ từ khoá vàng viền đen, B-roll nền mờ, VO + nhạc nền corporate + SFX pop/ding. Dùng khi anh Duy nhờ edit, dựng, làm hook, gắn khung, làm video "Góc Thắc Mắc", video sự việc/phỏng vấn, video tình huống KCN cho page Tri Thức Việt News.
---

# Style edit Tri Thức Việt News (học từ 3 video mẫu, 18/11/2026)

Mẫu: "Sự việc căng thẳng diễn ra tại Tri Thức Việt" (phỏng vấn, 104s), "Tình yêu khu công nghiệp" (tình huống selfie, 55s), "ai biết công ty này điểm danh nhé!" (Góc Thắc Mắc – giới thiệu công ty, 54s).

## Khung (template) — lớp phủ cố định 1080x1920
File khung nằm trong `assets/` của skill này (`C:\Users\Long\.claude\skills\ttv-news-edit\assets\`):
- `khung_goc.jpg` – ảnh gốc anh Duy gửi (nền trắng = vùng video).
- `khung_full.png` – toàn bộ khung, vùng video trong suốt (dùng cho đoạn hook).
- `khung_co_dinh.png` – chỉ logo TTV NEWS + thanh ngày đăng (dùng suốt video sau hook).
- `khung_hook.png` – chỉ khối hook đỏ (y ≥ 1290), để làm hiệu ứng vào/ra riêng.
Ghép: `overlay` PNG lên video 1080x1920; hook 0→Ns dùng `khung_full.png`, sau đó `khung_co_dinh.png`. Chữ ngày đăng vẽ lên thanh bạc (~x40, y1215, chữ nghiêng xám đậm ~30px); tiêu đề hook vẽ trong panel đỏ (y≈1500–1650).
Gồm:
- **Logo TTV NEWS** góc trên trái (~x130–390, y265–320). Có suốt video.
- **Thanh "ngày đăng"** bạc viền đỏ, cạnh vát, bên trái (~y1200–1260, rộng ~565px), chữ nghiêng nhỏ `ngày đăng : dd/mm/yy`. Có suốt video.
- **Khối hook** (chỉ ở đầu video): băng đỏ "Tri Thức Việt" (chữ trắng đậm) + chuông đỏ + nhãn "NEW / UPDATE" (chữ trắng nghiêng condensed trên nền đỏ sẫm), panel đỏ phủ ~27% đáy (từ y≈1400) có bản đồ chấm, chữ "TRI THỨC VIỆT" và xe khách Tri Thức Việt.
- Footage nằm trên khung trắng (vùng trắng là vùng video).

## Hook (0 → 3.5–6.5 giây)
- Hiện khối hook đỏ + **tiêu đề trong panel đỏ**: dòng 1 chữ VÀNG đậm có dấu hai chấm / dấu hỏi ("Căng thẳng:", "Góc Thắc Mắc:", "Cực phẩm KCN…?"); dòng 2 (tuỳ) chữ trắng đậm nhỏ hơn tóm sự việc, từ đắt tô vàng ("Công ty gì mà **hot dữ vậy???**").
- Độ dài hook: 3.4s (tình huống), 3.9s (Góc Thắc Mắc), 6.3s (sự việc dài).
- Có thể làm nền hook là đoạn video **phóng to + nhoè** (teaser), rồi cắt "bụp" sang hình nét full khung khi khối đỏ biến mất.
- Hết hook: tắt khối đỏ, chỉ giữ logo + thanh ngày đăng. Chuyển bằng cut cứng + SFX whoosh/pop.

## 3 dạng video
1. **Sự việc / phỏng vấn** (camera đặt cố định, ít cắt: ~1 cut / 20–25s)
   - Giữ âm gốc; nhạc nền corporate truyền cảm hứng chạy nhỏ dưới giọng.
   - **Làm mờ mặt người không đồng ý** bằng đốm tròn trắng mềm (blur trắng) bám theo mặt.
   - Tag xám mờ `Nguồn: <tên người quay>` ngay dưới thanh ngày đăng.
   - Ý chính / điều kiện: hộp **vàng** chữ đen nhỏ ở lower-third ("Điều kiện: …").
2. **Tình huống / skit KCN** (selfie dọc, 1 take dài)
   - Caption tiêu đề cố định chữ trắng thường, nhỏ, ngay dưới logo ("Buổi đầu tiên đi làm công ty"), không viền dày.
   - Nhạc funk/vui ở hook và đoạn kết; giữa video lo-fi nhỏ dưới thoại; outro dồn pop SFX.
3. **Góc Thắc Mắc / giới thiệu** (VO thuyết minh + B-roll)
   - Cắt nhanh: ~1 cảnh / 2.8s, theo nhịp câu VO.
   - Footage ngang/ảnh: **bố cục nền mờ** – hình chính ở giữa, phía trên/dưới là bản phóng to nhoè của chính nó.
   - Chữ từ khoá ở giữa-trên khung (y≈0.2–0.3), 2 tầng: dòng nhỏ trắng (ngữ cảnh) + dòng to **vàng** (từ khoá) — đều viền đen dày + bóng; nghiêng nhẹ ~-3°. Ví dụ: "là / SUMI-HANEL", "liên doanh / Việt Nam × Nhật Bản", "hơn / 8.500 lao động".
   - **Con số** đặt trong vòng elip viền vàng ("tròn ③⓪ năm", "hơn 8.500").
   - Chữ vào bằng pop (nảy), đổi chữ mỗi câu.
   - Ảnh minh hoạ vui cho ẩn dụ (pin 1% cho "dây sạc đứt lúc pin còn 1%").

## Chữ
- Font không chân đậm, có dấu tiếng Việt (gần với Be Vietnam Pro ExtraBold / Montserrat ExtraBold); nhãn NEW/UPDATE dạng condensed nghiêng.
- Màu: vàng (~255,214,0), trắng, viền đen; đỏ thương hiệu (~200,20,30).
- Viết thường có hoa đầu câu cho dòng phụ; từ khoá chính có thể VIẾT HOA (tên công ty).

## Âm thanh
- Nhạc nền corporate / inspirational chạy liên tục (dạng Góc Thắc Mắc nhạc to, bám nhịp ~87 BPM); funk ở hook/outro cho dạng tình huống.
- SFX: pop/chat-pop & ding mỗi lần chữ hiện (~3–4s/lần), whoosh ở chuyển cảnh, sub-bass hit ở ý quan trọng.
- Loudness mẫu: Góc Thắc Mắc -11.7 LUFS (to, có clip); sự việc -16 LUFS; tình huống -20 LUFS (quá nhỏ).
  → Chuẩn khi xuất: **-14 LUFS, true peak ≤ -1 dBTP** (to đều, không vỡ); giọng rõ hơn nhạc ~10 LU.

## Xuất
- 1080x1920, 30 fps, H.264 crf ~20, AAC 192k, faststart. Nguồn 720p thì upscale lên 1080x1920.
- Cập nhật "ngày đăng" đúng ngày đăng thực tế.

## Quy trình đề xuất
1. Đo video nguồn (ffprobe, scene cut, ebur128), xác định dạng 1/2/3.
2. Viết hook (tiêu đề vàng + dòng phụ) → anh Duy duyệt.
3. Lấy lời thoại có mốc thời gian (ElevenLabs transcribe, hỏi trước vì tốn credit) để đặt chữ/SFX theo câu.
4. Render bằng ffmpeg/Python: footage → (nền mờ nếu ngang) → chữ → khung PNG → SFX/nhạc → loudnorm.
5. Làm bản xem trước ~15–20s đầu cho anh duyệt rồi mới làm hết.
