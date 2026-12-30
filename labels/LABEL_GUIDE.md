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

Added for p30-p35, before any system output for them was seen. They follow the rules and labels above.

- **Skill qualifiers:** a level set apart from the skill by brackets, a colon, a dash, a bar or dots is dropped ("SQL (cơ bản)" is "SQL"). A qualifier inside the phrase is part of the text and stays ("basic SQL", like "Thống kê cơ bản" in p10). Brackets that do not hold a level stay.
- **Project role and technology:** a role or team-size line is project text and stays in `description` as printed, label included, also when it is printed on the title line. Technology, date and link lines are left out, also when they are a table or a row of tags. No other text gives `null`.
- **High school:** an education item if printed in the education section. `degree` is the printed diploma or stream, else `null`.
- **Exchange semester:** its own education item if it has its own entry. `degree` is the printed degree or field alone; "exchange semester" is not a degree, so with nothing else printed it is `null`. If it is only mentioned inside another entry, it is not an item.
- **Clubs and activities:** the printed section decides. A club role under the experience heading is an experience item; one under a separate activities, volunteering or awards heading is not labelled.
- **Prizes:** a prize, scholarship or honour is not a certification, also under a shared "certificates and awards" heading.
- **Season dates:** the season is dropped and the year kept ("Summer 2025" is `2025`). A single date covering a whole role is both `start_date` and `end_date`; a single date in education is `end_date`.
- **Covered or missing values:** a value hidden by a scribble, stain or fold is `null` unless every character can still be read; never guess or rebuild it. A contact icon or label without a value is `null`.

Added for p36-p41, after the images were seen and before any system output for them was seen.

- **Vague and partial dates:** drop the day, quarter and words such as "late", "since" or "tax season"; keep the printed month and year. Several separate dates for one item give the first as `start_date` and the last as `end_date`. "To date" is `present`. An expiry date is never a `date`.
- **Several phone numbers or emails:** label the first one printed.
- **Letters after the name:** a credential ("CPA") is not part of `name`.
- **Location and department:** a city or department printed after the employer is not part of `company` or `description`.
- **Title change inside one entry:** an entry with one date range and one set of bullets is one item; `title` is copied as printed.
- **Study mode:** mode, status and length of study ("hệ chính quy", "đang học", "3 tháng") are not part of `degree`; a minor is.
- **Role in a table column:** project text is joined in reading order, so a role in the last column comes last.
