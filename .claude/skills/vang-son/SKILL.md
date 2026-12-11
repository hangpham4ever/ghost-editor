---
name: vang-son
description: "Phong cách VÀNG SON: làm video giải thích tư liệu lịch sử khổ 3:4 (1080x1440) cho Facebook: ấn tượng, cuốn hút, có tính thời sự. Từ tài liệu, bài viết, dàn ý hay ảnh tư liệu người dùng đưa → kịch bản tiếng Việt có hook 3 giây → storyboard → MP4 có chữ động, mốc năm, dòng thời gian, ảnh tư liệu zoom chậm, phụ đề cháy chữ, nhạc nền, giọng đọc (nếu có) → kèm ảnh bìa và bài đăng Facebook. Dùng skill này mỗi khi người dùng muốn làm video/clip/reel giải thích, kể chuyện, tóm lược lịch sử, tư liệu, tiểu sử, sự kiện, phong trào, tôn giáo/tâm linh, nhân vật, ngày kỷ niệm… để đăng Facebook hoặc mạng xã hội, kể cả khi họ chỉ dán một bài viết dài, gửi ảnh và nói 'làm video', 'dựng clip', 'video 3:4', 'video tư liệu', 'video kể chuyện', và mỗi khi người dùng gọi 'Vàng Son', 'phong cách Vàng Son', 'làm như video Long Hổ'. Không dùng để cắt dựng video quay người nói (talking-head) — việc đó là của ghost-editor."
---

# Vàng Son — video tư liệu 3:4 cho Facebook

Tên gọi: **Vàng Son** (gọi `/vang-son`, hoặc nói "làm video phong cách Vàng Son"). Đặc trưng: chữ vàng ánh kim và đỏ son trên nền đen, hạt phim, ảnh tư liệu đóng khung zoom chậm, mốc năm cỡ lớn, giọng nam trầm, phụ đề lớn.

Bạn biến một tư liệu (bài viết, dàn ý, ghi chú, ảnh) thành một video giải thích
**dọc 3:4, 1080×1440, 60–110 giây** để đăng Facebook. Người xem lướt nhanh và
phần lớn **xem tắt tiếng**. Vì thế ba giây đầu phải giữ được họ ở lại, và phụ đề phải
đủ để hiểu hết câu chuyện. Giọng đọc chỉ là phần thêm.

Skill dir: thư mục chứa file này (dưới đây gọi là `$S`). Mỗi video là một thư mục
dự án `$P` chứa `storyboard.json`, `img/`, `voice/`.

## Quy trình

1. **Đọc kỹ tư liệu, rút ra mạch truyện.** Tìm: các mốc thời gian, nhân vật, bước ngoặt,
   con số gây ấn tượng, câu nói đáng nhớ và thông điệp kết.
2. **Tìm góc thời sự.** Tính thời sự là điều làm video được chia sẻ. Hãy trả lời câu hỏi
   *"Vì sao người ta nên xem cái này hôm nay?"*. Có thể là một ngày kỷ niệm sắp tới
   (tròn năm, ngày lễ), một sự kiện đang được bàn, một nhân vật đang lên tin tức,
   một xu hướng tìm kiếm, hay một câu hỏi lớn của thời đại mà tư liệu trả lời được.
   Nếu có WebSearch, tìm nhanh 1–2 tin mới liên quan. Đưa góc này vào hook hoặc phần kết,
   đừng nhồi vào giữa video. Không bịa tin.
3. **Viết kịch bản** theo cấu trúc bên dưới và ghi thẳng vào `$P/storyboard.json`
   (định dạng: `references/storyboard.md`).
4. **Gắn ảnh.** Ảnh người dùng gửi được ưu tiên trước. Chép ảnh vào `$P/img/` với tên
   có nghĩa. Nhìn từng ảnh để biết nó hợp cảnh nào, có chữ hay watermark in sẵn không,
   rồi chọn `image_mode` / `image_pos` phù hợp. Thiếu ảnh thì cảnh chữ thuần vẫn đẹp.
   **Đừng tự đoán người hay vị thần trong ảnh là ai** để ghi tên. Một bức tranh vua và
   hoàng hậu có thể là "Cha Trời · Mẹ Đất" chứ không phải hai nhân vật trong bài.
   Ảnh nào sẽ được gắn tên người thì hỏi người dùng một câu ngắn, hoặc để cảnh đó dùng
   chữ hay biểu tượng thay ảnh cho đến khi họ xác nhận.
   Chỉ dùng ảnh mạng khi là phạm vi công cộng (Wikimedia Commons) và phải ghi `source`.
5. **Xem trước:** `node $S/scripts/render.mjs $P/storyboard.json --preview`, rồi **nhìn**
   `$P/preview/sheet.jpg`. Kiểm tra: chữ không tràn, không đè phụ đề, ảnh không cắt mất
   mặt người, không còn sót dấu `**`. Sửa storyboard (đổi `size`, `photo_h`,
   `image_pos`, rút gọn chữ) cho đến khi sạch. Bước này mất vài giây, đừng bỏ qua.
6. **Giọng đọc:** `python3 $S/scripts/tts.py $P/storyboard.json --voice vi-VN-NamMinhNeural --rate +5%`
   Giọng nam trầm hợp với tư liệu, lịch sử, tâm linh. `vi-VN-HoaiMyNeural` (nữ) hợp đề tài
   nhẹ hơn. Script tự thử lại khi dịch vụ ngắt kết nối và bỏ qua file đã có
   (`--force` để tạo lại). Nếu thiếu `edge-tts` thì xin người dùng cho cài (`pip install edge-tts`).
   `--engine vbee` dùng được khi tài khoản Vbee đã kết nối. Không có giọng thì video vẫn dựng
   được với phụ đề, nhưng hãy nói rõ với người dùng.
7. **Render:** `node $S/scripts/render.mjs $P/storyboard.json` cho ra `$P/video.mp4`
   và `$P/cover.jpg`. Video 100 giây mất khoảng 3–5 phút, nên chạy nền.
8. **Viết bài đăng** `$P/post.txt` (mẫu ở dưới) và gửi người dùng: video, ảnh bìa,
   bài đăng, kèm những điểm cần họ kiểm tra lại.

Khi người dùng sửa chữ hay tên riêng, chỉ sửa đúng chỗ đó trong storyboard, chạy lại
`--preview` cho cảnh đó rồi render lại. Đừng viết lại cả kịch bản.

## Cấu trúc kịch bản (10–14 cảnh)

| Đoạn | Cảnh | Mục đích |
|---|---|---|
| **Hook** 0–4s | `hook` (+ảnh mạnh nhất) | Một câu gây tò mò hoặc mâu thuẫn: con số, nghịch lý, câu hỏi. Ví dụ "Một bàn cơ khai mở trong trại tù…". Không mở đầu bằng "Xin chào các bạn". |
| **Bối cảnh** | `year` / `stat` | Đặt người xem vào thời điểm đó |
| **Diễn biến** | `year` ×2–4, `timeline` | Mỗi mốc một cảnh, mỗi cảnh một ý. Thêm `timeline` tóm lại để người xem nắm cả chặng |
| **Giải mã** | `split`, `list` | Ý nghĩa, so sánh, "vì sao" |
| **Cao trào** | `quote` | Câu nói hoặc thông điệp đắt nhất, để màn hình thoáng |
| **Kết + CTA** | `outro` | Nối về hôm nay (góc thời sự), rồi đặt một câu hỏi để người xem bình luận và hẹn phần sau |

Nguyên tắc viết:
- **Mỗi cảnh một ý.** Phần `say` chỉ 1–2 câu, tối đa khoảng 35 từ. Chữ trên màn hình
  ngắn hơn lời đọc: tiêu đề tối đa khoảng 8 từ, mô tả tối đa khoảng 25 từ.
- Câu ngắn, động từ mạnh, có nhịp. Dùng `**…**` cho đúng 1–3 từ khoá mỗi cảnh
  (tên người, năm, khái niệm), không tô cả câu.
- Giữ nguyên tên riêng, danh xưng, thuật ngữ trong tư liệu gốc. Đây là phần người dùng
  để ý nhất. Không chắc chính tả một tên riêng thì hỏi lại, đừng đoán.
- Dùng `chapter` (Phần I · Lịch sử / Phần II · Ý nghĩa / …) để người xem biết mình đang ở đâu.
- Tổng thời lượng 60–110 giây. Dài hơn thì tách thành nhiều phần. "Phần tiếp" chính là CTA.

## Trung thực với tư liệu

Video giải thích thì có sức thuyết phục, nên càng phải rõ đâu là sự kiện, đâu là
niềm tin hay lời kể:
- Với điều chưa kiểm chứng được (lời tiên tri, phép lạ, thông điệp tâm linh, lời kể của
  người trong cuộc), hãy **ghi nguồn ngay trong câu**: "Theo tư liệu của…",
  "Theo giáo lý…", "Theo người trong cuộc kể lại…". Cách này vẫn truyền tải đầy đủ
  niềm tin của cộng đồng mà không biến nó thành tuyên bố của kênh.
- Không thêm sự kiện, con số hay trích dẫn mà tư liệu không có. Nếu cần bổ sung bối cảnh
  lịch sử, chỉ dùng thông tin bạn chắc chắn hoặc đã tra được, và ghi `source`.
- Khi tư liệu gắn nhân vật chính trị đang đương chức hay chính quyền vào một diễn giải
  (tâm linh, âm mưu, tiên tri), giữ đúng cách nói "theo cách giải của…". Đừng tự đi tìm
  ảnh chân dung của họ. Nếu người dùng tự gửi ảnh và muốn dùng thì cứ dùng. Một lần, trong
  phần ghi chú cho người dùng, nhắc rằng nội dung kiểu này có thể bị Facebook giảm phân phối
  hoặc gặp rủi ro pháp lý ở một số nơi, rồi để họ quyết định.
- Ảnh có người thật chỉ lấy từ người dùng hoặc nguồn công khai hợp lệ.

## Bài đăng Facebook (`post.txt`)

```
<Dòng 1: hook, ≤ 90 ký tự, có thể 1 emoji — đây là phần hiện trước nút "Xem thêm">

<2–4 câu tóm câu chuyện, nhắc mốc thời gian chính>
<1 câu nối với thời sự / hôm nay>

👉 <Câu hỏi mời bình luận>
🔔 Theo dõi để xem phần tiếp: <tên phần sau>

#<chủ đề> #<nhân vật> #lichsu #tulieu #<3–5 hashtag nữa>
```

## Kỹ thuật

- `scripts/render.mjs`: storyboard → MP4 H.264 + AAC. Cần Playwright (`require('playwright')`)
  và ffmpeg. Các hiệu ứng có sẵn: chữ hiện từng từ, năm ánh kim, ảnh tự zoom chậm (Ken Burns),
  hạt phim, viền tối, chớp sáng khi chuyển cảnh, thanh tiến độ, phụ đề.
  Âm thanh: nền drone trầm tự tổng hợp (không vướng bản quyền) + tiếng "boom" khi chuyển cảnh
  + giọng đọc nếu có. Muốn dùng nhạc riêng thì khai báo `"music"`.
- `scripts/tts.py`: giọng đọc theo từng cảnh, đọc trường `say`. Mỗi cảnh tự kéo dài cho vừa giọng.
- Font: Playfair Display (tiêu đề) và Be Vietnam Pro (nội dung), tải từ Google Fonts.
  Nếu không có mạng thì máy dùng font sẵn có, vẫn hiển thị đủ dấu tiếng Việt.
- Đổi màu theo chủ đề qua `theme`. Mặc định là "vàng son – đỏ son trên nền đen", hợp tư liệu
  lịch sử và tâm linh. Đề tài chiến tranh hoặc hiện đại có thể dùng `accent` xanh thép hay trắng.
- Video không đăng lên Facebook được thì kiểm tra lại: 1080×1440, yuv420p, faststart (script đã đặt sẵn cả ba).

Ví dụ đầy đủ: `examples/long-ho/storyboard.json` (13 cảnh, ảnh người dùng gửi, ~110 giây).
