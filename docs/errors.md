# Error analysis

System: the shipped configuration, `gemini-3.5-flash-lite`. Every output below was replayed from `recordings/` with no
live call, and the replay gave the same per-question scores as `metrics.json`. Expected values were checked on the
rendered pages.

Dev and test errors are both listed. The test errors were read only after the system was fixed: **no prompt, setting
or code changes follow from them**. Fixes below are proposals; none is implemented or measured.

## Overview

QA: 3 of 32 questions fail (q12, q23, q31). Extraction: 7 of 527 label values are wrong under strict matching, 1 of 527
under relaxed matching. On the extra resumes, scored separately, p26 to p29 have 1 of 112 values wrong under
strict matching and none under relaxed matching; p30 to p35 have 19 of 227 wrong and 4 values too many (relaxed: 7 and
4). Two more problems (E7, E8) are not caught by the scores.

| # | Id | Split | First failing stage | In the scores? |
|---|---|---|---|---|
| E1 | q12 | test | wrong person | yes |
| E2 | q23 | dev | missed person | yes |
| E3 | q31 | dev | refusal | yes |
| E4 | p19, end date; p14, description | dev | extract | yes |
| E5 | p19, school name | dev | read | yes |
| E6 | p07, project descriptions; p26, one more | test; extra | extract | yes, strict only |
| E7 | p09, skills | not labelled | extract | no |
| E8 | q24 | test | citation | no |
| E9 | p35, certification dates | extra | extract | yes |
| E10 | p31, misread Vietnamese words | extra | read | yes, mostly strict only |
| E11 | p30, club role | extra | extract | yes |
| E12 | p30, p31, p34, p35, conventions | extra | extract | yes |

Retrieval caused none of the three QA failures: every labelled source page had a passage in the prompt. No wrong gold
label was found among the failing items; the labels of passing items were not checked again.

## Question answering

### E1: q12, four people with a phone number are listed as having none

- **Input:** "Which candidates do not give a phone number on their resume?"
- **Output:** "Samuel Thornbury-Vance, Mateo Rivaldine, Lucas Brandvold, Theo Lindqvarn, Nguyễn Minh Khôi, Victor
  Halstrand, and Phạm Quỳnh Anh do not give a phone number on their resume. Matching candidates: Đỗ Gia Bách"
- **Expected:** only the first four (p11, p16, p08, p23). List precision 0.50, recall 1.00.
- **Stage:** wrong person.
- **Cause (verified):** the prompt contained all four phone numbers (p03 `0900 000 103`, p15 `(253) 555-0177`, p10
  `0900 000 110`, p20 `0900 000 120`); the model still returned `match: true` for them. The code did not stop it: it
  only checks that a quote exists in the resume, and the quotes were e-mail addresses, which exist but prove nothing
  about a missing phone. Đỗ Gia Bách was in the verdicts but not in the model's sentence, so code appended him.
- **Hypothesis:** in these four the phone is on a separate line from the e-mail. That is not the whole reason: p01,
  p04, p05 and p13 have the same layout and were judged correctly. The judgement is also unstable: the same request
  sent a second time (`shipped_run1` in `metrics.json`) named exactly the four expected people.
- **Possible fix:** answer "has no phone / e-mail" from the extracted fields. The extracted `phone` is null for exactly
  the four expected people, so this would have been right here.

### E2: q23, one of two matching candidates is missed

- **Input:** "Which candidates meet every must-have requirement in the job description except AWS, which their resume
  does not mention?"
- **Output:** "Adrian Velmore"
- **Expected:** Nguyễn Minh Khôi (p03) and Adrian Velmore (p06).
- **Stage:** missed person.
- **Cause (verified as far as the verdict):** the evidence for p03 was in the prompt: more than 6 years of experience,
  Python, FastAPI and PostgreSQL on page 1, Docker on page 2, and no AWS. The model returned `match: false`. The
  answer format has no reason for a rejection, so why is not known.
- **Hypothesis:** one yes/no per resume for six criteria and one exclusion is too coarse, and p03's evidence is in
  Vietnamese and spread over two pages. In an earlier dev run the model named only the other candidate
  (`docs/tuning.md`), so the judgement is also unstable.
- **Possible fix:** one verdict per requirement and resume, with code combining them. Costs more output tokens.

### E3: q31, a question without an answer is marked as answered

- **Input:** "How many people reported directly to Rohan Kulvanti at Bluecrane Commerce?"
- **Output:** `answerable: true`, "Rohan Kulvanti introduced code review rules and a shared style guide for a team of 11
  engineers at Bluecrane Commerce, but the excerpts do not state that anyone reported directly to him."
- **Expected:** `answerable: false`, no citation.
- **Stage:** refusal.
- **Cause (verified):** the model contradicts itself: the text refuses, the flag does not. Code trusts the flag.
- **Hypothesis:** the flag is written after the verdicts, and a matching verdict with a related quote (the team of 11)
  pulls it to true. The same error appeared in one of the earlier dev rounds and not in others. In
  `shipped_run1` the flag is wrong again, but the text is not a refusal: it says that he "did not report having direct
  reports" and "worked with a team of 11 engineers", which the resume does not support as an answer.
- **Possible fix:** a second, short check when the answer text says the fact is not stated, or a required field that
  holds the exact fact asked for and may be null.

## Extraction

### E4: p19 and p14, the value differs from the model's own quote

- **Input:** p19 (scanned PDF, Vietnamese), third job, printed "08/2012 – 12/2014"; p14 (scanned PDF), first job.
- **Output:** p19 `end_date` "2012-12". p14 description "Audit 20 patient charts a complete pain and allergy records."
- **Expected:** "2014-12"; "Audit 20 patient charts **a month for** complete pain and allergy records."
- **Stage:** extract, not read: in both cases the transcription and the quote of the same entry are correct.
- **Cause (verified):** the model made a copying error between quote and field. Nothing in the code compares the two.
  The p19 date is the only error left under relaxed matching.
- **Possible fix:** check each date against the dates in the entry's quote, and warn or take the quote's date. "2012-12"
  is not in this quote, so the check would have caught it.

### E5: p19, a school name is misread

- **Input:** p19, education and first certification, printed "Trường Đại học Kinh tế **Duyên** Hải".
- **Output:** "Trường Đại học Kinh tế **Duy** Hải", in `institution` and in the certification's `issuer`.
- **Stage:** read. The transcription has the same error in both places, although the name is legible on the page. The
  transcription also drops the word "từ" in "chuyển đổi từ sổ sách Excel", which breaks one description.
- **Cause:** the model misreads the image (verified); why it does so is not known. Quote checks cannot find it, since a
  scan's quotes are checked against the model's own transcription.
- **Possible fix:** read scans a second time at higher resolution or with an OCR engine, and flag words that differ.

### E6: p07, the technology line is kept in project descriptions

- **Input:** p07 (photo, two columns), projects "Tiny Receipts" and "Kana Coach".
- **Output:** "Python, PyTorch, OpenCV • Receipt reader that runs on a small single-board computer. • Correct total
  on 94% of 500 test receipts." and "Python, FastAPI • Handwriting practice site for learners of Japanese. …"
- **Expected:** the same text without the technology line.
- **Stage:** extract.
- **Cause (verified):** the prompt says that a technology line is not part of the description; the model does not
  always follow it. p02 and p20 (not labelled) have the same error, most other projects do not. So does p26, one of the extra resumes:
  "Công cụ: Canva, Meta Business Suite" opens its only project description.
- **Possible fix:** give the technology line its own field in the request and drop it in code.

### E7: p09, several skills returned as one

- **Input:** p09 (scanned PDF), skills printed as a table with one row per group.
- **Output:** `["Selenium, Postman, JMeter, Cypress", "Test planning, Agile, Jira, Risk-based testing", "SQL"]`
- **Expected:** nine separate skills. p09 has no extraction labels, so no score shows this; it was found by comparing
  the output with the page.
- **Stage:** extract. The words were read correctly.
- **Cause:** table rows were taken as items, against "one per item" in the prompt (verified). Hypothesis: the nested
  table layout causes it. In the main set no labelled resume shows this error; in the extra set
  p30 does, on one line ("Flutter, Dart" is returned as one skill).
- **Possible fix:** split skills at commas outside parentheses in code. Label at least one more resume of this layout.

### Extra images p30 to p35

These errors were read after the scores were recorded. No prompt, setting, code or label was changed because of them. The
labels are AI-made and no person has reviewed them; each error below was checked by an AI agent on the image. p32 (phone
screenshot) and p33 (dark sidebar) have no error, and the covered phone number of p33 and the empty phone icon of p34 were left empty.

### E9: p35, the month of two certification dates is lost

- **Input:** p35 (PNG, LaTeX style), certifications with right-aligned dates "June 2026" and "Mar. 2024".
- **Output:** "2026" and "2024". **Expected:** "2026-06" and "2024-03".
- **Stage:** extract. The transcription and the quotes of the same entries have the months.
- **Cause (verified):** the model wrote the year alone in the date field; the date parser did not drop anything.
  Hypothesis: the next entry in the list has only a year ("2025") and the model made them uniform.
- **Possible fix:** the check of E4, which compares a date with the entry's quote, would also catch this.

### E10: p31, words misread in dense Vietnamese text

- **Input:** p31 (JPG, 980 pixels wide, 56 lines of small serif text).
- **Output:** "đặt **trứng** suất ăn" (egg) for "đặt **trùng** suất ăn" (double booking), "gán **nhận**" for "gán **nhãn**",
  "**do** riêng" for "**đo** riêng"; "nhờ" and "gọi" are dropped from two sentences.
- **Stage:** read. The transcription and the quotes have the same errors.
- **Cause (verified):** misreading; the words are legible in the image. The quote check cannot find it, as in E5.
  Hypothesis: small text at low resolution. Relaxed matching accepts all three descriptions, so one wrong accent that changes
  the meaning does not show in that score.
- **Possible fix:** as E5.

### E11: p30, a club role is returned as a job

- **Input:** p30, "Câu lạc bộ Lập trình Trẻ Rạch Dừa – Thành viên ban kỹ thuật" under the heading "Hoạt động" (activities).
- **Output:** one experience entry. **Expected:** none; this causes 5 of the 23 wrong output values.
- **Stage:** extract.
- **Cause (verified):** the prompt does not say whether activities count as experience, and the model is not consistent: it
  leaves out the clubs of p31 and p34. The labelling rule was written for these resumes, after the prompt.
- **Possible fix:** state the rule in the prompt, or return the section heading and decide in code.

### E12: rules that the prompt does not state, or states and the model breaks

- **Role lines (verified):** the label guide counts a project's role line as description text. The prompt says nothing
  about it. The model keeps the line on p30, p33 and p34 but drops it on p31 and p35 (7 descriptions). On p34 it adds a full
  stop after it (3 descriptions). For 8 of the 11 wrong project descriptions this is the only difference, so the strict score of
  0.42 for that field says more about conventions than about reading.
- **Copying:** on p30 "Ứng dụng được 4 phòng trọ dùng thử" became "Được ứng dụng 4 phòng trọ dùng thử", although the entry's quote
  is correct (as E4).
- **Level kept:** p34 "SQL (cơ bản)" keeps its level, against the prompt.
- **Names:** p34 "TOEIC 740 (Listening & Reading)" loses the bracket; p35 "Exchange Semester, Embedded Systems" is returned as the
  degree. The prompt covers neither case.

## Citation

### E8: q24, a correct answer whose citations do not support it

- **Input:** "Which must-have requirement in the job description does Keiko Tanabe-Ross not meet?"
- **Output:** "Keiko Tanabe-Ross does not meet the PostgreSQL requirement." Correct, citation precision 1.00.
- **Citations:** two quotes from page 1, about her six years of experience and about "FastAPI services in Docker on AWS".
  The model's third quote, "Skills: Python, C++, SQL", is not on the page, which prints "Languages: Python, C++, SQL";
  the code dropped it.
- **Expected:** a citation of the skills list, where PostgreSQL would be if she had it.
- **Stage:** citation.
- **Cause (verified):** the model put a section title in front of a line it should have copied. The quote check worked,
  but no usable evidence was left. The score compares pages, not quotes, so it does not show this.
- **Possible fix:** when a quote is not found, retry the match without the text before the first colon. For
  "what is missing" questions, say in the answer that nothing on the resume states it.

## What the errors have in common

- **Absence is the weak spot.** q12, q23, q24 and q31 all ask about something a resume does not say. A quote can prove
  that a fact is stated, not that it is missing, so the quote check gives no protection here.
- **Quotes are checked for existence, not for meaning.** E1, E4 and E9 pass every check the code makes.
- **Scans are harder to verify.** Four of 25 resumes (p02, p09, p14, p18) are transcribed with no line breaks on page 1,
  so the index cannot split that page into sections. No scored question fails because of it.
- **The sample is small.** With 8 list questions and 8 unanswerable ones, one error moves a score by several points;
  q23 and q31 also changed between tuning rounds, and q12 between the two final runs (`docs/experiments.md`).
