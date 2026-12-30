# Personas

25 fictional people, one JSON file each, used as the source text for the synthetic resumes in `data/resumes/` (p26 to p35 in `data/resumes_extra/` have no persona file; the text of p30 to p35 is in `data/extra/*.typ`). The text was written by an AI model (Claude). All people, employers and schools are invented; any match with a real one is unintended. Certification names and their issuers are mostly real. Emails use `example.com`; phone numbers use the 555-01xx range or `0900 000 xxx`.

These files are not labels. Rendering can change dates and phone formats, so `labels/ie_gold.json` is made from the rendered pages.

## Structure

Every file has every key. Text is in the language of the resume and must be printed as written. A missing value is `null` or an empty list; leave out the matching line or section when rendering.

| Key | Content |
|---|---|
| `id` | Neutral id, same as the file name |
| `render` | Not printed. `language` (`en`, `vi`), `target_pages` (rough target, depends on the template), `date_style` |
| `name`, `headline`, `email`, `phone`, `location`, `website`, `summary` | Strings; `phone` and `website` can be `null` |
| `experience[]` | `company`, `title`, `location`, `start`, `end`, `highlights[]`; newest first |
| `education[]` | `institution`, `degree`, `field`, `location`, `start`, `end`, `grade`, `highlights[]`; `field` and `grade` can be `null` |
| `skills[]` | `group`, `items[]` |
| `projects[]` | `name`, `start`, `end`, `technologies[]`, `highlights[]` |
| `certifications[]` | `name`, `issuer`, `date` |
| `languages[]` | `name`, `level` |
| `extra_sections[]` | `title`, `items[]`: awards, talks, volunteering and similar |
| `design` | Not printed. `skills_only_in_experience[]` and `notes[]` (why this persona exists) |

Dates are stored as `YYYY-MM`, `YYYY` or `present`. `date_style` is the format to print, for March 2024: `MMM YYYY` Mar 2024, `MMMM YYYY` March 2024, `MMM 'YY` Mar '24, `MM/YYYY` 03/2024, `YYYY-MM` 2024-03, `YYYY.MM` 2024.03, `YYYY` 2024. Print `present` as "Present", or "Hiện tại" in Vietnamese.

## People

| Id | Name | Headline | Lang | Pages | Date style | Notes |
|---|---|---|---|---|---|---|
| p01 | Maren Holloway | Senior Backend Engineer | en | 2 | `MMM YYYY` | Strongest match for the Python backend role. Shares employer Quillstone Payments with p12 and school Northlake State University with p06 and p15. |
| p02 | Daniel Reyes-Hart | Backend Developer | en | 1 | `MM/YYYY` | Employment gap 2021-12 to 2023-01. Matches the Python backend role but has no Kubernetes or Kafka. |
| p03 | Nguyễn Minh Khôi | Kỹ sư phần mềm Backend | vi | 2 | `MM/YYYY` | Uses Google Cloud, not AWS. |
| p04 | Priya Venkataraval | Data Engineer | en | 2 | `MMM YYYY` | Has Python, PostgreSQL, Docker and AWS but no web framework. Shares employer Harborview Analytics with p11. |
| p05 | Tomasz Wierzbanek | Site Reliability Engineer | en | 3 | `MM/YYYY` | Python appears in the experience text but not in the skills section. No bachelor's degree. |
| p06 | Adrian Velmore | Full-Stack Developer | en | 1 | `YYYY-MM` | Near-duplicate name of p17 Adriana Velmore, a different person. No certifications. Uses Google Cloud, not AWS. |
| p07 | Keiko Tanabe-Ross | Machine Learning Engineer | en | 1 | `MMMM YYYY` | No certifications. Has Python, FastAPI, Docker and AWS but not PostgreSQL. |
| p08 | Lucas Brandvold | Frontend Developer | en | 1 | `YYYY.MM` | No phone number. No Python experience. Career changer: music degree. |
| p09 | Ifeoma Adeyinka-Cole | QA Automation Engineer | en | 1 | `MMM YYYY` | Employment gap 2020-04 to 2021-08. Python appears only in the experience text. |
| p10 | Phạm Quỳnh Anh | Thực tập sinh Phân tích dữ liệu | vi | 1 | `MM/YYYY` | Recent graduate; the only role is an internship. |
| p11 | Samuel Thornbury-Vance | Data Analyst | en | 1 | `MMM 'YY` | No phone number. Shares employer Harborview Analytics with p04. dbt appears only in the experience text. |
| p12 | Rohan Kulvanti | Java Backend Engineer | en | 2 | `MMMM YYYY` | Near miss for the Python backend role: comparable to p01 but no Python. Shares employer Quillstone Payments with p01. |
| p13 | Beatriz Santamora | Product Manager | en | 1 | `MMM YYYY` | Shares employer Skylark Travel Systems with p09; their dates overlap. SQL appears only in the experience text. |
| p14 | Grace Whitcombe-Lam | Registered Nurse | en | 2 | `MM/YYYY` | Employment gap 2018-04 to 2019-06. No projects. Two separate roles at the same employer. |
| p15 | Victor Halstrand | Senior Accountant | en | 1 | `MMMM YYYY` | No projects. Comparable to p19 (chief accountant). Shares school Northlake State University with p01 and p06. |
| p16 | Mateo Rivaldine | Sous Chef | en | 1 | `MMM YYYY` | No phone number, no projects and no skills section at all. Employment gap 2020-04 to 2021-09. |
| p17 | Adriana Velmore | Marketing Manager | en | 1 | `YYYY-MM` | Near-duplicate name of p06 Adrian Velmore, a different person. No projects. |
| p18 | Hannah Oyelaran-Pike | High School Mathematics Teacher | en | 2 | `MMMM YYYY` | Non-IT person whose experience mentions Python; useful for list questions. Python is not in the skills section. |
| p19 | Lê Thị Hồng Nhạn | Kế toán trưởng | vi | 2 | `MM/YYYY` | No projects. Comparable to p15 (senior accountant). |
| p20 | Đỗ Gia Bách | Chuyên viên Logistics | vi | 1 | `MM/YYYY` | Employment gap 2022-10 to 2023-05. |
| p21 | Olusegun Farrant | Civil Engineer | en | 2 | `MMM YYYY` | Holds PMP, as does p13. SAP2000 is structural software, not the SAP business system used by p15 and p20. |
| p22 | Miriam Castellbrook | Human Resources Business Partner | en | 1 | `MM/YYYY` | Employment gap 2021-01 to 2022-03. No projects. Shares school Miamisburg College with p18. |
| p23 | Theo Lindqvarn | Graphic Designer | en | 1 | `YYYY` | No phone number and no certifications. Year-only dates; the two jobs overlap in 2022 and 2023. |
| p24 | Ingrid Solvemoen | Environmental Research Scientist | en | 3 | `MMMM YYYY` | Three-page academic CV. Python user outside IT. Shares school Bramhall Institute of Science with p07; University of West Assiniboine is an employer here and a school for p04. |
| p25 | Walter Penhalurick | Retail Store Manager | en | 1 | `YYYY` | Employment gap 2009 to 2013. No projects, no certifications and no university degree. Year-only dates. |

## Candidate pool for the target role

The pool is meant for a Python backend engineer role. The table shows what each resume states anywhere in its text.

| Id | Python | FastAPI | Django | PostgreSQL | Docker | AWS | Kubernetes | Kafka |
|---|---|---|---|---|---|---|---|---|
| p01 | yes | yes | yes | yes | yes | yes | yes | yes |
| p02 | yes | no | yes | yes | yes | yes | no | no |
| p03 | yes | yes | no | yes | yes | no | yes | yes |
| p04 | yes | no | no | yes | yes | yes | no | yes |
| p05 | yes | no | no | no | yes | yes | yes | no |
| p06 | yes | yes | no | yes | yes | no | no | no |
| p07 | yes | yes | no | no | yes | yes | no | no |
| p12 | no | no | no | yes | yes | yes | yes | yes |
