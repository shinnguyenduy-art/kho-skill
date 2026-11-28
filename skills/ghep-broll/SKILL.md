---
name: ghep-broll
description: Ghép B-roll (hình minh hoạ) lên video người nói cho bản tin tuyển dụng, lấy cảnh từ kho E:\broll của anh Duy - chọn câu nào cần hình, chọn thư mục và clip theo chủ đề lời nói, đặt mốc theo ranh giới chữ, giữ nguyên tiếng gốc, tắt tiếng B-roll, lập bảng B-roll để duyệt rồi thêm vào project CapCut. Skill lẻ. Dùng khi anh Duy nhờ "ghép B-roll", "chèn hình minh hoạ", "thêm cảnh lên bản tin", "bản tin này cứ mặt người hoài, thêm hình đi".
---

# Ghép B-roll

Một việc: chọn chỗ và cảnh B-roll phủ lên hình người nói, **giữ nguyên tiếng gốc**. Skill lẻ; trong bộ `edit-video-ban-tin` nó chạy sau bước chữ nhảy. Luật rút từ luật B-roll anh đã duyệt cho TTV News (`ttv-news-content`, `ttv-news-edit`) và chỉnh cho bản tin một người nói. Phần nào anh thấy lệch thực tế thì sửa trong skill này.

## Đầu vào / đầu ra
- Vào: lời chép của **bản đã cắt** (có mốc theo từ) và file `scenes` chữ nhảy nếu có.
- Ra: **bảng B-roll** để anh duyệt, sau đó danh sách đoạn để thêm vào draft.

## Nguồn: kho `E:\broll`
Kho riêng của anh, 11 thư mục theo chủ đề, **118 clip** (111 dọc, 7 ngang; phần lớn 720×1280, dài 3–200 giây). Đây là nguồn **duy nhất** của skill: không tải thêm hình từ mạng.

| Thư mục | Dùng khi lời nói nhắc tới |
|---|---|
| `01_Qua-Trung-thu-van-chuyen-phat-qua` | quà Trung Thu, phát quà cho lao động |
| `02_Su-kien-Vui-Tet-Trung-Thu` | sự kiện, hoạt động Trung Thu |
| `03_Nha-an-canteen` | ăn uống, bữa ăn, nhà ăn, canteen |
| `04_Ky-tuc-xa-lao-dong-nhan-phong` | ký túc xá, nhận phòng, vào ở |
| `05_Ky-tuc-xa-phong-o-va-toa-nha` | phòng ở, tòa nhà ký túc |
| `06_Xe-dua-don-Tri-Thuc-Viet` | xe đưa đón, xe khách Tri Thức Việt |
| `07_Xep-hang-tap-trung-lao-dong` | tập trung, xếp hàng, đông lao động |
| `08_KCN-ngoai-canh-lao-dong-di-lam` | khu công nghiệp, đi làm, ngoại cảnh công ty |
| `09_Cong-trinh-xay-dung` | công trình, xây dựng (chỉ 2 clip) |
| `10_Ban-ho-so-check-in-nhan-vien` | hồ sơ, giấy tờ, check-in, phỏng vấn, ký hợp đồng |
| `11_Cong-nhan-trong-xuong-tu-lieu-TikTok` | **mặc định không dùng**, xem dưới |

Có thể có 1–2 thư mục mới anh thêm sau: lời nhắc tới thứ chưa có thư mục thì ghi "chưa có cảnh" trong bảng, không lấy đại cảnh khác.

### Lưu ý riêng của kho
- **Thư mục 11 là tư liệu tải từ TikTok** (tên file `snaptik…`, `tiktok_hd…`): quay bởi người khác, có thể dính logo và tên kênh. Theo luật của `dung-video-dao`, video tải về chỉ để học cách dựng, **không chép logo hay tên kênh người khác**. Vì vậy **không đưa vào B-roll** trừ khi anh duyệt từng clip, và clip đó phải che hoặc cắt sạch watermark.
- **Thư mục 01 và 02 là mùa Trung Thu.** Chỉ dùng khi lời nói đang nhắc quà hoặc sự kiện Trung Thu. Không dùng làm cảnh chung chung, vì người xem dễ hiểu là chuyện hiện tại.
- **Tên file vô nghĩa** (dãy số), không đoán được nội dung. Phải xem hình mới chọn (bước 2).
- Clip dài 8–200 giây: **chỉ lấy một đoạn 2–4 giây** trong clip, không dùng nguyên clip.
- Clip 720×1280 phóng lên 1080×1920 sẽ hơi mềm: ổn cho cảnh 2–4 giây, đừng zoom thêm.
- Dùng `.mp4` tại chỗ (đường dẫn gốc `E:\broll\…`), **không đổi tên, không di chuyển, không xoá** file trong kho.

## Bước 1. Chọn câu cần hình
B-roll chỉ để **minh hoạ điều người nói đang nhắc mà nhìn thấy được** và có thư mục tương ứng trong kho.
- **Không phủ B-roll lên:**
  - câu hook đầu video: giữ mặt người nói ít nhất **2 giây đầu**;
  - câu kêu gọi và lời chào kết;
  - câu chốt nhấn mạnh (`punch`) và câu đắt nhất: giữ hình người nói để thấy biểu cảm.
- **Người nói vẫn là chính:** hình người nói chiếm **ít nhất 65%** thời lượng. Mỗi video khoảng **3–6 cảnh**.
- Hai B-roll cách nhau **ít nhất 1,5 giây** hình người nói. Ngoại lệ đã dùng khi anh bảo thêm cảnh: **một danh sách quyền lợi nói liền nhau** (ăn, ở, xe đưa đón) được ghép thành **một khối tối đa 2 cảnh liền nhau**, tổng ≤ 4,5 giây, rồi quay lại người nói ít nhất 1,5 giây.
- Cảnh nên **cho thấy đúng thứ được nhắc** (nói "ăn 2 bữa" thì chọn cảnh có bữa ăn, như clip #18, hơn là cảnh nhà ăn đông người).

## Bước 2. Chọn cảnh trong kho
1. **Đọc `E:\broll\_index.json`** (đã lập ngày 28/11/2026 cho 118 clip). Mỗi clip có: `id`, `file` (đường dẫn trong kho), `dai_giay`, `khung`, `mo_ta`, `tu_khoa`, `nguoi`, `dung`, `luu_y`, `ghi_chu`. Tìm clip bằng `tu_khoa` và `mo_ta` khớp với câu đang nói.
   - Mô tả được lập từ **3 khung hình mỗi clip** (ở 15%, 50%, 85%), chưa xem từng giây: chi tiết nhỏ có thể sai. **Trước khi đưa vào bảng, xem lại khung hình của clip đã chọn** (`ffmpeg -ss … -frames:v 1`) để chắc đúng cảnh và chọn đúng đoạn.
   - Kho có thêm clip mới (chưa có trong chỉ mục) thì xem hình, thêm mục mới vào cuối `_index.json` với `id` kế tiếp, **không sửa mục cũ** ngoài trường `ghi_chu` khi anh bảo.
   - `ghi_chu` do anh điền (công ty, địa điểm quay thật, hoặc "không dùng"). Trống nghĩa là chưa biết: coi là cảnh minh hoạ.
2. **Chọn thư mục** theo bảng trên, rồi **chọn clip** theo chỉ mục. Ưu tiên cảnh sạch, rõ. Theo các trường của chỉ mục:
   - `dung = can_duyet` (9 clip thư mục 11): bỏ qua, trừ khi anh duyệt.
   - `nguoi = ro` (56 clip có người nhìn rõ mặt): với câu nói về chuyện nhạy cảm (kỷ luật, nghỉ việc, vấn đề lương) **không dùng**; còn lại làm mờ mặt như bản tin vẫn làm hoặc ưu tiên clip `xa` / `khong`. `nguoi = khong` (14 clip: phòng ở, tòa nhà, xe, bãi xe, công trình) và `xa` là lựa chọn an toàn nhất.
   - `mua = trung-thu` (thư mục 01, 02): chỉ khi lời nói nhắc Trung Thu.
   - Clip trùng hệt: **#23 = #24** và **#115 = #116**, chọn một.
   - `luu_y` ghi rõ clip ngang, quá ngắn, quá dài, có logo (vd. clip #70 có biển Canon: chỉ dùng khi lời nói nhắc Canon).
3. **Chọn đoạn** 2–4 giây trong clip (mốc `source_timerange`), tránh đoạn rung, mờ, người nhìn thẳng vào máy.
4. Cùng một clip không dùng hai lần trong một video. Hai video liên tiếp nên tránh trùng cảnh.
- **Tên công ty hoặc địa danh cụ thể** (Goertek, Canon…) trong lời nói: chỉ dùng cảnh mà `ghi_chu` xác nhận là của công ty đó. Chưa xác nhận thì dùng cảnh chung và ghi **"Hình ảnh minh hoạ"** trên hình.
- **Con số, lương, thưởng, quyền lợi:** không dùng cảnh để "minh hoạ" theo kiểu làm người xem hiểu sai (cảnh phòng ở tốt hơn thực tế cho câu nói về ký túc).
- **Người có mặt rõ trong cảnh** mà chưa rõ đã đồng ý quay: ưu tiên cảnh toàn, cảnh lưng, hoặc làm mờ mặt như bản tin vẫn làm.

## Bước 3. Đặt mốc
- Mốc vào và ra **bám ranh giới chữ** trong lời chép: B-roll vào ngay khi từ khoá được nói (hoặc trước đó tối đa 0,3 s), ra ở cuối cụm. Không cắt ngang chữ.
- Mỗi cảnh **2–4 giây**; khi anh muốn nhiều cảnh hơn thì ngắn nhất **1,7 giây**, vẫn phải giữ người nói ≥ 65% thời lượng (tính tổng thời lượng B-roll ≤ 35%).
- Chưa có chữ trên hình (bản chỉ cắt + B-roll) thì không ghi được "Hình ảnh minh hoạ": **báo anh** những cảnh cần ghi để anh tự thêm trong CapCut.
- **Tiếng gốc không bao giờ bị cắt hay thay.** B-roll **tắt tiếng** (volume 0). Nhạc nền và tiếng chữ nhảy giữ nguyên.
- Chữ nhảy vẫn nằm **trên** B-roll. Kiểm tra chữ không che chỗ quan trọng của cảnh.

## Bước 4. Khung hình
Khung 1080×1920.
- Clip **dọc** (phần lớn kho): phủ full khung.
- Clip **ngang** (7 clip): **bố cục nền mờ**, hình chính ở giữa, phía trên và dưới là bản phóng to nhoè của chính nó. Không kéo giãn cho đầy khung.

## Bước 5. Bảng B-roll (gửi anh duyệt trước khi thêm)
| Mốc vào–ra | Lời đang nói | Thư mục / clip (đoạn) | Mô tả cảnh | Ghi "minh hoạ"? |
|---|---|---|---|---|
Cuối bảng: tổng số cảnh, phần trăm thời lượng còn hình người nói, và câu nào **chưa có cảnh** trong kho. **Dừng chờ anh duyệt.**

## Bước 6. Thêm vào project CapCut
Chỉ làm sau khi anh duyệt bảng.
- **Chuẩn hoá từng cảnh trước:** `python -X utf8 -I scripts/prep_broll.py <tên_ra> "<clip trong kho>" <bắt_đầu> <dài>` cắt đúng đoạn đã chọn thành mp4 dọc 1080×1920 trong `E:\agentcut-tools\broll_cut\`. **Bắt buộc**: nhiều clip kho lưu 1280×720 kèm cờ xoay (đã gặp ở #99 và #76), `pycapcut` đọc kích thước thô nên CapCut sẽ hiển thị sai nếu dùng thẳng file kho. Sau khi dựng, kiểm tra trong `draft_content.json` mọi vật liệu B-roll là 1080×1920.
- Dùng cách `dung-video-dao` đã làm với lớp phụ (`scripts/draft.py`, khối "binh luan"): thêm **một track video phụ nằm trên track video chính** bằng `pycapcut` (`add_track(TrackType.video, "b-roll", relative_index=1)`), mỗi cảnh là một `VideoSegment` lấy từ file đã chuẩn hoá ở trên với `Timerange` theo mốc ở bảng, `source_timerange` bắt đầu từ 0 và `volume=0`. Mốc ở bảng là **thời gian trên timeline đã cắt**. Track chữ tạo sau nên vẫn nằm trên cùng.
- `draft.py` chưa có sẵn bước B-roll. Cách đã dùng thành công: sao `draft.py` ra thư mục tạm, chèn khối B-roll trước dòng `# ---- rep-comment hook`, chạy bản sao (không sửa `draft.py` gốc).
- Tạo lại draft sẽ **xoá các chỉnh âm thanh đã vá tay**: sau khi dựng và `fixmeta.py`, chạy lại `qc-ban-tin/scripts/peak_fix.py`.
- Project đã có người sửa thì **không tạo lại**: sao lưu rồi sửa thẳng draft (luật an toàn của `dung-video-dao`). Xong chạy `fixmeta.py "<tên project>"`.
- CapCut giữ file media đang mở: kho chỉ **đọc**, không ghi vào `E:\broll`.
- Báo anh mở lại CapCut từ trang chủ để thấy track mới.

## Việc em không làm
- Không tải video từ mạng, không lấy hình ngoài kho.
- Không sửa, đổi tên, xoá file trong `E:\broll`.
- Không ghép cảnh minh hoạ lên câu có tranh chấp hay có người thật bị nhắc tới.
