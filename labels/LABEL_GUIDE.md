# Labelling rules

Label what is visible on the rendered page, not what the source persona says. Field names follow `resume.schema.json`; `page` and `quote` are not labelled.

- **Text:** copy as printed. Do not translate, expand abbreviations or fix spelling. A missing value is `null`, a missing section is `[]`.
- **name, email, phone:** the candidate's own, never a referee's. Keep the printed phone format. Capitalisation of the name follows the page.
- **Dates:** `YYYY-MM`, `YYYY` or `present` ("Hiện tại" is `present`). Only what is printed: a year-only date stays `YYYY`. Two-digit years (`Mar '24`) become four digits.
- **education:** one item per programme. `degree` includes the field of study as printed; grades are not part of it. Keep the printed separator ("BSc · Computer Science", "BSc in Computer Science"); if the school is printed between degree and field, join the two with a space ("Kỹ sư Khoa học Máy tính").
- **experience:** one item per role, also two roles at one employer. `company` keeps printed legal suffixes (Inc., LLC, Co., Ltd.). `description` is the bullet text of that role joined with spaces.
- **skills:** only items listed in the skills section, one per item, without group headings or proficiency levels. No skills section means `[]`. Spoken languages count only if printed inside the skills section.
- **projects:** `name` and `description` (the project's text joined with spaces). A printed technology line or date line is not description text; leave it out.
- **certifications:** `name` keeps a score but drops the year ("TOEIC 850"); `issuer` and `date` as printed or `null`.
