#import "lib.typ": *
#set page(paper: "a4", margin: (x: 26pt, y: 24pt), fill: rgb("#fbf7ef"))
#set text(font: "Tahoma", size: 8.6pt, lang: "vi")
#set par(leading: 0.58em, spacing: 0.7em)
#set list(marker: [▪], spacing: 0.55em)
#let green = rgb("#3f6b4f")
#let card(t, body) = block(width: 100%, fill: white, stroke: 0.7pt + rgb("#cfd8cc"), radius: 6pt, inset: 10pt, below: 8pt)[#text(weight: "bold", size: 10.2pt, fill: green, t) #v(-1pt) #body]
#let it(name, when, sub) = [#row(strong(name), text(fill: luma(85), size: 8pt, when)) #v(-2pt) #text(fill: green, sub)]
#let tag(t) = box(fill: rgb("#e4ede3"), radius: 7pt, inset: (x: 6pt, y: 3pt), outset: (y: 1pt), t)
#align(center)[
  #text(size: 21pt, weight: "bold", fill: green)[Vương Hoài Thương] #v(-6pt)
  #text(size: 10.5pt)[English Teacher #sym.dot.c Giáo viên tiếng Anh THCS] #v(-2pt)
  #ico(mail) hoaithuong.vuong\@example.com #h(12pt) #ico(tel) 0900 000 138 #h(12pt) #ico(pin) Tuy Hòa, Phú Yên #h(12pt) #ico(web) example.com/co-thuong]
#v(3pt)
#card[Giới thiệu bản thân][Giáo viên tiếng Anh với 6 năm đứng lớp, thích dạy speaking bằng project và trò chơi. I plan lessons backwards: first the task that students should be able to do, then the language they need. Mong muốn làm Academic Coordinator tại một trung tâm hoặc trường song ngữ.]
#grid(columns: (1.35fr, 1fr), column-gutter: 8pt,
  [
    #card[Work Experience][
      #it([Trường THCS & THPT Song ngữ Hòn Yến], [08/2023 – Present], [Giáo viên tiếng Anh khối 8, 9])
      - Dạy 18 tiết mỗi tuần, 4 lớp, sĩ số trung bình 32 học sinh.
      - Xây dựng speaking rubric dùng chung cho tổ 7 giáo viên.
      - 87% học sinh lớp 9 đạt từ 7 điểm trở lên trong kỳ thi cuối năm học 2024–2025.
      #v(3pt)
      #it([Little Lighthouse English Center], [T9/2020 – T7/2023], [ESL Teacher (full-time)])
      - Taught young learners aged 6 to 11, up to 5 classes a day.
      - Chuyển 12 lớp sang online trong 2 tuần, giữ lại 90% học viên.
      - Mentored 3 teaching assistants and observed their lessons monthly.
      #v(3pt)
      #it([Little Lighthouse English Center], [2019 – 2020], [Trợ giảng (part-time)])
      - Chấm bài, gọi điện cho phụ huynh, chuẩn bị flashcards.
      #v(3pt)
      #it([Khách sạn Gành Sóng], [Hè 2018], [Receptionist Intern])
      - Đón khách quốc tế và dịch menu nhà hàng sang tiếng Anh.]
    #card[Projects][
      #it([Read Aloud Radio], [01/2025 – 05/2025], [Founder & Editor])
      - Học sinh thu âm truyện ngắn, phát vào giờ ra chơi; 22 episodes, 64 học sinh tham gia.
      #v(3pt)
      #it([Sổ tay Phát âm cho người miền Trung], [2022], [Đồng tác giả])
      - Tài liệu 58 trang về 15 lỗi phát âm thường gặp, kèm file nghe.
      #v(3pt)
      #it([Pen Pals Across the Sea], [school year 2023–2024], [Coordinator])
      - Kết nối 40 học sinh với một lớp học ở Penang, mỗi tháng một lá thư.]
  ],
  [
    #card[Education][
      #it([Trường Đại học Sư phạm Đà Rằng], [2016 – 2020], [Cử nhân Sư phạm Tiếng Anh])
      #linebreak() GPA 3.35/4.0, tốt nghiệp loại Giỏi
      #v(3pt)
      #it([Trường Đại học Ngoại ngữ Vân Phong], [10/2025 – nay], [MA in TESOL (đang học)])]
    #card[Certificates][
      - *IELTS 8.0* (Speaking 8.5), 17 Feb 2024
      - *TKT Modules 1, 2, 3* – Cambridge, T11/2021
      - *Google Certified Educator Level 1*, exp. 06/2027
      - *Bồi dưỡng chức danh nghề nghiệp giáo viên THCS*, 2023
      - *Sơ cấp cứu trường học*]
    #card[Kỹ năng / Skills][
      #tag[Lesson planning – advanced] #tag[Classroom management – advanced] #tag[Thiết kế đề kiểm tra – khá] #tag[Canva – khá] #tag[Google Classroom – advanced] #tag[Kahoot] #tag[Dựng video – cơ bản]]
    #card[Languages][
      Tiếng Việt: bản ngữ \ English: C1 \ 中文: sơ cấp (HSK 2)]
    #card[Hoạt động ngoại khóa][
      #it([CLB Tiếng Anh Hòn Yến], [09/2023 – nay], [Cố vấn])
      - Tổ chức English Day cho 300 học sinh.
      #v(3pt)
      #it([Mùa hè Xanh xã An Lĩnh Hạ], [07/2017], [Tình nguyện viên])
      - Dạy tiếng Anh cho 25 em nhỏ.]
    #card[Người tham chiếu][
      Thầy Kiều Quang Bảo – Tổ trưởng chuyên môn \ quangbao.kieu\@example.com]
  ])
