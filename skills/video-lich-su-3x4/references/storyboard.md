# storyboard.json — định dạng

Một file JSON mô tả cả video. `render.mjs` đọc nó và dựng MP4 1080×1440 (3:4).

```json
{
  "title": "Tên video",
  "width": 1080, "height": 1440, "fps": 30,
  "brand": "@TenTrang",            // chữ nhỏ góc dưới phải (tuỳ chọn)
  "voice_dir": "voice",            // scene-01.mp3… do tts.py tạo (tuỳ chọn)
  "music": "nhac.mp3",             // nhạc nền riêng; bỏ trống = tự tổng hợp nền trầm; false = tắt
  "hits": true,                    // tiếng "boom" trầm khi chuyển cảnh
  "captions": true,                // phụ đề cháy chữ từ trường "say"
  "caption_words": 7,              // số từ tối đa mỗi dòng phụ đề
  "theme": {"accent": "#d9a441", "accent2": "#b3261e", "ink": "#f3ead7", "bg": "#0b0907"},
  "scenes": [ … ]
}
```

## Trường chung của mỗi cảnh

| trường | ý nghĩa |
|---|---|
| `type` | `hook` · `year` · `quote` · `list` · `split` · `stat` · `timeline` · `outro` |
| `say` | lời dẫn của cảnh. Dùng cho giọng đọc và phụ đề. 1–2 câu, ≤ 35 từ |
| `dur` | ép thời lượng (giây). Bỏ trống: theo giọng đọc + 0,6s, hoặc theo độ dài chữ |
| `chapter` | nhãn chương góc trên trái, vd `Phần I · Lịch sử` |
| `kicker` | dòng chữ hoa nhỏ màu vàng phía trên tiêu đề |
| `image` | đường dẫn ảnh (tương đối với storyboard) hoặc URL |
| `image_mode` | `bg` (mặc định: ảnh phủ nền, tối đi) · `card` (ảnh rõ trong khung, nền là chính ảnh đó làm mờ) |
| `image_pos` | CSS background-position để chọn vùng ảnh, vd `50% 20%` (né chữ/logo in sẵn) |
| `photo_h` | chiều cao khung ảnh ở chế độ card (px, mặc định 560; danh sách nên 300–360) |
| `photo_caption` | chú thích nhỏ trên ảnh card |
| `source` | dòng "Nguồn: …" nhỏ (nên có khi nêu số liệu/trích dẫn) |
| `size` | cỡ chữ tối đa cho phần chữ chính; chữ tự co cho vừa khung |

Định dạng chữ: `**chữ**` → tô vàng nhấn mạnh; `__chữ__` → gạch nền đỏ. `\n` → xuống dòng.

## Các loại cảnh

- **hook** — `title`, `sub`. Cảnh mở: tiêu đề hiện từng chữ. Dùng cả cho cảnh "giới thiệu nhân vật/hiện vật".
- **year** — `year`, `label`, `text`. Mốc năm cỡ lớn chữ vàng ánh kim.
- **stat** — `value`, `label`. Một con số gây sốc (vd `46 năm`, `3 triệu`).
- **quote** — `text`, `by`. Trích dẫn nghiêng cỡ lớn.
- **list** — `heading`, `items[]`, `step` (giây giữa các mục). 3 mục là đẹp nhất, tối đa 4.
- **timeline** — `heading`, `points[{year,text}]`. 4–6 mốc.
- **split** — `left`/`right` mỗi bên `{icon, image, image_size, image_pos, big, small}`, `vs`, `note`. So sánh/đối xứng hai vế. `icon`: `crown-king` (vương miện vua), `crown-queen` (vương miện hoàng hậu), `dragon`, `tiger`, hoặc một emoji bất kỳ. Có `image` thì icon thành huy hiệu ở góc ảnh. Không dùng chữ Hán trừ khi người dùng yêu cầu.
- **outro** — `title`, `cta`, `sub`. Kết + kêu gọi bình luận/theo dõi.

## Mẹo bố cục

- Khung an toàn: chữ chính nằm giữa y=150 và y=1110; phụ đề ở 1160–1330; dưới cùng để trống cho giao diện Facebook.
- Ảnh ngang dùng `card`, ảnh dọc/ảnh mờ chất lượng thấp dùng `bg`.
- Ảnh có chữ/logo/watermark/timestamp in sẵn: dùng `image_pos` cắt né, hoặc dùng làm `bg`.
- Ảnh ghép 2 người (diptych) → `split` với `image_size: "200% auto"` và `image_pos` `0% 25%` / `100% 25%`.
