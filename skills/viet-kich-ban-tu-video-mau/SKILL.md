---
name: viet-kich-ban-tu-video-mau
description: Viết kịch bản video ngắn cho kênh tuyển dụng KCN của anh Duy dựa trên video mẫu đã win - hai chế độ, Học (đọc số liệu, phân tích video mẫu, insight đối tượng, rút công thức nhóm content và lưu lại) và Viết (dùng công thức đã lưu cộng bảng sự thật công ty để ra kịch bản, chữ, SFX, nhạc, SRT kèm giả thuyết có thể thua). Skill đồng bộ, ghép từ doc-so-lieu-kenh + phan-tich-video-mau + insight-doi-tuong + viet-kich-ban + earshot + chia-kich-ban + copywriting + social + marketing-psychology. Dùng khi anh Duy gửi video mẫu hoặc link video win và nói "viết kịch bản dựa trên video mẫu", "học video win này", "viết kịch bản nhóm nhận ra chính mình cho công ty X".
---

# Viết kịch bản từ video mẫu (skill đồng bộ)

Skill chỉ điều phối thứ tự và chỗ dừng chờ anh. **Không chép lại luật của skill lẻ**: tới bước nào gọi skill đó bằng Skill tool và làm theo. Trả lời anh Duy bằng tiếng Việt, xưng "em".

| Skill / công cụ | Vai |
|---|---|
| `doc-so-lieu-kenh` | Đọc số công khai, xếp "win" |
| `phan-tich-video-mau` | Bảng DNA (script `phan_tich_mau.py`, SRT, earshot) |
| `insight-doi-tuong` | Chân dung và tâm lý đối tượng |
| `viet-kich-ban` | Viết kịch bản, SRT, giả thuyết |
| `earshot` | Đo âm thanh (gợi ý, chưa kiểm chứng) |
| `chia-kich-ban` | Chia ý và thời lượng nếu cần đưa sang dựng |
| `copywriting`, `social`, `marketing-psychology` | Luật chữ, hook, nguyên tắc tâm lý |
| `tao-skill-content` | Khi công thức đủ chắc, đóng gói thành skill content riêng cho nhóm |

## Hai chế độ
| | **Học** | **Viết** |
|---|---|---|
| Khi nào | Nhóm content mới, hoặc anh thêm video win mới, hoặc làm mới sau 2–4 tuần khi anh yêu cầu | Dùng hằng ngày |
| Việc | Số liệu → DNA → insight → rút **công thức nhóm**, lưu vào `cong-thuc/<nhóm>.md` | Đọc công thức đã lưu, **không phân tích lại video mẫu** |
| Cần từ anh | Video mẫu (file anh tải + link) | Chủ đề, **bảng sự thật công ty** |
| Ra | File công thức (cấu trúc, hook, nhịp, âm thanh, giả thuyết, hạn chế) | Kịch bản + SRT + giả thuyết |
Mỗi lần Viết luôn **làm mới** bảng sự thật và chủ đề (chế độ thưởng, lương đổi theo tuần). Thêm video mẫu cho nhóm: chỉ phân tích video đó và **cập nhật** công thức, ghi ngày.

## Luật chung của bộ
- Video mẫu **anh tải về và gửi đường dẫn**; em không tải từ nền tảng.
- Em chỉ đọc **số công khai**, không đăng nhập thay anh. Bình luận chỉ khi anh đã đăng nhập sẵn trong khung trình duyệt của em.
- Video kênh khác: **học cấu trúc và nhịp**, không sao chép lời, hình, nhân vật, tên kênh. Học cả cảnh quay người thật nơi công cộng. Luật xin phép và 18 tuổi vẫn áp cho **video do mình quay** (`phong-van-thuc-te`).
- **Số liệu công ty chỉ từ bảng sự thật anh duyệt.** "Hoàn hảo hơn" là **giả thuyết có thể thua**, không phải lời hứa.
- Mọi báo cáo ghi **ngày đọc số liệu** và **mức em đã xem/nghe** (khung hình, SRT, số đo earshot; chưa nghe nhạc).
- Chạy theo thứ tự, **dừng chờ anh ở 5 chỗ**; chưa duyệt thì không sang bước sau. Chạy lệnh Python tiếng Việt bằng `python -X utf8 -I`.

## Quy trình Học

### Bước 0. Hỏi đủ (tối đa 3 câu kèm mặc định)
Video mẫu nào (file + link), nhóm content tên gì, đối tượng (nữ/nam, tuổi, vùng) nếu anh đã biết.

### Bước 1. Số liệu (`doc-so-lieu-kenh`)
Đọc số công khai của video và kênh, xếp win, chấm "content chất".
**Dừng 1:** gửi bảng số liệu và chỗ chưa đọc được (view, bình luận, giữ chân). Chờ anh xác nhận video nào tính là win.

### Bước 2. DNA (`phan-tich-video-mau`)
Chạy `phan_tich_mau.py`, xem `sheet.jpg` và `lines.srt`, điền bảng DNA, so cặp cùng chủ đề nếu có.
**Dừng 2:** gửi bảng DNA. Anh sửa chỗ em đọc sai.

### Bước 3. Insight đối tượng (`insight-doi-tuong`)
**Dừng 3:** gửi chân dung và insight (có bằng chứng, độ chắc, chỗ thiếu dữ liệu). Chờ anh xác nhận.

### Bước 4. Hướng cải tiến và lưu công thức
Rút công thức nhóm (cấu trúc, hook, nhịp, âm thanh), nêu **3 hướng cải tiến** so với mẫu, mỗi hướng kèm lý do tâm lý và **giả thuyết có thể thua**.
**Dừng 4:** anh chọn hướng. Lưu vào `cong-thuc/<nhóm>.md` (ngày lập, nguồn mẫu, số liệu win, hạn chế). **Một video win chưa phải công thức**: file ghi rõ "n mẫu" và chỉ gọi là "công thức tạm" khi < 3 video win.

## Quy trình Viết

### Bước 5. Kịch bản (`viet-kich-ban`)
Đọc `cong-thuc/<nhóm>.md`, nhận **bảng sự thật** của công ty và chủ đề. Viết kịch bản, SRT, giả thuyết, kiểm tra cuối (số khớp bảng sự thật, 3 câu hỏi `copywriting`, dấu hiệu AI, `[CẦN: …]`).
**Dừng 5 (giao anh):** file kịch bản và nói rõ phần dựa trên số đo, phần giả thuyết, chỗ `[CẦN: …]`. Sau khi anh duyệt thì **chuyển sang dựng** bằng skill đồng bộ của dạng video đó (`edit-video-rep-cmt`, `edit-video-phong-van`, `edit-video-cam-nang`…).

## Sau khi đăng
Khi video đã đăng, đọc lại số liệu (`doc-so-lieu-kenh`) và so với giả thuyết đã ghi: **giữ kiểu thắng, bỏ kiểu thua**, cập nhật công thức. Khi một nhóm có ≥ 3 video win, đề xuất đóng gói thành skill content riêng bằng `tao-skill-content`.

## Giới hạn nói thật
- Em không xem hay nghe video như người: hình đọc qua khung hình, âm thanh qua số đo và gợi ý earshot chưa kiểm chứng.
- Nền tảng có thể chặn đọc tự động; giữ chân chỉ chủ kênh có.
- Công thức hiện chỉ dựa trên rất ít video win; coi là giả thuyết cho tới khi có số liệu của chính kênh anh.
- Skill chưa chạy trọn bộ Học → Viết với một công ty thật (chờ bảng sự thật của anh).
