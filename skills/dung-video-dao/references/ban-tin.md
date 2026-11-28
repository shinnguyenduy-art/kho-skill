# Dạng 1 — Bản tin

Một người nói về tuyển dụng (công ty, thưởng, lương, ký túc, xe, hồ sơ). Script: `draft.py <id>` (đọc specs/<id>.json, out/<id>.segs.json, specs/scenes.json[id]).

**Cắt sát lời (plugin cat-sat-loi):** mở thẳng vào câu hook/câu thật đầu tiên (bỏ câu trêu, "quay chưa", nói với người quay, cảm thán). Câu hỏi hook đúng chủ đề thì GIỮ. Nói dở rồi nói lại → bỏ lần dở; nói lại cả câu → bỏ cả từ nối. Bỏ vấp, à/ờ, cụm bỏ lửng, đoạn cãi/hỏi nhau lúng túng (vd "phụ cấp bao nhiêu… cứ nói 1tr4 đi" → chỉ giữ câu chốt). Hai câu cùng ý khác chữ → có thể ghép ("ký túc ở miễn phí" + "ở lâu dài"). TUYỆT ĐỐI giữ con số, lương, thưởng, quyền lợi, địa điểm, câu kêu gọi, thứ tự. Thường bỏ 20–35%.

**Chữ nhảy (plugin nhay-text), scenes.json:** mỗi màn trên đầu người nói (y≈9%, khi selfie cận mặt dồn lên 4–22%). Loại dòng: hook (trắng, Viết Hoa Đầu Từ, câu hỏi ngắn), head (VÀNG IN HOA Anton 1–3 chữ), detail (trắng nghiêng 1–5 chữ), line (vàng nghiêng: câu song song / dẫn), punch (TRẮNG IN HOA có "!"), num (VÀNG to: "Thưởng 10tr", "13-17tr / tháng"), note (vàng nhỏ cạnh người cho số trong câu hỏi). Tóm ý, không chép nguyên câu, viết "tr", giữ đúng số và tên; ~85% thời lượng có chữ; zoom 1.10 ở 2–3 dòng mạnh nhất (con số). SFX: 11091 cho chữ chính (0.45), "pác" cho chữ phụ (0.7); nhạc 1107 @0.06.

**QC (plugin QC-Ban-Tin):** nghỉ cuối câu 0,22–0,35 s, giữa câu 0,08–0,2 s; không cụt chữ; -14 LUFS; nhạc thấp hơn giọng ≥14 dB; chữ không che mặt (>12%).

**Tên project:** câu hook mở đầu (≤10 từ, bỏ từ đệm) + "-Dao". Chữ hay nghe nhầm: "lắc xe/Luxe"=Luxshare, "GoTech/Gotex/Vontech"=Goertek, "ca đông/can ông/Càn Đông"=Canon, "phố nối/đối A"=Phố Nối A, "chi thức viện"=Tri Thức Việt, "khích lệ/khách lệ"=thưởng khích lệ.
