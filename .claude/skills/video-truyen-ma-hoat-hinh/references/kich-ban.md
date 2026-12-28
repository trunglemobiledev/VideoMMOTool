# Viết kịch bản truyện ma

## 1. Chọn "cái sợ" và thời lượng

| Thời lượng | Ký tự lời đọc (≈15,5 ký tự/s) | Số lời kể | Công thức |
|---|---|---|---|
| 10 phút | ~9.300 – 9.900 | 3-4 lời kể | cảnh sốc + chào kênh 15 s → luật + lời khai 20 s → dựng truyện 2,5 phút → 3 lời kể × 1,8-2,2 phút → lật mặt 1,8 phút → kết 40 s → cảm ơn + kêu gọi gửi truyện 25-30 s |
| 15 phút | ~14.000 – 14.800 | 4 lời kể | cảnh sốc + chào kênh 15 s → luật + lời khai 20 s → dựng 3,5 phút → 4 lời kể × 2-2,5 phút → lật mặt 2,2 phút → kết 1 phút → cảm ơn + kêu gọi gửi truyện 25-30 s |
| 24 phút | ~22.200 – 23.200 | 4-5 lời kể | cảnh sốc + chào kênh 15 s → luật + lời khai 20 s → dựng 4 phút → 4 lời kể × 3,8-4,3 phút → chương cuối lật mặt 6-7 phút → kết 2 phút → cảm ơn + kêu gọi gửi truyện 25-30 s |

Luôn tính ký tự **trước khi** sinh giọng (gồm cả dấu câu, khoảng trắng) rồi đo lại sau khi có
`timeline.json`; lệch quá ±8% thì cắt/thêm đoạn.

## 2. Khung 8 nhịp (nhịp 0 + 7 nhịp, áp cho mọi thời lượng)

0. **Cảnh sốc (0-10 s, đoạn đầu tiên trong `segments`, ≤ 150 ký tự):** 1-2 câu ngắn, ngôi "tôi",
   chép khoảnh khắc đáng sợ nhất ở nhịp 4 hoặc một lời kể, **dừng trước lời giải thích**. Pause 0,8 s.
   - Được: *"Đêm đó, cái xác ngồi dậy. Nó đi ngang qua cả nhà, rồi đặt tay lên đầu tôi."*
   - Không: chào kênh, *"Hôm nay…"*, luật dân gian, câu hỏi chung chung, hoặc lộ hung thủ.
   Ngay sau đó là **câu chào kênh** (đoạn thứ hai, mẫu trong `assets/brand.json`), pause 0,9 s:
   `"Bách Quỷ Dạ Hành. Hôm nay, chúng tôi kể bạn nghe chuyện [Tên truyện]."`
   Khối tiêu đề tự hiện đúng lúc này; watermark có suốt video.

1. **Luật dân gian + lời khai (tối đa ~20 s, ≤ 300 ký tự):** 1-2 câu tục lệ có vẻ thật, một câu lời
   khai cá nhân (*"Năm tôi mười hai tuổi, ông nội tôi mất."*), rồi `{"chapter": ...}` đầu tiên
   **trước giây 40**. Các luật khác rải vào thân truyện, đúng lúc nhân vật phạm phải.
2. **Bối cảnh — người, vật, món nợ (~4 – 18%):** giới thiệu người sắp chết, một **đồ vật chứng**
   (mèo đen Mun, hũ rượu thuốc, khăn len đỏ, bọc thư, chiếc xích đu…), một **xung đột lợi ích**
   (đất đai, nợ nần, bỏ mặc cha mẹ, tranh giành của thừa kế…). Nếu là bối cảnh lịch sử (Đồng Tháp
   1973, Cần Giuộc những năm sau 1975…), chỉ cần 1-3 câu tả thời cuộc gắn với nghề nghiệp/thu
   nhập của nhân vật, không giảng lịch sử.
3. **Biến cố (~18 – 22%):** cái chết bất thường (môi tím, móng tay tím, mùi lạ…), đám tang/canh
   xác, lời dặn của thầy cúng/người lớn. Cài **lời tiên tri** sẽ ứng nghiệm ở nhịp 4 ("Mèo đen mà
   nhảy qua xác thì không ai cứu được").
4. **Vỡ òa (~22 – 28%):** đêm canh xác, con mèo nhảy qua xác, cái xác ngồi dậy. Miêu tả chậm,
   cận cảnh, từng bước một: bàn tay giật, ngón trỏ duỗi, vải trắng trượt, thân ngồi dậy như có
   sợi dây vô hình kéo lên. Kết thúc nhịp bằng tiếng hét của người kể chuyện.
5. **Các lời kể (28 – 78%):** mỗi chương mở bằng 2-4 câu giới thiệu nhân chứng (tên, tuổi, nghề,
   nơi ở, chỗ ngồi/ly trà/ánh mắt) rồi để nhân chứng kể. Mỗi lời kể phải có:
   - **thông tin mới** không trùng người trước;
   - **một chi tiết giác quan lạ** (mùi trên hơi thở, bàn tay xác đặt lên má, dấu móng mèo, vết
     sẹo, tiếng chân trần lẹp xẹp trên gạch);
   - **một mâu thuẫn/che giấu** làm người đọc nghi ngờ;
   - kết bằng một câu làm tăng độ căng ("Tới đây thì tôi không dám chắc nữa…").
   Các lời kể xếp theo **thứ tự độ căng tăng**: người ngoài → người trong nhà → người có tội →
   người biết hết.
6. **Lật mặt (~78 – 92%):** chương cuối (thường người mẹ/người bà) kể lại đêm đó từ góc nhìn khác
   hẳn, tiết lộ **người sống mới là hung thủ**, còn **hồn ma chỉ là thế lực thi hành luật trời/
   dạy con**. Lời giải thích phải thỏa mãn mọi chi tiết rải trước đó (mùi thuốc độc, thằng Út hăng
   hái nhốt mèo, cái xác né người rồi xoa đầu trẻ). Đừng để ác nhân là ma vô cớ.
7. **Kết, CTA, cảm ơn & kêu gọi đóng góp (~92 – 100%):** giọng kể chính tổng kết 5 lời kể, trả
   lại hình ảnh bình yên đời thường (mảnh vườn còn nguyên, cây me sai trái, bà nội nuôi con mèo
   đen mới), hỏi khán giả một câu đạo đức không có đáp án đúng: *"Nếu bạn là…, bạn sẽ làm gì?
   [3 lựa chọn]? Để lại câu trả lời ở phần bình luận nhé."* **Rồi đọc tiếp lời cảm ơn + kêu gọi
   đóng góp** (cùng giọng narrator, không đổi giọng):
   - `"Cảm ơn bạn đã nghe hết chuyện [Tên truyện]."`
   - `"Nếu bạn từng gặp chuyện kỳ lạ ở quê mình, hoặc có video, câu chuyện muốn gửi, hãy kể lại
     cho Bách Quỷ Dạ Hành qua email steventran9697@gmail.com, hoặc để lại ở phần bình luận. Biết
     đâu chuyện của bạn sẽ là tập tiếp theo."`
   Lời kêu gọi gửi truyện/video phải rõ cả 2 kênh nhận (email + bình luận), có tên kênh; nếu
   người dùng đổi email thì sửa trong `assets/brand.json` trước khi viết script.

## 2b. Bốn kiểu kể (đổi kiểu mỗi tập, ghi `"kieu_ke"` vào `script.json`)

Khung nhịp ở mục 2 giữ nguyên phần mở, biến cố, lật mặt, kết. Chỉ **nhịp 5** đổi theo kiểu:

| `kieu_ke` | Nhịp 5 (28-78%) | Hợp với |
|---|---|---|
| `4-loi-ke` | 4 nhân chứng, mỗi người một mảnh, căng dần (cách viết ở nhịp 5 phía trên) | chuyện cả xóm biết, có tin đồn |
| `mot-mach` | "Tôi" sống qua 3-4 đêm liên tiếp, mỗi đêm nặng hơn một bậc; không phỏng vấn ai | phòng trọ, xe đêm, ca trực, đi lạc |
| `dieu-tra` | Lần theo **một đồ vật** qua 4 nơi; mỗi nơi lật một mặt của nó và làm sai lời kể trước | áo cưới, điện thoại, gia phả, máy may |
| `hoi-dap` | Một đêm, hai người đối chất: người hỏi biết một nửa, người trả lời giấu một nửa | má và con, ngoại và cháu |

- Không làm hai tập liền cùng kiểu; `kiem_tra_kich_ban.py` sẽ cảnh báo.
- Đổi kiểu phải đổi cả cách chia chương: `mot-mach` đặt chương theo đêm, `dieu-tra` theo nơi chốn.
  Đừng chỉ đổi nhãn rồi vẫn viết "Lời kể ông A, Lời kể bà B".
- Hai tập liền cũng không dùng chung mô-típ, nghề nhân vật, hay cách lật mặt.
- Tập nhiều kỳ: mỗi tập phải hiểu được khi xem riêng; không đặt "Tập N" ở đầu tiêu đề.

## 3. Giọng kể & văn phong

- Ngôi thứ nhất "tôi" — người kể chuyện về sau đã đi hỏi lại từng người (15 năm sau, 20 năm sau…).
- Đậm chất Nam Bộ: **má, nội, ổng, bả, tui, tụi nó, vô, ra, nghen, nhen, lận, hốt, dượng/chú,
  thầy cúng, bộ ván, hũ rượu, dỡ nhà, đình làng**… Dùng vừa tay, không chêm tiếng Anh.
- Câu ngắn, 1 ý/câu. Xen câu 2-5 chữ để dọa: "Không có ai." "Ổng đứng dậy." "Tôi hét lên."
  Câu dài chỉ dùng cho lời kể nhân chứng hoặc lúc giải thích cảm xúc.
- Lời thoại đặt trong **ngoặc kép** (`"..."`), tách đoạn riêng; lời kể không ngoặc kép.
- Con số viết bằng **chữ** cho Piper đọc chuẩn: `mười hai tuổi`, `một nghìn chín trăm bảy mươi
  ba`, `gần một tỷ`, `bốn giờ sáng`, `năm giờ`. Tên chữ viết tắt/ngoại lai viết phiên âm: "em
  Bin", "ông Bảy", "Cần Giuộc, Long An".
- Hạn chế ký hiệu lạ: không emoji, `-->`, `...`, `%` trong lời đọc; không viết tắt kiểu `VTV, TP.HCM`.
  Từ nhấn để TTS đọc rõ: "giờ Hợi", "lẹp xẹp".
- Một chi tiết đắt dùng lại nhiều lần: chung rượu thuốc (mở, giữa, lật mặt); con mèo Mun (mở,
  biến cố, kết); hai mẫu vườn (xung đột, lật mặt, kết); câu "Tao biết liền".

## 4. Đối tượng & cách nói trong từng chương

- **Chương narrator:** dẫn chuyện + giới thiệu nhân chứng + hỏi/chen câu ngắn khi cần + kết.
- **Chương nhân chứng nữ trung niên (cô Tư):** đổi hẳn sang giọng nữ, kể hồi tưởng, câu cảm xúc
  nhiều ("cô không la được", "cô gom năm đứa lại, ôm hết vô lòng"). Có thể có câu hỏi của người
  kể xen vào bằng giọng nam 1-2 lần nếu muốn nhịp đối đáp.
- **Chương lật mặt (bà nội):** giọng nữ già, câu ngắn, nói trống không, nhiều từ địa phương
  ("Tao. Sáng bữa ông mày mất, tao là người lay ổng dậy."). Người kể **hỏi** bằng giọng nam, bà
  **trả lời** bằng giọng nữ; luân phiên như phỏng vấn.
- **Nhân vật ác (chú Út):** vẫn để giọng nam kể chính đọc, nhưng câu ngắn, ngập ngừng, tự thú
  ("Con đừng hỏi chú làm sao một đứa con có thể nghĩ như vậy, chú cũng không biết.").

## 5. Định dạng `script.json` cho `scripts/piper_timeline.py`

```json
{
  "title": "Dấu tay trên ngực",
  "youtube_title": "Hai người trong xóm chết, sáng ra trên ngực tôi cũng in bàn tay đen",
  "kieu_ke": "4-loi-ke",
  "voices": {
    "narrator": {"voice": "ngocngan3701", "length_scale": 0.98},
    "co_tu": {"voice": "mytam2", "length_scale": 1.11},
    "ba_noi": {"voice": "vietthao3886", "length_scale": 1.39},
    "ong_an": {"voice": "ngocngan3701", "length_scale": 1.09}
  },
  "sentence_silence": 0.32,
  "paragraph_silence": 0.55,
  "segments": [
    {"speaker": "narrator", "text": "Sáng đó tôi cởi áo ra. Trên ngực tôi, năm dấu ngón tay đen còn lạnh ngắt.", "pause": 0.8},
    {"speaker": "narrator", "text": "Bách Quỷ Dạ Hành. Hôm nay, chúng tôi kể bạn nghe chuyện Dấu tay trên ngực.", "pause": 0.9},
    {"speaker": "narrator", "text": "Luật dân gian một hai câu, rồi lời khai cá nhân...", "pause": 0.9},
    {"chapter": "Lời kể ông Ẩn"},
    {"speaker": "narrator", "text": "Ông Ẩn năm nay chín mươi ba tuổi..."},
    {"speaker": "narrator", "text": "Tôi làm thầy cúng năm chục năm...", "pause": 0.6},
    {"chapter": "Lời kể cô Tư"},
    {"speaker": "co_tu", "text": "Lúc con la, cô đang ở trong buồng sau..."},
    {"speaker": "narrator", "text": "Mình muốn hỏi bạn, nếu bạn là bà nội, bạn sẽ làm gì? Để lại câu trả lời ở phần bình luận nhé."},
    {"speaker": "narrator", "text": "Cảm ơn bạn đã nghe hết chuyện. Nếu bạn từng gặp chuyện kỳ lạ ở quê mình, hoặc có video, câu chuyện muốn gửi, hãy kể lại cho Bách Quỷ Dạ Hành qua email steventran9697@gmail.com, hoặc để lại ở phần bình luận. Biết đâu chuyện của bạn sẽ là tập tiếp theo."}
  ]
}
```

- `{"chapter": "..."}` không đọc lên, chỉ ghi mốc thời gian vào `timeline.json` (dùng đặt gong,
  chèn chữ chương, chia mô tả video).
- `"pause"` sau một đoạn là khoảng lặng sau đoạn đó (mặc định `paragraph_silence`).
- `"label": "Tên nhân vật"` (tuỳ chọn) để `lam_phu_de.py` hiện nhãn vàng `| Tên` phía trên và bọc
  lời thoại trong ngoặc kép (đặt `"quotes": false` nếu không muốn ngoặc kép). Nhãn không ảnh hưởng
  giọng đọc — dùng giọng `speaker` như bình thường.
- Muốn một đoạn do nhiều giọng đọc xen kẽ (hỏi–đáp) thì tách thành nhiều đoạn `speaker` liên tiếp.
- Câu thoại trong ngoặc kép viết liền trong `text` của cùng speaker; phụ đề sẽ tự tách nhãn nếu
  cả đoạn biết người nói.

## 6. Tiêu đề, mô tả, chapter

- **Tựa ngắn 2-3 chữ** đặt trước, dùng cho bìa và câu chào (`references/tua-thumbnail.md`).
- **Tiêu đề (≤ 75 ký tự, ghi vào `youtube_title`):** `[người thân/nghề của tôi] + [con số hoặc thói
  quen] + [điều không thể]`. Chốt **trước khi viết kịch bản**, vì nó quyết định cảnh sốc và thumbnail.
  - Được: *"Ba tôi đóng hòm hai mươi năm, có một cái không ai đặt"*, *"Phòng trọ rẻ nhất Cần Thơ, đêm
    nào cũng có người nằm cạnh tôi"*.
  - Chưa được: *"Tiếng võng đưa trong căn nhà không còn ai | Truyện ma gia đình miền Tây | Hoạt hình
    2D"* (không có người kể, đuôi từ khóa chiếm chỗ).
  - Căn cứ: 8/10 video nhiều lượt xem nhất của kênh mẫu kể ở ngôi "tôi" (đọc ngày 25/12/2026).
- **Mô tả:** 3-4 đoạn ngắn: (1) luật/lời đồn mở màn, (2) biến cố cá nhân + lời hẹn nhiều lời kể,
  (3) liệt kê linh hồn của truyện (nhân vật, đồ vật, chủ đề) bằng gạch đầu dòng; sau đó là
  `⏱ CHƯƠNG` kèm mốc thời gian thật từ `timeline.json`, **1 dòng miễn trừ hư cấu thật ngắn đặt
  nhỏ cuối mô tả** (*"📌 Truyện hư cấu từ lời kể dân gian, thêm tình tiết cho hấp dẫn — không ám
  chỉ ai."* — không viết đoạn pháp lý dài dòng), dòng "🎧 Nên nghe bằng tai nghe, vào ban đêm.",
  câu kêu gọi đăng ký / gửi truyện-video.
- **Thumbnail:** `scripts/lam_thumbnail.py`; tối đa **4 chữ, 2 dòng**, một vật chứng hoặc một gương mặt
  chiếm nửa khung còn lại, sáng rõ. Không dòng phụ, không địa danh, không sương phủ vật chính. Chữ
  thumbnail là **tựa ngắn 2-3 chữ**, không chép câu tiêu đề dài (`CÁI HÒM DƯ`).

## 7. Viết sẵn "đoạn short" ngay trong kịch bản

Mỗi video dài được cắt 2 short (`references/short-video.md`). Khi viết kịch bản, cố ý chừa **1 đoạn
30-45 s (short A) và 1 đoạn khác 19-24 s (short B) tự đứng được** ở nhịp 4 (vỡ òa) hoặc trong một lời kể:
- câu đầu đoạn đủ ngữ cảnh mà không cần nghe trước (*"Đêm đó, đúng giờ Tý, từ bụi chuối sau vườn
  vang lên một tiếng gà gáy."*), không mở bằng "Rồi…/Nhưng…";
- trong đoạn có **1 câu đinh ≤ 12 chữ** làm móc (*"Và ông tôi đã đứng dậy."*);
- kết đoạn bằng câu lửng gây tò mò, **chưa** lộ hung thủ/đáp án (đáp án để dành cho chương lật mặt);
- đánh dấu 1-2 cue hiệu ứng mạnh trong `cues.json` ở đoạn này (giúp `lam_short.py --goi-y` chấm đúng).
Ghi luôn **câu hỏi móc mở đầu short** (1 câu hỏi nghịch lý ≤ 16 chữ, vd *"Chở sáu người qua sông,
vì sao cập bến lại thành bảy?"*), bản rút gọn in hoa 2 dòng, và câu hỏi lửng cho thẻ cuối vào `mo-ta.txt`.

## 8. Checklist trước khi sinh giọng

- [ ] **Đoạn 1 là cảnh sốc** ≤ 150 ký tự, chưa giải thích; đoạn 2 mới là câu chào kênh.
- [ ] Luật + lời khai ≤ 300 ký tự; chương đầu tiên bắt đầu trước giây 40.
- [ ] `youtube_title` ngôi "tôi", ≤ 75 ký tự; chữ thumbnail ≤ 4 chữ đã chốt.
- [ ] `kieu_ke` khác tập trước, và cách chia chương thật sự theo kiểu đó.
- [ ] Có ít nhất 3 đồ vật chứng xuyên suốt; tất cả đều được nhắc lại ở chương lật mặt.
- [ ] Mỗi lời kể tiết lộ ≥ 1 thông tin mới; không lời kể nào kể lại y nguyên lời trước.
- [ ] Chương lật mặt giải thích được: mùi lạ, hành vi cái xác, động cơ hung thủ, lý do "hồn ma"
      không hại người vô tội.
- [ ] Kết có câu hỏi CTA 3 lựa chọn, giọng narrator.
- [ ] Sau CTA có lời **cảm ơn + kêu gọi gửi truyện/video** (nhắc tên kênh, email
      `steventran9697@gmail.com` và phần bình luận), cùng giọng narrator.
- [ ] Watermark kế hoạch là `BÁCH QUỶ DẠ HÀNH`; có `titles.ass` với kicker `BÁCH QUỶ DẠ HÀNH` +
      tên truyện + địa danh.
- [ ] Đủ ký tự theo thời lượng; số viết bằng chữ; tên nhân vật/speaker khớp `voices`.
- [ ] Có 1 đoạn 30-45 s và 1 đoạn khác 19-24 s tự đứng được, có câu đinh, kết lửng, đều nằm
      **trước** chương lật mặt — để cắt short A và short B.
- [ ] Có miễn trừ hư cấu **ngắn 1 dòng, đặt nhỏ cuối mô tả**, nêu rõ truyện hư cấu từ lời kể dân
      gian và thêm tình tiết cho hấp dẫn; không dùng tên người thật/tổ chức có thật theo cách bôi nhọ.
