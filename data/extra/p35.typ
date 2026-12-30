#import "lib.typ": *
#set page(paper: "a4", margin: (x: 40pt, y: 32pt))
#set text(font: "New Computer Modern", size: 9.9pt)
#set par(leading: 0.5em, spacing: 0.6em, justify: true)
#set list(marker: [•], indent: 7pt, body-indent: 4pt, spacing: 0.5em)
#let head(t) = { v(4pt); text(size: 11.5pt, smallcaps(t)); v(-4pt); line(length: 100%, stroke: 0.4pt); v(-1.5pt) }
#let two(a, b, c, d) = { row(strong(a), b); v(-1.5pt); row(emph(c), emph(d)) }
#align(center)[#text(size: 20pt, smallcaps[Ilse Marchetti-Dunn]) \ +1 (734) 555-0135 | ilse.marchettidunn\@example.com | example.com/ilse | code.example.com/imd]
#head[Education]
#two([Wolverine Lakes University], [Ann Arbor, MI], [Bachelor of Science in Engineering in Computer Engineering; GPA: 3.87/4.00], [Aug. 2023 – May 2027])
#two([Università di Collealto], [Collealto, Italy], [Exchange Semester, Embedded Systems], [Sept. 2025 – Jan. 2026])
#head[Research and Work Experience]
#two([Low-Power Sensing Lab, Wolverine Lakes University], [Ann Arbor, MI], [Undergraduate Research Assistant], [Jan. 2025 – Present])
- Designed a soil sensor node that runs for 14 months on two AA batteries by duty-cycling its radio.
- Wrote the firmware in C and a Python calibration script; mean error fell from 6.1% to 2.3%.
- Deployed 22 nodes on a test farm and maintained the data pipeline for one growing season.
#two([Kestrel Point Robotics LLC], [Ypsilanti, MI], [Embedded Software Intern], [May 2026 – Aug. 2026])
- Ported a motor controller driver to a new microcontroller and removed 1,900 lines of unused code.
- Added hardware-in-the-loop tests to the nightly build, which caught seven faults before release.
#two([Wolverine Lakes University], [Ann Arbor, MI], [Teaching Assistant, Introduction to Digital Logic], [Aug. 2024 – Dec. 2024])
- Led two weekly lab sections of 24 students and rewrote three lab handouts.
#head[Projects]
#row([*Pocket Oscilloscope* | _Lead Designer_ | Verilog, KiCad, C], [Oct. 2025 – Mar. 2026])
- Built a two-channel oscilloscope on a low-cost FPGA board with a sampling rate of 20 MS/s.
- Drew a four-layer board that worked on the first revision.
#row([*Tiny Keyword Spotter* | _Machine Learning Lead_ | Python, TensorFlow Lite], [Feb. 2025 – Apr. 2025])
- Trained a 38 kB model that recognises ten spoken words with 93.5% accuracy on a microcontroller.
#row([*Solar Race Telemetry* | _Firmware Member_ | C++, CAN bus], [2024])
- Sent battery and speed data from the car to the chase vehicle over a 900 MHz link.
#head[Publications]
+ I. Marchetti-Dunn, R. Abernethy-Koh, and S. Velluti. “Duty Cycling for Long-Lived Soil Sensors.” _Workshop on Small Sensing Systems_, 2026.
+ R. Abernethy-Koh and I. Marchetti-Dunn. “A Field Calibration Method for Cheap Moisture Probes.” Under review.
#head[Honors and Awards]
#row([Best Student Poster, Great Lakes Embedded Symposium], [Apr. 2026])
#row([Harriet Quillfeather Engineering Scholarship], [2024, 2025])
#row([Dean's Honor List, five semesters], [2023 – 2026])
#head[Technical Skills]
*Languages:* C, C++, Python, Verilog, MATLAB \
*Hardware:* KiCad, Oscilloscopes, Soldering, STM32, FPGA prototyping \
*Tools:* Git, CMake, Docker, Linux
#head[Certifications]
#row([- Certified LabVIEW Associate Developer (CLAD), NI], [June 2026])
#row([- Amateur Radio Technician License, FCC], [Mar. 2024])
#row([- Deep Learning Specialization, Coursera], [2025])
#row([- Laboratory Safety Training, Wolverine Lakes University], [])
#head[Service]
#row([Mentor, Girls Build Circuits, Elmbrook Hollow Schools], [Sept. 2024 – Present])
