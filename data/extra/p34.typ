#import "lib.typ": *
#set page(paper: "a4", margin: (x: 30pt, y: 28pt))
#set text(font: "Verdana", size: 8.5pt, lang: "vi")
#set par(leading: 0.58em, spacing: 0.75em)
#set list(marker: [•], spacing: 0.6em)
#let navy = rgb("#1c2541")
#let sec(t, body) = grid(columns: (112pt, 1fr), column-gutter: 14pt,
  align(top, box(fill: navy, radius: 10pt, inset: (x: 11pt, y: 5pt), text(fill: white, weight: "bold", size: 8.4pt, t))),
  block(inset: (bottom: 9pt), body))
#let at(name, when) = row(strong(name), text(fill: luma(80), when))
#row([Đặng Nhật Hào #h(6pt) | #h(6pt) Business Analyst Intern], [#ico(mail) nhathao.dang\@example.com #h(8pt) #ico(tel) #h(14pt) #ico(web) #h(14pt) #ico(pin) Đà Nẵng])
#v(2pt) #line(length: 100%, stroke: 1.5pt + navy) #v(4pt)
#sec[ABOUT ME][Sinh viên năm 4 ngành Hệ thống thông tin, thích làm việc giữa *business* và *tech*. Đã viết user story, vẽ quy trình và làm việc trực tiếp với người dùng cuối. I enjoy asking the simple question that nobody has asked yet.]
#sec[EDUCATION][
  #at([Trường Đại học Kinh tế và Công nghệ Sơn Trà], [09/2023 – 07/2027])
  Bachelor of Information Systems Management, GPA 3.28/4.0 \
  Học bổng khuyến khích học tập học kỳ 1 năm 2025
  #v(2pt)
  #at([Trường THPT Suối Mơ Đông], [2020 – 2023])
  Chuyên ban Tự nhiên]
#sec[EXPERIENCE][
  #at([BA Intern – Cát Biển Software Co., Ltd.], [Tháng 7, 2026 – Tháng 11, 2026])
  - Phỏng vấn 9 nhân viên kho để viết lại quy trình nhập hàng, output là 1 BPMN diagram và 26 user stories.
  - Viết acceptance criteria và làm UAT cùng khách hàng, 41 trên 44 test case pass ở vòng đầu.
  - Cập nhật backlog hằng tuần và ghi meeting notes cho team 7 người.
  #v(2pt)
  #at([Cộng tác viên Khảo sát – Trung tâm Nghiên cứu Đô thị Hàn Giang], [03/2025 – 06/2025])
  - Khảo sát 180 hộ kinh doanh về thanh toán không tiền mặt, nhập và làm sạch dữ liệu trên Excel.
  #v(2pt)
  #at([Barista (part-time) – Tiệm Cà Phê Mây], [2024])
  - Pha chế, thu ngân và training cho 3 bạn mới.]
#sec[PROJECTS][
  #at([Queue-less Clinic], [01/2026 – 05/2026])
  _Role: Product Owner, team 5 người_
  - Thiết kế flow đặt lịch khám cho phòng khám nhỏ, từ customer journey đến clickable prototype.
  - Sau 2 vòng usability test, thời gian đặt lịch giảm từ 3 phút xuống 70 giây.
  #v(2pt)
  #at([Dashboard Doanh Thu Quán Ăn], [10/2025])
  _Role: Data Analyst_
  - Gộp dữ liệu bán hàng 6 tháng của 2 chi nhánh, trình bày bằng Power BI cho chủ quán.
  #v(2pt)
  #at([Green Campus Case Study], [])
  _Role: Researcher_
  - So sánh 3 phương án giảm rác nhựa trong trường, lọt vào top 10 cuộc thi nội bộ.]
#sec[SKILLS][
  *Analysis:* BPMN, User story, Wireframe, Use case \
  *Tools:* Figma, Jira, Draw.io, Power BI, Excel \
  *Data:* SQL (cơ bản) \
  *Soft skills:* Thuyết trình, Làm việc nhóm]
#sec[CERTIFICATES][
  - TOEIC 740 (Listening & Reading), 04/2026
  - Google Data Analytics Professional Certificate – Coursera, 12/2025
  - Agile Fundamentals – Học viện Trực tuyến Hải Vân]
#sec[ACTIVITIES][
  #at([Sơn Trà Business Club – Phó ban Đối ngoại], [10/2023 – 05/2025])
  - Tìm 6 đơn vị tài trợ cho workshop “Bước vào nghề BA”, 120 người tham dự.]
#sec[HOBBIES][Chạy bộ, board game, podcast về product]
#sec[REFERENCE][Ms. Lương Mỹ Duyên – Team Lead, Cát Biển Software \
  myduyen.luong\@example.com – 0900 000 934]
