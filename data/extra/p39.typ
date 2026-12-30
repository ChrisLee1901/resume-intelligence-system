#import "lib.typ": *
#set page(paper: "us-letter", margin: (x: 50pt, y: 36pt))
#set text(font: "Garamond", size: 11.2pt)
#set par(leading: 0.45em, spacing: 0.55em)
#set list(marker: [•], body-indent: 5pt, spacing: 0.45em)
#let part(t) = { v(6pt); text(weight: "bold", size: 11.5pt, tracking: 0.8pt, upper(t)); v(1pt) }
#let e(when, body) = grid(columns: (108pt, 1fr), column-gutter: 10pt, when, block(below: 6pt, body))
#text(size: 22pt)[Rosalind Okonjo-Feld, CPA] \
Senior Accountant  |  Duluth, Minnesota  |  r.okonjofeld\@example.com
#v(3pt) #line(length: 100%, stroke: 2pt)
#v(-4pt) #line(length: 100%, stroke: 0.5pt)
#part[Summary]
#e[][Accountant for mid-sized manufacturers and nonprofits. Known for a month-end close that ends when it is supposed to and for notes that auditors can follow without a call.]
#part[Professional Experience]
#e[11/2021 – present][*Senior Accountant*, Gitchi Harbor Paperworks, Duluth, MN
  - Own the monthly close for three plants; shortened it from nine working days to five.
  - Prepare the fixed-asset schedule (USD 41 million) and the lease schedule under ASC 842.
  - Review the work of two staff accountants and one accounts payable clerk.]
#e[June 2018 – Oct. 2021][*Staff Accountant*, Aldous, Prewitt & Naismith LLP, Minneapolis, MN
  - Worked on 17 audits of nonprofits and city agencies, four of them as field lead.
  - Found a duplicated grant payment of USD 86,000 while testing cash receipts.]
#e[Tax seasons 2017 and 2018][*Tax Preparer (temporary)*, Birchline Tax Service, St. Cloud, MN
  - Prepared about 230 individual returns a season.]
#e[2014 – 2016][*Bookkeeper*, Hallgrim's Hardware
  - Kept the ledger, payroll for 12 people and the sales tax filings.]
#part[Selected Projects]
#e[FY 2024][*ERP Migration*, Finance Workstream Lead \ Mapped 1,150 accounts from an old ledger to NetSuite and ran two parallel closes before the switch.]
#e[Feb. – Apr. 2023][*Freight Accrual Model*, Sole Author \ Built an Excel and Power Query model that brought the average accrual error from 9% to 2%.]
#part[Education]
#e[Dec. 2017][*Master of Accountancy*, Mesabi State University]
#e[2010 – 2014][*B.A., Economics*, minor in Music, College of the Pinewood Lakes; _cum laude_]
#part[Licenses and Certificates]
#e[Active since 2019][Certified Public Accountant, Minnesota (license no. on request)]
#e[Spring 2022][NetSuite Certified Administrator, Oracle NetSuite]
#e[Oct. 3, 2020][Certified Fraud Examiner, ACFE]
#e[_no date_][QuickBooks Online ProAdvisor, Intuit]
#part[Skills]
#e[Expert][GAAP reporting, Month-end close, Account reconciliation, Excel]
#e[Proficient][NetSuite, Power Query, Audit sampling, Sales and use tax]
#e[Familiar][SQL, Tableau, SAP]
#part[Service and Memberships]
#e[Jan. 2020 – present][*Treasurer*, Lakewalk Community Choir]
#e[2019 – 2022][*Volunteer Preparer*, Free Tax Help Saturdays, Hillside Library]
#e[][Member, American Institute of Certified Public Accountants]
