// All own designs. Input: sys.inputs.data (JSON, dates preformatted by make_resumes.py), sys.inputs.design.
#let d = json(bytes(sys.inputs.data))
#let kind = sys.inputs.design
#let vi = d.lang == "vi"
#let T(en, v) = if vi { v } else { en }
#let has(x) = x != none and x.len() > 0

#let st = (
  single:        (font: "Libertinus Serif", size: 10.5pt, c: rgb("#222222")),
  sidebar_left:  (font: "Segoe UI", size: 9.5pt, c: rgb("#1f4e5f")),
  sidebar_right: (font: "Segoe UI", size: 9.3pt, c: rgb("#7a3e65")),
  twocol:        (font: "Calibri", size: 10pt, c: rgb("#8a3b12")),
  table:         (font: "Times New Roman", size: 10.5pt, c: rgb("#1d2b53")),
  timeline:      (font: "Calibri", size: 10.5pt, c: rgb("#0b6e4f")),
  dense:         (font: "New Computer Modern", size: 9pt, c: black),
  creative:      (font: "Trebuchet MS", size: 9.5pt, c: rgb("#5b2a86")),
  banner:        (font: "Verdana", size: 8.8pt, c: rgb("#b0413e")),
  labels:        (font: "Cambria", size: 10pt, c: rgb("#2f4858")),
  cards:         (font: "Arial", size: 9.5pt, c: rgb("#2457a7")),
  band:          (font: "Arial", size: 10pt, c: rgb("#14532d")),
  mono:          (font: "Consolas", size: 9.8pt, c: rgb("#374151")),
).at(kind)
#let c = st.c

#let titles = (
  summary: T("Summary", "Giới thiệu"), experience: T("Experience", "Kinh nghiệm làm việc"),
  education: T("Education", "Học vấn"), skills: T("Skills", "Kỹ năng"), projects: T("Projects", "Dự án"),
  certifications: T("Certifications", "Chứng chỉ"), languages: T("Languages", "Ngoại ngữ"),
)
#let contacts = (d.email, d.phone, d.location, d.website).filter(x => x != none)

#let head(t) = {
  v(5pt)
  block(sticky: true, below: 6pt,
    if kind == "single" { align(center)[#line(length: 100%, stroke: 0.4pt) #v(-7pt) #smallcaps(text(size: 1.15em, weight: "bold", t))] }
    else if kind in ("sidebar_left", "sidebar_right") { text(fill: c, weight: "bold", size: 1.15em, upper(t)) + v(-6pt) + line(length: 2.2em, stroke: 2.5pt + c) }
    else if kind == "twocol" { box(width: 100%, fill: c.lighten(88%), inset: (x: 5pt, y: 3pt), text(fill: c, weight: "bold", t)) }
    else if kind == "timeline" { box(circle(radius: 4pt, fill: c)) + h(6pt) + text(fill: c, weight: "bold", size: 1.2em, t) }
    else if kind == "dense" { text(weight: "bold", upper(t)) + v(-7pt) + line(length: 100%, stroke: 0.8pt) }
    else if kind == "creative" { box(rotate(45deg, square(size: 7pt, fill: rgb("#f2a900")))) + h(7pt) + text(fill: c, weight: "bold", size: 1.35em, t) }
    else if kind == "banner" { box(polygon(fill: c, (0pt, 0pt), (8pt, 4.5pt), (0pt, 9pt))) + h(5pt) + text(weight: "bold", size: 1.15em, t) + box(width: 1fr, inset: (left: 6pt), line(length: 100%, stroke: 0.5pt + c)) }
    else if kind == "mono" { text(fill: c, weight: "bold", "## " + t) }
    else { text(fill: c, weight: "bold", size: 1.2em, t) })
}

#let bul(xs) = if has(xs) {
  if kind == "mono" { list(marker: [\-], ..xs.map(x => [#x])) }
  else { list(marker: text(fill: c, if kind == "creative" [▪] else [•]), ..xs.map(x => [#x])) }
}
#let dates(e) = text(fill: luma(90), e.dates)
#let joined(..a) = a.pos().filter(x => x != none and x != "").join(" · ")

// one entry: title, sub line, dates, bullets
#let entry(title, sub, e, extra: none) = {
  block(sticky: true, below: 5pt, {
    if kind in ("single", "dense", "banner", "band") {
      grid(columns: (1fr, auto), column-gutter: 8pt, strong(title), dates(e))
      if sub != "" { emph(sub) }
    } else {
      strong(title)
      if sub != "" { linebreak(); sub }
      if e.dates != "" { linebreak(); dates(e) }
    }
    if extra != none { linebreak(); extra }
  })
  bul(e.highlights)
  v(3pt)
}

#let x-exp(e) = entry(e.title, joined(e.company, e.location), e)
#let x-edu(e) = entry(joined(e.degree, e.field), joined(e.institution, e.location), e, extra: e.grade)
#let x-proj(e) = entry(e.name, "", e, extra: text(size: 0.95em, fill: c, e.technologies.join(", ")))

#let sec(k) = {
  if k == "summary" { head(titles.summary); d.summary; parbreak() }
  else if k == "extra" { for s in d.extra_sections { head(s.title); bul(s.items) } }
  else if has(d.at(k)) {
    head(titles.at(k))
    if k == "experience" { d.experience.map(x-exp).join() }
    else if k == "education" { d.education.map(x-edu).join() }
    else if k == "projects" { d.projects.map(x-proj).join() }
    else if k == "skills" { for g in d.skills { block(spacing: 5pt)[*#g.group:* #g.items.join(", ")] } }
    else if k == "certifications" { for x in d.certifications { block(spacing: 5pt)[#x.name \ #text(size: 0.9em, joined(x.issuer, x.date))] } }
    else if k == "languages" { for x in d.languages { block(spacing: 4pt)[#x.name: #x.level] } }
  }
}
#let secs(..k) = k.pos().map(sec).join()
#let all = ("summary", "experience", "projects", "education", "skills", "certifications", "languages", "extra")
#let name(size: 22pt, fill: c) = text(size: size, weight: "bold", fill: fill, d.name)

#let silhouette(bg, fg) = box(width: 80pt, height: 80pt, radius: 40pt, clip: true, fill: bg, {
  place(top + center, dy: 16pt, circle(radius: 16pt, fill: fg))
  place(top + center, dy: 52pt, ellipse(width: 62pt, height: 50pt, fill: fg))
})

#set text(font: st.font, size: st.size, lang: d.lang, hyphenate: false)
#set page(paper: "a4", margin: 1.6cm)
#set par(leading: 0.55em)

#if kind in ("sidebar_left", "sidebar_right") {
  let L = kind == "sidebar_left"
  let w = 6.6cm
  let ink = if L { white } else { black }
  set page(margin: (top: 1.4cm, bottom: 1.4cm, left: if L { w + 0.8cm } else { 1.3cm }, right: if L { 1.3cm } else { w + 0.8cm }),
    background: place(if L { top + left } else { top + right }, rect(width: w, height: 100%, fill: if L { c } else { c.lighten(88%) })))
  place(top + left, dx: if L { -w - 0.3cm } else { 21cm - 1.3cm - w + 0.5cm - 0cm }, float: false,
    block(width: w - 1cm, { set text(fill: ink); align(center, silhouette(if L { c.lighten(70%) } else { white }, if L { c.lighten(20%) } else { c.lighten(40%) }))
      v(6pt); for x in contacts { block(spacing: 6pt, x) }
      let c = ink
      for k in ("skills", "languages", "certifications").filter(k => has(d.at(k))) {
        v(8pt); text(weight: "bold", size: 1.1em, upper(titles.at(k))); line(length: 100%, stroke: 0.5pt + ink)
        if k == "skills" { for g in d.skills { block[*#g.group* \ #g.items.join(", ")] } }
        else if k == "languages" { for x in d.languages { block(spacing: 5pt)[#x.name: #x.level] } }
        else { for x in d.certifications { block[#x.name \ #x.issuer · #x.date] } }
      } }))
  name(size: 24pt); linebreak(); text(size: 13pt, d.headline)
  secs("summary", "experience", "projects", "education", "extra")
} else if kind == "twocol" {
  name(size: 26pt); h(1fr); text(size: 13pt, d.headline); linebreak()
  contacts.join("  |  "); line(length: 100%, stroke: 2pt + c)
  sec("summary")
  grid(columns: (1.6fr, 1fr), column-gutter: 16pt,
    secs("experience", "projects"), secs("skills", "education", "certifications", "languages", "extra"))
} else if kind == "table" {
  align(center)[#name() \ #d.headline \ #contacts.join(" | ")]
  let row(k, body) = (table.cell(fill: c.lighten(90%), strong(k)), body)
  set list(indent: 0pt)
  let rows = row(titles.summary, d.summary)
  for (k, f) in (("experience", x-exp), ("education", x-edu), ("projects", x-proj)) {
    for (i, e) in d.at(k).enumerate() { rows += row(if i == 0 { titles.at(k) } else [], f(e)) }
  }
  if has(d.skills) { rows += row(titles.skills, table(columns: (auto, 1fr), stroke: 0.4pt, ..d.skills.map(g => (g.group, g.items.join(", "))).flatten())) }
  if has(d.certifications) { rows += row(titles.certifications, table(columns: (1fr, auto, auto), stroke: 0.4pt, ..d.certifications.map(x => (x.name, x.issuer, x.date)).flatten())) }
  if has(d.languages) { rows += row(titles.languages, d.languages.map(x => x.name + ": " + x.level).join(linebreak())) }
  for s in d.extra_sections { rows += row(s.title, bul(s.items)) }
  table(columns: (3.3cm, 1fr), inset: 7pt, stroke: 0.6pt + c, ..rows)
} else if kind == "timeline" {
  name(size: 28pt); linebreak(); text(size: 13pt, d.headline); linebreak(); text(size: 9.5pt, contacts.join("  •  "))
  sec("summary")
  head(titles.experience)
  let tl(es, title, sub) = for e in es {
    grid(columns: (3cm, 1fr), align(right, pad(right: 9pt, top: 1pt, dates(e))),
      grid.cell(stroke: (left: 2pt + c.lighten(50%)), inset: (left: 11pt, bottom: 5pt), {
        place(top + left, dx: -15.5pt, dy: 1pt, circle(radius: 3.5pt, fill: white, stroke: 1.5pt + c))
        strong(title(e)); linebreak(); sub(e); bul(e.highlights) }))
  }
  tl(d.experience, e => e.title, e => joined(e.company, e.location))
  if has(d.projects) { head(titles.projects); tl(d.projects, e => e.name, e => e.technologies.join(", ")) }
  head(titles.education); tl(d.education, e => joined(e.degree, e.field), e => joined(e.institution, e.location, e.grade))
  secs("skills", "certifications", "languages", "extra")
} else if kind == "dense" {
  set page(margin: 1.3cm, numbering: none)
  set par(justify: true)
  grid(columns: (1fr, auto), [#name(size: 17pt) \ #d.headline], align(right, contacts.join(linebreak())))
  secs("summary", "experience", "education", "projects", "certifications", "extra", "skills", "languages")
} else if kind == "creative" {
  set page(background: {
    place(top + right, dx: 40pt, dy: -60pt, circle(radius: 100pt, fill: rgb("#f2a900").lighten(55%)))
    place(bottom + left, dx: -50pt, dy: 50pt, circle(radius: 75pt, fill: c.lighten(80%)))
  })
  block(fill: c, radius: (top-right: 30pt, bottom-left: 30pt), inset: 16pt, width: 78%,
    { name(size: 27pt, fill: white); linebreak(); text(fill: white, size: 13pt, d.headline) })
  grid(columns: (1fr, 2.1fr), column-gutter: 18pt,
    { for x in contacts { block(spacing: 7pt, box(circle(radius: 3pt, fill: c)) + h(4pt) + text(size: 0.9em, x)) }; secs("skills", "languages", "certifications") },
    secs("summary", "experience", "projects", "education", "extra"))
} else if kind == "banner" {
  set page(margin: (x: 1.6cm, top: 1.2cm, bottom: 1.4cm))
  block(width: 100%, fill: c, outset: (x: 1.6cm, top: 1.2cm), inset: (bottom: 12pt),
    { set text(fill: white); name(size: 24pt, fill: white); linebreak(); d.headline; linebreak(); v(2pt); text(size: 0.9em, contacts.join("   /   ")) })
  secs("summary", "skills", "experience", "projects", "education", "certifications", "languages", "extra")
} else if kind == "labels" {
  align(right)[#name(size: 24pt) \ #d.headline \ #contacts.join(" · ")]
  line(length: 100%, stroke: 1pt + c)
  let lab(t, body) = { grid(columns: (3.2cm, 1fr), column-gutter: 10pt, text(fill: c, weight: "bold", upper(t)), body); v(2pt); line(length: 100%, stroke: 0.3pt + luma(180)) }
  lab(titles.summary, d.summary)
  for (k, f) in (("experience", x-exp), ("education", x-edu), ("projects", x-proj)) { if has(d.at(k)) { lab(titles.at(k), d.at(k).map(f).join()) } }
  if has(d.skills) { lab(titles.skills, for g in d.skills [*#g.group:* #g.items.join(", ") \ ]) }
  if has(d.certifications) { lab(titles.certifications, for x in d.certifications [#x.name — #x.issuer, #x.date \ ]) }
  if has(d.languages) { lab(titles.languages, for x in d.languages [#x.name: #x.level \ ]) }
  for s in d.extra_sections { lab(s.title, bul(s.items)) }
} else if kind == "cards" {
  set page(fill: rgb("#eef1f6"), margin: 1.2cm)
  let card(body) = block(width: 100%, fill: white, radius: 6pt, inset: 11pt, spacing: 9pt, body)
  card[#name() #h(1fr) #d.headline \ #contacts.join("  ·  ")]
  card(sec("summary"))
  card(sec("experience"))
  grid(columns: (1fr, 1fr), column-gutter: 9pt,
    { card(sec("education")); if has(d.projects) { card(sec("projects")) } },
    { for k in ("skills", "certifications", "languages") { if has(d.at(k)) { card(sec(k)) } }; if has(d.extra_sections) { card(sec("extra")) } })
} else if kind == "band" {
  set page(margin: (left: 2.2cm, right: 1.5cm, y: 1.5cm), background: place(top + left, rect(width: 0.9cm, height: 100%, fill: c)))
  name(); linebreak(); text(fill: c, d.headline)
  table(columns: (1fr, 1fr), stroke: none, inset: (x: 0pt, y: 3pt), ..contacts)
  secs(..all)
} else {
  if kind == "mono" {
    text(size: 20pt, weight: "bold", "> " + d.name); linebreak(); d.headline; linebreak(); contacts.join(linebreak())
  } else {
    align(center)[#name(size: 23pt) \ #text(style: "italic", d.headline) \ #contacts.join("  |  ")]
  }
  secs(..all)
}
