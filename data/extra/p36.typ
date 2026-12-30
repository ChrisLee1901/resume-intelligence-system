#import "lib.typ": *
#set page(paper: "a4", margin: (x: 34pt, y: 30pt))
#set text(font: "Cambria", size: 9.8pt, lang: "vi")
#set par(leading: 0.52em, spacing: 0.7em)
#set list(marker: [-], spacing: 0.5em)
#let wine = rgb("#8a1c3b")
#let band(t) = table.cell(colspan: 3, fill: rgb("#f3dfe4"), text(weight: "bold", fill: wine, t))
#let hd(..t) = t.pos().map(x => table.cell(fill: luma(242), align(center, strong(x))))
#let info(a, b) = (text(fill: luma(90), a), b)
#grid(columns: (84pt, 1fr), column-gutter: 18pt,
  box(width: 84pt, height: 108pt, fill: luma(205), stroke: 0.6pt + luma(120), clip: true, { place(center, dy: 22pt, circle(radius: 18pt, fill: luma(130))); place(center, dy: 66pt, circle(radius: 36pt, fill: luma(130))) }),
  [#text(size: 19pt, weight: "bold", fill: wine)[TRỊNH THỊ NGỌC DIỄM] \
   #text(size: 11.5pt)[Điều dưỡng viên khoa Hồi sức tích cực]
   #v(1pt)
   #grid(columns: (64pt, 1fr, 64pt, 1fr), row-gutter: 6pt,
     ..info([Ngày sinh], [14/08/1996]), ..info([Điện thoại], [0900 000 136]),
     ..info([Giới tính], [Nữ]), ..info([Email], [ngocdiem.trinh\@example.com]),
     ..info([Địa chỉ], [Ninh Kiều, Cần Thơ]), ..info([Tình trạng], [Có thể nhận việc sau 30 ngày]))
   #v(1pt)
   #emph[Tám năm chăm sóc người bệnh nặng, quen làm ca đêm và phối hợp với bác sĩ gây mê, hồi sức.]])
#v(4pt)
#table(columns: (104pt, 1fr, 112pt), inset: (x: 6pt, y: 4.4pt), stroke: 0.5pt + luma(150),
  band[I. QUÁ TRÌNH ĐÀO TẠO],
  ..hd([Thời gian], [Trường – Chuyên ngành], [Kết quả]),
  [2021 – 2023], [Trường Đại học Y Dược Cồn Phụng \ Cử nhân Điều dưỡng (liên thông, vừa làm vừa học)], [Khá, 7,6/10],
  [09/2014 – 07/2017], [Trường Cao đẳng Y tế Vàm Xáng \ Cao đẳng Điều dưỡng đa khoa], [Giỏi],
  band[II. KINH NGHIỆM LÀM VIỆC],
  ..hd([Thời gian], [Đơn vị – Công việc], [Chức vụ]),
  [15/03/2022 – nay], [*Bệnh viện Đa khoa Quốc tế Bến Ninh* – Khoa Hồi sức tích cực
    - Chăm sóc 2 đến 3 người bệnh thở máy mỗi ca, theo dõi dịch truyền và thuốc vận mạch.
    - Phân ca cho tổ 11 người, giảm số ca đổi đột xuất từ 14 xuống 5 ca mỗi tháng.
    - Kèm cặp 6 điều dưỡng mới trong 3 tháng đầu.], [Điều dưỡng viên, từ 01/2024 là Tổ trưởng ca trực],
  [02/01/2018 – 28/02/2022], [*Bệnh viện Phục hồi chức năng Lộ Vòng Cung* – Khoa Nội
    - Tiêm truyền, thay băng, lấy mẫu xét nghiệm cho 25 giường bệnh.
    - Hướng dẫn người nhà cách xoay trở, phòng loét tì đè.], [Điều dưỡng viên],
  [08/2017 – 12/2017], [*Phòng khám Đa khoa Rạch Gỗ* – đo sinh hiệu, sắp lịch khám, quản lý tủ thuốc cấp cứu.], [Điều dưỡng thử việc],
  band[III. ĐỀ TÀI, SÁNG KIẾN],
  ..hd([Thời gian], [Nội dung], [Vai trò]),
  [Quý II/2025], [*Bảng kiểm bàn giao ca 10 điểm*: soạn bảng kiểm một trang, thử tại 2 khoa; số lần thiếu thông tin khi bàn giao giảm từ 31 xuống 9 lần mỗi tháng.], [Chủ nhiệm đề tài],
  [2023], [*Khảo sát vệ sinh tay tại khoa Nội*: quan sát 420 lượt và trình bày kết quả tại hội nghị điều dưỡng của bệnh viện.], [Thành viên],
  band[IV. CHỨNG CHỈ],
  ..hd([Ngày cấp], [Tên chứng chỉ], [Nơi cấp]),
  [22/11/2024], [Hồi sinh tim phổi nâng cao (ACLS)], [Trung tâm Huấn luyện Cấp cứu Tây Đô Mới],
  [Tháng 6 năm 2022], [Kiểm soát nhiễm khuẩn cơ bản], [Trường Cao đẳng Y tế Vàm Xáng],
  [2018], [Chứng chỉ hành nghề điều dưỡng], [],
  [], [Tiếng Anh bậc 3 (B1)], [Trường Đại học Y Dược Cồn Phụng],
  band[V. KỸ NĂNG],
  [Chuyên môn], table.cell(colspan: 2)[Chăm sóc người bệnh thở máy (thành thạo), Đặt đường truyền tĩnh mạch (thành thạo), Lọc máu liên tục (cơ bản), Đọc điện tâm đồ (khá)],
  [Khác], table.cell(colspan: 2)[Phần mềm bệnh án điện tử, Microsoft Excel (cơ bản), Giao tiếp với người nhà người bệnh],
  band[VI. HOẠT ĐỘNG XÃ HỘI],
  [05/2019 – 10/2023], table.cell(colspan: 2)[*Đội Khám bệnh lưu động Phù Sa* – Tình nguyện viên: 9 chuyến khám miễn phí tại các xã cù lao, mỗi chuyến khoảng 150 người.],
  [2020, 2024], table.cell(colspan: 2)[Hiến máu tình nguyện (4 lần)],
)
