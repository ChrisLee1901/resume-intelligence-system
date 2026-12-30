#import "lib.typ": *
#set page(width: 595pt, height: 659pt, margin: 0pt)
#set text(font: "Segoe UI", size: 10pt, lang: "vi")
#set par(leading: 0.5em, spacing: 0.7em)
#let side(t) = { v(8pt); text(weight: "bold", size: 10.5pt, t); v(-5pt); line(length: 100%, stroke: 0.6pt + white); v(-2pt) }
#let head(t) = { v(5pt); text(weight: "bold", size: 12pt, fill: rgb("#0f7173"), upper(t)); v(-6pt); line(length: 100%, stroke: 1pt + rgb("#0f7173")) }
#let proj(name, when, role, body) = { block(above: 9pt, below: 5pt)[#row(strong(name), text(size: 8.5pt, fill: luma(80), when)) #v(-1pt) #emph(role)]; set par(justify: true); body }
#grid(columns: (172pt, 1fr), rows: 100%,
  block(fill: rgb("#0f7173"), width: 100%, height: 100%, inset: (x: 13pt, y: 20pt))[
    #set text(fill: white, size: 8.5pt)
    #text(size: 16pt, weight: "bold")[Huỳnh Tấn Lộc]
    #v(-4pt) Thực tập sinh Lập trình Mobile
    #side[Liên hệ]
    #ico(tel, fill: white) 0900 000 130 \
    #ico(mail, fill: white) tanloc.huynh\@example.com \
    #ico(pin, fill: white) Thủ Đức, TP. Hồ Chí Minh \
    #ico(web, fill: white) example.com/tanloc
    #side[Học vấn]
    *Trường Đại học Công nghệ Rạch Dừa* \
    Kỹ sư Công nghệ Phần mềm \
    09/2023 – Hiện tại \
    GPA: 3,1/4,0
    #side[Kỹ năng]
    • Flutter, Dart \
    • Kotlin \
    • Firebase \
    • SQLite \
    • REST API \
    • Git \
    • Thiết kế giao diện
    #side[Ngoại ngữ]
    Tiếng Anh: đọc hiểu tài liệu
    #side[Sở thích]
    Cầu lông, chụp ảnh đường phố
  ],
  block(inset: (x: 18pt, y: 16pt))[
    #head[Mục tiêu]
    Sinh viên năm cuối mong muốn thực tập ở vị trí lập trình di động, được tham gia một sản phẩm có người dùng thật và học cách làm việc theo quy trình của nhóm.
    #head[Dự án]
    #proj[Sổ Chi Tiêu Nhà Trọ][02/2026 – 06/2026][Trưởng nhóm, nhóm 3 người][Ứng dụng giúp người ở chung phòng trọ chia tiền điện, nước và tiền chợ theo từng tháng. Tôi thiết kế cơ sở dữ liệu, viết phần đồng bộ khi có mạng trở lại và chia việc cho hai bạn còn lại. Ứng dụng được 4 phòng trọ dùng thử trong 6 tuần, nhóm nhận 23 góp ý và sửa xong 19 góp ý trước buổi bảo vệ. Phần khó nhất là xử lý khi hai người cùng sửa một khoản chi, tôi chọn cách giữ cả hai bản và hỏi lại người dùng.]
    #proj[Nhắc Lịch Xe Buýt][09/2025 – 12/2025][Thành viên phụ trách giao diện][Ứng dụng báo trước khi xe buýt sắp đến trạm, dùng dữ liệu lịch chạy do nhóm nhập tay cho 5 tuyến. Tôi làm toàn bộ 8 màn hình, thêm chế độ chữ lớn cho người lớn tuổi và giảm thời gian mở ứng dụng từ 4 giây xuống 1,5 giây.]
    #proj[Vườn Rau Ban Công][05/2025 – 07/2025][Dự án cá nhân][Nhật ký trồng rau có nhắc tưới nước theo từng loại cây. Dữ liệu lưu trên máy nên dùng được khi không có mạng. Đây là ứng dụng đầu tiên tôi tự hoàn thành từ bản vẽ đến bản cài đặt, sau đó tôi viết lại phần lưu dữ liệu một lần nữa vì bản đầu chạy chậm khi có hơn 200 ghi chép.]
    #head[Hoạt động]
    #row([*Câu lạc bộ Lập trình Trẻ Rạch Dừa* – Thành viên ban kỹ thuật], text(size: 8.5pt, fill: luma(80))[10/2024 – 05/2026])
    Hỗ trợ kỹ thuật cho 3 buổi học Flutter cơ bản, mỗi buổi khoảng 30 bạn. Soạn bài tập và trả lời câu hỏi trong nhóm chung.
  ])
