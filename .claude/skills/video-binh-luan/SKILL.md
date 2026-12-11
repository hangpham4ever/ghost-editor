---
name: video-binh-luan
description: Dựng video khổ 3:4 kể lại một cuộc hỏi đáp trong bình luận Facebook, từ một ảnh nhân vật chính và các ảnh chụp màn hình bình luận. Tựa đề chạy chữ cùng lời đọc và có tiếng bàn phím, ảnh chụp từng bình luận hiện lên, phụ đề chữ nhảy theo giọng đọc (nam/nữ theo người viết), có nhạc nền nhẹ và cảnh kết chạy chữ. Dùng khi người dùng gõ /video-binh-luan hoặc nhờ làm video "phong cách bình luận" như vậy.
---

# video-binh-luan

Phong cách video đã chốt với người dùng (video "Vì sao Sư Phụ mang họ Thiên?", 12/2026).

## Phong cách (giữ nguyên trừ khi người dùng đổi)

- **Khổ 3:4 dọc**, 1080×1440, 30 khung/giây.
- **Mở đầu:** ảnh nhân vật chính toàn màn hình, phóng to chậm. Tựa đề hiện ra **từng chữ cùng lúc với lời đọc**: đọc tới từ nào thì từ đó hiện ra. Mỗi chữ hiện ra có **tiếng gõ bàn phím**. Sau tựa là một dòng phụ (gõ ra, không đọc), rồi thẻ tên nhân vật và lời dẫn giới thiệu bối cảnh.
- **Lời dẫn đọc tên người hỏi, rồi câu hỏi của người đó**: "<Tên>. Trong một đoạn bình luận trên Facebook, có người đã hỏi như thế này:", sau đó đọc nguyên văn bình luận. Mỗi câu trả lời cũng được giới thiệu: "<Tên> trả lời:".
- **Phần bình luận:** tựa đề cùng ảnh nhân vật nhỏ nằm cố định phía trên. Ảnh chụp từng bình luận bật lên ở giữa, có nhãn vàng. Bài dài thì cuộn trong ảnh chụp và tô vàng đoạn đang đọc. Những đoạn không có trong ảnh chụp thì dựng thẻ giống khung bình luận Facebook.
- **Phụ đề phía dưới:** nhãn tên người nói, chữ nhảy ra theo giọng đọc, từ đang đọc tô vàng.
- **Giọng đọc theo giới tính:** đàn ông giọng nam (`vi-VN-NamMinhNeural`), phụ nữ giọng nữ (`vi-VN-HoaiMyNeural`). Người dẫn mặc định giọng nữ. Nếu không chắc người viết là nam hay nữ thì **hỏi người dùng**.
- **Nhạc nền:** tự tổng hợp (không lo bản quyền), nhẹ nhàng, trầm lặng, tự nhỏ lại khi có giọng đọc.
- **Kết:** câu chốt chạy chữ cùng lời dẫn đọc, có tiếng bàn phím, kèm chữ ký tác giả, rồi màn hình tối dần.
- Màu: nền tối mờ từ chính ảnh nhân vật, chữ kem `#FAF3E4`, nhấn vàng `#ECC46E`. Font Be Vietnam Pro, phần kết dùng Noto Serif.

## Cách làm

1. **Thu thập:** ảnh nhân vật chính, các ảnh chụp bình luận và phần chữ đầy đủ của bài dài (người dùng thường dán vào tin nhắn). Hỏi giới tính từng người viết nếu chưa rõ.
2. **Viết `config.json`** cho video mới, theo mẫu `examples/config.example.json`. Đặt file này cạnh các ảnh (đường dẫn trong config tính từ thư mục chứa nó).
   - `photo_focus_x`: vị trí ngang của nhân vật trong ảnh (0–1). `portrait_box`: vùng cắt khuôn mặt cho ảnh nhỏ phía trên.
   - Thẻ `crop`: `box` = [x0, y0, x1, y1] theo pixel ảnh gốc. Mở ảnh xem kích thước rồi ước toạ độ; chạy bản mẫu để kiểm tra.
   - Thẻ `scroll`: dùng chung một ảnh chụp dài; `highlight` = [y0, y1] của đoạn đang đọc, theo toạ độ ảnh gốc.
   - Thẻ `typeset`: tự dựng thẻ cho đoạn không có trong ảnh chụp. Chữ trên thẻ lấy từ `text` của đoạn, hoặc từ `text` trong thẻ nếu có.
   - `title_lines` và `outro_lines` phải có **cùng số từ** với `title_read` và `outro_read`, để chữ khớp lời đọc.
   - Lời đọc được phép sửa chính tả cho dễ nghe (ví dụ "rỏ rỏ" thành "rõ"); ảnh chụp thì giữ nguyên.
3. **Gửi khung hình mẫu để người dùng duyệt trước**, chưa xuất cả video:
   `bash .claude/skills/video-binh-luan/scripts/build.sh CONFIG WORKDIR OUT.mp4 stills 2 12 36 90 150 <gần cuối>`
   Ảnh mẫu nằm trong `WORKDIR/stills/`. Xem lại rồi gửi kèm một đoạn giọng đọc mẫu (ghép từ `WORKDIR/audio/*.mp3`).
4. **Xuất video:** chạy lại lệnh trên, bỏ phần `stills ...`. Lệnh dựng song song trên mọi nhân CPU; video khoảng 4 phút mất vài phút.
5. Kiểm tra vài khung hình trong file MP4 cuối, rồi gửi cho người dùng. Âm thanh không tự nghe được thì nói rõ.

## Ghi chú kỹ thuật

- Giọng đọc dùng edge-tts (giọng tiếng Việt của Microsoft); `build.sh` tự cài nếu thiếu. Trong môi trường cloud có proxy, script tự trỏ chứng chỉ về `/root/.ccr/ca-bundle.crt`. Vbee (`api.vbee.vn`) đã từng báo lỗi xác thực, nên không dựa vào nó.
- Giọng đọc được lưu lại theo nội dung chữ: chỉ đoạn nào đổi chữ hoặc đổi giọng mới phải tạo lại.
- Font được tải từ Google Fonts vào `fonts/` khi thiếu.
- **Quyền riêng tư:** ảnh chụp bình luận có tên và ảnh thật của người khác. Kho GitHub này đang để công khai, nên không commit ảnh gốc, video hay config có tên thật lên kho nếu người dùng chưa đồng ý; để chúng trong scratchpad hoặc gửi trực tiếp cho người dùng.
