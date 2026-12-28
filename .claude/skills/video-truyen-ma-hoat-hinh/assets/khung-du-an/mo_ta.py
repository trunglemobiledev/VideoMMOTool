# -*- coding: utf-8 -*-
"""Viết mo-ta.txt từ mo-ta.json (tieu_de, mo_ta, mo_man, an_toan, tags) + mốc chương trong timeline."""
import json
m = json.load(open("mo-ta.json", encoding="utf-8")); t = json.load(open(".build/timeline.json", encoding="utf-8"))
ch = "\n".join(f"{int(c['start']//60)}:{int(c['start']%60):02d} {c['title']}" for c in t["chapters"])
open("mo-ta.txt", "w", encoding="utf-8", newline="\n").write(f"""TIÊU ĐỀ:
{m['tieu_de']}

MÔ TẢ YOUTUBE:
{m['mo_ta']}

⏱ CHƯƠNG
0:00 {m['mo_man']}
{ch}

📌 Truyện hư cấu từ lời kể dân gian, thêm tình tiết cho hấp dẫn — không ám chỉ ai.
❤ {m['an_toan']}

🎧 Nên nghe bằng tai nghe, vào ban đêm.
👍 Nếu thấy hay, hãy bấm Thích, Đăng ký và bật chuông nghe chuyện mới.
📩 Bạn từng gặp chuyện kỳ lạ ở quê mình? Kể lại cho Bách Quỷ Dạ Hành qua email steventran9697@gmail.com hoặc để lại ở phần bình luận. Biết đâu chuyện của bạn sẽ là tập tiếp theo.

#truyenma #truyenmamientay #bachquydahanh {m['tags']} #truyenma2d #hoathinh2d
"""); print(ch); assert len(m["tieu_de"]) <= 100, len(m["tieu_de"])
