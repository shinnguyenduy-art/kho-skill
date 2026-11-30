---
name: doc-so-lieu-kenh
description: Đọc số liệu công khai của một video và kênh TikTok (view từ lưới trang cá nhân, like, chia sẻ, lưu, bình luận), tính tỷ lệ chia sẻ/view, so với mức giữa của cả kênh và xếp video "win". Chỉ đọc, không đăng nhập thay anh; đọc bình luận chỉ khi anh đã đăng nhập sẵn trong khung trình duyệt. Skill lẻ. Dùng khi anh Duy gửi link video hoặc kênh và nói "đọc số liệu", "video này win chưa", "xem kênh này video nào chạy tốt", hoặc là bước 1 của viet-kich-ban-tu-video-mau.
---

# Đọc số liệu kênh và video

Một việc: biết **video nào thật sự win** bằng số công khai, không đoán. Skill lẻ; trong bộ `viet-kich-ban-tu-video-mau` nó làm bước 1.

## Luật
- **Chỉ đọc số công khai.** Không đăng nhập thay anh, không nhập mật khẩu.
- **Bình luận:** chỉ đọc khi anh **đã đăng nhập sẵn** trong khung trình duyệt của em và mở đúng trang đó. Chưa đăng nhập thì ghi "chưa đọc bình luận". Gom theo chủ đề, **không lưu tên người, không trích dẫn cá nhân**.
- Trang cá nhân có thể ghi **số điện thoại liên hệ** của chủ kênh: **không chép, không lưu, không dùng**.
- Nền tảng chặn đọc tự động hoặc đòi đăng nhập: **báo anh**, không vượt qua.
- **Ghi ngày đọc** vào mọi báo cáo (số liệu đổi theo thời gian). Em **không tải video** từ nền tảng; video để phân tích anh tải và gửi đường dẫn file.

## Cách đọc (đã chạy thành công với @kenh-mau, 30/11/2026)
1. `navigate` tới link anh gửi (link rút gọn tự chuyển sang trang đầy đủ). Chờ vài giây rồi `read_page`: lấy tên video, ngày, vị trí gắn, **like, bình luận, lưu, chia sẻ**, thời lượng.
2. `navigate` tới trang cá nhân `https://www.tiktok.com/@<tên>`. **View từng video** hiện ở lưới, đọc bằng `javascript_tool`:
```js
(() => { const out=[]; document.querySelectorAll('a[href*="/video/"]').forEach(a=>{
  const id=(a.href.match(/video\/(\d+)/)||[])[1];
  const t=a.closest('[data-e2e="user-post-item"]')||a.parentElement.parentElement;
  const views=(t.querySelector('[data-e2e="video-views"]')||{}).innerText;
  out.push([id, views, (a.getAttribute('aria-label')||'').slice(0,70)].join(' | ')); });
  return out.join('\n'); })()
```
Số có hậu tố K, M: đổi sang số. Lưới chỉ tải vài chục video đầu; nói rõ đã đọc bao nhiêu video.
3. Số theo dõi, tổng like của kênh lấy ở phần đầu trang cá nhân.

## Tính và xếp hạng
- **Tỷ lệ so với view:** like, chia sẻ, lưu, bình luận chia cho view.
- **Mức giữa của kênh** (trung vị view của các video đọc được) và **bội số** của video đó so với mức giữa.
- **Ngưỡng "win" tạm (anh chỉnh):** view ≥ 10 lần mức giữa của kênh **và** chia sẻ/view ≥ 0,3%. Ngoài ra anh còn chấm "content chất" (bảng bên dưới). Một video win không chứng minh công thức: cần ≥ 3 video win để gọi là công thức.
- **Content chất (em chấm, mỗi ô 0–2, ghi lý do, anh sửa nếu lệch):** hook giữ mắt 3 giây; có thông tin hoặc giá trị cụ thể; có câu chuyện hay cảm xúc; nhịp gọn; có lý do để chia sẻ.
- **So cặp cùng chủ đề:** tìm video cùng chủ đề nhưng ít view (ví dụ cùng nói về quần) để chỉ ra cách kể mới tạo khác biệt.

## Báo cáo gửi anh
Bảng: video – ngày – view – like – chia sẻ – lưu – bình luận – tỷ lệ chia sẻ/view – bội số so với mức giữa – điểm content chất. Kèm: ngày đọc, số video đã đọc trên lưới, các mục **chưa đọc được** (bình luận, giữ chân, view nếu trang không hiện) và lý do. Dừng chờ anh xác nhận video nào tính là win.

## Giới hạn nói thật
- Số view công khai là số tại thời điểm đọc; **giữ chân và tỷ lệ xem hết chỉ chủ kênh có**.
- Chỉ đọc được phần trang tải cho khách; tên thẻ HTML của nền tảng có thể đổi, khi đó cần chỉnh lại đoạn JS.
- Một video lên nhờ đề xuất khác với video lên nhờ lượng người theo dõi: kênh ít người theo dõi mà view cao thì ghi rõ.
