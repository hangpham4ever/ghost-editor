# Kịch bản: (id, speaker, voice, text, card)
NARR = "vi-VN-HoaiMyNeural"   # người dẫn: nữ
MALE = "vi-VN-NamMinhNeural"
FEMALE = "vi-VN-HoaiMyNeural"
VOICES = {"narrator": NARR, "minhanh": MALE, "thuba": FEMALE}

EXPLAIN = [
 "GIẢI THÍCH VỀ HỌ THIÊN.",
 "Có người thắc mắc rằng: Tại sao khi Sư Phụ Thiên Tuấn Kiệt sinh ra mang họ Ngô, do Phụ Thân đặt tên là Ngô Tuấn Kiệt, nhưng khi trưởng thành lại mang họ Thiên? Phải chăng Sư Phụ muốn chối bỏ dòng họ của mình?",
 "Thưa quý anh chị em, theo sự hiểu biết hạn hẹp của Thiên Thuba, mình xin được chia sẻ như sau:",
 "Khi chúng ta được sinh ra trên cõi đời này, mỗi người đều mang một dòng họ do Cha Mẹ thế gian đặt cho, chẳng hạn như họ Ngô, họ Trần, họ Nguyễn… Đó là dòng họ gắn liền với gia đình, huyết thống và thân xác mà Cha Mẹ đã sinh thành, nuôi dưỡng để chúng ta có cơ hội sống, học hỏi và tu tập trên thế gian.",
 "Theo niềm tin tâm linh mà chúng ta đang được học hỏi, Cha Mẹ Thượng Đế là nguồn cội của linh hồn, còn Cha Mẹ thế gian đã cho chúng ta hình hài và thể xác để hiện diện nơi cõi trần.",
 "Vì vậy, theo nhận thức của Thiên Thuba, Sư Phụ Thiên Tuấn Kiệt mang họ Thiên không có nghĩa là chối bỏ họ Ngô hay phủ nhận công ơn sinh thành của Cha Mẹ thế gian. Mà họ Thiên mang một ý nghĩa tâm linh, tượng trưng cho nguồn cội từ Trời và nhắc nhở chúng ta nhớ về nơi mình đã đến.",
 "Có lẽ thông qua việc mang họ Thiên, Sư Phụ muốn nhắc nhở những người con của Cha Thượng Đế đang lưu lạc nơi trần thế, vì cuộc sống mưu sinh và những duyên nghiệp mà quên mất nguồn cội của mình, hãy nhớ lại con đường tu tập và hướng về Cha Mẹ.",
 "Đối với những ai có niềm tin và phát nguyện đi theo con đường này, việc khấn nguyện hướng về Cha Mẹ theo lời chỉ dạy của Sư Phụ, mang họ Thiên, đeo dấu hiệu Thiên Tâm, siêng năng đọc kinh, ngồi thiền và sống thiện lành chính là những điều nhắc nhở bản thân luôn hướng về nguồn cội tâm linh.",
 "Điều quan trọng nhất theo mình nghĩ, không phải chỉ nằm ở một dòng họ hay một dấu hiệu bên ngoài, mà chính là tấm lòng thành kính, sự tu dưỡng tâm tính, biết yêu thương, giúp đỡ chúng sanh và sống có đạo đức.",
 "Bởi vì nếu chúng ta luôn nhớ mình từ đâu đến nhưng trong cuộc sống lại không biết thương người, không biết làm điều thiện thì sự tu tập ấy vẫn chưa trọn vẹn.",
 "Họ Thiên là lời nhắc nhớ về nguồn cội, dấu Thiên Tâm là lời nhắc nhở về hạnh nguyện, còn sự tu tập và lòng từ bi mới là hành trang trên con đường trở về.",
 "Đó là chút hiểu biết và cảm nhận của Thiên Thuba. Nếu có điều gì chưa đúng, kính mong quý anh chị em hoan hỷ góp ý để chúng ta cùng nhau học hỏi và tiến bộ trên con đường tu tập.",
 "Houston, ngày 3 tháng 12 năm 2026. Thiên Thuba tái bút.",
]

SEGMENTS = [
 ("title", "narrator", "Vì sao Sư Phụ mang họ Thiên?", "intro"),
 ("intro", "narrator", "Sư Phụ Thiên Tuấn Kiệt, khi sinh ra được Phụ Thân đặt tên là Ngô Tuấn Kiệt. Nhưng ngày nay, Sư Phụ lại mang họ Thiên.", "intro"),
 ("n1", "narrator", "Minh Ánh. Trong một đoạn bình luận trên Facebook, có người đã hỏi như thế này:", "c1"),
 ("c1", "minhanh", "Hang Pham bạn ơi, cho mình hỏi. Không biết tại sao chú Tuấn Kiệt, hồi trước Phụ Thân, Cha của chú Kiệt mang họ Ngô, sanh ra đặt tên cho chú là Ngô Tuấn Kiệt, mà giờ lớn lên chú có nhân duyên được giàu sang, có học thức, lại được nhiều người mến mộ. Chú lại chối bỏ họ Ngô của chú vậy? Mình hơi lạ lạ ở điểm này, mong bạn có thể giải thích cho mình hiểu. Cảm ơn bạn.", "c1"),
 ("n2", "narrator", "Thiên Thuba trả lời:", "c2"),
 ("c2", "thuba", "Họ Ngô là họ Cha Mẹ thế gian. Họ Thiên là con Cha Trời. Không phải chối bỏ, mà là có thêm nhé bạn.", "c2"),
 ("n3", "narrator", "Minh Ánh hỏi tiếp:", "c3"),
 ("c3", "minhanh", "Thiên Thuba có còn câu trả lời nào rõ hơn không?", "c3"),
 ("n4", "narrator", "Và Thiên Thuba đã có một bài giải thích chi tiết như sau.", "e0"),
] + [(f"e{i}", "thuba", t, f"e{i}") for i, t in enumerate(EXPLAIN)]
SEGMENTS.append(("outro", "narrator", "Họ Thiên là lời nhắc nhớ về nguồn cội. Dấu Thiên Tâm là dấu hiệu của Thượng Đế, cứu chúng sanh thời mạt pháp. Sự tu tập và lòng từ bi mới là hành trang trên con đường trở về.", "outro"))
