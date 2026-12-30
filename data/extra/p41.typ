#set document(date: none)
#set page(paper: "us-letter", margin: (x: 38pt, y: 34pt))
#set text(font: "Libertinus Serif", size: 9.9pt)
#set par(leading: 0.52em, spacing: 0.65em)
#set list(marker: [•], body-indent: 4pt, spacing: 0.5em)
#let plum = rgb("#5b2a6e")
#let head(t) = { v(5pt); block(sticky: true, below: 6pt, width: 100%, stroke: (bottom: 0.8pt + plum), inset: (bottom: 3pt), text(weight: "bold", size: 11.5pt, fill: plum, t)) }
#let job(title, co, when) = block(sticky: true, above: 8pt, below: 5pt)[*#title* \ #emph(co) \ #text(size: 9pt, fill: luma(80), when)]
#text(size: 24pt, weight: "bold", fill: plum)[Tamsin Verhoeven-Abara] \
#text(size: 11.5pt)[Hotel Operations and Events Manager] #h(1fr) Portland, ME · 207-555-0141 · tamsin.va\@example.com
#v(2pt)
#columns(2, gutter: 20pt)[
  #head[About]
  I run front desks and event floors for independent hotels. Guests remember how a problem was handled, so I train teams to fix small things on the spot.
  #head[Experience]
  #job([Operations Manager], [The Gannet House Hotel, Portland, ME], [May 2022 – Present])
  - Lead 34 people across front office, housekeeping and events in a 96-room hotel.
  - Raised the guest review average from 4.1 to 4.6 in eighteen months.
  - Rebuilt the housekeeping rota, saving 60 overtime hours a month.
  #job([Events Coordinator → Events Manager], [Casco Lantern Inn, Portland, ME], [2018 – 4/2022 (promoted Sept 2019)])
  - Planned 140 weddings and conferences, the largest for 320 guests.
  - Moved 26 bookings to new dates in spring 2020 and refunded only three.
  #job([Front Desk Agent], [Casco Lantern Inn], [08/2016 – 2018])
  - Checked in up to 80 guests a shift and handled the night audit twice a week.
  #job([Barista], [Slack Tide Coffee], [])
  - Opened the shop at weekends while studying.
  #head[Education]
  *BS, Hospitality and Tourism Management* \
  Merrymeeting Bay University, Class of 2016
  #v(2pt)
  *Certificate in Event Design* \
  Dirigo Coast Adult Education, Fall 2017
  #head[Languages]
  English (first language), Dutch (fluent), French (basic)
  #colbreak()
  #head[Projects]
  #job([Zero-Waste Banquets], [Project Owner], [Mar 2024 – Oct 2024])
  - Worked with two farms and a compost firm; food waste per banquet guest fell from 310 g to 120 g.
  #job([Self Check-in Pilot], [Hotel-side Lead, with an outside vendor], [Winter 2022/23])
  - Ran a ten-week test on 20 rooms; 41% of guests chose it and the desk queue halved.
  #job([Harbor Lights Festival], [Venue Team Member], [2019])
  - Set the floor plan and power plan for 18 food stalls.
  #head[Skills]
  *Advanced:* Opera PMS, Event budgeting, Staff scheduling, Complaint handling \
  *Intermediate:* Cvent, Revenue management, Excel \
  *Beginner:* Canva, HubSpot
  #head[Certifications]
  - *Certified Hospitality Supervisor (CHS)*, AHLEI, 2021-03
  - *Certified Meeting Professional*, Events Industry Council, earned 6/2023, valid to 6/2028
  - *ServSafe Manager*, National Restaurant Association, Jan '25
  - *TIPS Alcohol Server Training*
  #head[Volunteering]
  #job([Board Member], [Munjoy Night Shelter], [2023 – Present])
  - Organise the yearly fundraising dinner, which raised \$48,000 in 2025.
  #job([Kitchen Volunteer], [Munjoy Night Shelter], [Nov 2020 – 2022])
  - Cooked for 70 people every second Sunday.
  #head[Awards]
  Rising Leader Award, Pine Coast Lodging Association, 2020 \
  Employee of the Quarter, Casco Lantern Inn, Q3 2017
  #head[Interests]
  Sea swimming, bread baking, brass bands
]
