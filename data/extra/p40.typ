#import "lib.typ": *
#let orange = rgb("#b4530a")
#set page(paper: "a4", margin: (x: 48pt, top: 42pt, bottom: 44pt),
  footer: text(size: 8.5pt, fill: luma(90))[Mạc Đình Trường – Kỹ sư giám sát thi công #h(1fr) Trang #context counter(page).display() / 2])
#set text(font: "Calibri", size: 12pt, lang: "vi")
#set par(leading: 0.66em, spacing: 0.9em)
#set list(marker: [+], indent: 4pt, spacing: 0.55em)
#let head(t) = { v(7pt); block(width: 100%, stroke: (left: 5pt + orange), fill: rgb("#f7ede4"), inset: (x: 9pt, y: 5pt), below: 8pt, sticky: true, text(weight: "bold", size: 12.5pt, t)) }
#let job(co, role, when) = block(sticky: true, above: 9pt, below: 6pt)[*#co* \ #text(fill: orange, role) #h(4pt) (#when)]
#let f(a, b) = [#underline(a): #b \ ]
#text(size: 25pt, weight: "bold")[MẠC ĐÌNH TRƯỜNG] \
#text(size: 13pt, fill: orange)[Kỹ sư giám sát thi công xây dựng]
#v(-2pt)
Điện thoại: 0900 000 140 – 0900 000 141 #h(14pt) Email: dinhtruong.mac\@example.com \
Nơi ở: Hồng Bàng, Hải Phòng #h(14pt) Năm sinh: 1989
#head[Tóm tắt nghề nghiệp]
Gần 14 năm làm việc tại công trường nhà xưởng và chung cư, trong đó hơn 6 năm làm chỉ huy phó. Mạnh về kiểm soát chất lượng bê tông cốt thép, lập tiến độ và làm việc với tư vấn giám sát. Sẵn sàng đi công tác xa nhà.
#head[Kinh nghiệm làm việc]
#job([Công ty CP Xây lắp Cửa Cấm], [Chỉ huy phó công trường], [từ tháng 4 năm 2020 đến nay])
- Điều phối 6 đội thầu phụ, lúc cao điểm 210 công nhân.
- Lập tiến độ tuần và tổ chức họp giao ban mỗi sáng; hai công trình gần nhất bàn giao sớm 12 và 20 ngày.
- Kiểm tra cốt thép, cốp pha trước mỗi lần đổ bê tông, tỷ lệ nghiệm thu đạt ngay lần đầu là 96%.
- Giảm hao hụt thép từ 4,1% xuống 2,6% nhờ lập bảng cắt thép chung cho các đội.
#job([Công ty TNHH Tư vấn Xây dựng Tràng Cát], [Giám sát viên], [08/2016 – 03/2020])
- Giám sát phần thân cho 3 chung cư từ 15 đến 22 tầng.
- Lập hồ sơ nghiệm thu, nhật ký giám sát và báo cáo tháng gửi chủ đầu tư.
- Phát hiện sai lệch trục cột ở tầng 7 và đề xuất cách xử lý được chủ đầu tư chấp thuận.
#job([Công ty TNHH Xây dựng Tràng Cát Miền Đông], [Kỹ thuật viên hiện trường], [cuối 2012 – 07/2016])
- Trắc đạc, bóc tách khối lượng, theo dõi vật tư nhập kho.
#job([Xưởng Mộc Gia đình Bến Bính], [Phụ việc], [2008 – 2012, bán thời gian])
#head[Công trình tiêu biểu]
#job([Nhà máy Bao bì Nam Đình Trại], [Chỉ huy phó], [2024 – 2025])
#f[Quy mô][nhà xưởng thép 18.500 m², móng cọc ly tâm]
#f[Phần việc][phụ trách móng, nền chịu tải và lắp dựng khung thép]
#f[Kết quả][hoàn thành sau 9 tháng, không có tai nạn lao động]
#job([Chung cư Hoa Phượng Tím, khối B], [Giám sát kết cấu], [T10/2018 – T1/2020])
#f[Quy mô][22 tầng nổi, 2 tầng hầm, 264 căn hộ]
#f[Phần việc][nghiệm thu cốt thép, bê tông từ tầng 3 đến mái]
#job([Trường Tiểu học Đồng Lác Thượng], [Trưởng nhóm thiết kế tình nguyện], [2022])
#f[Quy mô][4 phòng học và nhà vệ sinh cho điểm trường vùng cao]
#f[Kết quả][bản vẽ được địa phương dùng lại cho một điểm trường khác]
#head[Học vấn]
*Trường Đại học Xây dựng Đồ Sơn Bắc* \
Kỹ sư Xây dựng dân dụng và công nghiệp, hệ chính quy, 2007 – 2012, xếp loại Trung bình khá
#v(3pt)
*Trường Trung cấp nghề Lạch Tray Hạ* \
Lớp ngắn hạn Trắc đạc công trình, 3 tháng, năm 2013
#head[Chứng chỉ]
#table(columns: (1fr, auto), stroke: (x: none, top: none, bottom: 0.4pt + luma(170)), inset: (x: 2pt, y: 4.5pt),
  [Chứng chỉ hành nghề giám sát thi công hạng II], [cấp 05/09/2021, hết hạn 05/09/2026],
  [Huấn luyện an toàn lao động nhóm 2], [T3/2025],
  [Autodesk Certified Professional: Revit for Structural Design], [quý 4 năm 2023],
  [Chỉ huy trưởng công trường – Viện Đào tạo Xây dựng Cát Hải], [2019],
  [Tin học văn phòng trình độ B], [])
#head[Kỹ năng]
#grid(columns: (1fr, 1fr), row-gutter: 6pt,
  [AutoCAD: 9/10], [Đọc bản vẽ kết cấu: 9/10], [Revit: 7/10], [Lập dự toán: 6/10], [MS Project: 8/10], [Tiếng Anh giao tiếp: 4/10])
#head[Hoạt động và khen thưởng]
- *Quỹ Mái Trường Vùng Cao* – Thành viên ban kỹ thuật, 2021 – nay
- *Đội bóng đá Công ty Cửa Cấm* – Đội trưởng, 2022 – 2024
- Bằng khen “Công trường an toàn” của Công ty CP Xây lắp Cửa Cấm, tháng 12/2024
