# Sources of the resume files

All resumes are synthetic. The people and text of the 25 in `resumes/` come from `data/personas/` (written by an AI model, Claude). No downloaded third-party template, theme, sample CV or portrait is used. The silhouettes and icons are drawn shapes.

## Layouts

| Files (persona id) | Layout | Source and licence |
|---|---|---|
| p01, p03, p12, p13, p21, p24 | RenderCV themes engineeringclassic, classic, sb2nov, moderncv, harvard, ink | [RenderCV](https://github.com/rendercv/rendercv) 2.8 from PyPI, MIT (package metadata `License-Expression: MIT`), including its bundled `rendercv` Typst package 0.3.0 (MIT) |
| all others | 13 own designs in `templates/resume.typ` | written for this project |

RenderCV's Typst package imports one function from the `fontawesome` Typst package. `templates/stub/` replaces it with our own function that draws a dot, so nothing is downloaded from Typst Universe. PDFs are compiled with the `typst` Python package 0.15.2.

## Fonts embedded in the PDFs

| Font | Files | Licence |
|---|---|---|
| Libertinus Serif (ships with `typst`) | p02, p24 | SIL Open Font License 1.1 |
| New Computer Modern (ships with `typst`) | p05, p12 | GUST Font License |
| Arial, Calibri, Cambria, Consolas, Segoe UI, Segoe UI Variable, Times New Roman, Trebuchet MS, Verdana (installed with Windows) | the rest | Proprietary Microsoft fonts, embedded as subsets, which the embedding flag of the files checked (fsType 8) permits; the font files are not in this repository |

Because of the Windows fonts, `make_resumes.py` has to run on Windows to reproduce the same layouts.

## Extra resumes

`resumes_extra/` holds ten resumes that are not in the 25-resume corpus.

**p26 to p29** are four one-page text PDFs made with [ReportLab](https://www.reportlab.com/) for the extraction score only. One Claude agent wrote the people and their text; they have no persona file, and the script that made them is not in this repository. E-mail addresses use `example.com`; phone numbers are 555-01xx or `0900 000 xxx`. Embedded font subsets: DejaVu Sans (p26) and DejaVu Serif (p28), DejaVu Fonts License; Carlito (p27, p29), SIL Open Font License 1.1.

**p30 to p35** are six images with harder layouts, rendered by `make_extra.py` from `extra/*.typ`. The author collected 20 real resumes as a layout reference. According to the author, their owners consented. Only layout patterns were reused, no text or personal data; the originals are not in this repository and were not sent to the Gemini API; an AI assistant (Claude) saw low-resolution thumbnails of them, for layout only. A Claude agent wrote the content: people, employers, schools, projects and links are invented, certification names and their issuers are mostly real. The phone screenshot (p32), the low resolution (p30) and the scribble over the phone number (p33, no number exists under it) are simulated in code.

`resumes_holdout/` holds **p36 to p41**, six more resumes made the same way by `make_extra.py` (text by a Claude agent in `extra/*.typ`, everything invented except most certification names and issuers). The scan (p39) and the two-page phone photo (p40) are simulated by `degrade.py`. The text PDF p41 embeds subsets of Libertinus Serif, SIL Open Font License 1.1.

| File | Layout | Font drawn |
|---|---|---|
| p30.jpg | coloured left sidebar, low resolution | Segoe UI |
| p31.jpg | dense single column with tables | Times New Roman |
| p32.jpg | phone screenshot with black bars | Calibri |
| p33.jpg | dark sidebar, project timeline, covered phone number | Arial |
| p34.png | rounded headings in a left column, icons without a value | Verdana |
| p35.png | LaTeX-style academic resume | New Computer Modern |

The icons come from Segoe UI Symbol. These files are images, so no font is embedded.

## Scans and photos

p02, p09, p14, p15, p18, p19 (image-only PDFs) and p06, p07, p08, p10, p16, p17 (JPG or PNG) are **simulated** by `degrade.py` from the rendered pages. None of them was scanned or photographed with a real device. `to_photograph/` holds clean PDFs of p07, p08, p14 and p17; they were not photographed.
