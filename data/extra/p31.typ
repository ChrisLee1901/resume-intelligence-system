#import "lib.typ": *
#set page(paper: "a4", margin: (x: 32pt, y: 24pt))
#set text(font: "Times New Roman", size: 9.3pt, lang: "vi")
#set par(leading: 0.46em, spacing: 0.55em, justify: true)
#set list(marker: [•], indent: 4pt, body-indent: 4pt, spacing: 0.46em)
#let lnk(s) = text(fill: rgb("#1a4fb4"), underline(s))
#let head(t) = { v(3pt); text(weight: "bold", size: 10.5pt, upper(t)); v(-3pt); line(length: 100%, stroke: 0.6pt) }
#let stack(..r) = table(columns: (78pt, 1fr), inset: (x: 4pt, y: 2.4pt), stroke: 0.3pt + luma(150), ..r)
#align(center)[
  #text(size: 16pt, weight: "bold")[BÙI KHÁNH VY] \
  #text(size: 10pt)[Thực tập sinh AI / Backend] \
  0900 000 131 | khanhvy.bui\@example.com | #lnk[example.com/khanhvy] | #lnk[git.example.com/khanhvy] | Cầu Giấy, Hà Nội
]
#head[Tóm tắt]
Sinh viên năm cuối ngành Khoa học Máy tính, có *1 kỳ thực tập* và *4 dự án* về xử lý ngôn ngữ và dịch vụ web. Quan tâm đến việc đưa mô hình vào sản phẩm thật, *đo lường* trước khi tối ưu.
#head[Học vấn]
#row([*Trường Đại học Kỹ thuật Sông Nhuệ* – Cử nhân Khoa học Máy tính (Chương trình Chất lượng cao)], [T9/2022 – T1/2027 (dự kiến)])
- *CPA: 3.42/4.0*. Môn liên quan: Cấu trúc dữ liệu (A), Học máy (A), Cơ sở dữ liệu (B+), Mạng máy tính (A).
- Đồ án tốt nghiệp: *Phát hiện câu trả lời thiếu căn cứ* trong hệ thống hỏi đáp tiếng Việt.
#head[Kinh nghiệm làm việc]
#row([*Công ty Cổ phần Giải pháp số Lá Bàng* – Thực tập sinh Kỹ sư AI], [T6/2026 – T10/2026])
- Xây dựng dịch vụ *trích xuất hóa đơn* bằng *FastAPI*, xử lý trung bình *1.800 hóa đơn mỗi ngày*.
- Viết bộ *150 ca kiểm thử* cho các mẫu hóa đơn khó, giúp tỷ lệ đọc đúng tổng tiền tăng từ *88%* lên *95%*.
- Giảm thời gian phản hồi trung vị từ *2,4 giây* xuống *0,9 giây* nhờ xử lý theo lô và bộ nhớ đệm *Redis*.
- Viết tài liệu vận hành và hướng dẫn 2 thực tập sinh mới cách thêm mẫu hóa đơn.
- Theo dõi *chi phí gọi mô hình* theo ngày, phát hiện một lỗi gọi lặp làm tăng chi phí *18%*.
#head[Dự án]
#row([*VietDocQA – Hỏi đáp trên văn bản nội quy* | #lnk[git.example.com/khanhvy/vietdocqa]], [T2/2026 – T5/2026])
#stack([*Vai trò*], [Trưởng nhóm (4 người)], [*Công nghệ*], [Python, LangChain, Qdrant, PostgreSQL, Docker])
- Tách *620 trang* văn bản theo điều khoản, kết hợp tìm kiếm từ khóa và *vector* để lấy đoạn liên quan.
- Tự gán nhãn *200 câu hỏi*; độ phủ ở 5 kết quả đầu tăng từ *0,71* lên *0,86* sau khi đổi cách chia đoạn.
- Mỗi câu trả lời kèm số điều và số trang để người dùng *tự kiểm tra*.
- Từ chối trả lời khi không có đoạn nào liên quan, đo riêng trên *40 câu hỏi không có đáp án*.
#row([*Phân loại phản hồi sinh viên* | #lnk[git.example.com/khanhvy/feedback]], [T9/2025 – T12/2025])
#stack([*Vai trò*], [Phụ trách mô hình], [*Công nghệ*], [Python, PyTorch, scikit-learn, Pandas])
- Tinh chỉnh mô hình ngôn ngữ nhỏ trên *5.200 phản hồi* thuộc 6 chủ đề, đạt *macro-F1 0,83*.
- So sánh với *TF-IDF + SVM* (0,78) để kiểm tra mô hình lớn có thật sự cần thiết.
- Xem lại *120 lỗi* bằng tay, gộp 2 chủ đề hay bị nhầm và viết lại hướng dẫn gán nhãn.
#row([*Bếp Nhà – API đặt món cho căng tin* | #lnk[git.example.com/khanhvy/bepnha]], [T3/2025 – T6/2025])
#stack([*Vai trò*], [Lập trình viên Backend], [*Công nghệ*], [Java, Spring Boot, MySQL, JWT])
- Thiết kế *14 bảng dữ liệu* và *32 API* có phân quyền cho sinh viên, đầu bếp và quản lý.
- Xử lý *đặt trùng suất ăn* bằng khóa giao dịch, kiểm tra với 200 yêu cầu đồng thời.
- Viết *kiểm thử tự động* cho các luồng chính, độ bao phủ mã đạt *76%*.
#row([*Nhận diện biển số xe trong bãi gửi*], [2024])
#stack([*Vai trò*], [Dự án cá nhân], [*Công nghệ*], [Python, OpenCV, YOLO])
- Thu thập và gán nhãn *900 ảnh* ở bãi xe của trường, nhận đúng toàn bộ biển số ở *91%* ảnh kiểm tra.
- Chạy được trên máy tính không có card đồ họa với tốc độ *7 khung hình mỗi giây*.
#head[Kỹ năng]
#stack([*Ngôn ngữ*], [Python, Java, SQL, JavaScript], [*AI / Dữ liệu*], [PyTorch, scikit-learn, Pandas, LangChain], [*Backend*], [FastAPI, Spring Boot, Redis, PostgreSQL, MySQL], [*Công cụ*], [Docker, Git, Linux, Postman])
#head[Chứng chỉ và giải thưởng]
#row([- *TOEIC 815* – IIG Việt Nam], [T8/2025])
#row([- *Machine Learning Specialization* – Coursera], [T1/2025])
#row([- *Giải Ba* cuộc thi Lập trình Mùa Thu, Trường Đại học Kỹ thuật Sông Nhuệ], [T11/2024])
#head[Hoạt động]
#row([*Nhóm Học thuật AI Sông Nhuệ* – Trưởng ban Nội dung], [T9/2024 – nay])
- Tổ chức *8 buổi đọc bài báo*, mỗi buổi 20 đến 35 người; biên soạn tài liệu nhập môn *45 trang* cho thành viên mới.
#row([*Lớp học Tin học Cuối tuần* – Tình nguyện viên], [T6/2024 – T8/2024])
- Dạy tin học cơ bản cho *16 học sinh* lớp 6 và lớp 7 tại xã Phù Lưu Hạ.
