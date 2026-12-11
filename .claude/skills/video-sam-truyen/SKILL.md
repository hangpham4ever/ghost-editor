---
name: video-sam-truyen
description: Dựng lại video đọc sấm/thơ tiên tri thành video phong cách mới (khung 3:4 Facebook, nền giấy cổ, trống đồng và bản đồ Việt Nam mờ, các nhà tiên tri hiện khi đọc sấm của mình, nhân vật chính hiện khi câu sấm nhắc tới, chữ cuộn từ dưới lên). Giữ nguyên giọng đọc và nhạc gốc. Dùng khi người dùng gõ /video-sam-truyen hoặc gửi link video sấm/thơ kèm hình nhân vật và muốn làm video "như lần trước".
---

# /video-sam-truyen

Tạo video mới từ một video đọc sấm/thơ: lấy giọng đọc và nhạc gốc, sửa lời theo chữ hiện trên màn hình, dựng hình mới bằng Python (PIL) rồi ghép bằng ffmpeg. Bản mẫu đầu tiên: "SẤM CƠ VỀ MINH VƯƠNG" (Ngài Ngô Tuấn Kiệt).

Mã dựng nằm trong `scripts/` của skill này:
- `core.py`: phông chữ, nền giấy cổ, con dấu, hiệu ứng chữ, đọc ảnh.
- `render.py`: toàn bộ cảnh (mở đầu và phần thân), chạy `still` hoặc `run`.
- `timeline_example.py`: kịch bản mẫu (cấu hình + từng câu sấm + thời điểm). Chép thành `timeline.py` rồi sửa.
- `vn50.json`: đường viền bản đồ Việt Nam (Natural Earth), có thêm Hoàng Sa, Trường Sa.

## Những điều người dùng đã chốt (giữ nguyên trừ khi họ đổi)

- Khung **3:4 dọc, 1080×1440**, 25 fps, cho Facebook.
- **Phong cách "Cổ Thư Sấm Ký"**: nền giấy cổ, viền đỏ đôi, chữ viết tay Dancing Script, từ khóa VIẾT HOA tô đỏ.
- **Phần mở đầu**: nền nâu đỏ tối. **Các nhà tiên tri hiện cùng lúc trên một nền chung, phía sau nhân vật chính** (4 vị ở bốn góc + 1 vị mờ lớn ở giữa), không thay hình từng vị. Có trống đồng Đông Sơn vàng xoay, tia sáng, bản đồ Việt Nam mờ và bụi vàng. Hình tròn nhân vật chính nảy ra ở giữa, tựa đề chữ vàng viền đỏ rơi xuống và đập mạnh, dải lụa tên, dấu đỏ.
- **Nhân vật chính chỉ dùng MỘT ảnh duy nhất** suốt video (`hero.jpg`), không đổi qua lại.
- **Tên nhân vật chính chỉ dùng một kiểu**: dải lụa đỏ chữ vàng, to nhỏ theo vòng tròn, không đè lên chữ sấm.
- **Phần thân**: đọc sấm của vị nào thì vị đó hiện lớn trong khung vòm, nhân vật chính là vòng tròn nhỏ ở góc. Khi câu sấm nhắc tới nhân vật chính (cờ `True` trong timeline) thì hai hình đổi chỗ có chuyển động, nhân vật chính phóng to ra giữa kèm dấu đỏ. Trống đồng xoay mờ và bản đồ Việt Nam ẩn phía sau. Mỗi khi chuyển sang vị khác, khung hình lóe sáng.
- **Chữ sấm cuộn từ dưới lên** liên tục, câu đang đọc nằm khoảng giữa vùng chữ, mờ dần ở mép trên và mép dưới.
- **Hình đặc biệt người dùng gửi cho một đoạn (ví dụ bảng chữ Hán) thì giữ nguyên**, không vẽ lại: dùng `CFG['grid']`.
- Quy trình duyệt: **gửi khung hình tĩnh trước → khi người dùng ưng thì làm video thử 10 giây đầu → rồi mới dựng toàn bộ**.

## Quy trình

Thư mục làm việc `WK` nằm trong scratchpad, gồm `fonts/`, `assets/`, `timeline.py`, `out/`. Mọi lệnh render đều đặt `SAM_WORK=$WK`.

1. **Lấy video.** Nếu là thư mục Google Drive, tìm file bằng `search_files` với `parentId = '<folder id>'`, rồi tải thẳng:
   `curl -sL -o v.mp4 "https://drive.usercontent.google.com/download?id=<FILE_ID>&export=download&confirm=t"`
   (file phải ở chế độ ai có link cũng xem được; không tải qua `download_file_content` vì base64 quá lớn).
2. **Tách âm thanh và chép lời:** `ffmpeg -i v.mp4 -vn -ac 1 -ar 16000 a.wav`, rồi `whisper a.wav --model small --language vi --output_format all` (chạy nền, khoảng 10 phút cho 11 phút video). Bản chép có nhiều lỗi chính tả và hay tự sinh câu "subscribe" ở cuối, bỏ câu đó.
3. **Đọc chữ trên màn hình** để sửa lời: `ffmpeg -vf "fps=1/10,scale=480:-1,tile=4x4"` ra ảnh ghép rồi xem; đoạn chữ nhỏ thì cắt khung lớn hơn tại từng thời điểm. **Chữ trên video gốc là chuẩn**, bản chép chỉ để canh thời gian.
4. **Phông chữ** (raw.githubusercontent.com tải được):
   ```
   B=https://raw.githubusercontent.com/google/fonts/main/ofl
   curl -sL -o $WK/fonts/DancingScript.ttf "$B/dancingscript/DancingScript%5Bwght%5D.ttf"
   curl -sL -o $WK/fonts/NotoSerif.ttf "$B/notoserif/NotoSerif%5Bwdth,wght%5D.ttf"
   curl -sL -o $WK/fonts/NotoSerif-Italic.ttf "$B/notoserif/NotoSerif-Italic%5Bwdth,wght%5D.ttf"
   ```
5. **Chuẩn bị ảnh** trong `$WK/assets/`, mỗi ảnh đã cắt gọn quanh người, đặt tên theo khóa: `hero.jpg` (nhân vật chính, giữ màu), các vị tiên tri (`hps.jpg`, `trangtrinh.jpg`, `phatthay.jpg`, `suvai.jpg`, `ngochoang.jpg`… sẽ được làm màu sepia), `grid.jpg` nếu có hình giữ nguyên. Ảnh có chữ hay logo của kênh khác thì cắt bỏ phần chữ. Xoay ảnh theo EXIF (`ImageOps.exif_transpose`).
6. **Viết `timeline.py`** từ `timeline_example.py`:
   - `CFG`: tựa đề (`title_top`, `title_main`), tên nhân vật chính, chữ trên dấu, `intro_end`, 4 `cameos` (khóa ảnh, tên), `bg_cameo`, `grid`.
   - `S`: mỗi đoạn là `(tên vị tiên tri, dòng phụ, khóa ảnh)`.
   - `T`: mỗi câu là `(bắt đầu, kết thúc, loại, đoạn, [các dòng], nhắc_nhân_vật_chính)`. Loại: `v` câu sấm, `c` câu cao trào (chữ to, phát sáng), `h` tiêu đề đoạn, `n` lời dẫn (chữ nghiêng), `t` màn tựa đầu, `o` kết. Câu nào nhắc Minh Vương, Vua Kiệt, Thiên Tử, Bảo Giang, Thánh… thì đặt `True`. Đoạn cuối `T` kết thúc đúng bằng độ dài video.
   - Lưu kịch bản đã sửa thành file `.md` cho người dùng soát chữ.
7. **Khung hình tĩnh để duyệt:** `SAM_WORK=$WK python3 -I scripts/render.py still $WK/out 1.2 2.5 5 16 40 85 256 300` rồi ghép bằng `ffmpeg ... hstack` và gửi người dùng (SendUserFile). Tự xem trước: chữ không tràn, tên không đè chữ sấm, hình không che bảng chữ.
8. **Video thử 10 giây** (sau khi người dùng duyệt khung hình): chạy 4 tiến trình song song `render.py run <frame_đầu> <frame_cuối> part.mp4` cho các frame 0–250, nối bằng `ffmpeg -f concat`, thêm âm thanh `-map 1:a -t 10`.
9. **Dựng toàn bộ:** chia tổng số frame (giây × 25) làm 4 phần, chạy song song (khoảng 10 phút cho 11 phút video), rồi nối và nén:
   `ffmpeg -f concat -safe 0 -i list.txt -i v.mp4 -map 0:v -map 1:a -c:v libx264 -preset medium -crf 23 -pix_fmt yuv420p -c:a aac -b:a 192k -shortest -movflags +faststart out.mp4`
   Cắt vài khung hình rải đều để kiểm tra rồi gửi video cho người dùng. Không commit file `.mp4` (quá nặng).

## Lưu ý

- Lời trong video để nguyên ý gốc. Chỉ sửa chính tả theo chữ hiện trên màn hình, không thêm nội dung.
- Không dùng phông hay hình có bản quyền của kênh khác (ví dụ thumbnail có chữ của kênh khác: cắt chỉ lấy hình nhân vật).
- Nếu ảnh nhân vật quá nhỏ, báo người dùng rằng khi phóng to sẽ bị mờ và xin ảnh lớn hơn.
