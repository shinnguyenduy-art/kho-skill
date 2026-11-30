---
name: {ten-skill}
description: Viết content cho {dạng video} kênh {tên kênh} ({nền tảng}) từ {đầu vào, vd một video thực tế}. Output gồm {các phần của bài anh đã duyệt}. Dùng khi anh Duy {gửi gì} và nhờ "{câu anh hay nói 1}", "{câu 2}", "{câu 3}" cho {kênh}. {Phạm vi: chỉ viết chữ, không dựng video / có dựng}.
---

# {Tên dễ đọc}

Chốt ngày {dd/mm/yyyy}, từ {video kênh mình} và {n} video tham khảo {kênh tham khảo}.

## Quy tắc cứng
1. **{Phạm vi}**: {chỉ viết chữ hay dựng, theo câu anh chốt}.
2. **Không bịa.** Mọi câu trích, mọi kết luận phải có trong lời video. Chưa chép được lời thì dừng lại hỏi, không đoán.
3. **{Bảo vệ người thật / điều cấm của kênh}**: {từ câu 4 của công thức}.
4. **Giọng kênh**: {được làm gì, cấm làm gì}.
5. {Mỗi dòng trong sổ sửa: một quy tắc, ghi gần nguyên văn kèm ngày}
6. Xưng "em", gọi "anh". Viết tiếng Việt có dấu, câu ngắn.

## Quy trình
1. **Đo video**: `ffprobe` lấy thời lượng và kích thước; ảnh ghép 1 khung/giây để xem bối cảnh, số cảnh, chữ có sẵn.
2. **Chép lời**: `python -I scripts/transcribe.py <video> -o loi.txt`. Sửa lỗi nghe nhầm theo ngữ cảnh, ghi rõ chỗ sửa hoặc chỗ còn đoán.
3. {Các bước theo đúng thứ tự đã làm ra bài thử}
4. **Viết 3 phương án hook**, đề xuất 1.
5. **Gửi bản đầy đủ** theo `template.md`.

## {Phần 1 của công thức, vd Hook ({giây})}
- **Công thức:** {…}
- {Chi tiết: chữ, hình, âm}
- Ví dụ đã duyệt: {…}

## {Phần 2, vd Thân / Bảng mốc}
- {…}

## {Phần 3, vd Cú chốt}
- {…}

## {Caption / lời đăng}
{Các phần theo thứ tự, hashtag cố định}

## Định dạng giao
- **Mặc định**: viết thẳng trong chat theo `template.md`.
- **Anh cần file đọc**: slide bằng Artifact type Slides. Font {…}, màu {…}.
- **Anh cần file Word**: chỉ làm khi anh nói rõ "Word" hoặc "docx". Mẫu điền tay: `{Mau_....docx}` trong thư mục skill.

## Tham khảo: công thức học từ {kênh tham khảo}
- Dùng được: {…}
- **Không** dùng: {…}
