#import "lib.typ": *
#set page(paper: "a4", margin: 0pt)
#set text(font: "Trebuchet MS", size: 9.2pt)
#set par(leading: 0.55em, spacing: 0.75em)
#set list(marker: [›], spacing: 0.55em)
#let blue = rgb("#23527c")
#let head(t) = { v(5pt); text(weight: "bold", size: 12pt, fill: blue, t); v(-4pt) }
#let dots(t, n) = grid(columns: (1fr, auto), t, range(5).map(i => box(circle(radius: 3pt, fill: if i < n { blue } else { luma(205) }))).join(h(2.5pt)))
#let job(co, place, title, when, body) = block(below: 10pt)[#row([*#title*], text(fill: blue, size: 8.6pt, when)) #v(-3pt) #text(fill: luma(80))[#co, #place] \ #body]
#block(fill: blue, width: 100%, below: 0pt, inset: (x: 28pt, y: 20pt))[
  #set text(fill: white)
  #row([#text(size: 23pt, weight: "bold")[Desmond Achterberg] \ Warehouse and Transport Supervisor], align(right)[Savannah, GA \ (912) 555-0137 \ example.com/d-achterberg])]
#grid(columns: (1fr, 186pt),
  block(inset: (left: 28pt, right: 16pt, y: 10pt))[
    #head[Profile]
    Supervisor with eleven years on docks, in yards and behind a dispatch desk. I like a clean floor, a short morning meeting and numbers that the crew can see.
    #head[Employment]
    #job([Tybee Gate Distribution], [Savannah, GA], [Shift Supervisor, Inbound], [March 2023 to date])[
      - Run a night crew of 28 that unloads about 45 trailers a shift.
      - Moved receiving to timed dock slots; average driver wait fell from 74 to 31 minutes.
      - Hold the site record of 410 days without a lost-time injury.]
    #job([Tybee Gate Distribution], [Savannah, GA], [Inventory Control Lead], [Oct 2020 – March 2023])[
      - Started daily cycle counts and raised stock accuracy from 94.2% to 99.1%.
      - Trained nine clerks on handheld scanners.]
    #job([Pell & Orsini Freight Lines], [Macon, GA], [Dispatcher], ['17 – '20])[
      - Planned routes for 36 drivers across Georgia and the Carolinas.
      - Cut empty miles by 12% by pairing return loads.]
    #job([Ocmulgee Cold Storage], [Macon, GA], [Forklift Operator (seasonal)], [Summer 2015, Summer 2016])[
      - Loaded frozen goods at −10 °F and kept temperature logs.]
    #head[Improvement Projects]
    #job([Tybee Gate Distribution], [team of 5], [Pick Path Redesign], [Q1 2025])[
      Project lead. Re-slotted 3,200 items by order frequency, which shortened the average pick walk by 22%.]
    #job([Tybee Gate Distribution], [with the IT department], [Paperless Yard Check-in], [Jul–Nov 2024])[
      Operations representative. Wrote the requirements and tested a tablet form that replaced four paper sheets.]
    #head[Community]
    #job([Low Country Food Relay], [Savannah, GA], [Volunteer Route Planner], [since 2021])[
      Plan Saturday delivery routes for 14 volunteer drivers.]
    #job([Forsyth Youth Soccer League], [Savannah, GA], [Assistant Coach], [2018–2019])[]
  ],
  block(fill: rgb("#e9eff5"), height: 1fr, width: 100%, inset: (x: 16pt, y: 10pt))[
    #head[Skills]
    #dots([Warehouse management systems], 5)
    #dots([Dock scheduling], 5)
    #dots([Cycle counting], 4)
    #dots([Route planning], 4)
    #dots([Excel pivot tables], 3)
    #dots([SAP EWM], 2)
    #v(4pt)
    #text(size: 8pt, fill: luma(80))[5 = I train others, 1 = beginner]
    #head[Education]
    *Associate of Applied Science, Logistics Management* \
    Ogeechee River Technical College \
    Graduated May 2018 (evening program)
    #v(4pt)
    *High School Diploma* \
    Bibb Hollow High School \
    2014
    #head[Certifications]
    *Certified Logistics Associate (CLA)* \ MSSC, 03/2019
    #v(3pt)
    *OSHA 30-Hour General Industry* \ Issued Aug 9, 2021
    #v(3pt)
    *Lean Six Sigma Yellow Belt* \ Winter 2023, renewal not required
    #v(3pt)
    *Forklift Operator Certification* \ Valid through 11/2027
    #v(3pt)
    *First Aid and CPR* \ American Red Cross
    #head[Languages]
    English: native \ Dutch: spoken at home \ Spanish: working level
    #head[Awards]
    Supervisor of the Year, Tybee Gate Distribution, 2024
  ])
