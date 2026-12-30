#import "lib.typ": *
#set page(paper: "a4", margin: 0pt)
#set text(font: "Arial", size: 9.6pt)
#set par(leading: 0.56em, spacing: 0.8em)
#let dark = rgb("#22252e")
#let gold = rgb("#e0a526")
#let side(t) = { v(12pt); text(weight: "bold", size: 11pt, fill: gold, upper(t)); v(-3pt) }
#let skill(t, n) = grid(columns: (1fr, 62pt), align: horizon, t, box(width: 60pt, height: 4pt, fill: luma(90), box(width: n * 1%, height: 4pt, fill: gold)))
#let item(name, when, sub, ..b) = grid(columns: (74pt, 14pt, 1fr),
  align(right, text(size: 8.6pt, fill: luma(90), when)),
  align(center, circle(radius: 3.5pt, fill: gold)),
  block(stroke: (left: 1pt + luma(200)), inset: (left: 9pt, bottom: 13pt))[*#name* \ #text(fill: luma(90), sub) #list(marker: [▸], ..b.pos())])
#let head(t) = { text(weight: "bold", size: 14pt, fill: dark, t); v(-2pt) }
#grid(columns: (195pt, 1fr), rows: 100%,
  block(fill: dark, width: 100%, height: 100%, inset: (x: 18pt, y: 26pt))[
    #set text(fill: white, size: 9.2pt)
    #align(center, box(clip: true, radius: 46pt, width: 92pt, height: 92pt, fill: luma(185), stroke: 3pt + gold, { place(center, dy: 20pt, circle(radius: 16pt, fill: luma(110))); place(center, dy: 58pt, circle(radius: 30pt, fill: luma(110))) }))
    #side[Contact]
    #ico(mail, fill: gold) c.ostrander\@example.com
    #v(2pt)
    // The covered phone line: no value exists here, make_extra.py paints a scribble after the icon.
    #ico(tel, fill: gold)
    #v(2pt)
    #ico(pin, fill: gold) Tacoma, WA
    #v(2pt)
    #ico(web, fill: gold) example.com/ostrander
    #side[Skills]
    #skill([C\#], 85) #skill([Unity], 90) #skill([Blender], 55) #skill([Python], 60) #skill([Git], 75) #skill([Level design], 70)
    #side[Languages]
    English (native) \ Spanish (conversational)
    #side[Interests]
    Tabletop games, climbing, synth music
  ],
  block(inset: (x: 20pt, y: 28pt))[
    #text(size: 25pt, weight: "bold")[Caleb Ostrander]
    #v(-10pt) #text(size: 12pt, fill: luma(90))[Game Programming Student]
    #v(6pt)
    I make small games that are finished, playable and tested with strangers. Looking for a summer 2027 internship on a gameplay or tools team.
    #v(8pt)
    #head[Project Timeline]
    #v(4pt)
    #item([Lantern Keeper], [09.2026 – now], [Gameplay programmer, team of six], [Wrote the light and shadow puzzle system used in all 12 levels.], [Added a replay tool that the designers use to find where players get stuck.])
    #item([Tidepool], [02.2026 – 05.2026], [Solo project], [Relaxing builder about a rock pool, made in 14 weeks and played 3,100 times.], [Kept the frame rate at 60 on a six-year-old laptop.])
    #item([Dungeon Mail], [10.2025], [48-hour game jam, team of three], [Two-player delivery game; placed 4th of 71 entries.])
    #item([Mod Loader Mini], [2024], [Open-source tool], [Loads custom maps for a school project game without rebuilding it.])
    #head[Work]
    #v(4pt)
    #item([Rainier Pixel Camp], [06.2025 – 08.2025], [Teaching Assistant], [Helped 40 teenagers build their first game over two sessions.])
    #head[Education]
    #v(4pt)
    #item([Commencement Bay Institute of Technology], [2024 – 2028], [BS, Computer Science (Game Development)], [Dean's List, 2025])
  ])
